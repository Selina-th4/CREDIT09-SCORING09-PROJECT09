# STEP 3.2 — Pha 7 record (draft 08: the Pha 7 commit, M1 at the new branch head, Pha 7 closed)

**Status:** written by the implementer on 2026-10-28 at 20:49 +07 (`date` before the write: 20:48:19), in the session
"STEP 3.2 Pha 7 — Full suite and evidence", under the Owner's message headed "Owner, 20:42 NGÀY 28/10/2026" (P7-DOC2
(a), P7-AG2REC (a), P7-AUTO (a), P7-COMMIT (a) run by the Owner, P7-M1 (a)). Draft 07 (`pha7-record-draft-07.md`,
SHA-256 `ffeaa97cf52d89aeb998876c0adf674a70b9f52904151fd4b1e2ee417302b20c`) and the drafts before it are kept as
written. No test ran; the implementer wrote nothing in the repository. This record decides nothing.

## 1. The Pha 7 commit (run by the Owner)

The Owner ran rows K1 to K8 of `commit-set-pha7-draft-02.md` (SHA-256
`ea231b9cef2f1f97c870e4b4de474d6582c6c51d15f4e9dc75c4ff1c7242400b`) in the Owner's own `/bin/bash`, one command at a
time, each as expected, and pasted the outputs in the message of 20:42 +07:

| Row | Output, as the Owner gave it | Exit |
|---|---|---|
| K1 | `21 passed` | 0 |
| K2 | `step-3-2-models`; `f4b35a1abe6ffcba513131cd07ab554a74cd0341`; no status line | 0 |
| K3 | `b54f1085969eb0f197c3d90bec7a9a3df7c228cbdd740744f5bedec30149a3f5` for `evidence.json`; `785712246b31eeb4ad1ae2fae1450b282b2c614802a66f9e59cbb7c3fc3b5334` for `docs/18` | 0 |
| K4 | `json: valid` | 0 |
| K5 | exactly `docs/18-phase-3-model-code.md` and `docs/evidence/18-phase-3-model-code/evidence.json` | 0 |
| K6 | commit `7d04ff9` "docs(evidence): record the model code gates, full suite and limitations"; `2 files changed, 1112 insertions(+)`; two lines `create mode 100644` | 0 |
| K7 | `7d04ff9083311658d04c11c0033bc876b2414519`; no status line | 0 |
| K8 | the Owner's decision to push: `f4b35a1..7d04ff9  step-3-2-models -> step-3-2-models`; the remote `refs/heads/step-3-2-models` equal to `7d04ff9083311658d04c11c0033bc876b2414519` | 0 |

The advisory session checked, as the Owner reports: commit `7d04ff9` has parent `f4b35a1` and adds only the two files;
their content in the commit has the SHA-256 of the two approved drafts; the remote `main` is still at
`abcec98bbce5ea4d1523b057bd7ef8c0c14de896`. The implementer's own check of the head is the first command of M1 (§2).

## 2. Checks at the new branch head

- **`rtk` hook (kickoff rule 1), a command of its own:** `wc -l` on the session's copies of the contract and the STEP
  3.2 plan printed `597`, `105` and `702 total`, no `Σ`; exit zero.
- **M1 at `7d04ff9083311658d04c11c0033bc876b2414519`**, in the form of §D and as run at `f4b35a1` (P7-R §1), under
  `/bin/bash`, each exit stated before the block, no pipe character, the outputs in the new scratchpad folder
  `m1-pha7-08`:

| Step | Result |
|---|---|
| `git rev-parse HEAD`; `git rev-parse --abbrev-ref HEAD` | `7d04ff9083311658d04c11c0033bc876b2414519`; `step-3-2-models`; exit zero both |
| `git show <ref>:<path>` for the protocol and the PHASE 3 plan at `abcec98…`, `main` and `7d04ff9…`, each written to a file | six commands, each exit zero |
| `shasum -a 256` of the six files | the protocol `7ae0707f895f39dee4e4ec8e5c3b92bafac28c6c583750fa7875205f65490fb3` at all three; the plan `6129aaa83342671766876ceb6ac93f5d0e2b8568fd41621b8bd0345efa77aade` at all three; exit zero |
| `git diff --quiet HEAD --` on each of the two files | exit zero both |
| §17 (`m1_s17_check_p7_08.py`) | one heading `## 17.` in each plan copy; the last §17 row holds the protocol SHA-256 once and commit `bb5e224a821527a06e4cabc801a765df925b5e36` once; exit zero |
| `cmp` of the §17 sections, `abcec98…` against `main` and against the head | exit zero both |

**M1 PASS at `7d04ff9083311658d04c11c0033bc876b2414519`.** The values equal those of M1 at `f4b35a1`.

- **Effect, under P7-GATE (a):** the Pha 7 commit is done (K6) and M1 passes at the new branch head, so the Owner's
  decision on the Pha 7 gate is in force: Pha 7 passed with M9 recorded FAIL, the true result, and its six exceptions
  (BJ, BK and LH in run one; S, T and W in run three); every other test run in the copy passed; the seventeen files of
  U-3 not run in the copy; M10, second part, PASS; M12 PASS. **Pha 7 is closed.**

## 3. Sources read

- `pha7-record-draft-01.md` whole; lines 1 to 80 of `pha7-proof-tests-copy12-draft-02.md` (its §1, the form of M1).
- The contract on `main` (the session's copy, SHA-256 `44d38a22681392da9fedbbc9ff2680ab42f6f8be8ca92c0ec4fd31d6b6223f52`):
  the lines naming M1 and no other gate, written by `grep -n` to a scratchpad file and read there (line 220, the M1 row
  of §D; line 320, the row "Git commands"; the rows OD32-16 to OD32-30, which name M1); the distinct protocol and plan
  paths, by `grep -o` on the same copy.
- Files of the earlier M1 in the scratchpad folder `m1-pha7` (the folder's names and sizes listed; `hits.txt`,
  `last17-h.txt`, `lastcommit.txt` and `s17-h.md` read); one line of `pha6-record-draft-01.md` found by `grep -n`.
- The names of the files of `step32-execution/` that start with `decision-sheet-2026-10-28-draft-` or
  `pha7-record-draft-`, with their SHA-256 computed without showing content; in the contract copy, the names of the
  sheets of 2026-10-28 (none); in sheets 05 to 12 of 2026-10-28, the decision codes, by `grep -o` to a scratchpad file.
- Not read: any file under `src/` or `tests/`, any copy file, any data, any earlier evidence file, the never-read list,
  transcripts and shell history.

## 4. Files made

- In `step32-execution/`: this record; `decision-sheet-2026-10-28-draft-13.md`, written after it.
- In the session's scratchpad: the folder `m1-pha7-08` (the six files of M1 and the three §17 sections);
  `m1_s17_check_p7_08.py`; the search outputs `m1-lines-p7-08.txt`, `m1-paths-p7-08.txt`, `m1-path-hits-p7-08.txt`,
  `m1-path-unique-p7-08.txt`, `ag2-cited-sheets-p7-08.txt`, `ag2-cited-sheets-unique-p7-08.txt`, `ag2-codes-p7-08.txt`
  and `ag2-codes-unique-p7-08.txt`.

## 5. Deviations and observations

- **P7-D10:** before M1, two `grep` commands on the session's copy of the contract ran without their expected exit
  stated first in the reply (kickoff rule 6). The first (pattern `M1`) also matched M10 to M13; its output was too long
  and was saved whole by the tool to a file of the session's tool-results folder, which sits next to the transcripts
  and was not opened, so its exit status was not seen. The second (pattern `| M1 |`) exit one, no match, since the row
  reads `| M1 protocol integrity |`. Neither command wrote or changed a file. Every later command had its exit stated
  first.
- **Observation:** to find files without guessing a path, the implementer listed, names only, `step32-execution/`
  (filtered to the sheets of 2026-10-27 in the previous turn and to the sheets and records here), the session's
  scratchpad (names with `m1`) and the earlier M1 folder.
- From the Owner's message of 20:42 +07 the session runs in manual mode (P7-AUTO (a)).

## 6. State left

The branch `step-3-2-models` at `7d04ff9083311658d04c11c0033bc876b2414519`, pushed by the Owner; `main` at
`abcec98bbce5ea4d1523b057bd7ef8c0c14de896`. Pha 7 closed. Next: AG-2, organised by the Owner (not in this session);
then Pha 8.
