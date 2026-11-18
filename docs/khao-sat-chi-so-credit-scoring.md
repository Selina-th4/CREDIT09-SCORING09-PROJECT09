# Credit scoring evaluation metrics: survey from checked originals

Every statement about a source cites, in square brackets, a row of the citation check table `citation-check-table-draft-02.md` (SHA-256 9f415d59d1187a0f53beefeaf2f99544b099d1fbf563ce4d5461ea04cb460f93), kept with the thesis records outside this repository, together with the list of originals `sources-list-draft-01.md` (SHA-256 cbe9cbd4309a9866b7e5aff5e604c065d69c885f0988617b6b498f094e526e14). Rows marked confirmed are written as what the source says; rows marked differs say where they differ; rows marked not found or [UNVERIFIED] are never written as fact, only as "no checked source". No statement about a source comes from outside the table.

Sources (as in `sources-list-draft-01.md`): Lessmann et al. 2015, accepted manuscript (L); Hand 2009, manuscript (H); Verbraken et al. 2014, accepted manuscript (V); Řezáč and Řezáč 2011, publisher version (R). Page numbers in the table are manuscript pages for L, H and V.

## 1. Parameter confirmation

Each row: the value in protocol version 1 (SHA-256 d724a688...46d7), what the checked source says with its table row, the proposal of draft 01, the options, and the Owner's decision of 23:12, which goes into the Pha 3 protocol amendment.

| # | Parameter (protocol section) | Protocol version 1 | What the source says | Proposal | Options | Owner's decision (23:12) |
|---|---|---|---|---|---|---|
| P1 | Partial Gini restriction axis (§5) | false-positive rate or a range of predicted PD, `[UNVERIFIED]` | Lessmann restrict on the predicted PD, p(+\|x) <= b [B9] | confirm the predicted-PD axis | (a) predicted-PD axis as Lessmann; (b) false-positive-rate axis, no checked source | (a): the partial Gini axis is the predicted PD, as Lessmann [B9] |
| P2 | Partial Gini range b (§5) | `[UNVERIFIED]` | b = 0.4 [B10] | confirm b = 0.4 | (a) b = 0.4 as Lessmann; (b) another value, a project choice with no checked source | (a): b = 0.4 [B10] |
| P3 | Partial Gini normalisation (§5) | `[UNVERIFIED]` | no normalisation stated beyond computing the Gini index among the cases with p <= b; the cited original (Pundir and Seshadri 2012) is not available [B11] | no source | (a) Gini computed on the subset of cases with p <= b, the literal reading of the wording in [B10], labelled as a reading and not a checked normalisation; (b) obtain Pundir and Seshadri (2012) first; (c) report partial Gini as descriptive only, outside every gate | (a): partial Gini is the Gini computed on the rows with p <= b, recorded as the literal reading of [B10], not a checked normalisation [B11] |
| P4 | H-measure prior (§5) | Beta(2, 2), `[UNVERIFIED]` | Lessmann use Beta with α = β = 2 [B12]; Hand proposes α = β = 2 as the default [B13] | confirm Beta(2, 2) | (a) confirm; (b) another prior, no checked source | (a): H-measure prior Beta(2, 2) [B12] [B13] |
| P5 | PCC cut-off reading (§6.4) | reading (i) p >= r or reading (ii) share predicted as default equals r, `[UNVERIFIED]` | reading (ii): the share classified as positive equals the share of positives in the training set [C3] | confirm reading (ii) | (a) reading (ii); (b) reading (i), no checked source | (a): cut-off reading (ii) [C3] |
| P6 | Where c is computed (§6.4) | proposed: one c computed once on the Development OOF from the default rate of all of Development, carried to every fold, the pooled OOF and the sealed test split | differs in one point: Lessmann take the target share from the training set, while the protocol takes the default rate of all of Development, which includes the evaluated fold; one τ per data set is the same in kind; the sample whose scores set τ is not stated [C4] | no source for the sample of scores | (a) keep the protocol proposal and record the limitation; (b) for each fold k, take the share from the four other folds and set c on their OOF scores, then apply it to fold k | (a): keep the protocol proposal (one c from the default rate of all of Development); limitation recorded: the rate includes the evaluated fold, and the sample of scores that sets c has no source [C4] |
| P7 | Inequality at c (§5, PCC) | predicted default when p >= c | Lessmann classify as positive when p > τ [B1] | correct to p > c, or keep p >= c and record the difference | (a) p > c as Lessmann; (b) keep p >= c, recorded as a difference | (a): predicted default when p > c, as Lessmann [B1] |
| P8 | Calibration slope and intercept definitions (§5, needed before OD-P4-5 fills G3) | slope of the joint logistic fit of y on logit(p); intercept with the slope fixed at 1, `[UNVERIFIED]` | not found in the four originals [B20] | no source | (a) keep the protocol definitions, labelled as having no checked source; (b) obtain an original that defines them before OD-P4-5; (c) keep them descriptive and outside the gates until a source exists | (a): keep the protocol definitions, labelled "no checked source among the four originals" [B20] |

## 2. Purpose and scope

This survey states which evaluation metrics the checked credit scoring literature uses and how it defines them, for the PHASE 4 evaluation. It is built only from the four originals of `sources-list-draft-01.md`. Two books (Thomas, Edelman and Crook; Siddiqi) and the Kaggle leaderboard have no checked original, so nothing is taken from them [D3] [D4] [D5].

## 3. Metric set and grouping

Lessmann et al. assess scorecards with six indicators: the percentage correctly classified (PCC), the AUC, a partial Gini index (PG), the H-measure, the Brier score (BS) and the Kolmogorov-Smirnov statistic (KS) [A1]. They split performance measures into three types [A3]: PCC and KS assess the correctness of categorical predictions; AUC, H-measure and PG assess discriminatory ability; BS assesses the accuracy of probability predictions [A2]. This is the grouping used in plan.md PHASE 4 [A2].

## 4. Definitions

- PCC: the share of correctly classified cases, with a case assigned to the positive class when its estimated probability exceeds a threshold τ [B1]. Protocol version 1 uses p >= c; the Owner decided p > c for the amendment (P7) [B1].
- KS: the maximum difference between the cumulative score distributions of positive and negative cases [B2]; Řezáč and Řezáč write it as the maximum absolute difference of the two empirical distribution functions [B3].
- AUC: the probability that a randomly chosen positive case receives a higher score than a randomly chosen negative case [B4]; it equals the Mann-Whitney-Wilcoxon U statistic [B5]. Hand handles tied scores as a diagonal segment of the ROC curve [B6]; the one-half rule as written in the protocol has no checked source [B6].
- Gini: twice the area between the ROC curve and the chance diagonal, G = 2AUC - 1 [B7]; the c-statistic equals (1 + Gini)/2 [B8].
- Partial Gini: Lessmann restrict to cases with predicted PD p <= b, with b = 0.4, and compute the Gini index among those cases [B9] [B10]; the normalisation has no checked source [B11].
- H-measure: one minus the expected minimum misclassification loss divided by its maximum, from 0 for a random to 1 for a perfect classifier [B14], with a Beta(2, 2) weight on the cost ratio as Lessmann use it [B12] and as Hand proposes by default [B13]. It depends on the class priors [B15]; Hand labels the class with smaller scores as class 0 [B16], and Verbraken et al. use the same convention with defaulters as class 0 [D13].
- Brier score: the mean squared error between the estimated probability and the zero-one outcome [B17].
- Lift: Řezáč and Řezáč sort clients by score into ten groups and divide the bad rate of each group by the overall bad rate [B22], starting with the clients with the worst scores [B23].
- Log loss, ECE with ten equal-frequency bins, the calibration slope and intercept, and PR-AUC have no checked source among the four originals [B18] [B19] [B20] [B21].

## 5. Calibration

Lessmann et al. write: "we calibrate scorecard estimates using Platt's (2000) method" [C1]. The fitting details of Platt's method (targets, penalty, solver) have no checked source among the four originals, and Platt (2000) is not available [C2].

## 6. Cut-off

Lessmann et al. set τ so that the share of cases classified as positive equals the share of positives in the training set [C3], one τ for each of their data sets [C4]. The protocol computes one c from the default rate of all of Development, which differs in the source of the share [C4]; on which sample's scores the share is set is not stated [C4]. See P5 and P6.

## 7. Practice bands for KS and Gini

The four originals give no checked band of acceptable KS or Gini values: Řezáč and Řezáč state that no general rule gives the right value of a quality index, and that it depends on country, product and type of scoring [D1]. They report that the Gini index is the most used in Europe and KS in North America [D2]. The Kaggle reference figure has no checked source [D3].

## 8. Profit-based measures, as a limitation

Verbraken et al. propose the Expected Maximum Profit (EMP) measure for credit scoring [D6], which also yields the optimal cut-off [D12]. They state that Gini, KS and AUC are inappropriate in many cases [D11], show that classifiers with the same AUC can have different EMP [D14], and argue that EMP is better than AUC in a business context [D15]; in their experiments the EMP-based cut-off gave the highest total profit [D18]. Lessmann et al. also find that the most accurate classifier is not necessarily the most profitable [A12].

Project note (not a statement of the sources): this project has no cost, exposure or loss data for a profit measure, so profit-based evaluation is recorded as a limitation, not computed.

## 9. Choosing metrics

Lessmann et al. find that AUC and the H-measure rank classifiers similarly [A5], that KS and PCC add little beyond them and one of them suffices [A6], that the partial Gini captures a different aspect of performance [A7], and that the Brier score is the least correlated with the other measures [A8]. They recommend reporting at least AUC (or the H-measure), the partial Gini and the Brier score [A4]. They note that PCC under class imbalance is often discouraged [A9] and state that the AUC is not affected by class imbalance [A10]. They compare classifiers with a Friedman test on average ranks and adjusted pairwise tests against a control [A11]; the protocol uses a different method, decided by the Owner (OD-P4-11) [A11]. They recommend random forest as the benchmark for new classifiers [A14].

## 10. References

- Lessmann, S., Baesens, B., Seow, H.-V., Thomas, L. C. (2015). Benchmarking state-of-the-art classification algorithms for credit scoring: An update of research. European Journal of Operational Research. doi:10.1016/j.ejor.2015.05.030. Accepted manuscript. Volume, issue and pages not found in the checked file [D9].
- Hand, D. J. (2009). Measuring classifier performance: a coherent alternative to the area under the ROC curve. Machine Learning 77(1), 103-123 [D7]. Manuscript of 21 March 2009.
- Verbraken, T., Bravo, C., Weber, R., Baesens, B. (2014). Development and application of consumer credit scoring models using profit-based classification measures. European Journal of Operational Research 238, 505-513; issue not found in the checked files [D8]. Accepted manuscript.
- Řezáč, M., Řezáč, F. (2011). How to measure the quality of credit scoring models. Finance a úvěr - Czech Journal of Economics and Finance 61(5), 486-507 [D10].
- Not used, no checked original: Thomas, Edelman and Crook (2002) [D5]; Siddiqi (2006) [D4]; Kaggle Home Credit leaderboard [D3].

## 11. Sections not written

None.
