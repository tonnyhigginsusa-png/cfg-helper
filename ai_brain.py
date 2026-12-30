"""Adaptive Autopilot & Anti-Cheat Brain.

Deterministic, transparent, zero-external-API moderation & queue optimizer:
- Computes per-user `trust_score` (0..100) from real dwell time, disputes, and strikes.
- Releases stale pending assignments (>4h) and auto-expires dead links (>=3 block reports).
- Decays 1 old strike after sustained clean helping (`trust_score >= 70`).
- Auto-tunes `ai_fast_sec` (7..14s) and `proof_mode` when `ai_autopilot=1` based on 24h pool health.
- Flags/bans chronic cheaters (`trust_score <= 10`) and detects abusive fake-dispute owners.
"""

from __future__ import annotations

import time

import db
from config import CONFIG


def is_autopilot() -> bool:
    return db.get_state("ai_autopilot", "1") == "1"


def is_growth_auto() -> bool:
    return db.get_state("ai_growth_auto", "1") == "1"


def is_promo_ads_auto() -> bool:
    return db.get_state("ai_promo_ads", "1") == "1"


def is_news_auto() -> bool:
    return db.get_state("ai_news_auto", "1") == "1"


def fast_click_seconds() -> int:
    raw = db.get_state("ai_fast_sec", "8") or "8"
    try:
        return max(5, min(20, int(raw)))
    except ValueError:
        return 8


def stale_hours() -> int:
    raw = db.get_state("ai_stale_hours", "4") or "4"
    try:
        return max(1, min(24, int(raw)))
    except ValueError:
        return 4


def _get_state_c(c, k: str, default: str = "") -> str:
    r = c.execute("SELECT v FROM campaign WHERE k=?", (k,)).fetchone()
    return r["v"] if r and r["v"] is not None else default


def _set_state_c(c, k: str, v: str) -> None:
    c.execute(
        "INSERT INTO campaign(k,v) VALUES(?,?) ON CONFLICT(k) DO UPDATE SET v=excluded.v",
        (k, v),
    )


def run_cycle(force: bool = False) -> dict:
    """Run one AI Brain moderation & self-tuning pass. Returns {actions, notices}."""
    ts = db.now()
    last = int(db.get_state("ai_last_run", "0") or 0)
    if not force and ts - last < 300:
        return {"actions": [], "notices": []}
    db.set_state("ai_last_run", str(ts))

    actions: list[str] = []
    notices: list[tuple[int, str]] = []
    autopilot = is_autopilot()
    fsec = fast_click_seconds()
    shrs = stale_hours()

    with db.conn() as c:
        # 1. Release stale pending tasks so targets aren't frozen
        stale_cut = ts - shrs * 3600
        stale_cur = c.execute(
            "UPDATE assignments SET status='expired', done_at=?"
            " WHERE status='pending' AND assigned_at < ?",
            (ts, stale_cut),
        )
        if stale_cur.rowcount:
            msg = f"released {stale_cur.rowcount} stale pending task(s) (>{shrs}h)"
            actions.append(msg)
            c.execute(
                "INSERT INTO bot_log(kind,user_id,detail,created_at) VALUES(?,?,?,?)",
                ("ai_action", None, msg, ts),
            )

        # 2. Auto-expire open targets with >= 2 distinct helper fail reports in 24h
        if autopilot:
            dead_rows = c.execute(
                "SELECT t.id, t.user_id, t.code, COUNT(DISTINCT a.helper_id) AS fails"
                " FROM targets t JOIN assignments a ON a.target_id=t.id"
                " WHERE t.status='open' AND a.status='failed' AND a.done_at >= ?"
                " AND a.result='cant_help'"
                " GROUP BY t.id HAVING fails >= 3",
                (ts - 86400,),
            ).fetchall()
            for r in dead_rows:
                c.execute("UPDATE targets SET status='expired' WHERE id=?", (r["id"],))
                c.execute(
                    "UPDATE assignments SET status='expired', done_at=?"
                    " WHERE target_id=? AND status='pending'",
                    (ts, r["id"]),
                )
                msg = f"expired dead link {r['code']} ({r['fails']} block reports)"
                actions.append(msg)
                c.execute(
                    "INSERT INTO bot_log(kind,user_id,detail,created_at) VALUES(?,?,?,?)",
                    ("ai_action", r["user_id"], msg, ts),
                )
                notices.append((
                    int(r["user_id"]),
                    f"⚠️ Your link (<code>{r['code']}</code>) was reported unavailable by {r['fails']} members, so the system paused it. Paste a fresh TikTok share link to re-enter!",
                ))

        # 3. Reward clean, undisputed helps > 1h old with +3 trust (idempotent via result='trust_ok')
        clean_rows = c.execute(
            "SELECT id, helper_id FROM assignments"
            " WHERE status='done' AND (result='' OR result='success')"
            " AND (done_at - assigned_at) >= ? AND done_at <= ?",
            (fsec, ts - 3600),
        ).fetchall()
        for cr in clean_rows:
            c.execute("UPDATE assignments SET result='trust_ok' WHERE id=?", (cr["id"],))
            c.execute(
                "UPDATE users SET trust_score = MIN(100, trust_score + 3) WHERE user_id=?",
                (cr["helper_id"],),
            )

        # 4. Strike rehabilitation: decay 1 active strike for reformed helpers (trust >= 70 & 8+ helps & no strikes in 24h)
        rehab_rows = c.execute(
            "SELECT u.user_id FROM users u"
            " WHERE u.banned=0 AND u.trust_score >= 70 AND u.helps_done >= 8"
            " AND EXISTS(SELECT 1 FROM strikes s WHERE s.user_id=u.user_id AND s.active=1)"
            " AND NOT EXISTS(SELECT 1 FROM strikes s2 WHERE s2.user_id=u.user_id AND s2.created_at >= ?)",
            (ts - 86400,),
        ).fetchall()
        for rr in rehab_rows:
            oldest = c.execute(
                "SELECT id FROM strikes WHERE user_id=? AND active=1 ORDER BY id ASC LIMIT 1",
                (rr["user_id"],),
            ).fetchone()
            if oldest:
                c.execute("UPDATE strikes SET active=0 WHERE id=?", (oldest["id"],))
                msg = f"rehabilitated user {rr['user_id']} (-1 old strike)"
                actions.append(msg)
                c.execute(
                    "INSERT INTO bot_log(kind,user_id,detail,created_at) VALUES(?,?,?,?)",
                    ("ai_action", rr["user_id"], msg, ts),
                )

        # 5. Autopilot chronic-cheater ban & owner dispute-abuse detection
        if autopilot:
            low_trust = c.execute(
                "SELECT user_id FROM users"
                " WHERE banned=0 AND is_admin=0 AND COALESCE(priority,0)=0 AND trust_score <= 10"
            ).fetchall()
            for lr in low_trust:
                uid = int(lr["user_id"])
                if uid in CONFIG.admin_ids:
                    continue
                c.execute("UPDATE users SET banned=1 WHERE user_id=?", (uid,))
                c.execute(
                    "UPDATE assignments SET status='skipped', done_at=? WHERE helper_id=? AND status='pending'",
                    (ts, uid),
                )
                msg = f"auto-banned user {uid} (trust<=10)"
                actions.append(msg)
                c.execute(
                    "INSERT INTO bot_log(kind,user_id,detail,created_at) VALUES(?,?,?,?)",
                    ("ai_action", uid, msg, ts),
                )
                notices.append((uid, "⛔ You were automatically banned by anti-cheat due to repeated violations."))

            abusive_owners = c.execute(
                "SELECT t.user_id, COUNT(*) AS disp, u.helps_done"
                " FROM assignments a JOIN targets t ON t.id=a.target_id"
                " JOIN users u ON u.user_id=t.user_id"
                " WHERE a.result='disputed' AND a.done_at >= ?"
                " AND u.banned=0 AND u.is_admin=0"
                " GROUP BY t.user_id HAVING disp >= 3",
                (ts - 2 * 86400,),
            ).fetchall()
            for ao in abusive_owners:
                uid = int(ao["user_id"])
                already = c.execute(
                    "SELECT 1 FROM bot_log WHERE kind='ai_dispute_flag' AND user_id=? AND created_at >= ?",
                    (uid, ts - 86400),
                ).fetchone()
                if not already and int(ao["helps_done"]) == 0:
                    c.execute(
                        "UPDATE users SET trust_score = MAX(0, trust_score - 20) WHERE user_id=?",
                        (uid,),
                    )
                    msg = f"flagged owner {uid} for dispute abuse ({ao['disp']} disputes, 0 helps)"
                    actions.append(msg)
                    c.execute(
                        "INSERT INTO bot_log(kind,user_id,detail,created_at) VALUES(?,?,?,?)",
                        ("ai_dispute_flag", uid, msg, ts),
                    )
                    for adm in CONFIG.admin_ids:
                        notices.append((adm, f"🛡 Guard Alert: user <code>{uid}</code> filed {ao['disp']} disputes with 0 helps."))

            # 6. Self-tuning thresholds from 24h telemetry
            stats24 = c.execute(
                "SELECT COUNT(*) AS total,"
                " SUM(CASE WHEN result='disputed' THEN 1 ELSE 0 END) AS disp"
                " FROM assignments WHERE status='done' AND done_at >= ?",
                (ts - 86400,),
            ).fetchone()
            fast24 = c.execute(
                "SELECT COUNT(*) n FROM strikes WHERE kind='too_fast' AND created_at >= ?",
                (ts - 86400,),
            ).fetchone()["n"]

            total24 = int(stats24["total"] or 0)
            disp24 = int(stats24["disp"] or 0)
            if total24 >= 5:
                rate = disp24 / total24
                cur_proof = _get_state_c(c, "proof_mode", "0") == "1"
                if rate >= 0.25 and not cur_proof:
                    _set_state_c(c, "proof_mode", "1")
                    msg = f"enabled screenshot proof (24h dispute rate {round(rate*100)}%)"
                    actions.append(msg)
                    c.execute(
                        "INSERT INTO bot_log(kind,user_id,detail,created_at) VALUES(?,?,?,?)",
                        ("ai_action", None, msg, ts),
                    )
                elif rate < 0.05 and total24 >= 12 and cur_proof:
                    _set_state_c(c, "proof_mode", "0")
                    msg = "relaxed screenshot proof to fast mode (clean 24h pool)"
                    actions.append(msg)
                    c.execute(
                        "INSERT INTO bot_log(kind,user_id,detail,created_at) VALUES(?,?,?,?)",
                        ("ai_action", None, msg, ts),
                    )

            new_fsec = fsec
            if int(fast24) >= 3 and fsec < 14:
                new_fsec = fsec + 1
            elif int(fast24) == 0 and disp24 == 0 and total24 >= 10 and fsec > 7:
                new_fsec = fsec - 1
            if new_fsec != fsec:
                _set_state_c(c, "ai_fast_sec", str(new_fsec))
                msg = f"tuned fast-click guard {fsec}s -> {new_fsec}s"
                actions.append(msg)
                c.execute(
                    "INSERT INTO bot_log(kind,user_id,detail,created_at) VALUES(?,?,?,?)",
                    ("ai_action", None, msg, ts),
                )

    return {"actions": actions, "notices": notices}


def ai_summary() -> dict:
    ts = db.now()
    with db.conn() as c:
        u = c.execute(
            "SELECT COUNT(*) AS total,"
            " COALESCE(AVG(trust_score), 50) AS avg_trust,"
            " SUM(CASE WHEN trust_score >= 70 AND banned=0 THEN 1 ELSE 0 END) AS trusted,"
            " SUM(CASE WHEN trust_score <= 30 AND banned=0 THEN 1 ELSE 0 END) AS risky,"
            " SUM(CASE WHEN banned=1 THEN 1 ELSE 0 END) AS banned"
            " FROM users"
        ).fetchone()
        s24 = c.execute(
            "SELECT COUNT(*) AS total,"
            " SUM(CASE WHEN result='disputed' THEN 1 ELSE 0 END) AS disp"
            " FROM assignments WHERE status='done' AND done_at >= ?",
            (ts - 86400,),
        ).fetchone()
        logs = c.execute(
            "SELECT created_at, user_id, detail FROM bot_log"
            " WHERE kind IN ('ai_action', 'ai_dispute_flag') ORDER BY id DESC LIMIT 8"
        ).fetchall()
    total24 = int(s24["total"] or 0)
    disp24 = int(s24["disp"] or 0)
    refs = db.referral_stats()
    return {
        "autopilot": is_autopilot(),
        "growth_auto": is_growth_auto(),
        "promo_ads_auto": is_promo_ads_auto(),
        "news_auto": is_news_auto(),
        "public_channel": db.get_state("public_channel", "") or "",
        "tracker_live": bool(CONFIG.tracker_base_url),
        "fast_sec": fast_click_seconds(),
        "stale_hours": stale_hours(),
        "proof_mode": db.get_state("proof_mode", "0") == "1",
        "avg_trust": round(float(u["avg_trust"] or 50)),
        "trusted": int(u["trusted"] or 0),
        "risky": int(u["risky"] or 0),
        "banned": int(u["banned"] or 0),
        "refs_joined": refs["joined"],
        "refs_active": refs["active"],
        "total24": total24,
        "disp24": disp24,
        "disp_pct": round(100 * disp24 / total24) if total24 else 0,
        "last_run": int(db.get_state("ai_last_run", "0") or 0),
        "recent": [dict(r) for r in logs],
    }
