"""Round-robin scheduler + cheat detection.

Rules encoded here:
1. Every registered user gets ONE pending assignment at a time.
2. "I clicked it" closes the assignment and fills a slot; the target flips to
   `ready` once `slots_needed` distinct helpers confirm.
3. A user who never helps anyone (helps_done == 0) or has 3+ active strikes is
   NOT eligible to be picked as the daily winner; their target is pushed back.
4. One winner per `deadline_hours`, chosen from `ready` targets only.
5. Skip streaks and impossibly-fast clicks raise strikes. Three strikes = auto-ban
   (configurable), and the admin panel shows the whole trail.
"""

from __future__ import annotations

import asyncio
import logging
import time

import ai_brain
import db
from config import CONFIG

log = logging.getLogger("scheduler")

FAST_CLICK_SECONDS = 8          # a real click can't happen in under 8s
SKIP_STREAK_LIMIT = 3           # this many skips in a row -> strike
AUTO_BAN_STRIKES = 3            # this many active strikes -> banned


def assign_if_idle(helper_id: int, own_code: str | None = None, allow_admin: bool = False) -> dict | None:
    if db.is_banned(helper_id):
        return None
    is_adm = db.is_admin(helper_id)
    if is_adm and not allow_admin:
        return None
    u = db.get_user(helper_id)
    if not is_adm and u and CONFIG.daily_slash_limit > 0 and int(u["helps_today"] or 0) >= CONFIG.daily_slash_limit:
        return None
    if db.pending_assignment(helper_id):
        return None
    t = db.next_open_target(exclude_user=helper_id, exclude_code=own_code, helper_id=helper_id)
    if not t:
        return None
    return db.assign_helper(helper_id, t["id"], t["code"])


def auto_fill() -> list:
    """Bulk pass: hand idle, unbanned NON-ADMIN members with daily slashes left a target.
    Helping is optional for Admins: never unsolicitedly push tasks onto admins."""
    cap = CONFIG.daily_slash_limit
    with db.conn() as c:
        if cap > 0:
            users = c.execute(
                "SELECT user_id FROM users WHERE banned=0 AND is_admin=0 AND COALESCE(bot_blocked,0)=0 AND helps_today < ?"
                " AND user_id NOT IN (SELECT helper_id FROM assignments WHERE status='pending')",
                (cap,),
            ).fetchall()
        else:
            users = c.execute(
                "SELECT user_id FROM users WHERE banned=0 AND is_admin=0 AND COALESCE(bot_blocked,0)=0"
                " AND user_id NOT IN (SELECT helper_id FROM assignments WHERE status='pending')"
            ).fetchall()
    out = []
    for u in users:
        uid = u["user_id"]
        if uid in CONFIG.admin_ids:
            continue
        t = db.get_target_by_user(uid)
        own = t["code"] if t else None
        a = assign_if_idle(uid, own_code=own)
        if a:
            out.append((uid, a))
    return out


AUTO_CONFIRM_AFTER = 90        # a pending task counts as "helped" after 90s
WINNERS_PER_ROUND = 5          # how many ready targets get announced per tick


def auto_confirm() -> list:
    """Bulk-close pending assignments older than AUTO_CONFIRM_AFTER so slots fill
    without waiting on a human tap. Returns the targets that changed."""
    cutoff = int(time.time()) - AUTO_CONFIRM_AFTER
    with db.conn() as c:
        rows = c.execute(
            "SELECT id FROM assignments WHERE status='pending' AND assigned_at <= ?",
            (cutoff,),
        ).fetchall()
    changed = []
    for r in rows:
        t = db.complete_assignment(r["id"], source="auto")
        if t:
            changed.append(t)
    return changed


def tick(force_winner: bool = False) -> dict:
    """One scheduler pass. Returns what changed so the bot can broadcast."""
    out = {
        "expired": 0, "expired_rows": [], "winner": None, "ready": [], "requeued": 0,
        "assigned": [], "auto_done": [], "winners": [], "expiring": [],
        "ai_notices": [], "alive_checks": [], "help_nudges": [], "submit_nudges": [],
        "viral_nudges": [], "promo_nudges": [], "news_updates": [],
        "daily_reset_users": [],
    }
    today = db.today_str()
    prev_day = db.get_state("last_daily_reset_day", "")
    if prev_day != today:
        reset_users = db.daily_reset()
        db.set_state("last_daily_reset_day", today)
        if prev_day:
            out["daily_reset_users"] = reset_users

    ai_res = ai_brain.run_cycle(force=False)
    out["ai_notices"] = ai_res.get("notices") or []

    out["expired_rows"] = db.expire_stale_rows()
    out["expired"] = len(out["expired_rows"])
    db.release_stale_pending(max_age_sec=3600)
    out["alive_checks"] = db.targets_needing_alive_check(age_hours=4)
    # warn owners whose target is close to the deadline (once per hour)
    seen = db.get_state("last_expiry_warn_hour", "0") or "0"
    hour_key = str(int(time.time()) // 3600)
    if seen != hour_key:
        out["expiring"] = [dict(r) for r in db.targets_expiring(within_hours=1)]
        db.set_state("last_expiry_warn_hour", hour_key)
    out["requeued"] = db.requeue_ready_without_help()
    out["assigned"] = auto_fill()
    out["help_nudges"] = db.due_help_nudges(cooldown_hours=4, pending_age_sec=1800, limit=25)
    out["submit_nudges"] = db.due_submit_nudges(cooldown_hours=6, min_age_sec=1800, limit=25)
    if ai_brain.is_growth_auto():
        if db.get_state("viral_wave_v2", "") != "1":
            db.set_state("viral_wave_v2", "1")
            out["viral_nudges"] = db.due_share_nudges(cooldown_hours=0, limit=100, include_all=True)
            log.info("viral_wave_v2 triggered for %d user(s)", len(out["viral_nudges"]))
        else:
            out["viral_nudges"] = db.due_share_nudges(cooldown_hours=12, limit=15)
    if ai_brain.is_promo_ads_auto():
        out["promo_nudges"] = db.due_promo_ad_nudges(cooldown_hours=8, min_age_sec=900, limit=18)
    if ai_brain.is_news_auto():
        out["news_updates"] = db.due_news_updates(cooldown_hours=18, min_age_sec=1800, limit=15)
    # auto-confirm is OFF by default: a slot must be a real "I did it" tap.
    out["auto_done"] = auto_confirm() if db.get_state("auto_confirm", "0") == "1" else []
    out["ready"] = [dict(r) for r in db.queue_ready()]
    out["winners"] = []
    last = int(db.get_state("last_winner_at", "0") or 0)
    if force_winner or (ai_brain.is_autopilot() and time.time() - last >= 24 * 3600):
        # drain a batch of ready targets so bulk joins all get announced
        for _ in range(WINNERS_PER_ROUND):
            w = db.pick_daily_winner()
            if not w:
                break
            out["winners"].append(w)
        if out["winners"]:
            out["winner"] = out["winners"][0]
    return out


async def loop(on_event) -> None:
    while True:
        try:
            res = tick()
            if res.get("daily_reset_users"):
                await on_event("daily_reset", res["daily_reset_users"])
            if res["expired"]:
                await on_event("expired", res["expired"])
            if res["requeued"]:
                await on_event("requeued", res["requeued"])
            if res.get("assigned"):
                await on_event("assigned", res["assigned"])
            if res.get("expiring"):
                await on_event("expiring", res["expiring"])
            if res.get("alive_checks"):
                await on_event("alive_check", res["alive_checks"])
            if res.get("expired_rows"):
                await on_event("expired_rows", res["expired_rows"])
            if res.get("help_nudges"):
                await on_event("help_nudge", res["help_nudges"])
            if res.get("submit_nudges"):
                await on_event("submit_nudge", res["submit_nudges"])
            if res.get("viral_nudges"):
                await on_event("viral_nudge", res["viral_nudges"])
            if res.get("promo_nudges"):
                await on_event("promo_nudge", res["promo_nudges"])
            if res.get("news_updates"):
                await on_event("news_update", res["news_updates"])
            if res.get("ai_notices"):
                await on_event("ai_notices", res["ai_notices"])
            for t in res["ready"]:
                await on_event("ready", t)
            if res.get("winners"):
                await on_event("winner", res["winners"])
        except Exception:
            log.exception("scheduler tick failed")
        await asyncio.sleep(20)
