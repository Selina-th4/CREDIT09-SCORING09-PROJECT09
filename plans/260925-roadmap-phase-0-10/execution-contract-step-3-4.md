# STEP 3.4 — Tuning: execution contract (approved at AG-0: draft 06)

**Status:** `[APPROVED AT AG-0 — Owner, 2026-11-09 13:17 +07; OD34-1]` `[CLOSED AT AG-4 — Owner, 2026-11-10 12:48 +07; OD34-46]`. This is draft 06 of the STEP 3.4 execution
contract (`execution-contract-step-3-4-draft-06.md`, SHA-256
`5851d2ca931685c329530144ef3c51aecfce10095fd26b6acf096be3c48f9ee4`), approved at AG-0 after the review S34-a, held with PV9 in
one fresh session, its two re-checks and the supplementary re-check that the Owner ordered (reports outside the
repository, §H), its MATERIAL and rule-4 findings closed by the Owner under OD-P3-107 item (4) and its NON-MATERIAL
findings recorded under item (7), in the decision sheet of the STEP 3.4 contract draft 07 and the remedy table draft 04,
confirmed before AG-0 (OD34-3). This file holds that draft with the AG-0 fill-ins only: this title, this status line,
the `OD34-n` rows of §V and the two places on where the reports are kept (§H item 3 and the row "Review reports" of
§R.1), as the Owner decided on 2026-11-09 at 12:31 +07; a later change follows OD-P3-143. It is written against protocol
version 9, committed at `e46b71025699309463b08f4eaa916b2571f6e972` and in force from its §17 register row at
`62e45483b98059b87ee9d53d81e78f779c8c8792`; every reference to it carries the tag `[V9]`, and every reference to version 8
carries `[V8]`. The items still labelled `[PROPOSED]` are approved with this contract (OD34-1). The standing read list
of §F.1 (L-1 to L-4), the read of all of `src/models/` in the row "Read" of §F and the structure view, the path-list
command and the tools of §F.2 are granted (OD34-2), whatever the `[NOT GRANTED]` labels say. The tools of §F.2 are those
of `step32-contract-r7/tools-rev3/`, approved with the Owner's own rerun of their self-test before the AG-0 message
(OD34-2). The governance rows OD-P3-142 to OD-P3-145 and the acceptance row OD-P3-148 are committed in the PHASE 3 plan
with this contract. AG-0 takes effect from that commit. Pha 0 starts only after that commit is pushed and the Owner has
turned the `rtk` hook off (§B item 10).
**Amendments (OD-P3-143):** `OD34-6`, §V row OD34-5, the records folder: backed up like the other drafts after the path scan, the accepted-case list excepted, which is not backed up.
`OD34-7`, §F row "Modify (on the branch)", the words "existing test files only to add tests": one named test of `tests/test_models_runner.py` changes, by script, because protocol version 9 reverses part of what it asserts.

**Labels:** `[OWNER-DECIDED]` cites the Owner's timed answer. `[PROPOSED]` is not an approval. `[CHƯA CHỐT]` marks a
value the Owner decides at AG-0. `[NOT GRANTED]` marks a permission that takes effect only when the Owner grants it.
`[UNVERIFIED]` marks a claim not checked. `[I]` marks an inference. `<roadmap>/` is the roadmap folder of the PHASE 3
plan (plan §4, row "PHASE 3 plan"). §0 lists the status of each decision. The codes S34-1, S34-5, S34-7, S34-8, S34-9 and S34-10 are the Owner's
messages of 2026-11-05 07:12 +07, 2026-11-05 23:20 +07, 2026-11-09 09:32 +07, 2026-11-09 10:48 +07, 2026-11-09 11:31 +07 and
2026-11-09 11:46 +07, copied in the drafts folder named above.

**Form.** Every section follows the STEP 3.3 contract at R-C: §0 to §F.1 and §R to §V as read for draft 01, and its
§F.2 to §Q (lines 375 to 499) read for this draft; §G, §H and §Q are rewritten in that form, and §F.2 and §F.3 below
refer to it.

## Document control

| Item | Value |
|---|---|
| Phase / step | PHASE 3 / STEP 3.4, the fifth STEP of PHASE 3 |
| Base | the `main` commit that holds the version 9 register row, OD-P3-146, OD-P3-147, the STEP 3.4 governance rows (§S) and this contract with its plan; recorded at Pha 0 with `git rev-parse HEAD` on `main`; the branch is created by the Owner from it |
| Predecessor | STEP 3.3 closed at AG-4 on 2026-11-05 at 06:12 +07 (`OD33-632`); R-C `3c7672b3deb072150f3ff072cbf335f3fee8db0c` |
| Protocol in force | version 9 from its commit, T5 check and §17 row, before AG-0 (§B item 2), the amendment of SQ34-2 (a); version 8 (`8532e880590f1263f1865a7d32ba6551a3e83d7fb213fed238fb7103ee460d7c`) until then |
| Plan | `execution-plan-step-3-4.md` `[PROPOSED]` in `<roadmap>/` (draft `execution-plan-step-3-4-draft-06.md`) |
| PHASE plan | `<roadmap>/execution-plan-phase-3.md`: STEP 3.4 card (§5), common rules (§3), runner requirements (§11), decision record (§16) |
| Decision rows applied | OD-P3-3; OD-P3-12; OD-P3-29; OD-P3-38, OD-P3-39 (study, seeds); OD-P3-6, OD-P3-30, OD-P3-68 (budget); OD-P3-79, OD-P3-80, OD-P3-90, OD-P3-96 (DEC-060, held T); OD-P3-83, OD-P3-86 (`best_params.json`); OD-P3-42, OD-P3-89 (never read); OD-P3-48, OD-P3-53, OD-P3-59 (staging and commits by the Owner; hygiene test); OD-P3-65, OD-P3-75, OD-P3-76 (A1, A2); OD-P3-107, OD-P3-108 (review stop rule; journal); OD-P3-128, OD-P3-131 (UD-63 stop; version 7); OD-P3-137, OD-P3-138 (read path); OD-P3-139, OD-P3-140 (S1, version 8); the STEP 3.4 rows of §S |
| Open items handled here | the A2 wording of OD32-38 and O-6 (version 9); N-05 (version 9, §21.2, §17.6); the items OD32-31 sends to STEP 3.4 (§0, row "OD32-31"); question OD33-160, recorded in version 9 §26 as an open item of the Owner (OD33-341) |
| Gate names | AG-0, AG-1, AG-3, AG-4, G-R and G-s of §C; M1 to M13 of §D; local to this contract |
| Decision codes | `OD34-n` for decisions inside this STEP (OD-P3-29), to be checked unused at Pha 0; `OD-P3-n` rows for decisions taken from this STEP's evidence (§S) |
| Language | English (repository artifact) |

## 0. Decision status

| Item | Status | Effect in this contract |
|---|---|---|
| Pha breakdown | **OWNER-DECIDED as basis** (SQ34-1 (a), Owner, 2026-11-05 22:49 +07): Pha 0 to 5 of `step34-pha-breakdown-draft-02.md`; binding from AG-0 | plan §3 |
| Protocol version 9 before AG-0 | **OWNER-DECIDED** (SQ34-2 (a)): scope the A2 wording (OD32-38, with O-6), the reading of the objective (SQ34-4), the out-of-fold predictions kept per trial (SQ34-5), and the open items of OD32-31 that belong to the protocol; PV9 reviewed with S34-a in one fresh session, two subjects | §B item 2; §H; §U |
| U against T across versions | **OWNER-DECIDED** (SQ34-3 (a)): U is not re-run; the amendment row of version 9 lists each change and states that none touches a U job or a fold-job of T; PV9 checks that statement | §S; OD-P3-146 |
| Scoring inside the study | **OWNER-DECIDED** (SQ34-4 (b); S34-7): the parent computes each per-fold ROC-AUC of a trial in memory with the scorer's metric function, as the objective, the values only in the untracked trial log, never printed; plus a study token in the form of the U token of protocol §19.10 `[V8]`, in an `OD-P3-n` row committed before the one study launch it approves; the study launcher checks it before the first fold-job, and the metric function checks it again before the first ROC-AUC (protocol §11, §11.1 `[V9]`). Reason (the Owner's): plan §11 item 1 requires a committed approval row before any scoring; a launch by the Owner does not replace it | §A items 1.4, 1.5; §C; M9 |
| Scoring of the tuned main run | **OWNER-DECIDED** (S34-7): T is not scored in memory; the scorer scores it by a separate command, after the comparison of T with the best trial, as the U scoring run compares first; ROC-AUC, Brier score and log loss as protocol §13 `[V8]`, which does not change; a BLOCKED comparison stops the run for every model and no model is scored on its own (S34-8; protocol §11.2 `[V9]`) | §A items 1.6, 1.9; M11 |
| Approval by run | **OWNER-DECIDED** (S34-7): the study token approves one study launch only; the tuned main run has its own token, in its own `OD-P3-n` row committed after G-s and before the launch of T, naming the study run; checked by the T launcher before the first fold-job and by the scorer before the first metric; each token has its own consumed clause, "earlier" as protocol §19.10 item 4 step 9 `[V8]`; a BLOCKED, stopped or halted run loses its token, the scorer on that run being refused through its run-end record (S34-8); T launched again needs a new row naming the same study run and no new study (protocol §11.1 `[V9]`) | §A item 1.5; §C; M9; M11 |
| Out-of-fold predictions per trial | **OWNER-DECIDED** (SQ34-5 (a)): each complete trial keeps its five fold-job predictions in one untracked file; the comparison of T with the best trial BLOCKED when a vector is missing or only hashes exist (protocol §21.2, §17.6 `[V9]`) | §A item 1.3; M11 |
| Launches | **OWNER-DECIDED** (SQ34-6 (a)): one launch runs the five studies in sequence overnight, a BLOCKED exception ending the whole launch; the tuned main run is a launch of its own after gate G-s, for the models whose T is FINAL; a BLOCKED or HELD model goes to the Owner | §A item 4; §C G-s |
| Tests and UD-63 inside a trial | **OWNER-DECIDED** (SQ34-7 (a)): the full suite, the hygiene test and S8 checks 1 to 6 in the copy, under the known-failure rule of the STEP 3.3 contract; a UD-63 case 2 or 3 in an LR fold-job of a trial ends the whole launch (BLOCKED, to the Owner), never an `IncompleteTrial`, unless the case is on the accepted-case list of the next row | §A items 1.10, 2, 3; §Q |
| Accepted UD-63 case | **OWNER-DECIDED** (S34a-1 option (a), S34-7): one `OD-P3-n` acceptance row for STEP 3.4 (OD-P3-148) names the case of `OD33-225` with no measurement, and an accepted-case list by SHA-256, given to the study launcher and the tuned-main-run launcher; a case outside the list still ends the run, BLOCKED, to the Owner; the limitation of OD-P3-128 is carried into T. The list is made by the Owner as §A item 1.10 states (S34-8); its name and folder are `[PROPOSED]`; no drafting session opens it | §A item 1.10; §Q; §S; U-12 |
| OD32-31 | **OWNER-DECIDED** (SQ34-8 (a), extended): every item OD32-31 and OD32-38 send to the STEP 3.4 contract or to "before any Optuna run", with its state: (1) CF-P5-1 with CF-P6-1, the forest's prediction order: done by OD-P3-131 item (2) (forest predicting with one thread, protocol §10.3 `[V8]`; tolerance 1e-15, §17.3 `[V8]`); the STEP 3.4 runs use the same fold procedure `[I]`; (2) O-6, an LR + WOE fold-job of the T or X run whose K exceeds the eligible count of its configuration fails A2 constraint (3): open, taken into version 9 (§21.5 constraint (3) `[V9]`) and tested in Pha 1; (3) CF-P5-2, an `OD-P3-n` row on how the protocol describes LightGBM `min_child_samples`, before the STEP 3.4 contract: done by OD-P3-131 item (3) (protocol §10.6 `[V8]`), approved by OD-P3-132; the parts for the STEP 3.5 contract and the thesis stay with them; (4) the optuna 5.0.0 source readings F-1 to F-5 as the basis of the UD-50 amendment, before any Optuna run: done by OD-P3-131 item (6), checked against the source at PV7 (OD-P3-132; protocol §11 `[V8]`, UD-50 decided in §25); (5) the A2 format of string predictors (OD32-38, P7-BN (a)): its test made in STEP 3.3 (STEP 3.3 contract §A item 2.4), its protocol wording open, taken into version 9 (§21.5 `[V9]`) | §U; version 9 |
| Governance rows | **OWNER-DECIDED** (SQ34-9 (a)): four rows as for STEP 3.3, numbered after OD-P3-141 (OD-P3-142 to OD-P3-145), committed at AG-0; the backup of STEP 3.4 uses the manifest series `MANIFEST-drafts-2026-11-05-step34-NN.sha256`, from 01 | §S |
| The PHASE 3 plan lines of the AG-0 commit | **OWNER-DECIDED** (S34-5): the `OD-P3-n` rows only, OD-P3-142 onward, as the AG-0 commit of STEP 3.3 added OD-P3-133 to OD-P3-136; no Detail line and no change to the STEP 3.3 card | §R.1; §S |
| `best_params.json` in the evidence | **OWNER-DECIDED** (SQ34-10 (a)): a copy of the file enters evidence 20 (it holds no metric, row count or class count, protocol §21.6 `[V8]`) | §A item 6 |
| The two token rows | **PENDING**: the study token row and the T token row are not drafted yet (S34-7 fixes only their form, protocol §11.1 `[V9]`); the study token row is committed before the study launch and the T token row after G-s and before the launch of T; neither is an item of AG-0 | §C; M9; M11 |
| §26 of version 9 (process deviations of STEP 3.3, with question OD33-160) | **OWNER-DECIDED** (S34-5, 2026-11-05 23:20 +07; S34-7, PV9-3 option (a)): written in version 9 from every row of the STEP 3.3 contract that carries a deviation code of any form or the word "deviation" and from the closure entry of STEP 3.3 in the journal, in the way §26 states the process deviations of STEP 3.2, with one sentence for the deviations after AG-4 of STEP 3.3 up to the approval of version 9; question OD33-160 stays an open item of the Owner, as OD33-341 decided it, and nobody opens, searches or prints what it refers to | version 9 §26; §U |
| Branch, copy root, records folder, evidence names, `run_id` forms | `[PROPOSED]`: branch `step-3-4-tuning`; copy root `/Users/tranhien/credit09-test-copies/`, new subfolders; the STEP 3.4 records in `~/CREDIT09-local-drafts/step34-execution/`, nothing of `artifacts/` ever copied there; `docs/20-phase-3-tuning.md` and `docs/evidence/20-phase-3-tuning/` `[I]`; `run_id` `step34-study-<nn>` and `step34-tmain-<nn>` | §E; §F; §R |
| Interpreter | `/Users/tranhien/venvs/credit09-py312/bin/python`, outside the repository (as STEP 3.3) | §E |
| `rtk` hook | turned off by the Owner for the STEP 3.4 sessions before Pha 0; checked at Pha 0 (as STEP 3.3) | §E; M2 |

## A. Scope

1. **Code (Pha 1), on the branch** `[PROPOSED]`:
   1. Study driver: one sequential Optuna study per model on configuration D, the sampler, pruner and arguments of
      protocol §11 `[V8]`; the parameters suggested in the order and under the names of §10.6; the objective calling the
      five fold-jobs through the existing fold-job path of `runner.py`; `IncompleteTrial` raised only for a fold-job that
      times out, errors or is BLOCKED by N_max or an inconsistent stop record; any other exception ends the launch,
      BLOCKED; `stop_at_n_m`; the window W_m of slot S1 never extended and a running trial never killed.
   2. Trial log, T record and `best_params.json`: the trial log of protocol §21.4 `[V9]`, one JSON line per trial in the
      canonical JSON of §21.6; T the best complete trial, `budget-limited` and BLOCKED as §11; `t_status` and
      `dec060_status` as §18.3; `best_params.json` with the schema and canonical form of §21.6, no metric, row count or
      class count.
   3. Out-of-fold file of each complete trial (protocol §21.2 `[V9]`; SQ34-5 (a)), its SHA-256 in the trial log; the
      storage check of a study launch accepts only these files, the trial logs, the T record, `best_params.json` and the
      run manifest (the outputs of protocol §11 `[V9]`); any other file is a non-empty storage check.
   4. Scoring inside a study (protocol §11 `[V9]`; SQ34-4 (b)): the per-fold ROC-AUC of a trial computed by the parent in
      memory with the scorer's metric function, as the objective; the DEC-060 check by the rule of protocol §18.1 `[V8]`
      on each complete trial; the values only in the untracked trial log; tests that no value reaches standard output,
      standard error, the logger of Optuna, a log or a report.
   5. The checks of the two tuning tokens (protocol §11.1 `[V9]`): the study token by the study launcher before its first
      fold-job and by the metric function before the first ROC-AUC of the launch; the T token by the tuned-main-run
      launcher before its first fold-job and by the scorer before the first metric of T; the `run_id` of the study run
      an input of the tuned-main-run launcher (item 1.11); the existing approval routine of the U scoring run unchanged;
      tests, for each token and each caller, for a missing, ambiguous, revoked, stale, consumed and mismatched token,
      for a plan or protocol file not in the committed state and for slot S1 open, each BLOCKED; a test that a second run
      under one token is BLOCKED and that the run under check is never an earlier run. Each launcher is BLOCKED before its
      first fold-job when the directory of its `run_id` already exists (protocol §11.1 step 12 `[V9]`; S34-9), with one test
      per launcher.
   6. Tuned main run T = D: a launcher command for the models whose T is FINAL; the five folds with the T parameters;
      the out-of-fold predictions (§21.2), the per-fold records (§21.3, the O-2 writer of STEP 3.3), A1 and A2 (§21.5
      `[V9]`), the run manifest, which names the `run_id` of its study run (protocol §21.4 `[V9]`); no metric computed in
      this run; the comparison with the out-of-fold file of the trial
      selected as T under §17.5 at the S8 tolerance, recorded in the run manifest (protocol §11.2 `[V9]`); a missing
      vector or hashes only BLOCKED; a BLOCKED comparison of any model stops the run for every model; the run-end record
      written last (protocol §21.4 `[V9]`); the storage check of this run accepts only these files and, after the
      scorer's command, its scores files and the marker of a command that ended BLOCKED; the launcher BLOCKED before its
      first fold-job when the directory of its `run_id` already exists (protocol §11.1 step 12 `[V9]`; S34-9). Tests of the
      launcher: a fold-job error or a BLOCKED comparison leaves no run-end record; no fold-job of a later model starts
      after a BLOCKED comparison; the run-end record is the last write of the launcher; a directory of its `run_id` that
      already exists is BLOCKED before the first fold-job.
   7. A2 constraint (3) as version 9 states it (O-6), with a test that a K above the eligible count selects every
      eligible predictor and passes `[I: the selection behaviour of the WOE code is not read in this drafting]`; a failure
      of that test is BLOCKED and goes to the Owner, and the statement of OD-P3-146 is examined again.
   8. Report tool: the forms of STEP 3.4 (trials started and complete, `study_status`, `t_status`, `dec060_status`, the
      comparison outcome), with no ROC-AUC, time, memory value or count beyond the published forms; tests on synthetic
      records.
   9. Scoring of T by the scorer (protocol §11.2 `[V9]`; S34-7; S34-8): a path of the scorer run by a separate command
      that the Owner launches: the check of the T token, step 11 for the scorer included (protocol §11.1 item 4 `[V9]`):
      BLOCKED unless the run manifest records exactly the approval code given to the scorer, the run-end record written
      last by the launcher shows no stop and every fold-job and every comparison done, and no marker of an earlier
      command of the scorer that ended BLOCKED exists; then BLOCKED unless the run manifest records the comparison as
      within the tolerance for every model of the run, no model being scored on its own; per outer fold the ROC-AUC, the
      Brier score and the log loss of protocol §13 `[V8]`, with the metric function of the U scoring run; one scores file
      beside each out-of-fold file, written once in the untracked run directory (protocol §21.4 `[V9]`); then the DEC-060
      check of protocol §18 `[V8]` on T; a command that ends BLOCKED writes the marker; one status line, never a metric;
      the routine of the U scoring run unchanged; tests, one per case: a token other than the code in the manifest; a run
      that ended BLOCKED, stopped or halted, with no run-end record or one showing a stop or a fold-job or comparison not
      done; a BLOCKED comparison of one model with another model compared; the marker written and a later command
      refused; a missing or failed comparison; a failed token check; a second scoring refused; no metric reaching an
      output.
   10. UD-63 in the LR branch (protocol §6.2 `[V8]`; OD-P3-128; SQ34-7 (a); S34-7), in the form of the STEP 3.3 contract
       §A items 1.3 and 1.8. In every fold-job of the LR branch, of a trial and of T, a numeric predictor in UD-63 case 2
       or case 3 that is not on the accepted-case list ends the run, BLOCKED, before its result is used, never an
       `IncompleteTrial`. Presentation: one line of the run report naming the model, the fold, the predictor and the
       case, the run halting as for every stop of protocol §19.13 `[V8]`. Decision, fixed beforehand: the Owner either
       (i) accepts the case under OD-P3-128 by an `OD-P3-n` acceptance row, after which the run is launched again whole
       as a new run, with a list that carries every case accepted so far and under a new token row; or (ii) stops STEP
       3.4 for a contract amendment (OD-P3-143). The accepted-case list: an input file named in the launch command with
       its SHA-256, given to the study launcher and the tuned-main-run launcher; each entry names the model, the fold,
       the predictor, the case and its acceptance row; the runner refuses a list whose SHA-256 differs from the command,
       records each listed case as accepted with its row in the run manifest, gives the entry to every fold-job of that
       model on that fold, and BLOCKs every unlisted case; the runner's check of an entry's row accepts the `OD-P3-n` form.
       The first list holds the one case of `OD33-225`, under OD-P3-148; the limitation of OD-P3-128 is carried into T.
       How the list is made (S34-8): the Owner makes `accepted-case-list-step34-01.json` by copying the list of STEP 3.3
       and changing only the value of the key `row`, to `OD-P3-148`, with one command that prints no content of the file,
       run in the Owner's terminal; that command is drafted in the turn that prepares AG-0; the file name and its place in
       the STEP 3.4 records folder are `[PROPOSED]`. The file is one JSON list of entries, each with exactly the keys
       `model`, `fold`, `predictor`, `case` and `row` (the fields of the runner's accepted-case check). The Owner computes
       its SHA-256 there and enters it in OD-P3-148 before that row is committed; no implementer, drafting or review
       session opens that file or the list of STEP 3.3. Runner tests: the stop; a listed case recorded as accepted with its
       row; an unlisted case BLOCKED; a list whose SHA-256 differs refused. An `OD-P3-n` acceptance row of a later case
       names the SHA-256 of the accepted-case list and is committed on `main` before the relaunch that relies on it.
   11. Inputs of the two launchers, each with its source, in the form of the STEP 3.3 contract §A item 2.6. The split
       file path (OD-P3-137 item (1)). The pinned hash of the Development identifiers, the key `membership.hashes.development_ids` of evidence
       09, with the SHA-256 of that file at the base commit: the two obtained before each launch by the one command of
       that item, which prints exactly those two things and is run by the Owner in the Owner's terminal, never in an
       implementer session; the launch command takes the value through a shell variable that it assigns itself from
       that command, so the command set in the drafts folder holds no value; the value is written only into the launch
       command and the run manifest, never into the drafts folder, the STEP 3.4 records, evidence 20 or `docs/20`, which
       name only its source and the file's SHA-256 (OD-P3-137 item (4)). The evidence-16 pin of `splits.json` (OD-P3-137
       item (2)). The re-run tolerance `1e-15` of slot S8 (protocol §17.3 `[V8]`). The code of the token row of the run
       (§11.1 `[V9]`). The accepted-case list with its SHA-256 (item 1.10). For the tuned-main-run launcher, the `run_id`
       of the study run its token names, whose T record and out-of-fold files it reads. For a relaunch, the commit and the
       `OD-P3-n` row of each acceptance. The launcher refuses when one of these that applies is missing: a missing input
       is BLOCKED before any fold-job.
2. **Suite and S8 run again (Pha 1).** The full suite and the hygiene test in the copy of the branch head; S8 checks 1
   to 6 of protocol §17.2 `[V8]` on synthetic data, expectations unchanged; an unexpected result BLOCKED before any run
   (AQ-1); `access_scan` on the new and changed code.
3. **Known failures.** As the STEP 3.3 contract §A item 6, the set fixed before Pha 1; any other failure BLOCKED.
4. **Runs on real data, launched by the Owner in the Owner's terminal, on the merged code (M8):**
   1. the study launch (five studies, overnight), after G-R and the committed study token row;
   2. gate G-s: the Owner reads the report tool's forms;
   3. the T token row committed after G-s; the tuned main run for the models whose T is FINAL, under that token (protocol
      §11.1 `[V9]`), with the comparison of T with the best trial;
   4. the scorer's command on T (protocol §11.2 `[V9]`).
5. **Reproducibility evidence.** The comparison of T with the best trial (protocol §17.6 row 2 `[V9]`), recorded in
   evidence 20 for the thesis.
6. **Evidence and records.** Evidence 20 and `docs/20` (names of §0) in the published forms, a copy of
   `best_params.json` (SQ34-10 (a)), the limitations recorded in advance in protocol §19.12 `[V8]`. The copy of
   `best_params.json`: at Pha 4 the Owner, in the Owner's terminal, copies the file of the study run, one file per tuning run, whole, so that the entries of a HELD or BLOCKED model
   stay in it, from the run directory to the evidence-20 folder and confirms with `shasum -a 256` that the copy equals the SHA-256 that the run
   manifest lists; no implementer session opens it, and the implementer's proposed diff names only its path and that
   SHA-256, as the Owner reports it. The SHA-256 of each scores file of T is computed by the Owner in the Owner's terminal
   after the scorer's command, as for that copy, and the Owner enters it in evidence 20; no implementer session opens the
   file. Limitations recorded from the review S34-a and PV9, for evidence 20 and the
   thesis: a DEC-060 flag on a trial does not end the launch and is reported at G-s, the T of the model being HELD only
   when its best complete trial is flagged (S34a-12; protocol §18.3 `[V8]`); the out-of-fold file is kept for each
   complete trial only, not for each trial, a narrowing of the words of SQ34-5 (a), harmless because only a complete
   trial can be T (PV9-7); the limitation of OD-P3-128, carried into T (item 1.10); the word "halted" ends at the last
   fold-job, so that a kill between it and the run-end record falls under none of the three names, steps 10 and 11 of
   protocol §11.1 item 4 `[V9]` still refusing that run; any command of the scorer that ends BLOCKED, a mistyped code or a
   plan file not in the committed state included, ends the scoring of that T run, a new row and a new T run following, so
   that the proof S34-p checks the command beforehand; whether a refused second scoring counts as ending BLOCKED is not
   stated, and if it does a scored run carries the marker (PV9-15). Whether a launch refused by a step of protocol §11.1 item 4 `[V9]` before its manifest is written loses its token is not stated; no fold-job has run, steps 9, 10 and 12 still allow one real run per token, and §Q stops the launch for the Owner, who decides (PV9-16).

Not in scope: per-configuration tuning; pruning; raising the budget; imbalance or ablation runs; any change to the search
spaces, the learning rate, N_max or the patience; the Holdout; any edit of `src/scoring/`, `src/pipeline/`, closed
contracts or evidence 01 to 19; any new dependency.

## B. Preconditions

1. STEP 3.3 closed (`OD33-632`).
2. Protocol version 9 approved (OD-P3-147), committed by the Owner with OD-P3-146, its T5 check done and its §17 row
   committed.
3. The STEP 3.4 governance rows (§S) committed before or with AG-0.
4. Protocol integrity at Pha 0, at the start of every Pha and before every run launch: M1.
5. This contract and its plan approved at AG-0 after S34-a (§H).
6. The standing read list of §F.1 and the grants of §F.2 decided at AG-0, item by item.
7. The branch created by the Owner from the base commit.
8. Interpreter outside the repository (§0).
9. The Owner's seal checks S-1 to S-3 at Pha 0, before the study launch and at closure (§G).
10. The `rtk` hook off for the STEP 3.4 sessions.

## C. Approval gates

| Gate | Content | Verified by | On failure | Allows |
|---|---|---|---|---|
| AG-0 | this contract and plan after S34-a, version 9 after PV9, with their MATERIAL and rule-4 findings closed by the Owner; version 9 in force (§B item 2); the governance rows committed; the items of §0 decided, the two token rows excepted (they are not items of AG-0, §R.1); §F.1 and §F.2 granted; the blockers of §U cleared, U-7 and U-11 excepted (checks of Pha 0, §U); recorded as `OD34-n` rows and committed on `main` with this contract | the Owner, with the advisory session's check of the commit set | no Pha starts | Pha 0 and Pha 1 |
| Pha gates | one line each in the day's decision sheet, with the acceptance of each proof before its run (§E) | the Owner | the next Pha does not start | the next Pha |
| AG-1 | Pha 1 complete (M3 to M6); S34-c and S34-p with no open MATERIAL or rule-4 finding (M7) | the Owner, on the review reports and the results tables | no merge | the Owner's merge into `main` |
| G-R | M8 on the merge commit; the run proof accepted; the seal checks; the command set checked; the study token row committed (M9) | the Owner; the advisory session for the command set | no launch | the study launch |
| G-s | M10 PASS and the report tool's study forms | the Owner | no tuned main run | the T token row, then the tuned main run and the scorer's command on T, for the models whose T is FINAL |
| AG-3 | M11; evidence 20 and `docs/20`; S34-b with no open MATERIAL or rule-4 finding (M12) | the Owner, on the S34-b report | no closure | Pha 5 |
| AG-4 | the docs commit and the final run (M13); every gate PASS at its point or decided by the Owner | the Owner, with the seal checks at closure | no record-only commit | the record-only commit |

No gate is a commit approval; each commit is approved separately (§R).

## D. Gates M1 to M13 `[PROPOSED]`

Statuses PASS / FAIL / BLOCKED / PENDING, as the STEP 3.3 contract §D: a FAIL or BLOCKED gate stops the STEP and goes
to the Owner; the implementer never turns it into PASS, never edits a test expectation after the result and never
relaxes a tolerance.

| Gate | PASS when | Verified by | On failure | Evaluated at |
|---|---|---|---|---|
| M1 protocol integrity | the SHA-256 of the protocol equals the latest §17 row (version 9), on `main` and on the branch head until AG-1, on `main` after it | the implementer's check, reported to the Owner | BLOCKED; nothing proceeds; to the Owner | Pha 0; the start of every Pha; before every launch; every merge commit |
| M2 data boundary | `wc -l` on two files ends with `total`; the seal checks; no read of `data/` or `artifacts/` by the implementer, the new code or its tests; copies by the path-list command; `access_scan` clean; the runner calls only the read path of OD-P3-137 and OD-P3-138 | the implementer's checks and `access_scan`; the Owner for the seal checks | BLOCKED; to the Owner | Pha 0; Pha 1; Pha 5 |
| M3 study path | the tests of §A items 1.1 to 1.5, 1.10 and 1.11 pass | the results table of the accepted proof, read by the Owner | FAIL; the next Pha does not start; to the Owner | Pha 1 |
| M4 T path and report tool | the tests of §A items 1.6 to 1.9 pass | the results table of the accepted proof, read by the Owner | FAIL; the next Pha does not start; to the Owner | Pha 1 |
| M5 full suite | the full suite and the hygiene test in the copy of the branch head under the known-failure rule | the results table of the accepted proof, read by the Owner | FAIL; the next Pha does not start; to the Owner | Pha 1 |
| M6 S8 run again | checks 1 to 6 as protocol §17.2 `[V8]` expects | the results table of the accepted proof, read by the Owner | BLOCKED before any run (AQ-1); to the Owner | Pha 1 |
| M7 code and run-proof review | S34-c and S34-p complete, no open MATERIAL or rule-4 finding | the review reports, read by the Owner | no AG-1 | Pha 2 |
| M8 merged tree | `src/` and `tests/` of the copy of the merge commit, and of `main` before each launch, the same as the copy of M5 | the comparison of the copies by the accepted proof, read by the Owner | BLOCKED; no launch; to the Owner | Pha 2; before each launch; Pha 5 |
| M9 run readiness | the run proof accepted; the seal checks; the command set checked; the study token row committed and its token as protocol §11.1 `[V9]` | the Owner; the advisory session for the command set | no launch | Pha 2 (G-R) |
| M10 studies | the launch ended with no BLOCKED exception; each study started at most n_m trials of slot S1 and opened no new trial after W_m (W_m never extended; a running trial may overrun, protocol §11 `[V8]`); every study has at least one complete trial; every trial logged with its status; the storage check holds only the allowed files; the report tool's forms with no ROC-AUC | the run records as the report tool gives them, read by the Owner | BLOCKED; no tuned main run; to the Owner | Pha 3 (G-s) |
| M11 tuned main run | the T token row committed after G-s and its two checks passed (protocol §11.1 `[V9]`); the five fold-jobs of each FINAL model; the comparison with the best trial within the S8 tolerance under §17.5, recorded before the scoring; the scorer's command completed, with the ROC-AUC, Brier score and log loss per outer fold in its scores file; A1, A2, out-of-fold file, per-fold records, manifest and `best_params.json` present; the storage check holds only the allowed files; the DEC-060 status of T recorded | the run records as the report tool gives them, read by the Owner | BLOCKED; no evidence 20; to the Owner | Pha 3 |
| M12 output review | S34-b complete, no open MATERIAL or rule-4 finding | the S34-b report, read by the Owner | no AG-3 | Pha 4 |
| M13 closure | the docs commit; the final run; the seal checks at closure | the Owner, with the seal checks at closure | no record-only commit | Pha 5 (AG-4) |

## E. Test safety and the isolated copy

As the STEP 3.3 contract §E, every rule kept, with the copy root, records folder and branch of §0. Runs are not tests:
the study launch, the tuned main run and the scorer's command on T run in the repository working tree on `main`, on
the merged code checked by M8, launched by the Owner; each has its proof (P-ST, reviewed as S34-p), accepted by the
Owner before the run.

## F. Read, write and execute scope

| Kind | Paths or actions |
|---|---|
| Read | this contract and its plan; §F.1 and §F.2 from AG-0 `[NOT GRANTED]`; the files of `src/models/` read in full in the working tree when their SHA-256 equals the value at the base commit and `git diff --quiet HEAD --` on them ends with exit 0, `[PROPOSED]` an extension to all of `src/models/` of what the STEP 3.3 contract allowed for the files of STEP 3.2, decided at AG-0; the report tool's output files in the STEP 3.4 records folder |
| Create (on the branch) | a tuning module in `src/models/` and test files named by behaviour `[PROPOSED]` |
| Modify (on the branch) | `src/models/runner.py`, `artifacts.py`, `scorer.py` (the shared metric function; the check of the T token; the scoring path of T, the routine of the U scoring run unchanged), `run_report.py`; existing test files only to add tests |
| Create (outside the repository) | the copies; the STEP 3.4 records in the records folder; nothing of `artifacts/` copied there |
| Modify (on `main`, by the Owner's commits) | evidence 20 and `docs/20`, the copy of `best_params.json` entering evidence 20 by the Owner alone (§A item 6); `<roadmap>/execution-plan-phase-3.md` (rows, §17); the journal (append only); this contract and its plan (status lines; `OD34-n` rows; amendments under OD-P3-143) |
| Run outputs (untracked, the Owner's runs only) | `artifacts/phase3/step-3-4/<run_id>/` |
| Must not modify | `src/scoring/`; `src/pipeline/`; closed contracts; evidence 01 to 19; the frozen contract; `data/`; `artifacts/` by hand; the protocol other than through an amendment |
| Must not delete | any copy of §E; any run output (the Owner decides) |
| Must not execute | any fit on real data by the implementer; any run before its gate; any test without its accepted proof; any test in the repository; any command that reads `data/` from an implementer session |
| Git commands | read-only, exact paths, as the STEP 3.3 contract §F; no command without an exact path, no wildcard |
| Staging, commits, branch, merge, push | by the Owner only (OD-P3-48) |

Must not read or open, by anyone of this STEP other than the parent process of a run launched by the Owner: as the
STEP 3.3 contract §F, unchanged; and the out-of-fold files, trial logs and scores files of the STEP 3.4 runs, and the
accepted-case lists, which reach only the Owner and, the first three, the report tool.

### F.1 Standing read list `[NOT GRANTED; granted at AG-0, item by item]`

| # | Path | Scope |
|---|---|---|
| L-1 | `<roadmap>/protocol-phase-3.md` (versions 8 and 9) | whole file |
| L-2 | `<roadmap>/execution-plan-phase-3.md` and the journal `nhat-ky-thuc-thi.md` | whole files |
| L-3 | `docs/18-phase-3-model-code.md` | whole file |
| L-4 | the STEP 3.3 contract and plan | whole files |

### F.2 Tools and grants `[NOT GRANTED]`

As the STEP 3.3 contract §F.2 (the tools approved again with the Owner's rerun of their self-test, the structure view,
the path-list command), unchanged (read for draft 02).

### F.3 Published forms

The forms of protocol §22 `[V8]` and the band edges of the STEP 3.3 contract §F.3, unchanged; no ROC-AUC of a trial or
of T reaches the implementer; the published per-fold AUCs of T enter evidence 20 only by the Owner's decision at AG-3.

## G. Boundary of the sealed split

STEP 3.4 reads the Development part only, through the read path of OD-P3-137 and OD-P3-138, in the parent process of
each run, which the Owner launches; the fold-job children receive the rows by pipe and never import `splits` or open
the feature table; no seal function is called; no implementer session reads `data/` or `artifacts/`. The Owner runs
S-1 to S-3 (STEP 3.1 contract §G.1) at Pha 0, before the study launch and at closure. Controls: `access_scan` on the
new and changed code (M2); the identifier, pin and form checks in the parent before any fold-job (OD-P3-138); the
storage check (§A item 1.3); the path-list copies (§E). Outputs kept by the `rtk` hook are never read or backed up;
the Owner deletes them at closure. The closure statement is limited to: "within these controls, no access to the
sealed split by this STEP's code, tests, runs or commands is recorded".

## H. Review

1. **Subjects named in advance (OD-P3-107 items (1) and (10); OD-P3-144):**
   - **S34-a:** this contract and its plan, with the rows OD-P3-142 to OD-P3-146 and OD-P3-148 (`S34a-n`), before AG-0;
   - **PV9:** protocol version 9 with its amendment row OD-P3-146 (`PV9-n`), before AG-0; with S34-a in one fresh
     session under OD-P3-145, each keeping its own findings, IDs, rounds and limits;
   - **S34-c:** the code of Pha 1, the branch commit range (`S34c-n`);
   - **S34-p:** the proof P-ST of the study launch, the tuned main run and the scorer's command on T (`S34p-n`); with S34-c in one fresh session
     under OD-P3-145;
   - **S34-b:** the STEP 3.4 outputs, at Pha 4 (`S34b-n`).
   The Owner's handling of the findings of S34-a (S34-1, §2): a MATERIAL finding remedied and re-checked once; a
   NON-MATERIAL finding remedied with no re-check; an OBSERVATION recorded among the limitations; OD-P3-107 unchanged.
   The rounds of S34-a and PV9 held before the commit of OD-P3-144 count toward their limits, and the session of S34-a
   and PV9 held on the drafts, with its re-checks, is covered by OD-P3-145. Re-check 1 (S34-7) covered the six MATERIAL
   findings and whether the remedies created new errors. Re-check 2 (S34-8), in one new independent session, is the last ordinary
   round allowed: PV9-1, PV9-3, PV9-8, PV9-9, the conditions of S34-a (S34a-14 to S34a-18 and the remedies of PV9-8 and
   PV9-9 in this contract and OD-P3-146) and whether the remedies created new errors; a MATERIAL or rule-4 finding open
   after it stops and goes to the Owner (OD-P3-107 item (2)). The supplementary re-check that the Owner ordered under OD-P3-107 items (6) and (8) (S34-9, S34-10) is outside that limit and does not count toward it.
2. **S34-b scope:** the data boundary; the copies and proofs; the run records as the report tool gives them; the
   storage checks; the identifier, pin and form checks; the UD-63 stop lines; the trial logs and the study statuses in
   the published forms; the comparison of T with the best trial; the two token rows and their checks; the DEC-060
   statuses; `best_params.json`; evidence 20 and `docs/20` against §F.3 and protocol §22 `[V8]`.
3. **Records:** reports are written outside the repository and stay outside it, in the drafts folder, and in the private backup repository where the pre-backup scan allows it; they are not committed to `main`.

## Q. Stop conditions

Stop and report to the Owner on:

- any read of `data/`, `artifacts/`, a sealed path or a file of the never-read list by an implementer session, or an
  attempt; a read of an existing file under `src/` or `tests/` outside the "Read" row of §F that did not go through the
  structure view; a console output of a test shown; an output named in §F.2 shown or written without its protection;
- a line `Σ` in the `wc -l` check, or any other sign that the `rtk` hook is on;
- a copy whose name list shows a path outside the path list; a test or run without its accepted proof;
- a protocol SHA-256 mismatch or a difference between `main` and the branch (M1);
- a library behaviour that differs from the registered one, the optuna 5.0.0 behaviours of protocol §11 `[V9]`
  included; a failure outside the known-failure rule (§A item 3);
- an S8 check run again that does not behave as expected (AQ-1);
- in a study launch: an exception other than `IncompleteTrial` (protocol §11 `[V9]`); a UD-63 case 2 or 3 in an LR
  fold-job outside the accepted-case list (SQ34-7 (a); §A item 1.10); a non-empty storage check outside the allowed
  files; a failed or undecidable step of the check of the study token (§11.1 `[V9]`); a study with no complete trial;
- in the tuned main run: a fold-job error, N_max without a confirmed stop or an inconsistent stop record, the 2-hour
  timeout, a memory error, a UD-63 case 2 or 3 outside the accepted-case list, a non-empty storage check outside the
  allowed files, a failed check of the T token; a comparison of T with the best trial beyond the S8 tolerance, with a
  vector missing or by hashes only (§17.6 `[V9]`);
- in the scorer's command on T: a failed check of the T token; a token other than the code in the run manifest; no
  run-end record, or one showing a stop or a fold-job or comparison not done; a marker of an earlier command that ended
  BLOCKED; no comparison recorded, or one not within the tolerance for any model of the run; a second scoring of a run
  (§11.1, §11.2 `[V9]`);
- a launcher that finds the directory of its `run_id` already existing (§11.1 step 12 `[V9]`);
- an identifier, pin or form check that differs (OD-P3-138);
- a DEC-060 flag on T (T HELD; STEP 3.5 and STEP 3.6 wait). A flag on a trial, the best complete trial of a study
  included, is recorded in the trial log, does not end the launch and is reported at G-s; the T of a model whose best
  complete trial is flagged is HELD (protocol §18.3 `[V8]`);
- a report-tool output that holds a ROC-AUC, an absolute time, a memory value, a row count or a key hash;
- any file of `artifacts/` found in the STEP 3.4 records folder or elsewhere in the drafts folder;
- a run launch whose `src/` and `tests/` differ from the merged code (M8);
- any opening of evidence 09 other than the Owner's one command of the read path (OD-P3-137 item (4); §A item 1.11),
  or an output of it beyond the key's value and the file's SHA-256 at the base commit; the pinned value written
  anywhere but the launch command and the run manifest;
- new code that imports any module of `src/pipeline/` beyond the existing read path, or a static scan of PHASE 3
  plan §11 item 2 that reports a seal marker or a loader call;
- a needed decision missing; a MATERIAL or rule-4 review finding, and at once a finding under OD-P3-107 item (3);
- any need to edit closed code outside §F, `src/scoring/` or `src/pipeline/`, to add a dependency, or to use a git
  command outside §F;
- a command blocked by a hook or permission, or an exit status other than the one stated before it;
- a duration beyond the estimate of §T by more than one day (reported with its cause and options).

After a stop: record, BLOCKED, the Owner decides; no change of model, setting, window or budget by the implementer.

## R. Commits

- Pha 1 on the branch: one commit, or two, and one per fix; the implementer proposes the exact file list, the diff and
  the message; the Owner runs the hygiene test, stages exact paths, checks the staged set and commits.
- The branch carries only code and tests; evidence 20, `docs/20`, the journal, this contract, the PHASE 3 plan and the
  protocol change only on `main`.
- The Owner merges the branch into `main` at AG-1; pushes by the Owner; commit subjects carry no phase labels.

### R.1 When each record is written and committed

| Record | Drafted by, where | Takes effect | Committed by the Owner, where, when |
|---|---|---|---|
| Version 9, OD-P3-146 and OD-P3-147 | the drafting session, in the drafts folder | version 9 from its commit, T5 check and §17 row | on `main`, after PV9, then T5 and the §17 row, before AG-0 |
| AG-0 decisions, this contract and plan, the governance rows OD-P3-142 to OD-P3-145 and the acceptance row OD-P3-148, the only change to the PHASE 3 plan in that commit (S34-5, as for STEP 3.3) | the drafting session, in the drafts folder; the accepted-case list by the Owner (§A item 1.10) | at that commit, for the runs after it | on `main`, one commit, before Pha 0 |
| The study token row | the session the Owner names, in the records folder | at its commit, for the one launch it approves | on `main`, on its own, before the study launch |
| The T token row | the session the Owner names, in the records folder | at its commit, for the one tuned main run it approves | on `main`, on its own, after G-s and before the launch of T |
| An acceptance row of a later case (§A item 1.10) | the session the Owner names, in the records folder | at its commit, for the relaunch that relies on it | on `main`, on its own, before that relaunch |
| Day's decision sheets, proof acceptances, the Owner's checks | the implementer session, in the records folder | at the Owner's message | as `OD34-n` rows of §V at the next AG gate |
| Amendments of this contract | the implementer session, in the records folder | at its commit, not retroactive (OD-P3-143) | on `main`, on its own, before the step it affects (OD-P3-143) |
| Review reports | the reviewer's fresh session, outside the repository | when the Owner accepts them | the drafts folder, and the private backup repository where the pre-backup scan allows it; not committed to `main` |
| Evidence 20 and `docs/20` | the implementer session, in the published forms; the copy of `best_params.json` by the Owner (§A item 6) | at the docs commit | the docs commit of Pha 5 |
| Closure record | the implementer session, in the records folder | at the record-only commit | the record-only commit of Pha 5, after the final run |

## S. Decision record

- **`OD34-n` rows here:** the AG decisions, the decisions of §0 taken at AG-0, the proof acceptances, the
  Owner-attested checks, the G-s decision and the amendments under OD-P3-143.
- **`OD-P3-n` rows in the PHASE 3 plan** (draft `od-p3-rows-step34-draft-06.md`): OD-P3-142 tier B for STEP 3.4;
  OD-P3-143 the amendment procedure of this contract; OD-P3-144 the review subjects; OD-P3-145 the shared review
  sessions; OD-P3-146 the amendment of version 9; OD-P3-147 its approval (after PV9); OD-P3-148 the accepted UD-63 case
  of STEP 3.4; later, the study token row and the T token row.
- **DECs:** no new DEC.

## T. Effort

From AG-0, by the Pha table `[ƯỚC LƯỢNG]`: Pha 0 1–1.5 h; Pha 1 14–22 h; Pha 2 5–8 h; Pha 3 3.5–5 h plus two nights
of compute; Pha 4 5–7 h; Pha 5 2–3 h; in all 30.5–46.5 h. Before AG-0: this drafting, S34-a with PV9, the remedies and
the commits of version 9. A re-check round, a DEC-060 investigation and a relaunch after BLOCKED are not counted. Time
targets are estimates, not measurements; a slip is reported with its cause and options and nothing is cut.

## U. Blockers before AG-0

| # | Blocker | Proposal |
|---|---|---|
| U-1 | protocol version 9 approved, committed, T5-checked and registered, with OD-P3-146 and OD-P3-147 | after PV9 |
| U-2 | the A2 wording of OD32-38 and O-6 in a protocol version before the first A2 file (OD-P3-140, PV8-7) | version 9 §21.5 `[V9]` |
| U-3 | §26 of version 9: the process deviations of STEP 3.3 and question OD33-160, which version 8 §26 leaves to this version | written in version 9 (S34-5; S34-7, PV9-3 option (a)); OD33-160 recorded as an open item of the Owner (OD33-341); checked by PV9; cleared with U-1 |
| U-4 | the items of OD32-31 and OD32-38 for STEP 3.4 (§0, row "OD32-31"): items (2) and (5) open, taken into version 9; items (1), (3) and (4) done | cleared with U-1 |
| U-5 | the governance rows OD-P3-142 to OD-P3-145 | committed before or with AG-0 |
| U-6 | S34-a and PV9 with no open MATERIAL or rule-4 finding | the review of §H |
| U-7 | `OD34-` unused | a check of Pha 0, after AG-0; not a condition of AG-0 |
| U-8 | the read list of §F.1 and the grants of §F.2 | decided at AG-0, item by item |
| U-9 | the sections of the STEP 3.3 form between §F.1 and §R | read for draft 02 (lines 375 to 499, S34-5); §G, §H and §Q rewritten in that form; cleared |
| U-10 | the names of §0 (branch, `run_id`, evidence 20) | decided at AG-0 |
| U-11 | optuna 5.0.0 present in the interpreter `[UNVERIFIED]` | a check of Pha 0, after AG-0, by a command the Owner approves; not a condition of AG-0 |
| U-12 | the acceptance row OD-P3-148 and the accepted-case list of `OD33-225` for STEP 3.4 (S34a-1 option (a), S34-7), with the presentation and decision line of §A item 1.10 | the list made by the Owner as §A item 1.10 states (S34-8), the command drafted when AG-0 is prepared; its SHA-256 `[CHƯA CHỐT]`; the row committed with AG-0; a known case otherwise ends every `lr` trial on that fold |

## V. `OD34-n` rows

| ID | Decision |
|---|---|
| OD34-1 | AG-0 granted (Owner, 2026-11-09, AG-0 message of 13:17 +07) on contract draft 06 (`execution-contract-step-3-4-draft-06.md`, SHA-256 `5851d2ca931685c329530144ef3c51aecfce10095fd26b6acf096be3c48f9ee4`), plan draft 06 (`execution-plan-step-3-4-draft-06.md`, SHA-256 `b1e75717c27237b30d6417976158c18b07cb7f29b17df1de9761c04f1001f71a`) and the rows draft 07 (`od-p3-rows-step34-draft-07.md`, SHA-256 `cf98628d3e83e885788db4b33abef97e197ad7ed6d7048a376b5fa6cdbb00ef9`), committed as this contract, its plan and the rows OD-P3-142 to OD-P3-145 and OD-P3-148 of the PHASE 3 plan, with the two places on where the reports are kept that the Owner decided on 2026-11-09 at 12:31 +07 (§H item 3; the row "Review reports" of §R.1), after the review S34-a, held with PV9 in one fresh session, its two re-checks and the supplementary re-check that the Owner ordered (reports outside the repository: `s34a-pv9-review-report-draft-01.md`, `s34a-pv9-recheck-1-report-draft-01.md`, `s34a-pv9-recheck-2-report-draft-01.md`, `s34a-pv9-recheck-3-report-draft-01.md`); the MATERIAL and rule-4 findings of S34-a and PV9 closed by the Owner on 2026-11-09 at 12:10 +07; version 9 in force from the commit of its §17 row, `62e45483b98059b87ee9d53d81e78f779c8c8792`; the items labelled `[PROPOSED]` approved with it; the decisions of §0 taken, the two token rows excepted (they are not items of AG-0). AG-0 takes effect from the commit that records this row; Pha 0 starts only after that commit is pushed and the Owner has turned the `rtk` hook off |
| OD34-2 | the standing read list of §F.1 (L-1 to L-4, as scoped there); the read of the files of all of `src/models/` in the row "Read" of §F, under its two conditions, the SHA-256 at the base commit and `git diff --quiet`, and the further condition that no constant is copied into a message, a report or a record; and, of §F.2, the structure view, the path-list command and the tools of `step32-contract-r7/tools-rev3/`, each as the AG-0 message of 13:17 +07 grants it, item by item, in force from the commit that records this row and not before (U-8); the tools approved again with the Owner's own rerun of their self-test before the AG-0 message of 13:17 +07 (rows S1 to S5 of `ag0-tools-selftest-commands-draft-01.md`): the 14 files equal to `ag0-tools-rev3-draft-01.sha256`, the self-test exit 0, its output equal byte for byte to `selftest_r7-results-2026-10-26.txt`, the folder still holding 14 entries |
| OD34-3 | decision sheet draft 07 of the STEP 3.4 contract (`decision-sheet-step34-contract-2026-11-05-draft-07.md`, SHA-256 `29844f24bd14ec04fcc2b6f078b972b51041ca3cc6465e202b6df8347c092639`, 198 lines) and remedy table draft 04 (`review-remedy-table-draft-04.md`, SHA-256 `c349c12b47197afa3833ac62fba8d1ea4d106638d6b3db53edc792ad1691630d`, 55 lines), confirmed by the Owner on 2026-11-09 at 12:31 +07 under the definition of OD-P3-107 items (5) and (7): the sheet as the confirmed record of the Owner's decisions of 12:10 +07, the closures of S34a-1, S34a-2, S34a-3, PV9-1, PV9-2, PV9-3, PV9-8, PV9-9 and PV9-12 under item (4) included, and the table as the record of the code and destination of each NON-MATERIAL finding, the destination being version 9, the next required amendment, or the STEP 3.4 contract with its rows, the Owner having no other reading; the two files exist, were written before AG-0 and before every step those records affect, and are fit for this purpose; this confirmation grants no permission |
| OD34-4 | the blockers of §U at AG-0: U-1 done (version 9 committed at `e46b71025699309463b08f4eaa916b2571f6e972`, its T5 check by the Owner, its §17 row at `62e45483b98059b87ee9d53d81e78f779c8c8792`), and U-2, U-3 and U-4 with it; U-5 and U-12 by the rows OD-P3-142 to OD-P3-145 and OD-P3-148 committed with this contract; U-6 by the closures of 12:10 +07 (OD34-1, OD34-3); U-8 by OD34-2; U-9 cleared; U-10 by OD34-5; U-7 and U-11 are checks of Pha 0 and do not hold AG-0 |
| OD34-5 | the names of §0 (U-10), as the Owner decided them on 2026-11-09 at 12:31 +07 and the AG-0 message of 13:17 +07 confirms: branch `step-3-4-tuning`; new subfolders of `/Users/tranhien/credit09-test-copies/` for the copies; records folder `~/CREDIT09-local-drafts/step34-execution/`, not backed up; `docs/20-phase-3-tuning.md` and `docs/evidence/20-phase-3-tuning/`; `run_id` `step34-study-<nn>` and `step34-tmain-<nn>`; the accepted-case list `accepted-case-list-step34-01.json` in the records folder, SHA-256 `e02e09f567f33d6e5008af61717059e5631db79550dba3a3084260f8970347ae`, which no implementer, drafting or review session opens |
| OD34-6 | Amendment of §V row OD34-5, under OD-P3-143 of the PHASE 3 plan (the procedure), by the Owner's written decision of 2026-11-09 (13:54 +07), recorded in `owner-msg-step34-pha0-turn01-1354.txt` (SHA-256 `01162929953129ea6f7201882f65662814dea33c3f5ca72ecab2ae75c4cf1328`). Part amended: "records folder `~/CREDIT09-local-drafts/step34-execution/`, not backed up". New text: "records folder `~/CREDIT09-local-drafts/step34-execution/`, backed up like the other drafts after the path scan, the accepted-case list excepted, which is not backed up". Reason: the words "not backed up" came from a slip in the Owner's message of 2026-11-09, 12:31 +07, and were meant for the accepted-case list only; the records folder of STEP 3.3 is backed up in the same way (its contract, U-7); no control is relaxed: the path scan applies, nothing of the run records is copied there, and the list stays out. It takes the place of the part named and of no other part; it grants no permission by itself. |
| OD34-7 | Amendment of §F row "Modify (on the branch)", under OD-P3-143 of the PHASE 3 plan (the procedure), by the Owner's written decision of 2026-11-09 (19:15 +07), recorded in `owner-msg-step34-pha1-turn02-1915.txt` (SHA-256 `8c24afe850804741e8d43631c213ac5bc5f65960a6ad92ac2f0ab5ee96effb3d`). Part amended: "existing test files only to add tests". New text: "existing test files only to add tests, and one change in `tests/test_models_runner.py`: the function `test_woe_selection_constraint_fails_when_k_exceeds_the_eligible_count`, whose source text (lines 735 to 747 at the commit `d452c8e33dc51abdc6188585c039d147e3c47a99`, joined by newlines, with a final newline) has SHA-256 `2ea68d9a2f9170defb9cb693f015e9174047c48c226e3f614fcbd28c611952b9`, is renamed `test_woe_selection_constraint_fails_when_the_selection_is_short_of_the_eligible_list`, loses its parameter `tmp_path` and every statement before the comment that begins `The count comes from the eligible list`, and keeps that comment and the statements after it unchanged; the change is made by a script that finds the function by name, checks that SHA-256 and prints no text of the file; no implementer session otherwise reads that file". Reason: protocol version 9 §21.5 constraint (3) (O-6, OD-P3-146), committed before any result, has a K above the eligible count select every eligible predictor, which reverses what the removed assertions state, and §A item 1.7 requires that behaviour; no result of this test under the new code exists. No control is relaxed: the check of K = all that the function keeps stays, the tests of §A item 1.7 are added, and no implementer session reads the function. It takes the place of the part named and of no other part; it grants no permission by itself. |
| OD34-8 | Recording rule, for the re-check: when a launch ends at the first study with no complete trial, `best_params.json` still holds five entries (protocol lines 1403 and 1410): that study `BLOCKED` as it stands; each study not run `BLOCKED`, `params` null, `n_trials_started` and `n_trials_complete` zero, and the fields that exist only for a study that ran null; no other value of `study_status`. | `turn-report-17.md`, section 6, the message of 00:44 |
| OD34-9 | Reading recorded: `OD34-2`: its condition against copying constants applies to messages, reports and records, with an exception for the diff of a commit proposal. Plan section 3 rule 3 item 4 requires the diff before a commit. | `owner-msg-step34-pha1-turn04-2015.txt`, line 11; `owner-msg-step34-pha2-turn06-0126.txt` |
| OD34-10 | Reading recorded: §A item 1.8: the count limit is read as leaving room for the line of trials opened after the window, which M10 needs. | `owner-msg-step34-pha1-turn04b-2058.txt`, line 12; `owner-msg-step34-pha2-turn06-0126.txt` |
| OD34-11 | Reading recorded: Q3 changed to (b) on the row form only, and line 146 of the contract read as applying to the tuning runs: the plan-row form is taken only on the tuning launchers, through the keyword `allow_plan_rows`, default False. | `turn-report-11.md`, lines 224 and 225 |
| OD34-12 | Reading recorded, for S34-p to check: `--acceptance` is passed at the first launch of each tuning launcher, with row OD-P3-148 and its commit `bda04c0e8ee44ae76f50669cb918d4efba56296c`, although contract line 168 names the acceptances for a relaunch: every case on the list needs the commit of the row that accepts it, and a launch without it is refused (lines 1407 and 1408 of `src/models/runner.py` at `HEAD`, as the advisory session read them). | `owner-msg-step34-pha2-turn02-2355.txt`, line 10 |
| OD34-13 | Reading recorded, for S34-p to check: the re-run tolerance that contract line 165 lists among the inputs of the launchers is fixed in the code, and neither launcher has an option for it; its value is recorded in the run manifest of the tuned main run (`rerun_tolerance`, commit 4). | `owner-msg-step34-pha2-turn02-2355.txt`, line 12 |
| OD34-14 | Reading recorded: contract §D line 235, "never edits a test expectation after the result", concerns an expectation edited in response to a result. The change to the expectation of `test_study_with_no_complete_trial_is_blocked_and_the_launch_ends_blocked`, `tests/test_models_tuning_records.py` (the function at line 281 before commit 4), followed the Owner's decision on behaviour of 00:38 on 2026-11-10, in this order: the independent finding S34p-3; the decision of 00:38; the edit in commit `4b7c116ecf8b53e439c1a4aae6375ffe6264df68`, the same commit as that behaviour. The new expectation is narrower, and the gates were read again on copy `03-4b7c116ecf8b`. | `owner-msg-step34-pha2-turn03b-0038.txt`, lines 8 and 9; `owner-msg-step34-pha2-turn07-0155.txt` |
| OD34-15 | AG-1 granted by the Owner at 02:11 on 2026-11-10 (`owner-msg-step34-pha2-turn08b-0211.txt`): M3 to M6 PASS on copy `03-4b7c116ecf8b`; M7 PASS, as S34-c and S34-p hold no open MATERIAL or rule-4 finding, five findings having been closed at 01:55 after re-check 1; S34c-11, S34c-12, S34p-11 and S34p-12 have their destinations in the drafts. Merge commit `5314d2b1ed2b925235bc1855bde1e059874d4cbb`. |
| OD34-16 | Proof acceptances of Pha 1, by the Owner's lines: `pha1-proof-tests-copy01-draft-01.md` (SHA-256 `52fedf14a8786fe55a94edbf25749ee203ecb9801e9119fc4562c5a0d8de69d2`) at 22:19 on 2026-11-09; `pha1-proof-tests-copy02-draft-02.md` (SHA-256 `704f64cd97692f9a19d2ebc179b4a23c0b37309a1f7d28cd8cef155ab4a35574`) at 23:04 on 2026-11-09; `pha1-proof-tests-copy03-draft-01.md` (SHA-256 `f5ce6419fff9c84a5e966be056732eb0af9539447e281cf3ef3fa835afddd310`) at 01:12 on 2026-11-10, the gates of Pha 1 resting on copy `03-4b7c116ecf8b` alone. |
| OD34-17 | Findings closed by the Owner at 01:55 on 2026-11-10, under OD-P3-107 item (4), after the reviewer reported them resolved at re-check 1 (`owner-msg-step34-pha2-turn07-0155.txt`): S34c-1, S34c-2, S34p-1, S34p-2 and S34p-3, the last on the condition that `OD34-8` is committed before the study launch. |
| OD34-18 | Pha 1 gate: the Owner accepted the gate line of section 11 of `pha1-record-draft-01.md` at 23:30 on 2026-11-09, before AG-1; not recorded in the rows of AG-1. Kept as a row of its own: OD34-15 records AG-1 and OD34-16 the proof acceptances of Pha 1, and neither names the gate line of 23:30. Sources: `owner-msg-step34-pha2-turn01-2333.txt` line 10; `owner-msg-step34-pha4-turn03-1014.txt` line 9. |
| OD34-19 | Proof acceptances of Pha 2: the joining clause of §8 of P-ST draft 04, accepted with AG-1 at 02:11 on 2026-11-10; P-ST draft 04 (`pha2-proof-runs-draft-04.md`, SHA-256 `b834050953bb151a093f039393658f82d1719a3af5a3af4d0b3a2ea5f71eb56a`) accepted at 02:27 on 2026-11-10, its row C naming the contract at the merge commit. Sources: `owner-msg-step34-pha2-turn08b-0211.txt` line 7; `owner-msg-step34-pha2-turn09-0227.txt` line 4. |
| OD34-20 | Seal checks S-1 to S-3, run by the Owner in the Owner's terminal at "02:2x" on 2026-11-10, the Owner's own words, kept as written, before the study launch: exit 0. Sources: `owner-msg-step34-pha2-turn09-0227.txt` line 8; `owner-msg-step34-pha4-turn03-1014.txt` line 10. |
| OD34-21 | OD-P3-149 (study token row) approved by the Owner at 02:40 on 2026-11-10 for the one launch `step34-study-01`, committed at `96b882e2dc8fdb214a400085a1d741ecee8ba2be`. Sources: `owner-msg-step34-pha2-turn10-0240.txt` line 6; `owner-msg-step34-pha3-turn01-0741.txt` line 5. |
| OD34-22 | G-R granted at 02:48 on 2026-11-10, when the Owner ran launch 1 with the launch 1 block of P-ST draft 04. Parts of G-R (contract line 225): the run proof accepted (OD34-19); the seal checks (OD34-20); the study token row committed (OD34-21); M8 on the merge commit: ordered at 02:11 (`owner-msg-step34-pha2-turn08b-0211.txt` line 9), result same, `src` and `tests` of copy `04-5314d2b1ed2b` against copy `03-4b7c116ecf8b` with no line (`turn-report-22.md` line 44); the command set checked by the advisory session, recorded in the Owner's message of 02:27 from its line 6 (`owner-msg-step34-pha2-turn09-0227.txt` line 6; `owner-msg-step34-pha4-turn03-1014.txt` line 8). Sources: `owner-msg-step34-pha3-turn01-0741.txt` line 6; `owner-msg-step34-pha3-turn01-0741.txt` line 14; `owner-msg-step34-pha2-turn08b-0211.txt` line 9; `turn-report-22.md` line 44; `owner-msg-step34-pha2-turn09-0227.txt` line 6; `owner-msg-step34-pha4-turn03-1014.txt` line 8. |
| OD34-23 | M10 PASS at 07:41 on 2026-11-10 on the study report R-1; RF budget-limited, within the limit recorded in advance in protocol §19.12; no re-run, no wider window; a limitation of the STEP. Sources: `owner-msg-step34-pha3-turn01-0741.txt` line 12; `owner-msg-step34-pha3-turn01-0741.txt` line 12. |
| OD34-24 | G-s granted at 07:41 on 2026-11-10, for the tuned main run of the five models, whose T is FINAL. Sources: `owner-msg-step34-pha3-turn01-0741.txt` line 13. |
| OD34-25 | OD-P3-150 (T token row) approved by the Owner at 07:54 on 2026-11-10 for the one tuned main run `step34-tmain-01` from `step34-study-01` and the scorer's command on it; committed at `894b491228801028a5664380461809a9d78ef02f` (commit time 2026-11-10T08:02:39+07:00), after G-s. Sources: `owner-msg-step34-pha3-turn02-0754.txt` line 6; `turn-report-27.md` line 23. |
| OD34-26 | Acceptances of Pha 3: launch 2, R-2, the C-S block, launch 3 and R-3. Sources: `owner-msg-step34-pha3-turn03-0851.txt` line 13. |
| OD34-27 | Reading recorded: the `best_params.json` of the M11 row (contract line 250) is the file of the study run `step34-study-01`. Basis: contract line 85 puts it among the study outputs and line 88 in the storage check of a study launch; lines 103 to 114, on the tuned main run, do not name it; protocol §21.6 creates it from the study records; only the study launch writes it. Order of events: turn 3 of Pha 3 began at 08:53 and reported part 16 without evidence; the reading came at 09:00; M11 PASS took effect at 09:11. A reading of the contract, not an amendment under OD-P3-143; it changes no result. Sources: `owner-msg-step34-pha3-turn04-0900.txt` line 7; `owner-msg-step34-pha3-turn05-0911.txt` line 13; contract line 85; contract line 88; protocol line 1390; `turn-report-28.md` line 57; `turn-report-27.md` line 3; `turn-report-27.md` line 69; contract line 103. |
| OD34-28 | M11 PASS, in force from 09:11 on 2026-11-10, all eighteen parts with evidence (`pha3-record-draft-01.md` §4). Sources: `owner-msg-step34-pha3-turn05-0911.txt` line 13. |
| OD34-29 | Minor deviations accepted during Pha 3: draft 01 of the T token row, line 62; the `ls` of two manifest names, exit 1 against a stated exit 0; the advisor's wrong expectation `expected 25` for the WOE files; the exit 1 of `check_record.py`; the exit 0 of `diff -u` against a stated exit 1. Rules taken from them: free names are checked by a script that always exits 0; the exit of `diff` is never used as a check. Sources: `owner-msg-step34-pha3-turn02-0754.txt` line 7; `turn-report-26.md` line 93; `owner-msg-step34-pha3-turn05-0911.txt` line 11; `owner-msg-step34-pha3-turn05b-0919.txt` line 6; `owner-msg-step34-pha3-turn05c-0922.txt` line 4; `owner-msg-step34-pha3-turn05c-0922.txt` line 5. |
| OD34-30 | Pha 3 closed at 09:32 on 2026-11-10, on the Owner's words "Pha 3 xong". Sources: `owner-msg-step34-pha4-turn01-0933.txt` line 4. |
| OD34-31 | Pha 4 decisions of 09:55 on 2026-11-10: breakdown draft 02 approved (its line 1 still reading "draft 01", accepted, not edited); Q1, Q2, Q3, Q4, Q5, Q7, Q8 and Q10 answered (a); Q6 answered by neither option, the folder and `docs/20` names following OD34-5 and the file names inside the evidence-20 folder proposed in the drafts, for the Owner at AG-3; Q9 answered (b), S34-b checking the copy of `best_params.json` by the SHA-256 of C-4 against the manifest and by the schema of protocol §21.6, without reading it. Sources: `owner-msg-step34-pha4-turn02b-0955.txt` line 6; `owner-msg-step34-pha4-turn02b-0955.txt` line 7; `owner-msg-step34-pha4-turn02b-0955.txt` line 8; `owner-msg-step34-pha4-turn02b-0955.txt` line 9. |
| OD34-32 | Results of P4-2, run by the Owner in the Owner's terminal: the evidence-20 folder created; the copy of `best_params.json` of `step34-study-01` made, its SHA-256 equal to the source, `07f25b5281071a1f36ea3fb654148de8e0314d47bda3e345847c3eadc93f5b53`, and found in the study run manifest; the SHA-256 of `scores.json` of each model of `step34-tmain-01`: `lr_woe` `9b19977d945e2ee7818de4c642dbdbaa9ac88c6c676324b4f56b5f29304e9761`, `lr` `d8eb3258375b4e9e3331068e4b49c1f5ce8af7ae10bafd8fa8e42425cb8b0ee2`, `rf` `cbc623c87bad49ace6120dbacc8d4d9a48609f5ae66735041509cedc54731477`, `xgboost` `21092f30debe26024e026f93cd2c19010e1f2b906745f1f9238c9a82ab6723e8`, `lightgbm` `c915943458191bac0fd36ed8711750bd46ad66c8b18eede555698dd869ec7b1c`. Minor deviations of Pha 4 accepted: the exit 1 of `turn1_check.py`; the first C-6 command, a parse error with nothing run; at 10:59, a command sent by mistake that ran `build_drafts03.py --help` with its error output discarded and its exit forced to zero, which changed no file (the four drafts were written once, at 10:59:49), accepted at 11:03. Sources: `owner-msg-step34-pha4-turn02b-0955.txt` line 10; `owner-msg-step34-pha4-turn02b-0955.txt` line 10; `owner-msg-step34-pha4-turn01b-0942.txt` line 6; `owner-msg-step34-pha4-turn04b-1103.txt` line 6; `owner-msg-step34-pha4-turn04b-1103.txt` line 3; `owner-msg-step34-pha4-turn05-1116.txt` line 10. |
| OD34-33 | Decision sheets confirmed as the record of the Owner's decisions, as OD34-3 did at AG-0: the whole series `decision-sheet-2026-11-09-draft-NN.md` from draft 01 to draft 32, draft 32 recording the Owner's message of AG-3, each with its SHA-256 and line count: draft 01 `0d026185aecf843aef97b2f5568291c8046cce7aaff7f034b7562b7167626bda` (13 lines); draft 02 `98d9e0e6d5e7f7f31bd5c41d96e0d514470043195ee50d70feff5c67b24112e6` (22 lines); draft 03 `aab51699fccc9e58083dae1a47838874ccbcefd7d58a75ff51702ecf2e09db5a` (14 lines); draft 04 `7ceb2aa0ac4bf616c52cd0022f6351720984923fbcf4add732fab609d20823c5` (12 lines); draft 05 `32448c352ad6174b90493021f5050f62a19f3d312b47a269f9f3356633453852` (14 lines); draft 06 `e9b1a7aa5460f7746bf7a64ab515198356a8d4239c32c9729e5943cf9acaf082` (10 lines); draft 07 `2ab2eee39dd473575d43c50e08ed3f7f54606bf40616a9a85d65f6c61b81210a` (13 lines); draft 08 `c94e9f08ab8af2b05868a7ccf055ad29f17db111b1baa03012f7160cf1f051fc` (13 lines); draft 09 `878906bb9e0f22b32928da4b93c268daa38d3b0ae2c38d8818ea12ac52dd8059` (15 lines); draft 10 `c0297869ea48792ff42c96df8c154becdb74acfcbad0b1a5da15862c348f5175` (13 lines); draft 11 `ac643f6c2325c65ffbcda150e2ed6e5eaa103a9b5aabe892560ddd7864016897` (15 lines); draft 12 `be9f9168ea9f00ff812cc4b30b7c95ea10d9652b5f2df1fa95c38dad835de318` (10 lines); draft 13 `168d5963a9b4922bba2230b899932fcb2ef2d076b3eaab8de5f2b950543da8dd` (16 lines); draft 14 `a9d9e88f9eb201014bb17fd21c31b690fb9267cc53494a84b4ada3ca55626341` (18 lines); draft 15 `a2187b6785393d1ee1af4f035bcf21febbbebac3e1a674e1a905404b4b9b6788` (17 lines); draft 16 `a747b317c32d62d98731064d8daafb8a4dfd137cd0b33396b0035a473cb474ee` (15 lines); draft 17 `571409e473d3431f4b3243ae46688ed24e40ba7274744e10749bbf51c969ac87` (17 lines); draft 18 `b124d3da0ab8d52a01f544e4f0a19bea4d8361f3d8611d441ef9fc91ab349b9e` (14 lines); draft 19 `53a5a135b0f9bb1ee4ef6fbecd1e8191c0ca86955f17ae0763f26be8641d46fa` (16 lines); draft 20 `b924a78c91aa4ad0421b7ea37e7f12a3cdfe95b865b7a3776c5b24438bc7c327` (14 lines); draft 21 `dfd2a276f1111ffc646664a32b91337e56ba3c926b5435b7c160b5be06533fed` (16 lines); draft 22 `b2ce8caa6bc582f86e414964fe19efa9b77e9bb7e3faa939d64bcd4fa266a457` (13 lines); draft 23 `f40586056fae6feaa8f185dd5f9f32df00b8ce96e98e77240cb68939a2dc1c7a` (21 lines); draft 24 `a6bbfadd232d4df6d6638ab61c282496fe91ed84496d22690f4b8fafcbaa1269` (21 lines); draft 25 `6c93a41d09bbd78ceb547015e73bcfc6196f5dc747d69f7fb1668be08fab518b` (21 lines); draft 26 `71350566f02f3dbcbfd34e3dd32e8d48faa383840d08b63a059dc7f9effc2f7d` (20 lines); draft 27 `2da8b2a5cba996c22f97c5b9a4d658ba5e2c495db87bd20ae4ba5858c87edd39` (22 lines); draft 28 `954a9951e582621b7a6f4e622771e2aec1329a764a231c90dfd350682ee2586c` (10 lines); draft 29 `9d5fc49d033b86dc3104f9bbbc37e8614ef5ff951f3c370ead3d952d5fcbcf23` (13 lines); draft 30 `f5d05df734c059bc0f06989a4cce38d1a0422b1f4f203700a16c7be0b50cc7d2` (17 lines); draft 31 `6356a36f346f6e26fe65c0fccbc984ff5fba7765e36f012ea5e1758dfb06bfdb` (15 lines); draft 32 `3e4504dc19d3c2ec5f2eeec671d57e343428e4335430fa7ada1a1a3dca6defc1` (15 lines). The sheets written before AG-1 are confirmed here, at AG-3, one gate late (contract §R.1 line 397). Sources: `owner-msg-step34-pha4-turn04-1053.txt` line 8; `owner-msg-step34-pha4-turn05-1116.txt` line 5. |
| OD34-34 | Limitations S34c-13 and S34c-14, two OBSERVATIONS of the code review of Pha 2, recorded among the limitations of the STEP by the Owner's decision of 01:55 on 2026-11-10 and stated in evidence 20, L-11, in the evidence's own words, with the review report named by its name and SHA-256 (`s34c-recheck1-report-draft-01.md`, `0eaa53e60560365811beca4ce528a989174cb583ae2d3b1b34bc7d8a4e6cd729`). Sources: `owner-msg-step34-pha2-turn07-0155.txt` line 11; `s34c-recheck1-report-draft-01.md` line 64; `s34c-recheck1-report-draft-01.md` line 68; `owner-msg-step34-pha2-turn07-0155.txt` line 3. |
| OD34-35 | Review S34-b of the STEP 3.4 outputs, initial review, in a fresh session under the Owner's brief of 10:30 on 2026-11-10: report `s34b-review-report-draft-01.md` (SHA-256 `ff52c743634823002c08c39e21da7c92fcd13ff5e0f995a3bcef84671ee06d6d`) and turn report `s34b-turn-report-01.md` (SHA-256 `30806660f98b79039166e225d9b9e706d024e7a2b9a9acb5ea03fe7c6c73f67f`). Verdict PASS WITH CONDITIONS: no MATERIAL finding, no rule-4 finding, none under OD-P3-107 item (3); S34b-1 to S34b-7 NON-MATERIAL; S34b-8 to S34b-12 OBSERVATION. The Owner's decisions of 10:53 on 2026-11-10: K1, the five minor deviations that the review session reported accepted; K2, the seven NON-MATERIAL findings remedied in new drafts with no re-check, the advisory session checking the new drafts, the Owner closing the findings and deciding M12 after that; K3, the sheets of OD34-33; K4, the reading of OD34-36; K5, the limitations of the code review stated in the evidence's own words; K6, the record of OD34-37; K7, S34b-9 recorded as limitation L-12, S34b-12 answered in E-12, and S34b-8, S34b-10 and S34b-11 remedied as the review proposes. Sources: `owner-msg-step34-pha4-turn04-1053.txt` line 3; `owner-msg-step34-pha4-turn04-1053.txt` line 6; `owner-msg-step34-pha4-turn04-1053.txt` line 7; `owner-msg-step34-pha4-turn04-1053.txt` line 12. |
| OD34-36 | Reading recorded: for a scored configuration, the record of the `dec060_status` of T is the scores file of each model, not the run manifest, which is complete before the scorer runs and does not list the scores files (protocol line 1334); the wording of protocol §18.3 (lines 998 and 999) and §21.4 (line 1333) is amended at the next amendment of the protocol (S34b-3). Sources: `owner-msg-step34-pha4-turn04-1053.txt` line 9; protocol line 998; protocol line 1333; protocol line 1334. |
| OD34-37 | Pre-launch checks and copies of the three launches: the lines that the blocks print before the launcher were kept verbatim for launch 3 only; for launches 1 and 2, launcher exit 0 and block exit 0 show that every check of the block passed, since each check ends the block with exit 2 (P-ST draft 04 lines 143 to 164 and 253 to 275; launch 3, lines 340 to 356). Copy folders of the M8 check before each launch, read by the Owner with `ls` in the Owner's terminal: launch 1 `05-96b882e2dc8f`, launch 2 `06-894b49122880`, launch 3 `07-894b49122880` (the name is built by P-ST draft 04 lines 153, 263 and 350) (S34b-4). Sources: `owner-msg-step34-pha4-turn04-1053.txt` line 11; `pha2-proof-runs-draft-04.md` line 158; `pha2-proof-runs-draft-04.md` line 268; `pha2-proof-runs-draft-04.md` line 355; `pha2-proof-runs-draft-04.md` line 153; `owner-msg-step34-pha3-turn03-0851.txt` line 8. |
| OD34-38 | M12 PASS and AG-3 granted by the Owner at 11:16 on 2026-11-10. M12: the review S34-b complete, with no MATERIAL or rule-4 finding open; S34b-1 to S34b-7 closed, remedied in the new drafts and checked by the advisory session (K2); S34b-8 to S34b-12 recorded as handled. AG-3: M11 PASS, the drafts of evidence 20 and `docs/20` present, M12 PASS. Q1 and Q2, option (c): evidence 20 of STEP 3.4 publishes no per-fold ROC-AUC, Brier score or log loss of T; the values stay in the scores files, named only by their SHA-256 (evidence 20, E-7), and are published at the later step that compares the models. The reports R-1, R-2 and R-3 enter the evidence-20 folder under their names; the folder holds `tuning-evidence.md`, `best_params.json`, `study-report-01.md`, `tuned-main-report-01.md` and `tuned-main-report-02.md`, the three reports and `tuning-evidence.md` being written into it at the docs commit of Pha 5. The rows OD34-18 to OD34-38 are committed on `main` by the Owner, after the advisory session checks the command set. Sources: `owner-msg-step34-pha4-turn05-1116.txt` line 5; `owner-msg-step34-pha4-turn05-1116.txt` line 6; `owner-msg-step34-pha4-turn05-1116.txt` line 7; `owner-msg-step34-pha4-turn05-1116.txt` line 8; `owner-msg-step34-pha4-turn05-1116.txt` line 9; `owner-msg-step34-pha4-turn05-1116.txt` line 11. |
| OD34-39 | Pha 4 closed at 11:45 on 2026-11-10, on the Owner's words "Pha 4 xong". Pha 5 (closure of the STEP) opened by the Owner at 11:46 on 2026-11-10, in the order of the STEP 3.4 plan line 42: docs commit, then the final run (the suite on the copy of that commit, M8), then the record-only commit; the seal checks S-1 to S-3 at closure run by the Owner; M1, M2, M8, M13; AG-4. The docs commit holds exactly six files: `docs/20-phase-3-tuning.md`; in `docs/evidence/20-phase-3-tuning/`: `tuning-evidence.md`, `best_params.json` (the Owner's copy), `study-report-01.md`, `tuned-main-report-01.md`, `tuned-main-report-02.md`; the citation table of the drafts does not enter a committed file. M1 at the start of Pha 5 and of each of its turns: `equal`. Sources: `owner-msg-step34-pha5-turn01-1146.txt` line 4; `owner-msg-step34-pha5-turn01-1146.txt` line 12; `owner-msg-step34-pha5-turn01-1146.txt` line 13; `turn-report-35.md` line 10; `turn-report-37.md` line 10. |
| OD34-40 | Pha 5 decisions on the drafts: at 11:59 on 2026-11-10, Q1 (a) and Q2 (a), the final drafts 02 of the two docs files made from the final drafts 01 without the drafting preamble and the citation keys from R-4 on, the three open cells of evidence 20 given their texts; at 12:05, the tables E-2 and E-3 without their column Source and R-1 to R-3 of E-1 read as report names, accepted; at 12:15, the breakdown `pha5-breakdown-draft-01.md` (SHA-256 `128c8f6a672026ebc3ce34b9ec1e9c8a2f16a9e2f6b639d9e25b6a264ad042ee`) approved, Q3 to Q9 answered (a), the copies of STEP 3.4 deleted after the record-only commit is pushed, the first two copies named `01-a427ff361364` and `02-ad7be296727d` by the Owner's `ls`, the path of the outputs kept by the `rtk` hook given by the Owner at step P5-14. Sources: `owner-msg-step34-pha5-turn01b-1159.txt` line 5; `owner-msg-step34-pha5-turn01b-1159.txt` line 6; `owner-msg-step34-pha5-turn01c-1205.txt` line 7; `owner-msg-step34-pha5-turn01d-1215.txt` line 7. |
| OD34-41 | Docs commit by the Owner, under the command set `pha5-owner-commands-draft-03.md` (SHA-256 `283e1b39797fb543b070ad8c12723931895eec2750ae80909806cbde57af490b`), approved by the Owner at 12:28 on 2026-11-10 for blocks 1, 2, 3 and 4a: blocks 1 and 2 copied the three reports and the two docs files into the repository, every SHA-256 OK, block exit 0; block 3 made the docs commit `049e4ebc3360113d912fe22b9d93b04cde507c5d`, parent `2d6468522efad3fe429c64b4278ffd24239fff48`, six files, the hygiene test passing, pushed, `main` equal to its origin. The SHA-256 of `tuning-evidence.md` at that commit is that of `tuning-evidence-final-draft-02.md`, `371d26497b785d270e6c42bee7fe127ba5c543339b3af3c7562762c103ec4280`, which blocks 2 and 3 checked. Sources: `owner-msg-step34-pha5-turn02-1228.txt` line 6; `owner-msg-step34-pha5-turn03-1248.txt` line 4; `owner-msg-step34-pha5-turn03-1248.txt` line 5; `pha5-owner-commands-draft-03.md` line 14. |
| OD34-42 | Final run: the proof P-FR34, `pfr34-final-run-proof-draft-01.md` (SHA-256 `087698bdf75adc6591dca16d09ec6f3f9a73d097dc6c982970443ed675601db8`), accepted by the Owner at 12:28 on 2026-11-10 with its four script pins `9a7b7361bbcea2577b46846d920f5b0b4bedd21eaa1735a936dedc3928aa6eeb`, `7999162b73f501d2f46ca97479fd8ab3706a40486628b4cc6f5abee7f619ef6b`, `080bd40e8a7e1600aefc56e5e985acc46277cba9284609f0eeba6243a725355b` and `219ce85e2c3da4b20440c84de137d4f54ecffec9e80325ab58650a98e450911e`, its mention-lines count of 3 accepted as a count, as in its source. Run by the Owner in the Owner's terminal: block 4a `M8: same`, copy `08-049e4ebc3360`; block 0 the configuration file OK; run 1 pytest exit one, only BJ and BK failed, LH passed, its result files every check line pass; run 2 pytest exit zero, every row passed; run 3 pytest exit one, only S failed, T and W passed, the result file of S showing fail as the known-failure set expects, the others every check line pass; run 4 pytest exit zero, every row passed; run 5 `access_scan: violations in the new files: none`; run 6 pytest exit zero, every row passed; every run with the tree lines of P-FR34 §8. Decided by the Owner at 12:48: the final run as P-FR34 predicts; M5 PASS, M3 and M4 PASS (run 6), M6 PASS (the result files), M2 scan part PASS (run 5), M8 PASS (block 4a). Sources: `owner-msg-step34-pha5-turn02-1228.txt` line 7; `owner-msg-step34-pha5-turn02-1228.txt` line 8; `owner-msg-step34-pha5-turn03-1248.txt` line 6; `owner-msg-step34-pha5-turn03-1248.txt` line 7; `owner-msg-step34-pha5-turn03-1248.txt` line 8; `owner-msg-step34-pha5-turn03-1248.txt` line 9; `owner-msg-step34-pha5-turn03-1248.txt` line 10; `owner-msg-step34-pha5-turn03-1248.txt` line 11; `owner-msg-step34-pha5-turn03-1248.txt` line 12; `owner-msg-step34-pha5-turn03-1248.txt` line 13; `owner-msg-step34-pha5-turn03-1248.txt` line 18. |
| OD34-43 | Seal checks S-1 to S-3 at closure, run by the Owner in the Owner's terminal at 12:47 on 2026-11-10: S-1 "exit 0"; S-2 exactly one commit, `4791de8c9a5614aaeec9b760b57294c82faefc48`; S-3 "unlock_count = 0", "events = 0". Decided by the Owner at 12:48: as at Pha 0; M2 and M13 PASS. Sources: `owner-msg-step34-pha5-turn03-1248.txt` line 14; `owner-msg-step34-pha5-turn03-1248.txt` line 18. |
| OD34-44 | Decision sheets of Pha 5, the record of the Owner's messages, entering the contract at AG-4 (contract §R.1 line 397): `decision-sheet-2026-11-09-draft-33.md` `75899596ef16cff351b0b6063f24f291d0db371ef30cf8e3f538917e6d4aa15d` (12 lines), P5-1; draft 34 `6cad82c83f4bccf3a59c3655994ef20b39b4ff553f8d6495a33d74b7a0f9caf4` (12 lines), P5-2; draft 35 `566db53d404a309d0901b3a1ef3b63981896d6c0ecd1ef6095911767b2a10414` (13 lines), P5-3. The messages P5-1b, P5-1c and P5-1d are kept verbatim in the records folder as files and recorded in the turn reports 35 and 36. Sources: `owner-msg-step34-pha5-turn01-1146.txt` line 18; `owner-msg-step34-pha5-turn02-1228.txt` line 13; `owner-msg-step34-pha5-turn03-1248.txt` line 26. |
| OD34-45 | Deviations of Pha 5 accepted by the Owner: the exit 1 of `p5t1_check.py`, a check whose pattern did not match the line of `best_params.json` in P5-1, every other check passing, accepted at 11:59; the flags of the six-digit column of the pre-backup scan on `pha5-owner-commands-draft-01.md` and `turn-report-34.md`, the name of the roadmap folder repeated on one line, not a figure of the data, harmless, the two files backed up unchanged, decided at 12:05; a forbidden command sent by mistake, `python3 -I -c` printing one character with its standard error redirected and piped into `head`, exit 1, no file read or written, accepted at 12:15; the mention-lines count of 3 in P-FR34, a count as in its source, accepted at 12:28. Sources: `owner-msg-step34-pha5-turn01b-1159.txt` line 4; `owner-msg-step34-pha5-turn01c-1205.txt` line 4; `owner-msg-step34-pha5-turn01d-1215.txt` line 6; `owner-msg-step34-pha5-turn02-1228.txt` line 8; `owner-msg-step34-pha5-turn03-1248.txt` line 20; `turn-report-35.md` line 22; `turn-report-35.md` line 54; `turn-report-35.md` line 326. |
| OD34-46 | M13 PASS and AG-4 granted by the Owner at 12:48 on 2026-11-10: the docs commit (OD34-41), the final run (OD34-42) and the seal checks at closure (OD34-43) done; every gate of STEP 3.4 PASS at its point or decided by the Owner. The record-only commit, holding the journal entry of STEP 3.4, the status lines of the contract and the plan and the rows OD34-39 to OD34-46, is allowed; after it is pushed, the Owner deletes the copies of STEP 3.4 and the outputs kept by the `rtk` hook. Sources: `owner-msg-step34-pha5-turn03-1248.txt` line 18; `owner-msg-step34-pha5-turn03-1248.txt` line 19; `owner-msg-step34-pha5-turn03-1248.txt` line 21; `owner-msg-step34-pha5-turn01d-1215.txt` line 7. |
