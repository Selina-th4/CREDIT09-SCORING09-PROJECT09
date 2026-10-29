# STEP 3.2 — Pha 3 record (draft 04: the three runs of proof P3-R2 on copy 05; M5)

**Status:** written by the implementer on 2026-10-27 at 05:35 +07 (`date` before the write: 05:35:02), in the session
"Step 3.2 Pha 2-3", under the Owner's message headed "Owner, 05:30 NGÀY 27/10/2026" (PR-P3-2 (a), proof SHA-256
`13f4f6770606b564091bee5bdc79475b48b3def7039764b289e6df305babc4af` computed by the Owner, equal to the file, checked by
the implementer at 05:31 +07). Drafts 01 to 03 stand; the runs of draft 03 (proof P3-R at `c25af0f`, version 5) stay
recorded, run 3 failed and BLOCKED. The Pha 3 gate line is the Owner's.

## 1. The runs, each exactly as written in the proof

Copy 05 (`/Users/tranhien/credit09-test-copies/05-1dd8c139d1da`) of commit `1dd8c139d1dac07c36a48c3d3a310d075c79399f`,
under protocol version 6. Each block was given to `/bin/bash` as a quoted here-document, its text that of the proof §7.

| Run | Started (about) | pytest exit | Table tool | Rows | Total line | Mask tool | Diagnostic line | Tree |
|---|---|---|---|---|---|---|---|---|
| 1 | 05:32 +07 | zero | exit zero, standard error empty | 65 | `total: passed BM, failed none, error none, skipped none` | exit zero, standard error empty | `logistic regression, integer weights against duplicated rows: largest difference exponent: minus fifteen` | 53 files, 9 directories, no symlink; names as the archive |
| 2 | 05:33 +07 | zero | exit zero, standard error empty | 15 | `total: passed O, failed none, error none, skipped none` | exit zero, standard error empty | `xgboost, integer weights against duplicated rows: largest difference exponent: minus seven` | as run 1 |
| 3 | 05:33 +07 | zero | exit zero, standard error empty | 17 | `total: passed Q, failed none, error none, skipped none` | exit zero, standard error empty | `lightgbm, integer weights against duplicated rows: largest difference exponent: zero` | as run 1 |

In each run row A, the import-origin test, passed, and every row passed. No tool exit other than zero, so OD32-12 was
not triggered. Each result is the expected one of the proof §8. The rows of run 3 that failed in P3-R (E, F, G, H to
K, L and N) passed; the rows that passed there (A to D, M, O, P, Q) passed again. No test, code or expectation was
changed, and nothing was rerun.

`C` = `/Users/tranhien/credit09-test-copies/05-1dd8c139d1da`. The runs wrote only `$C/pytest-tmp/` (now holding
`report.xml`, never opened, and the LightGBM diagnostic file of run 3; pytest cleared the earlier ones at the start of
runs 2 and 3), `$C/table-stderr-1.txt` to `-3.txt` and `$C/mask-stderr-1.txt` to `-3.txt`, each tested empty and never
shown. No git, `cat` or `grep` command ran in the copy.

## 2. Reading against M5 (contract §D) — for the Owner's gate line

M5, "F1 procedure": "F1-T1 to F1-T11 and the determinism tests pass", verified by "the results table of §F.2 for the
node IDs run in the copy of the Pha's commit"; the Pha's commit is now the fix commit `1dd8c13`, and the three runs
are those of the proof P3-R2, all on copy 05 and under one protocol version, 6.

- Every row of the three runs passed: the rows that the Pha 3 record draft 03 §2 read as F1-T1 to F1-T11, K7 and the
  determinism tests, for XGBoost (run 2, rows B to O), for LightGBM (run 3, rows B to Q), and the stop-confirmation and
  refit cases with F1-T10 and K7 (run 1, rows AT to BL), with the absence of random draws in LR and the WOE binning and
  the repeatability of RF (run 1, rows AR and AS).
- For LightGBM, the tests that need a confirmed stop (F1-T2, F1-T4, F1-T5, F1-T6, F1-T7, F1-T8 and the leaf share
  converted for the refit) and F1-T3, which checks `n_run` = N_max, passed with the source of `n_run` of version 6
  §9.3; F1-T9 (rule L-b), F1-T11 with its negative control and repeatability passed again.
- The Pha 2 rows of the file passed again (runs 1 to 3).
- **Reading:** M5 PASS at `1dd8c13` (copy 05, protocol version 6). The gate line is the Owner's (decision sheet
  2026-10-27 draft 18).
- **Diagnostics (not deciding M5, as D-P2-2 (a)):** the three diagnostic lines equal those of P2-R and P3-R; the
  LightGBM line (covered by 1, above 0.1) stays a property of `min_child_samples`, recorded for the thesis limitation
  on CW and for Pha 5 and STEP 3.5 (Owner, 23:14 +07 on 2026-10-26).

## 3. The tables as printed

Run 1:

```text
pytest exit: zero
position | test | outcome
A | tests.test_models_import_origin::test_src_package_is_imported_from_the_tree_of_this_run | passed
B | tests.test_models_fold_procedure::test_class_weights_give_positives_a_quarter_of_the_negative_mass | passed
C | tests.test_models_fold_procedure::test_class_weights_come_from_the_training_labels_only | passed
D | tests.test_models_fold_procedure::test_partition_without_both_classes_or_with_other_labels_raises | passed
E | tests.test_models_fold_procedure::test_partition_without_both_classes_or_with_other_labels_raises | passed
F | tests.test_models_fold_procedure::test_partition_without_both_classes_or_with_other_labels_raises | passed
G | tests.test_models_fold_procedure::test_partition_without_both_classes_or_with_other_labels_raises | passed
H | tests.test_models_fold_procedure::test_partition_without_both_classes_or_with_other_labels_raises | passed
I | tests.test_models_fold_procedure::test_partition_without_both_classes_or_with_other_labels_raises | passed
J | tests.test_models_fold_procedure::test_partition_without_both_classes_or_with_other_labels_raises | passed
K | tests.test_models_fold_procedure::test_partition_without_both_classes_or_with_other_labels_raises | passed
L | tests.test_models_fold_procedure::test_partition_without_both_classes_or_with_other_labels_raises | passed
M | tests.test_models_fold_procedure::test_partition_without_both_classes_or_with_other_labels_raises | passed
N | tests.test_models_fold_procedure::test_partition_without_both_classes_or_with_other_labels_raises | passed
O | tests.test_models_fold_procedure::test_partition_without_both_classes_or_with_other_labels_raises | passed
P | tests.test_models_fold_procedure::test_oversampling_keeps_every_row_and_adds_positives_up_to_one_to_four | passed
Q | tests.test_models_fold_procedure::test_oversampling_adds_nothing_at_the_class_ratio_and_refuses_beyond_it | passed
R | tests.test_models_fold_procedure::test_undersampling_keeps_every_positive_and_draws_four_negatives_per_positive | passed
S | tests.test_models_fold_procedure::test_undersampling_keeps_every_negative_when_fewer_than_four_per_positive | passed
T | tests.test_models_fold_procedure::test_resampling_after_the_inner_split_draws_only_inner_fit_rows | passed
U | tests.test_models_fold_procedure::test_resampling_after_the_inner_split_draws_only_inner_fit_rows | passed
V | tests.test_models_fold_procedure::test_resampled_rows_follow_each_mechanism_and_refuse_another | passed
W | tests.test_models_fold_procedure::test_weighted_fit_sends_the_weights_to_the_last_pipeline_step_only | passed
X | tests.test_models_fold_procedure::test_weights_reach_the_fitted_step | passed
Y | tests.test_models_fold_procedure::test_weights_reach_the_fitted_step | passed
Z | tests.test_models_fold_procedure::test_weights_reach_the_fitted_step | passed
AA | tests.test_models_fold_procedure::test_logistic_regression_integer_weights_match_duplicated_rows | passed
AB | tests.test_models_fold_procedure::test_difference_words_use_the_fixed_result_form | passed
AC | tests.test_models_fold_procedure::test_difference_words_use_the_fixed_result_form | passed
AD | tests.test_models_fold_procedure::test_difference_words_use_the_fixed_result_form | passed
AE | tests.test_models_fold_procedure::test_difference_words_use_the_fixed_result_form | passed
AF | tests.test_models_fold_procedure::test_difference_words_use_the_fixed_result_form | passed
AG | tests.test_models_fold_procedure::test_difference_words_use_the_fixed_result_form | passed
AH | tests.test_models_fold_procedure::test_difference_words_use_the_fixed_result_form | passed
AI | tests.test_models_fold_procedure::test_difference_words_use_the_fixed_result_form | passed
AJ | tests.test_models_fold_procedure::test_woe_tables_are_identical_with_and_without_weights | passed
AK | tests.test_models_fold_procedure::test_random_forest_draws_weighted_bootstrap_samples_of_the_registered_size | passed
AL | tests.test_models_fold_procedure::test_logistic_regression_has_the_registered_settings | passed
AM | tests.test_models_fold_procedure::test_registered_logistic_regression_fits_the_l_two_penalty | passed
AN | tests.test_models_fold_procedure::test_woe_logistic_regression_has_the_baseline_and_the_tuned_settings | passed
AO | tests.test_models_fold_procedure::test_random_forest_has_the_registered_settings | passed
AP | tests.test_models_fold_procedure::test_inner_split_is_one_stratified_tenth_of_the_fold_train | passed
AQ | tests.test_models_fold_procedure::test_fit_once_fits_the_whole_fold_train_and_predicts_the_validation_rows | passed
AR | tests.test_models_fold_procedure::test_logistic_regression_and_woe_binning_take_no_random_draws | passed
AS | tests.test_models_fold_procedure::test_random_forest_fits_are_repeatable | passed
AT | tests.test_models_fold_procedure::test_stop_confirmation_accepts_only_a_consistent_stop_record | passed
AU | tests.test_models_fold_procedure::test_stop_confirmation_accepts_only_a_consistent_stop_record | passed
AV | tests.test_models_fold_procedure::test_stop_confirmation_accepts_only_a_consistent_stop_record | passed
AW | tests.test_models_fold_procedure::test_stop_confirmation_accepts_only_a_consistent_stop_record | passed
AX | tests.test_models_fold_procedure::test_stop_confirmation_accepts_only_a_consistent_stop_record | passed
AY | tests.test_models_fold_procedure::test_stop_confirmation_accepts_only_a_consistent_stop_record | passed
AZ | tests.test_models_fold_procedure::test_stop_confirmation_accepts_only_a_consistent_stop_record | passed
BA | tests.test_models_fold_procedure::test_stop_confirmation_accepts_only_a_consistent_stop_record | passed
BB | tests.test_models_fold_procedure::test_stop_confirmation_accepts_only_a_consistent_stop_record | passed
BC | tests.test_models_fold_procedure::test_stop_confirmation_accepts_only_a_consistent_stop_record | passed
BD | tests.test_models_fold_procedure::test_stop_confirmation_accepts_only_a_consistent_stop_record | passed
BE | tests.test_models_fold_procedure::test_stop_confirmation_accepts_only_a_consistent_stop_record | passed
BF | tests.test_models_fold_procedure::test_stop_confirmation_accepts_only_a_consistent_stop_record | passed
BG | tests.test_models_fold_procedure::test_stop_confirmation_accepts_only_a_consistent_stop_record | passed
BH | tests.test_models_fold_procedure::test_stop_confirmation_accepts_only_a_consistent_stop_record | passed
BI | tests.test_models_fold_procedure::test_stop_confirmation_accepts_only_a_consistent_stop_record | passed
BJ | tests.test_models_fold_procedure::test_stop_confirmation_accepts_only_a_consistent_stop_record | passed
BK | tests.test_models_fold_procedure::test_stop_confirmation_accepts_only_a_consistent_stop_record | passed
BL | tests.test_models_fold_procedure::test_refit_with_other_rounds_than_the_confirmed_count_is_rejected | passed
BM | tests.test_models_fold_procedure::test_unconfirmed_scope_names_every_kind_of_run_and_other_inputs_are_refused | passed
total: passed BM, failed none, error none, skipped none
table tool exit: zero
table tool stderr: empty
diagnostic line:
logistic regression, integer weights against duplicated rows: largest difference exponent: minus fifteen
mask tool exit: zero
mask tool stderr: empty
tree: files 53, directories 9, symlinks 0
tree names: as the archive
```

Run 2:

```text
pytest exit: zero
position | test | outcome
A | tests.test_models_import_origin::test_src_package_is_imported_from_the_tree_of_this_run | passed
B | tests.test_models_fold_procedure::test_xgboost_weights_reach_the_fitted_step | passed
C | tests.test_models_fold_procedure::test_xgboost_integer_weights_against_duplicated_rows_is_recorded | passed
D | tests.test_models_fold_procedure::test_xgboost_has_the_registered_settings | passed
E | tests.test_models_fold_procedure::test_xgboost_early_stop_is_confirmed_and_the_refit_uses_its_rounds | passed
F | tests.test_models_fold_procedure::test_xgboost_inner_split_keeps_the_validation_fold_out_of_every_fit | passed
G | tests.test_models_fold_procedure::test_xgboost_refit_uses_the_whole_fold_train_by_the_weighting_rule | passed
H | tests.test_models_fold_procedure::test_xgboost_refit_uses_the_whole_fold_train_by_the_weighting_rule | passed
I | tests.test_models_fold_procedure::test_xgboost_refit_uses_the_whole_fold_train_by_the_weighting_rule | passed
J | tests.test_models_fold_procedure::test_xgboost_refit_uses_the_whole_fold_train_by_the_weighting_rule | passed
K | tests.test_models_fold_procedure::test_xgboost_without_a_stop_reaches_n_max_and_is_not_refit | passed
L | tests.test_models_fold_procedure::test_xgboost_stop_on_the_last_round_is_confirmed | passed
M | tests.test_models_fold_procedure::test_xgboost_stopping_score_never_leaves_the_fold_procedure | passed
N | tests.test_models_fold_procedure::test_xgboost_stop_follows_the_auc_curve_alone | passed
O | tests.test_models_fold_procedure::test_xgboost_fold_procedure_is_repeatable | passed
total: passed O, failed none, error none, skipped none
table tool exit: zero
table tool stderr: empty
diagnostic line:
xgboost, integer weights against duplicated rows: largest difference exponent: minus seven
mask tool exit: zero
mask tool stderr: empty
tree: files 53, directories 9, symlinks 0
tree names: as the archive
```

Run 3:

```text
pytest exit: zero
position | test | outcome
A | tests.test_models_import_origin::test_src_package_is_imported_from_the_tree_of_this_run | passed
B | tests.test_models_fold_procedure::test_lightgbm_weights_reach_the_fitted_step | passed
C | tests.test_models_fold_procedure::test_lightgbm_integer_weights_against_duplicated_rows_is_recorded | passed
D | tests.test_models_fold_procedure::test_lightgbm_has_the_registered_settings | passed
E | tests.test_models_fold_procedure::test_lightgbm_leaf_share_is_converted_for_each_fit | passed
F | tests.test_models_fold_procedure::test_lightgbm_early_stop_is_confirmed_and_the_refit_uses_its_rounds | passed
G | tests.test_models_fold_procedure::test_lightgbm_inner_split_keeps_the_validation_fold_out_of_every_fit | passed
H | tests.test_models_fold_procedure::test_lightgbm_refit_uses_the_whole_fold_train_by_the_weighting_rule | passed
I | tests.test_models_fold_procedure::test_lightgbm_refit_uses_the_whole_fold_train_by_the_weighting_rule | passed
J | tests.test_models_fold_procedure::test_lightgbm_refit_uses_the_whole_fold_train_by_the_weighting_rule | passed
K | tests.test_models_fold_procedure::test_lightgbm_refit_uses_the_whole_fold_train_by_the_weighting_rule | passed
L | tests.test_models_fold_procedure::test_lightgbm_without_a_stop_reaches_n_max_and_is_not_refit | passed
M | tests.test_models_fold_procedure::test_lightgbm_stop_on_the_last_round_is_not_confirmed | passed
N | tests.test_models_fold_procedure::test_lightgbm_stopping_score_never_leaves_the_fold_procedure | passed
O | tests.test_models_fold_procedure::test_lightgbm_stop_follows_the_auc_curve_alone | passed
P | tests.test_models_fold_procedure::test_lightgbm_with_auc_only_as_an_evaluation_metric_is_rejected | passed
Q | tests.test_models_fold_procedure::test_lightgbm_fold_procedure_is_repeatable | passed
total: passed Q, failed none, error none, skipped none
table tool exit: zero
table tool stderr: empty
diagnostic line:
lightgbm, integer weights against duplicated rows: largest difference exponent: zero
mask tool exit: zero
mask tool stderr: empty
tree: files 53, directories 9, symlinks 0
tree names: as the archive
```

## 4. State left

- Repository: branch `step-3-2-models` at `1dd8c139d1dac07c36a48c3d3a310d075c79399f`, nothing written by these runs;
  `main` at `91b7e3eb0f1ef35783df253f50ce9765857a9641`.
- Copy 05: `pytest-tmp/` holds `report.xml` (never opened) and the LightGBM diagnostic file of run 3;
  `table-stderr-1.txt` to `-3.txt`, `mask-stderr-1.txt` to `-3.txt`, `sv-stderr-1.txt` to `-9.txt`, all tested empty and
  never shown. Nothing is deleted. Copy 04 is untouched.
- Pha 4 is not started.
