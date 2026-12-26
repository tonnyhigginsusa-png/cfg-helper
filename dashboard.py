"""Admin console — clear, verified, complete.

Views (all edit the same message):

  adm:home              main menu
  adm:ov                plain overview + verification summary
  adm:vf                verification: real taps vs bot auto-confirm, pending
  adm:tg:<status>       targets (open / ready / winner / expired / all)
  adm:t:<id>            target card: slots, helps, per-help source, admin actions
  adm:us                users
  adm:u:<id>            user card: stats, target, actions
  adm:ch                cheaters
  adm:lb                leaderboard
  adm:pe                pending / stale helpers
  adm:lg                event log
  adm:admins            admin list
"""

from __future__ import annotations

import html
import time

from aiogram import Router, F
from aiogram.exceptions import TelegramBadRequest
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup

import db
from config import CONFIG

router = Router(name="dashboard")


def admin_only(user_id: int) -> bool:
    return user_id in CONFIG.admin_ids or db.is_admin(user_id)


def _b(text: str, data: str) -> InlineKeyboardButton:
    return InlineKeyboardButton(text=text, callback_data=data)


async def _answer(cb: CallbackQuery, text: str | None = None, show_alert: bool = False) -> None:
    try:
        await cb.answer(text, show_alert=show_alert)
    except TelegramBadRequest:
        pass


async def _edit(cb: CallbackQuery, text: str, reply_markup=None) -> None:
    try:
        await cb.message.edit_text(text, reply_markup=reply_markup)
    except TelegramBadRequest as exc:
        if "message is not modified" not in str(exc):
            raise


def _name(r) -> str:
    n = r["username"] or r["first_name"]
    return html.escape(str(n)) if n else str(r["user_id"])


def _src_label(n_click: int, n_auto: int) -> str:
    """Human label for how much of the help is real."""
    if n_click == 0 and n_auto == 0:
        return "no help yet"
    if n_auto == 0:
        return f"✅ {n_click} real click(s)"
    if n_click == 0:
        return f"⚠️ 0 real clicks · {n_auto} bot auto-filled (not verified)"
    return f"✅ {n_click} real click(s) · ⚠️ {n_auto} auto (not verified)"


# ───────────────────────────── menu ─────────────────────────────


def kb_home() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [_b("📊 Status", "adm:ov"), _b("✅ Verification", "adm:vf")],
            [_b("🎯 Targets", "adm:tg:open"), _b("👥 Users", "adm:us")],
            [_b("🏆 Leaderboard", "adm:lb"), _b("🚫 Cheaters", "adm:ch")],
            [_b("⏳ Pending", "adm:pe"), _b("🧾 Log", "adm:lg")],
            [_b("🛡 Admins", "adm:admins"), _b("🔄 Refresh", "adm:ov")],
        ]
    )


# ───────────────────────────── status ─────────────────────────────


def build_overview() -> str:
    s = db.stats()
    v = db.verify_stats()
    d = db.expiry_digest()
    last_win = db.get_state("last_winner_at", "0") or "0"
    when = time.strftime("%d %b %H:%M", time.localtime(int(last_win))) if int(last_win) else "never"

    lines = [
        "<b>STATUS</b>",
        "──────────────",
        f"👥 users            <b>{s['users']}</b>",
        f"🎯 open targets     <b>{s['open']}</b>",
        f"✅ ready            <b>{s['ready']}</b>",
        f"🏆 winners          <b>{s['winners']}</b>",
        f"🤝 helps counted    <b>{s['helps']}</b>",
        "──────────────",
        "<b>IS HELP REAL?</b>",
        f"✅ real taps        <b>{v['click']}</b>",
        f"⚠️ auto-filled      <b>{v['auto']}</b>",
        f"→ confirmed         <b>{v['confirmed_pct']}%</b>",
        "──────────────",
        "<b>EXPIRY</b>",
        f"🔴 expired <b>{d['expired']}</b> · 🟠 &lt;1h <b>{d['under1h']}</b>"
        f" · 🟡 &lt;6h <b>{d['under6h']}</b> · 🟢 &lt;24h <b>{d['under24h']}</b>",
        "──────────────",
        f"last winner: <b>{when}</b>",
    ]
    return "\n".join(lines)


def overview_text() -> str:
    return build_overview()


@router.callback_query(F.data == "adm:ov")
async def cb_overview(cb: CallbackQuery) -> None:
    if not admin_only(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    await _edit(cb, build_overview(), reply_markup=kb_home())
    await _answer(cb)


@router.callback_query(F.data == "adm:home")
async def cb_home(cb: CallbackQuery) -> None:
    if not admin_only(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    await _edit(cb, build_overview(), reply_markup=kb_home())
    await _answer(cb)


# ───────────────────────────── verification ─────────────────────────────


@router.callback_query(F.data == "adm:vf")
async def cb_verify(cb: CallbackQuery) -> None:
    if not admin_only(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    v = db.verify_stats()
    lines = [
        "<b>VERIFICATION</b>",
        "──────────────",
        "What counts as help:",
        "• <b>✅ real tap</b> — the member pressed <b>I did it</b>",
        "• <b>⚠️ auto</b> — the bot filled it after 90s",
        "──────────────",
        f"real taps: <b>{v['click']}</b>",
        f"auto-filled: <b>{v['auto']}</b>",
        f"real share: <b>{v['confirmed_pct']}%</b>",
        "──────────────",
        "<b>WAITING FOR CONFIRM</b>",
    ]
    rows = db.pending_rows(15)
    if rows:
        for r in rows[:10]:
            lines.append(
                f"• <code>{r['helper_id']}</code> {_name(r)} → target {r['target_id']}"
                f" ({db.fmt_left(int(r['assigned_at']) + 90 - int(time.time()))} left)"
            )
    else:
        lines.append("— none")

    rs = db.result_stats()
    accts = db.account_rows(50)
    ok_acc = sum(1 for a in accts if a["status"] == "ok")
    lines += [
        "──────────────",
        "<b>CONNECTED TIKTOK ACCOUNTS</b>",
        f"total: <b>{len(accts)}</b> · valid: <b>{ok_acc}</b>",
    ]
    for a in accts[:5]:
        lines.append(f"• <code>{a['user_id']}</code> {_name(a)} · {a['status']} · {a['last_result'] or '—'}")
    lines += [
        "──────────────",
        "<b>WHAT THE BOT KNOWS</b>",
        "• a slot = the helper pressed <b>I did it</b>",
        "• the bot cannot read TikTok's server, so it",
        "  cannot prove the TikTok-side result.",
        "• cheat signals are automatic: fast taps,",
        "  skips, duplicate links, never helping.",
        f"✅ verified claims: <b>{rs['success']}</b> · ❌ <b>{rs['failed']}</b>",
    ]
    await _edit(cb, "\n".join(lines), reply_markup=kb_home())
    await _answer(cb)


# ───────────────────────────── targets ─────────────────────────────


@router.callback_query(F.data.startswith("adm:tg:"))
async def cb_targets(cb: CallbackQuery) -> None:
    if not admin_only(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    status = cb.data.split(":")[2]
    rows = db.all_targets(status=None if status == "all" else status, limit=30)
    if not rows:
        await _edit(
            cb,
            f"<b>Targets — {status}</b>\n\nNothing here.",
            reply_markup=InlineKeyboardMarkup(
                inline_keyboard=[
                    [_b("🎯 Open", "adm:tg:open"), _b("✅ Ready", "adm:tg:ready"),
                     _b("🏆 Won", "adm:tg:winner")],
                    [_b("⏰ Expired", "adm:tg:expired"), _b("🗂 All", "adm:tg:all")],
                    [_b("« Menu", "adm:home")],
                ]
            ),
        )
        await _answer(cb)
        return
    lines = [f"<b>Targets — {status}</b> ({len(rows)})\n"]
    kb = []
    for r in rows:
        left = int(r["deadline_at"]) - int(time.time())
        hb = db.help_breakdown(r["id"])
        lines.append(
            f"• <code>{r['user_id']}</code> {_name(r)} — {r['slots_filled']}/{r['slots_needed']}"
            f" · {db.fmt_left(left)} · <code>{html.escape(r['code'][:14])}</code>"
            f" · {_src_label(hb['click'], hb['auto'])}"
        )
        kb.append([_b(f"🎯 {r['code'][:16]} · {r['slots_filled']}/{r['slots_needed']}", f"adm:t:{r['id']}")])
    kb.append([_b("🎯 Open", "adm:tg:open"), _b("✅ Ready", "adm:tg:ready"), _b("🏆 Won", "adm:tg:winner")])
    kb.append([_b("⏰ Expired", "adm:tg:expired"), _b("🗂 All", "adm:tg:all"), _b("« Menu", "adm:home")])
    await _edit(cb, "\n".join(lines), reply_markup=InlineKeyboardMarkup(inline_keyboard=kb))
    await _answer(cb)


@router.callback_query(F.data.startswith("adm:t:"))
async def cb_target(cb: CallbackQuery) -> None:
    if not admin_only(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    tid = int(cb.data.split(":")[2])
    t = db.target_by_id(tid)
    if not t:
        await _answer(cb, "gone", True)
        return
    left = int(t["deadline_at"]) - int(time.time())
    hb = db.help_breakdown(tid)
    lines = [
        f"<b>TARGET {tid}</b>",
        "──────────────",
        f"owner: <code>{t['user_id']}</code>",
        f"code: <code>{html.escape(t['code'])}</code>",
        f"link: <code>{html.escape((t['link'] or '—')[:90])}</code>",
        f"slots: <b>{t['slots_filled']}/{t['slots_needed']}</b> · <b>{t['status']}</b>",
        f"expires: <b>{db.fmt_left(left)}</b>",
        f"help: {_src_label(hb['click'], hb['auto'])}",
    ]
    rows = db.help_rows(tid, 10)
    if rows:
        lines.append("──────────────")
        lines.append("<b>WHO HELPED</b>")
        for r in rows:
            mark = "✅" if r["source"] == "click" else "⚠️"
            when = time.strftime("%H:%M", time.localtime(r["created_at"]))
            lines.append(f"{mark} <code>{r['helper_id']}</code> {_name(r)} · {when} · {r['source']}")
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [_b("⏫ Extend +12h", f"adm:text:{tid}"), _b("⚡ Force ready", f"adm:tfr:{tid}")],
            [_b("🗑 Delete target", f"adm:tdel:{tid}")],
            [_b("👤 Owner card", f"adm:u:{t['user_id']}"), _b("« Targets", "adm:tg:all")],
        ]
    )
    await _edit(cb, "\n".join(lines), reply_markup=kb)
    await _answer(cb)


@router.callback_query(F.data.startswith("adm:text:"))
async def cb_extend(cb: CallbackQuery) -> None:
    if not admin_only(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    tid = int(cb.data.split(":")[2])
    db.extend_deadline(tid, 12)
    db.log_event("extend", None, f"target {tid} +12h")
    await _answer(cb, "+12h granted")
    await cb_target(cb.model_copy(update={"data": f"adm:t:{tid}"}))


@router.callback_query(F.data.startswith("adm:tfr:"))
async def cb_force_ready(cb: CallbackQuery) -> None:
    if not admin_only(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    tid = int(cb.data.split(":")[2])
    db.force_ready(tid)
    db.log_event("force_ready", None, f"target {tid}")
    await _answer(cb, "Marked ready")
    await cb_target(cb.model_copy(update={"data": f"adm:t:{tid}"}))


@router.callback_query(F.data.startswith("adm:tdel:"))
async def cb_delete_target(cb: CallbackQuery) -> None:
    if not admin_only(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    tid = int(cb.data.split(":")[2])
    db.delete_target(tid)
    db.log_event("target_delete", None, f"target {tid}")
    await _answer(cb, "Deleted")
    await cb_targets(cb.model_copy(update={"data": "adm:tg:all"}))


# ───────────────────────────── users ─────────────────────────────


@router.callback_query(F.data == "adm:us")
async def cb_users(cb: CallbackQuery) -> None:
    if not admin_only(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    rows = db.all_users(limit=40)
    if not rows:
        await _edit(cb, "<b>👥 Users</b>\n\nNobody has joined yet.", reply_markup=kb_home())
        await _answer(cb)
        return
    lines = [f"<b>👥 Users</b> ({len(rows)})\n"]
    kb = []
    for r in rows:
        star = " ★" if r["is_admin"] else ""
        ban = " ⛔" if r["banned"] else ""
        lines.append(
            f"• <code>{r['user_id']}</code> {_name(r)}{star}{ban} — {r['helps_done']} helps"
        )
        kb.append([_b(f"{_name(r)}{star}{ban} · {r['user_id']}", f"adm:u:{r['user_id']}")])
    kb.append([_b("« Menu", "adm:home")])
    await _edit(cb, "\n".join(lines), reply_markup=InlineKeyboardMarkup(inline_keyboard=kb))
    await _answer(cb)


@router.callback_query(F.data.startswith("adm:u:"))
async def cb_user(cb: CallbackQuery) -> None:
    if not admin_only(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    uid = int(cb.data.split(":")[2])
    info = db.user_full(uid)
    if not info:
        await _answer(cb, "no such user", True)
        return
    u, t, strikes = info["user"], info["target"], info["strikes"]
    lines = [
        f"<b>USER {uid}</b>",
        "──────────────",
        f"name: {_name(u)}",
        f"joined: {time.strftime('%d %b %Y', time.localtime(u['joined_at']))}",
        f"helps: <b>{u['helps_done']}</b> (today {u['helps_today']})",
        f"strikes: <b>{strikes}</b> · banned: <b>{'YES' if u['banned'] else 'no'}</b>",
        f"admin: <b>{'YES' if (u['is_admin'] or uid in CONFIG.admin_ids) else 'no'}</b>",
    ]
    if t:
        left = int(t["deadline_at"]) - int(time.time())
        hb = db.help_breakdown(t["id"])
        lines += [
            "──────────────",
            f"🎯 code: <code>{html.escape(t['code'])}</code>",
            f"slots: <b>{t['slots_filled']}/{t['slots_needed']}</b> · <b>{t['status']}</b>",
            f"expires: <b>{db.fmt_left(left)}</b>",
            f"help: {_src_label(hb['click'], hb['auto'])}",
        ]
    else:
        lines += ["──────────────", "🎯 no target set"]

    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                _b("⛔ Unban" if u["banned"] else "⛔ Ban", f"adm:ban:{uid}:{0 if u['banned'] else 1}"),
                _b("🧹 Clear strikes", f"adm:clr:{uid}"),
            ],
            [
                _b(
                    "☆ Demote" if (u["is_admin"] or uid in CONFIG.admin_ids) else "⭐ Promote",
                    f"adm:adm:{uid}:{0 if (u['is_admin'] or uid in CONFIG.admin_ids) else 1}",
                ),
                _b("♻️ Reset helps", f"adm:rho:{uid}"),
            ],
            [_b("✉️ Message", f"adm:msg:{uid}")],
            [_b("« Users", "adm:us"), _b("« Menu", "adm:home")],
        ]
    )
    await _edit(cb, "\n".join(lines), reply_markup=kb)
    await _answer(cb)


@router.callback_query(F.data.startswith("adm:ban:"))
async def cb_ban(cb: CallbackQuery) -> None:
    if not admin_only(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    _, _, uid_s, val_s = cb.data.split(":")
    uid, val = int(uid_s), int(val_s)
    db.ban_user(uid, "admin") if val == 1 else db.unban_user(uid, "admin")
    await _answer(cb, "Banned" if val else "Unbanned")
    await cb_user(cb.model_copy(update={"data": f"adm:u:{uid}"}))


@router.callback_query(F.data.startswith("adm:clr:"))
async def cb_clr(cb: CallbackQuery) -> None:
    if not admin_only(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    uid = int(cb.data.split(":")[2])
    n = db.clear_strikes(uid)
    await _answer(cb, f"Cleared {n}")
    await cb_user(cb.model_copy(update={"data": f"adm:u:{uid}"}))


@router.callback_query(F.data.startswith("adm:rho:"))
async def cb_reset_helps(cb: CallbackQuery) -> None:
    if not admin_only(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    uid = int(cb.data.split(":")[2])
    db.reset_helps(uid)
    await _answer(cb, "helps reset")
    await cb_user(cb.model_copy(update={"data": f"adm:u:{uid}"}))


@router.callback_query(F.data.startswith("adm:adm:"))
async def cb_admin_toggle(cb: CallbackQuery) -> None:
    if not admin_only(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    _, _, uid_s, val_s = cb.data.split(":")
    uid, val = int(uid_s), int(val_s)
    if val == 1:
        db.promote_admin(uid)
        await _answer(cb, "Promoted")
    else:
        db.demote_admin(uid)
        await _answer(cb, "Demoted")
    await cb_user(cb.model_copy(update={"data": f"adm:u:{uid}"}))


@router.callback_query(F.data.startswith("adm:msg:"))
async def cb_msg(cb: CallbackQuery) -> None:
    if not admin_only(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    uid = int(cb.data.split(":")[2])
    await _answer(cb, "message sent")
    try:
        await cb.bot.send_message(uid, "Admin message: please keep helping the queue.")
    except Exception:
        pass


# ───────────────────────────── cheaters ─────────────────────────────


@router.callback_query(F.data == "adm:ch")
async def cb_cheaters(cb: CallbackQuery) -> None:
    if not admin_only(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    rows = db.cheaters()
    if not rows:
        await _edit(cb, "<b>🚫 Cheaters</b>\n\nNobody has strikes right now.", reply_markup=kb_home())
        await _answer(cb)
        return
    lines = ["<b>🚫 Cheaters / non-helpers</b>\n"]
    kb = []
    for r in rows[:12]:
        lines.append(
            f"• <code>{r['user_id']}</code> {_name(r)} — helps <b>{r['helps_done']}</b>,"
            f" strikes <b>{r['strikes']}</b> ({html.escape(r['kinds'] or '')})"
        )
        kb.append([_b(f"{_name(r)} ({r['user_id']})", f"adm:u:{r['user_id']}")])
    kb.append([_b("« Menu", "adm:home")])
    await _edit(cb, "\n".join(lines), reply_markup=InlineKeyboardMarkup(inline_keyboard=kb))
    await _answer(cb)


# ───────────────────────────── leaderboard ─────────────────────────────


@router.callback_query(F.data == "adm:lb")
async def cb_lb(cb: CallbackQuery) -> None:
    if not admin_only(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    rows = db.leaderboard()
    if not rows:
        await _edit(cb, "<b>🏆 Leaderboard</b>\n\nEmpty.", reply_markup=kb_home())
        await _answer(cb)
        return
    lines = ["<b>🏆 Leaderboard</b>\n"]
    for i, r in enumerate(rows, 1):
        lines.append(f"{i}. {_name(r)} — <b>{r['helps_done']}</b> helps (today {r['today']})")
    await _edit(cb, "\n".join(lines), reply_markup=kb_home())
    await _answer(cb)


# ───────────────────────────── pending ─────────────────────────────


@router.callback_query(F.data == "adm:pe")
async def cb_pending(cb: CallbackQuery) -> None:
    if not admin_only(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    rows = db.pending_rows(15)
    if not rows:
        await _edit(cb, "<b>⏳ Pending</b>\n\nNobody is sitting on a task.", reply_markup=kb_home())
        await _answer(cb)
        return
    lines = ["<b>⏳ Pending assignments</b>\n"]
    for r in rows[:12]:
        lines.append(
            f"• <code>{r['helper_id']}</code> {_name(r)} → target <code>{r['target_id']}</code>"
            f" · {db.fmt_left(int(r['assigned_at']) + 90 - int(time.time()))} left"
        )
    await _edit(cb, "\n".join(lines), reply_markup=kb_home())
    await _answer(cb)


# ───────────────────────────── log ─────────────────────────────


@router.callback_query(F.data == "adm:lg")
async def cb_log(cb: CallbackQuery) -> None:
    if not admin_only(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    rows = db.recent_log(20)
    if not rows:
        await _edit(cb, "<b>🧾 Log</b>\n\nEmpty.", reply_markup=kb_home())
        await _answer(cb)
        return
    lines = ["<b>🧾 Recent events</b>\n"]
    for r in rows:
        ts = time.strftime("%m-%d %H:%M", time.localtime(r["created_at"]))
        lines.append(f"{ts} · {r['kind']} · {r['user_id'] or ''} {html.escape(r['detail'] or '')}")
    await _edit(cb, "\n".join(lines), reply_markup=kb_home())
    await _answer(cb)


# ───────────────────────────── admins ─────────────────────────────


@router.callback_query(F.data == "adm:admins")
async def cb_admins(cb: CallbackQuery) -> None:
    if not admin_only(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    rows = db.all_users(limit=200)
    admins = [r for r in rows if r["is_admin"] or r["user_id"] in CONFIG.admin_ids]
    lines = ["<b>🛡 Admins</b>\n"]
    for r in admins:
        lines.append(f"• <code>{r['user_id']}</code> {_name(r)}")
    if not admins:
        lines.append("— none")
    lines.append(f"\nCONFIG admin ids: <code>{', '.join(map(str, CONFIG.admin_ids)) or '—'}</code>")
    kb = [[_b("👥 Users", "adm:us"), _b("« Menu", "adm:home")]]
    await _edit(cb, "\n".join(lines), reply_markup=InlineKeyboardMarkup(inline_keyboard=kb))
    await _answer(cb)
