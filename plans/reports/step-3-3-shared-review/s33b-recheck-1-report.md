# S33-b re-check 1 report (draft 01)

**Status:** written on 2026-11-05 (`date` before the write: 02:55:05 +07) by the review session S33-b, turn 2 (re-check
1, limited to the findings of the turn-1 report); subject evidence-19-draft-03.json (SHA-256
`4f57696186ec16fd472f6b7084a6e8b1855023d4c261fb0065a6d8648b392845`) and docs-19-draft-03.md (SHA-256
`e0c1a6b459f8050c23d106e66e5b286471e328504b0db5438b925f6a7cc977e4`); verdict: PASS WITH CONDITIONS (S33b-1 closed;
S33b-2 not closed; new finding S33b-10, MATERIAL and marked rule-4, open; M15 stays BLOCKED; section 4).

Basis: the Owner's message of 02:43 +07 (turn 2) and the brief `s33b-review-brief-draft-01.md`; the turn-1 report
`s33b-review-report-draft-01.md` (SHA-256 `9fc71284f6b992fecc35b94879c84faedaefd8c0cb3dbcf50bd339ba36600a97`). The
status line and opening paragraph of both drafts 03 still say "draft 01" (N-P9-7 (b)); not a finding. `[I]` marks an
inference of this session.

## 1. What was read

`s33b_sha_check_t2.py`: 48 files checked against the codes of the brief section 4, the Owner's addition of turn 1 and
item 4 of the turn-2 message: 48 OK, 0 different; the name `s33b-recheck1-report-draft-01.md` free before this write.
The same script then compared every `sources` entry of evidence draft 03 that names a file of the records folder or
of the repository at S-C with the SHA-256 of that file: every one equal (39 entries); the run records and the
version-7 protocol entry are named by code only and were not checked.

| File | How read |
|---|---|
| evidence-19-draft-03.json; docs-19-draft-03.md | through `s33b_diff_v02_v03.py` (every changed line printed against draft 02); evidence draft 03 lines 183 to 198 read |
| evidence-19-draft-02.json; docs-19-draft-02.md | through the diff script; read whole in turn 1 |
| m11-stage2-assessment-draft-02.md | lines 1 to 25 |
| decision-sheet-2026-11-04-draft-21.md; decision-sheet-2026-11-05-draft-01.md | read whole |
| execution-contract-step-3-3.md (`git show` copy of S-C, reused after its SHA-256 check) | line 840; the other rows cited as read in turn 1 |
| timing-gate-report-02.md; timing-stage2-report-02.md | limited scripts of turn 1, run again into new files (N-P9-15 only) |
| pha9-turn-report-07.md | SHA-256 checked; not read (the diff gives every change) |
| decision sheets 2026-11-04 drafts 17, 18, 23, 24 | read whole in turn 1; their lines used here as read then |

No file of the never-read list, of `data/`, `artifacts/` or `docs/evidence/`, no file inside a copy and no file kept by
the harness was opened.

## 2. Findings

### 2.1 The findings of turn 1

| ID | Severity, rule-4 | Status | Reason and lines |
|---|---|---|---|
| S33b-1 | MATERIAL, no | closed by draft 03 | evidence lines 304 and 305: draft 01 kept with the role "the M11 BLOCKED reading of the halted stage 2 of run step33-timing-02 (OD33-265, contract line 854)", draft 02 added with SHA-256 `5498c685…` (equal to the file) and the role "the M11 assessment: M11 PASS on run step33-timing-04 (sheet 2026-11-03 draft 20)"; docs line 160 names M11 draft 02 and the role of draft 01. Sources: contract line 854; sheet 2026-11-03 draft 20 lines 13 and 27 to 28; m11 draft 02 lines 1 to 8. |
| S33b-2 | NON-MATERIAL, yes | not closed | closed for `timings_stage_1` (`step33-timing-03`, evidence line 124), `timings_stage_2` (`step33-timing-04`, line 141), `ratios_between_models_stage_2` (line 192) and `peak_memory_largest_band` (line 197), and for docs lines 55 and 65; not closed for `stage_times` (lines 184 to 190), whose single `run_id` is wrong for two of its four keys: S33b-10. |
| S33b-3 | NON-MATERIAL, no | closed by draft 03 | evidence line 38 and docs line 29: "from copy 10 on"; evidence line 269 and docs line 40 name copies 06, 07, 09 and 10 to 16 with their rows: OD33-226 (line 815), OD33-143 (line 732), OD33-251 (line 840, A-1 "M8: same" on copy 09, as the advisory session found), OD33-256 (845), OD33-260 (849), OD33-278 (867), OD33-282 (871), each row holding "M8: same" for the copy named; sheets 2026-11-04 draft 18 (copy 15) and draft 23 (copy 16): see N-P9-16. |
| S33b-4 | NON-MATERIAL, no | closed by draft 03 | evidence lines 324, 325, 328 and 329: sheets 2026-11-04 drafts 16, 17, 22 and 23, each SHA-256 equal to its file. |
| S33b-5 | NON-MATERIAL, no | closed by draft 03 | docs line 25: "record `bc7cd44f…`". |
| S33b-6 | OBSERVATION, no | closed by draft 03, as the Owner decided | evidence line 327: sheet 2026-11-04 draft 21 (Q-P8-2 (a), its line 24); line 331: sheet 2026-11-05 draft 01 (Q-P9-1 (a), its line 24; Q-P9-8 (a), its line 27); SHA-256 equal to the files. The turn reports of N-7e and of the L-U line stay outside the sources, as decided. |
| S33b-7 | OBSERVATION, no | recorded (no change needed) | - |
| S33b-8 | OBSERVATION, no | closed by draft 03 | evidence line 281 and docs lines 137 and 138: one wording; OD33-47 (contract line 636: T, W, LH pass on copy 04, only BJ, BK and S fail) and OD33-224 (line 813: M5 PASS for F-1, runs 0 to 5 on copy 08) cited, each holding the statement made. |
| S33b-9 | OBSERVATION, no | recorded (no change needed) | - |

### 2.2 The points left open by the Pha 9 session

| Point | Answer | Basis |
|---|---|---|
| N-P9-15 | One `run_id` for the whole `stage_times` block is not correct. `stage_1` ("16 to below 32 minutes"): line 226 of `timing-stage2-report-02.md`, whose header names run `step33-timing-04`, but the time is that of the stage-1 manifest `fce5df6f…`, run `step33-timing-03` (`run_report.py` lines 291 and 302). `stage_2` ("64 minutes to below two hours"): line 227 of the same report, run `step33-timing-04`. `stage_2_against_stage_1` ("4"): line 228, run `step33-timing-04` against run `step33-timing-03`. `stage_2_projection_at_the_gate`: lines 107 and 108 of `timing-gate-report-02.md`, run `step33-timing-03`. Proposed form in section 2.3, S33b-10. | the outputs of the limited scripts of turn 2 (both reports SHA-256 equal; no line held); `run_report.py` lines 289 to 304 and 259 to 282 at S-C |
| N-P9-16 | Correct and not misleading. Sheet 2026-11-04 draft 18 line 26 holds the Owner's Pha 7 gate line "M8 same trên bản sao 15-d9000a918d8a"; sheet draft 23 lines 22 and 23 hold the S-U line "M8: same" and "bản sao 16-d9000a918d8a do S-U tạo". The two citations are of different kinds (a gate line for copy 15, a printed line for copy 16); the printed L-U line is in sheet draft 17 line 22 (without the copy name) and the gate line for copy 16 in sheet draft 24 line 26. Optional, for symmetry: cite "sheets 2026-11-04 drafts 17 and 18 (copy 15), 23 and 24 (copy 16)". | sheet lines as named, read in turn 1 |

### 2.3 New findings caused by draft 03

| ID | Severity | rule-4 | Where | Finding | Evidence | Proposed remedy |
|---|---|---|---|---|---|---|
| S33b-10 | MATERIAL | yes | evidence draft 03 lines 184 to 190 (`stage_times`) | The block carries `"run_id": "step33-timing-04"` for all four keys. Two of them are measurements of run `step33-timing-03`: the stage-1 time and the stage-2 projection at the gate; the ratio compares the two runs. Evidence 19 thus attributes two published measurements to the wrong run, while `timings_stage_1` (line 124) names `step33-timing-03` for the same stage. | section 2.2, N-P9-15 | Per key: `"stage_1": {"run_id": "step33-timing-03", "band": "16 to below 32 minutes", "report": "timing-stage2-report-02.md"}`; `"stage_2": {"run_id": "step33-timing-04", "band": "64 minutes to below two hours", "report": "timing-stage2-report-02.md"}`; `"stage_2_against_stage_1": {"run_ids": ["step33-timing-04", "step33-timing-03"], "ratio": "4", "report": "timing-stage2-report-02.md"}`; `"stage_2_projection_at_the_gate": {"run_id": "step33-timing-03", "band": "64 minutes to below two hours", "assumption": "each of folds 1 to 4 takes as long as fold 0, for the U job and the pilot job of each model", "report": "timing-gate-report-02.md"}`; the block-level `run_id` removed. docs-19 lines 84 to 89 need no change (the rows name stage 1, stage 2 and the projection; lines 55 and 65 name the runs). |
| S33b-11 | OBSERVATION | no | docs draft 03 lines 29, 40, 138 and 160 | These four changed lines run past the 120-character wrap of the rest of the file; rendering is unaffected. | the diff output | Optional: rewrap at the docs commit. |

## 3. Checks (b) to (d)

- **(b) Draft 03 against draft 02.** `s33b_diff_v02_v03.py` (difflib): evidence 9 lines removed, 18 added (lines 38,
  124, 140 to 141, 182, 185, 192, 197, 269, 281, 304 to 305, 324 to 325, 327 to 329, 331 of draft 03); docs 8 removed,
  8 added (lines 25, 29, 40, 55, 65, 137 to 138, 160). Each changed line belongs to S33b-1 (304, 305; docs 160),
  S33b-2 (124, 140, 141, 182, 185, 192, 197; docs 55, 65), S33b-3 (38, 269; docs 29, 40), S33b-4 (324, 325, 328, 329),
  S33b-5 (docs 25), S33b-6 (327, 331) or S33b-8 (281; docs 137, 138); no other change. Both evidence drafts are valid
  JSON. Result: as the Owner decided.
- **(c) Each remedy against its finding and the sources.** Section 2.1: every new SHA-256 equals its file (the SHA
  script); every contract line cited in the changed lines holds the row named (lines 636, 732, 813, 815, 840, 845,
  849, 854, 867, 871, read in turns 1 and 2). Result: S33b-1, S33b-3 to S33b-6 and S33b-8 closed; S33b-2 not closed.
- **(d) N-P9-15 and N-P9-16.** Section 2.2. Result: N-P9-15 gives S33b-10; N-P9-16 needs no change.

## 4. Verdict

PASS WITH CONDITIONS. Draft 03 closes S33b-1 (MATERIAL) and every other finding of turn 1 except S33b-2, whose remedy
is wrong in the `stage_times` block. Open: S33b-2 (NON-MATERIAL, rule-4) and S33b-10 (MATERIAL, rule-4), both remedied
by the one change of section 2.3; both closed only by the Owner (OD-P3-107 item (4)); M15 stays BLOCKED while either is
open. S33b-11 is an observation. No finding falls under OD-P3-107 item (3) `[I: the text of that item was not read;
none of the findings concerns data access or leakage]`.

## 5. Commands run

| # | Command (purpose) | Expected exit | Exit got |
|---|---|---|---|
| 1 | bare `wc -l` of the PHASE 3 plan and the protocol: 663, 1622, `2285 total`, no Σ line | 0 | 0, as expected |
| 2 | `date` (02:51:15); `git rev-parse --abbrev-ref HEAD`; `git rev-parse HEAD`; `git ls-remote origin refs/heads/main`; `git log -5`; `git status --porcelain` on the plan, protocol, contract, STEP plan, `src`, `tests`; `ls` of the session folder: `main`, HEAD = origin main = S-C, status empty | 0 | 0, as expected |
| 3 | `python3 -I s33b_sha_check_t2.py`, then `s33b_diff_v02_v03.py`, then the limited scripts of gate report 02 and stage-2 report 02, each into a `s33b-out-t2-` file | 0 | 0; 48 of 48 equal, name free |
| 4 | `date` before this write | 0 | 0 |

M1: the protocol copy of S-C equal to `8532e880…` (SHA script), the value of the last row of plan §17 (line 653), as in
turn 1. No run, test, block, commit, push, backup, `cp` or `rm`; no existing file changed; no contact with the Pha 9
session.

## 6. Open questions for the Owner

1. S33b-10: accept it as MATERIAL with rule-4 and the per-key remedy of section 2.3, or decide another severity?
2. After the remedy in a draft 04 of evidence 19, is the change checked by re-check 2 of S33-b (the last ordinary
   round, OD-P3-135) or by the advisory session?
3. N-P9-16: keep the citations as they are, or cite both sheets for copies 15 and 16?
