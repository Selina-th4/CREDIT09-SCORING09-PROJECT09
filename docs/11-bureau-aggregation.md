# Bureau and bureau_balance aggregation

**Verdict: PASS**

Every feature is computed per customer from that customer's rows only: counts, presence flags, counts per recorded category code, and sum, mean, min and max of recorded values. No parameter is learned from data and no value is reinterpreted.

## 1. Sources and integrity

| Source | SHA-256 | Rows (REUSED) |
|---|---|---:|
| `data/interim/bureau.parquet` | `8b2f1f7ad5f9880110b77ad99faed8a5d140d1d1f765664514c2a5ed7cc75937` | 1,716,428 |
| `data/interim/bureau_balance.parquet` | `ac476f814147f43c5eafea4b80e6e00aef22ea3cedc89947ff0c13d90aa0b228` | 27,299,925 |

Raw integrity problems before / after: 0 / 0. Raw SHA-256 unchanged: yes. Sealed membership and protected outputs verified: PASS.

## 2. Grain and key path

`bureau` rows (one per `SK_ID_BUREAU`) are grouped by `SK_ID_CURR`. `bureau_balance` rows (one per `SK_ID_BUREAU` and `MONTHS_BALANCE`) reach `SK_ID_CURR` only through `bureau` on `SK_ID_BUREAU`, first per loan and then per customer.

## 3. Routing and partition invariance

| Check | bureau | bureau_balance |
|---|---|---|
| `canonical_equivalence` | PASS | PASS |
| `conservation` | PASS | PASS |
| `coverage` | PASS | PASS |
| `disjointness` | PASS | PASS |
| `membership_equal` | PASS | PASS |
| `schema` | PASS | PASS |
| `sealed_bytes_equal` | PASS | PASS |
| `chunk_size_invariance` (Development rows) | PASS | PASS |
| `reference_oracle` (Development rows) | PASS | PASS |
| `row_order_invariance` (Development rows) | PASS | PASS |
| `label_independence` | PASS | PASS |

Holdout rows are routed and aggregated inside the access-controlled routing function; only PASS or FAIL results leave it. No count that could reveal a Holdout figure is recorded.

Each block is first routed compare-only. The Development reference oracle, chunk-size and row-order invariance, the partition checks, the feature contract, the leakage provenance and audit records, the scans and the governance counts are checked on these candidates. Only when all pass is a Holdout block written, or an existing sealed block confirmed byte for byte and never replaced; the Development files, the evidence and this report follow.

## 4. Orphans

| Block | Rows with no customer key | Their distinct loan keys | Rows outside the membership | Keys outside the membership |
|---|---:|---:|---:|---:|
| bureau | 0 | 0 | 251,103 | 42,320 |
| bureau_balance | 3,120,184 | 43,041 | 9,478,129 | 42,311 |

Orphan rows are excluded and counted; their origin is not inferred. A `bureau_balance` row has no customer key when its `SK_ID_BUREAU` has no `bureau` row.

## 5. Blocks and artifacts

| Block | Columns | Development file SHA-256 | Holdout file SHA-256 |
|---|---:|---|---|
| bureau | 73 | `90cc50b8379874dc44cf4c55fd41fff0cb12afe44c16b539ea918e9a54978fce` | `54f6dde9251c9010a0e42a605d13456ef1033391040d5f649e4b6d1832253279` |
| bureau_balance | 18 | `a1aab7f5391678e18bb73ee76cd7129af7b4954ff2fdb33ae6012c00949a64c0` | `d7f5fe7baf81ee7c288f503e608f191b98cc23e33ed24115f4e794a3e3f8a147` |

Development rows per block: 246,008 (the Development membership).

## 6. Feature contract

- bureau: 72 predictors, grain path `['SK_ID_BUREAU', 'SK_ID_CURR']`, ablation groups `['A', 'B', 'C', 'D']`, problems 0; transforms `aggregate.count` 1, `aggregate.count_by_category` 26, `aggregate.max` 12, `aggregate.mean` 12, `aggregate.min` 12, `aggregate.presence` 1, `aggregate.sum` 8.
- bureau_balance: 17 predictors, grain path `['SK_ID_BUREAU', 'MONTHS_BALANCE', 'SK_ID_CURR']`, ablation groups `['B', 'D']`, problems 0; transforms `aggregate.count` 1, `aggregate.count_by_category` 9, `aggregate.max` 1, `aggregate.min` 1, `aggregate.presence` 1, `aggregate.two_stage` 4.

A customer without source rows at the aggregation grain has counts and presence flags 0 and numeric aggregates missing. A 0 counts observed rows; it carries no business meaning.

Monetary aggregates use rows recorded in currency 1 only; no conversion is applied. Rows in other currencies are counted in the currency counts.

## 7. Leakage provenance and audit

Feature-level provenance lists the STEP 1.7 assessments of the substantive source columns. Assessments on keys used only to group, join or identify rows are kept at block level as structural provenance and are not a feature-level verdict. Eligibility is decided later.

| Structural key | Block | Role | Assessments |
|---|---|---|---|
| `bureau.csv:SK_ID_BUREAU` | bureau | entity identification | CS-16.C2.OUTCOME NOT_ASSESSABLE; CS-16.C2.AVAILABILITY NOT_ASSESSABLE |
| `bureau.csv:SK_ID_BUREAU` | bureau_balance | join into bureau | CS-16.C2.OUTCOME NOT_ASSESSABLE; CS-16.C2.AVAILABILITY NOT_ASSESSABLE |
| `bureau_balance.csv:SK_ID_BUREAU` | bureau_balance | grouping | — |
| `bureau_balance.csv:MONTHS_BALANCE` | bureau_balance | month row identification | CS-07.C1.OUTCOME NOT_ASSESSABLE; CS-07.C1.AVAILABILITY SIGNAL_NOT_EXCLUDED |

Coverage: 20 assessments expected, 18 at feature level, 4 at block level, missing 0, altered 0.

| Audit record | Assessments |
|---|---|
| `BUR_AMT_CREDIT_SUM_OVERDUE_CUR1_SUM` | CS-06.C4.OUTCOME SIGNAL_NOT_EXCLUDED; CS-06.C4.AVAILABILITY NOT_ASSESSABLE |
| `BUR_AMT_CREDIT_SUM_OVERDUE_CUR1_MEAN` | CS-06.C4.OUTCOME SIGNAL_NOT_EXCLUDED; CS-06.C4.AVAILABILITY NOT_ASSESSABLE |
| `BUR_AMT_CREDIT_SUM_OVERDUE_CUR1_MIN` | CS-06.C4.OUTCOME SIGNAL_NOT_EXCLUDED; CS-06.C4.AVAILABILITY NOT_ASSESSABLE |
| `BUR_AMT_CREDIT_SUM_OVERDUE_CUR1_MAX` | CS-06.C4.OUTCOME SIGNAL_NOT_EXCLUDED; CS-06.C4.AVAILABILITY NOT_ASSESSABLE |
| `BUR_DAYS_CREDIT_ENDDATE_MIN` | CS-05.C1.OUTCOME NOT_ASSESSABLE; CS-05.C1.AVAILABILITY SIGNAL_NOT_EXCLUDED |
| `BUR_DAYS_CREDIT_ENDDATE_MAX` | CS-05.C1.OUTCOME NOT_ASSESSABLE; CS-05.C1.AVAILABILITY SIGNAL_NOT_EXCLUDED |
| `BUR_DAYS_CREDIT_ENDDATE_MEAN` | CS-05.C1.OUTCOME NOT_ASSESSABLE; CS-05.C1.AVAILABILITY SIGNAL_NOT_EXCLUDED |
| `BUR_DAYS_CREDIT_UPDATE_MIN` | CS-04.C1.OUTCOME NOT_ASSESSABLE; CS-04.C1.AVAILABILITY SIGNAL_NOT_EXCLUDED |
| `BUR_DAYS_CREDIT_UPDATE_MAX` | CS-04.C1.OUTCOME NOT_ASSESSABLE; CS-04.C1.AVAILABILITY SIGNAL_NOT_EXCLUDED |
| `BUR_DAYS_CREDIT_UPDATE_MEAN` | CS-04.C1.OUTCOME NOT_ASSESSABLE; CS-04.C1.AVAILABILITY SIGNAL_NOT_EXCLUDED |
| `BB_MONTHS_BALANCE_MIN` | CS-07.C1.OUTCOME NOT_ASSESSABLE; CS-07.C1.AVAILABILITY SIGNAL_NOT_EXCLUDED |
| `BB_MONTHS_BALANCE_MAX` | CS-07.C1.OUTCOME NOT_ASSESSABLE; CS-07.C1.AVAILABILITY SIGNAL_NOT_EXCLUDED |

## 8. Preserved unresolved items

Month 0 rows are kept. DAYS values keep their recorded sign. STATUS codes are counted as recorded, with no order. D1, D2, D3, D5, U4, AS_OF_UNANCHORED, CONTRADICTED_DAYS, CONTRADICTED_MONTHS, CS-08 and CF-365243 stay unresolved.

## 9. Limitations

- Different `SK_ID_CURR` values cannot be assumed to represent different real-world persons beyond what the available dataset evidence can establish; same-person leakage across `SK_ID_CURR` is not claimed to be solved.
- The no-fit and access scans are defense in depth: they detect named calls, imports and literals, not behaviour built at runtime by other means.
- Scope-scan findings: 0. Access-scan violations: 0.

## 10. Reproduction

From the project root, with the pinned environment:

```
.venv/bin/python scripts/aggregate_bureau.py build
.venv/bin/python scripts/aggregate_bureau.py validate
.venv/bin/python scripts/aggregate_bureau.py determinism
.venv/bin/python scripts/aggregate_bureau.py regression
```

## 11. Provenance

Python 3.12.4 · pandas 2.2.3 · pyarrow 25.0.1 · numpy 2.5.3. Governance counts: DEC 59 · DEC-049+ 11 · `[CHƯA CHỐT]` 8.

| Pinned evidence | SHA-256 |
|---|---|
| `docs/evidence/02-khao-sat-bureau/evidence.json` | `b8d8ecb17b44b364880c3270ec5297f65d47e0d72ebc0c2a9d70321e8dfa7db8` |
| `docs/evidence/05-temporal-semantics/evidence.json` | `6f5e4b271ef441ea3d1b6965fffcee1668bb8b2feca577757ed18d036f2d9983` |
| `docs/evidence/06-leakage-evidence/evidence.json` | `ecde38cc8b1578d894dc8b83a8c8e0e9fa5b2e9ba3ec50ca7ba58df18988be0d` |
| `docs/evidence/07-phase-1-handoff/evidence.json` | `bbf9a42cea7e13d2f3cf396135d8bc25bd4d51e5bcfbb060ec525a4a49da2b76` |
| `docs/evidence/08-input-staging/evidence.json` | `d8ce45e401931142080d2cbdfc9eb1e816a2ebce5e946c1a2a96a9fdf8d8668a` |
| `docs/evidence/09-holdout-seal/evidence.json` | `a08e2708d85a6d4fd1f81d7ab402eb8ee647c6eefa49441f1f79acd4d3973508` |
| `docs/evidence/10-application-block/evidence.json` | `fc949385e0d41797e7c7b8c7a8888cdbde3a1b305f005d5185d63e9232be2b83` |
