import json
from datetime import date

from app.db import q1
from .helpers import PASSWORD, AppTest


class VolunteerSignup(AppTest):
    def test_signup_creates_volunteer_profile_and_sends_confirmation(self):
        r = self.signup_volunteer()
        self.assertEqual(r.status_code, 302)
        self.assertTrue(r.headers["Location"].endswith("/account/check-email"))
        u = self.db("SELECT * FROM users WHERE email = 'vol@example.org'")
        self.assertEqual(u["role"], "volunteer")
        self.assertIsNotNone(u["age_confirmed_at"])
        self.assertIsNone(u["email_verified_at"])
        self.assertIsNotNone(self.db("SELECT 1 FROM volunteer_profiles WHERE user_id = ?", (u["id"],)))
        self.assertEqual(len(self.outbox), 1)
        self.assertIn("/account/verify/", self.outbox[0]["body"])

    def test_date_of_birth_is_stored_for_age_matching(self):
        self.signup_volunteer()
        dob = self.adult_dob()
        profile = self.db("SELECT birth_date FROM volunteer_profiles")
        self.assertEqual(profile["birth_date"], dob)
        with self.app.app_context():
            from app.db import get_db
            dump = "\n".join(get_db().iterdump())
        self.assertIn(dob, dump)

    def test_under_18_is_refused_and_nothing_is_saved(self):
        today = date.today()
        seventeen = today.replace(year=today.year - 18).toordinal() + 1   # turns 18 tomorrow
        dob = date.fromordinal(seventeen).isoformat()
        r = self.signup_volunteer(birth_date=dob)
        self.assertEqual(r.status_code, 400)
        self.assertIn("18 and older", self.text(r))
        self.assertIsNone(self.db("SELECT 1 FROM users"))

    def test_exactly_18_today_is_accepted(self):
        today = date.today()
        try:
            dob = today.replace(year=today.year - 18)
        except ValueError:
            dob = today.replace(year=today.year - 18, day=28)
        if dob.month == 2 and dob.day == 28 and today.day == 29:
            self.skipTest("leap-day edge")
        self.assertEqual(self.signup_volunteer(birth_date=dob.isoformat()).status_code, 302)

    def test_bad_or_future_birth_dates_are_refused(self):
        for bad in ["", "not-a-date", "2999-01-01", "1800-01-01", "13/13/2000"]:
            r = self.signup_volunteer(email=f"x{abs(hash(bad))}@example.org", birth_date=bad)
            self.assertEqual(r.status_code, 400, bad)

    def test_terms_checkbox_is_required(self):
        r = self.signup_volunteer(agree="")
        self.assertEqual(r.status_code, 400)
        self.assertIn("agree to the terms", self.text(r))

    def test_weak_passwords_are_refused(self):
        for pw in ["short1", "password123", "1234567890", "vol@example.org", "aaaaaaaaaaaa", "Vera Volunteer"]:
            r = self.signup_volunteer(password=pw)
            self.assertEqual(r.status_code, 400, pw)
        self.assertEqual(self.signup_volunteer(password="plain walnut river clock").status_code, 302)

    def test_duplicate_email_is_refused_regardless_of_case(self):
        self.signup_volunteer()
        r = self.signup_volunteer(email="VOL@example.org", client=self.new_client())
        self.assertEqual(r.status_code, 400)
        self.assertIn("already exists", self.text(r))

    def test_password_is_stored_hashed(self):
        self.signup_volunteer()
        h = self.db("SELECT password_hash AS h FROM users")["h"]
        self.assertNotIn(PASSWORD, h)
        self.assertTrue(h.startswith(("scrypt:", "pbkdf2:")))


class OrganizationSignup(AppTest):
    def test_signup_creates_pending_profile(self):
        r = self.signup_org()
        self.assertEqual(r.status_code, 302)
        org = self.db("SELECT * FROM organization_profiles")
        self.assertEqual(org["status"], "pending")
        self.assertEqual(org["name"], "Test Pantry")
        self.assertEqual(org["contact_email"], "org@example.org")
        self.assertEqual(self.db("SELECT role FROM users")["role"], "organization")

    def test_requires_org_name(self):
        self.assertEqual(self.signup_org(org_name="").status_code, 400)


class SignInAndOut(AppTest):
    def setUp(self):
        super().setUp()
        self.make_user("sam@example.org", "volunteer", "Sam", "Smith")

    def test_good_login_goes_to_dashboard(self):
        r = self.login("sam@example.org")
        self.assertEqual(r.status_code, 302)
        self.assertTrue(r.headers["Location"].endswith("/volunteer"))

    def test_wrong_password_and_unknown_email_look_identical(self):
        a = self.text(self.login("sam@example.org", "wrong wrong wrong"))
        b = self.text(self.login("nobody@example.org", "wrong wrong wrong", client=self.new_client()))
        pick = lambda t: t.split("error-summary")[1].split("</ul>")[0]
        self.assertEqual(pick(a), pick(b))

    def test_five_failures_lock_even_the_right_password(self):
        for _ in range(5):
            self.login("sam@example.org", "wrong wrong wrong")
        r = self.login("sam@example.org")
        self.assertEqual(r.status_code, 400)
        self.assertIn("Too many", self.text(r))

    def test_next_only_follows_local_links(self):
        for nxt, expect in [("/account/settings", "/account/settings"), ("//evil.example", "/volunteer"),
                            ("https://evil.example", "/volunteer"), ("/\\evil", "/volunteer")]:
            c = self.new_client()
            r = self.post("/account/login", {"email": "sam@example.org", "password": PASSWORD, "next": nxt},
                          client=c, page="/account/login")
            self.assertTrue(r.headers["Location"].endswith(expect), (nxt, r.headers["Location"]))

    def test_logout_needs_post_and_clears_session(self):
        self.login("sam@example.org")
        self.assertEqual(self.client.get("/account/logout").status_code, 405)
        self.post("/account/logout")
        self.assertEqual(self.client.get("/volunteer").status_code, 302)

    def test_deactivated_account_is_signed_out_immediately(self):
        self.login("sam@example.org")
        self.assertEqual(self.client.get("/volunteer").status_code, 200)
        self.exec("UPDATE users SET is_active = 0 WHERE email = 'sam@example.org'")
        self.assertEqual(self.client.get("/volunteer").status_code, 302)
        self.assertEqual(self.login("sam@example.org", client=self.new_client()).status_code, 400)

    def test_anonymous_visitors_are_sent_to_sign_in(self):
        for path in ["/volunteer", "/organization", "/account/settings", "/admin/"]:
            r = self.client.get(path)
            self.assertEqual(r.status_code, 302, path)
            self.assertIn("/account/login", r.headers["Location"])


class EmailConfirmation(AppTest):
    def test_link_confirms_and_tampering_fails(self):
        self.signup_volunteer()
        link = [w for w in self.outbox[0]["body"].split() if "/account/verify/" in w][0]
        path = "/account/verify/" + link.split("/account/verify/")[1]
        bad = self.client.get(path[:-3] + "xyz")
        self.assertEqual(bad.status_code, 400)
        self.assertIsNone(self.db("SELECT email_verified_at AS v FROM users")["v"])
        ok = self.client.get(path)
        self.assertEqual(ok.status_code, 200)
        self.assertIsNotNone(self.db("SELECT email_verified_at AS v FROM users")["v"])

    def test_banner_shows_until_confirmed_and_resend_is_limited(self):
        self.signup_volunteer()
        self.assertIn("confirm your email", self.text(self.client.get("/volunteer")).lower())
        self.post("/account/verify/resend")
        self.assertEqual(len(self.outbox), 2)
        self.post("/account/verify/resend")
        self.assertEqual(len(self.outbox), 2)  # second request within a minute is ignored


class PasswordReset(AppTest):
    def setUp(self):
        super().setUp()
        self.make_user("sam@example.org", "volunteer", "Sam", "Smith")

    def link(self):
        body = self.outbox[-1]["body"]
        return "/account/reset/" + [w for w in body.split() if "/account/reset/" in w][0].split("/account/reset/")[1]

    def test_full_reset_flow_and_link_works_once(self):
        r = self.post("/account/forgot", {"email": "sam@example.org"}, page="/account/forgot")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(len(self.outbox), 1)
        path = self.link()
        self.assertEqual(self.client.get(path).status_code, 200)
        new_pw = "brand new walnut river"
        r = self.post(path, {"password": new_pw}, page=path)
        self.assertEqual(r.status_code, 302)
        self.assertEqual(self.login("sam@example.org", new_pw, client=self.new_client()).status_code, 302)
        self.assertEqual(self.login("sam@example.org", PASSWORD, client=self.new_client()).status_code, 400)
        self.assertEqual(self.client.get(path).status_code, 400)  # already used

    def test_unknown_email_gets_same_page_and_no_email(self):
        a = self.post("/account/forgot", {"email": "sam@example.org"}, page="/account/forgot")
        b = self.post("/account/forgot", {"email": "ghost@example.org"}, page="/account/forgot",
                      client=self.new_client())
        self.assertEqual(self.text(a).split("<main")[1], self.text(b).split("<main")[1])
        self.assertEqual(len(self.outbox), 1)

    def test_reset_is_rate_limited(self):
        for _ in range(5):
            self.post("/account/forgot", {"email": "sam@example.org"}, page="/account/forgot")
        self.assertEqual(len(self.outbox), 3)

    def test_reset_signs_out_existing_sessions(self):
        other = self.new_client()
        self.login("sam@example.org", client=other)
        self.assertEqual(other.get("/volunteer").status_code, 200)
        self.post("/account/forgot", {"email": "sam@example.org"}, page="/account/forgot")
        path = self.link()
        self.post(path, {"password": "brand new walnut river"}, page=path)
        self.assertEqual(other.get("/volunteer").status_code, 302)


class Settings(AppTest):
    def test_change_password_signs_out_other_devices_but_not_this_one(self):
        self.make_user("sam@example.org", "volunteer")
        other = self.new_client()
        self.login("sam@example.org")
        self.login("sam@example.org", client=other)
        r = self.post("/account/settings/password", {"current_password": PASSWORD, "password": "another walnut river"},
                      page="/account/settings/password")
        self.assertEqual(r.status_code, 302)
        self.assertEqual(self.client.get("/volunteer").status_code, 200)
        self.assertEqual(other.get("/volunteer").status_code, 302)

    def test_change_password_needs_current_password(self):
        self.make_user("sam@example.org", "volunteer")
        self.login("sam@example.org")
        r = self.post("/account/settings/password", {"current_password": "nope nope nope", "password": "another walnut river"},
                      page="/account/settings/password")
        self.assertEqual(r.status_code, 400)

    def test_volunteer_can_update_name_and_phone(self):
        self.make_user("sam@example.org", "volunteer")
        self.login("sam@example.org")
        r = self.post("/account/settings/details", {"first_name": "Samuel", "last_name": "Smythe", "phone": "252-555-0100"},
                      page="/account/settings/details")
        self.assertEqual(r.status_code, 302)
        self.assertEqual(self.db("SELECT first_name AS f FROM users")["f"], "Samuel")
        self.assertEqual(self.db("SELECT phone AS p FROM volunteer_profiles")["p"], "252-555-0100")
        r = self.post("/account/settings/details", {"first_name": "S", "last_name": "S", "phone": "abc"},
                      page="/account/settings/details")
        self.assertEqual(r.status_code, 400)


class DeleteAccount(AppTest):
    def test_volunteer_deletes_own_account_and_all_their_data(self):
        self.make_user("sam@example.org", "volunteer")
        uid = self.db("SELECT id FROM users")["id"]
        self.exec("INSERT INTO profile_terms (user_id, term_id) SELECT ?, id FROM terms WHERE kind='cause' LIMIT 2", (uid,))
        self.login("sam@example.org")
        bad = self.post("/account/delete", {"password": "wrong wrong wrong", "confirm": "1"}, page="/account/delete")
        self.assertEqual(bad.status_code, 400)
        nochk = self.post("/account/delete", {"password": PASSWORD}, page="/account/delete")
        self.assertEqual(nochk.status_code, 400)
        r = self.post("/account/delete", {"password": PASSWORD, "confirm": "1"}, page="/account/delete")
        self.assertEqual(r.status_code, 302)
        user = self.db("SELECT email,first_name,deleted_at,is_active FROM users WHERE id=?", (uid,))
        profile = self.db("SELECT phone,birth_date,background_check_consent FROM volunteer_profiles WHERE user_id=?", (uid,))
        self.assertEqual(user["email"], f"deleted-{uid}@deleted.invalid")
        self.assertEqual(user["first_name"], "")
        self.assertIsNotNone(user["deleted_at"])
        self.assertEqual(user["is_active"], 0)
        self.assertEqual(tuple(profile), ("", None, None))
        self.assertIsNone(self.db("SELECT 1 FROM profile_terms WHERE user_id=?", (uid,)))
        self.assertEqual(self.login("sam@example.org", client=self.new_client()).status_code, 400)

    def test_organizations_cannot_self_delete(self):
        self.make_user("org@example.org", "organization")
        self.login("org@example.org")
        self.assertEqual(self.client.get("/account/delete").status_code, 403)


class RoleAccess(AppTest):
    def test_each_role_sees_only_its_own_areas(self):
        self.make_user("v@example.org", "volunteer")
        self.make_user("o@example.org", "organization")
        v, o = self.new_client(), self.new_client()
        self.login("v@example.org", client=v)
        self.login("o@example.org", client=o)
        self.assertEqual(v.get("/volunteer").status_code, 200)
        self.assertEqual(v.get("/organization").status_code, 403)
        self.assertEqual(v.get("/admin/").status_code, 403)
        self.assertEqual(v.get("/account/mfa").status_code, 404)
        self.assertEqual(o.get("/organization").status_code, 200)
        self.assertEqual(o.get("/volunteer").status_code, 403)
        self.assertEqual(o.get("/admin/organizations").status_code, 403)
