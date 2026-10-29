# STEP 3.2 — Pha 5 proof P5-R: the library-check tests in copy 09 (draft 01)

**Status:** for the Owner's acceptance (contract §E; plan §2). Written by the implementer on 2026-10-27 at 19:55 +07
(`date` before the write: 19:54:58), in the session "Step 3.2 pha 5", under the Owner's messages headed "Owner, 19:45
NGÀY 27/10/2026" and "Owner, 19:51 NGÀY 27/10/2026". Nothing of it has been run. A run without the Owner's acceptance
line naming the SHA-256 of this file is BLOCKED.

**Commit and version.** The runs run on copy 09, made from commit `72891262662f1abf22508fd14fc24c5879586ffd` (the fix of
R-P5-1 (b), parent `7b77c5fc491de026c029b3de5b5ceeb15ffdaabb`), under protocol version 6. Gate M7 rests on the runs of
this proof, on one commit and one protocol version.

## 1. M1 and the copy

M1 at `7289126` (2026-10-27, about 19:47 +07, contract §D form): `git rev-parse --abbrev-ref HEAD` `step-3-2-models`;
`git rev-parse HEAD` `72891262662f1abf22508fd14fc24c5879586ffd`; `git show <ref>:<path>` for `main`,
`91b7e3eb0f1ef35783df253f50ce9765857a9641` and `7289126…`, each exit zero: protocol
`7ae0707f895f39dee4e4ec8e5c3b92bafac28c6c583750fa7875205f65490fb3` and PHASE 3 plan
`6129aaa83342671766876ceb6ac93f5d0e2b8568fd41621b8bd0345efa77aade` at all three; §17 the same at all three
(`e711412227488fb621778ee6eb168a1a998ee08e3e6fbfb70513710bb2246163`); latest §17 row version 6, register SHA-256 equal
to the protocol. PASS. The `rtk` hook check of turn 2 of the session (about 19:36 +07, `wc -l` on two files, own
command) ended with `267 total`; it was not repeated in this turn.

`C` = `/Users/tranhien/credit09-test-copies/09-72891262662f`, made at about 19:53 +07 from commit
`72891262662f1abf22508fd14fc24c5879586ffd` by `git archive --format=tar -o $C/archive.tar <commit> src tests`, run from
the repository root.

| Item | Value |
|---|---|
| `archive.tar` | SHA-256 `c256cbbc2d32ebca57c6f0b081fb7812a2550c874c449290f3cf3158c84d65ec` |
| `name-list.txt` (`tar -tf`) | SHA-256 `163667495ade3bb9de973337e7b02beecf38094cc92e59453d2d787679d4489a`; kept also as `pha5-name-list-09-72891262662f.txt` in `step32-execution/`. From the tar headers: 66 entries, 58 regular files, 8 directories, no symlink, hard link or other member type; the name list equals the header names in order; no path outside `src/` and `tests/`; no `conftest`. Against the name list of copy 08 (its SHA-256 `b31a8318f274d646222d271bbb45ea1c3414a3f9be3d20042c1647771c6fa77c` checked first; 65 entries): exactly one name added, `tests/test_models_library_checks.py`; none missing. Extracted without waiting under N-P2-2 (a), every expectation of the Owner's message of 19:45 met |
| `pytest-step32-empty.ini` | SHA-256 `8250d20f42b419af40706490ead78aabab9feba93eab09a3f626e3de5256e1f4` (P0-17), copied with `cp -n` from copy 08 |
| `tree/` | extracted with `mkdir $C/tree` and `tar -xf $C/archive.tar -C $C/tree`; 58 files, 9 directories with `tree/` itself, no symlink; names as the archive |
| against copy 08 | SHA-256 compared file by file, no content shown: 57 files byte-equal; one new file, `tests/test_models_library_checks.py`, SHA-256 `815b81df44de857fdab8163c2913add9cabe0294ebfefca1e44eec18d65e82b3` (F2 of `commit-set-pha5-draft-01.md`) |

No git, `cat` or `grep` command ran in the copy; the comparisons hashed files with Python.

## 2. Tests under U-3

The eleven files marked by the Owner (OD32-10) are in the tree and in no node-ID set below; none was read. No function
of `tests/test_models_library_checks.py` is under U-3 unless the Owner answers "yes" to the question of §5.

## 3. Import closure and fixtures, through the structure view

Tool: `structure_view_r7.py` of `step32-contract-r7/tools-rev3/`, run from `$C/tree` under `/bin/bash` with `s=$?` right
after the call; one call, full mode, exit zero, standard error empty (`$C/sv-stderr-1.txt`, tested with `[ -s ]`, never
shown).

| # | File | Mode | Result |
|---|---|---|---|
| 1 | `tests/test_models_library_checks.py` (copy 09) | full | module-level statements (A to BP): one docstring expression, 15 imports, one assignment and one `if` (the tree root on `sys.path`), 3 imports, 14 assignments, one class, 32 functions; imports at import time: `math`, `sys`, `time`, `warnings`, `importlib.metadata`, `pathlib.Path`, `numpy`, `pandas`, `pytest`, `optuna.create_study`, `optuna.distributions` (`CategoricalDistribution`, `FloatDistribution`, `IntDistribution`), `optuna.pruners.NopPruner`, `optuna.samplers` (`RandomSampler`, `TPESampler`), `optuna.trial.TrialState`, `sklearn.preprocessing.KBinsDiscretizer`, `src.models.artifacts`, `src.models.fold_procedure`, `src.models.pipeline_onehot` (`LINEAR`, `TREE`, `OneHotPreprocessor`), `src.models.pipeline_woe.ALL`; no import in a function; calls at import time: `Path().resolve`, `Path`, `str`, `sys.path.insert`; file-access calls: at import time `pathlib.Path(__file__)`, in a function `path.write_text(<str>.join() + '\n', encoding='utf-<N>')`; process and environment calls: none |

- The view lists, among the calls in functions, `metadata.version` (the installed version of a distribution),
  `fold_procedure.xgboost_classifier` and `fold_procedure.lightgbm_classifier`; the booster libraries are imported only
  inside those two functions of `src/models/fold_procedure.py` (view of P3-R2 §3), so a test process loads a booster
  only when one of its tests calls them (§6).
- Byte-equal to copy 08, so their views are those of the earlier proofs: `src/models/artifacts.py` (view 3 of P4-R,
  `pha4-proof-tests-copy06-draft-01.md`); `src/__init__.py` and `src/pipeline/__init__.py` (views 5 and 6 of P4-R); and,
  through P3-R2 §3 (`pha3-proof-tests-copy05-draft-01.md`), `src/models/__init__.py`, `tests/__init__.py`,
  `src/models/pipeline_common.py`, `src/models/pipeline_onehot.py`, `src/models/pipeline_woe.py`,
  `src/models/fold_procedure.py` and `tests/test_models_import_origin.py`.
- Import closure of every node ID: the test file, `tests/test_models_import_origin.py` and the `src.models` modules
  above; `src/pipeline/splits.py` and `src/loading.py` are not in it (the test file imports neither, and none of the
  modules above imports them at import time).
- Fixtures: none defined, none `autouse`; no `conftest.py`, `--noconftest` set. Built-in fixture requested:
  `tmp_path_factory` (only `getbasetemp()`, which is `$C/pytest-tmp`); `pytest.raises` is used as a context manager.
- The `sys.path.insert` puts `$C/tree` first on `sys.path` (D-P1-2 (a)).
- Third-party libraries are loaded from `/Users/tranhien/venvs/credit09-py312`, read only. Optuna studies use its
  in-memory storage; the forests and boosters run threads, not processes; no test starts a process.

## 4. Paths, writes, processes, git

- The only files a test writes are its own result files, directly in the pytest base folder:
  `$C/pytest-tmp/library-check-<stem>.txt`, one per check, the stems of §8; there is no glob; all data are built in
  memory. `test_result_lines_use_the_fixed_forms` writes no file.
- `test_library_versions_are_the_pinned_versions` reads, through `importlib.metadata.version`, the installed metadata
  of six distributions in the interpreter's environment (`scikit-learn`, `xgboost`, `lightgbm`, `optuna`, `pandas`,
  `numpy`), read only; see Q-1 in §5.
- During a run the writes are inside `$C/pytest-tmp/` (cleared by pytest at the start of each run), and the files
  `$C/table-stderr-1.txt` to `-3.txt` and `$C/mask-stderr-<run>-<k>.txt`. Nothing is written in `$C/tree`; each block
  checks afterwards that it holds 58 files, 9 directories, no symlink and the names of the archive.
- No test runs git; no git command runs in the copy; `GIT_CEILING_DIRECTORIES` is set.
- Nothing in the copy is read with `cat` or `grep`: the JUnit report only through `test_results_table_r7.py`, the result
  files only through `mask_numeric_r7.py`, each standard-error file tested with `[ -s ]` and compared with `cmp -s`
  against `$R/fixed-line-table-tool-r7.txt` (SHA-256 `81b272ebe1f6c8b30fd10c8d842632b68fe5954fbd916f547d5d229510e6abff`)
  or `$R/fixed-line-mask-tool-r7.txt` (SHA-256 `f91b31a915d568059179b922a32feb22a1e1bac2e969e6b51502b31626eabfa1`),
  `R` = `/Users/tranhien/CREDIT09-local-drafts/step32-execution`.

## 5. Questions of contract §F.2 item 6

- **Q-1, for `test_library_versions_are_the_pinned_versions` only: for the Owner.** The function reads the installed
  metadata of the six distributions of §4 in `/Users/tranhien/venvs/credit09-py312`, outside the copy's tree and the
  pytest base folder, read only; it is the environment from which every run already loads these libraries, and the
  function opens no other path. A "yes" sends this function to U-3: proof draft 02 then removes it from run 1, whose
  table loses one row. **Q-1 for every other function: no** (the view shows no file access but `Path(__file__)` and
  the write of the result file in the pytest base folder).
- **Q-2 no.** No fixture is defined; `tmp_path_factory` is not `autouse`.
- **Q-3 no.** The only module-level path is `TREE_ROOT`, the tree of the copy.
- **Q-4 not used.** The tests call neither `splits.load_development` nor `access_scan`.
- **Q-5 no.** The test file reads no environment variable; the view lists no process or environment call.
- **Q-6 no.** No `conftest` in the name list; `--noconftest` set.

## 6. Node-ID sets; the import-origin test first in each; functions in file order

`F` = `tests/test_models_library_checks.py`. No process loads both boosters.

- **Run 1** (neither booster): `tests/test_models_import_origin.py` and 13 functions of `F`:
  `test_result_lines_use_the_fixed_forms`, `test_library_versions_are_the_pinned_versions`,
  `test_optuna_suggestions_follow_the_registered_search_spaces`,
  `test_optuna_log_and_integer_suggestions_sample_their_registered_scale`,
  `test_optuna_caught_failure_marks_the_trial_failed_and_the_study_continues`,
  `test_optuna_exception_outside_catch_stops_the_study`,
  `test_optuna_callback_sees_failed_trials_and_its_stop_starts_no_new_trial`,
  `test_optuna_time_limit_starts_no_new_trial_and_never_stops_a_running_one`,
  `test_random_forest_float_leaf_share_with_bootstrap_and_float_max_samples`,
  `test_quantile_binning_with_repeated_quantile_edges_reports_fewer_bins`,
  `test_logistic_regression_coefficients_map_to_the_source_predictors`,
  `test_woe_logistic_regression_coefficients_map_to_the_selected_predictors`,
  `test_random_forest_impurity_importance_maps_to_the_source_predictors`.
- **Run 2** (XGBoost): `tests/test_models_import_origin.py` and `F::test_xgboost_total_gain_maps_to_the_source_predictors`.
- **Run 3** (LightGBM): `tests/test_models_import_origin.py` and, in file order,
  `F::test_lightgbm_leaf_minimum_counts_the_bagged_rows_of_each_tree`,
  `F::test_lightgbm_seed_and_the_bin_construction_sample`, `F::test_lightgbm_gain_maps_to_the_source_predictors`.

## 7. Exact commands (after the acceptance), run one after the other

Run 1:

```bash
/bin/bash <<'EOF'
C=/Users/tranhien/credit09-test-copies/09-72891262662f
R=/Users/tranhien/CREDIT09-local-drafts/step32-execution
T=/Users/tranhien/CREDIT09-local-drafts/step32-contract-r7/tools-rev3
PY=/Users/tranhien/venvs/credit09-py312/bin/python
F=tests/test_models_library_checks.py
rm -f "$C/pytest-tmp/report.xml"
cd "$C/tree" && env -i HOME="$HOME" PATH=/usr/bin:/bin PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONDONTWRITEBYTECODE=1 GIT_CEILING_DIRECTORIES=/Users/tranhien/credit09-test-copies "$PY" -I -B -m pytest -c "$C/pytest-step32-empty.ini" --rootdir="$C/tree" --noconftest -p no:cacheprovider --import-mode=importlib --basetemp="$C/pytest-tmp" --junitxml="$C/pytest-tmp/report.xml" -q --tb=no -rN --disable-warnings tests/test_models_import_origin.py "$F::test_result_lines_use_the_fixed_forms" "$F::test_library_versions_are_the_pinned_versions" "$F::test_optuna_suggestions_follow_the_registered_search_spaces" "$F::test_optuna_log_and_integer_suggestions_sample_their_registered_scale" "$F::test_optuna_caught_failure_marks_the_trial_failed_and_the_study_continues" "$F::test_optuna_exception_outside_catch_stops_the_study" "$F::test_optuna_callback_sees_failed_trials_and_its_stop_starts_no_new_trial" "$F::test_optuna_time_limit_starts_no_new_trial_and_never_stops_a_running_one" "$F::test_random_forest_float_leaf_share_with_bootstrap_and_float_max_samples" "$F::test_quantile_binning_with_repeated_quantile_edges_reports_fewer_bins" "$F::test_logistic_regression_coefficients_map_to_the_source_predictors" "$F::test_woe_logistic_regression_coefficients_map_to_the_selected_predictors" "$F::test_random_forest_impurity_importance_maps_to_the_source_predictors" > /dev/null 2>&1; status=$?
case "$status" in 0) echo "pytest exit: zero";; 1) echo "pytest exit: one";; *) echo "pytest exit: other";; esac
"$PY" -I -B "$T/test_results_table_r7.py" "$C/pytest-tmp/report.xml" "$status" 2> "$C/table-stderr-1.txt"; tool=$?
case "$tool" in 0) echo "table tool exit: zero";; 2) echo "table tool exit: two";; *) echo "table tool exit: other - stop (OD32-12)";; esac
if [ ! -s "$C/table-stderr-1.txt" ]; then echo "table tool stderr: empty"; elif cmp -s "$C/table-stderr-1.txt" "$R/fixed-line-table-tool-r7.txt"; then echo "table tool stderr: the fixed line"; else echo "table tool stderr: other - stop (OD32-12)"; fi
k=0
for s in library-versions optuna-search-spaces optuna-scales optuna-caught-failure optuna-uncaught-exception optuna-callback-stop optuna-time-limit random-forest-leaf-share quantile-binning importance-logistic-regression importance-woe-logistic-regression importance-random-forest; do
k=$((k+1))
echo "result file: $s"
"$PY" -I -B "$T/mask_numeric_r7.py" "$C/pytest-tmp/library-check-$s.txt" 2> "$C/mask-stderr-1-$k.txt"; mask=$?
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
C=/Users/tranhien/credit09-test-copies/09-72891262662f
R=/Users/tranhien/CREDIT09-local-drafts/step32-execution
T=/Users/tranhien/CREDIT09-local-drafts/step32-contract-r7/tools-rev3
PY=/Users/tranhien/venvs/credit09-py312/bin/python
F=tests/test_models_library_checks.py
rm -f "$C/pytest-tmp/report.xml"
cd "$C/tree" && env -i HOME="$HOME" PATH=/usr/bin:/bin PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONDONTWRITEBYTECODE=1 GIT_CEILING_DIRECTORIES=/Users/tranhien/credit09-test-copies "$PY" -I -B -m pytest -c "$C/pytest-step32-empty.ini" --rootdir="$C/tree" --noconftest -p no:cacheprovider --import-mode=importlib --basetemp="$C/pytest-tmp" --junitxml="$C/pytest-tmp/report.xml" -q --tb=no -rN --disable-warnings tests/test_models_import_origin.py "$F::test_xgboost_total_gain_maps_to_the_source_predictors" > /dev/null 2>&1; status=$?
case "$status" in 0) echo "pytest exit: zero";; 1) echo "pytest exit: one";; *) echo "pytest exit: other";; esac
"$PY" -I -B "$T/test_results_table_r7.py" "$C/pytest-tmp/report.xml" "$status" 2> "$C/table-stderr-2.txt"; tool=$?
case "$tool" in 0) echo "table tool exit: zero";; 2) echo "table tool exit: two";; *) echo "table tool exit: other - stop (OD32-12)";; esac
if [ ! -s "$C/table-stderr-2.txt" ]; then echo "table tool stderr: empty"; elif cmp -s "$C/table-stderr-2.txt" "$R/fixed-line-table-tool-r7.txt"; then echo "table tool stderr: the fixed line"; else echo "table tool stderr: other - stop (OD32-12)"; fi
k=0
for s in importance-xgboost; do
k=$((k+1))
echo "result file: $s"
"$PY" -I -B "$T/mask_numeric_r7.py" "$C/pytest-tmp/library-check-$s.txt" 2> "$C/mask-stderr-2-$k.txt"; mask=$?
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
C=/Users/tranhien/credit09-test-copies/09-72891262662f
R=/Users/tranhien/CREDIT09-local-drafts/step32-execution
T=/Users/tranhien/CREDIT09-local-drafts/step32-contract-r7/tools-rev3
PY=/Users/tranhien/venvs/credit09-py312/bin/python
F=tests/test_models_library_checks.py
rm -f "$C/pytest-tmp/report.xml"
cd "$C/tree" && env -i HOME="$HOME" PATH=/usr/bin:/bin PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONDONTWRITEBYTECODE=1 GIT_CEILING_DIRECTORIES=/Users/tranhien/credit09-test-copies "$PY" -I -B -m pytest -c "$C/pytest-step32-empty.ini" --rootdir="$C/tree" --noconftest -p no:cacheprovider --import-mode=importlib --basetemp="$C/pytest-tmp" --junitxml="$C/pytest-tmp/report.xml" -q --tb=no -rN --disable-warnings tests/test_models_import_origin.py "$F::test_lightgbm_leaf_minimum_counts_the_bagged_rows_of_each_tree" "$F::test_lightgbm_seed_and_the_bin_construction_sample" "$F::test_lightgbm_gain_maps_to_the_source_predictors" > /dev/null 2>&1; status=$?
case "$status" in 0) echo "pytest exit: zero";; 1) echo "pytest exit: one";; *) echo "pytest exit: other";; esac
"$PY" -I -B "$T/test_results_table_r7.py" "$C/pytest-tmp/report.xml" "$status" 2> "$C/table-stderr-3.txt"; tool=$?
case "$tool" in 0) echo "table tool exit: zero";; 2) echo "table tool exit: two";; *) echo "table tool exit: other - stop (OD32-12)";; esac
if [ ! -s "$C/table-stderr-3.txt" ]; then echo "table tool stderr: empty"; elif cmp -s "$C/table-stderr-3.txt" "$R/fixed-line-table-tool-r7.txt"; then echo "table tool stderr: the fixed line"; else echo "table tool stderr: other - stop (OD32-12)"; fi
k=0
for s in lightgbm-leaf-minimum lightgbm-bin-sample-seed importance-lightgbm; do
k=$((k+1))
echo "result file: $s"
"$PY" -I -B "$T/mask_numeric_r7.py" "$C/pytest-tmp/library-check-$s.txt" 2> "$C/mask-stderr-3-$k.txt"; mask=$?
case "$mask" in 0) echo "mask tool exit: zero";; 2) echo "mask tool exit: two";; *) echo "mask tool exit: other - stop (OD32-12)";; esac
if [ ! -s "$C/mask-stderr-3-$k.txt" ]; then echo "mask tool stderr: empty"; elif cmp -s "$C/mask-stderr-3-$k.txt" "$R/fixed-line-mask-tool-r7.txt"; then echo "mask tool stderr: the fixed line"; else echo "mask tool stderr: other - stop (OD32-12)"; fi
done
echo "tree: files $(find "$C/tree" -type f | wc -l | tr -d ' '), directories $(find "$C/tree" -type d | wc -l | tr -d ' '), symlinks $(find "$C/tree" -type l | wc -l | tr -d ' ')"
if [ -z "$(LC_ALL=C comm -3 <(cd "$C/tree" && find . -type f | sed 's|^\./||' | LC_ALL=C sort) <(tar -tf "$C/archive.tar" | sed '/\/$/d' | LC_ALL=C sort))" ]; then echo "tree names: as the archive"; else echo "tree names: differ - stop"; fi
EOF
```

Each block is given to `/bin/bash` as a quoted here-document, its text unchanged (D-4 (a)); the pytest command, the
table tool and the tree checks are those of P4-R3 §7 and the mask-tool lines those of P3-R2 §7, with `C` set to copy
09, the node IDs of §6, a loop over the result files of the run and one standard-error file per mask call. The console
output of pytest is discarded and never shown; the report is never opened directly; the standard-error files are never
shown. Each run is started in the background of the implementer's session and its output read when it ends.

## 8. Expected results (fixed before any run; never changed after a result)

**Expected under the registered behaviour** (every behaviour line "as registered: yes"):

- **Run 1:** 14 rows, pytest exit zero: A the import-origin test, then B to N the 13 functions in the order of §6, each
  `passed`; total line `total: passed N, failed none, error none, skipped none`.
- **Run 2:** 2 rows, pytest exit zero: A the import-origin test, B the XGBoost function, both `passed`; total line
  `total: passed B, failed none, error none, skipped none`.
- **Run 3:** 4 rows, pytest exit zero: A the import-origin test, B the leaf-minimum function, C the seed function, D the
  gain function, each `passed`; total line `total: passed D, failed none, error none, skipped none`.
- Each run then shows `table tool exit: zero` and `table tool stderr: empty`; for each result file `mask tool exit:
  zero`, `mask tool stderr: empty` and its lines below, unchanged by the mask; then `tree: files 58, directories 9,
  symlinks 0` and `tree names: as the archive`.

Result lines expected, each file in the order of its run:

```text
library versions as pinned: pass
library versions, each installed version equals its pinned version: as registered: yes
optuna, the registered search spaces under the registered sampler: pass
optuna, every suggestion is recorded with its registered distribution: as registered: yes
optuna, every float suggestion lies within its bounds: as registered: yes
optuna, every integer suggestion is a whole number within its bounds: as registered: yes
optuna, every categorical suggestion is one of its choices: as registered: yes
optuna, the log and integer suggestions of the start-up sampler: pass
optuna, a log-uniform float suggestion is drawn on the log scale within its bounds: as registered: yes
optuna, a log-uniform integer suggestion is drawn on the log scale and rounded within its bounds: as registered: yes
optuna, a uniform integer suggestion is rounded within its bounds and reaches both of them: as registered: yes
optuna, a failed trial under catch: pass
optuna, a caught exception marks its trial failed and the study goes on: as registered: yes
optuna, with failed trials no more trials start than the trial limit: as registered: yes
optuna, an exception outside catch: pass
optuna, an exception outside catch marks its trial failed and stops the study: as registered: yes
optuna, a stop requested by a callback: pass
optuna, a callback receives every finished trial, failed ones included: as registered: yes
optuna, a stop requested by a callback starts no further trial: as registered: yes
optuna, the time limit of a study: pass
optuna, a trial running when the time limit passes ends normally: as registered: yes
optuna, no trial starts after the time limit has passed: as registered: yes
random forest, a float leaf share with bootstrap and a float max_samples: pass
random forest, a float leaf share is taken of the fit rows and rounded up: as registered: yes
random forest, a float max_samples draws that share of the fit rows for each tree: as registered: yes
random forest, every leaf holds at least the leaf minimum of the distinct rows drawn for its tree: as registered: yes
quantile binning with repeated quantile edges: pass
quantile binning, repeated quantile edges are removed and fewer bins than requested are reported: as registered: yes
quantile binning, every fold-train value falls into one of the reported bins: as registered: yes
quantile binning, a constant column gives a single bin: as registered: yes
logistic regression, coefficients by source predictor: pass
logistic regression, the coefficients of class one follow the columns of the fitted matrix and sum by the column map to their source predictors: as registered: yes
logistic regression on woe, coefficients by selected predictor: pass
logistic regression on woe, one coefficient per selected predictor in column-map order, negative for an informative predictor: as registered: yes
random forest, impurity importance by source predictor: pass
random forest, the impurity importances follow the columns of the fitted matrix and sum by the column map to their source predictors: as registered: yes
```

Run 2:

```text
xgboost, total gain by source predictor: pass
xgboost, total gain is given for every column used in a split of the fitted matrix and sums by the column map to its source predictors: as registered: yes
```

Run 3:

```text
lightgbm, min_child_samples under bagging with subsample_freq: pass
lightgbm, bagging draws a part of the fit rows for each tree: as registered: yes
lightgbm, every leaf holds at least the leaf minimum of the rows bagged for its tree: as registered: yes
lightgbm, with class weights every leaf still holds at least the leaf minimum of rows: as registered: yes
lightgbm, with every row weighted alike the leaf minimum still counts rows and the trees are unchanged: as registered: yes
lightgbm, the seed and the bin construction sample: pass
lightgbm, the same seed twice gives identical predictions: as registered: yes
lightgbm, with both shares at one and every row in the bin construction sample, a changed seed leaves the predictions unchanged: as registered: yes
lightgbm, with both shares at one and more rows than the bin construction sample, a changed seed leaves the predictions unchanged: as registered: yes
lightgbm, gain by source predictor: pass
lightgbm, gain follows the columns of the fitted matrix and sums by the column map to its source predictors: as registered: yes
```

**Lines that may read "as registered: no", stated before any run** (assumptions of `pha5-record-draft-01.md` §8):

| Assumption | Line that would read "no" | Row and total line of run 3 then | Effect |
|---|---|---|---|
| A-1 `leaf_count` in the LightGBM dump counts the rows of the tree's bag | `lightgbm, bagging draws a part of the fit rows for each tree` | row B `failed`; with C and D passed: `total: passed C, failed A, error none, skipped none`, pytest exit one | the check `lightgbm-leaf-minimum` is BLOCKED and goes to the Owner |
| A-2 with every weight equal to 8 the LightGBM trees are those of the unweighted fit | `lightgbm, with every row weighted alike the leaf minimum still counts rows and the trees are unchanged` | as A-1 | the same |
| A-3 the LightGBM seed drives the row sample of the bin construction (the implementer's expectation `[I]`) | `lightgbm, with both shares at one and more rows than the bin construction sample, a changed seed leaves the predictions unchanged` | row C `failed`; with B and D passed: `total: passed C, failed A, error none, skipped none`, pytest exit one | the check `lightgbm-bin-sample-seed` is BLOCKED and goes to the Owner (U17-P5 (a)); the check-5 expectation of protocol §17.2 is not edited |

If A-1 or A-2 and A-3 fail together, run 3 reads `total: passed B, failed B, error none, skipped none`. Any other row
failed, errored or a result file missing is outside these expectations and is BLOCKED for the Owner too.

**Map to M7 (contract §A item 4):** Optuna log and integer suggestions: run 1 rows D, E (`optuna-search-spaces`,
`optuna-scales`); RF float `min_samples_leaf` with `bootstrap=True` and float `max_samples`: run 1 row J; LightGBM
`min_child_samples` under bagging with `subsample_freq=1`: run 3 row B; `KBinsDiscretizer` with repeated quantiles: run 1
row K; the importance APIs and their aggregation to the original predictor: run 1 rows L, M, N, run 2 row B, run 3 row
D; LightGBM `bin_construct_sample_cnt` and its seed (UD-17): run 3 row C; Optuna's failed-trial handling (UD-50): run 1
rows F to I, with the source readings F-1 to F-5 of `pha5-record-draft-01.md` §5 for the two counting questions
(U50-P5 (a)). Run 1 rows B (the result forms) and C (the pinned versions) support the others.

## 9. PASS rule and stops

- PASS for these runs when each shows pytest exit zero, its import-origin row first and passed, every other row passed,
  the total line as expected, the table tool exit zero with an empty standard error, every result file shown with the
  mask tool exit zero, an empty standard error and its expected lines, and the tree unchanged.
- A failed or errored row: recorded by its row only (no message is ever shown) and BLOCKED; it goes to the Owner with
  its result lines.
- The import-origin row failed, or pytest exit "other" in run 1: stop before run 2 and report.
- Pytest exit "other" in run 2 or run 3: recorded by its word and the Owner decides; run 3 is not started after an
  "other" in run 2 before the Owner decides.
- A run that ends "pytest exit: one" only because of failed rows, its import-origin row passed, does not stop the next
  run.
- Under OD32-12 and the Owner's rule of 22:59 +07, a table tool or mask tool exit other than zero and two, or a standard
  error other than its fixed line, stops the work before anything is rerun; only the exit word is reported. A mask tool
  exit two with its fixed line means that the result file is missing or unreadable: recorded, BLOCKED for its check,
  and the Owner decides. An error of the permission classifier is an unexpected output too (CL-1).
- "tree names: differ - stop" stops the work.
- No test expectation is changed after a result.

## 10. Safety

No data is read; no path under `data/`, `artifacts/` or `docs/` exists in the copy; no test imports
`src/pipeline/splits.py` or `src/loading.py`; no file of the repository is opened by the runs; no test of the
repository runs; every file the runs write is inside `$C`; no git command runs in the copy; nothing in the copy is read
with `cat` or `grep`.
