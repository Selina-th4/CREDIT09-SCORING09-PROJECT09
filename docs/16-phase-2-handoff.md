# STEP 2.9 — PHASE 2 closure and PHASE 3 handoff

Rendered from `docs/evidence/16-phase-2-handoff/evidence.json` only. Every value below is read from that file.

## Gates

| Gate | Requirement | Status | Problems |
|---|---|---|---|
| C1 | Feature-count reconciliation: contract = table = sum of blocks; every difference explained per column | PASS | — |
| C2 | Row and customer invariants: Development + Holdout = 307,511; no fan-out in any join | PASS | — |
| C3 | Lineage completeness: the fourteen DEC-052 fields for every feature; no whatif_editable | PASS | — |
| C4 | Leakage-audit completeness: a record for every feature with a SIGNAL_NOT_EXCLUDED source column; four statuses kept | PASS | — |
| C5 | Development/Holdout physical separation; hashes match | PASS | — |
| C6 | Sealing evidence: static scan clean; unlock count 0 | PASS | — |
| C7 | Artifact-first reporting: every number traceable; reports re-render byte-identically | PASS | — |
| C8 | Reproducible rebuild: two builds byte-identical | PENDING | — |
| C9 | Test suite passes, including the hygiene and sealing tests | PENDING | run on its own in the repository: tests/test_regression.py::test_real_manifest_covers_the_full_immutable_set (lists a base commit held only by the object database of the repository); run on its own in the repository: tests/test_regression.py::test_a_changed_non_governance_file_breaks_the_real_manifest_check (lists a base commit held only by the object database of the repository); run on its own in the repository: tests/test_regression.py::test_ignoring_the_governance_files_keeps_every_other_baseline_check (lists a base commit held only by the object database of the repository) |
| C10 | Unresolved-item accounting: every carry-forward and [UNRESOLVED] item has a status; [CHƯA CHỐT] 1 decided | PASS | — |
| C11 | PHASE 3 handoff contract (§8) | PASS | — |

## C8 record

Interpretation: the four parts of contract E.3 chosen on 2026-10-12 (D-2); the two builds cover evidence 16 and its report only, compared byte for byte with each other and with the canonical outputs written by build (D-61).

Limitation: the PHASE 2 pipeline was not rebuilt end to end from raw data to the final feature table in STEP 2.9, and that no such rebuild has been demonstrated.

Limit: no rebuild of the whole pipeline from raw data to the final feature table has been demonstrated, and none is possible today without a governance bypass the Owner has prohibited or a LightGBM fit.

Part 3: PENDING, evaluated outside evidence 16, because the result would change the files it describes.

| STEP | Gate | Record | Present |
|---|---|---|---|
| STEP 2.1 | G14 | journal text record: plans/260925-roadmap-phase-0-10/nhat-ky-thuc-thi.md line 853 | True |
| STEP 2.2 | G19 | journal text record: plans/260925-roadmap-phase-0-10/nhat-ky-thuc-thi.md line 940 | True |
| STEP 2.3 | G18 | journal text record: plans/260925-roadmap-phase-0-10/nhat-ky-thuc-thi.md line 1102 | True |
| STEP 2.4 | G20 | journal text record: plans/260925-roadmap-phase-0-10/nhat-ky-thuc-thi.md line 1189 | True |
| STEP 2.4 | G20 | machine-readable record: docs/evidence/15-quality-leakage-audit/threshold/evidence.json · r1.historical_determinism | True |
| STEP 2.5 | G20 | journal text record: plans/260925-roadmap-phase-0-10/nhat-ky-thuc-thi.md line 1321 | True |
| STEP 2.5 | G20 | machine-readable record: docs/evidence/15-quality-leakage-audit/threshold/evidence.json · r1.historical_determinism | True |
| STEP 2.6 | G20 | journal text record: plans/260925-roadmap-phase-0-10/nhat-ky-thuc-thi.md line 1424 | True |
| STEP 2.6 | G20 | machine-readable record: docs/evidence/15-quality-leakage-audit/threshold/evidence.json · r1.historical_determinism | True |
| STEP 2.7 | A15.1 | journal text record: plans/260925-roadmap-phase-0-10/nhat-ky-thuc-thi.md line 1534 | True |
| STEP 2.7 | A15.1 | machine-readable record: docs/evidence/15-quality-leakage-audit/threshold/evidence.json · r1.historical_determinism | True |

## Hash chain

313 edges: 310 EQUAL, 0 DIFFERENT, 3 NOT RECORDED.

| Consumer | Artifact | State | Acceptance |
|---|---|---|---|
| docs/evidence/15-quality-leakage-audit/threshold/evidence.json | docs/evidence/09-holdout-seal/evidence.json | NOT RECORDED | D-60 (1), C2-310 |
| docs/evidence/15-quality-leakage-audit/threshold/evidence.json | docs/evidence/14-feature-assembly/evidence.json | NOT RECORDED | D-60 (2), C2-311 |
| docs/evidence/15-quality-leakage-audit/evidence.json | docs/evidence/14-feature-assembly/evidence.json | NOT RECORDED | D-60 (3), C2-312 |

## Closure matrix

64 IDs, 72 components, 34 CF-QUESTIONS subitems, 5 `not applicable` rows outside the 64.

| ID | Class | Components |
|---|---|---|
| CF-M-3 | CLASSIFIED | handling: HANDLING RESOLVED; semantic cause: SEMANTICALLY UNRESOLVED |
| CF-M-4 | CLASSIFIED | handling: HANDLING RESOLVED; semantic cause: SEMANTICALLY UNRESOLVED |
| CF-365243 | CLASSIFIED | whole item: DEFERRED TO LATER PHASE |
| CF-THRESHOLD | CLASSIFIED | whole item: RESOLVED |
| CF-N2 | CLASSIFIED | whole item: RESOLVED |
| CF-SAME-PERSON | CLASSIFIED | whole item: ACCEPTED LIMITATION |
| CF-DCL-2 | CLASSIFIED | whole item: DEFERRED TO LATER PHASE |
| CF-H-7.r2 | CLASSIFIED | whole item: ACCEPTED LIMITATION |
| CF-H-10.U1 | CLASSIFIED | whole item: SEMANTICALLY UNRESOLVED |
| CF-H-10.U2 | CLASSIFIED | whole item: SEMANTICALLY UNRESOLVED |
| CF-H-10.U9 | CLASSIFIED | whole item: SEMANTICALLY UNRESOLVED |
| CF-H-11.KEY_ROLE | CLASSIFIED | whole item: SEMANTICALLY UNRESOLVED |
| CF-H-11.NO_TIMING | CLASSIFIED | whole item: SEMANTICALLY UNRESOLVED |
| CF-H-11.OUTCOME_EVENTS | CLASSIFIED | whole item: SEMANTICALLY UNRESOLVED |
| CF-H-11.OUTCOME_TIMING | CLASSIFIED | whole item: SEMANTICALLY UNRESOLVED |
| CF-D6 | CLASSIFIED | whole item: SEMANTICALLY UNRESOLVED |
| CF-H-10.U5 | CLASSIFIED | whole item: SEMANTICALLY UNRESOLVED |
| CF-H-8.D7 | CLASSIFIED | whole item: SEMANTICALLY UNRESOLVED |
| CF-H-8.D8 | CLASSIFIED | whole item: SEMANTICALLY UNRESOLVED |
| CF-H-8.D4 | CLASSIFIED | whole item: SEMANTICALLY UNRESOLVED |
| CF-H-11.PER_TABLE_NO_POINT | CLASSIFIED | whole item: SEMANTICALLY UNRESOLVED |
| CF-H-4.r3 | CLASSIFIED | whole item: SEMANTICALLY UNRESOLVED |
| CF-H-4.r5 | CLASSIFIED | whole item: SEMANTICALLY UNRESOLVED |
| CF-H-4.r6 | CLASSIFIED | whole item: SEMANTICALLY UNRESOLVED |
| CF-DCL-3 | CLASSIFIED | whole item: SEMANTICALLY UNRESOLVED |
| CF-D1 | CLASSIFIED | whole item: SEMANTICALLY UNRESOLVED |
| CF-H-10.U4 | CLASSIFIED | whole item: SEMANTICALLY UNRESOLVED |
| CF-H-8.D2 | CLASSIFIED | whole item: SEMANTICALLY UNRESOLVED |
| CF-H-8.D3 | CLASSIFIED | whole item: SEMANTICALLY UNRESOLVED |
| CF-H-8.D5 | CLASSIFIED | whole item: SEMANTICALLY UNRESOLVED |
| CF-H-1.r3 | CLASSIFIED | whole item: SEMANTICALLY UNRESOLVED |
| CF-H-2.r3 | CLASSIFIED | whole item: SEMANTICALLY UNRESOLVED |
| CF-H-3.r3 | CLASSIFIED | whole item: SEMANTICALLY UNRESOLVED |
| CF-H-4.r7 | CLASSIFIED | whole item: SEMANTICALLY UNRESOLVED |
| CF-H-1.r4 | CLASSIFIED | whole item: SEMANTICALLY UNRESOLVED |
| CF-H-2.r5 | CLASSIFIED | whole item: SEMANTICALLY UNRESOLVED |
| CF-H-3.r5 | CLASSIFIED | whole item: SEMANTICALLY UNRESOLVED |
| CF-H-4.r8 | CLASSIFIED | whole item: SEMANTICALLY UNRESOLVED |
| CF-H-1.r5 | CLASSIFIED | whole item: SEMANTICALLY UNRESOLVED |
| CF-H-2.r6 | CLASSIFIED | whole item: SEMANTICALLY UNRESOLVED |
| CF-H-3.r6 | CLASSIFIED | whole item: SEMANTICALLY UNRESOLVED |
| CF-H-2.r4 | CLASSIFIED | whole item: SEMANTICALLY UNRESOLVED |
| CF-H-3.r4 | CLASSIFIED | whole item: SEMANTICALLY UNRESOLVED |
| CF-H-2.r8 | CLASSIFIED | whole item: SEMANTICALLY UNRESOLVED |
| CF-H-3.r8 | CLASSIFIED | whole item: SEMANTICALLY UNRESOLVED |
| CF-H-1.r7 | CLASSIFIED | whole item: SEMANTICALLY UNRESOLVED |
| CF-H-11.AS_OF_UNANCHORED | CLASSIFIED | whole item: SEMANTICALLY UNRESOLVED |
| CF-H-11.CONTRADICTED_DAYS | CLASSIFIED | whole item: SEMANTICALLY UNRESOLVED |
| CF-H-11.CONTRADICTED_MONTHS | CLASSIFIED | whole item: SEMANTICALLY UNRESOLVED |
| CF-H-11.EVENT_UNRESOLVED | CLASSIFIED | whole item: SEMANTICALLY UNRESOLVED |
| CF-H-11.REALIZED_ONE_SIDE | CLASSIFIED | whole item: SEMANTICALLY UNRESOLVED |
| CF-H-11.SCHEDULED_NO_AS_OF | CLASSIFIED | whole item: SEMANTICALLY UNRESOLVED |
| CF-H-11.ZERO_NOT_DEFINED | CLASSIFIED | whole item: SEMANTICALLY UNRESOLVED |
| CF-DCL-4 | CLASSIFIED | whole item: HANDLING RESOLVED |
| CF-H-11.SAME_PERSON | CLASSIFIED | whole item: SEMANTICALLY UNRESOLVED |
| CF-H-6.r4 | CLASSIFIED | whole item: SEMANTICALLY UNRESOLVED |
| CF-H-3.r1 | CLASSIFIED | whole item: SEMANTICALLY UNRESOLVED |
| CF-QUESTIONS | CLASSIFIED | whole item: SEMANTICALLY UNRESOLVED |
| CF-H-4.r1 | CLASSIFIED | meaning of NaN: SEMANTICALLY UNRESOLVED; handling: HANDLING RESOLVED |
| CF-H-4.r2 | CLASSIFIED | meaning of negative values: SEMANTICALLY UNRESOLVED; handling: HANDLING RESOLVED |
| CF-H-11.IDENTICAL_ROWS | CLASSIFIED | structural row comparison: RECORDED_RESULT; outcome comparison: SEMANTICALLY UNRESOLVED |
| CF-H-5.r4 | CLASSIFIED | aggregation and feature engineering in STEP 2.3 to 2.7: SEMANTICALLY UNRESOLVED; imputation and encoding: DEFERRED TO LATER PHASE |
| CF-NA | CLASSIFIED | open leakage question: SEMANTICALLY UNRESOLVED; eligibility handling at STEP 2.8 CP2: SEMANTICALLY UNRESOLVED |
| CF-SNE | CLASSIFIED | open leakage question: SEMANTICALLY UNRESOLVED; eligibility handling at STEP 2.8 CP2: HANDLING RESOLVED |

| `not applicable` row | Reason |
|---|---|
| PEC-B-05 | reason: a governance obligation of the PHASE 2 Entry Contract, not a carry-forward item with a resolution state. Verification reference: the `[CHƯA CHỐT]` counts in the `governance` key of the evidence files that record counts (evidence 08 holds none), and gate C10 |
| PEC-B-07 | reason: a governance obligation, as PEC-B-05. Verification reference: gates C5 and C6 |
| PEC-B-10 | reason: a governance obligation, as PEC-B-05. Verification reference: gates C2 and C5 and the split parameters recorded in evidence 09 (the key that holds them is not verified here) |
| PEC-D-06 | reason: an obligation to revalidate, not a carry-forward state. Verification reference: gates C2 and C5 |
| L1 (STEP 2.8) | reason: a historical note kept unchanged by Owner direction. It is not among the 64 of evidence 07, it is in no carry-forward table (among the review findings L1 to L7, contract 2.8 §O lists only L2 and L3), and no action or decision is pending. Basis: journal 2026-10-10; STEP 2.8 review report, finding L1 ("Kept as the historical note"). Tracked by: contract 2.8 §S, row "Closure decisions" ("L1 kept as the historical Pha A note"). This entry is not used to skip an item that is open |

## PHASE 3 handoff contract

## J. PHASE 3 handoff contract (AG-3)

Base: PHASE 2 plan §8, quoted. Text added to §8 is marked *Addition*. On 2026-10-15 the Owner approved A–F within the limits of G (D-52); A–F carry the label `[APPROVED, D-52; AG-3 SIGNED, D-59]`; G is an Owner decision of that date; I is the register decided in D-54 and D-55, with the wording of D-56. The final AG-3 sign-off was given on 2026-10-15 (D-59); it approves the content of §J, not its implementation.

- **A. May use `[APPROVED, D-52; AG-3 SIGNED, D-59]`:** the Development loader, the frozen contract, the folds, the ablation tags.
- **B. Must preserve `[APPROVED, D-52; AG-3 SIGNED, D-59]`:** sealing (DEC-051), DEC-029, the same-person limitation (DEC-050), the four
  leakage statuses, the leakage threshold as an investigation gate only (DEC-054). *Addition (R12-4) `[APPROVED, D-52; AG-3 SIGNED, D-59]`:*
  DEC-060 is an Owner-defined internal investigation trigger; it is not proof of leakage and not an industry or
  regulatory threshold. *Addition (D-9) `[APPROVED, D-52; AG-3 SIGNED, D-59]`:* publishing a row count of a Development table can expose the Holdout count by subtraction (contract 2.5 §K: "A Development row count of either table would expose the Holdout count by subtraction."); PHASE 3 needs a publication rule for such counts. *Addition (R12-4) `[APPROVED, D-52; AG-3 SIGNED, D-59]`:* the STEP 2.8 baseline ROC-AUC (approximately 0.777) is
  historical evidence, not the official PHASE 3 model-comparison benchmark.
- **C. Must not infer `[APPROVED, D-52; AG-3 SIGNED, D-59]`:** an audit record is not a licence to use a feature.
- **D. Must revalidate `[APPROVED, D-52; AG-3 SIGNED, D-59]`:** SHA-256 of the feature table, the contract and `splits.json`. *Addition
  `[APPROVED, D-52; AG-3 SIGNED, D-59]`:* "the contract" means the frozen contract of P7, not `artifacts/feature_contract.json`.
- **E. Requires Owner decision `[APPROVED, D-52; AG-3 SIGNED, D-59]`:** items still open at closure (§G), and the open obligations of I.
- **F. Constraints carried from the Owner directive of 2026-10-12 `[APPROVED, D-52; AG-3 SIGNED, D-59]` (addition, not in plan §8):** Python
  3.12; seed 42 and five-fold Development CV (DEC-045, DEC-041); the B4 configuration belongs to the STEP 2.8
  diagnostic baseline only; no Holdout use, model selection or tuning before PHASE 4 (DEC-028); `src/scoring/` pure,
  with no I/O; FastAPI backend and Next.js frontend, no Streamlit.

- **G. Limits approved by the Owner on 2026-10-15 (D-52):** the Development boundary is kept; no Holdout figure is published; PHASE 3 does not open the Holdout and does not use it to select, tune or evaluate a model, and its single opening stays in PHASE 4 (DEC-028); no model is described as meeting an industry or regulatory standard without evidence; no statement is made that the whole pipeline was reproduced from raw data (§E.3 part 4); items deferred to PHASE 3 or later keep their condition and scope: CF-365243 (PHASE 3, "SEMANTIC NOT ASSERTED" kept), CF-H-5.r4 component 2 (PHASE 3, fitting inside each fold-train under DEC-029 and OD27-09), CF-DCL-2 (a definition only if PHASE 5 or 7 needs one), L4 (impact evaluation in PHASE 3), F-01 ("impact assessment before deciding PHASE 3 vs maintenance checkpoint"), the STEP 2.5 note (PHASE 3, a publication rule for Development counts), L2 and L3 ("Later maintenance checkpoint; exact STEP to be assigned by the Owner").
- **H. Items kept open at handoff:** the SEMANTICALLY UNRESOLVED items of §G.1.1 and §G.1.2 are open questions, not answered ones; PHASE 3 must not read their classification as a resolution.

- **I. PHASE 3 open-obligations register (D-54, D-55, D-56).** This register lists work that still has to be done, with its condition and its completion criterion. It is kept apart from the status matrix of §G, and a row changes no state. No row assigns a phase that the sources or an Owner decision do not record, and no row states that a policy is decided when the source does not show it.

  | ID or component | Kind | Action | Receiving phase | Condition or dependency | Completion criterion | Current status | Source and evidence limit |
  |---|---|---|---|---|---|---|---|
  | CF-H-6.r4 (one component) | work obligation | Before fitting, check whether a PHASE 3 model uses a feature built from the affected columns (unexpected positive values, extreme lower bounds). If one is used, settle its handling before the feature is used, under OD27-10 (a clip parameter fitted in fold-train, or an Owner-approved domain rule) and the limits of B and G. If none is used, record the check and its scope (models, feature sets and columns checked) | PHASE 3 (D-55) | before fitting; the related meanings (CF-H-8.D2, CF-H-8.D5, CF-H-8.D8) stay SEMANTICALLY UNRESOLVED and are not answered by this task | for each used affected feature, a handling decision recorded before its use; otherwise a recorded check, with its scope, showing that no affected feature is used | SEMANTICALLY UNRESOLVED (D-51); obligation open | contract 2.7 OD27-10 ("No clipping in PHASE 2. Any clipping parameter is fitted in fold-train or set by an Owner-approved domain rule in the phase that uses it"); evidence 07 H-6.r4. OD27-10 names no ID; no clip policy is stated as decided for this ID |
  | CF-NA component 2 | work obligation | Ensure that `SK_ID_CURR` is not used as a predictor in any PHASE 3 feature set unless an Owner eligibility decision for its four NOT_ASSESSABLE assessments (CS-14.C1 and CS-16.C1, AVAILABILITY and OUTCOME) has been recorded first | PHASE 3 (D-55) | every PHASE 3 feature set and model; contract 2.3 classes `SK_ID_CURR` as `kind = key` | for every PHASE 3 feature set, a recorded check that `SK_ID_CURR` is not a predictor, or an Owner eligibility decision recorded before such use | SEMANTICALLY UNRESOLVED (D-51); obligation open | contract 2.3; frozen contract entry `SK_ID_CURR`; evidence 15 `eligibility`. The missing eligibility assessments are not stated as done |
  | CF-QUESTIONS subitems H-12.CS-03.AVAILABILITY, H-12.CS-06.OUTCOME, H-12.CS-13.AVAILABILITY | work obligation | For each subitem, document the scope that its historical STEP 1.7 status covers, what that status can and cannot show, and the limits on using it: H-12.CS-03.AVAILABILITY (NO_SIGNAL_OBSERVED for all six constituents, within the scope of STEP 1.7 only); H-12.CS-06.OUTCOME (NOT_ASSESSABLE 4, SIGNAL_NOT_EXCLUDED 1); H-12.CS-13.AVAILABILITY (NOT_ASSESSABLE 1, NO_SIGNAL_OBSERVED 1). The question texts are consistent with these statuses, and differing constituent statuses are not a conflict in themselves; the work is a review of permitted documentary sources, not the resolution of a conflict (D-56). It is done before the result of any of them is used for a feature-eligibility decision or a risk conclusion. The PHASE 3 implementing work performs the review and records statuses, scope and limits; the Owner decides the final interpretation and any eligibility or feature-use decision | PHASE 3 (D-55; wording D-56) | permitted documentary sources only (committed evidence, contracts and the decision log). Evidence 15 records these questions as not answerable from Development data, so no data analysis is done to answer them; any further data analysis needs a separate Owner decision that states its scope, the permitted data and its purpose. No Holdout access; no rerun of a forbidden process; the historical statuses are kept, none is chosen to represent the others, and NO_SIGNAL_OBSERVED is not read as evidence that no leakage exists. The CP2 eligibility decisions of 2026-10-05 (R01 for H-12.CS-03.AVAILABILITY; E03 and R03 for H-12.CS-06.OUTCOME) are not reopened, invalidated or re-evaluated by this work, and clarifying a historical status does not by itself change them; a CP2 decision is reopened only by a separate Owner decision with its own ID, scope and reason | for each subitem, a recorded note that states at least: the sources used; the status of each constituent; the scope that status covers; its limits; the consequence for using the result (feature eligibility, risk conclusion); and the Owner decision still needed. The Owner then decides the interpretation before such use. If the evidence is not enough, the note states what cannot be concluded, why, and which Owner decision is needed, and the subitem stays SEMANTICALLY UNRESOLVED | SEMANTICALLY UNRESOLVED (D-51, D-54); obligation open | evidence 06 `candidate_summaries` (`constituents_by_status`, `phase2_question`); evidence 15 `carry_forward` ("OPEN — not answerable from Development data; recorded per question"); §G.1.7 |
  | F-01 (STEP 2.6) | work obligation on a deferred item | Carry out an initial impact assessment of the gap in the whole-table M8 check `loan_customer_unique` (a loan whose rows include a missing `SK_ID_CURR` is not rejected), on the data and on model decisions. The PHASE 3 implementing work performs the assessment (D-55); the Owner decides any remedy and whether the remaining tracking moves to a maintenance checkpoint | PHASE 3 (D-55, a new Owner decision that neither modifies nor replaces D-9) | D-9 keeps the destination "impact assessment before deciding PHASE 3 vs maintenance checkpoint"; the source statement of no effect on the data does not close F-01 | three cases are kept apart: (1) not yet assessed: the obligation stays open; (2) the recorded assessment finds no effect on the data or on model decisions: the report is recorded, and the Owner is asked to decide whether the remaining tracking moves to a maintenance checkpoint; (3) the recorded assessment finds an effect: its scope and impact are recorded, and the Owner decides the remedy before any affected decision or result is used. F-01 is not closed because the source states no effect on the data | DEFERRED TO LATER PHASE, explanatory mapping (D-9); obligation open; cases clarified on 2026-10-15 with D-56 (§S) | journal 2026-10-04 ("No effect on the data (`rows_null_key` 0 in both blocks)"); contract 2.7 §M |
  | CF-H-5.r4 component 2 | deferred item (DLP) with work | Fit imputers and encoders, including the category vocabulary, inside each fold-train | PHASE 3 | DEC-029; OD27-09 | the PHASE 3 pipeline records that every imputer and encoder is fitted inside the fold-train | DEFERRED TO LATER PHASE (D-29); obligation open | DEC-029; contract 2.7 OD27-09. DEFERRED TO LATER PHASE records the destination, not completed work |
  | CF-365243 (one component) | deferred item (DLP) with work | Decide how the value 365243 is handled in PHASE 3 preprocessing, without asserting its meaning | PHASE 3 | "SEMANTIC NOT ASSERTED" is kept | a recorded PHASE 3 handling decision | DEFERRED TO LATER PHASE (D-5); obligation open | contract 2.7 §M ("DEFERRED TO PHASE 3 + SEMANTIC NOT ASSERTED"); journal 2026-10-05 (S-A) |
  | STEP 2.5 note | deferred item (DLP) with work | Set a rule for publishing Development row counts, so that no Holdout count can be derived by subtraction | PHASE 3 | before any Development row count of a table is published | a recorded publication rule | DEFERRED TO LATER PHASE (D-9); obligation open | contract 2.5 §K; contract 2.7 §M; B |
  | L4 (STEP 2.5) | deferred item (DLP) with work | Evaluate the impact of the always-true clause of INST G24 (column names equal the requested list) | PHASE 3 | STEP 2.5 code and artifacts are unchanged | a recorded impact evaluation | DEFERRED TO LATER PHASE, explanatory mapping (D-9); obligation open | contract 2.5 §R; contract 2.7 §M ("L4 to STEP 2.9"); D-9 |

  Kinds of items at handoff, kept apart:

  1. **Open questions without a work item:** the SEMANTICALLY UNRESOLVED components of §G.1.1, §G.1.2 and §G.1.7 that are not rows of this register. They stay open; PHASE 3 must not read them as answered (H), and their constraints are in B and C.
  2. **Work obligations:** the rows of kind "work obligation" above.
  3. **Completed decisions without a PHASE 3 work item:** RESOLVED (CF-N2, CF-THRESHOLD); the HANDLING RESOLVED components (CF-DCL-4; component 2 of CF-H-4.r1, CF-H-4.r2 and CF-SNE; component 1 of CF-M-3 and CF-M-4); the covered component 1 of CF-H-11.IDENTICAL_ROWS. None of them states that a semantic question of its ID is answered. CF-SAME-PERSON is an ACCEPTED LIMITATION whose recorded destination is later governance and reporting (PHASE 4, 11), not PHASE 3.
  4. **Deferred items with a condition:** the rows of kind "deferred item (DLP) with work" above; CF-DCL-2 (a definition only if PHASE 5 or 7 needs one); L2 and L3 ("Later maintenance checkpoint; exact STEP to be assigned by the Owner").

  CF-H-7.r2 is not a PHASE 3 item: it is an ACCEPTED LIMITATION with destination PHASE 4 (D-63).

**Source of the baseline figure.** The approximate figure in B is explanatory text and is not a source of truth. Evidence
16 takes the official value from `docs/evidence/15-quality-leakage-audit/threshold/evidence.json`, key
`threshold.baseline_observation.mean_5fold_development_roc_auc` (the same value is under `metrics.mean`), recorded as
REUSED with the SHA-256 of that file. No figure is typed into the script or into evidence 16.

Baseline ROC-AUC (REUSED): 0.7772820932774078 from docs/evidence/15-quality-leakage-audit/threshold/evidence.json · threshold.baseline_observation.mean_5fold_development_roc_auc.

## Limitations

- the PHASE 2 pipeline was not rebuilt end to end from raw data to the final feature table in STEP 2.9, and that no such rebuild has been demonstrated
- no rebuild of the whole pipeline from raw data to the final feature table has been demonstrated, and none is possible today without a governance bypass the Owner has prohibited or a LightGBM fit
- matching raw checksums do not show that the current raw files were rehashed
- scan and unlock results are the state recorded at each historical run
