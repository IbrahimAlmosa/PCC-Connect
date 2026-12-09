# PCC Connect status report

Checked November 18, 2026 against the local project files, `docs/PLAN.md`, `docs/OPEN_QUESTIONS.md`, the GitHub repository tree, and a fresh full test run.

## 1. What is built

| Step | Status | Evidence in this project |
|---|---|---|
| 1. Database migrations, settings, ZIP loader | Done | `app/db.py`, `app/settings.py`, `tests/fixtures/zips_fixture.csv`; Step 1 run recorded in `PLAN.md` |
| 2. Pick lists and contact-text checks | Partly done | `app/textcheck.py` and admin terms page exist; the plan says some route-level contact-text checks were deferred |
| 3. Matching engine | Done | `app/matching.py`; golden and seeded comparison tests are recorded in `PLAN.md` |
| 4. Organization accounts and opportunities | Partly done | `app/opportunities.py` and organization workflow tests exist; `PLAN.md` says cross-step cases are not all verified |
| 5. PCC Connect discovery and match data | Partly done | `app/PCC Connect.py`, `app/match_data.py`; broad privacy scan and several test cases remain unverified |
| 6. Interest, acceptance, connections, contact release | Partly done | `app/connections.py`; focused connection tests cover transitions and privacy, but cross-step notifications/deletion checks remain open |
| 7. Notifications and email | Partly done | `app/notify.py`, `app/mailer.py`; scheduled events and full notification/security test coverage remain open |
| 8. Administrator tools | Partly done | `app/accounts.py`, `app/moderation.py`, `app/reports.py`, `app/exports.py`; the plan lists account, audit, and report cases not fully verified |
| 9. Jobs, retention, deletion, backup | Partly done | `app/jobs.py`, `app/deletion.py`; organization deletion, retry boundaries, backup-retention/restore cases remain unverified |
| 10. Public pages, security, accessibility | Partly done | legal pages, headers and text-size controls exist; manual keyboard, screen-reader, contrast and privacy scans are unverified |
| 11. Deployment and handoff | Partly done | README, guides, `.env.example`, and timing probe exist; full demo data, host setup, screenshots and production checks remain open |

## 2. Tests

Ran `python -m unittest discover -s tests -t .` on November 18, 2026. **160 tests ran; the suite finished `OK` (0 failures, 0 errors).** Python printed non-fatal `ResourceWarning`s; one test intentionally logs a fake email failure. Those did not fail the suite.

This result only covers tests that exist and ran. It does not mean every TC-ID in the specification passed. See the step records and remaining checks in `PLAN.md` and `OPEN_QUESTIONS.md`.

## 3. GitHub upload

Repository checked: `IbrahimAlmosa/PCC-Connect`.

- The complete local project source is on the new `release-1` branch, in its folders. The uploaded source contains 127 files; the branch tree was checked and every path from the local upload manifest is present.
- The old 63 flat files from `main` were preserved under `legacy-flat-upload/` on `release-1`. They were not destroyed. `main` remains unchanged.
- The checked branch tree contains no `.env`, `.venv`, SQLite database, or other generated instance file. The local `.gitignore` excludes `.env`, `.venv/`, `*.sqlite3`, and `instance/*` while retaining `instance/.gitkeep`.
- Commit message: `Add all 11 build steps, tests and docs`.

Open the branch at `https://github.com/IbrahimAlmosa/PCC-Connect/tree/release-1`. To make this version the default, create a pull request from `release-1` into `main`, review the diff, then merge it. `main` has not been changed.

## 4. Main flow

The project has code for PCC Connect signup/profile, organization signup/profile and opportunity posting, matching/discovery, interests, organization responses, connection confirmation and controlled contact release. Relevant automated tests are in `tests/test_accounts.py`, `tests/test_profiles.py`, `tests/test_step4_organization_workflows.py`, `tests/test_step5_matching_screens.py`, `tests/test_matching_golden.py`, and `tests/test_step6_connections.py`.

The full automated suite passed, but a person did not manually complete the entire two-account journey in the browser during this check. So this report does not claim that every handoff or screen was manually verified end to end.

## 5. Go-live gaps, owners, rough effort and costs

Estimates are planning estimates, not quotes. Hosting prices and current provider terms must be checked when accounts are opened.

| Remaining item | Owner | Rough time | Cost |
|---|---|---:|---|
| Finish and verify the structured GitHub `release-1` upload; keep old flat files archived on that branch | Codex | 1–2 hours | $0 |
| Choose/own a host and configure production WSGI, HTTPS, persistent files and scheduled tasks | You/technical helper | 2–4 hours | Provider-dependent; Stage 1 plan assumes a free host, not rechecked here |
| Approve product name, PCC contact details, Terms, Privacy and retention rules | PCC board/Site Manager | 1–3 hours plus review time | Staff time; legal review cost depends on PCC |
| Select and load an approved production ZIP-centroid dataset | PCC/technical helper | 1–2 hours once source is chosen | Dataset/provider-dependent; not bundled |
| Configure real email and verify delivery to an outside inbox | Technical helper | 30–90 minutes | Depends on provider/plan |
| Create two PCC administrators, enable MFA, remove demo users/data | PCC/technical helper | 30–60 minutes | $0 app fee; staff time |
| Configure scheduled jobs, off-host backups and complete a clean restore drill | Technical helper | 1–2 hours, then quarterly practice | Storage/host-dependent |
| Complete keyboard, screen-reader, contrast, phone/browser and guide-usability checks; capture approved screenshots | PCC team | 2–4 hours plus 90-minute training | Staff time |
| Build the missing deterministic full demo/load dataset and run the specification load checks | Codex/team | 4–8 hours plus test run | $0 software cost; staff time |
| Complete open technical decisions and sign the go-live checklist | PCC Site Manager/board | 1–2 hours | Staff time |

The specification's Stage 2 estimate is about **$135–$145 per year**, but it is marked an assumption and has not been price-checked. Actual costs depend on PCC's selected host, domain and email plan.

## 6. Next five steps

1. Finish uploading the folder-structured project to `release-1` while preserving the old flat files under an archive folder.
2. Have PCC select the ZIP dataset and confirm its privacy, retention and contact details.
3. Have PCC choose its host and create the account in PCC's name.
4. Configure production email, scheduled jobs, administrators and backups on that host.
5. Complete the manual checks and restore drill, then have PCC sign the go-live checklist.

## 7. Not verified

No production deployment, real external email delivery, full-size demo/load test, clean production backup restore, monthly availability measurement, manual browser journey, device matrix, keyboard/screen-reader/contrast audit, screenshot review, training session or PCC policy approval was performed. Numerous specification test IDs remain unverified even though the current 160-test suite passes.

