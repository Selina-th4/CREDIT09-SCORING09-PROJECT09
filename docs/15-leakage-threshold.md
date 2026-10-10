# Fixed diagnostic baseline for the leakage-warning threshold

**Verdict: PASS** · package state FINAL · leakage-warning trigger `mean_5fold_development_roc_auc >= 0.90` (`CP4-2026-10-09/leakage-warning-trigger`)

LightGBM is selected solely as the fixed diagnostic baseline for STEP 2.8 threshold-warning evidence. This does not constitute model preference, performance ranking, or PHASE 3 model selection.

baseline AUC is not a PHASE 3 comparison point. Development only; no tuning, model comparison, model selection, ablation, SHAP, feature ranking or calibration; not a final model.

## 1. B4 configuration

Reference `CP3-2026-10-05/B4` · seed 42 · 5 existing folds · early stopping none · class-imbalance handling none.

| Parameter | Value | Resolved in the booster |
|---|---|---|
| `boosting_type` | `gbdt` | `boosting: gbdt` |
| `class_weight` | `None` | checked on the model |
| `colsample_bytree` | `1.0` | `feature_fraction: 1` |
| `deterministic` | `True` | `deterministic: 1` |
| `force_row_wise` | `True` | `force_row_wise: 1` |
| `is_unbalance` | `False` | `is_unbalance: 0` |
| `learning_rate` | `0.1` | `learning_rate: 0.1` |
| `max_depth` | `-1` | `max_depth: -1` |
| `min_child_samples` | `20` | `min_data_in_leaf: 20` |
| `min_child_weight` | `0.001` | `min_sum_hessian_in_leaf: 0.001` |
| `min_split_gain` | `0.0` | `min_gain_to_split: 0` |
| `n_estimators` | `100` | `num_iterations: 100` |
| `num_leaves` | `31` | `num_leaves: 31` |
| `num_threads` | `1` | `num_threads: 1` |
| `objective` | `binary` | `objective: binary` |
| `random_state` | `42` | `seed: 42` |
| `reg_alpha` | `0.0` | `lambda_l1: 0` |
| `reg_lambda` | `0.0` | `lambda_l2: 0` |
| `subsample` | `1.0` | `bagging_fraction: 1` |
| `subsample_for_bin` | `200000` | `bin_construct_sample_cnt: 200000` |
| `subsample_freq` | `0` | `bagging_freq: 0` |
| `verbose` | `-1` | `verbosity: -1` |

Resolved parameters equal B4 in every fold: True.

## 2. Preprocessing

- missing: normalized to NaN; its own category when present in fold-train.
- native_categorical: not used.
- numeric: 488 source features passed through: no imputation, scaling or clipping; 365243 untreated.
- string: 15 source features: one-hot encoder fitted inside each fold-train.
- unknown: handle_unknown=ignore: every one-hot column of the feature is 0.

## 3. Source features

503 source features (ELIGIBLE 460 · ELIGIBLE_WITH_AUDIT 43); numeric 488, string 15. Excluded INELIGIBLE: `BUR_DAYS_CREDIT_UPDATE_MAX`, `BUR_DAYS_CREDIT_UPDATE_MEAN`, `BUR_DAYS_CREDIT_UPDATE_MIN`.

| Fold | One-hot columns | Mapping SHA-256 |
|---:|---:|---|
| 0 | 143 | `739099019e89e914…` |
| 1 | 142 | `529f7ece1a0309ef…` |
| 2 | 143 | `739099019e89e914…` |
| 3 | 143 | `739099019e89e914…` |
| 4 | 143 | `739099019e89e914…` |

## 4. ROC-AUC (Development, out of fold)

| Fold | AUC |
|---:|---:|
| 0 | 0.776462 |
| 1 | 0.775413 |
| 2 | 0.778164 |
| 3 | 0.777563 |
| 4 | 0.778808 |

Mean 0.777282 · standard deviation (ddof=1) 0.001356 · pooled OOF 0.777279.

- fold: `AUC_k = roc_auc_score(y[fold == k], oof[fold == k]) for k = 0..4`
- mean: `mean = (1 / 5) * sum(AUC_k)`
- pooled: `pooled = roc_auc_score(y, oof) over every Development row`
- std: `std = sqrt(sum((AUC_k - mean)^2) / (5 - 1)), ddof=1`

## 5. OOF identity

- OOF SHA-256 `8182f31095a6942d62ffad56f1d9a8d3b93f5d56dfb1eaa2bebacb858a96e0f0`; ids `754108e4a763b6746cd410a1a5914ead8988df60f052e2494a6e9ec32b236abf`; folds `37d16d6b703e759d757c411336565bf39108839ccec1666b021172ac4c1d7222`; splits `524b713a924adbb40cec66338edd035ca099a889db7e08824f5340226ef57f6f`; fold order 0, 1, 2, 3, 4.
- Rows in the order of data/processed/feature_table.parquet (SK_ID_CURR ascending), Development members only; value predict_proba(X)[:, 1] of the model fitted while the row's fold was held out, not rounded; IEEE-754 float64 little-endian (<f8), contiguous, no header, no separator; SHA-256 hex. ids_sha256 and folds_sha256 hash int64 little-endian (<i8) in the same order.

## 6. Boundaries

- comparison: baseline AUC is not a PHASE 3 comparison point.
- holdout: no Holdout row, identifier or statistic is read; unlock_count stays 0.
- scope: Development only; no tuning, model comparison, model selection, ablation, SHAP, feature ranking or calibration; not a final model.
- threshold: no threshold is chosen here; the rule and value are decided at CP4.

## 7. Leakage-warning trigger (CP4)

Rule `mean_5fold_development_roc_auc >= 0.90`: mean ROC-AUC over the five existing Stratified CV folds on Development, project-specific investigation trigger. Owner reference `CP4-2026-10-09/leakage-warning-trigger`, decided 2026-10-09; DEC number `DEC-060`.

- An activated trigger means an investigation is required, not that leakage is confirmed.
- A value below 0.90 does not establish that leakage is absent.
- The trigger applies only to the mean ROC-AUC of the existing Development five-fold protocol.
- No Holdout data, prediction, metric or sealed content sets, validates, adjusts or justifies the trigger.
- It is not a model-selection criterion, an operational decision cutoff, a tuning objective or a PASS/FAIL model-performance gate.
- It is not changed after model results are inspected.
- 0.90 is an Owner-selected internal governance rule; the project evidence does not establish it as empirically optimal or externally mandated, and it is neither a regulatory threshold nor an industry benchmark.
- The baseline values are observations, not PHASE 3 floors or selection requirements, and give the 0.90 trigger no statistical validity.

Diagnostic baseline: mean 0.777282, trigger activated False (an observation of the diagnostic baseline; a trigger not activated does not establish that leakage is absent).

Superseded proposals, kept unchanged in their source:

- CV AUC above 0.82 read as leakage — docs/khao-sat-chi-so-credit-scoring.md §5.3 and §8 item 2 (proposal document, left unchanged).
- Holdout AUC of at least 0.75 as a minimum PASS gate — docs/khao-sat-chi-so-credit-scoring.md §5.3 (proposal document, left unchanged).

Resources: wall 69.7 s · peak RSS 8.59 GB (measured by the main-tree build; copied by the determinism builds).

Environment: architecture arm64 · lightgbm 4.7.0 · numpy 2.5.3 · os macOS-27.0.1-arm64-arm-64bit · pandas 2.2.3 · python 3.12.4 · scikit-learn 1.9.0.

STEP 1.8 checkpoint recorded: True (implementation regressions 0; governance (59, 11, 8); 110 dependency files).

R1 recorded: tally (0, 6, 8, 5, 0) at governance (59, 11, 8).

R4 recorded: tally (0, 11, 8, 1, 36) at governance (60, 12, 7).
