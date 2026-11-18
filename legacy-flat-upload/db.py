"""SQLite access, schema migrations, and the starter category lists.

The schema is versioned with SQLite's PRAGMA user_version. To change the database later,
append a new SQL string to MIGRATIONS; never edit an old one.
"""
import os
import random
import sqlite3
from datetime import datetime, timedelta, timezone

from flask import current_app, g


def utcnow():
    return datetime.now(timezone.utc).replace(microsecond=0)


def iso(dt=None):
    return (dt or utcnow()).isoformat()


MIGRATIONS = [
    # 1: accounts, categories, profiles
    """
    CREATE TABLE users (
        id INTEGER PRIMARY KEY,
        email TEXT NOT NULL UNIQUE COLLATE NOCASE,
        password_hash TEXT NOT NULL,
        role TEXT NOT NULL CHECK (role IN ('volunteer', 'organization', 'admin')),
        first_name TEXT NOT NULL DEFAULT '',
        last_name TEXT NOT NULL DEFAULT '',
        email_verified_at TEXT,
        age_confirmed_at TEXT,
        is_active INTEGER NOT NULL DEFAULT 1,
        created_at TEXT NOT NULL,
        last_login_at TEXT,
        session_version INTEGER NOT NULL DEFAULT 0,
        totp_secret TEXT,
        totp_confirmed_at TEXT,
        totp_last_step INTEGER NOT NULL DEFAULT 0
    );

    CREATE TABLE backup_codes (
        id INTEGER PRIMARY KEY,
        user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        code_hash TEXT NOT NULL,
        used_at TEXT
    );

    CREATE TABLE attempts (
        id INTEGER PRIMARY KEY,
        key TEXT NOT NULL,
        at TEXT NOT NULL
    );
    CREATE INDEX attempts_key_at ON attempts (key, at);

    CREATE TABLE audit_log (
        id INTEGER PRIMARY KEY,
        at TEXT NOT NULL,
        actor_id INTEGER,
        action TEXT NOT NULL,
        target TEXT NOT NULL DEFAULT '',
        detail TEXT NOT NULL DEFAULT ''
    );

    -- One table for every pick-list: cause areas, role types, and skills.
    CREATE TABLE terms (
        id INTEGER PRIMARY KEY,
        kind TEXT NOT NULL CHECK (kind IN ('cause', 'role', 'skill')),
        category TEXT NOT NULL DEFAULT '',
        name TEXT NOT NULL,
        description TEXT NOT NULL DEFAULT '',
        is_active INTEGER NOT NULL DEFAULT 1,
        sort INTEGER NOT NULL DEFAULT 0,
        UNIQUE (kind, category, name)
    );

    -- Which terms a volunteer or organization has picked.
    CREATE TABLE profile_terms (
        user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        term_id INTEGER NOT NULL REFERENCES terms(id),
        PRIMARY KEY (user_id, term_id)
    );

    CREATE TABLE volunteer_profiles (
        user_id INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
        phone TEXT NOT NULL DEFAULT '',
        city TEXT NOT NULL DEFAULT '',
        zip_code TEXT NOT NULL DEFAULT '',
        credentials_note TEXT NOT NULL DEFAULT '',
        days TEXT NOT NULL DEFAULT '[]',
        times TEXT NOT NULL DEFAULT '[]',
        commitments TEXT NOT NULL DEFAULT '[]',
        seasonality TEXT NOT NULL DEFAULT 'year_round',
        format TEXT NOT NULL DEFAULT 'either',
        travel_miles INTEGER NOT NULL DEFAULT 25,
        availability_note TEXT NOT NULL DEFAULT '',
        updated_at TEXT NOT NULL
    );

    CREATE TABLE organization_profiles (
        user_id INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
        name TEXT NOT NULL,
        mission TEXT NOT NULL DEFAULT '',
        city TEXT NOT NULL DEFAULT '',
        zip_code TEXT NOT NULL DEFAULT '',
        contact_name TEXT NOT NULL DEFAULT '',
        contact_email TEXT NOT NULL DEFAULT '',
        contact_phone TEXT NOT NULL DEFAULT '',
        website TEXT NOT NULL DEFAULT '',
        logo_filename TEXT NOT NULL DEFAULT '',
        status TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'approved', 'rejected')),
        review_note TEXT NOT NULL DEFAULT '',
        reviewed_by INTEGER REFERENCES users(id) ON DELETE SET NULL,
        reviewed_at TEXT,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    );
    """,
]

# --- starter category lists (PCC can change all of these in the admin console) ---

CAUSES = [
    "Hunger and food security",
    "Youth and education",
    "Foster care and family support",
    "Health and cancer support",
    "Housing and neighborhood improvement",
    "Seniors and aging",
    "Environment and shared spaces",
    "Arts and culture",
    "Career development and mentoring",
    "Veterans and military families",
    "Animal welfare",
    "Disaster relief and recovery",
    "Community events and fundraising",
]

# The seven role types named in the customer requirements, section 3A.
ROLES = [
    ("Board or committee service", "Serving on a board, committee, or advisory group."),
    ("Event support", "Helping set up, run, or break down an event."),
    ("Marketing or design help", "Social media, graphics, writing, photography, or video."),
    ("Professional or pro bono expertise", "Using a professional skill such as accounting, law, or facilitation."),
    ("Hands-on labor", "Physical, practical work such as building, cleaning, or sorting."),
    ("Mentoring", "One-on-one or small-group guidance for young people or adults."),
    ("Administrative support", "Office work, data entry, scheduling, or phone and email help."),
]

SKILLS = {
    "Professional": [
        "Accounting or bookkeeping", "Legal knowledge", "Marketing and communications",
        "Graphic design", "Web or IT support", "Fundraising and grant writing",
        "Event planning", "Facilitation and training", "Project management",
        "Photography or video", "Social media", "Nonprofit board experience",
        "Data and reporting",
    ],
    "Credentials": [
        "CPA", "Licensed attorney", "Licensed teacher",
        "Licensed counselor or social worker", "Nurse or healthcare license",
        "CPR or First Aid certified", "Valid driver's license",
    ],
    "Languages": [
        "English", "Spanish", "American Sign Language", "Mandarin Chinese",
        "Arabic", "French",
    ],
    "Physical": [
        "Can lift 25 pounds or more", "Can stand for several hours",
        "Comfortable with outdoor work", "Has a vehicle and can drive",
    ],
    "Hands-on": [
        "Cooking or food service", "Construction or repairs",
        "Gardening and landscaping", "Tutoring", "Driving or delivery",
    ],
}


def seed_terms(db):
    """Add the starter lists. Safe to run again; it never overwrites changes PCC has made."""
    for i, name in enumerate(CAUSES):
        db.execute(
            "INSERT OR IGNORE INTO terms (kind, category, name, sort) VALUES ('cause', '', ?, ?)",
            (name, i),
        )
    for i, (name, desc) in enumerate(ROLES):
        db.execute(
            "INSERT OR IGNORE INTO terms (kind, category, name, description, sort) VALUES ('role', '', ?, ?, ?)",
            (name, desc, i),
        )
    for cat, names in SKILLS.items():
        for i, name in enumerate(names):
            db.execute(
                "INSERT OR IGNORE INTO terms (kind, category, name, sort) VALUES ('skill', ?, ?, ?)",
                (cat, name, i),
            )
    db.commit()


# --- connection handling ---

def _connect(path):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    conn = sqlite3.connect(path, timeout=15)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def get_db():
    if "db" not in g:
        g.db = _connect(current_app.config["DATABASE"])
    return g.db


def close_db(_exc=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db(path):
    """Create or upgrade the database, then make sure the starter lists exist."""
    conn = _connect(path)
    try:
        conn.execute("PRAGMA journal_mode = WAL")
        version = conn.execute("PRAGMA user_version").fetchone()[0]
        for number, script in enumerate(MIGRATIONS[version:], start=version + 1):
            conn.executescript(script)
            conn.execute(f"PRAGMA user_version = {number}")
            conn.commit()
        seed_terms(conn)
    finally:
        conn.close()


def q(sql, args=()):
    return get_db().execute(sql, args).fetchall()


def q1(sql, args=()):
    return get_db().execute(sql, args).fetchone()


def run(sql, args=()):
    db = get_db()
    cur = db.execute(sql, args)
    db.commit()
    return cur


# --- sign-in throttling (a small stand-in for a rate-limit package) ---

def note_attempt(key):
    run("INSERT INTO attempts (key, at) VALUES (?, ?)", (key, iso()))
    if random.randrange(50) == 0:
        run("DELETE FROM attempts WHERE at < ?", (iso(utcnow() - timedelta(days=1)),))


def attempt_count(key, minutes):
    since = iso(utcnow() - timedelta(minutes=minutes))
    return q1("SELECT COUNT(*) AS n FROM attempts WHERE key = ? AND at > ?", (key, since))["n"]


def clear_attempts(key):
    run("DELETE FROM attempts WHERE key = ?", (key,))


def audit(action, actor_id=None, target="", detail=""):
    run(
        "INSERT INTO audit_log (at, actor_id, action, target, detail) VALUES (?, ?, ?, ?, ?)",
        (iso(), actor_id, action, str(target), detail),
    )


def init_app(app):
    app.teardown_appcontext(close_db)
    if app.config.get("AUTO_INIT_DB", True):
        init_db(app.config["DATABASE"])
