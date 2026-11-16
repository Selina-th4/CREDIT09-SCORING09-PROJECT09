# Comparisons of STEP 3.7

- protocol version 11; protocol SHA-256 1ad2c828ba87615a5291a39f866d2150ad8d5c9ccc4e29abd25ec94eebce8ec5

## Comparisons

- CMP-01 (TUNE), model lr_woe, T against U: no difference shown
- CMP-02 (TUNE), model lr, T against U: improvement
- CMP-03 (TUNE), model rf, T against U: improvement
- CMP-04 (TUNE), model xgboost, T against U: improvement
- CMP-05 (TUNE), model lightgbm, T against U: improvement
- CMP-35 (XMOD), model lr against model lr_woe, both T: improvement
- CMP-36 (XMOD), model rf against model lr_woe, both T: lower
- CMP-37 (XMOD), model xgboost against model lr_woe, both T: improvement
- CMP-38 (XMOD), model lightgbm against model lr_woe, both T: improvement

## Rankings and fold stability

### Configuration U

- models ranked: 5 of 5
- rank 1: model lightgbm; fold ranks 1, 1, 1, 1, 1
- rank 2: model lr; fold ranks 2, 3, 2, 2, 3
- rank 3: model xgboost; fold ranks 3, 2, 3, 3, 2
- rank 4: model lr_woe; fold ranks 4, 4, 4, 4, 4
- rank 5: model rf; fold ranks 5, 5, 5, 5, 5

### Configuration T

- models ranked: 5 of 5
- rank 1: model xgboost; fold ranks 1, 1, 1, 1, 1
- rank 2: model lightgbm; fold ranks 2, 2, 2, 2, 2
- rank 3: model lr; fold ranks 3, 3, 3, 3, 3
- rank 4: model lr_woe; fold ranks 4, 4, 4, 4, 4
- rank 5: model rf; fold ranks 5, 5, 5, 5, 5
- beside the order: CMP-35, model lr: improvement
- beside the order: CMP-36, model rf: lower
- beside the order: CMP-37, model xgboost: improvement
- beside the order: CMP-38, model lightgbm: improvement

### Configuration CW

- models ranked: 5 of 5
- rank 1: model xgboost; fold ranks 1, 1, 1, 1, 2
- rank 2: model lightgbm; fold ranks 2, 2, 2, 2, 1
- rank 3: model lr; fold ranks 3, 3, 3, 3, 3
- rank 4: model lr_woe; fold ranks 4, 5, 4, 5, 5
- rank 5: model rf; fold ranks 5, 4, 5, 4, 4

### Configuration OS

- models ranked: 2 of 2
- rank 1: model xgboost; fold ranks 2, 1, 1, 1, 1
- rank 2: model lightgbm; fold ranks 1, 2, 2, 2, 2

### Configuration US

- models ranked: 2 of 2
- rank 1: model xgboost; fold ranks 1, 1, 1, 1, 1
- rank 2: model lightgbm; fold ranks 2, 2, 2, 2, 2

### Configuration X

- models ranked: 5 of 5
- rank 1: model xgboost; fold ranks 1, 1, 1, 1, 1
- rank 2: model lightgbm; fold ranks 2, 2, 2, 2, 2
- rank 3: model lr; fold ranks 3, 3, 3, 3, 3
- rank 4: model lr_woe; fold ranks 4, 4, 4, 4, 4
- rank 5: model rf; fold ranks 5, 5, 5, 5, 5

### Configuration A

- models ranked: 5 of 5
- rank 1: model xgboost; fold ranks 1, 1, 1, 1, 2
- rank 2: model lightgbm; fold ranks 2, 2, 2, 2, 1
- rank 3: model lr; fold ranks 3, 3, 3, 3, 3
- rank 4: model lr_woe; fold ranks 4, 4, 4, 4, 4
- rank 5: model rf; fold ranks 5, 5, 5, 5, 5

### Configuration B

- models ranked: 5 of 5
- rank 1: model xgboost; fold ranks 1, 1, 1, 1, 2
- rank 2: model lightgbm; fold ranks 2, 2, 2, 2, 1
- rank 3: model lr; fold ranks 3, 3, 3, 3, 3
- rank 4: model lr_woe; fold ranks 4, 4, 4, 4, 4
- rank 5: model rf; fold ranks 5, 5, 5, 5, 5

### Configuration C

- models ranked: 5 of 5
- rank 1: model xgboost; fold ranks 1, 1, 1, 1, 1
- rank 2: model lightgbm; fold ranks 2, 2, 2, 2, 2
- rank 3: model lr; fold ranks 3, 3, 3, 3, 3
- rank 4: model lr_woe; fold ranks 4, 4, 4, 4, 4
- rank 5: model rf; fold ranks 5, 5, 5, 5, 5

No ranking or stability statement selects, carries or rejects a model.
No metric value, difference or SD appears in this report.
