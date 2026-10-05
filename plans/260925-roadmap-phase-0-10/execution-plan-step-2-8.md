# STEP 2.8 Execution Plan — data-quality validation, leakage audit, leakage threshold and frozen contract

**Status:** `[CP2 APPROVED 2026-10-05 — PHA A VERIFIED; PHA B WAITING FOR CP3]`.
**Contract:** [`execution-contract-step-2-8.md`](execution-contract-step-2-8.md). This plan implements the contract and
adds no rule of its own. Section letters refer to the contract.

## 1. Preconditions

| Check | Expected |
|---|---|
| `HEAD` | `2c9f0a1`, equal to `origin/main` (STEP 2.7 closed and pushed) |
| Working tree | the four Owner files untracked, plus this contract and plan |
| Tests | `pytest` 352 passed |
| Governance | DEC 59 · DEC-049+ 11 · `[CHƯA CHỐT]` 8; `unlock_count` 0 |
| Machine | AC power and lid open (battery only with Owner approval); `caffeinate -ims`; heavy jobs sequential |

## 2. Order

```
Pha 0 (CP1) ─► Pha A ─► CP2 ─► Pha A rerun with decisions ─► Pha A verification ─► commit 1
   ─► CP3 (B4) ─► contract revision for Pha B ─► Pha B baseline ─► CP4 (threshold) ─► CP5 (DEC authorization)
   ─► frozen contract ─► Pha B verification ─► R1 ─► commit 2 ─► commit 3 (governance)
   ─► reconciliation ─► validate ─► R4 ─► commit 4 ─► independent review ─► pre-commit recheck ─► closure (commit 5)
   ─► Owner push
```

Each arrow into a CP waits for the Owner. Nothing is auto-chained.

## 3. Pha A — implementation

| # | File | Content |
|---|---|---|
| 1 | `src/pipeline/regression.py` | `DETERMINISM_SUMMARY` extension; `STEP 2.7` rows; governance-snapshot classification (R4) with exact-message checks; principle in the documentation (contract §M) |
| 2 | `scripts/audit_features.py` | modes `build`, `validate`, `determinism`, `regression`; pins of evidence 02–14 and the manifest; data-quality gates and observations (contract §C) in non-invertible form; leakage audit and carry-forward status (§D); eligibility group register (§E) with Owner decisions as referenced constants, empty until CP2; package index and `quality-leakage/evidence.json`; report `docs/15-quality-leakage-audit.md`; `BASELINE` with STEP 2.7 first and `DETERMINISM_GATES` for STEP 2.7, 2.6, 2.5 INST, 2.5 PREV, 2.4 |
| 3 | `tests/test_audit_features.py` | §6 |

Pha A runs once before CP2 (eligibility evidence, verdict waiting for decisions) and once after CP2 with the
decisions recorded.

## 4. Pha B — framework until CP3

`[OWNER DECISION REQUIRED — B4]`. After CP3 the contract is revised with B4 and the exact R4 expectations, then:

| # | File | Content |
|---|---|---|
| 1 | `src/pipeline/leakage_baseline.py` | one pure baseline: inputs are Development rows, eligible columns, the existing folds and the recorded B4; preprocessing fitted per fold-train; returns fold and aggregate OOF AUC; refuses when B4 is unset or a row is outside the Development membership |
| 2 | `scripts/audit_features.py` | threshold part: baseline run, `threshold/evidence.json`, report `docs/15-leakage-threshold.md`; after CP4 the threshold decision with its reference; frozen contract (contract §F); after CP5 the R1 record |
| 3 | `tests/test_audit_features.py` | Pha B cases of §6 |

## 5. Verification sequence

**Pha A** (snapshot 59 · 11 · 8):

1. targeted tests, then the full suite;
2. snapshot of raw, sealed metadata, split artifacts, evidence and reports 01–14, Development files;
3. `build` (wall time, peak memory);
4. `validate` — G1–G16 for Pha A;
5. `determinism` — G17;
6. `regression` — expected 0 · 6 · 8 · 5, historical determinism PASS ×5 (G19);
7. snapshot again; exposure and write-scope checks; `git diff --check`; Cf/Cc scan.

**Pha B**: the same sequence with the Pha B gates (G20–G26), then R1 before the governance commit, then after
reconciliation `validate` and R4 against the expectations written into the contract revision.

**Before every commit:** the full suite on the final code, with exit code, count and duration recorded, and every code
file confirmed stable before the final build and test run.

## 6. Tests (`tests/test_audit_features.py`)

| Case | What it proves |
|---|---|
| Regex | `G20`, `A0`, `A15`, `A15.1` accepted (pattern `G\d+` or `A\d+(\.\d+)?`); `B2`, `A15.1.2`, `G20.1`, free text rejected; semantics of the summary unchanged |
| Governance-only mismatch | a historical build stopping with exactly its governance message, and a STEP 2.7 `A0` with exactly the governance detail, become `GOVERNANCE_SNAPSHOT` |
| Genuine failure | the same stops with any other message or an extra problem stay implementation regressions |
| Data-quality gates | synthetic tables with a duplicate key, a label outside {0, 1}, a missing `NOT_APPLICABLE` value or a negative count fail their gates |
| Observations | constant, all-missing and identical columns and identical rows are reported, never dropped |
| Exposure | any number in the observations, count or ratio, fails G8; flags, bands and name lists pass; a forbidden count key anywhere in the evidence fails G8 |
| Leakage | a merged or renamed status fails G9; a feature with a `SIGNAL_NOT_EXCLUDED` source and no audit record fails G10 |
| Carry-forward | a missing CF status fails G11 |
| Eligibility | a predictor in no group or two groups, a group without a state or reference, or a state outside the four fails G12; the eligibility code names no label or metric |
| Holdout boundary | the new code holds no sealed literal, gated name or `assemble_sealed`; the baseline refuses rows outside the Development membership |
| B4 gate | the baseline refuses to run with B4 unset and with a configuration other than the recorded one |
| Folds | the baseline uses exactly the `splits.json` folds; preprocessing is fitted on fold-train rows only |
| Frozen contract | entries equal the draft's fourteen fields; provenance names the draft SHA-256; F-04 and destination text present; no eligibility field |
| Evidence SHA | the package index lists every part with its SHA-256 and verdict; a changed part fails |
| Round trip | every report equals its rendering after a JSON round trip |
| Regression baseline | STEP 2.7 rows classify its gates; validator order as in contract §M |

Existing tests stay untouched; all new tests are in this file.

## 7. Resource plan

| Run | Expected peak | Basis |
|---|---|---|
| Pha A build, validate | 3–8 GB | one 246,008 × 508 table and the evidence; no Holdout |
| Pha A regression | about 10–11 GB | STEP 2.7 validate and determinism peaked at 9.7–10.7 GB |
| Pha B baseline | set at CP3 | depends on B4; measured per fold |

Warning above 16 GB; stop above 24 GB, on growing swap or a killed process (contract §L).

## 8. Commits

As contract §R. Exact paths only; the four Owner files are never staged; no `git add .`.

## 9. Risks

| Risk | Mitigation |
|---|---|
| Eligibility drifting into feature selection | no metric in the eligibility code; Owner decides at CP2 from leakage evidence only |
| Baseline drifting into model selection | one recorded configuration, refusal otherwise; no comparison anywhere |
| Holdout figures derivable by subtraction | contract §G; G8; stop before publishing any absolute count |
| R4 hiding a real failure | exact-message match only; tests for both cases |
| Governance change breaking historical determinism | R1 before the change; principle recorded; R4 classification |
| Memory | measured peaks; stop thresholds; sequential runs |
| A report differing after a JSON round trip (STEP 2.7 A15.2) | round-trip tests and gate G14 |

## 10. Open points

| Point | Status |
|---|---|
| CP1 | Approved with conditions 2026-10-05 (contract §S); Pha A starts on the Owner's next order |
| CP2 — eligibility of each group | After Pha A |
| CP3 — B4 | Before Pha B |
| CP4 — threshold rule and value | After the baseline |
| CP5 — threshold DEC | After CP4 |
