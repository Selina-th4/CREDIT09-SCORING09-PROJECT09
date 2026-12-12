# Model card: credit default scoring model (locked entry xgboost-T)

This card describes the model locked at the end of PHASE 4 and its single evaluation on the sealed split. Every figure is an aggregate rounded to four decimals; no row, class or bin count is given (protocol version 2 §16). The outline follows the model-card framework of Mitchell et al. (2019) `[UNVERIFIED]`.

## 1. Model details

- Entry: xgboost-T, a gradient-boosted tree model refit on all Development rows in run `step38-refit-xgboost-T-01`, with the tuned configuration T carried from PHASE 3.
- Calibration: Platt scaling on the raw margin, fitted on the pooled out-of-fold predictions of Development (protocol version 2 §6, run `step43-calibration-01`).
- Selection: the fixed rule of protocol §8 on cross-fitted calibrated out-of-fold predictions (run `step43-selection-01`); locked by row OD-P4-6.
- Single evaluation: code commit `d9a708ce0167542532e24273ad49144bced1388c`, run `step44-opening-01`; grant row OD-P4-9, day-check row OD-P4-15, event row OD-P4-7.

## 2. Intended use

- An academic credit-scoring prototype built for a thesis: it estimates a probability of default for a loan application.
- Not a lending decision tool. It is not validated for use on any population other than the public data it was built from.

## 3. Factors

- No fairness audit was made in PHASE 4; it is planned for PHASE 11.
- Protected attributes are not predictors; the gender field is kept apart for that audit only.

## 4. Metrics

- The metric set of protocol §5 on calibrated probabilities, grouped as discrimination, classification, probability and ranking.
- Intervals of protocol §9: DeLong for AUC and Gini; a percentile case bootstrap (two thousand samples, seed 42) for every other metric.
- Each value is shown next to the Development band: the mean and the SD of the five outer folds of the cross-fitted calibrated out-of-fold predictions.

## 5. Evaluation data

- The sealed split, kept apart since PHASE 2 and opened once on 2026-11-20 for the locked entry only. Its size is not given.

## 6. Training data

- Development: the public Home Credit default-risk tables (application, bureau and bureau balance, previous applications, installments, POS and card balances), aggregated per applicant, split into five stratified outer folds.

## 7. Quantitative analyses: the single evaluation

How to read the two band columns: the Development band (mean plus or minus SD) measures how much a metric varies between folds; the 95 % interval on the sealed split measures the sampling error of one estimate. "Outside band" tells whether the estimate lies outside mean plus or minus SD; "CV mean in interval" tells whether the Development mean lies inside the 95 % interval. Neither is a gate, and nothing was changed because of either (protocol §10).

### 7.1 Main results

| Metric | Estimate | 95 % interval | Development mean | Development SD | Outside band | CV mean in interval |
|---|---|---|---|---|---|---|
| AUC (DeLong) | 0.7861 | 0.7795 to 0.7927 | 0.7839 | 0.0008 | yes | yes |
| Gini (DeLong) | 0.5722 | 0.5591 to 0.5854 | 0.5679 | 0.0015 | yes | yes |
| ECE | 0.0026 | 0.0020 to 0.0050 | 0.0032 | 0.0002 | yes | yes |
| Calibration slope | 1.0187 | 0.9896 to 1.0492 | 1.0009 | 0.0314 | no | yes |
| Calibration intercept | 0.0007 | -0.0299 to 0.0313 | -0.0001 | 0.0115 | no | yes |

Convergence of the point fits on the sealed split: calibration slope yes; calibration intercept yes.

### 7.2 Appendix: other metrics

| Metric | Estimate | 95 % interval | Development mean | Development SD | Outside band | CV mean in interval |
|---|---|---|---|---|---|---|
| KS | 0.4325 | 0.4216 to 0.4467 | 0.4257 | 0.0030 | yes | yes |
| KS at the cut-off | 0.2668 | 0.2531 to 0.2807 | 0.2641 | 0.0077 | no | yes |
| PCC | 0.8918 | 0.8894 to 0.8943 | 0.8908 | 0.0014 | no | yes |
| Partial Gini | 0.5417 | 0.5279 to 0.5561 | 0.5372 | 0.0036 | yes | yes |
| H-measure | 0.0824 | 0.0763 to 0.0912 | 0.0759 | 0.0012 | yes | no |
| Brier | 0.0657 | 0.0641 to 0.0673 | 0.0661 | 0.0001 | yes | yes |
| Log loss | 0.2368 | 0.2320 to 0.2417 | 0.2382 | 0.0002 | yes | yes |
| PR-AUC | 0.2878 | 0.2752 to 0.3006 | 0.2766 | 0.0025 | yes | yes |

Cut-off c, set on Development (protocol §6.4): 0.2133; Development default rate: 0.0807; share predicted default at c on the sealed split: 0.0800.

Lift by decile (decile 1 holds the highest probabilities), as ratios:

| Decile | Estimate | 95 % interval | Development mean | Development SD | Outside band | CV mean in interval |
|---|---|---|---|---|---|---|
| 1 | 3.8048 | 3.6889 to 3.9250 | 3.7187 | 0.0489 | yes | yes |
| 2 | 1.8692 | 1.7616 to 1.9650 | 1.8696 | 0.0694 | no | yes |
| 3 | 1.2810 | 1.1920 to 1.3695 | 1.2981 | 0.0553 | no | yes |
| 4 | 0.9406 | 0.8597 to 1.0154 | 0.9426 | 0.0406 | no | yes |
| 5 | 0.6184 | 0.5514 to 0.6869 | 0.7145 | 0.0407 | yes | no |
| 6 | 0.4894 | 0.4359 to 0.5512 | 0.5010 | 0.0309 | no | yes |
| 7 | 0.3505 | 0.3010 to 0.3991 | 0.3751 | 0.0159 | yes | yes |
| 8 | 0.3202 | 0.2687 to 0.3656 | 0.2709 | 0.0184 | yes | yes |
| 9 | 0.2155 | 0.1790 to 0.2588 | 0.1848 | 0.0255 | yes | yes |
| 10 | 0.1108 | 0.0833 to 0.1379 | 0.1249 | 0.0211 | no | yes |

Cumulative gain by decile (share of all defaults in deciles 1 to d), as rates:

| Decile | Estimate | 95 % interval | Development mean | Development SD | Outside band | CV mean in interval |
|---|---|---|---|---|---|---|
| 1 | 0.3805 | 0.3689 to 0.3925 | 0.3719 | 0.0049 | yes | yes |
| 2 | 0.5674 | 0.5546 to 0.5806 | 0.5588 | 0.0032 | yes | yes |
| 3 | 0.6955 | 0.6831 to 0.7081 | 0.6886 | 0.0048 | yes | yes |
| 4 | 0.7895 | 0.7783 to 0.8005 | 0.7829 | 0.0028 | yes | yes |
| 5 | 0.8514 | 0.8412 to 0.8606 | 0.8543 | 0.0025 | yes | yes |
| 6 | 0.9003 | 0.8919 to 0.9083 | 0.9044 | 0.0035 | yes | yes |
| 7 | 0.9353 | 0.9286 to 0.9423 | 0.9419 | 0.0028 | yes | yes |
| 8 | 0.9674 | 0.9622 to 0.9721 | 0.9690 | 0.0040 | no | yes |
| 9 | 0.9889 | 0.9862 to 0.9917 | 0.9875 | 0.0021 | no | yes |
| 10 | 1.0000 | 1.0000 to 1.0000 | 1.0000 | 0.0000 | no | yes |

### 7.3 Interpretation

- **Discrimination.** The interval of AUC and Gini on the final test split lies well above chance and contains the Development mean (section 7.1).
- **Calibration.** The interval of the calibration slope contains 1 and that of the intercept contains 0; ECE is small; the share predicted default at the cut-off fixed on Development is close to the Development default rate (section 7.2). The evaluation of the calibrated probabilities speaks only for the held-out part of the same table; it does not show that they carry over to other or later data, because no out-of-time check was made (see the limitations of this card).
- **Ranking.** The top decile concentrates defaults at several times the average rate, and the first deciles capture most defaults (lift and gain tables).
- **Agreement with Development.** Nine of the thirteen scalar metrics are flagged outside the Development band, but the 95 % interval contains the Development mean for twelve of the thirteen; the exception is the H-measure, whose interval lies just above the Development mean. The Development band measures the variation between five folds and is much narrower than the sampling error of a single estimate, so the flag alone does not indicate a shift. The differences are in the table; they go both ways. Before the opening, the protocol set the Development band as the reference for reading them, and a value outside the band is a finding, not a pass or a fail. Where a metric favours the final test split, a plausible reason is that the locked refit was trained on all Development rows while each fold model used four fifths of them; the refit-shift diagnostic cannot separate this from overfitting (caveat 14). At decile level, lift in decile 5 is the one value whose interval excludes the Development mean.
- **No change.** Nothing in the model, the calibrator or the cut-off was changed after the opening (protocol §10).

## 8. Ethical considerations

- The data come from a public competition on consumer credit; the model is not checked for disparate impact in PHASE 4 (PHASE 11).
- A score from this model should not be used to decide on a real application.

## 9. Caveats and recommendations

Single evaluation:

1. No re-run after a crash once the unlock log is written: the reader writes the log first and refuses any log that is not initial, so the one re-run that protocol §11 step 3 permits cannot be made; such a crash stops PHASE 4 for the Owner's decision.
2. The feature-table value checked before the read came from one committed seal record and the assembly report, written by one run and committed together, so they are not independent; the file on disk was checked only by the reader, after the log write.
3. The day checks S-1 to S-3 read the unlock log only, which differs from the wording of protocol §11 step 1.
4. A direct read of a sealed file outside the reader is not logged; the seal checks show only that no unlock through the sanctioned mechanism was recorded.
5. The binned metrics (ECE, lift, gain) break ties by identifier order, fixed in code before the prediction file is written.
6. A value outside the Development band is a finding, never a gate; nothing was changed because of it.
7. Once the log was written, an error would have printed only its type.
8. A crash between the prediction file and its hash file would have left a prediction file with no recorded hash, a case for the Owner's decision.
9. The timing of the opening was estimated by a synthetic dry run; the scoring path of the locked refit was exercised on Development rows before the opening, not on the sealed rows.

Carried from earlier steps:

10. The selection rule has no absolute floor on discrimination; its gates bear on calibration only.
11. SD_B is an empirical stability rule, not a threshold of practical significance.
12. After cross-fitted Platt the pooled slope and intercept are close to 1 and 0 by construction; the slope and intercept gates mostly detect fold-scale instability.
13. The per-fold AUC used by the rule equals that of the raw out-of-fold predictions published in STEP 3.7, known when the rule was chosen.
14. The refit-shift diagnostic is in-sample for the refit; a change of scale cannot be separated from overfitting; the pooled out-of-fold calibrator is applied to the refit unchanged.
15. No published example was used to test DeLong, H-measure or partial Gini; hand-computed examples and loop oracles only.
16. Partial Gini uses the literal reading of its source (predicted-PD axis, b = 0.4) with no checked normalisation source.

## Measures at one cut-off, calibration curve and further limitations

This part was added after the rest of the card. Every figure in it is measured on one data part: **Development, cross-fitted, not the test split**. The predictions are the calibrated out-of-fold predictions of the final model, the same file as in the fairness audit. They come from the models of the folds, while the service uses the model refitted on the whole Development part. The definition and the run of these measures are recorded in rows OD-P11-14 and OD-P11-16 of the PHASE 11 contract, and the part entered this card with commit 246ab2a.

### Confusion matrix, accuracy, precision, recall and F1

A customer is predicted as a default when the predicted probability is above the cut-off. The cut-off is the one of section 6.4 of the PHASE 4 protocol: it is set so that the share of customers predicted as a default equals the default rate as nearly as the scores allow. The default rate is the mean of the label in the checked prediction file, which holds the Development rows.

| Measure (Development, cross-fitted, not the test split) | Value |
|---|---|
| Cut-off on the predicted probability | 0.2133 |
| Default rate | 0.0807 |
| Share predicted as default | 0.0807 |
| Accuracy | 0.8908 |
| Precision | 0.3235 |
| Recall | 0.3235 |
| F1 | 0.3235 |
| True negatives: no default, predicted as no default (share of all rows) | 0.8647 |
| False positives: no default, predicted as default (share of all rows) | 0.0546 |
| False negatives: default, predicted as no default (share of all rows) | 0.0546 |
| True positives: default, predicted as default (share of all rows) | 0.0261 |

All values are rounded to four decimals, the cut-off too. The four shares may therefore miss one by a unit in the last place. Accuracy counts the two kinds of correct prediction together. An accuracy given elsewhere in this card has its own stated cut-off and data part; the two values can be compared only when both are the same.

**Why these measures are secondary.** They describe the model at one cut-off only, and another cut-off gives other values. The project has no business cut-off, and this one is not proposed as a rule for accepting or refusing a customer. Precision, recall and F1 are equal or almost equal here by construction, because about as many customers are predicted as a default as there are defaults; their equality says nothing about the quality of the model. Defaults are the smaller class, so a high accuracy can be reached without finding them. The quality of the model is judged first by measures that need no cut-off and by the calibration.

### Calibration curve

The customers are sorted by predicted probability and cut into ten bins of equal size, or sizes that differ by one. For each bin the table gives the mean predicted probability and the share of customers who defaulted.

| Bin (1 = lowest probabilities) | Mean predicted probability | Observed default rate |
|---|---|---|
| 1 | 0.0096 | 0.0100 |
| 2 | 0.0172 | 0.0148 |
| 3 | 0.0244 | 0.0220 |
| 4 | 0.0324 | 0.0308 |
| 5 | 0.0424 | 0.0400 |
| 6 | 0.0552 | 0.0571 |
| 7 | 0.0732 | 0.0766 |
| 8 | 0.1007 | 0.1051 |
| 9 | 0.1497 | 0.1506 |
| 10 | 0.3026 | 0.3004 |

The chart shows the same values as the table. The blue line is the mean predicted probability and the orange line is the observed default rate. The horizontal axis is the number of the bin and not a probability, because the bins are not evenly spaced in probability. Where the two lines are close, the predicted and the observed rates agree.

```mermaid
%%{init: {"themeVariables": {"xyChart": {"plotColorPalette": "#1f77b4, #ff7f0e"}}}}%%
xychart-beta
    title "Calibration by bin (Development, cross-fitted, not the test split)"
    x-axis "Bin (1 = lowest probabilities)" [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
    y-axis "Rate" 0 --> 0.35
    line [0.0096, 0.0172, 0.0244, 0.0324, 0.0424, 0.0552, 0.0732, 0.1007, 0.1497, 0.3026]
    line [0.0100, 0.0148, 0.0220, 0.0308, 0.0400, 0.0571, 0.0766, 0.1051, 0.1506, 0.3004]
```

### Ensemble: considered and not done

An ensemble that combines several of the trained models was considered and not built. The scope of the project asks for an explanation of every single prediction with SHAP values and for a scorecard, and it judges that a single model can be defended on these points and an ensemble cannot (`docs/00-pham-vi-du-an.md`, section 6). No such ensemble was trained, so the project cannot say whether one would have performed better.

### The score is simulated

The score, the grades and the credit limits of this project are simulated. The score is not a FICO score and not an official credit score of any credit bureau or lender. Its scale, the grades and the limits were chosen by the project. They must not be used for real lending decisions.

### Further limitations

- **Paid-out loans only.** Every labelled row is a loan that was paid out, and the data hold no outcome for an applicant who was refused. [INFERENCE from the definition of the label.] The probabilities describe applicants like those who were accepted before.
- **No out-of-time test.** The test split is a random stratified part of the same application table. The results do not say how the model would do on applicants of a later year or in another economic situation.
- **No loss given default and no exposure at default.** The project estimates the probability of default only, so it cannot compute an expected loss.

All limitations of the project, with what would remove each, are in section 4 of `docs/evaluation-report.md`.

### Local demo and the EU AI Act

The service runs on one machine, has no authentication and sets no limit on the size of a request. The profiles in the demo are invented: each is built as a customer with no credit history and with most values missing, so their results say nothing about real applicants. The EU AI Act classifies AI systems intended to assess the creditworthiness of natural persons or to establish their credit score as high-risk, except systems used to detect financial fraud (Article 6(2) and Annex III, point 5(b)). After an amendment of 2026, the rules for these systems apply from 2 December 2027. The project did not assess itself against that act or any other law, and it is not for real lending decisions.

### Fairness

The fairness audit of the final model is reported in `docs/fairness-report.md`. It compares groups by gender only, on the same Development predictions, and it gives no verdict. A gap in that report is a measured fact whose cause is not shown, and the absence of a finding does not mean that the system is fair.
