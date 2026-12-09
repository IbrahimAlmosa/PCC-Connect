# PCC Connect by Pitt County Cares

PCC Connect is a Flask + SQLite PCC Connect opportunity matching app. It includes PCC Connect and organization profiles, matching, mutual-interest connections, contact privacy controls, notifications, administrator tools, backups, and maintenance commands. See [`docs/SPECIFICATION.md`](docs/SPECIFICATION.md) for the full behavior and known limits.

## Run locally

Python 3.13 or newer is recommended. From the project folder, create and activate a virtual environment.

**Windows PowerShell**

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

**macOS or Linux**

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

For a local demo, keep `APP_ENV=development`, `MAIL_MODE=outbox`, and the local `PUBLIC_BASE_URL` in `.env`. Then run:

```sh
flask --app wsgi --env-file .env init-db
flask --app wsgi --env-file .env load-zips --file tests/fixtures/zips_fixture.csv
flask --app wsgi --env-file .env seed-demo --size small
flask --app wsgi --env-file .env run
```

Open `http://127.0.0.1:5000`. The demo accounts use the password printed by `seed-demo`. Emails are written to `instance/outbox/`; use the development outbox page to inspect them. Demo data is fictional. Do not use demo accounts on a live site.

To create the first administrator on a fresh database:

```sh
flask --app wsgi --env-file .env create-admin --email admin@example.org
```

The admin must set up two-step sign-in the first time they sign in.

## Run the tests

```sh
python -m unittest discover -s tests -t .
```

## Commands

All commands run from the project folder with the virtual environment active.

| Purpose | Example |
| --- | --- |
| Create or upgrade the database | `flask --app wsgi --env-file .env init-db` |
| Create the first administrator | `flask --app wsgi --env-file .env create-admin --email name@example.org` |
| Reset an administrator’s two-step sign-in | `flask --app wsgi --env-file .env reset-mfa --email name@example.org` |
| Load ZIP centroids | `flask --app wsgi --env-file .env load-zips --file data/zips.csv` |
| Seed fictional demo data | `flask --app wsgi --env-file .env seed-demo --size small` |
| Change an Appendix A technical setting | `flask --app wsgi --env-file .env set-setting reminder_hour 8` |
| Send due reminders | `flask --app wsgi --env-file .env send-reminders` |
| Retry eligible emails | `flask --app wsgi --env-file .env retry-emails` |
| Make a backup | `flask --app wsgi --env-file .env backup` |
| Restore a backup into an empty database | `flask --app wsgi --env-file .env restore-backup --file backups/pcc-YYYYMMDD-HHMMSS.zip` |
| Remove old retained records | `flask --app wsgi --env-file .env purge-old` |

The full `seed-demo --size full` performance fixture is not included in this working slice. The production refusal is implemented for both `small` and `full`; do not use demo data in production.

The optional `python scripts/timing.py https://your-live-site.example` probe checks the public home and health endpoint five times each. It is a smoke measurement only; it does not create the Table J-2 data set or replace the required load test.

## Production configuration

Use `APP_ENV=production`, a new random `SECRET_KEY` of at least 32 characters, an `https://` `PUBLIC_BASE_URL`, durable paths for `DATABASE_PATH`, `UPLOAD_DIR`, `OUTBOX_DIR`, and `BACKUP_DIR`, and `SCHEDULED_JOBS_ENABLED=1` only after the host’s scheduled tasks are configured. The application refuses production startup with a missing/short/default key or a non-HTTPS public URL.

`MAIL_MODE=api` uses Brevo and requires `BREVO_API_KEY`; `smtp` uses `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, and `SMTP_PASSWORD`. `outbox` saves plain text messages locally and does not deliver them. Never commit `.env` or a real key. See [`.env.example`](.env.example) for the full list.

Set up the four scheduled commands from the administrator and technical guides. Before launch, complete [`docs/GO_LIVE.md`](docs/GO_LIVE.md), arrange for PCC to own the host, domain, email and GitHub accounts, and have PCC review the draft Terms, Privacy and retention periods.

## Handoff documents

- [Administrator’s guide](docs/ADMINISTRATOR_GUIDE.md)
- [User guide](docs/USER_GUIDE.md)
- [Technical helper’s guide](docs/TECHNICAL_HELPER_GUIDE.md)
- [Go-live checklist](docs/GO_LIVE.md)
- [Test record](docs/TEST_RECORD.md)
- [PCC account ownership list](docs/ACCOUNT_LIST.md)
- [Open questions](docs/OPEN_QUESTIONS.md)

The latest implementation and its test results are not a substitute for the manual, accessibility, real-email, host, backup-restore and PCC policy sign-offs listed in the go-live checklist.
