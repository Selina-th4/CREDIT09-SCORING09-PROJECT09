# STEP 2.8 Execution Contract — data-quality validation, leakage audit, leakage threshold and frozen contract

**Status:** `[CP2 APPROVED 2026-10-05 — PHA A VERIFIED; PHA B WAITING FOR CP3]`
**Execution plan:** [`execution-plan-step-2-8.md`](execution-plan-step-2-8.md)
**PHASE plan:** [`execution-plan-phase-2.md`](execution-plan-phase-2.md) §STEP 2.8
**Baseline:** `HEAD = origin/main = 2c9f0a1` (STEP 2.7 closure) · tag `phase1-closed` → `5ef25a0` · `pytest` 352 passed
**Governing decisions:** DEC-008, DEC-017, DEC-020, DEC-023, DEC-028, DEC-029, DEC-030, DEC-039, DEC-041, DEC-043,
DEC-045, DEC-050, DEC-051, DEC-052, DEC-053, DEC-054, DEC-055, DEC-056, DEC-057, DEC-058

---

## Document control

| Item | Value |
|---|---|
| Language | English — project convention from STEP 1.6 onward |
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
| 4 | — | **CP3**: B4 (§H) |
| 5 | Pha B — diagnostic baseline, threshold evidence | **CP4**: baseline evidence reviewed; leakage-warning threshold decided |
| 6 | — | **CP5**: explicit authorization of the threshold DEC |
| 7 | Frozen contract finalization, R1, governance commit, reconciliation, R4 (§N) | — |
| 8 | AI independent-context review, pre-commit recheck, closure | Owner approvals as in earlier steps; the Owner pushes |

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
| STEP 2.8 frozen contract | `docs/evidence/15-quality-leakage-audit/feature_contract.json`, tracked | Created only in Pha B after CP4; SHA-256 pinned in the package index |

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

`[OWNER DECISION REQUIRED — B4]` — decided at CP3, before any baseline code runs:

1. model family, one of DEC-020;
2. exact fixed configuration;
3. deterministic settings (threads, deterministic modes);
4. preprocessing, fitted inside each fold-train (DEC-029);
5. treatment of 365243 (no transformation is allowed before PHASE 3 unless the Owner decides otherwise);
6. seed 42;
7. the existing 5 folds and OOF AUC as the metric.

Fixed rules: exactly one model, one configuration, one preprocessing specification; only the features the Owner
marked eligible at CP2; Development only; no tuning, comparison, selection, ablation or SHAP; the model is never
chosen from an observed AUC. B4 is recorded with its reference as a constant; the baseline entry point refuses to run
while it is unset. Evidence: configuration, fold-level and aggregate OOF AUC, seed, peak memory.

## I. Threshold (CP4, CP5, OD28-03)

The Owner reviews the evidence and decides the rule and value at CP4; nothing numeric is chosen before. The decision is
recorded in `threshold/evidence.json`, in the frozen contract header and, after CP5, in the threshold DEC.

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
| G13 | A, B | Scans: no-fit (Pha A), label independence of the eligibility code, access scan (no sealed literal, no gated name, no `assemble_sealed`) |
| G14 | A, B | Report equals the rendering of the stored evidence after a JSON round trip |
| G15 | A, B | Writes only in §P |
| G16 | A, B | Governance counts as expected for the current snapshot |
| G17 | A, B | Determinism (§J) |
| G18 | A, B | Full `pytest` |
| G19 | A, B | Regression (§M) |
| G20 | B | B4 gate: the baseline refuses to run with B4 unset; the configuration equals the recorded B4 |
| G21 | B | Development only: training and scoring rows equal the Development membership; folds equal `splits.json` |
| G22 | B | Preprocessing fitted inside fold-train only |
| G23 | B | Features used equal the CP2 eligible set |
| G24 | B | Threshold decision recorded with its Owner reference (after CP4) |
| G25 | B | Frozen contract: fourteen fields unchanged from the draft; header provenance to the draft SHA-256; eligibility, F-04 and destination text in the header; SHA-256 pinned in the package index |
| G26 | B | Governance reconciliation records: R1 (commit, snapshot, result, scope) and R4 present and consistent |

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
- **R4 expectations (new snapshot):** implementation 0; every additional failure classified only by the rules above.
  The exact R4 list is written in the Pha B revision of this contract from the actual repository state, before R4
  runs; any other result stops the work.

## N. Governance reconciliation (4a)

CP5 → **R1**: the full regression and historical determinism under 59 · 11 · 8 on the final STEP 2.8 code, recorded
with commit SHA, snapshot, result and exact scope (the last valid historical determinism checkpoint for STEP 2.4–2.7
under that snapshot) → **governance commit**: the threshold DEC in `docs/quyet-dinh-da-chot.md` and removal of item 1
from `docs/00-pham-vi-du-an.md` §13, nothing else → update `EXPECTED_GOVERNANCE` of STEP 2.8 to the counts computed
from the repository → rebuild evidence 15 (governance metadata only; the frozen contract is unchanged) → validate →
**R4** → independent review → closure. No STEP 2.1–2.7 record is rewritten.

## O. Carry-forward

| Item | Destination | STEP 2.8 action |
|---|---|---|
| CF-THRESHOLD | **STEP 2.8 Pha B** | Decided at CP4; DEC after CP5 |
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

## P. Write scope

| Kind | Pha A | Pha B (after CP3) | Only after CP5 |
|---|---|---|---|
| Code | `scripts/audit_features.py`, `src/pipeline/regression.py` (§M only) | `src/pipeline/leakage_baseline.py`, `scripts/audit_features.py` | `scripts/audit_features.py` (`EXPECTED_GOVERNANCE` only) |
| Tests | `tests/test_audit_features.py` | same file | — |
| Evidence | `docs/evidence/15-quality-leakage-audit/evidence.json`, `docs/evidence/15-quality-leakage-audit/quality-leakage/evidence.json` | `docs/evidence/15-quality-leakage-audit/threshold/evidence.json`, `docs/evidence/15-quality-leakage-audit/feature_contract.json`, package index | rebuilt governance metadata |
| Reports | `docs/15-quality-leakage-audit.md` | `docs/15-leakage-threshold.md` | rebuilt governance lines |
| Governance | — | — | `docs/quyet-dinh-da-chot.md` (threshold DEC), `docs/00-pham-vi-du-an.md` §13 (item 1) |
| Plans | this contract and the plan; `nhat-ky-thuc-thi.md` (append only) | same | same |
| Closure | — | — | review report under `plans/reports/` |
| Forbidden | `data/`, `artifacts/`, evidence and reports 01–14, STEP 2.1–2.7 code, tests, contracts and plans, `src/contracts/`, `src/features/`, `src/pipeline/splits.py`, existing tests, `plan.md`, `execution-plan-phase-2.md`, README, the four Owner files, tag `phase1-closed` | | |

No `git add .`; paths are staged one by one.

## Q. Stop conditions

A failed gate; a Holdout read, statistic or unlock; an absolute count that would expose a Holdout figure; any use of
performance for eligibility; a baseline run before CP3 or with a configuration other than B4; tuning or a second
model; a threshold or DEC before CP4 or CP5; a change to a STEP 2.1–2.7 artifact; an implementation regression or
an unclassifiable failure; an existing test failing or needing a change; a write outside §P; a resource stop (§L);
a review finding of Critical, High or Medium severity; a new Owner-level question.

## R. Commits

| Commit | Content | When |
|---|---|---|
| 1 | Pha A: code, tests, `regression.py`, `quality-leakage/evidence.json`, package index, `docs/15-quality-leakage-audit.md`, this contract and the plan | After CP2 and the Pha A verification, with Owner approval |
| 2 | Pha B: `leakage_baseline.py`, script and tests, `threshold/evidence.json`, frozen contract, package index, `docs/15-leakage-threshold.md`, contract and plan revisions | After CP4, CP5 and R1 |
| 3 | Governance: `docs/quyet-dinh-da-chot.md` and `docs/00-pham-vi-du-an.md` only | After commit 2 |
| 4 | Reconciliation: `EXPECTED_GOVERNANCE` and the rebuilt governance metadata of evidence 15 and reports 15 | After commit 3, validate and R4 |
| 5 | Closure: journal entry, review report, contract and plan status | After the review and Owner approval |

Subjects carry no phase labels; the Owner pushes.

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
| B4 | `[OWNER DECISION REQUIRED — B4]` at CP3 (§H) |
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
| Open | B4 (CP3); threshold rule and value (CP4); threshold DEC (CP5) |
