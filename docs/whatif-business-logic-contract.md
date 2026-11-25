# What-if business-logic contract

**Status:** PHASE 7 business-logic contract of the What-if feature. Every cell value below is taken by script from the committed tokens of rows OD-P7-5 and OD-P7-6 of the PHASE 7 execution contract (commit bd30d43); none is typed. Rules come from the PHASE 7 protocol version 2 (row OD-P7-4). The score and the limit are simulated values, never an official score, a credit policy or an offer. A What-if result is a model response, not a cause, and it recommends no action.

## 1. Purpose

What-if lets a credit officer try a hypothetical change of an application and see how the simulated score, risk grade and limit respond, inside fixed safe bounds. The engine is `src/explain/whatif.py`; it reaches the score, the grade and the limit only through `src.scoring.assessment.assess`, the one scoring path of PHASE 6. The run command `src/pipeline/whatif_runs.py` reads the What-if cells from the configuration only after comparing them with their committed tokens.

## 2. Fields

| Class | Fields | Editable | Code when edited |
|---|---|---|---|
| 1 | the key and the label | no | `field-not-a-predictor` |
| 2 | the fairness-only columns, excluded from the predictors | no | `field-not-a-predictor` |
| 3 | every predictor of the bureau, bureau balance, previous application, instalment, POS and card blocks, with their has-history and missing flags | no | `field-not-editable` |
| 4 | every derived or engineered predictor | no | `field-not-editable` |
| 5 | external scores, age and other personal attributes, region ratings, document and contact flags, building statistics | no | `field-not-editable` |
| 6 | `AMT_CREDIT` and `AMT_GOODS_PRICE`, shown for comparison only | no | `field-not-editable` |
| editable | AMT_INCOME_TOTAL, AMT_ANNUITY (cell W-1) | yes | the per-field checks of section 4 |

Any other name gets `field-unknown`. The income field is both a model input and the limit input of `assess`: one edited income value is used for both. The credit amount and the goods price stay those of the base row, so a scenario never changes the loan amount.

## 3. Cells

| Cell | Content | Value |
|---|---|---|
| W-1 | editable fields | AMT_INCOME_TOTAL, AMT_ANNUITY |
| W-3 | integer rule, per editable field | False, False |
| W-3 | sign rule, per editable field | positive, positive |
| W-5 | allowed levels | NONE |
| W-4 rule | lower and upper quantile levels | 0.05, 0.95 |
| W-4 rule | significant digits | 3 |
| W-4 rule | quantile definition (numpy method name) | linear |
| W-2 rule | lower and upper factors | 2, 2 |
| W-2 rule | significant digits | 3 |
| W-6 | cross-field warning rules | annuity-above-credit |
| W-6 | fields of `annuity-above-credit` (edited, base) | AMT_ANNUITY, AMT_CREDIT |
| W-8 | row-choice run | step73-whatif-check-01 |
| W-8 | percentiles of the calibrated PD | 10.0, 50.0, 90.0 |
| W-8 | interpolation, tie rule, eligible rows | linear; first-in-split-record-order; identity-edit-passes-the-field-checks |

**Rule of W-4 (warning range).** For each editable field, the closed interval from the quantile at the lower level to the quantile at the upper level of that field on its non-missing Development values, by the quantile definition above, the lower end rounded down and the upper end rounded up to the number of significant digits. A value inside W-2 and outside W-4 is accepted with the warning `value-outside-warning-range`; a value at an end of W-4 does not warn.

**Rule of W-2 (hard range).** For each editable field, the closed interval from the lower end of W-4 divided by the lower factor to the upper end of W-4 multiplied by the upper factor, rounded outward to the same number of significant digits. It guards against typing errors: a value outside it is refused, even a true one.

**Ends, from the W-4 run step73-whatif-ranges-01:**

| Field | Interval | Lower end | Upper end |
|---|---|---|---|
| `AMT_INCOME_TOTAL` | W-4, warning | 67500 | 338000 |
| `AMT_INCOME_TOTAL` | W-2, hard | 33700 | 676000 |
| `AMT_ANNUITY` | W-4, warning | 9000 | 53400 |
| `AMT_ANNUITY` | W-2, hard | 4500 | 107000 |

Only the ends given by the rules are published. The run printed no row value, no unrounded quantile, no count and no other statistic. A published end is a rounded value; it can coincide with a quantile already on the rounding grid or with a value some rows hold, and this is not a disclosure of a row.

**Codes (cell W-7).** Refusals, in their fixed order: scenario-malformed, field-unknown, field-duplicated, field-not-a-predictor, field-not-editable, value-type-malformed, value-not-finite, value-not-integer, value-sign-not-allowed, value-missing-not-allowed, value-below-hard-range, value-above-hard-range, level-not-allowed, base-row-malformed, predictor-column-missing, base-row-not-development, residual-above-tau, production-value-not-finite, model-not-loaded-through-the-locked-loader. Warnings, in their fixed order: value-outside-warning-range, value-beyond-model-clip, cross-field-annuity-above-credit, score-clipped, limit-excluded, no-change. The run command refuses with `engine-codes-differ-from-W-7` when the codes of the engine differ from these lists.

## 4. Checks and codes

A scenario is a list of (field name, value) pairs on one base row. An entry not built by the locked loader is refused with `model-not-loaded-through-the-locked-loader` alone, side `base`, before any other check. Otherwise the input refusals are returned together, in this order: `scenario-malformed` alone if the list itself is malformed; then `field-duplicated` for each name given more than once, at its first place (`field-duplicated` is read as a scenario code of protocol section 7); then one code per field in request order, a repeated name being checked at its first place only; then the base-row codes. A refused input is not evaluated; evaluation refusals, base side then scenario side, come only when the input passes. Warnings are computed only when nothing is refused and come in this order: for each accepted field in request order, `value-outside-warning-range` then `value-beyond-model-clip`; the cross-field warnings; `no-change`; `score-clipped` for the base, then for the scenario; `limit-excluded`. The fixed order of section 3 is the order of the lists of cell W-7, not the order in which warnings are returned.

Per editable numeric field the checks run in the chain type, finite, integer, sign, missing, range; the first failed step gives the code and stops the steps after it for that field. A missing value (None or NaN) goes straight to the missing step.

| Refusal code | When | Side tag |
|---|---|---|
| `scenario-malformed` | the edits are not a list or tuple of (name, value) pairs with a string name | none |
| `field-unknown` | the name is neither a predictor nor a non-predictor column | none |
| `field-duplicated` | the name is given more than once | none |
| `field-not-a-predictor` | the key, the label or a fairness-only column (classes 1 and 2) | none |
| `field-not-editable` | a predictor outside W-1 (classes 3 to 6) | none |
| `value-type-malformed` | a bool or a non-number for a numeric field; a non-string for a level field | none |
| `value-not-finite` | positive or negative infinity | none |
| `value-not-integer` | a non-integer value for an integer field; not reachable under W-3 | none |
| `value-sign-not-allowed` | a value that is not greater than zero | none |
| `value-missing-not-allowed` | None or NaN as an edit; a base value that is missing may be edited to a value | none |
| `value-below-hard-range` | below the lower end of W-2 | none |
| `value-above-hard-range` | above the upper end of W-2 | none |
| `level-not-allowed` | a level outside W-5; not reachable, no editable field has levels | none |
| `base-row-malformed` | the base is not a table of exactly one row | none |
| `predictor-column-missing` | the base lacks a predictor column, the income field or the base field of a cross-field rule | none |
| `base-row-not-development` | reserved in W-7 and in the engine list; emitted by no PHASE 7 code. The engine does not check that a base row is a Development row. The run command reads base rows only from the Development identifiers, through the Development-only guard of PHASE 5 called with the Development set itself, so no other row reaches the engine on that path; the guard's own refusal `request-outside-development` applies to a request outside Development and is shown by PHASE 5 tests. How the API reports a non-Development base is a PHASE 8 decision | none |
| `residual-above-tau` | the additivity residual of the explanation is above τ (row OD-P5-16) | `base` or `scenario` |
| `production-value-not-finite` | reserved in W-7; emitted by no What-if code and named by no PHASE 7 test; carried unchanged, with its side tag, if the explanation layer raises it | `base` or `scenario` |
| `model-not-loaded-through-the-locked-loader` | the entry was not loaded by the locked loader | `base` |

Every refusal reason of `assess` and of the explanation is also carried unchanged, with its side tag.

| Warning code | When | Side tag |
|---|---|---|
| `value-outside-warning-range` | an accepted value inside W-2 and outside W-4 | none |
| `value-beyond-model-clip` | an accepted value outside the clip bounds of the fitted preprocessing; not reachable, the tree branch has no clipper (record W-9) | none |
| `cross-field-annuity-above-credit` | the edited `AMT_ANNUITY` is greater than the `AMT_CREDIT` of the base row; for the credit officer to check, never a refusal | none |
| `score-clipped` | the shown score of that side is clipped | `base` or `scenario` |
| `limit-excluded` | the limit of either side is excluded; the limit change is then empty | none |
| `no-change` | every accepted edit equals its base value, including an empty edit list | none |

## 5. Scenario row

The application block of the feature table is an identity copy of the application columns, and the feature table is a key-aligned concatenation of seven blocks with no computation. The scenario row is the base row restricted to the predictor columns, the income field and the cross-field base fields, with the edited identity predictors replaced. A guard (`editable_guard`) checks that every editable field is an identity predictor of the application block and that no predictor is derived from it. Model-side derived columns are recomputed by the fitted transform of the locked refit inside the explanation and the calibrated prediction.

## 6. One scoring path

The base row and the scenario row pass through the same calls, each side by its own calls: `explain_rows` with τ of row OD-P5-16; `reason_codes` with k = 4 in the order of the feature-name record; `assess` with the PHASE 6 cells and cut points, read after their token checks. `whatif.py` imports neither `score`, `grades` nor `limit` and holds no log, exponent or scorecard arithmetic. The points of each edited field, also outside the top four, come from a separate `assess` call whose chosen list holds only that field.

## 7. Result

`run_scenario` returns `status` (`refused` or `evaluated`), `refusals`, `warnings`, the evaluations of both sides and `difference`. Each code is a record with `code`, `field` and `side`.

| Difference field | Meaning |
|---|---|
| `simulated` | always true |
| `statement` | the text "simulated model response, not a cause" |
| `base`, `scenario` | per side: `score` (unclipped), `shown_score`, `decimals`, `clipped`, `approximate`, `grade`, `limit`, `limit_excluded`, `reason_codes` (each `feature`, `direction`, `points`) |
| `score_change` | scenario unclipped score minus base unclipped score |
| `shown_score_change` | scenario shown score minus base shown score |
| `grade_changed` | whether the grade differs |
| `limit_change` | scenario limit minus base limit; empty when a limit is excluded |
| `reason_codes` | features `added`, `removed` and `kept` among the top four |
| `edited_field_points` | per edited field, its points on each side and their change, also outside the top four |

## 8. Invariants

- The identity scenario, each editable field set to its own base value and evaluated by its own calls, equals the base on every output field.
- The base equals `assess` called directly on the same row.
- One edited income value feeds both the model and the limit.
- The grade is taken on the unclipped score.
- A residual above τ refuses; reason codes come from the locked entry only.
- The engine is pure: no file, network or print; the same inputs give the same outputs.
- Every What-if cell lives in the PHASE 7 block of the configuration and is compared with its committed token before use.

## 9. Check run

The check run step73-whatif-check-01 compared, on each Development row chosen by cell W-8, the What-if base with the PHASE 6 composition called outside the engine, and the identity scenario with the base. Every line was equal: `equal 3 of 3`, where 3 is a design count of cell W-8, not a count of the data. The run read no label. Nothing else from it is published.

## 10. Limitations

- A scenario is a model response, not a cause; no action is recommended.
- A scenario near the bounds may lie outside the support of the training data; the warning range flags it but does not make the answer reliable.
- The ends of W-4 come from the Development rows field by field: a scenario inside W-4 for each field may combine an income and an annuity seen together on no row.
- A parameter of the rules informed by the PHASE 1 survey reflects the whole application table, before the split, so also rows of the split opened in PHASE 4, which PHASE 7 never reads; no metric, gate or model depends on the bounds.
- W-2 is a typing-error guard: a true value beyond it is refused, not only warned.
- The base of a Development row is in-sample for the refit.
- A scenario may be refused when its additivity residual exceeds τ; the share of such refusals is not measured.
- The percentiles of the check-run row choice describe the eligible Development rows (both editable fields present, positive and inside W-2), not every Development row.
- The rule `annuity-above-income` is not enabled: the period of `AMT_INCOME_TOTAL` and `AMT_ANNUITY` is not documented. A debt-service-to-income warning, possibly with a living-cost item for a residual-income view, is future work.
- The effect of the edited income on groups is left to the fairness audit.
- `base-row-not-development` is emitted by no PHASE 7 code and `production-value-not-finite` is named by no PHASE 7 test; both are carried to PHASE 8.
- Everything is simulated, not an official score, a policy or an offer; DEC-029 and the same-person limitation are carried.

## 11. Sources

PHASE 7 protocol version 2 (row OD-P7-4); PHASE 7 execution contract rows OD-P7-5 (cells W-1, W-3, W-5 to W-7 and the rule parameters) and OD-P7-6 (the ends of W-2 and W-4 and cell W-8), commit bd30d43; `src/explain/whatif.py` and `src/pipeline/whatif_runs.py` at commit 450862b.
