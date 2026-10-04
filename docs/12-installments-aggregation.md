# installments_payments aggregation

**Verdict: PASS**

Every feature of this block is a CANDIDATE, built for later evaluation only. It is not a final predictor, a selected feature or a model feature, and no final feature count is fixed. The value `predictor` in the `kind` field is the column's role in the 14-field block schema, which has no other value for a feature; it does not make the feature a final predictor.

Every feature is computed per customer from that customer's `installments_payments` rows only. The row count and the presence flag count rows per customer directly. Every other feature is two-stage: the transaction records of each loan (`SK_ID_PREV`) are first reduced to one loan-level statistic, and only these loan-level statistics are then reduced per customer. No parameter is learned from data and no value is reinterpreted or replaced.

## 1. Sources and integrity

| Source | SHA-256 | Rows (REUSED) |
|---|---|---:|
| `data/interim/installments_payments.parquet` | `129401f7bf1b3aa7787d6edc49bce0ff8583b5c52c7dfaa788fe1217f9ae0732` | 13,605,401 |

Raw integrity problems before / after: 0 / 0. Raw SHA-256 unchanged: yes. Sealed membership and protected outputs verified: PASS.

## 2. Grain, key and rows kept

The rows are transaction records, unique only on all eight columns. On the whole staged table, 1,294,388 rows lie in repeated triples; 653,483 are beyond the first occurrence.

No row is deduplicated, dropped or replaced by a representative row; all eight source columns are read. The meaning of the repeated triples (`SK_ID_PREV`, `NUM_INSTALMENT_VERSION`, `NUM_INSTALMENT_NUMBER`) stays unresolved.

The build reads 8 columns: `SK_ID_CURR`, `SK_ID_PREV`, `NUM_INSTALMENT_VERSION`, `NUM_INSTALMENT_NUMBER`, `DAYS_INSTALMENT`, `DAYS_ENTRY_PAYMENT`, `AMT_INSTALMENT`, `AMT_PAYMENT`. Column list verified against the staged table: PASS.

Rows are routed on the table's own `SK_ID_CURR`, never through `previous_application`. Every `SK_ID_PREV` belongs to exactly one `SK_ID_CURR`, checked on the whole table before routing and again inside the build. Installment loans absent from `previous_application` stay in the block; their number (K6a) is reused by reference only and not counted here.

Each `SK_ID_PREV` with exactly one `SK_ID_CURR` on the whole staged table: PASS.

## 3. Routing, partition invariance and two-stage checks

| Check | installments |
|---|---|
| `canonical_equivalence` | PASS |
| `conservation` | PASS |
| `coverage` | PASS |
| `disjointness` | PASS |
| `membership_equal` | PASS |
| `schema` | PASS |
| `sealed_bytes_equal` | PASS |
| `chunk_size_invariance` (Development rows) | PASS |
| `loan_conservation` (Development rows) | PASS |
| `max_of_max` (Development rows) | PASS |
| `mean_of_means_range` (Development rows) | PASS |
| `min_of_min` (Development rows) | PASS |
| `reference_oracle` (Development rows) | PASS |
| `row_conservation` (Development rows) | PASS |
| `row_order_invariance` (Development rows) | PASS |
| `label_independence` | PASS |

Two-stage correctness is checked by an independent oracle that builds its own loan-level table, and by three invariants on Development rows: the minimum of loan minima equals the transaction minimum, the maximum of loan maxima equals the transaction maximum, and each mean of loan means lies within the range of its loan means. No real-data comparison of the two-stage mean with a record-weighted mean is a gate, and none is recorded.

Coverage is checked against `I_K8` (REUSED, `docs/evidence/07-phase-1-handoff/evidence.json`); only PASS or FAIL is recorded.

Holdout rows are routed and aggregated inside the access-controlled routing function; only PASS or FAIL results leave it. No count that could reveal a Holdout figure is recorded: the whole-table and outside-membership row counts are public, so no Development row or loan count of the source table is recorded.

The block is first routed compare-only. The Development reference oracle and invariants, chunk-size and row-order invariance, the partition checks, the feature contract, the leakage provenance and audit records, the scans and the governance counts are checked on this candidate. Only when all pass is the Holdout block written, or an existing sealed block confirmed byte for byte and never replaced; the Development file, the evidence and this report follow.

## 4. Orphans

| Block | Rows with no customer key | Rows outside the membership | Keys outside the membership |
|---|---:|---:|---:|
| installments | 0 | 2,013,809 | 47,944 |

Orphan rows are excluded from the aggregates and counted; their origin is not inferred.

## 5. Block and artifacts

| Block | Columns | Development file SHA-256 | Holdout file SHA-256 |
|---|---:|---|---|
| installments | 21 | `ae176c917862c43d29831ebd5623ee5bbb90f27129d4d0775fe30656c4a43a80` | `178c2174337b74a1ec4ac3564d6e30de7c2f5b8f5b225bf63c3344eeb9a80c21` |

Development rows: 246,008 (the Development membership).

## 6. Feature contract

- installments: 20 candidate features, grain path `['SK_ID_PREV', 'SK_ID_CURR']`, ablation groups `['A', 'B', 'C', 'D']`, problems 0; transforms `aggregate.count` 1, `aggregate.presence` 1, `aggregate.two_stage` 18.

| Feature | Transform | Source columns | Derived from |
|---|---|---|---|
| `INST_ROW_COUNT` | `aggregate.count` | — | `installments_payments.csv rows` |
| `INST_PRESENT` | `aggregate.presence` | — | `installments_payments.csv rows` |
| `INST_LOAN_COUNT` | `aggregate.two_stage` | — | `installments_payments.csv:row_count_per_SK_ID_PREV` |
| `INST_LOAN_ROW_COUNT_MIN` | `aggregate.two_stage` | — | `installments_payments.csv:row_count_per_SK_ID_PREV` |
| `INST_LOAN_ROW_COUNT_MAX` | `aggregate.two_stage` | — | `installments_payments.csv:row_count_per_SK_ID_PREV` |
| `INST_LOAN_ROW_COUNT_MEAN` | `aggregate.two_stage` | — | `installments_payments.csv:row_count_per_SK_ID_PREV` |
| `INST_AMT_INSTALMENT_LOAN_MEAN_MEAN` | `aggregate.two_stage` | `installments_payments.csv:AMT_INSTALMENT` | `installments_payments.csv:AMT_INSTALMENT mean per SK_ID_PREV` |
| `INST_AMT_INSTALMENT_LOAN_MIN_MIN` | `aggregate.two_stage` | `installments_payments.csv:AMT_INSTALMENT` | `installments_payments.csv:AMT_INSTALMENT min per SK_ID_PREV` |
| `INST_AMT_INSTALMENT_LOAN_MAX_MAX` | `aggregate.two_stage` | `installments_payments.csv:AMT_INSTALMENT` | `installments_payments.csv:AMT_INSTALMENT max per SK_ID_PREV` |
| `INST_AMT_PAYMENT_LOAN_MEAN_MEAN` | `aggregate.two_stage` | `installments_payments.csv:AMT_PAYMENT` | `installments_payments.csv:AMT_PAYMENT mean per SK_ID_PREV` |
| `INST_AMT_PAYMENT_LOAN_MIN_MIN` | `aggregate.two_stage` | `installments_payments.csv:AMT_PAYMENT` | `installments_payments.csv:AMT_PAYMENT min per SK_ID_PREV` |
| `INST_AMT_PAYMENT_LOAN_MAX_MAX` | `aggregate.two_stage` | `installments_payments.csv:AMT_PAYMENT` | `installments_payments.csv:AMT_PAYMENT max per SK_ID_PREV` |
| `INST_DAYS_INSTALMENT_LOAN_MEAN_MEAN` | `aggregate.two_stage` | `installments_payments.csv:DAYS_INSTALMENT` | `installments_payments.csv:DAYS_INSTALMENT mean per SK_ID_PREV` |
| `INST_DAYS_INSTALMENT_LOAN_MIN_MIN` | `aggregate.two_stage` | `installments_payments.csv:DAYS_INSTALMENT` | `installments_payments.csv:DAYS_INSTALMENT min per SK_ID_PREV` |
| `INST_DAYS_INSTALMENT_LOAN_MAX_MAX` | `aggregate.two_stage` | `installments_payments.csv:DAYS_INSTALMENT` | `installments_payments.csv:DAYS_INSTALMENT max per SK_ID_PREV` |
| `INST_DAYS_ENTRY_PAYMENT_LOAN_MEAN_MEAN` | `aggregate.two_stage` | `installments_payments.csv:DAYS_ENTRY_PAYMENT` | `installments_payments.csv:DAYS_ENTRY_PAYMENT mean per SK_ID_PREV` |
| `INST_DAYS_ENTRY_PAYMENT_LOAN_MIN_MIN` | `aggregate.two_stage` | `installments_payments.csv:DAYS_ENTRY_PAYMENT` | `installments_payments.csv:DAYS_ENTRY_PAYMENT min per SK_ID_PREV` |
| `INST_DAYS_ENTRY_PAYMENT_LOAN_MAX_MAX` | `aggregate.two_stage` | `installments_payments.csv:DAYS_ENTRY_PAYMENT` | `installments_payments.csv:DAYS_ENTRY_PAYMENT max per SK_ID_PREV` |
| `INST_NUM_INSTALMENT_NUMBER_LOAN_MAX_MAX` | `aggregate.two_stage` | `installments_payments.csv:NUM_INSTALMENT_NUMBER` | `installments_payments.csv:NUM_INSTALMENT_NUMBER max per SK_ID_PREV` |
| `INST_NUM_INSTALMENT_VERSION_LOAN_MAX_MAX` | `aggregate.two_stage` | `installments_payments.csv:NUM_INSTALMENT_VERSION` | `installments_payments.csv:NUM_INSTALMENT_VERSION max per SK_ID_PREV` |

Every feature of this block is a CANDIDATE, built for later evaluation only. It is not a final predictor, a selected feature or a model feature, and no final feature count is fixed. The value `predictor` in the `kind` field is the column's role in the 14-field block schema, which has no other value for a feature; it does not make the feature a final predictor.

Each `_LOAN_MEAN_MEAN` feature is the customer-level mean of loan-level transaction means: every loan weighs the same, whatever its number of records. `_LOAN_MIN_MIN` and `_LOAN_MAX_MAX` are the minimum of loan-level minima and the maximum of loan-level maxima. The `AMT_INSTALMENT` and `AMT_PAYMENT` statistics are candidate descriptive aggregates computed on the transaction records as kept; they are not an average instalment or an average payment.

`INST_LOAN_COUNT` counts the distinct `SK_ID_PREV` of a customer. `INST_LOAN_ROW_COUNT_MIN`, `_MAX` and `_MEAN` reduce the source-row count per loan across the customer's loans. Rows in repeated triples are kept and counted. These are not a number of payments, transactions, instalments or successful payments.

`INST_NUM_INSTALMENT_NUMBER_LOAN_MAX_MAX` and `INST_NUM_INSTALMENT_VERSION_LOAN_MAX_MAX` are candidate structural/sequence aggregates: the maximum across loans of each loan's maximum. They are not a number of instalments contracted, paid or remaining, and not a number of loan revisions.

Row counts, the loan count and the presence flag are 0 for a customer without source rows; they are never missing. A two-stage statistic is missing exactly when no non-missing value remains at its grain. A loan without a recorded value in a column has a missing loan-level statistic and does not contribute to the customer level; the customer value is missing only when none of its loans has a value, either because it has no source rows or because all its values in that column are missing. Both situations carry the one missing-semantics category `NO_SOURCE_ROWS`, and no count of either is recorded.

`DAYS_INSTALMENT` and `DAYS_ENTRY_PAYMENT` are aggregated as observed, with their recorded sign. They are not read as overdue days, payment delay, recency, as-of timing, early or late payment, or a difference between scheduled and realised dates. D4, U1 (the `DAYS_` sign convention), the as-of reference, EVENT_UNRESOLVED, SCHEDULED_NO_AS_OF, REALIZED_ONE_SIDE and ZERO_NOT_DEFINED stay unresolved.

## 7. Leakage provenance and audit

Feature-level provenance lists, verbatim, the STEP 1.7 assessments of each feature's substantive source column; a column without a constituent gives the no-status marker. `SK_ID_PREV`, used only to group rows into loans, is kept at block level as structural provenance with no assessment. Eligibility is decided later.

| Block-level key | Role | Assessments |
|---|---|---|
| `installments_payments.csv:SK_ID_PREV` | grouping | — |

| Feature-level source column | Features | Assessments |
|---|---:|---|
| `installments_payments.csv:DAYS_INSTALMENT` | 3 | CS-12.C1.OUTCOME NOT_ASSESSABLE; CS-12.C1.AVAILABILITY NOT_ASSESSABLE |
| `installments_payments.csv:DAYS_ENTRY_PAYMENT` | 3 | CS-12.C2.OUTCOME NOT_ASSESSABLE; CS-12.C2.AVAILABILITY NOT_ASSESSABLE |

Coverage: 4 assessments expected, 4 at feature level, 0 at block level, missing 0, altered 0. Structural provenance problems: 0. Audit records: 0. Evidence package 12: 20 previous_application and 4 installments_payments assessments of 24.

## 8. Limitations

- Different `SK_ID_CURR` values cannot be assumed to represent different real-world persons beyond what the available dataset evidence can establish; same-person leakage across `SK_ID_CURR` is not claimed to be solved.
- The no-fit and access scans are defense in depth: they detect named calls, imports and literals, not behaviour built at runtime by other means.
- Scope-scan findings: 0. Access-scan violations: 0.

## 9. Reproduction

From the project root, with the pinned environment:

```
.venv/bin/python scripts/aggregate_installments.py build
.venv/bin/python scripts/aggregate_installments.py validate
.venv/bin/python scripts/aggregate_installments.py determinism
.venv/bin/python scripts/aggregate_installments.py regression
```

## 10. Provenance

Python 3.12.4 · pandas 2.2.3 · pyarrow 25.0.1 · numpy 2.5.3. Governance counts: DEC 59 · DEC-049+ 11 · `[CHƯA CHỐT]` 8.

| Pinned evidence | SHA-256 |
|---|---|
| `docs/evidence/02-khao-sat-bureau/evidence.json` | `b8d8ecb17b44b364880c3270ec5297f65d47e0d72ebc0c2a9d70321e8dfa7db8` |
| `docs/evidence/03-khao-sat-previous/evidence.json` | `b9348465daa2b73761406681f5f09b80f8a7c6d147a65c13afcca6f0ef847cb2` |
| `docs/evidence/04-khao-sat-pos-card/evidence.json` | `1146b795792ca5f59ccd15dad12ca754332d78446703cb1f23d2f4e48a2576ce` |
| `docs/evidence/05-temporal-semantics/evidence.json` | `6f5e4b271ef441ea3d1b6965fffcee1668bb8b2feca577757ed18d036f2d9983` |
| `docs/evidence/06-leakage-evidence/evidence.json` | `ecde38cc8b1578d894dc8b83a8c8e0e9fa5b2e9ba3ec50ca7ba58df18988be0d` |
| `docs/evidence/07-phase-1-handoff/evidence.json` | `bbf9a42cea7e13d2f3cf396135d8bc25bd4d51e5bcfbb060ec525a4a49da2b76` |
| `docs/evidence/08-input-staging/evidence.json` | `d8ce45e401931142080d2cbdfc9eb1e816a2ebce5e946c1a2a96a9fdf8d8668a` |
| `docs/evidence/09-holdout-seal/evidence.json` | `a08e2708d85a6d4fd1f81d7ab402eb8ee647c6eefa49441f1f79acd4d3973508` |
| `docs/evidence/10-application-block/evidence.json` | `fc949385e0d41797e7c7b8c7a8888cdbde3a1b305f005d5185d63e9232be2b83` |
| `docs/evidence/11-bureau-aggregation/evidence.json` | `c4b62e2cee4a0bce398a075dfb32f04ff083db877d1350f8f0b6cfcab2888bdb` |
| `docs/evidence/11-bureau-aggregation/phase1-baseline-manifest.json` | `f07884b314d80cdc2c4b367072e372931f25f75cfa6367a7c8eb3046ae72e29f` |
| `docs/evidence/12-previous-installments-aggregation/previous/evidence.json` | `156c4ec32650f6b833990587cd20a4866c47ce9932f472c38dbe45a0db1e8061` |
