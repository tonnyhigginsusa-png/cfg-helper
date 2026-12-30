"""Community help bot — single-card newbie UI, 8 languages, verified links & anti-lie queue."""

from __future__ import annotations

import asyncio
import hashlib
import html
import logging
import os
import re
import tempfile
import time
from pathlib import Path
from urllib.parse import quote

from aiogram import Bot, Dispatcher, F
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.exceptions import TelegramBadRequest, TelegramForbiddenError
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import (
    BotCommand,
    CallbackQuery,
    FSInputFile,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    InputMediaPhoto,
    InputProfilePhotoStatic,
    MenuButtonCommands,
    Message,
    ReplyKeyboardRemove,
)

import ad_cards
import ai_brain
import click_tracker
import dashboard
import db
import i18n
import link_engine
import scheduler
import tt_qr
import tt_session
import win_cards
from config import BASE_DIR, CONFIG

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(levelname)s %(message)s")
logging.getLogger("httpx").setLevel(logging.WARNING)
log = logging.getLogger("bot")

dp = Dispatcher(storage=MemoryStorage())
link = link_engine.LinkResolver()
_qr_inflight: set[int] = set()
_bg_tasks: set[asyncio.Task] = set()
_SEEN_CACHE: dict[int, int] = {}

FAST_CLICK_SECONDS = scheduler.FAST_CLICK_SECONDS
MIN_HELP_GAP_SECONDS = 25
AUTO_BAN_STRIKES = scheduler.AUTO_BAN_STRIKES
VALUE_RE = re.compile(r"^\$?\s*(\d{1,6}(?:[.,]\d{1,2})?)\s*$")
AVATAR_PATH = BASE_DIR / "assets" / "bot_avatar.jpg"
WELCOME_BANNER_PATH = BASE_DIR / "assets" / "ai_welcome.jpg"
WINNERS_BANNER_PATH = BASE_DIR / "assets" / "ai_winners.jpg"


def _cb_int(data: str | None, idx: int = 1) -> int | None:
    try:
        parts = (data or "").split(":")
        return int(parts[idx]) if len(parts) > idx else None
    except (ValueError, TypeError):
        return None


async def _answer(cb: CallbackQuery, text: str | None = None, show_alert: bool = False) -> None:
    try:
        await cb.answer(text, show_alert=show_alert)
    except TelegramBadRequest:
        pass


async def _edit(cb: CallbackQuery, text: str, reply_markup=None) -> None:
    if cb.message and cb.message.photo:
        try:
            await cb.message.delete()
        except Exception:
            pass
        await cb.message.answer(text, reply_markup=reply_markup)
        return
    try:
        await cb.message.edit_text(text, reply_markup=reply_markup)
    except TelegramBadRequest as exc:
        if "message is not modified" not in str(exc):
            await cb.message.answer(text, reply_markup=reply_markup)


class Form(StatesGroup):
    waiting_code = State()
    waiting_value = State()
    waiting_timer = State()
    waiting_username = State()
    waiting_proof = State()
    waiting_win_proof = State()
    waiting_admin_proof = State()
    waiting_unban = State()
    waiting_prio_user = State()
    waiting_broadcast = State()
    waiting_channel = State()


def _lang(uid: int) -> str:
    now_t = int(time.time())
    if now_t - _SEEN_CACHE.get(int(uid), 0) >= 60:
        _SEEN_CACHE[int(uid)] = now_t
        try:
            db.touch_seen(uid)
        except Exception:
            pass
    return db.get_lang(uid)


def parse_duration_seconds(raw: str) -> int | None:
    """Parse '00:32:58', '32:58', '2h 30m', '45m', '1.5h', or '90s' into seconds."""
    s = (raw or "").strip().lower()
    if not s:
        return None
    if ":" in s:
        parts = s.split(":")
        if len(parts) not in (2, 3) or not all(p.strip().isdigit() for p in parts):
            return None
        nums = [int(p.strip()) for p in parts]
        if len(nums) == 3:
            hh, mm, ss = nums
            if mm >= 60 or ss >= 60:
                return None
            sec = hh * 3600 + mm * 60 + ss
        else:
            mm, ss = nums
            if ss >= 60:
                return None
            sec = mm * 60 + ss
        return sec if 0 < sec <= 30 * 86400 else None

    token_re = re.compile(r"\s*(\d+(?:\.\d+)?)\s*(days?|d|hours?|hrs?|hr|h|minutes?|mins?|min|m|seconds?|secs?|sec|s)?\s*")
    pos = 0
    total = 0.0
    while pos < len(s):
        m = token_re.match(s, pos)
        if not m or m.end() == pos:
            return None
        pos = m.end()
        val = float(m.group(1))
        u = m.group(2) or "m"
        if u.startswith("d"):
            total += val * 86400
        elif u.startswith("h"):
            total += val * 3600
        elif u.startswith("m"):
            total += val * 60
        else:
            total += val
    sec = int(total)
    return sec if 0 < sec <= 30 * 86400 else None


def _fmt_hms(seconds: int) -> str:
    if seconds <= 0:
        return "expired"
    hh, rem = divmod(int(seconds), 3600)
    mm, ss = divmod(rem, 60)
    return f"{hh:02d}:{mm:02d}:{ss:02d}"


def kb_after_start(lang: str = "en", uid: int | None = None) -> InlineKeyboardMarkup:
    """Ultra-simple phone-first menu: big Step 1 & Step 2 buttons on top, zero clutter."""
    rows = [
        [InlineKeyboardButton(text=i18n.t(lang, "btn_enter_link"), callback_data="enter_code")],
        [InlineKeyboardButton(text=i18n.t(lang, "btn_next_help"), callback_data="next_help")],
        [
            InlineKeyboardButton(text=i18n.t(lang, "btn_my_status"), callback_data="my_status"),
            InlineKeyboardButton(text=i18n.t(lang, "btn_news_feed"), callback_data="games_news"),
        ],
        [
            InlineKeyboardButton(text=i18n.t(lang, "btn_proofs"), callback_data="proofs:0"),
            InlineKeyboardButton(text=i18n.t(lang, "btn_share_bot"), callback_data="share_bot"),
        ],
        [
            InlineKeyboardButton(text=i18n.t(lang, "btn_howto"), callback_data="howto"),
            InlineKeyboardButton(text=i18n.t(lang, "btn_lang"), callback_data="pick_lang"),
        ],
    ]
    if uid is not None and db.is_admin(uid):
        rows.append([InlineKeyboardButton(text=i18n.t(lang, "btn_admin"), callback_data="open_admin")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def kb_lang() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="🇬🇧 English", callback_data="lang:en"),
                InlineKeyboardButton(text="🇸🇦 العربية", callback_data="lang:ar"),
            ],
            [
                InlineKeyboardButton(text="🇫🇷 Français", callback_data="lang:fr"),
                InlineKeyboardButton(text="🇪🇸 Español", callback_data="lang:es"),
            ],
            [
                InlineKeyboardButton(text="🇨🇳 中文", callback_data="lang:zh"),
                InlineKeyboardButton(text="🇧🇷 Português", callback_data="lang:pt"),
            ],
            [
                InlineKeyboardButton(text="🇷🇺 Русский", callback_data="lang:ru"),
                InlineKeyboardButton(text="🇹🇷 Türkçe", callback_data="lang:tr"),
            ],
        ]
    )


def kb_connect(lang: str = "en") -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=i18n.t(lang, "btn_conn_user"), callback_data="conn_user")],
            [InlineKeyboardButton(text=i18n.t(lang, "btn_conn_qr"), callback_data="qr_connect")],
            [InlineKeyboardButton(text=i18n.t(lang, "btn_conn_cookie"), callback_data="conn_cookie")],
            [InlineKeyboardButton(text=i18n.t(lang, "btn_menu"), callback_data="menu")],
        ]
    )


def kb_status(
    lang: str = "en",
    need_type: str = "any",
    slots_needed: int | None = None,
    paused_tid: int | None = None,
) -> InlineKeyboardMarkup:
    need_txt = i18n.t(lang, "btn_need_new") if need_type == "new_user" else i18n.t(lang, "btn_need_old")
    goal = int(slots_needed or CONFIG.slots_per_split)
    rows = [
        [InlineKeyboardButton(text=i18n.t(lang, "btn_replace_link"), callback_data="replace_link")],
    ]
    if paused_tid:
        rows.append([InlineKeyboardButton(text=i18n.t(lang, "btn_resume_now"), callback_data=f"resume_target:{paused_tid}")])
    rows += [
        [InlineKeyboardButton(text=i18n.t(lang, "btn_goal_label", goal=goal), callback_data="set_slots")],
        [InlineKeyboardButton(text=need_txt, callback_data="toggle_need")],
        [InlineKeyboardButton(text=i18n.t(lang, "btn_next_help"), callback_data="next_help")],
        [
            InlineKeyboardButton(text=i18n.t(lang, "btn_lb"), callback_data="lb"),
            InlineKeyboardButton(text=i18n.t(lang, "btn_qr_connect"), callback_data="connect_menu"),
        ],
        [
            InlineKeyboardButton(text=i18n.t(lang, "btn_refresh"), callback_data="my_status"),
            InlineKeyboardButton(text=i18n.t(lang, "btn_menu"), callback_data="menu"),
        ],
    ]
    return InlineKeyboardMarkup(inline_keyboard=rows)


def kb_assignment(
    assignment_id: int,
    lang: str = "en",
    track_url: str | None = None,
    open_url: str | None = None,
    step_open: bool = False,
) -> InlineKeyboardMarkup:
    rows = []
    if track_url:
        rows.append([InlineKeyboardButton(text=i18n.t(lang, "btn_open_in_tt"), url=track_url)])
        rows.append([InlineKeyboardButton(text=i18n.t(lang, "btn_done"), callback_data=f"done:{assignment_id}")])
    elif step_open:
        rows.append([InlineKeyboardButton(text=i18n.t(lang, "btn_open_step1"), callback_data=f"open_task:{assignment_id}")])
        rows.append([InlineKeyboardButton(text=i18n.t(lang, "btn_skip"), callback_data=f"skip:{assignment_id}")])
        return InlineKeyboardMarkup(inline_keyboard=rows)
    else:
        if open_url:
            rows.append([InlineKeyboardButton(text=i18n.t(lang, "btn_open_in_tt"), url=open_url)])
        rows.append([InlineKeyboardButton(text=i18n.t(lang, "btn_done"), callback_data=f"done:{assignment_id}")])
    rows.append([InlineKeyboardButton(text=i18n.t(lang, "btn_already_helped"), callback_data=f"already:{assignment_id}")])
    rows.append([InlineKeyboardButton(text=i18n.t(lang, "btn_target_maxed"), callback_data=f"maxed:{assignment_id}")])
    rows.append([InlineKeyboardButton(text=i18n.t(lang, "btn_daily_cap"), callback_data=f"limit:{assignment_id}")])
    rows.append([InlineKeyboardButton(text=i18n.t(lang, "btn_cant_help"), callback_data=f"fail:{assignment_id}")])
    rows.append([InlineKeyboardButton(text=i18n.t(lang, "btn_skip"), callback_data=f"skip:{assignment_id}")])
    rows.append([InlineKeyboardButton(text=i18n.t(lang, "btn_error_guide"), callback_data="help_tips")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def kb_dispute(assignment_id: int, lang: str = "en") -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text=i18n.t(lang, "btn_help_counted"), callback_data=f"help_thanks:{assignment_id}"),
                InlineKeyboardButton(text=i18n.t(lang, "btn_report_fake"), callback_data=f"dispute:{assignment_id}"),
            ],
            [InlineKeyboardButton(text=i18n.t(lang, "btn_my_status"), callback_data="my_status")],
        ]
    )


def kb_cancel(lang: str = "en", target: str = "menu") -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text=i18n.t(lang, "btn_cancel"), callback_data=target)]]
    )


def _build_home_card(uid: int, lang: str) -> tuple[str, InlineKeyboardMarkup]:
    u = db.get_user(uid)
    t_row = db.get_target_by_user(uid)
    helps = int(u["helps_done"]) if u else 0
    is_adm = db.is_admin(uid)

    has_active_link = bool(t_row and t_row["status"] != "expired")
    s1 = i18n.t(lang, "step1_done", code=html.escape(t_row["code"])) if has_active_link else i18n.t(lang, "step1_todo")
    if is_adm:
        s2 = f"👑 <b>Step 2: Admin Optional</b> — Helping is optional (helped {helps} · tap 🤝 Help Someone anytime, or just collect!)"
    elif helps > 0:
        s2 = i18n.t(lang, "step2_done", helps=helps)
    else:
        s2 = i18n.t(lang, "step2_todo")

    needed = t_row["slots_needed"] if t_row else CONFIG.slots_per_split
    filled = t_row["slots_filled"] if t_row else 0
    if t_row and t_row["status"] == "winner":
        s3 = i18n.t(lang, "step3_winner")
    elif t_row and t_row["status"] == "ready":
        s3 = i18n.t(lang, "step3_ready", filled=filled, needed=needed, hours=CONFIG.deadline_hours)
    else:
        s3 = i18n.t(lang, "step3_wait", filled=filled, needed=needed)

    if not has_active_link:
        hint = i18n.t(lang, "hint_1")
    elif is_adm:
        hint = "👑 Members are slashing your link automatically with top win priority!"
    elif helps == 0:
        hint = i18n.t(lang, "hint_2")
    else:
        hint = i18n.t(lang, "hint_3", needed=needed)

    checklist = "\n".join((s1, s2, s3))
    text = i18n.t(lang, "welcome", checklist=checklist, next_hint=hint, slots=int(needed))
    return text, kb_after_start(lang, uid=uid)


def _status_text(uid: int, lang: str) -> tuple[str, InlineKeyboardMarkup]:
    t_row = db.get_target_by_user(uid)
    p = db.pending_assignment(uid)
    acc = db.get_account(uid)
    u = db.get_user(uid)
    if not t_row:
        return i18n.t(lang, "no_target_yet"), kb_after_start(lang, uid=uid)

    now_ts = int(time.time())
    shown = (t_row["link"] or "").strip() or t_row["code"]
    q_left = int(t_row["deadline_at"]) - now_ts
    s_end = int(t_row["slash_deadline_at"] or 0) if "slash_deadline_at" in t_row.keys() else 0

    bar = "\u25b0" * int(t_row["slots_filled"]) + "\u25b1" * max(0, int(t_row["slots_needed"]) - int(t_row["slots_filled"]))
    val = (t_row["value"] or "").strip()
    acc_str = html.escape(acc["last_result"] or "✅") if (acc and acc["status"] == "ok") else "—"
    profile = html.escape(t_row["label_code"]) if t_row["label_code"] else acc_str
    helps = int(u["helps_done"]) if u else 0
    helps_today = int(u["helps_today"]) if u else 0
    wins_helped = int(u["wins_helped"]) if (u and "wins_helped" in u.keys()) else 0
    bonus_pts = int(u["bonus_points"]) if (u and "bonus_points" in u.keys()) else 0
    lvl, next_lvl = db.member_level(u)
    cap = CONFIG.daily_slash_limit
    left_today = max(0, cap - helps_today) if cap > 0 else "∞"
    need_type = (t_row["need_type"] if "need_type" in t_row.keys() else "any") or "any"
    need_str = i18n.t(lang, "btn_need_new") if need_type == "new_user" else i18n.t(lang, "btn_need_old")
    daily_line = (
        "\u2022 Mode: <b>👑 Admin VIP (Helping Optional)</b>"
        if db.is_admin(uid)
        else i18n.t(lang, "daily_left_line", left=left_today, cap=cap if cap > 0 else "∞")
    )

    cooldown_until = int(t_row["cooldown_until"] or 0) if "cooldown_until" in t_row.keys() else 0
    is_paused = cooldown_until > now_ts
    status_disp = f"{t_row['status']} ({_fmt_hms(cooldown_until - now_ts)})" if is_paused else t_row["status"]
    extra_lines = ""
    if val:
        extra_lines += f"\u2022 💰 <b>${html.escape(val)}</b>\n"
    if s_end > 0:
        extra_lines += f"\u2022 ⏱ <b>{_fmt_hms(s_end - now_ts)}</b>\n"
    body = i18n.t(
        lang,
        "status_card",
        filled=t_row["slots_filled"],
        needed=t_row["slots_needed"],
        bar=bar,
        daily_line=daily_line,
        helps=helps,
        wins_helped=wins_helped,
        bonus_pts=bonus_pts,
        need_str=need_str,
        status=html.escape(str(status_disp)),
        q_left=_fmt_hms(q_left),
        extra_lines=extra_lines,
        code=html.escape(t_row["code"]),
        link=html.escape(shown),
        profile=profile,
    )
    if p and not db.is_admin(uid):
        body += i18n.t(lang, "status_pending_hint")
    return body, kb_status(
        lang,
        need_type=need_type,
        slots_needed=int(t_row["slots_needed"]),
        paused_tid=int(t_row["id"]) if is_paused else None,
    )


def _ensure_user(msg: Message) -> str:
    u = msg.from_user
    if u:
        db.register_user(u.id, u.username, u.first_name)
        db.ensure_admin(u.id)
        return db.get_lang(u.id)
    return "en"


def _link_err_text(reason: str | None, lang: str = "en") -> str:
    r = reason or "unknown"
    if r == "link_inactive":
        return "That TikTok invite link is expired or inactive. Generate a fresh link in TikTok and send it again."
    if r in ("wrong_domain", "not_referral_link", "bad_input"):
        return i18n.t(lang, "err_bad_link")
    if r.startswith("api_"):
        return "TikTok rejected that link as unavailable or expired. Generate a fresh share link and try again."
    if r.startswith("net:"):
        return "Could not reach TikTok to check that link right now. Please try again in a moment."
    return f"Could not verify that link ({html.escape(r)}). Try a fresh share link or /cancel."


async def _clear_legacy_reply_kb(msg: Message, uid: int) -> None:
    """Remove any old bottom ReplyKeyboard once so only the clean single card appears."""
    key = f"rk_cleared_{uid}"
    if db.get_state(key, "0") == "1":
        return
    try:
        tmp = await msg.answer("⏳", reply_markup=ReplyKeyboardRemove())
        await tmp.delete()
    except Exception:
        pass
    db.set_state(key, "1")


@dp.message(CommandStart())
async def on_start(msg: Message, state: FSMContext) -> None:
    await state.clear()
    u = msg.from_user
    is_new = db.register_user(u.id, u.username, u.first_name)
    if is_new:
        parts = (msg.text or "").split(maxsplit=1)
        if len(parts) > 1 and parts[1].strip().startswith("ref_"):
            raw_ref = parts[1].strip()[4:]
            if raw_ref.isdigit():
                db.set_referrer(u.id, int(raw_ref))
    db.ensure_admin(u.id)
    promoted = db.claim_first_admin(u.id)
    await _clear_legacy_reply_kb(msg, u.id)
    lang = _lang(u.id)
    first = html.escape((u.first_name or "Friend").strip() or "Friend")
    if is_new:
        raw_lc = (getattr(u, "language_code", None) or "").split("-", 1)[0].lower()
        greet_lang = raw_lc if raw_lc in i18n.LANGS else lang
        s = db.public_stats(u.id)
        cap = i18n.t(
            greet_lang,
            "hero_welcome",
            name=first,
            users=f"{s['users']:,}",
            helps=f"{s['helps']:,}",
            winners=f"{s['winners']:,}",
            slots=CONFIG.slots_per_split,
        )
        sent = False
        cached_fid = db.get_state("welcome_banner_v2_fid", "")
        if cached_fid:
            try:
                await msg.answer_photo(cached_fid, caption=cap, reply_markup=kb_lang())
                sent = True
            except Exception:
                db.set_state("welcome_banner_v2_fid", "")
        if not sent and WELCOME_BANNER_PATH.exists():
            try:
                res_m = await msg.answer_photo(FSInputFile(WELCOME_BANNER_PATH), caption=cap, reply_markup=kb_lang())
                if res_m.photo:
                    db.set_state("welcome_banner_v2_fid", res_m.photo[-1].file_id)
                sent = True
            except Exception:
                pass
        if not sent:
            await msg.answer(cap, reply_markup=kb_lang())
        return
    txt, kb = _build_home_card(u.id, lang)
    s = db.public_stats(u.id)
    greet = i18n.t(
        lang,
        "welcome_back",
        name=first,
        users=f"{s['users']:,}",
        helps=f"{s['helps']:,}",
        winners=f"{s['winners']:,}",
        slots=CONFIG.slots_per_split,
    )
    if promoted:
        txt += "\n\n<b>You are the first admin.</b> Send /admin for the panel."
    sent_photo = False
    cached_fid = db.get_state("welcome_banner_v2_fid", "")
    if cached_fid and len(greet) <= 1024:
        try:
            await msg.answer_photo(cached_fid, caption=greet)
            sent_photo = True
        except Exception:
            db.set_state("welcome_banner_v2_fid", "")
    if not sent_photo and WELCOME_BANNER_PATH.exists() and len(greet) <= 1024:
        try:
            res_m = await msg.answer_photo(FSInputFile(WELCOME_BANNER_PATH), caption=greet)
            if res_m.photo:
                db.set_state("welcome_banner_v2_fid", res_m.photo[-1].file_id)
            sent_photo = True
        except Exception:
            pass
    if sent_photo:
        await msg.answer(txt, reply_markup=kb)
    else:
        await msg.answer(greet + "\n\n" + txt, reply_markup=kb)


@dp.message(Command("lang"))
async def cmd_lang(msg: Message, state: FSMContext) -> None:
    await state.clear()
    lang = _ensure_user(msg)
    await msg.answer(i18n.t(lang, "choose_lang"), reply_markup=kb_lang())


@dp.callback_query(F.data == "pick_lang")
async def cb_pick_lang(cb: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    lang = _lang(cb.from_user.id)
    await _edit(cb, i18n.t(lang, "choose_lang"), reply_markup=kb_lang())
    await _answer(cb)


@dp.callback_query(F.data.startswith("lang:"))
async def cb_set_lang(cb: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    code = cb.data.split(":")[1]
    db.register_user(cb.from_user.id, cb.from_user.username, cb.from_user.first_name)
    db.set_lang(cb.from_user.id, code)
    lang = _lang(cb.from_user.id)
    txt, kb = _build_home_card(cb.from_user.id, lang)
    await _edit(cb, i18n.t(lang, "lang_saved", slots=CONFIG.slots_per_split) + "\n\n" + txt, reply_markup=kb)
    await _answer(cb)


@dp.callback_query(F.data == "enter_code")
async def cb_enter_code(cb: CallbackQuery, state: FSMContext) -> None:
    lang = _lang(cb.from_user.id)
    if db.is_banned(cb.from_user.id):
        await _answer(cb, i18n.t(lang, "banned"), show_alert=True)
        return
    await state.set_state(Form.waiting_code)
    await _edit(cb, i18n.t(lang, "ask_link"), reply_markup=kb_cancel(lang))
    await _answer(cb)


@dp.callback_query(F.data == "replace_link")
async def cb_replace_link(cb: CallbackQuery, state: FSMContext) -> None:
    uid = cb.from_user.id
    lang = _lang(uid)
    if db.is_banned(uid):
        await _answer(cb, i18n.t(lang, "banned"), show_alert=True)
        return
    cur = db.get_target_by_user(uid)
    if cur and cur["status"] == "open":
        db.expire_target_by_id(int(cur["id"]))
        db.log_event("owner_expired", uid, f"replaced:{cur['code']}")
    await state.set_state(Form.waiting_code)
    await _edit(
        cb,
        "🔄 <b>Old link cleared — ready for your new link!</b>\n\n" + i18n.t(lang, "ask_link"),
        reply_markup=kb_cancel(lang),
    )
    await _answer(cb, "Paste your fresh TikTok link!")


@dp.callback_query(F.data.startswith("link_alive:"))
async def cb_link_alive(cb: CallbackQuery) -> None:
    uid = cb.from_user.id
    tid = _cb_int(cb.data, 1)
    ok = db.confirm_link_alive(uid, tid) if tid else False
    if ok:
        await _edit(cb, "✅ <b>Got it!</b> Your link stays active in the queue — just paste a new link whenever it finishes or expires.")
        await _answer(cb, "Confirmed active ✅")
    else:
        await _edit(
            cb,
            "⏰ That link is already closed/expired. Tap below to paste a fresh one!",
            reply_markup=InlineKeyboardMarkup(
                inline_keyboard=[[InlineKeyboardButton(text=i18n.t(_lang(uid), "btn_replace_link"), callback_data="replace_link")]]
            ),
        )
        await _answer(cb)


@dp.message(Command("cancel"))
async def on_cancel(msg: Message, state: FSMContext) -> None:
    lang = _ensure_user(msg)
    await state.clear()
    txt, kb = _build_home_card(msg.from_user.id, lang)
    await msg.answer(i18n.t(lang, "cancelled") + "\n\n" + txt, reply_markup=kb)


@dp.message(Form.waiting_code)
async def on_code(msg: Message, state: FSMContext) -> None:
    lang = _ensure_user(msg)
    if db.is_banned(msg.from_user.id):
        await state.clear()
        await msg.answer(i18n.t(lang, "banned"))
        return

    raw = (msg.text or "").strip()
    if not link_engine.looks_like_link(raw):
        await msg.answer(i18n.t(lang, "ask_link"), reply_markup=kb_cancel(lang))
        return

    res = await link.extract_from_link(raw)
    if not res.ok or not res.code:
        await msg.answer(_link_err_text(res.reason, lang), reply_markup=kb_cancel(lang))
        return
    code = res.code
    label_code = res.label
    sharer_id = res.sharer_id or ""
    link_url = link_engine.extract_first_url(raw) or raw

    dup = db.target_by_code(code) or db.target_by_code(link_url) or db.target_by_sharer(sharer_id)
    if dup and dup["user_id"] != msg.from_user.id:
        n_strikes = db.add_strike(msg.from_user.id, "duplicate_link", code[:20])
        if n_strikes >= AUTO_BAN_STRIKES and not db.is_admin(msg.from_user.id):
            db.ban_user(msg.from_user.id, "auto:duplicate_link")
            await state.clear()
            await msg.answer(i18n.t(lang, "banned"))
            return
        await msg.answer(i18n.t(lang, "dup_link"), reply_markup=kb_cancel(lang))
        return

    tgt = db.set_target(
        msg.from_user.id,
        code,
        label_code=label_code,
        link=link_url,
        sharer_id=sharer_id,
        game_kind=res.game_kind,
    )
    await state.clear()
    left = int(tgt["deadline_at"]) - int(time.time())
    who = f" · <b>{html.escape(label_code)}</b>" if label_code else ""
    timer_kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="⚡ 45m", callback_data="t_preset:45"),
                InlineKeyboardButton(text="⏱ 2h", callback_data="t_preset:120"),
                InlineKeyboardButton(text="⏱ 6h", callback_data="t_preset:360"),
            ],
            [
                InlineKeyboardButton(text="⏱ 12h", callback_data="t_preset:720"),
                InlineKeyboardButton(text="⏱ 24h", callback_data="t_preset:1440"),
                InlineKeyboardButton(text=i18n.t(lang, "btn_exact_time"), callback_data="set_timer"),
            ],
            [
                InlineKeyboardButton(text=i18n.t(lang, "btn_next_help"), callback_data="next_help"),
                InlineKeyboardButton(text=i18n.t(lang, "btn_my_status"), callback_data="my_status"),
            ],
        ]
    )
    await msg.answer(
        i18n.t(
            lang,
            "link_saved",
            code=html.escape(tgt["code"]),
            who=who,
            filled=tgt["slots_filled"],
            needed=tgt["slots_needed"],
            left=db.fmt_left(left),
        )
        + i18n.t(lang, "timer_q_prompt"),
        reply_markup=timer_kb,
    )
    await push_next_to(msg.from_user.id, msg.bot)
    try:
        newly_assigned = scheduler.auto_fill()
        for a_uid, a_row in newly_assigned:
            await send_assignment(a_uid, a_row, msg.bot)
        excl = {msg.from_user.id} | {int(a_uid) for a_uid, _ in newly_assigned}
        for u_row in db.new_link_notify_users(exclude_uids=excl, min_gap_sec=120, limit=100):
            await _send_help_nudge(
                msg.bot,
                int(u_row["user_id"]),
                u_row.get("lang") or "en",
                "nudge_new_link",
                aid=u_row.get("pending_aid"),
            )
    except Exception:
        log.exception("new_link fanout failed")


def _share_pack(uid: int, lang: str) -> tuple[str, str, InlineKeyboardMarkup]:
    uname = (db.get_state("bot_username", "tiktoksUSAbot") or "tiktoksUSAbot").lstrip("@")
    ref_url = f"https://t.me/{uname}?start=ref_{uid}"
    ad_txt = i18n.t(lang, "share_ad_text", url=ref_url)
    tg_url = f"https://t.me/share/url?url={quote(ref_url)}&text={quote(ad_txt)}"
    wa_url = f"https://wa.me/?text={quote(ad_txt)}"
    fb_url = f"https://www.facebook.com/sharer/sharer.php?u={quote(ref_url)}"
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=i18n.t(lang, "btn_send_to_friends"), url=tg_url)],
            [
                InlineKeyboardButton(text="💬 WhatsApp", url=wa_url),
                InlineKeyboardButton(text="📘 Facebook", url=fb_url),
            ],
            [InlineKeyboardButton(text=i18n.t(lang, "btn_ready_scripts"), callback_data="share_scripts")],
            [InlineKeyboardButton(text=i18n.t(lang, "btn_menu"), callback_data="menu")],
        ]
    )
    return ref_url, ad_txt, kb


@dp.callback_query(F.data == "share_scripts")
async def cb_share_scripts(cb: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    uid = cb.from_user.id
    lang = _lang(uid)
    uname = (db.get_state("bot_username", "tiktoksUSAbot") or "tiktoksUSAbot").lstrip("@")
    ref_url = f"https://t.me/{uname}?start=ref_{uid}"
    txt = i18n.t(lang, "share_scripts_pack", url=html.escape(ref_url))
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=i18n.t(lang, "btn_share_bot"), callback_data="share_bot")],
            [InlineKeyboardButton(text=i18n.t(lang, "btn_menu"), callback_data="menu")],
        ]
    )
    await _edit(cb, txt, reply_markup=kb)
    await _answer(cb)


@dp.callback_query(F.data == "share_bot")
async def cb_share_bot(cb: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    uid = cb.from_user.id
    lang = _lang(uid)
    u = db.get_user(uid)
    refs = int(u["referrals_ok"]) if u and "referrals_ok" in u.keys() and u["referrals_ok"] else 0
    pts = int(u["bonus_points"]) if u and "bonus_points" in u.keys() and u["bonus_points"] else 0
    ref_url, ad_txt, kb = _share_pack(uid, lang)
    txt = i18n.t(lang, "share_hub", url=html.escape(ref_url), ad=html.escape(ad_txt), refs=refs, pts=pts)
    await _edit(cb, txt, reply_markup=kb)
    await _answer(cb)


@dp.message(Command("invite", "share"))
async def cmd_share_bot(msg: Message, state: FSMContext) -> None:
    await state.clear()
    lang = _ensure_user(msg)
    uid = msg.from_user.id
    u = db.get_user(uid)
    refs = int(u["referrals_ok"]) if u and "referrals_ok" in u.keys() and u["referrals_ok"] else 0
    pts = int(u["bonus_points"]) if u and "bonus_points" in u.keys() and u["bonus_points"] else 0
    ref_url, ad_txt, kb = _share_pack(uid, lang)
    await msg.answer(
        i18n.t(lang, "share_hub", url=html.escape(ref_url), ad=html.escape(ad_txt), refs=refs, pts=pts),
        reply_markup=kb,
    )


@dp.callback_query(F.data == "help_tips")
async def cb_help_tips(cb: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    lang = _lang(cb.from_user.id)
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=i18n.t(lang, "btn_next_help"), callback_data="next_help")],
            [
                InlineKeyboardButton(text=i18n.t(lang, "btn_enter_link"), callback_data="enter_code"),
                InlineKeyboardButton(text=i18n.t(lang, "btn_menu"), callback_data="menu"),
            ],
        ]
    )
    await _edit(cb, i18n.t(lang, "error_guide_msg"), reply_markup=kb)
    await _answer(cb)


@dp.callback_query(F.data == "howto")
async def cb_howto(cb: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    lang = _lang(cb.from_user.id)
    hk = kb_after_start(lang, uid=cb.from_user.id)
    hk.inline_keyboard.insert(-1, [
        InlineKeyboardButton(text=i18n.t(lang, "btn_games_hub"), callback_data="games_hub"),
        InlineKeyboardButton(text=i18n.t(lang, "btn_error_guide"), callback_data="help_tips"),
    ])
    await _edit(
        cb,
        i18n.t(lang, "howto", slots=CONFIG.slots_per_split, hours=CONFIG.deadline_hours),
        reply_markup=hk,
    )
    await _answer(cb)


@dp.callback_query(F.data == "games_news")
@dp.callback_query(F.data.startswith("news_page:"))
async def cb_games_news(cb: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    uid = cb.from_user.id
    lang = _lang(uid)
    idx = _cb_int(cb.data, 1) if cb.data.startswith("news_page:") else 0
    idx = (idx or 0) % len(ad_cards.NEWS_KINDS)
    kind = ad_cards.NEWS_KINDS[idx]
    edit_m = cb.message if (cb.message and cb.message.photo) else None
    await _send_news_card(cb.bot, uid, lang, kind, idx=idx, browse=True, edit_msg=edit_m)
    await _answer(cb)


@dp.callback_query(F.data == "games_hub")
async def cb_games_hub(cb: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    lang = _lang(cb.from_user.id)
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=i18n.t(lang, "btn_paste_game_link"), callback_data="enter_code")],
            [
                InlineKeyboardButton(text=i18n.t(lang, "btn_next_help"), callback_data="next_help"),
                InlineKeyboardButton(text=i18n.t(lang, "btn_menu"), callback_data="menu"),
            ],
        ]
    )
    await _edit(cb, i18n.t(lang, "games_hub_msg"), reply_markup=kb)
    await _answer(cb)


def _proof_media_and_caption(p: dict, idx: int, total: int, uid: int | None = None) -> tuple[str | FSInputFile, str, InlineKeyboardMarkup]:
    s = db.public_stats(uid)
    kind_badge = "📸 Real Winner Screenshot" if p["kind"] == "screenshot" else "🏅 Verified Draw Receipt"
    ts = time.strftime("%d %b %Y · %H:%M UTC", time.gmtime(int(p["created_at"])))
    val_line = f"\n💰 Value: <b>${html.escape(p['value'])}</b>" if p.get("value") else ""
    note_line = f"\n💬 Note: <i>{html.escape(p['note'])}</i>" if p.get("note") else ""
    code_line = f"\n🔗 Code: <code>{html.escape(p['code'])}</code>" if p.get("code") else ""
    cap = (
        f"<b>🏆 VERIFIED WINNER PROOFS ({idx + 1}/{total})</b>\n"
        f"<i>👥 {s['users']:,} members · 🤝 {s['helps']:,} real helps · 🏆 {s['winners']:,} wins</i>\n\n"
        f"• Type: <b>{kind_badge}</b>\n"
        f"• Winner: <b>{html.escape(p.get('handle') or 'Verified Member')}</b>"
        f"{code_line}{val_line}{note_line}\n"
        f"• Confirmed: <b>{ts}</b>"
    )
    media: str | FSInputFile = p.get("photo_file_id") or ""
    if not media:
        t_row = db.target_by_id(int(p.get("target_id") or 0))
        filled = int(t_row["slots_filled"]) if t_row else CONFIG.slots_per_split
        needed = int(t_row["slots_needed"]) if t_row else CONFIG.slots_per_split
        card_path = win_cards.generate_winner_card(
            target_id=int(p.get("target_id") or p["id"]),
            handle=p.get("handle") or "Verified Member",
            code=p.get("code") or "VERIFIED",
            slots_filled=filled,
            slots_needed=needed,
            value=p.get("value") or "",
            created_at=int(p["created_at"]),
        )
        media = FSInputFile(card_path)
    nav = []
    if idx > 0:
        nav.append(InlineKeyboardButton(text="◀️ Newer", callback_data=f"proofs:{idx - 1}"))
    nav.append(InlineKeyboardButton(text=f"{idx + 1} / {total}", callback_data="noop"))
    if idx + 1 < total:
        nav.append(InlineKeyboardButton(text="Older ▶️", callback_data=f"proofs:{idx + 1}"))
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            nav,
            [
                InlineKeyboardButton(text="🔗 Send My Link", callback_data="enter_code"),
                InlineKeyboardButton(text="🏠 Main Menu", callback_data="menu"),
            ],
        ]
    )
    return media, cap, kb


@dp.callback_query(F.data == "noop")
async def cb_noop(cb: CallbackQuery) -> None:
    await _answer(cb)


@dp.callback_query(F.data.startswith("proofs:"))
async def cb_proofs(cb: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    lang = _lang(cb.from_user.id)
    idx = _cb_int(cb.data, 1) or 0
    total = db.count_winner_proofs()
    if total <= 0:
        s = db.public_stats(cb.from_user.id)
        cap = i18n.t(lang, "proofs_empty", users=f"{s['users']:,}", helps=f"{s['helps']:,}", winners=f"{s['winners']:,}")
        kb = InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(text=i18n.t(lang, "btn_enter_link"), callback_data="enter_code"),
                    InlineKeyboardButton(text=i18n.t(lang, "btn_next_help"), callback_data="next_help"),
                ],
                [
                    InlineKeyboardButton(text=i18n.t(lang, "btn_news_feed"), callback_data="games_news"),
                    InlineKeyboardButton(text=i18n.t(lang, "btn_menu"), callback_data="menu"),
                ],
            ]
        )
        win_fid = db.get_state("winners_banner_v2_fid", "")
        media: str | FSInputFile | None = win_fid or (FSInputFile(WINNERS_BANNER_PATH) if WINNERS_BANNER_PATH.exists() else None)
        if media and len(cap) <= 1024 and cb.message:
            try:
                if cb.message.photo:
                    await cb.message.edit_media(InputMediaPhoto(media=media, caption=cap), reply_markup=kb)
                else:
                    try:
                        await cb.message.delete()
                    except Exception:
                        pass
                    res_w = await cb.message.answer_photo(media, caption=cap, reply_markup=kb)
                    if res_w.photo:
                        db.set_state("winners_banner_v2_fid", res_w.photo[-1].file_id)
                await _answer(cb)
                return
            except Exception:
                if win_fid:
                    db.set_state("winners_banner_v2_fid", "")
        await _edit(cb, cap, reply_markup=kb)
        await _answer(cb)
        return
    idx = max(0, min(idx, total - 1))
    rows = db.list_winner_proofs(offset=idx, limit=1)
    p = rows[0]
    media, cap, kb = _proof_media_and_caption(p, idx, total, uid=cb.from_user.id)
    if cb.message and cb.message.photo:
        try:
            await cb.message.edit_media(InputMediaPhoto(media=media, caption=cap), reply_markup=kb)
            await _answer(cb)
            return
        except Exception:
            pass
    if cb.message:
        try:
            await cb.message.delete()
        except Exception:
            pass
        await cb.message.answer_photo(media, caption=cap, reply_markup=kb)
    await _answer(cb)


@dp.callback_query(F.data == "my_status")
async def cb_my_status(cb: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    lang = _lang(cb.from_user.id)
    txt, kb = _status_text(cb.from_user.id, lang)
    await _edit(cb, txt, reply_markup=kb)
    await _answer(cb)


@dp.callback_query(F.data == "menu")
async def cb_menu(cb: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    lang = _lang(cb.from_user.id)
    txt, kb = _build_home_card(cb.from_user.id, lang)
    await _edit(cb, txt, reply_markup=kb)
    await _answer(cb)


@dp.callback_query(F.data == "set_value")
async def cb_set_value(cb: CallbackQuery, state: FSMContext) -> None:
    lang = _lang(cb.from_user.id)
    await state.set_state(Form.waiting_value)
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=i18n.t(lang, "btn_clear_value"), callback_data="clear_value")],
            [InlineKeyboardButton(text=i18n.t(lang, "btn_cancel"), callback_data="menu")],
        ]
    )
    await _edit(cb, i18n.t(lang, "ask_value"), reply_markup=kb)
    await _answer(cb)


@dp.callback_query(F.data == "clear_value")
async def cb_clear_value(cb: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    lang = _lang(cb.from_user.id)
    db.set_target_value(cb.from_user.id, "")
    db.set_target_slash_deadline(cb.from_user.id, 0)
    txt, kb = _status_text(cb.from_user.id, lang)
    await _edit(cb, txt, reply_markup=kb)
    await _answer(cb, "Cleared")


@dp.message(Form.waiting_value)
async def on_value(msg: Message, state: FSMContext) -> None:
    lang = _ensure_user(msg)
    raw = (msg.text or "").strip()
    m = VALUE_RE.match(raw)
    if not m:
        await msg.answer("Send a number like <code>42.15</code>.", reply_markup=kb_cancel(lang, target="my_status"))
        return
    clean = m.group(1).replace(",", ".")
    ok = db.set_target_value(msg.from_user.id, clean)
    await state.clear()
    if ok:
        txt, kb = _status_text(msg.from_user.id, lang)
        tip = i18n.t(lang, "high_value_tip") if float(clean) > 100.0 else ""
        await msg.answer(f"💰 Saved: <b>${html.escape(clean)}</b>{tip}\n\n{txt}", reply_markup=kb)
    else:
        await msg.answer(i18n.t(lang, "no_target_yet"), reply_markup=kb_after_start(lang, uid=msg.from_user.id))


@dp.callback_query(F.data == "set_timer")
async def cb_set_timer(cb: CallbackQuery, state: FSMContext) -> None:
    lang = _lang(cb.from_user.id)
    await state.set_state(Form.waiting_timer)
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="⚡ 45m", callback_data="t_preset:45"),
                InlineKeyboardButton(text="⏱ 2h", callback_data="t_preset:120"),
                InlineKeyboardButton(text="⏱ 6h", callback_data="t_preset:360"),
            ],
            [
                InlineKeyboardButton(text="⏱ 12h", callback_data="t_preset:720"),
                InlineKeyboardButton(text="⏱ 24h (New)", callback_data="t_preset:1440"),
            ],
            [InlineKeyboardButton(text=i18n.t(lang, "btn_cancel"), callback_data="menu")],
        ]
    )
    await _edit(cb, i18n.t(lang, "ask_timer") + "\n\n<i>Or tap a quick preset below:</i>", reply_markup=kb)
    await _answer(cb)


@dp.callback_query(F.data.startswith("t_preset:"))
async def cb_quick_timer(cb: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    lang = _lang(cb.from_user.id)
    mins = _cb_int(cb.data, 1)
    if not mins or mins <= 0:
        await _answer(cb, "Invalid", True)
        return
    secs = mins * 60
    ok = db.set_target_slash_deadline(cb.from_user.id, int(time.time()) + secs)
    if not ok:
        await _answer(cb, "Add your link first!", True)
        return
    txt, kb = _status_text(cb.from_user.id, lang)
    await _edit(cb, f"⏱ Timer saved (<b>{_fmt_hms(secs)}</b>)\n\n{txt}", reply_markup=kb)
    await _answer(cb, f"Timer set: {_fmt_hms(secs)} ✅")


@dp.message(Form.waiting_timer)
async def on_timer(msg: Message, state: FSMContext) -> None:
    lang = _ensure_user(msg)
    secs = parse_duration_seconds(msg.text or "")
    if secs is None:
        await msg.answer("Use a format like <code>00:32:58</code>, <code>45m</code>, or <code>2h 15m</code>.", reply_markup=kb_cancel(lang, target="my_status"))
        return
    ends_at = int(time.time()) + secs
    ok = db.set_target_slash_deadline(msg.from_user.id, ends_at)
    await state.clear()
    if ok:
        txt, kb = _status_text(msg.from_user.id, lang)
        await msg.answer(f"⏱ Timer saved (<b>{_fmt_hms(secs)}</b>)\n\n{txt}", reply_markup=kb)
    else:
        await msg.answer(i18n.t(lang, "no_target_yet"), reply_markup=kb_after_start(lang, uid=msg.from_user.id))


@dp.message(Command("expiry"))
async def cmd_expiry(msg: Message) -> None:
    lang = _ensure_user(msg)
    parts = (msg.text or "").split(maxsplit=1)
    if len(parts) < 2:
        await msg.answer("Send remaining TikTok time like: <code>/expiry 00:32:58</code> or <code>/expiry 2h 30m</code>")
        return
    secs = parse_duration_seconds(parts[1])
    if secs is None:
        await msg.answer("Invalid time. Example: <code>/expiry 00:32:58</code> or <code>/expiry 45m</code>")
        return
    ok = db.set_target_slash_deadline(msg.from_user.id, int(time.time()) + secs)
    if ok:
        await msg.answer(f"⏱ TikTok slash expiry saved: <b>{_fmt_hms(secs)}</b>")
    else:
        await msg.answer(i18n.t(lang, "no_target_yet"))


@dp.callback_query(F.data == "toggle_need")
async def cb_toggle_need(cb: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    lang = _lang(cb.from_user.id)
    nxt = db.toggle_target_need_type(cb.from_user.id)
    if not nxt:
        await _answer(cb, "Add your link first", True)
        return
    txt, kb = _status_text(cb.from_user.id, lang)
    await _edit(cb, txt, reply_markup=kb)
    await _answer(cb, "Needs New User ✅" if nxt == "new_user" else "Existing/Old Users OK ✅")


@dp.callback_query(F.data == "set_slots")
async def cb_set_slots(cb: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    t_row = db.get_target_by_user(cb.from_user.id)
    if not t_row:
        await _answer(cb, "Add your link first!", True)
        return
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="⚡ 3 (Final Cut)", callback_data="slots_goal:3"),
                InlineKeyboardButton(text="🔹 5 (Small Cart)", callback_data="slots_goal:5"),
                InlineKeyboardButton(text="✅ 8 (Old-Users)", callback_data="slots_goal:8"),
            ],
            [
                InlineKeyboardButton(text="🔥 10 (Medium)", callback_data="slots_goal:10"),
                InlineKeyboardButton(text="💎 15 (Large)", callback_data="slots_goal:15"),
                InlineKeyboardButton(text="👑 20 (High Value)", callback_data="slots_goal:20"),
            ],
            [InlineKeyboardButton(text="« Back to My Status", callback_data="my_status")],
        ]
    )
    await _edit(
        cb,
        "<b>🎯 SET CLICKS GOAL (OLD vs NEW USERS)</b>\n\n"
        "In TikTok Slash &amp; Free, existing (old) accounts give small cuts:\n"
        "• <b>3</b> — card already at ~98–99% (just needs final push)\n"
        "• <b>5–8</b> — smaller carts ($30–$100) using old/existing users\n"
        "• <b>10–20</b> — higher-value carts ($120+)\n\n"
        f"Current goal: <b>{t_row['slots_needed']}</b> ({t_row['slots_filled']} filled). Pick a target below:",
        reply_markup=kb,
    )
    await _answer(cb)


@dp.callback_query(F.data.startswith("slots_goal:"))
async def cb_apply_slots_goal(cb: CallbackQuery) -> None:
    lang = _lang(cb.from_user.id)
    n = _cb_int(cb.data, 1)
    if n is None:
        await _answer(cb, "Invalid", True)
        return
    updated = db.set_target_slots_needed(cb.from_user.id, n)
    if not updated:
        await _answer(cb, "Add your link first!", True)
        return
    txt, kb = _status_text(cb.from_user.id, lang)
    await _edit(cb, txt, reply_markup=kb)
    await _answer(cb, f"Clicks goal updated → {updated['slots_needed']} ✅")


@dp.callback_query(F.data == "next_help")
async def cb_next_help(cb: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    uid = cb.from_user.id
    lang = _lang(uid)
    if db.is_banned(uid):
        await _answer(cb, i18n.t(lang, "banned"), show_alert=True)
        return
    a = db.pending_assignment(uid)
    if a:
        await send_assignment(uid, a, cb.bot)
        await _answer(cb)
        return
    is_adm = db.is_admin(uid)
    u = db.get_user(uid)
    if not is_adm and u and CONFIG.daily_slash_limit > 0 and int(u["helps_today"] or 0) >= CONFIG.daily_slash_limit:
        await _answer(cb, i18n.t(lang, "btn_daily_cap"), True)
        await cb.message.answer(
            i18n.t(lang, "daily_cap_reached", used=int(u["helps_today"] or 0), cap=CONFIG.daily_slash_limit),
            reply_markup=kb_after_start(lang, uid=uid),
        )
        return
    sent = await push_next_to(uid, cb.bot, allow_admin=is_adm)
    if sent:
        await _answer(cb)
    else:
        await _answer(cb)
        empty_kb = InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text=i18n.t(lang, "btn_enter_link"), callback_data="enter_code")],
                [
                    InlineKeyboardButton(text=i18n.t(lang, "btn_my_status"), callback_data="my_status"),
                    InlineKeyboardButton(text=i18n.t(lang, "btn_menu"), callback_data="menu"),
                ],
            ]
        )
        diag = db.explain_no_target(uid)
        if diag["open_others"] == 0:
            if is_adm:
                empty_msg = (
                    f"📭 <b>0 other open links available right now.</b>\n"
                    f"• Other targets: <b>{diag['ready_others']}</b> ready (full) · <b>{diag['expired_others']}</b> expired\n\n"
                    "Only your link is currently active — members without an active link are reminded automatically, "
                    "and you'll be pinged as soon as someone posts a fresh link!"
                )
                empty_kb.inline_keyboard.insert(
                    0,
                    [InlineKeyboardButton(text="🎯 View All Targets", callback_data="adm:tg:all:0")],
                )
            else:
                empty_msg = i18n.t(lang, "empty_queue_user")
        elif (diag["skipped"] or (is_adm and diag["paused"])) and not diag["helped"]:
            empty_msg = i18n.t(lang, "empty_skipped", skipped=diag["skipped"], paused=diag["paused"])
            empty_kb.inline_keyboard.insert(
                0,
                [InlineKeyboardButton(text=i18n.t(lang, "btn_try_latest"), callback_data="retry_skipped")],
            )
        elif diag["paused"] and not diag["helped"]:
            empty_msg = i18n.t(lang, "empty_paused", paused=diag["paused"])
        else:
            empty_msg = i18n.t(lang, "no_tasks")
        await cb.message.answer(empty_msg, reply_markup=empty_kb)
        try:
            for wu in db.empty_queue_wakeup_targets(exclude_uid=uid, min_gap_sec=7200):
                w_uid = int(wu["user_id"])
                w_lang = wu.get("lang") or "en"
                if wu.get("is_adm"):
                    w_txt = "🙋 <b>A member tapped 🤝 Help Someone and the queue has 0 open links right now.</b>\n\nSend your fresh TikTok link anytime so they can slash it immediately!"
                    w_kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text=i18n.t(w_lang, "btn_enter_link"), callback_data="enter_code")]])
                else:
                    w_txt = i18n.t(w_lang, "nudge_submit_link")
                    w_kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text=i18n.t(w_lang, "btn_enter_link"), callback_data="enter_code")]])
                try:
                    await cb.bot.send_message(w_uid, w_txt, reply_markup=w_kb)
                except Exception:
                    pass
        except Exception:
            log.exception("empty queue wakeup failed")


@dp.callback_query(F.data == "retry_skipped")
async def cb_retry_skipped(cb: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    uid = cb.from_user.id
    lang = _lang(uid)
    if db.is_banned(uid):
        await _answer(cb, i18n.t(lang, "banned"), show_alert=True)
        return
    a = db.assign_skipped_fallback(uid, include_paused=db.is_admin(uid)) or db.pending_assignment(uid)
    if a:
        await send_assignment(uid, a, cb.bot)
        await _answer(cb)
    else:
        await _answer(cb, "No open links right now.", show_alert=True)


async def push_next_to(user_id: int, bot: Bot, allow_admin: bool = False) -> bool:
    t_row = db.get_target_by_user(user_id)
    own = t_row["code"] if t_row else None
    a = scheduler.assign_if_idle(user_id, own_code=own, allow_admin=allow_admin)
    if not a:
        return False
    await send_assignment(user_id, a, bot)
    return True


async def send_assignment(user_id: int, a: dict, bot: Bot) -> None:
    a = dict(a)
    lang = _lang(user_id)
    code = a["code"]
    link_url = ""
    need_type = "any"
    with db.conn() as c:
        row = c.execute("SELECT link, need_type, game_kind FROM targets WHERE id=?", (a["target_id"],)).fetchone()
        if row:
            link_url = (row["link"] or "").strip()
            need_type = (row["need_type"] or "any")
            game_kind = (row["game_kind"] if "game_kind" in row.keys() else "slash") or "slash"
        else:
            game_kind = "slash"
    url = link_url or link_engine.share_url(code)
    g_tag = i18n.t(lang, f"game_tag_{game_kind}")
    badge = (i18n.t(lang, "badge_new_user") if need_type == "new_user" else i18n.t(lang, "badge_old_user")) + g_tag
    trk_url = click_tracker.tracker_url(a["id"])
    already_clicked = int(a.get("clicked_at") or 0) > 0
    if trk_url:
        txt = i18n.t(lang, "task_dm", url=html.escape(trk_url)) + badge
        kb = kb_assignment(a["id"], lang, track_url=trk_url)
    elif not already_clicked:
        txt = i18n.t(lang, "task_open_intro") + badge
        kb = kb_assignment(a["id"], lang, step_open=True)
    else:
        txt = i18n.t(lang, "task_dm", url=html.escape(url)) + badge
        kb = kb_assignment(a["id"], lang, open_url=url, step_open=False)
    try:
        await bot.send_message(user_id, txt, reply_markup=kb)
    except TelegramForbiddenError:
        db.mark_bot_blocked(user_id)
    except Exception:
        log.exception("send_assignment failed for %s", user_id)


@dp.callback_query(F.data.startswith("open_task:"))
async def cb_open_task(cb: CallbackQuery) -> None:
    uid = cb.from_user.id
    lang = _lang(uid)
    if db.is_banned(uid):
        await _answer(cb, i18n.t(lang, "banned"), show_alert=True)
        return
    aid = _cb_int(cb.data, 1)
    a = db.pending_assignment(uid)
    if aid is None or not a or a["id"] != aid:
        await _answer(cb, i18n.t(lang, "task_closed_toast"), show_alert=True)
        return
    info = db.mark_assignment_clicked(aid)
    if not info:
        await _answer(cb, i18n.t(lang, "task_closed_toast"), show_alert=True)
        return
    url = info["link"] or link_engine.share_url(info["code"])
    need_type = "any"
    game_kind = "slash"
    tgt = db.target_by_id(a["target_id"])
    if tgt:
        if "need_type" in tgt.keys():
            need_type = tgt["need_type"] or "any"
        if "game_kind" in tgt.keys():
            game_kind = tgt["game_kind"] or "slash"
    g_tag = i18n.t(lang, f"game_tag_{game_kind}")
    badge = (i18n.t(lang, "badge_new_user") if need_type == "new_user" else i18n.t(lang, "badge_old_user")) + g_tag
    txt = i18n.t(lang, "task_dm", url=html.escape(url)) + badge
    await _edit(cb, txt, reply_markup=kb_assignment(aid, lang, open_url=url, step_open=False))
    await _answer(cb, i18n.t(lang, "btn_open_in_tt"))


async def _finalize_help(bot: Bot, helper_id: int, aid: int, photo_file_id: str | None = None) -> dict | None:
    row = db.complete_assignment(aid, source="click")
    if not row:
        return None
    streak_days = db.streak_bump(helper_id)
    ref_inviter = int(row.get("_ref_credited_inviter") or 0)
    if ref_inviter:
        try:
            await bot.send_message(ref_inviter, i18n.t(_lang(ref_inviter), "ref_credited"))
        except Exception:
            pass
    if streak_days in (3, 5, 7, 14):
        try:
            await bot.send_message(
                helper_id,
                f"🔥 <b>{streak_days}-DAY STREAK!</b> Amazing consistency — keep going to boost your rank &amp; leaderboard points!",
            )
        except Exception:
            pass
    owner_id = int(row["user_id"])
    owner_lang = _lang(owner_id)
    h_u = db.get_user(helper_id)
    if db.is_admin(helper_id):
        helper_disp = "Verified Member"
    else:
        h_lbl = db.mask_member_label(h_u, helper_id)
        h_lvl, _ = db.member_level(h_u)
        helper_disp = f"{h_lbl} [{h_lvl}]"
    filled = int(row["slots_filled"])
    needed = int(row["slots_needed"])
    bar = "\u25b0" * filled + "\u25b1" * max(0, needed - filled)
    left = max(0, needed - filled)
    caption = i18n.t(
        owner_lang,
        "owner_ping_helped",
        helper=html.escape(helper_disp),
        filled=filled,
        needed=needed,
        bar=bar,
        left=left,
    )
    try:
        if photo_file_id:
            await bot.send_photo(owner_id, photo_file_id, caption=caption, reply_markup=kb_dispute(aid, owner_lang))
        else:
            await bot.send_message(owner_id, caption, reply_markup=kb_dispute(aid, owner_lang))
    except Exception:
        pass
    if row["status"] == "ready":
        ok, why = db.eligible_for_winner(row["user_id"])
        if not ok:
            db.log_event("ready_blocked", row["user_id"], why)
        else:
            # Ask owner to verify all slashes truly counted in TikTok before entering draw
            try:
                chk_kb = InlineKeyboardMarkup(
                    inline_keyboard=[
                        [InlineKeyboardButton(text="✅ Yes, all counted! Enter Draw", callback_data=f"readyok:{row['id']}")],
                        [InlineKeyboardButton(text="📊 Check My Status", callback_data="my_status")],
                    ]
                )
                await bot.send_message(
                    owner_id,
                    f"🎯 <b>Your link reached {row['slots_filled']}/{row['slots_needed']} helpers!</b>\n\n"
                    "Open TikTok now and make sure those slashes actually counted.\n"
                    "• If any helper lied, tap <b>❌ Report fake</b> on their alert above.\n"
                    "• If everything counted for real, tap <b>✅ Yes, all counted!</b> below to lock in for the winner draw.",
                    reply_markup=chk_kb,
                )
            except Exception:
                pass
            await notify_ready(bot, row)
    return row


@dp.callback_query(F.data.startswith("readyok:"))
async def cb_ready_ok(cb: CallbackQuery) -> None:
    tid = _cb_int(cb.data, 1)
    if tid is None:
        await _answer(cb, "Invalid.", True)
        return
    t_row = db.target_by_id(tid)
    if not t_row or int(t_row["user_id"]) != cb.from_user.id or t_row["status"] != "ready":
        await _answer(cb, "Target not ready or not yours.", True)
        return
    db.confirm_target_ready(cb.from_user.id)
    await _edit(cb, "✅ <b>Verified &amp; locked in!</b> You are now eligible for the next verified winner draw.")
    await _answer(cb, "Confirmed ✅")


@dp.callback_query(F.data.startswith("done:"))
async def cb_done(cb: CallbackQuery, state: FSMContext) -> None:
    uid = cb.from_user.id
    lang = _lang(uid)
    if db.is_banned(uid):
        await _answer(cb, i18n.t(lang, "banned"), show_alert=True)
        return
    aid = _cb_int(cb.data, 1)
    a = db.pending_assignment(uid)
    if aid is None or not a or a["id"] != aid:
        await _answer(cb, i18n.t(lang, "task_closed_toast"), show_alert=True)
        return
    u = db.get_user(uid)
    if u and int(u["last_help_at"] or 0) > 0 and (int(time.time()) - int(u["last_help_at"])) < MIN_HELP_GAP_SECONDS:
        wait_s = MIN_HELP_GAP_SECONDS - (int(time.time()) - int(u["last_help_at"]))
        await _answer(cb, i18n.t(lang, "wait_gap_toast", sec=wait_s), show_alert=True)
        return
    clicked_ts = int(a["clicked_at"] or 0) if "clicked_at" in a.keys() else 0
    if clicked_ts <= 0:
        await _answer(cb, i18n.t(lang, "open_link_first_toast"), show_alert=True)
        return
    fast_sec = ai_brain.fast_click_seconds()
    elapsed = int(time.time()) - clicked_ts
    if elapsed < fast_sec:
        with db.conn() as c:
            already = c.execute(
                "SELECT 1 FROM strikes WHERE user_id=? AND kind='too_fast' AND detail=? LIMIT 1",
                (uid, f"assign:{aid}"),
            ).fetchone()
        if already:
            await _answer(cb, i18n.t(lang, "too_fast", sec=fast_sec), show_alert=True)
            return
        n = db.add_strike(uid, "too_fast", f"assign:{aid}")
        await _answer(cb, i18n.t(lang, "too_fast", sec=fast_sec), show_alert=True)
        if n == 2 and not db.is_admin(uid):
            try:
                await cb.bot.send_message(uid, i18n.t(lang, "strike_warn_fast"))
            except Exception:
                pass
        if n >= AUTO_BAN_STRIKES and not db.is_admin(uid):
            db.ban_user(uid, "auto:fast_clicks")
            try:
                await cb.bot.send_message(uid, i18n.t(lang, "banned"))
            except Exception:
                pass
        return

    if db.get_state("proof_mode", "0") == "1":
        await state.set_state(Form.waiting_proof)
        await state.update_data(proof_aid=aid)
        await _edit(cb, i18n.t(lang, "ask_screenshot"), reply_markup=kb_cancel(lang))
        await _answer(cb)
        return

    row = await _finalize_help(cb.bot, uid, aid)
    if not row:
        await _edit(cb, i18n.t(lang, "task_closed_toast"))
        await _answer(cb)
        await push_next_to(uid, cb.bot)
        return
    await _edit(cb, i18n.t(lang, "recorded", code=html.escape(row.get("code", ""))))
    await _answer(cb)
    await push_next_to(uid, cb.bot)


@dp.message(Form.waiting_proof, F.photo)
async def on_proof_photo(msg: Message, state: FSMContext) -> None:
    lang = _ensure_user(msg)
    data = await state.get_data()
    aid = int(data.get("proof_aid") or 0)
    a = db.pending_assignment(msg.from_user.id)
    if not a or a["id"] != aid:
        await state.clear()
        await msg.answer("Task expired or already closed.", reply_markup=kb_after_start(lang, uid=msg.from_user.id))
        return
    photo = msg.photo[-1]
    if not db.claim_proof_hash(photo.file_unique_id, msg.from_user.id, aid):
        n = db.add_strike(msg.from_user.id, "fake_help", f"recycled_proof:{aid}")
        if n >= AUTO_BAN_STRIKES and not db.is_admin(msg.from_user.id):
            db.ban_user(msg.from_user.id, "auto:recycled_proof")
            await state.clear()
            await msg.answer(i18n.t(lang, "banned"))
            return
        await msg.answer(
            f"⚠️ <b>Duplicate screenshot detected!</b> You already used this image before (Strike {n}/{AUTO_BAN_STRIKES}). Send a fresh screenshot of this task.",
            reply_markup=kb_cancel(lang),
        )
        return
    await state.clear()
    row = await _finalize_help(msg.bot, msg.from_user.id, aid, photo_file_id=photo.file_id)
    if not row:
        await msg.answer("Task expired or already closed.", reply_markup=kb_after_start(lang, uid=msg.from_user.id))
        return
    await msg.answer(i18n.t(lang, "recorded", code=html.escape(row.get("code", ""))), reply_markup=kb_after_start(lang, uid=msg.from_user.id))
    await push_next_to(msg.from_user.id, msg.bot)
    try:
        newly_assigned = scheduler.auto_fill()
        for a_uid, a_row in newly_assigned:
            await send_assignment(a_uid, a_row, msg.bot)
        excl = {msg.from_user.id} | {int(a_uid) for a_uid, _ in newly_assigned}
        for u_row in db.new_link_notify_users(exclude_uids=excl, min_gap_sec=120, limit=100):
            await _send_help_nudge(
                msg.bot,
                int(u_row["user_id"]),
                u_row.get("lang") or "en",
                "nudge_new_link",
                aid=u_row.get("pending_aid"),
            )
    except Exception:
        log.exception("new_link fanout failed")


@dp.message(Form.waiting_proof)
async def on_proof_non_photo(msg: Message) -> None:
    lang = _ensure_user(msg)
    await msg.answer(i18n.t(lang, "ask_screenshot"))


@dp.callback_query(F.data.startswith("maxed:"))
async def cb_maxed(cb: CallbackQuery) -> None:
    uid = cb.from_user.id
    lang = _lang(uid)
    if db.is_banned(uid):
        await _answer(cb, i18n.t(lang, "banned"), show_alert=True)
        return
    aid = _cb_int(cb.data, 1)
    a = db.pending_assignment(uid)
    if aid is None or not a or a["id"] != aid:
        await _answer(cb, i18n.t(lang, "task_closed_toast"), show_alert=True)
        return
    tid = int(a["target_id"])
    db.fail_assignment(aid, reason="target_maxed")
    db.pause_target_cooldown(tid, hours=6)
    db.log_event("target_maxed", uid, f"target:{tid}")
    await _edit(cb, i18n.t(lang, "maxed_recorded"))
    await _answer(cb)
    tgt = db.target_by_id(tid)
    if tgt and tgt["status"] == "open":
        owner_id = int(tgt["user_id"])
        o_lang = _lang(owner_id)
        owner_kb = InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text=i18n.t(o_lang, "btn_replace_link"), callback_data="replace_link")],
                [InlineKeyboardButton(text=i18n.t(o_lang, "btn_switch_newuser"), callback_data=f"set_newuser:{tid}")],
                [InlineKeyboardButton(text=i18n.t(o_lang, "btn_resume_now"), callback_data=f"resume_target:{tid}")],
            ]
        )
        try:
            await cb.bot.send_message(
                owner_id,
                i18n.t(o_lang, "owner_maxed_alert", code=html.escape(tgt["code"])),
                reply_markup=owner_kb,
            )
        except Exception:
            pass
    await push_next_to(uid, cb.bot)


@dp.callback_query(F.data.startswith("already:"))
async def cb_already_helped(cb: CallbackQuery) -> None:
    uid = cb.from_user.id
    lang = _lang(uid)
    if db.is_banned(uid):
        await _answer(cb, i18n.t(lang, "banned"), show_alert=True)
        return
    aid = _cb_int(cb.data, 1)
    a = db.pending_assignment(uid)
    if aid is None or not a or a["id"] != aid:
        await _answer(cb, i18n.t(lang, "task_closed_toast"), show_alert=True)
        return
    db.fail_assignment(aid, reason="already_helped")
    db.log_event("already_helped", uid, f"target:{a['target_id']}")
    await _edit(cb, i18n.t(lang, "already_helped_msg"))
    await _answer(cb)
    await push_next_to(uid, cb.bot)


@dp.callback_query(F.data.startswith("resume_target:"))
async def cb_resume_target(cb: CallbackQuery) -> None:
    tid = _cb_int(cb.data, 1)
    ok = db.resume_target_cooldown(cb.from_user.id, tid) if tid else False
    if ok:
        txt, kb = _status_text(cb.from_user.id, _lang(cb.from_user.id))
        await _edit(cb, "▶️ <b>Link resumed!</b> Back in the active queue.\n\n" + txt, reply_markup=kb)
        await _answer(cb, "Resumed ✅")
    else:
        await _answer(cb, "Target not found.", True)


@dp.callback_query(F.data.startswith("set_newuser:"))
async def cb_set_newuser(cb: CallbackQuery) -> None:
    tid = _cb_int(cb.data, 1)
    ok = db.set_target_need_type(cb.from_user.id, tid, "new_user") if tid else False
    if ok:
        txt, kb = _status_text(cb.from_user.id, _lang(cb.from_user.id))
        await _edit(cb, "🆕 <b>Switched to New-User Mode!</b>\n\n" + txt, reply_markup=kb)
        await _answer(cb, "New-User Mode ✅")
    else:
        await _answer(cb, "Target not found.", True)


@dp.callback_query(F.data.startswith("fail:"))
async def cb_fail(cb: CallbackQuery) -> None:
    uid = cb.from_user.id
    lang = _lang(uid)
    if db.is_banned(uid):
        await _answer(cb, i18n.t(lang, "banned"), show_alert=True)
        return
    aid = _cb_int(cb.data, 1)
    a = db.pending_assignment(uid)
    if aid is None or not a or a["id"] != aid:
        await _answer(cb, "Task already closed.", show_alert=True)
        return
    if db.recent_fail_count(uid, hours=24) >= 6:
        db.fail_assignment(aid, reason="excess_fails")
        await _edit(cb, "⚠️ Too many blocked reports today. Tasks paused briefly to protect the queue.")
        await _answer(cb, "Paused", True)
        return
    res = db.fail_assignment(aid, reason="cant_help")
    await _edit(cb, i18n.t(lang, "cant_help_recorded"))
    await _answer(cb)
    if res and res["fail_count"] >= 2:
        db.log_event("target_flagged", None, f"target:{res['target_id']} fails:{res['fail_count']}")
        for admin in CONFIG.admin_ids:
            try:
                await cb.bot.send_message(
                    admin,
                    f"⚠️ Target <code>{html.escape(res['code'])}</code> was reported blocked/unreachable by {res['fail_count']} helpers.",
                )
            except Exception:
                pass
    await push_next_to(uid, cb.bot)


@dp.callback_query(F.data.startswith("help_thanks:"))
async def cb_help_thanks(cb: CallbackQuery) -> None:
    uid = cb.from_user.id
    lang = _lang(uid)
    aid = _cb_int(cb.data, 1)
    res = db.confirm_help_counted(aid, uid) if aid is not None else None
    if not res:
        await _answer(cb, "Already confirmed or closed.", show_alert=True)
        return
    txt = f"✅ <b>Confirmed!</b> Progress: <b>{res['filled']}/{res['needed']}</b> — thank you for keeping the queue honest!"
    try:
        if cb.message.photo:
            await cb.message.edit_caption(
                caption=txt,
                reply_markup=InlineKeyboardMarkup(
                    inline_keyboard=[[InlineKeyboardButton(text=i18n.t(lang, "btn_my_status"), callback_data="my_status")]]
                ),
            )
        else:
            await _edit(
                cb,
                txt,
                reply_markup=InlineKeyboardMarkup(
                    inline_keyboard=[[InlineKeyboardButton(text=i18n.t(lang, "btn_my_status"), callback_data="my_status")]]
                ),
            )
    except TelegramBadRequest:
        pass
    await _answer(cb, "Confirmed! Helper rewarded +5 pts 🎉")
    try:
        await cb.bot.send_message(
            res["helper_id"],
            f"🎉 <b>CONFIRMED BY MEMBER! (+5 Bonus Pts &amp; +5 Trust)</b>\n\n"
            f"Your slash on <code>{html.escape(res['code'])}</code> was confirmed as counted in TikTok! Keep up the awesome teamwork 🔥",
        )
    except Exception:
        pass


@dp.callback_query(F.data.startswith("dispute:"))
async def cb_dispute(cb: CallbackQuery) -> None:
    uid = cb.from_user.id
    lang = _lang(uid)
    aid = _cb_int(cb.data, 1)
    res = db.dispute_assignment(aid, reporter_id=uid) if aid is not None else None
    if not res:
        await _answer(cb, "Already reported or invalid.", show_alert=True)
        return
    try:
        if cb.message.photo:
            await cb.message.edit_caption(caption=i18n.t(lang, "fake_reported_owner"))
        else:
            await _edit(cb, i18n.t(lang, "fake_reported_owner"))
    except TelegramBadRequest:
        pass
    await _answer(cb, "Reported")
    helper_id = res["helper_id"]
    h_lang = _lang(helper_id)
    try:
        await cb.bot.send_message(
            helper_id,
            i18n.t(h_lang, "fake_reported_helper", code=html.escape(res["code"]), n=res["strikes"]),
        )
        if res["banned"]:
            await cb.bot.send_message(helper_id, i18n.t(h_lang, "banned"))
    except Exception:
        pass


@dp.callback_query(F.data.startswith("limit:"))
async def cb_daily_limit(cb: CallbackQuery) -> None:
    uid = cb.from_user.id
    lang = _lang(uid)
    if db.is_banned(uid):
        await _answer(cb, i18n.t(lang, "banned"), show_alert=True)
        return
    aid = _cb_int(cb.data, 1)
    a = db.pending_assignment(uid)
    if aid is None or not a or a["id"] != aid:
        await _answer(cb, i18n.t(lang, "task_closed_toast"), show_alert=True)
        return
    db.fail_assignment(aid, reason="daily_limit")
    db.mark_daily_limit_reached(uid, max(1, CONFIG.daily_slash_limit))
    await _edit(cb, i18n.t(lang, "limit_recorded"))
    await _answer(cb)


@dp.callback_query(F.data.startswith("skip:"))
async def cb_skip(cb: CallbackQuery) -> None:
    uid = cb.from_user.id
    lang = _lang(uid)
    if db.is_banned(uid):
        await _answer(cb, i18n.t(lang, "banned"), show_alert=True)
        return
    aid = _cb_int(cb.data, 1)
    a = db.pending_assignment(uid)
    if aid is None or not a or a["id"] != aid:
        await _answer(cb, i18n.t(lang, "task_closed_toast"), show_alert=True)
        return
    tgt = db.target_by_id(a["target_id"])
    if tgt and (tgt["need_type"] if "need_type" in tgt.keys() else "any") == "new_user":
        db.fail_assignment(aid, reason="need_new_user")
        await _edit(cb, i18n.t(lang, "skipped_msg"))
        await _answer(cb)
        await push_next_to(uid, cb.bot)
        return
    db.skip_assignment(aid)
    if db.is_admin(uid):
        await _edit(cb, i18n.t(lang, "skipped_msg"))
        await _answer(cb)
        return
    n = db.add_strike(uid, "skipped", "skip")
    await _edit(cb, i18n.t(lang, "skipped_msg"))
    if n == 2 and not db.is_admin(uid):
        try:
            await cb.bot.send_message(uid, i18n.t(lang, "strike_warn_skip"))
        except Exception:
            pass
    if n >= AUTO_BAN_STRIKES and not db.is_admin(uid):
        db.ban_user(uid, "auto:skips")
        try:
            await cb.bot.send_message(uid, i18n.t(lang, "banned"))
        except Exception:
            pass
        await _answer(cb, "Auto-banned")
    else:
        await _answer(cb, f"Skipped ({n}/{AUTO_BAN_STRIKES})")
    await push_next_to(uid, cb.bot)


async def notify_ready(bot: Bot, target: dict) -> None:
    text = (
        "<b>Target ready for the daily draw</b>\n\n"
        f"User: <code>{target['user_id']}</code>\n"
        f"Code: <code>{html.escape(target['code'])}</code>\n"
        f"Slots: <b>{target['slots_filled']}/{target['slots_needed']}</b>"
    )
    for admin in CONFIG.admin_ids:
        try:
            await bot.send_message(admin, text)
        except Exception:
            pass


# ───────────────────── TikTok Connect (3 easy methods) ─────────────────────


@dp.callback_query(F.data == "connect_menu")
async def cb_connect_menu(cb: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    lang = _lang(cb.from_user.id)
    if db.is_banned(cb.from_user.id):
        await _answer(cb, i18n.t(lang, "banned"), show_alert=True)
        return
    await _edit(cb, i18n.t(lang, "connect_menu"), reply_markup=kb_connect(lang))
    await _answer(cb)


@dp.callback_query(F.data == "conn_user")
async def cb_conn_user(cb: CallbackQuery, state: FSMContext) -> None:
    lang = _lang(cb.from_user.id)
    await state.set_state(Form.waiting_username)
    await _edit(cb, i18n.t(lang, "ask_username"), reply_markup=kb_cancel(lang, target="connect_menu"))
    await _answer(cb)


@dp.message(Form.waiting_username)
async def on_username_input(msg: Message, state: FSMContext) -> None:
    lang = _ensure_user(msg)
    raw = (msg.text or "").strip()
    info = await asyncio.to_thread(tt_session.check_username, raw)
    if not info.get("ok"):
        await msg.answer(
            "⚠️ Couldn't find that TikTok @username. Check the spelling (e.g. <code>@username</code>) and try again.",
            reply_markup=kb_cancel(lang, target="connect_menu"),
        )
        return
    await state.clear()
    handle = info["username"]
    name = info.get("screen_name") or handle
    db.set_account(msg.from_user.id, f"handle:{handle}")
    db.set_account_result(msg.from_user.id, "success")
    with db.conn() as c:
        c.execute("UPDATE accounts SET last_result=? WHERE user_id=?", (f"@{handle}", msg.from_user.id))
    await msg.answer(
        f"✅ <b>TikTok linked!</b>\nProfile: <b>{html.escape(name)}</b> (<code>@{html.escape(handle)}</code>)",
        reply_markup=kb_after_start(lang, uid=msg.from_user.id),
    )


@dp.callback_query(F.data == "conn_cookie")
async def cb_conn_cookie(cb: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    lang = _lang(cb.from_user.id)
    await _edit(
        cb,
        "🍪 Send <code>/connect sessionid=...</code> (or paste your 32-char hex sessionid directly).",
        reply_markup=kb_connect(lang),
    )
    await _answer(cb)


async def _save_and_check_session(uid: int, sid: str) -> str:
    info = await asyncio.to_thread(tt_session.check_session, sid)
    if info.get("ok"):
        tt_uid = str(info["user_id"])
        db.set_account(uid, f"uid:{tt_uid}")
        db.set_account_result(uid, "success")
        name = html.escape(info.get("screen_name") or tt_uid)
        with db.conn() as c:
            c.execute("UPDATE accounts SET last_result=? WHERE user_id=?", (f"uid:{tt_uid}", uid))
        return (
            f"✅ <b>Connected</b> — TikTok account: <b>{name}</b>"
            f"\nuser_id: <code>{html.escape(tt_uid)}</code>"
        )
    err = str(info.get("error") or "rejected")
    return f"⚠️ TikTok rejected that session ({html.escape(err)}). Try 👤 By @username instead."


def _extract_sid(arg: str) -> str:
    m = re.search(r"(?:^|;\s*)sessionid=([^;\s]+)", arg, re.I)
    if m:
        return m.group(1).strip()
    return arg.strip().split("=", 1)[-1].strip()


@dp.message(Command("connect"))
async def cmd_connect(msg: Message) -> None:
    _ensure_user(msg)
    if db.is_banned(msg.from_user.id):
        return
    parts = (msg.text or "").split(maxsplit=1)
    if len(parts) < 2 or not parts[1].strip():
        await msg.answer(i18n.t(_lang(msg.from_user.id), "connect_menu"), reply_markup=kb_connect(_lang(msg.from_user.id)))
        return
    arg = parts[1].strip()
    if arg.startswith("@"):
        info = await asyncio.to_thread(tt_session.check_username, arg)
        if info.get("ok"):
            handle = info["username"]
            db.set_account(msg.from_user.id, f"handle:{handle}")
            db.set_account_result(msg.from_user.id, "success")
            with db.conn() as c:
                c.execute("UPDATE accounts SET last_result=? WHERE user_id=?", (f"@{handle}", msg.from_user.id))
            await msg.answer(f"✅ Linked: <b>{html.escape(info['screen_name'])}</b> (<code>@{html.escape(handle)}</code>)")
        else:
            await msg.answer("⚠️ TikTok username not found.")
        return
    await msg.answer(await _save_and_check_session(msg.from_user.id, _extract_sid(arg)))


@dp.message(F.text.regexp(r"^\s*(?:sessionid\s*=\s*)?[0-9a-fA-F]{24,64}\s*$"))
async def on_raw_session(msg: Message) -> None:
    _ensure_user(msg)
    if db.is_banned(msg.from_user.id):
        return
    raw = (msg.text or "").strip()
    token = raw.split("=", 1)[1].strip() if "=" in raw else raw
    await msg.answer(await _save_and_check_session(msg.from_user.id, token))


async def _qr_flow(bot: Bot, uid: int) -> None:
    lang = _lang(uid)
    if uid in _qr_inflight:
        await bot.send_message(uid, "QR login is already open — use the QR image above or wait.")
        return
    _qr_inflight.add(uid)
    qr_path = str(Path(tempfile.gettempdir()) / f"qr_{uid}_{int(time.time())}.png")
    try:
        loop = asyncio.get_running_loop()
        ready = asyncio.Event()
        fut = loop.run_in_executor(
            None,
            lambda: tt_qr.run_qr_login(qr_path, lambda p: loop.call_soon_threadsafe(ready.set)),
        )
        try:
            await asyncio.wait_for(ready.wait(), 45)
            await bot.send_photo(
                uid,
                FSInputFile(qr_path),
                caption=i18n.t(lang, "qr_same_phone"),
            )
        except Exception:
            await bot.send_message(uid, "QR unavailable right now — use 👤 By @username instead (much faster!).", reply_markup=kb_connect(lang))
            return
        finally:
            try:
                if os.path.exists(qr_path):
                    os.remove(qr_path)
            except OSError:
                pass

        sid = None
        try:
            sid = await fut
        except Exception:
            pass
        if sid:
            await bot.send_message(uid, await _save_and_check_session(uid, sid), reply_markup=kb_after_start(lang, uid=uid))
        else:
            await bot.send_message(uid, "QR expired. Try 👤 By @username anytime.", reply_markup=kb_connect(lang))
    finally:
        _qr_inflight.discard(uid)


@dp.callback_query(F.data == "qr_connect")
async def cb_qr_connect(cb: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    lang = _lang(cb.from_user.id)
    if db.is_banned(cb.from_user.id):
        await _answer(cb, i18n.t(lang, "banned"), show_alert=True)
        return
    db.register_user(cb.from_user.id, cb.from_user.username, cb.from_user.first_name)
    await _answer(cb, "Opening QR…")
    await cb.message.answer("Generating TikTok QR (~5–10s)…")
    asyncio.create_task(_qr_flow(cb.bot, cb.from_user.id))


@dp.message(Command("qr"))
async def cmd_qr(msg: Message, state: FSMContext) -> None:
    await state.clear()
    _ensure_user(msg)
    if db.is_banned(msg.from_user.id):
        return
    await msg.answer("Generating TikTok QR (~5–10s)…")
    asyncio.create_task(_qr_flow(msg.bot, msg.from_user.id))


# ───────────────────── Info, Stats & Admin Commands ─────────────────────


@dp.callback_query(F.data == "lb")
async def cb_lb_public(cb: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    lang = _lang(cb.from_user.id)
    rows = db.leaderboard(10, include_admins=False)
    if not rows:
        await _edit(cb, i18n.t(lang, "lb_empty"), reply_markup=kb_after_start(lang, uid=cb.from_user.id))
        await _answer(cb)
        return
    lines = [i18n.t(lang, "lb_title")]
    seen_self = False
    for i, r in enumerate(rows, 1):
        uid_r = int(r["user_id"])
        if uid_r == cb.from_user.id:
            seen_self = True
        nm = html.escape(db.mask_member_label(r, uid_r))
        lvl, _ = db.member_level(r)
        wins = int(r["wins_helped"] if "wins_helped" in r.keys() else 0)
        pts = int(r["bonus_points"] if "bonus_points" in r.keys() else 0)
        lines.append(f"{i}. <b>{nm}</b> [{lvl}] — <b>{r['helps_done']}</b> helps · {wins} wins · <b>{pts} pts</b>")
    if not seen_self and not db.is_admin(cb.from_user.id):
        me = db.get_user(cb.from_user.id)
        if me:
            nm_me = html.escape(db.mask_member_label(me, cb.from_user.id))
            lvl_me, _ = db.member_level(me)
            pts_me = int(me["bonus_points"] if "bonus_points" in me.keys() else 0)
            lines.append(f"\n<i>Your rank: {nm_me} [{lvl_me}] — {me['helps_done']} helps · {pts_me} pts</i>")
    await _edit(cb, "\n".join(lines), reply_markup=kb_after_start(lang, uid=cb.from_user.id))
    await _answer(cb)


@dp.message(Command("status"))
async def cmd_status(msg: Message) -> None:
    uid = msg.from_user.id if msg.from_user else None
    s = db.public_stats(uid)
    await msg.answer(
        f"users: <b>{s['users']:,}</b>\nopen: <b>{s['open']:,}</b>\n"
        f"ready: <b>{s['ready']:,}</b>\nwinners: <b>{s['winners']:,}</b>\nhelps: <b>{s['helps']:,}</b>"
    )


@dp.message(Command("value"))
async def cmd_value(msg: Message) -> None:
    lang = _ensure_user(msg)
    parts = (msg.text or "").split(maxsplit=1)
    if len(parts) < 2:
        await msg.answer("Send your total value like: <code>/value 42.15</code>")
        return
    m = VALUE_RE.match(parts[1].strip())
    if not m:
        await msg.answer("Send a numeric value like: <code>/value 42.15</code>")
        return
    clean = m.group(1).replace(",", ".")
    ok = db.set_target_value(msg.from_user.id, clean)
    if ok:
        tip = i18n.t(lang, "high_value_tip") if float(clean) > 100.0 else ""
        await msg.answer(f"💰 Total value saved: <b>${html.escape(clean)}</b>{tip}")
    else:
        await msg.answer(i18n.t(lang, "no_target_yet"))


@dp.message(Command("id"))
async def cmd_id(msg: Message) -> None:
    await msg.answer(f"Your Telegram ID: <code>{msg.from_user.id}</code>")


@dp.message(Command("help"))
async def cmd_help(msg: Message) -> None:
    lang = _ensure_user(msg)
    txt = i18n.t(lang, "howto", slots=CONFIG.slots_per_split, hours=CONFIG.deadline_hours)
    if db.is_admin(msg.from_user.id) or msg.from_user.id in CONFIG.admin_ids:
        txt += (
            "\n\n<b>Admin</b>\n"
            "/admin · /stats · /users · /targets · /winner · /priority\n"
            "/proof on|off · /auto on|off · /ban &lt;id&gt; · /unban &lt;id|@user&gt; · /broadcast &lt;msg&gt;"
        )
    await msg.answer(txt, reply_markup=kb_after_start(lang, uid=msg.from_user.id))


@dp.callback_query(F.data == "open_admin")
async def cb_open_admin(cb: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    if not db.is_admin(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    await _edit(cb, dashboard.build_overview(), reply_markup=dashboard.kb_home())
    await _answer(cb)


@dp.callback_query(F.data == "adm:unban_prompt")
async def cb_unban_prompt(cb: CallbackQuery, state: FSMContext) -> None:
    if not db.is_admin(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    await state.set_state(Form.waiting_unban)
    await _edit(
        cb,
        "🔓 <b>Unban User</b>\n\nSend the user's Telegram <b>ID</b> or <b>@username</b> to unban them and clear their strikes.",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="« Back", callback_data="adm:banned")]]),
    )
    await _answer(cb)


@dp.message(Form.waiting_unban)
async def on_unban_input(msg: Message, state: FSMContext) -> None:
    if not db.is_admin(msg.from_user.id):
        await state.clear()
        return
    q = (msg.text or "").strip()
    u = db.find_user(q)
    uid = int(u["user_id"]) if u else (int(q) if q.lstrip("-").isdigit() else None)
    if uid is None:
        await msg.answer("⚠️ User not found. Send a numeric Telegram ID (e.g. <code>5838893855</code>) or an exact <code>@username</code>, or /cancel.")
        return
    await state.clear()
    db.unban_user(uid, "admin_prompt")
    try:
        await msg.bot.send_message(uid, "✅ You have been unbanned by an admin. Send /start to continue.")
    except Exception:
        pass
    await msg.answer(f"✅ Unbanned <code>{uid}</code> (strikes cleared).", reply_markup=dashboard.kb_home())


@dp.callback_query(F.data == "adm:prio_add")
async def cb_prio_add(cb: CallbackQuery, state: FSMContext) -> None:
    if not db.is_admin(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    await state.set_state(Form.waiting_prio_user)
    await _edit(
        cb,
        "⭐ <b>Add Priority User</b>\n\nSend their Telegram <b>ID</b> or <b>@username</b> (e.g. <code>5838893855</code> or <code>@alice</code>).\nAdd <code>1</code> or <code>2</code> at the end for VIP (1) or Top Priority (2, default).",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="« Back", callback_data="adm:prio")]]),
    )
    await _answer(cb)


@dp.message(Form.waiting_prio_user)
async def on_prio_input(msg: Message, state: FSMContext) -> None:
    if not db.is_admin(msg.from_user.id):
        await state.clear()
        return
    parts = (msg.text or "").strip().split()
    if not parts:
        await msg.answer("Send a Telegram ID or @username, or /cancel.")
        return
    u = db.find_user(parts[0])
    if not u:
        await msg.answer("⚠️ That user hasn't started the bot yet. Send a registered Telegram ID or @username, or /cancel.")
        return
    lvl = int(parts[1]) if len(parts) > 1 and parts[1] in ("0", "1", "2") else 2
    await state.clear()
    db.set_priority(int(u["user_id"]), lvl)
    badge = "👑 Top" if lvl >= 2 else ("⭐ VIP" if lvl == 1 else "Normal")
    await msg.answer(f"✅ Set priority for <code>{u['user_id']}</code> → <b>{badge}</b>.", reply_markup=dashboard.kb_home())


@dp.callback_query(F.data == "adm:bc")
async def cb_adm_bc(cb: CallbackQuery, state: FSMContext) -> None:
    if not db.is_admin(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    await state.set_state(Form.waiting_broadcast)
    await _edit(
        cb,
        "📣 <b>Broadcast Message</b>\n\nSend the message to deliver to all active (non-banned) users.",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="« Cancel", callback_data="adm:home")]]),
    )
    await _answer(cb)


@dp.message(Form.waiting_broadcast)
async def on_bc_input(msg: Message, state: FSMContext) -> None:
    if not db.is_admin(msg.from_user.id):
        await state.clear()
        return
    txt = (msg.text or "").strip()
    if not txt:
        await msg.answer("Send a text message or /cancel.")
        return
    await state.clear()
    await broadcast(msg.bot, html.escape(txt))
    await msg.answer("📣 Broadcast sent.", reply_markup=dashboard.kb_home())


@dp.callback_query(F.data == "adm:win_now")
async def cb_adm_win_now(cb: CallbackQuery) -> None:
    if not db.is_admin(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    res = scheduler.tick(force_winner=True)
    for uid, a in res.get("assigned") or []:
        await send_assignment(uid, a, cb.bot)
    winners = res.get("winners") or []
    if not winners:
        await _answer(cb, "No eligible ready target yet.", True)
        return
    await _announce_winners(cb.bot, winners)
    await _answer(cb, f"Picked {len(winners)} winner(s)!")
    await _edit(cb, dashboard.build_overview(), reply_markup=dashboard.kb_home())


@dp.callback_query(F.data == "adm:add_proof")
async def cb_adm_add_proof(cb: CallbackQuery, state: FSMContext) -> None:
    if not db.is_admin(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    await state.set_state(Form.waiting_admin_proof)
    await _edit(
        cb,
        "📸 <b>Add Verified Win Proof</b>\n\nSend a real TikTok winning screenshot photo here.\n<i>Optional caption format:</i> <code>$99.41 | Claimed free gifts!</code>",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="« Cancel", callback_data="adm:home")]]),
    )
    await _answer(cb)


@dp.message(Form.waiting_admin_proof, F.photo)
async def on_admin_proof_photo(msg: Message, state: FSMContext) -> None:
    if not db.is_admin(msg.from_user.id):
        await state.clear()
        return
    photo = msg.photo[-1]
    raw_cap = (msg.caption or "").strip()
    val, note = "", raw_cap
    if "|" in raw_cap:
        left, right = raw_cap.split("|", 1)
        m = VALUE_RE.match(left.strip())
        if m:
            val = m.group(1).replace(",", ".")
            note = right.strip()
    pid = db.add_winner_proof(
        user_id=msg.from_user.id,
        handle="Verified Member",
        value="",
        note=note or "Verified TikTok win!",
        photo_file_id=photo.file_id,
        file_unique_id=photo.file_unique_id,
        kind="screenshot",
        approved=1,
    )
    await state.clear()
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="📣 Broadcast Proof to All", callback_data=f"adm:bcproof:{pid}")],
            [InlineKeyboardButton(text="🖼 View Proofs Wall", callback_data="proofs:0")],
            [InlineKeyboardButton(text="« Admin Menu", callback_data="adm:home")],
        ]
    )
    await msg.answer(f"✅ <b>Saved to Winner Proofs Wall (#{pid})!</b>", reply_markup=kb)


@dp.message(Form.waiting_admin_proof)
async def on_admin_proof_non_photo(msg: Message) -> None:
    if not db.is_admin(msg.from_user.id):
        return
    await msg.answer("Please send a screenshot photo (with optional caption), or /cancel.")


@dp.callback_query(F.data.startswith("adm:bcproof:"))
async def cb_adm_bc_proof(cb: CallbackQuery) -> None:
    if not db.is_admin(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    pid = _cb_int(cb.data, 2)
    rows = db.list_winner_proofs(offset=0, limit=50, include_pending=True)
    p = next((r for r in rows if int(r["id"]) == pid), None) if pid else None
    if not p or not p.get("photo_file_id"):
        await _answer(cb, "Proof photo not found.", True)
        return
    val_txt = f" (${html.escape(p['value'])})" if p.get("value") else ""
    cap = (
        f"📸 <b>NEW VERIFIED WINNER PROOF{val_txt}!</b> 🏆\n\n"
        f"{html.escape(p.get('note') or 'Real slash completed!')}\n\n"
        "👉 Tap <b>/start → 📸 Winner Proofs</b> to browse all verified wins!"
    )
    for uid in db.active_user_ids():
        try:
            await cb.bot.send_photo(uid, p["photo_file_id"], caption=cap)
        except Exception:
            pass
    await _answer(cb, "Broadcasted to members ✅")


@dp.message(Command("admin"))
async def cmd_admin(msg: Message) -> None:
    if not db.is_admin(msg.from_user.id):
        return
    await msg.answer(dashboard.build_overview(), reply_markup=dashboard.kb_home())


@dp.message(Command("backup"))
async def cmd_backup_db(msg: Message) -> None:
    if not db.is_admin(msg.from_user.id):
        return
    tmp = str(Path(tempfile.gettempdir()) / f"bot_backup_{int(time.time())}.db")
    try:
        snap = db.dump_clean_snapshot(tmp)
        s = db.stats()
        await msg.answer_document(
            FSInputFile(snap, filename="bot_backup.db"),
            caption=f"💾 <b>DB Snapshot</b> — 👥 {s['users']} users · 🎯 {s['open']} open · 🤝 {s['helps']} helps\n<i>Send this file back anytime to restore/merge all users safely.</i>",
        )
    finally:
        try:
            if os.path.exists(tmp):
                os.remove(tmp)
        except OSError:
            pass


@dp.callback_query(F.data == "adm:toggle_promo_ads")
async def cb_adm_toggle_promo_ads(cb: CallbackQuery) -> None:
    if not db.is_admin(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    cur = ai_brain.is_promo_ads_auto()
    db.set_state("ai_promo_ads", "0" if cur else "1")
    db.log_event("ai_promo_ads", cb.from_user.id, "off" if cur else "on")
    txt, kb = dashboard._ai_view()
    await _edit(cb, txt, reply_markup=kb)
    await _answer(cb, f"Game Promo Ads {'OFF' if cur else 'ON'}")


@dp.callback_query(F.data == "adm:send_promo_now")
async def cb_adm_send_promo_now(cb: CallbackQuery) -> None:
    if not db.is_admin(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    due = db.due_promo_ad_nudges(cooldown_hours=0, min_age_sec=0, limit=50)
    sent = 0
    for row in due:
        if await _send_promo_ad(cb.bot, int(row["user_id"]), row.get("lang") or "en", row.get("kind") or "spinner"):
            sent += 1
        await asyncio.sleep(0.05)
    # Also preview one card directly to the triggering admin so they can verify how it looks!
    await _send_promo_ad(cb.bot, cb.from_user.id, _lang(cb.from_user.id), "pro_gifts")
    await _answer(cb, f"Sent {sent} promo AD(s) + preview in DM ✅", show_alert=True)


@dp.callback_query(F.data == "adm:wake_idle")
async def cb_adm_wake_idle(cb: CallbackQuery) -> None:
    if not db.is_admin(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    ts = db.now()
    admins = tuple(CONFIG.admin_ids) or (-1,)
    ph = ",".join("?" * len(admins))
    with db.conn() as c:
        rows = c.execute(
            f"SELECT u.user_id, u.lang, t.status AS t_status, t.code AS t_code,"
            f" COALESCE(t.cooldown_until, 0) AS t_cd, COALESCE(t.slots_filled, 0) AS filled,"
            f" COALESCE(t.slots_needed, ?) AS needed"
            f" FROM users u LEFT JOIN targets t ON t.user_id = u.user_id"
            f" WHERE u.banned=0 AND u.is_admin=0 AND u.user_id NOT IN ({ph})"
            f" ORDER BY COALESCE(u.last_seen_at, 0) ASC LIMIT 80",
            [CONFIG.slots_per_split, *admins],
        ).fetchall()
    sent = 0
    for r in rows:
        u_id = int(r["user_id"])
        u_lang = r["lang"] or "en"
        t_stat = r["t_status"] or ""
        t_code = r["t_code"] or ""
        is_paused = int(r["t_cd"] or 0) > ts
        if t_stat == "expired" or is_paused:
            txt = i18n.t(u_lang, "nudge_replace_expired", code=html.escape(t_code or "—"))
            img_path = ad_cards.promo_hero_image("slash")
            kb = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text=i18n.t(u_lang, "btn_replace_link"), callback_data="replace_link")],
                [
                    InlineKeyboardButton(text=i18n.t(u_lang, "btn_share_priority"), callback_data="share_bot"),
                    InlineKeyboardButton(text=i18n.t(u_lang, "btn_next_help"), callback_data="next_help"),
                ],
            ])
        elif t_stat == "open":
            txt = i18n.t(u_lang, "nudge_motivate_active", filled=int(r["filled"]), needed=int(r["needed"]))
            img_path = ad_cards.promo_hero_image("ticket")
            kb = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text=i18n.t(u_lang, "btn_next_help"), callback_data="next_help")],
                [
                    InlineKeyboardButton(text=i18n.t(u_lang, "btn_share_priority"), callback_data="share_bot"),
                    InlineKeyboardButton(text=i18n.t(u_lang, "btn_my_status"), callback_data="my_status"),
                ],
            ])
        else:
            txt = i18n.t(u_lang, "nudge_submit_link")
            img_path = ad_cards.promo_hero_image("welcome")
            kb = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text=i18n.t(u_lang, "btn_enter_link"), callback_data="enter_code")],
                [
                    InlineKeyboardButton(text=i18n.t(u_lang, "btn_share_priority"), callback_data="share_bot"),
                    InlineKeyboardButton(text=i18n.t(u_lang, "btn_next_help"), callback_data="next_help"),
                ],
            ])
        try:
            await cb.bot.send_photo(u_id, FSInputFile(img_path), caption=txt[:1024], reply_markup=kb)
            sent += 1
        except Exception:
            try:
                await cb.bot.send_message(u_id, txt, reply_markup=kb)
                sent += 1
            except Exception:
                pass
        await asyncio.sleep(0.05)
    await _answer(cb, f"Motivated {sent} member(s) (replace expired + share priority + AI banners) 🔥", show_alert=True)


@dp.callback_query(F.data == "adm:toggle_news_auto")
async def cb_adm_toggle_news_auto(cb: CallbackQuery) -> None:
    if not db.is_admin(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    cur = ai_brain.is_news_auto()
    db.set_state("ai_news_auto", "0" if cur else "1")
    db.log_event("ai_news_auto", cb.from_user.id, "off" if cur else "on")
    txt, kb = dashboard._ai_view()
    await _edit(cb, txt, reply_markup=kb)
    await _answer(cb, f"News Bulletins {'OFF' if cur else 'ON'}")


@dp.callback_query(F.data == "adm:send_news_now")
async def cb_adm_send_news_now(cb: CallbackQuery) -> None:
    if not db.is_admin(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    due = db.due_news_updates(cooldown_hours=0, min_age_sec=0, limit=50)
    sent = 0
    for row in due:
        if await _send_news_card(cb.bot, int(row["user_id"]), row.get("lang") or "en", row.get("kind") or "news_pro"):
            sent += 1
        await asyncio.sleep(0.05)
    await _send_news_card(cb.bot, cb.from_user.id, _lang(cb.from_user.id), "news_pro", idx=0, browse=True)
    await _answer(cb, f"Sent {sent} illustrated news bulletin(s) + preview ✅", show_alert=True)


@dp.callback_query(F.data == "adm:set_channel_prompt")
async def cb_adm_set_channel_prompt(cb: CallbackQuery, state: FSMContext) -> None:
    if not db.is_admin(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    await state.set_state(Form.waiting_channel)
    cur = db.get_state("public_channel", "") or "not set"
    await _edit(
        cb,
        f"📢 <b>Companion Public Channel</b>\n• Current: <code>{html.escape(cur)}</code>\n\n"
        "Make the bot an Admin of your public Telegram channel, then send its <b>@channel_username</b> (or numeric ID <code>-100...</code>), "
        "or send <code>off</code> to clear.",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="« Back", callback_data="adm:ai")]]),
    )
    await _answer(cb)


@dp.message(Form.waiting_channel)
async def on_channel_input(msg: Message, state: FSMContext) -> None:
    if not db.is_admin(msg.from_user.id):
        await state.clear()
        return
    raw = (msg.text or "").strip()
    await state.clear()
    if raw.lower() in ("off", "clear", "none"):
        db.set_state("public_channel", "")
        await msg.answer("✅ Public channel cleared.", reply_markup=dashboard.kb_home())
        return
    if not (raw.startswith("@") or raw.lstrip("-").isdigit()):
        await msg.answer("⚠️ Send a valid <code>@channelname</code> or <code>-100...</code> chat ID.", reply_markup=dashboard.kb_home())
        return
    db.set_state("public_channel", raw)
    await msg.answer(f"✅ Public channel set to <code>{html.escape(raw)}</code> — verified winners &amp; news will mirror there!", reply_markup=dashboard.kb_home())


@dp.callback_query(F.data == "adm:backup_db")
async def cb_adm_backup_db(cb: CallbackQuery) -> None:
    if not db.is_admin(cb.from_user.id):
        await _answer(cb, "admin only", True)
        return
    tmp = str(Path(tempfile.gettempdir()) / f"bot_backup_{int(time.time())}.db")
    try:
        snap = db.dump_clean_snapshot(tmp)
        s = db.stats()
        await cb.bot.send_document(
            cb.from_user.id,
            FSInputFile(snap, filename="bot_backup.db"),
            caption=f"💾 <b>DB Snapshot</b> — 👥 {s['users']} users · 🎯 {s['open']} open · 🤝 {s['helps']} helps\n<i>Send this .db file back anytime to restore/merge all users safely.</i>",
        )
        await _answer(cb, "Backup sent to DM ✅")
    finally:
        try:
            if os.path.exists(tmp):
                os.remove(tmp)
        except OSError:
            pass


@dp.message(F.document)
async def on_admin_db_upload(msg: Message) -> None:
    if not msg.from_user or not db.is_admin(msg.from_user.id):
        return
    doc = msg.document
    if not doc or not (doc.file_name or "").lower().endswith(".db"):
        return
    tmp = str(Path(tempfile.gettempdir()) / f"restore_{int(time.time())}.db")
    try:
        f = await msg.bot.get_file(doc.file_id)
        await msg.bot.download_file(f.file_path, destination=tmp)
        res = db.merge_users_and_targets_from_db(tmp)
        await msg.answer(
            f"✅ <b>Safe Non-Destructive DB Merge Done!</b>\n"
            f"• Restored users: <b>{res['added_users']}</b>\n"
            f"• Restored targets: <b>{res['added_targets']}</b>\n"
            "<i>All existing joined users stay 100% safe!</i>",
        )
    except Exception as exc:
        await msg.answer(f"⚠️ Could not restore that DB file: <code>{html.escape(str(exc))}</code>")
    finally:
        try:
            if os.path.exists(tmp):
                os.remove(tmp)
        except OSError:
            pass


@dp.message(Command("stats"))
async def cmd_stats(msg: Message) -> None:
    if not db.is_admin(msg.from_user.id):
        return
    s = db.stats()
    await msg.answer(
        f"<b>Admin stats</b>\nusers: {s['users']}\nopen: {s['open']}\n"
        f"ready: {s['ready']}\nwinners: {s['winners']}\nhelps: {s['helps']}"
    )


async def _announce_winners(bot: Bot, winners: list[dict]) -> None:
    for w in winners:
        w_uid = int(w["user_id"])
        is_adm = db.is_admin(w_uid)
        url = (w.get("link") or "").strip() or link_engine.share_url(w["code"])
        u_owner = db.get_user(w_uid)
        handle = "Verified Member" if is_adm else db.mask_member_label(u_owner, w_uid)
        # Never expose an admin's earnings/value or identity publicly
        pub_val = "" if is_adm else (w.get("value") or "").strip()
        card_path = win_cards.generate_winner_card(
            target_id=int(w["id"]),
            handle=handle,
            code=w["code"],
            slots_filled=int(w.get("slots_filled") or CONFIG.slots_per_split),
            slots_needed=int(w.get("slots_needed") or CONFIG.slots_per_split),
            value=pub_val,
        )
        if not is_adm:
            existing = db.list_winner_proofs(offset=0, limit=30, include_pending=True)
            if not any(int(r.get("target_id") or 0) == int(w["id"]) for r in existing):
                db.add_winner_proof(
                    user_id=w_uid,
                    target_id=int(w["id"]),
                    handle=handle,
                    code=w["code"],
                    value=pub_val,
                    note="Verified Daily Draw Winner",
                    kind="verified_card",
                    approved=1,
                )

            txt = (
                "<b>🏆 VERIFIED DAILY WINNER</b>\n\n"
                f"Winner: <b>{html.escape(handle)}</b>\n"
                f"Code: <code>{html.escape(w['code'])}</code>\n"
                f"Link: {html.escape(url)}\n"
                "Verified real slashes — tap <b>📸 Winner Proofs</b> to see the receipt card!"
            )
            await broadcast(bot, txt)
        win_kb = InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="🎉 Confirmed! My Slash Worked", callback_data=f"winok:{w['id']}")],
                [InlineKeyboardButton(text="📸 Share Win Screenshot (+50 Pts)", callback_data=f"post_win_proof:{w['id']}")],
                [InlineKeyboardButton(text="⚠️ Problem / Someone Lied", callback_data=f"winbad:{w['id']}")],
            ]
        )
        w_lang = _lang(w_uid)
        win_cap = i18n.t(w_lang, "win_owner_dm", code=html.escape(w["code"]))
        try:
            sent_w = await bot.send_photo(w["user_id"], FSInputFile(card_path), caption=win_cap, reply_markup=win_kb)
            if sent_w.photo:
                with db.conn() as c:
                    c.execute(
                        "UPDATE winner_proofs SET photo_file_id=? WHERE target_id=? AND kind='verified_card' AND photo_file_id=''",
                        (sent_w.photo[-1].file_id, int(w["id"])),
                    )
        except Exception:
            try:
                await bot.send_message(w["user_id"], win_cap, reply_markup=win_kb)
            except Exception:
                pass
        pub_ch = (db.get_state("public_channel", "") or "").strip()
        if pub_ch:
            try:
                ch_cap = (
                    f"🏆 <b>VERIFIED DRAW WINNER</b>\n"
                    f"• Winner: <b>{html.escape(handle)}</b>\n"
                    f"• Slots: <b>{w['slots_filled']}/{w['slots_needed']}</b> verified taps\n"
                    "Join the 24/7 queue via @tiktoksUSAbot"
                )
                await bot.send_photo(pub_ch, FSInputFile(card_path), caption=ch_cap)
            except Exception:
                pass
        for hid in w.get("_supporters") or []:
            h_lang = _lang(int(hid))
            try:
                await bot.send_message(hid, i18n.t(h_lang, "win_supporter_dm", code=html.escape(w["code"])))
            except Exception:
                pass


@dp.callback_query(F.data.startswith("winok:"))
async def cb_win_ok(cb: CallbackQuery) -> None:
    tid = _cb_int(cb.data, 1)
    t_row = db.target_by_id(tid) if tid is not None else None
    if not t_row or int(t_row["user_id"]) != cb.from_user.id:
        await _answer(cb, "Not yours.", True)
        return
    db.log_event("winner_confirmed", cb.from_user.id, f"target:{tid}")
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="📸 Share Win Screenshot (+50 Pts)", callback_data=f"post_win_proof:{tid}")],
            [InlineKeyboardButton(text="🏠 Main Menu", callback_data="menu")],
        ]
    )
    await _edit(
        cb,
        "🎉 <b>Awesome! Your verified win is locked in.</b>\n\nWant to inspire the community? Tap below to share your TikTok win screenshot (+50 bonus pts) or paste a new link anytime!",
        reply_markup=kb,
    )
    await _answer(cb, "All set! ✅")


@dp.callback_query(F.data.startswith("post_win_proof:"))
async def cb_post_win_proof(cb: CallbackQuery, state: FSMContext) -> None:
    tid = _cb_int(cb.data, 1)
    t_row = db.target_by_id(tid) if tid is not None else None
    if not t_row or int(t_row["user_id"]) != cb.from_user.id or t_row["status"] != "winner":
        await _answer(cb, "Only the verified winner can upload this proof.", True)
        return
    await state.set_state(Form.waiting_win_proof)
    await state.update_data(win_proof_tid=tid)
    await _edit(
        cb,
        "📸 <b>Share Your Real Win Screenshot (+50 Bonus Pts!)</b>\n\nSend a screenshot of your TikTok reward / 0.00 slashed screen here (crop out personal info if you want).",
        reply_markup=kb_cancel(_lang(cb.from_user.id)),
    )
    await _answer(cb)


@dp.message(Form.waiting_win_proof, F.photo)
async def on_win_proof_photo(msg: Message, state: FSMContext) -> None:
    lang = _ensure_user(msg)
    data = await state.get_data()
    tid = int(data.get("win_proof_tid") or 0)
    t_row = db.target_by_id(tid)
    if not t_row or int(t_row["user_id"]) != msg.from_user.id or t_row["status"] != "winner":
        await state.clear()
        await msg.answer("Target not eligible for win proof.", reply_markup=kb_after_start(lang, uid=msg.from_user.id))
        return
    photo = msg.photo[-1]
    if not db.claim_proof_hash(photo.file_unique_id, msg.from_user.id, -tid):
        await msg.answer("⚠️ That screenshot was already uploaded! Send a fresh screenshot photo or /cancel.", reply_markup=kb_cancel(lang))
        return
    u = db.get_user(msg.from_user.id)
    is_adm = db.is_admin(msg.from_user.id)
    handle = "Verified Member" if is_adm else db.mask_member_label(u, msg.from_user.id)
    val = "" if is_adm else (t_row["value"] or "").strip()
    db.add_winner_proof(
        user_id=msg.from_user.id,
        target_id=tid,
        handle=handle,
        code=t_row["code"],
        value=val,
        note=(msg.caption or "").strip() or "Verified winner screenshot",
        photo_file_id=photo.file_id,
        file_unique_id=photo.file_unique_id,
        kind="screenshot",
        approved=1,
    )
    with db.conn() as c:
        c.execute("UPDATE users SET bonus_points=bonus_points+50 WHERE user_id=?", (msg.from_user.id,))
    await state.clear()
    await msg.answer(
        "🎉📸 <b>Win screenshot posted to 🏆 Winner Proofs (+50 bonus pts)!</b>\nThank you for proving real wins to the community!",
        reply_markup=kb_after_start(lang, uid=msg.from_user.id),
    )
    await broadcast(
        msg.bot,
        f"📸 <b>{html.escape(handle)}</b> just shared a real TikTok win screenshot! Tap <b>/start → 📸 Winner Proofs</b> to view it.",
    )


@dp.message(Form.waiting_win_proof)
async def on_win_proof_non_photo(msg: Message) -> None:
    await msg.answer("Send a screenshot photo of your win, or /cancel.")


@dp.callback_query(F.data.startswith("winbad:"))
async def cb_win_bad(cb: CallbackQuery) -> None:
    tid = _cb_int(cb.data, 1)
    t_row = db.target_by_id(tid) if tid is not None else None
    if not t_row or int(t_row["user_id"]) != cb.from_user.id:
        await _answer(cb, "Not yours.", True)
        return
    db.log_event("winner_issue", cb.from_user.id, f"target:{tid}")
    for adm in CONFIG.admin_ids:
        try:
            await cb.bot.send_message(
                adm,
                f"⚠️ Winner <code>{cb.from_user.id}</code> reported an issue on target <code>{html.escape(t_row['code'])}</code> (id {tid}). Check /admin → Targets.",
            )
        except Exception:
            pass
    await _edit(cb, "⚠️ Reported to admin for review. Check your helper alerts above and tap <b>❌ Report fake</b> on anyone who lied.")
    await _answer(cb, "Reported to admin")


@dp.message(Command("winner"))
async def cmd_winner(msg: Message) -> None:
    if not db.is_admin(msg.from_user.id):
        return
    res = scheduler.tick(force_winner=True)
    for uid, a in res.get("assigned") or []:
        await send_assignment(uid, a, msg.bot)
    winners = res.get("winners") or []
    if not winners:
        await msg.answer("No eligible ready target in the queue right now.")
        return
    await _announce_winners(msg.bot, winners)
    await msg.answer(f"Picked and announced <b>{len(winners)}</b> winner(s).")


@dp.message(Command("users"))
async def cmd_users(msg: Message) -> None:
    if not db.is_admin(msg.from_user.id):
        return
    rows = db.all_users(limit=50)
    if not rows:
        await msg.answer("No users yet.")
        return
    lines = [f"<b>Users</b> ({len(rows)})"]
    for r in rows[:40]:
        star = " ★" if r["is_admin"] else ""
        ban = " ⛔" if r["banned"] else ""
        lines.append(f"• <code>{r['user_id']}</code> {html.escape(r['username'] or r['first_name'] or '-')}{star}{ban} — {r['helps_done']} helps")
    await msg.answer("\n".join(lines))


@dp.message(Command("targets"))
async def cmd_targets(msg: Message) -> None:
    if not db.is_admin(msg.from_user.id):
        return
    rows = db.all_targets(limit=40)
    if not rows:
        await msg.answer("No targets yet.")
        return
    lines = [f"<b>Targets</b> ({len(rows)})"]
    for r in rows[:30]:
        left = db.fmt_left(int(r['deadline_at']) - int(time.time()))
        lines.append(f"• <code>{html.escape(r['code'])}</code> {r['slots_filled']}/{r['slots_needed']} · {r['status']} · {left}")
    await msg.answer("\n".join(lines))


@dp.message(Command("ban"))
async def cmd_ban(msg: Message) -> None:
    if not db.is_admin(msg.from_user.id):
        return
    parts = (msg.text or "").split()
    if len(parts) < 2 or not parts[1].lstrip("-").isdigit():
        await msg.answer("Usage: /ban <user_id>")
        return
    uid = int(parts[1])
    if uid == msg.from_user.id or uid in CONFIG.admin_ids:
        await msg.answer("Cannot ban an admin.")
        return
    db.ban_user(uid, "admin_cmd")
    try:
        await msg.bot.send_message(uid, i18n.t(_lang(uid), "banned"))
    except Exception:
        pass
    await msg.answer(f"Banned <code>{uid}</code>.")


@dp.message(Command("unban"))
async def cmd_unban(msg: Message) -> None:
    if not db.is_admin(msg.from_user.id):
        return
    parts = (msg.text or "").split(maxsplit=1)
    if len(parts) < 2:
        await msg.answer("Usage: /unban &lt;user_id or @username&gt;")
        return
    q = parts[1].strip()
    u = db.find_user(q)
    uid = int(u["user_id"]) if u else (int(q) if q.lstrip("-").isdigit() else None)
    if uid is None:
        await msg.answer("User not found.")
        return
    db.unban_user(uid, "admin_cmd")
    try:
        await msg.bot.send_message(uid, "✅ You have been unbanned by an admin. Send /start to continue.")
    except Exception:
        pass
    await msg.answer(f"✅ Unbanned <code>{uid}</code> (strikes cleared).")


@dp.message(Command("priority"))
async def cmd_priority(msg: Message) -> None:
    if not db.is_admin(msg.from_user.id):
        return
    parts = (msg.text or "").split()
    if len(parts) < 2:
        await msg.answer("Usage: /priority &lt;user_id or @username&gt; [0|1|2]")
        return
    u = db.find_user(parts[1])
    if not u:
        await msg.answer("User not found.")
        return
    lvl = int(parts[2]) if len(parts) > 2 and parts[2] in ("0", "1", "2") else 2
    db.set_priority(int(u["user_id"]), lvl)
    badge = "👑 Top" if lvl >= 2 else ("⭐ VIP" if lvl == 1 else "Normal")
    await msg.answer(f"Set priority for <code>{u['user_id']}</code> → <b>{badge}</b>.")


@dp.message(Command("broadcast"))
async def cmd_broadcast(msg: Message) -> None:
    if not db.is_admin(msg.from_user.id):
        return
    parts = (msg.text or "").split(maxsplit=1)
    if len(parts) < 2:
        await msg.answer("Usage: /broadcast <message>")
        return
    await broadcast(msg.bot, html.escape(parts[1]))
    await msg.answer("Broadcast sent.")


@dp.message(Command("auto"))
async def cmd_auto(msg: Message) -> None:
    if not db.is_admin(msg.from_user.id):
        return
    parts = (msg.text or "").split()
    if len(parts) < 2 or parts[1] not in ("on", "off"):
        await msg.answer("Usage: /auto on|off")
        return
    db.set_state("auto_confirm", "1" if parts[1] == "on" else "0")
    await msg.answer(f"Auto-confirm is <b>{parts[1]}</b>.")


@dp.message(Command("proof"))
async def cmd_proof(msg: Message) -> None:
    if not db.is_admin(msg.from_user.id):
        return
    parts = (msg.text or "").split()
    if len(parts) < 2 or parts[1] not in ("on", "off"):
        await msg.answer("Usage: /proof on|off")
        return
    db.set_state("proof_mode", "1" if parts[1] == "on" else "0")
    await msg.answer(f"Screenshot proof is <b>{parts[1]}</b>.")


@dp.message(F.text.func(lambda txt: not (txt or "").startswith("/")) & F.text.regexp(r"https?://|tiktok\.com|/d/1/"))
async def on_any_link(msg: Message, state: FSMContext) -> None:
    """No button needed: paste a link anywhere and the bot takes it from here."""
    await on_code(msg, state)


@dp.message(F.text.regexp(r"^\s*(?:sessionid\s*=\s*)?[0-9a-fA-F]{24,64}\s*$"))
async def on_raw_session(msg: Message) -> None:
    _ensure_user(msg)
    if db.is_banned(msg.from_user.id):
        return
    raw = (msg.text or "").strip()
    token = raw.split("=", 1)[1].strip() if "=" in raw else raw
    await msg.answer(await _save_and_check_session(msg.from_user.id, token))


@dp.message(F.text)
async def on_fallback_text(msg: Message) -> None:
    if not msg.from_user or (msg.text or "").startswith("/"):
        return
    uid = msg.from_user.id
    lang = _ensure_user(msg)
    p = db.pending_assignment(uid)
    t_row = db.get_target_by_user(uid)
    ts = int(time.time())
    if p:
        coach = i18n.t(lang, "coach_pending")
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text=i18n.t(lang, "btn_next_help"), callback_data="next_help")],
            [InlineKeyboardButton(text=i18n.t(lang, "btn_howto"), callback_data="howto"), InlineKeyboardButton(text=i18n.t(lang, "btn_menu"), callback_data="menu")],
        ])
    elif t_row and (t_row["status"] == "expired" or int(t_row["cooldown_until"] or 0) > ts):
        coach = i18n.t(lang, "nudge_replace_expired", code=html.escape(t_row["code"]))
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text=i18n.t(lang, "btn_replace_link"), callback_data="replace_link")],
            [InlineKeyboardButton(text=i18n.t(lang, "btn_share_priority"), callback_data="share_bot"), InlineKeyboardButton(text=i18n.t(lang, "btn_howto"), callback_data="howto")],
        ])
    elif not t_row or t_row["status"] != "open":
        coach = i18n.t(lang, "coach_need_link")
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text=i18n.t(lang, "btn_enter_link"), callback_data="enter_code")],
            [InlineKeyboardButton(text=i18n.t(lang, "btn_howto"), callback_data="howto"), InlineKeyboardButton(text=i18n.t(lang, "btn_lang"), callback_data="pick_lang")],
        ])
    else:
        coach = i18n.t(lang, "coach_idle_active", filled=int(t_row["slots_filled"]), needed=int(t_row["slots_needed"]))
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text=i18n.t(lang, "btn_next_help"), callback_data="next_help")],
            [InlineKeyboardButton(text=i18n.t(lang, "btn_share_priority"), callback_data="share_bot"), InlineKeyboardButton(text=i18n.t(lang, "btn_my_status"), callback_data="my_status")],
        ])
    await msg.answer(coach, reply_markup=kb)


async def broadcast(bot: Bot, text: str) -> None:
    with db.conn() as c:
        rows = c.execute("SELECT user_id FROM users WHERE banned=0").fetchall()
    for r in rows:
        try:
            await bot.send_message(r["user_id"], text)
            await asyncio.sleep(0.04)
        except Exception:
            pass


async def _send_help_nudge(
    bot: Bot,
    uid: int,
    lang: str,
    key: str,
    aid: int | None = None,
    code: str = "",
) -> None:
    """Send a localized, 1-tap help nudge or new-link alert (admins excluded upstream)."""
    rows = []
    if aid:
        rows.append([InlineKeyboardButton(text=i18n.t(lang, "btn_open_step1"), callback_data=f"open_task:{int(aid)}")])
    else:
        rows.append([InlineKeyboardButton(text=i18n.t(lang, "btn_next_help"), callback_data="next_help")])
    rows.append([
        InlineKeyboardButton(text=i18n.t(lang, "btn_proofs"), callback_data="proofs:0"),
        InlineKeyboardButton(text=i18n.t(lang, "btn_my_status"), callback_data="my_status"),
    ])
    kb = InlineKeyboardMarkup(inline_keyboard=rows)
    txt = i18n.t(lang, key, code=html.escape(code)) if code else i18n.t(lang, key)
    try:
        await bot.send_message(uid, txt, reply_markup=kb)
    except Exception:
        pass


async def _send_promo_ad(bot: Bot, uid: int, lang: str, kind: str) -> bool:
    """Send a localized illustrated TikTok mini-game AD reminder with cached Telegram file_id."""
    clean_kind = kind if kind in ad_cards.GAME_KINDS else "spinner"
    s = db.public_stats(uid)
    cap_key = f"ad_cap_{clean_kind}"
    cap = i18n.t(lang, cap_key, users=f"{s['users']:,}")
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=i18n.t(lang, "btn_paste_game_link"), callback_data="enter_code")],
            [
                InlineKeyboardButton(text=i18n.t(lang, "btn_next_help"), callback_data="next_help"),
                InlineKeyboardButton(text=i18n.t(lang, "btn_games_hub"), callback_data="games_hub"),
            ],
            [InlineKeyboardButton(text=i18n.t(lang, "btn_menu"), callback_data="menu")],
        ]
    )
    fid_key = f"promo_fid_v2_{clean_kind}"
    cached_fid = db.get_state(fid_key, "")
    if cached_fid:
        try:
            await bot.send_photo(uid, cached_fid, caption=cap, reply_markup=kb)
            return True
        except Exception:
            db.set_state(fid_key, "")
    try:
        card_path = ad_cards.promo_hero_image(clean_kind)
        res = await bot.send_photo(uid, FSInputFile(card_path), caption=cap, reply_markup=kb)
        if res.photo:
            db.set_state(fid_key, res.photo[-1].file_id)
        return True
    except Exception:
        try:
            await bot.send_message(uid, cap, reply_markup=kb)
            return True
        except Exception:
            return False


async def _send_news_card(
    bot: Bot,
    uid: int,
    lang: str,
    kind: str,
    idx: int = 0,
    browse: bool = False,
    edit_msg: Message | None = None,
) -> bool:
    """Send a localized illustrated community news/tips bulletin with cached Telegram file_id."""
    clean_kind = kind if kind in ad_cards.NEWS_KINDS else "news_pro"
    s = db.public_stats(uid)
    cap = i18n.t(lang, f"news_cap_{clean_kind}", users=f"{s['users']:,}", helps=f"{s['helps']:,}", winners=f"{s['winners']:,}")
    rows = []
    if browse:
        nxt = (idx + 1) % len(ad_cards.NEWS_KINDS)
        prv = (idx - 1) % len(ad_cards.NEWS_KINDS)
        rows.append([
            InlineKeyboardButton(text="◀️", callback_data=f"news_page:{prv}"),
            InlineKeyboardButton(text=f"📰 {idx + 1} / {len(ad_cards.NEWS_KINDS)}", callback_data="noop"),
            InlineKeyboardButton(text="▶️", callback_data=f"news_page:{nxt}"),
        ])
    rows.append([InlineKeyboardButton(text=i18n.t(lang, "btn_paste_game_link"), callback_data="enter_code")])
    rows.append([
        InlineKeyboardButton(text=i18n.t(lang, "btn_next_help"), callback_data="next_help"),
        InlineKeyboardButton(text=i18n.t(lang, "btn_games_hub"), callback_data="games_hub"),
    ])
    rows.append([InlineKeyboardButton(text=i18n.t(lang, "btn_menu"), callback_data="menu")])
    kb = InlineKeyboardMarkup(inline_keyboard=rows)

    fid_key = f"news_fid_v2_{clean_kind}"
    cached_fid = db.get_state(fid_key, "")
    media: str | FSInputFile = cached_fid or FSInputFile(ad_cards.news_hero_image(clean_kind))
    if edit_msg is not None:
        try:
            await edit_msg.edit_media(InputMediaPhoto(media=media, caption=cap), reply_markup=kb)
            return True
        except Exception:
            if cached_fid:
                db.set_state(fid_key, "")
                media = FSInputFile(ad_cards.news_hero_image(clean_kind))
    try:
        res = await bot.send_photo(uid, media, caption=cap, reply_markup=kb)
        if res.photo:
            db.set_state(fid_key, res.photo[-1].file_id)
        return True
    except Exception:
        if cached_fid:
            db.set_state(fid_key, "")
        try:
            await bot.send_message(uid, cap, reply_markup=kb)
            return True
        except Exception:
            return False


async def scheduler_events(bot: Bot) -> None:
    async def on_event(kind: str, payload) -> None:
        if kind == "daily_reset":
            for u_row in payload:
                u_id = int(u_row["user_id"])
                u_lang = u_row.get("lang") or "en"
                r_kb = InlineKeyboardMarkup(
                    inline_keyboard=[
                        [InlineKeyboardButton(text=i18n.t(u_lang, "btn_next_help"), callback_data="next_help")],
                        [InlineKeyboardButton(text=i18n.t(u_lang, "btn_enter_link"), callback_data="enter_code")],
                    ]
                )
                try:
                    await bot.send_message(u_id, i18n.t(u_lang, "midnight_reset_notice"), reply_markup=r_kb)
                except Exception:
                    pass
            return
        if kind == "assigned":
            for uid, a in payload:
                await send_assignment(uid, a, bot)
            return
        if kind == "expiring":
            for t_row in payload:
                left = db.fmt_left(int(t_row["deadline_at"]) - int(time.time()))
                txt = (
                    "<b>\u23f0 Time is running out</b>\n\n"
                    f"Your code <code>{html.escape(t_row['code'])}</code> expires in <b>{left}</b>.\n"
                    "Help others so the queue keeps moving."
                )
                try:
                    await bot.send_message(t_row["user_id"], txt)
                except Exception:
                    pass
            return
        if kind == "alive_check":
            for t_row in payload:
                u_id = int(t_row["user_id"])
                u_lang = _lang(u_id)
                chk_kb = InlineKeyboardMarkup(
                    inline_keyboard=[
                        [InlineKeyboardButton(text=i18n.t(u_lang, "btn_still_active"), callback_data=f"link_alive:{t_row['id']}")],
                        [InlineKeyboardButton(text=i18n.t(u_lang, "btn_replace_link"), callback_data="replace_link")],
                    ]
                )
                try:
                    await bot.send_message(
                        u_id,
                        i18n.t(u_lang, "alive_check_msg", code=html.escape(t_row["code"])),
                        reply_markup=chk_kb,
                    )
                except Exception:
                    pass
            return
        if kind == "expired_rows":
            for e_row in payload:
                u_id = int(e_row["user_id"])
                u_lang = _lang(u_id)
                exp_kb = InlineKeyboardMarkup(
                    inline_keyboard=[[InlineKeyboardButton(text=i18n.t(u_lang, "btn_replace_link"), callback_data="replace_link")]]
                )
                try:
                    await bot.send_message(
                        u_id,
                        i18n.t(u_lang, "nudge_target_expired", code=html.escape(e_row["code"])),
                        reply_markup=exp_kb,
                    )
                except Exception:
                    pass
            return
        if kind == "submit_nudge":
            for s_row in payload:
                u_id = int(s_row["user_id"])
                u_lang = s_row.get("lang") or "en"
                exp_code = s_row.get("expired_code") or ""
                if exp_code:
                    sub_txt = i18n.t(u_lang, "nudge_replace_expired", code=html.escape(exp_code))
                    sub_kb = InlineKeyboardMarkup(
                        inline_keyboard=[
                            [InlineKeyboardButton(text=i18n.t(u_lang, "btn_replace_link"), callback_data="replace_link")],
                            [
                                InlineKeyboardButton(text=i18n.t(u_lang, "btn_share_priority"), callback_data="share_bot"),
                                InlineKeyboardButton(text=i18n.t(u_lang, "btn_my_status"), callback_data="my_status"),
                            ],
                        ]
                    )
                else:
                    sub_txt = i18n.t(u_lang, "nudge_submit_link")
                    sub_kb = InlineKeyboardMarkup(
                        inline_keyboard=[
                            [InlineKeyboardButton(text=i18n.t(u_lang, "btn_enter_link"), callback_data="enter_code")],
                            [
                                InlineKeyboardButton(text=i18n.t(u_lang, "btn_share_priority"), callback_data="share_bot"),
                                InlineKeyboardButton(text=i18n.t(u_lang, "btn_my_status"), callback_data="my_status"),
                            ],
                        ]
                    )
                try:
                    await bot.send_message(u_id, sub_txt, reply_markup=sub_kb)
                except Exception:
                    pass
            return
        if kind == "help_nudge":
            for n_row in payload:
                await _send_help_nudge(
                    bot,
                    int(n_row["user_id"]),
                    n_row.get("lang") or "en",
                    "nudge_pending",
                    aid=int(n_row["assignment_id"]),
                    code=n_row["code"],
                )
            return
        if kind == "viral_nudge":
            for v_row in payload:
                u_id = int(v_row["user_id"])
                u_lang = v_row.get("lang") or "en"
                _, _, share_kb = _share_pack(u_id, u_lang)
                v_rows = list(share_kb.inline_keyboard[:-1])
                v_rows.append([
                    InlineKeyboardButton(text=i18n.t(u_lang, "btn_next_help"), callback_data="next_help"),
                    InlineKeyboardButton(text=i18n.t(u_lang, "btn_share_bot"), callback_data="share_bot"),
                ])
                v_kb = InlineKeyboardMarkup(inline_keyboard=v_rows)
                cap = i18n.t(u_lang, "share_nudge")
                img_p = ad_cards.promo_hero_image("ticket")
                try:
                    await bot.send_photo(u_id, FSInputFile(img_p), caption=cap[:1024], reply_markup=v_kb)
                except TelegramForbiddenError:
                    db.mark_bot_blocked(u_id)
                except Exception:
                    try:
                        await bot.send_message(u_id, cap, reply_markup=v_kb)
                    except TelegramForbiddenError:
                        db.mark_bot_blocked(u_id)
                    except Exception:
                        pass
                await asyncio.sleep(0.05)
            return
        if kind == "promo_nudge":
            for p_row in payload:
                await _send_promo_ad(
                    bot,
                    int(p_row["user_id"]),
                    p_row.get("lang") or "en",
                    p_row.get("kind") or "spinner",
                )
                await asyncio.sleep(0.05)
            return
        if kind == "news_update":
            for n_row in payload:
                await _send_news_card(
                    bot,
                    int(n_row["user_id"]),
                    n_row.get("lang") or "en",
                    n_row.get("kind") or "news_pro",
                )
                await asyncio.sleep(0.05)
            return
        if kind == "winner":
            names = payload if isinstance(payload, list) else [payload]
            await _announce_winners(bot, names)
            return
        if kind == "ai_notices":
            for uid, text in payload:
                try:
                    await bot.send_message(uid, text)
                except Exception:
                    pass

    await scheduler.loop(on_event)


async def sync_bot_profile(bot: Bot) -> None:
    """Keep Telegram profile name, bio, description, command menu, and avatar updated."""
    names = {
        "": "TikTok Rewards & Slash 4 Slash 🎁",
        "en": "TikTok Rewards & Slash 4 Slash 🎁",
        "ar": "مكافآت تيك توك • Slash & Pro 🎁",
        "fr": "TikTok Rewards & Slash 4 Slash 🎁",
        "es": "TikTok Rewards & Slash 4 Slash 🎁",
        "zh": "TikTok 免费砍价 & Pro 礼物互助 🎁",
        "pt": "TikTok Rewards & Slash 4 Slash 🎁",
        "ru": "TikTok Награды & Slash 4 Slash 🎁",
        "tr": "TikTok Ödülleri & Slash 4 Slash 🎁",
    }
    s = CONFIG.slots_per_split
    shorts = {
        "": f"TikTok Slash, Pro Gifts, Spinner & Tree Hub\n1. Paste link\n2. Help 2-3/day\n3. Unlock $0 gifts & cards · 24/7",
        "en": f"TikTok Slash, Pro Gifts, Spinner & Tree Hub\n1. Paste link\n2. Help 2-3/day\n3. Unlock $0 gifts & cards · 24/7",
        "ar": f"تبادل مكافآت تيك توك وبرو (Slash/Spinner/Tree)\n1. الصق رابطك\n2. ساعد الأعضاء\n3. اكسب هدايا $0 · 24/7",
        "fr": f"TikTok Slash, Pro Gifts, Spinner & Arbre\n1. Collez lien\n2. Aidez 2-3/jour\n3. Débloquez 0€ & cadeaux · 24/7",
        "es": f"TikTok Slash, Pro Gifts, Spinner y Árbol\n1. Pega enlace\n2. Ayuda 2-3/día\n3. Gana premios $0 · 24/7",
        "zh": f"TikTok 砍价、Pro礼物、转盘与果树互助\n1. 提交链接\n2. 每日互助\n3. 更快免费拿礼品 · 24/7",
        "pt": f"TikTok Slash, Pro Gifts, Roleta e Árvore\n1. Cole link\n2. Ajude 2-3/dia\n3. Ganhe prêmios $0 · 24/7",
        "ru": f"TikTok Slash, Pro Подарки, Колесо и Дерево\n1. Вставьте ссылку\n2. Помогите другим\n3. Забирайте призы $0 · 24/7",
        "tr": f"TikTok Slash, Pro Hediyeler, Çark & Ağaç\n1. Linkini gönder\n2. Yardım et\n3. $0 ödülleri aç · 7/24",
    }
    desc_en = (
        "Welcome to TikTok Rewards & Slash 4 Slash — the 24/7 community queue for "
        "Slash & Free ($0), TikTok Pro Gifts (Gift Cards, Echo Dot, AirPods, Medicube), Spinner & Tree Points.\n\n"
        "HOW IT WORKS IN 3 EASY STEPS:\n"
        "1. Paste your TikTok or pro.tiktok.com link (auto-detected & live verified)\n"
        "2. Tap Help Someone on your phone & earn trust/priority points\n"
        f"3. Reach your goal (default {s} clicks) -> confirmed daily draw winners!\n\n"
        "• Real phone clicks only · 8-language newbie guide · Tap Start to win"
    )
    descs = {
        "": desc_en,
        "en": desc_en,
        "ar": (
            "مرحباً بك في تبادل TikTok Slash & Free (Slash 4 Slash) الموثوق!\n\n"
            "الخطوات الثلاث للبدء:\n"
            "1. أرسل رابط السلاش (فحص مباشر لصلاحية الرابط)\n"
            "2. ساعد عضوين يومياً واكسب نقاط ثقة موثقة\n"
            f"3. أكمل هدفك (الافتراضي {s} ضغطات) وادخل السحب اليومي\n\n"
            "لماذا يثق الأعضاء بهذه القائمة:\n"
            "• بوابة التحقق من النقر ومنع التكرار تضمن ضغطات حقيقية\n"
            "• تعديل عدد الضغطات + فلتر المستخدم الجديد عند 99%\n"
            "• 8 لغات وشرح واضح · اضغط ابدأ الآن"
        ),
        "fr": (
            "Bienvenue sur TikTok Slash & Free (Slash 4 Slash) — l'échange communautaire vérifié !\n\n"
            "COMMENT ÇA MARCHE EN 3 ÉTAPES :\n"
            "1. Collez votre lien TikTok (vérification en direct)\n"
            "2. Slashez 2 membres/jour & gagnez des points de confiance\n"
            f"3. Atteignez votre objectif ({s} clics par défaut) → tirage\n\n"
            "POURQUOI NOUS FAIRE CONFIANCE :\n"
            "• Contrôle du clic sortant & bouclier anti-doublon\n"
            "• Objectif flexible (3–20) + filtre Nouvel utilisateur à 99%\n"
            "• Guide en 8 langues · Appuyez sur Démarrer"
        ),
        "es": (
            "¡Bienvenido a TikTok Slash & Free (Slash 4 Slash) — intercambio real 1 a 1!\n\n"
            "CÓMO FUNCIONA EN 3 PASOS:\n"
            "1. Pega tu enlace TikTok (verificación en vivo)\n"
            "2. Ayuda a 2 miembros/día y suma puntos de confianza\n"
            f"3. Llega a tu meta ({s} clics por defecto) y entra al sorteo\n\n"
            "POR QUÉ CONFÍA LA COMUNIDAD:\n"
            "• Control de clic saliente y bloqueo de repeticiones\n"
            "• Meta ajustable (3–20) y filtro Usuario Nuevo al 99%\n"
            "• 8 idiomas · Toca Iniciar para empezar"
        ),
        "zh": (
            "欢迎来到 TikTok Slash & Free（Slash 4 Slash）真实互助队列！\n\n"
            "3 步轻松完成砍价：\n"
            "1. 粘贴你的 TikTok 链接（实时有效性校验）\n"
            "2. 每天帮 2 位成员助力并累计信用分\n"
            f"3. 达到目标（老号默认 {s} 次）自动进入每日真实抽奖\n\n"
            "为什么成员信赖我们：\n"
            "• 出站点击验证与截图去重，保障每次真实有效\n"
            "• 支持自定义目标(3–20)及99%新用户筛选\n"
            "• 支持 8 种语言 · 点击开始立即加入"
        ),
        "pt": (
            "Bem-vindo ao TikTok Slash & Free (Slash 4 Slash) — troca real 1 para 1!\n\n"
            "COMO FUNCIONA EM 3 PASSOS:\n"
            "1. Cole seu link TikTok (verificação ao vivo)\n"
            "2. Ajude 2 membros/dia e ganhe pontos de confiança\n"
            f"3. Atinja sua meta ({s} cliques padrão) e entre no sorteio\n\n"
            "POR QUE CONFIAR:\n"
            "• Controle de clique e proteção contra repetições\n"
            "• Meta ajustável (3–20) + filtro Usuário Novo nos 99%\n"
            "• 8 idiomas · Toque em Começar"
        ),
        "ru": (
            "Добро пожаловать в TikTok Slash & Free (Slash 4 Slash) — честный обмен 1-на-1!\n\n"
            "КАК ЭТО РАБОТАЕТ ЗА 3 ШАГА:\n"
            "1. Вставьте ссылку TikTok (живая проверка ссылки)\n"
            "2. Помогите 2 участникам/день и копите рейтинг доверия\n"
            f"3. Наберите цель ({s} кликов) и войдите в розыгрыш\n\n"
            "ПОЧЕМУ НАМ ДОВЕРЯЮТ:\n"
            "• Проверка переходов и защита от повторов\n"
            "• Выбор цели (3–20) + фильтр «Новичок» на 99%\n"
            "• 8 языков · Нажмите Старт"
        ),
        "tr": (
            "TikTok Slash & Free (Slash 4 Slash) gerçek topluluk sırasına hoş geldiniz!\n\n"
            "3 ADIMDA NASIL ÇALIŞIR:\n"
            "1. TikTok Slash linkini yapıştır (canlı doğrulama)\n"
            "2. Günde 2 üyeye yardım et ve güven puanı kazan\n"
            f"3. Hedefine ulaş (varsayılan {s}) → günlük çekiliş\n\n"
            "NEDEN GÜVENİLİR:\n"
            "• Çıkış tıkı kontrolü ve tekrar koruması\n"
            "• Esnek hedef (3–20) + %99'da Yeni Kullanıcı filtresi\n"
            "• 8 dil desteği · Başlamak için dokun"
        ),
    }
    cmds_en = [
        BotCommand(command="start", description="Open main menu & step checklist"),
        BotCommand(command="help", description="Step-by-step guide"),
        BotCommand(command="lang", description="Choose language (8 languages)"),
        BotCommand(command="value", description="Set total value (e.g. 42.15)"),
        BotCommand(command="expiry", description="Set TikTok slash timer (e.g. 45m)"),
        BotCommand(command="qr", description="Connect TikTok (optional)"),
        BotCommand(command="status", description="Queue statistics"),
        BotCommand(command="cancel", description="Cancel current input"),
    ]
    try:
        profile_sig = hashlib.sha1(
            repr((names, shorts, descs, [c.model_dump() for c in cmds_en])).encode()
        ).hexdigest()[:16]
        if db.get_state("profile_sha1", "") != profile_sig:
            for lc, val in names.items():
                await bot.set_my_name(name=val, language_code=lc or None)
            for lc, val in shorts.items():
                await bot.set_my_short_description(short_description=val, language_code=lc or None)
            for lc, val in descs.items():
                await bot.set_my_description(description=val, language_code=lc or None)
            await bot.set_my_commands(commands=cmds_en)
            await bot.set_chat_menu_button(menu_button=MenuButtonCommands())
            db.set_state("profile_sha1", profile_sig)
        if AVATAR_PATH.exists():
            digest = hashlib.sha1(AVATAR_PATH.read_bytes()).hexdigest()[:16]
            if db.get_state("avatar_sha1", "") != digest:
                await bot.set_my_profile_photo(photo=InputProfilePhotoStatic(photo=FSInputFile(AVATAR_PATH)))
                db.set_state("avatar_sha1", digest)
        log.info("bot profile synced")
    except Exception:
        log.exception("sync_bot_profile failed")


@dp.errors()
async def on_error(event) -> bool:
    log.exception("handler error: %s", event.exception if hasattr(event, "exception") else event)
    return True


async def health_sweep_loop(bot: Bot) -> None:
    """Keep alive background monitor (never auto-expires user links on anonymous checks)."""
    while True:
        await asyncio.sleep(3600)


async def main() -> None:
    ad_cards.ai_art_pack.ensure_ai_assets()
    db.init_db()
    dp.include_router(dashboard.router)
    bot = Bot(
        CONFIG.bot_token,
        default=DefaultBotProperties(
            parse_mode=ParseMode.HTML,
            link_preview_is_disabled=True,
        ),
    )
    await sync_bot_profile(bot)
    try:
        me = await bot.get_me()
        if me.username:
            db.set_state("bot_username", me.username)
    except Exception:
        pass
    srv = await click_tracker.start_tracker()
    t1 = asyncio.create_task(scheduler_events(bot))
    t2 = asyncio.create_task(health_sweep_loop(bot))
    _bg_tasks.update({t1, t2})
    log.info("bot starting")
    try:
        await dp.start_polling(bot)
    finally:
        for t in list(_bg_tasks):
            t.cancel()
        if srv:
            srv.close()
            await srv.wait_closed()
        try:
            with db.conn() as c:
                c.execute("PRAGMA wal_checkpoint(TRUNCATE)")
        except Exception:
            pass


if __name__ == "__main__":
    asyncio.run(main())
