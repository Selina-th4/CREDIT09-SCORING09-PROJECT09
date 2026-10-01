# Input validation and data preparation

**Verdict: PASS**

Raw data → integrity verification → deterministic Parquet staging → N2 structural check. No value is cleaned, imputed, encoded, scaled, clipped or aggregated, and no Development/Holdout split exists at this point.

## 1. Raw integrity

| Check | Result |
|---|---|
| Problems before the build | 0 |
| Problems after the build | 0 |
| Raw SHA-256 unchanged | yes |

| Raw file | SHA-256 |
|---|---|
| `data/raw/HomeCredit_columns_description.csv` | `eef7665398228a80f7367c9258220c5fbe1038f3f54094244f354d54e2d4fb03` |
| `data/raw/POS_CASH_balance.csv` | `0e13bc573ffa8fc29b3f00d975e557143193a405d675b0e4694b06fbdffcb0cd` |
| `data/raw/application_train.csv` | `52e96b895b1112e1c853f670e58372719c8441c5ed1c57ac2f7fad559d784f5f` |
| `data/raw/bureau.csv` | `9d799143423f280720cf51c1bfbbab2a0422da8ff2763335bb30bf43155494f7` |
| `data/raw/bureau_balance.csv` | `33e09f06174c26f0be6b8b7398886c69e7bf0abbb29b4122f7841ffe545729a9` |
| `data/raw/credit_card_balance.csv` | `a9cdc48900d55131c90f3128b991859aeb94ca1326fb5f4d1624b9fd03782247` |
| `data/raw/installments_payments.csv` | `428c2e2496e4d6d697ee8270e98497e5213c41be16d882eed1bc95b133726797` |
| `data/raw/previous_application.csv` | `5046cd657ee04df2eaa6dc8308ae86be6b3b1763674a3f63574886a2f2896505` |

## 2. Staging

| Table | Rows (CSV) | Rows (expected, REUSED) | Columns | Parquet SHA-256 |
|---|---:|---:|---:|---|
| `application_train.csv` | 307,511 | 307,511 | 122 | `eaad092c6c7e5fd4c66fc62dd1511001741397848a1994825dc633fd39f74b15` |
| `bureau.csv` | 1,716,428 | 1,716,428 | 17 | `8b2f1f7ad5f9880110b77ad99faed8a5d140d1d1f765664514c2a5ed7cc75937` |
| `bureau_balance.csv` | 27,299,925 | 27,299,925 | 3 | `ac476f814147f43c5eafea4b80e6e00aef22ea3cedc89947ff0c13d90aa0b228` |
| `previous_application.csv` | 1,670,214 | 1,670,214 | 37 | `2fa0c6373cdcd488e9f4c6a23ed81a8c6ef8e542cd8941a6d07bf462eaad3166` |
| `installments_payments.csv` | 13,605,401 | 13,605,401 | 8 | `129401f7bf1b3aa7787d6edc49bce0ff8583b5c52c7dfaa788fe1217f9ae0732` |
| `POS_CASH_balance.csv` | 10,001,358 | 10,001,358 | 8 | `49c763d42226f93a45818b291c9734705478df32bb8e35b37af1de9fd96fd557` |
| `credit_card_balance.csv` | 3,840,312 | 3,840,312 | 23 | `c2206a77617bfcdcdfea2be8a833baa9e9b3d7487eea4d68d1d342477db28dee` |

## 3. CSV ↔ Parquet value oracle

| Table | Rows equal | Ordered columns equal | Ordered keys equal | Numeric mismatches | String mismatches | Missing mismatches | NA tokens |
|---|---|---|---|---:|---:|---:|---:|
| `application_train.csv` | yes | yes | yes | 0 | 0 | 0 | 0 |
| `bureau.csv` | yes | yes | yes | 0 | 0 | 0 | 0 |
| `bureau_balance.csv` | yes | yes | yes | 0 | 0 | 0 | 0 |
| `previous_application.csv` | yes | yes | yes | 0 | 0 | 0 | 0 |
| `installments_payments.csv` | yes | yes | yes | 0 | 0 | 0 | 0 |
| `POS_CASH_balance.csv` | yes | yes | yes | 0 | 0 | 0 | 0 |
| `credit_card_balance.csv` | yes | yes | yes | 0 | 0 | 0 | 0 |

## 4. Keys

| Table | Key | Distinct (NEW) | Distinct (PHASE 1, REUSED) | Rows in duplicated keys (NEW) | Rows in duplicated keys (PHASE 1, REUSED) |
|---|---|---:|---:|---:|---:|
| `application_train.csv` | `SK_ID_CURR` | 307,511 | 307,511 | 0 | 0 |
| `bureau.csv` | `SK_ID_BUREAU` | 1,716,428 | 1,716,428 | 0 | 0 |
| `bureau_balance.csv` | `SK_ID_BUREAU, MONTHS_BALANCE` | 27,299,925 | 27,299,925 | 0 | 0 |
| `previous_application.csv` | `SK_ID_CURR, SK_ID_PREV` | 1,670,214 | 1,670,214 | 0 | 0 |
| `installments_payments.csv` | `SK_ID_CURR, SK_ID_PREV` | 997,752 | 997,752 | 13,577,304 | 13,577,304 |
| `POS_CASH_balance.csv` | `SK_ID_CURR, SK_ID_PREV` | 936,325 | 936,325 | 9,992,302 | 9,992,302 |
| `credit_card_balance.csv` | `SK_ID_CURR, SK_ID_PREV` | 104,307 | 104,307 | 3,839,590 | 3,839,590 |

## 5. `SK_ID_CURR` values absent from `application_train.csv`

| Table | Distinct absent IDs (NEW) | Rows with absent IDs (NEW) |
|---|---:|---:|
| `bureau.csv` | 42,320 | 251,103 |
| `previous_application.csv` | 47,800 | 256,513 |
| `installments_payments.csv` | 47,944 | 2,013,809 |
| `POS_CASH_balance.csv` | 47,808 | 1,457,983 |
| `credit_card_balance.csv` | 16,653 | 612,347 |

Counts only: the origin of `SK_ID_CURR` values absent from `application_train.csv` is not inferred.

## 6. N2 structural duplicate check

Compared columns: 120 — every column of `application_train.csv` except `SK_ID_CURR` and `TARGET`. Missing equals missing in the same column; numbers compare by parsed value with -0.0 equal to 0.0; strings compare exactly.

| Measure | Value |
|---|---:|
| Duplicate groups | 0 |
| Rows in groups | 0 |

N2 compares column values only. A group of identical rows does not show that the rows belong to one person, and the absence of groups does not show that every `SK_ID_CURR` is a different person.

## 7. Limitations

- For a column parsed as numeric, the Parquet file keeps the parsed value, not the source text: two texts that parse to the same number (for example `1.50` and `1.5`) are not distinguished.
- Numeric values are compared bit for bit with a correctly rounded parse of the raw text (Python float and int conversion through numpy). The `round_trip` reader uses the same correctly rounded conversion, which has a single correct result; the check therefore proves that staging, typing and writing preserved every value, not that two different algorithms agree.
- Missing is defined as an empty raw field; any other default missing-value token stops the STEP.
- CSV and Parquet are compared by value; byte equality is claimed only between two Parquet builds.

## 8. Reproduction

From the project root, with the pinned environment:

```
.venv/bin/python scripts/prepare_inputs.py build
.venv/bin/python scripts/prepare_inputs.py validate
.venv/bin/python scripts/prepare_inputs.py determinism
```

## 9. Provenance

Python 3.12.4 · pandas 2.2.3 · pyarrow 25.0.1 · numpy 2.5.3.

Parquet writer options: `compression=zstd`, `compression_level=3`, `engine=pyarrow`, `index=False`, `row_group_size=1000000`, `version=2.6`.
