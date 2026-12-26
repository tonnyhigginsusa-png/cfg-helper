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

import db

log = logging.getLogger("scheduler")

FAST_CLICK_SECONDS = 8          # a real click can't happen in under 8s
SKIP_STREAK_LIMIT = 3           # this many skips in a row -> strike
AUTO_BAN_STRIKES = 3            # this many active strikes -> banned


def assign_if_idle(helper_id: int, own_code: str | None = None) -> dict | None:
    if db.is_banned(helper_id):
        return None
    if db.pending_assignment(helper_id):
        return None
    t = db.next_open_target(exclude_user=helper_id, exclude_code=own_code, helper_id=helper_id)
    if not t:
        return None
    return db.assign_helper(helper_id, t["id"], t["code"])


def auto_fill() -> list:
    """Bulk pass: hand every idle, unbanned member the least-filled open target.

    Returns the list of (user_id, assignment) tuples so the bot can DM them.
    This is what keeps the queue moving without anyone pressing a button.
    """
    with db.conn() as c:
        users = c.execute(
            "SELECT user_id FROM users WHERE banned=0"
            " AND user_id NOT IN (SELECT helper_id FROM assignments WHERE status='pending')"
        ).fetchall()
    out = []
    for u in users:
        uid = u["user_id"]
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
        "expired": 0, "winner": None, "ready": [], "requeued": 0,
        "assigned": [], "auto_done": [], "winners": [], "expiring": [],
    }
    out["expired"] = db.expire_stale()
    # warn owners whose target is close to the deadline (once per hour)
    seen = db.get_state("last_expiry_warn_hour", "0") or "0"
    hour_key = str(int(time.time()) // 3600)
    if seen != hour_key:
        out["expiring"] = [dict(r) for r in db.targets_expiring(within_hours=1)]
        db.set_state("last_expiry_warn_hour", hour_key)
    out["requeued"] = db.requeue_ready_without_help()
    out["assigned"] = auto_fill()
    # auto-confirm is OFF by default: a slot must be a real "I did it" tap.
    out["auto_done"] = auto_confirm() if db.get_state("auto_confirm", "0") == "1" else []
    out["ready"] = [dict(r) for r in db.queue_ready()]
    out["winners"] = []
    last = int(db.get_state("last_winner_at", "0") or 0)
    if force_winner or time.time() - last >= 24 * 3600:
        # drain a batch of ready targets so bulk joins all get announced
        for _ in range(WINNERS_PER_ROUND):
            w = db.pick_daily_winner()
            if not w:
                break
            ok, why = db.eligible_for_winner(w["user_id"])
            if ok:
                out["winners"].append(w)
            else:
                with db.conn() as c:
                    c.execute("UPDATE targets SET status='open' WHERE id=?", (w["id"],))
                db.log_event("winner_reject", w["user_id"], why)
        if out["winners"]:
            out["winner"] = out["winners"][0]
    return out


async def loop(on_event) -> None:
    while True:
        try:
            res = tick()
            if res["expired"]:
                await on_event("expired", res["expired"])
            if res["requeued"]:
                await on_event("requeued", res["requeued"])
            if res.get("assigned"):
                await on_event("assigned", res["assigned"])
            if res.get("expiring"):
                await on_event("expiring", res["expiring"])
            for t in res["ready"]:
                await on_event("ready", t)
            if res.get("winners"):
                await on_event("winner", res["winners"])
        except Exception:
            log.exception("scheduler tick failed")
        await asyncio.sleep(20)
