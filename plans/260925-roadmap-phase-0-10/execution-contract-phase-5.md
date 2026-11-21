# PHASE 5 execution contract

**Status:** Version 1, final text for commit, built in turn 2F of the session "Phase 5 Step 5.0" on 2026-11-21 (STEP 5.0 Pha 4) from `execution-contract-phase-5-draft-02.md` (SHA-256 5a25134768a4eb91ce11d029e231eede8958181688ee649bac5acbbfcd847dac), the review changes `phase5-review-changes-draft-01.md` (a97c86285f2de27d867193b36f01f2aedff33836b4879d25c2549e5b5184f8d6) and the Owner's values and decisions of 17:28 on 2026-11-21 (`owner-msg-phase5-step50-turn02f-1728.txt`), all kept outside the repository. Approved by the Owner at AG-P5-0 by the commit of this text as `plans/260925-roadmap-phase-0-10/execution-contract-phase-5.md`, with the protocol `protocol-phase-5.md` (row OD-P5-5). Sources of draft 02: `plan-phase5-draft-01.md`, `brainstorm-phase5-draft-02.md`, `questions-phase5-draft-01.md`, `owner-words-phase5-step50-q1-q14-1628.txt`, `phase5-revalidation-record-draft-01.md`, the structure of `execution-contract-phase-4.md` at HEAD, and row OD-P3-173 of `execution-plan-phase-3.md` at HEAD (form of its token only). A cell not yet settled is `[CHƯA XÁC ĐỊNH]` and listed in section I. No measured value, no count of the data, no hash of row OD-P4-6, no hash read from the PHASE 3 plan and no hash of a file under `artifacts/` appears here.

The sealed test split is the part of the data sealed since PHASE 2 and opened once in PHASE 4; it is never read in PHASE 5.

## A. Scope

PHASE 5 explains the locked model of PHASE 4 (entry xgboost-T with its Platt calibrator, row OD-P4-6) on Development data only: TreeSHAP set-up and feasibility, the end-to-end additivity check, global and local explanations, English business labels from the official dataset description (DEC-059), and the comparison of SHAP with the WOE scorecard (`plan.md` PHASE 5). Out of scope: score points and their rounding (PHASE 6), What-if (PHASE 7), API, UI and demo profiles (PHASE 8, 9), fairness (PHASE 11), any new model, retuning, recalibration or dependency, and any read of the sealed test split. This contract is the single execution contract of PHASE 5 (Q-P5-1 (a)); it holds the one-page Pha breakdown of each STEP, each confirmed by the Owner before its STEP starts.

## B. Common rules (every PHASE 4 control unchanged)

1. **Handoff OD-P4-8 binds PHASE 5:** May use the locked refit of xgboost-T and its Platt calibrator by the hashes of OD-P4-6 checked by command before use, protocol version 2 of PHASE 4, the model card and the published aggregates; Must preserve the unlock log at count 1 with its one event and no further read of the sealed test split, the lock row, the grant row and protocol version 2 unchanged, DEC-029 and the same-person limitation; Must not infer a significant difference between entries, a shift of the model from a value outside the Development band, or reason codes from a model other than the locked entry; Must revalidate the four items before any PHASE 5 run.
2. **Data:** every PHASE 5 run reads Development rows only; the explanation code refuses any other row set and a test proves the refusal.
3. **Pre-registration:** the PHASE 5 protocol, its explainer, additivity statistic, ranking rule, label grammar, comparison measures and publication rule are approved and committed at AG-P5-0, before any explanation run; every threshold cell is filled or deferred by name at STEP 5.0 Pha 4; a change after AG-P5-0 needs a protocol amendment with its `OD-P5-n` row, before the run it affects; no threshold changes after a result of the run it governs is known.
4. **Revalidation:** the block of `phase5-revalidation-block-draft-01.md` is run by the Owner at STEP 5.0 Pha 1 (done, OD-P5-3) and again right before the first explanation run of STEP 5.2; the explanation code checks the same four values before it loads anything and refuses on a mismatch.
5. **Reproducibility:** seed 42 for every seeded component (OD-P3-39); M1 protocol integrity at the start of every Pha (PHASE 4 protocol version 2 until the PHASE 5 protocol is committed, then both).
6. **Tests:** full suite in the isolated copy without `data/` and `.venv`, under a written safety proof, as in PHASE 3 and PHASE 4; the hygiene test before every commit (OD-P3-53).
7. **Commits and pushes** by the Owner only, exact paths, never `git add .`; the tag by the Owner at PHASE closure.
8. **Values:** sessions never see measured values; runs touching data or artifacts are run by the Owner in the Owner's Terminal; numbers enter documents by script only, from hash-checked files.
9. **Publication rule:** aggregates only, four decimals, no count (as PHASE 4 protocol section 16); per-row values stay local (section 13 of the protocol).
10. **Paperwork (Q-P5-1 (a)):** one contract; a one-page Pha breakdown per STEP; at most two drafts per document; one independent review in a fresh session, for the PHASE 5 protocol at STEP 5.0 Pha 3 (Q-P5-12 (a)). In every file that enters a backup lot, no DEC code is placed in a heading line (a line starting with `#`); the DEC code goes in the first sentence of the paragraph (Owner, 16:53 on 2026-11-21).
11. **Forbidden reads** for every session unless an Owner row allows it: `data/`, `artifacts/`, `docs/evidence/`, the sealed test split, `docs/model-card.md`, `docs/quyet-dinh-da-chot.md`, the Owner-only files, pin files, `/Users/tranhien/credit09-run-inputs/` and `/Users/tranhien/credit09-p44-opening/`. Allowed by the Owner on 2026-11-21 at 16:53: `execution-plan-phase-3.md` at HEAD, read once in turn 2D for the form of the token of row OD-P3-173 only; no other PHASE 3 file.
12. **Stops:** a blocking hook, a denied permission or an exit other than the one stated: stop and report; never reach the same result another way.

## C. Paths (Q-P5-13 (a))

| Item | Path | Status |
|---|---|---|
| This contract | `plans/260925-roadmap-phase-0-10/execution-contract-phase-5.md` | approved name (Q-P5-13 (a)) |
| PHASE 5 protocol | `plans/260925-roadmap-phase-0-10/protocol-phase-5.md` | approved name (Q-P5-13 (a)) |
| Business-label dictionary | `docs/business-labels.md` | approved name (Q-P5-13 (a)) |
| Code | `src/explain/` and tests mirroring it (file list fixed in STEP 5.1 Pha 0) | STEP 5.1 |
| Run artifacts | `artifacts/phase5/<step>/<run_id>/`, untracked; manifest SHA-256 in the STEP records | STEP 5.2 |
| lr_woe-T refit and its manifest | given by the Owner at STEP 5.1 Pha 0 | `[CHƯA XÁC ĐỊNH]` until then |
| Drafts and records | `~/CREDIT09-local-drafts/phase5-*`, backed up under B-1 | all STEPs |

## D. STEPs and their one-page Pha breakdowns

| STEP | Objective | Real data | Gate at its end | Estimate |
|---|---|---|---|---|
| 5.0 | Contract and protocol, revalidation, independent review of the protocol, first records | no (hash only) | AG-P5-0 | 1.5-2 days |
| 5.1 | Explanation code and tests on synthetic models; feature-name extraction by the Owner, then the label dictionary and its coverage test; the lr_woe-T revalidation block | no (feature names only) | Owner commit after the final run of the suite | 2-2.5 days |
| 5.2 | Development runs by the Owner: revalidation re-runs, additivity gate, global and local explanations, SHAP versus WOE | Development only | AG-P5-RUN | 1-1.5 days |
| 5.3 | Report and thesis material by script, closure gates, handoff to PHASE 6, tag | no (published aggregates) | AG-P5-CLOSE | 1 day |

Estimates are estimates. If the total runs over: merge STEP 5.3 into STEP 5.2; defer binned dependence summaries and any interaction analysis, recorded as not done; keep the comparison to the three measures of the protocol. Never cut: revalidation, the end-to-end additivity gate, the label coverage gate, the Development-only guard, the protocol review. Parallel tracks with no gate: thesis method sections; the Owner's decision on the web minimal-scope proposal; the citation check of the PHASE 6 anchor and PDO source.

### D.1 STEP 5.0

| Pha | Content | Output | Gate before the next Pha | State |
|---|---|---|---|---|
| 0 | The Owner answers R-P5-1 and Q-P5-1 to Q-P5-14 | `owner-words-phase5-step50-q1-q14-1628.txt` | answers recorded | done (OD-P5-2) |
| 1 | M1; revalidation block written, reviewed by the advisory session, run by the Owner | `phase5-revalidation-block-draft-01.md`, `phase5-revalidation-record-draft-01.md` | every line equal | **PASS** (OD-P5-3) |
| 2 | This contract and the protocol, drafts 01 and 02 (the last) | drafts | the Owner reads | done in turns 2C and 2D |
| 3 | Independent review of the protocol in a fresh session | review report outside the repository | no open MATERIAL finding, or the Owner's decision on each | done: PASS WITH FINDINGS, every finding decided by the Owner (OD-P5-5) |
| 4 | The Owner fills or defers each threshold cell of protocol section 15 (τ deferred by name to after STEP 5.1 Pha 1); AG-P5-0; the Owner commits the contract, the protocol and rows OD-P5-1 and following; journal entry; backup lot | commits by the Owner | STEP 5.0 closed | pending |

### D.2 STEP 5.1 (confirmed by the Owner before the STEP starts)

| Pha | Content | Output | Gate |
|---|---|---|---|
| 0 | File list under `src/explain/` and `tests/`; test safety proof; the Owner re-runs `phase5-revalidation-block-draft-01.md` right before the feature-name extraction; feature-name extraction command written by the session, reviewed, run by the Owner (Q-P5-9 (a)), names only into a record outside the repository; the Owner gives the paths of the lr_woe-T refit and its manifest, and the session writes the lr_woe-T revalidation block of OD-P5-4; the open cells of protocol sections 4, 5, 6, 8, 10 and 11 settled, each by a committed `OD-P5-n` row | Pha plan; feature-name record; lr_woe-T block | Owner confirms |
| 1 | Loader with in-code hash check; TreeSHAP on the margin; Platt composition; additivity statistic on the grouped contributions against the unmodified PHASE 4 scoring function, with the negative-control tests of protocol section 6; grouping; reason-code ranking; Development-only guard and its refusal tests (protocol section 4); feasibility and timing test on synthetic models with the pinned versions | code and tests | tests pass; then the Owner sets τ by a committed `OD-P5-n` row, before any Development run |
| 2 | WOE contributions of lr_woe-T and the three comparison measures (if OD-P5-4 is committed); label dictionary by the grammar of the protocol and its coverage test | code, tests, `docs/business-labels.md` draft | tests pass |
| 3 | Final run in the isolated copy (known-failure set unchanged by ID, no new failure), hygiene test, Owner commit | commit | STEP 5.1 closed |

### D.3 STEP 5.2 (confirmed by the Owner before the STEP starts)

| Pha | Content | Output | Gate |
|---|---|---|---|
| 0 | Any open cell needed by the runs filled by the Owner (protocol section 15) | `OD-P5-n` | committed |
| 1 | Preflight: M1, the revalidation block re-run by the Owner, the lr_woe-T revalidation block of OD-P5-4 run by the Owner, the hash check of the Development feature file and the split record, and the unlock-log check (count 1, one event) | Owner's results | all equal |
| 2 | Additivity run on Development | run manifest; PASS or FAIL line | PASS, else STOP for the Owner |
| 3 | Global and local explanation runs; comparison run | run manifests; aggregates by script | Owner reads |
| 4 | Postflight unlock-log check (count 1, one event); AG-P5-RUN: the Owner records the gate and the run rows | `OD-P5-n` rows | AG-P5-RUN |

### D.4 STEP 5.3 (confirmed by the Owner before the STEP starts)

| Pha | Content | Output | Gate |
|---|---|---|---|
| 1 | Comparison report and explanation section filled by script; thesis material (method and results chapters; the three local examples of protocol section 13 under Q-P5-8 (b)) | drafts | at most one correction |
| 2 | Closure gates P5-C1 to P5-C8; supervisor material sent again (Q-P5-14 (a)) | closure record | all MET or decided by the Owner |
| 3 | Handoff row to PHASE 6 (May use, Must preserve, Must not infer, Must revalidate); journal entry; tag by the Owner | closure commit | AG-P5-CLOSE |

## E. Gates

| Gate | Where | Granted by | Allows |
|---|---|---|---|
| AG-P5-0 | end of STEP 5.0 | Owner, after the protocol review | the commit of this contract and the protocol; STEP 5.1 starts |
| AG-P5-RUN | end of STEP 5.2 | Owner, after the additivity gate passed | STEP 5.3 |
| AG-P5-CLOSE | end of STEP 5.3 | Owner | the PHASE 5 closure commit and the tag |

## F. PHASE 5 closure gates

| # | Gate |
|---|---|
| P5-C1 | protocol committed and reviewed before any explanation run |
| P5-C2 | revalidation of OD-P4-6 equal before every run; protocol hash equal (M1) |
| P5-C3 | end-to-end additivity gate passed at the Owner's tolerance on Development |
| P5-C4 | explanations shown to a user from the locked entry only; artifacts local and untracked; hashes recorded |
| P5-C5 | label coverage of every displayable feature; each label official or derived with its source |
| P5-C6 | comparison descriptive; no significance claim; limitations stated |
| P5-C7 | no read of the sealed test split; the unlock log unchanged at count 1 with its one event |
| P5-C8 | hygiene before every commit; no count published; values in documents by script |

## G. Permission template for every working-session message

Each Owner message ends with: "Tôi sẽ duyệt: … / Tôi sẽ từ chối: … / Ngoài danh sách: từ chối, phiên dừng và báo." Every command of a session is preceded by one sentence "Exit mong đợi:" that states every line it prints.

## H. `OD-P5-n` rows (text approved by the Owner when committed)

| ID | Proposed content | When |
|---|---|---|
| OD-P5-1 | Opening record of PHASE 5 (R-P5-1). The supervisor letter of sub-step 3.4 was sent by the Owner by Outlook at about 15:35 on 2026-11-21 with the two filled files of draft 02 attached (the Teams upload failed on a storage quota); a short Teams message followed; the text was edited by the Owner, adds the planned PHASE 5 to PHASE 11 work and contains no measured value. The Owner declined at 15:45 an off-machine copy of the run outputs and the Owner-only files: an accepted risk, not raised again unless something changes. The Owner opened PHASE 5 at 15:46 while waiting for the supervisor's reply. Source: `owner-words-phase5-opening-1549.txt` (SHA-256 3e6e0789e6f758facb4ced9954de889e11b6b0593b97e183e9c30fcc427aea4e), kept outside the repository. No measured value is recorded. | AG-P5-0 |
| OD-P5-2 | The Owner's answers to Q-P5-1 to Q-P5-14 at about 16:28 on 2026-11-21: "Theo khuyến nghị", each option (a) except Q-P5-3 (c) and Q-P5-8 (b), with the conditions: lr_woe-T used for the comparison only, never for a reason code shown to a user, its hashes revalidated by command before use (Q-P5-6); local examples without identifier, without raw feature values, with rounded contributions only (Q-P5-8); the feature-name command written and run before the label dictionary of STEP 5.1 (Q-P5-9); the new name `docs/business-labels.md` and the other paths of Q-P5-13 (a) approved; the additivity tolerance, k and the sample size if needed `[CHƯA CHỐT]` until STEP 5.0 Pha 4. The Owner's answers of 16:53 to the open questions of drafts 01 (Spearman; the example-row rule; the R(x) rule; L in minutes; the deferrals to STEP 5.1 Pha 0; no DEC code in a heading line). Sources: `questions-phase5-draft-01.md` (ac77efabcdde403c7373f1dcbef834cb0866f07dc7674f5fce1c603766a77973), `owner-words-phase5-step50-q1-q14-1628.txt` (0d079151d246bfee8601d8d5a685158c95df36edc95133f6512e3e9e5883b9ae) and `owner-msg-phase5-step50-turn02d-1653.txt` (924022ae8abe97d473728b3366c9dd993193c41b77e7d2581c115727a54465a4), kept outside the repository. | AG-P5-0 |
| OD-P5-3 | Record of the STEP 5.0 Pha 1 gate, PASS: the Owner ran `phase5-revalidation-block-draft-01.md` (cca61210bd371023b6f64ccc8fc36386d4de1f29ae311a6c0972d6a3aaff7f33), reviewed by the advisory session at 16:43, once in the Owner's Terminal at about 16:44 on 2026-11-21 against HEAD `998bc99e1f1c397fa2787ce132522b32de3995c8`: `protocol equal`, `refit manifest equal`, `refit equal`, `calibrator equal`, `REVALIDATION: equal 4 of 4`, `block exit: 0`, as recorded in `phase5-revalidation-record-draft-01.md` (SHA-256 29c74b2bd8d0515b8dcf0ec68e361e7f3e579f55038befb079f5886110b788f5), kept outside the repository; re-run right before the first explanation run of STEP 5.2. No hash value of row OD-P4-6 is recorded here. | AG-P5-0 |
| OD-P5-4 | Use of the lr_woe-T refit (PHASE 3 refit run `step38-refit-lr_woe-T-01`, approved by row OD-P3-173 of the PHASE 3 plan, its run row OD378-17) for the SHAP versus WOE comparison only (Q-P5-6 (a)): never for a reason code shown to a user, never for a score, never for a selection. Row OD-P3-173 at HEAD carries the token `[REFIT APPROVAL: OWNER-APPROVED; MODEL: lr_woe; CONFIGURATION: T; RUN: step38-refit-lr_woe-T-01; SOURCE-RUN: step34-tmain-01; PROTOCOL-SHA256: …]`, whose only hash is that of the PHASE 3 protocol; it holds no hash of the refit or of its manifest. The manifest hash is recorded in the contract row of the run, OD378-17, which is not in the PHASE 3 plan (row OD-P3-180: "recorded in the contract rows of their runs"); the file holding row OD378-17 and the paths of the refit and its manifest are `[CHƯA XÁC ĐỊNH]` until the Owner gives them at STEP 5.1 Pha 0. Before its first use the Owner runs a revalidation block, written by a session at STEP 5.1 Pha 0 and reviewed, that extracts by command the manifest hash from the committed run row and compares it with the manifest file, then compares the single artifact the manifest lists with the digest the manifest records, printing equal, differs or missing only; it runs at STEP 5.2 Pha 1; a line other than equal stops the comparison run. OD-P4-8 "Must not infer" is unchanged: no reason code comes from a model other than the locked entry. | AG-P5-0, used in STEP 5.2 |
| OD-P5-5 | STEP 5.0 Pha 3 and Pha 4, AG-P5-0. The independent review of the protocol draft 02 in the fresh session "Phase 5 Step 5.0 review" (`review-p50-protocol-report-draft-01.md`, SHA-256 bc044c7f2d90591c547664c6306f5fd95be0b42e62898ef273bae9867f87b2be, verdict PASS WITH FINDINGS, findings R50-1 to R50-16, three MATERIAL); the Owner accepted every finding with its proposed fix and the choices recorded in `owner-msg-phase5-step50-turn02e-1713.txt` (7da4d3b9ada5c4160dcc8a728c595fb193ff55a77c5c4ae653c159be4de7bb7e), applied by `phase5-review-changes-draft-01.md` (a97c86285f2de27d867193b36f01f2aedff33836b4879d25c2549e5b5184f8d6). The Owner's values and decisions of about 17:28 on 2026-11-21 (`owner-msg-phase5-step50-turn02f-1728.txt`, 4efa7ebd72f8e3add37cd175c8c6a4a0d8f4dd4211fdafa2921d370802960dd3): k = 4; L = 60 minutes; n = 50000; m = 20; s_min = 10; τ deferred, set after the feasibility test of STEP 5.1 Pha 1 and before any Development run by a committed `OD-P5-n` row; a row with no shared feature left in the denominator of the sign measure is left out of the average and the share of rows left out is reported as a share; the sections whose choices the code reads from tokens are 5, 6, 7, 8, 10 and 11. AG-P5-0 is granted by the Owner by the commit of this contract and of the protocol version 1, after the advisory session checked their diff against drafts 02; all sources kept outside the repository. No measured value is recorded. [AG-P5-0: OWNER-APPROVED; K: 4; L-MINUTES: 60; N: 50000; M: 20; S-MIN: 10; TAU: DEFERRED] | AG-P5-0 |

## I. Open questions of this draft

1. OD-P5-3, the SHA-256 of the Pha 1 record: answered by the Owner's message of 16:53; filled.
2. OD-P5-4, the form of the PHASE 3 token: answered by the read of row OD-P3-173 at HEAD in turn 2D (the token holds no refit or manifest hash); still `[CHƯA XÁC ĐỊNH]`: the file holding row OD378-17 and the paths of the lr_woe-T refit and its manifest, given by the Owner at STEP 5.1 Pha 0 (the Owner's message of 16:53).
3. The feature-name extraction at STEP 5.1 Pha 0: answered (16:53), as draft 01.
4. Reading `execution-plan-phase-3.md` for OD-P5-4: answered (16:53), allowed once in turn 2D, done.
5. Whether the lr_woe-T block may read the committed file holding row OD378-17 by `git show HEAD:` (the file name to be given by the Owner at STEP 5.1 Pha 0).
