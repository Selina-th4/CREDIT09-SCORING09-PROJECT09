# PHASE 4 execution contract

**Status:** Version 1, approved by the Owner at AG-P4-0 (rows OD-P4-1 to OD-P4-4 and OD-P4-11 of section H). Drafted as `execution-contract-phase-4-draft-01.md` to `execution-contract-phase-4-draft-04.md` (draft 04 SHA-256 `b5d526d57ef42db771dd4c6705d8a7ffecb5f8ed391b8b955e5532c04e8e571c`), kept outside the repository, with the protocol `protocol-phase-4.md` version 1. It supersedes the PHASE 4 plan draft. Every numeric threshold stays `[CHƯA CHỐT]`. No measured value and no SHA-256 of a PHASE 3 output appears here.

The sealed test split is the part of the data sealed since PHASE 2 and opened once in PHASE 4 (DEC-028, DEC-056).

## A. Scope

PHASE 4 evaluates, calibrates and benchmarks the five frozen PHASE 3 candidates with the metrics of `plan.md` PHASE 4, selects and locks one model by a rule registered before any calibrated metric exists, opens the sealed test split once to evaluate only the locked model, and writes the model card. Out of scope: SHAP artifacts (PHASE 5, DEC-032), score scaling (PHASE 6), any new model, ensemble, retuning or dependency, the fairness audit (PHASE 11). This contract is the single execution contract of PHASE 4 (Q4-1 (B)); it holds the one-page Pha breakdown of each STEP, each confirmed by the Owner before its STEP starts.

## B. Common rules (every PHASE 3 control unchanged)

1. **Order** (PHASE 3 plan §13): calibrate the candidates on Development OOF; evaluate the calibrated OOF; select and lock; one opening of the sealed test split (the DEC-056 event); evaluate only the locked model; report everything; no change afterwards.
2. **Sealing:** the sealed test split is opened only at AG-OPEN, once; the unlock count is 0 before and 1 after; seal checks S-1 to S-3 at AG-LOCK, before AG-OPEN and at closure; DEC-029 (preprocessing inside each fold-train) unchanged; runs load Development only until the opening.
3. **Pre-registration:** the PHASE 4 protocol, its metric definitions, calibrator rule, inference method, selection rule and gate structure are approved and committed at AG-P4-0, before any calibrated metric; a change after that needs a protocol amendment with its `OD-P4-n` row, before AG-LOCK; nothing changes after AG-OPEN.
4. **Gates on CV:** every selection gate is measured on cross-fitted calibrated Development OOF; no pass/fail gate is measured on the sealed test split.
5. **Reproducibility:** seed 42 for every seeded component (OD-P3-39); registered re-runs as the protocol states; M1 protocol integrity at the start of every Pha.
6. **Out-of-fold files** are read only at the location their source manifest gives, never a copy; STEP 4.3 Pha 1 re-checks them right before the read (protocol §12).
7. **Tests:** full suite in the isolated copy without `data/` and `.venv`, under a written safety proof, as in PHASE 3; the hygiene test before every commit (OD-P3-53).
8. **Commits and pushes** by the Owner only, exact paths, never `git add .`; tags by the Owner at PHASE closure (PHASE 3 plan §3 rules 3 and 10).
9. **Publication rule (D9):** aggregate figures only, four decimals, no count that reveals the size of the sealed test split.
10. **Paperwork (Q4-1 (B)):** one contract; a one-page Pha breakdown per STEP; at most two drafts per document; an independent review in a fresh session only for the PHASE 4 protocol (STEP 4.0 Pha 3) and for the opening command file (STEP 4.4 Pha 1).
11. **Forbidden reads** for every session unless an Owner row allows it: `data/`, `artifacts/`, `docs/evidence/`, the sealed split, the decision record `docs/quyet-dinh-da-chot.md` (OD-P3-42), the four Owner files of OD-P3-49, pin files and `/Users/tranhien/credit09-run-inputs/`.
12. **Stops:** a blocking hook, a denied permission or an exit other than the one stated: stop and report; never reach the same result another way.

## C. Paths

| Item | Path | Status |
|---|---|---|
| This contract | `plans/260925-roadmap-phase-0-10/execution-contract-phase-4.md` | [PROPOSED] (Q-P4-26) |
| PHASE 4 protocol | `plans/260925-roadmap-phase-0-10/protocol-phase-4.md` | [PROPOSED] (Q-P4-26) |
| Survey | `docs/khao-sat-chi-so-credit-scoring.md`, rewritten (Q-P4-12 (b)) | STEP 4.1 |
| Model card | `docs/model-card.md` | STEP 4.4 |
| Code | `src/models/` (file list fixed in STEP 4.2 Pha 0, UD-23) | STEP 4.2 |
| Run artifacts | `artifacts/phase4/<step>/<run_id>/`, untracked; manifest SHA-256 in the STEP records | STEP 4.3, 4.4 |
| Drafts and records | `~/CREDIT09-local-drafts/phase4-*`, backed up under B-1 | all STEPs |
| Originals for STEP 4.1 | `~/CREDIT09-local-drafts/phase4-sources/` (proposed, Q-P4-11) | STEP 4.1 |

## D. STEPs and their one-page Pha breakdowns

| STEP | Objective | Real data | Gate at its end | Estimate |
|---|---|---|---|---|
| 4.0 | Contract and protocol, lock-list skeleton, revalidation of handoff D, review of the protocol | no | AG-P4-0 | 2.5-3 days |
| 4.1 | Survey with checked citations | no | Owner acceptance, before AG-LOCK | parallel, 2-3 days of effort |
| 4.2 | Metric, calibration, inference and opening code; synthetic tests | no | Owner commit after the final run | 2 days |
| 4.3 | Calibration and evaluation on Development OOF, selection, lock | Development OOF | AG-LOCK | 1.5-2 days |
| 4.4 | Opening once, evaluation of the locked model, model card, closure | the sealed test split, once | AG-OPEN before the opening; AG-P4-CLOSE | 1.5-2 days |

Estimates are estimates. Thesis track T (chapters 3 and 4) runs in parallel with no gate of its own (Q-P4-18).

### D.1 STEP 4.0

| Pha | Content | Output | Gate before the next Pha | State |
|---|---|---|---|---|
| 0 | Owner answers Q-P4-11, Q-P4-12, Q-P4-14 and Q-P4-17 to Q-P4-28 | Owner messages | answers recorded | done except Q-P4-14 (UD-27, source not identified), Q-P4-24 (F-01 case) and Q-P4-28 (RF clipping), each before AG-P4-0 or as protocol §18 states |
| 1 | Preflight; code count; revalidation block; the Owner runs it | `phase4-revalidation-record-draft-01.md` | every line equal | **PASS** (RC-P40-1F) |
| 2 | This contract (draft 03) and the protocol (draft 05), after the review of protocol draft 04 | drafts | Owner reads; the third draft is the exception OD-P4-11 | done in turn 1I |
| 3 | Independent review of the protocol in a fresh session | review report | no open MATERIAL finding, or the Owner's decision on each | review of draft 04: FAIL as written (`review-p40-protocol-report-draft-01.md`); re-check of draft 05: FAIL as written on R40-1 only (`recheck-p40-protocol-report-draft-02.md`), remedied in draft 06; no further re-check session (Owner, 20:00) |
| 4 | The Owner fills or defers the threshold cells; AG-P4-0; the Owner commits the contract, the protocol and rows `OD-P4-1` and following; journal entry | commits by the Owner | STEP 4.0 closed | pending |

### D.2 STEP 4.1

| Pha | Content | Output | Gate |
|---|---|---|---|
| 0 | Originals obtained by web download of public PDFs and the library (Q-P4-11), into the sources folder, each with its SHA-256 | list of originals | originals present or labelled `[UNVERIFIED]` |
| 1 | Citation check table: claim, source, page or section, a quote under 15 words, checked by, date | check table draft | Owner reads |
| 2 | Survey document rewritten from the checked originals; metric parameters of protocol §5, §6.1 and §6.4 confirmed or corrected, by name: the partial Gini restriction axis, range and normalisation, the H-measure prior, the PCC cut-off reading and where c is computed (S40-5, S40-23 (a)) | survey draft | at most one correction |
| 3 | Owner acceptance and commit; a parameter that differs from the protocol goes back as a protocol amendment before STEP 4.3 | commit by the Owner | STEP 4.1 closed, before AG-LOCK |

### D.3 STEP 4.2

| Pha | Content | Output | Gate |
|---|---|---|---|
| 0 | File list (UD-23) and test safety proof | Pha plan | Owner confirms |
| 1 | Metrics, binning, Platt with cross-fitting, DeLong and bootstrap; tests against hand-computed or published examples | code and tests | tests pass |
| 2 | Opening script with every refusal of protocol §11 step 1 (no lock row OD-P4-6, no AG-OPEN grant row OD-P4-9, no UD-27 row OD-P4-10, no F-01 row OD-P4-4, a missing approval status, a protocol version other than L-2, an L-4 hash or the command-file hash of OD-P4-9 that differs, a prediction file present, S-1 to S-3 not PASS), the preprocessing-path test of §11 step 2, seal-marker scan, OOF-schema spy test for the calibrator (R40-2 (a)) | code and tests | tests pass |
| 3 | Final run in the isolated copy (known-failure set unchanged), hygiene test, Owner commit | commit | STEP 4.2 closed |

### D.4 STEP 4.3

| Pha | Content | Output | Gate |
|---|---|---|---|
| 0 | Threshold cells of protocol §8 and every cell of protocol §18 still open, ε_RF before the calibration run, filled by the Owner | OD-P4-5 | committed |
| 1 | Preflight: M1, the revalidation block re-run by the Owner, OOF read-location check, seal checks S-1 to S-3 | Owner's results | all PASS |
| 2 | Calibration run: cross-fitted calibrators and the final calibrator per entry | run manifest | completes |
| 3 | Evaluation run: seven entries x every metric, per fold and pooled, paired reports under DEC-026 | evaluation table (aggregates) | Owner reads |
| - | Supervisor: material sent; meeting held, or 2 working days waited (Q-P4-19 (b)) | notes | held or waited |
| 4 | Selection by the frozen rule; lock row with L-1 to L-5 filled, L-6 unchanged, L-7 by naming OD-P4-10 (R40-2 (b)); AG-LOCK | lock row committed | AG-LOCK |

### D.5 STEP 4.4

| Pha | Content | Output | Gate |
|---|---|---|---|
| 1 | Opening command file and its independent review | reviewed command file | AG-OPEN |
| 2 | The Owner runs the opening once: lock-row and hash checks, predictions written once and hashed, every metric with its CI; one recorded event | results and event record | Owner records |
| 3 | Report section, `docs/model-card.md`, thesis chapter 4 part 2 material; supervisor meeting if not held before | drafts | at most one correction |
| 4 | Closure gates; the Owner's deletion of items kept until PHASE 4 closure (two pin files, two filled folders, seven refit reports); handoff to PHASE 5; tag by the Owner | closure record | AG-P4-CLOSE |

## E. Gates

| Gate | Where | Granted by | Allows |
|---|---|---|---|
| AG-P4-0 | end of STEP 4.0 | Owner, after the protocol review and after the Owner has stated the items of UD-27 (Q-P4-14) | the commit of this contract and the protocol; STEP 4.2 and STEP 4.3 Pha 0 may start; STEP 4.1 runs from now |
| AG-LOCK | end of STEP 4.3 | Owner, after STEP 4.1 closed and the supervisor step | the commit of the lock row; STEP 4.4 Pha 1 |
| AG-OPEN | STEP 4.4, before Pha 2 | Owner, after the independent review of the opening commands, S-1 to S-3, and with the UD-27 resolution row OD-P4-10 and the F-01 decision row OD-P4-4 committed; the grant is row OD-P4-9 (S40-1, S40-2) | the single opening |
| AG-P4-CLOSE | end of STEP 4.4 | Owner | the PHASE 4 closure commit and the tag |

## F. PHASE 4 closure gates

| # | Gate |
|---|---|
| P4-C1 | every metric of `plan.md` PHASE 4 computed for the seven entries on cross-fitted calibrated OOF and reported |
| P4-C2 | protocol approved and reviewed before any calibrated metric; versions and SHA-256 consistent |
| P4-C3 | lock row committed before the opening; the opening recorded once; unlock count 0 before and 1 after |
| P4-C4 | only the locked model evaluated on the sealed test split; no change after the opening |
| P4-C5 | UD-24, UD-25, UD-26, UD-28 decided; UD-27 resolved by the Owner's row OD-P4-10; every carried item with a status |
| P4-C6 | every citation checked against its original or labelled `[UNVERIFIED]` |
| P4-C7 | model card with concrete limitations |
| P4-C8 | final runs As predicted; hygiene before each commit; no count revealing the size of the sealed test split |

## G. Permission template for every working-session message

Each Owner message ends with: "Tôi sẽ duyệt: … / Tôi sẽ từ chối: … / Ngoài danh sách: từ chối, phiên dừng và báo." Every command of a session is preceded by one sentence "Exit mong đợi:" that states every line it prints.

## H. `OD-P4-n` rows (OD-P4-1 to OD-P4-4 and OD-P4-11 recorded at AG-P4-0; the others proposed, their text approved by the Owner when committed)

| ID | Proposed content | When |
|---|---|---|
| OD-P4-1 | Record of the STEP 4.0 Pha 1 gate, PASS: the Owner ran `phase4-revalidation-block-draft-03.md` (SHA-256 `e0a81db52c326ac442f795c38ffe62ef946c07cc49a8cadeca8ed125b6698e2d`) with the runner `revalidation_runner_p40_01.py` (`c032117e7cc41142d580eea469536f2b74e4ffb8616ff403817350e8194dfe26`) in the Owner's terminal: `equal 259 of 259`, `BLOCK RESULT: ALL EQUAL`, `block exit: 0`, as recorded in `phase4-revalidation-record-draft-01.md` (`b338154d17c2da7a4328312cbeab0cb7b911e634a82ca94188890f8087d0b83d`), kept outside the repository; limits L-P1, L-P2 and REQUIRED layer (a); re-checked at STEP 4.3 Pha 1 | recorded at AG-P4-0 |
| OD-P4-2 | The Owner's answers Q-P4-1 to Q-P4-29: Q-P4-1 to Q-P4-23 and Q-P4-25 to Q-P4-27 as recorded in `questions-phase4-draft-08.md` (SHA-256 `7387d7644c7e3c3cd00fa3fb30ff06d3f9c536d50e8ac943fdbb744c61aaf0b5`); Q-P4-28 (a) and Q-P4-29 (a) as recorded in `owner-words-phase4-q28-q29-2022.txt` (`9d48e2f7bf7ab64aa92bd3a37c43f86bd374036d400d7a659e63bef1f72f7113`); Q-P4-24 as row OD-P4-4. UD-27 (Q-P4-14): three topics stated by the Owner (the leakage warning threshold; calibration; the scorecard parameters and What-if), their correspondence to items 2 to 4 not confirmed; `[UNRESOLVED - SOURCE NOT IDENTIFIED]`; row OD-P4-10 required before STEP 4.3 Pha 2 (`owner-words-phase4-f01-ud27-2040.txt`, `052b595fc2fa9a84dc893d211cef467f5962ccc929b07f68c2490beac728c1d0`) | recorded at AG-P4-0 |
| OD-P4-3 | Approval of the PHASE 4 protocol version 1, `plans/260925-roadmap-phase-0-10/protocol-phase-4.md`, SHA-256 `d724a68869cfe99537b8bcf95006d512e1dccb7b82371ef2aa0984cff2ee46d7`. Drafted as `phase4-protocol-draft-02.md` to `phase4-protocol-draft-06.md` (draft 06 SHA-256 `c6c211cb98d11172e3b8578d5847f6fed63fe146f03e8d12da09607b48d651dd`), reviewed by `review-p40-protocol-report-draft-01.md` (`474c480c4264920e34e642fd825dee1752852ae0da673349d678128f1832c795`) and re-checked by `recheck-p40-protocol-report-draft-02.md` (`b18c3464ed3f99d2740f6ab68e5c30cae8e916db510887622e8a476025889c29`), all kept outside the repository. | recorded at AG-P4-0 |
| OD-P4-4 | F-01 (UD-26), the Owner's decision of 20:37 after reading the STEP 3.1 record alone: case (1), the assessment obligation still open; not enough evidence to conclude no effect on the data or on model decisions; no move to a maintenance checkpoint; the assessment runs on Development only in STEP 4.3 Pha 1, its code and tests written in STEP 4.2; the Owner decides case (2) or (3) in a new `OD-P4-n` row before STEP 4.3 Pha 2, before any calibrated metric; the opening script refuses without that row (`owner-words-phase4-f01-ud27-2040.txt`) [F-01 DECISION: OWNER-APPROVED] | recorded at AG-P4-0 |
| OD-P4-5 | Threshold values of protocol §8 and the open cells of protocol §18, filled at STEP 4.3 Pha 0 before any calibrated metric (R40-2 (c)), by the Owner's answers of 01:34 on 2026-11-19 to Q-P43-1 to Q-P43-8: G1, pooled ECE of the cross-fitted calibrated OOF <= 0.2 · r, r the committed Development default rate used in §6.4, the resolved ceiling reported as a rate at four decimals (Q-P43-1 (a)); G2, pooled calibration slope in [0.9, 1.1], both ends inclusive (Q-P43-2 (a)); G3, pooled calibration intercept in [-0.1, 0.1], both ends inclusive (Q-P43-3 (a)); ε_RF and the solver: closed by OD-P4-2 (Q-P4-28 (a): ε_RF = 1/(2T), T read from the refit, never typed; Q-P4-29 (a): lbfgs, tol 1e-8, max_iter 1000) (Q-P43-4 (a)); stop rule (Q-P43-5 (b)): if the pooled calibration slope fit or the calibration intercept search does not converge for any entry, the run stops and reports to the Owner, who decides in a new row; no gate is relaxed and the protocol is not amended for this point; version register of §17, version 2: commit 50f8e9da2d6671ff9db6c31aa56d2baf17004a52, SHA-256 97baf65baa5157dc3a6d7e583629f1e8c69bcba30ea568e028da8adb31a96c4b, date 2026-11-19 (Q-P43-6); the protocol text is unchanged. No value was taken from a measured result; no calibrated metric existed. Sources: `owner-words-phase4-step43-q1-q8-0134.txt` (`5036174984575ec03f11b47fad4ffb214fd958c85b9f1c4226235223269f1d75`), `brainstorm-step43-pha0-draft-01.md` (`e9cbab3c671de5cb0d5ef9cda08c4fa66d1a40328280328694747705c61c9359`) and `plan-step43-pha0-draft-01.md` (`e8ff7699fb143526491186d1c6ab3462e1b9ce4684b032b226cc849886466925`), kept outside the repository | STEP 4.3 Pha 0 |
| OD-P4-6 | Lock row: L-1 to L-5 filled, L-6 unchanged, L-7 by naming OD-P4-10 (R40-2 (b)) | AG-LOCK |
| OD-P4-7 | Record of the opening event | STEP 4.4 Pha 2 |
| OD-P4-8 | PHASE 4 closure record | AG-P4-CLOSE |
| OD-P4-9 | Grant of AG-OPEN with its approval status, committed before the opening; the opening script refuses without it (protocol §11; S40-2); it records the SHA-256 of the reviewed opening command file, which the opening script and the extractor check (R40-1) | STEP 4.4, before Pha 2 |
| OD-P4-10 | Resolution of UD-27 (`[CHƯA CHỐT]` 2-4) by the decisions of the Owner given at 03:55 on 2026-11-19, under protocol §13 and lock item L-7; never marked resolved because an option exists. Source of items 2 to 4 identified by the reading of the Owner alone of the decision record `docs/quyet-dinh-da-chot.md` as committed at efc204e587a2931572946119780391253c18825b: its section "Chưa chốt" lists items 2 to 8; items 2 to 4 are assigned to PHASE 4. Each item of that section, by topic, no value: item 2, the target metric for choosing the final model and its numeric threshold: bears on model selection; decided: the rule of protocol version 2 §8 is kept unchanged: an entry is selectable when it passes the gates G1, G2 and G3 of row OD-P4-5 and its Platt fit has a > 0 and converges (§6.1); among the selectable entries the entry with the highest mean per-fold AUC is taken, and the simpler-entry rule by SD_B applies as §8 states; no absolute floor on AUC is added; limitation recorded: the protocol has no absolute discrimination floor, the gates G1 to G3 bear on calibration and not on discrimination, and if every entry discriminates poorly but passes the gates the rule does not refuse a selection; reported, as protocol §5 and §9 already require: the per-fold AUC with its mean and SD on Development, the AUC with its 95 % DeLong interval on the sealed test split, the Gini as 2 · AUC − 1, and this limitation stated in the model card and the thesis; item 3, the calibration method and the acceptance threshold of calibration quality: bears on calibration and model selection; decided by the committed rows, kept unchanged: Platt scaling only, cross-fitted on the out-of-fold predictions, Isotonic not fitted (protocol §6.1 and §6.2, approved in version 1 by row OD-P4-3 at commit 368048e and kept in version 2 by row OD-P4-12 at commit 50f8e9d); ε_RF = 1/(2T) and the solver lbfgs, tol 1e-8, max_iter 1000 (row OD-P4-2 at commit 368048e, Q-P4-28 (a) and Q-P4-29 (a)); the acceptance thresholds are the gates G1 (pooled ECE), G2 (pooled calibration slope) and G3 (pooled calibration intercept) of row OD-P4-5 at commit 1f12445; the decision record still lists item 3 because it has not been synchronised with the PHASE 4 rows committed later; this row records where item 3 was decided and no earlier entry of the decision record is erased; item 4, the minimum difference for accepting a change of model: bears on model selection; decided: the DEC-026 rule as row OD-P3-1 is kept unchanged through protocol §8 (a simpler selectable entry replaces a more complex one when the mean paired per-fold AUC difference does not exceed SD_B over the five paired folds); no fixed AUC or Gini margin is added; SD_B is an empirical rule on the stability of the paired fold differences, not a statistical test, and it is not claimed to be a threshold of practical significance; reported: the differences between entries as Gini differences with their SD, so that the reader can judge practical significance, and this limitation stated in the model card and the thesis; items 5 to 7 (the PDO, the anchor score, the anchor odds and the achieved score range; the number of risk grades; the parameters of the credit-limit formula), assigned to PHASE 6, and item 8 (the fields editable in What-if, the hard valid ranges, the warning ranges and the refusal rules), assigned to PHASE 7: not within the scope of the decisions of PHASE 4, because no PHASE 4 rule, metric, gate, calibrator or opening step reads them (protocol version 2 §5, §6, §8, §9 and §11; no reference in `src/models/` at efc204e587a2931572946119780391253c18825b) and the one dependency runs from PHASE 6 to PHASE 4 (score points need a calibrator affine in log-odds, protocol §6.1 and UD-25); they remain open for PHASE 6 and PHASE 7. Item 1 (the leakage warning threshold named in row OD-P4-2) is not part of UD-27: it was resolved by DEC-060. Of the three topics named in row OD-P4-2, calibration corresponds to item 3 and the scorecard parameters and What-if correspond to items 5 to 8. Completeness: the official list of open items of the decision record at efc204e587a2931572946119780391253c18825b is its section "Chưa chốt", which holds items 2 to 8; the Owner found the other occurrences of the marker `[CHƯA CHỐT]` in that record in the definitions of status, the history and the explanations, which are not open items; UD-27 covers items 2 to 4 only. Sources: the decision record as committed at that commit, read by the Owner alone; the contract rows OD-P4-2, OD-P4-3, OD-P4-5 and OD-P4-12 and row OD-P3-1 of `plans/260925-roadmap-phase-0-10/execution-plan-phase-3.md`, as committed. [UD-27 RESOLUTION: OWNER-APPROVED] | STEP 4.3, before Pha 2 |
| OD-P4-11 | Three records: the exception to §B rule 10, a third draft of the protocol, this contract and the questions file for the remedies of review P40 (Owner, 19:14) and a fourth draft for the remedies of re-check R40 (Owner, 20:00), checked by the advisory session by diff, no further draft before AG-P4-0; and the Owner's reading of the `plan.md` line on statistical testing (S40-18; protocol §9) | recorded at AG-P4-0 |
| OD-P4-12 | Approval of the PHASE 4 protocol version 2, `plans/260925-roadmap-phase-0-10/protocol-phase-4.md`, SHA-256 `97baf65baa5157dc3a6d7e583629f1e8c69bcba30ea568e028da8adb31a96c4b`, the STEP 4.1 amendment that supersedes version 1 (OD-P4-3, `d724a68869cfe99537b8bcf95006d512e1dccb7b82371ef2aa0984cff2ee46d7`). Changes by section: status line (version 2); the version 1 sentence keeping every original parameter `[UNVERIFIED]` until STEP 4.1 removed; §5, the metric-set heading (Lessmann grouping checked), PCC (predicted default when p > c), partial Gini (predicted-PD axis, b = 0.4, the Gini on the rows with p ≤ b as the literal reading of the source, no checked normalisation source; not available when those rows hold one class), H-measure prior Beta(2, 2), the calibration intercept and slope (definitions kept, no checked source among the four originals), and the labels "no checked source among the four originals" on the ties rule of AUC, log loss, ECE and PR-AUC; §6.4 (reading (ii); one c computed once on the Development OOF from the Development default rate; the tie rule for c and the score vector that sets c, one c per entry; reading (i) not used; two limitations recorded); §9 (DeLong, H-measure and partial Gini tested with hand-computed examples and loop oracles; published examples `[UNVERIFIED]`, recorded as limitations; no BLOCKED for this reason; the clause on an example found before STEP 4.2 Pha 1 ends replaced by the statement that no reproducible example was found and no test was added from [E2]); §11 step 1 (the two F-01 rows named; the row deciding the F-01 case committed with its approval status; the feature-table SHA-256 of OD-P4-9 extracted by command from the seal record, never typed by hand, and checked by S-1 to S-3 on the day of the opening); §17 (version 1 row filled with its commit, SHA-256 and date; version 2 row); §18 (three open cells closed by this row; the version register row names this row for version 2). Sources: `citation-check-table-draft-02.md` (`9f415d59d1187a0f53beefeaf2f99544b099d1fbf563ce4d5461ea04cb460f93`), `survey-metrics-draft-02.md` (`0aae077ddfbff3ea0dab2878885d6b762922ea64f9a8d03f5dbd2228b0c4bef1`), `owner-words-phase4-step41-p1-p8-2312.txt` (`933c50086d7e786f6c84f6061021ec003193eb7fea97faf5564923a7943472ef`), `owner-words-phase4-step42-q1-q9-2226.txt` (`bc66310de5484523a2e70a70ae8b8a4e76074cdd93389d62054213af62cf0a80`), `owner-words-phase4-step42-open-2323.txt` (`58f285620c4365eeecf17188a5b53f87a59953507caac997a24f02341fc96d9b`), `owner-words-phase4-review-fixes-0005.txt` (`dff271dd3c8ac8330e447b3db64c0ae76761bb8b00bf726f9c795bfdf11c3601`) and the independent review `review-p41-protocol-v2-report-draft-01.md` (`747854cdbf0fd6fb67e523f94cdf2570196cb225d4f19762c1c8826c4f48b8c1`); drafted as `protocol-phase-4-v2-draft-01.md` (`cb192dc20f10a69c244f37a6452dcd555306aa9922b4f1f8df2b3a36c70474c3`) and `protocol-phase-4-v2-draft-02.md`, all kept outside the repository; every numeric threshold stays `[CHƯA CHỐT]`. In the same commit row OD-P4-4 receives the token `[F-01 DECISION: OWNER-APPROVED]` (Owner, 23:23, item 3 of `owner-words-phase4-step42-open-2323.txt`); its decision text is unchanged. | before STEP 4.3 and before AG-LOCK |
| OD-P4-13 | F-01 case (UD-26), the Owner's decision of 02:59 on 2026-11-19 under protocol §14 and row OD-P4-4: case (2). The assessment ran on Development in STEP 4.3 Pha 1 on the three child tables of the whole-table check `loan_customer_unique` (installments, pos, card; columns `SK_ID_PREV` and `SK_ID_CURR` only; Development loans kept by their customers; the not-attributable line a check over the whole table, True or False only); in all three tables: the whole-table check on Development loans True, any Development loan with a missing customer identifier False, any row with a missing loan key among Development loans False, any loan with no customer identifier on any row False. The recorded assessment finds no effect on the data or on model decisions: no Development row is dropped or misattributed by the gap of the check. The remaining tracking of F-01 (the gap of the check itself, for future data) moves to a maintenance checkpoint; F-01 is not recorded as closed because no effect was found. The opening script refuses without this row. Sources: `f01-assessment-report-draft-01.md` (`deb2654cb9990d8b4ca2ad0cfb82e2dc7e894bc431d86180e9b62a5ce986a041`), `owner-msg-phase4-step43-turn02b-0259-02.txt` (`61e9674bde6ce43388535014289f54e5dc58122a514d66cb22b345a6553a891f`) and the script `f01_assessment_p43_01.py` (`ac65a37daff2c042a45aa69120cddab9c9f7171e9c3ff3508e5872b889551a2d`), kept outside the repository; no rate or count is recorded. [F-01 CASE: OWNER-APPROVED; CASE: 2] | STEP 4.3 Pha 1 |
| OD-P4-14 | Supervisor step of contract D.4 (Q-P4-19 (b)), recorded by the Owner on 2026-11-20: the material `supervisor-package-owner-01.md` (`fbc7e4340ca00519bb6ca86abb3a592be8f613f39ceab1c4df200eaebf580406`, holding the figures published under protocol §16 by the Owner's decisions in `publication-decisions-owner-01.md`, `bf49a0282503343e72b68316e3accd1b3c83e28d752cfa1b2aa8acb841896db9`) was sent to the supervisor before 04:57 on 2026-11-19, the bound fixed by the Owner; the supervisor answered in writing, confirmed by the Owner at 04:58 on 2026-11-19 (`supervisor-feedback-2026-11-19-02.md`, `1a7888edb7c9dab8276963f6aab9ea2997ee62c85d32754600d32bf77a68fe59`); the Owner accepts the written reply in place of the meeting. The supervisor's remarks are recorded as guidance for the report and the thesis; no protocol text, committed row, code, manifest or artifact changes because of them, and Pha 4 runs the locked rule of protocol §8. Sources: `owner-words-phase4-step43-od14-1542-03.txt` (`1d1f30d62e2d7a7b874f239554117682b3d14acc4528cc36a126ae362498e663`) and `supervisor-step-record-draft-01.md` (`325375f8043955baae30d0791659f89d7382fecc1d6d27ae1d1c54a830fd1da3`), kept outside the repository; no measured value is recorded. | STEP 4.3, before Pha 4 |
