# PHASE 9 execution contract

**Status:** final text for commit (final-01) of `execution-contract-phase-9.md` in the roadmap plans folder, built in turn 2B of the session "Phase 9 Step 9.0" on 2026-11-28 (STEP 9.0 Pha 4) by one script from `contract-phase9-draft-02.md` (b049bdb263045701dcafd0f109dddd95808c23c4b804c4f74a307b9bb4cf2ba2) with only: this status line; cells P9-7 and P9-8 filled where this contract names them, by the Owner's answers of 17:01 on 2026-11-28 (turn 2B message, relayed by the advisory session); rows OD-P9-1 and OD-P9-2 of section H taken from `od-p9-1-row-draft-02.md` (9ea24d7df47d6ee8a2d84826b0ec4ba2e265647618dbf416b71a9df5b2839a09) and `od-p9-2-row-draft-02.md` (d45000a94d4ceaef5a7e0ece0ee019159580554a6ed1b1c708494fa9d8f8fad7), the two final SHA-256 values filled in row OD-P9-2. Draft 02 was built from draft 01 (b458a474de00cccc9d9c76e7181ab03b1da9c2290adfaba2291c610e966a02b3) with the Owner's decisions of 16:44 on 2026-11-28 on the independent review `review-p90-report-draft-01.md` (93c294538ef08adf644ff27a1c55ed6e6b0b6614a6be747ebb28d83bbb9099c6) and the texts in force at 37d9188975f202840c4b37056b857da28162b268 (PHASE 8 closed, tag `phase8-closed`); every change is listed in `changes-p90-02.md`. Sections follow the PHASE 8 contract. Approved by the Owner by the commit of this text with the PHASE 9 protocol and `docs/ui-ux-contract.md` (AG-P9-0), before any PHASE 9 code. No measured value, no count of the data, no output of the locked entry and no hash of a protected row, of the run manifest or of a file under `artifacts/` appears here.

The evaluation data opened once in PHASE 4 is never read in PHASE 9.

## A. Scope

PHASE 9 of `plan.md`: an interface for the credit risk officer to look up a synthetic profile, read the simulated result, read its explanation and run What-if. Outputs: `frontend/`, `docs/ui-ux-contract.md`, this contract and the PHASE 9 protocol. Criteria: no business logic in the frontend; no stack trace, internal URL or technical detail shown; a professional, careful interface, far from a default framework look, the team's Big Data app being the example to avoid (Owner, 16:30 on 2026-11-26), checked by the quality bar of UI/UX section 13. Out of scope: the end-to-end suite, timing, the one-command launch and the fresh-clone check (PHASE 10); any change of the API, of `src/`, of `tests/` or of a PHASE 4 to PHASE 8 record.

## B. Common rules

1. **Handoff:** row OD-P8-10 binds PHASE 9 (May use, Must preserve, Must not infer, Must revalidate; PHASE 9 protocol section 2).
2. **Texts in force:** `plan.md` (5af2e7716a959d67c8529be661b392279cb7a4295a5c5a1c958e69f395ae9421); the PHASE 8 protocol version 3 (b9f7681943012b7320300753a922b4d936fd70f827ab1c40129277bf499a5e8b, row OD-P8-6); `docs/api-contract.md` version 3 (eb5660875b2c0dd4de518730bed4e817e23bbd0e21c9a7fd400f146e8bbddfb6, row OD-P8-10); `docs/business-labels-vi.md` (0e76b6addb86391adda41dfdfaf55a55dec8987bf2599bc6b375dda4c7d23a7f, row OD-P8-7); the PHASE 9 protocol and `docs/ui-ux-contract.md` (row OD-P9-2).
3. **M1** at the start of every Pha (PHASE 9 protocol section 1).
4. **Data:** PHASE 9 protocol section 3: fixture mode by default; the synthetic service and the locked-entry service started by the Owner only, both on `127.0.0.1:8000`; the synthetic launcher `tests/run_synthetic_api.py`, started by the Owner only, from the repository root, by `/Users/tranhien/venvs/credit09-py312/bin/python tests/run_synthetic_api.py` (cell P9-7); a session calls a service only at STEP 9.3 Pha 1 when the STEP message says the synthetic one runs.
5. **Boundary:** PHASE 9 protocol section 4, tests T-1 to T-8.
6. **Dependencies:** PHASE 9 protocol section 6; every version an Owner cell.
7. **Commits and pushes** by the Owner only, exact paths, never `git add .`; the hygiene test line first in every block; the tag by the Owner at PHASE closure.
8. **Values:** sessions never see outputs of the locked entry; no such value enters a committed file without an Owner row; numbers enter documents by script only, from hash-checked files.
9. **Paperwork:** PHASE 9 protocol section 12. In every file that enters a backup lot, no DEC code in a heading line, the words of the two split names never on a line with a number of three or more digits or a hash, and never three paths of the plans folder on one line.
10. **Mode (A.2):** auto behind the hard deny rules; the permission list of each message is kept by the session.
11. **Forbidden reads** for every session unless an Owner row allows it: as row OD-P8-10 and contract B.12 of PHASE 8, plus the build folder, the test-result folders, traces and server logs of the app, and the file of the known failing set (named in row OD-P9-1, read by no session).
12. **Stops:** a blocking hook, a denied permission, a deny rule, a classifier refusal or an exit other than the one stated: stop and report; never reach the same result another way.
13. **Simulated:** the score and the limit are always called simulated; a scenario is a model response, not a cause; the grade a relative order, not a validated level of risk.
14. **Two phases, one tree:** installed packages and build folders are ignored by a file inside `frontend/`; a later PHASE 10 isolated copy leaves `frontend/` build outputs out.

## C. Paths

| Item | Path |
|---|---|
| this contract, the protocol | `execution-contract-phase-9.md`, `protocol-phase-9.md` in the roadmap plans folder |
| UI/UX contract | `docs/ui-ux-contract.md` |
| code | `frontend/` (from STEP 9.1 only) |
| records of sessions | `~/CREDIT09-local-drafts/phase9-step9N/`, one folder per STEP, outside the repository |
| backup | `~/CREDIT09-local-backup/drafts/phase9-step9N/`, lots by exact paths |
| screenshots, QA and review reports | the records folder of their STEP, never in the repository without an Owner row |

Sessions write working files under `frontend/` from STEP 9.1 on; staging and commits only by the Owner's blocks. In the repository a session writes nothing else.

## D. STEPs and their one-page Pha tables

Estimates [ƯỚC TÍNH] in working days, Monday to Friday, from Saturday 28/11/2026; closure target about 08 to 10/12/2026.

| STEP | Objective | Needs from PHASE 8 | Gate at its end | Estimate | Dates [ƯỚC TÍNH] |
|---|---|---|---|---|---|
| 9.0 | answers, contract, protocol, UI/UX contract; one independent review (done) | PHASE 8 closed (done, 37d9188) | AG-P9-0 | 0.5 day left | 28–29/11 |
| 9.1 | scaffold `frontend/`: pinned packages, tokens, local fonts, server-only client, proxy, fixture mode and fixtures, test harness, T-1 to T-8 in skeleton | none | AG-P9-DEP, then a code checkpoint | 2 days | 30/11–01/12 |
| 9.2 | screens S1 to S3 and every state ST-1 to ST-17 on fixtures; T-1 to T-8 complete | none | code checkpoint per Pha | 4 days | 02–07/12 |
| 9.3 | the synthetic service (Owner-started); screenshots; axe and keyboard script; real phone; design review and code review; one fix round; last code commit | the synthetic launcher and its command (cell P9-7) | AG-P9-QA | 2 days | 08–09/12 |
| 9.4 | closure: docs, journal, handoff to PHASE 10 | — | AG-P9-CLOSE | 0.5 day | 10/12 |

Total about 9 working days from 28/11. The estimate is compared at each Pha end of STEPs 9.1 to 9.3; a slip above one day, or the date of cell P9-8 (2026-12-12), starts the fallback order of PHASE 9 protocol section 13.

**Code checkpoint** = the Owner's commit of `frontend/` (exact paths) after the narrow tests named in the Pha plan pass.

### D.1 STEP 9.0 (PHASE 7 paperwork)

| Pha | Content | Output | State |
|---|---|---|---|
| 1 | M1; answers recorded | `questions-phase9-answers-01.md` | done (22:58 on 2026-11-26) |
| 2 | drafts 01 of the contract, the protocol, the UI/UX contract and rows OD-P9-1 and OD-P9-2 | five drafts | done (turn 1B) |
| 3 | independent review in the fresh session "Phase 9 Step 9.0 review" | `review-p90-report-draft-01.md`, PASS WITH FINDINGS | done; findings decided by the Owner at 16:44 on 2026-11-28 |
| 4 | drafts 02 (the last), changes list; final texts; the Owner's commit of the three documents with OD-P9-1 and OD-P9-2 by the advisory session's block; closure record (docs commit, then a journal-only record commit) | drafts 02 in turn 2A; commits by the Owner | drafts 02 done in turn 2A; commit pending |

### D.2 STEP 9.1 (lighter rhythm; confirmed by the Owner before the STEP starts)

| Pha | Content |
|---|---|
| 0 | M1; cells P9-1, P9-2, P9-5, P9-6 recorded; whether points and limit come rounded from the engine (UI/UX section 7.1, a read the message allows; stop if not rounded); cell P9-7 already filled at AG-P9-0 (no read of the launcher); the package list of cell P9-3 for the Owner (candidate direct packages, names only: `next`, `react`, `react-dom`, `typescript`, `@types/react`, `@types/react-dom`, `@types/node`, `vitest`, `@playwright/test`, `@axe-core/playwright`; versions and the Node.js version the Owner's); the font files of cell P9-4 |
| 1 | row OD-P9-3; the Owner installs from the approved list and commits the manifest and lockfile (AG-P9-DEP); scaffold by hand, tokens, fonts, client, proxy, fixture mode |
| 2 | fixtures of every state; T-1 to T-8 in skeleton with planted controls; narrow tests by the Owner; code checkpoint |

### D.3 STEP 9.2 (lighter rhythm)

| Pha | Content |
|---|---|
| 1 | S1 and the shared states ST-1 to ST-6, ST-15 to ST-17 |
| 2 | S2: ledger, reasons, waterfall (placement module), ST-7 |
| 3 | S3: What-if fields, comparison lines, rails, request composition, results, ST-8 to ST-14; T-1 to T-8 complete; code checkpoint |

### D.4 STEP 9.3 (lighter rhythm)

| Pha | Content |
|---|---|
| 1 | the Owner starts the synthetic service by the command of cell P9-7; the screens on it with no code change; shape check of its bodies; T-3 against its `/codes` |
| 2 | production build; screenshots of every state, desktop and 390 × 844, both themes, the 390 px assertions; axe-core; the keyboard script; the Owner's phone check; tablet screenshots or "not checked" |
| 3 | design review (checklist of UI/UX section 13) and code review of `frontend/` in fresh sessions; one fix round; last code commit by the Owner |

### D.5 STEP 9.4 (PHASE 7 paperwork)

| Pha | Content |
|---|---|
| 1 | docs updated where behaviour or commands changed (README line for `frontend/`); closure gates; handoff row to PHASE 10 (end-to-end suite, timing, one-command launch, fresh-clone check, the Owner's demo checks); journal entry; tag by the Owner |

## E. Gates

| Gate | Granted by | Condition |
|---|---|---|
| AG-P9-0 | Owner | contract, protocol and UI/UX contract committed with OD-P9-1 and OD-P9-2; review findings decided |
| AG-P9-DEP | Owner | row OD-P9-3 approves the package list before any install; granted after the Owner's install and the lockfile commit, before scaffold code |
| AG-P9-QA | Owner | every state screenshotted at desktop and 390 px, both themes (or light only if F2 is recorded); the 390 px assertions pass; axe-core with no serious or critical issue; the quality-bar checks pass; the design review used the checklist; reviews with no open finding of the highest severity; the synthetic-service pass done or F3 recorded |
| AG-P9-CLOSE | Owner | closure gates F met or decided by the Owner |

## F. PHASE 9 closure gates

| # | Gate |
|---|---|
| P9-C1 | T-1 to T-8 pass with their planted controls |
| P9-C2 | every state ST-1 to ST-17 has a fixture and a screenshot, both themes or light only if F2 is recorded |
| P9-C3 | checked by provenance: every data file under `frontend/` is in cell P9-1 as invented; no fixture recorded from a service response; no value of the locked entry in a committed file without an Owner row |
| P9-C4 | every direct package pinned by row OD-P9-3; the lockfile committed; the manifest-set test passes |
| P9-C5 | the handoff to PHASE 10 written; fallback cuts listed as limitations |
| P9-C6 | hygiene before every commit; simulated and not-causal wording |

## G. Permission template (every STEP message ends with it)

```text
Được làm: <exact commands, paths, reads and writes of this turn>
Không được làm: <write in the project repository except the paths of section C through my commit block; npm install or any command that can fetch a package; starting a service; reading forbidden paths, the build folder, test results, traces or logs; any rm; any action outside the list>
Ngoài danh sách: không làm, phiên dừng và báo.
```

A session may run the dev server on the loopback address, the unit tests or Playwright only when the list names them (Q-P9-9 (a)). Every command is preceded by one sentence "Exit mong đợi:" stating every line it prints.

## H. `OD-P9-n` rows

| ID | Content | When |
|---|---|---|
| OD-P9-1 | **Decision:** PHASE 9 (Next.js frontend) opened; STEP 9.0 holds the contract, the protocol and the UI/UX contract (Q-P9-1 (b)); STEPs 9.1 scaffold, 9.2 screens, 9.3 integration and QA, 9.4 closure. Opened in parallel with PHASE 8 at 22:26 on 2026-11-26, reopened after PHASE 8 closed (message of 16:44 on 2026-11-28). **Requirement:** a professional, careful interface, far from a default framework look; the team's Big Data app is the example to avoid (Owner, 16:30 on 2026-11-26); checked by the quality bar of UI/UX section 13. **Owner words:** `owner-words-ui-parallel-1630.txt` (87b66af613f8e3a8f2a736216264592fc79ac8340efae499259ea3cd5c1473d9): design early, in parallel with PHASE 8, professional interface; `owner-words-mockup-choice-1700.txt` (70aa4200d6c3b97f331acc0f44d876af1323d0c9037002910d932be909a135a7): direction A with B's waterfall and range rail; `owner-words-ui-q1478-1729.txt` (c12bfb999ef4e411e33b934b1ab768d9b1229f6c6e42022fc2ce2814005204c7): Q1, Q4, Q7, Q8 (a); `owner-words-phase9-open-2226.txt` (f113fe9189def820d72188f5a49a424be1948a63499aaa1f40a14c739c26179f): open PHASE 9 now; `owner-words-p9-answers-2258.txt` (9026ec254bd6e6ecd01d38b18ed6db5104926ca74003d865b6865654a47ae665): every recommendation except Q-P9-1 (b), notes N1 to N3 accepted, D-1 accepted; `owner-words-p8-review-rp8-0213.txt` (4120de4f43a3ecd3c3201c4ad135cb8e3cd2c368adf9d52f24886bb4f54963cc): the routing of the PHASE 8 review items; the Owner's message of 16:44 on 2026-11-28 (turn 2A, relayed by the advisory session): the decisions on the review findings and the clauses below. **Q13:** once at the QA STEP: written "STEP 9.4" in the words of 22:58, STEP 9.3 after the renumbering. **Design records (outside the repository):** `design-brief-draft-02.md` (684ea45099bb2c5ffdf9862147a2a26bab3ffa665fd4e1c61cd3c14b800241e6); `direction-ab-01.html` (3ad6b904a057d8f0ada99aecc0a89197a7894a8acbadd89cfe280c862bb17644); `directions-notes-01.md` (ab94d1faf51afb6818f5096ba2cdfd24383923e2459dd71349c09642a7f0e0b2), the notes behind the choice of 16:59; `questions-ui-01.md` (9a318c7e4e71dd0629a01f3260709670975d38b520bbe26aaf0a16f571692c72); `api-field-map-01.md` (cee02a1066b72b5e610ba6b186c43804ae628eb9d6ef140c6401642af8257eb9). **PHASE 9 planning records:** `brainstorm-phase9-draft-01.md` (d83eb7d81d38519aedc190390e27f78ef6000c0f7694125c5d27be1a49f9f348); `plan-phase9-draft-01.md` (0c7ce4804a6807a5946a074652f3c7e808562de5ca95fe88a8e1622d48c15705); `questions-phase9-draft-01.md` (f816904fb4268f4585501d09227a9fbf1eefe7304970aa16e18f0df23ab6d9db); `questions-phase9-answers-01.md` (6dbf46c6d0432350d30e9dc00ec2bbc87630ff8bd7884958b3dbf4d6fe7f302f); the independent review `review-p90-report-draft-01.md` (93c294538ef08adf644ff27a1c55ed6e6b0b6614a6be747ebb28d83bbb9099c6) and its turn report `turn-report-p90-review-01.md` (51f63b426c11335a982935955e7a7ed154695b6bc8d3bbb8cb99fbcf2316aa3b). **PHASE 8 handoff:** PHASE 8 closed on `main` at 37d9188975f202840c4b37056b857da28162b268 with the annotated tag `phase8-closed` (target 37d9188, confirmed on the remote by the whole-PHASE review); row OD-P8-10 binds PHASE 9; at that commit: the PHASE 8 contract (9c97ee0e3e573335d6262f7f0e6519f3ec069f5cc5c08f0e76bbc4a8f058d145), the PHASE 8 protocol version 3 (b9f7681943012b7320300753a922b4d936fd70f827ab1c40129277bf499a5e8b, row OD-P8-6), `docs/api-contract.md` version 3 (eb5660875b2c0dd4de518730bed4e817e23bbd0e21c9a7fd400f146e8bbddfb6), `docs/business-labels-vi.md` (0e76b6addb86391adda41dfdfaf55a55dec8987bf2599bc6b375dda4c7d23a7f), `README.md` (a3adc3660cb45cc2e7246f6e03d84855b67249c654a88469664031a482aee00d), the journal (81c3f84440274637c211a75557bf31c7739ff02396f3c4e045cec6d002f3a880), `plan.md` (5af2e7716a959d67c8529be661b392279cb7a4295a5c5a1c958e69f395ae9421). **RP8-1 (correction, the committed journal not edited):** the cells of API contract section 8.3 with no named test are 14, not the 4 of journal line 5115: `contribution-not-finite`, `grades-malformed`, `income-malformed`, `income-differs-from-the-grades`, and the ten others `contribution-shape-differs`, `platt-slope-not-positive`, `contributions-differ-from-the-names`, `cells-malformed`, `cut-points-malformed`, `cut-points-equal-or-decreasing`, `score-not-finite`, `predictor-lists-missing`, `excluded-column-among-predictors`, `forest-clipping-bound-missing`; the 14 join the PHASE 10 item that revalidates the 34 start reasons. **RP8-6:** the known failing set by node ID is held in `known-failure-diagnosis-draft-01.md` of the folder `phase4-step42` of the local drafts, outside the repository, SHA-256 364ef3e584e07eb18db7be6b7c5e0c54e2f917482b7e2e14d53b5ba78304e9c8; named here, read by no PHASE 9 session. **RP8-7 (corrections changing no definition, gate or rule, PHASE 8 protocol section 1):** the PHASE 8 protocol version 3 and tables C and D of the PHASE 8 contract lag later approved changes: section 10 does not list the assessment lines and exit codes 0, 1, 2 of the check run, whose source is row OD-P8-8; section 12 counts eight test modules where row OD-P8-8 holds nine; cells P8-9 and P8-15 still read open though rows OD-P8-5 and OD-P8-7 filled them; section 9 names `whatif.required_columns` while the API and the oracle pass the whole stored profile; table C reads "proposed name", D.1 Pha 4 "pending", D.2 Pha 1 "Owner commit pending". Recorded here; no committed text is edited. **RP8-14:** the synthetic launcher `tests/run_synthetic_api.py` and the locked-entry service both bind `127.0.0.1:8000`; only the Owner starts either service; the PHASE 9 contract states the launcher command (cell P9-7, named in no committed document yet) and the interface shows which source it calls. **RP8-17:** PHASE 8 closed by 37d9188 and the tag `phase8-closed`; the hygiene line of the C2 block `21 passed in 1.94s`; the last lots of STEP 8.4: 44a151e5fbaeb8f03ab95c16fa556b628104e0e2, the review lot 6202568659eca1b55501a3f849f47b9148541869, the advisory lot 161c23eb7ebe48234aa33bd4a2fc00a672e4090c, the whole-PHASE review lot 3dfd97b39d986f879ef9039e76ddc8f53d495433; the whole-PHASE review `review-phase8-whole-02.md` (0058cf50d7ac1ab68167700d35e0e5b471ab388a6814798c60a01bd7c586a325). **Binding from PHASE 8:** data rule of PHASE 8 protocol section 4 (synthetic service of cell P8-14 or fixtures with no output of the locked entry; the locked-entry service only by the Owner); loopback address, port 8000; server-side proxy; no CORS. **Working mode:** auto, behind the hard deny rules and the project's local rules (PHASE 9 protocol section 12). **Notes and deviations accepted:** notes N1 to N3 of the questions file (22:58 on 2026-11-26); D-1 of `turn-report-p90-01.md` (f5d02185ce49b1e70166cbcafd6671837422dd227ea177eed598b9d0fcb9bf79, 22:58); D-2, D-3 and D-4 of `turn-report-p90-02.md` (16:44 on 2026-11-28). `[OD-P9-1: OWNER-APPROVED; PHASE 9 OPENED]` | AG-P9-0 |
| OD-P9-2 | **Decision:** the PHASE 9 protocol version 1 and the UI/UX contract version 1 approved; AG-P9-0 granted. **Protocol:** `protocol-phase-9.md` in the roadmap plans folder, SHA-256 `90afbd6fedbd8925e59df6ac5a46476d3c14a098c27fa9ab2c72efdf08d847d7`. **UI/UX contract:** `docs/ui-ux-contract.md`, SHA-256 `18296c23672ac349bbebc3f563e4043799372035b38cf2ed36d68efa20754b25`. **Built from:** `protocol-phase9-draft-01.md` (449c4503059d575ca347a96bdc6033d8f323f5e929ff61ee6bd79d265a1021df) and `ui-ux-contract-draft-01.md` (6366144545fdcaaaea750a38319d3aee1d3cfeeba29f42a80825290d8a5730fb); drafts 02 `protocol-phase9-draft-02.md` and `ui-ux-contract-draft-02.md` (SHA-256 in `turn-report-p90-03.md`); the changes list `changes-p90-02.md`. **Review:** `review-p90-report-draft-01.md` (93c294538ef08adf644ff27a1c55ed6e6b0b6614a6be747ebb28d83bbb9099c6), PASS WITH FINDINGS, 8 MATERIAL, 16 MINOR, 5 NOTE; every finding decided by the Owner at 16:44 on 2026-11-28: R90-1 (a) no tick numbers; R90-2 comparison lines and the cross-field sentence from `cross_field_rules`, test T-7; R90-3 all served digits except the score and its change; R90-5 (a) typed inputs only; the others as the review proposes. **From this row on:** M1 at the start of every PHASE 9 Pha checks the protocol and the UI/UX contract at HEAD against this row. **Commit:** the commit that adds the contract, the protocol and the UI/UX contract with rows OD-P9-1 and OD-P9-2. `[AG-P9-0: OWNER-APPROVED; PROTOCOL: VERSION 1; PROTOCOL-SHA256: 90afbd6fedbd8925e59df6ac5a46476d3c14a098c27fa9ab2c72efdf08d847d7; UI-UX CONTRACT: VERSION 1; UI-UX-CONTRACT-SHA256: 18296c23672ac349bbebc3f563e4043799372035b38cf2ed36d68efa20754b25]` | AG-P9-0 |
| OD-P9-3 | packages and versions (cell P9-3), fonts (cell P9-4), the lockfile SHA-256 | STEP 9.1 Pha 1 |
| OD-P9-n | later cells, a new API contract version, amendments, fallback cuts, AG-P9-QA, closure | as needed |

## I. Answers in force

The answers of `questions-phase9-answers-01.md` (6dbf46c6d0432350d30e9dc00ec2bbc87630ff8bd7884958b3dbf4d6fe7f302f): Q1 to Q17 (Q11 (b), Q13 (a)+(b) once at the QA STEP, now STEP 9.3, the others (a)); Q-P9-1 (b) (STEP 9.0 and the former 9.1 merged, STEPs renumbered 9.1 to 9.4); Q-P9-2 to Q-P9-14 (a); notes N1 to N3. The Owner's decisions of 16:44 on 2026-11-28 on the review: R90-1 (a) no tick numbers; R90-2 comparison lines and the cross-field sentence from `cross_field_rules`, test T-7; R90-3 all served digits except the score and its change, explicit fraction digits, "0" for zero, hand-written T-1 expectations, the rounding read at STEP 9.1 Pha 0; R90-5 (a) empty inputs, typed inputs only; R90-4, R90-6 to R90-29 as the review proposes; estimates in working days, closure target about 08 to 10/12/2026. The section pointers of the answers record are corrected in `changes-p90-02.md` (R90-21).
