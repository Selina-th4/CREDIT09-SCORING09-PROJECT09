# STEP 3.2 — Pha 9 record (draft 03: the restart, the new scan script, and the closure drafts of revision 02)

**Status:** written by the implementer on 2026-10-29 at 14:47 +07 (`date` before the write: 14:47:26), in the session
"Step 3.2 pha 9", under the Owner's message headed "Owner, 14:39 NGÀY 29/10/2026" (the restart; R-SCR; SCAN-1;
P9-S1 (a); AG4-Q2 to AG4-Q8). Drafts 01 (`pha9-record-draft-01.md`, SHA-256
`68e35f80b2df2b398bd18179a636275ad1bf3f36915e322d8fdab232f928b1ec`) and 02 (`pha9-record-draft-02.md`, SHA-256
`7aad3cae8308f8d63c2bf5bf939dbd3cc55ede0643f9b46a37b5fd4cc96e1ceb`) are kept as written. Nothing was staged,
committed, pushed or switched in the repository; nothing was deleted; no seal check was run. This record decides
nothing.

## 1. The restart, as the Owner states it (14:39 +07)

- The machine restarted at about 14:31 +07 (an uptime of five minutes at 14:36 +07), and the temporary folder
  `/private/tmp` was emptied. Lost with it: `p6n1_scan_p7.py` (SHA-256
  `3dd3c033b9a73393628fc80ee0d185d0190c842254e30eb001ad3290b69a024f`) of the Pha 7 session, and every file of this
  session's temporary folder, among them the scripts `m1_s17_check_p9.py` (SHA-256
  `214298bb84ad394d1dce6a53c72d6d58d6ee8a17e61d541ac9650574786a74ce`), `make_pha9_proof.py` (SHA-256
  `015133bfb94ac1ed3483ca0426dfcb4762429123c1a0d68c2fd519169625b175`), `compare_m13_with_m9.py` (SHA-256
  `0cdf55cc08b2c7b6ba94015d3081d29d026ccf37e94c25866186f6bcc7e77bb5`), `build_from_template_p9.py` (SHA-256
  `12ed48a970f89caf60ebeefa5ba68c9eb04873104d44b9a463c8af93e3324ff8`) and `make_closure_candidates_p9.py` (SHA-256
  `a65500a3d3f8ddeff936e96664d37cdfedd612131d41c63a6d15855b145dd9ab`). The drafts in `~/CREDIT09-local-drafts/`, the
  project repository and the backup repository were not affected.
- Also lost from this session's temporary folder, none of them pinned by a SHA-256 in a record: the `git show` copies,
  the templates of the builder, the search outputs, the output file of the search of turn 1 that the Owner had kept
  unopened, the helper scripts `row_prefixes_p9.py`, `scan_counts_view_p9.py` and `locate_six_digit_lines_p9.py`, and
  the outputs of the four runs of M13 in the session's task folder, which `pha9-record-draft-02.md` §3 holds verbatim.
- **The advisory check after the restart, as the Owner states it:** the SHA-256 of the ten files of the closure turn
  as reported; the first 611 lines of `execution-contract-step-3-2-closure-rows-draft-01.md` byte-equal to the contract
  on `main`; the journal on `main` (`f72886a278b2ae1f7a343b9433f1b8e4a65165b77a9246fdaad4558ec4139ae7`) with one empty
  line and the entry appended giving `a6db60f132e70c0f25b78edacda9c4425b65536a204a9425938c2f0918a68ac9` (4212 lines),
  the value of C17; in the five new rows, thirty-six pairs of a file name and a SHA-256 matching the files, four
  scripts no longer on disk (lost), and eight other values known (the protocol, the plan, the S32-p report, the
  archive, the configuration file and two tools); `main` equal to the remote at
  `9a263c27e0aa79809552fef2d2907a3f4141dbd8`; the backup repository at `6dcdbb8`.

## 2. The Owner's decisions of 14:39 +07

| # | Decision |
|---|---|
| R-SCR | a new rule: every script that a record, a sheet or a row pins by its SHA-256 is written to `~/CREDIT09-local-drafts/step32-execution/` and backed up under B-1, never kept only in a temporary folder of a session |
| SCAN-1 | a new scan script `p6n1_scan_v2.py` in `step32-execution/`, with the counts and the output form of `p6n1_scan_p7.py`, counts only, reading the prefixes at run time from line 16 of `decision-sheet-2026-10-27-draft-35.md` and never printing that line or any part of it, masked or not; checked before use: (i) seven prefixes loaded, (ii) at least one prefix line when run on that sheet, (iii) the counts of the old script reproduced on three files; a check that fails is a stop; its SHA-256 reported for the Owner's approval before it is used for a backup |
| P9-S1 | (a): a closure package draft 02, its C13 naming the plans folder once through the variable `F`, as B8 of AG-3 |
| AG4-Q1 | later: the Owner decides on the candidate draft 02 after the advisory check |
| AG4-Q2 | (a): the Owner runs S-1 to S-3 from §G.1 of the STEP 3.1 contract in the Owner's own terminal and states the results in words before set C |
| AG4-Q3 | (a): P9-D5 a process deviation with no effect |
| AG4-Q4 | (a): two commits, C-a then C-b |
| AG4-Q5 | (a): AG3-O1 to AG3-O5 kept in OD32-49 |
| AG4-Q6 | (a): which STEP 3.2 records enter the repository is decided by the Owner after the closure |
| AG4-Q7 | (a): the copies and the outputs of the `rtk` hook deleted by the Owner after set C has run and been pushed |
| AG4-Q8 | (a): the destinations paragraph of the journal entry kept as written |

## 3. This turn's checks

- **`rtk` check**, a command of its own: `wc -l` on `pha9-record-draft-02.md` and
  `decision-sheet-2026-10-29-draft-08.md`: `724`, `78`, `802 total`, no `Σ`; exit zero.
- **`p6n1_scan_v2.py`** (SHA-256 `dfbdba3948e892c22ea000cc34de6732e20e477b9d94f5ab8b910d63c1bcf36d`), written to
  `step32-execution/`: the arguments, the reading of the rule row, the patterns and the seven counts of
  `p6n1_scan_p7.py`, whose source was read in turn 1 of Pha 9; one change, the mention lines given as a count only,
  without their line positions (SCAN-1, counts only; AG3-O6). It never prints a prefix or the rule row.
- **The checks of SCAN-1**, under `/bin/bash`, each exit stated first and zero; the three reference files checked first
  with `shasum -a 256 -c` (three `OK`):

| Check | Output | Expected | Result |
|---|---|---|---|
| (i) | `prefixes loaded: 7` in both runs | seven | as expected |
| (ii) | `decision-sheet-2026-10-27-draft-35.md`: name 0; Cc/Cf 0; prefix lines 1; sealed-word lines 0; six-digit lines 0; DEC headings 0; mention lines 1 | at least one prefix line | as expected |
| (iii) | `execution-contract-step-3-2-ag3-rows-draft-01.md`: sealed-word lines 1, mention lines 19, every other count 0 | sealed word 1, mention 19, the rest 0 | as expected |
| (iii) | `pha9-proof-tests-copy13-draft-01.md`: mention lines 3, every other count 0 | mention 3, the rest 0 | as expected |
| (iii) | `decision-sheet-2026-10-29-draft-05.md`: every count 0 | every count 0 | as expected |

- **The copies of `main` made again** in the session's temporary folder `p9-inputs-r/` by `git show main:<exact
  file>`: the contract `745624059a22c72e3dc0e4efc4a08d07b654504da4dc7cbb486e2701db7ce4f1`, the STEP 3.2 plan
  `3457acd575f595cf41cee79aa38a6d1fa2dc588de9e0c9f4f9b055838adfa6bc` and the journal
  `f72886a278b2ae1f7a343b9433f1b8e4a65165b77a9246fdaad4558ec4139ae7` (three `OK`); `git rev-parse HEAD`
  `9a263c27e0aa79809552fef2d2907a3f4141dbd8`.

## 4. The closure drafts of revision 02 (written after this record and the sheet draft 09)

All new in `step32-execution/`; every diff made with `diff -u --label`; their SHA-256 values are in the turn's report.

- `execution-contract-step-3-2-closure-rows-draft-02.md`, with its diffs from the contract on `main` and from the
  rows candidate draft 01: in OD32-49, the restart and the lost scripts with their SHA-256 values kept as the trace,
  R-SCR, SCAN-1, P9-S1 (a), and P9-O9 with AG4-Q8 (a), and the sheet draft 09 and this record added to its sources; in
  OD32-50, AG4-Q1 asked in the sheet draft 09, the answers AG4-Q2 to AG4-Q8 added, and the journal entry draft 02
  named. OD32-46 to OD32-48 unchanged.
- `execution-contract-step-3-2-closure-status-draft-02.md`, with its diff from the status candidate draft 01: the same
  closure status line on the rows candidate draft 02. `execution-plan-step-3-2-closure-status-draft-01.md` unchanged.
- `journal-entry-step32-closure-draft-02.md`, with its diff from draft 01: one change, in the paragraph "Command
  records", which now names the gap of the command record, the four scripts that the rows pin by their SHA-256 and that
  were lost at the restart, with their recorded values and the outputs of their runs as the trace and R-SCR. The reason:
  a closure record states what its record trail lacks, as the STEP 3.1 closure entry of 2026-10-24 named the gaps of its
  command record. Nothing else changed; the destinations paragraph stays as written (AG4-Q8 (a)).
- `step32-closure-package-draft-02.md`, with its diff from draft 01: C13 with the variable `F`; the SHA-256 values of
  the drafts of revision 02 and of the journal after the append; the line counts that follow from the entry draft 02;
  the answers AG4-Q2 and AG4-Q4.
- The scripts that make them, written to `step32-execution/` under R-SCR: `make_closure_drafts_v2.py` and
  `build_from_template_v2.py`.

## 5. Sources read in this turn

- The Owner's message of 14:39 +07; the source of `p6n1_scan_p7.py` as read in turn 1 (no longer on disk); the texts
  of the closure drafts of revision 01 as written in turn 3.
- The copies of `main` of §3. No other file was read.
- Not read: any file under `src/` or `tests/`, any file in a copy, any data, the files of the never-read list, the
  sheets of 2026-10-27 drafts 35 and 36 (the scan script reads line 16 of draft 35 at run time and prints counts
  only), transcripts and shell history.

## 6. Files made

- In `step32-execution/`: `p6n1_scan_v2.py`; this record; `decision-sheet-2026-10-29-draft-09.md`, written after it;
  the drafts and scripts of §4.
- In the session's temporary folder: `p9-inputs-r/` (the three copies of `main`), the journal after the append made
  from the entry draft 02, and the template of the package draft 02.

## 7. Deviations and observations

- No new deviation in this turn up to this record: every command that measured an exit status ran under `/bin/bash`
  with its expected status stated first and no pipe character; the `rtk` check ran as a command of its own.
- **P9-O10:** the restart of §1 is an event outside the sessions' control, not a deviation; it removed no draft and no
  file of either repository.

## 8. State left

- Repository: `main` at `9a263c27e0aa79809552fef2d2907a3f4141dbd8`, the working tree on `main`; the branch
  `step-3-2-models` at `6b722550fe2c06c54ab0a8dc252d868db9884949`; nothing changed by the implementer.
- The ten files of the closure turn, the new script and the files of this turn are not yet backed up: the backup
  waits for the Owner's approval of the SHA-256 of `p6n1_scan_v2.py` (SCAN-1). Next: the Owner's answers to part B of
  the sheet draft 09.
