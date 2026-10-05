# STEP 2.7 Execution Contract — feature-table assembly and final feature contract

**Status:** `[CLOSED — Owner-approved 2026-10-05; code commit 80a5719; closure recorded in the journal]`
**Execution plan:** [`execution-plan-step-2-7.md`](execution-plan-step-2-7.md)
**PHASE plan:** [`execution-plan-phase-2.md`](execution-plan-phase-2.md) §STEP 2.7
**Baseline:** `HEAD = origin/main = 597f7e2` (STEP 2.6 closure) · tag `phase1-closed` → `5ef25a0` · `pytest` 328 passed
**Governing decisions:** DEC-008, DEC-017, DEC-027, DEC-028, DEC-029, DEC-039, DEC-043, DEC-050, DEC-051, DEC-052,
DEC-053, DEC-054, DEC-055, DEC-056, DEC-057, DEC-058

---

## Document control

| Item | Value |
|---|---|
| Language | English — project convention from STEP 1.6 onward |
| Source of the rules | STEP 2.7 brainstorm and Owner review, 2026-10-05: decisions OD27-01 to OD27-18 and the conflict resolutions C1 and C2 (cited as OD27-n, C1, C2); Owner decisions on the seven PHASE 2 carry-forward items and the strategy W-A, recorded in the journal on 2026-10-05 (cited as CF decisions) |
| Decisions created | None. No DEC is planned; governance stays DEC 59 · DEC-049+ 11 · `[CHƯA CHỐT]` 8 |
| Labels | `[OWNER-DECIDED OD27-n]` · `[OBSERVED]` (fact measured on committed evidence or Development files) · `[DERIVED]` (computed from committed evidence) |

## Provenance notes

| # | Note |
|---|---|
| P1 | PHASE 2 plan §STEP 2.7 names `src/features/assemble.py`, `scripts/assemble_features.py`, `data/processed/feature_table.parquet`, `data/sealed/holdout_feature_table.parquet`, `artifacts/feature_contract.json` (draft), evidence 14 and `docs/14`. It lists the business-critical columns (CF-DCL-2) and the clip policy as open points; OD27-10 and OD27-11 settle them for STEP 2.7 |
| P2 | Seven Development blocks exist, each with 246,008 rows, first column `SK_ID_CURR`, no column name shared between blocks `[OBSERVED]`. Their file and content SHA-256 are recorded in evidence 10–13 |
| P3 | Evidence 06 holds 80 STEP 1.7 assessments for the seven tables (78 on single columns, 2 for the column set CS-15.C1). All 80 are recorded in the contracts and provenance of evidence 10–13 `[DERIVED]` |
| P4 | Audit records in evidence 10–13: application 7, bureau and bureau_balance 12, previous 0, installments 0, POS 0, CARD 0; 19 in total `[OBSERVED]`. STEP 2.7 adds none and removes none |
| P5 | Evidence 11 (STEP 2.4) records the two `bureau_balance.csv:MONTHS_BALANCE` assessments both at feature level (`BB_MONTHS_BALANCE_MIN`/`_MAX`) and at block level; its coverage is 18 + 4 against 20 expected. This is a closed historical record; STEP 2.7 preserves it as recorded and does not apply the later "feature level or block level, never both" rule to it |
| P6 | The seven key entries differ: the application key entry carries CS-14.C1 and CS-16.C1 (4 assessments) and names its source column `SK_ID_CURR`; the six derived key entries carry the no-status marker and name `<table>:SK_ID_CURR` `[OBSERVED]` |
| P7 | The closed validators of STEP 2.3 to 2.6 print the bare finding "artifacts holds unexpected files"; STEP 2.1 (`write_scope_problems`) and STEP 2.2 (`splits.local_artifact_problems`) print `artifacts holds [...]` with the listing; every validator prints `data/processed holds [...]`; the sealed folder is checked through the registry `SEALED_BLOCKS` |
| P8 | `artifacts/**` is git-ignored. `artifacts/feature_contract.json` is a reproducible output, like `artifacts/splits.json`; its SHA-256 and its full content are recorded in evidence 14 |

---

## A. Scope and non-scope

**In scope:** one Development feature table and one sealed Holdout feature table assembled from the seven verified
blocks; the final feature contract (`artifacts/feature_contract.json`, draft until STEP 2.8 freezes it); the gates of
§K; evidence 14 and report 14; the regression rows and the narrow classification rule of §L; tracking of the seven
carry-forward items (§M).

**Out of scope:** any new or changed feature value; feature selection, importance or ranking; business-critical
columns; model training; preprocessing fit, imputation, scaling, encoding, WOE, binning, ratios, clipping; category
vocabulary fitting; leakage eligibility and the threshold value (STEP 2.8); calibration, SHAP, threshold selection,
model comparison, What-if logic; any Holdout analysis; PHASE 2 closure (STEP 2.9).

**Not reopened:** STEP 2.1–2.6 artifacts, blocks, evidence and closures; evidence 07; the PHASE 2 master plan.

## B. Inputs `[OBSERVED]`

| Block | Development file | Columns | Predictors | Ablation groups | Evidence |
|---|---|---:|---:|---|---|
| application | `data/processed/blocks/application.parquet` | 121 | 119 + `TARGET` (kind `label`) | A, B, C, D | 10 |
| bureau | `data/processed/blocks/bureau.parquet` | 73 | 72 | A, B, C, D | 11 |
| bureau_balance | `data/processed/blocks/bureau_balance.parquet` | 18 | 17 | B, D | 11 |
| previous | `data/processed/blocks/previous.parquet` | 183 | 182 | A, B, C, D | 12 |
| installments | `data/processed/blocks/installments.parquet` | 21 | 20 | A, B, C, D | 12 |
| pos | `data/processed/blocks/pos.parquet` | 26 | 25 | C, D | 13 |
| card | `data/processed/blocks/card.parquet` | 72 | 71 | C, D | 13 |

Each Development block holds 246,008 rows, one per Development member. The matching sealed Holdout blocks are
`SEALED_BLOCKS` entries `application`, `bureau`, `bureau_balance`, `previous`, `installments`, `pos` and `card`, with
the file SHA-256 recorded in evidence 10–13. `CODE_GENDER` stays in the separate fairness artifact (DEC-039) and is
not an input.

## C. Grain and keys (OD27-01)

- One row = one `SK_ID_CURR` of the STEP 2.2 membership of the partition. The Development table holds exactly the
  Development membership (246,008); the Holdout table holds exactly the Holdout membership; both together hold the
  307,511 members.
- The key is unique, non-null and `int64`; it is never cast.
- Customers without source rows keep the values their blocks recorded (counts and flags 0, statistics missing).
  Orphan source rows were excluded and counted at block level; assembly never sees or recreates them.
- A duplicate key, a null key, a key outside the membership or a missing member is a STOP condition, never repaired.

## D. Assembly architecture (OD27-02, OD27-04, OD27-06, OD27-16)

- **Inputs (OD27-04).** The Development block files are read only after their file SHA-256 equals the value recorded
  in evidence 10–13. No block is rebuilt.
- **Build (D1).** One pure function in `src/features/assemble.py` takes the seven block tables and the member IDs of
  a partition. It sorts each block by `SK_ID_CURR` with a stable sort, asserts that every block's key array equals the
  sorted member IDs exactly, and concatenates the columns in the order below. It performs no join, no cast, no fill
  and no computation on any value, and it does not name the label column.
- **Column order (OD27-06).** `SK_ID_CURR`, `TARGET`, then the predictors of application, bureau, bureau_balance,
  previous, installments, pos and card, each block in its recorded contract order: 508 columns.
- **Dtypes (OD27-16).** Every column keeps its block dtype (`int64`, `double` or `string`); no pandas category dtype.
- **Oracle (D2).** An independent implementation in `scripts/assemble_features.py` builds a spine of member IDs and
  left-merges each block with pandas `merge(validate="one_to_one")`, then orders the columns from the contract. It
  shares no code path with D1. The two results must be canonically equal.

## E. Holdout access boundary (OD27-03)

A new access-controlled function in `src/pipeline/splits.py` (H2) is the only code that reads sealed blocks. It:

1. verifies the membership against evidence 09 and the unlock log in its initial state (`_verified_membership`);
2. hashes each of the seven sealed block files and compares the hash with the SHA-256 recorded in evidence 10–13
   before using its values;
3. assembles the Holdout partition with the same pure function as Development;
4. checks partition equivalence: assembling the union of the Development and Holdout blocks equals, canonically, the
   union of the two assembled partitions; it also checks conservation, disjointness, membership equality and schema;
5. writes `holdout_feature_table.parquet` once through the existing seal helper, or confirms existing bytes; an
   existing seal is never replaced;
6. returns only the Development table and a record holding booleans, hashes, the path and the column schema.

**Never returned or recorded:** Holdout IDs, rows or values; `TARGET` values or counts of the Holdout; any Holdout
statistic; the Holdout row count as a number.

**Registry.** `SEALED_BLOCKS["feature_table"] = data/sealed/holdout_feature_table.parquet`; the marker
`holdout_feature_table` already exists in `SEALED_MARKERS`.

**Unchanged.** `route_rows`, `_settle_sealed`, `route_block`, their callees, `SCAN_OWNERS`, `GATED_NAMES` and the
access-scan configuration. The new function's name is not a gated name, so the script may call it; it must not be
called from anywhere else. Reading a sealed artifact inside this function is construction by route under
DEC-055(c), not an unlock: no unlock function is called and `unlock_count` stays 0 (DEC-056). The Holdout is never
used to choose a feature, tune, choose a threshold, select a model, calibrate or explain.

## F. Feature contract (OD27-07, OD27-09, OD27-10, OD27-13, C1, C2)

**File.** `artifacts/feature_contract.json`, written by the build; its SHA-256 and full content are in evidence 14.

**Entries.** 508 entries with exactly the fourteen DEC-052 fields, in table order; `order` runs 0–507. Entries are
taken verbatim from evidence 10–13 apart from `order`. No `whatif_editable` and no new field.

**Key entry (C2).** The application key entry is the single key entry of the contract. The six other key entries are
kept verbatim in the header, under their blocks. The gate is that no assessment of any block key entry is lost or
changed; the key entries are not required to be identical.

**Header.** A file-level object that carries:

- per block: evidence path and SHA-256, Development path, file SHA-256 and content SHA-256, Holdout path and recorded
  file SHA-256, column list in block order, the block's key entry verbatim, its structural or block-level provenance
  and coverage record verbatim, and the names of its audit-record features;
- ablation (OD27-13): for each configuration the blocks it contains and its predictor count, DERIVED from the entries'
  `ablation_groups`: A 393, B 410, C 489, D 506;
- policies (C1): see below;
- the same-person limitation, verbatim (DEC-050).

**Policy versus fitted parameters (C1).**

| A. PHASE 2 contract-level specification (STEP 2.7) | B. PHASE 3 fitted parameters (not in STEP 2.7) |
|---|---|
| Column order, names, dtypes, kinds, lineage, leakage provenance, missing semantics, ablation groups | Category vocabularies of the 15 string columns |
| `categories` = null for every entry (OD27-09) | Clip thresholds, if any |
| Clip policy statement only: "No clipping in PHASE 2. Any clipping parameter is fitted in fold-train or set by an Owner-approved domain rule in the phase that uses it" (OD27-10) | Imputation, scaling and encoding parameters |
| Pointer to CF-365243: unchanged in PHASE 2, handling deferred to PHASE 3 | Any 365243 treatment approved by the Owner |

No vocabulary or preprocessing parameter is fitted on all of Development, and nothing is taken from the Holdout
(DEC-029, DEC-051). DEC-017 and DEC-029 are not changed. `artifacts/feature_contract.json` is the reproducible
contract artifact of STEP 2.7; it does not close the data-derived decisions of PHASE 2 or 3: the CF-THRESHOLD value
belongs to STEP 2.8, and fitted preprocessing parameters, any fitted category vocabulary, any Owner-approved 365243
transformation and every other data-derived fitted parameter belong to PHASE 3.

## G. Missing semantics (OD27-08)

The vocabulary stays `UNRESOLVED`, `NOT_APPLICABLE`, `NO_SOURCE_ROWS`; M9/OD-10 is not reopened. Nothing is filled.

| Entries | Rule |
|---|---|
| Key and label | `NOT_APPLICABLE` |
| Application predictors (raw inputs) | `UNRESOLVED`; values kept, including 365243, XNA, Unknown and missing values |
| Derived predictors | `int64` ⇔ `NOT_APPLICABLE` (counts, flags, status counts, loan or account counts; never missing); `double` ⇔ `NO_SOURCE_ROWS` (statistics; missing when no value remains at their grain) |

This rule closes L3 at assembly level (OD27-12); `feature_contract.py` is not changed.

## H. Provenance and leakage (DEC-058)

- Feature-level `leakage` fields are copied verbatim from evidence 10–13.
- Block-level and structural provenance, the coverage records and the key entries of the derived blocks are kept
  verbatim in the header.
- All 80 assessments of evidence 06 for the seven tables appear verbatim, at feature level or in the header; none is
  lost or altered; each block's recorded coverage is reproduced as recorded (P5).
- The audit records stay the 19 records of evidence 10–13, referenced by evidence path; STEP 2.7 creates none.
- No leakage conclusion is drawn; eligibility is decided in STEP 2.8 (DEC-054).
- Terms: a **candidate** is a feature a block built; an **assembled feature** is a column of the STEP 2.7 table; an
  **eligible feature** passes the STEP 2.8 audit and threshold; a **model predictor** is chosen in PHASE 3.

## I. Determinism

Rows by ascending `SK_ID_CURR`; columns in contract order; block dtypes; nulls as Arrow nulls and NaN for doubles;
the shared Parquet writer options; no schema metadata. Two builds with `PYTHONHASHSEED` 0 and 1 must agree on M
(canonical content hashes of both tables), A (bytes of the Development table, the recorded sealed bytes and the
contract file) and E (evidence and report).

## J. Holdout boundary in outputs

Evidence 14 and report 14 hold only PASS/FAIL results, hashes, paths, schemas, the Development membership size and
counts derived from the contract. They hold no Holdout statistic and no Holdout row count. `unlock_count` stays 0.

## K. Hard gates

| Gate | Check |
|---|---|
| A0 | Preconditions: raw integrity before and after (8/8); pinned evidence 02–13 and the PHASE 1 baseline manifest intact; evidence 08–13 PASS; membership hashes equal evidence 09; unlock log in its initial state |
| A1 | Input integrity: the seven Development block files equal the file and content SHA-256 of evidence 10–13; inside the boundary, the seven sealed blocks equal their recorded file SHA-256 (PASS/FAIL only) |
| A2 | Keys: every block's sorted key array equals the membership of its partition; unique, non-null, `int64` |
| A3 | Rows: the Development table holds 246,008 rows; Development + Holdout = 307,511 (PASS/FAIL only) |
| A4 | Columns: 508 = 1 key + 1 label + 506 predictors; contract entries = table columns = sum over blocks; unique names; order exactly as §D |
| A5 | Values: every output column equals, bit for bit, the column of its source block (Development; Holdout inside the boundary) |
| A6 | Independent D2 oracle canonically equal to D1 |
| A7 | Invariance: shuffled block rows and permuted block input order give identical bytes; partition equivalence inside the boundary |
| A8 | Contract: fourteen fields per entry, `fc.validate` empty, `order` 0–507 contiguous, dtypes equal the table schema, `categories` null everywhere, no `whatif_editable` |
| A9 | Missing semantics per §G (closes L3) |
| A10 | Exclusions: no `CODE_GENDER`; `TARGET` is the only `label`; 506 entries of kind `predictor` |
| A11 | Ablation counts A 393, B 410, C 489, D 506, DERIVED from the entries; each block's groups equal its evidence |
| A12 | Provenance: 80/80 assessments verbatim; no key-entry assessment lost or changed (C2); per-block coverage equal to its evidence; audit records 19, unchanged |
| A13 | Scans: no-fit scan of `assemble.py` and the new boundary function (no fit, transform, fillna, interpolate, replace, clip, quantile, median, std, get_dummies, drop_duplicates, category casts or sklearn); label independence of `assemble.py`; access scan clean |
| A14 | Holdout boundary: record keys on a whitelist, checks boolean only; exposure scan of evidence 14; compare-only writes nothing; the seal is placed once and never replaced; earlier sealed files unchanged in size, mtime and inode; unlock log hash unchanged |
| A15 | Closure set: A15.1 determinism M/A/E; A15.2 report equals the rendering of the evidence; A15.3 writes only in the allowed paths (§O); A15.4 governance 59 · 11 · 8; A15.5 full `pytest` (328 existing tests plus every new test); A15.6 regression tallies of §L and historical determinism PASS |

A0 is added to the A1–A15 set reviewed with the Owner because every earlier step gates raw integrity, evidence pins,
the earlier evidence verdicts and the unlock log before reading anything; the A1–A15 identifiers and meanings are
unchanged, and A15 is only split into numbered parts.

## L. Regression (OD27-14, OD27-18)

- **Validators, in order:** STEP 2.6, STEP 2.5 INST, STEP 2.5 PREV, STEP 2.4, STEP 2.3, STEP 2.2, STEP 2.1, STEP 1.8.
- **`src/pipeline/regression.py`, configuration:** add `"STEP 2.6": ("G25", (59, 11, 8),
  docs/evidence/13-pos-card-aggregation/evidence.json)` to `GOVERNANCE_GATES` and `"STEP 2.6": "G23"` to
  `SCOPE_GATES`.
- **`src/pipeline/regression.py`, `scope_cause` (OD27-18):** one new branch for the exact finding "artifacts holds
  unexpected files". Because that finding carries no listing, the branch lists the `artifacts` folder itself and
  accepts the finding only when the actual listing equals `later_listings[step]["artifacts"]` exactly. Any other
  content is a problem; no other finding is affected and no general rule is widened. Every other condition of
  `scope_cause` (this step's own write scope clean, allowed changes only) still applies.
- **Later listings (STEP 2.7 baseline):** `data/processed` for STEP 2.6, 2.5 INST, 2.5 PREV, 2.4 and 2.3 = the sorted
  list of block files, `fairness_code_gender.parquet` and `feature_table.parquet`; STEP 2.2 and 2.1 =
  `["blocks", "fairness_code_gender.parquet", "feature_table.parquet"]`; `artifacts` for STEP 2.6, 2.5 INST, 2.5 PREV,
  2.4, 2.3, 2.2 and 2.1 = `["feature_contract.json", "splits.json"]`. STEP 2.1 and 2.2 print the listing, which the
  existing `holds [...]` branch compares; STEP 2.3 to 2.6 print the bare finding, which the new branch compares.
- **Sealed folder:** handled by the registry entry of §E; no framework change.
- **Determinism that must pass outright:** STEP 2.6, STEP 2.5 INST, STEP 2.5 PREV, STEP 2.4.
- **Expected tallies:** implementation regression 0; governance drift 6; later-STEP scope 7 (the write-scope gates
  of STEP 2.6, 2.5 INST, 2.5 PREV, 2.4, 2.3, 2.2 and 2.1); previously accepted 5; exit 0, empty stderr.
- The rule of OD27-18 never hides an implementation regression: any finding outside the exact listing remains an
  implementation regression.

## M. Carry-forward tracking (CF decisions, W-A)

STEP 2.7 tracks these items; it resolves none of them beyond the Owner decisions already recorded and changes no
feature value because of them.

| Item | Status (never merged with another status) | Destination |
|---|---|---|
| CF-M-3 | HANDLING RESOLVED + SEMANTIC CAUSE UNRESOLVED (37,422 `SK_ID_PREV`, loans; M-5 = 0) | STEP 2.9 closure |
| CF-M-4 | HANDLING RESOLVED + SEMANTIC CAUSE UNRESOLVED (11,372 `SK_ID_PREV`, accounts; M-6 = 0) | STEP 2.9 closure |
| CF-365243 | DEFERRED TO PHASE 3 + SEMANTIC NOT ASSERTED | PHASE 3 |
| CF-THRESHOLD | DECISION LOCATION RESOLVED, VALUE DEFERRED TO STEP 2.8 | STEP 2.8 |
| CF-N2 | RESOLVED (evidence 08, DEC-049) | STEP 2.9 closure record |
| CF-SAME-PERSON | ACCEPTED LIMITATION (DEC-050) | Later governance and reporting (PHASE 4, 11) |
| CF-DCL-2 | DEFERRED / NOT DEFINED IN STEP 2.7 | STEP 2.9, and PHASE 5 or 7 if needed |

Other carried items: L3 closed by A9 (OD27-12); L4 to STEP 2.9; F-01 (STEP 2.6 review) deferred to a separate
Owner-approved clean-up, not absorbed; the STEP 2.5 §K note (Holdout counts derivable by subtraction) stays a note
for PHASE 3.

## N. Stop conditions

- A precondition of A0 fails, or an input SHA-256 differs from its evidence.
- A key mismatch, a duplicate or null key, a missing member, a row or column count mismatch.
- A value differs from its source block, the oracle disagrees, or an invariance check fails.
- A contract, missing-semantics, ablation or provenance gate fails, or an assessment is lost or altered.
- Holdout data, IDs or statistics leave the boundary function; an existing seal would be replaced; the unlock log
  changes; a gated name or sealed literal appears outside `splits.py`.
- An M, A or E mismatch; any implementation regression; an earlier artifact changes.
- An existing test fails or would need a change to pass; a file outside §O changes; another session changes the
  working tree.
- A review finding of Critical, High or Medium severity.
- A memory risk; no code is cut to avoid it.
- A new Owner-level question.

## O. Write scope

| Kind | Paths |
|---|---|
| New | `src/features/assemble.py`, `scripts/assemble_features.py`, `tests/test_assemble.py`, `docs/evidence/14-feature-assembly/evidence.json`, `docs/14-feature-assembly.md` |
| Modified | `src/pipeline/splits.py` (registry entry and the boundary function of §E only), `src/pipeline/regression.py` (§L only), this contract and the plan, `plans/260925-roadmap-phase-0-10/nhat-ky-thuc-thi.md` (append only) |
| Closure artifact | The Pha 3 review report under `plans/reports/`, committed with the closure |
| Outputs (git-ignored) | `data/processed/feature_table.parquet`, `data/sealed/holdout_feature_table.parquet`, `artifacts/feature_contract.json` |
| Forbidden | `data/raw/`, existing `data/sealed/` files, `holdout_ids`, `splits.json`, `unlock_log`, evidence and reports 01–13, the PHASE 1 baseline manifest, `docs/quyet-dinh-da-chot.md`, `docs/00-pham-vi-du-an.md`, `plan.md`, `execution-plan-phase-2.md`, README, contracts and plans of STEP 2.1–2.6, `src/contracts/`, `src/features/{aggregation,application,bureau,previous,installments,pos_card}.py`, the earlier step scripts, existing tests, the four Owner files, tag `phase1-closed` |

## P. Test governance (CF decisions)

The 328 existing tests stay untouched; new tests are additive. Before the commit, the full suite runs on the final
code, and the exit code, test count and duration are recorded, with every code file confirmed stable before the final
build and test run. A failure is classified as implementation regression, governance baseline drift, later-step
scope, accepted historical baseline or another settled category; no test is changed to obtain a pass.

## Q. Owner decision record

| Point | Status |
|---|---|
| OD27-01 Grain | `[OWNER-DECIDED]` 2026-10-05: one row per `SK_ID_CURR` of the partition's membership; 100% coverage; key unique and non-null |
| OD27-02 Method | `[OWNER-DECIDED]` 2026-10-05: D1 builds (stable sort, exact key equality, column concatenation); D2 pandas `merge(validate="one_to_one")` is the independent oracle only |
| OD27-03 Holdout | `[OWNER-DECIDED]` 2026-10-05: H2 boundary function in `splits.py` as §E; registry entry; `unlock_count` 0; only PASS/FAIL, hashes, path and schema leave it; no DEC |
| OD27-04 Inputs | `[OWNER-DECIDED]` 2026-10-05: reuse the blocks verified against evidence 10–13; no rebuild |
| OD27-05 Columns | `[OWNER-DECIDED]` 2026-10-05: `SK_ID_CURR`, `TARGET`, 506 candidate predictors; `CODE_GENDER` stays in the fairness artifact |
| OD27-06 Order | `[OWNER-DECIDED]` 2026-10-05: §D |
| OD27-07 Contract | `[OWNER-DECIDED WITH CORRECTION]` 2026-10-05: fourteen fields plus a file-level header; no `block` field; application key entry as the key entry; the other key entries' assessments kept verbatim in the header; gate "no assessment of any block key is lost or changed" |
| OD27-08 Missing | `[OWNER-DECIDED]` 2026-10-05: vocabulary unchanged; no fill; M9/OD-10 not reopened |
| OD27-09 Categories | `[OWNER-DECIDED]` 2026-10-05: null in STEP 2.7; no vocabulary from all of Development or from the Holdout; fitted in PHASE 3 under DEC-029 |
| OD27-10 Clip | `[OWNER-DECIDED]` 2026-10-05: no clipping in PHASE 2; policy statement only |
| OD27-11 Business-critical | `[OWNER-DECIDED]` 2026-10-05: not defined in STEP 2.7; moved to STEP 2.9; no ranking, importance or selection |
| OD27-12 L3 | `[OWNER-DECIDED]` 2026-10-05: closed by A9; `feature_contract.py` unchanged |
| OD27-13 Ablation | `[OWNER-DECIDED]` 2026-10-05: header table; A 393, B 410, C 489, D 506 DERIVED |
| OD27-14 Regression | `[OWNER-DECIDED]` 2026-10-05: §L configuration and validator order |
| OD27-15 Numbering | `[OWNER-DECIDED]` 2026-10-05: evidence 14 and `docs/14` |
| OD27-16 Dtypes | `[OWNER-DECIDED]` 2026-10-05: block dtypes kept; no cast; no category dtype |
| OD27-17 Pha | `[OWNER-DECIDED]` 2026-10-05: one cook; the Holdout boundary has its own Pha 3 review item |
| OD27-18 Artifacts rule | `[OWNER-DECIDED]` 2026-10-05: `artifacts/feature_contract.json` kept; narrow `scope_cause` branch of §L; recorded as an Owner decision of this contract, not a DEC |
| C1 | `[OWNER-DECIDED]` 2026-10-05: option (i), §F; DEC-017 and DEC-029 unchanged |
| C2 | `[OWNER-DECIDED]` 2026-10-05: §F key entry |
| CF decisions and W-A | `[OWNER-DECIDED]` 2026-10-05: §M; journal entry of 2026-10-05 |
| Test governance | `[OWNER-DECIDED]` 2026-10-05: §P |
| Plan approval | `[OWNER-APPROVED WITH CONDITIONS]` 2026-10-05: A0 kept as the prerequisite gate (raw integrity, evidence 02–13 pins, evidence 08–13 PASS, unlock log and `unlock_count` 0, governance consistency); A1–A15 unchanged in ID and meaning, A15 split into A15.1–A15.6; A0 changes neither scope nor semantics of A1–A15 |
| Historical determinism | `[OWNER-APPROVED]` 2026-10-05: OD27-14 covers STEP 2.6, STEP 2.5 INST, STEP 2.5 PREV and STEP 2.4 only; regression is validation, not a historical rebuild; failures are classified, and no historical code or test is changed to obtain a pass |
| Journal entry of 2026-10-05 | `[OWNER-APPROVED]` 2026-10-05: committed with the STEP 2.7 code commit; no DEC; governance 59 · 11 · 8 |
| Repository findings of the plan | `[OWNER-APPROVED]` 2026-10-05: audit records 19 (P4), provenance 80/80 (P3), evidence 11 kept as recorded (P5), STEP 2.2 `artifacts` listing in the later listings (§L); no historical record is rewritten |
| Contract boundary | `[OWNER-APPROVED]` 2026-10-05: §F; nothing data-derived is fitted in STEP 2.7 |
| Authorization to cook | `[OWNER-APPROVED]` 2026-10-05: Pha 1 only, then Pha 2 after the Owner's review of Pha 1; recorded at closure (review finding F-03) |
| Pha 2 execution conditions | `[OWNER-APPROVED]` 2026-10-05: runs on battery power instead of AC (review observation F-05); after the A15.2 hard stop, the root-cause fix of the report renderer and one regression test, with the report re-rendered from the unchanged evidence and no rebuild, reseal or unlock (review findings F-01, F-02) |
| Review findings | AI independent-context review, PASS WITH LOW FINDINGS (`plans/reports/code-review-261005-0930-step-2-7-independent-review-report.md`, reconstructed after the original was lost in a machine restart): F-01 to F-03 accepted as governance and history findings; F-04 DEFERRED to the STEP 2.8 contract freeze; F-05 to F-08 observations |
| Closure | `[OWNER-APPROVED]` 2026-10-05: code commit `80a5719`; closure recorded in the journal |
| Open | None |
