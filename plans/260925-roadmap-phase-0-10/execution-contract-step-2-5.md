# STEP 2.5 Execution Contract — `previous_application` and `installments_payments` aggregation

**Status:** `[CLOSED — Owner-approved 2026-10-04; Pha A c82ccf4, Pha B df5867b; closure recorded in the journal]`. The revision records the Owner decisions taken after the second brainstorm (cited as R1–R4 and OD-n below), the Owner's final review of the open points (cited as FR-1 to FR-10), the Owner's installments review (cited as IR-1 to IR-12) and the Owner's decisions on the Pha B brainstorm (cited as ODR-B1 to ODR-B5).
**Execution plan:** [`execution-plan-step-2-5.md`](execution-plan-step-2-5.md)
**PHASE plan:** [`execution-plan-phase-2.md`](execution-plan-phase-2.md)
**Baseline:** `HEAD = origin/main = 0832caf` (STEP 2.4 closure) · tag `phase1-closed` → `5ef25a0`
**Governing decisions:** DEC-008, DEC-014, DEC-017, DEC-027, DEC-043, DEC-051, DEC-052, DEC-053, DEC-054,
DEC-055, DEC-056, DEC-057, DEC-058

---

## Document control

| Item | Value |
|---|---|
| Language | English — project convention from STEP 1.6 onward |
| Source of the rules | Owner review of the STEP 2.5 brainstorm, 2026-10-03: decisions M1–M12 (cited as M-n); Owner approval of this contract with conditions, 2026-10-03 (cited as AC); Owner installments review, 2026-10-04 (cited as IR-n); Owner decisions on the Pha B open points, 2026-10-04 (cited as ODR-Bn). The STEP 2.4 contract (closed in `0832caf`) is reused where this contract says so |
| Decisions created | None. No DEC is planned; governance stays DEC 59 · DEC-049+ 11 · `[CHƯA CHỐT]` 8 |
| Labels | `[OWNER-DECIDED M-n]` · `[DELEGATED M10]` (choice left to the implementer by the Owner) · `[PROPOSED]` (a candidate, not approved) · `[OWNER DECISION REQUIRED]` (needs the Owner before cook) · `[OBSERVED]` (PHASE 1 evidence) |

## Provenance notes

| # | Note |
|---|---|
| P1 | **365243 is unresolved** (M12). `execution-plan-phase-2.md` §STEP 2.5 says "365243 as decided in 2.3"; no such decision exists. The STEP 2.3 contract (§S: "STEP 2.5 has no decided handling to reuse") and the STEP 2.4 contract (§S) are the current statements. The PHASE 2 plan is not edited. CF-365243 stays open |
| P2 | Customer coverage uses `P_K8` = 291,057 and `I_K8` = 291,643 (evidence 07, REUSED from STEP 1.4 `K.K8_do_phu`). Both are membership checks against `application_train`; the STEP 1.8 erratum concerned the bureau tables only |
| P3 | Every STEP 1.7 assessment of the two tables is `NOT_ASSESSABLE` (24 assessments, 12 constituents); none is `SIGNAL_NOT_EXCLUDED`, so the expected number of audit records is 0 |
| P4 | The closed STEP 2.4 validator recomputes its contract (G14), provenance and audit (G15), no-fit scan (G16) and access scan (G17) from the current code and compares them with evidence 11. STEP 2.5 must not change the derived-feature vocabulary, the leakage-audit results for the STEP 2.4 inputs, the routing functions, or the scan configuration seen by those gates |

---

## A. Scope and non-scope

**In scope:** a customer-level PREV block from `previous_application` and an INST block from
`installments_payments`; each with a Development file and a sealed Holdout file; feature-contract entries,
leakage provenance, the evidence package 12 and two reports, one per block (FR-2, §O).

**Out of scope:** `POS_CASH_balance`, `credit_card_balance` (STEP 2.6); assembly and the final contract (STEP 2.7);
eligibility and the leakage threshold (STEP 2.8, DEC-054); any model step; README; the historical PHASE 2 plan.

**Not decided here, kept as recorded:**

- 365243, `SELLERPLACE_AREA = -1`, zeros, `XNA` and `XAP`: no meaning assigned.
- The `DAYS_` sign convention (U1), the as-of reference, and D4 stay unresolved.
- Repeated key triples (CF-H-3.r1) are not deduplicated (M4).
- The final feature list is not decided here.

## B. Source and grain map `[OBSERVED]`

| Item | `previous_application` | `installments_payments` |
|---|---|---|
| Staged input | `data/interim/previous_application.parquet`, 1,670,214 rows × 37 | `data/interim/installments_payments.parquet`, 13,605,401 rows × 8 |
| Grain | ENTITY: one row per `SK_ID_PREV` (unique) | EVENT / TRANSACTION-RECORD: unique only on all 8 columns; triple (`SK_ID_PREV`, `NUM_INSTALMENT_VERSION`, `NUM_INSTALMENT_NUMBER`) not unique: 1,294,388 rows lie in repeated triples; 653,483 are beyond the first occurrence (ODR-B4); meaning `[CHƯA XÁC ĐỊNH]` |
| Customer key | own `SK_ID_CURR`, no null | own `SK_ID_CURR`, no null |
| Link between tables | — | `SK_ID_PREV` N:1; K6a 38,847 installment `SK_ID_PREV` absent from `previous_application`; K7a 711,309 previous `SK_ID_PREV` without records; K9: 0 mismatching `SK_ID_CURR` on 958,905 matched pairs |
| Keys outside `application_train` | 47,800 distinct `SK_ID_CURR` | 47,944 distinct `SK_ID_CURR` |
| Coverage reference | `P_K8` = 291,057 | `I_K8` = 291,643 |

**Aggregation grain.**

- PREV: rows → customer.
- INST: rows → `SK_ID_PREV` → customer, as two-stage aggregation (M8).
- INST is routed on its own `SK_ID_CURR` (M3), never through `previous_application`. Its rows whose `SK_ID_PREV`
  is absent from `previous_application` stay in INST. A customer may have INST rows without PREV rows, or the
  reverse.

## C. Routing and security boundary

- **Routing function.** Both blocks use `splits.route_rows` unchanged, with `key = SK_ID_CURR` and the block's
  `build` passed in. Aggregation logic stays in `src/features/`, never in `splits.py`.
- **Changes to `splits.py`.** Only two registry entries in `SEALED_BLOCKS`, `"previous"` and `"installments"`, plus
  their marker in `SEALED_MARKERS`. `route_rows`, `route_block`, the gated names and the scan owners are unchanged
  (P4).
- **Hard invariant (M8).** Within `installments_payments`, every `SK_ID_PREV` maps to exactly one `SK_ID_CURR`.
  - It is checked on the full staged table before any routing, and recorded as PASS/FAIL.
  - A violation stops the build before any write.
  - The INST build asserts it again on the rows it receives.
- **Unique key in PREV.** `SK_ID_PREV` is unique in `previous_application`; this is checked the same way.
- **Seal transaction.** Reused from STEP 2.4 unchanged:
  1. compare-only routing;
  2. Development reference oracle, chunk-size and row-order invariance, partition checks, contract, provenance,
     scans, governance and Development-file conflicts;
  3. only if all pass, each Holdout block is placed, or an existing seal is confirmed byte for byte and never
     replaced;
  4. then the Development files, evidence and report are written.
- **Compare-only.** It returns only the Development block and the metadata record. It does not unlock and does not
  touch the unlock log.

## D. Orphans and coverage

- **Routing orphans.** These are rows whose `SK_ID_CURR` is outside the membership; neither table has null keys.
  They are excluded and counted as rows and distinct keys. Their origin is not inferred.
- **Coverage.** Members with at least one row must equal `P_K8` and `I_K8`. The result is recorded as PASS/FAIL
  only (B10).
- **Unmatched installment loans.** Installment `SK_ID_PREV` values absent from `previous_application` are not
  routing orphans. They are not counted in evidence 12; K6a is REUSED by reference only.

## E. Candidate feature matrix

**CANDIDATE ≠ FINAL PREDICTOR.** Every feature built in STEP 2.5 has the status **CANDIDATE**. It is not a final
predictor, a selected feature or a final model feature. No final feature count is fixed in STEP 2.5, and no model
selection is done here. Approval to *build* a candidate (R2, 2026-10-03) is not approval of a predictor.

**Families.**

| Family | Definition | Transform |
|---|---|---|
| `rows`, `presence` | rows per customer; presence flag 0/1 | `aggregate.count`, `aggregate.presence` |
| `code_count` | rows per recorded code from the STEP 1.4 vocabulary; a non-null code outside it counts as `UNLISTED`; a null code is MISSING and counted nowhere | `aggregate.count_by_category` |
| `value` | mean, min or max (and sum where approved) of recorded values, as listed per column | `aggregate.sum`/`mean`/`min`/`max` |
| `two_stage` | INST aggregation architecture (FR-8): transaction records → one statistic per `SK_ID_PREV` (loan) → the same statistic across the customer's loans. Only the statistics listed per column are built | `aggregate.two_stage` |

**Build status** of each row: **CANDIDATE — built** (Owner-approved for candidate build only), **NOT BUILT**
(outside the current candidate-build approval; this says nothing about leakage, quality or usefulness, and is not
the rejection of a final predictor), or **Excluded** (M1, M2).

**Categorical columns.** Code counts are built only for the Owner-approved categorical candidate columns according
to the reviewed matrix below (FR-7); not every categorical column is built. NULL → MISSING; a non-null code outside
the vocabulary → UNLISTED; no merge, drop or encoding.

**PREV — `previous_application`.** Code counts use `docs/evidence/03-khao-sat-previous/evidence.json`
`bang.previous_application.E.<col>.tan_so_day_du`.

| Column | Evidence `[OBSERVED]` | Candidate | Build status |
|---|---|---|---|
| (rows) | — | `rows`, `presence` | CANDIDATE — built |
| `NAME_CONTRACT_TYPE` | 4 codes incl. `XNA` | code_count | CANDIDATE — built |
| `NAME_CONTRACT_STATUS` | 4 codes; CS-17.C1 | code_count | CANDIDATE — built |
| `CODE_REJECT_REASON` | 9 codes incl. `XAP`, `XNA`; CS-17.C2 | code_count | CANDIDATE — built |
| `FLAG_LAST_APPL_PER_CONTRACT` | 2 codes | code_count | CANDIDATE — built |
| `NAME_PAYMENT_TYPE` | 4 codes incl. `XNA` | code_count | CANDIDATE — built |
| `NAME_CLIENT_TYPE` | 4 codes incl. `XNA` | code_count | CANDIDATE — built |
| `NAME_PORTFOLIO` | 5 codes incl. `XNA` | code_count | CANDIDATE — built |
| `NAME_PRODUCT_TYPE` | 3 codes incl. `XNA` | code_count | CANDIDATE — built |
| `CHANNEL_TYPE` | 8 codes | code_count | CANDIDATE — built |
| `NAME_YIELD_GROUP` | 5 codes incl. `XNA` | code_count | CANDIDATE — built |
| `NAME_TYPE_SUITE` | 7 codes; 49.1 % null (MISSING) | code_count | CANDIDATE — built |
| `NAME_CASH_LOAN_PURPOSE` | 25 codes; `XAP` 55.2 %, `XNA` 40.6 % | code_count | CANDIDATE — built |
| `NAME_GOODS_CATEGORY` | 28 codes; `XNA` 56.9 % | code_count | CANDIDATE — built |
| `NAME_SELLER_INDUSTRY` | 11 codes; `XNA` 51.2 % | code_count | CANDIDATE — built |
| `PRODUCT_COMBINATION` | 17 codes; 346 null | code_count | CANDIDATE — built |
| `WEEKDAY_APPR_PROCESS_START` | 7 codes; process timing | — | **NOT BUILT** (FR-1): outside the current candidate-build approval |
| `AMT_ANNUITY` | 22.3 % null; 1,637 zeros | value sum/mean/min/max, raw | CANDIDATE — built |
| `AMT_GOODS_PRICE` | 23.1 % null | value sum/mean/min/max, raw | CANDIDATE — built |
| `AMT_APPLICATION` | 0 in 23.5 % (G1 candidate) | value sum/mean/min/max, raw; zeros kept, meaning unresolved | CANDIDATE — built |
| `AMT_CREDIT` | 0 in 20.2 % (G1 candidate); 1 null | value sum/mean/min/max, raw; zeros kept, meaning unresolved | CANDIDATE — built |
| `AMT_DOWN_PAYMENT` | 53.6 % null; 2 negative (G2) | value sum/mean/min/max, raw; negatives kept, meaning unresolved | CANDIDATE — built |
| `CNT_PAYMENT` | 22.3 % null; 0 in 11.2 % | value min/max/mean | CANDIDATE — built |
| `RATE_DOWN_PAYMENT` | 53.6 % null | value min/max/mean | CANDIDATE — built |
| `DAYS_DECISION` | all negative; no 365243; CS-09.C1, CS-11.C1; ZERO_NOT_DEFINED | value min/max/mean, raw sign | CANDIDATE — built |
| `HOUR_APPR_PROCESS_START` | 0–23; process timing | — | NOT BUILT |
| `RATE_INTEREST_PRIMARY`, `RATE_INTEREST_PRIVILEGED` | 99.64 % null | — | NOT BUILT |
| `NFLAG_LAST_APPL_IN_DAY`, `NFLAG_INSURED_ON_APPROVAL` | 0/1 flags | — | NOT BUILT |
| `DAYS_FIRST_DRAWING`, `DAYS_FIRST_DUE`, `DAYS_LAST_DUE_1ST_VERSION`, `DAYS_LAST_DUE`, `DAYS_TERMINATION` | contain 365243 | none | **Excluded** `[OWNER-DECIDED M1]` |
| `SELLERPLACE_AREA` | −1 in 45.7 % | none | **Excluded** `[OWNER-DECIDED M2]` |
| `SK_ID_PREV`, `SK_ID_CURR` | keys | grain and routing only | — |

Code counts keep every code of the vocabulary: no code is merged or dropped to reduce the feature count. If the
number of candidates or the memory use becomes a risk, the cook stops and reports to the Owner (OD-4).

**INST — `installments_payments`.**

| Column | Evidence `[OBSERVED]` | Candidate | Build status |
|---|---|---|---|
| (rows) | — | `INST_ROW_COUNT`, `INST_PRESENT` | CANDIDATE — built |
| `SK_ID_PREV` | grain key | `INST_LOAN_COUNT`: distinct `SK_ID_PREV` per customer. `INST_LOAN_ROW_COUNT_MIN`, `_MAX`, `_MEAN`: the **source-row count per loan** (repeated-triple rows kept, IR-2), then min, max and mean across the customer's loans. Not a count of payments, transactions, instalments or successful payments | CANDIDATE — built (ODR-B3) |
| `AMT_INSTALMENT` | 290 zeros | two_stage: loan-level mean/min/max over the kept records → customer-level mean/min/max across loans: `INST_AMT_INSTALMENT_LOAN_MEAN_MEAN`, `_LOAN_MIN_MIN`, `_LOAN_MAX_MAX` | CANDIDATE — built. **Sum NOT BUILT** (R3, FR-6, IR-4) |
| `AMT_PAYMENT` | 2,905 null; 1,440 zeros; 78 loans without a recorded value (ODR-B1) | two_stage: loan-level mean/min/max over the kept records → customer-level mean/min/max across loans: `INST_AMT_PAYMENT_LOAN_MEAN_MEAN`, `_LOAN_MIN_MIN`, `_LOAN_MAX_MAX` | CANDIDATE — built. **Sum NOT BUILT** (R3, FR-6, IR-4) |
| `DAYS_INSTALMENT` | all negative; CS-12.C1 | two_stage: loan-level mean/min/max → customer-level mean/min/max across loans, raw sign: `INST_DAYS_INSTALMENT_LOAN_MEAN_MEAN`, `_LOAN_MIN_MIN`, `_LOAN_MAX_MAX` | CANDIDATE — built; no temporal interpretation (IR-11) |
| `DAYS_ENTRY_PAYMENT` | 2,905 null (the same rows as `AMT_PAYMENT`); reaches −4,921 (D4); CS-12.C2 | two_stage: loan-level mean/min/max → customer-level mean/min/max across loans, raw sign: `INST_DAYS_ENTRY_PAYMENT_LOAN_MEAN_MEAN`, `_LOAN_MIN_MIN`, `_LOAN_MAX_MAX` | CANDIDATE — built; D4 unresolved; no temporal interpretation (IR-11) |
| `NUM_INSTALMENT_NUMBER` | ordinal; int64; 1 to 277 | two_stage **MAX only**: loan-level max → customer-level max across loans: `INST_NUM_INSTALMENT_NUMBER_LOAN_MAX_MAX`; a candidate structural/sequence aggregate | CANDIDATE — built (FR-3, IR-7). No sum, mean, min, ratio or bucket |
| `NUM_INSTALMENT_VERSION` | ordinal; stored as double; 0 = credit card per its description | two_stage **MAX only**: loan-level max → customer-level max across loans: `INST_NUM_INSTALMENT_VERSION_LOAN_MAX_MAX`; a candidate structural/sequence aggregate | CANDIDATE — built (FR-3, IR-8). No sum, mean, min, ratio or bucket |
| `SK_ID_CURR` | routing key | — | — |

**Pha B matrix (ODR-B3, 2026-10-04):** 20 CANDIDATE features and the key, 21 columns. No categorical column of
`installments_payments` is built; `WEEKDAY_APPR_PROCESS_START` stays NOT BUILT (FR-1).

**Never in STEP 2.5:**

- Differences or ratios between columns (M5), including a payment-to-instalment ratio or a late ratio.
- Recency, last-event or time-window features; decision dates, ages or temporal ordering inferred from `DAYS_`.
- Late or underpayment metrics.
- Median, std or quantile.
- Code grouping, bucketing, target encoding or frequency encoding.
- Deduplication.
- `AMT_INSTALMENT` or `AMT_PAYMENT` sums (R3, FR-6), even though the pipeline could compute them.
- Any statistic not listed in the matrix (FR-8), including a sum, mean or minimum of `NUM_INSTALMENT_*`.
- Any use of `TARGET`.

## F. PREV aggregation plan

1. Read the staged table and check the column types against the staging evidence.
2. Assert that `SK_ID_PREV` is unique.
3. Sort by `[SK_ID_CURR, SK_ID_PREV]` with a stable sort, so floating-point sums do not depend on input order.
4. Chunk by customer ID, using a sorted search on customer IDs as in STEP 2.4.
5. Compute each approved family per chunk.
6. Align the output to exactly the partition's IDs, so customers without rows are present.
7. Read only the columns with a built candidate (§E); excluded and not-built columns are not read into the build.

## G. INST two-stage aggregation plan

1. Read the staged table. Route on the table's own `SK_ID_CURR` (R1, M3); never through `previous_application`.
2. Check the M8 invariant on the full table and stop on violation. No row is dropped to make it pass.
3. Sort by `[SK_ID_CURR, SK_ID_PREV, NUM_INSTALMENT_VERSION, NUM_INSTALMENT_NUMBER, DAYS_INSTALMENT,
   DAYS_ENTRY_PAYMENT, AMT_INSTALMENT, AMT_PAYMENT]` with a stable sort. The full-row order makes the floating-point
   results independent of input order even with repeated triples.
4. Aggregate in two stages (FR-8): transaction records → one statistic per `SK_ID_PREV` (loan) → the same
   statistic across the customer's loans. No two-stage candidate is computed directly at customer level (OD-9,
   IR-3); only `INST_ROW_COUNT` and `INST_PRESENT` count rows per customer directly. Only the statistics of §E are
   built.
   - **Mean (FR-4):** the mean of each loan's records, then the mean of those loan-level means for the customer;
     every loan weighs the same. A record-weighted customer mean is not used.
   - **Min and max (FR-5):** the loan-level min or max, then the min or max across the customer's loans.
   - **`NUM_INSTALMENT_NUMBER`, `NUM_INSTALMENT_VERSION` (FR-3):** the loan-level max, then the max across loans.
   - **Loan row counts (ODR-B3):** the source-row count of each loan, then the min, max and mean across loans.
5. **Two-stage correctness invariant (IR-3, Owner 2026-10-04).** Every two-stage INST aggregate goes transaction →
   loan-level intermediate aggregate → customer-level aggregate; no two-stage feature is aggregated directly from
   transactions to the customer, even where the result would coincide (min and max). Correctness rests on the M8
   invariant (each `SK_ID_PREV` maps to exactly one `SK_ID_CURR`) and on the requirement that no partition or chunk
   boundary changes a loan-level aggregate. Chunking by customer ID is an implementation choice, not the correctness
   guarantee; the partition, chunk-size and row-order gates check the requirement.
6. Keep records with null `AMT_PAYMENT` and `DAYS_ENTRY_PAYMENT` in row counts. They do not contribute to value
   statistics. Rows are not deduplicated (M4, IR-2). A loan with no non-missing value for a column has a missing
   loan-level aggregate for that column, and that loan does not contribute to the customer-level aggregate (ODR-B1,
   §H).
7. **Required wording in the evidence and report (OD-8, FR-3, FR-4).** The `AMT_INSTALMENT` and `AMT_PAYMENT` statistics:
   - are computed on the transaction records as kept;
   - repeated triples are not deduplicated, and their meaning is unresolved;
   - they are candidate descriptive aggregates;
   - each mean is described as the **customer-level mean of loan-level transaction means**;
   - they are not named or described as a business quantity such as "average instalment" or "average payment".
   - `NUM_INSTALMENT_NUMBER` and `NUM_INSTALMENT_VERSION` maxima are described as **candidate structural/sequence
     aggregates**. The maximum instalment number is not called the number of instalments contracted or paid, and
     the version is not called a number of loan revisions or given any other business meaning.
   - `INST_LOAN_ROW_COUNT_*` are described as the **source-row count per loan**; they are not called a number of
     payments, transactions, instalments or successful payments (ODR-B3).
   - The repeated triples are described as "1,294,388 rows lie in repeated triples; 653,483 are beyond the first
     occurrence" (ODR-B4).

## H. Missing and no-source semantics (M9) `[OWNER-DECIDED]`

- `rows`, `presence`, `code_count` and the distinct-loan count are 0 for a customer without source rows, with
  `missing_semantics = NOT_APPLICABLE`. They are never missing.
- Every value and two-stage statistic is missing exactly when the customer has **no non-missing value to aggregate
  at the aggregation grain**: no rows at all, or rows whose values are all missing. Its `missing_semantics` is
  `NO_SOURCE_ROWS`, with this definition.
- A sum uses `min_count = 1`.
- **Two-stage aggregates (ODR-B1, 2026-10-04).** The rule applies at each grain. A loan without a non-missing value
  for a column has a missing loan-level aggregate; that loan does not contribute to the customer-level aggregate,
  and a missing loan never makes the customer value missing on its own. The customer value is missing only when no
  loan-level non-missing value remains. Example: loans A → missing, B → 100, C → 200 give a customer mean of loan
  means of 150. This applies to `AMT_PAYMENT`, `DAYS_ENTRY_PAYMENT` and every numeric two-stage aggregate. The
  category stays `NO_SOURCE_ROWS`.
- No new missing-semantics value is added.
- Owner confirmation, 2026-10-03: M9 stands and is not reopened; `feature_contract.py` is not changed. The evidence
  and the report describe the two situations in words: no source rows, and source rows whose values to aggregate
  are all missing. Both carry the one category `NO_SOURCE_ROWS`. No Development count of either situation is
  recorded (§K).

## I. Feature contract (14 fields, unchanged)

| Field | PREV | INST |
|---|---|---|
| `kind` / `categories` | `predictor` / `null` (key `SK_ID_CURR`: `key`) | same |
| `source_tables` | `["previous_application.csv"]` | `["installments_payments.csv"]` |
| `source_columns` | substantive columns only; empty for rows and presence | same; empty for rows, presence and per-loan row counts |
| `transform_ref` | existing derived vocabulary only | same; `aggregate.two_stage` for per-loan statistics |
| `grain_path` | `[SK_ID_PREV, SK_ID_CURR]` | `[SK_ID_PREV, SK_ID_CURR]`; the source row has no unique key (B) |
| `ablation_groups` | `["A","B","C","D"]` (DEC-027: both tables are in configuration A) | same |
| `is_raw_input` / `derived_from` | `false` / source columns or row descriptor | same |

- INST `derived_from` names the loan-level intermediate, for example `installments_payments.csv:AMT_INSTALMENT mean
  per SK_ID_PREV`. `missing_semantics`: `NOT_APPLICABLE` for `INST_ROW_COUNT`, `INST_PRESENT` and `INST_LOAN_COUNT`;
  `NO_SOURCE_ROWS` for every other INST feature, including the loan row-count min, max and mean (§H).
- `feature_contract.py` is not modified. A candidate that needs a new transform is not proposed (P4).
- `kind = predictor` is the role of a column in the block schema of the 14-field contract, which has no other
  value for a feature. It does not mean that the feature is a final predictor: every STEP 2.5 feature is a
  CANDIDATE (§E). The evidence and the report state this for each block.
- Feature names are `PREV_…` and `INST_…`. The expected column list is built in each script from the build status
  in §E and the vocabulary, independently of the feature module.

## J. Leakage provenance (DEC-058)

- **Inheritance.** Each feature inherits, verbatim, the STEP 1.7 assessments of its substantive source columns.
  Columns without a constituent give `NO_STATUS`.
  - `DAYS_DECISION` features inherit CS-09.C1 and CS-11.C1 (4 assessments).
  - `NAME_CONTRACT_STATUS` counts inherit CS-17.C1; `CODE_REJECT_REASON` counts inherit CS-17.C2.
  - `DAYS_INSTALMENT` and `DAYS_ENTRY_PAYMENT` features inherit CS-12.C1 and CS-12.C2.
- **Structural provenance.**
  - PREV: `previous_application.csv:SK_ID_PREV`, entity identification, CS-16.C3.
  - INST: `installments_payments.csv:SK_ID_PREV`, grouping, with no assessment.
- **Coverage.** All 24 assessments must appear exactly once, at feature level or at block level. Assessments of a
  column without a built candidate must still appear somewhere, or coverage fails.
  `[OWNER-DECIDED AC]`: the assessments of the M1 columns (CS-10.C1, CS-11.C2–C5), and of any assessed column
  without a built candidate, are recorded verbatim at block level with the role "excluded from aggregation". They
  reuse the structural-provenance record. No exemption from coverage. 24/24 does not mean that every assessed
  column becomes a feature.
- **Audit records.** 0 expected (P3). The gate checks the exact number, not "at least one".
- **Eligibility.** CS-09 (a previous application may be the current one) and every other `NOT_ASSESSABLE` item go
  to STEP 2.8.

## K. Holdout statistics boundary (§I of STEP 2.4, unchanged)

- **The evidence and report never hold** any Holdout statistic, or any Development count with a full-table
  counterpart in PHASE 1.
- **They may hold:**
  - PASS/FAIL results;
  - hashes, paths and schemas;
  - the Development membership size;
  - orphan counts outside the membership.
- **Note for PHASE 3**, not a decision: the whole-table row counts and the outside-membership row counts of both
  tables become public. A Development row count of either table would expose the Holdout count by subtraction.

## L. Hard gates

Each Pha runs the gates for its own block: Pha A for PREV (`P_K8`, unique `SK_ID_PREV`, the PREV share of the
provenance), Pha B for INST (`I_K8`, M8, the INST share). The 24/24 coverage spans both blocks: Pha A checks the
20 PREV assessments, Pha B the 4 INST assessments.

| Gate | Check |
|---|---|
| G1–G2 | raw integrity before and after; raw SHA-256 unchanged |
| G3 | pinned evidence intact (02–11, including evidence 11 and the PHASE 1 baseline manifest) |
| G4 | staged sources equal the staging evidence; staging, seal, application and bureau evidence PASS |
| G5 | membership, seal hashes, unlock log verified; `unlock_count` 0 |
| G6 | schema equals the independently built column lists |
| G7 | partition invariance: conservation, disjointness and membership, canonical value equivalence |
| G8 | independent pandas reference oracle on Development rows. INST: the oracle builds its own loan-level intermediate, and also checks that each min of loan minima equals the transaction minimum, each max of loan maxima equals the transaction maximum, and each mean of loan means lies within the range of its loan means (ODR-B5) |
| G9 | coverage against `P_K8`, `I_K8` (PASS/FAIL only) |
| G10 | `SK_ID_PREV` unique in PREV; M8 invariant in INST |
| G11 | no-source rule (H) |
| G12 | chunk-size and row-order invariance |
| G13 | label independence |
| G14 | routing exposes only Development data and allowed metadata; compare-only wrote nothing |
| G15 | feature contract valid; earlier contracts (STEP 2.3, 2.4, and in Pha B the PREV block) still valid |
| G16 | leakage provenance: inheritance, structural and excluded-column provenance, coverage 24/24, audit records = 0 |
| G17 | no-fit scan, including the shared aggregation module |
| G18 | access scan clean |
| G19 | sealed blocks equal the recorded bytes; existing seals never replaced; Development files equal the rebuild |
| G20 | determinism M/A/E (`PYTHONHASHSEED` 0 and 1) |
| G21 | report equals the rendering of the evidence |
| G22 | `pytest`, hygiene included |
| G23 | writes only in the allowed paths |
| G24 | excluded columns (M1, M2) not read by the builds; 365243 and −1 untouched. INST has no excluded column: all 8 staged columns are read and none is reinterpreted |
| G25 | governance counts DEC 59 · DEC-049+ 11 · `[CHƯA CHỐT]` 8 |

**Not a gate (ODR-B5, 2026-10-04).** A real-data comparison of the two-stage mean with a record-weighted mean is
not a gate and is not part of G8. It may run as a descriptive check; it blocks neither the build nor the closure
and changes no contract semantics. Two-stage correctness is shown by the independent oracle, a synthetic
discriminating test, and the min-of-min, max-of-max and mean-of-means range invariants.

## M. Regression baseline

- **Historical validators:** STEP 2.4 (new, M11), 2.3, 2.2, 2.1 and 1.8. The H1/H2 rules are unchanged: execution
  integrity first, then cause-based classification with reason codes; gate ID alone is never a cause.

| Validator | Expected failures and cause |
|---|---|
| STEP 2.4 `aggregate_bureau.py` | G21 only: STEP 2.5 files and the new sealed and Development blocks (later-STEP scope). G23 passes at 59 · 11 · 8; it is classified as drift only if a later DEC changes the counts. Its determinism G20 must PASS. Any other STEP 2.4 failure is an implementation regression (P4) |
| STEP 2.3 / 2.2 / 2.1 / 1.8 | as at the STEP 2.4 closure: governance drift (with determinism drift for 2.2 and 2.3), later-STEP scope, previously accepted with the full manifest |

- **Pha 1 result, Owner-accepted 2026-10-03.** After the shared modules were introduced, STEP 2.4 was rebuilt and
  checked against a baseline taken just before the change, on the same working tree.
  - Evidence 11, report 11 and the manifest were byte-identical; the seals, the Development files, the raw data and
    the artifacts were unchanged; determinism was 6/6; `pytest` passed 254/254.
  - STEP 2.4 validate reported **21/22 technical gates PASS**. G21 FAILED both before and after the change, because
    the uncommitted STEP 2.5 files are outside its allowed paths. It is classified `LATER_STEP_SCOPE` under the
    later-STEP scope class of the STEP 2.4 contract §R. The validator still reports FAIL; it is not changed, and
    no STEP 2.4 evidence is changed.
  - The regression items, classes and reason codes were identical before and after the change.
  - Historical compatibility: PASS. No DEC was needed: the existing class governs the case.
- **Pha B baseline.** When Pha B runs, the committed PREV validator from Pha A is added to the historical
  validators. Its write-scope gate failing only on INST files is later-STEP scope; any other PREV failure is an
  implementation regression.
  - Its rows in `src/pipeline/regression.py` (ODR-B2, 2026-10-04), in the existing structure:
    `"STEP 2.5 PREV": ("G25", (59, 11, 8), docs/evidence/12-previous-installments-aggregation/previous/evidence.json)`
    in `GOVERNANCE_GATES` and `"STEP 2.5 PREV": "G23"` in `SCOPE_GATES`. No refactor, no change to the
    classification logic, the tally semantics or the baseline of another step.
  - The PREV determinism G20 must PASS, as the STEP 2.4 one does.
  - After Pha B: the PREV regression still runs; PREV G23 is classified later-STEP scope once the INST outputs
    exist; the historical STEP 2.4, 2.3, 2.2 and 2.1 behaviour is shown unchanged.
  - Expected Pha B tallies: implementation regression 0; governance drift 6; later-STEP scope 5 (PREV G23 added);
    previously accepted 5; STEP 2.4 and PREV determinism PASS; exit 0, empty stderr.
- **Expected tallies (Pha A):**
  - implementation regression 0;
  - governance drift 6;
  - later-STEP scope 4 (2.4 G21 added);
  - previously accepted 5;
  - STEP 2.4 determinism PASS;
  - exit 0, empty stderr.

## N. Stop conditions

Any of the following stops the build or the cook:

- The M8 invariant fails, or PREV `SK_ID_PREV` is not unique.
- A coverage mismatch.
- A partition, chunk-size or row-order failure; an oracle mismatch.
- Holdout data, IDs or statistics leave the routing function; an existing seal would be replaced; the unlock log
  changes.
- Provenance coverage is incomplete, or the number of audit records is not 0.
- An excluded column is read, or a value is changed.
- An M, A or E mismatch; any implementation regression.
- A change to a STEP 2.4 artifact or output.
- A file outside the allowed paths changes, or the working tree is changed by another session.
- A review finding of Critical, High or Medium severity.
- A large candidate count or a memory risk (OD-4); no code is cut to avoid it.
- A candidate outside the build status of §E, or an `AMT_INSTALMENT`/`AMT_PAYMENT` sum (R3).
- **A new Owner-level question**: stop and ask.

## O. Write scope

| Kind | Paths |
|---|---|
| Done in Pha 1 (`e3e6b08`) | `src/features/aggregation.py`, `src/pipeline/regression.py`; `src/features/bureau.py`, `scripts/aggregate_bureau.py`, `tests/test_regression.py` |
| New, Pha A (PREV) | `src/features/previous.py`, `scripts/aggregate_previous.py`, `tests/test_previous.py`, PREV evidence and report (naming below) |
| New, Pha B (INST) | `src/features/installments.py`, `scripts/aggregate_installments.py`, `tests/test_installments.py`, INST evidence and report (naming below) |
| Modified | `src/pipeline/splits.py` (one registry entry and marker per block), `src/pipeline/regression.py` (Pha A, Owner-approved 2026-10-03: only the STEP 2.4 rows of `GOVERNANCE_GATES` and `SCOPE_GATES`, so that the PREV regression can rerun the STEP 2.4 validator; and Pha B, ODR-B2 2026-10-04: only the `STEP 2.5 PREV` rows of the same two tables; no other change), `plans/260925-roadmap-phase-0-10/nhat-ky-thuc-thi.md` (append only), this contract and the plan |
| Evidence package (FR-2) | One package, evidence 12: `docs/evidence/12-previous-installments-aggregation/`, with `previous/evidence.json` (Pha A), `installments/evidence.json` (Pha B) and a package `evidence.json` that lists both block evidences with their paths, SHA-256 and verdicts (written in Pha B). Reports: `docs/12-previous-aggregation.md` (Pha A) and `docs/12-installments-aggregation.md` (Pha B). No second number 12 and no new numbering; STEP 2.6 continues the existing numbering |
| Data (gitignored) | `data/processed/blocks/previous.parquet`, `data/processed/blocks/installments.parquet`, `data/sealed/holdout_previous.parquet`, `data/sealed/holdout_installments.parquet` |
| Pha C closure artifact | `plans/reports/code-review-261004-2124-step-2-5-independent-review-report.md`. Pha C (ODC-C2): the AI independent-context review report is an Owner-authorized closure artifact and is committed with the STEP 2.5 closure |
| Forbidden | `data/raw/`, existing `data/sealed/` files, `holdout_ids`, `splits.json`, `unlock_log`, evidence and reports 01–11, the PHASE 1 baseline manifest, `docs/quyet-dinh-da-chot.md`, `docs/00-pham-vi-du-an.md`, `plan.md`, `execution-plan-phase-2.md`, README, contracts and plans of STEP 2.1–2.4, `src/contracts/feature_contract.py`, `src/contracts/leakage_audit.py` (unless the Owner approves a change), the two PHASE 4 documents, the two review reports, tag `phase1-closed` |

## P. Architecture

- **Module split (OD-12, 2026-10-03).** PREV and INST have separate modules, scripts and tests:
  `src/features/previous.py` with `scripts/aggregate_previous.py` and `tests/test_previous.py`;
  `src/features/installments.py` with `scripts/aggregate_installments.py` and `tests/test_installments.py`. They
  differ in grain and routing, and INST has the two-stage aggregation; separate modules keep each auditable and
  isolate regressions. This is implementation architecture; no DEC.

### Shared modules (M10, done in Pha 1)

- **`src/features/aggregation.py`.** The generic, customer-chunked helpers now private to `bureau.py` move here as
  public functions: chunking, customer slice, summary with `min_count = 1`, and code count with NULL→MISSING.
  `bureau.py` imports them. STEP 2.5 and 2.6 reuse them.
- **`src/pipeline/regression.py`.** The STEP 2.4 regression machinery moves here, parameterised by a per-step
  baseline table instead of module constants:
  - validator parsing;
  - cause classification;
  - the determinism-drift rule;
  - the manifest and handoff checks;
  - reason codes.

  `aggregate_bureau.py` keeps its own tables and calls the module. `aggregate_previous.py` adds STEP 2.4 to its
  baseline.
- **Acceptance for the refactor**, before any STEP 2.5 feature code:
  - evidence 11 and report 11 byte-identical after a rebuild;
  - STEP 2.4 validate 22/22;
  - STEP 2.4 determinism 6/6;
  - STEP 2.4 regression output identical;
  - `pytest` green;
  - seals untouched.

  If any of these fails, the refactor is reverted, and STEP 2.5 uses the modules without changing STEP 2.4.
- **Historical-compatibility hard gate (AC).** The refactor is done and verified on its own, before any PREV or
  INST code is written: STEP 2.4 is rebuilt and validated with the new code, and evidence 11, report 11,
  validate 22/22, determinism 6/6 and the historical regression classification must all hold. A change of
  historical behaviour beyond the governance and later-step classifications the Owner allowed stops the STEP:
  the refactor is reverted and STEP 2.5 implementation does not continue.

## Q. Dependencies

- STEP 2.4 (closed) supplies `route_rows`, the seal transaction, the derived vocabulary, DEC-058 handling, the
  regression rules and the manifest.
- STEP 2.6 will reuse the shared modules, and will meet M-3/M-4 (POS and card `SK_ID_PREV` absent from
  `previous_application`); M3 sets the precedent of routing on the table's own `SK_ID_CURR`.
- STEP 2.7 assembles APP, BUR, BB, PREV and INST on `SK_ID_CURR`.

## R. Owner decision points

| Point | Status |
|---|---|
| M1–M12 | `[OWNER-DECIDED]` 2026-10-03 |
| E. Candidate matrix | `[OWNER-DECIDED AC]` 2026-10-03: a planning baseline. `[PROPOSED]` is not an approved final feature; no feature outside the matrix; no meaning inferred for zeros, negatives or sentinels; no generic min/max/mean over every numeric column; no feature count fixed before the evidence and the contract allow it. Rows marked "Owner review" or "Not recommended by default" are not built until the Owner decides them |
| J. Block-level record of assessments of excluded columns | `[OWNER-DECIDED AC]` 2026-10-03: every STEP 1.7 assessment is accounted for; an excluded column's assessments are recorded at block level with the role "excluded from aggregation"; no exemption from coverage; 24/24 is a hard gate. It does not mean that every assessed column becomes a predictor |
| P. Shared modules | `[OWNER-DECIDED AC]` 2026-10-03, with the historical-compatibility hard gate below |
| Pha 1 result | `[OWNER-DECIDED]` 2026-10-03: historical compatibility PASS; STEP 2.4 validate 21/22 with G21 `LATER_STEP_SCOPE`; no validator or evidence change; no DEC |
| M9 wording | `[OWNER-DECIDED]` 2026-10-03: one category `NO_SOURCE_ROWS` for both situations; described in words in the evidence and report (§H) |
| Authorization to cook | Granted 2026-10-03 (AC); paused for the review of this revision; **Pha A (PREV) only** authorized 2026-10-03 and committed in `c82ccf4`. Pha B: decisions recorded 2026-10-04 (IR, ODR-B); cook authorized by the Owner 2026-10-04; cooked, reviewed, review findings decided (Pha B review findings below), committed after Owner approval; not pushed. Pha C waits for a separate Owner approval |
| R1 INST routing | `[OWNER-DECIDED]` 2026-10-03: M3 confirmed; route on the table's own `SK_ID_CURR`, never through `previous_application`; M8 invariant, STOP on violation, no row dropped. No DEC (it applies M3) |
| R2 Candidate build | `[OWNER-DECIDED]` 2026-10-03: build the candidates of §E; every feature is a CANDIDATE, never a final predictor, selected feature or final model feature; no final count; no model selection |
| OD-3 PREV families | `[OWNER-DECIDED]` 2026-10-03: count, presence, code counts for the Owner-approved categorical candidate columns according to the reviewed matrix (§E), monetary sum/mean/min/max on raw values, `CNT_PAYMENT`, `RATE_DOWN_PAYMENT`, `DAYS_DECISION` min/max/mean (raw sign) |
| OD-4 Categorical | `[OWNER-DECIDED]` 2026-10-03: NULL → MISSING, non-null outside the vocabulary → UNLISTED; no merge, no dropped rare code, no new vocabulary, no target or frequency encoding; a large count or memory risk stops the cook |
| OD-5 Monetary | `[OWNER-DECIDED]` 2026-10-03: raw values; no imputation, clipping, absolute value, winsorising, zero replacement or removal of negatives; zeros of `AMT_APPLICATION`/`AMT_CREDIT` and negatives of `AMT_DOWN_PAYMENT` kept, meaning unresolved |
| R3 Installment sums | `[OWNER-DECIDED]` 2026-10-03: `AMT_INSTALMENT_SUM` and `AMT_PAYMENT_SUM` are **not approved** in STEP 2.5 (repeated triples, unresolved meaning, M4); mean, min and max are candidates with the wording of §G (OD-8) |
| OD-9 Two-stage | `[OWNER-DECIDED]` 2026-10-03: transaction → loan → customer; no direct customer aggregate that loses the loan level |
| OD-10 M9 | `[OWNER-DECIDED]` 2026-10-03: M9 unchanged (§H) |
| OD-11 Temporal | `[OWNER-DECIDED]` 2026-10-03: 365243, `DAYS_` sign and as-of, D4, EVENT_UNRESOLVED, SCHEDULED_NO_AS_OF, REALIZED_ONE_SIDE, ZERO_NOT_DEFINED and CS-10 stay unresolved; no recency, decision date, age, last event or ordering inferred |
| OD-12 Module split | `[OWNER-DECIDED]` 2026-10-03 (§P); no DEC |
| R4 Pha order | `[OWNER-DECIDED]` 2026-10-03: Pha A (PREV) → Owner review → commit; then Pha B (INST) → Owner review → commit; then Pha C (independent review and closure); no auto-chaining |
| FR-1 `WEEKDAY_APPR_PROCESS_START` | `[OWNER-DECIDED]` 2026-10-03: NOT BUILT, outside the current candidate-build approval; not a finding about leakage, quality or usefulness. No DEC |
| FR-2 Evidence package | `[OWNER-DECIDED]` 2026-10-03: one evidence package 12 with `previous/` and `installments/`; two reports (§O) |
| FR-3 `NUM_INSTALMENT_*` | `[OWNER-DECIDED]` 2026-10-03: candidate build of MAX only, transaction → loan → customer; described as candidate structural/sequence aggregates with no business meaning (§E, §G) |
| FR-4 INST mean | `[OWNER-DECIDED]` 2026-10-03: option (a), the customer-level mean of loan-level transaction means; each loan weighs the same; no record-weighted customer mean (§G) |
| FR-5 INST min/max | `[OWNER-DECIDED]` 2026-10-03: loan-level min/max, then min/max across loans (§G) |
| FR-6 Installment sums | `[OWNER-DECIDED]` 2026-10-03: R3 confirmed; `AMT_INSTALMENT_SUM` and `AMT_PAYMENT_SUM` NOT BUILT; no deduplication; raw unchanged |
| FR-7 Categorical wording | `[OWNER-DECIDED]` 2026-10-03: code counts only for the Owner-approved categorical candidate columns of the reviewed matrix (§E) |
| FR-8 Two-stage | `[OWNER-DECIDED]` 2026-10-03: transaction → loan → customer is the INST aggregation architecture; no statistic outside the matrix |
| FR-9 Candidate governance | `[OWNER-DECIDED]` 2026-10-03: CANDIDATE ≠ FINAL PREDICTOR; no feature count lock, no model or feature selection; no candidate called an approved predictor |
| FR-10 Current action | Contract and plan only; then, by the Owner's Pha A approval of 2026-10-03, the cook of Pha A alone; no commit, no push, no Pha B |
| IR-1 Route | `[OWNER-DECIDED]` 2026-10-04: INST routes on its own `SK_ID_CURR` to the Development/Holdout membership, never through `previous_application`; an M8 violation stops the work and is reported; no data is changed to resolve it |
| IR-2 Source rows | `[OWNER-DECIDED]` 2026-10-04: no deduplication of any kind, no representative row; every source row is kept; the repeated triples stay an unresolved semantic issue |
| IR-3 Architecture | `[OWNER-DECIDED]` 2026-10-04: transaction → loan (`SK_ID_PREV`) → customer (`SK_ID_CURR`); two-stage features pass through a real loan-level intermediate; no direct transaction → customer shortcut (§G.5) |
| IR-4 Sums | `[OWNER-DECIDED]` 2026-10-04: `AMT_INSTALMENT_SUM` and `AMT_PAYMENT_SUM` NOT BUILT; not computed and dropped, not registered, not exported |
| IR-5 Mean | `[OWNER-DECIDED]` 2026-10-04: for `AMT_INSTALMENT`, `AMT_PAYMENT`, `DAYS_INSTALMENT`, `DAYS_ENTRY_PAYMENT`, the customer-level mean of loan-level means; each loan weighs the same; no transaction-weighted mean |
| IR-6 Min/max | `[OWNER-DECIDED]` 2026-10-04: loan-level min/max, then customer-level min/max |
| IR-7 `NUM_INSTALMENT_NUMBER` | `[OWNER-DECIDED]` 2026-10-04: MAX only, loan → customer; a candidate structural/sequence aggregate, not a number of instalments contracted, paid or remaining |
| IR-8 `NUM_INSTALMENT_VERSION` | `[OWNER-DECIDED]` 2026-10-04: MAX only, loan → customer; not a number of loan revisions |
| IR-9 Missing | `[OWNER-DECIDED]` 2026-10-04: M9 unchanged; no new semantic category |
| IR-10 Orphans | `[OWNER-DECIDED]` 2026-10-04: rows whose `SK_ID_CURR` is outside the membership are excluded from the aggregates, counted and recorded in the evidence; never discarded silently and never routed through `previous_application` |
| IR-11 Temporal | `[OWNER-DECIDED]` 2026-10-04: `DAYS_INSTALMENT` and `DAYS_ENTRY_PAYMENT` are aggregated as observed only; no overdue days, payment delay, recency, as-of timing, early/late payment or scheduled/realised difference; the PHASE 1 temporal items stay unresolved |
| IR-12 Candidates | `[OWNER-DECIDED]` 2026-10-04: every Pha B feature is a CANDIDATE; no feature or model selection, AUC, IV/WOE, SHAP or final-predictor approval |
| ODR-B1 All-missing loan | `[OWNER-DECIDED]` 2026-10-04: option (a); a loan without a non-missing value has a missing loan-level aggregate and does not contribute at customer level; the customer is missing only when no loan-level value remains (§H) |
| ODR-B2 Regression rows | `[OWNER-DECIDED]` 2026-10-04: add only the `STEP 2.5 PREV` rows to `GOVERNANCE_GATES` and `SCOPE_GATES` in `regression.py`; `regression.py` enters the Pha B write scope for that change only (§M, §O) |
| ODR-B3 Loan counts | `[OWNER-DECIDED]` 2026-10-04: build `INST_LOAN_COUNT` and `INST_LOAN_ROW_COUNT_MIN`, `_MAX`, `_MEAN`; source-row count per loan, repeated-triple rows kept; not called a count of payments or transactions (§E, §G) |
| ODR-B4 Triple wording | `[OWNER-DECIDED]` 2026-10-04: documentation correction only: "1,294,388 rows lie in repeated triples; 653,483 are beyond the first occurrence" (§B, §G); raw data, dedup policy, semantics and source rows unchanged |
| ODR-B5 Real-data discrimination | `[OWNER-DECIDED]` 2026-10-04: **not a gate** and not part of G8; at most a descriptive check that blocks nothing; correctness rests on the oracle, the synthetic test and the min/max/mean-range invariants (§L) |
| Current action (Pha B) | 2026-10-04: the contract and plan; then the cook of Pha B (Owner approval of 2026-10-04); then the review findings below; then the Pha B commit after every gate passed; no push, no Pha C |
| Pha B review findings | `[OWNER-DECIDED]` 2026-10-04. **L1 FIXED:** the INST build rejects a missing `SK_ID_PREV` before the loan-ownership check, because §C requires the build to assert M8 on the rows it receives and §G/IR-2/IR-3 put every row in a loan; G10, the aggregation and the outputs are unchanged. **L2 ACCEPTED:** the min-of-min, max-of-max and mean-range invariants check mathematical properties only; the independent oracle and the synthetic test (loans [0] and [4, 4, 4]: two-stage 2, record-weighted 3) separate the two-stage build from a shortcut; no change. **L3 DEFERRED:** `feature_contract.py` accepts both `NOT_APPLICABLE` and `NO_SOURCE_ROWS` for `aggregate.two_stage`; not changed in STEP 2.5. **L4 DEFERRED:** one clause of the INST G24 (column names equal the requested list) is always true; not changed in STEP 2.5. None blocks STEP 2.5 |
| Open | None |
