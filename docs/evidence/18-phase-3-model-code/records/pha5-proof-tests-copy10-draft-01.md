# STEP 3.2 — Pha 5 proof P5-R2: the library-check tests in copy 10 (draft 01)

**Status:** for the Owner's acceptance (contract §E; plan §2). Written by the implementer on 2026-10-27 at 21:34 +07
(`date` before the write: 21:33:39), in the session "Step 3.2 pha 5", under the Owner's message headed "Owner, 21:30
NGÀY 27/10/2026" (L-P5-1 (a), C-P5-2 (a), R-P5-2 (a)). Nothing of it has been run. A run without the Owner's acceptance
line naming the SHA-256 of this file is BLOCKED. It repeats the three runs of proof P5-R
(`pha5-proof-tests-copy09-draft-01.md`, SHA-256 `dd6a8d21be841ad0ed5c245be583b8bf99d0fa2447a61fcc233f2bcff994278d`) with
the same node IDs on the copy of the fix commit of G-P5-1. The results of P5-R at `7289126` (run 1 row J, run 3 rows B
and C failed) stay recorded (`pha5-record-draft-02.md`).

**Commit and version.** The runs run on copy 10, made from commit `0127792df4a1a4e7d823637cb96e709fa3282409` (the fix of
G-P5-1, parent `72891262662f1abf22508fd14fc24c5879586ffd`), under protocol version 6. Gate M7 rests on the runs of this
proof, on one commit and one copy (R-P5-2 (a)).

## 1. M1 and the copy

M1 at `0127792` (2026-10-27, about 21:32 +07, contract §D form): `git rev-parse --abbrev-ref HEAD` `step-3-2-models`;
`git rev-parse HEAD` `0127792df4a1a4e7d823637cb96e709fa3282409`; `git show <ref>:<path>` for `main`,
`91b7e3eb0f1ef35783df253f50ce9765857a9641` and `0127792…`, each exit zero: protocol
`7ae0707f895f39dee4e4ec8e5c3b92bafac28c6c583750fa7875205f65490fb3` and PHASE 3 plan
`6129aaa83342671766876ceb6ac93f5d0e2b8568fd41621b8bd0345efa77aade` at all three; §17 the same at all three
(`e711412227488fb621778ee6eb168a1a998ee08e3e6fbfb70513710bb2246163`); latest §17 row version 6, register SHA-256 equal
to the protocol. PASS. The `rtk` hook check of this turn (`wc -l` on two files, own command) ended with `267 total`.

`C` = `/Users/tranhien/credit09-test-copies/10-0127792df4a1`, made at about 21:33 +07 from commit
`0127792df4a1a4e7d823637cb96e709fa3282409` by `git archive --format=tar -o $C/archive.tar <commit> src tests`, run from
the repository root.

| Item | Value |
|---|---|
| `archive.tar` | SHA-256 `c77cdc6ca2f80ce527f822412412c1ace525e6a471c055a8979d06e508c2892f` |
| `name-list.txt` (`tar -tf`) | SHA-256 `163667495ade3bb9de973337e7b02beecf38094cc92e59453d2d787679d4489a`, the same as copy 09 (its SHA-256 checked first); kept also as `pha5-name-list-10-0127792df4a1.txt` in `step32-execution/`. From the tar headers: 66 entries, 58 regular files, 8 directories, no symlink, hard link or other member type; the name list equals the header names in order; no name added or missing against copy 09; no path outside `src/` and `tests/`; no `conftest`. Extracted without waiting under N-P2-2 (a), every expectation of the Owner's message of 21:30 met |
| `pytest-step32-empty.ini` | SHA-256 `8250d20f42b419af40706490ead78aabab9feba93eab09a3f626e3de5256e1f4` (P0-17), copied with `cp -n` from copy 09 |
| `tree/` | extracted with `mkdir $C/tree` and `tar -xf $C/archive.tar -C $C/tree`; 58 files, 9 directories with `tree/` itself, no symlink; names as the archive |
| against copy 09 | SHA-256 compared file by file, no content shown: 57 files byte-equal; only `tests/test_models_library_checks.py` differs, SHA-256 `6b6a54a417f7fadb0ac5923f8801ca2fd380490ca22400cee48350b2a0bcf376` (H2 of `commit-set-pha5-fix2-draft-01.md`) |

No git, `cat` or `grep` command ran in the copy; the comparisons hashed files with Python.

## 2. Tests under U-3

The eleven files marked by the Owner (OD32-10) are in the tree and in no node-ID set below; none was read. No function
of `tests/test_models_library_checks.py` is under U-3 (Q-1-P5 (a), Owner, 20:54).

## 3. Import closure and fixtures, through the structure view

Tool: `structure_view_r7.py` of `step32-contract-r7/tools-rev3/`, run from `$C/tree` under `/bin/bash` with `s=$?` right
after the call; one call, full mode, exit zero, standard error empty (`$C/sv-stderr-1.txt`, tested with `[ -s ]`, never
shown).

| # | File | Mode | Result |
|---|---|---|---|
| 1 | `tests/test_models_library_checks.py` (copy 10) | full | module-level statements (A to BR): one docstring expression, 15 imports, one assignment and one `if` (the tree root on `sys.path`), 3 imports, 14 assignments, one class, 34 functions; the imports at import time the same as view 1 of P5-R; no import in a function; calls at import time `Path().resolve`, `Path`, `str`, `sys.path.insert`; against view 1 of P5-R the calls in functions add `np.array_equal`, `getattr`, `list`, `_same_structure` and `_leaf_rows` and no longer hold the `predict_proba` calls of the RF check; file-access calls unchanged: at import time `pathlib.Path(__file__)`, in a function `path.write_text(<str>.join() + '\n', encoding='utf-<N>')`; process and environment calls: none |

- The change of G-P5-1 (`pha5-record-draft-03.md` §2, 33 lines added and 9 removed) touches only the labels of the RF
  check, two helpers that read fitted tree arrays in memory, and the measurement of the RF test; it adds no import, no
  file access, no process and no environment read.
- Byte-equal to copy 09, so their views are those of P5-R §3 and of the proofs it cites: `src/models/artifacts.py` (view
  3 of P4-R); `src/__init__.py` and `src/pipeline/__init__.py` (views 5 and 6 of P4-R); `src/models/__init__.py`,
  `tests/__init__.py`, `src/models/pipeline_common.py`, `src/models/pipeline_onehot.py`, `src/models/pipeline_woe.py`,
  `src/models/fold_procedure.py` and `tests/test_models_import_origin.py` (P3-R2 §3).
- Import closure of every node ID: as in P5-R §3; `src/pipeline/splits.py` and `src/loading.py` are not in it.
- Fixtures: as in P5-R §3 (none defined, none `autouse`; built-in `tmp_path_factory`, only `getbasetemp()`; no
  `conftest.py`, `--noconftest` set). Third-party libraries are loaded from `/Users/tranhien/venvs/credit09-py312`, read
  only; no test starts a process.

## 4. Paths, writes, processes, git

As P5-R §4, with `C` = copy 10: the tests write only their result files `$C/pytest-tmp/library-check-<stem>.txt`;
`test_library_versions_are_the_pinned_versions` reads the installed metadata of six distributions, read only (Q-1-P5
(a)); during a run the writes are inside `$C/pytest-tmp/` and the files `$C/table-stderr-1.txt` to `-3.txt` and
`$C/mask-stderr-<run>-<k>.txt`; nothing is written in `$C/tree`, and each block checks afterwards that it holds 58 files,
9 directories, no symlink and the names of the archive; no test runs git and no git command runs in the copy; nothing in
the copy is read with `cat` or `grep`, the JUnit report only through `test_results_table_r7.py`, the result files only
through `mask_numeric_r7.py`, each standard-error file tested with `[ -s ]` and compared with `cmp -s` against
`$R/fixed-line-table-tool-r7.txt` (SHA-256 `81b272ebe1f6c8b30fd10c8d842632b68fe5954fbd916f547d5d229510e6abff`) or
`$R/fixed-line-mask-tool-r7.txt` (SHA-256 `f91b31a915d568059179b922a32feb22a1e1bac2e969e6b51502b31626eabfa1`), `R` =
`/Users/tranhien/CREDIT09-local-drafts/step32-execution`.

## 5. Questions of contract §F.2 item 6

- **Q-1 no** for every function: for `test_library_versions_are_the_pinned_versions` by the Owner's answer Q-1-P5 (a)
  of 20:54 (the installed metadata of six distributions, read only, the environment from which every run loads these
  libraries); for every other function the view shows no file access but `Path(__file__)` and the write of the result
  file in the pytest base folder.
- **Q-2 no.** No fixture is defined; `tmp_path_factory` is not `autouse`.
- **Q-3 no.** The only module-level path is `TREE_ROOT`, the tree of the copy.
- **Q-4 not used.**
- **Q-5 no.** The view lists no process or environment call.
- **Q-6 no.** No `conftest` in the name list; `--noconftest` set.

No new question for the Owner: the change of G-P5-1 adds no file access, no process and no environment read.

## 6. Node-ID sets; the import-origin test first in each; functions in file order

The same as P5-R §6. `F` = `tests/test_models_library_checks.py`. No process loads both boosters.

- **Run 1** (neither booster): `tests/test_models_import_origin.py` and the 13 functions of `F` of P5-R §6 run 1, the RF
  leaf-share function ninth.
- **Run 2** (XGBoost): `tests/test_models_import_origin.py` and `F::test_xgboost_total_gain_maps_to_the_source_predictors`.
- **Run 3** (LightGBM): `tests/test_models_import_origin.py`, `F::test_lightgbm_leaf_minimum_counts_the_bagged_rows_of_each_tree`,
  `F::test_lightgbm_seed_and_the_bin_construction_sample`, `F::test_lightgbm_gain_maps_to_the_source_predictors`.

## 7. Exact commands (after the acceptance), run one after the other

Run 1:

```bash
/bin/bash <<'EOF'
C=/Users/tranhien/credit09-test-copies/10-0127792df4a1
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
C=/Users/tranhien/credit09-test-copies/10-0127792df4a1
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
C=/Users/tranhien/credit09-test-copies/10-0127792df4a1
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

Each block is given to `/bin/bash` as a quoted here-document, its text unchanged (D-4 (a)); the blocks are those of
P5-R §7 with `C` set to copy 10. The console output of pytest is discarded and never shown; the report is never opened
directly; the standard-error files are never shown. Each run is started in the background of the implementer's session
and its output read when it ends.

## 8. Expected results (fixed before any run; never changed after a result)

**Under the registered behaviour** (every behaviour line "as registered: yes"):

- **Run 1:** 14 rows, pytest exit zero: A the import-origin test, then B to N the 13 functions in the order of P5-R §6,
  each `passed`; total line `total: passed N, failed none, error none, skipped none`.
- **Run 2:** 2 rows, pytest exit zero, both `passed`; total line `total: passed B, failed none, error none, skipped none`.
- **Run 3:** 4 rows, pytest exit zero, each `passed`; total line `total: passed D, failed none, error none, skipped none`.
- Each run then shows `table tool exit: zero` and `table tool stderr: empty`; for each result file `mask tool exit:
  zero`, `mask tool stderr: empty` and its lines, unchanged by the mask; then `tree: files 58, directories 9,
  symlinks 0` and `tree names: as the archive`.

Result lines under the registered behaviour: those of P5-R §8 for every check, except the RF check, now (L-P5-1 (a)):

```text
random forest, a float leaf share with bootstrap and a float max_samples: pass
random forest, the leaf minimums rounded up from the fit rows and from the drawn rows differ in this check: as registered: yes
random forest, every tree of the float leaf share has the nodes, split features, thresholds and children of the tree with the leaf minimum rounded up from the fit rows: as registered: yes
random forest, every leaf of the float leaf share holds as many distinct drawn rows as the matching leaf with the leaf minimum rounded up from the fit rows: as registered: yes
random forest, the trees of the float leaf share differ from those with the leaf minimum rounded up from the drawn rows: as registered: yes
random forest, a float max_samples draws that share of the fit rows for each tree: as registered: yes
random forest, every leaf holds at least the leaf minimum of the distinct rows drawn for its tree: as registered: yes
```

**Predicted `[I]`, stated before any run:** the two LightGBM checks BLOCKED at P5-R (run 3 rows B and C) read again as
at P5-R, and stay BLOCKED with G-P5-2 and G-P5-3: run 3 pytest exit one, row B `failed`, row C `failed`, rows A and D
`passed`, total line `total: passed B, failed B, error none, skipped none`, with these lines:

```text
lightgbm, min_child_samples under bagging with subsample_freq: fail
lightgbm, bagging draws a part of the fit rows for each tree: as registered: yes
lightgbm, every leaf holds at least the leaf minimum of the rows bagged for its tree: as registered: no
lightgbm, with class weights every leaf still holds at least the leaf minimum of rows: as registered: no
lightgbm, with every row weighted alike the leaf minimum still counts rows and the trees are unchanged: as registered: no
lightgbm, the seed and the bin construction sample: fail
lightgbm, the same seed twice gives identical predictions: as registered: yes
lightgbm, with both shares at one and every row in the bin construction sample, a changed seed leaves the predictions unchanged: as registered: yes
lightgbm, with both shares at one and more rows than the bin construction sample, a changed seed leaves the predictions unchanged: as registered: no
lightgbm, gain by source predictor: pass
lightgbm, gain follows the columns of the fitted matrix and sums by the column map to its source predictors: as registered: yes
```

Run 1 and run 2 are predicted as under the registered behaviour: the RF fix changes only the measurement, and every
other function and file is byte-equal to copy 09, where they passed. Any other failed or errored row, a result file
missing, or a LightGBM line other than the predicted one is outside these expectations and is BLOCKED for the Owner.

**Map to M7 and to G-P5-4:** as P5-R §8. The RF check (run 1 row J) decides G-P5-4: if it passes, Pha 5 passes by the
Owner's decision with M7 recorded BLOCKED on the two LightGBM checks with G-P5-2 and G-P5-3; if it fails, it is BLOCKED
and goes to the Owner.

## 9. PASS rule and stops

As P5-R §9:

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
- No test expectation is changed after a result; no run is rerun without the Owner's word.

## 10. Safety

As P5-R §10: no data is read; no path under `data/`, `artifacts/` or `docs/` exists in the copy; no test imports
`src/pipeline/splits.py` or `src/loading.py`; no file of the repository is opened by the runs; no test of the
repository runs; every file the runs write is inside `$C`; no git command runs in the copy; nothing in the copy is read
with `cat` or `grep`.
