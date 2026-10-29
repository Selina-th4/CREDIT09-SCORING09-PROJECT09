# STEP 3.2 — Pha 7 record (draft 03: turn 2 continued, the proof P7-M10)

**Status:** written by the implementer on 2026-10-28 at 19:10 +07 (`date` before the write: 19:10:14), in the session
"STEP 3.2 Pha 7 — Full suite and evidence", under the Owner's message headed "Owner, 19:05 NGÀY 28/10/2026" (M10-Q1
(a), M10-Q2, M10-Q3, P7-M10, P7-BN (a), P7-L4 (a)). Drafts 01 and 02 are kept as written (draft 02,
`pha7-record-draft-02.md`, SHA-256 `8fabf9914f1a7c96a36f49c07cbbd1d7e68d59209a3d4cbc05c171551ca9a6c5`). No test and no
code of the repository was run; the driver was checked with `compile()` only; nothing was written in the repository;
none of the files that S32-p reads was changed. This record decides nothing.

## 1. View 23 (M10-Q1 (a))

`src/pipeline/staging.py`, module-level mode of the structure view, under L-4, in copy 12, run from `$C/tree` as a
command of its own, printed to the screen, standard error in the session's scratchpad (`sv-p7-stderr-23.txt`): exit
zero, standard error empty. Imports at import time: `__future__`, `hashlib`, `pathlib.Path`, `numpy`, `pandas`,
`pyarrow` (with `compute`, `csv`, `parquet`) and `src.loading.read_header`; ten imports, three assignments, nine
functions; no call at import time; no file-access call; no process or environment call. Nothing was written in the
copy.

## 2. The two STEP 3.1 records (M10-Q2)

Their SHA-256 values were checked first, equal to the Owner's: `pha1-reads-record.md`
`0ab6470d67ba350d411a75cc2a816e08c3cfc2525af20b8598d06c4e5c51d028` and `pha1-ag1-decision-drafts-02.md`
`f5ebcfbc48432d2acb24029b355eb98144bb9cab50825405fb192754f67666ec`, both in `~/CREDIT09-local-drafts/step31-execution/`.
Read: lines 30 to 40 and 339 to 352 of the first, lines 56 to 84 of the second; nothing else of either.

## 3. Files made (all new, in `step32-execution/`)

| File | SHA-256 | Note |
|---|---|---|
| `pha7_m10_access_scan.py` | `48d479dc7410129cac0136c64d1077f520eb6c7c8eaa9f96de93531f9407fa46` | the driver; `compile()` exit zero; never run |
| `pha7-proof-m10-access-scan-draft-02.md` | `2eab55ddb9597422e87e394d9a66f60a79f3562664e0b9dbae39b338121d17f4` | proof P7-M10, for the advisory session's reading and the Owner's acceptance |
| this record | — | — |
| `decision-sheet-2026-10-28-draft-07.md` | — | written after this record |

## 4. Design points of the driver, for the Owner's view

- One call of `access_scan` with the resolved tree of copy 12, the form of the STEP 3.1 command.
- The count is written as a letter code (`none` for zero), since the inner mask removes every numeric character; the
  STEP 3.1 command printed it in digits.
- An entry is kept only when its text starts with the path of a new file and a colon; an entry that names a new file in
  another form stops the driver, so that no entry of another file is ever written.
- The driver prints nothing; the block discards its console output; the result reaches the screen only through the
  mask tool.

## 5. Commands of this part of turn 2

Every command that measures an exit status ran under `/bin/bash` with its expected status stated first, held no pipe
character and gave the status stated. No git command. No search.

## 6. Deviations and observations

None.

## 7. Scan (P6-N1 (b)) and backup (B-1)

Recorded in the turn's report and in the next draft of the day's sheet.

## 8. State left

- Repository unchanged: branch at `f4b35a1abe6ffcba513131cd07ab554a74cd0341`, `main` at `abcec98…`. Copy 12 unchanged
  (the view writes nothing in it).
- Waiting: the advisory session's reading of P7-M10 draft 02 and the Owner's acceptance line naming its SHA-256 before
  its run; the report of S32-p; the acceptance line of P7-R before turn 3.
