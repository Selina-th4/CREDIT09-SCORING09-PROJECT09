# STEP 3.2 — Pha 4 proof P4-R2: the runner, scorer and artifacts tests in copy 07 (draft 01)

**Status:** for the Owner's acceptance (contract §E; plan §2). Written by the implementer on 2026-10-27 at 17:49 +07
(`date` before the write: 17:49:10), in the session "Step 3.2 Pha 4", under the Owner's message headed "Owner, 17:44
NGÀY 27/10/2026". Nothing of it has been run. A run without the Owner's acceptance line naming the SHA-256 of this file
is BLOCKED. It replaces proof P4-R (`pha4-proof-tests-copy06-draft-01.md`, SHA-256
`dee2a58aafc53a864a42c29d87c5ea23efacff989b94eb9e8451fbdb3d04ed77`), which was not accepted and not run (Owner, 17:27,
F-1 (b)) and stays as a record; this proof cites its views for the files that are byte-equal.

**Commit and version.** The runs run on copy 07, made from commit `eb04b8de3c048fc45c21d24b36caf45ce3697b79` (the test
fix F-1 (b), parent `011030d`), under protocol version 6. Gate M6 rests on the runs of this proof, on one commit and one
protocol version.

## 1. M1 and the copy

M1 at `eb04b8d` (2026-10-27, about 17:47 +07, contract §D form): `git show main:<path>` and `git show eb04b8d…:<path>`
for the protocol and the PHASE 3 plan, each exit zero; protocol `7ae0707f895f39dee4e4ec8e5c3b92bafac28c6c583750fa7875205f65490fb3`
and plan `6129aaa83342671766876ceb6ac93f5d0e2b8568fd41621b8bd0345efa77aade` on both; `cmp` of the two copies of each exit
zero; latest §17 row: version 6, `bb5e224a821527a06e4cabc801a765df925b5e36`, `7ae0707f…`. PASS. The `rtk` hook check
(`wc -l` on two files, own command) ended with `243 total`.

`C` = `/Users/tranhien/credit09-test-copies/07-eb04b8de3c04`, made from commit `eb04b8de3c048fc45c21d24b36caf45ce3697b79`
by `git archive --format=tar -o $C/archive.tar <commit> src tests`, run from the repository root.

| Item | Value |
|---|---|
| `archive.tar` | SHA-256 `8c60ddadf18ffa2c3c5439e312d0781db0046df704226443455efa6db24372d4` |
| `name-list.txt` (`tar -tf`) | SHA-256 `b31a8318f274d646222d271bbb45ea1c3414a3f9be3d20042c1647771c6fa77c`, the same as copy 06 (`pha4-name-list-06-011030dee878.txt`). Checked from the tar headers against copy 06: 65 entries, 57 regular files, 8 directories, no symlink or hard link, no other member type, no path outside `src/` and `tests/`, no `conftest`, no name added or missing, the same order. Extracted without waiting under N-P2-2 (a) |
| `pytest-step32-empty.ini` | SHA-256 `8250d20f42b419af40706490ead78aabab9feba93eab09a3f626e3de5256e1f4` (P0-17), copied with `cp -n` from copy 06 |
| `tree/` | extracted with `mkdir $C/tree && tar -xf $C/archive.tar -C $C/tree` at about 17:48 +07; 57 files, 9 directories with `tree/` itself, no symlink; names as the archive; no `tests/conftest.py` |
| against copy 06 | SHA-256 compared file by file, no content shown: 56 files byte-equal; only `tests/test_models_runner.py` differs, SHA-256 `f743d4fc09b39a0321fbac08224d1a90d7673173fdaaddd784caf668941c85a7` (K2 of `commit-set-pha4-fix-draft-01.md`) |

## 2. Tests under U-3

The eleven files marked by the Owner (OD32-10) are in the tree and in no node-ID set below; none was read. No function
of `tests/test_models_runner.py` is under U-3: the three LD-1 functions are back in run 1 (§5, Q-3).

## 3. Import closure and fixtures, through the structure view

Tool: `structure_view_r7.py` of `step32-contract-r7/tools-rev3/`, run from `$C/tree` under `/bin/bash` with `s=$?` right
after the call; one call, exit zero, standard error empty (`$C/sv-stderr-1.txt`, tested with `[ -s ]`, never shown).

| # | File | Mode | What runs at import time | File-access calls | Process and environment calls |
|---|---|---|---|---|---|
| 1 | `tests/test_models_runner.py` (copy 07) | full | imports of `ast`, `hashlib`, `json`, `os`, `struct`, `subprocess`, `sys`, `types`, `pathlib`, `numpy`, `pandas`, `pyarrow.parquet`, `pytest`, `sklearn.metrics`, `src.pipeline`, `src.models` (artifacts, fold_procedure, runner, scorer, pipeline_common), `src.models.pipeline_onehot`, `src.models.pipeline_woe`; calls `Path(__file__).resolve()`, `str`, `sys.path.insert`, `np.full`, `hashlib.sha256`, `pytest.mark.parametrize` and module helpers that build in-memory records; `xgboost` and `lightgbm` imported only inside one helper; no import of `src.pipeline.splits` anywhere in the file | the same list as view 4 of P4-R: `Path(__file__)` at import time; in functions, reads, writes, `mkdir`, `iterdir`, `rglob('*')` and `pq.read_table` on paths under `tmp_path`; `path.read_text` of the three source files under `TREE_ROOT`; `Path('unused-run-directory')` (a name only) | in functions only: `subprocess.run` (git in a temporary repository); calls in functions also include `types.ModuleType`, `monkeypatch.setitem` and `monkeypatch.setattr` (the stand-in of the split module) and `monkeypatch.setenv` |

- Byte-equal to copy 06, so their views are those of P4-R §3: `src/models/runner.py` (view 1: `src.pipeline.splits` and
  `src` imported only inside functions), `src/models/scorer.py` (view 2), `src/models/artifacts.py` (view 3),
  `src/__init__.py` and `src/pipeline/__init__.py` (views 5 and 6: nothing at import time); and, through P3-R2 §3,
  `src/models/__init__.py`, `tests/__init__.py`, `pipeline_common.py`, `pipeline_onehot.py`, `pipeline_woe.py`,
  `fold_procedure.py` and `test_models_import_origin.py`.
- **Import closure of every node ID:** the test file imports `src.pipeline` (an empty package) and the `src.models`
  modules; none of them imports `src.pipeline.splits`, `src.loading` or `src.paths` at import time. The only import of
  the split module in the tree's new code is `from src.pipeline import splits` inside `runner.load_development_rows`,
  which the test file calls only from the helper `_load`, after `_load` has put an in-memory stand-in at
  `sys.modules["src.pipeline.splits"]` and at the attribute `src.pipeline.splits` (parse-only check of 17:35,
  `pha4-record-draft-02.md` §4). So `src/pipeline/splits.py` and `src/loading.py` are not in the closure, and the L-4
  reads beyond `src/pipeline/__init__.py` and the G-1 read are not needed. That the import inside the function resolves
  to the stand-in at run time is Python's import rule, which the view cannot show: question Q-3c (§5).
- Children: each fold-job child runs `-c` with `from src.models import runner`, whose import-time closure is that of view
  1 of P4-R, without the split module.
- Fixtures: none defined, none `autouse`; no `conftest.py`, `--noconftest` set. Built-in fixtures requested: `tmp_path`
  (under `$C/pytest-tmp`), `monkeypatch` (environment variables in the test process; the stand-in module and attribute
  in the three LD-1 functions, restored after each; recording wrappers of `XGBClassifier.fit` and `LGBMClassifier.fit`
  through `pytest.MonkeyPatch.context` in one helper), `capsys` (the scorer's status line).
- The `sys.path.insert` puts `$C/tree` first on `sys.path` (D-P1-2 (a)). Third-party libraries load from
  `/Users/tranhien/venvs/credit09-py312`, read only.

## 4. Paths, writes, processes, git

As P4-R §4, with `C` = copy 07, and:

- The three LD-1 functions write the synthetic split file `split-file.json` under `tmp_path`; `load_development_rows`
  hashes it with `artifacts.file_sha256` (read, under `tmp_path`); the stand-in returns synthetic rows built in memory.
  The stand-in changes only the module table and one package attribute of the test process, for the duration of each of
  these functions; no file is involved.
- Every path a test opens, lists or writes is under `tmp_path`, inside `$C/pytest-tmp/`; the only reads inside
  `$C/tree` are `path.read_text` of the three source files (static tests); glob roots are `rglob('*')` on run directories
  under `tmp_path` and `iterdir` on work and scoring-run folders under `tmp_path`.
- Outside the tree and the base folder only the null device and installed software (the venv, `/usr/bin/git`), read
  only. Child processes and git as in P4-R §4 (contract §E, "Git in tests").
- During a run the writes are inside `$C/pytest-tmp/` and the files `$C/table-stderr-1.txt` and `-2.txt`. Nothing is
  written in `$C/tree`; each block checks afterwards that it holds 57 files, 9 directories, no symlink and the names of
  the archive. Nothing in the copy is read with `cat` or `grep`; the JUnit report only through
  `test_results_table_r7.py`; each standard-error file tested with `[ -s ]` and compared with `cmp -s` against
  `$R/fixed-line-table-tool-r7.txt` (SHA-256 `81b272ebe1f6c8b30fd10c8d842632b68fe5954fbd916f547d5d229510e6abff`).

## 5. Questions of contract §F.2 item 6

Answered by the view, by the implementer from its own files (OD32-14), or by the Owner on 17:27:

- **Q-1 no.** As P4-R: the test code opens, lists and writes only under the tree and the base folder.
- **Q-2 no.** No fixture is defined; the built-in fixtures of §3 are not `autouse`.
- **Q-3, test file: no.** `import src.pipeline` builds no path; `TREE_ROOT`, `MODELS_DIRECTORY` and the three source
  paths are inside the tree. **Q-3b, scorer constants: no** (Owner, 17:27; `scorer.py` byte-equal to copy 06).
- **Q-4 yes** (Owner, 17:27; `runner.py` byte-equal to copy 06): `splits.load_development` accepts
  `splits.load_development(<one pathlib.Path, positional argument, no keyword>)`. In the runs the call reaches the
  stand-in, which records exactly that argument shape (row AF).
- **Q-5 no.** As P4-R: `monkeypatch.setenv` plants variables in the test process only; no test code reads a path or a
  seed from the environment.
- **Q-6 no.** No `conftest` in the name list; `--noconftest` set.

For the Owner, yes or no in a line of the day's decision sheet:

- **Q-3c (the view cannot show a run-time import).** To look at: in `tests/test_models_runner.py`, the helper `_load`
  (it sets `sys.modules["src.pipeline.splits"]` and the attribute `src.pipeline.splits` to the stand-in before calling
  `runner.load_development_rows`, and it is the only caller of that function in the file); in `src/models/runner.py`,
  the function `load_development_rows` (its `from src.pipeline import splits` is the only import of the split module in
  the new code). Question: does the import closure of any node ID of this proof reach `src/pipeline/splits.py`, and so
  `src/loading.py`? The implementer's reading is no. A "yes" sends the three LD-1 functions back to U-3 and needs the
  L-4 and G-1 reads of P4-R again.

## 6. Node-ID sets; the import-origin test first in each; functions in file order

`F` = `tests/test_models_runner.py`. A parametrised function is selected whole (§E).

- **Run 1:** `tests/test_models_import_origin.py` and the 48 functions of `F` that load no booster library in the test
  process: every function except the two of run 2. The three LD-1 functions come right after
  `test_development_identifier_check_needs_equal_sets_and_the_pinned_split_hash`, in file order.
- **Run 2:** `tests/test_models_import_origin.py`, `F::test_booster_fitted_steps_record_the_inner_fit_and_the_refit_rows`
  and `F::test_no_early_stopping_score_reaches_outputs_logs_or_artifacts`, which fit XGBoost and LightGBM inside the test
  process; both libraries load in one process (known risk, §8). In run 1 every booster is fitted in a child process.

## 7. Exact commands (after the acceptance), run one after the other

Run 1:

```bash
/bin/bash <<'EOF'
C=/Users/tranhien/credit09-test-copies/07-eb04b8de3c04
R=/Users/tranhien/CREDIT09-local-drafts/step32-execution
T=/Users/tranhien/CREDIT09-local-drafts/step32-contract-r7/tools-rev3
PY=/Users/tranhien/venvs/credit09-py312/bin/python
F=tests/test_models_runner.py
rm -f "$C/pytest-tmp/report.xml"
cd "$C/tree" && env -i HOME="$HOME" PATH=/usr/bin:/bin PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONDONTWRITEBYTECODE=1 GIT_CEILING_DIRECTORIES=/Users/tranhien/credit09-test-copies "$PY" -I -B -m pytest -c "$C/pytest-step32-empty.ini" --rootdir="$C/tree" --noconftest -p no:cacheprovider --import-mode=importlib --basetemp="$C/pytest-tmp" --junitxml="$C/pytest-tmp/report.xml" -q --tb=no -rN --disable-warnings tests/test_models_import_origin.py "$F::test_child_environment_is_built_from_the_allow_list_only" "$F::test_each_fold_job_runs_in_its_own_isolated_child" "$F::test_timeout_terminates_the_child_and_halts_the_run" "$F::test_child_error_is_classified_from_its_record" "$F::test_classification_reads_the_exit_status_the_frames_and_the_record_only" "$F::test_booster_without_a_confirmed_stop_blocks_its_job_and_halts_the_run" "$F::test_predictions_pass_through_the_pipe_and_are_hashed_in_the_parent" "$F::test_timing_run_writes_no_prediction_file_and_no_model_object" "$F::test_rerun_comparison_measures_a_difference_in_memory_only" "$F::test_prediction_hash_follows_the_registered_serialisation" "$F::test_prediction_hash_blocks_non_finite_values_and_repeated_keys" "$F::test_development_identifier_check_needs_equal_sets_and_the_pinned_split_hash" "$F::test_development_rows_come_from_one_load_development_call_and_pass_their_checks" "$F::test_development_rows_of_another_form_are_refused_before_any_fit" "$F::test_development_rows_that_fail_the_identifier_check_are_refused" "$F::test_split_fold_keeps_the_label_out_of_the_validation_rows" "$F::test_column_guard_runs_on_every_configuration_before_any_child" "$F::test_column_guard_record_shows_that_the_key_column_is_no_predictor" "$F::test_fitted_step_record_names_the_fold_train_rows_of_every_step" "$F::test_column_map_holds_the_sentinel_indicator_and_never_the_key_column" "$F::test_column_map_refuses_the_key_column_and_sources_outside_the_configuration" "$F::test_x_run_column_map_has_no_external_source_predictor" "$F::test_woe_tables_have_their_format_and_meet_their_constraints" "$F::test_woe_table_check_refuses_tables_that_break_a_constraint" "$F::test_woe_selection_holds_k_predictors_when_k_is_at_most_the_eligible_count" "$F::test_woe_selection_constraint_fails_when_k_exceeds_the_eligible_count" "$F::test_fold_artifacts_are_written_only_by_t_and_x_configuration_jobs" "$F::test_fold_job_spec_refuses_what_the_registered_jobs_do_not_allow" "$F::test_new_code_calls_no_data_loader_and_no_seal_function" "$F::test_fitting_and_scoring_are_separate_commands" "$F::test_every_child_and_git_command_runs_in_a_cleaned_environment" "$F::test_scorer_reads_the_statuses_and_job_kinds_that_the_runner_writes" "$F::test_canonical_json_sorts_keys_without_spaces_and_ends_with_a_newline" "$F::test_identifiers_hash_ignores_the_order_and_keeps_repeats" "$F::test_run_directories_follow_the_registered_layout" "$F::test_storage_check_names_every_path_a_run_may_not_hold" "$F::test_approval_check_passes_with_s_one_filled_and_a_committed_next_approval" "$F::test_approval_check_blocks_a_missing_ambiguous_revoked_or_stale_approval_and_an_open_s_one" "$F::test_approval_check_blocks_an_uncommitted_plan_or_protocol" "$F::test_scorer_checks_and_reads_only_the_committed_plan_and_protocol" "$F::test_approval_check_blocks_incomplete_timing_evidence" "$F::test_approval_check_blocks_a_next_approval_that_an_earlier_run_consumed" "$F::test_run_approval_never_authorises_a_launch_and_cannot_yet_pass" "$F::test_u_hash_comparison_gives_every_job_its_outcome" "$F::test_registered_metrics_are_computed_on_each_fold_and_averaged" "$F::test_investigation_status_uses_the_registered_trigger" "$F::test_scoring_command_scores_an_approved_run_with_the_registered_metrics" "$F::test_scoring_command_refuses_with_exit_status_two_and_writes_no_scores" > /dev/null 2>&1; status=$?
case "$status" in 0) echo "pytest exit: zero";; 1) echo "pytest exit: one";; *) echo "pytest exit: other";; esac
"$PY" -I -B "$T/test_results_table_r7.py" "$C/pytest-tmp/report.xml" "$status" 2> "$C/table-stderr-1.txt"; tool=$?
case "$tool" in 0) echo "table tool exit: zero";; 2) echo "table tool exit: two";; *) echo "table tool exit: other - stop (OD32-12)";; esac
if [ ! -s "$C/table-stderr-1.txt" ]; then echo "table tool stderr: empty"; elif cmp -s "$C/table-stderr-1.txt" "$R/fixed-line-table-tool-r7.txt"; then echo "table tool stderr: the fixed line"; else echo "table tool stderr: other - stop (OD32-12)"; fi
echo "tree: files $(find "$C/tree" -type f | wc -l | tr -d ' '), directories $(find "$C/tree" -type d | wc -l | tr -d ' '), symlinks $(find "$C/tree" -type l | wc -l | tr -d ' ')"
if [ -z "$(LC_ALL=C comm -3 <(cd "$C/tree" && find . -type f | sed 's|^\./||' | LC_ALL=C sort) <(tar -tf "$C/archive.tar" | sed '/\/$/d' | LC_ALL=C sort))" ]; then echo "tree names: as the archive"; else echo "tree names: differ - stop"; fi
EOF
```

Run 2:

```bash
/bin/bash <<'EOF'
C=/Users/tranhien/credit09-test-copies/07-eb04b8de3c04
R=/Users/tranhien/CREDIT09-local-drafts/step32-execution
T=/Users/tranhien/CREDIT09-local-drafts/step32-contract-r7/tools-rev3
PY=/Users/tranhien/venvs/credit09-py312/bin/python
F=tests/test_models_runner.py
rm -f "$C/pytest-tmp/report.xml"
cd "$C/tree" && env -i HOME="$HOME" PATH=/usr/bin:/bin PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONDONTWRITEBYTECODE=1 GIT_CEILING_DIRECTORIES=/Users/tranhien/credit09-test-copies "$PY" -I -B -m pytest -c "$C/pytest-step32-empty.ini" --rootdir="$C/tree" --noconftest -p no:cacheprovider --import-mode=importlib --basetemp="$C/pytest-tmp" --junitxml="$C/pytest-tmp/report.xml" -q --tb=no -rN --disable-warnings tests/test_models_import_origin.py "$F::test_booster_fitted_steps_record_the_inner_fit_and_the_refit_rows" "$F::test_no_early_stopping_score_reaches_outputs_logs_or_artifacts" > /dev/null 2>&1; status=$?
case "$status" in 0) echo "pytest exit: zero";; 1) echo "pytest exit: one";; *) echo "pytest exit: other";; esac
"$PY" -I -B "$T/test_results_table_r7.py" "$C/pytest-tmp/report.xml" "$status" 2> "$C/table-stderr-2.txt"; tool=$?
case "$tool" in 0) echo "table tool exit: zero";; 2) echo "table tool exit: two";; *) echo "table tool exit: other - stop (OD32-12)";; esac
if [ ! -s "$C/table-stderr-2.txt" ]; then echo "table tool stderr: empty"; elif cmp -s "$C/table-stderr-2.txt" "$R/fixed-line-table-tool-r7.txt"; then echo "table tool stderr: the fixed line"; else echo "table tool stderr: other - stop (OD32-12)"; fi
echo "tree: files $(find "$C/tree" -type f | wc -l | tr -d ' '), directories $(find "$C/tree" -type d | wc -l | tr -d ' '), symlinks $(find "$C/tree" -type l | wc -l | tr -d ' ')"
if [ -z "$(LC_ALL=C comm -3 <(cd "$C/tree" && find . -type f | sed 's|^\./||' | LC_ALL=C sort) <(tar -tf "$C/archive.tar" | sed '/\/$/d' | LC_ALL=C sort))" ]; then echo "tree names: as the archive"; else echo "tree names: differ - stop"; fi
EOF
```

Each block is given to `/bin/bash` as a quoted here-document, its text unchanged (D-4 (a)); the blocks differ only in the
node IDs after `--disable-warnings` and the number of the standard-error file. The console output of pytest is discarded
and never shown; the report is never opened directly; the standard-error files are never shown. A run may take several
minutes [UNVERIFIED]; it is started in the background of the implementer's session and its output read when it ends.

## 8. Expected results

Run 1, 113 rows, pytest exit zero, total line `total: passed DI, failed none, error none, skipped none`:

| Rows | Test |
|---|---|
| A | `tests.test_models_import_origin::test_src_package_is_imported_from_the_tree_of_this_run` |
| B | `test_child_environment_is_built_from_the_allow_list_only` |
| C | `test_each_fold_job_runs_in_its_own_isolated_child` |
| D | `test_timeout_terminates_the_child_and_halts_the_run` |
| E | `test_child_error_is_classified_from_its_record` |
| F to U | `test_classification_reads_the_exit_status_the_frames_and_the_record_only` (16 cases) |
| V, W | `test_booster_without_a_confirmed_stop_blocks_its_job_and_halts_the_run` (XGBoost, LightGBM) |
| X | `test_predictions_pass_through_the_pipe_and_are_hashed_in_the_parent` |
| Y | `test_timing_run_writes_no_prediction_file_and_no_model_object` |
| Z | `test_rerun_comparison_measures_a_difference_in_memory_only` |
| AA | `test_prediction_hash_follows_the_registered_serialisation` |
| AB to AD | `test_prediction_hash_blocks_non_finite_values_and_repeated_keys` (3 cases) |
| AE | `test_development_identifier_check_needs_equal_sets_and_the_pinned_split_hash` |
| AF | `test_development_rows_come_from_one_load_development_call_and_pass_their_checks` |
| AG to AP | `test_development_rows_of_another_form_are_refused_before_any_fit` (10 cases) |
| AQ, AR | `test_development_rows_that_fail_the_identifier_check_are_refused` (2 cases) |
| AS | `test_split_fold_keeps_the_label_out_of_the_validation_rows` |
| AT | `test_column_guard_runs_on_every_configuration_before_any_child` |
| AU | `test_column_guard_record_shows_that_the_key_column_is_no_predictor` |
| AV to AX | `test_fitted_step_record_names_the_fold_train_rows_of_every_step` (3 cases) |
| AY | `test_column_map_holds_the_sentinel_indicator_and_never_the_key_column` |
| AZ to BE | `test_column_map_refuses_the_key_column_and_sources_outside_the_configuration` (6 cases) |
| BF | `test_x_run_column_map_has_no_external_source_predictor` |
| BG | `test_woe_tables_have_their_format_and_meet_their_constraints` |
| BH | `test_woe_table_check_refuses_tables_that_break_a_constraint` |
| BI to BK | `test_woe_selection_holds_k_predictors_when_k_is_at_most_the_eligible_count` (3 cases) |
| BL | `test_woe_selection_constraint_fails_when_k_exceeds_the_eligible_count` |
| BM | `test_fold_artifacts_are_written_only_by_t_and_x_configuration_jobs` |
| BN to BX | `test_fold_job_spec_refuses_what_the_registered_jobs_do_not_allow` (11 cases) |
| BY to CA | `test_new_code_calls_no_data_loader_and_no_seal_function` (3 cases) |
| CB | `test_fitting_and_scoring_are_separate_commands` |
| CC | `test_every_child_and_git_command_runs_in_a_cleaned_environment` |
| CD | `test_scorer_reads_the_statuses_and_job_kinds_that_the_runner_writes` |
| CE | `test_canonical_json_sorts_keys_without_spaces_and_ends_with_a_newline` |
| CF | `test_identifiers_hash_ignores_the_order_and_keeps_repeats` |
| CG | `test_run_directories_follow_the_registered_layout` |
| CH | `test_storage_check_names_every_path_a_run_may_not_hold` |
| CI | `test_approval_check_passes_with_s_one_filled_and_a_committed_next_approval` |
| CJ to CT | `test_approval_check_blocks_a_missing_ambiguous_revoked_or_stale_approval_and_an_open_s_one` (11 cases) |
| CU, CV | `test_approval_check_blocks_an_uncommitted_plan_or_protocol` (plan, protocol) |
| CW | `test_scorer_checks_and_reads_only_the_committed_plan_and_protocol` |
| CX to CZ | `test_approval_check_blocks_incomplete_timing_evidence` (3 cases) |
| DA | `test_approval_check_blocks_a_next_approval_that_an_earlier_run_consumed` |
| DB | `test_run_approval_never_authorises_a_launch_and_cannot_yet_pass` |
| DC | `test_u_hash_comparison_gives_every_job_its_outcome` |
| DD | `test_registered_metrics_are_computed_on_each_fold_and_averaged` |
| DE | `test_investigation_status_uses_the_registered_trigger` |
| DF | `test_scoring_command_scores_an_approved_run_with_the_registered_metrics` |
| DG to DI | `test_scoring_command_refuses_with_exit_status_two_and_writes_no_scores` (3 cases) |

Run 2, 5 rows, pytest exit zero, total line `total: passed E, failed none, error none, skipped none`: A the import-origin
test; B, C `test_booster_fitted_steps_record_the_inner_fit_and_the_refit_rows` (XGBoost, LightGBM); D, E
`test_no_early_stopping_score_reaches_outputs_logs_or_artifacts` (XGBoost, LightGBM).

Each run then shows `table tool exit: zero`, `table tool stderr: empty`, `tree: files 57, directories 9, symlinks 0` and
`tree names: as the archive`.

**Map to M6.** Isolation, environment cleaning and the timeout: B to E, X; structured classification: F to U; the
unconfirmed stop of a booster: V, W; P-2 and the timing-mode storage controls: X, Y, CH; the re-run comparison and the
hash: Z to AD; the UD-71 check: AE (the identifier rule), AF to AR (the load through `splits.load_development`, the form
check and the identifier check after the load: LD-1); the column guard and its record: AT, AU; the fitted-step record:
AV to AX and run 2 B, C; A1 with the S2 indicator entry and the `SK_ID_CURR` constraint: AY to BF; A2 and R-P4-1: BG to
BL; fold-artifact rules and job refusals: BM to BX; no data loader, no seal function, no `data/` or `artifacts/` path,
separate fit and scoring commands and the cleaned environment of every subprocess: BY to CC; the scorer's refusal and
approval check, its git checks, the U hash comparison, the metrics and the command: CD to DI; no early-stopping score in
outputs, logs or artifacts: run 2 D, E.

**Known risks `[UNVERIFIED]`:** the assumptions A-1 to A-3 of `pha4-record-draft-01.md` (XGBoost predictions as float32,
row Y; only `LC_CTYPE` and `__CF_USER_TEXT_ENCODING` added to a child's environment by the system, row C; a confirmed
stop of both boosters at N_max 1000 on the synthetic data, rows Y and run 2); XGBoost and LightGBM with their OpenMP
runtimes in one test process in run 2; `/usr/bin/git` usable with PATH `/usr/bin:/bin` and no `HOME` (rows CI to DI); the
stand-in resolving the in-function import (Q-3c; rows AF to AR); the run time.

## 9. PASS rule and stops

- PASS for these runs when each shows pytest exit zero, its import-origin row first and passed, every other row passed,
  the total line as expected, the table tool exit zero with an empty standard error, and the tree unchanged.
- A failed or errored row: recorded by its row only (no message is ever shown) and BLOCKED; it goes to the Owner.
- The import-origin row failed, or pytest exit "other" in run 1: stop before run 2 and report.
- Pytest exit "other" in run 2: recorded by its word and the Owner decides.
- A run 1 that ends "pytest exit: one" only because of failed rows, its import-origin row passed, does not stop run 2.
- Under OD32-12 and the Owner's rule of 22:59 +07, a table tool exit other than zero and two, or a standard error other
  than its fixed line, stops the work before anything is rerun; only the exit word is reported. An error of the
  permission classifier is an unexpected output too (CL-1).
- "tree names: differ - stop" stops the work.
- No test expectation is changed after a result.

## 10. Safety

No data is read; no path under `data/`, `artifacts/` or `docs/` exists in the copy; no test imports
`src/pipeline/splits.py` or `src/loading.py`; no file of the repository is opened by the runs; no test of the repository
runs; every file the runs write is inside `$C`; no git command runs in the copy outside the tests' temporary
repositories; nothing in the copy is read with `cat` or `grep`.
