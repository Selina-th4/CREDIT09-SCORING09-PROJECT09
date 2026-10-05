# Data quality, leakage audit and eligibility evidence

**Verdict: PASS** · package state PARTIAL · eligibility RECORDED

This package is PARTIAL. It holds the STEP 2.8 Pha A part only; the threshold part and the frozen feature contract do not exist yet. The STEP 2.7 contract `artifacts/feature_contract.json` stays the historical draft and is not modified.

Every statistic is computed on the Development feature table. No Holdout file is read, no Holdout statistic is computed and nothing is unlocked.

## 1. Inputs

- `data/processed/feature_table.parquet`: SHA-256 `d6ed122aef481b5f4240e3f176a1cf21c80e0f0e66bc68de769eba604ac3e376` (REUSED, `docs/evidence/14-feature-assembly/evidence.json`).
- `artifacts/feature_contract.json`: SHA-256 `7e323c5fe4a662b10032462ec59a3b3e1da6a82b4e1dc9d1047d3e237f5fe5be` (REUSED, `docs/evidence/14-feature-assembly/evidence.json`).
- Development rows: 246,008 (the Development membership).

## 2. Data-quality gates

| Gate | Result |
|---|---|
| key | PASS |
| schema | PASS |
| structural | PASS |
| target | PASS |

## 3. Data-quality observations

Observations are published as flags, bands, category names and column lists only. No absolute Development count of a column is published, because combined with published whole-table counts it would yield a Holdout count by subtraction.

No value is filled, clipped, encoded, transformed or dropped, and no column or row is removed. The value 365243 is observed only; its handling belongs to PHASE 3.

- Constant columns: `BB_STATUS_UNLISTED_COUNT`, `BUR_CREDIT_ACTIVE_UNLISTED_COUNT`, `BUR_CREDIT_CURRENCY_UNLISTED_COUNT`, `BUR_CREDIT_TYPE_UNLISTED_COUNT`, `CC_NAME_CONTRACT_STATUS_UNLISTED_COUNT`, `CC_SK_DPD_ACCOUNT_MIN_MIN`, `CC_SK_DPD_DEF_ACCOUNT_MIN_MIN`, `POS_NAME_CONTRACT_STATUS_UNLISTED_COUNT`, `PREV_CHANNEL_TYPE_UNLISTED_COUNT`, `PREV_CODE_REJECT_REASON_UNLISTED_COUNT`, `PREV_FLAG_LAST_APPL_PER_CONTRACT_UNLISTED_COUNT`, `PREV_NAME_CASH_LOAN_PURPOSE_UNLISTED_COUNT`, `PREV_NAME_CLIENT_TYPE_UNLISTED_COUNT`, `PREV_NAME_CONTRACT_STATUS_UNLISTED_COUNT`, `PREV_NAME_CONTRACT_TYPE_UNLISTED_COUNT`, `PREV_NAME_GOODS_CATEGORY_HOUSE_CONSTRUCTION_COUNT`, `PREV_NAME_GOODS_CATEGORY_UNLISTED_COUNT`, `PREV_NAME_PAYMENT_TYPE_UNLISTED_COUNT`, `PREV_NAME_PORTFOLIO_UNLISTED_COUNT`, `PREV_NAME_PRODUCT_TYPE_UNLISTED_COUNT`, `PREV_NAME_SELLER_INDUSTRY_UNLISTED_COUNT`, `PREV_NAME_TYPE_SUITE_UNLISTED_COUNT`, `PREV_NAME_YIELD_GROUP_UNLISTED_COUNT`, `PREV_PRODUCT_COMBINATION_UNLISTED_COUNT`.
- All-missing columns: none.
- Columns with negative values: `BB_MONTHS_BALANCE_MAX`, `BB_MONTHS_BALANCE_MIN`, `BUR_AMT_CREDIT_SUM_DEBT_CUR1_MAX`, `BUR_AMT_CREDIT_SUM_DEBT_CUR1_MEAN`, `BUR_AMT_CREDIT_SUM_DEBT_CUR1_MIN`, `BUR_AMT_CREDIT_SUM_DEBT_CUR1_SUM`, `BUR_AMT_CREDIT_SUM_LIMIT_CUR1_MEAN`, `BUR_AMT_CREDIT_SUM_LIMIT_CUR1_MIN`, `BUR_AMT_CREDIT_SUM_LIMIT_CUR1_SUM`, `BUR_DAYS_CREDIT_ENDDATE_MAX`, `BUR_DAYS_CREDIT_ENDDATE_MEAN`, `BUR_DAYS_CREDIT_ENDDATE_MIN`, `BUR_DAYS_CREDIT_MAX`, `BUR_DAYS_CREDIT_MEAN`, `BUR_DAYS_CREDIT_MIN`, `BUR_DAYS_CREDIT_UPDATE_MAX`, `BUR_DAYS_CREDIT_UPDATE_MEAN`, `BUR_DAYS_CREDIT_UPDATE_MIN`, `BUR_DAYS_ENDDATE_FACT_MAX`, `BUR_DAYS_ENDDATE_FACT_MEAN`, `BUR_DAYS_ENDDATE_FACT_MIN`, `CC_AMT_BALANCE_ACCOUNT_MEAN_MEAN`, `CC_AMT_BALANCE_ACCOUNT_MIN_MIN`, `CC_AMT_DRAWINGS_ATM_CURRENT_ACCOUNT_MIN_MIN`, `CC_AMT_DRAWINGS_CURRENT_ACCOUNT_MIN_MIN`, `CC_AMT_RECEIVABLE_PRINCIPAL_ACCOUNT_MEAN_MEAN`, `CC_AMT_RECEIVABLE_PRINCIPAL_ACCOUNT_MIN_MIN`, `CC_AMT_RECIVABLE_ACCOUNT_MEAN_MEAN`, `CC_AMT_RECIVABLE_ACCOUNT_MIN_MIN`, `CC_AMT_TOTAL_RECEIVABLE_ACCOUNT_MEAN_MEAN`, `CC_AMT_TOTAL_RECEIVABLE_ACCOUNT_MIN_MIN`, `DAYS_BIRTH`, `DAYS_EMPLOYED`, `DAYS_ID_PUBLISH`, `DAYS_LAST_PHONE_CHANGE`, `DAYS_REGISTRATION`, `INST_DAYS_ENTRY_PAYMENT_LOAN_MAX_MAX`, `INST_DAYS_ENTRY_PAYMENT_LOAN_MEAN_MEAN`, `INST_DAYS_ENTRY_PAYMENT_LOAN_MIN_MIN`, `INST_DAYS_INSTALMENT_LOAN_MAX_MAX`, `INST_DAYS_INSTALMENT_LOAN_MEAN_MEAN`, `INST_DAYS_INSTALMENT_LOAN_MIN_MIN`, `PREV_AMT_DOWN_PAYMENT_MIN`, `PREV_DAYS_DECISION_MAX`, `PREV_DAYS_DECISION_MEAN`, `PREV_DAYS_DECISION_MIN`, `PREV_RATE_DOWN_PAYMENT_MIN`.
- `DAYS_` columns with positive values: `BUR_DAYS_CREDIT_ENDDATE_MAX`, `BUR_DAYS_CREDIT_ENDDATE_MEAN`, `BUR_DAYS_CREDIT_ENDDATE_MIN`, `BUR_DAYS_CREDIT_UPDATE_MAX`, `BUR_DAYS_CREDIT_UPDATE_MEAN`, `BUR_DAYS_CREDIT_UPDATE_MIN`, `DAYS_EMPLOYED`.
- Columns holding 365243: `DAYS_EMPLOYED`.
- Groups of identical columns: 3; groups of columns sharing one missing pattern: 37.
- Rows identical on every feature: none.

| Missing band | Columns |
|---|---:|
| none | 272 |
| up to 1% | 10 |
| 1–10% | 51 |
| 10–50% | 63 |
| 50–100% | 110 |

**STEP 2.3 P6 observations.**

- `co_occurring_missing_blocks`: recorded as missing_pattern_groups
- `cross_column_relations`: recorded as identical_column_groups and the relations above; no further inference
- `days_employed_365243_rows_with_organization_xna`: all
- `domain_anomalies`: recorded per column as negative_values and positive_days_values; no meaning assigned
- `flag_own_car_n_rows_with_own_car_age_missing`: all
- `flag_own_car_y_rows_with_own_car_age_present`: some
- `income_types_of_days_employed_365243_rows`: Pensioner, Unemployed
- `organization_xna_rows_with_days_employed_365243`: all
- `previous_days_decision_maximum_equal_to_0_present`: False
- `those_income_types_also_occur_without_365243`: True

Different `SK_ID_CURR` values cannot be assumed to represent different real-world persons beyond what the available dataset evidence can establish; same-person leakage across `SK_ID_CURR` is not claimed to be solved. Rows identical on every feature are not read as the same person.

## 4. Leakage audit

The STEP 1.7 statuses are copied verbatim and never merged. No new leakage verdict is drawn; a SIGNAL_NOT_EXCLUDED status does not make a feature ineligible by itself.

| Dimension | Status | Assessments |
|---|---|---:|
| AVAILABILITY | NOT_ASSESSABLE | 30 |
| AVAILABILITY | NO_SIGNAL_OBSERVED | 7 |
| AVAILABILITY | SIGNAL_NOT_EXCLUDED | 3 |
| OUTCOME | NOT_ASSESSABLE | 35 |
| OUTCOME | SIGNAL_NOT_EXCLUDED | 5 |

Status problems: 0. Audit records: 19; audit problems: 0. Features with a SIGNAL_NOT_EXCLUDED source: `BB_MONTHS_BALANCE_MAX`, `BB_MONTHS_BALANCE_MIN`, `BUR_AMT_CREDIT_SUM_OVERDUE_CUR1_MAX`, `BUR_AMT_CREDIT_SUM_OVERDUE_CUR1_MEAN`, `BUR_AMT_CREDIT_SUM_OVERDUE_CUR1_MIN`, `BUR_AMT_CREDIT_SUM_OVERDUE_CUR1_SUM`, `BUR_DAYS_CREDIT_ENDDATE_MAX`, `BUR_DAYS_CREDIT_ENDDATE_MEAN`, `BUR_DAYS_CREDIT_ENDDATE_MIN`, `BUR_DAYS_CREDIT_UPDATE_MAX`, `BUR_DAYS_CREDIT_UPDATE_MEAN`, `BUR_DAYS_CREDIT_UPDATE_MIN`, `DEF_30_CNT_SOCIAL_CIRCLE`, `DEF_60_CNT_SOCIAL_CIRCLE`, `OBS_30_CNT_SOCIAL_CIRCLE`, `OBS_60_CNT_SOCIAL_CIRCLE`.

## 5. Carry-forward status

| Item | Status | Destination | Source records |
|---|---|---|---:|
| CF-NA | OPEN — context for the eligibility decisions | STEP 2.8 CP2 | 65 |
| CF-SNE | OPEN — context for the eligibility decisions | STEP 2.8 CP2 | 8 |
| CF-QUESTIONS | OPEN — not answerable from Development data; recorded per question | STEP 2.8 CP2 | 34 |
| CF-H-11.OUTCOME_TIMING | UNRESOLVED — recorded, not inferred | carried beyond STEP 2.8 | 1 |
| CF-H-11.OUTCOME_EVENTS | UNRESOLVED — recorded, not inferred | carried beyond STEP 2.8 | 1 |
| CF-H-11.NO_TIMING | UNRESOLVED — recorded, not inferred | carried beyond STEP 2.8 | 1 |
| CF-H-11.KEY_ROLE | UNRESOLVED — recorded, not inferred | carried beyond STEP 2.8 | 1 |
| CF-H-10.U1 | UNRESOLVED — recorded, not inferred | carried beyond STEP 2.8 | 1 |
| CF-H-10.U2 | UNRESOLVED — recorded, not inferred | carried beyond STEP 2.8 | 1 |
| CF-H-10.U9 | UNRESOLVED — recorded, not inferred | carried beyond STEP 2.8 | 1 |
| CF-THRESHOLD | OPEN — traceability only; no CP2 decision | value decided at CP4/CP5, Pha B | 4 |
| CS-09 | NOT_ASSESSABLE in STEP 1.7; Development observation recorded in step_2_3_p6 | STEP 2.8 CP2 (group E08) | 2 |

## 6. Eligibility groups

Feature groups and their evidence are presented for the Owner's decision. The decision uses the governance policy and the leakage evidence only, never predictive performance; no metric is computed. Eligibility is recorded in this evidence and later in the frozen contract header, never as a contract field.

| Group | Title | Features | STEP 1.7 statuses | Audit | Open questions | Decision |
|---|---|---:|---|---:|---:|---|
| E01 | application social-circle columns | 4 | CS-02.C1.AVAILABILITY NOT_ASSESSABLE; CS-02.C1.OUTCOME SIGNAL_NOT_EXCLUDED; CS-02.C2.AVAILABILITY NOT_ASSESSABLE; CS-02.C2.OUTCOME SIGNAL_NOT_EXCLUDED; CS-02.C3.AVAILABILITY NOT_ASSESSABLE; CS-02.C3.OUTCOME SIGNAL_NOT_EXCLUDED; CS-02.C4.AVAILABILITY NOT_ASSESSABLE; CS-02.C4.OUTCOME SIGNAL_NOT_EXCLUDED | 4 | 2 | ELIGIBLE_WITH_AUDIT (CP2-2026-10-05/E01) |
| E02 | application EXT_SOURCE columns | 3 | CS-01.C1.AVAILABILITY NOT_ASSESSABLE; CS-01.C1.OUTCOME NOT_ASSESSABLE; CS-01.C2.AVAILABILITY NOT_ASSESSABLE; CS-01.C2.OUTCOME NOT_ASSESSABLE; CS-01.C3.AVAILABILITY NOT_ASSESSABLE; CS-01.C3.OUTCOME NOT_ASSESSABLE | 3 | 2 | ELIGIBLE_WITH_AUDIT (CP2-2026-10-05/E02) |
| E03 | bureau AMT_CREDIT_SUM_OVERDUE aggregates | 4 | CS-06.C4.AVAILABILITY NOT_ASSESSABLE; CS-06.C4.OUTCOME SIGNAL_NOT_EXCLUDED | 4 | 2 | ELIGIBLE_WITH_AUDIT (CP2-2026-10-05/E03) |
| E04 | bureau DAYS_CREDIT_ENDDATE aggregates | 3 | CS-05.C1.AVAILABILITY SIGNAL_NOT_EXCLUDED; CS-05.C1.OUTCOME NOT_ASSESSABLE | 3 | 2 | ELIGIBLE_WITH_AUDIT (CP2-2026-10-05/E04) |
| E05 | bureau DAYS_CREDIT_UPDATE aggregates | 3 | CS-04.C1.AVAILABILITY SIGNAL_NOT_EXCLUDED; CS-04.C1.OUTCOME NOT_ASSESSABLE | 3 | 2 | INELIGIBLE (CP2-2026-10-05/E05) |
| E06 | bureau_balance MONTHS_BALANCE aggregates | 2 | CS-07.C1.AVAILABILITY SIGNAL_NOT_EXCLUDED; CS-07.C1.OUTCOME NOT_ASSESSABLE | 2 | 2 | ELIGIBLE_WITH_AUDIT (CP2-2026-10-05/E06) |
| E07 | other bureau_balance features, aggregated over rows identified by MONTHS_BALANCE | 15 | — | 0 | 0 | ELIGIBLE_WITH_AUDIT (CP2-2026-10-05/E07) |
| E08 | previous_application DAYS_DECISION aggregates (CS-09) | 3 | CS-09.C1.AVAILABILITY NOT_ASSESSABLE; CS-09.C1.OUTCOME NOT_ASSESSABLE; CS-11.C1.AVAILABILITY NOT_ASSESSABLE; CS-11.C1.OUTCOME NOT_ASSESSABLE | 0 | 4 | ELIGIBLE (CP2-2026-10-05/E08) |
| R01 | application: AVAILABILITY NO_SIGNAL_OBSERVED; OUTCOME NOT_ASSESSABLE | 6 | CS-03.C1.AVAILABILITY NO_SIGNAL_OBSERVED; CS-03.C1.OUTCOME NOT_ASSESSABLE; CS-03.C2.AVAILABILITY NO_SIGNAL_OBSERVED; CS-03.C2.OUTCOME NOT_ASSESSABLE; CS-03.C3.AVAILABILITY NO_SIGNAL_OBSERVED; CS-03.C3.OUTCOME NOT_ASSESSABLE; CS-03.C4.AVAILABILITY NO_SIGNAL_OBSERVED; CS-03.C4.OUTCOME NOT_ASSESSABLE; CS-03.C5.AVAILABILITY NO_SIGNAL_OBSERVED; CS-03.C5.OUTCOME NOT_ASSESSABLE; CS-03.C6.AVAILABILITY NO_SIGNAL_OBSERVED; CS-03.C6.OUTCOME NOT_ASSESSABLE | 0 | 2 | ELIGIBLE (CP2-2026-10-05/R01) |
| R02 | application: no STEP 1.7 status | 106 | — | 0 | 0 | ELIGIBLE (CP2-2026-10-05/R02) |
| R03 | bureau: AVAILABILITY NOT_ASSESSABLE; OUTCOME NOT_ASSESSABLE | 20 | CS-06.C1.AVAILABILITY NOT_ASSESSABLE; CS-06.C1.OUTCOME NOT_ASSESSABLE; CS-06.C2.AVAILABILITY NOT_ASSESSABLE; CS-06.C2.OUTCOME NOT_ASSESSABLE; CS-06.C3.AVAILABILITY NOT_ASSESSABLE; CS-06.C3.OUTCOME NOT_ASSESSABLE; CS-06.C5.AVAILABILITY NOT_ASSESSABLE; CS-06.C5.OUTCOME NOT_ASSESSABLE; CS-08.C1.AVAILABILITY NOT_ASSESSABLE; CS-08.C1.OUTCOME NOT_ASSESSABLE | 0 | 4 | ELIGIBLE (CP2-2026-10-05/R03) |
| R04a | bureau: no STEP 1.7 status; overdue and prolongation aggregates | 12 | — | 0 | 0 | ELIGIBLE_WITH_AUDIT (CP2-2026-10-05/R04a) |
| R04b | bureau: no STEP 1.7 status; other | 30 | — | 0 | 0 | ELIGIBLE (CP2-2026-10-05/R04b) |
| R05 | previous: AVAILABILITY NOT_ASSESSABLE; OUTCOME NOT_ASSESSABLE | 15 | CS-17.C1.AVAILABILITY NOT_ASSESSABLE; CS-17.C1.OUTCOME NOT_ASSESSABLE; CS-17.C2.AVAILABILITY NOT_ASSESSABLE; CS-17.C2.OUTCOME NOT_ASSESSABLE | 0 | 2 | ELIGIBLE (CP2-2026-10-05/R05) |
| R06 | previous: no STEP 1.7 status | 164 | — | 0 | 0 | ELIGIBLE (CP2-2026-10-05/R06) |
| R07 | installments: AVAILABILITY NOT_ASSESSABLE; OUTCOME NOT_ASSESSABLE | 6 | CS-12.C1.AVAILABILITY NOT_ASSESSABLE; CS-12.C1.OUTCOME NOT_ASSESSABLE; CS-12.C2.AVAILABILITY NOT_ASSESSABLE; CS-12.C2.OUTCOME NOT_ASSESSABLE | 0 | 2 | ELIGIBLE (CP2-2026-10-05/R07) |
| R08 | installments: no STEP 1.7 status | 14 | — | 0 | 0 | ELIGIBLE (CP2-2026-10-05/R08) |
| R09 | pos: no STEP 1.7 status | 25 | — | 0 | 0 | ELIGIBLE (CP2-2026-10-05/R09) |
| R10 | card: no STEP 1.7 status | 71 | — | 0 | 0 | ELIGIBLE (CP2-2026-10-05/R10) |

- R04a is a refinement of R04 at CP2-2026-10-05: a source column in bureau.csv:AMT_CREDIT_MAX_OVERDUE, bureau.csv:CREDIT_DAY_OVERDUE, bureau.csv:CNT_CREDIT_PROLONG.
- R04b is a refinement of R04 at CP2-2026-10-05: every other predictor of R04.

Audit basis of the ELIGIBLE_WITH_AUDIT groups:

- E01: 4 STEP 1.7 audit records.
- E02: 3 STEP 1.7 audit records.
- E03: 4 STEP 1.7 audit records.
- E04: 3 STEP 1.7 audit records.
- E06: 2 STEP 1.7 audit records.
- E07: no direct STEP 1.7 assessment or audit record; structural provenance only: CS-07.C1.AVAILABILITY SIGNAL_NOT_EXCLUDED.
- R04a: no direct STEP 1.7 assessment or audit record.

Predictors per state: ELIGIBLE 460 · ELIGIBLE_WITH_AUDIT 43 · INELIGIBLE 3 · OWNER_DEFERRED 0. Eligibility problems: 0.

## 7. Scans and governance

Scope-scan findings: 0. Access-scan violations: 0. Governance counts: DEC 59 · DEC-049+ 11 · `[CHƯA CHỐT]` 8.

- The no-fit, label and access scans are defense in depth: they detect named calls, imports and literals, not behaviour built at runtime by other means.

## 8. Reproduction

```
.venv/bin/python scripts/audit_features.py build
.venv/bin/python scripts/audit_features.py validate
.venv/bin/python scripts/audit_features.py determinism
.venv/bin/python scripts/audit_features.py regression
```

Python 3.12.4 · pandas 2.2.3 · pyarrow 25.0.1 · numpy 2.5.3.
