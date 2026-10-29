# STEP 3.2 — Pha 7 record (draft 04: turn 2 continued, after the review S32-p)

**Status:** written by the implementer on 2026-10-28 at 19:28 +07 (`date` before the write: 19:28:05), in the session
"STEP 3.2 Pha 7 — Full suite and evidence", under the Owner's message headed "Owner, 19:17 NGÀY 28/10/2026" (part A,
the decisions on the review S32-p; part B, P7-M10 (b); part C, P7-D9). Drafts 01 to 03 are kept as written (draft 03,
`pha7-record-draft-03.md`, SHA-256 `5ba817cfedcea9df2c9b012335d7a114f1f1c2b99ea02cb2360ac278376ccdbc`). No test, no
driver and no `access_scan` was run; the new tree check was tried once on copy 12, as ordered; nothing was written in
the repository. This record decides nothing.

## 1. The report of S32-p

`s32p-review-report-draft-01.md` (SHA-256 `54656424c2938931fc88450aeb02ca2bb8cda0f75081e396b1e188483b35bffb`, the
Owner's value, checked first) read in full: PASS WITH CONDITIONS; five NON-MATERIAL findings S32p-1 to S32p-5, five
OBSERVATIONS S32p-6 to S32p-10; no MATERIAL and no rule-4 finding.

## 2. The new tree check (S32p-1)

`pha7_copy_tree_check_r2.py` (SHA-256 `080bd40e8a7e1600aefc56e5e985acc46277cba9284609f0eeba6243a725355b`), a new file;
`pha7_copy_tree_check.py` is kept as written. Changes: `os.walk` with an `onerror` that raises, so every listing error,
a missing tree included, reaches the fixed line and exit two; the archive opened with `mode="r:"`; a count of the
entries that are neither a regular file, a directory nor a symlink. Tried once on copy 12 at about 19:20 +07, from the
drafts folder, standard error to the session's scratchpad: `tree: files 59, directories 9, symlinks 0, other 0`,
`tree names: as the archive`, exit zero, standard error empty.

## 3. P7-R draft 02

`pha7-proof-tests-copy12-draft-02.md` (SHA-256 `e64cdd95da680d9a0d484714ff50647339661c92086a80ddaf144d4b323f35f5`),
built from draft 01 by a scratchpad script of exact replacements, each checked to occur the expected number of times,
written as a new file; draft 01 is kept as written. The diff `pha7-proof-tests-copy12-draft-02-from-draft-01.diff`
(SHA-256 `0a015d1f4c776e58171d4d8a531070e788e5a9d5d0af39e5870bea67d6eaa9c5`) holds every change. Each change and its
finding:

| Part of P7-R | Change | Finding |
|---|---|---|
| title and status | draft 02; the review report, the order of 19:17 +07, draft 01 kept; the acceptance line names the SHA-256 of the proof and of the scripts its blocks run | S32p-2; OD-P3-107 item (7) |
| §1, the row `tree/` | the trial of the new tree check | S32p-1 |
| §2 | the form of the U-3 record in M9: one line per file, `<file> \| not run in the copy \| <kind of need>`, through the inner mask | S32p-10 |
| §4, new bullet | the never-read files that the hygiene test opens as text in the test process, and how their text stays contained; the Owner's acceptance | S32p-5 |
| §4, the writes bullet | when pytest clears the base folder | S32p-7 (e) |
| §4, the writes bullet | "no other entry" in the tree | S32p-7 (g) |
| §4, the outside bullet | the new tree check named | S32p-1 |
| §4, the change paragraph | the new tree check: `onerror`, `mode="r:"`, the count of other entries | S32p-1; S32p-7 (f), (g) |
| §4, new bullet | the script pins of every block | S32p-2 |
| §6 | the number of test functions per file from the inventory | S32p-9 |
| §7, the four blocks | the script pins first; the new tree check | S32p-2; S32p-1 |
| §7, the note after the blocks | the rule for the result files shown; the diagnostic lines from the earlier records | S32p-6 |
| §8, the tool lines | `script pins: as accepted`; `other 0` | S32p-2; S32p-7 (g) |
| §8, the cause lines | four of the six failures; BJ and BK under OD32-19; a cause-line difference the one departure that does not stop | S32p-7 (c); S32p-3 |
| §8, the RF cause line | `minus fifteen` as recorded, the earlier predicted band named | S32p-7 (d) |
| §8, the risk of the joint run 1 | the two concrete effects | S32p-8 |
| §8, the hygiene risk | what the full view shows and does not; the Owner's acceptance of the risk | S32p-7 (a); the third open question |
| §8, the run 4 risk | both OpenMP runtimes; "pytest exit: other" in any of runs 2 to 4 a stop | S32p-7 (b) |
| §8, new risk | row LH may pass by chance; a stop under P7-1 (a); the earlier failure kept | S32p-4 |
| §9, "As predicted" | the pins and the mask lines included | S32p-2; S32p-3 |
| §9, the departures | every departure from "As predicted" and from the pin, tool and tree lines stops before the next run, a cause-line difference excepted; the cases listed | S32p-3 |
| §9, the OD32-12 bullet | a mask tool exit two stops | S32p-3; the first open question |
| §9, the tree bullet | `other 0`; the pins | S32p-7 (g); S32p-2 |
| §10 | the hygiene test's text read of the never-read files, contained | S32p-5 |

No other change.

## 4. The fifteen new files read under OD32-14 (part B)

For each: `git log -1 --format=%H --`, `shasum -a 256` and `git diff --quiet HEAD --` in the working tree, under
`/bin/bash`, each exit zero; the SHA-256 equal to the value recorded for its last commit:

| File | Last commit | SHA-256 | Recorded in |
|---|---|---|---|
| `src/models/pipeline_common.py` | `1cc56c55…` | `436eb40f9ec7fa6c8e8af449bdbcd825b586fd31a19d3e36d8152c5a2ab4f35f` | `pha1-record-draft-06.md`, line 14 |
| `src/models/pipeline_onehot.py` | `1cc56c55…` | `a4baeeb7884ed7b963a4f98a4612d0e610c7b01d9de0d9174b984e2daa1b8ee2` | `pha1-record-draft-06.md`, line 15 |
| `src/models/pipeline_woe.py` | `ef770fba…` | `a525d978f1c39d9837449dc9a92012bf54874cfb9d5500be8d85f48a080cfe5e` | `pha2-record-draft-02.md` §4 |
| `src/models/fold_procedure.py` | `1dd8c139…` | `c261711dbb9f41425d048edff4c4f7a2164ad85dd98405194ae78500472e8317` | `commit-set-step-11-code-fix-draft-01.md`, line 21 |
| `src/models/runner.py` | `5c4db9df…` | `f9b85ad26a683fdb9537bc092a8e7ade81deb7f27e6fdf347f657c2a9737954b` | P4-R3 §3 |
| `src/models/scorer.py` | `011030de…` | `105544d5a95a1cf206a0f329b11042fc892935dbc537db4e6c8b21c3d7302274` | `commit-set-pha4-draft-01.md`, K2 |
| `src/models/artifacts.py` | `011030de…` | `7428dd2409d9ba86e92d751d18dda936eaec824349ad110b210f6885b0cb291e` | `commit-set-pha4-draft-01.md`, K2 |
| the eight new test files | as `pha7-record-draft-01.md` §3 | as there | as there (turn 1) |

Read: every line, by a scratchpad script that printed only, per file, the count of the lines that hold either of the
two words of the Owner's question, as a letter code, and wrote the line numbers of those lines to the scratchpad; then
lines 790 to 829 of `tests/test_models_runner.py`, to read the one line found in its test. Counts: `none` for fourteen
files, `A` for `tests/test_models_runner.py`. P7-M10 draft 03 gives the table and the prediction.

## 5. The new driver and P7-M10 draft 03 (part B)

| File | SHA-256 | Note |
|---|---|---|
| `pha7_m10_access_scan_r2.py` | `d77c4a5e84ea2771660ac2ff429094e58c8e9d312dff748fcb5564fa7e9817e2` | the driver of draft 02 with the check that the split module comes from the copy's tree; `compile()` exit zero; never run |
| `pha7-proof-m10-access-scan-draft-03.md` | `950434dd95594bdd5365a640f1a1d32a883fe4b13f158dd49f288e04591db8b5` | built from draft 02 by exact replacements and one appended section; draft 02 kept |
| `pha7-proof-m10-access-scan-draft-03-from-draft-02.diff` | `12b22afcf7be3245e1e226b7c5cc261525981e9b4b089d39d03cc2896f0238d6` | every change |

## 6. Deviations and observations

- P7-D9 recorded by the Owner as a deviation with no effect; the words "nothing else differs" of the status of sheet
  draft 08 read as "draft 07 has no other fault" (part C).
- Observation: the message before command 78 named a `wc -l` on the review report that did not run; only the
  `shasum` ran, as stated, and the report's line count came from the read.
- No other deviation. Every command that measures an exit status ran under `/bin/bash`, with its status stated first,
  no pipe character, and the status stated; git only in the forms `git log -1 --format=%H -- <exact file>` and `git
  diff --quiet HEAD -- <exact file>`.

## 7. Files made (all new, in `step32-execution/`)

| File | SHA-256 |
|---|---|
| `pha7_copy_tree_check_r2.py` | `080bd40e8a7e1600aefc56e5e985acc46277cba9284609f0eeba6243a725355b` |
| `pha7-proof-tests-copy12-draft-02.md` | `e64cdd95da680d9a0d484714ff50647339661c92086a80ddaf144d4b323f35f5` |
| `pha7-proof-tests-copy12-draft-02-from-draft-01.diff` | `0a015d1f4c776e58171d4d8a531070e788e5a9d5d0af39e5870bea67d6eaa9c5` |
| `pha7_m10_access_scan_r2.py` | `d77c4a5e84ea2771660ac2ff429094e58c8e9d312dff748fcb5564fa7e9817e2` |
| `pha7-proof-m10-access-scan-draft-03.md` | `950434dd95594bdd5365a640f1a1d32a883fe4b13f158dd49f288e04591db8b5` |
| `pha7-proof-m10-access-scan-draft-03-from-draft-02.diff` | `12b22afcf7be3245e1e226b7c5cc261525981e9b4b089d39d03cc2896f0238d6` |
| this record | — |
| `decision-sheet-2026-10-28-draft-09.md` | — (written after this record) |

## 8. Scan (P6-N1 (b)) and backup (B-1)

Recorded in the turn's report and in the next draft of the day's sheet; the review report is backed up with the files
of this part.

## 9. State left

- Repository unchanged: branch at `f4b35a1abe6ffcba513131cd07ab554a74cd0341`, `main` at `abcec98…`. Copy 12 unchanged
  (the tree check reads names only).
- Waiting: the advisory session's reading of the two diffs; the Owner's acceptance lines, one for P7-R draft 02 with
  the SHA-256 of `test_results_table_r7.py`, `mask_numeric_r7.py` and `pha7_copy_tree_check_r2.py`, one for P7-M10
  draft 03 with the SHA-256 of `pha7_m10_access_scan_r2.py`, `mask_numeric_r7.py` and `pha7_copy_tree_check_r2.py`.
  No test, driver or `access_scan` runs before them.
