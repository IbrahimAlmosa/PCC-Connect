from .helpers import PASSWORD, AppTest

ADMIN_PAGES = ["/admin/", "/admin/organizations", "/admin/terms", "/admin/users", "/admin/users/new-admin"]


class AdminAccess(AppTest):
    def test_non_admins_are_shut_out_of_every_admin_page(self):
        self.make_user("v@example.org", "volunteer")
        self.make_user("o@example.org", "organization")
        for email in ("v@example.org", "o@example.org"):
            c = self.new_client()
            self.login(email, client=c)
            for path in ADMIN_PAGES + ["/admin/organizations/1"]:
                self.assertEqual(c.get(path).status_code, 403, (email, path))
            for path in ["/admin/terms/add", "/admin/users/1/active", "/admin/users/1/reset-mfa",
                         "/admin/organizations/1/review"]:
                r = self.post(path, {}, client=c, page="/account/settings")
                self.assertEqual(r.status_code, 403, (email, path))

    def test_admin_pages_open_for_a_verified_admin(self):
        self.admin_with_mfa()
        for path in ADMIN_PAGES:
            self.assertEqual(self.client.get(path).status_code, 200, path)


class OrganizationReview(AppTest):
    def setUp(self):
        super().setUp()
        self.signup_org(client=self.new_client())
        self.org_id = self.db("SELECT user_id AS u FROM organization_profiles")["u"]
        # Review notices are sent to the address only after it has been confirmed.
        self.exec("UPDATE users SET email_verified_at=created_at WHERE id=?", (self.org_id,))
        self.admin_with_mfa()
        self.outbox.clear()

    def review(self, decision, note=""):
        return self.post(f"/admin/organizations/{self.org_id}/review", {"decision": decision, "note": note},
                         page=f"/admin/organizations/{self.org_id}")

    def status(self):
        return self.db("SELECT * FROM organization_profiles")

    def test_pending_queue_lists_the_new_organization(self):
        self.assertIn("Test Pantry", self.text(self.client.get("/admin/")))
        self.assertIn("Test Pantry", self.text(self.client.get("/admin/organizations?status=pending")))
        self.assertNotIn("Test Pantry", self.text(self.client.get("/admin/organizations?status=approved")))

    def test_approve_records_who_and_when_and_emails_the_contact(self):
        self.review("approved", "Welcome aboard.")
        s = self.status()
        self.assertEqual(s["status"], "approved")
        self.assertIsNotNone(s["reviewed_at"])
        self.assertEqual(self.db("SELECT email FROM users WHERE id = ?", (s["reviewed_by"],))["email"], "admin@example.org")
        self.assertEqual(len(self.outbox), 1)
        self.assertEqual(self.outbox[0]["to"], "org@example.org")
        self.assertEqual(self.outbox[0]["subject"], "Your organization on Volunteer Connect")
        self.assertIn("Welcome aboard.", self.outbox[0]["body"])
        self.assertIsNotNone(self.db("SELECT 1 FROM audit_log WHERE action = 'org_approved'"))

    def test_sending_back_needs_a_note_and_emails_it(self):
        self.review("rejected", "")
        self.assertEqual(self.status()["status"], "pending")
        self.assertEqual(self.outbox, [])
        self.review("rejected", "Please add your city.")
        self.assertEqual(self.status()["status"], "rejected")
        self.assertIn("Please add your city.", self.outbox[0]["body"])

    def test_bad_decision_is_refused(self):
        self.assertEqual(self.review("banana").status_code, 400)
        self.assertEqual(self.status()["status"], "pending")

    def test_organization_sees_the_decision(self):
        c = self.new_client()
        self.login("org@example.org", client=c)
        self.review("rejected", "Please add your city.")
        self.assertIn("Please add your city.", self.text(c.get("/organization")))

    def test_search_treats_percent_literally(self):
        self.assertNotIn("Test Pantry", self.text(self.client.get("/admin/organizations?q=%25")))
        self.assertIn("Test Pantry", self.text(self.client.get("/admin/organizations?q=pantry")))


class CategoryManagement(AppTest):
    def setUp(self):
        super().setUp()
        self.admin_with_mfa()

    def add(self, kind, name, category=""):
        return self.post("/admin/terms/add", {"kind": kind, "name": name, "category": category},
                         page=f"/admin/terms?kind={kind}")

    def test_add_rename_hide(self):
        self.add("cause", "Disaster preparedness")
        tid = self.db("SELECT id FROM terms WHERE name = 'Disaster preparedness'")["id"]
        self.assertIn("Disaster preparedness", self.text(self.client.get("/admin/terms?kind=cause")))
        self.post(f"/admin/terms/{tid}", {"name": "Emergency preparedness", "is_active": "1"}, page="/admin/terms?kind=cause")
        self.assertEqual(self.db("SELECT name FROM terms WHERE id = ?", (tid,))["name"], "Emergency preparedness")
        self.post(f"/admin/terms/{tid}", {"name": "Emergency preparedness"}, page="/admin/terms?kind=cause")
        self.assertEqual(self.db("SELECT is_active AS a FROM terms WHERE id = ?", (tid,))["a"], 0)

    def test_duplicates_and_blanks_are_refused_with_a_message(self):
        before = self.db("SELECT COUNT(*) AS n FROM terms")["n"]
        self.add("cause", "Animal welfare")
        self.add("cause", "  ")
        self.add("skill", "Welding", "")
        self.assertEqual(self.db("SELECT COUNT(*) AS n FROM terms")["n"], before)
        self.add("skill", "Welding", "Hands-on")
        self.assertEqual(self.db("SELECT COUNT(*) AS n FROM terms")["n"], before + 1)

    def test_bad_kind_is_refused(self):
        self.assertEqual(self.add("nonsense", "X").status_code, 400)
        self.assertEqual(self.client.get("/admin/terms?kind=nonsense").status_code, 404)

    def test_starter_lists_are_not_duplicated_when_the_app_restarts(self):
        from app.db import init_db
        before = self.db("SELECT COUNT(*) AS n FROM terms")["n"]
        init_db(self.app.config["DATABASE"])
        self.assertEqual(self.db("SELECT COUNT(*) AS n FROM terms")["n"], before)
        self.exec("UPDATE terms SET name = 'Renamed' WHERE name = 'Mentoring'")
        init_db(self.app.config["DATABASE"])
        self.assertEqual(self.db("SELECT name FROM terms WHERE name = 'Renamed'")["name"], "Renamed")


class AccountManagement(AppTest):
    def setUp(self):
        super().setUp()
        self.admin_with_mfa()
        self.make_user("v@example.org", "volunteer", "Vera", "V")
        self.vid = self.db("SELECT id FROM users WHERE email = 'v@example.org'")["id"]

    def test_deactivating_signs_the_person_out(self):
        c = self.new_client()
        self.login("v@example.org", client=c)
        self.post(f"/admin/users/{self.vid}/active", {"active": "0"}, page="/admin/users")
        self.assertEqual(c.get("/volunteer").status_code, 302)
        self.post(f"/admin/users/{self.vid}/active", {"active": "1"}, page="/admin/users")
        self.assertEqual(self.login("v@example.org", client=self.new_client()).status_code, 302)

    def test_admin_cannot_deactivate_or_reset_themselves(self):
        me = self.db("SELECT id FROM users WHERE email = 'admin@example.org'")["id"]
        self.post(f"/admin/users/{me}/active", {"active": "0"}, page="/admin/users")
        self.post(f"/admin/users/{me}/reset-mfa", {}, page="/admin/users")
        row = self.db("SELECT is_active AS a, totp_confirmed_at AS t FROM users WHERE id = ?", (me,))
        self.assertEqual(row["a"], 1)
        self.assertIsNotNone(row["t"])

    def test_reset_mfa_for_another_admin_forces_new_setup(self):
        other = self.new_client()
        self.admin_with_mfa("second@example.org", client=other)
        sid = self.db("SELECT id FROM users WHERE email = 'second@example.org'")["id"]
        self.post(f"/admin/users/{sid}/reset-mfa", {}, page="/admin/users")
        self.assertIsNone(self.db("SELECT totp_confirmed_at AS t FROM users WHERE id = ?", (sid,))["t"])
        self.assertIsNone(self.db("SELECT 1 FROM backup_codes WHERE user_id = ?", (sid,)))
        self.assertEqual(other.get("/admin/").status_code, 302)   # old session ended
        c = self.new_client()
        self.login("second@example.org", client=c)
        self.assertTrue(c.get("/admin/").headers["Location"].endswith("/account/mfa/setup"))

    def test_search_filters_and_pages(self):
        page = self.text(self.client.get("/admin/users?q=vera"))
        self.assertIn("v@example.org", page)
        self.assertNotIn("admin@example.org", page)
        self.assertIn("admin@example.org", self.text(self.client.get("/admin/users?role=admin")))
        self.assertEqual(self.client.get("/admin/users?page=abc").status_code, 200)

    def test_invited_admin_sets_password_then_must_enrol(self):
        self.outbox.clear()
        r = self.post("/admin/users/new-admin", {"first_name": "New", "last_name": "Admin", "email": "new@example.org"},
                      page="/admin/users/new-admin")
        self.assertEqual(r.status_code, 302)
        mail = self.outbox[0]
        self.assertEqual(mail["to"], "new@example.org")
        link = [w for w in mail["body"].split() if "/account/reset/" in w][0]
        path = "/account/reset/" + link.split("/account/reset/")[1]
        c = self.new_client()
        self.post(path, {"password": "fresh walnut river clock"}, client=c, page=path)
        self.login("new@example.org", "fresh walnut river clock", client=c)
        self.assertTrue(c.get("/admin/").headers["Location"].endswith("/account/mfa/setup"))
        dup = self.post("/admin/users/new-admin", {"first_name": "N", "last_name": "A", "email": "NEW@example.org"},
                        page="/admin/users/new-admin")
        self.assertEqual(dup.status_code, 400)
