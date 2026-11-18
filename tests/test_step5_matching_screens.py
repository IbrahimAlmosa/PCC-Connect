import json
import re
from unittest.mock import patch

from .helpers import AppTest, PASSWORD, hash_password
from . import test_matching_golden as golden


class MatchingDatabaseScreenTests(AppTest):
    def setUp(self):
        super().setUp()
        self._load_golden_world()

    def _term(self, kind, name, category=""):
        row = self.db("SELECT id FROM terms WHERE kind=? AND name=? ORDER BY id LIMIT 1", (kind, name))
        if row:
            return row["id"]
        with self.app.app_context():
            from app.db import get_db
            db = get_db()
            cur = db.execute("INSERT INTO terms(kind,category,name,is_active,sort) VALUES(?,?,?,1,999)",
                             (kind, category, name))
            db.commit()
            return cur.lastrowid

    def _load_golden_world(self):
        org_ids = {}
        volunteer_ids = {}
        password_hash = hash_password(PASSWORD)
        for index, name in enumerate(dict.fromkeys(op.org for op in golden.OPS), start=1):
            user_id = 100 + index
            org_ids[name] = user_id
            status = "approved" if next(op.org_approved for op in golden.OPS if op.org == name) else "pending"
            with self.app.app_context():
                from app.db import get_db
                db = get_db()
                now = "2026-08-01T12:00:00+00:00"
                db.execute("INSERT INTO users(id,email,password_hash,role,first_name,last_name,email_verified_at,created_at) "
                           "VALUES(?,?,?,'organization','Org','Contact',?,?)",
                           (user_id, f"org{index}@example.org", password_hash, now, now))
                db.execute("INSERT INTO organization_profiles(user_id,name,mission,city,zip_code,contact_name,contact_email,"
                           "contact_phone,status,created_at,updated_at) VALUES(?,?,?,?,?,'Org Contact',?,'252-555-0100',?,?,?)",
                           (user_id, name, "Serving our neighbors.", "Greenville", "00001",
                            f"org{index}@example.org", status, now, now))
                db.commit()
            for cause in next(op.org_causes for op in golden.OPS if op.org == name):
                term_id = self._term("cause", cause)
                with self.app.app_context():
                    from app.db import get_db
                    get_db().execute("INSERT OR IGNORE INTO profile_terms(user_id,term_id) VALUES(?,?)", (user_id, term_id))
                    get_db().commit()

        for v in golden.VOLS:
            user_id = 200 + v.id
            volunteer_ids[v.id] = user_id
            now = v.created_at + "+00:00"
            with self.app.app_context():
                from app.db import get_db
                db = get_db()
                db.execute("INSERT INTO users(id,email,password_hash,role,first_name,last_name,email_verified_at,created_at) "
                           "VALUES(?,?,?,'volunteer',?,?,?,?)",
                           (user_id, f"{v.first_name.lower()}@example.org", password_hash,
                            v.first_name, "Volunteer", now, now))
                db.execute("INSERT INTO volunteer_profiles(user_id,city,zip_code,birth_date,days,times,commitments,"
                           "seasonality,format,travel_miles,background_check_consent,updated_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
                           (user_id, "Greenville", v.zip, v.birth_date.isoformat() if v.birth_date else None,
                            json.dumps(sorted(v.days)), json.dumps(sorted(v.times)), json.dumps(sorted(v.commitments)),
                            v.season, v.fmt, v.travel, v.consent, now))
                db.commit()
            for kind, names in (("skill", v.skills), ("cause", v.causes), ("role", v.roles)):
                for name in names:
                    term_id = self._term(kind, name, "Professional" if kind == "skill" else "")
                    with self.app.app_context():
                        from app.db import get_db
                        get_db().execute("INSERT OR IGNORE INTO profile_terms(user_id,term_id) VALUES(?,?)", (user_id, term_id))
                        get_db().commit()

        for o in golden.OPS:
            role_id = self._term("role", o.role)
            with self.app.app_context():
                from app.db import get_db
                db = get_db()
                expiry = (o.expires_on.isoformat() if o.expires_on else
                          o.end.date().isoformat() if o.recurrence != "none" else None)
                db.execute("INSERT INTO opportunities(id,organization_id,created_by,role_term_id,title,description,commitment,"
                           "start_at,end_at,recurrence,city,zip_code,work_mode,spots,min_age,background_check,expires_on,status,"
                           "created_at,updated_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                           (o.id, org_ids[o.org], org_ids[o.org], role_id, o.title, "Help with a community opportunity.",
                            o.commitment, o.start.isoformat(timespec="seconds"), o.end.isoformat(timespec="seconds"),
                            o.recurrence, "Greenville", o.zip, o.work_mode, max(1, o.spots_left), o.min_age,
                            o.background_check, expiry, "filled" if o.spots_left <= 0 else o.status,
                            o.created_at, o.created_at))
                db.commit()
            for name in o.org_causes:
                term_id = self._term("cause", name)
                with self.app.app_context():
                    from app.db import get_db
                    get_db().execute("INSERT OR IGNORE INTO profile_terms(user_id,term_id) VALUES(?,?)",
                                     (org_ids[o.org], term_id))
                    get_db().commit()
            for name in o.required | o.preferred:
                term_id = self._term("skill", name, "Professional")
                with self.app.app_context():
                    from app.db import get_db
                    get_db().execute("INSERT INTO opportunity_terms(opportunity_id,term_id,is_required) VALUES(?,?,?)",
                                     (o.id, term_id, int(name in o.required)))
                    get_db().commit()

        # Ana has already answered OP101, so the organization review omits her.
        with self.app.app_context():
            from app.db import get_db, iso
            db = get_db()
            db.execute("INSERT INTO interests(volunteer_id,opportunity_id,initiated_by,response,submitted_at) "
                       "VALUES(?,101,'organization','interested',?)", (volunteer_ids[golden.VB['Ana'].id], iso()))
            db.commit()
        self.org_ids = org_ids

    def test_TC_MAT_24_real_loader_and_screens_match_golden_orders(self):
        self.login("jordan@example.org")
        from app.match_data import load_world
        with patch("app.volunteer.load_world", side_effect=lambda: load_world(golden.TODAY)):
            page = self.text(self.client.get("/volunteer/discover"))
            self.assertIn("Opportunity 1 of 7", page)
            self.assertIn("Saturday Pantry Sorting", page)
            self.assertIn("82.2", page)
            self.assertIn("It is the kind of help you chose: Hands-on labor.", page)
            expected = ["Saturday Pantry Sorting", "Youth Mentor Day", "Gallery Opening Setup",
                        "Gallery Reception Cleanup", "Gallery Opening Setup, Second Shift",
                        "Saturday Tutoring Table", "Remote Newsletter Help"]
            seen = []
            for n in range(1, 8):
                html = self.text(self.client.get(f"/volunteer/discover?n={n}"))
                match = re.search(r'<article class="card discover-card">.*?<h2>(.*?)</h2>', html, re.S)
                self.assertIsNotNone(match, n)
                seen.append(match.group(1))
            self.assertEqual(seen, expected)

            org_client = self.new_client()
            org_name = next(name for name in self.org_ids if name == "Riverbend Food Pantry")
            org_user_id = self.org_ids[org_name]
            self.login(f"org{org_user_id-100}@example.org", client=org_client)
            review = self.text(org_client.get("/organization/review?opportunity=101"))
        expected_people = ["Luis", "Jordan", "Maya", "Priya", "Sam", "Ben", "Zoe", "Dee", "Lou"]
        cards = re.findall(r'<div class="volunteer-card-heading">.*?<h2>(.*?)</h2>', review, re.S)
        self.assertEqual(cards, expected_people)
        for score in ("98.6", "82.2", "81.3", "70.0", "67.2", "35.0"):
            self.assertIn(score, review)
        self.assertNotIn("jordan@example.org", review)
        self.assertNotIn("ZIP code", review)

    def test_loader_query_count_does_not_grow_per_pair(self):
        with self.app.app_context():
            from app.db import get_db
            from app.match_data import load_world
            db = get_db()
            statements = []
            db.set_trace_callback(statements.append)
            world = load_world(golden.TODAY)
            db.set_trace_callback(None)
        self.assertEqual(len(world.volunteers), len(golden.VOLS))
        self.assertEqual(len(world.opportunities), len(golden.OPS))
        self.assertLessEqual(len(statements), 10)

    def test_TC_VOL_21_no_fitting_opportunities_message(self):
        self.exec("UPDATE opportunities SET status='paused'")
        self.login("jordan@example.org")
        from app.match_data import load_world
        with patch("app.volunteer.load_world", side_effect=lambda: load_world(golden.TODAY)):
            page = self.text(self.client.get("/volunteer/discover"))
        self.assertIn("No opportunities fit right now.", page)
        self.assertIn("We will tell you when one does.", page)
        self.assertNotIn('class="discover-card"', page)

    def test_TC_VOL_23_missing_birth_date_prompts_once_without_cards(self):
        user = self.db("SELECT id FROM users WHERE email='jordan@example.org'")
        self.exec("UPDATE volunteer_profiles SET birth_date=NULL WHERE user_id=?", (user["id"],))
        self.login("jordan@example.org")
        from app.match_data import load_world
        with patch("app.volunteer.load_world", side_effect=lambda: load_world(golden.TODAY)):
            page = self.text(self.client.get("/volunteer/discover"))
        self.assertEqual(page.count("Finish your profile to see more opportunities."), 1)
        self.assertIn('href="/volunteer/profile"', page)
        self.assertNotIn('class="discover-card"', page)

    def test_TC_ORG_35_review_rejects_other_org_and_shows_paused_status(self):
        riverbend_id = self.org_ids["Riverbend Food Pantry"]
        client = self.new_client()
        self.login(f"org{riverbend_id - 100}@example.org", client=client)
        forbidden = client.get("/organization/review?opportunity=104")
        self.assertEqual(forbidden.status_code, 403)
        paused = self.text(client.get("/organization/review?opportunity=112"))
        self.assertIn("This opportunity is paused", paused)
        self.assertNotIn("Suggested match", paused)


if __name__ == "__main__":
    import unittest
    unittest.main()
