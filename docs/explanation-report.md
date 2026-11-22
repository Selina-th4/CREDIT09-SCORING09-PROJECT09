# Explanation of the locked model (PHASE 5)

This report gives the published results of PHASE 5: how the locked credit-risk model reaches its predictions, at the level of the whole Development set and of single applications, and how its explanations compare with those of the WOE scorecard. Every number below was written by a script from run outputs whose SHA-256 values are recorded in the project's PHASE 5 contract; none was typed by hand. Values are aggregates or shares at four decimals; no count is published.

## 1. Model explained

The locked model of PHASE 4 is the XGBoost entry xgboost-T, refitted on all Development rows, composed with its Platt calibrator. The explanation covers the whole production path: the fitted preprocessing, the booster and the Platt line logit(p) = a · s + b, where s is the raw margin of the booster and a > 0.

## 2. Method

- **Explainer.** Path-dependent TreeSHAP on the raw margin, computed by XGBoost's own contribution output over the tree range of the refit; no background set.
- **Calibrated log-odds.** Each contribution is multiplied by a, and the base value is a · φ0 + b, so that the base value plus the contributions give the calibrated log-odds and every contribution keeps its sign.
- **Grouping.** The columns made from one source feature (one-hot levels, the indicator of a sentinel value) are summed into that feature before ranking and display.
- **End-to-end additivity.** For each explained row, R(x) is the absolute difference between the calibrated log-odds given by the unmodified PHASE 4 scoring function and the base value plus the grouped contributions. The gate passes when the largest R(x) over all Development rows is at most τ.
- **Reason codes.** The top 4 source features of a row by absolute contribution, each with its sign: a positive contribution raises the estimated risk of default, a negative one lowers it.
- **Labels.** Every feature is shown by its business label from `docs/business-labels.md`: the official description of the dataset (`official`) or a fixed template filled with official descriptions (`derived`). No bare column name is shown, with one exception: when two or more source features have the same official description, each of their `official` labels is that description followed by the suffix "(column <column name>)", as row OD-P5-11 of the PHASE 5 contract sets.
- **Comparison with the WOE scorecard.** The contribution of a feature in the WOE logistic regression is β_j · (WOE_j(x) − mean of WOE_j over the rows explained), its exact SHAP value for a linear model. The two models are compared on the source features they share by three descriptive measures: the Spearman rank correlation of global importance, the overlap of the top 4 reason codes and the agreement of signs.

## 3. Additivity check

Additivity gate: `max R ≤ τ: yes (τ = 0.001)`

τ = 0.001, set by the project owner from the floating-point floor of the correct path on synthetic models, before any run on Development rows.

## 4. Global importance

The 20 source features with the largest mean absolute contribution to the calibrated log-odds of default, over all Development rows. Ties are broken by the order of the labels document.

| Rank | Business label | Mark | Mean absolute contribution |
|---:|---|---|---:|
| 1 | Normalized score from external data source (column EXT_SOURCE_2) | official | 0.3091 |
| 2 | Normalized score from external data source (column EXT_SOURCE_3) | official | 0.2767 |
| 3 | Normalized score from external data source (column EXT_SOURCE_1) | official | 0.1547 |
| 4 | For consumer loans it is the price of the goods for which the loan is given | official | 0.1430 |
| 5 | Loan annuity | official | 0.1360 |
| 6 | Minimum over the client's previous credits of the per-previous credit minimum of: What the client actually paid on previous credit on this installment | derived | 0.1120 |
| 7 | Credit amount of the loan | official | 0.1116 |
| 8 | How many days before the application the person started current employment | official | 0.1079 |
| 9 | Average over the client's previous credits of the per-previous credit average of: Term of previous credit (can change over time) | derived | 0.0867 |
| 10 | Level of highest education the client achieved | official | 0.0759 |
| 11 | Client's age in days at the time of application | official | 0.0753 |
| 12 | Average over the client's Credit Bureau credits in currency 1 of: Current debt on Credit Bureau credit | derived | 0.0693 |
| 13 | Age of client's car | official | 0.0679 |
| 14 | What kind of occupation does the client have | official | 0.0571 |
| 15 | Average over the client's previous credits of the per-previous credit average of: What the client actually paid on previous credit on this installment | derived | 0.0558 |
| 16 | Average over the client's previous applications of: Term of previous credit at application of the previous application | derived | 0.0540 |
| 17 | Number of the client's previous applications where Contract status (approved, cancelled, ...) of previous application is refused | derived | 0.0539 |
| 18 | Family status of the client | official | 0.0539 |
| 19 | Maximum over the client's Credit Bureau credits of: Remaining duration of CB credit (in days) at the time of application in Home Credit | derived | 0.0511 |
| 20 | Maximum over the client's Credit Bureau credits of: How many days before current application did client apply for Credit Bureau credit | derived | 0.0480 |

The bar chart `explanation-report-global-top-m.svg` shows the same values by rank.

## 5. Three explained applications

Three Development rows chosen by a fixed rule: the rows whose calibrated probability of default is closest to the 10th, 50th and 90th percentiles of the calibrated probabilities. No identifier and no raw feature value is shown. Each example gives the base value, the top 4 contributions, the sum of all other contributions as one line, and the calibrated probability of default. Contributions are rounded to four decimals, while the direction is taken from the unrounded value, so a contribution shown as 0.0000 still carries the direction of its unrounded value.

### Example 1 (near the 10th percentile)

Base value (calibrated log-odds): **-2.4383**

| Rank | Business label | Direction | Contribution |
|---:|---|---|---:|
| 1 | Normalized score from external data source (column EXT_SOURCE_3) | lowers risk | -0.3649 |
| 2 | Normalized score from external data source (column EXT_SOURCE_2) | lowers risk | -0.3129 |
| 3 | Minimum over the client's previous credits of the per-previous credit minimum of: What the client actually paid on previous credit on this installment | lowers risk | -0.2147 |
| 4 | Identification if loan is cash or revolving | lowers risk | -0.1930 |
| — | All other features | — | -0.7394 |

Calibrated probability of default: **0.0139**

### Example 2 (near the 50th percentile)

Base value (calibrated log-odds): **-2.4383**

| Rank | Business label | Direction | Contribution |
|---:|---|---|---:|
| 1 | Minimum over the client's previous credits of the per-previous credit minimum of: What the client actually paid on previous credit on this installment | lowers risk | -0.2306 |
| 2 | Normalized score from external data source (column EXT_SOURCE_2) | lowers risk | -0.1644 |
| 3 | Average over the client's previous credits of the per-previous credit average of: What the client actually paid on previous credit on this installment | lowers risk | -0.1121 |
| 4 | Average over the client's previous credits of the per-previous credit average of: Term of previous credit (can change over time) | lowers risk | -0.1064 |
| — | All other features | — | 0.0682 |

Calibrated probability of default: **0.0482**

### Example 3 (near the 90th percentile)

Base value (calibrated log-odds): **-2.4383**

| Rank | Business label | Direction | Contribution |
|---:|---|---|---:|
| 1 | Normalized score from external data source (column EXT_SOURCE_3) | raises risk | 0.5670 |
| 2 | Normalized score from external data source (column EXT_SOURCE_2) | raises risk | 0.3021 |
| 3 | Client's age in days at the time of application | lowers risk | -0.2664 |
| 4 | Number of the client's previous applications where Detailed product combination of the previous application is cash street low | lowers risk | -0.1807 |
| — | All other features | — | 0.5697 |

Calibrated probability of default: **0.1905**

## 6. SHAP explanations versus the WOE scorecard

| Measure | Value |
|---|---:|
| Share of the locked model's source features also used by the scorecard | 1.0000 |
| Spearman rank correlation of global importance, shared features | 0.7167 |
| Average share of the top 4 reason codes of one model found in the top 4 of the other | 0.4660 |
| Average share of shared features with the same non-zero sign | 0.6372 |
| Share of rows left out of the sign agreement (no shared feature non-zero in both) | 0.0000 |

The measures describe agreement only. No hypothesis test is made and neither explanation is called more correct. The difference between the two is one of kind: the scorecard is transparent by design, since its points are read directly from its coefficients and WOE bins, while the booster needs a post-hoc explanation whose faithfulness is shown here by the additivity check.

## 7. Limitations

- The explanations are in-sample: the refit was trained on the rows it explains, so they describe the model function, not how it generalises.
- Path-dependent TreeSHAP shares credit among correlated features according to the training cover of the trees.
- Derived labels are composed from official descriptions, not official themselves.
- The SHAP and WOE contributions come from different models with different feature sets.
- The example rows are chosen by the in-sample calibrated probability of the refit, which can be more confident than the out-of-fold scale; the probability shown is in-sample.
- Ties among local reason codes follow the column order of the refit, taken as the order of the feature-name record.
- The rounding of score points is left to PHASE 6.

## 8. Provenance

Runs `step52-additivity-01`, `step52-global-01`, `step52-local-01` and `step52-comparison-01`, at code commit 49cf51891c3358417affc948b99b9ce6b944042c, on all Development rows; run-manifest SHA-256 values in row OD-P5-14 of the PHASE 5 contract. The test split opened in PHASE 4 was not read. This text was generated by the publish script of STEP 5.3 from those hash-checked files.
