# PHASE 3, STEP 3.5 and STEP 3.6: Imbalance variants and ablations

STEP 3.5 and STEP 3.6 run under one shared contract and protocol version 10. One chain of seven fits, US, OS, CW, A, B, C and X, each its own run with its own token row (OD-P3-161 to OD-P3-167), reused the parameters of T of STEP 3.4, with no retuning. STEP 3.5 was scored and compared first; the Owner granted G-35 at 23:44 on 2026-11-12; then STEP 3.6 was scored and compared. Evidence: `docs/evidence/21-phase-3-imbalance-and-ablations/step-3-5/` and `step-3-6/`.

## STEP 3.5: imbalance variants

### D35-1 Purpose

STEP 3.5 compares class weighting (CW), oversampling (OS) and undersampling (US), each at 1:4, with T, at T's parameters: CW on the five models, OS and US on the two boosters.

### D35-2 Method

- One configuration run per variant, approved by its own token row and checked by the launcher before any fold-job and by the scorer before any metric (protocol §11.3).
- CW weights come from the counts of the outer fold-train; OS and US resample the inner-fit part for the inner fit and the whole outer fold-train for the refit; early stopping uses the untouched inner validation; the outer validation is never resampled (protocol §8).
- The scorer's separate command scores each model per outer fold with ROC-AUC, Brier score and log loss (protocol §11.3, §13).
- CMP-06 to CMP-14 compare each variant with T on the same folds by the rule of protocol §14; TB1 and R-B follow protocol §15.

### D35-3 Runs and gates

Runs `step35-us-01`, `step35-os-01` and `step35-cw-01`, at the code commit `6c194b5b5389564bca4ae1227751ae4238051e92`; G-R at about 20:40 or 20:41 on 2026-11-12, M10 and M11 PASS, G-35 at 23:44. Evidence E35-2 and E35-3.

### D35-4 Results

- Every run completed and every model was scored, with `dec060_status` not-flagged (E35-4).
- Readings of CMP-06 to CMP-14 (E35-8): "improvement" for CW on `rf` and on `lightgbm`; "lower" for OS and US on `xgboost` and for US on `lightgbm`; "no difference shown" for the other four.
- TB1: CW for `rf` and `lightgbm`, T kept for `lr_woe`, `lr` and `xgboost`; R-B keeps one alternative, CW, for `rf` and `lightgbm`, and the baseline T for the other three.
- The values of the comparisons and the per-fold metrics are in E35-8 and E35-9, every cell published by the Owner's decision at AG-3. Every reading is a tuned-CV reading, optimistic and descriptive. The multiplicity illustration of protocol §16 is printed beside the table of E35-8.

### D35-5 Reproducibility

LightGBM on fold 0 was refitted once in the OS run and once in the US run; both re-runs were `WITHIN-TOLERANCE` of slot S8, recorded in the run manifest before scoring (E35-5). A STEP 3.5 design check, not a conclusion about the five model families.

### D35-6 Limitations

Evidence E35-12: L-1 T's parameters, no retuning; L-2 the RF T from a budget-limited study; L-3 one re-run fold; L-4 tuned-CV optimism; L-5 the limitation of OD-P3-128; L-6 the LightGBM leaf constraint under CW; L-7 the outcome word `WITHIN-TOLERANCE` does not tell an exact repeat from a difference within the tolerance; L-8 a recorded deviation of a test check; L-10 the review observations, in three groups: L-10a limits of the tests, L-10b code and operation, L-10c the output review.

### D35-7 Decisions

OD-P3-161 to OD-P3-163 in the PHASE 3 plan; the `OD356-n` rows of the shared contract §V.

### D35-8 For the thesis

The evidence a committee would see: one token row per run and the checks that refuse a run without it; the weights and sampling records, each naming its partition; the OS and US re-runs within the tolerance, made before scoring; the readings, TB1 and R-B; the limitations.

## STEP 3.6: ablations

### D36-1 Purpose

STEP 3.6 runs the predictor sets X (D without three named predictors), A, B and C on the five models, with no weighting, at T's parameters, and reads each set against its reference in association wording only.

### D36-2 Method

- The four predictor lists were built once by the Owner from the frozen contract and configuration file D (OD356-11, OD356-15), each named in the launch command with its SHA-256 (E36-6).
- A1 and A2 are written for X only (E36-6b).
- CMP-15 to CMP-19 read D against X; CMP-20 to CMP-34 read B, C and D against A, by the rule of protocol §14.

### D36-3 Runs and gates

Runs `step36-a-01`, `step36-b-01`, `step36-c-01` and `step36-x-01`, in the same chain and at the same commit; scored after G-35; M12 PASS. Evidence E36-2 and E36-3.

### D36-4 Results

- Every run completed and every model was scored, with `dec060_status` not-flagged (E36-4).
- D against X (CMP-15 to CMP-19): the reading "contribution observed" for each of the five models, an association within these folds, the parameters of T and these predictor lists.
- C against A and D against A: "contribution observed" for each of the five models.
- B against A: "no difference shown" for `lr_woe`, `lr`, `xgboost` and `lightgbm`, and "lower" for `rf`.
- Each reading is an association within these folds, the parameters of T and these predictor lists, not a cause; the values are in E36-8 and E36-9; the multiplicity illustration of protocol §16 is printed beside the table of E36-8.

### D36-5 Reproducibility

No registered re-run in STEP 3.6; each launch checked its inputs and the SHA-256 of its predictor list before its first fold-job (E36-5).

### D36-6 Limitations

Evidence E36-12: L-2 the RF T from a budget-limited study; L-4 tuned-CV optimism, T's parameters selected on D; L-5 the limitation of OD-P3-128; L-9 associations, not a cause; L-10 the review observations, in three groups: L-10a limits of the tests, L-10b code and operation, L-10c the output review.

### D36-7 Decisions

OD-P3-164 to OD-P3-167 in the PHASE 3 plan; the `OD356-n` rows of the shared contract §V.

### D36-8 For the thesis

The evidence a committee would see: the predictor-list builder and the SHA-256 of its four files; the readings in association wording; every configuration reported with its status.
