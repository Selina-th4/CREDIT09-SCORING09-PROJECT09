# PHASE 9 registered protocol

**Status:** Version 1, final text for commit (final-01), built in turn 2B of the session "Phase 9 Step 9.0" on 2026-11-28 (STEP 9.0 Pha 4) by one script from `protocol-phase9-draft-02.md` (1e18ea4d3d7ac25381482cd7ceea612041f1e2e171dcd5735ae39d3153284094) with only this status line and cells P9-7 and P9-8 of section 14, filled by the Owner's answers of 17:01 on 2026-11-28 (turn 2B message, relayed by the advisory session). Draft 02 was built from draft 01 (449c4503059d575ca347a96bdc6033d8f323f5e929ff61ee6bd79d265a1021df) with the Owner's decisions of 16:44 on 2026-11-28 on the independent review `review-p90-report-draft-01.md` (93c294538ef08adf644ff27a1c55ed6e6b0b6614a6be747ebb28d83bbb9099c6, PASS WITH FINDINGS: 8 MATERIAL, 16 MINOR, 5 NOTE) and the texts in force at commit 37d9188 (PHASE 8 closed, tag `phase8-closed`); every change is listed in `changes-p90-02.md`. Approved by the Owner by the commit of this text as `protocol-phase-9.md` in the roadmap plans folder with row OD-P9-2 of the PHASE 9 contract (AG-P9-0), before any PHASE 9 code. Every value that belongs to the Owner is a named cell of section 14. No measured value, no count of the data, no cut point, no output of the locked entry and no hash of row OD-P4-6, of row OD-P5-14, of row OD-P7-7, of the run manifest or of a file under `artifacts/` appears here.

The evaluation data opened once in PHASE 4 is never read in PHASE 9.

Labels: [SOURCE] read in a committed or named record; [INFERENCE] reasoning to be checked; [UNVERIFIED] to be shown by a read, a test or the Owner.

## 1. Status, version and change rule

Registered at AG-P9-0 as version 1. Any later change is an amendment: a new version with its own `OD-P9-n` row approved by the Owner, committed before the code it affects; a change of a rule after a result it governs is known is refused, except a correction that changes no rule, gate or test and is recorded as such. **M1** at the start of every Pha: branch `main`; HEAD equal to origin/main; tracked tree clean or exactly as the STEP message states; `plan.md` and the PHASE 4 to PHASE 7 protocols against their registered values; the PHASE 8 protocol at HEAD against row OD-P8-6; `docs/api-contract.md` against row OD-P8-10 (or the `OD-P9-n` row that takes a later version, section 2); `docs/business-labels-vi.md` against the token of row OD-P8-7; this protocol and `docs/ui-ux-contract.md` against row OD-P9-2. The values are given in the STEP message by the Owner; a mismatch is a STOP.

## 2. Handoff from PHASE 8 [SOURCE: row OD-P8-10; PHASE 8 protocol version 3, sections 4, 6, 7, 11; `docs/api-contract.md` version 3]

- **May use:** `docs/api-contract.md` version 3 and `/codes` as the one code list; the endpoints under `/api/v1` on the loopback address and port 8000 (row OD-P8-3); the Vietnamese label document of row OD-P8-7 through the API only (`label_vi_short` shown, `label_vi` as the full text); the synthetic demo profiles `demo-a`, `demo-b`, `demo-c` (fill rule of row OD-P8-6); the synthetic launcher of cell P8-14 for interface work; the coverage table of API section 11.
- **Must preserve:** the interface derives nothing, every range, grade, label, code and statement coming from the API; the simulated mark and the statement wherever a simulated output is shown; the prefix `/api/v1`; the server-side proxy and no CORS; the PHASE 8 protocol version 3 and rows OD-P8-1 to OD-P8-10 unchanged; no output of the locked entry in a committed interface file or the thesis without an Owner row; the evaluation data opened once in PHASE 4 never read; the unlock log at count 1 with its one event; every item of row OD-P7-8 Must preserve.
- **Must not infer:** that a demo profile describes a real applicant; a causal effect from a What-if answer; an absolute, validated risk level from a grade; an official score, a credit policy or an offer; that the commit in `/health` proves the tree equal to it; that rounded points sum exactly to the shown score; that `direction` names the effect on the score (API section 12).
- **Must revalidate:** M1 (section 1); the PHASE 9 points R90-1, R90-2, R90-3 and R90-5 of row OD-P8-10, each answered in this protocol and the UI/UX contract (`changes-p90-02.md`); at STEP 9.3 the shapes of the synthetic-service bodies against the types written from the API contract, and test T-3 against the `/codes` of the synthetic service.
- **A new version of the API contract** is taken only by an `OD-P9-n` row that re-runs T-3 and names the new SHA-256 for M1.

## 3. Data rule (PHASE 8 protocol section 4)

- A PHASE 9 session calls only a service started on a synthetic locked entry by the launcher of cell P8-14, or uses fixtures holding no output of the locked entry.
- **Fixture mode is the default.** The API base has no default value; the app calls a service only when fixture mode is switched off and the API base is set, explicitly.
- **Fixtures:** JSON files shaped exactly as the envelopes of API section 4 to 6, one or more per state of UI/UX section 8, with **invented** values and invented field names only (the range ends invented too, never the published ends), each listed as invented in cell P9-1; no fixture is recorded from a service response. Every fixture screen carries "Dữ liệu minh hoạ". A stress fixture may hold the label texts of the committed `docs/business-labels-vi.md` (document text, not an output of the locked entry).
- **Services are started by the Owner only.** The synthetic service (`tests/run_synthetic_api.py`, command cell P9-7) and the locked-entry service both bind `127.0.0.1:8000` (RP8-14); no response field says which one runs. A session switches fixture mode off only at STEP 9.3 Pha 1, only when the STEP message says the service on the port is the synthetic one, started by the Owner; if the message does not say so, or the port answers when no service was announced, the session stops and calls nothing.
- **Source line:** the interface shows which source it calls (UI/UX section 4): fixtures or a local service, never an address.
- Every upstream call is made with caching off; no response body is written to a log or to disk.
- The Owner's runs on the locked entry are made with fixture mode off only by the Owner, from a build folder no session reads; a session never reads the build folder, the test-result folders, a trace or a server log of the app.
- A screenshot, recording or copied value of the Owner's locked-entry demo enters a document, the thesis or a committed file only by an Owner row.
- No file under `data/`, `artifacts/` or `docs/evidence/` is read by the frontend or its tests.

## 4. No-business-logic boundary (plan.md PHASE 9 criterion)

The frontend computes no score, grade, limit, range, change, rounding or code, and infers no grade from a score. Every business value shown is an API field, only formatted.

Rules:
1. Reasons, refusals and warnings are shown in the API's order; nothing is sorted, filtered or recomputed, except the two display selections of the waterfall: an `editable_points` entry whose identifier equals a reason's, and an entry with empty points, are not repeated (UI/UX section 6).
2. Grade name, rank and count come from `grade_info`; changes come from `difference`.
3. No client-side check of type, sign, range or field: the typed value is sent by the grammar of UI/UX section 7.2; only typed inputs are sent (UI/UX section 6).
4. Field names come from `/whatif/rules` and `/applications/{id}`; none is written in the code or copy.
5. `direction` is mapped to fixed words; no rule derives it from numbers.

Tests (each refuses a planted violation; gate P9-C1):
- **T-1 render:** expected screen texts are written by hand in each fixture's expectation table, never produced by the formatting module; each value element carries the path of its API field and is compared with the expectation of that path.
- **T-2 static check** on the syntax tree of the TypeScript sources of `frontend/`, outside the formatting module, the placement module and the tests: refuses arithmetic and relational operators on non-literal operands, `Math.` calls, number parsing and rounding calls, and array sorting, filtering and reducing; each needed exception is one line of an allow-list file with its reason, read by the code review; planted controls for each refused construct. The formatting module exports only functions of one value to a string; the placement module exports only fractions for style properties and colour classes, typed so they cannot be passed as text; a planted control printing a placement value fails.
- **T-3 copy completeness:** against the `/codes` fixture written from API section 8 (at STEP 9.3 against the `/codes` of the synthetic service): every code has its sentence, its class sentence or its state; a code absent from `/codes` gets the fallback, never its raw text.
- **T-4 leakage:** on every fixture and state, an unknown app path and a fixture that makes a component throw: no code, field name, URL, host, port, HTTP status, hash, exception name, framework name or English default text, and none of "undefined", "null", "NaN", "Infinity", "[object Object]".
- **T-5 order:** fixtures hold reasons, refusals and warnings in an order no sort would give; the screen order equals the fixture order.
- **T-6 no client check:** for typed text below, above, zero, negative and not a number (against invented ends), the request body equals the typed value by UI/UX section 7.2 and no message appears before the response; with nothing typed the body is an empty list; for `demo-c` (income missing) with only the annuity typed, only the annuity is sent.
- **T-7 field names:** the fixtures use invented field names and an invented cross-field rule; the screens render, with the comparison line and the cross-field sentence; a static check refuses any real column name in the sources.
- **T-8 wording:** on every fixture state, each rendered score and limit has "Mô phỏng" beside it, the footer statement is present, each What-if state has its statement, each synthetic profile has "Dữ liệu minh hoạ"; an envelope with `simulated` not true shows ST-15.

## 5. Allowed local work

- **Formatting module:** vi-VN separators, the true minus, signs of values already signed by the API, "≈", the unit "ĐVT", the `decimals` of the score and its change, every other number with all its served digits, explicit fraction-digit options, zero and negative zero as "0"; parsing of a typed value by the grammar of UI/UX section 7.2. Unit tests from hand-written tables, the ambiguous cases of the grammar included.
- **Placement module** (Q-P9-6 (a), the one exception): running positions of the waterfall bars (start points, then each bar's points in display order), positions of the common range, the base value and the new value on the range rail, and the colour class of a bar from the sign of its points (positive, negative, zero: neutral); used only to place bars and markers; **never printed: the waterfall axis has grid lines and no tick number** (R90-1 (a)). The total printed is always `shown_score`. Unit tests for each rule, a clipped row included (no "others" bar, no sum bar against the running bars).
- Layout, theme, focus and announcements.

## 6. Dependencies rule (Q-P9-3, Q-P9-4, Q-P9-9, Q-P9-10)

- Stack: Next.js with the App Router, React, TypeScript strict; CSS Modules with one tokens file; no UI kit, no chart library; npm; Vitest (unit tests: formatting, grammar, placement, contrast, T-2, T-3); Playwright with device emulation and axe-core (render and state tests T-1, T-4 to T-8, screenshots, accessibility).
- Direct packages: exact version and reason in row OD-P9-3 (cell P9-3), before any install; transitive packages pinned by the committed lockfile, whose SHA-256 is in that row; the manifest holds exact versions only; a test compares the manifest's package set with the list of the row.
- Installs only by the Owner, from the lockfile; the scaffold is written by hand, no generator; a session runs only the named scripts of the manifest and no command that can fetch a package; Playwright's browsers are installed by the Owner; the framework's telemetry is switched off in the committed settings; no network call other than the loopback address at build, test or run.
- Fonts (cell P9-4): unmodified upstream files that already hold Vietnamese glyphs, downloaded by the Owner; source, version, SHA-256 and licence text recorded and committed.
- Installed packages and build folders are ignored by a file inside `frontend/`.
- A session runs the dev server on the loopback address, the unit tests or Playwright only when the STEP message lists that permission. No secret exists or is added; non-secret settings only (cell P9-5).

## 7. States

Every state of the one list of UI/UX section 8 (ST-1 to ST-17) is required, each with a fixture and a screenshot (gate P9-C2).

## 8. Accessibility

WCAG 2.2 AA as UI/UX section 11 states it. Gate: a unit test computes the ratio of every pair of UI/UX section 2.2 from the tokens file, both themes, against its need; axe-core runs on every state, both themes, both widths, with no serious or critical issue; the keyboard walk is a Playwright script with the expected focus order, including the focus move after a run.

## 9. Visual QA and reviews (Q13, Q-P9-12)

- Screenshots, the axe run, the Owner's phone check and every demo use a production build, never the development server.
- At STEP 9.3: Playwright screenshots of every state at desktop width and at 390 × 844, light and dark; each 390 px test asserts the layout viewport width equals 390 and the page is not wider than the viewport; one tablet-width screenshot per screen, or "not checked" recorded; read by the session.
- The Owner's phone check, once: fixture mode only, a production build, reachable from the phone for that check only, by the Owner; never while the locked-entry service runs.
- Independent reviews in fresh sessions, read-only: one at STEP 9.0 of this protocol and the UI/UX contract (done); one design review of the built screens, against the checklist of UI/UX section 13, and one code review of `frontend/` at STEP 9.3, before the last code commit.
- Screenshots and QA reports stay outside the repository unless an Owner row says otherwise.

## 10. Boundary with PHASE 10 (Q-P9-11)

PHASE 9 tests screens on fixtures and on the synthetic service for look, states and boundary. PHASE 10 owns the end-to-end suite (interface → proxy → API → engine), timing, the one-command launch, the fresh-clone check and the Owner's locked-entry demo checks.

## 11. Proxy and security

- Server components call the server-only API client directly. Route Handlers exist only for what the browser itself sends (the What-if run); they forward by an allow-list of method and path; any other path is refused locally.
- `/health` is never proxied to the browser and the interface does not call it in version 1.
- The typed identifier is encoded as one path segment and limited in length (cell P9-6).
- A timeout (cell P9-6); network errors mapped to ST-5; a body that is not the envelope, or an `api_version` other than `v1`, is ST-15; upstream headers not forwarded; no request body logged.
- The app binds the loopback address; no CORS on the API (PHASE 8 protocol section 11).
- Browser storage holds only profile identifiers and the theme, never a result.

## 12. Rhythm and working mode (Q-P9-2 (a))

- Auto mode behind the hard deny rules and the project's local rules; the permission list of each message is kept by the session; a refusal, a blocking hook, a classifier refusal or an unexpected exit is a STOP; commits in the project repository stay with the Owner.
- PHASE 7 paperwork for STEP 9.0 and STEP 9.4 (one contract, a one-page Pha table, at most two drafts per document, one independent review); the lighter rhythm of STEPs 8.1–8.2 for STEPs 9.1 to 9.3 (Pha plan approved once, several Pha per turn, merged check blocks, narrow tests by the Owner after each Pha); every technical control unchanged.
- The estimate is compared at each Pha end of STEPs 9.1 to 9.3.

## 13. Fallback (Q-P9-13 (a)) and limitations

- Triggers: at a Pha end, a slip above one day against the estimate of the contract; or the date of cell P9-8 reached, after which F1 to F5 apply in order without waiting for a slip.
- Cut order, each cut approved in advance by this section and recorded by an `OD-P9-n` row with no new version: F1 polish (skeleton animation, "Cách đọc" disclosure, recent look-ups, tablet tuning); F2 theme toggle, then the dark theme (gates then read "light only"); F3 the synthetic-service pass moved to PHASE 10; F4 reason-change chips and edited-field table merged into one list; F5 design and code reviews in one session.
- Never cut: sections 3, 4, 6 and 11; every state of section 7; section 8; the simulated wording; no technical leakage; the true 390 px check; Vietnamese copy and one number format; at least one independent review in a fresh session.
- Limitations: no support reference in version 1 (Q11 (b)); every profile synthetic; no authentication (local demo); the grade a relative order, not a validated level of risk.

## 14. Open cells

| Cell | Content | Filled by | Gate |
|---|---|---|---|
| P9-1 | the list of fixture files, each marked invented, and the state each shows `[CHƯA XÁC ĐỊNH]` | STEP 9.1 Pha 0 | before STEP 9.1 code |
| P9-2 | the module list of `frontend/` (formatting module, placement module, client, proxy, components) and the test files `[CHƯA XÁC ĐỊNH]` | STEP 9.1 Pha 0 | before STEP 9.1 code |
| P9-3 | each direct package with its exact version and reason, the Node.js version, the lockfile SHA-256 `[CHƯA CHỐT]` | the Owner, row OD-P9-3 | before any install |
| P9-4 | the font files, source, version, SHA-256 and licence `[CHƯA CHỐT]` | the Owner | before STEP 9.1 code |
| P9-5 | the names of the non-secret settings (fixture mode, API base) `[CHƯA XÁC ĐỊNH]` | STEP 9.1 Pha 0 | before STEP 9.1 code |
| P9-6 | the upstream timeout and the maximum length of a typed identifier `[CHƯA XÁC ĐỊNH]` | STEP 9.1 Pha 0 | before STEP 9.1 code |
| P9-7 | the command that starts the synthetic launcher, run by the Owner only, from the repository root: `/Users/tranhien/venvs/credit09-py312/bin/python tests/run_synthetic_api.py`; the launcher `tests/run_synthetic_api.py` at HEAD 37d9188 (SHA-256 4522541b6db12cb251f0f17784da6aac7250dee0a3f2400107d87841019cc2e6, equal to its pin in row OD-P8-8), read by the advisory session, builds a synthetic world in a new temporary folder, reads no project data, model or artifact, and serves on the `HOST` and `PORT` of `src/api/constants.py`; no PHASE 9 session reads it | the Owner, 17:01 on 2026-11-28 | before STEP 9.3 Pha 1 |
| P9-8 | the latest date of the PHASE 9 closure, after which F1 to F5 apply in order: 2026-12-12 | the Owner, 17:01 on 2026-11-28 | AG-P9-0 |
| version register | commit, SHA-256, date | row OD-P9-2 | AG-P9-0 |

## 15. Version register

| Version | Commit | SHA-256 | Created by | Date |
|---|---|---|---|---|
| 1 | the commit of row OD-P9-2 | SHA-256 recorded in row OD-P9-2 | OD-P9-2 | the date of that commit |
