# STEP 3.2 — Pha 3 record (draft 01: start checks and the two files written)

**Status:** written by the implementer on 2026-10-26 at 23:38 +07 (`date` before the write: 23:37:29), in the session
"Step 3.2 Pha 2-3", under the Owner's message headed "Owner, 23:14 NGÀY 26/10/2026" (G-P2 (a); Pha 3 allowed from HEAD
`ef770fba06a90f80de24d130d53afdf7e6920ba0`). The two files of plan §4 row 3 are changed on the branch, uncommitted;
nothing was staged, committed or pushed by the implementer; no copy was made; no test ran; no file of the repository
was executed (only `compile()` and `ast.parse` on the two files).

## 1. Checks at the start

| # | Check | Command as executed | Result | Status |
|---|---|---|---|---|
| P3-1 | M1, the first step of Pha 3 | under `/bin/bash`: `git show main:$P/protocol-phase-3.md \| shasum -a 256` and the same with `step-3-2-models:`, the same two for `execution-plan-phase-3.md`; `git diff --quiet HEAD --` on both; line 621 of the PHASE 3 plan | protocol `44031120fbdb415cb6c16e360f94b52d51020b4c8bc8fa98b4704bf576b750a9` on both sides, equal to the version 5 row (line 621), the latest; PHASE 3 plan `d9a7d6015a46d3bb050bb675eb7eed08810bbeed0ce54c4fdcd14d559825b533` on both sides; both exit 0 | PASS |
| P3-2 | `rtk` hook off | `wc -l` on the contract and the plan, as a command of its own | last line `668 total`, no `Σ` | PASS |
| P3-3 | branch, HEAD and the OD32-14 condition for the files Pha 3 reads or edits | `git rev-parse --abbrev-ref HEAD`; `git rev-parse HEAD`; `shasum -a 256` and `git diff --quiet HEAD --` on `src/models/fold_procedure.py`, `tests/test_models_fold_procedure.py`, `src/models/pipeline_woe.py`; `git status --porcelain --` on those and the other STEP 3.2 files | `step-3-2-models`; `ef770fba06a90f80de24d130d53afdf7e6920ba0`; `990bab75f83dfd1aef9eaf6379858bfcb893fc129f33ce35ba3372d7b2f0dd7b`, `7033604cf069e9bfbda652e7f341ea76c9a009e66ceff32763df23380ddeae33`, `a525d978f1c39d9837449dc9a92012bf54874cfb9d5500be8d85f48a080cfe5e`, equal to K2 of `ef770fb`; all exit 0; no status line | PASS |

The decision sheet draft 19 was written and backed up before P3-1, as the Owner's message of 23:14 orders.

## 2. Reads

| Source | Grant | Scope read |
|---|---|---|
| `protocol-phase-3.md` | L-1 | §5.2, §8, §9, §10, §21.3 (read earlier in this session; nothing new) |
| `fold_procedure.py`, `test_models_fold_procedure.py`, `pipeline_woe.py` | OD32-14 | the text written by the implementer in this session (no new read) |
| the installed XGBoost 3.4.1 (`callback.py`: `EarlyStopping`, `CallbackContainer`; `sklearn.py`: the callbacks and `best_iteration`; `training.py`: the copy of the callbacks; `core.py`: `Booster.best_iteration`, `best_score`) | not a repository file | the parts named |
| the installed LightGBM 4.7.0 (`callback.py`: `EarlyStopException`, `_EarlyStoppingCallback`, `early_stopping`; `engine.py`: `train`, the callback order and the exception; `sklearn.py`: the copy of the callbacks) | not a repository file | the parts named |
| the installed scikit-learn 1.9.0 (`linear_model/_logistic.py`: `penalty` and `l1_ratio` in `fit`) | not a repository file | the part named |

Nothing of the libraries was run. No file present at the base `4cec8b2` under `src/` or `tests/` was read.

## 3. Files changed (plan §4 row 3), uncommitted

| File | Lines | Diff against `ef770fb` | SHA-256 |
|---|---|---|---|
| `src/models/fold_procedure.py` | 476 | +397, −2 | `3a77e7a4ef33c091515748ab16db39a5ab5bc68dd07b615daf402978b23708e5` |
| `tests/test_models_fold_procedure.py` | 877 | +499, −2 | `c508f567c4ef4a15177fbe84c49784af736fe90e1f0ad332dbb9a26d4d64b55d` |

Checks: `compile()` of each, exit 0; the test file holds 50 test functions (19 of Pha 2, unchanged, and 31 new); no test
function name holds a digit, none is repeated; no line over 120 characters; no character outside ASCII; no project
label, plan reference or tool trace; each file ends with a newline. The two removed lines of `fold_procedure.py` are
lines 1 and 4 of the module docstring, rewritten; those of the test file are line 1 (the module docstring, rewritten)
and line 21 (the import of the two resampling names, replaced by an import of ten names from the same module).

## 4. Coverage (F = `test_models_fold_procedure.py`)

| Item | Test functions |
|---|---|
| estimator construction with the fixed settings (§10.1 to §10.5), the tuned names (§10.6), the U defaults (§5.2) | `test_logistic_regression_has_the_registered_settings`, `test_registered_logistic_regression_fits_the_l_two_penalty`, `test_woe_logistic_regression_has_the_baseline_and_the_tuned_settings`, `test_random_forest_has_the_registered_settings`, `test_xgboost_has_the_registered_settings`, `test_lightgbm_has_the_registered_settings`, `test_lightgbm_leaf_share_is_converted_for_each_fit` |
| the inner split (§9.1) | `test_inner_split_is_one_stratified_tenth_of_the_fold_train` |
| LR, LR + WOE and RF fit once on the whole fold-train (§8) | `test_fit_once_fits_the_whole_fold_train_and_predicts_the_validation_rows` |
| F1-T1 XGBoost stop, refit rounds; F1-T4 no scaling; F1-T7 OOF source | `test_xgboost_early_stop_is_confirmed_and_the_refit_uses_its_rounds` |
| F1-T2 LightGBM stop, refit rounds; F1-T4; F1-T7 | `test_lightgbm_early_stop_is_confirmed_and_the_refit_uses_its_rounds` |
| F1-T3 N_max without a stop record (XGBoost; LightGBM's last-iteration raise); no refit; scope | `test_xgboost_without_a_stop_reaches_n_max_and_is_not_refit`, `test_lightgbm_without_a_stop_reaches_n_max_and_is_not_refit`, `test_unconfirmed_scope_names_every_kind_of_run_and_other_inputs_are_refused` |
| F1-T5 split isolation | `test_xgboost_inner_split_keeps_the_validation_fold_out_of_every_fit`, `test_lightgbm_inner_split_keeps_the_validation_fold_out_of_every_fit` |
| F1-T6 refit data, CW weights from fold-train counts, OS and US of the whole fold-train | `test_xgboost_refit_uses_the_whole_fold_train_by_the_weighting_rule`, `test_lightgbm_refit_uses_the_whole_fold_train_by_the_weighting_rule` (four weightings each) |
| F1-T8 no stopping score | `test_xgboost_stopping_score_never_leaves_the_fold_procedure`, `test_lightgbm_stopping_score_never_leaves_the_fold_procedure` |
| F1-T9 stop on round N_max (XGBoost confirmed; LightGBM BLOCKED, rule L-b) | `test_xgboost_stop_on_the_last_round_is_confirmed`, `test_lightgbm_stop_on_the_last_round_is_not_confirmed` |
| F1-T10 inconsistent records; K7 | `test_stop_confirmation_accepts_only_a_consistent_stop_record` (18 cases), `test_refit_with_other_rounds_than_the_confirmed_count_is_rejected` |
| F1-T11 AUC decides alone; the negative control | `test_xgboost_stop_follows_the_auc_curve_alone`, `test_lightgbm_stop_follows_the_auc_curve_alone`, `test_lightgbm_with_auc_only_as_an_evaluation_metric_is_rejected` |
| determinism and seeds (§9.6) | `test_xgboost_fold_procedure_is_repeatable`, `test_lightgbm_fold_procedure_is_repeatable`, `test_random_forest_fits_are_repeatable`, `test_logistic_regression_and_woe_binning_take_no_random_draws`; the seed 42 in the settings tests and the inner-split test |

## 5. Design points (for the Owner's view before the commit)

1. **Preprocessing and the inner split (D-P3-1).** `fit_booster_fold` takes the preprocessed fold-train and validation
   matrices. The tree preprocessing (normaliser and encoders) is fitted once on F by the runner, and the inner split
   is made on the rows of that matrix; the booster itself is fitted on the inner-fit rows only, evaluated on the
   inner-validation rows only, then refit on all of F. The outer V enters no fit and no evaluation set.
2. **Inner split order:** the positions of each part are sorted, so the rows keep their fold-train order.
3. **CW in the inner fit:** the weights computed from the outer fold-train counts, restricted to the inner-fit rows
   (OD-P3-35: "counts from the outer fold-train"); the refit takes the weights of the whole fold-train. OS and US
   resample the inner-fit rows, then the whole fold-train for the refit.
4. **Stop records:** XGBoost through a subclass of `xgboost.callback.EarlyStopping` that records the iteration, the
   best iteration (the booster's `best_iteration` attribute at the stop), the metric and the data name when the parent
   returns the stop signal; LightGBM through a wrapper of `lightgbm.early_stopping(...)` that keeps its `order` and
   records the same fields for each `EarlyStopException` it re-raises. No record holds a score.
5. **Stop confirmation (K1 to K7):** `confirm_stop` returns `confirmed`, `N_max reached without a confirmed stop` or
   `inconsistent stop record`; a LightGBM record on iteration N_max − 1 is never confirmed (rule L-b);
   `check_refit_rounds` checks K7 before the refit. Without a confirmed stop there is no refit, and the record carries
   the §9.4 consequence of the run kind given as `context` (`timing`, `trial`, `configuration`, `scoring`,
   `final_refit`).
6. **The fold record** holds the status, the consequence, `n_run`, `n_best`, the stop records, the evaluated metric
   names, the inner split positions, the row counts of both fits, the refit model and the OOF predictions; the
   inner-fit model is dropped inside the function, and no early-stopping score is kept.
7. **U (baseline):** `baseline=True` leaves the booster learning rate at the library default; a tuned parameter left
   out keeps its library default; LR + WOE defaults to C = 1.0, ten bins and every predictor.
8. **Left to Pha 4:** the per-fold record of LR non-convergence (§10.1, "non-convergence recorded"), the composition of
   preprocessing and estimator per model in the runner, and the fitted-step record.
9. **The XGBoost refit** keeps `eval_metric='auc'` among its parameters; with no evaluation set it computes no score.

## 6. Risks seen before the run `[UNVERIFIED]`

- **Early stop on the synthetic data:** the labels are a threshold of one predictor, so the inner-validation AUC
  reaches its highest value within the first rounds and cannot rise above it; a stop is then expected at that round
  plus 100, inside the synthetic N_max of 1000, for both libraries `[I]`.
- **Repeatability with 8 threads:** XGBoost `hist` on CPU and LightGBM with `deterministic=True` are expected to repeat
  exactly `[I]`; a difference fails the repeatability tests (BLOCKED, to the Owner).
- **The LightGBM wrapper** relies on the engine reading `order` and `before_iteration` from the callback object and
  on a shallow copy of the callback list (LightGBM 4.7.0 source as read).
- **OpenMP on macOS:** the XGBoost and the LightGBM tests go in separate runs, as at Pha 1 and Pha 2.
- **Run time:** two forests of 500 trees and about twenty booster fits of a few hundred rounds on 600 rows.
