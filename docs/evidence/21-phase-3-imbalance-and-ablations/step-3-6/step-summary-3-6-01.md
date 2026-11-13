# Summary of STEP 3.6

## Configuration runs

- run step36-a-01: configuration A; status completed; models scored 5 of 5
- run step36-b-01: configuration B; status completed; models scored 5 of 5
- run step36-c-01: configuration C; status completed; models scored 5 of 5
- run step36-x-01: configuration X; status completed; models scored 5 of 5

## Comparisons

- CMP-15 (EXT), model lr_woe, T against X: contribution observed
- CMP-16 (EXT), model lr, T against X: contribution observed
- CMP-17 (EXT), model rf, T against X: contribution observed
- CMP-18 (EXT), model xgboost, T against X: contribution observed
- CMP-19 (EXT), model lightgbm, T against X: contribution observed
- CMP-20 (TAB), model lr_woe, B against A: no difference shown
- CMP-21 (TAB), model lr_woe, C against A: contribution observed
- CMP-22 (TAB), model lr_woe, T against A: contribution observed
- CMP-23 (TAB), model lr, B against A: no difference shown
- CMP-24 (TAB), model lr, C against A: contribution observed
- CMP-25 (TAB), model lr, T against A: contribution observed
- CMP-26 (TAB), model rf, B against A: lower
- CMP-27 (TAB), model rf, C against A: contribution observed
- CMP-28 (TAB), model rf, T against A: contribution observed
- CMP-29 (TAB), model xgboost, B against A: no difference shown
- CMP-30 (TAB), model xgboost, C against A: contribution observed
- CMP-31 (TAB), model xgboost, T against A: contribution observed
- CMP-32 (TAB), model lightgbm, B against A: no difference shown
- CMP-33 (TAB), model lightgbm, C against A: contribution observed
- CMP-34 (TAB), model lightgbm, T against A: contribution observed

Readings state an association between a predictor set and the fold results, not a cause.

No metric value, difference or SD appears in this report.
