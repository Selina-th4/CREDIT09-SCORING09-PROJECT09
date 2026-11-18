# PHASE 4 registered protocol

**Status:** Version 2, the STEP 4.1 amendment (row OD-P4-12 of execution-contract-phase-4.md, `[CHƯA CHỐT: approved by the Owner at commit]`), superseding version 1 (row OD-P4-3, SHA-256 `d724a68869cfe99537b8bcf95006d512e1dccb7b82371ef2aa0984cff2ee46d7`). Version 1 was drafted as `phase4-protocol-draft-02.md` to `phase4-protocol-draft-06.md` (draft 06 SHA-256 `c6c211cb98d11172e3b8578d5847f6fed63fe146f03e8d12da09607b48d651dd`), reviewed by `review-p40-protocol-report-draft-01.md` (`474c480c4264920e34e642fd825dee1752852ae0da673349d678128f1832c795`) and re-checked by `recheck-p40-protocol-report-draft-02.md` (`b18c3464ed3f99d2740f6ab68e5c30cae8e916db510887622e8a476025889c29`), all kept outside the repository. Version 2 changes only §5, §6.4, §9, §11 step 1, §17 and §18, on the sources `citation-check-table-draft-02.md` (`9f415d59d1187a0f53beefeaf2f99544b099d1fbf563ce4d5461ea04cb460f93`; rows cited in square brackets), `survey-metrics-draft-02.md` (`0aae077ddfbff3ea0dab2878885d6b762922ea64f9a8d03f5dbd2228b0c4bef1`), the Owner's files `owner-words-phase4-step41-p1-p8-2312.txt`, `owner-words-phase4-step42-q1-q9-2226.txt`, `owner-words-phase4-step42-open-2323.txt` and `owner-words-phase4-review-fixes-0005.txt`, and row OD-P4-4 of execution-contract-phase-4.md; it was reviewed by `review-p41-protocol-v2-report-draft-01.md` (`747854cdbf0fd6fb67e523f94cdf2570196cb225d4f19762c1c8826c4f48b8c1`), kept outside the repository. Every numeric threshold stays `[CHƯA CHỐT]`; section 18 lists every open cell. No measured value, no run-manifest SHA-256 and no value of the sealed test split appears here.

The sealed test split is the part of the data sealed since PHASE 2 and opened once in PHASE 4 (DEC-028, DEC-056).

**Sources** (`git show HEAD` at `1ea3d7fdfdb3ed4f6e0cdc8364632a682c944537`): PHASE 3 plan §12 to §15, §17, §18 and rows OD-P3-4, OD-P3-8 to OD-P3-11, OD-P3-23, OD-P3-32, OD-P3-39, OD-P3-49, OD-P3-51, OD-P3-180; protocol version 11 (`1ad2c828ba87615a5291a39f866d2150ad8d5c9ccc4e29abd25ec94eebce8ec5`) §13, §16, §18.3, §20, §21.2, §21.5, §25, and row OD-P3-12 item P5 (R40-8); `docs/16-phase-2-handoff.md` line 165 (F-01); `plan.md` PHASE 4.

## 1. Status, version and change rule

This protocol is registered at AG-P4-0 as version 1. Any change after that is an amendment: a new version with its own `OD-P4-n` row approved by the Owner, committed before AG-LOCK; a change after AG-LOCK is refused, except a correction that changes no definition, gate or rule and is recorded as such; nothing changes after AG-OPEN. The start of every Pha recomputes the SHA-256 of the version in force against the version register (section 17) and stops on a mismatch (M1).

## 2. Handoff from PHASE 3 (unchanged from draft 02, PHASE 3 plan §13, UD-56)

### A. May use

The five frozen candidates (gate C6), one per model, with their carried configurations (OD-P3-172), their refits on full Development, their run manifests and the out-of-fold predictions of the source runs. A manifest SHA-256 is named only by the contract row of its run.

| Candidate | Model | Carried configurations (OD-P3-172) |
|---|---|---|
| `lr_woe` | LR + WOE | T |
| `lr` | LR | T |
| `rf` | RF | T+CW |
| `xgboost` | XGBoost | T |
| `lightgbm` | LightGBM | T+CW |

| Refit run | Configuration | Source run (its out-of-fold predictions) | Token | Row of the run |
|---|---|---|---|---|
| `step38-refit-lr_woe-T-01` | T | `step34-tmain-01` | OD-P3-173 | OD378-17 |
| `step38-refit-lr-T-01` | T | `step34-tmain-01` | OD-P3-174 | OD378-18 |
| `step38-refit-rf-T-01` | T | `step34-tmain-01` | OD-P3-175 | OD378-19 |
| `step38-refit-rf-CW-01` | CW | `step35-cw-01` | OD-P3-176 | OD378-20 |
| `step38-refit-xgboost-T-01` | T | `step34-tmain-01` | OD-P3-177 | OD378-21 |
| `step38-refit-lightgbm-T-01` | T | `step34-tmain-01` | OD-P3-178 | OD378-22 |
| `step38-refit-lightgbm-CW-01` | CW | `step35-cw-01` | OD-P3-179 | OD378-23 |

An **entry** of PHASE 4 is one candidate with one carried configuration: seven entries (lr_woe-T, lr-T, rf-T, rf-CW, xgboost-T, lightgbm-T, lightgbm-CW).

### B. Must preserve

The sealing of the sealed test split and its unlock log; DEC-029; the same-person limitation; the DEC-060 trigger semantics (a held result is used in no comparison, protocol v11 §18.3). PHASE 4 does not change them.

### C. Must not infer

A CV ranking or a fold-stability statement is not a final-model choice; every STEP 3.7 reading is a tuned-CV reading, optimistic and descriptive; the UD-58 analysis is descriptive and never selects a model; a refit carries no metric.

### D. Must revalidate

As draft 02; done at STEP 4.0 Pha 1, gate PASS (`phase4-revalidation-record-draft-01.md`, SHA-256 `b338154d17c2da7a4328312cbeab0cb7b911e634a82ca94188890f8087d0b83d`), with its limits L-P1, L-P2 and REQUIRED layer (a); repeated by the Owner at STEP 4.3 Pha 1 (section 12).

### E. Requires Owner decision

The open items of section 13 and every `[CHƯA CHỐT]` cell.

## 3. REQUIRED list (fourteen items, by run and candidate; keys are the Owner's cells, not written here)

| # | Run | Item |
|---|---|---|
| 1 | `step34-tmain-01` | out-of-fold file of lr_woe-T |
| 2 | `step34-tmain-01` | out-of-fold file of lr-T |
| 3 | `step34-tmain-01` | out-of-fold file of rf-T |
| 4 | `step34-tmain-01` | out-of-fold file of xgboost-T |
| 5 | `step34-tmain-01` | out-of-fold file of lightgbm-T |
| 6 | `step35-cw-01` | out-of-fold file of rf-CW |
| 7 | `step35-cw-01` | out-of-fold file of lightgbm-CW |
| 8 to 14 | each refit run of section 2 A | the fitted model of that refit |

The block run of STEP 4.0 Pha 1 found the fourteen listed and equal (layer (b)); the mapping of keys to items is the Owner's (layer (a)) and is approved with this protocol.

## 4. Lock list (PHASE 3 plan §13; OD-P3-10, OD-P3-11)

Before any read of the sealed test split, each item is locked in the lock row OD-P4-6, approved by the Owner at AG-LOCK; a `[CHƯA CHỐT]` cell is resolved by that row, never because an option exists.

| Item | Content | Filled at |
|---|---|---|
| L-1 final model | one entry of section 2 A with its refit run, chosen by the rule of section 8 | AG-LOCK |
| L-2 evaluation protocol | this protocol, by version and SHA-256; the metric set of section 5; the inference method of section 9 | AG-P4-0, confirmed at AG-LOCK |
| L-3 calibrator | Platt (section 6), its parameters fitted on the pooled OOF of the locked entry, their SHA-256 in the run manifest; the UD-28 handling of section 7 | AG-LOCK |
| L-4 artifact hashes | the SHA-256 of the locked refit, of its manifest, of the calibrator artifact and of this protocol, each named by the row or manifest that records it; the SHA-256 of the reviewed opening command file is recorded in the AG-OPEN grant row OD-P4-9, not here, since that file is written after AG-LOCK (R40-1) | AG-LOCK |
| L-5 pre-registered criteria | the reading rules of section 10 for the single evaluation | AG-P4-0, confirmed at AG-LOCK |
| L-6 order | PHASE 3 plan §13, as contract §B rule 1 | unchanged |
| L-7 UD-27 resolution | the Owner's row OD-P4-10 resolving `[CHƯA CHỐT]` 2-4, never marked resolved because an option exists (OD-P3-10; S40-1) | before STEP 4.3 Pha 2, before any calibrated metric (R40-5) |

## 5. Metrics (`plan.md` PHASE 4; Lessmann et al. 2015 grouping, checked by STEP 4.1 [A1] [A2])

Computed on calibrated probabilities p (section 6), with y = 1 for default. On Development: per outer fold on the cross-fitted calibrated OOF, reported as the five values, their mean and SD, and on the pooled cross-fitted OOF; on the sealed test split: once, for the locked entry only. The column "In `plan.md`" separates the set `plan.md` names in three groups from its additions (S40-13).

| Group | In `plan.md` | Metric | Definition |
|---|---|---|---|
| classification | set | PCC | share of rows whose class at the cut-off c equals y; predicted default when p > c, as Lessmann [B1] (OD-P4-12, P7 (a)); c by section 6.4 |
| classification | set | KS | max over thresholds t of abs(F1(t) − F0(t)), F1 and F0 the empirical distributions of p for y = 1 and y = 0 |
| discrimination | set | AUC | probability that a random default has a higher p than a random non-default, ties counted one half (Mann-Whitney) (no checked source among the four originals [B6]) |
| discrimination | addition | Gini | 2 · AUC − 1 |
| discrimination | set | partial Gini | the Gini computed on the rows with predicted PD p ≤ b, with b = 0.4: restriction axis the predicted PD [B9], range b = 0.4 [B10]; this is the literal reading of the wording of [B10], not a checked normalisation: no checked source among the four originals for the normalisation [B11] (OD-P4-12, P1 (a) to P3 (a)); if the rows with p ≤ b hold only one class, partial Gini is reported as not available with that reason, on that set or bootstrap sample |
| discrimination | set | H-measure | Hand (2009), with a Beta(α, β) prior on the cost ratio; α = β = 2 [B12] [B13] (OD-P4-12, P4 (a)) |
| probability | set | Brier | mean of (p − y)² |
| probability | addition | log loss | − mean of [y · ln p + (1 − y) · ln(1 − p)], p clipped to [ε, 1 − ε], ε = 1e-15 (Q-P4-23 (a), 17:45) (no checked source among the four originals [B18]) |
| probability | addition | ECE | sum over ten equal-frequency bins of (n_b / N) · abs(mean p − mean y) in the bin (section 6.3) (no checked source among the four originals [B19]) |
| probability | addition | calibration intercept and slope | slope: the slope of the joint logistic fit of y on logit(p); intercept: the intercept of the fit with the slope fixed at 1 (logit(p) as an offset); no checked source among the four originals [B20] (OD-P4-12, P8 (a)); solver by Q-P4-29 (R40-4, R40-9) |
| ranking | addition | PR-AUC | average precision with step interpolation (no checked source among the four originals [B21]) |
| ranking | addition | lift and cumulative gain by decile | deciles of p by section 6.3, decile 1 = the highest p; lift = default rate in the decile / overall default rate |

Brier compared with the base rate is reported and never used as a gate. Unrounded values decide; reports show four decimals (UD-20).

## 6. Calibration (Q-P4-3, Q-P4-5)

This section registers the calibrator that DEC-031 requires, none having been attached in PHASE 3.

### 6.1 Calibrator family and fit

Platt only: p = σ(a · s + b). s is the raw margin (log-odds output) for LR + WOE, LR, XGBoost and LightGBM, and s = logit(clip(q, ε_RF, 1 − ε_RF)) of the RF probability q (RF has no raw margin: OD-P3-12 item P5; protocol v11 §21.2; R40-8), ε_RF `[CHƯA CHỐT]` (Q-P4-28; proposed ε_RF = 1/(2T), T the number of trees of that RF configuration, which adds no parameter). Whether the library's RF probabilities are hard-vote shares or averaged leaf class shares (weighted for rf-CW) is `[UNVERIFIED]` until STEP 4.2; q = 0 or 1 can occur either way (S40-10).

**Fit** (S40-4; the Owner's answer of 19:14): an unpenalised logistic regression of y on s with plain 0/1 targets (not Platt's smoothed targets), unweighted for every entry including the CW entries, solver `[CHƯA CHỐT]` and convergence tolerance `[CHƯA CHỐT]` (Q-P4-29; proposed: scikit-learn LogisticRegression, penalty None, solver lbfgs, tol 1e-8, max_iter 1000, the library's availability and behaviour `[UNVERIFIED]` until STEP 4.2; recorded in OD-P4-2; section 18; R40-4). A fit with a ≤ 0, or one that does not converge, in any fold or in the final fit, makes the entry not selectable; it is reported with the reason (section 8).

Platt is affine in log-odds, so reason codes summed in log-odds map onto score points for LR + WOE, LR, XGBoost and LightGBM; not for RF, whose s is non-linear in q and clipped (UD-25; S40-11). Isotonic is not fitted.

### 6.2 Fitting without leakage

The calibrator is fitted on out-of-fold predictions only. **Evaluation (cross-fitted):** for each outer fold k, the calibrator is fitted on the OOF rows of the four other folds and applied to fold k; the Development metrics of section 5 use these five applications. **Final calibrator:** one fit on all pooled OOF rows of the entry; it is the L-3 artifact of the locked entry. Seed 42 wherever a seed applies (OD-P3-39).

**Limitations, no change of method (S40-7):** the OOF scores of folds j ≠ k come from fold models trained on rows of fold k, so the calibrator of fold k depends indirectly on the labels of fold k; the pooled fit mixes the scores of five fold models whose scales can differ (different rounds per fold).

### 6.3 Binning (Q-P4-8)

Ten equal-frequency bins of p on the evaluation set: rows sorted by p ascending, ties broken by the order source of that set, cut into ten contiguous groups; when N is not a multiple of ten, the first N mod 10 bins in ascending order of p get one extra row (S40-14). Order source: the row order of `splits.json` for the Development folds and the pooled OOF; for the sealed test split, the order fixed by the opening command file and checked in its review, never read before AG-OPEN; whether `splits.json` lists those rows in a fixed order is `[UNVERIFIED]`. The same rule gives the deciles of section 5, decile 1 being the bin of the highest p.

### 6.4 Cut-off for PCC and KS reporting (Q-P4-25)

Reading (ii), as Lessmann [C3] (OD-P4-12, P5 (a)): the cut-off c is chosen so that the share of rows predicted as default (p > c, section 5) equals, as nearly as the scores allow, the Development default rate r of the committed aggregate: on the set of scores that sets c (below), c is the (k + 1)-th highest value of p, with k = round(r · N) kept within 1 and N − 1; a row tied with c is predicted non-default; the achieved share is reported as a rate next to r. Where c is computed (OD-P4-12, P6 (a)): one value of c per entry, computed once on the pooled cross-fitted calibrated OOF p of that entry (section 6.2) and carried unchanged to its five folds, its pooled OOF and, for the locked entry, the sealed test split (S40-12). Limitations recorded: the rate r is the default rate of all of Development, which includes the labels of fold k when fold k is evaluated, while Lessmann take the share from the training set [C4]; the sample of scores on which c is set has no checked source [C4]. Reading (i) of version 1 (predicted default when p ≥ r) is not used: no checked source [C3]. KS is reported over all thresholds and, separately, at the fixed c.

## 7. UD-28: pooled-OOF calibrator applied to the refit (Q-P4-6)

The final calibrator is fitted on OOF predictions of the five fold models and applied to the refit trained on full Development with the median rounds (OD-P3-32); the refit's scores can be more confident than those of the fold models, and no Development set is left to measure this without leakage. Handling: accepted and recorded as a limitation in the model card; a descriptive diagnostic compares the distribution of the refit's s on Development rows with that of the pooled OOF s (quantiles only, rounded, no gate); the calibration of the locked model on the sealed test split is reported, never used to change the calibrator.

The diagnostic is in-sample for the refit, which was trained on those rows, so it cannot separate the UD-28 shift from overfitting (strong for RF); the in-sample score vector is held in memory only and only rounded quantiles are written, as UD-59 kept such vectors out in PHASE 3 (S40-8).

## 8. Selection rule and gates (Q-P4-9, Q-P4-22; values `[CHƯA CHỐT]`)

**Gates, on cross-fitted calibrated OOF of each entry:** G1 pooled ECE ≤ `[CHƯA CHỐT]`; G2 pooled calibration slope in `[CHƯA CHỐT]`; G3 pooled calibration intercept in `[CHƯA CHỐT]` (S40-15: after cross-fitted Platt the pooled slope and intercept are close to 1 and 0 by construction, so G2 and G3 mostly detect fold-scale instability; a note for the Owner when filling OD-P4-5). An entry that fails a gate, or whose Platt fit has a ≤ 0 or does not converge (section 6.1), is not selectable and is reported with the reason.

**Rule (Q-P4-22, option (a)):** among the selectable entries, take the entry E with the highest mean per-fold AUC. Order the entries by simplicity: lr_woe-T, lr-T, rf-T, rf-CW, xgboost-T, lightgbm-T, lightgbm-CW. If E has a simpler selectable entry F such that Δ̄(E − F) ≤ SD_B over the five paired folds (DEC-026 as OD-P3-1), replace E by the simplest such F. The result is L-1. A difference smaller than the CV SD is never called an improvement (`plan.md` PHASE 4). Ties: exact equality of the unrounded mean per-fold AUC, resolved by the simplicity order (S40-16).

**Limitation (S40-6; the Owner's answer of 19:14):** within fold k the cross-fitted Platt map is increasing (a > 0), so the per-fold AUC of the calibrated OOF equals the per-fold AUC of the raw OOF published in STEP 3.7, and so do KS, PR-AUC and lift per fold; the main criterion of the rule was known when Q-P4-22 (a) was chosen. The Owner recorded at 19:14 that it was chosen with the STEP 3.7 per-fold AUC known; this is stated in this protocol, the model card and the thesis.

**If no entry is selectable:** STOP; the Owner decides before AG-LOCK; that decision is an amendment under section 1 with its own row, recorded and reported as a post-hoc choice in the model card and the thesis (S40-17). No gate is relaxed by the implementer.

## 9. Inference (UD-24; Q-P4-7)

Development CV stays descriptive: per-fold AUC, paired differences, Δ̄, SD_B, SD_A (OD-P3-1, OD-P3-9); no test or p-value. On the sealed test split, for the locked entry only (S40-19): a 95 % CI for AUC by DeLong's variance, and for Gini the same interval mapped through 2 · AUC − 1; for KS, PCC, partial Gini, H-measure, Brier, log loss, ECE, PR-AUC, lift and gain by decile, and the calibration intercept and slope, a percentile case-bootstrap 95 % CI over the rows of the sealed test split, B = 2000 (Q-P4-23 (a), 17:45), seed 42; ECE and the deciles are re-binned inside each bootstrap sample. No model comparison is made on the sealed test split. DeLong is implemented without a new dependency (directive D15). DeLong, H-measure and partial Gini are tested in STEP 4.2 with hand-computed examples and loop oracles written in the tests; a published example is `[UNVERIFIED]` (DeLong 1988 and Hanley and McNeil 1982 have no original here; none of the four originals gives a DeLong or partial Gini example [E1] [E3]; Hand gives a partial H-measure example [E2]) and is recorded in the limitations of the thesis; STEP 4.1 found no original with a reproducible example before STEP 4.2 Pha 1 ended: Hand's example [E2] gives its curves only as a figure and states no class priors, so no test was added from it; this is not a reason for BLOCKED (OD-P4-12; Q-3 of `owner-words-phase4-step42-q1-q9-2226.txt`).

**Reading of the `plan.md` line on statistical testing (S40-18; the Owner's answer of 19:14):** the DEC-026 empirical rule on Development CV plus the DeLong CI of the locked model on the sealed test split are the reading of that line; recorded in row OD-P4-11 and stated in the thesis.

## 10. Reading rules for the single evaluation (L-5)

Every metric of section 5 is reported with its CI next to the Development CV band (mean ± SD of the five folds). A value outside the CV band is reported as a finding and a limitation, with no model, calibrator or threshold change (§13 "no change afterwards"). The calibration gates of section 8 are not re-applied as pass/fail on the sealed test split; their values there are reported.

## 11. Opening procedure (STEP 4.4)

1. The opening script refuses unless (S40-1, S40-2): the lock row OD-P4-6, the AG-OPEN grant row OD-P4-9, the UD-27 resolution row OD-P4-10 and the two F-01 rows are committed, each with its approval status: OD-P4-4 (case (1), recorded at AG-P4-0) and the later `OD-P4-n` row in which the Owner decides case (2) or (3) (OD-P4-4: "the opening script refuses without that row"); the protocol version in force equals the L-2 version (every STEP 4.1 amendment committed); every L-4 SHA-256 equals its recorded value; the opening command file equals the SHA-256 recorded in OD-P4-9 (R40-1); no prediction file of the opening exists; S-1 to S-3 PASS on the day. The feature-table SHA-256 recorded in row OD-P4-9 is extracted by a command from the existing seal record, never typed by hand, and it is the value that S-1 to S-3 check on the day of the opening (OD-P4-12; item 2 of `owner-words-phase4-step42-open-2323.txt`).
2. It loads the locked refit and the L-3 calibrator; the rows of the sealed test split pass only through the preprocessing fitted inside the locked refit, nothing is fitted on them (DEC-029; S40-20; a test of this path in STEP 4.2 Pha 2); it reads the sealed test split once, writes the calibrated predictions of the locked model to one file, records its SHA-256, and only then computes every metric from that file.
3. **Event (S40-3):** the opening event and the unlock count 1 start at the first read of the sealed test split. A recomputation from the prediction file is not a second opening. A crash before the prediction file exists permits at most one re-run of the same command file, unchanged, recorded in the same OD-P4-7 row with the crash log, and only if no prediction or metric was printed; any other case stops PHASE 4 for an Owner decision recorded as a deviation. The unlock log is written once, at the first read; on the permitted re-run, S-3 expects the count 1 and the event recorded by the crashed attempt, else STOP (R40-3).
4. The command file is reviewed independently before AG-OPEN (contract §B rule 10) and run by the Owner via the extractor that checks its SHA-256 against the value recorded in OD-P4-9 (R40-1).

## 12. Out-of-fold read location (design point 5 of `owner-words-phase4-step40-1d-1623.txt`)

PHASE 4 runs read out-of-fold files only at the location their source manifest gives, never a copy. STEP 4.3 Pha 1 re-runs the revalidation block right before the read; a `differs`, `missing` or `not listed` line stops the run before that file is used.

## 13. Open items

"Decided" below means decided by the Owner's answer, recorded at AG-P4-0 in row OD-P4-2 (S40-23 (f)).

| UD | Item | Status | Needed by |
|---|---|---|---|
| UD-24 | inference method | decided: section 9 (Q-P4-7) | AG-P4-0 |
| UD-25 | RF reason-code role | decided: RF stays a candidate; if locked, its reason codes are labelled approximate and non-additive (Q-P4-4) | AG-P4-0 |
| UD-26 | F-01 re-review | section 14; the Owner decides the case in row OD-P4-4 (Q-P4-24 (c)); the opening script refuses without it | no later than AG-LOCK |
| UD-27 | `[CHƯA CHỐT]` 2-4 | **[UNRESOLVED - SOURCE NOT IDENTIFIED]; the Owner states the items before AG-P4-0**; resolved by the Owner's row OD-P4-10 (lock item L-7), never marked resolved because an option exists (OD-P3-10; S40-1); if no source is found for items 2 to 4, OD-P4-10 resolves UD-27 by content: the Owner lists every `[CHƯA CHỐT]` item of the decision record by its topic, with no value, and states for each whether it bears on model selection, calibration, the metrics or the opening; an item that bears is decided in that row; an item that does not bear is recorded as not applicable to PHASE 4 with its reason (Owner, 20:00) | stated before AG-P4-0; OD-P4-10 before STEP 4.3 Pha 2 (R40-5); the opening script refuses without it |
| UD-28 | pooled-OOF calibrator on the refit | decided: section 7 (Q-P4-6) | AG-P4-0 |
| UD-19, UD-21, UD-22 | carried with their PHASE 3 status (OD-P3-180) | no PHASE 4 action proposed; recorded in the model card if relevant | AG-P4-CLOSE |
| UD-23 | `src/models/` file list | STEP 4.2 Pha 0 | STEP 4.2 |
| UD-51, UD-52 | thesis limitations (OD-P3-180) | limitation | model card |
| UD-56 | handoff structure | decided by OD-P3-73 as OD-P3-180 records it; OD-P3-73 not read by the review (S40-25), for the re-check | — |
| UD-58 constraint point | NOT AVAILABLE where §20 and §21.5 call a failed constraint BLOCKED (row OD378-7 item (1)) | limitation (Q-P4-20); not used in selection | model card |
| UD-59 | train-validation AUC gap | BLOCKED (OD-P3-72) | — |
| UD-61 | learning curves | pending the Owner; none in PHASE 4 | — |
| UD-71 | identifier-set check before the first fit | decided: closed by naming rows OD-P3-137 and OD-P3-138 of the PHASE 3 plan (Q-P4-21); protocol v11 §25 still reads `[PROPOSED]` (S38b-9); the two rows not read by the review (S40-25), for the re-check | AG-P4-0 |
| UD-73 | resampling scheme of option (d) | UNVERIFIED; option (d) not used | — |
| 21 local-only files | flagged by the P6-N1 scanner at lot 67 (Q4-4) | limitation | thesis |

## 14. F-01 re-review (UD-26; Q-P4-14 F-01 part; from existing records only, no recount)

**Obligation** (`docs/16-phase-2-handoff.md` line 165): an initial impact assessment of the gap in the whole-table M8 check `loan_customer_unique` (a loan whose rows include a missing `SK_ID_CURR` is not rejected), on the data and on model decisions; three cases kept apart: (1) not yet assessed: open; (2) the recorded assessment finds no effect on the data or on model decisions: the report is recorded and the Owner decides whether the remaining tracking moves to a maintenance checkpoint; (3) an effect is found: scope and impact recorded, the Owner decides the remedy before any affected decision or result is used. F-01 is not closed because a source states no effect on the data.

**Records read:** line 165 cites a journal source statement of no effect on the data; row OD-P3-4 records the Owner's conditional acceptance of the initial assessment, limited to historical evidence, with no recount in STEP 3.1 and a re-review before PHASE 4 if the obligation is still open or new evidence appears; OD-P3-180 carries UD-26 with that condition; the advisory session found no record of F-01 closed or of new evidence (`owner-words-phase4-f01-1723.txt`).

**Draft conclusion, for the Owner (Q-P4-24, option (c) chosen at 17:45):** on the records this session may read, the data part is assessed (the conditional acceptance of OD-P3-4); the model-decision part is not shown by these records. The Owner reads the STEP 3.1 F-01 four-level record (in `docs/17`, which no session may read) and decides: if it shows the assessment on model decisions with no effect, case (2), with the Owner's decision on the maintenance checkpoint; if it shows an effect, case (3); if it does not show the model-decision part, F-01 is case (1) for that part, open, and the Owner decides before AG-LOCK (S40-21). The decision is row OD-P4-4. No case is marked here.

## 15. Sources rule for STEP 4.1 (Q-P4-11; `owner-words-phase4-q11-1727.txt`)

A separate session may use the web only to download publicly available PDFs of the listed documents into `~/CREDIT09-local-drafts/phase4-sources/`, outside the repository, each recorded with its SHA-256; every citation is checked against the text of the downloaded PDF itself, with its page, never against a web summary; the two books come from the university library if the Owner can obtain them, otherwise they stay `[UNVERIFIED]`; nothing of the project is sent to any outside service. Unverified claims named in the project memory (the Kaggle reference figure, the KS and Gini practice bands, the six-metric set attributed to Lessmann, Siddiqi's anchor and PDO) enter no document unchecked. STEP 4.1 closes before AG-LOCK.

## 16. Publication rule (directive D9)

Only aggregate figures that cannot reveal the size of the sealed test split or of Development: rates, metrics, CIs and ratios, four decimals; no row count, bin count or class count; per-bin values of ECE and lift reported as rates only. D9 forbids exact sizes only (the Owner's answer of 19:14; S40-22): CIs and rates at four decimals are allowed, although they constrain the sizes approximately.

## 17. Version register

| Version | Commit | SHA-256 | Created by | Date |
|---|---|---|---|---|
| 1 | 368048ee61d4f9e3292765ec48d01b1bb77ebe84 | d724a68869cfe99537b8bcf95006d512e1dccb7b82371ef2aa0984cff2ee46d7 | OD-P4-3 | 2026-11-18 |
| 2 | `[CHƯA CHỐT]` | `[CHƯA CHỐT]` | OD-P4-12 | `[CHƯA CHỐT]` |

## 18. Open cells of this protocol (S40-9)

| Cell | Section | Filled by | Gate |
|---|---|---|---|
| G1 ECE ceiling, G2 slope band, G3 intercept band | 8 | row OD-P4-5 | STEP 4.3 Pha 0, before any calibrated metric |
| ε_RF | 6.1 | the Owner's answer to Q-P4-28, recorded in OD-P4-2 at AG-P4-0, or OD-P4-5 at STEP 4.3 Pha 0 | before the calibration run of STEP 4.3 Pha 2 |
| solver and tolerance of the Platt fit and of the calibration intercept and slope fits | 6.1, 5 | the Owner's answer to Q-P4-29, recorded in OD-P4-2 (R40-4) | AG-P4-0 |
| PCC cut-off reading and where c is computed | 6.4 | closed by OD-P4-12 (reading (ii); one c on the Development OOF) | before STEP 4.3 |
| partial Gini axis, range b, normalisation; H-measure prior | 5 | closed by OD-P4-12 (predicted-PD axis, b = 0.4, the literal reading with no checked normalisation source; Beta(2, 2)) | before STEP 4.3 |
| order source of the sealed test split for ties | 6.3 | the opening command file and its review | AG-OPEN |
| UD-27 items and their resolution | 13 | the Owner's statement; row OD-P4-10 | stated before AG-P4-0; row before STEP 4.3 Pha 2 (R40-5) |
| F-01 case | 14 | row OD-P4-4 | no later than AG-LOCK |
| definitions of the calibration slope and intercept | 5 | closed by OD-P4-12 (protocol definitions kept, no checked source among the four originals) | before OD-P4-5 fills G3 |
| version register: commit, SHA-256, date | 17 | OD-P4-3 (version 1); OD-P4-12 at its commit (version 2) | AG-P4-0; the commit of version 2 |
