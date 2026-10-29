# STEP 3.2 — AG-1 record (draft 01: the `OD32-n` rows of Pha 0 to Pha 6 and the command sets A and B)

**Status:** written by the implementer on 2026-10-28 at 00:06 +07 (`date` before the write: 00:06:05), under the
Owner's message headed "Owner, 23:37 NGÀY 27/10/2026" (prepare gate AG-1 only: the `OD32-n` rows that record the day's
decision sheets of Pha 0 to Pha 6, and the command sets for the Owner's commit on `main` and the merge into the
branch; no Pha 7 work). This record does not decide AG-1, which is the Owner's. Nothing was staged, committed, pushed
or switched by the implementer; sets A and B were not run.

## 1. Checks at the start

| # | Check | Expected | Result |
|---|---|---|---|
| AG1-1 | `rtk` hook: `wc -l` on `protocol-phase-3.md` and `execution-plan-phase-3.md`, a command of its own | last line `total`, no `Σ` | last line `2108 total` |
| AG1-2 | M1 at the branch head (contract §D form, under `/bin/bash`): `git rev-parse HEAD` and `git rev-parse --abbrev-ref HEAD`; `git show <commit>:<path>` for `main` `91b7e3eb0f1ef35783df253f50ce9765857a9641` and the head, for the protocol and the PHASE 3 plan, each written to a file and hashed; `git diff --quiet HEAD --` on both; the §17 sections compared with `cmp` | head `9a474728c7e44f3aa35bba76a9ef71da8215ffb3` on `step-3-2-models`; every exit 0 | as expected: protocol `7ae0707f895f39dee4e4ec8e5c3b92bafac28c6c583750fa7875205f65490fb3` and plan `6129aaa83342671766876ceb6ac93f5d0e2b8568fd41621b8bd0345efa77aade` on both; §17 identical (`cmp` exit 0); the last register row, version 6, holds the protocol SHA-256; both `git diff --quiet` exit 0. **M1 PASS** |
| AG1-3 | the SHA-256 of the fifteen inputs named by the Owner (the contract and the STEP 3.2 plan by `git show main:<exact file>`; the protocol and the PHASE 3 plan from AG1-2; the seven closing Pha records; the last sheets of 2026-10-26 and 2026-10-27; the two command-set templates) | the Owner's values | 15 of 15 equal; the contract has 583 lines |
| AG1-4 | `OD32-18` to `OD32-31` unused: `grep -c` on the journal, the PHASE 3 plan, the protocol, the STEP 3.2 plan and the contract (each by `git show main:<exact file>`), and `grep -l` on `step32-execution/` | exit 1 (no line) everywhere | as expected |

## 2. What was read

- The contract and the STEP 3.2 plan in full (copies taken with `git show main:<exact file>`).
- All 58 day's decision sheets, `decision-sheet-2026-10-26-draft-01.md` to `-21.md` and
  `decision-sheet-2026-10-27-draft-01.md` to `-37.md`, in full; their SHA-256 values are cited in the rows.
- The seven closing Pha records named by the Owner, without their tables of test outcomes; and, where a sheet points to
  them for the Owner's words, the sections of `pha2-record-draft-01.md` (check P2-2),
  `pha3-record-draft-01.md` (check P3-1), `pha4-record-draft-01.md` (§1, §4, §5), `pha5-record-draft-01.md` (§1, §4,
  §7), `pha5-record-draft-03.md` (§1), `pha6-record-draft-01.md` (§5, §7) and `pha6-record-draft-02.md` (§2, §6, §7).
- The two command-set templates, and the Owner's written backup procedure (`feedback_draft_backup_auto_push.md`, the
  source that TS-1 (a) names).
- No file under `src/` or `tests/`, no copy, no data, no transcript and no shell history.

## 3. The rows

Fourteen rows, `OD32-18` to `OD32-31`, in English, in the two-column form `| ID | Decision |` of §V, each citing the
sheets and records that hold its items with their SHA-256 values:

| Row | Content |
|---|---|
| OD32-18 to OD32-24 | one row per Pha gate: G-0, G-M2, G-P2, G-P3, G-P4, G-P5, G-P6, with the Owner's time, the result of each gate M of the Pha, the commits, the copies with their name lists, and each accepted proof with its SHA-256 and time of acceptance |
| OD32-25 | the Owner's checks (branch, copy root, seal, name lists, T5 of version 6) and the Owner's answers to the questions of §F.2 item 6 |
| OD32-26 | the fill of OD32-10: the eleven files marked under U-3 |
| OD32-27 | the Owner's design and test decisions of Pha 1 to Pha 6 |
| OD32-28 | the trail of the amendments, the reviews and the merge of Pha 2 and Pha 3 (each already in force through its committed text) |
| OD32-29 | the operating rules the Owner set in the sheets |
| OD32-30 | the process deviations, the correct stops and the observations, with no effect on any result |
| OD32-31 | the items carried forward and where each goes |

Differences from the grouping the Owner suggested, with reasons:

- OD32-26 stands apart and cites its sources by name through OD32-18, without a SHA-256 of its own: one of the eleven
  file names holds the word that the third screen of P6-N1 (b) looks for, and a SHA-256 on the same line would make the
  screen count that line.
- OD32-27 is added: the sheets hold many design and test decisions (D-P1-1 to D-P3-1, the Pha 4 and Pha 5 decisions,
  R-P6-1) that are neither gate lines, checks, rules, deviations nor carried items, and §R.1 commits every day's sheet
  as a trail.
- OD32-28 is added: the sheets of Pha 2 and Pha 3 record the decisions behind OD32-14 to OD32-17, protocol version 6,
  the PV6 reviews and the merge; the row points to the commits that hold them and changes none of their texts.
- In OD32-29 the screen of P6-N1 (b) for the Owner's sealed set is described without its literal word, for the same
  reason as OD32-26.

Each row records a decision already taken; none changes a control. The one proposal in the sheets that would change a
control is listed apart (§6).

## 4. Files made in this turn (all new, in `step32-execution/`)

| File | Lines | SHA-256 | Note |
|---|---|---|---|
| `execution-contract-step-3-2-ag1-rows-draft-01.md` | 597 | `152b87fc1f380265363ad4b18759ca136ddc805da073c273b8dcc6002c7397ff` | superseded by draft 02 before any use: a doubled comma in OD32-18, nested brackets in OD32-20 and OD32-21, and in OD32-26 a SHA-256 mention on the line that holds the screened word |
| `execution-contract-step-3-2-ag1-rows-draft-01.diff` | 20 | `bce259f16e7c2f88f5b23461dcc123916b887cc678ca90f93ae55c01cc680a6b` | draft 01 against `main` |
| `execution-contract-step-3-2-ag1-rows-draft-02.md` | 597 | `44d38a22681392da9fedbbc9ff2680ab42f6f8be8ca92c0ec4fd31d6b6223f52` | **the candidate**: the contract on `main` (`e56dd123…`, 583 lines) with the fourteen rows appended after OD32-17 |
| `execution-contract-step-3-2-ag1-rows-draft-02.diff` | 20 | `8ec922d9039d973d47e02c94dbf2dbea850d4ff076b1f1540e420c7ce74b57c7` | draft 02 against `main`: one hunk, fourteen lines added, none removed |
| `execution-contract-step-3-2-ag1-rows-draft-02-from-draft-01.diff` | — | `6407a066b7664ff63200df1a87b9843755a3d64883e18803110f1f97f3d6206e` | the four corrections |
| `commit-sets-ag1-main-and-merge-draft-01.md` | 87 | `e0dccfda3467fb8ebce678f795e7e2d0d7bc7acaef94214a04192b608ffd6a18` | set A (A1 to A13) and set B (B1 to B13) |
| this record | — | — | — |
| `decision-sheet-2026-10-28-draft-01.md` | — | — | the day's sheet, written after this record |

The candidate was built by a script in the session's temporary folder that took every cited file name and SHA-256
from the files themselves, checked every proof and name-list SHA-256 against the value the sheets record, checked that
each row has the two-column form and that no character of the Unicode categories Cc or Cf occurs, and wrote the
candidate as a new file. `diff` of the candidate against the contract on `main`: `583a584,597`, exit 1; in the
unified diff, fourteen lines added and none removed.

## 5. Scan before the backup (P6-N1 (b))

The scan reads the secret prefixes of B-1 from the rule row of `decision-sheet-2026-10-27-draft-35.md` when it runs
(seven loaded), so they are written in no command and no file of this turn; it prints counts only. The counts of the
files of §4 and of the day's sheet are in the day's sheet, Part A. Because at least one count is not zero, the backup
is not made, and the counts go to the Owner (P6-N1 (b)).

## 6. For the Owner, apart from the rows

See the day's sheet, Part B.

## 7. State left

- Repository: branch `step-3-2-models` at `9a474728c7e44f3aa35bba76a9ef71da8215ffb3`; `main` at
  `91b7e3eb0f1ef35783df253f50ce9765857a9641`; nothing written in the repository.
- Copies: none made, none opened.
- Pha 7 not started. Next, after the Owner runs sets A and B: M1 at the new branch head.
