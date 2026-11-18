"""Command-line tasks:  flask --app wsgi <command>

  init-db     create or upgrade the database (also runs automatically at start-up)
  create-admin  make the first PCC administrator
  reset-mfa   clear two-step sign-in for someone locked out
  seed-demo   fill the site with made-up volunteers and organizations for demos (never in production)
"""
import json
import sqlite3
import csv
import re
from datetime import datetime
from pathlib import Path

import click
from flask import current_app

from .db import get_db, init_db, iso, q, q1
from .security import hash_password, password_problems

DEMO_DOMAIN = "@example.org"
DEMO_PASSWORD = "Demo-Pass-2026"


def init_app(app):
    @app.cli.command("init-db")
    def init_db_command():
        init_db(current_app.config["DATABASE"])
        click.echo("Database is ready.")

    @app.cli.command("create-admin")
    @click.option("--email", prompt=True)
    @click.option("--first-name", prompt=True)
    @click.option("--last-name", prompt=True)
    @click.password_option()
    def create_admin(email, first_name, last_name, password):
        email = email.strip().lower()
        problems = password_problems(password, email, first_name, last_name)
        if problems:
            raise click.ClickException(" ".join(problems))
        db = get_db()
        try:
            with db:
                db.execute(
                    "INSERT INTO users (email, password_hash, role, first_name, last_name, "
                    "email_verified_at, created_at) VALUES (?, ?, 'admin', ?, ?, ?, ?)",
                    (email, hash_password(password), first_name.strip(), last_name.strip(), iso(), iso()),
                )
        except sqlite3.IntegrityError:
            raise click.ClickException("An account with that email already exists.")
        click.echo(f"Administrator {email} created. They will set up two-step sign-in at first sign-in.")

    @app.cli.command("reset-mfa")
    @click.option("--email", prompt=True)
    def reset_mfa(email):
        db = get_db()
        user = q1("SELECT id FROM users WHERE email = ?", (email.strip().lower(),))
        if not user:
            raise click.ClickException("No account with that email.")
        with db:
            db.execute("UPDATE users SET totp_secret = NULL, totp_confirmed_at = NULL, totp_last_step = 0, "
                       "session_version = session_version + 1 WHERE id = ?", (user["id"],))
            db.execute("DELETE FROM backup_codes WHERE user_id = ?", (user["id"],))
        click.echo("Two-step sign-in cleared. They will set it up again at next sign-in.")

    @app.cli.command("seed-demo")
    @click.option("--size", type=click.Choice(["small", "full"], case_sensitive=False), default="small")
    @click.option("--reset", is_flag=True, help="Remove earlier demo accounts first.")
    def seed_demo(size, reset):
        if current_app.config["APP_ENV"] == "production":
            raise click.ClickException("seed-demo is for demos only and will not run in production.")
        if size == "full":
            raise click.ClickException("The full load-test data set is not included in this working slice.")
        seed(reset)
        click.echo(f"Demo data ready. Every demo account uses the password {DEMO_PASSWORD}")
        click.echo(f"  Administrator: admin{DEMO_DOMAIN}  (sets up two-step sign-in at first sign-in)")
        click.echo(f"  Volunteer:     maria.lopez{DEMO_DOMAIN}")
        click.echo(f"  Organization:  pantry{DEMO_DOMAIN} (approved)   arts{DEMO_DOMAIN} (waiting for review)")

    @app.cli.command("load-zips")
    @click.option("--file", "filename", required=True, type=click.Path(exists=True, dir_okay=False, path_type=Path))
    def load_zips(filename):
        """Load or update ZIP centroids from a CSV without partial writes."""
        rows = []
        try:
            with filename.open("r", encoding="utf-8-sig", newline="") as stream:
                reader = csv.DictReader(stream)
                if not reader.fieldnames or not {"code", "city", "latitude", "longitude"}.issubset(reader.fieldnames):
                    raise ValueError("CSV headers must be code, city, latitude, longitude.")
                for line, row in enumerate(reader, start=2):
                    code = (row.get("code") or "").strip()
                    city = (row.get("city") or "").strip()
                    state = (row.get("state") or "").strip()
                    if not re.fullmatch(r"\d{5}", code):
                        raise ValueError(f"line {line}: code must contain exactly five digits")
                    try:
                        latitude = float(row.get("latitude", ""))
                        longitude = float(row.get("longitude", ""))
                    except (TypeError, ValueError):
                        raise ValueError(f"line {line}: latitude and longitude must be numbers") from None
                    if not (-90 <= latitude <= 90 and -180 <= longitude <= 180):
                        raise ValueError(f"line {line}: coordinates are outside their allowed ranges")
                    rows.append((code, city, state, latitude, longitude))
        except (OSError, UnicodeError, csv.Error, ValueError) as exc:
            raise click.ClickException(f"Could not load ZIP codes: {exc}") from None
        if not rows:
            raise click.ClickException("Could not load ZIP codes: the CSV has no data rows.")
        db = get_db()
        try:
            with db:
                db.executemany(
                    "INSERT INTO zip_centroids (zip_code, city, state, latitude, longitude) "
                    "VALUES (?, ?, ?, ?, ?) ON CONFLICT(zip_code) DO UPDATE SET "
                    "city=excluded.city, state=excluded.state, latitude=excluded.latitude, longitude=excluded.longitude",
                    rows,
                )
        except sqlite3.DatabaseError as exc:
            raise click.ClickException(f"Could not load ZIP codes: {exc}") from None
        click.echo(f"Loaded {len(rows)} ZIP-code rows.")

    @app.cli.command("set-setting")
    @click.argument("key")
    @click.argument("value")
    def set_setting(key, value):
        """Change a technical site setting by its Appendix A key."""
        from .settings import TECHNICAL_SETTINGS, validate_setting

        db = get_db()
        row = q1("SELECT key FROM site_settings WHERE key = ?", (key,))
        if row is None:
            raise click.ClickException(f"Unknown setting: {key}")
        if key not in TECHNICAL_SETTINGS:
            raise click.ClickException(f"{key} is changed on the Site details page, not with this command.")
        try:
            normalized = validate_setting(key, value, db=db)
        except ValueError as exc:
            raise click.ClickException(str(exc)) from None
        with db:
            db.execute("UPDATE site_settings SET value = ?, updated_at = ? WHERE key = ?",
                       (normalized, iso(), key))
        click.echo(f"Updated setting {key}.")

    @app.cli.command("retry-emails")
    def retry_emails():
        from .jobs import retry_emails as do_retry
        _run_cli_job(do_retry)

    @app.cli.command("send-reminders")
    def send_reminders_command():
        from .jobs import send_reminders as do_send
        _run_cli_job(do_send)

    @app.cli.command("backup")
    def backup_command():
        from .jobs import backup as do_backup
        _run_cli_job(do_backup)

    @app.cli.command("purge-old")
    def purge_old_command():
        from .jobs import purge_old as do_purge
        _run_cli_job(do_purge)

    @app.cli.command("restore-backup")
    @click.option("--file", "filename", required=True, type=click.Path(exists=True, dir_okay=False))
    @click.option("--replace", is_flag=True)
    def restore_backup_command(filename, replace):
        from .jobs import restore_backup
        try:
            restore_backup(filename, replace)
        except (ValueError, OSError, sqlite3.DatabaseError) as exc:
            raise click.ClickException(str(exc)) from None
        click.echo("Backup restored. Run flask init-db, then reload the web app.")


def _run_cli_job(function):
    try:
        detail, _ok = function()
    except RuntimeError as exc:
        raise click.ClickException(str(exc)) from None
    click.echo(detail)


# ----------------------------------------------------------------- demo data (all made up)

VOLUNTEERS = [
    ("Maria", "Lopez", "Greenville", "27834", ["Hunger and food security", "Community events and fundraising"],
     ["Event support", "Administrative support"], ["Spanish", "English"], ["sat", "sun"], ["morning", "afternoon"],
     ["one_time", "short_term"], "year_round", "in_person", 10),
    ("James", "Carter", "Winterville", "28590", ["Youth and education", "Career development and mentoring"],
     ["Mentoring", "Professional or pro bono expertise"], ["CPA", "Accounting or bookkeeping", "English"],
     ["tue", "thu"], ["evening"], ["ongoing"], "year_round", "either", 25),
    ("Aisha", "Rahman", "Greenville", "27858", ["Health and cancer support", "Community events and fundraising"],
     ["Marketing or design help", "Event support"], ["Graphic design", "Social media", "English", "Arabic"],
     ["mon", "wed", "fri"], ["afternoon", "evening"], ["short_term", "ongoing"], "school_year", "remote", 25),
    ("Tyler", "Brooks", "Greenville", "27858", ["Environment and shared spaces", "Housing and neighborhood improvement"],
     ["Hands-on labor", "Event support"], ["Can lift 25 pounds or more", "Construction or repairs", "Comfortable with outdoor work"],
     ["sat"], ["morning"], ["one_time"], "year_round", "in_person", 10),
    ("Linda", "Whitaker", "Ayden", "28513", ["Seniors and aging", "Arts and culture"],
     ["Board or committee service", "Professional or pro bono expertise"], ["Licensed attorney", "Legal knowledge", "Nonprofit board experience"],
     ["tue", "wed"], ["morning", "afternoon"], ["ongoing"], "year_round", "either", 25),
    ("Devon", "Price", "Greenville", "27834", ["Youth and education", "Animal welfare"],
     ["Mentoring", "Administrative support"], ["Tutoring", "Data and reporting"],
     ["mon", "tue", "wed", "thu"], ["evening"], ["short_term"], "school_year", "in_person", 5),
    ("Priya", "Nair", "Farmville", "27828", ["Foster care and family support", "Health and cancer support"],
     ["Professional or pro bono expertise", "Mentoring"], ["Licensed counselor or social worker", "Facilitation and training", "CPR or First Aid certified"],
     ["sat", "sun"], ["morning", "afternoon", "evening"], ["one_time", "short_term", "ongoing"], "year_round", "either", 50),
    ("Samuel", "Greene", "Greenville", "27858", ["Hunger and food security", "Veterans and military families"],
     ["Hands-on labor", "Event support"], ["Has a vehicle and can drive", "Driving or delivery", "Cooking or food service"],
     ["fri", "sat"], ["afternoon"], ["one_time", "ongoing"], "year_round", "in_person", 25),
]

ORGS = [
    ("pantry", "Riverbend Community Pantry", "Greenville", "27834", "approved",
     "We give neighbors in need groceries, fresh produce, and a welcoming place to ask for help.",
     ["Hunger and food security"], "Dana Whitfield", "https://www.example.org/riverbend", ""),
    ("mentors", "Tar River Youth Mentors", "Greenville", "27858", "approved",
     "We pair local students with adult mentors who help with schoolwork, confidence, and career planning.",
     ["Youth and education", "Career development and mentoring"], "Marcus Hill", "https://www.example.org/mentors", ""),
    ("garden", "Eastside Neighborhood Garden", "Winterville", "28590", "approved",
     "We turn empty lots into shared gardens and teach neighbors how to grow food together.",
     ["Environment and shared spaces", "Hunger and food security", "Housing and neighborhood improvement"],
     "Rosa Delgado", "", ""),
    ("arts", "Coastal Plain Arts Collective", "Greenville", "27834", "pending",
     "We bring free music, theater, and art classes to neighborhoods that rarely host them.",
     ["Arts and culture", "Youth and education"], "Ellis Monroe", "https://www.example.org/arts", ""),
    ("rescue", "Harbor Animal Rescue", "Ayden", "28513", "rejected",
     "Fostering and adoption for dogs and cats.", ["Animal welfare"], "Pat Gordon", "",
     "Please add the city where your volunteers will work and a sentence on how volunteers are supervised."),
]


def _term_id(kind, name):
    row = q1("SELECT id FROM terms WHERE kind = ? AND name = ?", (kind, name))
    if row is None:
        raise click.ClickException(f"Missing category: {name}")
    return row["id"]


def seed(reset=False):
    db = get_db()
    if reset:
        with db:
            db.execute("DELETE FROM users WHERE email LIKE ?", (f"%{DEMO_DOMAIN}",))
    now = iso()
    pw = hash_password(DEMO_PASSWORD)

    def add_user(email, role, first, last, **extra):
        try:
            cur = db.execute(
                "INSERT INTO users (email, password_hash, role, first_name, last_name, email_verified_at, "
                "age_confirmed_at, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (email, pw, role, first, last, now, now if role == "volunteer" else None, now))
        except sqlite3.IntegrityError:
            return None
        return cur.lastrowid

    with db:
        add_user(f"admin{DEMO_DOMAIN}", "admin", "Alex", "Admin")
        for (first, last, city, zip_code, causes, roles, skills, days, times, commitments,
             season, fmt, miles) in VOLUNTEERS:
            uid = add_user(f"{first.lower()}.{last.lower()}{DEMO_DOMAIN}", "volunteer", first, last)
            if uid is None:
                continue
            db.execute(
                "INSERT INTO volunteer_profiles (user_id, city, zip_code, birth_date, days, times, commitments, seasonality, "
                "format, travel_miles, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (uid, city, zip_code, "1990-01-01", json.dumps(days), json.dumps(times), json.dumps(commitments),
                 season, fmt, miles, now))
            for name in causes:
                db.execute("INSERT INTO profile_terms VALUES (?, ?)", (uid, _term_id("cause", name)))
            for name in roles:
                db.execute("INSERT INTO profile_terms VALUES (?, ?)", (uid, _term_id("role", name)))
            for name in skills:
                db.execute("INSERT INTO profile_terms VALUES (?, ?)", (uid, _term_id("skill", name)))
        admin = q1("SELECT id FROM users WHERE email = ?", (f"admin{DEMO_DOMAIN}",))["id"]
        for key, name, city, zip_code, status, mission, causes, contact, site, note in ORGS:
            first, last = contact.split(" ", 1)
            uid = add_user(f"{key}{DEMO_DOMAIN}", "organization", first, last)
            if uid is None:
                continue
            db.execute(
                "INSERT INTO organization_profiles (user_id, name, mission, city, zip_code, contact_name, "
                "contact_email, website, status, review_note, reviewed_by, reviewed_at, created_at, updated_at) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (uid, name, mission, city, zip_code, contact, f"{key}{DEMO_DOMAIN}", site, status, note,
                 admin if status != "pending" else None, now if status != "pending" else None, now, now))
            for cause in causes:
                db.execute("INSERT INTO profile_terms VALUES (?, ?)", (uid, _term_id("cause", cause)))
