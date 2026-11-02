# S33-c — re-check 2 of the STEP 3.3 code: the commits T-1, T-2 and F-1 after U-1 (draft 01)

**Status:** draft 01, written on 2026-11-03 (`date` before the write: 03:36:45 +07) by the review session of re-check 2
of S33-c and S33-p (manual mode), turn 2, under the Owner's messages of 03:10 +07 (the prompt), 03:13 +07 (turn 2:
runs 1 to 5) and 03:17 +07. This is re-check 2 of the subject S33-c under OD-P3-107 item (1), OD-P3-135 item (2) and
OD-P3-136, the last ordinary round; S33-p is re-checked in the same session with its own findings, IDs, rounds and
limits, in a later turn. The reviewer reports, classifies and marks; no finding is closed or downgraded here. Not a
decision.

## 1. Subject and integrity

- Range after U-1 `f143276f14ac66fa1bb43461fd85f3a02cb31681` up to F-1 `3ebb4167d04bf5b73a567460520b72435edfe755`:
  `git log --oneline` gives `3ebb416 fix(models): read the development rows from the pinned feature table`, `14c1b90
  docs: amend the baseline timing contract to read the development feature rows`, `ccbac93 docs: correct how each run
  reads the development feature rows`; `git diff --name-status` U-1 F-1 gives exactly the eight files of item A.1, each
  `M`.
- Every file of items A.1 (at F-1 and at U-1), A.3 (at F-1) and C (at `main`), written by `git show` into the session's
  temporary folder, and every file of items B.1 and B.2, hashed with `shasum -a 256`: 61 values, each equal to the
  prompt; every line count the prompt gives equal. The two turn-2 files equal the Owner's message of 03:13 +07 (§9).
- Commit by commit: the eight files hashed at U-1, T-1, T-2 and F-1. T-1 changes only
  `plans/260925-roadmap-phase-0-10/execution-plan-phase-3.md`; T-2 only `execution-contract-step-3-3.md`; F-1 only the
  six files of `src/` and `tests/`. The A.3 files at F-1 equal their values at C-5 (re-check 1 §9).
- Hook check: the bare `wc -l` on the PHASE 3 plan and the protocol, first command, ended with `2245 total`; no `Σ`.

## 2. Method

Read: the diffs U-1 → F-1 of the eight files in full; `runner.py` at F-1 lines 236 to 425 and 1336 to 1761, and the
lines that `grep -F` located; the four test diffs; passages of `tests/test_models_runner_stops.py` at F-1 (lines 20 to
39, 565 to 604, 712 to 751). The STEP 3.3 contract at `main` in full; PHASE 3 plan §3, §11, rows OD-P3-107 and OD-P3-131
to OD-P3-138, §17; protocol §4, §5, §17, §19, §21, §22 and row UD-71; docs/17 line 36 only. The design draft 01, the
row and amendment drafts, the sheets 2026-11-03 drafts 02, 03, 04, 06, 08 and 09, `pha3-turn-report-03`, `-06`, `-08`,
`-09`, `-11` and `-12` in full; the copy-08 proof lines 1 to 28 and 130 to 265; `pha1-record-draft-01.md` §7 (no file
of A.1 or A.3 is on the U-3 list); the S33-c reports of round 1 (§3 to §5) and re-check 1 (in full). Each part amended
of `OD33-138` and each new text was checked by `grep -F -c -f` with one pattern file per text (§5 item 4). No test, no
code of the repository, of the drafts folder or of a library was run; no evidence, data, artifacts or copy folder and no
path of the never-read list was opened. Line numbers are those of the files at F-1 unless stated; contract line numbers
are those at `main` (T-2).

## 3. Findings already decided

The decisions are those of the committed contract §V (OD33-63 to OD33-73, OD33-111 to OD33-115, OD33-127). "Resolution
unchanged" means that no change of T-1, T-2 or F-1 undoes or weakens it.

| ID | Decision and state | Status in re-check 2 | Evidence |
|---|---|---|---|
| S33c-1 MATERIAL | fixed in C-5; closed (OD33-127) | **resolution unchanged; extended** | `runner.py:239-255` (`checks` now a field holding each check that ran, in run order); `:484-497`, `:504-521` (the split-file, identifier, feature-table and feature-identifier checks set to equal or different); `:1486-1487`, `:1654-1655` (a BLOCKED load prints `BLOCKED: <reasons>` and returns before `run_fold_jobs`, so no run directory); `:1493`, `:1671` (`load.checks` into `development_checks` of the manifest). `run_report.py:67-72`, `:255` (the header of each report prints one line per entry of `CHECK_WORDS`: four lines). Tests, run 0: EG `test_load_gives_each_check_that_ran_as_equal_or_different` (stops:688), EH `test_launched_run_records_the_checks_of_the_loaded_rows`, BJ `test_u_scoring_run_records_the_checks_of_the_loaded_rows` (approval:460), BR `test_gate_report_prints_the_four_check_lines_of_the_loaded_rows` (run_report:408), each `passed`; the existing three-report test (OW of re-check 1) still in run 1 |
| S33c-2 MATERIAL | fixed in C-5; closed | **resolution unchanged** | `fold_procedure.py` at F-1 equal to C-5 (`274997ce…`); no hunk of the `runner.py` diff touches `fit_fold_job` or the U-value reader (hunks at new lines 8-17, 39-44, 92-116, 178-183, 239-256, 422-535, 1169-1172, 1388-1426, 1437-1444, 1464-1470, 1694-1704, 1731-1737); `test_models_estimator_settings.py` unchanged (`3e1d484c…`) |
| S33c-3 MATERIAL | fixed in C-5; closed | **resolution unchanged** | the `run_report.py` diff touches only `CHECK_WORDS` (lines 67-72) |
| S33c-4 NON-MATERIAL | the Owner's reading (OD33-67) | **recorded at its destination; unchanged** | the two new header lines are status words within that reading and contract §F.4 ("prints equal or different only") |
| S33c-5 NON-MATERIAL | the Owner's reading (OD33-67) | **unchanged** | `run_report.py` fit-call line untouched |
| S33c-6 NON-MATERIAL | fixed in C-5 | **resolution unchanged** | clip code of `runner.py` and `run_report.py` untouched |
| S33c-7 OBSERVATION | fixed in C-5 | **resolution unchanged; strengthened** | `SHARED_STAGE_INPUTS` (`runner.py:181-182`) gains `feature_table_pin_sha256`, compared at stage 2 (`:1481`) and in the timing record (`:1545`); tests run 0 EI to EM (the feature-pin case EL) and BL to BQ (the case `feature_table_pin_sha256`, BP), each `passed` |
| S33c-8 OBSERVATION | recorded, not fixed (OD33-70) | **recorded as decided** | the column guard still runs in `run_fold_jobs` after the load; see note N-3 |
| S33c-9 OBSERVATION | fixed in C-5 | **resolution unchanged** | `_LauncherParser` unchanged; the new options join `_add_fit_arguments` (`:1696-1713`) of the same parser; the new refusals (`:1405`, `:1409`) name no argument value; run 0 EO to EQ `passed` |
| S33c-10 OBSERVATION | the record found | **unchanged** | records only |
| S33c-11 OBSERVATION | the Owner's reading (OD33-73) | **unchanged** | `scorer.py` at F-1 equal to C-5 (`76877129…`) |
| S33c-12 OBSERVATION | recorded, not fixed (OD33-115) | **unchanged** | `test_models_estimator_settings.py` unchanged |
| S33c-13 MATERIAL, not rule-4 | `OD33-5` committed; closed (OD33-127) | **resolution unchanged** | `code_commit` still in `SHARED_STAGE_FIELDS` (`runner.py:180`); `OD33-5` unchanged in the contract; no stage-1 run exists (the launch of about 00:00 +07 stopped before any data was read and wrote no run directory, sheet draft 02 §B), so the fix and its merge land before any stage 1 |

## 4. New findings of re-check 2

### S33c-14 — NON-MATERIAL; not rule-4

**F-1 edits existing tests of a STEP 3.2 test file, which the contract allows to be modified only by adding tests; no
amendment or recorded reading covers the edit.**

- Where: `tests/test_models_runner.py` at F-1: the helpers `_membership` and `_load`; the tests at lines 420 (renamed;
  the call argument and the frame comparison changed), 475 (now calls `development_form_problems` directly instead of the
  loader), 528 (the identifier-check cases through the feature table) and 869 (the static guard: from "no string holding
  `data/` or `artifacts/`" to "exactly the two Development input paths in `runner.py`"); +101 and −31 lines
  (`pha3-turn-report-08.md` §3).
- Evidence: contract §F, row "Modify (on the branch)" (line 340): "existing STEP 3.2 test files only to add tests, never
  to edit, skip or mark the tests of §A item 6; an existing test whose expectation version 7 changes is listed in the
  Pha 1 proof for the Owner's decision, never changed silently (C33-Q40; S33a-18)". `tests/test_models_runner.py` is a
  STEP 3.2 test file: it is not among the files of the row "Create", no commit up to C-5 changed it (round 1 §4 item 8;
  re-check 1 §1), and the copy-08 proof §3 (V11) calls it "a STEP 3.2 file that F-1 changes". `OD33-138` amends §F only
  at the opening of the never-read list (A5), and under OD-P3-134 item (1) a clause is amended only by an `OD33-n` row.
  The edit was not silent: the Owner approved design §6 test 8 ("the existing tests … changed so that the stand-in
  returns the two membership columns only") at 01:04 +07 (sheet draft 04 §B, "tám test §6") and Q-G1 at 02:06 +07 (sheet
  draft 06 §B, the guard narrowed "theo A7 của OD33-138"); the edits are listed in `pha3-turn-report-08.md` §3 and in the
  copy-08 proof accepted at 02:53 +07. In Pha 1 the STEP 3.2 tests were kept unchanged by keeping the STEP 3.2 set
  comparison as a second mode of `load_development_rows` (OD33-18) `[I]`; F-1 removes that mode (S33c-15).
- Why NON-MATERIAL, not rule-4: each edited expectation still pins its behaviour, or a stronger one: one call of
  `load_development` with one positional argument, now the root (A1 and A4 change that argument); the rows equal to the
  synthetic rows in membership order, now from reversed feature rows; the ten reasons of `development_form_problems`
  unchanged (three of them also at the load level, test 514); the two identifier-check reasons unchanged; the guard
  narrowed exactly to the two paths that A7 lets the parent read, every other new-code file still with none. Run 0 rows
  B, D to M, Z, AA and AB to AD and run 1 `passed`. No test of §A item 6 is edited (run 1 fails BJ and BK, run 3 fails S,
  as that item states). No leakage, false PASS, metric, reproducibility or data-protection effect. What is missing is
  the vehicle of the Owner's decision, as in S33c-4 (OD33-67) and S33c-11 (OD33-73). The Owner's decision stands; the
  reviewer does not reverse it. Under a literal reading of the row as a binding scope rule the edit is a contract
  departure, which OD-P3-107 item (4) classifies MATERIAL; the Owner may raise the classification (item (5)).
- Proposed destination (item (7)): the Owner's reading in a confirmed record before the merge of the fix branch, in the
  `OD33-n` row of that merge (Q-F4) or a row of its own: the edits of `tests/test_models_runner.py` listed in
  `pha3-turn-report-08.md` §3 follow from A1, A4 and A7 of `OD33-138` and were decided by the Owner (design §6 test 8,
  Q-G1), the "Modify" row applied to them as to a changed expectation. Alternatively, an amendment of that row under
  OD-P3-134, committed on its own before the merge.
- Remedy: as the destination; no code change.

### S33c-15 — OBSERVATION; not rule-4

**F-1 removes the second identifier mode that OD33-18 kept, with no recorded decision superseding OD33-18.**

- Where: `src/models/runner.py:456-472` (the signature without `feature_table_identifiers`; a `ValueError` unless the
  three pins are given); contract §V row OD33-18 (line 607).
- Evidence: OD33-18 (P1-Q1 (a)): "`load_development_rows` keeps the STEP 3.2 set comparison as a second mode, used by no
  launcher, exactly one of the two references accepted, on the condition that the launcher of C-2 passes only
  `pinned_identifiers_sha256` … and that a test asserts it". At F-1 the mode is gone and both comparisons run in every
  load: the hash of the membership identifiers against the pin (`:494-497`), and their set against the feature table
  (`:517-521`). `pha3-turn-report-08.md` §2 states it ("The identifier-set mode of the old signature … is gone"); the
  design does not name it; the sheets of 2026-11-03 record no decision on it. The condition test stays
  (`test_launchers_give_the_loader_the_pinned_hash_and_never_the_identifier_set`, stops:501, run 0 row DO), now true by
  construction.
- Why OBSERVATION: no control is weakened (both checks now always run); the committed row OD33-18 no longer describes
  the code that S33-b and the thesis read.
- Remedy: the Owner records, with the merge row, that OD33-18 is superseded for the code of F-1 by OD-P3-138 and
  `OD33-138`.

### S33c-16 — OBSERVATION; not rule-4

**No test pins that the feature table is opened once and read only for the needed columns.**

- Where: `src/models/runner.py:504-514`; the tests of design §6.
- Evidence: OD-P3-138 item (1)(b): "opened once, its SHA-256 computed over its bytes … then only those columns read";
  A1: "opened once and read only for the needed columns after its pin check". The code does both: one `open` of the
  table (`:504`; `grep -F "open("` finds no other in the parent's read path), `parquet.read(columns=columns)` (`:514`).
  Every synthetic table of the tests holds exactly the needed columns, and the result is taken as `development[columns]`
  (`:530`), so a read of every column, or a second open, would pass every test.
- Why OBSERVATION: the code meets the text; only a guard against a later regression is missing.
- Remedy: if a later commit is made, a test whose synthetic table holds an extra column and asserts that it is never
  read (for example a spy on the `columns` argument of `ParquetFile.read`).

No finding under OD-P3-107 item (3).

## 5. The checks of item F (S33-c)

1. **Findings S33c-1 to S33c-13:** §3; none weakened.
2. **F-1 against OD-P3-138, `OD33-138` A1 to A7 and design §3 to §6:**
   - Read sequence and order (`load_development_rows`, `:456-535`): the three pins required (`:470-472`); the split file
     hashed before the call, BLOCKED with `split_file_check: different` and the loader not called (`:484-487`); one call
     `splits.load_development(root)`, the root a `Path`, its only argument (`:489`); the membership form
     (`membership_form_problems`, `:425-445`: exactly the key and `fold`, integer, no missing value, no repeated key
     before any hashing, folds 0 to 4 each present); the split file hashed again after the call and the identifier hash
     unchanged (`:493-497`); the feature table opened once, hashed from the handle over its bytes and compared with its
     pin before `pq.ParquetFile` (`:504-511`); the needed columns in the schema, then only those columns read
     (`:512-514`); the key integer without missing value (`:515-516`); the set check
     (`check_development_identifiers`, `:277-298`: a repeat on either side, an identifier missing from the table, a
     table identifier outside the split; `:517-521`); the left join on the key, `validate="one_to_one"`, keeping the
     membership order, the folds from the membership (`:523`, `:531`); `development_form_problems` on the joined rows
     (`:524-526`). No row is parsed before the launcher's path checks or before the pins.
   - Launcher interface: `--repository-root`, `--split-file`, `--pinned-split-file-sha256`, `--feature-table`,
     `--pinned-feature-table-sha256` for `timing-stage-1`, `timing-stage-2` and `u-scoring` (`:1696-1713`, `:1729-1730`;
     Q-F2); the new pin in the 64-hex check (`:1391-1393`); REFUSED unless the root is a directory and both paths resolve
     to the two paths under it, before any file is read (`:1398`, `:1401-1409`; for the U scoring launcher before the
     approval check, `:1638`); the pin recorded in the inputs (`:1418`) and shared by the two stages (`:181-182`).
   - Manifest and report tool: `development_checks` with the four checks (`:1493`, `:1671`); `CHECK_WORDS` with the two
     new words (`run_report.py:67-72`; Q-R1).
   - No data value, pinned value or argument value printed: the new reasons and refusals are fixed words; errors print
     only their type (`:1754-1757`).
   - Data boundary: one import of `src.pipeline.splits`, inside the loader (`:474`), no seal function; the feature-table
     path used only in the loader and in the path check (`:99`, `:504`, `:1407`); the child entry opens only its standard
     streams (`:921-922`); rows reach the children by pipe as before.
   - Static guard (Q-G1): in both test files the strings holding `data/` or `artifacts/` are exactly the two Development
     input paths in `runner.py` and none in the other new-code files (runner tests `:869-877`, stops `:489-498`).
   - No control relaxed: every check of U-1 stays; the split file is now also hashed before the call; two pin checks and
     the set check are added. The narrowed guard follows A7 and Q-G1. See S33c-14 and S33c-15 for the two changes of
     form.
3. **The tests and their evidence.** Each of the eight tests of design §6 is present and can fail: 1, row C
   (`test_development_rows_load_through_the_real_split_module_from_synthetic_files`, runner tests `:436`, asserting that
   `sys.modules["src.pipeline.splits"]` is the tree's file); 2, DE (`ParquetFile` replaced by a function that raises);
   3, DF to DH; 4, DI and U; 5, DW to DZ and BK; 6, DD (and DC); 7, EL and BP; 8, B, CW to DB, DO, EC and BG. Run 0
   (`pha3-turn-report-11.md`): 147 rows `passed`, as the accepted proof §8 predicted. Runs 1 to 5
   (`pha3-turn-report-12.md`): run 1, 508 rows, only BJ and BK `failed`, LH and SB (test 1) `passed`; run 2, 18
   `passed`; run 3, 26 rows, only S `failed`, T and W `passed`; run 4, 40 `passed`; run 5, outcome (a), `access_scan:
   violations in the new files: none` over the eleven files of r4; every block ended with the tree check as the archive.
   The implementer's readings M2 (scan part), M3, M4, M5 and M6 PASS are supported by those records; the reviewer read
   the reports, not the run outputs. Gaps: S33c-16; notes N-4 to N-6.
4. **T-1 and T-2 against OD-P3-134:** (1) a written decision (00:25, 00:45 and 01:04 +07), an `OD33-n` row with a status
   line (contract lines 21 to 22 and 727), naming each clause, the part, the new text, the reason and OD-P3-134; (2) no
   clause rewritten: the T-2 diff adds only the status sentence and the row; (3) each committed on its own (T-1 only the
   plan, T-2 only the contract), OD-P3-138 first (Q-R1), both before F-1; (4) no control relaxed: two pin checks and the
   set check added, the stopped launch kept on record, no result it governs known; (5) no permission by itself, stated in
   both rows. Each part amended, A1 to A7, appears exactly once in the contract at U-1 (A5 across lines 350 and 351);
   each new text of the committed row equals draft 01 as the Owner approved it; the committed `OD-P3-138` row is
   byte-equal to its draft (`diff` exit 0). The reading of protocol §4 lines 74 to 76 (Q-F1): the line names "the
   Development rows only, loaded through `splits.load_development` only" and, as a separate input, "the Development part
   of `data/processed/feature_table.parquet`"; UD-71 (line 1375) names "the read path of the Development part of the
   feature table" as the item to fix. Since the loader returns the identifiers and folds only (F-2), the first can only
   mean which rows are Development and their folds; the reading needs no protocol change. Agreed.

## 6. Notes (unclassified)

- N-1: Q-7 of contract §F.2 item 6 keeps its words ("does `splits.load_development` return its rows in the form the
  proof writes?"), while A3 makes the Owner's answer cover also the rows after the join. For S33-p item 2: P-TR draft 09
  should state that the answer to Q-7, as worded, covers both forms under A3.
- N-2: PHASE 3 plan §11 item 2 ("the runner calls `splits.load_development` only and never a seal function of the same
  module; a static scan of new code for the seal markers and for any other loader call"): OD-P3-138 gives the reading of
  protocol §4, not of this item. Read with "of the same module", it concerns the functions of the split module, which F-1
  respects; run 5 found no violation. No defect.
- N-3 (bears on S33c-8): since F-1 the configuration names the columns read from the feature table, so a configuration
  naming a guarded column would have it read into the parent's memory before the guard in `run_fold_jobs` refuses it;
  `configuration-d.json` is pinned and passes the guard (OD33-62). Before F-1 the assumed return of the loader held the
  columns anyway. No change of status.
- N-4: three comparisons use `check_dtype=False` (runner tests `:428`, `:454`; stops `:375`), point P-5 of
  `pha3-turn-report-08.md`; sheet draft 06 records no decision on P-5. The dtypes are checked by the loader (run 0 rows W
  to Y).
- N-5: the test at line 475 keeps the name "…refused_before_any_fit" but now checks `development_form_problems` alone.
- N-6: the four new cases of `test_timing_launcher_refuses_a_malformed_input_before_any_load` (stops `:587`, run 0 DW to
  DZ) assert only the prefix `REFUSED: `; the base arguments pass every check (ED exits 0), so each refusal comes from
  the changed argument; the exact text is asserted for the U scoring launcher (approval `:474`).
- N-7: contract §Q lists "an identifier-check mismatch"; under A2 the feature-table pin and the set check stand in that
  row `[I]`; §Q is not amended.
- N-8: no test asserts that a child never opens the feature table; by reading, it cannot (N under item 2, data boundary).
- N-9: run 0 rows BJ and BK are approval-check tests, `passed`; the known failures BJ and BK are rows of run 1.

## 7. Verdict

**PASS WITH CONDITIONS.** S33c-1 to S33c-13: no resolution undone or weakened; S33c-1 and S33c-7 extended to the new
checks. New: S33c-14 NON-MATERIAL, not rule-4; S33c-15 and S33c-16 OBSERVATION. No MATERIAL or rule-4 finding of S33-c
open. Condition: S33c-14 recorded at its destination under OD-P3-107 item (7) (the Owner's reading in a confirmed record,
or an amendment) before the merge of the fix branch; S33c-15 recorded with the merge row (recommended). This was
re-check 2, the last ordinary round of S33-c.

## 8. Deviations of this session

- The first tool call of turn 1 was the app's task-list update, sent with the bare `wc -l`; it reads and runs nothing.
- The harness placed the memory index and the outputs of the start-up and prompt hooks into the session's context; none
  was opened or used.
- D-3: command 10 of turn 1 (`grep -F -n -c`, read-only) run with no exit stated before it; exit 0; the session stopped
  and reported; recorded by the Owner at 03:17 +07 as minor.
- D-4: the output of command 21 of turn 1 exceeded the tool's limit and the harness saved it outside the temporary
  folder; the file was not opened; the diffs were written again into the temporary folder.
- `pha3-turn-report-04.md` was hashed and not read (the background sentence read conservatively); docs/17 lines 35, 253
  and 257 were not read (`turn-report-01.md`, questions 1 and 2).

## 9. Files read or hashed, with the SHA-256 computed by this session

| File | SHA-256 | Use |
|---|---|---|
| `src/models/runner.py` (F-1) | `f5d14a196660e8c273b630cc68061f7fd6113fd85ce51ba8d910009428d8c298` | diff; lines 236-425, 1336-1761; grep |
| `src/models/run_report.py` (F-1) | `2aa35a760fa6faffd4106d826456ce3dae3e74e6e0abfbd8fe63a55571d91320` | diff; grep |
| `tests/test_models_runner.py` (F-1) | `d747fbe38e539ccb8a95cc108417248e301942bc359b256665a22c214e27df2d` | diff; grep |
| `tests/test_models_runner_stops.py` (F-1) | `0580c82314b40cfdb9a848a73556b34413249673a1d661f02458847ff8be33ca` | diff; lines 20-39, 565-604, 712-751; grep |
| `tests/test_models_approval_check.py` (F-1) | `f90c4cef25c15193d71b0ea6030d1d76e78d70753bddac168f0dc44a86797c24` | diff; grep |
| `tests/test_models_run_report.py` (F-1) | `378cd07dfcd0eb2342f20d6df5b4be7298268116a9e28e78fffcfdb2054d8c1e` | diff; grep |
| `execution-plan-phase-3.md` (F-1, T-1, T-2, `main`) | `a629c6c7fae8c7ec58401fb37330b810e2378a3c87efa492839971eb177ed8e2` | §3, §11, rows OD-P3-107, OD-P3-131 to OD-P3-138, §17; diff |
| `execution-contract-step-3-3.md` (F-1, T-2, `main`) | `c4d94d4a4c4d366ae36147e0814fe3f88fbbd8bc8f65caf7ddb1cee2b14940ca` | read in full; diff; grep |
| the eight A.1 files at U-1, in the order plan, contract, `run_report.py`, `runner.py`, approval-check, report-tool, runner, runner-stops tests | `aa239f6efd84697ef666ec8d87dd4053670255be2a763fe91a0d5f35b71ba754`, `526dc9eaeb82de2130ed009238f8c37b90c3b010a609f2440f6cfe5900522400`, `c6d86f42255af5eae3169195390325024668e806833ea15656037f273c0e89b0`, `fb88aa2d951f1527ec25d457ccb53e3d4ca7201f0d7bd11a40121f7af09e3a0c`, `52054c106c7731e4d08814895fb5a15bcc8fb1d9af952e7aa267e286cf267f51`, `1dcf30d153db808e1ca9305cb52b032603605db4c8d4d577b46e86a3ad2a3b8d`, `f743d4fc09b39a0321fbac08224d1a90d7673173fdaaddd784caf668941c85a7`, `76b44fbdfe5e2a4acf88eb53a068d7369d32a12bc9f8f5ab638ca07099bf8702` | diff base; grep (contract) |
| the same eight at T-1 and T-2 | T-1: the plan `a629c6c7…`, the seven others equal to U-1; T-2: the plan `a629c6c7…`, the contract `c4d94d4a…`, the six others equal to U-1 | hashed |
| `src/models/__init__.py` (F-1) | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | hashed |
| `src/models/artifacts.py` (F-1) | `79dc00c3f5f3f7e25a1c8e67b4c61ffb09e1479c06385316d02641177b0b20d5` | hashed |
| `src/models/fold_procedure.py` (F-1) | `274997ceb41d8a2ed9beeeecb0017766efa13fec49ce90e8745a7d8e6bf9066f` | hashed |
| `src/models/pipeline_common.py` (F-1) | `436eb40f9ec7fa6c8e8af449bdbcd825b586fd31a19d3e36d8152c5a2ab4f35f` | hashed |
| `src/models/pipeline_onehot.py` (F-1) | `a4baeeb7884ed7b963a4f98a4612d0e610c7b01d9de0d9174b984e2daa1b8ee2` | hashed |
| `src/models/pipeline_woe.py` (F-1) | `a525d978f1c39d9837449dc9a92012bf54874cfb9d5500be8d85f48a080cfe5e` | hashed |
| `src/models/scorer.py` (F-1) | `7687712900f2129fffc80015fdfd9caf4c43b329b2ebef82ae0c981d2e4c469d` | hashed |
| `tests/test_code_hygiene.py` (F-1) | `8c2167b7a2f794252afb11dae92981af32dc7f41d72153ef14479dbd45714da0` | hashed |
| `tests/test_models_estimator_settings.py` (F-1) | `3e1d484c5c560d043a0725a44bb6a72584bad52af20617c6d540c9fa4e2e5ed1` | hashed |
| `tests/test_models_fold_procedure.py` (F-1) | `c508f567c4ef4a15177fbe84c49784af736fe90e1f0ad332dbb9a26d4d64b55d` | hashed |
| `tests/test_models_import_origin.py` (F-1) | `26d8c4af6b56e0b942a53e6f8b692cd150166beb1798078d7511d946ad51336d` | hashed |
| `tests/test_models_library_checks.py` (F-1) | `6b6a54a417f7fadb0ac5923f8801ca2fd380490ca22400cee48350b2a0bcf376` | hashed |
| `tests/test_models_oof_writer.py` (F-1) | `24344048bc25709622cb85a062fa65ec9c97b3b797a57b04b46696a363d5f0ae` | hashed |
| `tests/test_models_pipeline_common.py` (F-1) | `639d27c8a11632c882828fc38059e364b12066f79dd96487921a23b8f202fb3a` | hashed |
| `tests/test_models_pipeline_onehot.py` (F-1) | `53ed2b83270b328736bbd300055ad1273ddc423150fb26c4d5ac9814e527601e` | hashed |
| `tests/test_models_pipeline_woe.py` (F-1) | `76679da43c6d92b0ff6ebff566e6822af12d7535cdb7b87f05a52db6c04e391d` | hashed |
| `tests/test_models_s8_study.py` (F-1) | `9bf630188e605bc1a86f9c136b77fa7538b1eb671a6effe08c24eebcd03eb6f8` | hashed |
| `s33c-initial-review-report.md` (`main`) | `596551867c10df883c1a9e63b5ff8be0a69a86865a938018d29c09a010bd37c4` | §3 to §5 |
| `s33p-initial-review-report.md` (`main`) | `94e52198a837e1ca7740f2b1b2c99b5b358a89815e12d533f992c1ed07fb0551` | hashed (S33-p turn) |
| `s33c-recheck-1-report.md` (`main`) | `1d81087afaedc0f8eaab88320a43416ffae22df4635b7c3e027059e55b73141e` | read in full |
| `s33p-recheck-1-report.md` (`main`) | `deac5a077f5539abfb7a4022b407deeb447492cae33678b875e57fad99528f6f` | hashed (S33-p turn) |
| `step33-review-s33c-s33p-r2/turn-report-01.md` | `7867fd812cf74fbd234f4ad5c1f4a929d211f92ad4ade402381942cac0cf8444` | read in full |
| `f2-feature-rows-read-path-design-draft-01.md` | `1fffbfa88d92646ef7c2a1023df10e908dd2ca697f6d7789d44e569c30fb266e` | read in full |
| `plan-phase3-od-p3-row-feature-read-draft-01.md` | `06387b5e1a0caa04d27ee8b8366d3dfe6ec033a9fdf50301a6a37b6c366f8a6a` | read in full; row compared |
| `contract-od33-amendment-feature-read-draft-01.md` | `c94545233c711e0b9cc318b95f7c81cd2891c3b6f4306be677d4212afd3a1628` | read in full; texts compared |
| `decision-sheet-2026-11-03-draft-02.md` | `7ed8a9e0e22e396013f6548b450264daa89cffa43ebe3cae3f2672541aa3636a` | read in full |
| `decision-sheet-2026-11-03-draft-03.md` | `cd76a613aec8913bb951f5ddcd690edf8710b12d11035cf85e955d05455b600e` | read in full |
| `decision-sheet-2026-11-03-draft-04.md` | `cd46b31ddd680475bbf4164215b5dd3ab6c359aed952cef15a1666e08cf09850` | read in full |
| `decision-sheet-2026-11-03-draft-06.md` | `ddf8b40f5fd1cb18ef2eb8ad2fe8bb7554ada6551f3042b95d47548ae12b5c07` | read in full |
| `decision-sheet-2026-11-03-draft-08.md` | `353465625264035c3fdaa845f343eea3616c3ad29effcc7fa3aaa4b9e2d189d5` | read in full |
| `decision-sheet-2026-11-03-draft-09.md` | `825904a8477b16f8bbdb6dd29bb4978bac572f3af1e21ed944704823f3bf0f15` | read in full |
| `pha3-turn-report-03.md` | `081ddf4fd2430144a7697c329e3b69d878160e561b3a7dd22592ee7211ba1f61` | read in full |
| `pha3-turn-report-04.md` | `b90dae127c4e699176925d167b166505e34e31bb520617d3c8fa5fda461722ac` | hashed, not read |
| `pha3-turn-report-06.md` | `d1b4ffb6db0715b2ff0cbaefb3d2c7d66139192a1049eb25015408893ed49b74` | read in full |
| `pha3-turn-report-08.md` | `d930000c3e7033e7cebb0dcc3e66b26b4982e1690f0b3b3bee0f333d2fa1de13` | read in full |
| `pha3-turn-report-09.md` | `2e3616f91bbbb051a102c25ee42d8c958b87be2cb0e80f42951464d7c83a0cd8` | read in full |
| `pha3-turn-report-11.md` | `afcc0cee683ccf0774d8ae943ef358f00a4a020138318b2791e9104e27044a9f` | read in full |
| `pha3-turn-report-12.md` | `83aaa5efe4796dc899380bea80658689e7ac4e6e385c443964bd25ab26528715` | read in full |
| `pha3-fix-proof-tests-copy08-draft-02.md` | `434f571ffd212f569fa47bc7b3ec05405dc8b5300d9f3bfd25073c8822f9c2f8` | lines 1-28, 130-265; headings |
| `pha1-record-draft-01.md` | `8e95ba5dbc3d85c5310f44a35d1992bb38f2947ff4554d6548b9f873e3899335` | §7 (lines 106-128); headings |
| `review-s33c-s33p-recheck1-prompt-draft-01.md` | `17fbf95552a7a0e27ca66f6250d6c42737180bafacca38b6cb6d9858664123ee` | lines 150-244; headings |
| `execution-plan-step-3-3.md` (`main`) | `14a5035b96c23b09bc366c662f32ae3ae0acc5cdd13d04b6983d286c482cd6f3` | hashed |
| `protocol-phase-3.md` (`main`, version 7) | `4acfea8c7899504530079f012d907eb9e610fd01125c8158a2db9cfa96db99d6` | §4, §5, §17, §19, §21, §22, row UD-71 |
| `execution-contract-step-3-2.md` (`main`) | `e95a6b36e89a37a7ec115db7b4bf71476d78293408ff32353c610837b839d874` | hashed |
| `docs/17-phase-3-intake.md` (`main`) | `dbdc2fda23aedc3bf0cf985bdfa91299b614d4d9fd04bcb1cb5efe8a7c7b8bc8` | hashed whole; line 36 only; the line numbers of one path (`grep -F -n -o`) |
