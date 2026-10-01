# STEP 2.2 Execution Contract — Development/Holdout split and Holdout seal

**Status:** `[OWNER-APPROVED]` 2026-10-01 — Owner decisions O-1 … O-5 approved; cook authorized for STEP 2.2 only.
**Execution plan:** [`execution-plan-step-2-2.md`](execution-plan-step-2-2.md)
**PHASE plan:** [`execution-plan-phase-2.md`](execution-plan-phase-2.md)
**Baseline:** `HEAD = f10668c` (STEP 2.1 checkpoint) · `origin/main = 3149051` · tag `phase1-closed` → `5ef25a0`
**Governing decisions:** DEC-008, DEC-014, DEC-028, DEC-041, DEC-045, DEC-049, DEC-050, DEC-051, DEC-053;
proposed DEC-055, DEC-056, DEC-057 (Appendix A)

---

## Document control

| Item | Value |
|---|---|
| Language | English — project convention from STEP 1.6 onward; DEC drafts in Appendix A stay Vietnamese, the registry language |
| Hierarchy | PHASE → STEP → PHA (DEC-002) |
| Source of the rules | Owner review of the STEP 2.2 brainstorm, 2026-10-01, points 1–16 (cited below as OR-1 … OR-16) |
| Decisions created by this document | none. DEC-055 … DEC-057 were approved by the Owner (O-2, 2026-10-01) and recorded in the registry at cook time |
| `BUILD_DATE` | `2026-10-01` — governance metadata in this contract only; never written into any artifact, evidence or report; the clock is never read |

## Provenance and reconciliation notes

These notes record facts found during planning. None of them changes a historical document.

| # | Note |
|---|---|
| P1 | The PHASE 1 handoff document is `docs/07-phase-1-handoff.md`. `docs/08-*` belongs to STEP 2.1. No file `docs/08-phase-1-closure.md` exists. |
| P2 | The unlock log `docs/evidence/09-holdout-seal/unlock_log.json` does not exist before STEP 2.2. DEC-051 fixes its path and its initial state; STEP 2.2 creates it. |
| P3 | PEC-B-07 says the split is committed before the first target-conditioned operation. The stratified split is itself target-conditioned. Reading applied here: the STEP 2.2 split is the only target-conditioned operation permitted on the full source. Its membership is committed (evidence hashes) before any other target-conditioned operation, and every later target-conditioned operation runs on Development only. |
| P4 | DEC-041 says `src/config.py` still lists `HOLDOUT_RATIO` and `N_FOLDS` in an unresolved block. That block no longer exists; the sentence is a historical statement and is not edited. STEP 2.2 reads `SEED`, `HOLDOUT_RATIO`, `N_FOLDS`, `ID_COLUMN` and `TARGET_COLUMN` from `src/config.py` unchanged. |
| P5 | Fold assignment belongs to STEP 2.2: `execution-plan-phase-2.md` §5 (gate "stratified folds"), PEC-B-10 and PEC-D-06 ("check the proportions, the folds and the seed"). |
| P6 | `execution-plan-phase-2.md` still says "No STEP has started" in its status line. The line is stale but outside this STEP's scope and is not edited. |

---

## A. Scope and non-scope

**Scope.** Read `SK_ID_CURR` and `TARGET` from the staged `application_train`; create one stratified 80/20
Development/Holdout split; assign five stratified folds on Development; write the Development split
artifact and the Holdout ID file; seal the Holdout by hash; create the initial unlock log; provide the
access-control loader; produce evidence and the report.

**Non-scope.** No feature, cleaning, imputation, encoding, scaling, clipping or aggregation. No statistic
beyond the split counts of §J. No model, tuning, calibration, threshold, SHAP or model comparison. No
Holdout unlock, no edit of the real unlock log after creation. No write under `data/processed/`. No
resolution of any `[CHƯA CHỐT]` or `[UNRESOLVED]` item (OR-10).

## B. Input artifact and pre-read integrity gate

| Item | Value |
|---|---|
| Input | `data/interim/application_train.parquet`, columns `SK_ID_CURR` and `TARGET` only (OR-12) |
| Not read for the split | any CSV under `data/raw/`; any other column; any other table |
| Reference | `docs/evidence/08-input-staging/evidence.json` · `tables.application_train.csv.parquet` — `sha256 = eaad092c6c7e5fd4c66fc62dd1511001741397848a1994825dc633fd39f74b15`, `rows = 307511` |
| Pin of the STEP 2.1 evidence | `docs/evidence/08-input-staging/evidence.json` SHA-256 `d8ce45e401931142080d2cbdfc9eb1e816a2ebce5e946c1a2a96a9fdf8d8668a` (measured at `f10668c`) |
| PHASE 1 pins | `docs/evidence/01-khao-sat-application-train/evidence.json` `6d62d55c…26d5` (class counts) and `docs/evidence/07-phase-1-handoff/evidence.json` `bbf9a42c…2b76` |

Order of checks; any failure stops before the Parquet file is opened:

1. Raw integrity 8/8 through `verify_raw_data()`. Hashing the raw files is integrity access (OR-2a); no
   raw content is used for the split.
2. The three evidence pins above are intact.
3. Evidence 08 records `verdict = PASS` and `n2.groups = 0` (DEC-049).
4. SHA-256 of `data/interim/application_train.parquet` equals the evidence 08 value.

## C. Deterministic ordering

- After reading, rows are sorted by `SK_ID_CURR` ascending (OR-1). The split input is therefore
  independent of the file row order.
- Development is sorted by `SK_ID_CURR` ascending before fold assignment.
- Every membership text (§F) lists IDs in ascending order.

## D. 80/20 stratified split

```
order   = source sorted by SK_ID_CURR
dev_pos, hold_pos = sklearn.model_selection.train_test_split(
    arange(N), test_size=HOLDOUT_RATIO, stratify=order[TARGET],
    random_state=SEED, shuffle=True)
```

- Unit: `SK_ID_CURR` (DEC-050); each row of `application_train` is one `SK_ID_CURR`.
- Parameters come from `src/config.py`: `HOLDOUT_RATIO = 0.20`, `SEED = 42`. No other seed is created
  (DEC-045).
- Stratification uses `TARGET` only; no feature value is read (OR-1, DEC-039).
- **DERIVED expectations, not hard-coded (OR-13):** N = 307,511; Holdout = ⌈0.2 · N⌉ = 61,503;
  Development = 246,008. Class and fold counts are computed and validated at build time only.
- The algorithm above is fixed by this contract. Any change to it, its parameters or its library needs an
  Owner decision before a build.

## E. Five-fold Development assignment

```
dev  = Development rows sorted by SK_ID_CURR
skf  = sklearn.model_selection.StratifiedKFold(n_splits=N_FOLDS, shuffle=True, random_state=SEED)
fold[test_index of split k] = k        for k = 0 … 4, in the order skf.split yields
```

- `N_FOLDS = 5`, `SEED = 42` from `src/config.py`.
- Folds exist on Development only. No Holdout ID is passed to `StratifiedKFold`, and no Holdout ID
  receives a fold (OR-1).
- Fold labels are integers 0 … 4.

## F. Membership authority (proposed DEC-057)

Canonical membership texts, UTF-8, LF line ends, one entry per line, trailing LF, IDs as decimal integers:

| Text | Content |
|---|---|
| `development_ids` | Development `SK_ID_CURR`, ascending |
| `holdout_ids` | Holdout `SK_ID_CURR`, ascending |
| `fold_assignment` | `<SK_ID_CURR>,<fold>` for Development, ascending `SK_ID_CURR` |

The SHA-256 of these three texts is the **membership hash set**, the primary evidence of the split (OR-7).

Rules:

1. Once the STEP 2.2 checkpoint is committed, the membership hash set in
   `docs/evidence/09-holdout-seal/evidence.json` is authoritative (OR-6).
2. A build into the project root that finds an existing `artifacts/splits.json`,
   `data/sealed/holdout_ids.parquet` or committed evidence 09 compares the recomputed membership hash set
   with them. Equal → it does not rewrite the sealed file. Different → **STOP**; nothing is written.
3. A missing sealed file (for example after a fresh clone) may be rebuilt only when the recomputed
   membership hash set equals the committed evidence; in the canonical environment its bytes must also
   equal the recorded file SHA-256.
4. No code path regenerates, overwrites, deletes or reseals the Holdout. There is no `--force` option.

## G. Holdout seal

| Artifact | Content | Committed |
|---|---|---|
| `data/sealed/holdout_ids.parquet` | one column `SK_ID_CURR` (`int64`), ascending, no index; writer options `PARQUET_OPTIONS` imported from `src/pipeline/staging.py` | no (`data/**`, `*.parquet` ignored) |
| `artifacts/splits.json` | parameters, source path and SHA-256, Development IDs and folds as two parallel ascending arrays, Holdout row count and `holdout_ids` SHA-256; canonical JSON; no Holdout ID | no (`artifacts/**` ignored) |

- `holdout_ids.parquet` holds **no `TARGET`** (OR-8).
- Seal hashes, computed right after writing and before evidence is written: the file SHA-256 (artifact
  bytes) and the content SHA-256, which equals the `holdout_ids` membership hash.
- **Seal scope statement**, written verbatim into evidence and report: *"The seal is a procedural
  governance seal, not encryption: `TARGET` of every Holdout customer remains in the raw source and the
  staged Parquet file. The seal makes any use of the Holdout detectable through the access-controlled
  loader, the committed unlock log, the recorded hashes and the static access scan."*
- STEP 2.3 and STEP 2.7 add the hashes of the Holdout feature blocks to their own evidence; STEP 2.2 seals
  membership only.

## H. Access-control loader (proposed DEC-055)

Only `src/pipeline/splits.py` knows the sealed paths. `src/paths.py` is not changed (OR-16).

**Access classes before PHASE 4 (OR-2):**

| Class | Permitted use | STEP 2.2 implementation |
|---|---|---|
| (a) Integrity | hashes, schema, row counts, ID integrity, disjointness and union checks | `integrity` functions in `splits.py` that read the Holdout ID file and return counts and hashes only, never IDs |
| (b) One-time stratified split | read `SK_ID_CURR` and `TARGET` of the full source to establish the split | the canonical build of §D |
| (c) Routed construction | STEP 2.3–2.7 process Holdout rows to build the sealed artifacts; no learned parameter, no cross-customer statistic for modelling, no tuning, calibration, threshold, model selection, SHAP or model comparison | not implemented here; STEP 2.3 adds its routing function to `splits.py` under its own contract |

**Reading of "one-time" in class (b).** The establishing read is the canonical build. The validate and
determinism re-executions recompute the split only to compare it with the stored membership. They never
write or replace it (§F), so they count as integrity access (a). This reading is listed for Owner
confirmation (§T, O-3).

**Functions** (names indicative; behaviour binding):

| Function | Behaviour |
|---|---|
| `make_split(frame)` | pure: §C, §D, §E; returns Development IDs, Holdout IDs and folds |
| `load_development(root)` | free access: Development `SK_ID_CURR` and `fold` from `splits.json` |
| `integrity_record(root, …)` | class (a): counts and hashes; no ID leaves the function |
| `open_holdout_ids(root, log_path, evidence_path)` | reads and checks the unlock log **first**, before touching the Holdout file; refuses unless the log holds exactly one valid unlock event; then checks both seal hashes against evidence 09; refuses on mismatch; only then returns the IDs |
| `record_unlock(log_path, event)` | refuses unless the log is in the initial state; requires `event["phase"] == "PHASE 4"` and a non-empty `event["authorization"]`; writes `unlock_count = 1` and the event; any further call refuses |
| `initial_unlock_log()` | `{"unlock_count": 0, "events": []}` |
| `access_scan(root)` | §L |

Every refusal raises one exception type, `HoldoutAccessError`, with a message that names the reason. No
bypass flag, no environment-variable override, and the PHASE is never inferred from the environment.

## I. Unlock governance boundary (proposed DEC-056)

- STEP 2.2 creates the real `docs/evidence/09-holdout-seal/unlock_log.json` with exactly
  `{"unlock_count": 0, "events": []}` in canonical JSON (OR-4). If the file already exists, it must equal
  this state; otherwise **STOP**. It is never overwritten.
- STEP 2.2 never calls `record_unlock` or `open_holdout_ids` against the real log. These functions are
  exercised only on temporary logs under `tmp_path` (OR-4). The validator may call `open_holdout_ids` on
  the real log only to confirm the refusal (gate G16). That call reads the log and nothing else.
- From STEP 2.2 to the end of PHASE 3: `unlock_count` must be 0 (OR-5).
- PHASE 4 alone may create one audited unlock event. A second unlock is rejected (OR-5).
- STEP 2.2 fixes only the two required event fields above. PHASE 4 may add fields. Nothing in STEP 2.2
  refers to a model, because no model exists in PHASE 2 (OR-5).

## J. Evidence schema

`docs/evidence/09-holdout-seal/evidence.json`, canonical JSON (`src/pipeline/evidence.py`):

```
{
  "step": "STEP 2.2",
  "title": "Development/Holdout split and Holdout seal",
  "provenance": {python, pandas, pyarrow, numpy, scikit_learn, parquet_writer_options,
                 raw_files: [{file, sha256}], pins: [{file, sha256}]},
  "raw_integrity": {before, after, sha256_unchanged},
  "source": {path, sha256, sha256_reference (REUSED, evidence 08), rows, distinct_ids, null_ids,
             columns_read, target_values, ordering,
             class_counts (NEW), class_counts_phase1 (REUSED, evidence 01 · B.lop_0 / B.lop_1)},
  "params": {seed, holdout_ratio, n_folds, split_function, fold_function, stratify, shuffle, source},
  "membership": {
    "hashes": {development_ids, holdout_ids, fold_assignment},
    "development": {rows, class_counts (NEW)},
    "holdout": {rows, class_counts (DERIVED = source − development; split-integrity evidence)},
    "folds": {sizes, class_counts (NEW), unassigned, multiple},
    "checks": {overlap, union_equals_source, missing, extra, duplicates_development, duplicates_holdout},
    "expected": {holdout_rows, development_rows, fold_sizes (all DERIVED from N and the ratio)}
  },
  "artifacts": {splits: {path, sha256},
                holdout_ids: {path, file_sha256, content_sha256, rows, columns}},
  "unlock_log": {path, sha256, state},
  "access_scan": {scope, allowed, violations},
  "notes": {same_person (verbatim DEC-050), seal_scope (§G), holdout_class_counts},
  "verdict": "PASS" | "STOP"
}
```

- Every number carries NEW, REUSED or DERIVED (DEC-053).
- Holdout class counts are DERIVED as source minus Development. They are labelled split-integrity
  evidence, not an analytical statistic for any model decision (OR-3).
- No timestamp, host name, absolute path, row-level data or ID list enters the evidence (minimum
  manifest: decision D9 of the brainstorm authorization).

## K. Report generation

`docs/09-holdout-seal.md` is rendered from evidence only (DEC-053). The validator re-renders it and
compares bytes (G18). Sections:

1. source and integrity;
2. split parameters;
3. membership counts and checks;
4. folds;
5. seal and hashes;
6. unlock log state;
7. access boundary and scan;
8. limitations — the verbatim DEC-050 sentence, the seal scope statement, and the static-scan limit of §L;
9. reproduction commands;
10. provenance.

## L. Static access scan

- **Scope:** every `.py` file under `src/`, `scripts/` and `tests/`, parsed with `ast`.
- **Violations:**
  - a string constant containing `data/sealed`, `holdout_ids`, `holdout_feature_table` or `unlock_log`;
  - a call to `open_holdout_ids` or `record_unlock`.
- **Corrective extension, 2026-10-01**, after the post-cook review found false negatives (HIGH-2):
  - markers are matched case-insensitively, in `str` and `bytes` constants;
  - any reference outside the owners to a gated name is a violation, whether it is a call, an attribute,
    a bare name or an import, including an aliased import. The gated names are `open_holdout_ids`,
    `record_unlock`, `HOLDOUT_IDS_REL`, `UNLOCK_LOG_REL` and `_holdout_ids_from_file`.
- **Allowed:**
  - `src/pipeline/splits.py`, which owns the paths;
  - `tests/test_holdout_seal.py`, whose literals are synthetic scan samples and whose fixtures use
    `tmp_path` only;
  - the single literal `"data/sealed"` in `scripts/prepare_inputs.py`, a STEP 2.1 existence guard that
    reads nothing. That file is not modified, and the allowance is for that literal only.
  - **Owner decision O-6 (2026-10-01)** clarifies the scope of this exception: it covers exactly lines
    439–440 of `scripts/prepare_inputs.py`, namely the existence check `"data/sealed"` and its runtime
    error message `"data/sealed exists"`.
    - Neither line reads the Holdout, opens the Holdout ID file, reads the unlock log or imports the
      loader.
    - The exception grants no Holdout access. No other Holdout path or data access is allowed in that
      file.
    - O-6 creates no DEC.
- **Separate scope scan of the STEP 2.2 code** (`splits.py`, `split_holdout.py`):
  - no import of `xgboost`, `lightgbm`, `catboost`, `shap`, `optuna`, `scipy` or `statsmodels`;
  - `sklearn` imported only for `train_test_split` and `StratifiedKFold`;
  - no call to `fit`, `fit_transform`, `fillna`, `clip`, `groupby`, `agg` or `get_dummies`.
- **Limit, stated in the report:** the scan is defense in depth, not proof. It detects literal sealed
  paths and references to the gated names. It does not detect a path built at runtime by other means.
  Single ownership of the paths and review cover that case.
- The scan also runs as a `pytest` test, so later STEPs inherit it.

## M. Test strategy

`tests/test_holdout_seal.py`. Synthetic data and `tmp_path` only. Never touches `data/sealed/`,
`artifacts/` or the real unlock log.

| Area | Tests |
|---|---|
| Split | disjoint; union equals the source; sizes and class tolerance within ±1; input row order does not change membership; same input gives the same membership hashes |
| Folds | partition Development; no Holdout ID in any fold; per-fold class tolerance within ±1; labels 0 … 4 |
| Gates | injected faults are detected: duplicate ID, null ID, `TARGET` outside {0, 1}, an ID in both partitions, a missing ID |
| Authority | a build over existing artifacts with a different membership stops and writes nothing; an equal membership leaves the sealed file untouched |
| Loader | refuses with the initial log; refuses on a malformed log; refuses on a seal hash mismatch; opens after one valid unlock on a temporary log; `record_unlock` refuses a second unlock, a wrong phase and an empty authorization; the log is checked before the Holdout file is read |
| Scan | flags each forbidden literal and call; accepts the allowed files; the real repository scan is clean |

The hygiene test (`tests/test_code_hygiene.py`) covers the new files.

## N. Determinism strategy

Three layers, never conflated:

| Layer | Evidence | Rule |
|---|---|---|
| M — membership | membership hash set (§F) | two builds with `PYTHONHASHSEED` 0 and 1 and the canonical build give identical hashes. Any difference: **STOP, absolute** (OR-7) |
| A — artifact bytes | SHA-256 of `splits.json`, `holdout_ids.parquet`, `unlock_log.json` | identical across the two builds and the canonical outputs in the project's canonical environment (`requirements.txt`). Equal M with different A: investigate the cause; in the canonical environment this is a **STOP**, never a warning (OR-7) |
| E — metadata | evidence JSON and report bytes | identical across builds; no clock, host or absolute path; `BUILD_DATE` only in this contract |

## O. Failure and STOP conditions

Every condition below is a STOP: report the evidence, write nothing further, and wait for the Owner.

| # | Condition | Gate |
|---|---|---|
| S1 | Raw integrity problem, or raw SHA changed | G1, G2 |
| S2 | Broken pin (PHASE 1 evidence 01 or 07, or STEP 2.1 evidence 08) | G3 |
| S3 | Source Parquet SHA differs from evidence 08; evidence 08 not PASS; N2 groups > 0 | G4 |
| S4 | Rows ≠ 307,511 (REUSED), null ID, or duplicate ID in the source | G5 |
| S5 | `TARGET` null or outside {0, 1}; class counts ≠ PHASE 1 | G6 |
| S6 | Overlap > 0; union ≠ source; missing > 0; extra > 0; duplicates > 0 | G7–G9 |
| S7 | Size or class tolerance exceeded | G10, G12 |
| S8 | Folds do not partition Development, or a Holdout ID has a fold | G11 |
| S9 | Membership differs from stored or committed membership | G13, §F |
| S10 | Seal hash mismatch | G14 |
| S11 | Unlock log not in its initial state, or the loader does not refuse | G15, G16 |
| S12 | Access-scan or scope-scan violation | G17, G23 |
| S13 | Report not equal to its rendering | G18 |
| S14 | Determinism failure in layer M, A or E | G19 |
| S15 | Write outside the allowed paths, or an unexpected file | G20 |
| S16 | Test failure | G21 |
| S17 | DEC or `[CHƯA CHỐT]` counts differ from the expected values | G22 |
| S18 | A governance conflict, or a needed decision missing | PEC-B-06 |

## Validation gates

| Gate | Check |
|---|---|
| G1 | Raw integrity 8/8 before the build |
| G2 | Raw integrity 8/8 after the build; raw SHA-256 unchanged |
| G3 | Pins intact: evidence 01, 07, 08 |
| G4 | Source Parquet SHA equals evidence 08; evidence 08 `PASS`; N2 groups 0 |
| G5 | Source rows = 307,511 (REUSED); distinct `SK_ID_CURR` = rows; null IDs 0 |
| G6 | `TARGET` ⊆ {0, 1}, no null; class counts equal PHASE 1 (REUSED) |
| G7 | Development ∩ Holdout = ∅ |
| G8 | Development ∪ Holdout = source ID set; missing 0; extra 0 |
| G9 | Duplicates 0 in each partition; n_dev + n_holdout = N |
| G10 | \|n_holdout − r·N\| < 1; for each class c, \|holdout_c − r·N_c\| ≤ 1 |
| G11 | Every Development ID in exactly one fold 0 … 4; no Holdout ID in a fold; fold sizes ∈ {⌊D/5⌋, ⌈D/5⌉} |
| G12 | For each fold and class c, \|fold_c − D_c/5\| ≤ 1 |
| G13 | Recomputed membership hash set = evidence = `splits.json` = Holdout file content |
| G14 | Holdout file SHA-256 and content SHA-256, and `splits.json` SHA-256, equal evidence |
| G15 | Real unlock log equals the initial state; SHA equals evidence; `unlock_count = 0` |
| G16 | `open_holdout_ids` refuses on the real log |
| G17 | Static access scan clean |
| G18 | Report equals the rendering of the evidence |
| G19 | Determinism layers M, A and E (§N) |
| G20 | Writes only in the allowed paths (§P); no unexpected file |
| G21 | `pytest` passes, including the hygiene test and `tests/test_holdout_seal.py` |
| G22 | Governance counts: DEC 57 · DEC-049+ 9 · `[CHƯA CHỐT]` 8, after Pha 0 records DEC-055 … 057 |
| G23 | Scope scan of the STEP 2.2 code (§L) |

## P. Allowed files

| File | Change | Committed |
|---|---|---|
| `src/pipeline/splits.py` | new | yes |
| `scripts/split_holdout.py` | new | yes |
| `tests/test_holdout_seal.py` | new | yes |
| `docs/09-holdout-seal.md` | new, generated | yes |
| `docs/evidence/09-holdout-seal/evidence.json` | new, generated | yes |
| `docs/evidence/09-holdout-seal/unlock_log.json` | new, generated in the initial state | yes |
| `plans/260925-roadmap-phase-0-10/execution-contract-step-2-2.md`, `execution-plan-step-2-2.md` | new (this planning round); status updates at review | yes |
| `plans/260925-roadmap-phase-0-10/nhat-ky-thuc-thi.md` | append only (Pha 0 entry, STEP 2.2 result) | yes |
| `docs/quyet-dinh-da-chot.md` | Pha 0 only: DEC-055 … 057 and their index rows, as approved | yes |
| `artifacts/splits.json` | new | no |
| `data/sealed/holdout_ids.parquet` | new | no |

The directories `artifacts/` and `data/sealed/` are created by the build, when first needed (DEC-014). No
`.gitkeep` is added.

## Q. Forbidden files

- `data/raw/*` and `data/interim/*.parquet`;
- `data/processed/`, where nothing is written;
- every PHASE 1 artifact (`docs/00` … `docs/07`, their evidence, PHASE 1 scripts, `plan.md`), per PEC-B-14;
- every STEP 2.1 file:
  - `src/pipeline/evidence.py`, `staging.py`, `duplicates.py`;
  - `scripts/prepare_inputs.py`;
  - `tests/test_staging.py`, `tests/test_duplicates.py`;
  - `docs/08-input-staging.md`, evidence 08;
  - `execution-contract-step-2-1.md`, `execution-plan-step-2-1.md`;
- `src/config.py`, `src/paths.py`, `src/loading.py`, `requirements.txt`, `.gitignore`;
- `execution-plan-phase-2.md`;
- the untracked `docs/khao-sat-chi-so-credit-scoring.md` and `docs/tieu-chi-danh-gia-du-an.md`, which are
  never staged.

## R. Validation commands

From the project root, with the pinned environment:

```
.venv/bin/python scripts/split_holdout.py build
.venv/bin/python scripts/split_holdout.py validate
.venv/bin/python scripts/split_holdout.py determinism
.venv/bin/python -m pytest -q
.venv/bin/python scripts/prepare_inputs.py validate
.venv/bin/python scripts/phase1_handoff.py validate
```

**Regression expectations for earlier validators:**

- **STEP 2.1 validator.** After STEP 2.2 it is expected to report exactly two failures, both caused by
  pinned scope or counts and not by a measurement:
  - G15: `data/sealed` exists, `artifacts` holds `splits.json`, and STEP 2.2 files appear in `git status`;
  - G18: the counts become 57 / 9 / 8.

  Any other failure is a STOP. STEP 2.1 code is not modified (§Q). This follows the existing pattern of
  the STEP 1.8 baseline failures and is listed for Owner confirmation (§T, O-4).
- **STEP 1.8 validator.** 47 PASS, with the six known baseline failures (L1.3, L1.4, L1.5, L3.20, L3.21,
  L4.19) and no new failure.

## S. Provenance and DEC reconciliation

| Rule | Source |
|---|---|
| Split by `SK_ID_CURR`, 80/20, seed 42, same-person limitation verbatim | DEC-050, DEC-041, DEC-045 |
| Holdout separated first, opened exactly once in PHASE 4 | DEC-028, DEC-041 |
| Physical separation, SHA-256, gated loader, committed unlock log | DEC-051 |
| Reports from evidence; NEW / REUSED / DERIVED | DEC-053 |
| N2 before the split | DEC-049, satisfied: 0 groups, Owner-reviewed checkpoint `f10668c` |
| Access classes (a), (b), (c) | OR-2 → proposed **DEC-055** |
| Unlock semantics | OR-4, OR-5 → proposed **DEC-056** |
| Stored membership authority | OR-6, OR-7 → proposed **DEC-057** |
| Fold assignment, ordering, hash layers, file names, manifest | contract-level; no DEC (OR-9) |

**Expected governance counts after Pha 0:** DEC 57 · DEC-049+ 9 · `[CHƯA CHỐT]` 8. All `[UNRESOLVED]` and
`[CHƯA CHỐT]` items stay as they are (OR-10), including CF-SAME-PERSON and CF-H-11.SAME_PERSON.
CF-H-7.r2, PEC-B-07, PEC-B-10 and PEC-D-06 receive their status in the STEP 2.9 closure matrix.

## T. Handoff criteria and Owner decision points

**STEP 2.2 is complete, and STEP 2.3 may be planned, when:**

- the verdict is `PASS` and G1–G23 pass;
- the regression expectations of §R hold;
- the Owner has reviewed the result and the checkpoint commit exists, with no push without approval;
- `unlock_count = 0`.

STEP 2.3 pins evidence 09 by SHA-256. It uses `load_development()` and adds the class (c) routing function
under its own contract.

| Point | Status |
|---|---|
| O-1 Contract and plan for cook preparation | [OWNER-DECIDED] 2026-10-01 |
| O-2 Wording of DEC-055 … 057 and recording them in the registry | [OWNER-DECIDED] 2026-10-01 — recorded with the Owner's approved wording |
| O-3 Validate and determinism re-executions count as integrity access, not as a second class (b) read (§H) | [OWNER-DECIDED] 2026-10-01 |
| O-4 STEP 2.1 G15 and G18 accepted as known historical failures after STEP 2.2 (§R); any other failure stops | [OWNER-DECIDED] 2026-10-01 |
| O-5 Authorization to cook, STEP 2.2 only | [OWNER-DECIDED] 2026-10-01 |
| O-6 Static-scan exception covers exactly `scripts/prepare_inputs.py` lines 439–440; no DEC | [OWNER-DECIDED] 2026-10-01 |
| Split, folds, access boundary, unlock semantics, authority, hash layers, file contents | [OWNER-DECIDED] OR-1 … OR-16 |

## Rollback

- Generated files are new. Deleting `artifacts/`, `data/sealed/` and `docs/evidence/09-holdout-seal/`
  restores the earlier state — but only before the checkpoint commit.
- After the commit, the membership is authoritative (§F). Rollback is a revert of the STEP commit with an
  Owner decision; there is no history rewrite and no reseal.

---

## Appendix A — Proposed DEC drafts (Vietnamese, the registry language)

Not yet in `docs/quyet-dinh-da-chot.md`. Recorded in Pha 0 only after Owner approval of the wording.

### DEC-055 — Ranh giới truy cập Holdout trước PHASE 4

- **Trạng thái:** [OWNER-CHỐT] (khi được ghi)
- **PHASE/STEP liên quan:** PHASE 2 / STEP 2.2–2.8; PHASE 3
- **Bối cảnh:** DEC-051 ghi "chỉ phép kiểm toàn vẹn dữ liệu thô được đọc toàn bộ dữ liệu". Tuy vậy:
  - phép tách phân tầng phải đọc `TARGET` của toàn bộ nguồn;
  - STEP 2.3–2.7 phải xử lý các dòng Holdout để ghi artifact niêm phong.
- **Quyết định:** Trước PHASE 4, Holdout chỉ được truy cập theo ba loại:
  - **(a) kiểm toàn vẹn:** hash, schema, số dòng, toàn vẹn ID và các kiểm tra tương đương;
  - **(b) tách phân tầng một lần:** STEP 2.2 đọc `SK_ID_CURR` và `TARGET` của toàn bộ nguồn để thực hiện phép
    tách;
  - **(c) xây dựng theo tuyến:** STEP 2.3–2.7 xử lý dòng Holdout để dựng artifact tương ứng. Không học tham
    số, không tính thống kê chéo phục vụ modeling, không tuning, hiệu chuẩn, chọn ngưỡng, chọn model, SHAP
    hay so sánh model.

  Holdout không được dùng như Development trước PHASE 4. Class counts của Holdout được ghi làm bằng chứng
  toàn vẹn phép tách (DERIVED), không phải thống kê phân tích.
- **Nguồn phê chuẩn:** Owner review brainstorm STEP 2.2 (2026-10-01), điểm 2 và 3

### DEC-056 — Quản trị mở niêm phong Holdout

- **Trạng thái:** [OWNER-CHỐT] (khi được ghi)
- **PHASE/STEP liên quan:** PHASE 2 / STEP 2.2; PHASE 3, 4
- **Bối cảnh:** DEC-028 và DEC-051 chốt "mở đúng một lần" nhưng chưa định nghĩa thế nào là một lần mở.
- **Quyết định:**
  - Trước PHASE 4, `unlock_count` phải bằng 0.
  - Chỉ PHASE 4 được tạo một sự kiện mở hợp lệ; sự kiện phải được audit; lần mở thứ hai bị từ chối.
  - Loader có chặn được hiện thực từ STEP 2.2 và chỉ được kiểm thử trên nhật ký tạm; nhật ký thật được
    tạo ở trạng thái `{"unlock_count": 0, "events": []}` và không được mở trong STEP 2.2.
  - STEP 2.2 không định nghĩa trước toàn bộ schema sự kiện của PHASE 4 và không phụ thuộc vào model cuối.
- **Nguồn phê chuẩn:** Owner review brainstorm STEP 2.2 (2026-10-01), điểm 4 và 5

### DEC-057 — Thẩm quyền của membership đã lưu

- **Trạng thái:** [OWNER-CHỐT] (khi được ghi)
- **PHASE/STEP liên quan:** PHASE 2 / STEP 2.2; PHASE 3, 4
- **Bối cảnh:** Kết quả tách phụ thuộc vào thư viện. Một lần build lại về sau có thể cho ra membership khác.
- **Quyết định:**
  - Sau khi STEP 2.2 lưu membership, membership đó là chuẩn. Nếu build lại cho ra membership khác thì
    dừng; không tự sinh lại, ghi đè hay niêm phong lại Holdout.
  - Hash membership là bằng chứng chính của phép tách; hash byte của artifact là bằng chứng tái lập.
    Khác hash membership giữa hai build thì dừng tuyệt đối. Giống hash membership mà khác hash byte thì
    phải điều tra nguyên nhân; trong môi trường chuẩn của dự án, trường hợp này là dừng, không phải cảnh
    báo.
- **Nguồn phê chuẩn:** Owner review brainstorm STEP 2.2 (2026-10-01), điểm 6 và 7
