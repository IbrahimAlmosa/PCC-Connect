# Go-live checklist and evidence record

No volunteers should be invited until each applicable item is completed by the named person. Every checkbox is intentionally blank: this working copy is not deployed to a live host.

| Done | Item | Owner / date / evidence |
| --- | --- | --- |
| [ ] | Full automated tests pass on the release code; run and record the live-host timing check. | |
| [ ] | Production configuration, new secret, HTTPS URL and host-only secret storage verified. | |
| [ ] | Proxy trust setting verified against the selected host, or left disabled. | |
| [ ] | HTTPS redirect, `/healthz`, security headers and production certificate checked. | |
| [ ] | Database migration is current; approved ZIP centroid data is loaded. | |
| [ ] | Real test email arrives with correct sender and links; scheduled jobs are configured. | |
| [ ] | Two PCC administrators have two-step sign-in; demo and team accounts are removed/deactivated. | |
| [ ] | PCC phone, email and product name are confirmed in site settings. | |
| [ ] | PCC board has reviewed Terms, Privacy and retention periods (lawyer review if PCC chooses). | |
| [ ] | Backup has been downloaded and restored to a clean copy; integrity, counts and logos checked. | |
| [ ] | Everyday administrator jobs, supported devices, accessibility and mobile checks recorded. | |
| [ ] | Handoff package, screenshots, account list, training and support arrangement are accepted. | |
| [ ] | Open questions are answered or accepted by the designated PCC decision maker. | |
| [ ] | PCC site link and launch communications are prepared. | |

## Test run evidence

Record command, date, environment, actual output, result and evidence path. Historical local suite results are in `TEST_RECORD.md`. Do not copy those results into a live-host verification row.

| Check | Actual | Result | Evidence / operator / date |
| --- | --- | --- | --- |
| Live host test suite | Not run; no live host | Not verified | |
| Timing script under Table J-2 load | Not run; load fixture/host absent | Not verified | |
| Restore practice on clean copy | Not run as production-like restore | Not verified | |
| Availability monitoring | Not run; no live site/month | Not verified | |
