# STEP 2.8 Execution Contract — data-quality validation, leakage audit, leakage threshold and frozen contract

**Status:** `[CP5 COMPLETE — commits a2a1dcb, a302301, d3043fc, cb9d98d, 22481c6, 694b7be; closure recorded in the journal]`
**Execution plan:** [`execution-plan-step-2-8.md`](execution-plan-step-2-8.md)
**PHASE plan:** [`execution-plan-phase-2.md`](execution-plan-phase-2.md) §STEP 2.8
**Baseline:** `HEAD = origin/main = 2c9f0a1` (STEP 2.7 closure) · tag `phase1-closed` → `5ef25a0` · `pytest` 352 passed
**Governing decisions:** DEC-008, DEC-017, DEC-020, DEC-023, DEC-028, DEC-029, DEC-030, DEC-039, DEC-041, DEC-043,
DEC-045, DEC-050, DEC-051, DEC-052, DEC-053, DEC-054, DEC-055, DEC-056, DEC-057, DEC-058

---

## Document control

| Item | Value |
|---|---|
| Language | English — project convention from STEP 1.6 onward; DEC entries stay Vietnamese, the registry language (DEC-059 item 3; STEP 2.2 contract) |
| Source of the rules | STEP 2.8 brainstorm and Owner reviews, 2026-10-05: OD28-01 to OD28-13, the resolutions B1–B4 and 4a–4e (cited as OD28-n, B-n, 4x) |
| Decisions created | Exactly one DEC, the leakage-threshold DEC, and only after CP4 and CP5 (§N). No other DEC |
| Labels | `[OWNER-DECIDED]` · `[OWNER DECISION REQUIRED — B4]` · `[OBSERVED]` · `[DERIVED]` |

## Provenance notes

| # | Note |
|---|---|
| P1 | PHASE 2 plan §STEP 2.8: objective "data-quality report on Development; complete audit records; leakage warning threshold; frozen contract"; files `scripts/audit_features.py` and `src/pipeline/leakage_baseline.py` (only if a baseline is needed); evidence 15 and `docs/15`. OD28-06 moves the frozen contract to a new path (§F); the PHASE 2 plan's "frozen `artifacts/feature_contract.json`" is superseded by that decision and the plan is not edited |
| P2 | DEC-030: an abnormally high AUC must be investigated for leakage before it counts as success; the 7-table threshold is set in PHASE 2 "after an empirical baseline and data-quality evidence". DEC-054: decided at STEP 2.8; any baseline uses Development only (OOF/CV), a fixed configuration, no tuning, no model selection, no Holdout, no SHAP; the threshold is never a model-selection criterion |
| P3 | Inputs: the Development feature table `data/processed/feature_table.parquet` (246,008 × 508, SHA-256 `d6ed122a…`) and the STEP 2.7 draft contract `artifacts/feature_contract.json`, SHA-256 `7e323c5fe4a662b10032462ec59a3b3e1da6a82b4e1dc9d1047d3e237f5fe5be`, both recorded in evidence 14 |
| P4 | Evidence 06 holds 80 assessments for the seven tables: OUTCOME 35 `NOT_ASSESSABLE`, 5 `SIGNAL_NOT_EXCLUDED`; AVAILABILITY 30 `NOT_ASSESSABLE`, 7 `NO_SIGNAL_OBSERVED`, 3 `SIGNAL_NOT_EXCLUDED` `[OBSERVED]`. The 19 audit records of evidence 10–13 cover the 4 social-circle columns and `EXT_SOURCE_1/2/3` (P7/W7, STEP 2.3) and 12 bureau and bureau_balance features |
| P5 | Work handed to STEP 2.8 by earlier contracts: the six descriptive observations of STEP 2.3 P6; eligibility (DEC-054, DEC-058); CS-09 and the other `NOT_ASSESSABLE` items (STEP 2.5); the bureau_balance month-row `SIGNAL_NOT_EXCLUDED` at block level (STEP 2.4); the threshold (STEP 2.7 §M); review finding F-04 of STEP 2.7 |
| P6 | Folds: `artifacts/splits.json` holds the Development membership with 5 folds (`StratifiedKFold`, seed 42, stratified on `TARGET`); `splits.load_development()` returns the `fold` column. STEP 2.8 creates no fold |
| P7 | The regression parser reads determinism summaries only as `G\d+` (`regression.DETERMINISM_SUMMARY`); STEP 2.7 prints `A15.1` (finding A15.1). The builds of STEP 2.4, 2.5 PREV, 2.5 INST and 2.6 stop when the governance counts differ from 59 · 11 · 8; the STEP 2.7 build stops at its preconditions and its A0 gate fails `[OBSERVED]` |
| P8 | Historical validators rerun by the regression use their own access-controlled sealed checks (`route_rows`, `assemble_sealed` in compare-only mode), as in every earlier regression. STEP 2.8 code never calls them, never reads `data/sealed/` and never unlocks |

---

## A. Scope and non-scope

**In scope:** a data-quality report on the Development feature table; the leakage audit and the status of every
carry-forward handed to STEP 2.8; the eligibility of every feature group, decided by the Owner at CP2; one diagnostic
baseline on the eligible features after CP3; the leakage-warning threshold decided by the Owner at CP4; one
threshold DEC after CP5; the frozen feature contract; the governance reconciliation (§N); the regression changes of
§M; evidence package 15 and reports 15.

**Out of scope:** model development, comparison, selection or tuning; univariate AUC or any target-association
screening (OD28-05); feature selection by performance; SHAP; calibration; classification, approval or business
thresholds; preprocessing fit beyond the baseline folds; any 365243 transformation (PHASE 3); business-critical
columns (STEP 2.9); any Holdout read, statistic or unlock.

**Not reopened:** STEP 2.1–2.7 artifacts, evidence, closures and contracts; `artifacts/feature_contract.json`;
evidence 07; the PHASE 2 master plan.

**Terms.** A *candidate* is a feature built by a block. An *eligible feature* has passed the STEP 2.8 eligibility
governance. A *model predictor* is chosen in PHASE 3. The *leakage-warning threshold* is a diagnostic gate for
PHASE 3 results; it is not a model-selection, feature-selection, production-acceptance, credit-approval or
classification threshold.

## B. Pha structure and checkpoints

| Order | Unit | Owner checkpoint |
|---|---|---|
| 1 | Pha 0 — this contract and plan | **CP1**: approval of contract and plan |
| 2 | Pha A — data quality, leakage audit, eligibility evidence, carry-forward status, regression framework | **CP2**: eligibility of every group, each decision with a reference |
| 3 | Pha A commit | after CP2 and the Pha A verification |
| 4 | — | **CP3**: B4 (§H) — approved 2026-10-05 |
| 5 | Pha B — diagnostic baseline, threshold evidence | **CP4**: baseline evidence reviewed; leakage-warning threshold decided |
| 6 | — | **CP5**: explicit authorization of the threshold DEC |
| 7 | Frozen contract finalization, R1, governance commit, reconciliation, R4 (§N) | — |
| 8 | Read-only independent review in a fresh context, pre-commit recheck, closure | Owner approvals as in earlier steps; the Owner pushes |

Pha B never starts automatically after Pha A, and nothing after CP4 starts before CP5.

## C. Data quality (Pha A, Development only)

| Check | Kind |
|---|---|
| The feature table and the draft contract equal the SHA-256 of evidence 14 | Gate |
| One row per Development member; `SK_ID_CURR` unique, non-null, equal to the membership | Gate |
| `TARGET` is the only label, takes only 0 and 1, never missing | Gate |
| Dtypes and column order equal the draft contract | Gate |
| Structural invariants: `NOT_APPLICABLE` columns never missing; counts never negative; presence flags in {0, 1} | Gate |
| Constant columns, all-missing columns, columns identical to another column, rows identical on every feature | Observation; nothing is dropped; identical rows are never read as the same person (DEC-050) |
| Domain anomalies (negative money values, positive `DAYS_*` values) | Observation; no meaning assigned |
| STEP 2.3 P6: 365243 ↔ `XNA`; 365243 ↔ `NAME_INCOME_TYPE`; `OWN_CAR_AGE` ↔ `FLAG_OWN_CAR`; co-occurring missing blocks; cross-column relations; domain-anomaly diagnosis | Observation, in non-invertible form (§G); 365243 is not transformed |

No check uses the label beyond the `TARGET` integrity gate. No value is changed, filled, clipped or dropped.

## D. Leakage audit (Pha A)

- The four STEP 1.7 statuses are copied verbatim and never merged; all 80 assessments are present.
- Every feature with a `SIGNAL_NOT_EXCLUDED` source constituent has an audit record; the 19 records are unchanged.
- Status recorded, never inferred, for CF-NA, CF-SNE, each question of CF-QUESTIONS, CF-H-11.OUTCOME_TIMING,
  CF-H-11.OUTCOME_EVENTS, CF-H-11.NO_TIMING, CF-H-11.KEY_ROLE, CF-H-10.U1, CF-H-10.U2, CF-H-10.U9 and CS-09.
- No new leakage verdict is drawn without evidence.

## E. Eligibility (OD28-04, 4c)

- **States:** `ELIGIBLE`, `ELIGIBLE_WITH_AUDIT`, `INELIGIBLE`, `OWNER_DEFERRED`.
- **Groups:** Pha A builds a group register in which every predictor belongs to exactly one group. Groups reviewed
  individually include the four social-circle columns; `EXT_SOURCE_1/2/3`; `AMT_CREDIT_SUM_OVERDUE` aggregates;
  `DAYS_CREDIT_ENDDATE` aggregates; `DAYS_CREDIT_UPDATE` aggregates; bureau_balance features (the two
  `MONTHS_BALANCE` aggregates and the block whose rows are identified by `MONTHS_BALANCE`, both presented); the
  previous-application block under CS-09; the remaining `NOT_ASSESSABLE` groups by table; and the groups without a
  STEP 1.7 status. Pha A presents evidence for each group and makes no decision.
- **Decision:** the Owner assigns one state per group at CP2, each with a decision reference. The decisions are
  recorded as constants with their references in `scripts/audit_features.py` and in evidence 15; Pha A is then rerun
  to record them.
- **Rules:** eligibility never uses AUC or any predictive performance; no eligibility field is added to the
  fourteen-field contract (DEC-052); eligibility metadata lives in evidence 15 and in the frozen contract header.

## F. Contracts (OD28-06, OD28-07, 4b)

| Contract | Path | Status |
|---|---|---|
| STEP 2.7 draft | `artifacts/feature_contract.json`, SHA-256 `7e323c5fe4a662b10032462ec59a3b3e1da6a82b4e1dc9d1047d3e237f5fe5be` | Historical; never modified |
| Pha A working metadata | eligibility register inside `quality-leakage/evidence.json` | Evidence only; not a contract |
| STEP 2.8 frozen contract | `docs/evidence/15-quality-leakage-audit/feature_contract.json`, tracked | Created only in Pha B after CP5, since its header carries the threshold rule and the authorized DEC reference; proposed for freeze, effective only after the final validation, never before CP5 (Owner-approved lifecycle clarification; not a new DEC); SHA-256 pinned in the package index |

The frozen contract keeps the fourteen fields of each entry unchanged from the draft. Its header adds: the draft's
path and SHA-256 as provenance; the eligibility state and decision reference of every group; the F-04 correction
("no category vocabulary is fitted on all of Development before the folds; vocabularies may be fitted inside
fold-train in PHASE 3"); the CF-SAME-PERSON destination "(PHASE 4, 11)"; and the threshold rule and DEC reference.
It holds no governance counts, so the reconciliation does not change its bytes. It becomes the sole authoritative
feature contract from PHASE 3 onward (DEC-017) only after the eligibility decisions (CP2), B4 (CP3), the baseline
evidence, the threshold decision (CP4), the authorization of the threshold DEC (CP5) and the final validation; at any
time only one contract is in force. Pha A creates no frozen contract. Until the frozen contract exists, the package
index records its state as `PARTIAL` and lists the frozen contract as not yet created; it records `FINAL` only after
the last validation.

## G. Holdout boundary and information exposure (OD28-10)

- STEP 2.8 reads only `data/processed/feature_table.parquet`, the evidence files and `splits.load_development()`.
  It never reads `data/sealed/`, never calls `assemble_sealed` or `route_rows`, never unlocks; `unlock_count` stays 0.
- No absolute Development count is published that, combined with published whole-table counts, yields a Holdout
  count. Evidence uses PASS/FAIL, safe ratios and non-invertible summaries. The Development membership size
  (246,008) and the column counts are already public. If an absolute count is needed, the work stops for Owner
  approval.
- Baseline OOF AUC values are Development-only and not invertible to any Holdout figure.

## H. Diagnostic baseline (Pha B, OD28-01, OD28-02, B3)

**B4 — `[OWNER-DECIDED]` at CP3, 2026-10-05, reference `CP3-2026-10-05/B4`:**

1. **Model family:** LightGBM 4.7.0 (DEC-020). "LightGBM is selected solely as the fixed diagnostic baseline for STEP
   2.8 threshold-warning evidence. This does not constitute model preference, performance ranking, or PHASE 3 model
   selection." No performance claim is used to justify it.
2. **Configuration:** `objective="binary"`, `boosting_type="gbdt"`, `n_estimators=100`, `learning_rate=0.1`,
   `num_leaves=31`, `max_depth=-1`, `min_child_samples=20`, `min_child_weight=0.001`, `min_split_gain=0.0`,
   `subsample=1.0`, `subsample_freq=0`, `subsample_for_bin=200000`, `colsample_bytree=1.0`, `reg_alpha=0.0`,
   `reg_lambda=0.0`, `class_weight=None`, `is_unbalance=False`; no early stopping, no `eval_set`, no callback; no
   resampling. The booster's resolved parameters are asserted equal to this list.
3. **Determinism:** `deterministic=True`, `force_row_wise=True`, `num_threads=1`, `random_state=42`, `verbose=-1`.
4. **Preprocessing, fitted inside each fold-train (DEC-029):** the 488 numeric features pass through unchanged (no
   imputation, scaling or clipping); the 15 string features, with missing values normalized to `np.nan`, go through
   `OneHotEncoder(categories="auto", drop=None, handle_unknown="ignore", min_frequency=None, max_categories=None,
   sparse_output=False, dtype=float64)`; LightGBM native categorical handling is not used.
5. **365243:** unchanged in STEP 2.8; its final treatment belongs to PHASE 3 (CF-365243 S-A).
6. **Seed and folds:** seed 42; the existing 5 Stratified folds of `splits.json`; no new split or fold.
7. **Metric:** ROC-AUC only over the K = 5 existing StratifiedKFold folds — the AUC of folds 0–4, their mean, their
   standard deviation with `ddof=1` (`sqrt(Σ (AUC_k − mean)² / 4)`) and the pooled OOF AUC (formulas in plan §4.14). The
   OOF vector is not stored; its SHA-256 follows plan §4.7. Eligibility stays at source-feature level: 503 source
   features (460 ELIGIBLE and 43 ELIGIBLE_WITH_AUDIT); one-hot columns create no eligibility decision (G23).

The evidence states: "baseline AUC is not a PHASE 3 comparison point." It holds no row-level probability, feature
importance, SHAP or feature ranking.

Fixed rules: exactly one model, one configuration, one preprocessing specification; only the features the Owner
marked eligible at CP2; Development only; no tuning, comparison, selection, ablation or SHAP; the model is never
chosen from an observed AUC. B4 is recorded with its reference as a constant; the baseline entry point refuses to run
while it is unset. Evidence: configuration, fold-level and aggregate OOF AUC, seed, peak memory.

## I. Threshold (CP4, CP5, OD28-03)

The Owner reviews the evidence and decides the rule and value at CP4; nothing numeric is chosen before. The decision is
recorded in `threshold/evidence.json`, in the frozen contract header and, after CP5, in the threshold DEC. The CP4
decision is in §S (row CP4 trigger); `threshold/evidence.json` (`threshold`) is its authoritative record, written from
`THRESHOLD_DECISION` in `scripts/audit_features.py` and checked by G24. The record carries the reserved DEC number
`DEC-060` and nothing else about the DEC. Before the governance commit G26 requires the number to be reserved (no
`## DEC-060 ` heading, 60 = highest DEC + 1); after the reconciliation it requires DEC-060 to exist exactly once, to
cite `CP4-2026-10-09/leakage-warning-trigger` and `docs/evidence/15-quality-leakage-audit/threshold/evidence.json`, and
to hold no copy of the rule, value or operator. The frozen contract header mirrors the rule and reference; G25 requires
the mirror to equal the threshold evidence exactly, so the evidence stays the single source.

## J. Determinism

Each part of evidence 15 is rebuilt twice under `PYTHONHASHSEED` 0 and 1 and compared with the main tree on the
evidence, the reports, the frozen contract and the baseline results. The determinism gate prints a `G\d+` code so
later regressions can read it.

## K. Hard gates

Codes follow the `G\d+` pattern already read by the regression framework.

| Gate | Pha | Check |
|---|---|---|
| G1 | A, B | Preconditions: raw integrity; evidence 02–14 and the PHASE 1 manifest pinned; evidence 08–14 PASS; membership and unlock log as sealed; governance counts as expected |
| G2 | A | Feature table and draft contract equal evidence 14 |
| G3 | A | Grain and key (§C) |
| G4 | A | `TARGET` integrity |
| G5 | A | Dtypes and order equal the draft contract |
| G6 | A | Structural invariants (§C) |
| G7 | A | Data-quality observations complete for every column, in non-invertible form |
| G8 | A, B | Information exposure: no absolute Development count outside the allowed list; no Holdout statistic |
| G9 | A | Leakage statuses verbatim, 80/80, never merged |
| G10 | A | Audit completeness: every feature with a `SIGNAL_NOT_EXCLUDED` constituent has a record; 19 records unchanged |
| G11 | A | Every carry-forward of §D has a status |
| G12 | A | Eligibility: every predictor in one group; every group has one state and a decision reference (after CP2) |
| G13 | A, B | Scans: no-fit in `scripts/audit_features.py` (fitting only inside `src/pipeline/leakage_baseline.py`), label independence of the eligibility code, access scan (no sealed literal, no gated name, no `assemble_sealed`); in the baseline module no tuning, early stopping, `eval_set`, second model, importance or SHAP |
| G14 | A, B | Report equals the rendering of the stored evidence after a JSON round trip |
| G15 | A, B | Writes only in §P |
| G16 | A, B | Governance counts as expected for the current snapshot |
| G17 | A, B | Determinism (§J) |
| G18 | A, B | Full `pytest` |
| G19 | A, B | Regression (§M) |
| G20 | B | B4 gate: the baseline refuses to run with B4 unset; the configuration equals the recorded B4; the booster's resolved parameters equal B4 in every fold |
| G21 | B | Development only: training and scoring rows equal the Development membership in order; folds equal `splits.json`; `unlock_count` 0 before and after |
| G22 | B | Preprocessing fitted inside fold-train only: encoder categories equal the fold-train values of each fold; no fit on the whole Development or on the held-out fold |
| G23 | B | Source-level eligibility: the source features equal the 503 eligible features; every one-hot column maps to exactly one eligible string feature; none comes from an INELIGIBLE feature; the mapping is deterministic and recorded; the threshold part's `inputs.eligibility` names `quality-leakage/evidence.json` with the SHA-256 of the current quality part, also after `refresh-governance` |
| G24 | B | Threshold decision recorded with its Owner reference (after CP4) and the reserved DEC number `DEC-060` (after CP5) |
| G25 | B | Frozen contract: fourteen fields unchanged from the draft; header provenance to the draft SHA-256; eligibility, F-04 and destination text in the header; the mirrored threshold rule and reference equal the threshold evidence; SHA-256 pinned in the package index |
| G26 | B | Governance reconciliation records, by snapshot. At 59 · 11 · 8: R1 present; raw SHA-256 of `scripts/audit_features.py`, `src/pipeline/regression.py`, `src/pipeline/leakage_baseline.py` equal R1; DEC-060 reserved. At 60 · 12 · 7 before R4: PENDING. After R4: raw SHA-256 of the two `src/pipeline` files and the masked SHA-256 of `scripts/audit_features.py` (only the `EXPECTED_GOVERNANCE` line masked) equal R1; `EXPECTED_GOVERNANCE` equals the live counts; DEC-060 exists as §I states; the R4 tally equals its expectation |

### K.1 Gate mapping

Gate IDs are stable: their meaning never changes between runs. A failed gate stops the work; the regression
classification applies only to historical validators (§M).

| Gate | Purpose | Pha | Test (plan §6) | Evidence | Failure |
|---|---|---|---|---|---|
| G1 | Preconditions | A, B | Regression baseline; Holdout boundary | package index | STOP |
| G2 | Inputs equal evidence 14 | A | Evidence SHA | `quality-leakage` | STOP |
| G3 | Grain and key | A | Data-quality gates | `quality-leakage` | STOP |
| G4 | `TARGET` integrity | A | Data-quality gates | `quality-leakage` | STOP |
| G5 | Dtypes and order | A | Data-quality gates | `quality-leakage` | STOP |
| G6 | Structural invariants | A | Data-quality gates | `quality-leakage` | STOP |
| G7 | Observations complete | A | Observations | `quality-leakage` | STOP |
| G8 | Information exposure | A, B | Exposure | every part | STOP |
| G9 | Statuses verbatim, 80/80 | A | Leakage | `quality-leakage` | STOP |
| G10 | Audit completeness | A | Leakage | `quality-leakage` | STOP |
| G11 | Carry-forward status | A | Carry-forward | `quality-leakage` | STOP |
| G12 | Eligibility register and decisions | A | Eligibility | `quality-leakage` | STOP |
| G13 | Scans | A, B | Holdout boundary; Eligibility | every part | STOP |
| G14 | Report round trip | A, B | Round trip | reports 15 | STOP |
| G15 | Write scope | A, B | — (validate) | every part | STOP |
| G16 | Governance counts | A, B | — (validate) | every part | STOP before the governance commit; after it, handled by the reconciliation (§N) |
| G17 | Determinism | A, B | — (determinism run) | every part | STOP |
| G18 | Full `pytest` | A, B | whole suite | journal record | STOP |
| G19 | Regression | A, B | Regex; governance-only mismatch; genuine failure; regression baseline | `quality-leakage`, `threshold` | STOP on any implementation regression or any tally other than expected |
| G20 | B4 gate | B | B4 gate | `threshold` | STOP |
| G21 | Development only | B | Holdout boundary; Folds | `threshold` | STOP |
| G22 | Fold-train preprocessing | B | Folds | `threshold` | STOP |
| G23 | Eligible features only | B | Eligibility; B4 gate | `threshold` | STOP |
| G24 | Threshold decision recorded | B | — (validate) | `threshold` | STOP |
| G25 | Frozen contract | B | Frozen contract | `feature_contract.json`, package index | STOP |
| G26 | Reconciliation records | B | — (validate) | `threshold`, package index | STOP |

**Expected tallies are baselines, not targets.** The regression computes the actual classification from the
repository and compares it with the expectation; a mismatch stops the work for analysis. Nothing is hard-coded to
produce an expected tally.

## L. Resource control

STEP 2.7 peaked at about 10.7 GB. Every heavy run records wall time and peak resident memory under
`caffeinate -ims`, sequentially, never in parallel with another heavy job. Above 16 GB a warning is recorded; above
24 GB peak resident memory, a growing swap or a killed process, the run stops and is reported. No architecture is
changed to save memory without Owner approval. AC power is expected; running on battery needs Owner approval.

Runtime observations, recorded as observations and not as decisions (the journal holds the same record):

| When (+07) | Observation | Method |
|---|---|---|
| 2026-10-05 23:48:45–23:48:58 | The first Pha B threshold build started on battery and was stopped about ten seconds later; nothing was written; the Owner then chose not to run the baseline on battery | `pmset`; process stopped |
| 2026-10-05 from 23:51:30; 2026-10-09 | Every later heavy run (Pha B build, determinism, regression; CP4 validate and regression) ran on AC power | `pmset` before each run; power sampler during the CP4 regression |
| Pha B threshold build | 84.6 s wall, 9.23 GB maximum resident set size | `/usr/bin/time -l` on the whole command |
| Pha B threshold build | 69.7 s wall, 8.59 GB peak (stored in `threshold/evidence.json`, `resources`) | `time.perf_counter` and `resource.getrusage(RUSAGE_SELF)` inside the process |
| CP4 regression (G19) | 1981 s wall, 10.65 GB maximum resident set size | `/usr/bin/time -l` |
| CP4 regression (G19) | 8.90 GB peak of the largest Python process; swap 0 | `ps` sampled every 15 s |
| CP4 validate | 23 s wall, 4.34 GB maximum resident set size | `/usr/bin/time -l` |
| 2026-10-09 17:09:34 | The first final-R1 attempt (AC power until then) found the machine on battery after about 16 minutes; the run was stopped and recorded nothing; a temporary folder of the interrupted run (17 MB, created 17:07:05) stays in the system temporary directory, unopened, by Owner decision | power sampler; task stopped |
| 2026-10-09 18:24–18:59 | Final R1, validate and G17 ran on battery, 86 % to 65 %, by Owner decision | `pmset` before each run; power sampler |
| Final R1 | 1901.5 s wall, 10.62 GB maximum resident set size | `/usr/bin/time -l` |
| Final R1 | 8.89 GB peak of the largest Python process; swap 0 | `ps` sampled every 15 s |
| C3 validate | 22.6 s wall, 4.31 GB maximum resident set size | `/usr/bin/time -l` |
| G17, two temporary builds | 169.3 s wall, 9.68 GB maximum resident set size | `/usr/bin/time -l` |
| G17, two temporary builds | 8.88 GB peak of the largest Python process; swap 0 | `ps` sampled every 15 s |
| 2026-10-09 20:25–21:03 | Final R1, validate and G17 on the Option A code, on AC power throughout; these replace the 18:24–18:59 results above as the evidence of record, which stay as measured history | `pmset` before each run; power sampler (0 battery samples) |
| Final R1 on the Option A code | 2026.3 s wall, 10.39 GB maximum resident set size | `/usr/bin/time -l` |
| Final R1 on the Option A code | 9.61 GB peak of the largest Python process; swap 0 | `ps` sampled every 15 s |
| Validate on the Option A code | 22.2 s wall, 4.34 GB maximum resident set size | `/usr/bin/time -l` |
| G17 on the Option A code, two temporary builds | 167.7 s wall, 9.41 GB maximum resident set size | `/usr/bin/time -l` |
| G17 on the Option A code, two temporary builds | 8.76 GB peak of the largest Python process; swap 0 | `ps` sampled every 15 s |
| 2026-10-10 00:02:58–00:27:58 | R4 (`regression --record-r4`) on AC power throughout, started after the Owner confirmed AC power (00:02) | power sampler: 100 samples, all AC |
| R4 | 1499.16 s wall, 9.37 GB maximum resident set size (9,372,631,040 bytes / 10⁹); 0 swaps | `/usr/bin/time -l` on the whole command |
| R4 | 7.34 GiB peak resident set of the largest Python process (KiB / 2²⁰, at 00:11:16); swap 0 | `ps` sampled every 15 s |

Each pair measures different things and is kept as measured; neither value replaces the other. The two R4 memory
figures use different definitions and units and are not equivalent. The R4 figures come from run logs kept outside
the repository; the repository holds only what R4 wrote (the R4 record in `threshold/evidence.json`), so they cannot be
verified independently from the repository alone.

## M. Regression (OD28-08, OD28-13, B1, B2)

- **Validators, in order:** STEP 2.7, 2.6, 2.5 INST, 2.5 PREV, 2.4, 2.3, 2.2, 2.1, 1.8.
- **Historical determinism:** STEP 2.7 (`A15.1`), 2.6, 2.5 INST, 2.5 PREV, 2.4.
- **`src/pipeline/regression.py`:**
  - `DETERMINISM_SUMMARY` accepts `G\d+` and `A\d+(\.\d+)?` and nothing else; determinism semantics unchanged;
  - `GOVERNANCE_GATES["STEP 2.7"] = ("A15.4", (59, 11, 8), docs/evidence/14-feature-assembly/evidence.json)` and
    `SCOPE_GATES["STEP 2.7"] = "A15.3"`;
  - a governance-snapshot classification (R4): (a) a historical build that stops with exactly and only the governance
    message of its own script, and (b) a STEP 2.7 `A0` failure whose detail is exactly and only the governance
    message, are classified `GOVERNANCE_SNAPSHOT`; every other failure remains an implementation regression;
  - the principle below, in the classifier's documentation.
- **Principle (governance history):** "Governance changes are not retroactively applied to historical determinism
  results. Each historical STEP retains its last valid determinism checkpoint under the governance snapshot in force
  at that checkpoint." It is recorded here, in the regression code documentation and in the journal; no DEC.
- **Expected tallies at Pha A verification (59 · 11 · 8, STEP 2.8 uncommitted):** implementation 0; governance drift 6;
  later-STEP scope 8; previously accepted 5; historical determinism PASS ×5.
- **Expected tallies at Pha B verification (59 · 11 · 8, before the governance commit):** implementation 0;
  governance drift 6; later-STEP scope 8; previously accepted 5; historical determinism PASS ×5.
- **Expected tally with the five classes (T4 (c)) before the governance commit:** 0 · 6 · 8 · 5 · 0.
- **R4 expectations (new snapshot):** implementation 0; every additional failure classified only by the rules above
  and, for STEP 1.8, by the historical-checkpoint rule. The exact R4 list is written into this contract after the
  governance commit content is confirmed at CP5 and before R4 runs; any other result stops the work.
- **T4 (verified read-only 2026-10-05; plan §4.13):** both governance files match the PHASE 1 manifest today
  (`unchanged` describes `docs/00-pham-vi-du-an.md` against the PHASE 1 base commit, not later commits). The planned
  governance commit changes both files, after which: the manifest problems make L1.3, L1.4, L1.5, L3.20 and L4.19 of
  STEP 1.8 implementation regressions; the STEP 1.8 L1.3 and L1.4 details change; and removing the §13 row that holds
  the DCL-1 anchor stops the STEP 1.8 recomputation, failing its remaining L3 and L4 gates.
- **T4 decision (Owner, 2026-10-05): option (c), historical checkpoint preservation, refined by F1–F3** (plan §4.13).
  STEP 1.8 is evaluated against its R1 checkpoint. `regression.py` gains a fifth class, appended as `CLASSES[4]` =
  "historical checkpoint boundary", for STEP 1.8 only: valid historical checkpoint + approved governance delta + no
  other historical dependency change + expected error/diff shape. The STEP 1.8 historical dependency file set (D1–D5) is
  derived from `scripts/phase1_handoff.py` and the manifest; files outside it, including all STEP 2.8 Pha B files, never
  block the classification. All non-governance historical pins recorded by the checkpoint must remain unchanged
  (manifest pins, handoff pinned texts, frozen-module pin, other pins); the delta from the accepted checkpoint detail is
  limited to the two governance files and/or the expected DCL-1 anchor effect. A commit SHA is provenance only: no SHA
  comparison, `git diff` or ancestry in any rule. No PHASE 1 artifact or manifest change; no suppression, bypass or
  catching of `AnchorError`. The four existing classes keep order and semantics; the tally has five entries, computed
  from the output (expected 0 · 6 · 8 · 5 · 0); the one directly affected test is updated as an approved schema
  evolution (§S). The `changed_in` observation is non-blocking provenance.

### M.1 R4 expectation (derived 2026-10-09; conditionally approved by the Owner, U1)

A prediction from the classification code, the 53 gates of the R1 checkpoint and the pinned snapshots; it is not an
observed result. If R4 differs, the work stops, the evidence is kept and the discrepancy is reported; neither the
expectation nor the classification is changed.

**Assumed state at R4:** registry 60 · 12 · 7 after the governance commit; `EXPECTED_GOVERNANCE` = 60 · 12 · 7; the
final R1 checkpoint recorded at 59 · 11 · 8; working-tree changes only in `ALLOWED_STATUS`; the §13 row that holds the
DCL-1 anchor removed.

**Rules applied:** R-gov (`governance_cause`), R-pre (`precondition_cause`, STEP 2.7 `A0` only), R-drift
(`drift_problems`), R-ckpt (`checkpoint_cause`, `_expected_shape`, `apply_checkpoint`; a finding moves to the fifth
class from any class), R-acc (`earlier_baseline` with the governance files ignored). With row 1 of §13 removed,
`declared_items` of the STEP 1.8 validator raises `AnchorError: DCL-1 anchor in docs/00-pham-vi-du-an.md found 0 times`
after every raw read; L1.1–L2.4 and the static L4.10–L4.18 are computed first, every other gate reads
`recomputation stopped: …` and L3.23 reads the error itself.

| Gate | At R1 | Predicted at R4 | Class | Rule |
|---|---|---|---|---|
| STEP 2.7 A15.4; STEP 2.6 G25; STEP 2.5 INST G25; STEP 2.5 PREV G25; STEP 2.4 G23 | PASS | FAIL, detail `(60, 12, 7)` | governance drift ×5 | R-gov |
| STEP 2.7 A0 | PASS | FAIL, detail `['governance counts (60, 12, 7)']` | governance drift | R-pre |
| STEP 2.3 G21; STEP 2.2 G22; STEP 2.1 G18 | governance drift | unchanged | governance drift ×3 | R-gov |
| STEP 2.2 G19 and STEP 2.3 G18 determinism | governance drift | unchanged | governance drift ×2 | R-drift |
| Eight write-scope gates | later-STEP scope | unchanged | later-STEP scope ×8 | `scope_cause` |
| STEP 1.8 L1.3 | previously accepted | adds `docs/00-pham-vi-du-an.md` | checkpoint boundary | R-ckpt, list shape |
| STEP 1.8 L1.4 | previously accepted | `docs/00-pham-vi-du-an.md` enters the ten printed paths | checkpoint boundary | R-ckpt, truncated print |
| STEP 1.8 L1.5 | previously accepted | unchanged | previously accepted | R-acc |
| STEP 1.8 L3.20, L4.19 | previously accepted | `recomputation stopped` | checkpoint boundary ×2 | R-ckpt |
| STEP 1.8 L3.21 | governance drift | `recomputation stopped` | checkpoint boundary | R-ckpt |
| STEP 1.8 L3.1–L3.19, L3.22, L4.1–L4.9, L4.20 | PASS | `recomputation stopped` | checkpoint boundary ×30 | R-ckpt |
| STEP 1.8 L3.23 | PASS | `AnchorError` | checkpoint boundary | R-ckpt (anchor gate) |
| STEP 1.8 L1.1, L1.2, L1.6, L2.1–L2.4, L4.10–L4.18 | PASS | PASS | — | — |

**Tally:** implementation 0 · governance drift 6 − 1 + 1 + 1 + 4 = 11 (the six at R1, less L3.21, plus A15.4, A0 and
the four G23/G25 gates) · later-STEP scope 8 · previously accepted 5 − 4 = 1 (L1.5) · historical checkpoint boundary
4 + 1 + 31 = 36 (L1.3, L1.4, L3.20, L4.19 from previously accepted; L3.21 from governance drift; 31 gates newly
failing). Check: STEP 1.8 has 37 failures and 16 passes (53); the findings grow from 19 to 56. **Expected R4 tally:
0 · 11 · 8 · 1 · 36.** Historical determinism: STEP 2.4, 2.5 PREV, 2.5 INST, 2.6 and 2.7 print
`GOVERNANCE_SNAPSHOT … builds stopped only on the registry counts`, which is not a problem; this path and R-pre run
for the first time at R4 (U5). Commit 2b does not change this expectation: `tests/test_regression.py` is committed
before R4 and is not a STEP 1.8 dependency.

**L3.21:** it is the STEP 1.8 governance gate, kept out of the checkpoint delta only while its detail is a count. Once
the anchor is gone the recomputation stops before the counts are computed, so its detail is `recomputation stopped`
and it moves to the fifth class. If the anchor survived, L3.21 would stay in governance drift, the other STEP 1.8
gates would recompute and the tally would differ.

**Text requirements for the governance commit:** the §13 row `| 1 | Ngưỡng cảnh báo rò rỉ cho phạm vi 7 bảng | **2** |`
is absent from `docs/00-pham-vi-du-an.md`; "ngưỡng này được xác định ở **PHASE 2**" occurs exactly once in
`docs/quyet-dinh-da-chot.md` (DEC-030); the heading `## 13. Danh sách [CHƯA CHỐT]` and its table structure stay and no
added line in §13 starts with `| <digit> |`; the journal does not repeat the heading "STEP 0.8 — Pre-Phase-1 Readiness
Audit".

## N. Governance reconciliation (4a)

T4 (c) implemented and tested → CP4 → CP5 (governance commit content confirmed) → **R1**, the STEP 1.8 checkpoint: the
full regression and historical determinism under 59 · 11 · 8 on the final STEP 2.8 code, recorded with commit SHA,
snapshot, result and exact scope (the last valid historical determinism checkpoint for STEP 2.4–2.7 under that snapshot)
→ **governance commit**: the threshold DEC in `docs/quyet-dinh-da-chot.md`, removal of item 1 from
`docs/00-pham-vi-du-an.md` §13 and the consistent handling of item 1 in the "Chưa chốt" table of
`docs/quyet-dinh-da-chot.md` (exact content confirmed at CP5; no DEC for this bookkeeping), nothing else → update
`EXPECTED_GOVERNANCE` of STEP 2.8 to the counts computed from the repository → rebuild evidence 15 (governance metadata
only; the frozen contract is unchanged) → validate → **R4** → independent review → closure. No STEP 2.1–2.7 record is
rewritten.

## O. Carry-forward

| Item | Destination | STEP 2.8 action |
|---|---|---|
| CF-THRESHOLD | **STEP 2.8 Pha B** | Resolved: DEC-060 (commit `cb9d98d`) |
| F-04 `categories` wording | **Frozen contract** | Corrected in the header |
| F-04 CF-SAME-PERSON destination | **Evidence 15 and frozen header** | Correct text; evidence 14 unchanged |
| A15.1 | **STEP 2.8** | Regex extension and test (OD28-08) |
| CF-NA, CF-SNE, CF-QUESTIONS, CF-H-11.*, CF-H-10.U1/U2/U9, CS-09 | **STEP 2.8 Pha A** | Status recorded; nothing closed without an Owner decision |
| 365243 | PHASE 3 | Observation only |
| DCL-2, L4 | STEP 2.9 | — |
| M-3, M-4 semantic cause | STEP 2.9 | — |
| SAME-PERSON | PHASE 4, 11 | DEC-050 text verbatim |
| N2 | RESOLVED | — |
| STEP 2.6 F-01 | Deferred clean-up | — |
| `validate` prints `PENDINGG26` for a pending gate (status column narrower than "PENDING") in `scripts/audit_features.py` | Later maintenance checkpoint; exact STEP to be assigned by the Owner | Not fixed: the line is inside the masked fingerprint checked by G26 |
| The governance assertion of `test_freeze_and_refresh_write_evidence_without_fitting` no longer separates before and after, because it refreshes from the repository snapshot, now equal to the target | Later maintenance checkpoint; exact STEP to be assigned by the Owner | Not changed: outside the D1 exception |

## P. Write scope

| Kind | Pha A | Pha B (after CP3) | Only after CP5 |
|---|---|---|---|
| Code | `scripts/audit_features.py`, `src/pipeline/regression.py` (§M only) | `src/pipeline/leakage_baseline.py`, `scripts/audit_features.py`; `src/pipeline/regression.py` only for the historical-checkpoint classification (T4 (c)) | `scripts/audit_features.py` (`EXPECTED_GOVERNANCE` only) |
| Tests | `tests/test_audit_features.py` | same file | — |
| Evidence | `docs/evidence/15-quality-leakage-audit/evidence.json`, `docs/evidence/15-quality-leakage-audit/quality-leakage/evidence.json` | `docs/evidence/15-quality-leakage-audit/threshold/evidence.json`, `docs/evidence/15-quality-leakage-audit/feature_contract.json`, package index | rebuilt governance metadata |
| Reports | `docs/15-quality-leakage-audit.md` | `docs/15-leakage-threshold.md` | rebuilt governance lines |
| Governance | — | — | `docs/quyet-dinh-da-chot.md` (threshold DEC), `docs/00-pham-vi-du-an.md` §13 (item 1) |
| Plans | this contract and the plan; `nhat-ky-thuc-thi.md` (append only) | same | same |
| Closure | — | — | review report under `plans/reports/` |
| Forbidden | `data/`, `artifacts/`, evidence and reports 01–14, STEP 2.1–2.7 code, tests, contracts and plans, `src/contracts/`, `src/features/`, `src/pipeline/splits.py`, existing tests, `plan.md`, `execution-plan-phase-2.md`, README, the four Owner files, tag `phase1-closed` | | |

No `git add .`; paths are staged one by one.

Exception (Owner-approved 2026-10-09): in commit 2b, `tests/test_regression.py` may change only
`test_real_manifest_covers_the_full_immutable_set`, the snapshot table `GOVERNANCE_MANIFEST_DELTA`, the helper
`_manifest_matches` and their new tests.

Exception approved by the Owner on 2026-10-10 and documented in the closure record: commit 4b may change only
`test_refresh_points_the_threshold_part_at_the_rewritten_quality_part` and its helper `_set_governance` in
`tests/test_audit_features.py`; no other test, code, evidence, contract, plan or journal.

## Q. Stop conditions

A failed gate; a Holdout read, statistic or unlock; an absolute count that would expose a Holdout figure; any use of
performance for eligibility; a baseline run before the Owner approves the Pha B plan and orders the cook, or with a
configuration other than B4; tuning or a second model; a threshold or DEC before CP4 or CP5; a change to a STEP 2.1–2.7
artifact; an implementation regression or an unclassifiable failure; a resolved booster parameter other than B4; an
early-stopping hook, `eval_set`, importance or SHAP; a feature outside the 503 eligible source features; a threshold DEC
before the T4 (c) classification is implemented and tested and R1 is recorded; a suppressed or caught `AnchorError`; a
commit-SHA allow-list or a classification rule based on a commit SHA, `git diff` or ancestry; an existing test failing
or needing a change, except the approved tally schema evolution (§S, CP3 F2); a write outside §P; a resource stop (§L);
a review finding of Critical, High or Medium severity; a new Owner-level question. From CP5: a hash change outside the permitted list of plan §11; R1 gates other than the 53 of §M.1; a fingerprint mismatch; DEC-060 already present or not the next number; a governance text that breaks §M.1; an R4 tally other than 0 · 11 · 8 · 1 · 36 or a historical-determinism problem; G26 not PASS at the final validation; a main-tree baseline build or any fit beyond the two G17 builds. The approved change of `tests/test_regression.py` in commit 2b is not a stop condition; any other change or failure of an existing test still is. The approved change of `tests/test_audit_features.py` in commit 4b is not a stop condition either. The full suite was not run before commit 4, although plan §5 requires it before every commit; the failure of that test at commit 4, itself a stop condition, was therefore not detected before that commit (journal, 2026-10-10).

## R. Commits

| Commit | Content | When |
|---|---|---|
| 1 | Pha A: code, tests, `regression.py`, `quality-leakage/evidence.json`, package index, `docs/15-quality-leakage-audit.md`, this contract and the plan, the CP2 journal checkpoint (CP2 C6) | After CP2 and the Pha A verification, with Owner approval |
| 2 | Pha B: `leakage_baseline.py`, `src/pipeline/regression.py` (the T4 (c) classification), script and tests, `threshold/evidence.json`, frozen contract, package index, `docs/15-leakage-threshold.md`, contract and plan revisions; never the journal or the governance files | After CP4, CP5 and R1, with Owner approval of the staged paths |
| 2b | Test maintenance: `tests/test_regression.py` (snapshot-aware manifest check), this contract and the plan | After commit 2, before commit 3, with Owner approval of the diff |
| 3 | Governance: `docs/quyet-dinh-da-chot.md` and `docs/00-pham-vi-du-an.md` only | After commit 2 |
| 4 | Reconciliation: `EXPECTED_GOVERNANCE` and the rebuilt governance metadata of evidence 15 and reports 15, the R4 record and the package state `FINAL` after the final validation | After commit 3, validate and R4 |
| 4b | Test maintenance, one file: `tests/test_audit_features.py` — the refresh test made independent of the repository's governance snapshot and package state (§P exception) | After commit 4, with Owner approval of the diff |
| 5 | Closure: the CP5 closure journal entry, the review report, contract and plan status | After the review and Owner approval |

Subjects carry no phase labels; the Owner pushes.

Created: 1 `a2a1dcb`, 2 `a302301`, 2b `d3043fc`, 3 `cb9d98d`, 4 `22481c6`, 4b `694b7be`; each commit's parent is the
previous one.

## S. Owner decision record

| Point | Status |
|---|---|
| OD28-01 Baseline | `[OWNER-DECIDED]` 2026-10-05: exactly one diagnostic baseline, only for the threshold; "no model fitting" means no model development, comparison, selection or tuning |
| OD28-02 Design | `[OWNER-DECIDED]` 2026-10-05: one model, one configuration, one preprocessing, 5-fold OOF, Development only; no ablation comparison |
| OD28-03 Threshold rule | `[OWNER-DECIDED]` 2026-10-05: chosen only after baseline evidence; a leakage-warning gate only |
| OD28-04 Eligibility | `[OWNER-DECIDED]` 2026-10-05: governance policy and leakage evidence, never performance; groups reviewed individually; no new contract field |
| OD28-05 Univariate AUC | `[OWNER-DECIDED]` 2026-10-05: not run |
| OD28-06 Frozen contract | `[OWNER-DECIDED]` 2026-10-05: new path; STEP 2.7 draft unchanged |
| OD28-07 F-04 | `[OWNER-DECIDED]` 2026-10-05: corrected only in the frozen contract |
| OD28-08 A15.1 | `[OWNER-DECIDED]` 2026-10-05: narrow regex extension with a test; STEP 2.7 unchanged |
| OD28-09 Threshold governance | `[OWNER-DECIDED]` 2026-10-05: remove `[CHƯA CHỐT]` item 1 once the threshold is set; counts from the repository; drift classified, history not rewritten |
| OD28-10 Information exposure | `[OWNER-DECIDED]` 2026-10-05: §G |
| OD28-11 Naming | `[OWNER-DECIDED]` 2026-10-05: evidence 15, `docs/15`, `scripts/audit_features.py`, `src/pipeline/leakage_baseline.py` |
| OD28-12 Pha structure | `[OWNER-DECIDED]` 2026-10-05: Pha A, CP2, CP3, Pha B; no automatic start |
| OD28-13 Regression | `[OWNER-DECIDED]` 2026-10-05: STEP 2.7 included; order §M |
| B1, B2 | `[OWNER-DECIDED]` 2026-10-05: R1 + R4; §M, §N |
| B3 | `[OWNER-DECIDED]` 2026-10-05: baseline on eligible features only |
| B4 | `[OWNER-DECIDED]` 2026-10-05 at CP3 (§H; row CP3 B4 below) |
| 4a | `[OWNER-DECIDED]` 2026-10-05: reconciliation inside STEP 2.8 (§N) |
| 4b | `[OWNER-DECIDED]` 2026-10-05: tracked frozen contract in package 15 (§F) |
| 4c | `[OWNER-DECIDED]` 2026-10-05: four states, group decisions at CP2 with references (§E) |
| 4d | `[OWNER-DECIDED]` 2026-10-05: evidence package 15 (§P) |
| 4e | `[OWNER-DECIDED]` 2026-10-05: plan now; Pha B as a framework until B4 |
| Governance-history principle | `[OWNER-DECIDED]` 2026-10-05: option (i), no DEC (§M) |
| CP1 | `[OWNER-APPROVED WITH CONDITIONS]` 2026-10-05: scope frozen (any substantive change stops for Owner approval); expected tallies are baselines computed and compared, never forced; gate IDs stable with the mapping of §K.1; the frozen contract becomes authoritative only after CP2–CP5 and the final validation, with the package index `PARTIAL` until then; Pha A rerun after CP2 with the Owner's decisions; B4 hard gate (§H); Holdout boundary (§G, P8); resource limits (§L) without reducing folds, sampling, dropping features or changing governance to save memory; A15.1 fixed (OD28-08); reconciliation sequence (§N) |
| Authorization to cook | CP1 authorizes Pha A only, to start on the Owner's next order. It authorizes neither Pha B, a model choice, a threshold, the threshold DEC nor any Holdout access |
| CP2 eligibility | `[OWNER-DECIDED]` 2026-10-05, reference `CP2-2026-10-05/<group>`: ELIGIBLE_WITH_AUDIT E01, E02, E03, E04, E06, E07, R04a; INELIGIBLE E05; ELIGIBLE E08, R01, R02, R03, R04b, R05, R06, R07, R08, R09, R10; no OWNER_DEFERRED. Predictors: ELIGIBLE 460 · ELIGIBLE_WITH_AUDIT 43 · INELIGIBLE 3 = 506. Materialized as `ELIGIBILITY_DECISIONS` in `scripts/audit_features.py` and in evidence 15 |
| CP2 R04 split | `[OWNER-DECIDED]` 2026-10-05: the bureau group without a STEP 1.7 status is split into R04a (12 aggregates of `AMT_CREDIT_MAX_OVERDUE`, `CREDIT_DAY_OVERDUE`, `CNT_CREDIT_PROLONG`) and R04b (the other 30) |
| CP2 S1 | `[OWNER-DECIDED]` 2026-10-05: ELIGIBLE and ELIGIBLE_WITH_AUDIT enter the Pha B baseline; INELIGIBLE never; an OWNER_DEFERRED group arising later stays out until decided |
| CP2 S2 | `[OWNER-DECIDED]` 2026-10-05: an ELIGIBLE_WITH_AUDIT group carries its audit records and provenance into the frozen contract; no ablation decision at CP2 |
| CP2 S3 | `[OWNER-DECIDED]` 2026-10-05: reference format `CP2-2026-10-__/<group>`, recorded here; no DEC for the CP2 decisions |
| CP2 C1 | `[OWNER-DECIDED]` 2026-10-05: keep the OD28-08 pattern `A\d+(\.\d+)?`; `A15` and `A0` are accepted; plan §6 worded to match |
| CP2 C2 | `[OWNER-DECIDED]` 2026-10-05: observations hold no count and no ratio, only flags, bands and name lists; plan §6 worded to match |
| CP2 C3 | `[OWNER-DECIDED]` 2026-10-05: G1 checks the membership through the split artifact SHA-256 and the unlock log against the seal evidence; Holdout is not opened |
| CP2 C4 | `[OWNER-DECIDED]` 2026-10-05: G15 does not enumerate or read `data/sealed/`; coverage from metadata snapshots and the historical validators |
| CP2 C5 | `[OWNER-DECIDED]` 2026-10-05: the 24 constant columns and 3 identical-column groups are not removed in STEP 2.8; recorded as observations; handled in PHASE 3 under DEC-029 |
| CP2 C6 | `[OWNER-DECIDED]` 2026-10-05: one journal checkpoint after the CP2 rerun and before commit 1, covering Pha A, the CP2 decisions and the rerun |
| CP2 CF-THRESHOLD | `[OWNER-DECIDED]` 2026-10-05: one carry-forward entry in evidence 15, status OPEN, value decided at CP4/CP5 in Pha B; traceability only, no CP2 decision, outside the eligibility groups |
| CP2 authorization | The Owner's CP2 approval authorizes only the CP2 rerun of Pha A and its verification, up to the pre-commit review of commit 1. It authorizes neither Pha B, a baseline, AUC or OOF, a threshold, the threshold DEC, the frozen contract nor any Holdout access |
| CP3 B4 | `[OWNER-DECIDED]` 2026-10-05, reference `CP3-2026-10-05/B4`: B4-01 to B4-13 as recorded in §H (LightGBM 4.7.0 with the mandatory statement; resolved configuration; determinism; one-hot preprocessing fitted inside fold-train; 365243 unchanged; seed 42 and the existing folds; ROC-AUC only; OOF not stored, SHA-256 per plan §4.7; source-level eligibility G23; evidence without row-level probability, importance, SHAP or ranking; "baseline AUC is not a PHASE 3 comparison point."; resource limits of §L) |
| CP3 T4 | `[OWNER-DECIDED]` 2026-10-05: option (c), historical checkpoint preservation (§M, plan §4.13); resolved before any threshold DEC; PHASE 1 historical artifacts and the manifest are not modified; no suppression, no SHA allow-list |
| CP3 F1 | `[OWNER-DECIDED]` 2026-10-05: no `git diff`, commit-SHA comparison or ancestry in the classification; it uses the checkpoint evidence and current content of the STEP 1.8 historical dependency file set (plan §4.13); commit SHAs are provenance only |
| CP3 F2 | `[OWNER-DECIDED]` 2026-10-05: approved schema evolution — `CLASSES[0]`–`CLASSES[3]` unchanged, `CLASSES[4]` appended; `tests/test_audit_features.py::test_the_tally_is_read_from_the_printed_tables` updated from four to five entries; no test deleted or weakened; no tally hard-coded in production logic |
| CP3 F3 | `[OWNER-DECIDED]` 2026-10-05: condition 3 reads "all non-governance historical pins recorded by the STEP 1.8 checkpoint remain unchanged", distinguishing manifest pins, handoff pinned texts, the frozen-module pin and other pins; condition 4 reads "the delta from the accepted STEP 1.8 checkpoint detail is limited to the two approved governance files and/or the expected DCL-1 anchor effect"; T4-01 to T4-08 tests required (plan §6) |
| CP3 "Chưa chốt" bookkeeping | `[OWNER-DECIDED]` 2026-10-05: when the threshold DEC is created at CP5, item 1 is handled consistently in §13 and in the "Chưa chốt" table of `docs/quyet-dinh-da-chot.md`; exact content confirmed at CP5; no DEC for this bookkeeping |
| CP3 manifest observation | `[OWNER-DECIDED]` 2026-10-05: the `changed_in` observation is non-blocking provenance; the manifest is not modified or rebuilt |
| CP3 ddof | `[OWNER-DECIDED]` 2026-10-05: the standard deviation of the five fold AUC uses `ddof=1` |
| CP3 frozen-contract lifecycle | `[OWNER-DECIDED]` 2026-10-05: CP2 → CP3 → Pha B evidence → CP4 → CP5 → final validation → proposed frozen contract; never effective before CP5. Owner-approved lifecycle clarification of §F ("after CP4" → "after CP5"); not a new DEC |
| CP3 resource wording | `[OWNER-DECIDED]` 2026-10-05: memory figures in the plan are a preliminary estimate only; the actual peak RSS is authoritative and recorded in the evidence |
| CP3 authorization | CP3 authorizes only the Pha B plan (planning only). It authorizes neither the Pha B run, training, AUC or OOF, calibration, a threshold, the threshold DEC, the frozen contract nor any Holdout access |
| Pha B approval | `[OWNER-DECIDED]` 2026-10-05, recorded at CP4: the Pha B plan approved and Pha B authorized to run; T4 (c) approved with D5 read at boundary-list (file-name) level only; the STEP 1.8 L1.4 delta read with the validator's printed-path truncation (option (a)). Runtime conditions are observations, recorded in §L |
| CP4 trigger | `[OWNER-DECIDED]` 2026-10-09, reference `CP4-2026-10-09/leakage-warning-trigger`: an investigation is triggered when `mean_5fold_development_roc_auc >= 0.90`, the mean ROC-AUC over the five existing Stratified CV folds on Development. An activated trigger means investigation required, not leakage confirmed; a value below 0.90 does not establish that leakage is absent. It applies only to the Development five-fold protocol; no Holdout data, prediction, metric or sealed content sets, validates, adjusts or justifies it. It is not a model-selection criterion, operational cutoff, tuning objective or PASS/FAIL performance gate, and it is not changed after model results are inspected. 0.90 is an Owner-selected internal governance rule, not established by the project evidence as empirically optimal or externally mandated. The baseline (mean 0.777282, pooled OOF 0.777279, fold SD 0.001356 with `ddof=1`) is an observation, not a PHASE 3 floor or selection requirement, and gives the trigger no statistical validity. No DEC at CP4 |
| CP4 superseded proposals | `[OWNER-DECIDED]` 2026-10-09: "CV AUC above 0.82 read as leakage" and "Holdout AUC of at least 0.75 as a minimum PASS gate" (`docs/khao-sat-chi-so-credit-scoring.md` §5.3 and §8 item 2) are superseded by the CP4 trigger; the proposal document is left unchanged and the supersession is recorded here and in `threshold/evidence.json` |
| CP4 review | `[OWNER-DECIDED]` 2026-10-09: CP4 validation accepted (G1–G16 and G20–G24 PASS; G19 PASS with 0 · 6 · 8 · 5 · 0; G18 465 passed); G17 PASS in Pha B and not rerun at CP4; planning for CP5 authorized |
| CP5 planning decisions | `[OWNER-DECIDED]` 2026-10-09: a new DEC-060, DEC-054 unchanged; [CHƯA CHỐT] item 1 resolved with items 2–8 keeping their numbers and dated updates instead of rewritten history; approval provenance for CP1–CP4; runtime observations in the journal and §L, not in the threshold evidence; R1 fingerprints verified by G26; two G17 refits; an analytic R4 expectation; DEC-060 reserved in commit 2 and verified after commit 3 |
| CP5 K1–K7 | `[OWNER-DECIDED]` 2026-10-09: K1 raw SHA-256 of the three code files plus a masked SHA-256 of `scripts/audit_features.py` (only the `EXPECTED_GOVERNANCE` line); K2 no main-tree baseline build, non-fitting update modes, exactly two temporary G17 builds; K3 the threshold rule mirrored in the frozen-contract header and checked by G25; K4 `EXPECTED_TALLIES` keyed by snapshot; K5 the journal only in commit 5; K6 `src/pipeline/regression.py` in commit 2 after its diff and SHA-256 are reviewed; K7 `FINAL` in commit 4 after the final validation |
| CP5 U1–U5 | `[OWNER-DECIDED]` 2026-10-09: U1 the R4 expectation 0 · 11 · 8 · 1 · 36 approved conditionally (§M.1); U2 report headers rendered from the package-index state, `notes.partial` kept as the historical Pha A note; U3 the expected-tally test moved to `EXPECTED_TALLIES[(59, 11, 8)]` with a check of both snapshots; U4 the DEC-060 and dated-update text approved only at C5, before commit 3; U5 R-pre and the governance-only stop exercised for the first time at R4, any deviation a STOP |
| CP5 battery | `[OWNER-DECIDED]` 2026-10-09: C3 resumes at final R1 on battery power, the AC condition waived for this run; the temporary folder of the interrupted R1 is kept unopened and unchanged |
| CP5 execution | `[OWNER-DECIDED]` 2026-10-09: C0–C3 authorized; authoritative paths `src/pipeline/regression.py` and `src/pipeline/leakage_baseline.py`; commit 2 not yet authorized |
| CP5 Option A | `[OWNER-DECIDED]` 2026-10-09: the threshold part's `inputs.eligibility.sha256` always names the current quality part — `refresh-governance` rewrites it after the quality part changes; G23 rejects a stale or wrong eligibility input; a narrow change to `scripts/audit_features.py` and `tests/test_audit_features.py` only, then a new code freeze, one final R1, one validation and exactly two G17 builds, all on AC power; the battery exception covered the earlier C3 run only |
| CP5 Option A run | `[OWNER-DECIDED]` 2026-10-09: the Option A run proceeds on AC power; then the contract, plan and journal are reconciled with it, records only |
| CP5 manifest test | `[OWNER-DECIDED]` 2026-10-09: the approved governance edits make `tests/test_regression.py::test_real_manifest_covers_the_full_immutable_set` fail, because the PHASE 1 manifest pins both governance documents; option 2 (a snapshot-aware check: exactly no discrepancy at 59 · 11 · 8, exactly the three governance discrepancies in their returned order at 60 · 12 · 7, any other snapshot fails) and M2 (commit 2b with the test, this contract and the plan, before commit 3); commit 3 stays the two governance documents; the manifest and historical evidence are not changed |
| CP5 manifest test diff | `[OWNER-DECIDED]` 2026-10-09: the reviewed test diff and the contract and plan wording for commit 2b approved for implementation |
| CP5 state-A validation | `[OWNER-DECIDED]` 2026-10-09: the full suite is run with the two governance documents temporarily set to their `HEAD` content, from a verified backup outside the repository, and restored and verified at once |
| CP5 commit 2 | `[OWNER-DECIDED]` 2026-10-09: commit 2 created with the staged paths of §R; C4 verification |
| CP5 DEC-060 text | `[OWNER-DECIDED]` 2026-10-09: the DEC-060 and dated-update text approved verbatim and written to the two governance documents |
| CP5 commit 2b | `[OWNER-DECIDED]` 2026-10-09: commit 2b created with the reviewed test diff, this contract and the plan |
| CP5 commit 3 | `[OWNER-DECIDED]` 2026-10-09: commit 3 with the two governance documents only; message `docs: record leakage-warning threshold decision` |
| CP5 C6 | `[OWNER-DECIDED]` 2026-10-09: C6 reconciliation (refresh, validate, R4, validate, finalize, validate) authorized, commit 4 excluded; R4 only on AC power |
| CP5 commit 4 | `[OWNER-DECIDED]` 2026-10-10: message `chore: reconcile leakage audit evidence with the governance update`; the plan §11.3 wording deferred to commit 5; six staged paths; commit 4 created |
| D1 test fix | `[OWNER-DECIDED]` 2026-10-10, before commit 4b and documented in the closure record: after the review found one failing test at commit 4, a narrow §P exception for that test and its helper only — a deterministic governance snapshot (59 · 11 · 8 refreshed to 60 · 12 · 7), the frozen contract copied into the temporary root and the copied package state set to `PARTIAL`; assertions unchanged; commit 4b |
| Closure decisions | `[OWNER-DECIDED]` 2026-10-10: L1 kept as the historical Pha A note; L2 and L3 carried forward (§O); the referenced proposal document stays Owner-untracked; tool-neutral wording; report named by the existing convention; approval times from the session message log, separate from Git commit times; no `CLOSED` status in this contract or the plan |
| Open | None for STEP 2.8 before the closure commit; carry-forward in §O |

### S.1 Approval provenance

Every approval in §S was given by the Owner in a message of the working session; none of them existed as a repository
artifact at the time it was given. Times are the message times in +07, to the minute. Where several rows came from one
group of messages, the group is given; the row-by-row mapping inside a group is not recorded separately.

| Rows | Owner message (+07) | First repository record |
|---|---|---|
| OD28-01 to OD28-13; B1, B2, B3; 4a–4e; governance-history principle | 2026-10-05 17:09, 17:15 and 17:21; confirmed 17:26 | this contract, commit `a2a1dcb` (2026-10-05 20:22) |
| CP1; authorization to cook | 2026-10-05 17:31; Pha A ordered 17:36 | commit `a2a1dcb` |
| CP2 rows (eligibility, R04 split, S1–S3, C1–C6, CF-THRESHOLD, authorization) | 2026-10-05 18:35; commit 1 and the journal in it approved 19:44 | commit `a2a1dcb` |
| CP3 B4; CP3 authorization | 2026-10-05 20:28 (B4 refinement) and 20:36 (final approval) | commit `a302301` |
| CP3 ddof; frozen-contract lifecycle; resource wording | 2026-10-05 20:45 (plan review), restated 23:10 | commit `a302301` |
| CP3 T4; "Chưa chốt" bookkeeping; manifest observation | 2026-10-05 23:10 | commit `a302301` |
| CP3 F1, F2, F3 | 2026-10-05 23:22 | commit `a302301` |
| Pha B approval (plan, T4 (c), D5 boundary-list level) | 2026-10-05 23:32 | commit `a302301` |
| Pha B approval (L1.4 truncation-aware delta, option (a)) | 2026-10-05 23:37, the Owner's answer choosing the recommended option | commit `a302301` |
| No baseline run on battery | 2026-10-05 23:51 | commit `a302301` |
| CP4 trigger; CP4 superseded proposals | 2026-10-09 15:07 | `threshold/evidence.json` and this contract, commit `a302301` |
| CP4 review | 2026-10-09 15:54 | commit `a302301` |
| CP5 planning decisions | 2026-10-09 16:05 | commit `a302301` |
| CP5 K1–K7 | 2026-10-09 16:18 | commit `a302301` |
| CP5 U1–U5 | 2026-10-09 16:30 | commit `a302301` |
| CP5 execution (C0–C3) | 2026-10-09 16:37; AC power confirmed by the Owner 16:41 | commit `a302301` |
| CP5 battery | 2026-10-09 18:23 | commit `a302301` |
| CP5 Option A (after the read-only audit requested 19:15) | 2026-10-09 19:18 | commit `a302301` |
| CP5 Option A run (AC power confirmed by the Owner); records reconciliation | 2026-10-09 20:24; 21:34 | commit `a302301` |
| CP5 manifest test (failure found after the governance edits approved 23:21) | 2026-10-09 23:31; 23:35 | commit `d3043fc` |
| CP5 manifest test diff; CP5 state-A validation | 2026-10-09 23:38; 23:40 and 23:44 | commit `d3043fc` |
| CP5 commit 2 | 2026-10-09 23:07 (read-only provenance audit requested 23:05) | intended for this contract in closure commit 5 |
| CP5 DEC-060 text | 2026-10-09 23:11 (draft requested); 23:21 (text approved) | text: commit `cb9d98d`; approval: intended for this contract in closure commit 5 |
| CP5 commit 2b | 2026-10-09 23:51 | intended for this contract in closure commit 5 |
| CP5 commit 3 | 2026-10-09 23:54; message 23:56 | intended for this contract in closure commit 5 |
| CP5 C6 | 2026-10-09 23:58; continued with AC power confirmed 2026-10-10 00:02 | intended for this contract in closure commit 5 |
| CP5 commit 4 | 2026-10-10 16:39 (message, §11.3 deferral, stage only); 16:52 (commit) | intended for this contract in closure commit 5 |
| D1 test fix | 2026-10-10 17:22 (fix and §P exception); 17:31 (fixture completed) | intended for this contract in closure commit 5 |
| CP5 commit 4b | 2026-10-10 about 17:36 | intended for this contract in closure commit 5 |
| Closure decisions | 2026-10-10 17:53, 18:03 and 18:10 | intended for this contract in closure commit 5 |

Git commit times are recorded in the journal and are not approval times.
"Intended for this contract in closure commit 5" names the repository record planned for the approved closure
commit; it is not evidence that commit 5 exists.
