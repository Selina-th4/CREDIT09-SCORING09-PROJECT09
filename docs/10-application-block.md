# Application block, feature contract and leakage-audit template

**Verdict: PASS**

The block is built by column selection and sorting by `SK_ID_CURR` only. No parameter is learned from data; every value, missing value and occurrence of 365243 is kept exactly.

## 1. Source and integrity

| Check | Value |
|---|---|
| Source | `data/interim/application_train.parquet` |
| Source SHA-256 (NEW) | `eaad092c6c7e5fd4c66fc62dd1511001741397848a1994825dc633fd39f74b15` |
| Source SHA-256 in the staging evidence (REUSED) | `eaad092c6c7e5fd4c66fc62dd1511001741397848a1994825dc633fd39f74b15` |
| Source rows (REUSED) · columns | 307,511 · 122 |
| Raw integrity problems before / after | 0 / 0 |
| Raw SHA-256 unchanged | yes |
| Sealed membership verified against `docs/evidence/09-holdout-seal/evidence.json · membership.hashes` | PASS |

## 2. Block schema and roles

121 columns in staged order; excluded: `CODE_GENDER`. Key `SK_ID_CURR`, label `TARGET`, 119 predictors. Roles check: PASS. Shape check against the staging evidence: PASS.

| Predictor dtype | Columns |
|---|---:|
| `double` | 65 |
| `int64` | 39 |
| `string` | 15 |

## 3. Routing and partition invariance

Development and Holdout blocks are built inside the access-controlled routing function. Every check below compares the full source with the two partitions inside that function; only the result leaves it.

| Check | Application block | Fairness artifact |
|---|---|---|
| `canonical_equivalence` | PASS | PASS |
| `conservation` | PASS | PASS |
| `disjointness` | PASS | PASS |
| `dtypes_equal` | PASS | PASS |
| `membership_equal` | PASS | PASS |
| `missing_preserved` | PASS | PASS |
| `sealed_bytes_equal` | PASS | PASS |
| `target_preserved` | PASS | — |
| `value_365243_preserved` | PASS | PASS |
| `value_preservation` | PASS | PASS |
| `target_independence` | PASS | — |

## 4. Artifacts

| Artifact | Path | File SHA-256 | Content SHA-256 |
|---|---|---|---|
| Development block (246,008 rows) | `data/processed/blocks/application.parquet` | `d698d74d220728aae7d5187cbedd54181cb9d21700609c2c07066891cd3760e8` | `9cd393785dc53b2aa7f053254d32978bd6d66ac44d5b32c737b794316655cb96` |
| Fairness, Development (246,008 rows) | `data/processed/fairness_code_gender.parquet` | `c3a0549a3cf31f1016f51cf50947ff132e2fd1d989e3e384bef5e7c41f8c7c9b` | `6a51c923b177c33b3775fd74a03a0774f0b7280e38c15dffd568d0c564d6db1f` |
| Holdout block | `data/sealed/holdout_application.parquet` | `c5ae3e1431f8a2d02d74ed9c001f7b79c41aaf93695da8f1bbc5c2063ab5a076` | `6ae4f2fdc923ed8e8410d55398c40be913dc59bcd4ae39f479cb3b88d85cd099` |
| Fairness, Holdout | `data/sealed/holdout_fairness_code_gender.parquet` | `2b985775aeaf5c183083733a1079ab3de35e21e341dcf98e5da824c126ef47a1` | `0f3a9bf038cb33357244ea448f843aa0ef3db29686bd6fa275d0790bcf6ac7e9` |

Holdout rows are built inside the access-controlled routing function and written straight to the sealed directory. Every comparison on Holdout rows runs inside that function and is reported as PASS or FAIL only; no Holdout statistic is recorded.

## 5. Feature contract

Fields (14): `name`, `order`, `dtype`, `categories`, `kind`, `source_tables`, `source_columns`, `transform_ref`, `grain_path`, `ablation_groups`, `leakage`, `missing_semantics`, `is_raw_input`, `derived_from`. Entries: 121. Problems: 0. `categories` is null in every entry; every entry is a raw input with transform `identity` and parameter source `NONE`.

| Column | Kind | Direct STEP 1.7 assessments | Block references |
|---|---|---|---|
| `SK_ID_CURR` | key | CS-14.C1.OUTCOME NOT_ASSESSABLE; CS-14.C1.AVAILABILITY NOT_ASSESSABLE; CS-16.C1.OUTCOME NOT_ASSESSABLE; CS-16.C1.AVAILABILITY NOT_ASSESSABLE | — |
| `TARGET` | label | NOT_APPLICABLE | — |
| `EXT_SOURCE_1` | predictor | CS-01.C1.OUTCOME NOT_ASSESSABLE; CS-01.C1.AVAILABILITY NOT_ASSESSABLE | CS-15.C1 |
| `EXT_SOURCE_2` | predictor | CS-01.C2.OUTCOME NOT_ASSESSABLE; CS-01.C2.AVAILABILITY NOT_ASSESSABLE | CS-15.C1 |
| `EXT_SOURCE_3` | predictor | CS-01.C3.OUTCOME NOT_ASSESSABLE; CS-01.C3.AVAILABILITY NOT_ASSESSABLE | CS-15.C1 |
| `OBS_30_CNT_SOCIAL_CIRCLE` | predictor | CS-02.C1.OUTCOME SIGNAL_NOT_EXCLUDED; CS-02.C1.AVAILABILITY NOT_ASSESSABLE | CS-15.C1 |
| `DEF_30_CNT_SOCIAL_CIRCLE` | predictor | CS-02.C2.OUTCOME SIGNAL_NOT_EXCLUDED; CS-02.C2.AVAILABILITY NOT_ASSESSABLE | CS-15.C1 |
| `OBS_60_CNT_SOCIAL_CIRCLE` | predictor | CS-02.C3.OUTCOME SIGNAL_NOT_EXCLUDED; CS-02.C3.AVAILABILITY NOT_ASSESSABLE | CS-15.C1 |
| `DEF_60_CNT_SOCIAL_CIRCLE` | predictor | CS-02.C4.OUTCOME SIGNAL_NOT_EXCLUDED; CS-02.C4.AVAILABILITY NOT_ASSESSABLE | CS-15.C1 |
| `AMT_REQ_CREDIT_BUREAU_HOUR` | predictor | CS-03.C1.OUTCOME NOT_ASSESSABLE; CS-03.C1.AVAILABILITY NO_SIGNAL_OBSERVED | CS-15.C1 |
| `AMT_REQ_CREDIT_BUREAU_DAY` | predictor | CS-03.C2.OUTCOME NOT_ASSESSABLE; CS-03.C2.AVAILABILITY NO_SIGNAL_OBSERVED | CS-15.C1 |
| `AMT_REQ_CREDIT_BUREAU_WEEK` | predictor | CS-03.C3.OUTCOME NOT_ASSESSABLE; CS-03.C3.AVAILABILITY NO_SIGNAL_OBSERVED | CS-15.C1 |
| `AMT_REQ_CREDIT_BUREAU_MON` | predictor | CS-03.C4.OUTCOME NOT_ASSESSABLE; CS-03.C4.AVAILABILITY NO_SIGNAL_OBSERVED | CS-15.C1 |
| `AMT_REQ_CREDIT_BUREAU_QRT` | predictor | CS-03.C5.OUTCOME NOT_ASSESSABLE; CS-03.C5.AVAILABILITY NO_SIGNAL_OBSERVED | CS-15.C1 |
| `AMT_REQ_CREDIT_BUREAU_YEAR` | predictor | CS-03.C6.OUTCOME NOT_ASSESSABLE; CS-03.C6.AVAILABILITY NO_SIGNAL_OBSERVED | CS-15.C1 |

The other 106 predictors carry `NO LEAKAGE STATUS FROM STEP 1.7` with the block reference to the set-level assessment below.

## 6. Leakage provenance and audit records

Block-level assessment `CS-15.C1` over 120 columns: CS-15.C1.OUTCOME NOT_ASSESSABLE; CS-15.C1.AVAILABILITY NOT_ASSESSABLE. It is not split into per-feature statuses.

Coverage of the STEP 1.7 application assessments: 32 expected, 30 feature-level, 2 block-level, missing 0, duplicated 0.

| Audit record | Assessments | Decision reference |
|---|---|---|
| `EXT_SOURCE_1` | CS-01.C1.OUTCOME NOT_ASSESSABLE; CS-01.C1.AVAILABILITY NOT_ASSESSABLE | P7 (2026-10-01) |
| `EXT_SOURCE_2` | CS-01.C2.OUTCOME NOT_ASSESSABLE; CS-01.C2.AVAILABILITY NOT_ASSESSABLE | P7 (2026-10-01) |
| `EXT_SOURCE_3` | CS-01.C3.OUTCOME NOT_ASSESSABLE; CS-01.C3.AVAILABILITY NOT_ASSESSABLE | P7 (2026-10-01) |
| `OBS_30_CNT_SOCIAL_CIRCLE` | CS-02.C1.OUTCOME SIGNAL_NOT_EXCLUDED; CS-02.C1.AVAILABILITY NOT_ASSESSABLE | W7 (2026-10-01) |
| `DEF_30_CNT_SOCIAL_CIRCLE` | CS-02.C2.OUTCOME SIGNAL_NOT_EXCLUDED; CS-02.C2.AVAILABILITY NOT_ASSESSABLE | W7 (2026-10-01) |
| `OBS_60_CNT_SOCIAL_CIRCLE` | CS-02.C3.OUTCOME SIGNAL_NOT_EXCLUDED; CS-02.C3.AVAILABILITY NOT_ASSESSABLE | W7 (2026-10-01) |
| `DEF_60_CNT_SOCIAL_CIRCLE` | CS-02.C4.OUTCOME SIGNAL_NOT_EXCLUDED; CS-02.C4.AVAILABILITY NOT_ASSESSABLE | W7 (2026-10-01) |

Finding wording: STEP 1.7 statuses carried verbatim; no PHASE 2 verdict. Eligibility is decided at STEP 2.8 (DEC-054).

## 7. Preserved unresolved items

365243, XNA, Unknown, 0, -1 and missing values keep their values and their unresolved status; no meaning is assigned to them.

## 8. Limitations

- Different `SK_ID_CURR` values cannot be assumed to represent different real-world persons beyond what the available dataset evidence can establish; same-person leakage across `SK_ID_CURR` is not claimed to be solved.
- The fourteen-field contract schema has no clip field; no clip policy is instantiated here.
- The no-fit scan and the access scan are defense in depth: they detect named calls, imports and literals, not behaviour built at runtime by other means. The routing function hands Holdout rows to the caller-supplied build function; that function is reviewed code, and the scans do not prove what it does with them.
- No-fit scan findings: 0. Access-scan violations: 0.

## 9. Reproduction

From the project root, with the pinned environment:

```
.venv/bin/python scripts/clean_application.py build
.venv/bin/python scripts/clean_application.py validate
.venv/bin/python scripts/clean_application.py determinism
```

## 10. Provenance

Python 3.12.4 · pandas 2.2.3 · pyarrow 25.0.1 · numpy 2.5.3. Governance counts: DEC 57 · DEC-049+ 9 · `[CHƯA CHỐT]` 8.

| Pinned evidence | SHA-256 |
|---|---|
| `docs/evidence/01-khao-sat-application-train/evidence.json` | `6d62d55c56bedf37d5a7a5cc61f467abce9bbe8dd791953f76d1db119e6526d5` |
| `docs/evidence/05-temporal-semantics/evidence.json` | `6f5e4b271ef441ea3d1b6965fffcee1668bb8b2feca577757ed18d036f2d9983` |
| `docs/evidence/06-leakage-evidence/evidence.json` | `ecde38cc8b1578d894dc8b83a8c8e0e9fa5b2e9ba3ec50ca7ba58df18988be0d` |
| `docs/evidence/07-phase-1-handoff/evidence.json` | `bbf9a42cea7e13d2f3cf396135d8bc25bd4d51e5bcfbb060ec525a4a49da2b76` |
| `docs/evidence/08-input-staging/evidence.json` | `d8ce45e401931142080d2cbdfc9eb1e816a2ebce5e946c1a2a96a9fdf8d8668a` |
| `docs/evidence/09-holdout-seal/evidence.json` | `a08e2708d85a6d4fd1f81d7ab402eb8ee647c6eefa49441f1f79acd4d3973508` |
