# Review S33-a: initial independent review of the STEP 3.3 contract, plan and rows (report draft 01)

**Status:** reviewer's report, no authority; written in a fresh session on 2026-10-31, `date` before the write:
23:55:29 +07. Subject S33-a under OD-P3-107 item (1): the STEP 3.3 execution contract draft 05, its plan draft 05 and
the PHASE 3 rows draft 05 (OD-P3-133 to OD-P3-136 and the UD-71 frame). This is the initial review. The reviewer
reviews only: nothing was edited, staged, committed, pushed, merged or switched; no test, repository code or library
was run; no network access. Findings are classified under OD-P3-107 item (5); the rule-4 marks are the reviewer's.

## 1. Subject, verdict and findings

**Verdict: FAIL.** Three MATERIAL rule-4 findings (S33a-1 to S33a-3) and two further MATERIAL findings (S33a-4,
S33a-5) are open; eleven NON-MATERIAL findings and four OBSERVATIONS. Every `[V7]` reference holds against the
committed version 7 (F.2: no finding).

| ID | Class | Rule-4 | Where (draft 05 line) | Short statement |
|---|---|---|---|---|
| S33a-1 | MATERIAL | yes | contract 53, 262, 334-337, 344-345; rows 35; plan 46 | the UD-71 read path and identifier check misstate the committed runner; the reference identifier set has no source |
| S33a-2 | MATERIAL | yes | contract 65, 253, 296-308, 466 | "run records" in the backed-up drafts folder; the C33-Q25 (a) clause on `artifacts/` dropped |
| S33a-3 | MATERIAL | yes | contract 213, 188 | M10 can PASS on a halted stage 1 and on an "undecided"/"judged" wording |
| S33a-4 | MATERIAL | no (the Owner may mark it) | contract 74-131 (§A items 1, 2, 4) | no code item for the timing-run launcher, its stage split and the single timing record the scorer reads |
| S33a-5 | MATERIAL | no (the Owner may mark it) | contract 97-99, 283; rows 35 | O-5 relies on a means that cannot show a return form |
| S33a-6 | NON-MATERIAL | no | contract 302, 320 | the time bands stop at the 2-hour timeout; stage times and the stage-2 projection exceed it |
| S33a-7 | NON-MATERIAL | no | contract 192, 219, 425 | M16 requires the record-only commit that AG-4 allows |
| S33a-8 | NON-MATERIAL | no | contract 142, 208 | M5 "exactly the set" against §A item 6 "a test of the set that passes is reported" |
| S33a-9 | NON-MATERIAL | no | contract 48, 204, 211, 240-241 | "run on that commit"; no code-identity check before each run launch; M1 after the merge |
| S33a-10 | NON-MATERIAL | no | contract 90-91 | the storage check runs once after the last fold-job; §A 1.4 does not move it |
| S33a-11 | NON-MATERIAL | no | contract 111-117 | the scorer still refuses every `RUN: <run_id>` approval |
| S33a-12 | NON-MATERIAL | no | contract 95-96, 106-108 | O-2 per-fold records: which run writes them, against the allowed-file rule |
| S33a-13 | NON-MATERIAL | no | rows 20, 21 | OD-P3-133 (5) and OD-P3-134 (4) drop the explicit word of OD-P3-114 and OD-P3-123 |
| S33a-14 | NON-MATERIAL | no | contract 84-89, 100-104, 418-420 | commit point of the `OD33-n` acceptance row of a UD-63 case not fixed |
| S33a-15 | NON-MATERIAL | no | contract 74-78, 118-119, 156-159 | two carried items without destination: OD32-38 protocol wording; PV7-15 (a) row C reading |
| S33a-16 | NON-MATERIAL | no | contract 120-122, 143-146 | the budget proposal's o_s,m and o_t,m have no source in a timing run |
| S33a-17 | OBSERVATION | no | contract 1, 3-17, 34, 435, 444, 460; plan 1, 3-8, 100-101; rows 1, 3-4 | stale draft numbers and statements not supported by items B and C |
| S33a-18 | OBSERVATION | no | contract 75-78, 252 | S8 check-5 clause of OD-P3-131 item (1) not stated; no path for an existing test whose expectation version 7 changes |
| S33a-19 | OBSERVATION | no | rows 22 | OD-P3-135 names S33-a in a row that takes effect after S33-a |
| S33a-20 | OBSERVATION | no | contract 184-192, 451 | levers by reference with the Pha table's old numbering; AG gates without verifier and failure columns |

## 2. Checks before the review

- First command, run alone: `wc -l` of the PHASE 3 plan and the protocol: 648, 1586, last line `total` (no `Σ`).
- SHA-256 of every file of items A and B: each equal to the prompt's value (exit 0).
- Item C, each by `git show main:<exact file>` into the session's temporary folder, then `shasum -a 256`: each equal to
  the prompt's value (every exit 0). `git log -1 --format=%H main -- <file>`: protocol `6e5fa7a3…194d`; PHASE 3 plan
  `69a456ae…d506`; STEP 3.2 contract and plan `4763078e…452a`; `docs/18` `7d04ff90…4519`; S32-b report `ed288a1d…57c`;
  `fold_procedure.py` `1dd8c139…399f`; `runner.py` `5c4db9df…d652`; `scorer.py` and `artifacts.py` `011030de…4f86`;
  `pipeline_onehot.py` `1cc56c55…042fcf2d`.
- Searches only with `grep -F` (once) and `/usr/bin/python3 -I`, no repetition bound; every exit status as stated.

## 3. Method and limits

Read in full: the three drafts under review; the Pha table; decision sheets C33 drafts 01 to 06; the STEP 3.2 contract
(rows OD32-13, OD32-14, OD32-31, OD32-38, OD32-44, OD32-50 in full; lines 1 to 579 of the file); `docs/18`; protocol
§1, §6.2, §6.4, §9.6, §10.3, §10.5, §12, §13, §17 to §19, §21.1 to §21.4, §21.7, §22, §23, §25; PHASE 3 plan lines 1
to 329 and §16.9 to §17, and rows OD-P3-3, -12, -22, -29, -40 to -42, -46, -48, -53, -54, -59, -104, -107, -108.
Read in part: the brainstorm (lines 60 to 198); the options draft §9 to §11; PV7 report §4 PV7-6 to PV7-15; PV7-R1
report §5; the S32-b report §4 and §5; the five code files by targeted reads (line ranges cited in the findings). The
STEP 3.2 plan was hashed and not read. Not read: decision sheets C33 drafts 07 and 08 (outside item B; see §7).

## 4. Outcome by item of F

| F | Outcome |
|---|---|
| 1 Coverage | Pha 0 to 12 of the Pha table present, merged as C33-Q2 (b) decided (plan §3). C33-Q1 to C33-Q25 and the decisions of about 21:45 +07 each carried, but: C33-Q25 (a) lost a clause (S33a-2); C33-Q8 (a) rests on premises the committed code contradicts (S33a-1, S33a-5); C33-Q19 (a) edges incomplete (S33a-6); one Pha-table output dropped (S33a-15) |
| 2 `[V7]` references | every tagged reference checked against the committed file (SHA-256 equal to draft 04): §1, §6.2, §6.4, §9.6, §10.3, §10.5, §13, §17.2, §17.3, §17.5, §17.6 row 1, §18.1, §18.3, §18.4, §19 header, §19.1 to §19.14, §21.1 to §21.4, §22, §23, §25 UD-71: section, wording and rule hold. No finding |
| 3 Code items | OD-P3-131 (1), (2), (4), (5), (7): items 1.1, 1.2, 1.4, 1.5, 1.3; OD32-31: UD-63 clause 1.3, O-1 2.1, O-2 and O-3 1.6, O-4 2.2, O-5 1.7 (S33a-5); OD32-38 P7-BN (a): 2.4 (protocol wording option: S33a-15); OD32-44: S32b-1 1.4 (S33a-10), S32b-2 2.1, S32b-3 §A 10; OD-P3-104: 2.3 (S33a-11); PV7-8 1.5, 2.5; PV7-15 (c) 1.1, (a) dropped (S33a-15); PV7-17 1.1. Missing: the timing-run launcher (S33a-4) |
| 4 Stops | §19.13, §17.2 (AQ-1) and §6.2 carried into §Q and §D, none relaxed; the decision path of C33-Q23 (a) present with its effect on a new U scoring run and its approval row; M10 wording (S33a-3); acceptance-row timing (S33a-14) |
| 5 First Development read | S33a-1, S33a-5; no fit before the row: held (M9, G-R) |
| 6 Numbers | §F.2 item 8 and §F.3 match §22, §19.5, §19.12 and UD-70 except the band range (S33a-6); PV7-20 recorded; no committed record named to hold an absolute value, except the risk of S33a-2; the U metrics go to the Owner, evidence 19 by the Owner's decision at AG-3 |
| 7 Known failures | the set and its sources match `docs/18` "Full suite (M9)", OD32-50 and the options draft §9; no test edited, skipped or marked; M5 wording (S33a-8); S33a-18 |
| 8 Runs | §19.14 order kept; stage 2 by permission; merged commit (S33a-9); approval row and check, the marker within step 9, the cross-version statement: present; S33a-4, S33a-11 |
| 9 Data boundary | §E, §F, §G follow STEP 3.2; Owner's runs; never-read list complete; C33-Q16 (a) conditions as OD32-14; S33a-1, S33a-2 |
| 10 Rows | OD-P3-133 to OD-P3-136 free and contiguous at `main` (highest OD-P3 number 132 in the plan and the protocol; `OD33-` absent from the plan, the protocol, the STEP 3.2 contract and plan and `docs/18`); text against OD-P3-114, -115, -123: S33a-13, S33a-19 |
| 11 Gates | M1 to M16 each with PASS, verifier, failure outcome and point; no gate a commit approval; closure order kept; S33a-3, S33a-7, S33a-8, S33a-20 |
| 12 §R, §R.1 | as the STEP 3.2 contract and OD-P3-48, -53, -59; merge at AG-1; evidence 19 written on `main` after the merge, committed in the Pha 10 docs commit; S33a-14 |
| 13 §T and option B | Pha 0 to 5: 25.5 to 34.5 h, Pha 0 to 10: 41 to 55.5 h, sums correct; the merged Pha 1 keeps the tests, gates and stops of the three code Pha; S33a-15, S33a-20 |
| 14 Support | S33a-17 |

## 5. Findings

### S33a-1 — MATERIAL, rule-4 (data protection): read path, identifier check and its reference set

- **Where:** contract §0 row "Content of the UD-71 row" (line 53), §F "Must not read or open, by anyone of this STEP
  other than the fold-job child through `splits.load_development`" (line 262), §F.4 rows "Read path", "Identifier
  check", "Who reads" (lines 334-337), §G (lines 344-345); rows draft UD-71 frame (line 35); plan Pha 3 (line 46).
- **Evidence (committed code, `runner.py` at `main`):** module docstring lines 11-12: "A fit run takes its Development
  rows from one call of ``splits.load_development``; the rows are checked against their assumed form and the
  identifier check before any fold-job starts." `load_development_rows` (lines 270-303) calls it in the orchestrating
  process; line 280: "Imported here so that a fold-job child, which receives its rows from the parent, never imports
  it." The children receive rows through a pipe (`run_fold_job`, lines 797-852). So the reader is the parent process,
  once per run, and the identifier check runs once per run before any fold-job, not "in every fold-job" by the child.
  PHASE 3 plan §11 item 2, which §F.4 cites, says "the runner calls `splits.load_development` only"; it names no child.
- **Evidence (reference set):** the check compares the loaded identifiers with an argument `feature_table_identifiers`
  ("the Development identifiers of the feature table", lines 195-216, 290-293) supplied by the caller. No item of the
  contract, the plan or the UD-71 frame says where that set comes from or by which read. A source that reads the key
  column of the feature table is a second read of `data/` outside the registered read path, and that column also holds
  the identifiers of the sealed part, whose count is protected by §22.
- **Origin:** the "child" premise is in the brainstorm §6 item 5, the Pha table §5 and C33-Q8 (a) as the Owner approved
  it; the committed STEP 3.2 code is the authority on what the runner does.
- **Why MATERIAL and rule-4:** the UD-71 row is the registered decision that authorizes the first Development read; as
  drafted it would register a read path and a check location that the code does not have, and leave open a read that
  can touch protected identifiers.
- **Remedy (the Owner decides, C33-Q8 (a) being the Owner's):** (A) keep the code: the UD-71 frame, §F, §F.4 and §G say
  the parent process of the run, launched by the Owner, calls `splits.load_development` once per run; the identifier
  check runs there before any fold-job; the children receive rows by pipe and never import `splits`; or (B) change the
  code so that each child loads and checks (a larger change of the reviewed STEP 3.2 design, more reads of `data/`).
  In either case the contract names the source of the reference identifier set and shows that obtaining it reads
  nothing outside the registered path (for example a pinned record already in evidence), or the Owner decides the read.

### S33a-2 — MATERIAL, rule-4 (data protection): "run records" in the backed-up drafts folder

- **Where:** contract §0 row "Branch, copy root, run-record folder…" (line 65: "run records and day's decision sheets in
  `~/CREDIT09-local-drafts/step33-execution/`"); §F row "Create (outside the repository)" (line 253: "the proofs, the
  day's decision sheets and the run records in the run-record folder of §0"); §F.2 item 8 (lines 296-308: "The absolute
  values stay in the untracked run records, for the Owner"); U-7 (line 466).
- **Evidence:** C33-Q25 (a), as the Owner answered it (sheet draft 04 line 75): the run-record folder holds "proofs, day's
  decision sheets, the report tool's outputs in published forms" and "nothing of `artifacts/` is ever copied there";
  U-7 of draft 05 keeps the backup and drops that clause. The same words "run records" name the untracked files under
  `artifacts/` that hold absolute values (§F.2 item 8) and files the contract creates in the drafts folder, which is
  backed up to the remote backup repository (U-7). Read together, the contract allows absolute run values in a
  backed-up folder.
- **Why MATERIAL and rule-4:** an Owner decision not fully carried, on a control that keeps Development counts and
  absolute measurements out of a remote copy.
- **Remedy:** carry C33-Q25 (a) verbatim into U-7 and §F; rename the folder's content ("STEP 3.3 records": proofs, day's
  decision sheets, report-tool outputs) and keep "run records" only for `artifacts/phase3/step-3-3/<run_id>/`; add to
  §Q a stop on any file of `artifacts/` found in the drafts folder.

### S33a-3 — MATERIAL, rule-4 (false PASS): the PASS condition of M10

- **Where:** contract §D M10 (line 213); G-a (line 188).
- **Evidence:** M10 PASS when "the 15 fold-jobs completed, or the first stop of protocol §19.13 recorded with the run
  halted; the U against U re-run comparison EQUAL, or judged under §17.5 at `1e-15`; … no LR-branch fold-job in UD-63
  case 2 or 3 undecided". Protocol §19.13: "After a stop: record, BLOCKED, Owner decision"; §19.5: stage 2 is "the 40
  remaining U and pilot jobs", which presumes all 15; §17.5: a difference within the tolerance on real data that is
  unexplained is BLOCKED, so "judged" is not a PASS; contract §A item 1.3: an accepted UD-63 case leads to a new run of
  the whole stage, so a run with a "decided" case is never the one that passes. As written, a stage 1 halted by a stop
  after its re-run pairs can be recorded PASS and lead to G-a. The Pha table M10 (line 40) has the same text, labelled
  `[PROPOSED]`.
- **Remedy:** M10 PASS only when all 15 fold-jobs completed with no stop of §19.13; every U against U pair EQUAL, or
  within `1e-15` and not BLOCKED under §17.5; `storage_violations` empty; no LR-branch fold-job in case 2 or 3 outside
  the accepted-case list of item 1.8; the gate report in the forms of §F.3. A halted stage 1 makes M10 BLOCKED and goes
  to the Owner.

### S33a-4 — MATERIAL, not marked rule-4: no code item for the timing-run launcher and its timing record

- **Where:** contract §A items 1, 2 and 4 (lines 74-131); plan Pha 1 (line 44).
- **Evidence:** `runner.py` has no command-line entry (no `main`, `argparse` or `__main__`; the only entry is the child
  bootstrap, lines 127-128). `run_fold_jobs` (lines 866-944) creates a new run directory per call
  (`mkdir(parents=True, exist_ok=False)`, line 893) and writes one manifest. The scorer reads one timing manifest:
  `timing_evidence_complete` requires the 40 stage-2 jobs and the 25 U-job hashes in it (lines 251-273),
  `compare_u_hashes` takes one (lines 288-319), and `main` takes one `--timing-run-directory` (lines 521-533). A run that
  stops after stage 1 (§19.5) and a stage 2 launched later, or a stage relaunched under C33-Q23 (a), therefore give
  two or more manifests that the approval check cannot accept; one call with all 55 jobs would not stop at G-a.
  §A item 2.2 names only the U scoring launcher (O-4). The caller's inputs are also unnamed: the split file path, the
  reference identifiers (S33a-1), the evidence-16 pin, the re-run tolerance `1e-15` (`run_fold_jobs` defaults to 0),
  the accepted-case list, and the `cross_version_change` input of the U scoring comparison.
- **Why MATERIAL:** the registered two-stage design with gate G-a (OD-P3-22; §19.5) and the U scoring approval check
  cannot both be met by the code the contract plans; a launcher written outside Pha 1 would escape the tests and S33-c.
- **Remedy:** add to Pha 1 a launcher command (in `runner.py`) for stage 1, stage 2 and a relaunch, with a defined
  timing record across runs that the scorer reads (or a scorer change), each input named with its source, tests on
  synthetic data, and S33-c scope.

### S33a-5 — MATERIAL, not marked rule-4: the means of O-5

- **Where:** contract §A item 1.7 (lines 97-99); §F.1 L-4 (line 283, "the signature through Q-4"); rows UD-71 frame
  (line 35, "confirmed at STEP 3.3 Pha 1 (O-5, <record>)").
- **Evidence:** OD32-14 (STEP 3.2 contract): "the structure view of §F.2 does not show the names or the signatures of
  functions and classes"; its module-level mode shows "module-level statements only, never a function or method body"
  (§F.2 item 1). Q-4 of the fixed list asks whether `splits.load_development` and `access_scan` "accept the arguments
  that the new code passes"; no question asks for a return form. Neither means can confirm a return form, which C33-Q8
  (a) and §A 1.7 rely on. Mitigation present in the code: `development_form_problems` (`runner.py` lines 232-267)
  checks the assumed form right after the call and blocks (lines 284-288), so a wrong form fails closed; it does not
  confirm the form "before its first real call" (OD32-31).
- **Remedy (the Owner decides):** add a fixed yes-or-no question (for example Q-7, the return form as the proof writes
  it) answered by the Owner, or record that O-5 is settled by the runtime form check with the Owner's acceptance, and
  word the UD-71 frame accordingly.

### S33a-6 — NON-MATERIAL: the time bands end at the fold-job timeout

- **Where:** §F.3 row "fold-job and stage times" (line 320); §F.2 item 8 "the stage-2 projection … in bands" (line 302).
- **Evidence:** the last bands are "64 minutes up to the 2-hour timeout; the timeout reached". A stage time and the
  stage-2 projection Σ_m 4 × (t_U,0,m + t_P,0,m) of §19.5 exceed two hours by the plan's own estimate (Pha 5 compute
  6–24 h); they then have no band, or fall into a band labelled as a timeout. Nothing leaks if the tool refuses, but the
  published form of the quantities UD-70 asks to band is undefined.
- **Remedy (C33-Q19 (a) is the Owner's):** a band set for stage times and the projection above two hours (for example
  doubling bands in hours), or a statement that stage times are published only as ratios.

### S33a-7 — NON-MATERIAL: M16 and AG-4

- **Where:** AG-4 (line 192), M16 (line 219), §R.1 closure row (line 425).
- **Evidence:** M16 PASS needs "the record-only commit"; AG-4 needs M16 and "Allows: the commit proposal of the closure
  record", which is that commit. The STEP 3.2 contract's AG-4 did not include the closure commit in its gate.
- **Remedy:** M16 PASS on the docs commit, the final run under §A item 6, M8 and the seal checks at closure; AG-4 then
  allows the record-only commit.

### S33a-8 — NON-MATERIAL: M5 against the known-failure rule

- **Where:** §A item 6 (line 142: "a test of the set that passes is reported"); M5 (line 208: "the failed tests are
  exactly the set of §A item 6").
- **Remedy:** M5 PASS when no test outside the set fails and T, W and LH pass; a test of the set that passes is
  reported, not BLOCKED (or the Owner states otherwise).

### S33a-9 — NON-MATERIAL: the code under each run

- **Where:** §0 (line 48: "the timing run and the U scoring run run on that commit"); §E (lines 240-241); M8 (line 211,
  evaluated "Pha 2; Pha 10"); M1 (line 204).
- **Evidence:** each run must run at a later `main` commit (the UD-71 row; version 8 and the approval row, which the
  approval check requires at `HEAD`, protocol §19.10 item 4 steps 2 and 6). No check before a run launch shows that
  `src/` and `tests/` at that commit equal the merged code; §19.10 item 6 covers protocol versions, not code (the
  brainstorm §5 C says so). M1 compares `main` with "the branch head", which after the merge and version 8 would differ.
- **Remedy:** "on the merged code"; the same-or-different check of M8 before each run launch (Pha 4, 5, 7, 8); M1 on
  `main` only after AG-1.

### S33a-10 — NON-MATERIAL: when the storage check runs

- **Where:** §A item 1.4 (lines 90-91).
- **Evidence:** `run_fold_jobs` computes `storage_violations` once, after the loop (line 940); S32-b report S32b-1 says
  so. Protocol §19.8: "the first stop or BLOCKED condition halts it". With §A 1.4 as written, a violation in the first
  fold-job halts nothing until the last one has run.
- **Remedy:** the check after each fold-job, the run halting at the first violation; a test.

### S33a-11 — NON-MATERIAL: scoring under a `RUN: <run_id>` approval

- **Where:** §A item 2.3 (lines 111-117).
- **Evidence:** `score_run` blocks unless `approval["run"] == NEXT` and `EQUAL` (`scorer.py` lines 479-480);
  `_run_approval_reasons` always adds `approval-order-not-established` (lines 345-347). §A 2.3 adds the marker and its
  tests to the check, but no item lets the scorer score under a `RUN: <run_id>` approval as §19.10 item 5 allows; it
  stays closed (fail-safe).
- **Remedy:** add the scorer change with tests, or record that the `RUN: <run_id>` branch stays closed in STEP 3.3 by
  the Owner's decision.

### S33a-12 — NON-MATERIAL: O-2 per-fold records

- **Where:** §A items 1.6 and 2.1 (lines 95-96, 106-108).
- **Evidence:** protocol §21.3: per-fold records are "Not written by the timing run"; the allowed-file rule of the U
  scoring run admits only the OOF file (S32b-2). The contract does not say which run writes O-2 records; if the U scoring
  run did, its storage check would list them.
- **Remedy:** state the runs that write them (none in STEP 3.3, or the U scoring run with its allowed files).

### S33a-13 — NON-MATERIAL: the explicit word in the governance rows

- **Where:** rows draft OD-P3-133 item (5) (line 20), OD-P3-134 item (4) (line 21).
- **Evidence:** the model rows, OD-P3-114 item (5) and OD-P3-123 item (4), name the protected part explicitly:
  "No control on the Holdout, on leakage or on stop conditions" and "never relaxes a control on the Holdout";
  the drafts say "on data protection" only, without "(the Holdout included)", the form of the review stop rule;
  see OD-P3-107 item (4).
- **Remedy:** "on data protection (the Holdout included), on leakage or on stop conditions".

### S33a-14 — NON-MATERIAL: the acceptance row of a UD-63 case

- **Where:** §A items 1.3 and 1.8 (lines 84-89, 100-104); §R.1 (lines 418-420).
- **Evidence:** §R.1 commits day's-sheet rows "at the next AG gate, as a trail"; no row fixes that an acceptance under
  C33-Q23 (a) is committed before the relaunch that relies on it.
- **Remedy:** the `OD33-n` acceptance row, naming the accepted-case list's SHA-256, committed on `main` before the
  relaunch.

### S33a-15 — NON-MATERIAL: carried items without a destination

- **Evidence:** OD32-38 carries "a protocol wording under OD-P3-123 if the Owner wants one" with the P7-BN (a) test; §A
  2.4 and §A 11 (lines 118-119, 156-159) carry only the test. The approved Pha table Pha 1 item 1 has "library-check
  row C read again against PV7-15 (a)" (the basis of the `[I]` that T passes); §A 1.1 (lines 75-78) drops it.
- **Remedy:** record the Owner's choice on the wording (or PENDING); restore the row C reading in Pha 1.

### S33a-16 — NON-MATERIAL: inputs of the budget proposal

- **Where:** §A items 2.5 and 7 (lines 120-122, 143-146).
- **Evidence:** §19.12: n_m = min(20, ⌊(W_m − o_s,m) / (5 × t̂_f,m + o_t,m)⌋); the timing run runs no study, so o_s,m
  and o_t,m are not measured; the report tool's source for them is not stated.
- **Remedy:** state their source or the assumption the report tool prints with the proposal, for the Owner at AG-0.

### S33a-17 — OBSERVATION: stale numbers and unsupported statements

Titles "(draft 01)" in all three files while their status says draft 05; contract line 16 cites rows draft 03, line 34
plan draft 03, line 435 rows draft 01; contract line 17 and plan lines 100-101 place the answers in sheets 04 and 05,
while C33-Q1 to C33-Q23 are recorded in drafts 02 and 04; not supported by items B and C: the Owner's messages of 23:08
and 23:12 +07 and K-6 and K-7 "done" (status lines), the M1 check at 23:07 +07 (U-1, line 460), and "the three code Pha
of draft 02 had 15 to 20" (line 444; the Pha table gives 14 to 19 for its Pha 1 to 3).

### S33a-18 — OBSERVATION: S8 check 5 and existing tests

OD-P3-131 item (1): `data_random_seed` "a seeded component kept at 42 in S8 check 5"; §9.6 and §17.2 bind it and PV7-15
(a) reads the study as changing `random_state` alone, but §A 1.1 does not state it and no test pins it. §F (line 252)
lets existing test files only receive added tests; if an existing test pins the version 6 settings (for example the
forest's `n_jobs`, `fold_procedure.py` line 192), it fails outside the known set with no path but BLOCKED.

### S33a-19 — OBSERVATION: OD-P3-135 and S33-a

OD-P3-135 (1) names S33-a, but the row is committed at AG-0, after S33-a, and is "not retroactive"; OD-P3-115 was
committed before its shared review. The advance naming of S33-a rests on the contract draft and C33-Q11 (a). The row
could state that the rounds of S33-a held before its commit count toward its limit.

### S33a-20 — OBSERVATION: levers and AG gates

§T (line 451) adopts "L2 to L5 of the Pha table §4", whose L3 uses the old numbering ("Pha 7 to 9", now Pha 5 to 7)
and drafts the STEP 3.4 contract while S1 is open (§23: "no STEP 3.4 contract"), readable only as drafting, not
approval. §C (lines 184-192) gives the AG gates content and effect but no verifier or failure outcome (as STEP 3.2).

## 6. Verdict

**FAIL.** S33a-1, S33a-2 and S33a-3 are MATERIAL and marked rule-4; S33a-4 and S33a-5 are MATERIAL. Under OD-P3-107
items (4) to (6) they are resolved before AG-0. S33a-1 and S33a-5 rest on premises of C33-Q8 (a), and S33a-6 on the
edges of C33-Q19 (a): these are the Owner's to decide; the reviewer closes, resolves or downgrades nothing.

## 7. Process notes

- The harness placed the session-start hook preview and the memory index in the context before the prompt; the
  reviewer opened no memory file and no hook output file and used neither.
- The line-count command of §3 used a glob that also matched decision sheets C33 drafts 07 and 08 (outside item B):
  only their line counts were printed; they were not opened.
- Working files: the eleven item C files and two search outputs in the session's temporary folder; outside it only
  this report.

## 8. SHA-256 of every file read under items A to C

| Item | File | SHA-256 |
|---|---|---|
| A | `execution-contract-step-3-3-draft-05.md` | `51ffd16171ad2c5878222a995ee77d4262a09218110718e1750a537680b8b593` |
| A | `execution-plan-step-3-3-draft-05.md` | `6db4aba59255a2d21c729a205f2387773489da67194a3a317ae911e2fd02e507` |
| A | `execution-plan-phase-3-step33-rows-draft-05.md` | `ebc3b36b6b4ab70900fd8b7c850b40185bc679196042ca5cf58fc9e0e4258297` |
| B | `step33-brainstorm-draft-01.md` | `db3e34c40dc2ac445ee5a22fbabc9236c3b2e51c4a1caf4e7783389a426f4ea3` |
| B | `step33-pha-breakdown-draft-01.md` | `ba07e22a543ca54b59504c68379d8fcbb3d367252256668772aa129932a93fc6` |
| B | `decision-sheet-step33-contract-2026-10-31-draft-01.md` | `af374c469eb9f62069174d30d3cbd82eacc889307770f1d8bd9d85430138068a` |
| B | `decision-sheet-step33-contract-2026-10-31-draft-02.md` | `406b614120d8e23c25ee7b9f4678a7cbfebd31841ff55da61126302a98a5ad9c` |
| B | `decision-sheet-step33-contract-2026-10-31-draft-03.md` | `9be42f307a10409402ada1819de91916bab9b67b2dbb549a77c4eb44baabea68` |
| B | `decision-sheet-step33-contract-2026-10-31-draft-04.md` | `78c45427f136c9194158e547f0b5311df8b931def37745a9008cb77b687b67b8` |
| B | `decision-sheet-step33-contract-2026-10-31-draft-05.md` | `4a28c16031d95d1d9f2871851006358e4835fd1c29a60c0c5eb039bd0faa0ac0` |
| B | `decision-sheet-step33-contract-2026-10-31-draft-06.md` | `341155304105bc0614d3c4dc13886c3c8687f53db8dc92f4ef8d2fff89096daf` |
| B | `protocol-v7-options-draft-01.md` | `59750357bd49ee9205e8c524c09ffd0debf05c8e5c3a4399d0649df71937bf75` |
| B | `pv7-review-report-draft-01.md` | `648be56baecf917da7b27f23e288ee6062c6a296be7cd80e2996791c1a3f42f6` |
| B | `pv7-recheck-1-report-draft-01.md` | `cd27db76707dfce2e843d91b6b9d6b04fa8ddc11bc745974ddd2fb77781c7431` |
| C | `protocol-phase-3.md` | `4acfea8c7899504530079f012d907eb9e610fd01125c8158a2db9cfa96db99d6` |
| C | `execution-plan-phase-3.md` | `d48475a9332524485d7113dbf75da52312aec2957bc87367e501ffef5b1a781e` |
| C | `execution-contract-step-3-2.md` | `e95a6b36e89a37a7ec115db7b4bf71476d78293408ff32353c610837b839d874` |
| C | `execution-plan-step-3-2.md` (hashed, not read) | `2ab6b621a95ce07c672e0323725094b9089e8711603d18f73ebc826b8ef2b2ad` |
| C | `docs/18-phase-3-model-code.md` | `785712246b31eeb4ad1ae2fae1450b282b2c614802a66f9e59cbb7c3fc3b5334` |
| C | `s32b-initial-review-report.md` | `37be61c3b3747b2fd0941a12313ee6c2181ede3cc7bb6c0f6414787f99a7d864` |
| C | `src/models/fold_procedure.py` | `c261711dbb9f41425d048edff4c4f7a2164ad85dd98405194ae78500472e8317` |
| C | `src/models/runner.py` | `f9b85ad26a683fdb9537bc092a8e7ade81deb7f27e6fdf347f657c2a9737954b` |
| C | `src/models/scorer.py` | `105544d5a95a1cf206a0f329b11042fc892935dbc537db4e6c8b21c3d7302274` |
| C | `src/models/artifacts.py` | `7428dd2409d9ba86e92d751d18dda936eaec824349ad110b210f6885b0cb291e` |
| C | `src/models/pipeline_onehot.py` | `a4baeeb7884ed7b963a4f98a4612d0e610c7b01d9de0d9174b984e2daa1b8ee2` |

## 9. Open questions for the Owner

1. S33a-1: option (A), the committed design (parent reads once, check once per run), or (B), a code change; and the
   source of the reference identifier set.
2. S33a-5: a new fixed question for the return form, or the runtime form check accepted as the settlement of O-5.
3. S33a-6: band edges for stage times and the projection above two hours, or ratios only.
4. S33a-11: the scorer's `RUN: <run_id>` branch built in Pha 1, or kept closed in STEP 3.3.
