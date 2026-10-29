# STEP 3.2 — Pha 7 record (draft 02: turn 2, while S32-p runs)

**Status:** written by the implementer on 2026-10-28 at 18:58 +07 (`date` before the write: 18:58:23), in the session
"STEP 3.2 Pha 7 — Full suite and evidence", under the Owner's message headed "Owner, 18:46 NGÀY 28/10/2026" (P7-M (a),
P7-S (a), P7-T2 (a), P7-W (a), P7-G (a), P7-D, P7-D8). Draft 01 (`pha7-record-draft-01.md`, SHA-256
`5ca1b40bc871f34680f32a56bd4102c5aaa1f935aa5209690cf7ab61667a35b8`) is kept as written. No test and no code of the
repository was run; nothing was written in the repository; none of the files that S32-p reads was changed. This record
decides nothing.

## 1. P7-D8, item (4)

The output of command 30 of turn 1 went to the screen of the session only; no file of the session's scratchpad holds
it, so nothing is deleted under item (4). `mask_line_p7.py` (scratchpad) holds no prefix and is not used again.

## 2. What was read in turn 2

- **The contract on `main`** (the scratchpad copy of turn 1, SHA-256
  `44d38a22681392da9fedbbc9ff2680ab42f6f8be8ca92c0ec4fd31d6b6223f52`): §A items 1 and 9 (lines 97 to 182), §D row M10,
  §F with §F.1 (lines 308 to 339), and the lines that a search for the git row, `access_scan`, L4, AG1-Q8 and `bins_`
  found.
- **§F.1 files, each written by `git show main:<exact file>` to the scratchpad:** the protocol (SHA-256
  `7ae0707f895f39dee4e4ec8e5c3b92bafac28c6c583750fa7875205f65490fb3`), the PHASE 3 plan (SHA-256
  `6129aaa83342671766876ceb6ac93f5d0e2b8568fd41621b8bd0345efa77aade`), `docs/17-phase-3-intake.md` (SHA-256
  `dbdc2fda23aedc3bf0cf985bdfa91299b614d4d9fd04bcb1cb5efe8a7c7b8bc8`) and the journal (SHA-256
  `f72886a278b2ae1f7a343b9433f1b8e4a65165b77a9246fdaad4558ec4139ae7`), at the lines listed in
  `pha7-l4-impact-evaluation-draft-01.md` §1 and, for the protocol, lines 1180 to 1214 (A1 and A2).
- **Drafts:** line 79 of `decision-sheet-2026-10-28-draft-01.md` and line 23 of `-draft-02.md` (AG1-Q8); line 20 of
  `decision-sheet-2026-10-26-draft-18.md`; §4 and §6 of `pha2-record-draft-02.md`; the K2 line of
  `commit-set-pha4-draft-01.md`; the other commit-set drafts searched for two file names only.
- **Under OD32-14, in the repository working tree:** `src/models/artifacts.py` whole; `src/models/pipeline_woe.py`
  lines 150 to 209; the lines of `tests/test_models_runner.py` and `tests/test_models_pipeline_woe.py` that hold
  `bins_`. The conditions of each are in `pha7-bins-check-draft-01.md` §2.
- No structure view, no copy file, no file of the never-read list, no data, no transcript and no shell history. The
  STEP 2.5 contract, outside §F.1, was not read.

## 3. Results of turn 2

| Item | File | SHA-256 | Result |
|---|---|---|---|
| AG1-Q8 (a), `bins_requested` and `bins_actual` | `pha7-bins-check-draft-01.md` | `8f94c53a8861583d4c034fa5553e4a966e704b085295087bf3a6706f7baa5bfc` | no breach of the A2 constraints; for a string predictor `bins_requested` is null and `bins_actual` counts the vocabulary, the missing token included, while for a numeric predictor it counts the interval bins without the missing bin; the string values are pinned by no test; options for the Owner (P7-BN) |
| The L4 impact evaluation | `pha7-l4-impact-evaluation-draft-01.md` | `47354a41ea1c7f36e78e6d270db92897263590cbf054a6926c44827975c469e2` | from §F.1 files only: the column guard, the A1 map and the A2 constraint (5) check the names of every model input against the frozen contract, independently of G24, from STEP 3.3 on; the content of the INST columns stays outside them; options for the Owner (P7-L4) |
| M10, second part | `pha7-proof-m10-access-scan-draft-01.md` | `104d3962145dcd2acdcde4e4a7d2c2e7d045132a9c232a1d72fe4af328ab6428` | `access_scan` is code of the repository, so the way to run it is written as a short proof; not run; the driver waits for the Owner's answers M10-Q1 to M10-Q3 |

## 4. Commands of turn 2

Every command that measures an exit status ran under `/bin/bash` with its expected status stated first, and held no
pipe character (P7-R1). Git only in the forms `git show main:<exact file>`, `git log -1 --format=%H -- <exact file>`
and `git diff --quiet HEAD -- <exact file>`; every search a `grep -n` on named files, its output written to the
scratchpad. Every status was as stated.

## 5. Deviations and observations

The Owner recorded at 18:46 +07: P7-D6 and P7-D7 as process deviations with no effect; P7-O1 as the Owner's own
deviation with no effect (auto mode from about 18:1x to 18:40 +07, every command within the grants); P7-O2 as the
deviation P7-D8, with its rules (1) to (4) in force from that message. No new deviation in turn 2.

## 6. Files made in turn 2 (all new, in `step32-execution/`)

| File | SHA-256 |
|---|---|
| `pha7-bins-check-draft-01.md` | `8f94c53a8861583d4c034fa5553e4a966e704b085295087bf3a6706f7baa5bfc` |
| `pha7-l4-impact-evaluation-draft-01.md` | `47354a41ea1c7f36e78e6d270db92897263590cbf054a6926c44827975c469e2` |
| `pha7-proof-m10-access-scan-draft-01.md` | `104d3962145dcd2acdcde4e4a7d2c2e7d045132a9c232a1d72fe4af328ab6428` |
| this record | — |
| `decision-sheet-2026-10-28-draft-06.md` | — (written after this record) |

In the scratchpad: the four `git show` copies and the search results of turn 2.

## 7. Scan before the backup (P6-N1 (b)) and backup (B-1)

Recorded in the turn's report and in the next draft of the day's sheet.

## 8. State left

- Repository: branch `step-3-2-models` at `f4b35a1abe6ffcba513131cd07ab554a74cd0341`, `main` at `abcec98…`; nothing
  written. Copy 12 unchanged since turn 1.
- Waiting: the report of S32-p (its own session); the Owner's answers M10-Q1 to M10-Q3, P7-BN and P7-L4; the acceptance
  line of P7-R. Turn 3 starts only after that line.
