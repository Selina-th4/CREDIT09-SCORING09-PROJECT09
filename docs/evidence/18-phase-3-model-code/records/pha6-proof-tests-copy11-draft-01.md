# STEP 3.2 — Pha 6 proof P6-R: the S8 study tests in copy 11 (draft 01)

**Status:** for the Owner's acceptance (contract §E; plan §2). Written by the implementer on 2026-10-27 at 23:02 +07
(`date` before the write: 23:02:28), in the session "Step 3.2 pha 6", under the Owner's message headed "Owner, 22:52
NGÀY 27/10/2026" (R-P6-1 (a), P6-D (a), P6-N1 (b), C-P6 (a), T2-P6 (a)). Nothing of it has been run. A run without the
Owner's acceptance line naming the SHA-256 of this file is BLOCKED.

**Commit and version.** The runs run on copy 11, made from commit `9a474728c7e44f3aa35bba76a9ef71da8215ffb3` (the Pha 6
commit, parent `0127792df4a1a4e7d823637cb96e709fa3282409`), under protocol version 6. Gate M8 rests on the runs of this
proof, on one commit and one copy.

## 1. M1 and the copy

M1 at `9a47472` (2026-10-27, about 22:56 +07, contract §D form, `m1_check.py`): `git rev-parse --abbrev-ref HEAD`
`step-3-2-models`; `git rev-parse HEAD` `9a474728c7e44f3aa35bba76a9ef71da8215ffb3`; `git show <ref>:<path>` for `main`,
`91b7e3e…` and `9a47472…`, each exit zero; the protocol and the PHASE 3 plan equal to the register values at all three
refs; §17 the same at all three; latest §17 row version 6 with the protocol SHA-256; `git diff --quiet HEAD --` on both
exit zero. PASS. The `rtk` hook check of this turn (`wc -l` on two files, own command) ended with `219 total`.

`C` = `/Users/tranhien/credit09-test-copies/11-9a474728c7e4`, made at about 22:58 +07 with `mkdir $C`, then, from the
repository root, `git archive --format=tar -o $C/archive.tar 9a474728c7e44f3aa35bba76a9ef71da8215ffb3 src tests` and
`tar -tf $C/archive.tar > $C/name-list.txt`.

| Item | Value |
|---|---|
| `archive.tar` | SHA-256 `20dd375aae7f54efd2ad36e315ba6857f4e99752f48382c11daba3d2e35cfc42` |
| `name-list.txt` | SHA-256 `d3abff80f10061b0da7fee618b4472900f470354c7e9e8a032b0b47a3e629d08`; kept also as `pha6-name-list-11-9a474728c7e4.txt` in `step32-execution/` (copied with `cp -n`, same SHA-256) |
| against copy 10 (N-P2-2 (a)) | the name list of copy 10 (`pha5-name-list-10-0127792df4a1.txt`) checked first: SHA-256 equal to the Owner's value. From the tar headers of copy 11: 67 entries, 59 regular files, 8 directories, no symlink, hard link or other member type; the name list equals the header names in order; one name added, `tests/test_models_s8_study.py`; no name missing; the names common to both in the same order; no path outside `src/` and `tests/`; no `conftest`. Every expectation of the Owner's message of 22:52 met, so extracted without waiting |
| `pytest-step32-empty.ini` | SHA-256 `8250d20f42b419af40706490ead78aabab9feba93eab09a3f626e3de5256e1f4` (P0-17), copied with `cp -n` from copy 10 |
| `tree/` | extracted with `mkdir $C/tree` and `tar -xf $C/archive.tar -C $C/tree`; 59 files, 9 directories with `tree/` itself, no symlink; names as the archive |
| against copy 10, by file | SHA-256 compared file by file in Python, no content shown: 58 files byte-equal; no file differs; none only in copy 10; only in copy 11 `tests/test_models_s8_study.py`, SHA-256 `9bf630188e605bc1a86f9c136b77fa7538b1eb671a6effe08c24eebcd03eb6f8` (K2 of `commit-set-pha6-draft-01.md`) |

The scripts `name_list_check_pha6.py` and `tree_check_pha6.py` (session scratchpad) read the tar headers and hashed
the files; each exit zero. No git, `cat` or `grep` command ran in the copy.

## 2. Tests under U-3

The eleven files marked by the Owner (OD32-10) are in the tree and in no node-ID set below; none was read.
`tests/test_models_s8_study.py` is new and not among them; no function of it is under U-3 unless the Owner marks one
at the acceptance.

## 3. Import closure and fixtures, through the structure view

Tool: `structure_view_r7.py` of `step32-contract-r7/tools-rev3/`, run from `$C/tree` under `/bin/bash` with `s=$?` right
after the call; one call, full mode, exit zero, standard error empty (`$C/sv-stderr-1.txt`, tested with `[ -s ]`, never
shown).

| # | File | Mode | Result |
|---|---|---|---|
| 1 | `tests/test_models_s8_study.py` (copy 11) | full | module-level statements A to BO: one docstring expression, 8 imports (A to I), one assignment and one `if` (the tree root on `sys.path`), 3 imports, 29 assignments, 24 functions. Imports at import time: `functools`, `math`, `sys`, `pathlib.Path`, `numpy`, `pandas`, `pytest`, `threadpoolctl.threadpool_limits`, `src.models` (`artifacts`, `fold_procedure`, `runner`, `pipeline_common`), `src.models.pipeline_onehot` (`LINEAR`, `TREE`, `OneHotPreprocessor`); no import in a function. Calls at import time: `Path().resolve`, `Path`, `str`, `sys.path.insert`, `np.dtype`, `tuple`, `pytest.mark.parametrize`. Calls in functions include `runner.split_fold`, `runner.fold_job_spec`, `runner.fit_fold_job`, `runner.run_fold_job`, `fold_procedure.woe_logistic_regression`, `fold_procedure.inner_split`, `OneHotPreprocessor`, `threadpool_limits`, `monkeypatch.context`, `patch.setattr`, `functools.partial`, `functools.wraps`, `tmp_path_factory.getbasetemp`; no call of `runner.load_development_rows`. File-access calls: at import time `pathlib.Path(__file__)`; in functions `pathlib.Path('unused-run-directory')`, `work_directory.mkdir()`, `path.write_text(<str>.join(), encoding='utf-<N>')`. Process and environment calls: none |

- Byte-equal to copy 10, so their views are those of P5-R2 §3 and of the proofs it cites: `src/models/runner.py` (view 1
  of P4-R3: `subprocess.Popen` with `stderr=DEVNULL`, `cwd=work_directory`, `env=child_environment()` and
  `start_new_session`; `src.pipeline.splits` and `src` imported only inside functions), `src/models/artifacts.py` (view
  3 of P4-R), `src/__init__.py` (view 5 of P4-R: nothing at import time); `src/models/__init__.py`, `tests/__init__.py`,
  `src/models/pipeline_common.py`, `src/models/pipeline_onehot.py`, `src/models/pipeline_woe.py`,
  `src/models/fold_procedure.py` and `tests/test_models_import_origin.py` (P3-R2 §3).
- **Import closure of every node ID:** the test file imports the `src.models` modules above, whose import-time closure
  is that of P4-R3 §3 and P5-R2 §3; the only import of the split module in the new code is inside
  `runner.load_development_rows`, which the test file never calls (the view lists no such call). So
  `src/pipeline/splits.py` and `src/loading.py` are not in the closure, and no L-4 or G-1 read is needed.
- **`threadpoolctl` 3.7.0** (pinned in `requirements.txt`; read only in the venv, not a repository file): at import it
  runs `os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "True")` (line 48), which scikit-learn already causes, since
  `sklearn/utils/parallel.py` imports `threadpoolctl` at module level (line 13); on macOS it finds the loaded
  libraries through `_dyld_image_count` and `_dyld_get_image_name` in memory (lines 1257 to 1278) and opens each with
  `ctypes.CDLL(filepath, mode=_RTLD_NOLOAD)` (line 201), which loads nothing new; `/proc/self/maps` is read only on
  Linux (line 1168).
- **Children:** `runner.run_fold_job` starts each fold-job child as P4-R3 §3 describes: the interpreter of the run
  (`sys.executable`, the venv's Python) with `-I -B -c <CHILD_ENTRY> $C/tree`, standard input and output as pipes,
  standard error to the null device, its own session, working directory, `HOME` and `TMPDIR` in the test's work
  directory under `$C/pytest-tmp`, the environment of `runner.child_environment` (the allow-list, eight threads). The
  child reads the names of its environment, imports `src.models.runner` from `$C/tree`, receives its rows through the
  pipe, fits, and sends its predictions and record back through the pipe.
- **Fixtures:** none defined, none `autouse`; no `conftest.py`, `--noconftest` set. Built-in fixtures requested:
  `tmp_path_factory` (`getbasetemp()` only, for the result files), `tmp_path` (the children's work directories),
  `monkeypatch` (only `monkeypatch.context` for attributes of the test process: `fold_procedure.N_JOBS`, the four
  estimator constructors of `fold_procedure`, `runner.OneHotPreprocessor`; each restored when its context ends).
- The `sys.path.insert` puts `$C/tree` first on `sys.path` (D-P1-2 (a)). Third-party libraries load from
  `/Users/tranhien/venvs/credit09-py312`, read only.

## 4. Paths, writes, processes, git

- The test builds every row in memory (seed 42); it opens no input file.
- The test writes only `$C/pytest-tmp/determinism-study-<stem>.txt` (six files) and creates the children's work
  directories `$C/pytest-tmp/<test folder>/work-<n>/`; the children run in those directories and send everything else
  through their pipes. `Path('unused-run-directory')` is a name passed to `runner.fold_job_spec`, which builds a fold
  artifact path from it only for a `configuration` job of T or X in a run that writes fold artifacts; the jobs here are
  `u` and `trial` jobs, so it is never used as a path.
- Outside the tree and the base folder: the null device and installed software (the venv), read only.
- During a run the writes are inside `$C/pytest-tmp/` and the files `$C/table-stderr-1.txt` to `-3.txt` and
  `$C/mask-stderr-<run>-<k>.txt`. Nothing is written in `$C/tree`; each block checks afterwards that it holds 59 files,
  9 directories, no symlink and the names of the archive.
- No test runs git and no git command runs in the copy. Nothing in the copy is read with `cat` or `grep`; the JUnit
  report only through `test_results_table_r7.py`, the result files only through `mask_numeric_r7.py`; each
  standard-error file tested with `[ -s ]` and compared with `cmp -s` against `$R/fixed-line-table-tool-r7.txt`
  (SHA-256 `81b272ebe1f6c8b30fd10c8d842632b68fe5954fbd916f547d5d229510e6abff`) or `$R/fixed-line-mask-tool-r7.txt`
  (SHA-256 `f91b31a915d568059179b922a32feb22a1e1bac2e969e6b51502b31626eabfa1`), `R` =
  `/Users/tranhien/CREDIT09-local-drafts/step32-execution`.

## 5. Questions of contract §F.2 item 6

- **Q-1 no.** The view shows no file access but `Path(__file__)`, the name `Path('unused-run-directory')` (§4), the
  work directories under `tmp_path` and the result files under the base folder; the children work in those directories
  (§3); `threadpoolctl` opens no file on macOS (§3).
- **Q-2 no.** No fixture is defined; the built-in fixtures are not `autouse`.
- **Q-3 no.** The only module-level path is `TREE_ROOT`, the tree of the copy.
- **Q-4 not used.** No node ID calls `splits.load_development` or `access_scan`.
- **Q-5 no.** The test reads no environment variable; each child gets the allow-list environment of the runner and
  reads only the names of it at start (P4-R3 §5); `threadpoolctl` writes one OpenMP setting in the test process at
  import, as scikit-learn already does (§3), neither a path nor a seed.
- **Q-6 no.** No `conftest` in the name list; `--noconftest` set.

No new question for the Owner.

## 6. Node-ID sets; the import-origin test first in each; functions in file order

`F` = `tests/test_models_s8_study.py`. A parametrised function is selected whole (§E). No process loads both boosters:
in run 1 no booster is fitted; in run 2 only XGBoost, in run 3 only LightGBM, in the test process and in its children.

- **Run 1** (neither booster): `tests/test_models_import_origin.py`, `F::test_result_labels_hold_no_numeric_character`,
  `F::test_difference_words_use_the_fixed_result_form`, `F::test_memory_band_follows_the_ratio_to_the_estimate`,
  `F::test_comparison_lines_use_the_fixed_forms`,
  `F::test_fold_train_holds_a_category_that_only_the_changed_minimum_makes_rare`,
  `F::test_logistic_regression_determinism_study`, `F::test_woe_logistic_regression_determinism_study`,
  `F::test_random_forest_determinism_study`.
- **Run 2** (XGBoost): `tests/test_models_import_origin.py`, `F::test_xgboost_determinism_study`.
- **Run 3** (LightGBM): `tests/test_models_import_origin.py`, `F::test_lightgbm_determinism_study`,
  `F::test_lightgbm_seed_with_more_fold_train_rows_than_the_bin_construction_sample`.

## 7. Exact commands (after the acceptance), run one after the other

Run 1:

```bash
/bin/bash <<'EOF'
C=/Users/tranhien/credit09-test-copies/11-9a474728c7e4
R=/Users/tranhien/CREDIT09-local-drafts/step32-execution
T=/Users/tranhien/CREDIT09-local-drafts/step32-contract-r7/tools-rev3
PY=/Users/tranhien/venvs/credit09-py312/bin/python
F=tests/test_models_s8_study.py
rm -f "$C/pytest-tmp/report.xml"
cd "$C/tree" && env -i HOME="$HOME" PATH=/usr/bin:/bin PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONDONTWRITEBYTECODE=1 GIT_CEILING_DIRECTORIES=/Users/tranhien/credit09-test-copies "$PY" -I -B -m pytest -c "$C/pytest-step32-empty.ini" --rootdir="$C/tree" --noconftest -p no:cacheprovider --import-mode=importlib --basetemp="$C/pytest-tmp" --junitxml="$C/pytest-tmp/report.xml" -q --tb=no -rN --disable-warnings tests/test_models_import_origin.py "$F::test_result_labels_hold_no_numeric_character" "$F::test_difference_words_use_the_fixed_result_form" "$F::test_memory_band_follows_the_ratio_to_the_estimate" "$F::test_comparison_lines_use_the_fixed_forms" "$F::test_fold_train_holds_a_category_that_only_the_changed_minimum_makes_rare" "$F::test_logistic_regression_determinism_study" "$F::test_woe_logistic_regression_determinism_study" "$F::test_random_forest_determinism_study" > /dev/null 2>&1; status=$?
case "$status" in 0) echo "pytest exit: zero";; 1) echo "pytest exit: one";; *) echo "pytest exit: other";; esac
"$PY" -I -B "$T/test_results_table_r7.py" "$C/pytest-tmp/report.xml" "$status" 2> "$C/table-stderr-1.txt"; tool=$?
case "$tool" in 0) echo "table tool exit: zero";; 2) echo "table tool exit: two";; *) echo "table tool exit: other - stop (OD32-12)";; esac
if [ ! -s "$C/table-stderr-1.txt" ]; then echo "table tool stderr: empty"; elif cmp -s "$C/table-stderr-1.txt" "$R/fixed-line-table-tool-r7.txt"; then echo "table tool stderr: the fixed line"; else echo "table tool stderr: other - stop (OD32-12)"; fi
k=0
for s in logistic-regression woe-logistic-regression random-forest; do
k=$((k+1))
echo "result file: $s"
"$PY" -I -B "$T/mask_numeric_r7.py" "$C/pytest-tmp/determinism-study-$s.txt" 2> "$C/mask-stderr-1-$k.txt"; mask=$?
case "$mask" in 0) echo "mask tool exit: zero";; 2) echo "mask tool exit: two";; *) echo "mask tool exit: other - stop (OD32-12)";; esac
if [ ! -s "$C/mask-stderr-1-$k.txt" ]; then echo "mask tool stderr: empty"; elif cmp -s "$C/mask-stderr-1-$k.txt" "$R/fixed-line-mask-tool-r7.txt"; then echo "mask tool stderr: the fixed line"; else echo "mask tool stderr: other - stop (OD32-12)"; fi
done
echo "tree: files $(find "$C/tree" -type f | wc -l | tr -d ' '), directories $(find "$C/tree" -type d | wc -l | tr -d ' '), symlinks $(find "$C/tree" -type l | wc -l | tr -d ' ')"
if [ -z "$(LC_ALL=C comm -3 <(cd "$C/tree" && find . -type f | sed 's|^\./||' | LC_ALL=C sort) <(tar -tf "$C/archive.tar" | sed '/\/$/d' | LC_ALL=C sort))" ]; then echo "tree names: as the archive"; else echo "tree names: differ - stop"; fi
EOF
```

Run 2:

```bash
/bin/bash <<'EOF'
C=/Users/tranhien/credit09-test-copies/11-9a474728c7e4
R=/Users/tranhien/CREDIT09-local-drafts/step32-execution
T=/Users/tranhien/CREDIT09-local-drafts/step32-contract-r7/tools-rev3
PY=/Users/tranhien/venvs/credit09-py312/bin/python
F=tests/test_models_s8_study.py
rm -f "$C/pytest-tmp/report.xml"
cd "$C/tree" && env -i HOME="$HOME" PATH=/usr/bin:/bin PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONDONTWRITEBYTECODE=1 GIT_CEILING_DIRECTORIES=/Users/tranhien/credit09-test-copies "$PY" -I -B -m pytest -c "$C/pytest-step32-empty.ini" --rootdir="$C/tree" --noconftest -p no:cacheprovider --import-mode=importlib --basetemp="$C/pytest-tmp" --junitxml="$C/pytest-tmp/report.xml" -q --tb=no -rN --disable-warnings tests/test_models_import_origin.py "$F::test_xgboost_determinism_study" > /dev/null 2>&1; status=$?
case "$status" in 0) echo "pytest exit: zero";; 1) echo "pytest exit: one";; *) echo "pytest exit: other";; esac
"$PY" -I -B "$T/test_results_table_r7.py" "$C/pytest-tmp/report.xml" "$status" 2> "$C/table-stderr-2.txt"; tool=$?
case "$tool" in 0) echo "table tool exit: zero";; 2) echo "table tool exit: two";; *) echo "table tool exit: other - stop (OD32-12)";; esac
if [ ! -s "$C/table-stderr-2.txt" ]; then echo "table tool stderr: empty"; elif cmp -s "$C/table-stderr-2.txt" "$R/fixed-line-table-tool-r7.txt"; then echo "table tool stderr: the fixed line"; else echo "table tool stderr: other - stop (OD32-12)"; fi
k=0
for s in xgboost; do
k=$((k+1))
echo "result file: $s"
"$PY" -I -B "$T/mask_numeric_r7.py" "$C/pytest-tmp/determinism-study-$s.txt" 2> "$C/mask-stderr-2-$k.txt"; mask=$?
case "$mask" in 0) echo "mask tool exit: zero";; 2) echo "mask tool exit: two";; *) echo "mask tool exit: other - stop (OD32-12)";; esac
if [ ! -s "$C/mask-stderr-2-$k.txt" ]; then echo "mask tool stderr: empty"; elif cmp -s "$C/mask-stderr-2-$k.txt" "$R/fixed-line-mask-tool-r7.txt"; then echo "mask tool stderr: the fixed line"; else echo "mask tool stderr: other - stop (OD32-12)"; fi
done
echo "tree: files $(find "$C/tree" -type f | wc -l | tr -d ' '), directories $(find "$C/tree" -type d | wc -l | tr -d ' '), symlinks $(find "$C/tree" -type l | wc -l | tr -d ' ')"
if [ -z "$(LC_ALL=C comm -3 <(cd "$C/tree" && find . -type f | sed 's|^\./||' | LC_ALL=C sort) <(tar -tf "$C/archive.tar" | sed '/\/$/d' | LC_ALL=C sort))" ]; then echo "tree names: as the archive"; else echo "tree names: differ - stop"; fi
EOF
```

Run 3:

```bash
/bin/bash <<'EOF'
C=/Users/tranhien/credit09-test-copies/11-9a474728c7e4
R=/Users/tranhien/CREDIT09-local-drafts/step32-execution
T=/Users/tranhien/CREDIT09-local-drafts/step32-contract-r7/tools-rev3
PY=/Users/tranhien/venvs/credit09-py312/bin/python
F=tests/test_models_s8_study.py
rm -f "$C/pytest-tmp/report.xml"
cd "$C/tree" && env -i HOME="$HOME" PATH=/usr/bin:/bin PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONDONTWRITEBYTECODE=1 GIT_CEILING_DIRECTORIES=/Users/tranhien/credit09-test-copies "$PY" -I -B -m pytest -c "$C/pytest-step32-empty.ini" --rootdir="$C/tree" --noconftest -p no:cacheprovider --import-mode=importlib --basetemp="$C/pytest-tmp" --junitxml="$C/pytest-tmp/report.xml" -q --tb=no -rN --disable-warnings tests/test_models_import_origin.py "$F::test_lightgbm_determinism_study" "$F::test_lightgbm_seed_with_more_fold_train_rows_than_the_bin_construction_sample" > /dev/null 2>&1; status=$?
case "$status" in 0) echo "pytest exit: zero";; 1) echo "pytest exit: one";; *) echo "pytest exit: other";; esac
"$PY" -I -B "$T/test_results_table_r7.py" "$C/pytest-tmp/report.xml" "$status" 2> "$C/table-stderr-3.txt"; tool=$?
case "$tool" in 0) echo "table tool exit: zero";; 2) echo "table tool exit: two";; *) echo "table tool exit: other - stop (OD32-12)";; esac
if [ ! -s "$C/table-stderr-3.txt" ]; then echo "table tool stderr: empty"; elif cmp -s "$C/table-stderr-3.txt" "$R/fixed-line-table-tool-r7.txt"; then echo "table tool stderr: the fixed line"; else echo "table tool stderr: other - stop (OD32-12)"; fi
k=0
for s in lightgbm lightgbm-bin-construction-sample; do
k=$((k+1))
echo "result file: $s"
"$PY" -I -B "$T/mask_numeric_r7.py" "$C/pytest-tmp/determinism-study-$s.txt" 2> "$C/mask-stderr-3-$k.txt"; mask=$?
case "$mask" in 0) echo "mask tool exit: zero";; 2) echo "mask tool exit: two";; *) echo "mask tool exit: other - stop (OD32-12)";; esac
if [ ! -s "$C/mask-stderr-3-$k.txt" ]; then echo "mask tool stderr: empty"; elif cmp -s "$C/mask-stderr-3-$k.txt" "$R/fixed-line-mask-tool-r7.txt"; then echo "mask tool stderr: the fixed line"; else echo "mask tool stderr: other - stop (OD32-12)"; fi
done
echo "tree: files $(find "$C/tree" -type f | wc -l | tr -d ' '), directories $(find "$C/tree" -type d | wc -l | tr -d ' '), symlinks $(find "$C/tree" -type l | wc -l | tr -d ' ')"
if [ -z "$(LC_ALL=C comm -3 <(cd "$C/tree" && find . -type f | sed 's|^\./||' | LC_ALL=C sort) <(tar -tf "$C/archive.tar" | sed '/\/$/d' | LC_ALL=C sort))" ]; then echo "tree names: as the archive"; else echo "tree names: differ - stop"; fi
EOF
```

Each block is given to `/bin/bash` as a quoted here-document, its text unchanged (D-4 (a)); the blocks are those of
P5-R2 §7 with `C` set to copy 11, `F` set to the new file, its node IDs, and the result files
`determinism-study-<stem>.txt`. The console output of pytest is discarded and never shown; the report is never opened
directly; the standard-error files are never shown. Each run is started in the background of the implementer's session
and its output read when it ends.

## 8. Expected results (fixed before any run; never changed after a result)

The expectations of the checks are those of `pha6-record-draft-01.md` §4 (SHA-256
`9ebbe8b34617d58f98d3815c2ac3d0460190aae048bf27bfc8ffcaa931c6916b`), accepted by the Owner at 22:52 (R-P6-1 (a)).

**Under the registered expectations** (every check line `pass`):

- **Run 1:** 24 rows, pytest exit zero: A the import-origin test; B
  `test_result_labels_hold_no_numeric_character`; C to K `test_difference_words_use_the_fixed_result_form` (nine
  cases); L to S `test_memory_band_follows_the_ratio_to_the_estimate` (eight cases); T
  `test_comparison_lines_use_the_fixed_forms`; U `test_fold_train_holds_a_category_that_only_the_changed_minimum_makes_rare`;
  V the LR study; W the LR + WOE study; X the RF study; each `passed`; total line
  `total: passed X, failed none, error none, skipped none`.
- **Run 2:** 2 rows, pytest exit zero, both `passed`; total line `total: passed B, failed none, error none, skipped none`.
- **Run 3:** 3 rows, pytest exit zero, each `passed`; total line `total: passed C, failed none, error none, skipped none`.
- Each run then shows `table tool exit: zero` and `table tool stderr: empty`; for each result file `mask tool exit:
  zero`, `mask tool stderr: empty` and its lines, unchanged by the mask; then `tree: files 59, directories 9,
  symlinks 0` and `tree names: as the archive`.

**Result files.** Line counts: `logistic-regression` 26, `woe-logistic-regression` 26, `random-forest` 52, `xgboost`
52, `lightgbm` 52, `lightgbm-bin-construction-sample` 7. For each setting `<L>` with every check, in this order, where
`<D>` is `identical` or `largest difference exponent: <words>`, `<Y>` is `yes` or `no`, and `<B>` a band letter:

```text
<L>, check one, twice in one process: pass
<L>, check one, twice in one process: identical
<L>, check one, twice in one process: above the limit: no
<L>, check two, two processes with eight threads: pass
<L>, check two, two processes with eight threads: identical
<L>, check two, two processes with eight threads: above the limit: no
<L>, check two, two processes with eight threads, first process, as the child reports it: peak memory band: <B>
<L>, check two, two processes with eight threads, first process, as the parent sees it: peak memory band: <B>
<L>, check two, two processes with eight threads, second process, as the child reports it: peak memory band: <B>
<L>, check two, two processes with eight threads, second process, as the parent sees it: peak memory band: <B>
<L>, check three, one thread against eight threads: pass
<L>, check three, one thread against eight threads: <D>
<L>, check three, one thread against eight threads: above the limit: <Y>
<L>, check four a, the validation rows in another order at prediction: pass
<L>, check four a, the validation rows in another order at prediction: identical
<L>, check four a, the validation rows in another order at prediction: above the limit: no
<L>, check four b, the fold-train rows in another order: pass
<L>, check four b, the fold-train rows in another order: <D>
<L>, check four b, the fold-train rows in another order: above the limit: <Y>
<L>, check five, only the estimator seed changed: pass
<L>, check five, only the estimator seed changed: <D>
<L>, check five, only the estimator seed changed: above the limit: <Y>
<L>, check five, the same rows reach every fitted step: pass
<L>, check six, the preprocessing changed: pass
<L>, check six, the preprocessing changed: largest difference exponent: <words>
<L>, check six, the preprocessing changed: above the limit: <Y>
```

Check five gives `identical` and `above the limit: no` for `logistic regression, library defaults`, `logistic
regression on woe`, `xgboost, library defaults, both shares at one`, `lightgbm, library defaults, both shares at one`
and the S-i setting, and `largest difference exponent: <words>` for the others. The settings, in file order:
`logistic regression, library defaults`; `logistic regression on woe`; `random forest, library defaults`, `random
forest, float leaf share and float row share`; `xgboost, library defaults, both shares at one`, `xgboost, both shares
below one`; `lightgbm, library defaults, both shares at one`, `lightgbm, both shares below one`; and in the last file
`lightgbm, library defaults, both shares at one, more fold-train rows than the bin construction sample`, with the three
lines of check one, the three of check five and the fitted-step line only.

**Predicted `[I]`, stated before any run** (record draft 01 §4):

- Run 1: as registered, or row X `failed` because `random forest, float leaf share and float row share` reads, in check
  one or check two or both, `fail`, `largest difference exponent: <minus seventeen to minus fifteen>` and `above the
  limit: no` (CF-P5-1); then pytest exit one and `total: passed W, failed A, error none, skipped none`.
- Run 2: as registered.
- Run 3: row C `failed`, pytest exit one, `total: passed B, failed A, error none, skipped none`; in
  `lightgbm-bin-construction-sample` check five reads `fail`, a difference exponent and `above the limit: yes`
  (CF-P5-3), check one and the fitted-step line `pass`.
- Every peak memory band `G`. Check three, check four b and the difference exponents of checks five and six as in the
  record draft 01 §4 table.

Any other failed or errored row, a result file missing, a check line `fail` with no comparison lines, or a line outside
the forms above is outside these expectations and is BLOCKED for the Owner.

**Map to M8 (contract §D):** checks 1 to 6 run and recorded with their expectations unchanged; the LightGBM question of
§17.2 answered at Pha 5 (P5-R2 run 3 row C; G-P5-3); BLOCKED when a check cannot be run (a check line `fail` with no
comparison lines, or its result file missing); a result other than the registered expectation is recorded and goes to
the Owner (§17.2), and S8 stays AWAITING EVIDENCE. The gate line G-P6 is the Owner's.

## 9. PASS rule and stops

As P5-R2 §9:

- As registered for these runs when each shows pytest exit zero, its import-origin row first and passed, every other
  row passed, the total line as expected, the table tool exit zero with an empty standard error, every result file
  shown with the mask tool exit zero, an empty standard error and its expected lines, and the tree unchanged.
- A failed or errored row: recorded by its row only (no message is ever shown); its result lines go to the Owner.
- The import-origin row failed, or pytest exit "other" in run 1: stop before run 2 and report.
- Pytest exit "other" in run 2 or run 3: recorded by its word and the Owner decides; run 3 is not started after an
  "other" in run 2 before the Owner decides.
- A run that ends "pytest exit: one" only because of failed study rows, its import-origin row passed, does not stop
  the next run.
- Under OD32-12 and the Owner's rule of 22:59 +07 (2026-10-26), a table tool or mask tool exit other than zero and two,
  or a standard error other than its fixed line, stops the work before anything is rerun; only the exit word is
  reported. A mask tool exit two with its fixed line means that the result file is missing or unreadable: recorded,
  BLOCKED for its study, and the Owner decides. An error of the permission classifier is an unexpected output too
  (CL-1).
- "tree names: differ - stop" stops the work.
- No expectation or tolerance is changed after a result; no run is rerun without the Owner's word.

**Known risks `[UNVERIFIED]`:** the run time (the RF fits of 500 trees, check three on one thread, and the S-i fold of
240 000 fold-train rows); a booster without a confirmed stop on these synthetic rows (its check lines would read `fail`
with no comparison lines); files that a library might leave in a child's work directory (inside `$C/pytest-tmp`, not
checked by the test).

## 10. Safety

No data is read: every row is synthetic and built in memory; no path under `data/`, `artifacts/` or `docs/` exists in
the copy; no test imports `src/pipeline/splits.py` or `src/loading.py`; no file of the repository is opened by the runs;
no test of the repository runs; every file the runs write is inside `$C`; no git command runs in the copy; nothing in
the copy is read with `cat` or `grep`.
