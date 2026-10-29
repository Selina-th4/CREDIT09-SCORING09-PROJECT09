# STEP 3.2 — Pha 3 proof P3-R: the fold-procedure tests in copy 04 (draft 01)

**Status:** for the Owner's acceptance (contract §E; plan §2). Written by the implementer on 2026-10-26 at 23:57 +07
(`date` before the write: 23:56:25), in the session "Step 3.2 Pha 2-3". Nothing of it has been run. A run without the
Owner's acceptance line naming the SHA-256 of this file is BLOCKED. It follows proof P2-R, accepted at 23:00 +07, with
the copy, the node IDs and the expected counts of Pha 3.

## 1. The copy

`C` = `/Users/tranhien/credit09-test-copies/04-c25af0fd260e`, made from commit
`c25af0fd260e02e0cde97ffacb61fe2ae65bf5ac` by `git archive --format=tar -o $C/archive.tar <commit> src tests`.

| Item | Value |
|---|---|
| `archive.tar` | SHA-256 `edad27c6614df5867951065ab1bb1431ad59e2f10397cb6591646c53c4bb0775` |
| `name-list.txt` | SHA-256 `36e4b37ee83559f1f3fcc04d9864bd4c1a676914276be4fc851cc608494a69a0`, the same as copy 03: 61 entries, only `src/` and `tests/`, no `conftest`, no symlink, no name added or missing against copy 03; extracted without waiting under N-P2-2 (a) |
| `pytest-step32-empty.ini` | SHA-256 `8250d20f42b419af40706490ead78aabab9feba93eab09a3f626e3de5256e1f4` (P0-17) |
| `tree/` | extracted with `mkdir $C/tree && tar -xf $C/archive.tar -C $C/tree` at about 23:55 +07; 53 files, 9 directories with `tree/` itself, no symlink; no `tests/conftest.py` |
| the STEP 3.2 files in `tree/` | SHA-256 of `src/models/fold_procedure.py` and `tests/test_models_fold_procedure.py` equal to K2 of commit `c25af0f`; of `pipeline_woe.py` equal to K2 of `ef770fb`; of `pipeline_common.py`, `pipeline_onehot.py` and `test_models_import_origin.py` equal to K2 of `1cc56c5` |

## 2. Tests marked under U-3

The eleven files marked by the Owner (OD32-10) are in the tree and in no node-ID set below; none was read.

## 3. Import closure and fixtures, through the structure view

Tool: `structure_view_r7.py` of `step32-contract-r7/tools-rev3/`, run from `$C/tree` under `/bin/bash` with `s=$?`
right after each call; every call exit zero with an empty standard error (`$C/sv-stderr-1.txt` to `-9.txt`).

| File | Mode | What runs at import time | File-access calls | Process and environment calls |
|---|---|---|---|---|
| `src/__init__.py`, `src/models/__init__.py`, `tests/__init__.py` (0 bytes each) | module level | nothing | none | none |
| `src/models/fold_procedure.py` | full | imports of `__future__`, `math`, `numpy`, `sklearn` (ensemble, linear_model, model_selection, pipeline), `.pipeline_woe`; no call; `xgboost`, `xgboost.callback` and `lightgbm` imported only inside functions | none | none |
| `src/models/pipeline_woe.py`, `src/models/pipeline_common.py`, `src/models/pipeline_onehot.py` | full | as in proof P2-R §3 (imports only, no call) | none | none |
| `tests/test_models_import_origin.py` | full | as in proof P2-R §3 | `Path(__file__)` and `Path(module.__file__)`: path construction, no open | none |
| `tests/test_models_fold_procedure.py` | full | imports of `math`, `random`, `sys`, `warnings`, `pathlib`, `numpy`, `pandas`, `pytest`, `sklearn` (ensemble, linear_model, model_selection, pipeline), `src.models.fold_procedure`, `src.models.pipeline_woe`; `Path(__file__).resolve()`, `str`, `sys.path.insert`, `pytest.mark.parametrize`, `np.zeros`, `np.ones`, `np.array`; `xgboost` and `lightgbm` imported only inside their test functions | `Path(__file__)` at import time; in functions, `path.write_text(...)` and `path.read_text(...)` (twice) on the diagnostic file directly in the pytest base folder, as in proof P2-R | none |

- The `sys.path.insert` puts `$C/tree` first on `sys.path` (D-P1-2 (a)).
- Fixtures: none defined, none `autouse`; no `conftest.py`, `--noconftest` set. Built-in fixtures requested:
  `monkeypatch` (it replaces `WoePreprocessor.fit`, `LogisticRegression.fit`, `XGBClassifier.fit` or
  `LGBMClassifier.fit` with a recording wrapper for the duration of its test, touching no file) and
  `tmp_path_factory` (only `getbasetemp()`, which is `$C/pytest-tmp`).
- `test_logistic_regression_and_woe_binning_take_no_random_draws` sets the global seeds of `numpy.random` and
  `random` inside the test process; it reads and writes no file.
- Third-party libraries are loaded from `/Users/tranhien/venvs/credit09-py312`, read only.

## 4. Paths, writes, git

- The only file a test opens is the diagnostic file it writes itself, directly in the pytest base folder:
  `$C/pytest-tmp/weights-against-duplicated-rows-logistic-regression.txt` (run 1), `-xgboost.txt` (run 2) and
  `-lightgbm.txt` (run 3); there is no glob; all data are built in memory.
- During a run the writes are inside `$C/pytest-tmp/` (cleared by pytest at the start of each run), and the files
  `$C/table-stderr-1.txt` to `-3.txt` and `$C/mask-stderr-1.txt` to `-3.txt`. Nothing is written in `$C/tree`; each
  block checks afterwards that it holds 53 files, 9 directories, no symlink and the names of the archive.
- No test runs git; no git command runs in the copy; `GIT_CEILING_DIRECTORIES` is set.
- Nothing in the copy is read with `cat` or `grep`: the JUnit report only through `test_results_table_r7.py`, the
  diagnostic files only through `mask_numeric_r7.py`, each standard-error file tested with `[ -s ]` and compared with
  `cmp -s` against `$R/fixed-line-table-tool-r7.txt` (SHA-256
  `81b272ebe1f6c8b30fd10c8d842632b68fe5954fbd916f547d5d229510e6abff`) or `$R/fixed-line-mask-tool-r7.txt` (SHA-256
  `f91b31a915d568059179b922a32feb22a1e1bac2e969e6b51502b31626eabfa1`), `R` =
  `/Users/tranhien/CREDIT09-local-drafts/step32-execution`.

## 5. Questions of contract §F.2 item 6

Answered by the view, so none goes to the Owner: Q-1 no; Q-2 no; Q-3 the only module-level path is `TREE_ROOT`; Q-4
not used; Q-5 no environment variable is read; Q-6 no.

## 6. Node-ID sets; the import-origin test first in each; functions in file order

- Run 1: `tests/test_models_import_origin.py` and the 26 functions of `tests/test_models_fold_procedure.py` that load
  no booster (15 of Pha 2, 11 of Pha 3).
- Run 2: `tests/test_models_import_origin.py` and the 11 XGBoost functions (2 of Pha 2, 9 of Pha 3).
- Run 3: `tests/test_models_import_origin.py` and the 13 LightGBM functions (2 of Pha 2, 11 of Pha 3).

## 7. Exact commands (after the acceptance), run one after the other

Run 1:

```bash
/bin/bash <<'EOF'
C=/Users/tranhien/credit09-test-copies/04-c25af0fd260e
R=/Users/tranhien/CREDIT09-local-drafts/step32-execution
T=/Users/tranhien/CREDIT09-local-drafts/step32-contract-r7/tools-rev3
PY=/Users/tranhien/venvs/credit09-py312/bin/python
F=tests/test_models_fold_procedure.py
rm -f "$C/pytest-tmp/report.xml"
cd "$C/tree" && env -i HOME="$HOME" PATH=/usr/bin:/bin PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONDONTWRITEBYTECODE=1 GIT_CEILING_DIRECTORIES=/Users/tranhien/credit09-test-copies "$PY" -I -B -m pytest -c "$C/pytest-step32-empty.ini" --rootdir="$C/tree" --noconftest -p no:cacheprovider --import-mode=importlib --basetemp="$C/pytest-tmp" --junitxml="$C/pytest-tmp/report.xml" -q --tb=no -rN --disable-warnings tests/test_models_import_origin.py "$F::test_class_weights_give_positives_a_quarter_of_the_negative_mass" "$F::test_class_weights_come_from_the_training_labels_only" "$F::test_partition_without_both_classes_or_with_other_labels_raises" "$F::test_oversampling_keeps_every_row_and_adds_positives_up_to_one_to_four" "$F::test_oversampling_adds_nothing_at_the_class_ratio_and_refuses_beyond_it" "$F::test_undersampling_keeps_every_positive_and_draws_four_negatives_per_positive" "$F::test_undersampling_keeps_every_negative_when_fewer_than_four_per_positive" "$F::test_resampling_after_the_inner_split_draws_only_inner_fit_rows" "$F::test_resampled_rows_follow_each_mechanism_and_refuse_another" "$F::test_weighted_fit_sends_the_weights_to_the_last_pipeline_step_only" "$F::test_weights_reach_the_fitted_step" "$F::test_logistic_regression_integer_weights_match_duplicated_rows" "$F::test_difference_words_use_the_fixed_result_form" "$F::test_woe_tables_are_identical_with_and_without_weights" "$F::test_random_forest_draws_weighted_bootstrap_samples_of_the_registered_size" "$F::test_logistic_regression_has_the_registered_settings" "$F::test_registered_logistic_regression_fits_the_l_two_penalty" "$F::test_woe_logistic_regression_has_the_baseline_and_the_tuned_settings" "$F::test_random_forest_has_the_registered_settings" "$F::test_inner_split_is_one_stratified_tenth_of_the_fold_train" "$F::test_fit_once_fits_the_whole_fold_train_and_predicts_the_validation_rows" "$F::test_logistic_regression_and_woe_binning_take_no_random_draws" "$F::test_random_forest_fits_are_repeatable" "$F::test_stop_confirmation_accepts_only_a_consistent_stop_record" "$F::test_refit_with_other_rounds_than_the_confirmed_count_is_rejected" "$F::test_unconfirmed_scope_names_every_kind_of_run_and_other_inputs_are_refused" > /dev/null 2>&1; status=$?
case "$status" in 0) echo "pytest exit: zero";; 1) echo "pytest exit: one";; *) echo "pytest exit: other";; esac
"$PY" -I -B "$T/test_results_table_r7.py" "$C/pytest-tmp/report.xml" "$status" 2> "$C/table-stderr-1.txt"; tool=$?
case "$tool" in 0) echo "table tool exit: zero";; 2) echo "table tool exit: two";; *) echo "table tool exit: other - stop (OD32-12)";; esac
if [ ! -s "$C/table-stderr-1.txt" ]; then echo "table tool stderr: empty"; elif cmp -s "$C/table-stderr-1.txt" "$R/fixed-line-table-tool-r7.txt"; then echo "table tool stderr: the fixed line"; else echo "table tool stderr: other - stop (OD32-12)"; fi
echo "diagnostic line:"
"$PY" -I -B "$T/mask_numeric_r7.py" "$C/pytest-tmp/weights-against-duplicated-rows-logistic-regression.txt" 2> "$C/mask-stderr-1.txt"; mask=$?
case "$mask" in 0) echo "mask tool exit: zero";; 2) echo "mask tool exit: two";; *) echo "mask tool exit: other - stop (OD32-12)";; esac
if [ ! -s "$C/mask-stderr-1.txt" ]; then echo "mask tool stderr: empty"; elif cmp -s "$C/mask-stderr-1.txt" "$R/fixed-line-mask-tool-r7.txt"; then echo "mask tool stderr: the fixed line"; else echo "mask tool stderr: other - stop (OD32-12)"; fi
echo "tree: files $(find "$C/tree" -type f | wc -l | tr -d ' '), directories $(find "$C/tree" -type d | wc -l | tr -d ' '), symlinks $(find "$C/tree" -type l | wc -l | tr -d ' ')"
if [ -z "$(LC_ALL=C comm -3 <(cd "$C/tree" && find . -type f | sed 's|^\./||' | LC_ALL=C sort) <(tar -tf "$C/archive.tar" | sed '/\/$/d' | LC_ALL=C sort))" ]; then echo "tree names: as the archive"; else echo "tree names: differ - stop"; fi
EOF
```

Run 2:

```bash
/bin/bash <<'EOF'
C=/Users/tranhien/credit09-test-copies/04-c25af0fd260e
R=/Users/tranhien/CREDIT09-local-drafts/step32-execution
T=/Users/tranhien/CREDIT09-local-drafts/step32-contract-r7/tools-rev3
PY=/Users/tranhien/venvs/credit09-py312/bin/python
F=tests/test_models_fold_procedure.py
rm -f "$C/pytest-tmp/report.xml"
cd "$C/tree" && env -i HOME="$HOME" PATH=/usr/bin:/bin PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONDONTWRITEBYTECODE=1 GIT_CEILING_DIRECTORIES=/Users/tranhien/credit09-test-copies "$PY" -I -B -m pytest -c "$C/pytest-step32-empty.ini" --rootdir="$C/tree" --noconftest -p no:cacheprovider --import-mode=importlib --basetemp="$C/pytest-tmp" --junitxml="$C/pytest-tmp/report.xml" -q --tb=no -rN --disable-warnings tests/test_models_import_origin.py "$F::test_xgboost_weights_reach_the_fitted_step" "$F::test_xgboost_integer_weights_against_duplicated_rows_is_recorded" "$F::test_xgboost_has_the_registered_settings" "$F::test_xgboost_early_stop_is_confirmed_and_the_refit_uses_its_rounds" "$F::test_xgboost_inner_split_keeps_the_validation_fold_out_of_every_fit" "$F::test_xgboost_refit_uses_the_whole_fold_train_by_the_weighting_rule" "$F::test_xgboost_without_a_stop_reaches_n_max_and_is_not_refit" "$F::test_xgboost_stop_on_the_last_round_is_confirmed" "$F::test_xgboost_stopping_score_never_leaves_the_fold_procedure" "$F::test_xgboost_stop_follows_the_auc_curve_alone" "$F::test_xgboost_fold_procedure_is_repeatable" > /dev/null 2>&1; status=$?
case "$status" in 0) echo "pytest exit: zero";; 1) echo "pytest exit: one";; *) echo "pytest exit: other";; esac
"$PY" -I -B "$T/test_results_table_r7.py" "$C/pytest-tmp/report.xml" "$status" 2> "$C/table-stderr-2.txt"; tool=$?
case "$tool" in 0) echo "table tool exit: zero";; 2) echo "table tool exit: two";; *) echo "table tool exit: other - stop (OD32-12)";; esac
if [ ! -s "$C/table-stderr-2.txt" ]; then echo "table tool stderr: empty"; elif cmp -s "$C/table-stderr-2.txt" "$R/fixed-line-table-tool-r7.txt"; then echo "table tool stderr: the fixed line"; else echo "table tool stderr: other - stop (OD32-12)"; fi
echo "diagnostic line:"
"$PY" -I -B "$T/mask_numeric_r7.py" "$C/pytest-tmp/weights-against-duplicated-rows-xgboost.txt" 2> "$C/mask-stderr-2.txt"; mask=$?
case "$mask" in 0) echo "mask tool exit: zero";; 2) echo "mask tool exit: two";; *) echo "mask tool exit: other - stop (OD32-12)";; esac
if [ ! -s "$C/mask-stderr-2.txt" ]; then echo "mask tool stderr: empty"; elif cmp -s "$C/mask-stderr-2.txt" "$R/fixed-line-mask-tool-r7.txt"; then echo "mask tool stderr: the fixed line"; else echo "mask tool stderr: other - stop (OD32-12)"; fi
echo "tree: files $(find "$C/tree" -type f | wc -l | tr -d ' '), directories $(find "$C/tree" -type d | wc -l | tr -d ' '), symlinks $(find "$C/tree" -type l | wc -l | tr -d ' ')"
if [ -z "$(LC_ALL=C comm -3 <(cd "$C/tree" && find . -type f | sed 's|^\./||' | LC_ALL=C sort) <(tar -tf "$C/archive.tar" | sed '/\/$/d' | LC_ALL=C sort))" ]; then echo "tree names: as the archive"; else echo "tree names: differ - stop"; fi
EOF
```

Run 3:

```bash
/bin/bash <<'EOF'
C=/Users/tranhien/credit09-test-copies/04-c25af0fd260e
R=/Users/tranhien/CREDIT09-local-drafts/step32-execution
T=/Users/tranhien/CREDIT09-local-drafts/step32-contract-r7/tools-rev3
PY=/Users/tranhien/venvs/credit09-py312/bin/python
F=tests/test_models_fold_procedure.py
rm -f "$C/pytest-tmp/report.xml"
cd "$C/tree" && env -i HOME="$HOME" PATH=/usr/bin:/bin PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONDONTWRITEBYTECODE=1 GIT_CEILING_DIRECTORIES=/Users/tranhien/credit09-test-copies "$PY" -I -B -m pytest -c "$C/pytest-step32-empty.ini" --rootdir="$C/tree" --noconftest -p no:cacheprovider --import-mode=importlib --basetemp="$C/pytest-tmp" --junitxml="$C/pytest-tmp/report.xml" -q --tb=no -rN --disable-warnings tests/test_models_import_origin.py "$F::test_lightgbm_weights_reach_the_fitted_step" "$F::test_lightgbm_integer_weights_against_duplicated_rows_is_recorded" "$F::test_lightgbm_has_the_registered_settings" "$F::test_lightgbm_leaf_share_is_converted_for_each_fit" "$F::test_lightgbm_early_stop_is_confirmed_and_the_refit_uses_its_rounds" "$F::test_lightgbm_inner_split_keeps_the_validation_fold_out_of_every_fit" "$F::test_lightgbm_refit_uses_the_whole_fold_train_by_the_weighting_rule" "$F::test_lightgbm_without_a_stop_reaches_n_max_and_is_not_refit" "$F::test_lightgbm_stop_on_the_last_round_is_not_confirmed" "$F::test_lightgbm_stopping_score_never_leaves_the_fold_procedure" "$F::test_lightgbm_stop_follows_the_auc_curve_alone" "$F::test_lightgbm_with_auc_only_as_an_evaluation_metric_is_rejected" "$F::test_lightgbm_fold_procedure_is_repeatable" > /dev/null 2>&1; status=$?
case "$status" in 0) echo "pytest exit: zero";; 1) echo "pytest exit: one";; *) echo "pytest exit: other";; esac
"$PY" -I -B "$T/test_results_table_r7.py" "$C/pytest-tmp/report.xml" "$status" 2> "$C/table-stderr-3.txt"; tool=$?
case "$tool" in 0) echo "table tool exit: zero";; 2) echo "table tool exit: two";; *) echo "table tool exit: other - stop (OD32-12)";; esac
if [ ! -s "$C/table-stderr-3.txt" ]; then echo "table tool stderr: empty"; elif cmp -s "$C/table-stderr-3.txt" "$R/fixed-line-table-tool-r7.txt"; then echo "table tool stderr: the fixed line"; else echo "table tool stderr: other - stop (OD32-12)"; fi
echo "diagnostic line:"
"$PY" -I -B "$T/mask_numeric_r7.py" "$C/pytest-tmp/weights-against-duplicated-rows-lightgbm.txt" 2> "$C/mask-stderr-3.txt"; mask=$?
case "$mask" in 0) echo "mask tool exit: zero";; 2) echo "mask tool exit: two";; *) echo "mask tool exit: other - stop (OD32-12)";; esac
if [ ! -s "$C/mask-stderr-3.txt" ]; then echo "mask tool stderr: empty"; elif cmp -s "$C/mask-stderr-3.txt" "$R/fixed-line-mask-tool-r7.txt"; then echo "mask tool stderr: the fixed line"; else echo "mask tool stderr: other - stop (OD32-12)"; fi
echo "tree: files $(find "$C/tree" -type f | wc -l | tr -d ' '), directories $(find "$C/tree" -type d | wc -l | tr -d ' '), symlinks $(find "$C/tree" -type l | wc -l | tr -d ' ')"
if [ -z "$(LC_ALL=C comm -3 <(cd "$C/tree" && find . -type f | sed 's|^\./||' | LC_ALL=C sort) <(tar -tf "$C/archive.tar" | sed '/\/$/d' | LC_ALL=C sort))" ]; then echo "tree names: as the archive"; else echo "tree names: differ - stop"; fi
EOF
```

Each block is given to `/bin/bash` as a quoted here-document, its text unchanged (D-4 (a)); the blocks differ only in
the node IDs after `--disable-warnings`, the number of the standard-error files and the name of the diagnostic file.
The console output of pytest is discarded and never shown; the report is never opened directly; the standard-error
files are never shown; each diagnostic file is shown only through the inner mask, right after its run.

## 8. Expected results

| Run | Rows | pytest exit | Total line expected | Diagnostic line expected |
|---|---|---|---|---|
| 1 | 65: 1 import-origin, 36 of the 15 Pha 2 functions, 28 of the 11 Pha 3 functions (18 for the stop-confirmation cases) | zero | `total: passed BM, failed none, error none, skipped none` | `logistic regression, integer weights against duplicated rows: largest difference exponent: minus fifteen`, as in run 1 of P2-R, since its test and data are unchanged |
| 2 | 15: 1 import-origin, 2 of Pha 2, 12 of the 9 Pha 3 functions (4 weightings) | zero | `total: passed O, failed none, error none, skipped none` | `xgboost, integer weights against duplicated rows: largest difference exponent: minus seven`, as in run 2 of P2-R |
| 3 | 17: 1 import-origin, 2 of Pha 2, 14 of the 11 Pha 3 functions (4 weightings) | zero | `total: passed Q, failed none, error none, skipped none` | `lightgbm, integer weights against duplicated rows: largest difference exponent: zero`, as in run 3 of P2-R |

Each run then shows `table tool exit: zero`, `table tool stderr: empty`, `mask tool exit: zero`,
`mask tool stderr: empty`, `tree: files 53, directories 9, symlinks 0` and `tree names: as the archive`.

**Known risks `[UNVERIFIED]`** (`pha3-record-draft-01.md` §6): the early stop of the synthetic data inside the
synthetic N_max of 1000; the exact repeat of XGBoost and LightGBM with 8 threads; the LightGBM wrapper's reliance on the
engine reading `order` and `before_iteration`; OpenMP in one process (the boosters are in separate runs).

## 9. PASS rule and stops

- PASS for these runs when each of the three shows pytest exit zero, its import-origin row first and passed, every
  other row passed, the total line as expected, both tools exit zero with an empty standard error, a diagnostic line in
  the fixed form, and the tree unchanged.
- A failed or errored row: recorded by its row only (no message is ever shown) and BLOCKED; it goes to the Owner.
- The import-origin row failed, or pytest exit "other" in run 1: stop before runs 2 and 3 and report.
- Pytest exit "other" in run 2 or run 3: recorded by its word, the remaining run still goes, and the Owner decides.
- A run 1 that ends "pytest exit: one" only because of failed rows, its import-origin row passed, does not stop runs 2
  and 3.
- Under OD32-12 and the Owner's rule of 22:59 +07, a table or mask tool exit other than zero and two, or a standard
  error other than its fixed line, stops the work before anything is rerun; only the exit word is reported. A mask tool
  exit two with its fixed line means that the diagnostic file is missing or unreadable; it is recorded and goes to the
  Owner.
- "tree names: differ - stop" stops the work.
- No test expectation is changed after a result.

## 10. Safety

No data is read; no path under `data/`, `artifacts/` or `docs/` exists in the copy; no file of the repository is
opened by the runs; no test of the repository runs; every file the runs write is inside `$C`; no git command runs in
the copy; nothing in the copy is read with `cat` or `grep`.
