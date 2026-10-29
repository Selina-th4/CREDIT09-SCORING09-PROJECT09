# STEP 3.2 — Pha 7 record (draft 01: turn 1, the proof P7-R and the prompt of the review S32-p)

**Status:** written by the implementer on 2026-10-28 at 18:34 +07 (`date` before the write: 18:33:59), in the session
"STEP 3.2 Pha 7 — Full suite and evidence", under the Owner's messages headed "Owner, 01:05 NGÀY 28/10/2026" (the
kickoff of Pha 7, turn 1 only), "Owner, 17:21 NGÀY 28/10/2026" and "Owner, 18:05 NGÀY 28/10/2026". This record
decides nothing. No test was run; nothing was staged, committed, pushed or switched; nothing was written in the
repository.

## 1. Checks at the start of the turn (01:05 +07)

| # | Check | Expected | Result |
|---|---|---|---|
| P7-C1 | `rtk` hook: `wc -l` on the contract and the STEP 3.2 plan, a command of its own | last line `total`, no `Σ` | `597`, `105`, `702 total` |
| P7-C2 | SHA-256 of the twelve inputs named by the Owner (the four repository files by `git show main:<exact file>`, the eight drafts directly) | the Owner's values | 12 of 12 equal |
| P7-C3 | M1 at the branch head (contract §D form) | every exit zero; protocol and plan equal at `abcec98`, `main` and the head; §17 equal; last row with the protocol SHA-256 | as expected, **M1 PASS at `f4b35a1abe6ffcba513131cd07ab554a74cd0341`** (details in P7-R §1) |
| P7-C4 | 17:3x +07, before any other work of the turn of 17:21: `git rev-parse HEAD`; `git rev-parse --abbrev-ref HEAD`, each a command of its own | `f4b35a1…`, `step-3-2-models`, exit zero both | as expected |

## 2. Copy 12

Made from `f4b35a1` by the path-list command of §E; its name list equal to that of copy 11; 59 files byte-equal to copy
11; details, values and the scripts used in P7-R §1. The name list is kept as `pha7-name-list-12-f4b35a1abe6f.txt`.

## 3. What was read

- **Under OD32-14**, in the repository working tree: the eight new test files, through a script of the session's
  scratchpad (`nodeid_inventory.py`) that printed only the names of the test functions, a booster marker and the runs
  of the earlier proofs that hold each; for each file the SHA-256 equal to the value recorded for its last commit and
  `git diff --quiet HEAD --` exit zero:

| File | SHA-256 | Last commit |
|---|---|---|
| `tests/test_models_import_origin.py` | `26d8c4af…` | `1cc56c55` |
| `tests/test_models_pipeline_common.py` | `639d27c8…` | `1cc56c55` |
| `tests/test_models_pipeline_onehot.py` | `53ed2b83…` | `1cc56c55` |
| `tests/test_models_pipeline_woe.py` | `76679da4…` | `ef770fba` |
| `tests/test_models_fold_procedure.py` | `c508f567…` | `c25af0fd` |
| `tests/test_models_runner.py` | `f743d4fc…` | `eb04b8de` |
| `tests/test_models_library_checks.py` | `6b6a54a4…` | `0127792d` |
| `tests/test_models_s8_study.py` | `9bf63018…` | `9a474728` |

  Against the commands of P1-R, P2-R, P3-R2, P4-R3, P5-R2 and P6-R: no node ID missing or extra; the import-origin test
  first in every run of every proof.
- **Through the structure view**: views 1 to 7 (G-3, module level) in the turn of 01:05 +07; views 8 to 22 (L-4, G-1,
  G-2/G-3 module level; L-5 full) after the Owner's message of 17:21 +07, each a command of its own, printed to the
  screen, standard error in the session's scratchpad tested with `[ -s ]`. Every call exit zero with an empty standard
  error. The results are in P7-R §3. The view of `src/pipeline/staging.py` was not made (P7-U3 (a)).
- **The contract on `main`**, written by `git show main:<exact file>` to the session's scratchpad (SHA-256
  `44d38a22681392da9fedbbc9ff2680ab42f6f8be8ca92c0ec4fd31d6b6223f52`), searched there with `grep -n` on that one file,
  and read at §E, §F.1 (L-4, L-5), §F.2 item 6, G-3, §H, §Q, §U (U-3) and §V (OD32-25, OD32-26, OD32-31). The STEP 3.2
  plan on `main`, written the same way (SHA-256 `3457acd575f595cf41cee79aa38a6d1fa2dc588de9e0c9f4f9b055838adfa6bc`).
- **Drafts:** the proof P6-R (all); §3 to §9 of P1-R; §6 and §8 of P2-R and P3-R2; §3 to §9 of P4-R3; §6 to §9 of
  P5-R2; §2 of `pha5-record-draft-04.md` (run 3); §3 (runs 1 and 3) and §4 of `pha6-record-draft-03.md`; the prompt
  `review-prompt-pv6-draft-05.md`; §5 of `ag1-record-draft-01.md`; lines 16 to 18 of
  `decision-sheet-2026-10-27-draft-35.md` (the rule row of P6-N1 (b); see P7-O2); the first 40 lines of
  `structure_view_r7.py`; the name list kept in `step32-execution/`.
- No file under `data/` or `artifacts/`, no file of the never-read list, no marked test, no test console output, no
  JUnit report, no transcript and no shell history. No git, `cat`, `grep` or `awk` command ran in the copy.

## 4. The four node IDs checked under P7-G (a)

| Row | Record | Node ID in the record | Outcome |
|---|---|---|---|
| P5-R2 run 3, B | `pha5-record-draft-04.md` §2, line 159 | `tests.test_models_library_checks::test_lightgbm_leaf_minimum_counts_the_bagged_rows_of_each_tree` | failed |
| P5-R2 run 3, C | the same, line 160 | `tests.test_models_library_checks::test_lightgbm_seed_and_the_bin_construction_sample` | failed |
| P6-R run 1, X | `pha6-record-draft-03.md` §3 line 75, §4 run 1 | `tests.test_models_s<N>_study::test_random_forest_determinism_study` | failed |
| P6-R run 3, C | the same, §3 line 272, §4 run 3 | `tests.test_models_s<N>_study::test_lightgbm_seed_with_more_fold_train_rows_than_the_bin_construction_sample` | failed |

No difference from the node IDs that P7-R predicts. `s<N>` is the masked form of the S8 file name, the only file of its
form in the name list.

## 5. Tests under U-3

Seventeen files, as P7-R §2 lists them with the kind of need: the eleven marked under OD32-26 and the six decided at
this proof (P7-U1 to P7-U5). Run in the copy: the eight new test files and `tests/test_code_hygiene.py`.

## 6. Files made in this turn (all new)

| File | Folder | SHA-256 | Note |
|---|---|---|---|
| `pha7-name-list-12-f4b35a1abe6f.txt` | `step32-execution/` | `d3abff80f10061b0da7fee618b4472900f470354c7e9e8a032b0b47a3e629d08` | the name list of copy 12 |
| `pha7_copy_tree_check.py` | `step32-execution/` | `5680562264b3449805859fbea840b598a2c42a86635aff8514b0d230ffe5ef04` | the tree check of the run blocks (P7-R §4); tried once on copy 12: the two expected lines, exit zero, standard error empty |
| `pha7-proof-tests-copy12-draft-01.md` | `step32-execution/` | `e3668ec8c604dae6976c8be3a7540a59322ea9476bba64a06bd8ef8803e02b4d` | proof P7-R, 419 lines |
| this record | `step32-execution/` | — | — |
| `decision-sheet-2026-10-28-draft-05.md` | `step32-execution/` | — | the day's sheet, written after this record |
| `review-prompt-s32p-draft-01.md` | `step32-execution/` | — | the prompt of S32-p, written after the sheet, since it names the SHA-256 of both |

In copy 12: `archive.tar`, `name-list.txt`, `pytest-step32-empty.ini`, `tree/` and the empty `sv-stderr-p7-1.txt` to
`-7.txt` (turn of 01:05 +07); nothing since. In the session's scratchpad: the M1 files, the inventory and check
scripts, the contract and plan copies, the search results and the empty standard-error files of views 8 to 22.

## 7. Deviations and observations

- **P7-D0 to P7-D4:** process deviations with no effect (the Owner, 17:21 +07, P7-D). For P7-D0 the advisory session
  checked by name that no file under `plans/` is a copy of a never-read file; that search printed names only.
- **P7-D5:** the session ran in auto mode from the start of the turn of 01:05 until the Owner changed it; the Owner's
  own deviation, with no effect (the Owner, 17:21 +07).
- **P7-D6:** in command 36 of this turn the implementer added `wc -l` on the proof without stating its expected exit
  status in the reply first (kickoff rule 6); its exit was zero and its output only the line count.
- **P7-D7 (correction):** the report of 01:18 +07 said that the four-run grouping keeps "no process loads both
  boosters". Run 4 is P4-R3 run 2, whose two functions load both booster libraries in one test process (P4-R3 §8);
  P7-R §6 states it.
- **P7-O1:** after command 31 of this turn (about 18:1x +07) the session received a system notice that auto mode was
  active, while the Owner's message of 17:21 +07 set manual mode, each command approved by the Owner (OD32-29 (3)).
  The implementer cannot change the mode; it continued, only within the granted permissions, and reports it.
- **P7-O2:** to learn the form of the rule row of P6-N1 (b) without showing its secret prefixes, a scratchpad script
  printed line 16 of `decision-sheet-2026-10-27-draft-35.md` with every backtick span masked; the row holds no backtick
  span, so the line printed whole in the session's output, the prefix list included. The prefixes are written in no
  command and no file; the scan reads them from that line when it runs.
- **P7-O3:** P7-R replaces the tree check of the earlier run blocks (pipes) by `pha7_copy_tree_check.py`, under P7-R1.

## 8. Scan before the backup (P6-N1 (b)) and backup (B-1)

Recorded in the turn's report and in the next draft of the day's sheet, since this record is one of the files they
cover.

## 9. State left

- Repository: branch `step-3-2-models` at `f4b35a1abe6ffcba513131cd07ab554a74cd0341`, `main` at `abcec98…`; nothing
  written.
- Copy 12 as made; no run.
- Next: the review S32-p in a fresh session; the Owner's decisions on its findings; the acceptance line of P7-R; turn 2
  (M10 part 2, the L4 impact evaluation, the check of OD32-14 under AG1-Q8 (a)) only on the Owner's word; turn 3, the
  four runs, then evidence 18 and `docs/18`, only after the acceptance.
