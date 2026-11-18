import os
import tempfile
from datetime import datetime, timedelta, timezone

from .helpers import AppTest
from app.db import get_db, iso, utcnow
from app.deletion import delete_account
from app.jobs import backup, purge_old, send_reminders


class JobsAndDeletionTests(AppTest):
    def test_volunteer_deletion_scrubs_identity_and_keeps_history(self):
        uid = self.make_user("erase@example.org", "volunteer", first="Erase", last="Me")
        self.exec("UPDATE volunteer_profiles SET phone='252-555-0133',city='Greenville',zip_code='27834',birth_date='1990-01-01',background_check_consent=1 WHERE user_id=?", (uid,))
        with self.app.app_context():
            db = get_db()
            opp = db.execute("SELECT id FROM opportunities LIMIT 1").fetchone()
            if opp:
                db.execute("INSERT INTO interests(volunteer_id,opportunity_id,initiated_by,response,submitted_at) VALUES(?,?,'volunteer','interested',?)", (uid,opp["id"],iso()))
                db.commit()
            delete_account(uid)
        user = self.db("SELECT email,first_name,deleted_at,is_active FROM users WHERE id=?", (uid,))
        profile = self.db("SELECT phone,city,zip_code,birth_date,background_check_consent FROM volunteer_profiles WHERE user_id=?", (uid,))
        self.assertEqual(user["email"], f"deleted-{uid}@deleted.invalid")
        self.assertEqual(user["first_name"], "")
        self.assertIsNotNone(user["deleted_at"])
        self.assertEqual(user["is_active"], 0)
        self.assertEqual(tuple(profile), ("", "", "", None, None))

    def test_purge_old_removes_only_records_beyond_retention(self):
        uid = self.make_user("purge@example.org", "volunteer")
        old, recent = iso(utcnow()-timedelta(days=366)), iso(utcnow()-timedelta(days=364))
        self.exec("INSERT INTO notifications(user_id,type,channel,delivery_status,dedupe_key,created_at) VALUES(?, 'new_match','in_app','sent','old-notice',?)", (uid,old))
        self.exec("INSERT INTO notifications(user_id,type,channel,delivery_status,dedupe_key,created_at) VALUES(?, 'new_match','in_app','sent','recent-notice',?)", (uid,recent))
        with self.app.app_context():
            purge_old()
        with self.app.app_context():
            rows = get_db().execute("SELECT dedupe_key FROM notifications ORDER BY dedupe_key").fetchall()
        self.assertEqual([r["dedupe_key"] for r in rows], ["recent-notice"])

    def test_backup_writes_a_valid_zip_and_job_record(self):
        folder = os.path.join(self.tmp, "backups")
        self.app.config["BACKUP_DIR"] = folder
        with self.app.app_context():
            detail, ok = backup()
            row = get_db().execute("SELECT status,detail FROM job_runs WHERE job='backup' ORDER BY id DESC LIMIT 1").fetchone()
        self.assertTrue(ok)
        self.assertIn("Created pcc-", detail)
        self.assertEqual(row["status"], "ok")
        self.assertEqual(len([x for x in os.listdir(folder) if x.endswith(".zip")]), 1)

    def test_reminders_are_once_daily_and_respect_email_preferences(self):
        volunteer = self.make_user("remind-v@example.org", "volunteer", first="Vera")
        organization = self.make_user("remind-o@example.org", "organization", first="Omar")
        self.exec("UPDATE organization_profiles SET status='approved',name='Helpful Pantry' WHERE user_id=?", (organization,))
        self.exec("UPDATE users SET email_reminders=0 WHERE id=?", (volunteer,))
        now = datetime(2026, 11, 8, 14, 0, tzinfo=timezone.utc)  # 9:00 am Eastern
        tomorrow = "2026-11-09"
        expires = "2026-11-11"
        with self.app.app_context():
            db = get_db()
            role = db.execute("SELECT id FROM terms WHERE kind='role' AND is_active=1 LIMIT 1").fetchone()["id"]
            cur = db.execute("INSERT INTO opportunities(organization_id,created_by,role_term_id,title,description,commitment,start_at,end_at,recurrence,expires_on,status,created_at,updated_at) VALUES(?,?,?,?,'','ongoing',?,?,'weekly',?,'active',?,?)",
                             (organization,organization,role,"Monday Pantry Shift",f"{tomorrow}T10:00",f"{tomorrow}T12:00",expires,iso(now),iso(now)))
            opportunity = cur.lastrowid
            interest = db.execute("INSERT INTO interests(volunteer_id,opportunity_id,initiated_by,response,submitted_at,decision_status,decision_at) VALUES(?,?,'volunteer','interested',?,'accepted',?)",
                                  (volunteer,opportunity,iso(now),iso(now))).lastrowid
            connection = db.execute("INSERT INTO connections(interest_id,confirmed_at,status) VALUES(?,?,'confirmed')",(interest,iso(now))).lastrowid
            db.commit()
            detail, ok = send_reminders(now)
            first_count = db.execute("SELECT COUNT(*) FROM notifications WHERE channel='in_app'").fetchone()[0]
            send_reminders(now + timedelta(hours=1))
            final_count = db.execute("SELECT COUNT(*) FROM notifications WHERE channel='in_app'").fetchone()[0]
            skipped = db.execute("SELECT delivery_status FROM notifications WHERE user_id=? AND type='commitment_reminder' AND channel='email'",(volunteer,)).fetchone()[0]
            runs = db.execute("SELECT COUNT(*) FROM job_runs WHERE job='send-reminders'").fetchone()[0]
        self.assertTrue(ok)
        self.assertIn("sent 2 reminders and 1 ending notices", detail)
        self.assertEqual(first_count, 3)
        self.assertEqual(final_count, first_count)
        self.assertEqual(skipped, "skipped")
        self.assertEqual(runs, 2)
