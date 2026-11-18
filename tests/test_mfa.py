import time

from app.security import _hotp, totp_now, totp_uri, verify_totp
from .helpers import PASSWORD, AppTest


class TotpMath(AppTest):
    def test_matches_the_published_rfc_4226_test_values(self):
        secret = "GEZDGNBVGY3TQOJQGEZDGNBVGY3TQOJQ"  # base32 of "12345678901234567890"
        expected = ["755224", "287082", "359152", "969429", "338314", "254676", "287922", "162583", "399871", "520489"]
        self.assertEqual([_hotp(secret, i) for i in range(10)], expected)

    def test_matches_rfc_6238_time_value(self):
        secret = "GEZDGNBVGY3TQOJQGEZDGNBVGY3TQOJQ"
        self.assertEqual(totp_now(secret, at=59), "287082")

    def test_window_and_replay_rules(self):
        secret = "GEZDGNBVGY3TQOJQGEZDGNBVGY3TQOJQ"
        now = 1_000_000
        step = verify_totp(secret, totp_now(secret, at=now), 0, at=now)
        self.assertEqual(step, now // 30)
        self.assertIsNone(verify_totp(secret, totp_now(secret, at=now), step, at=now))          # replay
        self.assertIsNotNone(verify_totp(secret, totp_now(secret, at=now + 30), step, at=now))  # next step ok
        self.assertIsNone(verify_totp(secret, totp_now(secret, at=now + 120), 0, at=now))       # too far
        for junk in ["", "12345", "1234567", "abcdef", None]:
            self.assertIsNone(verify_totp(secret, junk, 0, at=now))

    def test_setup_link_has_the_fields_apps_expect(self):
        uri = totp_uri("ABCDEF", "a@example.org", "Pitt County Cares")
        self.assertTrue(uri.startswith("otpauth://totp/Pitt%20County%20Cares:a%40example.org?secret=ABCDEF"))


class AdminMfaRequired(AppTest):
    def test_admin_without_device_is_forced_to_set_up_before_anything_else(self):
        self.make_user("admin@example.org", "admin")
        r = self.login("admin@example.org")
        self.assertEqual(r.status_code, 302)
        for path in ["/admin/", "/admin/organizations", "/admin/users", "/admin/terms"]:
            r = self.client.get(path)
            self.assertEqual(r.status_code, 302, path)
            self.assertTrue(r.headers["Location"].endswith("/account/mfa/setup"), path)
        self.assertEqual(self.client.get("/account/mfa/setup").status_code, 200)

    def test_setup_rejects_wrong_code_then_accepts_right_one_and_shows_backup_codes(self):
        self.make_user("admin@example.org", "admin")
        self.login("admin@example.org")
        self.client.get("/account/mfa/setup")
        bad = self.post("/account/mfa/setup", {"code": "000000"}, page="/account/mfa/setup")
        self.assertEqual(bad.status_code, 400)
        self.assertEqual(self.client.get("/admin/").status_code, 302)
        page = self.admin_with_mfa("admin2@example.org", client=self.new_client())
        self.assertIn("backup codes", page.lower())
        self.assertEqual(page.count("<li>") >= 8, True)

    def test_after_setup_admin_console_opens(self):
        self.admin_with_mfa()
        self.assertEqual(self.client.get("/admin/").status_code, 200)

    def test_next_sign_in_asks_for_a_code_and_a_code_cannot_be_reused(self):
        self.admin_with_mfa()
        self.post("/account/logout")
        self.login("admin@example.org")
        r = self.client.get("/admin/")
        self.assertTrue(r.headers["Location"].split("?")[0].endswith("/account/mfa/verify"))
        wrong = self.post("/account/mfa/verify", {"code": "111111"}, page="/account/mfa/verify")
        self.assertEqual(wrong.status_code, 400)
        self.assertEqual(self.client.get("/admin/").status_code, 302)
        right = self.post("/account/mfa/verify", {"code": self.code_for("admin@example.org", 1)}, page="/account/mfa/verify")
        self.assertEqual(right.status_code, 302)
        self.assertEqual(self.client.get("/admin/").status_code, 200)
        # the same code, from a fresh sign-in, is refused
        other = self.new_client()
        self.login("admin@example.org", client=other)
        replay = self.post("/account/mfa/verify", {"code": self.code_for("admin@example.org", 1)}, client=other, page="/account/mfa/verify")
        self.assertEqual(replay.status_code, 400)

    def test_backup_code_works_once(self):
        page = self.admin_with_mfa()
        import re
        codes = re.findall(r"<li>([a-z0-9]{5}-[a-z0-9]{5})</li>", page)
        self.assertEqual(len(codes), 8)
        self.post("/account/logout")
        self.login("admin@example.org")
        ok = self.post("/account/mfa/verify", {"code": codes[0]}, page="/account/mfa/verify")
        self.assertEqual(ok.status_code, 302)
        self.assertEqual(self.client.get("/admin/").status_code, 200)
        self.post("/account/logout")
        self.login("admin@example.org")
        again = self.post("/account/mfa/verify", {"code": codes[0]}, page="/account/mfa/verify")
        self.assertEqual(again.status_code, 400)
        other = self.post("/account/mfa/verify", {"code": codes[1]}, page="/account/mfa/verify")
        self.assertEqual(other.status_code, 302)

    def test_codes_are_stored_hashed(self):
        page = self.admin_with_mfa()
        import re
        code = re.findall(r"<li>([a-z0-9]{5}-[a-z0-9]{5})</li>", page)[0]
        with self.app.app_context():
            from app.db import get_db
            dump = "\n".join(get_db().iterdump())
        self.assertNotIn(code, dump)
        self.assertNotIn(code.replace("-", ""), dump)

    def test_six_wrong_codes_lock_the_prompt(self):
        self.admin_with_mfa()
        self.post("/account/logout")
        self.login("admin@example.org")
        for _ in range(6):
            self.post("/account/mfa/verify", {"code": "000000"}, page="/account/mfa/verify")
        r = self.post("/account/mfa/verify", {"code": self.code_for("admin@example.org", 1)}, page="/account/mfa/verify")
        self.assertEqual(r.status_code, 400)
        self.assertIn("Too many", self.text(r))

    def test_password_alone_cannot_replace_an_existing_device(self):
        self.admin_with_mfa()
        self.post("/account/logout")
        self.login("admin@example.org")
        r = self.client.get("/account/mfa/setup")
        self.assertEqual(r.status_code, 302)  # sent to verify, not allowed to enrol a new device

    def test_admin_cannot_turn_it_off(self):
        self.admin_with_mfa()
        r = self.post("/account/mfa/disable", {"password": PASSWORD}, page="/account/mfa")
        self.assertEqual(r.status_code, 403)
        self.assertIsNotNone(self.db("SELECT totp_confirmed_at AS t FROM users")["t"])


class OrganizationMfaOptional(AppTest):
    def setUp(self):
        super().setUp()
        self.make_user("org@example.org", "organization")

    def test_off_by_default_and_not_required(self):
        self.login("org@example.org")
        self.assertEqual(self.client.get("/organization").status_code, 200)

    def test_turning_it_on_adds_a_sign_in_step_and_off_removes_it(self):
        self.login("org@example.org")
        self.client.get("/account/mfa/setup")
        r = self.post("/account/mfa/setup", {"code": self.code_for("org@example.org")}, page="/account/mfa/setup")
        self.assertEqual(r.status_code, 200)
        self.post("/account/logout")
        self.login("org@example.org")
        self.assertEqual(self.client.get("/organization").status_code, 302)
        self.post("/account/mfa/verify", {"code": self.code_for("org@example.org", 1)}, page="/account/mfa/verify")
        self.assertEqual(self.client.get("/organization").status_code, 200)
        wrong = self.post("/account/mfa/disable", {"password": "nope nope nope"}, page="/account/mfa")
        self.assertEqual(wrong.status_code, 302)
        self.assertIsNotNone(self.db("SELECT totp_confirmed_at AS t FROM users")["t"])
        self.post("/account/mfa/disable", {"password": PASSWORD}, page="/account/mfa")
        self.assertIsNone(self.db("SELECT totp_confirmed_at AS t FROM users")["t"])
        self.assertIsNone(self.db("SELECT 1 FROM backup_codes"))

    def test_abandoned_setup_does_not_lock_the_account(self):
        self.login("org@example.org")
        self.client.get("/account/mfa/setup")   # secret created, never confirmed
        self.post("/account/logout")
        self.login("org@example.org")
        self.assertEqual(self.client.get("/organization").status_code, 200)

    def test_volunteers_are_not_offered_it(self):
        self.make_user("v@example.org", "volunteer")
        c = self.new_client()
        self.login("v@example.org", client=c)
        self.assertEqual(c.get("/account/mfa/setup").status_code, 404)
        self.assertEqual(self.post("/account/mfa/disable", {"password": PASSWORD}, client=c, page="/account/settings").status_code, 403)
