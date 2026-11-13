# Summary of STEP 3.5

## Configuration runs

- run step35-us-01: configuration US; status completed; models scored 2 of 2
- run step35-os-01: configuration OS; status completed; models scored 2 of 2
- run step35-cw-01: configuration CW; status completed; models scored 5 of 5

## Comparisons

- CMP-06 (IMB), model lr_woe, CW against T: no difference shown
- CMP-07 (IMB), model lr, CW against T: no difference shown
- CMP-08 (IMB), model rf, CW against T: improvement
- CMP-09 (IMB), model xgboost, CW against T: no difference shown
- CMP-10 (IMB), model xgboost, OS against T: lower
- CMP-11 (IMB), model xgboost, US against T: lower
- CMP-12 (IMB), model lightgbm, CW against T: improvement
- CMP-13 (IMB), model lightgbm, OS against T: no difference shown
- CMP-14 (IMB), model lightgbm, US against T: lower

## TB1 and R-B

- model lightgbm: TB1 CW; R-B outcome one alternative kept, CW
- model lr: TB1 keep T; R-B outcome baseline T kept
- model lr_woe: TB1 keep T; R-B outcome baseline T kept
- model rf: TB1 CW; R-B outcome one alternative kept, CW
- model xgboost: TB1 keep T; R-B outcome baseline T kept

No metric value, difference or SD appears in this report.
