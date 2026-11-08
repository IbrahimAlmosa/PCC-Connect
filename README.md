# Pitt County Cares: Volunteer Connect

Sprint 4, slice 1: **accounts and profiles.** Flask + SQLite, no paid services.

## What works now
- Volunteer sign-up with an 18+ check (date of birth is checked once, never stored)
- Organization sign-up, held as *pending* until a PCC administrator approves it (emails sent on approve / send back)
- Sign-in, email confirmation, password reset, change password, volunteer self-delete
- Two-step sign-in (authenticator app + backup codes): **required for administrators, optional for organizations, not offered to volunteers**
- Volunteer profile in four steps: like / willing / can / when (requirements 3B)
- Organization profile with logo upload
- Admin console: organization review queue, editable category lists (cause areas, role types, skills), accounts (deactivate, reset two-step, invite another admin)
- Phone-first, 18px+ text, labelled forms, keyboard and screen-reader friendly

## Not built yet (next slices)
Opportunity posting, matching and cards, mutual-interest connection, other notifications, reports. Hours tracking is left out on purpose (requirements 3G).

## Run it
    python -m venv .venv && source .venv/bin/activate
    pip install -r requirements.txt
    cp .env.example .env            # MAIL_MODE=file shows emails at /dev/outbox
    flask --app wsgi --env-file .env seed-demo     # made-up data; password Demo-Pass-2026
    flask --app wsgi --env-file .env run

Demo logins: `admin@example.org` (sets up two-step at first sign-in), `maria.lopez@example.org`, `pantry@example.org`, `arts@example.org` (pending).
Real first admin: `flask --app wsgi create-admin`. Locked-out admin: `flask --app wsgi reset-mfa --email ...`.

## Tests
    python -m unittest discover -s tests -t .      # 96 tests

## Hosting and handoff
Settings are environment variables (see `.env.example`), so hosting is a config choice. Production needs: `APP_ENV=production`, a real `SECRET_KEY`, `DATABASE_PATH` and `UPLOAD_DIR` on storage that survives redeploys (free hosts that wipe disk lose data), real email (`MAIL_MODE=smtp`; some free hosts block SMTP ports), and `gunicorn --preload wsgi:app`. Back up the `.sqlite3` file and the uploads folder. Keep the GitHub repo and hosting accounts under PCC ownership.

## Known gaps
- Two-step setup shows the key as text; a QR code needs one extra package.
- Terms and privacy pages are drafts with [brackets] for PCC and counsel.
- Changing a sign-in email is done by contacting PCC.
- Built and tested only on Flask 3.1 / Python 3.13 in a sandbox without package-index access; run `pip install -r requirements.txt` and the tests once on your machine.
