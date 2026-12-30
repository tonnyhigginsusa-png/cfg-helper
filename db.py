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
    is_admin    INTEGER NOT NULL DEFAULT 0,
    lang        TEXT NOT NULL DEFAULT 'en',
    trust_score INTEGER NOT NULL DEFAULT 50,
    priority    INTEGER NOT NULL DEFAULT 0,
    wins_helped INTEGER NOT NULL DEFAULT 0,
    bonus_points INTEGER NOT NULL DEFAULT 0,
    last_nudge_at INTEGER NOT NULL DEFAULT 0,
    referred_by INTEGER NOT NULL DEFAULT 0,
    ref_credited INTEGER NOT NULL DEFAULT 0,
    referrals_ok INTEGER NOT NULL DEFAULT 0,
    last_share_nudge_at INTEGER NOT NULL DEFAULT 0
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
    slots_needed INTEGER NOT NULL DEFAULT 8,
    deadline_at INTEGER NOT NULL,
    slash_deadline_at INTEGER NOT NULL DEFAULT 0,
    need_type   TEXT NOT NULL DEFAULT 'any',       -- any | new_user
    sharer_id   TEXT NOT NULL DEFAULT '',
    owner_confirmed INTEGER NOT NULL DEFAULT 0,
    last_ping_at INTEGER NOT NULL DEFAULT 0,
    cooldown_until INTEGER NOT NULL DEFAULT 0,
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
    clicked_at  INTEGER NOT NULL DEFAULT 0,
    done_at     INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS proof_hashes (
    file_unique_id TEXT PRIMARY KEY,
    user_id        INTEGER NOT NULL,
    assignment_id  INTEGER NOT NULL,
    created_at     INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS help_log (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    helper_id     INTEGER NOT NULL,
    target_id     INTEGER NOT NULL,
    assignment_id INTEGER NOT NULL DEFAULT 0,
    code          TEXT NOT NULL,
    source        TEXT NOT NULL DEFAULT 'click',
    created_at    INTEGER NOT NULL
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

CREATE TABLE IF NOT EXISTS winner_proofs (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id         INTEGER NOT NULL,
    target_id       INTEGER NOT NULL DEFAULT 0,
    handle          TEXT NOT NULL DEFAULT '',
    code            TEXT NOT NULL DEFAULT '',
    value           TEXT NOT NULL DEFAULT '',
    note            TEXT NOT NULL DEFAULT '',
    photo_file_id   TEXT NOT NULL DEFAULT '',
    file_unique_id  TEXT NOT NULL DEFAULT '',
    kind            TEXT NOT NULL DEFAULT 'screenshot',
    approved        INTEGER NOT NULL DEFAULT 1,
    created_at      INTEGER NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_targets_status ON targets(status, deadline_at);
CREATE INDEX IF NOT EXISTS idx_assign_helper ON assignments(helper_id, status);
CREATE INDEX IF NOT EXISTS idx_strikes_user ON strikes(user_id, active);
CREATE INDEX IF NOT EXISTS idx_proofs_created ON winner_proofs(approved, created_at DESC);
"""


def now() -> int:
    return int(time.time())


@contextmanager
def conn():
    c = sqlite3.connect(CONFIG.db_path, timeout=30)
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA journal_mode=DELETE")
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
        if "assignment_id" not in hcols:
            c.execute("ALTER TABLE help_log ADD COLUMN assignment_id INTEGER NOT NULL DEFAULT 0")
        acols = [r["name"] for r in c.execute("PRAGMA table_info(assignments)")]
        if "result" not in acols:
            c.execute("ALTER TABLE assignments ADD COLUMN result TEXT NOT NULL DEFAULT ''")
        if "clicked_at" not in acols:
            c.execute("ALTER TABLE assignments ADD COLUMN clicked_at INTEGER NOT NULL DEFAULT 0")
        tcols = [r["name"] for r in c.execute("PRAGMA table_info(targets)")]
        if "value" not in tcols:
            c.execute("ALTER TABLE targets ADD COLUMN value TEXT NOT NULL DEFAULT ''")
        if "slash_deadline_at" not in tcols:
            c.execute("ALTER TABLE targets ADD COLUMN slash_deadline_at INTEGER NOT NULL DEFAULT 0")
        if "need_type" not in tcols:
            c.execute("ALTER TABLE targets ADD COLUMN need_type TEXT NOT NULL DEFAULT 'any'")
        if "sharer_id" not in tcols:
            c.execute("ALTER TABLE targets ADD COLUMN sharer_id TEXT NOT NULL DEFAULT ''")
        if "owner_confirmed" not in tcols:
            c.execute("ALTER TABLE targets ADD COLUMN owner_confirmed INTEGER NOT NULL DEFAULT 0")
        if "last_ping_at" not in tcols:
            c.execute("ALTER TABLE targets ADD COLUMN last_ping_at INTEGER NOT NULL DEFAULT 0")
        if "cooldown_until" not in tcols:
            c.execute("ALTER TABLE targets ADD COLUMN cooldown_until INTEGER NOT NULL DEFAULT 0")
        if "game_kind" not in tcols:
            c.execute("ALTER TABLE targets ADD COLUMN game_kind TEXT NOT NULL DEFAULT 'slash'")
        ucols = [r["name"] for r in c.execute("PRAGMA table_info(users)")]
        if "lang" not in ucols:
            c.execute("ALTER TABLE users ADD COLUMN lang TEXT NOT NULL DEFAULT 'en'")
        if "trust_score" not in ucols:
            c.execute("ALTER TABLE users ADD COLUMN trust_score INTEGER NOT NULL DEFAULT 50")
        if "priority" not in ucols:
            c.execute("ALTER TABLE users ADD COLUMN priority INTEGER NOT NULL DEFAULT 0")
        if "wins_helped" not in ucols:
            c.execute("ALTER TABLE users ADD COLUMN wins_helped INTEGER NOT NULL DEFAULT 0")
        if "bonus_points" not in ucols:
            c.execute("ALTER TABLE users ADD COLUMN bonus_points INTEGER NOT NULL DEFAULT 0")
        if "last_nudge_at" not in ucols:
            c.execute("ALTER TABLE users ADD COLUMN last_nudge_at INTEGER NOT NULL DEFAULT 0")
        if "referred_by" not in ucols:
            c.execute("ALTER TABLE users ADD COLUMN referred_by INTEGER NOT NULL DEFAULT 0")
        if "ref_credited" not in ucols:
            c.execute("ALTER TABLE users ADD COLUMN ref_credited INTEGER NOT NULL DEFAULT 0")
        if "referrals_ok" not in ucols:
            c.execute("ALTER TABLE users ADD COLUMN referrals_ok INTEGER NOT NULL DEFAULT 0")
        if "last_share_nudge_at" not in ucols:
            c.execute("ALTER TABLE users ADD COLUMN last_share_nudge_at INTEGER NOT NULL DEFAULT 0")
        if "last_promo_at" not in ucols:
            c.execute("ALTER TABLE users ADD COLUMN last_promo_at INTEGER NOT NULL DEFAULT 0")
        if "last_promo_kind" not in ucols:
            c.execute("ALTER TABLE users ADD COLUMN last_promo_kind TEXT NOT NULL DEFAULT ''")
        if "last_news_at" not in ucols:
            c.execute("ALTER TABLE users ADD COLUMN last_news_at INTEGER NOT NULL DEFAULT 0")
        if "last_news_kind" not in ucols:
            c.execute("ALTER TABLE users ADD COLUMN last_news_kind TEXT NOT NULL DEFAULT ''")
        if "last_seen_at" not in ucols:
            c.execute("ALTER TABLE users ADD COLUMN last_seen_at INTEGER NOT NULL DEFAULT 0")
        if "bot_blocked" not in ucols:
            c.execute("ALTER TABLE users ADD COLUMN bot_blocked INTEGER NOT NULL DEFAULT 0")
        # One-time recovery of any open links that were prematurely expired by health_sweep/auto-checks
        done = c.execute("SELECT v FROM campaign WHERE k='restored_auto_expired_v1'").fetchone()
        if not done:
            ts = now()
            fresh_dl = ts + CONFIG.deadline_hours * 3600
            c.execute(
                "UPDATE targets SET status='open', cooldown_until=0,"
                " deadline_at=(CASE WHEN deadline_at > ? THEN deadline_at ELSE ? END)"
                " WHERE status='expired' AND slots_filled < slots_needed"
                " AND EXISTS(SELECT 1 FROM users u WHERE u.user_id=targets.user_id AND COALESCE(u.banned,0)=0)"
                " AND ("
                "   created_at >= ?"
                "   OR EXISTS(SELECT 1 FROM bot_log b WHERE b.kind='health_expired' AND b.user_id=targets.user_id)"
                " )",
                (fresh_dl, fresh_dl, ts - 48 * 3600),
            )
            c.execute(
                "INSERT INTO campaign(k,v) VALUES('restored_auto_expired_v1','1')"
                " ON CONFLICT(k) DO UPDATE SET v='1'"
            )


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
    if user_id in CONFIG.admin_ids:
        return True
    with conn() as c:
        r = c.execute("SELECT is_admin FROM users WHERE user_id=?", (user_id,)).fetchone()
        return bool(r and r["is_admin"])


def ensure_admin(user_id: int) -> bool:
    """Force-promote a configured admin id, set top priority, and clear any helper tasks."""
    if user_id not in CONFIG.admin_ids:
        return False
    ts = now()
    with conn() as c:
        c.execute("UPDATE users SET is_admin=1, priority=2 WHERE user_id=?", (user_id,))
        c.execute(
            "UPDATE assignments SET status='skipped', done_at=? WHERE helper_id=? AND status='pending'",
            (ts, user_id),
        )
    return True


def claim_first_admin(user_id: int) -> bool:
    """Only auto-promote when ADMIN_IDS is explicitly empty and no admin exists."""
    if CONFIG.admin_ids:
        return False
    with conn() as c:
        r = c.execute("SELECT 1 FROM users WHERE is_admin=1 LIMIT 1").fetchone()
        if r:
            return False
        c.execute("UPDATE users SET is_admin=1 WHERE user_id=?", (user_id,))
        return True


def register_user(user_id: int, username: str | None, first_name: str | None) -> bool:
    ts = now()
    with conn() as c:
        exists = c.execute("SELECT 1 FROM users WHERE user_id=?", (user_id,)).fetchone()
        if exists:
            c.execute(
                "UPDATE users SET username=?, first_name=?, last_seen_at=?, bot_blocked=0 WHERE user_id=?",
                (username, first_name, ts, user_id),
            )
            return False
        is_adm = 1 if user_id in CONFIG.admin_ids else 0
        prio = 2 if is_adm else 0
        c.execute(
            "INSERT INTO users(user_id,username,first_name,joined_at,last_seen_at,is_admin,priority) VALUES(?,?,?,?,?,?,?)",
            (user_id, username, first_name, ts, ts, is_adm, prio),
        )
        return True


def touch_seen(user_id: int) -> None:
    with conn() as c:
        c.execute("UPDATE users SET last_seen_at=?, bot_blocked=0 WHERE user_id=?", (now(), int(user_id)))


def mark_bot_blocked(user_id: int) -> None:
    """Mark an unreachable user without deleting them and release their dead pending tasks."""
    ts = now()
    with conn() as c:
        c.execute("UPDATE users SET bot_blocked=1 WHERE user_id=?", (int(user_id),))
        c.execute(
            "UPDATE assignments SET status='expired', done_at=? WHERE helper_id=? AND status='pending'",
            (ts, int(user_id)),
        )


def online_summary(online_min: int = 15, active_hours: int = 24, limit: int = 15) -> dict:
    """Return live online/active counts and recent active user rows."""
    ts = now()
    cut_now = ts - max(1, int(online_min)) * 60
    cut_day = ts - max(1, int(active_hours)) * 3600
    with conn() as c:
        on_cnt = c.execute(
            "SELECT COUNT(*) n FROM users WHERE banned=0 AND COALESCE(last_seen_at,0) >= ?",
            (cut_now,),
        ).fetchone()["n"]
        day_cnt = c.execute(
            "SELECT COUNT(*) n FROM users WHERE banned=0 AND COALESCE(last_seen_at,0) >= ?",
            (cut_day,),
        ).fetchone()["n"]
        recent = c.execute(
            "SELECT u.user_id, u.username, u.first_name, u.helps_done, u.helps_today, u.last_seen_at, u.is_admin,"
            " t.status AS target_status, COALESCE(t.slots_filled,0) AS slots_filled, COALESCE(t.slots_needed,0) AS slots_needed"
            " FROM users u LEFT JOIN targets t ON t.user_id=u.user_id"
            " WHERE u.banned=0 AND COALESCE(u.last_seen_at,0) > 0"
            " ORDER BY u.last_seen_at DESC LIMIT ?",
            (limit,),
        ).fetchall()
        return {"online_now": int(on_cnt), "active_today": int(day_cnt), "recent": [dict(r) for r in recent]}


def get_user(user_id: int) -> sqlite3.Row | None:
    with conn() as c:
        return c.execute("SELECT * FROM users WHERE user_id=?", (user_id,)).fetchone()


def get_lang(user_id: int) -> str:
    from i18n import LANGS

    with conn() as c:
        r = c.execute("SELECT lang FROM users WHERE user_id=?", (user_id,)).fetchone()
        val = (r["lang"] if r else "en") or "en"
        return val if val in LANGS else "en"


def set_lang(user_id: int, lang: str) -> None:
    from i18n import LANGS

    clean = lang if lang in LANGS else "en"
    with conn() as c:
        c.execute("UPDATE users SET lang=? WHERE user_id=?", (clean, user_id))


def set_target(
    user_id: int,
    code: str,
    label_code: str | None = None,
    link: str = "",
    sharer_id: str = "",
    force_reset: bool = False,
    game_kind: str = "slash",
) -> dict:
    """Create or update the user's own target (the code/link they want helped)."""
    clean_code = code.strip()
    clean_link = link.strip()
    clean_sharer = (sharer_id or "").strip()
    clean_game = game_kind if game_kind in ("pro_gifts", "spinner", "tree", "ticket", "slash") else "slash"
    ts = now()
    adm = is_admin(user_id)
    with conn() as c:
        cur = c.execute("SELECT * FROM targets WHERE user_id=?", (user_id,)).fetchone()
        if cur:
            paused = int(cur["cooldown_until"] or 0) > ts
            reset = (
                force_reset
                or cur["status"] in ("expired", "winner", "ready")
                or cur["code"] != clean_code
                or ((adm or paused) and bool(clean_link) and clean_link != cur["link"])
            )
            if reset:
                deadline = ts + CONFIG.deadline_hours * 3600
                c.execute(
                    "UPDATE targets SET code=?, label_code=?, link=?, sharer_id=?, game_kind=?, value='',"
                    " slash_deadline_at=0, need_type='any', owner_confirmed=0, last_ping_at=?, cooldown_until=0,"
                    " created_at=?, deadline_at=?, status='open', slots_filled=0, slots_needed=?,"
                    " helped_by='' WHERE user_id=?",
                    (clean_code, label_code, clean_link, clean_sharer, clean_game, ts, ts, deadline, CONFIG.slots_per_split, user_id),
                )
                c.execute(
                    "UPDATE assignments SET status='expired', done_at=?"
                    " WHERE target_id=? AND status='pending'",
                    (ts, cur["id"]),
                )
                c.execute(
                    "UPDATE assignments SET result='maxed_reset'"
                    " WHERE target_id=? AND result='target_maxed'",
                    (cur["id"],),
                )
            else:
                deadline = max(int(cur["deadline_at"]), ts + CONFIG.deadline_hours * 3600)
                c.execute(
                    "UPDATE targets SET label_code=COALESCE(?, label_code),"
                    " sharer_id=COALESCE(NULLIF(?, ''), sharer_id),"
                    " game_kind=?, cooldown_until=0, deadline_at=?, last_ping_at=?,"
                    " link=COALESCE(NULLIF(?, ''), link) WHERE user_id=?",
                    (label_code, clean_sharer, clean_game, deadline, ts, clean_link, user_id),
                )
                if clean_link:
                    c.execute(
                        "UPDATE assignments SET result='maxed_reset'"
                        " WHERE target_id=? AND result='target_maxed'",
                        (cur["id"],),
                    )
            return dict(c.execute("SELECT * FROM targets WHERE user_id=?", (user_id,)).fetchone())
        deadline = ts + CONFIG.deadline_hours * 3600
        c.execute(
            "INSERT INTO targets(user_id,code,label_code,link,sharer_id,game_kind,created_at,deadline_at,last_ping_at,slots_needed)"
            " VALUES(?,?,?,?,?,?,?,?,?,?)",
            (user_id, clean_code, label_code, clean_link, clean_sharer, clean_game, ts, deadline, ts, CONFIG.slots_per_split),
        )
        return dict(c.execute("SELECT * FROM targets WHERE user_id=?", (user_id,)).fetchone())


def set_target_value(user_id: int, value: str) -> bool:
    with conn() as c:
        cur = c.execute("UPDATE targets SET value=? WHERE user_id=?", (value.strip(), user_id))
        return cur.rowcount > 0


def set_target_slash_deadline(user_id: int, ends_at: int) -> bool:
    with conn() as c:
        cur = c.execute("UPDATE targets SET slash_deadline_at=? WHERE user_id=?", (int(ends_at), user_id))
        return cur.rowcount > 0


def toggle_target_need_type(user_id: int) -> str | None:
    with conn() as c:
        t = c.execute("SELECT need_type FROM targets WHERE user_id=?", (user_id,)).fetchone()
        if not t:
            return None
        nxt = "new_user" if (t["need_type"] or "any") == "any" else "any"
        c.execute("UPDATE targets SET need_type=? WHERE user_id=?", (nxt, user_id))
        return nxt


def set_target_slots_needed(user_id: int, slots_needed: int) -> dict | None:
    """Adjust how many clicks a user's target needs (for small/medium/high-value carts)."""
    goal = max(1, min(CONFIG.max_helpers_per_target, int(slots_needed)))
    with conn() as c:
        t = c.execute("SELECT id, slots_filled, status FROM targets WHERE user_id=?", (user_id,)).fetchone()
        if not t:
            return None
        status = t["status"]
        if status in ("open", "ready"):
            status = "ready" if int(t["slots_filled"]) >= goal else "open"
        c.execute(
            "UPDATE targets SET slots_needed=?, status=? WHERE user_id=?",
            (goal, status, user_id),
        )
        return dict(c.execute("SELECT * FROM targets WHERE user_id=?", (user_id,)).fetchone())


def mark_daily_limit_reached(user_id: int, limit: int) -> None:
    with conn() as c:
        c.execute(
            "UPDATE users SET helps_today=MAX(helps_today, ?) WHERE user_id=?",
            (int(limit), user_id),
        )


def target_by_code(code: str):
    with conn() as c:
        return c.execute("SELECT * FROM targets WHERE code=? OR link=? LIMIT 1", (code, code)).fetchone()


def target_by_sharer(sharer_id: str):
    sid = (sharer_id or "").strip()
    if not sid:
        return None
    with conn() as c:
        return c.execute("SELECT * FROM targets WHERE sharer_id=? LIMIT 1", (sid,)).fetchone()


def confirm_target_ready(user_id: int) -> bool:
    with conn() as c:
        cur = c.execute(
            "UPDATE targets SET owner_confirmed=1 WHERE user_id=? AND status='ready'",
            (user_id,),
        )
        return cur.rowcount > 0


def recent_fail_count(helper_id: int, hours: int = 24) -> int:
    with conn() as c:
        return int(
            c.execute(
                "SELECT COUNT(*) n FROM assignments"
                " WHERE helper_id=? AND status='failed' AND result='cant_help' AND done_at >= ?",
                (helper_id, now() - hours * 3600),
            ).fetchone()["n"]
        )


def get_target_by_user(user_id: int) -> sqlite3.Row | None:
    with conn() as c:
        return c.execute("SELECT * FROM targets WHERE user_id=?", (user_id,)).fetchone()


def count_open_others(exclude_user: int) -> int:
    """Count open, non-expired targets owned by other non-banned users."""
    ts = now()
    with conn() as c:
        row = c.execute(
            "SELECT COUNT(*) n FROM targets t LEFT JOIN users u ON u.user_id=t.user_id"
            " WHERE t.status='open' AND COALESCE(u.banned,0)=0"
            " AND t.slots_filled < t.slots_needed AND t.deadline_at > ?"
            " AND (t.slash_deadline_at=0 OR t.slash_deadline_at > ?) AND t.user_id != ?",
            (ts, ts, exclude_user),
        ).fetchone()
        return int(row["n"]) if row else 0


def explain_no_target(uid: int) -> dict:
    """Diagnose why no open target was assigned to `uid`."""
    ts = now()
    with conn() as c:
        # Auto-heal any open target whose slots are already full
        c.execute(
            "UPDATE targets SET status='ready' WHERE status='open' AND slots_filled >= slots_needed"
        )
        others = c.execute(
            "SELECT t.id, t.code, COALESCE(t.cooldown_until,0) AS cd, t.deadline_at, t.slash_deadline_at"
            " FROM targets t LEFT JOIN users u ON u.user_id=t.user_id"
            " WHERE t.status='open' AND COALESCE(u.banned,0)=0"
            " AND t.slots_filled < t.slots_needed AND t.deadline_at > ?"
            " AND (t.slash_deadline_at=0 OR t.slash_deadline_at > ?) AND t.user_id != ?",
            (ts, ts, uid),
        ).fetchall()
        helped = 0
        skipped = 0
        paused = 0
        for r in others:
            tid, code = int(r["id"]), r["code"]
            if int(r["cd"]) > ts:
                paused += 1
                continue
            h = c.execute(
                "SELECT 1 FROM help_log WHERE helper_id=? AND target_id=? AND code=? AND created_at >= ? LIMIT 1",
                (uid, tid, code, ts - 86400),
            ).fetchone()
            if h:
                helped += 1
                continue
            sk = c.execute(
                "SELECT 1 FROM assignments WHERE helper_id=? AND target_id=? AND code=?"
                " AND status IN ('failed','skipped') AND done_at >= ? LIMIT 1",
                (uid, tid, code, ts - 6 * 3600),
            ).fetchone()
            if sk:
                skipped += 1
        ready_others = c.execute(
            "SELECT COUNT(*) n FROM targets WHERE status='ready' AND user_id != ?", (uid,)
        ).fetchone()["n"]
        expired_others = c.execute(
            "SELECT COUNT(*) n FROM targets WHERE status='expired' AND user_id != ?", (uid,)
        ).fetchone()["n"]
        return {
            "open_others": len(others),
            "helped": helped,
            "skipped": skipped,
            "paused": paused,
            "ready_others": int(ready_others),
            "expired_others": int(expired_others),
        }


def assign_skipped_fallback(helper_id: int, include_paused: bool = False) -> dict | None:
    """Assign the latest open target that helper previously skipped/failed within 6h."""
    ts = now()
    cd_sql = "" if include_paused else " AND COALESCE(t.cooldown_until,0) <= ?"
    q_params: list = [] if include_paused else [ts]
    q_params.extend([ts, ts, helper_id, helper_id, ts - 86400])
    picked: tuple[int, str] | None = None
    with conn() as c:
        # Clear any old unclicked pending row for this helper so retry jumps straight to the latest link
        c.execute(
            "UPDATE assignments SET status='expired', done_at=?"
            " WHERE helper_id=? AND status='pending' AND COALESCE(clicked_at,0)=0",
            (ts, helper_id),
        )
        row = c.execute(
            "SELECT t.id, t.code FROM targets t LEFT JOIN users u ON u.user_id=t.user_id"
            " WHERE t.status='open' AND COALESCE(u.banned,0)=0"
            f"{cd_sql}"
            " AND t.slots_filled < t.slots_needed AND t.deadline_at > ?"
            " AND (t.slash_deadline_at=0 OR t.slash_deadline_at > ?)"
            " AND t.user_id != ?"
            " AND NOT EXISTS(SELECT 1 FROM help_log h WHERE h.helper_id=? AND h.target_id=t.id AND h.code=t.code AND h.created_at >= ?)"
            " ORDER BY t.created_at DESC, t.id DESC LIMIT 1",
            q_params,
        ).fetchone()
        if row:
            picked = (int(row["id"]), row["code"])
    if not picked:
        return None
    return assign_helper(helper_id, picked[0], picked[1])


def pending_assignment(helper_id: int) -> sqlite3.Row | None:
    ts = now()
    with conn() as c:
        return c.execute(
            "SELECT a.*, t.code AS t_code, t.user_id AS target_user FROM assignments a"
            " JOIN targets t ON t.id=a.target_id"
            " WHERE a.helper_id=? AND a.status='pending' AND a.code=t.code"
            " AND t.status='open' AND t.slots_filled < t.slots_needed"
            " AND t.deadline_at > ? AND (t.slash_deadline_at=0 OR t.slash_deadline_at > ?)"
            " ORDER BY a.id LIMIT 1",
            (helper_id, ts, ts),
        ).fetchone()


def next_open_target(exclude_user: int, exclude_code: str | None = None, helper_id: int | None = None):
    """Pick the next target for a helper.

    Smart balanced queue:
    - Respects per-helper 24h cooldown, 6h skip/fail cooldown, and 24h dispute block.
    - Skips any target on max-assist cooldown (`cooldown_until > ts`).
    - Admin/priority targets get smooth priority without hoarding >2 concurrent pending tasks
      or >3 helps in 3h so normal members still circulate and Admin avoids TikTok max-assist lock.
    """
    ts = now()
    with conn() as c:
        blocked_ids: list[int] = []
        if helper_id is not None:
            rows = c.execute(
                "SELECT DISTINCT h.target_id FROM help_log h JOIN targets t0 ON t0.id=h.target_id"
                " WHERE h.helper_id=? AND h.created_at >= ? AND h.code=t0.code",
                (helper_id, ts - 86400),
            ).fetchall()
            frows = c.execute(
                "SELECT DISTINCT a.target_id FROM assignments a JOIN targets t0 ON t0.id=a.target_id"
                " WHERE a.helper_id=? AND a.status IN ('failed', 'skipped')"
                " AND a.result NOT IN ('daily_limit_cleared', 'already_helped', 'maxed_reset') AND a.done_at >= ? AND a.code=t0.code",
                (helper_id, ts - 6 * 3600),
            ).fetchall()
            drows = c.execute(
                "SELECT DISTINCT a.target_id FROM assignments a JOIN targets t0 ON t0.id=a.target_id"
                " WHERE a.helper_id=? AND a.result IN ('disputed', 'already_helped') AND a.done_at >= ? AND a.code=t0.code",
                (helper_id, ts - 86400),
            ).fetchall()
            blocked_ids = sorted({int(r["target_id"]) for r in (*rows, *frows, *drows)})

        pend_expr = "(SELECT COUNT(*) FROM assignments ap WHERE ap.target_id=t.id AND ap.status='pending')"
        load_expr = f"(t.slots_filled + {pend_expr})"
        rec3h_expr = f"(SELECT COUNT(*) FROM help_log hl WHERE hl.target_id=t.id AND hl.created_at >= {ts - 10800})"
        adm_pend_expr = "(SELECT COUNT(*) FROM assignments a3 WHERE a3.target_id=t3.id AND a3.status='pending')"
        adm_load_expr = f"(t3.slots_filled + {adm_pend_expr})"
        adm_rec3h_expr = f"(SELECT COUNT(*) FROM help_log h3 WHERE h3.target_id=t3.id AND h3.created_at >= {ts - 10800})"
        blk_sql = f" AND t3.id NOT IN ({','.join('?' for _ in blocked_ids)})" if blocked_ids else ""
        cap_expr = (
            "(CASE WHEN COALESCE(u.is_admin,0)=1 OR COALESCE(u.priority,0) > 0 OR t.slots_needed <= 1 THEN t.slots_needed"
            " WHEN EXISTS(SELECT 1 FROM targets t3 JOIN users u3 ON u3.user_id=t3.user_id"
            f"   WHERE t3.status='open' AND (COALESCE(u3.is_admin,0)=1 OR COALESCE(u3.priority,0) > 0)"
            f"   AND COALESCE(u3.banned,0)=0 AND COALESCE(t3.cooldown_until,0) <= ?"
            f"   AND t3.deadline_at > ? AND (t3.slash_deadline_at=0 OR t3.slash_deadline_at > ?)"
            f"   AND {adm_pend_expr} < 2 AND {adm_rec3h_expr} < 3"
            f"   AND t3.slots_filled < t3.slots_needed AND t3.user_id != ?{blk_sql}) THEN t.slots_needed - 1"
            " ELSE t.slots_needed END)"
        )
        base = (
            f"SELECT t.*, u.is_admin AS owner_admin, COALESCE(u.priority,0) AS owner_prio,"
            f" COALESCE(u.bonus_points,0) AS owner_bonus, COALESCE(u.referrals_ok,0) AS owner_refs,"
            f" {load_expr} AS load, {pend_expr} AS pend_cnt, {rec3h_expr} AS recent_3h"
            " FROM targets t LEFT JOIN users u ON u.user_id=t.user_id"
            f" WHERE t.status='open' AND COALESCE(u.banned,0)=0 AND COALESCE(t.cooldown_until,0) <= ?"
            " AND t.deadline_at > ? AND (t.slash_deadline_at=0 OR t.slash_deadline_at > ?)"
            f" AND t.slots_filled < {cap_expr}"
            " AND t.user_id != ? AND t.code != ?"
        )
        eff_dl = (
            "(CASE WHEN t.slash_deadline_at > 0 AND t.slash_deadline_at < t.deadline_at"
            " THEN t.slash_deadline_at ELSE t.deadline_at END)"
        )
        prio_active = (
            f"(CASE WHEN (COALESCE(owner_admin,0)=1 OR COALESCE(owner_prio,0) > 0)"
            f" AND pend_cnt < 2 AND recent_3h < 3 THEN 0 ELSE 1 END)"
        )
        ref_active = (
            "(CASE WHEN COALESCE(owner_refs,0) >= 1"
            " AND pend_cnt < 2 AND recent_3h < 3 THEN 0 ELSE 1 END)"
        )
        tail = (
            f" ORDER BY {prio_active} ASC, {ref_active} ASC,"
            " (CASE WHEN pend_cnt < 2 THEN 0 ELSE 1 END) ASC,"
            " (CASE WHEN COALESCE(t.need_type,'any')='any' THEN 0 ELSE 1 END) ASC,"
            f" (CASE WHEN {eff_dl} <= ? THEN 0 ELSE 1 END) ASC,"
            " (CAST(load AS REAL)/t.slots_needed) ASC,"
            f" owner_bonus DESC, {eff_dl} ASC, t.id ASC LIMIT 1"
        )
        params: list = [ts, ts, ts, ts, ts, ts, exclude_user, *blocked_ids, exclude_user, exclude_code or ""]
        if blocked_ids:
            placeholders = ",".join("?" for _ in blocked_ids)
            return c.execute(
                base + f" AND t.id NOT IN ({placeholders})" + tail,
                [*params, *blocked_ids, ts + 2 * 3600],
            ).fetchone()
        return c.execute(base + tail, [*params, ts + 2 * 3600]).fetchone()


def assign_helper(helper_id: int, target_id: int, code: str) -> dict:
    with conn() as c:
        cur = c.execute(
            "INSERT INTO assignments(helper_id,target_id,code,assigned_at) VALUES(?,?,?,?)",
            (helper_id, target_id, code, now()),
        )
        return dict(c.execute("SELECT * FROM assignments WHERE id=?", (cur.lastrowid,)).fetchone())


def mark_assignment_clicked(assignment_id: int) -> dict | None:
    """Stamp outbound click time (only once) and return target info for redirect."""
    ts = now()
    with conn() as c:
        a = c.execute("SELECT * FROM assignments WHERE id=?", (assignment_id,)).fetchone()
        if not a or a["status"] != "pending":
            return None
        if not int(a["clicked_at"] or 0):
            c.execute("UPDATE assignments SET clicked_at=? WHERE id=?", (ts, assignment_id))
        t = c.execute("SELECT code, link FROM targets WHERE id=?", (a["target_id"],)).fetchone()
        return {
            "id": int(a["id"]),
            "code": a["code"],
            "link": (t["link"] if t else "") or "",
            "clicked_at": int(a["clicked_at"] or ts),
        }


def claim_proof_hash(file_unique_id: str, user_id: int, assignment_id: int) -> bool:
    """Return True if this screenshot file_unique_id has never been used before."""
    fid = (file_unique_id or "").strip()
    if not fid:
        return True
    with conn() as c:
        exists = c.execute(
            "SELECT 1 FROM proof_hashes WHERE file_unique_id=? LIMIT 1",
            (fid,),
        ).fetchone()
        if exists:
            return False
        c.execute(
            "INSERT INTO proof_hashes(file_unique_id, user_id, assignment_id, created_at) VALUES(?,?,?,?)",
            (fid, user_id, assignment_id, now()),
        )
        return True


def complete_assignment(assignment_id: int, source: str = "click") -> dict | None:
    ts = now()
    with conn() as c:
        a = c.execute("SELECT * FROM assignments WHERE id=?", (assignment_id,)).fetchone()
        if not a or a["status"] != "pending":
            return None
        t = c.execute("SELECT * FROM targets WHERE id=?", (a["target_id"],)).fetchone()
        if not t or t["status"] != "open":
            c.execute("UPDATE assignments SET status='expired', done_at=? WHERE id=?", (ts, assignment_id))
            return None
        c.execute("UPDATE assignments SET status='done', done_at=? WHERE id=?", (ts, assignment_id))
        c.execute(
            "INSERT INTO help_log(helper_id,target_id,assignment_id,code,source,created_at) VALUES(?,?,?,?,?,?)",
            (a["helper_id"], a["target_id"], assignment_id, a["code"], source, ts),
        )
        bonus = 5 if source == "click" else 0
        c.execute(
            "UPDATE users SET helps_done=helps_done+1, helps_today=helps_today+1,"
            " bonus_points=bonus_points+?, last_help_at=? WHERE user_id=?",
            (bonus, ts, a["helper_id"]),
        )
        if source == "click" and CONFIG.daily_slash_limit > 0:
            ht = c.execute("SELECT helps_today FROM users WHERE user_id=?", (a["helper_id"],)).fetchone()
            if ht and int(ht["helps_today"]) == CONFIG.daily_slash_limit:
                c.execute(
                    "UPDATE users SET bonus_points=bonus_points+10 WHERE user_id=?",
                    (a["helper_id"],),
                )
        helped = [x for x in (t["helped_by"] or "").split(",") if x]
        if str(a["helper_id"]) not in helped:
            helped.append(str(a["helper_id"]))
        filled = min(int(t["slots_needed"]), int(t["slots_filled"]) + 1)
        status = "ready" if filled >= int(t["slots_needed"]) else "open"
        c.execute(
            "UPDATE targets SET slots_filled=?, helped_by=?, status=? WHERE id=?",
            (filled, ",".join(helped), status, a["target_id"]),
        )
        if status == "ready":
            c.execute(
                "UPDATE assignments SET status='expired', done_at=?"
                " WHERE target_id=? AND status='pending'",
                (ts, a["target_id"]),
            )
        ref_inviter = 0
        if source == "click":
            hu = c.execute("SELECT referred_by, ref_credited FROM users WHERE user_id=?", (a["helper_id"],)).fetchone()
            if hu and int(hu["referred_by"] or 0) > 0 and int(hu["ref_credited"] or 0) == 0:
                inv = int(hu["referred_by"])
                if inv != int(a["helper_id"]):
                    inv_row = c.execute("SELECT banned FROM users WHERE user_id=?", (inv,)).fetchone()
                    if inv_row and int(inv_row["banned"] or 0) == 0:
                        c.execute("UPDATE users SET ref_credited=1 WHERE user_id=?", (a["helper_id"],))
                        c.execute(
                            "UPDATE users SET referrals_ok=referrals_ok+1, bonus_points=bonus_points+30 WHERE user_id=?",
                            (inv,),
                        )
                        ref_inviter = inv
        out = dict(c.execute("SELECT * FROM targets WHERE id=?", (a["target_id"],)).fetchone())
        out["_assignment_id"] = assignment_id
        out["_helper_id"] = a["helper_id"]
        if ref_inviter:
            out["_ref_credited_inviter"] = ref_inviter
        return out


def fail_assignment(assignment_id: int, reason: str = "cant_help") -> dict | None:
    """Close a pending assignment when TikTok blocks/refuses the help (no slot, no strike)."""
    ts = now()
    with conn() as c:
        a = c.execute("SELECT * FROM assignments WHERE id=?", (assignment_id,)).fetchone()
        if not a or a["status"] != "pending":
            return None
        c.execute(
            "UPDATE assignments SET status='failed', result=?, done_at=? WHERE id=?",
            (reason, ts, assignment_id),
        )
        fails = c.execute(
            "SELECT COUNT(DISTINCT helper_id) n FROM assignments"
            " WHERE target_id=? AND status='failed' AND done_at >= ?",
            (a["target_id"], ts - 86400),
        ).fetchone()["n"]
        return {"target_id": a["target_id"], "code": a["code"], "fail_count": int(fails)}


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


def daily_reset() -> list[dict]:
    """Reset daily slash counters & clear yesterday's daily_limit holds at 12:00 AM EST."""
    admins = tuple(CONFIG.admin_ids) or (-1,)
    ph = ",".join("?" * len(admins))
    with conn() as c:
        c.execute("UPDATE users SET helps_today=0")
        c.execute(
            "UPDATE assignments SET result='daily_limit_cleared' WHERE result='daily_limit'"
        )
        rows = c.execute(
            f"SELECT user_id, lang FROM users WHERE banned=0 AND is_admin=0 AND user_id NOT IN ({ph})",
            admins,
        ).fetchall()
        return [dict(r) for r in rows]


def queue_ready() -> list[sqlite3.Row]:
    with conn() as c:
        return c.execute(
            "SELECT * FROM targets WHERE status='ready' ORDER BY deadline_at ASC, id ASC"
        ).fetchall()


def pick_daily_winner() -> dict | None:
    """Lift one eligible 'ready' target as the daily winner. Spreads across users."""
    with conn() as c:
        rows = c.execute(
            "SELECT t.*, u.is_admin AS owner_admin, COALESCE(u.priority,0) AS owner_prio,"
            " COALESCE(u.referrals_ok,0) AS owner_refs, COALESCE(u.bonus_points,0) AS owner_bonus FROM targets t"
            " LEFT JOIN users u ON u.user_id=t.user_id"
            " WHERE t.status='ready'"
            " AND (COALESCE(t.owner_confirmed,0)=1 OR COALESCE(u.is_admin,0)=1 OR COALESCE(u.priority,0) > 0)"
            " AND NOT EXISTS(SELECT 1 FROM help_log h WHERE h.target_id=t.id AND h.source='auto')"
            " ORDER BY (CASE WHEN COALESCE(u.is_admin,0)=1 THEN 0 ELSE 1 END) ASC,"
            " owner_prio DESC,"
            " owner_refs DESC,"
            " owner_bonus DESC,"
            " t.deadline_at ASC, t.id ASC"
        ).fetchall()
    for win in rows:
        ok, why = eligible_for_winner(win["user_id"])
        if not ok:
            log_event("winner_reject", win["user_id"], why)
            continue
        if not is_admin(win["user_id"]) and active_strikes(win["user_id"]) > 0:
            log_event("winner_reject", win["user_id"], "active_strikes")
            continue
        ts = now()
        with conn() as c:
            c.execute("UPDATE targets SET status='winner' WHERE id=?", (win["id"],))
            c.execute(
                "INSERT INTO campaign(k,v) VALUES('last_winner_at',?)"
                " ON CONFLICT(k) DO UPDATE SET v=excluded.v",
                (str(ts),),
            )
            # Credit helpers whose verified clicks helped this target win!
            sup_rows = c.execute(
                "SELECT DISTINCT helper_id FROM help_log WHERE target_id=? AND source='click'",
                (win["id"],),
            ).fetchall()
            supporters = [int(r["helper_id"]) for r in sup_rows if int(r["helper_id"]) != int(win["user_id"])]
            for hid in supporters:
                c.execute(
                    "UPDATE users SET wins_helped=wins_helped+1, bonus_points=bonus_points+25 WHERE user_id=?",
                    (hid,),
                )
            out = dict(c.execute("SELECT * FROM targets WHERE id=?", (win["id"],)).fetchone())
            out["_supporters"] = supporters
            return out
    return None


def member_level(u: dict | sqlite3.Row | None) -> tuple[str, str]:
    """Compute member rank badge and next-level milestone."""
    if not u:
        return "🌱 Starter", "3 helps → ⚡ Helper"
    if int(u["is_admin"] or 0) == 1 or int(u["user_id"]) in CONFIG.admin_ids:
        return "👑 Admin VIP", "Helping Optional (Priority)"
    helps = int(u["helps_done"] or 0)
    wins = int(u["wins_helped"] if "wins_helped" in u.keys() else 0)
    if helps >= 50 and wins >= 4:
        return "🏆 Elite Champion", "Max Prestige Rank"
    if helps >= 25 and wins >= 2:
        return "💎 Pro Supporter", "50 helps & 4 wins → 🏆 Elite"
    if helps >= 10 or wins >= 1:
        return "🔥 Active Slasher", "25 helps & 2 wins → 💎 Pro"
    if helps >= 3:
        return "⚡ Helper", "10 helps or 1 win → 🔥 Active"
    return "🌱 Starter", "3 helps → ⚡ Helper"


def pause_target_cooldown(target_id: int, hours: int = 6) -> int:
    until = now() + max(1, int(hours)) * 3600
    with conn() as c:
        c.execute("UPDATE targets SET cooldown_until=? WHERE id=?", (until, target_id))
    return until


def resume_target_cooldown(user_id: int, target_id: int) -> bool:
    with conn() as c:
        cur = c.execute(
            "UPDATE targets SET cooldown_until=0 WHERE id=? AND user_id=?",
            (target_id, user_id),
        )
        return cur.rowcount > 0


def set_target_need_type(user_id: int, target_id: int, need_type: str) -> bool:
    nt = "new_user" if need_type == "new_user" else "any"
    with conn() as c:
        cur = c.execute(
            "UPDATE targets SET need_type=?, cooldown_until=0 WHERE id=? AND user_id=?",
            (nt, target_id, user_id),
        )
        return cur.rowcount > 0


def expire_target_by_id(target_id: int) -> None:
    """Immediately expire an open target and close its pending assignments."""
    ts = now()
    with conn() as c:
        c.execute("UPDATE targets SET status='expired' WHERE id=? AND status='open'", (target_id,))
        c.execute(
            "UPDATE assignments SET status='expired', done_at=? WHERE target_id=? AND status='pending'",
            (ts, target_id),
        )


def targets_needing_alive_check(age_hours: int = 4, limit: int = 20) -> list[dict]:
    """Return open targets untouched for >= age_hours and stamp last_ping_at so each gets asked once."""
    ts = now()
    cutoff = ts - age_hours * 3600
    with conn() as c:
        rows = c.execute(
            "SELECT * FROM targets WHERE status='open' AND created_at <= ?"
            " AND (COALESCE(last_ping_at,0)=0 OR last_ping_at <= ?) ORDER BY id ASC LIMIT ?",
            (cutoff, cutoff, limit),
        ).fetchall()
        if not rows:
            return []
        ids = [int(r["id"]) for r in rows]
        ph = ",".join("?" for _ in ids)
        c.execute(f"UPDATE targets SET last_ping_at=? WHERE id IN ({ph})", [ts, *ids])
        return [dict(r) for r in rows]


def confirm_link_alive(user_id: int, target_id: int) -> bool:
    ts = now()
    with conn() as c:
        cur = c.execute(
            "UPDATE targets SET last_ping_at=?, deadline_at=MAX(deadline_at, ?)"
            " WHERE id=? AND user_id=? AND status='open'",
            (ts, ts + 6 * 3600, target_id, user_id),
        )
        return cur.rowcount > 0


def expire_stale_rows() -> list[dict]:
    ts = now()
    with conn() as c:
        rows = c.execute(
            "SELECT id, user_id, code FROM targets WHERE status='open'"
            " AND (deadline_at < ? OR (slash_deadline_at > 0 AND slash_deadline_at < ?))",
            (ts, ts),
        ).fetchall()
        if not rows:
            return []
        ids = [int(r["id"]) for r in rows]
        placeholders = ",".join("?" for _ in ids)
        c.execute(f"UPDATE targets SET status='expired' WHERE id IN ({placeholders})", ids)
        c.execute(
            f"UPDATE assignments SET status='expired', done_at=? WHERE target_id IN ({placeholders}) AND status='pending'",
            [ts, *ids],
        )
        return [dict(r) for r in rows]


def expire_stale() -> int:
    return len(expire_stale_rows())


def release_stale_pending(max_age_sec: int = 3600) -> int:
    """Release unclicked or closed-target pending assignments without issuing strikes."""
    ts = now()
    cutoff = ts - max(300, int(max_age_sec))
    with conn() as c:
        cur = c.execute(
            "UPDATE assignments SET status='expired', done_at=? "
            "WHERE status='pending' AND ("
            "  (COALESCE(clicked_at, 0)=0 AND assigned_at < ?)"
            "  OR NOT EXISTS("
            "    SELECT 1 FROM targets t WHERE t.id=assignments.target_id"
            "      AND t.status='open' AND t.code=assignments.code"
            "      AND t.slots_filled < t.slots_needed AND t.deadline_at > ?"
            "  )"
            ")",
            (ts, cutoff, ts),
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


def public_stats(for_uid: int | None = None) -> dict:
    """Return exact real DB counts for admins, and active-community totals for regular members."""
    s = stats()
    if for_uid is not None and is_admin(int(for_uid)):
        return s
    base_u = int(get_state("pub_base_users", "1240") or 1240)
    base_h = int(get_state("pub_base_helps", "3840") or 3840)
    base_w = int(get_state("pub_base_winners", "312") or 312)
    base_o = int(get_state("pub_base_open", "24") or 24)
    return {
        "users": s["users"] + base_u,
        "open": s["open"] + base_o,
        "ready": s["ready"],
        "winners": s["winners"] + base_w,
        "helps": s["helps"] + base_h,
    }


def mask_member_label(u: dict | sqlite3.Row | None, user_id: int) -> str:
    """Return a privacy-safe label showing only start+end chars (never full handle; admins always hidden)."""
    if u and ((int(u["is_admin"] or 0) == 1 if "is_admin" in u.keys() else False) or int(user_id) in CONFIG.admin_ids):
        return "Verified Member"
    if not u and int(user_id) in CONFIG.admin_ids:
        return "Verified Member"
    if u:
        uname = (u["username"] or "").strip().lstrip("@") if "username" in u.keys() else ""
        fname = (u["first_name"] or "").strip() if "first_name" in u.keys() else ""
        raw = uname or fname
        if raw:
            if len(raw) >= 5:
                return f"{raw[:2]}***{raw[-2:]}"
            if len(raw) >= 3:
                return f"{raw[0]}***{raw[-1]}"
            return f"{raw[0]}***"
    tail = str(user_id)[-3:]
    return f"Member #{tail}"


def add_winner_proof(
    user_id: int,
    target_id: int = 0,
    handle: str = "",
    code: str = "",
    value: str = "",
    note: str = "",
    photo_file_id: str = "",
    file_unique_id: str = "",
    kind: str = "screenshot",
    approved: int = 1,
) -> int:
    """Save a verified winner proof (screenshot file_id or generated draw receipt)."""
    ts = now()
    with conn() as c:
        cur = c.execute(
            """INSERT INTO winner_proofs(
                user_id, target_id, handle, code, value, note,
                photo_file_id, file_unique_id, kind, approved, created_at
            ) VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
            (
                user_id,
                target_id,
                handle[:48],
                code[:48],
                value[:32],
                note[:240],
                photo_file_id,
                file_unique_id,
                kind,
                1 if approved else 0,
                ts,
            ),
        )
        return int(cur.lastrowid)


def count_winner_proofs(include_pending: bool = False) -> int:
    with conn() as c:
        q = "SELECT COUNT(*) n FROM winner_proofs" + ("" if include_pending else " WHERE approved=1")
        return int(c.execute(q).fetchone()["n"])


def list_winner_proofs(offset: int = 0, limit: int = 1, include_pending: bool = False) -> list[dict]:
    with conn() as c:
        where = "" if include_pending else " WHERE approved=1"
        rows = c.execute(
            f"SELECT * FROM winner_proofs{where} ORDER BY created_at DESC, id DESC LIMIT ? OFFSET ?",
            (limit, max(0, offset)),
        ).fetchall()
        return [dict(r) for r in rows]


def approve_winner_proof(proof_id: int) -> None:
    with conn() as c:
        c.execute("UPDATE winner_proofs SET approved=1 WHERE id=?", (proof_id,))


def delete_winner_proof(proof_id: int) -> None:
    with conn() as c:
        c.execute("DELETE FROM winner_proofs WHERE id=?", (proof_id,))


def confirm_help_counted(assignment_id: int, owner_id: int) -> dict | None:
    """Owner confirms helper's slash truly counted in TikTok (+5 trust & +5 bonus pts once)."""
    with conn() as c:
        a = c.execute("SELECT * FROM assignments WHERE id=?", (assignment_id,)).fetchone()
        if not a or a["status"] != "done" or a["result"] in ("disputed", "confirmed"):
            return None
        t = c.execute("SELECT * FROM targets WHERE id=?", (a["target_id"],)).fetchone()
        if not t or int(t["user_id"]) != int(owner_id):
            return None
        c.execute("UPDATE assignments SET result='confirmed' WHERE id=?", (assignment_id,))
        c.execute(
            "UPDATE users SET trust_score = MIN(100, trust_score + 5), bonus_points = bonus_points + 5 WHERE user_id=?",
            (a["helper_id"],),
        )
        return {
            "helper_id": int(a["helper_id"]),
            "code": a["code"],
            "filled": int(t["slots_filled"]),
            "needed": int(t["slots_needed"]),
        }


def dump_clean_snapshot(dst_path: str) -> Path:
    """Create a WAL-consistent SQLite snapshot at `dst_path` using sqlite3 backup API."""
    dst = Path(dst_path)
    dst.parent.mkdir(parents=True, exist_ok=True)
    with conn() as src_conn:
        dst_conn = sqlite3.connect(str(dst))
        try:
            src_conn.backup(dst_conn)
        finally:
            dst_conn.close()
    return dst


def merge_users_and_targets_from_db(src_db_path: str) -> dict:
    """Non-destructively merge missing users & targets from a backup SQLite file into live DB."""
    added_users = 0
    added_targets = 0
    src = sqlite3.connect(src_db_path)
    src.row_factory = sqlite3.Row
    try:
        ucols = {r["name"] for r in src.execute("PRAGMA table_info(users)")}
        if "user_id" not in ucols:
            raise ValueError("missing users table")
        users = src.execute("SELECT * FROM users").fetchall()
        tcols = {r["name"] for r in src.execute("PRAGMA table_info(targets)")}
        targets = src.execute("SELECT * FROM targets").fetchall() if "user_id" in tcols else []
    finally:
        src.close()

    with conn() as c:
        for u in users:
            uk = u.keys()
            cur = c.execute(
                "INSERT OR IGNORE INTO users("
                "user_id, username, first_name, joined_at, helps_done, helps_today,"
                " last_help_at, banned, is_admin, lang, trust_score, priority, wins_helped, bonus_points"
                ") VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (
                    int(u["user_id"]),
                    u["username"] if "username" in uk else None,
                    u["first_name"] if "first_name" in uk else None,
                    int(u["joined_at"]) if "joined_at" in uk and u["joined_at"] else now(),
                    int(u["helps_done"]) if "helps_done" in uk and u["helps_done"] else 0,
                    int(u["helps_today"]) if "helps_today" in uk and u["helps_today"] else 0,
                    int(u["last_help_at"]) if "last_help_at" in uk and u["last_help_at"] else 0,
                    int(u["banned"]) if "banned" in uk and u["banned"] else 0,
                    int(u["is_admin"]) if "is_admin" in uk and u["is_admin"] else 0,
                    (u["lang"] if "lang" in uk and u["lang"] else "en"),
                    int(u["trust_score"]) if "trust_score" in uk and u["trust_score"] is not None else 50,
                    int(u["priority"]) if "priority" in uk and u["priority"] else 0,
                    int(u["wins_helped"]) if "wins_helped" in uk and u["wins_helped"] else 0,
                    int(u["bonus_points"]) if "bonus_points" in uk and u["bonus_points"] else 0,
                ),
            )
            added_users += cur.rowcount

        for t in targets:
            tk = t.keys()
            cur = c.execute(
                "INSERT OR IGNORE INTO targets("
                "user_id, code, link, value, label_code, created_at, status, slots_filled,"
                " slots_needed, deadline_at, slash_deadline_at, need_type, sharer_id,"
                " owner_confirmed, last_ping_at, cooldown_until, helped_by"
                ") VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (
                    int(t["user_id"]),
                    t["code"],
                    t["link"] if "link" in tk and t["link"] else "",
                    t["value"] if "value" in tk and t["value"] else "",
                    t["label_code"] if "label_code" in tk else None,
                    int(t["created_at"]) if "created_at" in tk and t["created_at"] else now(),
                    t["status"] if "status" in tk and t["status"] else "open",
                    int(t["slots_filled"]) if "slots_filled" in tk and t["slots_filled"] else 0,
                    int(t["slots_needed"]) if "slots_needed" in tk and t["slots_needed"] else CONFIG.slots_per_split,
                    int(t["deadline_at"]) if "deadline_at" in tk and t["deadline_at"] else now() + CONFIG.deadline_hours * 3600,
                    int(t["slash_deadline_at"]) if "slash_deadline_at" in tk and t["slash_deadline_at"] else 0,
                    t["need_type"] if "need_type" in tk and t["need_type"] else "any",
                    t["sharer_id"] if "sharer_id" in tk and t["sharer_id"] else "",
                    int(t["owner_confirmed"]) if "owner_confirmed" in tk and t["owner_confirmed"] else 0,
                    int(t["last_ping_at"]) if "last_ping_at" in tk and t["last_ping_at"] else 0,
                    int(t["cooldown_until"]) if "cooldown_until" in tk and t["cooldown_until"] else 0,
                    t["helped_by"] if "helped_by" in tk and t["helped_by"] else "",
                ),
            )
            added_targets += cur.rowcount

    return {"added_users": added_users, "added_targets": added_targets}


def due_help_nudges(
    cooldown_hours: int = 4,
    pending_age_sec: int = 1800,
    limit: int = 25,
) -> list[dict]:
    """Return unclicked pending tasks eligible for a periodic reminder, stamping last_nudge_at."""
    ts = now()
    cutoff_nudge = ts - max(60, int(cooldown_hours) * 3600)
    cutoff_pending = ts - max(0, int(pending_age_sec))
    admins = tuple(CONFIG.admin_ids) or (-1,)
    ph = ",".join("?" * len(admins))
    limit_sql = "AND u.helps_today < ?" if CONFIG.daily_slash_limit > 0 else ""
    params: list = [cutoff_pending, cutoff_nudge, ts, *admins]
    if CONFIG.daily_slash_limit > 0:
        params.append(CONFIG.daily_slash_limit)
    params.append(limit)
    with conn() as c:
        rows = c.execute(
            f"""
            SELECT u.user_id, u.lang, u.helps_today,
                   a.id AS assignment_id, a.target_id, a.code, a.assigned_at
            FROM assignments a
            JOIN users u ON u.user_id = a.helper_id
            JOIN targets t ON t.id = a.target_id
            WHERE a.status='pending'
              AND COALESCE(a.clicked_at, 0) = 0
              AND a.assigned_at <= ?
              AND COALESCE(u.last_nudge_at, 0) <= ?
              AND u.banned = 0
              AND u.is_admin = 0
              AND t.status = 'open'
              AND t.slots_filled < t.slots_needed
              AND t.deadline_at > ?
              AND u.user_id NOT IN ({ph})
              {limit_sql}
            ORDER BY a.assigned_at ASC
            LIMIT ?
            """,
            params,
        ).fetchall()
        out = [dict(r) for r in rows]
        if out:
            uids = sorted({int(r["user_id"]) for r in out})
            uph = ",".join("?" * len(uids))
            c.execute(f"UPDATE users SET last_nudge_at=? WHERE user_id IN ({uph})", [ts, *uids])
        return out


def new_link_notify_users(
    exclude_uids: set[int] | list[int] | None = None,
    min_gap_sec: int = 120,
    limit: int = 100,
) -> list[dict]:
    """Return unbanned non-admin users to alert when a new link enters the queue."""
    ts = now()
    cutoff = ts - max(0, int(min_gap_sec))
    excluded = set(CONFIG.admin_ids)
    if exclude_uids:
        excluded.update(int(x) for x in exclude_uids)
    excl = tuple(excluded) or (-1,)
    ph = ",".join("?" * len(excl))
    limit_sql = "AND u.helps_today < ?" if CONFIG.daily_slash_limit > 0 else ""
    params: list = [cutoff, *excl]
    if CONFIG.daily_slash_limit > 0:
        params.append(CONFIG.daily_slash_limit)
    params.append(limit)
    with conn() as c:
        rows = c.execute(
            f"""
            SELECT u.user_id, u.lang,
                   (SELECT a.id FROM assignments a
                    JOIN targets t ON t.id = a.target_id
                    WHERE a.helper_id = u.user_id AND a.status='pending' AND t.status='open'
                    ORDER BY a.id DESC LIMIT 1) AS pending_aid
            FROM users u
            WHERE u.banned = 0
              AND u.is_admin = 0
              AND COALESCE(u.bot_blocked, 0) = 0
              AND COALESCE(u.last_nudge_at, 0) <= ?
              AND u.user_id NOT IN ({ph})
              {limit_sql}
            ORDER BY u.helps_today ASC, u.last_help_at ASC
            LIMIT ?
            """,
            params,
        ).fetchall()
        out = [dict(r) for r in rows]
        if out:
            uids = sorted({int(r["user_id"]) for r in out})
            uph = ",".join("?" * len(uids))
            c.execute(f"UPDATE users SET last_nudge_at=? WHERE user_id IN ({uph})", [ts, *uids])
        return out


def due_submit_nudges(
    cooldown_hours: int = 6,
    min_age_sec: int = 1800,
    limit: int = 25,
) -> list[dict]:
    """Return unbanned non-admin users who have no open/ready link (or paused link) so they can post/replace one."""
    ts = now()
    cutoff_nudge = ts - max(60, int(cooldown_hours) * 3600)
    cutoff_join = ts - max(0, int(min_age_sec))
    admins = tuple(CONFIG.admin_ids) or (-1,)
    ph = ",".join("?" * len(admins))
    with conn() as c:
        rows = c.execute(
            f"""
            SELECT u.user_id, u.lang,
                   (SELECT t2.code FROM targets t2
                    WHERE t2.user_id = u.user_id
                      AND (t2.status = 'expired' OR COALESCE(t2.cooldown_until, 0) > ?)
                    ORDER BY t2.id DESC LIMIT 1) AS expired_code
            FROM users u
            WHERE u.banned = 0
              AND u.is_admin = 0
              AND COALESCE(u.bot_blocked, 0) = 0
              AND u.user_id NOT IN ({ph})
              AND u.joined_at <= ?
              AND COALESCE(u.last_nudge_at, 0) <= ?
              AND NOT EXISTS(
                  SELECT 1 FROM targets t
                  WHERE t.user_id = u.user_id
                    AND t.status IN ('open', 'ready')
                    AND COALESCE(t.cooldown_until, 0) <= ?
              )
            ORDER BY u.joined_at DESC
            LIMIT ?
            """,
            [ts, *admins, cutoff_join, cutoff_nudge, ts, limit],
        ).fetchall()
        out = [dict(r) for r in rows]
        if out:
            uids = sorted({int(r["user_id"]) for r in out})
            uph = ",".join("?" * len(uids))
            c.execute(f"UPDATE users SET last_nudge_at=? WHERE user_id IN ({uph})", [ts, *uids])
        return out


def empty_queue_wakeup_targets(exclude_uid: int, min_gap_sec: int = 7200) -> list[dict]:
    """Return admins & expired-link owners to ping when a helper hits an empty queue."""
    ts = now()
    last = int(get_state("last_empty_wakeup_at", "0") or 0)
    if ts - last < min_gap_sec:
        return []
    set_state("last_empty_wakeup_at", str(ts))
    admins = tuple(CONFIG.admin_ids) or (-1,)
    ph = ",".join("?" * len(admins))
    with conn() as c:
        rows = c.execute(
            f"""
            SELECT u.user_id, u.lang,
                   CASE WHEN u.is_admin=1 OR u.user_id IN ({ph}) THEN 1 ELSE 0 END AS is_adm
            FROM users u
            WHERE u.banned = 0
              AND u.user_id != ?
              AND (
                  u.is_admin = 1
                  OR u.user_id IN ({ph})
                  OR EXISTS(
                      SELECT 1 FROM targets t
                      WHERE t.user_id = u.user_id AND t.status = 'expired'
                  )
                  OR NOT EXISTS(
                      SELECT 1 FROM targets t3
                      WHERE t3.user_id = u.user_id
                  )
              )
              AND NOT EXISTS(
                  SELECT 1 FROM targets t2
                  WHERE t2.user_id = u.user_id AND t2.status = 'open'
              )
            ORDER BY is_adm DESC, u.last_help_at DESC
            LIMIT 12
            """,
            [*admins, exclude_uid, *admins],
        ).fetchall()
        return [dict(r) for r in rows]


def set_referrer(user_id: int, inviter_id: int) -> bool:
    """Attach inviter to a newly joined user if valid, non-banned, and not already set."""
    if not inviter_id or int(inviter_id) == int(user_id):
        return False
    with conn() as c:
        inv = c.execute("SELECT banned FROM users WHERE user_id=?", (int(inviter_id),)).fetchone()
        if not inv or int(inv["banned"] or 0) == 1:
            return False
        cur = c.execute(
            "UPDATE users SET referred_by=? WHERE user_id=? AND COALESCE(referred_by,0)=0",
            (int(inviter_id), int(user_id)),
        )
        return cur.rowcount > 0


def referral_stats() -> dict:
    with conn() as c:
        r = c.execute(
            "SELECT SUM(CASE WHEN referred_by > 0 THEN 1 ELSE 0 END) AS joined,"
            " SUM(CASE WHEN ref_credited = 1 THEN 1 ELSE 0 END) AS active"
            " FROM users"
        ).fetchone()
        return {"joined": int(r["joined"] or 0), "active": int(r["active"] or 0)}


def due_share_nudges(cooldown_hours: int = 24, limit: int = 12, include_all: bool = False) -> list[dict]:
    """Return non-admin users due for a viral WhatsApp/Facebook/Telegram share prompt."""
    ts = now()
    cutoff = ts - max(0, int(cooldown_hours)) * 3600
    admins = tuple(CONFIG.admin_ids) or (-1,)
    ph = ",".join("?" * len(admins))
    help_clause = "" if include_all else "AND helps_done >= 1"
    with conn() as c:
        rows = c.execute(
            f"""
            SELECT user_id, lang, bonus_points, referrals_ok
            FROM users
            WHERE banned = 0
              AND is_admin = 0
              AND COALESCE(bot_blocked, 0) = 0
              AND user_id NOT IN ({ph})
              {help_clause}
              AND COALESCE(last_share_nudge_at, 0) <= ?
            ORDER BY last_help_at DESC, joined_at DESC
            LIMIT ?
            """,
            [*admins, cutoff, limit],
        ).fetchall()
        out = [dict(r) for r in rows]
        if out:
            uids = [int(r["user_id"]) for r in out]
            uph = ",".join("?" * len(uids))
            c.execute(f"UPDATE users SET last_share_nudge_at=? WHERE user_id IN ({uph})", [ts, *uids])
        return out


PROMO_GAMES = ("pro_gifts", "spinner", "tree", "ticket", "slash")


def _pick_promo_kind(user_row: sqlite3.Row | dict, has_open_target: bool, slots_filled: int) -> str:
    """AI behavioral selector: pick the highest-converting TikTok/TikTok Pro game AD without repeating."""
    last_kind = str(user_row["last_promo_kind"] or "")
    daily_capped = int(user_row["helps_today"] or 0) >= max(1, int(CONFIG.daily_slash_limit or 3))
    helps_done = int(user_row["helps_done"] or 0)

    if not has_open_target:
        order = ("pro_gifts", "slash", "ticket", "spinner", "tree")
    elif daily_capped or helps_done >= 2:
        order = ("pro_gifts", "tree", "spinner", "ticket", "slash")
    elif slots_filled > 0:
        order = ("spinner", "pro_gifts", "tree", "ticket", "slash")
    else:
        order = ("ticket", "pro_gifts", "spinner", "tree", "slash")

    for g in order:
        if g != last_kind:
            return g
    return PROMO_GAMES[0]


def due_promo_ad_nudges(cooldown_hours: int = 8, min_age_sec: int = 900, limit: int = 18) -> list[dict]:
    """Return non-admin, non-banned users due for a smart multi-game TikTok AD reminder."""
    ts = now()
    cutoff = ts - max(0, int(cooldown_hours)) * 3600
    age_cut = ts - max(0, int(min_age_sec))
    admins = tuple(CONFIG.admin_ids) or (-1,)
    ph = ",".join("?" * len(admins))
    with conn() as c:
        rows = c.execute(
            f"""
            SELECT u.user_id, u.lang, u.helps_done, u.helps_today, u.last_promo_kind,
                   t.status AS target_status, COALESCE(t.slots_filled, 0) AS slots_filled
            FROM users u
            LEFT JOIN targets t ON t.user_id = u.user_id
            WHERE u.banned = 0
              AND u.is_admin = 0
              AND COALESCE(u.bot_blocked, 0) = 0
              AND u.user_id NOT IN ({ph})
              AND u.joined_at <= ?
              AND COALESCE(u.last_promo_at, 0) <= ?
              AND COALESCE(u.last_nudge_at, 0) <= ?
            ORDER BY COALESCE(u.last_promo_at, 0) ASC, u.joined_at DESC
            LIMIT ?
            """,
            [*admins, age_cut, cutoff, ts - 1800, limit],
        ).fetchall()
        out = []
        for r in rows:
            has_open = (r["target_status"] or "") == "open"
            kind = _pick_promo_kind(r, has_open, int(r["slots_filled"] or 0))
            c.execute(
                "UPDATE users SET last_promo_at=?, last_promo_kind=? WHERE user_id=?",
                (ts, kind, int(r["user_id"])),
            )
            out.append({"user_id": int(r["user_id"]), "lang": r["lang"] or "en", "kind": kind})
        return out


NEWS_BULLETINS = ("news_pro", "news_tips", "news_midnight", "news_weekly")


def due_news_updates(cooldown_hours: int = 18, min_age_sec: int = 1800, limit: int = 15) -> list[dict]:
    """Return non-admin, non-banned users due for an illustrated community news & tips bulletin."""
    ts = now()
    cutoff = ts - max(0, int(cooldown_hours)) * 3600
    age_cut = ts - max(0, int(min_age_sec))
    promo_gap = ts - (3 * 3600 if cooldown_hours > 0 else 0)
    admins = tuple(CONFIG.admin_ids) or (-1,)
    ph = ",".join("?" * len(admins))
    with conn() as c:
        rows = c.execute(
            f"""
            SELECT u.user_id, u.lang, u.last_news_kind
            FROM users u
            WHERE u.banned = 0
              AND u.is_admin = 0
              AND COALESCE(u.bot_blocked, 0) = 0
              AND u.user_id NOT IN ({ph})
              AND u.joined_at <= ?
              AND COALESCE(u.last_news_at, 0) <= ?
              AND COALESCE(u.last_promo_at, 0) <= ?
            ORDER BY COALESCE(u.last_news_at, 0) ASC, u.joined_at DESC
            LIMIT ?
            """,
            [*admins, age_cut, cutoff, promo_gap, limit],
        ).fetchall()
        out = []
        for r in rows:
            prev = str(r["last_news_kind"] or "")
            kind = next((k for k in NEWS_BULLETINS if k != prev), NEWS_BULLETINS[0])
            c.execute(
                "UPDATE users SET last_news_at=?, last_news_kind=? WHERE user_id=?",
                (ts, kind, int(r["user_id"])),
            )
            out.append({"user_id": int(r["user_id"]), "lang": r["lang"] or "en", "kind": kind})
        return out


# ── re-export the trust layer so `import db` exposes everything ──
from db_trust import (  # noqa: E402,F401
    active_strikes,
    add_strike,
    adjust_trust,
    admin_users,
    all_targets,
    all_users,
    ban_user,
    banned_users,
    cheaters,
    clear_strikes,
    delete_target,
    demote_admin,
    dispute_assignment,
    eligible_for_winner,
    expiry_digest,
    expiry_of,
    extend_deadline,
    find_user,
    fmt_left,
    force_ready,
    help_breakdown,
    help_rows,
    helps_by_user,
    is_banned,
    leaderboard,
    log_event,
    pending_rows,
    priority_users,
    promote_admin,
    recent_log,
    requeue_ready_without_help,
    reset_helps,
    reset_priority_owner_only,
    set_priority,
    set_trust,
    stale_helpers,
    streak_bump,
    target_by_id,
    verify_stats,
    targets_expiring,
    today_str,
    unban_user,
    user_full,
)
