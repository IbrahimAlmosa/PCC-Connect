import io
import json
import os

from PIL import Image

from .helpers import PASSWORD, AppTest


def term_ids(test, kind, count=2, category=None):
    sql = "SELECT id FROM terms WHERE kind = ? AND is_active = 1"
    args = [kind]
    if category:
        sql += " AND category = ?"
        args.append(category)
    with test.app.app_context():
        from app.db import q
        return [r["id"] for r in q(sql + " ORDER BY sort LIMIT ?", args + [count])]


class VolunteerProfile(AppTest):
    def setUp(self):
        super().setUp()
        user_id = self.make_user("v@example.org", "volunteer", "Vera", "Volunteer")
        self.exec("UPDATE volunteer_profiles SET birth_date = ? WHERE user_id = ?",
                  (self.adult_dob(), user_id))
        self.login("v@example.org")

    def step(self, name, data):
        return self.post(f"/volunteer/profile/{name}", data, page=f"/volunteer/profile/{name}")

    def test_seeded_lists_match_the_customer_requirements(self):
        roles = [r for r in self.client.get("/volunteer/profile/willing").get_data(as_text=True).split("<label") if "choice-desc" in r]
        self.assertEqual(len(roles), 7)
        with self.app.app_context():
            from app.db import q
            names = {r["name"] for r in q("SELECT name FROM terms WHERE kind = 'role'")}
        for expected in ["Board or committee service", "Event support", "Marketing or design help",
                         "Professional or pro bono expertise", "Hands-on labor", "Mentoring", "Administrative support"]:
            self.assertIn(expected, names)

    def test_four_steps_make_a_ready_profile(self):
        self.assertIn("To do", self.text(self.client.get("/volunteer")))
        causes, roles = term_ids(self, "cause"), term_ids(self, "role")
        self.assertEqual(self.step("like", {"pick": causes}).status_code, 302)
        self.assertEqual(self.step("willing", {"pick": roles}).status_code, 302)
        skills = term_ids(self, "skill", 3)
        self.assertEqual(self.step("can", {"pick": skills, "credentials_note": "Notary"}).status_code, 302)
        r = self.step("when", {"days": ["sat", "sun"], "times": ["morning"], "commitments": ["one_time"],
                               "seasonality": "year_round", "format": "in_person", "travel_miles": "10",
                               "city": "Greenville", "zip_code": "00001", "availability_note": "Not Easter"})
        self.assertEqual(r.status_code, 302)
        page = self.text(self.client.get("/volunteer"))
        self.assertIn("Find opportunities", page)
        self.assertIn("Your profile", page)
        profile_page = self.text(self.client.get("/volunteer/profile"))
        self.assertIn("Greenville", profile_page)
        self.assertIn("Notary", profile_page)
        p = self.db("SELECT * FROM volunteer_profiles")
        self.assertEqual(json.loads(p["days"]), ["sat", "sun"])
        self.assertEqual(p["travel_miles"], 10)

    def test_each_required_step_must_have_a_choice(self):
        self.assertEqual(self.step("like", {}).status_code, 400)
        self.assertEqual(self.step("willing", {}).status_code, 400)
        self.assertIsNone(self.db("SELECT 1 FROM profile_terms"))

    def test_made_up_ids_and_codes_are_ignored(self):
        good = term_ids(self, "cause", 1)
        self.step("like", {"pick": [str(good[0]), "99999", "abc", "-1"]})
        self.assertEqual(self.db("SELECT COUNT(*) AS n FROM profile_terms")["n"], 1)
        role_id = term_ids(self, "role", 1)[0]       # a role id is not a valid cause id
        self.assertEqual(self.step("like", {"pick": [role_id]}).status_code, 400)
        r = self.step("when", {"days": ["funday"], "commitments": ["forever"], "seasonality": "x", "format": "y", "city": "A"})
        self.assertEqual(r.status_code, 400)

    def test_when_step_rules(self):
        base = {"days": ["mon"], "commitments": ["ongoing"], "seasonality": "year_round",
                "format": "in_person", "travel_miles": "25", "city": "Greenville", "zip_code": "00001"}
        self.assertEqual(self.step("when", {**base, "city": ""}).status_code, 400)
        self.assertEqual(self.step("when", {**base, "zip_code": "123"}).status_code, 400)
        self.assertEqual(self.step("when", {**base, "days": []}).status_code, 400)
        self.assertEqual(self.step("when", {**base, "travel_miles": ""}).status_code, 400)
        self.assertEqual(self.step("when", {**base, "format": "remote", "travel_miles": ""}).status_code, 302)

    def test_saving_a_step_again_replaces_not_adds(self):
        a, b = term_ids(self, "cause", 2)
        self.step("like", {"pick": [a, b]})
        self.step("like", {"pick": [b]})
        self.assertEqual(self.db("SELECT COUNT(*) AS n FROM profile_terms")["n"], 1)

    def test_deactivated_category_disappears_from_forms_but_stays_stored(self):
        a, b = term_ids(self, "cause", 2)
        self.step("like", {"pick": [a, b]})
        self.exec("UPDATE terms SET is_active = 0 WHERE id = ?", (a,))
        page = self.text(self.client.get("/volunteer/profile/like"))
        self.assertNotIn(f'value="{a}"', page)
        import re
        self.assertRegex(page, rf'value="{b}"\s+checked')

    def test_unknown_step_is_404(self):
        self.assertEqual(self.client.get("/volunteer/profile/secret").status_code, 404)

    def test_html_in_notes_is_escaped(self):
        self.step("can", {"credentials_note": "<script>alert(1)</script>"})
        self.assertNotIn("<script>alert(1)</script>", self.text(self.client.get("/volunteer")))


def png_bytes(size=(600, 300), mode="RGB"):
    buf = io.BytesIO()
    Image.new(mode, size, (200, 30, 30) if mode == "RGB" else (200, 30, 30, 128)).save(buf, "PNG")
    return buf.getvalue()


class OrganizationProfile(AppTest):
    def setUp(self):
        super().setUp()
        self.signup_org()

    def form(self, **over):
        data = {"name": "Test Pantry", "mission": "Feeding neighbors.", "pick": term_ids(self, "cause", 2),
                "city": "Greenville", "zip_code": "00001", "contact_name": "Olive Organizer",
                "contact_email": "olive@example.org", "contact_phone": "252-555-0100", "website": "example.org"}
        data.update(over)
        return data

    def save(self, **over):
        return self.post("/organization/profile", self.form(**over), page="/organization/profile",
                         content_type="multipart/form-data")

    def test_pending_banner_and_missing_items_are_listed(self):
        page = self.text(self.client.get("/organization"))
        self.assertIn("Waiting for approval", page)
        self.assertIn("Your registration", page)

    def test_saves_and_normalizes_website(self):
        self.assertEqual(self.save().status_code, 302)
        org = self.db("SELECT * FROM organization_profiles")
        self.assertEqual(org["website"], "https://example.org")
        self.assertEqual(org["city"], "Greenville")
        self.assertNotIn("a short mission statement", self.text(self.client.get("/organization")))

    def test_required_fields(self):
        for field in ["name", "mission", "city", "contact_name", "contact_email"]:
            self.assertEqual(self.save(**{field: ""}).status_code, 400, field)
        self.assertEqual(self.save(pick=[]).status_code, 400)
        self.assertEqual(self.save(contact_email="nope").status_code, 400)
        self.assertEqual(self.save(zip_code="12").status_code, 400)
        self.assertEqual(self.save(website="javascript:alert(1)").status_code, 400)

    def test_logo_is_checked_resized_and_served(self):
        r = self.save(logo=(io.BytesIO(png_bytes((1200, 800))), "logo.png"))
        self.assertEqual(r.status_code, 302)
        name = self.db("SELECT logo_filename AS n FROM organization_profiles")["n"]
        self.assertRegex(name, r"^[a-f0-9]{16}\.(png|jpg)$")
        img = self.client.get(f"/media/logos/{name}")
        self.assertEqual(img.status_code, 200)
        shown = Image.open(io.BytesIO(img.data))
        self.assertLessEqual(max(shown.size), 400)
        self.assertIn(name, self.text(self.client.get("/organization")))

    def test_bad_logos_are_refused(self):
        for label, payload, fname in [("text", b"hello", "logo.png"),
                                      ("html", b"<html><script>alert(1)</script>", "logo.png"),
                                      ("svg", b"<svg xmlns='http://www.w3.org/2000/svg'/>", "logo.svg"),
                                      ("big", png_bytes((3000, 3000)) + b"0" * 1_100_000, "logo.png")]:
            r = self.save(logo=(io.BytesIO(payload), fname))
            self.assertEqual(r.status_code, 400, label)
        self.assertEqual(self.db("SELECT logo_filename AS n FROM organization_profiles")["n"], "")
        uploads = os.path.join(self.app.config["UPLOAD_DIR"], "logos")
        self.assertEqual(os.listdir(uploads) if os.path.isdir(uploads) else [], [])

    def test_removing_and_replacing_logo_deletes_the_old_file(self):
        self.save(logo=(io.BytesIO(png_bytes()), "a.png"))
        first = self.db("SELECT logo_filename AS n FROM organization_profiles")["n"]
        self.save(logo=(io.BytesIO(png_bytes((300, 300), "RGBA")), "b.png"))
        second = self.db("SELECT logo_filename AS n FROM organization_profiles")["n"]
        self.assertNotEqual(first, second)
        folder = os.path.join(self.app.config["UPLOAD_DIR"], "logos")
        self.assertEqual(os.listdir(folder), [second])
        self.save(remove_logo="1")
        self.assertEqual(self.db("SELECT logo_filename AS n FROM organization_profiles")["n"], "")
        self.assertEqual(os.listdir(folder), [])

    def test_logo_route_rejects_path_tricks(self):
        for bad in ["..%2Fpcc.sqlite3", "../t.sqlite3", "abc.png", "0123456789abcdef.svg", "0123456789abcdef.png.exe"]:
            self.assertEqual(self.client.get(f"/media/logos/{bad}").status_code, 404, bad)

    def test_resubmit_only_works_after_a_rejection(self):
        self.post("/organization/resubmit", page="/organization")
        self.assertEqual(self.db("SELECT status AS s FROM organization_profiles")["s"], "pending")
        self.exec("UPDATE organization_profiles SET status = 'rejected', review_note = 'Add detail.'")
        self.assertIn("Add detail.", self.text(self.client.get("/organization")))
        self.post("/organization/resubmit", page="/organization")
        self.assertEqual(self.db("SELECT status AS s FROM organization_profiles")["s"], "pending")
        self.exec("UPDATE organization_profiles SET status = 'approved'")
        self.post("/organization/resubmit", page="/organization")
        self.assertEqual(self.db("SELECT status AS s FROM organization_profiles")["s"], "approved")

    def test_editing_profile_does_not_change_approval(self):
        self.exec("UPDATE organization_profiles SET status = 'approved'")
        self.save(mission="New mission.")
        self.assertEqual(self.db("SELECT status AS s FROM organization_profiles")["s"], "approved")
