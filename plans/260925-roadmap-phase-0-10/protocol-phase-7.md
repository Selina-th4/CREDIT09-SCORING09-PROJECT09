# PHASE 7 registered protocol

**Status:** Version 1, final text for commit (final-01), built in turn 1D of the session "Phase 7 Step 7.0" on 2026-11-24 (STEP 7.0 Pha 4) from `protocol-phase-7-draft-02.md` (2053080bcc6da7261d777bb0fb10a8a28b998094c151bc59ae62c25f0430b630), after the independent review of draft 01 `review-p70-protocol-report-draft-01.md` (cb8190bf063b04e3e1bbf33b00c6ca5441e72b000c3bbf2a9fa1fb243d5836f2, PASS WITH FINDINGS, R70-1 to R70-18) and the Owner's decisions of 16:50 (`owner-words-p70-review-decisions-1650.txt`, 87e4a65e5d08575577111e2df81725915e0373c87975613e7ce62b18f991b689); the changes from draft 01 are listed in `p70-review-changes-01.md` (f2263b20f190575219983f3019b467544ef58221a119fb8f9a1d0323b804b0dd) and those from draft 02 in `p70-final-changes-01.md`, all kept outside the repository. Approved by the Owner at AG-P7-0 by the commit of this text as `plans/260925-roadmap-phase-0-10/protocol-phase-7.md` (row OD-P7-2 of the PHASE 7 contract). Sources of draft 01 (`protocol-phase-7-draft-01.md`, 3017b51299aa046a3654325cf0d9bae9d1cd8b64c2ba23228d3b806e1da628b2): `plan-phase7-draft-01.md` section 4, `brainstorm-phase7-draft-01.md`, `questions-phase7-draft-02.md` (07a1c6ae7de2b2dffae996a9618354e22b90090ea03ffc3e475777800268ccbc) with the Owner's answers of 16:16 (`owner-words-p70-answers-1616.txt`, 0e2e1d3d8b59c3b667f0cfb74b5e7bfbdc3ddbfae2ca95659d3208db018d5cc7), the structure of `protocol-phase-6.md` version 1 at HEAD, and `plan.md` PHASE 7. Every bound, interval, level list and code list of What-if is a named `[CHƯA CHỐT]` cell of section 15, filled by a committed `OD-P7-n` row; no value is proposed by a session. No measured value, no count of the data, no cut point and no hash of row OD-P4-6, of row OD-P5-14 or of a file under `artifacts/` appears here.

The test split opened in PHASE 4 is never read in PHASE 7.

Labels: [SOURCE] read in a committed or named record; [INFERENCE] reasoning to be checked by the review; [UNVERIFIED] to be shown by a read, a test or the Owner.

## 1. Status, version and change rule

This protocol is registered at AG-P7-0 as version 1. Any change after that is an amendment: a new version with its own `OD-P7-n` row approved by the Owner, committed before the run it affects; a change of a rule, a cell or a code after a result of the run it governs is known is refused, except a correction that changes no definition, gate or rule and is recorded as such. The start of every Pha recomputes the SHA-256 of the version in force against row OD-P7-2 (section 16) and of the PHASE 4, 5 and 6 protocols against their registered values, and stops on a mismatch (M1).

## 2. Handoffs [SOURCE]

- **Row OD-P6-11, May use:** the pure functions of `src/scoring/` with their SHA-256 of row OD-P6-4, `assessment.assess` as the one scoring path of What-if; the cells and cut points as written in `src/config.py`, read only after `scoring_runs.compare_with_tokens` and `committed_cut_points` pass; rule R3, the clip rule, the grade rule on the unclipped score and the limit rule (PHASE 6 protocol sections 6 to 8 and 11); the handoff of row OD-P5-16 unchanged.
- **Row OD-P6-11, Must preserve:** PHASE 6 protocol version 1 and rows OD-P6-1 to OD-P6-11 unchanged; no cell, cut point or rule changed after a result is known; `score_bands.json` never a source; `src/scoring/` pure with its purity test; the score and the limit always called simulated; rows OD-P4-6, OD-P4-8, OD-P4-9 and the three protocols unchanged; the label families; DEC-029 and the same-person limitation; the unlock log at count 1 with its one event.
- **Row OD-P6-11, Must not infer:** an official score, a credit policy or an offer; a causal effect of income or of a reason code; that the points of a clipped row sum to its shown score; and every other item listed there.
- **Row OD-P6-11, Must revalidate before any PHASE 7 use:** section 3.
- **Row OD-P5-16:** the locked refit of xgboost-T and its Platt calibrator by the hashes of row OD-P4-6 checked by command; `src/explain/` at 49cf51891c3358417affc948b99b9ce6b944042c with its eight pins; `docs/business-labels.md`; the reason-code function with k = 4; base plus grouped contributions equal the calibrated log-odds within τ = 1e-03.
- **Row OD-P4-8:** no further read of the test split opened in PHASE 4; no significance claim; no shift claim from a value outside the Development band.
- **Row OD-P4-10, item 8 of the decision record:** the fields editable in What-if, the hard valid ranges, the warning ranges and the refusal rules are decided in PHASE 7. The Owner reads item 8 in `docs/quyet-dinh-da-chot.md` alone and states it in words at STEP 7.1, before the design cells (Q-P7-2 (a)).
- **Not used:** the published aggregates of `docs/scoring-report.md`; no read row is asked [INFERENCE: What-if needs none of them].

## 3. Locked entry and revalidation

- The calibrated log-odds of a row are v(x) of `src/explain/tree_shap.py::explain_rows`, the logit of `src/models/opening.py::calibrated_predictions` on the locked refit and its Platt calibrator, loaded by the locked loader of `src/explain/` with its in-code hash check [SOURCE: `tree_shap.py` at HEAD].
- Revalidation (row OD-P6-11), at STEP 7.0 Pha 1 (Q-P7-19 (a)) and again in the preflight of the check run (section 12): M1; the four values of row OD-P4-6 (the PHASE 5 revalidation); the eight pins of `src/explain/`; the SHA-256 of the PHASE 6 code files of row OD-P6-4 other than `src/config.py`; `docs/business-labels.md` at HEAD covering every source feature; the cells, cut points and merged grades of `src/config.py` against the committed tokens; the unlock log. A line other than equal is a STOP.
- **STEP 7.0 Pha 1, as done:** the session's lines `p70-pha1-session-lines-01.md` (c0473f633056cb2205e60a55d3a2ceb1e5973172eb3b328a6d14d4ff86da0b64, `SESSION LINES: equal 11 of 11`) and the Owner's block `p70-pha1-owner-block-advisor-01.sh` (c2e5d94d4388f776a036ee8220d02da045dbccd6db1faf530fb1ff4d4fd60367), run once by the Owner at about 16:44, 21 lines all equal ending `PHA 1 BLOCK: all equal` and `block exit: 0`, recorded in `p70-pha1-owner-screen-paste-01.txt` (24898eb12f2d279398d8a58e113af35ef10fa360e79920bd6e2a1f711c87fa92). The reference values are those the block holds: the four values of the lock token of row OD-P4-6 read at HEAD by the block, the eight pins of `src/explain/` and the five PHASE 6 scoring files written in the block, the committed `[P6 …]` tokens read at HEAD by `scoring_runs`.
- **Order of STEP 7.0 Pha 1 (the Owner):** section 2 of message 1B (`phase7-step70-msg-1B-advisor-01.txt`, be39b4a8fa1e4b5c6b75260025acd84bffb821f1abd9fd3f2fc1b361bb045a71), approved by the Owner at about 16:18, then changed by the Owner at about 16:30 ("Làm song song"): the Owner's Pha 1 block runs in parallel with Pha 2 and Pha 3, and every one of its lines must be equal before the AG-P7-0 commit.
- No new model, refit, calibrator or dependency.

## 4. Data scope

- Tests: synthetic models and synthetic rows only, with a synthetic locked entry built as the PHASE 5 and PHASE 6 tests build theirs [UNVERIFIED: the helper is named at STEP 7.2 Pha 0].
- Real data: Development rows only, read through the Development-only guard of `src/explain/development_rows.py`, in the one check run of section 12, label-blind as section 12 states; per-row outputs stay local.
- The test split opened in PHASE 4 is never read; block U (unlock count 1, one event) in the preflight and the postflight of the check run.
- Demo fixtures and thesis examples: synthetic profiles only (Q-P7-14 (a)); a Development row is never shown with a raw value.

## 5. Field classes (Q-P7-3, Q-P7-4 (a))

- **Never editable**, refused with a code (section 7): (1) the key and the label; (2) the fairness-only columns, excluded from the predictors by `src/features/application.py::block_columns`; (3) every predictor of the six other blocks of the feature table (bureau, bureau balance, previous applications, instalments, POS, card), with their has-history and missing flags; (4) every derived or engineered predictor; (5) the external scores, age and other personal attributes the applicant cannot change, region ratings, document and contact flags and the building statistics (Q-P7-4 (a)).
- **Editable:** the list of cell W-1, set by the Owner at STEP 7.1: the list of item 8 if it names fields, otherwise the loan terms and income set (income, the limit field of cell C-10; credit amount; annuity; goods price) (Q-P7-3, (c) else (a)); column names checked against `docs/business-labels.md` and the feature-name record at STEP 7.1.
- The income field feeds both the model input and the limit input of `assess`; one edited value is used for both.

## 6. Bounds, levels, missing values and cross-field rules (Q-P7-5 to Q-P7-8)

- Per editable numeric field: one closed hard interval (cell W-2), its structural rules (integer or not, sign; cell W-3), and one closed inner interval W-4, inside the hard interval; a value inside the hard interval and outside W-4 is accepted with the warning `value-outside-warning-range`; a value at an end of W-4 does not warn.
- Per editable categorical field: the allowed levels (cell W-5).
- A missing value as an edit is refused; a base row whose field is missing may be edited to a value (Q-P7-7 (a)).
- Cross-field rules: a short list set by the Owner (cell W-6), each a warning, never a refusal (Q-P7-8 (b)).
- No end of W-2 or W-4 is copied from an order statistic or quantile of any data; each is a business value the Owner states, and the row filling it says which source class informed it, with no data value.
- Sources the Owner may show for each bound (Q-P7-6 (a)): the official description in `docs/business-labels.md` (the only one a session reads); `docs/01-khao-sat-application-train.md` and `docs/05-temporal-semantics.md`, read by the Owner alone; the names-only record W-9, which takes the dtype and the levels from the feature contract and the presence of a clip from the fitted preprocessing of the refit, names only, run by the Owner; business plausibility and the limit cells.
- Every cell is filled by a committed `OD-P7-n` row with a `[P7 …]` token before the check run, written into the PHASE 7 block of `src/config.py` (section 11), and never moved after a result is seen.

## 7. Refusal and warning codes (Q-P7-9 (a))

- Kebab-case strings; every reason found is returned together. Order: scenario codes first, then field codes in request order, then base-row codes, then evaluation codes.
- Per-field check chain: type, finite, integer, missing, range, level; a failed step stops the steps after it for that field.
- Reachable cases: an empty edit list is the identity scenario with `no-change`; a field given twice is refused with `field-duplicated`; classes 1 and 2 of section 5 get `field-not-a-predictor`, classes 3 to 5 `field-not-editable`; bool and numpy values follow the type step; an integer-valued float for an integer field follows the integer step as written at STEP 7.2 Pha 0; `no-change` is per scenario.
- Proposed names, the final list being cell W-7: scenario input `scenario-malformed`, `field-unknown`, `field-duplicated`, `field-not-a-predictor`, `field-not-editable`, `value-type-malformed`, `value-not-finite`, `value-not-integer`, `value-missing-not-allowed`, `value-below-hard-range`, `value-above-hard-range`, `level-not-allowed`; base row (the engine) `base-row-malformed`, `predictor-column-missing`; base row (the run command `whatif_runs.py`, the Development-only guard) `base-row-not-development`; evaluation, carried unchanged, `residual-above-tau`, `production-value-not-finite`, `model-not-loaded-through-the-locked-loader` and every reason of `assess`.
- Warnings (the result is returned): `value-outside-warning-range`, `value-beyond-model-clip` (computed by the code from the fitted state, printing no threshold), `cross-field-<rule>` for each rule of W-6, `score-clipped`, `limit-excluded`, `no-change`.
- Evaluation codes and `score-clipped` carry a side tag (`base` or `scenario`).

## 8. Building the scenario row (Q-P7-11 (a))

- The application block of the feature table is an identity copy of the application columns minus the excluded source columns [SOURCE: `src/features/application.py`, `transform_ref` identity, `derived_from` empty]; the assembled table is a key-aligned concatenation of seven blocks with no computation [SOURCE: `src/features/assemble.py`].
- The scenario row is the base feature row with the edited identity predictors replaced. The scenario row holds the predictor columns only. A guard test shows that every editable field is such a predictor and that no predictor of any block is derived from it; if the guard fails, the row is rebuilt by `application.build_block` and `assemble.assemble` with the six other blocks unchanged, by an amendment.
- Model-side derived columns (encodings, missing indicators, any clip) are recomputed by the refit's own fitted `transform` inside `explain_rows` and `opening.calibrated_predictions`, the same code and fitted state as the model pipeline [SOURCE: `tree_shap.py::transformed`].

## 9. Evaluation path (one scoring path)

- Base and scenario rows pass through the same calls: `explain_rows(entry, rows, tau)` with τ of row OD-P5-16; `reason_codes(entry, names, parts_row, order, k)` with k = 4 and the order of the feature-name record; `assess(value, base, chosen, income, cells=..., cut_points=...)` with the cells and cut points read by the run command from `src/config.py` after `compare_with_tokens` and `committed_cut_points`, `old_to_new` none (no merged grade, row OD-P6-9) [SOURCE: rows OD-P6-9, OD-P6-11].
- `src/explain/whatif.py` reaches the score, the grade and the limit only through `assess`; it imports neither `score`, `grades` nor `limit`, and holds no log, exponent or scorecard arithmetic.
- The points of an edited field outside the top four are read from a separate call of `assess` on the same row, with `chosen` holding that field's grouped part; their difference is a subtraction of two outputs of `assess`; a test shows it equals the points of that field when it is in the top four.
- Reason codes of the scenario come from the locked entry only; a residual above τ refuses.

## 10. Difference (Q-P7-12 (a))

Per scenario: the shown and the unclipped score of each side and their differences; the clip flags; the grade of each side; the limit of each side, its excluded flag and the difference; the top four reason codes of each side with their sign words and points, as added, removed and kept; the points change of each edited field, also outside the top four (section 9); the warnings; the statement that the result is simulated and is a model response, not a cause.

## 11. Purity, tests and constants (Q-P7-10 (a), Q-P7-15 (a))

- `src/explain/whatif.py`: pure functions; the entry, rows, cells, cut points and What-if cells are parameters; no file, network or print. A static test (allowed imports; none of `open`, `print`, `input`, `exec`, `eval`, `compile`, `breakpoint`, `__import__`; no numpy or pandas I/O name) and a runtime test with file and network access patched to raise, as in PHASE 6. The allowed imports of `whatif.py` are named at STEP 7.2 Pha 0 and exclude `src.scoring.score`, `grades`, `limit`, `math.log`, `math.exp`, `numpy.log`, `numpy.exp`. Each static test is run on a planted module holding one forbidden import or name and refuses it.
- `src/pipeline/whatif_runs.py`: the run command; it loads the locked entry by the locked loader, reads Development rows through the guard, reads `src/config.py` after the token checks and refuses when a cell it needs is absent or differs from its token, writes the run manifest. It holds the comparison of the W cells with their tokens, named at STEP 7.2 Pha 0, with a test refusing an absent cell and a differing cell.
- Tests `tests/test_phase7_whatif_*.py`, on synthetic inputs: one per refusal code and per warning code; each never-editable class; the identity scenario equal to the base with every difference zero; the base equal to `assess` called directly; income used for both model and limit; a clipped scenario; the grade on the unclipped score; a residual refusal; determinism; the guard of section 8; the static single-path test; purity; for each numeric field, tests at each end of W-2 (accepted) and just outside it (refused), and NaN, infinity, None and bool. Module list confirmed at STEP 7.2 Pha 0.
- Constants: the What-if cells live in a PHASE 7 block appended at the end of `src/config.py` by the Owner's commit block from a draft written by the session; the block holds assignments of literals only, no import and no call; the PHASE 6 purity test passes after the append; the commit block checks that every byte before it equals HEAD, the prefix check being drafted at STEP 7.1 Pha 1 and shown on a synthetic copy; no session reads `src/config.py` from the line `SCORE_CUT_POINTS` on; each value is approved by a `[P7 …]` token in a committed row.

## 12. The check run (Q-P7-13 (a), Q-P7-20 (a))

- Run `step73-whatif-check-01` (proposed name), by the Owner in the Owner's Terminal, on Development rows chosen by the rule of cell W-8, set by the Owner before the run (for example the rule of PHASE 5 protocol section 13). The rule of cell W-8 uses no label.
- The run reads the Development rows with an explicit column list, the key and the predictor columns of the refit only, never the label; the columns read are recorded in the run manifest; its function refuses a row set holding the label column, and a test shows the refusal.
- Preflight: section 3 and block U. Then, for each chosen row: (i) the What-if base equals the PHASE 6 composition of `explain_rows`, `reason_codes` and `assess` called by the run command outside `whatif.py` [UNVERIFIED: the function of `scoring_runs.py` used, named at STEP 7.2 Pha 0]; (ii) the identity scenario equals the base. The identity scenario is built by the edit path (each editable field set to its own base value), evaluated by its own calls, never by returning the base; a test shows that a short-circuit fails. Equal means exactly equal on every output field. Printed: only `equal` or a reason per check and a total `equal k of k`, no value; k is the number of rows chosen by cell W-8, a design count, not a count of the data. Postflight: block U.
- Per-row outputs stay in `artifacts/phase7/step-7-3/<run_id>/`, untracked, with a run manifest whose SHA-256 is named only by the row of the run; seed 42 wherever a seed applies; re-run rule as row OD-P5-12.
- AG-P7-RUN is granted by the Owner when every line is equal.

## 13. Publication

- Nothing from the check run is published beyond its `equal` lines.
- The business-logic contract (STEP 7.4, under `docs/`, name chosen by the Owner and checked free) holds the field classes, the committed cells, the codes, the difference fields, the invariants and the simulated and not-causal statements; no measured value. The published cells are business values; none is a data value.
- Thesis worked scenarios: synthetic profiles only. The model's outputs on the synthetic profiles are produced in PHASE 8 (Q-P7-14 (a)); the STEP 7.4 worked scenarios show codes and fields only.

## 14. Limitations (recorded, no change of method)

- A scenario is a model response, not a cause; no action is recommended.
- A scenario near the bounds may lie outside the support of the training data; warning ranges flag it but do not make the answer reliable.
- Bounds informed by the PHASE 1 survey reflect the whole application table, before the split, so also rows of the test split opened in PHASE 4; no metric, gate or model depends on the bounds [INFERENCE].
- The base of a Development row is in-sample for the refit (PHASE 6 protocol section 15).
- A scenario may be refused when its additivity residual exceeds τ; the share of such refusals is not measured in PHASE 7.
- The effect of the edited income on groups is left to PHASE 11.
- Everything is simulated, not an official score, policy or offer; DEC-029 and the same-person limitation carried.

## 15. Open cells

| Cell | Content | Section | Filled by | Gate |
|---|---|---|---|---|
| item 8 | the Owner's statement of item 8 of the decision record, in words | 2 | the Owner | STEP 7.1, before W-1 |
| W-1 | the editable fields `[CHƯA CHỐT]` | 5 | the Owner, `OD-P7-n` | STEP 7.1 |
| W-2 | the hard interval of each editable numeric field `[CHƯA CHỐT]` | 6 | the Owner | STEP 7.1 |
| W-3 | the structural rules of each editable numeric field `[CHƯA CHỐT]` | 6 | the Owner | STEP 7.1 |
| W-4 | the closed inner interval of each editable numeric field, outside which a value warns `[CHƯA CHỐT]` | 6 | the Owner | STEP 7.1 |
| W-5 | the allowed levels of each editable categorical field `[CHƯA CHỐT]` | 6 | the Owner | STEP 7.1 |
| W-6 | the cross-field warning rules `[CHƯA CHỐT]` | 6 | the Owner | STEP 7.1 |
| W-7 | the final list of refusal and warning codes `[CHƯA CHỐT]` | 7 | the Owner | STEP 7.1 |
| W-8 | the row-choice rule of the check run, using no label `[CHƯA CHỐT]` | 12 | the Owner | before the check run |
| W-9 | the names-only record (dtype and levels from the feature contract; clip presence from the fitted preprocessing) `[CHƯA XÁC ĐỊNH]` | 6 | the Owner's run | STEP 7.1 |
| module list | `whatif.py`, `whatif_runs.py`, tests | 11 | STEP 7.2 Pha 0 | before STEP 7.2 Pha 1 |
| contract document name | under `docs/` `[CHƯA CHỐT]` | 13 | the Owner | STEP 7.4 |
| version register | commit, SHA-256, date | 16 | row OD-P7-2 | AG-P7-0 |

Validation of the cells, each with a refusal test: every field of W-1 an identity predictor of the application block and in no never-editable class; each hard interval with its low end below its high end; each W-4 inside its hard interval; each level list non-empty and within the levels of W-9; each level of W-5 a level of the fitted encoder, checked by the code, names only; every code of W-7 unique.

## 16. Version register

| Version | Commit | SHA-256 | Created by | Date |
|---|---|---|---|---|
| 1 | commit recorded in the STEP 7.0 closure journal entry | SHA-256 recorded in row OD-P7-2 | OD-P7-2 | the date of that commit |

## 17. Working mode (the Owner's decisions A.2 and Q-P7-17 (c))

- From turn 1B of the session "Phase 7 Step 7.0" on, working sessions run in auto mode (the Owner, about 16:10 on 2026-11-24), behind the 61 hard deny rules of `~/.claude/settings.json` (SHA-256 a396efe475d87f2c4111e1a024689f3c43ed76a4c333805f761ff91a6b49ea8c; reads and edits of forbidden paths, git write commands on the project repository) and the deny and ask rules of the project's local settings; the permission lists of each message are rules the session keeps itself; commits in the project repository stay with the Owner. A refusal by any rule, a blocking hook, a classifier refusal or an exit other than the one stated is a STOP.
- Paperwork: the PHASE 6 mode for STEPs 7.0, 7.3 and 7.4; for STEP 7.2 a lighter turn rhythm (the Pha plan approved once, several Pha per turn, merged check blocks, narrow tests run by the Owner after each Pha), every technical control unchanged.
