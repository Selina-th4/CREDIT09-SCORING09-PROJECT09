# STEP 2.1 Execution Plan — Input validation and data preparation

**Status:** `[DRAFT — OWNER-APPROVED FOR COOK PREPARATION]` 2026-10-01. `ck cook` requires a separate
Owner instruction.
**Contract:** [`execution-contract-step-2-1.md`](execution-contract-step-2-1.md) — this plan implements it and
adds no rule of its own.

---

## 1. Files

| File | Change | Why it is needed |
|---|---|---|
| `src/pipeline/evidence.py` | new | Minimal primitives shared by the PHASE 2 STEPs: SHA-256, canonical JSON serialization and writing, deterministic comparison, provenance labels (DEC-053). Not a general framework. Avoids copying the PHASE 1 helpers, which stay frozen |
| `src/pipeline/staging.py` | new | CSV → Parquet with pinned read and write options; the value oracle; the NA-token audit |
| `src/pipeline/duplicates.py` | new | N2 as a pure function over a DataFrame and a column list; kept apart from staging because it is a structural check, not representation |
| `scripts/prepare_inputs.py` | new | Entry point: build (integrity → staging → oracle → keys → N2 → evidence → report) and validate (gates G1–G18) |
| `tests/test_staging.py` | new | Oracle catches a changed value, a dropped row, a reordered column and a missing-value shift; writer is deterministic; NA-token audit counts correctly — on small synthetic CSVs in a temporary directory |
| `tests/test_duplicates.py` | new | N2 groups rows equal under §6, treats missing as one state, ignores `SK_ID_CURR` and `TARGET`, and never reads `TARGET` |
| `docs/08-input-staging.md` | new, generated | Report rendered from evidence |
| `docs/evidence/08-input-staging/evidence.json` | new, generated | Evidence |
| `plans/260925-roadmap-phase-0-10/nhat-ky-thuc-thi.md` | append | STEP 2.1 status after the Owner review |

No change to `src/loading.py`, `src/config.py`, `src/paths.py` (`DATA_INTERIM` already exists), any PHASE 1
script or evidence, `requirements.txt` (`pyarrow` is already pinned) or `.gitignore` (`data/**` and
`*.parquet` are already ignored).

## 2. Build sequence

1. Raw integrity before (G1); PHASE 1 pins (G3).
2. For each of the seven tables, in `RAW_FILE_SPECS` order:
   1. read the CSV with the pinned read options;
   2. write `data/interim/<table>.parquet` with the pinned writer options;
   3. read the raw file a second time in string mode (`dtype=str`, `keep_default_na=False`) as the
      independent oracle source;
   4. compare rows, ordered columns and the key sequence (G4–G6);
   5. numeric oracle: parse the raw strings with numpy float64 / int64 and compare with the Parquet
      values, empty string ↔ missing (G7);
   6. string oracle: compare object values with the raw strings, empty string ↔ missing (G8);
   7. NA-token audit over the raw strings (G9);
   8. key uniqueness against PHASE 1 (G10).
3. N2 on `application_train` over the 120 compared columns (G11, G12).
4. Raw integrity after (G2).
5. Write evidence, render the report from it.

Memory: the largest table (`bureau_balance`, 27,299,925 rows × 3 columns) fits in memory in both typed and
string form; chunked processing is reserved for later STEPs. Peak RSS is printed to stdout only, never
written to evidence.

## 3. Validate sequence

Re-read evidence and report; recompute G1–G12 from the files on disk; re-render the report and compare
byte for byte (G13); run the static scan (G16); check the governance counts (G18). Print one line per gate
and exit non-zero on any FAIL.

## 4. Determinism procedure (G14)

Build twice into two temporary output roots with `PYTHONHASHSEED` 0 and 1; compare every Parquet file,
the evidence and the report byte for byte.

## 5. Tests

`tests/test_staging.py` and `tests/test_duplicates.py` use synthetic data only and finish in seconds. They
join the existing suite; the hygiene test covers the new code.

## 6. Checkpoint and review

1. Cook produces the files of §1, runs build, validate and the determinism procedure.
2. Stop for Owner review with the evidence summary, the gate table and the N2 verdict.
3. If N2 reports a group: stop before any commit decision on the verdict; the Owner decides.
4. Commit only after Owner approval; no push without approval.

## 7. Open points

| Point | Status |
|---|---|
| Plan for cook preparation | [OWNER-DECIDED] 2026-10-01 |
| Authorization to cook | [REQUIRES OWNER DECISION] |
| `BUILD_DATE` | `2026-10-01`, governance metadata in the contract only; never in Parquet, evidence or report content |
| Parquet compression | [OWNER-DECIDED] `zstd`, fixed level, recorded in evidence |
