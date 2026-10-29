# STEP 3.2 — Pha 5 record (draft 04: the three runs of proof P5-R2 on copy 10; M7)

**Status:** written by the implementer on 2026-10-27 at 21:43 +07 (`date` before the write: 21:43:27), in the session
"Step 3.2 pha 5", under the Owner's message headed "Owner, 21:39 NGÀY 27/10/2026" (PR-P5-2 (a): proof P5-R2 accepted,
SHA-256 `d7a126b5cf7c53cd67c77d361f728abb68e2f63531620a83b54bb26c1260e9d6` computed by the Owner, equal to the file,
rechecked by the implementer at 21:42 +07). Drafts 01 to 03 stand; the results of P5-R at `7289126` (draft 02) stay
recorded. The Pha 5 gate line (G-P5) is the Owner's.

## 1. The runs, each exactly as written in the proof

Copy 10 (`/Users/tranhien/credit09-test-copies/10-0127792df4a1`) of commit `0127792df4a1a4e7d823637cb96e709fa3282409`,
under protocol version 6. Each block was given to `/bin/bash` as a quoted here-document, its text that of the proof §7,
started in the background of the implementer's session and read when it ended. Each run was run once. The `rtk` hook
check of this turn ended with `267 total`.

| Run | Started (about) | pytest exit | Table tool | Rows | Total line | Mask tool | Tree |
|---|---|---|---|---|---|---|---|
| 1 | 21:42 +07 | zero | exit zero, standard error empty | 14 | `total: passed N, failed none, error none, skipped none` | 12 files, each exit zero, standard error empty | 58 files, 9 directories, no symlink; names as the archive |
| 2 | 21:43 +07 | zero | exit zero, standard error empty | 2 | `total: passed B, failed none, error none, skipped none` | 1 file, exit zero, standard error empty | as run 1 |
| 3 | 21:43 +07 | one | exit zero, standard error empty | 4 | `total: passed B, failed B, error none, skipped none` | 3 files, each exit zero, standard error empty | as run 1 |

- In each run the import-origin row A passed. No table or mask tool exit other than zero, so OD32-12 was not triggered.
- Run 3 ended "pytest exit: one" only because of its failed rows B and C, as predicted `[I]` in proof §8.
- No test, code or expectation was changed, and nothing was rerun.

`C` = `/Users/tranhien/credit09-test-copies/10-0127792df4a1`. The runs wrote only `$C/pytest-tmp/` (now holding the
report and the result files of run 3, never opened directly; pytest cleared the files of each earlier run at the start
of the next), `$C/table-stderr-1.txt` to `-3.txt` and `$C/mask-stderr-1-1.txt` to `-1-12.txt`, `-2-1.txt`,
`-3-1.txt` to `-3-3.txt`, each tested empty and never shown. No git, `cat` or `grep` command ran in the copy.

## 2. The outputs as printed

Run 1:

```text
pytest exit: zero
position | test | outcome
A | tests.test_models_import_origin::test_src_package_is_imported_from_the_tree_of_this_run | passed
B | tests.test_models_library_checks::test_result_lines_use_the_fixed_forms | passed
C | tests.test_models_library_checks::test_library_versions_are_the_pinned_versions | passed
D | tests.test_models_library_checks::test_optuna_suggestions_follow_the_registered_search_spaces | passed
E | tests.test_models_library_checks::test_optuna_log_and_integer_suggestions_sample_their_registered_scale | passed
F | tests.test_models_library_checks::test_optuna_caught_failure_marks_the_trial_failed_and_the_study_continues | passed
G | tests.test_models_library_checks::test_optuna_exception_outside_catch_stops_the_study | passed
H | tests.test_models_library_checks::test_optuna_callback_sees_failed_trials_and_its_stop_starts_no_new_trial | passed
I | tests.test_models_library_checks::test_optuna_time_limit_starts_no_new_trial_and_never_stops_a_running_one | passed
J | tests.test_models_library_checks::test_random_forest_float_leaf_share_with_bootstrap_and_float_max_samples | passed
K | tests.test_models_library_checks::test_quantile_binning_with_repeated_quantile_edges_reports_fewer_bins | passed
L | tests.test_models_library_checks::test_logistic_regression_coefficients_map_to_the_source_predictors | passed
M | tests.test_models_library_checks::test_woe_logistic_regression_coefficients_map_to_the_selected_predictors | passed
N | tests.test_models_library_checks::test_random_forest_impurity_importance_maps_to_the_source_predictors | passed
total: passed N, failed none, error none, skipped none
table tool exit: zero
table tool stderr: empty
result file: library-versions
library versions as pinned: pass
library versions, each installed version equals its pinned version: as registered: yes
mask tool exit: zero
mask tool stderr: empty
result file: optuna-search-spaces
optuna, the registered search spaces under the registered sampler: pass
optuna, every suggestion is recorded with its registered distribution: as registered: yes
optuna, every float suggestion lies within its bounds: as registered: yes
optuna, every integer suggestion is a whole number within its bounds: as registered: yes
optuna, every categorical suggestion is one of its choices: as registered: yes
mask tool exit: zero
mask tool stderr: empty
result file: optuna-scales
optuna, the log and integer suggestions of the start-up sampler: pass
optuna, a log-uniform float suggestion is drawn on the log scale within its bounds: as registered: yes
optuna, a log-uniform integer suggestion is drawn on the log scale and rounded within its bounds: as registered: yes
optuna, a uniform integer suggestion is rounded within its bounds and reaches both of them: as registered: yes
mask tool exit: zero
mask tool stderr: empty
result file: optuna-caught-failure
optuna, a failed trial under catch: pass
optuna, a caught exception marks its trial failed and the study goes on: as registered: yes
optuna, with failed trials no more trials start than the trial limit: as registered: yes
mask tool exit: zero
mask tool stderr: empty
result file: optuna-uncaught-exception
optuna, an exception outside catch: pass
optuna, an exception outside catch marks its trial failed and stops the study: as registered: yes
mask tool exit: zero
mask tool stderr: empty
result file: optuna-callback-stop
optuna, a stop requested by a callback: pass
optuna, a callback receives every finished trial, failed ones included: as registered: yes
optuna, a stop requested by a callback starts no further trial: as registered: yes
mask tool exit: zero
mask tool stderr: empty
result file: optuna-time-limit
optuna, the time limit of a study: pass
optuna, a trial running when the time limit passes ends normally: as registered: yes
optuna, no trial starts after the time limit has passed: as registered: yes
mask tool exit: zero
mask tool stderr: empty
result file: random-forest-leaf-share
random forest, a float leaf share with bootstrap and a float max_samples: pass
random forest, the leaf minimums rounded up from the fit rows and from the drawn rows differ in this check: as registered: yes
random forest, every tree of the float leaf share has the nodes, split features, thresholds and children of the tree with the leaf minimum rounded up from the fit rows: as registered: yes
random forest, every leaf of the float leaf share holds as many distinct drawn rows as the matching leaf with the leaf minimum rounded up from the fit rows: as registered: yes
random forest, the trees of the float leaf share differ from those with the leaf minimum rounded up from the drawn rows: as registered: yes
random forest, a float max_samples draws that share of the fit rows for each tree: as registered: yes
random forest, every leaf holds at least the leaf minimum of the distinct rows drawn for its tree: as registered: yes
mask tool exit: zero
mask tool stderr: empty
result file: quantile-binning
quantile binning with repeated quantile edges: pass
quantile binning, repeated quantile edges are removed and fewer bins than requested are reported: as registered: yes
quantile binning, every fold-train value falls into one of the reported bins: as registered: yes
quantile binning, a constant column gives a single bin: as registered: yes
mask tool exit: zero
mask tool stderr: empty
result file: importance-logistic-regression
logistic regression, coefficients by source predictor: pass
logistic regression, the coefficients of class one follow the columns of the fitted matrix and sum by the column map to their source predictors: as registered: yes
mask tool exit: zero
mask tool stderr: empty
result file: importance-woe-logistic-regression
logistic regression on woe, coefficients by selected predictor: pass
logistic regression on woe, one coefficient per selected predictor in column-map order, negative for an informative predictor: as registered: yes
mask tool exit: zero
mask tool stderr: empty
result file: importance-random-forest
random forest, impurity importance by source predictor: pass
random forest, the impurity importances follow the columns of the fitted matrix and sum by the column map to their source predictors: as registered: yes
mask tool exit: zero
mask tool stderr: empty
tree: files 58, directories 9, symlinks 0
tree names: as the archive
```

Run 2:

```text
pytest exit: zero
position | test | outcome
A | tests.test_models_import_origin::test_src_package_is_imported_from_the_tree_of_this_run | passed
B | tests.test_models_library_checks::test_xgboost_total_gain_maps_to_the_source_predictors | passed
total: passed B, failed none, error none, skipped none
table tool exit: zero
table tool stderr: empty
result file: importance-xgboost
xgboost, total gain by source predictor: pass
xgboost, total gain is given for every column used in a split of the fitted matrix and sums by the column map to its source predictors: as registered: yes
mask tool exit: zero
mask tool stderr: empty
tree: files 58, directories 9, symlinks 0
tree names: as the archive
```

Run 3:

```text
pytest exit: one
position | test | outcome
A | tests.test_models_import_origin::test_src_package_is_imported_from_the_tree_of_this_run | passed
B | tests.test_models_library_checks::test_lightgbm_leaf_minimum_counts_the_bagged_rows_of_each_tree | failed
C | tests.test_models_library_checks::test_lightgbm_seed_and_the_bin_construction_sample | failed
D | tests.test_models_library_checks::test_lightgbm_gain_maps_to_the_source_predictors | passed
total: passed B, failed B, error none, skipped none
table tool exit: zero
table tool stderr: empty
result file: lightgbm-leaf-minimum
lightgbm, min_child_samples under bagging with subsample_freq: fail
lightgbm, bagging draws a part of the fit rows for each tree: as registered: yes
lightgbm, every leaf holds at least the leaf minimum of the rows bagged for its tree: as registered: no
lightgbm, with class weights every leaf still holds at least the leaf minimum of rows: as registered: no
lightgbm, with every row weighted alike the leaf minimum still counts rows and the trees are unchanged: as registered: no
mask tool exit: zero
mask tool stderr: empty
result file: lightgbm-bin-sample-seed
lightgbm, the seed and the bin construction sample: fail
lightgbm, the same seed twice gives identical predictions: as registered: yes
lightgbm, with both shares at one and every row in the bin construction sample, a changed seed leaves the predictions unchanged: as registered: yes
lightgbm, with both shares at one and more rows than the bin construction sample, a changed seed leaves the predictions unchanged: as registered: no
mask tool exit: zero
mask tool stderr: empty
result file: importance-lightgbm
lightgbm, gain by source predictor: pass
lightgbm, gain follows the columns of the fitted matrix and sums by the column map to its source predictors: as registered: yes
mask tool exit: zero
mask tool stderr: empty
tree: files 58, directories 9, symlinks 0
tree names: as the archive
```

## 3. Against the expectations and the predictions fixed in proof P5-R2 §8

| Run | Expected under the registered behaviour | Predicted `[I]` before the run | Result | Reading |
|---|---|---|---|---|
| 1 | 14 rows passed, `passed N`, exit zero; the RF check `pass` with its six lines "yes" | as the registered behaviour | as expected, every line equal to the expected text | PASS; the RF check (row J) passes |
| 2 | 2 rows passed, `passed B`, exit zero | as the registered behaviour | as expected | PASS |
| 3 | 4 rows passed, `passed D`, exit zero | rows B and C failed, `passed B, failed B`, exit one, with the lines listed in §8 | as predicted: rows B and C failed, every result line equal to the predicted text | B and C BLOCKED with G-P5-2 and G-P5-3; row D passed |

The LightGBM lines are the same, word for word, as at P5-R on copy 09 (`pha5-record-draft-02.md` §2).

## 4. Map of the results to M7 (contract §A item 4), on one commit (`0127792`), one copy (10), protocol version 6

| M7 item | Rows | Result |
|---|---|---|
| Optuna log and integer suggestions (bounds and rounding) | run 1 D, E | passed; every line "yes" |
| RF float `min_samples_leaf` with `bootstrap=True` and float `max_samples` | run 1 J | passed; the six lines of L-P5-1 "yes" |
| LightGBM `min_child_samples` under bagging with `subsample_freq=1` | run 3 B | failed: bagging "yes"; the leaf minimum, unweighted, with class weights and with a weight shared by every row, "no" — BLOCKED with G-P5-2 |
| `KBinsDiscretizer` with repeated quantiles | run 1 K | passed; every line "yes" |
| the importance APIs and their aggregation to the original predictor | run 1 L, M, N; run 2 B; run 3 D | passed; every line "yes" |
| LightGBM `bin_construct_sample_cnt` and its seed (UD-17) | run 3 C | failed: the same seed twice "yes"; every row in the sample "yes"; more rows than the sample "no" — BLOCKED with G-P5-3 |
| Optuna's failed-trial handling (UD-50) | run 1 F, G, H, I | passed; every line "yes"; the two counting questions by the source readings F-1 and F-2 of draft 01 §5 (U50-P5 (a)) |
| supporting: the result forms; the pinned versions | run 1 B, C | passed |

**Reading:** 14 of the 16 checks show every behaviour as registered; the two LightGBM checks are BLOCKED, each with the
Owner's decision (G-P5-2, G-P5-3). The condition of G-P5-4 is met: the RF check passes at `0127792`. Under G-P5-4,
Pha 5 passes by the Owner's decision with **M7 recorded BLOCKED** on run 3 rows B and C, as Pha 1 under R-P1-1. The gate
line is the Owner's.

## 5. Proposed gate line G-P5 (for the Owner)

> G-P5: M7 recorded BLOCKED at `0127792df4a1a4e7d823637cb96e709fa3282409` on the two LightGBM checks of proof P5-R2
> (`pha5-proof-tests-copy10-draft-01.md`, SHA-256 `d7a126b5cf7c53cd67c77d361f728abb68e2f63531620a83b54bb26c1260e9d6`),
> run 3 rows B (`lightgbm-leaf-minimum`) and C (`lightgbm-bin-sample-seed`), with G-P5-2 and G-P5-3; the other 14
> checks passed, the RF check after the fix of G-P5-1 (commit `0127792`); run 1 14 of 14 passed, run 2 2 of 2, run 3 2
> of 4 as predicted. Pha 5 passed by the Owner's decision under G-P5-4, as Pha 1 under R-P1-1. Carried forward:
> CF-P5-1 (Pha 6, STEP 3.3 contract), CF-P5-2 (CW limitation, STEP 3.5 contract, an `OD-P3-n` row before the STEP 3.4
> contract), CF-P5-3 (Pha 6 check 5, the LightGBM options before the STEP 3.3 contract).

## 6. State left

- Repository: branch `step-3-2-models` at `0127792df4a1a4e7d823637cb96e709fa3282409`, nothing written by these runs.
- Copy 10: `pytest-tmp/` holds the report and the three result files of run 3 (never opened directly); the
  standard-error files of §1 and `sv-stderr-1.txt`, all tested empty and never shown. Nothing is deleted. Copies 01 to
  09 untouched since their runs.
- Pha 6 is not started.
