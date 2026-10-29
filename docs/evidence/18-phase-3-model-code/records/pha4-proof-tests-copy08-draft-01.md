# STEP 3.2 — Pha 4 proof P4-R3: the runner, scorer and artifacts tests in copy 08 (draft 01)

**Status:** for the Owner's acceptance (contract §E; plan §2). Written by the implementer on 2026-10-27 at 18:40 +07
(`date` before the write: 18:40:50), in the session "Step 3.2 Pha 4", under the Owner's message headed "Owner, 18:37
NGÀY 27/10/2026". Nothing of it has been run. A run without the Owner's acceptance line naming the SHA-256 of this file
is BLOCKED. It repeats both runs of proof P4-R2 (`pha4-proof-tests-copy07-draft-01.md`, SHA-256
`4f0312f4586d036eb3bf268665d5f91b7857d328ac3f806d60a3d0f7dcaa7c08`) with the same node IDs on the copy of the fix
commit F-2 (b). The results of P4-R2 at `eb04b8d` (run 1, row C failed; M6 BLOCKED) stay recorded and enter no gate here.

**Commit and version.** The runs run on copy 08, made from commit `5c4db9df3e0c44b66063609ec0b637d2691ed652` (fix F-2 (b),
parent `eb04b8d`), under protocol version 6. Gate M6 rests on the runs of this proof, on one commit and one protocol
version.

## 1. M1 and the copy

M1 at `5c4db9d` (2026-10-27, about 18:39 +07, contract §D form): `git show main:<path>` and `git show 5c4db9d…:<path>`
for the protocol and the PHASE 3 plan, each exit zero; protocol `7ae0707f895f39dee4e4ec8e5c3b92bafac28c6c583750fa7875205f65490fb3`
and plan `6129aaa83342671766876ceb6ac93f5d0e2b8568fd41621b8bd0345efa77aade` on both; `cmp` of the two copies of each exit
zero; latest §17 row: version 6, `bb5e224a821527a06e4cabc801a765df925b5e36`, `7ae0707f…`. PASS. The `rtk` hook check
(`wc -l` on two files, own command) ended with `243 total`.

`C` = `/Users/tranhien/credit09-test-copies/08-5c4db9df3e0c`, made from commit `5c4db9df3e0c44b66063609ec0b637d2691ed652`
by `git archive --format=tar -o $C/archive.tar <commit> src tests`, run from the repository root.

| Item | Value |
|---|---|
| `archive.tar` | SHA-256 `938f2eb3ee7cf8dd9241af4c17c8195699155f258be730beffe93f291bd676ec` |
| `name-list.txt` (`tar -tf`) | SHA-256 `b31a8318f274d646222d271bbb45ea1c3414a3f9be3d20042c1647771c6fa77c`, the same as copies 06 and 07. Checked from the tar headers against copy 07: 65 entries, 57 regular files, 8 directories, no symlink or hard link, no other member type, no path outside `src/` and `tests/`, no `conftest`, no name added or missing, the same order. Extracted without waiting under N-P2-2 (a) |
| `pytest-step32-empty.ini` | SHA-256 `8250d20f42b419af40706490ead78aabab9feba93eab09a3f626e3de5256e1f4` (P0-17), copied with `cp -n` from copy 07 |
| `tree/` | extracted with `mkdir $C/tree && tar -xf $C/archive.tar -C $C/tree` at about 18:40 +07; 57 files, 9 directories with `tree/` itself, no symlink; names as the archive; no `tests/conftest.py` |
| against copy 07 | SHA-256 compared file by file, no content shown: 56 files byte-equal; only `src/models/runner.py` differs, SHA-256 `f9b85ad26a683fdb9537bc092a8e7ade81deb7f27e6fdf347f657c2a9737954b` (K2 of `commit-set-pha4-fix2-draft-01.md`) |

## 2. Tests under U-3

The eleven files marked by the Owner (OD32-10) are in the tree and in no node-ID set below; none was read. No function
of `tests/test_models_runner.py` is under U-3.

## 3. Import closure and fixtures, through the structure view

Tool: `structure_view_r7.py` of `step32-contract-r7/tools-rev3/`, run from `$C/tree` under `/bin/bash` with `s=$?` right
after the call; one call, exit zero, standard error empty (`$C/sv-stderr-1.txt`, tested with `[ -s ]`, never shown).

| # | File | Mode | Result |
|---|---|---|---|
| 1 | `src/models/runner.py` (copy 08) | full | the same as view 1 of P4-R in every part: imports at import time (`__future__`, `contextlib`, `io`, `json`, `os`, `platform`, `resource`, `signal`, `struct`, `subprocess`, `sys`, `threading`, `time`, `warnings`, `dataclasses`, `importlib.metadata`, `pathlib`, `numpy`, `pandas`, `sklearn.exceptions`, `.artifacts`, `.fold_procedure`, `.pipeline_common`, `.pipeline_onehot`, `.pipeline_woe`); imports in a function (`src.pipeline.splits`, `src`); calls at import time (`frozenset`, `struct.Struct`, `dataclass`); file-access calls only in functions (`Path` of arguments and of `src.__file__`, `os.open(os.devnull, O_WRONLY)`, `pd.read_parquet` of in-memory bytes, `frame.to_parquet` to a buffer, `run_directory.mkdir`, `work_directory.mkdir`, `work_directory.iterdir`); process and environment calls only in functions (`os.environ.get(name)`, `subprocess.Popen` with `stderr=DEVNULL`, `cwd=work_directory`, `env=child_environment()`, `start_new_session`) |

- The view shows `CHILD_ENTRY` only as a module-level assignment (literals are shown as their types). Its content, from
  the implementer's own file under OD32-14 (last commit `5c4db9d`, `f9b85ad2…954b` committed and in the working tree,
  `git diff --quiet HEAD --` exit 0): `import os, sys; names = sorted(os.environ); sys.path.insert(0, sys.argv[1]); from
  src.models import runner; sys.exit(runner.child_main(sys.argv[1], names))`. The new first steps read the names of the
  child's environment (never a value) and open no file.
- **`load_development_rows` is unchanged:** the diff of F-2 (b) (`pha4-record-draft-05.md` §3, 12 added and 7 removed
  lines) touches only the comment and the string of `CHILD_ENTRY`, `_process_facts` (its parameters and the
  `environment_names` line) and `child_main` (its parameters, one docstring line, its two calls of `_process_facts`).
  The import of the split module inside `load_development_rows` is the same line as before.
- Byte-equal to copy 07, so their views are those of P4-R2 §3 and P4-R §3: `tests/test_models_runner.py` (view 1 of
  P4-R2), `src/models/scorer.py` and `src/models/artifacts.py` (views 2 and 3 of P4-R), `src/__init__.py` and
  `src/pipeline/__init__.py` (views 5 and 6 of P4-R); and, through P3-R2 §3, `src/models/__init__.py`, `tests/__init__.py`,
  `pipeline_common.py`, `pipeline_onehot.py`, `pipeline_woe.py`, `fold_procedure.py` and `test_models_import_origin.py`.
- Import closure of every node ID: as in P4-R2 §3; `src/pipeline/splits.py` and `src/loading.py` are not in it (Q-3c no,
  Owner 18:07; the test file and `load_development_rows` unchanged).
- Children: each fold-job child runs `CHILD_ENTRY` above; after the names it imports `src.models.runner`, whose
  import-time closure is unchanged.
- Fixtures: as in P4-R2 §3 (none defined, none `autouse`; built-in `tmp_path`, `monkeypatch`, `capsys`; no
  `conftest.py`, `--noconftest` set).

## 4. Paths, writes, processes, git

As P4-R2 §4, with `C` = copy 08. The change of F-2 (b) adds no path, no write and no process: the child reads the names
of its own environment before its imports and passes them in memory to its record. During a run the writes are inside
`$C/pytest-tmp/` and the files `$C/table-stderr-1.txt` and `-2.txt`. Nothing is written in `$C/tree`; each block checks
afterwards that it holds 57 files, 9 directories, no symlink and the names of the archive. Nothing in the copy is read
with `cat` or `grep`; the JUnit report only through `test_results_table_r7.py`; each standard-error file tested with
`[ -s ]` and compared with `cmp -s` against `$R/fixed-line-table-tool-r7.txt` (SHA-256
`81b272ebe1f6c8b30fd10c8d842632b68fe5954fbd916f547d5d229510e6abff`).

## 5. Questions of contract §F.2 item 6

Answered by the view, by the implementer from its own files (OD32-14), or by the Owner earlier:

- **Q-1 no.** As P4-R2; the new first steps of `CHILD_ENTRY` open no file.
- **Q-2 no.** No fixture is defined; the built-in fixtures are not `autouse`.
- **Q-3, test file: no** (byte-equal to copy 07). **Q-3b no** (Owner, 17:27; `scorer.py` byte-equal). **Q-3c no**
  (Owner, 18:07; `tests/test_models_runner.py` byte-equal and `load_development_rows` unchanged, §3).
- **Q-4 yes** (Owner, 17:27; the call in `load_development_rows` unchanged, §3).
- **Q-5 no.** The child now reads the names of its environment at start, never a value, and neither a path nor a seed
  comes from it; the rest as P4-R2.
- **Q-6 no.** No `conftest` in the name list; `--noconftest` set.

No new question for the Owner: the only change is in the implementer's own file, read under OD32-14.

## 6. Node-ID sets; the import-origin test first in each; functions in file order

The same as P4-R2 §6. `F` = `tests/test_models_runner.py`.

- **Run 1:** `tests/test_models_import_origin.py` and the 48 functions of `F` that load no booster library in the test
  process (every function except the two of run 2).
- **Run 2:** `tests/test_models_import_origin.py`, `F::test_booster_fitted_steps_record_the_inner_fit_and_the_refit_rows`
  and `F::test_no_early_stopping_score_reaches_outputs_logs_or_artifacts`.

## 7. Exact commands (after the acceptance), run one after the other

Run 1:

```bash
/bin/bash <<'EOF'
C=/Users/tranhien/credit09-test-copies/08-5c4db9df3e0c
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
C=/Users/tranhien/credit09-test-copies/08-5c4db9df3e0c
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

Each block is given to `/bin/bash` as a quoted here-document, its text unchanged (D-4 (a)); the blocks are those of
P4-R2 §7 with `C` set to copy 08. The console output of pytest is discarded and never shown; the report is never opened
directly; the standard-error files are never shown. Each run is started in the background of the implementer's session
and its output read when it ends.

## 8. Expected results

- **Run 1:** 113 rows in the order of P4-R2 §8 (A the import-origin test; B to DI the 48 functions, rows AF to AR the
  three LD-1 functions), pytest exit zero, every row passed, total line
  `total: passed DI, failed none, error none, skipped none`. Row C, failed at `eb04b8d`, is expected `[I]` to pass: the
  child now records the names it received at start, which D-1 showed are the built set plus `LC_CTYPE` and
  `__CF_USER_TEXT_ENCODING` (`pha4-record-draft-04.md` §3). Every other row passed at `eb04b8d` and is expected to pass
  again.
- **Run 2:** 5 rows (A the import-origin test; B, C `test_booster_fitted_steps_record_the_inner_fit_and_the_refit_rows`;
  D, E `test_no_early_stopping_score_reaches_outputs_logs_or_artifacts`), pytest exit zero, total line
  `total: passed E, failed none, error none, skipped none`.
- Each run then shows `table tool exit: zero`, `table tool stderr: empty`, `tree: files 57, directories 9, symlinks 0`
  and `tree names: as the archive`.

**Map to M6:** as P4-R2 §8 (isolation and environment cleaning: B to E, X and CC; structured classification: F to U;
the timing-mode storage controls and P-2: X, Y, CH and Z to AD; the UD-71 check: AE to AR; A1: AY to BF; the fitted-step
record: AV to AX and run 2 B, C; the column-guard record: AT, AU; the scorer: CD to DI; no early-stopping score: run 2 D,
E).

**Known risks `[UNVERIFIED]`:** row C may fail on an assertion other than the environment names (its message is never
shown); the assumptions A-1 and A-3 of `pha4-record-draft-01.md` (rows Y and run 2), which held at `eb04b8d`; XGBoost and
LightGBM with their OpenMP runtimes in one test process in run 2 (passed at `eb04b8d`); the run time.

## 9. PASS rule and stops

As P4-R2 §9:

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
