# STEP 3.2 — Pha 9 record (draft 01: M1 at the merge commit, copy 13, the comparison part of M13, the proof for its run)

**Status:** written by the implementer on 2026-10-29 at 02:25 +07 (`date` before the write: 02:25:25), in the session
"Step 3.2 pha 9", under the Owner's messages headed "Owner, 02:03 NGÀY 29/10/2026" (Pha 9, turn 1: M1, copy 13, the
comparison part of M13 and the proof for its run, then a stop for the Owner's acceptance) and "Owner, 02:15 NGÀY
29/10/2026" (the answers P9-Q1 to P9-Q6 to the stop under TS-2 of 02:12 +07). No test ran; nothing was staged,
committed, pushed or switched in the repository. This record decides nothing.

## 1. Checks before M1 (turn of 02:03 +07)

- **`rtk` hook (kickoff rule 1), a command of its own, not wrapped:** `wc -l` on the contract and the STEP 3.2 plan in
  the working tree, on `main`, both tracked and unchanged: `611`, `105`, `716 total`, no `Σ`; exit zero.
- **SHA-256 of the twelve base files** of the kickoff, the four repository files by `git show main:<exact file>` to the
  session's temporary folder (four exits zero), all twelve checked with `shasum -a 256 -c` against the values of the
  kickoff: twelve `OK`, exit zero.

| File | SHA-256 |
|---|---|
| `execution-contract-step-3-2.md` (on `main`) | `745624059a22c72e3dc0e4efc4a08d07b654504da4dc7cbb486e2701db7ce4f1` |
| `execution-plan-step-3-2.md` (on `main`) | `3457acd575f595cf41cee79aa38a6d1fa2dc588de9e0c9f4f9b055838adfa6bc` |
| `protocol-phase-3.md` (on `main`) | `7ae0707f895f39dee4e4ec8e5c3b92bafac28c6c583750fa7875205f65490fb3` |
| `execution-plan-phase-3.md` (on `main`) | `6129aaa83342671766876ceb6ac93f5d0e2b8568fd41621b8bd0345efa77aade` |
| `ag3-record-draft-03.md` | `e3c0bf082e2966ab17e219fa8ba251bc5806d599e97a3128fd1c46dd3022c4ad` |
| `decision-sheet-2026-10-29-draft-06.md` | `9aa76129ca4ad67f7e89dd323c141e07fd4f277154a7a94e4c1537e44e77a0e8` |
| `pha7-proof-tests-copy12-draft-02.md` | `e64cdd95da680d9a0d484714ff50647339661c92086a80ddaf144d4b323f35f5` |
| `pha7-record-draft-05.md` | `a220dff5127ea201ca89febf149feaa1eb3070350818529ce8b88ee23b39d7c9` |
| `pha7-record-draft-08.md` | `abeaa8952639c51564bf7f648c78e8bdfa3401be6c8b4f331a66abe7a87ac25f` |
| `pha7_copy_tree_check_r2.py` | `080bd40e8a7e1600aefc56e5e985acc46277cba9284609f0eeba6243a725355b` |
| `pha7-name-list-12-f4b35a1abe6f.txt` | `d3abff80f10061b0da7fee618b4472900f470354c7e9e8a032b0b47a3e629d08` |
| `p6n1_scan_p7.py` (temporary folder of the Pha 7 session) | `3dd3c033b9a73393628fc80ee0d185d0190c842254e30eb001ad3290b69a024f` |

- **Stop under TS-2 (02:12 +07):** a `grep -n -o -E` on the session's copy of the contract, to find `N-P2-2`, expected
  exit "0 or 1", ended with exit two and `grep: maximum repetition exceeds 255`: the pattern held `{0,400}`, beyond
  the limit of the macOS `grep`. Its output file `contract-np22.txt` in the session's temporary folder was created by
  the redirection; it was not opened and is kept (the Owner, 02:15 +07). The implementer stopped and reported before
  any rerun or change.
- **The Owner's answers of 02:15 +07:** the stop correct; P9-Q1 (b), no rerun of the search: N-P2-2 (a) is item (5)
  of row OD32-29, read in the session's copy of the contract; P9-Q2 (a), M1 first, in the form stated; P9-Q3 (b), the
  name list of copy 13 recorded and checked against that of copy 12 under N-P2-2 (a), with a kept copy
  `pha9-name-list-13-9a263c27e0aa.txt`; P9-Q4 (a), copy 13 and the comparison part of M13 as stated, a stop on
  `different` or `trouble`; P9-Q5 (a), B-1 as at AG-3, the target folder `drafts/step32-execution/`; P9-Q6 (a), P9-D1
  and P9-D2 process deviations with no effect (§8).

## 2. M1 at the merge commit `9a263c27e0aa79809552fef2d2907a3f4141dbd8` (turn of 02:15 +07)

Contract §D, M1, in the form run at AG-3 (`ag3-record-draft-03.md` §6), as one block under `/bin/bash`, each exit
status measured on its own and stated before the block, no pipe character, git only in the forms of §F; the outputs in
the folder `m1-pha9` of the session's temporary folder; the §17 check by `m1_s17_check_p9.py` (SHA-256
`214298bb84ad394d1dce6a53c72d6d58d6ee8a17e61d541ac9650574786a74ce`):

| Check | Output | Status |
|---|---|---|
| `git rev-parse HEAD`; `git rev-parse --abbrev-ref HEAD` | `9a263c27e0aa79809552fef2d2907a3f4141dbd8`; `main`; exit 0, 0 | as expected |
| `git show <ref>:<protocol>` for `main`, the branch head `6b722550fe2c06c54ab0a8dc252d868db9884949` and `HEAD`, each written to a file and hashed | `7ae0707f895f39dee4e4ec8e5c3b92bafac28c6c583750fa7875205f65490fb3` at all three; exit 0 for every command | as expected |
| the same for the PHASE 3 plan | `6129aaa83342671766876ceb6ac93f5d0e2b8568fd41621b8bd0345efa77aade` at all three; exit 0 for every command | as expected |
| `git diff --quiet HEAD --` on the protocol; on the plan | exit 0; exit 0 | as expected |
| §17 of the three plan copies (one heading `## 17` in each), the copies of the branch head and of `main` each compared with `HEAD` by `cmp` | one heading in each; exit 0; exit 0 | as expected: identical |
| the last row of §17 at `HEAD` | the protocol SHA-256 once and the version 6 commit `bb5e224a821527a06e4cabc801a765df925b5e36` once; no other row holds the protocol SHA-256; script exit 0 | as expected |

**M1 PASS at `9a263c27e0aa79809552fef2d2907a3f4141dbd8` on `main`.**

## 3. Copy 13 and its name list (N-P2-2 (a))

One block under `/bin/bash`, each exit stated before it, no pipe character; it stopped before the extraction on a name
list other than that of copy 12. `C` = `/Users/tranhien/credit09-test-copies/13-9a263c27e0aa`.

| Step | Output | Exit |
|---|---|---|
| `mkdir $C` | — | 0 |
| from the repository root: `git archive --format=tar -o $C/archive.tar 9a263c27e0aa79809552fef2d2907a3f4141dbd8 src tests` | — | 0 |
| `tar -tf $C/archive.tar > $C/name-list.txt` | — | 0 |
| `cmp -s` of the name list with `pha7-name-list-12-f4b35a1abe6f.txt` | `name list: same as copy 12` | 0 |
| `shasum -a 256` of the archive and the name list | `62a507e19c63b7f41f282adb5d23a0610d59051522b4a9845b38a73f0b927073`; `d3abff80f10061b0da7fee618b4472900f470354c7e9e8a032b0b47a3e629d08` | 0 |
| `test ! -e`, `cp -n` and `cmp` of the kept copy `step32-execution/pha9-name-list-13-9a263c27e0aa.txt` | — | 0, 0, 0 |
| `cp -n` of `pytest-step32-empty.ini` from copy 12; `shasum -a 256 -c` on `8250d20f42b419af40706490ead78aabab9feba93eab09a3f626e3de5256e1f4` | `OK` | 0, 0 |
| `mkdir $C/tree`; `tar -xf $C/archive.tar -C $C/tree` | — | 0, 0 |
| pin of `pha7_copy_tree_check_r2.py` (`shasum -a 256 -c`) | `script pins: as accepted` | 0 |
| `pha7_copy_tree_check_r2.py $C`, standard error to `tree-check-stderr-copy13.txt` in the session's temporary folder | `tree: files 59, directories 9, symlinks 0, other 0`; `tree names: as the archive`; `tree check stderr: empty` | 0 |

Under N-P2-2 (a): the name list equals that of copy 12, so no name was added or is missing, no path lies outside
`src/` and `tests/`, and no `conftest` is listed; the tree check finds no symlink and no other entry. No stop. The
archive differs from that of copy 12, as expected: its header carries the commit. No git, `cat`, `grep` or `awk`
command ran in the copy; `git archive` ran from the repository root and wrote only `$C/archive.tar`.

## 4. M13, comparison part

One block under `/bin/bash`, expected exits stated first (zero and zero): `diff -rq` of `tree/src` and of
`tree/tests` of copy 12 (`/Users/tranhien/credit09-test-copies/12-f4b35a1abe6f`) and copy 13, each output to the null
device and each exit turned into a word. Output: `src: same`, `tests: same`. No hash list was kept (S32a-19, design
R-B). The files of `src/` and `tests/` in the copy of the merge commit are the same as those of the branch-head copy
of M9.

## 5. The proof for the run of M13

- `pha9-proof-tests-copy13-draft-01.md`, 497 lines, SHA-256
  `d4f66c1cbf8b3ed0deea60f491a0f0419f0ea6e630291fc153826124f4da1e93`, made from P7-R draft 02 by
  `make_pha9_proof.py` (the session's temporary folder, SHA-256
  `015133bfb94ac1ed3483ca0426dfcb4762429123c1a0d68c2fd519169625b175`), which checked the SHA-256 of the template
  first, replaced fixed line ranges and fixed strings with a count check on each, and wrote the file only if every
  check held (exit zero, `proof written`).
- Its diff from P7-R draft 02: `pha9-proof-tests-copy13-draft-01-from-pha7-proof-tests-copy12-draft-02.diff`, 243
  lines, SHA-256 `58a91ee94ede9b398dedf716a6a2f46bc7d29619965cd903de969df238040c1c`, made with `diff -u --label
  pha7-proof-tests-copy12-draft-02.md --label pha9-proof-tests-copy13-draft-01.md` (exit one, the files differ).
- What changed: the title; the status line; the paragraph on the commit and version; in §1 the M1 bullet, the merge
  commit bullet (in place of the second branch-head check), the copy bullet, the rows of the copy table and the
  paragraph on the comparison part of M13 (in place of the paragraph on the scripts of copy 12); the heading of the
  form of the U-3 record; the sentences of §3 on where the views ran and why they are not made again; the sentence of
  §3 on the new test files; the four `C=` lines of §7 and two sentences after them; one sentence at the head of §8;
  the map to M13; two sentences of the known risks that no longer held for this run; "the M13 reading" in §9.
- Kept as in P7-R draft 02: every command, the script pins and their SHA-256 (S32p-2), the node-ID sets, the
  predictions of §8 (exactly the six known failing tests fail, every other test run in the copy passes, the seventeen
  files of U-3 not run), the stops of §9 (S32p-3) and the hygiene test.
- The scripts that its blocks run, their SHA-256 checked at 02:24 +07 with `shasum -a 256 -c` (three `OK`):
  `test_results_table_r7.py` `9a7b7361bbcea2577b46846d920f5b0b4bedd21eaa1735a936dedc3928aa6eeb`, `mask_numeric_r7.py`
  `7999162b73f501d2f46ca97479fd8ab3706a40486628b4cc6f5abee7f619ef6b`, `pha7_copy_tree_check_r2.py`
  `080bd40e8a7e1600aefc56e5e985acc46277cba9284609f0eeba6243a725355b`.
- Not run. The runs wait for the Owner's acceptance line naming the SHA-256 of the proof and of these three scripts.

## 6. Sources read

- The session's copy of the contract on `main` (SHA-256 above): lines 1 to 154; §C, §D, §E, §F; §Q, §R, §R.1, §S; the
  rows OD32-29 (item (5) at the Owner's word), OD32-36 and OD32-40 to OD32-45; its headings and the labels of its
  `OD32-n` rows, by `grep -n` to files of the temporary folder.
- The session's copy of the STEP 3.2 plan, whole (the Pha 9 row of §3).
- In `step32-execution/`: `pha7-record-draft-08.md`, `pha7-proof-tests-copy12-draft-02.md`, `ag3-record-draft-03.md`,
  `decision-sheet-2026-10-29-draft-06.md` and `pha7-record-draft-05.md`, each whole; the diff of §5, whole.
- The source of `p6n1_scan_p7.py`, to run it; the rule file it reads was not opened.
- The session memory note on the backup procedure (not an authoritative source; the target folder confirmed by the
  Owner, P9-Q5 (a)).
- Not read: any file under `src/` or `tests/`, any file in a copy, any data, any earlier evidence file, the files of the
  never-read list, the sheets of 2026-10-27 drafts 35 and 36, transcripts and shell history.

## 7. Files made

- In `step32-execution/`, all new: `pha9-name-list-13-9a263c27e0aa.txt`, `pha9-proof-tests-copy13-draft-01.md`, its
  diff, this record and `decision-sheet-2026-10-29-draft-07.md`, written after it.
- In the copy root: the folder `13-9a263c27e0aa` with `archive.tar`, `name-list.txt`, `pytest-step32-empty.ini` and
  `tree/`.
- In the session's temporary folder: `p9-inputs/` (the four `git show main:` copies, the list of expected SHA-256
  values, the heading and row-label lists, the unopened `contract-np22.txt`), `m1-pha9/` (the six `git show` copies and
  the three §17 sections), `m1_s17_check_p9.py`, `make_pha9_proof.py` and `tree-check-stderr-copy13.txt`.

## 8. Deviations and observations

- **P9-D1** (the Owner, 02:15 +07: a process deviation with no effect): before M1 the implementer read more than M1
  needs: `pha7-record-draft-08.md` with the Read tool before the `rtk` check, to learn which two files that check uses;
  after the SHA-256 check, the proof P7-R, the AG-3 record, the sheet draft 06, the STEP 3.2 plan and the memory note;
  and the search for `N-P2-2`, a step of item (2), ran before M1.
- **P9-D2** (the Owner, 02:15 +07: a process deviation with no effect): the search of §1 with exit two.
- **P9-O1:** the `rtk` check ran on the two files in the working tree, since the session had no copies yet; both are
  tracked and unchanged.
- **P9-O2:** the `rtk` check ran as a plain command, not wrapped in `/bin/bash`, since §E asks for the form in which the
  hook was seen to rewrite it.
- **P9-O3:** the merge commit bullet of the proof cites "(B12, B13)" of the sheet draft 06, A.2: B12 records the two
  parents; B13 records `src` and `tests` equal between `HEAD^2` and `HEAD`, not the position of the branch, which the
  advisory check of A.2 records. Not corrected, since drafts are only added, never overwritten; a draft 02 is the
  Owner's call.
- **P9-O4:** the tar headers of copy 13 were not read by a separate script, as those of copy 12 were; under P9-Q3 (b)
  the tree check covers symlinks and other entries. A hard-link member would extract as a regular file, which the tree
  check does not tell apart `[I]`; the name list equals that of copy 12, whose headers held none.
- **P9-O5:** the row AG-4 of §C asks "every gate M1 to M13 PASS at its point"; M9 is recorded FAIL, with the six
  exceptions, under the Owner's decision on the Pha 7 gate, and the proof predicts the same FAIL for M13. How AG-4
  reads these is the Owner's decision; AG-4 is not part of this turn.
- **P9-O6:** at the start of the turn of 02:15 +07, M1 ran first, as P9-Q2 (a) orders; the `rtk` check was not run
  again in that turn (it ran at 02:0x +07 in the turn of 02:03 +07).

## 9. State left

- Repository: `main` at `9a263c27e0aa79809552fef2d2907a3f4141dbd8`, the working tree on `main`; the branch
  `step-3-2-models` at `6b722550fe2c06c54ab0a8dc252d868db9884949`; nothing changed by the implementer.
- Copy 13 made and checked; the comparison part of M13 `same`; the proof written, not run. Next: the Owner's decision
  on the acceptance of the proof; then the four runs of M13, after the acceptance line only.
