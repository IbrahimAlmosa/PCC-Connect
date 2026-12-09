# PCC Connect by Pitt County Cares: System Specification

Nov 8, 2026 · @Abe

## About this document

**Status:** Draft 1.0 for team review · Sunday, November 8, 2026 · Team 5, MIS 4173. Every test in Section K reads “Not run”; nothing is marked passed until someone runs it. The document has two tabs: this first tab holds this page and Sections A to J and K.1 to K.9; the second tab, “Part 2: Tests, operations, appendices”, holds the rest of Section K, Sections L to N, the appendices, the logs and the final checks.

**Purpose:** This is the one master specification for PCC Connect by Pitt County Cares (PCC). It says what the website does, how it is built, how it protects people, and how each requirement is tested. Codex builds from it, Dr. Drake reviews it, and PCC’s future maintainers can read it to understand why the system behaves as it does.

**Starting point for the build:** the working slice-1 application (Flask + SQLite: accounts, PCC Connect and organization profiles, administrator console, two-step sign-in, 96 automated tests). The specification adds everything else: opportunities, matching, interest and connection, notifications, reports, and the maintenance screens.

### How to read this document

| Part | The question it answers |
| --- | --- |
| A. Project overview | What is this, who is it for, and what does success look like? |
| B. Scope | What is in release 1, and what waits for later? |
| C. Requirements | What must the system do? Functional (FR), non-functional (NFR) and business rules (BR), each with acceptance criteria. |
| D. Use cases | How does each person do it, and what happens when something goes wrong? |
| E. Matching engine | Exactly how are opportunities and PCC Connects checked, scored and ranked? |
| F. Interface | What does each screen show? (Prototype D, with the decided changes.) |
| G. Architecture | How is the system put together, and in what order should it be built? |
| H. Database | Every table, field, key, rule, view and deletion behavior. |
| I. Security and privacy | Who can see and do what, and how that is enforced. |
| J. Non-functional requirements | The measurable limits (speed, accessibility, backup, status). |
| K. Testing | How each requirement is proven, with expected results. |
| L. Deployment and Maintenance | How it is run for free now and handed to PCC later. |
| M. Limitations and Future Work | What release 1 deliberately does not do. |
| N. Traceability | Requirement → use case → process → data store → table → screen → test. |
| Appendices | Settings, pick-lists, email wording, terms and privacy draft, sample data. |
| Decision Log and Change Log | Every team decision, and every upstream document that must change. |
| Final Review Checklist and Final Consistency Report | The checklist, and what agrees or disagrees with the other documents. |

### Where each statement comes from

When the team’s documents disagreed, the team answered 13 questions (decisions D1–D13, summarized below). Where a source still disagrees with a decision, the decision wins and the Change Log says which document must be updated. The order of authority is:

1. **Nichole’s own words:** the Customer Requirements (September 19) and the Sprint 2 answers (October 12).
2. **Dr. Drake’s instructions:** the October 26 feedback (one source of truth, in the order Requirements → Use Cases → Logical DFD → Logical ERD → Prototype → Physical DFD → Physical ERD; anything that exists only downstream must be added upstream or removed), the Sprint 4 deliverables, and the November 7 announcement of the master specification.
3. **Requirements Catalog and Use Cases** (November 7).
4. **DFDs, ERDs, mapping workbook, data dictionary and migration\_2.sql** (November 7).
5. **Prototype D**, the selected interface.

Not sources of truth: the October 24 Word files, the slide decks, the November 6 Codex build prompt (superseded), and the working code (it shows what exists, not what is required).

Every rule in this document carries one of these labels, so no one mistakes a guess for a client requirement:

| Label | Meaning |
| --- | --- |
| **\[CLIENT\]** | Stated by Nichole in her own documents. |
| **\[COURSE\]** | Required by Dr. Drake or the course. |
| **\[TEAM D#\]** | A decision the team made while preparing this specification (D1–D13). The client has not confirmed it unless the text says so. |
| **\[TEAM DOC\]** | Taken from the team’s own November 7 Catalog, Use Cases, DFDs or ERDs. |
| **\[PROPOSED\]** | A team proposal nobody has confirmed (for example a cut-off or a retention period). It works as written until someone changes it. |
| **\[ASSUMPTION\]** | Unresolved. The build must not depend on it without asking. |

### Decisions at a glance

| ID | Decision (all \[TEAM\], to be confirmed by the client where marked in the Final review) |
| --- | --- |
| D1 | No in-app messaging in release 1. After a connection both sides see each other’s contact details. Notifications tell people what happens next. |
| D2 | Exactly one login per organization. A PCC administrator changes the sign-in email after an identity check. |
| D3 | PCC administrators edit only the six scoring weights, on one screen, with a change log. Editing fields and eligibility rules is future work. |
| D4 | Six scoring formulas; starting weights 30/20/15/15/10/10 that must total exactly 100; scores shown with one decimal (round half up); fixed tie rules; “Score unavailable” listed below ranked results. |
| D5 | Built-in must-pass checks: age, required credentials and skills, background-check willingness, availability, open and new. An answer that cannot be checked hides the pair and prompts the person to finish the profile. |
| D6 | Time and place: availability overlap with seasons, work mode (on-site, hybrid, remote), straight-line distance between ZIP-code centers, and a fifth exclusion for “too far”. |
| D7 | Who sees what before and after a connection. Date of birth is stored for the age check only. Free text that others see before a connection refuses emails, phone numbers and links. |
| D8 | No PCC Connect-hours tracking in release 1 (a ready design is in Section M). |
| D9 | Flask + SQLite. Build and demo cost $0. At go-live PCC owns a paid PythonAnywhere plan (about $10 a month). Daily backups. |
| D10 | Nine notification events (N1–N9; the tenth, N10, is the owner notice from D11), in-app first and email second. Reminders at 8:00 am Eastern the day before. A new Withdraw function. Brevo email at go-live. |
| D11 | One administrator level with strict limits and a reason for every moderation action. Recovery steps. Deleting an account scrubs it in place. Retention periods are proposals for PCC’s board. Fixed CSV export fields. |
| D12 | Prototype D stays the look and flow. Twelve changes where decisions win; ten extras kept; six items dropped; the missing screens added. |
| D13 | Everyday upkeep happens on the website (a PCC Site Manager), routine jobs run by themselves on the host, and rare technical jobs are written down for PCC’s IT partner. Three admin screens and a handoff package. |

### How Codex should use this document

1. Read Sections A, B, E, H and I first. They hold the exact rules. Then build in the order given in Section G (G.9).
2. Start from the slice-1 repository. Keep its structure (application factory, blueprints, SQL migrations). Append new migrations; never edit an old one.
3. Build only what this document describes. If something is missing or two statements disagree, stop, write the question in `docs/OPEN_QUESTIONS.md`, and continue with the safest reading. Do not invent features, fields, wording rules or numbers.
4. Name each automated test after its test ID in Section K (for example `test_TC_MAT_07`). A test that cannot be automated is carried out by hand and recorded in the same table.
5. Never write “Pass” for a test that was not run.

### Conventions

- **IDs.** FR-nn, NFR-nn and BR-nn are requirements; UC-xxx-nn are use cases; SC-xnn are screens (P public, S shared, V PCC Connect, O organization, A administrator); TC-xxx-nn are test cases; D1–D13 are decisions; G1–G6 are the must-pass checks and S1–S6 the scoring factors (Section E); N1–N10 are notification events (the question-and-answer notes call these E1–E9; they are renamed here because the DFD workbook already uses E1–E7 for eligibility rules).
- **Words.** “Must” is required in release 1. “May” is optional. “Future” means Section M. People-facing text says *opportunity*, *express interest* and *connect* (BR-17).
- **Time.** People see Eastern Time (America/New\_York). The database stores UTC timestamps in ISO 8601 form; an opportunity’s start and end are stored as Eastern date-time text without an offset.
- **Decimals.** Scores are stored and compared as whole tenths so no rounding error can appear (Section E).
- **Product name and PCC phone.** The name “PCC Connect by Pitt County Cares” and the phone number come from settings, not from code (Appendix A). The prototype’s phone number is a placeholder.

## A. Project overview

### A.1 What we are building

PCC Connect by Pitt County Cares is a web application that connects PCC Connects in Pitt County, North Carolina with nonprofit organizations that need help. PCC Connects describe what they like to do, what they are willing to do, what they can do, and when they are free. Organizations describe each opportunity in a short structured form. The system compares the two, recommends the best fits to each side with plain reasons, and lets people connect only after both sides agree. **\[CLIENT\]**

The profile-and-recommendation pattern is familiar from professional networking sites. The tone, however, must read as civic and professional, never as social or romantic (BR-17). **\[CLIENT\]**

### A.2 Why it is needed

Today PCC matches PCC Connects to needs by hand, through a few people’s personal networks, phone calls, texts, emails and spreadsheets. There is no shared PCC Connect roster, skilled PCC Connects are under-used, needs are described in different ways, and hours and placements are not recorded consistently. The system gives PCC one central place where needs and people are described in the same terms and matched automatically, so the work no longer depends on a few individuals. **\[CLIENT\]**

### A.3 Goal and objectives

**Goal.** Get the right PCC Connects connected with the right organizations, with less manual work and a better experience for everyone. **\[TEAM DOC\]**

| # | Objective | Main requirements |
| --- | --- | --- |
| 1 | Create PCC Connect and organization profiles. | FR-01, FR-02, FR-06, FR-07 |
| 2 | Let organizations post PCC Connect opportunities. | FR-03, FR-04, FR-28 |
| 3 | Recommend opportunities from PCC Connect and organization information. | FR-08, FR-10, FR-11, FR-27 |
| 4 | Let PCC Connects express interest. | FR-08, FR-12 |
| 5 | Let organizations accept PCC Connects. | FR-05, FR-12 |
| 6 | Protect contact information until both sides agree to connect. | FR-14, BR-08, BR-13, NFR-02 |
| 7 | Give PCC administrators control over approvals and platform management. | FR-16 to FR-21, FR-31 to FR-38 |

### A.4 The people who use it

| Who | What they do | What they never see |
| --- | --- | --- |
| **PCC Connect** (18 or older) | Registers, builds a profile, sees ranked opportunities with reasons, expresses interest, saves, declines, withdraws, sees contact details after a connection. | Other PCC Connects. An organization’s contact person before a connection. |
| **Nonprofit organization** (one login per organization) | Registers, waits for PCC approval, posts and manages opportunities, reviews eligible PCC Connects, expresses interest, sees contact details after a connection. | A PCC Connect’s last name, email, phone, street address, date of birth or background-check answer before a connection (the date of birth and the background-check answer are never shown at all). |
| **PCC administrator** | Approves organizations, adjusts scoring weights, moderates content, watches for opportunities nobody answers, runs reports and exports, manages users and pick-lists, watches system status, downloads backups. | Passwords, two-step secrets, PCC Connects’ dates of birth and background-check answers. |
| **Behind the scenes** | The matching system, the notification system, the connection system and the scheduler act in the use cases. | — |

Other interested parties who are not users: PCC’s board (names the Site Manager), PCC’s partner IT company (rare technical help), and donors, grant funders and the Chamber team (they receive counts and reports). **\[CLIENT\]**

### A.5 How it works

1. A PCC Connect registers (18 or older), confirms the email address, and builds a profile in about ten minutes.
2. An organization registers and PCC reviews it. Approval is a basic check, not an endorsement.
3. An approved organization posts an opportunity.
4. When a person asks for results, the system applies the must-pass checks and scores every pair that passes (Section E).
5. The PCC Connect sees ranked opportunities one at a time, with the reasons. The organization sees ranked eligible PCC Connects (first name, skills and area only).
6. The PCC Connect expresses interest, chooses “Not for me”, or saves for later. The organization expresses interest in a PCC Connect who fits.
7. When both have expressed interest in the same opportunity, the connection is confirmed. Both are told by in-app notice and email, with what happens next.
8. Both now see each other’s contact details on their Connections page and arrange the details themselves.
9. Both get a reminder the day before. A PCC Connect may withdraw at any time, which frees the spot.

### A.6 What success looks like

The client defined “effective and efficient” as follows, and this specification is written to deliver it: **\[CLIENT\]**

- An approved organization can post an opportunity and receive at least one qualified, interested PCC Connect without PCC staff stepping in.
- A new PCC Connect builds a profile in roughly ten minutes or less and immediately sees ranked, relevant opportunities, not an undifferentiated list.
- Matches are genuinely relevant. Irrelevant matches are the fastest way to lose both sides.
- Mutual interest reliably produces a connection: both parties are notified and the connection is recorded.
- Every connection and placement is logged and reportable without manual tallying.
- It works on a phone with no training for a first-time PCC Connect.
- It creates no new privacy or liability exposure.
- Organizations keep listings current: the system prompts, expires and reminds.

For the course, Sprint 4 must deliver a working system that can run a training session, this specification with documented test cases and their results, the AI decision log, and the change log. **\[COURSE\]**

### A.7 Guiding rules

1. **Privacy by default.** Nobody sees contact information until both sides agree.
2. **Rules-based and transparent.** Every score can be explained in plain words. There is no machine learning and no hidden learning from clicks.
3. **Phone first, no training needed.**
4. **Cheap to keep.** Free to PCC Connects and organizations; target running cost under $300 a year.
5. **Manageable by non-technical staff.** Anything everyday is a web page; rare technical jobs are written down step by step.
6. **Clear about PCC’s role.** PCC does not screen or vet anyone. It is not a donor database, accounting system or event-management system.

### A.8 Glossary

| Term | Meaning |
| --- | --- |
| Opportunity | One thing an organization needs PCC Connects for, with a role, time, place and number of spots. (The client’s “need” and “posting”.) |
| Express interest | A party says “I would like to do this” (PCC Connect) or “I would like this person” (organization). |
| Connection | Both parties expressed interest in the same opportunity. Only then are contact details shared. |
| Eligible | The pair passes every must-pass check (G1–G6). |
| Must-pass check (gate) | A rule that removes a pair completely, whatever its score. |
| Match score | A number from 0.0 to 100.0 that shows how well an eligible pair fits. |
| Fit label | Excellent, Good or Possible, shown next to the score. |
| Hidden opportunity | An opportunity the PCC Connect cannot be matched with because a must-pass check fails; the PCC Connect can see why. |
| Pick-list | A PCC-managed list of choices (causes, role types, skills, credentials, languages, physical abilities). |
| Two-step sign-in | Password plus a six-digit code from an authenticator app. |
| Scrub | Erase a person’s details but keep the anonymous history so counts stay true. |
| Site Manager | The non-technical person PCC’s board names to run the website day to day. |

## B. Scope

### B.1 In release 1

| Area | What is included |
| --- | --- |
| Accounts and access | PCC Connect (18+) and organization sign-up, email confirmation, sign-in, password reset and change, two-step sign-in (required for administrators, optional for organizations), account settings, deleting an account. |
| Profiles | PCC Connect profile covering what they like, are willing and able to do, and when and where; organization profile with logo. |
| Opportunities | Post, edit, pause, reactivate, mark filled, set an end date, delete, copy as new. |
| Matching | Six must-pass checks, six scoring factors, ranked results with reasons and fit labels, explanations for hidden opportunities. |
| Responses | Express interest, “Not for me”, save for later, withdraw. |
| Connection | Mutual interest creates a connection; contact details are released to both parties. No in-app messaging. |
| Notifications | In-app notices and email for events N1–N10, including reminders. |
| Administration | Approve organizations (approve, reject, ask for more information), scoring weights, moderation, unanswered opportunities, reports, CSV export, users, pick-lists, activity log, system status, backups, site details. |
| Operations | Scheduled jobs, backups, retention clean-up, and a handoff package for PCC. |

### B.2 Not in release 1

These are deliberately left out. Section M describes each one, and the design is ready where noted.

| Item | Why it waits | Source |
| --- | --- | --- |
| In-app messaging | Contact details satisfy the client’s “message each other or see released contact details”. | D1 |
| PCC Connect-hours tracking and verification letters | Out of scope for Fall 2026 in the client’s first document. **Flag:** the client’s October 12 answers asked for simple hours tracking; this is deferred and must be confirmed with her. A ready design is in Section M. | \[CLIENT\] Sep 19 §3G; D8 |
| Editing matching fields and eligibility rules; versioned scoring profiles (UC-ADM-02, UC-ADM-03) | The client asked only for weights PCC can adjust. | D3 |
| Several logins per organization | One login keeps release 1 simple. | D2 |
| Separate administrator levels | One level is enough for a small PCC team. | D11 |
| PCC Connect “Report” buttons and a reported-content queue | The administrator’s Moderation screen searches instead. | D12 |
| “Add to newsletter” button | The CSV export covers newsletters. | D12 |
| Learning from “Not for me” clicks | The client wants rules-based, explainable matching. | \[CLIENT\] Sep 19 §3C |
| Ratings, feedback, no-show tracking | Future phase. | \[CLIENT\] Sep 19 §3G |
| Background-check vendor integration | PCC verifies nothing. | \[CLIENT\] Sep 19 §3G |
| Calendar sync, native phone apps | Future phase. | \[CLIENT\] Sep 19 §3G |
| Organization analytics dashboard, group sign-ups, event check-in, donations | Future phase; scope-creep risk. | \[CLIENT\] Sep 19 §3G, §5 |
| PCC Connects under 18 | Parental-consent questions; registration is 18 and over. | \[CLIENT\] §5; BR-03 |
| Driving distance and map services | Straight-line distance between ZIP-code centers is free. | D6 |

### B.3 Constraints

- **Cost.** Free to PCC Connects and organizations (NFR-05). Running cost after handoff should stay under $300 a year. **\[CLIENT\]** Oct 12
- **Time.** Sprint 4 is due Sunday, November 8, 2026 at 11:59 pm; the handoff package follows by December. **\[COURSE\]**
- **Tools.** Codex writes the code and GitHub stores it **\[COURSE\]**. The stack is Flask + SQLite (D9). The course description also lists React and Supabase; this deviation is raised with Dr. Drake in the Final review.
- **No in-house IT at PCC.** Anything an administrator cannot do through a web page will not be maintained, so everyday jobs are web pages and rare jobs are written down (NFR-07). **\[CLIENT\]**
- **PCC does not screen or vet anyone.** Terms of use say organizations are responsible for their own screening and supervision (BR-15). **\[CLIENT\]**
- **Mobile first and accessible** to WCAG 2.1 AA, readable for older users, with a non-digital path (a “Call PCC” line) (NFR-10). **\[CLIENT\]**

### B.4 Assumptions and dependencies

| # | Assumption | Who confirms | If it is wrong |
| --- | --- | --- | --- |
| AS-1 | The client accepts decisions D1–D13. They are team decisions, not yet confirmed by her. **\[ASSUMPTION\]** | Nichole | The affected requirement changes; the Change Log lists where. |
| AS-2 | PCC (not students) creates and owns the paid accounts at go-live: hosting, domain, email service. **\[ASSUMPTION\]** | Nichole, PCC board | Handoff stalls; see Section L. |
| AS-3 | PCC owns or registers a domain name so that email can be sent to the public (the email service requires a verified domain). **\[ASSUMPTION\]** | Nichole | Real email waits; the demo outbox is used meanwhile. |
| AS-4 | Release 1 pages are in English. Nothing in the client documents asks for another language. **\[ASSUMPTION\]** | Nichole | Add translations as a later release. |
| AS-5 | PCC links to the site from its own website and its email and social posts (the site needs no connection to those tools), and recruits a first cohort of partner organizations and live opportunities before inviting PCC Connects (the client’s “cold start” note). **\[CLIENT\]** | PCC | PCC Connects see an empty list and leave. |
| AS-6 | PCC’s board names a Site Manager and a technical helper. **\[ASSUMPTION\]** | PCC board | Nobody owns upkeep. |
| AS-7 | The free Census ZIP-code file stays available for the one-time load. **\[ASSUMPTION\]** | Team | Another free source is used. |

### B.5 Release stages

|  | Stage 1: build and demo | Stage 2: go-live |
| --- | --- | --- |
| When | Sprint 4, now through December | After PCC takes ownership |
| Cost to the team | $0 (Codex class credits, free GitHub, free hosting) | Paid by PCC, not by students |
| Where it runs | A laptop and the free PythonAnywhere plan | A PCC-owned PythonAnywhere Developer plan (about $10 a month) |
| Email | Demo outbox page; a fake provider in automated tests | Real email through Brevo (free plan) from a PCC domain |
| Scheduled jobs | Run by hand from the console | Run by themselves on the host |
| Limits | One web app, 512 MiB, monthly renewal, no custom domain | None that matter for the pilot |

Section L gives the steps.

## C. Requirements

### C.1 How to read the requirements

The 21 functional requirements of the November 7 Catalog keep their IDs (FR-01 to FR-21). Where a team decision changed the Catalog wording, the line says **Changed by** and the decision. Eighteen more requirements (FR-22 to FR-39) cover functions that the prototype, the decisions or the built application need but the Catalog does not mention; they must be added to the Catalog (see the Change Log). Non-functional requirements are in Section J and the business rules in C.8.

Each requirement lists its **acceptance criteria** (AC-nn.m). A criterion is a statement a tester can check as true or false. Section K tests them, and Section N traces them.

Priority is the highest priority of the use cases that realize the requirement.

### C.2 Organization requirements

#### FR-01 · Organization registration

Priority High · \[TEAM DOC\] Catalog FR-01 · **Changed by** D2, D12

The system shall let a nonprofit organization register and submit a profile for PCC review.

- **Inputs.** Organization name (up to 120 characters); mission (up to 1,000); cause areas (at least one, from the cause pick-list); city (up to 80); ZIP code (five digits, found in the ZIP list); contact person’s first and last name; contact email (this is also the sign-in email); contact phone (required; digits, spaces, dashes, parentheses; 7–25 characters); website (optional, http or https); logo (optional PNG, JPG or WebP up to 1 MB, shrunk to at most 400 × 400 pixels); “How can PCC verify you?” (optional text up to 500 characters) **\[PROPOSED\]**; password (FR-22 rules); a ticked box agreeing to the terms. No documents are uploaded (D12).
- **Rules.** The profile starts as *pending*. One login per organization (BR-12). The sign-in email must be new. A second registration with the same name (ignoring case, spaces and punctuation) and the same ZIP code as a pending or approved organization is refused **\[PROPOSED definition of “duplicate”\]**. The mission is shown to PCC Connects, so it follows BR-18.
- **Acceptance criteria.**
  - AC-01.1 A missing or invalid required field saves nothing and shows a plain-language message next to that field.
  - AC-01.2 A valid submission creates one organization account and one profile with status *pending* and shows the “Check your email” screen (SC-P10).
  - AC-01.3 A sign-in email that already exists is refused with “An account with that email already exists. Try signing in, or reset your password.” and no second record is created.
  - AC-01.4 A duplicate name-and-ZIP registration is refused with a message that says to sign in or call PCC.
  - AC-01.5 Without the terms box ticked, registration is not completed.
  - AC-01.6 Until approved, the organization sees “Waiting for PCC approval” (SC-P12) and cannot publish an active opportunity (BR-02).
  - AC-01.7 A logo over 1 MB, or not a PNG, JPG or WebP image, is refused with a message; a good logo is stored under a random file name and shrunk to fit 400 × 400 pixels.
  - AC-01.8 If the record cannot be saved, no success message appears and no email is sent.
  - AC-01.9 The eleventh sign-up from one IP address within an hour is refused with “Too many sign-ups from this connection. Please try again later.”
- **Traces.** UC-ORG-01 · process 2.0 · D2, D8 · users, organization\_profiles, profile\_terms, attempts · SC-P09, P10, P12.

#### FR-02 · Organization profile management

Priority Medium · \[TEAM DOC\] Catalog FR-02 · **Changed by** D2, D11b

The system shall let the organization’s representative view and edit the organization profile and request deletion of it.

- **Rules.** All registration fields can be edited except the sign-in email, which only a PCC administrator can change (FR-31). A rejected organization can correct its profile and press “Send again”, which makes it *pending* again. “Request deletion” asks for the password and a ticked confirmation, records the request, and tells the person that PCC will complete it; an administrator completes it (FR-30, FR-31). The organization can cancel the request until an administrator completes it **\[PROPOSED\]**.
- **Acceptance criteria.**
  - AC-02.1 A representative sees only their own organization; another organization’s page returns “You don’t have access to that page” (403).
  - AC-02.2 A valid edit is saved and confirmed with “Your organization profile is saved.”; an invalid edit saves nothing.
  - AC-02.3 Mission text containing an email address, phone number or web link is refused (BR-18).
  - AC-02.4 Request deletion without the correct password is refused; with it, the profile shows “Deletion requested” and the request appears in the administrator’s Users list (FR-31).
  - AC-02.5 Cancelling a request removes the “Deletion requested” mark.
  - AC-02.6 “Send again” on a rejected profile sets it to *pending* and it appears in the approval queue.
  - AC-02.7 The profile page says “To change your sign-in email, call PCC” and offers no email field for it.
- **Traces.** UC-ORG-02 · 2.0 · D2 · organization\_profiles, profile\_terms, users · SC-O05, S02, A09.

#### FR-03 · Create an opportunity

Priority High · \[TEAM DOC\] Catalog FR-03 · **Changed by** D3, D6, D7, D12

The system shall let an approved organization create an opportunity with a structured, validated form. A valid opportunity is *active* and available to matching at once.

- **Inputs.** Title (up to 120); role type (one, from the role pick-list); description (up to 1,000; BR-18); skills and credentials, each marked *required* or *nice to have* (from the skill pick-list, at most 20); commitment (one-time, short-term, ongoing); date, start time and end time (end after start); repeat (none, or weekly until the end date); city; ZIP code (required for on-site and hybrid, optional for remote; must be in the ZIP list); street address (optional) with a box “Share address after connecting”; work mode (on-site, hybrid, remote); number of PCC Connects needed (1–999); minimum age (18–99, default 18); background check required (yes or no); “Remove this opportunity on” date. The cause areas come from the organization’s profile.
- **Rules.** Only an approved organization can open the form (BR-02). The end date may not be in the past; for a weekly repeat it may not be before the first date. A double-click or a second submission of the same form creates only one opportunity **\[PROPOSED\]**.
- **Acceptance criteria.**
  - AC-03.1 An organization that is not approved cannot publish; the form says “You can post once PCC approves your organization.”
  - AC-03.2 A missing or invalid field saves nothing and each problem is shown next to its field.
  - AC-03.3 A valid submission creates an opportunity with status *active*, confirms “Your opportunity is published.”, and lists it on the organization’s Opportunities page.
  - AC-03.4 On-site or hybrid without a ZIP code, or with a ZIP code not in the ZIP list, is refused; remote may leave it empty.
  - AC-03.5 Title or description containing an email address, phone number or web link is refused (BR-18).
  - AC-03.6 The street address is stored but never shown to a PCC Connect before a connection; after a connection it is shown only if “Share address after connecting” was ticked.
  - AC-03.7 End time not after start time, minimum age under 18, or fewer than one PCC Connect is refused.
  - AC-03.8 If the record cannot be saved, no “published” message appears.
  - AC-03.9 Submitting the same form twice creates one opportunity.
  - AC-03.10 After saving, PCC Connects who newly pass the must-pass checks get an in-app notice (N4).
- **Traces.** UC-ORG-03 · 3.0 (F09, F39) · D3 · opportunities, opportunity\_terms · SC-O04.

#### FR-04 · Manage opportunities

Priority High · \[TEAM DOC\] Catalog FR-04 · **Changed by** D10, D12

The system shall let an organization view, edit, pause, reactivate, mark filled, set the end date of, and delete its opportunities.

- **Allowed status changes.** Active → paused (Pause). Paused → active (Resume). Active or paused → filled (Mark filled). Filled → active (Reopen), only while a spot remains and the opportunity has not expired. *Expired* is final; the organization uses “Copy as new” (FR-28). The system sets *expired* itself when the end date passes, or when a non-repeating opportunity’s end time passes.
- **Spots.** Spots remaining = spots needed minus confirmed connections. When none remain the opportunity leaves matching (G5) and the page suggests “Mark filled”.
- **Edits.** Editing is allowed while active or paused. Changing the date, time, place or work mode sends N5 to PCC Connects with a pending interest or a connection. An edit never ends a confirmed connection. A pending interest from a PCC Connect who no longer passes the must-pass checks is hidden from the organization and cannot become a connection until the PCC Connect passes again.
- **Delete.** Asks for confirmation, then hides the opportunity everywhere and keeps its anonymous counts for reports (FR-30). PCC Connects with a pending interest or a connection get N5. A confirmed connection to a deleted opportunity ends.
- **Acceptance criteria.**
  - AC-04.1 Each allowed change in the list above succeeds and is shown on the Opportunities page.
  - AC-04.2 Any other change is refused with “This opportunity is \<status>, so that action isn’t available.” and the status does not change.
  - AC-04.3 Paused, filled, expired and deleted opportunities never appear in any PCC Connect’s results or in the organization’s PCC Connect review (BR-09).
  - AC-04.4 Changing the date, time, place or work mode sends N5 once to each affected PCC Connect.
  - AC-04.5 An organization cannot view or change another organization’s opportunity (403).
  - AC-04.6 Cancelling the delete confirmation leaves the opportunity unchanged.
  - AC-04.7 After the end date passes, the status becomes *expired* the next time the daily job runs and, before that, matching already treats it as expired.
  - AC-04.8 Deleting removes the opportunity from all lists but report counts keep it.
  - AC-04.9 A confirmed connection survives an edit that raises the minimum age or adds a required skill.
- **Traces.** UC-ORG-04, UC-SYS-01 · 3.0 (F09, F39, F40) · D3, D4 · opportunities, interests, connections · SC-O02, O04.

#### FR-05 · Organization reviews eligible PCC Connects and expresses interest

Priority High · \[TEAM DOC\] Catalog FR-05 · **Changed by** D4b, D7, D10

The system shall let an organization review the PCC Connects who pass the must-pass checks for one of its active opportunities, see each match score or “Score unavailable”, and express interest.

- **What the organization sees about a PCC Connect (before a connection).** First name; skills and credentials; causes; role types; availability (days, times, season); the credentials note and the availability note; commitment types; city only; the match score with its fit label. Never the last name, email, phone, street address, date of birth, ZIP code, distance or background-check answer (BR-13).
- **Order.** Highest score first; ties go to the earlier sign-up, then the lower PCC Connect id; “Score unavailable” PCC Connects follow, in the same tie order (BR-20).
- **Actions.** *Express interest* in a suggested PCC Connect. *Accept and connect* or *Decline* for a PCC Connect who has already expressed interest. A PCC Connect the organization declined is not shown again for that opportunity.
- **Acceptance criteria.**
  - AC-05.1 Only PCC Connects who pass every must-pass check are listed.
  - AC-05.2 Each card shows only the fields listed above.
  - AC-05.3 Ordering follows BR-20, including the tie rule and the “Score unavailable” group at the end.
  - AC-05.4 Expressing interest records one response; a repeat does not create a second record.
  - AC-05.5 If the PCC Connect had already expressed interest, the connection is created (FR-12); otherwise the interest stays pending.
  - AC-05.6 An organization cannot review PCC Connects for another organization’s opportunity (403) or for an inactive one (the page says the opportunity is not active).
  - AC-05.7 Declining a PCC Connect removes them from the list and does not notify them (their Connections page shows “Not selected this time” **\[PROPOSED\]**).
  - AC-05.8 With no eligible PCC Connects the page says “No PCC Connects match yet. We will tell you when one does.”
- **Traces.** UC-ORG-05, UC-CON-01 · 4.1–4.5, 5.1 · D1, D3, D4 · v\_match\_PCC Connects, v\_PCC Connect\_cards, interests · SC-O03.

### C.3 PCC Connect requirements

#### FR-06 · PCC Connect registration with an age check

Priority High · \[TEAM DOC\] Catalog FR-06 · **Changed by** D5, D7, D12

The system shall let people aged 18 or older register and build a profile with the information matching needs.

- **Sign-up wizard (SC-P08), six steps.** (1) About you: first name, last name, email, mobile phone (optional, shared only after a connection), date of birth, city, ZIP code, password, and one box agreeing to the terms and privacy notice and confirming “I am 18 or older. I understand PCC does not screen or vet PCC Connects or organizations.” (2) What you like to do: causes (at least one). (3) What you are willing to do: role types (at least one) and a box “I’m willing to complete a background check if a role requires one”. (4) What you can do: skills, credentials, languages and physical abilities from the pick-lists (optional) and an optional note (300 characters). (5) When you are free: days (at least one), time bands (none ticked means any time), commitment types (at least one), format (in person, remote, either), travel distance (5, 10, 25 or 50 miles), season (all year, school year Sep–May, summer Jun–Aug, or specific dates only) and an optional note (300). (6) Review and “Create my profile”.
- **Rules.** The account is created when step 1 is accepted, so later steps are saved one at a time and the person can stop and resume. The date of birth is checked once for 18 or older and then stored for the age check only (D7). Under 18: nothing is saved. The profile is *ready* for matching when causes, role types, at least one day, city and ZIP code are present; if any must-pass check cannot be decided the pair stays hidden and the PCC Connect sees “Finish your profile to see more opportunities.” (D5). The background-check box is saved as yes (ticked) or no (not ticked). Notes follow BR-18.
- **Email confirmation.** A link is sent at step 1 (valid 3 days). A person who has not confirmed the email can finish the profile but cannot express interest until confirmed **\[PROPOSED\]**. After step 6 the “Check your email” screen (SC-P10) offers to resend the link (once a minute).
- **Acceptance criteria.**
  - AC-06.1 A date of birth under 18 stops registration with “PCC Connect is open to people 18 and older right now. Please come back when you turn 18.” No account, profile or date of birth is stored.
  - AC-06.2 A person who is exactly 18 today is accepted; one who turns 18 tomorrow is refused.
  - AC-06.3 A missing or invalid required field blocks the step and shows a message next to the field.
  - AC-06.4 An email that already has an account is refused with the message in AC-01.3.
  - AC-06.5 Without the terms box ticked, the account is not created.
  - AC-06.6 A ZIP code not in the ZIP list is refused with “We couldn’t find that ZIP code. Check it or call PCC.”
  - AC-06.7 After step 1 the person can leave and return, and the saved steps are kept.
  - AC-06.8 A new PCC Connect can finish all six steps in 10 minutes or less (NFR-01).
  - AC-06.9 Ticked and unticked background-check boxes are stored as yes and no.
  - AC-06.10 If the account cannot be saved, no success screen appears.
  - AC-06.11 The eleventh sign-up from one IP address within an hour is refused (AC-01.9).
- **Traces.** UC-VOL-01 · 1.0 (F01, F33) · D1, D6, D8 · users, PCC Connect\_profiles, profile\_terms · SC-P08, P10.

#### FR-07 · PCC Connect profile management

Priority Medium · \[TEAM DOC\] Catalog FR-07 · **Changed by** D7, D11b

The system shall let a PCC Connect view and edit the profile and matching preferences and delete the account.

- **Rules.** Each profile section can be edited on its own. Matching uses the new answers the next time results are requested. The date of birth is shown only to the PCC Connect on their own profile and can be corrected under the same 18-or-older check; the change is logged without the date. Deleting the account asks for the password and a ticked confirmation and then scrubs the account in place (FR-30).
- **Acceptance criteria.**
  - AC-07.1 A PCC Connect sees and changes only their own profile.
  - AC-07.2 A valid change is saved and used in the next results; an invalid change saves nothing.
  - AC-07.3 Correcting the date of birth to under 18 is refused.
  - AC-07.4 Deleting with a wrong password is refused; with the right password the account is scrubbed and the person is signed out.
  - AC-07.5 Cancelling deletion leaves everything unchanged.
  - AC-07.6 The date of birth never appears on any page an organization or administrator can open.
- **Traces.** UC-VOL-02 · 1.0 · D1 · PCC Connect\_profiles, profile\_terms, users · SC-V06, V07, S02.

#### FR-08 · Ranked opportunities, interest and decline

Priority High · \[TEAM DOC\] Catalog FR-08 · **Changed by** D4b, D5, D6, D12

The system shall show a PCC Connect the opportunities that pass every must-pass check, ranked by match score, one card at a time, and let the PCC Connect express interest, choose “Not for me”, or save.

- **Card.** Organization name, logo (or initials) and the line “Approved by PCC — a basic approval, not an endorsement”; title; tags (role type, commitment, work mode, “Background check”); description; when; where (city and miles, or Remote); spots open (“1 of 1 spots open”); skills (required and nice to have); the score with one decimal and its fit label; “Why we suggested this” (FR-27); and, if the organization has already expressed interest, the badge “The organization is interested in you”.
- **Order.** Highest score first; ties go to the earlier posting date, then the lower opportunity id; “Score unavailable” cards follow (BR-20). Opportunities the PCC Connect has already answered or is connected to never appear.
- **Actions.** *I’m interested* records the response (FR-12). *Not for me* records a decline and shows “Okay, we won’t show this one again.”; nothing is learned from it. The bookmark saves (FR-09).
- **Acceptance criteria.**
  - AC-08.1 Only opportunities that pass G1–G6 are shown, ranked by BR-20.
  - AC-08.2 Scores show one decimal (for example 94.5), never a rounded whole number.
  - AC-08.3 “I’m interested” records one response; the card disappears; the PCC Connect sees “Thanks. We’ll tell the organization.”
  - AC-08.4 “Not for me” records a decline, shows the message above, and the opportunity never returns to this PCC Connect.
  - AC-08.5 A response to an opportunity that is inactive, full, or fails a must-pass check is refused with “This opportunity is no longer available.” and nothing is recorded.
  - AC-08.6 A repeated response does not create a second record.
  - AC-08.7 With no results the page says “No opportunities fit right now. We will tell you when one does.”
  - AC-08.8 With 500 active opportunities the page responds within 10 seconds (NFR-04).
  - AC-08.9 A PCC Connect cannot respond for another PCC Connect, and a signed-out visitor is sent to sign in.
  - AC-08.10 When a must-pass check cannot be decided for lack of profile information, the card is not shown and the page says “Finish your profile to see more opportunities.” with a link.
- **Traces.** UC-VOL-03, UC-VOL-04, UC-MAT-01, UC-MAT-02, UC-ADM-15 · 4.1–4.5, 5.1 · D1, D3, D4, D5, D6 · v\_match\_PCC Connects, v\_match\_opportunities, interests · SC-V01, V02.

#### FR-09 · Save opportunities for later

Priority Medium · \[TEAM DOC\] Catalog FR-09

The system shall let a PCC Connect save, view and remove saved opportunities without expressing interest.

- **Rules.** Saving never creates interest or a connection (BR-10). The list shows the current availability of each item: *Open*, *Paused*, *Filled*, *Expired*, *Removed*, or *No longer a match* when a must-pass check now fails. Open items show their current score.
- **Acceptance criteria.**
  - AC-09.1 Saving adds the opportunity once; saving again does nothing and shows no error.
  - AC-09.2 Removing takes it off the list.
  - AC-09.3 Saving creates no interest, connection or notification.
  - AC-09.4 An opportunity that has become inactive is listed with its status instead of a score.
  - AC-09.5 If saving or removing fails, no confirmation is shown and the list is unchanged.
- **Traces.** UC-VOL-05, UC-ADM-14 · 5.4 (F56, F16) · D4 · saved\_opportunities · SC-V02, V03.

### C.4 Matching requirements

#### FR-10 · Matching inputs

Priority High · \[TEAM DOC\] Catalog FR-10 · **Changed by** D3, D5, D6

The system shall capture and validate the information matching needs through structured fields and PCC-managed pick-lists.

The Catalog said the fields come from a versioned “active PCC schema”. Release 1 builds the fields into the forms (D3); only the pick-list values are editable (FR-32). The table below is the Catalog’s Matching Inputs table, made exact.

| Input area | The opportunity provides | The PCC Connect provides | Used for |
| --- | --- | --- | --- |
| Role | One role type | Role types accepted (at least one) | Score S2 |
| Skills and credentials | Items marked *required*; items marked *nice to have* | Skills, credentials, languages, physical abilities (optional) | Gate G2 (required items); score S1 |
| Cause | The organization’s cause areas | Causes cared about (at least one) | Score S3 |
| Schedule | Date, start and end time, weekly repeat or not, end date | Days (at least one), time bands, season | Gate G4; score S4 |
| Commitment | One-time, short-term or ongoing | Commitment types accepted (at least one) | Score S5 |
| Place and work mode | Work mode (on-site, hybrid, remote), city, ZIP code, street address (private) | Format (in person, remote, either), travel distance, city, ZIP code | Gate G6; score S6 |
| Age | Minimum age (18 or more) | Date of birth (private) | Gate G1 |
| Background check | Required or not | Willing (yes or no) | Gate G3 |
| Openings | Spots needed and confirmed connections | — | Gate G5 (a spot is left); never scored |

- **Acceptance criteria.**
  - AC-10.1 Each form field has the format, unit and permitted values given in FR-03, FR-06 and Section H, and the form shows them.
  - AC-10.2 A pick-list field accepts only active items; a tampered value is refused and nothing is saved.
  - AC-10.3 A missing required field blocks submission; a missing optional field does not.
  - AC-10.4 Updated PCC Connect or opportunity information is used by the next request for results.
  - AC-10.5 The three time bands are morning 6:00 am–12:00 pm, afternoon 12:00–5:00 pm and evening 5:00–9:00 pm, Eastern **\[PROPOSED\]**. No band ticked means any time.
  - AC-10.6 A pick-list item that PCC turns off disappears from the forms and is ignored by matching; it is never deleted.
- **Traces.** UC-VOL-01, UC-VOL-02, UC-ORG-03, UC-MAT-01 · 1.0, 3.0, 4.2 · D1, D3, D6 · PCC Connect\_profiles, opportunities, terms, profile\_terms, opportunity\_terms · SC-P08, V07, O04.

#### FR-11 · Eligibility and scoring

Priority High · \[TEAM DOC\] Catalog FR-11 · **Changed by** D3, D4a, D4b, D5, D6a, D6b

The system shall compare each opportunity with each PCC Connect, remove every pair that fails a must-pass check, and score the pairs that remain. Section E holds the exact rules, formulas and worked examples; this requirement states what must be true.

- **Changes from the Catalog.** There is no “scoring profile version” or “configuration version” (D3). A required credential that is “not currently held” excludes a pair; there are no expiry dates (D5). Raw weights are replaced by six whole-number weights that total 100 (D4a). Distance can exclude a pair (D6b).
- **Acceptance criteria.**
  - AC-11.1 A pair that fails any of G1–G6 is never scored and is shown to nobody. The PCC Connect can see the reason on the Hidden opportunities list (FR-27).
  - AC-11.2 A pair for which a check cannot be decided is treated as not eligible, and the PCC Connect sees “Finish your profile to see more opportunities.”
  - AC-11.3 An eligible pair gets score = sum of (weight × fit) divided by the sum of the weights used, rounded half up to one decimal with exact arithmetic.
  - AC-11.4 The same inputs and the same weights always give the same score.
  - AC-11.5 If the stored weights are not valid (do not total 100) or no weight is above zero, the pair stays eligible and shows “Score unavailable”.
  - AC-11.6 Matches are computed when someone asks for them. Only the score at the moment of a response is stored with that response.
  - AC-11.7 Each worked example in Section E.8 produces exactly the listed score and order.
  - AC-11.8 Matching reads only the column-limited views, which hold no email, phone, last name, street address or contact columns.
- **Traces.** UC-MAT-01, UC-MAT-02 · 4.1–4.5 · D1, D3, D5, D6 · v\_match\_PCC Connects, v\_match\_opportunities, matching\_rules, zip\_centroids · SC-V02, O03, A07.

### C.5 Connection and communication requirements

#### FR-12 · Mutual interest creates a connection

Priority High · \[TEAM DOC\] Catalog FR-12 · **Changed by** D10

The system shall record each party’s interest once per opportunity and confirm a connection only when the organization and the PCC Connect have both expressed interest in the same eligible opportunity.

- **Rules.** The second party’s action triggers the check. The system re-checks, in one database transaction, that the opportunity is active, the organization is approved, the pair still passes G1–G6, a spot remains, neither side has declined or withdrawn, and the person acting has a confirmed email address. Only then does it create the connection (status *confirmed*) and tell both parties (N3).
- **Acceptance criteria.**
  - AC-12.1 The first party’s interest is saved as *pending* and creates no connection.
  - AC-12.2 The second party’s interest creates exactly one connection, in either order (PCC Connect first or organization first).
  - AC-12.3 Repeating either action creates no second record and no second connection.
  - AC-12.4 If the opportunity is inactive, the pair is no longer eligible, or no spot remains, no connection is created and the person sees “This opportunity is no longer available.” or “All spots are taken.”
  - AC-12.5 If two organizations’ accept actions race for the last spot, one connection is created and the other is refused with “All spots are taken.”
  - AC-12.6 If the save fails, no connection exists and no contact details are released.
  - AC-12.7 A declined or withdrawn response can never become a connection (BR-16).
  - AC-12.8 A person whose email is not confirmed sees “Confirm your email first.” and nothing is recorded **\[PROPOSED\]**.
- **Traces.** UC-CON-01, UC-CON-02, UC-VOL-04, UC-ORG-05, UC-VOL-06 · 5.1, 5.2 · D4 · interests, connections · SC-V02, O03.

#### FR-13 · Notifications

Priority High · \[TEAM DOC\] Catalog FR-13 · **Changed by** D1, D7, D10, D11a, D12

The system shall notify the right people of the events below by in-app notice and, where marked, by email.

| ID | Event | To | In-app | Email | Sent once per |
| --- | --- | --- | --- | --- | --- |
| N1 | A PCC Connect expresses interest | The organization | Yes | Yes | PCC Connect + opportunity |
| N2 | An organization expresses interest in a PCC Connect | The PCC Connect | Yes | Yes | PCC Connect + opportunity |
| N3 | A connection is confirmed | Both parties | Yes | Yes, with next steps | Connection + person |
| N4 | A new eligible match: an opportunity is published or changed and the PCC Connect now passes every check | The PCC Connect | Yes | No | PCC Connect + opportunity |
| N5 | Date, time, place or work mode changed, or the opportunity was paused or removed | PCC Connects with a pending interest or a connection | Yes | Yes | Opportunity + change time + PCC Connect |
| N6 | A PCC Connect withdraws (or deletes the account) | The organization | Yes | Yes | Interest |
| N7 | Commitment reminder (FR-15) | Both parties of a connection | Yes | Yes, if “Email me reminders” is on | Occurrence + person |
| N8 | Organization approved, rejected, or asked for more information | The organization | Yes | Yes | Decision |
| N9 | An opportunity is ending soon (FR-29) | The organization | Yes | Yes, if “Email me reminders” is on | Opportunity + end date |
| N10 | An administrator removed, restored or corrected your content (FR-18) | The owner | Yes | Yes | Action |

- **Rules.**
  - The in-app notice is saved first and the email attempt second. A failed email never removes the in-app notice and never blocks the action that caused it.
  - Each notice has a delivery status: *pending*, *sent*, *failed* or *skipped* (the address is not confirmed, the account is inactive, or the person turned reminder emails off).
  - A unique key stops duplicate notices (for example a double-click, or a job that runs twice).
  - When the second party’s action creates a connection, only N3 is sent. N1 and N2 are for interests that stay pending.
  - Emails carry only first names, the organization name, the opportunity title, the date and time, and a sign-in link. Never a last name, email address, phone number, street address, date of birth or score (BR-14).
  - `flask retry-emails` retries *failed* emails up to three attempts in all; after that the notice stays *failed* and is counted on the administrator’s Home page (FR-34).
  - Account emails (confirm email, reset password, administrator invitation, sign-in email change) are sent directly and are not notices.
  - Wording of every email is in Appendix C.
- **Acceptance criteria.**
  - AC-13.1 Each event in the table creates the in-app notice for exactly the people listed, and an email only where marked.
  - AC-13.2 If the email provider is down, the in-app notice exists, its email status is *failed*, and the user’s action still succeeded.
  - AC-13.3 Two identical events create one notice per person.
  - AC-13.4 No email body contains a last name, email address, phone number, street address, date of birth or score.
  - AC-13.5 `retry-emails` sends *failed* emails that have fewer than three attempts and marks them *sent*; after the third failure it stops.
  - AC-13.6 An unconfirmed email address gets status *skipped*, and the in-app notice remains.
  - AC-13.7 N4 is in-app only and is created once per PCC Connect and opportunity, however often the opportunity is edited.
  - AC-13.8 N5 is not sent to PCC Connects who withdrew, were declined, or have no interest or connection.
  - AC-13.9 When an interest completes a connection, both parties get N3 and neither gets N1 or N2.
- **Traces.** UC-CON-03, UC-CON-05, UC-CON-06, UC-CON-07, UC-VOL-07, UC-ADM-01, UC-ADM-05, UC-CON-01 · 5.5, 5.6 · D7 · notifications · SC-S01.

#### FR-14 · Contact details after a connection

Priority High · \[TEAM DOC\] Catalog FR-14 · **Changed by** D1, D7 (messaging removed)

The system shall show contact details to the two parties of a confirmed connection and to no one else. There is no in-app messaging (D1).

- **What is shown after a connection.** The PCC Connect sees the organization’s contact person (name, email, phone), the website, and the street address only if “Share address after connecting” was ticked. The organization sees the PCC Connect’s full name, email and phone (if given). A “What happens next” panel gives the next steps (Appendix C). Neither side ever sees the other’s date of birth or background-check answer.
- **Connection states shown.** *Waiting for organization*, *Waiting for PCC Connect*, *Connected*, *Not selected this time*, *Ended*, *Opportunity removed*.
- **Acceptance criteria.**
  - AC-14.1 Before a connection is confirmed, no page or email shows the other side’s last name, email, phone or street address.
  - AC-14.2 After confirmation, both parties see the fields listed above, and only those.
  - AC-14.3 A signed-in user who is not a party to the connection gets 403.
  - AC-14.4 When a connection ends (withdrawal, removal, deletion) the contact details disappear from the page for both sides.
  - AC-14.5 If the other party’s account was deleted, the page says “Former PCC Connect” or “Former organization” and shows no personal details.
  - AC-14.6 The street address is hidden when “Share address after connecting” is not ticked.
  - AC-14.7 The organization has a Connections page (SC-O06) that lists its connections with the PCC Connect’s details.
- **Traces.** UC-CON-04, UC-VOL-06 · 5.3 (F57–F60) · D1, D2, D4 · connections, interests, users, PCC Connect\_profiles, organization\_profiles · SC-V04, V05, O06.

#### FR-15 · Commitment reminders

Priority Medium · \[TEAM DOC\] Catalog FR-15 · **Changed by** D10

The system shall remind both parties of a confirmed connection about a commitment that starts the next calendar day.

- **Rules.** The daily job runs at 8:00 am Eastern and covers every occurrence that starts on the next calendar day. For a weekly repeat, the occurrences are the first date plus 7, 14, 21 … days up to the end date. The reminder goes to both parties as an in-app notice (always) and an email (unless the person turned “Email me reminders” off). One reminder per occurrence per person. No reminder when the opportunity is paused, deleted or expired for new dates, the connection has ended, or the PCC Connect withdrew. A rescheduled occurrence uses its new date. The lead time (24 hours) and the hour (8:00 am) are settings (Appendix A). The hourly job sends only when the Eastern time is 8:00 am or later and today’s run has not finished, which covers clock changes and a host that was down.
- **Acceptance criteria.**
  - AC-15.1 On the day before an occurrence, each party gets one in-app notice and one email at or after 8:00 am Eastern.
  - AC-15.2 Running the job twice on the same day sends nothing the second time.
  - AC-15.3 No reminder is created for a paused, deleted or removed opportunity, an ended connection, or a withdrawn PCC Connect.
  - AC-15.4 After the date or time is edited, the reminder uses the new date.
  - AC-15.5 A person with “Email me reminders” off gets the in-app notice only.
  - AC-15.6 A failed email is recorded as *failed* and retried; the job run is recorded in job\_runs.
  - AC-15.7 Each weekly occurrence is reminded separately.
- **Traces.** UC-CON-06, UC-SYS-01 · 5.6 · D3, D4, D7 · opportunities, connections, notifications, job\_runs · SC-S01.

### C.6 Administration requirements

All administrator functions need a signed-in administrator who has passed two-step sign-in (FR-23). Anyone else gets 403. There is one administrator level (D11a).

#### FR-16 · Approve organizations

Priority High · \[TEAM DOC\] Catalog FR-16 · **Changed by** D12 (“Ask for info”)

The system shall let a PCC administrator approve a nonprofit organization, reject it, or ask it for more information.

- **Rules.** The queue (SC-A02) lists *pending* organizations, oldest first, with name, city, days waiting, mission, the “How can PCC verify you?” text, website, contact person, email, phone, and a flag “Email not confirmed” where it applies. *Reject* and *Ask for more information* need a note (up to 500 characters) that the organization will read. *Approve* may carry a note. Asking for information leaves the status *pending* and records the time; the organization is told (N8), corrects its profile, and the item shows “Information received”. Approval is described to the public as “Approved by PCC — a basic approval, not an endorsement”. An organization that was already decided shows its current status instead (another administrator may have acted).
- **Acceptance criteria.**
  - AC-16.1 The queue lists only *pending* organizations, oldest first.
  - AC-16.2 *Approve* sets the status *approved*, records the administrator and the time, lets the organization publish, and sends N8.
  - AC-16.3 *Reject* without a note is refused; with a note it sets *rejected* and sends N8 with the note.
  - AC-16.4 *Ask for more information* without a note is refused; with a note the status stays *pending*, N8 is sent, and the queue shows “Waiting for the organization”.
  - AC-16.5 If the organization was already decided, the page shows the current status and changes nothing.
  - AC-16.6 A PCC Connect or organization account gets 403 on every queue page.
  - AC-16.7 If the decision cannot be saved, no confirmation appears and the status is unchanged.
  - AC-16.8 Each decision is written to the activity log with the administrator id, time, organization id and decision.
  - AC-16.9 A *rejected* organization that presses “Send again” returns to the queue as *pending*.
- **Traces.** UC-ADM-01 · 6.0 (F23, F63, F64) · D2, D7, D8 · organization\_profiles, notifications, audit\_log · SC-A02, A03.

#### FR-17 · Scoring weights

Priority High · \[TEAM DOC\] Catalog FR-17 · **Changed by** D3, D4a (reduced to the weights)

The system shall let a PCC administrator view and change the six scoring weights on one screen. Defining fields, eligibility rules, factors, methods and a missing-value policy, and publishing numbered versions, are future work (D3).

- **Rules.** Six whole-number weights from 0 to 100: skills 30, role type 20, cause 15, schedule 15, commitment 10, distance 10 at the start. The screen shows the live total (“Total 100 / 100”) and the note “Always excluded, regardless of weights: under the minimum age, a required credential or skill not held, a background check the PCC Connect will not do, no time in common, too far for an on-site role.” The weights must total exactly 100 or the whole save is rejected and the last valid set stays. A weight of 0 turns that factor off. A change takes effect on the next request for results. Every change is written to the activity log with who, when and old → new values (BR-19).
- **Acceptance criteria.**
  - AC-17.1 A set of six weights that totals 100 is saved, takes effect at once, and is logged.
  - AC-17.2 A total other than 100 is refused with “The six weights must add up to 100. They add up to \<n>.” and the stored weights do not change.
  - AC-17.3 A weight below 0, above 100, empty, or not a whole number is refused.
  - AC-17.4 A weight of 0 is accepted when the total is still 100; that factor then adds nothing to any score.
  - AC-17.5 After a change, the next results use the new weights.
  - AC-17.6 Each log entry names the administrator, the time, and each weight’s old and new value.
  - AC-17.7 A non-administrator gets 403.
  - AC-17.8 The screen has no preview and no version list.
- **Traces.** UC-ADM-04 · 6.0 (F24, F67, F68) · D5 · matching\_rules, audit\_log · SC-A07.

#### FR-18 · Moderation

Priority High · \[TEAM DOC\] Catalog FR-18 · **Changed by** D11a, D12

The system shall let a PCC administrator find an organization, a PCC Connect profile or an opportunity, and remove it, restore it, or correct its text, with a recorded reason.

- **Rules.** The Moderation screen (SC-A10) searches by organization name, PCC Connect name or email, or opportunity title. Each action needs a typed reason (up to 500 characters) and a confirmation step. Content that is used to sell, advertise, ask for donations or recruit for paid work is outside the purpose of the site and may be removed, with that reason typed like any other (the client’s trust-and-safety point, September 19). The owner gets an in-app notice and an email with the reason (N10). *Remove* hides the item from matching and from every other user: a removed PCC Connect profile is not shown to organizations, a removed organization’s opportunities leave matching, a removed opportunity is hidden. The owner can still sign in and sees why. *Restore* reverses a removal. *Correct* changes text fields (for example clears a link or a phrase); the history lists the fields changed, not their values. The administrator never sees a date of birth or a background-check answer. Users cannot report content in release 1 (Section M).
- **Acceptance criteria.**
  - AC-18.1 Searching finds matching organizations, PCC Connects and opportunities.
  - AC-18.2 *Remove*, *Restore* and *Correct* are refused without a reason.
  - AC-18.3 After *Remove*, the item is absent from all PCC Connect and organization results and lists, and the owner sees the reason.
  - AC-18.4 The owner receives N10 (in-app and email) naming the action and reason.
  - AC-18.5 *Restore* returns the item to matching.
  - AC-18.6 Removing an item that is already removed shows its current status and changes nothing.
  - AC-18.7 Cancelling the confirmation leaves the original unchanged.
  - AC-18.8 Each action creates a moderation history record and an activity-log entry.
  - AC-18.9 If the change cannot be saved, the last saved state remains and no notice is sent.
  - AC-18.10 The moderation pages never display a date of birth or a background-check answer.
- **Traces.** UC-ADM-05 · 6.0 (F23, F61–F66) · D2, D3, D8 · PCC Connect\_profiles, organization\_profiles, opportunities, moderation\_actions, notifications · SC-A10.

#### FR-19 · Find opportunities nobody has answered

Priority Medium · \[TEAM DOC\] Catalog FR-19 · **Changed by** D12

The system shall list active opportunities that have had no expressions of interest for at least the “no interest” number of days (10 at the start, one setting shared with the organization banner in FR-29).

- **Rules.** An opportunity is listed when it is *active*, was posted at least 10 days ago, and has no PCC Connect interest (PCC Connect-initiated interests that are not withdrawn). Each row shows organization, title, posting date, days open, interest count and role type, with a “Contact organization” detail (the contact person’s name, email and phone). Filled, expired, paused and deleted opportunities are excluded. A record missing its posting date is flagged “Check this record”.
- **Acceptance criteria.**
  - AC-19.1 An active opportunity posted 10 or more days ago with no interest is listed; one posted 9 days ago is not.
  - AC-19.2 An opportunity with at least one non-withdrawn PCC Connect interest is not listed.
  - AC-19.3 Filled, expired, paused and deleted opportunities are not listed.
  - AC-19.4 With none to list, the page says “Every active opportunity has had interest.”
  - AC-19.5 Changing the setting changes the list and the organization banner together.
  - AC-19.6 A non-administrator gets 403.
- **Traces.** UC-ADM-06 · 6.0 (F26, F27, F66, F71) · D3, D4 · opportunities, interests · SC-A04.

#### FR-20 · Reports

Priority Medium · \[TEAM DOC\] Catalog FR-20 · **Changed by** D8, D12 (measures made exact)

The system shall let a PCC administrator choose a report type and a period and see counts and summary measures.

| Report | Measures (all for the chosen period unless stated) |
| --- | --- |
| Organizations | Registered by the end of the period; approved; pending; rejected; new in the period (registered during it). |
| PCC Connects | Registered by the end of the period (deleted accounts excluded); new in the period; with at least one connection made in the period. |
| Opportunities | Posted in the period; active at the end; filled; expired; spots posted. |
| Connections | Made in the period; ended in the period (withdrawn or removed); still confirmed at the end. |
| Filled roles | Roles filled in the period (connections confirmed during it). For opportunities posted in the period: spots posted, spots filled so far, and “X of Y spots filled” with the percentage (never above 100%). A table by cause counts an opportunity under each cause of its organization and says so. |

Hours are not reported (D8).

- **Rules.** The period has a start date and an end date (Eastern, both included); the start may not be after the end, the end may not be in the future, and the period may not exceed five years; the default is the last 30 days. Scrubbed accounts still count in totals because their anonymous records remain (FR-30). A failure while calculating shows an error, never a partial report.
- **Acceptance criteria.**
  - AC-20.1 Each report shows exactly the measures in the table, computed from the records.
  - AC-20.2 A period with no records shows “No records in this period.”
  - AC-20.3 A start date after the end date, an end date in the future, or a period over five years is refused with a message asking for a valid period.
  - AC-20.4 The fill percentage never exceeds 100%.
  - AC-20.5 If the calculation fails, the page shows an error and no numbers.
  - AC-20.6 Counts for deleted opportunities and scrubbed accounts stay in the totals.
  - AC-20.7 A non-administrator gets 403.
- **Traces.** UC-ADM-07 · 6.0 (F26, F28, F62, F64, F66, F71) · D1–D4 · organization\_profiles, users, opportunities, interests, connections · SC-A05.

#### FR-21 · CSV export

Priority Medium · \[TEAM DOC\] Catalog FR-21 · **Changed by** D11b

The system shall let a PCC administrator export permitted PCC Connect and connection data as a CSV file for PCC reporting and communication.

- **PCC Connect export columns.** First name, last name, email, phone, city, causes, role types, skills, availability summary, sign-up date, status. Deleted (scrubbed) accounts are left out.
- **Connection export columns.** Opportunity, organization, PCC Connect name, date connected, status.
- **Never exported.** Date of birth or age, the background-check answer, street address, passwords or any secret.
- **Rules.** Filters: PCC Connects by sign-up date and status; connections by date and status. A confirmation page lists the columns, the row count and a reminder that the file holds personal data, and the file downloads only after the administrator confirms. Each export is logged with who, when, category, filters and row count (never the data). Any cell that starts with = + - @ is made safe by putting an apostrophe in front, so a spreadsheet cannot run it. The file is UTF-8 with a header row. A request for a restricted column is refused. **\[ASSUMPTION\]** PCC’s privacy notice says PCC Connects’ details may be used for PCC reporting and communication; there is no separate opt-in in release 1.
- **Acceptance criteria.**
  - AC-21.1 The PCC Connect file has exactly the PCC Connect columns, and the connection file exactly the connection columns.
  - AC-21.2 No file ever contains a date of birth, age, background-check answer, street address or password hash.
  - AC-21.3 A cell such as `=HYPERLINK("x")` appears in the file as `'=HYPERLINK("x")`.
  - AC-21.4 A filter that matches nothing shows “No records match.” and no file is produced.
  - AC-21.5 Each export creates one activity-log entry with the row count.
  - AC-21.6 Requesting a restricted column (for example by editing the web address) is refused.
  - AC-21.7 If the file cannot be built, the page reports the failure and offers no partial file.
  - AC-21.8 A non-administrator gets 403.
- **Traces.** UC-ADM-08 · 6.0 (F26, F28, F62, F71) · D1, D4, D8 · users, PCC Connect\_profiles, profile\_terms, interests, connections, audit\_log · SC-A06.

### C.7 New requirements to add to the Catalog

The Catalog has no requirement for sign-in, withdrawing, the Notifications page, deleting accounts, or the administrator’s maintenance screens, yet the client documents, the decisions or the prototype need them. Dr. Drake’s rule is that anything downstream must exist upstream, so these are added here and listed in the Change Log.

#### FR-22 · Sign in, sign out, confirm email, reset and change password

Priority High · New · built in slice 1 · \[TEAM DOC\] built behavior

The system shall let a registered person sign in and out, confirm an email address, reset a forgotten password, and change a password.

- **Rules.** Sign-in needs email and password. A wrong email and a wrong password give the same message and take the same time. Five failed attempts for one email, or 40 from one IP address, within 15 minutes lock sign-in for 15 minutes. A deactivated or deleted account cannot sign in. A session lasts 12 hours and ends at sign-out; after a password change or reset all other sessions end. “Next page” links only go to pages on this site. A confirmation link is valid for 3 days and can be re-sent once a minute. A reset link is valid for 1 hour and works once; a request always gets the same reply whether or not the account exists; limits are 3 requests per hour for one account and 20 per hour from one IP address. Changing a password needs the current password (5 tries in 15 minutes). A password has 10 to 200 characters, is not on the common-password list, does not contain the email or the name (4 or more characters), and has at least 4 different characters.
- **Acceptance criteria.**
  - AC-22.1 Correct credentials open the person’s own home page (PCC Connect, organization or administrator).
  - AC-22.2 A wrong email and a wrong password both show “That email and password don’t match. Check them and try again.”
  - AC-22.3 The sixth failed attempt for one email within 15 minutes shows “Too many sign-in attempts. Please wait 15 minutes, or reset your password.” even with the right password.
  - AC-22.4 A deactivated account cannot sign in and gets the same message as a wrong password.
  - AC-22.5 A session older than 12 hours, or ended by sign-out, no longer opens signed-in pages.
  - AC-22.6 Each password rule is enforced with a message that says what to change.
  - AC-22.7 A reset link works once and not after 1 hour; after use, the old password and all sessions stop working.
  - AC-22.8 A reset request for an unknown email shows the same reply as for a known one and sends nothing.
  - AC-22.9 A “next” value such as `//example.com` or `https://example.com` is ignored.
  - AC-22.10 An expired confirmation link shows a clear message and a way to request a new one.
  - AC-22.11 A second resend within a minute is refused with “Please wait a minute before asking for another.”
  - AC-22.12 Changing the password with a wrong current password is refused and changes nothing.
- **Traces.** UC-ACC-01, UC-ACC-02, UC-ORG-01, UC-VOL-01 · 1.0, 2.0, 6.0 (F02, F04, F06, F08, F21, F22, F76–F81) · D8 · users, attempts, audit\_log · SC-P04, P06, P07, P10, P11, S02.

#### FR-23 · Two-step sign-in

Priority High · New · built in slice 1 · \[CLIENT\] Oct 12 “MFA required for admins, optional for organizations, not required for PCC Connects”

The system shall add a second sign-in step with a six-digit code from an authenticator app.

- **Rules.** Required for administrators: until set up, an administrator can open only the set-up page. Optional for organizations (turn on and off in Account settings; turning off needs the password; administrators cannot turn it off). Never offered to PCC Connects (the pages do not exist for them). Codes follow the standard 30-second time-based method; one step either side is accepted; a code works once. Eight single-use backup codes are shown once at set-up; new codes need the password. Six wrong codes in 15 minutes lock the step for 15 minutes. Recovery (D11a): a backup code; otherwise another administrator resets the person’s two-step; otherwise, if there is only one administrator, the server command `flask reset-mfa --email <address>`.
- **Acceptance criteria.**
  - AC-23.1 A new administrator is sent to set-up and cannot reach any other administrator page until the first code is confirmed.
  - AC-23.2 A correct current code lets the person in; a wrong or reused code does not.
  - AC-23.3 A backup code works once.
  - AC-23.4 An organization can turn two-step on, then must give a code at each sign-in; turning it off needs the password.
  - AC-23.5 A PCC Connect who opens a two-step page gets “not found”.
  - AC-23.6 The seventh wrong code in 15 minutes is refused even if correct, until the lock ends.
  - AC-23.7 After an administrator resets someone’s two-step, that person’s sessions end and they set it up again at the next sign-in.
  - AC-23.8 An administrator cannot reset or deactivate their own account (FR-31).
- **Traces.** UC-ACC-03 · 6.0, 2.0 · D8 · users, backup\_codes · SC-P05, S03, S02.

#### FR-24 · Withdraw from an opportunity

Priority High · New · \[CLIENT\] Oct 12 “withdraw from opportunities” · \[TEAM D10\]

The system shall let a PCC Connect withdraw an interest or end a connection, and tell the organization.

- **Rules.** On the Connections page the PCC Connect chooses “Withdraw my interest” (pending) or “Withdraw from this opportunity” (confirmed). A confirmation page says the step is final (BR-16). A pending interest becomes *withdrawn*. A confirmed connection becomes *ended* and its interest *withdrawn*. The spot is free again. Contact details disappear for both sides. Reminders stop. The organization gets N6 with the PCC Connect’s first name.
- **Acceptance criteria.**
  - AC-24.1 Withdrawing a pending interest sets it *withdrawn*; no connection exists.
  - AC-24.2 Withdrawing a confirmed connection sets the connection *ended* and the interest *withdrawn*; spots remaining rises by one.
  - AC-24.3 The organization receives N6 (in-app and email).
  - AC-24.4 Neither side can see the other’s contact details after withdrawal.
  - AC-24.5 The PCC Connect cannot express interest in the same opportunity again; Discover never shows it.
  - AC-24.6 No further reminders are created for the opportunity.
  - AC-24.7 Cancelling the confirmation changes nothing.
  - AC-24.8 A PCC Connect cannot withdraw another PCC Connect’s connection (403).
  - AC-24.9 If the change cannot be saved, nothing changes and no notice is sent.
- **Traces.** UC-VOL-07 · 5.1, 5.5 · D4, D7 · interests, connections, notifications · SC-V04, V05.

#### FR-25 · Notifications page

Priority Medium · New · \[TEAM D12\]

The system shall show each signed-in person their in-app notices, with an unread count.

- **Rules.** Newest first, 20 per page. Opening a notice marks it read and goes to the related opportunity or connection (or says it is no longer available). “Mark all as read”. The unread count shows on the menu and the phone tab bar. A person sees only their own notices. Notices older than 12 months are removed (FR-38). Text never holds contact details (BR-14).
- **Acceptance criteria.**
  - AC-25.1 New notices appear at the top and raise the unread count.
  - AC-25.2 Opening a notice marks it read and lowers the count.
  - AC-25.3 “Mark all as read” sets the count to zero.
  - AC-25.4 With none, the page says “You have no notifications.”
  - AC-25.5 A person cannot open another person’s notice (403).
- **Traces.** UC-ACC-05, UC-CON-05 · 5.5 · D7 · notifications · SC-S01.

#### FR-26 · Account settings

Priority Medium · New · \[TEAM D10, D12\]

The system shall give each person an Account page.

- **Rules.** Contents: your details (name; phone for PCC Connects), change password (FR-22), “Email me reminders” (checked at the start; affects N7 and N9 emails only), two-step sign-in (organizations and administrators; FR-23), and, for PCC Connects, “Delete my account”; for organizations, “Request deletion” (FR-02). The sign-in email cannot be changed here.
- **Acceptance criteria.**
  - AC-26.1 Unticking “Email me reminders” stops N7 and N9 emails and leaves the in-app notices.
  - AC-26.2 Saving valid details confirms “Your details are saved.”; invalid details save nothing.
  - AC-26.3 The page offers two-step only to organizations and administrators.
  - AC-26.4 No field changes the sign-in email.
- **Traces.** UC-ACC-04, UC-CON-06 · 1.0, 2.0, 6.0 · D8 · users · SC-S02.

#### FR-27 · Explain suggestions and exclusions

Priority Medium · New · \[TEAM D12\] (prototype “Why we suggested this”, score bars, fit labels, Hidden opportunities)

The system shall tell a PCC Connect why an opportunity was suggested, how its score was made, and why other opportunities are hidden.

- **Rules.** *Reasons:* up to three, chosen from fixed sentence templates (Section E.6), ordered by each factor’s weighted contribution; they never show protected data. *Score breakdown* (“See how the match score is calculated”): six bars with each fit (0–100) and its weight, and the sentence “Score = the weighted average of the six criteria PCC sets. No contact details are shared until you and the organization both agree.” *Fit label:* Excellent 85.0 and above, Good 70.0 to 84.9, Possible below 70.0 (cut-offs are settings, **\[PROPOSED\]**). *Hidden opportunities:* the footer “\<n> opportunities are hidden because they don’t meet a must-have requirement. See why” opens a list; each entry gives the title, organization and the plain-language reason for the first failed check (Section E.7). Opportunities that are merely full, paused or answered are not counted as hidden.
- **Acceptance criteria.**
  - AC-27.1 Each card shows one to three reasons, each from the template list and true for that pair.
  - AC-27.2 The breakdown bars multiply to the score shown (within the one-decimal rounding).
  - AC-27.3 The fit label matches the cut-offs: 85.0 Excellent, 84.9 Good, 70.0 Good, 69.9 Possible.
  - AC-27.4 The hidden list shows only opportunities that fail G1–G4 or G6 for this PCC Connect, with the reason in plain words.
  - AC-27.5 No reason, bar or hidden-list entry shows another person’s protected data.
  - AC-27.6 When there are no hidden opportunities the footer is not shown.
- **Traces.** UC-VOL-08, UC-VOL-09, UC-VOL-03 · 4.4, 4.5 · D5, D6 · v\_match\_\* views, matching\_rules · SC-V02, V08.

#### FR-28 · Copy an opportunity as new

Priority Medium · New · \[TEAM D12\] (prototype “Repost”)

The system shall let an organization start a new opportunity from an existing one.

- **Rules.** The form opens with every field copied except the date, times and end date, which are blank; the status of the new opportunity is set when it is published; the original is not changed.
- **Acceptance criteria.**
  - AC-28.1 “Copy as new” opens a pre-filled form with the dates empty.
  - AC-28.2 Publishing creates a separate opportunity; the original keeps its status and history.
  - AC-28.3 Copying another organization’s opportunity is refused (403).
- **Traces.** UC-ORG-06 · 3.0 · D3 · opportunities, opportunity\_terms · SC-O02, O04.

#### FR-29 · Ending and no-interest reminders for organizations

Priority Medium · New · \[CLIENT\] Sep 19 “the system must prompt, expire, and remind” · \[TEAM D12\]

The system shall remind an organization three days before an opportunity ends and warn it when an opportunity has had no interest.

- **Rules.** N9 is created by the daily job three days before the end date, once per opportunity and end date. A banner on the organization’s Home and Opportunities pages reads “\<Title> has had no interest in \<n> days. Try changing the time or description, or call PCC and we’ll help you recruit.” for an active opportunity with no PCC Connect interest that is at least as old as the “no interest” setting (10 days).
- **Acceptance criteria.**
  - AC-29.1 On the third day before the end date, N9 is created once; running the job again creates nothing.
  - AC-29.2 Extending the end date and reaching the new third-to-last day creates a new N9.
  - AC-29.3 The banner shows at 10 days with no interest and not at 9, and disappears after the first PCC Connect interest.
  - AC-29.4 Paused, filled, expired and deleted opportunities get neither N9 nor the banner.
- **Traces.** UC-CON-07, UC-ORG-04, UC-SYS-01 · 5.6 · D3, D4, D7 · opportunities, interests, notifications · SC-O01, O02.

#### FR-30 · Deactivate and delete accounts (scrub in place)

Priority High · New · \[TEAM D11b\] (answers ERD open decision 21)

The system shall let an administrator deactivate any account, and shall delete an account by erasing the person’s details while keeping anonymous history.

- **PCC Connect deletion** (by the PCC Connect, or by an administrator on the person’s request). *Erased:* name, email (replaced by `deleted-<id>@deleted.invalid`), phone, date of birth, city, ZIP code, notes, background-check answer, picks, availability, saved items, notifications, two-step secrets and backup codes; the password is made unusable. *Kept without any person attached:* the account row (id, role, created and deleted dates), interest and connection rows, and activity-log entries (ids and roles only). Pending interests become *withdrawn*, confirmed connections *ended*; each organization affected gets N6 without a name.
- **Organization deletion** (requested by the organization, completed by an administrator). *Erased:* the same account details, the name (shown as “Former organization”), mission, city, ZIP code, contact person, email, phone, website, logo file, verification note and causes. Its opportunities are deleted (hidden; descriptions and street addresses cleared; titles and dates kept for counts). PCC Connects with a pending interest or a connection get N5.
- **Deactivation.** The account cannot sign in and leaves matching; nothing is erased; an administrator can reactivate it.
- **Other side sees** “Former PCC Connect” or “Former organization”.
- **Acceptance criteria.**
  - AC-30.1 After a PCC Connect deletes the account, no personal field from the erase list remains anywhere in the database.
  - AC-30.2 The interest and connection rows remain, and report totals do not change.
  - AC-30.3 The deleted person cannot sign in, and the original email can be used to register again as a new account.
  - AC-30.4 An organization with a connection to the deleted PCC Connect sees “Former PCC Connect” and no details, and gets N6.
  - AC-30.5 Deactivation keeps all data, blocks sign-in, hides the profile from matching, and can be undone.
  - AC-30.6 An administrator’s permanent deletion requires a note saying how the person asked.
  - AC-30.7 An administrator cannot deactivate or delete their own account.
  - AC-30.8 Activity-log entries for the deletion hold ids, roles and the administrator’s note, and no name, email address, phone number or date of birth.
  - AC-30.9 Completing an organization’s deletion hides all its opportunities and sends N5 to the PCC Connects involved.
- **Traces.** UC-VOL-02, UC-ORG-02, UC-ADM-09, UC-ADM-11 · 1.0, 2.0, 6.0 · D1, D2, D4, D8 · users and all profile tables · SC-S02, A09.

#### FR-31 · Manage users

Priority High · New · \[CLIENT\] Oct 12 “edit or remove any listing or user” · \[TEAM D2, D11a\]

The system shall let an administrator find users, deactivate and reactivate them, reset two-step sign-in, invite administrators, change a sign-in email, and complete deletion requests.

- **Rules.** *Users* (SC-A08): search by name or email; filter by role and by *active*, *deactivated*, *deletion requested*, *no sign-in for 24 months*. Shows name, email, role, status, created date and last sign-in; never a date of birth. *Detail* (SC-A09): the actions below. An administrator cannot act on their own account, cannot sign in as someone else, and never sees a password, a two-step secret, a date of birth or a background-check answer. *Invite an administrator* (SC-A15): first name, last name, email; the link is valid for 1 hour; the new administrator sets a password and two-step sign-in. When only one administrator is active, Home warns “Only one administrator is active. Add another so you are never locked out.”
- **Changing a sign-in email.** (1) The administrator checks who is asking; for an organization, by phoning the number on its approved profile. (2) The administrator enters the new address and a required note on how identity was checked. (3) The system emails a link to the new address; nothing changes yet. (4) When the link is opened (within 3 days), the sign-in email changes, all of that account’s sessions end, the old address is sent a notice, and the change is logged. (5) An unopened link lapses after 3 days.
- **Acceptance criteria.**
  - AC-31.1 Search and filters list the right users and show no date of birth.
  - AC-31.2 Deactivate and reactivate work for other accounts and are refused for the administrator’s own.
  - AC-31.3 An invitation link works once and not after 1 hour.
  - AC-31.4 The email-change steps happen in order; before the new address confirms, the old email still signs in.
  - AC-31.5 An email change without a note is refused.
  - AC-31.6 After an email change the old address receives a notice, sessions end, and the log shows the change without either address.
  - AC-31.7 When one administrator is active the warning appears; with two it does not.
  - AC-31.8 No page shows a password, a two-step secret, a date of birth or a background-check answer.
  - AC-31.9 Every action creates an activity-log entry with ids and roles only, plus the administrator’s note where one is required.
- **Traces.** UC-ADM-09, UC-ADM-10, UC-ADM-11, UC-ADM-17 · 6.0 (F25, F72, F73) · D2, D8 · users, invitations, audit\_log, backup\_codes · SC-A08, A09, A15.

#### FR-32 · Manage pick-lists

Priority Medium · New · built in slice 1 · \[CLIENT\] Oct 12 “manage categories and settings”

The system shall let an administrator add, rename, describe, reorder, turn off and turn on the items in the cause, role-type and skill lists.

- **Rules.** Skill items belong to a category: Professional, Credentials, Languages, Physical, Hands-on. Names are unique within a list (and category). Items are never deleted. Changes apply at once. At least one item in each list stays on. Each change is logged.
- **Acceptance criteria.**
  - AC-32.1 A new item appears in the forms at once.
  - AC-32.2 A duplicate name in the same list is refused.
  - AC-32.3 A turned-off item disappears from forms and is ignored by matching (FR-10).
  - AC-32.4 The last active item in a list cannot be turned off.
  - AC-32.5 Every change creates an activity-log entry.
- **Traces.** UC-ADM-12 · 6.0 (F25, F69, F70) · D6 · terms · SC-A11.

#### FR-33 · Activity log and failed emails

Priority Medium · New · \[TEAM D10, D11a\]

The system shall show administrators a read-only activity log and the number of failed emails.

- **Rules.** The log lists time, actor (name and role), action and target, newest first, with filters for date, action and actor. Entries cannot be changed or deleted by anyone through the website. The log holds ids and roles and, for a sign-in email change and a permanent deletion, the administrator’s short note (checked to contain no email address or phone number). It never holds emails, dates of birth, passwords or message text. A second view lists emails with status *failed*: notice type, recipient role, attempts, time (not the address).
- **Acceptance criteria.**
  - AC-33.1 Sensitive actions (approval, weights, moderation, user changes, exports, backups, sign-in security events) each create one entry.
  - AC-33.2 No page or command lets an administrator edit or delete an entry.
  - AC-33.3 No entry contains an email address, date of birth or password.
  - AC-33.4 The Home page shows the failed-email count, and it matches the failed list.
- **Traces.** UC-ADM-13 · 6.0 (F72, F73) · D7, D8 · audit\_log, notifications · SC-A12, A01.

#### FR-34 · System status

Priority High · New · \[TEAM D13\] (NFR-09)

The system shall show a “System status” card on the administrator Home page.

- **Rules.** The card shows: last backup (time and result); last reminder run; failed-email count; disk space used (database, logos, backups); ZIP codes loaded; email mode; and warnings. A job is *late* (red) when its last good finish is older than 26 hours for the daily jobs (reminders, backup), 3 hours for retry-emails, or 8 days for purge-old, but only while `SCHEDULED_JOBS_ENABLED` is 1 (it is 0 in Stage 1). Other warnings: only one active administrator; failed emails above zero (amber); ZIP list empty (red); emails not being delivered because the mode is a demo mode (amber).
- **Acceptance criteria.**
  - AC-34.1 With all jobs recent the card shows no red items.
  - AC-34.2 A backup older than 26 hours turns the backup line red when scheduled jobs are enabled, and does nothing when they are not.
  - AC-34.3 The card lists the failed-email count and the figure matches FR-33.
  - AC-34.4 An empty ZIP list shows a red warning with what to do.
  - AC-34.5 In demo mail mode the card says emails are saved to the demo outbox and not delivered.
- **Traces.** UC-ADM-14 · 6.0 · D8 · job\_runs, notifications, zip\_centroids, files · SC-A01.

#### FR-35 · Backups page

Priority High · New · \[TEAM D13\] (NFR-08)

The system shall list the stored backups and let an administrator download one.

- **Rules.** The page lists each backup (file name, date, size). “Download backup” asks for the administrator’s password again, then streams the file and writes “backup\_downloaded” to the activity log. A backup is one zip file holding a consistent copy of the database and the logo folder. The nightly job keeps the 14 newest backups plus the first backup of each of the 3 most recent months. PCC deletes downloaded copies after 3 months so the privacy notice stays true.
- **Acceptance criteria.**
  - AC-35.1 The page lists the backup files and their sizes.
  - AC-35.2 A wrong password gives no download.
  - AC-35.3 A correct password downloads a zip that can be restored (Section L tests a restore).
  - AC-35.4 Each download is logged.
  - AC-35.5 After the nightly job runs, the folder holds the newest 14 backups and the monthly ones, and no others.
  - AC-35.6 A non-administrator gets 403.
- **Traces.** UC-ADM-15, UC-SYS-01 · 6.0 · D8, D9 · backup files, audit\_log · SC-A13.

#### FR-36 · Site details

Priority Medium · New · \[TEAM D13\]

The system shall let an administrator edit the PCC phone number, the PCC contact email and the product name.

- **Rules.** Only these three settings are editable here. The phone number shows on the “Call PCC” bar, the footer, and emails. Changes apply at once. Scoring, thresholds and reminder hours are not on this page.
- **Acceptance criteria.**
  - AC-36.1 A valid phone number appears on every page that shows the Call PCC bar after saving.
  - AC-36.2 An invalid phone number or email is refused.
  - AC-36.3 Each change is logged.
  - AC-36.4 The page has no field for weights, thresholds or hours.
- **Traces.** UC-ADM-16 · 6.0 · D8 · site\_settings · SC-A14.

#### FR-37 · Scheduled and maintenance commands

Priority High · New · \[TEAM D10, D13\]

The system shall provide command-line tasks for jobs that run by themselves and for rare technical jobs.

- **Rules.** The commands are listed in Section L. Each one: runs without a web request; can be run twice safely (a second run of `send-reminders` on the same day sends nothing new); writes a row to job\_runs (start, finish, result, a short detail); prints a one-line summary; and exits with an error code if it fails. `seed-demo` refuses to run in production.
- **Acceptance criteria.**
  - AC-37.1 Every command in Section L exists and does what its row says.
  - AC-37.2 Each scheduled command records a job\_runs row with a result of *ok* or *failed*.
  - AC-37.3 Running `send-reminders` twice on one day creates one set of reminders.
  - AC-37.4 `load-zips` run twice leaves one row per ZIP code.
  - AC-37.5 `seed-demo` in production exits with an error and changes nothing.
  - AC-37.6 A failing command exits with a non-zero code and writes *failed* to job\_runs.
- **Traces.** UC-SYS-01, UC-CON-06, UC-CON-07 · 5.5, 5.6, 6.0 · D3, D4, D6, D7, D8 · job\_runs and all tables · SC-A01.

#### FR-38 · Retention and clean-up

Priority Medium · New · \[TEAM D11b\] proposals; PCC’s board must confirm the periods

The system shall remove old records on a schedule and list inactive PCC Connects for review.

- **Rules.** `purge-old` (weekly) removes notices older than 12 months, activity-log entries older than 3 years, sign-in attempt records older than a day, and administrator invitations that expired more than a day ago. PCC Connects with no sign-in for 24 months are listed (filter in SC-A08) for an administrator to review; nothing is deleted automatically. Opportunities, interests and connections are kept without personal details. The privacy notice states these periods and the backup period (about 3 months).
- **Acceptance criteria.**
  - AC-38.1 A notice 366 days old is removed by `purge-old`; one 364 days old is not.
  - AC-38.2 An activity-log entry older than 3 years is removed; a newer one is not.
  - AC-38.3 The inactive filter lists a PCC Connect whose last sign-in was 25 months ago and not one from 23 months ago, and never deletes anyone.
  - AC-38.4 The privacy notice (Appendix D) states every period used here.
- **Traces.** UC-SYS-01, UC-ADM-17 · 6.0 · D7, D8 · notifications, audit\_log, attempts, users · SC-A08.

#### FR-39 · Public pages and help

Priority Medium · New · \[CLIENT\] Sep 19 (terms of use, privacy, non-digital path, readable for older users) · \[TEAM D12\]

The system shall provide the public pages and help aids that let a first-time visitor understand, trust and use it.

- **Rules.** The landing page (SC-P01) explains the five steps, the “About 10 minutes · Free · 18 and older” promise, the privacy promise, and offers “Start sign-up”, “Sign in” and “Register an organization”. Terms (SC-P02) and privacy (SC-P03) are plain-language pages (Appendix D) and say PCC does not screen or vet anyone. Every page shows the “Call PCC” bar with the phone number from Site details, and three text-size buttons (A A A) whose choice is remembered on that device. A health page `/healthz` returns “ok” without touching personal data. Error pages (400 expired form, 403, 404, 413, 500) use plain words and a way back.
- **Acceptance criteria.**
  - AC-39.1 Every public and signed-in page shows the Call PCC bar with the current phone number.
  - AC-39.2 Choosing the larger text size enlarges text on the next page too.
  - AC-39.3 The terms and privacy pages are reachable from sign-up and from every footer.
  - AC-39.4 `/healthz` returns status 200 and the word “ok”.
  - AC-39.5 Each error page shows a plain message and a link to the home page.
- **Traces.** UC-VOL-01, UC-ORG-01 · 1.0, 2.0 · D8 · site\_settings · SC-P01–P03, S04.

### C.8 Business rules

A business rule is something the system must always keep, whichever screen, job or command is running. The server enforces every rule; a screen that hides a button is never the only protection. BR-01 to BR-11 come from the Catalog and BR-12 to BR-20 are new. Where a decision changed a Catalog rule, the rule below is the new wording and the third column says what changed. Section N links every rule to its tests.

| ID | Rule | Source and change | Enforced in |
| --- | --- | --- | --- |
| BR-01 | Required fields must be completed before a profile or an opportunity is submitted. The required fields are the ones marked required on the forms and in Section H. PCC edits the pick-list values (FR-32), not the list of required fields. | \[TEAM DOC\] Catalog BR-01. D3: “the active PCC schema” becomes “the built-in required fields”. | FR-01, FR-03, FR-06, FR-32 |
| BR-02 | Only PCC-approved organizations may publish active opportunities. An organization that is waiting for approval, rejected, deactivated or deleted cannot publish, and none of its opportunities is shown or matched. | \[TEAM DOC\] Catalog BR-02. The states are spelled out; the meaning is the same. | FR-03, FR-04, FR-16 |
| BR-03 | PCC Connects must be at least 18 years old to register. Age is counted from the date of birth on the day of sign-up, birthday included. The date of birth is kept only for this check and for each opportunity’s minimum age (G1). Nobody else sees it, administrators included. | \[CLIENT\] Sep 19 (18 and older). \[TEAM DOC\] Catalog BR-03 and NFR-06. D7: the date of birth is now stored; slice 1 kept only “age confirmed”. | FR-06, FR-10, FR-30 |
| BR-04 | Eligibility rules are pass/fail gates applied before scoring. A pair that fails an applicable gate (G1 to G6, Section E.2) is excluded. If a gate cannot be decided because the profile lacks the information, the pair is hidden and the PCC Connect is asked to finish the profile. | \[TEAM DOC\] Catalog BR-04. D5, D6: the six gates are built in and PCC does not define gates in release 1 (UC-ADM-03 is Future); an undecidable gate hides the pair. | FR-10, FR-11, FR-27 |
| BR-05 | Only eligible opportunities are presented in PCC Connect rankings. Scored opportunities are ranked by score; an eligible opportunity without a calculable score is labelled “Score unavailable” and is not ranked. The order is in BR-20. | \[TEAM DOC\] Catalog BR-05. D4b: unranked items are listed after the ranked ones, not dropped. | FR-05, FR-08, FR-11 |
| BR-06 | A credential or skill that an opportunity marks as required must be currently held by the PCC Connect. “Currently held” means the PCC Connect ticked it on their profile; PCC does not check it and keeps no expiry dates. Items marked “nice to have” only change the score. The organization decides which items are required. | \[TEAM DOC\] Catalog BR-06. D5: “present and valid” becomes “currently held”, and “unless PCC makes them mandatory” becomes “unless the organization marks them required”. | FR-03, FR-10, FR-11 |
| BR-07 | A connection is confirmed only when both parties have expressed interest in the same eligible opportunity. Whichever side acts second triggers the check; the connection is created only if, at that moment, the opportunity is still open and the pair still passes the gates. | \[TEAM DOC\] Catalog BR-07. Made exact by FR-12 (second party’s action, one transaction). | FR-12 |
| BR-08 | Contact details are available only to the two parties of a confirmed connection, and only while it stays confirmed. Table C-1 lists them. | \[TEAM DOC\] Catalog BR-08. D1: details are viewed, there is no messaging. They are hidden again after a withdrawal or an ending (FR-24). | FR-14, FR-24 |
| BR-09 | Paused, filled, expired, deleted and removed opportunities are excluded from active matching. So are the opportunities of an organization that is not approved, or that has been deactivated or deleted. | \[TEAM DOC\] Catalog BR-09. “Removed” (by an administrator) and the organization states are added. | FR-04, FR-10, FR-18 |
| BR-10 | Saved opportunities do not constitute interest and do not create a connection. The organization is not told that a PCC Connect saved an opportunity. | \[TEAM DOC\] Catalog BR-10. The second sentence is added. | FR-09 |
| BR-11 | Reminder processing uses the current commitment schedule. Only confirmed connections that have not ended are reminded. A canceled, ended, paused, deleted or removed commitment gets no reminder, and a rescheduled one uses its updated date. Each occurrence is reminded once per person, at 8:00 am Eastern on the day before. | \[TEAM DOC\] Catalog BR-11. D10: in-app notice plus email, with the “Email me reminders” switch; the hour and the lead time are settings. | FR-15, FR-26 |
| BR-12 | Each organization has exactly one login, and the login and the organization profile are one-to-one. To change the contact person or the login email, an administrator changes the sign-in email after checking who is asking (FR-31). Several logins for one organization are a future feature (Section M). | \[TEAM D2\]. The Catalog says “authorized representative” and is left as written. The client’s documents are silent: confirm with Nichole. | FR-01, FR-02, FR-31 |
| BR-13 | Before a connection, each side sees only what Table C-1 shows. After a connection, each side also sees the other side’s contact details and nothing more. Whatever Table C-1 does not list is hidden. | \[CLIENT\] Sep 19 “no contact information exposed until mutual interest”. \[TEAM D7\] | FR-05, FR-08, FR-14, FR-27, NFR-02 |
| BR-14 | Notices and emails carry no contact details. They carry only first names, the organization name, the opportunity title, the date and time, and a sign-in link; never a last name, email address, phone number, street address, date of birth or score. | \[TEAM D1, D7, D10\] | FR-13, FR-15, FR-25, Appendix C |
| BR-15 | PCC does not screen or vet PCC Connects or organizations on anyone’s behalf. An organization is responsible for screening and supervising its own PCC Connects, including any background check, which it runs itself after a connection. A PCC Connect’s “willing to do a background check” answer is a statement of willingness only; PCC does not run, collect or verify a check. Organization cards say “Approved by PCC — a basic approval, not an endorsement”, and no page says “verified”, “vetted” or “screened”. | \[CLIENT\] Sep 19. \[TEAM D5, D12\]: Prototype D’s “Verified by PCC” badge is dropped. The words “Approved by PCC” are a proposal to confirm with Nichole. | FR-08, FR-16, FR-39, Appendix D |
| BR-16 | A declined or withdrawn response, from either side, is final. The pair can never become a connection, the opportunity never returns to that PCC Connect, and neither side can reopen it. Withdrawing from a confirmed connection ends it and frees the spot. | \[CLIENT\] Oct 12 (withdraw). \[TEAM D10\]. New. | FR-08, FR-12, FR-24 |
| BR-17 | People-facing text (screens, emails, notices, terms) says opportunity, express interest and connect or connection, and keeps a civic, professional tone: no wording, pictures or effects that suggest dating or social media. The one-card-at-a-time view is only a layout. | \[CLIENT\] Sep 19. \[TEAM D12\]: Prototype D words that conflicted (“need”, “Ask for PCC Connects”, “Verified”, “Messages”) are replaced; the word list is in Appendix C. | NFR-11, Section F, Appendix C |
| BR-18 | Free-text fields that another person can read before a connection must not contain email addresses, phone numbers or web links. The fields are: a PCC Connect’s credentials note and availability note, an opportunity’s title and description, and an organization’s mission. A value that does is refused with a message that says what to remove. The detection rules are in Section I.4. | \[TEAM D7\] | FR-01, FR-02, FR-03, FR-06, FR-18 |
| BR-19 | Scoring weights are six whole numbers from 0 to 100 that total exactly 100. A save that breaks this rule is rejected as a whole and the last valid set stays in force. Every change is logged. | \[TEAM D3, D4a\]. Replaces Use Case UC-ADM-04 alternative A1 (“no positive raw weight”). | FR-17 |
| BR-20 | Scores are out of 100 with one decimal, rounded half up using exact arithmetic (stored as whole tenths). A PCC Connect’s list is ordered by score, highest first; ties go to the earlier posting date, then the lower opportunity id. An organization’s list of PCC Connects is ordered by score; ties go to the earlier sign-up, then the lower PCC Connect id. A pair with no calculable score is labelled “Score unavailable” and follows all scored pairs in the same tie order. A score of 0.0 is still a score. Fit labels: Excellent from 85.0, Good from 70.0 to 84.9, Possible below 70.0. | \[TEAM D4b, D12\]. The Catalog said “approval date”; opportunities have none, so “date posted” is used. The organization-list tie rule is new. The fit-label cut-offs are \[PROPOSED\]. | FR-05, FR-08, FR-11, FR-27, Section E.5 |

**Table C-1 · Who sees what** (BR-08 and BR-13)

| Information | Before a connection | After a connection |
| --- | --- | --- |
| About the organization, seen by the PCC Connect: name, logo (or initials), mission, the “Approved by PCC” line | Shown | Shown |
| About the organization, seen by the PCC Connect: opportunity details (title, description, role type, skills, date, time, commitment, work mode, spots, minimum age, whether a background check is required) | Shown | Shown |
| About the organization, seen by the PCC Connect: city and distance in miles | Shown | Shown |
| About the organization, seen by the PCC Connect: contact person’s name, email and phone; website | Hidden | Shown |
| About the organization, seen by the PCC Connect: street address | Hidden | Shown only if “Share address after connecting” was ticked |
| About the PCC Connect, seen by the organization: first name | Shown | Shown |
| About the PCC Connect, seen by the organization: skills and credentials, causes, role types, availability (days, times, season), the two notes, commitment types, city, match score and fit label | Shown | Shown |
| About the PCC Connect, seen by the organization: last name, email, phone | Hidden | Shown (phone only if given) |
| About the PCC Connect, seen by the organization: ZIP code, street address, distance | Hidden | Hidden |
| About the PCC Connect, seen by anyone: date of birth, background-check answer | Hidden | Hidden |

Administrators see what the table shows plus account details such as sign-in email, but never a password, a two-step secret, a date of birth or a background-check answer (Section A.4). After a withdrawal, an ending or a deletion, the “After a connection” column no longer applies to that pair.

## D. Workflows and use cases

This section says, step by step, what each person and each automatic part of the system does. The 27 use cases in the Catalog keep their IDs, priorities and flow numbers. Twenty more are new, because the decisions, the client’s documents or the prototype need them (Dr. Drake’s rule: nothing downstream may exist without an upstream requirement). Two Catalog use cases, UC-ADM-02 and UC-ADM-03, move to the future (D3), so release 1 has 45 use cases.

### D.1 How to read the use cases

- **Parts.** Each use case starts with a line of facts (priority, actor, type, source, which decision changed it, requirements, screens). Then come the goal and trigger, preconditions, inputs and outputs, postconditions, the main flow (numbered) and the other flows.
- **Flow tags.** The Catalog’s “Alternative Flows / Exceptions” keep their A-numbers. Each one is tagged *alternative* (a different path that still succeeds), *exception* (the request is refused or stopped with a message and nothing changes) or *failure* (the system could not finish and nothing is confirmed). New flows continue the numbering.
- **Standard exception, not allowed.** A request for another person’s or organization’s data, or for a page that belongs to another role, is refused with “You don’t have access to that page.” (status 403) and nothing changes. A signed-out visitor is sent to Sign in and returned to the page afterwards.
- **Standard failure, not saved.** If a save or a send cannot be completed, the person sees “We couldn’t save that. Nothing was changed. Please try again, or call PCC at \<phone>.” There is no success screen, no email and no notice, and the action can be repeated safely. Flows below say “standard failure” for this.
- **Words.** A *pair* is one PCC Connect and one opportunity. Gates G1 to G6 and the scoring steps are in Section E, screens (SC-…) in Section F, tables in Section H, requirements (FR-…) in C.2 to C.7 and rules (BR-…) in C.8.
- **Priorities.** Catalog priorities are unchanged. The priorities of the 20 new use cases are proposals **\[PROPOSED\]**.

### D.2 Use-case index

| ID | Use case | Actor | Priority | Origin | Release | Requirements |
| --- | --- | --- | --- | --- | --- | --- |
| UC-ORG-01 | Create Organization Profile | Nonprofit representative | High | Catalog | 1 | FR-01, FR-22, FR-39 |
| UC-ORG-02 | Manage Organization Profile | Authorized representative | Medium | Catalog | 1 | FR-02, FR-30 |
| UC-ORG-03 | Post PCC Connect Opportunity (Catalog: Post PCC Connect Need) | Authorized representative | High | Catalog | 1 | FR-03, FR-10 |
| UC-ORG-04 | Manage Opportunity Postings (Catalog: Manage PCC Connect Postings) | Authorized representative | High | Catalog | 1 | FR-04, FR-29 |
| UC-ORG-05 | Review Matching PCC Connects | Authorized representative | High | Catalog | 1 | FR-05, FR-12 |
| UC-ORG-06 | Copy an Opportunity as New | Authorized representative | Medium | New | 1 | FR-28 |
| UC-VOL-01 | Create PCC Connect Profile | Prospective PCC Connect | High | Catalog | 1 | FR-06, FR-10, FR-22, FR-39 |
| UC-VOL-02 | Manage PCC Connect Profile | PCC Connect | Medium | Catalog | 1 | FR-07, FR-10, FR-30 |
| UC-VOL-03 | Browse Personalized Opportunities | PCC Connect | High | Catalog | 1 | FR-08, FR-27 |
| UC-VOL-04 | Respond to Opportunity | PCC Connect | High | Catalog | 1 | FR-08, FR-12 |
| UC-VOL-05 | Save Opportunities for Later | PCC Connect | Medium | Catalog | 1 | FR-09 |
| UC-VOL-06 | View Established Connections | PCC Connect | Medium | Catalog | 1 | FR-12, FR-14 |
| UC-VOL-07 | Withdraw from an Opportunity | PCC Connect | High | New | 1 | FR-13, FR-24 |
| UC-VOL-08 | Understand Why an Opportunity Was Suggested | PCC Connect | Medium | New | 1 | FR-27 |
| UC-VOL-09 | See Hidden Opportunities | PCC Connect | Medium | New | 1 | FR-27 |
| UC-MAT-01 | Evaluate Eligibility | Matching system | High | Catalog | 1 | FR-08, FR-10, FR-11 |
| UC-MAT-02 | Calculate and Rank Matches | Matching system | High | Catalog | 1 | FR-08, FR-11 |
| UC-CON-01 | Express Interest in a Potential Match | PCC Connect or organization | High | Catalog | 1 | FR-05, FR-12, FR-13 |
| UC-CON-02 | Establish Mutual-Interest Connection | Connection system | High | Catalog | 1 | FR-12 |
| UC-CON-03 | Notify Parties of Confirmed Connection | Notification system | High | Catalog | 1 | FR-13 |
| UC-CON-04 | View Contact Details (Catalog: View Contact Details and Exchange Messages) | PCC Connect or organization | High | Catalog | 1 | FR-14 |
| UC-CON-05 | Notify of New Matches or Interest | Notification system | Medium | Catalog | 1 | FR-13, FR-25 |
| UC-CON-06 | Send Upcoming Commitment Reminders | Notification system | Medium | Catalog | 1 | FR-13, FR-15, FR-26, FR-37 |
| UC-CON-07 | Remind Organization of Ending Opportunity | Notification system | Medium | New | 1 | FR-13, FR-29, FR-37 |
| UC-ACC-01 | Sign In | Any registered person | High | New | 1 | FR-22 |
| UC-ACC-02 | Confirm Email, Reset or Change Password | Any registered person | High | New | 1 | FR-22 |
| UC-ACC-03 | Sign In with a Second Step | Organization, administrator | High | New | 1 | FR-23 |
| UC-ACC-04 | Manage Account Settings | Any registered person | Medium | New | 1 | FR-26 |
| UC-ACC-05 | View Notifications | Any registered person | Medium | New | 1 | FR-25 |
| UC-ADM-01 | Verify and Approve Organizations | PCC administrator | High | Catalog | 1 | FR-13, FR-16 |
| UC-ADM-02 | Configure Matching Fields | PCC administrator | High | Catalog | Future | (was FR-10) |
| UC-ADM-03 | Configure Eligibility Rules | PCC administrator | High | Catalog | Future | (was FR-10, FR-11) |
| UC-ADM-04 | Adjust Scoring Weights (Catalog: Configure Scoring Profile) | PCC administrator | High | Catalog | 1 | FR-17 |
| UC-ADM-05 | Moderate Profiles and Content | PCC administrator | High | Catalog | 1 | FR-13, FR-18 |
| UC-ADM-06 | Identify Unfilled or Low-Interest Opportunities | PCC administrator | Medium | Catalog | 1 | FR-19 |
| UC-ADM-07 | Generate System Reports | PCC administrator | Medium | Catalog | 1 | FR-20 |
| UC-ADM-08 | Export PCC Connect and Connection Data | PCC administrator | Medium | Catalog | 1 | FR-21 |
| UC-ADM-09 | Manage Users | PCC administrator | High | New | 1 | FR-31, FR-30 |
| UC-ADM-10 | Change a Sign-In Email | PCC administrator | Medium | New | 1 | FR-31 |
| UC-ADM-11 | Complete a Deletion Request | PCC administrator | High | New | 1 | FR-30, FR-31 |
| UC-ADM-12 | Manage Pick-Lists | PCC administrator | Medium | New | 1 | FR-32 |
| UC-ADM-13 | View Activity Log and Failed Emails | PCC administrator | Medium | New | 1 | FR-33 |
| UC-ADM-14 | View System Status | PCC administrator | High | New | 1 | FR-09, FR-34 |
| UC-ADM-15 | Download a Backup | PCC administrator | High | New | 1 | FR-08, FR-35 |
| UC-ADM-16 | Edit Site Details | PCC administrator | Medium | New | 1 | FR-36 |
| UC-ADM-17 | Review Inactive PCC Connects | PCC administrator | Medium | New | 1 | FR-38, FR-31 |
| UC-SYS-01 | Run Scheduled Jobs | Scheduler | High | New | 1 | FR-04, FR-15, FR-29, FR-35, FR-37, FR-38 |

### D.3 Organization use cases

#### UC-ORG-01 · Create Organization Profile

Priority High · Actor: nonprofit organization representative · Type: external · \[TEAM DOC\] Catalog UC-ORG-01 · **Changed by** D2, D12 · Requirements FR-01, FR-22, FR-39 · Screens SC-P09, P10, P11, P12

- **Goal and trigger.** Submit an organization profile for PCC review. The representative chooses “Register an organization” on the landing page.
- **Preconditions.** The representative can reach the site. No pending or approved organization has the same name and ZIP code, and the sign-in email is not already in use.
- **Inputs and outputs.** Inputs are the FR-01 fields (name, mission, cause areas, city, ZIP code, contact person, email, phone, website, logo, “How can PCC verify you?”, password, terms box). Outputs are one account, one profile with status *pending*, a “Check your email” screen and a confirmation email.
- **Postconditions.** The representative can edit the profile. It waits for an administrator’s decision, and no opportunity can be published before approval (BR-02).
- **Main flow.**
  1. The representative opens “Register an organization”.
  2. The system shows the form, the required fields and the link to the terms.
  3. The representative enters the information and ticks the terms box.
  4. The representative submits.
  5. The system checks every field (FR-01), the duplicate rule and the sign-up limit.
  6. The system saves the account and profile as *pending*, stores the logo if there is one, and sends the confirmation link.
  7. The system shows “Check your email” (SC-P10). When the link is opened within 3 days, it shows “Email confirmed” (SC-P11); at sign-in the representative sees “Waiting for PCC approval” (SC-P12).
- **Other flows.**
  - A1 (exception) Missing or invalid information: each field shows a plain message and nothing is saved.
  - A2 (exception) Duplicate organization: a sign-in email already in use, or the same name and ZIP code as a pending or approved organization, is refused with the message in AC-01.3 or AC-01.4. No second profile is made.
  - A3 (exception) Terms not accepted: registration is not completed.
  - A4 (failure) Save failure: standard failure; no confirmation email is sent.
  - A5 (exception) Too many sign-ups: the eleventh from one IP address within an hour is refused.
  - A6 (exception) Unusable logo: a file over 1 MB or not PNG, JPG or WebP is refused with a message and the rest of the form is kept.
  - A7 (alternative) The confirmation link has expired: SC-P11 offers a new link (once a minute).

#### UC-ORG-02 · Manage Organization Profile

Priority Medium · Actor: authorized representative · Type: external · \[TEAM DOC\] Catalog UC-ORG-02 · **Changed by** D2, D11b · Requirements FR-02, FR-30 · Screens SC-O05, S02, A09

- **Goal and trigger.** View, update or request deletion of the organization profile. The representative chooses “Organization details”.
- **Preconditions.** The profile exists and the representative is signed in as the organization’s one login (BR-12).
- **Inputs and outputs.** Inputs are changed fields (never the sign-in email), “Send again” on a rejected profile, or “Request deletion” with the password and a ticked confirmation. Outputs are the shown or saved profile, or a recorded deletion request.
- **Postconditions.** The profile shows valid changes. A deletion request stays recorded until an administrator completes it (UC-ADM-11) or the representative cancels it.
- **Main flow.**
  1. The representative opens “Organization details”.
  2. The system shows the current information, the approval status and, after a rejection, the administrator’s note.
  3. The representative chooses to edit, send again, or request deletion.
  4. To edit, the representative changes fields and saves; the system validates them as in UC-ORG-01 and shows “Your organization profile is saved.”
  5. To request deletion, the representative gives the password and ticks the confirmation; the system records the request and shows “Deletion requested. PCC will complete it and email you.” The request appears in the administrator’s Users list.
- **Other flows.**
  - A1 (exception) Unauthorized access: standard not-allowed (another organization’s page).
  - A2 (exception) Invalid update: the fields to correct are marked and nothing is saved.
  - A3 (alternative) Deletion canceled: the profile stays unchanged. Before an administrator completes it, “Cancel deletion request” removes the mark.
  - A4 (alternative) Retention rule applies: when the administrator completes the request, the account is scrubbed in place (FR-30) and anonymous counts remain.
  - A5 (alternative) Sign-in email: the page says “To change your sign-in email, call PCC” and offers no field for it (UC-ADM-10).
  - A6 (alternative) Rejected profile: the representative corrects it and presses “Send again”; the status becomes *pending* and it returns to the approval queue.
  - A7 (failure) Save failure: standard failure.

#### UC-ORG-03 · Post PCC Connect Opportunity

Priority High · Actor: authorized representative · Type: external · \[TEAM DOC\] Catalog UC-ORG-03 (“Post PCC Connect Need”) · **Changed by** D3, D5, D6, D7, D12 · Requirements FR-03, FR-10 · Screens SC-O04

- **Goal and trigger.** Create an opportunity with the built-in form. The representative chooses “Post an opportunity”.
- **Preconditions.** The organization is approved and not deactivated; the representative is signed in.
- **Inputs and outputs.** Inputs are the FR-03 fields (title, role type, description, skills and credentials marked required or nice to have, commitment, date, times, repeat, city, ZIP code, street address and “Share address after connecting”, work mode, spots, minimum age, background check required, “Remove this opportunity on”). Outputs are the saved opportunity with its id and status *active*.
- **Postconditions.** The opportunity is saved and available for matching while active. PCC Connects who are newly eligible receive N4 in the app.
- **Main flow.**
  1. The representative opens “Post an opportunity”.
  2. The system shows the form with the pick-lists (FR-32), hints and the required fields marked.
  3. The representative enters and reviews the information.
  4. The representative presses “Post opportunity”.
  5. The system checks every field: contact-free text (BR-18), end after start, minimum age 18 or more, ZIP code in the ZIP list, spots 1 to 999, at most 20 skills.
  6. The system saves the opportunity as *active*, takes the cause areas from the organization’s profile, and shows “Your opportunity is published.” with links to view it and to review PCC Connects.
  7. The system finds the PCC Connects who now pass all gates and creates N4 for each (in-app only).
- **Other flows.**
  - A1 (exception) Organization not approved: the form is not offered. If the address is opened directly, the system refuses with “Your organization is waiting for PCC approval.” and publishes nothing (BR-02).
  - A2 (exception) Required information missing or invalid: the fields are marked and nothing is saved.
  - A3 (exception) A setting conflicts with the built-in rules (for example a minimum age under 18, a ZIP code not in the list, an end before the start): the system refuses it with a message that names the field.
  - A4 (failure) Save failure: standard failure; no N4 is created.
  - A5 (exception) Title or description contains an email address, phone number or link: refused with “Take out the email address, phone number or link. PCC Connects get your contact details after you connect.” (BR-18).
  - A6 (alternative) A remote opportunity: the ZIP code is optional and the distance check does not apply.
  - A7 (alternative) Copy as new (UC-ORG-06) opens this form already filled in.

#### UC-ORG-04 · Manage Opportunity Postings

Priority High · Actor: authorized representative · Type: external · \[TEAM DOC\] Catalog UC-ORG-04 (“Manage PCC Connect Postings”) · **Changed by** D10, D12 · Requirements FR-04, FR-29 · Screens SC-O01, O02, O04

- **Goal and trigger.** View, edit, pause, resume, mark filled, reopen, set the end date or delete an opportunity. The representative opens “Opportunities” and selects one. (The Catalog said “request deletion”; now the organization deletes with a confirmation.)
- **Preconditions.** The opportunity exists and belongs to the representative’s organization.
- **Inputs and outputs.** Inputs are the opportunity id, edits, a status action, the end date, or a deletion confirmation. Outputs are the updated opportunity and its status.
- **Postconditions.** The opportunity reflects the action. Paused, filled, expired and deleted opportunities leave matching at once (BR-09). Affected PCC Connects are told (N5).
- **Main flow.**
  1. The representative opens “Opportunities”.
  2. The system lists the organization’s opportunities with status, spots remaining, how many PCC Connects are interested, and any “no interest” banner (FR-29).
  3. The representative selects an opportunity and an action: Edit, Pause, Resume, Mark filled, Reopen, Copy as new or Delete.
  4. The representative supplies the changes or confirms the action.
  5. The system checks the action against the allowed status changes (FR-04) and validates any edit.
  6. The system saves, updates matching at once, and sends N5 when the date, time, place or work mode changed or the opportunity was paused or deleted.
  7. The system confirms the result on the page.
- **Other flows.**
  - A1 (exception) Invalid update: the issue is shown and nothing is saved.
  - A2 (exception) Unauthorized access: standard not-allowed for another organization’s opportunity.
  - A3 (alternative) Deletion canceled: the opportunity stays unchanged.
  - A4 (exception) Incompatible status action: “This opportunity is \<status>, so that action isn’t available.” and the status does not change.
  - A5 (alternative) The end date passes: the daily job sets the status *expired* (UC-SYS-01); matching already treats it as expired.
  - A6 (alternative) No spots remain: the page suggests “Mark filled”.
  - A7 (failure) Save failure: standard failure; no N5 is sent.

#### UC-ORG-05 · Review Matching PCC Connects

Priority High · Actor: authorized representative · Type: external · \[TEAM DOC\] Catalog UC-ORG-05 · **Changed by** D1, D3, D4b, D7 · Requirements FR-05, FR-12 · Screens SC-O03

- **Goal and trigger.** Review the eligible PCC Connects for an active opportunity and respond. The representative chooses “Review PCC Connects” on an opportunity.
- **Preconditions.** The organization is approved, the opportunity is active, and the representative is signed in.
- **Inputs and outputs.** Inputs are the opportunity id and a choice: express interest, accept and connect, or decline. Outputs are the list of eligible PCC Connects with score or “Score unavailable”, and the recorded response.
- **Postconditions.** The response is recorded. If the PCC Connect had already expressed interest, a connection exists (UC-CON-02); otherwise the interest stays pending and the PCC Connect is told (N2).
- **Main flow.**
  1. The representative opens an active opportunity and chooses “Review PCC Connects”.
  2. The system gets the eligible PCC Connects and their scores (UC-MAT-01, UC-MAT-02).
  3. The system shows the PCC Connect cards (Table C-1: first name, skills and credentials, causes, role types, availability, notes, commitment types, city, score and fit label) in the order of BR-20. A PCC Connect who has already expressed interest is marked.
  4. The representative reviews a PCC Connect and chooses *Express interest* (a suggested PCC Connect) or *Accept and connect* or *Decline* (a PCC Connect who has already expressed interest).
  5. The system checks eligibility and the opportunity status, records the response and checks the PCC Connect’s side.
  6. If the PCC Connect had expressed interest, UC-CON-02 runs; otherwise the interest stays pending and N2 goes to the PCC Connect.
- **Other flows.**
  - A1 (alternative) No eligible PCC Connects: “No PCC Connects match yet. We will tell you when one does.”
  - A2 (alternative) A PCC Connect is no longer eligible: the system leaves them out.
  - A3 (alternative) Score unavailable: the PCC Connect is labelled and listed after the scored PCC Connects.
  - A4 (exception) Opportunity not active: the page says so and accepts no new interest.
  - A5 (alternative) Interest not mutual: the interest is recorded as pending.
  - A6 (alternative) Decline: the PCC Connect disappears from the list and is not notified; their Connections page shows “Not selected this time” **\[PROPOSED\]**. A declined PCC Connect is not shown again for that opportunity (BR-16).
  - A7 (exception) Email not confirmed: “Confirm your email first.” and nothing is recorded **\[PROPOSED\]**.
  - A8 (failure) Save failure: standard failure; no notice is sent.

#### UC-ORG-06 · Copy an Opportunity as New

Priority Medium **\[PROPOSED\]** · Actor: authorized representative · Type: external · New · **Changed by** D12 (Prototype D “Repost”) · Requirements FR-28 · Screens SC-O02, O04

- **Goal and trigger.** Start a new opportunity from an earlier one, for example the next session of the same event. The representative chooses “Copy as new”.
- **Preconditions.** The opportunity belongs to the representative’s organization (any status, expired included) and the organization is approved.
- **Inputs and outputs.** The input is the source opportunity id. The output is a filled-in form with the date, times and end date blank.
- **Postconditions.** Nothing changes until the representative posts. The original is never changed.
- **Main flow.**
  1. The representative chooses “Copy as new” on an opportunity.
  2. The system opens the Post form with every field copied except the date, start time, end time and end date.
  3. The representative fills in the blank fields and may change the rest.
  4. The representative posts, and the flow continues at step 4 of UC-ORG-03.
- **Other flows.**
  - A1 (exception) Copying another organization’s opportunity: standard not-allowed.
  - A2 (alternative) The representative leaves without posting: nothing is saved.
  - A3 (exception) The organization is no longer approved: the form is not offered.

### D.4 PCC Connect use cases

#### UC-VOL-01 · Create PCC Connect Profile

Priority High · Actor: prospective PCC Connect · Type: external · \[TEAM DOC\] Catalog UC-VOL-01 · **Changed by** D5, D6, D7, D12 · Requirements FR-06, FR-10, FR-22, FR-39 · Screens SC-P08, P10, P11

- **Goal and trigger.** Register and build a profile for matching. The person chooses “Start sign-up” on the landing page (the Catalog’s “Register as a PCC Connect”).
- **Preconditions.** The person can reach the site, is 18 or older, and has no account with the same email.
- **Inputs and outputs.** Inputs are the six wizard steps of FR-06. Outputs are a PCC Connect account, a profile, a *ready* or *not yet ready* status, a confirmation email and the “Check your email” screen.
- **Postconditions.** A profile with causes, role types, at least one day, a city and a ZIP code is *ready* and is used for matching. Earlier steps stay saved if the person stops.
- **Main flow.**
  1. The person opens “Start sign-up” (SC-P08). The page says “About 10 minutes · Free · 18 and older”.
  2. Step 1, About you: first and last name, email, optional mobile phone, date of birth, city, ZIP code, password, and the box that agrees to the terms and privacy notice and says “I am 18 or older. I understand PCC does not screen or vet PCC Connects or organizations.”
  3. The system checks that the person is 18 or older today, creates the account, sends the confirmation link and saves step 1.
  4. Steps 2 to 5: causes; role types and the background-check willingness box; skills, credentials, languages and physical abilities with an optional note; days, time bands, commitment types, format, travel distance, season and an optional note. The system saves each step when it is accepted and shows the “Your preferences so far” panel.
  5. Step 6: the person reviews the answers and presses “Create my profile”.
  6. The system marks the profile *ready* when the minimum is present and shows “Check your email” (SC-P10). When the link is opened within 3 days the email is confirmed (SC-P11) and the person reaches Home (SC-V01) with first suggestions.
- **Other flows.**
  - A1 (exception) Under 18: “PCC Connect is open to people 18 and older right now. Please come back when you turn 18.” Nothing is stored, the date of birth included.
  - A2 (exception) Missing or invalid information: the step is blocked and each field shows a plain message.
  - A3 (exception) Duplicate account: refused with the message of AC-01.3; no second account.
  - A4 (exception) Terms not accepted: the account is not created.
  - A5 (failure) Save failure: standard failure; no success screen. Steps saved earlier remain.
  - A6 (alternative) The person leaves and returns: after signing in, the wizard continues at the first incomplete step (AC-06.7).
  - A7 (exception) A ZIP code that is not in the ZIP list: “We couldn’t find that ZIP code. Check it or call PCC.”
  - A8 (exception) Too many sign-ups from one IP address: refused as in AC-01.9.

#### UC-VOL-02 · Manage PCC Connect Profile

Priority Medium · Actor: PCC Connect · Type: external · \[TEAM DOC\] Catalog UC-VOL-02 · **Changed by** D1, D7, D11b · Requirements FR-07, FR-10, FR-30 · Screens SC-V06, V07, S02

- **Goal and trigger.** View, update or delete the account and preferences. The PCC Connect opens “Profile”.
- **Preconditions.** The profile exists and the PCC Connect is signed in.
- **Inputs and outputs.** Inputs are changed answers by section, a corrected date of birth, or a deletion request with the password and a ticked confirmation. Outputs are the shown or saved profile, or the deletion result.
- **Postconditions.** The profile shows valid changes and the next request for results uses them. A deleted account is scrubbed in place (FR-30).
- **Main flow.**
  1. The PCC Connect opens Profile (SC-V06) and sees every answer, including their own date of birth, which nobody else can see.
  2. The PCC Connect chooses “Edit” on one section (SC-V07) or “Delete my account” on the Account page.
  3. To edit, the PCC Connect changes the fields of that section and saves. The system validates them as in UC-VOL-01 and shows “Your profile is saved.”
  4. To delete, the system asks for the password and a ticked confirmation, scrubs the account in place, ends the session and shows a goodbye page.
- **Other flows.**
  - A1 (exception) Missing or invalid information: the errors are shown and nothing is saved.
  - A2 (exception) Unauthorized access: standard not-allowed.
  - A3 (alternative) Deletion canceled: the profile stays unchanged.
  - A4 (alternative) Retention rule applies: interest and connection records stay without any person attached, and organizations see “Former PCC Connect”.
  - A5 (exception) A corrected date of birth under 18: refused.
  - A6 (alternative) An answer that removes a day, a skill or a place may hide opportunities that no longer pass the gates; Hidden opportunities (UC-VOL-09) says why.
  - A7 (exception) Wrong password on deletion: refused and nothing changes.
  - A8 (failure) Save failure: standard failure.

#### UC-VOL-03 · Browse Personalized Opportunities

Priority High · Actor: PCC Connect · Type: external · \[TEAM DOC\] Catalog UC-VOL-03 · **Changed by** D4b, D5, D6, D12 · Requirements FR-08, FR-27 · Screens SC-V01, V02, V08

- **Goal and trigger.** Browse the eligible opportunities, best first. The PCC Connect chooses “Find opportunities”.
- **Preconditions.** The PCC Connect profile exists and opportunities are available for matching.
- **Inputs and outputs.** Inputs are the profile and the matching results. Outputs are the ranked cards and the “Score unavailable” cards.
- **Postconditions.** The PCC Connect can review the current eligible opportunities. Nothing is recorded by browsing.
- **Main flow.**
  1. The PCC Connect opens Discover (SC-V02), one card at a time.
  2. The system gets the active opportunities that pass gates G1 to G6 (UC-MAT-01).
  3. The system ranks the scored ones from the highest score (UC-MAT-02). Ties go to the earlier posting date, then the lower opportunity id (BR-20; the Catalog said “approval date”).
  4. Eligible opportunities without a score are labelled “Score unavailable” and follow the ranked ones.
  5. The system shows the first card (FR-08) with “Why we suggested this”, *Not for me*, *I’m interested* and the bookmark. A footer says “\<n> opportunities are hidden because they don’t meet a must-have requirement. See why” when n is above zero.
- **Other flows.**
  - A1 (alternative) No eligible opportunities: “No opportunities fit right now. We will tell you when one does.”
  - A2 (alternative) An opportunity becomes inactive: it leaves the recommendations at once.
  - A3 (alternative) Score unavailable: the card appears after the ranked ones with that label.
  - A4 (alternative) A gate cannot be decided: the pair is not shown and the page says “Finish your profile to see more opportunities.” with a link.
  - A5 (alternative) Opportunities the PCC Connect has already answered or is connected to never appear.
  - A6 (failure) The page cannot be built (for example a database error): the error page (SC-S04) appears and nothing is changed.

#### UC-VOL-04 · Respond to Opportunity

Priority High · Actor: PCC Connect · Type: external · \[TEAM DOC\] Catalog UC-VOL-04 · **Changed by** D4, D10 · Requirements FR-08, FR-12 · Screens SC-V02

- **Goal and trigger.** Express interest in, or decline, an eligible opportunity. The PCC Connect chooses *I’m interested* or *Not for me*.
- **Preconditions.** The PCC Connect is signed in with a confirmed email address, and the opportunity is active and eligible for this PCC Connect.
- **Inputs and outputs.** Inputs are the opportunity id and the choice. Outputs are the recorded response and a message: “Thanks. We’ll tell the organization.” or “Okay, we won’t show this one again.”
- **Postconditions.** The response is saved with the score at that moment. A mutual interest leads to a connection (UC-CON-02).
- **Main flow.**
  1. The PCC Connect reviews a card.
  2. The PCC Connect chooses *I’m interested* or *Not for me*.
  3. The system checks again that the opportunity is open and the pair passes G1 to G6.
  4. The system records the response.
  5. For interest, the system checks whether the organization has already expressed interest and, if so, runs UC-CON-02; otherwise the interest stays pending and the organization gets N1.
  6. The system confirms the response and moves to the next card.
- **Other flows.**
  - A1 (exception) Ineligible pair: the response is refused with “This opportunity is no longer available.” and nothing is recorded.
  - A2 (exception) Inactive opportunity: same refusal; no new interest is accepted.
  - A3 (alternative) Decline: recorded without a connection; the opportunity never returns to this PCC Connect (BR-16).
  - A4 (alternative) Interest not mutual: the interest stays pending.
  - A5 (alternative) Duplicate response: no second record is made.
  - A6 (exception) Email not confirmed: “Confirm your email first.” and nothing is recorded **\[PROPOSED\]**.
  - A7 (failure) Save failure: standard failure; no notice goes to the organization.

#### UC-VOL-05 · Save Opportunities for Later

Priority Medium · Actor: PCC Connect · Type: external · \[TEAM DOC\] Catalog UC-VOL-05 · **Changed by** D12 (Saved page) · Requirements FR-09 · Screens SC-V02, V03

- **Goal and trigger.** Keep an opportunity for later without expressing interest. The PCC Connect chooses the bookmark.
- **Preconditions.** The PCC Connect is signed in and is viewing an available opportunity.
- **Inputs and outputs.** Inputs are the PCC Connect id and the opportunity id. Outputs are the updated Saved list and a confirmation.
- **Postconditions.** The opportunity is saved with no interest and no connection; the organization is not told (BR-10).
- **Main flow.**
  1. The PCC Connect reviews an opportunity.
  2. The PCC Connect chooses the bookmark.
  3. The system records it and shows “Saved.”
  4. The PCC Connect opens Saved (SC-V03) and sees each item with its availability (*Open*, *Paused*, *Filled*, *Expired*, *Removed* or *No longer a match*) and, for open items, the current score.
- **Other flows.**
  - A1 (alternative) Already saved: no duplicate is made.
  - A2 (alternative) The opportunity became inactive: it is shown as unavailable.
  - A3 (alternative) Remove a saved opportunity: it leaves the list and can be saved again later.
  - A4 (failure) Saving or removing fails: standard failure; the list is unchanged.
  - A5 (alternative) From Saved, *I’m interested* works as in UC-VOL-04 and only for an open, eligible opportunity.

#### UC-VOL-06 · View Established Connections

Priority Medium · Actor: PCC Connect · Type: external · \[TEAM DOC\] Catalog UC-VOL-06 · **Changed by** D1, D7, D10 · Requirements FR-12, FR-14 · Screens SC-V04, V05

- **Goal and trigger.** Review pending interests and confirmed connections. The PCC Connect chooses “Connections”.
- **Preconditions.** The PCC Connect is signed in.
- **Inputs and outputs.** Inputs are the PCC Connect’s account and the interest and connection records. Outputs are the list and, for a confirmed connection, the organization’s contact details and the “What happens next” panel.
- **Postconditions.** Information is shown and no status changes.
- **Main flow.**
  1. The PCC Connect opens Connections (SC-V04).
  2. The system gets the PCC Connect’s pending interests, confirmed connections and “Not selected this time” entries.
  3. The system shows each organization and opportunity with its status.
  4. The PCC Connect selects a connection.
  5. The system checks that it is confirmed and belongs to this PCC Connect, then shows the contact details allowed by Table C-1 (SC-V05).
- **Other flows.**
  - A1 (alternative) No connections: an empty state says “No connections yet. Opportunities you are interested in will appear here.”
  - A2 (exception) Connection not confirmed: contact details stay hidden (BR-08).
  - A3 (exception) The connection is not this PCC Connect’s: standard not-allowed.
  - A4 (alternative) An ended connection (withdrawn, or the opportunity was deleted) is shown as ended, with no contact details.
  - A5 (alternative) The PCC Connect withdraws from here (UC-VOL-07).

#### UC-VOL-07 · Withdraw from an Opportunity

Priority High **\[PROPOSED\]** · Actor: PCC Connect · Type: external · New · \[CLIENT\] Oct 12 “withdraw from opportunities” · **Changed by** D10 · Requirements FR-13, FR-24 · Screens SC-V04, V05

- **Goal and trigger.** Take back an interest or end a connection. The PCC Connect chooses a Withdraw button on the Connections page.
- **Preconditions.** A pending interest or a confirmed connection that belongs to the PCC Connect.
- **Inputs and outputs.** The input is the choice and a confirmation. The outputs are the changed status, a freed spot and N6 to the organization.
- **Postconditions.** The interest is *withdrawn*; a confirmed connection is *ended*; contact details are hidden on both sides; reminders stop; the pair can never reconnect (BR-16).
- **Main flow.**
  1. The PCC Connect chooses “Withdraw my interest” (pending) or “Withdraw from this opportunity” (confirmed).
  2. The system shows a confirmation page that says the step is final.
  3. The PCC Connect confirms.
  4. In one transaction the system sets the interest *withdrawn* and, for a confirmed connection, the connection *ended*, which frees the spot and stops reminders.
  5. The system sends N6 to the organization (the PCC Connect’s first name and the opportunity title) and shows “You have withdrawn from \<title>.”
- **Other flows.**
  - A1 (alternative) The PCC Connect cancels on the confirmation page: nothing changes.
  - A2 (exception) It is not this PCC Connect’s record: standard not-allowed.
  - A3 (exception) Already withdrawn or ended: the page says so and nothing changes.
  - A4 (failure) Save failure: standard failure; the status is unchanged and no N6 is sent.

#### UC-VOL-08 · Understand Why an Opportunity Was Suggested

Priority Medium **\[PROPOSED\]** · Actor: PCC Connect · Type: external · New · **Changed by** D12 (Prototype D “Why we suggested this” and score bars) · Requirements FR-27 · Screens SC-V02

- **Goal and trigger.** See why a card was suggested and how its score was made. The PCC Connect reads “Why we suggested this” or opens “See how the match score is calculated”.
- **Preconditions.** A suggested card with a score is on screen.
- **Inputs and outputs.** Inputs are the six fit values and the weights. Outputs are up to three reasons, six bars, the weighted-average sentence and the fit label.
- **Postconditions.** Nothing is recorded.
- **Main flow.**
  1. The PCC Connect views a card.
  2. The system shows up to three reasons chosen from fixed sentence templates (Section E.6), strongest first.
  3. The PCC Connect opens the score disclosure.
  4. The system shows six bars with each fit (0 to 100) and weight, the sentence “Score = the weighted average of the six criteria PCC sets. No contact details are shared until you and the organization both agree.”, and the fit label.
- **Other flows.**
  - A1 (alternative) Fewer than three reasons are true: only the true ones are shown.
  - A2 (alternative) Score unavailable: the card says so and shows no bars.
  - A3 (exception) A reason would show protected data: it is never offered; the templates hold no personal data of others.

#### UC-VOL-09 · See Hidden Opportunities

Priority Medium **\[PROPOSED\]** · Actor: PCC Connect · Type: external · New · **Changed by** D5, D12 (Prototype D “Hidden opportunities / See why”) · Requirements FR-27 · Screens SC-V02, V08

- **Goal and trigger.** See which opportunities are hidden and why. The PCC Connect chooses “See why” in the footer of Discover.
- **Preconditions.** At least one active opportunity fails a must-pass check for this PCC Connect.
- **Inputs and outputs.** The input is the PCC Connect’s profile. The output is a list with title, organization and the plain reason for the first failed check (Section E.7).
- **Postconditions.** Nothing is recorded.
- **Main flow.**
  1. The PCC Connect chooses “See why”.
  2. The system lists the active opportunities that fail G1 to G4 or G6 for this PCC Connect. Opportunities that are only full, paused or already answered are not listed.
  3. Each entry gives the title, the organization and the reason in plain words.
  4. The PCC Connect may open Edit profile when the reason can be changed, for example by adding a day.
- **Other flows.**
  - A1 (alternative) Nothing is hidden: the footer is not shown.
  - A2 (alternative) A gate could not be decided because the profile lacks information: that opportunity is not listed and not counted, and the page says “Finish your profile to see more opportunities.” once, with a link (Section E.7).
  - A3 (exception) A reason would show another person’s protected data: it is never built.

### D.5 Matching use cases

#### UC-MAT-01 · Evaluate Eligibility

Priority High · Actor: matching system · Type: external · \[TEAM DOC\] Catalog UC-MAT-01 · **Changed by** D3, D5, D6 · Requirements FR-08, FR-10, FR-11 · Screens: none of its own (the results appear on SC-V02, SC-V08 and SC-O03)

- **Goal and trigger.** Apply the built-in gates G1 to G6 to a PCC Connect–opportunity pair. It runs when a PCC Connect opens Discover, when an organization opens Review PCC Connects, when new matches (N4) are worked out after an opportunity is posted or changed, and when a second response is re-checked (UC-CON-02). Matches are not stored, so a changed profile or opportunity is picked up on the next request. The Catalog’s trigger “eligibility rules change” does not arise in release 1 because PCC cannot change the gates (D3).
- **Preconditions.** The inputs of both sides can be read through the column-limited views, and the ZIP list is loaded for the place gate.
- **Inputs and outputs.** Inputs are the opportunity and the PCC Connect as the views expose them (AC-11.8). The output is one of three results: eligible, excluded (with the first failed gate), or undecidable.
- **Postconditions.** Eligible pairs go on to scoring. Excluded pairs get no score and are shown to nobody; the PCC Connect can read the reason under Hidden opportunities. Undecidable pairs stay hidden until the profile is complete.
- **Main flow.**
  1. The system reads the pair’s inputs from v\_match\_PCC Connects and v\_match\_opportunities.
  2. The system checks, in order, G1 age, G2 required credentials and skills, G3 background-check willingness, G4 availability (days, time bands, season), G5 open and new, and G6 place (Section E.2).
  3. If every gate that applies passes, the pair is eligible.
  4. Otherwise the pair is excluded and the first failed gate is kept as the reason.
- **Other flows.**
  - A1 (exception) A required credential or skill is not currently held: the pair is excluded (G2). The Catalog said “missing or expired”; there are no expiry dates (D5).
  - A2 (exception) A background check is required and the PCC Connect is not willing: the pair is excluded (G3).
  - A3 (exception) The age, availability, place or open-and-new gate fails: the pair is excluded (G1, G4, G6, G5).
  - A4 (alternative) Information needed by a gate is missing: the pair is not treated as eligible until the gate can be evaluated, and the PCC Connect is asked to finish the profile.
  - A5 (alternative) Allowed blanks do not make a gate undecidable: no skills counts as zero skill match, no time bands means any time, and an opportunity with no skills earns full marks.
  - A6 (failure) The data cannot be read (database error): no results are shown, the error page appears and nothing is stored.

#### UC-MAT-02 · Calculate and Rank Matches

Priority High · Actor: matching system · Type: external · \[TEAM DOC\] Catalog UC-MAT-02 · **Changed by** D3, D4a, D4b · Requirements FR-08, FR-11 · Screens: none of its own (SC-V02, SC-O03, SC-A07)

- **Goal and trigger.** Score the eligible pairs and prepare ranked lists. It runs when a PCC Connect or an organization asks for results. A change of weights takes effect on the next request.
- **Preconditions.** Eligible pairs exist and six weights are stored.
- **Inputs and outputs.** Inputs are the pair, the fit formulas S1 to S6 and the six weights. Outputs are scores in tenths, “Score unavailable” statuses and the ranked lists.
- **Postconditions.** Results are ready for PCC Connects and organizations. Only the score at the moment of a response is stored, with that response.
- **Main flow.**
  1. The system takes the eligible pairs from UC-MAT-01.
  2. For each pair it works out the six fits S1 to S6, each from 0 to 100 (Section E.3).
  3. It applies the weights: score = sum of (weight × fit) divided by the sum of the weights used, with exact arithmetic (Section E.4).
  4. It rounds half up to one decimal and keeps the result in whole tenths.
  5. It ranks the scored pairs as BR-20 says, and places the unscored ones after them.
  6. The Catalog’s steps “select factors from the active profile”, “apply the missing-value policy” and “record the profile version” are replaced by the fixed formulas, the allowed blanks of UC-MAT-01 A5 and no versions (D3, D5).
- **Other flows.**
  - A1 (alternative) No eligible pairs: the result is empty.
  - A2 (alternative) No weight is above zero, or the stored weights do not total 100: the pairs stay eligible, show “Score unavailable” and are not in the scored ranking (AC-11.5).
  - A3 (exception) An invalid scoring set cannot be saved (BR-19), so the last valid set stays in force; if stored data is found invalid anyway, A2 applies.
  - A4 (alternative) Equal scores are ordered by the tie rules of BR-20.
  - A5 (failure) One pair’s fit cannot be worked out because of impossible data: that pair shows “Score unavailable” and the other pairs are not affected.

### D.6 Connection and notification use cases

#### UC-CON-01 · Express Interest in a Potential Match

Priority High · Actor: PCC Connect or nonprofit organization · Type: external · \[TEAM DOC\] Catalog UC-CON-01 · **Changed by** D4, D10 · Requirements FR-05, FR-12, FR-13 · Screens SC-V02, O03

- **Goal and trigger.** Record interest in an eligible PCC Connect–opportunity pair. A PCC Connect chooses *I’m interested*; an organization chooses *Express interest*.
- **Preconditions.** The person is signed in with a confirmed email address, the opportunity is active, the organization is approved and the pair is eligible.
- **Inputs and outputs.** Inputs are the person, the opportunity, the PCC Connect and the interest. Outputs are the recorded response (with the score at that moment) and the updated interest status.
- **Postconditions.** The interest stays *pending* unless both parties have expressed interest in the same opportunity.
- **Main flow.**
  1. The person views an eligible match.
  2. The person expresses interest.
  3. The system checks eligibility, the opportunity status and the confirmed email.
  4. The system records the interest as *pending*.
  5. The system checks the other party’s response.
  6. If the other party had already expressed interest, UC-CON-02 runs. Otherwise the interest stays pending and the other side gets N1 (a PCC Connect’s interest, to the organization) or N2 (an organization’s interest, to the PCC Connect).
  7. The system confirms the action on screen.
- **Other flows.**
  - A1 (alternative) Duplicate interest: no second record is made.
  - A2 (exception) Ineligible pair or inactive opportunity: the action is refused with “This opportunity is no longer available.” (for an organization, “This PCC Connect is no longer available for this opportunity.”) and nothing is recorded.
  - A3 (alternative) No mutual interest: the interest remains pending.
  - A4 (failure) Save failure: standard failure; no notice is created.
  - A5 (exception) Email not confirmed: “Confirm your email first.” and nothing is recorded **\[PROPOSED\]**.
  - A6 (exception) The pair was declined or withdrawn earlier: the action is refused (BR-16).

#### UC-CON-02 · Establish Mutual-Interest Connection

Priority High · Actor: connection system · Type: external · \[TEAM DOC\] Catalog UC-CON-02 · **Changed by** D10 · Requirements FR-12 · Screens: none of its own (SC-V04, O06 show the result)

- **Goal and trigger.** Confirm a connection after both parties have expressed interest in the same eligible opportunity. The second party’s interest triggers it.
- **Preconditions.** Both interest records exist, the organization is approved, the opportunity is active, a spot remains and the PCC Connect is still eligible.
- **Inputs and outputs.** Inputs are both interest records, the opportunity and the current eligibility result. Outputs are the confirmed connection, its id and the right to see contact details (Table C-1).
- **Postconditions.** The connection is *confirmed* and both parties can see each other’s contact details.
- **Main flow.**
  1. The system receives the second response.
  2. In one database transaction it reads both interest records.
  3. It confirms they concern the same PCC Connect and the same opportunity.
  4. It checks the opportunity status, the organization’s approval, gates G1 to G6, that a spot remains, that neither side declined or withdrew, and that the person acting has a confirmed email.
  5. It creates the connection with status *confirmed* and marks the interest *accepted*.
  6. It opens the contact details to both parties and starts UC-CON-03 (N3).
- **Other flows.**
  - A1 (alternative) Only one party is interested: no connection is created.
  - A2 (exception) Eligibility changed: no connection is created until the pair is eligible again.
  - A3 (exception) The opportunity is unavailable: no connection is created and the person sees “This opportunity is no longer available.” or “All spots are taken.”
  - A4 (alternative) A connection already exists for this interest: no second one is made.
  - A5 (failure) The save fails: no connection exists and no contact details are released.
  - A6 (alternative) Two organizations race for the last spot: one connection is created and the other attempt is refused with “All spots are taken.”

#### UC-CON-03 · Notify Parties of Confirmed Connection

Priority High · Actor: notification system · Type: external · \[TEAM DOC\] Catalog UC-CON-03 · **Changed by** D1, D10 · Requirements FR-13 · Screens SC-S01

- **Goal and trigger.** Tell both parties that a connection is confirmed. A confirmed connection is recorded.
- **Preconditions.** The connection exists and the system knows each party’s account.
- **Inputs and outputs.** Inputs are the connection and the two accounts. Outputs are one in-app notice (N3) and one email for each party, with their delivery status.
- **Postconditions.** Both notices are available in the app, and the email attempts are recorded.
- **Main flow.**
  1. The system detects the confirmed connection.
  2. It identifies the two parties.
  3. It creates an in-app notice for each and submits an email for each. Both carry the next steps and no contact details (BR-14).
  4. It records the delivery status of each email.
- **Other flows.**
  - A1 (failure) Email delivery failure: the status is recorded as *failed*, the in-app notice stays, and `flask retry-emails` tries again up to three attempts in all.
  - A2 (alternative) Duplicate event: the unique key stops a second notice.
  - A3 (exception) Connection invalidated before the notice is made: the system does not report a false active connection.
  - A4 (alternative) The email address is not confirmed: the email status is *skipped* and the in-app notice stays.

#### UC-CON-04 · View Contact Details

Priority High · Actor: PCC Connect or organization representative who is a party to the connection · Type: external · \[TEAM DOC\] Catalog UC-CON-04 (“View Contact Details and Exchange Messages”) · **Changed by** D1 · Requirements FR-14 · Screens SC-V04, V05, O06

- **Goal and trigger.** View the other party’s contact details. The person opens a confirmed connection.
- **Preconditions.** A confirmed connection exists and the person is a party to it.
- **Inputs and outputs.** Inputs are the connection and the person. Outputs are the contact details that Table C-1 allows and the “What happens next” panel.
- **Postconditions.** The details are shown only to the two parties. Nothing is stored.
- **Main flow.**
  1. The person opens Connections.
  2. The system lists their connections.
  3. The person selects a confirmed connection.
  4. The system checks that the connection is confirmed and that the person is a party.
  5. The system shows the contact details allowed by Table C-1 and the next steps. The Catalog’s steps 6 and 7 (compose and save a message) are removed: the app has no messaging, and the parties contact each other by email or phone (D1; messaging is in Section M).
- **Other flows.**
  - A1 (exception) No confirmed connection, or the person is not a party: the details are withheld (403 for a stranger).
  - A2 (removed) The Catalog’s “invalid or empty message” flow goes with messaging.
  - A3 (exception) The connection has ended: the page says so and shows no contact details.
  - A4 (removed) The Catalog’s “message save fails” flow goes with messaging.
  - A5 (alternative) The organization’s street address is shown only if “Share address after connecting” was ticked.

#### UC-CON-05 · Notify of New Matches or Interest

Priority Medium · Actor: notification system · Type: external · \[TEAM DOC\] Catalog UC-CON-05 · **Changed by** D10 · Requirements FR-13, FR-25 · Screens SC-S01

- **Goal and trigger.** Tell people about a relevant new match or an expression of interest: N1 (a PCC Connect’s interest, to the organization), N2 (an organization’s interest, to the PCC Connect) and N4 (a new eligible match, to the PCC Connect).
- **Preconditions.** A valid event and an intended recipient account exist.
- **Inputs and outputs.** Inputs are the interest or match record and the recipient. Outputs are an in-app notice and, for N1 and N2 only, an email, with delivery status.
- **Postconditions.** The recipient can open the notice and the related opportunity or match.
- **Main flow.**
  1. The system detects the event.
  2. It identifies the recipient.
  3. It creates the in-app notice with its unique key.
  4. For N1 and N2 it submits the email. N4 has none.
  5. It records the status.
  6. The recipient opens the notice and lands on the related page.
- **Other flows.**
  - A1 (exception) The match is no longer eligible or the opportunity is inactive when the notice is opened: the page says “This opportunity is no longer available.” and does not present it as active.
  - A2 (failure) Email failure: recorded, and the in-app notice stays.
  - A3 (exception) Unauthorized access to someone else’s notice: standard not-allowed.
  - A4 (alternative) Duplicate event: one notice per person, opportunity and event.
  - A5 (alternative) An interest that completes a connection sends N3 (UC-CON-03) and not N1 or N2.

#### UC-CON-06 · Send Upcoming Commitment Reminders

Priority Medium · Actor: notification system · Type: temporal · \[TEAM DOC\] Catalog UC-CON-06 · **Changed by** D10 · Requirements FR-13, FR-15, FR-26, FR-37 · Screens SC-S01, S02

- **Goal and trigger.** Remind both parties of an upcoming commitment. The hourly job, from 8:00 am Eastern, finds occurrences that start the next calendar day.
- **Preconditions.** A confirmed connection has an upcoming occurrence (a one-off date or a weekly repeat).
- **Inputs and outputs.** Inputs are the occurrence dates and times, the connection, both parties and the “Email me reminders” settings. Outputs are N7 notices (always in-app, by email unless switched off) and a job\_runs row.
- **Postconditions.** One reminder per occurrence per person exists, and the run is recorded.
- **Main flow.**
  1. At or after 8:00 am Eastern the system checks whether today’s run has finished; if so it stops.
  2. It finds the occurrences that start on the next calendar day.
  3. It reads the two parties of each confirmed connection.
  4. It creates the in-app reminder for each and the email for each person who has not turned reminder emails off.
  5. It records the status of each notice and of the run.
- **Other flows.**
  - A1 (alternative) A commitment is canceled (the opportunity is paused, deleted or removed, the connection has ended, or the PCC Connect withdrew): no reminder is made.
  - A2 (alternative) A commitment is rescheduled: the updated date is used.
  - A3 (alternative) The person switched “Email me reminders” off: only the in-app reminder is made (the Catalog said none; D10 changes this).
  - A4 (alternative) A date is missing: no date-specific reminder is made.
  - A5 (failure) A notice or email fails: the failure is recorded and `flask retry-emails` tries again.
  - A6 (alternative) The job runs twice in a day, or the host was down and the job runs late: the second run adds nothing, and a late run sends the missed reminders the same day after 8:00 am.

#### UC-CON-07 · Remind Organization of Ending Opportunity

Priority Medium **\[PROPOSED\]** · Actor: notification system · Type: temporal · New · \[CLIENT\] Sep 19 “the system must prompt, expire, and remind” · **Changed by** D12 · Requirements FR-13, FR-29, FR-37 · Screens SC-O01, O02, S01

- **Goal and trigger.** Warn an organization when an opportunity is about to end and when nobody has answered it. The daily job finds an active opportunity whose end date is three days away, or one with no PCC Connect interest for the “no interest” number of days (10).
- **Preconditions.** The opportunity is active and belongs to an approved organization.
- **Inputs and outputs.** Inputs are the end date, the number of interests and the posting date. Outputs are N9 and the “no interest” banner.
- **Postconditions.** N9 exists once per opportunity and end date. The banner shows while the condition holds.
- **Main flow.**
  1. The job finds active opportunities whose end date is three days away and that have no N9 for that end date.
  2. It creates N9 in the app and sends the email unless the representative switched reminder emails off.
  3. The Home and Opportunities pages show, for an active opportunity with no PCC Connect interest after 10 days, “\<Title> has had no interest in \<n> days. Try changing the time or description, or call PCC and we’ll help you recruit.”
  4. The representative may change the end date (UC-ORG-04), which allows a new N9 on the new third-to-last day.
- **Other flows.**
  - A1 (alternative) The opportunity is paused, filled, expired or deleted: no N9 and no banner.
  - A2 (failure) The email fails: it is recorded and retried, and the in-app notice stays.
  - A3 (alternative) The job runs twice: no second N9.
  - A4 (alternative) The first PCC Connect interest arrives: the banner disappears.

### D.7 Account use cases

The Catalog has no sign-in or account use cases, but nothing else can work without them and the built slice 1 already contains them. They are added here (Dr. Drake’s rule). All five are **\[PROPOSED\]** priorities.

#### UC-ACC-01 · Sign In

Priority High · Actor: any registered person · Type: external · New (built in slice 1) · Requirements FR-22 · Screens SC-P04, P05, P10, P12, S04

- **Goal and trigger.** Reach one’s own pages. The person chooses “Sign in”.
- **Preconditions.** The account exists, is active and is not deleted.
- **Inputs and outputs.** Inputs are the email and password (and a code when a second step applies). The output is a session of 12 hours and the person’s own home page: Home for a PCC Connect (SC-V01) or an administrator (SC-A01), Home for an approved organization (SC-O01), or “Waiting for PCC approval” (SC-P12) for a pending or rejected one.
- **Postconditions.** The session lasts 12 hours or until the person signs out. Failed attempts have been counted.
- **Main flow.**
  1. The person opens Sign in (SC-P04) and enters email and password.
  2. The system checks the throttle (5 failures for one account, or 40 from one IP address, in 15 minutes).
  3. The system checks the credentials and that the account is active.
  4. If a second step applies (an organization that turned it on, or any administrator), UC-ACC-03 runs.
  5. Otherwise the system starts the session and sends the person to the page they asked for (only a page on this site) or to their own home page.
- **Other flows.**
  - A1 (exception) Wrong email or wrong password: the same message for both, “That email and password don’t match. Check them and try again.”
  - A2 (exception) Too many attempts: “Too many sign-in attempts. Please wait 15 minutes, or reset your password.” even when the password is right.
  - A3 (exception) Deactivated or deleted account: the same message as A1.
  - A4 (alternative) Email not yet confirmed: sign-in works, a banner offers a new link, and expressing interest is blocked until confirmation (FR-22) **\[PROPOSED\]**.
  - A5 (alternative) Organization pending or rejected: the person sees SC-P12 with the status and any note and cannot publish.
  - A6 (exception) A “next” address that leaves the site is ignored.
  - A7 (alternative) An administrator who has not set up the second step is sent to the set-up page and nothing else (UC-ACC-03).
  - A8 (alternative) Sign out: the session ends at once.
  - A9 (failure) The database cannot be reached: the error page appears and no session starts.

#### UC-ACC-02 · Confirm Email, Reset or Change Password

Priority High · Actor: any registered person · Type: external · New (built in slice 1) · Requirements FR-22 · Screens SC-P06, P07, P10, P11, S02

- **Goal and trigger.** (a) Confirm an email address from the emailed link. (b) Set a new password after forgetting it. (c) Change a password the person knows.
- **Preconditions.** (a) A link was sent at sign-up. (b) The person knows the account’s email address. (c) The person is signed in.
- **Inputs and outputs.** Inputs are the link, the email, the current and the new password. Outputs are a confirmed email, a new password, and the end of all other sessions.
- **Postconditions.** A used or expired link never works again. After a reset or a change, old sessions no longer work.
- **Main flow (a, confirm email).**
  1. The person opens the link from the email, valid for 3 days.
  2. The system marks the email confirmed and shows “Email confirmed” (SC-P11).
- **Main flow (b, reset).**
  1. The person chooses “Forgot password” (SC-P06) and enters the email.
  2. The system always shows the same reply: “If that email has an account, we have sent a link. It can take a few minutes. If nothing arrives, call PCC at \<phone>.” When the account exists and is active it sends a link valid for 1 hour and usable once.
  3. The person opens the link (SC-P07) and enters a new password twice, following the password rules (AC-22.6).
  4. The system saves the password, marks the link used, ends all sessions and shows Sign in with “Your password is changed. Sign in with the new password.”
- **Main flow (c, change).**
  1. In Account settings (SC-S02) the person enters the current password and the new password.
  2. The system checks the current password (5 tries in 15 minutes), saves the new one and ends all other sessions.
- **Other flows.**
  - A1 (exception) A link is expired or already used: SC-P11 says so and offers a new link (confirmation: once a minute; reset: ask again).
  - A2 (exception) Reset for an email with no account: the same reply as for a real account; nothing is sent.
  - A3 (exception) Too many reset requests (3 an hour for one account, 20 an hour from one IP address): “Too many requests. Please try again later.”
  - A4 (exception) A new password that breaks the rules: the message says what to change; nothing is saved.
  - A5 (exception) Wrong current password on a change: refused and nothing changes.
  - A6 (exception) A second resend of the confirmation link within a minute: “Please wait a minute before asking for another.”
  - A7 (failure) The email cannot be sent: for a confirmation resend the page says “We couldn’t send the email right now. Please try again in a few minutes, or call PCC.”; for a reset the reply stays the same so it never reveals whether an account exists; the failure is recorded.

#### UC-ACC-03 · Sign In with a Second Step

Priority High · Actor: organization representative, PCC administrator · Type: external · New (built in slice 1) · \[CLIENT\] Oct 12 “MFA required for admins, optional for organizations, not required for PCC Connects” · Requirements FR-23 · Screens SC-P05, S03, S02

- **Goal and trigger.** Add a six-digit code from an authenticator app after the password. It follows a correct password for an account that has the second step, and it is the set-up page for an administrator who has none yet.
- **Preconditions.** A correct password has been given. PCC Connects never reach this use case.
- **Inputs and outputs.** Inputs are the code (or a backup code). Outputs are a session, or at set-up a secret, eight backup codes shown once, and two-step turned on.
- **Postconditions.** The session starts only after a valid code.
- **Main flow (sign in).**
  1. The system shows the code page (SC-P05).
  2. The person enters the current six-digit code, or a backup code.
  3. The system checks the code (30-second steps, one step either side, never the same code twice) and the try limit (6 in 15 minutes).
  4. The system starts the session.
- **Main flow (set-up, SC-S03).**
  1. The person opens set-up. An administrator is sent there at the first sign-in and can reach nothing else until it is done.
  2. The system shows the secret and a QR code, and asks for the first code.
  3. The system checks the code, turns two-step on, and shows eight backup codes once.
  4. The person confirms the codes are saved.
- **Other flows.**
  - A1 (exception) A wrong or reused code: “That code didn’t work. Check the time on your phone and try again.”
  - A2 (exception) Six wrong codes in 15 minutes: the step is locked for 15 minutes, even for a right code.
  - A3 (alternative) A backup code works once.
  - A4 (alternative) Lost phone and codes: another administrator resets the person’s second step (UC-ADM-09); if there is only one administrator, the server command `flask reset-mfa --email <address>` does it (Section L). The person sets it up again at the next sign-in.
  - A5 (alternative) An organization turns the second step on or off in Account settings; turning it off needs the password. An administrator cannot turn it off.
  - A6 (exception) A PCC Connect opens a second-step page: “not found”.
  - A7 (failure) The secret cannot be saved: set-up is not completed and the second step stays off.

#### UC-ACC-04 · Manage Account Settings

Priority Medium · Actor: any registered person · Type: external · New · **Changed by** D10, D12 · Requirements FR-26 · Screens SC-S02

- **Goal and trigger.** Keep the account’s own settings. The person chooses “Account”.
- **Preconditions.** The person is signed in.
- **Inputs and outputs.** Inputs are name (and phone for PCC Connects), a new password, the “Email me reminders” box, two-step choices, and deletion choices. Outputs are saved settings.
- **Postconditions.** The settings apply at once.
- **Main flow.**
  1. The person opens Account (SC-S02).
  2. The system shows details, change password, “Email me reminders” (ticked at the start), two-step sign-in (organizations and administrators), and “Delete my account” or “Request deletion”.
  3. The person changes one item and saves.
  4. The system validates it and shows “Your details are saved.”
- **Other flows.**
  - A1 (exception) Invalid details: nothing is saved and the fields are marked.
  - A2 (alternative) Sign-in email: the page says “To change your sign-in email, call PCC.” and has no field for it.
  - A3 (alternative) Deletion: handled by UC-VOL-02 (PCC Connects) and UC-ORG-02 (organizations).
  - A4 (failure) Save failure: standard failure.

#### UC-ACC-05 · View Notifications

Priority Medium · Actor: any registered person · Type: external · New · **Changed by** D10, D12 · Requirements FR-25 · Screens SC-S01

- **Goal and trigger.** Read one’s own notices. The person chooses the bell with its unread count.
- **Preconditions.** The person is signed in.
- **Inputs and outputs.** The input is the person’s account. The outputs are the list and the related page.
- **Postconditions.** An opened notice is marked read.
- **Main flow.**
  1. The person opens Notifications (SC-S01).
  2. The system shows their notices, newest first, 20 to a page, with unread ones marked.
  3. The person opens one; the system marks it read and goes to the related opportunity or connection.
  4. “Mark all as read” sets the unread count to zero.
- **Other flows.**
  - A1 (alternative) No notices: “You have no notifications.”
  - A2 (alternative) The related item is no longer available: the page says so.
  - A3 (exception) Someone else’s notice: standard not-allowed.
  - A4 (alternative) Notices older than 12 months are gone (FR-38).
  - A5 (failure) Marking read fails: the page still opens and the mark is made on the next visit.

### D.8 Administrator use cases

There is one administrator level (D11a). Every administrator page needs a signed-in administrator who has completed two-step sign-in; anyone else gets “You don’t have access to that page.” (403). Each action that changes data is written to the activity log with ids and roles only (FR-33).

#### UC-ADM-01 · Verify and Approve Organizations

Priority High · Actor: PCC administrator · Type: external · \[TEAM DOC\] Catalog UC-ADM-01 · **Changed by** D12 (“Ask for more information”) · Requirements FR-13, FR-16 · Screens SC-A01, A02, A03

- **Goal and trigger.** Review, approve, reject or ask for more information about a registration. The administrator opens an organization from the queue (Home shows how many are waiting).
- **Preconditions.** The administrator is signed in; the organization is *pending*.
- **Inputs and outputs.** Inputs are the profile, the verification text and the decision with its note. Outputs are the new status, the recorded decision and N8 to the organization.
- **Postconditions.** An approved organization can publish opportunities; a rejected one can correct its profile and send it again.
- **Main flow.**
  1. The administrator opens Approvals (SC-A02).
  2. The system lists the *pending* organizations, oldest first.
  3. The administrator opens one (SC-A03) and reviews the mission, the “How can PCC verify you?” text, the website and the contact details. Any call to the organization happens outside the system.
  4. The administrator chooses Approve (note optional), Reject (note required) or Ask for more information (note required).
  5. The system saves the decision with the administrator and the time, writes the activity log and sends N8.
  6. For an approval, the system enables opportunity publication.
- **Other flows.**
  - A1 (alternative) Incomplete profile: the administrator asks for more information; the status stays *pending*, the queue shows “Waiting for the organization”, and after the organization corrects its profile the item shows “Information received”. (The Catalog said “decision is deferred”.)
  - A2 (alternative) Verification unsuccessful: the administrator rejects with a note.
  - A3 (exception) Already reviewed (for example by another administrator): the page shows the current status and changes nothing.
  - A4 (failure) Save failure: no confirmation, the status is unchanged and no N8 is sent.
  - A5 (exception) A reject or ask-for-information without a note is refused.

#### UC-ADM-02 · Configure Matching Fields — FUTURE

Priority High (Catalog) · Actor: authorized PCC administrator · Type: external · \[TEAM DOC\] Catalog UC-ADM-02 · **Changed by** D3: **moved to Section M, not in release 1** · Screens: none

- **Why it moved.** The fields and their required status are built in. PCC changes only the values of the pick-lists, and that is UC-ADM-12. The client asked only for “weights that PCC can adjust” (Sep 19). This is the Change Log entry to confirm with Nichole.
- **Kept for the future.** Define and publish matching field definitions and permitted values as a versioned schema. Main flow: review the schema, change definitions or values, the system validates, the administrator approves and publishes, the system records approver and version. Other flows: A1 invalid schema blocks publication and lists the errors; A2 an unauthorized administrator is denied; A3 canceled changes leave the current schema active.

#### UC-ADM-03 · Configure Eligibility Rules — FUTURE

Priority High (Catalog) · Actor: authorized PCC administrator · Type: external · \[TEAM DOC\] Catalog UC-ADM-03 · **Changed by** D3, D5: **moved to Section M, not in release 1** · Screens: none

- **Why it moved.** The six gates G1 to G6 are built in (Section E.2). The app has no screen that defines, version or publishes rules. The matching view is computed on request, so no re-evaluation job is needed.
- **Kept for the future.** Define, approve, version and publish mandatory eligibility rules with thresholds, applicability and effective dates; the system then re-evaluates affected active opportunities. Other flows: A1 invalid rules block publication; A2 an unauthorized administrator is denied; A3 a canceled publication leaves the current rules active.

#### UC-ADM-04 · Adjust Scoring Weights

Priority High · Actor: authorized PCC administrator · Type: external · \[TEAM DOC\] Catalog UC-ADM-04 (“Configure Scoring Profile”) · **Changed by** D3, D4a · Requirements FR-17; BR-19 · Screens SC-A07

- **Goal and trigger.** Change how much each of the six criteria counts. The administrator opens “Matching weights”.
- **Preconditions.** The administrator is signed in.
- **Inputs and outputs.** Inputs are six whole numbers from 0 to 100. Outputs are the saved set (or validation feedback) and one activity-log entry.
- **Postconditions.** The next request for results uses the new weights. The log shows who, when and old → new values. There are no saved versions and no approve-and-publish step (D3).
- **Main flow.**
  1. The administrator opens Matching weights (SC-A07). It shows the six weights, the live total (“Total 100 / 100”) and the note “Always excluded, regardless of weights: …”.
  2. The administrator changes one or more weights.
  3. The screen updates the total as numbers change; Save is enabled only at exactly 100, and the server checks again.
  4. The administrator saves.
  5. The system validates (six whole numbers from 0 to 100, total exactly 100), stores them and writes the log entry.
  6. The system shows “Weights saved. They apply from the next results.”
- **Other flows.**
  - A1 (exception) The weights do not total 100: the whole save is rejected with “The weights must add up to 100. They add up to \<n>.” and the last valid set stays. (This replaces the Catalog’s “no positive raw weight”.)
  - A2 (exception) Any other invalid value (blank, negative, above 100, not a whole number): the whole save is rejected and the field is marked.
  - A3 (exception) Unauthorized user: 403.
  - A4 (alternative) Changes canceled: nothing changes.
  - A5 (alternative) A weight of 0 turns that criterion off; the score is then worked out from the others.
  - A6 (failure) Save failure: standard failure; the old set stays.

#### UC-ADM-05 · Moderate Profiles and Content

Priority High · Actor: PCC administrator (the Catalog’s “with moderation privileges” is one level now) · Type: external · \[TEAM DOC\] Catalog UC-ADM-05 · **Changed by** D11a, D12 · Requirements FR-13, FR-18 · Screens SC-A10

- **Goal and trigger.** Review and moderate organization profiles, PCC Connect profiles and opportunities. The administrator notices something that needs review (people cannot report content in release 1) and opens Moderation.
- **Preconditions.** The administrator is signed in; the content exists.
- **Inputs and outputs.** Inputs are the record, a typed reason (up to 500 characters), the action (Remove, Restore, Correct) and a confirmation. Outputs are the changed record, a moderation-history record, an activity-log entry and N10 to the owner.
- **Postconditions.** Removed content is excluded from matching and from every other user’s view; the owner can still sign in and sees why.
- **Main flow.**
  1. The administrator opens Moderation (SC-A10).
  2. The administrator searches by organization name, PCC Connect name or email, or opportunity title; the system lists the matches.
  3. The administrator opens one and reviews it. A date of birth and a background-check answer are never shown.
  4. The administrator chooses Remove, Restore or Correct, types the reason and confirms.
  5. The system changes the item, records the action and sends N10 (in-app and email) with the reason.
- **Other flows.**
  - A1 (alternative) No violation found: the content stays unchanged.
  - A2 (alternative) Action canceled: the original stays.
  - A3 (exception) Content already removed: the page shows the current status.
  - A4 (exception) Unauthorized action: 403.
  - A5 (failure) Save failure: the last saved state stays and no notice is sent.
  - A6 (exception) The reason is missing: refused.

#### UC-ADM-06 · Identify Unfilled or Low-Interest Opportunities

Priority Medium · Actor: PCC administrator · Type: external · \[TEAM DOC\] Catalog UC-ADM-06 (“… PCC Connect Needs”) · **Changed by** D3 (setting), D12 (wording) · Requirements FR-19 · Screens SC-A04

- **Goal and trigger.** Find active opportunities that nobody has answered, so PCC can help recruit. The administrator opens “Needs attention”.
- **Preconditions.** The administrator is signed in; opportunity and interest records exist.
- **Inputs and outputs.** Inputs are the active opportunities, their interests and posting dates. The output is a list with organization, title, posting date, days open, interest count, role type and the contact person.
- **Postconditions.** The administrator can follow up by phone or email outside the system.
- **Main flow.**
  1. The administrator opens Needs attention (SC-A04).
  2. The system gets the active opportunities and their interest counts.
  3. It lists those posted at least 10 days ago with no PCC Connect interest (the same number as the organization banner).
  4. It shows the details and the “Contact organization” detail.
  5. The administrator reviews the list.
- **Other flows.**
  - A1 (alternative) Nothing to list: “Every active opportunity has had interest.”
  - A2 (alternative) Filled, expired, paused and deleted opportunities are left out.
  - A3 (alternative) A record without a posting date is flagged “Check this record”.

#### UC-ADM-07 · Generate System Reports

Priority Medium · Actor: PCC administrator · Type: external · \[TEAM DOC\] Catalog UC-ADM-07 · **Changed by** D8, D12 · Requirements FR-20 · Screens SC-A05

- **Goal and trigger.** Produce counts and summaries on organizations, PCC Connects, opportunities, connections and filled roles. The administrator opens Reports.
- **Preconditions.** The administrator is signed in; records exist.
- **Inputs and outputs.** Inputs are the report type and a period. The output is the report on screen with the measures defined in FR-20.
- **Postconditions.** The report is available for review; nothing is stored. PCC Connect hours are not reported in release 1 (D8).
- **Main flow.**
  1. The administrator opens Reports (SC-A05).
  2. The system lists the report types and offers a period.
  3. The administrator selects a report and a period.
  4. The system reads the records and works out the measures exactly as FR-20 defines them.
  5. The system shows the report.
- **Other flows.**
  - A1 (alternative) No data: an empty report with a message.
  - A2 (exception) Invalid period (end before start): “Choose a start date that is not after the end date.”
  - A3 (failure) Reading or calculation fails: the page reports the failure and never shows incomplete results as complete.

#### UC-ADM-08 · Export PCC Connect and Connection Data

Priority Medium · Actor: PCC administrator · Type: external · \[TEAM DOC\] Catalog UC-ADM-08 · **Changed by** D1, D4, D11b · Requirements FR-21 · Screens SC-A06

- **Goal and trigger.** Export permitted PCC Connect or connection data as a CSV file for PCC reporting and communication. The administrator opens Export.
- **Preconditions.** The administrator is signed in; the requested export is permitted.
- **Inputs and outputs.** Inputs are the category (PCC Connects or connections) and filters. Outputs are the CSV file and one activity-log entry.
- **Postconditions.** An authorized export is made and recorded (who, when, category, filters, row count, never the data).
- **Main flow.**
  1. The administrator opens Export (SC-A06).
  2. The system lists the categories.
  3. The administrator selects one and sets filters.
  4. The system checks authorization and the permitted columns.
  5. The system shows a confirmation page with the columns, the row count and a reminder that the file holds personal data.
  6. The administrator confirms and the system builds the CSV (UTF-8, header row, cells starting with = + - @ made safe).
  7. The administrator downloads it and the system records the export.
- **Other flows.**
  - A1 (exception) Unauthorized export: 403.
  - A2 (exception) A restricted column is requested (for example by editing the address): refused.
  - A3 (alternative) No matching records: “No records match.” and no file.
  - A4 (failure) Invalid selection or a file that cannot be built: the page asks for a correction or reports the failure and offers no partial file.

#### UC-ADM-09 · Manage Users

Priority High \[PROPOSED\] · Actor: PCC administrator · Type: external · \[TEAM D11a\] new use case, not in the Catalog · **Changed by** D2, D11a · Requirements FR-31, FR-30 · Screens SC-A08, A09, A15

- **Goal and trigger.** Find any account, see its status, deactivate or reactivate it, reset a person’s two-step sign-in, or invite another administrator. The administrator opens Users.
- **Preconditions.** The administrator is signed in and has finished two-step sign-in. The account being acted on belongs to someone else.
- **Inputs and outputs.** Inputs are search text, filters (role; active, deactivated, deletion requested, no sign-in for 24 months), the chosen action, and for an invitation a first name, last name and email address. Outputs are the user list (name, email, role, status, created date, last sign-in), the changed account, an invitation email and an activity-log entry. No page shows a password, a two-step secret, a date of birth or a background-check answer.
- **Postconditions.** A deactivated account cannot sign in, leaves matching and keeps all its data; reactivating restores it. After a two-step reset the person’s sessions end and they set it up again at the next sign-in (AC-23.7). An invited administrator exists only after accepting the invitation. Each action is logged with ids and roles only.
- **Main flow.**
  1. The administrator opens Users (SC-A08). The system lists accounts, newest first.
  2. The administrator searches by name or email and filters by role and status.
  3. The administrator opens an account (SC-A09). It shows the same fields, whether two-step is on, and for an organization its approval status and any deletion request.
  4. The administrator chooses Deactivate, Reactivate or Reset two-step sign-in and confirms.
  5. The system applies the change, ends the person’s sessions where the action calls for it, writes the log entry and shows what changed, for example “Two-step sign-in was reset for \<name>.”
  6. To add an administrator, the administrator opens Invite an administrator (SC-A15) and enters first name, last name and email. The system emails a link that is valid for 1 hour. The invited person sets a password and two-step sign-in (UC-ACC-02, UC-ACC-03).
- **Other flows.**
  - A1 (exception) Own account: Deactivate and Reset two-step are not offered, and a forced request is refused with “You can’t do that to your own account.” (AC-23.8, AC-30.7).
  - A2 (alternative) No match: “No users match.”
  - A3 (exception) The email address already has an account: the invitation is refused with “That email already has an account.”
  - A4 (exception) The invitation link is used twice or after 1 hour: the person sees the link-problem page (SC-P11), and an administrator can send a new invitation.
  - A5 (alternative) Only one administrator is active: Home shows “Only one administrator is active. Add another so you are never locked out.”
  - A6 (exception) A non-administrator opens any of these pages: 403.
  - A7 (failure) The change cannot be saved: the standard failure message; nothing is changed. If the invitation email cannot be sent, the administrator sees “We couldn’t send that email. Nothing was changed.” and no invitation is left active.

#### UC-ADM-10 · Change a Sign-In Email

Priority High \[PROPOSED\] · Actor: PCC administrator · Type: external · \[TEAM D11a\] new use case · **Changed by** D2, D11a · Requirements FR-31 · Screens SC-A09

- **Goal and trigger.** Give a person a new sign-in email after PCC has checked who is asking. Typical cases are an organization with a new contact person and someone who lost access to the old mailbox. The administrator opens the account and chooses Change sign-in email.
- **Preconditions.** The administrator is signed in. The account is someone else’s. The administrator has already checked, outside the system, that the right person is asking; for an organization, by phoning the number on its approved profile.
- **Inputs and outputs.** Inputs are the new email address and a required note on how identity was checked (up to 500 characters, with no email address or phone number in it). Outputs are a confirmation email to the new address and, once it is confirmed, the changed sign-in email, a notice to the old address, ended sessions and activity-log entries.
- **Postconditions.** Until the link is opened the old email still signs in. After it is opened only the new email signs in. The log shows the request and the change with the note and neither address (AC-31.6).
- **Main flow.**
  1. The administrator opens the account (SC-A09) and chooses Change sign-in email.
  2. The administrator enters the new address and the note.
  3. The system checks that the address is valid and unused and that the note is present. It saves the new address as pending, emails a confirmation link to it and logs the request. Nothing else changes.
  4. The person opens the link within 3 days.
  5. The system changes the sign-in email, ends all of the account’s sessions, emails a notice to the old address and logs the change.
  6. The person signs in with the new address (UC-ACC-01).
- **Other flows.**
  - A1 (exception) No note: refused with “Tell us how you checked who is asking.”
  - A2 (exception) The new address already belongs to another account, or is pending for one: “That email is already in use.”
  - A3 (alternative) The link is not opened within 3 days: it lapses, nothing changes and the old email keeps working. A second request replaces the first, and the earlier link stops working.
  - A4 (exception) The link is opened after it lapsed or a second time: the link-problem page (SC-P11).
  - A5 (exception) Own account: refused with “You can’t do that to your own account.” Another administrator makes the change.
  - A6 (exception) A non-administrator: 403.
  - A7 (failure) The change cannot be saved at step 3 or step 5: nothing changes, and at step 5 the link stays usable until it lapses. If the confirmation email cannot be sent, the administrator sees “We couldn’t send that email. Nothing was changed.” and no pending address is kept.

#### UC-ADM-11 · Complete a Deletion Request

Priority High \[PROPOSED\] · Actor: PCC administrator · Type: external · \[TEAM D11b\] new use case · **Changed by** D11b · Requirements FR-30, FR-31 · Screens SC-A08, A09

- **Goal and trigger.** Permanently erase a person’s details at their request while keeping anonymous history. An organization has pressed Request deletion (the Users list shows “Deletion requested”), or a PCC Connect has asked PCC to delete the account for them.
- **Preconditions.** The administrator is signed in. The person has asked, and the administrator has checked outside the system that it was really them. The account is not the administrator’s own and is not an administrator account.
- **Inputs and outputs.** Inputs are the account, a required note saying how the person asked (up to 500 characters; no names, email addresses or phone numbers) and a ticked confirmation that this cannot be undone. Outputs are the scrubbed account (the erase list in FR-30), notices to the other side without names, and an activity-log entry.
- **Postconditions.** No personal field from the erase list remains anywhere in the database (AC-30.1). Interest, connection and opportunity rows remain with no person attached, and report totals do not change (AC-30.2). The person cannot sign in, and the original email can register again as a new account (AC-30.3). The other side sees “Former PCC Connect” or “Former organization”.
- **Main flow.**
  1. The administrator opens Users, filters by “Deletion requested” (or searches for the account) and opens it (SC-A09).
  2. The administrator checks that the request is genuine.
  3. The administrator chooses Delete account permanently, types the note, ticks the confirmation and confirms.
  4. In one database transaction the system erases the personal details, replaces the email with `deleted-<id>@deleted.invalid`, makes the password unusable, removes two-step secrets and backup codes, ends sessions and records the deleted date. For a PCC Connect, pending interests become *withdrawn* and confirmed connections *ended*. For an organization, all its opportunities are deleted (hidden; descriptions and street addresses cleared; titles and dates kept for counts).
  5. The system sends N6 (PCC Connect) or N5 (organization) to the people affected, without any name, and writes the log entry.
  6. The page shows “Account deleted. The person’s details have been erased.”
- **Other flows.**
  - A1 (exception) No note or no tick: refused; nothing changes.
  - A2 (exception) Own account or an administrator account: not offered, and refused if forced. An administrator who leaves PCC is deactivated instead \[PROPOSED\].
  - A3 (alternative) The organization cancels its request before completion: the request disappears and the account stays as it was \[PROPOSED\].
  - A4 (alternative) The administrator deactivates instead (UC-ADM-09): reversible, nothing erased.
  - A5 (exception) The account is already deleted: the page says so and changes nothing.
  - A6 (failure) Any part fails: the whole step is undone. The account is unchanged, no notice is sent and the standard failure message appears.
  - A7 (alternative) A PCC Connect deletes their own account (UC-VOL-02): the same erase runs without an administrator.

#### UC-ADM-12 · Manage Pick-Lists

Priority High \[PROPOSED\] · Actor: PCC administrator · Type: external · \[TEAM D3\] replaces Catalog UC-ADM-02 for release 1 · **Changed by** D3, D5 · Requirements FR-32 · Screens SC-A11

- **Goal and trigger.** Keep the lists of causes, role types and skills up to date. Skills sit in five categories: Professional, Credentials, Languages, Physical and Hands-on. The administrator opens Pick-lists.
- **Preconditions.** The administrator is signed in.
- **Inputs and outputs.** Inputs are the list, an item name, a short description, a category (skills only), the order and on or off. Outputs are the saved list and one activity-log entry per change.
- **Postconditions.** A change applies at once to every form and to matching. Items are never deleted. A turned-off item disappears from forms and is ignored by matching (FR-10), but a profile that already chose it keeps it stored.
- **Main flow.**
  1. The administrator opens Pick-lists (SC-A11) and picks Causes, Role types or Skills.
  2. The system shows the items in order with name, description, category and on or off.
  3. The administrator adds an item, renames or describes one, moves one up or down, or turns one off or on.
  4. The system checks that the name is present and unique within the list (and category) and that at least one item in the list stays on.
  5. The system saves the change, applies it at once and writes the log entry.
- **Other flows.**
  - A1 (exception) A duplicate name in the same list: “That name is already in this list.”
  - A2 (exception) Turning off the last active item: “At least one item must stay on.”
  - A3 (exception) An empty name: “Enter a name.”
  - A4 (alternative) There is no delete action; turning an item off is the way to retire it.
  - A5 (exception) A non-administrator: 403.
  - A6 (failure) The change cannot be saved: the standard failure message; the list is unchanged.

#### UC-ADM-13 · View the Activity Log and Failed Emails

Priority Medium \[PROPOSED\] · Actor: PCC administrator · Type: external · \[TEAM D11a\] new use case · **Changed by** D10, D11a · Requirements FR-33 · Screens SC-A12, A01

- **Goal and trigger.** See who did what and when, and which emails could not be delivered. The administrator opens Activity log, or follows the failed-email count on Home.
- **Preconditions.** The administrator is signed in.
- **Inputs and outputs.** Inputs are a date range, an action and an actor. Outputs are the log list (time, actor name and role, action, target) and the failed-email list (notice type, recipient role, attempts, time; never the address).
- **Postconditions.** Nothing changes. The log is read-only for everyone through the website.
- **Main flow.**
  1. The administrator opens Activity log (SC-A12). The system lists entries, newest first.
  2. The administrator filters by date range, action and actor.
  3. The administrator switches to Failed emails. The system lists the emails whose status is *failed*.
  4. Home shows the same number as the failed-email count (AC-33.4).
- **Other flows.**
  - A1 (alternative) Nothing matches: “No entries match.”
  - A2 (exception) The end date is before the start date: “Choose a start date that is not after the end date.”
  - A3 (exception) A request to change or delete an entry finds no page (404 or 405) and changes nothing (AC-33.2).
  - A4 (exception) A non-administrator: 403.
  - A5 (failure) The log cannot be read: the page says “We couldn’t load the log. Please try again.” and shows no partial list.

#### UC-ADM-14 · View System Status

Priority Medium \[PROPOSED\] · Actor: PCC administrator · Type: external · \[TEAM D13\] new use case · **Changed by** D13 · Requirements FR-34, NFR-09 · Screens SC-A01

- **Goal and trigger.** Tell at a glance whether backups and scheduled jobs are working, whether emails are failing and whether PCC has more than one administrator. The administrator opens Home.
- **Preconditions.** The administrator is signed in.
- **Inputs and outputs.** Inputs are the job records, the failed-email count, disk usage, the number of ZIP codes loaded, the email mode, the setting SCHEDULED\_JOBS\_ENABLED and the number of active administrators. The output is the System status card.
- **Postconditions.** Nothing changes.
- **Main flow.**
  1. The administrator opens Home (SC-A01).
  2. The system reads the latest run of each scheduled job, the failed-email count, the disk space used (database, logos, backups), the ZIP codes loaded and the email mode.
  3. The card shows last backup (time and result), last reminder run, failed-email count, disk space used, ZIP codes loaded, email mode and warnings.
  4. A job is marked late, in red, when its last good finish is older than 26 hours (reminders, backup), 3 hours (retry-emails) or 8 days (purge-old), and only while SCHEDULED\_JOBS\_ENABLED is 1.
  5. Other warnings: only one active administrator; failed emails above zero (amber); an empty ZIP list (red), with the words “No ZIP codes are loaded, so distance cannot be worked out. Run the load-zips command (Section L).”; a demo email mode (amber), with the words “Emails are saved to the demo outbox and not delivered.”
- **Other flows.**
  - A1 (alternative) SCHEDULED\_JOBS\_ENABLED is 0 (Stage 1): the job lines show the last run or “Not run” and are never red (AC-34.2).
  - A2 (alternative) A job has never run and scheduled jobs are enabled: its line shows “Never run” in red.
  - A3 (failure) One item cannot be read, for example disk space: that item shows “Unknown” and the rest of the card still loads.
  - A4 (exception) A non-administrator: 403.

#### UC-ADM-15 · Download a Backup

Priority High \[PROPOSED\] · Actor: PCC administrator · Type: external · \[TEAM D13\] new use case · **Changed by** D13 · Requirements FR-35, NFR-08 · Screens SC-A13

- **Goal and trigger.** Keep a copy of the site’s data somewhere safe outside the host, for example once a month. The administrator opens Backups.
- **Preconditions.** The administrator is signed in with two-step sign-in finished and knows their password. At least one backup exists.
- **Inputs and outputs.** Inputs are the chosen backup and the administrator’s password. Outputs are one zip file holding a consistent copy of the database and the logo folder, and the log entry `backup_downloaded`.
- **Postconditions.** The download is logged. The page reminds the administrator that PCC deletes downloaded copies after 3 months so that the privacy notice stays true.
- **Main flow.**
  1. The administrator opens Backups (SC-A13). The system lists each backup with file name, date and size, newest first.
  2. The administrator chooses Download backup on a file.
  3. The system asks for the administrator’s password again.
  4. With the correct password the system writes `backup_downloaded` (file name and administrator id) to the activity log and sends the zip file.
- **Other flows.**
  - A1 (exception) A wrong password: “That password isn’t right.” No download and no `backup_downloaded` entry; the attempt counts toward the limit of 5 password checks in 15 minutes \[PROPOSED\].
  - A2 (alternative) No backups yet: “No backups yet.”
  - A3 (exception) The file is no longer on disk: “That backup is no longer available.”
  - A4 (exception) A non-administrator: 403 (AC-35.6).
  - A5 (failure) The transfer is interrupted: nothing on the server changes; the entry was already written, and the administrator can download again.

#### UC-ADM-16 · Edit Site Details

Priority Medium \[PROPOSED\] · Actor: PCC administrator · Type: external · \[TEAM D13\] new use case · **Changed by** D13 · Requirements FR-36 · Screens SC-A14

- **Goal and trigger.** Keep the PCC phone number, the PCC contact email and the product name correct. The administrator opens Site details.
- **Preconditions.** The administrator is signed in.
- **Inputs and outputs.** Inputs are the three values. Outputs are the saved values, which show at once on the Call PCC bar, in the footer and in emails, and an activity-log entry that names the fields changed but not their values.
- **Postconditions.** Only these three settings can be edited here. Scoring, thresholds and reminder hours are not on this page (AC-36.4).
- **Main flow.**
  1. The administrator opens Site details (SC-A14). It shows the current values.
  2. The administrator edits one or more values and saves.
  3. The system checks that the phone number has 10 digits (spaces, dashes and brackets are allowed, and a leading 1 or +1 is accepted), that the email address is valid and that the name is 1 to 60 characters.
  4. The system saves the values, applies them at once and writes the log entry.
- **Other flows.**
  - A1 (exception) An invalid phone number: “Enter a 10-digit phone number, like (252) 555-0100.”
  - A2 (exception) An invalid email address: “Enter a valid email address.”
  - A3 (exception) An empty name: “Enter a name for the site.”
  - A4 (alternative) The administrator leaves without saving: nothing changes.
  - A5 (exception) A non-administrator: 403.
  - A6 (failure) The save fails: the standard failure message; the old values stay.

#### UC-ADM-17 · Review Inactive PCC Connects

Priority Low \[PROPOSED\] · Actor: PCC administrator · Type: external · \[TEAM D11b\] new use case · **Changed by** D11b · Requirements FR-38, FR-31 · Screens SC-A08

- **Goal and trigger.** See which PCC Connect accounts have not signed in for 24 months, so PCC can decide whether to contact them or deactivate the account. The administrator opens Users and picks the filter “No sign-in for 24 months” with the PCC Connect role.
- **Preconditions.** The administrator is signed in.
- **Inputs and outputs.** The input is the filter. The output is a list of PCC Connects with name, email, created date and last sign-in.
- **Postconditions.** Nothing is changed or deleted automatically (D11b). Any follow-up is a separate action: contacting the person outside the system, deactivating the account (UC-ADM-09) or, only if the person asks, deleting it (UC-ADM-11).
- **Main flow.**
  1. The administrator opens Users (SC-A08).
  2. The administrator picks the PCC Connect role and the filter “No sign-in for 24 months”.
  3. The system lists the PCC Connects whose last sign-in is more than 24 months ago. An account that never signed in is counted from its created date.
  4. The administrator reviews the list.
- **Other flows.**
  - A1 (alternative) Nobody is listed: “No PCC Connects have been away that long.”
  - A2 (alternative) A PCC Connect whose last sign-in was 25 months ago is listed and one from 23 months ago is not (AC-38.3).
  - A3 (exception) A non-administrator: 403.

### D.9 System use case

#### UC-SYS-01 · Run Scheduled Jobs

Priority High \[PROPOSED\] · Actor: the scheduler on the host (no person signs in) · Type: temporal · \[TEAM D13\] new use case · **Changed by** D10, D13 · Requirements FR-37, FR-04, FR-15, FR-29, FR-35, FR-38 · Screens SC-A01 (status), SC-A12 (log)

**Table D-1 · Scheduled commands**

| Command | Runs | What it does |
| --- | --- | --- |
| `send-reminders` | Hourly. It acts only when the Eastern time is 8:00 am or later and today’s run has not finished. | (1) Sets *expired* on opportunities whose end date has passed (FR-04). (2) Creates N7 for every occurrence that starts on the next calendar day, for both people of each confirmed connection (FR-15). (3) Creates N9 for active opportunities whose end date is three days away (FR-29). Each notice is saved in the app first and the email is sent second. |
| `retry-emails` | Hourly | Tries again every email whose status is *failed* and that has fewer than 3 attempts, and adds one to its attempt count. A success sets *sent*. A third failure is final: the email stays *failed* and shows in Failed emails (UC-ADM-13). It also sends any email still *pending* after 10 minutes \[PROPOSED\]. |
| `backup` | Daily | Makes one zip file with a consistent copy of the database and the logo folder, keeps the 14 newest backups plus the first backup of each of the 3 most recent months, and deletes the rest (FR-35). |
| `purge-old` | Weekly | Removes notices older than 12 months, activity-log entries older than 3 years, sign-in attempt records older than a day and administrator invitations that expired more than a day ago. It never deletes a person, an opportunity, an interest or a connection (FR-38). |

The commands that a person runs by hand (`init-db`, `create-admin`, `reset-mfa`, `seed-demo`, `load-zips`) are listed in Section L.

- **Goal and trigger.** Do the work that must happen without a person: end finished opportunities, send reminders, retry failed emails, take backups and clear out old records. On the paid host (Stage 2) the host’s scheduler starts each command at its time. On the free host (Stage 1) there is no scheduler, and a person runs the commands by hand.
- **Preconditions.** The database exists. The settings are in place: reminder hour 8:00 am Eastern, reminder lead time 24 hours, ending-soon notice 3 days and “no interest” 10 days (Appendix A). Sending email needs a working email mode.
- **Inputs and outputs.** Inputs are the clock (America/New\_York), opportunities, interests, connections, notifications, the job records and the backup folder. Outputs are status changes, notices, sent emails, backup files, removed old records, the command’s row in the job records (job\_runs), a one-line summary on screen and an exit code (0 for ok, a non-zero number for failed).
- **Postconditions.** A second run on the same day creates nothing new (AC-37.3). Every scheduled run leaves its job\_runs row with the result *ok* or *failed* (AC-37.2). The System status card (UC-ADM-14) shows the latest results.
- **Main flow.**
  1. The scheduler starts the command, for example `flask send-reminders`.
  2. The command sets its job\_runs row to *running* with the start time.
  3. It does its work one item at a time. A problem with one item is recorded and does not stop the others.
  4. It sets the row to *ok* or *failed* with the finish time and a short detail such as “14 reminders created”, prints a one-line summary and exits.
- **Other flows.**
  - A1 (alternative) A second run on the same day: `send-reminders` creates nothing new, because every notice carries a duplicate-protection key (Section H).
  - A2 (alternative) A run before 8:00 am Eastern, or after today’s run finished: `send-reminders` does nothing and records *ok* with the detail “Nothing due.”
  - A3 (alternative) The host was down at 8:00 am: the first hourly run after it is back sends today’s reminders. Clock changes are covered because the hour is worked out in Eastern time.
  - A4 (exception) The same job is still running: the new run prints “Another run is in progress.”, changes nothing and exits with code 0. A *running* record older than 60 minutes counts as stuck; the new run marks it *failed* with “Did not finish” and goes on \[PROPOSED\].
  - A5 (failure) A command fails part-way: it records *failed* with a short detail and exits with a non-zero code. Work already done stays done, and the next run does the rest without repeating it.
  - A6 (failure) The email service cannot be reached: in-app notices are still created, the emails stay *failed*, `retry-emails` tries them again up to 3 times, and any that still fail appear in Failed emails and in the count on Home.
  - A7 (exception) `seed-demo` is run on a production site: it refuses, exits with a non-zero code and changes nothing (AC-37.5).
  - A8 (alternative) Stage 1, no scheduler: SCHEDULED\_JOBS\_ENABLED is 0, a person runs the commands by hand before a demo, and the status card shows no late (red) job lines.

### D.10 Status lifecycles

The tables below list every change of state that is allowed. A change that is not listed is not allowed, and the system refuses it. Section H shows which column and value stores each state, and Section K tests every row.

**Table D-2 · PCC Connect account**

| From | Event | To | Notice or effect |
| --- | --- | --- | --- |
| (none) | The person completes step 1 of the sign-up wizard | Registered, email not confirmed | Verification email. The person can fill in the profile but cannot express interest or accept (“Confirm your email first.”). |
| Registered, email not confirmed | The verification link is opened within 3 days | Active | The person can express interest and accept. |
| Active or Registered | An administrator deactivates the account | Deactivated | The person cannot sign in and leaves matching; nothing is erased. |
| Deactivated | An administrator reactivates the account | Active | The person can sign in again. |
| Active | No sign-in for 24 months | Active, listed by the inactive filter | Nothing changes by itself (UC-ADM-17). |
| Any status except Deleted | The PCC Connect deletes the account, or an administrator completes a request | Deleted (“Former PCC Connect”) | Details erased; pending interests withdrawn; connections ended; N6 without a name. |

**Table D-3 · Organization account**

| From | Event | To | Notice or effect |
| --- | --- | --- | --- |
| (none) | The organization registers | Pending, email not confirmed | Verification email; the person sees “Check your email”. |
| Pending, email not confirmed | The verification link is opened within 3 days | Pending | The person sees “Waiting for approval”; the flag “Email not confirmed” leaves the queue. |
| Pending | An administrator approves | Approved | N8; the organization can publish opportunities. |
| Pending | An administrator rejects, with a note | Rejected | N8 with the note; the organization can correct its profile. |
| Pending | An administrator asks for more information, with a note | Pending, waiting for the organization | N8 with the question; the queue shows “Waiting for the organization”. |
| Pending, waiting for the organization | The organization corrects its profile | Pending, information received | The queue shows “Information received”. |
| Rejected | The organization presses “Send again” | Pending | Back in the queue (AC-16.9). |
| Any status except Deleted | An administrator deactivates the account | Same status, deactivated | The account cannot sign in and leaves matching; nothing is erased. |
| Deactivated | An administrator reactivates the account | The status it had | The account can sign in again. |
| Any status except Deleted | The organization asks for deletion (password and tick box) | Same status, deletion requested | The request shows in the administrator’s Users list. |
| Deletion requested | The organization cancels the request | Same status | The request disappears \[PROPOSED\]. |
| Any status except Deleted | An administrator completes the deletion | Deleted (“Former organization”) | Details erased; opportunities deleted; N5 to the PCC Connects affected. |

**Table D-4 · Opportunity**

| From | Event | To | Notice or effect |
| --- | --- | --- | --- |
| (none) | An approved organization publishes it | Active | N4 (in the app only) to PCC Connects who now pass every check. |
| Active | The organization pauses it | Paused | N5 to PCC Connects with a pending interest or a connection. |
| Paused | The organization resumes it | Active | Back in matching. |
| Active or Paused | The organization marks it filled | Filled | Leaves matching. |
| Filled | The organization reopens it, while a spot remains and it has not expired | Active | Back in matching. |
| Active, Paused or Filled | The end date passes (or the end time, for a non-repeating opportunity) | Expired (final) | Leaves matching at once; `send-reminders` records the status. The organization uses Copy as new. |
| Active or Paused | The organization changes the date, time, place or work mode | Same status | N5 once to each affected PCC Connect. Confirmed connections stay. |
| Active | Confirmed connections use up every spot | Active, not offered in matching | The page suggests “Mark filled”. |
| Any status except Deleted | The organization deletes it, after confirming | Deleted | Hidden everywhere, counts kept; N5 to PCC Connects with a pending interest or a connection; connections end. |
| Any status except Deleted | An administrator removes it, with a reason | Removed | N10 to the owner; N5 to PCC Connects with a pending interest or a connection; hidden from every other user. |
| Removed | An administrator restores it, with a reason | The status it had | N10 to the owner. |
| Any status | Its organization is deactivated | Same status, hidden from matching | Returns when the organization is reactivated. |
| Any status | Its organization is deleted | Deleted | See Table D-3. |

**Table D-5 · A PCC Connect and an opportunity (the pair)**

| From | Event | To (what the people see) | Notice or effect |
| --- | --- | --- | --- |
| No record | The PCC Connect chooses “I’m interested” | Waiting for organization (the organization sees the PCC Connect in its review list) | N1 to the organization. |
| No record | The organization expresses interest in a matched PCC Connect | Waiting for PCC Connect (the PCC Connect sees “The organization is interested in you”) | N2 to the PCC Connect. |
| Waiting for organization | The organization accepts and every check passes | Connected | N3 to both people; contact details become visible (BR-13). |
| Waiting for PCC Connect | The PCC Connect expresses interest and every check passes | Connected | N3 to both people. |
| Waiting for organization | The organization declines | Not selected this time (the PCC Connect sees it) | No notice; final (BR-16). |
| No record or Waiting for PCC Connect | The PCC Connect chooses “Not for me” | Never shown again | No notice; final (BR-16). |
| Waiting for organization | The PCC Connect withdraws the interest | Not listed on either side | N6 to the organization; final. |
| Connected | The PCC Connect withdraws | Ended | N6; the spot is free again; contact details are hidden; reminders stop; final. |
| Waiting or Connected | The organization deletes the opportunity | Opportunity removed | N5 to the PCC Connect; a connection ends. |
| Waiting or Connected | An administrator removes the opportunity | Opportunity removed | N5 to the PCC Connect; the record is kept so that a restore brings it back \[PROPOSED\]. |
| Waiting for organization or Waiting for PCC Connect | The opportunity expires, is marked filled or loses its last spot | Unchanged | Accepting is refused with “This opportunity is no longer available.” or “All spots are taken.” |
| Connected | The opportunity expires | Connected | No change; reminders stop for dates after the end. |
| Waiting for organization | An edit means the PCC Connect no longer passes a check | Hidden from the organization | Returns when the PCC Connect passes again (FR-04). |
| Waiting or Connected | An administrator deactivates the PCC Connect | Hidden from the organization | Returns when the account is reactivated. |
| Waiting or Connected | The PCC Connect’s account is deleted | Ended (the organization sees “Former PCC Connect”) | Pending interest withdrawn, connection ended; N6 without a name. |

## E. Matching Engine

This section is the one place where the matching rules are defined. Requirements FR-05, FR-08, FR-10, FR-11 and FR-27 and business rules BR-04, BR-19 and BR-20 point here, and use cases UC-MAT-01 and UC-MAT-02 describe when the engine runs. The engine is rules-based and transparent **\[CLIENT\]**: it first applies must-pass checks (called gates), then gives every pair that passes a score built from six fit scores and six weights that PCC can adjust (UC-ADM-04). It never learns, guesses or uses artificial intelligence. Every number in Section E.8 was produced by running a reference calculation and then checked again with automatic assertions. Codex must reproduce those numbers exactly, and the matching tests in Section K compare against them (AC-11.7).

**Where each rule comes from.** The four exclusions Nichole named (age, a required credential, a required background check, an availability conflict) are **\[CLIENT\]**. The formulas, starting weights, one-decimal rounding, ordering and wording come from team decisions **\[TEAM D4a, D4b, D5, D6a\]** that Nichole has not yet confirmed. The place check G6 is a fifth exclusion that the team added **\[TEAM D6b\]**; it needs her confirmation. Anything marked **\[PROPOSED\]** was chosen while writing this section and nobody has confirmed it. The final consistency report lists everything still to confirm.

### E.1 What the engine does and when it runs

- **One calculation, two lists.** For one PCC Connect and one opportunity the engine gives one of four results: *closed* (G5 failed), *excluded* (another gate failed), *undecidable* (the profile lacks something a gate needs) or *eligible with a score*. The PCC Connect’s list (SC-V02 and SC-V08) is one PCC Connect against every opportunity; the organization’s list (SC-O03) is one opportunity against every PCC Connect. A third call checks and scores one pair on its own; it serves the PCC Connects who have already expressed interest, the check at the moment of a response (FR-12) and the notice N4. All three use the same rules, so a pair has the same score wherever it appears.
- **Computed when asked.** Nothing is stored in advance and no nightly job exists (AC-10.4, AC-11.6). The engine runs (1) when a PCC Connect opens Discover or Hidden opportunities; (2) when an organization opens Review PCC Connects for a posting; (3) when a person expresses interest or accepts, to check the gates again (FR-12) and to store the score of that moment as `match_score_tenths`; and (4) after an active opportunity is saved, to find the PCC Connects who now pass every gate and create the in-app notice N4 for each one who has no N4 for that opportunity yet. N4 is not sent when a PCC Connect edits a profile; that PCC Connect sees new matches the next time they open Discover.
- **Profile not ready.** If the PCC Connect’s profile is not ready (FR-06: causes, role types, at least one day, city and ZIP code), the list is empty and the page says “Finish your profile to see more opportunities.”
- **What the engine may read.** Only the column-limited views `v_match_PCC Connects` and `v_match_opportunities`, the pick-list links (`profile_terms`, `opportunity_terms`, `terms`), `zip_centroids`, `matching_rules`, and the pairs that already have a response. It never receives an email address, phone number, last name or street address (AC-11.8). The date of birth is passed in for the age check only and is never returned.
- **Turned-off pick-list items are ignored.** An item that PCC has turned off counts as not there: it is not required (G2), not listed (S1) and not matched (S2, S3) (AC-10.6). An opportunity whose role type was turned off scores 0 on S2 for everyone.
- **Pure functions.** The rules live in one module with no database, web or email code (Section E.9), so they can be tested alone.

**Table E-1. Codes the engine receives.**

| Value | Form | Meaning |
| --- | --- | --- |
| Days free | `mon` `tue` `wed` `thu` `fri` `sat` `sun` | A PCC Connect ticks at least one. |
| Time bands | `morning` `afternoon` `evening`; none ticked means any hour | Morning 6:00 am–12:00 pm, afternoon 12:00–5:00 pm, evening 5:00–9:00 pm, Eastern (AC-10.5). |
| Commitment | `one_time` `short_term` `ongoing` | A PCC Connect ticks one or more; an opportunity has exactly one. |
| Season | `year_round` `school_year` `summer` `specific` | One value on the PCC Connect’s profile. |
| Format | `in_person` `remote` `either` | PCC Connect. |
| Travel limit | 5, 10, 25 or 50 | Miles, PCC Connect. |
| Work mode | `on_site` `hybrid` `remote` | Opportunity. |
| Repeats | `none` `weekly` | Opportunity. |
| Background-check box | 1 willing, 0 not willing, empty never answered | PCC Connect; empty only on profiles made before the question existed. |
| Start and end | Local Eastern clock times, no offset | Opportunity **\[PROPOSED\]**. |

### E.2 Must-pass checks (G1 to G6)

A gate is a yes-or-no check. A pair that fails a gate is never scored and is shown to nobody (AC-11.1). The six gates are built in; no screen defines, versions or publishes rules (UC-ADM-03 is Future, Section M).

**How the checks combine.** For every pair the engine decides in this order:

1. **G5 first.** If it fails, the pair is dropped without a trace: not listed and not counted as hidden, whatever the other gates would say. (UC-MAT-01 names G5 fifth; applying it first only means a full, paused or answered opportunity is never shown as hidden, as FR-27 requires.)
2. **Then G1, G2, G3, G4 and G6.** Each gives pass, fail or cannot be decided.
3. **Any failure excludes the pair.** The reason shown is the first failed gate in the order G1, G2, G3, G4, G6 (Section E.7). A gate that cannot be decided does not change this **\[PROPOSED\]**.
4. **Otherwise, if any gate cannot be decided,** the pair is undecidable: nobody sees it, and the PCC Connect sees “Finish your profile to see more opportunities.” once on the page (BR-04, AC-11.2).
5. **Otherwise the pair is eligible** and is scored (Sections E.3 and E.4).

**Table E-2. The six must-pass checks.**

| Gate | Check | Passes when | Cannot be decided when | Source |
| --- | --- | --- | --- | --- |
| G1 Age | Old enough on the day it starts | The PCC Connect’s completed years on the opportunity’s start date are at least its minimum age (18 or more, set by the organization). | The profile has no date of birth (older profiles). | **\[CLIENT\]** minimum age (Customer Requirements 3A); **\[TEAM D5\]** |
| G2 Required items | Holds everything marked required | Every skill, credential, language or physical ability the organization marked required is ticked on the profile. “Nice to have” items never exclude. Credentials are self-declared and have no expiry date; PCC verifies nothing. | Never (nothing ticked means nothing held). | **\[CLIENT\]** required credential; **\[TEAM D5\]** |
| G3 Background check | Willing, if one is required | The opportunity does not require a background check, or the PCC Connect ticked “I’m willing to complete a background check if a role requires one”. PCC runs, collects and checks nothing; the organization screens after connecting. | The opportunity requires a check and the profile has no answer (older profiles). | **\[CLIENT\]** required background check; **\[TEAM D5\]** |
| G4 Availability | Time in common | Both (a) the start date is inside the PCC Connect’s season, and (b) at least one minute of the first occurrence falls on a day the PCC Connect ticked and inside a time band the PCC Connect ticked (no band ticked means any hour). | The PCC Connect ticked no day. | **\[CLIENT\]** availability conflict; **\[TEAM D6a\]** |
| G5 Open and new | Can still be joined and not yet answered | Open: the opportunity is active, its organization is approved, its expiry date has not passed and a spot is left (spots minus confirmed connections). New (suggestions only): the pair has no response recorded (interested, not interested, declined or withdrawn, whoever started it). | Never. | **\[TEAM D5\]** |
| G6 Place | Right format and within reach | Remote opportunity: the PCC Connect’s format is remote or either. On-site or hybrid opportunity: the format is in person or either, and the rounded distance (below) is no more than the travel limit. | On-site or hybrid, and the PCC Connect’s or the opportunity’s ZIP code is missing from the ZIP table. | **\[TEAM D6b\]** fifth exclusion; confirm with Nichole |

- **Distance.** Straight-line distance between the centers of the two ZIP codes (haversine formula, Earth radius 3,958.8 miles), rounded half up to one decimal. The rounded number is used everywhere: the travel-limit test, the S6 score and the screens. The same ZIP code twice is 0.0 miles. Hybrid counts as on-site. ZIP centers come from `zip_centroids`, loaded by `flask load-zips` (Section L). The method is **\[TEAM D6b\]**; the radius and the one-decimal rounding are **\[PROPOSED\]**.
- **Age.** Completed years counted on the start date, not on today’s date. A person who is 20 today but turns 21 before the start date is 21 for that opportunity (G-2); a 21st birthday on the start date itself counts (G-19), and one day later does not (G-20).
- **Season.** School year means September 1 to May 31; summer means June 1 to August 31; all year and specific dates never block. Only the start date is tested **\[TEAM D6a\]**.
- **Day and time of day.** Clock times are compared as entered, Eastern, with no daylight-saving adjustment **\[PROPOSED\]**. An event that runs past midnight is cut at midnight and each day is judged on its own day and bands. Only the first occurrence is judged; a weekly opportunity repeats on the same weekday at the same hours, so the first occurrence decides **\[PROPOSED\]**.
- **Answered.** A pair with any interest record is no longer suggested to either side, whoever started it; Table D-5 shows where it appears instead. When someone expresses interest, accepts or confirms (FR-12), and when the organization’s screen lists a PCC Connect who has already expressed interest, the engine checks that one pair on its own. The “new” half of G5 is not applied then, because the record being acted on is itself the answer; the “open” half, G1 to G4 and G6 are. A pair that does not pass is not shown and cannot be accepted.

### E.3 Fit scores (S1 to S6)

Every eligible pair gets six fit scores from 0 to 100. A fit is an exact fraction; it is never rounded before the weighted total (Section E.4). The formulas are **\[TEAM D4a\]**.

**Table E-3. The six fit scores.**

| Score | Criterion (shown on screen as) | Question | Fit, 0 to 100 | Notes |
| --- | --- | --- | --- | --- |
| S1 | `skills` (Skill overlap) | How much of what the organization lists does the PCC Connect hold? | 100 × (listed items the PCC Connect ticked) ÷ (items listed). Items listed = required + nice to have. 100 when the opportunity lists none. | Required items are always held here (G2). Skills, credentials, languages and physical abilities are all “items”. A PCC Connect who ticked none gets 0 when items are listed. |
| S2 | `role_type` (Role-type willingness) | Is this a kind of help the PCC Connect accepts? | 100 if the opportunity’s role type is one the PCC Connect ticked, otherwise 0. |  |
| S3 | `cause` (Cause interest) | Does it support a cause the PCC Connect cares about? | 100 if the PCC Connect and the organization share at least one cause, otherwise 0. | An opportunity has no cause of its own; the organization’s causes are used. |
| S4 | `schedule` (Schedule availability) | How much of it falls inside the PCC Connect’s free time? | 100 × (minutes of the first occurrence on the PCC Connect’s days and inside the PCC Connect’s time bands) ÷ (minutes from start to end). | No band ticked means any hour. A multi-day event is counted day by day. |
| S5 | `commitment` (Commitment level) | Does the kind of commitment suit? | 100 if the opportunity’s commitment type is one the PCC Connect ticked, otherwise 0. |  |
| S6 | `distance` (Distance) | How close is it? | Remote: 100. On-site or hybrid: 100 × (1 − miles ÷ travel limit), using the rounded miles. | 100 at 0.0 miles; 0 at exactly the travel limit. |

Table E-4 and Table E-5 show the schedule and distance fits worked out. Section E.8.2 repeats them as test cases.

**Table E-4. Schedule fit (S4) examples.**

| Case | Opportunity | PCC Connect days | Time bands | Minutes inside | Total minutes | Fit |
| --- | --- | --- | --- | --- | --- | --- |
| S4-1 | Sat 9:00 am to 1:00 pm | Sat | morning | 180 | 240 | 75.0 |
| S4-2 | Sat 9:00 am to 1:00 pm | Sat | any time | 240 | 240 | 100.0 |
| S4-3 | Sat 9:00 am to 1:00 pm | Sat | evening | 0 | 240 | 0.0, and G4 fails |
| S4-4 | Sat 8:00 pm to 10:00 pm | Sat | evening | 60 | 120 | 50.0 |
| S4-5 | Fri 5:00 pm to Sun 12:00 pm | Sat, Sun | morning, afternoon | 1,020 | 2,580 | 39.5 |
| S4-6 | Fri 5:00 pm to Sun 12:00 pm | Sat, Sun | any time | 2,160 | 2,580 | 83.7 |
| S4-7 | Wed 4:00 pm to 7:00 pm | Wed | afternoon | 60 | 180 | 33.3 |
| S4-8 | Wed 4:00 pm to 7:00 pm | Mon | afternoon | 0 | 180 | 0.0, and G4 fails |

In S4-5 the PCC Connect is free Saturday 6:00 am–5:00 pm (660 minutes) and Sunday 6:00 am–12:00 pm (360 minutes). Friday is not a day the PCC Connect ticked, so Friday’s 7 hours do not count. The fits in the table are shown to one decimal; the engine keeps the exact fraction (1,020 ÷ 2,580).

**Table E-5. Distance fit (S6) examples.**

| Case | Miles | Travel limit | Opportunity | Fit |
| --- | --- | --- | --- | --- |
| S6-1 | 0.0 | 25 | on site | 100.0 |
| S6-2 | 6.9 | 25 | on site | 72.4 |
| S6-3 | 10.0 | 25 | hybrid | 60.0 |
| S6-4 | 25.0 | 25 | on site | 0.0 |
| S6-5 | 3.1 | 5 | on site | 38.0 |
| S6-6 | 13.8 | 50 | on site | 72.4 |
| S6-7 | none | 10 | remote | 100.0 |

### E.4 Weights, final score and rounding

**Starting weights** **\[TEAM D4a\]**: skills 30, role type 20, cause 15, schedule 15, commitment 10, distance 10. They are stored in `matching_rules`, one row per criterion (`skills`, `role_type`, `cause`, `schedule`, `commitment`, `distance`).

1. **Valid weights.** Exactly six rows, one per criterion, each a whole number from 0 to 100, adding up to exactly 100 (BR-19); six zeros add up to 0 and are not valid (AC-11.5). UC-ADM-04 refuses any other set and keeps the last valid one. The engine checks again every time, because the table could be damaged or edited by hand. A weight of 0 turns that factor off (AC-17.4).
2. **Formula.** Score = (S1 × w1 + S2 × w2 + S3 × w3 + S4 × w4 + S5 × w5 + S6 × w6) ÷ (w1 + w2 + w3 + w4 + w5 + w6). With valid weights the divisor is 100 (AC-11.3).
3. **Rounding.** All arithmetic uses whole numbers and exact fractions. The only rounding is the last step: round half up to one decimal, kept as whole tenths from 0 to 1000 (`match_score_tenths`). 69.75 becomes 69.8, 84.95 becomes 85.0, 3.75 becomes 3.8. A score of 0.0 is still a score (BR-20).
4. **No floating-point numbers in the score.** Binary arithmetic cannot hold most decimals exactly: 69.85 is stored as 69.8499…, so an ordinary `round(69.85, 1)` gives 69.8 instead of the correct 69.9, and `round(81.25, 1)` gives 81.2 instead of 81.3. The only floating-point step is the distance (haversine); its result is turned into decimal text and rounded half up to one decimal at once.
5. **Score unavailable.** If the weights are not valid, every eligible pair stays eligible, shows “Score unavailable” instead of a score and label, shows no why-sentences, follows all scored pairs in the same tie order, and stores an empty score if a response is made (AC-11.5).
6. **Same inputs, same score** (AC-11.4). The result never depends on the order of the rows, the time of day or earlier requests.

**Table E-6. Score arithmetic examples (cases AR-1 to AR-12).** These test the last step only: the six fits are given, not worked out from a pair. Weights are skills / role type / cause / schedule / commitment / distance.

| Case | Fits S1 / S2 / S3 / S4 / S5 / S6 | Weights | Sum of weight × fit | Exact score | Shown |
| --- | --- | --- | --- | --- | --- |
| AR-1 | 75 / 100 / 0 / 75 / 100 / 60 | 30 / 20 / 15 / 15 / 10 / 10 | 6,975 | 69.75 | 69.8, Possible |
| AR-2 | 100 / 100 / 100 / 65 / 100 / 2 | 30 / 20 / 15 / 15 / 10 / 10 | 8,495 | 84.95 | 85.0, Excellent |
| AR-3 | 100 / 100 / 100 / 65 / 100 / 1 | 30 / 20 / 15 / 15 / 10 / 10 | 8,485 | 84.85 | 84.9, Good |
| AR-4 | 50 / 100 / 100 / 65 / 100 / 2 | 30 / 20 / 15 / 15 / 10 / 10 | 6,995 | 69.95 | 70.0, Good |
| AR-5 | 50 / 100 / 100 / 65 / 100 / 1 | 30 / 20 / 15 / 15 / 10 / 10 | 6,985 | 69.85 | 69.9, Possible |
| AR-6 | 0 / 0 / 0 / 25 / 0 / 0 | 30 / 20 / 15 / 15 / 10 / 10 | 375 | 3.75 | 3.8, Possible |
| AR-7 | 100 / 100 / 100 / 100 / 100 / 100 | 30 / 20 / 15 / 15 / 10 / 10 | 10,000 | 100 | 100.0, Excellent |
| AR-8 | 0 / 0 / 0 / 0 / 0 / 0 | 30 / 20 / 15 / 15 / 10 / 10 | 0 | 0 | 0.0, Possible |
| AR-9 | 75 / 100 / 0 / 75 / 100 / 60 | 40 / 20 / 10 / 10 / 10 / 10 | 7,350 | 73.5 | 73.5, Good |
| AR-10 | 75 / 100 / 0 / 75 / 100 / 60 | 30 / 20 / 15 / 15 / 10 / 5 (adds up to 95) | not used | not used | Score unavailable |
| AR-11 | 100 / 100 / 100 / 100 / 100 / 99.6 | 30 / 20 / 15 / 15 / 10 / 10 | 9,996 | 99.96 | 100.0, Excellent |
| AR-12 | 100÷3 / 100 / 0 / 25 / 0 / 0 | 30 / 20 / 15 / 15 / 10 / 10 | 3,375 | 33.75 | 33.8, Possible |

AR-2 to AR-5 sit on the label edges and give the labels required by AC-27.3 (85.0 Excellent, 84.9 Good, 70.0 Good, 69.9 Possible). AR-12 shows why fits are not rounded first: S1 is one skill of three, exactly 100÷3. Used exactly, the total is 3,375 and the score 33.75, shown as 33.8. If S1 had been rounded to 33.3 before multiplying, the total would be 3,374 and the score would wrongly show 33.7.

### E.5 Order, fit labels and what each person sees

**Order** **\[TEAM D4b\]**. This is the single rule behind BR-20.

1. **Highest score first.** The order uses the score exactly as displayed (whole tenths), so 82.2 comes before 80.0 and nobody ever sees a lower number above a higher one.
2. **PCC Connect’s list (SC-V02).** Equal scores: the posting created earlier comes first (date and time of `opportunities.created_at`), then the lower opportunity id.
3. **Organization’s list (SC-O03).** Equal scores: the PCC Connect who signed up earlier comes first (date and time the account was created), then the lower PCC Connect id. The matching view `v_match_PCC Connects` carries the sign-up time for this purpose only (Section H). A PCC Connect who has already expressed interest is marked and keeps this order.
4. **“Score unavailable”.** These pairs follow every scored pair, in the same tie order, as one group (AC-11.5).
5. **Hidden list (SC-V08).** Earlier posting time first, then the lower opportunity id.
6. **Explicit sorting.** The code sorts by these keys itself and never relies on the order in which the database returns rows (AC-11.4). In the golden world (Section E.8.3) OP102, OP109 and OP108 all score 73.5, and OP102 and OP109 were posted in the same minute, so that example tests every tie rule.

**Fit labels** **\[PROPOSED\]**. The label comes from the displayed score, so 84.95 (shown as 85.0) is Excellent and 84.9 is Good.

**Table E-7. Fit labels.**

| Label on the card | Score as displayed | Cut-off setting (Appendix A) |
| --- | --- | --- |
| Excellent fit | 85.0 to 100.0 | `fit_excellent_min_tenths` = 850 |
| Good fit | 70.0 to 84.9 | `fit_good_min_tenths` = 700 |
| Possible fit | 0.0 to 69.9 | none (everything below the Good cut-off) |

The cut-offs are settings, not code. No screen edits them in release 1, because administrators change only the six weights (D3); changing a cut-off needs a developer. The prototype did not state any cut-offs, and Nichole has not confirmed these.

**What each person sees.**

**Table E-8. Matching output shown to each person.**

| Item | PCC Connect (SC-V02, SC-V08) | Organization (SC-O03) |
| --- | --- | --- |
| Score with one decimal, and the fit label | Yes | Yes |
| Six bars behind “See how the match score is calculated”: each fit with one decimal, each weight as a whole number | Yes | No |
| Up to three “Why we suggested this” sentences | Yes | No |
| Distance in miles | Yes, on the card and in the sentences | No; the PCC Connect’s city only (Table C-1) |
| Hidden opportunities and the reason for each | Yes | No; an organization is never told that a PCC Connect was left out, or why |
| The other side’s date of birth, ZIP code or background-check answer | Never | Never |

- **Bars.** Each fit is rounded half up to one decimal for display only. A reader who multiplies the displayed bars by the displayed weights and divides by 100 gets a number within 0.1 of the displayed score (AC-27.2). The sentence under the bars is the one FR-27 requires.
- **Stored score.** When a person expresses interest, accepts or confirms, the score of that moment is stored with that response as `match_score_tenths`, or left empty if the score was unavailable. It records what was shown then; no list is ever ranked, shown or hidden from a stored score (AC-11.6).

### E.6 “Why we suggested this” sentences

Each card on SC-V02 shows up to three sentences taken from the fixed templates in Table E-9 (FR-27, AC-27.1). They are built only from the PCC Connect’s own choices and the opportunity’s public details, so they never show another person’s data. No sentence is written by a language model or typed by an administrator, and an organization never sees them.

**How the sentences are chosen.**

1. A factor can give a sentence only if its weight is above 0 and its fit is above 0. S1 gives none when the opportunity lists no items, because a fit of 100 for nothing is no reason.
2. The candidates are ordered by weight × fit, largest first, using exact arithmetic. Equal products keep the order S1, S2, S3, S4, S5, S6.
3. The first three are shown. If there are no candidates, the single sentence “It meets every must-have requirement for you.” is shown instead.
4. If the score is unavailable (invalid weights), no sentence is shown (AC-11.5).

**Table E-9. Sentence templates.**

| Factor | Sentence | Filled in with | Used when |
| --- | --- | --- | --- |
| S1 skills | You have all the skills it lists. | nothing | Every listed item is held |
| S1 skills | You have {n} of the {m} skills it lists, including {item}. | n = items held; m = items listed; item = the held item that comes first alphabetically (capital letters ignored), written as stored | Some, not all, listed items are held |
| S2 role type | It is the kind of help you chose: {role type}. | The opportunity’s role type | Fit is 100 |
| S3 cause | It supports a cause you chose: {cause}. | The one shared cause | Fit is 100 and one cause is shared |
| S3 cause | It supports causes you chose: {cause}, {cause}. | The first two shared causes, alphabetical (capital letters ignored) | Fit is 100 and two or more are shared |
| S4 schedule | It happens when you are free. | nothing | Fit is 100 |
| S4 schedule | It happens when you are free for {h} of its {H} hours. | h = hours inside the PCC Connect’s free time; H = hours from start to end; both in tenths of an hour rounded half up, with “.0” dropped | Fit is above 0 and below 100 |
| S5 commitment | The commitment fits what you chose: {type}. | one-time event, short-term project or ongoing role | Fit is 100 |
| S6 distance | You can do it remotely. | nothing | The opportunity is remote |
| S6 distance | It is {miles} miles from you, inside your {limit}-mile limit. | The rounded distance (one decimal) and the PCC Connect’s travel limit | On-site or hybrid, fit above 0 |
| none | It meets every must-have requirement for you. | nothing | No factor qualifies |

“Skills” in the S1 sentences stands for every listed item: skills, credentials, languages and physical abilities. The worked results are in Section E.8.3.

### E.7 Hidden opportunities: reasons in plain words

The Hidden opportunities list (SC-V08) and the footer on SC-V02 cover the opportunities that fail G1, G2, G3, G4 or G6 for this PCC Connect (AC-27.4). Each entry gives the title, the organization and one sentence, for the first failed check in the order G1, G2, G3, G4, G6. Opportunities that are full, paused, expired, from an organization that is not approved, or already answered are not hidden opportunities and are not counted (G5), and neither are pairs that cannot be decided; those produce “Finish your profile to see more opportunities.”

**Table E-10. Hidden-reason sentences.**

| Check | Sentence | Filled in with | Example |
| --- | --- | --- | --- |
| G1 | You must be at least {age} to join this one. It starts on {date}. | The opportunity’s minimum age and its start date | You must be at least 21 to join this one. It starts on November 21. |
| G2 | It needs {items}, which your profile doesn’t list. | The required items the PCC Connect does not hold, alphabetical (capital letters ignored), each in curly double quotes: one, “A”; two, “A” and “B”; three or more, “A”, “B” and 2 more | It needs “Comfortable with outdoor work”, which your profile doesn’t list. |
| G3 | It asks for PCC Connects who are willing to do a background check, and your profile says you are not. | nothing | (same) |
| G4, season | It starts on {date}, but you are only free in {season}. | The start date; “the school year (September to May)” or “the summer (June to August)” | It starts on November 14, but you are only free in the summer (June to August). |
| G4, no free day | It happens on {days}, and none of those are days you are free. | The weekdays the event covers, in calendar order, joined by commas and “and” | It happens on Tuesday, and none of those are days you are free. |
| G4, time of day | It runs {when}, outside the times of day you chose. | One day: “9:00 am to 1:00 pm on Saturday”. Several days: “from Friday 5:00 pm to Sunday 12:00 pm” | It runs 9:00 am to 1:00 pm on Saturday, outside the times of day you chose. |
| G6, remote only | It is in person, and you chose remote only. | nothing | (same) |
| G6, in person only | It is remote, and you chose in person only. | nothing | (same) |
| G6, distance | It is {miles} miles away, farther than the {limit} miles you chose. | The rounded distance and the PCC Connect’s travel limit | It is 27.6 miles away, farther than the 10 miles you chose. |

**Which G4 sentence.** If the start date is outside the PCC Connect’s season, the season sentence; otherwise, if no day of the event is a day the PCC Connect ticked, the no-free-day sentence; otherwise the time-of-day sentence.

**Writing rules.**

- Dates are written as in “November 21”: month name and day, no year, no ordinal. Times use the 12-hour clock with lowercase am or pm. Miles have one decimal.
- Apostrophes and quotation marks are the curly characters shown. Item names are written exactly as stored, so “Valid driver's license” keeps its straight apostrophe from the pick-list. Tests compare after the normalization rule in Appendix C.
- The sentences name the posting’s requirement, never the PCC Connect’s age, date of birth or any other person’s data.
- Only the first failed check is shown. A PCC Connect who fixes it may then see another reason, because every profile change is evaluated again from the start.
- **Footer.** “{n} opportunities are hidden because they don’t meet a must-have requirement. See why” on SC-V02. With n = 1 the footer reads “1 opportunity is hidden because it doesn’t meet a must-have requirement. See why” **\[PROPOSED\]**. The count equals the number of entries on SC-V08. With none, the footer is not shown (AC-27.6).

### E.8 Worked examples (the golden world)

These examples are the contract for the engine (AC-11.7). They happen in an invented world: invented people and organizations, and invented ZIP codes 00001 to 00006 placed on one line of longitude so that the distances are easy to check. **Today is Monday, November 9, 2026 (Eastern).** The default weights (30 / 20 / 15 / 15 / 10 / 10) are used unless a table says otherwise. Every number below was produced by the reference calculation and then checked automatically by assertions; Codex must produce the same numbers and run the same checks against its own code (Section E.9). The two companion files are listed in Appendix E. Nothing in this world is real data. The automatic tests load it into a temporary database; it is never loaded into the live site.

#### E.8.1 The world

**Table E-11. ZIP codes used by the examples.** The program reads these from `zip_centroids`; ZIP code 00099 is deliberately missing (PCC Connect Zed).

| ZIP | Latitude | Longitude | Miles from 00001 | Miles from 00002 |
| --- | --- | --- | --- | --- |
| 00001 | 35.6000 | -77.3700 | 0.0 | 6.9 |
| 00002 | 35.5000 | -77.3700 | 6.9 | 0.0 |
| 00003 | 35.4553 | -77.3700 | 10.0 | 3.1 |
| 00004 | 35.4000 | -77.3700 | 13.8 | 6.9 |
| 00005 | 35.3000 | -77.3700 | 20.7 | 13.8 |
| 00006 | 35.9000 | -77.3700 | 20.7 | 27.6 |

**Table E-12. The five organizations.** Every organization is approved; its opportunities are at its own ZIP code.

| Organization | Cause | ZIP |
| --- | --- | --- |
| Riverbend Food Pantry | Hunger and food security | 00002 |
| Greenville Arts Council | Arts and culture | 00003 |
| Pitt Reading Partners | Youth and education | 00001 |
| Senior Link | Seniors and aging | 00001 |
| Coastal Trail Alliance | Environment and shared spaces | 00005 |

**Table E-13. Four fully described PCC Connects.** Priya is a copy of Maya who signed up five days later, to test the tie rule. Every PCC Connect ticked “I’m willing to complete a background check if a role requires one”.

| Item | Jordan | Maya | Luis | Priya |
| --- | --- | --- | --- | --- |
| Date of birth | 2001-03-14 | 2008-05-02 | 1990-01-20 | 2008-05-02 |
| ZIP code | 00001 | 00002 | 00004 | 00002 |
| Free days | Sat, Sun | Sat | Sat, Sun | Sat |
| Time bands | morning, afternoon | morning | any time | morning |
| Commitment types | one\_time, short\_term | one\_time | one\_time, short\_term, ongoing | one\_time |
| Season | `year_round` | `year_round` | `school_year` | `year_round` |
| Format, travel limit | `either`, 25 miles | `in_person`, 10 miles | `either`, 50 miles | `in_person`, 10 miles |
| Background-check box | willing (1) | willing (1) | willing (1) | willing (1) |
| Skills, credentials, languages, abilities ticked | CPR or First Aid certified; English; Event planning; Social media; Spanish | Can lift 25 pounds or more | Can lift 25 pounds or more; CPR or First Aid certified; Spanish | Can lift 25 pounds or more |
| Causes | Hunger and food security; Youth and education | Hunger and food security | Hunger and food security | Hunger and food security |
| Role types | Event support; Hands-on labor | Hands-on labor | Event support; Hands-on labor | Hands-on labor |
| Signed up | 2026-09-02 10:00 | 2026-09-15 14:00 | 2026-08-30 09:00 | 2026-09-20 14:00 |

**Table E-14. Twelve more PCC Connects.** Each is the “standard PCC Connect” except for what the last column says. The standard PCC Connect was born 1999-07-07, lives at ZIP 00002, is free on Saturdays at any hour, ticked the one-time commitment and the season `year_round`, chose the format `either` with a 25-mile limit, is willing to complete a background check, ticked no skills, and chose the cause Hunger and food security and the role type Hands-on labor.

| Name | Signed up | Differs from the standard PCC Connect by |
| --- | --- | --- |
| Ana | 2026-09-21 10:00 | nothing, except that an interest record for OP101 already exists |
| Tom | 2026-09-22 10:00 | no date of birth stored (an older profile) |
| Sam | 2026-09-23 10:00 | born 2007-12-01 |
| Zoe | 2026-09-24 10:00 | born 2005-11-15; ZIP 00001; ticked Valid driver's license |
| Nora | 2026-09-25 10:00 | season `summer` |
| Evan | 2026-09-26 10:00 | free in the evening only |
| Rae | 2026-09-27 10:00 | format `remote` only |
| Ben | 2026-09-28 10:00 | free Saturday and Sunday; format `in_person` only |
| Kim | 2026-09-29 10:00 | ZIP 00006; travel limit 10 miles |
| Dee | 2026-09-30 10:00 | background-check box: not willing (0); cause Youth and education; role type Mentoring |
| Lou | 2026-09-30 10:00 | background-check box: never answered (empty); cause Youth and education; role type Mentoring |
| Zed | 2026-10-02 10:00 | ZIP 00099 (not in the ZIP table) |

**Table E-15. The fourteen opportunities: what and where.** The place is the organization’s ZIP code.

| ID | Title | Organization | Role type | Commitment | Work mode | ZIP | Created |
| --- | --- | --- | --- | --- | --- | --- | --- |
| OP101 | Saturday Pantry Sorting | Riverbend Food Pantry | Hands-on labor | one\_time | on\_site | 00002 | 2026-10-20 10:00 |
| OP102 | Gallery Opening Setup | Greenville Arts Council | Event support | one\_time | on\_site | 00003 | 2026-10-22 09:30 |
| OP103 | Saturday Tutoring Table | Pitt Reading Partners | Mentoring | ongoing (repeats weekly) | on\_site | 00001 | 2026-10-25 08:00 |
| OP104 | Trail Cleanup Day | Coastal Trail Alliance | Hands-on labor | one\_time | on\_site | 00005 | 2026-10-24 08:00 |
| OP105 | Remote Newsletter Help | Senior Link | Marketing or design help | short\_term | remote | 00001 | 2026-10-26 12:00 |
| OP106 | Board Meeting Support | Riverbend Food Pantry | Event support | one\_time | on\_site | 00002 | 2026-10-27 08:00 |
| OP107 | Holiday Meal Packing | Riverbend Food Pantry | Hands-on labor | one\_time | on\_site | 00002 | 2026-10-28 08:00 |
| OP108 | Gallery Opening Setup, Second Shift | Greenville Arts Council | Event support | one\_time | on\_site | 00003 | 2026-10-23 09:30 |
| OP109 | Gallery Reception Cleanup | Greenville Arts Council | Event support | one\_time | on\_site | 00003 | 2026-10-22 09:30 |
| OP110 | Meal Delivery Driver | Senior Link | Hands-on labor | one\_time | on\_site | 00001 | 2026-10-30 08:00 |
| OP111 | Youth Mentor Day | Pitt Reading Partners | Mentoring | one\_time | on\_site | 00001 | 2026-10-29 08:00 |
| OP112 | Paused Sorting Shift | Riverbend Food Pantry | Hands-on labor | one\_time | on\_site | 00002 | 2026-10-31 08:00 |
| OP113 | Expired Sorting Shift | Riverbend Food Pantry | Hands-on labor | one\_time | on\_site | 00002 | 2026-10-31 09:00 |
| OP114 | Unapproved Organization Shift | Marsh Creek Helpers | Hands-on labor | one\_time | on\_site | 00002 | 2026-10-31 10:00 |

**Table E-16. The fourteen opportunities: when, what they ask for, and status.** Only the first occurrence is judged for OP103.

| ID | When | Must have | Nice to have | Status |
| --- | --- | --- | --- | --- |
| OP101 | Sat Nov 14, 9:00 am to 1:00 pm | — | Can lift 25 pounds or more; CPR or First Aid certified | active |
| OP102 | Sat Nov 21, 9:00 am to 1:00 pm | — | CPR or First Aid certified; Event planning; Photography or video; Social media | active |
| OP103 | Sat Nov 14, 10:00 am to 12:00 pm | — | Spanish; Tutoring | active |
| OP104 | Sat Nov 28, 8:00 am to 2:00 pm | required: Comfortable with outdoor work | — | active |
| OP105 | Sun Nov 15, 1:00 pm to 3:00 pm | — | Graphic design; Social media | active |
| OP106 | Tue Nov 17, 6:00 pm to 8:00 pm | — | — | active |
| OP107 | Sat Dec 19, 9:00 am to 12:00 pm | — | — | filled, no spot left |
| OP108 | Sat Nov 28, 9:00 am to 1:00 pm | — | CPR or First Aid certified; Event planning; Photography or video; Social media | active |
| OP109 | Sat Dec 5, 9:00 am to 1:00 pm | — | CPR or First Aid certified; Event planning; Photography or video; Social media | active |
| OP110 | Sat Nov 21, 10:00 am to 12:00 pm | minimum age 21, required: Valid driver's license | Driving or delivery | active |
| OP111 | Sat Dec 12, 10:00 am to 2:00 pm | background check required | — | active |
| OP112 | Sat Nov 14, 9:00 am to 1:00 pm | — | — | paused |
| OP113 | Sat Nov 14, 9:00 am to 1:00 pm | — | — | active, expiry date Nov 8 (passed) |
| OP114 | Sat Nov 14, 9:00 am to 1:00 pm | — | — | active, but the organization is not approved |

#### E.8.2 Arithmetic, schedule and distance cases

Tables E-4, E-5 and E-6 (cases S4-1 to S4-8, S6-1 to S6-7 and AR-1 to AR-12) belong to the golden set. Three results are traps for a program that rounds ordinary floating-point numbers: AR-3 must show 84.9 (a float rounding gives 84.8), AR-5 must show 69.9 (a float rounding gives 69.8), and Maya and Priya on OP101 must show 81.3 (a float rounding gives 81.2).

#### E.8.3 Case J1: Jordan opens Discover

Jordan (born March 14, 2001; ZIP 00001) opens Discover with the default weights. Seven opportunities pass every check. Three are hidden. OP107, OP112, OP113 and OP114 are closed (G5) and appear nowhere, not even as hidden.

**Table E-17. Jordan’s ranked list (case J1).**

| # | Opportunity | Fits S1 / S2 / S3 / S4 / S5 / S6 | Miles | Score | Label |
| --- | --- | --- | --- | --- | --- |
| 1 | OP101 Saturday Pantry Sorting | 50.0 / 100.0 / 100.0 / 100.0 / 100.0 / 72.4 | 6.9 | 82.2 | Good fit |
| 2 | OP111 Youth Mentor Day | 100.0 / 0.0 / 100.0 / 100.0 / 100.0 / 100.0 | 0.0 | 80.0 | Good fit |
| 3 | OP102 Gallery Opening Setup | 75.0 / 100.0 / 0.0 / 100.0 / 100.0 / 60.0 | 10.0 | 73.5 | Good fit |
| 4 | OP109 Gallery Reception Cleanup | 75.0 / 100.0 / 0.0 / 100.0 / 100.0 / 60.0 | 10.0 | 73.5 | Good fit |
| 5 | OP108 Gallery Opening Setup, Second Shift | 75.0 / 100.0 / 0.0 / 100.0 / 100.0 / 60.0 | 10.0 | 73.5 | Good fit |
| 6 | OP103 Saturday Tutoring Table | 50.0 / 0.0 / 100.0 / 100.0 / 0.0 / 100.0 | 0.0 | 55.0 | Possible fit |
| 7 | OP105 Remote Newsletter Help | 50.0 / 0.0 / 0.0 / 100.0 / 100.0 / 100.0 | remote | 50.0 | Possible fit |

OP102, OP109 and OP108 tie at 73.5. OP102 and OP109 were created in the same minute (October 22, 9:30 am), so the lower id comes first. OP108 was created a day later and comes after them although its id is lower than OP109’s: the creation time is compared before the id. The score of OP101 is (30 × 50 + 20 × 100 + 15 × 100 + 15 × 100 + 10 × 100 + 10 × 72.4) ÷ 100 = 82.24, shown as 82.2.

**Table E-18. The sentences shown on each card (case J1).** Strongest first, at most three.

| Opportunity | Sentences |
| --- | --- |
| OP101 | (1) It is the kind of help you chose: Hands-on labor. (2) You have 1 of the 2 skills it lists, including CPR or First Aid certified. (3) It supports a cause you chose: Hunger and food security. |
| OP111 | (1) It supports a cause you chose: Youth and education. (2) It happens when you are free. (3) The commitment fits what you chose: one-time event. |
| OP102 | (1) You have 3 of the 4 skills it lists, including CPR or First Aid certified. (2) It is the kind of help you chose: Event support. (3) It happens when you are free. |
| OP109 | (1) You have 3 of the 4 skills it lists, including CPR or First Aid certified. (2) It is the kind of help you chose: Event support. (3) It happens when you are free. |
| OP108 | (1) You have 3 of the 4 skills it lists, including CPR or First Aid certified. (2) It is the kind of help you chose: Event support. (3) It happens when you are free. |
| OP103 | (1) You have 1 of the 2 skills it lists, including Spanish. (2) It supports a cause you chose: Youth and education. (3) It happens when you are free. |
| OP105 | (1) You have 1 of the 2 skills it lists, including Social media. (2) It happens when you are free. (3) The commitment fits what you chose: short-term project. |

**Table E-19. Jordan’s hidden opportunities (case J1).** The footer on Discover reads “3 opportunities are hidden because they don’t meet a must-have requirement. See why”.

| Opportunity | Organization | Check | Sentence |
| --- | --- | --- | --- |
| OP104 Trail Cleanup Day | Coastal Trail Alliance | G2 | It needs “Comfortable with outdoor work”, which your profile doesn’t list. |
| OP106 Board Meeting Support | Riverbend Food Pantry | G4 | It happens on Tuesday, and none of those are days you are free. |
| OP110 Meal Delivery Driver | Senior Link | G2 | It needs “Valid driver's license”, which your profile doesn’t list. |

#### E.8.4 Cases J2 and J3: same PCC Connect, other weights

**Table E-20. Jordan’s list with the weights 40 / 20 / 10 / 10 / 10 / 10 (case J2) and with weights that add up to 95 (case J3).** The fits are the same as in Table E-17; only the weights differ. Case J3 uses 30 / 20 / 15 / 15 / 10 / 5.

| J2 rank | Opportunity | J2 score | J2 label | Position in J3 (every score unavailable) |
| --- | --- | --- | --- | --- |
| 1 | OP111 Youth Mentor Day | 80.0 | Good fit | 7 |
| 2 | OP101 Saturday Pantry Sorting | 77.2 | Good fit | 1 |
| 3 | OP102 Gallery Opening Setup | 76.0 | Good fit | 2 |
| 4 | OP109 Gallery Reception Cleanup | 76.0 | Good fit | 3 |
| 5 | OP108 Gallery Opening Setup, Second Shift | 76.0 | Good fit | 4 |
| 6 | OP103 Saturday Tutoring Table | 50.0 | Possible fit | 5 |
| 7 | OP105 Remote Newsletter Help | 50.0 | Possible fit | 6 |

Case J2: OP111 moves to first place (80.0) and OP101 falls to second (77.2). Skills now count for 40 and OP111 lists no items, so its skills fit is 100, while OP101’s is 50; cause and schedule count for 10 each. The three Gallery postings tie again at 76.0 and keep the order of the tie rule. Case J3: the weights are not valid, so every pair stays eligible and shows “Score unavailable”, with no label, no sentences and no bars **\[PROPOSED\]**, in the order of creation time and then id (OP101, OP102, OP109, OP108, OP103, OP105, OP111). Nothing is hidden or reordered otherwise.

#### E.8.5 Cases OL1 and OL2: the organization’s side of OP101

Riverbend Food Pantry reviews PCC Connects for OP101 (Saturday Pantry Sorting, Saturday November 14, 9:00 am to 1:00 pm, ZIP 00002, nice to have: CPR or First Aid certified, and Can lift 25 pounds or more). All sixteen PCC Connects are evaluated. Ana has already expressed interest.

**Table E-21. Suggested PCC Connects for OP101 (case OL1).**

| # | PCC Connect | Signed up | Fits S1 / S2 / S3 / S4 / S5 / S6 | Score | Label |
| --- | --- | --- | --- | --- | --- |
| 1 | Luis | 2026-08-30 09:00 | 100.0 / 100.0 / 100.0 / 100.0 / 100.0 / 86.2 | 98.6 | Excellent fit |
| 2 | Jordan | 2026-09-02 10:00 | 50.0 / 100.0 / 100.0 / 100.0 / 100.0 / 72.4 | 82.2 | Good fit |
| 3 | Maya | 2026-09-15 14:00 | 50.0 / 100.0 / 100.0 / 75.0 / 100.0 / 100.0 | 81.3 | Good fit |
| 4 | Priya | 2026-09-20 14:00 | 50.0 / 100.0 / 100.0 / 75.0 / 100.0 / 100.0 | 81.3 | Good fit |
| 5 | Sam | 2026-09-23 10:00 | 0.0 / 100.0 / 100.0 / 100.0 / 100.0 / 100.0 | 70.0 | Good fit |
| 6 | Ben | 2026-09-28 10:00 | 0.0 / 100.0 / 100.0 / 100.0 / 100.0 / 100.0 | 70.0 | Good fit |
| 7 | Zoe | 2026-09-24 10:00 | 0.0 / 100.0 / 100.0 / 100.0 / 100.0 / 72.4 | 67.2 | Possible fit |
| 8 | Dee | 2026-09-30 10:00 | 0.0 / 0.0 / 0.0 / 100.0 / 100.0 / 100.0 | 35.0 | Possible fit |
| 9 | Lou | 2026-09-30 10:00 | 0.0 / 0.0 / 0.0 / 100.0 / 100.0 / 100.0 | 35.0 | Possible fit |

Ties: Maya and Priya (81.25 exactly, shown as 81.3) are ordered by sign-up time; Sam and Ben (70.0) by sign-up time; Dee and Lou (35.0) signed up in the same minute, so the lower id comes first. Luis signed up first of all, but order is by score first. Zoe’s distance fit is 72.4 (6.9 miles of 25).

**Table E-22. PCC Connects not in Table E-21, and why.** The organization is not told any of these reasons.

| PCC Connect | Why not suggested |
| --- | --- |
| Ana | Has already expressed interest, so not suggested again; see Table E-23. |
| Tom | G1 cannot be decided: no date of birth is stored. |
| Nora | G4 fails (season): free only in the summer; the shift is on November 14. |
| Evan | G4 fails (time of day): free only in the evening; the shift is 9:00 am to 1:00 pm. |
| Rae | G6 fails (format): chose remote only; the shift is in person. |
| Kim | G6 fails (distance): ZIP 00006 is 27.6 miles away and the travel limit is 10. |
| Zed | G6 cannot be decided: ZIP 00099 is not in the ZIP table. |

**Table E-23. Pairs that already have a record, checked on their own (case OL2).** The “new” half of G5 is not applied.

| PCC Connect and record | Result | Score | What the organization sees |
| --- | --- | --- | --- |
| Ana, who expressed interest in OP101 | pass | 70.0 Good fit | Shown on the organization’s screen, marked as interested |
| Nora, who expressed interest in OP101 and then changed the season to summer | fail G4 | — | Not shown (Table D-5) |
| Tom, who expressed interest in OP101 and has no date of birth | undecided G1 | — | Not shown and cannot be accepted |
| Ana, who expressed interest in OP107, which has since filled | closed G5 | — | Not shown |

#### E.8.6 Gate cases and wording cases

**Table E-24. One pair at a time.** The sentence is the one the PCC Connect would read on the hidden list; for “undecidable” and “closed” results nothing is shown to anyone.

| Case | PCC Connect | Opportunity | Result | Check | Sentence shown |
| --- | --- | --- | --- | --- | --- |
| G-1 | Sam | OP110 | excluded | G1 | You must be at least 21 to join this one. It starts on November 21. |
| G-2 | Zoe | OP110 | passes | — | — |
| G-3 | Jordan | OP104 | excluded | G2 | It needs “Comfortable with outdoor work”, which your profile doesn’t list. |
| G-4 | Dee | OP111 | excluded | G3 | It asks for PCC Connects who are willing to do a background check, and your profile says you are not. |
| G-5 | Nora | OP101 | excluded | G4 | It starts on November 14, but you are only free in the summer (June to August). |
| G-6 | Jordan | OP106 | excluded | G4 | It happens on Tuesday, and none of those are days you are free. |
| G-7 | Evan | OP101 | excluded | G4 | It runs 9:00 am to 1:00 pm on Saturday, outside the times of day you chose. |
| G-8 | Rae | OP101 | excluded | G6 | It is in person, and you chose remote only. |
| G-9 | Ben | OP105 | excluded | G6 | It is remote, and you chose in person only. |
| G-10 | Kim | OP101 | excluded | G6 | It is 27.6 miles away, farther than the 10 miles you chose. |
| G-11 | Tom | OP101 | undecidable | G1 | — |
| G-12 | Lou | OP111 | undecidable | G3 | — |
| G-13 | Zed | OP101 | undecidable | G6 | — |
| G-14 | Tom | OP104 | excluded | G2 | It needs “Comfortable with outdoor work”, which your profile doesn’t list. |
| G-15 | Jordan | OP107 | closed | G5 | — |
| G-16 | Jordan | OP112 | closed | G5 | — |
| G-17 | Jordan | OP113 | closed | G5 | — |
| G-18 | Jordan | OP114 | closed | G5 | — |
| G-19 | Zoe (born Nov 21) | OP110 | passes | — | — |
| G-20 | Zoe (born Nov 22) | OP110 | excluded | G1 | You must be at least 21 to join this one. It starts on November 21. |

Notes. G-2, G-19 and G-20 test the age rule: Zoe is 20 on November 9 and turns 21 on November 15, so Zoe is 21 on the start date and passes; a PCC Connect born on November 21, 2005 turns 21 on the start date itself and passes; one born a day later is 20 and fails. G-1: Sam also lacks the driver’s license, but the first failed check in the order G1, G2, G3, G4, G6 is the one shown. G-14: Tom’s date of birth is missing (G1 cannot be decided) but OP104 asks for an item Tom does not hold, so G2 fails and the pair is excluded with that sentence; a failed check outranks an undecidable one. G-15 to G-18: a pair that is filled, paused, expired or from an organization that is not approved is closed and is not counted as hidden.

**Table E-25. Wording cases.**

| Case | Pair | Check | Sentence shown |
| --- | --- | --- | --- |
| W-1 | A PCC Connect free Friday mornings only; an event from Friday 5:00 pm to Sunday 12:00 pm | G4, time of day | It runs from Friday 5:00 pm to Sunday 12:00 pm, outside the times of day you chose. |
| W-2 | Sam; an opportunity that requires Accounting or bookkeeping and CPA | G2, two items | It needs “Accounting or bookkeeping” and “CPA”, which your profile doesn’t list. |
| W-3 | Sam; an opportunity that requires four items Sam does not hold (Accounting or bookkeeping, CPA, Legal knowledge, Licensed attorney) | G2, four items | It needs “Accounting or bookkeeping”, “CPA” and 2 more, which your profile doesn’t list. |

#### E.8.7 What the examples cover

**Table E-26. Rules and the cases that test them.**

| Rule | Cases |
| --- | --- |
| G1 age on the start date | G-1, G-2, G-19, G-20, and G-11 (cannot be decided) |
| G2 required items | G-3, G-14, W-2, W-3 |
| G3 background check | G-4, G-12 |
| G4 season, day and time of day | G-5, G-6, G-7, W-1, S4-1 to S4-8 |
| G5 open and new | G-15 to G-18 (closed), Ana in Table E-22 and Table E-23 |
| G6 format, distance and missing ZIP | G-8, G-9, G-10, G-13, S6-1 to S6-7 |
| Exact arithmetic and one-decimal rounding | AR-1 to AR-12; Maya and Priya in Table E-21 |
| Fit labels at the edges | AR-2, AR-3, AR-4, AR-5, AR-7, AR-8 |
| Order and every tie rule | OP102, OP109 and OP108 in Table E-17; Maya and Priya, Sam and Ben, Dee and Lou in Table E-21 |
| Weights | Cases J2 and J3, AR-9, AR-10 |
| Sentences on cards | Table E-18 |
| Hidden list and its sentences | Table E-19, Table E-24 |
| The organization’s side | Tables E-21, E-22 and E-23 |

Each matching test in Section K names the case ids it uses in its Inputs column, so a failing test points to one row in this section.

### E.9 How Codex builds and checks the engine

**Files.**

- `app/matching.py` holds every rule in this section. It uses only the Python standard library (`fractions`, `decimal`, `math`, `datetime`, `dataclasses`) and never touches the database, the web framework, the network, the clock or a random generator.
- `app/match_data.py` is the only code that reads the database for matching. It builds the plain input objects of Table E-27 with a fixed number of queries (never one query per pair) and hands them to `matching.py`.
- Routes and templates call these two modules and show what comes back. No other file computes or changes a score, a label, an order or a sentence.

**Table E-27. What the loader passes in.** The names are those of the reference file, so the golden test runs unchanged. Section H gives the exact columns.

| Object and field | Type | Meaning and source |
| --- | --- | --- |
| `PCC Connect.id` | integer | The PCC Connect profile id (`v_match_PCC Connects.PCC Connect_id`) |
| `PCC Connect.first_name` | text | First name; shown only on the organization’s card |
| `PCC Connect.created_at` | text, `YYYY-MM-DDTHH:MM:SS` | When the account was created; the tie-break of E.5 (Section H adds it to the view) |
| `PCC Connect.birth_date` | date or none | Used for G1 only; none for older profiles |
| `PCC Connect.zip` | text | `zip_code` |
| `PCC Connect.days`, `times`, `commitments` | sets of codes | Table E-1; an empty `times` means any hour |
| `PCC Connect.season`, `fmt`, `travel` | text, text, integer | `seasonality`, `format`, `travel_miles` |
| `PCC Connect.consent` | 1, 0 or none | The background-check box |
| `PCC Connect.skills`, `causes`, `roles` | sets of pick-list names | Active items from `profile_terms` |
| `Opportunity.id`, `title`, `org` | integer, text, text | The posting and its organization’s name |
| `Opportunity.org_causes` | set of names | The organization’s causes (active items) |
| `Opportunity.role`, `commitment`, `work_mode`, `recurrence` | text | Role type name; Table E-1 codes |
| `Opportunity.start`, `end` | local date-time | Eastern, no offset |
| `Opportunity.zip` | text | The place |
| `Opportunity.min_age`, `background_check` | integer, 0 or 1 | 18 or more; the box on the posting |
| `Opportunity.required`, `preferred` | sets of names | Active items from `opportunity_terms` |
| `Opportunity.created_at` | text | When the posting was first saved |
| `Opportunity.spots_left` | integer | Spots minus confirmed connections |
| `Opportunity.status`, `org_approved`, `expires_on` | text, yes/no, date or none | Anything but `active`, an unapproved organization, or a passed expiry date closes the pair (G5) |

**Table E-28. Functions in `app/matching.py`.** The golden test calls them by these names.

| Function | Gives |
| --- | --- |
| `round_half_up_tenths(x)` | Whole tenths from an exact fraction of a point, rounded half up |
| `fmt_tenths(t)`, `fmt_fit(x)` | Text with one decimal (822 becomes “82.2”) |
| `label(t)` | Excellent, Good or Possible, using the two cut-offs of Table E-7 |
| `haversine_miles(zip_a, zip_b)` | The rounded distance, as a decimal with one decimal |
| `gates(v, o, zips, today)` | The status (closed, fail, undecided or pass), the first failed check, its sentence and the miles |
| `fits(v, o, miles)` | The six exact fits |
| `weights_valid(w)`, `exact_score(f, w)`, `score_tenths(f, w)` | The checks and arithmetic of E.4; the score is none when the weights are not valid |
| `reasons(...)` | Up to three sentences (E.6) |
| `evaluate_pair(v, o, zips, w, today)` | One pair on its own, without the “new” half of G5 |
| `PCC Connect_list(v, opps, zips, w, answered, today)` | The ranked cards, the hidden entries and the pairs that need a finished profile |
| `organization_list(o, vols, zips, w, answered, today)` | The ranked suggestions and the reason each other PCC Connect is absent |

The weights are a dictionary with the six criterion names exactly as `matching_rules.criterion` stores them: `skills`, `role_type`, `cause`, `schedule`, `commitment`, `distance`.

**Rules for the code.**

1. Scores are integers or `Fraction` values. The only floating-point step is inside the distance; its result becomes decimal text at once. `round()` is never applied to a float in `matching.py`.
2. The caller passes `today` (the current date in Eastern time). The module never reads the clock.
3. Sorting uses the explicit keys of E.5.
4. Nothing is cached between requests. The weights are read on every request, so a saved change applies at once (UC-ADM-04).
5. The loader passes only accounts that are active, email-confirmed, not deactivated, not deleted and not hidden by moderation, and only postings that are not deleted or hidden. Turned-off pick-list items are removed from every set first (AC-10.6).
6. Dates and times arrive as Eastern local values, so the engine converts nothing (E.2).

**Table E-29. Where each call is made.**

| Moment | Call | Then |
| --- | --- | --- |
| Discover (SC-V02) and Hidden opportunities (SC-V08) | `PCC Connect_list` for the signed-in PCC Connect against every active, approved, unexpired posting; `answered` holds the postings the PCC Connect already has a record for | Show the ranked cards, the footer count and, if any pair needs a finished profile, the message of E.2 |
| Review PCC Connects (SC-O03) | `organization_list` for the suggestions, and `evaluate_pair` for each PCC Connect who has expressed interest | Merge in the order of E.5; show only pairs that pass |
| A person expresses interest, accepts or confirms | `evaluate_pair` on fresh data inside the same database transaction | If the pair does not pass, refuse as FR-12 says; otherwise store `match_score_tenths` with the response |
| An active posting is saved | `organization_list` for that posting | Create N4 for each listed PCC Connect who has none for it yet; an error here is logged and never undoes the save |

**Checks Codex must run.**

1. **Golden test.** Port the companion `golden_world.py` into `tests/test_matching_golden.py`, changing only its import so that it uses `app.matching`. It builds the world of Section E.8 and checks its results with assertions; it must end with “ALL ASSERTIONS PASSED”.
2. **Random comparison.** A second test builds 500 random pairs with the fixed seed 4173 and checks that `app.matching` and the reference `matching_ref.py` agree on the status, the first failed check, the sentence, the six fits and the score of every pair. If they disagree on anything, `app.matching` is wrong.
3. **Screen check.** A third test loads the golden world into a temporary database through the real tables and checks that SC-V02 for Jordan and SC-O03 for OP101 show the orders, scores and sentences of Tables E-17 to E-23, which proves that the loader and the screens add nothing of their own.
4. **Code search.** `round(` does not appear in `app/matching.py`, and its imports are standard-library modules only.
5. **Section K.** Every TC-MAT test passes.

## F. Interface

Prototype D is the interface the client chose **\[CLIENT\]** **\[TEAM D12\]**. This section turns it into screens that can be built and tested: how to read the section (F.1), the look (F.2), the frame every page shares (F.3), the accessibility rules (F.4), the shared parts (F.5), a list of all 45 screens (F.6), and one entry for each screen (F.7 to F.11). Where Prototype D disagrees with an approved decision or a requirement, the requirement wins; Table F-12 (F.12) lists every difference.

### F.1 How to read this section

- **Prototype D.** It is a clickable picture titled “PCC Connect Together” (phone and computer layouts, sample data, nothing saved). It has no sign-in, no organization sign-up form and no notifications page. This section keeps its look and layout and adds what is missing. The words on the prototype are not binding; the words in this section are.
- **Screen entries.** Each entry starts with a line of facts (who can open it, the address, requirements, use cases, whether Prototype D shows it, and the state of the built slice 1). Then come **Shows**, **Actions**, **States and messages**, **Layout** and **Notes**.
- **Exact text.** Text in curly double quotes, like “Thanks. We’ll tell the organization.”, is the exact text the screen shows; tests compare it (after the curly-quote rule in Appendix C). Text in {braces} is filled in by the system. Text without quotes describes what to show; Codex words it in plain language and follows the word list in Appendix C (BR-17).
- **Slice 1.** “Built” means the page already exists in the application delivered in slice 1 (sign-up, sign-in, email confirmation, password reset, two-step sign-in, the PCC Connect profile steps, the organization profile, organization approval, users, pick-lists). “Rework” means it exists but must change to match this section. “New” means it does not exist yet. Codex keeps what is built and tested and changes only what this section says.
- **Server-built pages.** Every page is HTML built on the server (Flask and Jinja2) and every form is an ordinary form post, so every action works with JavaScript turned off. JavaScript is used only for the conveniences in Table F-4, each of which has a plain equivalent. Every action that changes data is a POST with a CSRF token; opening a page never changes anything, except the two email links described in Section I.5. The server enforces every rule; hiding a button is never the only protection (Section C.8).
- **Standard messages.** “Standard failure” and “standard not-allowed” mean the two messages defined in D.1. A page that does not exist for the person (for example another organization’s opportunity) gives the not-allowed page with status 403, and an address that does not exist gives “Page not found” (404).
- **Words people see.** The product name comes from Site details (FR-36) and starts as “PCC Connect”. “Pitt County Cares” is written in full on the header and “PCC” elsewhere.

### F.2 Look and feel

The look is Prototype D’s **\[TEAM D12\]**: navy header and text, amber for the main action and badges, white cards on a pale background, rounded corners, large readable type, and a circular score ring. Slice 1 already has a stylesheet (`static/css/site.css`) with the tokens below, written for phones first. Codex keeps its structure and changes only the main-action colour from green to amber **\[PROPOSED\]**; green stays for success and approval. No outside fonts, images, scripts or style sheets are loaded: the content security policy allows only this site (Section I).

**Table F-1. Design tokens.**

| Token | Value | Used for | Contrast check |
| --- | --- | --- | --- |
| `--ink` | #16314B (navy) | Text, headings, header | 13.3 : 1 on white, 12.4 : 1 on the page background |
| `--ink-soft` | #46586B | Help text, secondary text | 7.3 : 1 on white |
| `--bg` | #F5F7F9 | Page background | — |
| `--card` | #FFFFFF | Cards, forms, header | — |
| `--line` | #B8C4CF | Card borders (decoration only); input borders use #5A6B7D | #5A6B7D is 5.5 : 1 on white |
| `--accent` | #F5B82E (amber) **\[PROPOSED\]** | Main button fill, badges, selected tab | Navy text on amber 7.5 : 1 |
| `--accent-ink` | #16314B | Text on amber | as above |
| `--positive` | #0F6E5A (green) | “Connected”, “Approved”, success messages | White on green 6.2 : 1 |
| `--link` and `--focus` | #0B5A8C | Links, the 3 px focus ring | 7.4 : 1 on white |
| `--danger` | #A3231B | Errors, destructive buttons | 7.5 : 1 on white |
| `--radius` | 8 px | Cards, buttons, inputs | — |

- **Type.** The system font stack, line height 1.6. The base size is 18 px on a phone and 19 px from 640 px wide. Headings 28 px (page title), 21 px, 18 px at the base size. The three text-size buttons (F.3) multiply every size by 1, 1.25 or 1.5.
- **Buttons.** Main: amber fill, navy text, bold, at least 48 px high. Secondary: white fill, navy text, 2 px navy border. Destructive: red fill, white text. Every button has a text label; icons never stand alone.
- **Cards.** White, 1 px border, 8 px corners, 20 px padding, 20 px apart.
- **Score ring.** A circular progress mark with the score in the middle (for example “94.5”), drawn with CSS or inline SVG; the number is text, the ring is decoration.
- **Tone.** Civic and professional (BR-17): no hearts, flames, swipe gestures, dating or social-media wording or effects. One card at a time is only a layout. Nothing moves except what the person causes.

### F.3 The frame every page shares

Every page, public or signed in, is built from the same frame, top to bottom.

1. **Skip link.** First on the page: “Skip to main content”.
2. **Call PCC bar.** “Prefer to talk to someone? Call PCC: {phone}”, with the phone number as a call link. It shows on every page (AC-39.1), with the number from Site details (FR-36). On a phone it is one line above the header.
3. **Header.** The product name with “by Pitt County Cares”; the three text-size buttons “A”, “A”, “A” (spoken as “Text size: standard”, “Text size: large”, “Text size: largest”; the current one is marked); then, for a visitor, “Sign in” and “Start sign-up”; for a signed-in person, the bell (PCC Connects and organizations only) with “Notifications” and the unread count, “Account” and “Sign out”. The text size is kept in a small cookie named `pcc_text` (1, 2 or 3; no personal data), set by a form, so it works without JavaScript and applies to the next page too (AC-39.2).
4. **Messages.** Success, information and error messages appear under the header and are announced to screen readers.
5. **Banners.** “Please confirm your email address. We sent a link to {email}.” with a “Send the link again” button, until the address is confirmed; the organization banners of FR-29 on O01 and O02.
6. **Main.** The page content, with one `h1`.
7. **Tab bar (phones).** The signed-in navigation of Table F-2 at the bottom of the screen.
8. **Footer.** “PCC does not screen or vet PCC Connects or organizations. Organizations are responsible for their own screening and supervision.”, the links “Terms of use” and “Privacy”, and “Need help? Call PCC at {phone}.”

**Table F-2. Navigation by role.**

| Role | Items, in order | Badge | Phone tab bar |
| --- | --- | --- | --- |
| Visitor | “Sign in”, “Start sign-up” in the header; “Register an organization” on the landing, sign-in and sign-up pages | — | None |
| PCC Connect | Home (SC-V01), Discover (V02), Saved (V03), Connections (V04), Profile (V06) | Saved: number of saved items. Home: unread notices | The same five |
| Organization (approved) | Home (O01), Opportunities (O02), Review PCC Connects (O03), Post an opportunity (O04), Connections (O06), Organization (O05) | Review PCC Connects: PCC Connects who expressed interest and wait for an answer. Home: unread notices | Home, Opportunities, Review, Post, Connections. Organization details are a Home tile and a link on Account |
| Organization (not approved) | “Waiting for approval” (P12) and Account only | — | None |
| Administrator | Home (A01), Approvals (A02), Attention (A04), Reports (A05), Matching (A07), Users (A08), Moderation (A10), Pick-lists (A11), Export (A06), Activity log (A12), Backups (A13), Site details (A14) | Approvals: organizations waiting | Home, Approvals, Attention, Reports, More (goes to the tool list on Home) |

- **Breakpoints.** Phone: under 640 px, one column, tab bar. Tablet: 640 to 1023 px, one wide column, navigation in the header. Computer: 1024 px and wider, a left navigation column and content up to 62 rem wide, and the side panels named in the screen entries.
- **Current page.** The current navigation item is marked in words for screen readers and by weight and an underline, not by colour alone.
- **Signed-out and wrong-role visitors.** A signed-out visitor who opens a signed-in page is sent to Sign in and returned to the page afterwards (only to pages on this site). A signed-in person who opens a page of another role gets the standard not-allowed page.
- **Administrators receive no notices** in release 1 (none of N1 to N10 is addressed to them), so they have no bell.

### F.4 Accessibility and phone use

The client asked for pages that older users can read and that work on phones **\[CLIENT\]**, and the target is WCAG 2.1 level AA (NFR-10) **\[COURSE\]**. The rules below are written so that each can be checked; Section K cites them by number (TC-UI tests).

**Table F-3. Interface rules.**

| ID | Rule | How it is checked |
| --- | --- | --- |
| UI-01 | **Contrast.** Text is at least 4.5 : 1 against its background (3 : 1 for text of 24 px and larger), and buttons, input borders and the focus ring are at least 3 : 1. The tokens in Table F-1 meet this. | An automated contrast check on every screen at both text sizes, plus the token table |
| UI-02 | **Keyboard.** Everything can be done with the keyboard alone. The tab order follows the reading order, nothing traps focus, and the focus ring (3 px, never removed) is always visible. | A keyboard walk of the main journeys (Section K) |
| UI-03 | **Touch targets.** Buttons, links in lists, tabs, checkboxes and radio buttons are at least 44 × 44 px with 8 px between neighbours **\[PROPOSED\]** (stricter than the AA minimum). | Measured on a 360 px wide phone |
| UI-04 | **Text size and zoom.** The A A A buttons give 1×, 1.25× and 1.5× text. At 200% browser zoom, and at the largest text size on a 320 px wide screen, nothing is cut off or overlaps and there is no sideways scrolling of the page (a data table may scroll inside its own box). | Manual check at 320 px and 1280 px |
| UI-05 | **Labels.** Every field has a visible label joined to it. Groups of checkboxes or radio buttons sit in a fieldset with a legend. A placeholder never replaces a label. Required fields say “(required)” and optional ones “(optional)” in words. | Automated scan plus review of each form |
| UI-06 | **Errors.** A form with problems comes back with a summary at the top headed “There is a problem”, with a link to each field; keyboard focus moves to the summary. Each field shows its own message next to it with a warning mark and words, is marked invalid for screen readers and is joined to its message. What the person typed is kept, except passwords. | One failing submission per form |
| UI-07 | **Meaning in words.** Colour is never the only sign. Every status chip, badge, fit label and score says what it means in text (“Excellent fit”, “Connected”, “Waiting for organization”). The score ring is decoration; the number beside it is text. Bars show their number. | Review with colour removed |
| UI-08 | **Structure.** One `h1` per page, headings in order, landmarks (header, navigation with a name, main, footer), a skip link, a different page title for each page (written “{Page} – {product name}”), and tables with header cells and a caption. | Automated scan |
| UI-09 | **Language.** `lang="en"`; short sentences and everyday words, aiming at about an eighth-grade reading level **\[PROPOSED\]**; dates written “November 21”, times “9:00 am”, miles with one decimal. | Review against the Appendix C word list |
| UI-10 | **No surprises.** No pop-up boxes (every confirmation is a page), no automatic refresh, no moving or flashing content, and animation respects the “reduce motion” setting. A session ends only after 12 hours and sign-in returns the person to the page. | Review; TC-UI |
| UI-11 | **Forms on phones.** Fields use the right keyboard (email, number pad for ZIP and phone, date) and the right autofill hint (name, email, telephone, postal code, new or current password). Pasting into any field is allowed. Text fields are at least 18 px so phones do not zoom. | Manual check on a phone |
| UI-12 | **Phone layout.** No sideways scrolling at 320 px in portrait or landscape; the Call PCC number dials when tapped; the tab bar never covers a button. | Manual check |
| UI-13 | **Screen readers.** Messages are announced; the logo has the text “{organization name} logo”; initials in place of a logo are hidden from screen readers; the Discover counter is text (“Opportunity 1 of 6”); the “A A A” buttons say what they do and which is current. | A pass with a screen reader (VoiceOver or NVDA) on sign-up, Discover and Review PCC Connects |
| UI-14 | **A way without the screen.** Every page shows the Call PCC bar. PCC can sit with a person and enter the sign-up form with them; there is no separate phone sign-up in release 1 (Table F-12, item 3). | Review |
| UI-15 | **No JavaScript needed.** With scripts turned off every form can be submitted and every page read. | Run the main journeys with scripts off |
| UI-16 | **Automated scan.** An accessibility scan reports no serious or critical problems on any screen at 320 px and 1280 px. | Section K, TC-UI |

### F.5 Shared parts

These parts appear on several screens. Each screen entry names the part and adds only what is different.

**Table F-4. Shared parts.**

| Part | Where | What it is |
| --- | --- | --- |
| Call PCC bar | Every page | F.3. |
| Text-size buttons | Header | F.3. A small form per button; no JavaScript. |
| Bell | Header (PCC Connects, organizations) | The word “Notifications” and the unread count in a badge; links to S01. A count of zero shows no badge. |
| Message | Under the header | Success (green), information (blue) or error (red) box with the message in words. |
| Error summary | Top of a form that came back with problems | UI-06. |
| Confirm page | Withdraw, delete, remove, reject, permanent deletion | A page, never a pop-up. The heading says what will happen. If it cannot be undone it says “This cannot be undone.” The main button is red and named for the action (“Withdraw from this opportunity”); beside it is a “Cancel” link that changes nothing. Opening the page changes nothing; pressing the button is the POST. |
| Choice group | Causes, roles, skills, days, commitments | Checkboxes (many) or radio buttons (one) drawn as large tappable cards or chips with the label inside; a selected one has a border and a tick as well as colour. Skills are grouped under Professional, Credentials, Languages, Physical and Hands-on headings (Appendix B). |
| Step indicator | Sign-up wizard | “Step {n} of 6”, the step name, a progress bar, and “About {m} min left” where m is 10, 8, 6, 5, 3, 1 for steps 1 to 6 **\[PROPOSED\]**. |
| Fit label and score | Cards | The score with one decimal in the ring (“94.5”) and the label beside it in words: “Excellent fit”, “Good fit” or “Possible fit” (Table E-7). For a pair with no score the text “Score unavailable” replaces both. |
| Status chip | Lists | A rounded label with the status in words (Tables D-2 to D-5): for opportunities “Active”, “Paused”, “Filled”, “Expired”; for organizations “Waiting for approval”, “Approved”, “Rejected”; for connections the six states of FR-14. |
| Contact panel | V05, O06 | After a connection only, exactly the fields of Table C-1, labelled; the email and phone are links that open the mail or phone app. |
| What happens next | V05, O06 | The next-steps text for the role, from Appendix C. |
| Empty state | Any list | One sentence saying why the list is empty and, where there is one, the next action as a button. |
| Pager | Long lists | “Previous”, “Page {n} of {m}”, “Next”. Notifications show 20 a page; users 25, activity log 50, backups 50 **\[PROPOSED\]**. |
| Data table | Administrator screens | A real table with a caption and header cells. On a phone it scrolls inside its own box. |
| Disclosure | “See how the match score is calculated”, “More about this opportunity” | The native details and summary elements, closed at the start. They need no JavaScript. |
| Small scripts | `static/js/site.js` only | (1) Move focus to the error summary (built). (2) Show the running total of the six weights on A07. (3) “Show password” on password fields. (4) Disable a button after it is pressed, so a double press sends one request. Each has a plain equivalent (the server checks the total; the password stays hidden; the server ignores a repeat). No inline scripts or styles, because the content security policy forbids them. |

### F.6 The 45 screens

**Table F-5. Screen inventory.** Prototype D: Yes (shown), Part (shown as a modal or in part), No (not in the prototype). Slice 1: Built, Rework or New (F.1).

| ID | Screen | Who | Address | Requirements | Prototype D | Slice 1 |
| --- | --- | --- | --- | --- | --- | --- |
| SC-P01 | Landing | Anyone | `/` | FR-39 | Yes | Rework |
| SC-P02 | Terms of use | Anyone | `/terms` | FR-39 | Part | Rework |
| SC-P03 | Privacy | Anyone | `/privacy` | FR-39 | Part | Rework |
| SC-P04 | Sign in | Visitor | `/account/login` | FR-22 | No | Built |
| SC-P05 | Two-step code | After a correct password | `/account/mfa/verify` | FR-23 | Part | Built |
| SC-P06 | Forgot password | Visitor | `/account/forgot` | FR-22 | No | Built |
| SC-P07 | Reset password | Visitor with a link | `/account/reset/{token}` | FR-22 | No | Built |
| SC-P08 | PCC Connect sign-up wizard (6 steps) | Visitor, then PCC Connect | `/account/signup/PCC Connect` (step 1); `/PCC Connect/profile/like`, `willing`, `can`, `when` (steps 2 to 5); `/PCC Connect/profile/review` (step 6) | FR-06, FR-10, FR-22 | Yes | Rework |
| SC-P09 | Organization sign-up | Visitor | `/account/signup/organization` | FR-01, FR-22 | No | Rework |
| SC-P10 | Check your email | Newly registered person | `/account/check-email` | FR-01, FR-06, FR-22 | No | New |
| SC-P11 | Email confirmed or link problem | Anyone with a link | `/account/verify/{token}` | FR-22, FR-31 | No | Built |
| SC-P12 | Waiting for PCC approval | Organization not yet approved | `/organization` | FR-01, FR-16 | No | Rework |
| SC-S01 | Notifications | PCC Connect, organization | `/notifications` | FR-25 | No | New |
| SC-S02 | Account | Any signed-in person | `/account/settings` and its sub-pages | FR-22, FR-23, FR-26, FR-30 | No | Rework |
| SC-S03 | Two-step set-up | Organization, administrator | `/account/mfa/setup` | FR-23 | Part | Built |
| SC-S04 | Error pages | Anyone | any address | FR-39 | No | Rework |
| SC-V01 | Home | PCC Connect | `/PCC Connect` | FR-08 | Yes | Rework |
| SC-V02 | Discover | PCC Connect | `/PCC Connect/discover?n={k}` | FR-08, FR-09, FR-12, FR-27 | Yes | New |
| SC-V03 | Saved | PCC Connect | `/PCC Connect/saved` | FR-09 | Yes | New |
| SC-V04 | Connections | PCC Connect | `/PCC Connect/connections` | FR-12, FR-14, FR-24 | Yes | New |
| SC-V05 | Connection detail | PCC Connect | `/PCC Connect/connections/{interest_id}` | FR-14, FR-24 | Yes | New |
| SC-V06 | Profile | PCC Connect | `/PCC Connect/profile` | FR-07 | Yes | New |
| SC-V07 | Edit profile | PCC Connect | `/PCC Connect/profile/{about\|like\|willing\|can\|when}` | FR-07, FR-10 | No | Rework |
| SC-V08 | Hidden opportunities | PCC Connect | `/PCC Connect/hidden` | FR-27 | Part | New |
| SC-O01 | Home | Approved organization | `/organization` | FR-04, FR-29 | Yes | Rework |
| SC-O02 | Opportunities | Approved organization | `/organization/opportunities` | FR-04, FR-28, FR-29 | Yes | New |
| SC-O03 | Review PCC Connects | Approved organization | `/organization/review?opportunity={id}` | FR-05, FR-12 | Yes | New |
| SC-O04 | Post, edit or copy an opportunity | Approved organization | `/organization/opportunities/new`, `/{id}/edit`, `/{id}/copy` | FR-03, FR-04, FR-28 | Yes | New |
| SC-O05 | Organization details | Organization | `/organization/profile` | FR-02 | Yes | Rework |
| SC-O06 | Connections | Approved organization | `/organization/connections` and `/{interest_id}` | FR-14 | No | New |
| SC-A01 | Home and System status | Administrator | `/admin` | FR-16, FR-19, FR-31, FR-33, FR-34 | Yes | Rework |
| SC-A02 | Approvals | Administrator | `/admin/organizations` | FR-16 | Yes | Rework |
| SC-A03 | Organization review | Administrator | `/admin/organizations/{uid}` | FR-16 | Yes | Rework |
| SC-A04 | Attention | Administrator | `/admin/attention` | FR-19 | Yes | New |
| SC-A05 | Reports | Administrator | `/admin/reports` | FR-20 | Yes | New |
| SC-A06 | Export | Administrator | `/admin/export` | FR-21 | Part | New |
| SC-A07 | Matching weights | Administrator | `/admin/matching` | FR-17 | Yes | New |
| SC-A08 | Users | Administrator | `/admin/users` | FR-31, FR-38 | No | Rework |
| SC-A09 | User detail | Administrator | `/admin/users/{uid}` | FR-30, FR-31 | No | Rework |
| SC-A10 | Moderation | Administrator | `/admin/moderation` | FR-18 | Part | New |
| SC-A11 | Pick-lists | Administrator | `/admin/terms` | FR-32 | No | Built |
| SC-A12 | Activity log and failed emails | Administrator | `/admin/activity` | FR-33 | No | New |
| SC-A13 | Backups | Administrator | `/admin/backups` | FR-35 | No | New |
| SC-A14 | Site details | Administrator | `/admin/site` | FR-36 | No | New |
| SC-A15 | Invite an administrator | Administrator | `/admin/users/new-admin` | FR-31 | No | Rework |

- **Addresses are fixed.** Where slice 1 already has an address it is kept so the 96 built tests keep working; the new addresses follow the same pattern (`/PCC Connect/…`, `/organization/…`, `/admin/…`, `/account/…`). A trailing slash is ignored.
- **Home by role.** After sign-in a PCC Connect goes to `/PCC Connect`, an organization to `/organization` (O01 or P12 depending on its status) and an administrator to `/admin`.

### F.7 Public screens

#### SC-P01 · Landing

Who: anyone (a signed-in person is sent to their own Home) · Address: `/` · FR-39 · UC-VOL-01, UC-ORG-01 · Prototype D: yes · Slice 1: rework

- **Shows.** The small heading “PITT COUNTY CARES · PCC Connect”; the page heading “Find PCC Connect work in Pitt County that fits your skills and your schedule”; the sentence “Tell us what you care about, what you’re good at and when you’re free. We’ll match you with local organizations that need exactly that.”; the main button “Start sign-up” with “About 10 minutes · Free · 18 and older” beside it; the five steps (1 About you: name, email and date of birth. 2 What you like to do: causes you care about. 3 What you’re willing to do: kinds of roles you would accept. 4 What you can do: skills, credentials and languages. 5 When you’re free: days, times and how far you’ll travel); three promise cards (“Your contact details stay private”, “Matches, not a long list” with “You’ll see the opportunities that fit you best first, and why.”, and “Change anything later”); a box “Representing a nonprofit? Organizations register separately and are approved by PCC before posting opportunities.” with the button “Register an organization”; the line “Already have an account? Sign in”; and “Prefer to talk to someone first? Call PCC at {phone}.”. The five steps and the promise come from FR-39.
- **Actions.** “Start sign-up” opens SC-P08 step 1. “Register an organization” opens SC-P09. “Sign in” opens SC-P04.
- **States and messages.** One state. The product name in the heading follows Site details.
- **Layout.** Phone: one column, full-width buttons. Computer: the text and buttons on the left, the five steps on the right.
- **Notes.** Prototype D’s “needs” wording becomes “opportunities” (BR-17); its “Prefer to sign up by phone?” is replaced (Table F-12, item 3).

#### SC-P02 · Terms of use and SC-P03 · Privacy

Who: anyone · Address: `/terms`, `/privacy` · FR-39 · UC-VOL-01, UC-ORG-01 · Prototype D: part (one pop-up) · Slice 1: rework

- **Shows.** Plain-language pages with the text of Appendix D and the date of the version. They say, in the first lines: “Your contact details stay private until you and an organization both agree to connect. PCC does not screen, vet or supervise PCC Connects or organizations. Organizations are responsible for their own screening. PCC Connects must be 18 or older.” The privacy page also lists what each person sees (Table C-1), how long records are kept (FR-38), the backup period, the two small cookies (sign-in session and text size), and that PCC may use PCC Connects’ details for its own reporting and communication (FR-21).
- **Actions.** A link back to where the person came from, and the other page.
- **States and messages.** One state. The pages carry the label “Draft for PCC review” until PCC and its adviser approve the text (Section M).
- **Layout.** One narrow column. Headings divide the text; no pop-up.
- **Notes.** Links to these pages open in a new tab from the sign-up forms, and the link text says so (“opens in a new tab”), so a half-filled form is not lost. They are reachable from every footer (AC-39.3).

#### SC-P04 · Sign in

Who: visitor · Address: `/account/login` · FR-22 · UC-ACC-01 · Prototype D: no (its “Sign in” link only opens a sample PCC Connect) · Slice 1: built

- **Shows.** The heading “Sign in”; the fields “Email address” and “Password” (both required) with “Show password”; the button “Sign in”; the links “Forgot your password?”, “Create a PCC Connect account” and “Register your organization”.
- **Actions.** Submit checks the throttle, the credentials and that the account is active, then starts the second step if one applies (SC-P05) or the session. The person goes to the page they asked for (only a page on this site, AC-22.9) or to their own Home.
- **States and messages.** Wrong email or password, and a deactivated or deleted account, give the same message: “That email and password don’t match. Check them and try again.” Too many attempts: “Too many sign-in attempts. Please wait 15 minutes, or reset your password.” After a reset: “Your password is changed. Sign in with the new password.” A person who is already signed in is sent to their Home.
- **Layout.** One narrow column on every size.
- **Notes.** The email is kept in the field after an error and the password never is. An unknown email and a wrong password take about the same time (AC-22.2).

#### SC-P05 · Two-step code

Who: a person with a correct password whose account has two-step sign-in · Address: `/account/mfa/verify` · FR-23 · UC-ACC-03 · Prototype D: part (administrator page only) · Slice 1: built

- **Shows.** The heading “Enter your sign-in code”; the sentence “Open your authenticator app and enter the 6-digit code for {product name}.”; one field “Code” that takes the six-digit code or a backup code; the help “Lost your phone? Enter one of your backup codes instead ({n} left).”; the button “Continue”; a “Sign out” button.
- **Actions.** A good code starts the session. A backup code works once.
- **States and messages.** “That code didn’t work. Check the time on your phone and try again.” After six wrong codes in 15 minutes the step is locked for 15 minutes with “Too many tries. Please wait 15 minutes.” **\[PROPOSED\]** wording.
- **Layout.** One narrow column. The field asks the phone for a one-time code.
- **Notes.** A PCC Connect who opens this address gets “Page not found” (AC-23.5).

#### SC-P06 · Forgot password

Who: visitor · Address: `/account/forgot` · FR-22 · UC-ACC-02 · Prototype D: no · Slice 1: built

- **Shows.** The heading “Forgot your password?”; the field “Email address”; the button “Send me a link”.
- **Actions.** Submit always shows the same reply, whether or not the address has an account: “If that email has an account, we have sent a link. It can take a few minutes. If nothing arrives, call PCC at {phone}.” A real, active account is sent a link valid for 1 hour and usable once.
- **States and messages.** Over the limit (3 an hour for one account, 20 an hour from one address): “Too many requests. Please try again later.” If the email cannot be sent the reply stays the same and the failure is recorded (UC-ACC-02 A7).
- **Layout.** One narrow column.

#### SC-P07 · Reset password

Who: visitor with a link · Address: `/account/reset/{token}` · FR-22 · UC-ACC-02 · Prototype D: no · Slice 1: built

- **Shows.** The heading “Choose a new password”; the fields “New password” and “Type it again” with “Show password”; the rules in words (10 to 200 characters, not a common password, does not contain your email or name, at least 4 different characters); the button “Save new password”.
- **Actions.** Submit saves the password, uses up the link, ends every session and opens SC-P04 with the message “Your password is changed. Sign in with the new password.”
- **States and messages.** A link that is expired or already used shows “That link has expired or was already used” with the button “Get a new link” (to SC-P06). A password that breaks a rule is refused with a message that says what to change.
- **Layout.** One narrow column.
- **Notes.** The link in an administrator invitation (UC-ADM-09) opens this same page with the heading “Choose your password” and, after saving, goes straight to two-step set-up (SC-S03).

#### SC-P08 · PCC Connect sign-up wizard

Who: visitor, then the new PCC Connect · Address: step 1 `/account/signup/PCC Connect`; steps 2 to 5 `/PCC Connect/profile/like`, `willing`, `can`, `when`; step 6 `/PCC Connect/profile/review` · FR-06, FR-10, FR-22 · UC-VOL-01 · Prototype D: yes · Slice 1: rework (steps 2 to 5 built; step 1 lacks phone, city and ZIP; step 6 and the side panel are new)

- **Shows.** The step indicator (Table F-4), one step at a time, the buttons “Back” and “Continue”, and on a computer the side panel “Your preferences so far” (on a phone the same content sits in a closed disclosure of that name). The panel lists what is saved so far under About you (first name and city), Causes, Roles you’d accept, Skills, Free times, and Commitment and format. It never shows the date of birth, email or phone. Table F-6 gives the fields.
- **Actions.** “Continue” checks the step and saves it. The account exists from the end of step 1, so a person can stop and come back after signing in; the wizard then opens at the first incomplete step (AC-06.7). “Back” shows the saved answers of the earlier step. Step 6 ends with “Create my profile”.
- **States and messages.** Exact messages: under 18, “PCC Connect is open to people 18 and older right now. Please come back when you turn 18.” (nothing stored, AC-06.1); email already used, “An account with that email already exists. Try signing in, or reset your password.”; unknown ZIP, “We couldn’t find that ZIP code. Check it or call PCC.”; too many sign-ups, “Too many sign-ups from this connection. Please try again later.”; terms box not ticked, “Please confirm that you are 18 or older and agree to the terms.”. Contact details typed into a note are refused: “Take out the email address, phone number or link. Organizations get your contact details after you connect.” Other missing or invalid fields show a plain message next to the field (UI-06).
- **Layout.** Phone: one column, the choice groups one per line, “Continue” full width. Computer: the form in a 38 rem column with the side panel to its right.
- **Notes.** Choices are real checkboxes and radio buttons drawn as chips, so a keyboard and a screen reader work. The lists come from the pick-lists that PCC maintains (Appendix B): the prototype’s 8 causes and 14 skills were samples.

**Table F-6. The six wizard steps.**

| Step | Page heading | Fields | Checks |
| --- | --- | --- | --- |
| 1 | About you | First name (required, up to 60); Last name (required, up to 60); Email address (required); Mobile phone (optional; help “Shared only after you connect with an organization.”); Date of birth (required; help “PCC Connects must be 18 or older.”); City (required, up to 80); ZIP code (required; help “Used to find opportunities near you. Organizations see only your city.”); Password (required; rules as SC-P07); one box: “I agree to the terms of use and privacy notice. I am 18 or older. I understand PCC does not screen or vet PCC Connects or organizations.” | Age at least 18 today (AC-06.2); email new; ZIP code in the ZIP list; terms box ticked; password rules. On success: account and profile created, session started, confirmation link sent (valid 3 days). |
| 2 | What you like to do | Causes: “Pick the causes you care about most. Choose as many as you like.” (at least one) | “Choose at least one cause.” |
| 3 | What you’re willing to do | Role types: “Which kinds of roles would you accept?” (at least one); box “I’m willing to complete a background check if a role requires one” | “Choose at least one kind of role.” The box is saved as yes when ticked and no when not (AC-06.9). |
| 4 | What you can do | Skills, credentials, languages and physical abilities from the pick-list, grouped under Professional, Credentials, Languages, Physical and Hands-on (all optional); “Anything else about your credentials? (optional, up to 300 characters)” | Only active items accepted (AC-10.2); note follows BR-18. |
| 5 | When you’re free | Days Monday to Sunday (at least one); times of day Morning 6:00 am–12:00 pm, Afternoon 12:00–5:00 pm, Evening 5:00–9:00 pm (“Leave all unticked if any time works.”); commitment: One-time event, Short-term project, Ongoing role (at least one); format: In person, Remote, Either (choose one); how far you can travel: 5, 10, 25 or 50 miles (starts at 10); season: All year, School year (September to May), Summer (June to August), Specific dates only; “Anything about when you’re free? (optional, up to 300 characters)” | “Choose at least one day.”, “Choose at least one kind of commitment.” Note follows BR-18. |
| 6 | Review your preferences | A summary of steps 1 to 5 with a “Change” link for each; the sentence “Organizations will see: your first name, your skills, causes, free times and your city. Never your last name, email or phone until you both agree to connect.”; the button “Create my profile” | The profile is ready when causes, role types, one day, city and ZIP code are present. If not, the page lists what is missing with links to the steps and the profile stays “not yet ready”. On success the person goes to SC-P10, or to Home (SC-V01) if the email is already confirmed. |

#### SC-P09 · Organization sign-up

Who: visitor · Address: `/account/signup/organization` · FR-01, FR-22 · UC-ORG-01 · Prototype D: no (the landing button only shows a message) · Slice 1: rework (phone and the verification text are missing)

- **Shows.** One page in four groups. *About your organization:* Organization name (up to 120), Mission (up to 1,000; help “PCC Connects will read this. Please don’t include email addresses, phone numbers or web links.”), Cause areas (choice group, at least one), City, ZIP code, Website (optional), Logo (optional; help “PNG, JPG or WebP, 1 MB or less.”). *Contact person:* First name, Last name, Email address (“This is also how you sign in.”), Phone. *Help PCC check you:* “How can PCC verify you? (optional)”, up to 500 characters, with the help “For example, a link to your website or the name of someone at PCC who knows you. Please don’t paste documents.” *Sign-in:* Password (rules as SC-P07). One box: “I agree to the terms of use and privacy notice. I understand PCC does not screen or vet PCC Connects or organizations.”; the button “Register my organization”.
- **Actions.** Submit checks every field (FR-01), creates the account and a *pending* profile, sends the confirmation link and opens SC-P10.
- **States and messages.** Email already used: “An account with that email already exists. Try signing in, or reset your password.” Same name and ZIP code as a pending or approved organization: “An organization with that name and ZIP code is already registered. Sign in, or call PCC at {phone}.” **\[PROPOSED\]** wording. Bad logo: “Choose a PNG, JPG or WebP image of 1 MB or less.” Too many sign-ups: “Too many sign-ups from this connection. Please try again later.”
- **Layout.** One narrow column; the groups are separate cards.
- **Notes.** No documents are uploaded (D12). A logo is stored under a random file name and shrunk to fit 400 × 400 pixels.

#### SC-P10 · Check your email

Who: a person who just registered · Address: `/account/check-email` · FR-01, FR-06, FR-22 · UC-VOL-01, UC-ORG-01, UC-ACC-01 · Prototype D: no · Slice 1: new (slice 1 shows a banner instead)

- **Shows.** The heading “Check your email”; “We sent a link to {email}. Open it within 3 days to confirm your address.”; the button “Send the link again”; “Wrong address? Call PCC at {phone}.”. A PCC Connect also sees the button “Go to my Home” and the sentence “You can look around now. You can answer opportunities once your email is confirmed.” An organization also sees “PCC will review your registration. You will get an email when it is decided.”
- **Actions.** “Send the link again” sends a new link; the old one stops working.
- **States and messages.** A second request within a minute: “Please wait a minute before asking for another.” If the email cannot be sent: “We couldn’t send the email right now. Please try again in a few minutes, or call PCC.” If the address is already confirmed the page sends the person to their Home.
- **Layout.** One narrow column.

#### SC-P11 · Email confirmed or link problem

Who: anyone with a link · Address: `/account/verify/{token}` · FR-22, FR-31 · UC-ORG-01, UC-VOL-01, UC-ACC-02, UC-ADM-09, UC-ADM-10 · Prototype D: no · Slice 1: built

- **Shows.** A good link: the heading “Email confirmed”, “Thank you. PCC can now reach you about your account.” and a button “Go to my Home” (signed in) or “Sign in”. A link that is too old, already used or damaged: the heading “That link did not work” and “The link is too old, was already used, or was not copied completely.” with the button “Send a new link” (signed in) or “Sign in”.
- **States and messages.** The same page serves the confirmation link, the new-address link of a sign-in email change (the text says “Your new sign-in email is confirmed”) and the administrator invitation when it has lapsed (the text says “Ask another administrator to send you a new invitation.”). Confirming an address records the time; it never signs anyone in.
- **Layout.** One narrow column.

#### SC-P12 · Waiting for PCC approval

Who: an organization that is *pending* or *rejected* · Address: `/organization` (shown in place of SC-O01) · FR-01, FR-02, FR-16 · UC-ORG-01, UC-ADM-01 · Prototype D: no · Slice 1: rework

- **Shows.** The heading “Waiting for PCC approval” with the chip “Waiting for approval”; “PCC is reviewing {organization name}. You will get an email when it is decided. You can post once PCC approves your organization.”; a summary of the registration; the button “Edit my details” (SC-O05). When PCC has asked for more information, a box “PCC asked for more information” shows PCC’s note and, after the organization has corrected its profile, the chip “Information sent”. When rejected, the heading is “PCC could not approve your organization” with the chip “Rejected”, PCC’s note, and the button “Update your details and send again” (AC-02.6). While deletion is requested the chip “Deletion requested” shows with the button “Cancel deletion request”.
- **Actions.** Edit details (SC-O05), send again, cancel a deletion request, Account (SC-S02).
- **States and messages.** An organization that opens the post form or any opportunity address is refused with “Your organization is waiting for PCC approval.” and nothing is published (BR-02, UC-ORG-03 A1).
- **Layout.** One narrow column.
- **Notes.** The organization has no bell, no Review and no Post items until it is approved (Table F-2).

### F.8 Screens for every signed-in person

#### SC-S01 · Notifications

Who: PCC Connect, organization · Address: `/notifications` · FR-25, FR-13 · UC-ACC-05 · Prototype D: no · Slice 1: new

- **Shows.** The heading “Notifications”; the person’s own notices, newest first, 20 to a page. Each row has a short title, one line of text, the date and time, and the word “New” for an unread notice (bold type as well). The button “Mark all as read”. A pager (Table F-4). Notices hold no contact details and no score (BR-14).
- **Actions.** Opening a notice marks it read and goes to the page it is about: N1 to the organization’s Review PCC Connects (SC-O03) for that opportunity; N2 and N3 to the connection (SC-V05 or SC-O06); N4 to Discover (SC-V02); N5 to the connection or Connections list; N6 to the organization’s Connections (SC-O06); N7 to the connection; N8 to SC-O01 or SC-P12; N9 to Opportunities (SC-O02); N10 to the profile, organization details or opportunity that was changed. “Mark all as read” sets the unread count to zero.
- **States and messages.** No notices: “You have no notifications.” If the item a notice is about is gone, the opened page says “That item is no longer available.” **\[PROPOSED\]**. If marking as read fails the page still opens and the mark is made on the next visit. Another person’s notice is refused with the standard not-allowed page (AC-25.5).
- **Layout.** A single list of cards on every size.
- **Notes.** The wording of each notice is in Appendix C. Administrators have no notices (F.3).

#### SC-S02 · Account

Who: any signed-in person · Address: `/account/settings`, `/account/settings/details`, `/account/settings/password`, `/account/mfa`, `/account/delete` · FR-22, FR-23, FR-26, FR-30 · UC-ACC-04, UC-ACC-02, UC-VOL-02, UC-ORG-02 · Prototype D: no · Slice 1: rework (the reminders box and the organization’s deletion request are new)

- **Shows.** The heading “Your account”; the email with the chip “Confirmed” or “Not confirmed”; the name; the account type (“PCC Connect”, “Organization” or “PCC administrator”). Then: “Change your name or phone number” (PCC Connects: first name, last name and phone; others: name only); “Change your password” (current password, new password twice); the box “Email me reminders”, ticked at the start, with the help “Reminders about commitments coming up and opportunities that are ending. You will still see them in Notifications.”; “Two-step sign-in” with its state (organizations: on or off; administrators: required; PCC Connects: not shown); for a PCC Connect “Delete my account”, for an organization “Request deletion”; and the line “To change your sign-in email, call PCC.” with the phone number. There is no field for the sign-in email (AC-26.4).
- **Actions.** Each part has its own small form. Deleting asks for the password and a ticked box on a confirm page: “I understand this erases my details and cannot be undone.” (PCC Connect) or “I understand PCC will erase my organization’s details and its opportunities.” (organization).
- **States and messages.** “Your details are saved.”; “Your password is changed.” (every other session ends); a wrong current password or deletion password: “That password isn’t right.”; an organization’s request: “Deletion requested. PCC will complete it and email you.”; a PCC Connect’s deletion ends with a goodbye page, “Your account is deleted. Your details have been erased. Thank you for PCC Connecting.” **\[PROPOSED\]**. Invalid details save nothing and the fields are marked. Standard failure if a save fails.
- **Layout.** One narrow column of cards.

#### SC-S03 · Two-step set-up

Who: organization (optional), administrator (required) · Address: `/account/mfa/setup`, `/account/mfa` · FR-23 · UC-ACC-03 · Prototype D: part (administrator only) · Slice 1: built (the QR code is new)

- **Shows.** Heading “Set up two-step sign-in”. For an administrator the box “{product name} administrators must finish this step before using the admin console.” Three steps: install an authenticator app (examples: Google Authenticator, Microsoft Authenticator, Authy); scan the QR code, or enter the key by hand (choose “time-based”) from the box labelled “Setup key”; enter the 6-digit code. Field “6-digit code”; button “Turn on two-step sign-in”. The QR code is an inline picture drawn on the server with a short text alternative; the typed key is the accessible alternative **\[PROPOSED\]**.
- **Actions.** A correct code turns two-step on and shows the page “Two-step sign-in is on” with eight backup codes in a list, the words “Save these backup codes now. Each works once if you cannot use your phone. We show them only this one time.” and the button “I saved them. Continue.”
- **Manage page (`/account/mfa`).** The state chip “On” or “Off”; “Make new backup codes” (asks for the password; the old codes stop working); for an organization “Turn off two-step sign-in” (asks for the password). For an administrator the page says “Two-step sign-in is required for PCC administrators and cannot be turned off. If you lose your phone and your backup codes, another administrator can reset it.”
- **States and messages.** “That code didn’t work. Check the time on your phone and try again.” An administrator without two-step can open only this page and Sign out (AC-23.1). If the secret cannot be saved, set-up is not completed (UC-ACC-03 A7).
- **Layout.** One narrow column.

#### SC-S04 · Error pages

Who: anyone · Address: any · FR-39 · all use cases (the failure flows) · Prototype D: no · Slice 1: rework (wording)

- **Shows.** A heading, one plain sentence and the button “Go to the start page” (the person’s own Home, or the landing page). The Call PCC bar stays. No technical detail, error code text or stack trace is ever shown (Section I).
- **Actions.** The button.
- **States and messages.** Table F-7.
- **Layout.** One narrow column.

**Table F-7. Error pages.**

| Status | Heading | Sentence |
| --- | --- | --- |
| 400 (form expired or damaged) | This form has expired | “Go back, reload the page and try again.” |
| 403 | You don’t have access to that page | “You don’t have access to that page.” (the standard not-allowed text) |
| 404 | Page not found | “We couldn’t find that page. Check the address, or go to the start page.” |
| 413 (upload too big) | That file is too big | “Choose a picture of 1 MB or less.” |
| 500 | Something went wrong | “Something went wrong on our side. Nothing was changed. Please try again, or call PCC at {phone}.” |

### F.9 PCC Connect screens

#### SC-V01 · Home

Who: PCC Connect · Address: `/PCC Connect` · FR-06, FR-08, FR-09, FR-25 · UC-VOL-01, UC-VOL-03 · Prototype D: yes · Slice 1: rework (the profile steps list is built)

- **Shows.** “Good morning, {first name}” (“afternoon” from 12:00 pm, “evening” from 5:00 pm, Eastern time) and “What would you like to do today?”. Up to three of the newest unread notices under “What’s new” with “See all notifications”. Four tiles: “Find opportunities” (“{n} for you”, “Your best matches first, one at a time, with the reasons we picked each one”); “Look at what I saved” (“{n} saved”, “Opportunities you set aside for later”); “See my connections” (“{a} waiting for an answer, {b} connected”); “Update what I can do and when” (“Your causes, skills and free times”). If the profile is not ready, a card above the tiles, “Finish your profile”, lists the steps with the finished ones marked in words and says “Finish your profile to see more opportunities.”
- **Actions.** Each tile opens SC-V02, SC-V03, SC-V04 and SC-V06; each step opens its page.
- **States and messages.** The email banner (F.3) until the address is confirmed. A tile with nothing in it shows 0, never an empty gap.
- **Layout.** Phone: tiles stacked. Computer: two columns of tiles.
- **Notes.** The prototype’s dashed “Call PCC” strip is dropped because the Call PCC bar is on every page.

#### SC-V02 · Discover

Who: PCC Connect · Address: `/PCC Connect/discover?n={k}` · FR-08, FR-09, FR-11, FR-12, FR-27 · UC-VOL-03, UC-VOL-04, UC-VOL-05, UC-VOL-08, UC-VOL-09, UC-CON-01 · Prototype D: yes · Slice 1: new

- **Shows.** The heading “Opportunities for you” and “Ranked by how well they fit your profile”; the counter “Opportunity {k} of {N}” with the links “Previous opportunity” and “Next opportunity”; and one card, the {k}th of the ranked list of Section E.5 (Table F-8). {N} counts the cards in the list: the scored ones, then the ones with “Score unavailable”. Below the card, when there are hidden opportunities, the footer of E.7 with the link “See why” (SC-V08).
- **Actions.** *I’m interested*, *Not for me* and *Save for later* post to the server (FR-08, FR-09), which checks the pair again (FR-12). Afterwards the page shows the same position, which now holds the next card, or the one before if the last was answered. “Previous” and “Next” only look; they record nothing (UC-VOL-03).
- **States and messages.** After *I’m interested*: “Thanks. We’ll tell the organization.” After *Not for me*: “Okay, we won’t show this one again.” After *Save for later*: “Saved.”, and the button then reads “Remove from saved”. If the response completes a connection: “You’re connected with {organization name}. See your connection for what happens next.” with a link to SC-V05 **\[PROPOSED\]**. Refusals: “This opportunity is no longer available.”, “All spots are taken.”, “Confirm your email first.” (nothing is recorded). No cards: “No opportunities fit right now. We will tell you when one does.” When a check cannot be decided for lack of profile information, the cards that need it are not shown and the page says “Finish your profile to see more opportunities.” with the link “Finish your profile” (AC-08.10). If the list cannot be built, the error page (SC-S04) appears and nothing is changed.
- **Layout.** Phone: one column in this order: organization and title, score and fit label, “Why we suggested this”, the details, the disclosure, the three buttons stacked. Computer: details on the left, and on the right a panel with the score ring, the fit label, “Why we suggested this” and the disclosure; the buttons in a row under both.
- **Notes.** A position beyond the last card, or a `n` that is not a number, shows card 1 (or the last card). The list is built again on every request, so the card order can change when profiles or weights change (AC-11.6). The one-card layout is a layout only; there are no swipe gestures (BR-17).

**Table F-8. The Discover card.**

| Part | What it shows | Rule |
| --- | --- | --- |
| Organization | Logo (or initials), the organization’s name, and the line “Approved by PCC — a basic approval, not an endorsement” | BR-15 |
| Title | The opportunity title as the heading of the card | — |
| Tags | Role type, commitment (“One-time event”, “Short-term project” or “Ongoing role”), work mode (“On-site”, “Hybrid” or “Remote”), and “Background check” when required | Each tag is words |
| Description | The whole description, line breaks kept; longer than 300 characters it sits in the disclosure “More about this opportunity” with the first 300 characters outside | — |
| When | Weekday, date and times, for example “Saturday, November 14, 9:00 am to 1:00 pm”; for a weekly repeat also “Repeats every week until {date}” | Eastern time |
| Where | On-site: “{city}, {miles} miles from you”; hybrid: “Hybrid: {city}, {miles} miles from you”; remote: “Remote” | Miles rounded as in Section E.1; the street address is never shown (Table C-1) |
| Needed | “{n} of {spots} spots open” | Spots remaining (FR-04) |
| Skills | Each listed item; the required ones end with “(required)”; “None listed” when there are none | — |
| Interest badge | “The organization is interested in you” | Shown only when the organization has already expressed interest |
| Score | The score with one decimal in the ring and the fit label (“Excellent fit”, “Good fit”, “Possible fit”); “Score unavailable” instead of both when the weights are not valid | E.5, E.7 |
| Why we suggested this | One to three sentences from Table E-9, strongest first; the single sentence “It meets every must-have requirement for you.” when no factor qualifies; none when the score is unavailable | E.6 |
| Score breakdown | The disclosure “See how the match score is calculated”: six rows “Skill overlap”, “Role-type willingness”, “Cause interest”, “Schedule availability”, “Commitment level”, “Distance”, each with a bar, its fit with one decimal, and “weight {w}”; then “Score = the weighted average of the six criteria PCC sets. No contact details are shared until you and the organization both agree.” Not shown when the score is unavailable | AC-27.2 |
| Buttons | “Not for me”, “Save for later” (or “Remove from saved”), “I’m interested” (main button) | In this order on every size |

#### SC-V03 · Saved

Who: PCC Connect · Address: `/PCC Connect/saved` · FR-09 · UC-VOL-05 · Prototype D: yes · Slice 1: new

- **Shows.** The heading “Saved for later”. One card per saved opportunity: organization, title, when, where, the availability chip (“Open”, “Paused”, “Filled”, “Expired”, “Removed” or “No longer a match”) and, for an open item, the current score with its fit label (or “Score unavailable”). An item that is not open shows its chip instead of a score (AC-09.4).
- **Actions.** “Remove” on every card. “I’m interested” only on an open item that still passes every check (UC-VOL-05 A5); it works as on Discover.
- **States and messages.** “Removed from saved.”; the messages of SC-V02 after “I’m interested”. Empty list: “Nothing is saved yet. Use “Save for later” on an opportunity to keep it here.” **\[PROPOSED\]**. Standard failure if a change cannot be saved; the list stays as it was (AC-09.5).
- **Layout.** A list of cards on every size.
- **Notes.** Answering an opportunity (interest or “Not for me”) takes it off Saved, so the same item is never offered twice **\[PROPOSED\]**. Saving is private: the organization is not told (BR-10).

#### SC-V04 · Connections

Who: PCC Connect · Address: `/PCC Connect/connections` · FR-12, FR-14, FR-24 · UC-VOL-06, UC-VOL-07 · Prototype D: yes · Slice 1: new

- **Shows.** The heading “Your connections” and “A connection is made when you express interest and the organization accepts.”. One card for each interest the PCC Connect started and for each confirmed connection: organization, opportunity title, when, the state chip and one line from Table F-9. Organization-started interests that wait for the PCC Connect are on Discover, not here.
- **Actions.** Each card opens SC-V05. “Withdraw my interest” is on a waiting card.
- **States and messages.** Empty: “No connections yet. Opportunities you are interested in will appear here.” The withdrawal messages are on SC-V05.
- **Layout.** A list of cards; confirmed connections first, then the waiting ones, then the others, each group newest first **\[PROPOSED\]**.

**Table F-9. Connection states on the PCC Connect’s pages.**

| Chip | Meaning | What the PCC Connect sees | Buttons |
| --- | --- | --- | --- |
| Waiting for organization | The PCC Connect expressed interest; the organization has not answered | “Contact details appear here once the organization accepts.” | “Withdraw my interest” |
| Connected | Both expressed interest and a connection was confirmed | The organization’s contact person (name, email, phone), website, the street address only if it is shared, and “What happens next” | “Withdraw from this opportunity” |
| Not selected this time | The organization declined | “Not selected this time.” and a link to Discover. No details | None |
| Ended | The PCC Connect withdrew (an interest or a connection) | “You withdrew from this opportunity.” No details | None |
| Opportunity removed | The opportunity was deleted or removed, which ended the connection | “This opportunity was removed.” No details | None |

A connection to an account that has been deleted shows “Former organization” in place of the name and no details (AC-14.5).

#### SC-V05 · Connection detail

Who: PCC Connect · Address: `/PCC Connect/connections/{interest_id}` · FR-14, FR-24 · UC-VOL-06, UC-VOL-07, UC-CON-04 · Prototype D: yes · Slice 1: new

- **Shows.** A link “All connections”. Connected: a green box “Connected {date}. Contact details are now shared with both of you.”; the contact panel (Table C-1) with Contact person, Email, Phone, Website and Address (“Not needed for this opportunity” when the organization did not share one); the opportunity details; “What happens next”. Waiting: “Waiting for the organization. Contact details appear here once the organization accepts.” with the opportunity details. Other states: the chip and line of Table F-9.
- **Actions.** “Withdraw my interest” or “Withdraw from this opportunity” opens a confirm page: the heading “Withdraw from {title}?”, the text “This is final. You will not be able to express interest in this opportunity again, and {organization name} will be told. Your details will no longer be shared.”, the red button “Withdraw from this opportunity” (for a waiting interest “Withdraw my interest”) and “Cancel”.
- **States and messages.** After withdrawing: “You have withdrawn from {title}.” An opportunity already withdrawn: “You already withdrew from this one.” and nothing changes. Someone else’s record: the standard not-allowed page. If the change cannot be saved: standard failure, status unchanged, no notice sent.
- **Layout.** One column; on a computer the contact panel and the next steps sit side by side.
- **Notes.** There is no message box and no chat (D1). Contact details are taken from the live records, so they disappear at once when the connection ends (AC-14.4).

#### SC-V06 · Profile

Who: PCC Connect · Address: `/PCC Connect/profile` · FR-07 · UC-VOL-02 · Prototype D: yes · Slice 1: new (slice 1 shows the same facts on Home)

- **Shows.** The PCC Connect’s name, city and travel limit (“within {n} miles”); the completeness ring with the words “Profile {p}% complete”; the sentence “Organizations see only your first name, skills, interests, availability and city until you both agree to connect.”; then five sections, each with an “Edit” link: **About you** (city, ZIP code, and the PCC Connect’s own date of birth, which no one else can see; email and phone with a link to Account), **What you like to do** (causes), **What you’re willing to do** (role types and “Willing to complete a background check: Yes or No”), **What you can do** (items grouped as in the pick-list, and the note), **When you’re available** (days and times, commitment, format, travel distance, season, and the note). A link “Your account” (SC-S02) for name, phone, password and deletion. The prototype’s “Preview new-PCC Connect sign-up” demo button is not built.
- **Actions.** Each “Edit” opens SC-V07 at that section.
- **States and messages.** An empty section says what is missing, for example “No causes chosen yet”, with the Edit link.
- **Layout.** Cards stacked; on a computer the ring and the privacy sentence sit in a side card.
- **Notes.** Completeness is 20 points for each of five parts that are done: About you (city, ZIP code and date of birth present), causes (at least one), role types (at least one), When you’re available (at least one day and one commitment), What you can do (at least one item or a note) **\[PROPOSED\]**. It is only a guide: a profile is ready for matching when causes, role types, one day, city and ZIP code are present (FR-06).

#### SC-V07 · Edit profile

Who: PCC Connect · Address: `/PCC Connect/profile/{about|like|willing|can|when}` · FR-07, FR-10 · UC-VOL-02 · Prototype D: no · Slice 1: rework (four sections built; “about” is new)

- **Shows.** One section of the profile with the saved answers filled in, using the fields of Table F-6 (steps 2 to 5), and for “about”: Date of birth, City and ZIP code. The buttons are “Save” and “Cancel” (the wizard’s “Continue” and “Back” only appear during sign-up). There is no step indicator.
- **Actions.** “Save” checks the section as in sign-up, saves it and returns to SC-V06. The next request for results uses the new answers (AC-07.2).
- **States and messages.** “Your profile is saved.” A date of birth that makes the person younger than 18 is refused with “You must be 18 or older to use PCC Connect. Check the date you entered.” **\[PROPOSED\]**; the log records that the date was corrected, never the date (FR-07). Unknown ZIP code: the sign-up message. Standard failure when a save fails.
- **Layout.** As the wizard, without the side panel.
- **Notes.** Name and phone are edited in Account so each fact has one place. The sign-up steps and these pages are the same forms in two modes.

#### SC-V08 · Hidden opportunities

Who: PCC Connect · Address: `/PCC Connect/hidden` · FR-27 · UC-VOL-09 · Prototype D: part (a pop-up) · Slice 1: new

- **Shows.** The heading “Hidden opportunities” and “These don’t meet a must-have requirement, so they never appear as matches.”. One entry for each hidden opportunity: its title, the organization, and one sentence for the first failed check (Table E-10). The list is in the order of E.5 item 5 and has as many entries as the footer on SC-V02 counts. A link “Back to opportunities”.
- **Actions.** Where the reason can be changed, a link “Change my answers” opens the section of SC-V07 that holds it: a missing required item opens “What you can do”, the background check opens “What you’re willing to do”, and time, season, format and distance open “When you’re available”. A minimum-age reason has no link.
- **States and messages.** With nothing hidden: “Nothing is hidden right now.” Opportunities that are only full, paused, expired or already answered are not listed (E.7), and neither are pairs that cannot be decided: those give “Finish your profile to see more opportunities.” on Discover.
- **Layout.** A list of cards on every size.
- **Notes.** No sentence names another person or shows protected data (AC-27.5).

### F.10 Organization screens

All organization screens except SC-O05 and SC-P12 need an *approved* organization (BR-02). An organization that is not approved is shown SC-P12 instead, and a direct address to any of these screens is refused with “Your organization is waiting for PCC approval.”

#### SC-O01 · Home

Who: approved organization · Address: `/organization` · FR-04, FR-05, FR-25, FR-29 · UC-ORG-04, UC-CON-07 · Prototype D: yes · Slice 1: rework

- **Shows.** “Welcome, {organization name}” and “What would you like to do today?”. The no-interest banner of FR-29 for each active opportunity that qualifies (up to three; then “and {m} more” linking to SC-O02): “{Title} has had no interest in {n} days. Try changing the time or description, or call PCC and we’ll help you recruit.” Up to three of the newest unread notices under “What’s new” (this is where an ending-soon reminder, N9, shows). Five tiles: “See who wants to help” (“{n} waiting”, “PCC Connects who asked to help, and strong matches”); “Post an opportunity” (“About 3 minutes”); “Update my opportunities” (“{n} active”, “Pause, mark as filled, or change when an opportunity ends”); “See my connections” (“{n} connected”); “Update our organization’s details” (“Mission, contact person, logo and website”).
- **Actions.** Tiles open SC-O03, SC-O04, SC-O02, SC-O06 and SC-O05.
- **States and messages.** The email banner until the address is confirmed. Waiting PCC Connects are the PCC Connects who expressed interest in an active opportunity and have not been answered.
- **Layout.** Phone: banners, then tiles stacked. Computer: tiles in two columns.
- **Notes.** The prototype’s 21-day banner is replaced by the single “no interest” setting of 10 days that the administrator’s list also uses (FR-19, FR-29).

#### SC-O02 · Opportunities

Who: approved organization · Address: `/organization/opportunities` · FR-04, FR-28, FR-29 · UC-ORG-04, UC-ORG-06 · Prototype D: yes (called “Postings”) · Slice 1: new

- **Shows.** The heading “Your opportunities”; the main button “Post an opportunity”; the banners of SC-O01; filter links “All”, “Active”, “Paused”, “Filled” and “Expired” (the current one marked). One card for each opportunity: title, status chip, when, “Listed until {date}”, a progress bar with the words “{c} of {spots} filled · {i} interested”, and when no spot remains “All spots are taken. You may want to mark it filled.”
- **Actions.** By status (FR-04): **Active:** “Review PCC Connects” (with the number waiting), “Edit”, “Pause”, “Mark filled”. **Paused:** “Resume”, “Edit”, “Mark filled”. **Filled:** “Reopen” (only while a spot remains and it has not expired). **Expired:** none of these. Every card also has a closed disclosure “More actions” with “Change end date” (opens the edit page at that field), “Copy as new” and “Delete”. Delete opens a confirm page: “Delete {title}?”, “This hides the opportunity everywhere. PCC Connects who are interested or connected will be told. This cannot be undone.” and the red button “Delete this opportunity”.
- **States and messages.** After an action: “{Title} is paused.”, “{Title} is active again.”, “{Title} is marked filled.”, “{Title} is deleted.”. A status change that is not allowed: “This opportunity is {status}, so that action isn’t available.” and the status does not change. Empty: “You haven’t posted an opportunity yet.” with the main button. Standard failure when a change cannot be saved.
- **Layout.** Phone: cards stacked, buttons wrap, “More actions” at the bottom of each card. Computer: the same, wider.
- **Notes.** The prototype had no Edit and no Delete; both are required by FR-04. Its “Repost” becomes “Copy as new” (FR-28). Another organization’s opportunity gives the standard not-allowed page.

#### SC-O03 · Review PCC Connects

Who: approved organization · Address: `/organization/review?opportunity={id}` · FR-05, FR-11, FR-12 · UC-ORG-05, UC-CON-01, UC-CON-02, UC-MAT-01, UC-MAT-02 · Prototype D: yes (called “Review”) · Slice 1: new

- **Shows.** The heading “Review PCC Connects”; a small form with the field “Opportunity” (a list of the organization’s active opportunities, starting with the one that has the most PCC Connects waiting) and the button “Show”; the sentence “You’ll see full names and contact details only after you accept someone who expressed interest.”; the count “{a} PCC Connects asked to help · {b} suggested”; and one card for each PCC Connect in the single list of Section E.5 (Table F-10): PCC Connects who expressed interest and still pass every check, and suggested PCC Connects, in score order, with “Score unavailable” PCC Connects last.
- **Actions.** On a PCC Connect who expressed interest: “Accept and connect” and “Decline”. On a suggested PCC Connect: “Express interest”. “Decline” opens a confirm page: “Decline {first name}?”, “This is final for this opportunity. {first name} will not be told, and will not be shown this opportunity again.” (BR-16), with the red button “Decline” and “Cancel”.
- **States and messages.** After “Express interest”: “Thanks. We’ll tell {first name}.” After “Accept and connect” (the connection exists): “You’re connected with {first name}. Their contact details are on your Connections page.” Refusals: “This opportunity is no longer available.”, “All spots are taken.”, “Confirm your email first.”, “This PCC Connect is no longer available for this opportunity.” (nothing is recorded). No PCC Connects: “No PCC Connects match yet. We will tell you when one does.” An opportunity that is not active: the page says “This opportunity is {status}, so PCC Connects can’t be reviewed for it.” **\[PROPOSED\]**. Standard failure when a save fails.
- **Layout.** Phone: cards stacked, the buttons full width. Computer: a single column of wide cards.
- **Notes.** An organization never sees the bars, the “Why” sentences, a distance or the hidden list (Table E-8). A PCC Connect who no longer passes the checks drops out of the list, and their pending interest is hidden from the organization until they pass again (FR-04).

**Table F-10. The PCC Connect card on Review PCC Connects.**

| Part | What it shows | Rule |
| --- | --- | --- |
| Name | The first name only, with a round badge holding the first letter (hidden from screen readers) | Table C-1 |
| Area | The PCC Connect’s city only (for example “Greenville”) | Never the ZIP code, street, or distance |
| Score | The score with one decimal in the ring and the fit label; “Score unavailable” when so | E.5 |
| Skills and credentials | The items the PCC Connect holds, up to 8, then “+ {n} more” in a closed disclosure | — |
| Causes and role types | Words, as chips | — |
| Free times | Days, times of day and season in words, for example “Tuesday and Thursday evenings, all year” | — |
| Commitment | The commitment types the PCC Connect accepts | — |
| Notes | The credentials note and the availability note, when given, headed “Their note” | They hold no contact details (BR-18) |
| Tag | “Interested in this opportunity” or “Suggested match” | One of the two |
| Buttons | “Decline” and “Accept and connect”, or “Express interest” | By tag |

The card never shows the last name, email, phone, street address, ZIP code, date of birth, distance or the background-check answer (AC-05.2).

#### SC-O04 · Post, edit or copy an opportunity

Who: approved organization · Address: `/organization/opportunities/new`, `/organization/opportunities/{id}/edit`, `/organization/opportunities/{id}/copy` · FR-03, FR-04, FR-10, FR-28 · UC-ORG-03, UC-ORG-04, UC-ORG-06 · Prototype D: yes (called “Post”) · Slice 1: new

- **Shows.** The heading “Post an opportunity” (editing: “Edit {title}”; copying: “Copy of {title}”) and “About 3 minutes. Every field helps us match the right people.”, then these groups. *What is it?* Title (required, 120); Kind of help (one role type, required); “What will PCC Connects do?” (required, up to 1,000 characters, with the help “Two or three sentences. Please don’t include email addresses, phone numbers or web links.”); Skills and credentials: every item of the pick-list in its group, each with a choice “Not needed”, “Nice to have” or “Required” (at most 20 marked). *When?* Commitment (One-time event, Short-term project, Ongoing role); Date; Start time; End time; Repeat (“Does not repeat” or “Every week until the end date”). *Where?* Work mode (On-site, Hybrid, Remote); City; ZIP code (required unless Remote); Street address (optional) with the box “Share address after connecting”. *Who?* PCC Connects needed (1 to 999); Minimum age (18 to 99, starts at 18); the box “Background check required”. *How long is it listed?* “Remove this opportunity on” (a date) with the help “Expired opportunities drop out of matching automatically.” A line “The cause areas come from your organization details: {causes}.” with a link to SC-O05. The buttons are “Post opportunity” (new and copy), “Save changes” (edit) and “Cancel”.
- **Actions.** Posting checks every field (FR-03), saves the opportunity as *active* and shows “Your opportunity is published.” with the links “View my opportunities” and “Review PCC Connects”, then creates N4 for PCC Connects who newly pass the checks (E.1). Saving an edit confirms “Your changes are saved.” When the date, time, place or work mode changed, PCC Connects who are interested or connected are told (N5).
- **States and messages.** Next to each field: AC-03.2, AC-03.4 and AC-03.7 problems in plain words. Title or description with an email address, phone number or link: “Take out the email address, phone number or link. PCC Connects get your contact details after you connect.” A second press of the button creates one opportunity (AC-03.9). An opportunity that is not active or paused cannot be edited: “This opportunity is {status}, so that action isn’t available.” Standard failure when a save fails; then no “published” message appears. An edit form carries the warning “If you change the date, time, place or work mode, PCC Connects who are interested or connected will be told.” A copy opens with the note “The date and times are blank. Everything else was copied.”
- **Layout.** Phone: one column, each group a card, the buttons at the end. Computer: the same in a 38 rem column.
- **Notes.** Skills are chosen with a menu per item, not with the prototype’s tap-twice chips, so keyboard and screen readers work (Table F-12, item 12). The form carries a hidden one-time key so a double submit creates one opportunity **\[PROPOSED\]**.

#### SC-O05 · Organization details

Who: organization (any status) · Address: `/organization/profile` · FR-02, FR-23 · UC-ORG-02 · Prototype D: yes · Slice 1: rework (phone and the deletion request are new)

- **Shows.** The organization’s name with its status chip. The fields of SC-P09 (name, mission, cause areas, city, ZIP code, website, logo, contact person, phone, “How can PCC verify you?”), filled in. The sign-in email is shown as text only, with “To change your sign-in email, call PCC.” (AC-02.7). A preview line “PCC Connects see: Approved by PCC — a basic approval, not an endorsement” for an approved organization. A card “Two-step sign-in” (“Optional for organizations”, state On or Off, link to SC-S03). A section “Request deletion”.
- **Actions.** “Save changes”. “Request deletion” opens a confirm page that asks for the password and a ticked box; afterwards the page shows the chip “Deletion requested” and the button “Cancel deletion request”.
- **States and messages.** “Your organization profile is saved.”; a mission with a contact detail or link is refused (AC-02.3); “Deletion requested. PCC will complete it and email you.” Another organization’s page gives the standard not-allowed page (AC-02.1). Edits after approval do not need a new approval; the administrator can correct or remove content (FR-18) **\[PROPOSED\]**.
- **Layout.** One narrow column of cards.

#### SC-O06 · Connections

Who: approved organization · Address: `/organization/connections`, `/organization/connections/{interest_id}` · FR-14 · UC-CON-04, UC-CON-02 · Prototype D: no (the prototype has nowhere to see released contact details) · Slice 1: new

- **Shows.** The heading “Your connections” and a field “Opportunity” (all, or one) with the button “Show”. One card for each pair: the PCC Connect (first name until connected, full name once connected), the opportunity title and the state chip. Chips: “Waiting for PCC Connect” (the organization expressed interest), “Connected”, “Declined” (the organization declined; first name only, no details), “Ended” (the PCC Connect withdrew; first name only), “Opportunity removed”. The detail page of a connected pair shows the contact panel (full name, email, phone if given, nothing else, Table C-1), the PCC Connect’s profile facts as on the Review card, the opportunity details and “What happens next”. A deleted PCC Connect shows “Former PCC Connect” and no details (AC-14.5).
- **Actions.** Open a card. There is no button to end a connection; only the PCC Connect can withdraw (Section M).
- **States and messages.** Empty: “No connections yet. When you and a PCC Connect both agree, they will appear here.” **\[PROPOSED\]**. Someone else’s pair gives the standard not-allowed page (AC-14.3).
- **Layout.** A list of cards; on a computer the detail page puts the contact panel and the next steps side by side.
- **Notes.** When a connection ends, the details disappear from this page at once (AC-14.4).

### F.11 Administrator screens

Every administrator screen needs a signed-in administrator who has finished two-step sign-in (FR-23); anyone else gets the standard not-allowed page. An administrator who has not set up two-step sign-in can open only SC-S03 (AC-23.1). Administrators see no date of birth and no background-check answer anywhere, and never a password or a two-step secret (A.4).

#### SC-A01 · Home and System status

Who: administrator · Address: `/admin` · FR-16, FR-19, FR-31, FR-33, FR-34 · UC-ADM-01, UC-ADM-06, UC-ADM-13, UC-ADM-14, UC-SYS-01 · Prototype D: yes · Slice 1: rework (slice 1 shows counts and the last ten log entries)

- **Shows.** “Good morning, {first name}” and “Here’s what needs your attention.”; the warnings of Table F-11 at the top, if any; four tiles: “Approve new organizations” (“{n} waiting”, “Their opportunities stay hidden until you approve them”); “Opportunities nobody has answered” (“{n}”, “Open {days}+ days with no interest”); “See reports and export data” (“Numbers for the board, funders and grants”); “Adjust how matching works” (“Choose what matters most when ranking matches”). The “System status” card (Table F-11). A section “All tools” (anchor `#tools`) that links to every administrator screen with a one-line description. “Recent activity”: the five newest log entries with the link “See the whole activity log”.
- **Actions.** Tiles and links open the screens named.
- **States and messages.** With one active administrator: “Only one administrator is active. Add another so you are never locked out.” (AC-31.7).
- **Layout.** Phone: warnings, tiles, status card, tools, stacked. Computer: tiles in two columns with the status card to the right.
- **Notes.** The status card is computed on each visit from `job_runs`, `notifications`, `zip_centroids`, the disk and the settings; it changes nothing (FR-34).

**Table F-11. System status card.**

| Line | Shows | Colour and wording |
| --- | --- | --- |
| Last backup | Date, time and result | “OK”; red “Late” when no good finish in 26 hours and scheduled jobs are enabled; red “Failed” when the last run failed |
| Last reminder run | Date, time, result and the job’s detail, for example “14 reminders created” | “OK”; red “Late” after 26 hours |
| Email retries | Date and time of the last run | Red “Late” after 3 hours |
| Clean-up | Date and time of the last weekly clean-up | Red “Late” after 8 days |
| Failed emails | The count, as a link to the failed list on SC-A12 | Amber “Warning” when above 0 |
| Disk space | Megabytes used by the database, the logos and the backups | No colour |
| ZIP codes loaded | The count | Red when 0, with “No ZIP codes are loaded, so distance cannot be worked out. Run the load-zips command (Section L).” |
| Email | “Live email”, or amber “Emails are saved to the demo outbox and not delivered.” | Amber in a demo mode |
| Administrators | The number active | Amber when it is 1 |

The three “Late” lines apply only while the setting `SCHEDULED_JOBS_ENABLED` is 1; it is 0 in Stage 1 (FR-34). A job that has shown “running” for more than 60 minutes shows “Did not finish” **\[PROPOSED\]**. Every state is a word as well as a colour (UI-07).

#### SC-A02 · Approvals

Who: administrator · Address: `/admin/organizations` · FR-16 · UC-ADM-01 · Prototype D: yes · Slice 1: rework (slice 1 lists all organizations with a status filter and search)

- **Shows.** The heading “Organizations to approve” and “Opportunities go live only after an organization is approved.”; the filter links “Waiting” (the default), “Approved”, “Rejected” and “All”, and a search box (organization name or sign-in email). The “Waiting” list holds only *pending* organizations, oldest first (AC-16.1). One card each: logo or initials, name, city, “Waiting {n} days”, the first 200 characters of the mission, the website or “No website listed. Contact by phone to verify.”, the contact person, the flags “Email not confirmed”, “Waiting for the organization” (PCC asked for information) and “Information received”.
- **Actions.** “Review” opens SC-A03. Decisions are made there, not on the card, so a decision is never made by accident.
- **States and messages.** Empty: “No organizations are waiting.” **\[PROPOSED\]**. A person who is not an administrator gets the standard not-allowed page (AC-16.6).
- **Layout.** Phone: cards stacked. Computer: cards in one wide column.
- **Notes.** The prototype’s automatic “Flagged” line and its “Reported content” list are not built: PCC judges each registration itself, and release 1 has no reporting by users (FR-18; Table F-12).

#### SC-A03 · Organization review

Who: administrator · Address: `/admin/organizations/{uid}` · FR-16 · UC-ADM-01 · Prototype D: yes (as cards) · Slice 1: rework (“Ask for more information” and the verification text are new)

- **Shows.** The organization’s name and status chip; everything it submitted: mission, cause areas, city, ZIP code, website (a plain link), contact person, email, phone (as a call link), “How can PCC verify you?”, the date it registered, whether its email is confirmed, and earlier decisions with the administrator’s name, date and note. A decision form with the field “Note for the organization” (up to 500 characters; the organization will read it) and the buttons “Approve”, “Ask for more information” and “Reject”.
- **Actions.** *Approve* (note optional) sets *approved* and enables publishing. *Ask for more information* (note required) keeps *pending* and records the time. *Reject* (note required) sets *rejected*. Each writes the activity log with the administrator and time and sends N8 (FR-16).
- **States and messages.** “{Name} is approved.”, “We asked {name} for more information.”, “{Name} is rejected.” Reject or ask without a note: “Write a note the organization will read.” **\[PROPOSED\]**. An organization already decided: the page shows “This organization is already {status}.” and changes nothing (AC-16.5). Standard failure when the decision cannot be saved (AC-16.7).
- **Layout.** One column; the decision form sits after the submitted details.
- **Notes.** Any call to the organization happens outside the system.

#### SC-A04 · Attention

Who: administrator · Address: `/admin/attention` · FR-19 · UC-ADM-06 · Prototype D: yes · Slice 1: new

- **Shows.** The heading “Opportunities nobody has answered” and “Active for {days}+ days with no interest. Step in and recruit directly.” ({days} is the “no interest” setting, 10 at the start). One card each, longest open first: organization, title, role type, posted date, a chip “{n} days open”, “0 interested”, and a closed disclosure “Contact organization” with the contact person’s name, email and phone. A record with no posting date shows “Check this record”.
- **Actions.** Open the disclosure. The prototype’s “Add to newsletter” button is not built.
- **States and messages.** Empty: “Every active opportunity has had interest.”
- **Layout.** Cards on every size.

#### SC-A05 · Reports

Who: administrator · Address: `/admin/reports` · FR-20 · UC-ADM-07 · Prototype D: yes · Slice 1: new

- **Shows.** The heading “Reports”; a form with the field “Report” (Organizations, PCC Connects, Opportunities, Connections, Filled roles; Organizations at the start), “Start date” and “End date” (the last 30 days at the start) and the button “Show report”; then the measures of the chosen report from FR-20 as large numbers with plain labels (for Filled roles, “{c} of {s} spots filled ({p}%)” with the percentage never above 100%). For Filled roles a table by cause (posted, filled) with the sentence “An opportunity counts under each cause of its organization.” and a bar chart of the same numbers drawn on the server as an inline picture; the table is the full information and the picture says so in its text. A link “Export data” to SC-A06.
- **Actions.** “Show report” builds the report for the period (Eastern time, both dates included).
- **States and messages.** Empty: “No records in this period.” A bad period (start after end, end in the future, or longer than five years): “Choose a valid period: the start can’t be after the end, the end can’t be in the future, and the period can’t be longer than five years.” **\[PROPOSED\]**. If the calculation fails: “We couldn’t work out the report. Nothing is shown. Please try again.” and no numbers (AC-20.5). Hours are not reported (D8).
- **Layout.** Phone: the form, then the numbers stacked, then the table. Computer: numbers in a row of four.
- **Notes.** The prototype’s “139% of needs posted” is replaced by spots filled of spots posted, which cannot exceed 100% (Table F-12).

#### SC-A06 · Export

Who: administrator · Address: `/admin/export` · FR-21 · UC-ADM-08 · Prototype D: part (two buttons on Reports) · Slice 1: new

- **Shows.** The heading “Export data”. Two cards. **PCC Connects (CSV):** sign-up from and to dates and a status (Active, Deactivated, All); the columns listed in words (first name, last name, email, phone, city, causes, role types, skills, availability summary, sign-up date, status). **Connections (CSV):** from and to dates for the connection date and a status (Connected, Ended, All); the columns (opportunity, organization, PCC Connect name, date connected, status). The sentence “Never exported: date of birth or age, the background-check answer, street address, passwords or any secret.” Each card has the button “Review export”.
- **Actions.** “Review export” opens a confirm page that lists the columns, the number of rows and “This file holds personal data. Keep it private and delete it when you are done.”, with the buttons “Download CSV” and “Cancel”. Only “Download CSV” produces the file (UTF-8, header row, cells starting with = + - or @ made safe, FR-21) and writes the activity-log entry (who, when, category, filters, row count; never the data).
- **States and messages.** A filter that matches nothing: “No records match.” and no file. A request for another column (for example by editing the address) is refused. If the file cannot be built: the page reports the failure and offers no partial file (AC-21.7).
- **Layout.** Two cards stacked on a phone, side by side on a computer.

#### SC-A07 · Matching weights

Who: administrator · Address: `/admin/matching` · FR-17 · UC-ADM-04 · Prototype D: yes · Slice 1: new

- **Shows.** The heading “Matching weights” and “Transparent, rules-based scoring. Adjust how much each factor counts.”; six whole-number fields from 0 to 100, in this order with a one-line help each: “Skill overlap” (how much of the skills an opportunity lists the PCC Connect holds), “Role-type willingness” (whether the PCC Connect accepts this kind of help), “Cause interest” (whether it supports a cause the PCC Connect cares about), “Schedule availability” (how much of it falls in the PCC Connect’s free time), “Commitment level” (whether the kind of commitment suits), “Distance” (how close it is); the running total “Total {n} / 100”; the line “The starting weights were 30, 20, 15, 15, 10 and 10. A weight of 0 turns that factor off.”; and the box “Always excluded, regardless of weights: under the minimum age, a required credential or skill not held, a background check the PCC Connect will not do, no time in common, and a place or work mode the PCC Connect ruled out (too far, in person when they chose remote only, or remote when they chose in person only).” The button is “Save weights”. A link “See changes in the activity log”.
- **Actions.** “Save weights” saves all six together or none (BR-19) and writes the old and new values to the activity log.
- **States and messages.** “Weights saved. They apply from the next results.”; a total other than 100: “The six weights must add up to 100. They add up to {n}.” (nothing changes); a value that is empty, below 0, above 100 or not whole: “Each weight must be a whole number from 0 to 100.” **\[PROPOSED\]**. Standard failure when the save fails.
- **Layout.** One narrow column; a script keeps the total up to date as the numbers change, and the server checks it again.
- **Notes.** There is no preview and no version list (AC-17.8). The prototype’s sliders become number fields, which can be typed and used with a keyboard (Table F-12).

#### SC-A08 · Users

Who: administrator · Address: `/admin/users` · FR-31, FR-38 · UC-ADM-09, UC-ADM-11, UC-ADM-17 · Prototype D: no (added) · Slice 1: rework (slice 1 lists users with Deactivate and Reactivate; search, filters and the review lists are new)

- **Shows.** The heading “Users”; a search box (name or email); a role filter (All roles, PCC Connect, Organization, Administrator); a status filter (All, Active, Deactivated, Deletion requested, No sign-in for 24 months); the button “Search” and the link “Invite an administrator” (SC-A15). A list, newest first, 25 per page **\[PROPOSED\]**, one row each: name, email, role, a status word, created date, last sign-in (“Never” if none). A deleted account shows “Former PCC Connect” or “Former organization” and the status “Deleted”, and is listed only under “All” **\[PROPOSED\]**. No date of birth and no background-check answer appears (AC-31.1).
- **Actions.** The name opens SC-A09. The filters change the list only.
- **States and messages.** No match: “No users match.” With the role PCC Connect and the status “No sign-in for 24 months” and nobody listed: “No PCC Connects have been away that long.” The review list changes nothing and deletes no one (AC-38.3). An account that never signed in is counted from its created date.
- **Layout.** Phone: each user is a card with the name, role and status on top. Computer: a table with the six columns.

#### SC-A09 · User detail

Who: administrator · Address: `/admin/users/{uid}` (with the sub-pages `/deactivate`, `/reactivate`, `/reset-two-step`, `/email` and `/delete`) · FR-30, FR-31 · UC-ADM-09, UC-ADM-10, UC-ADM-11 · Prototype D: no (added) · Slice 1: rework (slice 1 has deactivate and reset two-step as buttons on the list; the detail page, the email change and permanent deletion are new)

- **Shows.** Name, email, role, status, created date, last sign-in; for an organization and an administrator, whether two-step sign-in is on; for an organization, its approval status with a link to SC-A03 and, if it asked, “Deletion requested on {date}”; for a PCC Connect, a link to its profile in SC-A10 (Moderation). If a sign-in email change is waiting: “A sign-in email change is waiting for the person to confirm it. It lapses on {date}.” (the new address is not shown). Never a password, a two-step secret, a date of birth or a background-check answer (AC-31.8).
- **Actions.** *Deactivate* and *Reactivate* (confirm page, nothing erased). *Reset two-step sign-in* (organizations and administrators who have it; confirm page; ends the person’s sessions, AC-23.7). *Change sign-in email*: a form with “New sign-in email” and “Note: how did you check who is asking?” (up to 500 characters, no email address or phone number), then a confirm page; the system emails a link to the new address and nothing else changes until it is opened (UC-ADM-10). *Delete account permanently*: a form with “Note: how did the person ask?” (up to 500 characters, no names, email addresses or phone numbers) and a tick “I understand this cannot be undone”, then a confirm page that lists what is erased and what is kept (FR-30). Each action writes the activity log with ids and roles, and the note where one is required.
- **States and messages.** “{Name} is deactivated.”, “{Name} is active again.”, “Two-step sign-in was reset for {name}.”, “We emailed a confirmation link to the new address. The old address still works until it is confirmed.”, “Account deleted. The person’s details have been erased.” Own account: “You can’t do that to your own account.” (the buttons Deactivate, Reset two-step and Delete are not shown for it, and the email change is refused, AC-31.2, AC-23.8, AC-30.7). Email change without a note: “Tell us how you checked who is asking.” The new address already used or pending for an account: “That email is already in use.” A deletion without a note: “Tell us how the person asked.”; without the tick: “Tick the box to confirm that this cannot be undone.” A note containing an email address or phone number: “Take out any email address or phone number. The note is kept in the activity log.” (all four **\[PROPOSED\]**). The account is already deleted: “This account has already been deleted.” and nothing changes. The invitation or confirmation email cannot be sent: “We couldn’t send that email. Nothing was changed.” Any other failure: the standard failure message.
- **Layout.** One column; actions are grouped under a heading “Actions”, with Delete last under the heading “Delete permanently”.
- **Notes.** Delete is not offered for an administrator account; an administrator who leaves PCC is deactivated instead **\[PROPOSED\]**. Deleting is offered for a PCC Connect or organization account whether or not the person asked through the site.

#### SC-A10 · Moderation

Who: administrator · Address: `/admin/moderation` (review page `/admin/moderation/{kind}/{id}`, kind = organization, PCC Connect or opportunity) · FR-18 · UC-ADM-05 · Prototype D: part (the prototype has a “Reported content” list, which is not built) · Slice 1: new

- **Shows.** The heading “Moderation” and “Find something to review. People can’t report content in this release, so you will notice it yourself.” **\[PROPOSED\]**; one search box “Organization name, PCC Connect name or email, or opportunity title”. Results grouped as Organizations, PCC Connects and Opportunities, each with a status word (Visible or Removed) and “Review”. The *review page* shows the item as other users see it (a PCC Connect’s profile without date of birth or background-check answer), its status, and a history list: date, administrator, action, reason and the *names of the fields changed* (never their values).
- **Actions.** On the review page: a choice of *Remove*, *Restore* or *Correct* (Restore is offered only on a removed item and Remove only on a visible one); for *Correct*, the text fields of the item become editable (a PCC Connect’s credentials note and availability note; an organization’s mission and website; an opportunity’s title and description **\[PROPOSED\]**); the field “Reason (the owner will read it)”, up to 500 characters; the button “Review change”, which opens a confirm page that names the action, the item and who will be told, with “Confirm {action}” and “Cancel”. Confirming saves the change, writes a moderation record and an activity-log entry, and sends N10 (in-app and email) with the reason.
- **States and messages.** “{Item} was removed.”, “{Item} was restored.”, “{Item} was corrected.” No match: “No matches found.” **\[PROPOSED\]**. No reason: “Write a reason the owner will read.” **\[PROPOSED\]**. The item is already removed: the page shows “This item is already removed.” with its status and changes nothing (AC-18.6). Cancel leaves everything unchanged (AC-18.7). If the change cannot be saved the last saved state stays and no notice is sent (AC-18.9). A *Correct* that leaves a text field breaking BR-18 is refused with the message that field uses elsewhere.
- **Layout.** One column.
- **Notes.** The owner can still sign in and sees why the item is hidden (FR-18). Moderation pages never show a date of birth or a background-check answer (AC-18.10).

#### SC-A11 · Pick-lists

Who: administrator · Address: `/admin/terms` (kept from slice 1, so the built tests keep working) · FR-32 · UC-ADM-12 · Prototype D: no (added) · Slice 1: built (list, add, rename, turn off and on); reorder, description and the skill categories are reworked to this specification

- **Shows.** The heading “Pick-lists” and three links: “Causes”, “Role types”, “Skills”. For the chosen list, the items in order, each with its name, description, a status word (On or Off) and, for skills, the category (Professional, Credentials, Languages, Physical, Hands-on; the list is grouped by category). At the start: 13 causes, 7 role types and 35 skills (Appendix B). A form “Add an item”: “Name” (up to 60 characters), “Description” (up to 200 characters, optional) and, for skills, “Category” **\[PROPOSED\]**.
- **Actions.** *Add*, *Edit* (rename or describe), *Move up* and *Move down* (buttons, so the order can be changed without dragging), *Turn off* and *Turn on*. There is no delete (UC-ADM-12 A4). A change applies at once to every form and to matching; a profile that already chose a turned-off item keeps it stored (FR-32).
- **States and messages.** “{Name} was added.”, “Saved.”, “{Name} is off.”, “{Name} is on.” **\[PROPOSED\]**. Empty name: “Enter a name.” Duplicate in the same list (and category): “That name is already in this list.” Turning off the last active item: “At least one item must stay on.” Standard failure when it cannot be saved; the list stays as it was.
- **Layout.** Phone: each item is a card with its buttons under the name. Computer: a table.

#### SC-A12 · Activity log and failed emails

Who: administrator · Address: `/admin/activity` and `/admin/activity/failed-emails` · FR-33 · UC-ADM-13 · Prototype D: no (added) · Slice 1: new (slice 1 shows only the last ten entries on Home)

- **Shows.** Two views switched by links, “Activity log” and “Failed emails ({n})”. The log: filters “From” and “To” dates, “Action” (a menu of plain-language action names; All at the start) and “Who did it” (a text box for a name), the button “Filter”, then a list, newest first, 50 per page **\[PROPOSED\]**: time (Eastern), actor (name and role), action in words, target (for example “Organization 14”). The failed view lists each email whose status is *failed*: notice type, recipient role, attempts, time; never the address or any text. The count in the link equals the count on Home (AC-33.4).
- **Actions.** Filters only. There is no button, form or address that changes or deletes an entry, and a request to try returns not-found or not-allowed and changes nothing (AC-33.2).
- **States and messages.** No matches: “No entries match.” End before start: “Choose a start date that is not after the end date.” The log cannot be read: “We couldn’t load the log. Please try again.” and no partial list. Failed view empty: “No emails have failed.” **\[PROPOSED\]**.
- **Layout.** Phone: each entry is a card (time and action on top). Computer: a table.
- **Notes.** Failed emails are retried by the `retry-emails` command (Section L); this page only lists them. The log shows ids and roles and, for a sign-in email change and a permanent deletion, the administrator’s note; it never shows an email address, date of birth or password (AC-33.3).

#### SC-A13 · Backups

Who: administrator (two-step sign-in finished) · Address: `/admin/backups` (password page `/admin/backups/{file}/download`) · FR-35 · UC-ADM-15 · Prototype D: no (added) · Slice 1: new

- **Shows.** The heading “Backups”; the sentence “A backup is one zip file with a copy of the database and the logos.”; the list, newest first: file name, date and time, size, and the button “Download backup”. The reminder “This file holds everyone’s personal data. Keep it private. PCC deletes downloaded copies after 3 months so the privacy notice stays true.”
- **Actions.** “Download backup” opens a page “Enter your password to download {file name}.” with the field “Your password” and the buttons “Download” and “Cancel”. With the right password the server writes `backup_downloaded` (file name and administrator id) to the activity log and sends the zip file (AC-35.3, AC-35.4).
- **States and messages.** Wrong password: “That password isn’t right.”, no download and no log entry; five password checks in 15 minutes are allowed, then “Too many tries. Please wait 15 minutes and try again.” (both **\[PROPOSED\]** limits). No backups: “No backups yet.” The file is gone: “That backup is no longer available.” A transfer that is cut off changes nothing on the server and can be repeated.
- **Layout.** Phone: each backup is a card. Computer: a table.
- **Notes.** The nightly job keeps the 14 newest backups and the first backup of each of the 3 most recent months (FR-35). In Stage 1 the backup is made by hand with the `backup` command (Section L).

#### SC-A14 · Site details

Who: administrator · Address: `/admin/site` · FR-36 · UC-ADM-16 · Prototype D: no (added) · Slice 1: new

- **Shows.** The heading “Site details” and three fields, each with its help: “PCC phone number” (“Shown on the Call PCC bar, in the footer and in emails.”), “PCC contact email” (“Shown in the footer and in emails.”), “Product name” (“Shown in the page header, in page titles and in emails. 1 to 60 characters.”). A phone number is accepted with spaces, dashes or brackets and with a leading 1 or +1, stored as ten digits and shown as (252) 555-0100. No field for weights, thresholds or reminder hours (AC-36.4).
- **Actions.** “Save site details” saves all three together or none and applies them at once.
- **States and messages.** “Site details saved.” **\[PROPOSED\]**. “Enter a 10-digit phone number, like (252) 555-0100.”, “Enter a valid email address.”, “Enter a name for the site.” Standard failure when the save fails; the old values stay. Leaving without saving changes nothing.
- **Layout.** One narrow column.
- **Notes.** The activity log names the fields changed but not their values.

#### SC-A15 · Invite an administrator

Who: administrator · Address: `/admin/users/new-admin` (kept from slice 1) · FR-31 · UC-ADM-09 · Prototype D: no (added) · Slice 1: rework (slice 1 can add an administrator; the 1-hour emailed link is new)

- **Shows.** The heading “Invite an administrator”, the sentence “They will get an email with a link that works for 1 hour. They choose a password and set up two-step sign-in.”, and the fields “First name”, “Last name” and “Email”.
- **Actions.** “Send invitation” emails the link and logs the invitation (ids and roles only, never the address). The person becomes an administrator only after opening the link and finishing set-up (UC-ADM-09). A second invitation to the same address replaces the first, whose link then stops working **\[PROPOSED\]**.
- **States and messages.** “Invitation sent to {email}. The link works for 1 hour.” The address already has an account: “That email already has an account.” A missing name or a badly formed address: the field-level messages used on sign-up. The email cannot be sent: “We couldn’t send that email. Nothing was changed.” and no invitation is left active. A link used twice or after 1 hour shows the link-problem page (SC-P11); an administrator can send a new invitation (AC-31.3).
- **Layout.** One narrow column.

### F.12 Differences from Prototype D

Prototype D is the selected interface \[TEAM D12\]. Where an approved decision, a client requirement, the database or accessibility makes the prototype impossible or unsafe to build as drawn, this specification changes it and lists the change here. Anything not listed is built as Prototype D shows it. Rows tagged **\[PROPOSED\]** need the team’s confirmation; the rest follow an approved decision.

**Table F-12. Differences from Prototype D.**

| No. | Prototype D shows | This specification | Basis |
| --- | --- | --- | --- |
| 1 | No sign-in, email confirmation or password-reset screens; roles are switched with tabs | Sign-in by email and password, email confirmation, password reset, and two-step sign-in for administrators (F.7, F.8) | FR-22, FR-23 · \[CLIENT\] Oct 12 |
| 2 | Sign-up step 1 asks for name and email | Step 1 also asks for a password, city, phone and ZIP code | \[TEAM D6b\] distance needs a ZIP code; an account needs a password |
| 3 | A “Sign up by phone” option | Not built. A person who cannot use the form calls PCC, and PCC helps them sign up in person | **\[PROPOSED\]** Section M |
| 4 | 8 causes; about 14 skill chips plus a free-text box | The 13 causes and the 35-item skill list in 5 categories (Appendix B), kept by administrators | \[TEAM D3, D4a\] scoring needs defined items |
| 5 | Season and travel as free text; travel as a slider; Format with two choices | Season as a structured choice; travel as one of 5, 10, 25 or 50 miles; Format gains “Either” | \[TEAM D6a, D6b\] |
| 6 | Chips that look like buttons | Real checkboxes and radio buttons that work without JavaScript | F.4 (UI-01 to UI-16) |
| 7 | A whole-number score; a toast on “Not for me”; a footer under hidden items | A score to one decimal; reworded toast and footer; answered and expired items are never shown | \[TEAM D4b\] E.6, E.7 |
| 8 | “need”; “Verified by PCC”; “Messages”; “Postings”; “Ask for PCC Connects” | “opportunity”; “Approved by PCC — a basic approval, not an endorsement”; Messages removed; “Opportunities”; “Post an opportunity” | \[TEAM D1\] for Messages; the other words **\[PROPOSED\]** (PCC does not screen anyone) |
| 9 | A chat on each connection | No chat. “Withdraw” and “What happens next” added; an organization Connections page added | \[TEAM D1\] FR-14, FR-24 |
| 10 | Profile without date of birth or Account link; a demo helper | Date of birth (private) and an Account link added; the demo helper dropped; “profile complete” defined | \[TEAM D5\] minimum age; FR-26 |
| 11 | An organization banner after 21 days | One banner using the single “no interest” setting (10 days at the start) | \[TEAM D10\] FR-19, FR-29 |
| 12 | Post form with title, role, skill chips, date and time | Adds end time, ZIP code, street address (private), a share box and a weekly repeat; skill chips become menus; Edit and Delete added; “Repost” becomes “Copy as new” | \[TEAM D6a, D7\] FR-03, FR-28 |
| 13 | Organization review shows an area in free text | Shows the city only; the street address stays private until a connection | \[TEAM D7\] |
| 14 | Organization details with a button that does nothing; no phone | Edit works; phone added; a deletion request added | \[TEAM D11b\] FR-30 |
| 15 | Approvals with an automatic “Flagged” line and a “Reported content” list | “Ask for more information” with a required note added; the flag line and the report list dropped (no user reporting in release 1) | \[TEAM D11a, D12\] FR-16, FR-18 |
| 16 | Attention with an “Add to newsletter” button | Button not built; the contact details are shown instead | **\[PROPOSED\]** Section M |
| 17 | Reports with “139% of needs posted”, a date-range menu, a chart only, and export buttons on the page | “X of Y spots filled” (never above 100%); start and end dates; a table beside the chart; export moved to its own screen with a confirmation page | \[TEAM D8, D11b\] FR-20, FR-21 |
| 18 | Matching with sliders, a live preview and a short note | Number fields with a running total; no preview; a note that lists the always-excluded cases, including too far and the wrong work mode | \[TEAM D3, D5, D6b\] FR-17, AC-17.8 |
| 19 | Phone and Desktop switch, role tabs, a terms pop-up and the fictional phone (252) 555-0100 | None of these is built; terms are pages; the phone number comes from Site details (SC-A14) | \[TEAM D12\] these were presentation aids |
| 20 | A dashed Call-PCC strip on some pages; no notices, account settings, error pages or administrator tools beyond Home, Approvals, Attention, Reports and Matching | The Call PCC bar on every page; notifications, account settings, error pages, Users, Moderation, Pick-lists, Activity log, Backups, Site details and Invite an administrator added | FR-25, FR-26, FR-31 to FR-36 · \[TEAM D10, D11a, D13\] |

The differences above are the only ones. If a screen in F.7 to F.11 disagrees with Prototype D in a way not listed here, that is an error in this document to be corrected, not a design choice. Decision D12 (Table DL-1) gives the counts twelve, ten and six; they were stated when the decision was made and cannot be rebuilt from the rows above, so this table is the list to build from.

## G. Architecture

This section says how the system is put together, so that Codex builds one application and not several. File names are those of the slice-1 repository (`app/`); “new” means the file does not exist yet. The stack is the one decided in D9: Flask, Python, Jinja2 and SQLite **\[TEAM D9\]**. The course description also lists React and Supabase; that deviation is raised with Dr. Drake in the Final review (B.3).

### G.1 Parts of the system

**Table G-1. Parts of the system.**

| Part | What it is | Where it lives | DFD |
| --- | --- | --- | --- |
| Web application | One Flask 3.1 application in Python. Pages are made on the server with Jinja2. There is no browser framework; the only script is `static/js/site.js` | `app/` | Processes 1.0 to 6.0 |
| Database | One SQLite 3 file, used through Python’s `sqlite3` module. No ORM | `DATABASE_PATH` (default `instance/pcc.db`) | Stores D1 to D8 |
| Logo files | Organization logos, saved under random names, at most 400 × 400 pixels | `UPLOAD_DIR` (default `instance/uploads`) | D2 |
| Backup files | Zip files made by the `backup` command | `BACKUP_DIR` (default `instance/backups`) | D9 (new) |
| Email service | The demo outbox, SMTP, or the Brevo API, chosen by `MAIL_MODE` (G.6) | Outside the application | Process 5.5 |
| Scheduler | PythonAnywhere’s task list in Stage 2; a person at the console in Stage 1 | The host | Processes 5.5 and 5.6 |
| Browser | Any current browser on a phone or computer | The person’s device | The three user groups |

The language is Python 3.13 **\[TEAM DOC\]** (the physical DFD), or the newest 3.x of at least 3.11 that the host offers **\[PROPOSED\]**. The libraries are those in the slice-1 `requirements.txt`: Flask 3.1, Pillow, python-dotenv and gunicorn. No other library is added without writing the reason in the README and in the Change Log.

### G.2 How a request is handled

1. The host’s web server (gunicorn, or the host’s WSGI service) passes the request to Flask through `wsgi.py`.
2. The `before_request` hook (`hooks.py`) opens the database for this request with `PRAGMA foreign_keys = ON`, `journal_mode = WAL` and `busy_timeout = 5000`. It reads the signed session cookie `pcc_session`, checks its `session_version` against the user, and refuses an account that is deactivated or deleted. Every POST must carry the CSRF token.
3. The route (in a blueprint) checks the role with a decorator, validates the form with `forms.py`, and calls one service function.
4. The service function applies the business rule in one database transaction and returns a result, or raises a plain error that carries the message to show.
5. The route renders a Jinja template, or redirects (post, redirect, get). Templates show; they never decide.
6. The `after_request` hook adds the security headers (Section I) and the text-size cookie `pcc_text` is read by the template.
7. Errors become the pages of SC-S04. An unexpected error is logged without personal data and shows the standard failure message.

**Rules for the layers.** Codex must keep these, because the security and matching rules depend on them.

- **R1.** Routes validate and call; services decide and write. A route never writes SQL for a business rule.
- **R2.** Only `match_data.py` reads the matching views, and only `matching.py` computes a score, a label, an order or a reason sentence (E.9).
- **R3.** Contact details leave the database only through `connections.contact_for(interest_id, viewer_id)`, which checks that the connection is *confirmed* and that the viewer is one of its two parties (BR-13).
- **R4.** Every state change of Tables D-2 to D-5 is made by one service function that checks the “from” state itself. No route or template sets a status directly, and a change that is not listed is refused.
- **R5.** Every notice is created through `notify.py`, and every administrator or security action calls `audit()` with identifiers only (I.6).
- **R6.** Free text that another person can read before a connection goes through `textcheck.py` before it is saved (BR-18).

### G.3 Files and modules

**Table G-2. Files and modules.**

| File | Does | Status | DFD |
| --- | --- | --- | --- |
| `app/__init__.py` | Application factory `create_app`, configuration, blueprints, error handlers, template filters | Built, extend | all |
| `app/db.py` | Connection helper, `MIGRATIONS` list, starter pick-lists, `audit()` | Built, extend | all |
| `app/security.py` | Password hashing (scrypt), CSRF, rate limits through `attempts`, TOTP, signed tokens | Built, extend | 1.0, 2.0, 6.0 |
| `app/hooks.py` | Session loading, role decorators, security headers | Built, extend | all |
| `app/forms.py` | Shared validation helpers | Built, extend | all |
| `app/mailer.py` | `send_email()` with the four modes of G.6 | Built, extend | 5.5 |
| `app/main.py` | `/`, `/terms`, `/privacy`, `/healthz`, `/dev/outbox` | Built, extend | — |
| `app/auth.py` | Sign-up, sign-in, verify, reset, settings, two-step, own-account deletion | Built, extend | 1.0, 2.0 |
| `app/profiles.py` | PCC Connect wizard and profile, organization profile and logos | Built, extend | 1.0, 2.0 |
| `app/admin.py` | Administrator blueprint: approvals, users, pick-lists, and the new screens SC-A04 to SC-A15 | Built, extend | 6.0 |
| `app/opportunities.py` | Organization blueprint for opportunities (SC-O02, O03, O04, O06) | New | 3.0, 5.1 |
| `app/PCC Connect.py` | PCC Connect blueprint (SC-V01 to V05, V08) | New | 4.0, 5.1 |
| `app/matching.py` | Pure rules of Section E | New | 4.3, 4.4, 4.5 |
| `app/match_data.py` | Loads the inputs of Table E-27 with a fixed number of queries | New | 4.1, 4.2 |
| `app/connections.py` | Express interest, decline, accept, withdraw, create and end a connection, release contact details | New | 5.1 to 5.4 |
| `app/notify.py` | Creates N1 to N10, applies duplicate keys, sends and retries email | New | 5.5 |
| `app/jobs.py` | Bodies of `send-reminders`, `retry-emails`, `backup`, `purge-old`; writes `job_runs` | New | 5.6, 6.0 |
| `app/accounts.py` | Deactivate, reactivate, anonymize, sign-in email change, invitations | New | 1.0, 2.0, 6.0 |
| `app/moderation.py` | Remove, restore, correct, history | New | 6.0 |
| `app/textcheck.py` | Contact-free text detection (I.4) | New | 1.0, 2.0, 3.0 |
| `app/reports.py`, `app/exports.py` | Report figures; CSV export | New | 6.0 |
| `app/settings.py` | Reads and writes `site_settings` | New | 6.0 |
| `app/cli.py` | All `flask` commands (L.3) | Built, extend | all |
| `app/templates/`, `app/static/` | Pages, `css/site.css`, `js/site.js` | Built, extend | — |
| `tests/` | One file per area; a test is named after its ID in Section K | Built (96 tests), extend | — |

### G.4 Addresses of actions

Screens have the addresses of Table F-5. The addresses below receive form posts and are part of the contract, so that tests can call them. A GET to a POST-only address returns 405.

**Table G-3. Action addresses (POST unless noted).**

| Who | Address | Does |
| --- | --- | --- |
| PCC Connect | `/PCC Connect/opportunities/{id}/interest`, `/not-for-me`, `/save`, `/unsave` | I’m interested; Not for me; Save for later; remove from Saved |
| PCC Connect | `/PCC Connect/connections/{interest_id}/withdraw` (GET shows the confirm page) | Withdraw |
| Organization | `/organization/opportunities/new`, `/{id}/edit`, `/{id}/copy` | Post, save changes, copy as new |
| Organization | `/organization/opportunities/{id}/pause`, `/resume`, `/filled`, `/reopen`, `/delete` (GET `/delete` shows the confirm page) | Status changes of FR-04 |
| Organization | `/organization/review/{opportunity_id}/{PCC Connect_id}/interest`, `/accept`, `/decline` | Express interest in a suggested PCC Connect; accept or decline one who asked |
| Either | `/notifications/{id}` (GET) and `/notifications/read-all` | Open a notice and mark it read; mark all read |
| Administrator | `/admin/organizations/{uid}/review` | Approve, reject, ask for information |
| Administrator | `/admin/matching`, `/admin/site`, `/admin/terms/add`, `/admin/terms/{id}`, `/admin/terms/{id}/up`, `/down` | Save weights; save site details; pick-list changes |
| Administrator | `/admin/users/{uid}/deactivate`, `/reactivate`, `/reset-two-step`, `/email`, `/delete` | Account actions of SC-A09 (each has a GET confirm page) |
| Administrator | `/admin/moderation/{kind}/{id}/remove`, `/restore`, `/correct` | Moderation actions (each has a GET confirm page) |
| Administrator | `/admin/export/{kind}` (GET confirm page; POST downloads), `/admin/backups/{file}/download` | CSV export; backup download after the password check |

### G.5 Transactions, concurrency and time

- **One writer at a time.** SQLite allows one writer. Every service function that changes data opens its transaction with `BEGIN IMMEDIATE`, so two accept actions for the last spot are decided one after the other and the second sees the first (AC-12.5).
- **All or nothing.** A step that changes several rows (a connection, an anonymization, a status change with its notices) is one transaction. If any part fails, nothing is kept and no email is sent (AC-12.6, AC-30.1). Emails are sent after the transaction is committed.
- **Time.** Timestamps are stored in UTC as ISO 8601 text. An opportunity’s start and end are stored as Eastern local date-time text without an offset. The current date for rules is worked out in `America/New_York` by the caller and passed in; `matching.py` never reads the clock. People see Eastern time.
- **Identifiers.** Integer keys. Tokens in links are signed and time-limited; their lifetimes are in I.2.

### G.6 Email

`mailer.send_email(to, subject, body)` is the only way the application sends email. It returns *sent* or *failed* and never raises into a request. The mode comes from `MAIL_MODE`.

| Mode | Behavior | Used |
| --- | --- | --- |
| `outbox` | Writes each message to a file in `OUTBOX_DIR` and shows it at `/dev/outbox` (administrators and development only) | Stage 1 demo |
| `smtp` | Sends through `SMTP_*` settings | Any SMTP service |
| `api` | Posts to the Brevo transactional email interface over HTTPS with `BREVO_API_KEY` | Stage 2 |
| `fake` | Keeps messages in memory and can be told to fail | Automated tests |

Emails are plain text in release 1 **\[PROPOSED\]**. Their wording is in Appendix C. The system status card says when the mode is not delivering (FR-34). The free PythonAnywhere plan limits outgoing web access to a list of sites, so real delivery waits for the paid plan (B.5).

### G.7 Scheduled and maintenance commands

Table D-1 lists the scheduled commands and Section L lists all commands. Each command is a function in `app/jobs.py` or `app/cli.py`, runs with no web request, and records its run in `job_runs` (FR-37). The host starts them: in Stage 2 through its task list, in Stage 1 by hand.

### G.8 Configuration and settings

Three kinds of setting exist, and each value lives in one place only.

**Table G-4. Configuration (environment or `.env` file; never in the repository).**

| Key | Meaning | Default |
| --- | --- | --- |
| `APP_ENV` | `development`, `production` or `test` | `development` |
| `SECRET_KEY` | Signs sessions and links. The application refuses to start in production with a missing or default key | none |
| `DATABASE_PATH`, `UPLOAD_DIR`, `OUTBOX_DIR`, `BACKUP_DIR` | Where files live | under `instance/` |
| `PUBLIC_BASE_URL` | Start of every link written in an email, for example `https://example.org` | none (required in production) |
| `MAIL_MODE`, `MAIL_FROM`, `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD`, `BREVO_API_KEY` | Email (G.6) | `outbox` |
| `TRUST_PROXY` | 1 when the host adds the real address in a forwarded header | 0 |
| `SCHEDULED_JOBS_ENABLED` | 1 when the host runs the scheduled commands; 0 hides the “late” warnings (FR-34) | 0 |

Fixed in code: password minimum 10 characters, minimum age 18, request size limit 3 MB (a logo may be 1 MB), session 12 hours. **Site values** are rows of `site_settings` (H.3): the PCC phone number, PCC contact email and product name, which administrators edit in SC-A14, and the other values of Appendix A, which only the technical helper changes (`flask set-setting`, L.3). The six weights are rows of `matching_rules` and are edited only in SC-A07.

### G.9 Build order

Codex builds in this order. Each step ends with its tests passing before the next begins, and the 96 slice-1 tests keep passing throughout.

**Table G-5. Build order.**

| Step | Build | Done when |
| --- | --- | --- |
| 1 | Migrations 2 and 3 (H.8), `site_settings` seeds, the six `matching_rules` rows, `flask load-zips`, `flask set-setting` | A new database builds from nothing; `load-zips` run twice leaves one row per ZIP code; TC-DATA tests pass |
| 2 | `textcheck.py`, the pick-list changes (descriptions, order, categories, “at least one stays on”), and the audit change to identifiers only | TC-SEC text-check tests and TC-ADM pick-list tests pass |
| 3 | `matching.py` and the golden tests (E.9), before any screen uses them | “ALL ASSERTIONS PASSED”; the 500-pair comparison agrees; no `round(` in the file |
| 4 | Organization side: registration changes, SC-P12, SC-O01, O02, O04, O05 and the opportunity states of Table D-4 | TC-ORG tests pass |
| 5 | `match_data.py` and the PCC Connect screens SC-V01 to V03, V06 to V08, and SC-O03 | TC-MAT and TC-VOL tests pass, including the screen check of E.9 |
| 6 | `connections.py`, SC-V04, V05, O06: interest, decline, accept, withdraw, contact release | TC-CON tests pass, including the race for the last spot |
| 7 | `notify.py`, SC-S01, the bell, N1 to N10, email modes | TC-NOT tests pass |
| 8 | Administrator tools: weights, users and detail, invitations, moderation, reports, export, activity log, backups, site details, system status | TC-ADM tests pass |
| 9 | Scheduled commands, `job_runs`, `purge-old`, anonymization and retention | TC-OPS and TC-DATA tests pass |
| 10 | Terms and privacy pages (Appendix D), accessibility pass, error pages | TC-UI and TC-SEC tests pass |
| 11 | Deployment and handoff package (Section L) | The restore test and the TC-OPS deployment checks are run and recorded |

### G.10 Definition of done

Release 1 is done when all of these are true, and not before:

- Every acceptance criterion of Section C is met, and every test of Section K has been run, with its Actual and Result columns filled in by the person who ran it.
- The golden test ends with “ALL ASSERTIONS PASSED” and the comparison test agrees on all 500 pairs.
- The slice-1 tests and the new tests all pass in one run.
- The content security policy has no inline script or style, and every action works with JavaScript off (F.1).
- A backup has been made and restored into an empty site, and the restored site works (Section L).
- The README, the administrator’s guide and the handoff package of Section L exist.
- `docs/OPEN_QUESTIONS.md` lists every question Codex could not settle from this document.

## H. Database

This section defines every table, column, key, rule, view and migration. It starts from the team’s physical ERD and data dictionary of November 7 \[TEAM DOC\] (16 tables and 2 views, of which 8 tables are built in slice 1), and applies the decisions D1–D13. Section H.12 lists every difference from the team’s files, so that those files can be brought into line (Dr. Drake’s rule: nothing exists only downstream). Where this section and `migration_2.sql` disagree, this section wins.

### H.1 Conventions

- **Engine.** SQLite 3 through Python’s `sqlite3`. Every connection runs `PRAGMA foreign_keys = ON`, `journal_mode = WAL` and `busy_timeout = 5000` (G.2).
- **Keys.** Every table has an integer primary key `id`, except link tables (composite key) and tables keyed by the account (`user_id`, which is also the foreign key to `users`).
- **Types.** `INTEGER`, `TEXT`, `REAL` only. A yes/no is `INTEGER` 0 or 1 with a `CHECK`. A short list of codes (days, time bands, commitments) is `TEXT` holding a JSON array such as `["mon","wed"]`. The codes are those of Table E-1.
- **Time.** A timestamp is UTC ISO 8601 text. An opportunity’s `start_at` and `end_at` are Eastern local date-time text (`YYYY-MM-DDTHH:MM:SS`) without an offset. A date is `YYYY-MM-DD`.
- **Text.** Empty text is `''`, not `NULL`, for text that is shown to people; `NULL` means “never given” for dates, times and the background-check answer.
- **Nothing is deleted by the application** except where H.10 says so. People and organizations are scrubbed in place; opportunities are marked deleted. This keeps every reference valid and keeps report totals (D11b).
- **New or changed.** In the column tables below, **(m2)** means the column is added by migration 2 and **(m3)** by migration 3 (H.8); an unmarked column is built in migration 1.

### H.2 Tables and where they belong

**Table H-1. The 20 tables and 3 views.**

| Table | Data store | Migration | Holds |
| --- | --- | --- | --- |
| `users` | D1, D2, D8 | 1, 3 | Every account: PCC Connect, organization or administrator |
| `backup_codes` | D8 | 1 | One-time two-step recovery codes (hashed) |
| `attempts` | D8 | 1 | Recent failed sign-ins and other rate-limited actions |
| `audit_log` | D8 | 1 | The activity log |
| `invitations` | D8 | 3 | Pending administrator invitations (new) |
| `terms` | D6 | 1 | The three pick-lists: causes, role types, skills |
| `profile_terms` | D1, D2 | 1 | The items a PCC Connect or organization picked |
| `PCC Connect_profiles` | D1 | 1, 2, 3 | What a PCC Connect entered |
| `organization_profiles` | D2 | 1, 3 | What an organization entered, and PCC’s decision |
| `opportunities` | D3 | 2 | The opportunities |
| `opportunity_terms` | D3 | 2 | Skills and credentials an opportunity lists, required or nice to have |
| `interests` | D4 | 2 | One row per PCC Connect and opportunity pair that has an answer |
| `connections` | D4 | 2 | One row per confirmed interest |
| `saved_opportunities` | D4 | 2 | “Save for later” |
| `notifications` | D7 | 2 | In-app notices and emails, one row per channel |
| `matching_rules` | D5 | 2 | The six weights |
| `zip_centroids` | D6 | 2 | ZIP codes with latitude and longitude |
| `moderation_actions` | D8 | 3 | Remove, restore and correct history (new) |
| `job_runs` | D8 | 3 | One row per run of a scheduled command (new) |
| `site_settings` | D8 | 3 | PCC phone, PCC email, product name and the other settings of Appendix A (new) |
| `v_match_PCC Connects`, `v_match_opportunities` | D1, D3 | 3 | Column-limited views for the matching engine |
| `v_PCC Connect_cards` | D1 | 3 | Column-limited view for the organization’s review list (new) |

The data stores are those of the logical DFD \[TEAM DOC\] (D1 PCC Connect Profiles, D2 Organizations and Members, D3 PCC Connect Opportunities, D4 Interests and Connections, D5 Matching Rules and Weights, D6 Reference Data, D7 Notifications, D8 PCC Administrators) plus **D9 Backup files**, which this specification adds (FR-35). Table H-12 gives the full map.

### H.3 Tables and columns

#### `users`

One row per account. A PCC Connect’s or organization’s row stays after deletion, scrubbed (H.10).

| Column | Type and rules | Meaning |
| --- | --- | --- |
| `id` | INTEGER PRIMARY KEY | Account id; also the PCC Connect id and the organization id |
| `email` | TEXT NOT NULL UNIQUE COLLATE NOCASE | Sign-in email. After deletion `deleted-<id>@deleted.invalid` |
| `password_hash` | TEXT NOT NULL | scrypt hash. After deletion the value `!`, which matches no password |
| `role` | TEXT NOT NULL CHECK (role IN ('PCC Connect','organization','admin')) |  |
| `first_name`, `last_name` | TEXT NOT NULL DEFAULT '' | Empty after deletion |
| `email_verified_at` | TEXT | Set when the email link is opened |
| `age_confirmed_at` | TEXT | Set when the 18 or older check passed |
| `is_active` | INTEGER NOT NULL DEFAULT 1 | 0 = deactivated or deleted: cannot sign in, not in matching |
| `created_at` | TEXT NOT NULL |  |
| `last_login_at` | TEXT | Used by the 24-month review (FR-38) |
| `session_version` | INTEGER NOT NULL DEFAULT 0 | Raised to end every session of the account |
| `totp_secret`, `totp_confirmed_at`, `totp_last_step` | TEXT, TEXT, INTEGER NOT NULL DEFAULT 0 | Two-step sign-in (FR-23); the secret is never shown on any page |
| `pending_email` (m3) | TEXT | New sign-in email waiting to be confirmed (UC-ADM-10). Unique among pending values and never equal to another account’s email |
| `pending_email_at` (m3) | TEXT | When the change was requested; the link lapses after 3 days |
| `deleted_at` (m3) | TEXT | Set when the account is scrubbed |
| `email_reminders` (m3) | INTEGER NOT NULL DEFAULT 1 CHECK (email\_reminders IN (0,1)) | “Email me reminders” (FR-26) |
| `terms_accepted_at` (m3) | TEXT | When the terms box was ticked (empty for accounts made before migration 3) |

#### `backup_codes`, `attempts`

Unchanged from migration 1. `backup_codes(id PK, user_id NOT NULL FK users ON DELETE CASCADE, code_hash NOT NULL, used_at)`. `attempts(id PK, key NOT NULL, at NOT NULL)`; the key names the thing counted (for example an address and an action). The sign-in limits are in I.2.

#### `audit_log`

The activity log (FR-33). Rows are only added; no screen, command or route edits or deletes one, except `purge-old` (FR-38).

| Column | Type and rules | Meaning |
| --- | --- | --- |
| `id` | INTEGER PRIMARY KEY |  |
| `at` | TEXT NOT NULL | UTC time |
| `actor_id` | INTEGER | The account that acted; deliberately not a foreign key, so the history survives; empty for the system |
| `action` | TEXT NOT NULL | One of the keys of Table H-9 |
| `target` | TEXT NOT NULL DEFAULT '' | `<type>:<id>`, for example `org:12` or `user:5` |
| `detail` | TEXT NOT NULL DEFAULT '' | Identifiers only, as JSON text; plus the administrator’s note where FR-31 requires one. Never an email address, name, phone number, date of birth, password or message text (AC-33.3) |

#### `invitations` (new, m3)

An administrator invitation (UC-ADM-09). The row exists only until the invitation is used or has lapsed.

| Column | Type and rules | Meaning |
| --- | --- | --- |
| `id` | INTEGER PRIMARY KEY |  |
| `email` | TEXT NOT NULL COLLATE NOCASE | The invited address |
| `first_name`, `last_name` | TEXT NOT NULL |  |
| `token_hash` | TEXT NOT NULL UNIQUE | Hash of the one-time link token; the token itself is only in the email |
| `invited_by` | INTEGER REFERENCES users(id) ON DELETE SET NULL |  |
| `created_at`, `expires_at` | TEXT NOT NULL | The link works for 1 hour |
| `used_at` | TEXT | Set when the person sets a password; the row is then deleted |

#### `terms`, `profile_terms`

Unchanged from migration 1.

| Column | Type and rules | Meaning |
| --- | --- | --- |
| `terms.id` | INTEGER PRIMARY KEY |  |
| `terms.kind` | TEXT NOT NULL CHECK (kind IN ('cause','role','skill')) | Which pick-list |
| `terms.category` | TEXT NOT NULL DEFAULT '' | Skills only: Professional, Credentials, Languages, Physical, Hands-on |
| `terms.name` | TEXT NOT NULL | Unique with `kind` and `category` |
| `terms.description` | TEXT NOT NULL DEFAULT '' | Help text on forms |
| `terms.is_active` | INTEGER NOT NULL DEFAULT 1 | 0 = turned off; ignored by matching (AC-10.6) |
| `terms.sort` | INTEGER NOT NULL DEFAULT 0 | Display order |
| `profile_terms.user_id` | INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE | The PCC Connect or organization |
| `profile_terms.term_id` | INTEGER NOT NULL REFERENCES terms(id) | Part of the primary key with `user_id` |

`UNIQUE (kind, category, name)` is built. An item is never deleted, so `profile_terms` rows never lose their term.

#### `PCC Connect_profiles`

Keyed by the account. `v_match_PCC Connects` and `v_PCC Connect_cards` expose only part of it.

| Column | Type and rules | Meaning |
| --- | --- | --- |
| `user_id` | INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE |  |
| `phone` | TEXT NOT NULL DEFAULT '' | Shown only after a connection |
| `city`, `zip_code` | TEXT NOT NULL DEFAULT '' | `zip_code` is a soft reference to `zip_centroids` (checked on save) |
| `credentials_note`, `availability_note` | TEXT NOT NULL DEFAULT '' | Up to 300 characters each; contact-free (BR-18) |
| `days`, `times`, `commitments` | TEXT NOT NULL DEFAULT '\[\]' | JSON arrays of the codes of Table E-1 |
| `seasonality` | TEXT NOT NULL DEFAULT 'year\_round' CHECK (seasonality IN ('year\_round','school\_year','summer','specific')) |  |
| `format` | TEXT NOT NULL DEFAULT 'either' CHECK (format IN ('in\_person','remote','either')) |  |
| `travel_miles` | INTEGER NOT NULL DEFAULT 25 CHECK (travel\_miles IN (5,10,25,50)) |  |
| `updated_at` | TEXT NOT NULL |  |
| `birth_date` (m2) | TEXT | `YYYY-MM-DD`; used for the age check only; never displayed |
| `background_check_consent` (m2) | INTEGER CHECK (background\_check\_consent IN (0,1)) | 1 willing, 0 not willing, `NULL` never answered |
| `is_hidden` (m3) | INTEGER NOT NULL DEFAULT 0 CHECK (is\_hidden IN (0,1)) | 1 after an administrator removes the profile (FR-18) |

#### `organization_profiles`

Keyed by the account; there is one login per organization (BR-12).

| Column | Type and rules | Meaning |
| --- | --- | --- |
| `user_id` | INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE |  |
| `name` | TEXT NOT NULL | Up to 120 characters. After deletion the words `Former organization` |
| `mission` | TEXT NOT NULL DEFAULT '' | Up to 1,000 characters; contact-free |
| `city`, `zip_code` | TEXT NOT NULL DEFAULT '' |  |
| `contact_name`, `contact_email`, `contact_phone` | TEXT NOT NULL DEFAULT '' | Released only after a connection |
| `website` | TEXT NOT NULL DEFAULT '' | `http` or `https` only |
| `logo_filename` | TEXT NOT NULL DEFAULT '' | Random file name in `UPLOAD_DIR` |
| `status` | TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending','approved','rejected')) |  |
| `review_note` | TEXT NOT NULL DEFAULT '' | PCC’s last note to the organization |
| `reviewed_by` | INTEGER REFERENCES users(id) ON DELETE SET NULL |  |
| `reviewed_at` | TEXT |  |
| `created_at`, `updated_at` | TEXT NOT NULL |  |
| `verification_note` (m3) | TEXT NOT NULL DEFAULT '' | The answer to “How can PCC verify you?” |
| `info_requested_at` (m3) | TEXT | Set when PCC asks for more information; the queue then shows “Waiting for the organization” |
| `info_received_at` (m3) | TEXT | Set when the organization saves its profile after a request; later than `info_requested_at` means “Information received” **\[PROPOSED\]** |
| `deletion_requested_at` (m3) | TEXT | Set by “Request deletion”; cleared by “Cancel deletion request” |
| `is_hidden` (m3) | INTEGER NOT NULL DEFAULT 0 CHECK (is\_hidden IN (0,1)) | 1 after an administrator removes the organization |
| `name_key` (m3) | TEXT NOT NULL DEFAULT '' | The name in lowercase with everything but letters and digits removed; empty after deletion |

A partial unique index on (`name_key`, `zip_code`) for rows with status *pending* or *approved* and a non-empty `name_key` enforces the duplicate rule of FR-01 (H.5).

#### `opportunities`

Created by migration 2 in the form below (no site has run the team’s earlier draft, so this form replaces it).

| Column | Type and rules | Meaning |
| --- | --- | --- |
| `id` | INTEGER PRIMARY KEY |  |
| `organization_id` | INTEGER NOT NULL REFERENCES organization\_profiles(user\_id) ON DELETE CASCADE |  |
| `created_by` | INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE | The organization’s login |
| `role_term_id` | INTEGER NOT NULL REFERENCES terms(id) | The role type (kind = role) |
| `title` | TEXT NOT NULL | Up to 120 characters; contact-free |
| `description` | TEXT NOT NULL DEFAULT '' | Up to 1,000 characters; contact-free |
| `commitment` | TEXT NOT NULL CHECK (commitment IN ('one\_time','short\_term','ongoing')) |  |
| `start_at`, `end_at` | TEXT NOT NULL | Eastern local date-time of the first occurrence. `CHECK (end_at > start_at)` |
| `recurrence` | TEXT NOT NULL DEFAULT 'none' CHECK (recurrence IN ('none','weekly')) |  |
| `city` | TEXT NOT NULL DEFAULT '' |  |
| `zip_code` | TEXT NOT NULL DEFAULT '' | Empty only for a remote opportunity; otherwise it must be in `zip_centroids` when saved |
| `street_address` | TEXT NOT NULL DEFAULT '' | Never shown before a connection (BR-13) |
| `share_address` | INTEGER NOT NULL DEFAULT 0 CHECK (share\_address IN (0,1)) | “Share address after connecting” |
| `work_mode` | TEXT NOT NULL DEFAULT 'on\_site' CHECK (work\_mode IN ('on\_site','hybrid','remote')) | Replaces the draft’s `remote_ok` (D6b) |
| `spots` | INTEGER NOT NULL DEFAULT 1 CHECK (spots BETWEEN 1 AND 999) | PCC Connects needed |
| `min_age` | INTEGER NOT NULL DEFAULT 18 CHECK (min\_age BETWEEN 18 AND 99) |  |
| `background_check` | INTEGER NOT NULL DEFAULT 0 CHECK (background\_check IN (0,1)) |  |
| `expires_on` | TEXT | “Remove this opportunity on”. May be empty, except that a weekly repeat needs it, because it is the last day of the series: `CHECK (recurrence = 'none' OR expires_on IS NOT NULL)` **\[PROPOSED\]** |
| `status` | TEXT NOT NULL DEFAULT 'active' CHECK (status IN ('active','paused','filled','expired')) | Table D-4 |
| `is_hidden` | INTEGER NOT NULL DEFAULT 0 CHECK (is\_hidden IN (0,1)) | 1 after an administrator removes it (FR-18) |
| `deleted_at` | TEXT | Set when the organization deletes it, or when its organization is deleted |
| `submit_key` | TEXT | The one-time key carried by the post form; a unique index makes a second submit fail (AC-03.9) |
| `created_at`, `updated_at` | TEXT NOT NULL |  |

Spots remaining is not stored: it is `spots` minus the number of *confirmed* connections to the opportunity.

#### `opportunity_terms`

`opportunity_id` INTEGER NOT NULL REFERENCES opportunities(id) ON DELETE CASCADE; `term_id` INTEGER NOT NULL REFERENCES terms(id); `is_required` INTEGER NOT NULL DEFAULT 1 CHECK (is\_required IN (0,1)); primary key (`opportunity_id`, `term_id`). One row per skill or credential marked *required* (1) or *nice to have* (0); an item marked “Not needed” has no row. At most 20 rows per opportunity (checked by the application).

#### `interests`

One row for each PCC Connect and opportunity pair that has an answer. The pair has at most one row, so it can be answered once (rule G5, “new”).

| Column | Type and rules | Meaning |
| --- | --- | --- |
| `id` | INTEGER PRIMARY KEY |  |
| `PCC Connect_id` | INTEGER NOT NULL REFERENCES PCC Connect\_profiles(user\_id) ON DELETE CASCADE |  |
| `opportunity_id` | INTEGER NOT NULL REFERENCES opportunities(id) ON DELETE CASCADE | `UNIQUE (PCC Connect_id, opportunity_id)` |
| `initiated_by` | TEXT NOT NULL CHECK (initiated\_by IN ('PCC Connect','organization')) | Who answered first |
| `response` | TEXT NOT NULL CHECK (response IN ('interested','declined')) | The first party’s answer. “Not for me” on a new pair is `declined` |
| `match_score_tenths` | INTEGER CHECK (match\_score\_tenths BETWEEN 0 AND 1000) | The score at the moment of the response in tenths (824 is 82.4); empty when the score was unavailable (E.5). Replaces the draft’s `match_score` |
| `submitted_at` | TEXT NOT NULL |  |
| `decision_status` | TEXT NOT NULL DEFAULT 'pending' CHECK (decision\_status IN ('pending','accepted','declined','withdrawn')) | The other party’s decision; `withdrawn` is the PCC Connect taking the interest back (FR-24) |
| `decision_at` | TEXT | Empty exactly while *pending* |
| `decided_by` | INTEGER REFERENCES users(id) ON DELETE SET NULL | The organization’s login, only when the PCC Connect asked first |
| `withdrawn_at` | TEXT | Set exactly when the status is `withdrawn` |

Row checks: `CHECK (decided_by IS NULL OR initiated_by = 'PCC Connect')`; `CHECK ((decision_status = 'pending') = (decision_at IS NULL))`; `CHECK ((decision_status = 'withdrawn') = (withdrawn_at IS NOT NULL))`; `CHECK (response = 'interested' OR decision_status = 'declined')`. Table H-7 shows how each state of Table D-5 is stored.

#### `connections`

| Column | Type and rules | Meaning |
| --- | --- | --- |
| `id` | INTEGER PRIMARY KEY |  |
| `interest_id` | INTEGER NOT NULL UNIQUE REFERENCES interests(id) ON DELETE CASCADE | One connection per interest |
| `confirmed_at` | TEXT NOT NULL |  |
| `status` | TEXT NOT NULL DEFAULT 'confirmed' CHECK (status IN ('confirmed','ended')) |  |
| `ended_at` | TEXT | `CHECK ((status = 'ended') = (ended_at IS NOT NULL))` |

#### `saved_opportunities`

`PCC Connect_id` INTEGER NOT NULL REFERENCES PCC Connect\_profiles(user\_id) ON DELETE CASCADE; `opportunity_id` INTEGER NOT NULL REFERENCES opportunities(id) ON DELETE CASCADE; `saved_at` TEXT NOT NULL; primary key (`PCC Connect_id`, `opportunity_id`). A saved opportunity is removed when the PCC Connect answers it (F.9).

#### `notifications`

One row for each notice and channel: an in-app row and, where FR-13 says so, an email row.

| Column | Type and rules | Meaning |
| --- | --- | --- |
| `id` | INTEGER PRIMARY KEY |  |
| `user_id` | INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE | The recipient |
| `opportunity_id` | INTEGER REFERENCES opportunities(id) ON DELETE SET NULL | What the notice is about |
| `connection_id` | INTEGER REFERENCES connections(id) ON DELETE SET NULL |  |
| `type` | TEXT NOT NULL CHECK (type IN ('interest\_received','organization\_interested','connection\_confirmed','new\_match','opportunity\_changed','PCC Connect\_withdrew','commitment\_reminder','approval\_decision','ending\_soon','admin\_action')) | N1 to N10 in that order (Table H-8 gives the pairing). Replaces the draft’s four types |
| `channel` | TEXT NOT NULL CHECK (channel IN ('email','in\_app')) |  |
| `delivery_status` | TEXT NOT NULL DEFAULT 'pending' CHECK (delivery\_status IN ('pending','sent','failed','skipped')) | `skipped` is new (FR-13) |
| `subject` | TEXT NOT NULL DEFAULT '' | Short title (the email subject; the notice title) |
| `body` | TEXT NOT NULL DEFAULT '' | The text, written from Appendix C; carries no contact details, last name or score (BR-14) |
| `attempts` | INTEGER NOT NULL DEFAULT 0 | Email attempts so far; at most 3 |
| `dedupe_key` | TEXT NOT NULL UNIQUE | `<channel>:<type>:<user_id>:<event>` so a repeat creates no second row (AC-13.3); the event part is given in Table H-8 |
| `created_at` | TEXT NOT NULL |  |
| `sent_at`, `read_at` | TEXT |  |

#### `matching_rules`

`id` INTEGER PRIMARY KEY; `criterion` TEXT NOT NULL UNIQUE CHECK (criterion IN ('skills','role\_type','cause','schedule','commitment','distance')); `weight` INTEGER NOT NULL CHECK (weight BETWEEN 0 AND 100); `is_active` INTEGER NOT NULL DEFAULT 1 CHECK (is\_active IN (0,1)); `updated_by` INTEGER REFERENCES users(id) ON DELETE SET NULL; `updated_at` TEXT NOT NULL. Migration 2 inserts the six rows with weights 30, 20, 15, 15, 10 and 10 (the order of S1 to S6). The total of 100 is checked by the application when saving (BR-19); a column check cannot do it. `is_active` is kept for compatibility with the team’s design but is always 1 and is not read: a weight of 0 is how a factor is turned off **\[PROPOSED\]**.

#### `zip_centroids`

`zip_code` TEXT PRIMARY KEY, with a check that it is exactly five digits; `city` TEXT NOT NULL DEFAULT ''; `state` TEXT NOT NULL DEFAULT ''; `latitude` REAL NOT NULL CHECK (latitude BETWEEN -90 AND 90); `longitude` REAL NOT NULL CHECK (longitude BETWEEN -180 AND 180). Loaded once by `flask load-zips` from the Census ZIP-code file; never edited in the application. Running the command again updates rows and adds none twice (AC-37.4).

#### `moderation_actions` (new, m3)

| Column | Type and rules | Meaning |
| --- | --- | --- |
| `id` | INTEGER PRIMARY KEY |  |
| `at` | TEXT NOT NULL |  |
| `admin_id` | INTEGER REFERENCES users(id) ON DELETE SET NULL |  |
| `target_type` | TEXT NOT NULL CHECK (target\_type IN ('organization','PCC Connect','opportunity')) |  |
| `target_id` | INTEGER NOT NULL | The organization or PCC Connect account id, or the opportunity id |
| `action` | TEXT NOT NULL CHECK (action IN ('remove','restore','correct')) |  |
| `fields` | TEXT NOT NULL DEFAULT '' | For *correct*: the names of the fields changed, comma separated; never their values |
| `reason` | TEXT NOT NULL | Up to 500 characters; the owner is shown it (N10). After the owner’s account is deleted: `Erased with the account.` |

#### `job_runs` (new, m3)

`id` INTEGER PRIMARY KEY; `job` TEXT NOT NULL CHECK (job IN ('send-reminders','retry-emails','backup','purge-old')); `started_at` TEXT NOT NULL; `finished_at` TEXT; `status` TEXT NOT NULL CHECK (status IN ('running','ok','failed')); `detail` TEXT NOT NULL DEFAULT '' (one line such as “14 reminders created”, never personal data). One row for each run. The System status card reads the newest *ok* row and the newest row of each job (FR-34).

#### `site_settings` (new, m3)

`key` TEXT PRIMARY KEY; `value` TEXT NOT NULL; `updated_at` TEXT NOT NULL; `updated_by` INTEGER REFERENCES users(id) ON DELETE SET NULL. Migration 3 inserts the rows of Appendix A with their starting values. The application reads them through `settings.py`, which checks each value’s type and range when it is written.

### H.4 Foreign keys and delete rules

**Table H-2. Foreign keys.** CASCADE removes the row with its parent. SET NULL clears the link and keeps the row. No action means the parent cannot be removed while rows point at it.

| Child column | Parent | ON DELETE | May be blank |
| --- | --- | --- | --- |
| `backup_codes.user_id` | `users.id` | CASCADE | No |
| `profile_terms.user_id` | `users.id` | CASCADE | No |
| `profile_terms.term_id` | `terms.id` | No action | No |
| `PCC Connect_profiles.user_id` | `users.id` | CASCADE | No |
| `organization_profiles.user_id` | `users.id` | CASCADE | No |
| `organization_profiles.reviewed_by` | `users.id` | SET NULL | Yes |
| `opportunities.organization_id` | `organization_profiles.user_id` | CASCADE | No |
| `opportunities.created_by` | `users.id` | CASCADE | No |
| `opportunities.role_term_id` | `terms.id` | No action | No |
| `opportunity_terms.opportunity_id` | `opportunities.id` | CASCADE | No |
| `opportunity_terms.term_id` | `terms.id` | No action | No |
| `interests.PCC Connect_id` | `PCC Connect_profiles.user_id` | CASCADE | No |
| `interests.opportunity_id` | `opportunities.id` | CASCADE | No |
| `interests.decided_by` | `users.id` | SET NULL | Yes |
| `connections.interest_id` | `interests.id` | CASCADE | No |
| `saved_opportunities.PCC Connect_id` | `PCC Connect_profiles.user_id` | CASCADE | No |
| `saved_opportunities.opportunity_id` | `opportunities.id` | CASCADE | No |
| `notifications.user_id` | `users.id` | CASCADE | No |
| `notifications.opportunity_id` | `opportunities.id` | SET NULL | Yes |
| `notifications.connection_id` | `connections.id` | SET NULL | Yes |
| `matching_rules.updated_by` | `users.id` | SET NULL | Yes |
| `invitations.invited_by` | `users.id` | SET NULL | Yes |
| `moderation_actions.admin_id` | `users.id` | SET NULL | Yes |
| `site_settings.updated_by` | `users.id` | SET NULL | Yes |

**Not foreign keys, on purpose.** `audit_log.actor_id` (the history must outlive any account). The `zip_code` of `PCC Connect_profiles`, `organization_profiles` and `opportunities` points softly at `zip_centroids.zip_code`; the application checks it when saving. `moderation_actions.target_id` points at a different table for each `target_type`.

The application never deletes a row of `users`, `PCC Connect_profiles`, `organization_profiles`, `opportunities`, `interests` or `connections`: accounts are scrubbed and opportunities marked deleted (H.10). The CASCADE rules are a safety net for tests and for resetting a demo database.

### H.5 Indexes and uniqueness

**Table H-3. Indexes.** Uniqueness already written in a column definition (`users.email`, `terms` name, `interests` pair, `connections.interest_id`, `matching_rules.criterion`, `notifications.dedupe_key`, `invitations.token_hash`) is not repeated.

| Index | On | Serves |
| --- | --- | --- |
| `attempts_key_at` | `attempts (key, at)` | Counting recent failed sign-ins (built) |
| `ix_users_role` | `users (role, is_active)` **\[PROPOSED\]** | Users list and filters (SC-A08) |
| `ux_users_pending_email` | Unique on `users (pending_email)` where it is not empty, case ignored | One pending change per address |
| `ix_audit_at`, `ix_audit_action` | `audit_log (at)` and `(action, at)` | Activity log filters and `purge-old` |
| `profile_terms_term` | `profile_terms (term_id, user_id)` | Finding people with a skill or cause |
| `ix_org_status` | `organization_profiles (status, created_at)` | Approval queue |
| `ux_org_name_zip` | Unique on `organization_profiles (name_key, zip_code)` where `status` is *pending* or *approved* and `name_key` is not empty | Duplicate registrations (FR-01) |
| `ix_opp_status_exp` | `opportunities (status, expires_on)` | Active list; expiry job |
| `ix_opp_org` | `opportunities (organization_id, deleted_at)` | An organization’s opportunities |
| `ux_opp_submit_key` | Unique on `opportunities (submit_key)` where it is not empty | Double submit (AC-03.9) |
| `ix_oppterms_term` | `opportunity_terms (term_id)` | Required-skill lookups |
| `ix_int_opp` | `interests (opportunity_id, decision_status)` | Interested PCC Connects, answered pairs |
| `ix_int_vol` | `interests (PCC Connect_id, decision_status)` **\[PROPOSED\]** | A PCC Connect’s answered pairs and Connections |
| `ix_saved_opp` | `saved_opportunities (opportunity_id)` | Clean-up when an opportunity goes |
| `ix_notif_user` | `notifications (user_id, read_at)` | The bell and the notices page |
| `ix_notif_status` | `notifications (delivery_status, created_at)` | Pending and failed emails |
| `ix_mod_target` | `moderation_actions (target_type, target_id, at)` | Moderation history of one item |
| `ix_jobruns_job` | `job_runs (job, started_at)` | Newest run of each job |
| `ix_invitations_email` | `invitations (email)` | Replacing an earlier invitation |

### H.6 Views

Matching and the organization’s review list read PCC Connects and opportunities only through these views (AC-11.8). A view is the only place where the “hidden”, “deleted” and “deactivated” filters are written, so no screen can forget them.

**Table H-4. The three views.**

| View | Columns | Rows included | Read by |
| --- | --- | --- | --- |
| `v_match_PCC Connects` | `PCC Connect_id` (users.id), `first_name`, `created_at` (of the account), `birth_date`, `city`, `zip_code`, `days`, `times`, `commitments`, `seasonality`, `format`, `travel_miles`, `background_check_consent`, `email_confirmed` (1 when the email link was opened) | Role *PCC Connect*; `is_active` = 1; not deleted; `PCC Connect_profiles.is_hidden` = 0. The loader adds the condition `email_confirmed` = 1 when it builds an organization’s list | `match_data.py` only |
| `v_match_opportunities` | `opportunity_id`, `organization_id`, `org_name`, `org_city`, `org_mission`, `org_logo`, `org_approved` (1 when the status is *approved*), `title`, `description`, `role_term_id`, `role_name`, `commitment`, `start_at`, `end_at`, `recurrence`, `city`, `zip_code`, `work_mode`, `spots`, `spots_left` (spots minus confirmed connections), `min_age`, `background_check`, `expires_on`, `status`, `created_at` | Not deleted; `is_hidden` = 0; its organization active, not deleted and not hidden | `match_data.py` only |
| `v_PCC Connect_cards` | `PCC Connect_id`, `first_name`, `city`, `credentials_note`, `availability_note`, `days`, `times`, `commitments`, `seasonality`, `created_at`, `email_confirmed` | The same rows as `v_match_PCC Connects` | The review list SC-O03 only, for PCC Connects who have not connected **\[PROPOSED\]** |

The views leave out, on purpose: email, phone, last name, password and sign-in columns, street address, share-address box, the creator’s id, the organization’s contact person, email, phone and website, and the date of birth for `v_PCC Connect_cards`. `birth_date` is in `v_match_PCC Connects` for the age check and is never returned by `matching.py` (E.1). `v_PCC Connect_cards` exists because the review list must show the two notes, which matching does not need; without it the notes would force a second route into the full profile table.

### H.7 Rules the application enforces across rows

A column check cannot express these, so the code does, in the named place, and Section K tests each.

**Table H-5. Cross-row rules.**

| No. | Rule | Enforced in |
| --- | --- | --- |
| 1 | The six weights are whole numbers 0 to 100 and add up to exactly 100 (BR-19). With any other total the engine gives no scores | `admin.py` on save; `matching.py` on use |
| 2 | Each pick-list keeps at least one active item (AC-32.4) | `admin.py` |
| 3 | Confirmed connections never exceed `spots` (AC-12.5) | `connections.py`, inside `BEGIN IMMEDIATE` |
| 4 | An interest with `decision_status` *accepted* has exactly one connection, and no other interest has one | `connections.py` |
| 5 | Only an *approved*, active, not-hidden organization can publish (BR-02) | `opportunities.py` |
| 6 | A ZIP code saved on a profile or opportunity exists in `zip_centroids`; a remote opportunity may have none (AC-03.4) | `forms.py` |
| 7 | At most 20 skills and credentials per opportunity | `opportunities.py` |
| 8 | No sign-in email equals another account’s email or pending email (AC-31.4) | `accounts.py` |
| 9 | An administrator cannot deactivate, reset, change the email of, or delete their own account, and an administrator account cannot be deleted (AC-23.8, AC-30.7) | `accounts.py` |
| 10 | Free text another person reads before a connection is contact-free (BR-18): a PCC Connect’s `credentials_note` and `availability_note`, an opportunity’s `title` and `description`, an organization’s `mission` | `textcheck.py`, before every save, including an administrator’s *Correct* |
| 11 | The date of birth is checked once for 18 or older; under 18 nothing is saved (FR-06) | `profiles.py`, `auth.py` |
| 12 | A status changes only as Tables D-2 to D-5 allow (R4) | The service function for that row |

### H.8 Migrations

The schema is versioned with `PRAGMA user_version`. A migration is one SQL string appended to `MIGRATIONS` in `db.py`, runs in one transaction, and is never edited after release; later changes become migration 4 and up. Every added column has a default, because SQLite requires one for `ADD COLUMN`.

**Table H-6. Migrations.**

| No. | Status | Contents |
| --- | --- | --- |
| 1 | Built (slice 1) | `users`, `backup_codes`, `attempts`, `audit_log`, `terms`, `profile_terms`, `PCC Connect_profiles`, `organization_profiles` |
| 2 | New | `ALTER TABLE PCC Connect_profiles` adds `birth_date` and `background_check_consent`. Creates `opportunities`, `opportunity_terms`, `interests`, `connections`, `saved_opportunities`, `notifications`, `matching_rules` (and inserts its six rows) and `zip_centroids`, each in the form of H.3, with their indexes from H.5 |
| 3 | New | `ALTER TABLE users` adds `pending_email`, `pending_email_at`, `deleted_at`, `email_reminders`, `terms_accepted_at`. `ALTER TABLE organization_profiles` adds `verification_note`, `info_requested_at`, `info_received_at`, `deletion_requested_at`, `is_hidden`, `name_key`. `ALTER TABLE PCC Connect_profiles` adds `is_hidden`. Creates `moderation_actions`, `job_runs`, `invitations` and `site_settings` (and inserts the rows of Appendix A). Creates the three views and the remaining indexes of H.5. One data step: the `detail` of old `audit_log` rows whose actions stored a name or email (`org_approved`, `org_rejected`, `mfa_reset`, `user_activated`, `user_deactivated`, `admin_invited`) is set to empty, so the log keeps identifiers only. After migration 3 the code fills `name_key` for existing organizations |

The views are created in migration 3 because they read columns that migration 3 adds. The team’s earlier `migration_2.sql` is replaced by migrations 2 and 3 above; H.12 lists every difference.

### H.9 How states, notices and log entries are stored

**Table H-7. How each state is stored.** The states are those of Tables D-2 to D-5. A state that is “derived” has no column of its own.

| State | Stored as |
| --- | --- |
| PCC Connect, registered, email not confirmed | `users.email_verified_at` empty, `is_active` 1, `deleted_at` empty |
| PCC Connect, active | `email_verified_at` set, `is_active` 1, `deleted_at` empty |
| Account deactivated | `is_active` 0, `deleted_at` empty |
| Account deleted | `deleted_at` set, `is_active` 0 |
| Organization, pending | `organization_profiles.status` = *pending* |
| Pending, waiting for the organization | *pending*, `info_requested_at` set and `info_received_at` empty or earlier than it |
| Pending, information received | *pending*, `info_received_at` later than `info_requested_at` |
| Organization approved or rejected | `status` = *approved* or *rejected* |
| Deletion requested | `deletion_requested_at` set |
| Removed by an administrator | `is_hidden` = 1 on the profile or the opportunity |
| Opportunity active, paused, filled, expired | `opportunities.status` |
| Opportunity deleted | `deleted_at` set (status unchanged) |
| Opportunity hidden because its organization is deactivated, deleted or removed | Derived by the views (H.6) |
| Pair: Waiting for organization | `interests`: `initiated_by` *PCC Connect*, `response` *interested*, `decision_status` *pending*; no connection |
| Pair: Waiting for PCC Connect | `initiated_by` *organization*, `response` *interested*, `decision_status` *pending*; no connection |
| Pair: Connected | `response` *interested*, `decision_status` *accepted*; a `connections` row with `status` *confirmed* (either side may have asked first) |
| Pair: Not selected this time | `initiated_by` *PCC Connect*, `decision_status` *declined*, `decided_by` the organization’s login |
| Pair: Not for me, a new pair | `initiated_by` *PCC Connect*, `response` *declined*, `decision_status` *declined* |
| Pair: Not for me, after the organization asked | `initiated_by` *organization*, `response` *interested*, `decision_status` *declined* |
| Pair: withdrawn before a connection | `decision_status` *withdrawn*, `withdrawn_at` set; no connection |
| Pair: Ended (withdrawn after a connection, or the account was deleted) | `decision_status` *withdrawn* where the PCC Connect took it back, otherwise unchanged; the connection has `status` *ended* and `ended_at` set |
| Pair: Opportunity removed | Derived: the opportunity has `deleted_at` or `is_hidden`; a connection to a deleted opportunity is *ended* |

**Table H-8. Notice types and their duplicate keys.** The full `dedupe_key` is `<channel>:<type>:<user_id>:<event>`, with the channel `in_app` or `email`.

| No. | `type` | Recipient (`user_id`) | Channels | Event part of the key |
| --- | --- | --- | --- | --- |
| N1 | `interest_received` | The organization | In-app, email | `opp<id>:vol<id>` |
| N2 | `organization_interested` | The PCC Connect | In-app, email | `opp<id>` |
| N3 | `connection_confirmed` | Each of the two parties | In-app, email | `conn<id>` |
| N4 | `new_match` | The PCC Connect | In-app | `opp<id>` |
| N5 | `opportunity_changed` | Each PCC Connect with a pending interest or a connection | In-app, email | `opp<id>:<time of the change>` |
| N6 | `PCC Connect_withdrew` | The organization | In-app, email | `int<id>` |
| N7 | `commitment_reminder` | Each of the two parties | In-app, email unless reminders are off | `conn<id>:<date of the occurrence>` |
| N8 | `approval_decision` | The organization | In-app, email | `org<id>:<time of the decision>` |
| N9 | `ending_soon` | The organization | In-app, email unless reminders are off | `opp<id>:<end date>` |
| N10 | `admin_action` | The owner of the item | In-app, email | `mod<id of the moderation record>` |

**Table H-9. Activity-log actions.** The built actions keep their names. “Target” is the `target` text; “Detail” is what `detail` may hold. Nothing in `detail` is a name, email address, phone number or date of birth.

| `action` | Shown in the log as | Target | Detail |
| --- | --- | --- | --- |
| `org_approved`, `org_rejected`, `org_info_requested` | Approved, Rejected, or Asked for information (an organization) | `org:<id>` | Empty |
| `weights_changed` | Changed the matching weights | `matching` | The old and new six numbers |
| `content_removed`, `content_restored`, `content_corrected` | Removed, Restored or Corrected content | `organization:<id>`, `PCC Connect:<id>` or `opportunity:<id>` | The moderation record id |
| `user_deactivated`, `user_activated` | Deactivated or Reactivated an account | `user:<id>` | Empty |
| `mfa_reset` | Reset two-step sign-in | `user:<id>` | Empty |
| `email_change_requested`, `email_change_confirmed` | Asked for, or completed, a sign-in email change | `user:<id>` | The administrator’s note (requested only) |
| `account_deleted` | Deleted an account | `user:<id>` | The role; for an administrator’s deletion also the note |
| `deletion_requested`, `deletion_request_cancelled` | An organization asked to be deleted, or cancelled | `org:<id>` | Empty |
| `admin_invited`, `admin_invite_accepted` | Invited, or accepted an invitation as, an administrator | `invitation:<id>` or `user:<id>` | Empty |
| `term_added`, `term_updated` | Added or changed a pick-list item | `<kind>:<id>` | The names of the fields changed, never their values |
| `site_details_changed` | Changed the site details | `site` | The names of the fields changed |
| `export_PCC Connects`, `export_connections` | Exported data | `export` | The filters used and the number of rows |
| `backup_downloaded` | Downloaded a backup | `backup` | The file name |
| `password_changed`, `password_reset`, `mfa_enabled`, `mfa_disabled`, `mfa_codes_regenerated` | Sign-in security events | `user:<id>` (the person’s own) | Empty |

### H.10 Deleting, scrubbing and keeping

Deleting an account erases the person’s details in place and keeps anonymous history (D11b, FR-30). The whole step is one transaction (G.5); if any part fails, nothing changes (UC-ADM-11 A6).

**Table H-10. What a deletion does.**

| Table | PCC Connect account deleted | Organization account deleted |
| --- | --- | --- |
| `users` | Names emptied; `email` becomes `deleted-<id>@deleted.invalid`; `password_hash` becomes `!`; `email_verified_at`, `last_login_at`, the `totp_` columns and `pending_email` cleared; `is_active` 0; `deleted_at` set; `session_version` raised. Kept: `id`, `role`, `created_at`, `age_confirmed_at`, `terms_accepted_at`, `email_reminders` | The same |
| `backup_codes` | Rows removed | Rows removed |
| `PCC Connect_profiles` | `phone`, `city`, `zip_code` and both notes emptied; the three lists set to `[]`; `birth_date` and the background-check answer cleared; season, format and travel reset to their defaults; the row stays | Not applicable |
| `organization_profiles` | Not applicable | `name` becomes `Former organization`; mission, city, ZIP code, contact person, email, phone, website, `review_note`, `verification_note` and `name_key` emptied; the logo file is removed from disk and `logo_filename` emptied; `status` and `deletion_requested_at` kept |
| `profile_terms`, `saved_opportunities` | Rows removed | `profile_terms` rows removed |
| `notifications` | The person’s own rows removed | The organization’s own rows removed |
| `interests` | Kept; *pending* ones become *withdrawn* | Kept unchanged |
| `connections` | *Confirmed* ones become *ended* | Connections to its opportunities become *ended* |
| `opportunities` | Not applicable | `deleted_at` set; `description` and `street_address` emptied; title, dates, spots and status kept so counts hold |
| `moderation_actions` | `reason` becomes `Erased with the account.` where the person is the target | The same, for the organization and its opportunities |
| `audit_log` | Kept; it holds identifiers only | Kept |

The other side is told without names: N6 for a PCC Connect (to each organization with a pending interest or connection), N5 for an organization (to each PCC Connect with a pending interest or connection) (FR-30). A PCC Connect deleting their own account runs the same steps with no administrator. When an organization deletes one opportunity, only that opportunity is marked deleted, its connections end, its saved rows are removed, and N5 goes out (Table D-4).

**Table H-11. How long data is kept.** These periods are proposals for PCC’s board **\[PROPOSED\]** (D11b); the privacy notice states them (Appendix D).

| Data | Kept | Removed by |
| --- | --- | --- |
| Notices (`notifications`) | 12 months from `created_at` | `purge-old`, weekly |
| Activity log | 3 years | `purge-old` |
| Sign-in attempt records | 1 day | `purge-old` |
| Administrator invitations | Until used or expired; an expired row is removed after 1 day | The use of the link; `purge-old` |
| Accounts, interests, connections, opportunities | Without limit, but personal details are erased on deletion. A PCC Connect with no sign-in for 24 months is only listed for review | Deletion (Table H-10); nothing is automatic |
| Run records (`job_runs`) | Without limit (a few kilobytes a day) **\[PROPOSED\]** | — |
| Backups | The 14 newest and the first of each of the 3 most recent months; downloaded copies are deleted by PCC after 3 months | `backup` command; PCC |
| Logo files | While the organization keeps them | Replacement; organization deletion |

### H.11 Stores and files

**Table H-12. Data stores.**

| Store | Name | Tables and files |
| --- | --- | --- |
| D1 | PCC Connect Profiles | `PCC Connect_profiles`, `profile_terms` and `users` (role *PCC Connect*); view `v_PCC Connect_cards` |
| D2 | Organizations and Members | `organization_profiles`, `profile_terms` and `users` (role *organization*); logo files in `UPLOAD_DIR` |
| D3 | PCC Connect Opportunities | `opportunities`, `opportunity_terms` |
| D4 | Interests and Connections | `interests`, `connections`, `saved_opportunities` |
| D5 | Matching Rules and Weights | `matching_rules` |
| D6 | Reference Data | `terms`, `zip_centroids` |
| D7 | Notifications | `notifications` |
| D8 | PCC Administrators | `users` (role *admin*), `backup_codes`, `attempts`, `audit_log`, `invitations`, `moderation_actions`, `job_runs`, `site_settings` |
| D9 | Backup files (new) | Zip files in `BACKUP_DIR` |

### H.12 Differences from the team’s physical ERD and migration

The team’s physical ERD and `migration_2.sql` of November 7 are the baseline. Each difference below follows a decision of this specification and must be carried into those files (the Change Log says where).

**Table H-13. Differences.**

| No. | In the team’s files | In this specification | Reason |
| --- | --- | --- | --- |
| 1 | `interests.match_score` whole number 0 to 100 | `match_score_tenths` 0 to 1000 | \[TEAM D4b\] one decimal with exact arithmetic |
| 2 | `decision_status` has three values; no withdrawal columns | Adds *withdrawn* and `withdrawn_at`, with row checks | \[TEAM D10\] FR-24 |
| 3 | No link between `response` and `decision_status` | A *declined* first response is also a *declined* decision | **\[PROPOSED\]** stores “Not for me” on a new pair |
| 4 | `connections` has no end time | Adds `ended_at` with a row check | \[TEAM D10\] FR-24, FR-30 |
| 5 | Four notice types; status *pending*, *sent*, *failed* | Ten types (N1 to N10); adds *skipped*; adds `subject`, `body`, `attempts`, `dedupe_key` | \[TEAM D10, D11a\] FR-13 |
| 6 | `opportunities.remote_ok` (yes or no) | `work_mode` (*on\_site*, *hybrid*, *remote*) | \[TEAM D6b\] |
| 7 | `expires_on` required | Optional, but required for a weekly repeat | FR-03 **\[PROPOSED\]** |
| 8 | No hidden, deleted or double-submit columns | Adds `is_hidden`, `deleted_at`, `submit_key`; more row checks | \[TEAM D11\] FR-18, FR-04, AC-03.9 |
| 9 | `users` as built | Adds `pending_email`, `pending_email_at`, `deleted_at`, `email_reminders`, `terms_accepted_at` | \[TEAM D10, D11a, D11b\] |
| 10 | `organization_profiles` as built | Adds `verification_note`, `info_requested_at`, `info_received_at`, `deletion_requested_at`, `is_hidden`, `name_key` | \[TEAM D11\] FR-01, FR-16 |
| 11 | `PCC Connect_profiles` allows any text in `seasonality`, `format` and any `travel_miles` | Adds `is_hidden`; checks on those three columns | \[TEAM D6a, D6b\] |
| 12 | 16 tables, 2 views | 20 tables, 3 views: adds `moderation_actions`, `job_runs`, `site_settings`, `invitations` and `v_PCC Connect_cards` | \[TEAM D11a, D13\] |
| 13 | Views omit `created_at`, `work_mode` and organization details | Added, with `email_confirmed`; views are made in migration 3 | E.5 tie-break; FR-05; G6 |
| 14 | `matching_rules.is_active` used | Kept, always 1 and not read; a weight of 0 turns a factor off | **\[PROPOSED\]** |
| 15 | Deleting a user cascades and removes history (open decision 21) | Scrub in place; the CASCADE rules remain only as a safety net | \[TEAM D11b\] |
| 16 | `audit_log.detail` may hold names and emails (built code) | Identifiers only; old details blanked in migration 3 | \[TEAM D11b\] AC-33.3 |
| 17 | Eight stores D1 to D8 | Adds D9 Backup files | \[TEAM D13\] FR-35 |
| 18 | Open decision 9: only 6.0 writes the log | Sign-in security events by 1.0 and 2.0 are also logged (FR-33); the DFD needs the extra flows | Team’s own open item |

## I. Security and privacy

This section says how PCC Connect protects people and their information. It carries out NFR-02 (privacy), NFR-03 (data security) and NFR-06 (age) and the rules BR-03, BR-08, BR-13, BR-14 and BR-18. Section J turns each of those into something that can be measured, and Section K tests every control named here (Table I-8 lists the tests).

Five rules apply everywhere.

- **The server decides.** Every rule is checked on the server. A hidden button, a disabled field or a script in the browser is never the only protection (Section C.8).
- **Deny by default.** A page or action that no rule allows is refused. A new route is closed until someone writes the role check for it.
- **Share the least.** A screen, a notice, an export or a log entry holds only the fields it needs, chosen from a fixed list (Table I-3). Nothing is read with “all columns” and then trimmed.
- **Identifiers, not names.** The activity log, the server log and the run records hold ids, never names, email addresses, phone numbers or dates of birth (I.6).
- **Free does not mean less protected.** Stage 1 costs nothing (Section L), and every control in this section is on in Stage 1 as well as in Stage 2.

### I.1 Roles and what each may do

There are four kinds of visitor: a **visitor** who is not signed in, a **PCC Connect**, an **organization** (waiting for approval, rejected, or approved) and an **administrator**. The role is stored on the account and read by the server at every request; it is never taken from the browser. Administrators are created only by invitation or by the `create-admin` command (FR-31, Section L.3); nobody can become an administrator by editing a form.

**Table I-1. Who may do what.**

| What the person does | Visitor | PCC Connect | Organization waiting or rejected | Organization approved | Administrator |
| --- | --- | --- | --- | --- | --- |
| Open the public pages (start page, help, terms, privacy notice, sign-in, sign-up) | Yes | Yes | Yes | Yes | Yes |
| Register | Yes | — | — | — | Only by invitation |
| Sign in, change the password, use Account settings | — | Yes | Yes | Yes | Yes |
| Two-step sign-in | — | Not offered | Optional | Optional | Required |
| Edit own profile | — | Own only | Own only | Own only | — |
| Post, edit, pause, fill, copy or delete opportunities | — | — | No (BR-02) | Own only | — |
| Hide, restore, correct or remove another person’s content | — | — | — | — | Yes (FR-18) |
| See ranked opportunities and the reasons | — | Own list | — | — | — |
| See the eligible PCC Connects for an opportunity | — | — | — | Own opportunities only | — |
| Express interest, decline, withdraw | — | Yes | — | Yes, for own opportunities | — |
| See the other side’s contact details | — | Confirmed connections only | — | Confirmed connections only | No contact-release screen exists for administrators |
| See another account’s name, sign-in email and status | — | — | — | — | Yes (SC-A08, SC-A09); never a password, a two-step secret, a date of birth or a background-check answer |
| Approve or reject an organization | — | — | — | — | Yes |
| Change the six scoring weights, the pick-lists, the site details | — | — | — | — | Yes |
| Deactivate, reactivate, delete an account; reset two-step; change a sign-in email | — | Delete own account | Ask for deletion | Ask for deletion | Yes, never for their own account |
| Invite an administrator | — | — | — | — | Yes |
| Export data (CSV) and read the activity log and reports | — | — | — | — | Yes |
| Download a backup | — | — | — | — | Yes, after typing the password again |

**Rules that go with the table.**

- **Wrong role.** A signed-in person who opens a page for another role gets the 403 page (Table F-7) and nothing is changed. A visitor who opens a signed-in page is sent to sign-in and, after signing in, to the page they asked for, if their role allows it.
- **Own rows only.** Every service function that reads or changes a row checks that the row belongs to the person: an organization owns its opportunities and the interests on them; a PCC Connect owns their profile, saved opportunities, notices and interests; the two sides of a connection share that one connection. The person’s id comes from the session, never from the form or the address.
- **Someone else’s item is forbidden; a hidden item is not found.** An opportunity, interest, connection, notice or profile that belongs to somebody else shows the 403 page “You don’t have access to that page.” (AC-02.1, AC-04.5, AC-05.6, AC-14.3, AC-24.8, AC-25.5, AC-28.3). An item that is hidden, removed or deleted, or that belongs to an organization that is not approved, shows the 404 page, as does an address that does not exist, so a PCC Connect cannot learn that a hidden item exists. Ids are plain whole numbers, so a 403 does tell a stranger that the id exists; the page shows nothing else, and this is accepted.
- **State checks.** A waiting, rejected, deactivated or deleted organization cannot publish (BR-02); a deactivated or deleted account cannot sign in (AC-22.4); an unconfirmed email address cannot express interest **\[PROPOSED\]** (FR-06).
- **Administrators cannot act on themselves.** An administrator cannot deactivate, reset, change the email of or delete their own account, and an administrator account cannot be deleted (Table H-5, rule 9). A second administrator should always exist (AC-31.7).
- **Nobody impersonates.** There is no “sign in as” feature. An administrator who needs to see what a person sees asks the person, or reads the screen descriptions in Section F.

### I.2 Sign-in, sessions, links and limits

**Passwords.** A password has 10 to 200 characters, is not on the common-password list, does not contain the email address or the name (4 characters or more) and has at least 4 different characters (FR-22). It is stored only as a salted scrypt hash. It is never logged, emailed, shown or exported, and no screen can display it.

**Same answer, same time.** A wrong email and a wrong password give the same message. When the email is unknown, the server still checks the typed password against a fixed dummy hash, so both cases take about the same time (AC-22.2). A deactivated or deleted account gets the same message as a wrong password (AC-22.4). A password-reset request gets the same reply whether or not the account exists (AC-22.8).

**Sessions.** The session is a signed cookie named `pcc_session`. It holds the account id, the `session_version`, the time it was issued, whether the second step was passed and the CSRF token, and nothing else. At every request the server checks the signature, that the session is under 12 hours old and that its `session_version` equals the one on the account. The version is raised when a password is changed or reset, an account is deactivated or deleted, two-step sign-in is reset or a sign-in email changes, which ends the person’s other sessions at once. Signing out deletes the cookie in that browser; a copy of the cookie taken earlier would still work until it expires or the version is raised. This is accepted because the cookie cannot be read by scripts and travels only over HTTPS \\\[PROPOSED\\\].

**Links.** Every link in an email is a signed, time-limited token (the `itsdangerous` library that Flask already uses, with a different salt for each purpose). The token holds the account id and the purpose, never a name or an email address. “Works once” is enforced by tying the token to something that changes when it is used.

**Table I-2. Passwords, sessions, links and limits.** Every row is built in slice 1 except those marked new.

| Item | Rule | Requirement |
| --- | --- | --- |
| Session | 12 hours, or until sign-out; cookie flags in Table I-7 | FR-22, AC-22.5 |
| Sign-in | 5 failed attempts for one email, or 40 from one IP address, within 15 minutes lock sign-in for 15 minutes; the sixth attempt is refused even with the right password | AC-22.3 |
| Two-step code | Six digits, 30-second steps, one step either side accepted, each code once (`totp_last_step`); 6 wrong codes in 15 minutes lock the step for 15 minutes; 8 backup codes, each once, stored only as hashes | FR-23, AC-23.2, AC-23.3, AC-23.6 |
| Email confirmation link | 3 days; the page can be re-sent once a minute; a used or lapsed link shows SC-P11 with a way to ask for a new one | FR-22, AC-22.10, AC-22.11 |
| Password reset link | 1 hour and once, because the token includes a fingerprint of the current password hash; 3 requests an hour for one account and 20 an hour from one IP address; a successful reset ends all sessions | FR-22, AC-22.7 |
| Password change | The current password is required; 5 tries in 15 minutes | FR-22, AC-22.12 |
| Sign-up | 10 sign-ups an hour from one IP address; the eleventh is refused | AC-01.9 |
| Administrator invitation | 1 hour and once (the row in `invitations` is deleted when the password is set); a new invitation to the same email replaces the earlier one | FR-31, AC-31.3 |
| Sign-in email change link | 3 days and once (the token includes `pending_email_at`); a second request replaces the first; the old address is told | FR-31, AC-31.4 |
| Backup download (new) | The password is typed again each time; 5 password checks in 15 minutes; each download is logged | FR-35 **\[PROPOSED\]** |
| “Next page” after sign-in | Only addresses on this site; `//example.com` and `https://example.com` are ignored | AC-22.9 |

**Counting.** Limits are counted in the `attempts` table (Section H.3). The address of the visitor is `request.remote_addr`. Only when `TRUST_PROXY` is 1 does the server read the first address of the `X-Forwarded-For` header written by the host’s own proxy (`ProxyFix` with one hop); with `TRUST_PROXY` at 0 that header is ignored, so a visitor cannot choose their own address to dodge a limit. If the site sits behind a proxy and `TRUST_PROXY` is left at 0, every visitor looks like one address and the 40-attempt limit would lock everyone out; Section L.2 puts the setting in the go-live checklist.

**Two-step secrets.** The secret is a random base-32 text stored in `users.totp_secret`. It must be readable by the server to check a code, so it is protected by who can reach the database file, not by a second key (Section I.5, “Stored data”). It is shown once, as a QR code and as a typed key, on the set-up page. The QR code is drawn on the server as an inline SVG by the small pure-Python library `segno`, the only library added to the slice-1 list **\[PROPOSED\]** (reason in the Change Log), so the secret never goes to an outside service. Recovery follows FR-23 and Table I-9.

### I.3 Keeping contact details and sensitive data private

Table C-1 says who sees what. This subsection says how the code makes it true. Seven layers each protect the same rule, so that one mistake does not expose anybody.

**Table I-3. Layers that keep contact details private.**

| Layer | What it does | Rule |
| --- | --- | --- |
| 1. Column-limited views | Matching and the organization’s PCC Connect list read only `v_match_PCC Connects`, `v_match_opportunities` and `v_PCC Connect_cards`, which have no email, phone, last name, street address or password columns (Table H-4). The date of birth is in `v_match_PCC Connects` only for the age check and is never returned by `matching.py` | G.3, R2, AC-11.8 |
| 2. One function releases contact details | `connections.contact_for(interest_id, viewer_id)` returns the other side’s contact details only when the connection is *confirmed* and the viewer is one of its two parties. No other code reads the email, phone, last name or street address of another person for display | R3, BR-08 |
| 3. View models | A route passes a template a small dictionary built by a service function with exactly the fields in Table C-1. A template never receives a user or profile row, so it cannot show a field it was not given | BR-13 |
| 4. Allow-listed notices | `notify.py` builds every notice and email from a short list of values: first name, organization name, opportunity title, date, time and a sign-in link. A template cannot name any other field | BR-14, Appendix C |
| 5. Fixed exports and reports | Each export and report has a fixed column list. A request for another column is refused. “Never exported” fields are in no query | FR-20, FR-21 |
| 6. Contact-free text | People cannot type contact details into text another person reads before a connection (I.4) | BR-18 |
| 7. No leaks through side doors | Signed-in pages ask search engines not to index them (`X-Robots-Tag: noindex`); contact details are never put in an address, a page title, an email subject, a log entry or an error message | I.5, I.6 |

**Two items are never shown to anyone.** The **date of birth** is kept only to check “18 or older” on the day of sign-up and each opportunity’s minimum age (G1). No page, notice, export, report, administrator screen or log shows it. The **background-check answer** is a statement of willingness; the matching engine reads it for opportunities that require a check (G3), and no page, export or administrator screen shows it. Together these carry out NFR-02 and NFR-06.

**Age.** A person under 18 cannot finish registration. The server works out the age from the typed date on the day of sign-up (birthday included). Under 18, nothing is saved: no account, no profile and no date (AC-06.1). The check is on the server; the same check runs again whenever the date of birth changes.

**What is collected.** The table lists every kind of personal data the system holds, who sees it, why, and for how long. Deletion and retention are in Tables H-10 and H-11, and the privacy notice that tells people the same is Appendix D.

**Table I-4. What is collected and who sees it.**

| Data | Who can see it | Why it is kept | How long |
| --- | --- | --- | --- |
| PCC Connect first name, city and the profile picks (skills, causes, roles, availability, notes, commitment types) | The PCC Connect; organizations for PCC Connects who are eligible for one of their opportunities; administrators in Moderation | Matching and the organization’s list | Until the account is deleted |
| PCC Connect last name, email, phone | The PCC Connect; administrators see name and email (and phone in the PCC Connect export); an organization only after a confirmed connection | Sign-in, contact after a connection | Until deletion |
| PCC Connect ZIP code | The PCC Connect; the matching engine | Distance (G6) | Until deletion; never shown to organizations |
| PCC Connect date of birth | Nobody | Age check; minimum age (G1) | Until deletion (cleared then) |
| PCC Connect background-check answer | Nobody (matching only) | Opportunities that require a check (G3) | Until deletion (cleared then) |
| Organization name, mission, city, logo, causes | PCC Connects who can see its opportunities; administrators | Showing the organization | Until deletion |
| Organization contact person, email, phone, website, street address | Administrators during review; the matched PCC Connect only after a confirmed connection (address only if the box was ticked) | Contact after a connection | Until deletion |
| Interests and connections | The two sides; administrators as counts and, in the connections export, PCC Connect name, organization and dates | Running the service; reports | Kept without personal details after a deletion |
| Notices (in-app and email text) | The person they are for | Telling people what happened | 12 months |
| Activity log | Administrators | Accountability | 3 years |
| Sign-in attempt records (address or email, time) | Nobody on a screen | Limits in Table I-2 | 1 day |
| Password hashes, two-step secrets, backup-code hashes | Nobody; only the server | Signing in | Until deletion |
| Backups | Administrators (download page) | Recovery | 14 newest and the first of each of the last 3 months |
| Visitors’ IP addresses and requested addresses | The host’s own access log, not the application | The host’s operation | The host’s own period |

The system does not use analytics, advertising, tracking pixels, social-media buttons, outside fonts or outside scripts, and it does not sell or share personal data. Two outside services receive personal data to do their job: the host (stores the database and files) and the email service (receives the recipient’s email address, first name and the notice text). Neither is told anything else. A newsletter or any other use of the PCC Connect export beyond running the service is not part of release 1, and sign-up does not ask for that consent **\[PROPOSED\]**; Nichole decides (Change Log).

### I.4 Contact-free text

BR-18 keeps strangers from trading contact details before both sides agree to connect. The checked fields are a PCC Connect’s credentials note and availability note, an opportunity’s title and description, and an organization’s mission. The sign-in email-change note and the deletion note that an administrator types are checked for email addresses and phone numbers only, because they are copied into the activity log (FR-31, FR-30).

**Table I-5. The checks.**

| Step | Rule |
| --- | --- |
| 1. When | In the service function, before the text is saved, for a new save, an edit, a copy and an administrator’s *Correct* (Table H-5, rule 10). A form that passes in the browser is checked again on the server |
| 2. Prepare | Fold the text with Unicode NFKC (so full-width digits and “＠” count as ordinary ones) and remove zero-width characters |
| 3. Email | The text has “@” with a letter or digit on each side; or one of the words “at” or “dot” inside brackets, such as (at), \[at\], {dot}; or the word “mailto:” |
| 4. Phone | A run of digits with only spaces, hyphens, dots, brackets or a leading plus between them, holding 10 to 15 digits in all; or seven digits written as three, a separator and four. Shorter runs (a ZIP code, a year, a date, a time, an age range, a quantity) pass |
| 5. Link | “http://”, “https://”, “ftp://” or “www.”; a name that ends .com, .org, .net, .edu, .gov, .info, .biz, .app, .dev, .site or .online; or a word that starts with “@” followed by a letter and two more characters (a social-media name). Text already counted as an email is not counted again as a link |
| 6. Result | The list of kinds found (email, phone, link). An empty list passes |
| 7. Message | “Please take the {email address, phone number or web link} out of {field label}. Contact details are shared only after you connect.” Two kinds are joined with “and”, three with commas and “and”. The form is kept with everything else the person typed |
| 8. No override | There is no way to save text that fails, for anyone |
| 9. Limits | The check is a guard, not a promise. It cannot catch digits spelled out in words or spaces inside an address. An administrator removes such text in Moderation (FR-18). The organization name, the names of people and the pick-list items are not checked |

The check has a known cost: a text such as “Ages 10 12 14 16 18 20 22” holds 14 digits and is refused by step 4. The message tells the person what to change, and rewording is a normal fix. This is accepted **\[PROPOSED\]**.

**Reference code for `textcheck.py`.** Codex may write it differently if Table I-6 gives the same results.

```python
import re, unicodedata

ZERO_WIDTH = dict.fromkeys(map(ord, "​‌‍⁠﻿"), None)
AT_WORD = re.compile(r"\s*[(\[{]\s*at\s*[)\]}]\s*", re.I)
DOT_WORD = re.compile(r"\s*[(\[{]\s*dot\s*[)\]}]\s*", re.I)
EMAIL = re.compile(r"[\w.%+\-]*\w@\w[\w\-]*(?:\.[\w\-]+)*")
PHONE_RUN = re.compile(r"\+?\(?\d[\d\s().\-]{5,}\d")
LOCAL7 = re.compile(r"(?<!\d)\d{3}[\s.\-]\d{4}(?!\d)")
LINK = re.compile(
    r"(?:https?|ftp)://|\bwww\."
    r"|\b[a-z0-9\-]{2,}(?:\.[a-z0-9\-]+)*\.(?:com|org|net|edu|gov|info|biz|app|dev|site|online)\b"
    r"|(?<!\w)@[a-z]\w{2,}",
    re.I)

def has_phone(s):
    for m in PHONE_RUN.finditer(s):
        if 10 <= sum(c.isdigit() for c in m.group()) <= 15:
            return True
    return bool(LOCAL7.search(s))

def find_contact(text, kinds=("email", "phone", "link")):
    s = unicodedata.normalize("NFKC", text).translate(ZERO_WIDTH)
    s = DOT_WORD.sub(".", AT_WORD.sub("@", s))
    found = []
    if "email" in kinds and (EMAIL.search(s) or "mailto:" in s.lower()):
        found.append("email")
        s = EMAIL.sub(" ", s)
    if "phone" in kinds and has_phone(s):
        found.append("phone")
    if "link" in kinds and LINK.search(s):
        found.append("link")
    return found
```

**Table I-6. Examples the check must get right.** Each is a test (TC-SEC-27, TC-SEC-28).

| Text | Result |
| --- | --- |
| `Call me at 252-555-0147` | Refused: phone number |
| `(252) 555 0147` | Refused: phone number |
| `252.555.0147` | Refused: phone number |
| `+1 252 555 0147` | Refused: phone number |
| `2525550147` | Refused: phone number |
| `555-0147` | Refused: phone number |
| `Write to jo@example.org` | Refused: email address |
| `jo (at) example (dot) org` | Refused: email address |
| `jo[at]example.org` | Refused: email address |
| `mailto:jo@example.org` | Refused: email address |
| `Visit www.example.org` | Refused: web link |
| `https://example.org/help` | Refused: web link |
| `example.org` | Refused: web link |
| `Follow @pittcares` | Refused: web link |
| `Text 2525550147 or write jo@example.org` | Refused: email address and phone number |
| `Saturdays 9-12; bring gloves` | Allowed |
| `Ages 18 and up, from 2026-11-08 to 2026-12-20` | Allowed |
| `Room 204 in the annex, 5:30-8:30 pm` | Allowed |
| `Pitt County 27858` | Allowed |
| `e.g. cooking, i.e. kitchen help, St. Louis Street` | Allowed |
| `I can lift 50 pounds. Open 24/7, $25 fee.` | Allowed |
| `Ask the PCC Connect coordinator after you connect` | Allowed |

### I.5 Protecting the website itself

**Forms and requests.**

- **CSRF.** Every POST, including sign-out and the text-size buttons, must carry the session’s CSRF token in a hidden field. A missing or wrong token shows the 400 page “This form has expired” and changes nothing (Table F-7). Opening a page never changes data, with two exceptions that are built in slice 1: the link that confirms an email address and the link that confirms a new sign-in email. Each is signed, single-purpose and time-limited (Table I-2), and a person may open it on any device.
- **Double press.** Each state-changing form carries a one-time `submit_key` where a repeat would create a second row (AC-03.9). A repeated POST is ignored.
- **Output.** Jinja2 autoescaping is on for every template. `|safe` and `Markup()` are used only on fixed text written by the team, never on anything a person typed. The pages use no `innerHTML`. Emails are plain text.
- **Database.** Every query uses parameters. A sort order or filter named in an address is looked up in a fixed list; it is never pasted into SQL.
- **Size.** A request over 3 MB is refused (413). A logo has its own limit of 1 MB.
- **Email.** Names and titles written into a subject or address line have line breaks removed. The sender is the fixed `MAIL_FROM`. A link in an email always starts with `PUBLIC_BASE_URL`; no link comes from what a person typed.
- **Links to an organization’s website.** Saved only if it starts with http:// or https://. Shown only to the connected PCC Connect, as a link that opens in a new tab with `rel="noopener noreferrer nofollow"`.
- **CSV.** A cell that starts with =, +, - or @ is made safe by a leading apostrophe (FR-21).

**Logo files.** Release 1 accepts one kind of upload (FR-02, AC-01.7).

1. The file is opened with Pillow by its content, not by its name or the type the browser claims. Only PNG, JPEG and WebP are accepted; SVG, GIF and everything else are refused.
2. The file is at most 1 MB and at most 25 million pixels, so a small file that expands into a huge image is refused.
3. The picture is re-drawn and saved again, which drops hidden data such as camera location, and is shrunk to fit 400 × 400 pixels.
4. It is stored in `UPLOAD_DIR`, outside the static files, under a random 32-character name. The name the person gave is never used.
5. A route serves it with the type chosen by the server, `X-Content-Type-Options: nosniff` and `Cache-Control: private, max-age=3600`, only to signed-in people and only for an organization that is approved and not hidden.

**Stored data (NFR-03).** The database, the logo files and the backups sit on the host’s disk, in a folder only the application’s account can read. Data is encrypted in transit (HTTPS) and passwords are hashed. The application does not encrypt the database file itself: SQLite has no built-in encryption, and a key kept next to the file would add little. Protection while stored therefore rests on the host’s account security, the two-step requirement for administrators, and the rules for backups in L.4. This reading of “protected while stored” is **\[PROPOSED\]** and is listed for Dr. Drake and Nichole (Change Log).

**Table I-7. Response headers and cookies.** The `after_request` hook adds the headers to every response, including error pages, downloads and logos.

| Header or cookie | Value | Why |
| --- | --- | --- |
| `Content-Security-Policy` | `default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self'; form-action 'self'; frame-ancestors 'none'; base-uri 'self'; object-src 'none'` | Stops injected scripts and styles, outside content and framing. No inline script and no `style=` attribute is used anywhere; the score ring and bars are drawn with SVG attributes or `<meter>` |
| `X-Content-Type-Options` | `nosniff` | The browser must trust the type the server gives |
| `X-Frame-Options` | `DENY` | Same as `frame-ancestors`, for old browsers |
| `Referrer-Policy` | `same-origin` | Addresses are not passed to other sites |
| `Permissions-Policy` | `camera=(), microphone=(), geolocation=(), payment=()` | Features the site never uses |
| `Strict-Transport-Security` | `max-age=31536000`, sent only in production over HTTPS | The browser keeps using HTTPS **\[PROPOSED\]** |
| `Cache-Control` | `no-store` on every signed-in page, form and download; `public, max-age=3600` on the stylesheet and script files | A shared computer’s back button and caches do not show personal data |
| `X-Robots-Tag` | `noindex` on every page except the start page, help, terms and privacy notice | Search engines do not list signed-in pages |
| Cookie `pcc_session` | `HttpOnly; Secure` (production); `SameSite=Lax`; no `Domain`; ends after 12 hours | Not readable by scripts; not sent on a form posted from another site |
| Cookie `pcc_text` | `standard`, `large` or `largest`; `Secure` (production); `SameSite=Lax`; one year | Text size only; no personal data. The only other cookie |

Both cookies are necessary for the site to work, so no consent banner is shown; the privacy notice lists them (Appendix D). HTTP requests are redirected to HTTPS by the host; in production the application refuses to start when `SECRET_KEY` is missing, shorter than 32 characters or the shipped default, or when `PUBLIC_BASE_URL` does not start with https:// (TC-SEC-37).

**Errors.** A failure shows the pages of Table F-7. No stack trace, file name, query, code or version is ever shown. The cause is written to the server log without personal data.

**Software.** `requirements.txt` pins exact versions. Before each release and each month while the site runs, the technical helper runs `pip-audit` and updates a library that has a known serious flaw (L.5) **\[PROPOSED\]**. A library is added only with the reason in the README and the Change Log.

**Secrets.** `.env` and the instance folder are never in the repository (`.gitignore`). A secret is never written to a page, a log or a backup description. Changing `SECRET_KEY` signs everyone out and ends every unused link, which is the correct response to a suspected leak (Table I-9).

### I.6 The activity log holds identifiers only

The activity log (`audit_log`) is the record of what administrators and security events did (FR-33). It is for accountability, so it must not become a second copy of personal data (AC-33.3).

- **What an entry holds.** Who acted (an account id, or empty for the system), when (UTC), an action key from Table H-9, a target such as `user:42` or `org:7`, and a short detail made only of ids, counts, field names, old and new weights, file names or one of the two typed notes.
- **How to write one.** Code calls `audit(action, target, detail)` and nothing else writes to the table. `audit()` runs `find_contact(detail, kinds=("email", "phone"))`. In tests a hit raises an error; in production a hit stores “Detail removed: looked like contact information.” instead. The two typed notes are checked before they reach `audit()` (I.4).
- **Never in a detail.** A name, an email address, a phone number, a date of birth, a password or a token. Slice 1 stored names and emails in some details; migration 3 blanks the old ones (Table H-6) and the built calls are changed to ids (Table H-13, item 16).
- **Append only.** No screen, route or command edits or deletes an entry. Only `purge-old` removes entries older than 3 years (FR-38).
- **Who reads it.** Administrators only, on SC-A12 with filters. A failed sign-in is not written entry by entry; it is counted in `attempts` for a day (Table I-2). A successful password change, reset and every two-step change are logged for the person’s own account.
- **Server log.** The application writes warnings and errors to the host’s log without request bodies, cookies, email addresses or names. Links in emails carry their token in the address, so the host’s access log may hold a token. That is the reason sign-in-capable links last 1 hour and work once, and why Referrer-Policy keeps addresses from leaving the site. The host keeps that log, not the application.

### I.7 Privacy promises that the people see

The privacy notice and terms of use are in Appendix D (a draft for PCC’s board to review; this specification does not claim legal compliance). The promises that the system itself keeps are these.

- **Say what is shared, when.** Every form that asks for a phone number says “Shared only after you connect with an organization.” The pre-connection card of Table C-1 is the same everywhere (FR-08, FR-27).
- **Terms accepted.** Sign-up needs a tick on the terms and privacy notice; the time is stored in `terms_accepted_at` (FR-01, FR-06).
- **Check and correct.** A person can see and edit their own profile at any time (FR-06, FR-02). A wrong sign-in email is changed by an administrator after checking who is asking (FR-31).
- **Leave.** A PCC Connect can delete their own account; an organization can ask for deletion; an administrator can delete on request. The personal details are erased in place within one transaction and the other side is told without names (FR-30, Table H-10).
- **Reminders.** Each person can turn reminder emails off (FR-26). Required emails (confirmation, reset, decisions about the person’s own account) are still sent.
- **Honest words.** No page says “verified”, “vetted” or “screened”. PCC does not run background checks (BR-15).
- **Report counts, not people.** Reports for funders show counts and percentages with no personal details (FR-20).

### I.8 Threats, controls and tests

**Table I-8. Threats and where the tests are.** The tests are written in Section K and begin as “Not run”.

| No. | Threat | Control | Where | Tests |
| --- | --- | --- | --- | --- |
| 1 | A visitor opens a signed-in page | Role check; sent to sign-in | I.1, G.2 | TC-SEC-01 |
| 2 | A person opens another role’s page | 403 page | I.1 | TC-SEC-02, TC-SEC-03, TC-SEC-25 |
| 3 | An organization that is not approved posts | State check in the service (BR-02) | I.1 | TC-SEC-04 |
| 4 | A person changes an id in the address to see or change someone else’s item | Own-row checks; 403 for another person’s item, 404 for a hidden one | I.1 | TC-SEC-05, TC-SEC-06, TC-SEC-07 |
| 5 | Contact details appear before a connection or after it ends | Layers 1 to 3 and 7 of Table I-3 | I.3 | TC-SEC-08, TC-SEC-09, TC-SEC-40 |
| 6 | A notice or email carries contact details | Allow-listed values (BR-14) | I.3 | TC-SEC-10 |
| 7 | A date of birth or a background-check answer is shown | Never in a view model, export, report or log | I.3 | TC-SEC-11 |
| 8 | A page on another site makes a person’s browser post a form | CSRF token, `SameSite=Lax`, `form-action 'self'` | I.5 | TC-SEC-12, TC-SEC-13 |
| 9 | Password guessing | Limits, same message, same time | I.2 | TC-SEC-14, TC-SEC-15, TC-SEC-16 |
| 10 | Mass sign-up | 10 an hour per address; email confirmation before interest; PCC approves organizations | I.2 | TC-SEC-17 |
| 11 | A stolen or old session | 12-hour limit, version check, cookie flags | I.2, I.5 | TC-SEC-18, TC-SEC-19, TC-SEC-20 |
| 12 | A link is reused or has expired | Single use and lifetimes | I.2 | TC-SEC-21, TC-SEC-22 |
| 13 | A sign-in link sends the person to another site | Same-site “next” only | I.2 | TC-SEC-23 |
| 14 | An administrator skips the second step | Set-up page is the only page until the first code works | I.2 | TC-SEC-24 |
| 15 | An administrator abuses or locks themselves out | No action on own account; two administrators; every action logged | I.1, I.6 | TC-SEC-26, TC-SEC-35 |
| 16 | Contact details put into public text | `textcheck.py` | I.4 | TC-SEC-27, TC-SEC-28, TC-SEC-29 |
| 17 | A script is typed into a text field | Autoescaping and the content security policy | I.5 | TC-SEC-30, TC-SEC-32 |
| 18 | SQL injection | Parameters; fixed sort lists | I.5 | TC-SEC-31, TC-SEC-41 |
| 19 | A harmful file is uploaded as a logo | Content check, size, pixel limit, re-draw, random name | I.5 | TC-SEC-33 |
| 20 | An error page reveals internals | Standard pages | I.5 | TC-SEC-34 |
| 21 | Personal data in logs | Identifiers only | I.6 | TC-SEC-35 |
| 22 | A backup or export is taken or over-shared | Administrators only; password again for backups; limit; logged; confirm page for exports | I.2, FR-21, FR-35 | TC-SEC-36, TC-SEC-46 |
| 23 | A weak or missing secret | Production start checks | I.5 | TC-SEC-37 |
| 24 | Personal data remains after a deletion | Scrub in place, then a check | H.10 | TC-SEC-38 |
| 25 | Someone under 18 registers | Age check on the server; nothing saved | I.3 | TC-SEC-39 |
| 26 | A library has a known flaw | Pinned versions; `pip-audit` | I.5 | TC-SEC-42 |
| 27 | A visitor invents their address to dodge a limit | `TRUST_PROXY` | I.2 | TC-SEC-43 |
| 28 | A dangerous website link | Only http and https; `noopener` | I.5 | TC-SEC-44 |
| 29 | Line breaks in a name change an email header | Line breaks removed | I.5 | TC-SEC-45 |

### I.9 If something goes wrong

PCC has no IT staff (B.3). These steps are written so that the Site Manager or the technical helper can follow them. They are a starting plan **\[PROPOSED\]** for PCC to adopt as its own.

**Table I-9. First steps.**

| Situation | First steps |
| --- | --- |
| A person thinks their password is known | The person uses “Forgot password” (all their sessions end). If they cannot, an administrator deactivates the account (SC-A09) until the person has reset it, then reactivates it |
| A phone with the authenticator is lost | The person uses a backup code. If none is left, another administrator resets two-step sign-in (SC-A09). With one administrator only, the technical helper runs `flask reset-mfa --email <address>` (FR-23) |
| An administrator leaves PCC | Deactivate the account at once; invite the replacement first, so two administrators remain |
| A backup file or a CSV export is lost | Tell the PCC board the same day. The board decides who must be told. Delete found copies. Backups hold no passwords in readable form, but they hold names, emails and phone numbers |
| The server, the email-service key or `SECRET_KEY` may have been exposed | The technical helper sets a new `SECRET_KEY` (everyone is signed out and old links stop working), replaces the email-service key and checks the activity log. If data may have changed, restore the last good backup (L.4). Tell the PCC board the same day |
| Someone posts contact details, rude or unsafe text | Moderation: hide, correct or remove it and tell the owner (FR-18) |
| Emails stop arriving | System status shows failed emails and the email mode (FR-34); the technical helper checks the email service (L.5) |

## J. Non-functional requirements

A non-functional requirement says how well the system must work, not what it does. Each one below has a number to measure and a test, so “fast” and “secure” are not left as opinions. NFR-01 to NFR-06 are the Catalog’s **\[TEAM DOC\]**; where the Catalog is vague (“under agreed operating conditions”), this section makes it exact. NFR-07 to NFR-12 are new and come from the client’s constraints and the team’s decisions.

**A note on numbering.** The team’s data dictionary sometimes calls NFR-04 “contact protection” and NFR-05 “sign-in throttle”. The Catalog numbers are used here without exception (NFR-02 privacy, NFR-03 data security, NFR-04 performance, NFR-05 cost). The Change Log records the difference so the dictionary can be corrected.

### J.1 The twelve requirements

**Table J-1. Non-functional requirements.**

| ID | Quality | Requirement and how it is measured | Source | Checked by |
| --- | --- | --- | --- | --- |
| NFR-01 | Registration efficiency | A first-time PCC Connect completes all six registration steps and has a usable profile in 10 minutes or less (AC-06.8). Five people who have not seen the site each do it with a stopwatch; all five finish within 10 minutes | \[TEAM DOC\] Catalog | TC-NFR-01 |
| NFR-02 | Privacy and confidentiality | Only the fields in Table C-1 are shown. Contact details are released only to the two parties of a confirmed connection, and only while it stays confirmed. The date of birth and the background-check answer are never shown. Measured as zero leaks in the scans of every page, notice, email, export and report (Section I.3) | \[TEAM DOC\] Catalog; BR-08, BR-13, BR-14 | TC-SEC-08 to TC-SEC-11, TC-SEC-40 |
| NFR-03 | Data security | Every page is served over HTTPS with a valid certificate (TLS 1.2 or later); passwords are hashed; access is controlled by role and by owner; the headers and limits of Section I are in force; and all of the TC-SEC tests pass. Protection while stored is described in I.5 | \[TEAM DOC\] Catalog | TC-SEC-01 to TC-SEC-46, TC-NFR-08 |
| NFR-04 | Performance | Every operation a person starts finishes within 10 seconds under the conditions of Table J-2. The tighter targets of Table J-3 are the aim; missing a target but meeting the 10-second limit is recorded, and missing the limit is a defect that blocks release | \[TEAM DOC\] Catalog; AC-08.8 | TC-NFR-02 to TC-NFR-07 |
| NFR-05 | Cost | PCC Connects and organizations pay nothing for registration, matching or use of the site, and the site shows no price, fee or donation prompt. Stage 1 costs $0. PCC’s yearly running cost in Stage 2 is estimated at no more than $300 (Table L-2) | \[TEAM DOC\] Catalog; \[CLIENT\] Oct 12 budget | TC-NFR-09 |
| NFR-06 | Age eligibility and safety | A person under 18 cannot finish PCC Connect registration, nothing is saved for them, and the date of birth is never shown to an organization or any other user (BR-03) | \[TEAM DOC\] Catalog | TC-SEC-39, TC-SEC-11 |
| NFR-07 | Maintainable without IT staff | The everyday jobs (approve an organization, correct or remove content, change the weights, edit a pick-list, change the site details, invite or deactivate an administrator, download a backup, read the system status) are done on web pages. Rare jobs are the commands of Table L-3, each with a copy-and-paste example in the README, and there are at most 12. One command runs every automated test. A person who has not seen the code can set up a working copy from the README in 60 minutes. PCC receives the items of Table L-4, which include a User guide for PCC Connects and organizations and an Administrator’s guide **\[PROPOSED\]** | \[CLIENT\] no in-house IT; \[TEAM D13\] | TC-NFR-10, TC-NFR-11, TC-NFR-14, TC-NFR-15 |
| NFR-08 | Backups, recovery and availability | A backup is made every night; the 14 newest and the first of each of the last 3 months are kept (FR-35). A backup restores into a fresh copy, with the same counts of rows, in 30 minutes or less, so at most one day of work can be lost. The site is reachable for at least 99% of each month outside announced work **\[PROPOSED\]**; announced work is done between 11 pm and 5 am Eastern | \[TEAM D13\] | TC-NFR-12, TC-OPS tests |
| NFR-09 | Status at a glance | The administrator Home shows the last backup, the last runs of the scheduled jobs, failed emails, disk use, ZIP codes loaded and warnings, and flags a late job after 26 hours (reminders, backup), 3 hours (retry-emails) or 8 days (purge-old) (FR-34). The card is built within 2 seconds | \[TEAM D13\] | TC-OPS tests |
| NFR-10 | Accessible and works on phones | WCAG 2.1 level AA; every rule UI-01 to UI-16 of Table F-3 holds; no sideways scrolling at 320 px; every action works with scripts off. Supported: the current and previous major versions of Chrome, Edge, Firefox and Safari on computers, Safari on iPhone (iOS 16 or later) and Chrome on Android (version 12 or later) **\[PROPOSED\]** | \[CLIENT\] Sep 19; \[COURSE\] | TC-UI-01 to TC-UI-16, TC-UI-18, TC-NFR-13 |
| NFR-11 | Civic tone and plain words | People-facing text keeps to BR-17 and the Appendix C word list: the words in its “never use” column appear in no template, notice, email or help page, and no wording, picture or effect suggests dating or social media | \[CLIENT\] Sep 19; \[TEAM D12\] | TC-UI-17 |
| NFR-12 | Accountability and data lifecycle | Every administrator and security action is written to the activity log with identifiers only; a deletion is one transaction that erases personal details in place; the retention periods of Table H-11 are applied by `purge-old`; backups older than 3 months are not kept by PCC | \[TEAM D11a, D11b\] | TC-DATA tests, TC-SEC-35, TC-SEC-38 |

### J.2 The agreed operating conditions

NFR-04 holds when all of these are true. They describe a busy day for a county-sized program, with room to spare **\[PROPOSED\]**; the Site Manager should be told if the real numbers come close (Section M).

**Table J-2. Operating conditions.**

| Condition | Value |
| --- | --- |
| PCC Connect accounts | Up to 2,000 |
| Organizations | Up to 150 |
| Open (active) opportunities | Up to 500 |
| Interest records and connections | Up to 10,000 |
| Notices stored | Up to 50,000 |
| People signed in and active at the same moment | Up to 20 |
| Host | One web process on the Stage 1 free host or on the Stage 2 plan (Section L), one CPU, SQLite on local disk with write-ahead logging |
| Page weight | Each page, with its stylesheet and script, is no more than 500 KB, and a page is one HTML document with no outside request |
| Network | An ordinary phone on a 4G connection, a slow connection of about 1.6 megabits a second down, 0.75 megabits up and a 150 millisecond delay, or a computer on broadband |

### J.3 Time targets

Times are server time for one request, measured from the request to the end of the response, without the network. The 10-second limit of NFR-04 is the whole operation as the person experiences it.

**Table J-3. Time targets under the conditions of Table J-2.**

| Operation | Target | Limit |
| --- | --- | --- |
| Any ordinary page or form post (95% of requests) | 1.5 seconds | 10 seconds |
| A PCC Connect’s ranked list with 500 open opportunities (AC-08.8) | 3 seconds | 10 seconds |
| Matching one PCC Connect against every open opportunity (E.1) | 2 seconds | 10 seconds |
| An organization’s list of eligible PCC Connects for one opportunity, with 2,000 PCC Connects | 3 seconds | 10 seconds |
| Expressing interest, accepting, or withdrawing (one transaction, with the connection and notices) | 2 seconds | 10 seconds |
| Sign-in (includes the password check) | 1 second | 10 seconds |
| Reports page | 5 seconds | 10 seconds |
| CSV export of up to 2,000 rows | 5 seconds | 10 seconds |
| Start of a backup download | 2 seconds | 10 seconds |
| System status card | 2 seconds | 10 seconds |

The nightly jobs are not user-started and have their own limits: `send-reminders` and `retry-emails` finish within 5 minutes, `backup` within 5 minutes for a database of 100 MB or less, and `purge-old` within 5 minutes.

### J.4 How these are measured

- **Data.** `flask seed-demo --size full` fills a throw-away database to the size of Table J-2, with random but repeatable data (seed 4173; Appendix E). It refuses to run in production (AC-37.5).
- **Server times.** A script (`scripts/timing.py`) calls each operation of Table J-3 through the Flask test client 20 times and prints the median and the 95th percentile. It runs on the development machine and again on the real host in Stage 1 and Stage 2.
- **People.** The registration trial, the browsers and phones, the screen reader pass and the “everyday jobs by web page” trial are done by people, with a stopwatch and a checklist, and the result is written in the test’s Actual column (Section K).
- **When.** Before the build is handed to Dr. Drake, before go-live (Section L.2), and again after any change to matching, the database or the host.
- **If a number is missed.** A missed target is written in the Actual column with the number found. A missed limit is a failed test and a defect. A test is never changed to make it pass.

## K. Testing

This section lists the tests that show whether the finished site does what this document says. Every test reads **“Not run”** in this draft. Nobody changes a test to “Pass” until someone has done the steps and written down what they saw.

### K.1 How to read the tests

Each test has a number such as TC-ACC-05. The letters name the area (Table K-1) and the digits are in order within the area. Every row has the columns Dr. Drake asked for.

| Column | What it holds |
| --- | --- |
| ID | The test number |
| Requirement | The requirement, acceptance criterion, business rule, interface rule or matching case the test proves (Section N links these to use cases, data flows, tables and screens) |
| Feature · type | The feature, then the kind of test: *normal*, *invalid*, *edge*, *permission*, *privacy*, *matching*, *persistence*, *failure*, *performance* or *usability* |
| Preconditions | What must be true before the steps, using the names in Table K-2 |
| Inputs and steps | What to type or press, in order |
| Expected result | What must happen, exactly as this document words it |
| Actual | What was seen. Empty (—) until the test is run |
| Result | *Not run*, *Pass*, *Fail* or *Blocked* |
| Evidence | Where the proof is: the name of the automated test, or a file under `docs/evidence/<test id>/` (screenshot, log, timing list) |

**Rules.** (1) A test is *Pass* only if every part of Expected result happened. (2) The person who ran it fills in Actual, Result and Evidence on the day they ran it. (3) A *Fail* gets a defect note with the test number; the test is run again after the fix and the old result is kept in the Change Log. (4) A test is never edited to make it pass. (5) *Blocked* means the test could not be run, and the reason goes in Actual.

**Table K-1. Test areas.**

| Area | What it covers |
| --- | --- |
| TC-ACC | Accounts: sign-in, passwords, links, two-step sign-in, account settings, public pages, error pages |
| TC-ORG | Organizations: registration, profile, opportunities, reviewing PCC Connects, copying, reminders to organizations |
| TC-VOL | PCC Connects: registration with the age check, profile, ranked opportunities, saving, responding |
| TC-MAT | The matching engine: must-pass checks, scores, order, labels, reasons, the golden world |
| TC-CON | Mutual interest, connections, contact details, withdrawal |
| TC-NOT | Notices, emails and reminders |
| TC-ADM | Administrators: approvals, weights, moderation, attention list, reports, export, users, pick-lists, activity log, site details |
| TC-SEC | Security and privacy (Section I) |
| TC-NFR | Performance, cost, maintainability, recovery and browsers (Section J) |
| TC-DATA | Deleting, scrubbing, keeping, retention, migrations and saved data |
| TC-OPS | Scheduled commands, backups, restore and system status |
| TC-UI | Interface rules UI-01 to UI-16, wording and accessibility (Section F) |

### K.2 How the tests are run

- **Three layers.** (1) *Automated tests* run with one command (`python -m pytest`) and cover every row that needs no person: service tests, page tests with the Flask test client, the golden-world matching test (E.9) and the 96 tests that slice 1 already has, which must still pass (TC-NFR-14). Each automated test is named after its row, for example `test_tc_acc_02` for TC-ACC-02. (2) *Scans* are small scripts that read every page, notice, email, export, view and source file (TC-SEC-08, TC-SEC-10, TC-SEC-11, TC-SEC-40, TC-SEC-41, TC-UI-17). (3) *People* do the steps marked **(manual)**: stopwatch trials, phones and browsers, screen readers and the restore.
- **Fixed clock.** Unless a test says otherwise, “today” is Monday, November 9, 2026, Eastern, the same day as the golden world (E.8). Tests that need other times move the clock in the test.
- **Email.** Tests run with `MAIL_MODE=fake`, which keeps every email in memory so a test can read it. Manual runs use `outbox` and read the files in `OUTBOX_DIR`.
- **Data.** Each test starts from an empty database made by `flask init-db`, the six fixture ZIP codes of E.8 (`flask load-zips` with the fixture file) and the fixtures of Table K-2 made by `flask seed-demo --size small`. The golden-world tests load Section E.8 instead. Appendix E describes both.
- **Order.** Run the automated tests, then the scans, then the manual checks. A defect found later is fixed and the affected area is run again.

**Table K-2. Fixtures used in the preconditions.**

| Name | What it is |
| --- | --- |
| VOL-A | PCC Connect with a complete profile and a confirmed email; ZIP 00001; age 25; ready for Discover |
| VOL-B | PCC Connect with a complete profile, confirmed email, a different ZIP and different picks |
| VOL-C | PCC Connect whose email link has not been opened |
| VOL-D | PCC Connect with an older profile: no date of birth and no background-check answer |
| ORG-A | Approved organization with one login; two-step off |
| ORG-B | A second approved organization |
| ORG-P | Organization waiting for approval |
| ORG-R | Organization that PCC rejected, with a note |
| ADM-1, ADM-2 | Two administrators, both with two-step sign-in on |
| ADM-N | An invited administrator who has not yet set up two-step sign-in |
| OPP-1 | ORG-A, active, on-site at ZIP 00001, 2 spots, Saturday mornings, starts in 14 days; fits VOL-A |
| OPP-2 | ORG-A, active, remote |
| OPP-3 | ORG-B, active, 1 spot, fits VOL-A and VOL-B |
| OPP-4, OPP-5 | ORG-A, one paused and one filled |

### K.3 Accounts (TC-ACC)

**Table K-3. Account tests.**

| ID | Requirement | Feature · type | Preconditions | Inputs and steps | Expected result | Actual | Result | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-ACC-01 | AC-22.1 | Sign-in · normal | VOL-A, ORG-A, ADM-1 exist | Sign in as each with the right email and password; for ADM-1 also enter the current code | PCC Connect reaches SC-V01, organization SC-O01, administrator SC-A01 | — | Not run | — |
| TC-ACC-02 | AC-22.2 | Sign-in · invalid | VOL-A exists | (a) VOL-A’s email with a wrong password; (b) an unknown email with any password; do each 10 times and time them | Both show “That email and password don’t match. Check them and try again.”; the median times differ by less than 100 ms | — | Not run | — |
| TC-ACC-03 | AC-22.3 | Sign-in lockout · edge | VOL-A; the clock can be moved | Five wrong passwords within 15 minutes, then the right password; move the clock 16 minutes and sign in | The sixth try shows “Too many sign-in attempts. Please wait 15 minutes, or reset your password.” even with the right password; after 16 minutes the right password works | — | Not run | — |
| TC-ACC-04 | AC-22.4 | Sign-in · permission | VOL-A deactivated by ADM-1 | Sign in with the right password | The same message as a wrong password; no session starts | — | Not run | — |
| TC-ACC-05 | AC-22.5 | Session · edge | VOL-A signed in | (a) Sign out, press Back, reload a signed-in page; (b) sign in again, move the clock 12 hours 1 minute, reload | Both times the person is sent to sign-in and no personal data shows | — | Not run | — |
| TC-ACC-06 | AC-22.6 | Password rules · invalid | Sign-up or change-password form | Try: 9 characters; `password123`; a password holding the email name (4 or more characters); `aaabbbaaab`; 201 characters; then a valid 12-character password | Each bad one is refused with a message saying what to change; the valid one is accepted | — | Not run | — |
| TC-ACC-07 | AC-22.7 | Password reset · normal and edge | VOL-A signed in on two browsers | Request a reset; open the link; set a new password; open the same link again; separately open a link that is 61 minutes old | New password works, old does not, both sessions end; the second use and the old link show the link-problem page (SC-P11) | — | Not run | — |
| TC-ACC-08 | AC-22.8 | Password reset · privacy | An unknown email and VOL-A’s | Request a reset for each | The reply text is identical; only VOL-A’s request sends an email | — | Not run | — |
| TC-ACC-09 | AC-22.9 | Sign-in · normal | ORG-A signed out | Open an organization page, sign in; then sign in with no “next” | Lands on the page asked for, then on own Home | — | Not run | — |
| TC-ACC-10 | AC-22.10 | Email confirmation · edge | VOL-C with a link older than 3 days | Open the old link; press the button for a new link | A clear message and the button; a new email is sent and its link confirms the address | — | Not run | — |
| TC-ACC-11 | AC-22.11 | Email confirmation · edge | VOL-C signed in | Press “Send the link again” twice within a minute | The second is refused with “Please wait a minute before asking for another.” | — | Not run | — |
| TC-ACC-12 | AC-22.12 | Change password · invalid | VOL-A signed in | A wrong current password with a good new one | Refused; password unchanged; after 5 wrong tries in 15 minutes the sixth is refused too | — | Not run | — |
| TC-ACC-13 | FR-22 | Change password · normal | VOL-A signed in on two browsers | Change the password with the right current one | Saved; this session goes on; the other session ends | — | Not run | — |
| TC-ACC-14 | AC-23.1 | Two-step set-up · permission | ADM-N invited | Sign in; try `/admin/users`; scan the QR code and enter the first code | Before the code only the set-up page opens; after it, 8 backup codes are shown once and Home opens | — | Not run | — |
| TC-ACC-15 | AC-23.2 | Two-step code · normal and invalid | ADM-1 | Enter in turn: the right code; a wrong code; the same code again; a code from one step ago; a code from two steps ago | Right and one-step-old accepted; wrong, reused and two-steps-old refused with “That code didn’t work. Check the time on your phone and try again.” | — | Not run | — |
| TC-ACC-16 | AC-23.3 | Backup code · edge | ADM-1 with 8 backup codes | Sign in with one backup code, sign out, use the same one again | The first works; the second is refused | — | Not run | — |
| TC-ACC-17 | AC-23.4 | Two-step for organizations · normal | ORG-A signed in | Turn on; sign out and in; turn off with a wrong then the right password; then open ADM-1’s two-step page | A code is asked at each sign-in; off needs the password; the administrator page offers no way to turn it off | — | Not run | — |
| TC-ACC-18 | AC-23.7 | Two-step reset · permission | ADM-2 signed in; ORG-A has two-step on and a second session open | ADM-2 resets ORG-A’s two-step | ORG-A’s sessions end; the next sign-in goes to set-up; the log shows `mfa_reset` for `user:<id>` | — | Not run | — |
| TC-ACC-19 | AC-23.6 | Two-step lock · edge | ADM-1 at the code step | Six wrong codes, then the right one; move the clock 16 minutes; enter the right one | The seventh is refused with “Too many tries. Please wait 15 minutes.”; after 16 minutes the right code works | — | Not run | — |
| TC-ACC-20 | AC-26.2, AC-26.3, AC-26.4 | Account settings · normal and invalid | VOL-A, ORG-A, ADM-1 | Save a valid name and phone; save an invalid phone; open the page as each role | “Your details are saved.”; the invalid one saves nothing; two-step is offered to ORG-A and ADM-1 only; no field changes the sign-in email | — | Not run | — |
| TC-ACC-21 | AC-39.1, AC-39.3 | Public pages · normal | A visitor; VOL-A | Open the start page, sign-in, sign-up, help, terms, privacy and five signed-in pages | Every page shows the Call PCC bar with the Site details number; terms and privacy open from sign-up and every footer | — | Not run | — |
| TC-ACC-22 | AC-39.2 | Text size · persistence | A visitor | Choose “Text size: large”; open three more pages; reload | Text is 1.25 times larger on every page; cookie `pcc_text` is `large` | — | Not run | — |
| TC-ACC-23 | AC-39.4 | Health check · normal | App running | Open `/healthz` signed out | Status 200 and the word “ok”; nothing else | — | Not run | — |
| TC-ACC-24 | AC-39.5 | Error pages · failure | VOL-A signed in | Open `/nope`; post a form without its token; open an organization page; upload a 4 MB file; make the server fail in a test | The 404, 400, 403, 413 and 500 pages of Table F-7, each with a link to the start page and no technical text | — | Not run | — |

### K.4 Organizations (TC-ORG)

**Table K-4. Organization tests.**

| ID | Requirement | Feature · type | Preconditions | Inputs and steps | Expected result | Actual | Result | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-ORG-01 | AC-01.2, AC-01.6 | Organization registration · normal | A visitor; terms page reachable | Fill SC-P05 with valid data, tick the terms, submit; confirm the email link; sign in | One account and one profile with status *pending*; “Check your email”; then “Waiting for PCC approval” (SC-P12) | — | Not run | — |
| TC-ORG-02 | AC-01.1 | Organization registration · invalid | A visitor | Submit once for each fault: empty name; name of 121 characters; mission of 1,001; no cause; ZIP not in the list; bad email; password of 9 characters | Nothing is saved; each fault shows a plain message next to its field | — | Not run | — |
| TC-ORG-03 | AC-01.3 | Organization registration · invalid | ORG-A exists | Register with ORG-A’s sign-in email in capitals | Refused with “An account with that email already exists. Try signing in, or reset your password.” | — | Not run | — |
| TC-ORG-04 | AC-01.4 | Organization registration · edge | ORG-A exists | Register the same name with extra spaces and other capitals, same ZIP code | Refused with the message that says to sign in or call PCC; the same name at another ZIP code is accepted | — | Not run | — |
| TC-ORG-05 | AC-01.5 | Organization registration · invalid | A visitor | Submit a valid form with the terms box unticked | Registration is not completed; the message sits next to the box | — | Not run | — |
| TC-ORG-06 | AC-01.6 | Organization state · permission | ORG-P signed in | Open the post-opportunity address; try to post | The page “Waiting for PCC approval”; nothing can be published | — | Not run | — |
| TC-ORG-07 | AC-01.7 | Logo upload · normal and invalid | ORG-A signed in | Upload: a 300 × 300 PNG of 200 KB; a 2 MB PNG; a GIF; an SVG | The good logo is stored under a random name and shrunk to fit 400 × 400; the others are refused with a message and the rest of the form is kept | — | Not run | — |
| TC-ORG-08 | AC-01.8 | Organization registration · failure | The database write is made to fail in a test | Submit a valid form | No success message and no email | — | Not run | — |
| TC-ORG-09 | AC-02.1 | Organization profile · permission | ORG-A and ORG-B | ORG-A opens ORG-B’s profile address | The 403 page “You don’t have access to that page.” | — | Not run | — |
| TC-ORG-10 | AC-02.2 | Organization profile · normal and invalid | ORG-A signed in | Save a valid change; save a mission of 1,001 characters | “Your organization profile is saved.”; the long mission saves nothing | — | Not run | — |
| TC-ORG-11 | AC-02.3, BR-18 | Organization profile · invalid | ORG-A signed in | Put `Write to jo@example.org` in the mission | Refused: “Please take the email address out of Mission. Contact details are shared only after you connect.” | — | Not run | — |
| TC-ORG-12 | AC-02.4, AC-02.5 | Organization deletion request · normal and invalid | ORG-A signed in | Ask to delete with a wrong password; with the right one; then cancel the request | Wrong password refused; right one shows “Deletion requested”; cancelling removes the mark | — | Not run | — |
| TC-ORG-13 | AC-02.6, AC-16.9 | Rejected organization · normal | ORG-R signed in | Press “Send again” | Status becomes *pending* and ORG-R is in the approval queue | — | Not run | — |
| TC-ORG-14 | AC-02.7 | Organization profile · permission | ORG-A signed in | Open the profile | The text “To change your sign-in email, call PCC” and no field for it | — | Not run | — |
| TC-ORG-15 | AC-03.1, AC-03.3 | Post opportunity · normal | ORG-A approved | Fill SC-O03 with valid data and publish | Status *active*; “Your opportunity is published.”; listed on the Opportunities page | — | Not run | — |
| TC-ORG-16 | AC-03.2 | Post opportunity · invalid | ORG-A approved | Submit once for each fault: no title; title of 121 characters; no kind of help; no description; no date | Nothing is saved; each problem is shown next to its field | — | Not run | — |
| TC-ORG-17 | AC-03.4 | Post opportunity · edge | ORG-A approved | (a) On-site with no ZIP code; (b) on-site with ZIP 00099 (not in the list); (c) remote with no ZIP code | (a) and (b) refused; (c) accepted | — | Not run | — |
| TC-ORG-18 | AC-03.5, BR-18 | Post opportunity · invalid | ORG-A approved | Title `Call 252-555-0147`; description `Visit www.example.org` | Both refused naming the phone number and the web link | — | Not run | — |
| TC-ORG-19 | AC-03.6 | Street address · privacy | OPP-1 with a street address, VOL-A not connected | VOL-A opens OPP-1 and its pages | The street address appears nowhere | — | Not run | — |
| TC-ORG-20 | AC-03.7 | Post opportunity · invalid | ORG-A approved | End time equal to start time; minimum age 17; spots 0 | Each refused with a message | — | Not run | — |
| TC-ORG-21 | AC-03.8 | Post opportunity · failure | The database write is made to fail | Publish a valid form | No “published” message; nothing listed | — | Not run | — |
| TC-ORG-22 | AC-03.9 | Post opportunity · edge | ORG-A approved | Submit the same form twice with the same submit key | One opportunity | — | Not run | — |
| TC-ORG-23 | AC-03.10, AC-13.7 | Post opportunity · notice | VOL-A and VOL-B; OPP-6 fits VOL-A only | ORG-A publishes OPP-6, then edits it twice | VOL-A gets one in-app N4 and VOL-B none | — | Not run | — |
| TC-ORG-24 | AC-04.1 | Manage opportunities · normal | OPP-1 active | Pause, resume, mark filled, reopen; then edit the end date | Each succeeds and shows on the Opportunities page | — | Not run | — |
| TC-ORG-25 | AC-04.2 | Manage opportunities · invalid | OPP-5 filled, an expired opportunity | Try Pause on OPP-5; try Reopen on the expired one | Refused with “This opportunity is \<status>, so that action isn’t available.”; status unchanged | — | Not run | — |
| TC-ORG-26 | AC-04.3, BR-09 | Manage opportunities · edge | OPP-1 to OPP-5 plus a deleted one | VOL-A opens Discover; ORG-A opens the PCC Connect review | Paused, filled, expired and deleted ones appear in neither | — | Not run | — |
| TC-ORG-27 | AC-04.4 | Manage opportunities · notice | VOL-A with a pending interest in OPP-1 | ORG-A changes the start time twice in a row | VOL-A gets N5 once per change and nobody else gets it | — | Not run | — |
| TC-ORG-28 | AC-04.6 | Manage opportunities · edge | OPP-1 | Press Delete, then Cancel | OPP-1 is unchanged | — | Not run | — |
| TC-ORG-29 | AC-04.7 | Expiry · edge | OPP-1 with an end date of yesterday | (a) Ask for matching before the daily job; (b) run `send-reminders` after 8:00 am Eastern | (a) Not offered; (b) status *expired* | — | Not run | — |
| TC-ORG-30 | AC-04.8 | Delete opportunity · persistence | OPP-1 with one interest | Delete OPP-1; open Reports | Gone from every list; report counts still include it | — | Not run | — |
| TC-ORG-31 | AC-04.9 | Edit with a connection · edge | A confirmed connection on OPP-1 | Raise the minimum age to 30; add a required skill | The connection stays *confirmed* | — | Not run | — |
| TC-ORG-32 | AC-05.1, AC-05.2 | Review PCC Connects · privacy | OPP-1; VOL-A eligible, VOL-B not | ORG-A opens the PCC Connect review for OPP-1 | Only VOL-A is listed; the card shows first name, city, picks, notes, score and label, and no last name, email, phone or ZIP code | — | Not run | — |
| TC-ORG-33 | AC-05.3, BR-20 | Review PCC Connects · matching | Golden world, OL1 | Open the list for OP101 | The order of Table E-21 including the tie rule and the “Score unavailable” group last | — | Not run | — |
| TC-ORG-34 | AC-05.4, AC-05.5 | Organization interest · normal | OPP-1; VOL-A eligible | ORG-A expresses interest in VOL-A twice; then VOL-B (who had already expressed interest) | One record for VOL-A, status *pending*; VOL-B becomes a connection | — | Not run | — |
| TC-ORG-35 | AC-05.6 | Review PCC Connects · permission | OPP-3 (ORG-B), OPP-4 paused | ORG-A opens the review for OPP-3; for OPP-4 | 403 for OPP-3; OPP-4 shows the status instead of a list | — | Not run | — |
| TC-ORG-36 | AC-05.7 | Decline a PCC Connect · normal | VOL-A listed for OPP-1 | ORG-A declines VOL-A | VOL-A leaves the list; no notice goes to VOL-A; VOL-A’s Connections page shows “Not selected this time” | — | Not run | — |
| TC-ORG-37 | AC-05.8 | Review PCC Connects · edge | OPP with no eligible PCC Connects | Open the review | “No PCC Connects match yet. We will tell you when one does.” | — | Not run | — |
| TC-ORG-38 | AC-28.1, AC-28.2 | Copy as new · normal | OPP-1 expired | Press “Copy as new”, set new dates, publish | A pre-filled form with empty dates; a separate new opportunity; OPP-1 keeps its status and history | — | Not run | — |
| TC-ORG-39 | AC-29.1, AC-29.2 | Ending-soon notice · edge | OPP-1 ends in 3 days | Run the daily job twice; extend the end date by 10 days; move the clock to the new third-to-last day; run again | One N9 the first day and none the second run; a new N9 on the new day | — | Not run | — |
| TC-ORG-40 | AC-29.3, AC-29.4 | No-interest banner · edge | Three active opportunities posted 10, 9 and 10 days ago; OPP-4 paused | Open the organization Home; then a PCC Connect expresses interest in the first | Banner for the 10-day ones only and not for OPP-4; the first drops off after the interest | — | Not run | — |

### K.5 PCC Connects (TC-VOL)

**Table K-5. PCC Connect tests.**

| ID | Requirement | Feature · type | Preconditions | Inputs and steps | Expected result | Actual | Result | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-VOL-01 | AC-06.1, BR-03 | Age check · invalid | A visitor | Sign up with a date of birth that makes the person 17 years 364 days old today | “PCC Connect is open to people 18 and older right now. Please come back when you turn 18.”; no account, profile or date is stored | — | Not run | — |
| TC-VOL-02 | AC-06.2 | Age check · edge | Clock fixed at November 9, 2026 | Dates of birth: 2008-11-09; 2008-11-10 | The first is accepted; the second is refused | — | Not run | — |
| TC-VOL-03 | AC-06.3 | PCC Connect sign-up · invalid | A visitor on step 1 | Leave out each required field in turn; use an invalid email | The step is blocked and a message sits next to the field | — | Not run | — |
| TC-VOL-04 | AC-06.4 | PCC Connect sign-up · invalid | VOL-A exists | Sign up with VOL-A’s email | The message of AC-01.3 | — | Not run | — |
| TC-VOL-05 | AC-06.5 | PCC Connect sign-up · invalid | A visitor | Submit step 1 without the terms tick | No account is created | — | Not run | — |
| TC-VOL-06 | AC-06.6 | PCC Connect sign-up · invalid | A visitor | ZIP code 00099 | “We couldn’t find that ZIP code. Check it or call PCC.” | — | Not run | — |
| TC-VOL-07 | AC-06.7 | PCC Connect sign-up · persistence | Step 1 done | Close the browser after step 3; sign in and return | The saved steps are kept and the wizard resumes at the next step | — | Not run | — |
| TC-VOL-08 | AC-06.9 | Background-check answer · normal | Sign-up step 6 | Submit once ticked and once unticked | Stored as yes and no; not shown on any page | — | Not run | — |
| TC-VOL-09 | AC-06.10 | PCC Connect sign-up · failure | The database write is made to fail | Finish step 6 | No success screen | — | Not run | — |
| TC-VOL-10 | UC-VOL-01 | PCC Connect sign-up · normal | A visitor; fixture ZIPs and OPP-1 | Complete all six steps with valid data, open the email link, sign in | “Check your email”, then “Email confirmed”, then Home (SC-V01) with first suggestions that include OPP-1 | — | Not run | — |
| TC-VOL-11 | AC-07.1 | PCC Connect profile · permission | VOL-A and VOL-B | VOL-A tries VOL-B’s profile address | 403; only the own profile opens | — | Not run | — |
| TC-VOL-12 | AC-07.2 | PCC Connect profile · normal and invalid | VOL-A signed in | Add a skill and save; clear the ZIP code and save | The skill is used by the next ranking; the invalid change saves nothing | — | Not run | — |
| TC-VOL-13 | AC-07.3 | PCC Connect profile · invalid | VOL-A signed in | Change the date of birth to one under 18 | Refused; the old date stays | — | Not run | — |
| TC-VOL-14 | AC-07.4, AC-07.5 | PCC Connect deletion · normal and invalid | VOL-A signed in | Delete with a wrong password; press Cancel; delete with the right password | Wrong refused; cancel changes nothing; right scrubs the account and signs the person out | — | Not run | — |
| TC-VOL-15 | AC-07.6 | Date of birth · privacy | VOL-A | ORG-A and ADM-1 open every page that can mention VOL-A | The date of birth appears on none | — | Not run | — |
| TC-VOL-16 | AC-08.1, AC-08.2 | Discover · normal | VOL-A, several opportunities | Open Discover | Only eligible opportunities, ranked by BR-20; scores show one decimal such as 94.5 | — | Not run | — |
| TC-VOL-17 | AC-08.3 | Express interest · normal | VOL-A on a card for OPP-1 | Press “I’m interested” | One *pending* response; the card goes; “Thanks. We’ll tell the organization.” | — | Not run | — |
| TC-VOL-18 | AC-08.4 | Decline · normal | VOL-A on a card for OPP-3 | Press “Not for me” | “Okay, we won’t show this one again.”; OPP-3 never returns to VOL-A | — | Not run | — |
| TC-VOL-19 | AC-08.5 | Respond · invalid | OPP-1 becomes paused after the page loads | Press “I’m interested” on the old page | Refused with the message that the opportunity is no longer available; nothing recorded | — | Not run | — |
| TC-VOL-20 | AC-08.6 | Respond · edge | VOL-A | Send the same response twice | One record | — | Not run | — |
| TC-VOL-21 | AC-08.7 | Discover · edge | A PCC Connect who fits nothing | Open Discover | “No opportunities fit right now. We will tell you when one does.” | — | Not run | — |
| TC-VOL-22 | AC-08.9 | Respond · permission | VOL-A and VOL-B; a signed-out browser | Post VOL-B’s response id as VOL-A; open Discover signed out | The first is refused (403); the second goes to sign-in | — | Not run | — |
| TC-VOL-23 | AC-08.10, AC-11.2 | Undecidable pair · edge | VOL-D (no date of birth) | Open Discover | No card for opportunities that need the missing answer; “Finish your profile to see more opportunities.” appears once, with a link | — | Not run | — |
| TC-VOL-24 | AC-09.1, AC-09.2, AC-09.3 | Save for later · normal | VOL-A, OPP-1 | Save twice, then remove | Listed once with no error on the repeat; then gone; no interest, connection or notice was created | — | Not run | — |
| TC-VOL-25 | AC-09.4 | Save for later · edge | OPP-1 saved, then paused | Open Saved | OPP-1 is listed with its status instead of a score | — | Not run | — |
| TC-VOL-26 | AC-09.5 | Save for later · failure | The write is made to fail | Press Save | No confirmation; the list is unchanged | — | Not run | — |
| TC-VOL-27 | AC-10.1, AC-10.2, AC-10.3 | Form inputs · invalid | VOL-A and ORG-A | Post a pick-list id that does not exist or is turned off; leave out a required field; leave out an optional one | The tampered value is refused and nothing is saved; the required gap blocks; the optional gap does not | — | Not run | — |
| TC-VOL-28 | AC-10.4, AC-10.5 | Time bands · edge | A PCC Connect free only Saturday afternoon | Opportunities starting 11:59 am, 12:00 pm, 4:59 pm and 5:00 pm | Only the 12:00 and 4:59 starts fit the afternoon band; a change to the profile is used at the next request | — | Not run | — |
| TC-VOL-29 | AC-10.6, AC-32.3 | Pick-lists · persistence | A skill used by VOL-A’s profile | ADM-1 turns the skill off | It disappears from forms, matching ignores it, the profile row is not deleted | — | Not run | — |

### K.6 The matching engine (TC-MAT)

The case ids (G-1 to G-20, W-1 to W-3, S4-1 to S4-8, S6-1 to S6-7, AR-1 to AR-12, J1 to J3, OL1, OL2) are the rows of Section E.8. Every number is in the tables named there, so these tests do not repeat it. The golden world is loaded from the two companion files of Appendix E.

**Table K-6. Matching tests.**

| ID | Requirement | Feature · type | Preconditions | Inputs and steps | Expected result | Actual | Result | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-MAT-01 | AC-11.7 | Golden world · matching | The golden world of E.8 loaded; clock Monday, November 9, 2026 | Run the golden test file with the engine | Every asserted score, order, label, sentence and result of E.8 comes out exactly | — | Not run | — |
| TC-MAT-02 | AC-11.1, G1 | Age gate · matching | E.8 | G-1, G-2, G-19, G-20, G-11 | G-1 excluded with its sentence; G-2 and G-19 pass; G-20 excluded; G-11 undecidable and shown to nobody | — | Not run | — |
| TC-MAT-03 | AC-11.1, G2 | Required-items gate · matching | E.8 | G-3, G-14, W-2, W-3 | Excluded, with the one, two and “and 2 more” sentences of Tables E-24 and E-25 | — | Not run | — |
| TC-MAT-04 | AC-11.1, G3 | Background-check gate · matching | E.8 | G-4, G-12 | G-4 excluded with its sentence; G-12 undecidable | — | Not run | — |
| TC-MAT-05 | AC-11.1, G4 | Availability gate · matching | E.8 | G-5, G-6, G-7, W-1 | Excluded with the season, day and time-of-day sentences | — | Not run | — |
| TC-MAT-06 | G4, S4 | Schedule fit · matching | E.8 | S4-1 to S4-8 | The schedule fit of Table E-4 for each case | — | Not run | — |
| TC-MAT-07 | G5, AC-11.1 | Open and new gate · matching | E.8 | G-15 to G-18; Ana in Tables E-22 and E-23 | Closed pairs are dropped without a trace: not listed and not counted as hidden | — | Not run | — |
| TC-MAT-08 | G6 | Place gate · matching | E.8 | G-8, G-9, G-10, G-13 | Excluded with the format and distance sentences; G-13 undecidable | — | Not run | — |
| TC-MAT-09 | G6, S6 | Distance and distance fit · matching | E.8, Table E-11 | S6-1 to S6-7; the same ZIP twice | The distance fit of Table E-5; the same ZIP is 0.0 miles; rounding is half up to one decimal | — | Not run | — |
| TC-MAT-10 | AC-11.3, BR-20 | Exact arithmetic · matching | E.8, Table E-6 | AR-1 to AR-12; Maya and Priya on OP101 | All listed scores; AR-3 is 84.9, AR-5 is 69.9, Maya and Priya 81.3 (a float rounding would give 84.8, 69.8 and 81.2) | — | Not run | — |
| TC-MAT-11 | AC-27.3, BR-20 | Fit labels · edge | E.8 | AR-2, AR-3, AR-4, AR-5, AR-7, AR-8 | 85.0 is Excellent, 84.9 Good, 70.0 Good, 69.9 Possible | — | Not run | — |
| TC-MAT-12 | AC-08.1, BR-20 | PCC Connect ranked list · matching | E.8 case J1 | Rank Jordan’s opportunities | The list of Table E-17: order, scores to one decimal, labels | — | Not run | — |
| TC-MAT-13 | BR-20, AC-05.3 | Tie rules · edge | E.8 | OP102, OP109, OP108 (Table E-17); Maya and Priya, Sam and Ben, Dee and Lou (Table E-21) | Ties go to the earlier posting date then the lower id (opportunities), the earlier sign-up then the lower id (PCC Connects); unscored pairs follow scored ones in the same order | — | Not run | — |
| TC-MAT-14 | AC-27.1, AC-27.5 | Reasons · matching | E.8 case J1 | Build the sentences for each card | Table E-18 exactly: one to three sentences, strongest first, each true for the pair, none naming another person’s protected data | — | Not run | — |
| TC-MAT-15 | AC-27.4, AC-27.6 | Hidden list · matching | E.8 case J1 | Open Jordan’s hidden list; then use a PCC Connect with none hidden | Table E-19 with its footer text; only G1 to G4 and G6 failures; no footer when none are hidden | — | Not run | — |
| TC-MAT-16 | AC-11.5, AC-17.4 | Weights · matching | E.8 cases J2 and J3 | Rank Jordan with weights 40/20/10/10/10/10, then with weights totalling 95 | J2 as in Table E-20; J3 keeps every eligible pair but labels each “Score unavailable” | — | Not run | — |
| TC-MAT-17 | FR-05, AC-05.1 | Organization side · matching | E.8 case OL1 | List PCC Connects for OP101 | Table E-21 in order; the PCC Connects of Table E-22 are absent and no reason is shown to the organization | — | Not run | — |
| TC-MAT-18 | G5, FR-12 | Pairs with a record · matching | E.8 case OL2 | Check each pair of Table E-23 on its own | The “new” half of G5 is not applied; the other checks are | — | Not run | — |
| TC-MAT-19 | AC-11.4 | Same input, same output · edge | E.8 | Run J1 and OL1 1,000 times, and with the input lists in shuffled order | Identical output every time | — | Not run | — |
| TC-MAT-20 | AC-11.6 | Stored score · persistence | VOL-A, OPP-1 | Express interest; then change a weight | The interest row holds the score at the moment of the response as whole tenths; ranking uses the new weight | — | Not run | — |
| TC-MAT-21 | AC-27.2 | Breakdown bars · matching | E.8 case J1 | Read each card’s six bars and weights | The bars multiplied by their weights give the score shown, within the one-decimal rounding | — | Not run | — |
| TC-MAT-22 | E.9, AC-11.8 | Engine isolation · edge | The source code | Search `matching.py` for imports of the database, the web framework, the clock, a random generator or the network; search all code for `round(` in the score path and for float arithmetic on scores | None found; only the standard-library modules named in E.9 | — | Not run | — |
| TC-MAT-23 | E.9 | Random comparison · matching | The reference file and the engine | Compare 500 random PCC Connect and opportunity pairs (seed 4173) | The engine and the reference give identical results for every pair | — | Not run | — |
| TC-MAT-24 | E.9, AC-08.1 | Screen check · matching | A temporary database loaded with E.8 | Open Discover as Jordan and the OP101 review as the organization | The screens show the same lists, scores and sentences as the pure function does | — | Not run | — |

### K.7 Interest and connection (TC-CON)

**Table K-7. Connection tests.**

| ID | Requirement | Feature · type | Preconditions | Inputs and steps | Expected result | Actual | Result | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-CON-01 | AC-12.1, AC-12.2, BR-07 | Mutual interest · normal | VOL-A eligible for OPP-1 (2 spots) | VOL-A expresses interest; ORG-A then expresses interest in VOL-A | After the first: *pending*, no connection. After the second: exactly one connection, both told (N3) | — | Not run | — |
| TC-CON-02 | AC-12.2 | Mutual interest · normal | VOL-B eligible for OPP-1 | The organization first, then the PCC Connect | Exactly one connection, created by the second action | — | Not run | — |
| TC-CON-03 | AC-12.3 | Mutual interest · edge | A connection exists | Repeat both actions | No second record and no second connection | — | Not run | — |
| TC-CON-04 | AC-12.4 | Mutual interest · invalid | A pending interest on OPP-1 | Before the second action, (a) pause OPP-1; (b) make VOL-A fail a gate; (c) fill the last spot; then act | No connection in any case; a plain message; nothing released | — | Not run | — |
| TC-CON-05 | AC-12.5 | Last spot · edge | OPP-3 (1 spot) with pending interests from VOL-A and VOL-B | Two accept actions sent at the same instant | One connection; the other is refused with the “no spot left” message; spots left is 0 | — | Not run | — |
| TC-CON-06 | AC-12.6 | Mutual interest · failure | A pending interest; the write is made to fail | Second party acts | No connection and no contact details released | — | Not run | — |
| TC-CON-07 | AC-12.7, BR-16 | Declined or withdrawn · edge | One declined pair and one withdrawn pair | Either side tries to express interest again | Refused; the pair never becomes a connection | — | Not run | — |
| TC-CON-08 | AC-12.8 | Unconfirmed email · permission | VOL-C | Press “I’m interested” | “Confirm your email first.”; nothing recorded | — | Not run | — |
| TC-CON-09 | AC-14.1, BR-13 | Contact release · privacy | A pending interest, no connection | Open every page of both sides for that pair and read the emails | No last name, email, phone or street address of the other side anywhere | — | Not run | — |
| TC-CON-10 | AC-14.2, AC-14.6 | Contact release · normal | A connection; OPP-1 with the address box ticked, OPP-2 without | Both open the connection page | Each sees exactly the fields of Table C-1 for “after a connection”; the street address only on OPP-1 | — | Not run | — |
| TC-CON-11 | AC-14.3 | Contact release · permission | A connection between VOL-A and ORG-A | VOL-B and ORG-B open its page | 403 for both | — | Not run | — |
| TC-CON-12 | AC-14.4, AC-24.4 | Contact release · persistence | A connection | End it by withdrawal, then by removal, then by deletion in three cases | The details disappear for both sides each time | — | Not run | — |
| TC-CON-13 | AC-14.5 | Deleted other side · edge | A connection whose PCC Connect is deleted | The organization opens its Connections page | “Former PCC Connect” and no details | — | Not run | — |
| TC-CON-14 | AC-14.7 | Organization Connections · normal | ORG-A with two connections | Open SC-O06 | Both listed with the PCC Connect’s details | — | Not run | — |
| TC-CON-15 | AC-24.1 | Withdraw · normal | A pending interest | The PCC Connect withdraws | Interest *withdrawn*; no connection exists | — | Not run | — |
| TC-CON-16 | AC-24.2, AC-24.3 | Withdraw from a connection · normal | A confirmed connection on OPP-1 | The PCC Connect withdraws | Connection *ended*, interest *withdrawn*, spots left goes up by one, the organization gets N6 (in-app and email) | — | Not run | — |
| TC-CON-17 | AC-24.5, AC-24.6 | Withdraw · edge | A withdrawn pair | Open Discover; run send-reminders the day before an occurrence | The opportunity never shows again and cannot be re-selected; no reminder is made | — | Not run | — |
| TC-CON-18 | AC-24.7, AC-24.8, AC-24.9 | Withdraw · permission and failure | A connection | Cancel at the confirm page; VOL-B posts the withdrawal; make the write fail | Nothing changes in any case; VOL-B gets 403; no notice is sent | — | Not run | — |

### K.8 Notices, emails and reminders (TC-NOT)

**Table K-8. Notification tests.**

| ID | Requirement | Feature · type | Preconditions | Inputs and steps | Expected result | Actual | Result | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-NOT-01 | AC-13.1 | Notice events · normal | Fixtures; `MAIL_MODE=fake` | Cause each event N1 to N10 once (Table H-8) | Each makes the in-app notice for exactly the people listed and an email only where Table H-8 says so | — | Not run | — |
| TC-NOT-02 | AC-13.2 | Email down · failure | The email service is made to fail | Express interest | The action succeeds; the in-app notice exists; its email status is *failed* | — | Not run | — |
| TC-NOT-03 | AC-13.3 | Duplicate events · edge | One event | Cause the same event twice | One notice per person | — | Not run | — |
| TC-NOT-04 | AC-13.4, BR-14 | Email content · privacy | Every notice type created | Read every email subject and body | Only first names, organization name, title, date, time and a sign-in link; the wording of Appendix C | — | Not run | — |
| TC-NOT-05 | AC-13.5 | Retry · failure | Three failed emails with 0, 2 and 3 attempts | Run retry-emails with the service up, then down | Those with fewer than 3 attempts are retried and marked *sent*; the one with 3 stays *failed*; attempts go up on a failure | — | Not run | — |
| TC-NOT-06 | AC-13.6 | Unconfirmed email · edge | VOL-C | Make a notice for VOL-C | In-app notice present; email status *skipped* | — | Not run | — |
| TC-NOT-07 | AC-13.8 | N5 recipients · edge | OPP-1 with a withdrawn, a declined and an uninvolved PCC Connect, and one with a pending interest | Change the start time | N5 reaches only the PCC Connect with a pending interest or a connection | — | Not run | — |
| TC-NOT-08 | AC-13.9 | Connection notices · normal | A mutual interest | The second party acts | Both get N3; neither gets N1 or N2 | — | Not run | — |
| TC-NOT-09 | AC-15.1, BR-11 | Reminders · normal | A connection with an occurrence tomorrow; clock 8:00 am Eastern today | Run send-reminders | Each party gets one in-app notice and one email | — | Not run | — |
| TC-NOT-10 | AC-15.2, AC-37.3 | Reminders · edge | The same | Run the command twice | Nothing new the second time | — | Not run | — |
| TC-NOT-11 | AC-15.3 | Reminders · edge | Connections on a paused, a deleted and a removed opportunity, an ended connection and a withdrawn PCC Connect | Run the command | No reminder for any of them | — | Not run | — |
| TC-NOT-12 | AC-15.4 | Reminders · edge | A reminder not yet made; the opportunity is moved by one day | Run the command on the new day before | The reminder uses the new date | — | Not run | — |
| TC-NOT-13 | AC-15.5, AC-26.1 | Reminder switch · normal | VOL-A with “Email me reminders” off | Run the command; run for an N9 | N7 and N9 appear in-app only, with no email | — | Not run | — |
| TC-NOT-14 | AC-15.6 | Reminder email failure · failure | The email service down | Run the command | In-app notices exist; emails *failed* and retried later; a job\_runs row records the run | — | Not run | — |
| TC-NOT-15 | AC-15.7 | Weekly repeat · edge | A weekly opportunity with a connection | Run the command on two successive eves | One reminder per occurrence | — | Not run | — |
| TC-NOT-16 | AC-25.1, AC-25.2, AC-25.3, AC-25.4 | Notifications page · normal | VOL-A with 3 unread notices | Open the page; open one notice; press “Mark all as read”; then use a PCC Connect with none | Newest on top and unread count 3; count 2 after opening; 0 after “Mark all”; “You have no notifications.” | — | Not run | — |
| TC-NOT-17 | AC-25.5 | Notifications page · permission | A notice of VOL-A | VOL-B opens its address | 403 | — | Not run | — |
| TC-NOT-18 | BR-11, UC-SYS-01 | Reminder timing · edge | Clock 7:59 am, then 8:00 am, then the host was down until 11 am | Run the command at each time | Nothing before 8:00 am; reminders at 8:00 am; the 11 am run sends the day’s reminders once | — | Not run | — |

### K.9 Administrators (TC-ADM)

**Table K-9. Administrator tests.**

| ID | Requirement | Feature · type | Preconditions | Inputs and steps | Expected result | Actual | Result | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-ADM-01 | AC-16.1 | Approval queue · normal | ORG-P and two more pending organizations registered on different days; ORG-A approved | ADM-1 opens SC-A02 | Only the pending ones, oldest first | — | Not run | — |
| TC-ADM-02 | AC-16.2 | Approve · normal | ORG-P pending | ADM-1 presses *Approve* | Status *approved*, administrator and time recorded, N8 sent, ORG-P can now publish | — | Not run | — |
| TC-ADM-03 | AC-16.3 | Reject · invalid and normal | ORG-P pending | *Reject* with no note; then with a note | Refused without a note; with one, status *rejected* and N8 carries the note | — | Not run | — |
| TC-ADM-04 | AC-16.4 | Ask for information · invalid and normal | ORG-P pending | *Ask for more information* with no note; then with a note | Refused without a note; with one the status stays *pending*, N8 is sent and the date is recorded | — | Not run | — |
| TC-ADM-05 | AC-16.5 | Decision · edge | ORG-P already approved by ADM-2 | ADM-1 presses *Reject* on the old page | The current status is shown and nothing changes | — | Not run | — |
| TC-ADM-06 | AC-16.6, AC-19.6, AC-17.7 | Administrator pages · permission | VOL-A and ORG-A signed in | Open the queue, attention, weights, moderation, reports, export, users, pick-lists, log, backups and site pages | 403 on every one | — | Not run | — |
| TC-ADM-07 | AC-16.7 | Decision · failure | The write is made to fail | Press *Approve* | No confirmation; status unchanged | — | Not run | — |
| TC-ADM-08 | AC-16.8 | Decision · log | Any decision | Open the activity log | An entry with administrator id, time, `org:<id>` and the decision | — | Not run | — |
| TC-ADM-09 | AC-17.1, AC-17.5, AC-17.6 | Weights · normal | Default weights 30/20/15/15/10/10 | Save 40/20/10/10/10/10; rank for VOL-A | Saved, logged with each old and new value and the administrator; the next ranking uses the new weights | — | Not run | — |
| TC-ADM-10 | AC-17.2, AC-17.3, BR-19 | Weights · invalid | Weights saved | Try: a total of 99; -1; 101; an empty box; 12.5 | Each refused as a whole; for 99 the message is “The six weights must add up to 100. They add up to 99.”; the stored weights are unchanged | — | Not run | — |
| TC-ADM-11 | AC-17.4 | Weights · edge | Weights saved | Save 0/30/20/20/15/15 | Accepted; the first factor adds nothing to any score | — | Not run | — |
| TC-ADM-12 | AC-17.8 | Weights screen · normal | ADM-1 | Open SC-A07 | No preview and no version list; the running total shows | — | Not run | — |
| TC-ADM-13 | AC-18.1 | Moderation · normal | Fixtures | Search by an organization name, a PCC Connect name and an opportunity title | The matching items are found | — | Not run | — |
| TC-ADM-14 | AC-18.2 | Moderation · invalid | An item | *Remove*, *Restore* and *Correct* each with no reason | Each refused | — | Not run | — |
| TC-ADM-15 | AC-18.3, AC-18.4 | Remove · normal | OPP-1 with an interest | Remove with a reason | OPP-1 is absent from every list and result; the owner sees it marked removed with the reason and gets N10 (in-app and email) | — | Not run | — |
| TC-ADM-16 | AC-18.5 | Restore · normal | OPP-1 removed | Restore with a reason | OPP-1 is back in matching | — | Not run | — |
| TC-ADM-17 | AC-18.6, AC-18.7 | Moderation · edge | OPP-1 removed | Remove it again from an old page; press Cancel on a confirm page | Current status shown, nothing changed | — | Not run | — |
| TC-ADM-18 | AC-18.8, AC-18.9 | Moderation · log and failure | Any action | Do one; make the next one fail | A history record and a log entry for the first; for the failure the last saved state remains and no notice is sent | — | Not run | — |
| TC-ADM-19 | AC-18.10 | Moderation · privacy | VOL-A | Open VOL-A in Moderation | No date of birth and no background-check answer | — | Not run | — |
| TC-ADM-20 | BR-18, Table H-5 rule 10 | Correct · invalid | OPP-1 | *Correct* the description to hold `jo@example.org` | Refused like any other save | — | Not run | — |
| TC-ADM-21 | AC-19.1, AC-19.2, AC-19.3 | Attention list · edge | Opportunities posted 10 and 9 days ago with no interest; one with a withdrawn interest only; one with a live interest; paused, filled, expired, deleted ones | Open SC-A04 | The 10-day one and the withdrawn-only one are listed; the 9-day one, the live-interest one and the inactive ones are not | — | Not run | — |
| TC-ADM-22 | AC-19.4, AC-19.5 | Attention list · normal | No unanswered opportunity; then the setting changed to 5 days | Open SC-A04; change the setting; reload | “Every active opportunity has had interest.”; then the list and the organization banner both follow the setting | — | Not run | — |
| TC-ADM-23 | AC-20.1 | Reports · normal | A data set with known counts | Open SC-A05 for a period | Each report shows exactly the measures of FR-20, equal to hand counts | — | Not run | — |
| TC-ADM-24 | AC-20.2, AC-20.3 | Reports · invalid | The same | A period with no records; start after end; end in the future; a six-year period | “No records in this period.”; the others are refused with a message | — | Not run | — |
| TC-ADM-25 | AC-20.4, AC-20.6 | Reports · edge | More connections than spots after edits; a deleted opportunity and a scrubbed PCC Connect | Open the fill report and totals | The fill percentage never exceeds 100%; deleted and scrubbed records stay in the counts | — | Not run | — |
| TC-ADM-26 | AC-20.5 | Reports · failure | The calculation is made to fail | Open SC-A05 | An error and no numbers | — | Not run | — |
| TC-ADM-27 | AC-21.1, AC-21.2 | Export · privacy | Fixtures | Download both CSV files | Exactly the listed columns; no date of birth, age, background-check answer, street address or password hash anywhere | — | Not run | — |
| TC-ADM-28 | AC-21.3 | Export · edge | A PCC Connect whose city is `=HYPERLINK("x")` | Download | The cell reads `'=HYPERLINK("x")` | — | Not run | — |
| TC-ADM-29 | AC-21.4, AC-21.5 | Export · normal | A filter with no match; then with matches | Press *Review export*; *Download CSV* | “No records match.” and no file; then one log entry with the filters and the row count | — | Not run | — |
| TC-ADM-30 | AC-21.6, AC-21.7, AC-21.8 | Export · invalid and failure | ADM-1; VOL-A | Request a column such as `birth_date` by editing the address; make the build fail; VOL-A requests the file | Refused; a failure message and no partial file; 403 | — | Not run | — |
| TC-ADM-31 | AC-31.1 | Users · normal | Fixtures | Search by name and by email; filter by role and status | The right users, with no date of birth | — | Not run | — |
| TC-ADM-32 | AC-31.2, AC-30.5 | Deactivate · normal and permission | VOL-A; ADM-1 | Deactivate and reactivate VOL-A; ADM-1 tries the same on self | Works for VOL-A (data kept, hidden from matching, sign-in blocked, undone by reactivation); refused for self with “You can’t do that to your own account.” | — | Not run | — |
| TC-ADM-33 | AC-31.3 | Invite an administrator · normal | ADM-1 | Invite a new address; open the link; set a password and two-step sign-in | The person becomes an administrator; the link then fails | — | Not run | — |
| TC-ADM-34 | AC-31.4, AC-31.5, AC-31.6 | Change sign-in email · normal and invalid | ORG-A | Request without a note; with a note and a new address; check that the old email still signs in; open the link in the new inbox | Refused without a note; before confirmation the old email works; after it the new one works, sessions end, the old address is told, the log shows the change without either address | — | Not run | — |
| TC-ADM-35 | AC-31.7 | One administrator · edge | One active administrator, then two | Open Home each time | The warning “Only one administrator is active. Add another so you are never locked out.” shows only with one | — | Not run | — |
| TC-ADM-36 | AC-31.8, AC-31.9 | User detail · privacy and log | Every action in SC-A09 done once | Read each page; read the log | No password, two-step secret, date of birth or background-check answer; one log entry per action with ids and roles, and the required note | — | Not run | — |
| TC-ADM-37 | AC-30.6, AC-30.7 | Permanent deletion · invalid | ADM-1; a PCC Connect | Delete with no note; without the tick; ADM-1 deletes self; try to delete ADM-2 | Each refused with its message; an administrator account cannot be deleted | — | Not run | — |
| TC-ADM-38 | AC-32.1, AC-32.2 | Pick-lists · normal and invalid | ADM-1 | Add a skill; add the same name again | The new item is in the forms at once; the duplicate is refused | — | Not run | — |
| TC-ADM-39 | AC-32.4, AC-32.5 | Pick-lists · edge | A list with one active item | Turn the last active item off; edit an item | The last active item cannot be turned off; every change makes a log entry | — | Not run | — |
| TC-ADM-40 | AC-33.1, AC-33.2, AC-33.3 | Activity log · privacy | One of each action of Table H-9 done | Read SC-A12; look for any edit or delete control; scan every entry | Each action has an entry; no way to edit or delete; no entry holds an email address, date of birth or password | — | Not run | — |
| TC-ADM-41 | AC-33.4 | Failed emails · normal | Three failed emails | Open Home and Failed emails | The count on Home equals the list | — | Not run | — |
| TC-ADM-42 | AC-36.1, AC-36.2, AC-36.3, AC-36.4 | Site details · normal and invalid | ADM-1 | Save a valid phone; save an invalid phone and email; open pages | The new number is in the Call PCC bar on every page; invalid values refused; each change logged; no field for weights, thresholds or hours | — | Not run | — |

## Continued in Part 2

The editor limits how large one tab can be, so the document continues in the second tab, **Part 2: Tests, operations, appendices**. Part 2 holds, in this order: the rest of Section K (K.10 to K.16), Section L (Deployment and Maintenance), Section M (Limitations and Future Work), Section N (Traceability), Appendices A to E, the Decision Log, the Change Log, the Final Review Checklist and the Final Consistency Report. The numbers of sections, tables, requirements and tests run on across the two tabs without a break.

# Part 2: Tests, operations, traceability and appendices

This tab continues the specification of the first tab. A tab can hold only a limited number of blocks, so the document is in two tabs that are read in this order: the first tab holds the About section and Sections A to J and K.1 to K.9; this tab holds the rest of Section K (K.10 onward), Sections L to N, the appendices, the decision and change logs, and the final checklist. Table, section and requirement numbers run on across the two tabs without a break.

## K. Testing (continued)

### K.10 Security and privacy (TC-SEC)

These tests prove Section I. The numbers are the ones in Table I-8. A *scan* test is run by a script that reads every page, notice, email, export or source file and reports each hit.

**Table K-10. Security tests.**

| ID | Requirement | Feature · type | Preconditions | Inputs and steps | Expected result | Actual | Result | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-SEC-01 | NFR-03, I.1 | Signed-in pages · permission | A signed-out browser | Request every signed-in address in the route list | Each goes to sign-in and shows no personal data | — | Not run | — |
| TC-SEC-02 | NFR-03, I.1 | Role limits · permission | VOL-A signed in | Open every organization and administrator address | 403 on each; nothing changes | — | Not run | — |
| TC-SEC-03 | NFR-03, I.1 | Role limits · permission | ORG-A signed in | Open every PCC Connect and administrator address | 403 on each; nothing changes | — | Not run | — |
| TC-SEC-04 | BR-02, I.1 | Unapproved organizations · permission | ORG-P, ORG-R and a deactivated organization | Post to the publish address of each by a direct request | Refused; no opportunity is created | — | Not run | — |
| TC-SEC-05 | AC-04.5, AC-02.1 | Own rows · permission | OPP-3 (ORG-B) | ORG-A views, edits, pauses, deletes, copies and opens the PCC Connect review of OPP-3 | 403 each time; OPP-3 unchanged | — | Not run | — |
| TC-SEC-06 | AC-07.1, AC-08.9, AC-25.5 | Own rows · permission | VOL-A and VOL-B with interests, saved items and notices | VOL-A requests VOL-B’s profile, saved list, responses, notices and connection pages | 403 each time | — | Not run | — |
| TC-SEC-07 | I.1 | Guessing ids · privacy | Fixtures with own, other, hidden and deleted items | As VOL-A request ids 1 to 50 of opportunity, interest, connection and notice pages | Own items open; other people’s give 403; hidden, deleted and missing give 404; no data of anyone else | — | Not run | — |
| TC-SEC-08 | NFR-02, BR-13, AC-14.1 | Contact details before a connection · privacy (scan) | Pending interests, no connection | Crawl every page, data file and email both sides can reach, including page source | No last name, email, phone or street address of the other side appears | — | Not run | — |
| TC-SEC-09 | NFR-02, BR-08, AC-14.4 | Contact details after an ending · privacy (scan) | A connection that was then ended | Repeat the crawl for both sides | Zero hits, and the connection page shows no details | — | Not run | — |
| TC-SEC-10 | NFR-02, BR-14, AC-13.4 | Notices and emails · privacy (scan) | Every notice type created | Read every in-app notice and email | Only first name, organization name, title, date, time and a sign-in link; no last name, email, phone, street address, date of birth or score | — | Not run | — |
| TC-SEC-11 | NFR-02, NFR-06, AC-07.6, AC-31.8 | Date of birth and background answer · privacy (scan) | Fixtures with both set | Scan every page for every role, every notice, email, export, report, log entry and the output of the three views | Neither value appears anywhere | — | Not run | — |
| TC-SEC-12 | I.5 | CSRF · permission | The list of every POST address | Send each without a token and with a wrong token; then with the right one | 400 “This form has expired” and no change for the first two; success for the third | — | Not run | — |
| TC-SEC-13 | I.5 | Safe GET · persistence | The list of every GET address | Request each twice; compare a database copy before and after | No change, except the two email links of I.5 | — | Not run | — |
| TC-SEC-14 | AC-22.2, AC-22.8, I.2 | Account enumeration · privacy | VOL-A | Compare sign-in and reset replies for a known and an unknown email: status, body, headers | Same except for fields that differ by design | — | Not run | — |
| TC-SEC-15 | AC-22.3 | Sign-in limit per email · edge | VOL-A and VOL-B | Five wrong tries on VOL-A, then the sixth; one wrong try on VOL-B | VOL-A locked for 15 minutes; VOL-B unaffected | — | Not run | — |
| TC-SEC-16 | I.2 | Sign-in limit per address · edge | One IP address | 40 wrong tries across 40 different emails, then the 41st | The 41st is locked; a different address is not | — | Not run | — |
| TC-SEC-17 | AC-01.9, AC-06.11 | Sign-up limit · edge | One IP address | 10 valid sign-ups (PCC Connect and organization mixed) in an hour, then the 11th; then after 61 minutes | The 11th shows “Too many sign-ups from this connection. Please try again later.”; the next hour works | — | Not run | — |
| TC-SEC-18 | AC-22.5, I.2 | Session cookie · invalid | VOL-A signed in | Change one character of the cookie; use a cookie 12 hours 1 minute old; use a cookie from before a password change | Each is rejected and the person is sent to sign-in | — | Not run | — |
| TC-SEC-19 | I.5 | Cookie flags · edge | `APP_ENV=production` over HTTPS | Sign in; read all `Set-Cookie` headers | `pcc_session` HttpOnly, Secure, SameSite=Lax; `pcc_text` Secure, SameSite=Lax; no other cookie | — | Not run | — |
| TC-SEC-20 | AC-22.7, FR-23, FR-31 | Session version · permission | VOL-A with 2 sessions | Change the password; reset it; deactivate; reset two-step; change the sign-in email (each on a fresh pair of sessions) | The other session(s) stop working each time | — | Not run | — |
| TC-SEC-21 | AC-22.7 | Reset link · invalid | A reset link | Use it twice; use it after 61 minutes; change a character; use a confirmation link as a reset link | Only the first good use works; the rest show the link-problem page | — | Not run | — |
| TC-SEC-22 | AC-22.10, AC-31.3, AC-31.4 | Link lifetimes · edge | Confirmation, invitation and email-change links | Open each just inside and just outside its time (3 days, 1 hour, 3 days); use each twice; request a second email change | In time and once works; outside, second use and the replaced link fail | — | Not run | — |
| TC-SEC-23 | AC-22.9 | Open redirect · invalid | A sign-in page | `next` set to `//example.com`, `https://example.com`, `/\example.com`, `javascript:alert(1)`, `%2f%2fexample.com`, then `/org/opportunities` | The first five are ignored and Home opens; the last works | — | Not run | — |
| TC-SEC-24 | AC-23.1, NFR-03 | Administrator second step · permission | ADM-N past the password step | Request ten administrator addresses by hand; replay the cookie from before the code; post a wrong code | Only the set-up page opens; nothing else until the first good code | — | Not run | — |
| TC-SEC-25 | AC-23.5 | PCC Connect and two-step · permission | VOL-A signed in | Open `/account/mfa` and `/account/mfa/setup` | 404 “not found” | — | Not run | — |
| TC-SEC-26 | AC-23.8, AC-30.7, AC-31.2 | Administrator on self · permission | ADM-1 | Deactivate, reset two-step, change the email of and delete self; delete ADM-2 | Each refused with “You can’t do that to your own account.” or the administrator rule; no change | — | Not run | — |
| TC-SEC-27 | BR-18, AC-02.3, AC-03.5 | Contact-free text · invalid | The five fields (credentials note, availability note, title, description, mission) | Enter every “Refused” row of Table I-6 in each field | Each refused with the message naming the kinds found; the form is kept | — | Not run | — |
| TC-SEC-28 | BR-18 | Contact-free text · normal | The same fields | Enter every “Allowed” row of Table I-6 in each field | All accepted and shown back unchanged | — | Not run | — |
| TC-SEC-29 | BR-18, Table H-5 rule 10 | Contact-free text · edge | The same fields; ADM-1 | Try full-width digits, a zero-width space inside an email, `(AT)` and `(DOT)`; try the edit, copy and administrator *Correct* paths | Refused in every path | — | Not run | — |
| TC-SEC-30 | I.5 | Script injection · invalid | Every free-text and name field | Save `<script>alert(1)</script>` and `"><img src=x onerror=alert(1)>`; view every page, notice, email and CSV where it appears | Shown as plain text; no script runs; the page source shows escaped characters | — | Not run | — |
| TC-SEC-31 | I.5 | SQL injection · invalid | Every search box, filter, sort value and sign-in field | Enter `' OR 1=1 --` and `"; DROP TABLE users;--`; use an unknown sort name | No error, no extra rows, all tables intact; an unknown sort name gives the default order | — | Not run | — |
| TC-SEC-32 | I.5 Table I-7 | Headers · edge (scan) | Twenty addresses: pages, logo, CSV, backup, 404, 500 | Read the headers and the HTML | Every header of Table I-7 is present; the CSP has no `unsafe-inline`; no page has an inline script or a `style=` attribute | — | Not run | — |
| TC-SEC-33 | AC-01.7, I.5 | Logo upload · invalid | ORG-A | Upload: an `.exe` renamed `.png`; an SVG; a GIF; a 1.2 MB PNG; a PNG of 30,000 × 30,000 pixels; a JPEG with GPS data; a file named `../x.png` | Refused or stored safely; a good file gets a random 32-character name, no GPS data and a size within 400 × 400, is outside the static folder and is served with `nosniff` to signed-in people only | — | Not run | — |
| TC-SEC-34 | AC-39.5, I.5 | Error page · failure | A test route that raises an error | Open it | The standard 500 page with no traceback, file path, query or version; the server log has no personal data | — | Not run | — |
| TC-SEC-35 | AC-33.3, AC-30.8, I.6 | Activity log · privacy (scan) | One of each action of Table H-9 done | Scan every entry’s target and detail; call `audit()` with an email-looking detail in test and production modes | No name, email, phone, date of birth, password or token; test mode raises an error; production stores the replacement text | — | Not run | — |
| TC-SEC-36 | AC-35.2, AC-35.4, AC-35.6 | Backup download · permission | ADM-1; a backup file | Wrong password; six wrong checks in 15 minutes; the right password; VOL-A requests; request the file address with no session | Wrong gives no file and no log entry; the limit holds; the right one downloads and logs; the others get 403 or sign-in | — | Not run | — |
| TC-SEC-37 | NFR-03, I.5 | Production start · failure | `APP_ENV=production` | Start with: no `SECRET_KEY`; the shipped default; 20 characters; `PUBLIC_BASE_URL` starting `http://`; then a good setting | The first four refuse to start with a clear message; the good one starts | — | Not run | — |
| TC-SEC-38 | NFR-12, AC-30.1 | Deletion · privacy | A PCC Connect and an organization with full data | Delete both; run the scrub checker over the columns of Table H-10; search a dump of the database for the old names, emails, phone numbers, ZIP codes and dates of birth | No hit; the rows that must remain are present | — | Not run | — |
| TC-SEC-39 | NFR-06, AC-06.1 | Under 18 · invalid | A visitor | Sign up as 17 years 11 months; post the form by hand with the age changed to 18 after the check; try a date in the future | Refused each time; no row in `users` or `PCC Connect_profiles`; the date is in no log | — | Not run | — |
| TC-SEC-40 | AC-11.8, R2, R3 | Views and releases · privacy (scan) | The database and source code | List the columns of the three views; search the code for reads of the views and for `SELECT` of email, phone or last name of another person | No forbidden columns; only `match_data.py` and the review-list loader read the views; only `contact_for` reads another person’s contact details | — | Not run | — |
| TC-SEC-41 | I.5 | Unsafe code patterns · invalid (scan) | The source code | Search for SQL built by string joining or formatting, safe-marking or `Markup` on typed text, `innerHTML`, `eval`, `exec` and `debug=True` | None found | — | Not run | — |
| TC-SEC-42 | I.5 | Libraries · edge | `requirements.txt` | Check that versions are pinned; run `pip-audit`; check the README and Change Log for each added library | Pinned; no known serious flaw (or each one is written down with a plan); `segno` is explained | — | Not run | — |
| TC-SEC-43 | I.2 | Forwarded address · edge | A test proxy | With `TRUST_PROXY=0` send changing `X-Forwarded-For` values and 6 wrong sign-ins; then with `TRUST_PROXY=1` | At 0 the header is ignored and the limit still holds; at 1 the first forwarded address is the one counted | — | Not run | — |
| TC-SEC-44 | I.5 | Website link · invalid | ORG-A | Save the website as `javascript:alert(1)`, `data:text/html,x`, `ftp://x` and `https://example.org` | The first three refused; the last saved and shown only after a connection, as a link with `rel="noopener noreferrer nofollow"` | — | Not run | — |
| TC-SEC-45 | I.5 | Email header injection · invalid | A PCC Connect first name and an organization name with a line break and `Bcc: x@y.z` | Cause emails that carry the names | The headers hold no added line; the subject is one line | — | Not run | — |
| TC-SEC-46 | AC-21.2, AC-21.3, AC-21.6 | CSV safety · invalid | Fixture cells starting with `=`, `+`, `-`, `@`, a tab and a carriage return | Download both exports; ask for another column by editing the address | Dangerous cells are made safe with a leading apostrophe; the extra column is refused | — | Not run | — |

### K.11 Performance, cost, maintenance and devices (TC-NFR)

These tests prove Section J. The timing tests run `scripts/timing.py` on a database made by `flask seed-demo --size full` (Table J-2) and write the median and the 95th percentile in the Actual column. A target that is missed but inside the limit is written down and does not fail the test; a missed limit fails it (J.4).

**Table K-11. Non-functional tests.**

| ID | Requirement | Feature · type | Preconditions | Inputs and steps | Expected result | Actual | Result | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-NFR-01 | NFR-01, AC-06.8 | Registration trial · usability (manual) | A running copy; five people who have not seen the site; a stopwatch | Each person opens the landing page and finishes the six sign-up steps and the email confirmation, then reaches Discover | All five reach a usable profile in 10 minutes or less; the slowest time and any step where someone stopped are written down | — | Not run | — |
| TC-NFR-02 | NFR-04, Table J-3 | Ordinary pages · performance | Full demo data | Request each page of the three roles and post each form 20 times | The 95th percentile is 1.5 seconds or less and no request takes more than 10 seconds | — | Not run | — |
| TC-NFR-03 | NFR-04, E.1 | Matching one PCC Connect · performance | Full demo data (500 open opportunities) | Match one PCC Connect against every open opportunity 20 times | Median 2 seconds or less; none above 10 seconds | — | Not run | — |
| TC-NFR-04 | NFR-04, FR-12 | Review list · performance | One opportunity and 2,000 PCC Connects | Open the PCC Connect review (SC-O03) 20 times | Median 3 seconds or less; none above 10 seconds; the order is the same each time | — | Not run | — |
| TC-NFR-05 | NFR-04, AC-08.8 | Ranked list · performance | VOL-A and 500 active opportunities | Open Discover and the page for the first and the last card 20 times | Median 3 seconds or less; none above 10 seconds | — | Not run | — |
| TC-NFR-06 | NFR-04, G.5 | Twenty people at once · performance | Full demo data; a script that signs in 20 test users (15 PCC Connects, 4 organizations, 1 administrator) | For 5 minutes each user repeats a mix of pages, a post, an interest and an accept; two organizations accept for the last spot at the same moment | No request takes more than 10 seconds; no error page; no “database is locked” text; exactly one of the two accepts wins (AC-12.5) | — | Not run | — |
| TC-NFR-07 | NFR-04, Table J-3 | Interest, reports, export, backup, status · performance | Full demo data | Time express interest, accept, withdraw, sign-in, the Reports page, both CSV exports (2,000 rows), the start of a backup download and the status card, 20 times each | Each is within its target of Table J-3 and always within 10 seconds | — | Not run | — |
| TC-NFR-08 | NFR-03, I.5 | HTTPS · security (manual) | The Stage 1 and the Stage 2 host | Open the site with `http://`; read the certificate; check the TLS version with an outside checker | The plain address goes to `https://`; the certificate is valid for the site name; TLS 1.2 or later only | — | Not run | — |
| TC-NFR-09 | NFR-05, Table L-2 | Cost · usability (manual) | The finished build and Table L-2 | Read every page for a price, fee or donation prompt; add up the yearly cost of Table L-2 from the host and email invoices (or quotes) | No price, fee or donation prompt on any page; Stage 1 costs $0; the Stage 2 yearly estimate is $300 or less | — | Not run | — |
| TC-NFR-10 | NFR-07 | Everyday jobs on web pages · usability (manual) | A PCC staff member or a classmate who has not seen the code; ADM-1 | Using only the website, they approve ORG-P, remove and restore an opportunity, change the weights, add a pick-list item, change the PCC phone number, invite an administrator, download a backup and read the status card | All eight jobs are done with no command, no file edit and no help beyond the page text; time and any question asked are written down | — | Not run | — |
| TC-NFR-11 | NFR-07, Table L-3 | Commands from the README · usability (manual) | A computer with Python and the zip of the project; a person who has not seen the code | Following only the README, set up a working copy, then run every command of Table L-3 using its example | The working copy runs in 60 minutes or less; every example works as written; the README lists no more than 12 commands | — | Not run | — |
| TC-NFR-12 | NFR-08, AC-35.3 | Restore from a backup · persistence (manual) | A backup file made by the `backup` command from the full demo data | On a clean computer run `flask restore-backup` with the file, start the site and sign in; compare the row count of every table with the count taken just before the backup | Done in 30 minutes or less; every table has the same count; VOL-A signs in and sees the same profile and logo | — | Not run | — |
| TC-NFR-13 | NFR-10 | Browsers and phones · usability (manual) | The browsers and phones of NFR-10 | On each, do five journeys: PCC Connect sign-up, Discover and express interest, organization sign-up and posting, accepting a PCC Connect, administrator approval | Each journey finishes on each browser and phone with no layout break and no sideways scrolling, and also with the network slowed to about 1.6 megabits a second down, 0.75 megabits up and a 150 millisecond delay (the browser’s developer tools can set this), with the content of every page in view within 5 seconds and every form usable; any difference is written down | — | Not run | — |
| TC-NFR-14 | NFR-07, K.2 | One-command tests · normal | A fresh copy of the finished project | Run `python -m pytest` | All automated tests pass, including the 96 tests that slice 1 has; the count passed is written down; none is skipped without a reason | — | Not run | — |
| TC-NFR-15 | NFR-07, Table L-4 | Hand-off package · usability (manual) | The finished project and every item of Table L-4; a first-time PCC Connect, a first-time organization representative and a PCC staff member who have not seen the site | Open each item of Table L-4. Give the User guide to the PCC Connect and to the representative and ask each to sign up using only the guide; the PCC Connect then expresses interest in one opportunity. Give the staff member the Administrator’s guide and ask for one of the eight everyday jobs | Every item of Table L-4 exists and opens, and the account list holds no passwords; the PCC Connect and the representative finish sign-up from the User guide alone, and the PCC Connect expresses interest, with no spoken help; the staff member finds the steps of the job in the Administrator’s guide; every question asked is written down | — | Not run | — |

### K.12 Deleting, keeping and saved data (TC-DATA)

These tests prove Table H-10 (deletion), Table H-11 (retention), the migrations of Table H-6 and the rules of Table H-5. A *scrub check* is the script of TC-SEC-38 that looks for every erased field.

**Table K-12. Data tests.**

| ID | Requirement | Feature · type | Preconditions | Inputs and steps | Expected result | Actual | Result | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-DATA-01 | AC-30.1, AC-30.2 | PCC Connect deletes the account · persistence | VOL-A with a saved item, a pending interest and a confirmed connection; the Reports page total noted | VOL-A deletes the account with the right password and confirms | The scrub check finds no erased field (Table H-10); the interest and connection rows remain; the Reports totals are unchanged | — | Not run | — |
| TC-DATA-02 | AC-30.3 | After deletion · permission | TC-DATA-01 done | Sign in with the old email and password; then register again with the same email | Sign-in is refused with the standard message; registration works and makes a new account with no old history | — | Not run | — |
| TC-DATA-03 | AC-30.4, FR-30 | The other side is told without names · privacy | TC-DATA-01 done; ORG-A had the pending interest and ORG-B the connection | Read the Review PCC Connects list, the Connections page and the notices of both organizations | “Former PCC Connect” with no details; the pending interest shows as withdrawn; the connection shows as ended; N6 is in each notice list with no name | — | Not run | — |
| TC-DATA-04 | AC-30.9, Table H-10 | Administrator completes an organization’s deletion · persistence | ORG-A with OPP-1 and OPP-2, a pending interest, a confirmed connection and a logo; a deletion request | ADM-1 completes the deletion with a note | One transaction: the organization is “Former organization” with the fields of Table H-10 emptied; the logo file is gone from disk; all its opportunities are hidden and keep their counts; connections end; N5 goes to each PCC Connect involved; the log holds ids, roles and the note only | — | Not run | — |
| TC-DATA-05 | Table D-4, FR-04 | One opportunity deleted · persistence | OPP-1 with a saved row and a confirmed connection | ORG-A deletes OPP-1 | Only OPP-1 is marked deleted; its connection ends; the saved rows are removed; N5 is sent; OPP-2 is unchanged | — | Not run | — |
| TC-DATA-06 | G.5, AC-12.6 | All or nothing · failure | A test hook that makes the last step of a deletion fail | Delete VOL-A with the hook on | Nothing changed in any table; no email or notice was sent; the person sees the standard failure message | — | Not run | — |
| TC-DATA-07 | AC-38.1 | Old notices · edge | One notice 366 days old and one 364 days old | Run `flask purge-old` | The 366-day notice is gone and the 364-day notice stays | — | Not run | — |
| TC-DATA-08 | AC-38.2 | Old log entries · edge | One log entry 3 years and 1 day old and one 3 years less 1 day old | Run `flask purge-old` | The older entry is gone and the newer stays | — | Not run | — |
| TC-DATA-09 | AC-37.1, FR-38 | Other old records, and what is never removed · edge | Attempt rows from 25 hours and 23 hours ago; an invitation that expired 25 hours ago and one that expired 23 hours ago; a deleted PCC Connect, a deleted opportunity, an interest and a connection | Run `flask purge-old` twice; count rows before and after | The old attempt row and the invitation expired for more than a day are removed and the others stay; the counts of people, opportunities, interests and connections are the same; the second run changes nothing | — | Not run | — |
| TC-DATA-10 | AC-38.3 | Inactive PCC Connects · edge | One PCC Connect last signed in 25 months ago and one 23 months ago | Open Users with the inactive filter | Only the 25-month PCC Connect is listed; nothing is deleted or deactivated by itself | — | Not run | — |
| TC-DATA-11 | AC-38.4, NFR-12 | The privacy notice matches the periods · normal | Appendix D and Table H-11 | Compare every period in the privacy page (12 months, 3 years, 1 day, 14 backups, 3 months) with Table H-11 and the settings | Each period named in the page is the one the code uses, and none the code uses is missing | — | Not run | — |
| TC-DATA-12 | H.8, Table H-6 | Migrations on a new database · normal | An empty folder | Run `flask init-db`; read `PRAGMA user_version`; run `flask init-db` again | Version 3 after the first run; the second run changes nothing; every table of Section H exists; `PRAGMA foreign_key_check` and `PRAGMA integrity_check` report nothing wrong | — | Not run | — |
| TC-DATA-13 | H.8 | Migrations on a slice-1 database · persistence | A database made by slice 1 (version 1) with accounts, a logo and 20 audit rows | Run `flask init-db` | The database moves to version 3; every old row, password, logo name and audit row is unchanged; the new columns hold their defaults | — | Not run | — |
| TC-DATA-14 | Table H-5, H.7 | Rules the database holds · invalid | A test database | Insert by hand: a second interest for the same PCC Connect and opportunity; a second connection for one interest; a minimum age of 17; a score of 1001; a second pending email for one address; a second pending or approved organization with the same name key and ZIP; a repeated `submit_key` | The database refuses each one | — | Not run | — |
| TC-DATA-15 | Table H-5 rules 1 to 3, 6, 7 | Rules the code holds · invalid | The Matching weights page, a pick-list, an opportunity form | Save weights that add up to 99; turn off the last item of a list; accept past the last spot; save a ZIP that is not loaded; add a 21st skill | Each is refused with its message and nothing is saved | — | Not run | — |
| TC-DATA-16 | NFR-08, G.5 | Data stays after a restart · persistence | A running site with VOL-A, OPP-1, an interest, a logo and settings changed | Stop the process and start it again; sign in as each role | Every value is still there; the settings keep their changes; the logo shows | — | Not run | — |
| TC-DATA-17 | G.5 | Times · edge | An opportunity at 9:00 am Eastern on a date before and one after the November clock change | Read the stored values and the pages | The start is stored as Eastern local text with no offset and shows as 9:00 am on both dates; timestamps are stored in UTC | — | Not run | — |

### K.13 Commands, jobs, backups and status (TC-OPS)

These tests prove FR-34 to FR-37, Table D-1 and Table L-3. They run with the clock set by the test, `MAIL_MODE=fake` and `BACKUP_DIR` in a temporary folder.

**Table K-13. Operations tests.**

| ID | Requirement | Feature · type | Preconditions | Inputs and steps | Expected result | Actual | Result | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-OPS-01 | AC-37.1, NFR-07 | Every command exists · normal | A fresh copy | Run `flask --help`; then run each command of Table L-3 with the example given for it | Exactly the eleven commands of Table L-3 are listed; each example works and does what its row says | — | Not run | — |
| TC-OPS-02 | AC-37.2 | Job records · persistence | An empty `job_runs` table | Run `send-reminders`, `retry-emails`, `backup` and `purge-old` once each | Four rows, one per command, each *ok* with a start time, a finish time and a one-line detail | — | Not run | — |
| TC-OPS-03 | AC-37.3, AC-15.2, AC-29.1, UC-SYS-01 A1 | Reminders twice in a day · edge | A confirmed connection with an occurrence tomorrow; an active opportunity ending in 3 days; the clock at 9:00 am Eastern | Run `send-reminders` twice | One N7 for each of the two people and one N9 for the organization; the second run creates nothing and records *ok* | — | Not run | — |
| TC-OPS-04 | UC-SYS-01 A2, A3, FR-04 | Reminder hour and expiry · edge | An opportunity whose end date was yesterday; the clock at 7:59 am, then 8:00 am, then (after a pretend outage) 2:00 pm | Run `send-reminders` at each time | At 7:59 nothing happens and the detail reads “Nothing due.”; at 8:00 the opportunity becomes *expired* and the reminders are created; at 2:00 pm after an outage the same work is done once | — | Not run | — |
| TC-OPS-05 | UC-SYS-01, G.6 | Retrying emails · failure | The fake mailer set to fail; 3 notices with a failed email; one email *pending* for 11 minutes and one for 5 minutes | Run `retry-emails` 3 times | The attempts rise 1, 2, 3; after the third failure the email stays *failed* and shows in Failed emails; the 11-minute pending one is sent and the 5-minute one is not | — | Not run | — |
| TC-OPS-06 | UC-SYS-01 A6, FR-33 | Email service down · failure | The fake mailer set to fail for all | Cause N1 and N4 (a new interest and an acceptance) | The in-app notices exist at once; the emails are *failed*; the failed-email count on Home goes up by the same number | — | Not run | — |
| TC-OPS-07 | AC-37.4 | Loading ZIP codes · edge | The six-row fixture file | Run `flask load-zips` with the file twice; then with a file that has a bad row | One row per ZIP after both good runs; the bad file stops with a message that names the line and changes nothing | — | Not run | — |
| TC-OPS-08 | AC-37.5 | Demo data in production · failure | `APP_ENV=production` and a database with VOL-A | Run `flask seed-demo` and `flask seed-demo --size full` | Both stop with an error and a non-zero code; the database is unchanged | — | Not run | — |
| TC-OPS-09 | AC-37.6 | A failing command · failure | `BACKUP_DIR` set to a folder that cannot be written | Run `flask backup` and read the exit code | A non-zero exit code; a message that says what to check; the `job_runs` row is *failed* with the same detail | — | Not run | — |
| TC-OPS-10 | UC-SYS-01 A4 | Two runs at once · edge | A `send-reminders` row *running* for 5 minutes; then another *running* for 61 minutes | Start `send-reminders` in each case | With the 5-minute row: “Another run is in progress.”, exit code 0, nothing changed. With the 61-minute row: that row becomes *failed* with “Did not finish” and the new run goes ahead | — | Not run | — |
| TC-OPS-11 | AC-34.1, NFR-09 | Status with everything fine · normal | `SCHEDULED_JOBS_ENABLED=1`; every job run in the last hour; ZIP codes loaded; no failed emails | ADM-1 opens the administrator Home | The status card shows the last backup, each job’s last run, failed emails, disk use and ZIP count, with no red item | — | Not run | — |
| TC-OPS-12 | AC-34.2, NFR-09 | Late jobs · edge | The setting above; last backup 27 hours ago; `retry-emails` 4 hours ago; `purge-old` 9 days ago; `send-reminders` 25 hours ago | Open Home; then set `SCHEDULED_JOBS_ENABLED=0` and open it again | With 1: the backup, `retry-emails` and `purge-old` lines are red and `send-reminders` is not (26 hours); with 0: no late (red) job line | — | Not run | — |
| TC-OPS-13 | AC-34.3, AC-33.4 | Failed-email figure · normal | Four failed emails | Compare the card, the Home count and the Failed emails list | The same number, 4, in all three | — | Not run | — |
| TC-OPS-14 | AC-34.4 | No ZIP codes · failure | An empty `zip_centroids` table | Open Home | A red warning that says to run `load-zips`, with the command as written in the README | — | Not run | — |
| TC-OPS-15 | AC-34.5 | Demo mail mode · normal | `MAIL_MODE=outbox` | Open Home | The card says emails are saved to the demo outbox and are not delivered | — | Not run | — |
| TC-OPS-16 | NFR-09 | Status card speed · performance | Full demo data and 300 backup files | Open Home 20 times | Built in 2 seconds or less each time | — | Not run | — |
| TC-OPS-17 | AC-35.1 | The backups page · normal | Three backup files | ADM-1 opens the Backups page | Each file is listed with its date and size, newest first | — | Not run | — |
| TC-OPS-18 | AC-35.3, NFR-08 | A downloaded backup restores · persistence | A backup downloaded with the right password | Restore it into a clean copy with `flask restore-backup`; start the site | The site starts; the counts of every table and the logo files match the source; `PRAGMA integrity_check` says ok | — | Not run | — |
| TC-OPS-19 | AC-35.5, Table D-1 | Which backups are kept · edge | 40 daily backup files for the last 40 days and one for the first of each of the last 5 months | Run `flask backup` | The folder holds the new file, the 13 newest before it (14 in all) and the first backup of each of the 3 most recent months, and no others | — | Not run | — |
| TC-OPS-20 | NFR-08 | A backup taken while people work · persistence | The twenty-user script of TC-NFR-06 running | Run `flask backup` during the script, then restore it | `integrity_check` says ok; no half-written interest or connection (rule 4 of Table H-5 holds); the logo folder is complete | — | Not run | — |
| TC-OPS-21 | FR-37, FR-23, L.3 | Account commands · normal | A fresh database; ADM-1 with two-step on | Run `flask create-admin` with a weak password, then a good one; run `flask reset-mfa` for ADM-1 and for an unknown email; run `flask set-setting` with a known key, an unknown key and a bad value | The weak password is refused; the good one makes an administrator who must set up two-step sign-in; `reset-mfa` clears the secret and ends the sessions, and for an unknown email says so and changes nothing; `set-setting` saves only a known key with a valid value; each action is in the log with ids only | — | Not run | — |
| TC-OPS-22 | NFR-08 | Availability · performance (manual) | The live site for one calendar month | A free monitoring service asks `/healthz` every 5 minutes; announced work is listed | At least 99% of the checks outside announced work get status 200 and the word “ok”; the figure and the list of outages are written down | — | Not run | — |

### K.14 Interface rules, wording and access (TC-UI)

These tests prove Table F-3. TC-UI-01 to TC-UI-16 are the rules UI-01 to UI-16 in the same order. Unless a row says otherwise, “every screen” means the 45 screens of Table F-5 in their signed-in state, with the fixtures of Table K-2 and the 1.5× text size as well as 1×.

**Table K-14. Interface tests.**

| ID | Requirement | Feature · type | Preconditions | Inputs and steps | Expected result | Actual | Result | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-UI-01 | UI-01, NFR-10 | Contrast · usability (scan) | Every screen | Run the contrast check; compare the colour tokens of Table F-1 with the limits | Text 4.5 : 1 (3 : 1 at 24 px and larger); buttons, input borders and focus ring 3 : 1; no failure | — | Not run | — |
| TC-UI-02 | UI-02 | Keyboard · usability (manual) | The five journeys of TC-UI-18 | Do each using only Tab, Shift+Tab, Enter, Space and the arrow keys | Every action can be done; the order follows the page; nothing traps focus; the focus ring is always visible | — | Not run | — |
| TC-UI-03 | UI-03 | Touch targets · usability | A 360 px wide screen | Measure every button, list link, tab, checkbox and radio button | Each is at least 44 × 44 px with 8 px between neighbours | — | Not run | — |
| TC-UI-04 | UI-04 | Text size and zoom · edge | Screens at 320 px and 1280 px | Choose each A A A size; zoom the browser to 200%; use the largest text at 320 px | Text grows 1×, 1.25×, 1.5× and stays that size on the next page; nothing is cut off or overlaps; the page does not scroll sideways | — | Not run | — |
| TC-UI-05 | UI-05 | Labels · usability (scan) | Every form | Scan for fields without a joined visible label, groups without a fieldset and legend, a placeholder used as a label, and a missing “(required)” or “(optional)” | None found | — | Not run | — |
| TC-UI-06 | UI-06 | Error messages · invalid | One failing post for every form | Submit with an error | The “There is a problem” summary with a link to each field; focus moves to it; each field shows its own message with a mark and words; the fields are marked invalid and joined to their messages; typed text is kept except passwords | — | Not run | — |
| TC-UI-07 | UI-07 | Meaning in words · usability | Screens with chips, badges, labels, scores and bars | View with colour removed (greyscale) | Every status, fit label, score and bar can still be understood from its words and numbers | — | Not run | — |
| TC-UI-08 | UI-08 | Page structure · usability (scan) | Every screen | Scan the headings, landmarks, skip link, page title and tables | One `h1`; headings in order; header, named navigation, main and footer; a skip link; a title written “{Page} – {product name}” that differs on each page; tables have header cells and a caption | — | Not run | — |
| TC-UI-09 | UI-09 | Language and reading level · usability | Every screen and Appendix C | Check `lang`; read the text; check the date, time and mile formats; run a reading-level check on the text of the five journeys | `lang="en"`; dates “November 21”, times “9:00 am”, miles with one decimal; the text averages about eighth grade or easier | — | Not run | — |
| TC-UI-10 | UI-10 | No surprises · usability | Every screen | Look for pop-up boxes, automatic refresh and moving content; turn on “reduce motion”; let a session pass 12 hours | None found; animation stops with “reduce motion”; the session ends only after 12 hours and sign-in returns to the page | — | Not run | — |
| TC-UI-11 | UI-11 | Forms on phones · usability (manual) | A phone | Open the forms that ask for email, ZIP, phone, date of birth and password; paste into each field | The right keyboard and autofill hint appear; text is at least 18 px and the page does not zoom; pasting works | — | Not run | — |
| TC-UI-12 | UI-12 | Phone layout · usability (manual) | A phone, portrait and landscape | Open every screen; tap the Call PCC number; scroll to the bottom | No sideways scrolling at 320 px; the number dials; the tab bar never covers a button | — | Not run | — |
| TC-UI-13 | UI-13 | Screen readers · usability (manual) | VoiceOver or NVDA | Sign up, use Discover and review PCC Connects | Messages are announced; the logo is read as “{organization name} logo”; initials are skipped; the counter reads “Opportunity 1 of 6”; the text-size buttons say what they do and which is current | — | Not run | — |
| TC-UI-14 | UI-14, FR-39 | A way without the screen · usability | Every page | Look for the Call PCC bar; read the sign-up help text | The bar and the current number are on every page; the text offers help at the PCC phone number; no page offers a separate phone sign-up | — | Not run | — |
| TC-UI-15 | UI-15 | Scripts turned off · failure | The browser with scripts off | Do the five journeys of TC-UI-18 | Every form submits and every page can be read | — | Not run | — |
| TC-UI-16 | UI-16 | Accessibility scan · usability (scan) | Every screen at 320 px and 1280 px | Run an automated accessibility scan | No serious or critical problem on any screen | — | Not run | — |
| TC-UI-17 | NFR-11, BR-17 | Wording · usability (scan) | Every template, notice, email, help text and error message; Appendix C | Scan for each word in the “never use” column; read for wording or pictures that suggest dating or social media; check the straight and curly quote rule | No forbidden word; no such wording or effect; names appear as stored | — | Not run | — |
| TC-UI-18 | NFR-10, UI-02, UI-13 | The five journeys · usability (manual) | A keyboard and a screen reader; fixtures of Table K-2 | PCC Connect sign-up; Discover and express interest; organization sign-up and posting; reviewing and accepting a PCC Connect; administrator approval | Each journey is finished with the keyboard alone and with the screen reader; any step that fails is written down with the screen | — | Not run | — |

### K.15 Coverage and sign-off

**Table K-15. Number of tests in each area.**

| Area | Main table | Added in K.16 | Total | Table |
| --- | --- | --- | --- | --- |
| TC-ACC | 24 | 1 | 25 | K-3, K-16 |
| TC-ORG | 40 | 3 | 43 | K-4, K-16 |
| TC-VOL | 29 | 1 | 30 | K-5, K-16 |
| TC-MAT | 24 | 1 | 25 | K-6, K-16 |
| TC-CON | 18 | 0 | 18 | K-7 |
| TC-NOT | 18 | 0 | 18 | K-8 |
| TC-ADM | 42 | 1 | 43 | K-9, K-16 |
| TC-SEC | 46 | 0 | 46 | K-10 |
| TC-NFR | 15 | 0 | 15 | K-11 |
| TC-DATA | 17 | 0 | 17 | K-12 |
| TC-OPS | 22 | 0 | 22 | K-13 |
| TC-UI | 18 | 0 | 18 | K-14 |
| Total | 313 | 7 | 320 | — |

- **Every requirement has a test.** `scripts/check_coverage.py` reads the Requirement column of every table K-3 to K-14 and K-16, and the rows of Section N. It reports any FR, NFR or BR number, any acceptance criterion (AC), and any interface rule (UI) that no test names. The report must be empty before hand-off, and it is saved as `docs/evidence/coverage.txt`.
- **Every test has a name in code.** Each automated test is a function named after its row (K.2). The same script reports a row with no function when the row says *automated*, and a function with no row.
- **Counts.** The counts in Table K-15 are checked by the same script against the tables, so a test added later changes the table and not only the text.
- **Sign-off.** Release 1 is ready for Nichole when (1) every test is *Pass*, or *Blocked* with a reason that Dr. Drake and Nichole accepted, (2) no *Fail* is open, (3) the Actual and Evidence columns are filled for every test that was run, and (4) the manual trials TC-NFR-01, TC-NFR-10, TC-NFR-11, TC-NFR-12, TC-NFR-13, TC-UI-13 and TC-UI-18 were done by the people the row names. Nothing in this draft has been run.
- **A defect.** A *Fail* is written as a defect with the test number, the steps, what was seen and what was expected. It is fixed, the test is run again, and the first result is kept in the Change Log (K.1, rule 3).

### K.16 Tests added by the coverage check

When the coverage check of K.15 was first run on the tables above (with the authoring script, because \`scripts/check\_coverage.py\` is not built yet), it found one acceptance criterion and six business rules that no test named. The seven tests below close those gaps. They continue the numbers of their areas (the last number of each area in Tables K-3 to K-9 comes just before) and are counted in Table K-15.

**Table K-16. Added tests.**

| ID | Requirement | Feature · type | Preconditions | Inputs and steps | Expected result | Actual | Result | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TC-ACC-25 | BR-01 | Required fields · invalid | Every form that has required fields (both sign-ups, both profile edits, the opportunity form); ADM-1 | Submit each form with each required field empty, one at a time; then look in the pick-list and site-details pages for any way to change which fields are required | Each empty field is refused with its message next to the field (UI-06) and nothing is saved; no page lets an administrator change which fields are required | — | Not run | — |
| TC-ORG-41 | AC-28.3 | Copy another organization’s opportunity · permission | OPP-3 (ORG-B); ORG-A signed in | ORG-A asks for “Copy as new” of OPP-3 by typing its address | 403 “You don’t have access to that page.”; no new opportunity exists; OPP-3 is unchanged | — | Not run | — |
| TC-ORG-42 | BR-12, FR-01 | One login per organization · normal | ORG-A; ADM-1 | Look through every organization screen for a way to add, invite or share a login; sign up again with ORG-A’s name and ZIP and a new email; ADM-1 changes ORG-A’s sign-in email (UC-ADM-10) | No such control exists; the second sign-up is refused as a duplicate; after the change only the new email signs in and the organization still has exactly one login | — | Not run | — |
| TC-ORG-43 | BR-15, FR-08 | PCC does not screen anyone · usability | The Terms page; an organization card in Discover; step 5 of PCC Connect sign-up | Read the Terms page, the organization card and the background-check question | The Terms say each organization screens and supervises its own PCC Connects and PCC does not; the card says “Approved by PCC — a basic approval, not an endorsement”; the question asks only whether the PCC Connect is willing; no page says that PCC runs or checks a background check; the Terms also say the site is only for PCC Connect opportunities and not for selling, advertising, donations or paid recruiting | — | Not run | — |
| TC-VOL-30 | BR-10, FR-09 | Saved is not interest · privacy | VOL-A and OPP-1 (ORG-A) | VOL-A saves OPP-1, then removes it; ORG-A opens its notices, SC-O03 and Connections; ADM-1 reads the Reports page before and after | No interest, no connection and no notice is made; ORG-A is not told; the report totals do not change | — | Not run | — |
| TC-MAT-25 | BR-04, BR-05, BR-06, FR-11 | Matching rules in plain words · matching | The golden world (E.8) | (a) Find a pair whose gate cannot be decided; (b) find an eligible opportunity without a calculable score; (c) take a required skill the PCC Connect has not ticked, and a nice-to-have one the PCC Connect has not ticked | (a) The pair is hidden and the PCC Connect is asked to finish the profile; (b) it is listed as “Score unavailable” after the ranked ones, not dropped; (c) the missing required skill excludes the pair and the missing nice-to-have only lowers the score | — | Not run | — |
| TC-ADM-43 | AC-20.7, FR-20 | Reports are for administrators only · permission | VOL-A and ORG-A | Each asks for the Reports page and its data by address | 403 each time; no figures are shown | — | Not run | — |

## L. Deployment and Maintenance

This section says how the finished site gets onto the internet, what it costs, and who looks after it. The client has no IT staff and a small budget (B.3), and the team cannot pay for hosting before the app runs, so there are two stages (B.5). Everything the application does is the same in both stages; only the host, the email service and the way the scheduled commands start differ.

### L.1 The two stages and the yearly cost

**Table L-1. Steps of each stage.** The owner is the person who does the step.

| Step | Stage | Owner | What is done | Done when |
| --- | --- | --- | --- | --- |
| 1 | 1 | Team with Codex | Build on a laptop in the order of Table G-5. Run `python -m pytest` after each step | All automated tests pass |
| 2 | 1 | Team | Keep the code in the team’s private GitHub repository. Never put `.env`, the database, backups or logos in it | The repository has a `.gitignore` for them |
| 3 | 1 | Team | Make a free PythonAnywhere account. Clone the repository, make a virtual environment, install `requirements.txt`, write the `.env` file (Table G-4) with `APP_ENV=production`, a new `SECRET_KEY`, `MAIL_MODE=outbox` and `SCHEDULED_JOBS_ENABLED=0`, point the web app at the WSGI file, run `flask init-db`, `flask load-zips`, `flask create-admin` and `flask seed-demo --size small`, and press Reload | The sign-in page opens at the free host’s `https://` address; `/healthz` says ok |
| 4 | 1 | Team | Before each demo run `flask send-reminders`, `flask retry-emails` and `flask backup` by hand; the free plan has no scheduler we rely on (UC-SYS-01 A8) | The status card shows the runs |
| 5 | 1 | Team | Renew the free web app when the host asks (about monthly). A demo site that lapses is brought back by pressing Reload and renewing | The site opens |
| 6 | 2 | PCC board, Site Manager | Decide who is the Site Manager and the technical helper (AS-6). Choose the product name and the public phone number and email | Names written in the handoff record (L.6) |
| 7 | 2 | PCC | Make the paid accounts in PCC’s name: the host (PythonAnywhere Developer plan), the domain name and the email service (Brevo, free plan). Keep the sign-ins in a shared password manager, not in a document | PCC owns all three (AS-2, AS-3) |
| 8 | 2 | Technical helper with the team | Put the site on the paid plan with PCC’s domain. Set the domain’s email records (SPF and DKIM) as Brevo tells you. Set `MAIL_MODE=api`, `BREVO_API_KEY`, `PUBLIC_BASE_URL`, `SCHEDULED_JOBS_ENABLED=1`. Add the scheduled tasks of L.3 | A test email reaches an outside inbox; the status card shows the runs |
| 9 | 2 | Technical helper | Remove the demo data (start from an empty database), load the real ZIP-code file, create two PCC administrators and set up their two-step sign-in | No demo person is in the Users list |
| 10 | 2 | Everyone named | Do the go-live checklist (L.2), then the restore test (L.4) | Every line ticked |
| 11 | 2 | Site Manager | Invite the first partner organizations, approve them, and only then invite PCC Connects (AS-5) | At least a few live opportunities exist before PCC Connects sign up |

**Table L-2. Estimated yearly running cost in Stage 2 · \[ASSUMPTION\], prices to be confirmed when the accounts are made.**

| Item | Cost | Note |
| --- | --- | --- |
| Host: PythonAnywhere Developer plan | $120 a year ($10 a month) | The host’s published price for the new Developer plan is $10 a month and allows 20 scheduled tasks. Prices change; check before buying |
| Domain name | About $15 to $25 a year | The email service needs a domain PCC controls (AS-3). Any registrar; PCC chooses |
| Email: Brevo free plan | $0 | The free plan allows 300 emails a day. Table J-2 sizes stay well inside that; the status card shows failed emails if the day’s limit is ever reached, and a paid email plan is then the first thing to price |
| Certificate (HTTPS) | $0 | Provided by the host |
| Code storage (GitHub private repository) | $0 |  |
| Uptime check (a free monitoring service for TC-OPS-22) | $0 |  |
| **Total** | **About $135 to $145 a year** | Inside the $300 limit of the client (B.3), with at least $155 of room |

The Feasibility work earlier in the course gave a larger yearly figure (about $4,560). That figure is for a different build and is **not** used here; the Change Log records the difference for Dr. Drake. Students pay nothing at any point.

### L.2 Go-live checklist

Nobody invites a PCC Connect until every line is ticked. The person who ticks a line writes the date and their name beside it in `docs/GO_LIVE.md`.

1. All automated tests pass on the live host’s code (`python -m pytest`), and the TC-NFR timing script (`scripts/timing.py`) has been run on the live host.
2. `APP_ENV=production`. The site refuses to start with a missing, default or short `SECRET_KEY` and with a `PUBLIC_BASE_URL` that does not begin with `https://` (TC-SEC-37).
3. `SECRET_KEY` is new, at least 32 random characters, and kept only in the host’s `.env` and in the password manager.
4. `TRUST_PROXY` is set to 1 only after checking that the host puts the visitor’s own address in the forwarded header; the check is TC-SEC-43. If this cannot be checked, leave it at 0 \[ASSUMPTION: the header the host uses is confirmed when the host is chosen\].
5. `/healthz` returns 200 and “ok”; HTTP goes to HTTPS; the headers of Table I-7 are present (TC-SEC-32).
6. `flask init-db` is at version 3 and ZIP codes are loaded (the status card shows no red line).
7. `MAIL_MODE=api`; a test email to an outside inbox arrives, and its sender and links are right; `SCHEDULED_JOBS_ENABLED=1` and the scheduled tasks of L.3 are set.
8. Two PCC administrators exist, both with two-step sign-in; the demo administrator is gone; the team’s own test accounts are deleted or deactivated.
9. The PCC phone number and email, and the product name, are the real ones (SC-A14). The Call PCC bar shows the real number.
10. The Terms and Privacy pages have been read by PCC and, where PCC chooses, by a lawyer; the retention periods are agreed by the PCC board (Appendix D, D11b).
11. A backup has been made, downloaded, and restored into an empty copy (L.4), and TC-OPS-18 is recorded.
12. TC-NFR-10 (everyday jobs by web page) and TC-NFR-13 (devices) are done and recorded.
13. The handoff package of L.6 is complete, and the Site Manager and the technical helper have each signed the record.
14. The open questions in `docs/OPEN_QUESTIONS.md` are answered or accepted by Nichole.
15. PCC has put a link to the site on its own website and in its email and social posts. The site needs no connection to those tools and nobody types anything twice (the client’s September 19 note on fitting with the tools PCC already uses).

### L.3 Commands

There are eleven commands in all (no more than 12, NFR-07). Each has one copy-and-paste example in the README. Each can be run twice without harm, except where the row says otherwise. Every command writes one line of result and exits with 0 when it worked and a non-zero number when it did not.

**Table L-3. Commands.**

| Command | Who and when | Example | What it does |
| --- | --- | --- | --- |
| `init-db` | Technical helper, at install and after every update | `flask init-db` | Makes the database, or moves it to the newest version (H.8). Nothing is lost |
| `create-admin` | Technical helper, to make the first administrators | `flask create-admin --email name@example.org` | Asks for a password (at least 10 characters), makes an administrator who must set up two-step sign-in at the first sign-in. Later administrators are invited on the web (UC-ADM-09) |
| `reset-mfa` | Technical helper, when the only administrator loses the phone | `flask reset-mfa --email name@example.org` | Clears that account’s two-step secret and codes and ends its sessions; the person sets it up again at the next sign-in. Built in slice 1 |
| `seed-demo` | Team, on a laptop or on the demo site only | `flask seed-demo --size small` | Fills a database with made-up people, organizations and opportunities. `--size full` is the load-test size (Table J-2). Random with seed 4173, so each run is the same. Refuses to run when `APP_ENV=production` (AC-37.5) |
| `load-zips` | Technical helper, once at install | `flask load-zips --file data/zips.csv` | Reads the ZIP-code file (code, city, latitude, longitude) and saves one row for each code; running it again updates the same rows (AC-37.4) |
| `set-setting` | Technical helper, rarely | `flask set-setting reminder_hour 8` | Changes one of the settings of Appendix A that no web page changes. Refuses a name it does not know or a value that is not valid |
| `send-reminders` | Scheduler, hourly (Table D-1) | `flask send-reminders` | Ends finished opportunities and makes the reminders (N7, N9) once a day from 8:00 am Eastern |
| `retry-emails` | Scheduler, hourly | `flask retry-emails` | Tries failed and stuck emails again, up to 3 times |
| `backup` | Scheduler, daily; in Stage 1 by hand | `flask backup` | Makes one zip of the database and the logos and removes the extra old ones (L.4) |
| `restore-backup` | Technical helper, only to recover | `flask restore-backup --file backups/pcc-2026-11-09.zip` | Puts a backup into place. Refuses to replace an existing database unless `--replace` is added, and then keeps a copy of the old one first \[PROPOSED\]. Stop the web app before and reload it after |
| `purge-old` | Scheduler, weekly (a daily run is harmless) | `flask purge-old` | Removes old notices, log entries, sign-in records and expired invitations (Table H-11); never a person, opportunity, interest or connection |

**Scheduled tasks on the paid host (Stage 2).** `send-reminders` and `retry-emails` hourly; `backup` daily at about 2:00 am Eastern; `purge-old` weekly or daily. The host’s task list takes a plain command line; the README gives the exact line with the full path of the project and its virtual environment. The status card turns a line red when a task is late (NFR-09).

### L.4 Backups and restore

- **What is saved.** The `backup` command makes one zip file with a consistent copy of the database (made with SQLite’s own backup call, so a copy taken while people work is whole) and the folder of logos. It keeps the 14 newest and the first backup of each of the 3 most recent months, and removes the rest (FR-35, AC-35.5).
- **Where it is.** In the `backups` folder on the host. A backup on the same disk does not help if the account is lost, so the Site Manager downloads the first backup of each month from the Backups page (administrator password needed) and keeps it in PCC’s own storage. PCC deletes a downloaded copy after 3 months (Appendix D).
- **Restore, step by step.** (1) Stop the web app or put the site in maintenance. (2) Run `flask restore-backup --file <name>` (add `--replace` to put it over a site that already has data). (3) Run `flask init-db`. (4) Reload the web app. (5) Sign in as an administrator and check the status card, the Users count and one organization’s logo. At most one day of work is lost (NFR-08).
- **Practice.** The restore is done once before go-live (TC-OPS-18, TC-NFR-12) and then once every 3 months by the technical helper, with the result written in `docs/GO_LIVE.md` \[PROPOSED\].
- **If the host fails.** Make a new host account, repeat steps 3 and 8 to 9 of Table L-1, restore the newest downloaded backup, and point the domain at the new host.

### L.5 Monthly and yearly care

The technical helper does these in about one hour a month \[PROPOSED\]. The Site Manager checks the first three weekly.

1. Read the status card on the administrator Home: no red line, failed emails at 0, disk use under 80%.
2. Read the Failed emails list. For an address that keeps failing, ask the person to correct their email.
3. Check the email service’s own page for the day’s sends and for blocked or bounced mail.
4. Run `pip-audit` on `requirements.txt`. If a serious flaw is reported, update that package in a copy, run `python -m pytest`, and then update the live site (TC-SEC-42).
5. Check that a backup from this month has been downloaded and stored, and note the next restore practice date.
6. In Stage 1: renew the free web app. In Stage 2: check the renewal dates of the host and the domain.
7. Once a year: review the Terms and Privacy pages and the retention periods with the PCC board; update the list of administrators (deactivate people who left); check that the PCC phone number and email are still right.

### L.6 The handoff package

**Table L-4. What PCC receives.**

| Item | For whom | Holds |
| --- | --- | --- |
| Source code and `requirements.txt` | Technical helper | The repository, handed over to a PCC account (or a zip of it), with the tests |
| `README.md` | Technical helper | Setting up a working copy in 60 minutes (NFR-07); one example for each command of Table L-3; the settings of Table G-4 |
| Administrator’s guide | Site Manager and administrators | The eight everyday jobs of NFR-07 with a screen picture for each, and what to do when something looks wrong (Section I.9) |
| User guide | PCC Connects and organizations (PCC gives it out) | Two printable pages in plain words, one for PCC Connects and one for organizations, with a picture of each screen used: signing up, finding or posting an opportunity, expressing interest or accepting, and what happens after a connection. The client asked for a user manual and an administrator manual (September 19, section 5) |
| Technical helper’s guide | Technical helper | L.2 to L.5, moving to another host, and the list of what is stored where |
| This specification | Everyone | What the site does and why (the version kept with the code) |
| Test record | Site Manager, Dr. Drake | Section K with Actual, Result and Evidence filled in, and the files under `docs/evidence/` |
| `docs/OPEN_QUESTIONS.md` | Nichole, Site Manager | Questions that were open at hand-off, each with who answers it |
| Account list | PCC board | Which account belongs to whom (host, domain, email service, GitHub) with no passwords written in it |
| Training | Site Manager and two administrators | One session of about 90 minutes using the training scenario of Appendix E |
| Support promise | Nichole | The team answers bug reports for 30 days after go-live \[PROPOSED\]; after that PCC’s technical helper cares for the site |

**Who does what after hand-off.** The *Site Manager* (PCC) approves organizations, answers PCC Connects and organizations, and watches the status card. *Administrators* (PCC) do the everyday jobs on the web pages. The *technical helper* does L.3 to L.5 and talks to the host and email service. The *PCC board* owns the accounts and the policies (Terms, Privacy, retention). The team is not responsible for the site after the support promise ends.

### L.7 Moving to another host

Everything the site needs is the code, the `.env` file, one database file and the folder of logos. Any Linux host with Python 3.13 can run it. Moving means: make the new host, install the code, copy the `.env` file, restore the newest backup (L.4), set the scheduled tasks, change the domain’s address, and run the go-live checklist again. Nothing in the code depends on PythonAnywhere except the way it starts the web app, which is written in the README.

## M. Limitations and Future Work

This section lists what release 1 does not do, so that nobody expects it, and what the team would build next. Nothing in it is a promise. Each item has a source so the reader can see whether the client asked for it, the course ruled it out, or the team proposes it.

### M.1 Known limits of release 1

**Table M-1. Limits.**

| No. | Limit | Why | Source |
| --- | --- | --- | --- |
| 1 | One login for each organization. A second person at the organization shares the login or asks PCC to change the sign-in email | The client’s documents do not settle this and the team chose the simplest safe rule (BR-12). Several logins is the first future item | \[TEAM D2\] |
| 2 | No messages between people. After a connection each side sees the other’s contact details and uses its own phone or email | Messaging was dropped to keep contact details protected and the build small | \[TEAM DOC\] DFD scope; \[CLIENT\] |
| 3 | No tracking of service hours, and no certificates | Out of scope in the client’s requirements (3G) | \[CLIENT\] |
| 4 | An organization cannot end a connection in release 1. A PCC Connect can withdraw; either side can call PCC | Avoids a one-sided way to drop PCC Connects without a rule for it | \[PROPOSED\] |
| 5 | The site is a website, not an app. It works on phones in the browser; there are no push alerts and no calendar files | Course and cost scope | \[COURSE\] |
| 6 | English only; no phone sign-up. PCC can sit with a person and fill the form in with them | No client request for other languages (AS-4); a phone sign-up needs a person to take calls | \[ASSUMPTION\] |
| 7 | Distance is the straight-line distance between the centers of two ZIP codes, not driving time | Free data, no map service and no street addresses before a connection | \[PROPOSED\] |
| 8 | Matching rules and fit formulas are the team’s proposal. PCC changes only the six weights on a web page | The client confirmed the six factors and adjustable weights, not the formulas | \[CLIENT\] and \[PROPOSED\] (Section E) |
| 9 | PCC does not check anyone. A PCC Connect’s background-check answer is a statement of willingness only, and organizations screen their own PCC Connects | The client’s rule (BR-15) | \[CLIENT\] |
| 10 | The database is one SQLite file on one server. It is sized for the conditions of Table J-2 (2,000 PCC Connects, 150 organizations, 500 open opportunities, 20 people at once). Beyond that it may slow down | Cheap, simple, and enough for a county pilot | \[TEAM D9\] |
| 11 | The stored database and the backups are protected by the host’s account and file permissions, not by encryption of the database file | The reading of NFR-03 that fits the budget; Dr. Drake and Nichole should confirm it | \[PROPOSED\] |
| 12 | Signing out removes the cookie in that browser only; a copied cookie works until it expires (12 hours) or the account’s version is raised | Accepted because the cookie cannot be read by scripts and travels only over HTTPS (I.2) | \[PROPOSED\] |
| 13 | Emails are plain text and there is no email in the person’s own language or style. They never contain contact details | Keeps the privacy rule simple (BR-14) | \[PROPOSED\] |
| 14 | Downloads of PCC Connect data (CSV) are for PCC’s program reports. Using them to send newsletters is not part of release 1 and needs Nichole’s decision and an opt-in | PCC Connects agreed to be matched, not to be mailed | \[PROPOSED\] |
| 15 | Backups on the host’s disk are lost if the account is lost, unless a copy was downloaded (L.4) | No paid off-site storage | \[PROPOSED\] |
| 16 | On the free host (Stage 1) the scheduled commands are run by hand and email is not delivered | The free plan has no scheduler we rely on and limits outside web access (B.5) | \[TEAM D9\] |
| 17 | Accessibility is built to WCAG 2.1 AA and tested by the team with a screen reader and tools. No outside accessibility audit is part of release 1 | Cost | \[PROPOSED\] |

### M.2 Future work

The items are in the order the team would suggest, with the first two most likely to be asked for.

**Table M-2. Future items.**

| No. | Item | What it needs | Where it would change this document |
| --- | --- | --- | --- |
| F-1 | Several logins for one organization (representatives with roles) | A members table, invitations from the organization, rules on who can accept | BR-12, FR-01, FR-02, FR-31, Sections H and I |
| F-2 | Messages between connected people | A messages table, notices that carry no text, reporting and moderation | BR-13, BR-14, FR-14, Section I |
| F-3 | Configure matching fields and eligibility rules on screen (UC-ADM-02, UC-ADM-03) | A rules table and a rules editor; a new golden test set | Sections D and E, Table H-1 |
| F-4 | Service-hour logging and a PCC Connect record or certificate | Hours table, organization sign-off | FR-14, Section H |
| F-5 | An organization can end a connection or remove a PCC Connect | A rule, a reason list and a notice | Table D-5, FR-24 |
| F-6 | Opt-in email lists for newsletters and a sending service | Consent column, unsubscribe link, a bulk-email service | FR-21, Appendix D |
| F-7 | Calendar invitations for commitments | An iCalendar file with each reminder | FR-15 |
| F-8 | Other languages and a phone or text sign-up | Translation of Appendix C and the screens; staff time | AS-4, UI-14 |
| F-9 | A larger database and host | Move from SQLite to a server database when Table J-2 is outgrown | Sections G and H |
| F-10 | Two-step sign-in for PCC Connects, if PCC wants it | Optional switch and recovery rules | FR-23 |
| F-11 | Encryption of the stored database | Choice of tool and key keeping | NFR-03, Section I |
| F-12 | Background-check vendor integration | Out of scope by the client’s decision; listed so it is not forgotten | BR-15 |
| F-13 | A report queue and a newsletter button for administrators | Dropped from release 1 by the team | FR-20, FR-21 |

### M.3 Signs that it is time to grow

The Site Manager should tell the technical helper when any of these happens: more than 1,500 PCC Connect accounts; more than 100 open opportunities at once; the status card or a person reports a page that takes more than 5 seconds; more than 200 emails a day; or the free email plan’s limit is reached. The technical helper then runs `scripts/timing.py` and compares it with Table J-3 before deciding whether to upgrade the plan, tune the code or start item F-9.

## N. Traceability

Traceability shows that nothing the client asked for was lost on the way to a test, and that no test or table exists for no reason. The chain, in the order the course asks for it, is: **requirement → use case → DFD process → data store → ERD table → interface component → test case**.

### N.1 How to read the tables

- **Requirements** are the FR numbers of Section C. A use case is listed here when the requirement’s Traces line (Section C), the use case’s own Requirements line (Section D) or the use-case index (D.2) names the link. The three agree, except that the two Future use cases (UC-ADM-02 and UC-ADM-03) appear only in the use-case index and are not listed in this section. DFD processes, data stores and ERD tables are the ones on the “Traces” line of the requirement in Section C (D1 to D9 there are the data stores of the DFD, not the decisions D1 to D13); the flow numbers in brackets are the team’s data flows (F01 to F81). Screens are the SC numbers of Section F (a letter and a number, such as P09, after the first SC means the same prefix).
- **Tests** are the test numbers of Section K. “TC-ORG-01 to 08” means every test from 01 to 08. In Table N-1 a test is listed for a requirement when its Requirement column names that requirement or one of its acceptance criteria (AC). Tables N-2 and N-3 list the main tests: every test whose Requirement column names the quality or the rule is there, and other tests that prove the same thing without naming it are added.
- **The use case to test link.** A use case is tested through the requirements in the use-case index (D.2): the tests of a use case are the tests of its requirements in Table N-1. The use case’s own flows (A1, A2 and so on) are named in the Inputs and steps of the tests.
- **The check.** `scripts/check_coverage.py` (K.15) rebuilds Table N-1 from the Requirement column of Section K and compares it with this section, and it checks that every test that names an NFR, a business rule or an interface rule is listed in Tables N-2 to N-4. A number that appears in Section C, D, E, F, H or J but in no test is reported. The first run found seven gaps, which Table K-16 closes; it was made with the authoring script, because \`scripts/check\_coverage.py\` is not built yet. The run on the final text is recorded in the Final Consistency Report at the end of this document.

### N.2 Functional requirements to tests

**Table N-1. Functional requirements.**

| FR | Requirement | Use cases | DFD processes | Data stores | ERD tables | Screens | Tests |
| --- | --- | --- | --- | --- | --- | --- | --- |
| FR-01 | Organization registration | UC-ORG-01 | 2.0 | D2, D8 | users, organization\_profiles, profile\_terms, attempts | SC-P09, P10, P12 | TC-ORG-01 to 08, TC-ORG-42, TC-SEC-17, TC-SEC-33 |
| FR-02 | Organization profile management | UC-ORG-02 | 2.0 | D2 | organization\_profiles, profile\_terms, users | SC-O05, S02, A09 | TC-ORG-09 to 14, TC-SEC-05, TC-SEC-27 |
| FR-03 | Create an opportunity | UC-ORG-03 | 3.0 (F09, F39) | D3 | opportunities, opportunity\_terms | SC-O04 | TC-ORG-15 to 23, TC-SEC-27 |
| FR-04 | Manage opportunities | UC-ORG-04, UC-SYS-01 | 3.0 (F09, F39, F40) | D3, D4 | opportunities, interests, connections | SC-O02, O04 | TC-DATA-05, TC-OPS-04, TC-ORG-24 to 31, TC-SEC-05 |
| FR-05 | Organization reviews eligible PCC Connects and expresses interest | UC-ORG-05, UC-CON-01 | 4.1–4.5, 5.1 | D1, D3, D4 | v\_match\_PCC Connects, v\_PCC Connect\_cards, interests | SC-O03 | TC-MAT-13, TC-MAT-17, TC-ORG-32 to 37 |
| FR-06 | PCC Connect registration with an age check | UC-VOL-01 | 1.0 (F01, F33) | D1, D6, D8 | users, PCC Connect\_profiles, profile\_terms | SC-P08, P10 | TC-NFR-01, TC-SEC-17, TC-SEC-39, TC-VOL-01 to 09 |
| FR-07 | PCC Connect profile management | UC-VOL-02 | 1.0 | D1 | PCC Connect\_profiles, profile\_terms, users | SC-V06, V07, S02 | TC-SEC-06, TC-SEC-11, TC-VOL-11 to 15 |
| FR-08 | Ranked opportunities, interest and decline | UC-VOL-03, UC-VOL-04, UC-MAT-01, UC-MAT-02, UC-ADM-15 | 4.1–4.5, 5.1 | D1, D3, D4, D5, D6 | v\_match\_PCC Connects, v\_match\_opportunities, interests | SC-V01, V02 | TC-MAT-12, TC-MAT-24, TC-NFR-05, TC-ORG-43, TC-SEC-06, TC-VOL-16 to 23 |
| FR-09 | Save opportunities for later | UC-VOL-05, UC-ADM-14 | 5.4 (F56, F16) | D4 | saved\_opportunities | SC-V02, V03 | TC-VOL-24 to 26, TC-VOL-30 |
| FR-10 | Matching inputs | UC-MAT-01, UC-ORG-03, UC-VOL-01, UC-VOL-02 | 1.0, 3.0, 4.2 | D1, D3, D6 | PCC Connect\_profiles, opportunities, terms, profile\_terms, opportunity\_terms | SC-P08, V07, O04 | TC-VOL-27 to 29 |
| FR-11 | Eligibility and scoring | UC-MAT-01, UC-MAT-02 | 4.1–4.5 | D1, D3, D5, D6 | v\_match\_PCC Connects, v\_match\_opportunities, matching\_rules, zip\_centroids | SC-V02, O03, A07 | TC-MAT-01 to 05, TC-MAT-07, TC-MAT-10, TC-MAT-16, TC-MAT-19, TC-MAT-20, TC-MAT-22, TC-MAT-25, TC-SEC-40, TC-VOL-23 |
| FR-12 | Mutual interest creates a connection | UC-VOL-04, UC-VOL-06, UC-CON-01, UC-CON-02, UC-ORG-05 | 5.1, 5.2 | D4 | interests, connections | SC-V02, O03 | TC-CON-01 to 08, TC-DATA-06, TC-MAT-18, TC-NFR-04 |
| FR-13 | Notifications | UC-CON-03, UC-CON-05, UC-VOL-07, UC-CON-01, UC-CON-06, UC-CON-07, UC-ADM-01, UC-ADM-05 | 5.5, 5.6 | D7 | notifications | SC-S01 | TC-NOT-01 to 08, TC-ORG-23, TC-SEC-10 |
| FR-14 | Contact details after a connection | UC-VOL-06, UC-CON-04 | 5.3 (F57–F60) | D1, D2, D4 | connections, interests, users, PCC Connect\_profiles, organization\_profiles | SC-V04, V05, O06 | TC-CON-09 to 14, TC-SEC-08, TC-SEC-09 |
| FR-15 | Commitment reminders | UC-CON-06, UC-SYS-01 | 5.6 | D3, D4, D7 | opportunities, connections, notifications, job\_runs | SC-S01 | TC-NOT-09 to 15, TC-OPS-03 |
| FR-16 | Approve organizations | UC-ADM-01 | 6.0 (F23, F63, F64) | D2, D7, D8 | organization\_profiles, notifications, audit\_log | SC-A02, A03 | TC-ADM-01 to 08, TC-ORG-13 |
| FR-17 | Scoring weights | UC-ADM-04 | 6.0 (F24, F67, F68) | D5 | matching\_rules, audit\_log | SC-A07 | TC-ADM-06, TC-ADM-09 to 12, TC-MAT-16 |
| FR-18 | Moderation | UC-ADM-05 | 6.0 (F23, F61–F66) | D2, D3, D8 | PCC Connect\_profiles, organization\_profiles, opportunities, moderation\_actions, notifications | SC-A10 | TC-ADM-13 to 19 |
| FR-19 | Find opportunities nobody has answered | UC-ADM-06 | 6.0 (F26, F27, F66, F71) | D3, D4 | opportunities, interests | SC-A04 | TC-ADM-06, TC-ADM-21, TC-ADM-22 |
| FR-20 | Reports | UC-ADM-07 | 6.0 (F26, F28, F62, F64, F66, F71) | D1 to D4 | organization\_profiles, users, opportunities, interests, connections | SC-A05 | TC-ADM-23 to 26, TC-ADM-43 |
| FR-21 | CSV export | UC-ADM-08 | 6.0 (F26, F28, F62, F71) | D1, D4, D8 | users, PCC Connect\_profiles, profile\_terms, interests, connections, audit\_log | SC-A06 | TC-ADM-27 to 30, TC-SEC-46 |
| FR-22 | Sign in, sign out, confirm email, reset and change password | UC-ORG-01, UC-ACC-01, UC-ACC-02, UC-VOL-01 | 1.0, 2.0, 6.0 (F02, F04, F06, F08, F21, F22, F76–F81) | D8 | users, attempts, audit\_log | SC-P04, P06, P07, P10, P11, S02 | TC-ACC-01 to 13, TC-SEC-14, TC-SEC-15, TC-SEC-18, TC-SEC-20 to 23 |
| FR-23 | Two-step sign-in | UC-ACC-03 | 6.0, 2.0 | D8 | users, backup\_codes | SC-P05, S03, S02 | TC-ACC-14 to 19, TC-OPS-21, TC-SEC-20, TC-SEC-24 to 26 |
| FR-24 | Withdraw from an opportunity | UC-VOL-07 | 5.1, 5.5 | D4, D7 | interests, connections, notifications | SC-V04, V05 | TC-CON-12, TC-CON-15 to 18 |
| FR-25 | Notifications page | UC-ACC-05, UC-CON-05 | 5.5 | D7 | notifications | SC-S01 | TC-NOT-16, TC-NOT-17, TC-SEC-06 |
| FR-26 | Account settings | UC-ACC-04, UC-CON-06 | 1.0, 2.0, 6.0 | D8 | users | SC-S02 | TC-ACC-20, TC-NOT-13 |
| FR-27 | Explain suggestions and exclusions | UC-VOL-08, UC-VOL-09, UC-VOL-03 | 4.4, 4.5 | D5, D6 | v\_match\_PCC Connects, v\_match\_opportunities, matching\_rules | SC-V02, V08 | TC-MAT-11, TC-MAT-14, TC-MAT-15, TC-MAT-21 |
| FR-28 | Copy an opportunity as new | UC-ORG-06 | 3.0 | D3 | opportunities, opportunity\_terms | SC-O02, O04 | TC-ORG-38, TC-ORG-41 |
| FR-29 | Ending and no-interest reminders for organizations | UC-ORG-04, UC-CON-07, UC-SYS-01 | 5.6 | D3, D4, D7 | opportunities, interests, notifications | SC-O01, O02 | TC-ORG-39, TC-ORG-40, TC-OPS-03 |
| FR-30 | Deactivate and delete accounts (scrub in place) | UC-ORG-02, UC-VOL-02, UC-ADM-09, UC-ADM-11 | 1.0, 2.0, 6.0 | D1, D2, D4, D8 | users and all profile tables | SC-S02, A09 | TC-ADM-32, TC-ADM-37, TC-DATA-01 to 04, TC-SEC-26, TC-SEC-35, TC-SEC-38 |
| FR-31 | Manage users | UC-ADM-09, UC-ADM-10, UC-ADM-11, UC-ADM-17 | 6.0 (F25, F72, F73) | D2, D8 | users, invitations, audit\_log, backup\_codes | SC-A08, A09, A15 | TC-ADM-31 to 36, TC-SEC-11, TC-SEC-20, TC-SEC-22, TC-SEC-26 |
| FR-32 | Manage pick-lists | UC-ADM-12 | 6.0 (F25, F69, F70) | D6 | terms | SC-A11 | TC-ADM-38, TC-ADM-39, TC-VOL-29 |
| FR-33 | Activity log and failed emails | UC-ADM-13 | 6.0 (F72, F73) | D7, D8 | audit\_log, notifications | SC-A12, A01 | TC-ADM-40, TC-ADM-41, TC-OPS-06, TC-OPS-13, TC-SEC-35 |
| FR-34 | System status | UC-ADM-14 | 6.0 | D8 | job\_runs, notifications, zip\_centroids, files | SC-A01 | TC-OPS-11 to 15 |
| FR-35 | Backups page | UC-ADM-15, UC-SYS-01 | 6.0 | D8, D9 | backup files, audit\_log | SC-A13 | TC-NFR-12, TC-OPS-17 to 19, TC-SEC-36 |
| FR-36 | Site details | UC-ADM-16 | 6.0 | D8 | site\_settings | SC-A14 | TC-ADM-42 |
| FR-37 | Scheduled and maintenance commands | UC-SYS-01, UC-CON-06, UC-CON-07 | 5.5, 5.6, 6.0 | D3, D4, D6, D7, D8 | job\_runs and all tables | SC-A01 | TC-DATA-09, TC-NOT-10, TC-OPS-01 to 03, TC-OPS-07 to 09, TC-OPS-21 |
| FR-38 | Retention and clean-up | UC-ADM-17, UC-SYS-01 | 6.0 | D7, D8 | notifications, audit\_log, attempts, users | SC-A08 | TC-DATA-07 to 11 |
| FR-39 | Public pages and help | UC-ORG-01, UC-VOL-01 | 1.0, 2.0 | D8 | site\_settings | SC-P01 to P03, S04 | TC-ACC-21 to 24, TC-SEC-34, TC-UI-14 |

### N.3 Non-functional requirements to tests

**Table N-2. Non-functional requirements.** Table J-1 gives the full list of tests for each; this table shows the main ones and where each is defined.

| NFR | Quality | Defined in | Tests |
| --- | --- | --- | --- |
| NFR-01 | Registration efficiency | J.1 | TC-NFR-01 |
| NFR-02 | Privacy and confidentiality | J.1, I.3 | TC-SEC-08 to 11, TC-SEC-40 |
| NFR-03 | Data security | J.1, Section I | TC-SEC-01 to 46, TC-NFR-08 |
| NFR-04 | Performance | J.1 to J.3 | TC-NFR-02 to 07, TC-OPS-16 |
| NFR-05 | Cost | J.1, Table L-2 | TC-NFR-09 |
| NFR-06 | Age eligibility and safety | J.1 | TC-SEC-11, TC-SEC-39 |
| NFR-07 | Maintainable without IT staff | J.1, L.3 | TC-NFR-10, TC-NFR-11, TC-NFR-14, TC-NFR-15, TC-OPS-01 |
| NFR-08 | Backups, recovery and availability | J.1, L.4 | TC-NFR-12, TC-DATA-16, TC-OPS-18 to 20, TC-OPS-22 |
| NFR-09 | Status at a glance | J.1, FR-34 | TC-OPS-11, TC-OPS-12, TC-OPS-16 |
| NFR-10 | Accessible and works on phones | J.1, F.4 | TC-UI-01 to 16, TC-UI-18, TC-NFR-13 |
| NFR-11 | Civic tone and plain words | J.1, Appendix C | TC-UI-17 |
| NFR-12 | Accountability and data lifecycle | J.1, H.10 | TC-DATA-01 to 11, TC-SEC-35, TC-SEC-38 |

### N.4 Business rules to tests

**Table N-3. Business rules.**

| BR | Rule (short) | Requirements | Tests |
| --- | --- | --- | --- |
| BR-01 | Required fields must be completed before a profile or an opportunity is submitted | FR-01, FR-03, FR-06, FR-32 | TC-ACC-25, TC-ORG-01 to 08, TC-VOL-01 to 09 |
| BR-02 | Only PCC-approved organizations may publish active opportunities | FR-03, FR-04, FR-16 | TC-SEC-04, TC-ADM-01 to 08, TC-ORG-13 |
| BR-03 | PCC Connects must be at least 18 years old to register | FR-06, FR-10, FR-30 | TC-SEC-39, TC-VOL-01 to 09 |
| BR-04 | Eligibility rules are pass/fail gates applied before scoring | FR-10, FR-11, FR-27 | TC-MAT-01 to 05, TC-MAT-25 |
| BR-05 | Only eligible opportunities are presented in PCC Connect rankings | FR-05, FR-08, FR-11 | TC-MAT-12, TC-MAT-13, TC-MAT-24, TC-MAT-25 |
| BR-06 | A required credential or skill must be currently held by the PCC Connect | FR-03, FR-10, FR-11 | TC-MAT-01 to 05, TC-MAT-25 |
| BR-07 | A connection is confirmed only when both have expressed interest | FR-12 | TC-CON-01 to 08, TC-MAT-18 |
| BR-08 | Contact details only for the two parties of a confirmed connection | FR-14, FR-24 | TC-CON-09 to 14, TC-SEC-08, TC-SEC-09 |
| BR-09 | Paused, filled, expired, deleted and removed opportunities are excluded from matching | FR-04, FR-10, FR-18 | TC-ORG-24 to 31, TC-OPS-04, TC-DATA-05 |
| BR-10 | Saved opportunities are not interest and create no connection | FR-09 | TC-VOL-24 to 26, TC-VOL-30 |
| BR-11 | Reminder processing uses the current commitment schedule | FR-15, FR-26 | TC-NOT-09 to 15, TC-NOT-18 |
| BR-12 | One login for each organization | FR-01, FR-02, FR-31 | TC-ORG-42, TC-ORG-01 to 08, TC-ADM-31 to 36 |
| BR-13 | Before a connection each side sees only what Table C-1 shows | FR-05, FR-08, FR-14, FR-27 | TC-CON-09, TC-SEC-08, TC-ORG-32 to 37 |
| BR-14 | Notices and emails carry no contact details | FR-13, FR-15, FR-25 | TC-NOT-01 to 08, TC-SEC-10 |
| BR-15 | PCC does not screen or vet anyone | FR-08, FR-16, FR-39 | TC-ORG-43, TC-ACC-21 to 24 |
| BR-16 | A declined or withdrawn response is final | FR-08, FR-12, FR-24 | TC-CON-07, TC-CON-15 to 18 |
| BR-17 | Required wording and civic tone | NFR-11 | TC-UI-17, TC-NOT-01 to 08 |
| BR-18 | Free text another person reads is contact-free | FR-01, FR-02, FR-03, FR-06, FR-18 | TC-SEC-27 to 29, TC-ORG-09 to 14, TC-ORG-18, TC-ADM-20 |
| BR-19 | Weights are six whole numbers totalling 100 | FR-17 | TC-ADM-09 to 12, TC-DATA-15, TC-MAT-16 |
| BR-20 | Scores are out of 100, one decimal, rounded half up with exact arithmetic | FR-05, FR-08, FR-11 | TC-MAT-10 to 13, TC-MAT-17, TC-MAT-23, TC-ORG-33 |

### N.5 Interface rules and tests that prove a section

**Table N-4. Interface rules.** UI-01 to UI-16 of Table F-3 are proved one for one by TC-UI-01 to TC-UI-16. UI-02 and UI-13 are also proved by the five journeys of TC-UI-18, and UI-10 by the 12-hour check in TC-UI-10.

**Table N-5. Tests that prove a section or one use-case flow.** These tests name a section of this document in the Requirement column. Each belongs to the requirement shown.

| Test | Proves | Belongs to |
| --- | --- | --- |
| TC-VOL-10 | UC-VOL-01 main flow | FR-06 |
| TC-MAT-06, TC-MAT-08, TC-MAT-09 | Gates and fits G4 and S4, G6, G6 and S6 (E.2, E.3) | FR-11 |
| TC-MAT-23 | The random comparison of E.9 | FR-11, BR-20 |
| TC-SEC-07, 12, 13, 16, 19, 30, 31, 32, 41, 42, 43, 44, 45 | Sections I.1, I.2 and I.5 | NFR-03 |
| TC-DATA-12, TC-DATA-13 | Migrations (H.8, Table H-6) | NFR-07, NFR-08 |
| TC-DATA-14, TC-DATA-15 | Rules the database and the code hold (Tables H-3, H-5) | NFR-03, BR-19 |
| TC-DATA-17 | Times (G.5) | FR-15, FR-04 |
| TC-OPS-05, TC-OPS-10 | UC-SYS-01 flows (G.6, A4) | FR-37, FR-33 |

## Appendices

### Appendix A. Settings and fixed values

**Table AA-1. Settings stored in `site_settings`.** Migration 3 inserts these rows with the starting values. `settings.py` checks the type and range when a value is written. The first three are edited by administrators on SC-A14; the rest only by the technical helper with `flask set-setting` (L.3).

| Key | Meaning | Starting value | Allowed | Used by |
| --- | --- | --- | --- | --- |
| `pcc_phone` | The number in the Call PCC bar and in error messages | (252) 555-0100, a made-up number that is replaced at go-live (L.2) | A US phone number, 10 digits | FR-36, FR-39 |
| `pcc_email` | PCC’s contact email, shown on the Terms and Privacy pages | contact@example.org, replaced at go-live | One email address | FR-36 |
| `product_name` | The name of the site in page titles, emails and the header | PCC Connect | 1 to 40 characters | FR-36, UI-08 |
| `reminder_hour` | Hour (Eastern, 0 to 23) from which `send-reminders` acts | 8 | 0 to 23 | FR-15 |
| `reminder_lead_hours` | How long before an occurrence the reminder goes out | 24 | 1 to 72 | FR-15 |
| `ending_soon_days` | How many days before the end date the organization is reminded (N9) | 3 | 1 to 14 | FR-29 |
| `no_interest_days` | Days after publishing with no interest before the organization sees the notice | 10 | 3 to 60 | FR-29 |
| `fit_excellent_min_tenths` | Lowest score (in tenths) for “Excellent fit” | 850 | 501 to 1000, above the next one | Table E-7, BR-20 |
| `fit_good_min_tenths` | Lowest score (in tenths) for “Good fit” | 700 | 0 to 999 | Table E-7, BR-20 |
| `inactive_months` | Months without a sign-in before a PCC Connect is listed as inactive | 24 | 6 to 60 | FR-38, AC-38.3 |

**Table AA-2. Values fixed in code.** Changing one is a code change with a test, not a setting.

| Value | Fixed at | Where it is explained |
| --- | --- | --- |
| Password length | 10 to 200 characters | I.2 |
| Minimum age to register | 18 | FR-06, BR-03 |
| Session life | 12 hours | I.2 |
| Sign-in lock | 5 failed tries for one email or 40 from one address in 15 minutes; locked 15 minutes | Table I-2 |
| Sign-ups from one address | 10 an hour | Table I-2 |
| Link lifetimes | Confirmation 3 days; password reset 1 hour; administrator invitation 1 hour; sign-in email change 3 days | Table I-2 |
| Request size and logo | Request 3 MB; logo 1 MB, stored at most 400 × 400 pixels | G.8, I.5 |
| Weights | Six whole numbers, 0 to 100, total 100 | BR-19 |
| Backups kept | The 14 newest and the first of each of the last 3 months | FR-35 |
| Retention | Notices 12 months; activity log 3 years; sign-in records 1 day; expired invitations 1 day | Table H-11 |
| Late-job warnings | Reminders and backup 26 hours; email retry 3 hours; clean-up 8 days; a run still “running” after 60 minutes counts as stuck | FR-34 |
| Email tries | 3 in all; a pending email is sent after 10 minutes | Table D-1 |
| Page lengths | Notices 20 to a page; users 25, activity log 50, backups 50 (Pager row of Table F-4) | F.5 |

### Appendix B. Starting pick-lists

The lists below are put into the `terms` table by `flask init-db`. Running it again never changes anything an administrator edited. Names are written exactly as stored (an apostrophe in “Valid driver's license” stays straight). Administrators add, rename, describe and turn items off on SC-A11 (FR-32).

**Table AB-1. Causes (13).** Hunger and food security · Youth and education · Foster care and family support · Health and cancer support · Housing and neighborhood improvement · Seniors and aging · Environment and shared spaces · Arts and culture · Career development and mentoring · Veterans and military families · Animal welfare · Disaster relief and recovery · Community events and fundraising.

**Table AB-2. Role types (7), with the description shown beside each.**

| Role type | Description |
| --- | --- |
| Board or committee service | Serving on a board, committee, or advisory group. |
| Event support | Helping set up, run, or break down an event. |
| Marketing or design help | Social media, graphics, writing, photography, or video. |
| Professional or pro bono expertise | Using a professional skill such as accounting, law, or facilitation. |
| Hands-on labor | Physical, practical work such as building, cleaning, or sorting. |
| Mentoring | One-on-one or small-group guidance for young people or adults. |
| Administrative support | Office work, data entry, scheduling, or phone and email help. |

**Table AB-3. Skills and credentials (35, in five groups).**

| Group | Items |
| --- | --- |
| Professional (13) | Accounting or bookkeeping · Legal knowledge · Marketing and communications · Graphic design · Web or IT support · Fundraising and grant writing · Event planning · Facilitation and training · Project management · Photography or video · Social media · Nonprofit board experience · Data and reporting |
| Credentials (7) | CPA · Licensed attorney · Licensed teacher · Licensed counselor or social worker · Nurse or healthcare license · CPR or First Aid certified · Valid driver's license |
| Languages (6) | English · Spanish · American Sign Language · Mandarin Chinese · Arabic · French |
| Physical (4) | Can lift 25 pounds or more · Can stand for several hours · Comfortable with outdoor work · Has a vehicle and can drive |
| Hands-on (5) | Cooking or food service · Construction or repairs · Gardening and landscaping · Tutoring · Driving or delivery |

### Appendix C. Wording

**How wording is checked.** Text in curly double quotes in this document is the exact text a screen shows. Tests compare after one normalization: the curly marks ’ ‘ “ ” are turned into the straight marks ' ' " " on both sides, and runs of spaces into one space. Names taken from the database (a pick-list item, an organization name) are shown as stored and are not changed. Text in {braces} is filled in by the system and is the only part that varies.

**Table AC-1. Words (BR-17, NFR-11).** The scan of TC-UI-17 looks for the words in the second column in every template, notice, email, help text and error message. The third column is checked by reading. Pick-list item names and text typed by people (for example “Licensed counselor or social worker”) are data and are not scanned.

| Say | Never use (found by the scan) | Check by reading |
| --- | --- | --- |
| opportunity | gig, job, listing | The noun “need” for a posting (as in “PCC Connect needs”); a heading or button that sounds like shopping or hiring |
| Express interest, “I’m interested” | Ask for PCC Connects, swipe, swiping, heart, crush | A button or label such as “Like”; any button that sounds like approval of a person |
| connect, connection | message, messages, messaging, chat, dating, friend, friends, follower, followers, feed | Any wording that suggests a social network |
| Approved by PCC — a basic approval, not an endorsement | verified, certified, vetted, endorsed by PCC | Any claim that PCC has checked a person |
| Not selected this time | denied, ghosted | “Rejected” shown to a PCC Connect about their response (the administrator’s button “Reject” for an organization is allowed); anything that blames or ranks a person |
| organization | company, employer, boss |  |
| PCC Connect | worker, candidate, applicant |  |
| Excellent fit, Good fit, Possible fit | perfect match, soulmate, compatibility | Pictures, colours or effects that suggest dating (BR-17) |

The one-card-at-a-time Discover view is only a layout. Words such as “match score” and “matching” describe the calculation and are allowed.

**Table AC-2. Standard messages.** Other messages are in Section F beside their screen; the error pages are in Table F-7.

| Message | Exact text | Where |
| --- | --- | --- |
| Not allowed | “You don’t have access to that page.” | Every refused request (D.1) |
| Not saved | “We couldn’t save that. Nothing was changed. Please try again, or call PCC at {phone}.” | Every failed save or send (D.1) |
| Wrong sign-in | “That email and password don’t match. Check them and try again.” | AC-22.2 |
| Sign-in lock | “Too many sign-in attempts. Please wait 15 minutes, or reset your password.” | AC-22.3 |
| Too many sign-ups | “Too many sign-ups from this connection. Please try again later.” | AC-01.9 |
| Email not confirmed | “Confirm your email first.” | Express interest and accept (FR-12) |
| Opportunity gone | “This opportunity is no longer available.” | FR-12 |
| Spots taken | “All spots are taken.” | FR-12 |
| Contact details in text | “Please take the {email address, phone number or web link} out of {field label}. Contact details are shared only after you connect.” | BR-18, I.4 |
| Form expired | “This form has expired” (heading) | Table F-7 |
| Item gone | “That item is no longer available.” | SC-S01 |

**Table AC-3. Notices and emails.** Every notice has a title and one line; an email has a subject and a short plain-text body. They use only first names, the organization name, the opportunity title, the date, the time and a link (BR-14). Each email ends with “{product name}, a service of Pitt County Cares. Questions? Call {phone}.” and, for reminders, “You can turn reminder emails off in Account settings.”

| No. | In-app title → line | Email subject → body |
| --- | --- | --- |
| N1 | “A PCC Connect is interested” → “{first name} is interested in {opportunity title}.” | “{first name} is interested in {opportunity title}” → “Hello {organization name}. {first name} expressed interest in {opportunity title}. Sign in to review PCC Connects: {link}” |
| N2 | “{organization name} is interested in you” → “{organization name} invited you to {opportunity title}.” | “{organization name} is interested in you” → “Hello {first name}. {organization name} expressed interest in you for {opportunity title}. Sign in to respond: {link}” |
| N3 | “You are connected” → “You and {the other party’s first name or organization name} are connected for {opportunity title}.” | “You are connected: {opportunity title}” → “Hello {first name}. You and {the other party} are connected for {opportunity title}. Sign in to see contact details and the next steps: {link}” |
| N4 | “A new opportunity fits you” → “{opportunity title} from {organization name} meets your requirements.” | No email |
| N5 | “An opportunity changed” → “{opportunity title}: {what changed, such as ‘the time is now 9:00 am’ or ‘it was paused’}.” | “Change to {opportunity title}” → “Hello {first name}. {opportunity title} from {organization name} changed: {what changed}. Sign in to see the details: {link}” |
| N6 | “A PCC Connect withdrew” → “{first name, or Former PCC Connect} is no longer connected to {opportunity title}.” | “A PCC Connect withdrew from {opportunity title}” → “Hello {organization name}. {first name or Former PCC Connect} withdrew from {opportunity title}. Sign in: {link}” |
| N7 | “Reminder” → “{opportunity title} starts {tomorrow} at {time}.” | “Reminder: {opportunity title} on {date}” → “Hello {first name}. This is a reminder that {opportunity title} is on {date} at {time}. {link}” |
| N8 | “Your organization was {approved, not approved, or sent a question}” → one line with PCC’s note (no contact details) | “Your organization on {product name}” → “Hello {contact first name}. PCC {approved your organization / needs more information / could not approve your organization}. {note}. Sign in: {link}” |
| N9 | “Opportunity ending soon” → “{opportunity title} ends on {end date}.” | “{opportunity title} ends on {end date}” → “Hello {organization name}. {opportunity title} ends on {end date}. Sign in to extend it or mark it filled: {link}” |
| N10 | “PCC changed your content” → “{what}: {removed, restored or corrected} by PCC.” | “PCC changed {what}” → “Hello {first name or organization name}. PCC {removed, restored or corrected} {what}. Reason: {reason}. Questions? Call {phone}. {link}” |
| A1 | — | Confirm your email: “Confirm your email for {product name}” → “Hello {first name}. Please confirm your email: {link}. The link works for 3 days.” |
| A2 | — | Reset your password: “Reset your {product name} password” → “Someone asked to reset the password. If it was you, use this link within 1 hour: {link}. If not, ignore this email.” |
| A3 | — | Administrator invitation: “You are invited to help run {product name}” → “Hello {first name}. PCC invited you as an administrator. Set your password within 1 hour: {link}” |
| A4 | — | Sign-in email change, to the new address: “Confirm your new sign-in email” → “PCC changed your sign-in email to this address. Confirm it within 3 days: {link}”; to the old address: “Your sign-in email is being changed” → “PCC is changing the sign-in email for your account. If you did not ask for this, call PCC at {phone}.” |

**Table AC-4. What happens next (shown with the contact details, SC-V05 and SC-O06).**

| Reader | Text |
| --- | --- |
| PCC Connect | “1. Contact {contact person} with the details above to agree on a time. 2. Ask about anything you need to bring, any training, and any screening the organization requires. PCC does not run background checks or screen anyone. 3. If your plans change, tell the organization and withdraw here.” |
| Organization | “1. Contact {first name} with the details above to agree on a time and place. 2. Do your own screening, training and supervision. PCC does not run background checks or screen anyone. 3. If the opportunity changes or is filled, update it so people are told.” |

### Appendix D. Terms of use and privacy notice (draft)

**These two texts are drafts \[PROPOSED\].** They are written in plain words for the pages SC-P02 and SC-P03. PCC’s board, and a lawyer if PCC chooses, must read and approve them before go-live (L.2, item 10). The periods in the privacy notice are the proposals of Table H-11 and need the board’s agreement (D11b). Text in {braces} comes from Site details.

#### AD.1 Terms of use (SC-P02)

1. **What this site is.** {product name} is a free service of Pitt County Cares (PCC). It helps PCC Connects find PCC Connect opportunities and helps nonprofit organizations find PCC Connects. It does not hire, place or employ anyone.
2. **Who can use it.** PCC Connects must be 18 or older. Organizations must be nonprofit organizations or groups that PCC accepts, and a person who signs up for an organization must be allowed to act for it.
3. **PCC does not screen anyone.** PCC approves an organization only so it can post here. This is a basic approval, not an endorsement. PCC does not check, vet, train or supervise any PCC Connect or organization, and does not run background checks. Each organization is responsible for screening, training and supervising its own PCC Connects, including any background check, which it runs itself after a connection.
4. **Your own judgment.** Decide for yourself whether an opportunity or a person is right for you. Tell PCC if something seems unsafe.
5. **Contact details.** Last names, emails, phone numbers and street addresses are not shown until a PCC Connect and an organization both express interest and a connection is made. Do not put contact details in your profile, mission or opportunity text. Do not use another person’s contact details for anything except the opportunity you connected about.
6. **Be truthful and respectful.** Give true information. Use this site only to offer or find PCC Connect opportunities. Do not use it to sell, advertise, ask for donations or recruit for paid work. Do not post anything unlawful, misleading, discriminatory or harmful. PCC may remove content or deactivate an account that breaks these terms, and will say why.
7. **Your account.** Keep your password private. You can change your details, turn off reminder emails, or delete your account at any time in Account settings. An organization asks PCC to delete its account.
8. **No guarantees.** The site is offered as it is. PCC cannot promise that it is always available, that you will find or fill an opportunity, or that matches suit you. \[A lawyer should review this item.\]
9. **Changes.** PCC may change these terms. The date of the newest version is shown at the top of this page.
10. **Questions.** Call {PCC phone} or email {PCC email}.

#### AD.2 Privacy notice (SC-P03)

1. **What we collect.** *PCC Connects:* name, email, phone (optional), city and ZIP code, date of birth (used once to check that you are 18 or older), your skills, causes, availability and travel distance, two short notes, and whether you are willing to complete a background check if a role requires one. *Organizations:* organization name, mission, city and ZIP code, contact person, email, phone, website, logo, and the opportunities you post. *Everyone:* a password (stored only as a one-way scramble), the times you sign in, and the actions the site records in its activity log.
2. **Who sees what, and when.** Before a connection, an organization sees a PCC Connect’s first name, city, skills, causes, availability and notes, and a PCC Connect sees an organization’s name, mission and opportunity details. Contact details are shown only to the two sides of a confirmed connection, and only while it stays confirmed. Your date of birth and your background-check answer are never shown to anyone. PCC administrators can see what is needed to run the site; the activity log holds codes, never names or contact details. Emails and notices from the site never contain contact details.
3. **How we use it.** To make an account, suggest opportunities, tell you about interests, connections and reminders, keep the site safe, and give PCC counts for its reports. We do not sell or share your information, and we use no advertising, tracking or analytics.
4. **Cookies.** Two small files, both needed for the site to work: `pcc_session` keeps you signed in for up to 12 hours, and `pcc_text` remembers the text size you chose. No consent banner is needed because there are no other cookies.
5. **Services we use.** A web host stores the site’s database and files. An email service sends the emails you ask for. Each receives only what it needs.
6. **How long we keep it.** Notices: 12 months. Activity log: 3 years. Sign-in attempt records: 1 day. Expired administrator invitations: removed after 1 day. Backups: the 14 newest and the first of each of the last 3 months; PCC deletes any downloaded copy after 3 months. Run records of the site’s scheduled jobs hold no personal information and are kept. Logos: while the organization keeps them. Accounts, interests, connections and opportunities stay until you delete your account; a PCC Connect who has not signed in for 24 months is listed for PCC to review, and nothing is deleted automatically.
7. **Your choices.** Change your details at any time. Turn reminder emails off in Account settings. Delete your account: your name, email, phone, ZIP code, date of birth and notes are erased, and what remains is only anonymous counts and history without your details. Organizations ask PCC to do the same. To change your sign-in email, call PCC.
8. **Keeping it safe.** The site uses HTTPS, protects passwords, limits sign-in tries, lets each person see only their own information, and offers two-step sign-in to organizations and requires it for administrators. No system is perfectly safe. Tell PCC at once if you think something is wrong.
9. **Children.** The site is for people 18 or older. Anyone younger cannot finish sign-up and nothing about them is saved.
10. **Questions and changes.** Call {PCC phone} or email {PCC email}. The date of the newest version is shown at the top of this page.

### Appendix E. Sample data, golden matching world and training scenario

**AE.1 Fixtures for the tests (Table K-2).** `flask seed-demo --size small` makes the accounts and opportunities of Table K-2 in a fixed state, with email addresses such as vol.a@example.org and org.a@example.org (never real addresses) and one demo password that the command prints at its end and that must never be used in production. The six fixture ZIP codes 00001 to 00006 are those of Table E-11, loaded from `tests/fixtures/zips_fixture.csv`. **OPP-6** is not created in advance. It is the form values entered in TC-ORG-23: ORG-A, a Saturday-morning event-support opportunity at ZIP 00001, 2 spots, requiring the skill “Event planning”, which VOL-A has and VOL-B does not.

**AE.2 Demo data.** `seed-demo` uses the random seed 4173, so each run makes the same data.

**Table AE-1. Sizes of the demo data.**

| Item | `--size small` | `--size full` |
| --- | --- | --- |
| Administrators | 3 (ADM-1, ADM-2, ADM-N) | 3 |
| PCC Connects | 4 fixtures (VOL-A to VOL-D) | 2,000, about 1,800 with a confirmed email |
| Organizations | ORG-A, ORG-B, ORG-P, ORG-R | 150: 130 approved, 12 waiting, 8 rejected |
| Opportunities | OPP-1 to OPP-5 | 800 in all, of which 500 are active |
| Interests and connections | A few, for the tests | About 10,000 in all |
| Notices | A few | About 50,000 |
| ZIP codes | The six fixture ZIP codes | About 40 invented points around latitude 35.6 and longitude −77.4 |

**AE.3 The golden matching world.** Section E.8 lists a made-up world of five organizations, PCC Connects Jordan, Maya, Luis, Priya and others, with every expected score, order, label and sentence. Two files that the team made carry it in code, so Codex can check its own engine:

- `matching_ref.py` is a small reference implementation of Section E written for clarity, with exact arithmetic.
- `golden_world.py` builds the world of E.8, runs the reference and checks the results with 57 assertions: the distances, the arithmetic cases AR-1 to AR-12, the time cases S4-1 to S4-8, and the orders, hidden items and sentences of the named PCC Connects and organizations. It ends with “ALL ASSERTIONS PASSED”.

The files are stored in the project as `claude/PCC_matching_reference.py` and `claude/PCC_golden_world.py`, and are copied into the repository as `tests/golden/matching_ref.py` and `tests/golden/golden_world.py`. The Codex engine (`app/matching.py`) must give the same results as the reference on the golden world and on 500 random pairs made with seed 4173 (E.9, TC-MAT-23). The files are test material, not part of the site.

**AE.4 Training scenario (about 90 minutes).** For the Site Manager and two administrators, on the demo site.

1. *Look around (10 minutes).* Sign in as an administrator; open Home and read the status card; find Site details and the Backups page.
2. *Approve an organization (15).* Open the approval queue; read ORG-P’s details; ask for more information, then approve it. See what ORG-P receives.
3. *Follow one connection (20).* As VOL-A express interest in an opportunity; as ORG-A accept; see the contact details appear; see the notices both sides receive.
4. *Fix a problem (15).* Remove an opportunity with a reason; restore it; correct a profile that has a phone number in its text.
5. *People and passwords (10).* Deactivate and reactivate a test PCC Connect; invite an administrator; reset a two-step sign-in.
6. *Reports and backup (10).* Run the monthly report; export the PCC Connect list; download a backup.
7. *Questions (10).* Go through the Administrator’s guide and what to do when something looks wrong (I.9).

**AE.5 Where evidence is kept.** `docs/evidence/<test id>/` holds a screenshot, log or timing list for each test that was run. The test’s Evidence column names the folder or the automated test.

## Decision Log

The team answered thirteen questions while preparing this specification. They are team decisions, not client decisions, until Nichole confirms them (AS-1). The “Where used” column says where each one shows up. The letter D has two uses in this document: D1 to D13 are these decisions, and on the Traces lines and in Table N-1 D1 to D9 are the data stores of the DFD.

**Table DL-1. Decisions D1 to D13.**

| ID | Decision | Why | Where used | Confirmed by |
| --- | --- | --- | --- | --- |
| D1 | No in-app messaging. After a connection each side sees the other’s contact details; notices say what happens next | Keeps contact details protected and the build small; the client’s requirement is that contact details stay private until both agree | BR-13, FR-14, Table AC-4, M-1 item 2, M-2 F-2 | Pending (Nichole) |
| D2 | One login for each organization; an administrator changes the sign-in email after checking who is asking | The client’s documents do not say; simplest safe rule | BR-12, FR-01, FR-31, UC-ADM-10, M-2 F-1 | Pending (Nichole) |
| D3 | Administrators edit only the six scoring weights, on one screen, with a log. Editing fields and eligibility rules is future work | The client asked for adjustable weights; free rule editing needs a design the team has not made | FR-17, UC-ADM-02 and UC-ADM-03 (Future), M-2 F-3 | Pending (Nichole) |
| D4 | Six scoring formulas; weights 30/20/15/15/10/10 totalling 100; one decimal, round half up; fixed tie rules; “Score unavailable” listed after ranked results | A score must be explainable and repeatable | Section E, BR-19, BR-20 | Pending (Nichole confirms formulas) |
| D5 | Built-in must-pass checks (age, required credentials and skills, background-check willingness, availability, open, new). An answer that cannot be checked hides the pair and prompts the PCC Connect to finish the profile | One rule for unknown answers | E.2, BR-04 | Pending |
| D6 | Availability overlap with seasons; work mode on-site, hybrid or remote; straight-line distance between ZIP-code centers; a fifth exclusion for “too far” | Free data; no street addresses before a connection | E.2, E.3, M-1 item 7 | Pending (Nichole) |
| D7 | Who sees what before and after a connection (Table C-1); date of birth kept only for the age check; free text that others see refuses emails, phone numbers and links | Contact protection | BR-13, BR-18, I.3, I.4 | Pending |
| D8 | No PCC Connect-hours tracking in release 1 | Out of scope by the client’s requirement 3G | M-1 item 3, M-2 F-4 | Client (requirement text) |
| D9 | Flask and SQLite. Build and demo cost $0. At go-live PCC owns a paid PythonAnywhere plan (about $10 a month). Daily backups | The team cannot pay before the app runs; the client’s budget is under $300 a year | Sections G, L, B.5, NFR-05 | Pending; React and Supabase deviation to Dr. Drake |
| D10 | Nine notification events N1 to N9 (N10 is the owner notice of D11), in-app first and email second; reminders at 8:00 am Eastern the day before; a Withdraw function; Brevo email at go-live | Matches the client’s request for email on sign-ups, acceptances and changes | FR-13, FR-15, FR-24, Appendix C | Pending |
| D11 | One administrator level with strict limits and a reason for every moderation action; recovery steps; deleting an account scrubs it in place; retention periods are proposals for PCC’s board; fixed CSV fields | Accountability without an IT department | FR-18, FR-30, FR-31, FR-38, Table H-10, H-11 | Pending (PCC board for periods) |
| D12 | Prototype D stays the look and flow. Twelve changes where decisions win, ten extras kept, six items dropped, the missing screens added | One interface that matches the requirements | Section F, F.12, BR-17 | Pending |
| D13 | Everyday upkeep on web pages by a PCC Site Manager; routine jobs run by the host; rare jobs written down for a technical helper; three administrator screens and a handoff package | The client has no IT staff | FR-34 to FR-37, NFR-07 to NFR-09, Section L | Pending |

## Change Log

This log lists what this specification changed, added or renamed compared with the team’s other documents, so that those documents can be corrected. Dr. Drake’s rule is that every item exists upstream first (Requirements, then Use Cases, then DFDs, ERDs, Prototype). Where this specification added something, the upstream document must be updated, or the item must be removed here.

### Documents that must change

**Table CL-1. Changes to upstream documents.**

| Document | What must change | Where in this specification |
| --- | --- | --- |
| Requirements Catalog | Add FR-22 to FR-39 and NFR-07 to NFR-12 and BR-12 to BR-20. Reword FR-01 to FR-21 as shown in Section C (each says “Changed by”). Use the NFR numbers 01 to 06 as in the Catalog | Sections C, J |
| Use Cases | Add the 20 new use cases (ORG-06, VOL-07 to VOL-09, CON-07, ACC-01 to ACC-05, ADM-09 to ADM-17 and SYS-01). Rename ORG-03 to “Post PCC Connect Opportunity”, ORG-04 to “Manage Opportunity Postings”, CON-04 to “View Contact Details”, ADM-04 to “Adjust Scoring Weights” and ADM-06 to “Identify Unfilled or Low-Interest Opportunities”. Mark ADM-02 and ADM-03 Future | Section D, use-case index (D.2) |
| Sprint 2 deck and other slides | The deck says 34 use cases; the Catalog has 27 and this specification has 47 (45 in release 1) | D.2 |
| Logical and physical DFD | Add store D9 Backup files; add the sign-in security events logged by processes 1.0 and 2.0; add flows for sub-processes 5.1 to 5.6; the job and backup flows of process 5.6 and 6.0 | G.1, H.11, Table H-13 item 17 and 18 |
| Logical and physical ERD, data dictionary, mapping workbook | The 18 differences of Table H-13 (for example withdrawn interests, `match_score_tenths`, `work_mode`, four new tables and one new view). Notification events E1 to E9 become N1 to N9 | Section H |
| `migration_2.sql` | Replaced by migrations 2 and 3 of Table H-6 | H.8 |
| Prototype D | The changes and dropped items of Table F-12 | F.12 |
| Team data dictionary | NFR-04 is performance and NFR-05 is cost (the dictionary uses them for contact protection and the sign-in limit) | J, note on numbering |
| Feasibility study | The yearly cost figure of about $4,560 is not used; Table L-2 gives about $135 to $145 | L.1 |

### Renames and new words

- Notification events E1 to E9 in the question-and-answer notes are N1 to N9 here (N10 is new) because the DFD workbook uses E1 to E7 for eligibility rules.
- Eligibility checks are numbered G1 to G6 here. G5 holds the old E6 and E7 (open and new); G6 is the old E5 (place) with the added “too far” exclusion.
- Screen and use-case names use *opportunity*, *express interest* and *connect* (BR-17). “Postings” survives only in the Catalog name “Manage PCC Connect Postings”, which is mapped in D.2.

### Additions that go beyond the source documents

These exist only in this specification and need an upstream home or a decision to remove them.

1. The library `segno` (QR code for two-step set-up, drawn on the server). It is the only library added to slice 1 (G.1, I.2).
2. The database objects `invitations`, `job_runs`, `site_settings`, `moderation_actions`, the view `v_PCC Connect_cards`, and the columns `info_received_at`, `name_key` and `submit_key` (H.3).
3. The commands `set-setting` and `restore-backup`, and the option `--size` of `seed-demo` (L.3).
4. The settings and fixed values of Appendix A.
5. The rule that an unconfirmed email cannot express interest or accept (FR-12), and that `expires_on` is required for a weekly opportunity.
6. The password re-entry and limit on the backup download (Table I-2).
7. A 3 MB request limit with a 1 MB logo (G.8).
8. The 403 page for someone else’s item and 404 for a hidden or deleted one (I.1).
9. The HSTS, no-store and no-index headers of Table I-7.
10. The sentence in F.1 that opening a page changes nothing, except the two email links of I.5.
11. The test file layout and the coverage script (K.15).

### Questions that need an answer

Each is written as a proposal that works until someone changes it.

**Table CL-2. Open items by who answers.**

| Who | Item |
| --- | --- |
| Nichole | Confirm D1 to D13, and in particular whether hours tracking can wait (D8) although her October 12 answers asked for simple tracking, optional confirmation by organizations and hours in reports, and whether administrators may stay unable to see dates of birth and background-check answers although she wrote that they view everything. Whether the six scoring formulas and the cut-offs for Excellent, Good and Possible fit are right. Whether distance is straight-line between ZIP centers. What a “fit” with no stated time means. Whether organizations may end a connection. Whether exports may be used for newsletters. The real PCC phone number and email. The oldest phones that must work (the proposal is iPhone with iOS 16 and Android 12 or later). Who adds a link to the site on PCC’s website. The product name. Who the Site Manager and the technical helper are. Who pays for the domain, hosting and email at go-live |
| Dr. Drake | The use of Flask and SQLite instead of React and Supabase. The reading of NFR-03 as “protected while stored” without encrypting the database. The 34, 27 and 47 use-case counts. The bug-fix window after go-live (30 days proposed) |
| PCC board | The retention periods of Table H-11. The Terms and Privacy drafts of Appendix D. The wording “Approved by PCC — a basic approval, not an endorsement”. How an organization’s identity is checked by phone. Whether administrator notes in the activity log are acceptable |
| Team | The matching details marked \[PROPOSED\] in Section E: haversine radius and rounding, a failed check outranking an undecidable one, silent handling of G5, the Eastern wall-clock reading of times with no daylight-saving adjustment, weekly opportunities judged by the first occurrence, age counted on the start date, the singular hidden footer, bars hidden when the score is unavailable, the amber accent colour, 44-pixel targets, the reading level, list lengths of 25 and 50 a page, an organization name with ZIP as the duplicate test, deleted accounts shown under “All”, the N9 three-day reminder, the 24-hour reminder lead, the cookie-copy limit, and the monthly care of L.5 |

## Final Review Checklist

This list records the checks made on this document before it was handed in. Each line says how the check was made and how it came out. Most checks were made by a script, `PCC_spec_checks.py`, which is stored in the project (`claude/PCC_spec_checks.py`). It uses only the Python standard library, reads the Markdown export of the two tabs of this document and changes nothing. To repeat the checks, export both tabs as Markdown and run `python3 -I PCC_spec_checks.py tab1.md tab2.md`. The numbers below are those of the run on the final text.

The Result column uses three words. **Done** means the check came out right the first time. **Done after fixes** means the check found errors, they were corrected, and the check was run again. **Open** means the check cannot be finished yet, or it found something that needs an answer; every Open line is carried to Table CR-6.

**Table RC-1. Final review checklist.**

| No. | Check | How it was done | Result |
| --- | --- | --- | --- |
| 1 | Every part the course asks for is present | The script looks for Sections A to N, the Appendices, the Decision Log, the Change Log, this checklist and the Final Consistency Report | Done |
| 2 | Every number, table and section that is cited exists and is the right one | The script looks for the definition or heading of every AC, FR, NFR, BR, UC, TC and UI number, table and section named in the text. Citations of tables and of requirement numbers in running text were also read against what they point at. Five table references were wrong (Table D-2 three times, Table E-3 twice) and three requirement numbers named Copy an opportunity as new (FR-28) where Moderation (FR-18) was meant. All were corrected and the script was run again | Done after fixes |
| 3 | Every number is defined once | The script counts the definitions: 276 acceptance criteria, 39 functional requirements, 12 non-functional requirements, 20 business rules, 16 interface rules, 47 use cases, 45 screens, 320 tests and 124 table captions. None is defined twice | Done |
| 4 | Nothing is left unfinished | The script searches for unfinished-work marks and unfilled template tags: none is found | Done |
| 5 | Every test can be carried out | The script checks the 320 test rows: all nine cells are filled (ID, requirement, feature and type, preconditions, inputs and steps, expected result, actual, result, evidence), and the numbers are unique and run without a gap in each of the 12 areas | Done |
| 6 | No test is marked as passed | The script reads the Actual, Result and Evidence cells: all 320 read —, Not run and —. None of the tests has been run, so no result exists | Done |
| 7 | The tests include exceptions and security cases, not only normal cases | The script reads the type written in the Feature cell of each test: 174 tests are of exceptions to the normal rules (invalid, edge, failure or permission), 78 are security, permission or privacy tests (46 of them in TC-SEC), and 54 test the normal case only. The groups overlap | Done |
| 8 | Every requirement is named by at least one test | The script checks 276 of 276 acceptance criteria, 39 of 39 functional requirements, 12 of 12 non-functional requirements, 20 of 20 business rules and 16 of 16 interface rules. The first run found seven gaps; Table K-16 closes them | Done after fixes |
| 9 | Requirements and use cases are linked the same way in every place | The script compares four places: the Traces line of each requirement (Section C), the Requirements line of each use case (Section D), the use-case index (D.2) and Table N-1. They disagreed at first and were corrected in 14 Traces lines, 12 use-case lines, 18 index rows and 14 rows of Table N-1. They now agree; only the two future use cases, UC-ADM-02 and UC-ADM-03, appear in the index alone | Done after fixes |
| 10 | Traces lines and Table N-1 agree on processes, stores, tables and screens | The script compares the 39 Traces lines with the 39 rows of Table N-1. It found four differences (FR-05, FR-08, FR-30, FR-31), which were corrected. The table invitations and the view v\_PCC Connect\_cards were named on no Traces line and were added (FR-31, FR-05) | Done after fixes |
| 11 | No link in the chain is empty | The script checks the 39 rows of Table N-1: no cell is empty | Done |
| 12 | Everything that is built is traced | The script checks that all 23 tables and views, all 45 screens, the data stores D1 to D9 and the processes 1.0, 2.0, 3.0, 4.1 to 4.5, 5.1 to 5.6 and 6.0 appear in Table N-1 | Done |
| 13 | Data flows are traced by number | The script finds 35 of the 81 data flows of the DFD (F01 to F81) cited by number on Traces lines. The chain asked for by Dr. Drake runs through processes and data stores, and all of them are covered, but 46 flows are not cited | Open |
| 14 | The worked examples are right | `PCC_matching_reference.py` applies the rules of Section E to the sample data of `PCC_golden_world.py` (both stored in the project under `claude/`). The program runs 57 checks (37 assert statements, some inside loops) and all pass. The 159 rows of the tables of E.8 were compared with what the program prints: all 159 are identical and the program prints no row that the document lacks | Done |
| 15 | The money adds up | Table L-2: $120 for the host plus $15 to $25 for the domain is $135 to $145 a year. The client’s limit is $300, so the room is at least $155 | Done |
| 16 | Source labels are counted | The script counts the labels on statements: client 48, course 6, team decision 88, team document 72, proposed 133, assumption 10; 357 in all (the label table and the sentences that explain a label are not counted) | Done |
| 17 | Required wording is respected | The script reads every text in curly double quotes (1,471 strings) against the words that BR-17 and Appendix C forbid. It finds 16 hits, and each one quotes old wording or states the rule | Done |
| 18 | Every decision is used and can be traced | The script checks that each of D1 to D13 appears in the body (the least used appears 20 times) and that every reference in the Where used column of Table DL-1 exists | Done |
| 19 | Differences from the team’s other documents are listed | Table F-12 (20 differences from Prototype D), Table H-13 (18 differences from the physical ERD and migration) and Table CL-1 (9 upstream documents) were written from the source files and are summarized in the Final Consistency Report | Done |
| 20 | The specification agrees with what Nichole and Dr. Drake wrote | Her two documents and his instructions were read against the specification; Tables CR-2 to CR-4 give the result for each line. The lines that differ are carried to Table CR-6 | Done |
| 21 | Open questions are collected | Table CL-2 groups the questions by who answers (Nichole, Dr. Drake, the PCC board, the team). The 133 proposals and 10 assumptions are grouped there, not listed one by one | Open |
| 22 | What cannot be shown yet is stated | No test of Section K has been run (all 320 read Not run). `scripts/check_coverage.py` and `app/matching.py` do not exist yet, so the coverage check was made with `PCC_spec_checks.py` and the engine rules were checked with `PCC_matching_reference.py`. The prices of Table L-2 are assumptions. The Terms and Privacy drafts of Appendix D have not been read by the PCC board or a lawyer. No test times the About 3 minutes that the posting screen shows | Open |

Nothing in this list says that the system works, because no part of Section K has been run. The list says that the specification is complete, agrees with itself and can be traced, and it says where it does not.

## Final Consistency Report

This report compares the specification with each document it has to agree with, and says where it does not. It was written after the checks of Table RC-1 and uses only what those checks found. Four words give the result. **Met** means the specification does what the line asks. **Partly met** means it does part of it, and the text says what is missing. **Differs** means the specification does something else, and a question is asked. **Left for later** means the source itself puts the item in a later phase.

**The coverage check on the final text.** Section N.1 promises that the run of the check on the final text is recorded here. The check of K.15 was made with `PCC_spec_checks.py`, because `scripts/check_coverage.py` is not built yet. On the final text it reports that the 320 tests name all 276 acceptance criteria, all 39 functional requirements, all 12 non-functional requirements, all 20 business rules and all 16 interface rules, that Table N-1 agrees with the Traces lines of Section C and with the use cases of Section D, and that it finds no problem (Problems found: 0). It also reports what it cannot settle: only 35 of the 81 data flows are cited by number (Table RC-1, line 13). When `scripts/check_coverage.py` exists, its run replaces this paragraph.

### Agreement with each source

Table CR-1 has one line for each source. The tables after it give the detail for Nichole’s two documents and for Dr. Drake’s instructions.

**Table CR-1. Agreement with each source.**

| Source | Agrees | Differs | What the specification did |
| --- | --- | --- | --- |
| Nichole, Customer Requirements (September 19) | Every line of her Sections 3A to 3F and the measures of her Section 4 are met (Table CR-2) | No line conflicts. Two are met only in part: no test times a posting, and misuse for sales or recruitment is stopped by the terms and by moderation, not by a check | Her words come first in the order of authority (Section A). Every rule carries a source label, and the points she has not decided are in Table CL-2 |
| Nichole, Sprint 2 answers (October 12) | The three user types; what each may see, add, edit and delete; what each side sees before and after a connection; 18 and over; two-step sign-in required for administrators, optional for organizations and not required for PCC Connects; a budget under $300 a year; her top three features; phones and accessibility; email notices when someone signs up, is accepted or an opportunity changes | Hours: she asked for simple hours tracking, optional confirmation of hours by organizations, hours in reports and a report for grants, and release 1 has none (D8). Administrators: she wrote that they view everything, and they never see a date of birth or a background-check answer | Kept both team decisions, stated the first conflict in B.2 and the second in Table C-1, and asked her in Table CL-2 |
| Dr. Drake: October 26 feedback, Sprint 4 deliverables, November 7 announcement | One source of truth in the order he gave; nothing downstream without an upstream home; testable cases, exceptions, security requirements and defined expected results; all earlier documents used; a decision log and a change log | The stack is Flask and SQLite, not the React and Supabase of the course description. The Sprint 4 list names an AI decision log, and this document has a Decision Log and a Change Log | Asked him in Table CL-2 (stack, reading of NFR-03, use-case counts, bug-fix window). This is one member’s draft: the team still compares drafts and compiles the master (Next steps) |
| Requirements Catalog (November 7) | FR-01 to FR-21, NFR-01 to NFR-06 and BR-01 to BR-11 keep their numbers; FR-09 is unchanged | 20 of the 21 requirements carry a Changed by line. Added: FR-22 to FR-39, NFR-07 to NFR-12 and BR-12 to BR-20 | Table CL-1 says what the Catalog must gain |
| Use Cases (November 7) | The 27 Catalog use cases keep their IDs, priorities and flow numbers | 20 new use cases; five renamed (ORG-03, ORG-04, CON-04, ADM-04, ADM-06); UC-ADM-02 and UC-ADM-03 move to Future. The Sprint 2 deck says 34 use cases, the Catalog 27, this document 47 | Table CL-1; the counts are asked of Dr. Drake in Table CL-2 |
| DFDs (November 7, logical and physical) | Processes 1.0 to 6.0 with their sub-processes, the stores D1 to D8 and the flow numbers F01 to F81 are used as named | One new store (D9 Backup files); sign-in security events logged by processes 1.0 and 2.0; flows for sub-processes 5.1 to 5.6 and for jobs and backups | Table CL-1 and Table H-13 (items 17 and 18) say what to add. Only 35 of the 81 flows are cited by number (Table RC-1, line 13) |
| ERDs, mapping workbook, data dictionary and `migration_2.sql` (November 7) | The 16 tables and 2 views of the physical ERD are the base | 18 differences (Table H-13): 20 tables and 3 views (four new tables and one new view), withdrawn interests, `match_score_tenths` in place of a whole-number score, `work_mode`, and more. `migration_2.sql` is replaced by migrations 2 and 3 (H.8). The team’s data dictionary numbers NFR-04 and NFR-05 differently | Table CL-1 lists the changes the files must take |
| Prototype D | It is the selected interface; anything not listed in Table F-12 is built as drawn | 20 differences (Table F-12), for example the sign-in screens, the ZIP code at sign-up, the wording rules, no chat and the added administrator screens. The counts in D12 (twelve, ten, six) cannot be rebuilt from the 20 rows | Table F-12 is the list to build from; the D12 counts are carried to Table CR-6 |
| Slice-1 application (96 tests) | It is the starting point: accounts, profiles, two-step sign-in and its 96 tests stay (TC-NFR-14) | Migration 1 and the built behavior change in places: new columns on users and on both profile tables, and the activity log holds identifiers only (Table H-13, items 9, 10, 11 and 16) | The code is not a source of truth; it shows what exists. Section F marks each built screen as built or rework |

### Nichole’s Customer Requirements of September 19

Each line is one requirement from her document, in her order. Her Section 3 lists the functions, Section 4 what the system must achieve, Section 5 the limits and Section 6 the feasibility notes. Her words are shortened and in italics. The third column names the places in this document where the line is met.

**Table CR-2. Her September 19 requirements, one by one.**

| No. | Her words | Where met | Result |
| --- | --- | --- | --- |
| 1 | 3A · *Create an organization profile: mission, cause areas, location, contact person, logo, website* | FR-01, FR-02; SC-P09, SC-O05 | Met |
| 2 | 3A · *Post a PCC Connect need with a structured form rather than free text: role type, skills or credentials, time commitment, dates, days and times, location and whether remote is possible, number of PCC Connects, minimum age, background check* | FR-03, FR-10; SC-O04; Appendix B | Met |
| 3 | 3A · *Review PCC Connects whose profiles match the posted need, and express interest in the ones that fit* | FR-05; SC-O03 | Met |
| 4 | 3A · *Manage postings: edit, pause, mark as filled, and set an expiration date so stale listings drop off* | FR-03, FR-04, FR-29; SC-O02 | Met |
| 5 | 3B · *A profile with four dimensions: what they like to do, are willing to do, can do (skills, expertise, certifications, languages, physical capability) and when they are available (days, times, season, one-time or ongoing, in person or remote, travel radius)* | FR-06, FR-07, FR-10; SC-P08, SC-V07; Appendix B | Met |
| 6 | 3B · *A personalized, ranked set of opportunities, one at a time as cards, answered with I’m interested or Not for me* | FR-08; SC-V02 | Met |
| 7 | 3B · *Save opportunities for later and see a list of connections already made* | FR-09, FR-14; SC-V03, SC-V04 | Met |
| 8 | 3C · *Score each pairing on skill overlap, role-type willingness, cause interest, schedule availability, commitment level and distance, then rank results for both sides* | FR-05, FR-08, FR-11; Section E (S1 to S6) | Met |
| 9 | 3C · *Rules-based and transparent, with weights that PCC can adjust; no black box; no machine learning* | Section E; FR-17, FR-27; BR-19 | Met |
| 10 | 3C · *Filter out ineligible pairings outright (age, required credential, required background check, availability conflict)* | FR-11; E.2 (G1 to G6) | Met, with additions: G5 (open, and not yet answered) and G6 (place, including too far) go beyond her four (D5, D6) |
| 11 | 3D · *A connection only on mutual interest; no contact information visible to either party before that point* | FR-12, FR-14; BR-07, BR-08, BR-13; Table C-1 | Met |
| 12 | 3D · *On connection, both parties are notified by email and in the app and can message each other or see released contact details* | FR-13 (N3), FR-14 | Met with her second choice: contact details are released and there is no messaging (D1) |
| 13 | 3D · *Notifications for new matching opportunities, new interested PCC Connects and upcoming commitments* | FR-13 (N4, N1, N7), FR-15, FR-25 | Met |
| 14 | 3E · *Approve and verify organizations before their postings go live; moderate profiles and content* | FR-16, FR-18; BR-02; SC-A02, SC-A03, SC-A10 | Met. The approval is a basic one and PCC vets no one (BR-15) |
| 15 | 3E · *View needs that receive no interest, so PCC can step in and recruit directly* | FR-19; SC-A04 | Met |
| 16 | 3E · *Report on organizations, PCC Connects, needs posted, connections made and roles filled* | FR-20; SC-A05 | Met |
| 17 | 3F · *Mobile-first and fully usable on a phone; accessible (WCAG 2.1 AA) and readable for older users* | NFR-10; F.4; UI-01 to UI-16 | Met |
| 18 | 3F and 4 · *A PCC Connect completes a usable profile in under ten minutes (roughly ten minutes or less in her Section 4) and immediately sees relevant, ranked opportunities* | NFR-01; AC-06.8; FR-08 | Met in the text (10 minutes or less). The stopwatch trial TC-NFR-01 has not been run |
| 19 | 3F · *Professional tone, never social or romantic; express interest, connect and opportunity used consistently* | NFR-11; BR-17; Appendix C; TC-UI-17 | Met |
| 20 | 3F · *Privacy by default; clear terms of use; a statement that PCC does not screen or vet PCC Connects or organizations* | NFR-02; BR-13, BR-15; Section I; Appendix D | Met. The Terms and Privacy pages are drafts |
| 21 | 3G · *PCC Connect hour logging and service-hour verification letters (future phase, out of scope for Fall 2026)* | B.2; D8; M.2 | Left for later, as she wrote. Her October 12 answers ask for simple hours tracking (Table CR-3) |
| 22 | 3G · *Feedback and ratings, no-show tracking, background-check vendor integration, calendar sync, native apps, organization analytics, group sign-ups, event check-in, donation features (future phase)* | B.2; M.2 | Left for later, as she wrote |
| 23 | 4 · *An approved organization can post a need and receive at least one qualified, interested PCC Connect without PCC staff stepping in* | A.6; FR-03, FR-05, FR-12 | Met by design. It can be shown only with real use, once PCC Connects exist (AS-5) |
| 24 | 4 · *Matches are genuinely relevant; irrelevant matches are the fastest way to lose both sides* | Section E; FR-11; BR-04 | Met by design |
| 25 | 4 · *Mutual interest reliably produces a connection: both parties notified, able to communicate, and the connection recorded* | FR-12, FR-13, FR-14 | Met |
| 26 | 4 · *Every connection and placement is logged and reportable without manual tallying* | FR-12, FR-20 | Met |
| 27 | 4 · *It works on a phone with no training for a first-time PCC Connect* | NFR-10; TC-NFR-15 | Met by design. The test has not been run |
| 28 | 4 · *No new privacy or liability exposure: contact information protected until mutual interest, minors handled, terms state PCC’s role* | NFR-02, NFR-06; BR-03, BR-13, BR-15 | Met |
| 29 | 4 · *Organizations keep listings current: the system must prompt, expire and remind* | FR-04, FR-29 | Met |
| 30 | 5 and 6 · *Prefer open-source, free-tier or donated services; the yearly cost after December matters more than the cost to build; free to PCC Connects and to partner organizations* | NFR-05; D9; Table L-2 | Met. The prices of Table L-2 are assumptions |
| 31 | 5 · *The MVP of Question 3 is the target; future-phase items are deferred; avoid scope creep toward hour tracking, event management or donations* | B.2; Section M | Met |
| 32 | 5 · *No in-house IT: a simple, documented stack; a user manual and an administrator manual; accounts, hosting, domain and source code handed to PCC* | NFR-07; AS-2, AS-6; L.6, Table L-4 | Met |
| 33 | 5 · *Two-sided launch: seed a first cohort of partner organizations and live needs before opening PCC Connect registration broadly* | AS-5; L.1 step 11 | Met as a launch step. It depends on PCC doing it |
| 34 | 5 · *Sensible data handling, retention limits and a privacy policy; registration restricted to 18 and over; terms say organizations do their own screening and supervision* | FR-38; Table H-11; BR-03, BR-15; Appendix D | Met. The retention periods are proposals for the PCC board |
| 35 | 5 · *Prevent misuse of the platform for solicitation, sales or recruitment unrelated to PCC Connecting* | Appendix D (AD.1 item 6); FR-18 | Partly met. The terms forbid it and an administrator can remove content; only contact details in text are checked automatically (BR-18) |
| 36 | 5 · *If posting a need takes more than a few minutes, organizations will go back to calling PCC* | SC-O01 and SC-O04 show About 3 minutes | Partly met. No test times a posting |
| 37 | 5 · *Work well on older phones and modest connections; meet accessibility standards; keep a non-digital path* | NFR-04, NFR-10; Table J-2; the Call PCC bar (AC-39.1) | Met |
| 38 | 5 and 6 · *Reachable from PCC’s website and promotable through its email and social channels without duplicate data entry; export PCC Connect and connection data for newsletters and reporting* | AS-5; FR-21 | Met. Whether exports may be used for newsletters is asked of Nichole (Table CL-2) |
| 39 | 6 · *Not a donor database, accounting system or event-management system* | A.7 item 6; B.2 | Met |

### Nichole’s answers of October 12

Her Sprint 2 answers reply to the team’s questions on technology, cost, users, privacy, age and security, and priorities. Where an answer differs from her September 19 document or from a team decision, the Result says so.

**Table CR-3. Her October 12 answers, one by one.**

| No. | Her answer | Where met | Result |
| --- | --- | --- | --- |
| 1 | Technology · *Very comfortable with technology; a partner IT company can support if needed; the board assigns someone to manage the application; a short handoff session and written instructions would be great* | A.4; AS-6; NFR-07; L.6 and Table L-4 (guides, a session of about 90 minutes, 30 days of bug fixes) | Met |
| 2 | Cost · *Under $300 a year if possible; free or non-profit discounts strongly preferred* | NFR-05; B.3; Table L-2 ($135 to $145 a year) | Met. The prices are assumptions |
| 3 | Benefits · *Hours saved on manual matching and follow-up; faster matches; one central record of PCC Connects, partners and activities; easier reporting of PCC Connect numbers and hours for grants and funders* | A.2, A.6; FR-20; FR-21 | Partly met: PCC Connect numbers yes, hours no (D8) |
| 4 | Other interested parties · *Donors and grant funders, the Chamber team* | A.4; FR-20 (counts only, no personal details) | Met |
| 5 | Users · *The three user types are correct* | A.4; Section I.1 | Met |
| 6 | PCC Connects · *View open opportunities and their own history; add and edit their own profile, interests and availability; sign up for or withdraw from opportunities; delete their own account* | FR-07, FR-08, FR-09, FR-14, FR-24, FR-30 | Met |
| 7 | Organizations · *View their own opportunities and limited profiles of interested PCC Connects; add and edit their organization profile and opportunities; accept or decline PCC Connects; close or remove their own opportunities* | FR-02, FR-03, FR-04, FR-05, FR-12 | Met |
| 8 | Organizations · *Optionally confirm PCC Connect hours* | B.2; D8; M.2 | Differs. Release 1 has no hours; asked in Table CL-2 |
| 9 | Administrators · *View everything* | A.4; the note under Table C-1; Section I.1 | Differs in part. Administrators see account details and all content, but never a password, a two-step secret, a date of birth or a background-check answer; asked in Table CL-2 |
| 10 | Administrators · *Approve new partner organizations before they can post; edit or remove any listing or user when needed; manage categories and settings* | FR-16, FR-17, FR-18, FR-30, FR-31, FR-32, FR-36 | Met |
| 11 | Administrators · *Run reports (PCC Connects, matches, hours)* | FR-20; SC-A05 | Partly met: reports on organizations, PCC Connects, opportunities, connections and filled roles; no hours (D8) |
| 12 | Privacy · *Before they connect, PCC Connects see the organization name, mission, opportunity details, general location and time commitment* | Table C-1 | Met |
| 13 | Privacy · *Before they connect, organizations see the PCC Connect’s first name, skills and interests, availability and general area; no contact information* | Table C-1 | Met. The match score, fit label and city are shown too; the ZIP code is not |
| 14 | Privacy · *After they agree, both sides see full name, email and phone number; a full street address only if the opportunity requires it* | FR-14; Table C-1; AC-03.6 | Met. The organization ticks Share address after connecting |
| 15 | Age · *18 and over is an official requirement* | BR-03; FR-06; NFR-06 | Met |
| 16 | Security · *Two-step sign-in required for administrators, optional for organizations, not required for PCC Connects* | FR-23; SC-P05, SC-S03 | Met |
| 17 | Top three features · *PCC Connect sign-up and profiles; organizations posting opportunities; matching and connecting, with email notifications to both sides* | FR-06, FR-07, FR-03, FR-08, FR-12, FR-13 | Met |
| 18 | Must include · *Works well on phones; readable fonts and screen readers* | NFR-10; F.4; UI-01 to UI-16 | Met |
| 19 | Must include · *Email notifications when someone signs up, is accepted, or an opportunity changes* | FR-13 (N1 to N3, N5) | Met |
| 20 | Must include · *A simple way to track PCC Connect hours and export a report for grants* | FR-20 and FR-21 give counts and exports without hours; hours wait (B.2, D8) | Differs. Asked in Table CL-2 |

### Dr. Drake’s instructions

The lines below come from his October 26 feedback, the Sprint 4 deliverables and the November 7 announcement. His words are shortened and in italics.

**Table CR-4. His instructions, one by one.**

| No. | His instruction | Where met | Result |
| --- | --- | --- | --- |
| 1 | October 26 · *One source of truth in the order Requirements, Use Cases, Logical DFD, Logical ERD, Prototype, Physical DFD, Physical ERD; what exists only downstream is added upstream or removed* | The order of authority in Section A; Table CL-1 says what each upstream document must gain; the Additions list of the Change Log names the 11 things that exist only here | Followed in this document. The upstream updates are still to be made (Table CR-6) |
| 2 | Sprint 4 · *A working system that can run a training session* | G.9 (build order); L.6 and Table L-4; Appendix E (a training session of about 90 minutes); the slice-1 application is the starting point | Not part of this document. The system is to be built from it |
| 3 | Sprint 4 · *The specification with documented test cases and their results* | Section K: 320 tests, each with preconditions, steps and expected result; Actual, Result and Evidence are empty by design | Partly met. The cases are written; results cannot exist before the tests are run |
| 4 | Sprint 4 · *An AI decision log and a change log* | The Decision Log (Table DL-1) and the Change Log (Tables CL-1 and CL-2) | Partly met. The Decision Log holds the 13 team decisions; whether a separate AI decision log is expected is for Dr. Drake to say |
| 5 | November 7 · *A specification clear enough to build the whole system with one prompt: testable cases, exceptions to normal rules, security requirements, cleanly defined expected results* | 320 tests, 174 of them of exceptions; Section I and 46 TC-SEC tests; an expected result in every test; the worked examples of E.8, reproduced by a program | Met |
| 6 | November 7 · *Use all previous documents: the requirements catalog, the physical DFDs and ERDs, the interface diagram, the use cases* | Table CL-1 compares nine upstream documents; Section F follows Prototype D | Met |
| 7 | November 7 · *Do not assume; ask questions about anything unclear or contradictory* | Thirteen questions were put to the team and answered (D1 to D13). Points still unanswered are written as proposals or assumptions and listed in Table CL-2 | Met |
| 8 | November 7 · *Each member writes a specification; the team compares them and compiles a master* | This document is one member’s draft | Not yet. The team does this next (Next steps 1 to 3) |
| 9 | November 7 · *Add the master to the project sources, use a shared GitHub repository, ask Codex to plan the build, then follow the plan* | Next steps 3, 5 and 6 | Not yet. The team does this next |
| 10 | Course tools · *Codex writes the code and GitHub stores it; the project description also lists React and Supabase* | Section G uses Flask, Python, Jinja2 and SQLite (D9); B.3 raises the deviation | Differs. Asked of Dr. Drake in Table CL-2 |

### What the final review changed

The final review corrected the points below in this document. The Change Log (Table CL-1) lists what other documents must change; this list is only about this document.

**Table CR-5. Changes made by the final review.**

| No. | What changed | Why | Where |
| --- | --- | --- | --- |
| 1 | Five table references were corrected (Table D-2 three times, Table E-3 twice) | They pointed at the wrong table | Throughout the document |
| 2 | Requirement-to-use-case links were made the same in four places: 14 Traces lines, 12 use-case lines, 18 rows of the use-case index and 14 rows of Table N-1 | The four places disagreed | Sections C, D and N |
| 3 | Traces lines and Table N-1 were made to agree for FR-05, FR-08, FR-30 and FR-31; the table invitations and the view v\_PCC Connect\_cards were added to the Traces lines | A table and a view were named on no Traces line | Section C and Table N-1 |
| 4 | The text of N.1 and K.16 was made exact: Tables N-2 and N-3 list the main tests and are not rebuilt in full by the script, and the first coverage run used the authoring script | The text said more than was true | N.1 and K.16 |
| 5 | Three citations of FR-28 became FR-18 (Table I-1, I.4, Table I-8), and the requirements listed for BR-18 became FR-01, FR-02, FR-03, FR-06 and FR-18 | FR-28 is Copy an opportunity as new; Moderation is FR-18; the mission at registration (FR-01) and the administrator’s correction (FR-18) must also keep BR-18 | Sections C, I and N |
| 6 | Table CL-2 now asks Nichole about hours tracking and about the administrators’ view | Her October 12 answers differ from D8 and from Section I.1 | Table CL-2 |
| 7 | A sentence says that the letter D means data stores on Traces lines and in Table N-1 and decisions elsewhere | The letter had two uses | N.1 and the Decision Log |
| 8 | A sentence says that the counts in D12 cannot be rebuilt from Table F-12 | The counts differ from the 20 rows, and the decision itself is the team’s to change | F.12 |
| 9 | This checklist and this report were written, and the script and the two worked-example programs were stored in the project | They were required, and a check that cannot be repeated is worth little | The end of this document; `claude/PCC_spec_checks.py`, `claude/PCC_matching_reference.py`, `claude/PCC_golden_world.py` |

### What is still open

Each item is written as a proposal that works until someone changes it (Table CL-2). One of them, the stack, would change what Codex builds if Dr. Drake does not accept it, so it should be answered before the build starts.

**Table CR-6. Open items.**

| No. | Item | Who answers or acts | Where recorded |
| --- | --- | --- | --- |
| 1 | Flask and SQLite instead of React and Supabase | Dr. Drake, before the build starts | B.3; D9; Table CL-2 |
| 2 | The reading of NFR-03 as protected while stored, without encrypting the database | Dr. Drake | I.5; Table CL-2 |
| 3 | The use-case counts: 34 in the Sprint 2 deck, 27 in the Catalog, 47 here | Dr. Drake | D.2; Tables CL-1 and CL-2 |
| 4 | Whether a separate AI decision log is expected besides the Decision Log and the Change Log | Dr. Drake | A.6; Table CR-4 |
| 5 | The bug-fix window of 30 days after go-live | Dr. Drake and Nichole | L.6; Table CL-2 |
| 6 | Hours: tracking, confirmation by organizations, hours in reports and a grant report (her October 12 answers) against D8 and her September 19 Section 3G | Nichole | B.2; M-2 F-4; Table CL-2 |
| 7 | Administrators who view everything, against the limits on dates of birth and background-check answers | Nichole | Table C-1; I.1; Table CL-2 |
| 8 | Confirmation of the 13 team decisions D1 to D13 | Nichole | Table DL-1; AS-1; Table CL-2 |
| 9 | The retention periods, the Terms and Privacy drafts, the words Approved by PCC, the identity check by phone and the administrator notes in the log | The PCC board | Table H-11; Appendix D; Table CL-2 |
| 10 | The prices of Table L-2, to be confirmed when the accounts are made | PCC, with the technical helper | L.1; Table L-2 |
| 11 | The 133 proposals and 10 assumptions, grouped by who answers | The team, and Nichole where a proposal touches her requirements | Table CL-2 (grouped, not one by one) |
| 12 | The upstream documents to update, or the additions to remove | The team | Table CL-1; the Additions list of the Change Log |
| 13 | 46 of the 81 data flows are not cited by number, and the DFD needs the flows of Table H-13 items 17 and 18 | The team | Table RC-1, line 13; Table H-13 |
| 14 | The counts in D12 (twelve, ten, six) cannot be rebuilt from the 20 rows of Table F-12 | The team | F.12; Table DL-1 |
| 15 | No test times a posting, although the posting screens show About 3 minutes: add a timed trial or remove the words | The team | SC-O01; SC-O04; Table CR-2, line 36 |
| 16 | No test has been run, and `scripts/check_coverage.py` and `app/matching.py` are not built | The team, with Codex | K.15; G.3 |
| 17 | This is one member’s draft; the team must compare drafts and compile the master | The team | Next steps 1 to 3 |

### Next steps

These follow Dr. Drake’s process of November 7.

1. Compare this draft with the other members’ drafts, starting with the 13 decisions (Table DL-1) and the points of Table CL-2, and write down every difference.
2. Get the answers of Table CL-2: from Nichole (the decisions, hours tracking, the administrators’ view), from Dr. Drake (the stack, NFR-03, the counts, the bug-fix window) and from the PCC board (retention, Terms and Privacy, wording, the identity check).
3. Compile the master specification from the drafts and the answers, record the answers in the Decision Log, and add the master to the Codex project sources together with `PCC_matching_reference.py` and `PCC_golden_world.py`.
4. Update the upstream documents of Table CL-1 (Requirements Catalog, Use Cases, DFDs, ERDs and workbooks, Prototype D), or remove the additions of the Change Log that nobody wants.
5. Put the slice-1 code in the shared GitHub repository, with access for every member, as the first commit.
6. Ask Codex to plan the build from the master specification (the build order is in G.9), then follow the plan. Writing `scripts/check_coverage.py` and `app/matching.py` is part of it.
7. Run the tests of Section K as each part is built, and fill in the Actual, Result and Evidence cells only from what was run (AE.5 says where the evidence is kept).
8. Finish the go-live list of L.2 before any PCC Connect is invited.
