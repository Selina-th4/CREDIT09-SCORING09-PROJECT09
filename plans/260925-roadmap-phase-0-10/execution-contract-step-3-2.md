# STEP 3.2 — Model code and PHASE 3 runner (no real fit): execution contract (approved at AG-0: candidate r7, revision 3)

**Status:** `[APPROVED AT AG-0 — Owner, 2026-10-26 17:10 +07; OD32-1]`. This is candidate r7, revision 3, of the STEP
3.2 execution contract (`step32-contract-r7/execution-contract-candidate-r7-rev3.md`, SHA-256
`715805b3eba892d781cce9fe8c387ee3b0b8bd016025d4db3c122bb219496cbe`), with the commit of the third out-of-limit entry
filled (`2af759d6a8c01b5fd92e0f5c12d15ea271b3c01c`), approved at AG-0 after the shared review under OD-P3-115 and its
re-checks. Candidate r7 was allowed by OD-P3-127; its history is in the journal entries of commits
`5eb2f00484c010b5a630f648c96a6ab0aab06580`, `2af759d6a8c01b5fd92e0f5c12d15ea271b3c01c` and
`604df141542d342072a3e7adb7e7c8cb52e071cd`. This file holds that candidate with the AG-0 fill-ins only: this status
line and the next, the "Plan" row, the values that were `[CHƯA CHỐT]`, the §0 statuses decided at AG-0 and the
`OD32-n` rows of §V; a later change follows OD-P3-123. The items still labelled `[PROPOSED]` are approved with this
contract (AG-0 decision C-2; OD32-1). The standing read list of §F.1 (L-1 to L-7) and the grants G-1 and G-2 of §F.2
are granted (OD32-2), whatever the `[NOT GRANTED]` labels of their headings say; G-3 is granted at the Pha 7 proof
line. The tools of §F.2 are those of `step32-contract-r7/tools-rev3/`, approved with the Owner's own rerun of their
self-test on 2026-10-26 at 17:05 +07 (OD32-2). Pha 0 starts only after the AG-0 commit is pushed and the Owner has
turned the `rtk` hook off (OD32-13).

**Stop lifted.** The stop under OD-P3-107 items (2) and (3) on S32a-1, S32a-13, S32a-16, S32a-18, S32a-22 and S32a-28
was lifted by the Owner on 2026-10-26 at 15:58 +07, with the decision to continue to AG-0 (journal entry of commit
`604df141542d342072a3e7adb7e7c8cb52e071cd`). Kept as evidence: the review reports of every round, in
`plans/reports/step-3-2-shared-review/` (AG-0 decision R-1); and, outside the repository, candidates r1 to r6 and the
first version and revision 2 of r7 with their plans, the tools of r5 and r6 and of the first version and revision 2 of
r7, protocol text drafts 04 to 06 with their drafts, and the folder `step32-protocol-v5-r1/`.

**Amendment OD32-14.** Under OD-P3-123, row OD32-14 of §V amends the parts of §0, §E, §F, §F.2, §G and §Q that it
names, for the files that the implementer created on the branch, from the commit that records the row; it is not
retroactive.

**Amendment OD32-15.** Under OD-P3-123, row OD32-15 of §V adds a review subject to §H item 1, from the commit that
records the row; it is not retroactive.

**Amendment OD32-16.** Under OD-P3-123, row OD32-16 of §V amends the parts of §F and §R that it names, on the merge
of `main` into the branch after an amendment of the protocol or of this contract, from the commit that records the
row; it is not retroactive.

**Amendment OD32-17.** Under OD-P3-123, row OD32-17 of §V amends the rows "Protocol in force" and "Decision rows
applied" of the document control, the status of the §0 row "S2, S3, S4 and the three UD-63 cases", §A item 3 and
the row "Git commands" of §F, for protocol version 6, from the commit that records the row; it is not
retroactive.

**Labels:** `[OWNER-DECIDED]` cites its row, journal entry or the Owner's timed decision. `[PROPOSED]` is not an
approval. `[CHƯA CHỐT]` marks a value the Owner decides at AG-0. `[NOT GRANTED]` marks a permission that takes effect
only when the Owner grants it. `[UNVERIFIED]` marks a claim not checked. §0 lists the status of each decision.

## Document control

| Item | Value |
|---|---|
| Phase / step | PHASE 3 / STEP 3.2, the third STEP of PHASE 3 |
| Base | the `main` commit that holds the protocol version 5 register row (`execution-plan-phase-3.md` §17), the rows OD-P3-114 to OD-P3-127 and this contract with its plan; recorded at Pha 0 with `git rev-parse HEAD` on `main`; the branch is created by the Owner from it (§B item 6). At candidate r2 the last commit of the PHASE 3 plan file is `884e7dc798d7bafe23ef024a64d115836f8abdb4` [checked on 2026-10-25 between 03:12 and 03:21 +07 with `git log -1 --format=%H --` on that file; `git diff --quiet HEAD --` exit 0] |
| Predecessor | STEP 3.1 closed at AG-4 on 2026-10-24 (01:43 +07, `OD31-26`); evidence 17 and `docs/17-phase-3-intake.md` |
| Protocol in force | version 5, required before AG-0 (§B item 2): commit, SHA-256 and register row as recorded in §17 after the Owner's commit and T5 check. This candidate is written against `step32-protocol-v5-r1/protocol-phase-3-v5-draft-06.md` (SHA-256 `110fb77f86976d11d9f1195ad8e2ca63e13dd31f73a71a5ec0abcc12bea88996`, outside the repository); section numbers below are those of that text |
| Plan | `execution-plan-step-3-2.md` in this folder (plan revision 3, `execution-plan-candidate-r7-rev3.md`, with the AG-0 title and status fill-ins only) |
| PHASE plan | `execution-plan-phase-3.md`: STEP 3.2 card (§5), common rules (§3), output paths (§4), runner requirements (§11), decision record (§16) |
| Decision rows applied | OD-P3-3 (test safety; first full suite after a safety review); OD-P3-12 (artifact locations); OD-P3-29 (gate and decision codes); OD-P3-39 (seed 42); OD-P3-42 (the repository decision record is never read, directly or indirectly); OD-P3-48, OD-P3-53, OD-P3-59 (staging and commits by the Owner; hygiene test); OD-P3-65 and OD-P3-71 (behaviour checked by the library checks); OD-P3-89 (evidence 09 is not accessed by the implementer); OD-P3-93 (binary predictors); OD-P3-107 and OD-P3-108 (review stop rule; the journal as confirmed record); OD-P3-114 (tier B); OD-P3-115 (shared review); OD-P3-116 to OD-P3-119 (S2, S4, S3, UD-63, with protocol version 5); OD-P3-123 (amendment procedure of this contract); OD-P3-124 (candidate r4, an exception to OD-P3-114 item (1), and the re-check outside the limit); OD-P3-125 (candidate r5, the second and last exception, and a further re-check outside the limit); OD-P3-126 (candidate r6, the execution of option (i) of item 7 of the entry of commit `382f7d1`, and the last re-check outside the limit); OD-P3-127 (the Owner's replacement of the last stop rule of the entry of commit `5eb2f00`, candidate r7 and a further re-check outside the limit) |
| Open items handled here | UD-23 (`src/models/` file list); UD-50 (Optuna failed trials: evidence only); UD-58 (importance APIs and A1 column names: evidence only); UD-60 (library behaviour); UD-71 (STEP 3.2 part); UD-17 (S8 evidence only; the tolerance is decided after this STEP) |
| Gate names | AG-0 … AG-4 of §C and M1 … M13 of §D, local to this contract |
| Decision codes | `OD32-n` for decisions inside this STEP (OD-P3-29); unused in the PHASE 3 plan, the protocol, the STEP 3.1 contract and the journal at the plan stage [UNVERIFIED in this candidate; re-checked at Pha 0, U-4]; `OD-P3-n` rows for decisions taken from this STEP's evidence (§S) |
| Language | English (repository artifact) |

## 0. Decision status at AG-0

| Item | Status | Effect in this contract |
|---|---|---|
| Tier B for STEP 3.2 | **OWNER-DECIDED** (DS-1 a1, journal 2026-10-24; OD-P3-114, committed `884e7dc`) | at most three candidates, with one fourth candidate, r4, only for S32a-16 and S32a-17 (OD-P3-124; Owner, 19:13 +07), one fifth, r5, only for S32a-18 to S32a-21 (OD-P3-125; Owner, 20:30 +07), one sixth, r6, the execution of option (i) of item 7 of the entry of commit `382f7d1` (OD-P3-126; Owner, 21:54 +07), and one seventh, r7, after the Owner replaced the last stop rule of the entry of commit `5eb2f00` (OD-P3-127; Owner, 23:31 +07); one decision sheet per day; one standing read list granted at AG-0 (§F.1) |
| Shared review | **OWNER-DECIDED** (DS-1 b1; OD-P3-115, committed `884e7dc`) | §H |
| S2, S3, S4 and the three UD-63 cases | **OWNER-DECIDED** (DS-1, journal 2026-10-24 and 2026-10-25; OD-P3-116 to OD-P3-119); in force only with protocol version 5 (§B item 2) | §A item 2 |
| A1 entry of the tree S2 indicator | **OWNER-DECIDED** (2026-10-25 02:54 +07, PV5-5; protocol v5 draft 05 §6.4): `source_predictor` = `DAYS_EMPLOYED`, `kind` = `missing_indicator`; the A1 test covers it | §A items 2 and 3; M6 |
| Status of protocol §27.2 item 2 (the §6.2 estimator settings that Pha 1 implements) | **OWNER-DECIDED** APPROVED (2026-10-26 17:10 +07, AG-0 decision P-2; OD-P3-122; PV5-6; OD-P3-119) | §B item 2 |
| Binary rule of protocol §6.2 | **STATED, from the STEP 3.1 evidence:** the fallback rule applies. `docs/17-phase-3-intake.md` §"Binary predictors": "no field of the frozen contract states that a numeric predictor takes only the values 0 and 1 (categories is null for every predictor); the fallback rule of protocol §6.2 applies in STEP 3.2" | §A item 2 |
| Reserved-token flags (UD-19) | **CLEAR:** all fifteen string predictors "no" (`docs/17` §"Reserved-token flags") | — |
| UD-23 `src/models/` file list | **OWNER-DECIDED** (2026-10-26 17:10 +07, AG-0 decision C-2; by branch, per DEC-014 as PHASE 3 plan §4 states it; DS-1 j1 element 1) | §A item 1; §F |
| Prediction passing between child and parent | **OWNER-DECIDED** (2026-10-25 02:54 +07, S32a-2): P-2 for every job: the predictions pass as bytes through a pipe and are held in the parent's memory only, hashed there (§19.9); differences are computed in the parent's memory (§17.6 row 1) | §A item 6; M6 |
| Indicator column name of S2 (protocol v5 §6.4) | **OWNER-DECIDED** `DAYS_EMPLOYED_EQ_365243` (2026-10-26 17:10 +07, AG-0 decision C-3 (a); OD32-4) | §A item 2 |
| Quantile method of the S4 clip (protocol v5 §6.4) | **OWNER-DECIDED** `numpy.quantile(..., method="linear")` on the non-missing values of F (2026-10-26 17:10 +07, AG-0 decision C-3 (b); OD32-4); tested on synthetic data at Pha 1 | §A item 2 |
| S4 clip of a predictor with no non-missing value in F | **OWNER-DECIDED** (2026-10-25 02:54 +07, S32a-11): case 3 of protocol §6.2 takes precedence; no clip is computed or applied; tested at Pha 1 | §A item 2; M2 |
| Neutrality checks of the UD-63 cases | **OWNER-DECIDED** (2026-10-25 02:54 +07, S32a-6): kept at Pha 1 under M2, earlier than the "Pha 5" of DS-1 decision 7 (journal line 3074); recorded as `OD32-n` at AG-0 (§V) | §A item 3; M2 |
| Copies for tests | **OWNER-DECIDED** (2026-10-25 02:54 +07, S32a-1 options (a) to (d)): explicit path list; copy root outside the drafts folder, outside every git working tree and every backup; the never-read rule extended to every copy; M10 and §G corrected; the Owner views the first archive's name list before the first extraction; the Owner, not the implementer, deletes the copies at closure. Copy root `/Users/tranhien/credit09-test-copies/` (2026-10-26 17:10 +07, AG-0 decision C-3 (d); OD32-5; §E) | §E; §F; M10; §G |
| Acceptance of each proof | **OWNER-DECIDED** (2026-10-25 02:54 +07, S32a-3): the Owner accepts each proof before its run, one line in the day's decision sheet | §E; §R.1 |
| Safety review before the first full suite (OD-P3-3) | **OWNER-DECIDED** (2026-10-25 02:54 +07, S32a-3): the review of the Pha 7 proof in a fresh session, review subject S32-p under OD-P3-107 | §H; M12 |
| Reads and outputs of existing files under `src/` and `tests/` | **OWNER-DECIDED** (2026-10-25 04:24 +07, S32a-13; 19:13 +07, S32a-16; 20:30 +07, S32a-18, design M-C; 21:54 +07, S32a-22, design M-B inside M-C; 23:31 +07, S32a-28, the prefixed-integer rule kept, and S32a-29 (f); 23:54 +07, the NFKC step and the hexadecimal floating form; 2026-10-26 00:13 +07, Nd digits written as ASCII digits for the prefixed rule): existing code is read only through a structure view built with `ast` (a module-level mode for G-1 to G-3 and L-4); a test run is shown only as a table of outcomes built from pytest's machine-readable report, never as console output; every output and every record taken from such output goes through the inner mask M-B, which finds every prefixed hexadecimal (integer or floating), octal or binary number on the text normalised by NFKC, with every Nd digit written as an ASCII digit, and masks it whole, and removes every character with a numeric value (Unicode categories Nd, No and Nl, and every character whose NFKD form holds one), with no threshold; no raw copy is kept; questions the view cannot answer go to the Owner as yes-or-no questions of a fixed list; the residual risks the Owner accepts are listed in §F.2 item 7; the tools and their self-test are in `step32-contract-r7/tools-rev3/`, run only on synthetic files before AG-0 (U-8) | §F.1; §F.2 |
| pytest output | **OWNER-DECIDED** (04:24, 19:13, 20:30, 21:54 and 23:31 +07; S32a-13, S32a-16, S32a-18, S32a-26 (c), S32a-29 (i)): the console output is never shown; the JUnit report is removed before each run, and the outcome is shown only as the table of §F.2 (position and counts as letter codes, `file::function` without the parameter part, outcome), built only when the pytest exit code, taken right after the pytest command, is 0 or 1, from the report in the pytest base folder, which the implementer never opens directly; a failure message is never shown; command and flags `[PROPOSED]` (§E) | §E; §F.2; M9; M10 |
| Tests marked at the name-list view | **OWNER-DECIDED** (04:24 +07, S32a-13): the Owner marks the tests that check raw data or imitate `src/loading.py`; they go to U-3 and are never read | §E; M10; U-3 |
| Outputs kept by the `rtk` hook | **OWNER-DECIDED** (04:24 +07, S32a-13): never read and never backed up; the Owner deletes them when the STEP closes | §G; U-9 |
| Column-guard record (CF-NA component 2) | **OWNER-DECIDED** (04:24 +07, S32a-14): from STEP 3.3 on, the column guard writes its result per configuration into each run manifest | §A item 9; M6 |
| pytest configuration | **OWNER-DECIDED** (2026-10-25 02:54 +07, S32a-8): `-c` points to an empty configuration file and `--rootdir` is set; file and flags approved at AG-0 (2026-10-26 17:10 +07, decision C-2; §E); `--noconftest` is kept as in STEP 3.1, so a tracked `conftest.py` is not loaded, and its role is checked at the name-list view (Owner, 04:24 +07, S32a-15 (c)) | §E |
| Tests that cannot run in the copy | **OWNER-DECIDED** (2026-10-25 02:54 +07, S32a-8): U-3 extends to tests whose proof needs a forbidden read; treatment decided at AG-0 (2026-10-26 17:10 +07, decision U-3; OD32-6) | M9; U-3 |
| Amendment of this contract after AG-0 | **OWNER-DECIDED** row OD-P3-123 (2026-10-26 17:10 +07, AG-0 decision C-6; S32a-9), committed with OD-P3-116 to OD-P3-127 and protocol version 5 before the AG-0 commit | §S |
| Full suite on the merge commit | **OWNER-DECIDED** (2026-10-25 02:54 +07, S32a-9): run on a copy of the merge commit before AG-4 | M13 |
| L4 (STEP 2.5) | **OWNER-DECIDED** (2026-10-25 04:24 +07): option A of `step32-contract-r2/ag0-decision-notes-draft-01.md`: STEP 3.2 receives L4 and writes its impact evaluation at Pha 7 into `docs/18` and evidence 18; recorded as OD32-8 at AG-0 | §A item 9; plan Pha 7 |
| Branch, copy root and evidence names | **OWNER-DECIDED** (2026-10-26 17:10 +07, AG-0 decision C-3 (c), (d) and (f); OD32-5): branch `step-3-2-models`; copy root `/Users/tranhien/credit09-test-copies/` (§E); evidence `docs/18-phase-3-model-code.md` and `docs/evidence/18-phase-3-model-code/` (plan §4 pattern) | §E; §F; §R |
| Working method and time box | **OWNER-DECIDED** (DS-1 j1, journal 2026-10-24): own branch, one commit per Pha, merged into `main` by the Owner only after AG-3; isolated copy by `git archive` of the Pha's commit, tests on committed code only; 4.5 days from AG-0, 4 to 5 accepted, a duration beyond five days reported at the day's decision sheet; no content cut to meet a date | §E; §R; §T |
| Pha breakdown | **OWNER-DECIDED as basis** (DS-1 k1): the 10 Pha and AG-0 to AG-4 of plan r3 phase 4; binding only at AG-0 | plan §3 |
| DS-1 decision sheet in the repository (two-repository rule) | **OWNER-DECIDED** (2026-10-26 17:10 +07, AG-0 decision C-4): `docs/evidence/18-phase-3-model-code/records/ds1-decision-sheet-draft-04.md`, byte-identical to the draft (SHA-256 `d5f329756d289a8361f951545e83cddf8afb753f57605a48340f28f55d42a5b6`), in the commit of this contract after AG-0 | §F |
| D10 (27 December), D11 (Streamlit fallback, rubric) | **PENDING**; not commitments of this contract | §T |

## A. Scope (code and synthetic tests only; no data read and no real fit)

1. **Code (UD-23, by branch) `[PROPOSED]`.** `src/models/` holds only `__init__.py` (0 bytes) at the base [listed by
   name on 2026-10-25]. New files:

   | File | Content | DEC-014 component | Pha |
   |---|---|---|---|
   | `src/models/pipeline_common.py` | steps shared by both branches: the DQ11 normaliser and token-collision checks (§6.1), the column guard against ineligible, key, label and gender columns, the S2 replacement and indicator, the S4 clip, the fallback binary rule and the three UD-63 cases (§6.2), the missing-value rules (§6.4) | pipelines (shared steps) | 1 |
   | `src/models/pipeline_onehot.py` | one-hot branch for LR, RF, XGBoost and LightGBM: encoder E-1, imputation, indicators, scaling for LR (§6.2) | pipeline per branch | 1 |
   | `src/models/pipeline_woe.py` | WOE branch for LR + WOE (§6.3, §7) | pipeline per branch | 2 |
   | `src/models/fold_procedure.py` | estimator construction with the fixed settings of §10; class weights from fold-train counts and sampling after the inner split (§8); inner split, F1 inner fit and refit, N_max, patience, stop confirmation (§9); seeds (§9.6) | CV runner (fold level) | 2, 3 |
   | `src/models/runner.py` | fit command; one subprocess per fold-job; isolation; environment cleaning; structured records; prediction passing P-2; the timing-mode storage controls (plan §11 items 1 to 6; §19.1, §19.7) | CV runner | 4 |
   | `src/models/scorer.py` | separate scoring command that refuses while S1 is empty or the approval record is missing (plan §11 item 1; §19.10); it takes the repository root as an explicit argument and runs every git command with `git -C <root>` | CV runner (scoring) | 4 |
   | `src/models/artifacts.py` | run manifest, column-to-predictor map A1, WOE tables, the fitted-step record of item 9, storage controls (§21; plan §11 item 7) | artifact writer | 4 |

   Tuning (STEP 3.4), ablation (STEP 3.6) and statistical reports (STEP 3.7) are written in those STEPs (YAGNI); the
   DEC-014 split stays the principle. Before Pha 1 the names are checked against the existing `src/` packages
   (`contracts/`, `explain/`, `features/`, `models/`, `pipeline/`, `scoring/`) for clashes.
2. **Preprocessing decisions written into code** (protocol v5 §6.1, §6.2, §6.4):
   - binary predictors: the fallback rule (a predictor is binary in fold k when its non-missing values in F are
     exclusively 0 and 1, decided from F only), recorded per fold (§0);
   - UD-63 cases 1 to 3: as protocol v5 §6.2 states (OD-P3-119);
   - S2: 365243 in `DAYS_EMPLOYED` replaced by missing by exact match, before any step fitted on F; indicator
     `DAYS_EMPLOYED_EQ_365243` (OD32-4) for RF, XGBoost and LightGBM, written in A1 with `source_predictor`
     `DAYS_EMPLOYED` and `kind` `missing_indicator`; in the LR branch the §6.2 missing indicator of `DAYS_EMPLOYED`; none
     in the LR + WOE branch (OD-P3-116);
   - S4: the three `BUR_DAYS_CREDIT_UPDATE_*` predictors clipped in LR on the one-hot branch at the 0.01 and 0.99
     quantiles of the non-missing values of F, method `linear` (§0; OD32-4), before imputation and scaling; kept by the
     trees; binned without a clip by WOE (OD-P3-117); a predictor of the three with no non-missing value in F follows
     case 3 of §6.2 and gets no clip (S32a-11);
   - S3: `c_min` = 50 in §6.1 step 2 (OD-P3-118).
3. **Tests on synthetic data only** (STEP 3.2 card; protocol v5): D-T1 to D-T12 (§6.7); W-T1 to W-T13 (§7); the class
   weight and sampling checks (§8); F1-T1 to F1-T11 (§9.5); determinism (§9.6); the fold-train-only fitting spy over
   every step fitted on F (the normaliser, the encoder, the imputer, the missing indicator, the scaler, the per-fold
   binary classification, the S4 clip bounds; in the WOE branch the binning and the WOE mapping); the column-guard test;
   runner isolation and storage controls (§19.1, §19.7, §21.7); the UD-71 identifier check of the runner (item 7); the
   tests of the S2 replacement, the S2 indicator and its A1 entry, the S4 clip, the S4 precedence of S32a-11 and the
   UD-63 cases, including the neutrality checks that protocol v5 §6.2 requires (the LR coefficient fitted on F, the
   solver's treatment of the intercept, the value imputed under `keep_empty_features=True`); W-T2 and W-T4 also on a
   `__RARE__` bin with no bad row in F, with `c_min` = 50; an import-origin test that each run collects first and that
   fails unless the `src` package it imports lies inside the copy's tree (§E) `[PROPOSED]`.
4. **Library checks on synthetic data** (STEP 3.2 card; protocol §10.6, §11, §17.2; UD-50, UD-58, UD-60), UNVERIFIED
   until they pass: Optuna log and integer suggestions (bounds and rounding); RF float `min_samples_leaf` with
   `bootstrap=True` and float `max_samples`; LightGBM `min_child_samples` under bagging with `subsample_freq=1`;
   `KBinsDiscretizer` with repeated quantiles; the importance APIs and their aggregation to the original predictor;
   LightGBM `bin_construct_sample_cnt` and its seed (UD-17); Optuna's failed-trial handling (UD-50). A behaviour that
   differs from OD-P3-65, OD-P3-71 or the protocol is BLOCKED and goes to the Owner; the specification is never
   changed by the implementer. The tests of these checks record their results only in forms that the inner mask M-B
   leaves unchanged, with no numeric character: "pass" or "fail", and "as registered: yes" or "as registered: no" for
   each behaviour, written verbatim (Owner, 20:30 +07, S32a-19, design R-C; 21:54 +07, R-C under M-B; 23:31 +07,
   S32a-29 (e)).
5. **S8 synthetic study** (protocol §17.2 checks 1 to 6; §17.3): run and recorded with its expectations unchanged;
   peak resident memory per fold-job on synthetic data (§6.5). The tolerance itself is decided by the Owner after this
   STEP, before the STEP 3.3 contract (UD-17). Its tests record only forms that the inner mask M-B leaves unchanged,
   with no numeric character, fixed before AG-0 (Owner, 20:30 +07, S32a-19, design R-C; 21:54 +07, R-C under M-B;
   designs R-A and R-D are not used): each form written verbatim (S32a-29 (e)): "pass" or "fail" for each check; for
   the differences of §17.3, "identical", or "largest difference exponent: " followed by the decimal exponent of the
   smallest power of ten that covers the largest difference in English words, "minus twenty" to "minus one", "zero",
   "plus one" to "plus five", and "below minus twenty" or "above plus five" outside that range `[PROPOSED]`; "above
   the limit: yes" or "above the limit: no" for the limit 1e-9; the peak resident memory as a ratio to the §6.5
   estimate written "peak memory band: " followed by one letter `[PROPOSED]`: A below 0.25, B from 0.25 to below 0.5,
   C from 0.5 to below 0.75, D from 0.75 to below 1, E from 1 to below 1.5, F from 1.5 to below 2, G 2 or more; counts
   as letter codes (A for one, Z for twenty-six, AA for twenty-seven) and "none" for zero. The self-test of §F.2 item
   5 checks that each of these forms, verbatim, passes the mask unchanged.
6. **Prediction passing P-2 (§0; plan §11 item 6; protocol §17.6 row 1, §19.7):** for every job, the child writes its
   prediction vector to a pipe as bytes (float64, little-endian, in the fixed order of the validation rows); the parent
   reads it into memory only, hashes it as §19.9 states and, for the fold-0 U and U re-run jobs, computes the largest
   absolute difference in memory; no prediction file and no temporary prediction file appears within the paths the runner
   creates or controls. Tested in Pha 4.
7. **Identifier check (UD-71, STEP 3.2 part) `[PROPOSED]`:** before any fit (from STEP 3.3), the runner checks that the
   identifier set it loads through `splits.load_development` equals the Development identifiers of the feature table,
   with no duplicate and nothing missing or extra, and that the SHA-256 of `artifacts/splits.json` equals its evidence
   16 pin; in STEP 3.2 the check is built and tested on synthetic data only.
8. **First full suite** in a copy of the branch head (plan §3 rule 5; OD-P3-3), at Pha 7, after the S32-p review of
   its proof and the Owner's acceptance of the proof (M12); again on a copy of the merge commit before AG-4 (M13).
9. **Obligations received from `docs/17-phase-3-intake.md` §"Obligations" (S32a-7):**

   | Obligation | `docs/17` line | Output in STEP 3.2 | Gate | Record |
   |---|---|---|---|---|
   | CF-H-6.r4, one component | 91 | slot S4 filled before any fit (protocol v5 §6.4; OD-P3-117); the S4 clip and its tests | M2 | evidence 18, item `CF-H-6.r4` |
   | CF-NA component 2 | 92 | for every STEP 3.2 feature set (the one-hot and the WOE configurations of the runner), a recorded check that `SK_ID_CURR` is not a predictor: the column-guard test (Pha 1) and the A1 constraint test that no row has `SK_ID_CURR` as `source_predictor` (Pha 4) `[PROPOSED]`; from STEP 3.3 on, the column guard writes its result per configuration into each run manifest, so that every PHASE 3 feature set, X and A, B, C of STEP 3.6 included, has its recorded check (Owner, 04:24 +07, S32a-14), the record tested on synthetic data at Pha 4 `[PROPOSED]` | M2; M6 | evidence 18, item `CF-NA component 2` |
   | CF-H-5.r4 component 2 | 95 | the pipeline records that every imputer and encoder is fitted inside the fold-train: the fitting spy (Pha 1 and 2) and, for runs from STEP 3.3 on, a record in the run manifest, per fold-job, of each fitted step with the row count and the SHA-256 of the identifiers it was fitted on, equal to those of the fold-train, tested on synthetic data `[PROPOSED]` | M2; M3; M6 | evidence 18, item `CF-H-5.r4 component 2` |
   | CF-365243, one component | 96 | slot S2 filled before any pipeline uses it (OD-P3-116); the replacement and indicator tests | M2 | evidence 18, item `CF-365243` |
   | L4 (STEP 2.5) | 98 | a written impact evaluation of the clause of the INST G24 that is always true (STEP 2.5 contract line 520): which control of PHASE 3 checks the column names of the feature table independently of G24, from the files of §F.1 only; no code of STEP 2.5 is changed; a read outside §F.1 stops and goes to the Owner (Owner, 04:24 +07, option A) | AG-2 `[PROPOSED]` | evidence 18, item `L4 impact evaluation`; `docs/18` |

Not in scope: any read of `data/` or `artifacts/`; any fit on real data; tuning; Optuna studies; the timing run; any
edit of `src/scoring/`, the STEP 2.9 script, closed code, tests or contracts; any new dependency; the Holdout.

## B. Preconditions

1. STEP 3.1 closed (`OD31-26`).
2. Protocol version 5 approved (OD-P3-122, with the status of its §27.2 item 2), committed by the Owner, its T5 check
   done and its version-register row committed (OD-P3-121; C11 of the change list); OD-P3-114 and OD-P3-115 committed
   (`884e7dc`); OD-P3-116 to OD-P3-127 committed with version 5.
3. Protocol integrity at Pha 0 and at the start of every Pha: M1.
4. This contract and its plan approved at AG-0, after the shared review and its re-check (§H).
5. The standing read list of §F.1 and the grants of §F.2 decided at AG-0, item by item.
6. The branch created by the Owner from the base commit of the document control.
7. The stop of S32a-1, S32a-13, S32a-16, S32a-18, S32a-22 and S32a-28 lifted: the reviewer reports S32a-1, S32a-13, S32a-18 and S32a-28 resolved at a re-check, the Owner closes them and decides to continue (OD-P3-107 items (2) and (6)).
8. Interpreter outside the repository: `/Users/tranhien/venvs/credit09-py312/bin/python`.
9. The Owner's seal checks S-1 to S-3 (STEP 3.1 contract §G.1) at Pha 0 and at closure.

## C. Approval gates

| Gate | Content | Allows |
|---|---|---|
| AG-0 | this contract and plan after the shared review and its re-check (§H); protocol version 5 in force (§B item 2); the decisions of §0 marked `[CHƯA CHỐT]` or PENDING taken; §F.1 and §F.2 granted; the blockers of §U cleared; recorded as `OD32-n` rows and committed on `main` with this contract | Pha 0 and Pha 1 |
| Pha gates | one line each in the day's decision sheet (tier B, OD-P3-114), with the acceptance of each proof before its run (§E) | the next Pha, in the order of the plan |
| AG-1 | Pha 1 to 6 complete: code and synthetic tests pass in the copies; library-check results; S8 study results | Pha 7 |
| AG-2 | the S32-p review of the Pha 7 proof (M12); the full suite and the hygiene test in the copy of the branch head (M9); evidence 18 and `docs/18`, the L4 impact evaluation of §A item 9 included | Pha 8, the review of S32-b |
| AG-3 | review outcome of S32-b; no open MATERIAL or rule-4 finding | the Owner's merge of the branch into `main` |
| AG-4 | the suite on the copy of the merge commit (M13); closure record (journal entry, status lines, seal checks at closure); every gate M1 to M13 PASS at its point | the commit proposal of the closure record |

No gate is a commit approval; each commit is approved separately (§R).

## D. Gates M1 to M13 `[PROPOSED]`

Statuses PASS / FAIL / BLOCKED / PENDING, with the lifecycle of the STEP 3.1 contract §D: PENDING only before the
evaluation point; a FAIL or BLOCKED gate stops the STEP and goes to the Owner; the implementer never turns it into PASS,
never edits a test expectation after the result and never relaxes a tolerance.

| Gate | PASS when | Verified by | On failure | Evaluated at |
|---|---|---|---|---|
| M1 protocol integrity | the SHA-256 of `protocol-phase-3.md` equals the latest §17 register row, and the protocol file and §17 are the same on `main` and on the branch head | `git show <main commit>:<path>` and `git show <branch head>:<path>` for the protocol and the PHASE 3 plan, each hashed with `shasum -a 256`; the §17 rows compared | BLOCKED; no work | Pha 0; the start of every Pha |
| M2 preprocessing | D-T1 to D-T12 pass; the S2, S4 (with the S32a-11 precedence), binary-rule and UD-63 tests pass, the neutrality checks included; the fold-train-only fitting spy over every step fitted on F (normaliser, encoder, imputer, missing indicator, scaler, per-fold binary classification, S4 clip bounds) and the column-guard test pass | the results table of §F.2 for the node IDs run in the copy of the Pha's commit | BLOCKED (§6.7: "no pipeline enters STEP 3.3 until all pass") | Pha 1 (D-T12 at Pha 2) |
| M3 WOE | W-T1 to W-T13 pass, the `__RARE__` case of §A item 3 and the fitting spy over the WOE binning and mapping included | as M2 | BLOCKED | Pha 2 |
| M4 weights and sampling | the §8 checks pass: class weights from fold-train counts, sampling after the inner split, `sample_weight`, RF `max_samples` | as M2 | BLOCKED | Pha 2 |
| M5 F1 procedure | F1-T1 to F1-T11 and the determinism tests pass | as M2 | BLOCKED | Pha 3 |
| M6 runner | isolation, environment cleaning, structured classification, separate fit and scoring commands with the scorer's refusal, the timing-mode storage controls and P-2 (§A item 6), the UD-71 check, A1 with the S2 indicator entry and the `SK_ID_CURR` constraint, the fitted-step record and the per-configuration column-guard record of §A item 9, the absence of any early-stopping score in outputs, logs and artifacts | as M2 | BLOCKED | Pha 4 |
| M7 library checks | each check of §A item 4 shows the behaviour that OD-P3-65, OD-P3-71 and the protocol rely on | the recorded check results, in the forms of §A item 4 | BLOCKED and presented to the Owner; the specification is not changed | Pha 5 |
| M8 S8 study | checks 1 to 6 run and recorded, their expectations unchanged; the LightGBM question of §17.2 answered or recorded UNVERIFIED | the recorded results, in the forms of §A item 5 | BLOCKED when a check cannot be run; an unexpected result is recorded and goes to the Owner (§17.2); S8 stays AWAITING EVIDENCE | Pha 6 |
| M9 suite | after M12: the full suite and the hygiene test pass in the copy of the branch head, under U-3 for the tests listed there | the exact command as executed, the exit code taken right after the pytest command and written as a word ("zero", "one" or "other", so that the record holds no numeric character under M-B) and the results table of §F.2 with its total line, built only for exit code 0 or 1 from a report removed before the run; the console output is never shown (§E; §F.2) | FAIL on a failing test; BLOCKED where a test has no accepted proof | Pha 7 |
| M10 data boundary | no read of `data/` or `artifacts/` by the implementer, the new code or its tests; `access_scan` on the new files reports no violation; every copy is made by the path-list command of §E, and its name list shows no path outside `src/`, `tests/` and the configuration files the accepted proof names, and no path of `data/`, `artifacts/`, `docs/`, evidence 09, the DEC-060 evidence file or the decision record; the Owner viewed the name list of the first archive before its first extraction and marked the tests of U-3; every read of an existing file under `src/` or `tests/` went through the structure view of §F.2, and no marked test was read; no console output of a test was shown, every test outcome was shown only as the results table, every other output and record named in §F.2 went through the inner mask, and no raw copy was kept; at Pha 0 the `rtk` hook was off: `wc -l` on two files ended with a line `total`, not `Σ`; the copy root is outside the drafts folder, every git working tree and every backup (Owner check at Pha 0); the Owner's seal checks recorded at Pha 0 and at closure. A name list shows names only: it does not show whether a file under `src/` or `tests/` holds a copy of never-read content under another name, which is why that content is reached only through the structure view | static scan; the name list recorded for every copy, with the Owner's marks; the command record; the Owner-attested checks | FAIL on a finding; BLOCKED when a check is missing | Pha 0; every copy; Pha 7; closure |
| M11 review | the runner safety review of the card (PHASE 3 plan §5): the review of S32-b complete, with no open MATERIAL or rule-4 finding | the review report | BLOCKED while a finding is open (OD-P3-107) | Pha 8 |
| M12 proof review | the review of S32-p (the Pha 7 proof) complete, with no open MATERIAL or rule-4 finding, and the Owner's acceptance of the proof recorded, before the first full suite runs | the review report; the acceptance line | BLOCKED while a finding is open (OD-P3-107) | Pha 7, before the run |
| M13 merged tree | after the Owner's merge: the files of `src/` and `tests/` in the copy of the merge commit are the same as those of the branch-head copy of M9, by a command that answers only same or different (`diff -rq` of the two trees, or `cmp` file by file), with no hash list kept (Owner, 20:30 +07, S32a-19, design R-B); and the node-ID set of M9 passes there under its accepted proof; a difference needs a new proof accepted by the Owner | the same-or-different answer; the command as executed, the exit code taken right after the pytest command and written as a word ("zero", "one" or "other") and the results table of §F.2 (S32a-29 (i)) | FAIL on a failing test; BLOCKED on a difference without an accepted proof | Pha 9, before AG-4 |

## E. Test safety and the isolated copy

- **Where tests run:** only in a copy of a commit, never in the repository; tests run on committed code only, and an
  uncommitted change is never tested or counted (DS-1 j1).
- **Copy root (OD32-5):** `/Users/tranhien/credit09-test-copies/`, a new folder directly in the Owner's home folder,
  fixed by the Owner at AG-0 (2026-10-26 17:10 +07, decision C-3 (d)). It is outside
  `~/CREDIT09-local-drafts/`, outside every git working tree and outside every backup, and its name does not begin with
  `step32-` (Owner, 02:54 +07). At Pha 0 the Owner checks that `git -C <copy root> rev-parse --show-toplevel` fails
  (no enclosing repository) and that no backup mirrors the folder. Each copy is a new subfolder `<nn>-<commit12>/`
  holding `archive.tar`, the extracted tree `tree/`, the empty configuration file and the pytest base folder.
- **Copy command (path list only):** `git archive --format=tar -o <copy>/archive.tar <commit> src tests
  [<configuration file named by the accepted proof> …]`; never `data/`, `artifacts/` or `docs/` (Owner, 02:54 +07).
  The exact syntax is checked at Pha 0 [UNVERIFIED]. Then `tar -tf <copy>/archive.tar` (names only) is recorded;
  before the first extraction the Owner views that name list and marks the tests that check raw data or imitate
  `src/loading.py`, which go to U-3 and are never read (Owner, 02:54 and 04:24 +07); then `tar -xf <copy>/archive.tar
  -C <copy>/tree`. A configuration file is named by a proof written on a copy already made, so it enters only a second
  copy, made with that file in the path list, which gets its own name list and proof (S32a-15 (d)). The implementer
  never deletes a copy; the Owner deletes the copies when the STEP closes.
- **Never read in a copy:** every copy of `src/loading.py`, except through the structure view (G-1); evidence 09; the
  DEC-060 evidence file; the decision record; anything under `data/` or `artifacts/` (Owner, 02:54 +07); the tests
  marked at the name-list view (Owner, 04:24 +07). The path list keeps the paths of all but `src/loading.py` out of
  every copy, and M10 checks those paths on each name list. A name list cannot show whether a file under `src/` or
  `tests/` holds such content under another name, so every existing file under `src/` and `tests/` is read only
  through the structure view of §F.2 (S32a-13, S32a-18).
- **Command `[PROPOSED]`,** from `<copy>/tree`, modelled on the STEP 3.1 run (journal, I11 of 2026-10-23): `env -i
  HOME="$HOME" PATH=/usr/bin:/bin PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONDONTWRITEBYTECODE=1
  GIT_CEILING_DIRECTORIES=<copy root> /Users/tranhien/venvs/credit09-py312/bin/python -I -B -m pytest -c
  <copy>/pytest-step32-empty.ini --rootdir=<copy>/tree --noconftest -p no:cacheprovider --import-mode=importlib
  --basetemp=<copy>/pytest-tmp --junitxml=<copy>/pytest-tmp/report.xml -q --tb=no -rN --disable-warnings <node IDs> >
  /dev/null 2>&1; status=$?`, run after `rm -f <copy>/pytest-tmp/report.xml`, which removes the report of an earlier
  run; `status=$?` takes the exit code at once, right after the pytest command and before any other command (Owner,
  23:31 +07, S32a-29 (i)); then `/Users/tranhien/venvs/credit09-py312/bin/python -I -B
  ~/CREDIT09-local-drafts/step32-contract-r7/tools-rev3/test_results_table_r7.py <copy>/pytest-tmp/report.xml "$status"`,
  which builds the table only for the pytest exit code 0 or 1 and otherwise shows nothing (Owner, 21:54 +07, S32a-26
  (c) and (e)) [`--junitxml` UNVERIFIED for the pinned pytest version; checked at Pha 0 on a synthetic test]. The
  console output is discarded and never shown; the outcome is shown only as the results table of §F.2, built from the
  JUnit report, which the implementer never opens directly (Owner, 20:30 +07, S32a-18). The flags keep the report
  short. The rows follow the order of the report, which is the run order; it equals the order of collection when no
  plugin reorders the tests, which `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1` supports [I] (S32a-26 (d)). `[PROPOSED]`: a
  parametrised test is selected by its file or function, so all its cases run together; a single case cannot be
  excluded for U-3, since its parameter part is never shown (S32a-21 (d)). A test whose name holds a numeric character
  shows masked in the table and cannot be written back as a node ID; it is selected, or excluded under U-3, by its
  file (S32a-29 (k)). The Owner turns the `rtk` hook off for the sessions that work on STEP 3.2 before Pha 0; at Pha
  0, `wc -l` on two files must end with a line `total`, not `Σ`, and a `Σ` is BLOCKED and goes to the Owner (Owner,
  21:54 +07, S32a-25; the `/bin/echo` method of r5 is dropped). `[PROPOSED]`: `wc -l` is run as a command of its own,
  the form in which the hook was seen to rewrite it; a line `total` shows only that this form was not rewritten
  (S32a-29 (l)). Seen on 2026-10-25 [V]: in the implementer's session the hook rewrote `wc -l` run alone (a line `Σ`)
  and left it unchanged after `cd … &&` and another command; in the reviewer's session of the re-check of r6 it
  rewrote `wc -l` after other commands separated by `;` (a line `Σ`). The configuration file is written by the
  implementer in the copy subfolder, outside `tree/`, with the content of the STEP 3.1 file (SHA-256
  `8250d20f42b419af40706490ead78aabab9feba93eab09a3f626e3de5256e1f4`, journal record table) [the content is not read
  here; it is fixed at Pha 0]. `--noconftest` is kept, as in STEP 3.1, so a tracked `conftest.py` is never loaded;
  whether one exists is seen in the name list, and its role is checked by the Owner at that view (Owner, 04:24 +07,
  S32a-15 (c); wording S32a-17 (d)); `[PROPOSED]`: a test that needs one of its fixtures goes to U-3. A tracked pytest
  configuration file is not used, since `-c` names the empty file.
- **Import origin:** how the tests import `src` under `-I` is not known [UNVERIFIED]; the import-origin test of §A item 3
  runs first in every node-ID set, and a `src` found outside `<copy>/tree` is BLOCKED.
- **Git in tests:** no test runs git outside a temporary repository that it creates with `git init` under the pytest
  base folder, with synthetic plan and protocol files, `GIT_CONFIG_GLOBAL=/dev/null`, `GIT_CONFIG_NOSYSTEM=1` and a
  fixed author; the scorer receives that repository root as its argument (S32a-8 item (5)).
- **Proof before each run (OD-P3-3; plan §11 item 5):** the exact command; the name list of the copy; the tests marked
  at the name-list view, listed under U-3; the module-level statements of the import closure of the tests and their
  autouse and requested fixtures, read for file access through the structure view (§F.2; its module-level mode for G-1
  to G-3), with the questions it cannot answer put to the Owner from the fixed list of §F.2 item 6; every path a test
  opens and every glob root inside `<copy>/tree` or the pytest base folder; no symlink (from `tar -tvf`); git commands
  only as stated above. The proof is a file; **the Owner accepts it before the run**, by one line in the day's
  decision sheet naming the proof's SHA-256, which the Owner computes at acceptance (Owner, 02:54 +07; 20:30 +07,
  S32a-19, design R-B); a run without that line is BLOCKED. A fix commit gets a new copy and a new proof.
- **Synthetic data only:** every test builds its data in memory or in the pytest base folder; no test reads `data/`,
  `artifacts/` or a sealed path.
- **Hygiene test:** run by the Owner before each commit in the repository (OD-P3-53); in the copy at Pha 7 it covers only
  the exported paths.
- **Full suite:** first run at Pha 7 in the copy of the branch head, after M12; again at Pha 9 on the merge commit (M13).

## F. Read, write and execute scope

| Kind | Paths or actions |
|---|---|
| Read | this contract and its plan; the standing read list of §F.1 and the grants of §F.2, from AG-0 `[NOT GRANTED]` |
| Create (on the STEP 3.2 branch) | the files of §A item 1; `tests/test_models_pipeline_common.py`, `tests/test_models_pipeline_onehot.py`, `tests/test_models_pipeline_woe.py`, `tests/test_models_fold_procedure.py`, `tests/test_models_runner.py`, `tests/test_models_library_checks.py`, `tests/test_models_s8_study.py`, `tests/test_models_import_origin.py` `[PROPOSED]`; `docs/evidence/18-phase-3-model-code/evidence.json` and `docs/18-phase-3-model-code.md` `[PROPOSED]` |
| Create (outside the repository) | the copies of §E in the copy root; the proofs, run records and day's decision sheets in `~/CREDIT09-local-drafts/step32-execution/` (OD32-5) |
| Modify | on `main`, by the Owner's commits: `execution-plan-phase-3.md` (new `OD-P3-n` rows only); the journal (append only, entries drafted by the implementer and committed by the Owner); this contract and its plan (their status lines; the `OD32-n` rows of §V; amendments only under OD-P3-123) |
| Must not read or open | `data/` and every path under it; `artifacts/`; the repository `docs/quyet-dinh-da-chot.md` and every copy; the A.10 and A.14 Owner-only records; evidence 09 (`docs/evidence/09-holdout-seal/`) and every copy; the DEC-060 evidence file under `docs/evidence/15-quality-leakage-audit/` and every copy; `src/loading.py` and every copy, except through the structure view of §F.2; anything under `data/` or `artifacts/` in any copy; any existing file under `src/` or `tests/`, in the repository or in a copy, except through the structure view of §F.2; the console output of a test run and the JUnit report, except as the results table of §F.2; any other file a test writes in the pytest base folder, except through the inner mask of §F.2; the tests marked at the name-list view (U-3); the outputs kept by the `rtk` hook (§G); `.venv`; session transcripts and shell history |
| Must not modify | `src/scoring/`; `src/pipeline/`; closed-STEP code, tests and contracts; evidence 01 to 17; the frozen contract; `data/`; `artifacts/`; the protocol (only through an amendment) |
| Must not delete | any copy of §E (the Owner deletes them at closure) |
| Must not execute | any fit on real data; Optuna studies; the timing run; any test without its accepted proof; any test in the repository; any command that reads `data/`; any git command inside a copy except in a test's temporary repository |
| Git commands | read-only, exact paths: `git rev-parse HEAD`; `git status --porcelain -- <exact files>`; `git --no-pager diff -U0 -- <exact files>`; `git diff --quiet HEAD -- <exact file>`; `git log -1 --format=%H -- <exact file>` and `git show <commit>:<exact file>` (T5 of protocol v5; M1); `git archive` with the path list of §E `[NOT GRANTED]`. No command without an exact path, no wildcard |
| Staging, commits, branch, merge, push | by the Owner only (OD-P3-48): branch creation, `git add -- <exact files>`, the staged-set check, `git commit`, the merge after AG-3, push |

### F.1 Standing read list (tier B, OD-P3-114 item (3)) `[NOT GRANTED; granted at AG-0, item by item]`

| # | Path | Purpose | Scope | Never output |
|---|---|---|---|---|
| L-1 | `plans/260925-roadmap-phase-0-10/protocol-phase-3.md` | the specification | whole file | — |
| L-2 | `plans/260925-roadmap-phase-0-10/execution-plan-phase-3.md`; `nhat-ky-thuc-thi.md` | rules, rows, journal | whole files | — |
| L-3 | `docs/17-phase-3-intake.md` | the STEP 3.1 facts the code relies on | whole file | — |
| L-4 | `src/pipeline/splits.py`, `src/config.py`, `src/pipeline/evidence.py`, `src/pipeline/staging.py`, `src/__init__.py`, `src/pipeline/__init__.py`, `src/paths.py`, in the copy of the Pha's commit | the import closure of the runner tests and of `access_scan` (§E proof; M10); the signatures of `load_development` and `access_scan` | module-level statements only, through the module-level mode of the structure view (§F.2); never a function or method body; the two signatures through question Q-4 of §F.2 item 6 | the values the modules reference |
| L-5 | `tests/test_code_hygiene.py` | what the hygiene test scans | whole file | — |
| L-6 | `requirements.txt` | the pinned library versions for the checks of §A item 4 | whole file | — |
| L-7 | `src/pipeline/regression.py` (`governance_counts`) and the manifest tests of `tests/test_regression.py` | the new files do not break the manifest or the counts | the named function and tests | — |

Common rules (as STEP 3.1 contract §F.1): no extension to another file, function or version; a read stops on content
outside its scope (reported by kind, never by value). The protocol and the PHASE 3 plan are read under L-1 and L-2
only (S32a-10). L-4, L-5 and L-7 name existing files under `src/` and `tests/`: they are read only through the
structure view of §F.2, L-4 in its module-level mode and L-5 and L-7 in its full mode (Owner, 04:24 +07, S32a-13;
20:30 +07, S32a-18; 21:54 +07, S32a-23 (a)).

### F.2 Output protection, and reads granted on their own `[NOT GRANTED]`

**Output protection (Owner, 2026-10-25 04:24, 19:13, 20:30, 21:54, 23:31 and 23:54 +07, and 2026-10-26 00:13 +07;
S32a-13, S32a-16, S32a-18, S32a-22, S32a-28; design M-C with M-B inside).** No free text of an existing file under
`src/` or `tests/`, or of a run of one, is shown or recorded: tools show only what each step needs, an inner mask
removes every prefixed number and every numeric character from every output they give and from every other output and
record (its residual risks are in item 7), and no raw copy is kept. The tools are scripts outside the repository, in
`step32-contract-r7/tools-rev3/`; they are run as `/Users/tranhien/venvs/credit09-py312/bin/python -I -B
~/CREDIT09-local-drafts/step32-contract-r7/tools-rev3/<tool> <arguments>`. A tool leaves standard error empty when it
succeeds and prints only its fixed line there when it fails (S32a-27).

1. *Reading existing code* (L-4, L-5, L-7, G-1 to G-3, the proofs): only through the structure view
   (`structure_view_r7.py`), built with the standard-library parser `ast`; the file is never run. The file must be
   valid UTF-8 and may declare no other encoding; the decoded text is parsed, so the bytes are never decoded by a
   declaration (Owner, 23:31 +07, S32a-29 (f) (b)). Every warning of the parser is suppressed (Owner, 23:31 +07,
   S32a-27). The view holds only the kind of each module-level statement (positions as letter codes), the imported
   names, the called names and the file-access calls with their arguments, path construction by `Path` and `PurePath`
   included; a name bound by `from X import y` is resolved to `X.y` (S32a-29 (g)); `[PROPOSED]`: process and
   environment calls are listed apart, under their own heading (S32a-23 (c)). Literals are shown only as their types,
   except the string arguments of the listed calls, which pass through the inner mask (S32a-23 (b)); comments and
   docstrings are never shown; a read, decode or parse error shows nothing on standard output. Its module-level mode
   (`--module-level`), used for G-1 to G-3 and L-4, shows only what runs at import time, exactly within `OD31-20`:
   "module-level statements only, never a function or method body" (S32a-23 (a)). The view is not widened (S32a-24).
2. *Running existing tests:* the console output is never shown. The JUnit report is removed before each run; the
   outcome is shown only as a table (`test_results_table_r7.py`) built from it, which the implementer never opens
   directly, and only when the pytest exit code, taken right after the pytest command (§E), is 0 or 1: the position in
   the order of the report as a letter code, `file::function` without the parameter part, the outcome, and a total
   line with the counts as letter codes. A failure message is never shown.
3. *The inner mask M-B* (`mask_numeric_r7.py`), with no threshold. First, each character is normalised by NFKC, one
   character at a time so that every position maps back to the character it came from, and every character of category
   Nd in the result is written as the ASCII digit of the same value (`unicodedata.decimal`), as Python's `int()` reads
   it, so that `٠x١F`, `०x1F` and `0x١F`, which `int(s, 16)` reads as 31, are found (Owner, 2026-10-26 00:13 +07); on
   that text every prefixed number token is found (Owner, 23:54 +07): `0x` or `0X` followed by `[0-9A-Fa-f_]`, an
   optional fraction `.` followed by `[0-9A-Fa-f_]*`, the digits before the dot being allowed to be absent (as in
   `0x.Fp1`), and an optional exponent `[pP][+-]?[0-9_]+`; `0o` or `0O` followed by `[0-7_]`; `0b` or `0B` followed by
   `[01_]`. Every original character that a token covers is masked, so the full-width form `０ｘ１Ｆ` and the letter
   digits of a hexadecimal integer or floating number go with it (Owner, 23:31 +07, S32a-28; 23:54 +07). A `0`
   followed by a prefix letter starts a new token, also inside the fraction and the exponent, so adjacent tokens such
   as `0xface_0xbeef` are each masked whole, which the rule as first written does not do (Owner, 2026-10-26 00:13
   +07). Second, every character with a numeric value is masked, each run replaced by `<N>`: a character of Unicode
   category Nd, No or Nl; `[PROPOSED]`: a character of another category that has a numeric value (for example the CJK
   numerals); and a character whose NFKD form holds such a character (for example U+33E0) (Owner, 23:31 +07, S32a-29
   (f) (a)), which is also every character whose NFKC form holds one. Masking is decided on the original characters,
   so a numeral such as `Ⅻ`, whose NFKC form is the ASCII letters `XII`, is still masked; every other character is
   kept as it was. The result is checked again with the same definitions, with `str.isnumeric`, `str.isdigit` and
   `str.isdecimal`, and for a prefixed number in the same normalised form, Nd digits written as ASCII digits; anything
   left, or any other error, shows nothing (S32a-29 (a)). It needs no knowledge of a forbidden value, so no such value
   is ever typed into a command. Under option (i) of item 7 of the entry of commit `382f7d1`, M-B replaces the
   four-digit threshold of decision 4 of the entry of commit `1a03053` (Owner, 04:24 +07) and of decision 6 of the
   entry of commit `ed32174` (Owner, 19:13 +07), and the rules of M-A of item 8 of the entry of commit `382f7d1` for
   scientific notation and for units and magnitude words (item 8 of the entry of commit `5eb2f00`); the rule for
   integers in hexadecimal, octal or binary notation of decision 6 of the entry of commit `ed32174` and of item 8 of
   the entry of commit `382f7d1` is kept, in the prefixed form above (Owner, 23:31 +07; items 4 and 9 of the journal
   entry of commit `2af759d6a8c01b5fd92e0f5c12d15ea271b3c01c`).
4. *Every other output* of a command that reads or runs an existing file under `src/` or `tests/` (logs; the files a
   test writes in the pytest base folder), and every record taken from such output (evidence 18, `docs/18`, the day's
   decision sheets), goes through the inner mask before it is shown or written. A SHA-256 value or commit ID that such
   a record takes from that output keeps only the letters that the mask leaves; the proof acceptance line holds the
   SHA-256 that the Owner computes (§E), which is not such output (S32a-26 (g)).
5. *Self-test* (`selftest_r7.py`): it scans every Unicode code point and checks that no character with a numeric
   value, directly or in its NFKD or NFKC form, is left, that every other character is kept in order, and that each
   character numeric only through such a form is masked alone (S32a-29 (f) (c)); reference masks are run on the same
   inputs to show that each check tells the decided rule from a weaker one: one that removes only decimal digits, one
   without the NFKD rule, one without the prefixed-number rule, one with the prefixed-integer rule as first written,
   one with the integer-only rule of the first version of r7, one without the NFKC step, and one without the step that
   writes Nd digits as ASCII digits (S32a-29 (b); 23:54 +07; 2026-10-26 00:13 +07); prefixed numbers in strings,
   names, test names and a log, in both cases, with and without `_`, adjacent ones, the full-width form `０ｘ１Ｆ`, the
   floating forms `0x1.Fp3`, `0x.Fp1` and `0X1.8P-1`, and the native-digit forms `٠x١F`, `०x1F`, `0x١F`, `0o١7` and
   `0b١0` included, are masked whole, with no hexadecimal digit left (S32a-28; Owner, 23:54 +07; 2026-10-26 00:13
   +07); every case of that set that Python's `int(s, 0)` or `float.fromhex(s)` reads as a number is masked to exactly
   `<N>` (Owner, 2026-10-26 00:13 +07); and the over-masking of item 7 is as expected; the fixed result forms of §A
   items 4 and 5, verbatim, and the letter codes pass the mask unchanged (S32a-29 (e)); the structure view, in both
   modes, shows the expected items, resolves `from` imports, shows nothing numeric and no hexadecimal letter digit,
   and in module-level mode nothing from a function, method, nested function, lambda or decorator body (S32a-29 (d));
   for a synthetic file with invalid escapes at module level and in a function body it shows the view with standard
   error empty, while a reference parse without the filter writes warnings for it (S32a-27); it refuses a declared
   encoding other than UTF-8; it never runs a synthetic module, whose first statement would create a marker file
   (S32a-29 (c)); the table holds no message, no parameter, no numeric character and no hexadecimal letter digit, and
   refuses an exit code other than 0 or 1; every tool leaves standard error empty on success, prints exactly its fixed
   line on failure and fails closed. The tools and the self-test were written before the re-check and run only on the
   synthetic files of `step32-contract-r7/tools-rev3/` (the journal entry of commit
   `2af759d6a8c01b5fd92e0f5c12d15ea271b3c01c`, item 14), never on a file of the repository, of `src/` or `tests/`, or of a
   copy, before AG-0; the Owner reruns the self-test in the Owner's own terminal at AG-0 and approves the tools with
   its result (U-8).
6. *Questions to the Owner* (S32a-24): a proof question that the view cannot answer is put to the Owner, who answers
   yes or no in a line of the day's decision sheet. `[PROPOSED]` fixed list: Q-1, does the test file, or a fixture it
   uses, open, list or write a path outside the copy's tree and the pytest base folder? Q-2, does a fixture that the
   test uses have `autouse=True` and touch the file system? Q-3, does a module-level assignment of the test file or of
   its import closure build a path into the repository, `data/` or `artifacts/`? Q-4, do `splits.load_development` and
   `access_scan` accept the arguments that the new code passes, as the proof writes them? Q-5, does the test read an
   environment variable that changes a path or a seed? Q-6, does the test need a fixture of a tracked `conftest.py`? A
   "yes" to Q-1, Q-3 or Q-6 sends the test to U-3; a "yes" to Q-2 or Q-5 needs the Owner's decision before the run; a
   "no" to Q-4 is BLOCKED. The Owner's time is in §T.
7. *Residual risks accepted by the Owner* (23:31 and 23:54 +07, and 2026-10-26 00:13 +07; item 13 of the journal entry
   of commit `2af759d6a8c01b5fd92e0f5c12d15ea271b3c01c`): hexadecimal written without a prefix, including the escapes `\x`
   and `\u`, the notation `U+` and `int(..., 16)`; numbers written in words; Roman numerals written in ASCII letters,
   including an identifier that holds a Roman numeral character such as `Ⅻ`, which the parser normalises by NFKC so
   that it reaches the view and the table as ASCII letters (`XII`); group separators and magnitude words, which keep
   the shape of a number (`<N>,<N>,<N>`, `<N> million`); encoded data (for example a value in base64 or as a hash).
   Over-masking is expected and safe (Owner, 23:54 +07): characters that follow a prefixed number and fit its pattern
   (hexadecimal digits, `_`, a dot) are masked with it, for example `test_0xABC_case` becomes `test_<N>se` and
   `file_0xABC.txt` becomes `file_<N>txt`.

| # | Read | When | Rule |
|---|---|---|---|
| G-1 | `src/loading.py` in the copy of the Pha's commit, for the import-closure proof of tests that import `src.pipeline.splits` | from Pha 4, each time a proof needs it | as `OD31-20` (STEP 3.1 contract): module-level statements only, never a function or method body, through the module-level mode of the structure view; absolute row counts on the never-output list; granted at AG-0 as `OD32-n` |
| G-2 | the remaining code a proof needs (the import closure, as in `OD31-20`) | when a proof needs it | only through the module-level mode of the structure view; never a file of the never-read list |
| G-3 | the existing tests in the copy of the branch head, with their import closure, except the tests marked at the name-list view | Pha 7, for the proof of the full suite (S32a-8 item (2)) | only through the module-level mode of the structure view, with the questions of item 6 for what it cannot show; granted at the Pha 7 proof line, before S32-p; a test whose proof needs a forbidden read is not read further and goes to U-3 |

## G. Holdout boundary

STEP 3.2 reads no data. The Owner runs S-1 to S-3 (STEP 3.1 contract §G.1) at Pha 0 and at closure. Controls: the new
code and tests open no path under `data/` or `artifacts/` (static scan with `access_scan`; M10); the runner calls only
`splits.load_development`, and only from STEP 3.3 on (plan §11 item 2); every copy is made from the path list `src/`,
`tests/` and the configuration files a proof names, and its name list shows no `data/` path (the tracked
`data/raw/CHECKSUMS.txt` that README line 95 names included), no `artifacts/` path and no `docs/` path, so no path of
evidence 09, of the DEC-060 evidence file or of the decision record. What a file under `src/` or `tests/` holds is not
shown by its name: every existing file there, `src/loading.py` included, is read only through the structure view of
§F.2, the tests marked at the name-list view are not read, the outcome of a test run is shown only as the results
table of §F.2, and every other output of a command that reads or runs such a file, with every record taken from it,
goes through the inner mask (§F.2). Outputs that the environment's `rtk` hook keeps under `~/Library/Application
Support/rtk/tee/` are never read and never backed up; the Owner turns the hook off for the STEP 3.2 sessions before
Pha 0 and deletes those outputs when the STEP closes (U-9). The closure statement is limited to: "within these
controls, no access to `data/` or the Holdout by this STEP's code, tests or commands is recorded".

## H. Review

1. **Subjects named in advance (OD-P3-107 items (1) and (10); OD-P3-115):**
   - **PV5:** protocol version 5 (a protocol amendment), with OD-P3-116 to OD-P3-123;
   - **S32-a:** this contract and its STEP plan, with OD-P3-114 and OD-P3-115;
   - **S32-p:** the proof of the first full suite (Pha 7), reviewed in its own fresh session before the run: the "safety
     review" of OD-P3-3 (Owner, 02:54 +07);
   - **S32-b:** the STEP 3.2 outputs, at Pha 8.

   PV5 and S32-a are reviewed in one fresh session (OD-P3-115); each keeps its own findings, IDs (`PV5-n`, `S32a-n`),
   rounds and limits. S32-p (`S32p-n` `[PROPOSED]`) and S32-b (`S32b-n` `[PROPOSED]`) are reviewed each in its own
   fresh session.
2. **S32-b scope:** the data boundary, the copies (name lists, the path-list command, the tests marked at the
   name-list view), the tools of §F.2 with their self-test, the results table and the proofs of §E with their
   acceptance lines; runner isolation and storage controls; P-2; the S2, S4, binary and UD-63 code and tests; the
   column guard; the fold-train-only fitting spy; the §8 weights and sampling; WOE leakage; the F1 procedure; A1 and
   the fitted-step record; the library checks and the S8 study records; the absence of early-stopping scores; the L4
   impact evaluation (§A item 9).
3. **Records:** see §R.1. Reports are written outside the repository first; the official versions enter `plans/reports/`
   after the Owner accepts them.

## Q. Stop conditions

Stop and report to the Owner on: any read of `data/`, `artifacts/`, a sealed path or a file of the never-read list, or
an attempt; a read of an existing file under `src/` or `tests/` that did not go through the structure view of §F.2, a
tool error that showed content, or a read of a test marked at the name-list view or of the outputs kept by the `rtk`
hook; a console output of a test shown; an output or record named in §F.2 shown or written without the inner mask, or
a raw copy of it kept; a line `Σ` in the Pha 0 `wc -l` check, or any other sign that the `rtk` hook is on; a copy
whose name list shows a path outside the path list; a test or run without its accepted proof; a `src` imported from
outside the copy's tree; a protocol SHA-256 mismatch or a difference between `main` and the branch (M1); a library
behaviour that differs from the registered one; a failing test whose cause is not a code defect of this STEP; a needed
decision missing; a MATERIAL or rule-4 review finding, and at once a finding under OD-P3-107 item (3); any need to
edit closed code, `src/scoring/` or `src/pipeline/`, to add a dependency, or to use a git command outside §F; a
duration beyond five days from AG-0 (reported at the day's decision sheet with its cause and options).

## R. Commits

- Work on the branch `step-3-2-models` (OD32-5), created by the Owner from the base commit.
- One commit per Pha with code or tests: the implementer proposes the exact file list, the diff and the message; the
  Owner runs the hygiene test, stages exact paths, checks the staged set and commits (OD-P3-48, OD-P3-53, OD-P3-59).
- The tests of a Pha run in the copy of that Pha's commit (§E); a failure is fixed in a new commit and tested again.
- The branch carries only code, tests, evidence 18 and `docs/18`; the journal, this contract (status lines and
  `OD32-n` rows) and the PHASE 3 plan change only on `main`.
- The branch is merged into `main` by the Owner only after AG-3; pushes by the Owner.
- Commit subjects carry no phase labels.

### R.1 When each record is written and committed (S32a-9)

| Record | Drafted by, where | Takes effect | Committed by the Owner, where, when |
|---|---|---|---|
| AG-0 decisions (`OD32-1` to `OD32-n`), this contract and plan, the DS-1 record | implementer, drafts | the Owner's AG-0 message | on `main`, one commit, before Pha 0 |
| Day's decision sheet: Pha gates, proof acceptances, the Owner's checks (seal, copy root, name list) | implementer, `step32-execution/`, before the Owner decides | the Owner's timed message deciding the sheet; a proof acceptance only for the proof SHA-256 it names | as `OD32-n` rows of §V, on `main`, in one commit at the next AG gate (AG-1 for Pha 0 to 6; AG-2 for Pha 7; AG-3 for Pha 8; AG-4 for Pha 9), as a trail |
| OD-P3-108 entries (downgrades, mark removals, decisions not to mark again, continuation decisions, NON-MATERIAL records, re-check orders) | implementer drafts | only when committed (OD-P3-108) | in the journal on `main`, before the step they affect |
| Amendments of this contract | implementer drafts the `OD32-n` row | only when committed (OD-P3-123 item (3)) | on `main`, on its own, before the step it affects |
| Review reports (S32-p, S32-b) | reviewer, outside the repository | when the Owner accepts them | `plans/reports/`, with the AG gate that follows |
| Evidence 18 and `docs/18` | implementer, on the branch | AG-2 | on the branch, Pha 7; reach `main` with the merge |
| Closure record (journal entry, status lines, the copies listed for deletion) | implementer drafts | AG-4 | on `main`, after M13 |

## S. Decision record

- **`OD32-n` rows here:** the AG decisions, the decisions of §0 taken at AG-0, the proof acceptances, the Owner-attested
  checks, and the amendments under OD-P3-123.
- **`OD-P3-n` rows in the PHASE 3 plan:** OD-P3-123 (amendment procedure of this contract), before AG-0; after this
  STEP and from its evidence: the S8 tolerance (UD-17), before the STEP 3.3 contract; the mapping of Optuna's
  failed-trial handling (UD-50), by a protocol amendment before any Optuna run; the library behaviours of UD-60 and the
  importance APIs of UD-58 as found.
- **DECs:** no new DEC.

## T. Effort

4.95 days from AG-0, inside the 4 to 5 days the Owner accepts (DS-1 j1), and accepted as such by the Owner (2026-10-25
19:13 +07, S32a-17 (c)): Pha 0 0.3; Pha 1 0.75; Pha 2 0.5; Pha 3 0.5; Pha 4 0.8; Pha 5 0.5; Pha 6 0.25; Pha 7 0.55
(the proof, the S32-p review, the run, the L4 impact evaluation); Pha 8 0.5; Pha 9 0.3 (the merged tree, the closure).
Against r2 (4.9): Pha 7 +0.05 for L4 (option A). Slack 0.05 day; a re-check round of S32-p or S32-b is not counted,
nor the tools of §F.2, written and self-tested before the re-check, and their approval at AG-0 (U-8). The Owner's
answers to the questions of §F.2 item 6 take about 0.25 day of the Owner's time over Pha 1 to 7 [I], outside the 4.95
days (Owner, 21:54 +07, S32a-24); the estimate assumes that Q-1 is answered once per test file and Q-2 once per
fixture, in one batch per Pha; the number of test files and fixtures is not known before the name-list view, so it is
`[UNVERIFIED]` and revised at Pha 0 from the name list (S32a-29 (h)). A duration beyond five days is reported with its
cause and options; nothing is cut to meet a date. Schedule target, not binding: STEP 3.2 by 2 November (brainstorm
§4.3); it moves by the time the stop lasts.

## U. Blockers before AG-0

| # | Blocker | Proposal |
|---|---|---|
| U-0 | the stop of S32a-1, S32a-13, S32a-16, S32a-18, S32a-22 and S32a-28 (OD-P3-107 items (2) and (3)) | lifted only when the reviewer reports S32a-1, S32a-13, S32a-18 and S32a-28 resolved at a re-check, the Owner closes them and the Owner's continuation decision is recorded (OD-P3-107 items (2) and (6)) |
| U-1 | protocol version 5 approved, committed, T5-checked and registered (§B item 2), with OD-P3-114 to OD-P3-127 committed | after the re-check of PV5 |
| U-2 | the `[CHƯA CHỐT]` items of §0 and §E | `DAYS_EMPLOYED_EQ_365243`; `numpy.quantile` method `linear`; branch `step-3-2-models`; copy root `credit09-test-copies/` in the home folder; `step32-execution/` for the run records; evidence number 18 with the names of §F |
| U-3 | tests that cannot run in the copy: those that need `data/` (for example the PHASE 2 tests with the autouse sealed fixture of D-70) and those whose proof needs a forbidden read (for example a test that reads the decision record, evidence 09 or the bodies of `src/loading.py`) `[UNVERIFIED which ones]` | each is identified by the Pha 7 proof, listed by file or function (by file when its name holds a numeric character, §E), in the form of the results table, with the kind of need (never a value), together with the tests the Owner marks at the name-list view (raw-data checks, imitations of `src/loading.py`), which are never read; recorded "not run in the copy" and never counted as PASS; M9 and M13 are PASS when every other test passes; the listed tests keep their earlier STEP evidence |
| U-4 | `OD32-` unused | checked at Pha 0 in the PHASE 3 plan, the protocol, the STEP 3.1 contract and plan and the journal |
| U-5 | the standing read list of §F.1 and the grants G-1 to G-3 of §F.2 | decided at AG-0, item by item; the tools of §F.2 approved with their self-test (U-8) |
| U-6 | L4 (STEP 2.5): the receiving STEP | decided: option A, STEP 3.2 (Owner, 2026-10-25 04:24 +07); §A item 9; recorded as OD32-8 at AG-0 |
| U-7 | the backup allow-list | the copy root and `step32-execution/` added or excluded by the Owner, since the drafts will name the copy root |
| U-8 | the tools of §F.2: `structure_view_r7.py`, `test_results_table_r7.py` and the inner mask `mask_numeric_r7.py`, with `selftest_r7.py` and its synthetic files, in `step32-contract-r7/tools-rev3/` | written before the re-check and self-tested only on the synthetic files there (the journal entry of commit `2af759d6a8c01b5fd92e0f5c12d15ea271b3c01c`, item 14); never run on a file of the repository, of `src/` or `tests/`, or of a copy before AG-0; the Owner reruns the self-test in the Owner's own terminal at AG-0 (`cd ~/CREDIT09-local-drafts/step32-contract-r7/tools-rev3 && /Users/tranhien/venvs/credit09-py312/bin/python -I -B selftest_r7.py`) and approves the tools with its result |
| U-9 | the `rtk` hook and the outputs it keeps (§G) | the hook turned off by the Owner for the STEP 3.2 sessions before Pha 0 and checked at Pha 0 (§E); its outputs never read and never backed up by the implementer or a reviewer; deleted by the Owner when the STEP closes |

## V. `OD32-n` rows (recorded at AG-0, 2026-10-26)

| ID | Decision |
|---|---|
| OD32-1 | AG-0 granted (Owner, 2026-10-26 17:10 +07) on candidate r7, revision 3 (`execution-contract-candidate-r7-rev3.md`, SHA-256 `715805b3eba892d781cce9fe8c387ee3b0b8bd016025d4db3c122bb219496cbe`; with the third-entry commit filled, `951d2ce045884ba300383f8263495c5e6ef6af7a13ed6d6c710b95525f3d486d`) and plan revision 3 (`1bd3ee99063bd3653508c12b636db49d9b604c52dea24df75da9e068e66396a0`), after the shared review and its re-checks (S32-a reports in `plans/reports/step-3-2-shared-review/`: `s32a-initial-review-report.md`, `s32a-recheck-1-report.md`, `s32a-recheck-2-report.md`, `s32a-recheck-outside-limit-report.md`, `s32a-recheck-outside-limit-2-report.md`, `s32a-recheck-outside-limit-3-report.md`, `s32a-recheck-outside-limit-4-report.md`); the items labelled `[PROPOSED]` approved with it (decision C-2) |
| OD32-2 | the standing read list of §F.1 (L-1 to L-7, as scoped) and the grants G-1 (from Pha 4, module-level statements only, absolute row counts never output) and G-2 of §F.2, granted at AG-0; G-3 at the Pha 7 proof line; the tools of `step32-contract-r7/tools-rev3/` approved with the Owner's own rerun of their self-test on 2026-10-26 at 17:05 +07: `shasum -c` of the 14 files OK; `structure_view_r7.py` (`f5a0bb64a9b8ad0e3cfe686d59c04903ea079d2d61edd6e9208f904e45debadb`) and `test_results_table_r7.py` (`9a7b7361bbcea2577b46846d920f5b0b4bedd21eaa1735a936dedc3928aa6eeb`) identical in `tools/`, `tools-rev2/` and `tools-rev3/`; the self-test output SHA-256 `91d49906739693646c1b0624193893a5efccbbad9a21ff0d430e6c3b3db1f836`, equal to the recorded result (PASS); the folder still holds 14 entries |
| OD32-3 | prediction passing P-2 for every job (Owner, 2026-10-25 02:54 +07) |
| OD32-4 | the S2 indicator name `DAYS_EMPLOYED_EQ_365243` and the S4 quantile method `numpy.quantile(..., method="linear")` on the non-missing values of F (AG-0 decision C-3 (a) and (b)); the S4 precedence of case 3 (Owner, 2026-10-25 02:54 +07) |
| OD32-5 | the branch `step-3-2-models`; the copy root `/Users/tranhien/credit09-test-copies/`; the run records in `/Users/tranhien/CREDIT09-local-drafts/step32-execution/`; evidence `docs/18-phase-3-model-code.md` and `docs/evidence/18-phase-3-model-code/` (AG-0 decision C-3 (c) to (f)); the DS-1 record at `docs/evidence/18-phase-3-model-code/records/ds1-decision-sheet-draft-04.md` (decision C-4) |
| OD32-6 | U-3: the treatment of tests that need `data/` or a forbidden read in the copy, as U-3 states (AG-0 decision U-3 (a)) |
| OD32-7 | the neutrality checks of the UD-63 cases at Pha 1 under M2, not at Pha 5 (Owner, 02:54 +07) |
| OD32-8 | L4: option A, STEP 3.2 receives L4 (Owner, 2026-10-25 04:24 +07) |
| OD32-9 | the pytest command of §E with its JUnit report, removed before each run, and the exit code taken right after it; the outcomes shown only as the results table of §F.2, for exit code 0 or 1 (Owner, 04:24, 19:13, 20:30, 21:54 and 23:31 +07, for the rule) |
| OD32-10 | the tests marked by the Owner at the name-list view, by file name (U-3); filled at Pha 0 |
| OD32-11 | the fixed question list of §F.2 item 6 and the R-C forms of §A items 4 and 5, approved at AG-0 (decision C-2) |
| OD32-12 | the operating rule for S32a-30 (Owner, 2026-10-26 15:58 +07): if a tool ends with an exit status other than 0 and 2, or writes to standard error anything other than its fixed line, the implementer stops, copies nothing of that output into any record and reports only the exit status; the remedy follows under OD-P3-123 after AG-0 |
| OD32-13 | backup (U-7, AG-0 decision (a)): the copy root is not backed up; `step32-execution/` is backed up like the other drafts, after the path scan; the backup allow-list holds the copy root and `~/.claude/settings.json`, `~/.claude/settings.json.before-step32` and `~/.claude/CLAUDE.md` as names only (Owner, 17:10 +07, item A). The `rtk` hook (U-9, AG-0 decision (b)): the Owner removes the hook entry `rtk hook claude` from `~/.claude/settings.json` in the Owner's own terminal, after a copy of the settings, checks that the JSON is valid and that the other hooks remain, after command set 5 and before Pha 0; checked at Pha 0 (§E) |
| OD32-14 | Amendment under OD-P3-123, from the commit that records this row; not retroactive. Parts amended: §0, the row "Reads and outputs of existing files under `src/` and `tests/`"; §E, the item "Never read in a copy", its last sentence; §F, the row "Must not read or open", the part "any existing file under `src/` or `tests/`, in the repository or in a copy, except through the structure view of §F.2"; §F.2, the first sentence of "Output protection"; §G, the sentence that begins "What a file under `src/` or `tests/` holds is not shown by its name"; §Q, the stop condition "a read of an existing file under `src/` or `tests/` that did not go through the structure view of §F.2". New text, added to each of these parts: "This does not apply to a file that the implementer created on the branch `step-3-2-models` under §A item 1 or the row 'Create (on the STEP 3.2 branch)' of §F, read in the repository working tree after the commit of its Pha, when its SHA-256 equals the value recorded for that commit and `git diff --quiet HEAD --` on it ends with exit 0: the implementer may read such a file in full, and its text may be shown in commit proposals and records. In a copy it is read only through the structure view, like every other file under `src/` and `tests/`." Reason: the code of a Pha builds on the code of the Pha before it (the WOE branch of Pha 2 uses the normaliser and the shared steps of `src/models/pipeline_common.py`), and the structure view of §F.2 does not show the names or the signatures of functions and classes; these files hold only code and synthetic tests that the implementer wrote in this STEP, each shown in full to the Owner before its commit, and the SHA-256 recorded at the commit pins the text that the Owner saw. Unchanged: every file present at the base commit `4cec8b2328ffb1474647f0cee0cfd9ba8626ae17`, every copy, the tests marked under U-3, the never-read list, the output of every test run (§F.2 items 2 to 4), the tools of §F.2 and every other clause. Owner decision: item B-P2-1 (a) of the day's decision sheet of 2026-10-26 (draft 11) |
| OD32-15 | Amendment under OD-P3-123, from the commit that records this row; not retroactive. Part amended: §H item 1, the list of the review subjects named in advance (OD-P3-107 items (1) and (10)). New text, added to that list: "**PV6:** protocol version 6 (OD-P3-129, a protocol amendment) with OD-P3-128 and OD-P3-130; the contract amendment OD32-16 (the merge of `main` into the branch); and whether OD32-14 conforms to OD-P3-123 item (4). PV6 is reviewed in its own fresh session, with its own findings (`PV6-n`), rounds and limits under OD-P3-107." Reason: OD-P3-107 item (10) requires each review subject of a STEP to be named in advance in the STEP's contract; the STEP 3.2 synthetic tests found that the LightGBM source of n_run registered in protocol §9.3 does not give the rounds run under the pinned LightGBM 4.7.0, and the Owner decided a protocol version 6 and its review before any commit. Unchanged: every other clause, the subjects PV5, S32-a, S32-p and S32-b and their limits. Owner decision: N-PV6-1 (a) of the day's decision sheet of 2026-10-27 (draft 03), the Owner's message of 2026-10-27 (00:44 +07) |
| OD32-16 | Amendment under OD-P3-123, from the commit that records this row; not retroactive. Parts amended: §F, the row "Staging, commits, branch, merge, push", its part "the merge after AG-3"; §R, the item "The branch is merged into `main` by the Owner only after AG-3; pushes by the Owner."; §R, the item "The branch carries only code, tests, evidence 18 and `docs/18`; the journal, this contract (status lines and `OD32-n` rows) and the PHASE 3 plan change only on `main`." New text, added to each of these parts: "After an amendment of the protocol, of the PHASE 3 plan rows that record it or of this contract, or a PHASE 3 plan row, is committed on `main`, the Owner may merge `main` into `step-3-2-models`, so that M1 compares the same protocol and PHASE 3 plan on `main` and on the branch head. Such a merge brings to the branch only commits of `main`, and the files it brings are changed on `main`, not on the branch. It changes no file under `src/` or `tests/`: the Owner runs `git merge --no-ff --no-commit main` on the branch `step-3-2-models`; before the merge is committed, it must have ended without a conflict, `git -C /Users/tranhien/CREDIT09-SCORING09-PROJECT09 rev-parse MERGE_HEAD` must print the `main` commit named in the day's decision sheet, and `git -C /Users/tranhien/CREDIT09-SCORING09-PROJECT09 diff --cached --quiet HEAD -- src tests` must end with exit 0; on a conflict, on another `MERGE_HEAD`, or on exit 1 or any other exit of that check, `git merge --abort` is run, nothing is committed, and the implementer and the day's decision sheet are told. After the merge is committed, `git -C /Users/tranhien/CREDIT09-SCORING09-PROJECT09 diff --quiet HEAD^1 HEAD -- src tests` must end with exit 0, otherwise the work stops for the Owner, and M1 is run at the merge commit before any further work. Each of these commands, its exit status and its output are recorded in the day's decision sheet. The merge commit becomes the branch head, and the next copy is made under §E from the merge commit or a later commit. 'The merge commit' of §0, §A item 8, §E and M13 still means the merge of the branch into `main` after AG-3, and that merge stays after AG-3." Reason: protocol version 6 (OD-P3-129) and the rows that record it are committed on `main` during Pha 3, while M1, evaluated at the start of every Pha, requires the protocol file and §17 to be the same on `main` and on the branch head; without the merge, M1 would be BLOCKED for the rest of the STEP. Unchanged: every control of §E, §F and §F.2, the copies, the proofs and their acceptance, the never-read list, M1 to M13, the merge of the branch into `main` only after AG-3, the push by the Owner, and every other clause. Owner decision: the Owner's message of 2026-10-27 (00:23 +07) on the day's decision sheet of 2026-10-27 (draft 02), item B-P3-1 (a), and item (3) of the Owner's message of 2026-10-27 (01:00 +07), the merge with `git merge --no-ff --no-commit main`, and PV6-5 (a) and PV6-6 (a) of the Owner's message of 2026-10-27 (02:43 +07) (day's decision sheet of 2026-10-27, draft 09), with the approval of this text after its review |
| OD32-17 | Amendment under OD-P3-123, from the commit that records this row, which follows the commit of the version-register row of protocol version 6 (`execution-plan-phase-3.md` §17) and comes before the merge under OD32-16; not retroactive. Parts amended: the document control, the row "Protocol in force"; the document control, the row "Decision rows applied"; §0, the row "S2, S3, S4 and the three UD-63 cases", its status, the part "in force only with protocol version 5 (§B item 2)"; §A item 3, the part "protocol v5" of "**Tests on synthetic data only** (STEP 3.2 card; protocol v5)"; §F, the row "Git commands", the part "(T5 of protocol v5; M1)". New text, added to the row "Protocol in force": "From the version-register row of protocol version 6 (OD-P3-129, OD-P3-130), the protocol in force is version 6: commit, SHA-256 and register row as recorded in §17. The section numbers in this contract are unchanged: version 6 keeps the section numbers of version 5." New text, added to the row "Decision rows applied": "OD-P3-128 to OD-P3-130 (the UD-63 neutrality result of STEP 3.2; protocol version 6 and its approval)." New text, added to the status of the §0 row: "From the version-register row of protocol version 6 (OD-P3-129, OD-P3-130), these decisions stay in force with protocol version 6, since version 6 does not change §6." New text, added to §A item 3 and to the row "Git commands" of §F: "From the version-register row of protocol version 6 (OD-P3-129, OD-P3-130), 'protocol v5' here is read as protocol version 6, with the same section numbers." Reason: protocol version 6 replaces version 5 once it is approved (OD-P3-130), committed and registered (§17); the parts named above pin version 5 or do not list the rows of version 6, so without this amendment the contract would name a protocol no longer in force while M1 compares the protocol with the version 6 register row and the Pha 3 code is changed to version 6 §9.3. Unchanged: §B item 2 (version 5 as the precondition of AG-0), AG-0 and its record, M1 to M13, every control of §E, §F and §F.2, the text of every test, every gate and its result (the LightGBM rows of run 3 of proof P3-R stay recorded as failed and BLOCKED), and every other clause. The LightGBM K2 and K4 are computed from the source of n_run of protocol version 6 §9.3 for the results produced after its version-register row. Owner decision: item (4) of the Owner's message of 2026-10-27 (01:00 +07), with O-1 (a) of the Owner's message of 2026-10-27 (01:27 +07), on the day's decision sheet of 2026-10-27 (draft 06), and PV6-7 (a) and PV6-8 (a) of the Owner's message of 2026-10-27 (02:43 +07) (draft 09 of that sheet), with the approval of this text after the review PV6 and its re-check |
