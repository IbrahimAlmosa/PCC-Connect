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
    # 2: opportunities, matching, responses, connections and notices.
    """
    ALTER TABLE volunteer_profiles ADD COLUMN birth_date TEXT;
    ALTER TABLE volunteer_profiles ADD COLUMN background_check_consent INTEGER
        CHECK (background_check_consent IN (0, 1));

    CREATE TABLE opportunities (
        id INTEGER PRIMARY KEY,
        organization_id INTEGER NOT NULL REFERENCES organization_profiles(user_id) ON DELETE CASCADE,
        created_by INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        role_term_id INTEGER NOT NULL REFERENCES terms(id),
        title TEXT NOT NULL,
        description TEXT NOT NULL DEFAULT '',
        commitment TEXT NOT NULL CHECK (commitment IN ('one_time','short_term','ongoing')),
        start_at TEXT NOT NULL,
        end_at TEXT NOT NULL CHECK (end_at > start_at),
        recurrence TEXT NOT NULL DEFAULT 'none' CHECK (recurrence IN ('none','weekly')),
        city TEXT NOT NULL DEFAULT '',
        zip_code TEXT NOT NULL DEFAULT '',
        street_address TEXT NOT NULL DEFAULT '',
        share_address INTEGER NOT NULL DEFAULT 0 CHECK (share_address IN (0,1)),
        work_mode TEXT NOT NULL DEFAULT 'on_site' CHECK (work_mode IN ('on_site','hybrid','remote')),
        spots INTEGER NOT NULL DEFAULT 1 CHECK (spots BETWEEN 1 AND 999),
        min_age INTEGER NOT NULL DEFAULT 18 CHECK (min_age BETWEEN 18 AND 99),
        background_check INTEGER NOT NULL DEFAULT 0 CHECK (background_check IN (0,1)),
        expires_on TEXT,
        status TEXT NOT NULL DEFAULT 'active' CHECK (status IN ('active','paused','filled','expired')),
        is_hidden INTEGER NOT NULL DEFAULT 0 CHECK (is_hidden IN (0,1)),
        deleted_at TEXT,
        submit_key TEXT,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL,
        CHECK (recurrence = 'none' OR expires_on IS NOT NULL)
    );

    CREATE TABLE opportunity_terms (
        opportunity_id INTEGER NOT NULL REFERENCES opportunities(id) ON DELETE CASCADE,
        term_id INTEGER NOT NULL REFERENCES terms(id),
        is_required INTEGER NOT NULL DEFAULT 1 CHECK (is_required IN (0,1)),
        PRIMARY KEY (opportunity_id, term_id)
    );

    CREATE TABLE interests (
        id INTEGER PRIMARY KEY,
        volunteer_id INTEGER NOT NULL REFERENCES volunteer_profiles(user_id) ON DELETE CASCADE,
        opportunity_id INTEGER NOT NULL REFERENCES opportunities(id) ON DELETE CASCADE,
        initiated_by TEXT NOT NULL CHECK (initiated_by IN ('volunteer','organization')),
        response TEXT NOT NULL CHECK (response IN ('interested','declined')),
        match_score_tenths INTEGER CHECK (match_score_tenths BETWEEN 0 AND 1000),
        submitted_at TEXT NOT NULL,
        decision_status TEXT NOT NULL DEFAULT 'pending'
            CHECK (decision_status IN ('pending','accepted','declined','withdrawn')),
        decision_at TEXT,
        decided_by INTEGER REFERENCES users(id) ON DELETE SET NULL,
        withdrawn_at TEXT,
        UNIQUE (volunteer_id, opportunity_id),
        CHECK (decided_by IS NULL OR initiated_by = 'volunteer'),
        CHECK ((decision_status = 'pending') = (decision_at IS NULL)),
        CHECK ((decision_status = 'withdrawn') = (withdrawn_at IS NOT NULL)),
        CHECK (response = 'interested' OR decision_status = 'declined')
    );

    CREATE TABLE connections (
        id INTEGER PRIMARY KEY,
        interest_id INTEGER NOT NULL UNIQUE REFERENCES interests(id) ON DELETE CASCADE,
        confirmed_at TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'confirmed' CHECK (status IN ('confirmed','ended')),
        ended_at TEXT,
        CHECK ((status = 'ended') = (ended_at IS NOT NULL))
    );

    CREATE TABLE saved_opportunities (
        volunteer_id INTEGER NOT NULL REFERENCES volunteer_profiles(user_id) ON DELETE CASCADE,
        opportunity_id INTEGER NOT NULL REFERENCES opportunities(id) ON DELETE CASCADE,
        saved_at TEXT NOT NULL,
        PRIMARY KEY (volunteer_id, opportunity_id)
    );

    CREATE TABLE notifications (
        id INTEGER PRIMARY KEY,
        user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        opportunity_id INTEGER REFERENCES opportunities(id) ON DELETE SET NULL,
        connection_id INTEGER REFERENCES connections(id) ON DELETE SET NULL,
        type TEXT NOT NULL CHECK (type IN ('interest_received','organization_interested',
            'connection_confirmed','new_match','opportunity_changed','volunteer_withdrew',
            'commitment_reminder','approval_decision','ending_soon','admin_action')),
        channel TEXT NOT NULL CHECK (channel IN ('email','in_app')),
        delivery_status TEXT NOT NULL DEFAULT 'pending'
            CHECK (delivery_status IN ('pending','sent','failed','skipped')),
        subject TEXT NOT NULL DEFAULT '',
        body TEXT NOT NULL DEFAULT '',
        attempts INTEGER NOT NULL DEFAULT 0,
        dedupe_key TEXT NOT NULL UNIQUE,
        created_at TEXT NOT NULL,
        sent_at TEXT,
        read_at TEXT
    );

    CREATE TABLE matching_rules (
        id INTEGER PRIMARY KEY,
        criterion TEXT NOT NULL UNIQUE CHECK (criterion IN
            ('skills','role_type','cause','schedule','commitment','distance')),
        weight INTEGER NOT NULL CHECK (weight BETWEEN 0 AND 100),
        is_active INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0,1)),
        updated_by INTEGER REFERENCES users(id) ON DELETE SET NULL,
        updated_at TEXT NOT NULL
    );

    CREATE TABLE zip_centroids (
        zip_code TEXT PRIMARY KEY CHECK (length(zip_code) = 5 AND zip_code NOT GLOB '*[^0-9]*'),
        city TEXT NOT NULL DEFAULT '',
        state TEXT NOT NULL DEFAULT '',
        latitude REAL NOT NULL CHECK (latitude BETWEEN -90 AND 90),
        longitude REAL NOT NULL CHECK (longitude BETWEEN -180 AND 180)
    );

    CREATE INDEX ix_opp_status_exp ON opportunities(status, expires_on);
    CREATE INDEX ix_opp_org ON opportunities(organization_id, deleted_at);
    CREATE UNIQUE INDEX ux_opp_submit_key ON opportunities(submit_key) WHERE submit_key IS NOT NULL AND submit_key <> '';
    CREATE INDEX ix_oppterms_term ON opportunity_terms(term_id);
    CREATE INDEX ix_int_opp ON interests(opportunity_id, decision_status);
    CREATE INDEX ix_int_vol ON interests(volunteer_id, decision_status);
    CREATE INDEX ix_saved_opp ON saved_opportunities(opportunity_id);
    CREATE INDEX ix_notif_user ON notifications(user_id, read_at);
    CREATE INDEX ix_notif_status ON notifications(delivery_status, created_at);

    INSERT INTO matching_rules (criterion, weight, updated_at) VALUES
        ('skills',30,'1970-01-01T00:00:00+00:00'),
        ('role_type',20,'1970-01-01T00:00:00+00:00'),
        ('cause',15,'1970-01-01T00:00:00+00:00'),
        ('schedule',15,'1970-01-01T00:00:00+00:00'),
        ('commitment',10,'1970-01-01T00:00:00+00:00'),
        ('distance',10,'1970-01-01T00:00:00+00:00');
    """,
    # 3: management tables, privacy-limited views and site settings.
    """
    ALTER TABLE users ADD COLUMN pending_email TEXT;
    ALTER TABLE users ADD COLUMN pending_email_at TEXT;
    ALTER TABLE users ADD COLUMN deleted_at TEXT;
    ALTER TABLE users ADD COLUMN email_reminders INTEGER NOT NULL DEFAULT 1 CHECK (email_reminders IN (0,1));
    ALTER TABLE users ADD COLUMN terms_accepted_at TEXT;

    ALTER TABLE organization_profiles ADD COLUMN verification_note TEXT NOT NULL DEFAULT '';
    ALTER TABLE organization_profiles ADD COLUMN info_requested_at TEXT;
    ALTER TABLE organization_profiles ADD COLUMN info_received_at TEXT;
    ALTER TABLE organization_profiles ADD COLUMN deletion_requested_at TEXT;
    ALTER TABLE organization_profiles ADD COLUMN is_hidden INTEGER NOT NULL DEFAULT 0 CHECK (is_hidden IN (0,1));
    ALTER TABLE organization_profiles ADD COLUMN name_key TEXT NOT NULL DEFAULT '';
    ALTER TABLE volunteer_profiles ADD COLUMN is_hidden INTEGER NOT NULL DEFAULT 0 CHECK (is_hidden IN (0,1));

    CREATE TABLE moderation_actions (
        id INTEGER PRIMARY KEY,
        at TEXT NOT NULL,
        admin_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
        target_type TEXT NOT NULL CHECK (target_type IN ('organization','volunteer','opportunity')),
        target_id INTEGER NOT NULL,
        action TEXT NOT NULL CHECK (action IN ('remove','restore','correct')),
        fields TEXT NOT NULL DEFAULT '',
        reason TEXT NOT NULL
    );
    CREATE TABLE job_runs (
        id INTEGER PRIMARY KEY,
        job TEXT NOT NULL CHECK (job IN ('send-reminders','retry-emails','backup','purge-old')),
        started_at TEXT NOT NULL,
        finished_at TEXT,
        status TEXT NOT NULL CHECK (status IN ('running','ok','failed')),
        detail TEXT NOT NULL DEFAULT ''
    );
    CREATE TABLE invitations (
        id INTEGER PRIMARY KEY,
        email TEXT NOT NULL COLLATE NOCASE,
        first_name TEXT NOT NULL,
        last_name TEXT NOT NULL,
        token_hash TEXT NOT NULL UNIQUE,
        invited_by INTEGER REFERENCES users(id) ON DELETE SET NULL,
        created_at TEXT NOT NULL,
        expires_at TEXT NOT NULL,
        used_at TEXT
    );
    CREATE TABLE site_settings (
        key TEXT PRIMARY KEY,
        value TEXT NOT NULL,
        updated_at TEXT NOT NULL,
        updated_by INTEGER REFERENCES users(id) ON DELETE SET NULL
    );

    CREATE UNIQUE INDEX ux_users_pending_email ON users(pending_email COLLATE NOCASE)
        WHERE pending_email IS NOT NULL AND pending_email <> '';
    CREATE INDEX ix_users_role ON users(role, is_active);
    CREATE INDEX ix_audit_at ON audit_log(at);
    CREATE INDEX ix_audit_action ON audit_log(action, at);
    CREATE INDEX profile_terms_term ON profile_terms(term_id, user_id);
    CREATE INDEX ix_org_status ON organization_profiles(status, created_at);
    UPDATE organization_profiles SET name_key = normalize_org_name(name);
    CREATE UNIQUE INDEX ux_org_name_zip ON organization_profiles(name_key, zip_code)
        WHERE status IN ('pending','approved') AND name_key <> '';
    CREATE INDEX ix_mod_target ON moderation_actions(target_type, target_id, at);
    CREATE INDEX ix_jobruns_job ON job_runs(job, started_at);
    CREATE INDEX ix_invitations_email ON invitations(email);

    UPDATE audit_log SET detail = '' WHERE action IN
        ('org_approved','org_rejected','mfa_reset','user_activated','user_deactivated','admin_invited');

    CREATE VIEW v_match_volunteers AS
      SELECT u.id AS volunteer_id, u.first_name, u.created_at, vp.birth_date, vp.city, vp.zip_code,
             vp.days, vp.times, vp.commitments, vp.seasonality, vp.format, vp.travel_miles,
             vp.background_check_consent,
             CASE WHEN u.email_verified_at IS NOT NULL THEN 1 ELSE 0 END AS email_confirmed
      FROM users u JOIN volunteer_profiles vp ON vp.user_id = u.id
      WHERE u.role = 'volunteer' AND u.is_active = 1 AND u.deleted_at IS NULL AND vp.is_hidden = 0;

    CREATE VIEW v_match_opportunities AS
      SELECT o.id AS opportunity_id, o.organization_id, op.name AS org_name, op.city AS org_city,
             op.mission AS org_mission, op.logo_filename AS org_logo,
             CASE WHEN op.status = 'approved' THEN 1 ELSE 0 END AS org_approved,
             o.title, o.description, o.role_term_id, t.name AS role_name, o.commitment,
             o.start_at, o.end_at, o.recurrence, o.city, o.zip_code, o.work_mode, o.spots,
             o.spots - (SELECT COUNT(*) FROM interests i JOIN connections c ON c.interest_id = i.id
                        WHERE i.opportunity_id = o.id AND c.status = 'confirmed') AS spots_left,
             o.min_age, o.background_check, o.expires_on, o.status, o.created_at
      FROM opportunities o
      JOIN organization_profiles op ON op.user_id = o.organization_id
      JOIN users u ON u.id = op.user_id
      JOIN terms t ON t.id = o.role_term_id
      WHERE o.deleted_at IS NULL AND o.is_hidden = 0 AND u.is_active = 1 AND u.deleted_at IS NULL
        AND op.is_hidden = 0;

    CREATE VIEW v_volunteer_cards AS
      SELECT u.id AS volunteer_id, u.first_name, vp.city, vp.credentials_note, vp.availability_note,
             vp.days, vp.times, vp.commitments, vp.seasonality, u.created_at,
             CASE WHEN u.email_verified_at IS NOT NULL THEN 1 ELSE 0 END AS email_confirmed
      FROM users u JOIN volunteer_profiles vp ON vp.user_id = u.id
      WHERE u.role = 'volunteer' AND u.is_active = 1 AND u.deleted_at IS NULL AND vp.is_hidden = 0;

    INSERT INTO site_settings (key,value,updated_at) VALUES
      ('pcc_phone','(252) 555-0100','1970-01-01T00:00:00+00:00'),
      ('pcc_email','contact@example.org','1970-01-01T00:00:00+00:00'),
      ('product_name','VOLUNTR','1970-01-01T00:00:00+00:00'),
      ('reminder_hour','8','1970-01-01T00:00:00+00:00'),
      ('reminder_lead_hours','24','1970-01-01T00:00:00+00:00'),
      ('ending_soon_days','3','1970-01-01T00:00:00+00:00'),
      ('no_interest_days','10','1970-01-01T00:00:00+00:00'),
      ('fit_excellent_min_tenths','850','1970-01-01T00:00:00+00:00'),
      ('fit_good_min_tenths','700','1970-01-01T00:00:00+00:00'),
      ('inactive_months','24','1970-01-01T00:00:00+00:00');
    """,
    # 4: update the original default product name without overwriting PCC's custom value.
    """
    UPDATE site_settings
       SET value = 'Volunteer Network'
     WHERE key = 'product_name' AND value = 'VOLUNTR';
    """,
    # 5: rename the prior default while keeping any custom PCC product name intact.
    """
    UPDATE site_settings
       SET value = 'PCC Connect'
     WHERE key = 'product_name' AND value = 'Volunteer Network';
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
    conn.create_function("normalize_org_name", 1, normalize_org_name, deterministic=True)
    return conn


def normalize_org_name(name):
    """Build the duplicate-registration key defined in FR-01 and Table H-3."""
    return ''.join(char for char in (name or '').casefold() if char.isalnum())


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
            conn.executescript(f"BEGIN IMMEDIATE;\n{script}\nPRAGMA user_version = {number};\nCOMMIT;")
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
    from .textcheck import find_contact

    detail = str(detail or "")
    if find_contact(detail, kinds=("email", "phone")):
        if current_app.testing:
            raise ValueError("Audit detail must not contain contact information.")
        detail = "Detail removed: looked like contact information."
    run(
        "INSERT INTO audit_log (at, actor_id, action, target, detail) VALUES (?, ?, ?, ?, ?)",
        (iso(), actor_id, action, str(target), detail),
    )


def init_app(app):
    app.teardown_appcontext(close_db)
    if app.config.get("AUTO_INIT_DB", True):
        init_db(app.config["DATABASE"])
