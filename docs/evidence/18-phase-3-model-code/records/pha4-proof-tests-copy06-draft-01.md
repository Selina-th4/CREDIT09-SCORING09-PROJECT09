# STEP 3.2 — Pha 4 proof P4-R: the runner, scorer and artifacts tests in copy 06 (draft 01)

**Status:** for the Owner's acceptance (contract §E; plan §2). Written by the implementer on 2026-10-27 at 17:11 +07
(`date` before the write: 17:11:05), in the session "Step 3.2 Pha 4", under the Owner's messages headed "Owner, 16:54
NGÀY 27/10/2026" and "Owner, 17:01 NGÀY 27/10/2026". Nothing of it has been run. A run without the Owner's acceptance
line naming the SHA-256 of this file is BLOCKED. Two items wait for the Owner before acceptance: the answers to the
questions of §5 and the choice F-1 of §6.

**Commit and version.** The runs run on copy 06, made from commit `011030dee8788c9e2eab2e153872b3ec49bd4f86` (the Pha 4
commit, parent `1dd8c13`), under protocol version 6. M1 at that commit PASS (§1). Gate M6 rests on the runs of this
proof, on one commit and one protocol version.

## 1. M1 and the copy

M1 at `011030d` (2026-10-27, about 16:56 +07, contract §D form): `git show main:<path>` and `git show 011030d…:<path>`
for the protocol and the PHASE 3 plan, each exit zero; protocol `7ae0707f895f39dee4e4ec8e5c3b92bafac28c6c583750fa7875205f65490fb3`
and plan `6129aaa83342671766876ceb6ac93f5d0e2b8568fd41621b8bd0345efa77aade` on both; `cmp` of the two copies of each exit
zero; latest §17 row: version 6, `bb5e224a821527a06e4cabc801a765df925b5e36`, `7ae0707f…`. PASS. The `rtk` hook check
(`wc -l` on two files, own command) ended with `243 total` at the start of each turn.

`C` = `/Users/tranhien/credit09-test-copies/06-011030dee878`, made from commit `011030dee8788c9e2eab2e153872b3ec49bd4f86`
by `git archive --format=tar -o $C/archive.tar <commit> src tests`, run from the repository root.

| Item | Value |
|---|---|
| `archive.tar` | SHA-256 `37f85d0a2001d24883ff7830d1814665c5a9b993b89307c531237ef0871acdf4` |
| `name-list.txt` (`tar -tf`) | SHA-256 `b31a8318f274d646222d271bbb45ea1c3414a3f9be3d20042c1647771c6fa77c`; saved as `pha4-name-list-06-011030dee878.txt` (same SHA-256). Checked from the tar headers against the name list of copy 05 (SHA-256 `36e4b37ee83559f1f3fcc04d9864bd4c1a676914276be4fc851cc608494a69a0`): 65 entries, 57 regular files, 8 directories, no symlink or hard link, no other member type, no path outside `src/` and `tests/`, no `conftest`; added exactly `src/models/artifacts.py`, `src/models/runner.py`, `src/models/scorer.py`, `tests/test_models_runner.py`; no name missing. Extracted without waiting under N-P2-2 (a) (decision sheet 2026-10-26 draft 15) |
| `pytest-step32-empty.ini` | SHA-256 `8250d20f42b419af40706490ead78aabab9feba93eab09a3f626e3de5256e1f4` (P0-17), copied with `cp -n` from copy 01 |
| `tree/` | extracted with `mkdir $C/tree && tar -xf $C/archive.tar -C $C/tree` at about 17:07 +07; 57 files, 9 directories with `tree/` itself, no symlink; names as the archive; no `tests/conftest.py` |
| the STEP 3.2 files in `tree/` | the four new files equal to K2 of the Pha 4 commit set: `artifacts.py` `7428dd24…291e`, `runner.py` `9b62b039…637c`, `scorer.py` `105544d5…2274`, `test_models_runner.py` `a423b35f…5fdb`; `pipeline_common.py` `436eb40f…`, `pipeline_onehot.py` `a4baeeb7…`, `pipeline_woe.py` `a525d978…`, `fold_procedure.py` `c261711d…`, `test_models_import_origin.py` `26d8c4af…`, `test_models_fold_procedure.py` `c508f567…`, `test_models_pipeline_common.py` `639d27c8…`, `test_models_pipeline_onehot.py` `53ed2b83…`, `test_models_pipeline_woe.py` `76679da4…`, each equal to its committed file |
| against copy 05 | the 53 common files are byte-equal to those of copy 05 (SHA-256 compared file by file, no content shown); only the four new files differ |

## 2. Tests under U-3

- The eleven files marked by the Owner (OD32-10) are in the tree and in no node-ID set below; none was read.
- By Q-3, answered by the view (§5): the three LD-1 functions of `tests/test_models_runner.py`,
  `test_development_rows_come_from_one_load_development_call_and_pass_their_checks`,
  `test_development_rows_of_another_form_are_refused_before_any_fit` (ten cases) and
  `test_development_rows_that_fail_the_identifier_check_are_refused` (two cases): kind of need, the import of
  `src.pipeline.splits` at run time, whose module-level statements build paths into `artifacts/` and `data/`. They are
  in no node-ID set below, recorded "not run in the copy", never counted as PASS. Consequence and fix option: §6.

## 3. Import closure and fixtures, through the structure view

Tool: `structure_view_r7.py` of `step32-contract-r7/tools-rev3/`, run from `$C/tree` under `/bin/bash` with `s=$?` right
after each call; the twelve calls exit zero with an empty standard error (`$C/sv-stderr-1.txt` to `-12.txt`, tested
with `[ -s ]`, never shown). Full mode only on the four files the implementer created in Pha 4; module-level mode on the
files of L-4 and G-1.

| # | File | Mode | What runs at import time | File-access calls | Process and environment calls |
|---|---|---|---|---|---|
| 1 | `src/models/runner.py` | full | imports of `__future__`, `contextlib`, `io`, `json`, `os`, `platform`, `resource`, `signal`, `struct`, `subprocess`, `sys`, `threading`, `time`, `warnings`, `dataclasses`, `importlib.metadata`, `pathlib`, `numpy`, `pandas`, `sklearn.exceptions`, `.artifacts`, `.fold_procedure`, `.pipeline_common`, `.pipeline_onehot`, `.pipeline_woe`; calls `frozenset`, `struct.Struct`, `dataclass`; `src.pipeline.splits` and `src` imported only inside functions | in functions only: `Path` of arguments and of `src.__file__`; `os.open(os.devnull, O_WRONLY)` in the child; `pd.read_parquet` of in-memory bytes; `frame.to_parquet` to a buffer; `run_directory.mkdir`, `work_directory.mkdir`, `work_directory.iterdir` | in functions only: `os.environ.get(name)` (thread variables, in the child); `subprocess.Popen` with `stderr=DEVNULL`, `cwd=work_directory`, `env=child_environment()`, `start_new_session` |
| 2 | `src/models/scorer.py` | full | imports of `__future__`, `argparse`, `json`, `os`, `re`, `subprocess`, `sys`, `pathlib`, `numpy`, `pandas`, `sklearn.metrics`, `.artifacts`; calls `re.compile`; `sys.exit` and `main` appear only in the `if __name__ == "__main__"` block, which does not run on import | in functions only: `Path` of the run directories; `read_bytes`, `is_file`, `iterdir`; `pd.read_parquet(path, columns=…)`; `output.exists`, `output.write_bytes` | in functions only: `subprocess.run` with `env=git_environment()`, `stdin=DEVNULL`, `capture_output`, `timeout` |
| 3 | `src/models/artifacts.py` | full | imports of `__future__`, `hashlib`, `json`, `re`, `pathlib`, `numpy`, `pyarrow`, `pyarrow.parquet`, `.pipeline_common`, `.pipeline_onehot`, `.pipeline_woe`; calls `re.compile` and `pa.schema` with the `pa` type constructors | in functions only: `open(path, 'rb')`, `open(path, 'ab')`, `Path` of arguments, `exists`, `mkdir`, `rglob('*')`, `is_file`, `is_dir`, `write_bytes` | none |
| 4 | `tests/test_models_runner.py` | full | imports of `ast`, `hashlib`, `json`, `os`, `struct`, `subprocess`, `sys`, `pathlib`, `numpy`, `pandas`, `pyarrow.parquet`, `pytest`, `sklearn.metrics`, `src.models` (artifacts, fold_procedure, runner, scorer, pipeline_common), `src.models.pipeline_onehot`, `src.models.pipeline_woe`; calls `Path(__file__).resolve()`, `str`, `sys.path.insert`, `np.full`, `hashlib.sha256`, `pytest.mark.parametrize` and module helpers that build in-memory records; `xgboost` and `lightgbm` imported only inside one helper | `Path(__file__)` at import time; in functions: reads, writes, `mkdir`, `iterdir`, `rglob('*')` and `pq.read_table` on paths under `tmp_path`; `path.read_text` of the three source files under `TREE_ROOT`; `Path('unused-run-directory')` (a name only, never created) | in functions only: `subprocess.run` (git in a temporary repository, §4); `monkeypatch.setenv` (§5 Q-5) |
| 5 | `src/__init__.py` | module level | nothing | none | none |
| 6 | `src/pipeline/__init__.py` | module level | nothing | none | none |
| 7 | `src/pipeline/splits.py` | module level | imports of `__future__`, `ast`, `hashlib`, `math`, `pathlib`, `numpy`, `pandas`, `pyarrow`, `pyarrow.compute`, `pyarrow.parquet`, `sklearn.model_selection`, `src.config`, `src.pipeline.evidence`, `src.pipeline.staging.PARQUET_OPTIONS`; call `Path` | at import time: thirteen `Path(<literal>)` constructions: one under `artifacts/`, ten under `data/sealed/`, two under `docs/evidence/<N>-holdout-seal/`; none opened | none |
| 8 | `src/config.py` | module level | import of `__future__`; assignments | none | none |
| 9 | `src/pipeline/evidence.py` | module level | imports of `__future__`, `hashlib`, `json`, `pathlib` | none | none |
| 10 | `src/pipeline/staging.py` | module level | imports of `__future__`, `hashlib`, `pathlib`, `numpy`, `pandas`, `pyarrow` (compute, csv, parquet), `src.loading.read_header` | none | none |
| 11 | `src/paths.py` | module level | imports of `__future__`, `pathlib`; calls `Path` and `Path().resolve` | at import time: `Path(__file__)` | none |
| 12 | `src/loading.py` (G-1) | module level | imports of `__future__`, `csv`, `hashlib`, `dataclasses`, `pathlib`, `src.paths.DATA_RAW`; calls `dataclass` and `RawFileSpec` | none | none |

- The other modules of the import closure of the node-ID sets (`src/models/__init__.py`, `tests/__init__.py`,
  `pipeline_common.py`, `pipeline_onehot.py`, `pipeline_woe.py`, `fold_procedure.py`, `test_models_import_origin.py`)
  are byte-equal to copy 05; their views are those of proof P3-R2 §3 (imports only, no call at import time; no file
  access but `Path(__file__)` and `Path(module.__file__)` in the import-origin test).
- Views 5 to 12 matter only for the three LD-1 functions, which import `src.pipeline.splits` at run time through the
  target string of `monkeypatch.setattr`; `runner.py` imports it only inside `load_development_rows`, so the collection of
  the test file and every other test leave it unimported. Its closure is `src`, `src.pipeline`, `splits`, `config`,
  `evidence`, `staging`, `loading` and `paths`, with no further module of the repository (G-2 not needed).
- Fixtures: none defined, none `autouse`; no `conftest.py`, `--noconftest` set. Built-in fixtures requested: `tmp_path`
  (under `$C/pytest-tmp`), `monkeypatch` (environment variables in the test process; the stand-in of `load_development`
  in the U-3 functions; recording wrappers of `XGBClassifier.fit` and `LGBMClassifier.fit` through
  `pytest.MonkeyPatch.context` in one helper), `capsys` (the scorer's status line).
- The `sys.path.insert` puts `$C/tree` first on `sys.path` (D-P1-2 (a)). Third-party libraries load from
  `/Users/tranhien/venvs/credit09-py312`, read only.

## 4. Paths, writes, processes, git

- Every path a test opens, lists or writes is under `tmp_path`, inside `$C/pytest-tmp/`: run directories, their `work/`
  folders, fold-job logs, manifests, column maps and WOE tables, synthetic Parquet files, `scores.json`, the synthetic
  split file of the U-3 functions, and the temporary git repositories. The only reads inside `$C/tree` are
  `path.read_text` of `src/models/runner.py`, `scorer.py` and `artifacts.py` (static tests). Glob roots: `rglob('*')` on a
  run directory under `tmp_path` (tests and `artifacts.directory_artifacts`, `artifacts.storage_violations`), and
  `iterdir` on a work directory or the scoring-runs folder under `tmp_path`. No other glob.
- Outside the tree and the base folder: the null device (`os.devnull` written by each child; `subprocess.DEVNULL` for
  each child's standard error and each git command's standard input; `GIT_CONFIG_GLOBAL=os.devnull` in the scorer's git
  environment), the venv interpreter and libraries, and `/usr/bin/git` with its installed files, all read only.
- Child processes: `runner.run_fold_job` starts `<venv python> -I -B -c <entry> $C/tree` per fold-job, in its own
  process group, `cwd` and `HOME` and `TMPDIR` in the run's `work/` under `tmp_path`, with the environment of
  `child_environment` (PATH `/usr/bin:/bin`, thread variables, plugin autoload and bytecode writing off); the child
  imports `src` from `$C/tree` and writes nothing there.
- Git (contract §E, "Git in tests"): the scorer tests create a repository with `git init` under `tmp_path`, holding a
  synthetic plan and protocol at the scorer's two paths, and commit them with a fixed synthetic author; the scorer runs
  `git -C <that repository> diff --quiet HEAD -- <path>`, `show HEAD:<path>` and `rev-parse HEAD`. Every git command runs
  with `scorer.git_environment()`: `GIT_CONFIG_GLOBAL=/dev/null`, `GIT_CONFIG_NOSYSTEM=1`, `GIT_OPTIONAL_LOCKS=0`,
  `LC_ALL=C`, PATH `/usr/bin:/bin`. One case runs `git -C <tmp_path>/no-repository …` on a folder that does not exist,
  which fails at once. No git command runs in the copy outside these temporary repositories.
- During a run the writes are inside `$C/pytest-tmp/` (cleared by pytest at the start of each run) and the files
  `$C/table-stderr-1.txt` and `-2.txt`. Nothing is written in `$C/tree`; each block checks afterwards that it holds 57
  files, 9 directories, no symlink and the names of the archive.
- Nothing in the copy is read with `cat` or `grep`: the JUnit report only through `test_results_table_r7.py`, each
  standard-error file tested with `[ -s ]` and compared with `cmp -s` against `$R/fixed-line-table-tool-r7.txt`
  (SHA-256 `81b272ebe1f6c8b30fd10c8d842632b68fe5954fbd916f547d5d229510e6abff`), `R` =
  `/Users/tranhien/CREDIT09-local-drafts/step32-execution`. No test writes a diagnostic file, so the mask tool is not
  needed.

## 5. Questions of contract §F.2 item 6

Answered by the view, or by the implementer from its own files (OD32-14):

- **Q-1 no.** The test code opens, lists and writes only under the tree and the base folder (§4); the null device and
  the installed software of §4 are the same kind of use as in the earlier proofs and in the §E command.
- **Q-2 no.** No fixture is defined; the built-in fixtures of §3 are not `autouse`.
- **Q-3, test file and new code: no.** `TREE_ROOT`, `MODELS_DIRECTORY` and the three source paths are inside the tree.
- **Q-3, `src.pipeline.splits`: yes** (view 7): thirteen module-level `Path` constructions into `artifacts/`, `data/` and
  `docs/evidence/`. It applies to the three LD-1 functions, the only tests that import the module; they go to U-3 (§2).
- **Q-5 no.** `monkeypatch.setenv` plants `GIT_DIR`, `PYTHONPATH`, `PYTHONSTARTUP`, `PYTHONHOME`, `PYTEST_PLUGINS`,
  `PYTEST_DEBUG`, `PYTEST_ADDOPTS` and a marker in the test process for two tests, to show that no child receives them;
  no test code reads them. The only environment read is `os.environ` in the child (its variable names and thread
  variables), neither a path nor a seed.
- **Q-6 no.** No `conftest` in the name list; `--noconftest` set.

For the Owner, yes or no in a line of the day's decision sheet:

- **Q-3b (the view cannot show it).** In `src/models/scorer.py`, the module-level constants `PLAN_PATH` and
  `PROTOCOL_PATH` are the relative strings `plans/260925-roadmap-phase-0-10/execution-plan-phase-3.md` and
  `plans/260925-roadmap-phase-0-10/protocol-phase-3.md`; function `committed_state` uses them only as
  `git -C <root> diff --quiet HEAD -- <path>` and `git -C <root> show HEAD:<path>`, and no `Path` is built from them.
  To look at: those two constants, `committed_state`, and in `tests/test_models_runner.py` the helpers `_repository`
  and `_check`, which give the root as a temporary repository under `tmp_path`. Question: does a module-level assignment
  of the scorer build a path into the repository? The implementer's reading is no. The test file imports the scorer at
  module level, so a "yes" puts the scorer in the import closure of every function of the file and sends the whole file
  to U-3: runs 1 and 2 would not run.
- **Q-4 (the view never shows a signature).** The new code calls `splits.load_development(<one pathlib.Path, positional
  argument, no keyword>)` once, in `src/models/runner.py`, function `load_development_rows`: `split_file = Path(split_file)`
  then `splits.load_development(split_file)`. To open: `src/pipeline/splits.py`, function `load_development`, its
  parameter list. Question: does `splits.load_development` accept that call? `access_scan` is not called by the new code.
  A "no" is BLOCKED. Under F-1 (a) of §6 the call is not exercised in the copy, so this answer is its only check in
  STEP 3.2; its return form stays open item O-5 of `pha4-record-draft-01.md`.

## 6. Q-3 and LD-1: consequence for M6 and the fix option F-1

**Consequence.** With the three LD-1 functions under U-3, the runs below exercise neither the call of
`splits.load_development` from `load_development_rows`, nor the form check `development_form_problems`, nor the path from
a loaded frame to UD-71. M6 names "the UD-71 check": its identifier rule stays tested by
`test_development_identifier_check_needs_equal_sets_and_the_pinned_split_hash` (row AE of run 1), which calls
`check_development_identifiers` directly and imports no split module. The contract gives the "PASS when every other test
passes" reading only for M9 and M13 (U-3 row), so how M6 reads with LD-1 untested is the Owner's decision. LD-1 itself
(the Owner's conditions (1) to (3) of 16:24) would then rest on the static check, this proof's Q-4 and the open item O-5.

**F-1, for the Owner to choose; the implementer changes no code before the choice.**

- **(a) Keep.** Run this proof as written on copy 06; the three functions stay "not run in the copy"; M6 is read on run
  1 and run 2 with the gap stated; an open item for the STEP 3.3 contract: test the load path before the first real
  call.
- **(b) Test-only fix commit.** In `tests/test_models_runner.py`, helper `_load` only: replace
  `monkeypatch.setattr("src.pipeline.splits.load_development", load_development)` with an in-memory stand-in module, so
  that no test imports `src/pipeline/splits.py` or `src/loading.py`:

  ```python
  stand_in = types.ModuleType("src.pipeline.splits")
  stand_in.load_development = load_development
  monkeypatch.setitem(sys.modules, "src.pipeline.splits", stand_in)
  monkeypatch.setattr(src.pipeline, "splits", stand_in, raising=False)
  ```

  with `import types` and `import src.pipeline` added to the imports (`src/pipeline/__init__.py` is empty, view 6). The
  `from src.pipeline import splits` inside `load_development_rows` then finds the stand-in, also when another test of the
  full suite has imported the real module, and the three functions leave U-3. `runner.py` is not changed. Then: the
  Owner's hygiene test and commit set, copy 07 from the fix commit, and a new proof P4-R2 with the three functions back in
  run 1, so that M6 rests on one commit, as M5 did with copy 05. The check that the real module has an attribute
  `load_development` (record assumption A-7) is then left to Q-4.

The implementer recommends (b): it gives M6 complete evidence for every item of the Pha 4 row at the cost of one small
test commit and one more copy.

## 7. Node-ID sets; the import-origin test first in each; functions in file order

`F` = `tests/test_models_runner.py`. A parametrised function is selected whole (§E).

- **Run 1:** `tests/test_models_import_origin.py` and the 45 functions of `F` that load no booster library in the test
  process: every function except the three LD-1 functions (U-3) and the two of run 2.
- **Run 2:** `tests/test_models_import_origin.py`, `F::test_booster_fitted_steps_record_the_inner_fit_and_the_refit_rows`
  and `F::test_no_early_stopping_score_reaches_outputs_logs_or_artifacts`, the two functions that fit XGBoost and LightGBM
  inside the test process. Both are parametrised over the two boosters, so both libraries load in one process (known
  risk, §9). In run 1 every booster is fitted in a child process.

## 8. Exact commands (after the acceptance), run one after the other

Run 1:

```bash
/bin/bash <<'EOF'
C=/Users/tranhien/credit09-test-copies/06-011030dee878
R=/Users/tranhien/CREDIT09-local-drafts/step32-execution
T=/Users/tranhien/CREDIT09-local-drafts/step32-contract-r7/tools-rev3
PY=/Users/tranhien/venvs/credit09-py312/bin/python
F=tests/test_models_runner.py
rm -f "$C/pytest-tmp/report.xml"
cd "$C/tree" && env -i HOME="$HOME" PATH=/usr/bin:/bin PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONDONTWRITEBYTECODE=1 GIT_CEILING_DIRECTORIES=/Users/tranhien/credit09-test-copies "$PY" -I -B -m pytest -c "$C/pytest-step32-empty.ini" --rootdir="$C/tree" --noconftest -p no:cacheprovider --import-mode=importlib --basetemp="$C/pytest-tmp" --junitxml="$C/pytest-tmp/report.xml" -q --tb=no -rN --disable-warnings tests/test_models_import_origin.py "$F::test_child_environment_is_built_from_the_allow_list_only" "$F::test_each_fold_job_runs_in_its_own_isolated_child" "$F::test_timeout_terminates_the_child_and_halts_the_run" "$F::test_child_error_is_classified_from_its_record" "$F::test_classification_reads_the_exit_status_the_frames_and_the_record_only" "$F::test_booster_without_a_confirmed_stop_blocks_its_job_and_halts_the_run" "$F::test_predictions_pass_through_the_pipe_and_are_hashed_in_the_parent" "$F::test_timing_run_writes_no_prediction_file_and_no_model_object" "$F::test_rerun_comparison_measures_a_difference_in_memory_only" "$F::test_prediction_hash_follows_the_registered_serialisation" "$F::test_prediction_hash_blocks_non_finite_values_and_repeated_keys" "$F::test_development_identifier_check_needs_equal_sets_and_the_pinned_split_hash" "$F::test_split_fold_keeps_the_label_out_of_the_validation_rows" "$F::test_column_guard_runs_on_every_configuration_before_any_child" "$F::test_column_guard_record_shows_that_the_key_column_is_no_predictor" "$F::test_fitted_step_record_names_the_fold_train_rows_of_every_step" "$F::test_column_map_holds_the_sentinel_indicator_and_never_the_key_column" "$F::test_column_map_refuses_the_key_column_and_sources_outside_the_configuration" "$F::test_x_run_column_map_has_no_external_source_predictor" "$F::test_woe_tables_have_their_format_and_meet_their_constraints" "$F::test_woe_table_check_refuses_tables_that_break_a_constraint" "$F::test_woe_selection_holds_k_predictors_when_k_is_at_most_the_eligible_count" "$F::test_woe_selection_constraint_fails_when_k_exceeds_the_eligible_count" "$F::test_fold_artifacts_are_written_only_by_t_and_x_configuration_jobs" "$F::test_fold_job_spec_refuses_what_the_registered_jobs_do_not_allow" "$F::test_new_code_calls_no_data_loader_and_no_seal_function" "$F::test_fitting_and_scoring_are_separate_commands" "$F::test_every_child_and_git_command_runs_in_a_cleaned_environment" "$F::test_scorer_reads_the_statuses_and_job_kinds_that_the_runner_writes" "$F::test_canonical_json_sorts_keys_without_spaces_and_ends_with_a_newline" "$F::test_identifiers_hash_ignores_the_order_and_keeps_repeats" "$F::test_run_directories_follow_the_registered_layout" "$F::test_storage_check_names_every_path_a_run_may_not_hold" "$F::test_approval_check_passes_with_s_one_filled_and_a_committed_next_approval" "$F::test_approval_check_blocks_a_missing_ambiguous_revoked_or_stale_approval_and_an_open_s_one" "$F::test_approval_check_blocks_an_uncommitted_plan_or_protocol" "$F::test_scorer_checks_and_reads_only_the_committed_plan_and_protocol" "$F::test_approval_check_blocks_incomplete_timing_evidence" "$F::test_approval_check_blocks_a_next_approval_that_an_earlier_run_consumed" "$F::test_run_approval_never_authorises_a_launch_and_cannot_yet_pass" "$F::test_u_hash_comparison_gives_every_job_its_outcome" "$F::test_registered_metrics_are_computed_on_each_fold_and_averaged" "$F::test_investigation_status_uses_the_registered_trigger" "$F::test_scoring_command_scores_an_approved_run_with_the_registered_metrics" "$F::test_scoring_command_refuses_with_exit_status_two_and_writes_no_scores" > /dev/null 2>&1; status=$?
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
C=/Users/tranhien/credit09-test-copies/06-011030dee878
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

## 9. Expected results

Run 1, 100 rows, pytest exit zero, total line `total: passed CV, failed none, error none, skipped none`:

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
| AF | `test_split_fold_keeps_the_label_out_of_the_validation_rows` |
| AG | `test_column_guard_runs_on_every_configuration_before_any_child` |
| AH | `test_column_guard_record_shows_that_the_key_column_is_no_predictor` |
| AI to AK | `test_fitted_step_record_names_the_fold_train_rows_of_every_step` (3 cases) |
| AL | `test_column_map_holds_the_sentinel_indicator_and_never_the_key_column` |
| AM to AR | `test_column_map_refuses_the_key_column_and_sources_outside_the_configuration` (6 cases) |
| AS | `test_x_run_column_map_has_no_external_source_predictor` |
| AT | `test_woe_tables_have_their_format_and_meet_their_constraints` |
| AU | `test_woe_table_check_refuses_tables_that_break_a_constraint` |
| AV to AX | `test_woe_selection_holds_k_predictors_when_k_is_at_most_the_eligible_count` (3 cases) |
| AY | `test_woe_selection_constraint_fails_when_k_exceeds_the_eligible_count` |
| AZ | `test_fold_artifacts_are_written_only_by_t_and_x_configuration_jobs` |
| BA to BK | `test_fold_job_spec_refuses_what_the_registered_jobs_do_not_allow` (11 cases) |
| BL to BN | `test_new_code_calls_no_data_loader_and_no_seal_function` (3 cases) |
| BO | `test_fitting_and_scoring_are_separate_commands` |
| BP | `test_every_child_and_git_command_runs_in_a_cleaned_environment` |
| BQ | `test_scorer_reads_the_statuses_and_job_kinds_that_the_runner_writes` |
| BR | `test_canonical_json_sorts_keys_without_spaces_and_ends_with_a_newline` |
| BS | `test_identifiers_hash_ignores_the_order_and_keeps_repeats` |
| BT | `test_run_directories_follow_the_registered_layout` |
| BU | `test_storage_check_names_every_path_a_run_may_not_hold` |
| BV | `test_approval_check_passes_with_s_one_filled_and_a_committed_next_approval` |
| BW to CG | `test_approval_check_blocks_a_missing_ambiguous_revoked_or_stale_approval_and_an_open_s_one` (11 cases) |
| CH, CI | `test_approval_check_blocks_an_uncommitted_plan_or_protocol` (plan, protocol) |
| CJ | `test_scorer_checks_and_reads_only_the_committed_plan_and_protocol` |
| CK to CM | `test_approval_check_blocks_incomplete_timing_evidence` (3 cases) |
| CN | `test_approval_check_blocks_a_next_approval_that_an_earlier_run_consumed` |
| CO | `test_run_approval_never_authorises_a_launch_and_cannot_yet_pass` |
| CP | `test_u_hash_comparison_gives_every_job_its_outcome` |
| CQ | `test_registered_metrics_are_computed_on_each_fold_and_averaged` |
| CR | `test_investigation_status_uses_the_registered_trigger` |
| CS | `test_scoring_command_scores_an_approved_run_with_the_registered_metrics` |
| CT to CV | `test_scoring_command_refuses_with_exit_status_two_and_writes_no_scores` (3 cases) |

Run 2, 5 rows, pytest exit zero, total line `total: passed E, failed none, error none, skipped none`: A the import-origin
test; B, C `test_booster_fitted_steps_record_the_inner_fit_and_the_refit_rows` (XGBoost, LightGBM); D, E
`test_no_early_stopping_score_reaches_outputs_logs_or_artifacts` (XGBoost, LightGBM).

Each run then shows `table tool exit: zero`, `table tool stderr: empty`, `tree: files 57, directories 9, symlinks 0` and
`tree names: as the archive`.

**Map to M6.** Isolation, environment cleaning and the timeout: B to E, X; structured classification: F to U; the
unconfirmed stop of a booster: V, W; P-2 and the timing-mode storage controls: X, Y, BU; the re-run comparison and the
hash: Z to AD; the UD-71 identifier rule: AE (the load path: U-3, §6); the column guard and its record: AG, AH; the
fitted-step record: AI to AK and run 2 B, C; A1 with the S2 indicator entry and the `SK_ID_CURR` constraint: AL, AM to
AS; A2 and R-P4-1: AT to AY; fold-artifact rules and job refusals: AZ to BK; no data loader, no seal function, no
`data/` or `artifacts/` path, separate fit and scoring commands and the cleaned environment of every subprocess: BL to
BP; the scorer's refusal and approval check, its git checks, the U hash comparison, the metrics and the command: BQ to
CV; no early-stopping score in outputs, logs or artifacts: run 2 D, E.

**Known risks `[UNVERIFIED]`:** the assumptions A-1 to A-3 of the record (XGBoost predictions as float32, row Y; only
`LC_CTYPE` and `__CF_USER_TEXT_ENCODING` added to a child's environment by the system, row C; a confirmed stop of both
boosters at N_max 1000 on the synthetic data, rows Y and run 2); XGBoost and LightGBM with their OpenMP runtimes in one
test process in run 2; `/usr/bin/git` usable with PATH `/usr/bin:/bin` and no `HOME` (rows BV to CV); the run time.

## 10. PASS rule and stops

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

## 11. Safety

No data is read; no path under `data/`, `artifacts/` or `docs/` exists in the copy; the three functions that import
`src.pipeline.splits` do not run; no file of the repository is opened by the runs; no test of the repository runs; every
file the runs write is inside `$C`; no git command runs in the copy outside the tests' temporary repositories; nothing in
the copy is read with `cat` or `grep`.
