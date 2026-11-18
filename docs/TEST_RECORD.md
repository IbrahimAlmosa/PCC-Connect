# Test record

This is the record of automated commands actually run during this implementation. It is not a claim that every specification test ID passed. See the execution record in `PLAN.md` and the open questions for scope and exclusions.

| Build step | Command | Actual result |
| --- | --- | --- |
| 1 | `python -m unittest discover -s tests -t .` | 103 tests; OK |
| 2 | `python -m unittest discover -s tests -t .` | 115 tests; OK |
| 3 | `python -m unittest discover -s tests -t .` | 117 tests; OK; focused golden checks also ran |
| 4 | `python -m unittest discover -s tests -t .` | 128 tests; OK |
| 5 | `python -m unittest discover -s tests -t .` | 133 tests; OK; focused matching and signup/profile checks also ran |
| 6 | `python -m unittest discover -s tests -t .` | 143 tests; OK; focused connection suite also ran |
| 7 | `python -m unittest discover -s tests -t .` | 146 tests; OK; focused notification checks also ran |
| 8 | `python -m unittest discover -s tests -t .` | 150 tests; OK; focused administrator-tool checks also ran |
| 9 | `python -m unittest discover -s tests -t .` | 154 tests; OK; focused jobs/deletion checks also ran |
| 10 | `python -m unittest discover -s tests -t .` | 157 tests; OK; focused UI/security/admin checks also ran |
| 11 | `python -m unittest tests.test_step11_handoff` | 3 tests; OK |
| 11 | `python -m unittest discover -s tests -t .` | 160 tests in 269.624 seconds; OK |

The recorded runs emitted some non-fatal `ResourceWarning`s; some notification/job tests intentionally logged a fake mail failure. Those did not fail the suites. The original specification's detailed K tables still show many test IDs as not run or not verified; the implementation's local suite is not equivalent to the full manual, live-host, accessibility or load-test plan.

## Manual and production evidence

No live deployment, external mail-delivery check, load test under Table J-2, production backup restore, device matrix, screen-reader/keyboard audit, or human guide usability session has been performed. Store future evidence under `docs/evidence/` and enter the operator, date and result in `GO_LIVE.md`.
