# STEP 3.2 — Pha 2 record (draft 02: the amendment, the reads it allows, and the four files written)

**Status:** written by the implementer on 2026-10-26 at 22:26 +07 (`date` before the write: 22:26:14), in the session
"Step 3.2 Pha 2-3". Draft 01 (`pha2-record-draft-01.md`, SHA-256
`3a127d1bf3e0aef8d9f0cc2fb6aca6ae0fbbff1b054b26ded46a508d145f01cb`) stands. Decisions:
`decision-sheet-2026-10-26-draft-12.md`. The four files of plan §4 row 2 are written on the branch, uncommitted;
nothing was staged, committed or pushed by the implementer; no copy was made; no test ran; no file of the repository
was executed (only `compile()` and `ast.parse` on the four new files).

## 1. The amendment, run by the Owner in this session's terminal (outputs shown in the session)

| # | Output | Status |
|---|---|---|
| C-A1 | `step-3-2-models`; `1cc56c555b111a4a642c1573aaed8186042fcf2d` | as expected |
| C-A2 | `Switched to branch 'main'`, `Your branch is up to date with 'origin/main'.`; `4cec8b2328ffb1474647f0cee0cfd9ba8626ae17` | as expected |
| C-A3 | `fea0839779fd9ce117b9ddd6abb22e103162073db2064e3e00508ea69edccecf`; `eba1ee9709bf94501b9bb52d91277e245f506a4023e8995d63f66eca931a679d` | as expected |
| C-A4 | `24a25,28` (the paragraph and one empty line) and `563a568` (the row OD32-14); no `<` line | as expected |
| C-A5 | `eba1ee9709bf94501b9bb52d91277e245f506a4023e8995d63f66eca931a679d` | as expected |
| C-A6 | `21 passed in 1.08s` | as expected |
| C-A7 | no output | as expected |
| C-A8 | `plans/260925-roadmap-phase-0-10/execution-contract-step-3-2.md` | as expected |
| C-A9 | `[main 3cb3929] docs: amend the STEP 3.2 contract on files created on its branch`; `1 file changed, 5 insertions(+)` | as expected |
| C-A10 | `3cb392912fd959ffa72bb5aa5fdb943775bf196b`; no status line | as expected |
| C-A11 | `4cec8b2..3cb3929  main -> main` on `Selina-th4/CREDIT09-SCORING09-PROJECT09`; `ls-remote` `3cb392912fd959ffa72bb5aa5fdb943775bf196b refs/heads/main` | as expected |
| C-A12 | `Switched to branch 'step-3-2-models'`; `1cc56c555b111a4a642c1573aaed8186042fcf2d` | as expected |

OD32-14 is in force from commit `3cb392912fd959ffa72bb5aa5fdb943775bf196b`. Before it, the implementer's check at
about 22:03 +07 found the old contract on `main` (decision sheet draft 12, Part B); no read under OD32-14 was made
before the commit.

## 2. Checks after the amendment, before any read it allows

| # | Check | Command as executed | Result | Status |
|---|---|---|---|---|
| P2-5 | branch, HEAD, the amended contract on `main` | `git rev-parse --abbrev-ref HEAD && git rev-parse HEAD`; `git show main:plans/260925-roadmap-phase-0-10/execution-contract-step-3-2.md \| shasum -a 256` | `step-3-2-models`; `1cc56c555b111a4a642c1573aaed8186042fcf2d`; `eba1ee9709bf94501b9bb52d91277e245f506a4023e8995d63f66eca931a679d` | PASS |
| P2-6 | the two Pha 1 source files (OD32-14 condition) | `shasum -a 256` and `git diff --quiet HEAD --` on each | `src/models/pipeline_common.py` `436eb40f9ec7fa6c8e8af449bdbcd825b586fd31a19d3e36d8152c5a2ab4f35f`, `src/models/pipeline_onehot.py` `a4baeeb7884ed7b963a4f98a4612d0e610c7b01d9de0d9174b984e2daa1b8ee2`, equal to K2 of the Pha 1 commit; both exit 0 | PASS |
| P2-7 | the three Pha 1 test files (OD32-14 condition) | as P2-6 | `tests/test_models_pipeline_common.py` `639d27c8a11632c882828fc38059e364b12066f79dd96487921a23b8f202fb3a`, `tests/test_models_pipeline_onehot.py` `53ed2b83270b328736bbd300055ad1273ddc423150fb26c4d5ac9814e527601e`, `tests/test_models_import_origin.py` `26d8c4af6b56e0b942a53e6f8b692cd150166beb1798078d7511d946ad51336d`, equal to K2; all exit 0 | PASS |

## 3. Reads made under OD32-14 (repository working tree only)

| File | Scope read |
|---|---|
| `src/models/pipeline_common.py` | whole file |
| `src/models/pipeline_onehot.py` | whole file |
| `tests/test_models_pipeline_onehot.py` | lines 1 to 110 and 370 to 583, and the lines found by `grep` for `LogisticRegression`, `monkeypatch`, helper definitions, `tmp_path`, `xgboost` and `lightgbm` (import form, synthetic frames, the spy pattern, the registered LR settings, the booster settings) |
| `tests/test_models_import_origin.py` | whole file |

Also read, outside the repository: the installed scikit-learn 1.9.0 `linear_model/_logistic.py` (lines 466 to 485 and
a `grep` for `sw_sum`) and `pipeline.py` (a `grep` of `_check_method_params`). No file present at the base commit
`4cec8b2` under `src/` or `tests/` was read; nothing was read in a copy.

## 4. Files written (plan §4 row 2), uncommitted

| File | Lines | SHA-256 |
|---|---|---|
| `src/models/pipeline_woe.py` | 284 | `a525d978f1c39d9837449dc9a92012bf54874cfb9d5500be8d85f48a080cfe5e` |
| `src/models/fold_procedure.py` | 81 | `990bab75f83dfd1aef9eaf6379858bfcb893fc129f33ce35ba3372d7b2f0dd7b` |
| `tests/test_models_pipeline_woe.py` | 479 | `76679da43c6d92b0ff6ebff566e6822af12d7535cdb7b87f05a52db6c04e391d` |
| `tests/test_models_fold_procedure.py` | 380 | `7033604cf069e9bfbda652e7f341ea76c9a009e66ceff32763df23380ddeae33` |

1224 lines in all. Checks: `compile()` of each, exit 0; 28 and 19 test functions; no test function name holds a
digit; no line over 120 characters; no character outside ASCII; each file ends with a newline; no project label, plan
reference or tool trace in the text; `git status --porcelain --` on the four paths and the five Pha 1 files: the four
untracked, nothing else.

## 5. Coverage (W = `test_models_pipeline_woe.py`, F = `test_models_fold_procedure.py`)

| Item | Test functions |
|---|---|
| W-T1 empty bin | W `test_empty_bin_has_zero_woe` |
| W-T2 good-only bin, and on a `__RARE__` bin with no bad row, `c_min` = 50 | W `test_good_only_bin_has_a_finite_positive_reference_woe`; `test_rare_bin_without_bad_rows_has_the_reference_woe` (rare good count 30) |
| W-T3 bad-only bin | W `test_bad_only_bin_has_a_finite_negative_reference_woe` |
| W-T4 very small bins, and on a `__RARE__` bin with no bad row | W `test_very_small_bins_have_the_reference_woe_closer_to_zero_than_unsmoothed`; `test_rare_bin_without_bad_rows_has_the_reference_woe` (rare good count 1) |
| W-T5 population-rate bin | W `test_bin_at_the_population_rate_has_zero_woe` |
| W-T6 sign | W `test_woe_sign_follows_the_bin_bad_rate` |
| W-T7 normalisation | W `test_smoothed_distributions_each_sum_to_one` |
| W-T8 missing seen / unseen, with the counter | W `test_numeric_missing_value_maps_by_its_presence_in_fold_train`, `test_string_missing_value_maps_by_its_presence_in_fold_train` |
| W-T9 unseen category, with the counter | W `test_category_never_seen_in_fold_train_has_zero_woe_and_is_counted` |
| W-T10 leakage | W `test_changed_validation_rows_leave_the_mapping_and_the_selection_unchanged` |
| W-T11 no rule (D-P2-6 included) | W `test_value_outside_every_rule_raises` |
| W-T12 degenerate F | W `test_fold_train_with_a_single_class_raises` |
| W-T13 string missing bin | W `test_string_missing_bin_is_counted_once_with_the_reference_woe_and_iv` |
| D-T12 the same normaliser mapping (with W-T8 and W-T9) | W `test_string_mapping_is_the_shared_normaliser_mapping` |
| fitting spy over the binning, the normaliser and the WOE mapping | W `test_binning_and_mapping_are_fitted_on_fold_train_rows_only` |
| registered binning (D-P2-4 (a)); repeated edges and `bins_actual` | W `test_numeric_predictors_use_the_registered_quantile_binning`, `test_repeated_quantile_edges_record_fewer_bins_than_requested` |
| tables reproduce WOE and IV from their counts; counts sum to the fold-train class counts | W `test_bin_tables_reproduce_woe_and_iv_from_their_fold_train_counts` |
| selection, ties (D-P2-3 (a)), K = all, invalid K | W `test_top_k_keeps_the_predictors_with_the_highest_information_values`, `test_equal_information_values_keep_the_configured_order`, `test_top_k_all_keeps_every_predictor`, `test_top_k_outside_its_values_raises` |
| output and schema | W `test_output_is_dense_float_with_one_woe_column_per_selected_predictor` |
| S2 in the WOE branch: the missing bin, no indicator | W `test_sentinel_rows_fill_the_missing_bin_and_add_no_column` |
| S4 in the WOE branch: binned without a clip | W `test_update_day_predictor_is_binned_without_a_clip` |
| column guard | W `test_preprocessor_refuses_key_label_or_gender_as_a_predictor` |
| CW weights from fold-train counts, mass 1:4 | F `test_class_weights_give_positives_a_quarter_of_the_negative_mass`, `test_class_weights_come_from_the_training_labels_only`, `test_partition_without_both_classes_or_with_other_labels_raises` |
| OS and US (D-P2-5 (a)) | F `test_oversampling_keeps_every_row_and_adds_positives_up_to_one_to_four`, `test_oversampling_adds_nothing_at_the_class_ratio_and_refuses_beyond_it`, `test_undersampling_keeps_every_positive_and_draws_four_negatives_per_positive`, `test_undersampling_keeps_every_negative_when_fewer_than_four_per_positive`, `test_resampled_rows_follow_each_mechanism_and_refuse_another` |
| sampling after the inner split | F `test_resampling_after_the_inner_split_draws_only_inner_fit_rows` |
| `sample_weight` reaches the fitted step: LR, LR + WOE (the LR step only), RF, XGBoost, LightGBM | F `test_weighted_fit_sends_the_weights_to_the_last_pipeline_step_only`, `test_weights_reach_the_fitted_step`, `test_xgboost_weights_reach_the_fitted_step`, `test_lightgbm_weights_reach_the_fitted_step` |
| LR integer weights against duplicated rows (D-P2-1 (a)) | F `test_logistic_regression_integer_weights_match_duplicated_rows` |
| booster diagnostics (D-P2-2 (a)) | F `test_xgboost_integer_weights_against_duplicated_rows_is_recorded`, `test_lightgbm_integer_weights_against_duplicated_rows_is_recorded`; the form checked by `test_difference_words_use_the_fixed_result_form` |
| WOE tables identical with and without weights | F `test_woe_tables_are_identical_with_and_without_weights` |
| RF float `max_samples` with weights, through `estimators_samples_` | F `test_random_forest_draws_weighted_bootstrap_samples_of_the_registered_size` |

## 6. Design points in the code (for the Owner's view before the commit)

1. **Order of the WOE branch:** column guard, the numeric-value checks, the S2 replacement, the shared normaliser,
   then the bins. No clip and no indicator (OD-P3-116, OD-P3-117). The LR step is attached with the estimator
   construction at Pha 3; the tests attach the registered LR settings themselves.
2. **Bins:** a numeric predictor's missing bin is the last bin; a string predictor's bins follow its sorted
   vocabulary, `__MISSING__` among them. `bins_requested` is B for a numeric predictor and null for a string predictor;
   `bins_actual` counts the interval bins of a numeric predictor (the missing bin apart) and the vocabulary elements of
   a string predictor. The A2 files are written at Pha 4, which can still fix this format.
3. **WOE of an empty bin:** the value of the formula, 0 within 1e-12 (W-T1), not a separate constant.
4. **Counts without fold-train support:** `count_unsupported` counts, for the selected predictors only, unseen
   categories, missing values where F had none, and values falling into an empty bin.
5. **Weights:** `fit_weighted` passes `sample_weight` to the last step of a pipeline only; the WOE step takes no
   weight, so its tables use unweighted counts.
6. **K above the number of predictors:** every predictor is selected.
7. **Diagnostic lines (D-P2-1 (a), D-P2-2 (a)):** the three tests write
   `weights-against-duplicated-rows-logistic-regression.txt`, `-xgboost.txt` and `-lightgbm.txt` directly in the
   pytest base folder, one line each, in the form of contract §A item 5. Pytest clears the base folder at the start
   of each run, so each line is shown through the inner mask right after its run, before the next run.

## 7. Risks seen before the run `[UNVERIFIED]`

- **LR against duplicated rows at 1e-9:** the weighted and the duplicated problems have the same objective in
  scikit-learn 1.9.0 (`sw_sum` equals the number of duplicated rows); a pass needs L-BFGS to take the same steps on
  both; a different stopping iteration would leave a difference of the order of `tol` and fail the test (BLOCKED, to
  the Owner).
- **OpenMP on macOS:** as at Pha 1, the XGBoost and LightGBM tests go in separate runs.
- **RF draws:** the recomputation follows the scikit-learn 1.9.0 source as read (`_generate_sample_indices`); a
  different library behaviour fails the test (BLOCKED, to the Owner).
- **Library warnings** (repeated quantile edges, a constant column) are not shown (`--disable-warnings`) and do not
  change an outcome.
- **0/1 predictors in the WOE branch:** observation 1 of draft 01 §6 stands; checked at Pha 5.

## 8. Next

The Owner: C-P2-1 of `decision-sheet-2026-10-26-draft-13.md` and the commit command set K1 to K7, then the push.
After the commit: M1 at the new branch head; copy 03 of the Pha 2 commit by the path-list command; its name list; the
proof for the runs (import closure through the structure view; the runs split as at Pha 1); the Owner's acceptance
line naming the proof's SHA-256; the runs; the results tables and the diagnostic lines; the Pha 2 gate line.
