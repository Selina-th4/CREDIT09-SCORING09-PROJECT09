# What-if demo-fixture spec

**Status:** PHASE 7 demo-fixture spec of the What-if feature, for the PHASE 8 API oracle and the PHASE 9 interface states. Every profile here is synthetic. Every edit value is built by script only from committed cells (rows OD-P7-5 and OD-P7-6 of the PHASE 7 execution contract, commit bd30d43); none is typed. The expected codes are those of the What-if business-logic contract (`docs/whatif-business-logic-contract.md`). The model's outputs on these profiles (score, grade, limit, reason codes) are not given here: they are produced in PHASE 8. Every output is simulated, never an official score, and a scenario is a model response, not a cause.

## 1. Synthetic base profiles

Each base profile is one synthetic row holding every predictor column of the locked refit, the income field and `AMT_CREDIT`. Its other predictors are built in PHASE 8 from the feature contract; only the conditions below are fixed here.

| Profile | Condition |
|---|---|
| B-1 | `AMT_INCOME_TOTAL` and `AMT_ANNUITY` present and inside their W-4 interval; `AMT_CREDIT` not below the upper end of W-2 of `AMT_ANNUITY`, so no edit of this spec raises the cross-field warning on B-1; each of `AMT_INCOME_TOTAL` and `AMT_ANNUITY` differs from every value of section 2 for its field, so that only F-01 and F-02 give `no-change` |
| B-2 | as B-1, except `AMT_CREDIT` below the midpoint of W-4 of `AMT_ANNUITY` |
| B-3 | as B-1, except `AMT_INCOME_TOTAL` missing |
| B-4 | B-1 without one predictor column |
| B-5 | two rows of B-1 given as one base |

## 2. Edit values

Each value is a form of committed cells, materialised by script:

| Form | Built as |
|---|---|
| W4 lower, W4 upper | an end of W-4 |
| W2 lower, W2 upper | an end of W-2 |
| W4 mid | the midpoint of W-4 |
| low gap mid | the midpoint between the lower end of W-2 and the lower end of W-4 |
| high gap mid | the midpoint between the upper end of W-4 and the upper end of W-2 |
| below W2 | the lower end of W-2 divided by the lower factor of W-2 |
| above W2 | the upper end of W-2 multiplied by the upper factor of W-2 |
| negative | minus the lower end of W-4 |

Values, `AMT_INCOME_TOTAL`:

| Form | Value |
|---|---|
| W4 lower | 67500 |
| W4 upper | 338000 |
| W2 lower | 33700 |
| W2 upper | 676000 |
| W4 mid | 202750 |
| low gap mid | 50600 |
| high gap mid | 507000 |
| below W2 | 16850 |
| above W2 | 1352000 |
| negative | -67500 |

Values, `AMT_ANNUITY`:

| Form | Value |
|---|---|
| W4 lower | 9000 |
| W4 upper | 53400 |
| W2 lower | 4500 |
| W2 upper | 107000 |
| W4 mid | 31200 |
| low gap mid | 6750 |
| high gap mid | 80200 |
| below W2 | 2250 |
| above W2 | 214000 |
| negative | -9000 |

## 3. Scenarios and expected codes

Status `evaluated` means the model outputs exist; their values and any `score-clipped` or `limit-excluded` warning come from the PHASE 8 oracle. The codes listed are those the input checks give. "income" is `AMT_INCOME_TOTAL`, "annuity" is `AMT_ANNUITY`.

| ID | Base | Edits | Status | Expected codes (field) | PHASE 9 state |
|---|---|---|---|---|---|
| F-01 | B-1 | income and annuity each set to its own base value | evaluated | `no-change` | evaluated, no change |
| F-02 | B-1 | empty list | evaluated | `no-change` | evaluated, no change |
| F-03 | B-1 | income = W4 mid | evaluated | none | evaluated |
| F-04 | B-1 | income = W4 lower | evaluated | none | evaluated |
| F-05 | B-1 | income = W4 upper | evaluated | none | evaluated |
| F-06 | B-1 | income = W2 lower | evaluated | `value-outside-warning-range` (income) | evaluated with warning |
| F-07 | B-1 | income = W2 upper | evaluated | `value-outside-warning-range` (income) | evaluated with warning |
| F-08 | B-1 | income = low gap mid | evaluated | `value-outside-warning-range` (income) | evaluated with warning |
| F-09 | B-1 | income = high gap mid | evaluated | `value-outside-warning-range` (income) | evaluated with warning |
| F-10 | B-1 | income = below W2 | refused | `value-below-hard-range` (income) | refused |
| F-11 | B-1 | income = above W2 | refused | `value-above-hard-range` (income) | refused |
| F-12 | B-1 | annuity = W4 mid | evaluated | none | evaluated |
| F-13 | B-1 | annuity = W4 lower | evaluated | none | evaluated |
| F-14 | B-1 | annuity = W4 upper | evaluated | none | evaluated |
| F-15 | B-1 | annuity = W2 lower | evaluated | `value-outside-warning-range` (annuity) | evaluated with warning |
| F-16 | B-1 | annuity = W2 upper | evaluated | `value-outside-warning-range` (annuity) | evaluated with warning |
| F-17 | B-1 | annuity = low gap mid | evaluated | `value-outside-warning-range` (annuity) | evaluated with warning |
| F-18 | B-1 | annuity = high gap mid | evaluated | `value-outside-warning-range` (annuity) | evaluated with warning |
| F-19 | B-1 | annuity = below W2 | refused | `value-below-hard-range` (annuity) | refused |
| F-20 | B-1 | annuity = above W2 | refused | `value-above-hard-range` (annuity) | refused |
| F-21 | B-1 | annuity = 0 | refused | `value-sign-not-allowed` (annuity) | refused |
| F-22 | B-1 | annuity = negative | refused | `value-sign-not-allowed` (annuity) | refused |
| F-23 | B-1 | annuity = NaN | refused | `value-missing-not-allowed` (annuity) | refused |
| F-24 | B-1 | annuity = None | refused | `value-missing-not-allowed` (annuity) | refused |
| F-25 | B-1 | annuity = positive infinity | refused | `value-not-finite` (annuity) | refused |
| F-26 | B-1 | annuity = True | refused | `value-type-malformed` (annuity) | refused |
| F-27 | B-1 | annuity = the string "W4 mid" | refused | `value-type-malformed` (annuity) | refused |
| F-28 | B-1 | the key column = income W4 mid | refused | `field-not-a-predictor` (key) | refused |
| F-29 | B-1 | the label column = 0 | refused | `field-not-a-predictor` (label) | refused |
| F-30 | B-1 | a fairness-only column = the string "F" | refused | `field-not-a-predictor` (that column) | refused |
| F-31 | B-1 | `AMT_CREDIT` = income W4 mid | refused | `field-not-editable` (`AMT_CREDIT`) | refused |
| F-32 | B-1 | `AMT_GOODS_PRICE` = income W4 mid | refused | `field-not-editable` (`AMT_GOODS_PRICE`) | refused |
| F-33 | B-1 | a predictor of the bureau block = 0 | refused | `field-not-editable` (that predictor) | refused |
| F-34 | B-1 | `NOT_A_COLUMN` = 0 | refused | `field-unknown` (`NOT_A_COLUMN`) | refused |
| F-35 | B-1 | income = W4 mid, then income = W4 upper | refused | `field-duplicated` (income) | refused |
| F-36 | B-1 | a mapping instead of a list of pairs | refused | `scenario-malformed` | refused |
| F-37 | B-1 | `AMT_CREDIT` = income W4 mid, income = 0, annuity = above W2 | refused | `field-not-editable` (`AMT_CREDIT`), `value-sign-not-allowed` (income), `value-above-hard-range` (annuity), in this order | refused, every reason shown |
| F-38 | B-2 | annuity = W4 mid | evaluated | `cross-field-annuity-above-credit` (annuity) | evaluated with warning |
| F-39 | B-3 | income = W4 mid | evaluated | none | evaluated |
| F-40 | B-3 | income and annuity each set to its own base value | refused | `value-missing-not-allowed` (income) | refused |
| F-41 | B-4 | income = W4 mid | refused | `predictor-column-missing` (the dropped column) | refused |
| F-42 | B-5 | income = W4 mid | refused | `base-row-malformed` | refused |

The names of the key column, the label column, a fairness-only column and a bureau predictor are taken in PHASE 8 from the configuration and the feature contract.

## 4. Codes left to the PHASE 8 oracle

`score-clipped`, `limit-excluded`, `residual-above-tau`, `production-value-not-finite`, `model-not-loaded-through-the-locked-loader` and every reason of `assess` depend on the model or the entry; PHASE 8 sets their expectations on synthetic profiles. `base-row-not-development` is reserved and emitted by no PHASE 7 code: the engine has no Development check, and the run command reads Development rows only. Its mapping in the API and its test are PHASE 8 decisions.

## 5. Codes not reachable under the committed cells

`value-not-integer` (W-3 has no integer rule), `level-not-allowed` (no editable field has levels, W-5) and `value-beyond-model-clip` (no clipper on the tree branch, record W-9) are shown by tests on synthetic cells only; no fixture reaches them.
