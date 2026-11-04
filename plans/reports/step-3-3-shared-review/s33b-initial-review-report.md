# S33-b review report (draft 01)

**Status:** written on 2026-11-05 (`date` before the write: 01:57:59 +07) by the review session S33-b; subject
evidence-19-draft-02.json (SHA-256 `c84c92e889fe5ccf57231aa490c59f083d10aa8653c71db66c8ae024e3b06f7d`) and
docs-19-draft-02.md (SHA-256 `ba622a6b2ed189f979d43eee0e61b67a465652021096d56ff0184da50fa1fc64`); verdict: PASS WITH
CONDITIONS (M15 stays BLOCKED until the Owner closes S33b-1, MATERIAL, and S33b-2, marked rule-4; section 4).

Brief: `s33b-review-brief-draft-01.md` (SHA-256 `437c306adc33e092694a275c71bc47714b3517acaaa9d6726b8681cad5a9a445`),
with the Owner's addition of 01:27 +07 (four sheets of 2026-11-04, drafts 16, 17, 22 and 23, added to its section 4 and
section 11). Review commit S-C `d9000a918d8ab09ae8a06e2fd1ee5eb7d9f5c885`. The status line and opening paragraph of
both subject drafts still say "draft 01"; the Owner kept them so (N-P9-7 (b)); not a finding. The absence of U metrics
is the Owner's decision Q-P9-1 (a); not a finding. `[I]` marks an inference of this session.

## 1. What was read

SHA-256 check: `s33b_sha_check.py` compared 41 files with the codes of the brief section 4 and the Owner's addition:
41 OK, 0 different. `timing-stage2-report-01.md` by `shasum` only: equal to
`eb1133c66bece93443de629b7fcd651bacdad5d8318e96f58d553dcd541f46af`.

| File | SHA-256 checked | How read |
|---|---|---|
| execution-contract-step-3-3.md (S-C) | equal | `git show` copy; lines 1 to 30, 215 to 314, 340 to 529, 602, 636, 727, 732 to 734, 745, 813 to 815, 843 to 872, 945 to 951; other lines only as printed by the cross-reference script |
| execution-plan-phase-3.md (S-C) | equal | `git show` copy; lines 630 to 663; others only as printed by the cross-reference script |
| protocol-phase-3.md (S-C, version 8) | equal | `git show` copy; lines 867 to 956, 1150 to 1186, 1246 to 1257, 1341 to 1375; headings by the locate script |
| execution-plan-step-3-3.md (S-C) | equal | not read; searched only by the cross-reference script for the subjects' codes |
| src/models/scorer.py (S-C) | equal | `git show` copy; lines 1 to 75 and 380 to 537; definitions by the locate script; lines 76 to 379 not read |
| src/models/run_report.py (S-C) | equal | `git show` copy; read whole |
| evidence-19-draft-02.json; docs-19-draft-02.md | equal | read whole |
| m11-stage2-assessment-draft-01.md; m12-slot-s1-assessment-draft-01.md; m13-u-scoring-assessment-draft-01.md; m14-scorer-dec060-assessment-draft-01.md | equal | read whole |
| m10-stage1-assessment-draft-02.md | equal | not read whole; searched by the cross-reference script |
| ptr-timing-run-proof-draft-10.md | equal | lines 846 to 885 (section 10); searched by the cross-reference script |
| pus-u-scoring-run-proof-draft-01.md; pus-u-scoring-run-proof-draft-02.md | equal | not read whole; searched by the cross-reference script |
| accepted-case-list-01.json | equal | read whole |
| decision sheets 2026-11-03 draft 20; 2026-11-04 drafts 14, 16, 17, 18, 22, 23, 24; 2026-11-05 draft 04 | equal | read whole |
| decision sheets 2026-11-01 draft 03; 2026-11-02 draft 01; 2026-11-03 drafts 01, 10, 14, 15, 18, 19; 2026-11-04 draft 06 | equal | not read whole; searched by the cross-reference script; their content checked through the contract rows that quote them |
| timing-gate-report-01.md | equal | limited script, restricted mode: run identifier, status words, check lines, manifest code against contract line 845 |
| timing-gate-report-02.md; timing-stage2-report-02.md; timing-budget-proposal-01.md; u-scoring-report-01.md; u-scoring-report-02.md | equal | limited script, one per report (brief section 5) |
| timing-stage2-report-01.md | equal | `shasum` only |
| m11-stage2-assessment-draft-02.md; m14-scorer-dec060-assessment-draft-02.md | `shasum` only (not in the read list) | not read |
| copy folder `credit09-test-copies` | - | `ls`, names only: `01-924bf8ba582a` to `16-d9000a918d8a`, 16 names |
| STEP 3.3 records folder | - | `ls`, names only |

The limited scripts held back no line (each printed "held lines: none"). No file of the never-read list, no file under
`data/` or `artifacts/`, no file of `docs/evidence/` and no file inside a copy was opened, read, searched or printed.

## 2. Findings

| ID | Severity | rule-4 | Where | Finding | Evidence | Proposed remedy |
|---|---|---|---|---|---|---|
| S33b-1 | MATERIAL | no | evidence line 302 (`sources`); docs-19 lines 158 to 160 ("the assessments of M10 to M14") | The sources name `m11-stage2-assessment-draft-01.md` (`256f7508…`) as the M11 assessment. That draft is the reading "M11 BLOCKED" of the halted stage 2 of run `step33-timing-02`. The M11 PASS on run `step33-timing-04` rests on `m11-stage2-assessment-draft-02.md` (`5498c68527bc7ba614d54c2cfe6dcd44eb63296f0b9ce5f33dc3b56257f30ce2`), which neither file names. A reader following the sources to the basis of the M11 PASS reaches an assessment that says BLOCKED. | m11 draft 01 lines 1 to 8 and 44 to 47 (run `step33-timing-02`, "M11 BLOCKED"); contract line 854 (OD33-265: draft 01 accepted, "M11 BLOCKED"); sheet 2026-11-03 draft 20 lines 13 and 27 to 28 (M11 PASS on `step33-timing-04`, `m11-stage2-assessment-draft-02.md`, SHA-256 `5498c685…`); `shasum` of m11 draft 02 in this session equal to that code | Add `m11-stage2-assessment-draft-02.md` with its SHA-256 to `sources`, as the M11 assessment; keep draft 01 labelled as the record of the halted stage 2 of `step33-timing-02` (the source of OD33-225); in docs-19 "Records", name the M11 assessment as draft 02. |
| S33b-2 | NON-MATERIAL | yes | evidence lines 124 to 182 (`timings_stage_1`, `timings_stage_2`) and 184 to 195; docs-19 lines 55 to 92 | The fold-job bands, rounds and memory bands of stage 1 and stage 2 do not name their run. STEP 3.3 has two stage-1 runs (`step33-timing-01`, `step33-timing-03`) and two stage-2 runs (`step33-timing-02` halted, `step33-timing-04`). The values match `step33-timing-03` (gate report 02) and `step33-timing-04` (report after stage 2, report 02); the bands of `step33-timing-01` were not compared in this session (restricted script). Attribution of the published measurements is left to inference. | the outputs of the limited scripts for gate report 02 and stage-2 report 02 (every field equal); evidence lines 41 to 92 (four timing runs) | Add `"run_id": "step33-timing-03"` to `timings_stage_1` and `"run_id": "step33-timing-04"` to `timings_stage_2`, `stage_times`, `ratios_between_models_stage_2` and `peak_memory_largest_band`; in docs-19 name the two runs in the headings "Stage 1" and "Stage 2". |
| S33b-3 | NON-MATERIAL | no | evidence line 267 (gate M8) and line 38 (`src_and_tests`); docs-19 lines 29 to 30 and 40 | The M8 row gives "at the AG-1 merge (copy 06) and before each launch (copies 12 to 16)". M8 also printed "same" before the launches on copy 07 (`f143276…`, OD33-143), copy 10 (`step33-timing-01`, OD33-256) and copy 11 (`step33-timing-02`, OD33-260), and at the merge of the fix branch on copy 09 (OD33-224). The record cell omits OD33-143, OD33-256 and OD33-260. The sentence that the source tree "of every launch" was the same as copy `08-3ebb4167d04b` does not hold for the launch on `f143276…` (copy 07), made before the fix commit F-1 existed `[I: its M8 reference copy was that of Pha 1]`. No result is affected: that launch read no data and wrote no run directory. | contract lines 732 to 734 ("M8: same", launcher exit 2; no run directory), 813 (A-1, M8 on copy 09), 845 and 849 ("M8: same" for copies 10 and 11) | Write "before each launch (copies 07, 10 to 13, 15 and 16; copy 14 for the timing record) and at the fix merge (copy 09)" with OD33-143, OD33-224, OD33-256 and OD33-260 added to the record; say "every launch from copy 10 on" in `src_and_tests` and docs-19 line 29. |
| S33b-4 | NON-MATERIAL | no | evidence lines 288 to 328 (`sources`); docs-19 lines 156 to 161 | The sources omit the sheets of 2026-11-04 drafts 16 and 22 (the Owner's acceptance of P-US drafts 01 and 02), draft 17 (the printed lines of C-U, L-U and R-U) and draft 23 (the printed lines of C-S, S-U and R-S), although the M8 record cites draft 17 and the sheet of the P-TR acceptance (2026-11-03 draft 14) is listed. | sheet 2026-11-04 draft 16 line 25; draft 22 line 24; draft 17 lines 21 to 23; draft 23 lines 21 to 23; evidence line 267 | Add the four sheets with their SHA-256 (as in the brief addition of 01:27 +07). |
| S33b-5 | NON-MATERIAL | no | docs-19 line 25 (table "Runs", row `step33-record-01`) | The SHA-256 of the timing record `step33-record-01` stands in the column "Manifest SHA-256"; it is the record file's code, which evidence calls `record_sha256` (line 96). | docs-19 lines 19 and 25; evidence line 96; contract line 871 | Write "record `bc7cd44f…`" in that cell, or rename the column "Manifest or record SHA-256". |
| S33b-6 | OBSERVATION | no | evidence lines 246, 261, 281, 282, 286, 328; docs-19 lines 122, 142 to 146, 154 | Several statements rest on records outside the sources list and outside this review's read list: Q-P9-1 (a) and Q-P9-8 (a) (sheets of 2026-11-05 before draft 04), Q-P8-2 (a) (sheet 2026-11-04 draft 21, as m14 draft 01 line 35 cites it), N-7e (`pha8-turn-report-01.md` section 2), the L-U manifest line (`pha7-turn-report-09.md` section 3), and the sources of D-P2-2 (a) (OD32-20, OD32-21, OD32-38, `docs/18`). S33-b did not verify them; the L-U manifest code is confirmed by sheet 2026-11-04 draft 17 line 22 and both U scoring report headers. | the cited lines | Optional: add the sheets of Q-P8-2, Q-P9-1 and Q-P9-8 to `sources`; or record them as not part of the evidence trail. |
| S33b-7 | OBSERVATION | no | evidence line 261; m13 draft 01 lines 59 to 63 and 70 to 71; P-TR draft 10 lines 860 to 866 | The clip-section counts that N-7e and P-TR section 10 left as inferences are now checked by count: gate reports 01 and 02, 9 lines each; report after stage 2 (02), 24; U scoring reports 01 and 02, 15 each; every one of them a line of model `lr` ending "not in the configuration"; no `- none`. | the outputs of the six limited scripts | None; the evidence statement is correct. |
| S33b-8 | OBSERVATION | no | evidence line 279; docs-19 lines 137 to 138 | The two drafts word the passing of T, W and LH differently ("with the code of Pha 1, as M5 PASS for F-1 requires" against "with the code of STEP 3.3, as M5 requires"). OD33-47 records T, W and LH passing on copy 04 (Pha 1 code); OD33-224 records M5 PASS for F-1 on copy 08. | contract lines 636 and 813 | Cite OD33-47 with OD33-224 and use one wording in both files. |
| S33b-9 | OBSERVATION | no | brief section 4 | The brief's read list names m11 draft 01 and not draft 02, the same choice as S33b-1; this session checked draft 02 by `shasum` and by the text of sheet 2026-11-03 draft 20 only, not by its content. | brief section 4; this report section 1 | None for the subject; noted for the trail. |

## 3. The scope items

1. **Data boundary.** Against contract §D row M2 (line 293, part A7 of OD33-138 at line 727) and the rows OD33-13
   (line 602), OD33-47 (line 636) and OD33-207 (line 796): the M2 parts that evidence line 264 claims are those rows;
   the Pha 10 part is PENDING. The four input checks read "equal" in the reports of `step33-timing-01`, `-03`, `-04`
   and `step33-uscoring-01`; m11 draft 01 lines 35 to 37 record the same for `step33-timing-02`. The records folder
   listing holds no name of a run manifest, predictions file or scores file (names only). Result: consistent.
2. **Copies and proofs.** The copy folder holds `01` to `16`, each name that evidence uses present. P-TR draft 10
   accepted with Q-7 yes (contract line 845); P-US draft 01 accepted (sheet 2026-11-04 draft 16 line 25); P-US draft 02
   accepted (sheet draft 22 line 24). P-TR section 10 (lines 850 to 883) predicts the report forms found: check lines in
   the gate, stage-2 and U scoring headers, none in the budget header; 9 and 24 clip lines; 35 and 45 fold-jobs outside
   the studies. Result: consistent; P-US not read whole.
3. **Runs' records through the report tool.** Every fold-job of `timings_stage_1` (15) and `timings_stage_2` (40),
   every band, rounds pair and memory band, the stage times, the stage ratio, the ten model ratios, the projection and
   its assumption, and every status word in evidence and docs-19 equal the lines of gate report 02 and stage-2 report
   02. `step33-timing-01`: not halted, storage empty, four checks equal, 15 completed with stop reasons none, U against
   U re-run 5 EQUAL, manifest code equal to the stage-1 code of contract line 845. Result: consistent (see S33b-2).
4. **Storage checks.** "storage check: empty" in all five reports read; stage 2 of `step33-timing-02` per m11 draft 01
   line 37. Result: consistent.
5. **Identifier checks.** The identifier, split-file, feature-table and feature-identifier checks "equal" in the gate,
   stage-2 and U scoring reports; the budget header holds none, as `run_report.py` line 325 writes it. Result:
   consistent.
6. **UD-63 stop lines.** "none" in gate reports 01 and 02; two lines "model lr, fold 4, predictor FLAG_MOBIL, case two,
   all one: accepted by OD33-225" in stage-2 report 02; one in each U scoring report; the accepted-case list holds that
   one entry; OD33-225 (contract line 814) names the halt of `step33-timing-02` with stop reason
   `lr-predictor-all-one-or-all-missing`. Evidence lines 250 to 259 and docs-19 lines 125 to 130 match. Result:
   consistent.
7. **Reproducibility comparisons.** U against U re-run of stage 1: five EQUAL in gate report 02 (and in gate report
   01); contract lines 222 to 224 and 871. The 25-pair comparison: heading "EQUAL" and 25 of 25 pair lines EQUAL in
   both U scoring reports; sheet 2026-11-04 draft 17 line 22 ("hash_comparison EQUAL"); cross-version statement as
   OD-P3-139 (plan line 640). Result: consistent.
8. **Budget proposal and version 8.** The budget lines (window 60 minutes, cap 20; the proposed counts and the counts
   with the U-job median of the five models; o_t,m below 1 minute for each; RF on its line 34) equal OD-P3-139 (plan
   line 640), protocol §19.12 at S-C (lines 1166 to 1178) and evidence lines 214 to 231 and docs-19 lines 103 to 116;
   version 8 committed at `749bb7e4…`, registered at `941bc3c5…` (plan line 653; contract line 951); M11 PASS (sheet
   2026-11-03 draft 20; see S33b-1); M12 PASS (m12 draft 01; OD33-362). Result: consistent.
9. **Approval rows and checks.** OD-P3-141 (plan line 642) carries the token with the SHA-256 of version 8; both U
   scoring reports give "approval code: OD-P3-141"; L-U printed "OD-P3-141 commit: an ancestor of HEAD" and the run
   completed (sheet draft 17 line 22); the scorer prints SCORED only after its approval check passes (`scorer.py` lines
   520 to 533) and S-U printed "scorer calls: 5 of 5 SCORED" (sheet draft 23 line 22); M13 PASS (sheet draft 18 line
   25), M14 PASS (sheet draft 24 line 25). Result: consistent.
10. **DEC-060 check.** `scorer.py` at S-C: trigger 0.90 (line 70), `held` when the mean of the five per-fold ROC-AUC
    values is at or above it (lines 414, 420 to 422), `dec060_status` written in the scores file of each model (line
    449); this is the rule of protocol §18.1 (lines 886 to 898). U scoring report 02: five lines "scored; dec060_status
    not-flagged". Q-P8-2 (a) is consistent with §18.3 (lines 921 to 923) and §21.4 (line 1250), which name the run
    manifest. The sentence that a trigger not hit does not establish the absence of leakage matches §18.1 (line 892)
    and §18.4 (line 947). Result: consistent.
11. **Evidence 19 and docs-19 against §F.2 item 8 and §F.3.** Times only as bands of the fixed list (contract line 413)
    or as ratios of one significant figure; peak memory only as bands of physical memory; rounds as integers; statuses
    and stop reasons as words; hash pairs as EQUAL; checks as equal; S1 values as values; no AUC or metric value; no
    absolute time, memory value or Development count; the counts given (fold-jobs, pairs, clip lines) are counts of
    jobs and report lines. Every 40- and 64-character code in both files is found in a source read (cross-reference
    script), except the own SHA-256 of sheets 2026-11-04 drafts 18 and 24, checked by the SHA script. Every contract
    line cited holds the row named. Result: consistent in form; findings S33b-1 to S33b-6 and S33b-8 on the trail.

## 4. Verdict

PASS WITH CONDITIONS. The published values and forms, the gate results and the two reproducibility comparisons in
evidence-19-draft-02.json and docs-19-draft-02.md match the records. Open: S33b-1 (MATERIAL: the M11 assessment named
in the sources is the BLOCKED reading of the halted stage 2) and S33b-2 (NON-MATERIAL, marked rule-4: the timing tables
do not name their runs). Both are closed only by the Owner (OD-P3-107 item (4)); M15 stays BLOCKED while either is
open. S33b-3 to S33b-5 are NON-MATERIAL, recorded under OD-P3-107 item (7); S33b-6 to S33b-9 are observations. No
finding falls under OD-P3-107 item (3) `[I: the text of that item was not read in this session; none of the findings
concerns data access, leakage or a sealed path]`.

## 5. Commands run

| # | Command (purpose) | Expected exit | Exit got |
|---|---|---|---|
| 1 | bare `wc -l` of the PHASE 3 plan and the protocol (the `rtk` check): 663, 1622, `2285 total`, no Σ line | 0 | 0, as expected |
| 2 | `date`; `git rev-parse --abbrev-ref HEAD`; `git rev-parse HEAD`; `git ls-remote origin refs/heads/main`; `git log -5`; `git status --porcelain` on the plan, protocol, contract, STEP plan, `src`, `tests` (start checks): `main`, HEAD = origin main = S-C, status empty | 0 | 0, as expected |
| 3 | six `git show <S-C>:<path>` into the session folder; `python3 -I s33b_sha_check.py`; `shasum -a 256` of `timing-stage2-report-01.md`; `ls` of the records folder, the copy folder and the session folder | 0 | 0; 41 of 41 equal |
| 4 | `wc -l` of the sources (reading plan) | 0 | 0 |
| 5 | the six limited scripts in a chain | 0 | 0; the output passed the display limit and the harness kept it in its own tool-results file, which this session did not open; only the part shown (gate report 01, whole) was used |
| 6 | the five limited scripts again, each output into a `s33b-out-` file of the session folder, then read | 0 | 0 |
| 7 | `python3 -I s33b_crossref.py` into `s33b-out-crossref.txt` | 0 | 0 |
| 8 | `date`; `shasum -a 256` of `m11-stage2-assessment-draft-02.md` and `m14-scorer-dec060-assessment-draft-02.md` | 0 | 0 |
| 9 | `python3 -I s33b_locate.py` into `s33b-out-locate.txt` (protocol headings, scorer definitions) | 0 | 0 |
| 10 | `date` before this write | 0 | 0 |

No run, test, block, commit, push, backup or `rm`; no file in the repository written; no existing file changed. Process
note: command 5 ran the limited scripts once more than planned (command 6); both runs read the same reports through the
same scripts, each script checking the report's SHA-256 first.

## 6. Open questions for the Owner

1. S33b-1: accept it as MATERIAL and its remedy (add m11 draft 02 to the sources as the M11 assessment, keep draft 01 as
   the record of the halted stage 2), or decide another severity?
2. S33b-2 (rule-4): accept the remedy (a `run_id` on each timing block of evidence and in the headings of docs-19)?
3. After the remedies of S33b-1 to S33b-5 in new drafts (03), is a re-check of S33-b held, or are the changes checked by
   the advisory session (OD-P3-107 item (6))?
4. S33b-6: are the sheets of Q-P8-2 (a), Q-P9-1 (a) and Q-P9-8 (a) to enter the sources of evidence 19?
