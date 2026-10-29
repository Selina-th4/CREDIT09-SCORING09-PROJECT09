# STEP 3.2 — Pha 2 proof P2-R: the Pha 2 tests in copy 03 (draft 01)

**Status:** for the Owner's acceptance (contract §E; plan §2). Written by the implementer on 2026-10-26 at 22:55 +07
(`date` before the write: 22:55:07), in the session "Step 3.2 Pha 2-3". Nothing of it has been run. A run without the
Owner's acceptance line naming the SHA-256 of this file is BLOCKED. One deviation made while preparing it (P2-D2) is
recorded in `pha2-record-draft-04.md` §2 and put to the Owner as DEV-P2-2 in `decision-sheet-2026-10-26-draft-15.md`.

## 1. The copy

`C` = `/Users/tranhien/credit09-test-copies/03-ef770fba06a9`, made from commit
`ef770fba06a90f80de24d130d53afdf7e6920ba0` by `git archive --format=tar -o $C/archive.tar <commit> src tests`.

| Item | Value |
|---|---|
| `archive.tar` | SHA-256 `97f7d312c26ff4d6af8ff893ac9f468f234552b8ebb7a85feaf62fa92c7a66cc` |
| `name-list.txt` | SHA-256 `36e4b37ee83559f1f3fcc04d9864bd4c1a676914276be4fc851cc608494a69a0`; 61 entries, only `src/` and `tests/`; viewed by the Owner before the extraction (N-P2-1 (a), Owner, 22:48 +07); no new U-3 mark |
| `pytest-step32-empty.ini` | SHA-256 `8250d20f42b419af40706490ead78aabab9feba93eab09a3f626e3de5256e1f4` (P0-17) |
| `tree/` | extracted with `mkdir $C/tree && tar -xf $C/archive.tar -C $C/tree` at about 22:51 +07; 53 files, 9 directories with `tree/` itself, no symlink (`find -type l`); no `tests/conftest.py` |
| the STEP 3.2 files in `tree/` | SHA-256 of the four Pha 2 files equal to K2 of commit `ef770fb`; of the three Pha 1 files of the closure equal to K2 of commit `1cc56c5` |

## 2. Tests marked under U-3

The eleven files marked by the Owner (OD32-10) are in the tree and in no node-ID set below; none was read.

## 3. Import closure and fixtures, through the structure view

Tool: `structure_view_r7.py` of `step32-contract-r7/tools-rev3/`, run from `$C/tree`; every call exit zero with an
empty standard error (the full-mode calls as rerun under `/bin/bash`, P2-D2).

| File | Mode | What runs at import time | File-access calls | Process and environment calls |
|---|---|---|---|---|
| `src/__init__.py` (0 bytes; L-4) | module level | nothing | none | none |
| `src/models/__init__.py` (0 bytes) | module level | nothing | none | none |
| `tests/__init__.py` (0 bytes) | module level | nothing | none | none |
| `src/models/pipeline_common.py` | full | imports of `__future__`, `collections`, `numpy`, `pandas`, `sklearn.base`, `sklearn.utils.validation`; no call | none | none |
| `src/models/pipeline_onehot.py` | full | imports of `__future__`, `numpy`, `scipy.sparse`, `sklearn` (base, compose, impute, pipeline, preprocessing, utils.validation), `.pipeline_common`; no call | none | none |
| `src/models/pipeline_woe.py` | full | imports of `__future__`, `numbers`, `numpy`, `sklearn.base`, `sklearn.preprocessing`, `sklearn.utils.validation`, `.pipeline_common`; no call | none | none |
| `src/models/fold_procedure.py` | full | imports of `__future__`, `numpy`, `sklearn.pipeline`; no call | none | none |
| `tests/test_models_import_origin.py` | full | imports of `sys`, `pathlib`, `src`, `src.models`; `Path(__file__).resolve()`, `str`, `sys.path.insert` | `Path(__file__)` at import time and `Path(module.__file__)` in the test: path construction, no open | none |
| `tests/test_models_pipeline_woe.py` | full | imports of `math`, `sys`, `pathlib`, `numpy`, `pandas`, `pytest`, `sklearn.preprocessing`, `src.models.pipeline_common`, `src.models.pipeline_woe`; `Path(__file__).resolve()`, `str`, `sys.path.insert`, `float`, `pytest.mark.parametrize` | `Path(__file__)` at import time: path construction, no open | none |
| `tests/test_models_fold_procedure.py` | full | imports of `math`, `sys`, `pathlib`, `numpy`, `pandas`, `pytest`, `sklearn` (ensemble, linear_model, model_selection, pipeline), `src.models.fold_procedure`, `src.models.pipeline_woe`; `Path(__file__).resolve()`, `str`, `sys.path.insert`, `pytest.mark.parametrize`, `np.zeros`, `np.ones`, `np.array`; `xgboost` and `lightgbm` imported only inside their test functions | `Path(__file__)` at import time; in functions, `path.write_text(...)` and `path.read_text(...)` (twice), on `path = tmp_path_factory.getbasetemp() / "weights-against-duplicated-rows-<name>.txt"` (the test text, which the implementer wrote) | none |

- The `sys.path.insert` in each test file puts `TREE_ROOT = Path(__file__).resolve().parents[1]`, which is `$C/tree`,
  first on `sys.path` (D-P1-2 (a)).
- Fixtures: no fixture is defined in the three test files and none is `autouse`; no `conftest.py` exists and
  `--noconftest` is set. Built-in fixtures requested: `monkeypatch`, by
  `test_binning_and_mapping_are_fitted_on_fold_train_rows_only` (it replaces `KBinsDiscretizer.fit`,
  `CategoryNormaliser.fit` and the module attribute `pipeline_woe.woe_and_iv`) and by
  `test_weighted_fit_sends_the_weights_to_the_last_pipeline_step_only` (it replaces `WoePreprocessor.fit` and
  `LogisticRegression.fit`), each restored at the end of its test and touching no file; `tmp_path_factory`, by the
  three tests that write a diagnostic line, used only through `getbasetemp()`, which is `$C/pytest-tmp` under
  `--basetemp`.
- Third-party libraries are loaded from the interpreter's environment (`/Users/tranhien/venvs/credit09-py312`), read
  only.

## 4. Paths, writes, git

- The only file a test opens is the diagnostic file it writes itself, directly in the pytest base folder:
  `$C/pytest-tmp/weights-against-duplicated-rows-logistic-regression.txt` (run 1), `-xgboost.txt` (run 2) and
  `-lightgbm.txt` (run 3), one line each, in the form of contract §A item 5; there is no glob. All data are built in
  memory.
- During a run the writes are inside `$C/pytest-tmp/` (cleared by pytest at the start of each run, the JUnit report and
  the diagnostic file) and the files `$C/table-stderr-1.txt` to `-3.txt` and `$C/mask-stderr-1.txt` to `-3.txt`.
  Nothing is written in `$C/tree`: `-B`, `PYTHONDONTWRITEBYTECODE=1` and `-p no:cacheprovider` are set. Each block
  checks afterwards that `$C/tree` holds 53 files, 9 directories, no symlink, and the names of the archive.
- No test runs git; no git command runs in the copy; `GIT_CEILING_DIRECTORIES` is set.
- Nothing in the copy is read with `cat` or `grep` (the Owner's note of 22:48): the JUnit report only through
  `test_results_table_r7.py`, the diagnostic files only through `mask_numeric_r7.py`, and each standard-error file is
  tested for emptiness with `[ -s ]` and compared with `cmp -s` against the tool's fixed line kept outside the copy,
  in `$R/fixed-line-table-tool-r7.txt` (SHA-256 `81b272ebe1f6c8b30fd10c8d842632b68fe5954fbd916f547d5d229510e6abff`) and
  `$R/fixed-line-mask-tool-r7.txt` (SHA-256 `f91b31a915d568059179b922a32feb22a1e1bac2e969e6b51502b31626eabfa1`),
  `R` = `/Users/tranhien/CREDIT09-local-drafts/step32-execution`; each holds the `FAILURE_TEXT` of its tool and a
  newline, checked byte for byte at about 22:54 +07. This replaces the `$(cat …)` comparison of proof P1-R.

## 5. Questions of contract §F.2 item 6

Answered by the view, so none goes to the Owner: Q-1 no, the only path a test writes or reads is its diagnostic file
directly in the pytest base folder; Q-2 no (no `autouse` fixture); Q-3 the only module-level path is `TREE_ROOT`, the
copy's tree; Q-4 not used (no `load_development`, no `access_scan`); Q-5 no environment variable is read; Q-6 no.

## 6. Node-ID sets; the import-origin test first in each

- Run 1: `tests/test_models_import_origin.py`, `tests/test_models_pipeline_woe.py` (the whole file, 28 functions),
  and the 15 functions of `tests/test_models_fold_procedure.py` other than the four booster tests, by function, in
  file order.
- Run 2: `tests/test_models_import_origin.py` and the two XGBoost functions of `tests/test_models_fold_procedure.py`.
- Run 3: `tests/test_models_import_origin.py` and the two LightGBM functions of `tests/test_models_fold_procedure.py`.

## 7. Exact commands (after the acceptance), run one after the other

Run 1:

```bash
/bin/bash <<'EOF'
C=/Users/tranhien/credit09-test-copies/03-ef770fba06a9
R=/Users/tranhien/CREDIT09-local-drafts/step32-execution
T=/Users/tranhien/CREDIT09-local-drafts/step32-contract-r7/tools-rev3
PY=/Users/tranhien/venvs/credit09-py312/bin/python
F=tests/test_models_fold_procedure.py
rm -f "$C/pytest-tmp/report.xml"
cd "$C/tree" && env -i HOME="$HOME" PATH=/usr/bin:/bin PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONDONTWRITEBYTECODE=1 GIT_CEILING_DIRECTORIES=/Users/tranhien/credit09-test-copies "$PY" -I -B -m pytest -c "$C/pytest-step32-empty.ini" --rootdir="$C/tree" --noconftest -p no:cacheprovider --import-mode=importlib --basetemp="$C/pytest-tmp" --junitxml="$C/pytest-tmp/report.xml" -q --tb=no -rN --disable-warnings tests/test_models_import_origin.py tests/test_models_pipeline_woe.py "$F::test_class_weights_give_positives_a_quarter_of_the_negative_mass" "$F::test_class_weights_come_from_the_training_labels_only" "$F::test_partition_without_both_classes_or_with_other_labels_raises" "$F::test_oversampling_keeps_every_row_and_adds_positives_up_to_one_to_four" "$F::test_oversampling_adds_nothing_at_the_class_ratio_and_refuses_beyond_it" "$F::test_undersampling_keeps_every_positive_and_draws_four_negatives_per_positive" "$F::test_undersampling_keeps_every_negative_when_fewer_than_four_per_positive" "$F::test_resampling_after_the_inner_split_draws_only_inner_fit_rows" "$F::test_resampled_rows_follow_each_mechanism_and_refuse_another" "$F::test_weighted_fit_sends_the_weights_to_the_last_pipeline_step_only" "$F::test_weights_reach_the_fitted_step" "$F::test_logistic_regression_integer_weights_match_duplicated_rows" "$F::test_difference_words_use_the_fixed_result_form" "$F::test_woe_tables_are_identical_with_and_without_weights" "$F::test_random_forest_draws_weighted_bootstrap_samples_of_the_registered_size" > /dev/null 2>&1; status=$?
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
C=/Users/tranhien/credit09-test-copies/03-ef770fba06a9
R=/Users/tranhien/CREDIT09-local-drafts/step32-execution
T=/Users/tranhien/CREDIT09-local-drafts/step32-contract-r7/tools-rev3
PY=/Users/tranhien/venvs/credit09-py312/bin/python
F=tests/test_models_fold_procedure.py
rm -f "$C/pytest-tmp/report.xml"
cd "$C/tree" && env -i HOME="$HOME" PATH=/usr/bin:/bin PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONDONTWRITEBYTECODE=1 GIT_CEILING_DIRECTORIES=/Users/tranhien/credit09-test-copies "$PY" -I -B -m pytest -c "$C/pytest-step32-empty.ini" --rootdir="$C/tree" --noconftest -p no:cacheprovider --import-mode=importlib --basetemp="$C/pytest-tmp" --junitxml="$C/pytest-tmp/report.xml" -q --tb=no -rN --disable-warnings tests/test_models_import_origin.py "$F::test_xgboost_weights_reach_the_fitted_step" "$F::test_xgboost_integer_weights_against_duplicated_rows_is_recorded" > /dev/null 2>&1; status=$?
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
C=/Users/tranhien/credit09-test-copies/03-ef770fba06a9
R=/Users/tranhien/CREDIT09-local-drafts/step32-execution
T=/Users/tranhien/CREDIT09-local-drafts/step32-contract-r7/tools-rev3
PY=/Users/tranhien/venvs/credit09-py312/bin/python
F=tests/test_models_fold_procedure.py
rm -f "$C/pytest-tmp/report.xml"
cd "$C/tree" && env -i HOME="$HOME" PATH=/usr/bin:/bin PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONDONTWRITEBYTECODE=1 GIT_CEILING_DIRECTORIES=/Users/tranhien/credit09-test-copies "$PY" -I -B -m pytest -c "$C/pytest-step32-empty.ini" --rootdir="$C/tree" --noconftest -p no:cacheprovider --import-mode=importlib --basetemp="$C/pytest-tmp" --junitxml="$C/pytest-tmp/report.xml" -q --tb=no -rN --disable-warnings tests/test_models_import_origin.py "$F::test_lightgbm_weights_reach_the_fitted_step" "$F::test_lightgbm_integer_weights_against_duplicated_rows_is_recorded" > /dev/null 2>&1; status=$?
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

Each block is given to `/bin/bash` as a quoted here-document, its text unchanged (D-4 (a)); the three blocks differ
only in the node IDs after `--disable-warnings`, the number of the `table-stderr` and `mask-stderr` files and the name
of the diagnostic file.

The console output of pytest is discarded and never shown; the report is never opened directly; the standard-error
files of the tools are never shown; the diagnostic file is shown only through the inner mask, right after its run,
since the next run clears the pytest base folder.

## 8. Expected results

The tables are expected `[I]` in the form of runs P1-R: `position | test | outcome`, one row per test case, positions
and counts as letter codes, `none` for zero, the module written `tests.test_models_…`.

| Run | Rows | pytest exit | Total line expected | Diagnostic line expected |
|---|---|---|---|---|
| 1 | 79: 1 import-origin, 42 of `test_models_pipeline_woe.py` (28 functions), 36 of the 15 fold-procedure functions | zero | `total: passed CA, failed none, error none, skipped none` | `logistic regression, integer weights against duplicated rows: ` followed by `identical` or `largest difference exponent: minus nine` or a smaller exponent |
| 2 | 3 | zero | `total: passed C, failed none, error none, skipped none` | `xgboost, integer weights against duplicated rows: ` followed by one of the fixed forms; its value is not predicted |
| 3 | 3 | zero | `total: passed C, failed none, error none, skipped none` | `lightgbm, integer weights against duplicated rows: ` followed by one of the fixed forms; its value is not predicted |

Each run then shows `table tool exit: zero`, `table tool stderr: empty`, `mask tool exit: zero`,
`mask tool stderr: empty`, `tree: files 53, directories 9, symlinks 0` and `tree names: as the archive`.

**Known risks `[UNVERIFIED]`** (`pha2-record-draft-02.md` §7): the LR comparison at 1e-9 can fail if L-BFGS stops at a
different iteration on the two problems; the RF draw recomputation rests on the scikit-learn 1.9.0 source as read;
run 2 or 3 may end with "pytest exit: other" if two OpenMP runtimes cannot load in one process.

## 9. PASS rule and stops

- PASS for these runs when each of the three shows pytest exit zero, its import-origin row first and passed, every
  other row passed, the total line as expected, the table tool exit zero with an empty standard error, the mask tool
  exit zero with an empty standard error and a line in the fixed form, and the tree unchanged.
- The booster diagnostic lines are recorded and never decide M4 (D-P2-2 (a)); the logistic regression row decides by
  its outcome at 1e-9 (D-P2-1 (a)), and its line is recorded for the reading against the final S8 tolerance.
- A failed or errored row: recorded by its row only (no message is ever shown) and BLOCKED; it goes to the Owner.
- The import-origin row failed, or pytest exit "other" in run 1: stop before runs 2 and 3 and report.
- Pytest exit "other" in run 2 or run 3: recorded by its word, the remaining run still goes, and the Owner decides.
- A run 1 that ends "pytest exit: one" only because of failed rows, its import-origin row passed, does not stop runs 2
  and 3 (as the Owner's clarification for P1-R).
- Under OD32-12, a table or mask tool exit other than zero and two, or a standard error other than its fixed line,
  stops the work; only the exit word is reported. A mask tool exit two with its fixed line means that the diagnostic
  file is missing or unreadable; it is recorded and goes to the Owner.
- "tree names: differ - stop" stops the work.
- No test expectation is changed after a result.

## 10. Safety

No data is read; no path under `data/`, `artifacts/` or `docs/` exists in the copy; no file of the repository is
opened by the runs; no test of the repository runs; every file the runs write is inside `$C`; no git command runs in
the copy; nothing in the copy is read with `cat` or `grep`.
