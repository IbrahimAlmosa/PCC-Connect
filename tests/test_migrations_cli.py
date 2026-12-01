import os
import sqlite3
import tempfile
import unittest
from pathlib import Path

from app.db import MIGRATIONS, init_db
from .helpers import AppTest


FIXTURE_ZIPS = Path(__file__).parent / "fixtures" / "zips_fixture.csv"


class MigrationAndCommandTests(AppTest):
    def test_TC_DATA_12_migrations_create_current_schema_idempotently(self):
        path = os.path.join(self.tmp, "empty.sqlite3")
        init_db(path)
        with sqlite3.connect(path) as conn:
            self.assertEqual(conn.execute("PRAGMA user_version").fetchone()[0], 4)
            tables = {row[0] for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            views = {row[0] for row in conn.execute("SELECT name FROM sqlite_master WHERE type='view'")}
            self.assertEqual(len(tables.intersection({
                "users", "backup_codes", "attempts", "audit_log", "terms", "profile_terms",
                "volunteer_profiles", "organization_profiles", "opportunities", "opportunity_terms",
                "interests", "connections", "saved_opportunities", "notifications", "matching_rules",
                "zip_centroids", "moderation_actions", "job_runs", "invitations", "site_settings",
            })), 20)
            self.assertEqual(views, {"v_match_volunteers", "v_match_opportunities", "v_volunteer_cards"})
            self.assertEqual(conn.execute("PRAGMA foreign_key_check").fetchall(), [])
            self.assertEqual(conn.execute("PRAGMA integrity_check").fetchone()[0], "ok")
        init_db(path)
        with sqlite3.connect(path) as conn:
            self.assertEqual(conn.execute("PRAGMA user_version").fetchone()[0], 4)
            self.assertEqual(conn.execute("SELECT COUNT(*) FROM matching_rules").fetchone()[0], 6)

    def test_TC_DATA_13_slice_one_database_keeps_rows_during_upgrade(self):
        path = os.path.join(self.tmp, "slice1.sqlite3")
        conn = sqlite3.connect(path)
        conn.executescript(MIGRATIONS[0])
        conn.execute("PRAGMA user_version = 1")
        conn.execute(
            "INSERT INTO users (email,password_hash,role,first_name,last_name,created_at) "
            "VALUES ('legacy@example.org','hash','organization','Old','Org','2026-01-01T00:00:00+00:00')"
        )
        uid = conn.execute("SELECT id FROM users").fetchone()[0]
        conn.execute("INSERT INTO organization_profiles (user_id,name,created_at,updated_at) VALUES (?,?,?,?)",
                     (uid, "Old Org", "2026-01-01T00:00:00+00:00", "2026-01-01T00:00:00+00:00"))
        conn.execute("INSERT INTO audit_log (at,action,target,detail) VALUES ('2026-01-01','org_approved','org:1','Old Org old@example.org')")
        conn.commit()
        conn.close()

        init_db(path)
        with sqlite3.connect(path) as upgraded:
            upgraded.row_factory = sqlite3.Row
            self.assertEqual(upgraded.execute("PRAGMA user_version").fetchone()[0], 3)
            user = upgraded.execute("SELECT email,password_hash,email_reminders,terms_accepted_at FROM users WHERE id=?", (uid,)).fetchone()
            self.assertEqual((user["email"], user["password_hash"], user["email_reminders"], user["terms_accepted_at"]),
                             ("legacy@example.org", "hash", 1, None))
            org = upgraded.execute("SELECT name_key FROM organization_profiles WHERE user_id=?", (uid,)).fetchone()
            self.assertEqual(org["name_key"], "oldorg")
            detail = upgraded.execute("SELECT detail FROM audit_log").fetchone()[0]
            self.assertEqual(detail, "")

    def test_TC_DATA_14_database_checks_reject_invalid_rows(self):
        self.make_user("owner@example.org", "organization", "Owner", "Org")
        self.make_user("vol@example.org", "volunteer", "Vera", "Volunteer")
        with self.app.app_context():
            from app.db import get_db, iso
            db = get_db()
            org = db.execute("SELECT user_id FROM organization_profiles LIMIT 1").fetchone()[0]
            vol = db.execute("SELECT user_id FROM volunteer_profiles LIMIT 1").fetchone()[0]
            role = db.execute("SELECT id FROM terms WHERE kind='role' LIMIT 1").fetchone()[0]
            db.execute("UPDATE organization_profiles SET name_key='testorg',zip_code='27834',status='pending' WHERE user_id=?", (org,))
            db.execute("INSERT OR IGNORE INTO zip_centroids (zip_code,latitude,longitude) VALUES ('00001',35,-77)")
            db.execute("INSERT INTO opportunities (organization_id,created_by,role_term_id,title,commitment,start_at,end_at,created_at,updated_at) "
                       "VALUES (?,?,?,'One','one_time','2026-11-09T09:00:00','2026-11-09T10:00:00',?,?)",
                       (org, org, role, iso(), iso()))
            opp = db.execute("SELECT id FROM opportunities").fetchone()[0]
            db.execute("INSERT INTO opportunities (organization_id,created_by,role_term_id,title,commitment,start_at,end_at,created_at,updated_at) "
                       "VALUES (?,?,?,'Second','one_time','2026-11-10T09:00:00','2026-11-10T10:00:00',?,?)",
                       (org, org, role, iso(), iso()))
            second_opp = db.execute("SELECT MAX(id) FROM opportunities").fetchone()[0]
            db.execute("INSERT INTO interests (volunteer_id,opportunity_id,initiated_by,response,submitted_at) VALUES (?,?,'volunteer','interested',?)",
                       (vol, opp, iso()))
            interest = db.execute("SELECT id FROM interests").fetchone()[0]
            db.execute("INSERT INTO connections (interest_id,confirmed_at) VALUES (?,?)", (interest, iso()))
            db.commit()

            with self.assertRaises(sqlite3.IntegrityError):
                db.execute("INSERT INTO interests (volunteer_id,opportunity_id,initiated_by,response,submitted_at) VALUES (?,?,'volunteer','interested',?)",
                           (vol, opp, iso()))
            with self.assertRaises(sqlite3.IntegrityError):
                db.execute("INSERT INTO connections (interest_id,confirmed_at) VALUES (?,?)", (interest, iso()))
            with self.assertRaises(sqlite3.IntegrityError):
                db.execute("INSERT INTO opportunities (organization_id,created_by,role_term_id,title,commitment,start_at,end_at,min_age,created_at,updated_at) "
                           "VALUES (?,?,?,'Young','one_time','2026-11-09T09:00:00','2026-11-09T10:00:00',17,?,?)",
                           (org, org, role, iso(), iso()))
            with self.assertRaises(sqlite3.IntegrityError):
                db.execute("INSERT INTO interests (volunteer_id,opportunity_id,initiated_by,response,match_score_tenths,submitted_at) VALUES (?,?,'volunteer','interested',1001,?)",
                           (vol, second_opp, iso()))
            db.execute("INSERT INTO users (email,password_hash,role,created_at,pending_email) VALUES ('other@example.org','x','volunteer',?,'pending@example.org')", (iso(),))
            with self.assertRaises(sqlite3.IntegrityError):
                db.execute("INSERT INTO users (email,password_hash,role,created_at,pending_email) VALUES ('third@example.org','x','volunteer',?,'PENDING@example.org')", (iso(),))
            db.execute("INSERT INTO users (email,password_hash,role,created_at) VALUES ('owner2@example.org','x','organization',?)", (iso(),))
            org2 = db.execute("SELECT id FROM users WHERE email='owner2@example.org'").fetchone()[0]
            with self.assertRaises(sqlite3.IntegrityError):
                db.execute("INSERT INTO organization_profiles (user_id,name,zip_code,status,name_key,created_at,updated_at) "
                           "VALUES (?,'Test Org','27834','pending','testorg',?,?)", (org2, iso(), iso()))
            db.execute("INSERT INTO opportunities (organization_id,created_by,role_term_id,title,commitment,start_at,end_at,submit_key,created_at,updated_at) "
                       "VALUES (?,?,?,'First key','one_time','2026-11-09T09:00:00','2026-11-09T10:00:00','same-key',?,?)",
                       (org, org, role, iso(), iso()))
            with self.assertRaises(sqlite3.IntegrityError):
                db.execute("INSERT INTO opportunities (organization_id,created_by,role_term_id,title,commitment,start_at,end_at,submit_key,created_at,updated_at) "
                           "VALUES (?,?,?,'Duplicate key','one_time','2026-11-09T09:00:00','2026-11-09T10:00:00','same-key',?,?)",
                           (org, org, role, iso(), iso()))

    def test_set_setting_refuses_invalid_or_nontechnical_values(self):
        runner = self.app.test_cli_runner()
        ok = runner.invoke(args=["set-setting", "reminder_hour", "8"])
        self.assertEqual(ok.exit_code, 0, ok.output)
        for args in (["set-setting", "reminder_hour", "24"], ["set-setting", "unknown", "3"],
                     ["set-setting", "pcc_phone", "2525550100"],
                     ["set-setting", "fit_good_min_tenths", "900"]):
            with self.subTest(args=args):
                self.assertNotEqual(runner.invoke(args=args).exit_code, 0)

    def test_TC_DATA_17_dates_keep_local_wall_time_without_offset(self):
        self.make_user("owner@example.org", "organization", "Owner", "Org")
        with self.app.app_context():
            from app.db import get_db, iso
            db = get_db()
            org = db.execute("SELECT user_id FROM organization_profiles LIMIT 1").fetchone()[0]
            role = db.execute("SELECT id FROM terms WHERE kind='role' LIMIT 1").fetchone()[0]
            for day in ("2026-03-07", "2026-11-08"):
                db.execute("INSERT INTO opportunities (organization_id,created_by,role_term_id,title,commitment,start_at,end_at,created_at,updated_at) "
                           "VALUES (?,?,?,'Local','one_time',?, ?,?,?)",
                           (org, org, role, day + "T09:00:00", day + "T10:00:00", iso(), iso()))
            db.commit()
            values = [row[0] for row in db.execute("SELECT start_at FROM opportunities ORDER BY id")]
            self.assertEqual(values, ["2026-03-07T09:00:00", "2026-11-08T09:00:00"])
            self.assertTrue(iso().endswith("+00:00"))

    def test_TC_OPS_07_load_zips_is_idempotent_and_validates_before_writing(self):
        runner = self.app.test_cli_runner()
        for _ in range(2):
            result = runner.invoke(args=["load-zips", "--file", str(FIXTURE_ZIPS)])
            self.assertEqual(result.exit_code, 0, result.output)
        self.assertEqual(self.db("SELECT COUNT(*) AS n FROM zip_centroids")["n"], 6)
        bad_path = Path(self.tmp) / "bad_zips.csv"
        bad_path.write_text("code,city,latitude,longitude\n00007,New,91,-77\n", encoding="utf-8")
        result = runner.invoke(args=["load-zips", "--file", str(bad_path)])
        self.assertNotEqual(result.exit_code, 0)
        self.assertIn("line 2", result.output)
        self.assertEqual(self.db("SELECT COUNT(*) AS n FROM zip_centroids")["n"], 6)

    def test_set_setting_updates_a_known_valid_technical_value(self):
        runner = self.app.test_cli_runner()
        result = runner.invoke(args=["set-setting", "reminder_hour", "9"])
        self.assertEqual(result.exit_code, 0, result.output)
        self.assertEqual(self.db("SELECT value FROM site_settings WHERE key='reminder_hour'")["value"], "9")
        self.assertNotEqual(runner.invoke(args=["set-setting", "not_a_setting", "9"]).exit_code, 0)


if __name__ == "__main__":
    unittest.main()
