# PHASE 5 registered protocol

**Status:** Version 1, final text for commit, built in turn 2F of the session "Phase 5 Step 5.0" on 2026-11-21 (STEP 5.0 Pha 4) from `protocol-phase-5-draft-02.md` (SHA-256 ad6d1db066c42d9214dd014e247262ae0814968cf421cabb79585a32f8b53a44), the review changes `phase5-review-changes-draft-01.md` (a97c86285f2de27d867193b36f01f2aedff33836b4879d25c2549e5b5184f8d6) after the independent review `review-p50-protocol-report-draft-01.md` (bc044c7f2d90591c547664c6306f5fd95be0b42e62898ef273bae9867f87b2be, PASS WITH FINDINGS), and the Owner's values and decisions of 17:28 on 2026-11-21 (`owner-msg-phase5-step50-turn02f-1728.txt`), all kept outside the repository. Approved by the Owner at AG-P5-0 by the commit of this text as `plans/260925-roadmap-phase-0-10/protocol-phase-5.md` (row OD-P5-5 of the PHASE 5 contract). Sources of draft 02: `plan-phase5-draft-01.md` (5.0.1), `brainstorm-phase5-draft-02.md` (section 4), `questions-phase5-draft-01.md`, `owner-words-phase5-step50-q1-q14-1628.txt`, the structure of `protocol-phase-4.md` version 2 at HEAD, and `plan.md` PHASE 5. Section 15 lists every open cell. A cell not yet settled is `[CHƯA XÁC ĐỊNH]` and is filled by a committed `OD-P5-n` row at the gate section 15 names. No measured value, no count of the data and no hash of row OD-P4-6 or of a file under `artifacts/` appears here.

The sealed test split is the part of the data sealed since PHASE 2 and opened once in PHASE 4; PHASE 5 never reads it.

Labels: [SOURCE] read in a committed or named record; [INFERENCE] reasoning to be checked by the review; [UNVERIFIED] to be shown by a test in STEP 5.1.

## 1. Status, version and change rule

This protocol is registered at AG-P5-0 as version 1. Any change after that is an amendment: a new version with its own `OD-P5-n` row approved by the Owner, committed before the run it affects; a change of a rule or threshold after a result of the run it governs is known is refused, except a correction that changes no definition, gate or rule and is recorded as such. The start of every Pha recomputes the SHA-256 of the version in force against the version register (section 16) and stops on a mismatch (M1).

## 2. Handoff from PHASE 4 (row OD-P4-8) [SOURCE]

- **May use:** the locked refit of xgboost-T and its Platt calibrator, by the hashes of row OD-P4-6 checked by command before use; PHASE 4 protocol version 2; the model card; the published aggregates of STEP 4.3 and of the single opening.
- **Must preserve:** the unlock log at count 1 with its one event, and no further read of the sealed test split; the lock row, the grant row and PHASE 4 protocol version 2 unchanged; DEC-029; the same-person limitation.
- **Must not infer:** a significant difference between entries; a shift of the model from a value outside the Development band; reason codes from a model other than the locked entry.
- **Must revalidate:** the hashes of the refit, its manifest and the calibrator against OD-P4-6, and the protocol hash, before any PHASE 5 run.
- **Extension by row OD-P5-4 (a PHASE 5 row, not OD-P4-8 text):** for the comparison of section 11 only, the lr_woe-T refit of PHASE 3.

## 3. Locked entry and revalidation

- The explained model is the composition: preprocessing fitted inside the locked refit, the XGBoost booster of that refit, and the Platt map logit(p) = a · s + b of the L-3 calibrator (PHASE 4 protocol section 6.1), s the raw margin.
- Revalidation: the block of `phase5-revalidation-block-draft-01.md` (PASS at STEP 5.0 Pha 1, row OD-P5-3) is run by the Owner again right before the feature-name extraction of STEP 5.1 Pha 0 (Owner, 17:13 on 2026-11-21) and right before the first explanation run of STEP 5.2; a line other than equal is a STOP.
- In code: the loader extracts the four values from the lock token of row OD-P4-6 at HEAD, hashes the four files before loading and refuses on a mismatch, as the PHASE 4 opening script did.
- lr_woe-T (comparison only): revalidated by its own block under row OD-P5-4, written at STEP 5.1 Pha 0 and run by the Owner at STEP 5.2 Pha 1, before its first use.

## 4. Data scope

- Every run reads Development rows only, through the same split record the PHASE 4 runs used [SOURCE: PHASE 4 contract section B rule 2].
- The explanation entry point refuses, before any feature row is loaded, any row set other than Development, including a mixed row set, which is refused and never silently filtered; tests in STEP 5.1 prove both cases; the seal-marker scan of PHASE 4 is reused [INFERENCE: the scan exists in the PHASE 4 code; its name is fixed at STEP 5.1 Pha 0]. Before use, the Development feature file and the split record are checked by hash against their committed records. P5-C7 is shown by an unlock-log check in the form of S-3 (count 1, one event) in the preflight and in the postflight of STEP 5.2.
- The locked refit was trained on all Development rows: every explanation is in-sample; it explains the model function, not its generalisation; stated as a limitation (section 14).

## 5. Explainer (Q-P5-2 (a))

- Tree path-dependent TreeSHAP on the raw margin s of the XGBoost booster; no background set.
- Output space: the margin (log-odds before calibration).
- The library behaviour with the pinned versions is `[UNVERIFIED]` until the feasibility test of STEP 5.1 Pha 1 on synthetic models; a failure is a STOP for the Owner; no new dependency is added.
- The README states the SHAP and XGBoost version constraint already met by the pin [SOURCE].
- Implementation: the SHAP library TreeExplainer or the XGBoost contribution output, `[CHƯA XÁC ĐỊNH]` until named at STEP 5.1 Pha 0 by a committed `OD-P5-n` row; the tree range is read from the refit and is identical for the margin and for the contributions; both are tested on a synthetic model in STEP 5.1 Pha 1.

## 6. Platt composition and the additivity gate (Q-P5-4 (a), Q-P5-5 (a))

- **Composition** [INFERENCE]: TreeSHAP gives φ_0 + Σ_j φ_j = s(x). With logit(p) = a · s + b and a > 0 (PHASE 4 protocol section 6.1), the calibrated log-odds decompose as (a · φ_0 + b) + Σ_j (a · φ_j); each contribution keeps its sign.
- **Statistic, end to end:** for each row x explained, R(x) = abs( v(x) − ((a · φ_0 + b) + Σ_g a · Φ_g(x)) ), where Φ_g(x) is the contribution of source feature g after grouping (section 8), so the sum runs over the grouped source-feature contributions, and v(x) is the output of the unmodified PHASE 4 scoring function, named at STEP 5.1 Pha 0, called on the raw Development rows, with no intermediate shared with the explanation path. The gate statistic is the maximum of R over the rows explained in the additivity run.
- **Negative controls:** tests on synthetic models in STEP 5.1 Pha 1 show that R exceeds τ when a or b is perturbed, when the tree range differs, when two input columns are swapped, when a grouped column is dropped, and when the probability output space is used in place of the margin.
- **Which value v(x) is (Owner, 16:53 on 2026-11-21):** the calibrated log-odds a · s + b as output by the production path itself, if it gives them; otherwise logit(p_prod(x)), p_prod(x) the calibrated PD the production path gives. Which of the two applies is fixed at STEP 5.1 Pha 0 and recorded in an `OD-P5-n` row before STEP 5.1 Pha 1.
- **Gate:** PASS when the maximum ≤ τ, τ `[CHƯA CHỐT]` (section 15). τ is set by the Owner after the feasibility test on synthetic models of STEP 5.1 Pha 1 and before any Development run, by a committed `OD-P5-n` row (Owner, 17:13 on 2026-11-21, in place of the earlier decision to set τ at STEP 5.0 Pha 4). XGBoost computes margins and contributions in single precision, so τ cannot be tighter than the floating-point floor that test shows. FAIL is a STOP for the Owner; τ is never changed after the result is known.
- **Why end to end:** a check of the SHAP sum against the booster's own margin holds by construction and would be a decorative gate; the end-to-end statistic also detects a preprocessing mismatch, a wrong output space, or encoded columns left out of the grouping.
- **Numerical note** [INFERENCE]: logit(p) of a p close to 0 or 1 loses precision, which is why the calibrated log-odds are preferred when the production path gives them.
- **PHASE 6 commitment (Q-P5-5 (a)):** reason codes sum to the calibrated log-odds within τ, so log-odds scorecard points (affine in log-odds) sum exactly to the score before rounding; the rounding display rule is an open item of PHASE 6.

## 7. Rows explained (Q-P5-3 (c))

- **Local:** any Development row, computed on demand; R(x) of section 6 is computed for every local output, and an output with R(x) > τ is refused.
- **Global:** all Development rows, if the timing test fits within L minutes, L = 60 (Owner, 17:28 on 2026-11-21); else one simple random sample without replacement of Development rows over the order of the split record, drawn once with seed 42, size n = 50000 (Owner, 17:28 on 2026-11-21). The timing test: the projected time is the time per row on a synthetic model with the tree count and depth of the locked refit, multiplied by the Development size, computed in the Owner's Terminal and printed only as `fits` or `does not fit`. The choice is recorded in an `OD-P5-n` row before any real run.
- **Additivity run:** the same rows as the global run.

## 8. Grouping

- If the preprocessing of the tree branch expands one source feature into several model columns, the contributions of those columns are summed per source feature before ranking and display; additivity is preserved.
- Whether this occurs is `[UNVERIFIED]`: the session may not read the feature contract under `artifacts/`; STEP 5.1 determines it from the feature-name record of the Owner (Q-P5-9 (a)) and a test.

## 9. Reason codes (Q-P5-11 (a))

- For a row, the source features ranked by absolute contribution a · φ_j (after grouping), ties broken by the order of the feature-name record (Owner, 16:53 on 2026-11-21).
- The top k are shown with their sign (raises risk when the contribution to the log-odds of default is positive, lowers risk when negative), k = 4 (Owner, 17:28 on 2026-11-21).
- Reason codes shown to a user come from the locked entry only (OD-P4-8).

## 10. Business labels (Q-P5-10 (a))

- The labels follow DEC-059: English business labels from the official dataset description.
- Raw columns: the official English description, verbatim. At STEP 5.1 Pha 0 the session checks whether `docs/tu-dien-du-lieu.md` holds it verbatim; if not, it is taken from the official column description file by an Owner-run extraction, names and text only. Marked `official`, with its source line.
- Engineered features: the label families are enumerated by feature-name pattern at STEP 5.1 Pha 0 (for example single-column aggregations, ratios or differences of two columns, counts with no source column, has-history and missing-value flags, category levels after encoding, and the two-level aggregation month to loan to customer), each with a fixed template and a fixed aggregation vocabulary recorded in an `OD-P5-n` row; every label is generated by one function from the official text, marked `derived`, with its source line; no free-hand text.
- Feature names: from the Owner's feature-name record (Q-P5-9 (a)), extracted by a command written and run at STEP 5.1 Pha 0, before the dictionary.
- Coverage and form gate: every source feature after grouping (section 8) that can appear in a displayed reason code has a label; tests show that every label is the output of the label function, carries `official` or `derived` with its source line, and is not equal to, nor merely a reformatting of, the column name; the dictionary is keyed by source feature after grouping, not by model column.
- Dictionary file: `docs/business-labels.md` (Q-P5-13 (a)).

## 11. SHAP versus WOE (Q-P5-6 (a), Q-P5-7 (a))

- **Model:** the lr_woe-T refit under row OD-P5-4, comparison only; it is used inside a separate function that returns aggregates only; a test shows that the reason-code function refuses any model not loaded through the OD-P4-6 loader.
- **WOE contribution** [INFERENCE]: for logit = β_0 + Σ_j β_j · WOE_j(x), the contribution of feature j is β_j · (WOE_j(x) − mean of WOE_j over the rows explained), the linear-model SHAP value under feature independence; the report states this change of reference from the scorecard points β_j · WOE_j.
- **References and scale:** the WOE contribution uses the rows explained as its reference, β_j multiplying the model's actual input column (after any scaling of WOE); path-dependent TreeSHAP uses the training cover as its reference; with all Development rows the two references nearly coincide, with a sample they do not. lr_woe-T is uncalibrated; the three measures depend on ranks and signs only and are scale-free.
- **Shared source features:** the features both models use, mapped through the feature-name record; the mapping rule is `[CHƯA XÁC ĐỊNH]` until STEP 5.1 Pha 0.
- **Measures, descriptive only, on the same Development rows:**
  1. rank agreement of global importance (mean absolute contribution) on the shared source features: the Spearman rank correlation (Owner, 16:53 on 2026-11-21), ranks recomputed within the shared set, average ranks for ties; not reported, with the reason, when the shared set holds fewer than s_min features, s_min = 10 (Owner, 17:28 on 2026-11-21); the overlap is reported as the share of the source features of the locked model that are shared, not as a count;
  2. top-k overlap of local reason codes: per row, the top k of each model taken within the shared set; the share of the top k of one model found in the top k of the other, averaged over the rows, k as section 9;
  3. sign agreement: per row, the share of shared features whose contributions have the same non-zero sign in both models, averaged over the rows; a feature whose contribution is zero in either model on that row is left out of the denominator of that row (Owner, 17:13 on 2026-11-21); a row with no shared feature left in its denominator is left out of the average, and the share of rows left out is reported as a share, not a count (Owner, 17:28 on 2026-11-21).
- **No test, no p-value, no claim of a significant difference or that one explanation is better** (OD-P4-8). The qualitative part (post-hoc versus by design, auditability, stability) carries the thesis argument.

## 12. Runs and artifacts

- Each run writes a run manifest with the SHA-256 of every output under `artifacts/phase5/<step>/<run_id>/`, untracked; the manifest SHA-256 is named only by the contract row of its run.
- Runs: additivity, global, local (on demand, for the examples of section 13), comparison. Seed 42 wherever a seed applies.

## 13. Publication (Q-P5-8 (b))

- Published, four decimals, no count, no exception to the four-decimal rule: the global mean absolute contribution of the top m features in log-odds units, m = 20 (Owner, 17:28 on 2026-11-21); an aggregate bar chart of the mean absolute contribution of the top m features (Owner, 17:13 on 2026-11-21); the line `max R ≤ τ: yes` or `max R ≤ τ: no` with the value of τ; the three comparison measures.
- Thesis examples: three local explanations of Development rows, with no identifier and no raw feature value; each shows the base value a · φ_0 + b, the top k contributions with their labels and signs, the remainder of the other features as one line, and the calibrated PD, all rounded to four decimals. Rule (Owner, 16:53 on 2026-11-21): the three Development rows whose calibrated PD is closest to the 10th, 50th and 90th percentiles of the calibrated PD over the rows explained, the percentiles computed by linear interpolation; on a tie, the row that comes first in the order of the split record.
- Stays local: per-row contribution matrices, any local explanation not chosen above, any plot showing one point per row.
- Values reach documents by script from hash-checked files.

## 14. Limitations (recorded, no change of method)

- Explanations are in-sample for the refit (section 4).
- Attribution among correlated features follows the training cover of the trees (path-dependent TreeSHAP).
- Derived labels are composed, not official.
- The SHAP and WOE contributions use different models and feature sets; the measures describe agreement, not correctness.
- The rounding rule of score points is left to PHASE 6.
- The example rows are chosen by the in-sample calibrated PD of the refit, which can be more confident than the out-of-fold scale (UD-28); the published PD of an example is in-sample. Re-identification risk is low, with no identifier and no raw value shown, though the source dataset is public.

## 15. Open cells of this protocol

Each deferred cell of this section is filled by a committed `OD-P5-n` row carrying a token. The code reads τ, k, n, m, s_min and the choices of sections 5, 6, 7, 8, 10 and 11 from those tokens by command, and a run refuses when a row it needs is absent, as the PHASE 4 opening script did (section list confirmed by the Owner, 17:28 on 2026-11-21).

| Cell | Section | Filled by | Gate |
|---|---|---|---|
| τ, the additivity tolerance | 6 | the Owner, by a committed `OD-P5-n` row | after the feasibility test of STEP 5.1 Pha 1, before any Development run |
| k, reason codes shown: 4 | 9, 11 | the Owner, row OD-P5-5 | set at STEP 5.0 Pha 4 |
| L, the run-time limit deciding all rows or a sample: 60 minutes | 7 | the Owner, row OD-P5-5 | set at STEP 5.0 Pha 4 |
| n, the sample size if a sample is used: 50000 | 7 | the Owner, row OD-P5-5 | set at STEP 5.0 Pha 4 |
| m, the number of global top features published: 20 | 13 | the Owner, row OD-P5-5 | set at STEP 5.0 Pha 4 |
| s_min, the minimum shared-set size for Spearman: 10 | 11 | the Owner, row OD-P5-5 | set at STEP 5.0 Pha 4 |
| choice all rows or sample | 7 | an `OD-P5-n` row after the timing test | before any real run |
| v(x): calibrated log-odds of the production path or logit(p_prod) | 6 | an `OD-P5-n` row at STEP 5.1 Pha 0, by the rule of section 6 | before STEP 5.1 Pha 1 |
| the PHASE 4 scoring function used for v(x) | 6 | an `OD-P5-n` row at STEP 5.1 Pha 0 | before STEP 5.1 Pha 1 |
| the explainer implementation | 5 | an `OD-P5-n` row at STEP 5.1 Pha 0 | before STEP 5.1 Pha 1 |
| the label families with their templates and vocabulary | 10 | an `OD-P5-n` row at STEP 5.1 Pha 0 | before STEP 5.1 Pha 1 |
| whether `docs/tu-dien-du-lieu.md` holds the official English text verbatim | 10 | an `OD-P5-n` row at STEP 5.1 Pha 0 | before STEP 5.1 Pha 1 |
| shared-feature mapping rule | 11 | STEP 5.1 Pha 0 | before STEP 5.1 Pha 2 |
| name of the PHASE 4 seal-marker scan reused | 4 | STEP 5.1 Pha 0 | before STEP 5.1 Pha 1 |
| version register: commit, SHA-256, date | 16 | the row approving version 1 | AG-P5-0 |

## 16. Version register

| Version | Commit | SHA-256 | Created by | Date |
|---|---|---|---|---|
| 1 | `[CHƯA CHỐT]` | `[CHƯA CHỐT]` | OD-P5-5 | 2026-11-21 |

## 17. Open questions of this draft

1. Section 6, v(x): answered by the Owner (16:53): the rule of section 6; the choice fixed at STEP 5.1 Pha 0 by an `OD-P5-n` row.
2. Section 7, L: answered (16:53): set by the Owner at STEP 5.0 Pha 4, in minutes; set to 60 (17:28).
3. Section 11: answered (16:53): Spearman; the mapping rule deferred to STEP 5.1 Pha 0.
4. Section 13, example rows: answered (16:53): the rule of section 13.
5. Section 4, the seal-marker scan: answered (16:53): its name fixed at STEP 5.1 Pha 0.
6. Section 9, ties: answered (16:53): broken by the order of the feature-name record.
7. k, L, n, m, s_min: set by the Owner at STEP 5.0 Pha 4 (17:28): 4, 60 minutes, 50000, 20, 10; τ set after STEP 5.1 Pha 1 and before any Development run (17:13).
