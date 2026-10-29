# STEP 3.2 — Pha 1 proof P1-R: the Pha 1 tests in copy 02 (draft 01)

**Status:** for the Owner's acceptance (contract §E; plan §2). Written by the implementer on 2026-10-26 at 20:57 +07
(`date` before the write: 20:56:47), in the session "Step 3.2 Pha 1". Nothing of it has been run. It covers the three
runs of P-P1-1 (a) (Owner, 20:31 +07). A run without the Owner's acceptance line naming the SHA-256 of this file is
BLOCKED. Two deviations made while preparing it are recorded in `pha1-record-draft-04.md` §2 and put to the Owner as
G-P1-1 in `decision-sheet-2026-10-26-draft-08.md`; the Owner decides them before accepting this proof.

## 1. The copy

`C` = `/Users/tranhien/credit09-test-copies/02-1cc56c555b11`, made from commit
`1cc56c555b111a4a642c1573aaed8186042fcf2d` by `git archive --format=tar -o $C/archive.tar <commit> src tests`
(D-1 (a)).

| Item | Value |
|---|---|
| `archive.tar` | SHA-256 `60ec8a792628abc9bf37edb545a620c40a647fca3ed8825a67b04f8baa10fac1` |
| `name-list.txt` | SHA-256 `f5fa75998c5bedda199f2f1b527cef6cc5f14733526f1ee8d5f4cd074f3fba8f`; 57 entries, only `src/` and `tests/`; viewed by the Owner before the extraction (N-P1-1 (a), Owner, 20:52 +07); no new U-3 mark |
| `pytest-step32-empty.ini` | SHA-256 `8250d20f42b419af40706490ead78aabab9feba93eab09a3f626e3de5256e1f4` (P0-17) |
| `tree/` | extracted with `tar -xf $C/archive.tar -C $C/tree` at about 20:54 +07; 49 files, 9 directories with `tree/` itself, no symlink (`find -type l`), as `tar -tvf` showed |
| the five Pha 1 files in `tree/` | SHA-256 equal to commit `1cc56c5` (draft 02 §2 of the Pha 1 record) |

## 2. Tests marked under U-3

The eleven files marked by the Owner (OD32-10) are in the tree and in no node-ID set below; none was read.

## 3. Import closure and fixtures, through the structure view

Tool: `structure_view_r7.py` of `step32-contract-r7/tools-rev3/`; every call exit 0 with an empty standard error.

| File | Mode | What runs at import time | File-access calls | Process and environment calls |
|---|---|---|---|---|
| `src/__init__.py` (0 bytes; L-4) | module level | nothing | none | none |
| `src/models/__init__.py` (0 bytes) | module level | nothing | none | none |
| `tests/__init__.py` (0 bytes) | module level | nothing | none | none |
| `src/models/pipeline_common.py` | full | imports of `__future__`, `collections`, `numpy`, `pandas`, `sklearn.base`, `sklearn.utils.validation`; no call | none | none |
| `src/models/pipeline_onehot.py` | full | imports of `__future__`, `numpy`, `scipy.sparse`, `sklearn` (base, compose, impute, pipeline, preprocessing, utils.validation), `.pipeline_common`; no call | none | none |
| `tests/test_models_import_origin.py` | full | imports of `sys`, `pathlib`, `src`, `src.models`; `Path(__file__).resolve()`, `str`, `sys.path.insert` | `Path(__file__)` at import time and `Path(module.__file__)` in the test: path construction, no open | none |
| `tests/test_models_pipeline_common.py` | full | imports of `sys`, `pathlib`, `numpy`, `pandas`, `pytest`, `src.models.pipeline_common`; `Path(__file__).resolve()`, `str`, `sys.path.insert`, `pytest.mark.parametrize` | `Path(__file__)` at import time: path construction, no open | none |
| `tests/test_models_pipeline_onehot.py` | full | imports of `json`, `sys`, `pathlib`, `numpy`, `pandas`, `pytest`, `scipy.sparse`, `sklearn` (ensemble, impute, linear_model, preprocessing), `src.models.pipeline_common`, `src.models.pipeline_onehot`; `Path(__file__).resolve()`, `str`, `sys.path.insert`, `float`, `pytest.mark.parametrize`; `xgboost` and `lightgbm` are imported only inside their test functions | `Path(__file__)` at import time: path construction, no open | none |

- The `sys.path.insert` puts `TREE_ROOT = Path(__file__).resolve().parents[1]`, which is `$C/tree`, first on
  `sys.path` (D-P1-2 (a)).
- Fixtures: no fixture is defined in the three test files and none is `autouse`; no `conftest.py` exists in the tree,
  and `--noconftest` is set. The built-in `monkeypatch` fixture is requested by the two fitting-spy tests; it replaces
  class attributes (`fit`, `fit_transform`) and one module attribute (`classify_numeric_predictors`) for the duration
  of each test and touches no file.
- Third-party libraries are loaded from the interpreter's environment (`/Users/tranhien/venvs/credit09-py312`), read
  only.

## 4. Paths, writes, git

- No test opens, lists or writes a path; there is no glob. All data are built in memory.
- During a run the only writes are inside `$C/pytest-tmp/` (the pytest base folder, which pytest clears at the start
  of each run, and the JUnit report) and the files `$C/table-stderr-1.txt`, `-2.txt`, `-3.txt`. Nothing is written in
  `$C/tree`: `-B`, `PYTHONDONTWRITEBYTECODE=1` and `-p no:cacheprovider` are set. After each run the implementer
  checks that `$C/tree` still holds 49 files and no new name.
- No test runs git; no git command runs in the copy; `GIT_CEILING_DIRECTORIES` is set.

## 5. Questions of contract §F.2 item 6

Answered by the view, so none goes to the Owner: Q-1 no; Q-2 no (no `autouse` fixture); Q-3 the only module-level
path is `TREE_ROOT`, the copy's tree, not the repository, `data/` or `artifacts/`; Q-4 not used (no
`load_development`, no `access_scan`); Q-5 no environment variable is read; Q-6 no.

## 6. Node-ID sets (P-P1-1 (a)); the import-origin test first in each

- Run 1: `tests/test_models_import_origin.py`, `tests/test_models_pipeline_common.py`, and the 27 functions of
  `tests/test_models_pipeline_onehot.py` other than the two booster tests, by function, in file order.
- Run 2: `tests/test_models_import_origin.py`, `tests/test_models_pipeline_onehot.py::test_xgboost_receives_no_categorical_feature`.
- Run 3: `tests/test_models_import_origin.py`, `tests/test_models_pipeline_onehot.py::test_lightgbm_receives_no_categorical_feature`.

## 7. Exact commands (after the acceptance), run one after the other

Run 1:

```bash
/bin/bash <<'EOF'
C=/Users/tranhien/credit09-test-copies/02-1cc56c555b11
O=tests/test_models_pipeline_onehot.py
rm -f "$C/pytest-tmp/report.xml"
cd "$C/tree" && env -i HOME="$HOME" PATH=/usr/bin:/bin PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONDONTWRITEBYTECODE=1 GIT_CEILING_DIRECTORIES=/Users/tranhien/credit09-test-copies /Users/tranhien/venvs/credit09-py312/bin/python -I -B -m pytest -c "$C/pytest-step32-empty.ini" --rootdir="$C/tree" --noconftest -p no:cacheprovider --import-mode=importlib --basetemp="$C/pytest-tmp" --junitxml="$C/pytest-tmp/report.xml" -q --tb=no -rN --disable-warnings tests/test_models_import_origin.py tests/test_models_pipeline_common.py "$O::test_encoder_gives_each_real_category_a_column_and_unknown_all_zeros" "$O::test_encoder_raises_on_a_value_outside_its_vocabulary" "$O::test_encoder_drop_covers_one_column_and_a_misaligned_input_raises" "$O::test_output_is_dense_float_with_a_recorded_schema" "$O::test_key_label_and_gender_columns_never_reach_the_output" "$O::test_preprocessor_refuses_key_label_or_gender_as_a_predictor" "$O::test_preprocessor_refuses_an_ineligible_predictor" "$O::test_unknown_branch_raises" "$O::test_categorical_missing_rare_and_unseen_rows_encode_as_specified" "$O::test_reserved_token_raises_in_fold_train_and_outside_it" "$O::test_infinite_numeric_value_raises_in_fold_train_and_outside_it" "$O::test_linear_branch_imputes_fold_train_medians_and_flags_missing_values" "$O::test_linear_branch_scales_continuous_predictors_only" "$O::test_binary_classification_is_decided_per_fold_from_fold_train_only" "$O::test_linear_branch_flags_the_sentinel_through_the_missing_indicator_only" "$O::test_tree_branch_adds_the_sentinel_indicator_and_keeps_missing_values" "$O::test_update_predictors_are_clipped_for_logistic_regression_only" "$O::test_linear_branch_fits_every_step_on_fold_train_rows_only" "$O::test_tree_branch_fits_only_the_normaliser_and_encoders_on_fold_train_rows" "$O::test_random_forest_accepts_missing_values_in_the_dense_output" "$O::test_dense_guard_refuses_a_sparse_matrix_with_missing_values" "$O::test_predictor_all_zero_in_fold_train_is_neutral_at_prediction" "$O::test_predictor_all_one_in_fold_train_is_neutral_at_prediction" "$O::test_predictor_missing_in_fold_train_is_neutral_at_prediction" "$O::test_predictor_all_one_in_fold_train_stays_within_the_solver_bound" "$O::test_predictor_missing_in_fold_train_stays_within_the_solver_bound" "$O::test_logistic_solver_leaves_the_intercept_unpenalised" > /dev/null 2>&1; status=$?
case "$status" in 0) echo "pytest exit: zero";; 1) echo "pytest exit: one";; *) echo "pytest exit: other";; esac
/Users/tranhien/venvs/credit09-py312/bin/python -I -B /Users/tranhien/CREDIT09-local-drafts/step32-contract-r7/tools-rev3/test_results_table_r7.py "$C/pytest-tmp/report.xml" "$status" 2> "$C/table-stderr-1.txt"; tool=$?
case "$tool" in 0) echo "table tool exit: zero";; 2) echo "table tool exit: two";; *) echo "table tool exit: other - stop (OD32-12)";; esac
if [ ! -s "$C/table-stderr-1.txt" ]; then echo "table tool stderr: empty"; elif [ "$(cat "$C/table-stderr-1.txt")" = "test_results_table_r7: nothing shown (exit code not accepted, or the report could not be read, parsed or masked)" ]; then echo "table tool stderr: the fixed line"; else echo "table tool stderr: other - stop (OD32-12)"; fi
EOF
```

Run 2:

```bash
/bin/bash <<'EOF'
C=/Users/tranhien/credit09-test-copies/02-1cc56c555b11
O=tests/test_models_pipeline_onehot.py
rm -f "$C/pytest-tmp/report.xml"
cd "$C/tree" && env -i HOME="$HOME" PATH=/usr/bin:/bin PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONDONTWRITEBYTECODE=1 GIT_CEILING_DIRECTORIES=/Users/tranhien/credit09-test-copies /Users/tranhien/venvs/credit09-py312/bin/python -I -B -m pytest -c "$C/pytest-step32-empty.ini" --rootdir="$C/tree" --noconftest -p no:cacheprovider --import-mode=importlib --basetemp="$C/pytest-tmp" --junitxml="$C/pytest-tmp/report.xml" -q --tb=no -rN --disable-warnings tests/test_models_import_origin.py "$O::test_xgboost_receives_no_categorical_feature" > /dev/null 2>&1; status=$?
case "$status" in 0) echo "pytest exit: zero";; 1) echo "pytest exit: one";; *) echo "pytest exit: other";; esac
/Users/tranhien/venvs/credit09-py312/bin/python -I -B /Users/tranhien/CREDIT09-local-drafts/step32-contract-r7/tools-rev3/test_results_table_r7.py "$C/pytest-tmp/report.xml" "$status" 2> "$C/table-stderr-2.txt"; tool=$?
case "$tool" in 0) echo "table tool exit: zero";; 2) echo "table tool exit: two";; *) echo "table tool exit: other - stop (OD32-12)";; esac
if [ ! -s "$C/table-stderr-2.txt" ]; then echo "table tool stderr: empty"; elif [ "$(cat "$C/table-stderr-2.txt")" = "test_results_table_r7: nothing shown (exit code not accepted, or the report could not be read, parsed or masked)" ]; then echo "table tool stderr: the fixed line"; else echo "table tool stderr: other - stop (OD32-12)"; fi
EOF
```

Run 3:

```bash
/bin/bash <<'EOF'
C=/Users/tranhien/credit09-test-copies/02-1cc56c555b11
O=tests/test_models_pipeline_onehot.py
rm -f "$C/pytest-tmp/report.xml"
cd "$C/tree" && env -i HOME="$HOME" PATH=/usr/bin:/bin PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONDONTWRITEBYTECODE=1 GIT_CEILING_DIRECTORIES=/Users/tranhien/credit09-test-copies /Users/tranhien/venvs/credit09-py312/bin/python -I -B -m pytest -c "$C/pytest-step32-empty.ini" --rootdir="$C/tree" --noconftest -p no:cacheprovider --import-mode=importlib --basetemp="$C/pytest-tmp" --junitxml="$C/pytest-tmp/report.xml" -q --tb=no -rN --disable-warnings tests/test_models_import_origin.py "$O::test_lightgbm_receives_no_categorical_feature" > /dev/null 2>&1; status=$?
case "$status" in 0) echo "pytest exit: zero";; 1) echo "pytest exit: one";; *) echo "pytest exit: other";; esac
/Users/tranhien/venvs/credit09-py312/bin/python -I -B /Users/tranhien/CREDIT09-local-drafts/step32-contract-r7/tools-rev3/test_results_table_r7.py "$C/pytest-tmp/report.xml" "$status" 2> "$C/table-stderr-3.txt"; tool=$?
case "$tool" in 0) echo "table tool exit: zero";; 2) echo "table tool exit: two";; *) echo "table tool exit: other - stop (OD32-12)";; esac
if [ ! -s "$C/table-stderr-3.txt" ]; then echo "table tool stderr: empty"; elif [ "$(cat "$C/table-stderr-3.txt")" = "test_results_table_r7: nothing shown (exit code not accepted, or the report could not be read, parsed or masked)" ]; then echo "table tool stderr: the fixed line"; else echo "table tool stderr: other - stop (OD32-12)"; fi
EOF
```

Each block is given to `/bin/bash` as a quoted here-document, its text unchanged (D-4 (a)); the three blocks differ
only in the node IDs after `--disable-warnings` and in the number of the `table-stderr` file.

The console output of pytest is discarded and never shown; the report is never opened directly; the standard error of
the table tool is compared with its fixed line and never shown.

## 8. Expected results

The three tables are expected [I] in the form of P0-J: `position | test | outcome`, one row per test case (a
parametrised function gives one row per case), positions and counts as letter codes, `none` for zero. The test column
may name the module as `test_models_…` or as `tests.test_models_…`; either form is recorded as found.

| Run | Rows | pytest exit | Total line expected |
|---|---|---|---|
| 1 | 66: 1 import-origin, 31 of `test_models_pipeline_common.py`, 34 of the 27 one-hot functions | zero | `total: passed BN, failed none, error none, skipped none` |
| 2 | 2 | zero | `total: passed B, failed none, error none, skipped none` |
| 3 | 2 | zero | `total: passed B, failed none, error none, skipped none` |

The first row of each table is the import-origin test. Each run then shows `table tool exit: zero` and
`table tool stderr: empty`.

**Known risks `[UNVERIFIED]`** (record draft 01 §6): in run 1 the two `1e-9` neutrality tests of the all-one and the
entirely-missing cases may fail (pytest exit one); in runs 2 and 3 the XGBoost and LightGBM model keys are not checked
on the pinned versions; run 2 or 3 may end with "pytest exit: other" if two OpenMP runtimes cannot load in one process.

## 9. PASS rule and stops

- PASS for these runs when each of the three shows pytest exit zero, its import-origin row first and passed, every
  other row passed, the total line as expected, the tool exit zero and its standard error empty.
- A failed or errored row: recorded by its row only (no message is ever shown) and BLOCKED; it goes to the Owner. For
  a failed `1e-9` neutrality row, the result of its diagnostic row is reported beside it (D-P1-1 (c)); the diagnostic
  row does not replace it.
- The import-origin row failed, or pytest exit "other" in run 1: stop before runs 2 and 3 and report.
- Pytest exit "other" in run 2 or run 3: recorded by its word, the remaining run still goes, and the Owner decides.
- Under OD32-12, a table tool exit other than zero and two, or a standard error other than its fixed line, stops the
  work; only the exit word is reported.
- No test expectation is changed after a result.

## 10. Safety

No data is read; no path under `data/`, `artifacts/` or `docs/` exists in the copy; no file of the repository is
opened by the run; no test of the repository runs; every file the runs write is inside `$C`; no git command runs in the
copy.
