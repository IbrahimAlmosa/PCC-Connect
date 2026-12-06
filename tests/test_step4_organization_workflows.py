from datetime import date, datetime, timedelta
from html import unescape
import re

from .helpers import AppTest, PASSWORD


class OrganizationRegistrationAndProfileStep4(AppTest):
    def cause_labels(self, response):
        return [unescape(label) for label in re.findall(
            r'<label for="pick-\d+">([^<]*)</label>', self.text(response))]

    def test_TC_ORG_01_registration_shows_active_cause_labels(self):
        self.exec("UPDATE terms SET name='Neighbors & community' WHERE kind='cause' AND sort=0")
        self.exec("UPDATE terms SET is_active=0 WHERE kind='cause' AND sort=1")
        with self.app.app_context():
            from app.db import q
            expected = [row["name"] for row in q(
                "SELECT name FROM terms WHERE kind='cause' AND is_active=1 ORDER BY sort,name")]
        response = self.client.get("/account/signup/organization")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.cause_labels(response), expected)

    def test_TC_ORG_01_validation_keeps_cause_labels_and_selection(self):
        response = self.signup_org(mission="")
        self.assertEqual(response.status_code, 400)
        with self.app.app_context():
            from app.db import q
            causes = q("SELECT id,name FROM terms WHERE kind='cause' AND is_active=1 ORDER BY sort,name")
        self.assertEqual(self.cause_labels(response), [row["name"] for row in causes])
        self.assertRegex(self.text(response),
                         rf'name="pick" value="{causes[0]["id"]}"\s+checked')
        self.assertIn('value="Test Pantry"', self.text(response))

    def test_registration_saves_profile_causes_and_name_key(self):
        response = self.signup_org()
        self.assertEqual(response.status_code, 302)
        org = self.db("SELECT * FROM organization_profiles")
        self.assertEqual((org["status"], org["mission"], org["city"], org["zip_code"]),
                         ("pending", "Helping local neighbors.", "Greenville", "00001"))
        self.assertEqual(org["name_key"], "testpantry")
        self.assertEqual(self.db("SELECT COUNT(*) AS n FROM profile_terms")['n'], 1)
        self.assertIn("Check your email", self.text(self.client.get("/account/check-email")))

    def test_duplicate_name_and_zip_is_refused_even_with_different_email(self):
        self.signup_org()
        second = self.new_client()
        response = self.signup_org(client=second, email="second@example.org", org_name="  TEST-PANTRY ")
        self.assertEqual(response.status_code, 400)
        self.assertIn("already registered", self.text(response))
        self.assertEqual(self.db("SELECT COUNT(*) AS n FROM users WHERE role='organization'")['n'], 1)

    def test_registration_rejects_unknown_zip_and_contact_in_mission(self):
        response = self.signup_org(zip_code="99999", email="unknown@example.org")
        self.assertEqual(response.status_code, 400)
        self.assertIn("couldn’t find that ZIP code", self.text(response))
        response = self.signup_org(mission="Email us at hello@example.org", email="mission@example.org")
        self.assertEqual(response.status_code, 400)
        self.assertIn("email address", self.text(response))
        self.assertEqual(self.db("SELECT COUNT(*) AS n FROM users WHERE role='organization'")['n'], 0)

    def test_profile_private_signin_email_and_deletion_request(self):
        self.signup_org()
        page = self.text(self.client.get("/organization/profile"))
        self.assertIn("To change your sign-in email, call PCC", page)
        self.assertNotIn('name="email"', page)
        wrong = self.post("/organization/delete", {"password": "wrong", "confirm": "1"}, page="/organization/delete")
        self.assertEqual(wrong.status_code, 400)
        self.assertIsNone(self.db("SELECT deletion_requested_at FROM organization_profiles")['deletion_requested_at'])
        good = self.post("/organization/delete", {"password": PASSWORD, "confirm": "1"}, page="/organization/delete")
        self.assertEqual(good.status_code, 302)
        self.assertIsNotNone(self.db("SELECT deletion_requested_at FROM organization_profiles")['deletion_requested_at'])
        self.post("/organization/delete/cancel", page="/organization")
        self.assertIsNone(self.db("SELECT deletion_requested_at FROM organization_profiles")['deletion_requested_at'])

    def test_rejected_organization_can_resubmit(self):
        self.signup_org()
        self.exec("UPDATE organization_profiles SET status='rejected',review_note='Please add detail.'")
        page = self.text(self.client.get("/organization"))
        self.assertIn("PCC could not approve your organization", page)
        self.assertIn("Please add detail.", page)
        self.post("/organization/resubmit", page="/organization")
        self.assertEqual(self.db("SELECT status AS s FROM organization_profiles")['s'], "pending")


class OrganizationOpportunityStep4(AppTest):
    def setUp(self):
        super().setUp()
        self.signup_org()
        self.exec("UPDATE organization_profiles SET status='approved'")

    def form(self, **overrides):
        role = self.db("SELECT id FROM terms WHERE kind='role' AND is_active=1 ORDER BY sort LIMIT 1")['id']
        day = date.today() + timedelta(days=5)
        start = datetime.combine(day, datetime.min.time()).replace(hour=9)
        end = start + timedelta(hours=2)
        data = {
            "title": "Saturday Pantry Shift", "description": "Sort and pack food for neighbors.",
            "role_term_id": str(role), "commitment": "one_time", "start_at": start.strftime("%Y-%m-%dT%H:%M"),
            "end_at": end.strftime("%Y-%m-%dT%H:%M"), "recurrence": "none", "work_mode": "on_site",
            "city": "Greenville", "zip_code": "00001", "street_address": "123 Sample Street",
            "share_address": "1", "spots": "2", "min_age": "18", "background_check": "1",
            "expires_on": (day + timedelta(days=10)).isoformat(), "submit_key": "test-submit-once",
        }
        data.update(overrides)
        return data

    def create_opportunity(self, **overrides):
        response = self.post("/organization/opportunities/new", self.form(**overrides),
                             page="/organization/opportunities/new")
        return response

    def test_publish_is_idempotent_and_records_terms(self):
        skill = self.db("SELECT id FROM terms WHERE kind='skill' AND is_active=1 ORDER BY sort LIMIT 1")['id']
        data = self.form(**{f"skill_{skill}": "required"})
        response = self.post("/organization/opportunities/new", data, page="/organization/opportunities/new")
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.db("SELECT COUNT(*) AS n FROM opportunities")['n'], 1)
        row = self.db("SELECT * FROM opportunities")
        self.assertEqual(row['status'], "active")
        self.assertEqual(self.db("SELECT is_required FROM opportunity_terms")['is_required'], 1)
        replay = self.post("/organization/opportunities/new", data, page="/organization/opportunities/new")
        self.assertEqual(replay.status_code, 302)
        self.assertEqual(self.db("SELECT COUNT(*) AS n FROM opportunities")['n'], 1)

    def test_form_refuses_bad_title_description_dates_age_spots_and_zip(self):
        for changes, field_text in [({"title": "Call 252-555-0147"}, "phone number"),
                                    ({"description": "Visit www.example.org"}, "web link"),
                                    ({"end_at": "2020-01-01T09:00"}, "past"),
                                    ({"min_age": "17"}, "18 to 99"),
                                    ({"spots": "0"}, "1 and 999"),
                                    ({"zip_code": "99999"}, "couldn’t find that ZIP code")]:
            with self.subTest(changes=changes):
                data = self.form(**changes)
                data["submit_key"] = "bad-" + str(len(changes)) + field_text
                response = self.post("/organization/opportunities/new", data, page="/organization/opportunities/new")
                self.assertEqual(response.status_code, 400)
                self.assertIn(field_text.lower(), self.text(response).lower())
        self.assertEqual(self.db("SELECT COUNT(*) AS n FROM opportunities")['n'], 0)

    def test_remote_can_omit_zip_and_required_items_are_saved(self):
        skill = self.db("SELECT id FROM terms WHERE kind='skill' AND is_active=1 ORDER BY sort LIMIT 1")['id']
        data = self.form(work_mode="remote", zip_code="", **{f"skill_{skill}": "required"})
        response = self.post("/organization/opportunities/new", data, page="/organization/opportunities/new")
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.db("SELECT zip_code FROM opportunities")['zip_code'], "")
        self.assertEqual(self.db("SELECT is_required FROM opportunity_terms")['is_required'], 1)

    def test_status_transitions_and_copy_as_new(self):
        self.assertEqual(self.create_opportunity().status_code, 302)
        opp_id = self.db("SELECT id FROM opportunities")['id']
        for action, expected in [("pause", "paused"), ("resume", "active"), ("filled", "filled"), ("reopen", "active")]:
            response = self.post(f"/organization/opportunities/{opp_id}/{action}", page="/organization/opportunities")
            self.assertEqual(response.status_code, 302)
            self.assertEqual(self.db("SELECT status FROM opportunities WHERE id=?", (opp_id,))["status"], expected)
        copy_page = self.text(self.client.get(f"/organization/opportunities/{opp_id}/copy"))
        self.assertIn("The date and times are blank", copy_page)
        self.assertIn('id="start_at" name="start_at" type="datetime-local" value=""', copy_page)

    def test_wrong_owner_is_refused_and_delete_hides_the_opportunity(self):
        self.assertEqual(self.create_opportunity().status_code, 302)
        opp_id = self.db("SELECT id FROM opportunities")['id']
        other_id = self.make_user("other-org@example.org", "organization", "Other", "Org")
        self.exec("UPDATE organization_profiles SET name='Other Org',status='approved' WHERE user_id=?", (other_id,))
        self.assertEqual(self.client.get(f"/organization/opportunities/{opp_id}/copy").status_code, 200)
        other_client = self.new_client()
        self.login("other-org@example.org", client=other_client)
        self.assertEqual(other_client.get(f"/organization/opportunities/{opp_id}/copy").status_code, 403)
        confirm = self.client.get(f"/organization/opportunities/{opp_id}/delete")
        self.assertIn("This hides the opportunity everywhere", self.text(confirm))
        response = self.post(f"/organization/opportunities/{opp_id}/delete", {"confirm": "1"},
                             page=f"/organization/opportunities/{opp_id}/delete")
        self.assertEqual(response.status_code, 302)
        self.assertIsNotNone(self.db("SELECT deleted_at FROM opportunities WHERE id=?", (opp_id,))["deleted_at"])

    def test_unapproved_post_address_returns_to_waiting_page(self):
        self.exec("UPDATE organization_profiles SET status='pending'")
        response = self.client.get("/organization/opportunities/new")
        self.assertEqual(response.status_code, 302)
        waiting = self.client.get(response.headers["Location"])
        self.assertIn("You can post once PCC approves your organization", self.text(waiting))
