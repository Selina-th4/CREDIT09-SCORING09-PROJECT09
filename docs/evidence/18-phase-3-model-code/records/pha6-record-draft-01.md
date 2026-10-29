# STEP 3.2 — Pha 6 record (draft 01: the S8 study test written; expectations fixed before any run; turn 1)

**Status:** written by the implementer on 2026-10-27 at 22:39 +07 (`date` before the write: 22:39:50), in the session
"Step 3.2 pha 6", under the Owner's message headed "Owner, 22:15 NGÀY 27/10/2026" (kickoff of Pha 6, plan §3 row 6,
gate M8). The test file is written in the working tree and not committed; its commit set is
`commit-set-pha6-draft-01.md`. No copy was made, no proof written, no test run; gate M8 is not evaluated. The Pha 6
gate line (G-P6) is the Owner's.

## 1. Checks at the start of the turn

| Check | Command form | Result |
|---|---|---|
| `rtk` hook off | `wc -l` on `pha5-record-draft-04.md` and `decision-sheet-2026-10-27-draft-34.md`, a command of its own | last line `295 total`, no `Σ`; exit 0 |
| M1 at the branch head (contract §D) | `m1_check.py` in the session scratchpad: `git rev-parse --abbrev-ref HEAD`, `git rev-parse HEAD`, `git show <ref>:<path>` for `main`, `91b7e3eb0f1ef35783df253f50ce9765857a9641` and the head, `git diff --quiet HEAD --` on both files | PASS at `0127792df4a1a4e7d823637cb96e709fa3282409`: protocol `7ae0707f…5490fb3` and PHASE 3 plan `6129aaa8…a77aade` at all three refs; §17 the same at all three; latest §17 row version 6 with the protocol SHA-256; both `git diff` exit 0; exit 0 |
| Base documents (11) | `sha_check.py`: `git show main:<path>` for the four repository files, the seven records from `step32-execution/` | all equal to the Owner's values; exit 0 |

The §17 hash of `m1_check.py` (`5b0222ff…`) differs from the value recorded at Pha 5 (`e7114122…`) because the two
scripts cut the section at different boundaries; the criterion stated before the run was "the same at the three refs",
and it held.

## 2. Reads

| Source | Grant | Scope read |
|---|---|---|
| the contract and the STEP 3.2 plan (`git show main:` copies in the scratchpad, SHA-256 checked) | §F "Read" | whole files |
| `protocol-phase-3.md` (same) | L-1 | the whole file except §19.10 after its heading and first item (lines 1020 to 1085, the U scoring run) |
| `requirements.txt` | L-6 | whole file |
| the seven base records of the kickoff | the implementer's own records | whole files |
| `pha5-record-draft-01.md`, `commit-set-pha5-draft-01.md`, `pha0-preflight-record-draft-02.md` §4, `pha2-record-draft-01.md` lines 120 to 135, `backup-guide-2026-10-23-draft-01.md`, the lines with `B-1` or `D-3` of earlier drafts, the backup manifests `step32-36` and `step32-37` | the implementer's own records | the M1 form, the commit-set form, the backup |
| files created on the branch, under OD32-14 (§2.1) | OD32-14 | `src/models/fold_procedure.py`, `runner.py`, `pipeline_common.py`, `pipeline_onehot.py`, `tests/test_models_library_checks.py` in full; `pipeline_woe.py` lines 1 to 120; `tests/test_models_fold_procedure.py` lines 1 to 190, 396 to 505, 586 to 645, 745 to 877 and its definitions; `tests/test_models_runner.py` lines 1 to 198, 265 to 339, 500 to 544 and its definitions |
| names only | — | `step32-execution/`, the drafts root, the newest names at the backup clone root |

Not read: any other file under `src/` or `tests/`; `tests/test_code_hygiene.py` (the Owner runs it); `data/`;
`artifacts/`; every path of contract §F "Must not read or open". No library or test was run.

### 2.1 OD32-14 conditions (`od32_14_check.py`, exit 0)

| File | Latest commit that changed it | SHA-256 at that commit = working tree | `git diff --quiet HEAD --` |
|---|---|---|---|
| `src/models/pipeline_common.py` | `1cc56c5…` | `436eb40f…b4f35f` | exit 0 |
| `src/models/pipeline_onehot.py` | `1cc56c5…` | `a4baeeb7…1b8ee2` | exit 0 |
| `src/models/pipeline_woe.py` | `ef770fb…` | `a525d978…80cfe5e` | exit 0 |
| `src/models/fold_procedure.py` | `1dd8c13…` | `c261711d…72e8317` | exit 0 |
| `src/models/runner.py` | `5c4db9d…` | `f9b85ad2…737954b` | exit 0 |
| `src/models/scorer.py` | `011030d…` | `105544d5…d7302274` | exit 0 (not read) |
| `src/models/artifacts.py` | `011030d…` | `7428dd24…b0cb291e` | exit 0 (not read) |
| `tests/test_models_import_origin.py` | `1cc56c5…` | `26d8c4af…51336d` | exit 0 (not read) |
| `tests/test_models_pipeline_common.py` | `1cc56c5…` | `639d27c8…202fb3a` | exit 0 (not read) |
| `tests/test_models_pipeline_onehot.py` | `1cc56c5…` | `53ed2b83…e527601e` | exit 0 (not read) |
| `tests/test_models_pipeline_woe.py` | `ef770fb…` | `76679da4…c04e391d` | exit 0 (not read) |
| `tests/test_models_fold_procedure.py` | `c25af0f…` | `c508f567…d64b55d` | exit 0 |
| `tests/test_models_runner.py` | `eb04b8d…` | `f743d4fc…941c85a7` | exit 0 |
| `tests/test_models_library_checks.py` | `0127792…` | `6b6a54a4…a0bcf376` | exit 0 |

## 3. File written: `tests/test_models_s8_study.py`

432 lines, SHA-256 `9bf630188e605bc1a86f9c136b77fa7538b1eb671a6effe08c24eebcd03eb6f8`, untracked (`?? ` at
`git status --porcelain -- tests/test_models_s8_study.py`). Static check (`static_check_pha6.py`, parse only, exit 0):
11 test functions, no numeric character in any test name; no control, format or non-ASCII character; no line over 120
characters; no `data/`, `artifacts/`, seal or holdout word. The string constants with a numeric character are the
docstring of `_memory_estimate` (`float64`), the two `1e` parts of the f-strings of `_difference_words` and `utf-8`;
none reaches a result line.

The test changes no file under `src/`. It fits fold-jobs through `runner.fit_fold_job` (in the pytest process) and
`runner.run_fold_job` (one child per fold-job, the runner's own isolation), and changes a setting only through
`monkeypatch` inside the test: the thread count `fold_procedure.N_JOBS` (check 3), the four estimator constructors of
`fold_procedure` wrapped to set `random_state` 43 (check 5), and the runner's `OneHotPreprocessor` with another rare
minimum (check 6). Every in-process fit runs under `threadpool_limits` (threadpoolctl 3.7.0, pinned in
`requirements.txt`) with the eight threads that a fold-job child gets from its environment.

**Synthetic data.** Development rows in a fixed order (seed 42), outer folds 0 to 4, fold 0 studied: four numeric
predictors (`AMT_SIGNAL`, `AMT_NOISE` with missing values, `FLAG_SIGNAL`, `DAYS_EMPLOYED` with the sentinel), two
string predictors (`NAME_SIGNAL`, `NAME_NOISE`), labels from a noisy logistic model. 5 000 rows (4 000 fold-train,
1 000 validation) for every setting except S-i, which has 300 000 rows (240 000 fold-train; 216 000 inner-fit rows,
above LightGBM's default bin construction sample of 200 000 rows `[I]`, from the LightGBM documentation). Exactly 72
fold-train rows hold the category `c` of `NAME_SIGNAL` (kept under `c_min` = 50, rare under 100) and 30 the category
`d` (rare under both); a test checks this before the studies.

**Settings.** Each study runs every check for each of its settings (S-i: checks 1 and 5 only).

| Code | Label in the result lines | Model, parameters |
|---|---|---|
| S-a | logistic regression, library defaults | LR, U (library-default `C`) |
| S-b | logistic regression on woe | LR + WOE, U (B = 10, K = all, C = 1.0) |
| S-c | random forest, library defaults | RF, U |
| S-d | random forest, float leaf share and float row share | RF, `max_features` 0.3, leaf share 2e-3, `max_samples` 0.5 |
| S-e | xgboost, library defaults, both shares at one | XGBoost, U (library learning rate) |
| S-f | xgboost, both shares below one | XGBoost, `subsample` 0.8, `colsample_bytree` 0.8, learning rate 0.05 |
| S-g | lightgbm, library defaults, both shares at one | LightGBM, U |
| S-h | lightgbm, both shares below one | LightGBM, `subsample` 0.8, `colsample_bytree` 0.8, learning rate 0.05 |
| S-i | lightgbm, library defaults, both shares at one, more fold-train rows than the bin construction sample | LightGBM, U, 300 000 rows |

U settings run as `u` jobs of configuration `U`; tuned settings as `trial` jobs of configuration `T`; N_max is the
registered 5 000 and the patience 100.

**Checks and how each is run.**

| Check | Run as | Compared |
|---|---|---|
| 1 | two in-process fits of the same fold-job | first against second |
| 2 | two children through `runner.run_fold_job`, the same work directory (so the same environment) and eight threads | first child against second |
| 3 | an in-process fit with `N_JOBS` 1 and BLAS/OpenMP limited to 1 | against the first fit of check 1 (eight threads) |
| 4a | one in-process fit whose validation rows are passed once in their order and once permuted, in one prediction call | the two halves, by row |
| 4b | an in-process fit on the fold-train rows permuted | against the first fit |
| 5 | an in-process fit with the estimator `random_state` 43 for all five models; the inner split and resampling keep 42 | against the first fit; and the fitted-step records of both fits |
| 6 | LR + WOE: B = 5 instead of 10; the four one-hot models: `c_min` 100 instead of 50 | against the first fit |

**Result forms** (contract §A item 5), one file per study in the pytest base folder, `determinism-study-<stem>.txt`
(stems `logistic-regression`, `woe-logistic-regression`, `random-forest`, `xgboost`, `lightgbm`,
`lightgbm-bin-construction-sample`). For each setting and check: `<setting>, <check>: pass` or `fail`; then
`<setting>, <check>: identical` or `<setting>, <check>: largest difference exponent: <words>`; then
`<setting>, <check>: above the limit: yes` or `no` (limit 1e-9). Check 5 adds `<setting>, check five, the same rows
reach every fitted step: pass` or `fail`. Check 2 adds, for each child, `<setting>, check two, two processes with eight
threads, first process, as the child reports it: peak memory band: <letter>` and `…, as the parent sees it: peak
memory band: <letter>`. A check line `fail` with no comparison lines after it means that a fold-job gave no predictions,
so the check could not be run. The check labels are `check one, twice in one process`; `check two, two processes with
eight threads`; `check three, one thread against eight threads`; `check four a, the validation rows in another order at
prediction`; `check four b, the fold-train rows in another order`; `check five, only the estimator seed changed`;
`check six, the preprocessing changed`.

**Memory estimate** (§6.5 method): (fold-train rows + validation rows) × the columns of the transformed matrix × 8
bytes, the two dense float64 matrices that a fold-job holds; the bands A to G of contract §A item 5 on the ratio of the
peak resident memory to it.

## 4. Expectations, fixed before any run

The registered expectations are those of protocol §17.2, unchanged; the check line reads `pass` when the outcome is the
registered one. The predictions `[I]` are the implementer's, stated before any run; a result that differs from the
registered expectation is recorded and goes to the Owner (§17.2), whatever the prediction.

| Check | Registered expectation (§17.2) | Check line `pass` when | Predicted `[I]` |
|---|---|---|---|
| 1 | identical | the largest difference is zero | identical for S-a, S-b, S-c, S-e to S-i; S-d may differ in the last bits (CF-P5-1: the threaded sum of the tree probabilities), an exponent from minus seventeen to minus fifteen, above the limit no, and then `fail` |
| 2 | identical | the largest difference is zero | as check 1 |
| 3 | not assumed identical; diagnostic only | both fits give predictions | S-a, S-b identical or a difference far below the limit; S-c identical (pure leaves, so integer sums); S-d as check 1; XGBoost and LightGBM identical or a small difference; all `pass` |
| 4a | predictions by row identical; must hold | the largest difference is zero | identical for every setting; all `pass` |
| 4b | may differ for models with sampling; diagnostic | both fits give predictions | S-a, S-b identical or far below the limit; RF and the boosters differ above the limit (other bootstrap rows; another inner split); all `pass` |
| 5 | a difference for RF and for boosters with a share below one; none for LR, LR + WOE and boosters with both shares at one | as the registered outcome of the setting | S-a, S-b, S-e, S-g identical; S-c, S-d, S-f, S-h differ; all `pass`; S-i differs above the limit and reads `fail` (CF-P5-3; P5-R2 run 3 row C, third line `no`); every fitted-step line `pass` |
| 6 | differs | the largest difference is above zero | every setting differs; all `pass` |
| Memory | no registered expectation; the band is recorded (§6.5) | — | band G for every child, both views: the interpreter and the libraries take some hundreds of MB, the synthetic matrices about 0.5 MB |

Predicted outcome of the tests `[I]`: the five form and data tests pass; the LR, LR + WOE, XGBoost and LightGBM studies
pass; the RF study passes or fails on S-d checks 1 and 2 (the last-bit sum); the S-i test fails on check 5. A study test
that fails because of a predicted result is not a defect of the test, and neither the expectation nor the tolerance is
changed after the results.

**The LightGBM question of §17.2 (UD-17).** Answered at Pha 5: proof P5-R2 run 3 row C (`lightgbm-bin-sample-seed`)
showed that, with both shares at one and more rows than the bin construction sample, a changed seed changes the
predictions (third line `as registered: no`), while the same seed twice and a changed seed with every row in the
sample leave them unchanged (G-P5-3; CF-P5-3; decision sheet 2026-10-27 draft 34 §A.3). The check-5 expectation for
LightGBM is not edited; S-i runs check 5 with the registered settings and more fold-train rows than the default sample.

**Tolerance (§17.3).** Not chosen here. The difference words and the limit line give the inputs of the §17.3 rule
(exact repeats in checks 1 and 2 → 0; differences up to 1e-9 → the smallest covering power of ten; above 1e-9 or
unexplained → BLOCKED); S8 stays AWAITING EVIDENCE until the Owner decides (UD-17).

## 5. Incidents and process deviations

- **P6-D1 (about 22:37 +07):** `ls -t <backup clone root> | head -n 8; echo "exit=$?"`, a pipe before `$?`, against
  rule 6 of the kickoff; the printed status was that of `head`. Output and status as expected; no decision rests on
  that status. No pipe before `$?` since.
- **P6-D2:** no expected exit stated beforehand for: the first `wc -l` (its expected last line `total` was the
  kickoff's; exit 0); `ls -la` of `step32-execution/` and `ls` of the drafts root (names only; exit 0). Every status
  was what a correctly stated expectation gives.
- **P6-N1 (for the Owner):** the backup guide names no standing path scan; it lists checks made for the STEP 3.1
  drafts (no file name with `quyet`; no file holding the name of a constant printed on 2026-10-23 at 03:52, a name the
  implementer has not seen). The scan run before this backup is in §7.

## 6. Proof plan (after the Owner's commit)

M1 at the new commit; copy 11 of that commit by the path-list command of contract §E, its name list recorded and
checked for M10; proof P6-R with three runs, each with
`tests/test_models_import_origin.py::test_src_package_is_imported_from_the_tree_of_this_run` first: run 1, the five form
and data tests and the LR, LR + WOE and RF studies; run 2, the XGBoost study; run 3, the LightGBM study and the S-i
test. After each run the result files are shown through the inner mask. No process loads both boosters. Estimated
duration `[I]`: a few minutes per run; the RF study fits 500 trees in each of its fits.

## 7. Scan before the backup

New drafts of this turn: `commit-set-pha6-draft-01.md` and this record. Checked: no file name holds `quyet`; no
control or format character; every path they name is one of the contract, the plan, the drafts root, the copy root or
the repository files named in the kickoff, and none is read from a forbidden path; they hold no data value and no output
of a test run.

## 8. State left

- Repository: branch `step-3-2-models` at `0127792df4a1a4e7d823637cb96e709fa3282409`; `tests/test_models_s8_study.py`
  untracked in the working tree, not staged. The other untracked files of the session start were not touched.
- Commit set: `commit-set-pha6-draft-01.md`, not run.
- Scratchpad (session-only): `base/` (`git show` copies), `scripts/` (`m1_check.py`, `sha_check.py`,
  `od32_14_check.py`, `static_check_pha6.py`).
- No copy, no proof, no test run; Pha 7 not started.
