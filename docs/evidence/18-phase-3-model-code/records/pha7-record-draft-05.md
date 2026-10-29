# STEP 3.2 — Pha 7 record (draft 05: the runs of P7-M10 and P7-R)

**Status:** written by the implementer on 2026-10-28 at 19:52 +07 (`date` before the write: 19:51:44), in the session
"STEP 3.2 Pha 7 — Full suite and evidence", under the Owner's message headed "Owner, 19:38 NGÀY 28/10/2026" (P7-CC
(b); the confirmed record of `decision-sheet-2026-10-28-draft-09.md` A.2; the acceptance lines of P7-M10 draft 03 and
of P7-R draft 02). Draft 04 (`pha7-record-draft-04.md`, SHA-256
`9affd5691f036eb823679241e2da2d19a288eef0fc24a7c29b6d192ec6b719b1`) and the drafts before it are kept as written. The
runs ran in copy 12 only; nothing was written in the repository; nothing was fixed or rerun. This record decides
nothing.

## 1. P7-CC (b) and the backup of the nine files

- **Known match:** the scan of 19:30 +07 counted two characters of the categories Cc and Cf in each of
  `pha7-proof-tests-copy12-draft-02-from-draft-01.diff` and `pha7-proof-m10-access-scan-draft-03-from-draft-02.diff`:
  the two TAB characters (U+0009) of lines 1 and 2, the field separator of the `---` and `+++` header lines of
  `diff -u`; they hide no content (the Owner, 19:38 +07, as SC-P6-1 (a)). From that message, every diff is made with
  `diff -u --label <old name> --label <new name>`, which writes no TAB.
- The nine files were unchanged since that scan; each copy was compared with its source by `cmp` in the backup block.
- **Backup under B-1** (`main` of `/Users/tranhien/CREDIT09-local-backup`): in one block, the branch `main`, the local
  HEAD `797a802963d2184447e2e20ae96fcca087ad28ce` equal to the remote, nothing staged or changed, the manifest name
  unused and the nine targets absent were checked before the copy; each file copied with `cp -n` and equal to its
  source; manifest `MANIFEST-drafts-2026-10-28-step32-07.sha256` (nine lines, self-check nine `OK`); exactly ten paths
  staged, each of mode `100644`; commit `fd889f134f867b8dc39a91cc34f6678c93e4c7e4` ("Back up the STEP 3.2 Pha 7 review
  and revised proof drafts of 2026-10-28", parent `797a802`, author Selina-th4), pushed, the remote `main` equal to it;
  the repository `PRIVATE`; a fresh clone in the session's scratchpad gave nine `OK`; the clone `verify-clone-p7-04`
  deleted with one `rm -r` run on its own, then `test ! -e` exit zero. The nine files: `pha7_copy_tree_check_r2.py`,
  `pha7-proof-tests-copy12-draft-02.md`, `pha7-proof-tests-copy12-draft-02-from-draft-01.diff`,
  `pha7_m10_access_scan_r2.py`, `pha7-proof-m10-access-scan-draft-03.md`,
  `pha7-proof-m10-access-scan-draft-03-from-draft-02.diff`, `pha7-record-draft-04.md`,
  `decision-sheet-2026-10-28-draft-09.md` and `s32p-review-report-draft-01.md`.

## 2. P7-M10, the run

- **Accepted** (the Owner, 19:38 +07): `pha7-proof-m10-access-scan-draft-03.md`, SHA-256
  `950434dd95594bdd5365a640f1a1d32a883fe4b13f158dd49f288e04591db8b5`, with `pha7_m10_access_scan_r2.py`
  `d77c4a5e84ea2771660ac2ff429094e58c8e9d312dff748fcb5564fa7e9817e2`, `mask_numeric_r7.py`
  `7999162b73f501d2f46ca97479fd8ab3706a40486628b4cc6f5abee7f619ef6b` and `pha7_copy_tree_check_r2.py`
  `080bd40e8a7e1600aefc56e5e985acc46277cba9284609f0eeba6243a725355b`; the block of §6, once.
- The block was given to `/bin/bash` as a quoted here-document, its text copied from lines 93 to 111 of the accepted
  draft, once, after the backup of §1, in the foreground.
- **Output as printed:**

```text
script pins: as accepted
driver exit: zero
access_scan: violations in the new files: none
mask tool exit: zero
mask tool stderr: empty
tree: files 59, directories 9, symlinks 0, other 0
tree names: as the archive
tree check exit: zero
tree check stderr: empty
```

- Against §7: every line as expected. **M10, second part: PASS**: `access_scan` reports no violation in the fifteen new
  files of the branch; the prediction `[I]` of the proof held.

## 3. P7-R, the four runs

- **Accepted** (the Owner, 19:38 +07): `pha7-proof-tests-copy12-draft-02.md`, SHA-256
  `e64cdd95da680d9a0d484714ff50647339661c92086a80ddaf144d4b323f35f5`, with `test_results_table_r7.py`
  `9a7b7361bbcea2577b46846d920f5b0b4bedd21eaa1735a936dedc3928aa6eeb`, `mask_numeric_r7.py`
  `7999162b73f501d2f46ca97479fd8ab3706a40486628b4cc6f5abee7f619ef6b` and `pha7_copy_tree_check_r2.py`
  `080bd40e8a7e1600aefc56e5e985acc46277cba9284609f0eeba6243a725355b`; the four blocks of §7, in order, each once.
- Each block was given to `/bin/bash` as a quoted here-document, its text copied from lines 232 to 263, 269 to 291, 297
  to 328 and 334 to 356 of the accepted draft; each was started in the background of the session and its output read
  when it ended; each run started only after the output of the one before was read and found as predicted. The console
  output of pytest was discarded; the report was never opened directly; the result files were shown only through the
  mask tool; no standard-error file was shown.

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

## 4. Against the predictions (P7-R §8 and §9)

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
- **Cause lines, no difference from the records:** run 1, `determinism-study-random-forest`: the setting `random forest,
  float leaf share and float row share` reads `fail` in check one and in check two, `largest difference exponent: minus
  fifteen`, `above the limit: no`; every other check line `pass`; every peak memory band `G`. Run 3: the nine lines of
  `library-check-lightgbm-leaf-minimum` and `library-check-lightgbm-bin-sample-seed` as `pha5-record-draft-04.md` §2
  recorded them; `determinism-study-lightgbm-bin-construction-sample`: check one `pass` and `identical`, check five
  `fail`, `largest difference exponent: minus one`, `above the limit: yes`, the fitted-step line `pass`. Rows BJ and BK
  write no result file; their cause stays as recorded under OD32-19.
- The hygiene test: 21 cases, rows LI to MC of run 1, each `passed`.
- **The predicted result is itself a stop** (P7-1 (a); §Q, "a failing test"): the work stopped after run 4 and is
  reported; nothing was fixed or rerun.

## 5. M9, as recorded (P7-2 (d))

- **The command as executed:** the four blocks of §3; the exit words: run 1 `one`, run 2 `zero`, run 3 `one`, run 4
  `zero`; the results tables with their total lines (§3).
- **Result: M9 FAIL on a failing test** (contract §D), the true result: exactly the six tests already known to fail
  failed, as P7-1 (a) predicts: run 1 rows BJ and BK (P1-R run 1 rows BJ and BK), run 1 row LH (P6-R run 1 row X), run
  3 rows S and T (P5-R2 run 3 rows B and C), run 3 row W (P6-R run 3 row C). Every other test run in the copy passed:
  338 rows in run 1, 18 in run 2, 20 in run 3 and 5 in run 4, the import-origin test once in each run.
- **Not run in the copy (U-3), never counted as PASS,** one line per file through the inner mask (P7-R §2, S32p-10):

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

- No contract amendment (P7-2 (d)). The gate of Pha 7 is the Owner's, with these exceptions stated.

## 6. Files, deviations and state

- Files made: this record; `decision-sheet-2026-10-28-draft-10.md`, written after it. In copy 12 the runs wrote only
  outside `$C/tree`: `pytest-tmp/` (the reports, the result files, the children's work directories), `m10-access-scan.txt`
  and the standard-error files of the tools and the tree check; the tree checks show the tree unchanged. In the
  session's scratchpad: `u3-lines-p7.txt` and its masked copy, and the script that wrote this record.
- Deviations: none. Every command that measured an exit status ran under `/bin/bash`, with its expected status stated
  first and no pipe character.
- State: the repository unchanged, branch `step-3-2-models` at `f4b35a1abe6ffcba513131cd07ab554a74cd0341`, `main` at
  `abcec98…`. Next: the Owner's gate of Pha 7; evidence 18 and `docs/18` are not written in this turn.
