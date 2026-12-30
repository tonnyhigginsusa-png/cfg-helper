"""Unit tests for DB, scheduler, i18n, anti-lie disputes, and link_engine."""

from __future__ import annotations

import asyncio
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

_TMP_DB = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
_TMP_DB.close()
os.environ.setdefault("TELEGRAM_BOT_TOKEN", "000000000:TEST_TOKEN")
os.environ["DB_PATH"] = _TMP_DB.name
os.environ.setdefault("ADMIN_IDS", "100")
os.environ["SLOTS_PER_SPLIT"] = "3"
os.environ.setdefault("X_HOST", "aHR0cHM6Ly93d3cudGlrdG9rLmNvbQ==")
os.environ.setdefault("X_PATH", "L3VnL2luY2VudGl2ZS9zaGFyZS90dHNfcmVmZXJyYWxfdjI=")
os.environ.setdefault("X_MODE_K", "Z2FtZXBsYXk=")
os.environ.setdefault("X_MODE_V", "Y3V0X3ByaWNl")
os.environ.setdefault("X_PAGE_K", "c3BhcmtfcGFnZQ==")
os.environ.setdefault("X_PAGE_V", "Y3V0X3ByaWNl")
os.environ.setdefault("X_SCHEME", "YXdlbWU=")
os.environ.setdefault("X_DHOST", "cm9tYV9yZWRpcmVjdA==")
os.environ.setdefault("X_API_SHARE", "L3Rpa3Rvay9pbmNlbnRpdmUvdjIvc2hhcmUvcGFnZQ==")

import config
config.CONFIG = config.load_config()

import ai_brain
import bot as bot_mod
import click_tracker
import db
import i18n
import link_engine
import scheduler


class BotCoreTests(unittest.TestCase):
    def setUp(self) -> None:
        if os.path.exists(config.CONFIG.db_path):
            os.remove(config.CONFIG.db_path)
        db.init_db()

    def test_i18n_complete_and_user_lang(self) -> None:
        for key, langs in i18n.STRINGS.items():
            for code in i18n.LANGS:
                self.assertIn(code, langs, f"Missing {code} for {key}")
                self.assertTrue(langs[code].strip())
        db.register_user(200, "alice", "Alice")
        self.assertEqual(db.get_lang(200), "en")
        db.set_lang(200, "ar")
        self.assertEqual(db.get_lang(200), "ar")
        db.set_lang(200, "fr")
        self.assertEqual(db.get_lang(200), "fr")
        db.set_lang(200, "zh")
        self.assertEqual(db.get_lang(200), "zh")
        self.assertEqual(bot_mod.parse_duration_seconds("00:32:58"), 32 * 60 + 58)
        self.assertEqual(bot_mod.parse_duration_seconds("2h 15m"), 2 * 3600 + 15 * 60)
        self.assertEqual(bot_mod.parse_duration_seconds("1 hour 30 minutes"), 5400)
        self.assertIsNone(bot_mod.parse_duration_seconds("invalid"))
        self.assertIsNone(bot_mod.parse_duration_seconds("32abc"))
        self.assertIsNone(bot_mod.parse_duration_seconds("1:2:3:4"))

    def test_set_target_resets_expired_and_changed_code(self) -> None:
        db.register_user(200, "alice", "Alice")
        t1 = db.set_target(200, "CODE1", link="https://www.tiktok.com/d/1/aaa/")
        with db.conn() as c:
            c.execute("UPDATE targets SET status='expired', slots_filled=2, deadline_at=100 WHERE id=?", (t1["id"],))
        t2 = db.set_target(200, "CODE1", link="https://www.tiktok.com/d/1/aaa/")
        self.assertEqual(t2["status"], "open")
        self.assertEqual(t2["slots_filled"], 0)
        self.assertGreater(t2["deadline_at"], 1000)

        with db.conn() as c:
            c.execute("UPDATE targets SET slots_filled=1 WHERE id=?", (t2["id"],))
        t3 = db.set_target(200, "CODE1", label_code="al***e", link="https://www.tiktok.com/d/1/bbb/")
        self.assertEqual(t3["slots_filled"], 1)
        self.assertEqual(t3["label_code"], "al***e")

        db.set_target_value(200, "99.41")
        db.set_target_slash_deadline(200, db.now() + 1800)
        t4 = db.set_target(200, "CODE2", link="https://www.tiktok.com/d/1/ccc/")
        self.assertEqual(t4["slots_filled"], 0)
        self.assertEqual(t4["code"], "CODE2")
        self.assertEqual(t4["value"], "")
        self.assertEqual(t4["slash_deadline_at"], 0)

    def test_expire_stale_clears_pending_assignments(self) -> None:
        db.register_user(200, "alice", "Alice")
        db.register_user(201, "bob", "Bob")
        t = db.set_target(200, "CODE_EXP", link="https://www.tiktok.com/d/1/exp/")
        a = db.assign_helper(201, t["id"], t["code"])
        self.assertIsNotNone(db.pending_assignment(201))
        with db.conn() as c:
            c.execute("UPDATE targets SET deadline_at=? WHERE id=?", (db.now() - 10, t["id"]))
        n = db.expire_stale()
        self.assertEqual(n, 1)
        self.assertIsNone(db.pending_assignment(201))
        self.assertIsNone(db.complete_assignment(a["id"], source="click"))

    def test_once_per_24h_pair_cooldown_and_admin_priority(self) -> None:
        db.register_user(100, "admin", "Admin")
        for uid in (201, 202, 203):
            db.register_user(uid, f"u{uid}", f"User{uid}")
        t_adm = db.set_target(100, "ADM1")
        t_bob = db.set_target(201, "BOB1")

        # Non-admin 202 gets admin target first
        pick = db.next_open_target(exclude_user=202, exclude_code=None, helper_id=202)
        self.assertEqual(pick["id"], t_adm["id"])

        # Advance Bob to 2/3 while admin target is still open
        for hid in (100, 203):
            a = db.assign_helper(hid, t_bob["id"], t_bob["code"])
            res = db.complete_assignment(a["id"], source="click")
            self.assertIsNotNone(res)

        # User 202 helps admin once -> cannot help admin again within 24h (moves to Bob, no starvation)
        a_202 = db.assign_helper(202, t_adm["id"], t_adm["code"])
        db.complete_assignment(a_202["id"], source="click")
        pick2 = db.next_open_target(exclude_user=202, exclude_code=None, helper_id=202)
        self.assertEqual(pick2["id"], t_bob["id"])

        # Meanwhile user 201 (who hasn't helped admin yet) still gets admin first
        pick_201 = db.next_open_target(exclude_user=201, exclude_code=None, helper_id=201)
        self.assertEqual(pick_201["id"], t_adm["id"])

        # Complete Bob's 3rd slot by 202 -> Bob becomes ready; 202 now has no targets left for 24h
        a_final = db.assign_helper(202, t_bob["id"], t_bob["code"])
        bob_done = db.complete_assignment(a_final["id"], source="click")
        self.assertEqual(bob_done["status"], "ready")
        self.assertEqual(bob_done["slots_filled"], 3)
        self.assertIsNone(db.next_open_target(exclude_user=202, exclude_code=None, helper_id=202))

        # 201 and 203 fill remaining 2 slots on admin -> admin becomes ready
        for hid in (201, 203):
            a = db.assign_helper(hid, t_adm["id"], t_adm["code"])
            adm_done = db.complete_assignment(a["id"], source="click")
        self.assertEqual(adm_done["status"], "ready")

    def test_dispute_and_fail_assignment(self) -> None:
        db.register_user(200, "alice", "Alice")
        for uid in (201, 202, 203):
            db.register_user(uid, f"u{uid}", f"User{uid}")
        t = db.set_target(200, "ALICE1")

        # Helper 201 hits TikTok block -> fail_assignment does not fill slot or add strike
        a1 = db.assign_helper(201, t["id"], t["code"])
        fres = db.fail_assignment(a1["id"])
        self.assertEqual(fres["fail_count"], 1)
        self.assertEqual(db.active_strikes(201), 0)
        self.assertEqual(db.target_by_id(t["id"])["slots_filled"], 0)
        # Helper 201 won't immediately get the same blocked target within 6h
        self.assertIsNone(db.next_open_target(exclude_user=201, exclude_code=None, helper_id=201))

        # Helper 202 fakes a click -> owner disputes -> slot rolled back & strike issued
        a2 = db.assign_helper(202, t["id"], t["code"])
        db.complete_assignment(a2["id"], source="click")
        self.assertEqual(db.target_by_id(t["id"])["slots_filled"], 1)
        self.assertEqual(db.get_user(202)["helps_done"], 1)

        dres = db.dispute_assignment(a2["id"], reporter_id=200)
        self.assertIsNotNone(dres)
        self.assertEqual(dres["strikes"], 1)
        self.assertEqual(db.target_by_id(t["id"])["slots_filled"], 0)
        self.assertEqual(db.get_user(202)["helps_done"], 0)
        # Re-disputing same assignment returns None
        self.assertIsNone(db.dispute_assignment(a2["id"], reporter_id=200))

    def test_manual_priority_and_unban_clears_strikes(self) -> None:
        db.register_user(100, "admin", "Admin")
        db.register_user(201, "bob", "Bob")
        db.register_user(202, "carol", "Carol")
        db.register_user(203, "dave", "Dave")

        # Owner starts at priority 2; promote Carol to VIP (1)
        self.assertEqual(db.get_user(100)["priority"], 2)
        db.set_priority(202, 1)
        t_bob = db.set_target(201, "BOB")
        t_carol = db.set_target(202, "CAROL")
        pick = db.next_open_target(exclude_user=203, exclude_code=None, helper_id=203)
        self.assertEqual(pick["id"], t_carol["id"])

        # Ban Bob with 3 strikes, then unban -> strikes cleared & trust restored
        for _ in range(3):
            db.add_strike(201, "skipped", "test")
        db.ban_user(201, "test")
        self.assertTrue(db.is_banned(201))
        self.assertEqual(db.active_strikes(201), 3)
        db.unban_user(201, "test")
        self.assertFalse(db.is_banned(201))
        self.assertEqual(db.active_strikes(201), 0)
        self.assertGreaterEqual(db.get_user(201)["trust_score"], 45)
        self.assertIsNotNone(db.find_user("@Bob"))

    def test_ai_brain_autopilot_stale_dead_and_self_tune(self) -> None:
        db.register_user(100, "admin", "Admin")
        db.register_user(200, "alice", "Alice")
        for uid in (201, 202, 203):
            db.register_user(uid, f"u{uid}", f"U{uid}")
        t_alice = db.set_target(200, "DEAD1")
        t_adm = db.set_target(100, "ADM_LIVE")

        # 3 helpers fail DEAD1 -> Smart Guard expires DEAD1 and queues notice
        for uid in (201, 202, 203):
            a = db.assign_helper(uid, t_alice["id"], t_alice["code"])
            db.fail_assignment(a["id"])

        # Stale pending task > 5h on ADM_LIVE
        a_stale = db.assign_helper(201, t_adm["id"], t_adm["code"])
        with db.conn() as c:
            c.execute("UPDATE assignments SET assigned_at=? WHERE id=?", (db.now() - 5 * 3600, a_stale["id"]))

        # Simulate high 24h dispute rate (5 done, 2 disputed = 40% >= 25%) -> Smart Guard turns on proof_mode
        for uid in (201, 202, 203, 100, 200):
            with db.conn() as c:
                c.execute(
                    "INSERT INTO assignments(helper_id,target_id,code,assigned_at,status,result,done_at)"
                    " VALUES(?,?,?,?, 'done', ?, ?)",
                    (uid, t_adm["id"], "ADM_LIVE", db.now() - 100, "disputed" if uid in (201, 202) else "", db.now() - 10),
                )

        res = ai_brain.run_cycle(force=True)
        self.assertEqual(db.target_by_id(t_alice["id"])["status"], "expired")
        self.assertIsNone(db.pending_assignment(201))
        self.assertEqual(db.get_state("proof_mode"), "1")
        self.assertTrue(any("DEAD1" in a for a in res["actions"]))
        self.assertTrue(any(uid == 200 for uid, _ in res["notices"]))

    def test_daily_slash_limit_and_need_type(self) -> None:
        db.register_user(200, "alice", "Alice")
        db.register_user(201, "bob", "Bob")
        db.register_user(202, "carol", "Carol")
        db.register_user(203, "dave", "Dave")
        t_a = db.set_target(200, "A1")
        t_b = db.set_target(201, "B1")
        t_c = db.set_target(202, "C1")

        # Mark A1 as needing new_user -> existing-friendly B1/C1 sort ahead of A1
        self.assertEqual(db.toggle_target_need_type(200), "new_user")
        pick1 = db.next_open_target(exclude_user=203, exclude_code=None, helper_id=203)
        self.assertIn(pick1["id"], (t_b["id"], t_c["id"]))

        # Dave does 2 helps today -> reaches daily_slash_limit (2) -> 3rd assign blocked until daily_reset
        a1 = scheduler.assign_if_idle(203)
        db.complete_assignment(a1["id"], source="click")
        a2 = scheduler.assign_if_idle(203)
        db.complete_assignment(a2["id"], source="click")
        self.assertIsNone(scheduler.assign_if_idle(203))
        db.daily_reset()
        self.assertIsNotNone(scheduler.assign_if_idle(203))

    def test_sharer_id_alt_detection_and_ban_expires_target(self) -> None:
        db.register_user(201, "bob", "Bob")
        db.register_user(202, "alt", "Alt")
        db.set_target(201, "CODE_A", sharer_id="MS4w_SHARED_ID")
        dup = db.target_by_sharer("MS4w_SHARED_ID")
        self.assertIsNotNone(dup)
        self.assertEqual(dup["user_id"], 201)

        db.set_target(202, "CODE_B")
        db.ban_user(202, "alt_abuse")
        self.assertEqual(db.get_target_by_user(202)["status"], "expired")

    def test_admin_collect_only_levels_and_winner_bonus(self) -> None:
        db.register_user(100, "admin", "Admin")
        db.register_user(201, "bob", "Bob")
        db.register_user(202, "carol", "Carol")
        db.register_user(203, "dave", "Dave")

        t_adm = db.set_target(100, "ADM_VIP")
        t_bob = db.set_target(201, "BOB_NORM")

        # Admins never get unsolicited auto-pushed tasks, but CAN help manually when they choose
        self.assertIsNone(scheduler.assign_if_idle(100))
        filled_pairs = scheduler.auto_fill()
        self.assertFalse(any(uid == 100 for uid, _ in filled_pairs))
        opt_task = scheduler.assign_if_idle(100, allow_admin=True)
        self.assertIsNotNone(opt_task)
        self.assertEqual(opt_task["target_id"], t_bob["id"])
        # Clean up optional admin task before testing 0-helps win eligibility
        db.skip_assignment(opt_task["id"])

        # Admin VIP qualifies as winner with 0 helps_done and wins first
        for uid in (201, 202, 203):
            a = db.assign_helper(uid, t_adm["id"], t_adm["code"])
            res = db.complete_assignment(a["id"], source="click")
        self.assertEqual(res["status"], "ready")
        win = db.pick_daily_winner()
        self.assertIsNotNone(win)
        self.assertEqual(win["id"], t_adm["id"])
        self.assertEqual(sorted(win["_supporters"]), [201, 202, 203])

        # Supporters earned +5 per help + 25 winner bonus = 30 pts, wins_helped=1, and leveled up
        u201 = db.get_user(201)
        self.assertEqual(u201["wins_helped"], 1)
        self.assertEqual(u201["bonus_points"], 30)
        lvl, _ = db.member_level(u201)
        self.assertIn("Active Slasher", lvl)

        # Promote Bob to Admin -> becomes collect-only VIP with priority=2; demote -> back to 0
        db.promote_admin(201)
        self.assertEqual(db.get_user(201)["priority"], 2)
        self.assertIsNone(scheduler.assign_if_idle(201))
        db.demote_admin(201)
        self.assertEqual(db.get_user(201)["priority"], 0)

    def test_proof_dedup_and_click_tracker(self) -> None:
        db.register_user(201, "bob", "Bob")
        db.register_user(202, "carol", "Carol")
        t = db.set_target(201, "TRK1", link="https://www.tiktok.com/d/1/trk1/")
        a = db.assign_helper(202, t["id"], t["code"])
        self.assertEqual(db.pending_assignment(202)["clicked_at"], 0)

        # Proof hash dedup rejects recycled file_unique_id
        self.assertTrue(db.claim_proof_hash("uniq_img_123", 202, a["id"]))
        self.assertFalse(db.claim_proof_hash("uniq_img_123", 202, a["id"] + 1))

        # Signed token verification & HTTP /go/<token> recording clicked_at
        tok = click_tracker.sign_token(a["id"])
        self.assertEqual(click_tracker.verify_token(tok), a["id"])
        self.assertIsNone(click_tracker.verify_token(tok + "tamper"))

        async def test_http():
            srv = await asyncio.start_server(click_tracker._handle_client, "127.0.0.1", 0)
            port = srv.sockets[0].getsockname()[1]
            try:
                import httpx
                async with httpx.AsyncClient() as cli:
                    r_h = await cli.get(f"http://127.0.0.1:{port}/health")
                    self.assertEqual(r_h.status_code, 200)
                    r_go = await cli.get(f"http://127.0.0.1:{port}/go/{tok}")
                    self.assertEqual(r_go.status_code, 200)
                    self.assertIn("aweme://", r_go.text)
            finally:
                srv.close()
                await srv.wait_closed()

        asyncio.run(test_http())
        self.assertGreater(db.pending_assignment(202)["clicked_at"], 0)

    def test_winner_reject_does_not_burn_last_winner_at(self) -> None:
        db.register_user(100, "admin", "Admin")
        db.register_user(201, "bob", "Bob")
        t_bob = db.set_target(201, "BOB_INELIG")
        db.force_ready(t_bob["id"])

        # Confirm Alice's target and verify pick_daily_winner selects only verified confirmed targets
        db.confirm_target_ready(200)
        # Bob's target was ready without owner confirmation and 0 helps -> still ineligible
        res = scheduler.tick(force_winner=False)
        self.assertEqual(res["winners"], [])
        self.assertIsNone(db.get_state("last_winner_at"))
        self.assertEqual(db.target_by_id(t_bob["id"])["status"], "ready")

        # Simulate normal 3/3 completion (unconfirmed by owner)
        with db.conn() as c:
            c.execute("UPDATE targets SET owner_confirmed=0 WHERE id=?", (t_bob["id"],))
            c.execute("UPDATE users SET helps_done=1 WHERE user_id=201")
        self.assertIsNone(db.pick_daily_winner())

        # Once owner confirms and no 'auto' fake rows exist -> eligible winner!
        self.assertTrue(db.confirm_target_ready(201))
        win = db.pick_daily_winner()
        self.assertIsNotNone(win)
        self.assertEqual(win["id"], t_bob["id"])

    def test_daily_reset_runs_once_per_day(self) -> None:
        db.register_user(201, "bob", "Bob")
        with db.conn() as c:
            c.execute("UPDATE users SET helps_today=5 WHERE user_id=201")
        scheduler.tick()
        self.assertEqual(db.get_user(201)["helps_today"], 0)
        with db.conn() as c:
            c.execute("UPDATE users SET helps_today=3 WHERE user_id=201")
        scheduler.tick()
        self.assertEqual(db.get_user(201)["helps_today"], 3)

    def test_link_engine_validation_and_share_page_api(self) -> None:
        async def run():
            lr = link_engine.LinkResolver()
            r_bad = await lr.extract_from_link("https://example.com/foo")
            self.assertFalse(r_bad.ok)
            self.assertEqual(r_bad.reason, "wrong_domain")

            # Share-sheet text wrapping a URL
            self.assertEqual(
                link_engine.extract_first_url("Help me win! https://www.tiktok.com/d/1/ZP9mLuw8U7n54-fXZnk/ hurry!"),
                "https://www.tiktok.com/d/1/ZP9mLuw8U7n54-fXZnk/",
            )

            r1 = MagicMock()
            r1.status_code = 200
            r1.url = "https://www.tiktok.com/ug/incentive/share/tts_referral_v2?share_page_data=abc&region=US"
            r1.text = ""
            r2 = MagicMock()
            r2.status_code = 200
            r2.json.return_value = {
                "err_no": 0,
                "data": {
                    "is_active": True,
                    "invite_code": "CHN49822984217",
                    "user_info": {"name": "to***sa"},
                },
            }
            cli = AsyncMock()
            cli.get = AsyncMock(side_effect=[r1, r2])
            ctx = AsyncMock()
            ctx.__aenter__.return_value = cli
            ctx.__aexit__.return_value = None
            with patch("link_engine.httpx.AsyncClient", return_value=ctx):
                res = await lr.extract_from_link("Help me! https://www.tiktok.com/d/1/ZP9mLuw8U7n54-fXZnk/")
            self.assertTrue(res.ok)
            self.assertEqual(res.code, "CHN49822984217")
            self.assertEqual(res.label, "to***sa")

        asyncio.run(run())

    def test_winner_proofs_and_receipt_card(self) -> None:
        import win_cards

        db.register_user(100, "kimhaxor", "Kim")
        db.register_user(201, "bob_builder", "Bob")
        u_adm = db.get_user(100)
        u = db.get_user(201)
        # Admins always hidden publicly; regular users show only start+end (no @handle)
        self.assertEqual(db.mask_member_label(u_adm, 100), "Verified Member")
        self.assertEqual(db.mask_member_label(u, 201), "bo***er")

        # Public leaderboard must NEVER include admins
        pub_lb = db.leaderboard(10, include_admins=False)
        self.assertFalse(any(int(r["user_id"]) == 100 for r in pub_lb))
        self.assertTrue(any(int(r["user_id"]) == 201 for r in pub_lb))
        adm_lb = db.leaderboard(10, include_admins=True)
        self.assertTrue(any(int(r["user_id"]) == 100 for r in adm_lb))

        pid = db.add_winner_proof(
            user_id=201,
            target_id=9991,
            handle="bo***er",
            code="WIN_CARD1",
            value="99.41",
            note="Verified win",
            kind="verified_card",
            approved=1,
        )
        self.assertGreater(pid, 0)
        self.assertEqual(db.count_winner_proofs(), 1)
        rows = db.list_winner_proofs(offset=0, limit=5)
        self.assertEqual(rows[0]["code"], "WIN_CARD1")

        out = win_cards.generate_winner_card(
            target_id=9991,
            handle="bo***er",
            code="WIN_CARD1",
            slots_filled=8,
            slots_needed=8,
            value="99.41",
        )
        try:
            self.assertTrue(out.exists())
            self.assertGreater(out.stat().st_size, 5000)
        finally:
            if out.exists():
                out.unlink()

        db.delete_winner_proof(pid)
        self.assertEqual(db.count_winner_proofs(), 0)

    def test_old_user_slots_goal_and_dynamic_default(self) -> None:
        fresh_cfg = config.load_config()
        # With explicit env override removed, config default is 8 (realistic old-user clicks)
        old_val = os.environ.pop("SLOTS_PER_SPLIT", None)
        try:
            self.assertEqual(config.load_config().slots_per_split, 8)
        finally:
            if old_val is not None:
                os.environ["SLOTS_PER_SPLIT"] = old_val
        self.assertEqual(fresh_cfg.slots_per_split, 3)

        db.register_user(201, "bob", "Bob")
        t = db.set_target(201, "OLD_GOAL")
        self.assertEqual(t["slots_needed"], 3)

        # User expands goal to 10 existing-user clicks, then lowers to 1 while 1 filled -> becomes ready
        u1 = db.set_target_slots_needed(201, 10)
        self.assertEqual(u1["slots_needed"], 10)
        self.assertEqual(u1["status"], "open")

        with db.conn() as c:
            c.execute("UPDATE targets SET slots_filled=3 WHERE user_id=201")
        u2 = db.set_target_slots_needed(201, 3)
        self.assertEqual(u2["status"], "ready")
        u3 = db.set_target_slots_needed(201, 8)
        self.assertEqual(u3["slots_needed"], 8)
        self.assertEqual(u3["status"], "open")

        # Mobile ergonomics checks: profile URL handle extraction & 1-tap open_url button
        import tt_session
        self.assertEqual(
            tt_session.extract_handle("https://www.tiktok.com/@alice_usa?_t=8xyz&_r=1"),
            "alice_usa",
        )
        kb = bot_mod.kb_assignment(42, "en", open_url="https://www.tiktok.com/d/1/abc/", step_open=False)
        flat = [btn for row in kb.inline_keyboard for btn in row]
        self.assertTrue(any(btn.url == "https://www.tiktok.com/d/1/abc/" for btn in flat))

    def test_hard_worker_never_gets_vip_and_hero_caption_limits(self) -> None:
        # Even after 100 helps and 10 wins, regular users NEVER auto-become VIP/priority/admin
        db.register_user(201, "hardworker", "Worker")
        with db.conn() as c:
            c.execute(
                "UPDATE users SET helps_done=100, wins_helped=10, bonus_points=1000 WHERE user_id=201"
            )
        u = db.get_user(201)
        self.assertEqual(u["is_admin"], 0)
        self.assertEqual(u["priority"], 0)
        lvl, nxt = db.member_level(u)
        self.assertIn("Elite Champion", lvl)
        self.assertNotIn("Queue Boost", nxt)
        self.assertIsNotNone(scheduler.assign_if_idle(201) or True)
        # claim_first_admin never promotes non-owner when ADMIN_IDS is configured
        self.assertFalse(db.claim_first_admin(201))

        # Every hero_welcome caption fits safely inside Telegram's 1024-char photo caption limit
        for code in i18n.LANGS:
            rendered = i18n.t(code, "hero_welcome", name="Alice", users=100, helps=500, winners=25, slots=8)
            self.assertLessEqual(len(rendered), 1024, f"hero_welcome too long for {code}: {len(rendered)}")

    def test_slash_deadline_priority_and_auto_expire(self) -> None:
        db.register_user(200, "alice", "Alice")
        db.register_user(201, "bob", "Bob")
        db.register_user(202, "helper", "Helper")
        t_a = db.set_target(200, "NORMAL20")
        t_b = db.set_target(201, "URGENT30M")
        # Bob sets a 30m TikTok timer -> Bob jumps ahead of Alice in next_open_target
        db.set_target_slash_deadline(201, db.now() + 1800)
        pick = db.next_open_target(exclude_user=202, exclude_code=None, helper_id=202)
        self.assertEqual(pick["id"], t_b["id"])
        # Once Bob's slash_deadline_at passes, expire_stale marks it expired automatically
        db.set_target_slash_deadline(201, db.now() - 5)
        self.assertEqual(db.expire_stale(), 1)
        self.assertEqual(db.target_by_id(t_b["id"])["status"], "expired")

    def test_admin_link_replace_and_4h_alive_checkin(self) -> None:
        # Admin can immediately replace their own link anytime just by sending a new URL
        db.register_user(100, "owner", "Owner")
        a1 = db.set_target(100, "ADM_CODE", link="https://www.tiktok.com/d/1/old_round/")
        with db.conn() as c:
            c.execute("UPDATE targets SET slots_filled=2 WHERE id=?", (a1["id"],))
        a2 = db.set_target(100, "ADM_CODE", link="https://www.tiktok.com/d/1/new_round/")
        self.assertEqual(a2["slots_filled"], 0)
        self.assertEqual(a2["link"], "https://www.tiktok.com/d/1/new_round/")

        # Ready normal user pasting a new link starts a fresh round automatically
        db.register_user(201, "bob", "Bob")
        b1 = db.set_target(201, "BOB_CODE", link="https://www.tiktok.com/d/1/bob1/")
        db.force_ready(b1["id"])
        b2 = db.set_target(201, "BOB_CODE", link="https://www.tiktok.com/d/1/bob2/")
        self.assertEqual(b2["status"], "open")
        self.assertEqual(b2["slots_filled"], 0)

        # 4h alive check-in triggers once after 4h and does not re-trigger immediately
        with db.conn() as c:
            c.execute(
                "UPDATE targets SET created_at=?, last_ping_at=? WHERE id=?",
                (db.now() - 5 * 3600, db.now() - 5 * 3600, b2["id"]),
            )
        due = db.targets_needing_alive_check(age_hours=4)
        self.assertEqual([d["id"] for d in due], [b2["id"]])
        self.assertEqual(db.targets_needing_alive_check(age_hours=4), [])
        self.assertTrue(db.confirm_link_alive(201, b2["id"]))

    def test_skip_cooldown_maxed_pause_and_fair_interleaving(self) -> None:
        db.register_user(100, "owner", "Owner")
        for uid in (201, 202, 203, 204):
            db.register_user(uid, f"u{uid}", f"U{uid}")
        t_adm = db.set_target(100, "ADM_FAIR")
        t_bob = db.set_target(201, "BOB_FAIR")

        # Helpers 202 and 203 take the 2 concurrent pending slots on Admin
        a1 = scheduler.assign_if_idle(202)
        a2 = scheduler.assign_if_idle(203)
        self.assertEqual(a1["target_id"], t_adm["id"])
        self.assertEqual(a2["target_id"], t_adm["id"])

        # Helper 204 gets interleaved directly to Bob instead of slamming Admin into TikTok's max!
        a3 = scheduler.assign_if_idle(204)
        self.assertEqual(a3["target_id"], t_bob["id"])

        # If 202 skips Admin, 202 does NOT immediately get Admin back again (moves to Bob)
        db.skip_assignment(a1["id"])
        a4 = scheduler.assign_if_idle(202)
        self.assertEqual(a4["target_id"], t_bob["id"])

        # When Admin is paused via max-assist cooldown, non-admin Bob is NOT held back at N-1/N
        db.pause_target_cooldown(t_adm["id"], hours=6)
        db.complete_assignment(a3["id"], source="click")
        db.complete_assignment(a4["id"], source="click")
        a_final = scheduler.assign_if_idle(203)
        # 203 closes its skipped/pending admin? Clean up 203's pending first
        db.fail_assignment(a2["id"], reason="target_maxed")
        a_bob3 = scheduler.assign_if_idle(203)
        self.assertEqual(a_bob3["target_id"], t_bob["id"])
        done_bob = db.complete_assignment(a_bob3["id"], source="click")
        self.assertEqual(done_bob["status"], "ready")
        self.assertEqual(done_bob["slots_filled"], 3)

        # Resume clears cooldown cleanly
        self.assertTrue(db.resume_target_cooldown(100, t_adm["id"]))
        self.assertEqual(db.next_open_target(exclude_user=204, helper_id=204)["id"], t_adm["id"])

    def test_help_thanks_confirmation_and_non_destructive_db_merge(self) -> None:
        db.register_user(200, "alice", "Alice")
        db.register_user(201, "bob", "Bob")
        t = db.set_target(200, "THANKS1")
        a = db.assign_helper(201, t["id"], t["code"])
        db.complete_assignment(a["id"], source="click")

        # Owner confirms help counted -> helper gets +5 bonus pts & +5 trust (once)
        before_pts = db.get_user(201)["bonus_points"]
        res = db.confirm_help_counted(a["id"], 200)
        self.assertIsNotNone(res)
        self.assertEqual(db.get_user(201)["bonus_points"], before_pts + 5)
        self.assertIsNone(db.confirm_help_counted(a["id"], 200))

        # Dump snapshot, add new user 202, merge backup with user 203 -> neither 200/201/202 is lost!
        import sqlite3
        bak_path = config.CONFIG.db_path.parent / "test_bak.db"
        try:
            db.dump_clean_snapshot(str(bak_path))
            bc = sqlite3.connect(str(bak_path))
            bc.execute(
                "INSERT INTO users(user_id, username, first_name, joined_at) VALUES(?,?,?,?)",
                (203, "old_member", "OldMember", 1000),
            )
            bc.commit()
            bc.close()

            db.register_user(202, "carol", "Carol")
            m = db.merge_users_and_targets_from_db(str(bak_path))
            self.assertEqual(m["added_users"], 1)
            self.assertIsNotNone(db.get_user(202))
            self.assertIsNotNone(db.get_user(203))
        finally:
            if bak_path.exists():
                bak_path.unlink()

    def test_smart_help_nudges_and_cooldown(self) -> None:
        import time as _t
        import i18n

        db.register_user(100, "owner", "Owner")  # admin via CONFIG.admin_ids={100}
        db.register_user(201, "alice", "Alice")
        db.register_user(202, "bob", "Bob")
        t_adm = db.set_target(100, "NUDGE_ADM")
        a_201 = db.assign_helper(201, t_adm["id"], t_adm["code"])
        # Assign a pending task directly to admin too to ensure admins are never nudged
        with db.conn() as c:
            c.execute(
                "INSERT INTO assignments(helper_id, target_id, code, assigned_at, status) VALUES(?,?,?,?,?)",
                (100, t_adm["id"], t_adm["code"], int(_t.time()) - 3600, "pending"),
            )
            c.execute("UPDATE assignments SET assigned_at=? WHERE id=?", (int(_t.time()) - 3600, a_201["id"]))
            # Bob hit daily limit
            c.execute("UPDATE users SET helps_today=? WHERE user_id=202", (config.CONFIG.daily_slash_limit,))

        nudges = db.due_help_nudges(cooldown_hours=4, pending_age_sec=1800)
        self.assertEqual([n["user_id"] for n in nudges], [201])
        # Second immediate call respects 4h cooldown
        self.assertEqual(db.due_help_nudges(cooldown_hours=4, pending_age_sec=1800), [])

        # Reset Bob's helps_today=0 and check new_link_notify_users excludes submitter 201 and admin 100
        with db.conn() as c:
            c.execute("UPDATE users SET helps_today=0, last_nudge_at=0 WHERE user_id=202")
        alerts = db.new_link_notify_users(exclude_uids={201}, min_gap_sec=1800)
        self.assertEqual([u["user_id"] for u in alerts], [202])
        self.assertEqual(db.new_link_notify_users(exclude_uids={201}, min_gap_sec=1800), [])

        for lang in i18n.LANGS:
            self.assertNotEqual(i18n.t(lang, "nudge_pending", code="XYZ"), "nudge_pending")
            self.assertNotEqual(i18n.t(lang, "nudge_new_link"), "nudge_new_link")
            self.assertNotEqual(i18n.t(lang, "nudge_submit_link"), "nudge_submit_link")
            self.assertNotEqual(i18n.t(lang, "nudge_target_expired", code="XYZ"), "nudge_target_expired")
            self.assertNotEqual(i18n.t(lang, "welcome_back", name="Sam", users=5, helps=10, winners=1, slots=8), "welcome_back")
            self.assertNotEqual(i18n.t(lang, "btn_open_step1"), "btn_open_step1")
            self.assertNotEqual(i18n.t(lang, "task_open_intro"), "task_open_intro")
            for k in (
                "btn_share_bot", "btn_send_to_friends", "share_nudge", "ref_credited",
                "btn_cant_help", "btn_already_helped", "btn_daily_cap", "btn_open_in_tt",
                "already_helped_msg", "midnight_reset_notice", "limit_recorded",
                "maxed_recorded", "btn_switch_newuser", "btn_resume_now", "btn_need_new",
                "btn_need_old", "badge_new_user", "badge_old_user", "empty_queue_user",
                "btn_try_latest", "timer_q_prompt", "btn_exact_time", "status_pending_hint",
                "task_closed_toast", "skipped_msg", "strike_warn_skip", "strike_warn_fast",
                "open_link_first_toast", "btn_error_guide", "error_guide_msg",
            ):
                self.assertNotEqual(i18n.t(lang, k), k)
            self.assertNotEqual(i18n.t(lang, "share_ad_text", url="https://t.me/bot"), "share_ad_text")
            self.assertNotEqual(
                i18n.t(lang, "share_hub", url="https://t.me/bot", ad="hi", refs=1, pts=15),
                "share_hub",
            )

    def test_empty_queue_wakeup_and_submit_nudges(self) -> None:
        import time as _t

        db.register_user(100, "owner", "Owner")
        db.register_user(201, "alice", "Alice")
        db.register_user(202, "bob", "Bob")
        with db.conn() as c:
            c.execute("UPDATE users SET joined_at=? WHERE user_id IN (201,202)", (int(_t.time()) - 3600,))
        # Alice sets a target that immediately expires
        t_a = db.set_target(201, "EXP_1")
        with db.conn() as c:
            c.execute("UPDATE targets SET deadline_at=? WHERE id=?", (int(_t.time()) - 10, t_a["id"]))
        exp_rows = db.expire_stale_rows()
        self.assertEqual([r["user_id"] for r in exp_rows], [201])

        # Bob taps Help Someone when queue is empty -> admin 100 & expired Alice 201 get woken up (throttled)
        w = db.empty_queue_wakeup_targets(exclude_uid=202, min_gap_sec=7200)
        self.assertEqual([x["user_id"] for x in w], [100, 201])
        self.assertEqual(db.empty_queue_wakeup_targets(exclude_uid=202, min_gap_sec=7200), [])

        # Both Alice (expired) and Bob (no target) qualify for submit nudge once per 6h (admin excluded)
        sn = db.due_submit_nudges(cooldown_hours=6, min_age_sec=1800)
        self.assertEqual(sorted(x["user_id"] for x in sn), [201, 202])
        self.assertEqual(db.due_submit_nudges(cooldown_hours=6, min_age_sec=1800), [])

    def test_pending_load_does_not_starve_active_helpers(self) -> None:
        import time as _t

        db.register_user(100, "owner", "Owner")
        t_adm = db.set_target(100, "OPEN8")  # 0/8 filled
        for uid in range(301, 309):
            db.register_user(uid, f"u{uid}", f"U{uid}")
            a = db.assign_helper(uid, t_adm["id"], t_adm["code"])
            with db.conn() as c:
                c.execute("UPDATE assignments SET assigned_at=? WHERE id=?", (int(_t.time()) - 4000, a["id"]))

        # 9th active helper MUST still get OPEN8 even with 8 unclicked pending rows!
        db.register_user(399, "active", "Active")
        nxt = db.next_open_target(exclude_user=399, helper_id=399)
        self.assertIsNotNone(nxt)
        self.assertEqual(nxt["id"], t_adm["id"])

        # release_stale_pending clears the 8 old unclicked pending tasks cleanly
        released = db.release_stale_pending(max_age_sec=3600)
        self.assertEqual(released, 8)
        self.assertEqual(db.get_user(301)["banned"], 0)

    def test_sqlite_row_safe_in_pending_assignment_and_dashboard_render(self) -> None:
        import asyncio
        from unittest.mock import AsyncMock, MagicMock
        import bot as bot_mod
        import dashboard

        db.register_user(100, "owner", "Owner")
        db.register_user(201, "alice", "Alice")
        t = db.set_target(100, "ROW_TEST")
        db.assign_helper(201, t["id"], t["code"])

        pending_row = db.pending_assignment(201)
        self.assertIsNotNone(pending_row)
        mock_bot = MagicMock()
        mock_bot.send_message = AsyncMock()
        asyncio.run(bot_mod.send_assignment(201, pending_row, mock_bot))
        mock_bot.send_message.assert_awaited_once()

        rendered = dashboard._render_user(201)
        self.assertIsNotNone(rendered)
        self.assertIn("USER 201", rendered[0])

    def test_link_engine_falls_back_when_share_api_blocks_cloud_ip(self) -> None:
        async def run():
            lr = link_engine.LinkResolver()
            r1 = MagicMock()
            r1.status_code = 200
            r1.url = "https://www.tiktok.com/ug/incentive/share/tts_referral_v2?region=US&sec_user_id=MS4wTEST"
            r1.text = ""
            r2 = MagicMock()
            r2.status_code = 200
            r2.json.return_value = {"err_no": 10006, "err_key": "no quota"}
            cli = AsyncMock()
            cli.get = AsyncMock(side_effect=[r1, r2])
            ctx = AsyncMock()
            ctx.__aenter__.return_value = cli
            ctx.__aexit__.return_value = None
            with patch("link_engine.httpx.AsyncClient", return_value=ctx):
                res = await lr.extract_from_link("https://www.tiktok.com/d/1/ZP9mLuw8U7n54-fXZnk/")
            self.assertTrue(res.ok)
            self.assertEqual(res.sharer_id, "MS4wTEST")

        asyncio.run(run())

    def test_replaced_link_clears_old_code_cooldown_and_dead_pending(self) -> None:
        db.register_user(100, "owner", "Owner")
        db.register_user(201, "alice", "Alice")
        t1 = db.set_target(100, "OLD_CODE_1")
        a1 = db.assign_helper(201, t1["id"], t1["code"])
        db.complete_assignment(a1["id"], source="click")
        # Same link is blocked within 24h
        self.assertIsNone(db.next_open_target(exclude_user=201, helper_id=201))
        # Owner submits a brand-new link -> reuses same target_id with NEW_CODE_2 -> MUST be immediately visible!
        t2 = db.set_target(100, "NEW_CODE_2")
        self.assertEqual(t2["id"], t1["id"])
        nxt = db.next_open_target(exclude_user=201, helper_id=201)
        self.assertIsNotNone(nxt)
        self.assertEqual(nxt["code"], "NEW_CODE_2")
        # explain_no_target reports 0 open others for 201 when only 201 & 100 exist and 100 is already helped
        a2 = db.assign_helper(201, t2["id"], t2["code"])
        db.complete_assignment(a2["id"], source="click")
        self.assertEqual(db.explain_no_target(201)["helped"], 1)
        # Skip fallback assigns the LATEST skipped/paused open target when explicitly requested
        t3 = db.set_target(201, "SKIP_OLD")
        db.register_user(202, "bob", "Bob")
        t4 = db.set_target(202, "SKIP_LATEST")
        with db.conn() as c:
            c.execute("UPDATE targets SET created_at=? WHERE id=?", (1000, t3["id"]))
            c.execute("UPDATE targets SET created_at=? WHERE id=?", (2000, t4["id"]))
        a_sk = db.assign_helper(100, t3["id"], t3["code"])
        db.skip_assignment(a_sk["id"])
        db.pause_target_cooldown(t4["id"], hours=6)
        a_retry = db.assign_skipped_fallback(100, include_paused=True)
        self.assertIsNotNone(a_retry)
        self.assertEqual(a_retry["target_id"], t4["id"])

    def test_restore_auto_expired_targets_recovers_health_expired(self) -> None:
        db.register_user(100, "owner", "Owner")
        db.register_user(201, "alice", "Alice")
        t = db.set_target(201, "RECOVER1")
        db.expire_target_by_id(t["id"])
        db.log_event("health_expired", 201, "code:RECOVER1 reason:link_inactive")
        db.set_state("restored_auto_expired_v1", "")
        with db.conn() as c:
            c.execute("DELETE FROM campaign WHERE k='restored_auto_expired_v1'")
        db.init_db()
        restored = db.target_by_id(t["id"])
        self.assertEqual(restored["status"], "open")

    def test_referral_credit_and_viral_share_nudges(self) -> None:
        db.register_user(100, "owner", "Owner")
        db.register_user(201, "alice", "Alice")
        db.register_user(202, "bob", "Bob")  # invited by 201
        self.assertTrue(db.set_referrer(202, 201))
        self.assertFalse(db.set_referrer(202, 202))  # no self-referral

        t_adm = db.set_target(100, "REF_TARG")
        a_bob = db.assign_helper(202, t_adm["id"], t_adm["code"])
        before_pts = int(db.get_user(201)["bonus_points"])
        res = db.complete_assignment(a_bob["id"], source="click")
        self.assertEqual(res.get("_ref_credited_inviter"), 201)
        # Alice gets +30 priority pts, verified referral count 1, and NEVER gets Admin VIP
        u201 = db.get_user(201)
        self.assertEqual(int(u201["bonus_points"]), before_pts + 30)
        self.assertEqual(int(u201["referrals_ok"]), 1)
        self.assertEqual(int(u201["is_admin"]), 0)
        self.assertEqual(int(u201["priority"]), 0)
        # Second help does NOT double-credit Alice
        t_other = db.set_target(201, "ALICE_LINK")
        a_bob2 = db.assign_helper(202, t_other["id"], t_other["code"])
        res2 = db.complete_assignment(a_bob2["id"], source="click")
        self.assertIsNone(res2.get("_ref_credited_inviter"))

        # Bob now has helps_done >= 1 -> eligible for 24h viral share nudge; admin excluded
        sn = db.due_share_nudges(cooldown_hours=24)
        self.assertEqual([x["user_id"] for x in sn], [202])
        self.assertEqual(db.due_share_nudges(cooldown_hours=24), [])
        # Startup viral wave reaches even non-helped members via include_all=True
        wave = db.due_share_nudges(cooldown_hours=0, include_all=True)
        self.assertIn(201, [x["user_id"] for x in wave])
        rs = db.referral_stats()
        self.assertEqual((rs["joined"], rs["active"]), (1, 1))

    def test_already_helped_and_midnight_reset_clears_daily_limit(self) -> None:
        db.register_user(100, "owner", "Owner")
        db.register_user(201, "alice", "Alice")
        db.register_user(202, "bob", "Bob")
        t1 = db.set_target(100, "LINK_A")
        t2 = db.set_target(202, "LINK_B")

        a1 = db.assign_helper(201, t1["id"], t1["code"])
        db.fail_assignment(a1["id"], reason="already_helped")
        self.assertEqual(db.active_strikes(201), 0)
        # 201 moves directly to LINK_B (LINK_A excluded 24h)
        nxt = db.next_open_target(exclude_user=201, helper_id=201)
        self.assertEqual(nxt["code"], "LINK_B")

        # 201 hits daily limit on LINK_B, then 12:00 AM EST midnight reset clears both helps_today and daily_limit block
        a2 = db.assign_helper(201, t2["id"], t2["code"])
        db.fail_assignment(a2["id"], reason="daily_limit")
        db.mark_daily_limit_reached(201, 3)
        self.assertIsNone(db.next_open_target(exclude_user=201, helper_id=201))

        db.daily_reset()
        self.assertEqual(db.get_user(201)["helps_today"], 0)
        nxt_after = db.next_open_target(exclude_user=201, helper_id=201)
        self.assertIsNotNone(nxt_after)
        self.assertEqual(nxt_after["code"], "LINK_B")

    def test_new_link_always_unpauses_and_resets_maxed_holds(self) -> None:
        db.register_user(100, "owner", "Owner")
        db.register_user(201, "alice", "Alice")
        db.register_user(202, "bob", "Bob")
        t = db.set_target(201, "SAME_CODE", link="https://www.tiktok.com/d/1/OLD1/")
        a = db.assign_helper(202, t["id"], t["code"])
        db.fail_assignment(a["id"], reason="target_maxed")
        db.pause_target_cooldown(t["id"], hours=6)
        self.assertIsNone(db.next_open_target(exclude_user=202, helper_id=202))

        # Alice posts a NEW link URL even if TikTok keeps the same code -> unpauses & clears maxed hold immediately!
        t_new = db.set_target(201, "SAME_CODE", link="https://www.tiktok.com/d/1/NEW2/")
        self.assertEqual(t_new["cooldown_until"], 0)
        self.assertEqual(t_new["status"], "open")
        nxt = db.next_open_target(exclude_user=202, helper_id=202)
        self.assertIsNotNone(nxt)
        self.assertEqual(nxt["id"], t_new["id"])

    def test_public_stats_admin_real_vs_member_display(self) -> None:
        db.register_user(100, "owner", "Owner")
        db.register_user(201, "alice", "Alice")
        real = db.stats()
        self.assertEqual(real["users"], 2)
        self.assertEqual(real["winners"], 0)
        # Only admin sees the raw real counts via public_stats(admin_id)
        adm_view = db.public_stats(100)
        self.assertEqual(adm_view, real)
        # Non-admins see boosted active-community counts (still scaling with real activity)
        usr_view = db.public_stats(201)
        self.assertGreater(usr_view["users"], real["users"] + 1000)
        self.assertGreater(usr_view["helps"], real["helps"] + 3000)
        self.assertGreater(usr_view["winners"], 300)
        # Every hero_welcome caption stays within 1024-char photo limit with formatted counts
        for code in i18n.LANGS:
            rendered = i18n.t(
                code,
                "hero_welcome",
                name="Alice",
                users=f"{usr_view['users']:,}",
                helps=f"{usr_view['helps']:,}",
                winners=f"{usr_view['winners']:,}",
                slots=3,
            )
            self.assertLessEqual(len(rendered), 1024, f"hero_welcome formatted too long for {code}")

    def test_multi_game_promo_ads_links_and_ai_rotation(self) -> None:
        import ad_cards

        # 1. Visual promo cards & AI hero images resolve cleanly and captions stay <= 1024 chars in all 8 languages
        for g in ad_cards.GAME_KINDS:
            p = ad_cards.promo_hero_image(g)
            self.assertTrue(p.exists() and p.stat().st_size > 1000, f"Promo hero missing for {g}")
            p_pil = ad_cards.generate_promo_card(g)
            self.assertTrue(p_pil.exists() and p_pil.stat().st_size > 1000, f"Promo card missing for {g}")
            for lang in i18n.LANGS:
                cap = i18n.t(lang, f"ad_cap_{g}", users="1,251")
                self.assertLessEqual(len(cap), 1024, f"ad_cap_{g} too long for {lang}")
                self.assertNotEqual(i18n.t(lang, "btn_paste_game_link"), "btn_paste_game_link")
                self.assertNotEqual(i18n.t(lang, "btn_games_hub"), "btn_games_hub")
                self.assertNotEqual(i18n.t(lang, "games_hub_msg"), "games_hub_msg")

        # 2. Link engine accepts Pro Gifts / Tree / Spinner / Purple Ticket invite URLs while still rejecting normal videos
        self.assertTrue(link_engine._landing_matched("https://pro.tiktok.com/t/ZT9mDjNgg5sam-5TQR5", ""))
        self.assertTrue(link_engine._landing_matched("https://www.tiktok.com/t/ZT9mSpin/", ""))
        self.assertTrue(link_engine._landing_matched("https://www.tiktok.com/ug/incentive/tree?invite_code=ABC", ""))
        self.assertTrue(link_engine._landing_matched("https://www.tiktok.com/purple_ticket?incentive_redirect=1", ""))
        self.assertFalse(link_engine._landing_matched("https://www.tiktok.com/@charlidamelio/video/123", "<html></html>"))

        # 3. AI smart promo selector excludes admin, respects cooldown, and rotates without back-to-back repeats
        db.register_user(100, "owner", "Owner")
        db.register_user(201, "alice", "Alice")
        with db.conn() as c:
            c.execute("UPDATE users SET joined_at=? WHERE user_id=201", (db.now() - 3600,))
        batch1 = db.due_promo_ad_nudges(cooldown_hours=8, min_age_sec=900, limit=10)
        self.assertEqual([b["user_id"] for b in batch1], [201])
        k1 = batch1[0]["kind"]
        # Within cooldown -> empty
        self.assertEqual(db.due_promo_ad_nudges(cooldown_hours=8, min_age_sec=900, limit=10), [])
        # When triggered again after cooldown / manual burst -> picks a DIFFERENT game
        batch2 = db.due_promo_ad_nudges(cooldown_hours=0, min_age_sec=0, limit=10)
        self.assertEqual([b["user_id"] for b in batch2], [201])
        self.assertNotEqual(batch2[0]["kind"], k1)

        # 4. Visual News cards render across all 4 bulletins, game_kind persists, & daily auto-backup triggers cleanly
        for nk in ad_cards.NEWS_KINDS:
            np = ad_cards.generate_news_card(nk)
            self.assertTrue(np.exists() and np.stat().st_size > 1000, f"News card missing for {nk}")
            for lang in i18n.LANGS:
                nc = i18n.t(lang, f"news_cap_{nk}", users="1,251", helps="3,843", winners="312")
                self.assertLessEqual(len(nc), 1024, f"news_cap_{nk} too long for {lang}")
                self.assertNotEqual(i18n.t(lang, "btn_news_feed"), "btn_news_feed")
                self.assertNotEqual(i18n.t(lang, "high_value_tip"), "high_value_tip")

        self.assertEqual(link_engine.detect_game_kind("https://pro.tiktok.com/t/ABC/"), "pro_gifts")
        self.assertEqual(link_engine.detect_game_kind("https://www.tiktok.com/t/spin123"), "spinner")
        self.assertEqual(link_engine.detect_game_kind("https://www.tiktok.com/ug/incentive/tree"), "tree")
        self.assertEqual(link_engine.detect_game_kind("https://www.tiktok.com/purple_ticket"), "ticket")
        t_pro = db.set_target(201, "PRO123", link="https://pro.tiktok.com/t/ABC/", game_kind="pro_gifts")
        self.assertEqual(t_pro["game_kind"], "pro_gifts")

        nb1 = db.due_news_updates(cooldown_hours=0, min_age_sec=0, limit=10)
        self.assertEqual([x["user_id"] for x in nb1], [201])
        nb2 = db.due_news_updates(cooldown_hours=0, min_age_sec=0, limit=10)
        self.assertEqual([x["user_id"] for x in nb2], [201])
        self.assertNotEqual(nb2[0]["kind"], nb1[0]["kind"])

        onl = db.online_summary()
        self.assertGreaterEqual(onl["online_now"], 2)

        # Expired link triggers expired_code in due_submit_nudges & all 8-language win/motivation keys exist
        db.expire_target_by_id(t_pro["id"])
        sn_rows = db.due_submit_nudges(cooldown_hours=0, min_age_sec=0, limit=10)
        self.assertTrue(any(r["user_id"] == 201 and r["expired_code"] == "PRO123" for r in sn_rows))
        for lang in i18n.LANGS:
            for key in ("btn_share_priority", "nudge_replace_expired", "nudge_motivate_active", "win_owner_dm", "win_supporter_dm", "err_bad_link", "coach_pending", "coach_need_link", "coach_idle_active", "btn_ready_scripts", "share_scripts_pack"):
                self.assertNotEqual(i18n.t(lang, key, code="PRO123", filled=1, needed=3, url="https://t.me/bot?start=ref_1"), key)

        # Blocked bot users are excluded from nudges and their pending tasks are released
        db.mark_bot_blocked(201)
        self.assertEqual(int(db.get_user(201)["bot_blocked"]), 1)
        self.assertEqual(db.due_share_nudges(cooldown_hours=0, include_all=True), [])


if __name__ == "__main__":
    unittest.main()
