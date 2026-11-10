# Tuned main run report

- source manifest SHA-256 (tuned main run): 85a61a0eaa95ffc713d7338ba20914bcffcc388a96a1568e50cb37c55dc11da3
- run identifier: step34-tmain-01
- halted: no
- storage check: empty
- identifier check: equal
- split-file check: equal
- feature-table check: equal
- feature-identifier check: equal

- manifest state: final
- stop reasons: none
- approval code: OD-P3-150
- study run: step34-study-01
- run-end record: present, no stop
- marker of a blocked scoring command: absent

## Fold-jobs

- configuration job, model lr_woe, fold 0: status completed; stop reasons none
- configuration job, model lr_woe, fold 1: status completed; stop reasons none
- configuration job, model lr_woe, fold 2: status completed; stop reasons none
- configuration job, model lr_woe, fold 3: status completed; stop reasons none
- configuration job, model lr_woe, fold 4: status completed; stop reasons none
- configuration job, model lr, fold 0: status completed; stop reasons none
- configuration job, model lr, fold 1: status completed; stop reasons none
- configuration job, model lr, fold 2: status completed; stop reasons none
- configuration job, model lr, fold 3: status completed; stop reasons none
- configuration job, model lr, fold 4: status completed; stop reasons none
- configuration job, model rf, fold 0: status completed; stop reasons none
- configuration job, model rf, fold 1: status completed; stop reasons none
- configuration job, model rf, fold 2: status completed; stop reasons none
- configuration job, model rf, fold 3: status completed; stop reasons none
- configuration job, model rf, fold 4: status completed; stop reasons none
- configuration job, model xgboost, fold 0: status completed; stop reasons none
- configuration job, model xgboost, fold 1: status completed; stop reasons none
- configuration job, model xgboost, fold 2: status completed; stop reasons none
- configuration job, model xgboost, fold 3: status completed; stop reasons none
- configuration job, model xgboost, fold 4: status completed; stop reasons none
- configuration job, model lightgbm, fold 0: status completed; stop reasons none
- configuration job, model lightgbm, fold 1: status completed; stop reasons none
- configuration job, model lightgbm, fold 2: status completed; stop reasons none
- configuration job, model lightgbm, fold 3: status completed; stop reasons none
- configuration job, model lightgbm, fold 4: status completed; stop reasons none

## Comparison with the trial selected

- model lr_woe: WITHIN-TOLERANCE
- model lr: WITHIN-TOLERANCE
- model rf: WITHIN-TOLERANCE
- model xgboost: WITHIN-TOLERANCE
- model lightgbm: WITHIN-TOLERANCE

## Scoring

- model lr_woe: scored; dec060_status not-flagged
- model lr: scored; dec060_status not-flagged
- model rf: scored; dec060_status not-flagged
- model xgboost: scored; dec060_status not-flagged
- model lightgbm: scored; dec060_status not-flagged

## LR predictors all one or entirely missing

- model lr, fold 4, predictor FLAG_MOBIL, case two, all one: accepted by OD-P3-148

No metric value appears in this report.
