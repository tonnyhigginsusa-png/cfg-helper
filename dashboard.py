"""Modern paginated admin dashboard — Smart Guard, Priority Queue, Unban Center & live analytics."""

from __future__ import annotations

import html
import time

from aiogram import F, Router
from aiogram.exceptions import TelegramBadRequest
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup

import ai_brain
import db
import i18n
from config import CONFIG

router = Router(name="dashboard")


def admin_only(user_id: int) -> bool:
    return db.is_admin(user_id)


def _b(text: str, data: str) -> InlineKeyboardButton:
    return InlineKeyboardButton(text=text, callback_data=data)


async def _answer(cb: CallbackQuery, text: str | None = None, show_alert: bool = False) -> None:
    try:
        await cb.answer(text, show_alert=show_alert)
    except TelegramBadRequest:
        pass


async def _edit(cb: CallbackQuery, text: str, reply_markup=None) -> None:
    try:
        await cb.message.edit_text(text[:4050], reply_markup=reply_markup)
    except TelegramBadRequest as exc:
        if "message is not modified" not in str(exc):
            await cb.message.answer(text[:4050], reply_markup=reply_markup)


def _name(r) -> str:
    n = r["username"] or r["first_name"]
    return html.escape(str(n)) if n else str(r["user_id"])


def _fmt_ago(seconds: int) -> str:
    s = max(0, int(seconds))
    if s < 60:
        return f"{s}s ago"
    m = s // 60
    if m < 60:
        return f"{m}m ago"
    h, m = divmod(m, 60)
    if h < 24:
        return f"{h}h {m}m ago"
    return f"{h // 24}d {h % 24}h ago"


def _src_label(n_click: int, n_auto: int) -> str:
    if n_click == 0 and n_auto == 0:
        return "no help yet"
    if n_auto == 0:
        return f"✅ {n_click} real"
    if n_click == 0:
        return f"⚠️ {n_auto} auto"
    return f"✅ {n_click} real · ⚠️ {n_auto} auto"


def _prio_badge(level: int) -> str:
    if int(level or 0) >= 2:
        return "👑 Top"
    if int(level or 0) == 1:
        return "⭐ VIP"
    return "Normal"


# ───────────────────────────── menu ─────────────────────────────


def kb_home() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [_b("⚙️ Smart Guard", "adm:ai"), _b("⭐ Priority Queue", "adm:prio")],
            [_b("🟢 Who's Online", "adm:online"), _b("🔥 Wake Up Idle Users", "adm:wake_idle")],
            [_b("🎯 Targets", "adm:tg:open:0"), _b("👥 Users", "adm:us:0")],
            [_b("🔓 Unban Users", "adm:banned"), _b("🚫 Cheaters", "adm:ch")],
            [_b("⏳ Pending", "adm:pe"), _b("🧾 Activity Log", "adm:lg:0")],
            [_b("✅ Verification", "adm:vf"), _b("🏆 Leaderboard", "adm:lb")],
            [_b("📣 Broadcast", "adm:bc"), _b("🏆 Pick Winner", "adm:win_now")],
            [_b("📸 Add Win Proof", "adm:add_proof"), _b("🖼 Proofs Wall", "adm:proofs:0")],
            [_b("💾 Backup DB Now", "adm:backup_db"), _b("🔄 Refresh", "adm:ov")],
            [_b("🏠 User Menu", "menu")],
        ]
    )


# ───────────────────────────── status ─────────────────────────────


def build_overview() -> str:
    s = db.stats()
    v = db.verify_stats()
    d = db.expiry_digest()
    ai = ai_brain.ai_summary()
    onl = db.online_summary()
    prios = db.priority_users()
    prio_names = ", ".join(
        f"{'👑' if int(p['priority']) >= 2 else '⭐'} {_name(p)}" for p in prios[:4]
    ) or "Owner default"
    last_win = db.get_state("last_winner_at", "0") or "0"
    when = time.strftime("%d %b %H:%M", time.localtime(int(last_win))) if int(last_win) else "never"

    lines = [
        "<b>🛡 ADMIN COMMAND CENTER</b>",
        "──────────────",
        f"👥 Users: <b>{s['users']}</b> (⛔ banned <b>{ai['banned']}</b>) · 🟢 Online (15m): <b>{onl['online_now']}</b> · 📅 24h: <b>{onl['active_today']}</b>",
        f"🎯 Targets: <b>{s['open']}</b> open · <b>{s['ready']}</b> ready · <b>{s['winners']}</b> won",
        f"🤝 Helps: <b>{s['helps']}</b> (✅ {v['click']} real · <b>{v['confirmed_pct']}%</b>)",
        "──────────────",
        "<b>⚙️ SMART GUARD</b>",
        f"• Auto-Pilot: <b>{'ON' if ai['autopilot'] else 'OFF'}</b> · Proof: <b>{'ON 📸' if ai['proof_mode'] else 'OFF'}</b>",
        f"• Fast guard: <b>{ai['fast_sec']}s</b> · Avg trust: <b>{ai['avg_trust']}/100</b>",
        f"• Priority: {prio_names}",
        "──────────────",
        "<b>⏰ EXPIRY</b>",
        f"🔴 expired <b>{d['expired']}</b> · 🟠 &lt;1h <b>{d['under1h']}</b>"
        f" · 🟡 &lt;6h <b>{d['under6h']}</b> · 🟢 &lt;24h <b>{d['under24h']}</b>",
        f"🏆 Last winner: <b>{when}</b>",
    ]
    return "\n".join(lines)


@router.callback_query(F.data.in_({"adm:ov", "adm:home"}))
async def cb_overview(cb: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    if not admin_only(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    await _edit(cb, build_overview(), reply_markup=kb_home())
    await _answer(cb)


@router.callback_query(F.data == "adm:online")
async def cb_adm_online(cb: CallbackQuery) -> None:
    if not admin_only(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    onl = db.online_summary(online_min=15, active_hours=24, limit=18)
    ts = db.now()
    lines = [
        "<b>🟢 LIVE ONLINE &amp; ACTIVE RADAR</b>",
        "──────────────",
        f"• Online (≤15m): <b>{onl['online_now']}</b> · Active 24h: <b>{onl['active_today']}</b>",
        "──────────────",
    ]
    if onl["recent"]:
        for r in onl["recent"]:
            ago = max(0, ts - int(r["last_seen_at"] or ts))
            ago_s = "just now" if ago < 60 else (f"{ago // 60}m ago" if ago < 3600 else f"{ago // 3600}h ago")
            dot = "🟢" if ago <= 900 else ("🟡" if ago <= 86400 else "⚪")
            tgt_s = f"🎯 {r['slots_filled']}/{r['slots_needed']}" if r["target_status"] == "open" else "no open link"
            lines.append(
                f"{dot} <b>{_name(r)}</b> · {ago_s} · 🤝 {r['helps_today']} today ({r['helps_done']} total) · {tgt_s}"
            )
    else:
        lines.append("— Waiting for first live taps since radar enabled.")
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [_b("🔥 Wake Up Idle Users", "adm:wake_idle"), _b("🔄 Refresh", "adm:online")],
            [_b("« Admin Menu", "adm:home")],
        ]
    )
    await _edit(cb, "\n".join(lines), reply_markup=kb)
    await _answer(cb)


# ───────────────────────────── Smart Guard ─────────────────────────────


def _ai_view() -> tuple[str, InlineKeyboardMarkup]:
    ai = ai_brain.ai_summary()
    last_s = _fmt_ago(int(time.time()) - ai["last_run"]) if ai["last_run"] else "never"
    lines = [
        "<b>⚙️ SMART GUARD &amp; AUTO-PILOT</b>",
        "──────────────",
        f"• Auto-Pilot: <b>{'ON (runs automatically when you are busy)' if ai['autopilot'] else 'OFF (manual)'}</b>",
        f"• Fast-click guard: <b>{ai['fast_sec']}s</b> (auto-tunes 7–14s)",
        f"• Screenshot proof: <b>{'ON 📸' if ai['proof_mode'] else 'OFF (owner dispute)'}</b>",
        f"• Stale task release: <b>{ai['stale_hours']}h</b> · Last run: <b>{last_s}</b>",
        "──────────────",
        "<b>📊 POOL HEALTH (24H)</b>",
        f"• Trust: avg <b>{ai['avg_trust']}/100</b> · 🟢 {ai['trusted']} trusted · 🟠 {ai['risky']} risky · ⛔ {ai['banned']} banned",
        f"• 24h helps: <b>{ai['total24']}</b> · disputes: <b>{ai['disp24']}</b> (<b>{ai['disp_pct']}%</b>)",
        f"• Growth: Auto-Share <b>{'ON' if ai.get('growth_auto') else 'OFF'}</b> · Game Ads: <b>{'ON 📣' if ai.get('promo_ads_auto') else 'OFF'}</b> · News: <b>{'ON 📰' if ai.get('news_auto') else 'OFF'}</b> · Refs: <b>{ai.get('refs_joined', 0)}</b>",
        f"• Click-Gate: <b>{'LIVE 🌐' if ai.get('tracker_live') else 'Ready (set TRACKER_BASE_URL)'}</b> · Channel: <b>{html.escape(ai.get('public_channel') or 'not set')}</b>",
        "──────────────",
        "<b>🧾 RECENT AUTO ACTIONS</b>",
    ]
    if ai["recent"]:
        for r in ai["recent"][:6]:
            ts = time.strftime("%H:%M", time.localtime(r["created_at"]))
            who = f"u:{r['user_id']} " if r["user_id"] else ""
            lines.append(f"• {ts} {who}{html.escape(r['detail'] or '')}")
    else:
        lines.append("— no automatic actions yet")

    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                _b("⚙️ Auto-Pilot: " + ("Turn OFF" if ai["autopilot"] else "Turn ON"), "adm:toggle_ai"),
                _b("📸 Proof: " + ("Turn OFF" if ai["proof_mode"] else "Turn ON"), "adm:toggle_proof"),
            ],
            [
                _b("📣 Growth: " + ("Turn OFF" if ai.get("growth_auto") else "Turn ON"), "adm:toggle_growth"),
                _b("🎮 Game Ads: " + ("Turn OFF" if ai.get("promo_ads_auto") else "Turn ON"), "adm:toggle_promo_ads"),
            ],
            [
                _b("📰 News Ads: " + ("Turn OFF" if ai.get("news_auto") else "Turn ON"), "adm:toggle_news_auto"),
                _b("📰 Send News Now", "adm:send_news_now"),
            ],
            [
                _b("🚀 Send Game Ad Now", "adm:send_promo_now"),
                _b("📢 Public Channel", "adm:set_channel_prompt"),
            ],
            [
                _b("✍️ Ready Ads (8 Langs)", "adm:ads"),
                _b("⚡ Run Guard Now", "adm:ai_run"),
            ],
            [_b("🔄 Refresh", "adm:ai"), _b("« Admin Menu", "adm:home")],
        ]
    )
    return "\n".join(lines), kb


@router.callback_query(F.data == "adm:ai")
async def cb_ai(cb: CallbackQuery) -> None:
    if not admin_only(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    txt, kb = _ai_view()
    await _edit(cb, txt, reply_markup=kb)
    await _answer(cb)


@router.callback_query(F.data == "adm:toggle_ai")
async def cb_toggle_ai(cb: CallbackQuery) -> None:
    if not admin_only(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    cur = ai_brain.is_autopilot()
    db.set_state("ai_autopilot", "0" if cur else "1")
    db.log_event("ai_autopilot", cb.from_user.id, "off" if cur else "on")
    txt, kb = _ai_view()
    await _edit(cb, txt, reply_markup=kb)
    await _answer(cb, f"Auto-Pilot {'OFF' if cur else 'ON'}")


@router.callback_query(F.data == "adm:toggle_growth")
async def cb_toggle_growth(cb: CallbackQuery) -> None:
    if not admin_only(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    cur = ai_brain.is_growth_auto()
    db.set_state("ai_growth_auto", "0" if cur else "1")
    db.log_event("ai_growth_auto", cb.from_user.id, "off" if cur else "on")
    txt, kb = _ai_view()
    await _edit(cb, txt, reply_markup=kb)
    await _answer(cb, f"Auto-Growth {'OFF' if cur else 'ON'}")


@router.callback_query(F.data == "adm:ads")
@router.callback_query(F.data.startswith("adm:ad_lang:"))
async def cb_adm_ads(cb: CallbackQuery) -> None:
    if not admin_only(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    lc = cb.data.split(":")[2] if cb.data.startswith("adm:ad_lang:") else "en"
    if lc not in i18n.LANGS:
        lc = "en"
    uname = (db.get_state("bot_username", "tiktoksUSAbot") or "tiktoksUSAbot").lstrip("@")
    url = f"https://t.me/{uname}?start=ref_{cb.from_user.id}"
    ad_copy = i18n.t(lc, "share_ad_text", url=url)
    lang_btns = [
        [_b("🇬🇧 EN", "adm:ad_lang:en"), _b("🇸🇦 AR", "adm:ad_lang:ar"), _b("🇫🇷 FR", "adm:ad_lang:fr"), _b("🇪🇸 ES", "adm:ad_lang:es")],
        [_b("🇨🇳 ZH", "adm:ad_lang:zh"), _b("🇧🇷 PT", "adm:ad_lang:pt"), _b("🇷🇺 RU", "adm:ad_lang:ru"), _b("🇹🇷 TR", "adm:ad_lang:tr")],
        [_b("« Smart Guard", "adm:ai"), _b("« Admin Menu", "adm:home")],
    ]
    txt = (
        f"<b>✍️ READY HUMAN GROUP AD ({lc.upper()})</b>\n"
        "──────────────\n"
        "<i>Tap text below to copy &amp; post in Facebook, TikTok, WhatsApp, or Reddit groups:</i>\n\n"
        f"<code>{html.escape(ad_copy)}</code>"
    )
    await _edit(cb, txt, reply_markup=InlineKeyboardMarkup(inline_keyboard=lang_btns))
    await _answer(cb)


@router.callback_query(F.data == "adm:ai_run")
async def cb_ai_run(cb: CallbackQuery) -> None:
    if not admin_only(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    res = ai_brain.run_cycle(force=True)
    for uid, msg in res.get("notices") or []:
        try:
            await cb.bot.send_message(uid, msg)
        except Exception:
            pass
    n = len(res.get("actions") or [])
    txt, kb = _ai_view()
    await _edit(cb, txt, reply_markup=kb)
    await _answer(cb, f"Guard check done ({n} action(s))")


# ───────────────────────────── Priority Queue ─────────────────────────────


def _prio_view() -> tuple[str, InlineKeyboardMarkup]:
    rows = db.priority_users()
    lines = [
        "<b>⭐ PRIORITY QUEUE</b>",
        "──────────────",
        "Only <b>you (Owner) and Admins you select</b> get optional-help top win priority always.",
        "Normal members earn rank &amp; queue boosts among themselves below Admins.",
        "──────────────",
    ]
    kb = []
    if rows:
        for r in rows[:15]:
            badge = _prio_badge(r["priority"])
            lines.append(f"• {badge} · <code>{r['user_id']}</code> {_name(r)} (trust {r['trust_score']})")
            kb.append([
                _b(f"{badge} {_name(r)}", f"adm:u:{r['user_id']}"),
                _b("✖️ Remove", f"adm:ps:{r['user_id']}:0"),
            ])
    else:
        lines.append("— No priority users set (everyone is equal).")

    kb.append([_b("➕ Add User to Priority", "adm:prio_add"), _b("👑 Me Only (Owner)", "adm:prio_owner")])
    kb.append([_b("« Admin Menu", "adm:home")])
    return "\n".join(lines), InlineKeyboardMarkup(inline_keyboard=kb)


@router.callback_query(F.data == "adm:prio")
async def cb_prio(cb: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    if not admin_only(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    txt, kb = _prio_view()
    await _edit(cb, txt, reply_markup=kb)
    await _answer(cb)


@router.callback_query(F.data.startswith("adm:ps:"))
async def cb_prio_set(cb: CallbackQuery) -> None:
    if not admin_only(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    _, _, uid_s, lvl_s = cb.data.split(":")
    uid, lvl = int(uid_s), int(lvl_s)
    db.set_priority(uid, lvl)
    await _answer(cb, f"Priority -> {_prio_badge(lvl)}")
    txt, kb = _prio_view()
    await _edit(cb, txt, reply_markup=kb)


@router.callback_query(F.data == "adm:prio_owner")
async def cb_prio_owner(cb: CallbackQuery) -> None:
    if not admin_only(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    db.reset_priority_owner_only(cb.from_user.id)
    await _answer(cb, "Reset to Owner Only 👑")
    txt, kb = _prio_view()
    await _edit(cb, txt, reply_markup=kb)


# ───────────────────────────── Unban Center ─────────────────────────────


def _banned_view() -> tuple[str, InlineKeyboardMarkup]:
    rows = db.banned_users(limit=30)
    lines = ["<b>🔓 UNBAN CENTER</b>", "──────────────"]
    kb = []
    if rows:
        lines.append(f"Currently banned: <b>{len(rows)}</b> (tap any user to unban + clear strikes)\n")
        for r in rows[:15]:
            lines.append(f"• ⛔ <code>{r['user_id']}</code> {_name(r)} (trust {r['trust_score']})")
            kb.append([_b(f"✅ Unban {_name(r)} ({r['user_id']})", f"adm:ub:{r['user_id']}")])
    else:
        lines.append("No banned users right now.")
    kb.append([_b("🔎 Unban by ID or @username", "adm:unban_prompt")])
    kb.append([_b("« Admin Menu", "adm:home")])
    return "\n".join(lines), InlineKeyboardMarkup(inline_keyboard=kb)


@router.callback_query(F.data == "adm:banned")
async def cb_banned(cb: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    if not admin_only(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    txt, kb = _banned_view()
    await _edit(cb, txt, reply_markup=kb)
    await _answer(cb)

@router.callback_query(F.data.startswith("adm:ub:"))
async def cb_quick_unban(cb: CallbackQuery) -> None:
    if not admin_only(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    uid = int(cb.data.split(":")[2])
    db.unban_user(uid, "admin_dash")
    try:
        await cb.bot.send_message(uid, "✅ You have been unbanned by an admin. Send /start to continue.")
    except Exception:
        pass
    await _answer(cb, f"Unbanned {uid} ✅")
    txt, kb = _banned_view()
    await _edit(cb, txt, reply_markup=kb)


# ───────────────────────────── verification ─────────────────────────────


def _verify_view() -> tuple[str, InlineKeyboardMarkup]:
    v = db.verify_stats()
    auto_on = db.get_state("auto_confirm", "0") == "1"
    proof_on = db.get_state("proof_mode", "0") == "1"
    lines = [
        "<b>✅ VERIFICATION</b>",
        "──────────────",
        f"⚙️ auto-confirm: <b>{'ON (90s)' if auto_on else 'OFF (taps only)'}</b>",
        f"📸 screenshot proof: <b>{'ON' if proof_on else 'OFF (owner dispute)'}</b>",
        f"real taps: <b>{v['click']}</b> · auto: <b>{v['auto']}</b> · real: <b>{v['confirmed_pct']}%</b>",
        "──────────────",
        "<b>PENDING TASKS</b>",
    ]
    rows = db.pending_rows(10)
    now_ts = int(time.time())
    if rows:
        for r in rows:
            lines.append(
                f"• <code>{r['helper_id']}</code> {_name(r)} → target {r['target_id']}"
                f" ({_fmt_ago(now_ts - int(r['assigned_at']))})"
            )
    else:
        lines.append("— none")

    accts = db.account_rows(50)
    ok_acc = sum(1 for a in accts if a["status"] == "ok")
    lines += [
        "──────────────",
        f"<b>CONNECTED PROFILES:</b> <b>{ok_acc}/{len(accts)}</b> verified",
    ]
    for a in accts[:5]:
        lines.append(f"• <code>{a['user_id']}</code> {_name(a)} · {a['status']} · {html.escape(a['last_result'] or '—')}")
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                _b("⚙️ Auto: " + ("OFF" if auto_on else "ON"), "adm:toggle_auto"),
                _b("📸 Proof: " + ("OFF" if proof_on else "ON"), "adm:toggle_proof"),
            ],
            [_b("⚙️ Smart Guard", "adm:ai"), _b("« Admin Menu", "adm:home")],
        ]
    )
    return "\n".join(lines), kb


@router.callback_query(F.data == "adm:vf")
async def cb_verify(cb: CallbackQuery) -> None:
    if not admin_only(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    txt, kb = _verify_view()
    await _edit(cb, txt, reply_markup=kb)
    await _answer(cb)


@router.callback_query(F.data == "adm:toggle_auto")
async def cb_toggle_auto(cb: CallbackQuery) -> None:
    if not admin_only(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    cur = db.get_state("auto_confirm", "0") == "1"
    db.set_state("auto_confirm", "0" if cur else "1")
    db.log_event("auto_confirm", cb.from_user.id, "off" if cur else "on")
    txt, kb = _verify_view()
    await _edit(cb, txt, reply_markup=kb)
    await _answer(cb, f"Auto-confirm {'OFF' if cur else 'ON'}")


@router.callback_query(F.data == "adm:toggle_proof")
async def cb_toggle_proof(cb: CallbackQuery) -> None:
    if not admin_only(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    cur = db.get_state("proof_mode", "0") == "1"
    db.set_state("proof_mode", "0" if cur else "1")
    db.log_event("proof_mode", cb.from_user.id, "off" if cur else "on")
    txt, kb = _verify_view()
    await _edit(cb, txt, reply_markup=kb)
    await _answer(cb, f"Screenshot proof {'OFF' if cur else 'ON'}")


# ───────────────────────────── targets (paginated) ─────────────────────────────


@router.callback_query(F.data.startswith("adm:tg:"))
async def cb_targets(cb: CallbackQuery) -> None:
    if not admin_only(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    parts = cb.data.split(":")
    status = parts[2]
    page = int(parts[3]) if len(parts) > 3 and parts[3].isdigit() else 0
    rows = db.all_targets(status=None if status == "all" else status, limit=200)
    per = 10
    total_pages = max(1, (len(rows) + per - 1) // per)
    page = max(0, min(page, total_pages - 1))
    chunk = rows[page * per:(page + 1) * per]

    kb = []
    if not chunk:
        lines = [f"<b>🎯 Targets — {status}</b>\n\nNothing here."]
    else:
        lines = [f"<b>🎯 Targets — {status}</b> ({len(rows)}, page {page + 1}/{total_pages})\n"]
        for r in chunk:
            left = int(r["deadline_at"]) - int(time.time())
            hb = db.help_breakdown(r["id"])
            lines.append(
                f"• <code>{r['user_id']}</code> {_name(r)} — {r['slots_filled']}/{r['slots_needed']}"
                f" · {db.fmt_left(left)} · <code>{html.escape(r['code'][:14])}</code>"
                f" · {_src_label(hb['click'], hb['auto'])}"
            )
            kb.append([_b(f"🎯 {r['code'][:16]} · {r['slots_filled']}/{r['slots_needed']}", f"adm:t:{r['id']}")])

    nav = []
    if page > 0:
        nav.append(_b("◀️ Prev", f"adm:tg:{status}:{page - 1}"))
    if page + 1 < total_pages:
        nav.append(_b("Next ▶️", f"adm:tg:{status}:{page + 1}"))
    if nav:
        kb.append(nav)
    kb.append([_b("🎯 Open", "adm:tg:open:0"), _b("✅ Ready", "adm:tg:ready:0"), _b("🏆 Won", "adm:tg:winner:0")])
    kb.append([_b("⏰ Expired", "adm:tg:expired:0"), _b("🗂 All", "adm:tg:all:0"), _b("« Menu", "adm:home")])
    await _edit(cb, "\n".join(lines), reply_markup=InlineKeyboardMarkup(inline_keyboard=kb))
    await _answer(cb)


def _render_target(tid: int) -> tuple[str, InlineKeyboardMarkup] | None:
    t = db.target_by_id(tid)
    if not t:
        return None
    left = int(t["deadline_at"]) - int(time.time())
    hb = db.help_breakdown(tid)
    lines = [
        f"<b>TARGET {tid}</b>",
        "──────────────",
        f"owner: <code>{t['user_id']}</code>",
        f"code: <code>{html.escape(t['code'])}</code>",
        f"profile: <b>{html.escape(t['label_code'] or '—')}</b> · value: <b>{html.escape(t['value'] or '—')}</b>",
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
            [_b("👤 Owner card", f"adm:u:{t['user_id']}"), _b("« Targets", "adm:tg:all:0")],
        ]
    )
    return "\n".join(lines), kb


@router.callback_query(F.data.startswith("adm:t:"))
async def cb_target(cb: CallbackQuery) -> None:
    if not admin_only(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    tid = int(cb.data.split(":")[2])
    rendered = _render_target(tid)
    if not rendered:
        await _answer(cb, "gone", True)
        return
    await _edit(cb, rendered[0], reply_markup=rendered[1])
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
    rendered = _render_target(tid)
    if rendered:
        await _edit(cb, rendered[0], reply_markup=rendered[1])


@router.callback_query(F.data.startswith("adm:tfr:"))
async def cb_force_ready(cb: CallbackQuery) -> None:
    if not admin_only(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    tid = int(cb.data.split(":")[2])
    db.force_ready(tid)
    db.log_event("force_ready", None, f"target {tid}")
    await _answer(cb, "Marked ready")
    rendered = _render_target(tid)
    if rendered:
        await _edit(cb, rendered[0], reply_markup=rendered[1])


@router.callback_query(F.data.startswith("adm:tdel:"))
async def cb_delete_target(cb: CallbackQuery) -> None:
    if not admin_only(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    tid = int(cb.data.split(":")[2])
    db.delete_target(tid)
    db.log_event("target_delete", None, f"target {tid}")
    await _answer(cb, "Deleted")
    await cb_targets(cb.model_copy(update={"data": "adm:tg:all:0"}))


# ───────────────────────────── users (paginated) ─────────────────────────────


@router.callback_query(F.data.startswith("adm:us"))
async def cb_users(cb: CallbackQuery) -> None:
    if not admin_only(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    parts = cb.data.split(":")
    page = int(parts[2]) if len(parts) > 2 and parts[2].isdigit() else 0
    rows = db.all_users(limit=300)
    if not rows:
        await _edit(cb, "<b>👥 Users</b>\n\nNobody has joined yet.", reply_markup=kb_home())
        await _answer(cb)
        return
    per = 12
    total_pages = max(1, (len(rows) + per - 1) // per)
    page = max(0, min(page, total_pages - 1))
    chunk = rows[page * per:(page + 1) * per]

    lines = [f"<b>👥 Users</b> ({len(rows)}, page {page + 1}/{total_pages})\n"]
    kb = []
    for r in chunk:
        star = " ★" if r["is_admin"] else ""
        prio = " 👑" if int(r["priority"] or 0) >= 2 else (" ⭐" if int(r["priority"] or 0) == 1 else "")
        ban = " ⛔" if r["banned"] else ""
        lines.append(
            f"• <code>{r['user_id']}</code> {_name(r)}{star}{prio}{ban} — {r['helps_done']} helps · trust {r['trust_score']}"
        )
        kb.append([_b(f"{_name(r)}{star}{prio}{ban} · {r['user_id']}", f"adm:u:{r['user_id']}")])
    nav = []
    if page > 0:
        nav.append(_b("◀️ Prev", f"adm:us:{page - 1}"))
    if page + 1 < total_pages:
        nav.append(_b("Next ▶️", f"adm:us:{page + 1}"))
    if nav:
        kb.append(nav)
    kb.append([_b("🔓 Unban Users", "adm:banned"), _b("« Menu", "adm:home")])
    await _edit(cb, "\n".join(lines), reply_markup=InlineKeyboardMarkup(inline_keyboard=kb))
    await _answer(cb)


def _render_user(uid: int) -> tuple[str, InlineKeyboardMarkup] | None:
    info = db.user_full(uid)
    if not info:
        return None
    u, t, strikes = dict(info["user"]), info["target"], info["strikes"]
    prio = int(u.get("priority") or 0)
    trust = int(u.get("trust_score") if u.get("trust_score") is not None else 50)
    wins_h = int(u.get("wins_helped") or 0)
    bonus_p = int(u.get("bonus_points") or 0)
    lvl, _ = db.member_level(u)
    is_adm = bool(u["is_admin"] or uid in CONFIG.admin_ids)
    lines = [
        f"<b>USER {uid}</b>",
        "──────────────",
        f"name: {_name(u)} · rank: <b>{lvl}</b>",
        f"joined: {time.strftime('%d %b %Y', time.localtime(u['joined_at']))}",
        f"helps: <b>{u['helps_done']}</b> (today {u['helps_today']}) · wins helped: <b>{wins_h}</b> · bonus: <b>{bonus_p} pts</b>",
        f"trust: <b>{trust}/100</b> · strikes: <b>{strikes}</b> · banned: <b>{'YES ⛔' if u['banned'] else 'no'}</b>",
        f"priority: <b>{_prio_badge(prio)}</b> · admin VIP: <b>{'YES 👑 (Helping Optional)' if is_adm else 'no'}</b>",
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

    next_prio = 2 if prio == 0 else (1 if prio == 2 else 0)
    next_prio_lbl = f"Set {_prio_badge(next_prio)}"

    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                _b("🔓 Unban" if u["banned"] else "⛔ Ban", f"adm:ban:{uid}:{0 if u['banned'] else 1}"),
                _b("🧹 Clear strikes", f"adm:clr:{uid}"),
            ],
            [
                _b(next_prio_lbl, f"adm:uprio:{uid}:{next_prio}"),
                _b("☆ Demote" if is_adm else "⭐ Admin", f"adm:adm:{uid}:{0 if is_adm else 1}"),
            ],
            [
                _b("♻️ Reset helps", f"adm:rho:{uid}"),
                _b("✉️ Remind", f"adm:msg:{uid}"),
            ],
            [_b("« Users", "adm:us:0"), _b("« Menu", "adm:home")],
        ]
    )
    return "\n".join(lines), kb


@router.callback_query(F.data.startswith("adm:u:"))
async def cb_user(cb: CallbackQuery) -> None:
    if not admin_only(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    uid = int(cb.data.split(":")[2])
    rendered = _render_user(uid)
    if not rendered:
        await _answer(cb, "no such user", True)
        return
    await _edit(cb, rendered[0], reply_markup=rendered[1])
    await _answer(cb)


@router.callback_query(F.data.startswith("adm:uprio:"))
async def cb_user_prio(cb: CallbackQuery) -> None:
    if not admin_only(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    _, _, uid_s, lvl_s = cb.data.split(":")
    uid, lvl = int(uid_s), int(lvl_s)
    db.set_priority(uid, lvl)
    await _answer(cb, f"Priority -> {_prio_badge(lvl)}")
    rendered = _render_user(uid)
    if rendered:
        await _edit(cb, rendered[0], reply_markup=rendered[1])


@router.callback_query(F.data.startswith("adm:ban:"))
async def cb_ban(cb: CallbackQuery) -> None:
    if not admin_only(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    _, _, uid_s, val_s = cb.data.split(":")
    uid, val = int(uid_s), int(val_s)
    if val == 1 and (uid == cb.from_user.id or uid in CONFIG.admin_ids):
        await _answer(cb, "Cannot ban an admin.", True)
        return
    if val == 1:
        db.ban_user(uid, "admin")
        try:
            await cb.bot.send_message(uid, "⛔ You have been banned by an admin.")
        except Exception:
            pass
    else:
        db.unban_user(uid, "admin")
        try:
            await cb.bot.send_message(uid, "✅ You have been unbanned by an admin. Send /start to continue.")
        except Exception:
            pass
    await _answer(cb, "Banned" if val else "Unbanned ✅")
    rendered = _render_user(uid)
    if rendered:
        await _edit(cb, rendered[0], reply_markup=rendered[1])


@router.callback_query(F.data.startswith("adm:clr:"))
async def cb_clr(cb: CallbackQuery) -> None:
    if not admin_only(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    uid = int(cb.data.split(":")[2])
    n = db.clear_strikes(uid)
    db.adjust_trust(uid, 20)
    await _answer(cb, f"Cleared {n} strike(s)")
    rendered = _render_user(uid)
    if rendered:
        await _edit(cb, rendered[0], reply_markup=rendered[1])


@router.callback_query(F.data.startswith("adm:rho:"))
async def cb_reset_helps(cb: CallbackQuery) -> None:
    if not admin_only(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    uid = int(cb.data.split(":")[2])
    db.reset_helps(uid)
    await _answer(cb, "helps reset")
    rendered = _render_user(uid)
    if rendered:
        await _edit(cb, rendered[0], reply_markup=rendered[1])


@router.callback_query(F.data.startswith("adm:adm:"))
async def cb_admin_toggle(cb: CallbackQuery) -> None:
    if not admin_only(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    _, _, uid_s, val_s = cb.data.split(":")
    uid, val = int(uid_s), int(val_s)
    if val == 0 and (uid == cb.from_user.id or uid in CONFIG.admin_ids):
        await _answer(cb, "Cannot demote this admin.", True)
        return
    if val == 1:
        db.promote_admin(uid)
        await _answer(cb, "Promoted")
    else:
        db.demote_admin(uid)
        await _answer(cb, "Demoted")
    rendered = _render_user(uid)
    if rendered:
        await _edit(cb, rendered[0], reply_markup=rendered[1])


@router.callback_query(F.data.startswith("adm:msg:"))
async def cb_msg(cb: CallbackQuery) -> None:
    if not admin_only(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    uid = int(cb.data.split(":")[2])
    try:
        await cb.bot.send_message(uid, "Admin reminder: please complete your pending task in the queue.")
        await _answer(cb, "Message sent")
    except Exception:
        await _answer(cb, "Could not DM user", True)


# ───────────────────────────── cheaters ─────────────────────────────


@router.callback_query(F.data == "adm:ch")
async def cb_cheaters(cb: CallbackQuery) -> None:
    if not admin_only(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    rows = db.cheaters()
    if not rows:
        await _edit(cb, "<b>🚫 Cheaters</b>\n\nNobody has active strikes right now.", reply_markup=kb_home())
        await _answer(cb)
        return
    lines = ["<b>🚫 Cheaters / Strikes</b>\n"]
    kb = []
    for r in rows[:12]:
        lines.append(
            f"• <code>{r['user_id']}</code> {_name(r)} — helps <b>{r['helps_done']}</b>,"
            f" strikes <b>{r['strikes']}</b> ({html.escape(r['kinds'] or '')})"
        )
        kb.append([_b(f"{_name(r)} ({r['user_id']})", f"adm:u:{r['user_id']}")])
    kb.append([_b("🔓 Unban Users", "adm:banned"), _b("« Menu", "adm:home")])
    await _edit(cb, "\n".join(lines), reply_markup=InlineKeyboardMarkup(inline_keyboard=kb))
    await _answer(cb)


# ───────────────────────────── leaderboard ─────────────────────────────


@router.callback_query(F.data == "adm:lb")
async def cb_lb(cb: CallbackQuery) -> None:
    if not admin_only(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    rows = db.leaderboard(include_admins=True)
    if not rows:
        await _edit(cb, "<b>🏆 Leaderboard</b>\n\nEmpty.", reply_markup=kb_home())
        await _answer(cb)
        return
    lines = ["<b>🏆 Leaderboard</b>\n"]
    for i, r in enumerate(rows, 1):
        lvl, _ = db.member_level(r)
        wins = int(r["wins_helped"] if "wins_helped" in r.keys() else 0)
        pts = int(r["bonus_points"] if "bonus_points" in r.keys() else 0)
        lines.append(f"{i}. {_name(r)} [{lvl}] — <b>{r['helps_done']}</b> helps · {wins} wins · <b>{pts} pts</b>")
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
    now_ts = int(time.time())
    for r in rows[:12]:
        lines.append(
            f"• <code>{r['helper_id']}</code> {_name(r)} → target <code>{r['target_id']}</code>"
            f" · assigned {_fmt_ago(now_ts - int(r['assigned_at']))}"
        )
    await _edit(cb, "\n".join(lines), reply_markup=kb_home())
    await _answer(cb)


# ───────────────────────────── log (paginated) ─────────────────────────────


@router.callback_query(F.data.startswith("adm:lg"))
async def cb_log(cb: CallbackQuery) -> None:
    if not admin_only(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    parts = cb.data.split(":")
    page = int(parts[2]) if len(parts) > 2 and parts[2].isdigit() else 0
    rows = db.recent_log(120)
    if not rows:
        await _edit(cb, "<b>🧾 Activity Log</b>\n\nEmpty.", reply_markup=kb_home())
        await _answer(cb)
        return
    per = 15
    total_pages = max(1, (len(rows) + per - 1) // per)
    page = max(0, min(page, total_pages - 1))
    chunk = rows[page * per:(page + 1) * per]
    lines = [f"<b>🧾 Activity Log</b> (page {page + 1}/{total_pages})\n"]
    for r in chunk:
        ts = time.strftime("%m-%d %H:%M", time.localtime(r["created_at"]))
        lines.append(f"{ts} · <b>{r['kind']}</b> · {r['user_id'] or ''} {html.escape(r['detail'] or '')}")
    kb = []
    nav = []
    if page > 0:
        nav.append(_b("◀️ Prev", f"adm:lg:{page - 1}"))
    if page + 1 < total_pages:
        nav.append(_b("Next ▶️", f"adm:lg:{page + 1}"))
    if nav:
        kb.append(nav)
    kb.append([_b("🔄 Refresh", f"adm:lg:{page}"), _b("« Menu", "adm:home")])
    await _edit(cb, "\n".join(lines), reply_markup=InlineKeyboardMarkup(inline_keyboard=kb))
    await _answer(cb)


# ───────────────────────────── admins ─────────────────────────────


@router.callback_query(F.data == "adm:admins")
async def cb_admins(cb: CallbackQuery) -> None:
    if not admin_only(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    admins = list(db.admin_users())
    seen = {r["user_id"] for r in admins}
    lines = ["<b>🛡 Admins</b>\n"]
    for r in admins:
        lines.append(f"• <code>{r['user_id']}</code> {_name(r)} ({_prio_badge(r['priority'])})")
    for cid in CONFIG.admin_ids:
        if cid not in seen:
            lines.append(f"• <code>{cid}</code> (config)")
    if not admins and not CONFIG.admin_ids:
        lines.append("— none")
    lines.append(f"\nCONFIG admin ids: <code>{', '.join(map(str, CONFIG.admin_ids)) or '—'}</code>")
    kb = [[_b("👥 Users", "adm:us:0"), _b("« Menu", "adm:home")]]
    await _edit(cb, "\n".join(lines), reply_markup=InlineKeyboardMarkup(inline_keyboard=kb))
    await _answer(cb)


# ───────────────────────────── winner proofs admin ─────────────────────────────


def _admin_proofs_view(page: int = 0) -> tuple[str, InlineKeyboardMarkup]:
    rows = db.list_winner_proofs(offset=0, limit=100, include_pending=True)
    per = 8
    total_pages = max(1, (len(rows) + per - 1) // per)
    page = max(0, min(page, total_pages - 1))
    chunk = rows[page * per:(page + 1) * per]
    lines = [f"<b>🖼 Winner Proofs Wall</b> ({len(rows)}, page {page + 1}/{total_pages})\n"]
    kb = []
    if not chunk:
        lines.append("No winner proofs yet. Tap 📸 Add Win Proof or pick a verified winner.")
    for r in chunk:
        tag = "📸" if r["kind"] == "screenshot" else "🏅"
        ts = time.strftime("%m-%d %H:%M", time.localtime(int(r["created_at"])))
        val = f" · ${html.escape(r['value'])}" if r["value"] else ""
        lines.append(f"• #{r['id']} {tag} <b>{html.escape(r['handle'] or 'Member')}</b>{val} · <code>{html.escape(r['code'] or '—')}</code> ({ts})")
        kb.append([_b(f"🗑 Delete #{r['id']} ({r['handle'] or 'proof'})", f"adm:pdel:{r['id']}:{page}")])
    nav = []
    if page > 0:
        nav.append(_b("◀️ Prev", f"adm:proofs:{page - 1}"))
    if page + 1 < total_pages:
        nav.append(_b("Next ▶️", f"adm:proofs:{page + 1}"))
    if nav:
        kb.append(nav)
    kb.append([_b("📸 Add Win Proof", "adm:add_proof"), _b("« Menu", "adm:home")])
    return "\n".join(lines), InlineKeyboardMarkup(inline_keyboard=kb)


@router.callback_query(F.data.startswith("adm:proofs:"))
async def cb_adm_proofs(cb: CallbackQuery) -> None:
    if not admin_only(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    parts = cb.data.split(":")
    page = int(parts[2]) if len(parts) > 2 and parts[2].isdigit() else 0
    txt, kb = _admin_proofs_view(page)
    await _edit(cb, txt, reply_markup=kb)
    await _answer(cb)


@router.callback_query(F.data.startswith("adm:pdel:"))
async def cb_adm_pdel(cb: CallbackQuery) -> None:
    if not admin_only(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    parts = cb.data.split(":")
    pid = int(parts[2]) if len(parts) > 2 and parts[2].isdigit() else 0
    page = int(parts[3]) if len(parts) > 3 and parts[3].isdigit() else 0
    if pid:
        db.delete_winner_proof(pid)
    txt, kb = _admin_proofs_view(page)
    await _edit(cb, txt, reply_markup=kb)
    await _answer(cb, f"Removed proof #{pid}")
