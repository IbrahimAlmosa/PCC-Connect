import json
from datetime import datetime, timedelta

from .helpers import AppTest


class ConnectionWorkflowTests(AppTest):
    def setUp(self):
        super().setUp()
        self.org_id = self.make_user("org@example.org", "organization", "Olive", "Organizer")
        self.volunteer_id = self.make_user("vera@example.org", "volunteer", "Vera", "Volunteer")
        self.other_volunteer_id = self.make_user("other@example.org", "volunteer", "Otto", "Other")
        now = datetime.now().replace(microsecond=0)
        future = now + timedelta(days=14)
        end = future + timedelta(hours=2)
        with self.app.app_context():
            from app.db import get_db, iso, q1
            db = get_db()
            db.execute("UPDATE organization_profiles SET name='Test Pantry',mission='Helping neighbors',city='Greenville',"
                       "zip_code='00001',contact_name='Olive Organizer',contact_email='org@example.org',"
                       "contact_phone='252-555-0100',website='https://example.org',status='approved' WHERE user_id=?",
                       (self.org_id,))
            db.execute("UPDATE volunteer_profiles SET phone='252-555-0130',city='Greenville',zip_code='00001',"
                       "birth_date=?,days=?,times=?,commitments=?,seasonality='year_round',format='remote',"
                       "travel_miles=25,background_check_consent=0 WHERE user_id=?",
                       (self.adult_dob(), json.dumps(["mon", "tue", "wed", "thu", "fri", "sat", "sun"]),
                        json.dumps(["morning", "afternoon", "evening"]), json.dumps(["one_time"]), self.volunteer_id))
            db.execute("UPDATE volunteer_profiles SET phone='252-555-0199',city='Greenville',zip_code='00001',"
                       "birth_date=?,days=?,times=?,commitments=?,seasonality='year_round',format='remote',"
                       "travel_miles=25,background_check_consent=0 WHERE user_id=?",
                       (self.adult_dob(), json.dumps(["mon", "tue", "wed", "thu", "fri", "sat", "sun"]),
                        json.dumps(["morning", "afternoon", "evening"]), json.dumps(["one_time"]), self.other_volunteer_id))
            role = q1("SELECT id FROM terms WHERE kind='role' AND name='Event support' AND is_active=1")["id"]
            cur = db.execute("INSERT INTO opportunities(organization_id,created_by,role_term_id,title,description,commitment,"
                             "start_at,end_at,city,zip_code,work_mode,spots,min_age,background_check,status,created_at,updated_at) "
                             "VALUES(?,?,?,'Remote pantry help','Pack pantry boxes.','one_time',?,?, 'Greenville','00001',"
                             "'remote',2,18,0,'active',?,?)",
                             (self.org_id, self.org_id, role, future.isoformat(), end.isoformat(), iso(), iso()))
            self.opportunity_id = cur.lastrowid
            db.execute("UPDATE opportunities SET street_address='42 Pantry Lane',share_address=0 WHERE id=?",
                       (self.opportunity_id,))
            db.commit()
        self.login("vera@example.org")
        self.org_client = self.new_client()
        self.login("org@example.org", client=self.org_client)

    def _org_action(self, action="interest", volunteer_id=None, opportunity_id=None):
        return self.post(f"/organization/review/{opportunity_id or self.opportunity_id}/"
                         f"{volunteer_id or self.volunteer_id}/{action}", client=self.org_client,
                         page="/organization/review")

    def _volunteer_interest(self, volunteer_id=None, opportunity_id=None):
        return self.post(f"/volunteer/opportunities/{opportunity_id or self.opportunity_id}/interest",
                         client=self.client, page="/volunteer/discover")

    def _connection(self):
        return self.db("SELECT id FROM interests WHERE volunteer_id=? AND opportunity_id=?",
                       (self.volunteer_id, self.opportunity_id))

    def test_TC_CON_01_volunteer_then_organization_creates_one_connection(self):
        first = self._volunteer_interest()
        self.assertEqual(first.status_code, 302)
        interest = self._connection()
        self.assertEqual(self.db("SELECT decision_status FROM interests WHERE id=?", (interest["id"],))["decision_status"], "pending")
        self.assertEqual(self.db("SELECT COUNT(*) AS n FROM connections")["n"], 0)
        self._org_action("interest")
        self.assertEqual(self.db("SELECT decision_status FROM interests WHERE id=?", (interest["id"],))["decision_status"], "accepted")
        self.assertEqual(self.db("SELECT COUNT(*) AS n FROM connections")["n"], 1)
        self._org_action("interest")
        self.assertEqual(self.db("SELECT COUNT(*) AS n FROM connections")["n"], 1)

    def test_TC_CON_02_organization_then_volunteer_creates_connection(self):
        self._org_action("interest")
        interest = self._connection()
        self.assertEqual(self.db("SELECT initiated_by FROM interests WHERE id=?", (interest["id"],))["initiated_by"], "organization")
        self.assertEqual(self.db("SELECT COUNT(*) AS n FROM connections")["n"], 0)
        self._volunteer_interest()
        self.assertEqual(self.db("SELECT decision_status FROM interests WHERE id=?", (interest["id"],))["decision_status"], "accepted")
        self.assertEqual(self.db("SELECT COUNT(*) AS n FROM connections")["n"], 1)

    def test_TC_CON_04_paused_opportunity_cannot_complete_interest(self):
        self._volunteer_interest()
        self.exec("UPDATE opportunities SET status='paused' WHERE id=?", (self.opportunity_id,))
        response = self._org_action("accept")
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.db("SELECT decision_status FROM interests")["decision_status"], "pending")
        self.assertEqual(self.db("SELECT COUNT(*) AS n FROM connections")["n"], 0)

    def test_TC_CON_09_contact_details_stay_private_until_connection(self):
        self._volunteer_interest()
        interest = self._connection()
        volunteer_page = self.text(self.client.get(f"/volunteer/connections/{interest['id']}"))
        self.assertIn("Contact details appear here once the organization accepts.", volunteer_page)
        self.assertNotIn("org@example.org", volunteer_page)
        review = self.text(self.org_client.get(f"/organization/review?opportunity={self.opportunity_id}"))
        self.assertNotIn("vera@example.org", review)
        self.assertNotIn("252-555-0130", review)

    def test_TC_CON_10_and_TC_CON_12_connection_contact_is_withdrawn(self):
        self._volunteer_interest()
        self._org_action("accept")
        interest = self._connection()
        detail = self.text(self.client.get(f"/volunteer/connections/{interest['id']}"))
        self.assertIn("org@example.org", detail)
        self.assertIn("252-555-0100", detail)
        self.assertNotIn("42 Pantry Lane", detail)
        self.exec("UPDATE opportunities SET share_address=1 WHERE id=?", (self.opportunity_id,))
        shared_detail = self.text(self.client.get(f"/volunteer/connections/{interest['id']}"))
        self.assertIn("42 Pantry Lane", shared_detail)
        organization_detail = self.text(self.org_client.get(f"/organization/connections/{interest['id']}"))
        self.assertIn("vera@example.org", organization_detail)
        self.assertIn("252-555-0130", organization_detail)
        self.post(f"/volunteer/connections/{interest['id']}/withdraw", client=self.client,
                  page=f"/volunteer/connections/{interest['id']}/withdraw")
        ended_volunteer = self.text(self.client.get(f"/volunteer/connections/{interest['id']}"))
        ended_org = self.text(self.org_client.get(f"/organization/connections/{interest['id']}"))
        self.assertNotIn("org@example.org", ended_volunteer)
        self.assertNotIn("vera@example.org", ended_org)
        self.assertEqual(self.db("SELECT status FROM connections WHERE interest_id=?", (interest["id"],))["status"], "ended")

    def test_TC_CON_05_only_one_pending_interest_gets_the_last_spot(self):
        self.exec("UPDATE opportunities SET spots=1 WHERE id=?", (self.opportunity_id,))
        self._volunteer_interest()
        other = self.new_client()
        self.login("other@example.org", client=other)
        self.post(f"/volunteer/opportunities/{self.opportunity_id}/interest", client=other,
                  page="/volunteer/discover")
        first = self._connection()
        self._org_action("accept", volunteer_id=self.volunteer_id)
        refused = self.post(f"/organization/review/{self.opportunity_id}/{self.other_volunteer_id}/accept",
                            client=self.org_client, page="/organization/review", follow_redirects=True)
        self.assertIn("All spots are taken.", self.text(refused))
        self.assertEqual(self.db("SELECT COUNT(*) AS n FROM connections")["n"], 1)
        self.assertEqual(self.db("SELECT decision_status FROM interests WHERE volunteer_id=?",
                                 (self.other_volunteer_id,))["decision_status"], "pending")
        self.assertEqual(self.db("SELECT COUNT(*) AS n FROM connections WHERE interest_id=?", (first["id"],))["n"], 1)

    def test_TC_CON_06_connection_write_failure_rolls_back(self):
        import unittest.mock as mock
        self._volunteer_interest()
        with mock.patch("app.connections._create_connection", side_effect=RuntimeError("write failed")):
            with self.assertRaises(RuntimeError):
                self._org_action("accept")
        self.assertEqual(self.db("SELECT decision_status FROM interests")["decision_status"], "pending")
        self.assertEqual(self.db("SELECT COUNT(*) AS n FROM connections")["n"], 0)

    def test_TC_CON_08_unconfirmed_volunteer_cannot_express_interest(self):
        self.exec("UPDATE users SET email_verified_at=NULL WHERE id=?", (self.volunteer_id,))
        response = self._volunteer_interest()
        self.assertEqual(self.db("SELECT COUNT(*) AS n FROM interests")["n"], 0)
        follow = self.client.get(response.headers["Location"])
        self.assertIn("Confirm your email first.", self.text(follow))

    def test_TC_CON_11_other_accounts_cannot_open_connection(self):
        self._volunteer_interest()
        self._org_action("accept")
        interest = self._connection()
        other = self.new_client()
        self.login("other@example.org", client=other)
        self.assertEqual(other.get(f"/volunteer/connections/{interest['id']}").status_code, 403)
        self.assertEqual(other.get(f"/organization/connections/{interest['id']}").status_code, 403)

    def test_TC_ORG_34_volunteer_can_decline_organization_interest(self):
        self._org_action("interest")
        self.post(f"/volunteer/opportunities/{self.opportunity_id}/not-for-me", client=self.client,
                  page="/volunteer/discover")
        row = self.db("SELECT initiated_by,response,decision_status FROM interests")
        self.assertEqual((row["initiated_by"], row["response"], row["decision_status"]),
                         ("organization", "interested", "declined"))
        self.assertEqual(self.db("SELECT COUNT(*) AS n FROM connections")["n"], 0)
