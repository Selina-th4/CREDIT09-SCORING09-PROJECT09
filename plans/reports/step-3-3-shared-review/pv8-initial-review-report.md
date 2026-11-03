# PV8 — initial independent review of protocol version 8 and its rows (report draft 01)

**Status:** draft 01, written on 2026-11-04 (`date` before the write: 01:25:20 +0700) by the reviewer session
"Step 3.3 PV8" (manual mode; no harness note of auto mode was seen), under the Owner's message of 01:02 +07 on
2026-11-04. The initial independent review of the subject PV8 (OD-P3-135 item (4)) under OD-P3-107 item (1), held in a
fresh session. The reviewer reviews only: nothing in the project repository was written, staged, committed or run, and
no finding is closed, resolved or downgraded here. The official version enters
`plans/reports/step-3-3-shared-review/` as `pv8-initial-review-report.md` only after the Owner accepts it (contract §H
item 3). `[I]` marks an inference of the reviewer; a statement without it is read from the line cited.

## 1. Subject, context and method

Subject (item A of the message): `protocol-phase-3-v8-draft-02.md` (1619 lines), `execution-plan-phase-3-v8-rows-draft-02.md`
(662 lines) and their two diffs (160 and 19 lines), in `~/CREDIT09-local-drafts/step33-execution/`. Context (item B):
the budget proposal, the report after stage 2, the gate report of stage 1, the M10 and M11 assessments, the S1 options
analysis, the day's sheets 2026-11-03 drafts 20 and 21 and 2026-11-04 drafts 01 and 02, the three Pha 6 turn reports
and drafts 01 of the protocol and the rows. Committed texts (item C), each written by
`git show b68a1e511ae40cfe7e1d1749dd11a94e3a4d97da:<file>` into the session's temporary folder: the STEP 3.3 contract,
the STEP 3.3 plan, the PHASE 3 plan, protocol version 7, `src/models/scorer.py` and `src/models/run_report.py`.

Short names: "P7" protocol version 7 at A-C; "P8" protocol draft 02; "R8" rows draft 02; "C" the contract at A-C; "PL"
the PHASE 3 plan at A-C; "BP" the budget proposal; "S2" the report after stage 2; "GR" the gate report of stage 1;
"OPT" `pha6-s1-options-draft-01.md`; "SH1" and "SH2" the sheets of 2026-11-04 drafts 01 and 02. "P8 1176" is line
1176 of P8.

Method: the `wc -l` check; the SHA-256 of all 25 files against the message (§2); reads with the Read tool; three
comparisons by `python3 -I` with the standard library only, run from standard input, writing no file and importing
nothing of the repository: (1) P7 against P8 and PL against R8 by `difflib`, the two diff files compared with that
comparison, the unchanged sections compared by heading, the headings compared, Cc and Cf characters counted; (2) a
re-implementation in the standard library of the parse that `scorer.py` applies to §16 and §17 (lines 44, 137 to 189
and 350 to 355 at A-C), run on four states of the plan text, never the repository code `[I: that it behaves as the
committed code]`; (3) drafts 01 against drafts 02. No test, no repository code, no network. Not opened: the subject of
OD33-160 (as the message asks), every path of contract §F "Must not read or open", `configuration-d.json`, any other
file under `src/` or `tests/`, the test copies, memory files and hook outputs.

## 2. Integrity checks

- The bare `wc -l` of `execution-plan-phase-3.md` and `protocol-phase-3.md` in the working tree: 659, 1586, last line
  `2245 total`, no `Σ`, exit 0.
- The SHA-256 of all 25 files of items A to C equal the values of the message (list in §7). The copies of item C come
  from A-C only.

## 3. Checks F.1 to F.9

| # | Check | Result |
|---|---|---|
| F.1 | n_m and W_m of P8 §19.12 (P8 1172 to 1178) and of OD-P3-139 (R8 640) against BP, SH1 item 2 and P7 §19.12 and §23 | met. BP 9 (60 minutes, cap 20), 13 (`lr_woe` 20, at the cap), 23 (`lr` 16), 33 and 34 (`rf` 0 BLOCKED; with the U-job median 6), 43 (`xgboost` 7), 53 (`lightgbm` 6) equal P8 1174 to 1178 and R8 640; SH1 line 19 gives the same five values and 3 600 seconds; every value within "at most 20 trials and a 60-minute window per model" (P7 1152), none raised; the three shortfalls reported (P8 1175, 1177, 1178; R8 640); `rf` BLOCKED by the formula and decided by the Owner (P7 1158; SH1 18 to 20); evidence time and resources only, no AUC (BP 61; P8 1168). The proposal's formula is `run_report.py` lines 109 to 112 and 344 to 347 at A-C, as P7 1157 states it. Findings PV8-1, PV8-2 on the row's sources |
| F.2 | `rf` from the U-job median within S1 and §19.12; the statements in advance against §11; the PV7-20 reading | within S1 and §19.12: P7 1158 leaves `n_m = 0` to the Owner and shows the count with the U-job median beside the proposed count (P7 1157); 6 and 3 600 seconds lie within the limits of P7 1152 and §23 row S1 (P7 1337); the evidence is a time `[I]`. Against §11: with `n_startup_trials=10` the sampler draws at random until ten complete or pruned trials exist (P7 604, 621 to 623; §10.7, P7 594 to 597), so every trial of a study of at most 10 trials is a random start-up draw, as P8 1180 states for `rf` (6), `xgboost` (7) and `lightgbm` (6); W_m stops new trials only and a running trial continues (P7 623, 625 to 627); a study ended by its window with fewer complete trials than n_m is "budget-limited" (P7 631, 632), as P8 1181 and 1182 state; one `rf` trial near the pilot corner exceeding W_m follows from BP 33 and M11 lines 66 to 69. PV7-20: findings PV8-4 and PV8-6 |
| F.3 | the cross-version statement; no line of §5.2, §6, §7, §9, §10, §12, §19.3, §19.9 changed; the diffs equal the reviewer's comparison | met. The reviewer's `difflib` comparison of P7 against P8 changes only: document control (P7 8 to 10), §19.12 (19 lines inserted after P7 1165), §23 row S1 (P7 1337), §25 UD-13 (P7 1361), §26 (P7 1395, 1396 replaced; 5 lines after P7 1412), §27.2 (P7 1469, 1488, 1499 to 1512) and §28 (P7 1529 replaced; 4 rows after P7 1581): the list of R8 640 ("the document control, §19.12, §23, §25, §26, §27.2 and §28"). §1, §4, §5.2, §6, §7, §9, §10, §11, §12, §17, §19.3, §19.9, §19.10, §19.11, §19.13 and §22 are byte-equal; P7 1136 to 1141 occur unchanged in P8; the 87 headings are equal. Both diff files equal the reviewer's `difflib` output byte for byte; no Cc or Cf character in P8, R8 or the two diffs. PL against R8: three lines inserted, R8 640, 641 and 652. Drafts 01 against drafts 02: only §26, §27.2, §28 and the two rows, as `pha6-turn-report-03.md` §3 states |
| F.4 | OD-P3-139, OD-P3-140 and the §17 row against `scorer.py` and the pattern of OD-P3-131, OD-P3-132 | met for the check: in R8 the token `[SLOT FILLED: S1]` occurs once, in the decision cell of OD-P3-139, and in no row of PL; each new row has four cells (no unescaped `|`); the §17 row 8 names OD-P3-139 in its "Created by" cell. Simulation of the parse: PL at A-C → `s1-open`; R8 as drafted → `malformed-plan` (the placeholder in the SHA-256 cell of row 8, scorer lines 180, 181); R8 without row 8 → `s1-open`; R8 with a 64-hex value in that cell → `s1-filled`, latest version 8 (scorer 350, 353 to 355). Pattern: numbering after OD-P3-138, "from the commit that records this row ...; not retroactive", "This row grants no permission and is not a commit approval", the in-force condition, the review subject named, the sources with SHA-256 (each equal to the value computed here): met, except PV8-1 and PV8-2. The §17 row with placeholders: observation PV8-5 |
| F.5 | §26 | the opening limited to the time up to the approval of version 7 (P8 1414 to 1416) and the closing paragraph (P8 1434 to 1437) follow SH2 line 23 word for word in substance; the closing paragraph makes no statement on STEP 3.3 ("version 8 makes none on it") and sends its process deviations, with OD33-160, to the next version, which agrees with the last sentence of §26 ("entered here only through a new protocol version", P8 1432) `[I]`; the STEP 3.3 drafting that began before the approval of version 7 (C §0, C33-Q1 at 21:20 +07 on 2026-10-31; OD-P3-132 source, 22:07 +07) is covered by "STEP 3.3 lies outside the statement above" `[I]`. Findings PV8-3 (accuracy) and PV8-9 (line break) |
| F.6 | §27.2 | met. Sixteen cells changed, each the status cell (index 7 of the row) of items 6, 25 and 36 to 49, and no other cell; the introduction unchanged; items 36 to 49 now "approved as written in version 7 (OD-P3-132)" (14), items 6 and 25 "approved with version 7 (OD-P3-132)" (2), no "pending approval of version 7" left; this follows OD-P3-132 (PL 628: "items 36 to 49 are approved as written in version 7; items 6 and 25 read as version 7 states them"), SH2 line 24 and the precedent of version 6 (P7 1561) |
| F.7 | §28 and the document control | the four new rows (P8 1611 to 1614) and the paragraph (P8 1554 to 1558) match the changes of F.3 and no other; "Version" 8, "Written" and "Changes from version 1" (P8 8 to 10) as the pattern of versions 6 and 7. Wording: observation PV8-8 |
| F.8 | the deferral of the OD32-38 wording | consistent with C 73 ("PENDING until AG-2 ... considered with version 8"), C 161 to 163, C 245, U-15 (C 580) and SH1 line 23. Tracking after AG-2: observation PV8-7 |
| F.9 | statements not supported by items A to C | PV8-1 (the run of stage 1); PV8-2 (the source of the §26 and §27.2 changes); PV8-3 (dependent on a fact outside A to C) |

## 4. Findings

Classification under OD-P3-107 item (5); rule-4 under item (4), marked by the reviewer. No finding is MATERIAL and none
is marked rule-4.

### PV8-1 — NON-MATERIAL; not rule-4

- **Proposed destination (item (7)):** the next required amendment: the rows of version 8 as the Owner commits them
  (a draft 03 of R8), before the approval row OD-P3-140.
- **Where:** R8 line 640, OD-P3-139, decision cell ("Source of the values: the budget proposal of the STEP 3.3 timing
  run, run `step33-timing-04`, from all 55 fold-jobs of its stage 1 and stage 2 under version 7") and source cell ("of
  run `step33-timing-04`").
- **Evidence:** stage 1 of the 55 fold-jobs is run `step33-timing-03`: GR line 4 ("run identifier: step33-timing-03")
  with the stage-1 manifest of GR line 3, the same manifest that BP line 3 names; M10 draft 02 lines 6, 7 and 65. BP
  line 5 ("run identifier: step33-timing-04") is the identifier of the stage-2 manifest only: the budget header is
  written from the second manifest (`run_report.py` lines 324 to 326 with 245 to 251 at A-C). Run `step33-timing-04`
  has no stage 1 `[I: from GR, BP and the Owner's message]`.
- **Remedy:** "from all 55 fold-jobs of stage 1 (run `step33-timing-03`) and stage 2 (run `step33-timing-04`), both
  on A-C under version 7", optionally with the two manifest SHA-256 of BP lines 3 and 4; in the source cell "of the
  runs `step33-timing-03` and `step33-timing-04`".

### PV8-2 — NON-MATERIAL; not rule-4

- **Proposed destination:** the next required amendment: the rows of version 8 as the Owner commits them.
- **Where:** R8 line 640, OD-P3-139, source cell.
- **Evidence:** the source cell names only the Owner's decision of 00:24 +07 (SH1). The decision cell also lists the
  changes of §26 ("its statement limited to the time up to the approval of version 7, the process deviations of STEP
  3.3 left to the next protocol version"), of §27.2 ("the statuses of items 6, 25 and 36 to 49") and "§28, its
  paragraph and four rows", which rest on the Owner's decision of 00:43 +07, item 2 (SH2 lines 23 to 25), not on that
  of 00:24. OD-P3-131 names every Owner decision behind its changes, with its time and sheet (PL 627, source cell).
  SH2 line 6 and line 26 send its entries to the contract as `OD33-n` rows at AG-2, but the protocol changes it
  decides are recorded by the amendment row.
- **Remedy:** add to the source cell: "the Owner decision of 2026-11-04 (00:43 +07), item 2 (§26, §27.2 and the
  changes of OD-P3-139 and OD-P3-140), recorded in the day's decision sheet of 2026-11-04 (draft 02, SHA-256
  `fb196bd9f1d862256d8c810ad4b6255f65d5ac7a27b575571ace1090cbd8ff88`)".

### PV8-3 — NON-MATERIAL, conditional; not marked rule-4

- **Proposed destination:** the Owner's reading, recorded under PV8-3 in a confirmed record at AG-2 (item (7)), or
  the next draft of P8 §26.
- **Where:** P8 lines 1414 to 1416 ("No deviation from this protocol occurred up to the approval of version 7
  (OD-P3-132)") and 1434 to 1437 (question OD33-160 placed with the process deviations of STEP 3.3).
- **Evidence:** C line 749, OD33-160: "A committed test file holding that figure (00:45 +07): a question for AG-2, not
  handled now." Items A to C do not show when that file was committed, and the reviewer did not look (as the message
  asks). If it was committed before the approval of version 7 and is a deviation from this protocol (§22), the first
  sentence of §26 would be inaccurate and the closing paragraph, which places only STEP 3.3 outside the statement,
  would not cover it `[I]`. If it was committed during STEP 3.3, after that approval, the text is accurate `[I]`.
- **Why not MATERIAL here:** the finding concerns the wording of the deviation log, not the subject of OD33-160, which
  is with the Owner since 2026-11-03 (00:45 +07); the reviewer has no evidence either way. The Owner may raise the
  classification (item (5)) if the Owner knows that the subject predates the approval of version 7.
- **Remedy:** either (a) the Owner records at AG-2 the reading that the subject of OD33-160 lies within STEP 3.3 (or
  is not a deviation from this protocol before the approval of version 7); or (b) the closing paragraph also excludes
  it, for example "... together with question OD33-160 of AG-2 of that contract, whose subject the statement above
  does not cover".
- This is not a finding under OD-P3-107 item (3): it reports no access, leakage or scope breach and adds no evidence
  on the subject of OD33-160.

### PV8-4 — NON-MATERIAL; not rule-4

- **Proposed destination:** a thesis limitation, and the limitations recorded in advance in P8 §19.12 and OD-P3-139
  in the next draft, if the Owner wishes.
- **Where:** P8 lines 1180 to 1183; R8 line 640 ("Recorded in advance: ...").
- **Evidence:** the Owner kept the proposed counts of `lr`, `xgboost` and `lightgbm` "so that the number of trials
  does not depend on the clock" (SH1 line 21; R8 640). The formula sets n_m so that n_m trials at the pilot-job
  maximum fit in W_m (P7 1157); for `rf` the count rests on the U-job median while the pilot-job maximum gives 0 (BP 33,
  34), and P8 1181 itself says the study "may end by its window". As `timeout` is compared only before a new trial
  starts (P7 623), the number of `rf` trials started, and with it the trial chosen as T, then depends on the elapsed
  time, and a repeat of the study can start a different number (OPT lines 208 to 210 state this for the option 20).
  The drafts record "budget-limited" but not this dependence, which is the reason the Owner gave for the other three
  models; §10.6 (P7 563, 564) and §27.2 item 5 fix the suggestion calls "so that a study can be repeated exactly".
  OPT lines 193 to 196 add that a booster trial can take longer than the pilot-job maximum, so the window can still
  bind for `xgboost` and `lightgbm` `[I, as OPT marks it]`.
- **Why not rule-4 or MATERIAL:** the registered reproducibility evidence is not touched (§17.6, P7 856: the T run
  against the best trial's OOF; §21.6 records T); the window rule of §11 is registered and unchanged; the value lies
  within S1 and §19.12, decided by the Owner with the analysis in hand; the dependence is a property of every
  window-bound study under §11 `[I]`.
- **Remedy:** add to the limitations recorded in advance: "if the window ends the RF study, the number of RF trials
  started, and with it T, depends on the elapsed time, and a repeat of the study may start a different number"; the
  same as a thesis limitation, with the booster caveat of OPT.

### PV8-5 — OBSERVATION

- **Where:** R8 line 652, the §17 row form of version 8, in the same file as the rows OD-P3-139 and OD-P3-140.
- **Evidence:** committed with its placeholders, the row makes every approval check `malformed-plan` (simulation, §3
  F.4; scorer lines 180, 181) and M1 BLOCKED, both failing closed. Committed filled in the same commit as version 8,
  it would pass the S1 check (the scorer reads only the SHA-256 and "Created by" cells) while skipping the order of
  P7 1179 to 1181 (commit, then T5, then the register row), which no code check detects `[I]`. Version 7 had its row in
  a separate commit (C lines 10, 11: `6e5fa7a…`, then `69a456a…`); the version 6 drafts kept the §17 row in a separate
  later draft (`pha6-turn-report-02.md` line 17); `pha6-turn-report-03.md` lines 123 and 124 state the order.
- **Remedy:** two drafts for the Owner's commits: the plan for the commit of version 8 without the line of row 8, and
  the §17 row, filled, for its own commit after T5.

### PV8-6 — OBSERVATION

- **Where:** R8 line 640 ("the interval that the published pair n_m and W_m implies for the U-job median time of RF
  is accepted under the same reading as C33-Q6 (a) ... and PV7-20").
- **Evidence:** C 420 to 422 record PV7-20 for the pilot-job time. For `rf` the published pair implies instead an
  interval for the U-job median, within its published band (BP 34), its width depending also on o_t,m, published only
  as a band (BP 35) `[I]`. The Owner's decision covers it (SH1 line 20). It relaxes no publication control `[I]`: the
  registered S1 values are limits written as values, the forms of §22 applying to measurements only (P7 1162 to 1164;
  C 418), and a time is not a data value. This report gives no bound in minutes.
- **Remedy:** none needed in the protocol; the `OD33-n` row at AG-2 that records SH1 can name contract §F.3 (PV7-20)
  as read by the Owner for the U-job median of `rf`.

### PV8-7 — OBSERVATION

- **Where:** R8 line 640 ("Also decided: the protocol wording of the A2 string values (OD32-38) does not enter version
  8 ... and moves to a later protocol version, before the first A2 file is written"); P8 line 1437.
- **Evidence:** consistent with C 73, C 161 to 163, C 245, U-15 (C 580) and SH1 line 23. After AG-2 no open item of
  P8 §25 or of the plan carries this wording with its deadline; A2 is written by the T and X runs (P7 §21.5) `[I: the
  first T run comes in STEP 3.4]`. SH1 line 23 asks AG-2 to record that the wording "was considered with version 8",
  words that R8 640 does not hold.
- **Remedy:** the `OD33-n` row at AG-2 states "considered with version 8" and the deadline "before the first A2 file is
  written"; the STEP 3.4 contract lists it among its blockers.

### PV8-8 — OBSERVATION

- **Where:** P8 line 9 ("with the values of slot S1 from the STEP 3.3 timing run"); P8 lines 1554 to 1557 ("fills slot
  S1 with the values of the STEP 3.3 timing run"; "records in §27.2 the approval of its items of version 7").
- **Evidence:** the S1 values are limits set by the Owner from the budget proposal, "limits, not measurements" (P8
  1162, 1163); the words "values of the timing run" can be read as measurements `[I]`. "its items of version 7" has no
  clear antecedent.
- **Remedy:** "with the values of slot S1 that the Owner set from the budget proposal of the STEP 3.3 timing run";
  "records in §27.2 the approval of the items of version 7".

### PV8-9 — OBSERVATION

- **Where:** P8 line 1416 ("and the recorded process deviations of STEP 3.1"), which ends early and continues on line
  1417.
- **Evidence:** a line break left by the edit of lines 1414 to 1416 (cf. PV7-13).
- **Remedy:** rewrap lines 1414 to 1417.

## 5. Process notes of this session

- **RD-PV8-1:** the `grep -n -F` command on the copy of the PHASE 3 plan (within the permission list, exit 0 as stated)
  printed whole rows; the harness saved the output (lines of §16 and §17 of the plan at A-C, the committed text) to a
  file of the session's tool-results folder under `~/.claude/projects/`, outside the temporary folder. The reviewer
  did not open it and wrote nothing else there. The command was then replaced by a `python3 -I` command that prints only
  line numbers.
- Before the Owner's message, the harness placed in the session context the memory index and a preview of the
  session-start hook output; the session opened neither with a tool and used neither as a source for this review.

## 6. Verdict

**PASS WITH CONDITIONS.** No MATERIAL finding, no rule-4 finding, no finding under OD-P3-107 item (3). Conditions: PV8-1
and PV8-2 remedied in the rows before the Owner's approval, or recorded under item (7) with their destination;
PV8-3 decided by the Owner's reading or remedied; PV8-4 recorded under item (7). The OBSERVATIONS PV8-5 to PV8-9 need no
new version.

## 7. SHA-256 of every file read

Item A (read with the Read tool, in part, and whole by the comparisons of §1):

| File | SHA-256 |
|---|---|
| `protocol-phase-3-v8-draft-02.md` | `0b84513d0672a3167287d6a9480ed9a4ebfe33e048799e8029fc259529d31549` |
| `execution-plan-phase-3-v8-rows-draft-02.md` | `a043d5ba66033d2d4f6ce5849d77974155694e261406d325ff126380d64c3c2a` |
| `protocol-v7-to-v8-draft-02.diff` | `75a480049c22db071676c48e0381824d3f309a6d8cffc05246054ef8c3a3750f` |
| `execution-plan-phase-3-v8-rows-draft-02.diff` | `abb483ad6d892db345b630b1b3afd5f137818007fa8dac5b3b94ac9cd5093c8e` |

Item B (read whole with the Read tool; the two drafts 01 only through the comparison of §1):

| File | SHA-256 |
|---|---|
| `timing-budget-proposal-01.md` | `8c86281e96ac1fa3689f281ec136cc7e86eb1292256f1ee8609f78675c3d58eb` |
| `timing-stage2-report-02.md` | `470cdb4e39a4cce8d42010dd664858c7f03943255f0343b3e487cedc1f48510f` |
| `timing-gate-report-02.md` | `57e1489498b0a2a1d7032767a218bcd9a05bb7e41b2a3f6d4a6012d36975985a` |
| `m10-stage1-assessment-draft-02.md` | `446d627987f4ce05898b360c0209e5c564edd9848ee0a82a748673503a6e273d` |
| `m11-stage2-assessment-draft-02.md` | `5498c68527bc7ba614d54c2cfe6dcd44eb63296f0b9ce5f33dc3b56257f30ce2` |
| `pha6-s1-options-draft-01.md` | `265f5832ff3310900cafe971b5488e24d6328d2167ec62d2441f2269fe1ac722` |
| `decision-sheet-2026-11-03-draft-20.md` | `4fc392f43792929d1c38dafbedf615ab43e5c454b69c3b0758a06ba722de11ce` |
| `decision-sheet-2026-11-03-draft-21.md` | `b51c404f3f6ddec6c5237eb7c1063fb31d66b2f9a5a373327e05f1906e2c8b20` |
| `decision-sheet-2026-11-04-draft-01.md` | `2f263099873e93e70a1defbc713202aba914cc31b38108783f9fd8cb34adfe27` |
| `decision-sheet-2026-11-04-draft-02.md` | `fb196bd9f1d862256d8c810ad4b6255f65d5ac7a27b575571ace1090cbd8ff88` |
| `pha6-turn-report-01.md` | `6f293ac99268d9ef2079684797f5323dd1f3935a03d8c5c3fef78f53ea89b1be` |
| `pha6-turn-report-02.md` | `e02e7a50d8b660e5b51b36dd7395f905c4edc6ae7211de3f949bdb86109a07ff` |
| `pha6-turn-report-03.md` | `5999f54281142975a028ca9f6542662e54125564fa7c6c4cfbb24db4ca3f7f6c` |
| `protocol-phase-3-v8-draft-01.md` | `14a961d8d5f880202fbb629aa0ab624276a5994bc9bb4bd89b1c7016c4180de8` |
| `execution-plan-phase-3-v8-rows-draft-01.md` | `96de55bca3776139d44ea87229f3d2592541b1dc11f18223dfd52e51bbc2d9e6` |

Item C (the `git show` copies of A-C; read: the contract §0, §A, §B to §H, §Q, §R, §S, §T, §U and the rows OD33-1 to
OD33-3, OD33-5, OD33-160 and OD33-225; the PHASE 3 plan §3, §16 rows OD-P3-107, OD-P3-128 to OD-P3-138 and §17; the
protocol document control, §1, §5.2, §9, §10, §11, §12, §17, §19, §21.6, §22, §23, §25, §26, §27.2 and §28; the two
code files whole):

| File | SHA-256 |
|---|---|
| `execution-contract-step-3-3.md` | `feef58f4c9f68adc28b9c640514f743e2e29ade126a26e4d38b19799a5aa925c` |
| `execution-plan-step-3-3.md` (hashed, not read) | `14a5035b96c23b09bc366c662f32ae3ae0acc5cdd13d04b6983d286c482cd6f3` |
| `execution-plan-phase-3.md` | `a629c6c7fae8c7ec58401fb37330b810e2378a3c87efa492839971eb177ed8e2` |
| `protocol-phase-3.md` (version 7) | `4acfea8c7899504530079f012d907eb9e610fd01125c8158a2db9cfa96db99d6` |
| `src/models/scorer.py` | `7687712900f2129fffc80015fdfd9caf4c43b329b2ebef82ae0c981d2e4c469d` |
| `src/models/run_report.py` | `2aa35a760fa6faffd4106d826456ce3dae3e74e6e0abfbd8fe63a55571d91320` |

## 8. Open questions for the Owner

1. PV8-3: is the subject of OD33-160 within STEP 3.3, after the approval of version 7?
2. RD-PV8-1: whether the harness output file of §5 is kept or removed by the Owner (the reviewer runs no `rm`).
