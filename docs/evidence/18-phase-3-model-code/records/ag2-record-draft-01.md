# STEP 3.2 — AG-2 record (draft 01: the `OD32-n` rows of the sheets of 2026-10-28 and the command sets A and B)

**Status:** written by the implementer on 2026-10-28 at 22:09 +07 (`date` before the write: 22:09:14), in the
implementer session of AG-2, under the Owner's messages headed "Owner, 21:26 NGÀY 28/10/2026" (prepare gate AG-2 only:
the `OD32-n` rows that record the day's decision sheets of 2026-10-28, gate AG-1 and Pha 7, and the command sets for
the Owner's commit on `main` and the merge into the branch; no Pha 8 work) and "Owner, 21:58 NGÀY 28/10/2026" (the
answer to the stop of the first turn). The Owner decided AG-2 at 21:58 +07 (S-1 (b), recorded as OD32-39); it is in
force when sets A and B run as expected and M1 is PASS at the merge commit. Nothing was staged, committed, pushed or
switched by the implementer; sets A and B were not run.

## 1. Checks

| # | Check | Expected | Result |
|---|---|---|---|
| AG2-1 | `rtk` hook: `wc -l` on the contract and the STEP 3.2 plan, a command of its own | last line `total`, no `Σ` | `597`, `105`, `702 total`; exit 0 |
| AG2-2 | M1 at the branch head (contract §D form, a script under `/bin/bash`, each exit measured on its own, no pipe character): `git rev-parse HEAD` and `git rev-parse --abbrev-ref HEAD`; `git show <commit>:<path>` for `main` `abcec98bbce5ea4d1523b057bd7ef8c0c14de896` and the head, for the protocol and the PHASE 3 plan, each written to a file and hashed; `git diff --quiet HEAD --` on both; §17 of the two plan copies extracted and compared with `cmp`; the last §17 row checked for the protocol SHA-256 | head `7d04ff9083311658d04c11c0033bc876b2414519` on `step-3-2-models`; every exit 0 | as expected: protocol `7ae0707f895f39dee4e4ec8e5c3b92bafac28c6c583750fa7875205f65490fb3` and plan `6129aaa83342671766876ceb6ac93f5d0e2b8568fd41621b8bd0345efa77aade` at both; §17 identical (`cmp` exit 0); the last §17 row holds the protocol SHA-256, no other row does; both `git diff --quiet` exit 0. **M1 PASS** |
| AG2-3 | the SHA-256 of the thirty-three inputs named by the Owner (the contract and the STEP 3.2 plan by `git show main:<exact file>`; the protocol and the PHASE 3 plan from AG2-2; the drafts directly) | the Owner's values | every value the Owner gave is equal; the contract has 597 lines; the values the Owner did not give are in the table below |
| AG2-4 | `OD32-32` to `OD32-39` unused: `grep -c` on the contract, the STEP 3.2 plan, the protocol, the PHASE 3 plan and the journal, each a `git show main:<exact file>` copy | exit 1 (no line) everywhere | as expected: `0` and exit 1 for each of the five |
| AG2-5 | the scan script of Pha 7 (S-5): `shasum -a 256` of `p6n1_scan_p7.py` in the temporary folder of that session | `3dd3c033b9a73393628fc80ee0d185d0190c842254e30eb001ad3290b69a024f` | equal; exit 0 |

The SHA-256 values that the Owner's message did not give, each equal to the value that the next sheet or record cites:

| File | SHA-256 |
|---|---|
| `pha7-record-draft-02.md` | `8fabf9914f1a7c96a36f49c07cbbd1d7e68d59209a3d4cbc05c171551ca9a6c5` |
| `pha7-record-draft-03.md` | `5ba817cfedcea9df2c9b012335d7a114f1f1c2b99ea02cb2360ac278376ccdbc` |
| `pha7-record-draft-04.md` | `9affd5691f036eb823679241e2da2d19a288eef0fc24a7c29b6d192ec6b719b1` |
| `pha7-record-draft-06.md` | `71cbaf979b63a8c4ea0dbfa074c6517614a4414a065bc3892d45573e05701496` |
| `pha7-record-draft-07.md` | `ffeaa97cf52d89aeb998876c0adf674a70b9f52904151fd4b1e2ee417302b20c` |
| `decision-sheet-2026-10-28-draft-02.md` | `0ac504d7831dd1be5d4ab8fe1c3e60f6dc95b83b69e05126a5f4358b6d043c40` |
| `decision-sheet-2026-10-28-draft-03.md` | `cd46a1dfb3d50074ad0f8b5851233a5bb8ce1214ec0e222d25e1710cb998d981` |
| `decision-sheet-2026-10-28-draft-05.md` | `94ae5447c2da1e613ef658b666e46c7fcb5c81891f2eff680d402ce9293fa6d2` |
| `decision-sheet-2026-10-28-draft-06.md` | `60cb277616ec1093565c0487737e998dbc1f85893181bceab756391d62bda5f6` |
| `decision-sheet-2026-10-28-draft-07.md` | `5ce041c20c4f5db4db120b8b3cb69a4ff4b6f00ab6fb924cb9ea850183fb7fff` |
| `decision-sheet-2026-10-28-draft-08.md` | `6fd2b66efb5706cf71901a692b49d17a64d12bab6d5b427beb24df7f1ebf2a7b` |
| `decision-sheet-2026-10-28-draft-09.md` | `f121517fa9d9b6df4f4f7c4dc9f8e686a0414bd5e3548f972f3760e1930c2b72` |
| `decision-sheet-2026-10-28-draft-10.md` | `4b2dc049f999a94faa729e6ffa8179cdcd4f24eaeadec54ef8acf46646fdaa87` |
| `decision-sheet-2026-10-28-draft-11.md` | `f5bdb72ae4aef694ad3c971374674fcbb432f984d8284d219691f1adc7f46b47` |
| `decision-sheet-2026-10-28-draft-12.md` | `16599244859ace45e638bc88b4b7c87bdc32d839261cdf6629475beabb3cdd25` |

## 2. What was read

- The contract in full (the working-tree file, whose SHA-256 equals that of the `git show main:` copy, AG2-O1); the
  rows are built on the `git show main:` copy.
- The fourteen day's decision sheets of 2026-10-28, drafts 01 to 14, the eight Pha 7 records, `ag1-record-draft-01.md`,
  `s32p-review-report-draft-01.md`, the two accepted proofs, the L4 evaluation, the bins check,
  `commit-set-pha7-draft-02.md` and `commit-sets-ag1-main-and-merge-draft-01.md`, in full.
- §6 of `pha6-record-draft-02.md` (the reading of the screens of P6-N1 (b), SC-P6-2); the Owner's two process notes on
  the scan and on the backup; the rows OD-P3-107 and OD-P3-108 of the PHASE 3 plan (a `git show main:` copy, L-2); the
  code of `p6n1_scan_p7.py`, to learn how it is called (S-5).
- No file under `src/` or `tests/`, no copy, no data, no transcript and no shell history.

## 3. The rows

Eight rows, `OD32-32` to `OD32-39`, in English, in the two-column form `| ID | Decision |` of §V, each citing the
sheets and records that hold its items with their SHA-256 values in the form `` `name` (SHA-256 `…`) ``:

| Row | Content |
|---|---|
| OD32-32 | gate AG-1 (00:24 +07), in force from M1 PASS at `f4b35a1`; the answers AG1-Q1 to AG1-Q12; sets A and B with their outputs; M1 |
| OD32-33 | gate Pha 7, P7-GATE (a) (20:19 +07), in force from M1 PASS at `7d04ff9`; P7-1 (a) and P7-2 (d); M9 FAIL with its six exceptions, M10 part 2, M12; copy 12; the two proofs accepted at 19:38 +07 with the SHA-256 of their scripts; evidence 18 and `docs/18` and their commit |
| OD32-34 | the review S32-p: the report, its verdict, the five NON-MATERIAL findings with the Owner's readings and their destination, the confirmed record, no re-check, the OBSERVATIONS, the reviewer's deviations |
| OD32-35 | the fill of OD32-26 for the seven test files of the base, the reads of G-3, the Owner's answers to the questions of §F.2 item 6, the answers M10-Q1 to M10-Q3 with Q-4 yes for the stated form only |
| OD32-36 | the operating rules of the day: P7-R1, P7-D8 (1) to (4), P7-CC (b), P7-B1 (a), P7-W (a), manual mode, the reminder of 00:24 +07, the clones under B-2 (a) |
| OD32-37 | the deviations and observations: AG1-D1 to AG1-D4, P4-D1 and P4-D2, P7-D0 to P7-D10, P7-O1 to P7-O3, P7-TR (a) |
| OD32-38 | the carried items: P7-BN (a), P7-L4 (a), O-7 with P7-O7 (b), what Pha 7 settled from OD32-31, and the destinations of OD32-31 that stand |
| OD32-39 | gate AG-2 (21:58 +07, S-1 (b)), in force when sets A and B run as expected and M1 is PASS at the merge commit; the acceptance of the S32-p report and its place in `plans/reports/` (S-2 (a)) |

How they were made. Draft r1 of the rows (seven rows) failed the build check of the first turn (the stop of TS-2:
four citations not in the paired form). Draft r2 was made from r1 by a script of four exact replacements, each checked
to occur exactly once, and one appended row, OD32-39; no other character changed. The build script then checked: the
597 lines of the contract on `main` unchanged; eight rows in the two-column form, their IDs in order from OD32-32; no
character of the categories Cc or Cf; none of the patterns that the scan looks for, and no number of six or more digits
standing alone; seventy-one pairs of a file name and a SHA-256, each equal to the file; no SHA-256 outside a pair; five
commit ids, each present in the sheets or records; and it wrote the candidate as a new file. Each row records a decision
already taken; none changes a control. In line with P6-N1 (b) the rows name neither the Owner's sealed set nor a
plans-folder path, and they do not write out the secret prefixes of B-1.

**The diff** (`diff -u --label`, P7-CC (b)), checked by a script: fourteen lines, the two label lines, one hunk
`@@ -595,3 +595,11 @@`, three context lines (OD32-29 to OD32-31, equal to the last three lines of the contract on
`main`), eight added lines byte-equal to the rows, none removed, no TAB character. The plain `/usr/bin/diff` that set A
row A4 prints was computed the same way: `597a598,605` and the eight rows.

## 4. Files made (all new, in `step32-execution/`)

| File | Lines | SHA-256 | Note |
|---|---|---|---|
| `decision-sheet-2026-10-28-draft-15.md` | — | `0deee262d3b276bf5d6afc1d869340241119b44347ed462065512ee678d9d59b` | the day's sheet: the checks, the stop, the Owner's decisions of 21:58 +07 and the outside event; written before the candidate so that OD32-39 cites it |
| `execution-contract-step-3-2-ag2-rows-draft-01.md` | 605 | `2848e6a42e8af33c048f1c8fc426e44e8e88431e0541e06ab21b5d274c71a677` | **the candidate**: the contract on `main` (`44d38a22…`, 597 lines) with the eight rows appended after OD32-31 |
| `execution-contract-step-3-2-ag2-rows-draft-01.diff` | 14 | `a888be39cb7262f985d2850e140d7dc62a19e47e3b8a720c898ff0888b8e3eb7` | the candidate against `main`: one hunk, eight lines added, none removed |
| `commit-sets-ag2-main-and-merge-draft-01.md` | — | `9745f809740d7aaba783d5c427a7b824f1844aca61ee4dbc74ff6b5b92253748` | superseded by draft 02 before any use (AG2-D4) |
| `commit-sets-ag2-main-and-merge-draft-02.md` | 103 | `0af39715ba1769d4bc68f9771ac6b7814e70d4740bc1a679b6c9f1f7561b3151` | **the command sets**: set A (A1 to A13) and set B (B1 to B13) |
| `commit-sets-ag2-main-and-merge-draft-02-from-draft-01.diff` | — | `553785dbd5d1a9761925d17bfe8c538d07673c7339f1a96c2c6ab85efd4433b5` | the two corrections of AG2-D4 |
| this record | — | — | — |

In the session's scratchpad: the M1 files and scripts, the `git show main:` copies, the two drafts of the rows, the
build and check scripts and their outputs.

## 5. Scan before the backup (P6-N1 (b)) and backup (B-1)

The scan runs `p6n1_scan_p7.py` (S-5), which reads the secret prefixes of B-1 from the rule row of
`decision-sheet-2026-10-27-draft-35.md` when it runs and prints counts only. Its counts and the backup are recorded in
the turn's report and in draft 16 of the day's sheet, since this record is one of the files they cover. Known matches
expected: in the candidate, the committed row "Must not read or open" of §F (the sealed-word screen) and the committed
lines that name the never-read folders, all unchanged text of the contract on `main`; in the diff, the context lines
OD32-29 to OD32-31.

## 6. For the Owner, apart from the rows

- **Sets A and B** of `commit-sets-ag2-main-and-merge-draft-02.md`: to be approved and run by the Owner; set B only
  after draft 16 of the day's sheet names the A11 commit.
- **AG2-O2 (observation):** the title line of `commit-sets-ag2-main-and-merge-draft-02.md` still reads "(draft 01)",
  carried from draft 01; its file name and status line give draft 02, and no command is affected.
- **The outside event** of the day's sheet, A.4: recorded as the Owner stated it; it becomes a row at AG-3. Nothing in
  this turn touched the paths it names.

## 7. Deviations and observations of this turn

- **AG2-D1** (the Owner, 21:58 +07: a deviation with no effect): the pipe character inside the quoted patterns of a
  `grep` that measured an exit status.
- **AG2-D4:** `commit-sets-ag2-main-and-merge-draft-01.md` was written with an estimated time in its status line, not
  one taken from `date` (OD32-29 (2)), and with a note saying that A4 was computed with checks equivalent to
  `/usr/bin/diff`, which had not been run in that form. Draft 01 is kept as written and replaced by draft 02 before any
  use; the plain `/usr/bin/diff` was then run and gave the expected `597a598,605`. No effect on any command or value.
- **AG2-O1** (the Owner: an observation with no effect) and **AG2-O2** (§6).
- AG2-D2 and AG2-D3: not deviations (the Owner, 21:58 +07).

## 8. State left

- Repository: branch `step-3-2-models` at `7d04ff9083311658d04c11c0033bc876b2414519`; `main` at
  `abcec98bbce5ea4d1523b057bd7ef8c0c14de896`; nothing written in the repository.
- Copies: none made, none opened.
- Next, after the Owner runs set A: draft 16 of the day's sheet naming the A11 commit; then set B; then M1 at the merge
  commit, when AG-2 comes into force and Pha 8 is allowed.
