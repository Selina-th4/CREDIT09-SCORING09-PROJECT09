# STEP 3.2 — Pha 4 record (draft 06: the two runs of proof P4-R3 on copy 08; M6)

**Status:** written by the implementer on 2026-10-27 at 18:48 +07 (`date` before the write: 18:48:25), in the session
"Step 3.2 Pha 4", under the Owner's message headed "Owner, 18:46 NGÀY 27/10/2026" (acceptance of proof P4-R3, SHA-256
`42866f63627d550dd1f27cdde4007e3e3a6a2b079b1b351fa69bb9c5836f83f9`, computed by the Owner, equal to the file, checked by
the implementer at about 18:46 +07; no new question; Q-3b no, Q-3c no, Q-4 yes kept). Drafts 01 to 05 stand; the
results of P4-R2 at `eb04b8d` (draft 03) stay recorded. The Pha 4 gate line (G-P4) is the Owner's.

## 1. The runs, each exactly as written in the proof

Copy 08 (`/Users/tranhien/credit09-test-copies/08-5c4db9df3e0c`) of commit `5c4db9df3e0c44b66063609ec0b637d2691ed652`,
under protocol version 6. Each block was given to `/bin/bash` as a quoted here-document, its text that of the proof §7,
started in the background of the implementer's session and read when it ended. Each run was run once.

| Run | Started (about) | pytest exit | Table tool | Rows | Total line | Tree |
|---|---|---|---|---|---|---|
| 1 | 18:47 +07 | zero | exit zero, standard error empty | 113 | `total: passed DI, failed none, error none, skipped none` | 57 files, 9 directories, no symlink; names as the archive |
| 2 | 18:48 +07 | zero | exit zero, standard error empty | 5 | `total: passed E, failed none, error none, skipped none` | as run 1 |

- Run 1: every row passed, the import-origin row A first; row C (`test_each_fold_job_runs_in_its_own_isolated_child`),
  failed at `eb04b8d`, passed; the three LD-1 functions (rows AF to AR) passed.
- Run 2: every row passed.
- Each result is the expected one of the proof §8. No table tool exit other than zero, so OD32-12 was not triggered. No
  test, code or expectation was changed, and nothing was rerun.

`C` = `/Users/tranhien/credit09-test-copies/08-5c4db9df3e0c`. The runs wrote only `$C/pytest-tmp/` (now holding the
report of run 2, never opened; pytest cleared the files of run 1 at the start of run 2) and `$C/table-stderr-1.txt` and
`-2.txt`, each tested empty and never shown. No git, `cat` or `grep` command ran in the copy.

## 2. The tables as printed

Run 1:

```text
pytest exit: zero
position | test | outcome
A | tests.test_models_import_origin::test_src_package_is_imported_from_the_tree_of_this_run | passed
B | tests.test_models_runner::test_child_environment_is_built_from_the_allow_list_only | passed
C | tests.test_models_runner::test_each_fold_job_runs_in_its_own_isolated_child | passed
D | tests.test_models_runner::test_timeout_terminates_the_child_and_halts_the_run | passed
E | tests.test_models_runner::test_child_error_is_classified_from_its_record | passed
F | tests.test_models_runner::test_classification_reads_the_exit_status_the_frames_and_the_record_only | passed
G | tests.test_models_runner::test_classification_reads_the_exit_status_the_frames_and_the_record_only | passed
H | tests.test_models_runner::test_classification_reads_the_exit_status_the_frames_and_the_record_only | passed
I | tests.test_models_runner::test_classification_reads_the_exit_status_the_frames_and_the_record_only | passed
J | tests.test_models_runner::test_classification_reads_the_exit_status_the_frames_and_the_record_only | passed
K | tests.test_models_runner::test_classification_reads_the_exit_status_the_frames_and_the_record_only | passed
L | tests.test_models_runner::test_classification_reads_the_exit_status_the_frames_and_the_record_only | passed
M | tests.test_models_runner::test_classification_reads_the_exit_status_the_frames_and_the_record_only | passed
N | tests.test_models_runner::test_classification_reads_the_exit_status_the_frames_and_the_record_only | passed
O | tests.test_models_runner::test_classification_reads_the_exit_status_the_frames_and_the_record_only | passed
P | tests.test_models_runner::test_classification_reads_the_exit_status_the_frames_and_the_record_only | passed
Q | tests.test_models_runner::test_classification_reads_the_exit_status_the_frames_and_the_record_only | passed
R | tests.test_models_runner::test_classification_reads_the_exit_status_the_frames_and_the_record_only | passed
S | tests.test_models_runner::test_classification_reads_the_exit_status_the_frames_and_the_record_only | passed
T | tests.test_models_runner::test_classification_reads_the_exit_status_the_frames_and_the_record_only | passed
U | tests.test_models_runner::test_classification_reads_the_exit_status_the_frames_and_the_record_only | passed
V | tests.test_models_runner::test_booster_without_a_confirmed_stop_blocks_its_job_and_halts_the_run | passed
W | tests.test_models_runner::test_booster_without_a_confirmed_stop_blocks_its_job_and_halts_the_run | passed
X | tests.test_models_runner::test_predictions_pass_through_the_pipe_and_are_hashed_in_the_parent | passed
Y | tests.test_models_runner::test_timing_run_writes_no_prediction_file_and_no_model_object | passed
Z | tests.test_models_runner::test_rerun_comparison_measures_a_difference_in_memory_only | passed
AA | tests.test_models_runner::test_prediction_hash_follows_the_registered_serialisation | passed
AB | tests.test_models_runner::test_prediction_hash_blocks_non_finite_values_and_repeated_keys | passed
AC | tests.test_models_runner::test_prediction_hash_blocks_non_finite_values_and_repeated_keys | passed
AD | tests.test_models_runner::test_prediction_hash_blocks_non_finite_values_and_repeated_keys | passed
AE | tests.test_models_runner::test_development_identifier_check_needs_equal_sets_and_the_pinned_split_hash | passed
AF | tests.test_models_runner::test_development_rows_come_from_one_load_development_call_and_pass_their_checks | passed
AG | tests.test_models_runner::test_development_rows_of_another_form_are_refused_before_any_fit | passed
AH | tests.test_models_runner::test_development_rows_of_another_form_are_refused_before_any_fit | passed
AI | tests.test_models_runner::test_development_rows_of_another_form_are_refused_before_any_fit | passed
AJ | tests.test_models_runner::test_development_rows_of_another_form_are_refused_before_any_fit | passed
AK | tests.test_models_runner::test_development_rows_of_another_form_are_refused_before_any_fit | passed
AL | tests.test_models_runner::test_development_rows_of_another_form_are_refused_before_any_fit | passed
AM | tests.test_models_runner::test_development_rows_of_another_form_are_refused_before_any_fit | passed
AN | tests.test_models_runner::test_development_rows_of_another_form_are_refused_before_any_fit | passed
AO | tests.test_models_runner::test_development_rows_of_another_form_are_refused_before_any_fit | passed
AP | tests.test_models_runner::test_development_rows_of_another_form_are_refused_before_any_fit | passed
AQ | tests.test_models_runner::test_development_rows_that_fail_the_identifier_check_are_refused | passed
AR | tests.test_models_runner::test_development_rows_that_fail_the_identifier_check_are_refused | passed
AS | tests.test_models_runner::test_split_fold_keeps_the_label_out_of_the_validation_rows | passed
AT | tests.test_models_runner::test_column_guard_runs_on_every_configuration_before_any_child | passed
AU | tests.test_models_runner::test_column_guard_record_shows_that_the_key_column_is_no_predictor | passed
AV | tests.test_models_runner::test_fitted_step_record_names_the_fold_train_rows_of_every_step | passed
AW | tests.test_models_runner::test_fitted_step_record_names_the_fold_train_rows_of_every_step | passed
AX | tests.test_models_runner::test_fitted_step_record_names_the_fold_train_rows_of_every_step | passed
AY | tests.test_models_runner::test_column_map_holds_the_sentinel_indicator_and_never_the_key_column | passed
AZ | tests.test_models_runner::test_column_map_refuses_the_key_column_and_sources_outside_the_configuration | passed
BA | tests.test_models_runner::test_column_map_refuses_the_key_column_and_sources_outside_the_configuration | passed
BB | tests.test_models_runner::test_column_map_refuses_the_key_column_and_sources_outside_the_configuration | passed
BC | tests.test_models_runner::test_column_map_refuses_the_key_column_and_sources_outside_the_configuration | passed
BD | tests.test_models_runner::test_column_map_refuses_the_key_column_and_sources_outside_the_configuration | passed
BE | tests.test_models_runner::test_column_map_refuses_the_key_column_and_sources_outside_the_configuration | passed
BF | tests.test_models_runner::test_x_run_column_map_has_no_external_source_predictor | passed
BG | tests.test_models_runner::test_woe_tables_have_their_format_and_meet_their_constraints | passed
BH | tests.test_models_runner::test_woe_table_check_refuses_tables_that_break_a_constraint | passed
BI | tests.test_models_runner::test_woe_selection_holds_k_predictors_when_k_is_at_most_the_eligible_count | passed
BJ | tests.test_models_runner::test_woe_selection_holds_k_predictors_when_k_is_at_most_the_eligible_count | passed
BK | tests.test_models_runner::test_woe_selection_holds_k_predictors_when_k_is_at_most_the_eligible_count | passed
BL | tests.test_models_runner::test_woe_selection_constraint_fails_when_k_exceeds_the_eligible_count | passed
BM | tests.test_models_runner::test_fold_artifacts_are_written_only_by_t_and_x_configuration_jobs | passed
BN | tests.test_models_runner::test_fold_job_spec_refuses_what_the_registered_jobs_do_not_allow | passed
BO | tests.test_models_runner::test_fold_job_spec_refuses_what_the_registered_jobs_do_not_allow | passed
BP | tests.test_models_runner::test_fold_job_spec_refuses_what_the_registered_jobs_do_not_allow | passed
BQ | tests.test_models_runner::test_fold_job_spec_refuses_what_the_registered_jobs_do_not_allow | passed
BR | tests.test_models_runner::test_fold_job_spec_refuses_what_the_registered_jobs_do_not_allow | passed
BS | tests.test_models_runner::test_fold_job_spec_refuses_what_the_registered_jobs_do_not_allow | passed
BT | tests.test_models_runner::test_fold_job_spec_refuses_what_the_registered_jobs_do_not_allow | passed
BU | tests.test_models_runner::test_fold_job_spec_refuses_what_the_registered_jobs_do_not_allow | passed
BV | tests.test_models_runner::test_fold_job_spec_refuses_what_the_registered_jobs_do_not_allow | passed
BW | tests.test_models_runner::test_fold_job_spec_refuses_what_the_registered_jobs_do_not_allow | passed
BX | tests.test_models_runner::test_fold_job_spec_refuses_what_the_registered_jobs_do_not_allow | passed
BY | tests.test_models_runner::test_new_code_calls_no_data_loader_and_no_seal_function | passed
BZ | tests.test_models_runner::test_new_code_calls_no_data_loader_and_no_seal_function | passed
CA | tests.test_models_runner::test_new_code_calls_no_data_loader_and_no_seal_function | passed
CB | tests.test_models_runner::test_fitting_and_scoring_are_separate_commands | passed
CC | tests.test_models_runner::test_every_child_and_git_command_runs_in_a_cleaned_environment | passed
CD | tests.test_models_runner::test_scorer_reads_the_statuses_and_job_kinds_that_the_runner_writes | passed
CE | tests.test_models_runner::test_canonical_json_sorts_keys_without_spaces_and_ends_with_a_newline | passed
CF | tests.test_models_runner::test_identifiers_hash_ignores_the_order_and_keeps_repeats | passed
CG | tests.test_models_runner::test_run_directories_follow_the_registered_layout | passed
CH | tests.test_models_runner::test_storage_check_names_every_path_a_run_may_not_hold | passed
CI | tests.test_models_runner::test_approval_check_passes_with_s_one_filled_and_a_committed_next_approval | passed
CJ | tests.test_models_runner::test_approval_check_blocks_a_missing_ambiguous_revoked_or_stale_approval_and_an_open_s_one | passed
CK | tests.test_models_runner::test_approval_check_blocks_a_missing_ambiguous_revoked_or_stale_approval_and_an_open_s_one | passed
CL | tests.test_models_runner::test_approval_check_blocks_a_missing_ambiguous_revoked_or_stale_approval_and_an_open_s_one | passed
CM | tests.test_models_runner::test_approval_check_blocks_a_missing_ambiguous_revoked_or_stale_approval_and_an_open_s_one | passed
CN | tests.test_models_runner::test_approval_check_blocks_a_missing_ambiguous_revoked_or_stale_approval_and_an_open_s_one | passed
CO | tests.test_models_runner::test_approval_check_blocks_a_missing_ambiguous_revoked_or_stale_approval_and_an_open_s_one | passed
CP | tests.test_models_runner::test_approval_check_blocks_a_missing_ambiguous_revoked_or_stale_approval_and_an_open_s_one | passed
CQ | tests.test_models_runner::test_approval_check_blocks_a_missing_ambiguous_revoked_or_stale_approval_and_an_open_s_one | passed
CR | tests.test_models_runner::test_approval_check_blocks_a_missing_ambiguous_revoked_or_stale_approval_and_an_open_s_one | passed
CS | tests.test_models_runner::test_approval_check_blocks_a_missing_ambiguous_revoked_or_stale_approval_and_an_open_s_one | passed
CT | tests.test_models_runner::test_approval_check_blocks_a_missing_ambiguous_revoked_or_stale_approval_and_an_open_s_one | passed
CU | tests.test_models_runner::test_approval_check_blocks_an_uncommitted_plan_or_protocol | passed
CV | tests.test_models_runner::test_approval_check_blocks_an_uncommitted_plan_or_protocol | passed
CW | tests.test_models_runner::test_scorer_checks_and_reads_only_the_committed_plan_and_protocol | passed
CX | tests.test_models_runner::test_approval_check_blocks_incomplete_timing_evidence | passed
CY | tests.test_models_runner::test_approval_check_blocks_incomplete_timing_evidence | passed
CZ | tests.test_models_runner::test_approval_check_blocks_incomplete_timing_evidence | passed
DA | tests.test_models_runner::test_approval_check_blocks_a_next_approval_that_an_earlier_run_consumed | passed
DB | tests.test_models_runner::test_run_approval_never_authorises_a_launch_and_cannot_yet_pass | passed
DC | tests.test_models_runner::test_u_hash_comparison_gives_every_job_its_outcome | passed
DD | tests.test_models_runner::test_registered_metrics_are_computed_on_each_fold_and_averaged | passed
DE | tests.test_models_runner::test_investigation_status_uses_the_registered_trigger | passed
DF | tests.test_models_runner::test_scoring_command_scores_an_approved_run_with_the_registered_metrics | passed
DG | tests.test_models_runner::test_scoring_command_refuses_with_exit_status_two_and_writes_no_scores | passed
DH | tests.test_models_runner::test_scoring_command_refuses_with_exit_status_two_and_writes_no_scores | passed
DI | tests.test_models_runner::test_scoring_command_refuses_with_exit_status_two_and_writes_no_scores | passed
total: passed DI, failed none, error none, skipped none
table tool exit: zero
table tool stderr: empty
tree: files 57, directories 9, symlinks 0
tree names: as the archive
```

Run 2:

```text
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
tree: files 57, directories 9, symlinks 0
tree names: as the archive
```

## 3. Map of the results to M6 (contract §D)

| M6 item | Rows | Result |
|---|---|---|
| isolation (one isolated child per fold-job, own process group, threads, timeout) | B, C, D, E, X | passed |
| environment cleaning | B, C, CC | passed |
| structured classification | F to U | passed |
| separate fit and scoring commands with the scorer's refusal | CB, CD, CI to DB, DF to DI | passed |
| the timing-mode storage controls and P-2 (§A item 6) | X, Y, CH; Z to AD (re-run comparison and hash) | passed |
| the UD-71 check | AE (identifier rule), AF to AR (the load through `splits.load_development`, the form check and the identifier check after the load: LD-1) | passed |
| A1 with the S2 indicator entry and the `SK_ID_CURR` constraint | AY to BF | passed |
| the fitted-step record (§A item 9) | AV to AX; run 2 B, C | passed |
| the per-configuration column-guard record (§A item 9) | AT, AU | passed |
| the absence of any early-stopping score in outputs, logs and artifacts | run 2 D, E | passed |
| not in M6 by name, run with it: A2 and R-P4-1; fold-artifact rules and job refusals; no data loader, no seal function, no `data/` or `artifacts/` path; the scorer's git checks, U hash comparison and metrics; an unconfirmed booster stop | BG to BL; BM to BX; BY to CA; CU to CW, DC to DE; V, W | passed |

**Reading:** every item of M6 has all its rows passed, on one commit (`5c4db9d`), one copy (08) and one protocol version
(6). **M6 PASS at `5c4db9df3e0c44b66063609ec0b637d2691ed652`** is the implementer's proposal; the gate line G-P4 is the
Owner's.

## 4. What Pha 4 leaves open (for the gate line and later STEPs)

- Open items for the STEP 3.3 contract (drafts 01 and 02): O-1 §21.2 OOF writer, O-2 §21.3 per-fold records, O-3 §21.4
  library defaults of U, O-4 the U scoring launcher with the inputs of the fit command's caller, O-5 the return form of
  `splits.load_development` before its first real call.
- For the Owner: O-6 (an LR + WOE fold-job of the T or X run whose K exceeds the configuration's eligible count fails A2
  constraint (3)); O-7 (L-7 not read; `tests/test_regression.py` under U-3, the Owner's own run considered at Pha 7).
- The assumptions A-1 and A-3 held in these runs (rows Y and run 2); A-2 is replaced by the start-of-child names of
  F-2 (b) (D-1); A-5 and A-7 rest on Q-4; A-6 is O-5.
- The `access_scan` part of M10 on the new files has not been run in Pha 4 (contract §D, M10: "Pha 0; every copy;
  Pha 7; closure"); the name-list part was checked for copies 06, 07 and 08.

## 5. State left

- Repository: branch `step-3-2-models` at `5c4db9df3e0c44b66063609ec0b637d2691ed652`, nothing written by these runs.
- Copy 08: `pytest-tmp/` holds the report of run 2 (never opened); `table-stderr-1.txt`, `-2.txt` and `sv-stderr-1.txt`,
  all tested empty and never shown. Nothing is deleted. Copies 06 and 07 untouched since their runs.
- Pha 5 is not started.
