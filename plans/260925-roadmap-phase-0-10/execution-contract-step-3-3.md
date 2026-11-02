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
its own on `main` on 2026-11-02. `OD33-138`, §F.4, §A item 2.6, §F, §G and §D row M2: the Development feature rows
read from the pinned Development feature table (F-2); committed on its own on `main` on 2026-11-03.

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

## V. `OD33-n` rows (`OD33-1` to `OD33-4` recorded at AG-0, 2026-11-01; each later row with its own date and basis)

| ID | Decision |
|---|---|
| OD33-1 | AG-0 granted (Owner, 2026-11-01, AG-0 message of 02:43 +07) on contract draft 09 (`execution-contract-step-3-3-draft-09.md`, SHA-256 `1eeccf479c9256a48d9785ef338924e50853926556ea97cf72b9747faafaea33`), plan draft 09 (`execution-plan-step-3-3-draft-09.md`, SHA-256 `6cafdf15e285c602a4ecbebb403e3c36b6094d9b14e3adcf7ae67599108cee0b`) and the rows draft 09 (`execution-plan-phase-3-step33-rows-draft-09.md`, SHA-256 `595294d1833be2cf670377c62ff80e7e3f820157018592750550b81f6476a302`), committed as this contract, its plan and the rows OD-P3-133 to OD-P3-136 of the PHASE 3 plan, after the review S33-a and its two re-checks (reports in `plans/reports/step-3-3-shared-review/`: `s33a-initial-review-report.md`, `s33a-recheck-1-report.md`, `s33a-recheck-2-report.md`); the items labelled `[PROPOSED]` approved with it; the decisions of §0 taken, the OD32-38 wording, D10 and D11 excepted (C33-Q42 (a), C33-Q46); the band edges of §F.3 fixed |
| OD33-2 | the standing read list of §F.1 (L-1 to L-7, as scoped there), items 1 to 8 and G-1 to G-3 of §F.2, and `git archive` with the path list of §E (§F, row "Git commands", `[NOT GRANTED]` until this row), each as the AG-0 message of 02:43 +07 grants it, item by item (C33-Q55 (a)); the tools of `step32-contract-r7/tools-rev3/` approved again with the Owner's own rerun of their self-test before the AG-0 message of 02:43 +07 (rows S1 to S5 of `ag0-tools-selftest-commands-draft-01.md`): the 14 files equal to `ag0-tools-rev3-draft-01.sha256`, the self-test exit 0, its output equal byte for byte to `selftest_r7-results-2026-10-26.txt` (SHA-256 `91d49906739693646c1b0624193893a5efccbbad9a21ff0d430e6c3b3db1f836`), the folder still holding 14 entries (U-8) |
| OD33-3 | decision sheet C33 draft 13 (`decision-sheet-step33-contract-2026-11-01-draft-13.md`, SHA-256 `d35193a780544da0ced14500d5d6ed06ade319765330a8c4f4d60431b90cfbcf`) confirmed by the Owner as the confirmed record, under the definition of OD-P3-107 item (5), of the closures of S33a-1 to S33a-5 and S33a-21 under item (4) (C33-Q51) and of the records of the NON-MATERIAL findings under item (7) (C33-Q52); U-11 cleared |
| OD33-4 | the blockers of §U at AG-0: U-1, U-2, U-6, U-7 and U-11 done; U-5 and U-8 by OD33-2; U-10 by the rows OD-P3-133 to OD-P3-136 committed with this contract; U-3 revised at the Pha 1 proof; U-4 (the journal) and U-9 checked at Pha 0; U-15 listed and not holding AG-0 (C33-Q42 (a)) |
| OD33-5 | Amendment of contract §A item 1.3, decision (i), under OD-P3-134 of the PHASE 3 plan (the procedure), by the Owner's decisions of 2026-11-02 on S33c-13, option (a) (20:14 +07), and on its words (20:41 +07), recorded in `decision-sheet-2026-11-02-draft-13.md` (SHA-256 `f5743e43cc6dd62a43ec92b907ebd5c6afb58a5f177bdb90565ab1dd52401448`) and `decision-sheet-2026-11-02-draft-14.md` (SHA-256 `12bb7d3c0861c74fb18186347beda141c19f9426b0942c3f1cec3c07622984d0`), §B. Part amended: "after which the stage, or the U scoring run, is launched again whole as a new run with the accepted-case list of item 1.8". New text: "after which the stage, or the U scoring run, is launched again whole as a new run with the accepted-case list of item 1.8; when stage 2 is to be launched on a commit of `main` other than the commit of its stage 1 (a commit having landed on `main` after stage 1, the acceptance row of a UD-63 case included), stage 1 is launched again whole on the new commit, as a new run with the accepted-case list of item 1.8, with a new gate report and G-a, before stage 2 is launched; the timing record joins only two stages of the same commit". Reason: finding S33c-13 (MATERIAL, not rule-4) of re-check 1 of S33-c (`s33c-recheck1-report-draft-01.md`, SHA-256 `1d81087afaedc0f8eaab88320a43416ffae22df4635b7c3e027059e55b73141e`): the fix commit C-5 (`d6607713a183dbaaa9ada4d42b99f7e99b33c01f`) records the field `code_commit` among the inputs that both stages of the timing run share (S33c-7) and refuses a stage 2 launched on another commit than stage 1, and a timing record of two stages of different commits, so that a relaunch of stage 2 alone after the commit of its acceptance row on `main` could not be carried out as this item wrote it. No code changes. This row replaces the reading of the Owner's message of 2026-11-02 (18:50 +07, `decision-sheet-2026-11-02-draft-11.md`). It takes the place of the part named and of no other part; it grants no permission by itself. |
| OD33-6 | Pha 0, O-1, attested by the Owner (message of 04:22 +07 on 2026-11-01): the branch `step-3-3-timing` created from `924bf8ba582a9ef7c74fcef46c464734274778f7` and checked out, as expected. Source: `decision-sheet-2026-11-01-draft-02.md` (`197ad2c22735171549166b592bc14be0cb57ebb6b4530184acc6d4e2c18d5db8`), §A.1 |
| OD33-7 | Pha 0, O-2, attested by the Owner (04:22 +07): the copy root `/Users/tranhien/credit09-test-copies/` created; no enclosing git repository (`fatal`, exit 128); no backup or sync covers it (`tmutil destinationinfo`: "No destinations configured."; the advisory session's names-only check at 04:21 +07). Source: `decision-sheet-2026-11-01-draft-02.md` (`197ad2c22735171549166b592bc14be0cb57ebb6b4530184acc6d4e2c18d5db8`), §A.1 |
| OD33-8 | Pha 0, O-3, attested by the Owner in words (04:22 +07): S-1 to S-3 as §G.1 of the STEP 3.1 contract expects: S-1 exit 0; S-2 one commit, the one that created the log, its subject matching STEP 2.2; S-3 no unlock and no event. Source: `decision-sheet-2026-11-01-draft-02.md` (`197ad2c22735171549166b592bc14be0cb57ebb6b4530184acc6d4e2c18d5db8`), §A.1 |
| OD33-9 | Pha 0, O-4, attested by the Owner (04:22 +07): the path-list copy `01-924bf8ba582a` made, every exit 0; the name list viewed by the Owner before any extraction: only `src/` and `tests/`, no `conftest.py`, no symlink; nothing extracted. Source: `decision-sheet-2026-11-01-draft-02.md` (`197ad2c22735171549166b592bc14be0cb57ebb6b4530184acc6d4e2c18d5db8`), §A.1 |
| OD33-10 | P0-Q1 (a) (04:22 +07): the seventeen U-3 files of sheet draft 01 marked, never read and not run in a copy, the list revisited only at the Pha 1 proof by the Owner's decision; no other mark. Source: `decision-sheet-2026-11-01-draft-02.md` (`197ad2c22735171549166b592bc14be0cb57ebb6b4530184acc6d4e2c18d5db8`), §A.1 |
| OD33-11 | P0-Q2 (04:22 +07): the backup head `094f89068b778481a6c8d71b1c00c92c066c6533`, the manifest `MANIFEST-drafts-2026-10-31-step33-26.sha256` and the B-1 procedure; the scan call as proposed, with the interpreter `/Users/tranhien/venvs/credit09-py312/bin/python -I`. Source: `decision-sheet-2026-11-01-draft-02.md` (`197ad2c22735171549166b592bc14be0cb57ebb6b4530184acc6d4e2c18d5db8`), §A.1 |
| OD33-12 | The mode stop of turn 2 of Pha 0: a harness note said auto mode was active; the session stopped and wrote nothing; the Owner switched it to manual (about 04:29 +07) and stated at 04:29 +07 that the mode label had been checked and set to manual; turn 2 resumed from step B of B-1. Source: `decision-sheet-2026-11-01-draft-02.md` (`197ad2c22735171549166b592bc14be0cb57ebb6b4530184acc6d4e2c18d5db8`), §A.2 |
| OD33-13 | P0-GATE (a) (the Owner, 04:36 +07 on 2026-11-01), the line decided: "Pha 0 passed; Pha 1 allowed, starting only from the Owner's kickoff. M1 PASS at the base `924bf8ba582a9ef7c74fcef46c464734274778f7` on `main` and on the branch head `step-3-3-timing`. M2 PASS at Pha 0 for the parts that Pha 0 evaluates: the `rtk` hook off; S-1 to S-3 as §G.1 of the STEP 3.1 contract expects; copy `01-924bf8ba582a` made by the path-list command, its name list viewed by the Owner before any extraction (only `src/` and `tests/`, no `conftest.py`, no symlink) and the seventeen U-3 files marked (P0-Q1 (a)); no read of the data or artifacts folders by the implementer; its `access_scan` part and the runner's single loader call left to Pha 1. U-4 PASS; U-9 checked; the copy root created by the Owner, with no enclosing repository and no backup or sync covering it; the mode stop of turn 2 handled as the kickoff requires." Source: `decision-sheet-2026-11-01-draft-03.md` (`2cfff2153c02bfb5b538750aba4c6983c242bafd2f94d514edb4e850fa502d4a`), §A.3 and §C |
| OD33-14 | Pha 1 opened (the Owner, 17:05 +07 on 2026-11-01) in a new session, "Step 3.3 Pha 1", in manual mode, on the basis of P0-GATE (a); the branch `step-3-3-timing` at the base commit, the working tree on it. Source: `decision-sheet-2026-11-01-draft-04.md` (`f18b4100913fc3a92b3629eba7a7550bee89499a65730122be9dbec9f760dba8`), §A.1 |
| OD33-15 | The cause of the mode stop of OD33-12, as the Owner states it (17:05 +07): in turn 2 of the Pha 0 session the Owner switched that session from manual to auto mode by mistake; the turn was stopped midway; the Owner switched it back to manual at once; step A of B-1, which only reads, may have run while auto mode was on; the checks of step B were run again in manual mode. Source: `decision-sheet-2026-11-01-draft-04.md` (`f18b4100913fc3a92b3629eba7a7550bee89499a65730122be9dbec9f760dba8`), §A.2 |
| OD33-16 | The `rtk` check (the Owner, 17:07 +07): runs bare, as a command of its own, so that the hook could be seen rewriting it; a wrapped form does not prove the hook off and was refused, not as an error of the session. Source: `decision-sheet-2026-11-01-draft-04.md` (`f18b4100913fc3a92b3629eba7a7550bee89499a65730122be9dbec9f760dba8`), §A.3 |
| OD33-17 | Backups under B-1 (the Owner, 17:05 +07): before each backup the session stops and asks the Owner for the head of the backup repository and the free manifest number that the advisory session reports, and copies nothing before that answer. Source: `decision-sheet-2026-11-01-draft-04.md` (`f18b4100913fc3a92b3629eba7a7550bee89499a65730122be9dbec9f760dba8`), §A.4 |
| OD33-18 | P1-Q1 (a) (the Owner, 18:09 +07): `load_development_rows` keeps the STEP 3.2 set comparison as a second mode, used by no launcher, exactly one of the two references accepted, on the condition that the launcher of C-2 passes only `pinned_identifiers_sha256`, never `feature_table_identifiers`, and that a test asserts it. Source: `decision-sheet-2026-11-01-draft-05.md` (`81ca7781fa3c168d582e1871fcf53ffdcc0e1e5aec6932721fd191f20858cbc7`), §A.2; the question in `decision-sheet-2026-11-01-draft-04.md` (`f18b4100913fc3a92b3629eba7a7550bee89499a65730122be9dbec9f760dba8`), §D |
| OD33-19 | P1-Q2 (a) (18:09 +07): the manifest records, per model, the values of U taken from the library, read in the child of each U job; for XGBoost, as then proposed, the five values unset in the wrapper recorded as `null`. Replaced for the reading of the values by OD33-65 (S33c-2: read from the fitted estimator, never null). Source: `decision-sheet-2026-11-01-draft-05.md` (`81ca7781fa3c168d582e1871fcf53ffdcc0e1e5aec6932721fd191f20858cbc7`), §A.2; `decision-sheet-2026-11-01-draft-04.md` (`f18b4100913fc3a92b3629eba7a7550bee89499a65730122be9dbec9f760dba8`), §D |
| OD33-20 | P1-Q3 (a) (18:09 +07): commit C-1 (the fit path of §A item 1 except O-2), then C-2 (the O-1 and O-2 writers, the U scoring launcher, the timing-run launcher and its timing record, the approval-check marker and tests, the P7-BN test and `src/models/run_report.py`); the copy and the one proof after C-2. Source: `decision-sheet-2026-11-01-draft-05.md` (`81ca7781fa3c168d582e1871fcf53ffdcc0e1e5aec6932721fd191f20858cbc7`), §A.2; `decision-sheet-2026-11-01-draft-04.md` (`f18b4100913fc3a92b3629eba7a7550bee89499a65730122be9dbec9f760dba8`), §D |
| OD33-21 | P1-Q4 (a) (18:09 +07): (i) the U scoring launcher runs the approval check of `scorer.py` in a child process of its own; (ii) the U hash comparison moves to `artifacts.py`, `scorer.py` keeping the same names, with the conditions: the scorer's behaviour does not change, every existing scorer test passes without an edit, and the scorer's reading of the timing record stays as contract §A item 2.6 requires; (iii) one out-of-fold file per model and the scorer's optional `--model`, matching protocol §21.2, "one row per Development row of the run". Source: `decision-sheet-2026-11-01-draft-05.md` (`81ca7781fa3c168d582e1871fcf53ffdcc0e1e5aec6932721fd191f20858cbc7`), §A.2 |
| OD33-22 | C-1 not committed (18:09 +07): the new test file imported `src.pipeline` (a stop of contract §Q); the Owner chose to fix rather than read the clause: the test file rewritten to import no real module of the package, the stand-ins placed in `sys.modules` with `monkeypatch.setitem`, every other test and expectation kept; C-1 proposed again. Source: `decision-sheet-2026-11-01-draft-05.md` (`81ca7781fa3c168d582e1871fcf53ffdcc0e1e5aec6932721fd191f20858cbc7`), §A.3 (deviation D-P1-1, §C) |
| OD33-23 | C-1 committed and pushed by the Owner (18:33 +07; sets C1-a and C1-b): `1ff58f5c2ac4b30432fdbe1b7c86ffabf2985ab3`, parent `924bf8ba582a9ef7c74fcef46c464734274778f7`, 4 files changed, 873 insertions, 25 deletions; the four SHA-256 values equal to the proposal; the hygiene test "21 passed"; `git ls-remote` of the branch the same commit. Source: `decision-sheet-2026-11-01-draft-06.md` (`968be175519c8d896386a44a7823130f3b2af21ad470d1a0d7f4d7d416fbe153`), §A.1 and §A.2 (deviation D-P1-2, §B) |
| OD33-24 | C-2 committed and pushed by the Owner (20:11 +07; sets C2-a and C2-b): `a361865678dd10897160fc42a720dfde51d0ad8c`, parent `1ff58f5c2ac4b30432fdbe1b7c86ffabf2985ab3`, 9 files changed, 2701 insertions, 152 deletions; the nine SHA-256 values equal to the proposal; the hygiene test "21 passed"; the staged set exactly the nine proposed lines; `git ls-remote` of the branch the same commit. Source: `decision-sheet-2026-11-01-draft-07.md` (`e78d98ef1641dca17daabc94f092e18d59a6f9668d243d729c86a000ec327e2f`), §A.1 and §A.2 |
| OD33-25 | The notes of the advisory session on C-2, NON-MATERIAL under OD-P3-107 item (7), as the Owner reported them (20:11 +07): N-1, the U scoring report prints the approval code and the run identifier, outside the list of contract §F.2 item 8; N-2, it prints the estimator's number of fit calls as an integer, while §F.2 item 8 names only rounds as integers; both with the review S33-c as target; N-3 with the static check and the run of the suite as target. Their closure: OD33-67. Source: `decision-sheet-2026-11-01-draft-07.md` (`e78d98ef1641dca17daabc94f092e18d59a6f9668d243d729c86a000ec327e2f`), §B |
| OD33-26 | Deviations of the advisory session, as the Owner reported them (20:11 +07): AD-C3-5, a read-only `grep` naming one guessed file ended with exit 2, reported, not rerun, nothing changed; AD-C3-6, an auto-mode note at 20:09 +07, the advisory session stopped and was switched back to manual at 20:10 +07. Source: `decision-sheet-2026-11-01-draft-07.md` (`e78d98ef1641dca17daabc94f092e18d59a6f9668d243d729c86a000ec327e2f`), §C |
| OD33-27 | Copy 02 viewed and agreed by the Owner (20:32 +07): `name-list.txt` of `02-a361865678dd`, SHA-256 `0d60b78d56b2bc9b118a3ceb22a50bffdb91079c9f9b01cdeb8b6dd1d0b1c47a`, 73 names. Source: `decision-sheet-2026-11-01-draft-08.md` (`5f0e5394509b9b0a13fbed6026b08da41063533946f116fe28d6c898a55ec131`), §A.1 |
| OD33-28 | One read-only `gh` command allowed for the backup repository (the Owner, 20:32 +07): `gh repo view Selina-th4/credit09-drafts-backup --json visibility`; the cause of its absence in turn 4 lies in the wording of that turn's permissions. Source: `decision-sheet-2026-11-01-draft-08.md` (`5f0e5394509b9b0a13fbed6026b08da41063533946f116fe28d6c898a55ec131`), §B |
| OD33-29 | Q-P5-1 (a) (the Owner, 20:59 +07): the extraction as contract §E: `mkdir` of `tree/` in the copy folder, then one `tar -xf` of the copy's `archive.tar` with `-C` that `tree/`; checked by `find`, `stat` and `shasum`. Source: `decision-sheet-2026-11-01-draft-09.md` (`759151ea32c9ecb5922d188971f49b5aaf2c0097574a2d102748026d102e4cca`), §A |
| OD33-30 | Q-P5-2 (a) (20:59 +07): `cp -n` of `step31-execution/pytest-step31-empty.ini` to `pytest-step33-empty.ini` in the copy folder, outside `tree/`, its SHA-256 equal to `8250d20f42b419af40706490ead78aabab9feba93eab09a3f626e3de5256e1f4`, its content not read. Source: `decision-sheet-2026-11-01-draft-09.md` (`759151ea32c9ecb5922d188971f49b5aaf2c0097574a2d102748026d102e4cca`), §A |
| OD33-31 | Q-P5-3 (a) (20:59 +07): the access-scan script of M2 is a new file `step33-execution/pha1_access_scan_r3.py`, equal to `step32-execution/pha7_m10_access_scan_r2.py` except its list of the ten new and changed files of STEP 3.3. Source: `decision-sheet-2026-11-01-draft-09.md` (`759151ea32c9ecb5922d188971f49b5aaf2c0097574a2d102748026d102e4cca`), §A |
| OD33-32 | Q-P5-4 (a) (20:59 +07): the seventeen U-3 files kept unchanged. Source: `decision-sheet-2026-11-01-draft-09.md` (`759151ea32c9ecb5922d188971f49b5aaf2c0097574a2d102748026d102e4cca`), §A |
| OD33-33 | Deviation AD-C3-7 of the advisory session, as the Owner reported it (20:59 +07): its message of 20:32 +07 allowed the extraction of copy 02 in place by one `tar` command, against contract §E; the implementer stopped before the extraction; nothing changed. Source: `decision-sheet-2026-11-01-draft-09.md` (`759151ea32c9ecb5922d188971f49b5aaf2c0097574a2d102748026d102e4cca`), §C |
| OD33-34 | F-1 (c) (the Owner, 21:41 +07): a fix commit C-3: `run_approval_check` takes an optional parent folder of its work directory, passed to `tempfile.TemporaryDirectory(dir=...)`, the present behaviour kept without it; the test passes `tmp_path`; a test asserts that the work directory lies under the parent given and is removed after the call; only `src/models/runner.py` and `tests/test_models_approval_check.py` change; `runner.py` keeps exactly one `subprocess.Popen` call site; no existing STEP 3.2 test changes its expectation. Source: `decision-sheet-2026-11-01-draft-10.md` (`ac1113a62b3a168f0e3efd023a575b7f6550474d3a5f0d55aca687969d67e64e`), §A |
| OD33-35 | F-2 agreed (21:41 +07): `tests/test_models_oof_writer.py` runs whole in run 4. Source: `decision-sheet-2026-11-01-draft-10.md` (`ac1113a62b3a168f0e3efd023a575b7f6550474d3a5f0d55aca687969d67e64e`), §A |
| OD33-36 | F-3 agreed (21:41 +07): the node IDs of the new test files are taken by an `ast`-only script from the files in the repository after their SHA-256 check, as OD32-14; the proof states this. Source: `decision-sheet-2026-11-01-draft-10.md` (`ac1113a62b3a168f0e3efd023a575b7f6550474d3a5f0d55aca687969d67e64e`), §A |
| OD33-37 | D-P1-3, D-P1-4 and D-P1-5 recorded (21:41 +07); for D-P1-4 the stray file removed by one `rm` of its own on the absolute path reported, after `stat` showed a regular file. Source: `decision-sheet-2026-11-01-draft-10.md` (`ac1113a62b3a168f0e3efd023a575b7f6550474d3a5f0d55aca687969d67e64e`), §A and §C |
| OD33-38 | C-3 committed and pushed by the Owner (22:20 +07; sets C3-a and C3-b): `fe9459b87d55c1e23fb6b47baee777e733f9fd64`, parent `a361865678dd10897160fc42a720dfde51d0ad8c`, 2 files changed, 31 insertions, 9 deletions; the two SHA-256 values equal to the proposal; the hygiene test "21 passed"; the staged set exactly two `M` lines; `git ls-remote` of the branch the same commit. Source: `decision-sheet-2026-11-01-draft-11.md` (`a7849a8f3cc8afcdaad3679fc00819a4475d649e2b2028ef9a6ec9d19972e17a`), §A.1 and §A.2 |
| OD33-39 | The condition of copy 03, agreed in advance by the Owner (22:20 +07): if `name-list.txt` of copy 03 has the SHA-256 of the name list of copy 02 viewed at 20:32 +07, the Owner counts it as viewed; then the extraction and the checks of turn 6 and the configuration file; a different SHA-256 stops the session before any extraction. Source: `decision-sheet-2026-11-01-draft-11.md` (`a7849a8f3cc8afcdaad3679fc00819a4475d649e2b2028ef9a6ec9d19972e17a`), §B |
| OD33-40 | Proof P1-R on copy 03 accepted by the Owner (22:52 +07), with the Owner's own hashes, in English: the Owner accepts proof P1-R, the file `pha1-proof-tests-copy03-draft-01.md`, SHA-256 `c8dd1a9c35001722cc6a744050bc69d71cd1a564b3a99a209ee680e8d3ea7aa3`, with the four scripts pinned in its §4 at exactly the SHA-256 values above (`test_results_table_r7.py` `9a7b7361…`, `mask_numeric_r7.py` `7999162b…`, `pha7_copy_tree_check_r2.py` `080bd40e…`, `pha1_access_scan_r3.py` `ec353448…`). Source: `decision-sheet-2026-11-01-draft-12.md` (`bc295b1a07c6f7c510d75db0c45ac3c21d825f32d55e6c258d6b5d05b7ee9227`), §A, which keeps the Owner's line in Vietnamese |
| OD33-41 | The answers to the fixed questions of §F.2 item 6 for that proof (22:52 +07): the five new test files, the approval-check file after C-3 included, Q-1 no, Q-2 no, Q-3 no, Q-4 yes, Q-5 no, Q-6 no; the eight STEP 3.2 test files and the hygiene test, the answers of P9-R §5 kept; Q-7 not asked at Pha 1, as no test calls the real `splits.load_development`; it is asked before its first real call. Source: `decision-sheet-2026-11-01-draft-12.md` (`bc295b1a07c6f7c510d75db0c45ac3c21d825f32d55e6c258d6b5d05b7ee9227`), §B |
| OD33-42 | Run 1 on copy 03 stopped on row OT (`test_case_outside_the_accepted_list_stays_blocked`, third case), the session stopping correctly under §9 of the proof; §4 (a) (the Owner, 23:05 +07): a test-only fix commit C-4 at line 145 of `tests/test_models_runner_stops.py`, no expectation changed; then copy 04, its proof and its acceptance; the result of run 1 stays as the record and is not rerun on copy 03. Source: `decision-sheet-2026-11-01-draft-13.md` (`5a7b85068f3cfd8af97f4dd7177aa1e81bdf38179456751b7c5b4e37c96c8ff9`), §A and §C |
| OD33-43 | C-4 committed and pushed by the Owner (23:19 +07; sets C4-a and C4-b): `80554763335bca4677ddeb9c6f9ee170eb62ed23`, parent `fe9459b87d55c1e23fb6b47baee777e733f9fd64`, 1 file changed, 1 insertion, 1 deletion; the file equal to its proposed SHA-256; the hygiene test "21 passed"; the staged set exactly one `M` line; `git ls-remote` of the branch the same commit. Source: `decision-sheet-2026-11-01-draft-14.md` (`cf22141fa2c77b037319b4f04d9bfa6744b68eb0ee16252dd4e62dd5d33c455c`), §A.1 and §A.2 |
| OD33-44 | The condition of copy 04, agreed in advance by the Owner (23:19 +07), as for copy 03 (OD33-39). Source: `decision-sheet-2026-11-01-draft-14.md` (`cf22141fa2c77b037319b4f04d9bfa6744b68eb0ee16252dd4e62dd5d33c455c`), §B |
| OD33-45 | Proof P1-R on copy 04 accepted by the Owner (23:32 +07), with the Owner's own hashes, in English: the Owner accepts proof P1-R on copy 04, the file `pha1-proof-tests-copy04-draft-01.md`, SHA-256 `315946cf6fcf057967e67048ac6e60f9fbeb1bf35c46213ee36ec56d0746edbf`, with the four scripts pinned in its §4 at exactly the SHA-256 values above. Source: `decision-sheet-2026-11-01-draft-15.md` (`f562a35a14388927355f0e5e4bbdff05a40a29045f19fcddb45158ce8618dbc3`), §A, which keeps the Owner's line in Vietnamese |
| OD33-46 | The answers of OD33-41 kept for the copy-04 proof (23:32 +07); the two sentences of the proof that the session pointed out stay word for word. Source: `decision-sheet-2026-11-01-draft-15.md` (`f562a35a14388927355f0e5e4bbdff05a40a29045f19fcddb45158ce8618dbc3`), §B |
| OD33-47 | P1-GATE (a) (the Owner, 00:01 +07 on 2026-11-02), in English: Pha 1 of STEP 3.3 passed and closed. On copy 04 of commit `80554763335bca4677ddeb9c6f9ee170eb62ed23`, under the proof `pha1-proof-tests-copy04-draft-01.md` (SHA-256 `315946cf6fcf057967e67048ac6e60f9fbeb1bf35c46213ee36ec56d0746edbf`) and the record `pha1-record-draft-01.md` (SHA-256 `8e95ba5dbc3d85c5310f44a35d1992bb38f2947ff4554d6548b9f873e3899335`): M1, the Pha 1 part of M2, M3, M4, M5 and M6 PASS; only BJ, BK and S fail, exactly the set of §A item 6; T, W, LH and OT pass; access_scan none. Run 1 on copy 03, stopped at row OT, is kept as the record and was fixed by C-4. D-P1-6 and D-P1-7 recorded, no effect on the result. Pha 2 opens in a new session; that session does not start Pha 2. Source: `decision-sheet-2026-11-02-draft-01.md` (`5ca21c8aca5a687de514df897db668119826726c15c2af85bb38a9c0bff4179c`), §A.1 and §C, which keeps the Owner's line in Vietnamese |
| OD33-48 | Pha 2 opened (the Owner, 00:18 +07 on 2026-11-02) in a new session, in manual mode; Pha 1 closed under P1-GATE (a). Source: `decision-sheet-2026-11-02-draft-02.md` (`1081eeda080fb2d3bc02c941b11b1bbaf9afe93e74de0fe2ce2b5e250fde7680`), §A.1 |
| OD33-49 | P-1 and P-2 of the last Pha 1 turn, as the Owner records them (00:18 +07): P-1, the per-turn `rtk` check outside that turn's permission list, the advisory session's omission, not a deviation, the check being required by the Pha 1 brief; P-2, sub-steps not named before four commands, each exit 0, recorded. Source: `decision-sheet-2026-11-02-draft-02.md` (`1081eeda080fb2d3bc02c941b11b1bbaf9afe93e74de0fe2ce2b5e250fde7680`), §B |
| OD33-50 | Q-1 (the Owner, 01:11 +07), the input configuration D: configuration D is not new information: it is set D of protocol §5.1, taken from the frozen predictor contract that STEP 3.1 confirmed (`docs/17`); only the file the launcher reads was missing; decision: an input of the proof, its source the frozen contract, a decision of the Owner on an input that contract §A item 2.6 does not list, for an `OD33` row at AG-1; S33-c and S33-p review it. Source: `decision-sheet-2026-11-02-draft-03.md` (`36cb368fef80c16747f732cc7fbde2f75bac2198f29d728e705011067ef61f02`), §B |
| OD33-51 | Q-2 (01:11 +07): yes: under §A item 2.6, E9-1 at Pha 3 is the Owner's one command and prints exactly two things; L-1 and L-2 run exactly the same text of that command again only to assign `PINNED_IDS` before the launcher starts, and print nothing; the value is never written to any file other than the launch command (through the variable) and the run manifest. Its reading as "one command": OD33-80. Source: `decision-sheet-2026-11-02-draft-03.md` (`36cb368fef80c16747f732cc7fbde2f75bac2198f29d728e705011067ef61f02`), §B |
| OD33-52 | Q-3 (01:11 +07): as the M8 row of the contract: by copies; at AG-1 a copy of the merge commit by the path-list command of §E, extracted into `tree/`, then one command that answers only same or different against the M5 copy's `tree/` (`diff -rq`, exit 0 same, exit 1 different); before each run the same with a new copy of the `main` commit in use; the block stops on different; no comparison of git trees in place of the copy. The M5 copy is copy 05: OD33-102. Source: `decision-sheet-2026-11-02-draft-03.md` (`36cb368fef80c16747f732cc7fbde2f75bac2198f29d728e705011067ef61f02`), §B |
| OD33-53 | Q-4 (01:11 +07): the `-I -B -c` form of the child process, the repository root inserted explicitly into `sys.path`; P-TR states how argv reaches `runner.main`; S33-p reviews it. Source: `decision-sheet-2026-11-02-draft-03.md` (`36cb368fef80c16747f732cc7fbde2f75bac2198f29d728e705011067ef61f02`), §B |
| OD33-54 | Q-5 (01:11 +07): the three report names `timing-gate-report-01.md`, `timing-stage2-report-01.md`, `timing-budget-proposal-01.md`. Source: `decision-sheet-2026-11-02-draft-03.md` (`36cb368fef80c16747f732cc7fbde2f75bac2198f29d728e705011067ef61f02`), §B |
| OD33-55 | Q-6 (01:11 +07): yes: `caffeinate -i` wraps L-2 (stage 2, overnight) and may wrap L-1; it changes nothing in the run; the machine is plugged in. Source: `decision-sheet-2026-11-02-draft-03.md` (`36cb368fef80c16747f732cc7fbde2f75bac2198f29d728e705011067ef61f02`), §B |
| OD33-56 | QR-1 (01:11 +07): approved, limited: the reviewer may run `git show <commit>:<exact file>`, `git show main:<exact file>`, `git --no-pager diff <base> <C-4> -- <exact file>`, `git diff --name-status <base> <C-4>` and `git log --oneline <base>..<C-4>`; read-only; no checkout, switch or writing git command. Source: `decision-sheet-2026-11-02-draft-03.md` (`36cb368fef80c16747f732cc7fbde2f75bac2198f29d728e705011067ef61f02`), §B |
| OD33-57 | V-1 and V-2 (01:11 +07): left for the reviewer of S33-p and to be checked again at Pha 3; the advisory session opens no evidence folder. Source: `decision-sheet-2026-11-02-draft-03.md` (`36cb368fef80c16747f732cc7fbde2f75bac2198f29d728e705011067ef61f02`), §B |
| OD33-58 | Q-1 continued, O-1 (the Owner, 01:22 +07): one read outside the standing read list (OD-P3-133 item (3)): a new script `build_configuration_d.py` under `python3 -I`, standard library only, reading exactly one file by `git show main:docs/evidence/15-quality-leakage-audit/feature_contract.json` into memory and refusing with a non-zero exit if its SHA-256 differs from `0f9e26a1f659bd957b32c75e9407832e22f52090c990ef1ed191102d87c5aeb4`; no other opening of that file or of any file of the evidence 15 folder; the DEC-060 file not touched; the tag of set D is "D" (`src/contracts/feature_contract.py` line 14); the script prints only the SHA-256 result, the group names of `header.eligibility.groups`, the values of `entries[].kind`, the count of each list, and the SHA-256 and line count of `configuration-d.json`; no column name, no other field, no number other than the counts; a stop when the selection is unclear; check: exactly 15 string names in D. Source: `decision-sheet-2026-11-02-draft-04.md` (`e1b24e26c0ae9e5d9c704fb18f781a80bd488fec512c2c4be2e7f367345b52f2`), §B and §C |
| OD33-59 | B-1 in turn 3 of Pha 2 (01:22 +07): yes, grouping `turn-report-17.md`, sheet draft 03, `turn-report-18.md` and every new file of that turn. Source: `decision-sheet-2026-11-02-draft-04.md` (`e1b24e26c0ae9e5d9c704fb18f781a80bd488fec512c2c4be2e7f367345b52f2`), §B |
| OD33-60 | D-P2-1 (the Owner, 01:37 +07): the exit 2 of the `inspect` run: the session stopped correctly; the script assumed `header.eligibility.groups` was a mapping while it is a list; no content of the contract was printed; a minor deviation of the session (an unchecked assumption), no effect. Source: `decision-sheet-2026-11-02-draft-05.md` (`1776b4a709dc0e97e78aaad0a076014b9cc28711e807d996438bfa59219ce0d3`), §A |
| OD33-61 | R-1 (the Owner, 01:37 +07): the shape of the frozen contract and the rule of set D as the advisory session read them in the code at `main` (`scripts/phase3_intake.py`, `src/contracts/feature_contract.py`), without opening the evidence folder: predictors are the entries of kind "predictor"; the unusable names are the features of every group with state "INELIGIBLE"; usable predictors are the others; set D is the usable predictors with "D" in `ablation_groups`; strings are dtype "string", numerics dtype "int64" or "double"; the reference counts that STEP 3.1 checked: 506 predictors, 3 INELIGIBLE, 503 usable, 15 strings, 503 usable in D. Source: `decision-sheet-2026-11-02-draft-05.md` (`1776b4a709dc0e97e78aaad0a076014b9cc28711e807d996438bfa59219ce0d3`), §B |
| OD33-62 | The script `build_configuration_d_r2.py`, as the Owner decided it (01:37 +07): a new file, `build_configuration_d.py` kept as a record; one file read by `git show main:` into memory, its SHA-256 against the pin; the shape checked; set D and its split computed as R-1 gives; a stop with nothing written unless the counts are 506, 3, 503, 503 and 15, every dtype one of the three and numeric and string a partition of set D; `configuration-d.json` written in create-new mode with exactly the four keys `numeric_predictors`, `string_predictors`, `eligible_predictors`, `excluded_sources` in that order, the fourth an empty list; it prints only check outcomes, the four counts and the file's SHA-256 and line count; one run, the remaining run of the read of OD33-58. Source: `decision-sheet-2026-11-02-draft-05.md` (`1776b4a709dc0e97e78aaad0a076014b9cc28711e807d996438bfa59219ce0d3`), §C |
| OD33-63 | Round 1 of S33-c and S33-p (the Owner, 03:06 +07 on 2026-11-02): both FAIL; the two reports (`s33c-review-report-draft-01.md`, SHA-256 `596551867c10df883c1a9e63b5ff8be0a69a86865a938018d29c09a010bd37c4`; `s33p-review-report-draft-01.md`, `94e52198a837e1ca7740f2b1b2c99b5b358a89815e12d533f992c1ed07fb0551`) accepted as the records of round 1, their official versions entering `plans/reports/step-3-3-shared-review/` at AG-1 with the re-check reports; the reviewer's two deviations recorded, no effect. Source: `decision-sheet-2026-11-02-draft-06.md` (`4c01cd0419b2596ad22bba5937b5887d8b7df6d75596a0c6ef491a15d22b89c7`), §A |
| OD33-64 | S33c-1, MATERIAL (03:06 +07): fixed in C-5: the manifest of a loaded run records the outcome of the identifier check and of the split-file check; the report tool prints the two lines "identifier check: equal" and "split-file check: equal" in the gate report, the report after stage 2 and the U scoring report; a launch BLOCKED at the load creates no run directory, its record being the BLOCKED line the launcher prints and the line the Owner writes into the day's sheet; P-TR draft 03 states this; with a test. Source: `decision-sheet-2026-11-02-draft-06.md` (`4c01cd0419b2596ad22bba5937b5887d8b7df6d75596a0c6ef491a15d22b89c7`), §B |
| OD33-65 | S33c-2, MATERIAL (03:06 +07): fixed in C-5: the library default values that U uses are read from the fitted estimator in the child, after the fit (for XGBoost from the configuration of the fitted booster), never recorded as null; nothing changed in the fit or the prediction; a test on the fitted estimator that fails on a null; the test that pinned null corrected. Source: `decision-sheet-2026-11-02-draft-06.md` (`4c01cd0419b2596ad22bba5937b5887d8b7df6d75596a0c6ef491a15d22b89c7`), §B |
| OD33-66 | S33c-3, MATERIAL (03:06 +07): fixed in C-5: the budget proposal adds, per model, the estimate of the fold-jobs outside the studies under protocol §19.12: the count of fold-jobs by the matrix of protocol §5.3 times t_f,m times the size factor (OS about 1.15, US about 0.40), printed in the bands of §F.3 with the assumptions and the source; with a test. Source: `decision-sheet-2026-11-02-draft-06.md` (`4c01cd0419b2596ad22bba5937b5887d8b7df6d75596a0c6ef491a15d22b89c7`), §B |
| OD33-67 | S33c-4 (N-1) and S33c-5 (N-2), NON-MATERIAL (03:06 +07): closed by the Owner's reading: the run identifier, the approval code, the SHA-256 of the manifest and the status words are printed in the U scoring report; the number of fits is printed as an integer like the rounds; recorded as this row; no code change. Source: `decision-sheet-2026-11-02-draft-06.md` (`4c01cd0419b2596ad22bba5937b5887d8b7df6d75596a0c6ef491a15d22b89c7`), §B |
| OD33-68 | S33c-6, NON-MATERIAL (03:06 +07): fixed in C-5: for each clipped predictor that a fold-job does not hold among its numeric predictors, "not in the configuration" is printed in place of "none"; with a test. Source: `decision-sheet-2026-11-02-draft-06.md` (`4c01cd0419b2596ad22bba5937b5887d8b7df6d75596a0c6ef491a15d22b89c7`), §B |
| OD33-69 | S33c-7, OBSERVATION (03:06 +07): fixed in C-5: the stage-2 launcher and the timing record refuse when `inputs.stage_1_manifest_sha256` of the stage-2 manifest differs from the stage-1 SHA-256 given, or when `code_commit`, `configuration_sha256`, `split_file_pin_sha256`, `pinned_identifiers_source_file_sha256` or `protocol_sha256` differ between the two stages; with a test. Source: `decision-sheet-2026-11-02-draft-06.md` (`4c01cd0419b2596ad22bba5937b5887d8b7df6d75596a0c6ef491a15d22b89c7`), §B |
| OD33-70 | S33c-8, OBSERVATION (03:06 +07): recorded, not fixed (fail-closed; `configuration-d.json` passes the checks). Source: `decision-sheet-2026-11-02-draft-06.md` (`4c01cd0419b2596ad22bba5937b5887d8b7df6d75596a0c6ef491a15d22b89c7`), §B |
| OD33-71 | S33c-9, OBSERVATION (03:06 +07): fixed in C-5: the parser with `allow_abbrev=False` and one error path that never prints the value of an argument (one fixed line "REFUSED: invalid arguments", exit 2); with a test that the value of a wrong argument is not printed back. Source: `decision-sheet-2026-11-02-draft-06.md` (`4c01cd0419b2596ad22bba5937b5887d8b7df6d75596a0c6ef491a15d22b89c7`), §B |
| OD33-72 | S33c-10, OBSERVATION (03:06 +07): the place in the Pha 1 records where the reading of row C of §A item 1.1 was recorded, found by the session: `decision-sheet-2026-11-01-draft-04.md` §C (line 52), cited by `turn-report-04.md` line 94; nothing added to the Pha 2 record; the path enters the re-check of S33-c. Source: `decision-sheet-2026-11-02-draft-06.md` (`4c01cd0419b2596ad22bba5937b5887d8b7df6d75596a0c6ef491a15d22b89c7`), §B and §C (C5-1) |
| OD33-73 | S33c-11, OBSERVATION (03:06 +07), the Owner's reading: the per-model out-of-fold files, the scorer's `--model` option and `approval_check_main` are part of O-1 and O-4 under P1-Q4 (a) of 18:09 +07 on 2026-11-01 (OD33-21); recorded as this row. Source: `decision-sheet-2026-11-02-draft-06.md` (`4c01cd0419b2596ad22bba5937b5887d8b7df6d75596a0c6ef491a15d22b89c7`), §B |
| OD33-74 | S33p-1, MATERIAL, rule-4 (03:06 +07): P-TR draft 03 writes the full return form of `splits.load_development` (the object type; the columns, their dtypes and missing-value rules; one row per Development identifier; the row order of the Development part of `splits.json`; the meaning of the `fold` column; nothing else assumed), taken from the form the code assumes, quotes Q-7 word for word, and names where and when the Owner answers at Pha 3. Source: `decision-sheet-2026-11-02-draft-06.md` (`4c01cd0419b2596ad22bba5937b5887d8b7df6d75596a0c6ef491a15d22b89c7`), §B |
| OD33-75 | S33p-2, MATERIAL, rule-4 (03:06 +07): the M1 checks in the launch blocks read the last row of §17 of the PHASE 3 plan at `HEAD`, compare the protocol's SHA-256 at `HEAD` with that row and the version with 7 until AG-2, and print "M1: equal" only when both hold. Source: `decision-sheet-2026-11-02-draft-06.md` (`4c01cd0419b2596ad22bba5937b5887d8b7df6d75596a0c6ef491a15d22b89c7`), §B |
| OD33-76 | S33p-3, NON-MATERIAL (03:06 +07): P-TR draft 03 states that the three predictors of S4 are not in configuration D and what the clip section of each report prints; at Pha 3 the Owner allows one read through a script that answers only whether the three names are the INELIGIBLE names; evidence 19 records it. Source: `decision-sheet-2026-11-02-draft-06.md` (`4c01cd0419b2596ad22bba5937b5887d8b7df6d75596a0c6ef491a15d22b89c7`), §B |
| OD33-77 | S33p-4, OBSERVATION (03:06 +07): `git merge-base --is-ancestor <U-1> HEAD` added to the checks of L-1 and L-2. Source: `decision-sheet-2026-11-02-draft-06.md` (`4c01cd0419b2596ad22bba5937b5887d8b7df6d75596a0c6ef491a15d22b89c7`), §B |
| OD33-78 | S33p-5, OBSERVATION (03:06 +07): V-1 and V-2 checked at Pha 3. Source: `decision-sheet-2026-11-02-draft-06.md` (`4c01cd0419b2596ad22bba5937b5887d8b7df6d75596a0c6ef491a15d22b89c7`), §B |
| OD33-79 | S33p-6, OBSERVATION (03:06 +07): at Pha 3, in the Owner's terminal, line 83 of `docs/17` compared with the value that E9-1 prints, recorded as equal or different. Source: `decision-sheet-2026-11-02-draft-06.md` (`4c01cd0419b2596ad22bba5937b5887d8b7df6d75596a0c6ef491a15d22b89c7`), §B |
| OD33-80 | S33p-7, OBSERVATION (03:06 +07): the reading of Q-2 (OD33-51) recorded as this row: the "one command" of contract §A item 2.6 runs once alone as E9-1 at Pha 3 and again, with exactly the same text and printing nothing, inside L-1 and L-2 to assign `PINNED_IDS`. Source: `decision-sheet-2026-11-02-draft-06.md` (`4c01cd0419b2596ad22bba5937b5887d8b7df6d75596a0c6ef491a15d22b89c7`), §B; the reading as OD33-51 gives it, `decision-sheet-2026-11-02-draft-03.md` (`36cb368fef80c16747f732cc7fbde2f75bac2198f29d728e705011067ef61f02`), §B |
| OD33-81 | S33p-8, OBSERVATION (03:06 +07): the git command of E09 becomes `git cat-file blob` with `GIT_NO_REPLACE_OBJECTS=1`, `GIT_CONFIG_NOSYSTEM=1` and `GIT_CONFIG_GLOBAL=/dev/null`. Source: `decision-sheet-2026-11-02-draft-06.md` (`4c01cd0419b2596ad22bba5937b5887d8b7df6d75596a0c6ef491a15d22b89c7`), §B |
| OD33-82 | C5-Q1 (a) (the Owner, 16:48 +07): the forest's `max_samples` of None recorded as the share 1.0. Grounds: `sklearn/ensemble/_bootstrap.py` (scikit-learn 1.9.0) lines 44 to 59: None draws n_samples rows; a float without weights draws int(max_samples × n_samples) rows; so under U, without weights, 1.0 and None draw exactly the same number of rows; the forest's study tunes `max_samples` as a share (`fold_procedure.py` line 62, `TUNED["rf"]`), so U records 1.0 on the scale of the trials. The equivalence holds only without weights (scikit-learn 1.9 computes the share on the summed weights when weights are given). Source: `decision-sheet-2026-11-02-draft-07.md` (`00151457db1014d3e38f6d570d4a77f12a59dd1f27d5e9268e726b7dc31bda5f`), §B; the question in `decision-sheet-2026-11-02-draft-06.md` (`4c01cd0419b2596ad22bba5937b5887d8b7df6d75596a0c6ef491a15d22b89c7`), §C |
| OD33-83 | C5-Q2 (a) (16:48 +07): `_stage(2)` gains `inputs.stage_1_manifest_sha256`, the SHA-256 of `_stage(1)`, and the explicit inputs of the relaunch test gain the same field; no assertion of any test changes. Source: `decision-sheet-2026-11-02-draft-07.md` (`00151457db1014d3e38f6d570d4a77f12a59dd1f27d5e9268e726b7dc31bda5f`), §B; `decision-sheet-2026-11-02-draft-06.md` (`4c01cd0419b2596ad22bba5937b5887d8b7df6d75596a0c6ef491a15d22b89c7`), §C |
| OD33-84 | D-P2-2 (16:48 +07): recorded, no effect (five read-only commands, each exit 0); from then on the expected exit stated before every command. Source: `decision-sheet-2026-11-02-draft-07.md` (`00151457db1014d3e38f6d570d4a77f12a59dd1f27d5e9268e726b7dc31bda5f`), §B |
| OD33-85 | C-5 committed and pushed by the Owner (16:48 +07): `d6607713a183dbaaa9ada4d42b99f7e99b33c01f`, parent `80554763335bca4677ddeb9c6f9ee170eb62ed23`, 7 files changed, 417 insertions, 47 deletions; `git ls-remote origin refs/heads/step-3-3-timing` the same commit; the hygiene test before staging "21 passed"; the message verbatim §5 of `turn-report-21.md`, by `git commit -F` from a temporary file of the advisory session (SHA-256 `084049ab7cea6aeb215dd54f50c239658c3b1edf87484daa99d284a4e9643a84`, 13 lines); the advisory session checked the seven blobs of the commit equal to the seven "After C-5" values and `main` unchanged at `924bf8ba582a9ef7c74fcef46c464734274778f7`. Source: `decision-sheet-2026-11-02-draft-07.md` (`00151457db1014d3e38f6d570d4a77f12a59dd1f27d5e9268e726b7dc31bda5f`), §B |
| OD33-86 | Events on the Owner's side, recorded, no effect (16:48 +07): in the first two runs of set C5-a the `git commit` line was left out (`git log -1` still C-4, the push "Everything up-to-date"); in the third, the shortened command list of the advisory session lacked `cd` (AD-C3-8) and ran in the home folder, every git command exit 128 or 129, nothing changed; the fourth as OD33-85. Source: `decision-sheet-2026-11-02-draft-07.md` (`00151457db1014d3e38f6d570d4a77f12a59dd1f27d5e9268e726b7dc31bda5f`), §B |
| OD33-87 | An OBSERVATION of the advisory session for the re-check of S33-c (16:48 +07): `test_u_library_defaults_of_a_booster_keep_its_library_learning_rate` with XGBoost checks only the type and a positive sign, not the library's default value; classified S33c-12 by re-check 1 (OD33-115). Source: `decision-sheet-2026-11-02-draft-07.md` (`00151457db1014d3e38f6d570d4a77f12a59dd1f27d5e9268e726b7dc31bda5f`), §B |
| OD33-88 | The stop at item (d) of turn 6 of Pha 2 correct; D-P2-3 recorded, a minor deviation, no effect (the Owner, 17:09 +07). Source: `decision-sheet-2026-11-02-draft-08.md` (`4512aadae99e9aa82f0f63798acce4c9835d02ee288bce43ef65f22af4c7188c`), §B |
| OD33-89 | `mkdir -p c5-tests` in the session's temporary folder: within the permission to write there; recorded, not a deviation (17:09 +07). Source: `decision-sheet-2026-11-02-draft-08.md` (`4512aadae99e9aa82f0f63798acce4c9835d02ee288bce43ef65f22af4c7188c`), §B |
| OD33-90 | AD-C3-9 (17:09 +07): the advisory session's permission list of 16:48 +07 lacked the structure view, the tool that §3 of the proof needs; an error of the advisory session, recorded. Source: `decision-sheet-2026-11-02-draft-08.md` (`4512aadae99e9aa82f0f63798acce4c9835d02ee288bce43ef65f22af4c7188c`), §B |
| OD33-91 | The node-ID script, N-1 of 17:09 +07: `t22_node_ids_r2.py` agreed, `t22_node_ids.py` kept as a record, with the conditions: the proof needs node IDs at the level of the function and the number of cases of each; a module-level name used as the values of a parametrisation looked up by `ast` to its assignment in the same file, only a literal list or tuple or a list comprehension with exactly one `for`, no `if`, over a literal list or tuple, any other form one fixed line and exit 2; parameter IDs, if written, as pytest 9.1.1 forms them, marked `[I]`; the unchanged functions must give the counts of §6 of proof 04, and the counts of the advisory session at `d6607713…` (approval-check 18 and 32; estimator-settings 12 and 16; oof-writer 18 and 29; run-report 18 and 35; runner-stops 35 and 65), so C-5 adds 14 functions and 26 cases; a different count stops. Source: `decision-sheet-2026-11-02-draft-08.md` (`4512aadae99e9aa82f0f63798acce4c9835d02ee288bce43ef65f22af4c7188c`), §B |
| OD33-92 | Q-P05-1 (a) (17:09 +07): the views V1, V2, V4, V5, V6, V7 and V10 made again on copy 05; V3, V8 and V9 kept, their files byte-equal; expected: V10 adds `import json`, V6, V7 and the four test files no new import; a view with another new import a stop. Source: `decision-sheet-2026-11-02-draft-08.md` (`4512aadae99e9aa82f0f63798acce4c9835d02ee288bce43ef65f22af4c7188c`), §B |
| OD33-93 | D-P2-4 (the Owner, 17:40 +07): recorded, a minor deviation, no effect; proof draft 01 kept as a record, not for acceptance. Source: `decision-sheet-2026-11-02-draft-09.md` (`ccdb40955b3691051694401dd1cc87c8a4577adade6f1f21ed7e11919035d061`), §B |
| OD33-94 | B-1 with proof drafts 01 and 02 (17:40 +07): agreed; every draft that changed is backed up. Source: `decision-sheet-2026-11-02-draft-09.md` (`ccdb40955b3691051694401dd1cc87c8a4577adade6f1f21ed7e11919035d061`), §B |
| OD33-95 | The view row V7 with the guarded `sys.exit(main())` call added (17:40 +07): accepted, a correction of the V7 row of proof 04. Source: `decision-sheet-2026-11-02-draft-09.md` (`ccdb40955b3691051694401dd1cc87c8a4577adade6f1f21ed7e11919035d061`), §B |
| OD33-96 | Proof P2-R accepted by the Owner (17:40 +07): `pha2-proof-tests-copy05-draft-02.md`, SHA-256 `2f3f8ab8d6d82c33a7542bf7c2cec3341462791eed73804c1f1e7b7a1553bb9b`, computed by the Owner with `shasum -a 256` just before 17:40, with the four pinned scripts of §4, computed by the Owner and equal to §4: `test_results_table_r7.py` `9a7b7361bbcea2577b46846d920f5b0b4bedd21eaa1735a936dedc3928aa6eeb`, `mask_numeric_r7.py` `7999162b73f501d2f46ca97479fd8ab3706a40486628b4cc6f5abee7f619ef6b`, `pha7_copy_tree_check_r2.py` `080bd40e8a7e1600aefc56e5e985acc46277cba9284609f0eeba6243a725355b`, `pha1_access_scan_r3.py` `ec353448de4c69199be4cfcd09b1a14c8d457314dec0178c8171e7d473624d78`; the answers of §5 confirmed as for proof 04, read with "§5 at C-5 [I]" of §3. Source: `decision-sheet-2026-11-02-draft-09.md` (`ccdb40955b3691051694401dd1cc87c8a4577adade6f1f21ed7e11919035d061`), §B |
| OD33-97 | The runs on copy 05 (the Owner, 18:17 +07): the five blocks of proof 05 as predicted; `pha2-record-draft-01.md` (SHA-256 `09c3a0d7749f6a053d89daec961abb2104b6be18a677a4db23a3b8950cfe3ade`) accepted as the record of the runs on copy 05; the session's readings of M1 to M6 for the code of C-5 recorded; the Pha 2 gate line at the end of the Pha. Source: `decision-sheet-2026-11-02-draft-10.md` (`30342d3a1c0b1de6c471755f3e7c398c7533f19b8c57f4bd4ce05f6c45ebe30e`), §B |
| OD33-98 | The phrase "git commit -F from a file of the advisory session" of §1 of that record: correct (the advisory session's message file, SHA-256 `084049ab7cea6aeb215dd54f50c239658c3b1edf87484daa99d284a4e9643a84`, recorded in sheet draft 07) (18:17 +07). Source: `decision-sheet-2026-11-02-draft-10.md` (`30342d3a1c0b1de6c471755f3e7c398c7533f19b8c57f4bd4ce05f6c45ebe30e`), §B |
| OD33-99 | The Read of the five output files of the blocks in the session's temporary folder, and the `shasum` of the source drafts and of their copies before a manifest: within the meaning of the permission list, not a deviation; named explicitly in the lists from then on (18:17 +07). Source: `decision-sheet-2026-11-02-draft-10.md` (`30342d3a1c0b1de6c471755f3e7c398c7533f19b8c57f4bd4ce05f6c45ebe30e`), §B |
| OD33-100 | The third equality of the M1 script of P-TR draft 03 (the protocol's SHA-256 at `HEAD` equal to the value given to the launcher): kept (the Owner, 18:50 +07; kept again at 20:14 +07, OD33-116). Source: `decision-sheet-2026-11-02-draft-11.md` (`49c6958191ff9374f9b6a0328298e9a520ebf06b2f8685467bc7304b2ba79974`), §B |
| OD33-101 | The guard R-7 of L-2: kept (18:50 +07). The reading then given (if a commit lands on `main` between L-1 and L-2, an acceptance row of a case included, both stages are run again at the new `HEAD`, each stage with a new run identifier) is replaced by the contract amendment `OD33-5` (the Owner, 20:14 +07; OD33-113). Source: `decision-sheet-2026-11-02-draft-11.md` (`49c6958191ff9374f9b6a0328298e9a520ebf06b2f8685467bc7304b2ba79974`), §B; `decision-sheet-2026-11-02-draft-13.md` (`f5743e43cc6dd62a43ec92b907ebd5c6afb58a5f177bdb90565ab1dd52401448`), §B |
| OD33-102 | M8 compares with the M5 copy `05-d6607713a183` in place of copy 04, since the code tested is C-5; A-1 and each launch block take the next free copy number (R-6): agreed (18:50 +07). The reason, as the Owner corrected it at 19:05 +07 (AD-C3-10): contract line 294 (the M8 row) compares with "the branch-head copy of M5", which is now `05-d6607713a183`; so M8 against copy 05 follows the wording of the contract, not an amendment of it; this row records it as a trail. Source: `decision-sheet-2026-11-02-draft-11.md` (`49c6958191ff9374f9b6a0328298e9a520ebf06b2f8685467bc7304b2ba79974`), §B; `decision-sheet-2026-11-02-draft-12.md` (`013b22bf14dfc6c67f73cbb3ef83ea5fe04f2aa521b64b0ef360a6b7b0bc5929`), §B |
| OD33-103 | The reading, in the first paragraph of item F of the re-check 1 prompt, of the Owner's words "rule-4 limits the work to the resolution part" (the re-check targeted at the resolution of round 1's findings and at the changes made for them): correct (18:50 +07). Source: `decision-sheet-2026-11-02-draft-11.md` (`49c6958191ff9374f9b6a0328298e9a520ebf06b2f8685467bc7304b2ba79974`), §B, which keeps the Owner's words in Vietnamese |
| OD33-104 | D-1 (the bare `wc -l` the fourth command, after three read-only commands of the list, each exit 0): recorded, a minor deviation, no effect (18:50 +07). Source: `decision-sheet-2026-11-02-draft-11.md` (`49c6958191ff9374f9b6a0328298e9a520ebf06b2f8685467bc7304b2ba79974`), §B |
| OD33-105 | The `[I]` of P-TR draft 03 §10 on the initial value (18:50 +07): the advisory session read `runner.py` at `d6607713a183dbaaa9ada4d42b99f7e99b33c01f` line 649: `_new_record` sets `clipped_predictor_classes` to None; `run_report.clipped_predictor_lines` skips a value that is not a dict; so only the LR fold-jobs print clip lines; recorded; the words of P-TR kept until the next draft, if the re-check asks for it. Source: `decision-sheet-2026-11-02-draft-11.md` (`49c6958191ff9374f9b6a0328298e9a520ebf06b2f8685467bc7304b2ba79974`), §B |
| OD33-106 | Re-check 1 of S33-c and S33-p opened by the Owner (18:50 +07) with the text of 18:50 (SHA-256 `b42954199938920767fc1e68a8ed602ff8775474615b1346a393571761d8b30d`): the Owner's opening part, then §1 of the prompt verbatim (`review-s33c-s33p-recheck1-prompt-draft-01.md`, SHA-256 `17fbf95552a7a0e27ca66f6250d6c42737180bafacca38b6cb6d9858664123ee`). Source: `decision-sheet-2026-11-02-draft-11.md` (`49c6958191ff9374f9b6a0328298e9a520ebf06b2f8685467bc7304b2ba79974`), §A and §B |
| OD33-107 | Turn 10 of Pha 2 passed; the transcription error "P-6N1" in §1 of `turn-report-26.md` recorded, no effect (the Owner, 19:05 +07). Source: `decision-sheet-2026-11-02-draft-12.md` (`013b22bf14dfc6c67f73cbb3ef83ea5fe04f2aa521b64b0ef360a6b7b0bc5929`), §B |
| OD33-108 | AD-C3-10, an error of the advisory session, corrected by the Owner (19:05 +07): the clause "because contract line 294 records copy 04" of the message of 18:50 +07 was wrong; the corrected reason stands in OD33-102. Source: `decision-sheet-2026-11-02-draft-12.md` (`013b22bf14dfc6c67f73cbb3ef83ea5fe04f2aa521b64b0ef360a6b7b0bc5929`), §B |
| OD33-109 | Re-check 1 running in its own session from about 18:52 +07; turn 11 of Pha 2 drafts in parallel and touches nothing of the re-check (19:05 +07). Source: `decision-sheet-2026-11-02-draft-12.md` (`013b22bf14dfc6c67f73cbb3ef83ea5fe04f2aa521b64b0ef360a6b7b0bc5929`), §B |
| OD33-110 | Re-check 1 of S33-c and S33-p accepted by the Owner (20:14 +07): the two reports `s33c-recheck1-report-draft-01.md` (SHA-256 `1d81087afaedc0f8eaab88320a43416ffae22df4635b7c3e027059e55b73141e`, 233 lines) and `s33p-recheck1-report-draft-01.md` (`deac5a077f5539abfb7a4022b407deeb447492cae33678b875e57fad99528f6f`, 180 lines) accepted as the records of re-check 1, their official versions entering `plans/reports/step-3-3-shared-review/` at AG-1 as `s33c-recheck-1-report.md` and `s33p-recheck-1-report.md`; the five deviations of the reviewer recorded, no effect (the task-list update sent with the first `wc -l`; that `wc -l` run under `/bin/bash -c`; the memory index and the outputs of the start-up hooks placed in context by the harness and not used; lines 40 to 66 of `decision-sheet-2026-11-01-draft-04.md` read; one `grep -F` with `-A 4`). Source: `decision-sheet-2026-11-02-draft-13.md` (`f5743e43cc6dd62a43ec92b907ebd5c6afb58a5f177bdb90565ab1dd52401448`), §A and §B; the deviations as the S33-c report §8 lists them |
| OD33-111 | The result of re-check 1 of S33-c (20:14 +07): FAIL; S33c-1, S33c-2, S33c-3, S33c-6, S33c-7, S33c-9 and S33c-10 resolved as decided; S33c-4, S33c-5, S33c-8 and S33c-11 recorded at their destinations; new: S33c-12, OBSERVATION, and S33c-13, MATERIAL, not rule-4. Source: `decision-sheet-2026-11-02-draft-13.md` (`f5743e43cc6dd62a43ec92b907ebd5c6afb58a5f177bdb90565ab1dd52401448`), §A; `s33c-recheck1-report-draft-01.md` (`1d81087afaedc0f8eaab88320a43416ffae22df4635b7c3e027059e55b73141e`), §3, §4 and §7 |
| OD33-112 | The result of re-check 1 of S33-p (20:14 +07): PASS WITH CONDITIONS; S33p-1 and S33p-2 (MATERIAL, rule-4) resolved as decided; S33p-3, S33p-4 and S33p-8 resolved as decided; S33p-5, S33p-6, S33p-7 and the Pha 3 part of S33p-3 recorded at their destinations; new: S33p-9 and S33p-10, OBSERVATION; no MATERIAL or rule-4 finding of S33-p open. Source: `decision-sheet-2026-11-02-draft-13.md` (`f5743e43cc6dd62a43ec92b907ebd5c6afb58a5f177bdb90565ab1dd52401448`), §A; `s33p-recheck1-report-draft-01.md` (`deac5a077f5539abfb7a4022b407deeb447492cae33678b875e57fad99528f6f`), §2, §3 and §6 |
| OD33-113 | S33c-13, option (a) (the Owner, 20:14 +07; its words set at 20:41 +07): contract §A item 1.3 amended under OD-P3-134: when stage 2 is to be launched on a commit of `main` other than the commit of its stage 1 (a commit having landed on `main` after stage 1, the acceptance row of a UD-63 case included), stage 1 is launched again whole on the new commit, with the accepted-case list, a new gate report and G-a, before stage 2; the timing record joins only two stages of the same commit; no code change; this amendment replaces the reading of 18:50 +07 (OD33-101) by a contract amendment made under its procedure; the amendment row is `OD33-5`, committed on its own on `main` after the Owner's approval of its text and of its command set, before the AG-1 commit. Source: `decision-sheet-2026-11-02-draft-13.md` (`f5743e43cc6dd62a43ec92b907ebd5c6afb58a5f177bdb90565ab1dd52401448`), §B; `decision-sheet-2026-11-02-draft-14.md` (`12bb7d3c0861c74fb18186347beda141c19f9426b0942c3f1cec3c07622984d0`), §B |
| OD33-114 | The closure of S33c-13 (20:14 +07): the Owner closes it when the row `OD33-5` is committed, recorded in the AG-1 row; no re-check 2 of S33-c now; the second re-check kept in reserve. Source: `decision-sheet-2026-11-02-draft-13.md` (`f5743e43cc6dd62a43ec92b907ebd5c6afb58a5f177bdb90565ab1dd52401448`), §B |
| OD33-115 | S33c-12 (20:14 +07): recorded, not fixed. Source: `decision-sheet-2026-11-02-draft-13.md` (`f5743e43cc6dd62a43ec92b907ebd5c6afb58a5f177bdb90565ab1dd52401448`), §B |
| OD33-116 | S33p-9 (20:14 +07): in L-1, L-2 and L-3, M1 is checked by the M1 script of P-TR (`git cat-file blob` in the clean environment of its §3, hashed with `hashlib.sha256`), the same bytes as `git show` and the same hash as `shasum`; recorded as this row; the third equality of the M1 script kept, as at 18:50 +07 (OD33-100). Source: `decision-sheet-2026-11-02-draft-13.md` (`f5743e43cc6dd62a43ec92b907ebd5c6afb58a5f177bdb90565ab1dd52401448`), §B |
| OD33-117 | S33p-10 (20:14 +07): P-TR draft 04 adds to §8.1: "a missing value is one that pandas.isna reports (None, NaN, pd.NA); an empty string is a category". Source: `decision-sheet-2026-11-02-draft-13.md` (`f5743e43cc6dd62a43ec92b907ebd5c6afb58a5f177bdb90565ab1dd52401448`), §B |
| OD33-118 | The reviewer's question 3, answered (20:14 +07): the permission for the one run of the S33p-3 script lies in the Owner's message of 18:17 +07, item 3 (c), in English: "S33p-3: the three names taken from CLIPPED_PREDICTORS in src/models/pipeline_common.py; one run of a python3 -I script in the temporary folder, reading configuration-d.json and printing only, for each name, 'in configuration D: yes' or 'no', then the number of predictors of each key; printing no other name", and item 4: "one run of the python3 -I script of S33p-3 on configuration-d.json, printing only as item 3 (c)"; recorded in the sheet and as this row. Source: `decision-sheet-2026-11-02-draft-13.md` (`f5743e43cc6dd62a43ec92b907ebd5c6afb58a5f177bdb90565ab1dd52401448`), §B, which keeps the Owner's words in Vietnamese |
| OD33-119 | The form of these rows (20:14 +07): the questions Q-R1, Q-R2, Q-R3, Q-R5, Q-R7 (the words kept, no paths) and Q-R8 of the rows draft 01 as drafted; Q-R4: the row of P1-Q2 (a) kept with its note of replacement (OD33-19); Q-R6: every row in English, the two proof acceptance rows included, the sheets keeping the Vietnamese words and cited by their SHA-256; the turn reports of the review sessions do not enter `plans/reports/`, as at AG-0. Source: `decision-sheet-2026-11-02-draft-13.md` (`f5743e43cc6dd62a43ec92b907ebd5c6afb58a5f177bdb90565ab1dd52401448`), §B |
| OD33-120 | The words of the amendment `OD33-5` (the Owner, 20:41 +07): in the new text, the clause "when a commit lands on `main` after stage 1 of the timing run and before stage 2 is complete, the acceptance row of a UD-63 case included," replaced by "when stage 2 is to be launched on a commit of `main` other than the commit of its stage 1 (a commit having landed on `main` after stage 1, the acceptance row of a UD-63 case included),", the rest kept. Reason: the `code_commit` of stage 2 is the commit at its launch; a commit that lands while stage 2 runs does not change it, so stage 1 need not be run again; the new words match the code of C-5. The same words in P-TR §9 and in OD33-113. Source: `decision-sheet-2026-11-02-draft-14.md` (`12bb7d3c0861c74fb18186347beda141c19f9426b0942c3f1cec3c07622984d0`), §B |
| OD33-121 | The transcription errors E-1 (the amendment draft 01, §5, row M10), E-2 and E-3 (the rows draft 02, OD33-87 and OD33-100) corrected in the new drafts (20:41 +07). Source: `decision-sheet-2026-11-02-draft-14.md` (`12bb7d3c0861c74fb18186347beda141c19f9426b0942c3f1cec3c07622984d0`), §B |
| OD33-122 | Q-A1 (20:41 +07): at the commit of `OD33-5` the heading of §V stays as it is; in the AG-1 commit it becomes "`OD33-n` rows (`OD33-1` to `OD33-4` recorded at AG-0, 2026-11-01; each later row with its own date and basis)". Source: `decision-sheet-2026-11-02-draft-14.md` (`12bb7d3c0861c74fb18186347beda141c19f9426b0942c3f1cec3c07622984d0`), §B |
| OD33-123 | Q-A2 (20:41 +07): the STEP 3.3 plan stays as it is; the contract is the text that decides. Source: `decision-sheet-2026-11-02-draft-14.md` (`12bb7d3c0861c74fb18186347beda141c19f9426b0942c3f1cec3c07622984d0`), §B |
| OD33-124 | Q-A3 (20:41 +07): the status line that names `OD33-5` stands after line 17 of the contract, as proposed, with the date of the commit and no commit identifier (a commit cannot hold its own identifier; the AG-1 row records it). Source: `decision-sheet-2026-11-02-draft-14.md` (`12bb7d3c0861c74fb18186347beda141c19f9426b0942c3f1cec3c07622984d0`), §B |
| OD33-125 | P-TR draft 05 (20:41 +07): in L-1 the run identifier becomes run-time input R-5 (`step33-timing-01` at the first launch), and the report name of R-1 takes the next number (`timing-gate-report-01.md` at the first launch), so that a relaunch of stage 1 under `OD33-5` changes no word of those blocks; the M1 script reads the cells inside its `try`, so that a parse error prints "M1: not read, <type>" as the other read errors do (the note of re-check 1); nothing else changed. Source: `decision-sheet-2026-11-02-draft-14.md` (`12bb7d3c0861c74fb18186347beda141c19f9426b0942c3f1cec3c07622984d0`), §B |
| OD33-126 | The commit of `OD33-5` (the Owner's sets C-A1 and C-A2, run at 21:18 +07 on 2026-11-02, every line as expected): the hygiene test on `main` "21 passed"; the commit `d943694cd67254fda5a18ab7a7ee4c1818842b97`, parent `924bf8ba582a9ef7c74fcef46c464734274778f7`, 1 file changed, 5 insertions; the push `924bf8b..d943694 main -> main`; `git ls-remote origin refs/heads/main` the same commit. The advisory session checked the three files of the set before it ran (the contract file with `OD33-5` differing from `main` by exactly two added blocks; the commit message; the sets C-A1 and C-A2), and after it: the contract file in the commit has SHA-256 `49d74ad970c0d94c4ca3ffff527a4588b74e0d81611faaa00c494dad44f55733`; the message in the commit equals the message file; the branch `step-3-3-timing` on `origin` is still `d6607713a183dbaaa9ada4d42b99f7e99b33c01f`; the working tree is on `main`. Source: `decision-sheet-2026-11-02-draft-15.md` (`f2f4eaba931f1386eaf89e6021fd99109da522ac24429d98bf34333565ea6522`), §A |
| OD33-127 | The closures of findings (the Owner, 21:24 +07): S33c-13 closed, the amendment row `OD33-5` being committed on `main` at `d943694cd67254fda5a18ab7a7ee4c1818842b97` (OD33-114); S33c-1, S33c-2, S33c-3, S33p-1 and S33p-2 closed, re-check 1 having found them resolved as decided (OD33-111, OD33-112); the NON-MATERIAL and OBSERVATION findings kept at their recorded destinations. Source: `decision-sheet-2026-11-02-draft-15.md` (`f2f4eaba931f1386eaf89e6021fd99109da522ac24429d98bf34333565ea6522`), §B |
| OD33-128 | M7 PASS (21:24 +07): no MATERIAL or rule-4 finding open in S33-c and S33-p. Source: `decision-sheet-2026-11-02-draft-15.md` (`f2f4eaba931f1386eaf89e6021fd99109da522ac24429d98bf34333565ea6522`), §B |
| OD33-129 | Q-G1 (a) (21:24 +07): the AG-1 commit, then the merge, then M8 by block A-1; the merge commit and the result of M8 recorded in the sheet of Pha 3, as `OD33-n` rows at AG-2. Source: `decision-sheet-2026-11-02-draft-15.md` (`f2f4eaba931f1386eaf89e6021fd99109da522ac24429d98bf34333565ea6522`), §B |
| OD33-130 | Q-G2 (21:24 +07): the names `s33c-initial-review-report.md` and `s33p-initial-review-report.md` for the two reports of round 1 agreed (Appendix B). Source: `decision-sheet-2026-11-02-draft-15.md` (`f2f4eaba931f1386eaf89e6021fd99109da522ac24429d98bf34333565ea6522`), §B |
| OD33-131 | Q-G3 (21:24 +07): the working tree stays on `main`. Source: `decision-sheet-2026-11-02-draft-15.md` (`f2f4eaba931f1386eaf89e6021fd99109da522ac24429d98bf34333565ea6522`), §B |
| OD33-132 | Q-G4 (21:24 +07): no status line for AG-1 added to the contract. Source: `decision-sheet-2026-11-02-draft-15.md` (`f2f4eaba931f1386eaf89e6021fd99109da522ac24429d98bf34333565ea6522`), §B |
| OD33-133 | Q-B1 (21:24 +07): yes: the draft contract files are backed up, the mention class of the P6-N1 scan not blocking. Source: `decision-sheet-2026-11-02-draft-15.md` (`f2f4eaba931f1386eaf89e6021fd99109da522ac24429d98bf34333565ea6522`), §B |
| OD33-134 | P-4 (21:24 +07): the note `[I]` on R-4 in L-1 of P-TR kept; before the Owner accepts the P-TR at Pha 3, the block has a slot for the case list. Source: `decision-sheet-2026-11-02-draft-15.md` (`f2f4eaba931f1386eaf89e6021fd99109da522ac24429d98bf34333565ea6522`), §B |
| OD33-135 | P-5 (21:24 +07): the deviation of turn 13 of Pha 2 (one read-only command run with no expected exit stated before it, and one whose expected exit stood only in the description of the command) recorded, a minor deviation, no effect. Source: `decision-sheet-2026-11-02-draft-15.md` (`f2f4eaba931f1386eaf89e6021fd99109da522ac24429d98bf34333565ea6522`), §B; `turn-report-29.md` (`88db256063372f3ca5a1ddd75013a693fb9b635eba1f9a3e02b542abb9300de9`), §7 |
| OD33-136 | P2-GATE (a) (the Owner, 21:24 +07 on 2026-11-02), the line decided: "P2-GATE (a): Pha 2 of STEP 3.3 passed and closed. P-TR written (draft 05, SHA-256 cd69dce28bd1bca4f527fdfed0540d5be1eef993a2e98740bc2eea0e41dddb15), to be accepted at Pha 3 with its slots filled. The fix commit C-5 d6607713a183dbaaa9ada4d42b99f7e99b33c01f tested on copy 05 under the accepted proof pha2-proof-tests-copy05-draft-02.md (SHA-256 2f3f8ab8d6d82c33a7542bf7c2cec3341462791eed73804c1f1e7b7a1553bb9b) and recorded in pha2-record-draft-01.md (SHA-256 09c3a0d7749f6a053d89daec961abb2104b6be18a677a4db23a3b8950cfe3ade): M1 to M6 PASS for C-5; only BJ, BK and S fail, the set of §A item 6. S33-c: round 1 FAIL; re-check 1 FAIL on S33c-13, closed by the Owner after the amendment OD33-5 was committed on main at d943694cd67254fda5a18ab7a7ee4c1818842b97. S33-p: round 1 FAIL; re-check 1 PASS WITH CONDITIONS. No MATERIAL or rule-4 finding open: M7 PASS. The deviations of the sessions recorded, no effect. AG-1 follows, then the Owner's merge and M8." Source: `decision-sheet-2026-11-02-draft-15.md` (`f2f4eaba931f1386eaf89e6021fd99109da522ac24429d98bf34333565ea6522`), §B |
| OD33-137 | AG-1 (the Owner, 21:24 +07 on 2026-11-02), the line decided: "AG-1 granted: Pha 1 complete (M3 to M6 under P1-GATE (a), and for C-5 under the Pha 2 record); M7 PASS; the review reports of round 1 and re-check 1 enter plans/reports/step-3-3-shared-review/ with the AG-1 commit; after that commit the Owner merges step-3-3-timing into main, then M8 on the merge commit by block A-1 against copy 05, before Pha 3." As Q-A3 provides (OD33-124), this row records the commit of `OD33-5`: `d943694cd67254fda5a18ab7a7ee4c1818842b97`. The heading of §V changes in the AG-1 commit as OD33-122 states; the four reports of Appendix B enter with it; the merge commit and M8 are recorded in the sheet of Pha 3 (OD33-129). Source: `decision-sheet-2026-11-02-draft-15.md` (`f2f4eaba931f1386eaf89e6021fd99109da522ac24429d98bf34333565ea6522`), §B |
| OD33-138 | Amendment of contract §F.4 (rows "Read path", "Identifier check" and "Return form"), §A item 2.6, the opening of the never-read list of §F, §G and §D row M2, under OD-P3-134 of the PHASE 3 plan (the procedure), by the Owner's decisions of 2026-11-03 on F-2 (00:25 +07) and on direction A (00:45 +07), recorded in the day's sheets of 2026-11-03 (drafts 02 and 03), and the row OD-P3-138. Parts amended and new texts: (A1) §F.4, row "Read path", the rule cell; part amended: "`splits.load_development` only, called once per run by the parent process of the run, which the Owner launches; Development order of `splits.json`;"; new text: "in the parent process of the run, which the Owner launches, once per run: the Development membership and folds from one call of `splits.load_development` with the repository root as its only argument, the split file it reads being `artifacts/splits.json` under that root; the Development feature rows from `data/processed/feature_table.parquet` under that root, opened once and read only for the needed columns after its pin check; the rows joined on `SK_ID_CURR` in the Development order of `splits.json` (OD-P3-138);". (A2) §F.4, row "Identifier check"; part amended: "the SHA-256 of `artifacts/splits.json` equals its evidence 16 pin;"; new text: "the SHA-256 of `artifacts/splits.json` equals its evidence 16 pin before and after the call; the SHA-256 of `data/processed/feature_table.parquet`, computed over its bytes before any row is parsed, equals its pin in `docs/17` §Pins; the identifiers of the feature table, with no repeat, equal the Development identifiers as sets;". (A3) §F.4, row "Return form"; part amended: "O-5: the Owner's answer "yes" to Q-7 before the first real call;"; new text: "O-5: the Owner's answer to Q-7 on the form that the proof writes for the two-column result of `splits.load_development` and for the rows after the join, before the first real call;". (A4) §A item 2.6, the inputs of the timing-run launcher; part amended: "the split file path;"; new text: "the repository root; the split file path, which must be `artifacts/splits.json` under that root; the feature table path, which must be `data/processed/feature_table.parquet` under that root, and its pin from `docs/17` §Pins, a stage-shared input like the split-file pin;". (A5) §F, the opening of the never-read list; part amended: "through one call of `splits.load_development` per run (C33-Q28; S33a-1):"; new text: "through one call of `splits.load_development` per run and one read of the pinned Development feature table `data/processed/feature_table.parquet` (C33-Q28; S33a-1; OD-P3-138):". (A6) §G, the first sentence; part amended: "STEP 3.3 reads the Development part only, through one call of `splits.load_development` per run,"; new text: "STEP 3.3 reads the Development part only, through one call of `splits.load_development` per run and one read of the pinned Development feature table, after its pin check,". (A7) §D, row M2, "PASS when"; part amended: "the runner calls only `splits.load_development`"; new text: "the runner calls only `splits.load_development` of `src/pipeline/`, and its parent process reads no file of `data/` other than the pinned Development feature table". Reason: finding F-2: `splits.load_development(root)` returns the identifier and `fold` columns only, so a read path through that one call cannot give the Development feature rows; the launch of stage 1 on `f143276f14ac66fa1bb43461fd85f3a02cb31681` stopped at the call, before any data was read. The amendment adds two pin checks and an identifier-set check before any fold-job and keeps every existing check. It takes the place of the parts named and of no other part; it grants no permission by itself. |
