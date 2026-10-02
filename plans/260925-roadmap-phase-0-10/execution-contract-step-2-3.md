# STEP 2.3 Execution Contract — Application block, feature contract and leakage-audit template

**Status:** `[IMPLEMENTED]` 2026-10-02. Cook authorized by the Owner; results in `docs/10-application-block.md` and the execution journal.
**Execution plan:** [`execution-plan-step-2-3.md`](execution-plan-step-2-3.md)
**PHASE plan:** [`execution-plan-phase-2.md`](execution-plan-phase-2.md)
**Baseline:** `HEAD = origin/main = 4791de8` (STEP 2.2 checkpoint) · tag `phase1-closed` → `5ef25a0`
**Governing decisions:** DEC-008, DEC-014, DEC-017, DEC-027, DEC-029, DEC-039, DEC-043, DEC-045, DEC-051,
DEC-052, DEC-053, DEC-054, DEC-055, DEC-056, DEC-057

---

## Document control

| Item | Value |
|---|---|
| Language | English — project convention from STEP 1.6 onward |
| Hierarchy | PHASE → STEP → PHA (DEC-002) |
| Source of the rules | Owner reviews of 2026-10-01. Decisions W1–W9; locked principles LP-1 … LP-15; final plan review sections II–XII (partition invariance, `route_block`, compare-only mode, value-preservation oracle, observations, audit, contract details, clip reconciliation, plan choices P6–P10, historical failures, file boundary); final corrections 1 (Holdout statistics boundary) and 2 (canonical unlock log path); Owner decision Option A (STEP 1.7 reconciliation) |
| Decisions created | none. DEC count stays 57 · DEC-049+ 9 · `[CHƯA CHỐT]` 8 |
| `BUILD_DATE` | `2026-10-01`; governance metadata in this contract only; never written into any artifact, evidence or report |

## Provenance notes

| # | Note |
|---|---|
| P1 | No feature contract exists before STEP 2.3; `src/contracts/` holds only `__init__.py`. STEP 2.3 creates the contract for the first time (W9). |
| P2 | STEP 1.2 and STEP 1.6 measured the full table, Holdout rows included. Their numbers are cited only as historical context. No decision in STEP 2.3 rests on them, and no new decision statistic is computed (LP-10). |
| P3 | The STEP 1.2 inventory holds findings for rules G1–G4 only: 68 + 5 + 20 + 94 = 187. G5–G7 produced none. G8 was not applicable. |
| P4 | **STEP 1.7 reconciliation (Owner decision Option A, 2026-10-01).** Evidence 06 holds application_train assessments beyond CS-01 and CS-02: CS-03 (six `AMT_REQ_CREDIT_BUREAU_*` columns), CS-14.C1 and CS-16.C1 (`SK_ID_CURR`) and CS-15.C1 (a 120-column set). The earlier draft of this contract would have recorded CS-03 as `NO LEAKAGE STATUS FROM STEP 1.7` and `SK_ID_CURR` as `NOT_APPLICABLE`. §G, §H, §J and G12/G13 now reflect every assessment verbatim. This is a reconciliation with evidence 06, not a new leakage or eligibility decision; P7 (7 audit records) is unchanged, and evidence 06 is not modified. |

## Owner plan choices

| # | Choice |
|---|---|
| P6 | The descriptive observations proposed by the brainstorm are deferred to the STEP 2.8 Development data-quality report. STEP 2.3 measures only what proves input integrity, routing integrity, schema, value preservation, leakage boundary, contract and reproducibility. The deferred observations are: 365243 ↔ `XNA`; 365243 ↔ `NAME_INCOME_TYPE`; `OWN_CAR_AGE` ↔ `FLAG_OWN_CAR`; co-occurrence of missing blocks; cross-column semantic relations; domain anomaly diagnosis. |
| P7 | Leakage-audit records cover CS-01 (`EXT_SOURCE_1/2/3`) and CS-02 (four `*_SOCIAL_CIRCLE` columns): **7 records**. |
| P8 | The entry point keeps the name `scripts/clean_application.py` from the approved PHASE 2 plan, although STEP 2.3 performs no value cleaning. |
| P9 | **Clip reconciliation.** DEC-017 stays the governance reference for the feature contract. DEC-052 defines the fourteen-field schema, which has no clip field. STEP 2.3 therefore instantiates no clip policy and adds no clip field. Clip policy is deferred to STEP 2.7. DEC-017 is not modified and no DEC is created. |
| P10 | Sealed file names: `holdout_application.parquet` and `holdout_fairness_code_gender.parquet`. |

---

## A. Scope and non-scope

**Scope:**

- Build the application block from the staged `application_train` by applying the contract's schema,
  column order and roles only. Every value is kept exactly (W1, W2, W3).
- Construct the Development and Holdout blocks inside `route_block` (DEC-055 class (c)). Persist the
  Holdout block under `data/sealed/`.
- Write the `CODE_GENDER` fairness artifact in two physically separate portions (W5).
- Create the feature-contract schema (DEC-017, DEC-052) and the leakage-audit template.
- Produce contract entries, 7 audit records, evidence and report.

**Non-scope:**

- No parameter learned from data: no fit of any kind (preprocessing, imputer, encoder, scaler,
  clipping threshold or quantile), not on Development and not on any part of it (W1).
- No imputation, encoding, mapping, scaling, clipping, winsorizing, dropping or replacing.
- No ratio or other derived feature (W3).
- No change, flag or semantic for 365243 (W2).
- No category vocabulary (W6).
- No leakage eligibility decision (W7).
- No transformation reads `TARGET` (W4).
- No Holdout statistic; no unlock; no new DEC; no change to any unresolved item.
- No observational analysis of P6.

## B. Input boundary and pre-read gate

| Input | Use |
|---|---|
| `data/interim/application_train.parquet` | the only data source. SHA-256 must equal `eaad092c6c7e5fd4c66fc62dd1511001741397848a1994825dc633fd39f74b15` (evidence 08) before it is read; all 122 columns are read |
| `artifacts/splits.json`, `data/sealed/holdout_ids.parquet` | membership, read only inside `src/pipeline/splits.py`; seal hashes must equal evidence 09 |
| `docs/evidence/06-leakage-evidence/evidence.json` | STEP 1.7 statuses, REUSED verbatim: every constituent with `table = application_train.csv` (`constituents[]`), its assessments (`assessments[].leakage_assessment_status`), and the CS-15 column set (`cs15_column_set`) |

**Pins:** SHA-256 of evidence 01, 05, 06, 07, 08 and 09, and of
`docs/evidence/09-holdout-seal/unlock_log.json`. The current values are listed in plan §3.

**Pre-read checks, in order; any failure stops before data is read:**

1. raw integrity 8/8;
2. pins intact;
3. evidence 08 `PASS` with N2 = 0;
4. evidence 09 `PASS` and `unlock_count = 0`;
5. source SHA-256 equal to evidence 08.

## C. Application block schema

- **Columns:** every staged column except `CODE_GENDER`, in staged order: 121 columns.
- **Roles:**
  - `SK_ID_CURR` → `kind = key`;
  - `TARGET` → `kind = label` (W4);
  - the other 119 columns → `kind = predictor`. Their staged dtypes are 65 `double`, 39 `int64` and 15
    `string`; the four CS-02 columns are included (W7).
- **Values and Arrow dtypes** are identical to the staged source, including missing values and every
  occurrence of 365243 (W2).
- **Rows** of each block are sorted by `SK_ID_CURR` ascending.
- **Writer:** `PARQUET_OPTIONS` imported from `src/pipeline/staging.py`.

**Files:**

| Artifact | Path | Committed |
|---|---|---|
| Development block | `data/processed/blocks/application.parquet` | no |
| Holdout block | `data/sealed/holdout_application.parquet` | no |
| Fairness, Development portion | `data/processed/fairness_code_gender.parquet` (`SK_ID_CURR`, `CODE_GENDER`) | no |
| Fairness, Holdout portion | `data/sealed/holdout_fairness_code_gender.parquet` (same columns) | no |

`CODE_GENDER` is never a predictor (DEC-039). It is absent from both application blocks and from the
predictor entries of the contract. It is retained only in the fairness portions (W5).

## D. Deterministic transformation boundary

- The only transformation is `select the contract columns in contract order → sort rows by
  SK_ID_CURR`.
- It is deterministic, row-wise, label-free and parameter-free. `transform_ref = identity`; parameter
  source `NONE`.
- No transformation reads `TARGET`: the label is carried as a column, and no value of any column depends
  on it.
- Any other transformation requires an Owner decision and a contract change.
- **Forbidden in `src/features/application.py`, `src/contracts/*.py` and the routing addition:**
  - calls: `fit`, `fit_transform`, `transform`, `fillna`, `interpolate`, `replace`, `clip`, `quantile`,
    `mean`, `median`, `std`, `groupby`, `agg`, `aggregate`, `get_dummies`;
  - a category cast;
  - any import of `sklearn`.

## E. Routing: `route_block` in `src/pipeline/splits.py` (DEC-055 class (c))

The routing function is added to `splits.py`, as anticipated by contract STEP 2.2 §H. Behaviour is binding;
names are indicative.

```
route_block(membership_root, out_root, source, build, block, recorded, compare_only=False)
    |
    +-- verify sealed membership
    +-- construct Development block
    +-- construct Holdout block internally
    +-- validate partition invariance and value preservation
    +-- persist Holdout (skipped in compare-only mode)
    +-- return ONLY the Development block + non-sensitive integrity metadata
```

1. **Verify sealed membership.**
   - `load_development(membership_root)` and the Holdout ID file content hash must equal evidence 09.
   - The source ID set must equal Development ∪ Holdout.
   - This is integrity access.
2. **Construct the Development block:** `build(source rows whose ID is in Development)`.
3. **Construct the Holdout block internally:** `build(source rows whose ID is in the Holdout)`. The
   Holdout object exists only in the local scope of the routing function.
4. **Validate partition invariance**, in three layers (Owner section II):
   1. *Conservation:* `rows(Dev) + rows(Holdout) = rows(All)`.
   2. *Disjointness:* `IDs(Dev) ∩ IDs(Holdout) = ∅` and `IDs(Dev) ∪ IDs(Holdout) = IDs(All)`.
   3. *Canonical value equivalence:* `canonical(build(All)) = canonical(build(Dev) ∪ build(Holdout))`.

   The **value-preservation oracle** (§F) also runs here: `canonical(source restricted to the contract
   columns) = canonical(Dev block ∪ Holdout block)`.
5. **Persist the Holdout block** to the sealed path registered for `block`, through the existing `_place`
   mechanism. If `recorded` (the committed evidence 10 entry) or an existing file is present, the new bytes
   must equal its SHA-256. Otherwise **STOP**, and nothing is placed, overwritten or resealed.
6. **Return only:**
   - the Development block;
   - a metadata record: block name, sealed path, file SHA-256, content SHA-256 of the canonical Holdout
     table, the column list (schema), and pass/fail booleans for every check of steps 1 and 4.

**Never returned or exposed:** Holdout data or statistics in any form — no DataFrame or Table, no IDs, no
rows, no feature values, no row count, no NaN count, no 365243 count, no category frequency, no `TARGET`
distribution. No public object or reference holds Holdout data.

**Compare-only mode,** used by `validate`:

- runs steps 1–4, then compares the would-be Holdout bytes and canonical content with the sealed file;
- does not unlock, does not call `open_holdout_ids`, does not modify `unlock_log.json`;
- writes no governance event, overwrites no sealed artifact and returns no Holdout data;
- performs integrity and comparison checks only.

**Rules:**

- **Registry:** sealed paths live in a registry inside `splits.py`. Keys: `application`,
  `fairness_code_gender`. The registry name and the internal Holdout helpers are added to the
  access-scan gated names.
- **Call names:** the code must not call any name from the STEP 2.2 scope-scan list (`fit`,
  `fit_transform`, `transform`, `fillna`, `interpolate`, `clip`, `groupby`, `agg`, `aggregate`,
  `get_dummies`), so the STEP 2.2 validator G23 stays PASS. The callable parameter is named `build`.
- **Membership root:**
  - the canonical build reads membership from the project root;
  - determinism builds read membership from the project root and write under a temporary output root.

## F. Canonicalization and value-preservation oracle

**Canonical form of a table:**

- columns in contract order, with exactly the expected names and Arrow dtypes;
- rows ordered by `SK_ID_CURR` ascending;
- **missing:** null and NaN in a float column are one missing state, and missing positions must match;
- **floats:** non-missing values are compared bit for bit through an `int64` view (no tolerance;
  `-0.0` ≠ `0.0`);
- **integers and strings:** exact; strings are case-sensitive and not stripped.

Parquet byte hashes are **not** a substitute for this comparison. They form a separate
reproducibility and integrity layer (§N).

**The oracle proves `source application_train = Development block + Holdout block` at canonical value
level.** It covers:

| Aspect | Check |
|---|---|
| Row count | Dev + Holdout = source = 307,511 |
| `SK_ID_CURR` | ID sets equal; no duplicate; order canonical |
| `TARGET` | values equal for every row |
| Column presence and order | exactly the 121 contract columns, in contract order |
| Dtype and schema | each column's Arrow dtype equals the staged dtype |
| Numeric values | bit-for-bit equality, every column, every row |
| String values | exact equality, every column, every row |
| Missing semantics | identical missing positions in every column |
| NaN count per column | equal between the source and Dev + Holdout |
| 365243 count per column | equal between the source and Dev + Holdout, **in every column that contains the value**, `SK_ID_CURR` included |

**Holdout statistics boundary (LP-10, LP-12):**

- Every check of the table above runs inside `route_block`, which returns pass/fail results only.
- The evidence and the report record **no Holdout statistic**: no Holdout row count, NaN count, 365243
  count, category frequency or `TARGET` distribution, and no other figure that reveals Holdout content.
- They also record no per-column count of the Development block or of the source. With the full-table
  counts in the PHASE 1 evidence (evidence 01 and 05), such counts would let a reader derive the Holdout
  counts by subtraction. The preservation results are PASS/FAIL only, for example
  `365243 preservation oracle: PASS`.
- The only row counts recorded are the source rows (REUSED, evidence 08) and the Development rows. Both
  are membership facts already recorded in evidence 09 under DEC-055; they reveal no Holdout content.

## G. Feature contract schema (`src/contracts/feature_contract.py`)

**Fields:** exactly the fourteen of DEC-052, in this order: `name`, `order`, `dtype`, `categories`, `kind`,
`source_tables`, `source_columns`, `transform_ref`, `grain_path`, `ablation_groups`, `leakage`,
`missing_semantics`, `is_raw_input`, `derived_from`. There is no `whatif_editable`.

| Field | Vocabulary or rule | Value for the application block |
|---|---|---|
| `name` | unique | column name |
| `order` | 0 … n−1, contiguous | position in the block |
| `dtype` | staged Arrow type | `int64`, `double` or `string` |
| `categories` | must be `null` in STEP 2.3 | `null` (W6) |
| `kind` | `key`, `label`, `predictor` | `SK_ID_CURR` → key; `TARGET` → label; every other column → predictor |
| `source_tables` | list | `["application_train.csv"]` |
| `source_columns` | list | `[name]` |
| `transform_ref` | registered transforms; STEP 2.3 registers only `identity`, with parameter source `NONE` | `identity` |
| `grain_path` | list of keys from source to customer | `["SK_ID_CURR"]` |
| `ablation_groups` | subset of `A`, `B`, `C`, `D` (DEC-027) | `["A", "B", "C", "D"]` |
| `leakage` | object `{direct, block_references}`, or `NOT_APPLICABLE` for the label only (see below) | read from evidence 06 |
| `missing_semantics` | `UNRESOLVED` (missing kept, no meaning assigned) or `NOT_APPLICABLE` (key and label; must hold no missing value) | `UNRESOLVED` for every predictor |
| `is_raw_input` | boolean | `true` |
| `derived_from` | list | `[]` |

**Leakage provenance (Owner decision Option A):**

- **Shape.** The `leakage` field of a key or predictor entry is `{direct, block_references}`:
  - `direct` is the list of every STEP 1.7 assessment placed directly on the column, each as
    `{assessment_id, constituent_id, dimension, status}`, with the status copied verbatim. When no
    assessment is placed on the column, `direct` is the literal `NO LEAKAGE STATUS FROM STEP 1.7`.
  - `block_references` lists the IDs of set-level assessments whose column set contains the column.
    It holds references only, never a status.
- **Multiple assessments.** A feature may carry several direct assessments, and none is collapsed into
  a single status.
- **Values for the application block:**

| Column | `direct` | `block_references` |
|---|---|---|
| `EXT_SOURCE_1/2/3` (CS-01) | OUTCOME `NOT_ASSESSABLE`, AVAILABILITY `NOT_ASSESSABLE` | `["CS-15.C1"]` |
| four `*_SOCIAL_CIRCLE` (CS-02) | OUTCOME `SIGNAL_NOT_EXCLUDED`, AVAILABILITY `NOT_ASSESSABLE` | `["CS-15.C1"]` |
| six `AMT_REQ_CREDIT_BUREAU_*` (CS-03) | OUTCOME `NOT_ASSESSABLE`, AVAILABILITY `NO_SIGNAL_OBSERVED` | `["CS-15.C1"]` |
| `SK_ID_CURR` (key) | CS-14.C1 and CS-16.C1, each OUTCOME `NOT_ASSESSABLE` and AVAILABILITY `NOT_ASSESSABLE`: four assessments | `[]`, since CS-15 excludes the key |
| other predictors | `NO LEAKAGE STATUS FROM STEP 1.7` | `["CS-15.C1"]` for every column of the CS-15 set |
| `TARGET` (label) | the whole field is `NOT_APPLICABLE`: no STEP 1.7 assessment is placed on `TARGET`, and CS-15 excludes it | — |

- **CS-15.C1 stays at block level.** It is recorded once, as a block-level assessment in evidence 10:
  ID, column set copied verbatim from `cs15_column_set`, and verbatim statuses (OUTCOME and AVAILABILITY
  `NOT_ASSESSABLE`).
  - It is never split into per-feature statuses.
  - It is never read as SAFE, UNSAFE, KEEP or DROP.
  - The set includes `CODE_GENDER`, which is not in the block; this is recorded as a fact and nothing more.
- **Coverage.** Every assessment of evidence 06 on `application_train.csv` must appear exactly once,
  either in a feature's `direct` list or in the block-level record:
  - 30 feature-level assessments on 14 columns;
  - 2 block-level assessments.

  The expected set is derived from evidence 06 at build time, not typed by hand.
- **Status preservation.** `NO_SIGNAL_OBSERVED`, `NOT_ASSESSABLE`, `SIGNAL_NOT_EXCLUDED` and every other
  status are copied verbatim: never renamed, merged or normalized, and no verdict is derived.

**Contract module:**

- holds the schema, the vocabularies, the transform registry (`identity` → parameter source `NONE`) and
  `validate(entries) -> problems`;
- records `CODE_GENDER` as an excluded source column, with reason DEC-039 (fairness only);
- **stores no data-derived value.**

**Entries:** the 121 entries of the block are produced by `src/features/application.py` and recorded in
evidence 10. The JSON contract `artifacts/feature_contract.json` is assembled at STEP 2.7 and frozen at
STEP 2.8; it is not created here.

## H. Leakage-audit template (`src/contracts/leakage_audit.py`)

**Fields:** `feature`, `source_columns`, `step17_assessments` (assessment ID, dimension, verbatim status),
`phase2_evidence`, `finding`, `status_source`, `owner_decision_ref`.

**Rules:**

- **Statuses** are copied verbatim from evidence 06 and never collapsed or renamed. Allowed:
  `NO_SIGNAL_OBSERVED`, `SIGNAL_OBSERVED`, `SIGNAL_NOT_EXCLUDED`, `NOT_ASSESSABLE`.
- **`finding`** uses fixed wording: *"STEP 1.7 statuses carried verbatim; no PHASE 2 verdict. Eligibility
  is decided at STEP 2.8 (DEC-054)."* `validate` rejects `SAFE`, `UNSAFE`, `KEEP` and `DROP`.
- **`status_source`** is `STEP 1.7`.
- **`owner_decision_ref`** is `W7 (2026-10-01)` for CS-02 and `P7 (2026-10-01)` for CS-01.
- **Records (P7, unchanged):**
  - CS-01: `EXT_SOURCE_1`, `EXT_SOURCE_2`, `EXT_SOURCE_3`, each with OUTCOME and AVAILABILITY
    `NOT_ASSESSABLE`;
  - CS-02: `OBS_30_CNT_SOCIAL_CIRCLE`, `DEF_30_CNT_SOCIAL_CIRCLE`, `OBS_60_CNT_SOCIAL_CIRCLE`,
    `DEF_60_CNT_SOCIAL_CIRCLE`, each with OUTCOME `SIGNAL_NOT_EXCLUDED` and AVAILABILITY `NOT_ASSESSABLE`.

  That gives **7 records with 14 assessments**.
- Every SIGNAL_NOT_EXCLUDED source column must have a record.
- **Seven records remain the required audit artifact.** The feature-level leakage provenance of §G
  additionally preserves every applicable STEP 1.7 assessment: CS-01, CS-02, CS-03, CS-14.C1 and
  CS-16.C1. The block-level CS-15.C1 stays at block scope. No audit record is added for CS-03,
  CS-14, CS-15 or CS-16.

## I. Missing values, sentinels and unresolved items

- Missing values are preserved exactly; no column is imputed, flagged or reinterpreted.
- `365243` keeps every occurrence and its `[CHƯA XÁC ĐỊNH]` status. The same holds for `XNA`, `Unknown`,
  `0` and `-1` (W2, PEC-C-09).
- The 187 STEP 1.2 inventory items stay `unresolved – downstream`.
- Carry-forward items stay unchanged: CF-365243, CF-D6, CF-H-8.D7, CF-H-8.D8, CF-H-10.U5, CF-H-6.r4,
  CF-H-1.r3/r4/r5/r7, CF-SNE, CF-NA, CF-H-11.KEY_ROLE, CF-SAME-PERSON.
- Every `[CHƯA CHỐT]` item stays as it is.

## J. Evidence schema

`docs/evidence/10-application-block/evidence.json`, canonical JSON:

```
{
  "step": "STEP 2.3",
  "title": "Application block, feature contract and leakage-audit template",
  "provenance": {python, pandas, pyarrow, numpy, parquet_writer_options,
                 raw_files: [{file, sha256}], pins: [{file, sha256}]},
  "raw_integrity": {before, after, sha256_unchanged},
  "source": {path, sha256, sha256_reference (REUSED), rows, columns},
  "membership": {hashes (REUSED, evidence 09), verified (NEW)},
  "block": {columns, excluded_columns, roles, dtypes,
            development: {path, sha256, content_sha256, rows},
            holdout: {path, file_sha256, content_sha256, columns},
            checks: {conservation, disjointness, canonical_equivalence, value_preservation,
                     target_preserved, missing_preserved, value_365243_preserved, dtypes_equal}
                    (each PASS or FAIL)},
  "fairness": {development: {path, sha256, content_sha256, rows},
               holdout: {path, file_sha256, content_sha256, columns}, checks: {... PASS or FAIL}},
  "contract": {fields, vocabularies, transforms, entries, excluded, problems},
  "leakage_audit": {records, problems},
  "leakage_provenance": {block_level: [CS-15.C1 record (REUSED, verbatim)],
                         coverage: {expected (DERIVED from evidence 06), feature_level, block_level,
                                    missing: [], duplicated: []}},
  "access_scan": {...}, "scope_scan": [...],
  "governance": {dec, dec_049_plus, chua_chot},
  "notes": {same_person, no_fit, unresolved_preserved, seal_scope, clip_reconciliation},
  "verdict": "PASS" | "STOP"
}
```

- No Holdout statistic: for the Holdout only the path, hashes, column list and PASS/FAIL results (§F).
- No per-column count of the Development block or the source (§F).
- No ID list.
- No timestamp, host or absolute path.
- Every number is NEW, REUSED or DERIVED.

## K. Report

`docs/10-application-block.md` is rendered from the evidence only (DEC-053). Sections:

1. source and integrity;
2. block schema and roles;
3. routing and partition invariance;
4. value-preservation oracle;
5. fairness artifact;
6. feature-contract schema and entries summary;
7. leakage-audit records;
8. preserved unresolved items;
9. limitations, including P9;
10. reproduction;
11. provenance.

## L. Validation gates

| Gate | Check |
|---|---|
| G1 | Raw integrity 8/8 before the build |
| G2 | Raw integrity 8/8 after; raw SHA-256 unchanged |
| G3 | Pins intact (evidence 01, 05, 06, 07, 08, 09; unlock log) |
| G4 | Source SHA-256 equals evidence 08; evidence 08 PASS with N2 = 0; evidence 09 PASS |
| G5 | Membership verified against evidence 09; `unlock_count = 0`; `holdout_ids.parquet`, `splits.json` and `unlock_log.json` keep SHA-256, size and mtime |
| G6 | Schema: 121 columns, staged order, `CODE_GENDER` absent, Arrow dtypes equal the staged dtypes, roles as §C |
| G7 | Partition invariance, three layers (§E step 4), for the application block and for the fairness artifact |
| G8 | Value-preservation oracle (§F): every row in the table of §F |
| G9 | 365243 preserved per column in every column containing it; NaN count preserved per column. Checked inside `route_block`; recorded as PASS/FAIL only |
| G10 | Roles: `TARGET` only as label; `SK_ID_CURR` only as key; `CODE_GENDER` absent from the blocks and the predictor entries and present in the fairness portions; no predictor value depends on `TARGET` |
| G11 | Routing exposure: `route_block` returns only the Development block and non-sensitive metadata (a static check of the return values and a unit test); the evidence and the report hold no Holdout statistic and no per-column count (§F); compare-only mode writes nothing |
| G12 | Contract `validate` returns no problem: 14 fields exactly; closed vocabularies; `kind ∈ {key, label, predictor}`; `categories = null`; `transform_ref = identity`; `is_raw_input = true`; `derived_from = []`; no `whatif_editable`; unique contiguous `order`; `leakage` shape as §G (label `NOT_APPLICABLE` only; `direct` statuses within the four STEP 1.7 statuses; `block_references` holding IDs only) |
| G13 | Leakage: 7 audit records with 14 assessments. Feature-level provenance equals evidence 06 verbatim for CS-01, CS-02, CS-03 (with `NO_SIGNAL_OBSERVED` kept), CS-14.C1 and CS-16.C1 on `SK_ID_CURR`. CS-15.C1 recorded once at block level, with its column set verbatim and no per-feature status. Coverage complete: every application_train assessment of evidence 06 reflected exactly once, none missing or duplicated. `TARGET` is `NOT_APPLICABLE`. Every other predictor is `NO LEAKAGE STATUS FROM STEP 1.7`, with the CS-15 reference when in the set. Every SIGNAL_NOT_EXCLUDED column has an audit record. No forbidden verdict word |
| G14 | No-fit scan (§D) |
| G15 | Access scan clean, including the new sealed names; STEP 2.2 scope scan still clean |
| G16 | Sealed blocks: a rebuild's bytes equal the recorded SHA-256; nothing overwritten |
| G17 | Report equals the rendering of the evidence |
| G18 | Determinism (§N) |
| G19 | Writes only in the allowed paths (§P); no unexpected file |
| G20 | `pytest` passes, including the hygiene test, `tests/test_holdout_seal.py` and the new tests |
| G21 | Governance counts 57 · 9 · 8, unchanged |

## M. Stop conditions

Every condition is a STOP: report the evidence and wait for the Owner.

| # | Condition |
|---|---|
| S1 | Raw integrity problem; pin broken; source SHA mismatch |
| S2 | Membership differs from evidence 09; a seal hash, mtime or `unlock_count` changed |
| S3 | A transformation needs a learned parameter, a statistic, the label or a value change |
| S4 | Any partition-invariance layer fails |
| S5 | Value-preservation oracle mismatch of any kind |
| S6 | `route_block` exposes Holdout data or a Holdout statistic; a Holdout statistic or a per-column count enters the evidence or the report; compare-only mode writes anything |
| S7 | `CODE_GENDER` or `TARGET` among the predictors |
| S8 | Contract or audit validation problem; a SIGNAL_NOT_EXCLUDED column without a record; a status collapsed, renamed or reworded; a STEP 1.7 application_train assessment missing or duplicated; CS-15 turned into a per-feature status |
| S9 | A sealed rebuild with different bytes |
| S10 | Determinism failure in layer M, A or E |
| S11 | Write outside the allowed paths; unexpected file |
| S12 | A historical validator failure outside the accepted list (§R) → STOP + OWNER REVIEW REQUIRED |
| S13 | Any unresolved item resolved; any decision missing |

## N. Determinism

| Layer | Evidence | Rule |
|---|---|---|
| M | canonical content hashes of the Development and Holdout blocks and of both fairness portions | equal across builds |
| A | SHA-256 of the four Parquet files | equal across two builds (`PYTHONHASHSEED` 0 and 1) and the canonical outputs in the canonical environment. A sealed file whose bytes differ while M is equal → STOP |
| E | evidence and report bytes | equal across builds; no clock, host or absolute path |

## O. Test strategy

New test files: `tests/test_application.py`, `tests/test_feature_contract.py`,
`tests/test_leakage_audit.py`. All use synthetic data in `tmp_path`, and never open the real sealed files
(metadata fixture, as in STEP 2.2).

| Area | Tests |
|---|---|
| Block | columns exclude `CODE_GENDER` and keep the staged order; every value, missing position and 365243 unchanged; rows sorted; independent of input row order; predictor columns identical whatever the `TARGET` values |
| Canonicalization | equal tables compare equal whatever the row order; a changed float bit, a changed string, a moved missing value, a dtype change or a reordered column each compare unequal |
| Routing | the three invariance layers pass for a row-wise `build`; a cross-row `build` (for example one that subtracts a column mean) fails layer 3; a membership mismatch raises; the return value holds no Holdout data; a different rebuild is not placed; an equal rebuild leaves the file untouched; compare-only writes nothing and never touches the unlock log |
| Oracle | detects a changed value, a dropped row, a missing ID, a duplicated ID, a NaN-count change and a 365243-count change in any column |
| Contract | 14 fields exactly; a missing, extra or `whatif_editable` field rejected; vocabularies enforced; non-null `categories` rejected; duplicate name or gap in `order` rejected; a `leakage` status outside the four STEP 1.7 statuses rejected; a status inside `block_references` rejected; `NOT_APPLICABLE` on a non-label rejected |
| Audit and provenance | verbatim statuses; forbidden verdict words rejected; a missing record for a SIGNAL_NOT_EXCLUDED column detected; statuses never collapsed. A feature with two constituents keeps both (the `SK_ID_CURR` case). `NO_SIGNAL_OBSERVED` is kept verbatim. A set-level assessment stays at block level and only adds references. Coverage detects a dropped or duplicated assessment. Run on synthetic evidence and on the real evidence 06 (read-only), which must give 7 records, 30 feature-level and 2 block-level assessments |
| Scan | new sealed names and Holdout helpers flagged outside `splits.py`; existing STEP 2.2 tests stay green |

## P. Allowed files

| File | Change | Committed |
|---|---|---|
| `src/features/application.py` | new | yes |
| `src/contracts/feature_contract.py` | new | yes |
| `src/contracts/leakage_audit.py` | new | yes |
| `src/pipeline/splits.py` | add `route_block`, the canonicalization helper and the sealed registry; every existing function unchanged | yes |
| `scripts/clean_application.py` | new | yes |
| `tests/test_application.py`, `tests/test_feature_contract.py`, `tests/test_leakage_audit.py` | new | yes |
| `docs/10-application-block.md`, `docs/evidence/10-application-block/evidence.json` | new, generated | yes |
| this contract, the execution plan | status and provenance lines | yes |
| `plans/260925-roadmap-phase-0-10/nhat-ky-thuc-thi.md` | append | yes |
| `data/processed/blocks/application.parquet`, `data/processed/fairness_code_gender.parquet` | new | no |
| `data/sealed/holdout_application.parquet`, `data/sealed/holdout_fairness_code_gender.parquet` | new | no |

## Q. Forbidden files

- `data/raw/*`;
- the STEP 2.1 Parquet files in `data/interim/`;
- `data/sealed/holdout_ids.parquet`, `artifacts/splits.json`, and
  `docs/evidence/09-holdout-seal/unlock_log.json`. This is the single canonical unlock log of STEP 2.2:
  it is referenced only at this path, and no second unlock log, copy or symlink is created anywhere,
  including under `data/sealed/`;
- every PHASE 1 artifact;
- every STEP 2.1 and STEP 2.2 artifact. The single exception is the addition to `src/pipeline/splits.py`;
  `scripts/split_holdout.py` is not modified;
- `src/config.py`, `src/paths.py`, `src/loading.py`, `scripts/prepare_inputs.py`, `requirements.txt`,
  `.gitignore`;
- `docs/quyet-dinh-da-chot.md`, since no DEC is created;
- `execution-plan-phase-2.md`, `plan.md`;
- the two untracked PHASE 4 files.

## R. Regression and accepted historical failures (W8, Owner section XI)

Known baseline failures are not regressions.

| Validator | Expected baseline after STEP 2.3 | Any other failure |
|---|---|---|
| STEP 2.2 `split_holdout.py validate` | **G20** FAIL: STEP 2.3 output under `data/sealed/` and `data/processed/`, and the STEP 2.3 files in `git status` | STOP + OWNER REVIEW REQUIRED |
| STEP 2.1 `prepare_inputs.py validate` | **G15** and **G18** FAIL, as the known baseline | STOP + OWNER REVIEW REQUIRED |
| STEP 1.8 `phase1_handoff.py validate` | the six accepted provenance and governance failures L1.3, L1.4, L1.5, L3.20, L3.21, L4.19 | STOP + OWNER REVIEW REQUIRED |

Every STEP 2.2 gate other than G20 must stay PASS: validate G1–G18, G22, G23, determinism G19 and
`pytest` G21. The addition to `splits.py` must not change any STEP 2.2 output.

## S. Dependencies

| STEP | Impact |
|---|---|
| 2.4–2.6 | Reuse the contract schema, the audit template, `route_block` and the canonicalization helper. They may start only after Owner approval of §G and §H at the STEP 2.3 review |
| 2.5 | 365243 stays unresolved; STEP 2.5 has no decided handling to reuse |
| 2.7 | Assembles the blocks; fills `categories`; decides the clip policy (P9) and business-critical columns |
| 2.8 | Development data-quality report including the observations of P6; leakage threshold; eligibility decisions informed by the preserved STEP 1.7 statuses (CS-01, CS-02, CS-03, CS-14, CS-15, CS-16) |

## T. Owner decision points

| Point | Status |
|---|---|
| W1 – W9, LP-1 – LP-15, Owner sections II – XII, P6 – P10 | [OWNER-DECIDED] 2026-10-01 |
| Approval of this finalized contract and plan | [REQUIRES OWNER DECISION] |
| Approval of the contract schema (§G) and audit template (§H), needed before STEP 2.4–2.6 | [REQUIRES OWNER DECISION] at the STEP 2.3 review |
| Authorization to cook | [REQUIRES OWNER DECISION] |

## Rollback

- Generated outputs are new files. Before the checkpoint commit, deleting them restores the earlier state.
- After the commit, a sealed block is authoritative in the same way as the membership (DEC-057 spirit).
  Any change needs an Owner decision. Rollback is a revert, with no history rewrite.
