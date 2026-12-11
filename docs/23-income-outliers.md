# Extreme values of the declared income

This document was made after the model and its results were finished. It changes nothing in the data, the features, the model, the score, the grades or the limits, and it proposes no change.

## 1. Question

How large is the share of applications with an unusually high declared income (`AMT_INCOME_TOTAL`), and what does the pipeline do with such values?

The survey of the application table lists its anomalies without correcting, clipping, imputing or removing any of them (`docs/01-khao-sat-application-train.md`, section G), and lists the five highest distinct values of each numeric column without a rule that flags them (the same document, appendix P2b). It gives no share of outliers for the income. This document adds that share.

## 2. Definition

| Item | Definition |
|---|---|
| Rows | the Development rows of the feature table, one row for each application; no row of the test split |
| Quartiles | the first and the third quartile of the non-missing incomes of these rows, by linear interpolation between the sorted values |
| Interquartile range | the third quartile less the first quartile |
| Upper fence | the third quartile plus 1.5 times, or plus 3 times, the interquartile range |
| Above the fence | an income strictly higher than the fence; an income equal to the fence is not above it |
| Denominator of the two fence shares | the rows with an income |
| Denominator of the missing share | all Development rows |

The factors 1.5 and 3 are conventional fences of exploratory analysis. They are not a rule of this project and no threshold of the project depends on them.

## 3. Result

The shares come from one run of `scripts/measure_income_outliers.py` at commit `ac04ab3150b2b0c8408f18554985a76bb1503bbf`, with four decimals. The script reads the feature table only when its SHA-256 equals the value in the committed intake evidence (`docs/evidence/17-phase-3-intake/evidence.json`) and when its rows are exactly the members of the Development part.

| Measure | Share |
|---|---|
| Rows with an income above the upper fence at 1.5 times the interquartile range | `0.0457` |
| Rows with an income above the upper fence at 3 times the interquartile range | `0.0098` |
| Development rows with a missing income | `0.0000` |

Amounts, quartiles, fences and numbers of rows are not published here.

## 4. What the pipeline does with such values

**Building the feature table.** The application block selects its columns and sorts the rows by the key (`src/features/application.py`, lines 16 to 25), and its contract entry names the transform of every column as `identity` (line 52). The assembly joins the blocks by position after a key check, with no computation on any value (`src/features/assemble.py`, line 16). Neither step changes an income. Between the raw file and the block, staging and typing keep every numeric value, checked bit for bit against a correctly rounded parse of the raw text (`docs/08-input-staging.md`, line 88), and the block is built by selection and sorting only and keeps every value and every missing value (`docs/10-application-block.md`, line 5).

**Steps that all preprocessing branches share.** An infinite value stops the run (`src/models/pipeline_common.py`, lines 68 to 75). The only value that is replaced by a missing value is the sentinel of `DAYS_EMPLOYED` (lines 82 to 90). Clipping applies to three predictors from the credit bureau and not to the income (lines 31 to 35).

| Branch | Treatment of an extreme income | Source |
|---|---|---|
| Tree branch, for the forest and the boosters, the final model among them | passed through unchanged; a missing income stays missing | `src/models/pipeline_onehot.py`, lines 149 to 151 |
| Linear branch, for logistic regression | not clipped; a missing income is replaced by the median of the training rows and, when the training rows hold a missing income, marked by an indicator; then the column is standardised with the mean and the standard deviation of the training rows, which extreme values affect | `src/models/pipeline_onehot.py`, lines 86 to 88, 139 to 148 |
| WOE branch, for the scorecard | put into quantile bins of the training rows, so an extreme income gets the same value as every other income of the last bin, also when it lies above the training range; missing incomes have their own bin when the training rows hold one | `src/models/pipeline_woe.py`, lines 157 to 175 and 221 to 238 |

No branch has a rule for an outlier of the income: none is flagged, capped or removed.

## 5. Limits

- The shares describe the Development rows only. They say nothing about the test split or about later applications.
- A value above a fence is unusual within these rows. It is not shown to be an error, and whether any such income is true is not determined.
- When a distribution has a long right tail, an upper fence also marks ordinary high values. No other definition of an outlier was tried.
- How the extreme incomes shaped the fitted models or their measures was not tested. No model was fitted without them.
- The quartiles are computed on all Development rows together. The preprocessing of the models is fitted on the training rows of each fold, so its bins and medians are other values.
