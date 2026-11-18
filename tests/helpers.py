import os
import csv
import re
import shutil
import tempfile
import time
import unittest
from datetime import date

from app import create_app
from app.db import get_db, iso, q1, run
from app.security import hash_password, totp_now

PASSWORD = "correct horse battery staple"


class AppTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.app = create_app({
            "TESTING": True, "SECRET_KEY": "test-secret",
            "DATABASE": os.path.join(self.tmp, "t.sqlite3"),
            "UPLOAD_DIR": os.path.join(self.tmp, "uploads"),
            "OUTBOX_DIR": os.path.join(self.tmp, "outbox"),
            "MAIL_MODE": "memory",
        })
        self.client = self.app.test_client()
        self.seed_fixture_zips()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    # ---- plumbing
    @property
    def outbox(self):
        return self.app.extensions.get("outbox", [])

    def db(self, sql, args=()):
        """Run a query directly and return the first row."""
        with self.app.app_context():
            return q1(sql, args)

    def exec(self, sql, args=()):
        with self.app.app_context():
            run(sql, args)

    def csrf(self, client=None, page=None):
        client = client or self.client
        for p in ([page] if page else ["/account/login", "/account/settings"]):
            r = client.get(p)
            m = re.search(r'name="csrf_token" value="([^"]+)"', r.get_data(as_text=True))
            if m:
                return m.group(1)
        raise AssertionError("no csrf token found")

    def post(self, path, data=None, client=None, page=None, **kw):
        client = client or self.client
        data = dict(data or {})
        data["csrf_token"] = self.csrf(client, page)
        return client.post(path, data=data, **kw)

    def text(self, response):
        return response.get_data(as_text=True)

    # ---- people
    def seed_fixture_zips(self):
        with self.app.app_context():
            db = get_db()
            fixture = os.path.join(os.path.dirname(__file__), "fixtures", "zips_fixture.csv")
            with open(fixture, newline="", encoding="utf-8") as source:
                for row in csv.DictReader(source):
                    db.execute("INSERT OR IGNORE INTO zip_centroids (zip_code,city,latitude,longitude) VALUES (?,?,?,?)",
                               (row["code"], row["city"], float(row["latitude"]), float(row["longitude"])))
                db.commit()

    def adult_dob(self, years=30):
        today = date.today()
        try:
            return today.replace(year=today.year - years).isoformat()
        except ValueError:  # Feb 29
            return today.replace(year=today.year - years, day=28).isoformat()

    def signup_volunteer(self, email="vol@example.org", client=None, **over):
        self.seed_fixture_zips()
        data = {"first_name": "Vera", "last_name": "Volunteer", "email": email,
                "phone": "", "birth_date": self.adult_dob(), "city": "Greenville", "zip_code": "00001",
                "password": PASSWORD, "agree": "1"}
        data.update(over)
        return self.post("/account/signup/volunteer", data, client=client, page="/account/signup/volunteer")

    def signup_org(self, email="org@example.org", client=None, **over):
        self.seed_fixture_zips()
        with self.app.app_context():
            db = get_db()
            cause = db.execute("SELECT id FROM terms WHERE kind='cause' AND is_active=1 ORDER BY sort LIMIT 1").fetchone()
        data = {"org_name": "Test Pantry", "mission": "Helping local neighbors.", "pick": [cause["id"]],
                "city": "Greenville", "zip_code": "00001", "website": "", "contact_phone": "252-555-0100",
                "verification_note": "", "first_name": "Olive", "last_name": "Organizer",
                "email": email, "password": PASSWORD, "agree": "1"}
        data.update(over)
        return self.post("/account/signup/organization", data, client=client, page="/account/signup/organization")

    def make_user(self, email, role, first="Test", last="Person", password=PASSWORD):
        now = iso()
        with self.app.app_context():
            db = get_db()
            with db:
                cur = db.execute(
                    "INSERT INTO users (email, password_hash, role, first_name, last_name, email_verified_at, "
                    "age_confirmed_at, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                    (email, hash_password(password), role, first, last, now,
                     now if role == "volunteer" else None, now))
                uid = cur.lastrowid
                if role == "volunteer":
                    db.execute("INSERT INTO volunteer_profiles (user_id, updated_at) VALUES (?, ?)", (uid, now))
                if role == "organization":
                    db.execute("INSERT INTO organization_profiles (user_id, name, contact_name, contact_email, "
                               "created_at, updated_at) VALUES (?, 'Made Org', ?, ?, ?, ?)",
                               (uid, f"{first} {last}", email, now, now))
        return uid

    def login(self, email, password=PASSWORD, client=None, **kw):
        return self.post("/account/login", {"email": email, "password": password}, client=client,
                         page="/account/login", **kw)

    def new_client(self):
        return self.app.test_client()

    def secret_for(self, email):
        return self.db("SELECT totp_secret AS s FROM users WHERE email = ?", (email,))["s"]

    def code_for(self, email, steps_ahead=0):
        return totp_now(self.secret_for(email), at=time.time() + 30 * steps_ahead)

    def admin_with_mfa(self, email="admin@example.org", client=None):
        """Create an administrator, sign in, finish two-step setup, and return the backup codes page."""
        client = client or self.client
        self.make_user(email, "admin", "Ada", "Admin")
        self.login(email, client=client)
        client.get("/account/mfa/setup")
        r = self.post("/account/mfa/setup", {"code": self.code_for(email)}, client=client, page="/account/mfa/setup")
        assert r.status_code == 200, r.status_code
        return self.text(r)
