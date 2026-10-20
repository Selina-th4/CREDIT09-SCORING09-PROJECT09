# PHASE 3 Execution Plan — Model training and tuning

**Status:** `[PHASE 3 PLAN — EFFECTIVE UPON OWNER APPROVAL AT AG-2]`. Proposed on 2026-10-18 under AG-1, granted that day for
the Pha 1 planning process. It is written into the repository only after the Owner approves the Pha 1 implementation
plan, becomes the canonical PHASE 3 plan only when the Owner approves it at AG-2 of STEP 3.0, and is committed only
after AG-2 and the Owner's approval of that commit; the AG-2 grant is recorded in the status of `execution-plan-step-3-0.md`, not here. When it was proposed, only STEP 3.0 had started
(Pha 0 complete); no model had been trained, no Optuna study had run and the Holdout had not been opened.
**Baseline (STEP 3.0 Pha 0, 2026-10-18):** `HEAD = origin/main = 47432d6` · tag `phase2-closed` → `47432d6` · DEC 60 · DEC-049+ 12 · `[CHƯA CHỐT]` 7
**Decision record:** §16, opened with `OD-P3-1` … `OD-P3-72`, which restate decisions the Owner has taken; their wording
takes effect with this plan at AG-2; later rows are added under the STEP contracts' rules; no new DEC.

---

## Document control

| Item | Value |
|---|---|
| Language | English — project convention from STEP 1.6 onward |
| Hierarchy | PHASE → STEP → Pha (DEC-002) |
| Role | Canonical execution plan of PHASE 3. Each STEP adds `execution-contract-step-3-N.md` and `execution-plan-step-3-N.md`; the registered protocol is `protocol-phase-3.md` |
| Roadmap | 12 PHASEs, PHASE 0 to PHASE 11. The folder name `260925-roadmap-phase-0-10/` is an existing path and does not define the scope |
| Inputs | PHASE 2 closure (tag `phase2-closed`); DEC-001 … DEC-060; the PHASE 2 handoff obligations as recorded in the decisions of §16 (the handoff document itself is not read at STEP 3.0) |
| Labels | `[LOCKED]` from a DEC · `[OWNER-DECIDED]` an `OD-P3-n` row, except a part the row marks as proposed, blocked or unverified · `[PROPOSED]` · `[PENDING OWNER]` · `[AWAITING EVIDENCE]` · `[UNVERIFIED]`; every open item carries a `UD-nn` code (§15) |
| Gate names | `AG-n` are local to each STEP's contract |
| Directives | A1, A5–A7, D1, D3, D4, D7, D9, D14, D15 are items of the Owner's PHASE 3 re-planning directive (its date is not recorded in the drafts, which cite the items by code only; the Owner's directive message is dated 2026-10-17 01:10 +07 in the session transcript); §2, §3 and §16 summarise them from the Owner's text |
| Provenance | Written from the STEP 3.0 analysis drafts, revision 19, kept outside the repository (SHA-256 in `execution-plan-step-3-0.md` §8). The drafts carry no authority; this plan, the STEP contracts and the registered protocol do |

---

## 1. Objective

On Development five-fold CV only (pinned folds, seed 42): untuned baselines, tuned models, imbalance variants, the
EXT_SOURCE ablation and the DEC-027 table ablation for five model families — LR + WOE scorecard, LR, Random Forest,
XGBoost, LightGBM; OOF outputs and fold records kept; all five frozen as PHASE 4 candidates; the PHASE 4 protocol
drafted so that the final model, evaluation protocol, calibrator, artifact hashes and pre-registered criteria are locked
in writing before the single Holdout opening.

## 2. Constraints

**[LOCKED]**

- No final-model choice in PHASE 3 (DEC-023); all five models stay PHASE 4 candidates (directive D7).
- The Holdout is opened exactly once, in PHASE 4 (DEC-028, DEC-056). Every tuning, leakage investigation, ablation,
  configuration choice and model comparison of PHASE 3 uses Development CV only (directive A7).
- Preprocessing is fitted inside each fold-train (DEC-029); resampling only on training folds (directive A5).
- No calibrator is attached in PHASE 3 (DEC-031).
- Seed 42 (DEC-045); five models on the same split and seed (DEC-020); the ablation configurations on the same model,
  split and seed (DEC-027).
- DEC-026 comparison rule as interpreted in OD-P3-1; no p-value or significance claim.
- DEC-027 configurations A, B, C, D on all five models; D tuned per DEC-044; A, B, C reuse D's parameters.
- The DEC-060 leakage threshold is an investigation trigger on the Development five-fold protocol, not evidence of leakage
  and not a PASS/FAIL gate.
- No new model, CatBoost, ensemble or dependency (the Owner's PHASE 3 planning texts; for dependencies, directive D15); `src/scoring/` stays pure with no I/O.
- None of the 58 SEMANTICALLY UNRESOLVED components is read as resolved.
- No absolute Development row count is published where it could reveal the Holdout size (directive D9).

**[OWNER-DECIDED]:** the decision record of §16, except a part a row itself marks as proposed, blocked or unverified.

## 3. Common rules for every STEP

1. **Progression.** No STEP starts without its own execution contract approved by the Owner; closing a STEP never
   authorises the next one; a plan approval authorises no commit, push or tag. STEP 3.5 and 3.6 may share one contract,
   one run and one review if run IDs, configurations, artifacts, report sections and findings stay separate and the
   review stays independent and traceable (shared run and review: directive D1).
2. **Pha breakdown.** Every STEP plan splits the STEP into Pha with a gate before each Pha.
3. **Pha–commit rules [OWNER] (OD-P3-29):**
   1. Completing a Pha does not by itself allow moving to the next Pha.
   2. A Pha that only produces reports or evidence in the scratchpad needs no commit by default.
   3. A commit is proposed only when official repository files changed.
   4. Before each commit the Owner is shown the exact file list, the diff of those files (or the full text of a new
      file) and the commit message.
   5. A commit happens only after the Owner approves that commit specifically.
   6. The journal and review reports enter a commit only after the Owner accepts their content.
   7. No default number of commits; exact paths staged, never `git add .` or `git add -A`; no push, no tag.

   Rule 4 read "the staged content" until 2026-10-18; it was reworded to match OD-P3-48, under which the Owner stages
   only after approving. In STEP 3.0 the implementer prepares the exact file list, the diff and the message, and the
   Owner runs the hygiene test, stages exactly those files and commits outside the implementer's session (OD-P3-48,
   OD-P3-53).
4. **Review (directive A1).** One independent review per STEP, in a fresh session. A review is not repeated for Low or
   Medium findings that do not affect correctness; a finding that can affect leakage, a false PASS, a metric,
   reproducibility or data protection is resolved before work continues, whatever its severity. Each contract fixes in
   advance the order of implementation, tests, review, recording and commit.
5. **Tests.** A test runs only after its written safety proof (OD-P3-3); from STEP 3.2 on, the full suite and the hygiene
   test run in the isolated copy without `data/` and `.venv`; the three repository tests only with a completed proof.
6. **Closure order.** Where a validator needs a clean tracked tree, a STEP closes in the order documents commit →
   verification run → record-only commit, each commit approved separately.
7. **Protocol integrity.** Every STEP preflight recomputes the SHA-256 of the protocol version in force and is BLOCKED on a
   mismatch with the version register (§17).
8. **Publication.** Only aggregate figures that cannot reveal the Holdout size are published (directive D9).
9. **Dependencies.** No new library by default; a real need is proposed separately with its reason, version conflicts and
   cost (directive D15).
10. The Owner pushes; tags come only from the Owner at PHASE closure.

## 4. Output paths

| Output | Path | Status |
|---|---|---|
| PHASE 3 plan | `plans/260925-roadmap-phase-0-10/execution-plan-phase-3.md` (this file) | [PROPOSED]; in force from AG-2 |
| STEP contracts and plans | `plans/260925-roadmap-phase-0-10/execution-contract-step-3-N.md`, `execution-plan-step-3-N.md` | [LOCKED] pattern |
| Registered protocol | `plans/260925-roadmap-phase-0-10/protocol-phase-3.md`, versioned (§17) | to be written at STEP 3.0 Pha 3 |
| Run artifacts | `artifacts/phase3/<step>/<run_id>/`, untracked; manifest and SHA-256 in the STEP evidence (P6) | [OWNER-DECIDED] |
| OOF predictions | Parquet: fold, row position in the `splits.json` Development order, label, `output_kind`, raw margin when the model has one (none invented for RF), probability (P5) | [OWNER-DECIDED] |
| Per-fold records | fitted preprocessing and model, coefficients, bin edges and WOE tables, weights or sampling records, best iterations | [OWNER-DECIDED] |
| Run manifest | SHA-256 of every artifact tied to the code commit, configuration hash, seed values (42 for every seeded component; 43 only in S8 check 5), library versions, the pinned Development inputs | [OWNER-DECIDED] |
| STEP evidence | `docs/NN-<name>.md` and `docs/evidence/NN-<name>/` per STEP (STEP 3.1: number 17) | [PROPOSED] per STEP contract |
| Model code | `src/models/`, split per DEC-014 (pipelines per branch, CV runner, tuning, ablation, statistical reports, artifact writer) | principle [OWNER-DECIDED]; file list [PROPOSED] (UD-23) |

---

## 5. STEP map

### STEP 3.0 — Protocol, governance and runner specification (documents only)

| Item | Content |
|---|---|
| Objective | Fix how PHASE 3 runs and is judged before any result exists |
| Inputs | the STEP 3.0 analysis drafts approved at AG-0 (read-only input, no authority); the read-only allowlist of the STEP 3.0 contract §F |
| Outputs | this plan; `execution-contract-step-3-0.md`; `execution-plan-step-3-0.md`; `protocol-phase-3.md` version 1; the methodology note (scratchpad); one review report; the closure record |
| Gates | AG-0 to AG-5 of the STEP 3.0 contract; checks T1 to T9 |
| Non-goals | code; any data read; any fit; new DEC; edits to DECs or decision history |
| Owner gate | AG-5 closes STEP 3.0; commits approved separately |

Detail: [`execution-contract-step-3-0.md`](execution-contract-step-3-0.md),
[`execution-plan-step-3-0.md`](execution-plan-step-3-0.md).

### STEP 3.1 — Intake and evidence

| Item | Content |
|---|---|
| Objective | Confirm the inputs are exactly the handed-off ones; gather the evidence the open slots need |
| Inputs | handed-off pins, frozen contract, Development part of `splits.json`, `data/processed/feature_table.parquet` (Development), evidence 13 and 16 |
| Outputs | evidence 17 and `docs/17`: pins, input contract, folds, eight-obligation map, 58-item triage, CF-365243 evidence and options, CF-H-6.r4 inventory, category-frequency evidence, F-01 four-level record, publication rule; the read-only EXT_SOURCE lineage verification: the drop list is exactly the three raw columns and no eligible predictor derives from them, or a stop with the evidence and options (OD-P3-64) |
| Files | `scripts/phase3_intake.py`, `tests/test_phase3_intake.py`, evidence 17, `docs/17`, contract, plan, journal (append) |
| Gates | I1 to I12; a test runs only after its written safety proof (§11) |
| Non-goals | the runner; any `src/` write; the full suite; choosing the CF-365243 handling or `c_min`; an F-01 recount; staged blocks; the Holdout |
| Note | the STEP 3.1 contract draft predates OD-P3-30 … OD-P3-72 and is re-aligned with them before its AG-0 |

### STEP 3.2 — Model code and PHASE 3 runner (no real fit)

| Item | Content |
|---|---|
| Objective | Show every model can be fitted with no fold-external information and the suite can run without touching sealed paths |
| Inputs | protocol version in force; runner requirements (§11); STEP 3.1 evidence; DQ11; slots S2, S3, S4 filled; the S8 check-5 seed 43 = 42 + 1 |
| Outputs | `src/models/` and the isolated runner; synthetic tests (fold-train-only fitting spy, WOE leakage, CW weights from fold-train counts, sampling after the inner split, inner-split early stopping, determinism, guard against ineligible, key, label and gender columns, runner isolation); the DQ11 normaliser, token-collision checks and encoder configuration E-1 with tests D-T1 to D-T12; F1 inner fit and refit with tests F1-T1 to F1-T11; WOE tests W-T1 to W-T12; `sample_weight` and RF `max_samples` checks; library checks on synthetic data for the behaviour OD-P3-65 and OD-P3-71 rely on, UNVERIFIED until they pass: the Optuna log and integer suggestions (bounds and rounding), a float `min_samples_leaf` with `bootstrap=True` and a float `max_samples`, LightGBM `min_child_samples` under bagging with `subsample_freq=1`, `KBinsDiscretizer` with repeated quantiles, and the importance APIs with their aggregation to the original predictor; logging and storage controls of the timing mode; the S8 synthetic study (checks 1 to 6); first full suite run in the isolated copy |
| Gates | all tests pass; runner safety review complete; isolation tests pass; a library behaviour that differs from OD-P3-65 or OD-P3-71 → BLOCKED and presented to the Owner, the specification never changed by the implementer |
| Non-goals | real-data fits; edits to `src/scoring/` purity, the STEP 2.9 script or closed code; new dependencies; the Holdout |

### STEP 3.3 — Baseline, pilot, measured times

| Item | Content |
|---|---|
| Objective | Measure fit times and resources; produce the untuned baseline |
| Inputs | STEP 3.2 closed; S8 tolerance decided; protocol version in force |
| Outputs | in this order: (1) the timing run, option B (OD-P3-22): 55 fold-jobs (25 U jobs, 25 pilot jobs, 5 U re-run jobs on fold 0; 77 estimator fit calls expected, not measured) in two stages — stage 1, the 15 fold-jobs on fold 0, then a mandatory stop and Owner review (gate G-a); stage 2, the 40 others, only on the Owner's explicit permission; early stopping on the inner split as an internal stopping signal never recorded, used or reported; no prediction file and no temporary prediction file within the paths the runner creates or controls; no model object persisted; no outer-fold metric (OD-P3-40); (2) budget proposal from time and resources only; (3) S1 filled by the Owner, protocol amendment committed; (4) after the Owner's explicit scoring approval (OD-P3-46), the U scoring run (25 fold-jobs) persists U-job predictions; a hash that differs from the timing-run hash is BLOCKED before scoring (OD-P3-41); then the scorer scores U and runs the DEC-060 check |
| Gates | runs complete on pinned folds; re-run predictions equal under S8; the DEC-060 check run from its registered source (OD-P3-54) and investigated if triggered — a trigger not hit does not exclude leakage |
| BLOCKED | a re-run differs (B7); a U scoring-run hash differs from the timing-run hash; a trigger hit without investigation; scoring requested before S1 is filled; N_max reached without a confirmed stop or an inconsistent stop record; stage 2 started without the Owner's permission |
| Non-goals | Optuna; imbalance or ablation runs; any outer-fold metric before S1; any performance figure in the budget; the Holdout |
| Owner gates | stage-1 gate G-a; budget lock (slot S1, `OD-P3-n`, protocol amendment) before STEP 3.4; scoring gate (a committed `OD-P3-n` row with an explicit approval status) before the U scoring run |

### STEP 3.4 — Tuning

| Item | Content |
|---|---|
| Objective | Measure what tuning buys within the locked budget |
| Inputs | slot S1 filled; booster learning rate 0.05 (S5); registered search spaces |
| Outputs | sequential Optuna studies on configuration D (OD-P3-38), no pruner, every trial logged with its status (complete, incomplete-timeout, incomplete-error); T = the best trial among those with all five fold-jobs complete; tuned main run T = D; T predictions compared with the best trial's OOF |
| Gates | within the locked budget; T reproduces the best trial's predictions |
| BLOCKED | a prediction difference; no complete five-fold trial within the window — an incomplete trial is never T; a study ended by its window is labelled "budget-limited"; the window is never extended by the implementer |
| Non-goals | per-configuration tuning (directive D4); pruning; raising the budget; the Holdout |

### STEP 3.5 — Imbalance variants

| Item | Content |
|---|---|
| Objective | Measure whether weighting or resampling changes discrimination (directive A5) |
| Inputs | T parameters reused without retuning (DQ3, directive D4); TB1 (S6) |
| Outputs | CW 1:4 for five models; OS 1:4 and US 1:4 for XGBoost and LightGBM; per-fold weights and sampling records; one OS and one US fold re-run, both on LightGBM (OD-P3-47; a STEP 3.5 design choice, not a conclusion about the five model families; the fold is fixed in the STEP 3.5 contract); R-B outcome under the DEC-026 rule |
| Gates | weights from fold-train only; sampling only on the inner-fit part; registered rule applied; every configuration reported |
| BLOCKED | a DQ4 behavioural check failed in STEP 3.2; a re-run differs beyond the S8 tolerance |
| Non-goals | retuning; other ratios; `balanced` weights; SMOTE; the Holdout |

### STEP 3.6 — EXT_SOURCE and DEC-027 ablations

| Item | Content |
|---|---|
| Objective | Measure what EXT_SOURCE (directives A6, D3) and the extra tables (DEC-027) contribute, as association |
| Inputs | T parameters |
| Outputs | EXT_SOURCE drop (`EXT_SOURCE_1`, `_2`, `_3`) and DEC-027 A, B, C for five models; D = T |
| Gates | D's parameters, no weighting, no resampling, no retuning; directions D vs X and B, C, D vs A (DQ7); association wording |
| BLOCKED | a configuration differs from its registered definition; the EXT_SOURCE lineage verification of STEP 3.1 not successful (OD-P3-64) |
| Non-goals | retuning; causal claims; extra configurations; the Holdout |

### STEP 3.7 — Analysis

| Item | Content |
|---|---|
| Objective | State what the CV evidence says, with uncertainty only by an approved method |
| Inputs | all CV results; S7 outcome; for UD-58, the fold-model artifacts of T and X with their manifests (OD-P3-65) |
| Outputs | rankings by the registered protocol; per-fold AUCs; Δₖ, Δ̄, SD_B, SD_A and conclusions; fold stability; feature-importance rank stability of T and X (UD-58, OD-P3-65), descriptive, or NOT AVAILABLE, or BLOCKED for that model's analysis only, with the reason |
| Gates | no "highest AUC wins"; no final model; nothing called a confirmatory interval or test without an approved method; a UD-58 result that is NOT AVAILABLE, or BLOCKED for that model's analysis only, does not block STEP 3.7 while the model results remain valid and is reported to the Owner (OD-P3-65) |
| Non-goals | final model; p-values or significance claims under DEC-026; the Holdout; SHAP (PHASE 5, DEC-032); any extra fit for UD-58 or UD-59; importance or gaps used to select, rank or carry a model; causal claims from importance; importance magnitudes compared across model families; publishing the WOE bin counts (§3 rule 8); the train–validation AUC gaps of U and T (UD-59, kept BLOCKED by OD-P3-72); a learning curve (OD-P3-66); repeated CV (OD-P3-67) |

### STEP 3.8 — Handoff to PHASE 4

| Item | Content |
|---|---|
| Objective | Fix exactly what goes to PHASE 4 |
| Inputs | STEP 3.7 report; R-B outcomes |
| Outputs | five candidates with carried configurations (baseline plus at most one alternative each); refits on full Development with the median rounds (OD-P3-32), each re-run once and compared with its reference refit (OD-P3-50, OD-P3-51); manifest hashes; PHASE 4 protocol draft with the lock list (§13); open items listed |
| Gates | every refit re-run meets the prediction criterion of OD-P3-51 within the tolerance registered before the run (UD-47); fitted-model hash differences recorded separately and never read as proof that two models are identical or different; manifest complete; independent review without open material finding |
| BLOCKED | a refit re-run or its evidence missing; predictions beyond the registered tolerance; only hashes available and they differ; no tolerance registered for refit re-runs |
| Non-goals | the Holdout; calibrator choice; final model; a tag by the implementer |
| Owner gate | PHASE 3 closure; tag by the Owner, approved separately |

---

## 6. Sequencing

```
3.0 → 3.1 → 3.2 → 3.3 ──(budget lock S1)──→ 3.4 ─┬→ 3.5 ┐
                                                 └→ 3.6 ┴→ 3.7 → 3.8
```

Every STEP has its own contract, plan, Pha gates, review, checkpoint commits and Owner closure.

## 7. Experiment matrix [OWNER-DECIDED]

U untuned · T tuned main run = DEC-027 D · CW 1:4 · OS / US 1:4 · X EXT_SOURCE drop · A/B/C DEC-027.

| Model | U | T (= D) | CW 1:4 | OS 1:4 | US 1:4 | X | A | B | C |
|---|---|---|---|---|---|---|---|---|---|
| LR + WOE | ✓ | ✓ | ✓ | – | – | ✓ | ✓ | ✓ | ✓ |
| LR | ✓ | ✓ | ✓ | – | – | ✓ | ✓ | ✓ | ✓ |
| Random Forest | ✓ | ✓ | ✓ | – | – | ✓ | ✓ | ✓ | ✓ |
| XGBoost | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| LightGBM | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |

X, A, B, C: D's tuned parameters, no class weighting, no resampling. CW: w_pos = n_neg / (4·n_pos), w_neg = 1 from the
fold-train (OD-P3-2, OD-P3-35). CW, OS and US use D's tuned parameters, no retuning (DQ3).

## 8. Workload: trials, fold-jobs, refit jobs and estimator fit calls

| Category | STEP | Trials | Fold-jobs | Refit jobs | Estimator fit calls (conditional design ceiling) |
|---|---|---|---|---|---|
| Untuned baseline U (timing run, measurement only) | 3.3 | — | 25 | — | 35 |
| Pilot, one worst-case configuration per model, outside the study | 3.3 | — | 25 | — | 35 |
| Determinism re-runs (5 U re-runs; STEP 3.5 OS and US on LightGBM) | 3.3, 3.5 | — | 7 | — | 11 |
| Optuna studies, no pruner | 3.4 | ≤ 100 (at most 20 per model) | ≤ 500 | — | ≤ 700 |
| Tuned main run T = D | 3.4 | — | 25 | — | 35 |
| CW 1:4 | 3.5 | — | 25 | — | 35 |
| OS 1:4, US 1:4 (boosters) | 3.5 | — | 20 | — | 40 |
| EXT_SOURCE drop | 3.6 | — | 25 | — | 35 |
| DEC-027 A/B/C | 3.6 | — | 75 | — | 105 |
| U scoring run after the scoring gate | 3.3 | — | 25 | — | 35 |
| Refits on full Development (5 + at most 5 R-B alternatives) | 3.8 | — | — | 5–10 | 5–10 |
| Refit re-runs, each refit once | 3.8 | — | — | 5–10 | 5–10 |
| **Total** | | ≤ 100 | ≤ **752** | **10–20** | ≤ **1 076–1 086** |

Units: a fold-job is one configuration on one outer fold; a trial is one parameter set on five folds; a refit job is one
fit on full Development; an estimator fit call is one call of the final estimator's `fit` (1 per LR, LR + WOE and RF
fold-job; 2 per booster fold-job, the inner fit and the F1 refit; 1 per refit job). Jobs: at most 762–772. Without the
separate U scoring run the totals would be ≤ 727 fold-jobs, 737–747 jobs and ≤ 1 041–1 051 fit calls. The STEP 3.7
importance-stability analysis (UD-58) fits nothing and is not a fold-job (OD-P3-65); the AUC-gap analysis (UD-59) is not
included (OD-P3-70, OD-P3-72). No learning-curve fold-job or fit call is counted (OD-P3-66).

These totals are conditional design ceilings, not measurements. They hold only if: each job runs once apart from the
registered re-runs; at most 20 trials are started per model, complete or incomplete (20 is the preliminary limit, to be
confirmed in protocol version 1; whether Optuna counts a failed or timed-out trial toward `n_trials` is UNVERIFIED,
UD-50 — if incomplete trials do not count, the Optuna figures can exceed 500 and 700); no further run is caused by a
protocol amendment, a BLOCKED outcome or an Owner decision; every booster fold-job makes both calls (a fold-job that
times out, fails or reaches N_max without a confirmed stop makes fewer but still consumes time). Time limits: the
60-minute window stops new trials only; the 2-hour limit per fold-job is enforced by terminating the subprocess, built
and tested in STEP 3.2 and not yet verified; there is no timeout per trial. Actual counts are measured, never taken from
this table.

## 9. Time measurement and budget

No execution time is written before the STEP 3.3 timing run; no AUC enters the budget. Budget formula (OD-P3-30): for
model m with window W_m (preliminary 60 minutes), T_m(n) = o_s,m + n × (5 × t_f,m + o_t,m), where t_f,m is the
fold-job wall time, o_t,m the per-trial overhead and o_s,m the per-study setup; proposed trial count
n_m = min(20, ⌊(W_m − o_s,m) / (5 × t̂_f,m + o_t,m)⌋), with t̂_f,m the pilot-job maximum; the count with the U-job median
is shown beside it; n_m = 0 → BLOCKED. Fold-jobs outside the studies are estimated as count × t_f,m × size factor
(OS ≈ 1.15, US ≈ 0.40). Preliminary limits [OWNER]: at most 20 trials and a 60-minute window per model, at most
8 threads, sequential fits, a 2-hour timeout per fold-job subprocess; never raised by the implementer; DEC-042's ceiling
of 50 is not used in the budget formula and stays the upper bound (OD-P3-68). The budget is locked only after the STEP 3.3 measurements and the Owner's review (S1).

## 10. Comparison and inference

DEC-026 rule (OD-P3-1): "improvement" only when Δ̄ > SD_B; SD_A always reported; an empirical interpretation rule, not
a statistical test; no p-value. The 38 comparisons CMP-01 to CMP-38 (OD-P3-16): 9 feed R-B, 29 are descriptive. For the
boosters, T vs U (CMP-04, CMP-05) also includes the learning-rate change (0.05 against the library defaults) and is
never read as the effect of tuning alone. Per-fold AUC and paired differences are the registered primary reports
(DQ9); DeLong on pooled OOF is not assumed valid and no inference method is approved; PHASE 3 stays descriptive (S7) and
any inference method for the PHASE 4 Holdout evaluation belongs to the PHASE 4 protocol (UD-24). Uncalibrated Brier and
log loss are descriptive only.

## 11. Runner requirements [PROPOSED; UD-57]

The PHASE 3 runner is specified here and in protocol version 1 and built in STEP 3.2 (P7):

1. **Separate commands.** Fitting and scoring are separate commands. The scorer refuses to run while S1 is empty or the
   scoring-approval record (a committed `OD-P3-n` row with an explicit Owner-approval status) is missing.
2. **Isolation.** One subprocess per fold-job, 8 threads fixed through the estimator arguments and the BLAS/OpenMP
   variables, a 2-hour timeout; the runner calls `splits.load_development` only and never a seal function of the same
   module; a static scan of new code for the seal markers and for any other loader call.
3. **Environment.** The child environment is cleaned completely, not only of `GIT_*`, `PYTHONPATH` and `PYTEST_PLUGINS`
   (`PYTHONSTARTUP`, `PYTHONHOME`, `PYTEST_DEBUG` and similar variables removed; plugin autoload disabled), and every git
   command the runner issues uses the cleaned environment.
4. **Robust classification.** Results are classified from structured records, never from matching formatted message
   strings; test node IDs are built correctly for tests inside classes; the tree check compares exact path sets.
5. **Test safety checklist** for any test run outside the isolated copy: exact command (interpreter outside the
   repository, explicit node IDs, working directory, `PYTHONDONTWRITEBYTECODE=1`, `-p no:cacheprovider`); no pytest
   configuration file, `PYTEST_ADDOPTS` and `PYTEST_PLUGINS` unset; plugins listed and checked or autoload disabled; no
   `conftest.py` on the path; the import closure read for module-level file access; autouse and requested fixtures
   read; every path opened and every glob root checked, no symlink; tracked tree and file list unchanged after the run.
6. **Storage controls.** In the timing run: no prediction file or temporary prediction file within the paths the runner
   creates or controls, no model object persisted, no early-stopping score in logs, artifacts or comparison outputs;
   how a child passes predictions to the parent without a file is fixed in the STEP 3.2 contract.
7. **Analysis artifacts (OD-P3-65).** The fold-jobs of the already-planned T and X runs write, with no added fit, a map
   from each transformed column to its original predictor and, for LR + WOE, the WOE tables with good and bad counts per
   bin and the list of selected predictors; their format is fixed in protocol version 1 and tested in STEP 3.2; none of
   them is assumed to exist before then. The good and bad counts are absolute Development counts, kept in the untracked
   run artifacts and never published (§3 rule 8).

Items 3 and 4 carry forward the five low findings recorded on the STEP 2.9 runner.

## 12. PHASE 3 closure gates [PROPOSED; UD-55]

| # | Gate |
|---|---|
| C1 | Every registered configuration of §7 run on the pinned folds and reported, none dropped or added |
| C2 | Every STEP closed with its review, records and approved commits |
| C3 | Protocol versions, version register and SHA-256 consistent; every amendment has its `OD-P3-n` row |
| C4 | No Holdout access in PHASE 3; unlock count still 0 |
| C5 | Reproducibility: every registered re-run within the S8 tolerance, or BLOCKED and resolved by the Owner |
| C6 | Five candidates frozen with configurations, refits, manifests and hashes |
| C7 | PHASE 4 protocol draft with the lock list of §13 |
| C8 | Every open item of §15 has a status; none marked resolved without an Owner decision |
| C9 | Test suite and hygiene pass under the safety rules of §3 |
| C10 | Governance counts unchanged, or their update planned with the decisions that need it |

## 13. PHASE 3 → PHASE 4 handoff and the pre-Holdout lock list

**Lock list (OD-P3-10, OD-P3-11):** before any Holdout read, the final model and configuration, the evaluation protocol,
the calibrator (DEC-031), the artifact hashes and the pre-registered criteria are locked in writing; `[CHƯA CHỐT]` 2–4
are resolved, never marked resolved because an option exists. PHASE 4 order: calibrate the candidates on Development OOF
→ evaluate the calibrated OOF → select and lock → one opening (DEC-056 event) → evaluate only the locked model → report
everything → no change afterwards. A governance-count update needed by those decisions is planned with them.

**Handoff structure [PROPOSED; UD-56]:** A. may use — the five frozen candidates, OOF, manifests; B. must preserve —
sealing, DEC-029, the same-person limitation, the DEC-060 trigger semantics; C. must not infer — a CV ranking is not a
final-model choice; D. must revalidate — SHA-256 of the candidates, manifests and protocol; E. requires Owner decision —
the items still open at closure.

## 14. Risks

| Risk | Mitigation |
|---|---|
| Fold leakage; early stopping on the outer fold | fold-train-only fitting, inner split only, spy tests (STEP 3.2) |
| DEC-060 trigger | investigation under its registered rule; no model change after the result |
| Tuned-CV optimism; multiplicity of comparisons | registered rule and comparisons only; descriptive wording |
| Budget and schedule | measured times before the lock; no model, fold or configuration dropped when late; slip reported with options |
| Nondeterminism | S8 study, registered re-runs, BLOCKED on an unexplained difference |
| Probability distortion after weighting or resampling | no calibrator in PHASE 3; calibration in PHASE 4 |
| Later additivity loss (non-affine calibrator, RF, rounding, clipping) | RF reason-code role decided in PHASE 4/5 (UD-25) |
| Development counts revealing the Holdout size | publication rule (directive D9) |
| Pinned governance counts | static check at each STEP; no `## DEC-` heading outside the decision record |
| Sampling before the inner split | order fixed: resample the inner-fit part, then the whole fold-train for the refit |
| Loader and seal functions in one module | runner calls the Development loader only; static scan |
| Booster fit-row difference (rounds chosen on about 90 % of fold-train) | controlled risk: F1 with tests F1-T1 to F1-T11 |
| Dense memory (float64 encoder output) | measured in STEP 3.2–3.3; no dtype change without an Owner decision |
| Internal stopping signal kept in model objects | no model object persisted by the timing run; logging tests |
| Thin LR + WOE coverage with 20 trials | not raised without an Owner decision |
| PHASE 4 calibrator fitted on pooled OOF and applied to a refit | PHASE 4 note (UD-28) |

## 15. Open items

Status as proposed on 2026-10-18. This table is not updated after STEP 3.0 Pha 1 (STEP 3.0 contract, C3): a later
decision on an item is recorded as an `OD-P3-n` row in §16, which then supersedes the status shown here.

| Code | Item | Status | Due |
|---|---|---|---|
| UD-12 | Methodology note: inference targets, DeLong's assumptions, options, multiplicity illustration | [PENDING OWNER] | STEP 3.0 AG-3 |
| UD-13 | S1 values (trial counts, windows) | [AWAITING EVIDENCE] | after the STEP 3.3 timing run, before STEP 3.3 scoring and the STEP 3.4 contract |
| UD-14 | S2 CF-365243 handling | [AWAITING EVIDENCE] | STEP 3.1 evidence, before the STEP 3.2 contract |
| UD-15 | S3 `c_min` | [AWAITING EVIDENCE] | same |
| UD-16 | S4 CF-H-6.r4 handling | [AWAITING EVIDENCE] | same |
| UD-17 | S8 final tolerance (0 when checks 1–2 repeat exactly, else the smallest power of ten covering the largest difference, never above 1e-9) | [AWAITING EVIDENCE] | STEP 3.2 study, before the STEP 3.3 contract |
| UD-18 | Category-evidence form (bands < 10, 10–49, 50–99, 100–499, ≥ 500; share classes) | [PROPOSED] | STEP 3.1 AG-0 |
| UD-19 | STEP 3.1 token-collision flag (yes/no per string predictor) | [PROPOSED] | STEP 3.1 AG-0 |
| UD-20 | Publication rounding to four decimals | [PROPOSED] | STEP 3.1 AG-0 |
| UD-21 | STEP 3.1 test safety checklist | [PROPOSED] | STEP 3.1 AG-0 |
| UD-22 | Outcome of each STEP 3.1 test safety proof | [AWAITING EVIDENCE] | before that test runs |
| UD-23 | `src/models/` file list | [PROPOSED] | STEP 3.2 contract |
| UD-24 | PHASE 4 inference method | [PENDING OWNER] | PHASE 4 protocol, before the opening |
| UD-25 | RF reason-code role | [PENDING OWNER] | PHASE 4/5 |
| UD-26 | F-01 re-review | [PENDING OWNER] | before PHASE 4 |
| UD-27 | `[CHƯA CHỐT]` 2–4 | [PENDING OWNER] | before the opening |
| UD-28 | PHASE 4 calibrator note (pooled-OOF calibrator applied to a refit model) | [PROPOSED] | PHASE 4 protocol |
| UD-47 | Tolerance for STEP 3.8 refit re-runs | [PENDING OWNER] | before the STEP 3.8 contract |
| UD-48 | STEP 3.8 re-run prediction set (Development rows, in memory, no file, no metric) and evidence | [PROPOSED] | STEP 3.0 AG-4 |
| UD-50 | Optuna's handling of failed trials (`catch`, counting toward `n_trials` and `n_startup_trials`) | [AWAITING EVIDENCE] | before any Optuna run |
| UD-51 | Why the STEP 3.0 risk codes R-3.0-9, -13, -17, -18 are absent | [UNVERIFIED] | — |
| UD-52 | `OD-P3-` unused beyond the searched scope (the allowlisted files and the Desktop copy, which stood for the repository decision record at the moment of the T2b of 2026-10-18) | [UNVERIFIED] outside the searched scope | — |
| UD-55 | PHASE 3 closure gates (§12) | [PROPOSED] | STEP 3.0 AG-2 |
| UD-56 | PHASE 4 handoff structure (§13) | [PROPOSED] | STEP 3.0 AG-2 |
| UD-57 | Runner requirements (§11) | [PROPOSED] | STEP 3.0 AG-2 |
| UD-58 | Feature-importance rank stability of T and X for STEP 3.7 (OD-P3-65): the specification of the column-to-predictor map and of the WOE tables with good and bad counts in protocol version 1 and the runner requirements (§11 item 7); importance APIs UNVERIFIED until STEP 3.2 | [OWNER-DECIDED WITH CONDITIONS]; artifact specification [PROPOSED]; importance APIs [UNVERIFIED] | before STEP 3.0 Pha 3 |
| UD-59 | Train–validation AUC gap of U and T (OD-P3-70, OD-P3-72). Conflict: fitting and scoring are separate commands (§11 item 1); the U scoring run is hash-compared with the timing run before any scoring (OD-P3-41); no in-sample vector may be persisted and no fold model saved solely for it; for U no authorized point has both the fitted fold model and a scoring scope, and for T the scorer would have to load the persisted fold models (§4), which the runner requirements do not provide | [BLOCKED] — kept by the Owner under option (a) (OD-P3-72); not implemented | — |
| UD-60 | Search-space completions (OD-P3-71): the library behaviour behind the distributions, the share-to-count conversion, the RF leaf share under bootstrap and the WOE quantile edges | [OWNER-DECIDED] (approval Owner-confirmed, OD-P3-69, OD-P3-71); library behaviour [UNVERIFIED] | STEP 3.2 checks |
| UD-61 | Learning curve deferred by OD-P3-66: whether to propose it after the STEP 3.3 timing report; not an approval to run it | [PENDING OWNER] | after the STEP 3.3 timing report |

## 16. Owner decision record

Dates are the dates the Owner set or confirmed the decision during PHASE 3 planning; "by" gives the date of the draft
that first records a decision whose exact day is not recorded. Unless its source says otherwise, a row restates a
decision recorded in the STEP 3.0 analysis drafts approved at AG-0. "Consolidated" marks a row that joins several
recorded decisions in the implementer's wording; "interpreted" marks a row whose wording applies a later Owner choice
to an earlier decision. The implementer's wording of every row takes effect only with this plan at AG-2 and changes no
decision.

### 16.1 PHASE 3 design decisions

| ID | Decision | Source | UD |
|---|---|---|---|
| OD-P3-1 | DEC-026 interpretation: the sample SD of the five paired fold differences (SD_B) is the decision rule; the sample SD of the reference's five fold AUCs (SD_A) is always reported; mean difference, both SDs and the conclusion reported; an empirical interpretation rule, not a statistical test; no p-value or significance claim; recorded as this row, DEC-026 unchanged | Owner, by 2026-10-17 (B1); its recording as an OD row (UD-11) accepted with AG-0 — consolidated | UD-11 |
| OD-P3-2 | Main class weighting: w_pos = n_neg / (4·n_pos), w_neg = 1, counts from the current fold-train only; not `balanced`; a comparison design against 1:4 sampling, not a claim of optimality | Owner, by 2026-10-17 (B2) | — |
| OD-P3-3 | STEP 3.1 is intake only; a test runs in 3.1 only after an exact static proof of its invocation, imports, fixtures and execution path, else BLOCKED and presented; no full suite in 3.1; first full suite in 3.2 after a safety review; test-before-commit never relaxes data protection | Owner, by 2026-10-17 (B3) | — |
| OD-P3-4 | F-01: conditional acceptance of the initial assessment, limited to historical evidence; no recount in 3.1; re-review before PHASE 4 if the obligation is still open or new evidence appears | Owner, by 2026-10-17 (B4) | UD-26 |
| OD-P3-5 | CF-365243: Development evidence on `DAYS_EMPLOYED` and 365243 with options, no handling chosen; category-frequency table for the 15 string predictors in bands, only if publishable without exposing data size; `c_min` proposed only after the Owner sees the evidence | Owner, by 2026-10-17 (B5) | UD-14, UD-15 |
| OD-P3-6 | 20 trials and 60 minutes per model are an initial expectation only; the budget is locked after the STEP 3.3 pilot and the Owner's approval; trials and fold-jobs counted separately | Owner, by 2026-10-17 (B6) | UD-13 |
| OD-P3-7 | No byte-identical promise; a prediction difference between runs → BLOCKED, investigated, evidence kept; a tolerance never turns a non-reproducing run into PASS by itself | Owner, by 2026-10-17 (B7) | — |
| OD-P3-8 | No claim that RF reason codes are exactly additive to the final score; RF's role decided in PHASE 4/5 | Owner, by 2026-10-17 (B8, Q2) | UD-25 |
| OD-P3-9 | DeLong on pooled OOF is not assumed valid for the CV design; per-fold AUC and paired differences are the registered primary reports | Owner, by 2026-10-17 (B9, DQ9) | UD-12, UD-24 |
| OD-P3-10 | `[CHƯA CHỐT]` 2–4 resolved before the Holdout opening, never marked resolved because an option exists; no edit to DEC-023/024/026/027/044 or their history; no new DEC without a verified mechanism and approval; every commit, push and tag approved separately | Owner, by 2026-10-17 (B10) | UD-27 |
| OD-P3-11 | Carried decisions: DEC-027 A/B/C/D on all five models, D tuned per DEC-044, A/B/C reuse D's parameters, association wording (Q1); lock before the opening, the Holdout evaluates only the locked model (Q3–Q4); 1:4 sampling on fold-train only, never tuned (Q5); R-B — baseline plus at most one alternative per model meeting the registered rule, every configuration reported, uncalibrated Brier and log loss descriptive (Q7); runner specified at 3.0, built at 3.2 (Q8); WOE W2, `c_min` after the 3.1 evidence (Q9); ablations on D's parameters, no weighting, no resampling (Q11–Q12); inner split for early stopping (Q13); decision codes (Q14) in OD-P3-29 | Owner, by 2026-10-17 — consolidated | — |
| OD-P3-12 | P1 DEC-014 module split (file list open, UD-23); P2 early stopping on an inner split of fold-train; P3 no pruner, sequential study within the locked budget; P4 seeds and reproducibility per OD-P3-7 and OD-P3-39; P5 OOF schema without an invented RF margin; P6 `artifacts/phase3/` untracked, manifest and SHA-256 in evidence; P7 runner specified at 3.0, built at 3.2, STEP 2.9 script untouched | Owner, by 2026-10-17 — consolidated | UD-23 |
| OD-P3-13 | DQ1 a separate protocol file; DQ2 the target names re-checked before each write; DQ3 CW, OS and US on D's tuned parameters; DQ4 oversampling after the inner split, `sample_weight` tested in 3.2, BLOCKED rather than a change of mechanism | Owner; DQ3 and DQ4 on 2026-10-17 (recorded); DQ1 and DQ2 by 2026-10-18, exact day not recorded — consolidated | — |
| OD-P3-14 | DQ5 search spaces, the booster learning rate rule and the fixed settings, approved with conditions; categorical and missing settings follow DQ11; exact ranges and settings registered in protocol version 1 | Owner, by 2026-10-18; exact day not recorded | — |
| OD-P3-15 | DQ6 ROC-AUC primary; the other metrics descriptive in PHASE 3 | Owner, by 2026-10-18; exact day not recorded | — |
| OD-P3-16 | DQ7 comparison design M1 with CMP-01 to CMP-38; EXT = D vs X; TAB = B, C, D vs A; 9 imbalance comparisons feed R-B, 29 are descriptive | Owner, 2026-10-17 (recorded) | — |
| OD-P3-17 | DQ8 R-B tie rule TB1 (slot S6) | Owner, by 2026-10-18; exact day not recorded | — |
| OD-P3-18 | DQ9 primary reports are per-fold AUC and paired differences, no test approved; DQ10 each commit approved separately, no default count | Owner, by 2026-10-18; exact day not recorded — consolidated | — |
| OD-P3-19 | DQ11 design direction, approved with conditions: LR one-hot with median imputation, indicators and scaling; LR + WOE fitted on fold-train; RF, XGBoost (`enable_categorical=False`) and LightGBM on dense one-hot with native NaN; native categorical only as a fallback, never automatic; no ordinal codes for nominal predictors; no `TargetEncoder`. Encoder option E-1: one encoder per string predictor, `__UNKNOWN__` declared and dropped, `handle_unknown='error'`, dense output; reserved tokens `__MISSING__`, `__RARE__`, `__UNKNOWN__` with the collision rule; normaliser fitted on fold-train only, rules and V_j, tests D-T1 to D-T12; implementation confirmed only by the STEP 3.2 tests | Owner, by 2026-10-18; exact days not recorded — consolidated | UD-15 |
| OD-P3-20 | WOE formula: prior-proportional pseudo-counts with α = 1 (not tuned), W0, missing and empty-bin rules, error without a rule; tests W-T1 to W-T12, any failure BLOCKED | Owner, by 2026-10-18 | — |
| OD-P3-21 | U definition: library defaults for the tuned parameters; LR + WOE at its registered baseline B = 10 | Owner, 2026-10-17 (recorded) | — |
| OD-P3-22 | S1 option B: the timing run of 55 fold-jobs (25 U, 25 pilot, 5 U re-runs on fold 0; 77 estimator fit calls expected, not measured); pilot control O1 with the mandatory gate G-a after the 15 stage-1 fold-jobs; pilot and tuning budgets kept separate; the 60-minute window stops new trials only and only a trial with five complete fold-jobs is eligible as T; preliminary limits of §9; workload units, U and pilot reading, fit paths, measurement points and peak memory approved as design with STEP 3.2 conditions | Owner; O1 with gate G-a on 2026-10-17 (recorded); the rest by 2026-10-18 — consolidated | UD-13 |
| OD-P3-23 | S5 booster learning rate 0.05 for both boosters; S7 PHASE 3 descriptive, any PHASE 4 inference method registered in the PHASE 4 protocol before the opening | Owner, by 2026-10-18 — consolidated | UD-24 |
| OD-P3-24 | S8 procedure: exact-match list (split IDs and fold assignments, schema, experiment configuration, vocabularies and encoding rules, fitted preprocessing values, metrics from the same prediction file); synthetic study checks 1 to 6 in STEP 3.2; tolerance rule with the 1e-9 ceiling; evaluation rule (an exact-match output that differs → BLOCKED; predictions beyond the approved tolerance → BLOCKED; within it → evaluated under the protocol; on real data an unexplained difference → BLOCKED); where only hashes are available, OD-P3-41 applies | Owner, by 2026-10-18 — consolidated | UD-17 |
| OD-P3-25 | F1 fold procedure: inner-split early stopping, then refit on the whole outer fold-train with the rounds found, OOF from the refit; tests F1-T1 to F1-T11 approved as design with STEP 3.2 conditions | Owner, by 2026-10-18 | — |
| OD-P3-26 | N_max = 5 000, a hard cap and not a target; scope of a reached N_max; stop-confirmation requirement with recording callbacks, checks K1 to K7 and rule L-b (a LightGBM raise on round N_max is BLOCKED); never a stop confirmed from round counts alone; not evidence that 5 000 rounds suffice | Owner, by 2026-10-18 — consolidated | — |
| OD-P3-27 | AUC on the inner validation is the only early-stopping metric of XGBoost and LightGBM, an internal signal never recorded or reported as performance; LightGBM metric list exactly `['auc']`, `first_metric_only=True` a guard only | Owner, by 2026-10-18 | — |
| OD-P3-28 | Patience r = 100, locked in protocol version 1 before any tuning or model-performance result and before any early-stopping run; never changed after such a result | Owner, by 2026-10-18 | — |
| OD-P3-29 | Gate codes `AG-n` local to each STEP; decision codes per Q14, accepted verbatim by the Owner on 2026-10-18: "`OD-P3-n` for PHASE-level decisions, `OD31-n` for STEP 3.1 if preflight confirms the code is unused; do not use `D-84`, do not add a DEC, and preserve history"; Owner-confirmed interpretation of 2026-10-18, not a quotation of D14: Q14 implements the code-checking requirement of directive D14; the seven Pha–commit rules of §3, rule 4 reworded on 2026-10-18; no PHASE 3 line in `plan.md` in this round | Owner, by 2026-10-18; rule 4 on 2026-10-18; Q14 and D14 from the Owner's PHASE 3 re-planning texts; the Q14 wording and the D14 reading confirmed by the Owner on 2026-10-18 — consolidated, interpreted (the D14 reading, Owner-confirmed) | — |

### 16.2 Owner directions of 2026-10-18 (STEP 3.0 planning)

| ID | Decision | Source | UD |
|---|---|---|---|
| OD-P3-30 | Budget formula of §9 as the planning method; trial counts only after S1; the window does not guarantee that a running trial ends on time; the timing pilot is never scored | Owner direction, 2026-10-18 | UD-01 |
| OD-P3-31 | Pilot corner: the costliest corner of each search space for the five models; measures runtime, resources, rounds and determinism only; never ranks, scores or chooses a model | same | UD-02 |
| OD-P3-32 | STEP 3.8 refit rounds = median of the five fold n_best; mean, min, max and SD descriptive; a BLOCKED required fold blocks the refit; the Holdout never used to choose or change it | same | UD-03 |
| OD-P3-33 | One-hot stays; native categorical deferred; the review points (STEP 3.2 closure, STEP 3.3 stage-1 gate) are checkpoints, not a right to switch; a change only by Owner-approved amendment; a failed synthetic test or a material resource issue stops the affected work and goes to the Owner | same | UD-04 |
| OD-P3-34 | Inner split f = 0.1: `StratifiedShuffleSplit(n_splits=1, test_size=0.1, random_state=42)` on the outer fold-train; exactly one split per fold shared by every booster and configuration; the outer validation fold never used for early stopping or round selection | same | UD-05 |
| OD-P3-35 | CW details: counts from the outer fold-train; stopping AUC unweighted; WOE tables unweighted, only the LR fit of LR + WOE weighted; each refit uses the rule with counts from its own training partition; unsupported or inconsistent `sample_weight` → BLOCKED, never another mechanism | same | UD-06 |
| OD-P3-36 | WOE details: no correlation filter, no monotonic merge, `KBinsDiscretizer(subsample=None)`; α = 1 and W-T1 to W-T12 kept; no unregistered selection or merging step | same | UD-07 |
| OD-P3-37 | LightGBM `force_col_wise=True` with `deterministic=True`; a pre-registered implementation choice, not a speed or accuracy claim; not changed after a metric is seen without a new Owner decision | same | UD-08 |
| OD-P3-38 | One sequential Optuna study per model on configuration D: `TPESampler(seed=42, n_startup_trials=10, n_ei_candidates=24, multivariate=True, group=False, constant_liar=True)`, `NopPruner`, `n_jobs=1`, no state shared between studies; objective the mean five-fold ROC-AUC on Development (DEC-046) | same | UD-09 |
| OD-P3-39 | Seed 42 for every seeded component: estimator `random_state` of RF, XGBoost and LightGBM, the inner split, OS and US resampling, refit resampling and each study's sampler; no model or configuration identifier, no derived formula, no Python `hash()`; "the same seed" of DEC-020 and DEC-027 applies across models and configurations (reading confirmed by the Owner); the only carve-out is OD-P3-43; a shared seed does not by itself make training deterministic | same — consolidated (UD-29, its reading confirmed on 2026-10-18, the carve-out of UD-32) | UD-29 |
| OD-P3-40 | Storage rule: the timing run writes no prediction file for any job and performs no scoring, ranking or model-comparison output; the S8 repeat-equality diagnostics are its only comparison; a prediction hash grants no scoring right; pilot predictions never persisted, scored, ranked or used to choose a model | same | UD-30 |
| OD-P3-41 | Separate U scoring run (25 fold-jobs) only after S1 and the Owner's explicit scoring approval; it creates and persists the U-job predictions and scores them with the registered metrics only; its hashes are compared with the timing-run hashes for exact equality only; a difference is BLOCKED before scoring, the predictions kept unscored, both hashes reported, nothing re-run, the Owner decides | same | UD-30 |
| OD-P3-42 | The implementer never reads the repository `docs/quyet-dinh-da-chot.md`, directly or indirectly. T2 is split: T2a checked by the implementer; T2b — at Pha 1, Pha 3 and Pha 4 of STEP 3.0 the Owner computes the file's SHA-256 and compares it with that of the Owner-supplied Desktop copy, outside the implementer's session; T2b is PASS only on the Owner's explicit declaration after that comparison and is never declared by the implementer on the Owner's behalf; a missing or mismatching value → BLOCKED; the T2b gates, C1–C5 and the separate approval of each commit are unchanged | Owner direction, 2026-10-18 (UD-31; Pha 3 timing from UD-42); the PASS rule chosen during the Pha 1 planning and confirmed by the Owner on 2026-10-18 — consolidated, interpreted (the PASS rule, Owner-confirmed) | UD-31 |
| OD-P3-43 | S8 check 5 uses seed 43 (= 42 + 1, a value derived from 42 as DEC-045 permits) for the estimator `random_state` of all five models; inner split and resampling keep 42; used only in that check, never in a main experiment, tuning or model selection; DEC-045 not edited | same | UD-32 |
| OD-P3-44 | Read-only git commands only as listed with their purpose in the STEP 3.0 contract §F, each with exact allowed repository file paths; no directory pathspec, no wildcard, no forbidden path; never used to work around OD-P3-42; a command that cannot be limited this way → BLOCKED | same | UD-33 |
| OD-P3-45 | Read-only use of the Owner-supplied Desktop copy of the decision record (`~/Desktop/credit09-review-rev13/quyet-dinh-da-chot.md`, SHA-256 `84b499b695ad90fb0952798cce3894bc2f62310d68ca29214106661ec8b844e8`), its SHA-256 checked before each use; its results stand for the repository copy only when T2b matches; no extension to the handoff §J, the frozen contract or the repository copy | same | UD-34 |
| OD-P3-46 | Scoring-gate approval = an `OD-P3-n` row in this decision record, committed before the U scoring run, with an explicit Owner-approval status; a row that exists without that status is not an approval; protocol version 1 states how the scorer verifies it | same | UD-35 |
| OD-P3-47 | LightGBM for the one OS and the one US re-run of STEP 3.5; a STEP 3.5 design choice, not a conclusion about the five model families | same | UD-36 |
| OD-P3-48 | Staging and commits: the implementer prepares the exact file list, the diff and the message; the Owner runs `git add -- <exact files>` and `git commit` outside the implementer's session after approving; never `git add .` or `git add -A`; no push or tag unless the Owner asks; the implementer checks only the paths of the STEP contract and never states that the whole tree is clean; the whole-tree state is the Owner's to confirm | same | UD-37 |
| OD-P3-49 | The four Owner files (`docs/khao-sat-chi-so-credit-scoring.md`, `docs/tieu-chi-danh-gia-du-an.md`, `plans/reports/code-review-261002-2236-step-2-4-review-2-report.md`, `plans/reports/code-review-261003-1546-step-2-4-review-3-report.md`) are never read, staged, modified, renamed or deleted; no directory pathspec covers them; a conduct rule, not a checked condition | same | UD-38 |
| OD-P3-50 | Each STEP 3.8 refit is re-run once and compared with its reference refit; the re-runs are counted in the workload of §8 | same | UD-39 |
| OD-P3-51 | Refit re-run comparison: with both prediction vectors, the tolerance registered before the run applies; within it → PASS on the prediction criterion, a fitted-model hash difference recorded separately; beyond it → BLOCKED, evidence kept, tolerance unchanged; hashes only → exact equality, else BLOCKED; a missing prediction or evidence → BLOCKED; similar predictions never establish identical models; no new tolerance (UD-47 open) | same | UD-40 |
| OD-P3-52 | T2b also at STEP 3.0 Pha 3, before AG-4, in addition to Pha 1 and Pha 4; a mismatch or missing evidence → BLOCKED for AG-4 and the protocol commit proposal | same | UD-42 |
| OD-P3-53 | The Owner runs `tests/test_code_hygiene.py` in the permitted environment before each commit; the implementer neither runs it nor reports a result | same | UD-43 |
| OD-P3-54 | The DEC-060 threshold is read only from `docs/evidence/15-quality-leakage-audit/threshold/evidence.json`, key `threshold` (the source DEC-060 names), at STEP 3.0 Pha 3; path, key, value as read and retrieval evidence recorded; a missing or unreadable file, missing key or invalid content → BLOCKED, never replaced by 0.90 or any other value; no other file of that folder | same | UD-44 |
| OD-P3-55 | Protocol commit chain: the protocol, the decision record and the version register at their exact paths; after STEP 3.0 Pha 1 only those two sections of this plan are updated; T5 traces the protocol commit by its commit id, never by a blob hash or the working-file state, and is BLOCKED until the Owner commits and the evidence is confirmed | same | UD-45 |

### 16.3 Decisions taken with AG-0 of STEP 3.0 (2026-10-18)

| ID | Decision | Source | UD |
|---|---|---|---|
| OD-P3-56 | Protocol version register: each version with its commit, the SHA-256 of the committed protocol file and the `OD-P3-n` row that created it (§17) | Owner's answer of 2026-10-18 accepting the proposal, recorded in the AG-0 record, granted with AG-0 | UD-10 |
| OD-P3-57 | T2 at the gates: AG-2 needs T2a PASS and T2b PASS at Pha 1; AG-4 needs T2a PASS and T2b PASS at Pha 3; AG-5 needs T2a PASS, T2b PASS at Pha 4 and T5 PASS; a BLOCKED T2b or T5 blocks that gate | Owner's answer of 2026-10-18 accepting UD-41, recorded in the AG-0 record, granted with AG-0 — interpreted: "T2b PASS" read under OD-P3-42, confirmed by the Owner on 2026-10-18; the T5 part from OD-P3-58 | UD-41 |
| OD-P3-58 | T5 steps: after committing protocol version 1 the Owner reports the commit id; the implementer confirms it with `git log -1 --format=%H -- plans/260925-roadmap-phase-0-10/protocol-phase-3.md` and hashes `git show <commit id>:plans/260925-roadmap-phase-0-10/protocol-phase-3.md`; the register row is then written; T5 checked at Pha 4; AG-4 does not need T5, AG-5 does; a deferred protocol commit keeps T5 BLOCKED and AG-5 closed | Owner's answer of 2026-10-18 accepting UD-46, recorded in the AG-0 record, granted with AG-0; item (5) of UD-46 moved into C1 (OD-P3-62) — consolidated | UD-46 |
| OD-P3-59 | Before committing, the Owner checks that the staged set equals the approved file list, or commits with exact paths; every Owner-attested statement is written with its date and value in the record of its Pha | Owner's answer of 2026-10-18 accepting the proposal, recorded in the AG-0 record, granted with AG-0 | UD-49 |
| OD-P3-60 | The Owner confirms `tests/test_code_hygiene.py` safe for the protected scope (option a of UD-53) | Owner's answer of 2026-10-18 (option a of UD-53), recorded in the AG-0 record, granted with AG-0 | UD-53 |
| OD-P3-61 | A read-only git command that names only allowed repository file paths, as listed in the STEP 3.0 contract, is not an access to the repository decision record under OD-P3-42, whatever git does internally; what git does internally is not asserted | Owner's answer of 2026-10-18 (option a of UD-54), recorded in the AG-0 record, granted with AG-0 | UD-54 |
| OD-P3-62 | AG-0 conditions C1 to C5 of the STEP 3.0 contract §T, including the approved addition of `git ls-files --error-unmatch` and `git status --porcelain` on the exact DEC-060 evidence path for Pha 3 | Owner's AG-0 grant statement, 2026-10-18 | — |
| OD-P3-63 | STEP 3.0 Pha 0 deviation P0-D2 (`git grep -c ""` on the five allowlisted files, outside the git table) accepted as a recorded procedural deviation, not authorised retroactively; not used again without an explicit contract permission; Pha 0 not re-run | Owner's instruction of 2026-10-18 after Pha 0, recorded in the Pha 0 intake record | — |

### 16.4 Owner directions of 2026-10-18 on the depth of PHASE 3

| ID | Decision | Source | UD |
|---|---|---|---|
| OD-P3-64 | Read-only lineage verification in STEP 3.1, using only the evidence and files authorized for that STEP: whether the EXT_SOURCE drop list consists of exactly `EXT_SOURCE_1`, `EXT_SOURCE_2` and `EXT_SOURCE_3`, and whether any eligible predictor is derived from them; the frozen contract and the raw data are not altered; evidence that differs from this assumption, is incomplete or cannot be verified → stop and report the evidence and options to the Owner, the feature set never changed silently; the EXT_SOURCE ablation (§7 column X, STEP 3.6, CMP-15 to CMP-19, D's tuned parameters, association wording) stays registered, subject to a successful verification | Owner directions, 2026-10-18 (PHASE 3 depth review and its follow-up) | — |
| OD-P3-65 | A conditional, descriptive feature-importance rank-stability analysis of configurations T and X in STEP 3.7 (UD-58), using only existing authorized fold-model artifacts or artifacts written during already-planned fits, with no added fit. Definitions per model: LR, absolute coefficients aggregated to the original predictor, with sign consistency across folds; LR + WOE, the registered coefficient/WOE interpretation, IV and top-K frequency, only when the WOE tables with good and bad bin counts are available; RF, MDI aggregated to the original predictor; XGBoost, `total_gain`; LightGBM, `gain`. Summaries may include the median and minimum pairwise Spearman rank correlation, top-10 and top-20 Jaccard overlap, top-k frequency across folds and top-k concentration, with the limits from overlapping fold-train sets and correlated predictors stated. Stability compared only within one model family; raw magnitudes never compared across families; never used for model selection, causal claims or SHAP explanations. No refit, reconstruction, re-run or inference from another run: missing artifacts, fewer than five valid folds or a differing hash → NOT AVAILABLE, or BLOCKED for that model's analysis only, with the reason; neither blocks STEP 3.7 while the model results remain valid, and both are reported to the Owner. The availability, names and behaviour of these importance APIs and of the aggregation over one-hot columns are UNVERIFIED until the STEP 3.2 checks. The column-to-predictor map and the WOE tables with counts are specified in protocol version 1 and the runner requirements before implementation and are not assumed to exist | Owner direction, 2026-10-18 (PHASE 3 depth review, follow-up) | UD-58 |
| OD-P3-66 | Learning curves are deferred: neither their 75 fold-jobs nor their 105 estimator fit calls enter the current experiment matrix (§7, §8); they are reconsidered only after the STEP 3.3 timing report and a separate Owner decision; a later proposal needs a cost estimate from the STEP 3.3 measurements, a protocol entry and the Owner's approval | Owner directions, 2026-10-18 (PHASE 3 depth review and its follow-up; the conditions of a later proposal from the Owner's depth instruction earlier that day) — consolidated | UD-61 |
| OD-P3-67 | No repeated cross-validation is run and no other fold partition is added to the main experiment matrix; the pinned five-fold Development CV and seed 42 are kept | Owner directions, 2026-10-18 (PHASE 3 depth review and its follow-up) | — |
| OD-P3-68 | The Optuna budget is not raised and DEC-042 and DEC-044 are not edited: the current preliminary expectation stays at most 20 trials and a 60-minute study window per model, pending the STEP 3.3 timing pilot and the Owner's explicit approval (OD-P3-6, OD-P3-30); DEC-042's 50 trials per model is the upper bound, not the current plan, and 250 trials is never presented as the planned budget; no hard wall-clock limit is claimed for a trial already running | Owner directions, 2026-10-18 (PHASE 3 depth review and its follow-up) — consolidated | UD-13 |
| OD-P3-69 | The search-space specification is completed in protocol version 1 without widening any DQ5 range or adding a dimension; each completion is presented with its proposal, basis, effect and verification status and stays proposed until the Owner approves it; the Owner confirmed on 2026-10-18 that the completions of OD-P3-71 are approved | Owner direction, 2026-10-18 (PHASE 3 depth review); the approval of the completions confirmed by the Owner on 2026-10-18 — interpreted (the approval status, Owner-confirmed) | UD-60 |
| OD-P3-70 | The train–validation AUC-gap analysis of U and T (UD-59) is accepted only on these terms: no added fit; no added persisted in-sample prediction vector; no fold model saved solely for it; computed only while an already-authorized run has the fitted fold model and only within that run's authorized scoring scope; gap_k = AUC_in(k) − AUC_oof(k), with AUC_in unweighted on the original outer fold-train rows from the fitted fold model (for boosters the F1 refit) and AUC_oof from the registered OOF predictions; the five gaps, their mean and sample SD, descriptive only, never used to select a model or change a registered choice; the inner-validation early-stopping score never recorded or reported as performance; unavailable → NOT AVAILABLE, never a refit or a wider scoring authorization. Not added: its computation conflicts with the existing run boundaries (UD-59); the Owner kept it BLOCKED under option (a) (OD-P3-72) | Owner direction, 2026-10-18 (PHASE 3 depth review, follow-up); the conflict finding — interpreted (UD-59) | UD-59 |
| OD-P3-71 | Search-space completions for protocol version 1, no registered range changed and no dimension added: RF `max_features` log-uniform on [0.02, 0.5]; RF `max_samples` uniform on [0.2, 1.0]; XGBoost `max_depth` integer uniform on [3, 10]; XGBoost `subsample` and `colsample_bytree` uniform on their ranges; LightGBM `min_child_samples` share log-uniform on its share range, converted as `ceil(share × n_fit_rows)` separately for the inner fit, the F1 refit and the STEP 3.8 refit, which does not necessarily make the LightGBM and sklearn leaf constraints equivalent under bagging; LightGBM `colsample_bytree` and `subsample` uniform on their ranges; RF `min_samples_leaf` kept as the registered float share, its interaction with bootstrap and `max_samples` documented, no exact multiplier or equivalence claimed; K for configurations A, B, C and X that reuse D's parameters: the top-K of the current configuration's eligible predictors by fold-train-only IV, never with validation-fold information; the actual number of WOE bins recorded when duplicate quantile edges give fewer than B, with no bin merging by project code and no unregistered selection step; every library behaviour these rely on UNVERIFIED until the STEP 3.2 checks | Owner direction, 2026-10-18 (PHASE 3 depth review, follow-up); the approval of these completions confirmed by the Owner on 2026-10-18 — interpreted (the approval status, Owner-confirmed) | UD-60 |
| OD-P3-72 | UD-59 is decided under option (a): the train–validation AUC-gap analysis stays BLOCKED and is not implemented; it is not part of protocol version 1, adds no runner work and no fold-job and leaves the Optuna budget unchanged; the Owner's reason: the existing U scoring gate and the separation of fitting and scoring do not permit the proposed calculation without changing the approved execution boundaries; the conflict recorded in UD-59 stands; for T1 of the STEP 3.0 contract UD-59 is decided by this row (the implementer's reading of T1). Alternatives considered and not chosen: (b) T only, with §11 item 1 amended so that the T fold-jobs compute AUC_in in memory and pass only the five values to the scorer, U NOT AVAILABLE; (c) U and T as in (b), which would also change the order set by OD-P3-41; (d) a predict-only step after the gates that loads the persisted fold models, which needs a new runner capability and conflicts with the term of OD-P3-70 that the gap is computed only while an already-authorized run has the fitted fold model. Any later change needs a new Owner decision | Owner decision, 2026-10-18 (option (a) of UD-59, with its reason); the alternatives as presented to the Owner by the implementer; the T1 reading is the implementer's — consolidated | UD-59 |

### 16.5 Decisions recorded at STEP 3.0 Pha 3 (2026-10-19)

Rows drafted at STEP 3.0 Pha 3. A row marked "recorded" restates an Owner decision taken earlier and adds no decision.
The implementer's wording takes effect only with protocol version 1 at AG-4 and changes no decision. Where a row
supersedes a status shown in §11 to §15, those sections stay as written (C3) and the row governs. Rows OD-P3-86 to
OD-P3-91 record the Owner decisions of 2026-10-19 taken before AG-4 (QD1 to QD7); under them rows OD-P3-77, OD-P3-78
and OD-P3-83 were revised before any commit. Rows OD-P3-92 to OD-P3-96 record the Owner decisions of 2026-10-19 on
UD-62 to UD-66 and supersede the open status of those items in rows OD-P3-86 and OD-P3-87.

| ID | Decision | Source | UD |
|---|---|---|---|
| OD-P3-73 | Recorded: with AG-2 the Owner approved this plan at SHA-256 `f9177ebd50617609578dc253fb3744676185f2b734a9e2c81ab603b0efa18a57`, including UD-55 (PHASE 3 closure gates, §12), UD-56 (PHASE 4 handoff structure, §13) and UD-57 (runner requirements, §11), as written in that file; the `[PROPOSED]` labels of §11, §12, §13 and §15 for these items stay as written and this row supersedes them. AG-2 conditions as granted: (1) the data, Holdout and protected-file boundaries and the locked decisions are kept; (2) nothing is changed beyond the scope AG-2 approved, and a finding that affects correctness, data safety, governance or reproducibility is reported before work continues; (3) the commit proposal covers the three Pha 1 files only, with paths, SHA-256, diff and check results, the hygiene test run by the Owner; (4) no automatic move to Pha 2. This row does not state whether the conditions were met. The AG-2 status record stays outside the repository until Pha 4, after AG-5 (Owner's option (b), 2026-10-19), unchanged at SHA-256 `fa61840a00b924428835233d35d1af4f5ff2f7c1dbdccb137dd45a44dbbfd6ab` | Owner's T2b declaration and AG-2 grant, 2026-10-18 (about 23:52 +07 by the session clock); option (b) for the status record in the AG-3 decision of 2026-10-19 | UD-55, UD-56, UD-57 |
| OD-P3-74 | Recorded: AG-3 approves the methodology note `pha2-r3/methodology-note-ud12.md`, SHA-256 `335a5719a233c13b057f21792d36a449d5fd9b1492436d240d6bc94bd762260a`, for that exact file, and the S7 outcome (OD-P3-23) unchanged. Owner choices: option (d) kept and labelled NOT USED IN PHASE 3, citing OD-P3-67; options (b), (c) and (e) kept and labelled NOT USED IN PHASE 3 (S7); options (a) and (f) unchanged; the confidence interval and comparison method DEC-026 asks for are registered in the PHASE 4 protocol under UD-24, DEC-026 not edited; SD_B stays the registered primary quantity; Δ̄ > SD_B stays a heuristic, not a significance test; the 38-comparison multiplicity example stays an illustration under its stated assumption; `[UNVERIFIED]` kept for every claim not checked against a full text or an original formula; no statistical method added and no PHASE 4 interval method chosen. UD-12 is closed by this row | Owner's AG-3 grant, 2026-10-19 (about 00:32 +07), recorded in the AG-3 record kept outside the repository (SHA-256 `ffaf3d0c56cbf54e41e4bf30128bf2c6d2a28069701bce7c21602c929fa95d32`) | UD-12 |
| OD-P3-75 | Recorded: AG-3 approves the UD-58 artifact specification `pha2-r3/ud58-artifact-specification.md`, SHA-256 `a4bba41b2f933a67b75f7945c959e2faaed1cb6688b1801cc832984aa81c2acc`, within the scope of that document: the column-to-predictor map for the five model families; the WOE tables with good and bad counts, IV and top-K selection for LR + WOE only; artifacts written only by the T and X runs; no added fit; the counts never published in reports, logs, console output or comparison outputs; a missing or invalid artifact makes only that model's analysis NOT AVAILABLE or BLOCKED; no claim that the specification was checked against DEC-003 | same as OD-P3-74 | UD-58 |
| OD-P3-76 | UD-58: the STEP 3.7 analysis of OD-P3-65 is deferred from protocol version 1. Deadline: before the STEP 3.7 contract the Owner decides whether the analysis is registered by a protocol amendment; the deadline is for that decision, not a commitment to run the analysis. BLOCKED condition: until that decision no UD-58 analysis is run or reported. The artifact requirement approved with AG-2 (§11 item 7) and the format approved at AG-3 (OD-P3-75) are kept: the T and X fold-jobs write the column-to-predictor map and, for LR + WOE, the WOE tables, with no added fit; no model is fitted or re-run only to create an artifact; the artifacts are never used to select, rank or carry a model. Reason: the scope of the roadmap and of DEC-003 for the analysis is not fully resolved (the DEC-003 consistency of UD-58 is NOT VERIFIED); DEC-003 is not claimed to forbid it permanently; the two r3 documents approved at AG-3 are kept unchanged and no document or evidence is removed | Owner decision of 2026-10-19 (resume of Pha 3), §4; option Q1-a chosen by the Owner on 2026-10-19 | UD-58 |
| OD-P3-77 | STEP 3.0 Pha 3 governance event under C5, two deviations kept distinct: P3-D1 — reading the key `threshold` of the DEC-060 evidence file, as OD-P3-54 and C5 provide, exposed a Development figure held inside that key; the work stopped and was reported; P3-D2 — the implementer put part of that figure into the search pattern of a command, so it is stored in the session transcript and the shell history. Status OPEN / UNDER OWNER REVIEW until closure criteria approved by the Owner are met; no claim of no impact; no inference of Holdout access; the figure and every part of it are never repeated. Evidence kept unchanged: the session transcript, the shell history, the Pha 3 stop report and the governance report; no wide search for copies; the key is not read again. History that existed before the event is recorded as existing history and does not start an endless chain of stops; from this policy on, every new detection follows the C5 rule. Nothing seen is used to change the design, a model selection or an experiment. No access to the Holdout or `data/sealed/`; no seal or unlock check granted by this row. Known: the key `threshold` holds a field with a Development figure, seen when the key was read; part of it was typed into a search pattern and is stored in the session transcript and the shell history; the independent review of the event found the record sufficient for Owner decisions but not for a claim of closure or of no impact. Unknown: whether any later wording was influenced by having seen the figure; this cannot be shown absent from the available evidence. Evidence limits: no wide scan of the repository or of personal history is authorized; the transcript and the shell history keep changing. Remediation in force: sensitive values are searched for by field name only, never by value or fragment; the key is not read again. Proposed closure conditions, for the Owner's decision (UD-67): this row accepted at AG-4; the Pha 4 independent review, within its permitted sources and searching by field name and key structure only, finds the field's content in no STEP 3.0 output, a search that cannot detect the value written without its field name; its traceability shows each protocol choice traced to a decision recorded before the exposure or to an Owner decision after it; the Owner decides closure | Owner decisions of 2026-10-19 (resume of Pha 3, §1; P3-D3, T7, UD-55/56/57, U approval and preflight); Pha 3 stop report (SHA-256 `b20ffb335a9e66bdc2b777a53a47daa284218ccea2c201b759b2b791b17564a9`); independent review of the incident in a fresh session (report SHA-256 `cbec777f442def28d328a8acebe42b5d4cebac56505e2400edfe953500d75212`) | — |
| OD-P3-78 | STEP 3.0 Pha 3 deviation P3-D3, separate from P3-D1 and P3-D2 and linked to them only in the incident record: during the Pha 3 preflight on 2026-10-19 the implementer ran `git status --porcelain` with no pathspec, outside the git table of the STEP 3.0 contract §F, at a point the table does not allow, on a scope that covers the repository decision record (OD-P3-42) and the four protected Owner files (OD-P3-49); the output named only the four protected files. Known scope: the repository's ignore rules ignore the content of `data/` but not its subdirectories, so a status without a pathspec can traverse the subdirectories of `data/` (Owner's terminal result, 2026-10-19). Unknown: which directories git traversed in that run; no evidence that Holdout content was read. Seal check NOT VERIFIED: the unlock log DEC-056 names, `docs/evidence/09-holdout-seal/unlock_log.json`, is outside the allowlist of the contract §F and was not read; any seal check follows OD-P3-89, and a reported `unlock_count = 0` would not show what the traversal touched. The output is not T2b evidence and is never used for T2b. T7 is FAIL for STEP 3.0 with this record: a compliance finding, not evidence of an effect on data; STEP 3.0 is not declared failed. Relation to AG-5: AG-5 needs T2a, T2b and T5 PASS and the Owner's acceptance of the review outcome and the closure text (contract §C; STEP 3.0 plan, Pha 4); the STEP 3.0 plan lists T7 among the Pha 4 checks and stops Pha 4 on an open material finding, and the contract keeps T8 BLOCKED while a material finding is open; whether P3-D3 is a material finding is evaluated by the Pha 4 independent review and decided by the Owner, and it is not declared non-material here. Known: the command, its output and the ignore rules stated above. Unknown: which directories the run traversed; whether the shell hook issued another git command; whether an earlier command of the session ran git without a pathspec. Evidence limits: no seal or unlock log in the allowlist; no repository-wide or transcript scan authorized. Remediation in force: only the git commands of the contract table, at their points, with exact paths; never a git command without a pathspec. Status OPEN. Proposed closure conditions, for the Owner's decision (UD-68): this row accepted at AG-4; the Pha 4 independent review finds, in the command records it may read, no further git command outside the table, and evaluates P3-D3 under T8; the result of any Owner-authorized seal check is recorded and is never the sole basis (OD-P3-89); the Owner decides at AG-5 | Owner decision of 2026-10-19 (P3-D3, T7, UD-55/56/57, U approval and preflight), §1 to §3; stop report 2 kept outside the repository (SHA-256 `bfd5dd17180a825ef147bf1a108adf0e260ab4fa2cd071dd2d545665caaf3756`) | — |
| OD-P3-79 | Configurations covered by the DEC-060 trigger (the rule registered in DEC-060, read from the key `threshold` under OD-P3-54: mean five-fold Development ROC-AUC ≥ 0.90): every final five-fold Development ROC-AUC result that is reported, compared or used in a decision, for the registered configurations U, T, CW, OS, US, X, A, B and C within each configuration's model scope; not the timing run, the pilot or a refit without a metric. Optuna trials: a trial whose result hits the trigger is flagged for investigation; the value passed to the sampler is unchanged; no trial or model is excluded permanently because of the trigger; a flagged result is not used to recognise success or to finalise a selection until the trigger is handled. The trigger starts an investigation; it is not a criterion for selecting or excluding a model and not a performance PASS/FAIL gate. If the investigation finds no leakage and no recorded defect, the result is considered again under the registered selection rule; if it finds one, the result is handled according to the evidence and the approved scope; nothing is excluded automatically for exceeding the threshold. DEC-054 and DEC-060 are not edited. C5 required this decision because the key does not define the configurations covered. The Owner's choice addresses the possible conflict recorded at the Pha 3 preflight; full reconciliation with DEC-054 and DEC-060 is not claimed: the hold until an investigation ends still delays the finalisation of a selection | Owner decision of 2026-10-19 (resume of Pha 3), §2; option Q2-a chosen by the Owner on 2026-10-19; Pha 3 stop report §2 (rule fields as read) | — |
| OD-P3-80 | Scope of a DEC-060 investigation: (1) feature and target leakage; (2) preprocessing, and its fit within the fold-train only; (3) table joins, labels and data timing; (4) the fold split, duplicates and dependence between rows; (5) metric correctness and result provenance; (6) recorded deviations directly related to the result. Rules: existing evidence first; a triggered result is BLOCKED for recognition of success until an investigation report and an Owner decision exist; no refit, tuning, model change, data change or Holdout opening by the implementer; the trigger never selects a model; any work that runs code or produces a new result needs its own permission. C5 required this decision because the key does not define the scope of the investigation; only the semantics recorded in the Pha 3 stop report are used | Owner decision of 2026-10-19 (resume of Pha 3), §3 | — |
| OD-P3-81 | Configuration X (D without `EXT_SOURCE_1`, `EXT_SOURCE_2` and `EXT_SOURCE_3`) stays in the matrix on the bases the Owner cited: directives A6 and D3, OD-P3-16 (EXT = D vs X, CMP-15 to CMP-19), OD-P3-64 (lineage verification in STEP 3.1, X subject to its success) and the approved matrix (§7). Difference with the roadmap: its PHASE 3 content, read once on 2026-10-19, names the 4 → 7 table ablation and no EXT_SOURCE ablation. DEC-003 is not claimed resolved by this row | Owner decision of 2026-10-19 (resume of Pha 3), §4; Pha 3 stop report §3 | — |
| OD-P3-82 | CW keeps explicit `sample_weight` for every model of the approved design (OD-P3-2, OD-P3-35): w_neg = 1, w_pos = n_neg / (4·n_pos); never a silent switch to `scale_pos_weight` or `class_weight`; the mechanisms are not claimed fully equivalent. Difference with the roadmap: its PHASE 3 content names `scale_pos_weight` among the imbalance experiments; the design uses one mechanism, explicit `sample_weight`, for all five models, LR, LR + WOE and RF included. No source in the allowlist of the contract §F mandates another mechanism (checked 2026-10-19: none in this plan, the STEP 3.0 contract and plan or the analysis drafts; the design draft forbids the switch). No library behaviour checked in STEP 3.0 | Owner decision of 2026-10-19 (resume of Pha 3), §5; Pha 3 stop report §3 | UD-06 |
| OD-P3-83 | `best_params.json` is a required expected output of STEP 3.4; protocol version 1 defines its schema and fields, its data source, its links to the model, the configuration and the trial record, and its version and hash rule; it carries no unnecessary sensitive Development figure (the schema of protocol §21.6 carries no metric value and no row or class count, pending UD-66); it never replaces the trial log, the T record or the run manifest; it is not created in STEP 3.0. The roadmap's PHASE 3 outputs list `best_params.json` | Owner decision of 2026-10-19 (resume of Pha 3), §6; Pha 3 stop report §3 | — |
| OD-P3-84 | UD-48 decided under option (a): for each STEP 3.8 refit and its re-run, the predictions on the Development rows in `splits.json` order are held in memory by the orchestrating parent only and never written as a file or artifact; evidence per refit: configuration hash, seed values, rounds, SHA-256 of the fitted content of both runs, the hashes of both prediction vectors, the largest absolute prediction difference and the status; no in-sample metric is computed; UD-48 is never used to bypass or change UD-59 (OD-P3-72). Not complete: the comparison tolerance stays open under UD-47, and the STEP 3.8 contract restates this row; nothing is executed in STEP 3.0 | Owner decision of 2026-10-19 (resume of Pha 3), §7 | UD-48 |
| OD-P3-85 | When the comparison of OD-P3-41 between the U scoring-run hashes and the timing-run hashes is BLOCKED, the scoring approval recorded under OD-P3-46 before that comparison no longer authorises scoring; the predictions stay unscored as OD-P3-41 requires; any further step, including scoring the kept predictions, needs a new `OD-P3-n` row with an explicit Owner-approval status, made after the Owner has reviewed the evidence; OD-P3-41 and OD-P3-46 are unchanged; no new approval exists at the date of this row | Owner decision of 2026-10-19 (P3-D3, T7, UD-55/56/57, U approval and preflight), §5, option (i) | UD-30, UD-35 |
| OD-P3-86 | Principles for the implementation details of protocol version 1: (1) only continuous numeric predictors are standardised; binary 0/1 columns, namely missing indicators, one-hot columns and binary 0/1 predictors, are not; (2) every learned preprocessing step is fitted only within the applicable training partition; (3) prediction vectors are compared through a deterministic canonicalisation and hash that fixes the treatment of `-0.0` and `0.0`, the element order, the dtype, the serialisation and the hash algorithm; (4) PHASE 3 metrics are restricted to the approved ones; (5) results of different protocol versions are never mixed silently; (6) `best_params.json` carries an explicit status for a trial held pending a DEC-060 investigation. The `[PROTOCOL]` label is not an approval: each implementation detail of protocol version 1 is listed in protocol §27.2 with its source, rationale, effect and status, and is approved or amended by name at AG-4 (UD-66). A detail that could change model results, evaluation, approval validity or reproducibility and has no authoritative source is recorded as OWNER DECISION REQUIRED and is not decided by the implementer: UD-63 (binary 0/1 predictors), UD-64 (unit of the Brier score and the log loss), UD-65 (fixed settings of the LR step of LR + WOE) | Owner decision of 2026-10-19 before AG-4, QD1 | UD-63, UD-64, UD-65, UD-66 |
| OD-P3-87 | U settings: (1) the early stopping of the U boosters, F1 with N_max, is part of U's approved definition (plan §5, STEP 3.3; plan §8) and is not imported from T; (2) LR + WOE in U at B = 10, K = all and C = 1.0, confirmed by the U definition recorded as an Owner decision of 2026-10-17 in the revision-19 step draft §5.9 (identity checked against `execution-plan-step-3-0.md` §8), which OD-P3-21 restates in part; (3) U shares the seed, the folds, the preprocessing and the execution settings of every configuration, and no tuning is applied to it; (4) the LightGBM `n_fit_rows` of OD-P3-71 is the number of rows actually supplied to the fit, after OS or US resampling where it applies, the same rule for the inner fit, the F1 refit and the STEP 3.8 refit. Not settled, OWNER DECISION REQUIRED (UD-62): which value U takes for each fixed setting that is not a tuned parameter, in particular the RF `n_estimators` (registered 500) and the LR `max_iter` (registered 2000): OD-P3-21 sets library defaults for the tuned parameters only, while the S1 reading approved as design with OD-P3-22 (step draft §4.1) states that U's RF has the library default of 100 trees | Owner decision of 2026-10-19 before AG-4, QD2; the sources named in the row | UD-62 |
| OD-P3-88 | UD-17 and UD-50 keep their registered questions (§15); the added scope is accepted in principle and recorded with its source: UD-17 adds whether the LightGBM seed also drives the row sample used to build histogram bins (S8 check 5; revision-19 step draft §4.2); UD-50 adds the `timeout` semantics of `study.optimize` and stopping a study by a callback (protocol §11). The new open items of protocol version 1 receive the new codes UD-62 to UD-68, checked unused on 2026-10-19 | Owner decision of 2026-10-19 before AG-4, QD3 | UD-17, UD-50 |
| OD-P3-89 | Holdout seal check: handled by the Owner through an explicitly authorized procedure only; the implementer does not access `docs/evidence/09-holdout-seal/unlock_log.json` or any source outside the applicable allowlist; the seal status stays NOT VERIFIED until valid evidence is supplied and recorded; a reported `unlock_count = 0` is not proof that the `git status --porcelain` of P3-D3 did not traverse `data/sealed/`, and P3-D3 is never closed on the seal count alone; a seal-check requirement for a later STEP is introduced only through that STEP's authorized contract process | Owner decision of 2026-10-19 before AG-4, QD4 | — |
| OD-P3-90 | Execution controls written into protocol version 1: (1) the U scoring launcher checks the approval record before its first fold-job and the scorer checks it again before any metric; (2) a BLOCKED approval or hash state prevents U scoring; (3) a T whose selected trial is flagged under DEC-060 is HELD, and while any T is HELD or a triggered result is BLOCKED for recognition of success, STEP 3.5 and STEP 3.6 do not start; (4) the trial-log location as the approved scope supports it, the file name and format pending UD-66 | Owner decision of 2026-10-19 before AG-4, QD6 | UD-66 |
| OD-P3-91 | Sources of the Pha 4 independent review, which is carried out in a session other than the protocol-authoring session: the revised protocol, this plan and the STEP 3.0 contract and plan; the AG-3 documents (OD-P3-74, OD-P3-75); the revision-19 drafts, after their SHA-256 values are checked against `execution-plan-step-3-0.md` §8; the Desktop copy of the decision record, after its SHA-256 check (OD-P3-45); the Pha 3 incident and stop reports. Never: the four protected Owner files, the DEC-060 `threshold` value, the Holdout, or a source outside the applicable allowlist. The review separates facts verified against a source from statements copied from a draft | Owner decision of 2026-10-19 before AG-4, QD7 | — |
| OD-P3-92 | UD-62 decided, option (b): U uses every fixed setting of protocol §10.1 to §10.5 as registered, RF `n_estimators=500` and LR `max_iter=2000` included; only the parameters registered for tuning (protocol §10.6) differ between U and T, set in U to the library defaults of the pinned versions, with LR + WOE at B = 10, K = all and C = 1.0 (OD-P3-87); one exception, already approved and kept: the booster `learning_rate` at the library default (§10; CMP-04, CMP-05); the boosters' early stopping (F1, N_max, r = 100, AUC only) unchanged; U is not described as using a library default where the registered configuration sets a value | Owner decision of 2026-10-19 on UD-62 to UD-66 | UD-62 |
| OD-P3-93 | UD-63 decided, option (b) with option (a) as a conditional fallback: a numeric predictor is a binary 0/1 predictor, kept unscaled in the LR branch, when the frozen contract identifies it explicitly and reliably as binary, as recorded at STEP 3.1; if the contract does not, it is binary in fold k when its non-missing values in the fold-train are exclusively 0 and 1, decided from the fold-train only, never from validation or Holdout rows. Limitation, recorded before STEP 3.2: under the fallback a predictor can be binary in one fold and not in another, and is then scaled in some folds only; the classification is recorded per fold. BLOCKED, Owner decision required (UD-63): under the fallback, a predictor whose non-missing values in the fold-train are all 0, all 1 or absent | same | UD-63 |
| OD-P3-94 | UD-64 decided, option (a): the Brier score and the log loss are computed separately for each of the five outer folds from that fold's uncalibrated OOF probabilities and reported as the five values and their mean; descriptive in PHASE 3 and never a model-selection criterion; the pooled-OOF ROC-AUC is not reported, no approved decision requiring it | same | UD-64 |
| OD-P3-95 | UD-65 decided, option (a): the LR step of LR + WOE uses the registered LR settings of protocol §10.1 (`penalty` unset, `l1_ratio=0.0`, `solver='lbfgs'`, `max_iter=2000`, `tol=1e-4`, `fit_intercept=True`, `class_weight=None`), its `C` tuned as registered; no other solver, regularisation, tolerance, intercept or iteration limit without an Owner approval | same | UD-65 |
| OD-P3-96 | UD-66 is not a blanket approval: the status of each of the 13 details of protocol §27.2 is recorded there; the Owner's decisions settle items 3, 4 and 7 (OD-P3-92, OD-P3-94, OD-P3-95) and item 2 conditionally (OD-P3-93); items 1, 5, 6 and 8 to 13 await the Owner's approval of their exact text at AG-4. Safeguards required by the Owner and written into protocol version 1: prediction hashes with a deterministic row order, a fixed dtype and byte form, `-0.0` written as `0.0`, a defined SHA-256 input, NaN and infinite values rejected, and a row-count or row-identity mismatch BLOCKED and never read as a prediction difference; a missing, ambiguous, stale or hash-mismatched approval fails closed, the check never relies on finding a word in a text file, the first U scoring run validates the approval before any fold-job and before scoring, and a BLOCKED hash comparison ends the scoring approval of that run; a flagged Optuna trial stays under the investigation procedure, the threshold is not a model-selection criterion, a held trial has a machine-readable status, and STEP 3.5 and STEP 3.6 do not start while a required decision or investigation is BLOCKED. No model code is written or run in STEP 3.0 | same | UD-66 |
| OD-P3-97 | AG-4 granted for protocol version 1, file SHA-256 `f72eb4d88c91bc5956bebccb9b8c270c95b82db45bf52399c976daeb9ccd775d`, after the Owner's T2b PASS at Pha 3 (`docs/quyet-dinh-da-chot.md`, SHA-256 `84b499b695ad90fb0952798cce3894bc2f62310d68ca29214106661ec8b844e8`, computed by the Owner). Status of the items of protocol §27.2 (UD-66): items 1, 5 and 8 to 13 APPROVED, items 8 and 9 with their registered definition and fail-closed behaviour; item 2 CONDITIONALLY APPROVED, the three UD-63 cases open; items 3, 4 and 7 approved through OD-P3-95, OD-P3-92 and OD-P3-94; item 6 APPROVED WITH VERIFICATION GATE, the library behaviour NOT VERIFIED until STEP 3.2 (UD-50). The learning-rate exception of U is kept as registered: U at the library default, T at 0.05, so CMP-04 and CMP-05 combine the tuning effect with the learning-rate change; the default values 0.3 and 0.1 stated in the drafts are NOT VERIFIED. UD-63: a numeric predictor whose non-missing values in the fold-train are all 0, one whose non-missing values are all 1, and one with no non-missing value stay open whichever rule applies, never decided from validation or Holdout rows; the STEP 3.2 contract is BLOCKED until each case is decided and recorded, which widens the BLOCKED scope of OD-P3-93 as protocol §6.2 and §25 state. Open items allowed at AG-4, each with its deadline and BLOCKED condition in protocol §25: UD-13 to UD-17, UD-47, UD-50, UD-58 (the analysis decision), UD-60, UD-63 (the three cases), UD-67, UD-68, and UD-23, UD-24, UD-25, UD-28 and UD-61 owned by later STEPs or PHASEs. AG-4 is not a commit approval, does not close C5 or P3-D3, does not grant AG-5 and does not start STEP 3.1; T5 stays BLOCKED until the protocol commit is confirmed; C5 and P3-D3 stay OPEN, T7 FAIL and the seal status NOT VERIFIED | Owner's T2b declaration and AG-4 grant, 2026-10-19 (about 21:04 +07 by the session clock); AG-4 record kept outside the repository | UD-66, UD-63 |

### 16.6 Decisions recorded at STEP 3.0 Pha 4 (2026-10-19 and 2026-10-20)

Rows drafted at STEP 3.0 Pha 4, after the independent review of protocol version 1
(`plans/reports/code-review-20261019-step-3-0-protocol-v1-report.md`, its first 156 lines, SHA-256
`d06915354df08c3327fc37f5dbaebf17acc8ccc0fcc73ff36f2fcc99d842fb03`, verdict PASS WITH CONDITIONS), and after the
re-checks appended to that report. The implementer's wording takes effect only with the Owner's approval
of the protocol version it accompanies (UD-72) and changes no decision.

| ID | Decision | Source | UD |
|---|---|---|---|
| OD-P3-98 | Protocol version 2, an amendment of version 1 after its independent review. (QD-A, review finding F-01) Stage 2 of the timing run must be complete before the budget proposal, the S1 lock and the U scoring approval, restoring the step draft's "the budget proposal therefore waits for stage 2"; a missing timing-run hash for any required U job makes `hash_comparison` BLOCKED, never EQUAL on the hashes that exist. (QD-B, finding F-02) Every run-time DEC-060 check applies the rule registered in protocol §18.1, the mean ROC-AUC over the five Development folds, `>=`, 0.90, and never opens, parses, reads or searches the evidence file or its key `threshold`; where a STEP contract requires the source to be shown unchanged, only the SHA-256 of the file's bytes is compared, as that contract allows. (QD-D) Review items N-01, N-03, N-04, N-06, N-07 (i), N-08 and N-12 corrected in version 2 without changing an approved decision; N-09 and N-10 recorded as pending Owner decisions (UD-69, UD-70); N-11 proposed for the STEP 3.1 and STEP 3.2 contracts (UD-71), authorizing no fit; N-02 left to the UD-63 amendment, N-05 to the STEP 3.4 contract and N-07 (ii) to the registration of the UD-58 analysis. Version 2 is not approved by this row: its approval, carrying the SHA-256 of the file, follows a targeted independent re-check (UD-72), and version 1 stays the version in force until then. The three UD-63 cases stay open and the STEP 3.2 contract BLOCKED; the AG-4 decisions are unchanged | Owner decisions of 2026-10-19 on the independent review (QD-A, QD-B, QD-D) | UD-69, UD-70, UD-71, UD-72 |
| OD-P3-99 | P3-D3 kept MATERIAL by the Owner, as the independent review classified it (finding F-03); which directories the `git status --porcelain` without a pathspec traversed cannot be re-established with certainty. Seal check run by the Owner on 2026-10-19 under OD-P3-89: `unlock_count = 0`, `events = 0`, and `git diff --quiet HEAD -- docs/evidence/09-holdout-seal/unlock_log.json` exit 0; these show the present state of the unlock log within that check and do not show whether the earlier command traversed `data/sealed/`. A record for the Owner's consideration of accepting the residual risk at AG-5 is prepared outside the repository. P3-D3 is not closed, not lowered to NON-MATERIAL and not declared without effect; T7 stays FAIL; C5 and P3-D3 stay OPEN; T8 stays BLOCKED while P3-D3 is an open material finding | Owner decision of 2026-10-19 on the independent review (QD-C); the Owner's terminal results of that day | UD-68 |
| OD-P3-100 | Targeted independent re-check of protocol version 2 (SHA-256 `da8b6ae359efa3166ea28985fd2528f8ea981468602a7fa5d9a7996cc3e45572`) by a fresh session, appended as an addendum to the review report (`plans/reports/code-review-20261019-step-3-0-protocol-v1-report.md`, lines 158 to 299; the whole file of 299 lines SHA-256 `d6a713e18292f915b4a9f545e3031f908127d183325360c9b4380f9cabdf063a`, its first 156 lines still `d06915354df08c3327fc37f5dbaebf17acc8ccc0fcc73ff36f2fcc99d842fb03`): verdict PASS WITH CONDITIONS; F-01 and F-02 resolved; no new MATERIAL finding; eight NON-MATERIAL findings R-01 to R-08; F-03 left to the Owner at AG-5. Owner decisions on the re-check: (1) a `RUN: <run_id>` approval may follow a BLOCKED comparison only when every per-job reason is `hash-differs` or the comparison is BLOCKED under protocol §19.10 item 6; a missing timing or scoring hash, a U scoring job BLOCKED under §9.4 or a row-identity mismatch is never overridden, that run is never scored, and any later scoring is a new run with a new `run_id` under a new approval; (2) R-01 to R-08 are settled in protocol version 3 before any approval row, followed by a targeted independent re-check of the changes from version 2; (3) a citation of the review report gives its line count with the SHA-256; (4) the heading and introduction of §16.6 stay, as in §16.5. Version 2 is superseded before approval: it is never approved, committed or in force, and version 1 stays the version in force. T8 stays BLOCKED while P3-D3 is an open material finding; C5 and P3-D3 stay OPEN; T7 stays FAIL | Owner decisions of 2026-10-19 on the re-check of version 2 (between 23:06 and 23:11 +07 by the session clock); the re-check addendum | UD-72 |
| OD-P3-101 | Protocol version 3, an amendment of version 2 after its re-check (OD-P3-100), replacing it before approval. (R-01) Protocol §19.10 items 2, 4 and 5 restrict a `RUN: <run_id>` approval as OD-P3-100 (1) decides, and item 6 gives the reason `cross-version-change`. (R-04) The label of option (d) in §16 item 2 is the methodology note's label verbatim, with the open item UD-73 listed in §25. (R-05) The §14 paragraph on optimism is labelled [PROTOCOL; UD-72], and §27.2 lists it and the §16 label. (R-06) §19.10 item 4 names the stage-2 evidence: a status recording completion and a timing record for each of the 40 stage-2 fold-jobs. (R-07) §19.10 item 6 adds the WOE branch of §7 and the early-stopping rules of §9 to what enters a U job. (R-08) The commit id is removed from the document-control row "Written", and the Owner decision labels are written QD-A to QD-D. (R-02) In the STEP 3.3 gates of §5 and in OD-P3-54, "the DEC-060 check run from its registered source" means the rule registered in protocol §18.1; no run-time step opens, parses, reads or searches the evidence file. (R-03) Test W-T13 of protocol §7 extends the list W-T1 to W-T12 of the STEP 3.2 outputs of §5, OD-P3-20 and OD-P3-36; the STEP 3.2 contract follows the protocol list. Version 3 is not approved by this row: its approval, carrying the SHA-256 of the file, follows a targeted independent re-check of the changes from version 2 (UD-72), and version 1 stays the version in force until then. The three UD-63 cases stay open and the STEP 3.2 contract BLOCKED; the AG-4 decisions and OD-P3-98 are unchanged | Owner decisions of 2026-10-19 on the re-check (OD-P3-100) | UD-72, UD-73 |
| OD-P3-102 | Second targeted independent re-check, of protocol version 3 (SHA-256 `605ffa35e803fdfe026f24c115356b257e2ae1f060f5c94e71e51a708dd8d892`), by a fresh session, appended as a second addendum to the review report (`plans/reports/code-review-20261019-step-3-0-protocol-v1-report.md`, lines 300 to 448; the file of 448 lines SHA-256 `849e2f13c11de13a36626c823e8b0ca882cfc1bf9f290bfa93b014b178d2fa00`, its first 299 lines `d6a713e18292f915b4a9f545e3031f908127d183325360c9b4380f9cabdf063a`, its first 156 lines `d06915354df08c3327fc37f5dbaebf17acc8ccc0fcc73ff36f2fcc99d842fb03`): verdict PASS WITH CONDITIONS; R-01 to R-08 resolved; no new MATERIAL finding; three NON-MATERIAL findings S-01 to S-03; F-03 the only open MATERIAL finding, left to the Owner at AG-5. The reviewing session reported two deviations from its source list: a line count that included three files outside the list, and a directory listing that showed one file name under `rev19/`; no content of those files was read or used, and no protected or forbidden path was touched. The Owner confirmed in the chat on 2026-10-19 at 23:21 +07 by the session clock that OD-P3-100 (1) to (4) state the Owner's decisions; OD-P3-100 (2) is read as the Owner chose: R-01 and R-04 to R-08 in the protocol, R-02 and R-03 in the decision record (OD-P3-101). Owner decisions on the second re-check: (1) a non-overridable reason (`missing-timing-hash`, `missing-scoring-hash` with a U scoring job BLOCKED under §9.4 included, `row-identity-mismatch`) is never overridden, whether or not the comparison is also BLOCKED under protocol §19.10 item 6, and `cross-version-change` is recorded beside other reasons, never instead of one; (2) S-01 and S-03 are settled in protocol version 4, followed by a targeted independent re-check of the changes from version 3; if that re-check finds only NON-MATERIAL findings, they are recorded in the approval row and no version 5 is made for them; a MATERIAL finding goes to the Owner; (3) S-02: the approval row cites the review report by its total line count and SHA-256 and names the hashes of its earlier parts with their line counts (OD-P3-100 (3)). Version 3 is superseded before approval: it is never approved, committed or in force, and version 1 stays the version in force. T8 stays BLOCKED by F-03 only; C5 and P3-D3 stay OPEN; T7 stays FAIL | Owner decisions of 2026-10-19 on the second re-check (between 23:40 and 23:43 +07 by the session clock); the Owner's confirmation of 23:21 +07; the second re-check addendum | UD-72 |
| OD-P3-103 | Protocol version 4, an amendment of version 3 after its re-check (OD-P3-102), replacing it before approval. (S-01) Protocol §19.10 item 5 records an outcome for each of the 25 U jobs, a job carrying every reason that applies, lists the five reason codes in one place and names `hash-differs` and `cross-version-change` as the only overridable reasons; item 6 records `cross-version-change` beside any other reason; item 4 step 9 makes the check of a `RUN: <run_id>` approval positive: it fails when the caller is the launcher, the named run is not the run under check, the manifest does not record BLOCKED or lacks an outcome for any of the 25 jobs, a recorded reason is not overridable, or the check cannot establish that the approval row was committed after the BLOCKED comparison, by the means the STEP 3.3 contract fixes with the routine's tests. (S-03) The text says "added after version 1 (§28)" in §7 and §9.4; §27.1 uses one label style; UD-73 moves to the first table of §25 with the evidence allowed; the §27.2 introduction names UD-72 for items 14 onward. The version-2 approval path stated in OD-P3-98 lapsed with OD-P3-100, and the version-3 approval path stated in OD-P3-101 lapses with this row. Version 4 is not approved by this row: its approval, carrying the SHA-256 of the file, follows the targeted independent re-check of the changes from version 3 (UD-72), and version 1 stays the version in force until then. The three UD-63 cases stay open and the STEP 3.2 contract BLOCKED; the AG-4 decisions and the rows OD-P3-98 to OD-P3-101 are otherwise unchanged | Owner decisions of 2026-10-19 on the second re-check (OD-P3-102) | UD-72 |
| OD-P3-104 | Protocol version 4 approved by the Owner (UD-72): file SHA-256 `d7fdef97a8d26084ae0fd760481760ecb81e08b14d4c4ace28ef43d8bc0d96e4`, 1 397 lines, after the third targeted independent re-check, appended to the review report (`plans/reports/code-review-20261019-step-3-0-protocol-v1-report.md`, Addendum 3 at lines 450 to 604; the file of 604 lines SHA-256 `6c8c77d972af66ed1dab139f1c1b4be907404af85fb71b541e28da212ffa070c`; its first 448 lines `849e2f13c11de13a36626c823e8b0ca882cfc1bf9f290bfa93b014b178d2fa00`, first 299 lines `d6a713e18292f915b4a9f545e3031f908127d183325360c9b4380f9cabdf063a`, first 156 lines `d06915354df08c3327fc37f5dbaebf17acc8ccc0fcc73ff36f2fcc99d842fb03`; Addendum 1 at lines 158 to 299, Addendum 2 at lines 301 to 448): verdict PASS WITH CONDITIONS; S-01 to S-03 resolved; no new MATERIAL finding; four NON-MATERIAL findings T-01 to T-04, recorded here under OD-P3-102 (2), so no version 5 is made for them. Protocol §27.2 items 14 to 24 are approved as written in version 4; items 1 to 13 keep their AG-4 status (OD-P3-97). Readings in force until the next protocol amendment states them: (T-01) in protocol §19.10 item 2, "committed before the run" applies to a `RUN: NEXT` approval; a `RUN: <run_id>` approval is committed after the BLOCKED comparison of the run it names, as item 5 and item 4 step 9 state; (T-02) OD-P3-102 (1) fixes the reading of OD-P3-100 (1): a non-overridable reason is never overridden, whether or not item 6 applies; (T-03) Addendum 2 is cited as lines 301 to 448, correcting the range in OD-P3-102; (T-04) the conditions of item 4 step 9 for a `RUN: <run_id>` approval (§27.2 item 24) are approved by this row, not by AG-4. The wording of T-01 and T-04 is corrected in the next protocol amendment, the UD-63 amendment required before the STEP 3.2 contract. Carried to the STEP 3.3 contract, with the tests of the approval check: the `RUN: NEXT` branch of item 4 step 9 requires the manifest of the run under check to record `EQUAL`; the record form of a job whose pair is equal while item 6 applies; the coincidence cases (a non-overridable reason beside `cross-version-change`; an outcome missing for a job). The reviewing session reported that it wrote a diff output to its own scratchpad outside the repository and re-ran one search with the system `grep`; no forbidden or protected path was touched. The Owner declared T2b PASS at Pha 4: the SHA-256 of `docs/quyet-dinh-da-chot.md` computed by the Owner, `84b499b695ad90fb0952798cce3894bc2f62310d68ca29214106661ec8b844e8`, equals that of the Desktop copy. The Owner's repeated check `git diff --quiet HEAD -- docs/evidence/09-holdout-seal/unlock_log.json` returned exit 0 on 2026-10-20; it shows the present state of the log only (OD-P3-99). This row is not a commit approval: version 4 is in force only after the Owner's commit, its T5 check and its version-register row (C2), and version 1 stays in force until then. C5 and P3-D3 stay OPEN, T7 FAIL and T8 BLOCKED while P3-D3 is an open material finding; AG-5 is not granted; the three UD-63 cases stay open and the STEP 3.2 contract BLOCKED | Owner decisions of 2026-10-20 on the third re-check (between 13:33 and 13:47 +07 by the session clock); the Owner's T2b declaration of that day; the third re-check addendum | UD-72, UD-63 |
| OD-P3-105 | UD-67 decided: the C5 event (OD-P3-77) is closed on conditions. The Development figure exposed at STEP 3.0 Pha 3 is never used for any choice, threshold, comparison or report and is never reproduced; every run-time DEC-060 check applies the rule registered in protocol §18.1 and never opens, parses, reads or searches its source (OD-P3-98, protocol version 4, commit `42b080e39ebba114bed1104bac413bcdab994fd9`); the event, its handling and its independent review are stated in the PHASE 3 report and in the limitations of the thesis. The deviations P3-D1 and P3-D2 stay recorded. Evidence: the C5 incident report and its independent review, kept outside the repository (SHA-256 `75d7b5428536fe6f6438bb77edff215c860d100a97e771ba61db115cd1eb4892` and `cbec777f442def28d328a8acebe42b5d4cebac56505e2400edfe953500d75212`), and the independent review of the protocol with its three re-checks (OD-P3-104) | Owner decision of 2026-10-20 (between 13:49 and 13:53 +07 by the session clock) | UD-67 |
| OD-P3-106 | UD-68 decided: P3-D3 (OD-P3-78, OD-P3-99) is closed as a MATERIAL deviation with an accepted residual risk, on conditions. Known: one `git status --porcelain` without a pathspec ran at STEP 3.0 Pha 3, and its output named only the four protected Owner files and no name under `data/` (stop report 2, SHA-256 `bfd5dd17180a825ef147bf1a108adf0e260ab4fa2cd071dd2d545665caaf3756`); the unlock log records no event and equals its committed version (the Owner's checks of 2026-10-19 and 2026-10-20). Not knowable: which directories that command traversed, `data/sealed/` included. Conditions: the residual risk is stated in the PHASE 3 report and in the limitations of the thesis; T7 stays FAIL in the STEP 3.0 record; the remediation stays in force (git commands only from the contract table of each STEP, on exact paths). With F-03 dispositioned by this row, the review report holds no open MATERIAL finding (T8). Record kept outside the repository: the residual-risk record, SHA-256 `4f7b6ba334ea214b6069036f49aca0d47939c5ff5c0c8c752701b3f6dcf63f17` | Owner decision of 2026-10-20 (between 13:49 and 13:53 +07 by the session clock) | UD-68 |

## 17. Protocol version register

| Version | Commit | SHA-256 of `protocol-phase-3.md` in that commit | Created by | Date |
|---|---|---|---|---|
| 1 | `5837e7858062669133359dd9b5db04c257b7a137` | `f72eb4d88c91bc5956bebccb9b8c270c95b82db45bf52399c976daeb9ccd775d` | OD-P3-97 | 2026-10-19: AG-4 and the Owner's commit, by the session clock; the commit date is not read from git |
| 4 | `42b080e39ebba114bed1104bac413bcdab994fd9` | `d7fdef97a8d26084ae0fd760481760ecb81e08b14d4c4ace28ef43d8bc0d96e4` | OD-P3-103 (amendment); OD-P3-104 (approval) | 2026-10-20: the Owner's approval and commit, by the session clock; versions 2 and 3 were never committed (OD-P3-100, OD-P3-102); the commit date is not read from git |

## 18. Schedule note (not binding)

Planning windows (targets, not commitments): from 17 Oct, STEP 3.0 and 3.1 (1–1.5 working days each); then 3.2
(2.5–3 days) and 3.3 (1 day plus measured compute); after the budget lock, 3.4–3.8 re-planned from measured times. Every
Owner gate wait consumes buffer. When late, the implementer drops no model, fold, configuration or ablation; the slip
and its cause are reported with options and the Owner decides. The graduation deadline is approximately 2026-12-27 and
the mid-November final-model target is at risk. Data-protection, leakage, reproducibility, validation and Holdout
controls are not shortened to recover time; if the schedule slips, a minimal FastAPI → Next.js scope proposal is
prepared for the Owner before any feature is reduced.
