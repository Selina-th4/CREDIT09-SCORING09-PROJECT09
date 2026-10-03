# STEP 2.4 Execution Contract — `bureau` and `bureau_balance` aggregation

**Status:** `[IMPLEMENTED]` 2026-10-03. Cook authorized by the Owner; results in `docs/11-bureau-aggregation.md` and the execution journal.
**Execution plan:** [`execution-plan-step-2-4.md`](execution-plan-step-2-4.md)
**PHASE plan:** [`execution-plan-phase-2.md`](execution-plan-phase-2.md)
**Baseline:** `HEAD = origin/main = ea8a46f` (STEP 2.3 checkpoint) · tag `phase1-closed` → `5ef25a0`
**Governing decisions:** DEC-008, DEC-014, DEC-017, DEC-027, DEC-029, DEC-043, DEC-051, DEC-052, DEC-053,
DEC-054, DEC-055, DEC-056, DEC-057, **DEC-058**

---

## Document control

| Item | Value |
|---|---|
| Language | English — project convention from STEP 1.6 onward |
| Source of the rules | Owner decisions on the STEP 2.4 brainstorm, 2026-10-02: B1–B12 and points 1–17 (cited as B-n and OD-n); Owner plan review of 2026-10-02 (O-3 and O-4 approved; O-2 and O-5 revised as below). The STEP 2.3 contract §G (feature-contract schema) and §H (audit template) are Owner-approved |
| Decisions created | **DEC-058** — derived-feature leakage provenance inheritance (B3), recorded in the registry on 2026-10-02 with the Owner's wording. Governance counts are now DEC 58 · DEC-049+ 10 · `[CHƯA CHỐT]` 8. B2 and B12 are contract-level and create no DEC. DEC-059 (Owner-approved 2026-10-03, committed in `620a0e8`) later moved the current counts to DEC 59 · DEC-049+ 11 · `[CHƯA CHỐT]` 8; STEP 2.4 closes at 59 · 11 · 8 (§R) |
| `BUILD_DATE` | `2026-10-02`; governance metadata in this contract only |

## Provenance notes

| # | Note |
|---|---|
| P1 | Customer coverage uses the corrected STEP 1.8 values M-1 = 263,491 and M-2 = 92,231 (evidence 07). The historical STEP 1.3 values K8a and K8b describe a different population and are not used. |
| P2 | In `bureau`, the value 365243 occurs only in `SK_ID_CURR`, as an identifier (STEP 1.6 §7). STEP 2.4 makes no 365243 decision; CF-365243 is untouched. |
| P3 | `route_block` (STEP 2.3) assumes one source row per `SK_ID_CURR`. Under B1, STEP 2.4 adds a separate many-to-one routing function; `route_block` is not modified. |
| P4 | Writing DEC-058 changed the governance counts from 57 · 9 · 8 to 58 · 10 · 8. The closed STEP 2.2 and STEP 2.3 validators keep their closure snapshot, 57 · 9 · 8, and therefore fail their governance-count gates. Under the Owner's O-2 classification this is **governance baseline drift**, not an implementation regression (§R). Historical evidence is not rewritten. After DEC-059 the current counts are 59 · 11 · 8 and the same classification applies. |

---

## A. Scope and non-scope

**Scope:** two customer-level feature blocks, each written as two physically separate files.

- **BUR** comes from `bureau`, families F1–F4.
- **BB** comes from `bureau_balance` through `bureau`, family F5 plus its presence and count features.
- Each block has a Development file and a Holdout file routed into `data/sealed/`.
- STEP 2.4 also adds:
  - a many-to-one routing function in `splits.py`;
  - additive contract vocabulary for derived features (B2, B12);
  - inheritance of leakage provenance (DEC-058);
  - evidence and a report.

**Non-scope:**

- No F6 ratio, composite risk metric or business interpretation (B4).
- No fit, imputation, encoding, scaling, clipping or winsorizing.
- No grouping of rare categories, no frequency threshold, no vocabulary learned from data (B5).
- No currency conversion (B6).
- No severity order or "worst" status (B8).
- No semantic renaming of DAYS columns (B9).
- No dropping of `MONTHS_BALANCE = 0` rows (B7).
- No use of `TARGET`, no WOE/IV, no model, calibration, threshold or SHAP.
- No final feature table.
- No Holdout statistic, no unlock.
- No resolution of D1, D2, D3, D5, U4, AS_OF_UNANCHORED, CONTRADICTED_DAYS, CONTRADICTED_MONTHS, CS-08,
  CF-365243, business-critical columns, What-if fields, clip policy or the leakage threshold (OD-15).

## B. Inputs and pre-read gate

| Input | Use |
|---|---|
| `data/interim/bureau.parquet` | SHA-256 equal to evidence 08 before reading; only the columns of §E are read |
| `data/interim/bureau_balance.parquet` | same rule; `SK_ID_BUREAU`, `MONTHS_BALANCE` and `STATUS` are read |
| membership (`splits.json`, `holdout_ids.parquet`) | only through `src/pipeline/splits.py`; seal hashes equal evidence 09 |
| `docs/evidence/02-khao-sat-bureau/evidence.json` | category vocabulary, REUSED: `bang.<table>.E.<column>.tan_so_day_du[].hang_muc`. Only names are used; counts are never used (B5) |
| `docs/evidence/06-leakage-evidence/evidence.json` | STEP 1.7 assessments on `bureau.csv` and `bureau_balance.csv`, REUSED verbatim (DEC-058) |
| `docs/evidence/07-phase-1-handoff/evidence.json` | M-1 and M-2, REUSED, for the internal coverage check |

**Pins:** evidence 02, 05, 06, 07, 08, 09 and 10. Values are listed in plan §3.

**Pre-read checks, in order; any failure stops before data is read:**

1. raw integrity 8/8;
2. pins intact;
3. evidence 08 PASS;
4. evidence 09 PASS with `unlock_count = 0`;
5. evidence 10 PASS;
6. both source SHA-256 values equal evidence 08.

## C. Routing boundary (B1, OD-1, OD-13)

A new function is added to `src/pipeline/splits.py`. Its name is indicative; its behaviour is binding.

```
route_rows(membership_root, out_root, source, key, build, block, expected_columns,
           expected_covered=None, recorded=None, compare_only=False)
```

**Separation of concerns.** `route_rows` is the routing and security boundary only, never an aggregation
engine:

- it holds no table-specific logic and contains no aggregation call;
- `bureau` and `bureau_balance` logic lives in `src/features/bureau.py`, passed in as `build`;
- `route_block` is unchanged.

**Steps:**

1. **Verify the sealed membership** (as `route_block`).
2. **Partition the source rows** by `key` (`SK_ID_CURR`) into Development rows, Holdout rows and orphan
   rows. Orphan rows have a null key or a key outside the membership (B11).
3. **Build each partition.** `build(rows, ids)` aligns its output to exactly `ids`, so customers without
   rows are present (B2):
   - Development block = `build(dev rows, dev ids)`;
   - Holdout block = `build(holdout rows, holdout ids)`, internal only.
4. **Check partition invariance**, in three layers:
   1. *Conservation:* `rows(Dev) + rows(Holdout) + rows(orphan) = rows(source)`, and each output has
      exactly one row per membership ID of its partition.
   2. *Disjointness and membership:* the row sets are disjoint; output IDs equal the partition IDs; the
      union of Development and Holdout IDs equals the membership.
   3. *Canonical value equivalence:*
      `canonical(build(member rows, all member ids)) = canonical(build(Dev) ∪ build(Holdout))`. This also
      proves that `build` uses no cross-customer statistic.
5. **Further checks:**
   - schema: output columns equal `expected_columns`, which the caller supplies from the contract and
     does not derive from the build;
   - coverage: the number of member customers with at least one row equals `expected_covered` (M-1 or M-2,
     REUSED). The result is reported as PASS/FAIL only (B10).
6. **Persist the Holdout block** to the sealed path registered for `block`. A rebuild must match the
   recorded or existing bytes, otherwise STOP. No overwrite, no reseal.
7. **Return only:**
   - the Development block;
   - metadata: block name, sealed path, file and content SHA-256, columns, boolean checks, and orphan
     counts (`rows`, `distinct_keys`, split by reason `null_key` or `outside_membership`).

   Orphans lie outside the membership, so their counts reveal nothing about the Holdout.

**Never returned or exposed:** Holdout rows, IDs, values, row counts or statistics; Development raw-row
counts; coverage counts. Exception messages carry check names only.

**Compare-only mode:** as `route_block`. No write, no unlock, no change to the unlock log, no Holdout data
returned.

**Registry:**

- `SEALED_BLOCKS` gains `bureau` → `data/sealed/holdout_bureau.parquet` and `bureau_balance` →
  `data/sealed/holdout_bureau_balance.parquet`.
- `SEALED_MARKERS` gains `holdout_bureau`.
- `route_rows` is not gated: like `route_block`, it is the sanctioned class (c) API (DEC-055).

**Call names:** the routing code calls no name in the STEP 2.2 G23 list or the STEP 2.3 no-fit list.

## D. Grain, key path, orphans

| Block | Rows routed | Customer key | Orphans excluded and counted (B11) |
|---|---|---|---|
| BUR | `bureau` rows | `bureau.SK_ID_CURR` | rows whose `SK_ID_CURR` is outside the membership (K6b: 42,320 keys historically) |
| BB | `bureau_balance` rows, with `SK_ID_CURR` attached from `bureau` through `SK_ID_BUREAU` by a key-only join in `bureau.py` | attached `SK_ID_CURR` | rows whose `SK_ID_BUREAU` has no `bureau` row (null key; K6a: 43,041 loans historically), and rows whose customer is outside the membership |

- `bureau_balance` is never joined to `application_train` (STEP 1.3 §1).
- No person identity is inferred (PEC-C-08).
- The origin of orphans is not inferred (PEC-C-10).

## E. Feature families and exact features (B4, B5, B6, B7, B8, B9)

All aggregation is per customer: it is label-free and deterministic, and it has no cross-customer statistic
and no fitted parameter.

**Naming:**

- `BUR_` and `BB_` prefixes;
- category values are sanitised: upper case, every non-alphanumeric run replaced by `_`;
- the unlisted bucket is `UNLISTED`.

**BUR block** — key `SK_ID_CURR` plus **72 predictors**:

| Family | Features | Transform | Count |
|---|---|---|---:|
| F1 presence/count | `BUR_ROW_COUNT`; `BUR_PRESENT` (1 when the count is > 0, otherwise 0) | `aggregate.count`, `aggregate.presence` | 2 |
| F2 count by category | `BUR_CREDIT_ACTIVE_<v>_COUNT` (4 values + UNLISTED); `BUR_CREDIT_CURRENCY_<v>_COUNT` (4 + UNLISTED), which is the structural representation of non-currency-1 rows (B6); `BUR_CREDIT_TYPE_<v>_COUNT` (15 + UNLISTED) | `aggregate.count_by_category` | 26 |
| F3 monetary, currency 1 only (B6) | `AMT_CREDIT_SUM`, `AMT_CREDIT_SUM_DEBT`, `AMT_CREDIT_SUM_LIMIT`, `AMT_CREDIT_SUM_OVERDUE`, `AMT_CREDIT_MAX_OVERDUE`, `AMT_ANNUITY` × {sum, mean, min, max}, over rows with `CREDIT_CURRENCY = currency 1` | `aggregate.sum` / `mean` / `min` / `max` | 24 |
| F3 other numeric, all rows | `CREDIT_DAY_OVERDUE`, `CNT_CREDIT_PROLONG` × {sum, mean, min, max} | same | 8 |
| F4 temporal, raw sign (B9) | `DAYS_CREDIT`, `DAYS_CREDIT_ENDDATE`, `DAYS_ENDDATE_FACT`, `DAYS_CREDIT_UPDATE` × {min, max, mean}, named `BUR_<column>_<agg>` with no semantic renaming | `aggregate.min` / `max` / `mean` | 12 |

**BB block** — key `SK_ID_CURR` plus **17 predictors**:

| Family | Features | Transform | Count |
|---|---|---|---:|
| F1 | `BB_PRESENT`; `BB_ROW_COUNT` (months over all loans); `BB_LOAN_COUNT` (loans with at least one month) | `aggregate.presence`, `aggregate.count`, `aggregate.two_stage` | 3 |
| F5 two-stage | per loan, the number of months; then per customer {min, max, mean} of that count | `aggregate.two_stage` | 3 |
| F2 STATUS counts (B8) | `BB_STATUS_<code>_COUNT` for the 8 STEP 1.3 codes + UNLISTED: raw counts of months, with no ordering | `aggregate.count_by_category` | 9 |
| F4 temporal (B7, B9) | `BB_MONTHS_BALANCE_MIN`, `BB_MONTHS_BALANCE_MAX`, raw sign; every month kept, including 0 | `aggregate.min` / `max` | 2 |

**Technical rules** (contract conventions, not semantics):

- Missing source values are skipped.
- `sum`, `mean`, `min` and `max` of a group with no non-missing value are **NaN**. `sum` is never 0 on
  empty input (min-count 1).
- Counts are integer and never missing.
- A value outside the STEP 1.3 vocabulary is counted in `UNLISTED`, so no observation is lost (B5).
- The order of rows inside a customer does not affect any result.

## F. No-source-rows semantics (B2)

- Zero observed source rows at the aggregation grain → counts = 0, presence flag = 0, numeric aggregates
  = NaN.
- 0 is a row count, not a business meaning.
- **Contract vocabulary, additive:** `missing_semantics` gains `NO_SOURCE_ROWS`.
  - **Meaning:** a missing value means that the customer has zero observed source rows at the aggregation
    grain, or that every source value of the group is missing. The family's presence flag tells the two
    cases apart.
  - **Where used:**
    - numeric aggregates → `NO_SOURCE_ROWS`;
    - counts and presence flags → `NOT_APPLICABLE` (they never hold a missing value; a gate verifies
      this).

## G. Feature-contract extension (B12, OD-12) — additive only

The STEP 2.3 constants (`FIELDS`, `KINDS`, `DTYPES`, `MISSING_SEMANTICS`, `TRANSFORMS`, `ABLATION_GROUPS`)
are **not changed**, so the recorded STEP 2.3 contract stays valid. New constants are added:

| Item | Rule |
|---|---|
| `DERIVED_TRANSFORMS` | `aggregate.count`, `aggregate.presence`, `aggregate.sum`, `aggregate.mean`, `aggregate.min`, `aggregate.max`, `aggregate.count_by_category`, `aggregate.two_stage`; each has parameter source `NONE`. `aggregate.presence` is the deterministic `count > 0` indicator required by B2; it was not in the candidate list (O-3) |
| `DERIVED_MISSING_SEMANTICS` | `NO_SOURCE_ROWS` |
| `source_columns` | **substantive** raw columns only (O-5): columns whose values directly take part in computing the feature. They are written table-qualified (`table.csv:COLUMN`) so that inheritance matching is exact; the raw application entries of STEP 2.3 keep unqualified names. **Included:** value columns, and filter columns whose values select the aggregated rows (`bureau.csv:CREDIT_CURRENCY` for F3 monetary). **Not included:** keys used only to route, group, join or identify entities (`SK_ID_CURR`, `SK_ID_BUREAU`, and `MONTHS_BALANCE` where it only identifies the month row) — these belong to `grain_path`. A key whose value is itself aggregated becomes substantive, for example `BB_MONTHS_BALANCE_MIN` / `_MAX` read `bureau_balance.csv:MONTHS_BALANCE`. Pure row counts and presence flags have an empty `source_columns`; their `derived_from` names the counted rows |
| `derived_from` | table-qualified lineage, for example `["bureau.csv:AMT_CREDIT_SUM"]`, or the counted representation for row counts (`"bureau.csv rows"`). Two-stage features add their intermediate per-loan representation, for example `"bureau_balance.csv:month_count_per_SK_ID_BUREAU"` |
| `grain_path` | structural keys and dimensions used to route, group, join or define the aggregation grain. BUR `["SK_ID_BUREAU", "SK_ID_CURR"]`; BB `["SK_ID_BUREAU", "MONTHS_BALANCE", "SK_ID_CURR"]`, where the path into `SK_ID_CURR` goes through the `bureau` join on `SK_ID_BUREAU` |
| `ablation_groups` | BUR `["A", "B", "C", "D"]`; BB `["B", "D"]` (DEC-027) |
| `is_raw_input` | `false` for every derived feature, with `derived_from` non-empty |
| `categories` | `null` (W6 carries to STEP 2.7) |
| `kind` | `key` or `predictor`. A block has exactly one key and **at most one** label; the BUR and BB blocks have no label |
| `validate` | accepts the union of base and derived vocabularies; raw inputs still need `identity`; derived features need a derived transform; `missing_semantics` must match the transform class (§F); `source_columns` may be empty only for `aggregate.count`, `aggregate.presence` and the row-count part of `aggregate.two_stage` |

No `whatif_editable`, no clip field and no new field.

## H. Leakage provenance (DEC-058)

**Two kinds of provenance (O-5).** Both are kept, so no assessment is lost.

1. **Substantive source-column provenance — feature level.** A derived feature's `leakage.direct` lists
   **every** STEP 1.7 assessment placed on any of its substantive `source_columns`, copied verbatim as
   `{assessment_id, constituent_id, dimension, status}`. If no substantive source column has an
   assessment, including a feature with an empty `source_columns`, the value is
   `NO LEAKAGE STATUS FROM STEP 1.7`. `block_references` is `[]`; no set-level assessment exists on these
   tables.
2. **Structural grain/join provenance — block level.** Assessments placed on keys and dimensions of the
   block's `grain_path` are **not** inherited by every feature merely because the key routes, groups,
   joins or identifies rows. They are recorded once per block in evidence 11 (`structural_provenance`),
   verbatim, with the key and its role:
   - **BUR:** CS-16.C2 on `bureau.csv:SK_ID_BUREAU` (entity identification).
   - **BB:**
     - CS-16.C2 on `bureau.csv:SK_ID_BUREAU`, the join from `bureau_balance` into `bureau`;
     - CS-07.C1 on `bureau_balance.csv:MONTHS_BALANCE`, which identifies the month row.

     Every BB aggregate includes the month-0 rows (B7), so this SIGNAL_NOT_EXCLUDED is visible at
     block level for STEP 2.8.

**Assessments on `bureau.csv` and `bureau_balance.csv`** (evidence 06, verbatim):

| Constituent | Column | OUTCOME | AVAILABILITY |
|---|---|---|---|
| CS-04.C1 | `DAYS_CREDIT_UPDATE` | NOT_ASSESSABLE | SIGNAL_NOT_EXCLUDED |
| CS-05.C1 | `DAYS_CREDIT_ENDDATE` | NOT_ASSESSABLE | SIGNAL_NOT_EXCLUDED |
| CS-06.C1, C2, C3 | `AMT_CREDIT_SUM`, `AMT_CREDIT_SUM_DEBT`, `AMT_CREDIT_SUM_LIMIT` | NOT_ASSESSABLE | NOT_ASSESSABLE |
| CS-06.C4 | `AMT_CREDIT_SUM_OVERDUE` | SIGNAL_NOT_EXCLUDED | NOT_ASSESSABLE |
| CS-06.C5 | `CREDIT_ACTIVE` | NOT_ASSESSABLE | NOT_ASSESSABLE |
| CS-07.C1 | `bureau_balance.MONTHS_BALANCE` | NOT_ASSESSABLE | SIGNAL_NOT_EXCLUDED |
| CS-08.C1 | `DAYS_CREDIT` | NOT_ASSESSABLE | NOT_ASSESSABLE |
| CS-16.C2 | `SK_ID_BUREAU` | NOT_ASSESSABLE | NOT_ASSESSABLE |

- **Matching by table.** Assessments are matched to source columns by table as well as by column name, so
  no meaning moves between same-named columns (PEC-C-04).
- **Audit records.** Every feature with at least one SIGNAL_NOT_EXCLUDED in its substantive inheritance
  gets a record from the approved template:
  - `finding` keeps the fixed wording;
  - `owner_decision_ref` is `DEC-058`;
  - the evidence records the derived number of records.

  This covers 12 features:
  - BUR features from `DAYS_CREDIT_UPDATE` (3), `DAYS_CREDIT_ENDDATE` (3) and `AMT_CREDIT_SUM_OVERDUE`
    (4);
  - BB `BB_MONTHS_BALANCE_MIN` and `_MAX`.

  The block-level structural SIGNAL_NOT_EXCLUDED of CS-07 on BB is recorded verbatim in
  `structural_provenance`. It creates no feature-level verdict, and it is carried to STEP 2.8.
- **No verdict.** Nothing is labelled SAFE, UNSAFE, KEEP or DROP. Eligibility is decided at STEP 2.8.
- **Coverage.** Each of the 20 assessments of `bureau.csv` and `bureau_balance.csv` in evidence 06 must
  appear in at least one of:
  - substantive feature-level inheritance;
  - block-level structural provenance;
  - a "not read" list with a reason.

  None may be missing or reworded.
  - CS-16.C2 is covered structurally.
  - CS-07.C1 is covered both substantively (`BB_MONTHS_BALANCE_MIN` / `_MAX`) and structurally (BB grain).
  - CS-04, CS-05, CS-06 (C1–C5) and CS-08 are covered substantively.
- **CS-08** (a `bureau` record that may be the current loan) is a row-level question. It is inherited only
  through `DAYS_CREDIT`, recorded as a carry-forward, and not resolved.

## I. Holdout statistics boundary (B10, OD-10)

**The evidence and report never hold:**

- any Holdout statistic;
- any Development count that has a full-table counterpart in PHASE 1, from which a reader could derive the
  Holdout value by subtraction: customers with history, raw-row counts per partition, per-column counts,
  category frequencies, coverage counts.

**They may hold:**

- PASS/FAIL results;
- hashes, paths and schemas;
- the Development membership size, which is already public in evidence 09;
- orphan counts, which lie outside the membership.

The rule applies to STEPs 2.4–2.7.

## J. Evidence

`docs/evidence/11-bureau-aggregation/evidence.json`, canonical JSON:

- provenance, pins, raw integrity;
- sources (paths, SHA-256, REUSED references);
- membership (hashes REUSED, verified NEW);
- for each block, BUR and BB:
  - columns and dtypes;
  - the Development entry (path, SHA-256, content SHA-256, rows = Development membership size);
  - the Holdout entry (path, file and content SHA-256, columns);
  - checks (PASS/FAIL);
  - orphans;
- Development-only checks: reference oracle, chunk-size and row-order invariance, `TARGET`
  independence;
- contract (the additive vocabularies, entries, problems);
- leakage provenance:
  - feature-level substantive inheritance;
  - block-level `structural_provenance`;
  - coverage over 20 assessments;
- audit records;
- scans (no-fit, access);
- governance counts;
- notes;
- verdict.

## K. Report

`docs/11-bureau-aggregation.md` is rendered from the evidence (DEC-053). Sections:

1. sources and integrity;
2. grain and key path;
3. routing and partition invariance;
4. orphans;
5. feature families and the contract;
6. no-source-rows rule;
7. leakage provenance and audit;
8. preserved unresolved items;
9. limitations;
10. reproduction;
11. provenance.

## L. Gates

| Gate | Check |
|---|---|
| G1–G2 | Raw integrity before and after; SHA-256 unchanged |
| G3 | Pins intact |
| G4 | Source SHA-256 values equal evidence 08; evidence 08, 09 and 10 PASS |
| G5 | Sealed membership verified; `unlock_count = 0`; `holdout_ids.parquet`, `splits.json`, `unlock_log.json` and the STEP 2.3 sealed blocks keep SHA-256, size and mtime |
| G6 | Schema: columns of BUR (73) and BB (18) equal the contract lists of §E, which are built independently from evidence 02 vocabularies |
| G7 | Partition invariance, three layers, for both blocks |
| G8 | Reference oracle: the Development blocks equal an independent reference implementation in the script, canonical comparison, on Development rows only |
| G9 | Coverage: the internal check against M-1 (BUR) and M-2 (BB) is PASS |
| G10 | No-source-rows rule: counts and flags never missing; numeric aggregates NaN exactly where §E/§F say |
| G11 | Chunk-size invariance (two chunk sizes) and row-order invariance (shuffled rows), on Development, by content hash |
| G12 | `TARGET` independence: `TARGET` is never read; the scan finds no label reference in `bureau.py` |
| G13 | Routing exposure: `route_rows` returns only the Development block and the allowed metadata; compare-only mode writes nothing; the evidence holds no forbidden count (§I) |
| G14 | Contract `validate` with no problem for both blocks; the STEP 2.3 contract still validates |
| G15 | Leakage provenance:<br>• substantive inheritance verbatim per DEC-058;<br>• no key used only for grain or join among `source_columns`;<br>• structural provenance recorded per block, verbatim;<br>• coverage 20 of 20, none missing, none reworded;<br>• audit records for every feature with a substantive SIGNAL_NOT_EXCLUDED;<br>• no verdict word |
| G16 | No-fit scan: `bureau.py` and the routing functions have no `fit`, `transform`, `fillna`, `interpolate`, `replace`, `clip`, `quantile`, `median`, `std`, `get_dummies`, `sklearn` import or category cast. The routing functions also have no aggregation call |
| G17 | Access scan clean, including `holdout_bureau` |
| G18 | Sealed blocks: rebuild bytes equal the recorded bytes; nothing overwritten |
| G19 | Report equals the rendering of the evidence |
| G20 | Determinism M/A/E, `PYTHONHASHSEED` 0 and 1 |
| G21 | Write scope |
| G22 | `pytest`, including hygiene and every earlier test suite |
| G23 | Governance counts 58 · 10 · 8; 59 · 11 · 8 after DEC-059 (§R reconciliation note) |

## M. Stop conditions

STOP + OWNER REVIEW REQUIRED when any of the following happens:

- a pin or the raw integrity check is broken;
- membership or a seal hash changed, or `unlock_count` changed;
- any partition-invariance layer fails;
- the reference oracle, coverage, chunk invariance or row-order invariance fails;
- a fitted parameter or a cross-customer statistic appears;
- Holdout data, or a reverse-engineerable count, is exposed;
- a sealed file is rebuilt with different bytes;
- contract or audit validation reports a problem, or an assessment is missing, renamed or collapsed;
- the label is read;
- a write falls outside the allowed scope;
- a historical-validator failure falls outside the accepted list (§R);
- an unresolved item gets resolved, or a needed decision is missing.

## N. Determinism

| Layer | Evidence | Rule |
|---|---|---|
| M | canonical content hashes of the four outputs | equal across builds |
| A | Parquet bytes | equal across builds and canonical outputs |
| E | evidence and report bytes | equal across builds |

Two further layers are part of determinism: chunk-size invariance and row-order invariance (G11).

## O. Tests

New `tests/test_bureau.py`, plus additions to `tests/test_feature_contract.py` and
`tests/test_leakage_audit.py`. All use synthetic data in `tmp_path`; real sealed files are never opened.

| Area | Tests |
|---|---|
| Aggregation | every family checked against hand-computed results on small multi-row tables; empty-group `sum` = NaN; currency filter; UNLISTED bucket; two-stage per-loan then per-customer; month 0 kept |
| No-source-rows | customers without rows present with counts 0, flags 0, aggregates NaN |
| Routing | the three layers pass; a cross-customer build fails layer 3; orphans excluded and counted by reason; returned metadata holds no Holdout data; compare-only writes nothing; a different sealed rebuild is refused |
| Invariance | chunk size; row order; independence of the `TARGET` values |
| Contract | derived vocabulary accepted; raw and derived rules enforced; missing-semantics class rule; a block without a label accepted; base STEP 2.3 entries still valid |
| Provenance | substantive inheritance verbatim, including two assessed columns in one feature; table-qualified matching; a key used only for grain or join is **not** inherited (a status-count feature over `STATUS` does not inherit CS-07 or CS-16.C2); a key used as a value **is** inherited (`MONTHS_BALANCE` min and max inherit CS-07); structural provenance records grain and join keys verbatim; coverage detects an assessment missing from both levels; audit records only for substantive SIGNAL_NOT_EXCLUDED |
| Scans | no-fit and access scans, including the new names |

## P. Allowed files

| File | Change |
|---|---|
| `src/features/bureau.py` | new: vocabularies (loaded from evidence 02), key attachment, BUR and BB builds, contract entries |
| `src/pipeline/splits.py` | add `route_rows` and the registry and marker entries; existing functions unchanged |
| `src/contracts/feature_contract.py` | additive constants and an extended `validate`; STEP 2.3 constants unchanged |
| `src/contracts/leakage_audit.py` | add the inheritance helpers; existing functions unchanged |
| `scripts/aggregate_bureau.py` | new: modes `build`, `validate`, `determinism` (plan §5 name) |
| `tests/test_bureau.py` | new |
| `tests/test_feature_contract.py`, `tests/test_leakage_audit.py` | additions |
| `docs/11-bureau-aggregation.md`, `docs/evidence/11-bureau-aggregation/evidence.json` | new, generated |
| `docs/quyet-dinh-da-chot.md` | DEC-058, already written in this planning round |
| this contract, the plan, `nhat-ky-thuc-thi.md` | status and journal |
| `data/processed/blocks/bureau.parquet`, `data/processed/blocks/bureau_balance.parquet`, `data/sealed/holdout_bureau.parquet`, `data/sealed/holdout_bureau_balance.parquet` | new, not committed |

## Q. Forbidden files

- `data/raw/*` and the STEP 2.1 Parquet files;
- `holdout_ids.parquet`, `splits.json`, `unlock_log.json` and the STEP 2.3 sealed and processed outputs;
- evidence 01–10 and their reports;
- every PHASE 1 artifact;
- `scripts/prepare_inputs.py`, `scripts/split_holdout.py`, `scripts/clean_application.py`;
- `src/features/application.py`;
- `src/config.py`, `src/paths.py`, `src/loading.py`, `requirements.txt`, `.gitignore`;
- `plan.md`, `execution-plan-phase-2.md`;
- the two untracked PHASE 4 files.

## R. Regression and historical baseline (O-2)

Every failure of a historical validator falls into exactly one class, and each class is reported in its
own table.

| Class | Definition | Treatment |
|---|---|---|
| **Implementation regression** | A new implementation, data or test failure: any failing gate not listed below, or a listed gate failing for any reason other than the one stated | **NEW FAILURE → STOP + OWNER REVIEW REQUIRED** |
| **Governance baseline drift** | A closed STEP whose validator and evidence keep the governance snapshot of its closure (57 · 9 · 8), while the DEC registry changed after closure (DEC-058: 58 · 10 · 8); the failure is caused **only** by the count difference | Reported separately; not a NEW FAILURE; no historical evidence or closure snapshot is rewritten; no DEC |
| **Later-STEP scope baseline** | A closed STEP's write-scope gate fails only because files of a later approved STEP exist (the pattern already accepted for STEP 2.1 G15 and STEP 2.2 G20) | Reported separately; not a NEW FAILURE |

**Reconciliation after DEC-059 (Owner decision, 2026-10-03).** DEC-059 was committed on its own in `620a0e8`, before
the final STEP 2.4 validation. The current counts are now DEC 59 · DEC-049+ 11 · `[CHƯA CHỐT]` 8, and STEP 2.4 checks
and records these counts. The closure snapshots stay as written: STEP 1.8 48 · 0 · 8, STEP 2.1 54 · 6 · 8, STEP 2.2
and STEP 2.3 57 · 9 · 8; their governance gates are classified as drift against the current counts. The STEP 1.8
failures accepted earlier (L1.3, L1.4, L1.5, L3.20, L4.19) are accepted only when the pinned
`docs/evidence/11-bureau-aggregation/phase1-baseline-manifest.json` (every file tracked at `6682940`, with its
accepted SHA-256), the handoff provenance and the pinned handoff evidence all match; a classification made without
that baseline is an implementation regression (`CAUSE_NOT_PROVEN`). No historical artifact is rewritten and no DEC
is created.

**Expected entries after DEC-058 and STEP 2.4:**

| Validator | Governance baseline drift | Later-STEP scope baseline |
|---|---|---|
| STEP 2.3 `clean_application.py` | **G21**: counts. Determinism **G18**, classified as drift only under the rule below | **G19**: STEP 2.4 files and sealed blocks |
| STEP 2.2 `split_holdout.py` | **G22**: counts. Determinism **G19**, under the rule below | **G20**: as already accepted |
| STEP 2.1 `prepare_inputs.py` | **G18**: as already accepted | **G15**: as already accepted |
| STEP 1.8 `phase1_handoff.py` | L3.21 among the six known failures, as already accepted; the other five stay as accepted | — |

**Rule for determinism drift.** A failing STEP 2.2 or STEP 2.3 determinism check counts as governance
drift only if all of the following hold:

1. every rebuilt data artifact is byte-identical to the canonical artifact (layer A);
2. the membership or content hashes are equal (layer M);
3. the rebuilt evidence equals the canonical evidence once the `governance` block and the `verdict` are
   removed, the verdict being the one derived from the count check;
4. the rebuilt report differs from the canonical report only in lines rendered from those two fields.

The STEP 2.4 validation runs this comparison and records the result. Any other difference is an
implementation regression.

Every gate not listed must stay PASS:

- STEP 2.3 G1–G17. Its value oracle, invariance, contract (G12) and audit (G13) gates depend on unchanged
  base constants.
- STEP 2.2 G1–G18 and G23.

## S. Dependencies

| STEP | Impact |
|---|---|
| 2.5, 2.6 | May reuse `route_rows`, the derived vocabulary (B2, B12) and DEC-058, but each needs its own brainstorm, plan and approval (OD-14). 365243 in `previous_application` stays open for STEP 2.5 |
| 2.7 | Assembles APP, BUR and BB on `SK_ID_CURR` (307,511, no fan-out); fills `categories`; decides clip policy and business-critical columns |
| 2.8 | Eligibility of every feature carrying SIGNAL_NOT_EXCLUDED (CS-02, CS-04, CS-05, CS-06.C4, CS-07); leakage threshold; Development data-quality report |

## T. Owner decision points

| Point | Status |
|---|---|
| B1–B12, OD-1 – OD-17, DEC-058 | [OWNER-DECIDED] 2026-10-02 |
| Governance reconciliation after DEC-059 (59 · 11 · 8); DEC-059 committed separately in `620a0e8` | [OWNER-DECIDED] 2026-10-03 |
| O-1 Contract and plan for cook preparation | [REQUIRES OWNER DECISION] |
| O-2 Classify historical-validator failures as implementation regression, governance baseline drift or later-STEP scope baseline (§R) | Revised per Owner review 2026-10-02; [REQUIRES OWNER APPROVAL] of the revision |
| O-3 `aggregate.presence` added to the transform registry for the B2 presence flags | [OWNER-DECIDED] 2026-10-02 |
| O-4 Two blocks (BUR and BB) instead of one, so that ablation groups A–D vs B/D stay separable | [OWNER-DECIDED] 2026-10-02 |
| O-5 Substantive `source_columns` vs structural `grain_path`: keys used only to route, group, join or identify are not inherited per feature; their assessments are kept as block-level structural provenance (§G, §H) | Revised per Owner review 2026-10-02; [REQUIRES OWNER APPROVAL] of the revision |
| Authorization to cook | [REQUIRES OWNER DECISION] |
