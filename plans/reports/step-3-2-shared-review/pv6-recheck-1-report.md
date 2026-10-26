# STEP 3.2 — Review PV6, targeted re-check 1 (PV6-R1) (report draft 01)

**Status:** written by the reviewer on 2026-10-27 at 03:31 +07 (`date` before the write: 2026-10-27 03:31:44 +0700), in
the fresh session "Step 3.2 re-check PV6-R1", under OD-P3-107 item (1) and the STEP 3.2 contract §H item 1 as amended
by OD32-15: the first of at most two ordinary re-checks of PV6. Scope: the remedies of PV6-1 to PV6-13 as the Owner
decided them at 02:43 +07 (`decision-sheet-2026-10-27-draft-09.md` A.2 and A.3); every new text of item A, the
consequences of A.7 included; whether any remedy or new text adds a defect, relaxes a control on the Holdout, on
leakage or on stop conditions (OD-P3-123 item (4)), or changes a gate result or a rule on test results. New findings
start at PV6-14. RESOLVED, PARTLY RESOLVED and NOT RESOLVED are the reviewer's assessment; the Owner decides.
Classifications follow OD-P3-107 item (5); rule-4 marks are the reviewer's. This report closes, resolves and downgrades
nothing. Nothing in the repository was written, staged, committed, pushed, merged or switched; no test, no repository
code and no library code was run.

## 1. Checks, sources and one reviewer deviation

| Check | Result (tool output in this session) |
|---|---|
| `wc -l` on `execution-plan-step-3-2.md` and `protocol-phase-3.md`, as a command of its own | `105`, `1453`, last line `1558 total`; no `Σ` |
| SHA-256 of the 29 files of items A and B | all equal to the brief (`shasum -a 256 -c` reading the list from standard input, exit 0; no list file written) |
| `git show main:<file> \| shasum -a 256` for the three files of item C | protocol `44031120…b750a9`, plan `d9a7d601…b533`, contract `161cac07…6b77`: equal to the brief |
| `git log -1 --format=%H main -- <file>` | protocol `6713df5fdd0cacd518e8ed7eed4d862727b4695e`; plan `6d297a5f974afbfa9a052511e63456336e5e5608`; contract `df7b4867838b511931497abf2a1fc1a317bab49d` |
| each of the nine `.diff` files of item A against a fresh `diff -u` of the two files it names (two header lines removed) | eight byte-equal (`cmp` exit 0). `execution-plan-phase-3-rows-v6-draft-04.diff` differs from a fresh `diff -u` only in where the added empty line before `### 16.10` is aligned (hunk `-611,6 +611,13` against `-612,6 +612,13`); applied in memory to the plan on `main`, it gives `execution-plan-phase-3-rows-v6-draft-04.md` exactly |
| line counts (`wc -l`) | protocol v6 draft 03: 1468; rows draft 04: 639; OD32-16 draft 04: 577; OD32-17 draft 03: 583; sketch draft 04: 85 (equal to A.9 where it gives them) |
| library files of item D | SHA-256 equal to the values of the initial report (§7 below); every line that OD-P3-129 cites read |

**Commands run:** `wc`, `shasum`, `date`, `ls` (the report path, absent before the write), and `diff`, `cmp`, `grep`,
`sed`, `awk`, `cut` on the drafts, on the library files and on the output of `git show main:<file>`; one inline Python
script (`python3 -I -c`, reading standard input and two drafts, writing nothing) that applied the plan diff in memory;
`git show main:<exact file>` and `git log -1 --format=%H main -- <exact file>` for the three files of item C.

**Reviewer deviation RD-1.** During the re-check, before the reads of item D, one command also ran
`git -C <repository> show main:plans/260925-roadmap-phase-0-10/execution-plan-step-3-2.md`, piped to `grep`: a
`git show` of a fourth file, outside the git commands the brief allows (item C names three files). It is the committed
STEP 3.2 plan, read only, on `main`; no data file, no file under `src/` or `tests/`, nothing of the never-read list.
It printed two lines: line 14 ("As in the contract §B, items 1 to 9. Protocol version 5 is in force, …") and line 25
(the AG-0 order, "… approval and commit of protocol version 5 with OD-P3-116 to OD-P3-127, T5 check, §17 row →"). No
finding rests on them. The reviewer saw the deviation after the command, told the Owner in the session at once and
continued. Its record is the Owner's decision.

**Authority of sources:** the three texts of item C are committed and authoritative; every file of items A and B is a
draft outside the repository; the files of item D are the installed pinned sources, read and not run.

## 2. State of PV6-1 to PV6-13

| ID | Class (initial review) | State | Main evidence |
|---|---|---|---|
| PV6-1 | NON-MATERIAL | RESOLVED | protocol v6 draft 03 lines 1407 to 1416, 1460; rows draft 04 line 620 |
| PV6-2 | NON-MATERIAL | RESOLVED | protocol v6 draft 03 lines 47, 429 and 430, 1461; rows draft 04 line 620; item D |
| PV6-3 | NON-MATERIAL | RESOLVED (residual window: PV6-16) | protocol v6 draft 03 lines 1324 to 1332, 1462 |
| PV6-4 | OBSERVATION | RESOLVED (see PV6-15) | rows draft 04 lines 615 to 620 |
| PV6-5 | NON-MATERIAL | RESOLVED | OD32-16 draft 04 line 577 |
| PV6-6 | OBSERVATION | RESOLVED (see PV6-17) | OD32-16 draft 04 line 577 |
| PV6-7 | NON-MATERIAL | RESOLVED | OD32-17 draft 03 lines 36 to 39, 583 |
| PV6-8 | NON-MATERIAL | RESOLVED (see PV6-14) | OD32-17 draft 03 line 583; sheet draft 09 lines 38 to 42 |
| PV6-9 | NON-MATERIAL | RESOLVED (see PV6-14, PV6-15, PV6-20) | sketch draft 04 lines 37 to 71 |
| PV6-10 | OBSERVATION | RESOLVED (see PV6-19) | rows draft 04 line 619 |
| PV6-11 | OBSERVATION | RESOLVED | protocol v6 draft 03 lines 1417, 1459 to 1463 |
| PV6-12 | OBSERVATION | RESOLVED | sheet draft 09 lines 43 to 45; sketch draft 04 lines 73 to 85 |
| PV6-13 | OBSERVATION | RESOLVED | sketch draft 04 lines 20 to 27 |

**PV6-1.** Items 25 to 34 read "approved as written in version 5 (OD-P3-122)" (lines 1407 to 1416), the form that
version 5 gave items 14 to 23. Item 25 adds "cases 2 and 3 decided by the Owner under it (OD-P3-128)". The §28 row
(line 1460) cites PV6-1 with the basis OD-P3-122, OD-P3-128, OD-P3-129. OD-P3-129 lists "the statuses of §27.2 items
25 to 34 after the approval of version 5". No "pending approval of version 5" remains in the draft (`grep`); §25
carries no status tied to version 5. The cells now agree with the §27.2 introduction (lines 1377 to 1379).

**PV6-2.** §2 (line 47) adds "or a reading of a pinned library source made in a later STEP and named in its tag with
that STEP and the review that read it (version 6, §9.3)". The §9.3 tag (lines 429 and 430) reads as decided, "[EVIDENCE:
lightgbm 4.7.0 source, read in STEP 3.2 Pha 3 and by the review PV6]", and names the STEP and the review, so the clause
covers it. The clause is general in form but bounded by its conditions (a pinned library source, a later STEP, a tag
naming both) and points to its one use; no other tag of the draft relies on it. The §28 row (line 1461) cites PV6-2.
OD-P3-129 (rows draft 04 line 620) cites every line of A.2, and each holds what OD-P3-129 says (item D, read):
`engine.py` 116 `keep_training_booster: bool = False`; 348 and 349 `if not keep_training_booster:` and
`booster.model_from_string(booster.model_to_string()).free_dataset()`; 289 to 292 the after-iteration callbacks split
off and sorted by `order`; 329 to 344 those callbacks called in that order, then `except callback.EarlyStopException`,
`booster.best_iteration = earlyStopException.best_iteration + 1`, `break`; `basic.py` 4704 and 4705, inside
`model_to_string` (defined at line 4678), `if num_iteration is None: num_iteration = self.best_iteration`;
`callback.py` 140 `self.order = 20` in `_RecordEvaluationCallback` (line 136) and 289 `self.order = 30` in
`_EarlyStoppingCallback` (line 277); `sklearn.py` 1168 and 1169 `evals_result: _EvalResultDict = {}` and
`callbacks.append(record_evaluation(evals_result))`; 1171 to 1180 the call to `train` without
`keep_training_booster` (no occurrence of the name in the file, `grep -c` 0). The link to run 3 is marked "This
explains `[I]` the failed rows of run 3 …"; for the form of the mark see PV6-18.

**PV6-3.** §26 (lines 1324 to 1332) now reads "no run of the PHASE 3 runner (fit, tuning or scoring) under it has taken
place", the words of OD-P3-129 ("No run of the PHASE 3 runner (fit, tuning or scoring) has taken place under version
5"); "recorded in STEP 3.2 before the approval of version 6 (OD-P3-130)"; "no fit, tuning, scoring or test run other
than the synthetic tests". The §28 row (line 1462) cites PV6-3. The clause holds for every process deviation recorded
up to sheet draft 09: those checked by the initial review (the late M1 of Pha 1 and the status times not taken from
`date`, P1-D1, P1-D2, P2-D1, P2-D2, TS-1, TS-2; sheet 2026-10-27 draft 06 A.4 lists them); TS-2 (the rerun of a
drafting script) and P1-D1 and P2-D1 (git commands) are no fit, tuning, scoring or test run, so the gap of the plain
reading is closed; TS-4 (draft 09 A.6: the file names of two folders of `plans/reports/` listed in zsh, one exit status
not measured) involves no data file and no run. TS-3 is recorded as a stop under the rule, not a deviation (sheet
2026-10-27 draft 07 A.3); the clause would hold for it. The bound at the approval closes the open end that the initial
review named; the window between this re-check and OD-P3-130 is PV6-16.

**PV6-4.** The heading "### 16.10 Decisions recorded during STEP 3.2" and the table header (rows draft 04 lines 615
to 618), after §16.9 and before §17, in the form of "### 16.8 Decisions recorded during STEP 3.1" (plan on `main` line
590). Both source cells end "text approved by the Owner at the commit that records this row", the clause of OD-P3-114
and OD-P3-115 (plan on `main` lines 600 and 601); OD-P3-116 to OD-P3-127 cite a timed approval or decision instead.
OD-P3-128 names `docs/evidence/18-phase-3-model-code/`, the evidence folder of contract §0 (line 82) and OD32-5 (line
562). Whether the heading may be committed during the STEP: PV6-15.

**PV6-5.** OD32-16 (line 577): the Owner runs `git merge --no-ff --no-commit main` "on the branch `step-3-2-models`";
before the commit, no conflict, `git -C /Users/tranhien/CREDIT09-SCORING09-PROJECT09 rev-parse MERGE_HEAD` prints the
`main` commit named in the day's decision sheet, and `git -C … diff --cached --quiet HEAD -- src tests` ends with exit
0; "on a conflict, on another `MERGE_HEAD`, or on exit 1 or any other exit of that check, `git merge --abort` is run,
nothing is committed"; after the commit, `git -C … diff --quiet HEAD^1 HEAD -- src tests` must end with exit 0,
"otherwise the work stops for the Owner", then M1; each command, its exit status and its output go into the day's
decision sheet. With `-C` at the root, `src` and `tests` are read from the root wherever the shell stands; `--quiet`
ties the result to the exit status (0 no difference, 1 a difference, any other an error). Paths (a) and (b) of the
initial finding are closed; (c) and (d) are answered. The check after the commit compares the whole merge commit with
its first parent, so a change staged between the check and the commit is caught too. No path to an unnoticed change
under `src/` or `tests/` remains. One residual effect, a false stop and never a false pass: in zsh with
`EXTENDED_GLOB`, an unquoted `HEAD^1` can end with "no matches found" and a non-zero status (draft 09 A.10; PV6-20).

**PV6-6.** OD32-16 has "from the merge commit or a later commit"; "'The merge commit' of §0, §A item 8, §E and M13
still means the merge of the branch into `main` after AG-3, and that merge stays after AG-3"; "the implementer and the
day's decision sheet are told"; the trigger "or a PHASE 3 plan row". Each is as decided, and the four places named use
the term in that sense (contract on `main` lines 80, 162, 297 and 223). Two more places use it: PV6-17.

**PV6-7.** OD32-17 (line 583) names "§A item 3, the part 'protocol v5' of '**Tests on synthetic data only** (STEP 3.2
card; protocol v5)'", which is the text of line 119 on `main`, and "§F, the row 'Git commands', the part '(T5 of
protocol v5; M1)'", the text of line 311; each is read as version 6 "from the version-register row of protocol version
6 (OD-P3-129, OD-P3-130) … with the same section numbers". "Decision rows applied" adds "OD-P3-128 to OD-P3-130 (the
UD-63 neutrality result of STEP 3.2; protocol version 6 and its approval)". The status paragraph (lines 36 to 39)
names the five parts. No general sentence. The other places of the contract on `main` that name version 5 (`grep`):
lines 41, 59, 79, 179 (§B item 2), 194 (AG-0), 460 (§H, PV5) and 544 (U-1) are history or preconditions; lines 65, 66,
106, 109, 125 and 167 point to §6, which version 6 does not change (the diff from version 5 touches only the document
control, §2, §9.3, §26, §27.2 and §28). No place of the contract names §9.3, n_run, K2, K4 or another section that
version 6 changes. No other place needs the same treatment. The STEP 3.2 plan was outside the reads of this re-check
(RD-1).

**PV6-8.** OD32-17 has "Unchanged: … the text of every test, every gate and its result (the LightGBM rows of run 3 of
proof P3-R stay recorded as failed and BLOCKED) …" and "The LightGBM K2 and K4 are computed from the source of n_run of
protocol version 6 §9.3 for the results produced after its version-register row." The Owner's reading (i) is in sheet
draft 09 A.3 (lines 38 to 42), written at 02:57, before the planned commit of OD32-17 (sketch step 9). Against
OD-P3-123: (1) a written Owner decision (item (4) of 01:00, transcribed in draft 09 A.4, with O-1 (a); PV6-7 (a) and
PV6-8 (a) of 02:43, which widen the two parts of item (4) to five), an `OD32-n` row with a status paragraph naming it,
the parts, the new text, the reason and OD-P3-123 as its procedure; (2) text added only (the diff from OD32-16 draft 04
has no removed line); (3) its own commit after the §17 row and before the merge and the code change; (4) under reading
(i), no control on the Holdout, on leakage or on stop conditions is relaxed, no gate result changes (run 3 and M5 at
`c25af0f` stay failed and BLOCKED), and the rule that computes K2 and K4 is changed by the protocol amendment, not by
OD32-17; (5) it allows nothing beyond its row; (6) not engaged. One clause of its reason is inaccurate (PV6-14). The
sheet holding the reading is committed only at AG-1, after step 9; OD-P3-130, committed at step 6, can name where the
reading is recorded (§5 item 2).

**PV6-9.** Sketch draft 04 §3. (a) Step 7 (lines 54 to 58) puts the T5 check of version 6 between its commit (step 6)
and the §17 row (step 8), run by the Owner under `/bin/bash` from the repository root: `git log -1 --format=%H --
<protocol>` prints the commit of step 6; `git show <that commit>:<protocol> | shasum -a 256` prints the SHA-256 of
OD-P3-129 and OD-P3-130; the same `git show` piped to `wc -l` prints the line count; each command, exit status and
output recorded. This traces the commit by its id and hashes the committed file, as T5 requires (OD-P3-55, plan on
`main` line 486; OD-P3-58, line 494), and the order commit, T5, register row is that of protocol §19.14 (6) (protocol
on `main` line 1112). Being the Owner's commands, they are outside contract §F "Git commands", which lists the
implementer's; OD32-17's reading of that row takes effect only from the register row, after step 7 (PV6-14). (b) Step 3
(lines 45 to 48) commits the PV6 report and this report in `plans/reports/step-3-2-shared-review/` as
`pv6-initial-review-report.md` and `pv6-recheck-1-report.md`, byte-equal and checked by SHA-256, before version 6: the
pattern of the PV5 reports that OD-P3-122 cites (plan on `main` line 608); contract §H item 3 (line 475) provides for it
(PV6-15 for §F). (c) Steps 6 and 8 commit from two files, the first without the §17 row (PV6-20 (a)). (d) Step 4: the
OD-P3-108 entries for every PV6 finding recorded under OD-P3-107 item (7), none if every finding is resolved, in line
with OD-P3-107 item (7) and with OD-P3-122, where resolved findings have no entry. (e) Step 11: runs 1, 2 and 3 of
P3-R run again on copy 05 of the fix commit, under a new proof, so that M5 rests on one commit and one protocol
version. The forward reference (f) of the initial report remains (OD32-16, step 5, cites OD-P3-129, step 6): harmless.

**PV6-10.** "The condition does not rest on A.14." stands after the condition and before "This row grants no
permission." (rows draft 04 line 619), where R-P1-1 (1) has it (sheet 2026-10-26 draft 10, line 13). The name: PV6-19.

**PV6-11.** Item 35 (line 1417) cites "STEP 3.2 Pha 3 synthetic tests; lightgbm 4.7.0 source; B-P3-1 (a) (Owner,
2026-10-27 00:23 +07); OD-P3-129". The §28 rows that draft 03 adds or changes cite PV6-1, PV6-2, PV6-3 and PV6-11
(lines 1460 to 1463); the row of the §9.3 change (line 1459), unchanged from draft 02, keeps "—".

**PV6-12.** Draft 09 A.3 (lines 43 to 45) records the reading "the latest commit on the branch that changed the file"
and that each read records both conditions. Sketch §4 (lines 73 to 85), for `src/models/fold_procedure.py` at commit
`c25af0f`: `shasum -a 256` equal to the value recorded at K2 of `c25af0f`, exit 0; `git diff --quiet HEAD --
src/models/fold_procedure.py`, exit 0; the branch and HEAD; under `/bin/bash`, with the expected exit codes stated
first. Both conditions are recorded.

**PV6-13.** Sketch line 23: `n_run = len(inner.evals_result_[EVALUATION_NAMES[LIGHTGBM]][STOPPING_METRIC])`; lines 26
and 27: a missing data-set or metric name raises `KeyError` at once, and S32-b checks it. The expected diff stays
`+3 −1` in one file.

## 3. New findings

| ID | Class | Rule-4 | Where | Finding |
|---|---|---|---|---|
| PV6-14 | NON-MATERIAL | no | OD32-17 draft 03 line 583; sketch draft 04 lines 54 to 62 | OD32-17's reason names the T5 check of version 6, which the amendment cannot reach; who runs T5 is not recorded |
| PV6-15 | NON-MATERIAL | no | rows draft 04 lines 614 to 618 and 629; sketch draft 04 lines 45 to 48, 52 and 53, 59 and 60; contract on `main` line 306 | the plan changes of steps 6 and 8 and the reports of step 3 against contract §F |
| PV6-16 | OBSERVATION | no | protocol v6 draft 03 lines 1326 to 1329 | the §26 clause between this re-check and OD-P3-130 |
| PV6-17 | OBSERVATION | no | OD32-16 draft 04 line 577; contract on `main` lines 199 and 512 | two more places use "the merge commit" or "the merge" |
| PV6-18 | OBSERVATION | no | rows draft 04 line 620 | the `[I]` mark of OD-P3-129 is not defined in the PHASE 3 plan |
| PV6-19 | OBSERVATION | no | rows draft 04 line 619 | the name "A.14" in a PHASE 3 plan row |
| PV6-20 | OBSERVATION | no | sketch draft 04 lines 45 to 67 | robustness of steps 3, 6 to 8 and 10 |

### PV6-14 (NON-MATERIAL): OD32-17 and the T5 check of version 6

- **Where:** `execution-contract-step-3-2-amended-od32-17-draft-03.md` line 583; `pha3-code-fix-sketch-draft-04.md`
  lines 54 to 62.
- **Evidence:** OD32-17's part for §F "Git commands" reads "From the version-register row of protocol version 6
  (OD-P3-129, OD-P3-130), 'protocol v5' here is read as protocol version 6". Its reason (A.7 item 7) reads "… so
  without this amendment the contract would name a protocol no longer in force while M1 compares the protocol with the
  version 6 register row, the T5 check of version 6 is made and the Pha 3 code is changed to version 6 §9.3". The T5
  check of a version comes before its register row (protocol on `main` §19.14 (6), line 1112; OD-P3-58, plan on `main`
  line 494, "the register row is then written"; sketch step 7 before step 8), and OD32-17 is committed after the
  register row (step 9). While the T5 check is made, version 5 is still in force (OD-P3-129: "version 5 stays in force
  until then"). So OD32-17 neither governs nor is needed for the T5 check of version 6, and the clause "the T5 check of
  version 6 is made" in its reason is not accurate. The check works because the sketch gives it to the Owner (step 7),
  whose commands contract §F "Git commands" does not list. OD-P3-58, written for version 1, has the Owner report the
  commit id and the implementer confirm it; the contract's row "Protocol in force" (line 43, "after the Owner's commit
  and T5 check") reads as an Owner's T5 check. No record states which applies to version 6.
- **Not MATERIAL, not rule-4:** no false PASS can follow: M1 at the merge commit (step 11) hashes the protocol on `main`
  and on the branch head against the latest §17 row, whose SHA-256 is the approved value, whoever ran T5; nothing on
  the Holdout, leakage, stop conditions, test results or gates changes.
- **Remedy:** in a new OD32-17 draft, remove "the T5 check of version 6 is made" from the reason, or say that the §F
  part serves a later implementer command under T5 or M1; and the Owner records that the T5 check of version 6 is the
  Owner's (sketch step 7), with the implementer's M1 at step 11 as the independent hash check, or that the implementer
  confirms the T5 output after step 9 with the commands that §F then allows.

### PV6-15 (NON-MATERIAL): the plan changes of steps 6 and 8 and the reports of step 3 against contract §F

- **Where:** `execution-plan-phase-3-rows-v6-draft-04.md` lines 614 to 618 (heading and table header) and line 629
  (§17 row); sketch draft 04 lines 45 to 48, 52 and 53, 59 and 60; contract on `main` line 306 (§F, row "Modify").
- **Evidence:** contract §F "Modify": "on `main`, by the Owner's commits: `execution-plan-phase-3.md` (new `OD-P3-n`
  rows only); the journal …; this contract and its plan (…)". Step 6 commits, with OD-P3-128 to OD-P3-130, the heading
  "### 16.10 Decisions recorded during STEP 3.2" and its table header (PV6-4 (a)); step 8 commits the §17 register row
  of version 6. Neither is an `OD-P3-n` row. For their inclusion: OD-P3-55 (plan line 486) keeps §16 and §17 as the
  parts of the plan that are updated; protocol §1 item 2 makes the register row part of a new version; contract §F
  "Must not modify" allows the protocol "only through an amendment"; M1 compares with "the latest §17 register row";
  OD32-16 speaks of "the PHASE 3 plan rows that record it … or a PHASE 3 plan row". Against: the literal "new `OD-P3-n`
  rows only", and OD-P3-123 item (1), under which a clause approved at AG-0 changes only through an `OD32-n` row. The
  version 5 register row and the heading of §16.9 were committed before the contract was approved (contract line 41,
  "Base"), so there is no precedent within STEP 3.2. Step 3 puts two report files on `main`: contract §H item 3 (line
  475) provides that "the official versions enter `plans/reports/` after the Owner accepts them", while §R.1 (line 511)
  lists only the S32-p and S32-b reports and §F has no row for files created on `main`.
- **Not MATERIAL, not rule-4:** the committed texts admit the reading that a protocol amendment carries its register
  row and that the rows of a new subsection carry its heading; under that reading nothing is breached, and no control on
  the Holdout, leakage or stop conditions, no test result and no gate is affected. The point is that no commit should
  rest on an unstated reading of §F.
- **Remedy:** before step 3 (the reports) and step 6 (the plan), the Owner records the reading, in the day's decision
  sheet and in OD-P3-130 or a confirmed record, that contract §F "Modify" covers, for a protocol amendment made during
  STEP 3.2, its §17 register row and the heading and table header of §16.10 that hold the new rows, and that §H item 3
  covers the PV6 reports in `plans/reports/`; or a new OD32-16 draft, committed at step 5, also names §F "Modify" with
  the two plan additions (step 3 then rests on §H item 3).

### PV6-16 (OBSERVATION): the §26 clause between this re-check and OD-P3-130

- **Where:** `protocol-phase-3-v6-draft-03.md` lines 1326 to 1329.
- **Evidence:** the clause asserts that the process deviations "recorded in STEP 3.2 before the approval of version 6
  (OD-P3-130)" involve no data file and no fit, tuning, scoring or test run other than the synthetic tests. This
  re-check can check those recorded up to sheet draft 09. A deviation recorded between this re-check and OD-P3-130 is
  asserted by a text that no review sees; RD-1 of this report (§1) is one, and it fits the clause (a read on `main` of a
  committed plan file, no data file, no run).
- **Remedy:** OD-P3-130 names the records of process deviations checked up to its approval (the last decision sheet
  before it, RD-1 included) and states that the clause holds for each, as the initial report's remedy for PV6-3
  proposed.

### PV6-17 (OBSERVATION): two more places use "the merge commit" or "the merge"

- **Where:** OD32-16 draft 04 line 577; contract on `main` lines 199 and 512.
- **Evidence:** the sentence of OD32-16 names §0, §A item 8, §E and M13. §C, row AG-4 (line 199, "the suite on the
  copy of the merge commit (M13)") and §R.1, row "Evidence 18 and `docs/18`" (line 512, "reach `main` with the merge")
  use the term in the same sense. Both point to M13 or to the direction of the merge, so the meaning stays clear.
- **Remedy:** add "§C (row AG-4)" and, if wanted, "§R.1" to the list in a new OD32-16 draft; or keep the text with this
  note.

### PV6-18 (OBSERVATION): the `[I]` mark of OD-P3-129

- **Where:** `execution-plan-phase-3-rows-v6-draft-04.md` line 620.
- **Evidence:** "This explains `[I]` the failed rows of run 3 …". The plan's row "Labels" (plan on `main` line 23)
  defines `[LOCKED]`, `[OWNER-DECIDED]`, `[PROPOSED]`, `[PENDING OWNER]`, `[AWAITING EVIDENCE]` and `[UNVERIFIED]`, not
  `[I]`; the contract uses `[I]` (line 263) without defining it either; the meaning "inference" is given in the Pha 3
  record (draft 03 line 45, "I for its link to the rows"). A reader of the plan alone cannot tell that the clause is an
  inference, which was the purpose of the remedy of PV6-2.
- **Remedy:** "This explains, as an inference (`[I]`), the failed rows …", or the plan's own `[UNVERIFIED]`.

### PV6-19 (OBSERVATION): the name "A.14" in a PHASE 3 plan row

- **Where:** `execution-plan-phase-3-rows-v6-draft-04.md` line 619.
- **Evidence:** "The condition does not rest on A.14." The name occurs nowhere in the plan or the protocol on `main`
  (`grep`, exit 1); the contract names "the A.10 and A.14 Owner-only records" (line 307). The source cell of OD-P3-128
  cites decision sheets whose sections are numbered A.1, A.2, …, so the name can be read as an item of one of them. The
  sentence is the Owner's wording, verbatim from R-P1-1 (1).
- **Remedy:** if the Owner wants it: "The condition does not rest on the A.14 Owner-only record (STEP 3.2 contract
  §F)".

### PV6-20 (OBSERVATION): robustness of steps 3, 6 to 8 and 10 of the sketch

- **Where:** `pha3-code-fix-sketch-draft-04.md` lines 45 to 67.
- **Evidence:** (a) steps 6 and 8 commit two files not yet drafted (a rows file without the §17 row and with
  OD-P3-130; a file with only that row); no step checks before each commit that the plan file differs from the plan on
  `main` only by the reviewed rows (rows draft 04 lines 614 to 620, or 629) and OD-P3-130, as step 3 checks the reports
  by SHA-256. (b) Step 7's `git log -1 --format=%H -- <protocol>` uses HEAD, so it prints the commit of step 6 only if
  the Owner's checkout is `main`; `git log -1 --format=%H main -- <protocol>` would not depend on it. (c) Step 10 does
  not name its shell, while step 7 names `/bin/bash`; the zsh effect on `HEAD^1` (draft 09 A.10) gives a false stop.
  (d) Step 3 names two reports; a second re-check would add a third, and the entries of step 4 would follow it.
- **Remedy:** state in the sketch: a recorded `diff` of each plan file against the plan on `main` before steps 6 and 8;
  `main` named in the T5 `git log`; `/bin/bash`, or a quoted `'HEAD^1'`, at step 10; the report list of step 3 taken
  from the last re-check held.

## 4. Consequences (A.7), other new text, A.10, unsupported statements

**A.7, each checked:** (1) the source cells of OD-P3-128 (PV6-4 (a), PV6-10 (a)), OD-P3-129 (PV6-1 (a) to PV6-4 (a),
PV6-11 (a)), OD32-16 (PV6-5 (a), PV6-6 (a)) and OD32-17 (PV6-7 (a), PV6-8 (a), "the review PV6 and its re-check") cite
the message of 02:43 and draft 09: correct, within the decisions. (2) The §28 paragraph (lines 1428 and 1429, "before
its approval") and OD-P3-129 ("before the approval of version 6 (OD-P3-130)"): correct. (3) The cause and the sentence
on the new source in OD-P3-129: correct against item D (PV6-2). (4) The list of changed sections: complete against the
diff from version 5 (document control rows, §2, §9.3, §26, §27.2 introduction and items 25 to 35, §28 paragraph and
rows). (5) The basis cells of the two new §28 rows: correct. (6) OD32-16 "on the branch `step-3-2-models`", the
`MERGE_HEAD` command, "the work stops for the Owner": correct (PV6-5). (7) OD32-17: the status paragraph and "or do not
list the rows of version 6" correct; "the T5 check of version 6 is made": PV6-14. (8) The sketch: T5 commands marked
`[PROPOSED]`, reports byte-equal, step 4 empty when every finding is resolved: correct; PV6-20. (9) The diff files: §1.

**Other new text:** draft 09 A.4 (item (4) of 01:00, transcribed) cannot be checked against the Owner's message, which
is not in the files; its content agrees with what the initial review read in OD32-17 draft 02 (two places, the commit
after the §17 row and before the merge, §B item 2 and AG-0 unchanged). A.1, A.5, A.6, A.8 and A.9 agree with the files
(the SHA-256 values of A.9 verified). A.10: items 1, 2 and 4 need no change, in the reviewer's view; item 3 is PV6-20
(c).

**Statements not supported by items B to D:** one, the reason clause of OD32-17 (PV6-14). Every other statement
checked is supported. No remedy or new text relaxes a control on the Holdout, on leakage or on stop conditions, or
changes a gate result or a rule on test results: the one change to how a test result is computed is the protocol
amendment of §9.3, read under the Owner's reading (i), with run 3 and M5 at `c25af0f` unchanged.

## 5. What OD-P3-130 must hold, besides §4 of the initial report

1. The SHA-256 and the line count of the approved file (today protocol v6 draft 03,
   `7ae0707f895f39dee4e4ec8e5c3b92bafac28c6c583750fa7875205f65490fb3`, 1468 lines; a later draft changes them, with
   OD-P3-129 and the §17 row).
2. Where the Owner's readings on PV6-8 (i) and PV6-12 are recorded (sheet 2026-10-27 draft 09 A.3), so that they are
   in a committed record before OD32-17 (step 9); and any reading taken on PV6-14 and PV6-15.
3. The records of process deviations checked for §26 up to its approval, RD-1 included (PV6-16).
4. The initial report and this report by committed path and SHA-256 (sketch step 3), with the state of each finding
   PV6-1 to PV6-20.

## 6. Verdict

**PASS WITH CONDITIONS.** Each remedy of PV6-1 to PV6-13 is applied as the Owner decided and resolves its finding, in
the reviewer's assessment. No new finding is MATERIAL and none is marked rule-4. No remedy or new text relaxes a
control on the Holdout, on leakage or on stop conditions, or changes a gate result or a rule on test results.
Conditions: PV6-14 and PV6-15 (NON-MATERIAL) are each, before the step they affect (step 3 or 6 for PV6-15, step 9 for
PV6-14), remedied in new drafts, which a second and last ordinary re-check would check (OD-P3-107 item (1)), or
recorded under OD-P3-107 item (7) with the Owner's reading and destination in a confirmed record (sketch step 4);
OD-P3-130 holds §5 above and §4 of the initial report. The OBSERVATIONs PV6-16 to PV6-20 are recorded in this report.

## 7. Files read and their SHA-256

Item A (under re-check), in `/Users/tranhien/CREDIT09-local-drafts/step32-execution/`:

| File | SHA-256 |
|---|---|
| `protocol-phase-3-v6-draft-03.md` | `7ae0707f895f39dee4e4ec8e5c3b92bafac28c6c583750fa7875205f65490fb3` |
| `protocol-phase-3-v6-draft-03.diff` | `2ee565fff443a1ceb1612818287e606ad7be309c72d0ee7dedf045939067e627` |
| `protocol-phase-3-v6-draft-03-from-draft-02.diff` | `efea6a3428705d8b9d984ebefed35801583ca4391b192630aa4e475ab7b933a6` |
| `execution-plan-phase-3-rows-v6-draft-04.md` | `a356f80bbdf4132ae5d66ebfbe12b438b0aa26dff02223daf9bc78275f7f225a` |
| `execution-plan-phase-3-rows-v6-draft-04.diff` | `b002d2e7abe423aee6fb261ea8ff32e4b15aabe09c842af3c62b4cc1727eeca9` |
| `execution-plan-phase-3-rows-v6-draft-04-from-draft-03.diff` | `0e667fe0b78e55447b2dbef4655383a7dc047535c527ccc70b1815134a36086e` |
| `execution-contract-step-3-2-amended-od32-16-draft-04.md` | `c1507ec323b6c03c7cb7cec11e1884d66f75048383034cca7751d3fd4e4dffdd` |
| `execution-contract-step-3-2-amended-od32-16-draft-04.diff` | `93dc178bc9257fd84e1cb2a4fb8a4add77b37d2b433e112c521ace525ba83909` |
| `execution-contract-step-3-2-amended-od32-16-draft-04-from-draft-03.diff` | `59c105964c08a82fb0faf7fb6a42040734522c76233aa16004debc53b9da7805` |
| `execution-contract-step-3-2-amended-od32-17-draft-03.md` | `ec63fc241d07abf810a2f02ff84aa327177199678278a9621de901bf1430eb76` |
| `execution-contract-step-3-2-amended-od32-17-draft-03.diff` | `3fd669935fa87c273fc346211b81b4f4f9978a7f519c6e67562628c92f895c4d` |
| `execution-contract-step-3-2-amended-od32-17-draft-03-from-draft-02.diff` | `beebb13c9f0d7b7243b15b302def5704356892eb6e6bc410ccead959a0f649ec` |
| `pha3-code-fix-sketch-draft-04.md` | `1188b39ff9c3c9a315366bb570051e78293b759aa09264018c32a983440d3cbe` |
| `decision-sheet-2026-10-27-draft-09.md` | `ef1b0d3a5b03de8efaa879aa675970780dd54787b0f8729296f0ce6730bb215b` |

Item B (context), same folder; the four reviewed drafts marked "diff" were read through `diff` and `cmp` only:

| File | SHA-256 |
|---|---|
| `pv6-review-report-draft-01.md` | `c506efd2214b422db5200c9d81d099d531a8ebb04059e7d8822f952a1eb5e5a1` |
| `review-prompt-pv6-draft-05.md` | `41414784957afc9fd6373294193a3e1d184033dd94008a6125f39259ee32a35b` |
| `protocol-phase-3-v6-draft-02.md` (diff) | `9b459e3bd2cc6c97b4073c89ba9f84e9333439df9732859411cb4e1c348fe54c` |
| `execution-plan-phase-3-rows-v6-draft-03.md` (diff) | `8824ccfcaff153508381303ea807670bd1a5ea904425c5a6cdfdbcd5fe4df64b` |
| `execution-contract-step-3-2-amended-od32-16-draft-03.md` (diff) | `8ac4910a63afe9c957f095c8948c2532e2fc3995e7789c66f9e3e580aae530f3` |
| `execution-contract-step-3-2-amended-od32-17-draft-02.md` (diff) | `0c324ce2c68836106e42ae341e8ad032667a1ad251b37aef8dc8f070466732d8` |
| `pha3-code-fix-sketch-draft-03.md` | `56ce1ebfccec48d636447e8a4c25ea5c08ca096c4a68550b25897afd98837005` |
| `pha3-record-draft-03.md` | `37c67233452d403e18d6fef72e050f567e29cba4ddf870099f8fa144053dc706` |
| `decision-sheet-2026-10-26-draft-10.md` | `688df46dfa9fc2e8079cf250b185ce6ca6cadfc135f163e053d97dd724e5bab4` |
| `decision-sheet-2026-10-26-draft-15.md` | `f09f582aa8b41ec043a2493f26a06a8ef0b0393e8d2f4153ec38a5d22331299e` |
| `decision-sheet-2026-10-27-draft-02.md` | `3b749b4888332770e4c6488c883f1eb61394031350288c2d540b41e2da0cdddd` |
| `decision-sheet-2026-10-27-draft-06.md` | `39acac463fa566e08bcc5e0ca3c6fafebf46989d194724a5cd5c4aa555a24ddc` |
| `decision-sheet-2026-10-27-draft-07.md` | `1bcd2b0c165ab2793b2788bfacab8fc22b0a2124a7e9bd2b1c657117318453dc` |
| `decision-sheet-2026-10-27-draft-08.md` | `65d1c99573da7b213ec50993ce575cf8958cc96d842edefea24fc1858865f136` |

Hashed and not opened: `pha1-record-draft-05.md`
(`59ae63701f3389303f680cd3ff9d637facad367462e70df182e1737e71ac96ce`); OD-P3-128 is unchanged from the reviewed text
except the sentence of PV6-10, checked against sheet 2026-10-26 draft 10.

Item C, from `main` (`git show main:<file>`):

| File | SHA-256 | Last commit on `main` |
|---|---|---|
| `plans/260925-roadmap-phase-0-10/protocol-phase-3.md` | `44031120fbdb415cb6c16e360f94b52d51020b4c8bc8fa98b4704bf576b750a9` | `6713df5fdd0cacd518e8ed7eed4d862727b4695e` |
| `plans/260925-roadmap-phase-0-10/execution-plan-phase-3.md` | `d9a7d6015a46d3bb050bb675eb7eed08810bbeed0ce54c4fdcd14d559825b533` | `6d297a5f974afbfa9a052511e63456336e5e5608` |
| `plans/260925-roadmap-phase-0-10/execution-contract-step-3-2.md` | `161cac07f5ab58d6800b93ca53697d9b0c72aa5587de8ce32d2e995e11096b77` | `df7b4867838b511931497abf2a1fc1a317bab49d` |

Item D, for traceability, in `/Users/tranhien/venvs/credit09-py312/lib/python3.12/site-packages/lightgbm/`:
`engine.py` `3dd49260542ce1e5808edb62f4347de208715d3e8901ed2f119cd0b5fecdda0a`; `basic.py`
`e93bc5035d695f5505d32e208e3cdc7c94673c422ff4ecaf6836f964498f82b7`; `callback.py`
`9f3623b5880f2668021ede7fce4ef6ca0b006dd50beaa833a5e7043790ba813b`; `sklearn.py`
`ec64d905151f568c1e2cd288521d7c3abef65326bbe7d78a198d6631021746ed`.

## 8. Limits

- The Owner's messages, the journal, `plans/reports/`, session transcripts and shell history were not read; the
  Owner's decisions are taken from the decision sheets. The transcription of item (4) of 01:00 (draft 09 A.4) is not
  verified against the message.
- The Pha 1 and Pha 2 records that hold the deviations before sheet draft 06 are not in item B; the check of §26 for
  them rests on the initial report and on sheet 2026-10-27 draft 06 A.4.
- The LightGBM C++ side was not read; the reading rests on the Python source.
- The harness saved the output of one `git show main:` command on the PHASE 3 plan to a file of this session's
  tool-results folder, which the reviewer read back: the output of its own command, not a transcript. No working file
  was written; the report is the only new file.
- RD-1 (§1).
- The SHA-256 of this report cannot be written inside it; it is computed after the write and given in the reviewer's
  message to the Owner.
