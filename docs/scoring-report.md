# Simulated scorecard, risk grades and credit limits (PHASE 6)

This report gives the published results of PHASE 6: how the calibrated probability of default (PD) of the locked model becomes a simulated scorecard score, a risk grade and a simulated credit limit, and how the grades were checked. Every number below was written by a script from run outputs whose SHA-256 values are recorded in the project's PHASE 6 contract; none was typed by hand. Values are aggregates or shares at four decimals, except the design cells, shown as the project owner committed them, and the scores and points of the worked examples, shown at the precision of cell C-4. No count is published.

The score, the risk grade and the credit limit are simulated: none of them is an official credit score, a credit decision, an offer or a policy of any institution.

## 1. Inputs

- **D1, product path.** The calibrated PD of the locked XGBoost entry with its Platt calibrator on all Development rows. The refit was trained on these rows, so D1 is in-sample; it is used for the score distribution of the product path and for the simulated limits.
- **D2, out-of-fold.** The cross-fitted calibrated out-of-fold PD of the same entry from the PHASE 4 calibration run, read after its run manifest was checked by hash. It is used for the grade boundaries, the bad rate by grade, the monotone gate and the lift.

## 2. Method

- **Score.** With p the calibrated PD and o = (1 − p) / p the odds of good to bad, the score is S = A + B · ln o, where B = PDO / ln 2 and A = S_anchor − B · ln o_anchor; equivalently S = A − B · logit(p). A higher score means a lower risk. The score is computed in double precision from the calibrated log-odds.
- **Points.** From the PHASE 5 explanation of the same row, the base points are P_0 = A − B · base and the points of a source feature are P_g = − B · part_g, where base and part_g are the base value and the grouped contribution in calibrated log-odds. A feature that raises the risk has negative points. Before rounding, P_0 plus the points of all features equals the score within B · τ, with τ the additivity tolerance of PHASE 5.
- **Shown lines.** The shown score, the base points and the points of the four reason codes are each rounded to the precision of cell C-4 by Python's `round`; one line "all other features" is the shown score minus the shown base minus the shown points, so the shown lines sum to the shown score. That line carries the rounding difference and the difference of at most B · τ.
- **Range.** A score outside the range of cell C-5 is clipped to the nearer end and flagged. For a clipped row the points are marked approximate and the "all other features" line is not shown.
- **Grades.** The cut points are the quantiles of cell C-7 of the unrounded D2 scores, by linear interpolation, computed without reading the label column and committed before any bad rate was computed. G1 is the worst grade (lowest scores). A row is graded on its unrounded, unclipped score.
- **Monotone gate.** On pooled D2, the bad rate (mean default label) must strictly decrease from G1 to the last grade. A fallback fixed in advance merges the first pair of adjacent grades that breaks the order; fewer remaining grades than cell C-14 stop the run.
- **Simulated limit.** Zero for a no-limit grade (cell C-11); otherwise the smaller of the cap of the grade (cell C-8) and the income multiple of the grade (cell C-9) times the income (cell C-10), floored to the unit of cell C-12 with exact fractions; a row whose income is missing or not positive follows cell C-13. Limits are computed on D1 only and read only the grade and the income.
- **Constants and code.** Every constant lives in one tracked configuration file and must equal the tokens the project owner committed; the scoring functions are pure, with no input or output, and a test enforces it. The export `score_bands.json` is generated from the constants and is never a second source.

## 3. Design cells

These values are the project owner's design choices, recorded as such; they are not standard values of any institution. They are shown as committed.

| Cell | Content | Value |
|---|---|---|
| C-1 | PDO (points to double the odds) | 20 |
| C-2 | Anchor score | 600 |
| C-3 | Anchor odds of good to bad | 50 |
| C-4 | Shown precision of scores and points | integer |
| C-5 | Score range | 300 to 850 |
| C-6 | Number of risk grades | 7 |
| C-7 | Cut quantiles of the D2 scores | 0.142857, 0.285714, 0.428571, 0.571429, 0.714286, 0.857143 |
| C-8 | Limit cap per grade | G1 to G7: 0, 50000, 100000, 200000, 300000, 450000, 600000 |
| C-9 | Income multiple per grade | G1 to G7: 0, 0.5, 1, 1.5, 2, 3, 4 |
| C-10 | Income field | Income of the client |
| C-11 | No-limit grades | G1 |
| C-12 | Rounding unit of the limit | 1000 |
| C-13 | Limit when the income is missing or not positive | zero |
| C-14 | Smallest number of grades accepted after merges | 4 |

Derived from the cells: factor B = PDO / ln 2 = 28.8539; offset A = S_anchor − B · ln o_anchor = 487.1229 (four decimals).

## 4. Grade boundaries

The 7 grades are separated by these cut points on the score scale, at four decimals. A cut point outside the range of cell C-5 is reported as computed, with a note; the grade is still assigned on the unclipped score.

| Cut point | Score | Note |
|---|---:|---|
| c_1 | 536.6903 | — |
| c_2 | 554.3131 | — |
| c_3 | 567.4083 | — |
| c_4 | 578.9024 | — |
| c_5 | 590.4781 | — |
| c_6 | 604.6538 | — |

## 5. Grades on D2

Monotone gate on pooled D2: `PASS without merge` (merges: 0).

| Grade | Share of D2 rows | Bad rate | Lift |
|---|---:|---:|---:|
| G1 | 0.1429 | 0.2601 | 3.2216 |
| G2 | 0.1429 | 0.1207 | 1.4948 |
| G3 | 0.1429 | 0.0754 | 0.9337 |
| G4 | 0.1429 | 0.0481 | 0.5964 |
| G5 | 0.1429 | 0.0305 | 0.3778 |
| G6 | 0.1429 | 0.0193 | 0.2393 |
| G7 | 0.1429 | 0.0110 | 0.1364 |

Lift is the bad rate of a grade divided by the overall bad rate of D2. Bad rates are shown at four decimals, while the gate was applied to the unrounded values, so two shown bad rates may be equal. The chart `scoring-report-grades.svg` shows the bad rate and the share of rows of each grade.

Monotonicity within each of the five outer folds of D2, descriptive only and never a gate:

| Outer fold | Bad rate strictly decreasing by grade |
|---|---|
| 1 | yes |
| 2 | yes |
| 3 | yes |
| 4 | yes |
| 5 | yes |

## 6. Score distributions

| Measure | D1, product path (in-sample) | D2, out-of-fold |
|---|---:|---:|
| First quartile (Q1) | 550.5047 | 550.5366 |
| Median | 573.2111 | 573.1980 |
| Third quartile (Q3) | 593.4820 | 593.6371 |
| Interquartile range (IQR) | 42.9773 | 43.1005 |
| Achieved minimum | 405.0772 | 412.7587 |
| Achieved maximum | 686.0596 | 682.5638 |
| Share clipped to the range of cell C-5 | 0.0000 | 0.0000 |

The minimum and the maximum are the achieved unclipped scores of single rows, published as the one exception to the aggregate rule because the used range of the scale is asked for. D1 is in-sample for the refit; D2 uses the scale of the five fold calibrators.

## 7. Grades and simulated limits on D1

| Grade | Share of D1 rows |
|---|---:|
| G1 | 0.1434 |
| G2 | 0.1423 |
| G3 | 0.1436 |
| G4 | 0.1429 |
| G5 | 0.1432 |
| G6 | 0.1437 |
| G7 | 0.1410 |

| Grade | Share with a non-zero limit | Median of non-zero limits | IQR of non-zero limits |
|---|---:|---:|---:|
| G1 | 0.0000 | no limit (cell C-11) | — |
| G2 | 1.0000 | 50000.0000 | 0.0000 |
| G3 | 1.0000 | 100000.0000 | 0.0000 |
| G4 | 1.0000 | 200000.0000 | 32000.0000 |
| G5 | 1.0000 | 297000.0000 | 75000.0000 |
| G6 | 1.0000 | 450000.0000 | 113000.0000 |
| G7 | 1.0000 | 600000.0000 | 150000.0000 |

The median and the IQR are taken over the non-zero limits of each grade, in the currency unit of the data set. A row whose income is missing or not positive follows cell C-13 and counts as a row without a non-zero limit.

## 8. Three worked examples

Three Development rows chosen by a fixed rule: the rows whose calibrated PD of the product path is closest to the 10th, 50th and 90th percentiles of that PD. No identifier, no raw feature value and no PD is shown. Each example gives the shown score and grade, the base points, the 4 reason codes with their business labels and points, the "all other features" line and the simulated limit, whose amount is shown only when it is zero or the cap of its grade. Negative points raise the risk and positive points lower it; a reason code shown with zero points carries no direction.

### Example 1 (near the 10th percentile of the PD)

Shown score: **610** · grade **G7** · simulated limit: 600000

| Line | Business label | Direction | Points |
|---|---|---|---:|
| Base points | — | — | 557 |
| Reason code 1 | Normalized score from external data source (column EXT_SOURCE_3) | lowers risk | 11 |
| Reason code 2 | Normalized score from external data source (column EXT_SOURCE_2) | lowers risk | 9 |
| Reason code 3 | Minimum over the client's previous credits of the per-previous credit minimum of: What the client actually paid on previous credit on this installment | lowers risk | 6 |
| Reason code 4 | Identification if loan is cash or revolving | lowers risk | 6 |
| All other features | — | — | 21 |

### Example 2 (near the 50th percentile of the PD)

Shown score: **573** · grade **G4** · simulated limit: 200000

| Line | Business label | Direction | Points |
|---|---|---|---:|
| Base points | — | — | 557 |
| Reason code 1 | Minimum over the client's previous credits of the per-previous credit minimum of: What the client actually paid on previous credit on this installment | lowers risk | 7 |
| Reason code 2 | Normalized score from external data source (column EXT_SOURCE_2) | lowers risk | 5 |
| Reason code 3 | Average over the client's previous credits of the per-previous credit average of: What the client actually paid on previous credit on this installment | lowers risk | 3 |
| Reason code 4 | Average over the client's previous credits of the per-previous credit average of: Term of previous credit (can change over time) | lowers risk | 3 |
| All other features | — | — | -2 |

### Example 3 (near the 90th percentile of the PD)

Shown score: **529** · grade **G1** · simulated limit: 0

| Line | Business label | Direction | Points |
|---|---|---|---:|
| Base points | — | — | 557 |
| Reason code 1 | Normalized score from external data source (column EXT_SOURCE_3) | raises risk | -16 |
| Reason code 2 | Normalized score from external data source (column EXT_SOURCE_2) | raises risk | -9 |
| Reason code 3 | Client's age in days at the time of application | lowers risk | 8 |
| Reason code 4 | Number of the client's previous applications where Detailed product combination of the previous application is cash street low | lowers risk | 5 |
| All other features | — | — | -16 |

## 9. Limitations

- D1 is in-sample for the refit; its distribution is descriptive.
- D2 comes from the five fold models and their calibrators, not from the refit and its final calibrator; the grades and bad rates are measured on D2 and applied to D1 scores.
- The default rate by PD decile of the same D2 was known from PHASE 4 when the number of grades and the cut quantiles were chosen, so a monotone result for grades aligned with those deciles could be largely expected in advance.
- The design cells are the project owner's choices; a citation supports the form of the scorecard, not the values.
- Clipped rows have approximate points.
- The "all other features" line carries the rounding difference and a difference of at most B · τ.
- The limit depends on one income field; its effect on groups of applicants is left to the fairness audit of PHASE 11, and the limit summaries reflect the income distribution of Development.
- The limitations recorded in PHASE 4 and PHASE 5, the same-person limitation among them, carry over.

## 10. Provenance

Runs `step63-boundaries-01`, `step63-grades-01`, `step63-distribution-01` and `step63-examples-01` of STEP 6.3, on Development data only; their run-manifest SHA-256 values are in rows OD-P6-8 and OD-P6-9 of the PHASE 6 contract. This text was generated by the publish script of STEP 6.4 from those hash-checked files.

No run of PHASE 6 read the test split opened in PHASE 4.
