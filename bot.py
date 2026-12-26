"""Community help bot — generic claim-code queue.

Flow:
  /start -> register, then ask for the claim code you want HELPED.
  -> user submits code -> target created -> scheduler assigns helpers.
  -> each helper gets a DM with the link + "I clicked it" button.
  -> pressing the button closes the assignment and fills one slot.
  -> target fills `slots_per_split` slots -> enters the daily draw.
  -> daily winner is broadcast.
"""

from __future__ import annotations

import asyncio
import re
import html
import logging
import time

from aiogram import Bot, Dispatcher, F
from aiogram.exceptions import TelegramBadRequest
from aiogram.client.default import DefaultBotProperties
from aiogram.types import LinkPreviewOptions
from aiogram.enums import ParseMode
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import (
    CallbackQuery,
    FSInputFile,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
)

import dashboard
import db
import link_engine
import scheduler
import tt_qr
import tt_session
from config import CONFIG

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(levelname)s %(message)s")
logging.getLogger("httpx").setLevel(logging.WARNING)
log = logging.getLogger("bot")

dp = Dispatcher(storage=MemoryStorage())
link = link_engine.LinkResolver()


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

FAST_CLICK_SECONDS = 8
SKIP_STREAK_LIMIT = 3
AUTO_BAN_STRIKES = 3


class Form(StatesGroup):
    waiting_code = State()
    waiting_value = State()


def kb_after_start() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="1\ufe0f\u20e3 Enter my link", callback_data="enter_code")],
            [InlineKeyboardButton(text="2\ufe0f\u20e3 My status", callback_data="my_status")],
            [InlineKeyboardButton(text="3\ufe0f\u20e3 Get a task to help", callback_data="next_help")],
            [InlineKeyboardButton(text="4\ufe0f\u20e3 Connect TikTok (QR)", callback_data="qr_connect")],
            [InlineKeyboardButton(text="5\ufe0f\u20e3 Leaderboard", callback_data="lb")],
            [InlineKeyboardButton(text="6\ufe0f\u20e3 How it works", callback_data="howto")],
        ]
    )


def kb_status() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="💰 Set total value", callback_data="set_value")],
            [InlineKeyboardButton(text="🔄 Refresh", callback_data="my_status")],
            [InlineKeyboardButton(text="« Menu", callback_data="menu")],
        ]
    )


def kb_assignment(assignment_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="\u2705 I did it (click here)", callback_data=f"done:{assignment_id}")],
            [InlineKeyboardButton(text="\u23ed\ufe0f Skip this one", callback_data=f"skip:{assignment_id}")],
        ]
    )


WELCOME = (
    "<b>GET STARTED — 5 steps</b>\n\n"
    "0\ufe0f\u20e3 Tap <b>4\ufe0f\u20e3 Connect TikTok (QR)</b> → scan the QR with your TikTok app.\n"
    "1\ufe0f\u20e3 Tap <b>1\ufe0f\u20e3 Enter my link</b> and send your invite link.\n"
    "2\ufe0f\u20e3 You get a <b>task</b>: open the link, press the action, come back.\n"
    "3\ufe0f\u20e3 Tap <b>I did it</b> on your task.\n"
    "4\ufe0f\u20e3 Help others — every {slots} helpers makes a target READY.\n\n"
    "A winner is picked every <b>{hours}h</b>.\n\n"
    "\u27a1\ufe0f Start now: tap <b>4\ufe0f\u20e3 Connect TikTok (QR)</b> below."
)


@dp.message(CommandStart())
async def on_start(msg: Message, state: FSMContext) -> None:
    await state.clear()
    u = msg.from_user
    is_new = db.register_user(u.id, u.username, u.first_name)
    db.ensure_admin(u.id)
    promoted = db.claim_first_admin(u.id)
    txt = WELCOME.format(slots=CONFIG.slots_per_split, hours=CONFIG.deadline_hours)
    if is_new:
        txt += "\n\n<i>Welcome. You are registered.</i>"
    if promoted:
        txt += "\n\n<b>You are the first admin.</b> Send /admin for the panel."
    await msg.answer(txt, reply_markup=kb_after_start())


@dp.callback_query(F.data == "enter_code")
async def cb_enter_code(cb: CallbackQuery, state: FSMContext) -> None:
    await state.set_state(Form.waiting_code)
    await _edit(cb, 
        "<b>STEP 1 — send your link</b>\n\n"
        "Send me your <b>invite link</b> (tiktok.com/d/1/...) or the code.\n\n"
        "\u2022 Copy the link from the share button\n"
        "\u2022 Send it as a normal message\n"
        "\u2022 Send /cancel to stop"
    )
    await _answer(cb, )


@dp.message(Command("cancel"))
async def on_cancel(msg: Message, state: FSMContext) -> None:
    await state.clear()
    await msg.answer("Cancelled.", reply_markup=kb_after_start())


@dp.message(Form.waiting_code)
async def on_code(msg: Message, state: FSMContext) -> None:
    db.ensure_admin(msg.from_user.id)
    raw = (msg.text or "").strip()
    code = None
    link_url = ""
    if link_engine.looks_like_link(raw):
        # Try to pull the code straight out; otherwise fetch + fall back to a stable id
        res = await link.extract_from_link(raw)
        if res.ok and res.code:
            code = res.code
        else:
            # link didn't expose a code (server rotates) — keep the link as-is
            code = _link_key(raw)
        link_url = raw
    else:
        code = link_engine.normalize_code(raw)
        if not link_engine.valid_code(code):
            await msg.answer(
                "That doesn't look like a link or a code.\n\n"
                "Send either:\n"
                "• your <b>invite link</b> (tiktok.com/d/1/...)\n"
                "• or your <b>invite code</b> (numbers only, e.g. 672888959)\n\n"
                "Try again or /cancel.",
            )
            return
        res = await link.verify_code(code)
        if not res.ok:
            await msg.answer(f"Could not verify that code ({html.escape(res.reason or 'unknown')}). Try again or /cancel.")
            return
    tgt = db.set_target(msg.from_user.id, code, link=link_url)
    await state.clear()
    shown = link_url if link_url else code
    left = int(tgt["deadline_at"]) - int(time.time())
    await msg.answer(
        "<b>STEP 1 done \u2705</b>\n\n"
        f"Saved: <code>{html.escape(shown)}</code>\n"
        f"Progress: <b>{tgt['slots_filled']}/{tgt['slots_needed']}</b> helpers needed\n"
        f"Expires in: <b>{db.fmt_left(left)}</b>\n\n"
        "<b>Now do STEP 2</b>\n"
        "I will DM you a task: open the link, press the action, come back and tap <b>I did it</b>.",
        reply_markup=kb_after_start(),
    )
    await push_next_to(msg.from_user.id, msg.bot)


def _link_key(link: str) -> str:
    """Stable short key from a link when the promo code isn't exposed in the page."""
    import hashlib
    m = re.search(r"/d/1/([A-Za-z0-9_-]{4,40})", link)
    base = m.group(1) if m else link
    h = hashlib.sha1(base.encode()).hexdigest()[:12]
    return f"L{h}"


@dp.callback_query(F.data == "howto")
async def cb_howto(cb: CallbackQuery) -> None:
    await _edit(cb, 
        "<b>HOW IT WORKS</b>\n\n"
        "1\ufe0f\u20e3 <b>Enter my code</b> — send your link (or code) once.\n"
        "2\ufe0f\u20e3 You get a <b>task</b> in DM: open the link, press the action.\n"
        "3\ufe0f\u20e3 Tap <b>I did it</b>. One click per task.\n"
        "4\ufe0f\u20e3 Help others every day — when your code gets enough helpers it becomes READY.\n\n"
        "\u2022 Skipping 3 times = auto-ban\n"
        "\u2022 Clicking too fast (under 8s) = strike\n"
        "\u2022 Stay helpful and your code wins the daily draw",
        reply_markup=kb_after_start(),
    )
    await _answer(cb, )


@dp.callback_query(F.data == "my_status")
async def cb_my_status(cb: CallbackQuery) -> None:
    t = db.get_target_by_user(cb.from_user.id)
    p = db.pending_assignment(cb.from_user.id)
    if not t:
        await _edit(cb, "You have no target yet. Tap <b>Enter claim code</b>.", reply_markup=kb_after_start())
        await _answer(cb, )
        return
    shown = (t["link"] or "").strip() or t["code"]
    left = int(t["deadline_at"]) - int(time.time())
    hh, mm = divmod(max(0, left), 3600)
    mm, ss = divmod(mm, 60)
    bar = "\u25b0" * int(t["slots_filled"]) + "\u25b1" * max(0, int(t["slots_needed"]) - int(t["slots_filled"]))
    val = (t["value"] or "").strip() or "—"
    lines = [
        "<b>YOUR QUEUE</b>",
        f"\u2022 Total value: <b>{html.escape(val)}</b>" + (" (set by you)" if (t["value"] or "").strip() else ""),
        f"\u2022 Queue deadline in: <b>{hh:02d}:{mm:02d}:{ss:02d}</b>",
        f"\u2022 Helpers: <b>{t['slots_filled']}/{t['slots_needed']}</b>  {bar}  (real taps only)",
        f"\u2022 Status: <b>{t['status']}</b>",
        f"\u2022 Link: <code>{html.escape(shown)}</code>",
    ]
    if t["status"] == "ready":
        lines.append("\n\u2705 You are in the daily draw. Hold on.")
    elif t["status"] == "expired":
        lines.append("\n\u26a0\ufe0f Expired. Send your link again to re-enter.")
    if not (t["value"] or "").strip():
        lines.append("\nSend your total value with /value 99.41 to show it here.")
    if p:
        lines.append("\nYou have a pending task — check your DM.")
    await _edit(cb, "\n".join(lines), reply_markup=kb_status())
    await _answer(cb, )


@dp.callback_query(F.data == "menu")
async def cb_menu(cb: CallbackQuery) -> None:
    await _edit(cb, WELCOME.format(slots=CONFIG.slots_per_split, hours=CONFIG.deadline_hours), reply_markup=kb_after_start())
    await _answer(cb, )


@dp.callback_query(F.data == "set_value")
async def cb_set_value(cb: CallbackQuery, state: FSMContext) -> None:
    await state.set_state(Form.waiting_value)
    await _edit(cb, "Send the <b>total value</b> you see in TikTok (e.g. <code>99.41</code>).", reply_markup=kb_after_start())
    await _answer(cb, )


@dp.message(Form.waiting_value)
async def on_value(msg: Message, state: FSMContext) -> None:
    v = (msg.text or "").strip().lstrip("$").strip()
    if not v:
        await msg.answer("Send a value like 99.41 or /cancel.")
        return
    db.set_target_value(msg.from_user.id, v)
    await state.clear()
    await msg.answer(f"💰 Total value saved: <b>{html.escape(v)}</b>", reply_markup=kb_after_start())


@dp.callback_query(F.data == "next_help")
async def cb_next_help(cb: CallbackQuery) -> None:
    a = db.pending_assignment(cb.from_user.id)
    if a:
        await send_assignment(cb.from_user.id, a, cb.bot)
        await _answer(cb, "Sent your current task")
        return
    await push_next_to(cb.from_user.id, cb.bot)
    await _answer(cb, "Checked the queue")


async def push_next_to(user_id: int, bot: Bot) -> bool:
    t = db.get_target_by_user(user_id)
    own = t["code"] if t else None
    a = scheduler.assign_if_idle(user_id, own_code=own)
    if not a:
        return False
    await send_assignment(user_id, a, bot)
    return True


async def send_assignment(user_id: int, a: dict, bot: Bot) -> None:
    code = a["code"]
    link_url = ""
    with db.conn() as c:
        row = c.execute("SELECT link FROM targets WHERE id=?", (a["target_id"],)).fetchone()
        if row:
            link_url = (row["link"] or "").strip()
    url = link_url or link_engine.share_url(code)
    txt = (
        "<b>STEP 2 — HELP SOMEONE</b>\n\n"
        f"1\ufe0f\u20e3 Open this link:\n{html.escape(url)}\n"
        f"2\ufe0f\u20e3 Press the action once on the page\n"
        "3\ufe0f\u20e3 Come back and tap <b>\u2705 I did it</b> below\n\n"
        f"Code: <code>{html.escape(code)}</code>\n"
        "One click only. No spam."
    )
    try:
        await bot.send_message(user_id, txt, reply_markup=kb_assignment(a["id"]))
    except Exception:
        log.exception("send_assignment failed for %s", user_id)


@dp.callback_query(F.data.startswith("done:"))
async def cb_done(cb: CallbackQuery) -> None:
    if db.is_banned(cb.from_user.id):
        await _answer(cb, "You are banned.", show_alert=True)
        return
    aid = int(cb.data.split(":")[1])
    a = db.pending_assignment(cb.from_user.id)
    if not a or a["id"] != aid:
        await _answer(cb, "Not your task.", show_alert=True)
        return
    elapsed = int(time.time()) - a["assigned_at"]
    if elapsed < FAST_CLICK_SECONDS:
        n = db.add_strike(cb.from_user.id, "too_fast", f"{elapsed}s")
        await _answer(cb, "Too fast — a real click takes at least 8s.", show_alert=True)
        if n == 2:
            try:
                await cb.bot.send_message(cb.from_user.id, "Warning: another suspicious action and you will be auto-banned.")
            except Exception:
                pass
        if n >= AUTO_BAN_STRIKES:
            db.ban_user(cb.from_user.id, "auto:fast_clicks")
        return
    row = db.complete_assignment(aid, source="click")
    if not row:
        await _answer(cb, "Already handled.", show_alert=True)
        return
    db.streak_bump(cb.from_user.id)
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ TikTok said success", callback_data=f"res:{aid}:ok")],
        [InlineKeyboardButton(text="❌ TikTok said failed", callback_data=f"res:{aid}:fail")],
    ])
    await _edit(cb,
        f"<b>One last thing.</b>\n\nWhat did TikTok show after you opened "
        f"<code>{html.escape(row.get('code',''))}</code>?\n\nTap the true one.",
        reply_markup=kb,
    )
    await _answer(cb, "Nice")
    if row["status"] == "ready":
        ok, why = db.eligible_for_winner(row["user_id"])
        if not ok:
            db.log_event("ready_blocked", row["user_id"], why)
        else:
            await notify_ready(cb.bot, row)
    await push_next_to(cb.from_user.id, cb.bot)


@dp.callback_query(F.data.startswith("res:"))
async def cb_result(cb: CallbackQuery) -> None:
    parts = cb.data.split(":")
    aid = int(parts[1])
    ok = parts[2] == "ok"
    db.set_result(aid, "success" if ok else "failed")
    await _edit(cb,
        "✅ <b>Recorded as success.</b>" if ok else "❌ <b>Recorded as failed.</b>",
    )
    await _answer(cb, "Saved")
    if ok:
        await push_next_to(cb.from_user.id, cb.bot)


@dp.callback_query(F.data.startswith("skip:"))
async def cb_skip(cb: CallbackQuery) -> None:
    if db.is_banned(cb.from_user.id):
        await _answer(cb, "You are banned.", show_alert=True)
        return
    aid = int(cb.data.split(":")[1])
    a = db.pending_assignment(cb.from_user.id)
    if not a or a["id"] != aid:
        await _answer(cb, "Not your task.", show_alert=True)
        return
    db.skip_assignment(aid)
    n = db.add_strike(cb.from_user.id, "skipped", "skip")
    await _edit(cb, "Skipped. Send <b>Get my next task</b> to continue.")
    if n == 2:
        try:
            await cb.bot.send_message(cb.from_user.id, "Warning: skipping again will get you auto-banned.")
        except Exception:
            pass
    if n >= AUTO_BAN_STRIKES:
        db.ban_user(cb.from_user.id, "auto:skips")
        try:
            await cb.bot.send_message(cb.from_user.id, "You have been auto-banned for skipping.")
        except Exception:
            pass
        await _answer(cb, "Auto-banned for skipping too often.")
    else:
        await _answer(cb, f"Skipped ({n}/{AUTO_BAN_STRIKES}).")
    await push_next_to(cb.from_user.id, cb.bot)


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


@dp.message(Command("status"))
async def cmd_status(msg: Message) -> None:
    s = db.stats()
    await msg.answer(
        f"users: <b>{s['users']}</b>\nopen: <b>{s['open']}</b>\n"
        f"ready: <b>{s['ready']}</b>\nwinners: <b>{s['winners']}</b>\nhelps: <b>{s['helps']}</b>"
    )


@dp.message(Command("stats"))
async def cmd_stats(msg: Message) -> None:
    if not db.is_admin(msg.from_user.id):
        return
    s = db.stats()
    await msg.answer(
        f"<b>Admin stats</b>\nusers: {s['users']}\nopen: {s['open']}\n"
        f"ready: {s['ready']}\nwinners: {s['winners']}\nhelps: {s['helps']}"
    )


@dp.message(Command("winner"))
async def cmd_winner(msg: Message) -> None:
    if not db.is_admin(msg.from_user.id):
        return
    w = db.pick_daily_winner()
    if not w:
        await msg.answer("No ready target in the queue yet.")
        return
    await msg.answer(
        f"<b>Winner selected</b>\nUser: <code>{w['user_id']}</code>\n"
        f"Code: <code>{html.escape(w['code'])}</code>"
    )


@dp.message(Command("connect"))
async def cmd_connect(msg: Message) -> None:
    parts = (msg.text or "").split(maxsplit=1)
    if len(parts) < 2 or not parts[1].strip():
        await msg.answer(
            "<b>Connect your TikTok account</b>\n\n"
            "Send: <code>/connect sessionid=...</code>\n"
            "The cookie is stored only for this bot and used to try the help click.",
        )
        return
    sid = parts[1].strip().split("=", 1)[-1]
    db.set_account(msg.from_user.id, sid)
    info = await asyncio.to_thread(tt_session.check_session, sid)
    if info.get("ok"):
        await msg.answer(
            f"✅ <b>Connected</b> — TikTok account: <b>{html.escape(info['screen_name'] or info['user_id'])}</b>"
            f"\nuser_id: <code>{info['user_id']}</code>"
        )
    else:
        await msg.answer(f"⚠️ Saved but TikTok rejected the session ({html.escape(str(info.get('error')))}).")


@dp.message(F.text.regexp(r"^\s*(?:sessionid\s*=\s*)?[0-9a-fA-F]{24,64}\s*$"))
async def on_raw_session(msg: Message) -> None:
    """A bare hex token = a TikTok sessionid: save it without needing /connect."""
    raw = (msg.text or "").strip()
    token = raw.split("=", 1)[1].strip() if "=" in raw else raw
    db.set_account(msg.from_user.id, token)
    info = await asyncio.to_thread(tt_session.check_session, token)
    if info.get("ok"):
        await msg.answer(
            f"✅ <b>Connected</b> — TikTok account: <b>{html.escape(info['screen_name'] or info['user_id'])}</b>"
            f"\nuser_id: <code>{info['user_id']}</code>"
        )
    else:
        await msg.answer(f"⚠️ Saved but TikTok rejected the session ({html.escape(str(info.get('error')))}).")


@dp.message(Command("value"))
async def cmd_value(msg: Message) -> None:
    parts = (msg.text or "").split(maxsplit=1)
    if len(parts) < 2:
        await msg.answer("Send your total value like this: <code>/value 99.41</code>")
        return
    ok = db.set_target_value(msg.from_user.id, parts[1].strip())
    if ok:
        await msg.answer(f"💰 Total value saved: <b>{html.escape(parts[1].strip())}</b>")
    else:
        await msg.answer("Set your link first (tap 1️⃣ Enter my link).")


async def _qr_flow(bot: Bot, uid: int) -> None:
    loop = asyncio.get_running_loop()
    qr_path = f"/tmp/opencode/qr_{uid}.png"
    ready = asyncio.Event()
    fut = loop.run_in_executor(None, lambda: tt_qr.run_qr_login(qr_path, lambda p: loop.call_soon_threadsafe(ready.set)))
    try:
        await asyncio.wait_for(ready.wait(), 40)
        await bot.send_photo(uid, FSInputFile(qr_path), caption="Scan this QR with the TikTok app → confirm login.")
    except Exception:
        await bot.send_message(uid, "Could not open QR login. Try /connect sessionid=... instead.")
    sid = None
    try:
        sid = await fut
    except Exception:
        pass
    if sid:
        db.set_account(uid, sid)
        info = await asyncio.to_thread(tt_session.check_session, sid)
        name = html.escape(info.get("screen_name") or "") if info.get("ok") else ""
        await bot.send_message(uid, f"✅ TikTok connected: <b>{name}</b>" if name else "✅ TikTok connected.")
    else:
        await bot.send_message(uid, "QR expired. Tap 4️⃣ again to retry.")


@dp.callback_query(F.data == "qr_connect")
async def cb_qr_connect(cb: CallbackQuery) -> None:
    await _answer(cb, "Opening QR login…")
    await cb.message.answer("Opening TikTok QR login…")
    asyncio.create_task(_qr_flow(cb.bot, cb.from_user.id))


@dp.message(Command("qr"))
async def cmd_qr(msg: Message) -> None:
    await msg.answer("Opening TikTok QR login…")
    asyncio.create_task(_qr_flow(msg.bot, msg.from_user.id))


@dp.callback_query(F.data == "connect_help")
async def cb_connect_help(cb: CallbackQuery) -> None:
    await _edit(
        cb,
        "<b>Connect your TikTok</b>\n\n"
        "1\ufe0f\u20e3 Open TikTok in a browser, log in\n"
        "2\ufe0f\u20e3 Copy your <code>sessionid</code> cookie\n"
        "3\ufe0f\u20e3 Send: <code>/connect sessionid=...</code>\n\n"
        "The bot stores it and shows your TikTok account.\n"
        "You can also just send the sessionid alone.",
        reply_markup=kb_after_start(),
    )
    await _answer(cb, )


@dp.callback_query(F.data == "lb")
async def cb_lb_public(cb: CallbackQuery) -> None:
    rows = db.leaderboard(10)
    if not rows:
        await _edit(cb, "<b>Leaderboard</b>\n\nEmpty for now.", reply_markup=kb_after_start())
        await _answer(cb, )
        return
    lines = ["<b>🏆 Top helpers</b>\n"]
    for i, r in enumerate(rows, 1):
        nm = html.escape(r["username"] or r["first_name"] or str(r["user_id"]))
        lines.append(f"{i}. {nm} — <b>{r['helps_done']}</b> helps")
    await _edit(cb, "\n".join(lines), reply_markup=kb_after_start())
    await _answer(cb, )


@dp.message(Command("id"))
async def cmd_id(msg: Message) -> None:
    await msg.answer(f"Your Telegram ID: <code>{msg.from_user.id}</code>")


@dp.message(Command("help"))
async def cmd_help(msg: Message) -> None:
    await msg.answer(
        "/start — register and open the menu\n"
        "/status — global stats\n"
        "/help — this list\n\n"
        "Tap <b>Enter claim code</b> to submit your code.\n"
        "Tap <b>Get my next task</b> any time for a fresh assignment."
    )


@dp.message(F.text.regexp(r"https?://|tiktok\.com|/d/1/"))
async def on_any_link(msg: Message, state: FSMContext) -> None:
    """No button needed: paste a link anywhere and the bot takes it from here."""
    await on_code(msg, state)


@dp.message(Command("admin"))
async def cmd_admin(msg: Message) -> None:
    if not db.is_admin(msg.from_user.id):
        return
    await msg.answer(dashboard.build_overview(), reply_markup=dashboard.kb_home())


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
    db.ban_user(uid, "admin_cmd")
    try:
        await msg.bot.send_message(uid, "You have been banned by admin.")
    except Exception:
        pass
    await msg.answer(f"Banned <code>{uid}</code>.")


@dp.message(Command("unban"))
async def cmd_unban(msg: Message) -> None:
    if not db.is_admin(msg.from_user.id):
        return
    parts = (msg.text or "").split()
    if len(parts) < 2 or not parts[1].lstrip("-").isdigit():
        await msg.answer("Usage: /unban <user_id>")
        return
    uid = int(parts[1])
    db.unban_user(uid, "admin_cmd")
    await msg.answer(f"Unbanned <code>{uid}</code>.")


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
    await msg.answer(f"Auto-confirm is <b>{parts[1]}</b>. " + ("Slots can fill without a click." if parts[1]=="on" else "Slots only count real taps."))


async def broadcast(bot: Bot, text: str) -> None:
    with db.conn() as c:
        rows = c.execute("SELECT user_id FROM users WHERE banned=0").fetchall()
    for r in rows:
        try:
            await bot.send_message(r["user_id"], text)
        except Exception:
            pass


async def scheduler_events(bot: Bot) -> None:
    async def on_event(kind: str, payload) -> None:
        if kind == "assigned":
            for uid, a in payload:
                await send_assignment(uid, a, bot)
            return
        if kind == "expiring":
            for t in payload:
                left = db.fmt_left(int(t["deadline_at"]) - int(time.time()))
                txt = (
                    "<b>\u23f0 Time is running out</b>\n\n"
                    f"Your code <code>{html.escape(t['code'])}</code> expires in <b>{left}</b>.\n"
                    "Every helper who joins moves you closer to READY.\n"
                    "Help others back so the queue keeps moving."
                )
                try:
                    await bot.send_message(t["user_id"], txt)
                except Exception:
                    pass
            return
        if kind == "winner":
            names = payload if isinstance(payload, list) else [payload]
            for w in names:
                txt = (
                    "<b>Daily winner</b>\n\n"
                    f"Code <code>{html.escape(w['code'])}</code> is the chosen one today.\n"
                    "Open it and root for them."
                )
                await broadcast(bot, txt)

    await scheduler.loop(on_event)


@dp.errors()
async def on_error(event) -> bool:
    log.exception("handler error: %s", event.exception if hasattr(event, "exception") else event)
    return True


async def main() -> None:
    db.init_db()
    dp.include_router(dashboard.router)
    bot = Bot(
        CONFIG.bot_token,
        default=DefaultBotProperties(
            parse_mode=ParseMode.HTML,
            link_preview_is_disabled=True,
        ),
    )
    asyncio.create_task(scheduler_events(bot))
    log.info("bot starting")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
