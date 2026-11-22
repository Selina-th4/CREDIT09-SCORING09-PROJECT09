# PHASE 6 registered protocol

**Status:** Version 1, final text for commit (final-02), built in turns 2E and 2F of the session "Phase 6 Step 6.0" on 2026-11-22 (STEP 6.0 Pha 4) from `protocol-phase-6-final-01.md` (500f7f0c2da786a108735c088e7acfb562af506ba62c18b27ced3761b52a9700) and the Owner's decisions of 21:17 (`owner-msg-phase6-step60-turn02e-2117.txt`, b81cb7d3c81d451eb2c489a1a2b5a863441c01daa60b782fc098937aeb6916f1) and 21:21 (`owner-msg-phase6-step60-turn02f-2121.txt`, a9c68483883f0c69b1442bf0a478284c87a9a655f8ff24163565d00b85123ded). Final-01 was built in turn 2D from `protocol-phase-6-draft-02.md` (164a8690d121b23f2a5ea096a51bc6692a61abde2c69108e3f5ae291c04ddf80), the review changes `phase6-review-changes-draft-01.md` (09e5d819805654d3a05dd403acc02fbe2eee29cca37f216c979ccb8b0dc46c0d) after the independent review `review-p60-protocol-report-draft-01.md` (a8f88e9cb33a664cbb69fbcd01872f510714c6dded5cf9afb8c1732ed074fac1, PASS WITH FINDINGS), and the Owner's decisions of 21:02 (`owner-words-phase6-step60-review-2102.txt`, 58b8db422cfbecda5b19a25c11b392c7ed1aaebd5597f4d284c916fb2ce0e82a), all kept outside the repository. Approved by the Owner at AG-P6-0 by the commit of this text as `plans/260925-roadmap-phase-0-10/protocol-phase-6.md` (row OD-P6-2 of the PHASE 6 contract). Draft 02 was built from `protocol-phase-6-draft-01.md` (b3fccfc03b6ac588c796757ec0722069c3170cc59b6dbe00877ec6b4f21a1978) and the Owner's answers of 20:41 (`owner-words-phase6-step60-drafts-2041.txt`, ab4643f4ebc6d36d0da72cccbce43bb51ad71befad70c2a446f94c3b3d50fc71). Sources of draft 01: `plan-phase6-draft-01.md` (65cdbaf6fe8ff403f36ce50855e833b3b4fa2a61ce08e42c1d6152f6f468c8f4), `brainstorm-phase6-draft-01.md` (111405f9ebfc03562dc8c1e7c58aa1504ca4c1b48a0e279090365b1bcc6655c5), `questions-phase6-draft-01.md` (a7bf07bd368fbefb5af6c719c4b9e8b9dd1987d2118312b591aee86ae5bdc017) with the Owner's answers of 19:53 (each (a)), the Pha 1 result of the Owner's message of 20:03, the structure of `protocol-phase-5.md` version 1 at HEAD, and `plan.md` PHASE 6. Section 16 lists every open cell; a value of items 5 to 7 of the decision record is a named `[CHƯA CHỐT]` cell filled at STEP 6.1 by a committed `OD-P6-n` row; no value is proposed by a session. No measured value, no count of the data, no hash of row OD-P4-6 or of row OD-P5-14 and no hash of a file under `artifacts/` appears here.

The test split opened in PHASE 4 is never read in PHASE 6.

Labels: [SOURCE] read in a committed or named record; [INFERENCE] reasoning to be checked by the review; [UNVERIFIED] to be shown by a citation check or a test.

## 1. Status, version and change rule

This protocol is registered at AG-P6-0 as version 1. Any change after that is an amendment: a new version with its own `OD-P6-n` row approved by the Owner, committed before the run it affects; a change of a rule, a cell or a threshold after a result of the run it governs is known is refused, except a correction that changes no definition, gate or rule and is recorded as such. The start of every Pha recomputes the SHA-256 of the version in force against the value recorded in row OD-P6-2 of the PHASE 6 contract (section 17) and stops on a mismatch (M1).

## 2. Handoffs [SOURCE]

- **Row OD-P5-16, May use:** the locked refit of xgboost-T and its Platt calibrator by the hashes of row OD-P4-6 checked by command before use; PHASE 4 protocol version 2 and PHASE 5 protocol version 1; `src/explain/` at 49cf51891c3358417affc948b99b9ce6b944042c with its eight pins; `docs/business-labels.md`; the reason-code function with k = 4; the property that the base value plus the grouped contributions equal the calibrated log-odds of the production path within τ = 1e-03, so that points affine in log-odds sum from them before rounding; the published aggregates of the explanation report.
- **Must preserve:** the unlock log at count 1 with its one event and no read of the test split opened in PHASE 4; rows OD-P4-6, OD-P4-9 and both protocols unchanged; the label families; lr_woe-T for the comparison only; DEC-029 and the same-person limitation.
- **Must not infer:** a significant difference between explanations; a causal effect from a contribution; the generalisation of an in-sample explanation; a reason code from any model other than the locked entry; that rounded contributions sum exactly to a rounded score without the rule of section 6.
- **Must revalidate:** before any PHASE 6 run that uses reason codes, the PHASE 5 revalidation block, the eight pins and `docs/business-labels.md` at HEAD.
- **Row OD-P4-8** still binds: no further read of the test split opened in PHASE 4; no significance claim between entries; no shift claim from a value outside the Development band.
- **Row OD-P4-10:** items 5 to 7 of the decision record (PDO, anchor score and odds, achieved score range; number of risk grades; credit-limit parameters) are decided in PHASE 6; item 8 is left to PHASE 7.
- **Extension by row OD-P6-1 (a PHASE 6 row, not OD-P5-16 or OD-P4-8 text):** the D2 file of section 4, the cross-fitted calibrated out-of-fold file of xgboost-T of run `step43-calibration-01`, for the grade boundaries, the bad rate, the monotone gate and the lift only (the Owner, 21:02).

## 3. Locked entry and revalidation

- The PD of the product path is `src/models/opening.py::calibrated_predictions` on the locked refit and its Platt calibrator, loaded by the locked loader of `src/explain/` with its in-code hash check [SOURCE: `src/explain/tree_shap.py::production_value` at HEAD].
- The PHASE 5 revalidation block is run by the Owner right before the runs of STEP 6.3 and again right before run 4 (it printed `REVALIDATION: equal 4 of 4` at STEP 6.0 Pha 1, row OD-P6-1); a line other than equal is a STOP.
- No new model, refit or calibrator; Platt is affine in log-odds with a > 0 (PHASE 4 protocol section 6.1), which is what makes points additive.

## 4. Data scope and PD sources (Q-P6-7 (a), Q-P6-8 (a))

- **D1, product path, in-sample:** the calibrated PD of the locked entry on all Development rows, read through the Development-only guard of `src/explain/development_rows.py`; the refit was trained on these rows, so D1 is in-sample and its scores can be more confident than out-of-fold (UD-28, PHASE 4 protocol section 7). Used for the descriptive score distribution of the product path and for the simulated limits.
- **D2, out-of-fold:** the cross-fitted calibrated out-of-fold PD of xgboost-T, `xgboost-T/calibrated-oof.parquet` of run `step43-calibration-01` (columns row position, fold, label, probability), found at STEP 6.0 Pha 1 (row OD-P6-1); read only after its run manifest is hashed against the value extracted by command from the committed record named at STEP 6.2 Pha 0, and the file hashed against the digest that manifest lists; if no committed record holds the SHA-256 of that run manifest, D2 is not read and the Owner decides. Used for the grade boundaries, the bad rate by grade, the monotone gate and the lift.
- The scale of D2 is that of the five fold calibrators, not of the final calibrator; recorded as a limitation (section 15).
- No PHASE 6 run reads the test split opened in PHASE 4; block U (unlock count 1, one event) in the preflight and the postflight of STEP 6.3.

## 5. Score formula (Q-P6-3 (a), Q-P6-4 (a))

- odds of good to bad o = (1 − p) / p; score S = Offset + Factor · ln(o), with Factor = PDO / ln 2 and Offset = S_anchor − Factor · ln(o_anchor) [INFERENCE: standard algebra; the citation of the form is `[UNVERIFIED]` until STEP 6.1].
- Since ln(o) = − logit(p), S = Offset − Factor · logit(p); a higher score means a lower risk.
- PDO (cell C-1), S_anchor (cell C-2) and o_anchor (cell C-3) are the Owner's design choice, set by a committed `OD-P6-n` row at STEP 6.1, after the citation check and before any PHASE 6 run, never moved after a score of real data is seen; they are recorded as the Owner's choice, never as standard values.
- Computation in double precision from the calibrated log-odds of the product path, that is logit(p) of the calibrated PD p returned by `src/models/opening.py::calibrated_predictions`, the value v(x) of PHASE 5 (row OD-P5-7), computed as log(p) − log1p(− p) as `src/explain/tree_shap.py::logit` does; p equal to 0 or 1 refuses, and a refusal on any row stops the run for the Owner (the Owner, 21:02).

## 6. Points from reason codes and the rounding rule (Q-P6-6 (a))

- From the PHASE 5 parts [SOURCE: OD-P5-16; `explain_rows` returns `base` = a · φ_0 + b and the grouped `parts` = a · Φ_g]: base points P_0 = Offset − Factor · base; points of source feature g, P_g = − Factor · part_g. A feature that raises risk has negative points.
- Before rounding, P_0 + Σ_g P_g differs from S of the product path by at most Factor · τ, τ = 1e-03 [INFERENCE]; the PHASE 5 additivity run `step52-additivity-01` covered all Development rows and gave `max R ≤ τ: yes` (rows OD-P5-10 and OD-P5-14), so the bound holds for every Development row (the Owner, 21:02).
- Shown precision: cell C-4 (integer or a number of decimals), set by the Owner at STEP 6.1 (Owner, 19:53).
- Rule R3: the shown score S_r = S rounded to C-4; the shown base B_r = P_0 rounded to C-4; the top k = 4 features by absolute contribution (the PHASE 5 reason-code function and its tie order) shown with P_g rounded to C-4 each; one line "other features" = S_r − B_r − the sum of the shown rounded points, computed in integer units of the precision C-4 and so itself at the precision C-4. The shown lines sum to S_r by construction; the report states that the rounding difference and the difference of at most Factor · τ sit in the "other features" line.
- Rounding method: Python's `round` on the binary value, as the PHASE 5 publication (the Owner, 20:41), which rounds half to even; a property test shows that the printed lines sum to the printed score.

## 7. Score range and clip (Q-P6-5 (a))

- Range [S_low, S_high], cell C-5; README names 300 to 850 [SOURCE: README flow line]; the Owner confirms or sets it at STEP 6.1.
- A score outside the range is clipped to the nearer end and the row is flagged `clipped`; for a clipped row the reason codes are shown with their points marked approximate and the "other features" line is not shown.
- The share of clipped rows is reported as a share, for D1 and D2.

## 8. Risk grades (Q-P6-9 (a))

- Number of grades n_g, cell C-6; cut quantiles q_1 < … < q_(n_g − 1), cell C-7; both the Owner's (item 6).
- Run 1, label-blind: the score of every D2 row is computed by section 5 from its D2 probability, without its label; the cut points c_1 < … < c_(n_g − 1) are the quantiles q_i of those unrounded scores, by linear interpolation; the run reads the D2 file with an explicit column list that excludes the label (row position, fold, probability) and records the columns read in its run manifest, and its function refuses a label column (a test shows the refusal).
- If two cut points are equal, or any grade holds no D2 row, run 1 refuses and STOPs for the Owner (the Owner, 21:02); a property test covers tied inputs.
- The cut points are written into `src/config.py` by a commit with its own `OD-P6-n` row, before run 2 (the Owner, 21:02).
- Grade of a row by its unrounded (and unclipped) score (the Owner, 20:41): G1 for S < c_1, G_i for c_(i−1) ≤ S < c_i, G_(n_g) for S ≥ c_(n_g − 1); G1 is the worst grade (lowest scores).
- A cut point outside [S_low, S_high] is reported as computed, with a note; the grade is still assigned on the unclipped score.
- Grade names other than G1 to G_(n_g), if any, are the Owner's.

## 9. Monotone gate and its fallback (Q-P6-10 (a))

- On pooled D2: the bad rate of a grade is the mean label of its rows. PASS when the bad rate strictly decreases from G1 to G_(n_g); the gate line reads `PASS without merge` when no merge was made and `PASS after k merges` otherwise, k the number of merges (the Owner, 21:02).
- Fallback, fixed in advance: while an adjacent pair (G_i, G_(i+1)) has bad rate of G_(i+1) ≥ bad rate of G_i, merge the first such pair from G1 into one grade (its cut point removed) and recompute; the number of merges is reported; if fewer grades remain than cell C-14, the smallest number of grades accepted after merges, STOP for the Owner (the Owner, 21:02).
- The merged boundaries, if any, are written into `src/config.py` by a commit with its own `OD-P6-n` row before any later use; after the merges the grades are renumbered consecutively from G1 (the worst), and the map from the old grades to the new ones is recorded in that row (the Owner, 20:41), and the merged grades take the limit parameters by the rule of section 11; any other redesign is a protocol amendment reported as post-hoc with the number of attempts.
- Per-fold monotonicity (the five outer folds of D2) is reported as descriptive, never a gate.
- After the fallback the only failure is the STOP below C-14 [INFERENCE].

## 10. Distribution and lift measures

- Score distribution (`plan.md`: distribution, IQR, achieved range), for D1 and D2 separately: the first quartile, the median, the third quartile, the IQR, the achieved minimum and maximum of the unclipped scores (order statistics, each the value of one row, kept because `plan.md` asks for the used range; the Owner, 21:02), the share clipped.
- Per grade on D2: share of rows, bad rate, lift = bad rate of the grade / overall bad rate of D2.
- Per grade on D1: share of rows (descriptive).
- All are aggregates at four decimals, no count (section 14).

## 11. Simulated credit limit (Q-P6-11 (a))

- For a row of grade G_i: limit = 0 if G_i is a no-limit grade (cell C-11); else min(cap_i, m_i · income), rounded down to the unit of cell C-12 as floor(x / unit) · unit computed on `fractions.Fraction` values built from the binary inputs, so that no floating division decides the floor, with a property test at unit multiples; cap_i (cell C-8) and m_i (cell C-9) per grade; income is the application column of cell C-10; a row whose income is missing or not positive follows cell C-13.
- A grade made by a merge takes the limit parameters (cap, multiple and no-limit status) of the worse of the merged grades, the one with the lower index before the merge; no limit parameter is set again after a bad rate is seen (the Owner, 21:02).
- Always named simulated; no limit is an offer or a policy of any institution.
- The limit reads only the grade and the income field; the effect of income on groups is noted for the fairness audit of PHASE 11.
- Computed on D1 rows only (the product path; the Owner, 20:41); its distribution per grade is reported as the share with a non-zero limit and the median and IQR of the non-zero limits, at four decimals.

## 12. Code, purity and constants (Q-P6-12 (a), Q-P6-13 (a))

- `src/scoring/`: pure functions with no I/O: score from log-odds or PD; points with the rule of section 6; range rule; grade from cut points; limit; one composite function. Proposed modules `score.py`, `grades.py`, `limit.py`, list confirmed at STEP 6.2 Pha 0.
- Purity test: an AST test that every module of `src/scoring/` imports only from an allowed list (`math`, `fractions`, `dataclasses`, `typing`, `numpy`, `src.config`), calls none of `open`, `print`, `input`, `exec`, `eval`, `compile`, `breakpoint`, `__import__`, uses none of the numpy I/O names (`load`, `save`, `savez`, `savez_compressed`, `loadtxt`, `savetxt`, `genfromtxt`, `fromfile`, `tofile`, `memmap`), and that `src.config` itself imports nothing that does I/O; a runtime test calls each function with file and network access patched to raise; property tests on synthetic inputs (score decreasing in PD, points summing by the rule of section 6, clip, grade assignment at the cut points, limit caps and the rule of C-13, refusal of p outside (0, 1)).
- The single source of record of every constant, the cells and the data-derived cut points and merged boundaries included, is `src/config.py` (README; `plan.md` principle 3), read and edited by a session only after an Owner row at STEP 6.2 Pha 0; the `[P6 …]` tokens of the committed rows record the Owner's approval of each value; `score_bands.json` is a generated export written by a run of STEP 6.3, its SHA-256 in the run manifest, never a second source; `plan.md` names `artifacts/score_bands.json`, while this protocol writes it inside its run folder so that every export has a run manifest; PHASE 8 reads the constants from the tracked `src/config.py`, never from the untracked export (the Owner, 21:02).
- Run commands live outside `src/scoring/`, read the values from `src/config.py`, compare them with the committed tokens, and refuse when a cell they need is absent or the two differ; a test makes the same comparison (the Owner, 21:02).
- Reused, unmodified: the locked loader, `explain_rows`, the reason-code function, the Development-only guard; no new dependency.

## 13. Runs and artifacts

- Run 1 `step63-boundaries-01`: label-blind cut points on D2 scores, the D2 file read without its label column.
- Run 2 `step63-grades-01`: bad rate, monotone gate with fallback and lift on D2, after the cut points are in `src/config.py` by their commit.
- Run 3 `step63-distribution-01`, after any merged boundaries are in `src/config.py` by their commit: score distributions on D1 and D2, clip shares, grade shares on D1, simulated limits on D1, the export `score_bands.json`.
- Run 4 `step63-examples-01`, after run 3 and right after the PHASE 5 revalidation block: the worked examples of section 14 (the Owner, 21:02).
- Run names approved by the Owner at 20:41; each run writes a run manifest with the SHA-256 of every output under `artifacts/phase6/step-6-3/<run_id>/` of the artifacts root `artifacts/` of the repository (the Owner, 20:41), untracked; the manifest SHA-256 is named only by the contract row of its run; seed 42 wherever a seed applies.
- Re-run rule as row OD-P5-12: a run that printed a refusal or an error and left no run folder may be re-run once with the same run ID after its cause is recorded; a run is never re-run to change its result.

## 14. Publication (Q-P6-14 (a))

- Published by script from hash-checked files, four decimals, no count: the formula and the Owner's cells C-1 to C-14; the cut points; per grade on D2 the share, bad rate and lift; the gate line and the number of merges; the distribution measures of section 10; the limit summaries of section 11; worked examples in the PHASE 5 form (no identifier, no raw feature value), each with the shown score, the base, the top k points with their labels, the "other features" line, the grade and the limit, the limit amount shown only when it equals the cap of its grade or zero and otherwise written "income-based, amount not shown" (the Owner, 21:02).
- Example rows by the rule of PHASE 5 protocol section 13: the three Development rows whose calibrated PD of the product path is closest to the 10th, 50th and 90th percentiles of that PD over the rows, the percentiles by linear interpolation; on a tie, the row that comes first in the order of the split record (the Owner, 21:02).
- Stays local: per-row scores, grades, points and limits, the achieved minimum and maximum of section 10 being the one exception; `score_bands.json`; every run output.
- The report is the new file `docs/scoring-report.md` (the Owner, 20:41), a forbidden read for every later session unless an Owner row allows it.

## 15. Limitations (recorded, no change of method)

- D1 is in-sample for the refit; its distribution is descriptive.
- D2 comes from the five fold models, not the refit, and uses the scale of the five fold calibrators, not of the final calibrator applied by the product path; grades and bad rates are measured on D2 and applied to D1 scores.
- The citation of the scorecard form may stay `[UNVERIFIED]`; the values are the Owner's design choice.
- Clipped rows have approximate points.
- The "other features" line carries the rounding difference and a difference of at most Factor · τ.
- The limit depends on one income field; its effect on groups is left to PHASE 11.
- Everything is simulated, not an official score or credit policy.
- The default rate by PD decile of the same D2 was computed in PHASE 4 (lift by decile on the pooled cross-fitted calibrated out-of-fold predictions, PHASE 4 protocol version 2 section 5) before the number of grades and the cut quantiles are chosen, so the monotone gate on grades aligned with those deciles can be largely known in advance; the row filling C-6 and C-7 states which PHASE 4 results the Owner knew when choosing, and the thesis states it (the Owner, 21:02).
- The same-person limitation, carried from section 2.
- DEC-029, carried from section 2.
- The limit summaries of section 11 reflect the income distribution of Development, noted for PHASE 11.

## 16. Open cells of this protocol

Each cell is filled by a committed `OD-P6-n` row carrying a token whose prefix starts with `[P6 `, which records the Owner's approval, and its value is written in `src/config.py`, the single source of record (section 12); the code reads `src/config.py`, compares it with the tokens and refuses when a row it needs is absent or the two differ.

| Cell | Content | Section | Filled by | Gate |
|---|---|---|---|---|
| C-1 | PDO `[CHƯA CHỐT]` | 5 | the Owner, `OD-P6-n` | STEP 6.1, before any PHASE 6 run |
| C-2 | anchor score S_anchor `[CHƯA CHỐT]` | 5 | the Owner | STEP 6.1 |
| C-3 | anchor odds o_anchor (good to bad) `[CHƯA CHỐT]` | 5 | the Owner | STEP 6.1 |
| C-4 | shown precision of the score and the points: integer or number of decimals `[CHƯA CHỐT]` | 6 | the Owner (19:53) | STEP 6.1 |
| C-5 | score range S_low, S_high `[CHƯA CHỐT]` (README names 300 to 850) | 7 | the Owner | STEP 6.1 |
| C-6 | number of risk grades n_g `[CHƯA CHỐT]` | 8 | the Owner, stating which PHASE 4 results were known (section 15) | STEP 6.1 |
| C-7 | cut quantiles q_1 to q_(n_g − 1) `[CHƯA CHỐT]` | 8 | the Owner, stating which PHASE 4 results were known (section 15) | STEP 6.1 |
| C-8 | limit cap per grade `[CHƯA CHỐT]` | 11 | the Owner | STEP 6.1 |
| C-9 | income multiple per grade `[CHƯA CHỐT]` | 11 | the Owner | STEP 6.1 |
| C-10 | the income field (application column) `[CHƯA CHỐT]` | 11 | the Owner | STEP 6.1 |
| C-11 | the no-limit grades `[CHƯA CHỐT]` | 11 | the Owner | STEP 6.1 |
| C-12 | the rounding unit of the limit `[CHƯA CHỐT]` | 11 | the Owner | STEP 6.1 |
| C-13 | the limit of a row whose income is missing or not positive `[CHƯA CHỐT]` | 11 | the Owner | STEP 6.1 |
| C-14 | the smallest number of grades accepted after merges `[CHƯA CHỐT]` | 9 | the Owner (21:02) | STEP 6.1 |
| cut points c_1 to c_(n_g − 1) | from run 1 | 8 | `OD-P6-n` row | before run 2 |
| merged boundaries, if any, with the map of old to new grades | from run 2 | 9 | `OD-P6-n` row | before any later use |
| committed record of the D2 manifest SHA-256 | `[CHƯA XÁC ĐỊNH]` | 4 | the Owner (20:41: at STEP 6.2 Pha 0) | STEP 6.2 Pha 0 |
| allowance to read and edit `src/config.py` | `[CHƯA XÁC ĐỊNH]` | 12 | the Owner | STEP 6.2 Pha 0 |
| module list of `src/scoring/` | proposed | 12 | STEP 6.2 Pha 0 | before STEP 6.2 Pha 1 |
| version register: commit, SHA-256, date | | 17 | the row approving version 1 | AG-P6-0 |

Validation of the cells, each with a refusal test: PDO > 0; o_anchor > 0; S_low < S_high; n_g ≥ 2; n_g − 1 cut quantiles, strictly increasing, each inside (0, 1); C-14 an integer between 2 and n_g; every per-grade cell of length n_g; caps and multiples not negative; the rounding unit > 0; the no-limit grades and the grades of every per-grade cell named among G1 to G_(n_g); a refusal on any cell or any row stops the run for the Owner.

## 17. Version register

| Version | Commit | SHA-256 | Created by | Date |
|---|---|---|---|---|
| 1 | commit recorded in the STEP 6.0 closure journal entry | SHA-256 recorded in row OD-P6-2 of the PHASE 6 contract | OD-P6-2 | the date of that commit |

## 18. Questions of draft 01, answered by the Owner at 20:41

Source: `owner-words-phase6-step60-drafts-2041.txt` (ab4643f4ebc6d36d0da72cccbce43bb51ad71befad70c2a446f94c3b3d50fc71).

1. Section 6, the rounding method: answered, Python's `round` as in PHASE 5 (the Owner, 20:41).
2. Section 8, the score a grade is assigned on: answered, the unclipped score, as draft 01 (the Owner, 20:41).
3. Section 9, the names of merged grades: answered, renumbered consecutively from G1 (the worst), with the map of old to new grades in the `OD-P6-n` row of the merged boundaries (the Owner, 20:41).
4. Section 11, the rows of the limit: answered, D1 only, as draft 01 (the Owner, 20:41).
5. Section 13, the run names: answered, `step63-boundaries-01`, `step63-grades-01`, `step63-distribution-01`, as draft 01 (the Owner, 20:41).

Still open after these answers: the cells C-1 to C-13 (the Owner, STEP 6.1); the cut points and any merged boundaries (rows after runs 1 and 2 of STEP 6.3); the committed record of the D2 manifest SHA-256 and the allowance for `src/config.py` (the Owner, STEP 6.2 Pha 0); the module list (STEP 6.2 Pha 0); the version register (AG-P6-0).
