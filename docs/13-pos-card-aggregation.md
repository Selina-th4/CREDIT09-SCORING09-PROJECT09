# POS_CASH_balance and credit_card_balance aggregation

**Verdict: PASS**

Every feature of both blocks is a CANDIDATE, built for later evaluation only. It is not a final predictor, a selected feature or a model feature, and no final feature count is fixed. The value `predictor` in the `kind` field is the column's role in the 14-field block schema, which has no other value for a feature; it does not make the feature a final predictor.

Each row of both tables is one monthly observation of one `SK_ID_PREV` (a POS loan or a card account). Every feature is computed per customer from that customer's rows only. The row count, the presence flag and the status counts count rows per customer directly. Every other feature is two-stage: the monthly observations of each loan or account are first reduced to one statistic, and only these statistics are then reduced per customer. No parameter is learned from data and no value is reinterpreted or replaced.

## 1. Sources and integrity

| Source | SHA-256 | Rows (REUSED) |
|---|---|---:|
| `data/interim/POS_CASH_balance.parquet` | `49c763d42226f93a45818b291c9734705478df32bb8e35b37af1de9fd96fd557` | 10,001,358 |
| `data/interim/credit_card_balance.parquet` | `c2206a77617bfcdcdfea2be8a833baa9e9b3d7487eea4d68d1d342477db28dee` | 3,840,312 |

Raw integrity problems before / after: 0 / 0. Raw SHA-256 unchanged: yes. Sealed membership and protected outputs verified: PASS.

## 2. Grain, keys and columns read

Rows are routed on each table's own `SK_ID_CURR`, never through `previous_application`. Every `SK_ID_PREV` belongs to exactly one `SK_ID_CURR` and `(SK_ID_PREV, MONTHS_BALANCE)` is unique, checked on each whole table before routing and again inside the build. Loans and accounts absent from `previous_application` (M-3, M-4) stay in their blocks; their numbers are reused by reference only.

| Check | POS | CARD |
|---|---|---|
| `loan_customer_unique` | PASS | PASS |
| `previous_link_consistent` | PASS | PASS |
| `row_key_unique` | PASS | PASS |

- pos: reads `SK_ID_CURR`, `SK_ID_PREV`, `MONTHS_BALANCE`, `NAME_CONTRACT_STATUS`, `CNT_INSTALMENT`, `SK_DPD`, `SK_DPD_DEF`; not read: `CNT_INSTALMENT_FUTURE`.
- card: reads `SK_ID_CURR`, `SK_ID_PREV`, `MONTHS_BALANCE`, `NAME_CONTRACT_STATUS`, `AMT_BALANCE`, `AMT_CREDIT_LIMIT_ACTUAL`, `AMT_DRAWINGS_ATM_CURRENT`, `AMT_DRAWINGS_CURRENT`, `AMT_DRAWINGS_OTHER_CURRENT`, `AMT_DRAWINGS_POS_CURRENT`, `AMT_INST_MIN_REGULARITY`, `AMT_PAYMENT_CURRENT`, `AMT_PAYMENT_TOTAL_CURRENT`, `AMT_RECEIVABLE_PRINCIPAL`, `AMT_RECIVABLE`, `AMT_TOTAL_RECEIVABLE`, `CNT_DRAWINGS_ATM_CURRENT`, `CNT_DRAWINGS_CURRENT`, `CNT_DRAWINGS_OTHER_CURRENT`, `CNT_DRAWINGS_POS_CURRENT`, `CNT_INSTALMENT_MATURE_CUM`, `SK_DPD`, `SK_DPD_DEF`; not read: none.

Column lists verified against the staged tables: PASS.

`MONTHS_BALANCE` identifies the month of an observation within the row key and is never aggregated: no current state, calendar date, recency, latest value, window or trend is built or inferred. `CNT_INSTALMENT_FUTURE` is not read. U1, the as-of reference, CF-H-11.PER_TABLE_NO_POINT and the cause of month gaps (CF-H-4.r5) stay unresolved.

## 3. Routing, partition invariance and two-stage checks

| Check | POS | CARD |
|---|---|---|
| `canonical_equivalence` | PASS | PASS |
| `conservation` | PASS | PASS |
| `coverage` | PASS | PASS |
| `disjointness` | PASS | PASS |
| `membership_equal` | PASS | PASS |
| `schema` | PASS | PASS |
| `sealed_bytes_equal` | PASS | PASS |
| `chunk_size_invariance` (Development rows) | PASS | PASS |
| `loan_conservation` (Development rows) | PASS | PASS |
| `max_of_max` (Development rows) | PASS | PASS |
| `mean_of_means_range` (Development rows) | PASS | PASS |
| `min_of_min` (Development rows) | PASS | PASS |
| `reference_oracle` (Development rows) | PASS | PASS |
| `row_conservation` (Development rows) | PASS | PASS |
| `row_order_invariance` (Development rows) | PASS | PASS |
| `label_independence` | PASS | PASS |

Two-stage correctness is checked by an independent oracle that builds its own loan-level table, and by three invariants on Development rows: the minimum of loan minima equals the row minimum, the maximum of loan maxima equals the row maximum, and each mean of loan means lies within the range of its loan means. No real-data comparison of the two-stage mean with a row-weighted mean is a gate, and none is recorded.

- pos: coverage checked against `PC_K8` (REUSED, `docs/evidence/07-phase-1-handoff/evidence.json`); only PASS or FAIL is recorded.
- card: coverage checked against `CC_K8` (REUSED, `docs/evidence/07-phase-1-handoff/evidence.json`); only PASS or FAIL is recorded.

Holdout rows are routed and aggregated inside the access-controlled routing function; only PASS or FAIL results leave it. No count that could reveal a Holdout figure is recorded: the whole-table and outside-membership row counts are public, so no Development row or loan count of a source table is recorded.

Each block is first routed compare-only. The Development reference oracle and invariants, chunk-size and row-order invariance, the partition checks, the feature contract, the leakage provenance and audit records, the scans and the governance counts are checked on these candidates. Only when all pass is a Holdout block written, or an existing sealed block confirmed byte for byte and never replaced; the Development files, the evidence and this report follow.

## 4. Orphans

| Block | Rows with no customer key | Rows outside the membership | Keys outside the membership |
|---|---:|---:|---:|
| pos | 0 | 1,457,983 | 47,808 |
| card | 0 | 612,347 | 16,653 |

Orphan rows are excluded from the aggregates and counted; their origin is not inferred.

## 5. Blocks and artifacts

| Block | Columns | Development file SHA-256 | Holdout file SHA-256 |
|---|---:|---|---|
| pos | 26 | `e231fe93b1170aaa09fa81a888a70864e965ad5e769954ca1cf59a3e9e9b3acf` | `5e12389448c4d95b401de5ea18475a3e2ad40e2f1af7f3bdc54e16827bcaab6d` |
| card | 72 | `e82ea41733b8521905f1f11f35a267d3b4f6d996f16a3120e76a8854689a2f95` | `252bbba0d27fddae790d137cca73cc674bef849efa026e705dde32dbb5ed9c62` |

Development rows per block: 246,008 (the Development membership).

## 6. Feature contract

- pos: 25 candidate features, grain path `['SK_ID_PREV', 'MONTHS_BALANCE', 'SK_ID_CURR']`, ablation groups `['C', 'D']`, problems 0; transforms `aggregate.count` 1, `aggregate.count_by_category` 10, `aggregate.presence` 1, `aggregate.two_stage` 13.
- card: 71 candidate features, grain path `['SK_ID_PREV', 'MONTHS_BALANCE', 'SK_ID_CURR']`, ablation groups `['C', 'D']`, problems 0; transforms `aggregate.count` 1, `aggregate.count_by_category` 8, `aggregate.presence` 1, `aggregate.two_stage` 61.

| Block | Feature | Transform | Source columns | Derived from |
|---|---|---|---|---|
| pos | `POS_ROW_COUNT` | `aggregate.count` | — | `POS_CASH_balance.csv rows` |
| pos | `POS_PRESENT` | `aggregate.presence` | — | `POS_CASH_balance.csv rows` |
| pos | `POS_LOAN_COUNT` | `aggregate.two_stage` | — | `POS_CASH_balance.csv:row_count_per_SK_ID_PREV` |
| pos | `POS_LOAN_ROW_COUNT_MIN` | `aggregate.two_stage` | — | `POS_CASH_balance.csv:row_count_per_SK_ID_PREV` |
| pos | `POS_LOAN_ROW_COUNT_MAX` | `aggregate.two_stage` | — | `POS_CASH_balance.csv:row_count_per_SK_ID_PREV` |
| pos | `POS_LOAN_ROW_COUNT_MEAN` | `aggregate.two_stage` | — | `POS_CASH_balance.csv:row_count_per_SK_ID_PREV` |
| pos | `POS_NAME_CONTRACT_STATUS_ACTIVE_COUNT` | `aggregate.count_by_category` | `POS_CASH_balance.csv:NAME_CONTRACT_STATUS` | `POS_CASH_balance.csv:NAME_CONTRACT_STATUS` |
| pos | `POS_NAME_CONTRACT_STATUS_COMPLETED_COUNT` | `aggregate.count_by_category` | `POS_CASH_balance.csv:NAME_CONTRACT_STATUS` | `POS_CASH_balance.csv:NAME_CONTRACT_STATUS` |
| pos | `POS_NAME_CONTRACT_STATUS_SIGNED_COUNT` | `aggregate.count_by_category` | `POS_CASH_balance.csv:NAME_CONTRACT_STATUS` | `POS_CASH_balance.csv:NAME_CONTRACT_STATUS` |
| pos | `POS_NAME_CONTRACT_STATUS_DEMAND_COUNT` | `aggregate.count_by_category` | `POS_CASH_balance.csv:NAME_CONTRACT_STATUS` | `POS_CASH_balance.csv:NAME_CONTRACT_STATUS` |
| pos | `POS_NAME_CONTRACT_STATUS_RETURNED_TO_THE_STORE_COUNT` | `aggregate.count_by_category` | `POS_CASH_balance.csv:NAME_CONTRACT_STATUS` | `POS_CASH_balance.csv:NAME_CONTRACT_STATUS` |
| pos | `POS_NAME_CONTRACT_STATUS_APPROVED_COUNT` | `aggregate.count_by_category` | `POS_CASH_balance.csv:NAME_CONTRACT_STATUS` | `POS_CASH_balance.csv:NAME_CONTRACT_STATUS` |
| pos | `POS_NAME_CONTRACT_STATUS_AMORTIZED_DEBT_COUNT` | `aggregate.count_by_category` | `POS_CASH_balance.csv:NAME_CONTRACT_STATUS` | `POS_CASH_balance.csv:NAME_CONTRACT_STATUS` |
| pos | `POS_NAME_CONTRACT_STATUS_CANCELED_COUNT` | `aggregate.count_by_category` | `POS_CASH_balance.csv:NAME_CONTRACT_STATUS` | `POS_CASH_balance.csv:NAME_CONTRACT_STATUS` |
| pos | `POS_NAME_CONTRACT_STATUS_XNA_COUNT` | `aggregate.count_by_category` | `POS_CASH_balance.csv:NAME_CONTRACT_STATUS` | `POS_CASH_balance.csv:NAME_CONTRACT_STATUS` |
| pos | `POS_NAME_CONTRACT_STATUS_UNLISTED_COUNT` | `aggregate.count_by_category` | `POS_CASH_balance.csv:NAME_CONTRACT_STATUS` | `POS_CASH_balance.csv:NAME_CONTRACT_STATUS` |
| pos | `POS_CNT_INSTALMENT_LOAN_MEAN_MEAN` | `aggregate.two_stage` | `POS_CASH_balance.csv:CNT_INSTALMENT` | `POS_CASH_balance.csv:CNT_INSTALMENT mean per SK_ID_PREV` |
| pos | `POS_CNT_INSTALMENT_LOAN_MIN_MIN` | `aggregate.two_stage` | `POS_CASH_balance.csv:CNT_INSTALMENT` | `POS_CASH_balance.csv:CNT_INSTALMENT min per SK_ID_PREV` |
| pos | `POS_CNT_INSTALMENT_LOAN_MAX_MAX` | `aggregate.two_stage` | `POS_CASH_balance.csv:CNT_INSTALMENT` | `POS_CASH_balance.csv:CNT_INSTALMENT max per SK_ID_PREV` |
| pos | `POS_SK_DPD_LOAN_MEAN_MEAN` | `aggregate.two_stage` | `POS_CASH_balance.csv:SK_DPD` | `POS_CASH_balance.csv:SK_DPD mean per SK_ID_PREV` |
| pos | `POS_SK_DPD_LOAN_MIN_MIN` | `aggregate.two_stage` | `POS_CASH_balance.csv:SK_DPD` | `POS_CASH_balance.csv:SK_DPD min per SK_ID_PREV` |
| pos | `POS_SK_DPD_LOAN_MAX_MAX` | `aggregate.two_stage` | `POS_CASH_balance.csv:SK_DPD` | `POS_CASH_balance.csv:SK_DPD max per SK_ID_PREV` |
| pos | `POS_SK_DPD_DEF_LOAN_MEAN_MEAN` | `aggregate.two_stage` | `POS_CASH_balance.csv:SK_DPD_DEF` | `POS_CASH_balance.csv:SK_DPD_DEF mean per SK_ID_PREV` |
| pos | `POS_SK_DPD_DEF_LOAN_MIN_MIN` | `aggregate.two_stage` | `POS_CASH_balance.csv:SK_DPD_DEF` | `POS_CASH_balance.csv:SK_DPD_DEF min per SK_ID_PREV` |
| pos | `POS_SK_DPD_DEF_LOAN_MAX_MAX` | `aggregate.two_stage` | `POS_CASH_balance.csv:SK_DPD_DEF` | `POS_CASH_balance.csv:SK_DPD_DEF max per SK_ID_PREV` |
| card | `CC_ROW_COUNT` | `aggregate.count` | — | `credit_card_balance.csv rows` |
| card | `CC_PRESENT` | `aggregate.presence` | — | `credit_card_balance.csv rows` |
| card | `CC_ACCOUNT_COUNT` | `aggregate.two_stage` | — | `credit_card_balance.csv:row_count_per_SK_ID_PREV` |
| card | `CC_ACCOUNT_ROW_COUNT_MIN` | `aggregate.two_stage` | — | `credit_card_balance.csv:row_count_per_SK_ID_PREV` |
| card | `CC_ACCOUNT_ROW_COUNT_MAX` | `aggregate.two_stage` | — | `credit_card_balance.csv:row_count_per_SK_ID_PREV` |
| card | `CC_ACCOUNT_ROW_COUNT_MEAN` | `aggregate.two_stage` | — | `credit_card_balance.csv:row_count_per_SK_ID_PREV` |
| card | `CC_NAME_CONTRACT_STATUS_ACTIVE_COUNT` | `aggregate.count_by_category` | `credit_card_balance.csv:NAME_CONTRACT_STATUS` | `credit_card_balance.csv:NAME_CONTRACT_STATUS` |
| card | `CC_NAME_CONTRACT_STATUS_COMPLETED_COUNT` | `aggregate.count_by_category` | `credit_card_balance.csv:NAME_CONTRACT_STATUS` | `credit_card_balance.csv:NAME_CONTRACT_STATUS` |
| card | `CC_NAME_CONTRACT_STATUS_SIGNED_COUNT` | `aggregate.count_by_category` | `credit_card_balance.csv:NAME_CONTRACT_STATUS` | `credit_card_balance.csv:NAME_CONTRACT_STATUS` |
| card | `CC_NAME_CONTRACT_STATUS_DEMAND_COUNT` | `aggregate.count_by_category` | `credit_card_balance.csv:NAME_CONTRACT_STATUS` | `credit_card_balance.csv:NAME_CONTRACT_STATUS` |
| card | `CC_NAME_CONTRACT_STATUS_SENT_PROPOSAL_COUNT` | `aggregate.count_by_category` | `credit_card_balance.csv:NAME_CONTRACT_STATUS` | `credit_card_balance.csv:NAME_CONTRACT_STATUS` |
| card | `CC_NAME_CONTRACT_STATUS_REFUSED_COUNT` | `aggregate.count_by_category` | `credit_card_balance.csv:NAME_CONTRACT_STATUS` | `credit_card_balance.csv:NAME_CONTRACT_STATUS` |
| card | `CC_NAME_CONTRACT_STATUS_APPROVED_COUNT` | `aggregate.count_by_category` | `credit_card_balance.csv:NAME_CONTRACT_STATUS` | `credit_card_balance.csv:NAME_CONTRACT_STATUS` |
| card | `CC_NAME_CONTRACT_STATUS_UNLISTED_COUNT` | `aggregate.count_by_category` | `credit_card_balance.csv:NAME_CONTRACT_STATUS` | `credit_card_balance.csv:NAME_CONTRACT_STATUS` |
| card | `CC_AMT_BALANCE_ACCOUNT_MEAN_MEAN` | `aggregate.two_stage` | `credit_card_balance.csv:AMT_BALANCE` | `credit_card_balance.csv:AMT_BALANCE mean per SK_ID_PREV` |
| card | `CC_AMT_BALANCE_ACCOUNT_MIN_MIN` | `aggregate.two_stage` | `credit_card_balance.csv:AMT_BALANCE` | `credit_card_balance.csv:AMT_BALANCE min per SK_ID_PREV` |
| card | `CC_AMT_BALANCE_ACCOUNT_MAX_MAX` | `aggregate.two_stage` | `credit_card_balance.csv:AMT_BALANCE` | `credit_card_balance.csv:AMT_BALANCE max per SK_ID_PREV` |
| card | `CC_AMT_CREDIT_LIMIT_ACTUAL_ACCOUNT_MEAN_MEAN` | `aggregate.two_stage` | `credit_card_balance.csv:AMT_CREDIT_LIMIT_ACTUAL` | `credit_card_balance.csv:AMT_CREDIT_LIMIT_ACTUAL mean per SK_ID_PREV` |
| card | `CC_AMT_CREDIT_LIMIT_ACTUAL_ACCOUNT_MIN_MIN` | `aggregate.two_stage` | `credit_card_balance.csv:AMT_CREDIT_LIMIT_ACTUAL` | `credit_card_balance.csv:AMT_CREDIT_LIMIT_ACTUAL min per SK_ID_PREV` |
| card | `CC_AMT_CREDIT_LIMIT_ACTUAL_ACCOUNT_MAX_MAX` | `aggregate.two_stage` | `credit_card_balance.csv:AMT_CREDIT_LIMIT_ACTUAL` | `credit_card_balance.csv:AMT_CREDIT_LIMIT_ACTUAL max per SK_ID_PREV` |
| card | `CC_AMT_DRAWINGS_ATM_CURRENT_ACCOUNT_MEAN_MEAN` | `aggregate.two_stage` | `credit_card_balance.csv:AMT_DRAWINGS_ATM_CURRENT` | `credit_card_balance.csv:AMT_DRAWINGS_ATM_CURRENT mean per SK_ID_PREV` |
| card | `CC_AMT_DRAWINGS_ATM_CURRENT_ACCOUNT_MIN_MIN` | `aggregate.two_stage` | `credit_card_balance.csv:AMT_DRAWINGS_ATM_CURRENT` | `credit_card_balance.csv:AMT_DRAWINGS_ATM_CURRENT min per SK_ID_PREV` |
| card | `CC_AMT_DRAWINGS_ATM_CURRENT_ACCOUNT_MAX_MAX` | `aggregate.two_stage` | `credit_card_balance.csv:AMT_DRAWINGS_ATM_CURRENT` | `credit_card_balance.csv:AMT_DRAWINGS_ATM_CURRENT max per SK_ID_PREV` |
| card | `CC_AMT_DRAWINGS_CURRENT_ACCOUNT_MEAN_MEAN` | `aggregate.two_stage` | `credit_card_balance.csv:AMT_DRAWINGS_CURRENT` | `credit_card_balance.csv:AMT_DRAWINGS_CURRENT mean per SK_ID_PREV` |
| card | `CC_AMT_DRAWINGS_CURRENT_ACCOUNT_MIN_MIN` | `aggregate.two_stage` | `credit_card_balance.csv:AMT_DRAWINGS_CURRENT` | `credit_card_balance.csv:AMT_DRAWINGS_CURRENT min per SK_ID_PREV` |
| card | `CC_AMT_DRAWINGS_CURRENT_ACCOUNT_MAX_MAX` | `aggregate.two_stage` | `credit_card_balance.csv:AMT_DRAWINGS_CURRENT` | `credit_card_balance.csv:AMT_DRAWINGS_CURRENT max per SK_ID_PREV` |
| card | `CC_AMT_DRAWINGS_OTHER_CURRENT_ACCOUNT_MEAN_MEAN` | `aggregate.two_stage` | `credit_card_balance.csv:AMT_DRAWINGS_OTHER_CURRENT` | `credit_card_balance.csv:AMT_DRAWINGS_OTHER_CURRENT mean per SK_ID_PREV` |
| card | `CC_AMT_DRAWINGS_OTHER_CURRENT_ACCOUNT_MIN_MIN` | `aggregate.two_stage` | `credit_card_balance.csv:AMT_DRAWINGS_OTHER_CURRENT` | `credit_card_balance.csv:AMT_DRAWINGS_OTHER_CURRENT min per SK_ID_PREV` |
| card | `CC_AMT_DRAWINGS_OTHER_CURRENT_ACCOUNT_MAX_MAX` | `aggregate.two_stage` | `credit_card_balance.csv:AMT_DRAWINGS_OTHER_CURRENT` | `credit_card_balance.csv:AMT_DRAWINGS_OTHER_CURRENT max per SK_ID_PREV` |
| card | `CC_AMT_DRAWINGS_POS_CURRENT_ACCOUNT_MEAN_MEAN` | `aggregate.two_stage` | `credit_card_balance.csv:AMT_DRAWINGS_POS_CURRENT` | `credit_card_balance.csv:AMT_DRAWINGS_POS_CURRENT mean per SK_ID_PREV` |
| card | `CC_AMT_DRAWINGS_POS_CURRENT_ACCOUNT_MIN_MIN` | `aggregate.two_stage` | `credit_card_balance.csv:AMT_DRAWINGS_POS_CURRENT` | `credit_card_balance.csv:AMT_DRAWINGS_POS_CURRENT min per SK_ID_PREV` |
| card | `CC_AMT_DRAWINGS_POS_CURRENT_ACCOUNT_MAX_MAX` | `aggregate.two_stage` | `credit_card_balance.csv:AMT_DRAWINGS_POS_CURRENT` | `credit_card_balance.csv:AMT_DRAWINGS_POS_CURRENT max per SK_ID_PREV` |
| card | `CC_AMT_INST_MIN_REGULARITY_ACCOUNT_MEAN_MEAN` | `aggregate.two_stage` | `credit_card_balance.csv:AMT_INST_MIN_REGULARITY` | `credit_card_balance.csv:AMT_INST_MIN_REGULARITY mean per SK_ID_PREV` |
| card | `CC_AMT_INST_MIN_REGULARITY_ACCOUNT_MIN_MIN` | `aggregate.two_stage` | `credit_card_balance.csv:AMT_INST_MIN_REGULARITY` | `credit_card_balance.csv:AMT_INST_MIN_REGULARITY min per SK_ID_PREV` |
| card | `CC_AMT_INST_MIN_REGULARITY_ACCOUNT_MAX_MAX` | `aggregate.two_stage` | `credit_card_balance.csv:AMT_INST_MIN_REGULARITY` | `credit_card_balance.csv:AMT_INST_MIN_REGULARITY max per SK_ID_PREV` |
| card | `CC_AMT_PAYMENT_CURRENT_ACCOUNT_MEAN_MEAN` | `aggregate.two_stage` | `credit_card_balance.csv:AMT_PAYMENT_CURRENT` | `credit_card_balance.csv:AMT_PAYMENT_CURRENT mean per SK_ID_PREV` |
| card | `CC_AMT_PAYMENT_CURRENT_ACCOUNT_MIN_MIN` | `aggregate.two_stage` | `credit_card_balance.csv:AMT_PAYMENT_CURRENT` | `credit_card_balance.csv:AMT_PAYMENT_CURRENT min per SK_ID_PREV` |
| card | `CC_AMT_PAYMENT_CURRENT_ACCOUNT_MAX_MAX` | `aggregate.two_stage` | `credit_card_balance.csv:AMT_PAYMENT_CURRENT` | `credit_card_balance.csv:AMT_PAYMENT_CURRENT max per SK_ID_PREV` |
| card | `CC_AMT_PAYMENT_TOTAL_CURRENT_ACCOUNT_MEAN_MEAN` | `aggregate.two_stage` | `credit_card_balance.csv:AMT_PAYMENT_TOTAL_CURRENT` | `credit_card_balance.csv:AMT_PAYMENT_TOTAL_CURRENT mean per SK_ID_PREV` |
| card | `CC_AMT_PAYMENT_TOTAL_CURRENT_ACCOUNT_MIN_MIN` | `aggregate.two_stage` | `credit_card_balance.csv:AMT_PAYMENT_TOTAL_CURRENT` | `credit_card_balance.csv:AMT_PAYMENT_TOTAL_CURRENT min per SK_ID_PREV` |
| card | `CC_AMT_PAYMENT_TOTAL_CURRENT_ACCOUNT_MAX_MAX` | `aggregate.two_stage` | `credit_card_balance.csv:AMT_PAYMENT_TOTAL_CURRENT` | `credit_card_balance.csv:AMT_PAYMENT_TOTAL_CURRENT max per SK_ID_PREV` |
| card | `CC_AMT_RECEIVABLE_PRINCIPAL_ACCOUNT_MEAN_MEAN` | `aggregate.two_stage` | `credit_card_balance.csv:AMT_RECEIVABLE_PRINCIPAL` | `credit_card_balance.csv:AMT_RECEIVABLE_PRINCIPAL mean per SK_ID_PREV` |
| card | `CC_AMT_RECEIVABLE_PRINCIPAL_ACCOUNT_MIN_MIN` | `aggregate.two_stage` | `credit_card_balance.csv:AMT_RECEIVABLE_PRINCIPAL` | `credit_card_balance.csv:AMT_RECEIVABLE_PRINCIPAL min per SK_ID_PREV` |
| card | `CC_AMT_RECEIVABLE_PRINCIPAL_ACCOUNT_MAX_MAX` | `aggregate.two_stage` | `credit_card_balance.csv:AMT_RECEIVABLE_PRINCIPAL` | `credit_card_balance.csv:AMT_RECEIVABLE_PRINCIPAL max per SK_ID_PREV` |
| card | `CC_AMT_RECIVABLE_ACCOUNT_MEAN_MEAN` | `aggregate.two_stage` | `credit_card_balance.csv:AMT_RECIVABLE` | `credit_card_balance.csv:AMT_RECIVABLE mean per SK_ID_PREV` |
| card | `CC_AMT_RECIVABLE_ACCOUNT_MIN_MIN` | `aggregate.two_stage` | `credit_card_balance.csv:AMT_RECIVABLE` | `credit_card_balance.csv:AMT_RECIVABLE min per SK_ID_PREV` |
| card | `CC_AMT_RECIVABLE_ACCOUNT_MAX_MAX` | `aggregate.two_stage` | `credit_card_balance.csv:AMT_RECIVABLE` | `credit_card_balance.csv:AMT_RECIVABLE max per SK_ID_PREV` |
| card | `CC_AMT_TOTAL_RECEIVABLE_ACCOUNT_MEAN_MEAN` | `aggregate.two_stage` | `credit_card_balance.csv:AMT_TOTAL_RECEIVABLE` | `credit_card_balance.csv:AMT_TOTAL_RECEIVABLE mean per SK_ID_PREV` |
| card | `CC_AMT_TOTAL_RECEIVABLE_ACCOUNT_MIN_MIN` | `aggregate.two_stage` | `credit_card_balance.csv:AMT_TOTAL_RECEIVABLE` | `credit_card_balance.csv:AMT_TOTAL_RECEIVABLE min per SK_ID_PREV` |
| card | `CC_AMT_TOTAL_RECEIVABLE_ACCOUNT_MAX_MAX` | `aggregate.two_stage` | `credit_card_balance.csv:AMT_TOTAL_RECEIVABLE` | `credit_card_balance.csv:AMT_TOTAL_RECEIVABLE max per SK_ID_PREV` |
| card | `CC_CNT_DRAWINGS_ATM_CURRENT_ACCOUNT_MEAN_MEAN` | `aggregate.two_stage` | `credit_card_balance.csv:CNT_DRAWINGS_ATM_CURRENT` | `credit_card_balance.csv:CNT_DRAWINGS_ATM_CURRENT mean per SK_ID_PREV` |
| card | `CC_CNT_DRAWINGS_ATM_CURRENT_ACCOUNT_MIN_MIN` | `aggregate.two_stage` | `credit_card_balance.csv:CNT_DRAWINGS_ATM_CURRENT` | `credit_card_balance.csv:CNT_DRAWINGS_ATM_CURRENT min per SK_ID_PREV` |
| card | `CC_CNT_DRAWINGS_ATM_CURRENT_ACCOUNT_MAX_MAX` | `aggregate.two_stage` | `credit_card_balance.csv:CNT_DRAWINGS_ATM_CURRENT` | `credit_card_balance.csv:CNT_DRAWINGS_ATM_CURRENT max per SK_ID_PREV` |
| card | `CC_CNT_DRAWINGS_CURRENT_ACCOUNT_MEAN_MEAN` | `aggregate.two_stage` | `credit_card_balance.csv:CNT_DRAWINGS_CURRENT` | `credit_card_balance.csv:CNT_DRAWINGS_CURRENT mean per SK_ID_PREV` |
| card | `CC_CNT_DRAWINGS_CURRENT_ACCOUNT_MIN_MIN` | `aggregate.two_stage` | `credit_card_balance.csv:CNT_DRAWINGS_CURRENT` | `credit_card_balance.csv:CNT_DRAWINGS_CURRENT min per SK_ID_PREV` |
| card | `CC_CNT_DRAWINGS_CURRENT_ACCOUNT_MAX_MAX` | `aggregate.two_stage` | `credit_card_balance.csv:CNT_DRAWINGS_CURRENT` | `credit_card_balance.csv:CNT_DRAWINGS_CURRENT max per SK_ID_PREV` |
| card | `CC_CNT_DRAWINGS_OTHER_CURRENT_ACCOUNT_MEAN_MEAN` | `aggregate.two_stage` | `credit_card_balance.csv:CNT_DRAWINGS_OTHER_CURRENT` | `credit_card_balance.csv:CNT_DRAWINGS_OTHER_CURRENT mean per SK_ID_PREV` |
| card | `CC_CNT_DRAWINGS_OTHER_CURRENT_ACCOUNT_MIN_MIN` | `aggregate.two_stage` | `credit_card_balance.csv:CNT_DRAWINGS_OTHER_CURRENT` | `credit_card_balance.csv:CNT_DRAWINGS_OTHER_CURRENT min per SK_ID_PREV` |
| card | `CC_CNT_DRAWINGS_OTHER_CURRENT_ACCOUNT_MAX_MAX` | `aggregate.two_stage` | `credit_card_balance.csv:CNT_DRAWINGS_OTHER_CURRENT` | `credit_card_balance.csv:CNT_DRAWINGS_OTHER_CURRENT max per SK_ID_PREV` |
| card | `CC_CNT_DRAWINGS_POS_CURRENT_ACCOUNT_MEAN_MEAN` | `aggregate.two_stage` | `credit_card_balance.csv:CNT_DRAWINGS_POS_CURRENT` | `credit_card_balance.csv:CNT_DRAWINGS_POS_CURRENT mean per SK_ID_PREV` |
| card | `CC_CNT_DRAWINGS_POS_CURRENT_ACCOUNT_MIN_MIN` | `aggregate.two_stage` | `credit_card_balance.csv:CNT_DRAWINGS_POS_CURRENT` | `credit_card_balance.csv:CNT_DRAWINGS_POS_CURRENT min per SK_ID_PREV` |
| card | `CC_CNT_DRAWINGS_POS_CURRENT_ACCOUNT_MAX_MAX` | `aggregate.two_stage` | `credit_card_balance.csv:CNT_DRAWINGS_POS_CURRENT` | `credit_card_balance.csv:CNT_DRAWINGS_POS_CURRENT max per SK_ID_PREV` |
| card | `CC_CNT_INSTALMENT_MATURE_CUM_ACCOUNT_MEAN_MEAN` | `aggregate.two_stage` | `credit_card_balance.csv:CNT_INSTALMENT_MATURE_CUM` | `credit_card_balance.csv:CNT_INSTALMENT_MATURE_CUM mean per SK_ID_PREV` |
| card | `CC_CNT_INSTALMENT_MATURE_CUM_ACCOUNT_MIN_MIN` | `aggregate.two_stage` | `credit_card_balance.csv:CNT_INSTALMENT_MATURE_CUM` | `credit_card_balance.csv:CNT_INSTALMENT_MATURE_CUM min per SK_ID_PREV` |
| card | `CC_CNT_INSTALMENT_MATURE_CUM_ACCOUNT_MAX_MAX` | `aggregate.two_stage` | `credit_card_balance.csv:CNT_INSTALMENT_MATURE_CUM` | `credit_card_balance.csv:CNT_INSTALMENT_MATURE_CUM max per SK_ID_PREV` |
| card | `CC_SK_DPD_ACCOUNT_MEAN_MEAN` | `aggregate.two_stage` | `credit_card_balance.csv:SK_DPD` | `credit_card_balance.csv:SK_DPD mean per SK_ID_PREV` |
| card | `CC_SK_DPD_ACCOUNT_MIN_MIN` | `aggregate.two_stage` | `credit_card_balance.csv:SK_DPD` | `credit_card_balance.csv:SK_DPD min per SK_ID_PREV` |
| card | `CC_SK_DPD_ACCOUNT_MAX_MAX` | `aggregate.two_stage` | `credit_card_balance.csv:SK_DPD` | `credit_card_balance.csv:SK_DPD max per SK_ID_PREV` |
| card | `CC_SK_DPD_DEF_ACCOUNT_MEAN_MEAN` | `aggregate.two_stage` | `credit_card_balance.csv:SK_DPD_DEF` | `credit_card_balance.csv:SK_DPD_DEF mean per SK_ID_PREV` |
| card | `CC_SK_DPD_DEF_ACCOUNT_MIN_MIN` | `aggregate.two_stage` | `credit_card_balance.csv:SK_DPD_DEF` | `credit_card_balance.csv:SK_DPD_DEF min per SK_ID_PREV` |
| card | `CC_SK_DPD_DEF_ACCOUNT_MAX_MAX` | `aggregate.two_stage` | `credit_card_balance.csv:SK_DPD_DEF` | `credit_card_balance.csv:SK_DPD_DEF max per SK_ID_PREV` |

Every feature of both blocks is a CANDIDATE, built for later evaluation only. It is not a final predictor, a selected feature or a model feature, and no final feature count is fixed. The value `predictor` in the `kind` field is the column's role in the 14-field block schema, which has no other value for a feature; it does not make the feature a final predictor.

Each `_MEAN_MEAN` feature is the customer-level mean of loan-level (account-level) means: every loan or account weighs the same, whatever its number of monthly observations. `_MIN_MIN` and `_MAX_MAX` are the minimum of loan-level minima and the maximum of loan-level maxima.

`_LOAN_COUNT` and `_ACCOUNT_COUNT` count the distinct `SK_ID_PREV` of a customer. The `_ROW_COUNT_MIN`, `_MAX` and `_MEAN` features reduce the number of monthly observations per loan or account; months missing inside a sequence are not counted, so this number may differ from the month span.

The `NAME_CONTRACT_STATUS` features are a monthly-observation count by status: the number of a customer's monthly rows recorded with each code of the STEP 1.4 vocabulary, plus a count of recorded codes outside it (`UNLISTED`). A missing code is counted nowhere. They are not a number of loans or accounts in a status, and the codes carry no order or severity.

The `SK_DPD` and `SK_DPD_DEF` features are observed SK_DPD aggregates (observed SK_DPD_DEF aggregates): the mean, minimum and maximum of the recorded values. They are not a risk score, a delinquency score or a credit-risk score.

Money and count columns are aggregated as recorded. Negative money values of the card table are kept, with no meaning assigned; nothing is clipped, replaced or dropped.

Row counts, loan or account counts, status counts and the presence flag are 0 for a customer without source rows; they are never missing. A two-stage statistic is missing exactly when no non-missing value remains at its grain. A loan or account without a recorded value in a column has a missing statistic for that column and does not contribute to the customer level; the customer value is missing only when none of its loans or accounts has a value. Rows with missing values still count in the row counts. All these cases carry the one missing-semantics category `NO_SOURCE_ROWS`, and no count of any of them is recorded.

## 7. Leakage provenance and audit

Feature-level provenance lists, verbatim, the STEP 1.7 assessments of each feature's substantive source column; no substantive column of either table has one, so every feature carries the no-status marker. `SK_ID_PREV`, used only to group rows, and `MONTHS_BALANCE`, used only to identify a monthly row, are kept at block level as structural provenance; the STEP 1.7 assessments of `MONTHS_BALANCE` are recorded there. Eligibility is decided later.

| Block | Block-level key | Role | Assessments |
|---|---|---|---|
| pos | `POS_CASH_balance.csv:SK_ID_PREV` | grouping | — |
| pos | `POS_CASH_balance.csv:MONTHS_BALANCE` | month row identification | CS-13.C1.OUTCOME NOT_ASSESSABLE; CS-13.C1.AVAILABILITY NO_SIGNAL_OBSERVED |
| card | `credit_card_balance.csv:SK_ID_PREV` | grouping | — |
| card | `credit_card_balance.csv:MONTHS_BALANCE` | month row identification | CS-13.C2.OUTCOME NOT_ASSESSABLE; CS-13.C2.AVAILABILITY NOT_ASSESSABLE |

- pos: 2 assessments expected, 0 at feature level, 2 at block level, missing 0, altered 0; structural provenance problems 0.
- card: 2 assessments expected, 0 at feature level, 2 at block level, missing 0, altered 0; structural provenance problems 0.
- Audit records: 0.

## 8. Limitations

- Different `SK_ID_CURR` values cannot be assumed to represent different real-world persons beyond what the available dataset evidence can establish; same-person leakage across `SK_ID_CURR` is not claimed to be solved.
- The no-fit and access scans are defense in depth: they detect named calls, imports and literals, not behaviour built at runtime by other means.
- Scope-scan findings: 0. Access-scan violations: 0.

## 9. Reproduction

From the project root, with the pinned environment:

```
.venv/bin/python scripts/aggregate_pos_card.py build
.venv/bin/python scripts/aggregate_pos_card.py validate
.venv/bin/python scripts/aggregate_pos_card.py determinism
.venv/bin/python scripts/aggregate_pos_card.py regression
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
| `docs/evidence/12-previous-installments-aggregation/installments/evidence.json` | `a98da3d4a33a51d27744ce2ceb82d825dbd220104c9eec917f2e72e0a6a700e4` |
| `docs/evidence/12-previous-installments-aggregation/evidence.json` | `627d7200dd9a29f8830cbe1d112fd317649c1f16593354c9d82e6b73a9d75cc9` |
