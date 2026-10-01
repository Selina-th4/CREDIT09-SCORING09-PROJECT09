# Development/Holdout split and Holdout seal

**Verdict: PASS**

`data/interim/application_train.parquet` → one stratified 80% / 20% split by `SK_ID_CURR` → 5 stratified folds on Development → sealed Holdout membership. No feature is built and no statistic beyond the split counts is computed.

## 1. Source and integrity

| Check | Value |
|---|---|
| Source SHA-256 (NEW) | `eaad092c6c7e5fd4c66fc62dd1511001741397848a1994825dc633fd39f74b15` |
| Source SHA-256 in the staging evidence (REUSED) | `eaad092c6c7e5fd4c66fc62dd1511001741397848a1994825dc633fd39f74b15` |
| Raw CSV SHA-256 (REUSED) | `52e96b895b1112e1c853f670e58372719c8441c5ed1c57ac2f7fad559d784f5f` |
| Columns read | `SK_ID_CURR`, `TARGET` |
| Rows (NEW) / expected (REUSED) | 307,511 / 307,511 |
| Distinct `SK_ID_CURR` · null IDs | 307,511 · 0 |
| `TARGET` values · nulls | [0, 1] · 0 |
| Class counts 0 / 1 (NEW) | 282,686 / 24,825 |
| Class counts 0 / 1 (PHASE 1, REUSED) | 282,686 / 24,825 |
| Raw integrity problems before / after | 0 / 0 |
| Raw SHA-256 unchanged | yes |

## 2. Split parameters

| Parameter | Value |
|---|---|
| `fold_function` | `sklearn.model_selection.StratifiedKFold` |
| `holdout_ratio` | `0.2` |
| `n_folds` | `5` |
| `ordering` | `SK_ID_CURR ascending` |
| `seed` | `42` |
| `shuffle` | `True` |
| `source` | `src/config.py` |
| `split_function` | `sklearn.model_selection.train_test_split` |
| `stratify` | `TARGET` |

## 3. Membership

| Partition | Rows | Class 0 | Class 1 | Class-count provenance |
|---|---:|---:|---:|---|
| Development | 246,008 | 226,148 | 19,860 | NEW |
| Holdout | 61,503 | 56,538 | 4,965 | DERIVED — split-integrity evidence |

Expected sizes (DERIVED): Holdout 61,503, Development 246,008, fold sizes 49,201 or 49,202.

| Check | Value |
|---|---|
| `overlap` | 0 |
| `union_equals_source` | True |
| `missing` | 0 |
| `extra` | 0 |
| `duplicates_development` | 0 |
| `duplicates_holdout` | 0 |

| Membership text | SHA-256 |
|---|---|
| `development_ids` | `fb728b110eed2e031af6efb04337343d326b91b6d841fbb1b646b9a406869266` |
| `fold_assignment` | `398609295b9fda58fc24f480f0020afc87262685dc8f1e04018ec710ddfca239` |
| `holdout_ids` | `4203a275c90edd44bc1581fe1caa883270c0cfbf453a349f804a15e3131a0c3e` |

## 4. Folds

| Fold | Rows | Class 0 | Class 1 |
|---:|---:|---:|---:|
| 0 | 49,202 | 45,230 | 3,972 |
| 1 | 49,202 | 45,230 | 3,972 |
| 2 | 49,202 | 45,230 | 3,972 |
| 3 | 49,201 | 45,229 | 3,972 |
| 4 | 49,201 | 45,229 | 3,972 |

Development IDs without a fold: 0. Development IDs listed more than once: 0. No Holdout ID is part of fold assignment.

## 5. Seal

| Artifact | SHA-256 |
|---|---|
| `artifacts/splits.json` | `524b713a924adbb40cec66338edd035ca099a889db7e08824f5340226ef57f6f` |
| `data/sealed/holdout_ids.parquet` — file bytes | `77f9c7c38cae643abdaf827aeb73b4eb7dc601f1abffc87aad49bc6b96f0562b` |
| `data/sealed/holdout_ids.parquet` — content (ascending IDs) | `4203a275c90edd44bc1581fe1caa883270c0cfbf453a349f804a15e3131a0c3e` |

The Holdout file holds 61,503 rows and the columns `SK_ID_CURR`; it holds no `TARGET`. Neither artifact is committed; both are pinned here.

## 6. Unlock log

`docs/evidence/09-holdout-seal/unlock_log.json` — SHA-256 `0c16a6e89b6a4a50443896430f0c2f19ce4602cbadb511d6bf4dc8dc0678beba`, state `{
 "events": [],
 "unlock_count": 0
}`.

## 7. Access boundary and scan

Scope: `src/`, `scripts/`, `tests/`. Owners of the sealed paths: `src/pipeline/splits.py`, `tests/test_holdout_seal.py`. Allowed literal: `data/sealed` in `scripts/prepare_inputs.py`, `data/sealed exists` in `scripts/prepare_inputs.py`.

Access violations: 0. Scope-scan violations: 0.

Governance counts: DEC 57 · DEC-049+ 9 · `[CHƯA CHỐT]` 8.

## 8. Limitations

- Different `SK_ID_CURR` values cannot be assumed to represent different real-world persons beyond what the available dataset evidence can establish; same-person leakage across `SK_ID_CURR` is not claimed to be solved.
- The seal is a procedural governance seal, not encryption: `TARGET` of every Holdout customer remains in the raw source and the staged Parquet file. The seal makes any use of the Holdout detectable through the access-controlled loader, the committed unlock log, the recorded hashes and the static access scan.
- Holdout class counts are derived as source minus Development. They are split-integrity evidence only, not an analytical statistic for any model decision.
- The static access scan is defense in depth, not proof: it detects literal sealed paths (any case, text or bytes) and any reference to the gated loader, unlock and path names, including aliased imports, but it cannot detect a path built at runtime by other means.

## 9. Reproduction

From the project root, with the pinned environment:

```
.venv/bin/python scripts/split_holdout.py build
.venv/bin/python scripts/split_holdout.py validate
.venv/bin/python scripts/split_holdout.py determinism
```

A rebuild never replaces the stored membership: a different membership stops the build.

## 10. Provenance

Python 3.12.4 · pandas 2.2.3 · pyarrow 25.0.1 · numpy 2.5.3 · scikit-learn 1.9.0.

| Pinned evidence | SHA-256 |
|---|---|
| `docs/evidence/01-khao-sat-application-train/evidence.json` | `6d62d55c56bedf37d5a7a5cc61f467abce9bbe8dd791953f76d1db119e6526d5` |
| `docs/evidence/07-phase-1-handoff/evidence.json` | `bbf9a42cea7e13d2f3cf396135d8bc25bd4d51e5bcfbb060ec525a4a49da2b76` |
| `docs/evidence/08-input-staging/evidence.json` | `d8ce45e401931142080d2cbdfc9eb1e816a2ebce5e946c1a2a96a9fdf8d8668a` |
