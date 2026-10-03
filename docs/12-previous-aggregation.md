# previous_application aggregation

**Verdict: PASS**

Every feature of this block is a CANDIDATE, built for later evaluation only. It is not a final predictor, a selected feature or a model feature, and no final feature count is fixed. The value `predictor` in the `kind` field is the column's role in the 14-field block schema, which has no other value for a feature; it does not make the feature a final predictor.

Every feature is computed per customer from that customer's `previous_application` rows only: a row count, a presence flag, counts per recorded category code, and the sum, mean, min and max listed for each value column. No parameter is learned from data and no value is reinterpreted or replaced.

## 1. Sources and integrity

| Source | SHA-256 | Rows (REUSED) |
|---|---|---:|
| `data/interim/previous_application.parquet` | `2fa0c6373cdcd488e9f4c6a23ed81a8c6ef8e542cd8941a6d07bf462eaad3166` | 1,670,214 |

Raw integrity problems before / after: 0 / 0. Raw SHA-256 unchanged: yes. Sealed membership and protected outputs verified: PASS.

## 2. Grain, key and columns read

Each `previous_application` row is one `SK_ID_PREV`; the rows are grouped by `SK_ID_CURR`. `SK_ID_PREV` unique and non-null on the staged table: PASS.

The build reads 25 columns: `SK_ID_CURR`, `SK_ID_PREV`, `NAME_CONTRACT_TYPE`, `NAME_CONTRACT_STATUS`, `CODE_REJECT_REASON`, `FLAG_LAST_APPL_PER_CONTRACT`, `NAME_PAYMENT_TYPE`, `NAME_CLIENT_TYPE`, `NAME_PORTFOLIO`, `NAME_PRODUCT_TYPE`, `CHANNEL_TYPE`, `NAME_YIELD_GROUP`, `NAME_TYPE_SUITE`, `NAME_CASH_LOAN_PURPOSE`, `NAME_GOODS_CATEGORY`, `NAME_SELLER_INDUSTRY`, `PRODUCT_COMBINATION`, `AMT_ANNUITY`, `AMT_GOODS_PRICE`, `AMT_APPLICATION`, `AMT_CREDIT`, `AMT_DOWN_PAYMENT`, `CNT_PAYMENT`, `RATE_DOWN_PAYMENT`, `DAYS_DECISION`. Excluded and not-built columns not read: PASS.

`DAYS_FIRST_DRAWING`, `DAYS_FIRST_DUE`, `DAYS_LAST_DUE_1ST_VERSION`, `DAYS_LAST_DUE` and `DAYS_TERMINATION` (which hold 365243) and `SELLERPLACE_AREA` (which holds -1) are excluded from aggregation and never read by the build. `WEEKDAY_APPR_PROCESS_START`, `HOUR_APPR_PROCESS_START`, `RATE_INTEREST_PRIMARY`, `RATE_INTEREST_PRIVILEGED`, `NFLAG_LAST_APPL_IN_DAY` and `NFLAG_INSURED_ON_APPROVAL` have no built candidate and are not read either; this is not a finding about their leakage, quality or usefulness.

## 3. Routing and partition invariance

| Check | previous |
|---|---|
| `canonical_equivalence` | PASS |
| `conservation` | PASS |
| `coverage` | PASS |
| `disjointness` | PASS |
| `membership_equal` | PASS |
| `schema` | PASS |
| `sealed_bytes_equal` | PASS |
| `chunk_size_invariance` (Development rows) | PASS |
| `reference_oracle` (Development rows) | PASS |
| `row_order_invariance` (Development rows) | PASS |
| `label_independence` | PASS |

Coverage is checked against `P_K8` (REUSED, `docs/evidence/07-phase-1-handoff/evidence.json`); only PASS or FAIL is recorded.

Holdout rows are routed and aggregated inside the access-controlled routing function; only PASS or FAIL results leave it. No count that could reveal a Holdout figure is recorded: the whole-table and outside-membership row counts are public, so no Development row count of the source table is recorded.

The block is first routed compare-only. The Development reference oracle, chunk-size and row-order invariance, the partition checks, the feature contract, the leakage provenance and audit records, the scans and the governance counts are checked on this candidate. Only when all pass is the Holdout block written, or an existing sealed block confirmed byte for byte and never replaced; the Development file, the evidence and this report follow.

## 4. Orphans

| Block | Rows with no customer key | Rows outside the membership | Keys outside the membership |
|---|---:|---:|---:|
| previous | 0 | 256,513 | 47,800 |

Orphan rows are excluded and counted; their origin is not inferred.

## 5. Block and artifacts

| Block | Columns | Development file SHA-256 | Holdout file SHA-256 |
|---|---:|---|---|
| previous | 183 | `a43db0eddd431fade12227bfec8387810afc931ee4654918c18bfa0a6cb59995` | `b71ed7f067220d529045f9e8c94a0fe187d423fb0fa5b9336dcb82f496c9e087` |

Development rows: 246,008 (the Development membership).

## 6. Feature contract

- previous: 182 candidate features, grain path `['SK_ID_PREV', 'SK_ID_CURR']`, ablation groups `['A', 'B', 'C', 'D']`, problems 0; transforms `aggregate.count` 1, `aggregate.count_by_category` 151, `aggregate.max` 8, `aggregate.mean` 8, `aggregate.min` 8, `aggregate.presence` 1, `aggregate.sum` 5.

Every feature of this block is a CANDIDATE, built for later evaluation only. It is not a final predictor, a selected feature or a model feature, and no final feature count is fixed. The value `predictor` in the `kind` field is the column's role in the 14-field block schema, which has no other value for a feature; it does not make the feature a final predictor.

Row counts, code counts and the presence flag are 0 for a customer without source rows; they are never missing. A value aggregate is missing exactly when the customer has no non-missing value to aggregate: either no source rows at all, or source rows whose values in that column are all missing. Both situations carry the one missing-semantics category `NO_SOURCE_ROWS`, and no count of either is recorded. A sum of no recorded value is missing, not 0. A 0 counts observed rows; it carries no business meaning.

Code counts use the STEP 1.4 vocabulary of each listed column. A missing code is counted in no category; a recorded code outside the vocabulary is counted as `UNLISTED`. No code is merged, dropped or encoded, and `XNA` and `XAP` are counted as recorded codes with no meaning assigned.

Monetary columns, `CNT_PAYMENT`, `RATE_DOWN_PAYMENT` and `DAYS_DECISION` are aggregated as recorded. Zeros of `AMT_APPLICATION` and `AMT_CREDIT` and negative `AMT_DOWN_PAYMENT` values are kept, with no meaning assigned; `DAYS_DECISION` keeps its recorded sign.

## 7. Leakage provenance and audit

Feature-level provenance lists, verbatim, the STEP 1.7 assessments of each feature's substantive source column; a column without a constituent gives the no-status marker. `SK_ID_PREV`, used only to identify rows, is kept at block level as structural provenance. The assessments of the excluded columns are kept at block level with the role "excluded from aggregation". Neither is a feature-level verdict, and complete coverage does not mean that every assessed column becomes a feature. Eligibility, including CS-09, is decided later.

| Block-level key | Role | Assessments |
|---|---|---|
| `previous_application.csv:SK_ID_PREV` | entity identification | CS-16.C3.OUTCOME NOT_ASSESSABLE; CS-16.C3.AVAILABILITY NOT_ASSESSABLE |
| `previous_application.csv:DAYS_FIRST_DRAWING` | excluded from aggregation | CS-11.C2.OUTCOME NOT_ASSESSABLE; CS-11.C2.AVAILABILITY NOT_ASSESSABLE |
| `previous_application.csv:DAYS_FIRST_DUE` | excluded from aggregation | CS-11.C3.OUTCOME NOT_ASSESSABLE; CS-11.C3.AVAILABILITY NOT_ASSESSABLE |
| `previous_application.csv:DAYS_LAST_DUE_1ST_VERSION` | excluded from aggregation | CS-10.C1.OUTCOME NOT_ASSESSABLE; CS-10.C1.AVAILABILITY NOT_ASSESSABLE |
| `previous_application.csv:DAYS_LAST_DUE` | excluded from aggregation | CS-11.C4.OUTCOME NOT_ASSESSABLE; CS-11.C4.AVAILABILITY NOT_ASSESSABLE |
| `previous_application.csv:DAYS_TERMINATION` | excluded from aggregation | CS-11.C5.OUTCOME NOT_ASSESSABLE; CS-11.C5.AVAILABILITY NOT_ASSESSABLE |

| Feature-level source column | Features | Assessments |
|---|---:|---|
| `previous_application.csv:NAME_CONTRACT_STATUS` | 5 | CS-17.C1.OUTCOME NOT_ASSESSABLE; CS-17.C1.AVAILABILITY NOT_ASSESSABLE |
| `previous_application.csv:CODE_REJECT_REASON` | 10 | CS-17.C2.OUTCOME NOT_ASSESSABLE; CS-17.C2.AVAILABILITY NOT_ASSESSABLE |
| `previous_application.csv:DAYS_DECISION` | 3 | CS-09.C1.OUTCOME NOT_ASSESSABLE; CS-09.C1.AVAILABILITY NOT_ASSESSABLE; CS-11.C1.OUTCOME NOT_ASSESSABLE; CS-11.C1.AVAILABILITY NOT_ASSESSABLE |

Coverage: 20 assessments expected, 8 at feature level, 12 at block level, missing 0, altered 0. Excluded-column provenance problems: 0. Audit records: 0.

## 8. Preserved unresolved items

365243, `SELLERPLACE_AREA` = -1, zeros, `XNA` and `XAP` keep no assigned meaning. U1 (the `DAYS_` sign convention), the as-of reference, ZERO_NOT_DEFINED, CS-10 and CF-365243 stay unresolved; no recency, decision date, age or ordering is inferred from `DAYS_DECISION`. Rows are not deduplicated.

## 9. Limitations

- Different `SK_ID_CURR` values cannot be assumed to represent different real-world persons beyond what the available dataset evidence can establish; same-person leakage across `SK_ID_CURR` is not claimed to be solved.
- The no-fit and access scans are defense in depth: they detect named calls, imports and literals, not behaviour built at runtime by other means.
- Scope-scan findings: 0. Access-scan violations: 0.

## 10. Reproduction

From the project root, with the pinned environment:

```
.venv/bin/python scripts/aggregate_previous.py build
.venv/bin/python scripts/aggregate_previous.py validate
.venv/bin/python scripts/aggregate_previous.py determinism
.venv/bin/python scripts/aggregate_previous.py regression
```

## 11. Provenance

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
