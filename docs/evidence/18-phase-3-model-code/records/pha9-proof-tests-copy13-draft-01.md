# STEP 3.2 — Pha 9 proof P9-R: the node-ID set of M9 in copy 13, for M13 (draft 01)

**Status:** for the Owner's acceptance (contract §E, "Proof before each run"; §D, M13; plan §3, Pha 9), before the
runs of M13 on copy 13. Draft 01, written by the implementer on 2026-10-29 at 02:23 +07 (`date` before the write:
02:23:24), in the session "Step 3.2 pha 9", under the Owner's messages headed "Owner, 02:03 NGÀY 29/10/2026" (item
(4): this proof on the form of P7-R draft 02, with only the copy path, the commit, the name list and the lines that
name this run as M13 changed) and "Owner, 02:15 NGÀY 29/10/2026" (P9-Q1 to P9-Q6). Its base is P7-R draft 02
(`pha7-proof-tests-copy12-draft-02.md`, SHA-256 `e64cdd95da680d9a0d484714ff50647339661c92086a80ddaf144d4b323f35f5`),
the proof of M9, accepted by the Owner at 19:38 +07 on 2026-10-28 and run as predicted (`pha7-record-draft-05.md` §3
and §4); the commands, the script pins, the predictions, the stops and the hygiene test are those of P7-R draft 02.
Nothing of it has been run. A run without the Owner's acceptance line naming the SHA-256 of this file and of the
scripts outside it that its blocks run (§4, S32p-2) is BLOCKED.

**Commit and version.** The runs run on copy 13, made from the merge commit
`9a263c27e0aa79809552fef2d2907a3f4141dbd8` on `main` (the Owner's merge of `step-3-2-models` at
`6b722550fe2c06c54ab0a8dc252d868db9884949` into `main` at `ed288a1dc978848d1bde3dae26e10bf1a93cc57c` after AG-3),
under protocol version 6. Gate M13 rests on these runs, on one commit and one copy, after its comparison part (§1).
The closure record, the seal checks at closure (M10, last part) and AG-4 are not part of this proof.

## 1. M1 and the copy

- **M1** at `9a263c2` on `main` at the start of Pha 9, in the turn of the Owner's message of 02:15 +07 (contract §D
  form, under `/bin/bash`, each exit stated before the block, no pipe character): `git rev-parse HEAD`
  `9a263c27e0aa79809552fef2d2907a3f4141dbd8` and `git rev-parse --abbrev-ref HEAD` `main`; `git show <ref>:<path>` for
  `main`, the branch head `6b722550fe2c06c54ab0a8dc252d868db9884949` and `HEAD`, each written to a file and hashed: the
  protocol `7ae0707f895f39dee4e4ec8e5c3b92bafac28c6c583750fa7875205f65490fb3` and the PHASE 3 plan
  `6129aaa83342671766876ceb6ac93f5d0e2b8568fd41621b8bd0345efa77aade` at all three; `git diff --quiet HEAD --` on both
  exit zero; one §17 heading in each plan copy, the §17 sections of the branch head and of `main` each equal to that of
  `HEAD` (`cmp` exit zero twice); the last §17 row holds the protocol SHA-256 once and commit
  `bb5e224a821527a06e4cabc801a765df925b5e36` once, and no other row the protocol SHA-256. **PASS.** The `rtk` check of
  the Pha (`wc -l` on two files, a command of its own, in the turn of the Owner's message of 02:03 +07) ended with
  `716 total`.
- **The merge commit.** M1 printed `HEAD` `9a263c27e0aa79809552fef2d2907a3f4141dbd8` on `main`; its parents
  `ed288a1dc978848d1bde3dae26e10bf1a93cc57c` and `6b722550fe2c06c54ab0a8dc252d868db9884949`, and the branch
  `step-3-2-models` at `6b722550fe2c06c54ab0a8dc252d868db9884949`, are as the Owner gave them (02:03 +07) and as
  `decision-sheet-2026-10-29-draft-06.md` A.2 records them (B12, B13).
- **Copy 13.** `C` = `/Users/tranhien/credit09-test-copies/13-9a263c27e0aa`, made with `mkdir $C`, then, from the
  repository root, `git archive --format=tar -o $C/archive.tar 9a263c27e0aa79809552fef2d2907a3f4141dbd8 src tests`
  and `tar -tf $C/archive.tar > $C/name-list.txt` (D-1 (a)), under `/bin/bash` in the turn of the Owner's message of
  02:15 +07, each exit stated before the block and zero.

| Item | Value |
|---|---|
| `archive.tar` | SHA-256 `62a507e19c63b7f41f282adb5d23a0610d59051522b4a9845b38a73f0b927073` (differs from copy 12 as expected: the archive header carries the commit) |
| `name-list.txt` | SHA-256 `d3abff80f10061b0da7fee618b4472900f470354c7e9e8a032b0b47a3e629d08`, equal to the name list of copy 12 (`cmp` exit zero, against `pha7-name-list-12-f4b35a1abe6f.txt`, its SHA-256 checked first); kept as `pha9-name-list-13-9a263c27e0aa.txt` in `step32-execution/` (copied with `cp -n` to a path checked absent; `cmp` exit zero) |
| names (N-P2-2 (a)) | the 67 names of copy 12, in the same order: no name added or missing, no path outside `src/` and `tests/`, no `conftest`; the tar headers were not read by a separate script (P9-Q3 (b)): the tree check below finds no symlink and no other entry |
| `pytest-step32-empty.ini` | SHA-256 `8250d20f42b419af40706490ead78aabab9feba93eab09a3f626e3de5256e1f4` (P0-17), copied with `cp -n` from copy 12 (`shasum -a 256 -c` OK) |
| `tree/` | extracted with `mkdir $C/tree` and `tar -xf $C/archive.tar -C $C/tree`; checked with `pha7_copy_tree_check_r2.py` (§4), its SHA-256 checked first: `tree: files 59, directories 9, symlinks 0, other 0`, `tree names: as the archive`, exit zero, standard error empty (written to the session's scratchpad, outside the copy) |

**M13, comparison part** (contract §D; P9-Q4 (a), the Owner, 02:15 +07): `diff -rq` of `tree/src` and of `tree/tests`
of copy 12 and copy 13, each output to the null device and each exit status turned into a word: `src: same`, `tests:
same`. No hash list was kept (S32a-19, design R-B). Copy 13 is therefore the same as copy 12, the branch-head copy of
M9, under `src/` and `tests/`, and the node-ID set of M9 runs here under the proof of P7-R draft 02 with only the copy
changed.

Copy 13 holds only the archive, the name list, the configuration file and the tree. No git, `cat`, `grep` or `awk`
command ran in the copy; `git archive` ran from the repository root and wrote only `$C/archive.tar`.

## 2. Tests under U-3

Each file below is not run in the copy and is never counted as PASS; each keeps its earlier STEP evidence (U-3). Listed
by file, with the kind of need, never a value. The advisory session checked on 2026-10-28 (the Owner's message of
18:05 +07) that the branch touches under `src/` and `tests/` only files new on the branch (seven under `src/models/`,
eight `tests/test_models_*`), so the import closure of every test of the base is unchanged from the base.

**(a) Marked by the Owner at the name-list view of copy 01** (OD32-26), never read; kind of need: a raw-data check or
an imitation of `src/loading.py`, the marking criterion of §0:

- `tests/test_assemble.py`
- `tests/test_holdout_seal.py`
- `tests/test_installments.py`
- `tests/test_loading.py`
- `tests/test_phase2_handoff.py`
- `tests/test_pos_card.py`
- `tests/test_previous.py`
- `tests/test_regression.py`, with the limitation of O-7 (OD32-31): not run outside the copy either (P7-O7 (b)); the
  limitation goes to evidence 18
- `tests/test_staging.py`
- `tests/test_duplicates.py`
- `tests/test_config.py`

**(b) Decided at this proof** (G-3; §F.2 item 6), not read further:

| File | Kind of need | Decision |
|---|---|---|
| `tests/test_audit_features.py` | its import closure holds `src/pipeline/regression.py`, which L7-P4 (a) leaves without a structure view, so the proof cannot be completed within the granted reads | P7-U1 (Owner, 17:21) |
| `tests/test_phase3_intake.py` | it loads a file by path at import time (`spec_from_file_location`, `exec_module`); the path is not shown in the module-level mode | P7-U2 (Owner, 17:21) |
| `tests/test_application.py` | Q-3 "yes" from view 13: a module-level assignment of its import closure (`src/pipeline/splits.py`) builds a path into `data/` or `artifacts/` | P7-U3 (a) (Owner, 18:05) |
| `tests/test_bureau.py` | the same | P7-U3 (a) (Owner, 18:05) |
| `tests/test_leakage_audit.py` | it imports `PROJECT_ROOT` and the evidence module, whose use is in function bodies, outside the module-level mode | P7-U4 (a) (Owner, 18:05) |
| `tests/test_feature_contract.py` | Q-1 and Q-5 need its function bodies, outside the module-level mode | P7-U5 (Owner, 18:05) |

Under P7-U3 (a) the view of `src/pipeline/staging.py`, which `src/pipeline/splits.py` imports, was not made.

**Run in the copy:** the eight new test files of the branch and `tests/test_code_hygiene.py`. U-3 holds 17 files.

**Form of the U-3 record in M13 (S32p-10).** In the record of M13, as in that of M9 and in evidence 18, each of the 17 files is written on a
line of its own, in the form `<file> | not run in the copy | <kind of need>`, the kind of need as in the lists above,
the line passed through the inner mask as the results table is (a file name with a numeric character shows masked);
none of them is counted as PASS.

## 3. Import closure and fixtures, through the structure view

Tool: `structure_view_r7.py` of `step32-contract-r7/tools-rev3/` (SHA-256
`f5a0bb64a9b8ad0e3cfe686d59c04903ea079d2d61edd6e9208f904e45debadb`), run at Pha 7 from the tree of copy 12 under `/bin/bash` with the exit
status taken right after the call; each call exit zero with an empty standard error, tested with `[ -s ]` and never
shown. Views 1 to 7 kept their standard error in `sv-stderr-p7-1.txt` to `-7.txt` of copy 12; views 8 to 22 in the session's
scratchpad, outside the copy (P7-B1 (a)). The views are not made again on copy 13, whose `src/` and `tests/` are
the same as those of copy 12 (§1, M13 comparison).

| # | File | Grant, mode | What runs at import time |
|---|---|---|---|
| 1 | `tests/test_application.py` | G-3, module level | imports `src.config`, `src.features.application`, `src.paths.PROJECT_ROOT`, `src.pipeline.evidence`, `src.pipeline.splits`; calls `pytest.fixture`, `pytest.mark.parametrize`; no file access |
| 2 | `tests/test_audit_features.py` | G-3, module level | imports as view 1 plus `src.pipeline.regression`, `copy`, `json`, `numpy`, `pyarrow`; calls local functions (`_script`, `_stop`, `_entry`, `_record`, `_registry`) and a string `replace`; no file access at module level |
| 3 | `tests/test_bureau.py` | G-3, module level | imports `src.config`, `src.features.bureau`, `PROJECT_ROOT`, `src.pipeline.evidence`, `src.pipeline.splits`; calls `pytest.fixture` and builds synthetic tables; no file access |
| 4 | `tests/test_code_hygiene.py` | G-3, module level | imports `ast`, `io`, `re`, `tokenize`, `pathlib.Path`, `pytest`; `Path(__file__)` |
| 5 | `tests/test_feature_contract.py` | G-3, module level | imports `src.contracts.feature_contract`, `src.contracts.leakage_audit`, `src.features.application`; builds a `pyarrow` schema; no fixture, no file access |
| 6 | `tests/test_leakage_audit.py` | G-3, module level | imports the two contract modules, `src.features.application`, `src.features.bureau`, `PROJECT_ROOT`, `src.pipeline.evidence`; calls only `pytest.mark.parametrize` |
| 7 | `tests/test_phase3_intake.py` | G-3, module level | imports the standard library, `numpy`, `pandas`, `pyarrow`, `pyarrow.parquet`; `Path(__file__)`; `spec_from_file_location`, `module_from_spec` and `exec_module` load a file by path, the path not shown |
| 8 | `src/__init__.py` | L-4, module level | nothing |
| 9 | `src/paths.py` | L-4, module level | imports `pathlib.Path`; calls `Path().resolve`, `Path`; eleven assignments; file access `Path(__file__)` |
| 10 | `src/config.py` | L-4, module level | imports only `__future__`; twelve assignments; no call |
| 11 | `src/pipeline/__init__.py` | L-4, module level | nothing |
| 12 | `src/pipeline/evidence.py` | L-4, module level | imports `hashlib`, `json`, `pathlib.Path`; no call |
| 13 | `src/pipeline/splits.py` | L-4, module level | imports `numpy`, `pandas`, `pyarrow`, `sklearn.model_selection`, `src.config`, `src.pipeline.evidence`, `src.pipeline.staging`; thirteen `Path` constructions at import time: one under the artifacts folder, ten under the sealed folder of the data folder, two under the evidence folder of the seal (Q-3, §2) |
| 14 | `src/loading.py` | G-1, module level | imports `csv`, `hashlib`, `dataclass`, `Path`, `.paths: DATA_RAW`; calls `dataclass` and its own class; no file access |
| 15 | `src/contracts/__init__.py` | G-2/G-3, module level | nothing |
| 16 | `src/contracts/feature_contract.py` | G-2/G-3, module level | imports `re`, `src.config`; calls `re.compile` |
| 17 | `src/contracts/leakage_audit.py` | G-2/G-3, module level | imports `re`, `collections.Counter`, `src.config`, three names of `feature_contract`; calls `re.compile` |
| 18 | `src/features/__init__.py` | G-2/G-3, module level | nothing |
| 19 | `src/features/application.py` | G-2/G-3, module level | imports `pyarrow`, `src.config`, the two contract modules; no call |
| 20 | `src/features/bureau.py` | G-2/G-3, module level | imports `re`, `numpy`, `pandas`, `pyarrow`, `pyarrow.compute`, `src.config`, the two contract modules, `src.features.aggregation`; no call |
| 21 | `src/features/aggregation.py` | G-2/G-3, module level | imports `numpy`, `pandas`, `src.config`; no call |
| 22 | `tests/test_code_hygiene.py` | L-5, full (P7-B2 (a)) | imports `ast`, `io`, `re`, `tokenize`, `pathlib.Path`, `pytest`, none in a function; at import time `Path().resolve`, `Path`, `re.compile`, `pytest.mark.parametrize`; in functions `<expr>.rglob('*.py')` and `path.read_text(encoding='utf-<N>')`; no write call; no process or environment call |

- **The eight new test files** and `src/models/`: copy 13 is the same as copy 12 (§1), which is byte-equal to copy 11, so their views are those of P6-R §3
  and of the proofs it cites (P1-R §3, P2-R §3, P3-R2 §3, P4-R3 §3, P5-R2 §3). The import closure of every new node ID
  is that of those proofs: the `src.models` modules, the standard library and the pinned third-party libraries;
  `src/pipeline/splits.py` and `src/loading.py` are in the import closure of no node ID (P4-R3 §3, Q-3c no; P6-R §3):
  the only import of the split module in the new code is inside `runner.load_development_rows`.
- **The hygiene test:** its closure is the standard library and `pytest` (view 22). Its root `ROOT` is `parents[1]` of
  `Path(__file__).resolve()`, which is `$C/tree` in the copy, and no assignment of it holds an absolute path or a path
  into `data/` or `artifacts/` (the Owner's own read of the file, 18:05 +07).
- **Fixtures:** none is defined in the nine files that run, none is `autouse`; the built-in fixtures the new tests
  request are `tmp_path`, `tmp_path_factory`, `monkeypatch` and `capsys` (earlier proofs §3); no `conftest.py` exists in
  the tree and `--noconftest` is set.
- **Children:** the runner tests and the S8 study start fold-job children as P4-R3 §3 and P6-R §3 describe: the venv's
  interpreter with `-I -B`, standard error to the null device, their own session, working directory, `HOME` and
  `TMPDIR` under `$C/pytest-tmp`, the allow-list environment of `runner.child_environment`.
- Third-party libraries load from `/Users/tranhien/venvs/credit09-py312`, read only. The `sys.path.insert` of each new
  test file puts `$C/tree` first on `sys.path` (D-P1-2 (a)).

## 4. Paths, writes, processes, git

- Every new test builds its rows in memory or in the pytest base folder; none opens an input file (earlier proofs §4).
- The hygiene test lists every `*.py` file under `$C/tree` and reads each as text; in the copy only `src/` and `tests/`
  exist there, so it covers only the exported paths (§E, "Hygiene test"). It writes nothing.
- **Never-read files read by the hygiene test (S32p-5).** Among those files are `src/loading.py`, never read except
  through the structure view, the eleven tests marked under OD32-26 and the six other files of U-3: the hygiene test
  opens them as text inside the test process. M9 and §E require this test in the copy over the exported paths. Nothing
  of that text is shown: a failure message can reach only `report.xml`, which nothing opens directly; the table tool
  parses it in memory and prints only the class, the name and the outcome of each row; the copy root lies outside every
  backup (§E). The Owner accepted this read as contained (19:17 +07).
- During a run the writes are inside `$C/pytest-tmp/` (the pytest base folder, which pytest clears when a test of the run
  first asks for a temporary path, every run having such a test and no result-file name repeating across runs, S32p-7
  (e): the JUnit report, the result files of the library checks, of the S8 study and of the fold-procedure diagnostics,
  the children's work directories and the temporary repositories of the runner and scorer tests, as P4-R3 §4 and the
  proofs it cites describe) and, outside it, the standard-error files `$C/table-stderr-<run>.txt`,
  `$C/mask-stderr-<run>-<k>.txt` and `$C/tree-check-stderr-<run>.txt`. Nothing is written in `$C/tree`: `-B`,
  `PYTHONDONTWRITEBYTECODE=1` and `-p no:cacheprovider` are set, and each block checks afterwards that the tree holds 59
  files, 9 directories, no symlink, no other entry and the names of the archive.
- Outside the tree and the base folder: the null device and installed software (the venv), read only; the tools of
  `$T` and the fixed-line files and `pha7_copy_tree_check_r2.py` of `$R`, read only.
- No git command runs in the copy; `GIT_CEILING_DIRECTORIES` is set; the tests run git only in temporary repositories
  they create under the base folder (§E, "Git in tests"). Nothing in the copy is read with `cat` or `grep`; the JUnit
  report only through `test_results_table_r7.py`; result files only through `mask_numeric_r7.py`; each standard-error
  file tested with `[ -s ]` and, for the two tools, compared with `cmp -s` against `$R/fixed-line-table-tool-r7.txt`
  (SHA-256 `81b272ebe1f6c8b30fd10c8d842632b68fe5954fbd916f547d5d229510e6abff`) or `$R/fixed-line-mask-tool-r7.txt`
  (SHA-256 `f91b31a915d568059179b922a32feb22a1e1bac2e969e6b51502b31626eabfa1`).
- **Change from the blocks of the earlier proofs (P7-R1).** The earlier blocks checked the tree with
  `find`, `wc`, `sort` and `comm` joined by pipes; P7-R1 forbids the pipe character in a command that measures an exit
  status. Those two lines are replaced by `pha7_copy_tree_check_r2.py` (`$R`, SHA-256
  `080bd40e8a7e1600aefc56e5e985acc46277cba9284609f0eeba6243a725355b`), which replaces `pha7_copy_tree_check.py` of draft 01
  (kept as written) under S32p-1: it reads only the member headers of `$C/archive.tar`, opened as an uncompressed tar
  (`mode="r:"`, S32p-7 (f)), and the entry names under `$C/tree`; `os.walk` raises on a directory it cannot list, so
  every listing error, a missing tree included, reaches one fixed line on standard error and exit two; it also counts
  the entries that are neither a regular file, a directory nor a symlink (S32p-7 (g)). It prints `tree: files <n>,
  directories <n>, symlinks <n>, other <n>` and the names line, and exits zero after printing them.
- **Script pins (S32p-2).** Each block of §7, before any other command, checks the SHA-256 of every script outside this
  proof that it runs, with `shasum -a 256 -c` on a here-string, with no pipe character: `test_results_table_r7.py`
  (`9a7b7361bbcea2577b46846d920f5b0b4bedd21eaa1735a936dedc3928aa6eeb`) and `pha7_copy_tree_check_r2.py` in every block, and
  `mask_numeric_r7.py` (`7999162b73f501d2f46ca97479fd8ab3706a40486628b4cc6f5abee7f619ef6b`) in runs 1 and 3. A mismatch prints
  `script pins: differ - stop` and ends the block. The Owner's acceptance line names the SHA-256 of this proof and of
  these scripts.

## 5. Questions of contract §F.2 item 6

- **The eight new test files:** unchanged from copy 11, so the answers of P6-R §5 and of the proofs it cites stand: Q-1
  no; Q-2 no; Q-3 no (the only module-level path is `TREE_ROOT`, the tree of the copy), Q-3b no and Q-3c no (Owner,
  2026-10-27 17:27 and 18:07 +07); Q-4 yes (Owner, 17:27 +07; the call in `load_development_rows` unchanged); Q-5 no;
  Q-6 no.
- **`tests/test_code_hygiene.py`:** Q-1 no, Q-3 no, Q-5 no (Owner, 18:05 +07); Q-2 no and Q-6 no (view 22; no
  `conftest` in the name list; `--noconftest` set); Q-4 not used.
- **The six files of §2 (b):** sent to U-3 by the Owner's decisions, no further question.

No question is left for the Owner.

## 6. Node-ID sets; the import-origin test first in each; files and functions in file order

A parametrised function is selected whole (§E). The files follow each other in the order: the import-origin test,
`tests/test_models_pipeline_common.py`, `tests/test_models_pipeline_onehot.py`, `tests/test_models_pipeline_woe.py`,
`tests/test_models_fold_procedure.py`, `tests/test_models_runner.py`, `tests/test_models_library_checks.py`,
`tests/test_models_s8_study.py`, `tests/test_code_hygiene.py`. Every function of the eight new files is in exactly one
run, in the run of its last proof (P7-G (a)); the node IDs were compared with the commands of P1-R, P2-R, P3-R2, P4-R3,
P5-R2 and P6-R by a script under OD32-14 (every file's SHA-256 equal to the value of its last commit and `git diff
--quiet HEAD --` exit zero): none missing, none extra. Per file the inventory found (`pha7-record-draft-01.md` §3;
S32p-9): 21 test functions in the common file, 29 in the one-hot file, 28 in the WOE file, 50 in the fold-procedure
file, 50 in the runner file, 17 in the library-check file and 11 in the S8 file; the import-origin file is selected
whole.

- **Run 1** (126 node IDs; no booster library loaded in the test process, as run 1 of each earlier proof): the
  import-origin test; the whole common file (21 functions); 27 one-hot functions; the whole WOE file (28 functions); 26
  fold-procedure functions; 48 runner functions; 13 library-check functions; 8 S8 functions; the whole hygiene file.
- **Run 2** (15 node IDs; XGBoost only): the import-origin test; 1 one-hot, 11 fold-procedure, 1 library-check and 1 S8
  function.
- **Run 3** (20 node IDs; LightGBM only): the import-origin test; 1 one-hot, 13 fold-procedure, 3 library-check and 2
  S8 functions.
- **Run 4** (3 node IDs): the import-origin test and the two runner functions of P4-R3 run 2. As in P4-R2 and P4-R3,
  these two functions load both booster libraries, with their OpenMP runtimes, in one test process (P4-R3 §8, known
  risks); they passed there (AG-1 wording, `decision-sheet-2026-10-28-draft-04.md` A.3). The implementer's report of
  01:18 +07 said that the four-run grouping keeps "no process loads both boosters"; that is not true of run 4, and is
  corrected here.

## 7. Exact commands (after the acceptance), run one after the other

Run 1:

```bash
/bin/bash <<'EOF'
C=/Users/tranhien/credit09-test-copies/13-9a263c27e0aa
R=/Users/tranhien/CREDIT09-local-drafts/step32-execution
T=/Users/tranhien/CREDIT09-local-drafts/step32-contract-r7/tools-rev3
PY=/Users/tranhien/venvs/credit09-py312/bin/python
O=tests/test_models_pipeline_onehot.py
P=tests/test_models_fold_procedure.py
N=tests/test_models_runner.py
L=tests/test_models_library_checks.py
D=tests/test_models_s8_study.py
shasum -a 256 -c <<<"9a7b7361bbcea2577b46846d920f5b0b4bedd21eaa1735a936dedc3928aa6eeb  $T/test_results_table_r7.py
7999162b73f501d2f46ca97479fd8ab3706a40486628b4cc6f5abee7f619ef6b  $T/mask_numeric_r7.py
080bd40e8a7e1600aefc56e5e985acc46277cba9284609f0eeba6243a725355b  $R/pha7_copy_tree_check_r2.py" > /dev/null 2>&1; pins=$?
case "$pins" in 0) echo "script pins: as accepted";; *) echo "script pins: differ - stop"; exit 7;; esac
rm -f "$C/pytest-tmp/report.xml"
cd "$C/tree" && env -i HOME="$HOME" PATH=/usr/bin:/bin PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONDONTWRITEBYTECODE=1 GIT_CEILING_DIRECTORIES=/Users/tranhien/credit09-test-copies "$PY" -I -B -m pytest -c "$C/pytest-step32-empty.ini" --rootdir="$C/tree" --noconftest -p no:cacheprovider --import-mode=importlib --basetemp="$C/pytest-tmp" --junitxml="$C/pytest-tmp/report.xml" -q --tb=no -rN --disable-warnings tests/test_models_import_origin.py tests/test_models_pipeline_common.py "$O::test_encoder_gives_each_real_category_a_column_and_unknown_all_zeros" "$O::test_encoder_raises_on_a_value_outside_its_vocabulary" "$O::test_encoder_drop_covers_one_column_and_a_misaligned_input_raises" "$O::test_output_is_dense_float_with_a_recorded_schema" "$O::test_key_label_and_gender_columns_never_reach_the_output" "$O::test_preprocessor_refuses_key_label_or_gender_as_a_predictor" "$O::test_preprocessor_refuses_an_ineligible_predictor" "$O::test_unknown_branch_raises" "$O::test_categorical_missing_rare_and_unseen_rows_encode_as_specified" "$O::test_reserved_token_raises_in_fold_train_and_outside_it" "$O::test_infinite_numeric_value_raises_in_fold_train_and_outside_it" "$O::test_linear_branch_imputes_fold_train_medians_and_flags_missing_values" "$O::test_linear_branch_scales_continuous_predictors_only" "$O::test_binary_classification_is_decided_per_fold_from_fold_train_only" "$O::test_linear_branch_flags_the_sentinel_through_the_missing_indicator_only" "$O::test_tree_branch_adds_the_sentinel_indicator_and_keeps_missing_values" "$O::test_update_predictors_are_clipped_for_logistic_regression_only" "$O::test_linear_branch_fits_every_step_on_fold_train_rows_only" "$O::test_tree_branch_fits_only_the_normaliser_and_encoders_on_fold_train_rows" "$O::test_random_forest_accepts_missing_values_in_the_dense_output" "$O::test_dense_guard_refuses_a_sparse_matrix_with_missing_values" "$O::test_predictor_all_zero_in_fold_train_is_neutral_at_prediction" "$O::test_predictor_all_one_in_fold_train_is_neutral_at_prediction" "$O::test_predictor_missing_in_fold_train_is_neutral_at_prediction" "$O::test_predictor_all_one_in_fold_train_stays_within_the_solver_bound" "$O::test_predictor_missing_in_fold_train_stays_within_the_solver_bound" "$O::test_logistic_solver_leaves_the_intercept_unpenalised" tests/test_models_pipeline_woe.py "$P::test_class_weights_give_positives_a_quarter_of_the_negative_mass" "$P::test_class_weights_come_from_the_training_labels_only" "$P::test_partition_without_both_classes_or_with_other_labels_raises" "$P::test_oversampling_keeps_every_row_and_adds_positives_up_to_one_to_four" "$P::test_oversampling_adds_nothing_at_the_class_ratio_and_refuses_beyond_it" "$P::test_undersampling_keeps_every_positive_and_draws_four_negatives_per_positive" "$P::test_undersampling_keeps_every_negative_when_fewer_than_four_per_positive" "$P::test_resampling_after_the_inner_split_draws_only_inner_fit_rows" "$P::test_resampled_rows_follow_each_mechanism_and_refuse_another" "$P::test_weighted_fit_sends_the_weights_to_the_last_pipeline_step_only" "$P::test_weights_reach_the_fitted_step" "$P::test_logistic_regression_integer_weights_match_duplicated_rows" "$P::test_difference_words_use_the_fixed_result_form" "$P::test_woe_tables_are_identical_with_and_without_weights" "$P::test_random_forest_draws_weighted_bootstrap_samples_of_the_registered_size" "$P::test_logistic_regression_has_the_registered_settings" "$P::test_registered_logistic_regression_fits_the_l_two_penalty" "$P::test_woe_logistic_regression_has_the_baseline_and_the_tuned_settings" "$P::test_random_forest_has_the_registered_settings" "$P::test_inner_split_is_one_stratified_tenth_of_the_fold_train" "$P::test_fit_once_fits_the_whole_fold_train_and_predicts_the_validation_rows" "$P::test_logistic_regression_and_woe_binning_take_no_random_draws" "$P::test_random_forest_fits_are_repeatable" "$P::test_stop_confirmation_accepts_only_a_consistent_stop_record" "$P::test_refit_with_other_rounds_than_the_confirmed_count_is_rejected" "$P::test_unconfirmed_scope_names_every_kind_of_run_and_other_inputs_are_refused" "$N::test_child_environment_is_built_from_the_allow_list_only" "$N::test_each_fold_job_runs_in_its_own_isolated_child" "$N::test_timeout_terminates_the_child_and_halts_the_run" "$N::test_child_error_is_classified_from_its_record" "$N::test_classification_reads_the_exit_status_the_frames_and_the_record_only" "$N::test_booster_without_a_confirmed_stop_blocks_its_job_and_halts_the_run" "$N::test_predictions_pass_through_the_pipe_and_are_hashed_in_the_parent" "$N::test_timing_run_writes_no_prediction_file_and_no_model_object" "$N::test_rerun_comparison_measures_a_difference_in_memory_only" "$N::test_prediction_hash_follows_the_registered_serialisation" "$N::test_prediction_hash_blocks_non_finite_values_and_repeated_keys" "$N::test_development_identifier_check_needs_equal_sets_and_the_pinned_split_hash" "$N::test_development_rows_come_from_one_load_development_call_and_pass_their_checks" "$N::test_development_rows_of_another_form_are_refused_before_any_fit" "$N::test_development_rows_that_fail_the_identifier_check_are_refused" "$N::test_split_fold_keeps_the_label_out_of_the_validation_rows" "$N::test_column_guard_runs_on_every_configuration_before_any_child" "$N::test_column_guard_record_shows_that_the_key_column_is_no_predictor" "$N::test_fitted_step_record_names_the_fold_train_rows_of_every_step" "$N::test_column_map_holds_the_sentinel_indicator_and_never_the_key_column" "$N::test_column_map_refuses_the_key_column_and_sources_outside_the_configuration" "$N::test_x_run_column_map_has_no_external_source_predictor" "$N::test_woe_tables_have_their_format_and_meet_their_constraints" "$N::test_woe_table_check_refuses_tables_that_break_a_constraint" "$N::test_woe_selection_holds_k_predictors_when_k_is_at_most_the_eligible_count" "$N::test_woe_selection_constraint_fails_when_k_exceeds_the_eligible_count" "$N::test_fold_artifacts_are_written_only_by_t_and_x_configuration_jobs" "$N::test_fold_job_spec_refuses_what_the_registered_jobs_do_not_allow" "$N::test_new_code_calls_no_data_loader_and_no_seal_function" "$N::test_fitting_and_scoring_are_separate_commands" "$N::test_every_child_and_git_command_runs_in_a_cleaned_environment" "$N::test_scorer_reads_the_statuses_and_job_kinds_that_the_runner_writes" "$N::test_canonical_json_sorts_keys_without_spaces_and_ends_with_a_newline" "$N::test_identifiers_hash_ignores_the_order_and_keeps_repeats" "$N::test_run_directories_follow_the_registered_layout" "$N::test_storage_check_names_every_path_a_run_may_not_hold" "$N::test_approval_check_passes_with_s_one_filled_and_a_committed_next_approval" "$N::test_approval_check_blocks_a_missing_ambiguous_revoked_or_stale_approval_and_an_open_s_one" "$N::test_approval_check_blocks_an_uncommitted_plan_or_protocol" "$N::test_scorer_checks_and_reads_only_the_committed_plan_and_protocol" "$N::test_approval_check_blocks_incomplete_timing_evidence" "$N::test_approval_check_blocks_a_next_approval_that_an_earlier_run_consumed" "$N::test_run_approval_never_authorises_a_launch_and_cannot_yet_pass" "$N::test_u_hash_comparison_gives_every_job_its_outcome" "$N::test_registered_metrics_are_computed_on_each_fold_and_averaged" "$N::test_investigation_status_uses_the_registered_trigger" "$N::test_scoring_command_scores_an_approved_run_with_the_registered_metrics" "$N::test_scoring_command_refuses_with_exit_status_two_and_writes_no_scores" "$L::test_result_lines_use_the_fixed_forms" "$L::test_library_versions_are_the_pinned_versions" "$L::test_optuna_suggestions_follow_the_registered_search_spaces" "$L::test_optuna_log_and_integer_suggestions_sample_their_registered_scale" "$L::test_optuna_caught_failure_marks_the_trial_failed_and_the_study_continues" "$L::test_optuna_exception_outside_catch_stops_the_study" "$L::test_optuna_callback_sees_failed_trials_and_its_stop_starts_no_new_trial" "$L::test_optuna_time_limit_starts_no_new_trial_and_never_stops_a_running_one" "$L::test_random_forest_float_leaf_share_with_bootstrap_and_float_max_samples" "$L::test_quantile_binning_with_repeated_quantile_edges_reports_fewer_bins" "$L::test_logistic_regression_coefficients_map_to_the_source_predictors" "$L::test_woe_logistic_regression_coefficients_map_to_the_selected_predictors" "$L::test_random_forest_impurity_importance_maps_to_the_source_predictors" "$D::test_result_labels_hold_no_numeric_character" "$D::test_difference_words_use_the_fixed_result_form" "$D::test_memory_band_follows_the_ratio_to_the_estimate" "$D::test_comparison_lines_use_the_fixed_forms" "$D::test_fold_train_holds_a_category_that_only_the_changed_minimum_makes_rare" "$D::test_logistic_regression_determinism_study" "$D::test_woe_logistic_regression_determinism_study" "$D::test_random_forest_determinism_study" tests/test_code_hygiene.py > /dev/null 2>&1; status=$?
case "$status" in 0) echo "pytest exit: zero";; 1) echo "pytest exit: one";; *) echo "pytest exit: other";; esac
"$PY" -I -B "$T/test_results_table_r7.py" "$C/pytest-tmp/report.xml" "$status" 2> "$C/table-stderr-1.txt"; tool=$?
case "$tool" in 0) echo "table tool exit: zero";; 2) echo "table tool exit: two";; *) echo "table tool exit: other - stop (OD32-12)";; esac
if [ ! -s "$C/table-stderr-1.txt" ]; then echo "table tool stderr: empty"; elif cmp -s "$C/table-stderr-1.txt" "$R/fixed-line-table-tool-r7.txt"; then echo "table tool stderr: the fixed line"; else echo "table tool stderr: other - stop (OD32-12)"; fi
k=0
for s in determinism-study-random-forest; do
k=$((k+1))
echo "result file: $s"
"$PY" -I -B "$T/mask_numeric_r7.py" "$C/pytest-tmp/$s.txt" 2> "$C/mask-stderr-1-$k.txt"; mask=$?
case "$mask" in 0) echo "mask tool exit: zero";; 2) echo "mask tool exit: two";; *) echo "mask tool exit: other - stop (OD32-12)";; esac
if [ ! -s "$C/mask-stderr-1-$k.txt" ]; then echo "mask tool stderr: empty"; elif cmp -s "$C/mask-stderr-1-$k.txt" "$R/fixed-line-mask-tool-r7.txt"; then echo "mask tool stderr: the fixed line"; else echo "mask tool stderr: other - stop (OD32-12)"; fi
done
"$PY" -I -B "$R/pha7_copy_tree_check_r2.py" "$C" 2> "$C/tree-check-stderr-1.txt"; check=$?
case "$check" in 0) echo "tree check exit: zero";; *) echo "tree check exit: other - stop";; esac
if [ ! -s "$C/tree-check-stderr-1.txt" ]; then echo "tree check stderr: empty"; else echo "tree check stderr: not empty - stop"; fi
EOF
```

Run 2:

```bash
/bin/bash <<'EOF'
C=/Users/tranhien/credit09-test-copies/13-9a263c27e0aa
R=/Users/tranhien/CREDIT09-local-drafts/step32-execution
T=/Users/tranhien/CREDIT09-local-drafts/step32-contract-r7/tools-rev3
PY=/Users/tranhien/venvs/credit09-py312/bin/python
O=tests/test_models_pipeline_onehot.py
P=tests/test_models_fold_procedure.py
N=tests/test_models_runner.py
L=tests/test_models_library_checks.py
D=tests/test_models_s8_study.py
shasum -a 256 -c <<<"9a7b7361bbcea2577b46846d920f5b0b4bedd21eaa1735a936dedc3928aa6eeb  $T/test_results_table_r7.py
080bd40e8a7e1600aefc56e5e985acc46277cba9284609f0eeba6243a725355b  $R/pha7_copy_tree_check_r2.py" > /dev/null 2>&1; pins=$?
case "$pins" in 0) echo "script pins: as accepted";; *) echo "script pins: differ - stop"; exit 7;; esac
rm -f "$C/pytest-tmp/report.xml"
cd "$C/tree" && env -i HOME="$HOME" PATH=/usr/bin:/bin PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONDONTWRITEBYTECODE=1 GIT_CEILING_DIRECTORIES=/Users/tranhien/credit09-test-copies "$PY" -I -B -m pytest -c "$C/pytest-step32-empty.ini" --rootdir="$C/tree" --noconftest -p no:cacheprovider --import-mode=importlib --basetemp="$C/pytest-tmp" --junitxml="$C/pytest-tmp/report.xml" -q --tb=no -rN --disable-warnings tests/test_models_import_origin.py "$O::test_xgboost_receives_no_categorical_feature" "$P::test_xgboost_weights_reach_the_fitted_step" "$P::test_xgboost_integer_weights_against_duplicated_rows_is_recorded" "$P::test_xgboost_has_the_registered_settings" "$P::test_xgboost_early_stop_is_confirmed_and_the_refit_uses_its_rounds" "$P::test_xgboost_inner_split_keeps_the_validation_fold_out_of_every_fit" "$P::test_xgboost_refit_uses_the_whole_fold_train_by_the_weighting_rule" "$P::test_xgboost_without_a_stop_reaches_n_max_and_is_not_refit" "$P::test_xgboost_stop_on_the_last_round_is_confirmed" "$P::test_xgboost_stopping_score_never_leaves_the_fold_procedure" "$P::test_xgboost_stop_follows_the_auc_curve_alone" "$P::test_xgboost_fold_procedure_is_repeatable" "$L::test_xgboost_total_gain_maps_to_the_source_predictors" "$D::test_xgboost_determinism_study" > /dev/null 2>&1; status=$?
case "$status" in 0) echo "pytest exit: zero";; 1) echo "pytest exit: one";; *) echo "pytest exit: other";; esac
"$PY" -I -B "$T/test_results_table_r7.py" "$C/pytest-tmp/report.xml" "$status" 2> "$C/table-stderr-2.txt"; tool=$?
case "$tool" in 0) echo "table tool exit: zero";; 2) echo "table tool exit: two";; *) echo "table tool exit: other - stop (OD32-12)";; esac
if [ ! -s "$C/table-stderr-2.txt" ]; then echo "table tool stderr: empty"; elif cmp -s "$C/table-stderr-2.txt" "$R/fixed-line-table-tool-r7.txt"; then echo "table tool stderr: the fixed line"; else echo "table tool stderr: other - stop (OD32-12)"; fi
"$PY" -I -B "$R/pha7_copy_tree_check_r2.py" "$C" 2> "$C/tree-check-stderr-2.txt"; check=$?
case "$check" in 0) echo "tree check exit: zero";; *) echo "tree check exit: other - stop";; esac
if [ ! -s "$C/tree-check-stderr-2.txt" ]; then echo "tree check stderr: empty"; else echo "tree check stderr: not empty - stop"; fi
EOF
```

Run 3:

```bash
/bin/bash <<'EOF'
C=/Users/tranhien/credit09-test-copies/13-9a263c27e0aa
R=/Users/tranhien/CREDIT09-local-drafts/step32-execution
T=/Users/tranhien/CREDIT09-local-drafts/step32-contract-r7/tools-rev3
PY=/Users/tranhien/venvs/credit09-py312/bin/python
O=tests/test_models_pipeline_onehot.py
P=tests/test_models_fold_procedure.py
N=tests/test_models_runner.py
L=tests/test_models_library_checks.py
D=tests/test_models_s8_study.py
shasum -a 256 -c <<<"9a7b7361bbcea2577b46846d920f5b0b4bedd21eaa1735a936dedc3928aa6eeb  $T/test_results_table_r7.py
7999162b73f501d2f46ca97479fd8ab3706a40486628b4cc6f5abee7f619ef6b  $T/mask_numeric_r7.py
080bd40e8a7e1600aefc56e5e985acc46277cba9284609f0eeba6243a725355b  $R/pha7_copy_tree_check_r2.py" > /dev/null 2>&1; pins=$?
case "$pins" in 0) echo "script pins: as accepted";; *) echo "script pins: differ - stop"; exit 7;; esac
rm -f "$C/pytest-tmp/report.xml"
cd "$C/tree" && env -i HOME="$HOME" PATH=/usr/bin:/bin PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONDONTWRITEBYTECODE=1 GIT_CEILING_DIRECTORIES=/Users/tranhien/credit09-test-copies "$PY" -I -B -m pytest -c "$C/pytest-step32-empty.ini" --rootdir="$C/tree" --noconftest -p no:cacheprovider --import-mode=importlib --basetemp="$C/pytest-tmp" --junitxml="$C/pytest-tmp/report.xml" -q --tb=no -rN --disable-warnings tests/test_models_import_origin.py "$O::test_lightgbm_receives_no_categorical_feature" "$P::test_lightgbm_weights_reach_the_fitted_step" "$P::test_lightgbm_integer_weights_against_duplicated_rows_is_recorded" "$P::test_lightgbm_has_the_registered_settings" "$P::test_lightgbm_leaf_share_is_converted_for_each_fit" "$P::test_lightgbm_early_stop_is_confirmed_and_the_refit_uses_its_rounds" "$P::test_lightgbm_inner_split_keeps_the_validation_fold_out_of_every_fit" "$P::test_lightgbm_refit_uses_the_whole_fold_train_by_the_weighting_rule" "$P::test_lightgbm_without_a_stop_reaches_n_max_and_is_not_refit" "$P::test_lightgbm_stop_on_the_last_round_is_not_confirmed" "$P::test_lightgbm_stopping_score_never_leaves_the_fold_procedure" "$P::test_lightgbm_stop_follows_the_auc_curve_alone" "$P::test_lightgbm_with_auc_only_as_an_evaluation_metric_is_rejected" "$P::test_lightgbm_fold_procedure_is_repeatable" "$L::test_lightgbm_leaf_minimum_counts_the_bagged_rows_of_each_tree" "$L::test_lightgbm_seed_and_the_bin_construction_sample" "$L::test_lightgbm_gain_maps_to_the_source_predictors" "$D::test_lightgbm_determinism_study" "$D::test_lightgbm_seed_with_more_fold_train_rows_than_the_bin_construction_sample" > /dev/null 2>&1; status=$?
case "$status" in 0) echo "pytest exit: zero";; 1) echo "pytest exit: one";; *) echo "pytest exit: other";; esac
"$PY" -I -B "$T/test_results_table_r7.py" "$C/pytest-tmp/report.xml" "$status" 2> "$C/table-stderr-3.txt"; tool=$?
case "$tool" in 0) echo "table tool exit: zero";; 2) echo "table tool exit: two";; *) echo "table tool exit: other - stop (OD32-12)";; esac
if [ ! -s "$C/table-stderr-3.txt" ]; then echo "table tool stderr: empty"; elif cmp -s "$C/table-stderr-3.txt" "$R/fixed-line-table-tool-r7.txt"; then echo "table tool stderr: the fixed line"; else echo "table tool stderr: other - stop (OD32-12)"; fi
k=0
for s in library-check-lightgbm-leaf-minimum library-check-lightgbm-bin-sample-seed determinism-study-lightgbm-bin-construction-sample; do
k=$((k+1))
echo "result file: $s"
"$PY" -I -B "$T/mask_numeric_r7.py" "$C/pytest-tmp/$s.txt" 2> "$C/mask-stderr-3-$k.txt"; mask=$?
case "$mask" in 0) echo "mask tool exit: zero";; 2) echo "mask tool exit: two";; *) echo "mask tool exit: other - stop (OD32-12)";; esac
if [ ! -s "$C/mask-stderr-3-$k.txt" ]; then echo "mask tool stderr: empty"; elif cmp -s "$C/mask-stderr-3-$k.txt" "$R/fixed-line-mask-tool-r7.txt"; then echo "mask tool stderr: the fixed line"; else echo "mask tool stderr: other - stop (OD32-12)"; fi
done
"$PY" -I -B "$R/pha7_copy_tree_check_r2.py" "$C" 2> "$C/tree-check-stderr-3.txt"; check=$?
case "$check" in 0) echo "tree check exit: zero";; *) echo "tree check exit: other - stop";; esac
if [ ! -s "$C/tree-check-stderr-3.txt" ]; then echo "tree check stderr: empty"; else echo "tree check stderr: not empty - stop"; fi
EOF
```

Run 4:

```bash
/bin/bash <<'EOF'
C=/Users/tranhien/credit09-test-copies/13-9a263c27e0aa
R=/Users/tranhien/CREDIT09-local-drafts/step32-execution
T=/Users/tranhien/CREDIT09-local-drafts/step32-contract-r7/tools-rev3
PY=/Users/tranhien/venvs/credit09-py312/bin/python
O=tests/test_models_pipeline_onehot.py
P=tests/test_models_fold_procedure.py
N=tests/test_models_runner.py
L=tests/test_models_library_checks.py
D=tests/test_models_s8_study.py
shasum -a 256 -c <<<"9a7b7361bbcea2577b46846d920f5b0b4bedd21eaa1735a936dedc3928aa6eeb  $T/test_results_table_r7.py
080bd40e8a7e1600aefc56e5e985acc46277cba9284609f0eeba6243a725355b  $R/pha7_copy_tree_check_r2.py" > /dev/null 2>&1; pins=$?
case "$pins" in 0) echo "script pins: as accepted";; *) echo "script pins: differ - stop"; exit 7;; esac
rm -f "$C/pytest-tmp/report.xml"
cd "$C/tree" && env -i HOME="$HOME" PATH=/usr/bin:/bin PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONDONTWRITEBYTECODE=1 GIT_CEILING_DIRECTORIES=/Users/tranhien/credit09-test-copies "$PY" -I -B -m pytest -c "$C/pytest-step32-empty.ini" --rootdir="$C/tree" --noconftest -p no:cacheprovider --import-mode=importlib --basetemp="$C/pytest-tmp" --junitxml="$C/pytest-tmp/report.xml" -q --tb=no -rN --disable-warnings tests/test_models_import_origin.py "$N::test_booster_fitted_steps_record_the_inner_fit_and_the_refit_rows" "$N::test_no_early_stopping_score_reaches_outputs_logs_or_artifacts" > /dev/null 2>&1; status=$?
case "$status" in 0) echo "pytest exit: zero";; 1) echo "pytest exit: one";; *) echo "pytest exit: other";; esac
"$PY" -I -B "$T/test_results_table_r7.py" "$C/pytest-tmp/report.xml" "$status" 2> "$C/table-stderr-4.txt"; tool=$?
case "$tool" in 0) echo "table tool exit: zero";; 2) echo "table tool exit: two";; *) echo "table tool exit: other - stop (OD32-12)";; esac
if [ ! -s "$C/table-stderr-4.txt" ]; then echo "table tool stderr: empty"; elif cmp -s "$C/table-stderr-4.txt" "$R/fixed-line-table-tool-r7.txt"; then echo "table tool stderr: the fixed line"; else echo "table tool stderr: other - stop (OD32-12)"; fi
"$PY" -I -B "$R/pha7_copy_tree_check_r2.py" "$C" 2> "$C/tree-check-stderr-4.txt"; check=$?
case "$check" in 0) echo "tree check exit: zero";; *) echo "tree check exit: other - stop";; esac
if [ ! -s "$C/tree-check-stderr-4.txt" ]; then echo "tree check stderr: empty"; else echo "tree check stderr: not empty - stop"; fi
EOF
```

Each block is given to `/bin/bash` as a quoted here-document, its text unchanged (D-4 (a)). Each block first checks
the script pins of §4 (S32p-2). The pytest line and the table-tool lines are those of P6-R §7 with `C` set to copy 13
and the file variables and node IDs of §6; the mask lines follow P6-R §7 with the result file named in full; the tree
check is the script of §4. The result files shown are only those behind the predicted failures, as their cause lines
(§8); the other result files the runs write are not shown, and the diagnostic lines that OD32-31 sends to evidence 18
come from the earlier records, not from these runs (S32p-6). No block holds the pipe character (P7-R1). The
console output of pytest is discarded and never shown; the report is never opened directly; the standard-error files
are never shown. Each run is started in the background of the implementer's session and its output read when it ends. Each block is
that of P7-R draft 02 §7 with only its line `C=` changed, to copy 13.

## 8. Expected results (fixed before any run; never changed after a result)

The tables are in the form of P0-J: `position | test | outcome`, one row per test case, positions and counts as letter
codes, `none` for zero; the module written `tests.test_models_…` or `tests.test_code_hygiene`; the S8 file shows
masked as `tests.test_models_s<N>_study` (§E). Row counts come from §8 of the earlier proofs, whose runs had the same
node IDs; the one-hot rows keep the positions of P1-R run 1, which had the same first 66 rows. The four runs of M9 on
copy 12 gave these results (`pha7-record-draft-05.md` §4).

- **Run 1:** 341 rows, pytest exit one:
  - A, the import-origin test; B to AF, the 31 cases of the common file (P1-R §8); AG to BN, the 34 cases of the 27
    one-hot functions (P1-R §8), with **BJ** `test_predictor_all_one_in_fold_train_is_neutral_at_prediction` and **BK**
    `test_predictor_missing_in_fold_train_is_neutral_at_prediction` `failed` (P1-R run 1 rows BJ and BK,
    `pha1-record-draft-06.md`); BO to DD, the 42 cases of the WOE file (P2-R §8); DE to FP, the 64 cases of the 26
    fold-procedure functions (P3-R2 §8, run 1); FQ to JX, the 112 cases of the 48 runner functions (P4-R3 §8, run 1);
    JY to KK, the 13 library-check functions (P5-R2 §8, run 1); KL to LH, the 23 cases of the 8 S8 functions (P6-R §8,
    run 1), with **LH** `test_random_forest_determinism_study` `failed` (P6-R run 1 row X, `pha6-record-draft-03.md` §3
    and §4); LI to MC, the 21 cases of the hygiene test `[I]`.
  - Every other row `passed`; total line `total: passed LZ, failed C, error none, skipped none`.
- **Run 2:** 18 rows, pytest exit zero: A, the import-origin test; B, the XGBoost one-hot function; C to P, the 14 cases
  of the 11 XGBoost fold-procedure functions (P3-R2 §8, run 2); Q, the XGBoost library check; R, the XGBoost S8 study;
  each `passed`; total line `total: passed R, failed none, error none, skipped none`.
- **Run 3:** 23 rows, pytest exit one: A, the import-origin test; B, the LightGBM one-hot function; C to R, the 16 cases
  of the 13 LightGBM fold-procedure functions (P3-R2 §8, run 3); **S**
  `test_lightgbm_leaf_minimum_counts_the_bagged_rows_of_each_tree` `failed` and **T**
  `test_lightgbm_seed_and_the_bin_construction_sample` `failed` (P5-R2 run 3 rows B and C, `pha5-record-draft-04.md`
  §2); U `test_lightgbm_gain_maps_to_the_source_predictors` `passed`; V `test_lightgbm_determinism_study` `passed`;
  **W** `test_lightgbm_seed_with_more_fold_train_rows_than_the_bin_construction_sample` `failed` (P6-R run 3 row C,
  `pha6-record-draft-03.md` §3 and §4); total line `total: passed T, failed C, error none, skipped none`.
- **Run 4:** 5 rows, pytest exit zero: A, the import-origin test; B and C,
  `test_booster_fitted_steps_record_the_inner_fit_and_the_refit_rows`; D and E,
  `test_no_early_stopping_score_reaches_outputs_logs_or_artifacts`; each `passed`; total line
  `total: passed E, failed none, error none, skipped none`.
- Each run first shows `script pins: as accepted` (S32p-2); after its table it shows `table tool exit: zero` and
  `table tool stderr: empty`; runs 1 and 3 show for each result file `mask tool exit: zero`, `mask tool stderr: empty`
  and its lines; each run ends with `tree: files 59, directories 9, symlinks 0, other 0`, `tree names: as the archive`,
  `tree check exit: zero` and `tree check stderr: empty`.

**The hygiene rows `[I]`:** 21 cases, from B7 of `decision-sheet-2026-10-28-draft-04.md` A.1 (`21 passed` at the merge
commit, in the repository, whose `src/` and `tests/` are those of the copy); view 22 shows that the parametrisation
calls nothing at import time that reads the file system, so the number of cases does not depend on the folders present.

**Cause lines of four of the six failures** (reported beside the rows; not a prediction of the table; a difference in a
cause line is recorded beside its row and reported, the one departure that does not stop the work, §9 and S32p-3).
Rows BJ and BK write no result file; their cause is recorded under OD32-19 (S32p-7 (c)).

- Run 1, `determinism-study-random-forest`: as `pha6-record-draft-03.md` §3 (run 1) and §4 record: the setting `random
  forest, float leaf share and float row share` reads `fail` in check one and in check two, with `largest difference
  exponent: minus fifteen` as recorded (P6-R predicted a band from minus seventeen to minus fifteen; S32p-7 (d)) and
  `above the limit: no` (CF-P5-1, CF-P6-1); every other check line of
  the file `pass`.
- Run 3, `library-check-lightgbm-leaf-minimum` and `library-check-lightgbm-bin-sample-seed`: the nine lines that
  P5-R2 §8 predicted and `pha5-record-draft-04.md` §2 recorded (run 3), the first of each file `fail`.
- Run 3, `determinism-study-lightgbm-bin-construction-sample`: as `pha6-record-draft-03.md` §3 (run 3) and §4: check
  one `pass` and `identical`; check five `fail`, `largest difference exponent: minus one`, `above the limit: yes`; the
  fitted-step line `pass`.

A difference from these lines is listed in the report to the Owner beside its row; it changes no prediction of §8.

**Map to M13 (contract §D):** M13 records the true result. As for M9 (P7-1 (a); the Owner, 02:03 +07, item (4)), the
expected result is a FAIL of M13 on the six known failing tests ("FAIL on a failing test"), every other test run in the
copy passed, and the 17 files of §2 "not run in the copy", never counted as PASS. No contract amendment is made (P7-2
(d), OD-P3-123 (4)); the reading of M13 and gate AG-4 are the Owner's, with the exceptions stated.

**Known risks `[UNVERIFIED]`:**

- Run 1 joins in one test process files that earlier proofs ran in separate processes. An interaction between them
  (module state, the `sys.path` insert of each test file, `monkeypatch` scopes, the children of the runner and S8 tests)
  ran once before, in run 1 of M9 on copy 12, as predicted (`pha7-record-draft-05.md` §4); a resulting failure would
  show as an unpredicted row. Two concrete effects (S32p-8): all nine
  modules are collected, and so imported, before the first test runs, so the module-level effects of the library-check
  and S8 files (P6-R §3: `threadpoolctl` sets an OpenMP environment setting at import) come before the runner tests,
  which P4-R3 ran without them; and `test_logistic_regression_and_woe_binning_take_no_random_draws` sets the global
  seeds of `numpy.random` and `random` (P3-R2 §3), which now persist through the runner, library-check, S8 and hygiene
  tests.
- The code is that of copy 12, on which the four runs of M9 ran as predicted (§1, M13 comparison;
  `pha7-record-draft-05.md` §4); the risk of P7-R that a file of `src/models/` changed after its last run does not
  apply here.
- A hygiene case that expects a path not exported to the copy would fail. The full view (view 22) lists the calls of
  the function bodies but not the receiver of `rglob`, the literals other than the string arguments of listed calls, or
  the assertions (S32p-7 (a)); the Owner's read of 18:05 +07 found only the root assignment. Such a failure is a stop
  (§9); the Owner accepted the risk (19:17 +07).
- Run 4 loads both booster libraries, with both OpenMP runtimes, in one test process, as P4-R3 run 2 did; any of runs
  2, 3 and 4 may end "pytest exit: other" if an OpenMP runtime cannot load, which is a stop (§9; S32p-7 (b)).
- Row LH may pass by chance (S32p-4): its failure comes from the last bits of a threaded sum in `predict_proba`
  (CF-P5-1, CF-P6-1), whose order depends on which thread finishes first, and P6-R predicted "as registered, or row X
  failed". The prediction stays `failed` (P7-1 (a)); an LH `passed` is a stop and is reported, and the earlier failure
  of P6-R run 1 row X stays recorded.
- Comparison exponents of thread-dependent checks may differ from the records (CF-P5-1); they are cause lines only.
- The run time of run 1 (the RF study, the runner children) and of run 3 (the S-i fold of P6-R).

## 9. PASS rule and stops

- **As predicted** means: run 1 pytest exit one, rows BJ, BK and LH `failed` and every other row `passed`, its total
  line as in §8; run 2 and run 4 pytest exit zero, every row `passed`; run 3 pytest exit one, rows S, T and W `failed`
  and every other row `passed`; in every run the script pins as accepted, the import-origin row first and `passed`,
  the table tool exit zero with an empty standard error, the mask tool lines of §8 in runs 1 and 3, and the tree check
  as in §8.
- **The predicted result is itself a stop (P7-1 (a); §Q, "a failing test")**: after run 4 the implementer stops and
  reports to the Owner the four tables, the cause lines and the M13 reading; nothing is fixed or rerun.
- **Every departure from "As predicted" and from the pin, tool and tree lines of §8 stops the work before the next
  run** and is reported (P7-1 (a); S32p-3), with one exception: a difference in a cause line only, which is recorded
  beside its row and reported. The departures include a failed or errored row other than the six; one of the six
  `passed`; a total line other than predicted; the import-origin row failed or not first; pytest exit "other"; a table
  tool exit two, with its fixed line or not; a mask tool exit two; and a failed `cd`, which would show as pytest exit
  one followed by a table tool exit two. A row is recorded by its position, test and outcome only; no message is ever
  shown.
- Under OD32-12 and the Owner's rule of 2026-10-26 22:59 +07, a table tool or mask tool exit other than zero and two, a
  tree check exit other than zero, or a standard error other than empty or its fixed line, stops the work before
  anything is rerun; only the exit word is reported. A mask tool exit two with its fixed line means that the result
  file is missing or unreadable: it stops the work too (S32p-3; the Owner, 19:17 +07). An error of the permission classifier is an
  unexpected output too (CL-1).
- `tree names: differ - stop`, counts other than 59, 9, 0 and 0, or `script pins: differ - stop`, stops the work.
- No prediction is changed after a result; no run is rerun without the Owner's word.

## 10. Safety

No data is read: every row of the new tests is synthetic and built in memory or in the base folder; no path under
`data/`, `artifacts/` or `docs/` exists in the copy (name list); the tests of U-3 are not run; the hygiene test reads
as text, inside the test process, only the `*.py` files under `$C/tree`, the never-read files there included, whose
text can reach only `report.xml`, never opened directly (§4, S32p-5); `src/pipeline/splits.py` and `src/loading.py` are in the import closure of no node
ID; no file of the repository is opened by the runs; every file the runs write is inside `$C`, outside `$C/tree`; no git
command runs in the copy; nothing in the copy is read with `cat` or `grep`.
