# STEP 3.2 — Review PV6, initial review (report draft 01)

**Status:** written by the reviewer on 2026-10-27 at 02:29 +07 (`date` before the write: 02:29:42 +0700), in the fresh
session "Step 3.2 review PV6", under OD-P3-107 item (1) and the STEP 3.2 contract §H item 1 as amended by OD32-15.
This is the initial review of the subject PV6; findings are `PV6-n`. Classifications follow OD-P3-107 item (5); rule-4
marks (item (4)) are the reviewer's. The reviewer closes, resolves and downgrades nothing. Nothing in the repository
was written, staged, committed, pushed, merged or switched; no test, no repository code and no library code was run.

## 1. Subject, integrity checks and sources

**Subject** (contract §H item 1, OD32-15): protocol version 6 (OD-P3-129, a protocol amendment) with OD-P3-128 and
OD-P3-130; the contract amendment OD32-16; whether OD32-14 conforms to OD-P3-123 item (4). Context, checked under E7:
OD32-17 draft 02.

**Checks before the review** (all verified by tool output in this session):

| Check | Result |
|---|---|
| `wc -l` on `execution-plan-step-3-2.md` and `protocol-phase-3.md`, as a command of its own | `105`, `1453`, last line `1558 total`; no `Σ` |
| SHA-256 of the 25 files of items A and B | all equal to the brief (`shasum -a 256 -c`, exit 0) |
| `git show main:<file> \| shasum -a 256` for the three files of item C | protocol `44031120…b750a9`, plan `d9a7d601…b533`, contract `161cac07…6b77`: all equal to the brief |
| `git log -1 --format=%H main -- <file>` | protocol `6713df5fdd0cacd518e8ed7eed4d862727b4695e`; plan `6d297a5f974afbfa9a052511e63456336e5e5608`; contract `df7b4867838b511931497abf2a1fc1a317bab49d` |
| each `.diff` of items A and B against a fresh `diff -u` (header lines removed) | protocol, plan rows and OD32-16 against `main`, OD32-17 against OD32-16 draft 03: `cmp` exit 0 for all four |
| OD32-15 draft 01 against the contract on `main` | byte-equal (`cmp` exit 0) |
| installed LightGBM | `lightgbm-4.7.0.dist-info/METADATA`: `Version: 4.7.0` |

**Commands run:** `wc`, `shasum`, `date`; `git show main:<exact file>` for the three files of item C (piped to
`shasum`, `wc`, `diff`, `sed`, `grep`) and `git log -1 --format=%H main -- <exact file>` for them; `diff`, `cmp`,
`grep`, `sed` on the drafts; `grep` and reads of the four library files of item D. No other git command.

**Not read:** `data/`, `artifacts/`, `docs/` (the decision record, evidence 09, the DEC-060 evidence file), every
file under `src/` and `tests/` (the code-fix sketch quotes its one line), the copies, the `rtk` folder, session
transcripts, shell history, the journal and `plans/reports/`.

**Authority of sources:** the three texts on `main` are committed and authoritative; every file of items A and B is a
draft outside the repository; the library files are the installed pinned sources, read and not run.

## 2. Findings

No finding is classified MATERIAL and none is marked rule-4. The reason is given under each finding where the question
arises; for the substance of version 6 (§9.3) see E1 in §3.

| ID | Class | Rule-4 | Where | Finding |
|---|---|---|---|---|
| PV6-1 | NON-MATERIAL | no | protocol v6 draft 02, lines 1406 to 1415 | §27.2 items 25 to 34 keep the status "pending approval of version 5 (OD-P3-122)" |
| PV6-2 | NON-MATERIAL | no | protocol v6 draft 02, lines 47 and 429; rows draft 03, line 615 | the evidence statements of the n_run change |
| PV6-3 | NON-MATERIAL | no | protocol v6 draft 02, lines 1323 to 1331 | the wording of §26 |
| PV6-4 | OBSERVATION | no | rows draft 03, lines 596, 614, 615 | form of the new PHASE 3 plan rows |
| PV6-5 | NON-MATERIAL | no | OD32-16 draft 03, line 577 | the merge check of OD32-16 |
| PV6-6 | OBSERVATION | no | OD32-16 draft 03, line 577; contract on `main` lines 80, 162, 219, 223, 297 | wording of OD32-16 |
| PV6-7 | NON-MATERIAL | no | OD32-17 draft 02, line 582; contract on `main` lines 119 and 311 | OD32-17 leaves two more places that name version 5 |
| PV6-8 | NON-MATERIAL | no | OD32-17 draft 02, line 582 | OD32-17 and the last clause of OD-P3-123 item (4) |
| PV6-9 | NON-MATERIAL | no | `pha3-code-fix-sketch-draft-03.md` lines 35 to 51; rows draft 03, lines 615 and 624 | gaps in the order of commits |
| PV6-10 | OBSERVATION | no | rows draft 03, line 614 | OD-P3-128 leaves out one sentence of R-P1-1 (1) |
| PV6-11 | OBSERVATION | no | protocol v6 draft 02, lines 1416 and 1426 to 1430 | provenance of §27.2 item 35; "PV6-" in §28 |
| PV6-12 | OBSERVATION | no | contract on `main` line 571 | OD32-14 "after the commit of its Pha"; completeness of read records |
| PV6-13 | OBSERVATION | no | `pha3-code-fix-sketch-draft-03.md` line 23 | defaults in the sketched n_run line |

### PV6-1 (NON-MATERIAL): stale statuses of §27.2 items 25 to 34

- **Where:** `protocol-phase-3-v6-draft-02.md` lines 1406 to 1415.
- **Evidence:** each of items 25 to 34 ends "pending approval of version 5 (OD-P3-122)". Version 5 was approved by
  OD-P3-122 (plan on `main`, line 608) and registered (§17, line 623). The precedent: version 5 brought the statuses
  of items 14 to 23 up to date after the approval of version 4 ("approved as written in version 4 (OD-P3-104)",
  lines 1395 to 1404 of the draft), with the §28 row "the status of §27.2 items 14 to 23 and of UD-72 after the
  approval of version 4" (line 1451, PV5-1), and OD-P3-121 describes this as bringing "up to date the status that
  OD-P3-104 settled" (plan line 607). Version 6 would carry ten statuses that are no longer true into an approved
  version. The §27.2 introduction (lines 1376 to 1378) says items 14 onward are approved "with the approval of the
  version that carries them", so the cells contradict the introduction. A status change is a record of versions, not a
  change of substance, so it fits the scope the Owner set for version 6 (B-P3-1 (a)).
- **Not rule-4:** it changes no rule, test or gate; the approvals stand in OD-P3-122.
- **Remedy:** in a v6 draft 03, items 25 to 34 read "approved as written in version 5 (OD-P3-122)"; item 25 may add
  that the Owner decided cases 2 and 3 under it (OD-P3-128), as item 13 lists later decisions; one §28 row; OD-P3-129's
  list of changed sections updated. Otherwise the Owner records the reading that the introduction governs.

### PV6-2 (NON-MATERIAL): evidence statements of the n_run change

- **Where:** protocol v6 draft 02 line 47 (§2, the label `[EVIDENCE]`) and line 429 (§9.3, the new tag); rows draft 03
  line 615 (OD-P3-129).
- **Evidence:**
  1. §2 defines `[EVIDENCE]` as "a reading of the pinned library sources … recorded in the revision-19 analysis drafts
     (§27.1)". The new tag "[EVIDENCE: lightgbm 4.7.0 source; STEP 3.2 synthetic tests]" records a reading made in
     STEP 3.2 Pha 3, which that definition does not cover. Every other `[EVIDENCE]` tag of the draft (lines 98, 383,
     400, 580, 911) has a revision-19 source.
  2. The tag and OD-P3-129 give evidence only that the old source fails. The basis of the new source is not cited:
     `lightgbm/sklearn.py` lines 1168 and 1169 (the wrapper appends `record_evaluation(evals_result)` to the callbacks)
     and 1193 (`self._evals_result = evals_result`); `lightgbm/callback.py` line 140 (`order = 20`) and line 289
     (`order = 30`); `lightgbm/engine.py` lines 289 to 292 (callbacks sorted by `order`) and 329 to 344 (each
     after-iteration callback in that order, then `break` on `EarlyStopException`). The code-fix sketch §2 cites
     callback.py lines 140 and 289, but it is not part of the record.
  3. OD-P3-129 cites "`lightgbm/engine.py` lines 116 and 348". Line 348 is `if not keep_training_booster:`; the call
     that cuts the model, `booster.model_from_string(booster.model_to_string()).free_dataset()`, is line 349. The Pha 3
     record draft 03 line 51 quotes both lines as "line 348", and B-P3-1 (decision sheet 2026-10-27 draft 02, line 12)
     cites line 348.
  4. OD-P3-129 states as fact that "every LightGBM inner fit with a stop before N_max was therefore read as an
     inconsistent stop record in run 3 … and F1-T3 saw n_run below N_max". Run 3 shows only the failed rows; no
     failure message is shown under §F.2. The Pha 3 record §3 (lines 45 and 57 to 62) labels this link `[I]`, an
     inference from the source and from which rows passed. The tag "STEP 3.2 synthetic tests" in §9.3 rests on the
     same inference.
- **Not rule-4:** the reviewer read the cited and the uncited lines and finds both claims of §9.3 correct (E1); the
  defect is in how the evidence is recorded.
- **Remedy:** in §9.3, a tag whose provenance matches §2, for example "[EVIDENCE: lightgbm 4.7.0 source, read in
  STEP 3.2 Pha 3 and by the review PV6]", with §2 or §27.1 extended by one clause so that the label covers it, and one
  §28 row; in OD-P3-129, the lines of both claims (engine.py 116 and 348 to 349; basic.py 4704 and 4705; sklearn.py
  1168, 1169 and 1171 to 1180; callback.py 140 and 289; engine.py 289 to 292 and 329 to 344) and the run-3 link marked
  as an inference ("which explains the failed rows of run 3 [I]").

### PV6-3 (NON-MATERIAL): wording of §26

- **Where:** protocol v6 draft 02 lines 1323 to 1331.
- **Evidence:**
  1. "the process deviations recorded in STEP 3.2 before version 6" is a set that stays open until version 6 is in
     force (its register row). This review could check only those recorded up to decision sheet 2026-10-27 draft 07:
     the late M1 of Pha 1 and the status times not taken from `date` (`pha1-record-draft-06.md` §3, lines 39 and 40),
     P1-D1 and P1-D2 (lines 41 and 42), P2-D1 (`pha2-record-draft-01.md` §3, lines 42 to 45), P2-D2
     (`pha2-record-draft-04.md` §2, lines 28 to 34), TS-1 (decision sheet 2026-10-27 draft 06, A.2, lines 18 to 27) and
     TS-2 (draft 07, A.2, lines 20 to 25). Each of these concerns a control of the STEP 3.2 contract or an Owner's rule
     on commands, reads or records, and none involves a data file: the clause holds for them. A deviation recorded
     after the approval and before the commit would be asserted by an approved text that no review saw.
  2. "no run other than the synthetic tests": TS-2 is the rerun of a drafting script and P1-D1 and P2-D1 are git
     commands. In the protocol's sense (§1 item 5) a run is a fit, tuning, scoring or test run, and on that reading the
     clause holds; on the plain reading it does not.
  3. The first sentence of §26, kept from version 5, says "no fit, tuning or scoring run under it has taken place",
     while the new clause speaks of the synthetic tests as runs. OD-P3-129 states the fact precisely: "No run of the
     PHASE 3 runner (fit, tuning or scoring) has taken place under version 5, only the STEP 3.2 synthetic tests".
- **Not rule-4:** a wording point in the deviation log; no rule, result or gate depends on it.
- **Remedy:** bound the set ("recorded in STEP 3.2 before the approval of version 6 (OD-P3-130)", with OD-P3-130
  naming the records checked); write "no fit, tuning, scoring or test run other than the synthetic tests"; align the
  first sentence with OD-P3-129 ("no run of the PHASE 3 runner"). If the Owner keeps the text, the reading in item 2 is
  recorded with the finding.

### PV6-4 (OBSERVATION): form of the new PHASE 3 plan rows

- **Where:** `execution-plan-phase-3-rows-v6-draft-03.md` lines 596, 614 and 615.
- **Evidence:** OD-P3-128 and OD-P3-129 are appended under "### 16.9 Decisions recorded before STEP 3.2" (line 596),
  though R-P1-1 was decided during STEP 3.2 Pha 1 and B-P3-1 during Pha 3; the precedent is "### 16.8 Decisions
  recorded during STEP 3.1" (plan line 590). Their source cells have no text-approval clause, which every row from
  OD-P3-114 to OD-P3-127 has ("text approved by the Owner at the commit that records this row", or a timed approval).
  OD-P3-128 says "evidence 18", a name defined in the STEP 3.2 contract (OD32-5), not in the plan.
- **Remedy:** a heading "### 16.10 Decisions recorded during STEP 3.2" with the table header before OD-P3-128; a
  text-approval clause in both source cells; `docs/evidence/18-phase-3-model-code/` in place of "evidence 18".

### PV6-5 (NON-MATERIAL): the merge check of OD32-16

- **Where:** `execution-contract-step-3-2-amended-od32-16-draft-03.md` line 577.
- **Evidence:** the guarantee "It changes no file under `src/` or `tests/`" rests on `git diff --cached --name-only
  HEAD -- src tests` printing nothing. (a) Git reads `src` and `tests` relative to the current directory: run from a
  subfolder of the repository, the command prints nothing whatever the merge changed. (b) "Must print nothing" is not
  tied to the exit status: an error (for example a mistyped command) prints only to standard error and nothing to
  standard output. (c) The row does not say where the check and its result are recorded; the Owner-attested checks of
  contract §R.1 go into the day's decision sheet. (d) The row does not pin which `main` is merged. The merge itself
  records the index of a clean merge, and `git merge` refuses to start with changes staged against HEAD, so (a) and (b)
  are the only paths for an unnoticed change.
- **Not rule-4:** the check is a second guard. Contract §F (line 306 of `main`) limits what changes on `main` to the
  PHASE 3 plan rows, the journal, this contract and its plan, and the protocol by amendment, so a change under `src/` or
  `tests/` would first need a breach on `main`; an added file would also show at the next name-list comparison
  (decision sheet 2026-10-26 draft 15, N-P2-2). No plausible path to a false PASS or a loss of reproducibility remains.
- **Remedy:** run the check from the repository root and read its exit status, for example `git -C
  /Users/tranhien/CREDIT09-SCORING09-PROJECT09 diff --cached --quiet HEAD -- src tests`, committed only on exit 0 (1:
  a difference; any other: an error), or keep `--name-only` and require exit 0 with empty standard output and standard
  error; record the command, exit status and output in the day's decision sheet; optionally check that `MERGE_HEAD` is
  the `main` commit named in that sheet, and after the commit that `git diff --name-only HEAD^1 HEAD -- src tests`
  (from the root) prints nothing.

### PV6-6 (OBSERVATION): wording of OD32-16

- **Where:** OD32-16 draft 03 line 577; contract on `main` lines 80, 162, 219, 223 and 297.
- **Evidence:** (a) "the next copy is made under §E from a commit after it": if a merge commit is the branch head when
  the Pha 7 proof is made, this conflicts with M9 "in the copy of the branch head" (line 219); the result is a
  BLOCKED, not a relaxation. (b) "the merge commit" in §0 (line 80), §A item 8 (line 162), M13 (line 223) and §E
  (line 297) means the merge of the branch into `main` after AG-3; the branch now gets merge commits as well.
  (c) "the Owner is told", while the Owner runs the merge. (d) The trigger covers a protocol amendment, the plan rows
  that record it, and this contract; a PHASE 3 plan row that records another decision during the STEP (as OD-P3-128
  would be if committed alone) is not covered, and M1, which hashes the whole plan (line 211), would then be BLOCKED.
  In the planned order OD-P3-128 is committed with version 6, so it is covered.
- **Remedy:** "from the merge commit or a later commit"; "the merge of the branch into `main`" where §0, §A item 8, §E
  and M13 mean it; "the implementer and the day's decision sheet are told"; if wanted, "of a PHASE 3 plan row".

### PV6-7 (NON-MATERIAL): OD32-17 leaves two more places that name version 5

- **Where:** OD32-17 draft 02 line 582; the contract on `main`, line 119 and line 311.
- **Evidence:** OD32-17 amends lines 43 and 58 of the contract on `main` (verified with `git show main:<contract>`:
  line 43 "Protocol in force | version 5, …"; line 58 "… in force only with protocol version 5 (§B item 2)"). Two
  other places tie the work after version 6 to version 5: §A item 3, line 119, "**Tests on synthetic data only** (STEP
  3.2 card; protocol v5): … F1-T1 to F1-T11 (§9.5)", the very tests whose K2 and K4 depend on §9.3, which version 6
  changes; and §F "Git commands", line 311, which allows `git log -1 --format=%H -- <exact file>` and `git show
  <commit>:<exact file>` for "(T5 of protocol v5; M1)", while OD-P3-129 requires a T5 check of version 6. The other
  places that name version 5 are history (line 41 "Base", line 46 "Decision rows applied", lines 59 and 79, §B item 2,
  AG-0, U-1, §H "PV5") or point to §6 (lines 65, 66, 106, 109, 125, 167), which version 6 does not change (verified by the
  diff). "Decision rows applied" (line 46) does not list OD-P3-128 to OD-P3-130.
- **Not rule-4:** a strict reading of line 119 gives a BLOCKED, never a false PASS.
- **Remedy:** add to OD32-17 a sentence that every reference of this contract to protocol v5 is read, from the
  register row of version 6, as a reference to version 6, with the same section numbers (§B item 2, AG-0, U-1 and §H
  "PV5" excepted as history); or name line 119 and line 311 as parts amended; optionally add OD-P3-128 to OD-P3-130
  to "Decision rows applied".

### PV6-8 (NON-MATERIAL): OD32-17 and the last clause of OD-P3-123 item (4)

- **Where:** OD32-17 draft 02 line 582.
- **Evidence:** OD-P3-123 item (4) (plan line 609): an amendment "never changes a rule on the results of tests and
  gates once a result it governs is known". OD32-17 names version 6 as the protocol in force, so from its commit the
  LightGBM K2 and K4 of F1-T2, F1-T3, F1-T9 and F1-T10 are computed from the new n_run, after run 3 of P3-R, governed
  by the old source, is known. OD32-17 states "Unchanged: … every test, every gate and its result (the LightGBM rows of
  run 3 of proof P3-R stay recorded as failed and BLOCKED)". The test texts are unchanged; the rule that computes their
  LightGBM outcome is not. Readings: (i) the rule is changed by the protocol amendment under protocol §1 item 2, with
  its own review and approval, which OD-P3-123 does not govern; OD32-17 only records the consequence; the known result
  stays failed and BLOCKED and the new source governs only results not yet known; K1 to K7 and the definition of n_run
  ("the rounds actually run") are unchanged, only the accessor that measures it; protocol §1 item 6 is not engaged (no
  tuning or model-performance result). On this reading, which the reviewer holds, OD32-17 conforms. (ii) A literal
  reading of item (4) forbids any change of the rule after run 3. The Owner recorded a reading for OD32-14
  (decision sheet 2026-10-26 draft 15, line 14); none is recorded for OD32-17.
- **Not rule-4:** E1 shows the new source is correct, so no false PASS can follow from reading (i).
- **Remedy:** the Owner records the reading of OD-P3-123 item (4) for OD32-17 before its commit; OD32-17 says
  "Unchanged: the text of every test" and states that the LightGBM K2 and K4 are computed from the source of version 6
  §9.3 for results produced after its register row.

### PV6-9 (NON-MATERIAL): gaps in the order of commits

- **Where:** `pha3-code-fix-sketch-draft-03.md` lines 35 to 51; rows draft 03 lines 615 and 624.
- **Evidence:** the order is right under OD-P3-123 item (3): OD32-16 on its own before the merge it allows; OD32-17 on
  its own, after the §17 row and before the merge and the code change that it affects; version 6 with OD-P3-128 to
  OD-P3-130 in one commit, as version 5 was committed with OD-P3-116 to OD-P3-127 (contract §B item 2) and registered
  in a later commit (`6d297a5`). Missing: (a) the T5 check of version 6 that OD-P3-129 requires is not a step between
  steps 4 and 5; (b) OD-P3-122 cites the PV5 reports by their committed paths in `plans/reports/` and SHA-256; the
  order has no step that puts this report, and any re-check report, into `plans/reports/` before OD-P3-130 cites it;
  (c) the rows draft holds the §17 row (line 624, "`[the commit that adopts version 6]`") with OD-P3-128 and OD-P3-129,
  so the step-4 commit must leave it out; (d) the OD-P3-108 journal entries for any PV6 finding recorded under
  OD-P3-107 item (7) are not in the order; (e) OD-P3-129 says the Pha 3 runs after the fix "are not re-runs under §1
  item 5" but not whether every run of P3-R is repeated on copy 05; M5 is read from the results table "for the node IDs
  run in the copy of the Pha's commit" (contract M2 and M5, lines 212 and 215), so a mix of runs at `c25af0f` under
  version 5 and runs at the fix commit under version 6 would rest one gate on two commits and two versions. (f) OD32-16,
  committed at step 3, cites OD-P3-129, committed at step 4: a forward reference, harmless if both pass this review.
- **Not rule-4:** omissions in the record of steps; the XGBoost code is not touched by the one-line change.
- **Remedy:** add the T5 check (by whom, with which commands) between steps 4 and 5; add a step that commits the PV6
  report or reports in `plans/reports/` before step 4; draft step 4 and step 5 as two files; add the journal entries;
  state in OD-P3-129 or in the new proof that every run of P3-R is repeated on copy 05, so that M5 rests on one commit
  and one version.

### PV6-10 (OBSERVATION): OD-P3-128 leaves out one sentence of R-P1-1 (1)

- **Where:** rows draft 03 line 614.
- **Evidence:** OD-P3-128 is byte-equal to the Part C draft (decision sheet 2026-10-26 draft 10, line 36; `cmp` exit
  0). Against the Owner's decision of 21:20 (same sheet, line 13) it is faithful and adds nothing: the treatment kept,
  OD-P3-119, §6.2 and §10.1 not edited, the failed checks kept as failed, the `1e-9` tolerance unchanged, the
  neutrality within the precision of the registered fit, the limitation, the STEP 3.3 condition. Its facts match the
  Pha 1 record draft 05 (BI passed, lines 31 to 33; BJ and BK failed, lines 26 and 27; BL and BM passed within
  `2 × tol × C × n_F`, lines 29 to 31 and 56 to 59). It leaves out "The condition does not rest on A.14." The later
  change of its commit point (with version 6, not at AG-1) is the Owner's decision of 00:23 (decision sheet 2026-10-27
  draft 03, line 14).
- **Remedy:** add the sentence if the Owner wants the record of the basis complete.

### PV6-11 (OBSERVATION): provenance of §27.2 item 35; "PV6-" in §28

- **Where:** protocol v6 draft 02 line 1416; lines 1426 to 1430.
- **Evidence:** item 35 cites "STEP 3.2 Pha 3 synthetic tests; lightgbm 4.7.0 source" as source and "proposal" as
  kind; it does not cite the Owner's choice B-P3-1 (a) or OD-P3-129, while items 26 to 34 cite the DS-1 decisions they
  rest on. The §28 paragraph names "the review of version 6 (PV6-)" as a source of review items; no row cites one yet.
- **Remedy:** add "B-P3-1 (a) (Owner, 2026-10-27 00:23 +07); OD-P3-129" to the source of item 35; cite `PV6-n` in the
  §28 rows that a v6 draft 03 changes, or drop the words if none does.

### PV6-12 (OBSERVATION): OD32-14 "after the commit of its Pha"; completeness of read records

- **Where:** contract on `main` line 571; `pha3-code-fix-sketch-draft-03.md` lines 11 and 12; decision sheet
  2026-10-27 draft 06, A.3.
- **Evidence:** `fold_procedure.py` was created at Pha 2 and changed at Pha 3, and the code fix will change it again.
  The records apply the value recorded at the latest commit that changed the file (Pha 3 record draft 01, P3-3; sketch
  §1, "equal to K2 of commit `c25af0f`"), which is the safe reading but not the only reading of "the commit of its Pha".
  The sketch records the SHA-256 condition for the quoted line 437, not the `git diff --quiet HEAD --` condition; a
  working-tree file whose SHA-256 equals the committed value has no content difference, so the second condition holds
  in substance. A.3 records a check made after the app had re-attached the text of `pipeline_woe.py`; the check found
  the conditions held.
- **Remedy:** the Owner records the reading "the latest commit on the branch that changed the file"; each read under
  OD32-14 records both conditions.

### PV6-13 (OBSERVATION): defaults in the sketched n_run line

- **Where:** `pha3-code-fix-sketch-draft-03.md` line 23.
- **Evidence:** `len(inner.evals_result_.get(EVALUATION_NAMES[LIGHTGBM], {}).get(STOPPING_METRIC, []))` reads a
  missing data-set or metric key as zero rounds. K2 then fails, so the result is BLOCKED, not a false PASS, but the
  record says "inconsistent stop record" where the cause is a naming defect.
- **Remedy (destination: S32-b, outside this subject):** index the two keys directly, so that a missing key raises.

## 3. Answers to E1 to E8

**E1, the change of §9.3: correct.** The draft differs from version 5 on `main` in six places only (`diff`, checked
line by line): the rows "Version", "Written" and "Changes from version 1" (lines 8 to 10); §9.3 (lines 426 to 433);
§26 (lines 1325 to 1331); the §27.2 introduction (line 1378) and item 35 (line 1416); the §28 paragraph (lines 1426 to
1430) and three rows (lines 1458 to 1460). N_max, r, `min_delta`, K1 to K7, rule L-b, the recorders, F1-T1 to F1-T11
and the XGBoost source are unchanged. From the LightGBM 4.7.0 source:

- The wrapper keeps only the model up to the best iteration: `sklearn.py` calls `train` (lines 1171 to 1180) without
  `keep_training_booster` (no occurrence of the name in the file), whose default is `False` (`engine.py` line 116);
  then `engine.py` lines 348 and 349 rebuild the booster from `model_to_string()`, which takes `num_iteration =
  self.best_iteration` when none is given (`basic.py` lines 4704 and 4705); `best_iteration` is set to the stop record's
  best iteration plus one (`engine.py` line 342). So `booster_.current_iteration()` (`basic.py` lines 4353 to 4368)
  gives n_best. The wrapper's own `n_estimators_` and `n_iter_` return the same value (`sklearn.py` lines 1353, 1366).
- The new source counts every round run, the stop round included: the wrapper appends `record_evaluation` to the
  callbacks (`sklearn.py` lines 1168 and 1169; `evals_result_`, lines 1193 and 1376 to 1380); its order is 20
  (`callback.py` line 140) and that of the early-stopping callback 30 (line 289); the engine sorts the after-iteration
  callbacks by order (`engine.py` lines 289 to 292) and calls them in that order after each `update` and evaluation
  (lines 321 to 340), so at the stop round the value is appended (`callback.py` lines 172 to 179) before the stop
  callback raises (lines 435 to 446), and the loop then breaks (`engine.py` lines 341 to 344). The list is cleared and
  started at the first round (`callback.py` lines 165 and 166, 153). With a stop at the 0-based round s, the stop
  condition `iteration − best_iter ≥ stopping_rounds` first holds at s = b + r, so the length is s + 1 = b + r + 1 and
  n_best = b + 1. Without a stop the final-round raise (lines 391 to 403, 447) gives length N_max, as F1-T3 and rule
  L-b need; with no raise at all the loop runs `num_boost_round` = N_max rounds. The return value of `update` (an empty
  tree) is ignored by the engine (line 321), so the list counts rounds run, as XGBoost's `num_boosted_rounds()` does.
- **K2 and K4 stay real checks:** they compare LightGBM's own count with the implementer's recorder and with
  `best_iteration_` and r. They fail if the recorder does not keep the callback's order: a callback object without an
  `order` gets a negative one (`engine.py` lines 270 and 271), runs before `record_evaluation`, and the list then lacks
  the stop round (K2 and K4 fail); they fail if the patience differs from r or the recorded s is wrong. Only the length
  is used; no score is read or kept.

**E2, record-keeping:** §1 item 2 is followed (new content, version 6, OD-P3-129, approval OD-P3-130, commit, §17
row); item 5 (OD-P3-129 decides that no result is affected and nothing is re-run; see PV6-9 (e)); item 6 (N_max, r,
search spaces, learning rate and DEC-060 unchanged; no tuning or performance result exists). The document-control rows,
the §27.2 introduction and item 35, the §28 paragraph and rows follow the pattern of version 5; the §28 row for §26 has
the form of the version 5 row, its basis citing only OD-P3-129, since the STEP 3.2 deviations have no OD-P3 row. The
§26 clause holds for the deviations recorded (PV6-3). Other sections that should change: §27.2 items 25 to 34
(PV6-1); §2 or §27.1 for the label (PV6-2); optionally the first sentence of §26 (PV6-3).

**E3, OD-P3-128:** faithful to R-P1-1 (1) and limited to it, except one sentence left out (PV6-10); form (PV6-4).

**E4, OD-P3-129:** accurate in scope, in its statement of the only change of substance and of §26, "not retroactive",
§1 item 5, the approval row OD-P3-130 and "grants no permission … not a commit approval"; consistent in form with
OD-P3-121 and OD-P3-122. The SHA-256 in OD-P3-129 and in the §17 row (`9b459e3b…fe54c`) equals that of
`protocol-phase-3-v6-draft-02.md`; the §17 row has the form of the rows for versions 4 and 5. Numbering: the highest row
on `main` is OD-P3-127; OD-P3-128 to OD-P3-139 occur nowhere in the protocol or the plan on `main`, and in the contract
only in OD32-15 (line 572), which names OD-P3-128 to OD-P3-130 as this subject; the journal was not checked (outside
the permitted commands). Lines cited and the run-3 link: PV6-2. What OD-P3-130 must hold: §4.

**E5, OD32-16:** conforms to OD-P3-123 items (1) to (6). (1) A written Owner decision (B-P3-1 (a), 00:23; item (3)
of 01:00), an `OD32-n` row with a status line naming it (lines 32 to 34), the clauses and parts named, new text,
reason, procedure. (2) Text added only (the diff has no removed line). (3) Committed on its own before the merge.
(4) It relaxes no control on the Holdout, on leakage or on stop conditions: the merge brings no change under `src/` or
`tests/` (with PV6-5), copies stay path-list copies of `src/`, `tests/` and named configuration files, so M10 and §E
are unchanged; it adds an M1 run at the merge commit and an abort on any conflict or change; it changes no gate result
and no rule on test results. (5) It allows only the merge. (6) Not engaged. Interaction with §F (the Owner's merge;
the implementer's git commands unchanged), §R (the branch carries the merged files, changed only on `main`), M1 (the
merge restores equality), M10, §E and OD32-14 (the merge changes no SHA-256 of an implementer file, so its conditions
still hold at the merge commit) is sound. Numbering follows OD32-15. Robustness and wording: PV6-5, PV6-6.

**E6, OD32-14 against OD-P3-123 item (4): it relaxes no control on the Holdout, on leakage or on stop conditions.**
- *For a relaxation:* the row adds exceptions to a sentence of §G (Holdout boundary, contract line 448), to a §Q
  stop condition (line 481), to the never-read row of §F (line 307) and to the first sentence of the output
  protection (§F.2), so these texts cover fewer reads; the implementer's text may be shown without the mask in commit
  proposals and records.
- *Against:* the §G rule exists because "What a file under `src/` or `tests/` holds is not shown by its name": a file
  may hold never-read content under another name. A file that the implementer created in this STEP holds only text the
  implementer wrote, from sources that hold no data value (protocol "Data" row), each shown in full to the Owner before
  its commit; the SHA-256 recorded at the commit and `git diff --quiet HEAD --` pin the text read to the text seen.
  Reading it back gives the implementer nothing new. Everything the control protects stays under it: every file present
  at the base `4cec8b2`, `src/loading.py`, every copy, the U-3 tests, the never-read list, the output of every test run
  and the tools. The §Q exception covers exactly the reads that §F now allows; a read that fails either condition is
  still a stop. No leakage control (the fitting spy, the column guard, the WOE tests) changes, and the code reaches
  GitHub on the pushed branch anyway, so showing it in records adds no exposure. The Owner's reading (decision sheet
  2026-10-26 draft 15, line 14) matches.
- *The conclusion holds only while* the conditions hold: implementer-created files, read in the repository working
  tree, after their commit, with both conditions met; it lapses for any other file.
- *Reads made under it kept to its conditions*, as recorded: `pha2-record-draft-02.md` §2 (P2-5 to P2-7: SHA-256 equal
  to the Pha 1 commit and exit 0, before the reads of §3) and §3 (the five Pha 1 files, in the working tree only, no
  base file, nothing in a copy, after the commit `3cb3929` of OD32-14); `pha3-record-draft-01.md` §1 (P3-3) and §2
  (no new read); decision sheet 2026-10-27 draft 06, A.3 (a check after an automatic re-attachment). The reviewer
  cannot verify the reads beyond these records (transcripts not read). Wording: PV6-12.

**E7, the order and OD32-17:** the order is right under OD-P3-123 item (3), with the gaps of PV6-9. Lines 43 and 58
of the contract on `main` are confirmed and amended by OD32-17; two more places name version 5 (PV6-7). OD32-17
conforms to items (1), (2), (3), (5) and (6): status line (lines 36 to 38), parts, new text, reason, procedure, text
added only, its own commit after the §17 row and before the merge; its two statements "version 6 does not change §6"
and "keeps the section numbers of version 5" are true (the diff). Item (4): PV6-8. Its Owner-decision cell cites item
(4) of the message of 01:00, whose text is not in the files of this review; it is recorded only through decision sheet
2026-10-27 draft 06, which names O-1 (a) (A.5) and not item (4) itself: not verified.

**E8, statements not supported by items B to D:** OD-P3-129's run-3 link stated as fact and the line 348 citation
(PV6-2); "no run other than the synthetic tests" read literally (PV6-3); "Unchanged: … every test" in OD32-17 (PV6-8).
The other statements checked are supported: the facts of OD-P3-128 (PV6-10), the §26 clause for the deviations
recorded (PV6-3), the reason of OD32-16 (M1, contract line 211), "version 6 does not change §6" and the sketch §2
(callback orders).

## 4. What OD-P3-130 must hold

1. "Protocol version 6 approved by the Owner": the SHA-256 and the line count of the approved file (today
   `9b459e3bd2cc6c97b4073c89ba9f84e9333439df9732859411cb4e1c348fe54c`, 1465 lines; if a draft 03 follows, its values,
   with the SHA-256 in OD-P3-129 and in the §17 row changed to match).
2. The review: PV6, named in advance by OD32-15; this report and every re-check report by committed path under
   `plans/reports/` and SHA-256, as OD-P3-122 cites the PV5 reports.
3. The verdict and the state of each finding PV6-1 to PV6-13: resolved at a re-check, or recorded under OD-P3-107 item
   (7) with the Owner's reading and destination in a confirmed record (OD-P3-108), or an OBSERVATION kept in the report.
4. The status of §27.2 item 35, and of items 25 to 34 if PV6-1 is taken up.
5. The Owner's readings that bear on version 6 (at least PV6-8, and PV6-3 item 2 if the text is kept), or where they
   are recorded.
6. That it approves version 6 only: OD32-16 and OD32-17 take effect by their own approval and commit, and the
   conclusion on OD32-14 is recorded where the Owner decides.
7. "This row is not a commit approval: version 6 is in force only after the Owner's commit, its T5 check and its
   version-register row (§17)", and that it grants no permission.
8. Its source: the Owner's timed message deciding the findings and approving version 6, and its record.

## 5. Verdict

**PASS WITH CONDITIONS.** The change of substance of version 6 is correct under the pinned LightGBM 4.7.0 and keeps K2
and K4 as real checks; nothing else in version 5 changes except the records named; OD32-16 and OD32-14 relax no control
on the Holdout, on leakage or on stop conditions. No finding is MATERIAL and none is marked rule-4. Conditions: before
the commit of step 3 of the sketch, each NON-MATERIAL finding (PV6-1, PV6-2, PV6-3, PV6-5, PV6-7, PV6-8, PV6-9) is
remedied in new drafts or recorded under OD-P3-107 item (7) with the Owner's reading and destination; the reading of
PV6-8 is recorded before the commit of OD32-17; OD-P3-130 holds the content of §4.

## 6. Files read and their SHA-256

Item A (under review), in `/Users/tranhien/CREDIT09-local-drafts/step32-execution/`:

| File | SHA-256 |
|---|---|
| `protocol-phase-3-v6-draft-02.md` | `9b459e3bd2cc6c97b4073c89ba9f84e9333439df9732859411cb4e1c348fe54c` |
| `protocol-phase-3-v6-draft-02.diff` | `1364c892268267a72b21fa8a1944ad83011020509dac24c7551b0f2af228b949` |
| `execution-plan-phase-3-rows-v6-draft-03.md` | `8824ccfcaff153508381303ea807670bd1a5ea904425c5a6cdfdbcd5fe4df64b` |
| `execution-plan-phase-3-rows-v6-draft-03.diff` | `172e6d74febdfc5f16785b7d57322c171d610a4a8341b2f74b4e023d4a4540c7` |
| `execution-contract-step-3-2-amended-od32-16-draft-03.md` | `8ac4910a63afe9c957f095c8948c2532e2fc3995e7789c66f9e3e580aae530f3` |
| `execution-contract-step-3-2-amended-od32-16-draft-03.diff` | `791c9948e929a44ccfafde7d6bc9c5f65c0c7fe52228a8d3d51775dcec53a248` |

Item B (context), same folder:

| File | SHA-256 |
|---|---|
| `execution-contract-step-3-2-amended-od32-17-draft-02.md` | `0c324ce2c68836106e42ae341e8ad032667a1ad251b37aef8dc8f070466732d8` |
| `execution-contract-step-3-2-amended-od32-17-draft-02.diff` | `6d6eaffd22cba9ae3514ecaa13e26eaa6ce10311fa5abd8fecd35bcf4e43a54a` |
| `execution-contract-step-3-2-amended-od32-15-pv6-draft-01.md` | `161cac07f5ab58d6800b93ca53697d9b0c72aa5587de8ce32d2e995e11096b77` |
| `pha3-record-draft-03.md` | `37c67233452d403e18d6fef72e050f567e29cba4ddf870099f8fa144053dc706` |
| `pha3-record-draft-01.md` | `ee2fe411ab92653768b63d2c78eb62f7692a80f0dad63d783d4d0eb172827798` |
| `pha3-code-fix-sketch-draft-03.md` | `56ce1ebfccec48d636447e8a4c25ea5c08ca096c4a68550b25897afd98837005` |
| `pha2-record-draft-01.md` | `3a127d1bf3e0aef8d9f0cc2fb6aca6ae0fbbff1b054b26ded46a508d145f01cb` |
| `pha2-record-draft-02.md` | `f7268d0076eb4726ed900ecee6ba188e364596d921569e38b23188a910888919` |
| `pha2-record-draft-04.md` | `0196f85659a93bd5d526e05b6223160a62b605f506a24493f1dbaf7cf1597ccc` |
| `pha1-record-draft-05.md` | `59ae63701f3389303f680cd3ff9d637facad367462e70df182e1737e71ac96ce` |
| `pha1-record-draft-06.md` | `5792a96d68a85e6d60ff98c0ec6d3dc9dfcf757936e9847bb1a5d0cca6c6e9a9` |
| `decision-sheet-2026-10-27-draft-02.md` | `3b749b4888332770e4c6488c883f1eb61394031350288c2d540b41e2da0cdddd` |
| `decision-sheet-2026-10-27-draft-03.md` | `21c46c55f2bb7351f4b45ee40a17bafb4df3b71681712202304cefe029f6b3fb` |
| `decision-sheet-2026-10-27-draft-06.md` | `39acac463fa566e08bcc5e0ca3c6fafebf46989d194724a5cd5c4aa555a24ddc` |
| `decision-sheet-2026-10-27-draft-07.md` | `1bcd2b0c165ab2793b2788bfacab8fc22b0a2124a7e9bd2b1c657117318453dc` |
| `decision-sheet-2026-10-26-draft-09.md` | `75ed8a8a778860bafd2dd90869ce0103984125b8ab787da74d471f453797e6d4` |
| `decision-sheet-2026-10-26-draft-10.md` | `688df46dfa9fc2e8079cf250b185ce6ca6cadfc135f163e053d97dd724e5bab4` |
| `decision-sheet-2026-10-26-draft-11.md` | `f0e13bc4a4f18af2fb29611b91d4ac240cebd2164bceda76e36f9f735704161f` |
| `decision-sheet-2026-10-26-draft-15.md` | `f09f582aa8b41ec043a2493f26a06a8ef0b0393e8d2f4153ec38a5d22331299e` |

Item C, from `main` (`git show main:<file>`):

| File | SHA-256 | Last commit on `main` |
|---|---|---|
| `plans/260925-roadmap-phase-0-10/protocol-phase-3.md` | `44031120fbdb415cb6c16e360f94b52d51020b4c8bc8fa98b4704bf576b750a9` | `6713df5fdd0cacd518e8ed7eed4d862727b4695e` |
| `plans/260925-roadmap-phase-0-10/execution-plan-phase-3.md` | `d9a7d6015a46d3bb050bb675eb7eed08810bbeed0ce54c4fdcd14d559825b533` | `6d297a5f974afbfa9a052511e63456336e5e5608` |
| `plans/260925-roadmap-phase-0-10/execution-contract-step-3-2.md` | `161cac07f5ab58d6800b93ca53697d9b0c72aa5587de8ce32d2e995e11096b77` | `df7b4867838b511931497abf2a1fc1a317bab49d` |

Item D, for traceability, in `/Users/tranhien/venvs/credit09-py312/lib/python3.12/site-packages/lightgbm/`: `engine.py`
`3dd49260542ce1e5808edb62f4347de208715d3e8901ed2f119cd0b5fecdda0a`; `basic.py`
`e93bc5035d695f5505d32e208e3cdc7c94673c422ff4ecaf6836f964498f82b7`; `callback.py`
`9f3623b5880f2668021ede7fce4ef6ca0b006dd50beaa833a5e7043790ba813b`; `sklearn.py`
`ec64d905151f568c1e2cd288521d7c3abef65326bbe7d78a198d6631021746ed`.

## 7. Limits

- The journal, the review reports in `plans/reports/` and the Owner's messages themselves were not read; the Owner's
  decisions are taken from the decision sheets of item B. Item (4) of the message of 01:00 is not verified (E7).
- The LightGBM C++ side was not read; E1 rests on the Python source and on the documented return of `update`.
- Whether the reads under OD32-14 happened as recorded rests on the records (transcripts are not read).
- One working file was written outside the repository and the drafts folder: a list of the expected SHA-256 values
  of items A and B, in this session's scratchpad, used by `shasum -c`.
- The SHA-256 of this report cannot be written inside it; it is computed after the write and given in the reviewer's
  message to the Owner.
