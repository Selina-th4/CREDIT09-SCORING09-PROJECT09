# PHASE 6 execution contract

**Status:** Final text for commit (final-02), built in turns 2E and 2F of the session "Phase 6 Step 6.0" on 2026-11-22 (STEP 6.0 Pha 4) from `execution-contract-phase-6-final-01.md` (e93d08fdb5fc0d3e2005bdc59ebafc16ab34f0b32323e55ee4d27c1962cc975e) and the Owner's decisions of 21:17 (`owner-msg-phase6-step60-turn02e-2117.txt`, b81cb7d3c81d451eb2c489a1a2b5a863441c01daa60b782fc098937aeb6916f1) and 21:21 (`owner-msg-phase6-step60-turn02f-2121.txt`, a9c68483883f0c69b1442bf0a478284c87a9a655f8ff24163565d00b85123ded). Final-01 was built in turn 2D from `execution-contract-phase-6-draft-02.md` (8c0cb0262d5ae869c072ffb6e449999dc0a122ab7e61d17a4efb8389374c3131), the review changes `phase6-review-changes-draft-01.md` (09e5d819805654d3a05dd403acc02fbe2eee29cca37f216c979ccb8b0dc46c0d) and the Owner's decisions of 21:02 (`owner-words-phase6-step60-review-2102.txt`, 58b8db422cfbecda5b19a25c11b392c7ed1aaebd5597f4d284c916fb2ce0e82a), all kept outside the repository. Approved by the Owner at AG-P6-0 by the commit of this text as `plans/260925-roadmap-phase-0-10/execution-contract-phase-6.md`, with the protocol `protocol-phase-6.md` (row OD-P6-2). Draft 02 was built from `execution-contract-phase-6-draft-01.md` (71fed07d085a09e38cc87ed7a7a8115cceceb4e100546a0288889af7ba11a026) and the Owner's answers of 20:41 (`owner-words-phase6-step60-drafts-2041.txt`, ab4643f4ebc6d36d0da72cccbce43bb51ad71befad70c2a446f94c3b3d50fc71). Sources of draft 01: `plan-phase6-draft-01.md` (65cdbaf6fe8ff403f36ce50855e833b3b4fa2a61ce08e42c1d6152f6f468c8f4), `brainstorm-phase6-draft-01.md` (111405f9ebfc03562dc8c1e7c58aa1504ca4c1b48a0e279090365b1bcc6655c5), `questions-phase6-draft-01.md` (a7bf07bd368fbefb5af6c719c4b9e8b9dd1987d2118312b591aee86ae5bdc017), the Owner's answers `owner-words-phase6-step60-q1-q16-1953.txt` (494d29406301cb624eda7c95ac0eb00032c6ff34be42f152b02456181532e4b9), the Owner's message of 20:03 (`owner-msg-phase6-step60-turn02b-2003.txt`, f5ee63dffcaa78df7c45bee1b231b8ce3be75938a7bb541c42d4b3e6fc591fa8), and the structure of `execution-contract-phase-5.md` at HEAD. A cell not yet settled is `[CHƯA XÁC ĐỊNH]`; a value of items 5 to 7 of the decision record is a named `[CHƯA CHỐT]` cell of protocol section 16, filled at STEP 6.1 by a committed `OD-P6-n` row; no value is proposed by a session. No measured value, no count of the data, no hash of row OD-P4-6 or of row OD-P5-14 and no hash of a file under `artifacts/` appears here.

The test split opened in PHASE 4 is never read in PHASE 6.

## A. Scope

PHASE 6 turns the calibrated PD of the locked entry of PHASE 4 (xgboost-T with its Platt calibrator) into three simulated business quantities: a log-odds scorecard score with PDO and anchor, a risk grade, and a simulated credit limit (`plan.md` PHASE 6), on Development data only; it maps the PHASE 5 reason codes into score points under a fixed rounding rule; it checks the score distribution, the monotone bad rate by grade and the lift; it locks every constant in one tracked place with a generated export `score_bands.json`. Out of scope: What-if and item 8 of the decision record (PHASE 7), API, UI and demo profiles (PHASE 8, 9), fairness (PHASE 11), any new model, refit, recalibration or dependency, and any read of the test split opened in PHASE 4. This contract is the single execution contract of PHASE 6 (Q-P6-1 (a)); it holds the one-page Pha breakdown of each STEP, each confirmed by the Owner before its STEP starts.

## B. Common rules (every PHASE 5 control unchanged)

1. **Handoffs:** row OD-P5-16 binds PHASE 6 (May use, Must preserve, Must not infer, Must revalidate as written there); row OD-P4-8 still binds (no further read of the test split opened in PHASE 4; no significance claim between entries; no shift claim from a value outside the Development band).
2. **Data:** every PHASE 6 run reads Development rows only, through the Development-only guard of `src/explain/development_rows.py`, or the D2 file of protocol section 4, whose rows are Development out-of-fold rows; block U (unlock count 1, one event) in the preflight and the postflight of STEP 6.3.
3. **Pre-registration:** the protocol (formula, rounding rule, range rule, PD sources, grade rule, monotone gate and fallback, limit shape, publication rule) is approved and committed at AG-P6-0, before any PHASE 6 run; every named cell of protocol section 16 is filled by a committed `OD-P6-n` row before the run that needs it; no value or rule changes after a result of the run it governs is known; the grade boundaries are committed before any bad rate is computed.
4. **Revalidation:** before any PHASE 6 run that loads the locked entry or uses reason codes, the PHASE 5 revalidation block (`phase5-revalidation-block-draft-01.md`, cca61210bd371023b6f64ccc8fc36386d4de1f29ae311a6c0972d6a3aaff7f33), the eight pins of `src/explain/` at 49cf51891c3358417affc948b99b9ce6b944042c and `docs/business-labels.md` at HEAD are checked; the D2 run manifest is checked by hash before the D2 file is read (protocol section 4).
5. **Reproducibility:** seed 42 for every seeded component; M1 protocol integrity at the start of every Pha (PHASE 4 protocol version 2 and PHASE 5 protocol version 1, then the PHASE 6 protocol once committed).
6. **Tests:** full suite in an isolated copy without `data/`, `artifacts/` and `.venv`, under a written safety proof, as in PHASE 5; the known-failure set unchanged by node ID; the hygiene test before every commit.
7. **Commits and pushes** by the Owner only, exact paths, never `git add .`; the tag by the Owner at PHASE closure.
8. **Values:** sessions never see measured values; runs touching data or artifacts are run by the Owner in the Owner's Terminal; numbers enter documents by script only, from hash-checked files.
9. **Publication rule:** aggregates only, four decimals, no count (PHASE 4 protocol section 16); per-row values stay local.
10. **Paperwork (Q-P6-1 (a)):** one contract; a one-page Pha breakdown per STEP; at most two drafts per document; one independent review in a fresh session, for the PHASE 6 protocol at STEP 6.0 Pha 3. In every file that enters a backup lot, no DEC code in a heading line, and the words for the test split opened in PHASE 4 never on a line with a number of three or more digits or a hash.
11. **Forbidden reads** for every session unless an Owner row allows it: `data/`, `artifacts/`, `docs/evidence/`, the test split opened in PHASE 4, `docs/model-card.md`, `docs/explanation-report.md` and its SVG, `docs/quyet-dinh-da-chot.md`, `docs/khao-sat-chi-so-credit-scoring.md`, `docs/tieu-chi-danh-gia-du-an.md`, `src/loading.py`, every configuration file (including `src/config.py` until the Owner row of Q-P6-12 (a) allows it at STEP 6.2), the Owner-only files and folders, the two untracked STEP 2.4 reports.
12. **Stops:** a blocking hook, a denied permission or an exit other than the one stated: stop and report; never reach the same result another way.
13. **Simulated:** the score and the limit are always called simulated, never FICO or an official score (`plan.md` principle 7).

## C. Paths (Q-P6-12 (a), Q-P6-13 (a), Q-P6-14 (a))

| Item | Path | Status |
|---|---|---|
| This contract | `plans/260925-roadmap-phase-0-10/execution-contract-phase-6.md` | proposed name |
| PHASE 6 protocol | `plans/260925-roadmap-phase-0-10/protocol-phase-6.md` | proposed name |
| Constants | `src/config.py` (Q-P6-12 (a)); read and edit allowed by an Owner row at STEP 6.2 Pha 0 | STEP 6.2 |
| Code | `src/scoring/score.py`, `grades.py`, `limit.py` and mirrored tests (Q-P6-13 (a)), list confirmed at STEP 6.2 Pha 0 | STEP 6.2 |
| Export | `artifacts/phase6/step-6-3/<run_id>/score_bands.json`, untracked, generated from the constants, SHA-256 in its run manifest; a local export only, PHASE 8 reading the constants from `src/config.py` (the path differs from `artifacts/score_bands.json` of `plan.md`, protocol section 12) | STEP 6.3 |
| Run artifacts | `artifacts/phase6/step-6-3/<run_id>/` under the artifacts root `artifacts/` of the repository (the Owner, 20:41), untracked; manifest SHA-256 in the run row | STEP 6.3 |
| D2 source | `artifacts/phase4/step-4-3/step43-calibration-01/xgboost-T/calibrated-oof.parquet` with `run-manifest.json` (Pha 1, found); the committed record holding that manifest's SHA-256 | `[CHƯA XÁC ĐỊNH]` until named by the Owner at STEP 6.2 Pha 0 (the Owner, 20:41) |
| Report | `docs/scoring-report.md` (Q-P6-14 (a); the Owner, 20:41, name checked free at 20:41), forbidden read for later sessions | approved name |
| Citation sources | a sources folder outside the repository, PDFs with SHA-256 (Q-P6-2 (a)) | STEP 6.1 |
| Drafts and records | `~/CREDIT09-local-drafts/phase6-*`, backed up under B-1 | all STEPs |

## D. STEPs and their one-page Pha breakdowns

| STEP | Objective | Real data | Gate at its end | Estimate |
|---|---|---|---|---|
| 6.0 | Contract and protocol, Pha 1 checks, independent review of the protocol, first records | no (hash and names only) | AG-P6-0 | 1.5 days |
| 6.1 | Citation check of the scorecard form in a separate session; the Owner fills the named cells of protocol section 16 by committed rows | no | rows committed before STEP 6.3 | 0.5 to 1 day, parallel with 6.0 and 6.2 |
| 6.2 | `src/scoring/` pure functions and tests on synthetic inputs, purity test, constants, export, run commands | no | Owner commit after the final run of the suite | 2 days |
| 6.3 | Development runs by the Owner: preflight, run 1 label-blind boundaries, boundaries committed, run 2 bad rate, monotone gate and lift, run 3 distributions and limits, postflight | Development only | AG-P6-RUN | 1 day |
| 6.4 | Report and thesis material by script, closure gates, handoff to PHASE 7 and PHASE 8, tag | no (published aggregates) | AG-P6-CLOSE | 1 day |

Estimates are estimates. If the total runs over: merge STEP 6.4 into STEP 6.3; the limit distribution as one descriptive line; one worked example. Never cut: revalidation, the label-blind grade rule with boundaries committed before bad rates, the monotone gate and its fallback, the purity test, the protocol review, the Development-only guard. Parallel tracks with no gate: the citation check; the thesis method sections; read-only preparation of item 8 for PHASE 7.

### D.1 STEP 6.0

| Pha | Content | Output | Gate before the next Pha | State |
|---|---|---|---|---|
| 0 | The Owner answers Q-P6-1 to Q-P6-16 and accepts the deviations of turns 1A to 2A | `owner-words-phase6-step60-q1-q16-1953.txt` | answers recorded | done (19:53) |
| 1 | M1; PHASE 5 revalidation block re-run by the Owner; D2 names-only block written, reviewed by the advisory session, run by the Owner | `d2-source-block-step60-draft-01.md`, the Owner's lines | every line equal or found | **PASS** (about 20:02, row OD-P6-1) |
| 2 | This contract and the protocol, drafts 01 and 02 (the last) | drafts | the Owner reads | drafts 01 and 02 done (turns 2B and 2C) |
| 3 | Independent review of the protocol in a fresh session | review report outside the repository | no open MATERIAL finding, or the Owner's decision on each | done: PASS WITH FINDINGS, every finding decided by the Owner (row OD-P6-2) |
| 4 | The Owner records the time the PHASE 5 supervisor letter was sent; fills or defers by name each cell of protocol section 16 (values of items 5 to 7 deferred to STEP 6.1); AG-P6-0; the Owner commits the contract, the protocol and rows OD-P6-1 and following; journal entry; backup lot | commits by the Owner | STEP 6.0 closed | pending |

### D.2 STEP 6.1 (confirmed by the Owner before the STEP starts)

| Pha | Content | Output | Gate |
|---|---|---|---|
| 0 | Sources list and the fresh session for the citation check (PHASE 4 protocol section 15 rule) | session brief | Owner confirms |
| 1 | Citation check of the log-odds scorecard form (Factor, Offset, PDO, anchor), each claim against the PDF with its page, else `[UNVERIFIED]` | citation table outside the repository | Owner reads |
| 2 | The Owner fills the named cells C-1 to C-14 of protocol section 16, each recorded as the Owner's design choice, by committed rows with tokens | `OD-P6-n` rows | committed before STEP 6.3 |

### D.3 STEP 6.2 (confirmed by the Owner before the STEP starts)

| Pha | Content | Output | Gate |
|---|---|---|---|
| 0 | File list; test safety proof; the Owner row allowing the read and edit of `src/config.py`; the committed record holding the D2 manifest SHA-256 named by the Owner | Pha plan; `OD-P6-n` rows | Owner confirms |
| 1 | Pure functions: score, points with the rounding rule, range rule, grade, limit, composite; purity test; property tests on synthetic inputs | code and tests | tests pass |
| 2 | Run commands for STEP 6.3 (label-blind boundaries, bad rate and gate, distributions and limits), each refusing without its committed cells; export of `score_bands.json` | code and tests | tests pass |
| 3 | Final run in the isolated copy (known-failure set unchanged by node ID, no new failure), hygiene test, Owner commit | commit | STEP 6.2 closed |

### D.4 STEP 6.3 (confirmed by the Owner before the STEP starts)

| Pha | Content | Output | Gate |
|---|---|---|---|
| 0 | Every cell needed by the runs committed (protocol section 16) | `OD-P6-n` | committed |
| 1 | Preflight: M1, PHASE 5 revalidation block, eight pins, labels, the D2 manifest hash, block U | Owner's lines | all equal |
| 2 | Run 1: label-blind grade boundaries on the D2 scores; the boundaries committed by an `OD-P6-n` row | run manifest; row | committed before run 2 |
| 3 | Run 2: bad rate and lift by grade on D2, monotone gate with the pre-registered fallback; run 3: score distributions (D1 and D2) and limits; run 4 `step63-examples-01`: the worked examples, right after the PHASE 5 revalidation block | run manifests; gate line | PASS, else STOP for the Owner |
| 4 | Postflight block U; AG-P6-RUN: the Owner records the gate and the run rows | `OD-P6-n` rows | AG-P6-RUN |

### D.5 STEP 6.4 (confirmed by the Owner before the STEP starts)

| Pha | Content | Output | Gate |
|---|---|---|---|
| 1 | Report and thesis material filled by script (method and results, worked examples in the PHASE 5 form) | drafts | at most one correction |
| 2 | Closure gates P6-C1 to P6-C8 | closure record | all MET or decided by the Owner |
| 3 | Handoff row to PHASE 7 and PHASE 8 (May use, Must preserve, Must not infer, Must revalidate); journal entry; tag by the Owner | closure commit | AG-P6-CLOSE |

## E. Gates

| Gate | Where | Granted by | Allows |
|---|---|---|---|
| AG-P6-0 | end of STEP 6.0 | Owner, after the protocol review | the commit of this contract and the protocol; STEP 6.2 starts |
| AG-P6-RUN | end of STEP 6.3 | Owner, after the monotone gate passed | STEP 6.4 |
| AG-P6-CLOSE | end of STEP 6.4 | Owner | the PHASE 6 closure commit and the tag |

## F. PHASE 6 closure gates

| # | Gate |
|---|---|
| P6-C1 | protocol committed and reviewed before any PHASE 6 run |
| P6-C2 | revalidation equal before every run that loads the locked entry or uses reason codes; D2 manifest hash equal before D2 is read; protocol hashes equal (M1) |
| P6-C3 | grade rule label-blind; boundaries committed before any bad rate was computed |
| P6-C4 | bad rate strictly decreasing by grade on pooled D2, reported as `PASS without merge` or `PASS after k merges`, with at least C-14 grades |
| P6-C5 | `src/scoring/` pure, with its purity test; constants in one tracked place; `score_bands.json` a generated export with its hash |
| P6-C6 | points sum to the shown score by the rounding rule, except for clipped rows (protocol section 7); reason codes from the locked entry only |
| P6-C7 | no read of the test split opened in PHASE 4; the unlock log unchanged at count 1 with its one event |
| P6-C8 | hygiene before every commit; no count published; values in documents by script; score and limit called simulated |

## G. Permission template for every working-session message

Each Owner message ends with: "Tôi sẽ duyệt: … / Tôi sẽ từ chối: … / Ngoài danh sách: từ chối, phiên dừng và báo." Every command of a session is preceded by one sentence "Exit mong đợi:" that states every line it prints.

## H. `OD-P6-n` rows (text approved by the Owner when committed)

| ID | Proposed content | When |
|---|---|---|
| OD-P6-1 | Opening record of PHASE 6. PHASE 5 closed on `main` at d37a11f2256db6f2a6838933eae810aa2db1f5b0 (the journal entry of the closure, after row OD-P5-16 at 4f1b1eb48119027178a086ad67a82c3b002a2ed4), with the annotated tag `phase5-closed` on that commit. The Owner opened PHASE 6 at 15:45 on 2026-11-22 ("Mở PHASE 6 ngay", `owner-words-phase6-opening-1545.txt`, d46b70a42eb2c59c1696950c023b7839575d8ffecd5ff439cfa578ba4514f8f2); the session "Phase 6 Step 6.0" opened at 19:37 under the prompt `phase6-step60-prompt-advisor-01.txt` (4499a896c11e001ec17423e5cd79af86400141100f4578d564261e6fe15d8db7). PHASE 5 supervisor letter (Q-P5-14 (a), item A.1 of the questions file): `supervisor-letter-p5-draft-01.md`, with the filled attachment kept by the Owner, not sent at 15:45 nor at 19:53, sent by the Owner at 21:41 on 2026-11-22. Deviations of STEP 6.0 accepted by the Owner: D-1 (the expected sentence of the first `date` named the wrong weekday; exit as stated) and D-2 (a read of the PHASE 4 contract copy wider than rows OD-P4-8 to OD-P4-10, taking in row OD-P4-6; no value of that row typed, printed or written; the session stopped), accepted at 19:41 (`owner-msg-phase6-step60-turn01b-1941.txt`, b339c564301cc4d13755a705ac6d2a0c7a17c43ea6abea9903a665c848154a3f), with the rule that no 64-hex string of row OD-P4-6 or of row OD-P5-14 is typed, printed, written or quoted, not even a prefix, and the PHASE 4 contract not read again; D-3 (the order of the lines of a name check stated differently from the order printed) and D-4 (the plan names Q-P6-1 to Q-P6-14, the questions file Q-P6-1 to Q-P6-16, which governs), accepted at 19:53 (`owner-msg-phase6-step60-turn02a-1953.txt`, d8903964a00d63a9a0949bfdc78debdf8a530c8854d1574506f68ab90b9f1167); D-5 (a hash command printed one line more than stated, the added source path; values equal), accepted at 20:03 (`owner-msg-phase6-step60-turn02b-2003.txt`, f5ee63dffcaa78df7c45bee1b231b8ce3be75938a7bb541c42d4b3e6fc591fa8); D-6 (the expected sentence of a copy-and-hash command counted a line for `cp -n`, which prints nothing; values equal), accepted at 20:41 (`owner-msg-phase6-step60-turn02c-2041.txt`, b0c3ad202acf8f109a1872f43cae79aff34013e16a59f01c70332dec9025efa9); D-7 (the expected sentence of the name check of turn 2D named eight lines; the command held seven paths and printed seven lines; exit and names as stated), accepted at 21:17 (`owner-msg-phase6-step60-turn02e-2117.txt`, b81cb7d3c81d451eb2c489a1a2b5a863441c01daa60b782fc098937aeb6916f1). Extension of the handoffs (protocol section 2): beyond the May use of rows OD-P5-16 and OD-P4-8, PHASE 6 uses the D2 file, the cross-fitted calibrated out-of-fold file of xgboost-T of run `step43-calibration-01`, for the grade boundaries, the bad rate, the monotone gate and the lift only, read through its run manifest checked by hash (Q-P6-7 (a), Q-P6-8 (a); the Owner, 21:02, finding R60-1). Answers Q-P6-1 to Q-P6-16 of `questions-phase6-draft-01.md` (a7bf07bd368fbefb5af6c719c4b9e8b9dd1987d2118312b591aee86ae5bdc017): each option (a), as recommended, the Owner's words of 19:53 (`owner-words-phase6-step60-q1-q16-1953.txt`, 494d29406301cb624eda7c95ac0eb00032c6ff34be42f152b02456181532e4b9); for Q-P6-6 whether the shown score is an integer or carries decimals is set by the Owner at STEP 6.1 with the values of items 5 to 7. STEP 6.0 Pha 1, PASS: at about 20:02 the Owner ran in the Owner's Terminal, each through `/bin/bash`, the PHASE 5 revalidation block `phase5-revalidation-block-draft-01.md` (cca61210bd371023b6f64ccc8fc36386d4de1f29ae311a6c0972d6a3aaff7f33): `protocol equal`, `refit manifest equal`, `refit equal`, `calibrator equal`, `REVALIDATION: equal 4 of 4`, `block exit: 0`; and the D2 names-only block `d2-source-block-step60-draft-01.md` (8a4111a839577d3cc838a69ef4e05534391668b32cc0f5238c9e630892660912), reviewed by the advisory session at 20:01: `artifacts root: present`, `calibration run folder: present`, `run manifest: present`, `calibrated out-of-fold file of xgboost-T: present`, `D2 SOURCE: found (file and manifest present)`, `block exit: 0`; so D2 is used through the hash of that run manifest and is not rebuilt (Q-P6-8 (a)). All sources kept outside the repository. No measured value and no count is recorded. Token: none in this row; the token of AG-P6-0 is written only at STEP 6.0 Pha 4. | AG-P6-0 |
| OD-P6-2 | Approval of the PHASE 6 protocol version 1, `plans/260925-roadmap-phase-0-10/protocol-phase-6.md`, SHA-256 d4bf06ca4f6ba41829fb6b788526108b6d7d2093061f1b0dc82a1d89b4a0ccaf, with its version register (protocol section 17: version 1; SHA-256: the value of this row; commit: the commit of this row, recorded in the STEP 6.0 closure journal entry; created by this row; the date of that commit). Drafted as `protocol-phase-6-draft-01.md` (b3fccfc03b6ac588c796757ec0722069c3170cc59b6dbe00877ec6b4f21a1978) and `protocol-phase-6-draft-02.md` (164a8690d121b23f2a5ea096a51bc6692a61abde2c69108e3f5ae291c04ddf80) in the session "Phase 6 Step 6.0". Independent review of draft 02 in the fresh session "Phase 6 Step 6.0 review": `review-p60-protocol-report-draft-01.md` (a8f88e9cb33a664cbb69fbcd01872f510714c6dded5cf9afb8c1732ed074fac1, 84 lines), verdict PASS WITH FINDINGS, eight MATERIAL findings (R60-1 to R60-8), eight MINOR (R60-9 to R60-16) and three NOTE (R60-17 to R60-19). The Owner's decisions of 21:02 (`owner-words-phase6-step60-review-2102.txt`, 58b8db422cfbecda5b19a25c11b392c7ed1aaebd5597f4d284c916fb2ce0e82a): every finding fixed as its proposed fix, with the Owner's own choices for R60-1 (an extension by row OD-P6-1 for the D2 file), R60-2 (a limitation, and the row filling C-6 and C-7 states which PHASE 4 results were known), R60-3 (the gate line `PASS without merge` or `PASS after k merges`, and the new cell C-14, the smallest number of grades accepted after merges, below which the run stops for the Owner), R60-4 (equal cut points or an empty grade make run 1 refuse and stop for the Owner), R60-5 (a merged grade takes the limit parameters of the worse of the merged grades, none set again after a bad rate is seen), R60-6 (`src/config.py` the single source of record, the tokens recording the Owner's approval, each run and a test comparing the two, the cut points and merged boundaries written into `src/config.py` by a commit with its own row before use), R60-7 (the limit amount of a worked example shown only at the cap or zero, otherwise "income-based, amount not shown"), R60-8 (example rows by the rule of PHASE 5 protocol section 13, in run `step63-examples-01` after run 3, right after the PHASE 5 revalidation block), R60-9 (the PHASE 5 additivity run `step52-additivity-01` covered all Development rows; the score from the calibrated log-odds of the product path), R60-16 (the achieved minimum and maximum kept as order statistics), R60-18 (the export path difference from `plan.md`; PHASE 8 reads the constants from `src/config.py`) and R60-19 (the same-person limitation, DEC-029 and the income-distribution line added to the limitations); applied by `phase6-review-changes-draft-01.md` (09e5d819805654d3a05dd403acc02fbe2eee29cca37f216c979ccb8b0dc46c0d) to give the final text `protocol-phase-6-final-01.md`, kept outside the repository. Two deviations of the review session, accepted by the Owner at 21:02 (`owner-msg-phase6-step60-turn02d-2102.txt`, 89c8d9a57e44414f1855f91c367bd831f98896fabf5816cb1cf56e82838aac9a): a `shasum` and a read of the last three lines of its own report to count its lines; the expected sentence of a `date` command naming the wrong weekday. AG-P6-0 is granted by the Owner by the commit of this row with this contract and the protocol version 1. No measured value and no count is recorded. [AG-P6-0: OWNER-APPROVED; PROTOCOL: VERSION 1] | AG-P6-0 |
| OD-P6-3 and following | STEP 6.1: the citation table and the named cells C-1 to C-14 of protocol section 16, each by a token `[P6 …: OWNER-APPROVED; …]`; STEP 6.2: the read and edit of `src/config.py`, the record holding the D2 manifest hash; STEP 6.3: the committed boundaries, the run rows and AG-P6-RUN; STEP 6.4: the closure row with AG-P6-CLOSE and the handoff | as named |

## I. Questions of draft 01, answered by the Owner at 20:41

Source: `owner-words-phase6-step60-drafts-2041.txt` (ab4643f4ebc6d36d0da72cccbce43bb51ad71befad70c2a446f94c3b3d50fc71).

1. OD-P6-1, the time the PHASE 5 supervisor letter was sent: still open; the Owner gives it before Pha 4, and the placeholder of row OD-P6-1 stays until then (the Owner, 20:41).
2. C, the committed record holding the SHA-256 of the run manifest of `step43-calibration-01`: still open, `[CHƯA XÁC ĐỊNH]`; the Owner names it at STEP 6.2 Pha 0, and the code extracts the value by command, never typed (the Owner, 20:41).
3. C, the name of the PHASE 6 report: answered, `docs/scoring-report.md`, the name checked free at 20:41 (the Owner, 20:41).
4. D-6 of turn 2B: answered, accepted and added to row OD-P6-1 (the Owner, 20:41).
5. The artifacts root of the PHASE 6 runs of STEP 6.3: answered, the artifacts root `artifacts/` of the repository, as in PHASE 5 and as the D2 block found (the Owner, 20:41).
