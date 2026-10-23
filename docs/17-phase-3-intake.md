# Handoff intake and evidence

STEP 3.1. Mode: run. Status: COMPLETE. Started 2026-10-23T12:18:43Z; finished 2026-10-23T12:18:50Z.

## Gates

| Gate | Status | Parts | Evaluated at | Note |
|---|---|---|---|---|
| I1 | PASS |  | the Pha 2 run, before any other read of the inputs |  |
| I2 | PASS |  | the Pha 2 run |  |
| I3 | PENDING | a: PASS; b: PENDING | (a) the Pha 2 run; (b) after the run and the Owner's S-1, by the Owner's J-2 comparison, before AG-2 |  |
| I4 | PASS |  | the Pha 2 run, when evidence 17 is written | each row was compared with docs/16 §J item I before the run |
| I5 | PASS |  | the Pha 2 run, when evidence 17 is written |  |
| I6 | PASS |  | the Pha 2 run, when evidence 17 is written |  |
| I7 | PENDING |  | the AG-2 review, by the Owner, before the grant |  |
| I8 | PASS |  | the end of the Pha 2 run, after evidence 17 and docs/17 are written |  |
| I9 | PENDING |  | Pha 0; immediately before the Pha 2 run; after the Pha 2 run; closure | its parts are the seal checks recorded outside this run; the static scan and the open record of this run are part of this evidence |
| I10 | PENDING |  | Pha 2, at the validate-mode re-render after docs/17 is written |  |
| I11 | PENDING |  | Pha 2, after the last node ID of the test scope has run and before the Development run | recorded from the test record, outside this run |
| I12-a | PASS |  | the Pha 2 run, when the A.10 generator writes the Owner-only record | confirmed at AG-2 by the Owner's attestation, made without opening the record |
| I12-b | PASS |  | the end of the Pha 2 run, when the card's output is due | delivered without publication under OD-P3-110 item (2); the published branch is not available in STEP 3.1 |
| I12 | PASS |  | I12-a and I12-b, by the parts rule |  |

## Environment
numpy: 2.5.3; pandas: 2.2.3; pyarrow: 25.0.1; python: 3.12.4

## Static scan
src.pipeline.splits.access_scan on scripts/phase3_intake.py, tests/test_phase3_intake.py: no violation.

## Pins

| Path | Pinned SHA-256 | Recomputed SHA-256 | Result |
|---|---|---|---|
| docs/evidence/15-quality-leakage-audit/feature_contract.json | 0f9e26a1f659bd957b32c75e9407832e22f52090c990ef1ed191102d87c5aeb4 | 0f9e26a1f659bd957b32c75e9407832e22f52090c990ef1ed191102d87c5aeb4 | EQUAL |
| data/processed/feature_table.parquet | d6ed122aef481b5f4240e3f176a1cf21c80e0f0e66bc68de769eba604ac3e376 | d6ed122aef481b5f4240e3f176a1cf21c80e0f0e66bc68de769eba604ac3e376 | EQUAL |
| artifacts/splits.json | 524b713a924adbb40cec66338edd035ca099a889db7e08824f5340226ef57f6f | 524b713a924adbb40cec66338edd035ca099a889db7e08824f5340226ef57f6f | EQUAL |

## Input contract

| Fact | Result | Source |
|---|---|---|
| TARGET is the label | VERIFIED | frozen contract: entries[].kind |
| SK_ID_CURR is the key and never a predictor | VERIFIED | frozen contract: entries[].kind |
| CODE_GENDER is not a predictor | VERIFIED | frozen contract: entries[].name |
| every predictor is in exactly one eligibility group | VERIFIED | frozen contract: header.eligibility.groups |
| the eligibility tally agrees with the groups | VERIFIED | frozen contract: header.eligibility |
| the ablation counts of the header agree with the entries | VERIFIED | frozen contract: header.ablation; entries[].ablation_groups |
| the predictor count equals the expected value | MATCH | frozen contract: entries[].kind |
| the eligibility tally equals the expected values | MATCH | frozen contract: header.eligibility.tally |
| the usable predictor count equals the expected value | MATCH | frozen contract: entries[].kind; header.eligibility.groups |
| the string predictor count equals the expected value | MATCH | frozen contract: entries[].dtype |
| the usable ablation sets equal the expected values | MATCH | frozen contract: entries[].ablation_groups; header.eligibility.groups |
| the positive class is 1 | VERIFIED | not a field of the frozen contract: TARGET takes only the values 0 and 1 on Development, with no missing value; protocol v4 uses the predicted probability of class 1; the project configuration sets POSITIVE_CLASS = 1 (src/config.py); class 1 is "client with payment difficulties" and class 0 is "all other cases", in the words of the official description: "Target variable (1 - client with payment difficulties: he/she had late payment more than X days on at least one of the first Y installments of the loan in our sample, 0 - all other cases)" (HomeCredit_columns_description.csv, index 2, Table application_{train\|test}.csv, Row TARGET, Special: none; copied verbatim by the Owner on 2026-10-23); no other meaning is asserted |

### Binary predictors
Identified: no. Fields checked: categories, dtype. Listed: none. Presence aggregates: BB_PRESENT, BUR_PRESENT, CC_PRESENT, INST_PRESENT, POS_PRESENT, PREV_PRESENT.
no field of the frozen contract states that a numeric predictor takes only the values 0 and 1 (categories is null for every predictor); the fallback rule of protocol §6.2 applies in STEP 3.2. The transform aggregate.presence marks the presence aggregates listed here; the contract does not state their values

### EXT_SOURCE lineage
Drop list: EXT_SOURCE_1, EXT_SOURCE_2, EXT_SOURCE_3. Usable predictors derived from the drop list: none. Result: VERIFIED. Source: frozen contract: entries[].source_columns, entries[].derived_from, entries[].is_raw_input; header.eligibility.groups.

## Folds and identifiers

| Check | Result |
|---|---|
| no missing SK_ID_CURR in the feature table | PASS |
| no duplicate SK_ID_CURR in the feature table | PASS |
| no duplicate SK_ID_CURR in the Development membership | PASS |
| every Development ID has one fold | PASS |
| no Development ID missing from the feature table | PASS |
| no feature-table ID outside the Development membership | PASS |
| equal set sizes, compared internally and never published | PASS |
| five folds | PASS |

| Fold | Positive rate |
|---|---|
| 0 | 0.0807 |
| 1 | 0.0807 |
| 2 | 0.0807 |
| 3 | 0.0807 |
| 4 | 0.0807 |

development_ids SHA-256: fb728b110eed2e031af6efb04337343d326b91b6d841fbb1b646b9a406869266
fold_assignment SHA-256: 398609295b9fda58fc24f480f0020afc87262685dc8f1e04018ec710ddfca239
Comparison with evidence 09: PENDING: the Owner compares development_ids_sha256, fold_assignment_sha256 and the recomputed SHA-256 of artifacts/splits.json in the pins with evidence 09 (J-2)

## Obligations

| ID | Kind | Receiving STEP | Completion criterion | Status |
|---|---|---|---|---|
| CF-H-6.r4 (one component) | work obligation | STEP 3.2 contract: slot S4 filled before any fit | for each used affected feature, a handling decision recorded before its use; otherwise a recorded check, with its scope, showing that no affected feature is used | open; the inventory of the predictors built from the affected columns is recorded here (A.11) |
| CF-NA component 2 | work obligation | STEP 3.1 for the feature sets of the frozen contract; STEP 3.2 for every model feature set | for every PHASE 3 feature set, a recorded check that SK_ID_CURR is not a predictor, or an Owner eligibility decision recorded before such use | checked here on the frozen contract (A.2); open for the STEP 3.2 feature sets |
| CF-QUESTIONS subitems H-12.CS-03.AVAILABILITY, H-12.CS-06.OUTCOME, H-12.CS-13.AVAILABILITY | work obligation | STEP 3.7, before any risk conclusion, unless the Owner assigns an earlier STEP | for each subitem, a recorded note of its sources, statuses, scope, limits, the consequence for using the result and the Owner decision still needed; the Owner decides the interpretation before such use | open |
| F-01 (STEP 2.6) | work obligation on a deferred item | STEP 3.1 for the four-level record (A.12); then the Owner decides a remedy or a move to a maintenance checkpoint | the three cases kept apart: not yet assessed; assessed with no effect on the data or on model decisions; assessed with an effect | the four-level record is framed here; the evidence-13 values are read by the Owner at the AG-2 review |
| CF-H-5.r4 component 2 | deferred item (DLP) with work | STEP 3.2: model code and runner, fitting inside the fold-train | the PHASE 3 pipeline records that every imputer and encoder is fitted inside the fold-train | open |
| CF-365243 (one component) | deferred item (DLP) with work | STEP 3.2 contract: slot S2 filled before any pipeline uses it | a recorded PHASE 3 handling decision | open; the evidence and the option table are recorded here (A.9) |
| STEP 2.5 note | deferred item (DLP) with work | STEP 3.1: the publication rule (A.13) | a recorded publication rule | the rule is stated here (A.13) and recorded with the closure of STEP 3.1 |
| L4 (STEP 2.5) | deferred item (DLP) with work | STEP 3.2 (proposed; the PHASE 3 plan names no STEP) | a recorded impact evaluation | open |

## Triage
Rule: T3 when the component is the subject of a row of the PHASE 3 open-obligations register, a meaning that a row names as related, or an input that a row's work uses; otherwise T1 when the open meaning bears on whether or how a PHASE 3 predictor is built, kept or used; otherwise T2 when it bears only on how results are described or explained; otherwise T4, no PHASE 3 effect.
Complete: yes. States unchanged: yes.

| CF ID | Component | Class | Reason |
|---|---|---|---|
| CF-M-3 | semantic cause | T2 | the structural handling is resolved; the open cause bears on explanation only |
| CF-M-4 | semantic cause | T2 | the structural handling is resolved; the open cause bears on explanation only |
| CF-H-10.U1 | whole item | T2 | the DAYS_ sign convention bears on how effects are explained |
| CF-H-10.U2 | whole item | T2 | the outcome window bears on how the label is described |
| CF-H-10.U9 | whole item | T3 | its members D2, D5 and D8 are meanings related to the CF-H-6.r4 row |
| CF-H-11.KEY_ROLE | whole item | T3 | the CF-NA component 2 row keeps the key out of every feature set |
| CF-H-11.NO_TIMING | whole item | T1 | the availability timing of a predictor column |
| CF-H-11.OUTCOME_EVENTS | whole item | T1 | outcome-linked wording of a predictor column |
| CF-H-11.OUTCOME_TIMING | whole item | T1 | when a predictor column is fixed relative to the outcome |
| CF-D6 | whole item | T2 | the reference point of the DAYS_ columns bears on interpretation |
| CF-H-10.U5 | whole item | T1 | availability and construction of the EXT_SOURCE predictors |
| CF-H-8.D7 | whole item | T2 | the sign of DAYS_BIRTH bears on how age effects are explained |
| CF-H-8.D8 | whole item | T3 | a meaning related to the CF-H-6.r4 row; DAYS_EMPLOYED holds 365243 |
| CF-H-8.D4 | whole item | T1 | value semantics of the installments predictor columns |
| CF-H-11.PER_TABLE_NO_POINT | whole item | T1 | timing of the monthly-table predictor columns |
| CF-H-4.r3 | whole item | T1 | zero modes in columns that feed POS and card predictors |
| CF-H-4.r5 | whole item | T1 | month gaps under predictors built over monthly rows |
| CF-H-4.r6 | whole item | T2 | the cause of the POS and card loan-key overlap bears on interpretation |
| CF-DCL-3 | whole item | T4 | orphan rows lie outside the Development membership and feed no predictor |
| CF-D1 | whole item | T1 | the value 0 of MONTHS_BALANCE under monthly predictors |
| CF-H-10.U4 | whole item | T1 | observation time of the bureau predictor columns |
| CF-H-8.D2 | whole item | T3 | a meaning related to the CF-H-6.r4 row |
| CF-H-8.D3 | whole item | T1 | value semantics of the DAYS_CREDIT_ENDDATE predictors |
| CF-H-8.D5 | whole item | T3 | a meaning related to the CF-H-6.r4 row |
| CF-H-1.r3 | whole item | T3 | an input to PHASE 2 whose reading bears on the CF-H-6.r4 and CF-365243 rows |
| CF-H-2.r3 | whole item | T3 | an input to PHASE 2 whose reading bears on the CF-H-6.r4 row |
| CF-H-3.r3 | whole item | T3 | an input to PHASE 2 whose reading bears on the CF-H-6.r4 row |
| CF-H-4.r7 | whole item | T3 | an input to PHASE 2 whose reading bears on the CF-H-6.r4 row |
| CF-H-1.r4 | whole item | T3 | an input to PHASE 2 whose reading bears on the CF-H-5.r4 row (imputers fitted in the fold-train) |
| CF-H-2.r5 | whole item | T3 | an input to PHASE 2 whose reading bears on the CF-H-5.r4 row (imputers fitted in the fold-train) |
| CF-H-3.r5 | whole item | T3 | an input to PHASE 2 whose reading bears on the CF-H-5.r4 row (imputers fitted in the fold-train) |
| CF-H-4.r8 | whole item | T3 | an input to PHASE 2 whose reading bears on the CF-H-5.r4 row (imputers fitted in the fold-train) |
| CF-H-1.r5 | whole item | T4 | a PHASE 2 input already used; no PHASE 3 decision rests on it |
| CF-H-2.r6 | whole item | T4 | an aggregation-design input of PHASE 2; the predictors are fixed |
| CF-H-3.r6 | whole item | T4 | an aggregation-design input of PHASE 2; the predictors are fixed |
| CF-H-2.r4 | whole item | T4 | a limit of a PHASE 2 screening method that PHASE 3 does not rerun |
| CF-H-3.r4 | whole item | T4 | a limit of a PHASE 2 screening method that PHASE 3 does not rerun |
| CF-H-2.r8 | whole item | T1 | relations between predictor columns bear on collinear predictors |
| CF-H-3.r8 | whole item | T1 | relations between predictor columns bear on collinear predictors |
| CF-H-1.r7 | whole item | T1 | relations between predictor columns bear on collinear predictors |
| CF-H-11.AS_OF_UNANCHORED | whole item | T1 | timing of the bureau predictor columns |
| CF-H-11.CONTRADICTED_DAYS | whole item | T1 | timing of the bureau predictor columns |
| CF-H-11.CONTRADICTED_MONTHS | whole item | T1 | timing of the monthly predictor columns |
| CF-H-11.EVENT_UNRESOLVED | whole item | T1 | event timing of the previous-application predictor columns |
| CF-H-11.REALIZED_ONE_SIDE | whole item | T1 | event timing of the installments predictor columns |
| CF-H-11.SCHEDULED_NO_AS_OF | whole item | T1 | event timing of the installments predictor columns |
| CF-H-11.ZERO_NOT_DEFINED | whole item | T1 | value semantics of a previous-application predictor column |
| CF-H-11.SAME_PERSON | whole item | T2 | identity across keys bears on reporting, not on fitting |
| CF-H-6.r4 | whole item | T3 | the subject of a row of the register |
| CF-H-3.r1 | whole item | T2 | the meaning of repeated candidate-key rows bears on interpretation |
| CF-QUESTIONS | whole item | T3 | the subject of a row of the register |
| CF-H-4.r1 | meaning of NaN | T3 | an input to PHASE 2 whose reading bears on the CF-H-5.r4 row (imputers fitted in the fold-train) |
| CF-H-4.r2 | meaning of negative values | T1 | value semantics of the card money predictor columns |
| CF-H-11.IDENTICAL_ROWS | outcome comparison | T4 | no PHASE 3 decision rests on the outcome comparison |
| CF-H-5.r4 | aggregation and feature engineering in STEP 2.3 to 2.7 | T3 | the subject of a row of the register |
| CF-NA | open leakage question | T3 | the CF-NA component 2 row governs the use of these predictors |
| CF-NA | eligibility handling at STEP 2.8 CP2 | T3 | the CF-NA component 2 row governs the use of these predictors |
| CF-SNE | open leakage question | T1 | a leakage question on predictors kept by the eligibility decisions |

## CF-365243
Policy of the frozen contract: Kept unchanged in PHASE 2 with no meaning asserted. Any treatment is decided in PHASE 3 with Owner approval, inside the preprocessing pipeline, fitted in fold-train where it depends on data and never on the Holdout.
no handling is chosen; no meaning is asserted

| Predictor | Share of rows | Share missing | Lineage |
|---|---|---|---|
| DAYS_EMPLOYED | 0.1794 | 0.0 | derived_from: none; is_raw_input: yes; missing_semantics: UNRESOLVED; source_columns: DAYS_EMPLOYED; source_tables: application_train.csv; transform_ref: identity |

| Predictor | Fold | Share |
|---|---|---|
| DAYS_EMPLOYED | 0 | 0.18 |
| DAYS_EMPLOYED | 1 | 0.178 |
| DAYS_EMPLOYED | 2 | 0.1803 |
| DAYS_EMPLOYED | 3 | 0.1798 |
| DAYS_EMPLOYED | 4 | 0.1792 |

| Predictor | Source column | Official description | Source |
|---|---|---|---|
| DAYS_EMPLOYED | DAYS_EMPLOYED | How many days before the application the person started current employment | HomeCredit_columns_description.csv, index 21, Table application_{train\|test}.csv, Row DAYS_EMPLOYED, Special: time only relative to the application; copied verbatim by the Owner on 2026-10-23 |

| Option | Schema | Features | Missingness | Interpretability | Comparability with the STEP 2.8 baseline | Additivity |
|---|---|---|---|---|---|---|
| keep | unchanged | unchanged | unchanged | the value keeps an unasserted meaning inside a numeric scale | same as the STEP 2.8 baseline | unchanged |
| to missing | unchanged | unchanged | adds missing values in the affected features | removes the value from the numeric scale; the reason for missingness is lost | differs from the STEP 2.8 baseline | unchanged |
| missing plus indicator | one indicator per affected feature | one more per affected feature | adds missing values; the indicator keeps the information | the indicator carries the value separately | differs from the STEP 2.8 baseline | one more term per feature |
| keep plus indicator | one indicator per affected feature | one more per affected feature | unchanged | the indicator flags the value; the scale keeps it | differs from the STEP 2.8 baseline | one more term per feature |
| fold-fitted clip | unchanged | unchanged | unchanged | the value is bounded by a parameter fitted in each fold-train | differs from the STEP 2.8 baseline | unchanged |
| branch-specific | differs between model branches | differs between model branches | differs between model branches | each branch documents its own handling | depends on the branch | depends on the branch |

## CF-H-6.r4 inventory

| Column | Item | Predictors |
|---|---|---|
| DAYS_EMPLOYED | CF-H-8.D8 | DAYS_EMPLOYED |
| bureau.csv:DAYS_CREDIT_UPDATE | CF-H-8.D2 | BUR_DAYS_CREDIT_UPDATE_MAX, BUR_DAYS_CREDIT_UPDATE_MEAN, BUR_DAYS_CREDIT_UPDATE_MIN |

Pending: CF-H-8.D5: the bureau columns with extreme lower bounds are not named in the sources read for this intake
no handling is chosen; the handling is decided before the STEP 3.2 contract (slot S4)

## Category-frequency evidence
A.10: recorded in the Owner-only record
The category-frequency evidence was recorded in the Owner-only record. It is not published, because no assessment has been recorded that its publication would expose neither the data size nor Holdout membership (OD-P3-110 items (1) and (3)); the output is delivered only as OD-P3-110 item (2) provides.

## Constant-column occurrences
A.14: recorded in the Owner-only record

## Reserved-token flags

| Predictor | Reserved token present |
|---|---|
| NAME_CONTRACT_TYPE | no |
| FLAG_OWN_CAR | no |
| FLAG_OWN_REALTY | no |
| NAME_TYPE_SUITE | no |
| NAME_INCOME_TYPE | no |
| NAME_EDUCATION_TYPE | no |
| NAME_FAMILY_STATUS | no |
| NAME_HOUSING_TYPE | no |
| OCCUPATION_TYPE | no |
| WEEKDAY_APPR_PROCESS_START | no |
| ORGANIZATION_TYPE | no |
| FONDKAPREMONT_MODE | no |
| HOUSETYPE_MODE | no |
| WALLSMATERIAL_MODE | no |
| EMERGENCYSTATE_MODE | no |

a yes keeps the STEP 3.2 contract BLOCKED until the Owner decides; no handling changes automatically

## F-01

| Level | Statement |
|---|---|
| Evidence 13 | the recorded POS and card values of orphans.rows_null_key and key_checks.loan_customer_unique, with their provenance, are read by the Owner at the AG-2 review; this run does not read evidence 13 |
| Hash pins | the evidence 13 inputs in the evidence 16 hash chain show the integrity of the record, not the correctness of the counts; confirmed by the Owner at the AG-2 review |
| Not re-verified | no new independent check and no recount; no staged block is read |
| Conditional acceptance (Owner) | the initial assessment holds only within the recorded evidence; no claim that there is certainly no effect; re-review before PHASE 4 if the obligation stays unresolved or new evidence appears |

PENDING: read by the Owner at the AG-2 review; this script does not parse evidence 13

## Publication rule
Published: only rates, shares and hashes, as fields of the evidence-17 allow-list, besides statuses and text. Never published: an absolute Development count, a category-band count, a share class, or anything of the two Owner-only records. Rates and shares are rounded to four decimals; a value that rounds to zero is shown as "< 0.0001".

## Open record

| Path | Mode | SHA-256 |
|---|---|---|
| ~/CREDIT09-local-drafts/step31-execution/inputs/evidence16-pins-and-closure.json | read | 5b28573e0f63924d404e964e47131ba564e6d81dd972584418ce872b36845664 |
| docs/evidence/15-quality-leakage-audit/feature_contract.json | hash only | 0f9e26a1f659bd957b32c75e9407832e22f52090c990ef1ed191102d87c5aeb4 |
| data/processed/feature_table.parquet | hash only | d6ed122aef481b5f4240e3f176a1cf21c80e0f0e66bc68de769eba604ac3e376 |
| artifacts/splits.json | hash only | 524b713a924adbb40cec66338edd035ca099a889db7e08824f5340226ef57f6f |
| docs/evidence/15-quality-leakage-audit/feature_contract.json | read | 0f9e26a1f659bd957b32c75e9407832e22f52090c990ef1ed191102d87c5aeb4 |
| artifacts/splits.json | parsed by load_development only; hashed after the call | 524b713a924adbb40cec66338edd035ca099a889db7e08824f5340226ef57f6f |
| data/processed/feature_table.parquet | read: the columns of the frozen contract | d6ed122aef481b5f4240e3f176a1cf21c80e0f0e66bc68de769eba604ac3e376 |
| <OWNER_FOLDER>/step31-a10-owner-record.json | write; no hash |  |
| <OWNER_FOLDER>/step31-a14-owner-record.json | write; no hash |  |
| docs/evidence/17-phase-3-intake/evidence.json | write through a temporary file and an atomic replace, then read back and compared with the checked bytes |  |
| docs/17-phase-3-intake.md | write through a temporary file and an atomic replace, then read back and compared with the checked bytes |  |
