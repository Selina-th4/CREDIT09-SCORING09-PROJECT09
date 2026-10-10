# STEP 2.8 Execution Plan — data-quality validation, leakage audit, leakage threshold and frozen contract

**Status:** `[CP5 COMPLETE — commits a2a1dcb, a302301, d3043fc, cb9d98d, 22481c6, 694b7be; closure recorded in the journal]`.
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
   ─► CP3 (B4) ─► contract revision for Pha B ─► Owner approval of the Pha B plan
   ─► Pha B: baseline, T4 (c) implemented and tested ─► CP4 (threshold) ─► CP5 (DEC authorization)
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

## 4. Pha B — plan after CP3

CP3 approved B4 on 2026-10-05 (contract §H, §S; reference `CP3-2026-10-05/B4`). This section is the plan for Pha B.
Pha B is **not authorized to run** until the Owner approves this plan and orders the cook.

### 4.1 Files

| # | File | Content |
|---|---|---|
| 1 | `src/pipeline/leakage_baseline.py` | the B4 constants; one pure function that takes the Development frame, the 503 eligible source features in contract order, the fold vector and B4, and returns per-fold AUC, the OOF vector and per-fold fitted metadata (encoder categories, resolved booster parameters); refuses to run when B4 is unset, when the configuration differs from B4, when a row is outside the Development membership or when a feature is not eligible |
| 2 | `scripts/audit_features.py` | threshold part: the baseline run, `threshold/evidence.json`, report `docs/15-leakage-threshold.md`, package index update; gates G20–G23 in `validate`; Pha B layers in `determinism`; after CP4 the threshold decision with its reference; after CP5 the frozen contract and the R1 record |
| 3 | `tests/test_audit_features.py` | Pha B cases of §6 |
| 4 | `src/pipeline/regression.py` | the historical-checkpoint classification of §4.13 (T4 option (c)) and nothing else |

### 4.2 B4 configuration (contract §H)

- **Model family:** LightGBM 4.7.0, `LGBMClassifier`. Mandatory statement in the evidence and report: "LightGBM is
  selected solely as the fixed diagnostic baseline for STEP 2.8 threshold-warning evidence. This does not constitute
  model preference, performance ranking, or PHASE 3 model selection." No performance claim justifies the choice.
- **Resolved configuration:** `objective="binary"`, `boosting_type="gbdt"`, `n_estimators=100`, `learning_rate=0.1`,
  `num_leaves=31`, `max_depth=-1`, `min_child_samples=20`, `min_child_weight=0.001`, `min_split_gain=0.0`,
  `subsample=1.0`, `subsample_freq=0`, `subsample_for_bin=200000`, `colsample_bytree=1.0`, `reg_alpha=0.0`,
  `reg_lambda=0.0`, `class_weight=None`, `is_unbalance=False`, `deterministic=True`, `force_row_wise=True`,
  `num_threads=1`, `random_state=42`, `verbose=-1`.
- **Early stopping:** none — no `eval_set`, no callback.
- **Class imbalance:** no class weight, no `is_unbalance`, no resampling of any kind.
- **Seed:** 42 (DEC-045); no other seed.

### 4.3 Preprocessing pipeline

| Source features | Count | Treatment |
|---|---:|---|
| Numeric (`int64`, `double`) | 488 | passed through unchanged: no imputation, scaling or clipping; 365243 untreated (CF-365243 S-A) |
| String | 15 | missing normalized to `np.nan`, then `OneHotEncoder(categories="auto", drop=None, handle_unknown="ignore", min_frequency=None, max_categories=None, sparse_output=False, dtype=float64)`; a missing value is its own category when present in fold-train; an unseen category encodes as all zeros |

LightGBM native categorical handling is not used. Model input order: the numeric source features in draft-contract
order, then the one-hot columns in (source feature in contract order, category in the encoder's sorted order).

### 4.4 Fold-train boundary

For each fold `k` in 0→4: fold-train is every Development row whose fold differs from `k`; the encoder and the model
are fitted on fold-train only, and fold `k` is only transformed and scored. Nothing is fitted on the whole
Development, on fold `k` or before the folds are separated. LightGBM bin boundaries are learned inside each fit;
fold-train holds about 196,806 rows, below `subsample_for_bin`, so every fold-train row is used for the bins.

### 4.5 Source features and encoded features

Eligibility stays at source-feature level (CP2). The 503 source features are 460 ELIGIBLE and 43 ELIGIBLE_WITH_AUDIT;
the 3 INELIGIBLE features of E05 are never read into the model frame. One-hot columns are encodings of an eligible
source feature and create no eligibility decision. The evidence records, per fold, the encoded column names and the
deterministic mapping encoded column → source feature, with a SHA-256 of the mapping.

### 4.6 G23 — source-level eligibility gate

1. The source feature set equals the 503 eligible source features of evidence 15 exactly.
2. Every one-hot column maps to exactly one eligible string source feature.
3. No encoded column originates from an INELIGIBLE feature.
4. The mapping source → encoded column is deterministic: equal in both determinism builds.
5. The mapping is recorded in the evidence and can be audited per fold.

### 4.7 OOF canonical hash

- Row order: the row order of `data/processed/feature_table.parquet`, `SK_ID_CURR` ascending; Development membership
  only (G21).
- Value: `predict_proba(X)[:, 1]` of the model fitted while the row's fold was held out; no rounding.
- Bytes: IEEE-754 float64 little-endian (`<f8`), concatenated in row order, no header, no separator; SHA-256 hex.
- Also recorded: `ids_sha256` (`SK_ID_CURR` as `<i8`, same order), `folds_sha256` (fold as `<i8`, same order, from
  `splits.load_development()`), the pinned SHA-256 of `artifacts/splits.json` (evidence 09), fold order 0→4, this
  specification verbatim, Python, numpy, pandas, scikit-learn and LightGBM versions, OS and architecture.
- The OOF vector is never written to the repository or to any tracked file.

### 4.8 Resolved-configuration assertion

After each fold fit, the booster's parameter block (from `model_to_string`) is parsed and the B4 parameters are
asserted equal to §4.2; the number of trees equals `n_estimators`. A mismatch stops the run (G20). The evidence
records the asserted block once and a per-fold equality flag.

### 4.9 Determinism protocol

`num_threads=1`, `deterministic=True`, `force_row_wise=True`, `random_state=42`. G17 builds the threshold part twice
(`PYTHONHASHSEED` 0 and 1) in temporary roots and compares, byte for byte, the threshold evidence, its report and the
package index with each other and with the main tree; the OOF SHA-256, the per-fold AUC and the encoded-column
mappings must be equal. Bit-for-bit equality is claimed only on the same platform; the platform is recorded.

### 4.10 Development-only access boundary

The baseline reads only `data/processed/feature_table.parquet` (whose SHA-256 must equal evidence 14),
`splits.load_development()` and the evidence files. G21 checks that the model rows equal the Development membership
in order and that the folds equal `splits.json`.

### 4.11 Holdout prohibition

No read, enumeration, statistic, fit or label use of any Holdout file; no call to `assemble_sealed`, `route_rows` or
any gated name; `unlock_count` 0 before and after every run (G1, G13, G21). The access scan covers the new module.

### 4.12 Resource boundary

Sequential runs under `caffeinate -ims`, on AC power, with wall time and peak resident memory recorded; the actual
peak RSS is written in the evidence. Preliminary estimate only, about 4–6 GB per baseline run (the 246,008 × 508 table
plus a dense one-hot fold-train of about 197,000 × 620); the actual peak RSS is authoritative. Above 16 GB a warning;
above 24 GB, growing swap or a killed process: STOP and report. Folds, rows, features, seed, audit and determinism
are never reduced to save memory.

### 4.13 T4 governance dependency

T4 is resolved before any threshold DEC is created. Mechanism verified read-only on 2026-10-05:

- The PHASE 1 baseline manifest (`docs/evidence/11-bureau-aggregation/phase1-baseline-manifest.json`, SHA-256
  `f07884b3…` pinned in `regression.MANIFEST_SHA256`) pins `docs/quyet-dinh-da-chot.md` at `c452862d…`
  (classification `changed_after_base`) and `docs/00-pham-vi-du-an.md` at `9aff0f50…` (classification
  `unchanged`). Both files match their pins today. The classification describes each file against the PHASE 1
  base commit `6682940` when the manifest was written; `unchanged` is not a statement about later commits.
- The planned governance commit (commit 3, §N, not yet made) adds the threshold DEC to `docs/quyet-dinh-da-chot.md`
  and removes item 1 from §13 of `docs/00-pham-vi-du-an.md`, so both files change.
- `regression.manifest_problems` then reports a SHA-256 mismatch for both files and, for `docs/00-pham-vi-du-an.md`,
  a classification `unchanged` that no longer matches the base blob. `earlier_baseline` attaches these problems to
  every previously accepted STEP 1.8 finding, so L1.3, L1.4, L1.5, L3.20 and L4.19 are classified as
  implementation regressions by `classify`.
- The STEP 1.8 validator also changes its own output: its pin list adds `docs/00-pham-vi-du-an.md` (pinned at the
  base commit in `PINNED_TEXTS`), so the L1.3 detail changes; its immutability check lists the file, so the L1.4
  detail changes.
- The STEP 1.8 validator reads the DCL-1 anchor `| 1 | Ngưỡng cảnh báo rò rỉ cho phạm vi 7 bảng | **2** |` from
  `docs/00-pham-vi-du-an.md` and requires it exactly once. If the row is removed, the recomputation stops with
  `AnchorError` and every STEP 1.8 gate not yet evaluated (the L3 and L4 gates, including L3.21) fails as
  "recomputation stopped": a cascade of implementation regressions.

**Owner decision (2026-10-05): option (c), historical checkpoint preservation; refined by F1, F2 and F3.** STEP 1.8
is a historical validated checkpoint. It is evaluated against its last valid checkpoint confirmed before the
governance evolution, and an intended change of governance text after that checkpoint is never classified as an
implementation regression. No PHASE 1 artifact, the manifest or evidence 07 is modified or rebuilt; the DCL-1 anchor
is not preserved artificially to keep the historical recomputation running; no error is suppressed, bypassed or
caught to hide a failure, including `AnchorError`.

**Commit SHA (F1).** A commit SHA is provenance and traceability only. No classification rule compares a commit SHA,
runs `git diff` between a checkpoint commit and the tree, or depends on commit ancestry. Classification uses the
checkpoint evidence and the current content only.

**STEP 1.8 historical dependency file set.** The files and listings the STEP 1.8 validator actually reads, pins or
lists, derived reproducibly from `scripts/phase1_handoff.py` and the PHASE 1 manifest (verified read-only on
2026-10-05: every path the validator opens comes from a module constant — `EVIDENCE`, `PINNED_TEXTS`,
`HARVEST_TABLES`, the DCL anchors, the `src()` declarations, `READ_REGISTRY`, `FROZEN_MODULE` and the base-commit
listing):

| Part | Members | Role in STEP 1.8 | Derivation |
|---|---|---|---|
| D1 | the 105 files tracked at the base commit `6682940` under `data`, `docs`, `plans`, `scripts`, `src`, `tests`, without the append-only `README.md` and journal | immutability list (L1.4); every PHASE 1 read and pin (evidence 01–06 and reports, `PINNED_TEXTS`, the frozen module, the governance documents, the imported `src/config.py`, `src/loading.py`, `src/paths.py`) | `git ls-tree` of the base commit over `IMMUTABLE_ROOTS` minus `APPEND_ONLY`; equal to the manifest `files` (verified) |
| D2 | `scripts/phase1_handoff.py`, `plans/260925-roadmap-phase-0-10/execution-contract-step-1-8.md`, `plans/260925-roadmap-phase-0-10/execution-plan-step-1-8.md`, `docs/evidence/07-phase-1-handoff/evidence.json`, `docs/07-phase-1-handoff.md` | the validator itself, its pinned contract and plan, and the outputs it validates | module constants outside the base tree; manifest `handoff_provenance` and `regression.HANDOFF_EVIDENCE_SHA256` |
| D3 | the raw files of `loading.RAW_FILE_SPECS` | raw integrity (L1.1) and the `READ_REGISTRY` reads | `src/loading.py`, `READ_REGISTRY` |
| D4 | the file names under `docs/evidence/07-phase-1-handoff/` | image check (L4.9) | `fig_dir` listing |
| D5 | the file names under `data/interim`, `data/processed`, `artifacts` | boundary listing (L1.6) | `boundary_listing()` |

The journal is read from the base-commit object (`git show`), not from the tree, and is outside the set; `README.md`
and the journal are append-only by the manifest rule. Files created after the base commit and not in D2 — STEP 2.x
code, tests, evidence and reports, including all STEP 2.8 Pha B files — are outside the set and never block the
classification. Pha B and the governance commit write nothing under D4 or D5.

**Checkpoint evidence.** R1 records, in the threshold evidence, the STEP 1.8 checkpoint: the SHA-256 of every D1–D3
file, the D4 and D5 listings, the STEP 1.8 gate results and printed details with their R1 classification
(implementation regression 0), the governance snapshot 59 · 11 · 8, the manifest SHA-256, the base commit and, for
traceability only, the commit SHA of the code R1 ran on.

**Classification (`historical checkpoint boundary`, STEP 1.8 only):**

VALID HISTORICAL CHECKPOINT + APPROVED GOVERNANCE DELTA + NO OTHER HISTORICAL DEPENDENCY CHANGE + EXPECTED ERROR/DIFF
SHAPE = historical checkpoint boundary. If any term fails, the class is not used and the failure is classified by
the existing rules, normally as an implementation regression.

1. Valid historical checkpoint: the checkpoint evidence exists, is complete and records implementation regression 0
   under 59 · 11 · 8.
2. Approved governance delta: among D1–D5, the only content that differs from the checkpoint is
   `docs/quyet-dinh-da-chot.md` and `docs/00-pham-vi-du-an.md`, and the current governance counts equal the
   reconciled `EXPECTED_GOVERNANCE` and differ from the checkpoint snapshot.
3. No other historical dependency change: all non-governance historical pins recorded by the STEP 1.8 checkpoint
   remain unchanged — the manifest pins of every other D1 file, the manifest file itself, the handoff pinned texts
   and evidence of D2, the frozen-module pin, the STEP 1.8 `PINNED_TEXTS` and `EVIDENCE` pins other than the two
   governance documents, the raw-file pins of D3 and the listings of D4 and D5.
4. Expected error/diff shape: for each STEP 1.8 gate, the delta from the accepted STEP 1.8 checkpoint detail is
   limited to the two approved governance files and/or the expected DCL-1 anchor effect. Files already present in an
   accepted historical detail (for example `plans/260925-roadmap-phase-0-10/plan.md` in L1.3) stay and are not part
   of the delta. The DCL-1 anchor effect is exactly the validator's `AnchorError` for the DCL-1 anchor in
   `docs/00-pham-vi-du-an.md` and the resulting "recomputation stopped" details, recorded verbatim. Manifest problems
   are accepted in this shape only when each names one of the two governance files.

A finding whose detail and own cause are unchanged since the checkpoint keeps its existing class (for example a
previously accepted finding whose own cause check still holds); manifest problems that name only the two governance
files are attributed to the governance delta, not counted against it. The own cause checks of the previously
accepted findings (for example L1.5 and L4.19) stay in force. STEP 2.1–2.7 keep their existing rules; the new class
never applies to them.

**Schema evolution (F2).** `CLASSES[0]`–`CLASSES[3]` keep their order, names, reason codes and semantics; the new class
is appended as `CLASSES[4]`. The tally has five entries and is computed from the actual classification output; no
expected tally is hard-coded in production logic, and the fifth entry grows only when a T4 event is classified.
Expected tally before the governance commit: 0 · 6 · 8 · 5 · 0. Exactly one existing test is affected:
`tests/test_audit_features.py::test_the_tally_is_read_from_the_printed_tables` (it parses a four-class output). It is
updated to the five-class schema — `(0, 6, 8, 5)` → `(0, 6, 8, 5, 0)` with a fifth table line, and the negative
fixture `(-1, 6, -1, -1)` → `(-1, 6, -1, -1, -1)`. This is an approved schema evolution of the regression
classification, not a change to hide a regression: no test is deleted, no assertion weakened, no semantics of the
four existing classes changed. The exact R4 expectation is written into the contract after the governance commit
content is confirmed at CP5 and before R4 runs.

Non-blocking provenance observation: the manifest field `changed_in` of `docs/quyet-dinh-da-chot.md` lists `ca1a89f`,
`4791de8` and `620a0e8`, while `git log` also shows `3336aa1`; the pinned SHA-256 matches the file, so the manifest
stays as it is.

### 4.14 Evidence schema (`docs/evidence/15-quality-leakage-audit/threshold/evidence.json`)

| Key | Content |
|---|---|
| `step`, `part`, `title`, `verdict` | `STEP 2.8`, `threshold`, title, PASS or STOP |
| `b4` | reference `CP3-2026-10-05/B4`; family and version; the mandatory statement; the configuration of §4.2; early stopping `none`; class-imbalance handling `none`; seed; threads |
| `resolved_configuration` | the asserted booster parameters; per-fold equality flags |
| `preprocessing` | the encoder configuration; numeric passthrough; 365243 untreated |
| `inputs` | feature table SHA-256 (REUSED from evidence 14); draft contract SHA-256 `7e323c5f…`; evidence 15 part SHA-256 holding the eligibility; `splits.json` SHA-256 |
| `features` | 503 source features (460 · 43), their SHA-256 in contract order, numeric 488, string 15, the three excluded INELIGIBLE names; per fold the encoded columns and the mapping SHA-256 |
| `oof` | `sha256`, `ids_sha256`, `folds_sha256`, fold order, the serialization specification |
| `metrics` | K = 5 folds of the existing StratifiedKFold split. `AUC_k = roc_auc_score(y[fold == k], oof[fold == k])` for k = 0…4; `mean = (1/5) Σ AUC_k`; `std = sqrt(Σ (AUC_k − mean)² / (5 − 1))`, i.e. `ddof=1`; `pooled = roc_auc_score(y, oof)` on the full OOF vector. The formulas and `ddof=1` are written in the evidence |
| `boundaries` | "baseline AUC is not a PHASE 3 comparison point."; not a final model; no calibration; no threshold yet; Development only |
| `resources`, `environment` | wall time, peak memory; Python, numpy, pandas, scikit-learn, LightGBM, OS, architecture |
| `governance` | the counts of the current snapshot |
| `step18_checkpoint` | written at R1 (§4.13): SHA-256 of every D1–D3 file, the D4 and D5 listings, the STEP 1.8 gate results, details and classification, the snapshot, the manifest SHA-256, the base commit; the commit SHA as provenance only |

Never stored: row-level probabilities, feature importance, SHAP, feature ranking, per-class counts or any statistic
outside this list. After CP4 the threshold rule, value and Owner reference are added; after CP5 the DEC reference.

### 4.15 Validation gates and STOP conditions

- `validate` runs G1–G16 for both parts and G20–G23 for the threshold part; G17 determinism, G18 pytest and G19
  regression run separately; G24 after CP4; G25 and G26 after CP5 and the reconciliation (contract §K).
- Expected regression tally before the governance commit, with the five classes of §4.13: 0 · 6 · 8 · 5 · 0,
  historical determinism PASS ×5. After the governance commit: the R4 expectation written into the contract once the
  governance commit content is confirmed at CP5.
- STOP on: any failed gate; a configuration or resolved parameter other than B4; an early-stopping hook, `eval_set`,
  second model, tuning, ablation, SHAP or importance in the code; any Holdout access or `unlock_count` ≠ 0; a row
  outside Development; a feature outside the eligible set; non-deterministic output; a resource stop; an
  implementation regression or an unexpected tally; an existing test failing.
- **Rollback:** every Pha B output is uncommitted until commit 2, so a stopped run leaves only working-tree changes,
  which are reported and kept for the Owner; nothing is deleted, rewritten or committed without an Owner decision.
  Pha A outputs and commit 1 are not touched.

## 5. Verification sequence

**Pha A** (snapshot 59 · 11 · 8):

1. targeted tests, then the full suite;
2. snapshot of raw, sealed metadata, split artifacts, evidence and reports 01–14, Development files;
3. `build` (wall time, peak memory);
4. `validate` — G1–G16 for Pha A;
5. `determinism` — G17;
6. `regression` — expected 0 · 6 · 8 · 5, historical determinism PASS ×5 (G19);
7. snapshot again; exposure and write-scope checks; `git diff --check`; Cf/Cc scan.

**Pha B** (snapshot 59 · 11 · 8 until the governance commit):

1. targeted tests, then the full suite;
2. snapshot as for Pha A, plus the Pha A outputs of commit 1;
3. `build` of the threshold part (one baseline run; wall time, peak memory);
4. `validate` — G1–G16 for both parts, G20–G23 for the threshold part;
5. `determinism` — G17 for both parts (two baseline runs);
6. `regression` — expected 0 · 6 · 8 · 5 · 0 (five classes, §4.13), historical determinism PASS ×5 (G19);
7. snapshot again; Holdout boundary, exposure and write-scope checks; `git diff --check`; Cf/Cc scan;
8. stop for CP4; after CP4 and CP5 (T4 (c) already implemented and tested): G24, frozen contract, G25, R1,
   commits 2 and 3, the reconciliation, `validate`, R4 against the expectation written into the contract, G26,
   commit 4.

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
| One-hot boundary | on synthetic data, a category present only in the held-out fold encodes as all zeros; a missing value present in fold-train is its own column; the encoder categories equal the fold-train values |
| Resolved configuration | the booster parameter block equals B4; any other value, an `eval_set` or an early-stopping callback stops the run |
| Source-level eligibility | G23 fails for a missing or extra source feature, an INELIGIBLE feature, an encoded column without a source or with two sources |
| OOF hash | the SHA-256 follows the serialization of plan §4.7; a changed order, dtype or value changes it; ids and folds hashes bind the order to the membership |
| Baseline evidence | holds the mandatory statements and no row-level probability, importance, SHAP or ranking |
| T4-01 positive | valid checkpoint, only the two approved governance files changed, the expected DCL-1 `AnchorError` → historical checkpoint boundary |
| T4-02 negative | valid checkpoint, another file of the STEP 1.8 dependency set (D1–D3) changed → not historical checkpoint boundary |
| T4-03 negative | valid checkpoint, a non-governance historical pin mismatched (manifest, handoff pinned text, frozen module, other pin) → not historical checkpoint boundary |
| T4-04 negative | valid checkpoint, an unexpected exception or another anchor → not historical checkpoint boundary |
| T4-05 negative | no checkpoint evidence, or incomplete evidence → not historical checkpoint boundary |
| T4-06 negative | checkpoint evidence with implementation regression > 0 → not historical checkpoint boundary |
| T4-07 neutral | a Pha B source, test or artifact outside the STEP 1.8 dependency set added or changed → does not prevent a valid classification |
| T4-08 positive | valid checkpoint, approved governance files changed, DCL-1 anchor preserved, only the expected governance and hash delta → consistent with T4 (c): the delta-only findings in the new class, unchanged findings in their existing class |
| T4 no SHA rule | the classifier holds no commit-SHA comparison, `git diff` or ancestry call; the commit SHA appears only as a provenance field |
| Tally schema | the four existing classes keep order, names and reason codes; the fifth is appended; `tally` returns five entries computed from the output; the one affected test is updated as in §4.13 |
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
| Pha B baseline | preliminary estimate only, about 4–6 GB; the actual peak RSS is authoritative | the feature table plus a dense one-hot fold-train of about 197,000 × 620; one thread; build once, determinism twice |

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
| LightGBM read as a preferred model | mandatory statement; no performance claim; baseline AUC is not a PHASE 3 comparison point |
| Hidden tuning through defaults | every parameter written explicitly and asserted from the booster |
| Encoder vocabulary from the whole Development | fit inside fold-train; G22 and the one-hot boundary test |
| Governance commit breaking the STEP 1.8 accepted findings and recomputation (T4) | Owner decision (c): historical checkpoint boundary, implemented and tested before CP5; no suppression, no SHA allow-list, no PHASE 1 change |

## 10. Open points

| Point | Status |
|---|---|
| CP1 | Approved with conditions 2026-10-05 (contract §S); Pha A starts on the Owner's next order |
| CP2 — eligibility of each group | Owner-decided 2026-10-05 (contract §S, CP2 rows) |
| CP3 — B4 | Approved 2026-10-05 (contract §H, §S) |
| Pha B plan | Approved 2026-10-05; Pha B ran to CP4 (contract §S, row Pha B approval) |
| Standard deviation of the fold AUC | Owner-decided 2026-10-05: `ddof=1` |
| T4 | Owner-decided 2026-10-05: option (c), historical checkpoint preservation (§4.13); implemented and tested before CP5 is acted on |
| CP4 — threshold rule and value | Owner-decided 2026-10-09: `mean_5fold_development_roc_auc >= 0.90`, an investigation trigger only (contract §S, row CP4 trigger); recorded in `threshold/evidence.json`, checked by G24 |
| CP5 — threshold DEC and governance commit content | Done: DEC-060 text approved 2026-10-09 and written in commit 3 (`cb9d98d`); item 1 removed from §13 of `docs/00-pham-vi-du-an.md` and from the "Chưa chốt" table of `docs/quyet-dinh-da-chot.md`; no DEC for this bookkeeping; reconciliation, R4 and the `FINAL` package state recorded in commit 4 (`22481c6`) (§11.6) |
| Frozen contract | Frozen at `0f9e26a1…` in commit 2 (`a302301`); effective after the final validation of C6 (package `FINAL`, commit `22481c6`). The change from "after CP4" to "after CP5" in contract §F is an Owner-approved lifecycle clarification, not a new DEC |

## 11. CP5 — execution plan

Approved by the Owner on 2026-10-09 (contract §S, rows CP5); C0–C3 authorized, every later step waits for its own
Owner approval. Paths are authoritative: `scripts/audit_features.py`, `src/pipeline/regression.py`,
`src/pipeline/leakage_baseline.py`. No main-tree baseline build; the only fits are the two temporary G17 builds.

### 11.1 Phases

| Pha | Work | Files | Gate | Stop |
|---|---|---|---|---|
| C0 | Read-only preflight: working tree, SHA-256 of code, evidence, reports, governance files and the four Owner files; `unlock_count` 0; AC power; no staged file; scratchpad backups | none | every value equals the CP4 state | before any edit |
| C1 | Contract (status, language, §I, §K, §L, §M.1, §Q, §R, §S, §S.1); this section; journal draft with separate provenance and runtime-observation sections, never staged before commit 5 | contract, plan, journal | `git diff --check`; Cf/Cc scan | — |
| C2 | Code and tests (§11.2) | `scripts/audit_features.py`, `tests/test_audit_features.py` | targeted tests, full suite, `tests/test_code_hygiene.py`; `src/pipeline/regression.py` and `src/pipeline/leakage_baseline.py` byte-identical | — |
| C3 | `record-threshold` → `freeze-contract` → `regression --record-checkpoint` (final R1) → `validate` → `determinism` (G17) | threshold evidence, `docs/15-leakage-threshold.md`, package index, `feature_contract.json` | R1 tally 0 · 6 · 8 · 5 · 0 and the 53 gates of contract §M.1; G1–G26 PASS (G26 at 59 · 11 · 8); G17 PASS over five canonical files and the frozen contract | **Owner review before commit 2** |
| C4 | Commit 2 with the staged paths of contract §R; each committed blob equals its raw R1 fingerprint | — | — | — |
| C4b | `tests/test_regression.py` made snapshot-aware (contract §P exception); full suite with the governance edits (state B) and with the two governance documents temporarily at `HEAD` from a verified backup (state A); commit 2b with the test, the contract and this plan | `tests/test_regression.py`, contract, plan | full suite and hygiene in both states; restored hashes `84b499b6…` / `bcc8ae4b…` | **Owner approval before commit 2b** |
| C5 | DEC-060 and the dated updates written after the Owner approves the exact text; commit 3 with the two governance files only; full suite | governance files | `governance_counts()` = 60 · 12 · 7; the text requirements of contract §M.1 | **Owner approval of the text** |
| C6 | `EXPECTED_GOVERNANCE` line → `refresh-governance` → `validate` (G26 PENDING) → `regression --record-r4` → `validate` → `finalize-package` → `validate` | `scripts/audit_features.py` (one line), both parts, package index, both reports 15 | R4 = 0 · 11 · 8 · 1 · 36; G1–G26 PASS | **Owner review before commit 4** |
| C6b | Commit 4 had one failing test: `test_refresh_points_the_threshold_part_at_the_rewritten_quality_part` depended on the repository's governance snapshot and package state; the test and its helper changed under the narrow contract §P exception; commit 4b changes `tests/test_audit_features.py` only | `tests/test_audit_features.py` | after the fix: the test, the full suite, `tests/test_code_hygiene.py` and `git diff --check` pass | **Owner approval of the exception, the diff and commit 4b** |
| C7 | Read-only independent review in a fresh context, report under `plans/reports/`, commit 5 with the journal, the report and the status lines | journal, report, contract, plan | no Critical, High or Medium finding | **Owner approval before commit 5**; the Owner pushes |

### 11.2 Code changes (C2)

- `THRESHOLD_DECISION["dec"] = "DEC-060"`; G24 checks the field.
- `EXPECTED_TALLIES = {(59, 11, 8): (0, 6, 8, 5, 0), (60, 12, 7): (0, 11, 8, 1, 36)}`, selected by
  `EXPECTED_GOVERNANCE`.
- Frozen contract: a pure function of the draft contract, `ELIGIBILITY_DECISIONS`, the F-04 text, the CF-SAME-PERSON
  destination and the threshold record; written by `build` and by `freeze-contract`; no governance counts. G25 checks
  the fourteen fields, the header provenance, eligibility, F-04, destination, the mirrored rule and reference, and the
  SHA-256 pinned in the package index.
- Package index: `pending` and `state` derived from what exists; `FINAL` only through `finalize-package` once the
  frozen contract exists, R4 is recorded and the counts are reconciled. G15 accepts `PARTIAL` with a frozen contract and
  `FINAL` only in that state.
- R1 records the raw SHA-256 of the three code files and the masked SHA-256 of `scripts/audit_features.py`, in which
  exactly one line matching `^EXPECTED_GOVERNANCE = \(\d+, \d+, \d+\)$` is masked. G26 checks by snapshot (contract §K).
- Non-fitting modes: `freeze-contract`, `refresh-governance` (keeps `resources`), `regression --record-r4`,
  `finalize-package`. `record-threshold` keeps its role.
- Eligibility input (Option A): `refresh-governance` writes the quality part first, then sets the threshold part's
  `inputs.eligibility.sha256` to the SHA-256 of that part, then writes the package index. G23 also fails when
  `inputs.eligibility` names another path or a hash other than that of the current quality part.
- Report headers render the state stored in the package index (`PARTIAL` when no index exists); `notes.partial` stays
  as the historical Pha A note.
- `determinism` also compares `feature_contract.json`. `ALLOWED_STATUS` and the write-scope check include it.
- Tests: the expected-tally test asserts `EXPECTED_TALLIES[(59, 11, 8)]` and checks both snapshots; new tests for G24,
  G25, G26 at both snapshots, masking, the non-fitting modes (a fit raises), the package state and the report header;
  for Option A, G23 accepting the current eligibility hash and rejecting a stale or misplaced one, and
  `refresh-governance` pointing the threshold part at the rewritten quality part with a consistent package index.

### 11.3 Permitted hash changes

| File | Commit 2 | Commit 3 | Commit 4 |
|---|---|---|---|
| `docs/evidence/15-quality-leakage-audit/threshold/evidence.json` | DEC reference, final R1 | — | governance, eligibility input (Option A), R4; verdict unchanged (PASS) |
| `docs/evidence/15-quality-leakage-audit/quality-leakage/evidence.json` | unchanged | — | governance; verdict unchanged (PASS) |
| `docs/evidence/15-quality-leakage-audit/evidence.json` | changes | — | governance, part SHA-256, `FINAL` |
| `docs/15-leakage-threshold.md` | changes | — | changes |
| `docs/15-quality-leakage-audit.md` | unchanged | — | changes |
| `docs/evidence/15-quality-leakage-audit/feature_contract.json` | new | — | unchanged |
| `scripts/audit_features.py` | changes | — | the `EXPECTED_GOVERNANCE` line |
| `src/pipeline/regression.py`, `src/pipeline/leakage_baseline.py` | committed unchanged from the reviewed working tree | — | — |
| `tests/test_audit_features.py`, contract, plan | change | — | — |
| `docs/quyet-dinh-da-chot.md`, `docs/00-pham-vi-du-an.md` | — | change | — |
| Journal | — | — | — (commit 5) |

Commit 2b changes `tests/test_regression.py`, the contract and this plan only; no evidence, manifest or governance
document. Commit 4b changes `tests/test_audit_features.py` only; no code, evidence, contract, plan or journal.

`data/`, `artifacts/`, evidence 01–14, STEP 2.1–2.7, the Holdout seal (`unlock_count` 0) and the four Owner files never
change. Any other hash change stops the work.

### 11.4 Resources

Under `caffeinate -ims`, on AC power, one heavy job at a time: G17 about 2 × 85 s and 9–10 GB; each regression (R1, R4)
about 33 minutes and 10.7 GB; `validate` about 25 s and 4.3 GB. Above 16 GB a warning, above 24 GB a stop; rows,
features, folds, seed and the B4 configuration are never reduced or changed to save memory.

### 11.5 Status before commit 2

Observed on 2026-10-09 on the Option A code (`scripts/audit_features.py` `f21bec43…`, `tests/test_audit_features.py`
`6617f96b…`; the two `src/pipeline` files unchanged): 488 tests passed; final R1 G19 PASS with 0 · 6 · 8 · 5 · 0, the
53 STEP 1.8 gates and 110 dependency files equal to the reference of contract §M.1, code fingerprints recorded;
`validate` PASS 24 · FAIL 0 (G1–G16, G20–G26 and the verdict check), exit 0, full output kept; G17 PASS with two
temporary builds and six identical files; AC power throughout. Commit 2 waits for the Owner's approval of the staged
paths; C5 and later are not started.

Commit 2 `a30230145893e5236742264d22e75bf270241938` was created and verified by C4 on 2026-10-09. The approved
governance edits then made the manifest test fail (one failure in the full suite); C4b makes that test snapshot-aware.
Commit 2b waits for the Owner's approval of the staged paths; commit 3 stays the two governance documents.

### 11.6 Final status

Commits (Git times, +07; each parent is the previous commit): 2 `a302301` 2026-10-09 23:09:06, "feat: record
leakage-warning trigger and freeze feature contract"; 2b `d3043fc` 23:51:46, "test: accept the approved governance
snapshot in the manifest test"; 3 `cb9d98d` 23:56:57, "docs: record leakage-warning threshold decision" (DEC-060,
counts 60 · 12 · 7); 4 `22481c6` 2026-10-10 16:52:40, "chore: reconcile leakage audit evidence with the governance
update"; 4b `694b7be` 17:36:12, "test: decouple the refresh test from the live governance snapshot".

From the run logs, kept outside the repository: `refresh-governance`; `validate` PASS 23 · FAIL 0 · PENDING 1 (G26, R4
not recorded); R4 G19 PASS, implementation regressions 0, tally 0 · 11 · 8 · 1 · 36 at 60 · 12 · 7 as expected;
`validate` PASS 24 · FAIL 0; `finalize-package` → `FINAL` (PASS 24 · FAIL 0); `validate` PASS 24 · FAIL 0, and again
after commit 4. The repository holds what these runs wrote (the R4 record and the package state `FINAL`), not their
gate lines.

Process error: the full suite was not run before commit 4, against §5; the review found 1 failed, 500 passed at commit
4; commit 4b fixed the test. At `694b7be` the read-only independent review in a fresh context reran the full suite
(501 passed), `tests/test_code_hygiene.py` (21 passed) and `git diff --check` (clean); it did not rerun `validate`
G1–G26, which reads `data/`. Frozen contract `0f9e26a1…` and PHASE 1 manifest `f07884b3…` unchanged; `unlock_count`
0; the Holdout was not read.
