from app.db import audit, q, q1
from app.textcheck import contact_free_message, find_contact
from .helpers import AppTest


REFUSED_TEXTS = [
    "Call me at 252-555-0147",
    "(252) 555 0147",
    "252.555.0147",
    "+1 252 555 0147",
    "2525550147",
    "555-0147",
    "Write to jo@example.org",
    "jo (at) example (dot) org",
    "jo[at]example.org",
    "mailto:jo@example.org",
    "Visit www.example.org",
    "https://example.org/help",
    "example.org",
    "Follow @pittcares",
]
ALLOWED_TEXTS = [
    "Saturdays 9-12; bring gloves",
    "Ages 18 and up, from 2026-11-08 to 2026-12-20",
    "Room 204 in the annex, 5:30-8:30 pm",
    "Pitt County 27858",
    "e.g. cooking, i.e. kitchen help, St. Louis Street",
    "I can lift 50 pounds. Open 24/7, $25 fee.",
    "Ask the volunteer coordinator after you connect",
]
TEXT_FIELDS = ("Credentials note", "Availability note", "Title", "Description", "Mission")


class ContactTextChecks(AppTest):
    def test_TC_SEC_27_contact_details_are_detected_for_all_public_text_fields(self):
        for label in TEXT_FIELDS:
            for value in REFUSED_TEXTS:
                with self.subTest(field=label, value=value):
                    message = contact_free_message(value, label)
                    self.assertIsNotNone(message)
                    self.assertIn(f"out of {label}.", message)
                    self.assertIn("Contact details are shared only after you connect.", message)

    def test_TC_SEC_28_allowed_examples_remain_unchanged(self):
        for label in TEXT_FIELDS:
            for value in ALLOWED_TEXTS:
                with self.subTest(field=label, value=value):
                    self.assertEqual(contact_free_message(value, label), None)

    def test_TC_SEC_29_normalization_detects_obfuscated_contact_details(self):
        obfuscated = [
            "Call ２５２－５５５－０１４７",
            "Write to jo@\u200bexample.org",
            "jo (AT) example (DOT) org",
            "jo{at}example{dot}org",
        ]
        for label in TEXT_FIELDS:
            for value in obfuscated:
                with self.subTest(field=label, value=value):
                    self.assertTrue(find_contact(value))
                    self.assertIsNotNone(contact_free_message(value, label))

    def test_contact_message_joins_multiple_kinds_in_spec_order(self):
        self.assertEqual(
            contact_free_message("Text 2525550147 or write jo@example.org", "Mission"),
            "Please take the email address and phone number out of Mission. "
            "Contact details are shared only after you connect.",
        )
        self.assertEqual(find_contact("Text 2525550147 or write jo@example.org"), ["email", "phone"])

    def test_TC_SEC_35_audit_rejects_contact_details_in_test_and_replaces_them_outside_test_mode(self):
        with self.app.app_context():
            before = q1("SELECT COUNT(*) AS n FROM audit_log")["n"]
            with self.assertRaises(ValueError):
                audit("test_action", 1, "user:1", "jo@example.org")
            self.assertEqual(q1("SELECT COUNT(*) AS n FROM audit_log")["n"], before)
            self.app.testing = False
            audit("test_action", 1, "user:1", "Call 555-0147")
            saved = q1("SELECT detail FROM audit_log WHERE action='test_action'")["detail"]
            self.assertEqual(saved, "Detail removed: looked like contact information.")


class PickListRework(AppTest):
    def setUp(self):
        super().setUp()
        self.admin_with_mfa()

    def post_term(self, kind, name, description="", category=""):
        return self.post("/admin/terms/add", {
            "kind": kind, "name": name, "description": description, "category": category,
        }, page=f"/admin/terms?kind={kind}")

    def test_TC_ADM_38_add_description_category_and_refuse_duplicate(self):
        self.post_term("skill", "Community translation", "Translate community materials.", "Languages")
        term = self.db("SELECT * FROM terms WHERE name='Community translation'")
        self.assertEqual(term["description"], "Translate community materials.")
        self.assertEqual(term["category"], "Languages")
        self.assertIn("Community translation", self.text(self.client.get("/admin/terms?kind=skill")))
        before = self.db("SELECT COUNT(*) AS n FROM terms WHERE kind='skill'")["n"]
        self.post_term("skill", "Community translation", "Duplicate.", "Languages")
        self.assertEqual(self.db("SELECT COUNT(*) AS n FROM terms WHERE kind='skill'")["n"], before)
        row = self.db("SELECT detail,target FROM audit_log WHERE action='term_added' ORDER BY id DESC LIMIT 1")
        self.assertEqual(row["target"], f"skill:{term['id']}")
        self.assertEqual(row["detail"], "name, description, category")

    def test_TC_ADM_39_last_active_item_stays_on_and_changes_are_logged(self):
        term = self.db("SELECT id FROM terms WHERE kind='cause' ORDER BY sort,id LIMIT 1")
        self.exec("UPDATE terms SET is_active=0 WHERE kind='cause' AND id != ?", (term["id"],))
        self.exec("UPDATE terms SET is_active=1 WHERE id=?", (term["id"],))
        before = self.db("SELECT COUNT(*) AS n FROM audit_log")['n']
        self.post(f"/admin/terms/{term['id']}", {
            "name": "Hunger and food security", "description": "Updated description.", "is_active": "1",
        }, page="/admin/terms?kind=cause")
        changed = self.db("SELECT description,is_active FROM terms WHERE id=?", (term["id"],))
        self.assertEqual(changed["description"], "Updated description.")
        self.assertEqual(changed["is_active"], 1)
        self.assertEqual(self.db("SELECT COUNT(*) AS n FROM audit_log")['n'], before + 1)
        log = self.db("SELECT target,detail FROM audit_log ORDER BY id DESC LIMIT 1")
        self.assertEqual(log["target"], f"cause:{term['id']}")
        self.assertEqual(log["detail"], "description")

        self.post(f"/admin/terms/{term['id']}", {
            "name": "Hunger and food security", "description": "Updated description.",
        }, page="/admin/terms?kind=cause")
        self.assertEqual(self.db("SELECT is_active FROM terms WHERE id=?", (term["id"],))["is_active"], 1)
        self.assertEqual(self.db("SELECT COUNT(*) AS n FROM audit_log")['n'], before + 1)
        self.assertIn("At least one item must stay on.", self.text(self.client.get("/admin/terms?kind=cause")))

    def test_pick_lists_can_be_reordered_with_buttons_and_field_names_only_in_audit(self):
        self.post_term("role", "New role", "A role description.")
        added = self.db("SELECT id,name,sort FROM terms WHERE name='New role'")
        before_ids = [row["id"] for row in self._role_rows()]
        old_index = before_ids.index(added["id"])
        self.post(f"/admin/terms/{added['id']}/up", {}, page="/admin/terms?kind=role")
        ordered = [row["id"] for row in self._role_rows()]
        self.assertEqual(ordered[old_index - 1], added["id"])
        self.assertEqual(ordered[old_index], before_ids[old_index - 1])
        log = self.db("SELECT target,detail FROM audit_log WHERE action='term_updated' ORDER BY id DESC LIMIT 1")
        self.assertEqual(log["target"], f"role:{added['id']}")
        self.assertEqual(log["detail"], "sort")

    def _role_rows(self):
        with self.app.app_context():
            return q("SELECT id FROM terms WHERE kind='role' ORDER BY sort,id")

    def test_starter_lists_have_specified_counts_and_skill_groups(self):
        self.assertEqual(self.db("SELECT COUNT(*) AS n FROM terms WHERE kind='cause'")["n"], 13)
        self.assertEqual(self.db("SELECT COUNT(*) AS n FROM terms WHERE kind='role'")["n"], 7)
        self.assertEqual(self.db("SELECT COUNT(*) AS n FROM terms WHERE kind='skill'")["n"], 35)
        page = self.text(self.client.get("/admin/terms?kind=skill"))
        for category in ("Professional", "Credentials", "Languages", "Physical", "Hands-on"):
            self.assertIn(category, page)
        with self.app.app_context():
            categories = {r["category"] for r in q("SELECT DISTINCT category FROM terms WHERE kind='skill'")}
        self.assertEqual(categories, {"Professional", "Credentials", "Languages", "Physical", "Hands-on"})


class ExistingContactTextInputs(AppTest):
    def test_existing_organization_mission_save_refuses_contact_details_and_keeps_text(self):
        self.make_user("org@example.org", "organization", "Olive", "Organizer")
        self.login("org@example.org")
        cause_id = self.db("SELECT id FROM terms WHERE kind='cause' AND is_active=1 ORDER BY sort LIMIT 1")["id"]
        response = self.post("/organization/profile", {
            "name": "Test Pantry", "mission": "Write to jo@example.org", "city": "Greenville",
            "zip_code": "00001", "contact_name": "Olive Organizer", "contact_email": "org@example.org",
            "contact_phone": "2525550100", "website": "", "pick": str(cause_id),
        }, page="/organization/profile")
        self.assertEqual(response.status_code, 400)
        self.assertIn("Please take the email address out of Mission.", self.text(response))
        self.assertEqual(self.db("SELECT mission FROM organization_profiles")['mission'], "")

    def test_existing_volunteer_credentials_note_save_refuses_phone(self):
        self.make_user("vol@example.org", "volunteer", "Vera", "Volunteer")
        self.login("vol@example.org")
        response = self.post("/volunteer/profile/can", {
            "credentials_note": "Call me at 252-555-0147",
        }, page="/volunteer/profile/can")
        self.assertEqual(response.status_code, 400)
        self.assertIn("Please take the phone number out of Credentials note.", self.text(response))
        self.assertEqual(self.db("SELECT credentials_note FROM volunteer_profiles")['credentials_note'], "")

    def test_existing_volunteer_availability_note_save_refuses_link(self):
        self.make_user("vol@example.org", "volunteer", "Vera", "Volunteer")
        self.login("vol@example.org")
        response = self.post("/volunteer/profile/when", {
            "days": "sat", "times": "morning", "commitments": "one_time",
            "seasonality": "year_round", "format": "either", "travel_miles": "25",
            "city": "Greenville", "zip_code": "00001", "availability_note": "Visit www.example.org",
        }, page="/volunteer/profile/when")
        self.assertEqual(response.status_code, 400)
        self.assertIn("Please take the web link out of Availability note.", self.text(response))
        self.assertEqual(self.db("SELECT availability_note FROM volunteer_profiles")['availability_note'], "")

