# Open questions

## 4. Section G.9 step 4 crosses later build steps

G.9 places the organization workflow in step 4 but says its TC-ORG tests pass, while several listed TC-ORG cases require functionality assigned to later steps: TC-ORG-23/27 need N4/N5 notifications (step 7), TC-ORG-29 needs the scheduled expiry command (step 9), and TC-ORG-32/33 require SC-O03 and the match-data loader (step 5); TC-ORG-34/36 require connection actions (step 6). I am following the safest reading: implement and run the tests for step-4 organization registration, profile, opportunity screens and states now, then run dependent IDs only when their owning step is built. Those dependent IDs will not be called passed early.

1. **Production ZIP-centroid source file:** Section L.3 gives `flask load-zips --file data/zips.csv`, and Section H.3 says to load the Census ZIP-code file, but this repository contains no `data/zips.csv`, Census source URL, or distribution instructions. Which Census ZIP dataset and version should PCC use at installation? Until confirmed, `load-zips` accepts an explicitly supplied CSV and no production ZIP dataset is bundled.

2. **Slice-1 audit history during migration:** H.8 requires migration 3 to blank details for six actions because they may contain names or email addresses, while TC-DATA-13 says every old audit row is unchanged. I followed H.8 and retained each row while blanking the specified `detail` values; please confirm that this is the intended reading of “audit row unchanged.”

3. **Existing duplicate organizations during migration:** Migration 3 adds a unique index after normalizing organization names, but the document does not say how to handle slice-1 databases that already contain two pending/approved organizations with the same normalized name and ZIP code. The migration preserves existing profile rows and will surface the collision instead of silently deleting or changing an organization; should PCC review and resolve any such duplicate before upgrading?

## 5. Section G.9 step 5 includes cross-step test IDs

Step 5's TC-SEC-11 requires scanning every notice, export, report and log, while notice types and administrator export/report features are assigned to steps 7 and 8. I ran the Step 5 checks and full suite, but do not claim the full TC-SEC-11 scan passed. Run it after those outputs exist (steps 7, 8 and 10) and record the result then. Other Step 5 test IDs are claimed only when their specific assertions are actually run.

## 6. Section G.9 step 6 includes later notification and deletion behavior

Connection transitions and contact release are implemented and tested in Step 6. TC-CON-01 and TC-CON-16 also require N3/N6 notifications, which the plan assigns to Step 7; TC-CON-12 and TC-DATA-05/06 cover opportunity/account deletion workflows completed or extended in other steps. These dependent expectations are not claimed passed until their notification and deletion paths are implemented and the corresponding tests are run.

## 7. Section G.9 step 7 includes later notification producers

Step 7 now provides in-app/email notice storage, deduplication, inbox access, email modes, N1/N2/N3/N5/N6/N8 producers, and failed-email retry support. N4 match generation requires full match-recipient filtering; N7/N9 are scheduled producers assigned to Step 9; N10 is emitted by moderation actions assigned to Step 8. TC-NOT-09 to TC-NOT-15 and TC-ORG-39 are not claimed until scheduled jobs exist. The failed-email Home counter is assigned to administrator status work in Step 8.

## 8. User status field scope

SC-A08 asks to filter all users by “deletion requested,” but the schema only has `organization_profiles.deletion_requested_at` and no equivalent volunteer or administrator field. The account list treats this filter as organization requests, and the volunteer export has no such status. The volunteer deletion flow in Step 9 should clarify whether the request belongs in a new user-level field or only in profile records.

## 9. Step 8 cross-step operations

Step 8 adds administrator pages and services, but complete permanent-deletion/anonymization and backup/restore behavior depends on the account and maintenance services in Step 9/11. Those corresponding test IDs are not claimed passed by the Step 8 suite result. A database write fault for moderation, full report hand-count fixtures, and the complete activity-log privacy scan also remain unverified.

## 10. Step 9 operational coverage

The full suite passes after adding jobs, reminders, retry, backups/restores, retention pruning and volunteer anonymization. Tests for organization anonymization, configured clock edges, retry attempts/time windows, backup retention/replace safety, stale concurrent runs, and failed-write rollback are still unverified. The retention periods themselves are marked proposed in Section H.11; the implementation uses the values there and does not treat them as board-approved policy.

## 11. Accessibility and privacy review evidence

Step 10 adds the public pages, text-size cookie, no-index headers for signed-in pages, production URL/key checks and common page chrome. The automated suite does not perform the specification’s manual keyboard/screen-reader journeys or contrast/accessibility scans, and the broad source/data privacy scans were not run. Those checks remain unverified; no test result here implies manual sign-off.

## 12. Full demo data set is absent

Section L.3 and G.9 call for `seed-demo --size full` for performance and operations evidence. This working slice contains only the small fictional seed set. `--size full` exits with a clear error, including in development, instead of creating incomplete or misleading data. **Nichole / technical helper:** decide whether to supply the specified deterministic load fixture or approve a revised release-1 test plan. Until then, TC-OPS-08 only has the production refusal scenario covered and the full seed behavior is not implemented.

## 13. Handoff evidence needs PCC and host inputs

The written guides, account-list template, and go-live record exist, but the administrator and user guides still need reviewed screen pictures; the account list needs PCC-owned service identities; training, support ownership, host-specific scheduler/TLS instructions, external mail delivery, production restore, and live availability evidence have not been completed. **PCC Site Manager / board and technical helper:** supply/approve those items after the host and real PCC settings are chosen. The screenshots must use non-personal demo data. These items are marked incomplete in `GO_LIVE.md`, not passed.

