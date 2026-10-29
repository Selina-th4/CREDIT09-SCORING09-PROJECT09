# STEP 3.2 — Pha 2 record (draft 05: the three runs of proof P2-R)

**Status:** written by the implementer on 2026-10-26 at 23:06 +07 (`date` before the write: 23:06:03), in the session
"Step 3.2 Pha 2-3", under the Owner's messages headed "Owner, 22:59 NGÀY 26/10/2026" (DEV-P2-2 (a), with the rule that
an unexpected exit status stops the work before any rerun) and "Owner, 23:00 NGÀY 26/10/2026" (PR-P2-1 (a), proof
SHA-256 `d2527a2a39088046c50a00ad7f08a4e44756a4287d4aa218cb353e107e10eb99` computed by the Owner, equal to the file).
Drafts 01 to 04 stand. The Pha 2 gate line is the Owner's.

## 1. The runs, each exactly as written in the proof

| Run | Started (about) | pytest exit | Table tool | Rows | Total line | Mask tool | Diagnostic line |
|---|---|---|---|---|---|---|---|
| 1 | 23:03 +07 | zero | exit zero, standard error empty | 79 | `total: passed CA, failed none, error none, skipped none` | exit zero, standard error empty | `logistic regression, integer weights against duplicated rows: largest difference exponent: minus fifteen` |
| 2 | 23:04 +07 | zero | exit zero, standard error empty | 3 | `total: passed C, failed none, error none, skipped none` | exit zero, standard error empty | `xgboost, integer weights against duplicated rows: largest difference exponent: minus seven` |
| 3 | 23:05 +07 | zero | exit zero, standard error empty | 3 | `total: passed C, failed none, error none, skipped none` | exit zero, standard error empty | `lightgbm, integer weights against duplicated rows: largest difference exponent: zero` |

In each run row A is `tests.test_models_import_origin::test_src_package_is_imported_from_the_tree_of_this_run`,
passed. Every row of every run passed. No run ended "other", so the OpenMP risk did not occur. After each run the block
printed `tree: files 53, directories 9, symlinks 0` and `tree names: as the archive`.

`C` = `/Users/tranhien/credit09-test-copies/03-ef770fba06a9`. The runs wrote only `$C/pytest-tmp/` (now holding
`report.xml`, never opened, and the LightGBM diagnostic file of run 3; pytest cleared the earlier ones at the start of
runs 2 and 3), `$C/table-stderr-1.txt` to `-3.txt` and `$C/mask-stderr-1.txt` to `-3.txt`, each tested empty and never
shown.

## 2. Reading against M2 (D-T12), M3 and M4 (contract §D) — for the Owner's gate line

- **M2, D-T12:** passed: the WOE branch maps strings exactly as the shared normaliser does (row Y), with W-T8 (rows M,
  N) and W-T9 (row O).
- **M3:** W-T1 to W-T13 passed (rows B to X), the `__RARE__` case with `c_min` = 50 for W-T2 and W-T4 (rows F, G), the
  fitting spy over the binning, the normaliser and the WOE mapping (row Z), and the registered binning, `bins_actual`,
  the tables, the selection, the output, S2, S4 and the column guard of the WOE branch (rows AA to AQ).
- **M4:** passed: the CW weights from fold-train counts with the 1:4 mass (rows AR to BE), OS and US (rows BF to BI,
  BL), sampling after the inner split (rows BJ, BK), `sample_weight` reaching only the last step of a pipeline (row BM),
  the weights reaching the fitted step of LR, LR + WOE and RF (rows BN to BP) and of XGBoost and LightGBM (run 2 row B,
  run 3 row B), LR integer weights against duplicated rows within 1e-9 (row BQ), the WOE tables identical with and
  without weights (row BZ), and the RF weighted bootstrap drawn as `int(max_samples × Σw)` samples by the weighted
  draw (row CA). The result-form helper passed (rows BR to BY).
- **Diagnostics (D-P2-2 (a), not deciding M4):** XGBoost with both shares at 1: the largest difference of the
  predictions between integer weights and duplicated rows is covered by 1e-7; LightGBM: covered by 1, that is, above
  0.1. `[I]` The LightGBM size agrees with its `min_child_samples`, which counts rows and not weights, so that weighted
  and duplicated rows allow different leaves; this is a property of the mechanism, recorded for the thesis limitation
  on CW, not a failed check.
- **LR line (D-P2-1 (a)):** exponent minus fifteen, within every value the final S8 tolerance can take (its ceiling
  is 1e-9).
- No test expectation was changed. The risks stated before the run (draft 02 §7) did not occur.

## 3. The tables as printed

Run 1:

```text
pytest exit: zero
position | test | outcome
A | tests.test_models_import_origin::test_src_package_is_imported_from_the_tree_of_this_run | passed
B | tests.test_models_pipeline_woe::test_empty_bin_has_zero_woe | passed
C | tests.test_models_pipeline_woe::test_good_only_bin_has_a_finite_positive_reference_woe | passed
D | tests.test_models_pipeline_woe::test_bad_only_bin_has_a_finite_negative_reference_woe | passed
E | tests.test_models_pipeline_woe::test_very_small_bins_have_the_reference_woe_closer_to_zero_than_unsmoothed | passed
F | tests.test_models_pipeline_woe::test_rare_bin_without_bad_rows_has_the_reference_woe | passed
G | tests.test_models_pipeline_woe::test_rare_bin_without_bad_rows_has_the_reference_woe | passed
H | tests.test_models_pipeline_woe::test_bin_at_the_population_rate_has_zero_woe | passed
I | tests.test_models_pipeline_woe::test_woe_sign_follows_the_bin_bad_rate | passed
J | tests.test_models_pipeline_woe::test_smoothed_distributions_each_sum_to_one | passed
K | tests.test_models_pipeline_woe::test_smoothed_distributions_each_sum_to_one | passed
L | tests.test_models_pipeline_woe::test_smoothed_distributions_each_sum_to_one | passed
M | tests.test_models_pipeline_woe::test_numeric_missing_value_maps_by_its_presence_in_fold_train | passed
N | tests.test_models_pipeline_woe::test_string_missing_value_maps_by_its_presence_in_fold_train | passed
O | tests.test_models_pipeline_woe::test_category_never_seen_in_fold_train_has_zero_woe_and_is_counted | passed
P | tests.test_models_pipeline_woe::test_changed_validation_rows_leave_the_mapping_and_the_selection_unchanged | passed
Q | tests.test_models_pipeline_woe::test_value_outside_every_rule_raises | passed
R | tests.test_models_pipeline_woe::test_value_outside_every_rule_raises | passed
S | tests.test_models_pipeline_woe::test_value_outside_every_rule_raises | passed
T | tests.test_models_pipeline_woe::test_value_outside_every_rule_raises | passed
U | tests.test_models_pipeline_woe::test_value_outside_every_rule_raises | passed
V | tests.test_models_pipeline_woe::test_fold_train_with_a_single_class_raises | passed
W | tests.test_models_pipeline_woe::test_fold_train_with_a_single_class_raises | passed
X | tests.test_models_pipeline_woe::test_string_missing_bin_is_counted_once_with_the_reference_woe_and_iv | passed
Y | tests.test_models_pipeline_woe::test_string_mapping_is_the_shared_normaliser_mapping | passed
Z | tests.test_models_pipeline_woe::test_binning_and_mapping_are_fitted_on_fold_train_rows_only | passed
AA | tests.test_models_pipeline_woe::test_numeric_predictors_use_the_registered_quantile_binning | passed
AB | tests.test_models_pipeline_woe::test_repeated_quantile_edges_record_fewer_bins_than_requested | passed
AC | tests.test_models_pipeline_woe::test_bin_tables_reproduce_woe_and_iv_from_their_fold_train_counts | passed
AD | tests.test_models_pipeline_woe::test_top_k_keeps_the_predictors_with_the_highest_information_values | passed
AE | tests.test_models_pipeline_woe::test_equal_information_values_keep_the_configured_order | passed
AF | tests.test_models_pipeline_woe::test_equal_information_values_keep_the_configured_order | passed
AG | tests.test_models_pipeline_woe::test_top_k_all_keeps_every_predictor | passed
AH | tests.test_models_pipeline_woe::test_top_k_outside_its_values_raises | passed
AI | tests.test_models_pipeline_woe::test_top_k_outside_its_values_raises | passed
AJ | tests.test_models_pipeline_woe::test_top_k_outside_its_values_raises | passed
AK | tests.test_models_pipeline_woe::test_top_k_outside_its_values_raises | passed
AL | tests.test_models_pipeline_woe::test_output_is_dense_float_with_one_woe_column_per_selected_predictor | passed
AM | tests.test_models_pipeline_woe::test_sentinel_rows_fill_the_missing_bin_and_add_no_column | passed
AN | tests.test_models_pipeline_woe::test_update_day_predictor_is_binned_without_a_clip | passed
AO | tests.test_models_pipeline_woe::test_preprocessor_refuses_key_label_or_gender_as_a_predictor | passed
AP | tests.test_models_pipeline_woe::test_preprocessor_refuses_key_label_or_gender_as_a_predictor | passed
AQ | tests.test_models_pipeline_woe::test_preprocessor_refuses_key_label_or_gender_as_a_predictor | passed
AR | tests.test_models_fold_procedure::test_class_weights_give_positives_a_quarter_of_the_negative_mass | passed
AS | tests.test_models_fold_procedure::test_class_weights_come_from_the_training_labels_only | passed
AT | tests.test_models_fold_procedure::test_partition_without_both_classes_or_with_other_labels_raises | passed
AU | tests.test_models_fold_procedure::test_partition_without_both_classes_or_with_other_labels_raises | passed
AV | tests.test_models_fold_procedure::test_partition_without_both_classes_or_with_other_labels_raises | passed
AW | tests.test_models_fold_procedure::test_partition_without_both_classes_or_with_other_labels_raises | passed
AX | tests.test_models_fold_procedure::test_partition_without_both_classes_or_with_other_labels_raises | passed
AY | tests.test_models_fold_procedure::test_partition_without_both_classes_or_with_other_labels_raises | passed
AZ | tests.test_models_fold_procedure::test_partition_without_both_classes_or_with_other_labels_raises | passed
BA | tests.test_models_fold_procedure::test_partition_without_both_classes_or_with_other_labels_raises | passed
BB | tests.test_models_fold_procedure::test_partition_without_both_classes_or_with_other_labels_raises | passed
BC | tests.test_models_fold_procedure::test_partition_without_both_classes_or_with_other_labels_raises | passed
BD | tests.test_models_fold_procedure::test_partition_without_both_classes_or_with_other_labels_raises | passed
BE | tests.test_models_fold_procedure::test_partition_without_both_classes_or_with_other_labels_raises | passed
BF | tests.test_models_fold_procedure::test_oversampling_keeps_every_row_and_adds_positives_up_to_one_to_four | passed
BG | tests.test_models_fold_procedure::test_oversampling_adds_nothing_at_the_class_ratio_and_refuses_beyond_it | passed
BH | tests.test_models_fold_procedure::test_undersampling_keeps_every_positive_and_draws_four_negatives_per_positive | passed
BI | tests.test_models_fold_procedure::test_undersampling_keeps_every_negative_when_fewer_than_four_per_positive | passed
BJ | tests.test_models_fold_procedure::test_resampling_after_the_inner_split_draws_only_inner_fit_rows | passed
BK | tests.test_models_fold_procedure::test_resampling_after_the_inner_split_draws_only_inner_fit_rows | passed
BL | tests.test_models_fold_procedure::test_resampled_rows_follow_each_mechanism_and_refuse_another | passed
BM | tests.test_models_fold_procedure::test_weighted_fit_sends_the_weights_to_the_last_pipeline_step_only | passed
BN | tests.test_models_fold_procedure::test_weights_reach_the_fitted_step | passed
BO | tests.test_models_fold_procedure::test_weights_reach_the_fitted_step | passed
BP | tests.test_models_fold_procedure::test_weights_reach_the_fitted_step | passed
BQ | tests.test_models_fold_procedure::test_logistic_regression_integer_weights_match_duplicated_rows | passed
BR | tests.test_models_fold_procedure::test_difference_words_use_the_fixed_result_form | passed
BS | tests.test_models_fold_procedure::test_difference_words_use_the_fixed_result_form | passed
BT | tests.test_models_fold_procedure::test_difference_words_use_the_fixed_result_form | passed
BU | tests.test_models_fold_procedure::test_difference_words_use_the_fixed_result_form | passed
BV | tests.test_models_fold_procedure::test_difference_words_use_the_fixed_result_form | passed
BW | tests.test_models_fold_procedure::test_difference_words_use_the_fixed_result_form | passed
BX | tests.test_models_fold_procedure::test_difference_words_use_the_fixed_result_form | passed
BY | tests.test_models_fold_procedure::test_difference_words_use_the_fixed_result_form | passed
BZ | tests.test_models_fold_procedure::test_woe_tables_are_identical_with_and_without_weights | passed
CA | tests.test_models_fold_procedure::test_random_forest_draws_weighted_bootstrap_samples_of_the_registered_size | passed
total: passed CA, failed none, error none, skipped none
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
total: passed C, failed none, error none, skipped none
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
total: passed C, failed none, error none, skipped none
table tool exit: zero
table tool stderr: empty
diagnostic line:
lightgbm, integer weights against duplicated rows: largest difference exponent: zero
mask tool exit: zero
mask tool stderr: empty
tree: files 53, directories 9, symlinks 0
tree names: as the archive
```
