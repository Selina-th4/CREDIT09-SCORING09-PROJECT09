# STEP 3.2 — Pha 6 record (draft 02: the commit, copy 11 and proof P6-R; turn 2)

**Status:** written by the implementer on 2026-10-27 at 23:05 +07 (`date` before the write: 23:05:01), in the session
"Step 3.2 pha 6", under the Owner's message headed "Owner, 22:52 NGÀY 27/10/2026" (R-P6-1 (a), P6-D (a), P6-N1 (b),
C-P6 (a), T2-P6 (a); recorded in `decision-sheet-2026-10-27-draft-35.md` Part A). Draft 01 stands. No test was run;
the proof waits for the Owner's acceptance (PR-P6-1). The Pha 6 gate line (G-P6) is the Owner's.

## 1. Checks at the start of turn 2

| Check | Result |
|---|---|
| `rtk` hook off | `wc -l` on `pha6-record-draft-01.md` and `commit-set-pha6-draft-01.md`, a command of its own: last line `219 total`, no `Σ`; exit 0 |
| M1 at the branch head | `m1_check.py` with the head `9a474728c7e44f3aa35bba76a9ef71da8215ffb3`: PASS; the protocol and the PHASE 3 plan equal to the register values at `main`, `91b7e3e…` and the head; §17 the same at the three refs; latest §17 row version 6 with the protocol SHA-256; both `git diff --quiet HEAD --` exit 0; exit 0 |

The commit of C-P6 (a) is the branch head: `9a474728c7e44f3aa35bba76a9ef71da8215ffb3`, parent `0127792`, adding only
`tests/test_models_s8_study.py` (Owner's K1 to K7; the advisory session's git checks; decision sheet draft 35 Part A).

## 2. Copy 11 (contract §E; T2-P6 (a); N-P2-2 (a))

Each step stated its expected output and exit before it ran; each matched.

| Step | Command (from `/bin/bash`) | Result |
|---|---|---|
| copy root | `ls /Users/tranhien/credit09-test-copies` | `00-synthetic-junitxml` and copies 01 to 10; no `11-…`; exit 0 |
| archive and name list | `mkdir $C`; from the repository root `git archive --format=tar -o $C/archive.tar 9a474728c7e44f3aa35bba76a9ef71da8215ffb3 src tests`; `tar -tf $C/archive.tar > $C/name-list.txt`; `shasum -a 256` of both | archive `20dd375a…2e35cfc42`, name list `d3abff80…a3e629d08`; exit 0 |
| headers and names (`name_list_check_pha6.py`) | the tar headers read with `tarfile`; the name list of copy 10 (`pha5-name-list-10-0127792df4a1.txt`) hashed first | copy 10 list equal to `163667495ade…4489a`; 67 entries, 59 regular files, 8 directories, 0 symlinks, 0 hard links, 0 other; the name list equals the headers in order; added `tests/test_models_s8_study.py`; missing none; common names in the same order; nothing outside `src/` and `tests/`; no `conftest`; exit 0 |
| kept name list, configuration file, extraction | `cp -n $C/name-list.txt $R/pha6-name-list-11-9a474728c7e4.txt`; `cp -n` of `pytest-step32-empty.ini` from copy 10; `mkdir $C/tree`; `tar -xf $C/archive.tar -C $C/tree` | the configuration file `8250d20f…5256e1f4`; the kept list `d3abff80…a3e629d08`; exit 0 |
| tree against copy 10 (`tree_check_pha6.py`) | every file hashed in Python, no content shown | 59 files, 9 directories with `tree/`, 0 symlinks; names as the archive; 58 files byte-equal to copy 10; none different; none only in copy 10; only in copy 11 `tests/test_models_s8_study.py` with `9bf63018…eb6f8`; exit 0 |
| structure view | `structure_view_r7.py tests/test_models_s8_study.py` from `$C/tree`, standard error to `$C/sv-stderr-1.txt`, `s=$?` right after | exit zero; standard error empty; the view in proof P6-R §3 |

Every expectation of T2-P6 (a) was met, so the copy was extracted without waiting. No git, `cat` or `grep` command ran
in the copy.

## 3. Reads in turn 2

| Source | Grant | Scope |
|---|---|---|
| `pha5-proof-tests-copy10-draft-01.md`, `pha4-proof-tests-copy08-draft-01.md`, `pha4-proof-tests-copy07-draft-01.md` §3 to §6 | the implementer's own records | the forms of the proof |
| lines of earlier drafts naming `sv-stderr` | the implementer's own records | the form of the structure-view call |
| `threadpoolctl.py` 3.7.0 in the venv | not a repository file (as Pha 2 and Pha 5) | the lines with `open(`, `os.environ`, `_dyld`, `CDLL`, `subprocess` |
| `sklearn/utils/parallel.py` and three other module files in the venv | not a repository file | the module-level `threadpoolctl` imports |
| the implementer's memory note on the backup | — | the B-1 screens and the backup checks |

## 4. Proof P6-R

`pha6-proof-tests-copy11-draft-01.md`, SHA-256 `84c5473452b4052ab5514c072b9214f8a6f1e115936ff9fd473c817b48e5553b`, for
the Owner's acceptance (PR-P6-1). Three runs: run 1 the import-origin test, the five form and data tests and the LR,
LR + WOE and RF studies; run 2 the import-origin test and the XGBoost study; run 3 the import-origin test, the LightGBM
study and the S-i test. The expected results and the `[I]` predictions in its §8 are those of draft 01 §4, accepted at
22:52 (R-P6-1 (a)); no question for the Owner beyond the acceptance.

## 5. Limitation recorded under R-P6-1 (a)

**L-P6-1 (for evidence 18, `docs/18` and the thesis):** on the synthetic rows of the S8 study the transformed matrices
take about half a megabyte, so the peak memory band of a fold-job child mostly shows the interpreter and the libraries
and says nothing about the memory of a fold-job on the real rows; the measurement that bears on that is the timing run
of STEP 3.3 (protocol §6.5).

## 6. Scan before the backup (P6-N1 (b))

Files of this turn: `pha6-proof-tests-copy11-draft-01.md`, `decision-sheet-2026-10-27-draft-35.md`, this record and
`pha6-name-list-11-9a474728c7e4.txt`. The scan counts only and prints no matched text. How the implementer reads the
screens of item (3), where the Owner's wording leaves the exact pattern open:

- a secret prefix counts only at the start of a token (not inside a word such as `mask-stderr`);
- `holdout` with a number counts a line holding the word and a stand-alone number of three or more digits, or a token of
  64 hexadecimal characters;
- six-digit sequences count stand-alone numbers of six or more digits (not digit runs inside a hexadecimal hash);
- a `DEC-0` heading is a line beginning with `#` that holds `DEC-0` and two digits.

Control characters other than the line feed count under item (2). The counts are reported in the turn's report and in
the next record draft; the backup follows only when every count is zero.

## 7. Deviations

None found in turn 2: every measured command stated its expected exit beforehand, no pipe stood before `$?`, and every
output matched.

## 8. State left

- Repository: branch `step-3-2-models` at `9a474728c7e44f3aa35bba76a9ef71da8215ffb3`; nothing written.
- Copy 11 (`/Users/tranhien/credit09-test-copies/11-9a474728c7e4`): `archive.tar`, `name-list.txt`,
  `pytest-step32-empty.ini`, `tree/` (59 files) and `sv-stderr-1.txt` (empty, never shown); no `pytest-tmp/`.
- Copies 01 to 10 not modified.
- No test run; Pha 7 not started.
