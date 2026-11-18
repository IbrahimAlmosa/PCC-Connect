from .helpers import AppTest
from app.db import get_db
from app.notify import create_notice


class NotificationTests(AppTest):
    def setUp(self):
        super().setUp()
        self.volunteer_id = self.make_user("notify@example.org", "volunteer", first="Avery")

    def _notice(self, event="opp5", code="N4", email=None):
        create_notice(self.volunteer_id, code, event, "A new opportunity fits you",
                      "Food pantry shift meets your requirements.", email=email)

    def test_email_failure_keeps_in_app_notice_and_marks_email_failed(self):
        self.app.extensions["mail_fail"] = True
        with self.app.app_context():
            self._notice(code="N1", email=("A volunteer is interested", "Hello organization. Sign in."))
        rows = self.db("SELECT channel,delivery_status FROM notifications ORDER BY channel")
        self.assertEqual(rows["channel"], "email")
        self.assertEqual(rows["delivery_status"], "failed")
        with self.app.app_context():
            count = get_db().execute("SELECT COUNT(*) AS n FROM notifications WHERE channel='in_app'").fetchone()["n"]
        self.assertEqual(count, 1)

    def test_dedupe_prevents_a_second_notice_and_email(self):
        with self.app.app_context():
            self._notice()
            self._notice()
        with self.app.app_context():
            db = get_db()
            count = db.execute("SELECT COUNT(*) AS n FROM notifications").fetchone()["n"]
        self.assertEqual(count, 1)
        self.assertEqual(len(self.outbox), 0)  # N4 is in-app only.

    def test_notifications_list_and_read_all_are_private_to_owner(self):
        with self.app.app_context():
            create_notice(self.volunteer_id, "N4", "opp5", "A new opportunity fits you", "A match is ready.")
        client = self.new_client()
        self.login("notify@example.org", client=client)
        response = client.get("/notifications")
        self.assertEqual(response.status_code, 200)
        self.assertIn("A new opportunity fits you", response.get_data(as_text=True))
        other_id = self.make_user("other@example.org", "volunteer")
        other = self.new_client()
        self.login("other@example.org", client=other)
        denied = other.get("/notifications/1")
        self.assertEqual(denied.status_code, 403)
        result = self.post("/notifications/read-all", client=client, page="/notifications")
        self.assertEqual(result.status_code, 302)
        with self.app.app_context():
            row = get_db().execute("SELECT read_at FROM notifications WHERE user_id=? AND channel='in_app'",
                                   (self.volunteer_id,)).fetchone()
        self.assertIsNotNone(row["read_at"])
