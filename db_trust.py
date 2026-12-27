"""Trust, cheating and logging layer for the bot DB (split from db.py to stay small)."""

from __future__ import annotations

import time

import config
from db import conn, now

# ───────────────────────────── trust / cheat layer ─────────────────────────────


def log_event(kind: str, user_id: int | None = None, detail: str = "") -> None:
    with conn() as c:
        c.execute(
            "INSERT INTO bot_log(kind,user_id,detail,created_at) VALUES(?,?,?,?)",
            (kind, user_id, detail, now()),
        )


STRIKE_PENALTY = {
    "too_fast": -15,
    "skipped": -12,
    "duplicate_link": -20,
    "fake_help": -25,
}


def add_strike(user_id: int, kind: str, detail: str = "") -> int:
    """Record a cheat-ish event, lower trust_score, and return active strike count."""
    penalty = STRIKE_PENALTY.get(kind, -10)
    with conn() as c:
        c.execute(
            "INSERT INTO strikes(user_id,kind,detail,created_at) VALUES(?,?,?,?)",
            (user_id, kind, detail, now()),
        )
        c.execute(
            "UPDATE users SET trust_score = MAX(0, MIN(100, trust_score + ?)) WHERE user_id=?",
            (penalty, user_id),
        )
        return c.execute(
            "SELECT COUNT(*) n FROM strikes WHERE user_id=? AND active=1", (user_id,)
        ).fetchone()["n"]


def adjust_trust(user_id: int, delta: int) -> int:
    with conn() as c:
        c.execute(
            "UPDATE users SET trust_score = MAX(0, MIN(100, trust_score + ?)) WHERE user_id=?",
            (int(delta), user_id),
        )
        r = c.execute("SELECT trust_score FROM users WHERE user_id=?", (user_id,)).fetchone()
        return int(r["trust_score"]) if r else 50


def set_trust(user_id: int, value: int) -> None:
    clamped = max(0, min(100, int(value)))
    with conn() as c:
        c.execute("UPDATE users SET trust_score=? WHERE user_id=?", (clamped, user_id))


def active_strikes(user_id: int) -> int:
    with conn() as c:
        return c.execute(
            "SELECT COUNT(*) n FROM strikes WHERE user_id=? AND active=1", (user_id,)
        ).fetchone()["n"]


def clear_strikes(user_id: int) -> int:
    with conn() as c:
        cur = c.execute("UPDATE strikes SET active=0 WHERE user_id=? AND active=1", (user_id,))
        return cur.rowcount


def ban_user(user_id: int, reason: str = "") -> None:
    ts = now()
    with conn() as c:
        c.execute("UPDATE users SET banned=1 WHERE user_id=?", (user_id,))
        c.execute("UPDATE assignments SET status='skipped', done_at=? WHERE helper_id=? AND status='pending'", (ts, user_id))
        c.execute("UPDATE targets SET status='expired' WHERE user_id=? AND status IN ('open', 'ready')", (user_id,))
    log_event("ban", user_id, reason)


def unban_user(user_id: int, reason: str = "") -> None:
    with conn() as c:
        c.execute(
            "UPDATE users SET banned=0, trust_score=MAX(trust_score, 45) WHERE user_id=?",
            (user_id,),
        )
        c.execute("UPDATE strikes SET active=0 WHERE user_id=? AND active=1", (user_id,))
    log_event("unban", user_id, reason)


def banned_users(limit: int = 50) -> list:
    with conn() as c:
        return c.execute(
            "SELECT * FROM users WHERE banned=1 ORDER BY joined_at DESC LIMIT ?",
            (limit,),
        ).fetchall()


def find_user(query: str):
    """Look up a user by numeric user_id or @username."""
    q = (query or "").strip().lstrip("@")
    if not q:
        return None
    with conn() as c:
        if q.lstrip("-").isdigit():
            return c.execute("SELECT * FROM users WHERE user_id=?", (int(q),)).fetchone()
        return c.execute(
            "SELECT * FROM users WHERE LOWER(username)=LOWER(?) LIMIT 1",
            (q,),
        ).fetchone()


def set_priority(user_id: int, level: int) -> None:
    """Set user queue priority: 0=normal, 1=priority, 2=top priority."""
    from db import set_state

    lvl = max(0, min(2, int(level)))
    set_state(f"prio_manual_{user_id}", "1")
    with conn() as c:
        c.execute("UPDATE users SET priority=? WHERE user_id=?", (lvl, user_id))
    log_event("priority", user_id, f"level={lvl}")


def priority_users() -> list:
    with conn() as c:
        return c.execute(
            "SELECT * FROM users WHERE COALESCE(priority,0) > 0"
            " ORDER BY priority DESC, joined_at ASC"
        ).fetchall()


def reset_priority_owner_only(owner_id: int) -> None:
    from config import CONFIG
    from db import set_state

    with conn() as c:
        c.execute("UPDATE users SET priority=0 WHERE is_admin=0")
        c.execute("UPDATE users SET priority=2 WHERE is_admin=1")
        for aid in CONFIG.admin_ids:
            c.execute("UPDATE users SET priority=2 WHERE user_id=?", (aid,))
        c.execute("UPDATE users SET priority=2 WHERE user_id=?", (owner_id,))
    set_state(f"prio_manual_{owner_id}", "0")
    log_event("priority_reset", owner_id, "owner_only")


def is_banned(user_id: int) -> bool:
    with conn() as c:
        r = c.execute("SELECT banned FROM users WHERE user_id=?", (user_id,)).fetchone()
        return bool(r and r["banned"])


def eligible_for_winner(user_id: int) -> tuple[bool, str]:
    """Admins are collect-only VIPs; normal members must help others first."""
    from config import CONFIG

    with conn() as c:
        u = c.execute("SELECT * FROM users WHERE user_id=?", (user_id,)).fetchone()
        if not u or u["banned"]:
            return False, "banned"
        if user_id in CONFIG.admin_ids or u["is_admin"]:
            return True, "admin_vip"
        if active_strikes(user_id) >= 3:
            return False, "too_many_strikes"
        if u["helps_done"] <= 0:
            return False, "never_helped"
        return True, "ok"


def requeue_ready_without_help(grace_hours: int = 12) -> int:
    """Log ineligible 'ready' targets once without breaking 3/3 slot state."""
    return 0


def today_str() -> str:
    """TikTok US Slash & Free daily limits reset at midnight America/New_York (EST/EDT)."""
    from datetime import datetime
    from zoneinfo import ZoneInfo

    return datetime.now(ZoneInfo("America/New_York")).strftime("%Y-%m-%d")


def streak_bump(user_id: int) -> int:
    with conn() as c:
        d = today_str()
        r = c.execute("SELECT * FROM streak WHERE user_id=?", (user_id,)).fetchone()
        if not r:
            c.execute("INSERT INTO streak(user_id,day,helps) VALUES(?,?,1)", (user_id, d))
            return 1
        if r["day"] == d:
            c.execute("UPDATE streak SET helps=helps+1 WHERE user_id=?", (user_id,))
            return int(r["helps"]) + 1
        # new day: only carry over if yesterday
        y = time.strftime("%Y-%m-%d", time.localtime(now() - 86400))
        if r["day"] == y:
            c.execute("UPDATE streak SET day=?, helps=1 WHERE user_id=?", (d, user_id))
            return 1
        c.execute("UPDATE streak SET day=?, helps=1 WHERE user_id=?", (d, user_id))
        return 1


def leaderboard(limit: int = 10, include_admins: bool = False) -> list:
    with conn() as c:
        adm_filter = ""
        params: list = [today_str()]
        if not include_admins:
            adm_filter = " AND COALESCE(u.is_admin,0)=0"
            if config.CONFIG.admin_ids:
                ph = ",".join("?" for _ in config.CONFIG.admin_ids)
                adm_filter += f" AND u.user_id NOT IN ({ph})"
                params.extend(config.CONFIG.admin_ids)
        params.append(limit)
        return c.execute(
            "SELECT u.user_id, u.username, u.first_name, u.helps_done, u.is_admin,"
            " u.wins_helped, u.bonus_points,"
            " COALESCE((SELECT s.helps FROM streak s WHERE s.user_id=u.user_id AND s.day=?), 0) AS today"
            f" FROM users u WHERE u.banned=0{adm_filter} ORDER BY u.bonus_points DESC, u.helps_done DESC LIMIT ?",
            params,
        ).fetchall()


def cheaters(limit: int = 25) -> list:
    """Users with active strikes — who never helps the others."""
    with conn() as c:
        return c.execute(
            "SELECT u.user_id, u.username, u.first_name, u.helps_done,"
            " (SELECT COUNT(*) FROM strikes s WHERE s.user_id=u.user_id AND s.active=1) AS strikes,"
            " (SELECT GROUP_CONCAT(DISTINCT kind) FROM strikes s WHERE s.user_id=u.user_id AND s.active=1) AS kinds"
            " FROM users u"
            " WHERE (SELECT COUNT(*) FROM strikes s WHERE s.user_id=u.user_id AND s.active=1) > 0"
            " ORDER BY strikes DESC, u.user_id LIMIT ?",
            (limit,),
        ).fetchall()


def recent_log(limit: int = 20) -> list:
    with conn() as c:
        return c.execute(
            "SELECT * FROM bot_log ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()


def stale_helpers(hours: int = 24, limit: int = 25) -> list:
    """Users whose last_help_at is older than `hours` but who have a pending task."""
    cutoff = now() - hours * 3600
    with conn() as c:
        return c.execute(
            "SELECT u.* FROM users u WHERE u.banned=0 AND u.last_help_at < ?"
            " AND EXISTS(SELECT 1 FROM assignments a WHERE a.helper_id=u.user_id AND a.status='pending')"
            " ORDER BY u.last_help_at ASC LIMIT ?",
            (cutoff, limit),
        ).fetchall()


def all_users(limit: int = 200) -> list:
    with conn() as c:
        return c.execute("SELECT * FROM users ORDER BY joined_at DESC LIMIT ?", (limit,)).fetchall()


def admin_users() -> list:
    with conn() as c:
        return c.execute("SELECT * FROM users WHERE is_admin=1 ORDER BY joined_at ASC").fetchall()


def user_full(user_id: int) -> dict | None:
    with conn() as c:
        u = c.execute("SELECT * FROM users WHERE user_id=?", (user_id,)).fetchone()
        if not u:
            return None
        t = c.execute("SELECT * FROM targets WHERE user_id=?", (user_id,)).fetchone()
        s = c.execute(
            "SELECT COUNT(*) n FROM strikes WHERE user_id=? AND active=1", (user_id,)
        ).fetchone()["n"]
        return {"user": dict(u), "target": dict(t) if t else None, "strikes": int(s)}


# ───────────────────────────── expiry intelligence ─────────────────────────────


def expiry_of(target) -> int:
    """Seconds left on a target (negative = past due)."""
    return int(target["deadline_at"]) - now()


def targets_expiring(within_hours: int = 3, limit: int = 50) -> list:
    """Targets that will expire inside the window and are still not ready."""
    cut = now() + within_hours * 3600
    with conn() as c:
        return c.execute(
            "SELECT t.*, u.username, u.first_name FROM targets t"
            " LEFT JOIN users u ON u.user_id=t.user_id"
            " WHERE t.status='open' AND t.deadline_at <= ? AND t.deadline_at > ?"
            " ORDER BY t.deadline_at ASC LIMIT ?",
            (cut, now(), limit),
        ).fetchall()


def expiry_digest() -> dict:
    """Counts by urgency bucket for the dashboard."""
    with conn() as c:
        rows = c.execute(
            "SELECT status, deadline_at FROM targets WHERE status IN ('open','ready')"
        ).fetchall()
    out = {"expired": 0, "under1h": 0, "under6h": 0, "under24h": 0, "later": 0}
    t = now()
    for r in rows:
        left = int(r["deadline_at"]) - t
        if left <= 0:
            out["expired"] += 1
        elif left < 3600:
            out["under1h"] += 1
        elif left < 6 * 3600:
            out["under6h"] += 1
        elif left < 24 * 3600:
            out["under24h"] += 1
        else:
            out["later"] += 1
    return out


def fmt_left(seconds: int) -> str:
    """Human 'time left' string."""
    if seconds <= 0:
        return "expired"
    h = seconds // 3600
    m = (seconds % 3600) // 60
    if h >= 24:
        return f"{h // 24}d {h % 24}h"
    if h:
        return f"{h}h {m}m"
    return f"{m}m"


def extend_deadline(target_id: int, hours: int = 12) -> int | None:
    """Give a target more time (reopening if expired). Returns the new deadline_at."""
    ts = now()
    with conn() as c:
        t = c.execute("SELECT * FROM targets WHERE id=?", (target_id,)).fetchone()
        if not t:
            return None
        base = max(int(t["deadline_at"]), ts)
        new_dl = base + hours * 3600
        if t["status"] == "expired":
            new_st = "ready" if int(t["slots_filled"]) >= int(t["slots_needed"]) else "open"
            c.execute("UPDATE targets SET deadline_at=?, status=? WHERE id=?", (new_dl, new_st, target_id))
        else:
            c.execute("UPDATE targets SET deadline_at=? WHERE id=?", (new_dl, target_id))
        return new_dl


def force_ready(target_id: int) -> bool:
    """Admin shortcut: fill a target's remaining slots so it enters the draw."""
    ts = now()
    with conn() as c:
        t = c.execute("SELECT * FROM targets WHERE id=?", (target_id,)).fetchone()
        if not t or t["status"] == "winner":
            return False
        c.execute(
            "UPDATE targets SET slots_filled=slots_needed, status='ready', owner_confirmed=1 WHERE id=?",
            (target_id,),
        )
        c.execute(
            "UPDATE assignments SET status='expired', done_at=? WHERE target_id=? AND status='pending'",
            (ts, target_id),
        )
        return True


def delete_target(target_id: int) -> bool:
    with conn() as c:
        c.execute("DELETE FROM assignments WHERE target_id=?", (target_id,))
        cur = c.execute("DELETE FROM targets WHERE id=?", (target_id,))
        return cur.rowcount > 0


def promote_admin(user_id: int) -> None:
    ts = now()
    with conn() as c:
        c.execute("UPDATE users SET is_admin=1, priority=2 WHERE user_id=?", (user_id,))
        c.execute(
            "UPDATE assignments SET status='skipped', done_at=? WHERE helper_id=? AND status='pending'",
            (ts, user_id),
        )
    log_event("promote", user_id, "collect_only_vip")


def demote_admin(user_id: int) -> None:
    with conn() as c:
        c.execute("UPDATE users SET is_admin=0, priority=0 WHERE user_id=?", (user_id,))
    log_event("demote", user_id, "")


def reset_helps(user_id: int) -> None:
    with conn() as c:
        c.execute("UPDATE users SET helps_done=0, helps_today=0 WHERE user_id=?", (user_id,))


def target_by_id(target_id: int):
    with conn() as c:
        return c.execute("SELECT * FROM targets WHERE id=?", (target_id,)).fetchone()


def all_targets(status: str | None = None, limit: int = 50) -> list:
    with conn() as c:
        if status:
            return c.execute(
                "SELECT t.*, u.username, u.first_name FROM targets t"
                " LEFT JOIN users u ON u.user_id=t.user_id"
                " WHERE t.status=? ORDER BY t.deadline_at ASC LIMIT ?",
                (status, limit),
            ).fetchall()
        return c.execute(
            "SELECT t.*, u.username, u.first_name FROM targets t"
            " LEFT JOIN users u ON u.user_id=t.user_id"
            " ORDER BY t.deadline_at ASC LIMIT ?",
            (limit,),
        ).fetchall()


def helps_by_user(user_id: int, limit: int = 10) -> list:
    with conn() as c:
        return c.execute(
            "SELECT h.created_at, h.code FROM help_log h"
            " WHERE h.helper_id=? ORDER BY h.id DESC LIMIT ?",
            (user_id, limit),
        ).fetchall()


# ───────────────────────────── help verification ─────────────────────────────


def help_breakdown(target_id: int) -> dict:
    """How many slots of this target came from a real tap vs a bot auto-confirm."""
    with conn() as c:
        rows = c.execute(
            "SELECT source, COUNT(*) n FROM help_log WHERE target_id=? GROUP BY source",
            (target_id,),
        ).fetchall()
    out = {"click": 0, "auto": 0}
    for r in rows:
        out[r["source"]] = int(r["n"])
    out["total"] = out["click"] + out["auto"]
    return out


def verify_stats() -> dict:
    """Global: how much help is user-confirmed vs auto."""
    with conn() as c:
        rows = c.execute("SELECT source, COUNT(*) n FROM help_log GROUP BY source").fetchall()
    out = {"click": 0, "auto": 0}
    for r in rows:
        out[r["source"]] = int(r["n"])
    out["total"] = out["click"] + out["auto"]
    out["confirmed_pct"] = round(100 * out["click"] / out["total"]) if out["total"] else 0
    return out


def help_rows(target_id: int, limit: int = 20) -> list:
    """Per-help detail rows for a target: who, when, how (click/auto)."""
    with conn() as c:
        return c.execute(
            "SELECT h.*, u.username, u.first_name FROM help_log h"
            " LEFT JOIN users u ON u.user_id=h.helper_id"
            " WHERE h.target_id=? ORDER BY h.id DESC LIMIT ?",
            (target_id, limit),
        ).fetchall()


def pending_rows(limit: int = 30) -> list:
    """Assignments currently waiting for confirmation."""
    with conn() as c:
        return c.execute(
            "SELECT a.id, a.helper_id, a.target_id, a.assigned_at, a.status,"
            " u.username, u.first_name"
            " FROM assignments a LEFT JOIN users u ON u.user_id=a.helper_id"
            " WHERE a.status='pending' ORDER BY a.id DESC LIMIT ?",
            (limit,),
        ).fetchall()


def dispute_assignment(assignment_id: int, reporter_id: int) -> dict | None:
    """Target owner reports a fake help: rolls back the slot and strikes the helper."""
    from config import CONFIG

    ts = now()
    with conn() as c:
        a = c.execute("SELECT * FROM assignments WHERE id=?", (assignment_id,)).fetchone()
        if not a or a["status"] != "done" or a["result"] == "disputed":
            return None
        t = c.execute("SELECT * FROM targets WHERE id=?", (a["target_id"],)).fetchone()
        if not t or int(t["user_id"]) != int(reporter_id) or t["status"] in ("winner", "expired"):
            return None
        c.execute("UPDATE assignments SET result='disputed' WHERE id=?", (assignment_id,))
        disp_24h = int(
            c.execute(
                "SELECT COUNT(*) n FROM assignments a2"
                " WHERE a2.target_id=? AND a2.result='disputed' AND a2.done_at >= ?",
                (t["id"], ts - 86400),
            ).fetchone()["n"]
        )
        hl = c.execute(
            "SELECT id FROM help_log WHERE assignment_id=? LIMIT 1",
            (assignment_id,),
        ).fetchone()
        if not hl:
            hl = c.execute(
                "SELECT id FROM help_log WHERE helper_id=? AND target_id=? ORDER BY id DESC LIMIT 1",
                (a["helper_id"], a["target_id"]),
            ).fetchone()
        if hl:
            c.execute("DELETE FROM help_log WHERE id=?", (hl["id"],))
        c.execute(
            "UPDATE users SET helps_done=MAX(0, helps_done-1), helps_today=MAX(0, helps_today-1)"
            " WHERE user_id=?",
            (a["helper_id"],),
        )
        helped = [x for x in (t["helped_by"] or "").split(",") if x and x != str(a["helper_id"])]
        new_filled = max(0, int(t["slots_filled"]) - 1)
        new_status = "open" if (t["status"] == "ready" and new_filled < int(t["slots_needed"])) else t["status"]
        c.execute(
            "UPDATE targets SET slots_filled=?, helped_by=?, status=?, owner_confirmed=0 WHERE id=?",
            (new_filled, ",".join(helped), new_status, t["id"]),
        )
        helper_row = c.execute("SELECT is_admin FROM users WHERE user_id=?", (a["helper_id"],)).fetchone()
        is_adm = (int(a["helper_id"]) in CONFIG.admin_ids) or bool(helper_row and helper_row["is_admin"])
        # Guard against an owner spamming fake disputes (>2 in 24h) to abuse honest helpers
        apply_strike = (not is_adm) and disp_24h <= 2
        if apply_strike:
            c.execute(
                "INSERT INTO strikes(user_id,kind,detail,created_at) VALUES(?,?,?,?)",
                (a["helper_id"], "fake_help", f"assign:{assignment_id}", ts),
            )
            c.execute(
                "UPDATE users SET trust_score = MAX(0, trust_score - 25) WHERE user_id=?",
                (a["helper_id"],),
            )
        n_strikes = c.execute(
            "SELECT COUNT(*) n FROM strikes WHERE user_id=? AND active=1",
            (a["helper_id"],),
        ).fetchone()["n"]
        banned = apply_strike and int(n_strikes) >= 3
        if banned:
            c.execute("UPDATE users SET banned=1 WHERE user_id=?", (a["helper_id"],))
            c.execute(
                "UPDATE assignments SET status='skipped', done_at=? WHERE helper_id=? AND status='pending'",
                (ts, a["helper_id"]),
            )
            c.execute(
                "UPDATE targets SET status='expired' WHERE user_id=? AND status IN ('open', 'ready')",
                (a["helper_id"],),
            )
        c.execute(
            "INSERT INTO bot_log(kind,user_id,detail,created_at) VALUES(?,?,?,?)",
            ("dispute", a["helper_id"], f"by:{reporter_id} assign:{assignment_id}", ts),
        )
        return {
            "helper_id": int(a["helper_id"]),
            "code": a["code"],
            "strikes": int(n_strikes),
            "banned": banned,
        }
