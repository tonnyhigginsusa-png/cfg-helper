"""SQLite state: users, invite codes, helper assignments, daily winners, help log.

Core model
----------
* every user registers with the invite code they want HELPED (their target code)
* the round-robin scheduler assigns each new helper to exactly ONE target at a time
* a target is "done" once it has `slots_per_split` new helpers (the bang-once rule)
* when a target is done it enters the QUEUE; the scheduler lifts one queued
  target per `deadline_hours` as the daily winner and broadcasts it
* every user must contribute at least `min_helps_per_day` before they qualify
  for the daily winner slot, so the participation loop closes
"""

from __future__ import annotations

import sqlite3
import time
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

from config import CONFIG

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    user_id     INTEGER PRIMARY KEY,
    username    TEXT,
    first_name  TEXT,
    joined_at   INTEGER NOT NULL,
    helps_done  INTEGER NOT NULL DEFAULT 0,
    helps_today INTEGER NOT NULL DEFAULT 0,
    last_help_at INTEGER NOT NULL DEFAULT 0,
    banned      INTEGER NOT NULL DEFAULT 0,
    is_admin    INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS targets (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id     INTEGER NOT NULL,
    code        TEXT NOT NULL,
    link        TEXT NOT NULL DEFAULT '',
    value       TEXT NOT NULL DEFAULT '',
    label_code TEXT,
    created_at  INTEGER NOT NULL,
    status      TEXT NOT NULL DEFAULT 'open',      -- open | ready | winner | expired
    slots_filled INTEGER NOT NULL DEFAULT 0,
    slots_needed INTEGER NOT NULL DEFAULT 3,
    deadline_at INTEGER NOT NULL,
    helped_by   TEXT NOT NULL DEFAULT '',          -- csv of helper user_ids
    UNIQUE(user_id)
);

CREATE TABLE IF NOT EXISTS assignments (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    helper_id   INTEGER NOT NULL,
    target_id   INTEGER NOT NULL,
    code        TEXT NOT NULL,
    assigned_at INTEGER NOT NULL,
    status      TEXT NOT NULL DEFAULT 'pending',   -- pending | done | skipped
    result      TEXT NOT NULL DEFAULT '',          -- success | failed
    done_at     INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS help_log (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    helper_id   INTEGER NOT NULL,
    target_id   INTEGER NOT NULL,
    code        TEXT NOT NULL,
    source      TEXT NOT NULL DEFAULT 'click',
    created_at  INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS accounts (
    user_id     INTEGER PRIMARY KEY,
    platform    TEXT NOT NULL DEFAULT 'tt',
    session     TEXT NOT NULL DEFAULT '',
    status      TEXT NOT NULL DEFAULT 'unverified',
    added_at    INTEGER NOT NULL,
    last_try_at INTEGER NOT NULL DEFAULT 0,
    last_result TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS campaign (
    k TEXT PRIMARY KEY,
    v TEXT
);

CREATE TABLE IF NOT EXISTS streak (
    user_id     INTEGER PRIMARY KEY,
    day         TEXT NOT NULL,
    helps       INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS strikes (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id     INTEGER NOT NULL,
    kind        TEXT NOT NULL,            -- skipped | too_fast | idle | spam_code
    detail      TEXT,
    created_at  INTEGER NOT NULL,
    active      INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS bot_log (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    kind        TEXT NOT NULL,
    user_id     INTEGER,
    detail      TEXT,
    created_at  INTEGER NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_targets_status ON targets(status, deadline_at);
CREATE INDEX IF NOT EXISTS idx_assign_helper ON assignments(helper_id, status);
CREATE INDEX IF NOT EXISTS idx_strikes_user ON strikes(user_id, active);
"""


def now() -> int:
    return int(time.time())


@contextmanager
def conn():
    c = sqlite3.connect(CONFIG.db_path, timeout=30)
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA journal_mode=WAL")
    c.execute("PRAGMA foreign_keys=ON")
    try:
        yield c
        c.commit()
    finally:
        c.close()


def init_db() -> None:
    with conn() as c:
        c.executescript(SCHEMA)
        # migration: add link column if an older db predates it
        cols = [r["name"] for r in c.execute("PRAGMA table_info(targets)")]
        if "link" not in cols:
            c.execute("ALTER TABLE targets ADD COLUMN link TEXT NOT NULL DEFAULT ''")
        hcols = [r["name"] for r in c.execute("PRAGMA table_info(help_log)")]
        if "source" not in hcols:
            c.execute("ALTER TABLE help_log ADD COLUMN source TEXT NOT NULL DEFAULT 'auto'")
        acols = [r["name"] for r in c.execute("PRAGMA table_info(assignments)")]
        if "result" not in acols:
            c.execute("ALTER TABLE assignments ADD COLUMN result TEXT NOT NULL DEFAULT ''")
        tcols = [r["name"] for r in c.execute("PRAGMA table_info(targets)")]
        if "value" not in tcols:
            c.execute("ALTER TABLE targets ADD COLUMN value TEXT NOT NULL DEFAULT ''")


def get_state(k: str, default: str | None = None) -> str | None:
    with conn() as c:
        r = c.execute("SELECT v FROM campaign WHERE k=?", (k,)).fetchone()
        return r["v"] if r else default


def set_state(k: str, v: str) -> None:
    with conn() as c:
        c.execute(
            "INSERT INTO campaign(k,v) VALUES(?,?) ON CONFLICT(k) DO UPDATE SET v=excluded.v",
            (k, v),
        )


def is_admin(user_id: int) -> bool:
    with conn() as c:
        r = c.execute("SELECT is_admin FROM users WHERE user_id=?", (user_id,)).fetchone()
        return bool(r and r["is_admin"])


def ensure_admin(user_id: int) -> bool:
    """Force-promote a configured admin id even if the row predates the config."""
    if user_id not in CONFIG.admin_ids:
        return False
    with conn() as c:
        c.execute("UPDATE users SET is_admin=1 WHERE user_id=?", (user_id,))
    return True


def claim_first_admin(user_id: int) -> bool:
    """If no admin exists yet, promote this user. Returns True if promoted."""
    with conn() as c:
        r = c.execute("SELECT 1 FROM users WHERE is_admin=1 LIMIT 1").fetchone()
        if r:
            return False
        c.execute("UPDATE users SET is_admin=1 WHERE user_id=?", (user_id,))
        return True


def register_user(user_id: int, username: str | None, first_name: str | None) -> bool:
    with conn() as c:
        exists = c.execute("SELECT 1 FROM users WHERE user_id=?", (user_id,)).fetchone()
        if exists:
            c.execute(
                "UPDATE users SET username=?, first_name=? WHERE user_id=?",
                (username, first_name, user_id),
            )
            return False
        is_admin = 1 if user_id in CONFIG.admin_ids else 0
        c.execute(
            "INSERT INTO users(user_id,username,first_name,joined_at,is_admin) VALUES(?,?,?,?,?)",
            (user_id, username, first_name, now(), is_admin),
        )
        return True


def get_user(user_id: int) -> sqlite3.Row | None:
    with conn() as c:
        return c.execute("SELECT * FROM users WHERE user_id=?", (user_id,)).fetchone()


def set_target(user_id: int, code: str, label_code: str | None = None, link: str = "") -> dict:
    """Create or update the user's own target (the code/link they want helped)."""
    with conn() as c:
        cur = c.execute("SELECT * FROM targets WHERE user_id=?", (user_id,)).fetchone()
        if cur:
            c.execute(
                "UPDATE targets SET code=?, label_code=?, link=? WHERE user_id=?",
                (code.strip(), label_code, link.strip(), user_id),
            )
            return dict(c.execute("SELECT * FROM targets WHERE user_id=?", (user_id,)).fetchone())
        deadline = now() + CONFIG.deadline_hours * 3600
        c.execute(
            "INSERT INTO targets(user_id,code,label_code,link,created_at,deadline_at,slots_needed)"
            " VALUES(?,?,?,?,?,?,?)",
            (user_id, code.strip(), label_code, link.strip(), now(), deadline, CONFIG.slots_per_split),
        )
        return dict(c.execute("SELECT * FROM targets WHERE user_id=?", (user_id,)).fetchone())


def set_target_value(user_id: int, value: str) -> bool:
    with conn() as c:
        cur = c.execute("UPDATE targets SET value=? WHERE user_id=?", (value.strip(), user_id))
        return cur.rowcount > 0


def target_by_code(code: str):
    with conn() as c:
        return c.execute("SELECT * FROM targets WHERE code=? OR link=? LIMIT 1", (code, code)).fetchone()


def get_target_by_user(user_id: int) -> sqlite3.Row | None:
    with conn() as c:
        return c.execute("SELECT * FROM targets WHERE user_id=?", (user_id,)).fetchone()


def pending_assignment(helper_id: int) -> sqlite3.Row | None:
    with conn() as c:
        return c.execute(
            "SELECT a.*, t.code AS t_code, t.user_id AS target_user FROM assignments a"
            " JOIN targets t ON t.id=a.target_id"
            " WHERE a.helper_id=? AND a.status='pending' ORDER BY a.id LIMIT 1",
            (helper_id,),
        ).fetchone()


def next_open_target(exclude_user: int, exclude_code: str | None = None, helper_id: int | None = None):
    """Pick the next target for a helper.

    Order: admin-owned first, urgent (deadline <2h), least loaded, oldest deadline.
    A helper is never handed a target they already helped -- UNLESS no other
    open target is left (small pool), where repeats are allowed so a target can
    still reach its slot count.
    """
    base = (
        "SELECT t.*, u.is_admin AS owner_admin,"
        " (t.slots_filled + (SELECT COUNT(*) FROM assignments a"
        "   WHERE a.target_id=t.id AND a.status='pending')) AS load"
        " FROM targets t LEFT JOIN users u ON u.user_id=t.user_id"
        " WHERE t.status='open'"
        " AND (t.slots_filled + (SELECT COUNT(*) FROM assignments a2"
        "   WHERE a2.target_id=t.id AND a2.status='pending')) < t.slots_needed"
        " AND t.user_id != ? AND t.code != ?"
    )
    tail = (
        " ORDER BY (CASE WHEN COALESCE(owner_admin,0)=1 THEN 0 ELSE 1 END) ASC,"
        " (CASE WHEN t.deadline_at <= ? THEN 0 ELSE 1 END) ASC,"
        " (CAST(load AS REAL)/t.slots_needed) ASC,"
        " t.deadline_at ASC, t.id ASC LIMIT 1"
    )
    with conn() as c:
        already = ""
        if helper_id is not None:
            rows = c.execute(
                "SELECT DISTINCT target_id FROM help_log WHERE helper_id=?", (helper_id,)
            ).fetchall()
            already = ",".join(str(r["target_id"]) for r in rows) or "-1"
        params = [exclude_user, exclude_code or "", now() + 2 * 3600]
        row = c.execute(base + f" AND t.id NOT IN ({already})" + tail, params).fetchone()
        if row:
            return row
        return c.execute(base + tail, params).fetchone()


def assign_helper(helper_id: int, target_id: int, code: str) -> dict:
    with conn() as c:
        cur = c.execute(
            "INSERT INTO assignments(helper_id,target_id,code,assigned_at) VALUES(?,?,?,?)",
            (helper_id, target_id, code, now()),
        )
        return dict(c.execute("SELECT * FROM assignments WHERE id=?", (cur.lastrowid,)).fetchone())


def complete_assignment(assignment_id: int, source: str = "click") -> dict | None:
    with conn() as c:
        a = c.execute("SELECT * FROM assignments WHERE id=?", (assignment_id,)).fetchone()
        if not a or a["status"] != "pending":
            return None
        c.execute("UPDATE assignments SET status='done', done_at=? WHERE id=?", (now(), assignment_id))
        c.execute(
            "INSERT INTO help_log(helper_id,target_id,code,source,created_at) VALUES(?,?,?,?,?)",
            (a["helper_id"], a["target_id"], a["code"], source, now()),
        )
        c.execute(
            "UPDATE users SET helps_done=helps_done+1, helps_today=helps_today+1,"
            " last_help_at=? WHERE user_id=?",
            (now(), a["helper_id"]),
        )
        t = c.execute("SELECT * FROM targets WHERE id=?", (a["target_id"],)).fetchone()
        helped = [x for x in (t["helped_by"] or "").split(",") if x]
        if str(a["helper_id"]) not in helped:
            helped.append(str(a["helper_id"]))
        filled = int(t["slots_filled"]) + 1
        status = "ready" if filled >= int(t["slots_needed"]) else "open"

        # admin priority: while the admin's own target is still open, other
        # targets are capped at slots_needed-1 so the admin's target is the
        # first one to reach READY (and therefore the first winner).
        owner_admin = c.execute(
            "SELECT is_admin FROM users WHERE user_id=?", (t["user_id"],)
        ).fetchone()
        is_admin_target = bool(owner_admin and owner_admin["is_admin"])
        if not is_admin_target and status == "ready":
            admin_open = c.execute(
                "SELECT COUNT(*) n FROM targets t2 JOIN users u2 ON u2.user_id=t2.user_id"
                " WHERE t2.status='open' AND u2.is_admin=1"
            ).fetchone()["n"]
            if admin_open:
                filled = int(t["slots_needed"]) - 1
                status = "open"
        c.execute(
            "UPDATE targets SET slots_filled=?, helped_by=?, status=? WHERE id=?",
            (filled, ",".join(helped), status, a["target_id"]),
        )
        return dict(c.execute("SELECT * FROM targets WHERE id=?", (a["target_id"],)).fetchone())


def set_account(user_id: int, session: str) -> None:
    with conn() as c:
        c.execute(
            "INSERT INTO accounts(user_id, session, status, added_at) VALUES(?,?,?,?)"
            " ON CONFLICT(user_id) DO UPDATE SET session=excluded.session,"
            " status='unverified', added_at=excluded.added_at",
            (user_id, session.strip(), "unverified", now()),
        )


def get_account(user_id: int):
    with conn() as c:
        return c.execute("SELECT * FROM accounts WHERE user_id=?", (user_id,)).fetchone()


def set_account_result(user_id: int, result: str) -> None:
    with conn() as c:
        c.execute(
            "UPDATE accounts SET status=?, last_try_at=?, last_result=? WHERE user_id=?",
            ("ok" if result == "success" else "failed", now(), result, user_id),
        )


def account_rows(limit: int = 50) -> list:
    with conn() as c:
        return c.execute(
            "SELECT a.*, u.username, u.first_name FROM accounts a"
            " LEFT JOIN users u ON u.user_id=a.user_id ORDER BY a.added_at DESC LIMIT ?",
            (limit,),
        ).fetchall()


def set_result(assignment_id: int, result: str) -> None:
    with conn() as c:
        c.execute("UPDATE assignments SET result=? WHERE id=?", (result, assignment_id))


def result_stats() -> dict:
    with conn() as c:
        rows = c.execute(
            "SELECT result, COUNT(*) n FROM assignments WHERE result != '' GROUP BY result"
        ).fetchall()
    out = {"success": 0, "failed": 0}
    for r in rows:
        out[r["result"]] = int(r["n"])
    return out


def skip_assignment(assignment_id: int) -> None:
    with conn() as c:
        c.execute(
            "UPDATE assignments SET status='skipped', done_at=? WHERE id=?",
            (now(), assignment_id),
        )


def daily_reset() -> None:
    with conn() as c:
        c.execute("UPDATE users SET helps_today=0")


def queue_ready() -> list[sqlite3.Row]:
    with conn() as c:
        return c.execute(
            "SELECT * FROM targets WHERE status='ready' ORDER BY deadline_at ASC, id ASC"
        ).fetchall()


def pick_daily_winner() -> sqlite3.Row | None:
    """Lift one 'ready' target as the daily winner. Spreads across users."""
    with conn() as c:
        win = c.execute(
            "SELECT t.*, u.is_admin AS owner_admin FROM targets t"
            " LEFT JOIN users u ON u.user_id=t.user_id"
            " WHERE t.status='ready'"
            " ORDER BY (CASE WHEN COALESCE(u.is_admin,0)=1 THEN 0 ELSE 1 END) ASC,"
            " t.deadline_at ASC, t.id ASC LIMIT 1"
        ).fetchone()
        if not win:
            return None
        c.execute("UPDATE targets SET status='winner' WHERE id=?", (win["id"],))
        c.execute(
            "INSERT INTO campaign(k,v) VALUES('last_winner_at',?)"
            " ON CONFLICT(k) DO UPDATE SET v=excluded.v",
            (str(now()),),
        )
        return dict(c.execute("SELECT * FROM targets WHERE id=?", (win["id"],)).fetchone())


def expire_stale() -> int:
    with conn() as c:
        cur = c.execute(
            "UPDATE targets SET status='expired' WHERE status='open' AND deadline_at < ?",
            (now(),),
        )
        return cur.rowcount


def stats() -> dict:
    with conn() as c:
        return {
            "users": c.execute("SELECT COUNT(*) n FROM users").fetchone()["n"],
            "open": c.execute("SELECT COUNT(*) n FROM targets WHERE status='open'").fetchone()["n"],
            "ready": c.execute("SELECT COUNT(*) n FROM targets WHERE status='ready'").fetchone()["n"],
            "winners": c.execute("SELECT COUNT(*) n FROM targets WHERE status='winner'").fetchone()["n"],
            "helps": c.execute("SELECT COUNT(*) n FROM help_log").fetchone()["n"],
        }


# ── re-export the trust layer so `import db` exposes everything ──
from db_trust import (  # noqa: E402,F401
    active_strikes,
    add_strike,
    all_targets,
    all_users,
    ban_user,
    cheaters,
    clear_strikes,
    delete_target,
    demote_admin,
    eligible_for_winner,
    expiry_digest,
    expiry_of,
    extend_deadline,
    fmt_left,
    force_ready,
    help_breakdown,
    help_rows,
    helps_by_user,
    is_banned,
    leaderboard,
    log_event,
    pending_rows,
    promote_admin,
    recent_log,
    requeue_ready_without_help,
    reset_helps,
    stale_helpers,
    streak_bump,
    target_by_id,
    verify_stats,
    targets_expiring,
    today_str,
    unban_user,
    user_full,
)
