# Model code and PHASE 3 runner

STEP 3.2, branch `step-3-2-models`, tested at commit `f4b35a1abe6ffcba513131cd07ab554a74cd0341` under protocol version
6. The evidence file is `docs/evidence/18-phase-3-model-code/evidence.json`; it holds the commands as executed, the
results tables and the cause lines. The Pha 7 gate passed by the Owner's decision (P7-GATE (a), 2026-10-28 20:19 +07),
with the six exceptions of M9 stated below; the decision is in force when the Pha 7 commit is done and M1 passes at the
new branch head. AG-2 is decided by the Owner and recorded as OD32 rows at AG-2.

## Code

| File | Content |
|---|---|
| `src/models/pipeline_common.py` | steps shared by both branches: the normaliser and token checks, the column guard, the S2 replacement and indicator, the S4 clip, the binary rule and the UD-63 cases, the missing-value rules |
| `src/models/pipeline_onehot.py` | the one-hot branch for LR, RF, XGBoost and LightGBM |
| `src/models/pipeline_woe.py` | the WOE branch for LR + WOE |
| `src/models/fold_procedure.py` | estimators with the fixed settings; class weights and sampling; the inner split, the F1 inner fit and refit, stop confirmation; seeds |
| `src/models/runner.py` | the fit command; one subprocess per fold-job; isolation and environment cleaning; structured records; prediction passing P-2; the timing-mode storage controls |
| `src/models/scorer.py` | the separate scoring command, which refuses while S1 is empty or the approval record is missing |
| `src/models/artifacts.py` | the run manifest, the column map A1, the WOE tables, the fitted-step record, storage controls |
| `tests/test_models_import_origin.py` | the import-origin test, first in every run |
| `tests/test_models_pipeline_common.py` | synthetic tests of the shared steps |
| `tests/test_models_pipeline_onehot.py` | synthetic tests of the one-hot branch |
| `tests/test_models_pipeline_woe.py` | synthetic tests of the WOE branch |
| `tests/test_models_fold_procedure.py` | synthetic tests of weights, sampling, estimators and the F1 procedure |
| `tests/test_models_runner.py` | synthetic tests of the runner, the scorer and the artifacts |
| `tests/test_models_library_checks.py` | the library checks on synthetic data |
| `tests/test_models_s8_study.py` | the S8 determinism study on synthetic data |

Every file was written on the branch and tested only on synthetic data, in isolated copies of committed code.

## Gates

| Gate | Result | Evaluated at | Record |
|---|---|---|---|
| M1 | PASS | Pha 0 and the start of every Pha; at the tested commit in Pha 7 | OD32-18 to OD32-24; `pha7-record-draft-01.md` (SHA-256 `5ca1b40bc871f34680f32a56bd4102c5aaa1f935aa5209690cf7ab61667a35b8`), check P7-C3 |
| M2 | BLOCKED on rows BJ and BK of proof P1-R run 1 (the 1e-9 neutrality checks of UD-63 cases 2 and 3); every other row passed; Pha 1 passed by the Owner's decision R-P1-1 (1); D-T12 passed at Pha 2 | Pha 1; Pha 2 for D-T12 | OD32-19; OD32-20; OD-P3-128 |
| M3 | PASS | Pha 2 | OD32-20 |
| M4 | PASS | Pha 2 | OD32-20 |
| M5 | PASS at commit 1dd8c139d1dac07c36a48c3d3a310d075c79399f under protocol version 6; BLOCKED at commit c25af0fd260e02e0cde97ffacb61fe2ae65bf5ac under version 5, kept as recorded | Pha 3 | OD32-21 |
| M6 | PASS at commit 5c4db9df3e0c44b66063609ec0b637d2691ed652; BLOCKED at commit eb04b8de3c048fc45c21d24b36caf45ce3697b79 on the isolated-child row, kept as recorded | Pha 4 | OD32-22 |
| M7 | BLOCKED on the two LightGBM checks (the leaf minimum under bagging; the seed and the bin construction sample), recorded as library behaviours that differ from the approved reference (G-P5-2 (a), G-P5-3 (a)); every other check passed; Pha 5 passed by the Owner's decision | Pha 5 | OD32-23 |
| M8 | PASS under its row: checks one to six run and recorded for the nine settings, expectations unchanged; settings S-d (checks one and two) and S-i (check five) differ from the registered expectations and went to the Owner; S8 stays AWAITING EVIDENCE | Pha 6 | OD32-24 |
| M9 | FAIL on a failing test, the true result: exactly the six tests already known to fail failed, as P7-1 (a) predicted; every other test run in the copy passed; the files of U-3 not run in the copy; accepted by the Owner as recorded (P7-RES, 2026-10-28 20:02 +07) | Pha 7 | `pha7-record-draft-05.md` (SHA-256 `a220dff5127ea201ca89febf149feaa1eb3070350818529ce8b88ee23b39d7c9`); the section `full_suite` of the evidence file |
| M10 | first part PASS (Pha 0); second part PASS (Pha 7, access_scan); the part at closure PENDING | Pha 0; every copy; Pha 7; closure | OD32-18; OD32-25; `pha7-record-draft-05.md` (SHA-256 `a220dff5127ea201ca89febf149feaa1eb3070350818529ce8b88ee23b39d7c9`) §2 |
| M11 | PENDING: the review S32-b at Pha 8 | Pha 8 | [CHƯA XÁC ĐỊNH] |
| M12 | PASS: the review S32-p complete, PASS WITH CONDITIONS, no MATERIAL and no rule-4 finding, both conditions met; the Owner's acceptance of the proof recorded before the run | Pha 7, before the run | `s32p-review-report-draft-01.md` (SHA-256 `54656424c2938931fc88450aeb02ca2bb8cda0f75081e396b1e188483b35bffb`); `decision-sheet-2026-10-28-draft-09.md` (SHA-256 `f121517fa9d9b6df4f4f7c4dc9f8e686a0414bd5e3548f972f3760e1930c2b72`) A.2; `decision-sheet-2026-10-28-draft-10.md` (SHA-256 `4b2dc049f999a94faa729e6ffa8179cdcd4f24eaeadec54ef8acf46646fdaa87`) A.2 |
| M13 | PENDING: the suite on the copy of the merge commit at Pha 9 | Pha 9 | [CHƯA XÁC ĐỊNH] |
| Pha 7 gate | passed by the Owner's decision (P7-GATE (a), 2026-10-28 20:19 +07): M9 recorded FAIL, the true result, with six exceptions, the six tests already known to fail (BJ, BK and LH in run one; S, T and W in run three); every other test run in the copy passed; the seventeen files of U-3 not run in the copy; M10, second part, PASS; M12 PASS; in force when the Pha 7 commit is done and M1 passes at the new branch head | Pha 7 | the Owner's message of 2026-10-28 20:19 +07 (P7-GATE (a)) |
| AG-2 | decided by the Owner and recorded as OD32 rows at AG-2 | AG-2 | the OD32 rows written at AG-2 (contract §V) |

## Obligations received from `docs/17-phase-3-intake.md`

| Obligation | `docs/17` line | Output in STEP 3.2 | Gate | In the full suite |
|---|---|---|---|---|
| CF-H-6.r4, one component | 91 | slot S4 filled before any fit (protocol §6.4; OD-P3-117); the S4 clip with its linear quantile method and the case-three precedence, and its tests | M2 (see the gates: BLOCKED only on the two UD-63 neutrality rows; the S4 tests passed) | in the full suite, run one, the clip tests of the common file and the one-hot clip test passed; the WOE branch bins the update-day predictor without a clip, passed |
| CF-NA component 2 | 92 | the column-guard test (Pha 1) and the A1 constraint that no row has SK_ID_CURR as source predictor (Pha 4); from STEP 3.3 on, the column guard writes its result per configuration into each run manifest, tested on synthetic data at Pha 4 | M2; M6 PASS | in the full suite, run one, the column-guard tests of the common file, the key, label and gender tests of the one-hot and WOE branches, and the runner tests of the column-guard record and the column map passed |
| CF-H-5.r4 component 2 | 95 | the fold-train-only fitting spy (Pha 1 and Pha 2) and, from STEP 3.3 on, the fitted-step record in the run manifest per fold-job, tested on synthetic data | M2; M3 PASS; M6 PASS | in the full suite, the fitting-spy tests of the one-hot and WOE branches and the fitted-step record tests of the runner (runs one and four) passed |
| CF-365243, one component | 96 | slot S2 filled before any pipeline uses it (OD-P3-116): the replacement by exact match and the indicator DAYS_EMPLOYED_EQ_365243, with its A1 entry | M2 (the S2 tests passed) | in the full suite, run one, the sentinel tests of the common, one-hot and WOE files passed |
| L4 (STEP 2.5) | 98 | a written impact evaluation of the clause of INST G24 that is always true: which control of PHASE 3 checks the column names of the feature table independently of G24, from the files of contract §F.1 only | AG-2: decided by the Owner and recorded as OD32 rows at AG-2; the Owner's reading P7-L4 (a): evaluated, the limitation kept | the section l4_impact_evaluation |

## Full suite (M9)

The full suite ran in copy `12-f4b35a1abe6f` of the tested commit, under proof P7-R draft 02,
`pha7-proof-tests-copy12-draft-02.md` (SHA-256 `e64cdd95da680d9a0d484714ff50647339661c92086a80ddaf144d4b323f35f5`),
accepted by the Owner after the review S32-p. Four runs kept the booster grouping of the earlier proofs: run one without
a booster library, run two with XGBoost, run three with LightGBM, run four with both, as the runner proof of Pha 4
accepted. The console output was never shown; each run is recorded by its exit word and its results table, counts and
positions as letter codes.

| Run | Pytest exit | Total line |
|---|---|---|
| one | one | `total: passed LZ, failed C, error none, skipped none` |
| two | zero | `total: passed R, failed none, error none, skipped none` |
| three | one | `total: passed T, failed C, error none, skipped none` |
| four | zero | `total: passed E, failed none, error none, skipped none` |

The failed rows are exactly the six tests already known to fail, as the Owner's decision P7-1 (a) predicted:

| Run | Row | Test | Earlier record |
|---|---|---|---|
| one | BJ | `tests.test_models_pipeline_onehot::test_predictor_all_one_in_fold_train_is_neutral_at_prediction` | proof P1-R, run one, row BJ (OD32-19) |
| one | BK | `tests.test_models_pipeline_onehot::test_predictor_missing_in_fold_train_is_neutral_at_prediction` | proof P1-R, run one, row BK (OD32-19) |
| one | LH | `tests.test_models_s<N>_study::test_random_forest_determinism_study` | proof P6-R, run one, row X (OD32-24) |
| three | S | `tests.test_models_library_checks::test_lightgbm_leaf_minimum_counts_the_bagged_rows_of_each_tree` | proof P5-R2, run three, row B (OD32-23) |
| three | T | `tests.test_models_library_checks::test_lightgbm_seed_and_the_bin_construction_sample` | proof P5-R2, run three, row C (OD32-23) |
| three | W | `tests.test_models_s<N>_study::test_lightgbm_seed_with_more_fold_train_rows_than_the_bin_construction_sample` | proof P6-R, run three, row C (OD32-24) |

Every other test run in the copy passed, the hygiene test included (rows LI to MC of run one). M9 records FAIL on a
failing test, the true result; no contract amendment was made (P7-2 (d)).

Not run in the copy (U-3), never counted as PASS:

```text
tests/test_assemble.py | not run in the copy | marked at the name-list view: a raw-data check or an imitation of the loading module
tests/test_holdout_seal.py | not run in the copy | marked at the name-list view: a raw-data check or an imitation of the loading module
tests/test_installments.py | not run in the copy | marked at the name-list view: a raw-data check or an imitation of the loading module
tests/test_loading.py | not run in the copy | marked at the name-list view: a raw-data check or an imitation of the loading module
tests/test_phase<N>_handoff.py | not run in the copy | marked at the name-list view: a raw-data check or an imitation of the loading module
tests/test_pos_card.py | not run in the copy | marked at the name-list view: a raw-data check or an imitation of the loading module
tests/test_previous.py | not run in the copy | marked at the name-list view: a raw-data check or an imitation of the loading module
tests/test_regression.py | not run in the copy | marked at the name-list view: a raw-data check or an imitation of the loading module
tests/test_staging.py | not run in the copy | marked at the name-list view: a raw-data check or an imitation of the loading module
tests/test_duplicates.py | not run in the copy | marked at the name-list view: a raw-data check or an imitation of the loading module
tests/test_config.py | not run in the copy | marked at the name-list view: a raw-data check or an imitation of the loading module
tests/test_audit_features.py | not run in the copy | its import closure holds the regression module, which has no structure view
tests/test_phase<N>_intake.py | not run in the copy | it loads a file by path at import time, the path not shown in the module-level view
tests/test_application.py | not run in the copy | a module-level assignment of its import closure builds a path into a never-read folder
tests/test_bureau.py | not run in the copy | a module-level assignment of its import closure builds a path into a never-read folder
tests/test_leakage_audit.py | not run in the copy | it imports the project root and the evidence module, used in function bodies outside the module-level view
tests/test_feature_contract.py | not run in the copy | the first and fifth fixed questions need its function bodies, outside the module-level view
```

## Data boundary (M10)

- First part, Pha 0: PASS (OD32-18): the `rtk` hook off; the copy root checked by the Owner; the first copy made by the
  path-list command, its name list holding only the `src` and `tests` folders, viewed by the Owner before any
  extraction, with the tests of U-3 marked; the Owner's seal checks S-1 to S-3 (OD32-25).
- Every copy, from copy 01 to copy 12, made by the path-list command of the contract.
- Second part, Pha 7: PASS: `access_scan` of `src.pipeline.splits`, run once on the tree of copy 12 under proof P7-M10
  draft 03, `pha7-proof-m10-access-scan-draft-03.md` (SHA-256
  `950434dd95594bdd5365a640f1a1d32a883fe4b13f158dd49f288e04591db8b5`), accepted by the Owner, reported
  `access_scan: violations in the new files: none`.
- The part at closure: PENDING (Pha 9).

## Proof review (M12)

The review S32-p of proof P7-R, in a fresh session of its own, `s32p-review-report-draft-01.md` (SHA-256
`54656424c2938931fc88450aeb02ca2bb8cda0f75081e396b1e188483b35bffb`): PASS WITH CONDITIONS, five NON-MATERIAL findings
and five observations, no MATERIAL and no rule-4 finding. Every finding went into proof P7-R draft 02,
`pha7-proof-tests-copy12-draft-02.md` (SHA-256 `e64cdd95da680d9a0d484714ff50647339661c92086a80ddaf144d4b323f35f5`),
under OD-P3-107 item (7); the Owner accepted that draft, with the SHA-256 of the scripts its blocks run, before the run.
M12: PASS.

## L4 impact evaluation

Question: which control of PHASE 3 checks the column names of the feature table independently of the clause of INST G24
that is always true.

Sources: the STEP 3.2 contract; docs/17-phase-3-intake.md; the journal; the PHASE 3 plan; the protocol (contract §F.1
only; the STEP 2.5 contract was not read).

Controls of PHASE 3 on the column names, independent of G24:

1. the STEP 3.1 pins: the frozen contract and the feature table pinned by SHA-256 and found equal (docs/17, pins)
2. the STEP 3.1 input contract, on the frozen contract: key, label and gender roles, one eligibility group per
   predictor, the counts (docs/17, input contract)
3. the feature sets: each is the eligible predictor set that the frozen contract tags (protocol §3)
4. the column guard: no key, label or gender column, no repeated name and no name outside the configuration's eligible
   set, before any fit; from STEP 3.3 recorded per configuration in each run manifest
5. the column map A1: every column of the transformed matrix has exactly one source predictor, an eligible predictor of
   the configuration; no EXT_SOURCE predictor in the X run (protocol §21)
6. the A2 constraint (5): the WOE columns of A1 are exactly the predictors selected in A2 (protocol §21)

Evaluation: the column guard, the column map and the A2 constraint compare the name of every column that reaches a model
with the eligible names of the frozen contract and keep the key, label and gender columns out, independently of G24,
from STEP 3.3 on, and are tested on synthetic data in STEP 3.2; the pins fix the table and the contract; none of them
checks the values or the construction of the INST columns, which stay the subject of the STEP 2.5 gates; a column of the
table that the frozen contract does not name is never selected and so never reaches a model; nothing is checked on real
data before the first load of STEP 3.3 [UNVERIFIED].

Decision: no code of STEP 2.5 is changed; the limitation stays as STEP 2.5 left it, its effect on PHASE 3 bounded by the
column guard, the column map and the A2 constraint; the Owner's reading P7-L4 (a): evaluated, the limitation kept.

## A2 format of the bin counts

- Numeric predictor: bins_requested is B; bins_actual is the number of interval bins fitted on the non-missing
  fold-train values, the missing bin apart.
- String predictor: bins_requested is null; bins_actual is the number of elements of the fold-train vocabulary, the
  missing token among them when present.
- Constraint (4): applied only where bins_requested is not null, that is to continuous predictors, as the protocol
  states it, before any file is written.
- Result: no breach of the A2 constraints; the protocol does not fix the null of bins_requested nor the meaning of
  bins_actual for a string predictor; no test pins the string values.
- Decision: P7-BN (a): recorded as it stands; a test that pins the string values, and a protocol wording under OD-P3-123
  if the Owner wants one, carried to the STEP 3.3 contract before the first A2 file is written.

## Limitations

- **UD-63 cases two and three (R-P1-1 (1); OD-P3-128).** UD-63 cases two (all one) and three (entirely missing) are
  neutral at prediction within the precision of the registered fit, not at 1e-9; the two failed checks stay recorded as
  failed and the tolerance is unchanged; on real data the deviation can be larger, since the bound grows with n_F; the
  STEP 3.3 contract holds a clause that reports and stops a fold in which a predictor of the LR branch falls into case
  two or three.
- **Diagnostic lines (D-P2-2 (a)).** Three diagnostic lines that do not decide M4, recorded at Pha 2 and Pha 3:

```text
logistic regression, integer weights against duplicated rows: largest difference exponent: minus fifteen
xgboost, integer weights against duplicated rows: largest difference exponent: minus seven
lightgbm, integer weights against duplicated rows: largest difference exponent: zero
```

  The logistic-regression line is read again against the final S8 tolerance; the LightGBM line is a limitation on the
  reading of the LightGBM class-weight result at STEP 3.5 (OD32-20, OD32-21).
- **Memory (L-P6-1).** Every peak memory band of the S8 study is G on synthetic rows; the timing run of STEP 3.3 is the
  measurement that bears on memory (protocol §6.5).
- **O-7.** `tests/test_regression.py` is under U-3, not read and not run in the copy, and `src/pipeline/regression.py`
  has no structure view (L7-P4 (a)); the purpose of the read L-7, that the new files do not break the manifest or the
  counts, is not checked in STEP 3.2; the Owner's own run outside the copy was not made (P7-O7 (b)).
- **Hygiene test.** In the copy the hygiene test covers only the exported paths, the src and tests folders (contract
  §E).
- **S8.** S8 stays AWAITING EVIDENCE; the tolerance of UD-17 and the LightGBM options are decided by the Owner before
  the STEP 3.3 contract (OD32-31).

## Records

The DS-1 decision sheet, `docs/evidence/18-phase-3-model-code/records/ds1-decision-sheet-draft-04.md`, SHA-256
`d5f329756d289a8361f951545e83cddf8afb753f57605a48340f28f55d42a5b6`, committed at
`4cec8b2328ffb1474647f0cee0cfd9ba8626ae17`, byte-identical to its draft (decision C-4, OD32-5).
