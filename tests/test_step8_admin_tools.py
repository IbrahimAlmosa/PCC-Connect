from .helpers import AppTest
from app.db import get_db


class AdministratorToolsTests(AppTest):
    def setUp(self):
        super().setUp()
        self.admin_with_mfa()

    def test_reports_validate_period_and_render_metrics(self):
        self.make_user("report-vol@example.org", "volunteer")
        ok = self.client.get("/admin/reports?type=volunteers")
        self.assertEqual(ok.status_code, 200)
        self.assertIn(b"Registered By End", ok.data)
        bad = self.client.get("/admin/reports?type=volunteers&start=2026-11-20&end=2026-11-01")
        self.assertEqual(bad.status_code, 400)
        self.assertNotIn(b"Registered By End", bad.data)

    def test_export_uses_exact_columns_and_neutralizes_formulas(self):
        uid = self.make_user("csv@example.org", "volunteer", first="=HYPERLINK(\"x\")")
        page = self.client.get("/admin/export/volunteers")
        response = self.post("/admin/export/volunteers", client=self.client, page="/admin/export/volunteers")
        self.assertEqual(page.status_code, 200)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"First name,Last name,Email,Phone,City,Causes,Role types,Skills,Availability summary,Sign-up date,Status", response.data)
        self.assertIn(b"'=HYPERLINK", response.data)
        self.assertEqual(self.client.get("/admin/export/volunteers?columns=birth_date").status_code, 400)

    def test_moderation_records_reason_and_sends_notice(self):
        uid = self.make_user("moderate@example.org", "volunteer", first="Morgan")
        result = self.post(f"/admin/moderation/volunteer/{uid}/remove", {"reason": "Profile needs review."},
                           page="/admin/moderation")
        self.assertEqual(result.status_code, 302)
        with self.app.app_context():
            row = get_db().execute("SELECT is_hidden FROM volunteer_profiles WHERE user_id=?", (uid,)).fetchone()
            action = get_db().execute("SELECT reason FROM moderation_actions WHERE target_id=?", (uid,)).fetchone()
            notice = get_db().execute("SELECT type,channel FROM notifications WHERE user_id=? ORDER BY id LIMIT 1", (uid,)).fetchone()
        self.assertEqual(row["is_hidden"], 1)
        self.assertEqual(action["reason"], "Profile needs review.")
        self.assertEqual((notice["type"], notice["channel"]), ("admin_action", "in_app"))

    def test_site_details_reject_invalid_phone_and_save_valid(self):
        bad = self.post("/admin/site", {"pcc_phone": "123", "pcc_email": "team@example.org", "product_name": "Volunteer Network"}, page="/admin/site")
        self.assertEqual(bad.status_code, 400)
        good = self.post("/admin/site", {"pcc_phone": "252-555-0123", "pcc_email": "team@example.org", "product_name": "Volunteer Network"}, page="/admin/site")
        self.assertEqual(good.status_code, 302)
