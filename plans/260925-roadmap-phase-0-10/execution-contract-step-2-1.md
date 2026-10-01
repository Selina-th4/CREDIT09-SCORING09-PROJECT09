# STEP 2.1 Execution Contract — Input validation and data preparation

**Status:** `[DRAFT — OWNER-APPROVED FOR COOK PREPARATION]` 2026-10-01. `ck cook` requires a separate
Owner instruction.
**Execution plan:** [`execution-plan-step-2-1.md`](execution-plan-step-2-1.md)
**PHASE plan:** [`execution-plan-phase-2.md`](execution-plan-phase-2.md)
**Baseline:** `HEAD = origin/main = 3149051` · tag `phase1-closed` → `5ef25a0`
**Governing decisions:** DEC-008, DEC-009, DEC-045, DEC-049, DEC-051, DEC-053

---

## Document control

| Item | Value |
|---|---|
| Language | English — project convention from STEP 1.6 onward |
| Hierarchy | PHASE → STEP → PHA (DEC-002) |
| Decisions created | none |
| `BUILD_DATE` | `2026-10-01`, the Owner approval date of this contract — governance metadata recorded in this contract only; never written into Parquet, evidence or report content; the clock is never read |

---

## 1. Objective

RAW → integrity verification → deterministic Parquet staging → N2 structural check → evidence →
validation. Nothing else.

## 2. Inputs

| Input | Use |
|---|---|
| `data/raw/` — exactly seven data tables: `application_train`, `bureau`, `bureau_balance`, `previous_application`, `installments_payments`, `POS_CASH_balance`, `credit_card_balance` | staged |
| `data/raw/HomeCredit_columns_description.csv` | integrity and provenance check only; **not staged** [OWNER-DECIDED]: it is metadata (the data dictionary), not a feature-pipeline data table |
| `data/raw/CHECKSUMS.txt` | integrity reference |
| `src/loading.RAW_FILE_SPECS` | expected rows, columns and key columns |
| PHASE 1 evidence 01–04 and 07 | pinned by SHA-256; key and row facts reused as REUSED values |

## 3. Immutable-source constraints

- No file under `data/raw/` is opened for writing, moved, renamed or touched.
- Raw integrity (`verify_raw_data()`, 8/8) is checked before and after the build; the SHA-256 of every raw
  file is identical before and after.
- No committed PHASE 1 artifact is modified (PEC-B-14).

## 4. Staging behaviour

- One Parquet file per feature table: `data/interim/<table stem>.parquet` (seven files).
- Reading: `pandas.read_csv(path, low_memory=False, float_precision="round_trip")` with the default
  missing-value handling and the encoding of `RAW_FILE_SPECS`. [OWNER-DECIDED] 2026-10-01: `round_trip`
  parses each numeric field to the float64 value its text denotes, so the staged values preserve the CSV
  text; the default pandas float parser does not round every 17-significant-digit field correctly (first
  build: 430,424 mismatches in three tables). This is a STEP 2.1 pipeline choice: PHASE 1 measurements used
  the default parser, that remains a historical fact, and no PHASE 1 artifact is changed or rebuilt.
- Writing: `pyarrow` through `DataFrame.to_parquet` with no index, `zstd` compression at a fixed level,
  a fixed row-group size and fixed writer options, all pinned as constants in code and recorded in
  evidence. No date, timestamp, host or path is written into a Parquet file.
- Row order is the CSV order. Column order is the CSV header order. No column is added, dropped, renamed,
  cast for convenience or reordered.
- Staging is representation only: no cleaning, no imputation, no encoding, no clipping, no aggregation.

## 5. N2 exact definition

- Table: `application_train` (staged Parquet, after the oracle of §10 passes).
- Compared columns: every column except `SK_ID_CURR` and `TARGET` (120 of 122). The exact ordered list is
  recorded in evidence.
- A **N2 group** is a set of two or more rows whose values are equal in every compared column under §6.
- `TARGET` is not read by the N2 computation. No identity is inferred: a N2 group does not mean the rows
  belong to one person.
- Output: the number of groups, the number of rows in groups, the size of each group and the `SK_ID_CURR`
  values of each group, sorted.

## 6. Missing-value equality semantics

| Case | Rule |
|---|---|
| Missing vs missing in the same column | equal |
| Missing vs any value | not equal |
| Numbers | equal when the parsed float64 / int64 values are equal; `-0.0` equals `0.0` |
| Strings | exact, case-sensitive; whitespace is not stripped |
| Mixed object column (string and number) | compared by the parsed value and its type |

The comparison is implemented with an order-independent grouping that treats missing values as one state
(for example `groupby(..., dropna=False)`), and its behaviour on missing values is pinned by unit tests.

## 7. N2 material-finding rule

[OWNER-DECIDED] DEC-049: any N2 group of size ≥ 2 is a material finding. No other threshold exists.

On a finding: evidence and report are still written; the STEP verdict is `N2 FINDING — OWNER REVIEW
REQUIRED`; STEP 2.2 must refuse to start while this verdict stands without a recorded Owner decision.
No deduplication, drop, merge or raw-data change.

## 8. Expected outputs

| Output | Committed |
|---|---|
| `data/interim/<table>.parquet` × 7 | no (DEC-014); pinned by SHA-256 in evidence |
| `docs/evidence/08-input-staging/evidence.json` | yes |
| `docs/08-input-staging.md` — rendered from evidence | yes |
| `src/pipeline/evidence.py`, `src/pipeline/staging.py`, `src/pipeline/duplicates.py`, `scripts/prepare_inputs.py`, `tests/test_staging.py`, `tests/test_duplicates.py` | yes |

## 9. Evidence schema

```
{
  "step": "STEP 2.1",
  "provenance": {python, pandas, pyarrow, numpy, parquet_writer_options,
                 read_options, raw_files: [{file, sha256}], phase1_pins: [{file, sha256}]},
  "raw_integrity": {"before": [...problems], "after": [...problems]},
  "tables": {
    "<table>": {
      "csv": {sha256, rows, columns, ordered_columns, key_sequence_sha256},
      "parquet": {path, sha256, rows, columns, dtypes, key_sequence_sha256},
      "oracle": {rows_equal, columns_equal, key_order_equal,
                 numeric_mismatches, string_mismatches, missing_mismatches},
      "na_tokens": {"<token>": count},
      "keys": {columns, unique, duplicates, phase1_reference}
    }
  },
  "n2": {table, compared_columns, groups, rows_in_groups, group_sizes, group_ids, verdict},
  "verdict": "PASS" | "N2 FINDING — OWNER REVIEW REQUIRED" | "STOP"
}
```

Every number carries a provenance class: NEW (measured here), REUSED (from pinned PHASE 1 evidence) or
DERIVED (computed from recorded operands).

## 10. Validation gates

| Gate | Check |
|---|---|
| G1 | Raw integrity 8/8 before the build |
| G2 | Raw integrity 8/8 after the build; raw SHA-256 unchanged |
| G3 | PHASE 1 pins intact (evidence 01–04, 07) |
| G4 | Rows: Parquet = CSV = `RAW_FILE_SPECS` (REUSED) for each table |
| G5 | Ordered column list of the Parquet equals the CSV header |
| G6 | Ordered row identity: SHA-256 of the key sequence is equal for CSV and Parquet |
| G7 | Numeric oracle: each numeric value equals the independent numpy parse of the raw text; missing exactly where the raw field is empty |
| G8 | String oracle: each object value equals the raw text; missing exactly where the raw field is empty |
| G9 | NA-token audit: no non-empty raw field equals a pandas default missing-value token |
| G10 | Key uniqueness re-measured and equal to PHASE 1 (PEC-D-02) |
| G11 | N2 compared exactly the 120 columns; `TARGET` not read by N2 |
| G12 | N2 verdict recorded under DEC-049 |
| G13 | Report re-rendered from evidence is byte-identical to the committed report |
| G14 | Two builds produce byte-identical Parquet files, evidence and report |
| G15 | Writes only under `data/interim/`, `docs/08-input-staging.md`, `docs/evidence/08-input-staging/` |
| G16 | Static scan of the STEP code: no imputation, clipping, aggregation, model library, split or Holdout path |
| G17 | `pytest` passes, including the hygiene test |
| G18 | Governance counts reported: DEC, DEC-049+, `[CHƯA CHỐT]` unchanged by the STEP |

## 11. Determinism requirements

- Same raw files, same environment (`requirements.txt`), same code → byte-identical Parquet, evidence and
  report across two builds, including under different `PYTHONHASHSEED` values.
- Writer options, compression codec and row-group size are constants. No timestamp, host or path enters
  any output; a rebuild on another date yields the same Parquet, evidence and report bytes. Governance
  metadata (`BUILD_DATE`, the approval date) lives only in this contract.

## 12. Hash requirements

- SHA-256 of every raw file (checked against `CHECKSUMS.txt`), of every Parquet output, of the PHASE 1
  pins and of the key sequences.
- Byte equality is claimed only between two Parquet builds, never between CSV and Parquet. CSV ↔ Parquet
  equivalence is the value oracle of G4–G9.

**Known limitations of the value oracle** (stated, not overclaimed):

- For a column parsed as numeric, the Parquet file keeps the parsed value, not the source text: two texts
  that parse to the same number (for example `1.50` and `1.5`) are not distinguished.
- Numeric equality is defined against a correctly rounded float64 / int64 parse of the raw text through
  numpy and is exact: floats are compared bit for bit, with no tolerance, no rounding and no approximate
  comparison. The `round_trip` reader uses the same correctly rounded conversion, whose result is unique;
  the check proves that staging, typing and writing preserved every value. Any mismatch stops the STEP (S3).
- The parser choice does not change the raw source and does not alter any historical PHASE 1 artifact.
- Missing is defined as an empty raw field; any other default missing-value token stops the STEP (S4).

## 13. Raw-data integrity requirements

`verify_raw_data()` returns no problem before and after; any problem stops the STEP before any output is
written or, after the build, marks it STOP.

## 14. Failure and stop conditions

| # | Condition | Action |
|---|---|---|
| S1 | Raw integrity problem | stop; report |
| S2 | Broken PHASE 1 pin | stop; report |
| S3 | Oracle mismatch (G4–G8) | stop; report the table and column; no workaround |
| S4 | Non-empty default NA token present (G9) | stop; the Owner decides the read configuration |
| S5 | Key uniqueness differs from PHASE 1 | stop; report |
| S6 | N2 group of size ≥ 2 | write evidence and report; verdict `N2 FINDING — OWNER REVIEW REQUIRED`; STEP 2.2 blocked |
| S7 | Non-deterministic output | stop; report |
| S8 | Write outside the allowed paths | stop; report |

## 15. Non-goals

No cleaning, imputation, encoding, scaling, clipping, aggregation, customer-level history features,
Development/Holdout split, leakage selection, target association, bad rate, AUC, IV, WOE, mutual
information, model training or tuning. No change to raw data or to PHASE 1 artifacts.

## 16. Carry-forward items

| Item | Treatment in STEP 2.1 |
|---|---|
| CF-N2 | executed (§5) |
| CF-H-11.IDENTICAL_ROWS | structural part answered by N2; the outcome comparison stays out of scope |
| CF-DCL-3, CF-DCL-4 | orphan `SK_ID_CURR` counts re-measured only; origin not inferred (PEC-C-10) |
| PEC-D-01, PEC-D-02, PEC-D-05 | G1–G3, G10 |

All other carry-forward items are untouched.

## 17. Owner decision points

| Point | Status |
|---|---|
| Contract and plan for cook preparation | [OWNER-DECIDED] 2026-10-01 |
| Authorization to cook | [REQUIRES OWNER DECISION] |
| N2 definition and material-finding rule | [OWNER-DECIDED] (DEC-049) |
| Not staging the data dictionary | [OWNER-DECIDED] |
| `zstd` at a fixed level | [OWNER-DECIDED] |
| Any N2 finding | [REQUIRES OWNER DECISION] after the build |
| Any S4 NA-token finding | [REQUIRES OWNER DECISION] |

## 18. Reproducibility procedure

From the project root, with the pinned environment: run the build entry point of
`scripts/prepare_inputs.py`, then its validate entry point. A second build into a temporary directory must
match byte for byte. The exact commands are documented in `docs/08-input-staging.md`, not in code.

## 19. Rollback and no-modification guarantee

- Raw data is read-only; its SHA-256 is checked after the build.
- Outputs are new files under ignored `data/interim/`; deleting them restores the previous state.
- Committed changes are limited to the files in §8. Rollback is a revert of the STEP commit; no history
  rewrite.
