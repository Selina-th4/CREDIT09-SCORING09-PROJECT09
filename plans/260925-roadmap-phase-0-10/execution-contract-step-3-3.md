# STEP 3.3 — Baseline, pilot, measured times: execution contract (approved at AG-0: draft 09)

**Status:** `[APPROVED AT AG-0 — Owner, 2026-11-01 02:43 +07; OD33-1]`. This is draft 09 of the STEP 3.3 execution
contract (`execution-contract-step-3-3-draft-09.md`, SHA-256
`1eeccf479c9256a48d9785ef338924e50853926556ea97cf72b9747faafaea33`), approved at AG-0 after the review S33-a and its
two re-checks (reports in `plans/reports/step-3-3-shared-review/`), its MATERIAL and rule-4 findings closed by the Owner
under OD-P3-107 item (4) and its NON-MATERIAL findings recorded under item (7), in decision sheet C33 draft 13,
confirmed at AG-0 (OD33-3). This file holds that draft with the AG-0 fill-ins only: this title, this status line, the
heading of §V and the `OD33-n` rows of §V; a later change follows OD-P3-134. It is written against protocol version 7,
committed at `6e5fa7a32150ba819b8302dd40dc597fcf29194d` and in force from its §17 register row at
`69a456ae8d389c6f65a41fde62747d27e3b0d506`; every reference to it carries the tag `[V7]`. The items still labelled
`[PROPOSED]` are approved with this contract (OD33-1). The standing read list of §F.1 (L-1 to L-7), items 1 to 8 and
G-1 to G-3 of §F.2 and `git archive` with the path list of §E are granted (OD33-2), whatever the `[NOT GRANTED]`
labels say. The tools of §F.2 are those of `step32-contract-r7/tools-rev3/`, approved with the Owner's own rerun of
their self-test before the AG-0 message (OD33-2). The governance rows OD-P3-133 to OD-P3-136 are committed in the PHASE
3 plan with this contract. Pha 0 starts only after the AG-0 commit is pushed and the Owner has turned the `rtk` hook
off (U-9).

**Amendments (OD-P3-134):** `OD33-5`, §A item 1.3, decision (i): stage 1 of the timing run launched again when stage
2 is to be launched on another commit of `main`, and the timing record of two stages of the same commit; committed on
its own on `main` on 2026-11-02.

**Labels:** `[OWNER-DECIDED]` cites the Owner's timed decision or row. `[PROPOSED]` is not an approval. `[CHƯA CHỐT]`
marks a value the Owner decides at AG-0. `[NOT GRANTED]` marks a permission that takes effect only when the Owner
grants it. `[UNVERIFIED]` marks a claim not checked. `[I]` marks an inference. `[V7]` marks a reference to protocol
version 7, committed at `6e5fa7a32150ba819b8302dd40dc597fcf29194d` and in force from its §17 register row at
`69a456ae8d389c6f65a41fde62747d27e3b0d506`, byte-equal to `protocol-phase-3-v7-draft-04.md` (SHA-256
`4acfea8c7899504530079f012d907eb9e610fd01125c8158a2db9cfa96db99d6`), against which every such reference was checked on 2026-10-31. §0 lists the status of each decision.

## Document control

| Item | Value |
|---|---|
| Phase / step | PHASE 3 / STEP 3.3, the fourth STEP of PHASE 3 |
| Base | the `main` commit that holds the version 7 register row (`execution-plan-phase-3.md` §17), OD-P3-131, OD-P3-132, the STEP 3.3 governance rows (§S) and this contract with its plan; recorded at Pha 0 with `git rev-parse HEAD` on `main`; the branch is created by the Owner from it (§B item 7) |
| Predecessor | STEP 3.2 closed at AG-4 on 2026-10-29 (`OD32-50`); evidence 18 and `docs/18-phase-3-model-code.md` |
| Protocol in force | version 7 from AG-0 (§B item 2); version 8 from AG-2, the amendment that fills slot S1 (§A item 7). Section numbers below are those of protocol version 7 as committed at `6e5fa7a32150ba819b8302dd40dc597fcf29194d` `[V7]` |
| Plan | `execution-plan-step-3-3.md` `[PROPOSED]` in this folder (draft `execution-plan-step-3-3-draft-09.md`) |
| PHASE plan | `execution-plan-phase-3.md`: STEP 3.3 card (§5), common rules (§3), output paths (§4), runner requirements (§11), decision record (§16) |
| Decision rows applied | OD-P3-3 (a test runs only after its safety proof); OD-P3-12 (artifact locations); OD-P3-22 (timing run, option B); OD-P3-29 (decision codes); OD-P3-39 (seed 42); OD-P3-6, OD-P3-30, OD-P3-40, OD-P3-41, OD-P3-46, OD-P3-68, OD-P3-85 (with OD-P3-22, the rules of protocol §19 as its header cites them `[V7]`); OD-P3-86, OD-P3-90, OD-P3-96, OD-P3-98, OD-P3-100, OD-P3-102 (the rules of §19.9 and §19.10 `[V7]`); OD-P3-42 (the decision record never read); OD-P3-48, OD-P3-53, OD-P3-59 (staging and commits by the Owner; hygiene test); OD-P3-54 (DEC-060 source); OD-P3-89 (evidence 09 not accessed by the implementer); OD-P3-104 (the approval-check tests carried to this contract); OD-P3-107, OD-P3-108 (review stop rule; the journal as confirmed record); OD-P3-116 to OD-P3-119 (S2, S4, S3, UD-63); OD-P3-128 (UD-63 result and the STEP 3.3 stop); OD-P3-131, OD-P3-132 (version 7); the STEP 3.3 governance rows of §S |
| Open items handled here | UD-13 (S1 values, by version 8); UD-71 (an `OD-P3-n` row before the first fit, §F.4); UD-61 noted only (learning curves, deferred until after the timing report; none enter the matrix) |
| Gate names | AG-0 to AG-4, G-R and G-a of §C; M1 to M16 of §D; local to this contract |
| Decision codes | `OD33-n` for decisions inside this STEP (OD-P3-29), absent from the PHASE 3 plan and the protocol at `main` `69a456ae8d389c6f65a41fde62747d27e3b0d506` and from the STEP 3.2 contract (checked on 2026-10-31), the journal checked at Pha 0 (U-4); `OD-P3-n` rows for decisions taken from this STEP's evidence (§S) |
| Language | English (repository artifact) |

## 0. Decision status at AG-0

| Item | Status | Effect in this contract |
|---|---|---|
| Pha breakdown | **OWNER-DECIDED as basis** (C33-Q1 (a), Owner, 2026-10-31 21:20 +07): Pha 0 to 12 of `step33-pha-breakdown-draft-01.md`, its three code Pha merged into one by C33-Q2 (b), so Pha 0 to 10 here; binding only at AG-0 | plan §3 |
| Shape of the code work | **OWNER-DECIDED** (C33-Q2 (b), Owner, about 2026-10-31 21:45 +07, replacing (a)): one code Pha, Pha 1, with the fit path, the scoring path and the report tool, then the full suite and the S8 checks run again, under one proof and one acceptance by the Owner; every test, gate and stop condition of the three code Pha of draft 02 kept | §A items 1 to 3; §E; §R |
| Code under the two runs | **OWNER-DECIDED** (C33-Q3 (a)): the Owner merges the branch into `main` at AG-1; the timing run and the U scoring run run on the merged code, checked before each run launch by M8 (C33-Q38; S33a-9); a later code change needs a new timing run or the Owner's decision | §A item 4; §R; M8 |
| Who launches a run that reads `data/` | **OWNER-DECIDED** (C33-Q4 (a)): the Owner, in the Owner's own terminal, from a command set the advisory session checks; the implementer reads only the output of the report tool | §A item 4; §F; §G |
| How every number of a run is handled | **OWNER-DECIDED** (C33-Q5 (a)) | §F.2 item 8; §F.3 |
| Band edges of protocol §22 `[V7]` | **OWNER-DECIDED** (approach C33-Q6 (a); edges C33-Q19 (a), Owner, 2026-10-31 21:37 +07; the stage bands above two hours C33-Q35, Owner, 2026-11-01 00:02 +07, S33a-6): the edges of §F.3, in force with this contract from AG-0, before the timing run (W-5 (a)) | §F.3 |
| Known failures after the version 7 code | **OWNER-DECIDED** (C33-Q7 (a)) | §A item 6; M5; M16 |
| Content of the UD-71 row | **OWNER-DECIDED** (C33-Q8 (a), its read path and check location as amended by C33-Q28 (A), Owner, 2026-11-01 00:02 +07, S33a-1; its reference by C33-Q29 (a), 00:22 +07; the hash definition by C33-Q43 and the command on evidence 09 by C33-Q44, 01:16 +07, S33a-21, S33a-22): the parent process of each run, launched by the Owner, calls `splits.load_development` once per run; the identifier check runs there, before any fold-job, against the pinned hash of the Development identifiers, the loaded identifiers hashed under the definition the Owner confirmed by a new function that uses `hashlib` only (§A item 1.9; §F.4); the fold-job children receive the rows by pipe and never import `splits`; the return form confirmed through Q-7 (C33-Q34); the row committed at Pha 3, after O-1 to O-5 are settled (PV7-6 (b)) | §A items 1.9 and 2.6; §F.4; M9 |
| Means of protocol §19.10 item 4 step 9 `[V7]` | **OWNER-DECIDED** (C33-Q9 (a)): the `[MANIFEST-SHA256: <h>]` marker | §A item 2 (2.3) |
| Governance rows | **OWNER-DECIDED** (C33-Q10 (a)): tier B and the amendment procedure re-scoped to STEP 3.3, and a row naming the review subjects, committed at AG-0 | §S |
| Review subjects | **OWNER-DECIDED** (C33-Q11 (a)): S33-a; S33-c with S33-p in one fresh session; PV8; S33-b | §H |
| DEC-060 source check at scoring | **OWNER-DECIDED** (C33-Q12 (a)): none; the scorer applies the registered rule and never touches the evidence file | §A item 9; M14 |
| Drafting before version 7 | **OWNER-DECIDED** (C33-Q13 (a)): S33-a starts only after version 7 is committed | §H; §U |
| Effort | **OWNER-DECIDED as an estimate** (C33-Q14 (a)) | §T |
| Schedule | **OWNER-DECIDED** (option B, Owner, about 2026-10-31 21:45 +07): by 3 November, the timing run (stage 1 and stage 2) and the budget proposal; on 4 and 5 November, version 8 (slot S1), the U scoring run, the DEC-060 check and the closure; stage 2 and the U scoring run overnight; the Owner answers the gates quickly; no control relaxed, no review dropped | §T |
| Reading the files STEP 3.2 created | **OWNER-DECIDED** (C33-Q16 (a), Owner, 2026-10-31 21:37 +07): read in full in the repository working tree under the conditions of §F, row "Read"; in a copy only through the structure view; a permission for the Pha sessions of this STEP from AG-0, not for the sessions that draft this contract | §F; §Q |
| Review of the U scoring-run proof | **OWNER-DECIDED** (C33-Q17 (a)): the Owner's acceptance only; the launcher, the allowed-file rule and the approval check it relies on are reviewed in S33-c | §E; §H |
| Code reads of the review S33-a | **OWNER-DECIDED** (C33-Q22 (a)): `fold_procedure.py`, `runner.py`, `scorer.py`, `artifacts.py` and `pipeline_onehot.py` of `src/models/`, by `git show main:` | §H |
| Decision on a UD-63 case 2 or 3 fold-job | **OWNER-DECIDED** (C33-Q23 (a)): accepted by an `OD33-n` row and an accepted-case list, or the STEP stopped; the acceptance row committed before the relaunch (C33-Q38; S33a-14) | §A items 1.3 and 1.8; §R.1 |
| Timing-run launcher | **OWNER-DECIDED** (C33-Q32, Owner, 2026-11-01 00:02 +07; S33a-4, marked rule-4 by the Owner): a launcher command in `runner.py` for stage 1, stage 2 and a relaunch, in Pha 1 | §A item 2.6 |
| How the timing evidence of several runs reaches the scorer | **OWNER-DECIDED** (C33-Q33 (a), Owner, 2026-11-01 00:22 +07): one timing record across the runs, written by the launcher after stage 2 in the form the scorer already reads, each entry tied to the SHA-256 of its run manifest; a relaunched stage enters it only with its committed `OD33-n` acceptance row; the scorer and its approval check not changed; its directory, file name, `run_kind`, one-entry rule and source rule fixed in §A item 2.6 (C33-Q45, Owner, 2026-11-01 01:16 +07; S33a-23) | §A item 2.6 |
| Scoring under a `RUN: <run_id>` approval | **OWNER-DECIDED** (C33-Q36; S33a-11): the scorer's `RUN: <run_id>` branch stays closed in STEP 3.3 | §A item 2.3 |
| Protocol wording of the A2 string values (OD32-38) | **PENDING until AG-2** (C33-Q37; S33a-15): considered with version 8; it does not hold AG-0 (C33-Q42 (a), Owner, 2026-11-01 00:22 +07) | §A item 2.4; §U |
| The runs that write the O-2 per-fold records | **OWNER-DECIDED** (C33-Q39 (a), Owner, 2026-11-01 00:22 +07; S33a-12): none in STEP 3.3; the U scoring run persists the U-job predictions only (§19.10 item 1 `[V7]`); the O-2 writer is built and tested in Pha 1 for the later STEPs | §A item 1.6 |
| Branch, copy root, STEP 3.3 records folder, evidence names, `run_id` forms, report path | **OWNER-DECIDED** (C33-Q18 (a)): branch `step-3-3-timing`; copy root `/Users/tranhien/credit09-test-copies/`, new subfolders; the STEP 3.3 records (proofs, day's decision sheets, the report tool's outputs in published forms) in `~/CREDIT09-local-drafts/step33-execution/`, the STEP 3.3 records folder, nothing of `artifacts/` ever copied there (C33-Q25 (a); C33-Q30, S33a-2); `docs/19-phase-3-timing-and-baseline.md` and `docs/evidence/19-phase-3-timing-and-baseline/`; `run_id` `step33-timing-<nn>` and `step33-uscoring-<nn>`; a third directory form, `step33-record-<nn>`, for the timing record of §A item 2.6 `[PROPOSED]`, outside the prefixes of the two `run_id` forms (C33-Q53; S33a-29); the S33-a report `plans/reports/step-3-3-shared-review/s33a-initial-review-report.md` | §E; §F; §H; §R |
| Tools of §F.2 | **OWNER-DECIDED** (C33-Q20 (a)): the STEP 3.2 tools of `step32-contract-r7/tools-rev3/`, unchanged, approved again with the Owner's rerun of their self-test at AG-0 | §F.2 |
| Report tool | **OWNER-DECIDED** (C33-Q21 (a)): `src/models/run_report.py` on the branch, tested on synthetic records, reviewed at S33-c | §A item 2 (2.5) |
| Interpreter | `/Users/tranhien/venvs/credit09-py312/bin/python`, outside the repository (as STEP 3.2) | §E |
| `rtk` hook | turned off by the Owner for the STEP 3.3 sessions before Pha 0; checked at Pha 0 (as STEP 3.2, OD32-13) | §E; M2 |
| D10 (27 December), D11 (Streamlit fallback, rubric) | **PENDING**; not commitments of this contract; they do not hold AG-0 (C33-Q46, Owner, 2026-11-01 01:16 +07; S33a-24) | §T; §C AG-0 |

## A. Scope

1. **Fit-path code (Pha 1), on the branch.** Files of `src/models/` written in STEP 3.2 (`docs/18`, "Code"):
   1. LightGBM `data_random_seed=42` as a fixed setting and `subsample_for_bin` written out at the wrapper default, in
      `fold_procedure.py` (protocol §9.6, §10.5, §17.2 `[V7]`; OD-P3-131 item (1)); the run manifest's `seeds`
      records `data_random_seed` (PV7-15 (c)); a test that an explicit `data_random_seed` overrides the one drawn from
      the seed that `random_state` sets, the first test of that override (PV7-17); the library-check row C (P5-R2 run 3
      row C) read again against PV7-15 (a), the basis of the inference that T passes (C33-Q37; S33a-15); a test that
      pins the condition of OD-P3-131 item (1) that `data_random_seed` is a seeded component kept at 42 in S8 check 5,
      which changes the estimator `random_state` alone (protocol §9.6, §17.2 `[V7]`; C33-Q40, S33a-18).
   2. The random forest predicts with one thread; its fit keeps 8 threads (protocol §10.3, §19.6 `[V7]`; OD-P3-131
      item (2)); a test.
   3. In every fold-job of the LR branch, of every run, a numeric predictor in UD-63 case 2 or case 3 makes the
      fold-job reported and BLOCKED before its result is used (protocol §6.2, §19.13 `[V7]`; OD-P3-128; OD-P3-131
      item (7)); presentation: one line of the run report naming the model, the fold, the predictor and the case,
      the run halting as for every stop of §19.13. Decision, fixed beforehand (C33-Q23 (a)): the Owner either
      (i) accepts the case under OD-P3-128 (neutral within the precision of the registered fit) by an `OD33-n` row,
      after which the stage, or the U scoring run, is launched again whole as a new run with the accepted-case list
      of item 1.8, a case outside the list still BLOCKED, a new U scoring run needing a new approval row (protocol
      §19.10 item 4 step 9 `[V7]`); or (ii) stops STEP 3.3 for a contract amendment. Runner tests: the stop; a
      listed case recorded as accepted with its row; an unlisted case BLOCKED. The `OD33-n` acceptance row names the
      SHA-256 of the accepted-case list and is committed on `main` before the relaunch that relies on it (C33-Q38;
      S33a-14).
   4. The storage check runs after each fold-job, and a non-empty `storage_violations` sets `halted` and the status
      BLOCKED at the first violation (protocol §19.8, §19.13 `[V7]`; OD32-44; S32b-1; OD-P3-131 item (4); C33-Q38,
      S33a-10); runner tests; no timing run before it.
   5. The per-fold-job record of the class of the three clipped predictors (clip before the binary classification,
      protocol §6.2 and §6.4 `[V7]`), from which the report tool lists every fold-job of the LR branch where one is
      not continuous (§19.5 `[V7]`; PV7-8).
   6. O-2, the per-fold records of protocol §21.3 `[V7]`: no run of STEP 3.3 writes them (C33-Q39 (a); S33a-12), the
      timing run by §21.3 and the U scoring run, which persists the U-job predictions only (§19.10 item 1 `[V7]`); the
      writer is built and tested in Pha 1 for the later STEPs; O-3, the library defaults of U in the run manifest
      (§21.4 `[V7]`).
   7. O-5, the return form of `splits.load_development`, confirmed before its first real call by the Owner's yes-or-no
      answer to the fixed question Q-7 of §F.2 item 6, the return form as the proof writes it (C33-Q34; S33a-5, marked
      rule-4 by the Owner); the runtime form check `development_form_problems`, which blocks a wrong form right after
      the call, stays as the second layer; a test with a stub of that form. `src/pipeline/splits.py` is called once per
      run by the parent process of the run (C33-Q28), never changed.
   8. The accepted-case list of item 1.3 (C33-Q23 (a)): an optional input file named in the launch command with its
      SHA-256; each entry names the model, the fold, the predictor, the case and its `OD33-n` row; the list carries
      every case accepted so far and is given to every later run of this STEP; the runner refuses a list whose
      SHA-256 differs from the command, records each listed case as accepted with its row in the run manifest, and
      BLOCKs every unlisted case; tests, the refused list included.
   9. The identifier check of the parent (§F.4; C33-Q29 (a), its clause on the hashing function replaced by C33-Q43,
      Owner, 2026-11-01 01:16 +07; S33a-21) compares the SHA-256 of the Development identifiers it loaded with the
      pinned hash given to the launcher (item 2.6), instead of comparing sets. The reference definition, confirmed by
      the Owner and quoted word for word:
      "The reference is the SHA-256, as 64 lowercase hexadecimal characters, of the UTF-8 bytes formed by the Development SK_ID_CURR identifiers sorted ascending, each written as a base-10 integer (Python f"{int(i)}") followed by one line feed, the last one included, with nothing else. These are the bytes the sealing step hashed: in src/pipeline/splits.py, membership_hashes passes split["development"] to _ids_text, which joins f"{int(i)}\n" over the identifiers and encodes the result as UTF-8, and src/pipeline/evidence.py sha256_bytes returns hashlib.sha256(data).hexdigest(); make_split orders the identifiers by SK_ID_CURR ascending and keeps the Development positions sorted, and stored_hashes applies the same _ids_text to the stored ids (main 69a456ae8d389c6f65a41fde62747d27e3b0d506; read by the advisory session at 01:12 to 01:15 +07 on 2026-11-01 under the Owner's grant of that day, every digit masked)."
      A new function computes it with `hashlib` only, in the path that only the parent process runs: it first checks
      that no identifier is duplicated (a duplicate is BLOCKED before any hashing), then sorts the identifiers
      ascending, writes each as `f"{int(i)}"` followed by one line feed, the last one included, encodes the text as
      UTF-8 and takes its SHA-256 as 64 lowercase hexadecimal characters. It imports nothing of `src/pipeline/` beyond
      the existing call of `splits.load_development`. `identifiers_sha256` of `src/models/artifacts.py` is not used:
      it hashes 8-byte little-endian integers, another definition. Tests on synthetic data, each with its expected
      outcome (C33-Q43; C33-Q47, S33a-25): the same set in another order gives "equal"; a set with one identifier
      changed gives "different"; a duplicate identifier gives BLOCKED before hashing; a known-answer test that
      `[3, 1, 2]` gives exactly the bytes `b"1\n2\n3\n"` and the digest `hashlib.sha256(b"1\n2\n3\n").hexdigest()`;
      a second known-answer test that `[10, 9, 100]` gives exactly the bytes `b"9\n10\n100\n"` and the digest
      `hashlib.sha256(b"9\n10\n100\n").hexdigest()`, a numeric sort and not a sort of the decimal strings (C33-Q53;
      S33a-28); numpy `int64` and Python `int` inputs give the same digest. Pha 1 stops for the Owner if the new code imports
      any module of `src/pipeline/`, or if the static scan of PHASE 3 plan §11 item 2 reports a seal marker or a
      loader call; M2 is unchanged. The first real comparison is made at the launch of Pha 4: "different" is BLOCKED
      before any fold-job and goes to the Owner.
2. **Scoring-path code and the report tool (Pha 1), on the branch.**
   1. O-1, the out-of-fold predictions writer of protocol §21.2 `[V7]`, with `output_kind` and the margin column
      (none invented for RF); S32b-2, the allowed-file rule of the U scoring run: the storage check accepts that file
      in that run only.
   2. O-4, the U scoring launcher, with the inputs of the fit command's caller, as a command of `runner.py`
      `[PROPOSED]`.
   3. The approval-check tests carried by OD-P3-104: the `RUN: NEXT` branch of protocol §19.10 item 4 step 9
      `[V7]` requires `EQUAL` in the manifest of the run under check (OD-P3-104; the condition stated in item 5 `[V7]`); the record form of a job whose pair is equal
      while item 6 applies; the coincidence cases (a non-overridable reason beside `cross-version-change`; an outcome
      missing for a job). The means of step 9 (C33-Q9 (a)): a `RUN: <run_id>` row also carries
      `[MANIFEST-SHA256: <h>]`, the SHA-256 of the run manifest that records `hash_comparison: BLOCKED`; the routine
      fails closed unless that marker appears exactly once in the decision cell of the row and equals the SHA-256 of
      the named run's manifest; tests for a missing, malformed, repeated and mismatched marker. The scorer's
      `RUN: <run_id>` branch stays closed in STEP 3.3 (C33-Q36; S33a-11): it refuses every `RUN: <run_id>` approval, as
      the committed scorer does; a BLOCKED comparison goes to the Owner, and scoring after it is a new U scoring run
      under a new `RUN: NEXT` approval.
   4. P7-BN (a) (OD32-38): a test that pins the A2 values of string predictors (`bins_requested` null, `bins_actual`
      counting the vocabulary with the missing token), before the first A2 file is written; the protocol wording that
      OD32-38 offers is PENDING until AG-2, considered with version 8 (C33-Q37; S33a-15).
   5. The report tool (§F.2 item 8): reads the untracked run records, selecting runs by `run_kind` and never by
      directory name (C33-Q53; S33a-29), and writes only the forms of §F.3, into the
      STEP 3.3 records folder; the gate report, the report after stage 2, the U scoring report and the budget
      proposal; tests on synthetic records that no absolute time, memory value, row count, key hash or AUC reaches its
      output. In the budget proposal it prints o_s,m and o_t,m, which a timing run does not measure, as labelled
      assumptions with their source `[PROPOSED]`: o_t,m the median start-up time of the U jobs of model m (§19.6
      `[V7]`), o_s,m that value once; the Owner may replace them at the S1 decision (C33-Q38; S33a-16).
   6. The timing-run launcher (C33-Q32; S33a-4, marked rule-4 by the Owner): a command of `runner.py` for stage 1
      (the 15 fold-jobs on fold 0, the run stopping after them for gate G-a), stage 2 (the 40 fold-jobs on folds 1 to
      4, only with the Owner's permission) and a relaunch of a stage (C33-Q23 (a)); each input named with its source:
      the split file path; the pinned hash of the Development identifiers (C33-Q29 (a)), with its source: the file
      `docs/evidence/09-holdout-seal/evidence.json`, its key `membership.hashes.development_ids`,
      and the SHA-256 of that file at the base commit; the two obtained before the run by one command that prints
      exactly two things, the key's value and the file's SHA-256 at the base commit, run by the Owner in the Owner's
      terminal, never in an implementer session (C33-Q44, Owner, 2026-11-01 01:16 +07; S33a-22); the launch command
      takes the value through a shell variable that the launch command itself assigns from that one command, run in
      the Owner's shell before the launcher process starts, so the command set in the drafts folder holds no value;
      the value is written only into the launch command and the run manifest, never into the drafts folder, the STEP
      3.3 records, evidence 19 or `docs/19`, which name only its source and the file's SHA-256; no part of a run opens
      evidence 09 or loads, counts or prints an identifier of the sealed part;
      the evidence-16 pin of `splits.json`; the
      re-run tolerance `1e-15` of slot S8 (protocol §17.3 `[V7]`; `run_fold_jobs` defaults to 0, as the review S33-a
      cites the code); the accepted-case list of item 1.8; for stage 2 and the timing record, the SHA-256 of the
      stage-1 manifest, taken from the G-a decision line; for a relaunch and for the timing record, the commit and
      the `OD33-n` row of each acceptance (C33-Q23 (a)); the launcher refuses when one of these that applies is
      missing (C33-Q53; S33a-30); and, for the U scoring launcher of item 2.2, the
      `cross_version_change` input of §19.10 item 6 `[V7]`. After stage 2 the launcher writes one timing record in the
      form the scorer already reads (C33-Q33 (a)), fixed as follows (C33-Q45, Owner, 2026-11-01 01:16 +07; S33a-23):
      its directory `artifacts/phase3/step-3-3/step33-record-<nn>/` `[PROPOSED]`, outside the prefixes of the two
      `run_id` forms (C33-Q53; S33a-29), and its file name the manifest name that the
      committed scorer reads under its `--timing-run-directory` (`MANIFEST_NAME`) `[PROPOSED]`; its `run_kind`
      `timing_record` `[PROPOSED]`, distinct from the kinds of the timing run and the U scoring run; one entry per
      job: exactly one for each of the 25 U jobs (fold 0 from the stage-1 run, folds 1 to 4 from the stage-2 run) and
      for each of the 20 pilot jobs of folds 1 to 4, and no other entry; the statuses and timing records of the 40
      stage-2 jobs and the hashes, row counts and key hashes of the 25 U jobs, each entry tied to the SHA-256 of the
      run manifest it comes from; the source rule: the launcher refuses a manifest with `halted` true or a non-empty
      `storage_violations`, and a stage-1 manifest other than the one the G-a decision names; a relaunched stage
      enters it only with its committed `OD33-n` acceptance row; the directory holds only the record file, and the
      record only the fields the scorer reads and, for each entry, the SHA-256 of its source manifest (C33-Q53;
      S33a-29); the scorer and its approval check are not changed.
      Tests on synthetic data and, for the record, on synthetic manifests: a halted manifest, a manifest with a
      storage violation, a stage-1 manifest other than the one G-a names and a job given twice, each refused, and a
      complete record accepted by the committed `timing_evidence_complete`; a test that the record directory holds
      only the record file and the record only those fields (S33a-29); a test that the pinned value of a synthetic
      manifest appears neither in the output of the report tool nor in the timing record file (C33-Q53; S33a-31); in
      the scope of S33-c.
3. **Suite and S8 run again (Pha 1).** The full suite and the hygiene test in the copy of the branch head; S8 checks 1
   to 6 of protocol §17.2 `[V7]` on synthetic data, expectations unchanged; an S8 check that does not behave as
   expected is BLOCKED before any run of the PHASE 3 runner (AQ-1; OD-P3-131 item (8)); `access_scan` on the new and
   changed code.
4. **Runs on real data, launched by the Owner (C33-Q4 (a)), on the merged code (C33-Q3 (a); C33-Q38, S33a-9).**
   1. Timing run, option B (protocol §19.1 to §19.8 `[V7]`), through the launcher of item 2.6: stage 1, the 15 fold-jobs on fold 0 (per model: U job,
      U re-run job, pilot job); gate G-a; stage 2, the 40 U and pilot jobs on folds 1 to 4, only on the Owner's
      explicit permission; 2-hour timeout per fold-job; one fold-job at a time; 8 threads, the forest's prediction at
      one; no prediction file, no model object, no outer-fold metric.
   2. U scoring run (§19.10 `[V7]`): 25 fold-jobs, after AG-2 and the approval row; the U-job predictions persisted
      (§21.2); the hash comparison with the timing run.
   3. Scorer: the approval check, the registered metrics (§13 `[V7]`), the DEC-060 check (§18.1 `[V7]`).
5. **Reproducibility evidence.** The U against U re-run comparison of stage 1 (fold 0, five models; §17.6 row 1
   `[V7]`), judged under §17.5 at the S8 tolerance `1e-15`; the 25-pair hash comparison of the U scoring run with the
   timing run (§19.10 item 5 `[V7]`). Both are recorded in evidence 19 for the thesis.
6. **Known failures (C33-Q7 (a)).** Before Pha 1 the expected-failure set is fixed: BJ and BK (UD-63 cases 2 and 3 at
   `1e-9`, proof P1-R) and S (LightGBM leaf minimum, P5-R2 run 3 row B), as `docs/18` "Full suite (M9)" names them.
   Their tests are not edited, skipped or marked. T (P5-R2 run 3 row C), W (P6-R run 3 row C) and LH (P6-R run 1 row X)
   are expected to pass with the code of Pha 1 `[I]`. Any of T, W or LH failing, or any failure outside the set, is BLOCKED and
   goes to the Owner; a test of the set that passes is reported. The same rule applies at the final run of Pha 10.
7. **Budget and slot S1 (Pha 5, Pha 6).** The budget proposal of protocol §19.12 `[V7]` from all 55 fold-jobs, at the end of Pha 5; the Owner's decision;
   protocol version 8, its amendment row carrying `[SLOT FILLED: S1]` and the cross-version statement of §19.10 item 6
   (the sections changed since version 7, none touching what enters a U job); the review PV8; the Owner's commit, T5
   check and §17 row. The S1 values n_m and W_m are written as values (A3-1 (a)); PV7-20 is recorded as in §F.3.
8. **UD-71 (Pha 3).** The `OD-P3-n` row of §F.4, committed before the first fit.
9. **DEC-060 (Pha 8).** The scorer applies the rule registered in protocol §18.1 `[V7]`: the mean ROC-AUC over the
   five Development folds, operator `>=`, threshold 0.90; the evidence file is never opened, parsed, read, searched or
   hashed (C33-Q12 (a)); `dec060_status` recorded; a trigger hit holds U (§18.3 `[V7]`) and its investigation
   (§18.4) needs its own permission.
10. **Evidence and records.** Evidence 19 and `docs/19` (names of §0), written on `main` after the merge (§R): timings in the forms of §F.3; the two
    reproducibility comparisons; S1; U's DEC-060 status; the limitations (UD-63 cases 2 and 3; BJ, BK, S; L-P6-1 read
    against the measured peak memory band; the logistic-regression diagnostic line of D-P2-2 (a) read against the S8
    tolerance, as OD32-38 carries it); the evidence field that names the protocol commit is `protocol_commit` (S32b-3).
11. **Carried items and their place here:** OD32-31 (the UD-63 clause, item 1.3; O-1 to O-5, items 1.6, 1.7, 2.1, 2.2;
    CF-P5-1 with CF-P6-1, item 1.2 through version 7); OD32-38 (P7-BN (a), item 2.4); OD32-44 (S32b-1, item 1.4;
    S32b-2, item 2.1); OD-P3-104 (item 2.3); PV7-8 (items 1.5, 2.5); PV7-15 (c) and (a) (item 1.1); PV7-20 (§F.3); the OD32-38 protocol wording (item 2.4, PENDING until AG-2); the decision path of the OD-P3-128 stop (items 1.3 and 1.8). Not here: O-6
    (STEP 3.4 and STEP 3.6 contracts); S32b-5 (thesis).

Not in scope: Optuna and any STEP 3.4 work; imbalance and ablation runs; any outer-fold metric before S1; any
performance figure in the budget; any edit of `src/scoring/`, `src/pipeline/`, the STEP 2.9 script, closed code,
contracts or evidence 01 to 18; any new dependency; the sealed split.

## B. Preconditions

1. STEP 3.2 closed (`OD32-50`).
2. Protocol version 7 approved (OD-P3-132), committed by the Owner with OD-P3-131, its T5 check done and its §17 row
   committed: met, the commit `6e5fa7a3…` and the §17 row commit `69a456ae…` (the Owner's message of 23:08 +07,
   decision sheet C33 draft 07).
3. The STEP 3.3 governance rows (§S) committed before AG-0.
4. Protocol integrity at Pha 0, at the start of every Pha and before every run launch: M1.
5. This contract and its plan approved at AG-0 after the review S33-a and its re-checks (§H).
6. The standing read list of §F.1 and the grants of §F.2 decided at AG-0, item by item.
7. The branch created by the Owner from the base commit.
8. Interpreter outside the repository: `/Users/tranhien/venvs/credit09-py312/bin/python`.
9. The Owner's seal checks S-1 to S-3 (STEP 3.1 contract §G.1) at Pha 0, at Pha 3 before stage 1, and at closure.
10. The `rtk` hook off for the STEP 3.3 sessions.
11. The tools of §F.2 approved with the Owner's rerun of their self-test (U-8).

## C. Approval gates

| Gate | Content | Verified by | On failure | Allows |
|---|---|---|---|---|
| AG-0 | this contract and plan after S33-a and its re-checks (§H), with its MATERIAL and rule-4 findings closed by the Owner; version 7 in force (§B item 2); the governance rows committed; the PENDING decisions of §0 taken, except the OD32-38 wording (C33-Q42 (a)) and D10 and D11, which are not commitments of this contract (C33-Q46; S33a-24); §F.1 and §F.2 granted; the band edges of §F.3 fixed; the blockers of §U cleared; recorded as `OD33-n` rows and committed on `main` with this contract | the Owner, with the advisory session's check of the commit set | AG-0 not granted; no Pha starts | Pha 0 and Pha 1 |
| Pha gates | one line each in the day's decision sheet (tier B), with the acceptance of each proof before its run (§E) | the Owner | the next Pha does not start | the next Pha, in the order of the plan |
| AG-1 | Pha 1 complete (M3 to M6); S33-c and S33-p with no open MATERIAL or rule-4 finding (M7) | the Owner, on the review reports and the results tables | no merge; remedies in new commits | the Owner's merge of the branch into `main`; Pha 3 |
| G-R | M8 on the merge commit; the UD-71 row committed; the timing-run proof accepted; the seal checks; the command set checked (M9) | the Owner; the advisory session for the command set | no fit (UD-71: any fit BLOCKED while open) | stage 1 |
| G-a | M10 PASS and the stage-1 gate report | the Owner, on the gate report | no stage 2; M10 BLOCKED goes to the Owner | stage 2, only by the Owner's explicit permission |
| AG-2 | M11 PASS with the budget proposal; version 8 approved, committed, T5-checked and registered (M12) | the Owner; the review PV8 | no scoring approval; S1 stays open | the scoring approval row |
| Scoring approval | the committed row with `[U-SCORING APPROVAL: OWNER-APPROVED; RUN: NEXT; PROTOCOL-SHA256: <h>]`, `<h>` the SHA-256 of version 8 (protocol §19.10 item 2 `[V7]`) | the approval check of §19.10 item 4 `[V7]`, run by the launcher and by the scorer | the U scoring run does not start | the U scoring run |
| AG-3 | M13, M14; evidence 19 and `docs/19`; S33-b with no open MATERIAL or rule-4 finding (M15) | the Owner, on the S33-b report | no closure | Pha 10 |
| AG-4 | the docs commit and the final run (M16); every gate M1 to M16 PASS at its point or decided by the Owner | the Owner, with the seal checks at closure | no record-only commit | the record-only commit of the closure record (C33-Q38; S33a-7) |

The verifier and failure columns are added by C33-Q40 (S33a-20). No gate is a commit approval; each commit is approved separately (§R).

## D. Gates M1 to M16 `[PROPOSED]`

Statuses PASS / FAIL / BLOCKED / PENDING, with the lifecycle of the STEP 3.2 contract §D: PENDING only before the
evaluation point; a FAIL or BLOCKED gate stops the STEP and goes to the Owner; the implementer never turns it into PASS,
never edits a test expectation after the result and never relaxes a tolerance.

| Gate | PASS when | Verified by | On failure | Evaluated at |
|---|---|---|---|---|
| M1 protocol integrity | the SHA-256 of `protocol-phase-3.md` equals the latest §17 row (version 7; version 8 from AG-2), the same on `main` and on the branch head until AG-1, on `main` only after it (C33-Q38; S33a-9) | `git show <commit>:<path>` for the protocol and the PHASE 3 plan, hashed with `shasum -a 256`; the §17 rows compared | BLOCKED; no work | Pha 0; the start of every Pha; before every run launch; every merge commit |
| M2 data boundary | `wc -l` on two files ends with `total`; the Owner's seal checks S-1 to S-3; no read of `data/` or `artifacts/` by the implementer, the new code or its tests; every copy made by the path-list command of §E, its name list checked; `access_scan` on the new and changed files reports no violation; the runner calls only `splits.load_development` | the commands as executed; the name lists; the scan line | BLOCKED | Pha 0; Pha 1; Pha 10 |
| M3 fit path | the tests of §A item 1 pass | the results table of §F.2 for the node IDs run in the copy of the branch head of Pha 1 | BLOCKED | Pha 1 |
| M4 scoring path and report tool | the tests of §A item 2 pass | as M3 | BLOCKED | Pha 1 |
| M5 full suite | after the Owner's acceptance of the one proof of Pha 1: the full suite and the hygiene test in the copy of the branch head; no test outside the set of §A item 6 fails, and T, W and LH pass; a test of the set that passes is reported, not BLOCKED (C33-Q38; S33a-8) | the command as executed, the exit word, the results table | BLOCKED on any other outcome (§A item 6) | Pha 1 |
| M6 S8 run again | checks 1 to 6 run and recorded, each as protocol §17.2 `[V7]` expects | the recorded results in the forms of the STEP 3.2 contract §A item 5 | BLOCKED before any run of the PHASE 3 runner (AQ-1) | Pha 1 |
| M7 code and run-proof review | S33-c and S33-p complete, no open MATERIAL or rule-4 finding | the review reports | BLOCKED while a finding is open (OD-P3-107) | Pha 2 |
| M8 merged tree | `src/` and `tests/` of the copy of the merge commit, and of the `main` commit in use before each run launch, are the same as those of the branch-head copy of M5, by a command that answers only same or different; M1 on `main` | the same-or-different answer | BLOCKED; no run | Pha 2; before each run launch (Pha 4, 5, 7, 8); Pha 10 (C33-Q38; S33a-9) |
| M9 run readiness | the UD-71 row committed (§F.4); the band edges of §F.3 in this contract; the timing-run proof P-TR accepted by the Owner; the seal checks; the command set checked by the advisory session | the commit; the acceptance line; the Owner's statement | BLOCKED: no fit ("BLOCKED while open: any fit", protocol §25 UD-71 `[V7]`) | Pha 3 |
| M10 stage 1 | all 15 fold-jobs completed with no stop of protocol §19.13 `[V7]`; every U against U pair EQUAL, or within `1e-15` and not BLOCKED under §17.5 `[V7]`; `storage_violations` empty; no LR-branch fold-job in case 2 or 3 outside the accepted-case list of §A item 1.8; the gate report in the forms of §F.3, with no AUC (C33-Q31; S33a-3) | the gate report of the report tool; the run manifest's SHA-256 | BLOCKED: a halted stage 1 makes M10 BLOCKED, and it goes to the Owner | Pha 4 (G-a) |
| M11 stage 2 | the 40 fold-jobs completed, each with its status and timing record; no stop of §19.13; the budget proposal of §19.12 `[V7]` from all 55 fold-jobs, in the forms of §F.3 | the report after stage 2; the budget proposal | BLOCKED; S1 stays open (§19.5 `[V7]`) | Pha 5 |
| M12 slot S1 | the budget proposal (§19.12 `[V7]`); the Owner's decision; version 8 with `[SLOT FILLED: S1]` and the cross-version statement; PV8 with no open MATERIAL or rule-4 finding; commit, T5, §17 row | the rows; the report; the register | BLOCKED; no scoring, no STEP 3.4 contract | Pha 6 (AG-2) |
| M13 U scoring run | the approval row committed; the launcher's approval check passes (§19.10 item 4 `[V7]`); the 25 fold-jobs; `hash_comparison: EQUAL` | the U scoring report; the manifest's SHA-256 | BLOCKED before scoring; nothing re-run; the Owner decides | Pha 7 |
| M14 scorer and DEC-060 | the scorer's approval check passes; only the registered metrics; the DEC-060 check by the rule of §18.1 `[V7]`; `dec060_status` recorded | the scorer's status words | BLOCKED; a trigger hit holds U | Pha 8 |
| M15 output review | S33-b complete, no open MATERIAL or rule-4 finding | the review report | BLOCKED while a finding is open | Pha 9 |
| M16 closure | the docs commit; the final run (the suite on the copy of that commit under §A item 6, M8 against the M5 copy); the seal checks at closure (C33-Q38; S33a-7) | the commands as executed; the Owner's statements | BLOCKED | Pha 10 (AG-4) |

## E. Test safety and the isolated copy

As the STEP 3.2 contract §E at `main` (`e95a6b36…d874`), every rule kept, with these changes `[PROPOSED]`:

- Copy root: the folder of §0 (C33-Q18 (a)); a new subfolder `<nn>-<commit12>/` per copy; copies made only from commits of
  the STEP 3.3 branch or of `main`; the Owner deletes them at closure.
- Copy command: `git archive` with the path list `src tests` and the configuration file a proof names; never `data/`,
  `artifacts/` or `docs/`; the Owner views the name list of the first archive before its first extraction and marks
  the tests of U-3, as in STEP 3.2.
- The pytest command and the results table: the STEP 3.2 command, with the configuration file name of this STEP and
  the tool paths of §F.2; the console output never shown; the exit code taken right after the pytest command.
- Proof before each run (OD-P3-3): as STEP 3.2, the Owner accepting each proof by one line in the day's decision sheet
  naming its SHA-256, computed by the Owner.
- Pha 1 (C33-Q2 (b)): one copy of the branch head after the last code commit of Pha 1, one proof covering every node
  ID of §A items 1 to 3 (the new tests, the full suite, the hygiene test and the S8 checks), one acceptance by the
  Owner and one run; a fix commit gets a new copy, a new proof and a new acceptance, as in STEP 3.2.
- Tests run in a copy only, never in the repository; tests use synthetic data only; no test reads `data/`,
  `artifacts/` or a sealed path.
- The known-failure rule of §A item 6 applies to every run of the suite.
- **Runs are not tests.** The timing run, the U scoring run and the scorer run in the repository working tree on
  `main`, on the merged code checked by M8 before each launch, launched by the Owner (§A item 4). Each has its proof: P-TR (timing run, Pha 2, reviewed
  as S33-p) and P-US (U scoring run and scorer, Pha 7; the Owner's acceptance only, C33-Q17 (a)). A proof states the exact command set, the
  environment, what the run reads and writes, the storage check, the stops and the report tool's output, and is
  accepted by the Owner before the run.

## F. Read, write and execute scope

| Kind | Paths or actions |
|---|---|
| Read | this contract and its plan; the standing read list of §F.1 and the grants of §F.2, from AG-0 `[NOT GRANTED]`; the files STEP 3.2 created (the fifteen files of `docs/18`, "Code"), read in full in the repository working tree when their SHA-256 equals the value at the base commit, or at the latest Pha commit for a file this STEP changed, and `git diff --quiet HEAD --` on it ends with exit 0, as OD32-14 allowed in STEP 3.2 (C33-Q16 (a)), for the Pha sessions of this STEP from AG-0; a file that fails either check is read only through the structure view and the Pha stops for the Owner; in a copy every file is read only through the structure view; the report tool's output files in the STEP 3.3 records folder |
| Create (on the STEP 3.3 branch) | `src/models/run_report.py` (C33-Q21 (a)); new test files named by behaviour, never by STEP or Pha: `tests/test_models_estimator_settings.py`, `tests/test_models_runner_stops.py`, `tests/test_models_oof_writer.py`, `tests/test_models_approval_check.py`, `tests/test_models_run_report.py` `[PROPOSED]` |
| Modify (on the branch) | `src/models/fold_procedure.py`, `runner.py`, `scorer.py`, `artifacts.py` and, if the record of §A item 1.5 needs it, `pipeline_onehot.py`; existing STEP 3.2 test files only to add tests, never to edit, skip or mark the tests of §A item 6; an existing test whose expectation version 7 changes is listed in the Pha 1 proof for the Owner's decision, never changed silently (C33-Q40; S33a-18) |
| Create (outside the repository) | the copies of §E; the STEP 3.3 records (proofs, day's decision sheets, the report tool's outputs in published forms) in the STEP 3.3 records folder of §0; nothing of `artifacts/` is ever copied there (C33-Q25 (a); C33-Q30, S33a-2) |
| Modify (on `main`, by the Owner's commits) | evidence 19 and `docs/19` (names of §0), created in the docs commit of Pha 10; `execution-plan-phase-3.md` (new `OD-P3-n` rows, the §17 rows); the protocol (version 8 only, through its amendment); the journal (append only); this contract and its plan (status lines; `OD33-n` rows; amendments only under the STEP 3.3 amendment row) |
| Run outputs (untracked, Owner's runs only) | `artifacts/phase3/step-3-3/<run_id>/` (OD-P3-12; protocol §21.1 `[V7]`); the timing record of §A item 2.6 in `artifacts/phase3/step-3-3/step33-record-<nn>/` `[PROPOSED]`, a third directory form, holding only the record file (C33-Q53; S33a-29) |
| Must not modify | `src/scoring/`; `src/pipeline/`; closed-STEP code other than the files of the "Modify" rows; contracts of closed STEPs; evidence 01 to 18; the frozen contract; `data/`; `artifacts/` by hand; the protocol other than through an amendment |
| Must not delete | any copy of §E; any run output (the Owner decides) |
| Must not execute | any fit on real data by the implementer; any run before its gate (G-R, G-a, the scoring approval); Optuna studies; any test without its accepted proof; any test in the repository; any command that reads `data/` from an implementer session |
| Git commands | read-only, exact paths: `git rev-parse HEAD`; `git rev-parse --abbrev-ref HEAD`; `git ls-remote origin refs/heads/main`; `git status --porcelain -- <exact files>`; `git --no-pager diff -U0 -- <exact files>`; `git diff --quiet HEAD -- <exact file>`; `git log -1 --format=%H -- <exact file>`; `git show <commit>:<exact file>`; `git archive` with the path list of §E `[NOT GRANTED]`. No command without an exact path, no wildcard |
| Staging, commits, branch, merge, push | by the Owner only (OD-P3-48): branch creation, `git add -- <exact files>`, the staged-set check, `git commit`, the merge at AG-1, push |

Must not read or open, by anyone of this STEP other than the parent process of a run launched by the Owner, through one
call of `splits.load_development` per run (C33-Q28; S33a-1):

- `data/` and every path under it; `artifacts/`, except the report tool reading the run records of this STEP in the
  Owner's run;
- the repository `docs/quyet-dinh-da-chot.md` and every copy; the A.10 and A.14 Owner-only records;
- evidence 09 (`docs/evidence/09-holdout-seal/`) and every copy, except the one command of §A item 2.6, run by
  the Owner in the Owner's terminal, outside any run and never in an implementer session, that prints exactly two
  things, the key's value and the file's SHA-256 at the base commit (C33-Q29 (a); C33-Q44, S33a-22);
- the DEC-060 evidence file under `docs/evidence/15-quality-leakage-audit/` and every copy;
- `src/loading.py` and every other existing file under `src/` or `tests/` outside the "Read" row, except through the
  structure view of §F.2;
- the console output of a test run and the JUnit report, except as the results table; the tests marked under U-3;
- the two untracked STEP 2.4 reports under `plans/reports/`; the decision sheets of 2026-10-27 drafts 35 and 36,
  except that their path is passed to the P6-N1 scan script, which the implementer runs and never opens;
- the outputs kept by the `rtk` hook; `.venv`; session transcripts and shell history.

### F.1 Standing read list (tier B) `[NOT GRANTED; granted at AG-0, item by item]`

| # | Path | Purpose | Scope |
|---|---|---|---|
| L-1 | `plans/260925-roadmap-phase-0-10/protocol-phase-3.md` | the specification, versions 7 and 8 | whole file |
| L-2 | `plans/260925-roadmap-phase-0-10/execution-plan-phase-3.md` and the journal `nhat-ky-thuc-thi.md` | rules, rows, journal | whole files |
| L-3 | `docs/17-phase-3-intake.md`; `docs/18-phase-3-model-code.md`; `docs/evidence/18-phase-3-model-code/evidence.json` | the facts the code relies on | whole files |
| L-4 | `src/pipeline/splits.py` and the import closure of the runner tests, in the copy of the Pha's commit | the signature of `load_development`; the import-closure proofs | module-level statements only, through the structure view; the signature through Q-4, the return form through Q-7 (C33-Q34) |
| L-5 | `tests/test_code_hygiene.py` | what the hygiene test scans | whole file, through the structure view |
| L-6 | `requirements.txt` | pinned versions | whole file |
| L-7 | `plans/260925-roadmap-phase-0-10/execution-contract-step-3-2.md` and its plan | the template and the carried rows | whole files |

Common rules (as the STEP 3.2 contract §F.1): no extension to another file, function or version; a read stops on
content outside its scope, reported by kind, never by value.

### F.2 Output protection, and reads granted on their own `[NOT GRANTED]`

1. to 7. As the STEP 3.2 contract §F.2 items 1 to 7: the structure view, the results table, the inner mask M-B, every
   other output through the mask, the self-test, the fixed questions Q-1 to Q-6, the residual risks; the tools of
   `step32-contract-r7/tools-rev3/`, unchanged (C33-Q20 (a)). Added to the fixed list (C33-Q34; S33a-5): Q-7, does
   `splits.load_development` return its rows in the form the proof writes? The Owner answers yes or no before its
   first real call; a "no" is BLOCKED.
8. *Run outputs* (C33-Q5 (a)). No implementer session opens a run record. The report tool, run by the Owner after
   each run, writes the only text the implementer reads, into the STEP 3.3 records folder of §0:
   - times of fold-jobs and stages as bands and as ratios between models and between stages; peak memory as a band of
     the machine's physical memory; rounds as integers; statuses and stop reasons as words;
   - prediction hash pairs as EQUAL or differs; row counts and key hashes as equal or different, never their values;
   - the clip-class list and the UD-63 stop lines (§A items 1.3 and 1.5);
   - the stage-2 projection and the budget proposal in bands, with n_m and W_m as values;
   - no AUC in any timing report; for the U scoring run and the scorer, only the per-job outcomes, `hash_comparison`,
     scored or BLOCKED, and `dec060_status`.
   The absolute values stay in the untracked run records, for the Owner. The run manifest and the timing records enter
   committed evidence only by their SHA-256 or in the forms of §F.3, with no absolute Development count (protocol §22
   `[V7]`). The U metrics reach the Owner from the scorer output; whether any enters evidence 19 is decided by the
   Owner at AG-3 under §22.

| # | Read | When | Rule |
|---|---|---|---|
| G-1 | `src/loading.py` in the copy of the Pha's commit, for import-closure proofs | each time a proof needs it | as STEP 3.2 G-1: module-level statements only, through the structure view |
| G-2 | the remaining code a proof needs | when a proof needs it | module-level mode of the structure view only; never a file of the never-read list |
| G-3 | the existing tests in the copy of the branch head, except those marked under U-3 | Pha 1, for the proof of the full suite | as STEP 3.2 G-3 |

### F.3 Band edges (protocol §22; W-5 (a); PV7-20) `[OWNER-DECIDED: C33-Q6 (a), C33-Q19 (a), C33-Q35, C33-Q48]`

| Quantity | Published form |
|---|---|
| fold-job times, and stage times and the stage-2 projection below two hours | one of the bands: below 1 minute; 1 to below 2; 2 to below 4; 4 to below 8; 8 to below 16; 16 to below 32; 32 to below 64; 64 minutes to below two hours; for a fold-job, the timeout reached (C33-Q48; S33a-26) |
| stage times and the stage-2 projection from two hours | one of the bands: 2 to below 4 hours, exactly two hours included; 4 to below 8; 8 to below 16; 16 to below 32; 32 to below 64; 64 hours or more (C33-Q35; S33a-6; C33-Q48, S33a-26) |
| ratios between models and between stages | one significant figure |
| peak resident memory | one of the bands of the machine's physical memory: below a quarter; a quarter to below a half; a half to below three quarters; three quarters or more |
| rounds | integers |
| S1 values n_m and W_m | values (limits, not measurements; A3-1 (a)) |

PV7-20: a published n_m below 20 together with W_m implies an interval for the pilot-job time about 1/n_m wide relative
to its value; W_m is the `timeout` argument of the study and must be a value. This consequence is recorded and accepted
by C33-Q6 (a); no further masking is applied.

### F.4 The first Development read (UD-71) `[OWNER-DECIDED: C33-Q8 (a), C33-Q28 (A), C33-Q29 (a), C33-Q34, C33-Q43, C33-Q44; row committed at Pha 3]`

| Point | Rule |
|---|---|
| Read path | `splits.load_development` only, called once per run by the parent process of the run, which the Owner launches; Development order of `splits.json`; never a seal function of that module (PHASE 3 plan §11 item 2); the fold-job children receive their rows from the parent by pipe and never import `splits` (the committed `runner.py`, as the review S33-a cites it; C33-Q28 (A), S33a-1) |
| Identifier check | in the parent, once per run, before any fold-job (the STEP 3.2 runner check, STEP 3.2 contract §A item 7, M6 PASS, changed in Pha 1 by §A item 1.9): no duplicate identifier, checked before hashing (a duplicate BLOCKED); then the SHA-256 of the loaded Development identifiers, sorted ascending and written under the definition of the Reference row, equals the pinned hash; the SHA-256 of `artifacts/splits.json` equals its evidence 16 pin; a mismatch BLOCKED and no fold-job starts; the first real comparison at the launch of Pha 4 (C33-Q43); recorded as equal or different, never with a count; the report tool prints equal or different only |
| Reference | **OWNER-DECIDED** (C33-Q29 (a), Owner, 2026-11-01 00:22 +07; its hashing clause replaced by C33-Q43, 01:16 +07, S33a-21): the pinned hash of the Development identifiers, the key `membership.hashes.development_ids` of evidence 09, in the order its `params.ordering` states (`SK_ID_CURR` ascending), the same value as evidence 14 under `membership.hashes.value.development_ids`, where `checks.development.keys_equal_membership` is PASS, as the advisory session found on `main` at 00:21 +07 without printing a value; given to the launcher as an input with its source, obtained by the Owner's one command that prints the key's value and the file's SHA-256 only (§A item 2.6; C33-Q44, S33a-22); the definition, confirmed by the Owner and quoted word for word: "The reference is the SHA-256, as 64 lowercase hexadecimal characters, of the UTF-8 bytes formed by the Development SK_ID_CURR identifiers sorted ascending, each written as a base-10 integer (Python f"{int(i)}") followed by one line feed, the last one included, with nothing else. These are the bytes the sealing step hashed: in src/pipeline/splits.py, membership_hashes passes split["development"] to _ids_text, which joins f"{int(i)}\n" over the identifiers and encodes the result as UTF-8, and src/pipeline/evidence.py sha256_bytes returns hashlib.sha256(data).hexdigest(); make_split orders the identifiers by SK_ID_CURR ascending and keeps the Development positions sorted, and stored_hashes applies the same _ids_text to the stored ids (main 69a456ae8d389c6f65a41fde62747d27e3b0d506; read by the advisory session at 01:12 to 01:15 +07 on 2026-11-01 under the Owner's grant of that day, every digit masked)."; no part of a run opens evidence 09 or loads, counts or prints an identifier of the sealed part |
| Return form | O-5: the Owner's answer "yes" to Q-7 before the first real call; the runtime check `development_form_problems` as the second layer (§A item 1.7; C33-Q34) |
| Who reads | the parent process of a run the Owner launches, once per run; no implementer session opens `data/` or `artifacts/` |
| Output protection | §F.2 item 8; the storage check after each fold-job halts on any file outside the allowed set (§A item 1.4) |
| Numbers | §F.2 item 8 and §F.3 |
| No load-only run | none is made (C33-Q8 (a), decision sheet C33 draft 01); a failed identifier or form check stops the run before its first fold-job (C33-Q28 (A), decision sheet C33 draft 09; C33-Q49, S33a-27) |

## G. Boundary of the sealed split

STEP 3.3 reads the Development part only, through one call of `splits.load_development` per run, in the parent
process of the run, which the Owner launches; the fold-job children receive the rows by pipe and never import `splits`
(C33-Q28; S33a-1); no seal function is called; no implementer session reads `data/` or `artifacts/`. The Owner runs S-1 to S-3
(STEP 3.1 contract §G.1) at Pha 0, at Pha 3 before stage 1, and at closure. Controls: `access_scan` on the new and
changed code (M2); the identifier check in the parent before any fold-job (§F.4); the storage check (§A item 1.4); the path-list copies
(§E). Outputs kept by the `rtk` hook are never read or backed up; the Owner deletes them at closure. The closure
statement is limited to: "within these controls, no access to the sealed split by this STEP's code, tests, runs or
commands is recorded".

## H. Review

1. **Subjects named in advance (OD-P3-107 items (1) and (10); C33-Q11 (a)):**
   - **S33-a:** this contract and its plan, with the governance rows (`S33a-n`), before AG-0, after the version 7
     commit (C33-Q13 (a)); the reviewer also reads the five files of `src/models/` named in §0 by `git show main:`
     (C33-Q22 (a)); its rounds held before the commit of OD-P3-135 count toward its limit (C33-Q40; S33a-19);
   - **S33-c:** the code of Pha 1, the branch commit range (`S33c-n`);
   - **S33-p:** the timing-run proof P-TR (`S33p-n`); with S33-c in one fresh session under the reading row of §S,
     each keeping its own findings, IDs, rounds and limits;
   - **PV8:** protocol version 8, the S1 amendment, with its rows (`PV8-n`);
   - **S33-b:** the STEP 3.3 outputs, at Pha 9 (`S33b-n`).
   The proof P-US of the U scoring run and the scorer is accepted by the Owner without a review of its own (C33-Q17
   (a)): the launcher, the allowed-file rule and the approval check it relies on are reviewed in S33-c.
2. **S33-b scope:** the data boundary; the copies and proofs; the runs' records as the report tool gives them; the
   storage checks; the identifier checks; the UD-63 stop lines; the two reproducibility comparisons; the budget
   proposal and version 8 against the records; the approval rows and checks; the DEC-060 check; evidence 19 and
   `docs/19` against §F.2 item 8 and §F.3.
3. **Records:** reports are written outside the repository first; the official versions enter
   `plans/reports/step-3-3-shared-review/` (C33-Q18 (a)) after the Owner accepts them.

## Q. Stop conditions

Stop and report to the Owner on:

- any read of `data/`, `artifacts/`, a sealed path or a file of the never-read list by an implementer session, or an
  attempt; a read of an existing file under `src/` or `tests/` outside the "Read" row of §F that did not go through the
  structure view; a console output of a test shown; an output named in §F.2 shown or written without its protection;
- a line `Σ` in the `wc -l` check, or any other sign that the `rtk` hook is on;
- a copy whose name list shows a path outside the path list; a test or run without its accepted proof;
- a protocol SHA-256 mismatch or a difference between `main` and the branch (M1);
- a library behaviour that differs from the registered one; a failure outside the known-failure rule (§A item 6);
- an S8 check run again that does not behave as expected (AQ-1);
- any stop of protocol §19.13 `[V7]` in a run: a fold-job error, N_max without a confirmed stop or an inconsistent
  stop record, the 2-hour timeout, a memory error, a re-run difference beyond S8, any outer-fold metric or stored score
  before S1, stage 2 without the Owner's permission, a non-empty storage check, a predictor of the LR branch in UD-63
  case 2 or 3;
- an identifier-check mismatch; a "no" to Q-7 or a failed runtime form check; any failed or undecidable step of the approval check; any reason code of §19.10 item 5;
- a DEC-060 trigger hit;
- a report-tool output that holds an absolute time, memory value, row count, key hash or AUC;
- any file of `artifacts/` found in the STEP 3.3 records folder or elsewhere in the drafts folder (C33-Q30; S33a-2);
- a run launch whose `src/` and `tests/` differ from the merged code (M8);
- any opening of evidence 09 other than the one command of §A item 2.6, or an output of it beyond its two outputs, the
  key's value and the file's SHA-256 at the base commit; the pinned value written anywhere but the launch command and
  the run manifest (C33-Q29 (a); C33-Q44, S33a-22);
- new code of Pha 1 that imports any module of `src/pipeline/`, or a static scan of PHASE 3 plan §11 item 2 that
  reports a seal marker or a loader call (§A item 1.9; C33-Q43, S33a-21);
- a needed decision missing; a MATERIAL or rule-4 review finding, and at once a finding under OD-P3-107 item (3);
- any need to edit closed code outside §F, `src/scoring/` or `src/pipeline/`, to add a dependency, or to use a git
  command outside §F;
- a command blocked by a hook or permission, or an exit status other than the one stated before it;
- a duration beyond the estimate of §T by more than one day (reported with its cause and options).

## R. Commits

- Work on the branch of §0, created by the Owner from the base commit.
- Pha 1 on the branch: one commit, or two (the fit path; the scoring path and the report tool), and one per fix: the
  implementer proposes the exact file list, the diff and the
  message; the Owner runs the hygiene test, stages exact paths, checks the staged set and commits (OD-P3-48, OD-P3-53,
  OD-P3-59).
- The tests of Pha 1 run in one copy of the branch head after its last commit, under one proof (§E); a failure is
  fixed in a new commit and tested again in a new copy under a new proof.
- The branch carries only code and tests; evidence 19, `docs/19`, the journal, this contract (status lines, `OD33-n`
  rows), the PHASE 3 plan and the protocol change only on `main` (K-1).
- The Owner merges the branch into `main` at AG-1 (C33-Q3 (a)); evidence 19 and `docs/19` are written after the merge
  and enter `main` in the docs commit of Pha 10.
- Commit subjects carry no phase labels; pushes by the Owner.

### R.1 When each record is written and committed

| Record | Drafted by, where | Takes effect | Committed by the Owner, where, when |
|---|---|---|---|
| AG-0 decisions (`OD33-1` …), this contract and plan | implementer, drafts | the Owner's AG-0 message | on `main`, one commit, before Pha 0 |
| Governance rows (§S) | implementer, drafts | when committed | on `main`, before or with the AG-0 commit |
| Day's decision sheet: Pha gates, proof acceptances, the Owner's checks | implementer, STEP 3.3 records folder | the Owner's timed message | as `OD33-n` rows of §V, on `main`, at the next AG gate, as a trail |
| OD-P3-108 entries | implementer drafts | only when committed | in the journal on `main`, before the step they affect |
| Amendments of this contract | implementer drafts the `OD33-n` row | only when committed (STEP 3.3 amendment row) | on `main`, on its own, before the step it affects |
| Acceptance of a UD-63 case (§A item 1.3) | implementer drafts the `OD33-n` row naming the SHA-256 of the accepted-case list | when committed | on `main`, on its own, before the relaunch that relies on it (C33-Q38; S33a-14) |
| UD-71 row (§F.4) | implementer drafts | when committed | on `main`, at Pha 3, before G-R |
| Version 8 and its rows; the scoring approval row | implementer drafts; the Owner writes the token | when committed | on `main`: version 8 with its amendment and approval rows, then the T5 check and the §17 row (AG-2); the approval row before the U scoring run |
| Review reports | reviewer, outside the repository | when the Owner accepts them | `plans/reports/step-3-3-shared-review/`, with the gate that follows |
| Evidence 19 and `docs/19` | implementer | AG-3 | the docs commit of Pha 10 |
| Closure record (journal entry, status lines, copies listed for deletion) | implementer drafts | AG-4 | the record-only commit of Pha 10, after the final run |

## S. Decision record

- **`OD33-n` rows here:** the AG decisions, the decisions of §0 taken at AG-0, the proof acceptances, the
  Owner-attested checks, the G-a decision, and the amendments under the STEP 3.3 amendment row.
- **`OD-P3-n` rows in the PHASE 3 plan** (numbers OD-P3-133 to OD-P3-136, free: the plan file of the version 7 commit 1,
  `execution-plan-phase-3-v7-commit-1-draft-01.md` (SHA-256 `2811717178540c0c760453e0fa7d57833e0996e4bde8625a22246f7e38979d0d`), ends §16.11
  with OD-P3-131 and OD-P3-132 and holds no higher number, nor does the plan at `main` (SHA-256 `d48475a9…`, K-7); checked on 2026-10-31, decision sheet C33 draft 07 A.4; C33-Q49, S33a-27): before
  AG-0, tier B for STEP 3.3, the amendment procedure of this contract, the review subjects of STEP 3.3 and the reading of
  OD-P3-107 for the shared session of S33-c and S33-p (draft `execution-plan-phase-3-step33-rows-draft-09.md`); at Pha 3,
  UD-71; at Pha 6, the S1 amendment (version 8) and its approval; at Pha 7, the scoring approval with its token.
- **DECs:** no new DEC.

## T. Effort

From AG-0: 45 to 61.5 work hours, about 7 to 9 working days with the Owner's gates, plus two or three overnight runs;
before AG-0: 9.5 to 13.5 hours, the re-checks of S33-a not counted `[ƯỚC LƯỢNG]` (C33-Q14 (a)). Pha 0 1.5–2 h; Pha 1
17–24 `[ƯỚC LƯỢNG]` (the fit path with the accepted-case list, the per-fold-job storage check and the hash check of
§A item 1.9, the scoring path, the report tool, the timing-run launcher and its timing record of §A item 2.6, the Q-7 stub, the row C reading and the S8 check-5 test, the full
suite and the S8 checks, under one proof; the three code Pha of the Pha table had 14 to 19, C33-Q40, S33a-17); Pha 2
4–6; Pha 3 2–3; Pha 4 1.5–2 (compute 2–8, ceiling 30); Pha 5 3.5 with the budget proposal (compute 6–24, ceiling 80,
overnight); Pha 6 4–6; Pha 7 2 (compute 2–8, ceiling 50, overnight); Pha 8 1.5–2; Pha 9 6–8; Pha 10 2–3. A re-check
round, a DEC-060 investigation and a halted run's relaunch are not counted.

Schedule, option B (Owner, about 2026-10-31 21:45 +07): by 3 November, Pha 4 and Pha 5 (the timing run, stage 1 and
stage 2, and the budget proposal); on 4 and 5 November, Pha 6 to Pha 10 (version 8 and slot S1, the U scoring run, the
DEC-060 check, the output review and the closure). Levers (C33-Q40; S33a-20): L1 stage 2 and the U scoring run
overnight; L2 one review session for S33-c and S33-p; L3 the STEP 3.4 contract drafted during Pha 5 to Pha 7, as
drafting only, since no STEP 3.4 contract is made while S1 is open (protocol §23 `[V7]`); L4 the thesis chapter written
during compute; L5 PV8 limited to the S1 change; and the Owner answers the gates quickly. No control is relaxed and no
review is dropped. By the estimates above, the work from AG-0 to the end of Pha 5 is 29.5 to 40.5 hours plus the
compute of stage 1 `[ƯỚC LƯỢNG]`; re-check 2 of S33-a (U-11) comes before AG-0, so 3 November
holds only if AG-0 is reached on 1 November and those hours fit into the two to three days before it `[I]`. A slip is
reported with its cause and options; nothing is cut to meet a date. Time targets are estimates, not measurements.

## U. Blockers before AG-0

| # | Blocker | Proposal |
|---|---|---|
| U-1 | protocol version 7 approved, committed, T5-checked and registered, with OD-P3-131 and OD-P3-132 | done: committed at `6e5fa7a32150ba819b8302dd40dc597fcf29194d`, its §17 row at `69a456ae8d389c6f65a41fde62747d27e3b0d506` (the Owner's message of 23:08 +07, decision sheet C33 draft 07); byte-equal to draft 04 (this session, `git show main:`, draft 07 A.4); M1 on `main` checked by the advisory session at 23:07 +07 on 2026-10-31, as `decision-sheet-2026-10-29-v7-draft-08.md` (SHA-256 `f5d76bc6d7d807f999a99de09be6684ff2e973c7ed1885198f405351d6998aab`) records it |
| U-2 | every `[V7]` reference checked against version 7 | done against draft 04 on 2026-10-31 (contract draft 04); the committed file is byte-equal to draft 04 (K-7); the reviewer of S33-a checks the references against the committed file |
| U-3 | tests that cannot run in the copy | as STEP 3.2 U-3 (the seventeen files of `docs/18` not run in the copy), revised at the Pha 1 proof |
| U-4 | `OD33-` unused | absent from the PHASE 3 plan and the protocol at `main` `69a456ae8d389c6f65a41fde62747d27e3b0d506` and from the STEP 3.2 contract (2026-10-31); the journal checked at Pha 0 |
| U-5 | the read list of §F.1 and the grants of §F.2 | decided at AG-0, item by item |
| U-6 | the PENDING and `[CHƯA CHỐT]` items of §0 and §F.3 | decided by C33-Q16 to C33-Q24 (a) (Owner, 2026-10-31 21:37 +07) and by C33-Q29, C33-Q33, C33-Q39 and C33-Q42 (a) (Owner, 2026-11-01 00:22 +07); left, none holding AG-0: the OD32-38 wording (U-15; C33-Q42 (a)) and D10 and D11 of §0, not commitments of this contract (C33-Q46; S33a-24) |
| U-7 | the backup allow-list | **OWNER-DECIDED** (C33-Q25 (a), Owner, 2026-10-31 21:51 +07), in the Owner's words: "as OD32-13 in STEP 3.2: the copy root is not backed up and is in the allow-list by name only; the run-record folder `~/CREDIT09-local-drafts/step33-execution/` (proofs, day's decision sheets, the report tool's outputs in published forms) is backed up like the other drafts, after the path scan; nothing of `artifacts/` is ever copied there"; this contract calls that folder the STEP 3.3 records folder and keeps "run records" for `artifacts/phase3/step-3-3/<run_id>/` only (C33-Q30; S33a-2) |
| U-8 | the tools of §F.2 | the Owner's rerun of their self-test at AG-0 |
| U-9 | the `rtk` hook and its outputs | turned off before Pha 0; outputs never read or backed up; deleted by the Owner at closure |
| U-10 | the governance rows of §S | committed before AG-0 |
| U-11 | the review S33-a: the initial review FAIL, report `s33a-review-report-draft-01.md` (SHA-256 `0bda927ec472b4b7e964077795851277af1506545975d9fe70d93c062e173347`); re-check 1 FAIL, report `s33a-recheck-1-report-draft-01.md` (SHA-256 `17476bdffe08168a4182fbeec1bf0e008353c7ba051c7f5beaab62a4419b0326`); re-check 2 PASS WITH CONDITIONS, report `s33a-recheck-2-report-draft-01.md` (SHA-256 `52d65046e0c6dad81d92508ca14ce7e30c0d30c3796df0e03789d31ca5ab3c6b`): S33a-1 and S33a-21 to S33a-27 RESOLVED, no MATERIAL or rule-4 finding open; new S33a-29 NON-MATERIAL and S33a-28, S33a-30, S33a-31 OBSERVATION, fixed in draft 09 (C33-Q53) | closed by the Owner (decision sheet C33 draft 13, 2026-11-01 02:15 +07): S33a-1 to S33a-5 and S33a-21, the MATERIAL and rule-4 findings, closed under OD-P3-107 item (4), their rule-4 marks kept (C33-Q51); the NON-MATERIAL findings recorded under item (7) with their destinations (C33-Q52); the ordinary re-checks of S33-a used up, draft 09 checked line by line by the advisory session and not re-checked (C33-Q53); cleared when the Owner confirms decision sheet C33 draft 13 at AG-0 |
| U-15 | the protocol wording of the A2 string values (OD32-38; §A item 2.4) | PENDING until AG-2 by the Owner's decision C33-Q37; it does not hold AG-0 (C33-Q42 (a)) |

U-12 to U-14 were removed from the blockers when the Owner decided them at 00:22 +07 on 2026-11-01 (C33-Q29 (a),
C33-Q33 (a), C33-Q39 (a); decision sheet C33 draft 10). U-15 is listed and does not hold AG-0; U-11 is cleared when the Owner confirms decision
sheet C33 draft 13 at AG-0. D10 and D11 of §0 do not hold AG-0 (C33-Q46; S33a-24).

## V. `OD33-n` rows (recorded at AG-0, 2026-11-01)

| ID | Decision |
|---|---|
| OD33-1 | AG-0 granted (Owner, 2026-11-01, AG-0 message of 02:43 +07) on contract draft 09 (`execution-contract-step-3-3-draft-09.md`, SHA-256 `1eeccf479c9256a48d9785ef338924e50853926556ea97cf72b9747faafaea33`), plan draft 09 (`execution-plan-step-3-3-draft-09.md`, SHA-256 `6cafdf15e285c602a4ecbebb403e3c36b6094d9b14e3adcf7ae67599108cee0b`) and the rows draft 09 (`execution-plan-phase-3-step33-rows-draft-09.md`, SHA-256 `595294d1833be2cf670377c62ff80e7e3f820157018592750550b81f6476a302`), committed as this contract, its plan and the rows OD-P3-133 to OD-P3-136 of the PHASE 3 plan, after the review S33-a and its two re-checks (reports in `plans/reports/step-3-3-shared-review/`: `s33a-initial-review-report.md`, `s33a-recheck-1-report.md`, `s33a-recheck-2-report.md`); the items labelled `[PROPOSED]` approved with it; the decisions of §0 taken, the OD32-38 wording, D10 and D11 excepted (C33-Q42 (a), C33-Q46); the band edges of §F.3 fixed |
| OD33-2 | the standing read list of §F.1 (L-1 to L-7, as scoped there), items 1 to 8 and G-1 to G-3 of §F.2, and `git archive` with the path list of §E (§F, row "Git commands", `[NOT GRANTED]` until this row), each as the AG-0 message of 02:43 +07 grants it, item by item (C33-Q55 (a)); the tools of `step32-contract-r7/tools-rev3/` approved again with the Owner's own rerun of their self-test before the AG-0 message of 02:43 +07 (rows S1 to S5 of `ag0-tools-selftest-commands-draft-01.md`): the 14 files equal to `ag0-tools-rev3-draft-01.sha256`, the self-test exit 0, its output equal byte for byte to `selftest_r7-results-2026-10-26.txt` (SHA-256 `91d49906739693646c1b0624193893a5efccbbad9a21ff0d430e6c3b3db1f836`), the folder still holding 14 entries (U-8) |
| OD33-3 | decision sheet C33 draft 13 (`decision-sheet-step33-contract-2026-11-01-draft-13.md`, SHA-256 `d35193a780544da0ced14500d5d6ed06ade319765330a8c4f4d60431b90cfbcf`) confirmed by the Owner as the confirmed record, under the definition of OD-P3-107 item (5), of the closures of S33a-1 to S33a-5 and S33a-21 under item (4) (C33-Q51) and of the records of the NON-MATERIAL findings under item (7) (C33-Q52); U-11 cleared |
| OD33-4 | the blockers of §U at AG-0: U-1, U-2, U-6, U-7 and U-11 done; U-5 and U-8 by OD33-2; U-10 by the rows OD-P3-133 to OD-P3-136 committed with this contract; U-3 revised at the Pha 1 proof; U-4 (the journal) and U-9 checked at Pha 0; U-15 listed and not holding AG-0 (C33-Q42 (a)) |
| OD33-5 | Amendment of contract §A item 1.3, decision (i), under OD-P3-134 of the PHASE 3 plan (the procedure), by the Owner's decisions of 2026-11-02 on S33c-13, option (a) (20:14 +07), and on its words (20:41 +07), recorded in `decision-sheet-2026-11-02-draft-13.md` (SHA-256 `f5743e43cc6dd62a43ec92b907ebd5c6afb58a5f177bdb90565ab1dd52401448`) and `decision-sheet-2026-11-02-draft-14.md` (SHA-256 `12bb7d3c0861c74fb18186347beda141c19f9426b0942c3f1cec3c07622984d0`), §B. Part amended: "after which the stage, or the U scoring run, is launched again whole as a new run with the accepted-case list of item 1.8". New text: "after which the stage, or the U scoring run, is launched again whole as a new run with the accepted-case list of item 1.8; when stage 2 is to be launched on a commit of `main` other than the commit of its stage 1 (a commit having landed on `main` after stage 1, the acceptance row of a UD-63 case included), stage 1 is launched again whole on the new commit, as a new run with the accepted-case list of item 1.8, with a new gate report and G-a, before stage 2 is launched; the timing record joins only two stages of the same commit". Reason: finding S33c-13 (MATERIAL, not rule-4) of re-check 1 of S33-c (`s33c-recheck1-report-draft-01.md`, SHA-256 `1d81087afaedc0f8eaab88320a43416ffae22df4635b7c3e027059e55b73141e`): the fix commit C-5 (`d6607713a183dbaaa9ada4d42b99f7e99b33c01f`) records the field `code_commit` among the inputs that both stages of the timing run share (S33c-7) and refuses a stage 2 launched on another commit than stage 1, and a timing record of two stages of different commits, so that a relaunch of stage 2 alone after the commit of its acceptance row on `main` could not be carried out as this item wrote it. No code changes. This row replaces the reading of the Owner's message of 2026-11-02 (18:50 +07, `decision-sheet-2026-11-02-draft-11.md`). It takes the place of the part named and of no other part; it grants no permission by itself. |
