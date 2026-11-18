import os
import unittest
from unittest import mock

from app import create_app
from .helpers import AppTest


class Protections(AppTest):
    def test_post_without_or_with_wrong_csrf_token_is_refused(self):
        self.make_user("v@example.org", "volunteer")
        good = {"email": "v@example.org", "password": "correct horse battery staple"}
        r = self.client.post("/account/login", data=good)                       # no token at all
        self.assertEqual(r.status_code, 400)
        self.assertEqual(self.client.get("/volunteer").status_code, 302)       # still signed out
        self.client.get("/account/login")
        r = self.client.post("/account/login", data={**good, "csrf_token": "forged"})
        self.assertEqual(r.status_code, 400)
        self.assertEqual(self.client.get("/volunteer").status_code, 302)
        token = self.csrf()
        r = self.client.post("/account/login", data={**good, "csrf_token": token})  # the real thing works
        self.assertEqual(r.status_code, 302)

    def test_a_token_from_another_session_does_not_work(self):
        self.make_user("v@example.org", "volunteer")
        other_token = self.csrf(self.new_client())
        self.client.get("/account/login")
        r = self.client.post("/account/login", data={"email": "v@example.org", "password": "correct horse battery staple",
                                                      "csrf_token": other_token})
        self.assertEqual(r.status_code, 400)

    def test_security_headers_on_pages(self):
        r = self.client.get("/")
        self.assertIn("default-src 'self'", r.headers["Content-Security-Policy"])
        self.assertEqual(r.headers["X-Frame-Options"], "DENY")
        self.assertEqual(r.headers["X-Content-Type-Options"], "nosniff")
        self.assertEqual(r.headers["Cache-Control"], "no-store")

    def test_pages_use_no_inline_scripts_or_styles(self):
        self.make_user("v@example.org", "volunteer")
        self.login("v@example.org")
        for path in ["/", "/volunteer", "/volunteer/profile/when", "/account/settings", "/terms"]:
            html = self.text(self.client.get(path))
            self.assertNotRegex(html, r"<script(?![^>]*\bsrc=)", path)
            self.assertNotIn("style=", html, path)
            self.assertNotRegex(html, r"\bon(click|load|error)=", path)

    def test_session_cookie_flags(self):
        self.make_user("v@example.org", "volunteer")
        r = self.login("v@example.org")
        cookie = r.headers.get("Set-Cookie", "")
        self.assertIn("HttpOnly", cookie)
        self.assertIn("SameSite=Lax", cookie)

    def test_user_text_is_escaped_in_pages(self):
        self.signup_org(org_name="<b>Bold</b> & Co")
        page = self.text(self.client.get("/organization"))
        self.assertNotIn("<b>Bold</b>", page)
        self.assertIn("&lt;b&gt;Bold&lt;/b&gt;", page)

    def test_every_page_has_language_title_and_one_main_landmark(self):
        for path in ["/", "/account/login", "/account/signup/volunteer", "/terms", "/privacy"]:
            html = self.text(self.client.get(path))
            self.assertIn('<html lang="en">', html)
            self.assertEqual(html.count("<main"), 1, path)
            self.assertRegex(html, r"<title>[^<]+</title>")

    def test_dev_outbox_is_hidden_unless_in_file_mode(self):
        self.assertEqual(self.client.get("/dev/outbox").status_code, 404)

    def test_health_check(self):
        self.assertEqual(self.client.get("/healthz").get_data(as_text=True), "ok")

    def test_public_legal_pages_are_indexed_but_private_pages_are_not(self):
        self.assertNotIn("X-Robots-Tag", self.client.get("/privacy").headers)
        self.assertEqual(self.client.get("/account/login").headers["X-Robots-Tag"], "noindex, nofollow")

    def test_text_size_controls_and_draft_privacy_copy_are_present(self):
        page = self.client.get("/privacy").get_data(as_text=True)
        self.assertIn("data-text-size=\"normal\"", page)
        self.assertIn("pcc_text", page)
        self.assertIn("Your contact details stay private until", page)
        self.assertIn("Backups: the 14 newest", page)


class Configuration(unittest.TestCase):
    def test_production_refuses_to_start_without_a_secret_key(self):
        with mock.patch.dict(os.environ, {"APP_ENV": "production", "SECRET_KEY": ""}):
            with self.assertRaises(RuntimeError):
                create_app({"DATABASE": "/tmp/pcc_cfg_test.sqlite3"})

    def test_production_cookies_are_secure(self):
        with mock.patch.dict(os.environ, {"APP_ENV": "production", "SECRET_KEY": "x" * 40,
                                          "PUBLIC_BASE_URL": "https://example.org"}):
            app = create_app({"DATABASE": "/tmp/pcc_cfg_test2.sqlite3", "OUTBOX_DIR": "/tmp/pcc_cfg_ob"})
        self.assertTrue(app.config["SESSION_COOKIE_SECURE"])
        os.remove("/tmp/pcc_cfg_test2.sqlite3")

    def test_production_rejects_short_key_and_http_public_url(self):
        with mock.patch.dict(os.environ, {"APP_ENV": "production", "SECRET_KEY": "x" * 20,
                                          "PUBLIC_BASE_URL": "http://example.org"}):
            with self.assertRaises(RuntimeError):
                create_app({"DATABASE": "/tmp/pcc_cfg_bad.sqlite3"})


class CommandLine(AppTest):
    def test_seed_demo_runs_twice_and_logins_work(self):
        runner = self.app.test_cli_runner()
        r = runner.invoke(args=["seed-demo"])
        self.assertEqual(r.exit_code, 0, r.output)
        counts = self.db("SELECT (SELECT COUNT(*) FROM users WHERE role='volunteer') v, "
                         "(SELECT COUNT(*) FROM organization_profiles) o, "
                         "(SELECT COUNT(*) FROM organization_profiles WHERE status='pending') p")
        self.assertEqual((counts["v"], counts["o"], counts["p"]), (8, 5, 1))
        again = runner.invoke(args=["seed-demo"])
        self.assertEqual(again.exit_code, 0)
        self.assertEqual(self.db("SELECT COUNT(*) AS n FROM users")["n"], 14)
        runner.invoke(args=["seed-demo", "--reset"])
        self.assertEqual(self.db("SELECT COUNT(*) AS n FROM users")["n"], 14)
        self.assertEqual(self.login("maria.lopez@example.org", "Demo-Pass-2026").status_code, 302)
        page = self.text(self.client.get("/volunteer"))
        self.assertIn("Find opportunities", page)
        self.assertIsNotNone(self.db("SELECT birth_date FROM volunteer_profiles vp JOIN users u ON u.id=vp.user_id "
                                     "WHERE u.email='maria.lopez@example.org'")["birth_date"])

    def test_seed_demo_refuses_in_production(self):
        self.app.config["APP_ENV"] = "production"
        r = self.app.test_cli_runner().invoke(args=["seed-demo"])
        self.assertNotEqual(r.exit_code, 0)

    def test_create_admin_and_reset_mfa_commands(self):
        runner = self.app.test_cli_runner()
        r = runner.invoke(args=["create-admin", "--email", "boss@example.org", "--first-name", "Bo",
                                "--last-name", "Ss", "--password", "plain walnut river clock"])
        self.assertEqual(r.exit_code, 0, r.output)
        weak = runner.invoke(args=["create-admin", "--email", "w@example.org", "--first-name", "W",
                                   "--last-name", "W", "--password", "short"])
        self.assertNotEqual(weak.exit_code, 0)
        self.admin_with_mfa("other@example.org", client=self.new_client())
        r = runner.invoke(args=["reset-mfa", "--email", "other@example.org"])
        self.assertEqual(r.exit_code, 0, r.output)
        self.assertIsNone(self.db("SELECT totp_confirmed_at AS t FROM users WHERE email = 'other@example.org'")["t"])
