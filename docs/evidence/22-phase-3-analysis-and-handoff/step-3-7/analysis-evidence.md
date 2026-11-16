# Evidence 22, STEP 3.7: analysis

## E37-1 Scope

STEP 3.7 runs two commands launched by the Owner on the merged code, at the code commit `50da7b74203732623fe322ad0a0490bc34c37c04`, under protocol version 11 (file SHA-256 `1ad2c828ba87615a5291a39f866d2150ad8d5c9ccc4e29abd25ec94eebce8ec5`): the comparison command for STEP 3.7, which reads the scores files of U, T, CW, OS, US, X, A, B and C, and the UD-58 analysis command, which reads the records and artifacts of the T run and the X run. Neither fits, refits or re-runs anything (protocol §20; contract §A items 1.1, 1.2 and 3).

## E37-2 Approvals

| Item | State |
|---|---|
| Token | none for the two commands (Q-18 (a); protocol §20); the controls that replace it: one completed run per command, every run in an `OD378-n` row, every input checked against pin file 1 and every output against pin file 2 |
| G-R | granted by the Owner at 00:18 on 2026-11-16 (the run proof accepted, M8, the seal checks, M9) |
| Run rows | OD378-9 (the comparison command), OD378-10 (the UD-58 command), OD378-11 (pin file 2) |
| M10 | PASS: the comparison directory and the UD-58 directory present, each holding its output file only; every comparison and UD-58 analysis with its status; the two runs in the rows OD378-9 and OD378-10; pin file 2 in the row OD378-11 (contract §D) |
| M11 | PASS: S37-b complete, its initial review and its re-check 1, with no open MATERIAL or rule-4 finding |
| G-37 | granted with the docs commit of STEP 3.7, in the order of contract §C |

## E37-3 Runs

| Command | Number | Directory | Outcome | Row |
|---|---|---|---|---|
| comparison command, step 3.7 | `01` | `artifacts/phase3/step-3-7/comparisons-01` | completed: `COMPARISONS 3.7: written`, exit 0, `comparisons.json` only | OD378-9 |
| UD-58 analysis command | `01` | `artifacts/phase3/step-3-7/ud58-01` | completed: `UD58: written`, exit 0, `ud58.json` only | OD378-10 |

No run of either command ended BLOCKED. No SHA-256 of a comparison results file or of a UD-58 output enters this evidence (T-1); pin file 2 holds them (E37-9).

## E37-4 Comparisons CMP-01 to CMP-05 and CMP-35 to CMP-38

The rule of protocol §14: Δₖ the AUC of the new configuration or model minus that of the reference on fold k; Δ̄ their mean; SD_B the sample SD of the five Δₖ; SD_A the sample SD of the reference's five fold AUCs; the reading "improvement" (TUNE, XMOD) when Δ̄ > SD_B, strictly, "lower" when Δ̄ < −SD_B, and "no difference shown" otherwise. The readings are printed by the report tool (R-37a); the values are written by the fill script.

| Comparison | Purpose | Model | New | Reference | Δ fold 0 | Δ fold 1 | Δ fold 2 | Δ fold 3 | Δ fold 4 | Δ̄ | SD_B | SD_A | Reading |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| CMP-01 | TUNE | LR + WOE | T | U | 0.0001 | 0.0002 | -0.0002 | 0.0003 | 0.0001 | 0.0001 | 0.0002 | 0.0025 | no difference shown |
| CMP-02 | TUNE | LR | T | U | 0.0004 | 0.0004 | 0.0001 | 0.0005 | 0.0003 | 0.0004 | 0.0002 | 0.0022 | improvement |
| CMP-03 | TUNE | RF | T | U | 0.0264 | 0.0265 | 0.0238 | 0.0250 | 0.0311 | 0.0266 | 0.0028 | 0.0038 | improvement |
| CMP-04 | TUNE | XGBoost | T | U | 0.0181 | 0.0182 | 0.0175 | 0.0170 | 0.0167 | 0.0175 | 0.0007 | 0.0006 | improvement |
| CMP-05 | TUNE | LightGBM | T | U | 0.0055 | 0.0081 | 0.0077 | 0.0052 | 0.0050 | 0.0063 | 0.0015 | 0.0014 | improvement |
| CMP-35 | XMOD | LR vs LR + WOE | LR, T | LR + WOE, T | 0.0049 | 0.0061 | 0.0076 | 0.0043 | 0.0063 | 0.0058 | 0.0013 | 0.0025 | improvement |
| CMP-36 | XMOD | RF vs LR + WOE | RF, T | LR + WOE, T | -0.0083 | -0.0044 | -0.0069 | -0.0036 | -0.0039 | -0.0054 | 0.0021 | 0.0025 | lower |
| CMP-37 | XMOD | XGBoost vs LR + WOE | XGBoost, T | LR + WOE, T | 0.0197 | 0.0249 | 0.0220 | 0.0206 | 0.0228 | 0.0220 | 0.0020 | 0.0025 | improvement |
| CMP-38 | XMOD | LightGBM vs LR + WOE | LightGBM, T | LR + WOE, T | 0.0175 | 0.0231 | 0.0201 | 0.0184 | 0.0220 | 0.0202 | 0.0024 | 0.0025 | improvement |

Every reading is a tuned-CV reading, optimistic and descriptive (protocol §14): T is the best of the trials evaluated on the same five folds.

A value printed as -0.0000 is negative and smaller in magnitude than half of the last decimal place.

## E37-5 The 38 comparisons with their status

| Comparison | Purpose | Model | New | Reference | Step | Status | Reading | Values |
|---|---|---|---|---|---|---|---|---|
| CMP-01 | TUNE | LR + WOE | T | U | 3.7 | reported (R-37a gives its reading) | no difference shown | E37-4 |
| CMP-02 | TUNE | LR | T | U | 3.7 | reported (R-37a gives its reading) | improvement | E37-4 |
| CMP-03 | TUNE | RF | T | U | 3.7 | reported (R-37a gives its reading) | improvement | E37-4 |
| CMP-04 | TUNE | XGBoost | T | U | 3.7 | reported (R-37a gives its reading) | improvement | E37-4 |
| CMP-05 | TUNE | LightGBM | T | U | 3.7 | reported (R-37a gives its reading) | improvement | E37-4 |
| CMP-06 | IMB | LR + WOE | CW | T | 3.5 | reported (evidence 21 gives its reading) | no difference shown | evidence 21, E35-8 |
| CMP-07 | IMB | LR | CW | T | 3.5 | reported (evidence 21 gives its reading) | no difference shown | evidence 21, E35-8 |
| CMP-08 | IMB | RF | CW | T | 3.5 | reported (evidence 21 gives its reading) | improvement | evidence 21, E35-8 |
| CMP-09 | IMB | XGBoost | CW | T | 3.5 | reported (evidence 21 gives its reading) | no difference shown | evidence 21, E35-8 |
| CMP-10 | IMB | XGBoost | OS | T | 3.5 | reported (evidence 21 gives its reading) | lower | evidence 21, E35-8 |
| CMP-11 | IMB | XGBoost | US | T | 3.5 | reported (evidence 21 gives its reading) | lower | evidence 21, E35-8 |
| CMP-12 | IMB | LightGBM | CW | T | 3.5 | reported (evidence 21 gives its reading) | improvement | evidence 21, E35-8 |
| CMP-13 | IMB | LightGBM | OS | T | 3.5 | reported (evidence 21 gives its reading) | no difference shown | evidence 21, E35-8 |
| CMP-14 | IMB | LightGBM | US | T | 3.5 | reported (evidence 21 gives its reading) | lower | evidence 21, E35-8 |
| CMP-15 | EXT | LR + WOE | D | X | 3.6 | reported (evidence 21 gives its reading) | contribution observed | evidence 21, E36-8 |
| CMP-16 | EXT | LR | D | X | 3.6 | reported (evidence 21 gives its reading) | contribution observed | evidence 21, E36-8 |
| CMP-17 | EXT | RF | D | X | 3.6 | reported (evidence 21 gives its reading) | contribution observed | evidence 21, E36-8 |
| CMP-18 | EXT | XGBoost | D | X | 3.6 | reported (evidence 21 gives its reading) | contribution observed | evidence 21, E36-8 |
| CMP-19 | EXT | LightGBM | D | X | 3.6 | reported (evidence 21 gives its reading) | contribution observed | evidence 21, E36-8 |
| CMP-20 | TAB | LR + WOE | B | A | 3.6 | reported (evidence 21 gives its reading) | no difference shown | evidence 21, E36-8 |
| CMP-21 | TAB | LR + WOE | C | A | 3.6 | reported (evidence 21 gives its reading) | contribution observed | evidence 21, E36-8 |
| CMP-22 | TAB | LR + WOE | D | A | 3.6 | reported (evidence 21 gives its reading) | contribution observed | evidence 21, E36-8 |
| CMP-23 | TAB | LR | B | A | 3.6 | reported (evidence 21 gives its reading) | no difference shown | evidence 21, E36-8 |
| CMP-24 | TAB | LR | C | A | 3.6 | reported (evidence 21 gives its reading) | contribution observed | evidence 21, E36-8 |
| CMP-25 | TAB | LR | D | A | 3.6 | reported (evidence 21 gives its reading) | contribution observed | evidence 21, E36-8 |
| CMP-26 | TAB | RF | B | A | 3.6 | reported (evidence 21 gives its reading) | lower | evidence 21, E36-8 |
| CMP-27 | TAB | RF | C | A | 3.6 | reported (evidence 21 gives its reading) | contribution observed | evidence 21, E36-8 |
| CMP-28 | TAB | RF | D | A | 3.6 | reported (evidence 21 gives its reading) | contribution observed | evidence 21, E36-8 |
| CMP-29 | TAB | XGBoost | B | A | 3.6 | reported (evidence 21 gives its reading) | no difference shown | evidence 21, E36-8 |
| CMP-30 | TAB | XGBoost | C | A | 3.6 | reported (evidence 21 gives its reading) | contribution observed | evidence 21, E36-8 |
| CMP-31 | TAB | XGBoost | D | A | 3.6 | reported (evidence 21 gives its reading) | contribution observed | evidence 21, E36-8 |
| CMP-32 | TAB | LightGBM | B | A | 3.6 | reported (evidence 21 gives its reading) | no difference shown | evidence 21, E36-8 |
| CMP-33 | TAB | LightGBM | C | A | 3.6 | reported (evidence 21 gives its reading) | contribution observed | evidence 21, E36-8 |
| CMP-34 | TAB | LightGBM | D | A | 3.6 | reported (evidence 21 gives its reading) | contribution observed | evidence 21, E36-8 |
| CMP-35 | XMOD | LR vs LR + WOE | LR, T | LR + WOE, T | 3.7 | reported (R-37a gives its reading) | improvement | E37-4 |
| CMP-36 | XMOD | RF vs LR + WOE | RF, T | LR + WOE, T | 3.7 | reported (R-37a gives its reading) | lower | E37-4 |
| CMP-37 | XMOD | XGBoost vs LR + WOE | XGBoost, T | LR + WOE, T | 3.7 | reported (R-37a gives its reading) | improvement | E37-4 |
| CMP-38 | XMOD | LightGBM vs LR + WOE | LightGBM, T | LR + WOE, T | 3.7 | reported (R-37a gives its reading) | improvement | E37-4 |

CMP-06 to CMP-34 were computed in STEP 3.5 and STEP 3.6 under protocol version 10 and are published in evidence 21, E35-8 and E36-8; their readings are given here in the words of evidence 21, and their values are not repeated (Q-G2 (a)). Evidence 21 has no status column; each of CMP-06 to CMP-34 has a reading there, and none is recorded as HELD or BLOCKED. In the column New, D is the predictor set of T (protocol §5.2, "T | tuned main run = D"; §14, CMP-15 "D (= T)"); evidence 21 writes T in the ten rows where this table writes D. CMP-01 to CMP-05 and CMP-35 to CMP-38 were computed in STEP 3.7 under protocol version 11, on results of versions 8 (U) and 9 (T), as OD-P3-170 states.

## E37-6 Per-fold ROC-AUC of every configuration and model

As the STEP 3.7 comparison command read them from the scores files (protocol §20); written by the fill script.

| Configuration | Model | Fold 0 | Fold 1 | Fold 2 | Fold 3 | Fold 4 |
|---|---|---|---|---|---|---|
| U | `lr_woe` | 0.7648 | 0.7587 | 0.7623 | 0.7634 | 0.7597 |
| U | `lr` | 0.7695 | 0.7647 | 0.7696 | 0.7673 | 0.7658 |
| U | `rf` | 0.7303 | 0.7281 | 0.7314 | 0.7350 | 0.7248 |
| U | `xgboost` | 0.7666 | 0.7658 | 0.7666 | 0.7672 | 0.7660 |
| U | `lightgbm` | 0.7770 | 0.7740 | 0.7746 | 0.7768 | 0.7768 |
| T | `lr_woe` | 0.7650 | 0.7590 | 0.7621 | 0.7636 | 0.7598 |
| T | `lr` | 0.7699 | 0.7651 | 0.7697 | 0.7679 | 0.7661 |
| T | `rf` | 0.7566 | 0.7546 | 0.7553 | 0.7600 | 0.7560 |
| T | `xgboost` | 0.7847 | 0.7839 | 0.7841 | 0.7843 | 0.7827 |
| T | `lightgbm` | 0.7825 | 0.7821 | 0.7823 | 0.7820 | 0.7818 |
| CW | `lr_woe` | 0.7650 | 0.7592 | 0.7621 | 0.7634 | 0.7601 |
| CW | `lr` | 0.7704 | 0.7658 | 0.7700 | 0.7677 | 0.7664 |
| CW | `rf` | 0.7606 | 0.7597 | 0.7602 | 0.7641 | 0.7608 |
| CW | `xgboost` | 0.7844 | 0.7824 | 0.7839 | 0.7857 | 0.7827 |
| CW | `lightgbm` | 0.7843 | 0.7822 | 0.7835 | 0.7825 | 0.7829 |
| OS | `xgboost` | 0.7827 | 0.7808 | 0.7822 | 0.7821 | 0.7821 |
| OS | `lightgbm` | 0.7837 | 0.7799 | 0.7820 | 0.7815 | 0.7817 |
| US | `xgboost` | 0.7838 | 0.7827 | 0.7825 | 0.7830 | 0.7814 |
| US | `lightgbm` | 0.7811 | 0.7814 | 0.7812 | 0.7808 | 0.7808 |
| X | `lr_woe` | 0.7326 | 0.7219 | 0.7329 | 0.7334 | 0.7277 |
| X | `lr` | 0.7351 | 0.7266 | 0.7410 | 0.7379 | 0.7316 |
| X | `rf` | 0.7196 | 0.7139 | 0.7248 | 0.7280 | 0.7188 |
| X | `xgboost` | 0.7588 | 0.7556 | 0.7605 | 0.7601 | 0.7558 |
| X | `lightgbm` | 0.7578 | 0.7519 | 0.7600 | 0.7588 | 0.7537 |
| A | `lr_woe` | 0.7601 | 0.7559 | 0.7591 | 0.7598 | 0.7572 |
| A | `lr` | 0.7657 | 0.7617 | 0.7666 | 0.7636 | 0.7630 |
| A | `rf` | 0.7540 | 0.7534 | 0.7524 | 0.7574 | 0.7529 |
| A | `xgboost` | 0.7815 | 0.7816 | 0.7818 | 0.7812 | 0.7790 |
| A | `lightgbm` | 0.7799 | 0.7789 | 0.7802 | 0.7806 | 0.7802 |
| B | `lr_woe` | 0.7601 | 0.7557 | 0.7589 | 0.7600 | 0.7571 |
| B | `lr` | 0.7656 | 0.7613 | 0.7665 | 0.7638 | 0.7631 |
| B | `rf` | 0.7528 | 0.7528 | 0.7521 | 0.7567 | 0.7524 |
| B | `xgboost` | 0.7811 | 0.7816 | 0.7830 | 0.7826 | 0.7797 |
| B | `lightgbm` | 0.7795 | 0.7795 | 0.7817 | 0.7798 | 0.7803 |
| C | `lr_woe` | 0.7649 | 0.7592 | 0.7625 | 0.7636 | 0.7599 |
| C | `lr` | 0.7701 | 0.7653 | 0.7699 | 0.7677 | 0.7660 |
| C | `rf` | 0.7566 | 0.7547 | 0.7559 | 0.7588 | 0.7551 |
| C | `xgboost` | 0.7841 | 0.7844 | 0.7846 | 0.7846 | 0.7816 |
| C | `lightgbm` | 0.7834 | 0.7823 | 0.7832 | 0.7819 | 0.7816 |

## E37-7 Rankings and fold stability

Within each configuration, the models with a usable `dec060_status` ranked by the unrounded mean of their five per-fold ROC-AUC values, equal values sharing the better rank; fold stability: the sample SD of the five values and the rank on each fold (protocol §20). The ranks and fold ranks are those of R-37a; the SDs are written by the fill script; the means are neither stored nor published (L37-7).

| Configuration | Models ranked | Rank | Model | Fold ranks | Fold SD |
|---|---|---|---|---|---|
| U | 5 of 5 | 1 | `lightgbm` | 1, 1, 1, 1, 1 | 0.0014 |
| U | 5 of 5 | 2 | `lr` | 2, 3, 2, 2, 3 | 0.0022 |
| U | 5 of 5 | 3 | `xgboost` | 3, 2, 3, 3, 2 | 0.0006 |
| U | 5 of 5 | 4 | `lr_woe` | 4, 4, 4, 4, 4 | 0.0025 |
| U | 5 of 5 | 5 | `rf` | 5, 5, 5, 5, 5 | 0.0038 |
| T | 5 of 5 | 1 | `xgboost` | 1, 1, 1, 1, 1 | 0.0008 |
| T | 5 of 5 | 2 | `lightgbm` | 2, 2, 2, 2, 2 | 0.0003 |
| T | 5 of 5 | 3 | `lr` | 3, 3, 3, 3, 3 | 0.0021 |
| T | 5 of 5 | 4 | `lr_woe` | 4, 4, 4, 4, 4 | 0.0025 |
| T | 5 of 5 | 5 | `rf` | 5, 5, 5, 5, 5 | 0.0021 |
| CW | 5 of 5 | 1 | `xgboost` | 1, 1, 1, 1, 2 | 0.0013 |
| CW | 5 of 5 | 2 | `lightgbm` | 2, 2, 2, 2, 1 | 0.0008 |
| CW | 5 of 5 | 3 | `lr` | 3, 3, 3, 3, 3 | 0.0021 |
| CW | 5 of 5 | 4 | `lr_woe` | 4, 5, 4, 5, 5 | 0.0024 |
| CW | 5 of 5 | 5 | `rf` | 5, 4, 5, 4, 4 | 0.0017 |
| OS | 2 of 2 | 1 | `xgboost` | 2, 1, 1, 1, 1 | 0.0007 |
| OS | 2 of 2 | 2 | `lightgbm` | 1, 2, 2, 2, 2 | 0.0013 |
| US | 2 of 2 | 1 | `xgboost` | 1, 1, 1, 1, 1 | 0.0009 |
| US | 2 of 2 | 2 | `lightgbm` | 2, 2, 2, 2, 2 | 0.0003 |
| X | 5 of 5 | 1 | `xgboost` | 1, 1, 1, 1, 1 | 0.0023 |
| X | 5 of 5 | 2 | `lightgbm` | 2, 2, 2, 2, 2 | 0.0034 |
| X | 5 of 5 | 3 | `lr` | 3, 3, 3, 3, 3 | 0.0056 |
| X | 5 of 5 | 4 | `lr_woe` | 4, 4, 4, 4, 4 | 0.0050 |
| X | 5 of 5 | 5 | `rf` | 5, 5, 5, 5, 5 | 0.0055 |
| A | 5 of 5 | 1 | `xgboost` | 1, 1, 1, 1, 2 | 0.0012 |
| A | 5 of 5 | 2 | `lightgbm` | 2, 2, 2, 2, 1 | 0.0006 |
| A | 5 of 5 | 3 | `lr` | 3, 3, 3, 3, 3 | 0.0020 |
| A | 5 of 5 | 4 | `lr_woe` | 4, 4, 4, 4, 4 | 0.0018 |
| A | 5 of 5 | 5 | `rf` | 5, 5, 5, 5, 5 | 0.0020 |
| B | 5 of 5 | 1 | `xgboost` | 1, 1, 1, 1, 2 | 0.0013 |
| B | 5 of 5 | 2 | `lightgbm` | 2, 2, 2, 2, 1 | 0.0009 |
| B | 5 of 5 | 3 | `lr` | 3, 3, 3, 3, 3 | 0.0021 |
| B | 5 of 5 | 4 | `lr_woe` | 4, 4, 4, 4, 4 | 0.0019 |
| B | 5 of 5 | 5 | `rf` | 5, 5, 5, 5, 5 | 0.0019 |
| C | 5 of 5 | 1 | `xgboost` | 1, 1, 1, 1, 1 | 0.0013 |
| C | 5 of 5 | 2 | `lightgbm` | 2, 2, 2, 2, 2 | 0.0008 |
| C | 5 of 5 | 3 | `lr` | 3, 3, 3, 3, 3 | 0.0022 |
| C | 5 of 5 | 4 | `lr_woe` | 4, 4, 4, 4, 4 | 0.0024 |
| C | 5 of 5 | 5 | `rf` | 5, 5, 5, 5, 5 | 0.0016 |

Beside the order of T, the readings of CMP-35 to CMP-38 (E37-4). No model is `not ranked`; no U side lacks a status. No ranking or stability statement selects, carries or rejects a model.

## E37-8 UD-58: feature-importance rank stability of T and X

Per run and model, the ten pairwise Spearman coefficients of the importance ranks between the five outer folds, within one model family, and nothing computed from them (protocol §20). Status and the count of pairs with a defined coefficient are those of R-37b; the coefficients are written by the fill script.

| Run | Model | Status | Pairs defined | Folds 0-1 | Folds 0-2 | Folds 0-3 | Folds 0-4 | Folds 1-2 | Folds 1-3 | Folds 1-4 | Folds 2-3 | Folds 2-4 | Folds 3-4 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| T | `lr_woe` | reported | 10 of 10 | 0.9940 | 0.9945 | 0.9962 | 0.9938 | 0.9981 | 0.9917 | 0.9982 | 0.9914 | 0.9983 | 0.9906 |
| T | `lr` | reported | 10 of 10 | 0.9021 | 0.8764 | 0.8981 | 0.9003 | 0.8723 | 0.8944 | 0.8871 | 0.8931 | 0.8926 | 0.8923 |
| T | `rf` | reported | 10 of 10 | 0.9969 | 0.9963 | 0.9963 | 0.9966 | 0.9970 | 0.9965 | 0.9976 | 0.9965 | 0.9968 | 0.9961 |
| T | `xgboost` | reported | 10 of 10 | 0.9550 | 0.9540 | 0.9615 | 0.9628 | 0.9577 | 0.9599 | 0.9608 | 0.9555 | 0.9587 | 0.9599 |
| T | `lightgbm` | reported | 10 of 10 | 0.9747 | 0.9703 | 0.9688 | 0.9707 | 0.9722 | 0.9675 | 0.9690 | 0.9690 | 0.9691 | 0.9676 |
| X | `lr_woe` | reported | 10 of 10 | 0.9939 | 0.9944 | 0.9961 | 0.9936 | 0.9981 | 0.9916 | 0.9982 | 0.9913 | 0.9982 | 0.9905 |
| X | `lr` | reported | 10 of 10 | 0.9106 | 0.8762 | 0.8998 | 0.9071 | 0.8948 | 0.9118 | 0.9112 | 0.9013 | 0.9017 | 0.9103 |
| X | `rf` | reported | 10 of 10 | 0.9968 | 0.9960 | 0.9970 | 0.9964 | 0.9972 | 0.9965 | 0.9969 | 0.9962 | 0.9963 | 0.9962 |
| X | `xgboost` | reported | 10 of 10 | 0.9703 | 0.9582 | 0.9704 | 0.9687 | 0.9571 | 0.9685 | 0.9683 | 0.9628 | 0.9641 | 0.9698 |
| X | `lightgbm` | reported | 10 of 10 | 0.9698 | 0.9730 | 0.9778 | 0.9763 | 0.9734 | 0.9749 | 0.9724 | 0.9716 | 0.9746 | 0.9728 |

The analysis is descriptive and never selects, ranks or carries a model. No importance value, bin count or WOE count is published.

A value printed as -0.0000 is negative and smaller in magnitude than half of the last decimal place.

## E37-9 Controls

- Pin file 1: row OD378-2, SHA-256 `47d921174047a71d123d13277081adb5b87070b7cee1343d3444fad24b320af8`; every input of both commands checked against it, directly for the scores files and the run manifests, through the pinned run manifests for A1, A2 and the per-fold records.
- Pin file 2: row OD378-11, SHA-256 `ff76751c215272cf957d3092e2ca7a4fb2f1ccdfa47e0c48b1ecb19b0a764330`; the two outputs checked against it by the report tool and by the fill script.
- Storage checks: each output directory holds its output file only (rows OD378-9 and OD378-10).
- No fit, refit or re-run; no read of Development rows in STEP 3.7 (contract §G).

## E37-10 Limitations

- L37-1 Tuned-CV optimism of CMP-01 to CMP-05 and of the XMOD comparisons on T (protocol §14).
- L37-2 Cross-version reading: U under version 8, T under version 9, the configuration runs under version 10, the analyses under version 11 (OD-P3-170).
- L37-3 UD-58: sign consistency, top-k frequency, Jaccard overlap and top-k concentration not computed; the binary 0/1 columns of LR not standardised (T-4); a constraint that failed at write time shows as NOT AVAILABLE, not BLOCKED (row OD378-7).
- L37-4 The report tool makes no check of pin file 1 (row OD378-7); its step-summary reads the STEP 3.5 and 3.6 results with no pin (row OD378-8).
- L37-5 Limitations L-P1 and L-P2 of pin file 1 (row OD378-2), L-P2 anchored by block QD8 (row OD378-6).
- L37-6 The observations of the reviews S378-c, S378-p and S37-b, which contract §H item 3 places among the limitations: those of S37-b are S37b-9 to S37b-15; those of S378-c and S378-p are as their review reports and their re-check record them.
- L37-7 The unrounded mean of the five per-fold ROC-AUC values by which protocol §20 ranks the models is not stored in the STEP 3.7 comparison results and is not published; a reader can compute it approximately from the per-fold ROC-AUC values of E37-6 that the Owner's list publishes, rounded as published; where two models are close, the rounded values may not reproduce the order.

## E37-11 File list

| File | SHA-256 |
|---|---|
| `analysis-evidence.md` | not given here: a file cannot hold its own SHA-256 |
| `report-step37-comparisons-01.md` (R-37a) | `dec501de13022fc6c4c83dc14ed03f326ed27ffff5a51f5b04a359e0949384b7` |
| `report-step37-rank-stability-01.md` (R-37b) | `320a3f54a82d0feb0cc7c32268f75cd6cfdbc96446f03b6f2512d4e15e7adf05` |

The two reports enter this folder unchanged (Q-G7).
