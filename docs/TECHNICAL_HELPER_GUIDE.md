# PCC Connect technical helper guide

This guide describes the Flask + SQLite working slice. It is not a host-specific production runbook. Choose and document the host, domain, mail provider, proxy configuration, and account owners before go-live.

## Install and configure

Follow the OS-specific commands in the repository `README.md`. Copy `.env.example` to `.env`; set a unique production secret of at least 32 characters, `APP_ENV=production`, an HTTPS `PUBLIC_BASE_URL`, persistent storage paths, and the selected mail-provider settings. Keep `.env`, the database, uploads and backups out of source control. Restrict the host account and filesystem permissions.

Run `init-db`, load a PCC-approved ZIP centroid CSV with `load-zips`, create the initial administrator, and verify `/healthz`. Do not enable `TRUST_PROXY` until the chosen host's forwarded-address behavior has been checked. The ZIP data source/version is still an open question.

## Scheduled commands

Configure the host scheduler to run `send-reminders` hourly, `retry-emails` hourly, `backup` daily, and `purge-old` weekly (daily is also safe), using the virtual environment's Python/Flask executable and the project `.env`. Confirm each command in the administrator status view. Exact scheduler syntax and absolute paths depend on the host and are not supplied here.

## Backup and restore

Backups contain the SQLite database and uploaded logos. They contain personal information. Download monthly copies to PCC-approved restricted storage and remove them after PCC's approved retention period. For restore: stop the web app; run `restore-backup --file <archive>` (add `--replace` only when authorized); run `init-db`; reload the app; check admin status, user counts and an organization logo. Practice restore before go-live and every three months. The tested restore matrix is incomplete; see `TEST_RECORD.md` and `OPEN_QUESTIONS.md`.

## Monthly care and incident response

Review admin status and failed mail, verify a current off-host backup, check host/email-service notices, and run `pip-audit` before release and monthly. Apply dependency updates in a copy and rerun the suite before deployment. For a suspected secret exposure, rotate `SECRET_KEY` and the mail API key, review activity, and tell the PCC board. For a lost backup/export or possible data incident, tell the board the same day.

## Data locations

| Data | Location or control |
| --- | --- |
| Application database | `DATABASE_PATH` (SQLite) |
| Organization logos | `UPLOAD_DIR` (outside static files) |
| Local email outbox | `OUTBOX_DIR` when `MAIL_MODE=outbox`; this does not deliver email |
| Backups | `BACKUP_DIR`; restrict access because archives contain personal data |
| Runtime settings and secrets | Host `.env`; never commit it |
| Source and tests | Repository / PCC-owned GitHub account (ownership transfer not verified) |

To move hosts, copy code and `.env` securely, restore the newest backup, recreate scheduled jobs, point the domain to the new host, and repeat the go-live checklist. The host-specific web-server setup, TLS and scheduler instructions must be added after the host is selected.
