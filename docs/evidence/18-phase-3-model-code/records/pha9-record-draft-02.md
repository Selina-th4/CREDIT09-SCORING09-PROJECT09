# STEP 3.2 — Pha 9 record (draft 02: the runs of M13, its reading, and the closure package)

**Status:** written by the implementer on 2026-10-29 at 02:55 +07 (`date` before the write: 02:55:46), in the session
"Step 3.2 pha 9", under the Owner's messages headed "Owner, 02:33 NGÀY 29/10/2026" (P9-A1 to P9-A3 and P9-D3; the
runs of M13) and "Owner, 02:44 NGÀY 29/10/2026" (P9-D4, P9-M13 and P9-O7; this record, the sheet draft 08 and the
closure package). Draft 01, `pha9-record-draft-01.md` (SHA-256 `68e35f80b2df2b398bd18179a636275ad1bf3f36915e322d8fdab232f928b1ec`), is
kept as written. Nothing was staged, committed, pushed or switched in the repository; nothing was deleted. This record
decides nothing.

## 1. The scan and the backup of turn 1 (the report of 02:30 +07)

- **Scan of P6-N1 (b):** `p6n1_scan_p7.py` (SHA-256 `3dd3c033b9a73393628fc80ee0d185d0190c842254e30eb001ad3290b69a024f`),
  its SHA-256 checked first with `shasum -a 256 -c` (OK); the rule file `decision-sheet-2026-10-27-draft-35.md`
  (SHA-256 `b6166f11e9e7598edf381288bd6bd14c9b0652502e86f0ea38642d31dc18c1dd`, as OD32-29 records it) with line 16,
  the sheet not opened by the implementer; seven prefixes loaded; counts only, the output written to a file of the
  session's temporary folder and shown without the line positions; exit zero. Five files: the kept name list of copy
  13, the proof P9-R, its diff, the record draft 01 and the sheet draft 07. Every count zero, except three mention lines
  in the proof: rule statements carried unchanged from P7-R draft 02 (the row of `tests/test_application.py` in §2,
  the sentence on `ROOT` in §3 and the safety sentence of §10); the diff holds no mention line, so none of them changed
  (SC-P6-1 (a)).
- **Backup under B-1** (`main` of `/Users/tranhien/CREDIT09-local-backup`), in one script that stopped at the first
  unexpected status and held no pipe character: the branch `main`; the local HEAD
  `5015d8742e142762bf91fc427fa31937bea8c9b4` equal to the remote; no tracked change and nothing staged; the manifest
  name `MANIFEST-drafts-2026-10-29-step32-06.sha256` unused and the five targets absent; the five files copied with
  `cp -n` into `drafts/step32-execution/` and equal to their sources (`cmp`); the manifest of five lines, self-check
  five `OK`; exactly six paths staged, each of mode `100644`; `user.name` Selina-th4 with a noreply address; commit
  `6dcdbb856d5573e2e8019f488f527065ab7f68fb` ("Back up the STEP 3.2 Pha 9 proof, record and sheet drafts of
  2026-10-29", parent `5015d87`), pushed, the remote `main` equal to it; the repository `PRIVATE`; a fresh clone
  `verify-clone-p9-01` in the session's scratchpad at that commit gave five `OK`; the clone deleted with one `rm -r` on
  its absolute path, run on its own (no output), then `test ! -e` exit zero.

## 2. The Owner's answers of 02:33 +07

- **The advisory check, as the Owner states it:** the SHA-256 of the proof, its diff, the record draft 01, the sheet
  draft 07 and the kept name list as reported; the diff made again with `diff -u --label` and byte-equal to the diff
  file, read in full; the four blocks of the proof line for line those of P7-R draft 02 except the line `C=`, which
  names `/Users/tranhien/credit09-test-copies/13-9a263c27e0aa`; §4 (the script pins), §6 (the node IDs) and the
  prediction lines of §8 byte-equal to P7-R draft 02; the SHA-256 of the three scripts as pinned; the count-only filter
  zero on the record, the sheet and the diff; the backup commit `6dcdbb856d5573e2e8019f488f527065ab7f68fb` on the
  remote.
- **P9-A1 (a), the acceptance line, as the Owner wrote it:** "P9-R draft 01 accepted:
  pha9-proof-tests-copy13-draft-01.md SHA-256 d4f66c1cbf8b3ed0deea60f491a0f0419f0ea6e630291fc153826124f4da1e93;
  test_results_table_r7.py 9a7b7361bbcea2577b46846d920f5b0b4bedd21eaa1735a936dedc3928aa6eeb; mask_numeric_r7.py
  7999162b73f501d2f46ca97479fd8ab3706a40486628b4cc6f5abee7f619ef6b; pha7_copy_tree_check_r2.py
  080bd40e8a7e1600aefc56e5e985acc46277cba9284609f0eeba6243a725355b."
- **P9-A2 (a):** P9-O3 recorded as an observation; no proof draft 02.
- **P9-A3 (a):** P9-O4 recorded; P9-O5 left to AG-4, which the Owner decides with the exceptions stated (M2, M7, M9,
  and M13 if it comes out as predicted), as at AG-1 and AG-2.
- **P9-D3 (b):** read under AG2-D3, not a deviation. From then on, Python code that holds the pipe character is written
  to a script file in the session's temporary folder and not passed with `-c`.

## 3. The runs of M13 (turn of 02:33 +07)

- **`rtk` check**, a command of its own: `wc -l` on the proof and the record draft 01: `497`, `172`, `669 total`, no
  `Σ`; exit zero (P9-O7).
- **The four blocks of §7 of the accepted proof**, each given to `/bin/bash` as a quoted here-document, its text copied
  from lines 239 to 270, 276 to 298, 304 to 335 and 341 to 363 of the proof; each started in the background of the
  session and its output read when it ended; each run started only after the output of the one before was read and
  found as predicted. The console output of pytest was discarded; the report was never opened directly; the result
  files were shown only through the mask tool; no standard-error file was shown; no git, `cat`, `grep` or `awk`
  command ran in the copy.

Run 1, output as printed:

```text
script pins: as accepted
pytest exit: one
position | test | outcome
A | tests.test_models_import_origin::test_src_package_is_imported_from_the_tree_of_this_run | passed
B | tests.test_models_pipeline_common::test_vocabulary_for_each_combination_of_rare_and_missing_values | passed
C | tests.test_models_pipeline_common::test_vocabulary_for_each_combination_of_rare_and_missing_values | passed
D | tests.test_models_pipeline_common::test_vocabulary_for_each_combination_of_rare_and_missing_values | passed
E | tests.test_models_pipeline_common::test_vocabulary_for_each_combination_of_rare_and_missing_values | passed
F | tests.test_models_pipeline_common::test_category_counted_below_the_minimum_becomes_rare | passed
G | tests.test_models_pipeline_common::test_missing_value_maps_by_its_presence_in_fold_train | passed
H | tests.test_models_pipeline_common::test_rare_and_unseen_values_ignore_counts_outside_fold_train | passed
I | tests.test_models_pipeline_common::test_normalised_values_stay_in_the_vocabulary_or_unknown | passed
J | tests.test_models_pipeline_common::test_reserved_token_in_fold_train_raises | passed
K | tests.test_models_pipeline_common::test_reserved_token_in_fold_train_raises | passed
L | tests.test_models_pipeline_common::test_reserved_token_in_fold_train_raises | passed
M | tests.test_models_pipeline_common::test_reserved_token_outside_fold_train_raises | passed
N | tests.test_models_pipeline_common::test_reserved_token_outside_fold_train_raises | passed
O | tests.test_models_pipeline_common::test_reserved_token_outside_fold_train_raises | passed
P | tests.test_models_pipeline_common::test_category_value_that_is_not_a_string_raises | passed
Q | tests.test_models_pipeline_common::test_normaliser_leaves_its_input_unchanged | passed
R | tests.test_models_pipeline_common::test_sentinel_is_replaced_by_exact_match_only | passed
S | tests.test_models_pipeline_common::test_sentinel_indicator_flags_the_rows_that_held_the_value | passed
T | tests.test_models_pipeline_common::test_clip_bounds_are_linear_quantiles_of_non_missing_fold_train_values | passed
U | tests.test_models_pipeline_common::test_clip_applies_fold_train_bounds_and_keeps_missing_values | passed
V | tests.test_models_pipeline_common::test_predictor_without_fold_train_values_gets_no_clip | passed
W | tests.test_models_pipeline_common::test_numeric_predictors_are_classified_from_their_non_missing_values | passed
X | tests.test_models_pipeline_common::test_infinite_numeric_value_raises | passed
Y | tests.test_models_pipeline_common::test_infinite_numeric_value_raises | passed
Z | tests.test_models_pipeline_common::test_numeric_predictor_with_a_text_dtype_raises | passed
AA | tests.test_models_pipeline_common::test_column_guard_rejects_key_label_and_gender_columns | passed
AB | tests.test_models_pipeline_common::test_column_guard_rejects_key_label_and_gender_columns | passed
AC | tests.test_models_pipeline_common::test_column_guard_rejects_key_label_and_gender_columns | passed
AD | tests.test_models_pipeline_common::test_column_guard_rejects_a_predictor_outside_the_eligible_set | passed
AE | tests.test_models_pipeline_common::test_column_guard_rejects_a_predictor_listed_twice | passed
AF | tests.test_models_pipeline_common::test_column_guard_accepts_eligible_predictors | passed
AG | tests.test_models_pipeline_onehot::test_encoder_gives_each_real_category_a_column_and_unknown_all_zeros | passed
AH | tests.test_models_pipeline_onehot::test_encoder_raises_on_a_value_outside_its_vocabulary | passed
AI | tests.test_models_pipeline_onehot::test_encoder_drop_covers_one_column_and_a_misaligned_input_raises | passed
AJ | tests.test_models_pipeline_onehot::test_output_is_dense_float_with_a_recorded_schema | passed
AK | tests.test_models_pipeline_onehot::test_output_is_dense_float_with_a_recorded_schema | passed
AL | tests.test_models_pipeline_onehot::test_key_label_and_gender_columns_never_reach_the_output | passed
AM | tests.test_models_pipeline_onehot::test_key_label_and_gender_columns_never_reach_the_output | passed
AN | tests.test_models_pipeline_onehot::test_preprocessor_refuses_key_label_or_gender_as_a_predictor | passed
AO | tests.test_models_pipeline_onehot::test_preprocessor_refuses_key_label_or_gender_as_a_predictor | passed
AP | tests.test_models_pipeline_onehot::test_preprocessor_refuses_key_label_or_gender_as_a_predictor | passed
AQ | tests.test_models_pipeline_onehot::test_preprocessor_refuses_an_ineligible_predictor | passed
AR | tests.test_models_pipeline_onehot::test_unknown_branch_raises | passed
AS | tests.test_models_pipeline_onehot::test_categorical_missing_rare_and_unseen_rows_encode_as_specified | passed
AT | tests.test_models_pipeline_onehot::test_categorical_missing_rare_and_unseen_rows_encode_as_specified | passed
AU | tests.test_models_pipeline_onehot::test_reserved_token_raises_in_fold_train_and_outside_it | passed
AV | tests.test_models_pipeline_onehot::test_reserved_token_raises_in_fold_train_and_outside_it | passed
AW | tests.test_models_pipeline_onehot::test_infinite_numeric_value_raises_in_fold_train_and_outside_it | passed
AX | tests.test_models_pipeline_onehot::test_infinite_numeric_value_raises_in_fold_train_and_outside_it | passed
AY | tests.test_models_pipeline_onehot::test_linear_branch_imputes_fold_train_medians_and_flags_missing_values | passed
AZ | tests.test_models_pipeline_onehot::test_linear_branch_scales_continuous_predictors_only | passed
BA | tests.test_models_pipeline_onehot::test_binary_classification_is_decided_per_fold_from_fold_train_only | passed
BB | tests.test_models_pipeline_onehot::test_linear_branch_flags_the_sentinel_through_the_missing_indicator_only | passed
BC | tests.test_models_pipeline_onehot::test_tree_branch_adds_the_sentinel_indicator_and_keeps_missing_values | passed
BD | tests.test_models_pipeline_onehot::test_update_predictors_are_clipped_for_logistic_regression_only | passed
BE | tests.test_models_pipeline_onehot::test_linear_branch_fits_every_step_on_fold_train_rows_only | passed
BF | tests.test_models_pipeline_onehot::test_tree_branch_fits_only_the_normaliser_and_encoders_on_fold_train_rows | passed
BG | tests.test_models_pipeline_onehot::test_random_forest_accepts_missing_values_in_the_dense_output | passed
BH | tests.test_models_pipeline_onehot::test_dense_guard_refuses_a_sparse_matrix_with_missing_values | passed
BI | tests.test_models_pipeline_onehot::test_predictor_all_zero_in_fold_train_is_neutral_at_prediction | passed
BJ | tests.test_models_pipeline_onehot::test_predictor_all_one_in_fold_train_is_neutral_at_prediction | failed
BK | tests.test_models_pipeline_onehot::test_predictor_missing_in_fold_train_is_neutral_at_prediction | failed
BL | tests.test_models_pipeline_onehot::test_predictor_all_one_in_fold_train_stays_within_the_solver_bound | passed
BM | tests.test_models_pipeline_onehot::test_predictor_missing_in_fold_train_stays_within_the_solver_bound | passed
BN | tests.test_models_pipeline_onehot::test_logistic_solver_leaves_the_intercept_unpenalised | passed
BO | tests.test_models_pipeline_woe::test_empty_bin_has_zero_woe | passed
BP | tests.test_models_pipeline_woe::test_good_only_bin_has_a_finite_positive_reference_woe | passed
BQ | tests.test_models_pipeline_woe::test_bad_only_bin_has_a_finite_negative_reference_woe | passed
BR | tests.test_models_pipeline_woe::test_very_small_bins_have_the_reference_woe_closer_to_zero_than_unsmoothed | passed
BS | tests.test_models_pipeline_woe::test_rare_bin_without_bad_rows_has_the_reference_woe | passed
BT | tests.test_models_pipeline_woe::test_rare_bin_without_bad_rows_has_the_reference_woe | passed
BU | tests.test_models_pipeline_woe::test_bin_at_the_population_rate_has_zero_woe | passed
BV | tests.test_models_pipeline_woe::test_woe_sign_follows_the_bin_bad_rate | passed
BW | tests.test_models_pipeline_woe::test_smoothed_distributions_each_sum_to_one | passed
BX | tests.test_models_pipeline_woe::test_smoothed_distributions_each_sum_to_one | passed
BY | tests.test_models_pipeline_woe::test_smoothed_distributions_each_sum_to_one | passed
BZ | tests.test_models_pipeline_woe::test_numeric_missing_value_maps_by_its_presence_in_fold_train | passed
CA | tests.test_models_pipeline_woe::test_string_missing_value_maps_by_its_presence_in_fold_train | passed
CB | tests.test_models_pipeline_woe::test_category_never_seen_in_fold_train_has_zero_woe_and_is_counted | passed
CC | tests.test_models_pipeline_woe::test_changed_validation_rows_leave_the_mapping_and_the_selection_unchanged | passed
CD | tests.test_models_pipeline_woe::test_value_outside_every_rule_raises | passed
CE | tests.test_models_pipeline_woe::test_value_outside_every_rule_raises | passed
CF | tests.test_models_pipeline_woe::test_value_outside_every_rule_raises | passed
CG | tests.test_models_pipeline_woe::test_value_outside_every_rule_raises | passed
CH | tests.test_models_pipeline_woe::test_value_outside_every_rule_raises | passed
CI | tests.test_models_pipeline_woe::test_fold_train_with_a_single_class_raises | passed
CJ | tests.test_models_pipeline_woe::test_fold_train_with_a_single_class_raises | passed
CK | tests.test_models_pipeline_woe::test_string_missing_bin_is_counted_once_with_the_reference_woe_and_iv | passed
CL | tests.test_models_pipeline_woe::test_string_mapping_is_the_shared_normaliser_mapping | passed
CM | tests.test_models_pipeline_woe::test_binning_and_mapping_are_fitted_on_fold_train_rows_only | passed
CN | tests.test_models_pipeline_woe::test_numeric_predictors_use_the_registered_quantile_binning | passed
CO | tests.test_models_pipeline_woe::test_repeated_quantile_edges_record_fewer_bins_than_requested | passed
CP | tests.test_models_pipeline_woe::test_bin_tables_reproduce_woe_and_iv_from_their_fold_train_counts | passed
CQ | tests.test_models_pipeline_woe::test_top_k_keeps_the_predictors_with_the_highest_information_values | passed
CR | tests.test_models_pipeline_woe::test_equal_information_values_keep_the_configured_order | passed
CS | tests.test_models_pipeline_woe::test_equal_information_values_keep_the_configured_order | passed
CT | tests.test_models_pipeline_woe::test_top_k_all_keeps_every_predictor | passed
CU | tests.test_models_pipeline_woe::test_top_k_outside_its_values_raises | passed
CV | tests.test_models_pipeline_woe::test_top_k_outside_its_values_raises | passed
CW | tests.test_models_pipeline_woe::test_top_k_outside_its_values_raises | passed
CX | tests.test_models_pipeline_woe::test_top_k_outside_its_values_raises | passed
CY | tests.test_models_pipeline_woe::test_output_is_dense_float_with_one_woe_column_per_selected_predictor | passed
CZ | tests.test_models_pipeline_woe::test_sentinel_rows_fill_the_missing_bin_and_add_no_column | passed
DA | tests.test_models_pipeline_woe::test_update_day_predictor_is_binned_without_a_clip | passed
DB | tests.test_models_pipeline_woe::test_preprocessor_refuses_key_label_or_gender_as_a_predictor | passed
DC | tests.test_models_pipeline_woe::test_preprocessor_refuses_key_label_or_gender_as_a_predictor | passed
DD | tests.test_models_pipeline_woe::test_preprocessor_refuses_key_label_or_gender_as_a_predictor | passed
DE | tests.test_models_fold_procedure::test_class_weights_give_positives_a_quarter_of_the_negative_mass | passed
DF | tests.test_models_fold_procedure::test_class_weights_come_from_the_training_labels_only | passed
DG | tests.test_models_fold_procedure::test_partition_without_both_classes_or_with_other_labels_raises | passed
DH | tests.test_models_fold_procedure::test_partition_without_both_classes_or_with_other_labels_raises | passed
DI | tests.test_models_fold_procedure::test_partition_without_both_classes_or_with_other_labels_raises | passed
DJ | tests.test_models_fold_procedure::test_partition_without_both_classes_or_with_other_labels_raises | passed
DK | tests.test_models_fold_procedure::test_partition_without_both_classes_or_with_other_labels_raises | passed
DL | tests.test_models_fold_procedure::test_partition_without_both_classes_or_with_other_labels_raises | passed
DM | tests.test_models_fold_procedure::test_partition_without_both_classes_or_with_other_labels_raises | passed
DN | tests.test_models_fold_procedure::test_partition_without_both_classes_or_with_other_labels_raises | passed
DO | tests.test_models_fold_procedure::test_partition_without_both_classes_or_with_other_labels_raises | passed
DP | tests.test_models_fold_procedure::test_partition_without_both_classes_or_with_other_labels_raises | passed
DQ | tests.test_models_fold_procedure::test_partition_without_both_classes_or_with_other_labels_raises | passed
DR | tests.test_models_fold_procedure::test_partition_without_both_classes_or_with_other_labels_raises | passed
DS | tests.test_models_fold_procedure::test_oversampling_keeps_every_row_and_adds_positives_up_to_one_to_four | passed
DT | tests.test_models_fold_procedure::test_oversampling_adds_nothing_at_the_class_ratio_and_refuses_beyond_it | passed
DU | tests.test_models_fold_procedure::test_undersampling_keeps_every_positive_and_draws_four_negatives_per_positive | passed
DV | tests.test_models_fold_procedure::test_undersampling_keeps_every_negative_when_fewer_than_four_per_positive | passed
DW | tests.test_models_fold_procedure::test_resampling_after_the_inner_split_draws_only_inner_fit_rows | passed
DX | tests.test_models_fold_procedure::test_resampling_after_the_inner_split_draws_only_inner_fit_rows | passed
DY | tests.test_models_fold_procedure::test_resampled_rows_follow_each_mechanism_and_refuse_another | passed
DZ | tests.test_models_fold_procedure::test_weighted_fit_sends_the_weights_to_the_last_pipeline_step_only | passed
EA | tests.test_models_fold_procedure::test_weights_reach_the_fitted_step | passed
EB | tests.test_models_fold_procedure::test_weights_reach_the_fitted_step | passed
EC | tests.test_models_fold_procedure::test_weights_reach_the_fitted_step | passed
ED | tests.test_models_fold_procedure::test_logistic_regression_integer_weights_match_duplicated_rows | passed
EE | tests.test_models_fold_procedure::test_difference_words_use_the_fixed_result_form | passed
EF | tests.test_models_fold_procedure::test_difference_words_use_the_fixed_result_form | passed
EG | tests.test_models_fold_procedure::test_difference_words_use_the_fixed_result_form | passed
EH | tests.test_models_fold_procedure::test_difference_words_use_the_fixed_result_form | passed
EI | tests.test_models_fold_procedure::test_difference_words_use_the_fixed_result_form | passed
EJ | tests.test_models_fold_procedure::test_difference_words_use_the_fixed_result_form | passed
EK | tests.test_models_fold_procedure::test_difference_words_use_the_fixed_result_form | passed
EL | tests.test_models_fold_procedure::test_difference_words_use_the_fixed_result_form | passed
EM | tests.test_models_fold_procedure::test_woe_tables_are_identical_with_and_without_weights | passed
EN | tests.test_models_fold_procedure::test_random_forest_draws_weighted_bootstrap_samples_of_the_registered_size | passed
EO | tests.test_models_fold_procedure::test_logistic_regression_has_the_registered_settings | passed
EP | tests.test_models_fold_procedure::test_registered_logistic_regression_fits_the_l_two_penalty | passed
EQ | tests.test_models_fold_procedure::test_woe_logistic_regression_has_the_baseline_and_the_tuned_settings | passed
ER | tests.test_models_fold_procedure::test_random_forest_has_the_registered_settings | passed
ES | tests.test_models_fold_procedure::test_inner_split_is_one_stratified_tenth_of_the_fold_train | passed
ET | tests.test_models_fold_procedure::test_fit_once_fits_the_whole_fold_train_and_predicts_the_validation_rows | passed
EU | tests.test_models_fold_procedure::test_logistic_regression_and_woe_binning_take_no_random_draws | passed
EV | tests.test_models_fold_procedure::test_random_forest_fits_are_repeatable | passed
EW | tests.test_models_fold_procedure::test_stop_confirmation_accepts_only_a_consistent_stop_record | passed
EX | tests.test_models_fold_procedure::test_stop_confirmation_accepts_only_a_consistent_stop_record | passed
EY | tests.test_models_fold_procedure::test_stop_confirmation_accepts_only_a_consistent_stop_record | passed
EZ | tests.test_models_fold_procedure::test_stop_confirmation_accepts_only_a_consistent_stop_record | passed
FA | tests.test_models_fold_procedure::test_stop_confirmation_accepts_only_a_consistent_stop_record | passed
FB | tests.test_models_fold_procedure::test_stop_confirmation_accepts_only_a_consistent_stop_record | passed
FC | tests.test_models_fold_procedure::test_stop_confirmation_accepts_only_a_consistent_stop_record | passed
FD | tests.test_models_fold_procedure::test_stop_confirmation_accepts_only_a_consistent_stop_record | passed
FE | tests.test_models_fold_procedure::test_stop_confirmation_accepts_only_a_consistent_stop_record | passed
FF | tests.test_models_fold_procedure::test_stop_confirmation_accepts_only_a_consistent_stop_record | passed
FG | tests.test_models_fold_procedure::test_stop_confirmation_accepts_only_a_consistent_stop_record | passed
FH | tests.test_models_fold_procedure::test_stop_confirmation_accepts_only_a_consistent_stop_record | passed
FI | tests.test_models_fold_procedure::test_stop_confirmation_accepts_only_a_consistent_stop_record | passed
FJ | tests.test_models_fold_procedure::test_stop_confirmation_accepts_only_a_consistent_stop_record | passed
FK | tests.test_models_fold_procedure::test_stop_confirmation_accepts_only_a_consistent_stop_record | passed
FL | tests.test_models_fold_procedure::test_stop_confirmation_accepts_only_a_consistent_stop_record | passed
FM | tests.test_models_fold_procedure::test_stop_confirmation_accepts_only_a_consistent_stop_record | passed
FN | tests.test_models_fold_procedure::test_stop_confirmation_accepts_only_a_consistent_stop_record | passed
FO | tests.test_models_fold_procedure::test_refit_with_other_rounds_than_the_confirmed_count_is_rejected | passed
FP | tests.test_models_fold_procedure::test_unconfirmed_scope_names_every_kind_of_run_and_other_inputs_are_refused | passed
FQ | tests.test_models_runner::test_child_environment_is_built_from_the_allow_list_only | passed
FR | tests.test_models_runner::test_each_fold_job_runs_in_its_own_isolated_child | passed
FS | tests.test_models_runner::test_timeout_terminates_the_child_and_halts_the_run | passed
FT | tests.test_models_runner::test_child_error_is_classified_from_its_record | passed
FU | tests.test_models_runner::test_classification_reads_the_exit_status_the_frames_and_the_record_only | passed
FV | tests.test_models_runner::test_classification_reads_the_exit_status_the_frames_and_the_record_only | passed
FW | tests.test_models_runner::test_classification_reads_the_exit_status_the_frames_and_the_record_only | passed
FX | tests.test_models_runner::test_classification_reads_the_exit_status_the_frames_and_the_record_only | passed
FY | tests.test_models_runner::test_classification_reads_the_exit_status_the_frames_and_the_record_only | passed
FZ | tests.test_models_runner::test_classification_reads_the_exit_status_the_frames_and_the_record_only | passed
GA | tests.test_models_runner::test_classification_reads_the_exit_status_the_frames_and_the_record_only | passed
GB | tests.test_models_runner::test_classification_reads_the_exit_status_the_frames_and_the_record_only | passed
GC | tests.test_models_runner::test_classification_reads_the_exit_status_the_frames_and_the_record_only | passed
GD | tests.test_models_runner::test_classification_reads_the_exit_status_the_frames_and_the_record_only | passed
GE | tests.test_models_runner::test_classification_reads_the_exit_status_the_frames_and_the_record_only | passed
GF | tests.test_models_runner::test_classification_reads_the_exit_status_the_frames_and_the_record_only | passed
GG | tests.test_models_runner::test_classification_reads_the_exit_status_the_frames_and_the_record_only | passed
GH | tests.test_models_runner::test_classification_reads_the_exit_status_the_frames_and_the_record_only | passed
GI | tests.test_models_runner::test_classification_reads_the_exit_status_the_frames_and_the_record_only | passed
GJ | tests.test_models_runner::test_classification_reads_the_exit_status_the_frames_and_the_record_only | passed
GK | tests.test_models_runner::test_booster_without_a_confirmed_stop_blocks_its_job_and_halts_the_run | passed
GL | tests.test_models_runner::test_booster_without_a_confirmed_stop_blocks_its_job_and_halts_the_run | passed
GM | tests.test_models_runner::test_predictions_pass_through_the_pipe_and_are_hashed_in_the_parent | passed
GN | tests.test_models_runner::test_timing_run_writes_no_prediction_file_and_no_model_object | passed
GO | tests.test_models_runner::test_rerun_comparison_measures_a_difference_in_memory_only | passed
GP | tests.test_models_runner::test_prediction_hash_follows_the_registered_serialisation | passed
GQ | tests.test_models_runner::test_prediction_hash_blocks_non_finite_values_and_repeated_keys | passed
GR | tests.test_models_runner::test_prediction_hash_blocks_non_finite_values_and_repeated_keys | passed
GS | tests.test_models_runner::test_prediction_hash_blocks_non_finite_values_and_repeated_keys | passed
GT | tests.test_models_runner::test_development_identifier_check_needs_equal_sets_and_the_pinned_split_hash | passed
GU | tests.test_models_runner::test_development_rows_come_from_one_load_development_call_and_pass_their_checks | passed
GV | tests.test_models_runner::test_development_rows_of_another_form_are_refused_before_any_fit | passed
GW | tests.test_models_runner::test_development_rows_of_another_form_are_refused_before_any_fit | passed
GX | tests.test_models_runner::test_development_rows_of_another_form_are_refused_before_any_fit | passed
GY | tests.test_models_runner::test_development_rows_of_another_form_are_refused_before_any_fit | passed
GZ | tests.test_models_runner::test_development_rows_of_another_form_are_refused_before_any_fit | passed
HA | tests.test_models_runner::test_development_rows_of_another_form_are_refused_before_any_fit | passed
HB | tests.test_models_runner::test_development_rows_of_another_form_are_refused_before_any_fit | passed
HC | tests.test_models_runner::test_development_rows_of_another_form_are_refused_before_any_fit | passed
HD | tests.test_models_runner::test_development_rows_of_another_form_are_refused_before_any_fit | passed
HE | tests.test_models_runner::test_development_rows_of_another_form_are_refused_before_any_fit | passed
HF | tests.test_models_runner::test_development_rows_that_fail_the_identifier_check_are_refused | passed
HG | tests.test_models_runner::test_development_rows_that_fail_the_identifier_check_are_refused | passed
HH | tests.test_models_runner::test_split_fold_keeps_the_label_out_of_the_validation_rows | passed
HI | tests.test_models_runner::test_column_guard_runs_on_every_configuration_before_any_child | passed
HJ | tests.test_models_runner::test_column_guard_record_shows_that_the_key_column_is_no_predictor | passed
HK | tests.test_models_runner::test_fitted_step_record_names_the_fold_train_rows_of_every_step | passed
HL | tests.test_models_runner::test_fitted_step_record_names_the_fold_train_rows_of_every_step | passed
HM | tests.test_models_runner::test_fitted_step_record_names_the_fold_train_rows_of_every_step | passed
HN | tests.test_models_runner::test_column_map_holds_the_sentinel_indicator_and_never_the_key_column | passed
HO | tests.test_models_runner::test_column_map_refuses_the_key_column_and_sources_outside_the_configuration | passed
HP | tests.test_models_runner::test_column_map_refuses_the_key_column_and_sources_outside_the_configuration | passed
HQ | tests.test_models_runner::test_column_map_refuses_the_key_column_and_sources_outside_the_configuration | passed
HR | tests.test_models_runner::test_column_map_refuses_the_key_column_and_sources_outside_the_configuration | passed
HS | tests.test_models_runner::test_column_map_refuses_the_key_column_and_sources_outside_the_configuration | passed
HT | tests.test_models_runner::test_column_map_refuses_the_key_column_and_sources_outside_the_configuration | passed
HU | tests.test_models_runner::test_x_run_column_map_has_no_external_source_predictor | passed
HV | tests.test_models_runner::test_woe_tables_have_their_format_and_meet_their_constraints | passed
HW | tests.test_models_runner::test_woe_table_check_refuses_tables_that_break_a_constraint | passed
HX | tests.test_models_runner::test_woe_selection_holds_k_predictors_when_k_is_at_most_the_eligible_count | passed
HY | tests.test_models_runner::test_woe_selection_holds_k_predictors_when_k_is_at_most_the_eligible_count | passed
HZ | tests.test_models_runner::test_woe_selection_holds_k_predictors_when_k_is_at_most_the_eligible_count | passed
IA | tests.test_models_runner::test_woe_selection_constraint_fails_when_k_exceeds_the_eligible_count | passed
IB | tests.test_models_runner::test_fold_artifacts_are_written_only_by_t_and_x_configuration_jobs | passed
IC | tests.test_models_runner::test_fold_job_spec_refuses_what_the_registered_jobs_do_not_allow | passed
ID | tests.test_models_runner::test_fold_job_spec_refuses_what_the_registered_jobs_do_not_allow | passed
IE | tests.test_models_runner::test_fold_job_spec_refuses_what_the_registered_jobs_do_not_allow | passed
IF | tests.test_models_runner::test_fold_job_spec_refuses_what_the_registered_jobs_do_not_allow | passed
IG | tests.test_models_runner::test_fold_job_spec_refuses_what_the_registered_jobs_do_not_allow | passed
IH | tests.test_models_runner::test_fold_job_spec_refuses_what_the_registered_jobs_do_not_allow | passed
II | tests.test_models_runner::test_fold_job_spec_refuses_what_the_registered_jobs_do_not_allow | passed
IJ | tests.test_models_runner::test_fold_job_spec_refuses_what_the_registered_jobs_do_not_allow | passed
IK | tests.test_models_runner::test_fold_job_spec_refuses_what_the_registered_jobs_do_not_allow | passed
IL | tests.test_models_runner::test_fold_job_spec_refuses_what_the_registered_jobs_do_not_allow | passed
IM | tests.test_models_runner::test_fold_job_spec_refuses_what_the_registered_jobs_do_not_allow | passed
IN | tests.test_models_runner::test_new_code_calls_no_data_loader_and_no_seal_function | passed
IO | tests.test_models_runner::test_new_code_calls_no_data_loader_and_no_seal_function | passed
IP | tests.test_models_runner::test_new_code_calls_no_data_loader_and_no_seal_function | passed
IQ | tests.test_models_runner::test_fitting_and_scoring_are_separate_commands | passed
IR | tests.test_models_runner::test_every_child_and_git_command_runs_in_a_cleaned_environment | passed
IS | tests.test_models_runner::test_scorer_reads_the_statuses_and_job_kinds_that_the_runner_writes | passed
IT | tests.test_models_runner::test_canonical_json_sorts_keys_without_spaces_and_ends_with_a_newline | passed
IU | tests.test_models_runner::test_identifiers_hash_ignores_the_order_and_keeps_repeats | passed
IV | tests.test_models_runner::test_run_directories_follow_the_registered_layout | passed
IW | tests.test_models_runner::test_storage_check_names_every_path_a_run_may_not_hold | passed
IX | tests.test_models_runner::test_approval_check_passes_with_s_one_filled_and_a_committed_next_approval | passed
IY | tests.test_models_runner::test_approval_check_blocks_a_missing_ambiguous_revoked_or_stale_approval_and_an_open_s_one | passed
IZ | tests.test_models_runner::test_approval_check_blocks_a_missing_ambiguous_revoked_or_stale_approval_and_an_open_s_one | passed
JA | tests.test_models_runner::test_approval_check_blocks_a_missing_ambiguous_revoked_or_stale_approval_and_an_open_s_one | passed
JB | tests.test_models_runner::test_approval_check_blocks_a_missing_ambiguous_revoked_or_stale_approval_and_an_open_s_one | passed
JC | tests.test_models_runner::test_approval_check_blocks_a_missing_ambiguous_revoked_or_stale_approval_and_an_open_s_one | passed
JD | tests.test_models_runner::test_approval_check_blocks_a_missing_ambiguous_revoked_or_stale_approval_and_an_open_s_one | passed
JE | tests.test_models_runner::test_approval_check_blocks_a_missing_ambiguous_revoked_or_stale_approval_and_an_open_s_one | passed
JF | tests.test_models_runner::test_approval_check_blocks_a_missing_ambiguous_revoked_or_stale_approval_and_an_open_s_one | passed
JG | tests.test_models_runner::test_approval_check_blocks_a_missing_ambiguous_revoked_or_stale_approval_and_an_open_s_one | passed
JH | tests.test_models_runner::test_approval_check_blocks_a_missing_ambiguous_revoked_or_stale_approval_and_an_open_s_one | passed
JI | tests.test_models_runner::test_approval_check_blocks_a_missing_ambiguous_revoked_or_stale_approval_and_an_open_s_one | passed
JJ | tests.test_models_runner::test_approval_check_blocks_an_uncommitted_plan_or_protocol | passed
JK | tests.test_models_runner::test_approval_check_blocks_an_uncommitted_plan_or_protocol | passed
JL | tests.test_models_runner::test_scorer_checks_and_reads_only_the_committed_plan_and_protocol | passed
JM | tests.test_models_runner::test_approval_check_blocks_incomplete_timing_evidence | passed
JN | tests.test_models_runner::test_approval_check_blocks_incomplete_timing_evidence | passed
JO | tests.test_models_runner::test_approval_check_blocks_incomplete_timing_evidence | passed
JP | tests.test_models_runner::test_approval_check_blocks_a_next_approval_that_an_earlier_run_consumed | passed
JQ | tests.test_models_runner::test_run_approval_never_authorises_a_launch_and_cannot_yet_pass | passed
JR | tests.test_models_runner::test_u_hash_comparison_gives_every_job_its_outcome | passed
JS | tests.test_models_runner::test_registered_metrics_are_computed_on_each_fold_and_averaged | passed
JT | tests.test_models_runner::test_investigation_status_uses_the_registered_trigger | passed
JU | tests.test_models_runner::test_scoring_command_scores_an_approved_run_with_the_registered_metrics | passed
JV | tests.test_models_runner::test_scoring_command_refuses_with_exit_status_two_and_writes_no_scores | passed
JW | tests.test_models_runner::test_scoring_command_refuses_with_exit_status_two_and_writes_no_scores | passed
JX | tests.test_models_runner::test_scoring_command_refuses_with_exit_status_two_and_writes_no_scores | passed
JY | tests.test_models_library_checks::test_result_lines_use_the_fixed_forms | passed
JZ | tests.test_models_library_checks::test_library_versions_are_the_pinned_versions | passed
KA | tests.test_models_library_checks::test_optuna_suggestions_follow_the_registered_search_spaces | passed
KB | tests.test_models_library_checks::test_optuna_log_and_integer_suggestions_sample_their_registered_scale | passed
KC | tests.test_models_library_checks::test_optuna_caught_failure_marks_the_trial_failed_and_the_study_continues | passed
KD | tests.test_models_library_checks::test_optuna_exception_outside_catch_stops_the_study | passed
KE | tests.test_models_library_checks::test_optuna_callback_sees_failed_trials_and_its_stop_starts_no_new_trial | passed
KF | tests.test_models_library_checks::test_optuna_time_limit_starts_no_new_trial_and_never_stops_a_running_one | passed
KG | tests.test_models_library_checks::test_random_forest_float_leaf_share_with_bootstrap_and_float_max_samples | passed
KH | tests.test_models_library_checks::test_quantile_binning_with_repeated_quantile_edges_reports_fewer_bins | passed
KI | tests.test_models_library_checks::test_logistic_regression_coefficients_map_to_the_source_predictors | passed
KJ | tests.test_models_library_checks::test_woe_logistic_regression_coefficients_map_to_the_selected_predictors | passed
KK | tests.test_models_library_checks::test_random_forest_impurity_importance_maps_to_the_source_predictors | passed
KL | tests.test_models_s<N>_study::test_result_labels_hold_no_numeric_character | passed
KM | tests.test_models_s<N>_study::test_difference_words_use_the_fixed_result_form | passed
KN | tests.test_models_s<N>_study::test_difference_words_use_the_fixed_result_form | passed
KO | tests.test_models_s<N>_study::test_difference_words_use_the_fixed_result_form | passed
KP | tests.test_models_s<N>_study::test_difference_words_use_the_fixed_result_form | passed
KQ | tests.test_models_s<N>_study::test_difference_words_use_the_fixed_result_form | passed
KR | tests.test_models_s<N>_study::test_difference_words_use_the_fixed_result_form | passed
KS | tests.test_models_s<N>_study::test_difference_words_use_the_fixed_result_form | passed
KT | tests.test_models_s<N>_study::test_difference_words_use_the_fixed_result_form | passed
KU | tests.test_models_s<N>_study::test_difference_words_use_the_fixed_result_form | passed
KV | tests.test_models_s<N>_study::test_memory_band_follows_the_ratio_to_the_estimate | passed
KW | tests.test_models_s<N>_study::test_memory_band_follows_the_ratio_to_the_estimate | passed
KX | tests.test_models_s<N>_study::test_memory_band_follows_the_ratio_to_the_estimate | passed
KY | tests.test_models_s<N>_study::test_memory_band_follows_the_ratio_to_the_estimate | passed
KZ | tests.test_models_s<N>_study::test_memory_band_follows_the_ratio_to_the_estimate | passed
LA | tests.test_models_s<N>_study::test_memory_band_follows_the_ratio_to_the_estimate | passed
LB | tests.test_models_s<N>_study::test_memory_band_follows_the_ratio_to_the_estimate | passed
LC | tests.test_models_s<N>_study::test_memory_band_follows_the_ratio_to_the_estimate | passed
LD | tests.test_models_s<N>_study::test_comparison_lines_use_the_fixed_forms | passed
LE | tests.test_models_s<N>_study::test_fold_train_holds_a_category_that_only_the_changed_minimum_makes_rare | passed
LF | tests.test_models_s<N>_study::test_logistic_regression_determinism_study | passed
LG | tests.test_models_s<N>_study::test_woe_logistic_regression_determinism_study | passed
LH | tests.test_models_s<N>_study::test_random_forest_determinism_study | failed
LI | tests.test_code_hygiene::test_source_code_has_no_project_narrative | passed
LJ | tests.test_code_hygiene::test_detects_project_narrative | passed
LK | tests.test_code_hygiene::test_detects_project_narrative | passed
LL | tests.test_code_hygiene::test_detects_project_narrative | passed
LM | tests.test_code_hygiene::test_detects_project_narrative | passed
LN | tests.test_code_hygiene::test_detects_project_narrative | passed
LO | tests.test_code_hygiene::test_detects_project_narrative | passed
LP | tests.test_code_hygiene::test_detects_project_narrative | passed
LQ | tests.test_code_hygiene::test_detects_project_narrative | passed
LR | tests.test_code_hygiene::test_allows_technical_and_runtime_text | passed
LS | tests.test_code_hygiene::test_allows_technical_and_runtime_text | passed
LT | tests.test_code_hygiene::test_allows_technical_and_runtime_text | passed
LU | tests.test_code_hygiene::test_allows_technical_and_runtime_text | passed
LV | tests.test_code_hygiene::test_allows_technical_and_runtime_text | passed
LW | tests.test_code_hygiene::test_allows_technical_and_runtime_text | passed
LX | tests.test_code_hygiene::test_allows_technical_and_runtime_text | passed
LY | tests.test_code_hygiene::test_allows_technical_and_runtime_text | passed
LZ | tests.test_code_hygiene::test_allows_technical_and_runtime_text | passed
MA | tests.test_code_hygiene::test_allows_technical_and_runtime_text | passed
MB | tests.test_code_hygiene::test_allows_technical_and_runtime_text | passed
MC | tests.test_code_hygiene::test_allows_technical_and_runtime_text | passed
total: passed LZ, failed C, error none, skipped none
table tool exit: zero
table tool stderr: empty
result file: determinism-study-random-forest
random forest, library defaults, check one, twice in one process: pass
random forest, library defaults, check one, twice in one process: identical
random forest, library defaults, check one, twice in one process: above the limit: no
random forest, library defaults, check two, two processes with eight threads: pass
random forest, library defaults, check two, two processes with eight threads: identical
random forest, library defaults, check two, two processes with eight threads: above the limit: no
random forest, library defaults, check two, two processes with eight threads, first process, as the child reports it: peak memory band: G
random forest, library defaults, check two, two processes with eight threads, first process, as the parent sees it: peak memory band: G
random forest, library defaults, check two, two processes with eight threads, second process, as the child reports it: peak memory band: G
random forest, library defaults, check two, two processes with eight threads, second process, as the parent sees it: peak memory band: G
random forest, library defaults, check three, one thread against eight threads: pass
random forest, library defaults, check three, one thread against eight threads: identical
random forest, library defaults, check three, one thread against eight threads: above the limit: no
random forest, library defaults, check four a, the validation rows in another order at prediction: pass
random forest, library defaults, check four a, the validation rows in another order at prediction: identical
random forest, library defaults, check four a, the validation rows in another order at prediction: above the limit: no
random forest, library defaults, check four b, the fold-train rows in another order: pass
random forest, library defaults, check four b, the fold-train rows in another order: largest difference exponent: zero
random forest, library defaults, check four b, the fold-train rows in another order: above the limit: yes
random forest, library defaults, check five, only the estimator seed changed: pass
random forest, library defaults, check five, only the estimator seed changed: largest difference exponent: minus one
random forest, library defaults, check five, only the estimator seed changed: above the limit: yes
random forest, library defaults, check five, the same rows reach every fitted step: pass
random forest, library defaults, check six, the preprocessing changed: pass
random forest, library defaults, check six, the preprocessing changed: largest difference exponent: zero
random forest, library defaults, check six, the preprocessing changed: above the limit: yes
random forest, float leaf share and float row share, check one, twice in one process: fail
random forest, float leaf share and float row share, check one, twice in one process: largest difference exponent: minus fifteen
random forest, float leaf share and float row share, check one, twice in one process: above the limit: no
random forest, float leaf share and float row share, check two, two processes with eight threads: fail
random forest, float leaf share and float row share, check two, two processes with eight threads: largest difference exponent: minus fifteen
random forest, float leaf share and float row share, check two, two processes with eight threads: above the limit: no
random forest, float leaf share and float row share, check two, two processes with eight threads, first process, as the child reports it: peak memory band: G
random forest, float leaf share and float row share, check two, two processes with eight threads, first process, as the parent sees it: peak memory band: G
random forest, float leaf share and float row share, check two, two processes with eight threads, second process, as the child reports it: peak memory band: G
random forest, float leaf share and float row share, check two, two processes with eight threads, second process, as the parent sees it: peak memory band: G
random forest, float leaf share and float row share, check three, one thread against eight threads: pass
random forest, float leaf share and float row share, check three, one thread against eight threads: largest difference exponent: minus fifteen
random forest, float leaf share and float row share, check three, one thread against eight threads: above the limit: no
random forest, float leaf share and float row share, check four a, the validation rows in another order at prediction: pass
random forest, float leaf share and float row share, check four a, the validation rows in another order at prediction: identical
random forest, float leaf share and float row share, check four a, the validation rows in another order at prediction: above the limit: no
random forest, float leaf share and float row share, check four b, the fold-train rows in another order: pass
random forest, float leaf share and float row share, check four b, the fold-train rows in another order: largest difference exponent: minus one
random forest, float leaf share and float row share, check four b, the fold-train rows in another order: above the limit: yes
random forest, float leaf share and float row share, check five, only the estimator seed changed: pass
random forest, float leaf share and float row share, check five, only the estimator seed changed: largest difference exponent: minus one
random forest, float leaf share and float row share, check five, only the estimator seed changed: above the limit: yes
random forest, float leaf share and float row share, check five, the same rows reach every fitted step: pass
random forest, float leaf share and float row share, check six, the preprocessing changed: pass
random forest, float leaf share and float row share, check six, the preprocessing changed: largest difference exponent: zero
random forest, float leaf share and float row share, check six, the preprocessing changed: above the limit: yes
mask tool exit: zero
mask tool stderr: empty
tree: files 59, directories 9, symlinks 0, other 0
tree names: as the archive
tree check exit: zero
tree check stderr: empty
```

Run 2, output as printed:

```text
script pins: as accepted
pytest exit: zero
position | test | outcome
A | tests.test_models_import_origin::test_src_package_is_imported_from_the_tree_of_this_run | passed
B | tests.test_models_pipeline_onehot::test_xgboost_receives_no_categorical_feature | passed
C | tests.test_models_fold_procedure::test_xgboost_weights_reach_the_fitted_step | passed
D | tests.test_models_fold_procedure::test_xgboost_integer_weights_against_duplicated_rows_is_recorded | passed
E | tests.test_models_fold_procedure::test_xgboost_has_the_registered_settings | passed
F | tests.test_models_fold_procedure::test_xgboost_early_stop_is_confirmed_and_the_refit_uses_its_rounds | passed
G | tests.test_models_fold_procedure::test_xgboost_inner_split_keeps_the_validation_fold_out_of_every_fit | passed
H | tests.test_models_fold_procedure::test_xgboost_refit_uses_the_whole_fold_train_by_the_weighting_rule | passed
I | tests.test_models_fold_procedure::test_xgboost_refit_uses_the_whole_fold_train_by_the_weighting_rule | passed
J | tests.test_models_fold_procedure::test_xgboost_refit_uses_the_whole_fold_train_by_the_weighting_rule | passed
K | tests.test_models_fold_procedure::test_xgboost_refit_uses_the_whole_fold_train_by_the_weighting_rule | passed
L | tests.test_models_fold_procedure::test_xgboost_without_a_stop_reaches_n_max_and_is_not_refit | passed
M | tests.test_models_fold_procedure::test_xgboost_stop_on_the_last_round_is_confirmed | passed
N | tests.test_models_fold_procedure::test_xgboost_stopping_score_never_leaves_the_fold_procedure | passed
O | tests.test_models_fold_procedure::test_xgboost_stop_follows_the_auc_curve_alone | passed
P | tests.test_models_fold_procedure::test_xgboost_fold_procedure_is_repeatable | passed
Q | tests.test_models_library_checks::test_xgboost_total_gain_maps_to_the_source_predictors | passed
R | tests.test_models_s<N>_study::test_xgboost_determinism_study | passed
total: passed R, failed none, error none, skipped none
table tool exit: zero
table tool stderr: empty
tree: files 59, directories 9, symlinks 0, other 0
tree names: as the archive
tree check exit: zero
tree check stderr: empty
```

Run 3, output as printed:

```text
script pins: as accepted
pytest exit: one
position | test | outcome
A | tests.test_models_import_origin::test_src_package_is_imported_from_the_tree_of_this_run | passed
B | tests.test_models_pipeline_onehot::test_lightgbm_receives_no_categorical_feature | passed
C | tests.test_models_fold_procedure::test_lightgbm_weights_reach_the_fitted_step | passed
D | tests.test_models_fold_procedure::test_lightgbm_integer_weights_against_duplicated_rows_is_recorded | passed
E | tests.test_models_fold_procedure::test_lightgbm_has_the_registered_settings | passed
F | tests.test_models_fold_procedure::test_lightgbm_leaf_share_is_converted_for_each_fit | passed
G | tests.test_models_fold_procedure::test_lightgbm_early_stop_is_confirmed_and_the_refit_uses_its_rounds | passed
H | tests.test_models_fold_procedure::test_lightgbm_inner_split_keeps_the_validation_fold_out_of_every_fit | passed
I | tests.test_models_fold_procedure::test_lightgbm_refit_uses_the_whole_fold_train_by_the_weighting_rule | passed
J | tests.test_models_fold_procedure::test_lightgbm_refit_uses_the_whole_fold_train_by_the_weighting_rule | passed
K | tests.test_models_fold_procedure::test_lightgbm_refit_uses_the_whole_fold_train_by_the_weighting_rule | passed
L | tests.test_models_fold_procedure::test_lightgbm_refit_uses_the_whole_fold_train_by_the_weighting_rule | passed
M | tests.test_models_fold_procedure::test_lightgbm_without_a_stop_reaches_n_max_and_is_not_refit | passed
N | tests.test_models_fold_procedure::test_lightgbm_stop_on_the_last_round_is_not_confirmed | passed
O | tests.test_models_fold_procedure::test_lightgbm_stopping_score_never_leaves_the_fold_procedure | passed
P | tests.test_models_fold_procedure::test_lightgbm_stop_follows_the_auc_curve_alone | passed
Q | tests.test_models_fold_procedure::test_lightgbm_with_auc_only_as_an_evaluation_metric_is_rejected | passed
R | tests.test_models_fold_procedure::test_lightgbm_fold_procedure_is_repeatable | passed
S | tests.test_models_library_checks::test_lightgbm_leaf_minimum_counts_the_bagged_rows_of_each_tree | failed
T | tests.test_models_library_checks::test_lightgbm_seed_and_the_bin_construction_sample | failed
U | tests.test_models_library_checks::test_lightgbm_gain_maps_to_the_source_predictors | passed
V | tests.test_models_s<N>_study::test_lightgbm_determinism_study | passed
W | tests.test_models_s<N>_study::test_lightgbm_seed_with_more_fold_train_rows_than_the_bin_construction_sample | failed
total: passed T, failed C, error none, skipped none
table tool exit: zero
table tool stderr: empty
result file: library-check-lightgbm-leaf-minimum
lightgbm, min_child_samples under bagging with subsample_freq: fail
lightgbm, bagging draws a part of the fit rows for each tree: as registered: yes
lightgbm, every leaf holds at least the leaf minimum of the rows bagged for its tree: as registered: no
lightgbm, with class weights every leaf still holds at least the leaf minimum of rows: as registered: no
lightgbm, with every row weighted alike the leaf minimum still counts rows and the trees are unchanged: as registered: no
mask tool exit: zero
mask tool stderr: empty
result file: library-check-lightgbm-bin-sample-seed
lightgbm, the seed and the bin construction sample: fail
lightgbm, the same seed twice gives identical predictions: as registered: yes
lightgbm, with both shares at one and every row in the bin construction sample, a changed seed leaves the predictions unchanged: as registered: yes
lightgbm, with both shares at one and more rows than the bin construction sample, a changed seed leaves the predictions unchanged: as registered: no
mask tool exit: zero
mask tool stderr: empty
result file: determinism-study-lightgbm-bin-construction-sample
lightgbm, library defaults, both shares at one, more fold-train rows than the bin construction sample, check one, twice in one process: pass
lightgbm, library defaults, both shares at one, more fold-train rows than the bin construction sample, check one, twice in one process: identical
lightgbm, library defaults, both shares at one, more fold-train rows than the bin construction sample, check one, twice in one process: above the limit: no
lightgbm, library defaults, both shares at one, more fold-train rows than the bin construction sample, check five, only the estimator seed changed: fail
lightgbm, library defaults, both shares at one, more fold-train rows than the bin construction sample, check five, only the estimator seed changed: largest difference exponent: minus one
lightgbm, library defaults, both shares at one, more fold-train rows than the bin construction sample, check five, only the estimator seed changed: above the limit: yes
lightgbm, library defaults, both shares at one, more fold-train rows than the bin construction sample, check five, the same rows reach every fitted step: pass
mask tool exit: zero
mask tool stderr: empty
tree: files 59, directories 9, symlinks 0, other 0
tree names: as the archive
tree check exit: zero
tree check stderr: empty
```

Run 4, output as printed:

```text
script pins: as accepted
pytest exit: zero
position | test | outcome
A | tests.test_models_import_origin::test_src_package_is_imported_from_the_tree_of_this_run | passed
B | tests.test_models_runner::test_booster_fitted_steps_record_the_inner_fit_and_the_refit_rows | passed
C | tests.test_models_runner::test_booster_fitted_steps_record_the_inner_fit_and_the_refit_rows | passed
D | tests.test_models_runner::test_no_early_stopping_score_reaches_outputs_logs_or_artifacts | passed
E | tests.test_models_runner::test_no_early_stopping_score_reaches_outputs_logs_or_artifacts | passed
total: passed E, failed none, error none, skipped none
table tool exit: zero
table tool stderr: empty
tree: files 59, directories 9, symlinks 0, other 0
tree names: as the archive
tree check exit: zero
tree check stderr: empty
```

## 4. Against the predictions (proof §8 and §9)

| Run | Predicted | Result |
|---|---|---|
| 1 | 341 rows; pytest exit one; BJ, BK and LH `failed`, every other row `passed`; `total: passed LZ, failed C, error none, skipped none` | as predicted |
| 2 | 18 rows; pytest exit zero; every row `passed`; `total: passed R, failed none, error none, skipped none` | as predicted |
| 3 | 23 rows; pytest exit one; S, T and W `failed`, every other row `passed`; `total: passed T, failed C, error none, skipped none` | as predicted |
| 4 | 5 rows; pytest exit zero; every row `passed`; `total: passed E, failed none, error none, skipped none` | as predicted |

- In every run: `script pins: as accepted`; the import-origin row first and `passed`; `table tool exit: zero` and
  `table tool stderr: empty`; in runs 1 and 3 every result file with `mask tool exit: zero` and `mask tool stderr:
  empty`; `tree: files 59, directories 9, symlinks 0, other 0`, `tree names: as the archive`, `tree check exit: zero`
  and `tree check stderr: empty`.
- **Cause lines, no difference from the records:** run 1, the setting `random forest, float leaf share and float row
  share` reads `fail` in check one and in check two, `largest difference exponent: minus fifteen`, `above the limit:
  no`; every other check line `pass`; every peak memory band `G`. Run 3: the nine lines of the two library-check files
  as `pha5-record-draft-04.md` §2 records them; the determinism file: check one `pass` and `identical`, check five
  `fail`, `largest difference exponent: minus one`, `above the limit: yes`, the fitted-step line `pass`. Rows BJ and BK
  write no result file; their cause stays as recorded under OD32-19.
- **Against M9:** the four outputs compared line by line with those of
  `pha7-record-draft-05.md` (SHA-256 `a220dff5127ea201ca89febf149feaa1eb3070350818529ce8b88ee23b39d7c9`) §3 by
  `compare_m13_with_m9.py` (SHA-256 `0cdf55cc08b2c7b6ba94015d3081d29d026ccf37e94c25866186f6bcc7e77bb5`),
  which checks the SHA-256 of that record first: run 1 `lines 406 against 406`, run 2 `lines 28 against 28`, run 3
  `lines 58 against 58`, run 4 `lines 15 against 15`, each `differing lines 0`; `all four runs: same as M9`; exit zero.
- **The predicted result is itself a stop** (§9 of the proof): the work stopped after run 4; nothing was fixed or rerun.
- **Stop under TS-2 (02:40 +07):** before the comparison the implementer stated 27 lines for run 2; the output has 28
  (1 + 1 + 1 + 18 + 1 + 2 + 4), as M9's run 2 has. A miscount of the implementer; the work stopped and was reported
  before anything else; nothing was rerun (P9-D4).

## 5. M13, as recorded (P9-M13 (a), the Owner, 02:44 +07)

- **The comparison part:** `src: same`, `tests: same` (record draft 01, §4).
- **The command as executed:** the four blocks of §3; the exit words: run 1 `one`, run 2 `zero`, run 3 `one`, run 4
  `zero`; the results tables with their total lines (§3).
- **Result: M13 FAIL on a failing test** (contract §D), the true result, as predicted: exactly the six tests already
  known to fail failed, run 1 rows BJ, BK and LH and run 3 rows S, T and W, line for line as M9. Every other test run in
  the copy passed: 338 rows in run 1, 18 in run 2, 20 in run 3 and 5 in run 4, the import-origin test once in each
  run.
- **Not run in the copy (U-3), never counted as PASS,** one line per file, as in the record of M9 (S32p-10):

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

- No contract amendment. AG-4 is the Owner's, with the exceptions of M2, M7, M9 and M13 (P9-A3 (a), P9-M13 (a)).

## 6. The Owner's answers of 02:44 +07

- **The advisory check, as the Owner states it:** the failed rows, the total lines and the pytest exit words of the
  four tables pasted equal, line for line, to `pha7-record-draft-05.md`: run 1 `one`, BJ, BK and LH failed, `passed
  LZ, failed C`; run 2 `zero`, `passed R`; run 3 `one`, S, T and W failed, `passed T, failed C`; run 4 `zero`, `passed
  E`.
- **P9-D4 (a):** a process deviation with no effect (a miscount of the implementer, the stop under TS-2 correct, nothing
  rerun).
- **P9-M13 (a):** the reading of §5.
- **P9-O7 (a):** recorded.

## 7. The closure package (turn of 02:44 +07)

Drafts only, all new in `step32-execution/`, written after this record and the sheet draft 08; their SHA-256 values are
in the turn's report:

- `execution-contract-step-3-2-closure-rows-draft-01.md` and its diff from the contract on `main`: the rows OD32-46
  to OD32-50 appended after OD32-45, no other line changed;
- `execution-contract-step-3-2-closure-status-draft-01.md` and its diff from the rows candidate, and
  `execution-plan-step-3-2-closure-status-draft-01.md` and its diff from the plan on `main`: the closure status lines;
- `journal-entry-step32-closure-draft-01.md`: the closure entry, to be appended to the journal on `main`;
- `step32-closure-package-draft-01.md`: the status lines, the copies for the Owner to delete, the deletion of the
  outputs of the `rtk` hook (U-9), the seal checks at closure (M10, last part) and the closure command sets.

## 8. Sources read in the turns of 02:33 and 02:44 +07

- The session's copy of the contract on `main` (SHA-256 `745624059a22c72e3dc0e4efc4a08d07b654504da4dc7cbb486e2701db7ce4f1`):
  §F.1, §G and §U; the rows OD32-25, OD32-31, OD32-32, OD32-38 and OD32-39 whole; the first 300 characters of the
  rows OD32-18 to OD32-39, written to a file of the temporary folder by a script; lines found by `grep -n -o` (the
  journal path, the Pha 0 file names and the record's SHA-256, the lines naming S-1 to S-3, the labels of AG-3).
- The session's copy of the PHASE 3 plan (line 584, for the journal path, by `grep -n -o`).
- The journal on `main` (L-2), by `git show main:plans/260925-roadmap-phase-0-10/nhat-ky-thuc-thi.md` to the temporary
  folder (SHA-256 `f72886a278b2ae1f7a343b9433f1b8e4a65165b77a9246fdaad4558ec4139ae7`, 4132 lines): its headings, the
  STEP 3.1 closure entry and the entry after it (lines 2896 to 3032), and its last entry (lines 4107 to 4132).
- In `step32-execution/`, each with its SHA-256 checked first: `decision-sheet-2026-10-29-draft-04.md` and
  `decision-sheet-2026-10-29-draft-05.md` whole; lines 70 to 109 of `decision-sheet-2026-10-29-draft-03.md`;
  `commit-sets-ag3-main-and-merge-draft-01.md` whole; the lines naming S-1 to S-3 in
  `decision-sheet-2026-10-26-draft-02.md` to `-04.md` and `pha0-preflight-record-draft-04.md`; the labels `AG3-D` and
  `AG3-O` in the sheets of 2026-10-29 drafts 03 to 06 and the AG-3 records 01 to 03; lines 234 to 365 of the proof.
- The names in the copy root `/Users/tranhien/credit09-test-copies/` (`ls -1`, the root only).
- Not read: the STEP 3.1 contract (outside §F.1; its §G.1 holds the commands of S-1 to S-3), any file under `src/` or
  `tests/`, any file in a copy, any data, the files of the never-read list, the sheets of 2026-10-27 drafts 35 and 36,
  transcripts and shell history.

## 9. Files made

- In `step32-execution/`: this record; `decision-sheet-2026-10-29-draft-08.md`, written after it; the files of §7.
- In copy 13, by the runs, all outside `tree/`: `pytest-tmp/` (the reports, the result files, the children's work
  directories), `table-stderr-1.txt` to `-4.txt`, `mask-stderr-1-1.txt`, `mask-stderr-3-1.txt` to `-3.txt` and
  `tree-check-stderr-1.txt` to `-4.txt`; the tree checks show the tree unchanged.
- In the session's temporary folder: `compare_m13_with_m9.py`, `row_prefixes_p9.py`, `build_from_template_p9.py` and
  the templates it fills; in `p9-inputs/` the journal copy, its heading list, the search outputs and the list of the
  copy-root names; the outputs of the four runs in the session's task folder.

## 10. Deviations and observations

- **P9-D4** (the Owner, 02:44 +07: a process deviation with no effect): §4.
- **P9-D5** (for the Owner's classification): in the turn of 02:44 +07, a `wc -l` on two files of the session's
  temporary folder, wrapped in `/bin/bash -c` with its exit status printed, was sent without its expected exit stated
  first; exit zero.
- **P9-O7** (the Owner, 02:44 +07: recorded): the `rtk` check at the start of the turns of 02:33 and 02:44 +07, not
  asked by the messages.
- **P9-O8:** the commands of S-1 to S-3 are in §G.1 of the STEP 3.1 contract (lines 548 to 574, as
  `decision-sheet-2026-10-26-draft-02.md` O-3 cites them), which §F.1 does not list; the Pha 0 records hold only the
  results. The package gives the seal checks by reference to those lines, with the expected results of Pha 0 (AG4-Q2).

## 11. State left

- Repository: `main` at `9a263c27e0aa79809552fef2d2907a3f4141dbd8`, the working tree on `main`; the branch
  `step-3-2-models` at `6b722550fe2c06c54ab0a8dc252d868db9884949`; nothing changed by the implementer.
- M13 recorded FAIL with its six exceptions (P9-M13 (a)). The closure package drafted, not run. Next: the Owner's seal
  checks at closure and the answers to part B of the sheet draft 08 (AG-4); then the closure command sets, run by the
  Owner.
