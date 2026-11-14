# PHASE 3 Registered Protocol — Model training and tuning

## Document control

| Item | Value |
|---|---|
| Document | `plans/260925-roadmap-phase-0-10/protocol-phase-3.md`, the registered protocol of PHASE 3, a separate file (DQ1, OD-P3-13) |
| Version | 11 |
| Written | version 1 on 2026-10-19 (STEP 3.0 Pha 3); version 2 on 2026-10-19 (STEP 3.0 Pha 4), after the independent review of version 1 (`plans/reports/code-review-20261019-step-3-0-protocol-v1-report.md`); version 3 on 2026-10-19 (STEP 3.0 Pha 4), after the re-check of version 2 recorded in the same report; version 4 on 2026-10-19 (STEP 3.0 Pha 4), after the second re-check recorded in the same report; version 5 on 2026-10-26, before the STEP 3.2 contract, with the DS-1 decisions and slot S3 (OD-P3-121); version 6 on 2026-10-27, during STEP 3.2 Pha 3, with the LightGBM source of n_run (OD-P3-129); version 7 on 2026-10-31, before the STEP 3.3 contract, with the Owner's decisions on the STEP 3.2 results that bear on STEP 3.3 (OD-P3-131); version 8 on 2026-11-04, during STEP 3.3 Pha 6, with the values of slot S1 that the Owner set from the budget proposal of the STEP 3.3 timing run (OD-P3-139); version 9 on 2026-11-09, before the STEP 3.4 contract, with the A2 wording of OD32-38 and O-6, the scoring of the objective inside a study, the scoring of the tuned main run by the scorer, the two tuning approval tokens and the out-of-fold predictions kept per trial (OD-P3-146); version 10 on 2026-11-10, before the shared contract of STEP 3.5 and STEP 3.6, with the configuration-run token, the scoring of the configuration runs after the OS and US re-run comparisons, the record of `dec060_status` of a scored configuration in its scores file, and, in §26, the process deviations of STEP 3.4 and the event of OD33-341 (OD-P3-157); version 11 on 2026-11-14, before the shared contract of STEP 3.7 and STEP 3.8, with the refit token and the refit runs of STEP 3.8, the tolerance of the refit re-runs (UD-47), the definitions of the rankings and fold stability of STEP 3.7, and the registration of the UD-58 analysis (OD-P3-170); versions 2 and 3 were never approved, committed or in force |
| Changes from version 1 | §28; the amendment rows are OD-P3-98 (version 2), OD-P3-101 (version 3), OD-P3-103 (version 4), OD-P3-121 (version 5), OD-P3-129 (version 6), OD-P3-131 (version 7), OD-P3-139 (version 8), OD-P3-146 (version 9), OD-P3-157 (version 10) and OD-P3-170 (version 11) |
| Approval and commit | not recorded in this file (STEP 3.0 contract, C3): the approval of version 1 is the AG-4 record, and that of a later version its approval row in the decision record, each carrying the SHA-256 of the approved file (C2); the commit, the SHA-256 of this file in that commit and the `OD-P3-n` row that created the version are in the version register, `execution-plan-phase-3.md` §17 (OD-P3-55, OD-P3-56) |
| Authority | the DECs; the decision record of `execution-plan-phase-3.md` §16; this protocol for the details the decision record delegates to it |
| Data | no file under `data/` was read to write this protocol, and it contains no Development or Holdout data value. During STEP 3.0 Pha 3 a Development figure was exposed while the DEC-060 key was read (`OD-P3-77`); it is not used in or reproduced by this protocol |
| Provenance and approval status | content transcribed from other documents, with its verification status, is listed in §27.1; implementation details and their approval status in §27.2 |
| Language | English |

---

## 1. Status, version and change rule

1. This file carries no status line. Its state is given by the version register (§17 of the PHASE 3 plan) and the AG-4
   record; the file is not edited after its commit. [OWNER-DECIDED] (C3, OD-P3-55)
2. A change is a new protocol version: new content at the same path, a higher version number in the document control,
   an `OD-P3-n` row that records the amendment and its reason, the Owner's approval, the Owner's commit and a
   version-register row with the commit id, the SHA-256 of the file in that commit and that `OD-P3-n` row.
   [OWNER-DECIDED] (C3, OD-P3-55, OD-P3-56)
3. Every STEP preflight recomputes the SHA-256 of the version in force and is BLOCKED on a mismatch with the version
   register. [OWNER-DECIDED] (plan §3 rule 7)
4. Version 1 is committed before any STEP 3.3 fold-job; a STEP 3.3 fit before that commit is a FAIL of T5.
   [OWNER-DECIDED] (OD-P3-55, STEP 3.0 contract T5)
5. Every run records the protocol version and its SHA-256 in its manifest. Results produced under different versions
   are never mixed silently: each result is reported with its version, and no comparison, ranking or summary combines
   results of different versions unless the `OD-P3-n` row of the amendment states how. Whether a run affected by an
   amendment is re-run is decided in that row. [OWNER-DECIDED: principle, OD-P3-86] [PROTOCOL: wording, UD-66]
6. N_max, the patience r, the search spaces, the booster learning rate and the DEC-060 rule are never changed after a
   tuning or model-performance result has been seen: N_max and r (OD-P3-26, OD-P3-28); the search spaces and the
   booster learning rate (OD-P3-14 and the DQ5 conditions recorded in the revision-19 step draft §5.6, §27.1); the
   DEC-060 rule (DEC-060).

## 2. Labels

| Label | Meaning |
|---|---|
| [LOCKED] | set by a DEC |
| [OWNER-DECIDED] | set by the `OD-P3-n` row cited; a part the row marks as proposed, blocked or unverified keeps that mark |
| [PROTOCOL] | an implementation detail proposed in this protocol where a decided row delegates the detail to protocol version 1; the label is not an approval: each such detail is listed in §27.2 with its approval status and is approved or amended by name at AG-4 (UD-66) |
| [EVIDENCE] | a reading of the pinned library sources, interpreter or frozen contract recorded in the revision-19 analysis drafts (§27.1), not repeated in STEP 3.0, or a reading of a pinned library source made in a later STEP and named in its tag with that STEP and the review that read it (version 6, §9.3); it describes an interface, and behaviour is established only by the STEP 3.2 tests |
| [OWNER DECISION REQUIRED] | a choice that no authoritative source settles; open with a `UD-nn` code (§25); nothing that depends on it is built or run before the Owner decides |
| [DERIVED] | follows from the stated definitions |
| [AWAITING EVIDENCE], [PENDING OWNER], [UNVERIFIED] | open; each carries a `UD-nn` code and is listed in §25 |

Pinned versions: scikit-learn 1.9.0, xgboost 3.4.1, lightgbm 4.7.0, optuna 5.0.0, pandas 2.2.3, numpy 2.5.3 [EVIDENCE].

## 3. Scope and governing rules

[LOCKED] unless marked otherwise.

- PHASE 3 trains, tunes and compares five model families on Development five-fold CV: LR + WOE scorecard, LR, Random
  Forest, XGBoost, LightGBM, on the same split, seed and protocol (DEC-020). No final model is chosen in PHASE 3
  (DEC-023); all five go to PHASE 4 as candidates.
- The Holdout is opened exactly once, in PHASE 4 (DEC-028, DEC-056); in PHASE 3 `unlock_count` stays 0 (DEC-056).
  How and when a STEP checks it is set by that STEP's contract through the authorized contract process; this protocol
  adds no check of its own (OD-P3-89). Every tuning, leakage investigation, ablation, configuration choice and
  comparison uses Development CV only.
- Preprocessing is fitted inside each fold-train (DEC-029); resampling only on training rows. No calibrator in PHASE 3
  (DEC-031). Seed 42 (DEC-045). DEC-027 configurations on the same model, split and seed. Optuna on configuration D
  only, A, B and C reusing D's parameters (DEC-044); objective the mean five-fold Development ROC-AUC, maximised
  (DEC-046); DEC-042's 50 trials per model is an upper bound, not the plan (OD-P3-68).
- No new model, ensemble or dependency; `src/scoring/` stays pure with no I/O.
- The runner implements the requirements of the PHASE 3 plan §11 (UD-57, approved with AG-2, OD-P3-73).

## 4. Data and folds

- Inputs: the Development rows only, loaded through `splits.load_development` only, never a seal function
  (plan §11 item 2); the pinned five-fold Stratified CV assignment of Development in `artifacts/splits.json`, folds
  k = 0 … 4, the same for every model and configuration; the Development part of `data/processed/feature_table.parquet`;
  the frozen predictor contract with its ablation tags; the label `TARGET` (1 = default, 0 = no default). STEP 3.1
  confirms these inputs before any use. [OWNER-DECIDED] (STEP 3.1 card, OD-P3-12)
- F denotes the outer fold-train of fold k (the four other folds) and V the outer validation fold k. Every Development
  row receives exactly one out-of-fold (OOF) prediction per configuration, from the fold model that did not see it.
  [DERIVED]
- No repeated cross-validation and no other fold partition. [OWNER-DECIDED] (OD-P3-67)
- No absolute Development row count is published (§22). [LOCKED] (directive D9)

## 5. Feature sets, configurations and the experiment matrix

### 5.1 Feature sets

| Set | Definition | Source |
|---|---|---|
| A | 4 tables | DEC-027 [LOCKED] |
| B | 4 tables + `bureau_balance` | DEC-027 [LOCKED] |
| C | 4 tables + `POS_CASH` + `credit_card` | DEC-027 [LOCKED] |
| D | 7 tables | DEC-027 [LOCKED] |
| X | D without `EXT_SOURCE_1`, `EXT_SOURCE_2` and `EXT_SOURCE_3` | OD-P3-16, OD-P3-64, OD-P3-81 [OWNER-DECIDED] |

Each set is the eligible predictor set the frozen contract tags for it; the 15 string predictors belong to every set
[EVIDENCE: frozen-contract ablation tags]. X depends on the read-only lineage verification of STEP 3.1: the drop list is
exactly the three raw columns and no eligible predictor derives from them; evidence that differs, is incomplete or
cannot be verified stops the work with the evidence and options for the Owner, the feature set is never changed
silently, and STEP 3.6 is BLOCKED until the verification succeeds (OD-P3-64). The roadmap's PHASE 3 content names the
4 → 7 table ablation and no EXT_SOURCE ablation; X is kept on the Owner's bases (directives A6 and D3, OD-P3-16,
OD-P3-64, the approved matrix) and no claim is made that DEC-003 is resolved by it (OD-P3-81).

### 5.2 Configurations

| Code | Configuration | Parameters | Weighting, sampling |
|---|---|---|---|
| U | untuned baseline on D | the parameters registered for tuning (§10.6) at the library defaults of the pinned versions, LR + WOE at B = 10, K = all, C = 1.0; every fixed setting of §10.1 to §10.5 as registered, RF `n_estimators=500` and LR `max_iter=2000` included; one exception, the booster `learning_rate` at the library default; the boosters' F1 early stopping as registered | none |
| T | tuned main run = D | the best complete trial of the model's study (§11) | none |
| CW | D, class weighting 1:4 | T's parameters, no retuning | `sample_weight` (§8) |
| OS | D, oversampling 1:4 (XGBoost, LightGBM) | T's parameters | §8 |
| US | D, undersampling 1:4 (XGBoost, LightGBM) | T's parameters | §8 |
| X | set X | T's parameters | none |
| A, B, C | sets A, B, C | T's parameters | none |

U against T [OWNER-DECIDED] (OD-P3-21, OD-P3-87, OD-P3-92). Only the parameters registered for tuning differ between U
and T, with one exception already approved and kept, the booster learning rate:

| Model | Set differently in U | Same in U as in T |
|---|---|---|
| LR | `C` at the library default | every fixed setting of §10.1, `max_iter=2000` included |
| LR + WOE | C = 1.0, B = 10, K = all | α = 1 and §7; the LR step with the settings of §10.1 |
| Random Forest | `max_features`, `min_samples_leaf` and `max_samples` at the library defaults of the estimator parameters | every fixed setting of §10.3, `n_estimators=500` included |
| XGBoost | `max_depth`, `min_child_weight`, `subsample` and `colsample_bytree` at the library defaults; `learning_rate` at the library default (the exception) | every other fixed setting of §10.4, `n_estimators` = N_max and the F1 early stopping included |
| LightGBM | `num_leaves`, `min_child_samples` (the estimator parameter's library default, not a share), `colsample_bytree` and `subsample` at the library defaults; `learning_rate` at the library default (the exception) | every other fixed setting of §10.5, `subsample_freq=1`, `n_estimators` = N_max and the F1 early stopping included |

Sources: the tuned parameters at the library defaults, OD-P3-21; LR + WOE at B = 10, OD-P3-21, with K = all and C = 1.0
from the U definition recorded as an Owner decision of 2026-10-17 in the revision-19 step draft §5.9 (OD-P3-87); the
fixed settings as registered, OD-P3-92; the learning-rate exception, plan §10 (CMP-04 and CMP-05 include the
learning-rate change) and the DQ5 conditions (step draft §5.6); the early stopping of the U boosters is part of U's
approved definition, plan §5 (STEP 3.3, early stopping on the inner split in the timing run) and plan §8 (two estimator
fit calls per booster fold-job, U jobs included). No tuning is applied to U. U is not described as using a library
default where this protocol registers a value. The library default values U uses are read from the fitted estimators
and recorded in the run manifest; the drafts state the booster default learning rates as 0.3 for XGBoost and 0.1 for
LightGBM, not checked in STEP 3.0.

Other configurations [OWNER-DECIDED]: T, CW, OS, US OD-P3-11, OD-P3-13 (DQ3); X, A, B, C OD-P3-11, DEC-044.

Limits disclosed (DQ3): CW, OS and US at T's parameters answer what the mechanism changes at T's parameters, not what
each mechanism reaches when tuned for it; weighting shifts the effective strength of reused parameters. Ablation
differences are associations, never causal conclusions (DEC-044). Parameters tuned on D favour D.

### 5.3 Experiment matrix [OWNER-DECIDED] (plan §7)

| Model | U | T (= D) | CW 1:4 | OS 1:4 | US 1:4 | X | A | B | C |
|---|---|---|---|---|---|---|---|---|---|
| LR + WOE | ✓ | ✓ | ✓ | – | – | ✓ | ✓ | ✓ | ✓ |
| LR | ✓ | ✓ | ✓ | – | – | ✓ | ✓ | ✓ | ✓ |
| Random Forest | ✓ | ✓ | ✓ | – | – | ✓ | ✓ | ✓ | ✓ |
| XGBoost | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| LightGBM | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |

No configuration is dropped or added; every registered configuration is run on the pinned folds and reported.

## 6. Preprocessing per branch

[OWNER-DECIDED] (OD-P3-19, DQ11) unless marked otherwise. Every preprocessing step is fitted on F only; nothing is
learned from V. Implementation is confirmed only by the STEP 3.2 tests (§6.7).

### 6.1 Normaliser for the 15 string predictors

Fit on F, for each string predictor j:

1. A raw value of F equal to a reserved token (`__MISSING__`, `__RARE__`, `__UNKNOWN__`) raises an error: BLOCKED; a
   token is never renamed.
2. Count each category in F; R_j = the categories of F with a count below `c_min` = 50 (slot S3, OD-P3-118).
3. V_j = sorted({categories of F not in R_j} ∪ {`__RARE__` if R_j is not empty} ∪ {`__MISSING__` if F has a missing
   value of j}).

Transform of a value x of j:

| x | Output |
|---|---|
| missing, and `__MISSING__` ∈ V_j | `__MISSING__` |
| missing, and `__MISSING__` ∉ V_j | `__UNKNOWN__` |
| a category of F in R_j | `__RARE__` |
| a category of F not in R_j | x |
| a value never seen in F | `__UNKNOWN__`, never `__RARE__`; validation counts are never used |
| a raw value equal to a reserved token | error, BLOCKED |

Invariant asserted at transform: every output lies in V_j ∪ {`__UNKNOWN__`}.

### 6.2 One-hot branch (LR, RF, XGBoost, LightGBM): encoder option E-1

One encoder per string predictor j, 15 in all, each receiving exactly one column through its own `ColumnTransformer`
entry:
`OneHotEncoder(categories=[V_j + ['__UNKNOWN__']], drop=['__UNKNOWN__'], handle_unknown='error', sparse_output=False,
dtype=np.float64)`. `__UNKNOWN__` is declared and dropped, so it is encoded as all zeros; no real category is dropped; a
value outside the vocabulary that did not pass through the normaliser raises.

`ColumnTransformer`: explicit column lists, `remainder='drop'`, `sparse_threshold=0`, `verbose_feature_names_out=True`.
Numeric columns for LR [OWNER-DECIDED: principle, OD-P3-86]: continuous numeric predictors are imputed with the median
of F and standardised; binary 0/1 columns are never standardised: the missing indicators, the one-hot columns and the
binary 0/1 predictors. Estimator settings [PROTOCOL; UD-66]: continuous predictors through
`SimpleImputer(strategy='median', keep_empty_features=True)` then `StandardScaler()`; missing indicators from
`MissingIndicator(features='missing-only', error_on_new=False)`, so that a predictor missing in V but not in F gets no
indicator, as §6.4 requires; binary 0/1 predictors through the same median imputer, without scaling. Every step is
fitted on F only. Binary 0/1 predictors [OWNER-DECIDED] (OD-P3-93): those the
frozen contract identifies explicitly and reliably as binary, as recorded at STEP 3.1; if it does not, the fallback: a
predictor is binary in fold k when its non-missing values in F are exclusively 0 and 1, decided from F only, never from
V or the Holdout; the STEP 3.2 contract states which rule applies. Limitation of the fallback: a predictor can be binary
in one fold and not in another, and is then scaled in some folds only; the classification is recorded per fold. In the
LR branch the clip of slot S4 (§6.4) is fitted and applied before this classification, so the classification of the
three clipped predictors reads their clipped values of F [OWNER-DECIDED] (OD-P3-131).
Neither rule uses validation or Holdout rows to decide a predictor's type or its treatment. The median of F is used as
registered, so an imputed value of a binary predictor can be 0.5 when F splits evenly [DERIVED]. For RF, XGBoost and
LightGBM, numeric columns are passed through with NaN. XGBoost `enable_categorical=False`; LightGBM
`categorical_feature=[]`. Output dense.

The three cases are decided, whichever of the two rules applies [OWNER-DECIDED] (UD-63; OD-P3-119):

| Case | Definition, on F only | Owner decision |
|---|---|---|
| 1. all 0 | a numeric predictor whose non-missing values in F are all 0 | kept; classified as binary 0/1 in the LR branch, so not standardised; imputed by the median of F, which is the constant |
| 2. all 1 | a numeric predictor whose non-missing values in F are all 1 | kept; classified as binary 0/1 in the LR branch, so not standardised; imputed by the median of F, which is the constant |
| 3. entirely missing | a numeric predictor with no non-missing value in F | kept; settled by the §6.4 row for a predictor entirely missing in F, which is not changed |

The Owner decided how each predictor is classified and treated in the LR branch; the decisions are recorded by
protocol version 5 and OD-P3-119. Whether these treatments are neutral at prediction (the LR coefficient fitted on F,
the solver's treatment of the intercept, the value imputed under `keep_empty_features=True`) was checked on synthetic
data in STEP 3.2 at `1e-9` (§27.2 item 25): case 1 passed; cases 2 and 3 failed, and the Owner decided that they are
neutral at prediction within the precision of the registered fit, not at `1e-9`; the treatment of the three cases is
kept, the two failed checks stay recorded as failed and the `1e-9` tolerance is unchanged; on real data the deviation
can be larger, since the bound grows with the number of rows of F (OD-P3-128). Stop [OWNER-DECIDED] (OD-P3-128,
OD-P3-131): in every fold-job of the LR branch, a numeric predictor in case 2 or case 3 makes the fold-job reported and
BLOCKED before its result is used, and the Owner decides; the execution contract states beforehand how such a fold-job
is presented and decided (§19.13). For case 3 the predictor
is classified as binary 0/1, as in cases 1 and 2, so it is not standardised; its missing indicator, all 1 on F, is a
binary 0/1 column and is not standardised, as every missing indicator of this section.

### 6.3 WOE branch (LR + WOE)

The same normaliser; one WOE value per element of V_j, the element `__MISSING__` included when F has missing values
of j, and `__UNKNOWN__` → WOE 0; a numeric missing value → the missing-bin WOE when F has missing values of j,
otherwise WOE 0 (§7).

### 6.4 Missing and categorical values

| Case | LR | LR + WOE | RF, XGBoost, LightGBM |
|---|---|---|---|
| Numeric missing, seen in F | median of F plus an indicator | missing-bin WOE | NaN passed natively |
| Numeric missing, not seen in F | median, no indicator column (recorded) | WOE 0 | NaN passed natively |
| Numeric predictor entirely missing in F | kept, imputed under `keep_empty_features=True` (verified in STEP 3.2) | missing bin only | NaN |
| Categorical missing, seen in F | `__MISSING__` column | `__MISSING__` WOE | `__MISSING__` column |
| Categorical missing, not seen in F | `__UNKNOWN__` → all zeros | WOE 0 | all zeros |
| Rare category of F | `__RARE__` column | `__RARE__` WOE | `__RARE__` column |
| Category never seen in F | `__UNKNOWN__` → all zeros | WOE 0 | all zeros |
| Raw value equal to a reserved token | error, BLOCKED | same | same |
| Value outside every rule | error | error | error |

RF keeps NaN by design; a failed RF test is BLOCKED, never replaced by median imputation. No ordinal codes for nominal
predictors; no `TargetEncoder`.

Slot S2 (UD-14) [OWNER-DECIDED] (OD-P3-116; the details of §27.2 items 26 to 30 are proposals): in `DAYS_EMPLOYED`, a
value equal to 365243 is replaced by missing, and an indicator column flags the rows that held it. The replacement is
a fixed rule, applied inside the preprocessing pipeline of every branch before any step fitted on F, to F and V alike;
it is fitted on nothing, and no meaning is asserted for the value. The value is detected by exact match only. In the
LR branch the indicator is the missing indicator of §6.2 for `DAYS_EMPLOYED`, not a second column. In the LR + WOE
branch no indicator is added: the missing bin of `DAYS_EMPLOYED` holds exactly those rows. For RF, XGBoost and
LightGBM it is one more binary predictor; in A1 (§21.5) its `source_predictor` is `DAYS_EMPLOYED` and its `kind` is
`missing_indicator`. The STEP 3.2 contract names the indicator column. Comparability with the STEP 2.8 baseline
changes (`docs/17` option table).

Slot S4 (UD-16) [OWNER-DECIDED] (OD-P3-117; the details of §27.2 items 31 to 34 are proposals): the CF-H-6.r4
predictors are those of the `docs/17` inventory. `DAYS_EMPLOYED` is handled under slot S2.
`BUR_DAYS_CREDIT_UPDATE_MAX`, `BUR_DAYS_CREDIT_UPDATE_MEAN` and `BUR_DAYS_CREDIT_UPDATE_MIN`: RF, XGBoost and LightGBM
keep them unchanged; LR on the one-hot branch clips each of them to the interval between its 0.01 and 0.99 quantiles,
computed on the non-missing values of F, before the binary classification, the median imputation and the
standardisation of §6.2, with the same bounds applied to F and V; the classification of §6.2 reads the clipped values,
and the gate report of a run lists every fold-job in which one of the three is not classified as continuous
(OD-P3-131); the LR + WOE branch bins them without a clip. The STEP 3.2 contract fixes the quantile
method, tested on synthetic data. The columns of CF-H-8.D5 are not named in the sources of record; they get no
handling, no code special-cases unnamed columns, and CF-H-8.D5 stays open as a thesis limitation; S4 is filled for the
four predictors named here.

### 6.5 Memory

Dense output is a design requirement. Estimate for the one-hot matrix of about 640 columns: about 256 MB per 100 000
rows in float32 and about 512 MB per 100 000 rows in float64, the dtype of the E-1 encoder output; method: rows ×
columns × bytes per value, excluding copies the libraries make (XGBoost and LightGBM build their own binned data), so the
actual peak is higher [DERIVED; an estimate, not evidence]. Peak resident memory is measured per fold-job in STEP 3.2
(synthetic) and STEP 3.3 (timing run). Fold-jobs run one at a time with 8 threads. No change of dtype, encoder or
configuration to save memory without an Owner decision.

### 6.6 Native-categorical fallback (contingency only)

The one-hot design stays in force. A native-categorical configuration (XGBoost `enable_categorical=True`; LightGBM
`categorical_feature` = the 15 columns; category dtypes built from V_j with the same normaliser, `__UNKNOWN__` mapped to
missing) may be proposed only from STEP 3.2 test results or STEP 3.3 resource evidence. The review points are the
STEP 3.2 closure and the STEP 3.3 stage-1 gate; they grant no right to switch; a change needs a protocol amendment
approved by the Owner before any performance metric; a failed synthetic test or a material resource issue stops the
affected work and goes to the Owner with the evidence and options. Never automatic. [OWNER-DECIDED] (OD-P3-33)

### 6.7 Tests D-T1 to D-T12 (STEP 3.2, synthetic data)

| Test | PASS when |
|---|---|
| D-T1 fold isolation | the normaliser, encoder, imputer and WOE mapping are fitted from F only (spy: no V row seen) |
| D-T2 missing | missing seen in F → `__MISSING__`; missing not seen in F → `__UNKNOWN__` → all zeros |
| D-T3 rare versus unseen | a rare category of F → `__RARE__`; a value never seen in F → `__UNKNOWN__`, even when frequent in V |
| D-T4 V_j | correct for the four combinations of rare and missing presence in F |
| D-T5 invariant | no normaliser output outside V_j ∪ {`__UNKNOWN__`} |
| D-T6 encoder | `__UNKNOWN__` rows all zeros; each real category has its own column; a value injected after the normaliser and outside the vocabulary raises; each encoder's `drop` length equals its input columns, and a misaligned configuration raises |
| D-T7 token collision | a raw token in F or in V raises |
| D-T8 output | dense; per-fold schema recorded |
| D-T9 imputer | indicators and `keep_empty_features=True` behave as specified |
| D-T10 RF | NaN accepted with dense input; sparse input with NaN raises (guard) |
| D-T11 boosters | `enable_categorical=False` and `categorical_feature=[]` respected; no automatic categorical detection |
| D-T12 WOE branch | the same normaliser mapping; W-T8 and W-T9 pass |

Any failure → BLOCKED; no pipeline enters STEP 3.3 until all pass.

## 7. WOE (LR + WOE)

[OWNER-DECIDED] (OD-P3-20, OD-P3-36, OD-P3-71) unless marked otherwise.

Notation for one predictor j and one training partition F (at the STEP 3.8 refit, F = full Development): good =
`TARGET` 0, bad = `TARGET` 1; N_g and N_b the good and bad row counts of F; π = N_b / (N_g + N_b), from F only; bins
b = 1 … m_j of the fitted mapping: for a continuous predictor, the quantile bins of its non-missing values plus a
missing bin when F contains missing values of j; for a string predictor, one bin per element of V_j, so that its missing
bin is the element `__MISSING__` of V_j, present only when F contains missing values of j and counted once (m_j equals
the number of elements of V_j); g_b and d_b the good and bad counts of F in bin b.

| Element | Definition |
|---|---|
| Pseudo-counts | a_g = α·(1 − π) to the good class and a_b = α·π to the bad class of every bin; α = 1, not tuned |
| Smoothed distributions | p_g(b) = (g_b + a_g) / (N_g + m_j·a_g); p_b(b) = (d_b + a_b) / (N_b + m_j·a_b); each sums to 1 over the m_j bins |
| WOE | WOE_b = ln( p_g(b) / p_b(b) ) |
| Sign | positive: the bin holds relatively more good rows than F (lower risk); negative: more bad rows (higher risk) |
| Neutral value | when d_b / g_b = N_b / N_g, including an empty bin (g_b = d_b = 0), WOE = 0 [DERIVED], tested within 1e-12 |
| Single-class bins | g_b > 0, d_b = 0 → a finite positive WOE; g_b = 0, d_b > 0 → a finite negative WOE |
| Information value | IV_j = Σ_b (p_g(b) − p_b(b))·WOE_b on the smoothed distributions, for the top-K selection |
| Degenerate F | N_g = 0 or N_b = 0 raises an error (BLOCKED) |

Values without fold-train support (W0): a category unseen in F → WOE 0; a missing value of j when F had no missing
value of j → WOE 0; a missing value when F had missing values → the fitted missing-bin WOE; an empty bin → WOE 0; any
value without a rule → an explicit error. Each case is counted per fold and reported. WOE 0 means the value's evidence
equals F's population odds.

Binning and selection: `KBinsDiscretizer(subsample=None)` with quantile bins; B ∈ {5, 10, 20}, baseline 10; K ∈ {50,
100, 200, all}, baseline all; no correlation filter, no monotonic merge, no bin merging by project code, no unregistered
selection or merging step; the actual number of bins is recorded when repeated quantile edges give fewer than B. For
configurations A, B, C and X, which reuse D's parameters, K selects the top K of the current configuration's eligible
predictors by fold-train-only IV, never with validation-fold information. The weights of CW enter only the LR step; the
WOE tables use unweighted fold-train counts (§8). The LR step uses the registered LR settings of §10.1
[OWNER-DECIDED] (OD-P3-95); its `C` is tuned (§10.6).

Tests W-T1 to W-T13 (STEP 3.2; exact references computed independently by hand-written arithmetic in the test):

| Test | Input | PASS when |
|---|---|---|
| W-T1 empty bin | a bin with g = d = 0 | WOE = 0 within 1e-12 |
| W-T2 good-only bin | g > 0, d = 0 | finite, positive, equal to the reference within 1e-12 |
| W-T3 bad-only bin | g = 0, d > 0 | finite, negative, equal to the reference within 1e-12 |
| W-T4 very small bin | g = 1, d = 0 and g = 0, d = 1 | equal to the reference; closer to 0 than the unsmoothed log ratio where that is finite |
| W-T5 population-rate bin | d / g = N_b / N_g | WOE = 0 within 1e-12 |
| W-T6 sign | bins above and below the population bad rate | negative and positive respectively |
| W-T7 normalisation | any mapping | Σ p_g = 1 and Σ p_b = 1 within 1e-12 |
| W-T8 missing seen / unseen | F with and without missing values of j | fitted missing-bin WOE / 0, counter incremented |
| W-T9 unseen category | a validation category absent from F | 0, counter incremented |
| W-T10 leakage | validation rows changed | mapping, edges, IV ranks and selection unchanged |
| W-T11 no rule | a value outside every rule | explicit error |
| W-T12 degenerate F | F without bad rows | explicit error |
| W-T13 string missing bin | a string predictor with missing values in F | m_j equals the number of elements of V_j, `__MISSING__` counted once; WOE and IV equal the reference within 1e-12 |

W-T13 is added after version 1 (§28) [PROTOCOL; UD-72]. Any failure → BLOCKED; no WOE pipeline enters STEP 3.3 until
all pass.

## 8. Class weighting and sampling

[OWNER-DECIDED] (OD-P3-2, OD-P3-11, OD-P3-13, OD-P3-35, OD-P3-82) unless marked otherwise.

- **CW 1:4:** `sample_weight` with w_neg = 1 and w_pos = n_neg / (4·n_pos), the counts from the rows of the training
  partition of the fit (the outer fold-train for fold-jobs and the F1 refit; full Development for the STEP 3.8 refit);
  weighted positive mass : negative mass = 1 : 4; not `balanced`. One mechanism for every model, explicit
  `sample_weight`; never a silent switch to `scale_pos_weight` or `class_weight`; the mechanisms are not claimed fully
  equivalent. The roadmap's PHASE 3 content names `scale_pos_weight`; the design applies `sample_weight` to all five
  models (OD-P3-82). For LR + WOE only the LR step receives the weights; the early-stopping AUC on the inner validation is
  unweighted. Unsupported or inconsistent `sample_weight` → BLOCKED, never another mechanism.
- **OS 1:4 (XGBoost, LightGBM):** keeps every row and adds ⌈n_neg / 4⌉ − n_pos positives drawn with replacement.
- **US 1:4 (XGBoost, LightGBM):** keeps every positive and draws min(n_neg, 4·n_pos) negatives without replacement.
- OS and US use a random generator seeded with 42, are never tuned, and are applied only to training rows. Size factors
  for planning: OS ≈ 1.15, US ≈ 0.40.
- **Order for the boosters (F1):** outer fold-train → inner split → resample the inner-fit part (OS, US) → inner fit with
  early stopping on the untouched inner validation → rounds → resample the whole outer fold-train by the same rule →
  refit with those rounds → OOF predictions on V. LR, LR + WOE and RF fit once on the whole outer fold-train. The STEP 3.8
  refit resamples full Development by the same rule.
- **STEP 3.2 checks:** per estimator, the weights reach the fitted step (predictions change when the weights change); for
  LR, integer weights match duplicated rows within the S8 tolerance; for XGBoost and LightGBM with both shares at 1 the
  comparison with duplicated rows is diagnostic; for LR + WOE the WOE tables are identical with and without weights.
  RF `max_samples` with weights: a float `max_samples` draws `max_samples × sample_weight.sum()` weighted samples
  [EVIDENCE: scikit-learn 1.9 source], so CW changes both the bootstrap and the split criterion; STEP 3.2 checks the
  drawn samples through `estimators_samples_`. A failed check → BLOCKED.

## 9. Early stopping, the F1 fold procedure and refits

[OWNER-DECIDED] (OD-P3-25 to OD-P3-28, OD-P3-32, OD-P3-34) unless marked otherwise.

### 9.1 Inner split and F1

- Inner split: `StratifiedShuffleSplit(n_splits=1, test_size=0.1, random_state=42)` on the rows of F; exactly one split
  per fold, shared by every booster and configuration of that fold; the outer validation fold V is never used for early
  stopping or round selection.
- F1: the booster stops early on the inner split, then is refit on the whole of F with the rounds found — XGBoost
  `best_iteration + 1`, LightGBM `best_iteration_` — with no scaling and no inferred round count; the same parameters,
  weight rule and sampling rule; the OOF predictions come from the refit; the inner-split signal is discarded. Each
  booster fold-job makes two estimator fit calls. The rounds are chosen on about 90 % of F and applied to all of F: a
  controlled risk (R22) covered by F1-T1 to F1-T11.
- Round conventions under the pinned versions [EVIDENCE: xgboost 3.4.1 and lightgbm 4.7.0 sources]: XGBoost
  `best_iteration` is 0-based and the scikit-learn wrapper keeps every trained round (`save_best=False`), so the chosen
  count is `best_iteration + 1`; LightGBM sets `best_iteration = best_iter + 1` whether or not the stop fired, so
  `best_iteration_` (1-based) is the chosen count; neither attribute alone shows that the stop fired.

### 9.2 N_max, patience and the stopping metric

- **N_max = 5 000**, a hard upper bound on boosting rounds, not a default count or a target; early stopping may stop
  before it; never raised by the implementer; a change is a protocol amendment, runs affected by the old value are
  re-run under the new version. The cap is not evidence that 5 000 rounds suffice on every fold.
- **Patience r = 100**, `min_delta=0.0`.
- **AUC on the inner validation is the only early-stopping metric** of both boosters: an internal stopping signal, never
  recorded or reported as performance; no early-stopping score enters a log, a prediction output, an artifact or a
  comparison output.

| Library | Metric passed | Early stopping |
|---|---|---|
| XGBoost 3.4.1 | `eval_metric='auc'` on the estimator | the recording `EarlyStopping(rounds=r, metric_name='auc', data_name='validation_0', maximize=True, save_best=False, min_delta=0.0)` in `callbacks`; `eval_set` = the inner validation only; no `early_stopping_rounds` |
| LightGBM 4.7.0 | `metric='auc'` on the estimator; no `eval_metric` in `fit` | the recording wrapper of `early_stopping(stopping_rounds=r, first_metric_only=True, verbose=False, min_delta=0.0)` in `callbacks`; `eval_set` = the inner validation only, `eval_names=['inner_valid']`; no `early_stopping_round` parameter |

`first_metric_only=True` is a guard only, not sufficient evidence by itself: what decides is the evaluated metric list,
which must be exactly `['auc']` (K5, F1-T11).

### 9.3 Stop confirmation

Round counts alone never prove a stop. Terms: n_best, the best round count by the convention of §9.1; n_run, the rounds
actually run (XGBoost `get_booster().num_boosted_rounds()`; LightGBM the length of the list of inner-validation values
of the stopping metric that LightGBM's own `record_evaluation` callback keeps in `evals_result_`, its length only and
never a score, since the scikit-learn wrapper of LightGBM 4.7.0 keeps the trained model only up to the best iteration,
so that `booster_.current_iteration()` gives n_best [EVIDENCE: lightgbm 4.7.0 source, read in STEP 3.2 Pha 3 and by the
review PV6]); r, the patience; s, the 0-based iteration of the stop record. Evidence comes from the libraries' own
early-stopping logic observed by a recorder, never reimplemented: for XGBoost a subclass of
`xgboost.callback.EarlyStopping` whose `after_iteration` records s when the parent returns the stop signal; for LightGBM
a wrapper around the object returned by `lightgbm.early_stopping(...)`, keeping its `order`, which records s and the
best iteration of each `EarlyStopException` it re-raises. A record holds iterations, the metric name and the data-set
name, never a score.

| Check | Requirement |
|---|---|
| K1 | exactly one stop record, produced by the stop condition of the library's callback |
| K2 | n_run = s + 1 and n_run ≤ N_max |
| K3 | n_best equals the library attribute and the callback's best iteration at the record (+1 for both libraries' 0-based internal index) |
| K4 | n_run − n_best = r exactly |
| K5 | the record names `auc` and the inner-validation set; the evaluated metric names equal `['auc']` |
| K6 | exactly one early-stopping callback, enabled; no `early_stopping_rounds` (XGBoost) or `early_stopping_round` (LightGBM) parameter beside it |
| K7 | the refit uses `n_estimators` = n_best |

No stop record and n_run = N_max → "N_max reached without a confirmed stop". A stop record with any of K2 to K7
failing, or no stop record with n_run < N_max → "inconsistent stop record". Both: the fold-job is BLOCKED, no refit,
scope as in §9.4. Nothing turns BLOCKED into PASS.

**Rule L-b (a stop on round N_max):** XGBoost: accepted when the stop record shows that the parent returned the stop
signal on iteration N_max − 1 and K1 to K7 pass. LightGBM 4.7.0: on the last iteration the callback raises the same
exception whether or not its stop condition held, and the public interface gives no separate signal; when LightGBM
reaches exactly N_max the fold-job is BLOCKED; a genuine stop is never inferred from round arithmetic or from the
order of branches in the library source.

### 9.4 Scope when N_max is reached without a confirmed stop

No refit with rounds that early stopping did not confirm.

| Where | Scope | Consequence |
|---|---|---|
| timing run (U, pilot or re-run job) | the fold-job is BLOCKED | the timing run halts at this first BLOCKED; Owner decision |
| Optuna trial | the fold-job is BLOCKED; the trial is "incomplete (N_max)" and never T | the study continues within its window; every event reported |
| fixed configuration (T, CW, OS, US, X, A, B, C) | the configuration has no complete OOF and is BLOCKED; its comparisons are BLOCKED | Owner decision |
| U scoring run (a U scoring job) | the U scoring job is BLOCKED; the hash comparison of the run is BLOCKED (§19.10 item 5) and the run is not scored | Owner decision |
| STEP 3.8 refit | rounds = median of the five fold n_best; mean, min, max and SD reported as description; the Holdout never used to choose or change it; a BLOCKED fold blocks the refit | Owner decision |

The U scoring row is added after version 1 (§28) [PROTOCOL; UD-72].

### 9.5 Tests F1-T1 to F1-T11 (STEP 3.2)

| Test | PASS when |
|---|---|
| F1-T1 XGBoost, early stop triggered | a stop record exists and K1 to K7 pass; refit rounds = n_best = `best_iteration + 1`; the refit booster has exactly that many rounds |
| F1-T2 LightGBM, early stop triggered | a stop record exists and K1 to K7 pass; refit rounds = n_best = `best_iteration_`; the refit model has exactly that many iterations |
| F1-T3 N_max reached without a stop record | training runs to N_max with no stop record, including LightGBM's 'did not meet early stopping' raise and an XGBoost run whose callback never returned the stop signal; status 'N_max reached without a confirmed stop'; no refit; scope recorded as in §9.4; never confirmed from n_run − n_best alone |
| F1-T4 no scaling | refit rounds equal the chosen rounds exactly |
| F1-T5 split isolation | inner split ⊂ outer fold-train; inner validation ∩ outer validation = ∅; the outer validation fold is never an evaluation set |
| F1-T6 refit data | whole outer fold-train; CW weights from outer fold-train counts; OS and US resampling of the whole fold-train with seed 42; row counts as specified |
| F1-T7 OOF source | the OOF predictions equal the refit model's predictions on V |
| F1-T8 stopping score | absent from outputs, logs, artifacts and comparison outputs |
| F1-T9 stop on round N_max | XGBoost: a stop record on iteration N_max − 1 and K1 to K7 pass → confirmed; LightGBM: a raise on round N_max is not confirmed → BLOCKED (rule L-b) |
| F1-T10 inconsistent record | each of: n_run ≠ s + 1; n_best different from the callback's best iteration; n_run − n_best ≠ r; two stop records or two early-stopping callbacks; a disabled callback; no stop record with n_run < N_max; refit `n_estimators` ≠ n_best → BLOCKED, no refit |
| F1-T11 AUC decides alone | for both libraries the evaluated metric names on the inner validation equal `['auc']` (read in memory, never written); the stop record names `auc` and the inner-validation set; the stop iteration equals the one recomputed from the in-memory AUC curve with patience r; negative control: LightGBM with only `eval_metric='auc'` lists `binary_logloss` and is rejected |

The STEP 3.2 tests use their own synthetic N_max. Any failure → BLOCKED.

### 9.6 Seeds

Seed 42 for every seeded component: the estimator `random_state` of RF, XGBoost and LightGBM; the LightGBM
`data_random_seed`, which seeds the row sample from which LightGBM builds its histogram bins (§10.5; OD-P3-131); the
inner split; OS and US resampling; refit resampling (F1 and STEP 3.8); the sampler of each Optuna study. No model or
configuration identifier, no derived formula and no Python `hash()` enters any seed. The only other value is seed
43 = 42 + 1, used only in S8 check 5 (§17.2), where it replaces the estimator `random_state` alone. LR with `lbfgs` and
`KBinsDiscretizer(subsample=None)` take no random draws (STEP 3.2 study, P6-R: for LR and LR + WOE checks 1 and 2
repeated exactly, and check 5, which changes the seed of the LR estimator, left the predictions unchanged; no source
reading recorded). A shared seed does not by itself make training deterministic; only the S8 checks establish that.
[OWNER-DECIDED] (OD-P3-39, OD-P3-43)

## 10. Search spaces and fixed settings

[OWNER-DECIDED] (OD-P3-14, OD-P3-23, OD-P3-37, OD-P3-69, OD-P3-71) unless marked otherwise. Ranges are design choices,
not validated optima; none is widened and no dimension is added.

### 10.1 LR

Fixed: `penalty` unset, `l1_ratio=0.0` (L2); `solver='lbfgs'`; `max_iter=2000`; `tol=1e-4`; `fit_intercept=True`;
`class_weight=None`; non-convergence recorded. L2 under these settings [EVIDENCE: scikit-learn 1.9 source; passing
`penalty` raises a `FutureWarning`], checked at fit in STEP 3.2.

### 10.2 LR + WOE

Tuned: C, B, K (§10.6). Fixed: α = 1 and the settings of §7. The LR step: the fixed settings of §10.1 (`penalty` unset,
`l1_ratio=0.0`, `solver='lbfgs'`, `max_iter=2000`, `tol=1e-4`, `fit_intercept=True`, `class_weight=None`) [OWNER-DECIDED]
(OD-P3-95); no other solver, regularisation, tolerance, intercept or iteration limit without an Owner approval.

### 10.3 Random Forest

Fixed: `bootstrap=True`, `n_estimators=500`, `criterion='gini'`, `max_depth=None`, `min_samples_split=2`,
`min_weight_fraction_leaf=0.0`, `max_leaf_nodes=None`, `ccp_alpha=0.0`, `class_weight=None`, `oob_score=False`,
`warm_start=False`, `random_state=42`, `n_jobs=8` for the fit. Prediction (`predict_proba`) runs with `n_jobs=1`, so
that the probabilities of the trees are summed in one fixed order [OWNER-DECIDED] (OD-P3-131); the fit keeps its 8
threads.

### 10.4 XGBoost

Fixed: `learning_rate=0.05` (S5); `n_estimators` = N_max = 5 000; `eval_metric='auc'`; early stopping as in §9.2,
through the recording callback, no `early_stopping_rounds`; `objective='binary:logistic'`; `booster='gbtree'`;
`tree_method='hist'`; `device='cpu'`; `max_bin=256`; `reg_lambda=1.0`; `reg_alpha=0.0`; `gamma=0.0`; `missing=np.nan`;
`enable_categorical=False`; `random_state=42`; `n_jobs=8`; `fit(verbose=False)`.

### 10.5 LightGBM

Fixed: `subsample_freq=1`; `learning_rate=0.05` (S5); `n_estimators` = N_max; `metric='auc'`; early stopping as in
§9.2 through the recording wrapper; no `eval_metric`; no `log_evaluation`; `objective='binary'`; `boosting_type='gbdt'`;
`max_depth=-1`; `reg_lambda=0.0`; `reg_alpha=0.0`; `min_child_weight=1e-3`; `min_split_gain=0.0`; `max_bin=255`;
`use_missing=True`; `zero_as_missing=False`; `categorical_feature=[]`; `random_state=42`; `data_random_seed=42`, the
seed of the row sample from which the histogram bins are built, set apart from `random_state` so that the bins do not
change with the estimator seed [OWNER-DECIDED] (OD-P3-131); `subsample_for_bin=200000`, the scikit-learn wrapper's
default written out, which sets `bin_construct_sample_cnt` and changes no behaviour; `n_jobs=8`; `deterministic=True`
with `force_col_wise=True` (a pre-registered implementation and resource choice, not a claim that it is faster or more
accurate; never switched after a model-performance result; OD-P3-37); `verbosity=-1`. [EVIDENCE: lightgbm 4.7.0, the
C++ sources of the tag `v4.7.0`, read in the drafting of version 7 and by the review PV7 (the Python files of the
pinned package are byte-equal to the tag; that its compiled engine was built from these sources is not verified): an
explicit `data_random_seed` overrides the one drawn from the seed that `random_state` sets (source reading; first tested
in the STEP 3.3 code Pha), and when a fit has more rows than `bin_construct_sample_cnt` the bins are built from a sample
of that many rows drawn with it (also shown by the STEP 3.2 Pha 5 library check, P5-R2 run 3 row C, and by setting S-i
of the Pha 6 study).]

### 10.6 Per-parameter table

Optuna parameter names, and the order of the suggestion calls, which is the order of the rows for each model:
[PROTOCOL; UD-66], fixed so that a study can be repeated exactly. The "Search space" column names the Optuna distribution
of the search space (log-uniform: `FloatDistribution(log=True)`; uniform: `FloatDistribution`; integer:
`IntDistribution`, with `log=True` where marked log-uniform; categorical: `CategoricalDistribution`); it does not
describe how TPE samples. Library behaviour of the log and integer suggestions, of the float shares and of the
conversions: checked on synthetic data in STEP 3.2 (UD-60), every behaviour as registered except LightGBM
`min_child_samples`, recorded in its row below (OD-P3-131); a behaviour that differs is BLOCKED and presented to the
Owner, the specification never changed by the implementer.

| Model | Optuna name | Estimator parameter | Reason | Type | Search space | Range | Dependencies and constraints | Basis |
|---|---|---|---|---|---|---|---|---|
| LR | `C` | `C` | inverse L2 strength, the only LR capacity control | float | log-uniform | [1e-4, 1e2] | — | DQ5 |
| LR + WOE | `C` | `C` of the LR step | as LR | float | log-uniform | [1e-4, 1e2] | — | DQ5 |
| LR + WOE | `woe_bins` | B | binning resolution of continuous predictors | categorical | categorical | {5, 10, 20} | actual bins recorded when fewer than B (repeated quantile edges) | DQ5, OD-P3-71 |
| LR + WOE | `woe_top_k` | K | predictor count by fold-train IV | categorical | categorical | {50, 100, 200, all} | the top K of the current configuration's eligible predictors, from F only | DQ5, OD-P3-71 |
| RF | `max_features` | `max_features` | decorrelation of the trees | float share | log-uniform | [0.02, 0.5] | — | DQ5, OD-P3-71 |
| RF | `min_samples_leaf_share` | `min_samples_leaf` (float share) | leaf size | float share | log-uniform | [5e-5, 5e-3] | passed as the registered float share; its interaction with `bootstrap=True` and `max_samples` is documented, no exact multiplier or equivalence claimed | DQ5, OD-P3-71 |
| RF | `max_samples` | `max_samples` | bootstrap sample share | float share | uniform | [0.2, 1.0] | needs `bootstrap=True`; with CW see §8 | DQ5, OD-P3-71 |
| XGBoost | `max_depth` | `max_depth` | tree depth | integer | uniform | [3, 10] | — | DQ5, OD-P3-71 |
| XGBoost | `min_child_weight` | `min_child_weight` | minimum hessian sum per child | float | log-uniform | [1, 200] | — | DQ5 |
| XGBoost | `subsample` | `subsample` | row subsampling per tree | float share | uniform | [0.5, 1.0] | — | DQ5, OD-P3-71 |
| XGBoost | `colsample_bytree` | `colsample_bytree` | column subsampling per tree | float share | uniform | [0.3, 1.0] | — | DQ5, OD-P3-71 |
| LightGBM | `num_leaves` | `num_leaves` | tree size | integer | log-uniform | [15, 255] | — | DQ5 |
| LightGBM | `min_child_samples_share` | `min_child_samples` | leaf size | float share | log-uniform | [5e-5, 5e-3] | converted as `ceil(share × n_fit_rows)` separately for the inner fit, the F1 refit and the STEP 3.8 refit, n_fit_rows the rows actually supplied to that fit, after OS or US resampling where it applies; LightGBM applies `min_child_samples` to an estimate of the leaf count computed from the hessians, so it is not an exact row minimum per leaf, with or without bagging, and under class weights the estimate moves with the weights [EVIDENCE: lightgbm 4.7.0, the C++ sources of the tag `v4.7.0`, read in the drafting of version 7 and by the review PV7; the behaviour shown by the STEP 3.2 Pha 5 library check (P5-R2 run 3 row B; G-P5-2)] | DQ5, OD-P3-71, OD-P3-87, OD-P3-131 |
| LightGBM | `colsample_bytree` | `colsample_bytree` | column subsampling per tree | float share | uniform | [0.3, 1.0] | — | DQ5, OD-P3-71 |
| LightGBM | `subsample` | `subsample` | row subsampling | float share | uniform | [0.5, 1.0] | with `subsample_freq=1` | DQ5, OD-P3-71 |

### 10.7 Conditions

The booster learning rate 0.05 is not a validated optimum and is not reopened on any pilot result. CMP-04 and CMP-05
measure the joint effect of the learning-rate change (U keeps the library default) and the tuning of the other
parameters, never tuning alone. No fifth dimension. The trial budget follows S1 within the preliminary limit of 20 trials
per model. 20 trials cover the 12 (B, K) pairs of LR + WOE thinly, and with `n_startup_trials=10` at least half of a
20-trial study is random start-up sampling, since a failed trial does not count toward the start-up (§11); the budget
is not raised without an Owner decision.

## 11. Optuna study (STEP 3.4), configuration runs (STEP 3.5, STEP 3.6) and refit runs (STEP 3.8)

[OWNER-DECIDED] (OD-P3-22, OD-P3-38, OD-P3-68, DEC-046) unless marked otherwise.

- One sequential study per model on configuration D, no state shared between studies:
  `optuna.create_study(direction='maximize', sampler=TPESampler(seed=42, n_startup_trials=10, n_ei_candidates=24,
  multivariate=True, group=False, constant_liar=True), pruner=optuna.pruners.NopPruner())`. The sampler arguments equal
  the optuna 5.0.0 single-objective defaults and are written out so that a change of library default cannot alter the
  study [EVIDENCE: optuna 5.0.0 source].
- Objective: the mean of the five per-fold ROC-AUC values of a trial on Development (DEC-046); the per-fold values are
  recorded in the trial log.
- Scoring inside a study [OWNER-DECIDED] (OD-P3-146): the per-fold ROC-AUC of a trial is computed by the parent
  process of the study launch, in memory, from the predictions that its fold-job children return through the pipe,
  with the metric function that the scorer uses (§13); the values are written only to the trial log (§21.4), in the
  untracked run directory, and are never printed, on standard output, on standard error or through the logger of
  Optuna, or written to any other output. This scores the objective; it is not a run of the scoring command of plan
  §11 item 1. The study launch starts and a trial is scored only under the study token of §11.1: the launcher runs
  its check before the first fold-job, and the metric function runs it again before the first ROC-AUC of the launch.
- `study.optimize(objective, n_trials=n_m, timeout=W_m, n_jobs=1, catch=(IncompleteTrial,), callbacks=[stop_at_n_m])`
  [PROTOCOL; UD-66]: n_m is the trial count of S1, at most 20 (UD-13); W_m is the S1 window in seconds, preliminary 3 600;
  `IncompleteTrial` is a project exception raised by the objective when a fold-job of the trial times out, errors or is
  BLOCKED (N_max or an inconsistent stop record), after the trial's status is written to the trial log; any other
  exception stops the study and is BLOCKED and reported; `stop_at_n_m` stops the study once n_m trials have started,
  counting every state, so that at most n_m trials start whatever Optuna counts toward `n_trials`. Mapping to the
  pinned optuna 5.0.0 [OWNER-DECIDED] (UD-50; OD-P3-131) [EVIDENCE: optuna 5.0.0 source, read in STEP 3.2 Pha 5, in
  the drafting of version 7 and by the review PV7]: (1) `n_trials` counts every trial that the call starts, a failed
  one included, the count rising before the trial runs, so `stop_at_n_m` and `n_trials=n_m` agree and the callback
  stays as a guard; (2) a trial ended by `IncompleteTrial` is told `FAIL`, the call goes on and the callbacks receive
  it; (3) an exception outside `catch` is raised after its trial is told `FAIL` and before that trial's callbacks run,
  which stops the study (BLOCKED and reported, as above); (4) the TPE sampler counts only complete and pruned trials
  toward `n_startup_trials` and draws from its random sampler until that many exist, so each failed trial lengthens
  the random start-up; (5) `timeout` is compared with the elapsed time only before a new trial starts; (6)
  `study.stop()`, called by `stop_at_n_m`, sets a flag that the loop reads before the next trial.
- Window: W_m is the point after which no new trial is opened; it is not a hard timeout for a running trial, which
  continues its remaining fold-jobs, each bounded by the 2-hour fold-job timeout; the overrun and the number of completed
  trials are recorded. The implementer neither extends a window nor kills a running trial.
- Trial statuses in the trial log: complete, incomplete (timeout), incomplete (error), incomplete (N_max), incomplete
  (stop record). Only a trial whose five fold-jobs all completed is eligible as T.
- T = the best complete trial by the objective. Its status in the T record is FINAL, or HELD (DEC-060) when that trial
  is flagged (§18.3); a HELD T is not used until the Owner's decision after the investigation. A study ended by its
  window with fewer complete trials than n_m is labelled "budget-limited". No complete trial → BLOCKED and presented to
  the Owner.
- The tuned main run T = D runs the T parameters on the five folds; its predictions are compared with the best trial's
  OOF (§17.6).
- Outputs: the trial log, the T record, `best_params.json` (§21.6), the out-of-fold file of each complete trial (§21.2; version 9) and the run manifest.
- Not done: per-configuration tuning; pruning; raising the budget; the Holdout.

### 11.1 Tuning approval records and checks [OWNER-DECIDED] (OD-P3-146)

1. Study token: an `OD-P3-n` row of the decision record, `execution-plan-phase-3.md` §16, whose decision cell contains
   exactly one token `[TUNING APPROVAL: OWNER-APPROVED; RUN: NEXT; PROTOCOL-SHA256: <h>]`, which approves the next
   study launch of STEP 3.4, that one launch only, under the protocol version whose file has SHA-256 `<h>`, 64 lowercase
   hexadecimal characters; the row is committed before that launch.
2. T token: an `OD-P3-n` row of the same record whose decision cell contains exactly one token
   `[TUNED RUN APPROVAL: OWNER-APPROVED; STUDY-RUN: <run_id>; PROTOCOL-SHA256: <h>]`, which approves one tuned main run
   T = D from the study launch `<run_id>`, and the scoring of that run (§11.2), under that protocol version; the row is
   committed after gate G-s of the STEP 3.4 execution contract and before that run is launched.
3. Recognition and revocation: a revocation is a later committed row that contains `[TUNING APPROVAL REVOKED: <code of
   the approval row>]`, for either token. A token is recognised only when it matches its form exactly, inside the
   decision cell of a §16 row whose ID cell is the code; any other text is ignored, and a row without such a token is
   not an approval. A study token never approves a tuned main run, nor a T token a study launch; the token of §19.10 never approves a run of this section, nor a token of this section a U scoring run; the configuration-run token of §11.3 never approves a run of this section or a U scoring run, and neither the tokens of this section nor the token of §19.10 approve a configuration run; the refit token of §11.4 never approves a run of this section, a U scoring run or a configuration run, and no token of this section, of §11.3 or of §19.10 approves a refit run.
4. Approval check: one routine, run for the study token by the study launcher before its first fold-job and by the
   metric function of §11 before the first ROC-AUC of the launch, and for the T token by the launcher of the tuned main
   run before its first fold-job and by the scorer before the first metric of that run. It fails closed: any failed or
   undecidable step → BLOCKED, and nothing is fitted or scored. Its steps are numbered 1 to 13. Steps 1 to 7 are steps 1
   to 7 of §19.10 item 4, read for the token under check (in that step 4 the other approval that no run has consumed
   is, for a study token, another study token and, for a T token, another T token naming the same study run), and then:
   8. Earlier run: an earlier run is a run of the same kind with a different `run_id`; the run under check is never an
      earlier run, even when its own manifest already records the code (§19.10 item 4 step 9).
   9. Study token consumed: the manifest of an earlier study launch records the same approval code.
   10. T token consumed or mismatched: the manifest of an earlier tuned main run records the same approval code; or the
       run under check names a study run other than the one its token names; or the manifest of that study run does
       not exist or records no study token.
   11. Scorer on a tuned main run, not clean: the run manifest does not record exactly the approval code given to the
       scorer; or the run-end record of §21.4, written last by the launcher, is missing or does not show that no stop
       occurred and that every fold-job and every comparison of the run is done; or the run directory holds the marker
       of item 5.
   12. Launcher, run directory: a launcher is BLOCKED before its first fold-job when the directory of its `run_id`
       already exists; it makes this test before it creates that directory.
   13. When every step passes, a launcher writes the approval code, the commit id and the SHA-256 of the plan and
       protocol files at that commit to the run manifest before its first fold-job, so that the manifest of a run that
       ends early records the code; the scorer records them in its scores file (§21.4); the metric function records
       nothing.
5. Loss of a token: a run is BLOCKED when a step of its contract records that status; stopped when the Owner or a stop
   condition of its contract ends it; halted when it ends before its last fold-job has finished for any other cause
   or with no record of the cause (an outside kill of its process, an interpreter crash, a power failure). A run that
   ends in any of the three loses the token it ran under: step 9 or step 10 of item 4 refuses that token to a later
   run, through the manifest of that run, step 12 refuses a launch again under the same `run_id`, and step 11 refuses the
   scorer on that run itself, through its run-end record.
   A command of the scorer on the tuned main run that ends BLOCKED writes a marker in the run directory, which every
   later command of the scorer on that run reads and refuses (step 11), and that command loses the T token in the same
   way. A new study launch needs a new row with a new study token. A new tuned main run needs a new row
   with a new T token that names the same study run; the study is not launched again.

### 11.2 Scoring of the tuned main run [OWNER-DECIDED] (OD-P3-146)

The tuned main run T = D is not scored in memory: its parent process computes no metric of T, its fold-job children
return predictions only, and the parent writes the out-of-fold file (§21.2), the per-fold records (§21.3), A1 and A2
(§21.5) and the run manifest.

1. The comparison comes first, as in a U scoring run: for each model, when its five fold-jobs have ended, the launcher
   compares the predictions of T with the out-of-fold file of the trial selected as T (§17.6 row 2; §17.5) and records
   the outcome in the run manifest as `t_comparison`: `WITHIN-TOLERANCE`, or `BLOCKED` when a vector is missing, only
   hashes exist or a difference exceeds the tolerance. A BLOCKED comparison of any model stops the tuned main run for
   every model. When every fold-job and every comparison of the run is done with no stop, the launcher writes the
   run-end record (§21.4), last.
2. T is then scored by the scorer, by a separate command launched by the Owner (plan §11 item 1). The scorer runs the
   check of §11.1 for the T token, step 11 included, before its first metric, and scores the models of the run only when
   the run manifest records `t_comparison: WITHIN-TOLERANCE` for every model of the run. No model is scored on its own:
   a run with a BLOCKED comparison keeps its predictions unscored, and the Owner decides.
3. The scorer computes the metrics that §13 registers per outer fold, ROC-AUC, Brier score and log loss, with the
   metric function of §13, and writes them once to its scores file (§21.4); it prints one status line and never a
   metric. After scoring it runs the DEC-060 check of §18 on T. §19.10 applies to this scoring only as §11.1 takes its
   steps.

### 11.3 Configuration runs of STEP 3.5 and STEP 3.6 [OWNER-DECIDED: one run, one command and one token per configuration; the scoring by a separate command; the token form, Q1 (a) of 14:15] [PROPOSED: wording]

1. Configuration-run token: an `OD-P3-n` row of the decision record, `execution-plan-phase-3.md` §16, whose decision cell contains exactly one token `[CONFIGURATION RUN APPROVAL: OWNER-APPROVED; CONFIGURATION: <c>; RUN: <run_id>; STUDY-RUN: <study_run_id>; PROTOCOL-SHA256: <h>]` (the form decided, Q1 (a) of 14:15), which approves one run of configuration `<c>`, one of CW, OS, US, X, A, B and C, with the run identifier `<run_id>`, on the parameters of the T records of the study launch `<study_run_id>`, and the scoring of that run, under the protocol version whose file has SHA-256 `<h>`, 64 lowercase hexadecimal characters; the row is committed before that run is launched. A revocation is a later committed row that contains `[CONFIGURATION RUN APPROVAL REVOKED: <code of the approval row>]`. Recognition as §11.1 item 3.
2. Approval check: one routine, run by the configuration-run launcher before its first fold-job and by the scorer before the first metric of that run. It fails closed: any failed or undecidable step → BLOCKED, and nothing is fitted or scored. Steps 1 to 7 are steps 1 to 7 of §19.10 item 4, read for this token; in its step 4 the other approval that no run has consumed is another configuration-run token naming the same configuration. Then:
   8. Earlier run: as §11.1 item 4 step 8, for configuration runs.
   9. Consumed or mismatched: the manifest of an earlier configuration run records the same approval code; or the run under check has a configuration or a run identifier other than the token names; or the run under check names a study run other than the one its token names, as §11.1 item 4 step 10.
   10. Study run: the manifest of the study launch that the token names does not exist or records no study token; or a T record that it gives for a model of the configuration is not FINAL or differs from that manifest.
   11. Scorer on a configuration run, not clean: as §11.1 item 4 step 11; for OS and US, also when the run manifest does not record `rerun_comparison: WITHIN-TOLERANCE`.
   12. and 13. As §11.1 item 4 steps 12 and 13.
3. Loss of a token: as §11.1 item 5, for this token. A new run of the same configuration needs a new row with a new token and a new run identifier; the study is not launched again.
4. A configuration run computes no metric. In the OS run and in the US run, LightGBM on the outer fold that the STEP 3.5 contract fixes (§17.6 row 3) is fitted a second time, right after its reference fold-job; the launcher compares the two prediction vectors in memory under §17.5 at the tolerance of §17.3 and records `rerun_comparison` in the run manifest: `WITHIN-TOLERANCE`, or `BLOCKED` when a vector is missing, only hashes exist or a difference exceeds the tolerance. A BLOCKED comparison stops the run. When every fold-job and every comparison of the run is done with no stop, the launcher writes the run-end record (§21.4), last.
5. The scorer, by a separate command launched by the Owner (plan §11 item 1), runs the check of item 2, step 11 included, before its first metric; it scores every model of the run, per outer fold, with the metrics and the metric function of §13, writes them once to one scores file per model (§21.4), prints one status line and never a metric, and then runs the DEC-060 check of §18 on each result. A command that ends BLOCKED writes the marker of §11.1 item 5. §19.10 applies to this scoring only as this section takes its steps.

### 11.4 Refit runs of STEP 3.8 (OD-P3-170)

1. Refit token: an `OD-P3-n` row of the decision record whose decision cell contains exactly one token `[REFIT APPROVAL: OWNER-APPROVED; MODEL: <m>; CONFIGURATION: <c>; RUN: <run_id>; SOURCE-RUN: <source_run_id>; PROTOCOL-SHA256: <h>]`, which approves one refit run of model `<m>` in the carried configuration `<c>`, with the run identifier `<run_id>`, its parameters taken from the T record of the model in the study run that the manifest of `<source_run_id>` names, its rounds from the per-fold records of the run `<source_run_id>` that produced the scores of `<c>`, under the protocol version whose file has SHA-256 `<h>`; the row is committed after gate G-37 of the STEP 3.7 and 3.8 contract, after the carried-list record of item 2 and after the STEP 3.7 docs commit, and before that run is launched. A revocation is a later committed row that contains `[REFIT APPROVAL REVOKED: <code of the approval row>]`. Recognition as §11.1 item 3.
2. Carried list: derived from the `tb1` field of the results file of the STEP 3.5 comparison command, that file checked against the SHA-256 that pin file 1 of the STEP 3.7 and 3.8 contract lists: for each model, T, plus its TB1 choice when that choice is CW, OS or US; a model whose `tb1` value is HELD or BLOCKED has no carried configuration. At gate G-37 the Owner records the list in an `OD-P3-n` row of the decision record whose decision cell contains exactly one record `[CARRIED LIST: OWNER-RECORDED; PIN-FILE-1-SHA256: <p>; lr_woe: <v>; lr: <v>; rf: <v>; xgboost: <v>; lightgbm: <v>]`, where `<p>` is the SHA-256 of pin file 1, 64 lowercase hexadecimal characters, never the SHA-256 of a comparison results file, and each `<v>` is `T`, `T+CW`, `T+OS` or `T+US`, or `HELD` or `BLOCKED` when the `tb1` value of that model is HELD or BLOCKED. The record approves no run; it is recognised only when it matches this form exactly, as §11.1 item 3 states for a token. A `tb1` value HELD or BLOCKED for a model: every refit of that model is BLOCKED and reported to the Owner.
3. Approval check: one routine, run by the refit launcher before its refit job. It fails closed. Steps 1 to 7 are steps 1 to 7 of §19.10 item 4, read for this token; in its step 4 the other approval that no run has consumed is another refit token naming the same model and configuration. Then: 8. earlier run, as §11.1 item 4 step 8, for refit runs; 9. consumed or mismatched: an earlier refit run records the same code, or the run under check has a model, configuration, run identifier or source run other than the token names; 10. source run, modelled on §11.3 item 2 step 10: the manifest of the run `<source_run_id>` does not exist; or it records neither the code of a T token (§11.1 item 2), when `<c>` is T, nor the code of a configuration-run token naming `<c>` (§11.3 item 1), when `<c>` is CW, OS or US; or its run-end record (§21.4) is missing or does not show that no stop occurred and that every fold-job and every comparison of that run is done; or a per-fold record of that run that the refit reads differs from the SHA-256 that its manifest lists; or, for XGBoost and LightGBM, the per-fold records of that run do not hold the five fold n_best of the model; 11. parameters: the manifest of the study run that the manifest of the source run names does not exist or records no study token; or the T record of the model in that study run is not FINAL or differs from the manifest of that study run, through the same T-record check that §11.3 item 2 step 10 uses for a configuration run; 12. carried list: the decision record holds no row with a carried-list record of item 2, more than one, or a malformed one; or the pin file 1 given to the launcher differs from the SHA-256 that the record names; or the STEP 3.5 comparison results file given to the launcher differs from the SHA-256 that pin file 1 lists; or the list derived again from the `tb1` field of that file differs from the record; or the token's model and configuration are not on the list; 13. and 14. as §11.1 item 4 steps 12 and 13.
4. Loss of a token: as §11.1 item 5, for this token. A new refit run of the same model and configuration needs a new row with a new token and a new run identifier.
5. A refit run computes no metric. It runs one refit job (§19.2), then its re-run, a second refit job with the same inputs, right after it; the parent holds the two prediction vectors on the Development rows in memory and compares them under §17.5 as OD-P3-51 registers the comparison: with both vectors, the tolerance of §17.3 applies (UD-47); hashes only: exact equality, else BLOCKED; a missing vector or missing evidence: BLOCKED. The parent records `rerun_comparison` in the run manifest: `WITHIN-TOLERANCE` when that rule passes, otherwise `BLOCKED`; a BLOCKED comparison stops the run; the evidence of §17.6 for STEP 3.8 is recorded in the run manifest; when the refit, its re-run and the comparison are done with no stop, the launcher writes the run-end record (§21.4), last. A predictor of the LR branch in UD-63 case 2 or case 3 in a refit job makes the refit run reported and BLOCKED before the refit is accepted, the Owner deciding (§6.2).
6. The rounds of a booster refit are the median of the five fold n_best recorded in the per-fold records of the source run; a fold n_best missing or recorded as BLOCKED → the refit run is BLOCKED before its fit. The mean, minimum, maximum and SD of the five fold n_best are recorded in the run manifest as description (the description of §9.4); the median, minimum and maximum are published as integers under §22; the mean and the SD are not published. The LightGBM leaf share is converted with the rows supplied to the refit fit. LR, LR + WOE and RF take no rounds.

## 12. U and the pilot corner (STEP 3.3)

[OWNER-DECIDED] (OD-P3-21, OD-P3-22, OD-P3-31)

| Model | U | Pilot corner (booster learning rate 0.05) |
|---|---|---|
| LR | library default of C; fixed settings of §10.1 (§5.2) | C = 1e2 |
| LR + WOE | B = 10, K = all, C = 1.0; LR step as §10.1 | C = 1e2, B = 20, K = all |
| Random Forest | library defaults of the tuned parameters; fixed settings of §10.3, `n_estimators=500` | `max_features` = 0.5, `max_samples` = 1.0, leaf share 5e-5 |
| XGBoost | library defaults of the tuned parameters and of `learning_rate`; other fixed settings of §10.4; F1 early stopping | `max_depth` = 10, `min_child_weight` = 1, `subsample` = 1.0, `colsample_bytree` = 1.0 |
| LightGBM | library defaults of the tuned parameters and of `learning_rate`; other fixed settings of §10.5; F1 early stopping | `num_leaves` = 255, leaf share 5e-5, `subsample` = 1.0, `colsample_bytree` = 1.0 |

U is a matrix configuration: its OOF predictions are the reference of CMP-01 to CMP-05, persisted and scored only through
the U scoring run (§19.10). The pilot corner is the costliest corner of each search space: it gives the pessimistic
fold-job time of the budget formula, N_max behaviour and peak memory at the largest configuration; it measures runtime,
resources, rounds and determinism only, and is never persisted, scored, ranked or used to choose a model.

## 13. Metrics

[OWNER-DECIDED] (OD-P3-15, OD-P3-11, OD-P3-18)

| Metric | Use | Source |
|---|---|---|
| ROC-AUC per outer fold | primary | OD-P3-15 |
| mean of the five per-fold ROC-AUC values | the Optuna objective and the DEC-060 statistic | DEC-046, DEC-060 |
| Δₖ, Δ̄, SD_B, SD_A | comparison statistics computed from the per-fold ROC-AUC | OD-P3-1 |
| Brier score and log loss of the uncalibrated OOF probabilities | descriptive only, computed per outer fold and reported as the five values and their mean; never used to claim probability quality or to select a model | OD-P3-11 (R-B), OD-P3-94 |

The Brier score and the log loss are computed separately on each of the five outer folds, from that fold's OOF
probabilities (OD-P3-94). No other metric is computed in PHASE 3 (OD-P3-86): the ROC-AUC of
the pooled OOF vector, which the design draft lists as descriptive under a proposed status (§27.1), is not computed or
reported, no approved decision requiring it; another metric needs a protocol amendment. Metrics are computed by the scorer, or for STEP 3.4 trials by
the objective, only within the scope the gates of the run allow; the timing run and the pilot compute none (§19).
Unrounded values decide; reports may show four decimal places.

## 14. Comparisons and the DEC-026 rule

[OWNER-DECIDED] (OD-P3-1, OD-P3-16)

DEC-026 verbatim: "Tính khoảng tin cậy cho AUC và so sánh cặp giữa các model trên cùng fold. Chênh lệch nhỏ hơn độ
lệch chuẩn CV không được gọi là cải thiện."

For a comparison of a new configuration against a reference on the pinned folds k = 0 … 4: Δₖ = AUC(new)ₖ −
AUC(reference)ₖ; Δ̄ the mean of the five Δₖ; SD_B the sample SD (n − 1) of the five Δₖ, the decision rule; SD_A the
sample SD (n − 1) of the reference's five fold AUCs, always reported. Reading: Δ̄ > SD_B (strict) → "improvement" (TUNE,
IMB, XMOD) or "contribution observed" (EXT, TAB); Δ̄ < −SD_B → "lower"; otherwise "no difference shown". Identical
predictions give Δ̄ = 0 and "no difference shown". An empirical interpretation rule, not a statistical test: no
p-value and no significance wording. Reported for every comparison: the five Δₖ, Δ̄, SD_B, SD_A and the reading.

| ID | Purpose | Model | New | Reference |
|---|---|---|---|---|
| CMP-01 | TUNE | LR + WOE | T | U |
| CMP-02 | TUNE | LR | T | U |
| CMP-03 | TUNE | RF | T | U |
| CMP-04 | TUNE | XGBoost | T | U (learning rate also differs) |
| CMP-05 | TUNE | LightGBM | T | U (learning rate also differs) |
| CMP-06 | IMB (R-B) | LR + WOE | CW | T |
| CMP-07 | IMB (R-B) | LR | CW | T |
| CMP-08 | IMB (R-B) | RF | CW | T |
| CMP-09 | IMB (R-B) | XGBoost | CW | T |
| CMP-10 | IMB (R-B) | XGBoost | OS | T |
| CMP-11 | IMB (R-B) | XGBoost | US | T |
| CMP-12 | IMB (R-B) | LightGBM | CW | T |
| CMP-13 | IMB (R-B) | LightGBM | OS | T |
| CMP-14 | IMB (R-B) | LightGBM | US | T |
| CMP-15 | EXT | LR + WOE | D (= T) | X |
| CMP-16 | EXT | LR | D | X |
| CMP-17 | EXT | RF | D | X |
| CMP-18 | EXT | XGBoost | D | X |
| CMP-19 | EXT | LightGBM | D | X |
| CMP-20 | TAB | LR + WOE | B | A |
| CMP-21 | TAB | LR + WOE | C | A |
| CMP-22 | TAB | LR + WOE | D | A |
| CMP-23 | TAB | LR | B | A |
| CMP-24 | TAB | LR | C | A |
| CMP-25 | TAB | LR | D | A |
| CMP-26 | TAB | RF | B | A |
| CMP-27 | TAB | RF | C | A |
| CMP-28 | TAB | RF | D | A |
| CMP-29 | TAB | XGBoost | B | A |
| CMP-30 | TAB | XGBoost | C | A |
| CMP-31 | TAB | XGBoost | D | A |
| CMP-32 | TAB | LightGBM | B | A |
| CMP-33 | TAB | LightGBM | C | A |
| CMP-34 | TAB | LightGBM | D | A |
| CMP-35 | XMOD | LR vs LR + WOE | LR, T | LR + WOE, T |
| CMP-36 | XMOD | RF vs LR + WOE | RF, T | LR + WOE, T |
| CMP-37 | XMOD | XGBoost vs LR + WOE | XGBoost, T | LR + WOE, T |
| CMP-38 | XMOD | LightGBM vs LR + WOE | LightGBM, T | LR + WOE, T |

Counts: TUNE 5, IMB 9, EXT 5, TAB 15, XMOD 4 = 38. The 9 IMB comparisons feed R-B; the other 29 are descriptive and never
select a final model. A comparison whose configuration is BLOCKED is BLOCKED (§9.4); a comparison that uses a result
held under DEC-060 is held (§18.3; OD-P3-131).

Optimism of the readings [PROTOCOL; UD-72] (sources: plan §14, risk "tuned-CV optimism" with descriptive wording;
design draft §4, "tuned CV, optimistic"): T is the best of the trials evaluated on the same five folds, so a TUNE
comparison (CMP-01 to CMP-05) reads T optimistically; the EXT and TAB comparisons reuse T's parameters, selected on D,
which favours D (§5.2). Every reading is reported as a tuned-CV reading, optimistic, and descriptive.

## 15. R-B and TB1

[OWNER-DECIDED] (OD-P3-11, OD-P3-17)

R-B verbatim (revision 3): "Chọn R-B: * Giữ baseline. * Tối đa một cấu hình thay thế cho mỗi model nếu đạt tiêu chí
DEC-026 theo metric chính đã đăng ký. * Các cấu hình khác vẫn phải được lưu kết quả và báo cáo trung thực, không xóa vì
kết quả kém. * Brier/log loss trước calibration chỉ là thông tin mô tả, không dùng để khẳng định chất lượng xác suất cuối.
* Không lựa chọn bằng Holdout." Revision 4: "Giữ R-B: baseline và tối đa một cấu hình thay thế cho mỗi model nếu đáp ứng
tiêu chí đã đăng ký trước. Vẫn báo cáo đầy đủ các cấu hình đã chạy, kể cả cấu hình không được giữ."

TB1, an addition to R-B for each model: (1) baseline T; (2) CW, OS and US compared with T on per-fold ROC-AUC and paired
differences on the same folds (CMP-06 to CMP-14); (3) a variant qualifies when Δ̄ > SD_B; (4) none qualifies → keep T;
(5) several qualify → the largest Δ̄; (6) a true tie → CW, then OS, then US. Unrounded values decide. A heuristic for a
choice on Development CV, not a hypothesis test and not a guarantee of generalisation; choosing the largest of up to
three values makes the carried difference optimistic. R-B's text and the DECs are unchanged.

## 16. Primary reports and the S7 scope

[OWNER-DECIDED] (OD-P3-9, OD-P3-18, OD-P3-23, OD-P3-74)

1. Primary reports in PHASE 3 are per-fold AUC and paired differences only: per comparison the five Δₖ, Δ̄, SD_B, SD_A
   and the reading of §14.
2. No interval, test, p-value or significance wording is produced in PHASE 3; nothing is called a confidence interval.
   DeLong on pooled OOF is not assumed valid for the CV design. The options of the UD-12 methodology note (b) DeLong on
   pooled OOF, (c) DeLong per fold, (d) a corrected resampled interval, which needs repeated resampling of Development
   [UNVERIFIED: the exact scheme is in the full text; UD-73] that OD-P3-67 excludes, and (e) a case bootstrap of pooled
   OOF are NOT USED IN PHASE 3.
3. The multiplicity illustration below is printed beside the comparison table with its assumption stated.
4. The PHASE 4 inference method, including whether DeLong on the Holdout for the locked model is used, and the confidence
   interval and comparison method DEC-026 asks for, are registered in the PHASE 4 protocol before the Holdout opening
   (UD-24); this protocol does not choose them.

Multiplicity illustration, not a measured error rate. Assume, contrary to fact, that the five Δₖ of a comparison are
independent normal draws with mean zero. Then Δ̄ / (SD_B / √5) has a t distribution with 4 degrees of freedom and the
reading "improvement" happens when t₄ > √5.

| Quantity, under that assumption | Value |
|---|---|
| P(one null comparison reads "improvement") = P(t₄ > √5) | ≈ 0.0445 |
| P(it reads "improvement" or "lower") | ≈ 0.089 |
| Expected "improvement" readings among the 38 comparisons | ≈ 1.7 |
| Expected "improvement" readings among the 9 R-B comparisons | ≈ 0.4 |
| P(at least one of 38 independent null comparisons reads "improvement") | ≈ 0.82 |
| P(at least one of the 9 R-B comparisons reads "improvement"), if independent | ≈ 0.34 |
| Upper bound for that probability without independence (9 × 0.0445) | ≈ 0.40 |

The fold differences are not independent (the fold-train sets overlap), the comparisons share references (T for the 9
IMB comparisons, A for the 15 TAB comparisons) and the Δₖ need not be normal; the true rates can be higher or lower.

## 17. Determinism and slot S8

[OWNER-DECIDED] (OD-P3-7, OD-P3-24, OD-P3-43, OD-P3-47, OD-P3-50, OD-P3-51, OD-P3-84) unless marked otherwise. No
byte-identical promise; a prediction difference between runs → BLOCKED, investigated, evidence kept; a tolerance never
turns a non-reproducing run into PASS by itself.

### 17.1 Exact match

Split IDs and fold assignments; schema; experiment configuration; vocabularies and encoding rules; fitted preprocessing
values (medians, scaler moments, bin edges, WOE tables, selected predictors); metrics from the same prediction file by
the same procedure.

### 17.2 Synthetic study (STEP 3.2, before any real result)

| Check | Expected outcome | Use |
|---|---|---|
| 1. same process, same configuration, twice | identical | determines the tolerance |
| 2. two processes, same environment and 8 threads | identical | determines the tolerance |
| 3. 1 thread against 8 threads | not assumed identical | diagnostic only; the main configuration stays at 8 threads, the forest's prediction at 1 (§10.3) |
| 4a. rows passed to prediction permuted | predictions by row identical | must hold |
| 4b. training rows permuted | may differ for models with sampling | diagnostic; training order is pinned by `splits.json` |
| 5. seed changed | only the estimator `random_state` changes, from 42 to 43, the same for all five models; the inner split and resampling keep 42; a difference expected for RF and for boosters with `subsample` or `colsample_bytree` below 1; none expected for LR, LR + WOE or boosters with both shares at 1 | positive control; seed 43 used only here |
| 6. preprocessing changed (for example B or `c_min`) | differs | positive control |

For LightGBM, the seed that `random_state` sets also drew the row sample from which the histogram bins are built when
the training rows exceed `bin_construct_sample_cnt` (STEP 3.2 library check and setting S-i of the study; G-P5-3).
From version 7 that sample is drawn with the fixed `data_random_seed` of §10.5, which check 5 does not change, so the
check-5 expectation applies to LightGBM as registered (OD-P3-131). If check 5, or any S8 check run again after
version 7, does not behave as expected, the result is recorded, the expectation is not edited afterwards, and the
result is BLOCKED and goes to the Owner before the next run of the PHASE 3 runner [OWNER-DECIDED] (OD-P3-131); no
control is relaxed because slot S8 is filled. The STEP 3.2 study (proof P6-R) found two results that differ from
these expectations, setting S-d in checks 1 and 2 (§17.3) and setting S-i in check 5; the Owner reviewed both before
the STEP 3.3 contract (OD-P3-131).

### 17.3 Tolerance (UD-17)

Exact repeats in checks 1 and 2 → tolerance 0; differences no larger than 1e-9 → the smallest power of ten covering the
largest observed difference, never above 1e-9; a difference above 1e-9 or without an explanation → BLOCKED, no
widening. The Owner approves the final tolerance before the STEP 3.3 contract is locked; without enough evidence S8 stays
AWAITING EVIDENCE (UD-17) and no STEP 3.3 contract is made. No tolerance is chosen to make a test pass.

Final tolerance [OWNER-DECIDED] (OD-P3-131; slot S8 filled): 1e-15 for every model. Source: proof P6-R of the STEP 3.2
study; checks 1 and 2 repeated exactly in every setting in which they ran but S-d (a random forest with a float leaf
share and a float row share), whose largest difference in both is covered by 1e-15 and is not above 1e-9; setting S-i
(LightGBM, more fold-train rows than the bin construction sample) ran checks 1 and 5, not check 2; if a real LightGBM
fit has more rows than that sample, its first two-process repeat is the U against U re-run of the timing run (§17.6).
Explanation accepted by the Owner: the forest summed the probabilities of its trees in the order its threads finished,
so that leaves holding class fractions gave sums that differ in their last bits [EVIDENCE: scikit-learn 1.9.0 source,
read in STEP 3.2 Pha 6, in the drafting of version 7 and by the review PV7]. From version 7 the forest predicts with one
thread (§10.3); the tolerance is not lowered after that change.

### 17.4 Model artifacts

Byte-identical files are not required; fitted content is compared (LR coefficients and intercept, XGBoost tree dumps,
LightGBM model text without header metadata, RF tree arrays), together with the predictions. A fitted-model hash
difference is recorded separately and never read as proof that two models are identical or different.

### 17.5 Evaluation

An exact-match output that differs → BLOCKED; predictions beyond the approved tolerance → BLOCKED; predictions within it →
evaluated under this protocol, not BLOCKED because a hash differs; on real data an unexplained difference → BLOCKED and
investigated. This rule governs comparisons in which both prediction vectors are available. The comparison of the U
scoring run with the timing run has hashes only and follows §19.10.

### 17.6 Registered re-runs and comparisons

| Comparison | STEP | Rule |
|---|---|---|
| U job against U re-run job, fold 0, five models | 3.3 (timing run) | hashes (§19.9) for exact equality; when they differ, the largest absolute difference computed in memory by the orchestrating parent, never written as predictions; judged under §17.5 |
| tuned main run T against the best trial's OOF | 3.4 | both vectors available: the out-of-fold file that the study kept for the trial selected as T (§21.2) and the predictions of the tuned main run; §17.5; a difference beyond the tolerance → BLOCKED; a vector missing, or hashes only, → BLOCKED (review N-05) [OWNER-DECIDED] (OD-P3-146) |
| one OS and one US re-run, both on LightGBM, on the fold fixed in the STEP 3.5 contract | 3.5 | §17.5; a STEP 3.5 design choice, not a conclusion about the five model families (OD-P3-47) |
| each STEP 3.8 refit re-run once against its reference refit | 3.8 | with both prediction vectors, the tolerance of §17.3 applies (UD-47, decided by Q-4 (a) of 2026-11-13, recorded in OD-P3-169; registered by OD-P3-170); within it → PASS on the prediction criterion, a fitted-model hash difference recorded separately; beyond it → BLOCKED, evidence kept, tolerance unchanged; hashes only → exact equality, else BLOCKED; a missing prediction or evidence → BLOCKED; similar predictions never establish identical models (OD-P3-51) |

STEP 3.8 re-run prediction set and evidence (UD-48, option (a), OD-P3-84): for each refit and its re-run, the predictions
on the Development rows in `splits.json` order are held in memory by the orchestrating parent only and never written as
a file or artifact; evidence per refit: configuration hash, seed values, rounds, the SHA-256 of the fitted content of both
runs (§17.4), the hashes of both prediction vectors (§19.9), the largest absolute prediction difference and the status.
No in-sample metric is computed; this never bypasses or changes UD-59 (OD-P3-72). UD-47 is decided in version 11: the final tolerance of §17.3, the same for every model (decided by Q-4 (a), recorded in OD-P3-169; registered by OD-P3-170).

## 18. DEC-060 handling

[OWNER-DECIDED] (OD-P3-54, OD-P3-79, OD-P3-80; C5 of the STEP 3.0 contract) unless marked otherwise.

### 18.1 Source, retrieval and run-time use

Retrieval and registration, once, at STEP 3.0 Pha 3: the rule was taken only from
`docs/evidence/15-quality-leakage-audit/threshold/evidence.json`, key `threshold`, the source DEC-060 names; no other
file of that folder. Retrieval on 2026-10-19, after the three C1 checks passed (tracked; no status output; equal to its
committed version); SHA-256 of the file `e447e87ed46ce8e10078c5e700f8d739ca1d6bf7754a3a5165233c96d650062c`. At
retrieval, a missing or unreadable file, a missing key or invalid content would have been BLOCKED and never replaced by
0.90 or any other value (OD-P3-54); the retrieval succeeded and registered the fields below.

| Field | As read |
|---|---|
| `dec` | DEC-060 |
| `decided` | 2026-10-09 |
| `kind` | project-specific investigation trigger |
| `reference` | CP4-2026-10-09/leakage-warning-trigger |
| `rule` | `mean_5fold_development_roc_auc >= 0.90` |
| `statistic` | mean ROC-AUC over the five existing Stratified CV folds on Development |
| `operator` | `>=` |
| `value` | 0.9 |

Semantics recorded from the key: an activated trigger requires an investigation and does not confirm leakage; a value
below 0.90 does not establish that leakage is absent; the trigger applies only to the mean ROC-AUC of the existing
Development five-fold protocol; it is not a model-selection criterion, decision cutoff, tuning objective or PASS/FAIL
gate; it is not changed after model results are inspected. The key also holds a field with a Development figure and a
list of superseded proposals; neither is copied into this protocol or any other output (C5).

Run-time use [OWNER-DECIDED] (OD-P3-98): every DEC-060 check of PHASE 3 applies the rule registered above, as written in
this protocol: the mean ROC-AUC over the five Development folds, operator `>=`, threshold 0.90. No runner, scorer or test,
and no step of the implementer, opens, parses, reads or searches `evidence.json` or its key `threshold` to obtain or
confirm the rule; applying the registered value is not a replacement of it. Where a STEP contract requires the source to
be shown unchanged, the only permitted check is the SHA-256 of the file's bytes compared with the value above, run as
that contract allows, without parsing, printing or searching the content; a mismatch is BLOCKED and goes to the Owner,
and the rule is never re-read.

### 18.2 Results covered

The trigger applies to every final five-fold Development ROC-AUC result that is reported, compared or used in a
decision, for the registered configurations U, T, CW, OS, US, X, A, B and C within each configuration's model scope: U
after the U scoring run (STEP 3.3); each complete Optuna trial and the tuned main run T (STEP 3.4); CW, OS and US
(STEP 3.5); X, A, B and C (STEP 3.6). It is not applied to the timing run, the pilot or a refit without a metric.

### 18.3 Optuna trials

A trial whose result hits the trigger is flagged for investigation in the trial log; the value passed to the sampler is
unchanged; no trial or model is excluded permanently because of the trigger; a flagged result is not used to recognise
success or to finalise a selection until the trigger is handled; after the investigation, its further use follows this
protocol and the Owner's decision under §18.5.

Held state [OWNER-DECIDED] (OD-P3-90, OD-P3-96): when the best complete trial of a study is flagged, the T of that
model is HELD (DEC-060) in the T record and in `best_params.json` (§21.6); a HELD T is not used to recognise success, to
finalise the selection or as the parameters of a STEP 3.5 or STEP 3.6 run. Machine-readable status [PROTOCOL; UD-66]:
every result the trigger covers carries `dec060_status` in its record (the trial log for a trial; for a scored configuration, the scores file of each model, which the scorer writes after the run manifest is complete and which that manifest does not list): `not-flagged`; `held`, from the flag until the Owner's decision; `cleared`, after an investigation that
finds no leakage and no recorded defect, by the Owner's decision, the result then considered again under the registered
selection rule (§18.5); `finding`, when a leakage or defect finding is recorded, the result handled according to the
evidence and the approved scope. The T record and `best_params.json` carry `t_status` `HELD-DEC060` while the selected
trial is `held`. While any T is `HELD-DEC060`, any triggered result is BLOCKED for recognition of success (§18.4), or a
decision that a STEP 3.5 or STEP 3.6 run needs is open or BLOCKED, STEP 3.5 and STEP 3.6 do not start. A flagged CW, OS or US result is not used by
TB1 until it is handled, and the R-B outcome of that model is HELD until then [DERIVED: OD-P3-79]. A HELD or BLOCKED
status ends only by the Owner's decision after the investigation report (§18.5).

Results held under DEC-060 in the comparisons [OWNER-DECIDED] (UD-69; OD-P3-131): a flagged result of U, X, A, B or C
carries `dec060_status` `held`, as every result the trigger covers does; every comparison that uses a result held under
DEC-060, of T, CW, OS or US as well as of U, X, A, B or C, as the new configuration or as the reference (§14), is
neither reported nor used until the investigation report and the Owner's decision (§18.4); after that decision it is
handled as T above: on `cleared` the comparison is reported as registered, on `finding` the result is handled according
to the evidence and the approved scope (§18.5). This adds to the rules above for T and for TB1 and relaxes none of
them.

### 18.4 Investigation

Scope: (1) feature and target leakage; (2) preprocessing, and its fit within the fold-train only; (3) table joins, labels
and data timing; (4) the fold split, duplicates and dependence between rows; (5) metric correctness and result
provenance; (6) recorded deviations directly related to the result. Rules: existing evidence first; a triggered result
is BLOCKED for recognition of success until an investigation report and an Owner decision exist; no refit, tuning, model
change, data change or Holdout opening by the implementer; any work that runs code or produces a new result needs its
own permission. A trigger not hit does not exclude leakage.

### 18.5 Outcome

The trigger starts an investigation; it is not a criterion for selecting or excluding a model and not a performance
PASS/FAIL gate. If the investigation finds no leakage and no recorded defect, the result is considered again under the
registered selection rule. If it finds one, the result is handled according to the evidence and the approved scope;
nothing is excluded automatically for exceeding the threshold. DEC-054 and DEC-060 are not edited.

## 19. Slot S1: timing run, budget and the U scoring run

[OWNER-DECIDED] (OD-P3-6, OD-P3-22, OD-P3-30, OD-P3-40, OD-P3-41, OD-P3-46, OD-P3-68, OD-P3-85) unless marked
otherwise.

### 19.1 Option B and storage controls

Boosters stop early on the inner split as in every later fold-job; the inner-split AUC is an internal stopping signal,
never used to choose a model, rank a configuration or set the budget, and never stored. The outer validation fold is
never the early-stopping set. Logging and storage controls, each verified by a STEP 3.2 test: XGBoost `fit(verbose=False)`;
LightGBM `early_stopping(..., verbose=False)`, no `log_evaluation`, `verbosity=-1`. Both libraries keep the inner-split
scores inside the fitted object [EVIDENCE: pinned sources], so the timing run persists no model object; a runner test
checks that outputs, logs, artifacts and comparison outputs contain no early-stopping score.

### 19.2 Workload units

| Unit | Meaning |
|---|---|
| fold-job | one subprocess that processes one configuration on one outer fold: preprocessing fit and transform, the model's fit path, OOF prediction, timing record |
| estimator fit call | one call of the final estimator's `fit`; fits of the normaliser, encoder, imputer, scaler, binning and WOE mapping are preprocessing fits |
| trial | one parameter set evaluated on the five outer folds, five fold-jobs; eligible as T only when all five complete |
| U job, pilot job, U re-run job | a fold-job of U; of the pilot corner, outside any study; of U repeated on fold 0 |
| study | one Optuna optimisation for one model on configuration D |
| U scoring job | a U fold-job of the U scoring run, after S1 and the Owner's explicit approval; it persists predictions for scoring |
| refit job | STEP 3.8: one fit of a carried configuration on full Development with the median rounds; one estimator fit call; not a fold-job; the re-run of a refit is also a refit job |

### 19.3 Fit path and estimator fit calls per fold-job

| Model | Path | Estimator fit calls |
|---|---|---|
| LR | normaliser, one-hot encoder, imputer with indicators and scaler fitted on F → LR fit on F → predict V | 1 |
| LR + WOE | normaliser and WOE mapping (bins, WOE, IV, top-K) fitted on F → LR fit on F → predict V | 1 |
| RF | normaliser and dense one-hot fitted on F, numeric NaN kept → RF fit on F → predict V | 1 |
| XGBoost, LightGBM | normaliser and dense one-hot fitted on F, numeric NaN kept → inner split of F → (OS/US: resample the inner-fit part) → inner fit with early stopping on the inner validation → rounds → (OS/US: resample the whole of F) → refit on the whole of F with those rounds (F1) → predict V with the refit model | 2 |

The booster preprocessing has no label-dependent fitted step, so fitting it once on all of F carries no label
information into the stopping signal [DERIVED]; the inner validation never contains rows of V.

### 19.4 Timing-run workload: 55 fold-jobs

| Item | Models | Folds | Configuration | Fold-jobs | Expected estimator fit calls |
|---|---|---|---|---|---|
| U jobs | 5 | 0–4 | D, U, unweighted | 25 | 35 |
| Pilot jobs | 5 | 0–4 | D, pilot corner | 25 | 35 |
| U re-run jobs | 5 | 0 | D, U | 5 | 7 |
| Total | | | | 55 | 77 |

The 77 calls are expected, not measured: a booster fold-job that reaches N_max without a confirmed stop makes no refit,
and a failing fold-job may stop earlier; each timing record reports the actual count. The U scoring run is separate: 25
fold-jobs, 35 estimator fit calls expected. The PHASE 3 workload ceilings are those of the PHASE 3 plan §8.

### 19.5 Stages and gate G-a

Stage 1: the 15 fold-jobs on fold 0 (per model: U job, U re-run job, pilot job). Gate G-a: after stage 1 the run stops,
whatever the results, and the gate report goes to the Owner. Stage 2: the 40 remaining U and pilot jobs on folds 1 to 4,
only on the Owner's explicit permission. A BLOCKED fold-job stops the run earlier. The implementer drops no fold-job,
adds none, never runs past the gate and sets no total budget.

Stage 2 is required [OWNER-DECIDED] (OD-P3-98; step draft §4.1: "the budget proposal therefore waits for stage 2"): the
budget proposal of §19.12, the S1 amendment and the U scoring approval of §19.10 are made only after all 40 stage-2
fold-jobs have completed, each with its status and timing record. If stage 2 is not permitted, stops or is incomplete,
S1 stays open, no U scoring approval is granted and the U scoring run does not start; the Owner decides.

Gate report: per model and stage-1 fold-job, the timed stages, peak memory, rounds run and N_max flags, the U versus U
re-run comparison (§17.6), status codes, every fold-job of the LR branch in which one of the three clipped predictors of
§6.4 is not classified as continuous (OD-P3-131), and the stage-2 projection Σ_m 4 × (t_U,0,m + t_P,0,m) with its
assumption stated. No AUC appears in the pilot reports or enters any budget. A gate report that is committed gives peak
memory, times and rounds only in the forms of §22 (UD-70; OD-P3-131). The report after stage 2 and the report of the U
scoring run list in the same way every fold-job of the LR branch in which a clipped predictor of §6.4 is not classified
as continuous (OD-P3-131).

### 19.6 Measurement

`time.perf_counter` points per fold-job: start-up (from the parent's spawn to the child's ready signal, imports and data
load included); preprocessing fit; preprocessing transform; inner split, inner fit and refit (boosters); main fit (LR,
LR + WOE, RF); predict; output write; fold-job total (spawn to exit). Peak resident memory of the child, reported at exit
and cross-checked from the parent's child-resource usage. One fold-job at a time; 8 threads fixed through the estimator
arguments and the BLAS/OpenMP variables, the random forest's prediction excepted (one thread, §10.3); a 2-hour timeout
per fold-job subprocess, enforced by terminating it. Outputs per fold-job: timing record, status code, estimator fit
calls, rounds run (boosters), N_max flag, peak memory, prediction hash.

### 19.7 Storage rule

The timing run writes no prediction file and no temporary prediction file for any job within the paths the runner
creates or controls, persists no model object, and performs no scoring, ranking or model-comparison output; the S8
repeat-equality diagnostic of U against the U re-run is the only comparison it records. The prediction hash is part of
its registered output, grants no scoring right and is never used to infer a metric. Pilot-job predictions are never
persisted, scored, ranked or used to choose a model. How a child passes its predictions to the parent without a file is
fixed in the STEP 3.2 contract before any timing run; storage the operating system manages outside the runner's paths
(swap, named shared memory) is outside what the runner's check can show.

### 19.8 Timing run against tuning budget

The timing run is a measurement; its duration is not charged to any tuning window. Its limits are the 2-hour fold-job
timeout and gate G-a; the first stop or BLOCKED condition halts it. The tuning budget (S1 values) applies only to the
Optuna studies of STEP 3.4.

### 19.9 Prediction hash

[OWNER-DECIDED: principle and safeguards, OD-P3-86, OD-P3-96] [PROTOCOL: exact definition, UD-66]. Used for every prediction vector compared by
hash in PHASE 3: timing-run fold-jobs, U scoring jobs, registered re-runs and the STEP 3.8 evidence. The same definition
in every run; a change is a protocol amendment.

| Step | Definition |
|---|---|
| 1. Values | the predicted probability of class 1 for each row of the predicted set (V for a fold-job; full Development for a refit), as returned by the fitted pipeline's `predict_proba(...)[:, 1]` |
| 2. Keys | the row position of each row in the `splits.json` Development order, as int64 |
| 3. Checks | a NaN or infinite value, or a repeated key → the fold-job is BLOCKED and nothing is hashed |
| 4. Dtype | values cast to IEEE 754 float64 when the returned dtype differs (a float32 value converts exactly) [DERIVED]; the cast recorded |
| 5. Signed zero | every `-0.0` replaced by `0.0` |
| 6. Order | rows sorted ascending by key |
| 7. Serialisation | the keys as 8-byte little-endian integers in that order, followed by the values as 8-byte little-endian IEEE 754 doubles in the same order; no header, separator or padding |
| 8. Hash | SHA-256 of that byte string, recorded as 64 lowercase hexadecimal characters; recorded beside it: the row count and the key hash, the SHA-256 of the key bytes alone |
| 9. Comparison | two vectors are compared only when their row counts and their key hashes are equal; otherwise the comparison is BLOCKED as a row-identity mismatch and is never read as a prediction difference; with equal keys, equal hashes → EQUAL, different hashes → a prediction difference, handled by §17.5 or §19.10 item 5 |

### 19.10 U scoring run and the approval record

[OWNER-DECIDED] (OD-P3-41, OD-P3-46, OD-P3-85, OD-P3-90) for the rules; [PROTOCOL; UD-66] for the tokens and the
check routine; [OWNER-DECIDED] (OD-P3-98) for the stage-2 requirement and the fail-closed comparison; [OWNER-DECIDED]
(OD-P3-100, OD-P3-102) for the scope of a `RUN: <run_id>` approval; [PROTOCOL; UD-72] for the reason codes, the
definition of an earlier run, the stage-2 evidence, the per-job outcomes and the cross-version rule.

1. The U scoring run (25 fold-jobs) starts only after stage 2 of the timing run is complete (§19.5), S1 is complete and
   the Owner has approved it explicitly. It creates
   and persists the U-job predictions (§21.2); only the scorer computes metrics on them, the registered ones (§13).
2. Approval record: an `OD-P3-n` row of the decision record, `execution-plan-phase-3.md` §16, whose decision cell
   contains exactly one token, either
   `[U-SCORING APPROVAL: OWNER-APPROVED; RUN: NEXT; PROTOCOL-SHA256: <h>]`, which approves the next U scoring run under
   the protocol version whose file has SHA-256 `<h>`; such a row is committed before that run; or
   `[U-SCORING APPROVAL: OWNER-APPROVED; RUN: <run_id>; PROTOCOL-SHA256: <h>]`, which approves scoring the kept
   predictions of that run after a BLOCKED comparison, within the scope of item 5; such a row is committed after the
   BLOCKED comparison of the run it names (item 4 step 9); `<h>` is 64 lowercase hexadecimal
   characters. A revocation is a later committed row that contains `[U-SCORING APPROVAL REVOKED: <code of the approval
   row>]`. A token is recognised only when it matches this form exactly, inside the decision cell of a §16 row whose ID
   cell is the code; any other text, the word APPROVED included, is ignored. A row without such a token is not an
   approval.
3. S1 record: the committed `OD-P3-n` row that fills S1 contains the token `[SLOT FILLED: S1]`, and the protocol version
   it creates is registered in §17 of the same file.
4. Approval check: one routine, run by the U scoring launcher before its first fold-job and by the scorer before any
   metric. It fails closed: any failed or undecidable step → BLOCKED, and nothing is fitted or scored.
   1. The code of the approval row is passed as an argument.
   2. Committed state: `git diff --quiet HEAD -- plans/260925-roadmap-phase-0-10/execution-plan-phase-3.md` and
      `git diff --quiet HEAD -- plans/260925-roadmap-phase-0-10/protocol-phase-3.md` exit 0, and both files are read with
      `git show HEAD:<that path>`, in the cleaned environment of plan §11 item 3 and on those exact paths only.
   3. Missing: the code is not the ID of a §16 row, or that row has no approval token.
   4. Ambiguous: the code is the ID of more than one row; the row has more than one approval token or a malformed one;
      for `RUN: NEXT`, §16 holds another `RUN: NEXT` approval that no run has consumed.
   5. Revoked: a row of §16 contains a revocation token for that code.
   6. Stale: the token's `PROTOCOL-SHA256` differs from the SHA-256 of the protocol file at `HEAD`, or that file is not
      the latest version registered in §17.
   7. S1 open: no row with `[SLOT FILLED: S1]` creates a version registered in §17.
   8. Timing evidence missing: the timing-run record lacks, for any of the 40 stage-2 fold-jobs, a status recording its
      completion or its timing record (§19.5), or lacks the prediction hash, the row count or the key hash of any of the
      25 U jobs (five models, folds 0 to 4).
   9. Consumed or mismatched run: for `RUN: NEXT`, the manifest of an earlier U scoring run, that is a run with a
      different `run_id`, records the same approval code; the run under check is never an earlier run, even when its own
      manifest already records the code. For `RUN: <run_id>`, any of these: the caller is the U scoring launcher (such
      an approval authorizes scoring only, never a launch); the named run does not exist or is not the run under check;
      its manifest does not record `hash_comparison: BLOCKED`; the manifest lacks an outcome for any of the 25 U jobs; a
      recorded reason is not overridable (item 5); or the check cannot establish that the approval row was committed
      after the BLOCKED comparison was recorded, by the means the STEP 3.3 contract fixes with the routine's tests.
   10. When every step passes: the approval code, the commit id and the SHA-256 of the plan and protocol files at that
       commit are written to the run manifest or the scorer output.
5. Hash comparison: per U job, the U scoring-run hash (§19.9) is compared with the timing-run hash of the same model and
   fold for exact equality only (the timing run kept no predictions), after the row counts and key hashes (§19.9 step
   9). The run manifest records an outcome for each of the 25 U jobs: `EQUAL`, or every reason that applies to that job,
   a job carrying several reasons when several apply. The reason codes are these five and no others:
   `missing-timing-hash`, `missing-scoring-hash` (a U scoring job BLOCKED under §9.4 included), `row-identity-mismatch`
   and `hash-differs`, from this item, and `cross-version-change`, from item 6, which is recorded beside any other
   reason, never instead of one. `hash-differs` and `cross-version-change` are the overridable reasons; the other three
   are never overridden. The manifest records `hash_comparison: EQUAL` only when all 25 pairs exist and are equal and
   item 6 records no `cross-version-change`; otherwise `hash_comparison: BLOCKED`, with the outcome of each job and both
   hashes where they exist. A subset of the jobs is never compared on its own and never yields EQUAL. A difference is
   not concluded to be an error: it is BLOCKED before the scorer starts, the predictions stay persisted and unscored,
   both hashes are reported, nothing is re-run, no model changes and the Owner decides. The scorer scores a run only
   when its manifest records `EQUAL` under a `RUN: NEXT` approval, or under a `RUN: <run_id>` approval that names that
   run, made after the BLOCKED comparison, when the manifest holds an outcome for each of the 25 jobs and every reason
   recorded is overridable (OD-P3-100, OD-P3-102). A run with a non-overridable reason for any job, alone or beside
   `cross-version-change`, is never scored, and any later scoring is a new run with a new `run_id` under a new approval.
   A BLOCKED comparison ends the authority of the `RUN: NEXT` approval for that run (OD-P3-85).
6. Cross-version comparison (§1 item 5): the U scoring run runs under the version that fills S1, while the timing-run
   hashes come from an earlier version. The `OD-P3-n` row of the S1 amendment states this comparison and lists the
   sections each version since the timing run changed; the comparison is valid only when none of those changes affects
   what enters a U job: the data and folds, the preprocessing of §6, the WOE branch of §7, the U settings of §5.2, the
   early-stopping rules of §9 (inner split, N_max, patience, stop confirmation), the seeds, the fit path of §19.3, the
   prediction and the hash definition of §19.9. Otherwise `cross-version-change` is recorded for every job, beside any
   reason of item 5, the manifest records `hash_comparison: BLOCKED`, and the Owner decides.
7. After scoring, the scorer runs the DEC-060 check of §18 on U.

### 19.11 Window rule

The 60-minute tuning window of STEP 3.4 stops new trials only (§11); only a trial with five complete fold-jobs is
eligible as T.

### 19.12 Preliminary limits and budget formula

Preliminary limits: at most 20 trials and a 60-minute window per model, at most 8 threads, sequential fits, a 2-hour
timeout per fold-job subprocess; never raised by the implementer; DEC-042's ceiling of 50 is not used in the formula and
stays the upper bound. For model m with window W_m: T_m(n) = o_s,m + n × (5 × t_f,m + o_t,m), where t_f,m is the
fold-job wall time (start-up, preprocessing, inner fit and refit for boosters, main fit for the others, prediction),
o_t,m the per-trial overhead and o_s,m the per-study setup. Proposed trial count
n_m = min(20, ⌊(W_m − o_s,m) / (5 × t̂_f,m + o_t,m)⌋), with t̂_f,m the pilot-job maximum; the count with the U-job median
is shown beside it. A shortfall below 20 is reported; n_m = 0 → BLOCKED; the Owner decides. Fold-jobs outside the
studies are estimated as count × t_f,m × size factor (OS ≈ 1.15, US ≈ 0.40). No AUC enters the formula. The budget is
proposed only after stage 2 is complete (§19.5), from the measurements of all 55 fold-jobs, t̂_f,m being the pilot-job
maximum over the five folds, and locked only after the Owner's review. The proposal and the S1 amendment give times and
memory only in the forms of §22; the absolute values reach only the Owner (UD-70; OD-P3-131). The registered values of
slot S1, n_m and W_m, are limits, not measurements, and are written as values; the forms of §22 apply to measurements
only (OD-P3-131).

Slot S1 [OWNER-DECIDED] (OD-P3-139): the values below, from the budget proposal of the STEP 3.3 timing run, made
under version 7 from all 55 fold-jobs, with o_t,m (the median start-up time of the U jobs of model m) and o_s,m (that
value once) taken as the proposal states them; no AUC or other metric entered them. Rule: a model whose proposed
trial count, from the pilot-job maximum, is above zero takes that count; a model whose proposed count is zero takes
the count with the U-job median. W_m is 3 600 seconds for every model.

| Model | n_m | W_m (seconds) | Basis |
|---|---|---|---|
| LR + WOE (`lr_woe`) | 20 | 3 600 | the proposed count, at the limit of 20 trials |
| LR (`lr`) | 16 | 3 600 | the proposed count, a shortfall below 20 |
| RF (`rf`) | 6 | 3 600 | the proposed count is 0 (BLOCKED); the count with the U-job median |
| XGBoost (`xgboost`) | 7 | 3 600 | the proposed count, a shortfall below 20 |
| LightGBM (`lightgbm`) | 6 | 3 600 | the proposed count, a shortfall below 20 |

With `n_startup_trials=10` (§11), every trial of the RF, XGBoost and LightGBM studies is a random start-up draw. One
RF trial near its pilot corner can take longer than W_m, so the RF study may end by its window with fewer complete
trials than n_m and be labelled "budget-limited" (§11); if the window ends the RF study, the number of RF trials
started, and with it T, depends on the elapsed time, and a repeat of the study may start a different number. A trial
of XGBoost or LightGBM can also take longer than the pilot-job maximum, so the window can still end those studies.
These are recorded in advance as limitations of the STEP 3.4 studies and of the thesis; §11 is not changed.

### 19.13 Stop and BLOCKED in the timing run

A fold-job error; N_max reached without a confirmed stop or an inconsistent stop record; the 2-hour timeout reached; a
memory error; a re-run difference beyond S8; any outer-fold metric or stored score before S1 is filled (an integrity
FAIL); stage 2 started without the Owner's permission; a non-empty storage check, that is any file listed in
`storage_violations` of the run manifest (§19.7) [OWNER-DECIDED] (OD-P3-131); a predictor of the LR branch in UD-63
case 2 or case 3 (§6.2; OD-P3-128, OD-P3-131). After a stop: record, BLOCKED, Owner decision; no reduction of
rounds and no change of model, dtype, encoder or configuration by the implementer.

### 19.14 Order

(1) protocol version 1 committed before any STEP 3.3 fold-job; (2) the timing run: stage 1, gate G-a, stage 2 on the
Owner's permission, required before step 3 (§19.5); (3) budget proposal from time and resources only, after stage 2;
(4) Owner decision; (5) amendment with reason, version and SHA-256, its row carrying `[SLOT FILLED: S1]` and the
cross-version statement of §19.10 item 6; (6) Owner approval and commit, then the T5 check of that version and its
version-register row (§17); (7) the Owner's explicit
approval of the U scoring run, a committed row with the token of §19.10 item 2; (8) the U scoring launcher runs the
approval check of §19.10 item 4, then the U scoring run persists the U-job predictions; (9) the hash comparison with the
timing run, a difference BLOCKED before scoring; (10) the scorer runs the same approval check, scores only as §19.10
item 5 allows and computes the registered metrics, then the DEC-060 check.

## 20. STEP 3.7 analyses

- Registered: rankings by this protocol, per-fold AUCs, Δₖ, Δ̄, SD_B, SD_A and the readings of §14, fold stability. No
  "highest AUC wins"; no final model; nothing called a confirmatory interval or test. The means, ranks, per-fold SDs and Spearman coefficients of this section are statistics computed from the registered metrics of §13 and the records and artifacts of §21.3 and §21.5, not metrics of §13; §13 is not changed by them.
- **Rankings and fold stability of STEP 3.7.** Rankings: within each configuration that the STEP 3.7 comparison command reads, U, T, CW, OS, US, X, A, B and C (D is T and is not ranked twice), over the models of that configuration that have a scores file whose `dec060_status` is usable under §18.3, `not-flagged` or `cleared`; a model whose result has any other status, `held` and `finding` included, or is BLOCKED, is listed with that status and not ranked. U is among the results that §18.2 covers: its status is read from its scores file in the form that the Owner gives at Pha 1 of the STEP 3.7 and 3.8 contract; if that form records no status, the U side is BLOCKED: CMP-01 to CMP-05 are BLOCKED, U is not ranked, and this is reported to the Owner; no status is assumed. The order is by the mean of the five per-fold ROC-AUC values, unrounded (§13); equal values share the better rank (competition ranking: 1, 2, 2, 4). Fold stability, for the ranked models only, per model and configuration: its five per-fold ROC-AUC values, their sample SD computed as SD_A is (§14), and its rank on each fold among the ranked models of that configuration, with the same tie rule; a model that is not ranked is listed with its status only. Beside the order of T, the readings of CMP-35 to CMP-38 (§14), each in the words of §14 for its purpose; no reading is stated or inferred for a pair of models without a registered comparison. No ranking or stability statement selects, carries or rejects a model. The STEP 3.7 comparison command writes, in the one results file of its new directory: CMP-01 to CMP-05 and CMP-35 to CMP-38 with their statistics, statuses and readings; for every configuration and model it reads, the five per-fold ROC-AUC values as read from its scores file; the rankings and fold stability of this bullet; and the protocol version and its SHA-256 in force at its run (§1 item 5).
- **UD-58 feature-importance rank stability of T and X** (decided by Q-1 (a) of the Owner's decision of 2026-11-13, 17:11 +07, recorded in OD-P3-169; registered by OD-P3-170): a descriptive analysis, run in STEP 3.7 by a command launched by the Owner, of the stability across the five outer folds of the importance ranks of each model of T and of X, within one model family only, raw magnitudes never compared across families; from the existing artifacts only, with no fit, refit, re-run or reconstruction. A1 and A2 are still written by the T and X fold-jobs from the objects they already fit, with no added fit (plan §11 item 7, OD-P3-75); no model is fitted or re-run only to create an artifact, and the artifacts are never used to select, rank or carry a model. Inputs, for each model of the T run and of the X run, over the five folds: A1 (§21.5), A2 for LR + WOE only (§21.5), and the fitted models and coefficients of the per-fold records (§21.3), each file checked against the SHA-256 that its run manifest lists; the run manifests of T and X, and the scores files of T and X for their `dec060_status`, checked against pin file 1 of the STEP 3.7 commands. A model whose T or X result is not usable under §18.3 is not analysed: only that status is recorded. Importance: the importance of each transformed column is aggregated to its source predictor through A1 by summing over the columns of that predictor: LR, the absolute value of the coefficient; RF, the impurity-based importance (MDI); XGBoost, `total_gain`; LightGBM, `gain`, as OD-P3-65 names them and as the importance APIs were checked in STEP 3.2 (§21.5); LR + WOE, the IV of each predictor in `woe-selection.parquet` of A2. A column with no recorded importance counts 0. No importance is computed from validation rows: A1 is derived from the fitted preprocessing of the fold only (§21.5 constraint (4)), each importance is read from the fitted model or coefficients of the fold, and the counts behind the IV of A2 are fold-train counts (§21.5). For LR + WOE the importance is the IV of A2 only; no coefficient rank is computed in its place, and WOE tables or counts missing make its analysis NOT AVAILABLE (§21.5). Predictor set and ties: per model and run, the union over the five folds of the source predictors in A1 (for LR + WOE, of the predictors in `woe-selection.parquet`); a predictor absent from a fold counts 0 in that fold. Equal importances take the average of their ranks; Spearman's coefficient is the Pearson correlation of those average ranks. A pair of folds in which one fold has all its ranks equal: the coefficient is UNDEFINED and is reported with that reason. Reported form: the ten pairwise coefficients per model and run, and nothing computed from them: no median, minimum or mean; with the protocol version and its SHA-256 in force at the run (§1 item 5). The sign consistency, top-k frequency, Jaccard overlap and top-k concentration of OD-P3-65 are not computed and are stated as limitations; so is, for LR, that §6.2 does not standardise its binary 0/1 columns, so that their coefficients are not on the scale of the standardised continuous predictors; no rescaling is added. Status: a SHA-256 that differs from its run manifest or a failed constraint is BLOCKED for that model's analysis only; a required file missing or fewer than five valid folds makes that model's analysis NOT AVAILABLE, with the reason (§21.5). No importance value, bin count or WOE count is published; the result is reported descriptively, NOT AVAILABLE or BLOCKED, and is never used to select, rank or carry a model.
- The comparison command and the UD-58 analysis command of STEP 3.7 run without an approval token: they fit, refit and re-run nothing and write only a new output directory, BLOCKED when it exists. These controls replace the token: (1) each command has one completed run; a run that ends BLOCKED and writes no results file is not that run; a further completed run needs an `OD378-n` row of the Owner with its reason, and every output is kept and reported; every run, completed or BLOCKED, is recorded in an `OD378-n` row; (2) every input of both commands is checked by SHA-256 against pin file 1, which the Owner makes at Pha 1 of the STEP 3.7 and 3.8 contract and keeps outside the repository: directly for the scores files and the run manifests, and through the pinned run manifests for A1, A2 and the per-fold records; a missing or differing SHA-256 ends the command BLOCKED; (3) after the completed run of both commands, the Owner makes pin file 2 from the SHA-256 that each command prints in the Owner's Terminal, never pasted into a chat: the STEP 3.7 comparison results and the UD-58 outputs, every completed output of each command; when a command has more than one completed run, the `OD378-n` row of the further run, or the Owner's list at G-37, names the output that the fill script and the report tool use; (4) each pin file has its name and SHA-256 in an `OD378-n` row, and no SHA-256 of a comparison results file or of a UD-58 output enters a committed row, the evidence or a report; (5) the command set of both commands is checked at gate G-R of that contract before either of them runs. Each output records the protocol version and its SHA-256 in force at its run.
- Not in PHASE 3: the train–validation AUC-gap analysis of U and T (UD-59, BLOCKED, OD-P3-72); learning curves
  (OD-P3-66); repeated CV (OD-P3-67); SHAP (PHASE 5, DEC-032); any extra fit for an analysis.

## 21. Artifacts and manifest

[OWNER-DECIDED] (OD-P3-12, plan §4) unless marked otherwise.

### 21.1 Locations

Run artifacts under `artifacts/phase3/<step>/<run_id>/`, untracked; the manifest (§22) and SHA-256 values in the STEP
evidence (OD-P3-12). For the outputs of the STEP 3.7 comparison command and of the UD-58 analysis command (§20), which lie in their comparison and UD-58 directories, the SHA-256 values stay in pin file 2 of the shared contract of STEP 3.7 and STEP 3.8, outside the repository, and enter no STEP evidence; the STEP evidence holds only the name and SHA-256 of that pin file, recorded in a row of that contract, as the shared contract of STEP 3.5 and STEP 3.6 kept the SHA-256 values of its comparison results out of its evidence. Per fold-job artifacts under `artifacts/phase3/<step>/<run_id>/fold-<k>/<model>/`: approved at AG-3
for the UD-58 artifacts (OD-P3-75); its use for the other per-fold artifacts, and `<step>` written as `step-3-3` to
`step-3-8`, are [PROTOCOL; UD-66].

### 21.2 OOF predictions

Parquet, one row per Development row of the run: fold, row position in the `splits.json` Development order, label,
`output_kind`, the raw margin when the model has one (none invented for RF), probability. Not written by the timing run or
the pilot.

Out-of-fold file of a trial [OWNER-DECIDED] (OD-P3-146; review N-05): each complete Optuna trial of STEP 3.4
writes, once, after its fifth fold-job returns, one file of the form above holding the predictions of its five
fold-jobs, `artifacts/phase3/step-3-4/<run_id>/<model>/trial-<number>/oof-predictions.parquet`; its SHA-256 enters
the trial log (§21.4). An incomplete trial writes none. The files stay in the untracked run directory, are never
read by an implementer session, and are used only for the comparison of §17.6 row 2 and for a check of the trial
log that a STEP contract names; they never select, rank or carry a model other than by the rule of §11.

### 21.3 Per-fold records

Fitted preprocessing and model, coefficients, bin edges and WOE tables, weights or sampling records, best iterations and
stop records (§9.3), estimator fit calls. For the boosters only the F1 refit model is persisted; the inner-fit object,
which keeps the inner-split scores, is never persisted, written or logged (OD-P3-27, §9.2) [PROTOCOL; UD-72]. Not
written by the timing run, which persists no model object.

### 21.4 Run manifest and logs

The run manifest lists the SHA-256 of every artifact tied to the code commit, the configuration hash, seed values (42
for every seeded component; 43 only in S8 check 5), library versions, the pinned Development inputs, the protocol
version and its SHA-256, the library default values that U uses (§5.2), and, for a U scoring run, the approval code and `hash_comparison` (§19.10), and, for a STEP 3.4 run, the code of the approval token it ran under (§11.1; version 9) and, for a tuned main run, the `run_id` of its study run, `t_comparison` and, written last by the launcher, the run-end record `run_end`, which shows that no stop occurred and that every fold-job and every comparison of the run is done (§11.2; version 9) and, for a configuration run of STEP 3.5 or STEP 3.6, the code of its configuration-run token, its configuration, the `run_id` of the study run whose T records it reads, for OS and US the outcome `rerun_comparison`, and, written last by the launcher, the run-end record `run_end` (§11.3; version 10) and, for a refit run of STEP 3.8, the code of its refit token, its model, configuration and source run, the `run_id` of the study run whose T record gives its parameters, the rounds with the mean, minimum, maximum and SD of the five fold n_best, the evidence of §17.6 for STEP 3.8, `rerun_comparison` and, written last by the launcher, the run-end record `run_end` (§11.4; version 11). The scorer of a tuned main run, or of a configuration run (§11.3), writes, once, one scores file beside each out-of-fold file it scores, holding the approval code, the commit id, the SHA-256 of the plan and protocol files at that commit, the metrics of §11.2 or of §11.3 and the `dec060_status` of the result (§18.3); the run manifest, complete before that file exists, does not list it, and its SHA-256 enters the STEP evidence (§21.1). A command of that scorer that ends BLOCKED writes the marker `scorer-blocked` in the run directory (§11.1 item 5). The trial log holds, per trial: model, trial
number, parameters, status (§11), per-fold ROC-AUC and the objective for a complete trial, `dec060_status` (§18.3), the SHA-256 of the out-of-fold file of a complete trial (§21.2; version 9), fold-job
statuses and times (plan §5, STEP 3.4: every trial logged with its status). It lies in the study's run directory
(OD-P3-12); its file, `artifacts/phase3/step-3-4/<run_id>/<model>/trial-log.jsonl`, one JSON object per trial in the
order the trials start, each line in the canonical JSON of §21.6, is [PROTOCOL; UD-66]. The timing record holds the
items of §19.6. No early-stopping score enters any of them.

### 21.5 UD-58 artifacts A1 and A2 (T and X runs only)

[OWNER-DECIDED] (OD-P3-75, approved at AG-3 within the scope of the specification). Written by every fold-job of the
already-planned T run (STEP 3.4) and X run (STEP 3.6), all five models and five folds, from the objects those fold-jobs
already fit; not written by the timing run, the pilot, the U scoring run, CW, OS, US, the A, B and C runs or the refit runs of STEP 3.8. Each file is
listed with its SHA-256 in the run manifest.

A1 `column-map.parquet` (five models), one row per column of the transformed matrix the final estimator of the fold-job
was fitted on (for boosters, the F1 refit):

| Column | Type | Content |
|---|---|---|
| `position` | int | 0-based index of the column in the transformed matrix |
| `transformed_column` | str | the column name the fitted preprocessing reports for that position |
| `source_predictor` | str | the predictor of the frozen contract the column derives from |
| `kind` | str | one of `numeric`, `missing_indicator`, `one_hot`, `woe` |
| `category` | str or null | the category token for `one_hot` (including the registered rare and unknown tokens), null otherwise |

Constraints, each checked by a STEP 3.2 test on synthetic data: (1) `position` runs 0 … p − 1 without gap, p the width of
the transformed matrix; (2) every row has exactly one `source_predictor`, an eligible predictor of the run's
configuration; (3) no `source_predictor` is `EXT_SOURCE_1`, `EXT_SOURCE_2` or `EXT_SOURCE_3` in the X run; (4) the map is
derived from the fitted preprocessing of that fold only. How the column names are read from the fitted preprocessing was
checked in STEP 3.2 with the importance APIs (P5-R2: run 1 rows L, M and N, run 2 row B and run 3 row D, each as
registered; UD-58; OD-P3-131).

A2 (LR + WOE only): `woe-table.parquet`, one row per bin of every predictor that entered the WOE fit of the fold, with
`source_predictor` (str), `bin_id` (int, 0-based within the predictor), `bin_kind` (`interval`, `category` or
`missing`), `lower` and `upper` (float or null, interval edges), `category` (str or null), `good_count` (int, fold-train
rows with `TARGET` 0 in the bin), `bad_count` (int, fold-train rows with `TARGET` 1 in the bin), `woe` (float, §7); and
`woe-selection.parquet`, one row per predictor, with `source_predictor`, `iv` (float, §7), `iv_rank` (int, 1 = highest IV
in the fold), `selected` (bool, in the top K of the fold), `bins_requested` (int, B; null for a string predictor) and `bins_actual` (int: for a numeric predictor its interval bins without the missing bin, for a string predictor its vocabulary counted with the missing token; version 9, OD32-38). Constraints,
each checked by a STEP 3.2 test on synthetic data: (1) per predictor, the `good_count` and `bad_count` sums equal the
fold-train class counts; (2) recomputing WOE and IV from the counts with α = 1 reproduces `woe` and `iv` within 1e-12;
(3) the number of `selected` rows equals K, or the number of eligible predictors when K = all or when K exceeds that number (version 9, O-6 of OD32-31); (4) `bins_actual` ≤
`bins_requested` for every continuous predictor; (5) the `woe` columns of A1 for LR + WOE are exactly the predictors
marked `selected` in A2, one column each.

Confidentiality: `good_count`, `bad_count` and any fold-train class count are absolute Development counts; they stay in
the untracked run artifacts and are never published, quoted or copied into STEP evidence, reports, logs, console output or
comparison outputs; the run manifest lists only their SHA-256.

Missing or invalid artifacts: a required file missing for a model and fold, or fewer than five valid folds → that model's
analysis NOT AVAILABLE, with the reason; a SHA-256 that differs from the run manifest, or a failed constraint → BLOCKED
for that model's analysis only; WOE tables or counts missing for LR + WOE → its IV and top-K frequency parts NOT
AVAILABLE. Never a refit, a re-run, a reconstruction from another run or configuration, or an imputed value. None of
these results blocks STEP 3.7 while the model results remain valid; each is reported to the Owner.

### 21.6 `best_params.json` (STEP 3.4)

A required output of STEP 3.4 [OWNER-DECIDED] (OD-P3-83), created only by the STEP 3.4 run from the study records of
that run; it never replaces the trial log, the T record or the run manifest, and it carries no unnecessary sensitive
Development figure. It records a status for a T held pending a DEC-060 investigation [OWNER-DECIDED: principle,
OD-P3-86]. The location, the schema below and the canonical form are [PROTOCOL; UD-66]: one file per tuning run at
`artifacts/phase3/step-3-4/<run_id>/best_params.json`, listed with its SHA-256 in the run manifest; the STEP 3.4
contract decides whether a copy enters the STEP evidence.

| Field | Content |
|---|---|
| `schema_version` | `"1"` |
| `protocol_version`, `protocol_sha256` | the protocol version in force and its SHA-256 |
| `step`, `run_id`, `code_commit` | `"3.4"`, the run identifier, the code commit of the run |
| `configuration` | `"D"` |
| `models` | five entries, one per model |
| `models[].model` | one of `lr_woe`, `lr`, `rf`, `xgboost`, `lightgbm` |
| `models[].study_name`, `models[].trial_number` | the study and the Optuna number of the trial selected as T |
| `models[].trial_log_sha256` | SHA-256 of the trial log file of that study |
| `models[].params` | the tuned parameters of T under the Optuna names of §10.6, as sampled |
| `models[].config_hash` | SHA-256 of the canonical JSON of the full preprocessing and estimator configuration of T, fixed settings included |
| `models[].seed` | 42 |
| `models[].study_status` | `complete`, `budget-limited` or `BLOCKED` (§11); for `BLOCKED`, `params` is null |
| `models[].t_status` | `FINAL`, or `HELD-DEC060` when the trial selected as T is flagged under DEC-060 (§18.3); a `HELD-DEC060` entry is not used by STEP 3.5 or STEP 3.6 |
| `models[].dec060_status` | the `dec060_status` of the trial selected as T (§18.3) |
| `models[].n_trials_started`, `models[].n_trials_complete` | trial counts of the study |

It carries no ROC-AUC or other metric value, no row count and no class count. Canonical JSON: UTF-8, keys sorted,
separators `,` and `:` without spaces, floats in their shortest round-trip form, a final newline; the SHA-256 is computed
over the file bytes. A new schema version is a protocol amendment.

### 21.7 Never written

Early-stopping scores; the inner-fit booster objects; model objects and prediction files of the timing run; pilot predictions; the STEP 3.8 re-run
prediction vectors (§17.6); in-sample metrics.

## 22. Publication rule

[LOCKED] (directive D9) and [OWNER-DECIDED] (plan §3 rule 8, OD-P3-75). Only aggregate figures that cannot reveal the
Holdout size are published: no absolute Development row count, class count or WOE bin count; per-fold AUC values,
differences, SDs, ranks, rank correlations, overlaps, frequencies and shares may be published. The DEC-060 key field
holding a Development figure is never published (C5). No early-stopping score is published. Peak memory, the times of
fold-jobs and stages, and rounds [OWNER-DECIDED] (UD-70; OD-P3-131): a committed report and the thesis give peak memory
only as a band of the machine's physical memory, times only as bands or as ratios between models and between stages,
and rounds as integers; the absolute values stay only in the untracked output files of the run and reach only the
Owner, for slot S1; the band edges are fixed in the STEP 3.3 contract before the timing run. The run manifest and the
timing records enter committed STEP evidence only by their SHA-256 or in the forms of this section, with no absolute
Development count (OD-P3-131).

## 23. Slots S1 to S8

| Slot | Question | Status | Evidence allowed | Deadline | BLOCKED while open |
|---|---|---|---|---|---|
| S1 | budget values within the preliminary limits | decided: option B; the values n_m and W_m of §19.12 (OD-P3-139) | the registered timing run: time and resources only | before STEP 3.3 scoring and the STEP 3.4 contract | — |
| S2 | handling of the value 365243 | decided: replaced by missing, with an indicator (§6.4; OD-P3-116) | STEP 3.1 A.6 | before the STEP 3.2 contract | — |
| S3 | `c_min` | decided: `c_min` = 50 (OD-P3-118) | STEP 3.1 A.7 | before the STEP 3.2 contract | — |
| S4 | CF-H-6.r4 handling | decided for the four named predictors (§6.4; OD-P3-117); CF-H-8.D5 open, a thesis limitation | STEP 3.1 A.4 | before the STEP 3.2 contract | — |
| S5 | booster learning rate | decided: 0.05 for both boosters (OD-P3-23) | — | protocol version 1 | — |
| S6 | R-B tie rule | decided: TB1 (OD-P3-17) | — | protocol version 1 | — |
| S7 | inference scope | decided: PHASE 3 descriptive; the PHASE 4 method registered in the PHASE 4 protocol before the opening (OD-P3-23) | — | protocol version 1 | the opening, if the PHASE 4 protocol lacks the method it uses |
| S8 | final numeric tolerance | decided: 1e-15 for every model (§17.3; OD-P3-24, OD-P3-131) | the STEP 3.2 synthetic study only | approved before the STEP 3.3 contract is locked | — |

Collecting evidence decides nothing: a slot is filled only by an Owner decision recorded as an `OD-P3-n` row and a
committed protocol amendment. The STEP 3.1 evidence that this table names A.6, A.7 and A.4 is recorded in the STEP
3.1 contract as its items A.9 (S2), A.10 (S3) and A.11 (S4).

## 24. Workload reference

Trials, fold-jobs, refit jobs and estimator fit calls, their conditional design ceilings and the conditions under which
they hold are those of the PHASE 3 plan §8; actual counts are measured, never taken from that table.

## 25. Open items

Every open item of this protocol, with its deadline, the evidence allowed to resolve it and the BLOCKED condition.

| UD | Item | Status | Deadline | Evidence allowed | BLOCKED while open |
|---|---|---|---|---|---|
| UD-13 | S1 values (trial counts n_m, windows W_m) | decided: the values of §19.12, from the STEP 3.3 timing run: OD-P3-139 | — | — | — |
| UD-14 | S2 handling of 365243 | decided: replaced by missing, with an indicator (§6.4): OD-P3-116 | — | — | — |
| UD-15 | S3 `c_min` | decided: `c_min` = 50: OD-P3-118 | — | — | — |
| UD-16 | S4 CF-H-6.r4 handling | decided for the four named predictors (§6.4): OD-P3-117; CF-H-8.D5 open, a thesis limitation | — | — | — |
| UD-17 | registered question (plan §15): the S8 final tolerance; added scope (OD-P3-88; source: revision-19 step draft §4.2): whether the LightGBM seed also drives the row sample used to build histogram bins (S8 check 5) | decided: the tolerance 1e-15 for every model (§17.3); the added question answered, the seed drew that sample (G-P5-3), and from version 7 the fixed `data_random_seed` draws it (§10.5): OD-P3-131 | — | — | — |
| UD-47 | tolerance for the STEP 3.8 refit re-runs | decided: the final tolerance of §17.3 for every refit re-run, Q-4 (a) of 2026-11-13, recorded in OD-P3-169; registered by OD-P3-170 | — | — | — |
| UD-50 | registered question (plan §15): Optuna's handling of failed trials, `catch` and counting toward `n_trials` and `n_startup_trials`; added scope (OD-P3-88; source: §11 of this protocol): the `timeout` semantics and stopping a study by a callback | decided: the mapping stated in §11 from the optuna 5.0.0 source (STEP 3.2 Pha 5): OD-P3-131 | — | — | — |
| UD-62 | U: fixed settings that are not tuned parameters (§5.2) | decided, option (b): OD-P3-92 | — | — | — |
| UD-63 | binary 0/1 predictors of the LR branch (§6.2) | the rule decided, option (b) with the fallback (a): OD-P3-93; the three cases decided (§6.2): OD-P3-119; the STEP 3.2 neutrality result and the stop on cases 2 and 3 (§6.2, §19.13): OD-P3-128, OD-P3-131 | — | — | — |
| UD-64 | unit of the descriptive Brier score and log loss (§13) | decided, option (a), per fold: OD-P3-94 | — | — | — |
| UD-65 | fixed settings of the LR step of LR + WOE (§7, §10.2) | decided, option (a): OD-P3-95 | — | — | — |
| UD-66 | approval of the exact text of each implementation detail of §27.2 | decided at AG-4 (OD-P3-97): items 1, 5 and 8 to 13 approved, items 8 and 9 with their registered definition and fail-closed behaviour; items 3, 4 and 7 approved through OD-P3-95, OD-P3-92 and OD-P3-94; item 6 approved with a verification gate, the library behaviour NOT VERIFIED until STEP 3.2 (UD-50); item 2 conditionally approved, its condition met by OD-P3-119 (§27.2 item 2) | — | — | — |
| UD-69 | handling of a DEC-060-flagged result of U, X, A, B or C in the comparisons CMP-01 to CMP-05 and CMP-15 to CMP-34: held, reported, or BLOCKED (review item N-09) | decided, option (a), widened by PV7-3 (b): every comparison that uses a result held under DEC-060, of T, CW, OS or US as well as of U, X, A, B or C, as the new configuration or as the reference, neither reported nor used until the investigation report and the Owner's decision (§14, §18.3): OD-P3-131 | — | — | — |
| UD-70 | publication class of peak memory, fold-job times and rounds (§22; review item N-10) | decided, option (a): bands, ratios and integers, the band edges fixed in the STEP 3.3 contract before the timing run; the absolute values only in the untracked output files of the run and to the Owner; the run manifest and the timing records in committed evidence only by SHA-256 or in those forms (§19.5, §19.12, §22): OD-P3-131 | — | — | — |
| UD-71 | the read path of the Development part of the feature table, and a runner test that the loaded identifier set equals the pinned Development set, to be fixed in the STEP 3.1 and STEP 3.2 contracts (review item N-11); no fit is authorized by this item | [PROPOSED]; not decided by version 7 (OD-P3-131) | the STEP 3.3 contract, before the first fit (the timing run) | an `OD-P3-n` row, after the items O-1 to O-5 of OD32-31 are settled; the STEP 3.3 contract keeps the check before the first fit | any fit |
| UD-72 | approval of version 4 and of its implementation details (§27.2 items 14 to 24); versions 2 and 3 superseded before approval (OD-P3-100, OD-P3-102) | decided: version 4 approved, OD-P3-104; committed (PHASE 3 plan §17) | — | — | — |
| UD-73 | the exact resampling scheme behind option (d) of §16 item 2 (Nadeau and Bengio, 2003; full text not read; review items N-07 (i), R-04) | [UNVERIFIED] | only if option (d) is ever proposed; option (d) is NOT USED IN PHASE 3 (OD-P3-67, OD-P3-74) | the full text of Nadeau and Bengio (2003), read and recorded | nothing in PHASE 3 |

Other open items referenced in this protocol, each owned by its STEP or PHASE:

| UD | Item | Status | Deadline | BLOCKED while open |
|---|---|---|---|---|
| UD-58 | registration of the deferred UD-58 analysis (§20); the importance APIs and the column names of A1 | decided: registered in §20, descriptive, T and X only, no extra fit, Q-1 (a) of 2026-11-13, recorded in OD-P3-169; registered by OD-P3-170; the APIs and names checked in STEP 3.2 (P5-R2: run 1 rows L, M and N, run 2 row B, run 3 row D, each as registered; §21.5; OD-P3-131) | — | an A1 constraint failure is BLOCKED for that model's analysis only |
| UD-60 | library behaviour behind the completions of OD-P3-71 (§10.6) | checked in STEP 3.2: as registered except LightGBM `min_child_samples`, recorded in §10.6 (G-P5-2; OD-P3-131) | — | — |
| UD-24 | PHASE 4 inference method | [PENDING OWNER] | the PHASE 4 protocol, before the opening | the opening |
| UD-23 | `src/models/` file list | [PROPOSED] | STEP 3.2 contract | STEP 3.2 contract |
| UD-25 | RF reason-code role | [PENDING OWNER] | PHASE 4/5 | — in PHASE 3 |
| UD-28 | PHASE 4 calibrator note (pooled OOF applied to a refit) | [PROPOSED] | PHASE 4 protocol | — in PHASE 3 |
| UD-61 | learning curves, deferred | [PENDING OWNER] | after the STEP 3.3 timing report | none enter the matrix |
| UD-67 | closure conditions of the C5 event (`OD-P3-77`); evidence: the Pha 4 independent review within its permitted sources | decided: the C5 event closed on conditions (OD-P3-105) | — | — |
| UD-68 | closure conditions of P3-D3 (`OD-P3-78`) and whether it is a material finding at Pha 4; evidence: the Pha 4 independent review, and any Owner-authorized seal check, never alone (OD-P3-89) | decided: P3-D3 closed as a MATERIAL deviation with an accepted residual risk, on conditions (OD-P3-106) | — | — |

## 26. Deviation log

No deviation from this protocol occurred up to the approval of version 7 (OD-P3-132): each version is
in force from its commit (PHASE 3 plan §17), no run of the PHASE 3 runner (fit, tuning or scoring)
under it had taken place by then, and the recorded process deviations of STEP 3.1 breached no rule of
this protocol, §22 included, as nothing was published. Nor did the process deviations recorded in
STEP 3.2, before the approval of version 6 (OD-P3-130) and after it up to the closure of STEP 3.2 at its gate AG-4:
as the rows OD32-30, OD32-37, OD32-43 and OD32-49 of the STEP 3.2 contract record them, none read a data file, ran a
test outside an accepted proof or changed a result, a copy or a proof, and, in OD32-43 and OD32-49, an output of
STEP 3.2; the deviations of the reviewer of S32-p are recorded in OD32-34 with no effect on any finding and, as
described there, read no data file and ran no test; all are recorded in the STEP 3.2 records and in the rows of that
contract, not here. Nor did the process deviations recorded after AG-4 up to the approval of version 7 (OD-P3-132), in
the drafts of the preparation of version 7, in its review PV7 and in its re-check PV7-R1: ER-1, two commands that ended
with exit 1, a `grep` that matched nothing and an `ls` given an option after its operand, neither of which read a
forbidden file or wrote anything (decision sheet V7 draft 01, A.2); the others (among them the stop of 2026-10-31
17:01 +07, AD-3, ER-3, AD-C3-1, RD-PV7-1 to RD-PV7-3 and PV7-M1), none of which read a data file or ran the PHASE 3
runner or a test. They are recorded in those drafts, in the reports of PV7 and PV7-R1 and in the decision sheets V7
that OD-P3-132 names, not here. Deviations of STEP 3.0 itself (P0-D1, P0-D2, P3-D1
to P3-D3) are recorded in the decision record (`OD-P3-63`, `OD-P3-77`, `OD-P3-78`; the C5 event closed on conditions by
`OD-P3-105`, P3-D3 by `OD-P3-106`) and in the STEP 3.0 records, and the process deviations of STEP 3.1 in its journal
entries; neither is entered here. A deviation from this protocol is entered here only through a new protocol version.

STEP 3.3 lies outside the statement above, and version 8 makes none on it: the process deviations of STEP 3.3 up to
the approval of version 8 (OD-P3-140) are recorded in the STEP 3.3 records, in its day's decision sheets and in the
`OD33-n` rows of the STEP 3.3 execution contract, not here, and are checked against this protocol in the next protocol
version, the one that takes the wording of OD32-38, together with question OD33-160 of AG-2 of that contract, whose
subject the statement above does not cover.

Process deviations of STEP 3.3 (version 9, OD-P3-146): this paragraph is made from the rows of the STEP 3.3 execution
contract that carry a deviation code of any form or the word "deviation", and from the journal entry of the closure of
STEP 3.3, which lists those of the turn reports; only those rows, the rows OD33-160 and OD33-341, and that entry were read, and what question OD33-160
refers to was not opened. The rows that record a deviation are: under a code of the form D-P<n>-<n>, OD33-22 and
OD33-23 (D-P1-1, D-P1-2), OD33-37 (D-P1-3 to D-P1-5), OD33-47 (D-P1-6, D-P1-7), OD33-60, OD33-84, OD33-88 and OD33-93
(D-P2-1 to D-P2-4), OD33-448, OD33-474 and OD33-483 (D-P8-1 to D-P8-3), OD33-503, OD33-528, OD33-529, OD33-538,
OD33-539, OD33-546 and OD33-549 (D-P9-1 to D-P9-5), and OD33-584, OD33-588, OD33-593, OD33-598, OD33-599, OD33-605,
OD33-606, OD33-612, OD33-613, OD33-618 and OD33-619 (D-P10-1 to D-P10-7); under a code of the form D-<n>, OD33-104,
OD33-240 and OD33-379 (each a D-1 of its own turn), OD33-148 and OD33-409 (D-2), OD33-152 (D-3), OD33-157, OD33-158
and OD33-159 (D-4), OD33-185 (D-5), OD33-186 (D-6), OD33-194 and OD33-423 (D-7, D-7-1), OD33-252 (D-8), OD33-266
(D-9) and OD33-275 (D-10); under a code of the form N-<n>, OD33-200 (N-1) and OD33-210 (N-2); under a code of the form
S-<n>, for a stop of a working session, OD33-306, OD33-344, OD33-356, OD33-365, OD33-377, OD33-378, OD33-384, OD33-385,
OD33-395, OD33-402 and OD33-432; under a code of the advisory session, OD33-26 (AD-C3-5, AD-C3-6), OD33-33 (AD-C3-7),
OD33-86 (AD-C3-8), OD33-90 (AD-C3-9), OD33-102 and OD33-108 (AD-C3-10), OD33-151 (AD-C3-13) and OD33-157 (AD-C3-14);
under a code of a review session, OD33-323 (RD-PV8-1); and with the word and no code, OD33-49, OD33-63, OD33-110,
OD33-135, OD33-136, OD33-228, OD33-283 and OD33-394. Other rows use the same letters or the word for something else
and record no deviation: the notes N-<n> of OD33-25, OD33-67, OD33-91, OD33-222, OD33-296, OD33-313, OD33-338, OD33-339,
OD33-340, OD33-372, OD33-396 and OD33-404; the seal checks S-1 to S-3 of OD33-8, OD33-13, OD33-141, OD33-241, OD33-256,
OD33-595, OD33-608, OD33-625, OD33-630 and OD33-631; OD33-149 and OD33-556; and, for the word, OD33-89, OD33-99,
OD33-225, OD33-257, OD33-308 and OD33-620. Where a row says what the deviation was, it concerns a command, a read, a
search, a script, a report, a draft, a backup step or a commit proposal of a working, review or advisory session or of the Owner's own command sets,
accepted or recorded by the Owner; among them, a test file of a commit proposal that imported `src.pipeline` and was
rewritten before the commit (D-P1-1), a draft proof that held a 64-character value not computed by a script and was
not accepted (D-P9-2), a read past the body of a function by 20 lines of code holding no data value, hash or real
identifier (D-3), and a search over all `*.py` under a too-broad permission line, with no data or evidence file opened
(D-4). OD33-159 records, without its content, what an output of D-4 showed, and question OD33-160 follows from it. Some
rows name a deviation and do not say what it was (among them OD33-23, OD33-47, OD33-88 and OD33-483); nothing is stated
here about what those deviations were. Apart from OD33-283, which records a run of blocks in an order other than the one
its proof states, the condition of each block unchanged, none of the rows listed records a fit or a run of the PHASE 3
runner outside its gate and proof; none records a read of a data file, a publication under §22 or a change of a gate
result, and none of those that say what the deviation was is read here as a deviation from this protocol [PROTOCOL;
the drafter's reading, checked by the review PV9]. OD33-159 is outside this reading and stays with question OD33-160.
The deviations stay recorded in the STEP 3.3 records, the day's sheets and the rows of that contract, not here.
The process deviations recorded after AG-4 of STEP 3.3 and up to the approval of this version have no `OD33-n` row and
are outside the reading above; they stay in their records: D-P10-8 in the records of turn 5 of STEP 3.3 Pha 10b, D1 to
D10 of the session that drafted this version in its turn reports `turn-report-01.md` to `turn-report-03.md`, and RD-1
to RD-5 of the review PV9 in section 6 of its report `s34a-pv9-review-report-draft-01.md`. Question OD33-160 of AG-2 of
that contract was the subject of the Owner's decision of 2026-11-04 (option (C), OD33-341). Question OD33-160 stays open, and the rule that nobody reads, searches or prints what it refers to stays in force, until the Owner records another decision in a new OD-P3 row. It is an open item of the Owner, and version 9 took no decision on it. OD33-341 says "the next protocol version records the event in its §26 with the
decision taken at the deadline"; that is read here as the protocol version made after that deadline [PROTOCOL; the
drafter's reading, not an Owner's decision].

Process deviations of STEP 3.4 (version 10, OD-P3-157): this paragraph is made from the rows OD34-1 to OD34-46 of the STEP 3.4 execution contract that carry a deviation code of any form or the word "deviation", the rule of the STEP 3.3 paragraph; only those rows were read for it. They are OD34-29 for Pha 3, OD34-32 for Pha 4, OD34-35 for the review S34-b and OD34-45 for Pha 5. Other rows use codes of the same form for something else and record no deviation: the seal checks S-1 to S-3 of OD34-20, OD34-39 and OD34-43. Where a row says what the deviation was, it concerns a command with an exit other than the one stated, a check whose pattern did not match, a parse error with nothing run, a command sent by mistake, flags of the pre-backup scan on the name of the roadmap folder, a count of mention lines as in its source, or a wrong expectation of the advisory session; each was accepted by the Owner. Some rows name a deviation and do not say what it was: OD34-35, which records that the five minor deviations reported by the review session were accepted, and the item "draft 01 of the T token row, line 62" of OD34-29; nothing is stated here about what those deviations were, as for STEP 3.3. None of the rows listed records a fit or a run of the PHASE 3 runner outside its gate and proof, a read of a data file, a publication under §22 or a change of a gate result, and none of those that say what the deviation was is read here as a deviation from this protocol [PROTOCOL; the drafter's reading, checked by the review PV10]. The deviations stay recorded in the STEP 3.4 records and the rows of that contract, not here. The process deviations of the drafting of this version have no `OD34-n` row and stay in their records, as for version 9: DV-1 to DV-8 of the session that drafted it and the pre-backup scan flags that the Owner recorded as OD34-45 recorded its own, in its turn reports, `turn-report-01.md` onward; RD-1 to RD-3 of the review S356-a with PV10 in section 6 of its report `s356a-pv10-review-report-draft-01.md`; and those of the re-checks in their reports.

Process deviations of STEP 3.5 and STEP 3.6 (version 11, OD-P3-170): this paragraph is made from those of the 36 `OD356-n` rows of the shared execution contract of STEP 3.5 and STEP 3.6 that carry a deviation code of any form or the word "deviation", the rule of the STEP 3.3 paragraph; only those rows were read for it. They are OD356-6 for Pha 1; OD356-21 for Pha 4; OD356-25 for the review S356-b; OD356-27 for Pha 4, the review S356-b and its two re-checks; and OD356-35 for Pha 5. Other rows use codes of the same form for something else and record no deviation: the seal checks S-1 to S-3 of OD356-16 and OD356-33. Where a row says what the deviation was, it concerns a command outside the permission list (an `ls` of the roadmap folder), a corrected count of a review verdict, a block run once through the chat pane of the advisory session and again by the Owner in the Terminal, where it stopped as it should and changed nothing, the commands C-9, C-1, C-2 and C-6 run again through that chat pane after the Owner had run them in the Terminal, `cp -n` and `mkdir -p` changing nothing, a `test -e` that printed absent for a folder that existed, cells filled by the advisory session in a copy, or flags of the pre-backup scan on its mention and six-digit columns; each was accepted by the Owner. Some rows name a deviation and do not say what it was (among them D-1 to D-17 of the Pha 4 turns in OD356-27); nothing is stated here about what those deviations were, as for STEP 3.3 and STEP 3.4. OD356-6 records a deviation from the clause of the STEP 3.4 contract that the shared contract took for a FAIL: the expectation of test (2) of its §A item 1.11 was edited after a failing result, for undersampling only, by the Owner's decision on the FAIL, because the old check required the inner fit to receive the whole of the inner-fit part, which §8 does not allow under undersampling; the edited check follows §8, and the S8 checks of §17.2 are not concerned. None of the rows listed is read here as recording a fit or a run of the PHASE 3 runner outside its gate and proof, a read of a data file, a publication under §22 or a change of a gate result, and none of those that say what the deviation was, OD356-6 included, is read here as a deviation from this protocol [PROTOCOL; the drafter's reading from the text of the rows, checked by the review PV11]. The deviations stay recorded in the STEP 3.5 and 3.6 records and the rows of that contract, not here. The process deviations of the drafting of this version have no `OD356-n` row and stay in their records: D-1 to D-9 of the session "Step 3.7-3.8 hợp đồng", which drafted it, in its turn reports `step37-38-turn-report-01.md` to `step37-38-turn-report-05.md`; the deviations of the turns of the session "Step 3.7-3.8 sửa sau S-a" from turn 6a, among them D-1 of turn 6a and D-7-1 and D-7-2 of turn 7, which remedied it after the review S378-a with PV11 and built its file, in its turn reports `step37-38-turn-report-06a.md` onward; and those of the review S378-a with PV11 and its re-checks in their reports.

The event of OD33-341 (version 10, OD-P3-157): the Owner judged at 19:10 on 2026-11-10 that the deadline of OD33-341 has most likely passed; version 10 treats it as passed and is the version that records the event in this section. (1) Verified, according to `MIGRATION-LOG-2026-10-20.md` and its hash lists: copies of some documents of the repository (drafts of the contract and the plan, protocol version 4, the decision record) were on iCloud (Desktop and iCloud Drive) until about 23:14 on 2026-10-20, and in the packs of Markdown files prepared for ChatGPT; by file name, these held no test file, no `src` or `tests` folder and no Git history; the two GitHub repositories of the project are private, with no fork and one collaborator. (2) Not verified: the content of those diff and Markdown files, the time of their upload to ChatGPT, any sharing on iCloud. (3) The Owner's decision, at 19:10 on 2026-11-10: the event is accepted; every draft has been moved to the machine since 2026-10-20 and is kept only locally, the backup only in a private repository; those files are not opened again. This paragraph holds no data figure [OWNER-DECIDED].

## 27. Provenance and approval status

### 27.1 Content transcribed from other documents

The identity of each source was checked by SHA-256 on 2026-10-19: the revision-19 analysis drafts against
`execution-plan-step-3-0.md` §8; the Desktop copy of the decision record against OD-P3-45; the AG-3 documents against
OD-P3-74 and OD-P3-75; the Pha 3 stop report against OD-P3-77. Each entry is transcribed, not re-derived. The Pha 4
independent review (OD-P3-91; `plans/reports/code-review-20261019-step-3-0-protocol-v1-report.md`, §5) compared every
entry with its source and found each equal to it except the differences it lists as N-07 and F-01, which version 2
handled: F-01 corrected, N-07 (i) partly corrected and completed in version 3 (R-04), N-07 (ii) left to the
registration of the UD-58 analysis (OD-P3-98), addressed by that registration in version 11 (OD-P3-170); the first re-check compared the entries added in version 2 (addendum 1
§A5; OD-P3-100), except the §16 item 2 label, which the second re-check compared with its source after version 3
(addendum 2, R-04; OD-P3-102). An entry added later and not covered there is NOT VERIFIED against its source by an
independent reader.

| Protocol location | Content | Source |
|---|---|---|
| §2, §5.1, §8, §9.1, §10.1, §11 (`[EVIDENCE]`) | pinned versions; frozen-contract tags; library-source readings | revision-19 step draft §2, §5.10, §9.1, §9.3; design draft §1 |
| §4 | the path of `splits.json`; the Development loader | design draft §1 |
| §5.1 | sets A, B, C, D | DEC-027 in the Desktop copy of the decision record |
| §5.2 | U: K = all and C = 1.0; the booster default learning rates | step draft §5.9 and §4.1 |
| §6 | normaliser, V_j, E-1, missing table, memory estimate, fallback, D-T1 to D-T12 | step draft §5.7 |
| §7 | WOE formula, W0, binning, W-T1 to W-T12 | step draft §5.2; design draft §9 |
| §8 | CW, OS and US definitions, order, checks | design draft §7; step draft §9, §9.2, §9.3 |
| §9 | inner split, F1, N_max, r, AUC-only configuration, K1 to K7, rule L-b, scope table, F1-T1 to F1-T11, seeds | step draft §9, §9.1, §9.4 |
| §10.1 to §10.5, §10.7 | fixed settings; conditions | step draft §5.1 to §5.6, §11 |
| §10.6 | DQ5 ranges and distributions | step draft §5.1 to §5.5; OD-P3-71 |
| §11 | sampler arguments; window rule | step draft §5.10, §4.1 |
| §12 | pilot corner | step draft §5.9 |
| §13 | the pooled-OOF ROC-AUC listed as descriptive under a proposed status, not adopted | design draft §4 |
| §14 | DEC-026 verbatim; the 38 comparisons | design draft §5; step draft §6 |
| §15 | R-B verbatim; TB1 | step draft §7 |
| §16 | options and multiplicity figures | AG-3 methodology note §4 to §6 |
| §17.1 to §17.5 | S8 exact match, synthetic checks, tolerance rule, artifacts, evaluation | step draft §4.2 |
| §18.1 | DEC-060 rule fields and file SHA-256 | Pha 3 stop report §1 and §2 |
| §19.1 to §19.8, §19.11 to §19.13 | S1 design | step draft §4.1 |
| §21.5 | A1, A2, confidentiality, handling | AG-3 artifact specification §1 to §5 |
| §14 (added after version 1) | the optimism of the tuned-CV readings | design draft §4; plan §14 |
| §16 item 2 (added after version 1) | the `[UNVERIFIED]` label of option (d), restored verbatim, with UD-73 added | AG-3 methodology note §4, row (d) |
| §19.5, §19.12 (added after version 1) | the budget proposal waits for stage 2, restored | step draft §4.1 |

### 27.2 Implementation details and their approval status

No detail below is approved by its `[PROTOCOL]` label. Items 1 to 13 are approved or amended by name at AG-4 (UD-66),
items 14 onward with the approval of the version that carries them (version 4: UD-72, OD-P3-104; version 5:
OD-P3-122; version 6: OD-P3-130; version 7: OD-P3-132; version 9: its approval row, OD-P3-147; version 10: its approval row, OD-P3-158; version 11: its approval row, OD-P3-171); otherwise a detail stays OWNER DECISION REQUIRED under its own
code.

| # | Detail | Section | Source and provenance | Kind | Changes results or execution | Status |
|---|---|---|---|---|---|---|
| 1 | no silent mixing of protocol versions; re-runs decided in the amendment row | §1 item 5 | plan §3 rule 7; OD-P3-55, OD-P3-56; principle OD-P3-86 | Owner principle; wording proposed | execution: no pooling across versions; re-runs set by the amendment | principle APPROVED; exact text APPROVED at AG-4 (OD-P3-97) |
| 2 | LR preprocessing: continuous predictors imputed and standardised, 0/1 columns unscaled; estimator settings | §6.2 | OD-P3-19; OD-P3-86; OD-P3-93 | Owner decisions; estimator settings proposed | results: the LR coefficients and the L2 penalty of each predictor | APPROVED: the rule (OD-P3-86, OD-P3-93); the estimator settings, conditionally approved at AG-4 with the three UD-63 cases open (OD-P3-97); the three cases decided (OD-P3-119) |
| 3 | LR step of LR + WOE with the §10.1 settings | §7, §10.2 | OD-P3-95 | Owner decision | results: the LR + WOE fit | APPROVED |
| 4 | U settings: only tuned parameters differ, the booster learning rate the one exception | §5.2, §12 | OD-P3-21, OD-P3-87, OD-P3-92; plan §10 | Owner decision | results: the U references of CMP-01 to CMP-05 | APPROVED |
| 5 | Optuna parameter names and the order of the suggestion calls | §10.6 | none | proposal | execution: fixed so that a study can be repeated exactly | APPROVED at AG-4 (OD-P3-97) |
| 6 | `study.optimize` arguments, `IncompleteTrial`, `stop_at_n_m`; window and trial behaviour | §11 | Pha 3 card; OD-P3-22, OD-P3-38 | proposal | execution: which trials run and which are eligible as T | APPROVED WITH VERIFICATION GATE at AG-4 (OD-P3-97); library behaviour read in the optuna 5.0.0 source and stated in §11 (UD-50 decided, OD-P3-131), approved with version 7 (OD-P3-132) |
| 7 | approved metrics only; Brier and log loss per fold; no pooled-OOF ROC-AUC | §13 | OD-P3-11, OD-P3-15, OD-P3-86, OD-P3-94 | Owner decisions | reporting only; no selection | APPROVED |
| 8 | prediction-hash canonicalisation, serialisation, comparison and mismatch rule | §19.9 | Pha 3 card; OD-P3-86; OD-P3-96 | proposal under an approved principle and safeguards | execution: EQUAL, BLOCKED or a prediction difference | principle and safeguards APPROVED; exact definition APPROVED at AG-4 (OD-P3-97), with its registered definition and fail-closed behaviour |
| 9 | approval and S1 tokens; the fail-closed approval check of the launcher and the scorer | §19.10, §19.14 | OD-P3-41, OD-P3-46, OD-P3-85, OD-P3-90, OD-P3-96 | proposal under approved rules and safeguards | execution: whether U is fitted and scored | rules and safeguards APPROVED; tokens and routine APPROVED at AG-4 (OD-P3-97), with their registered definition and fail-closed behaviour |
| 10 | per fold-job folder for every per-fold artifact; `<step>` names | §21.1 | OD-P3-12; OD-P3-75 | partly approved; extension proposed | none | the UD-58 folder APPROVED (OD-P3-75); extension and names APPROVED at AG-4 (OD-P3-97) |
| 11 | trial-log file name, JSON Lines format and `dec060_status` | §21.4, §18.3 | plan §5 (STEP 3.4); OD-P3-12; OD-P3-96 | location approved; file and format proposed | execution only | location APPROVED (OD-P3-12); file, format and status values APPROVED at AG-4 (OD-P3-97) |
| 12 | `best_params.json` location, schema, `t_status` with `HELD-DEC060`, canonical JSON | §21.6 | OD-P3-83, OD-P3-86 | requirement and held status approved; schema proposed | execution: a `HELD-DEC060` entry stops downstream use | requirement and held status APPROVED; schema APPROVED at AG-4 (OD-P3-97) |
| 13 | deadlines and BLOCKED conditions of UD-62 to UD-68 | §25 | — | proposal | execution: when work stops | APPROVED at AG-4 (OD-P3-97); UD-62, UD-64 and UD-65 closed (OD-P3-92, OD-P3-94, OD-P3-95); UD-63 decided (OD-P3-119); UD-66 decided at AG-4 (OD-P3-97); UD-67 and UD-68 decided (OD-P3-105, OD-P3-106) |
| 14 | string missing bin counted once; test W-T13 | §6.3, §7 | review N-01; OD-P3-20 | proposal | results: removes a possible double count of the missing bin of a string predictor | approved as written in version 4 (OD-P3-104) |
| 15 | U scoring job in the N_max scope table | §9.4 | review N-04; OD-P3-26 | proposal | execution | approved as written in version 4 (OD-P3-104) |
| 16 | stage 2 required before the budget proposal, S1 and the U scoring approval; fail-closed comparison over all 25 U jobs | §19.5, §19.10, §19.12, §19.14 | QD-A (OD-P3-98); step draft §4.1; re-check R-06 | Owner decision | execution: when S1 and U scoring can proceed | APPROVED (OD-P3-98); wording approved as written in version 4 (OD-P3-104) |
| 17 | reason codes of a BLOCKED comparison; definition of an earlier run; the register-row step | §19.10 items 4 and 5, §19.14 | review F-01, N-03 | proposal | execution | approved as written in version 4 (OD-P3-104) |
| 18 | cross-version comparison for the S1 version | §19.10 item 6, §19.14 | review N-12; re-check R-07; principle OD-P3-86 | proposal | execution: when the U comparison is valid | approved as written in version 4 (OD-P3-104) |
| 19 | run-time DEC-060 rule from §18.1; the evidence file never opened; SHA-256 only where a contract allows | §18.1 | QD-B (OD-P3-98) | Owner decision | execution: no re-read of the key | APPROVED (OD-P3-98); wording approved as written in version 4 (OD-P3-104) |
| 20 | only the booster refit persisted; the inner-fit objects never | §21.3, §21.7 | review N-06; OD-P3-27 | proposal | execution | approved as written in version 4 (OD-P3-104) |
| 21 | a `RUN: <run_id>` approval overrides only `hash-differs` or `cross-version-change`; the reason `cross-version-change` | §19.10 items 2, 4, 5, 6 | re-check R-01; OD-P3-100 | Owner decision; the reason code proposed | execution: whether a run with a BLOCKED comparison can be scored | APPROVED (OD-P3-100); wording approved as written in version 4 (OD-P3-104) |
| 22 | the optimism of the tuned-CV readings | §14 | review N-08; re-check R-05; plan §14; design draft §4 | proposal | reporting wording only | approved as written in version 4 (OD-P3-104) |
| 23 | the `[UNVERIFIED]` label of option (d), verbatim, and the open item UD-73 | §16 item 2, §25 | review N-07 (i); re-check R-04; AG-3 methodology note §4 | proposal | none | approved as written in version 4 (OD-P3-104) |
| 24 | an outcome for each of the 25 U jobs, several reasons per job, one list of five reason codes, `cross-version-change` beside other reasons; the positive check of a `RUN: <run_id>` approval: never a launch, the run under check, all 25 outcomes, overridable reasons only, committed after the BLOCKED comparison | §19.10 items 4, 5, 6 | re-check S-01; OD-P3-102 | Owner decision (a non-overridable reason is never overridden, item 6 or not); the rest proposed | execution: whether a run with a BLOCKED comparison can be scored | the S-01 reading APPROVED (OD-P3-102); wording approved as written in version 4 (OD-P3-104), not by AG-4, the conditions of §19.10 item 4 step 9 for a `RUN: <run_id>` approval included |
| 25 | a UD-63 treatment whose neutrality check differs is BLOCKED and goes to the Owner | §6.2 | change list C3; DS-1 decision 7 | proposal | execution: when STEP 3.2 stops | approved as written in version 5 (OD-P3-122); cases 2 and 3 decided by the Owner under it (OD-P3-128); the result and the stop recorded in §6.2 by version 7 (OD-P3-131), approved with version 7 (OD-P3-132) |
| 26 | the S2 replacement applied inside the preprocessing pipeline of every branch before any step fitted on F, to F and V alike, fitted on nothing | §6.4 | change list C4; DS-1 decision 3 | proposal | results: the input of every branch | approved as written in version 5 (OD-P3-122) |
| 27 | the value 365243 detected by exact match only | §6.4 | change list C4; SB-7 (an OBSERVATION of the STEP 3.1 output review) | proposal | results: which rows are replaced | approved as written in version 5 (OD-P3-122) |
| 28 | in the LR branch the S2 indicator is the missing indicator of §6.2 for `DAYS_EMPLOYED`, not a second column | §6.4 | change list C4; DS-1 decision 3 | proposal | results: the LR columns | approved as written in version 5 (OD-P3-122) |
| 29 | for RF, XGBoost and LightGBM the S2 indicator is one more binary predictor | §6.4 | change list C4; DS-1 decision 3 | proposal | results: the tree columns | approved as written in version 5 (OD-P3-122) |
| 30 | the S2 indicator column named in the STEP 3.2 contract | §6.4 | change list C4 | proposal | execution only | approved as written in version 5 (OD-P3-122) |
| 31 | the S4 clip bounds computed on the non-missing values of F | §6.4 | change list C5; DS-1 decisions 4 and 5 | proposal | results: the LR coefficients of the three predictors | approved as written in version 5 (OD-P3-122) |
| 32 | the S4 clip applied before the median imputation and the standardisation of §6.2 | §6.4 | change list C5 | proposal | results: as item 31 | approved as written in version 5 (OD-P3-122) |
| 33 | the quantile method of the S4 clip fixed in the STEP 3.2 contract and tested on synthetic data | §6.4 | change list C5 | proposal | results: as item 31 | approved as written in version 5 (OD-P3-122) |
| 34 | the S4 clip bounds computed on F applied to F and V alike | §6.4 | change list C5; DS-1 decision 4 | proposal | results: as item 31 | approved as written in version 5 (OD-P3-122) |
| 35 | the LightGBM n_run of the stop confirmation read from the length of the inner-validation list of the stopping metric in `evals_result_`, not from `booster_.current_iteration()` | §9.3 | STEP 3.2 Pha 3 synthetic tests; lightgbm 4.7.0 source; B-P3-1 (a) (Owner, 2026-10-27 00:23 +07); OD-P3-129 | proposal | execution: whether a LightGBM stop is confirmed and the fold-job refit | approved as written in version 6 (OD-P3-130) |
| 36 | the LightGBM `data_random_seed=42`, a seeded component kept at 42 in S8 check 5, and `subsample_for_bin` at the wrapper default written out | §9.6, §10.5, §17.2 | STEP 3.2 Pha 5 library check and Pha 6 setting S-i (G-P5-3, CF-P5-3, CF-P6-2); lightgbm 4.7.0, C++ sources of the tag; V7-Q1 (a); OD-P3-131 | Owner decision; wording proposed | results: the bins of a LightGBM fit with more rows than the bin sample | approved as written in version 7 (OD-P3-132) |
| 37 | the S8 tolerance 1e-15 for every model | §17.3, §23 | proof P6-R (STEP 3.2 Pha 6), setting S-d; CF-P5-1; scikit-learn 1.9.0 source; V7-Q2 (b); OD-P3-131 | Owner decision | execution: which re-run differences are BLOCKED | approved as written in version 7 (OD-P3-132) |
| 38 | the random forest's prediction with one thread, its fit keeping 8 | §10.3, §17.2, §19.6 | CF-P5-1, CF-P6-1; V7-Q2 (b); OD-P3-131 | Owner decision; wording proposed | results: the last bits of the forest's predictions; execution: the prediction time | approved as written in version 7 (OD-P3-132) |
| 39 | LightGBM `min_child_samples` described as a leaf count estimated from the hessians | §10.6, §25 | STEP 3.2 Pha 5 library check (G-P5-2, CF-P5-2); lightgbm 4.7.0, C++ sources of the tag; V7-Q3 (a); OD-P3-131 | Owner decision; wording proposed | none (a description) | approved as written in version 7 (OD-P3-132) |
| 40 | a non-empty storage check among the stops and BLOCKED statuses of the timing run | §19.13 | review S32-b, S32b-1; OD32-44; V7-Q4 (a); OD-P3-131 | Owner decision | execution: when the timing run stops | approved as written in version 7 (OD-P3-132) |
| 41 | in the LR branch the clip of slot S4 before the binary classification, which reads the clipped values; the gate report, the report after stage 2 and the report of the U scoring run list a clipped predictor not classified as continuous | §6.2, §6.4, §19.5 | review S32-b, S32b-4; OD32-44; V7-Q5 (a); review PV7, PV7-8; OD-P3-131 | Owner decision; wording proposed | results: the class of the three clipped predictors; execution: the reports | approved as written in version 7 (OD-P3-132) |
| 42 | the mapping of the Optuna behaviours of UD-50 | §10.7, §11, §25 | STEP 3.2 Pha 5 readings F-1 to F-5; optuna 5.0.0 source; U50-P5 (a); V7-Q6 (a); OD-P3-131 | Owner decision; wording proposed | execution: which trials run and how they count | approved as written in version 7 (OD-P3-132) |
| 43 | a predictor of the LR branch in UD-63 case 2 or case 3 makes the fold-job reported and BLOCKED, the Owner deciding, as the execution contract states beforehand | §6.2, §19.13, §25 | OD-P3-128; V7-Q7 (a); OD-P3-131 | Owner decision | execution: when a fold-job of the LR branch stops | approved as written in version 7 (OD-P3-132) |
| 44 | every comparison that uses a result held under DEC-060, of T, CW, OS or US as well as of U, X, A, B or C, as the new configuration or as the reference, neither reported nor used until the investigation report and the Owner's decision; a flagged result of U, X, A, B or C held | §14, §18.3, §25 | review N-09; V7-Q8 (a); review PV7, PV7-3 (b); OD-P3-131 | Owner decision; wording proposed | execution: which comparisons are reported and used | approved as written in version 7 (OD-P3-132) |
| 45 | peak memory, times and rounds published only as bands, ratios and integers, the absolute values only in the untracked output files of the run and to the Owner for S1; the band edges fixed in the STEP 3.3 contract before the timing run | §19.5, §19.12, §22, §25 | review N-10; V7-Q9 (a); W-5 (a); OD-P3-131 | Owner decision | reporting only | approved as written in version 7 (OD-P3-132) |
| 46 | an S8 check that does not behave as expected after version 7 is BLOCKED and goes to the Owner before the next run of the PHASE 3 runner | §17.2 | AQ-1 (a); OD-P3-131 | Owner decision | execution: when the PHASE 3 runner stops | approved as written in version 7 (OD-P3-132) |
| 47 | UD-71 left open: its deadline the STEP 3.3 contract, before the first fit (the timing run); decided by an `OD-P3-n` row after the items O-1 to O-5 of OD32-31 are settled; every fit BLOCKED while it is open | §25 | review PV7, PV7-6 (b); OD-P3-131 | Owner decision | execution: whether the timing run may start | approved as written in version 7 (OD-P3-132) |
| 48 | the run manifest and the timing records enter committed STEP evidence only by their SHA-256 or in the forms of §22, with no absolute Development count; §21.1 points to §22 | §21.1, §22 | review PV7, PV7-4, PV7-19; OD-P3-131 | Owner decision; wording proposed | reporting only | approved as written in version 7 (OD-P3-132) |
| 49 | the registered values of slot S1, n_m and W_m, are limits written as values; the forms of §22 apply to measurements only | §19.12 | A3-1 (a), raised by the advisory session and read by the review PV7 (F.9); OD-P3-131 | Owner decision | reporting only | approved as written in version 7 (OD-P3-132) |
| 50 | the per-fold ROC-AUC of a trial computed by the parent in memory with the scorer's metric function, as the objective; the values only in the trial log, never printed | §11 | SQ34-4 (b) (Owner, 2026-11-05 22:49 +07); the Owner's decision of 2026-11-09 (09:32 +07); plan §11 item 1 | Owner decision; wording proposed | execution: where the objective is scored | approved as written in version 9 (OD-P3-147) |
| 51 | the two tuning approval tokens, one per run, their revocation, the fail-closed checks by the two launchers, the metric function and the scorer, the consumed clause of each token, the definition of halted, the loss of a token and, for the scorer on a tuned main run, the run-end record and the marker of a BLOCKED command, and the refusal by a launcher of a `run_id` whose directory already exists | §11, §11.1, §21.4 | SQ34-4 (b); the Owner's decisions of 2026-11-09 (09:32 +07, 10:48 +07 and 11:31 +07); §19.10 as the model | Owner decision; tokens and routine proposed | execution: whether a study or the tuned main run starts and is scored | approved as written in version 9 (OD-P3-147) |
| 52 | the out-of-fold file of each complete trial, its SHA-256 in the trial log; the comparison of T with the best trial BLOCKED when a vector is missing or only hashes exist | §11, §17.6, §21.2, §21.4 | review N-05; SQ34-5 (a) | Owner decision; file name and form proposed | execution: whether the comparison of §17.6 row 2 can be made | approved as written in version 9 (OD-P3-147) |
| 53 | A2 values of a string predictor: `bins_requested` null, `bins_actual` the vocabulary counted with the missing token | §21.5 | OD32-38 (P7-BN (a)); OD-P3-139 | Owner decision that the wording enters a later version; wording proposed | none (a description of the format as written) | approved as written in version 9 (OD-P3-147) |
| 54 | A2 constraint (3) when K exceeds the eligible count of the configuration | §21.5 | OD32-31 (O-6) | proposal | execution: whether an LR + WOE fold-job of the T or X run is BLOCKED | approved as written in version 9 (OD-P3-147) |
| 55 | the tuned main run not scored in memory: compared with the best trial first, then scored by the scorer by a separate command, ROC-AUC, Brier score and log loss as §13, which does not change; a BLOCKED comparison stops the run for every model and no model is scored on its own | §11.2, §21.4 | the Owner's decisions of 2026-11-09 (09:32 +07 and 10:48 +07); plan §11 item 1 | Owner decision; field and wording proposed | execution: whether and when T is scored | approved as written in version 9 (OD-P3-147) |
| 56 | the configuration-run token, its revocation, its fail-closed check by the configuration-run launcher and the scorer, its consumed clause and the loss of a token | §11.1, §11.3, §21.4 | the Owner's decisions of 2026-11-10, Q2 (a) of 13:24 and Q1 (a) of 14:15 | Owner decision, token and routine proposed | execution: whether a configuration run starts and is scored | approved as written in version 10 (OD-P3-158) |
| 57 | a configuration run not scored in memory; the OS and US re-run comparison recorded before any scoring, a BLOCKED comparison stopping the run; the scoring by a separate command | §11.3, §21.4 | plan §11 item 1 | Owner decision, wording proposed | execution: whether and when a configuration run is scored | approved as written in version 10 (OD-P3-158) |
| 58 | the record of `dec060_status` of a scored configuration in its scores file | §18.3, §21.4 | OD34-36 | Owner reading, wording proposed | reporting only | approved as written in version 10 (OD-P3-158) |
| 59 | the refit token, its revocation, its fail-closed check by the refit launcher, its consumed clause, the source-run step with the check of the per-fold records, the parameter step, the carried-list record naming pin file 1 and its step, and the loss of a token | §11.1, §11.4, §21.4 | Q-13 (a) of the Owner's decision of 2026-11-13, 19:46 +07, its reading confirmed for S378a-17 after 21:31 +07; R-7 of 21:37 +07; T-1 and T-3 of 23:34 +07, all on 2026-11-13 | Owner decision, token, record and routine proposed | execution: whether a refit run starts | [PROPOSED] for the approval of version 11 |
| 60 | a refit run: one refit job and its re-run, the in-memory comparison under the rule of OD-P3-51 at the tolerance of §17.3, the rounds from the source run and their descriptions, the leaf share of the refit fit, a missing or BLOCKED fold n_best BLOCKED, no metric | §11.4, §17.6, §19.2, §21.4 | OD-P3-32, OD-P3-50, OD-P3-51, OD-P3-84; Q-4 (a) of 17:11 +07; the Owner's decision on S378a-8 after 21:31 +07; T-3 and T-5 of 23:34 +07, all on 2026-11-13 | Owner decision, wording proposed | execution: whether a refit is accepted | [PROPOSED] for the approval of version 11 |
| 61 | UD-47 decided: the tolerance of §17.3 for every refit re-run | §17.6, §25 | Q-4 (a) of 2026-11-13, 17:11 +07 | Owner decision | execution: which refit re-run differences are BLOCKED | [PROPOSED] for the approval of version 11 |
| 62 | the definitions of the rankings and fold stability of STEP 3.7, their model sets, tie rule and readings in the words of §14, fold stability for the ranked models only, every status other than `not-flagged` or `cleared` listed and not ranked, the status of U read from its scores file or BLOCKED, and the contents of the STEP 3.7 comparison results with their protocol version | §20 | Q-11 (a) of 19:46 +07; R-4 and R-5 of 21:37 +07; Q-6a-1 (a) and D-6b-1 of 22:21 +07; T-2 (i) and S378a-23 and S378a-30 under T-9 of 23:34 +07, all on 2026-11-13 | Owner decision, wording proposed | reporting only | [PROPOSED] for the approval of version 11 |
| 63 | the UD-58 analysis registered: descriptive, T and X only, no extra fit; its inputs, the importance of each model aggregated to the source predictor, the predictor set, the tie rule, Spearman's rank correlation between each pair of folds within one model family, the ten coefficients reported and nothing computed from them; no analysis of a model whose T or X result is not usable | §20, §21.5, §25 | Q-1 (a) of 17:11; Q-12 (a) of 19:46; Q-19 (a) of 19:59; R-1 to R-3 of 21:37; T-2 (ii) and T-4 of 23:34, all on 2026-11-13 | Owner decision, wording proposed | reporting only | [PROPOSED] for the approval of version 11 |
| 64 | the STEP 3.7 commands run without an approval token, their command set checked at G-R; one completed run per command, every run recorded; every input checked against pin file 1; their outputs pinned in pin file 2; no SHA-256 of a comparison results file or UD-58 output in a committed row, the evidence or a report | §20 | Q-18 (a) of 19:46 +07, a control relaxed; the Owner's decision on S378a-4 after 21:31 +07 and R-6 of 21:37 +07; T-1 of 23:34 +07, all on 2026-11-13 | Owner decision, wording proposed | execution: whether a STEP 3.7 command runs | [PROPOSED] for the approval of version 11 |
| 65 | the means, ranks, per-fold SDs and Spearman coefficients of §20 as statistics computed from the registered metrics and the records and artifacts, not metrics of §13 | §13, §20 | PV11-8 of the review S378-a with PV11, remedied as the review proposes by the Owner's decision of 2026-11-13, 21:37 +07; PV11-20 under T-9 of 23:34 +07 | proposal | reporting only | [PROPOSED] for the approval of version 11 |

## 28. Changes from version 1

Version 2 (amendment row OD-P3-98) follows the independent review of version 1
(`plans/reports/code-review-20261019-step-3-0-protocol-v1-report.md`). Version 3 (amendment row OD-P3-101) follows the
targeted re-check of version 2, recorded as an addendum to that report (OD-P3-100), and replaces version 2. Version 4
(amendment row OD-P3-103) follows the second re-check, recorded as a second addendum (OD-P3-102), and replaces
version 3. Versions 2 and 3 were never approved, committed or in force. Version 5 (amendment row OD-P3-121) records
the Owner's decisions on slots S2, S3 and S4 and on the three UD-63 cases (OD-P3-116 to OD-P3-119), corrects the
wording of T-01 and T-04, findings of the third re-check (OD-P3-104), and replaces version 4. Version 6 (amendment row
OD-P3-129) changes the LightGBM source of n_run in §9.3, after the STEP 3.2 synthetic tests, records in §26 the process
deviations of STEP 3.2 before its approval, and replaces version 5. Version 7 (amendment row OD-P3-131) records the
Owner's decisions, before the STEP 3.3 contract, on the STEP 3.2 results that bear on STEP 3.3 (the S8 tolerance, the
LightGBM bin seed, the forest's prediction threads, `min_child_samples`, the Optuna mapping, the storage stop, the clip
order, the UD-63 stop and the stop on an S8 check run again) and on the two open items due before STEP 3.3 (UD-69, the
DEC-060 hold of the comparisons; UD-70, the publication forms of peak memory, times and rounds), with the remedies of
the review PV7, and it replaces version 6. Version 8 (amendment row OD-P3-139) fills slot S1 with the values that the Owner set from the budget proposal of the
STEP 3.3 timing run (§19.12, §23, §25), limits the statement of §26 to the time up to the approval of version 7 and
leaves the process deviations of STEP 3.3 to the next version, and records in §27.2 the approval of the items of
version 7; the timing run ran under version 7, none of these sections touches what enters a U job (§19.10 item 6), no
run is re-run, and it replaces version 7. Version 9 (amendment row OD-P3-146) records, before the STEP 3.4 contract, the A2 wording of OD32-38 and O-6, the scoring of the objective inside a study, the scoring of the tuned main run by the scorer after its comparison with the best trial, the two tuning approval tokens, and the out-of-fold predictions kept per trial; none of these touches what enters a U job or a fold-job of T, no run is re-run, and it replaces version 8. Version 10 (amendment row OD-P3-157) records, before the shared contract of STEP 3.5 and STEP 3.6, the configuration-run token and its checks, the scoring of the configuration runs after the OS and US re-run comparisons, the record of `dec060_status` of a scored configuration in its scores file and, in §26, the process deviations of STEP 3.4 and the event of OD33-341; none of these touches what enters a fold-job of U, of T or of a configuration run, no run is re-run, and it replaces version 9. Version 11 (amendment row OD-P3-170) records, before the shared contract of STEP 3.7 and STEP 3.8, the refit token and the refit runs of STEP 3.8 with their checks, the source-run, parameter and carried-list steps, the carried-list record, the heading of §11, and their manifest fields, the tolerance of the refit re-runs (UD-47) under the rule of OD-P3-51, the definitions of the rankings and fold stability of STEP 3.7 and the contents of the STEP 3.7 comparison results, the registration of the UD-58 analysis with its inputs, importance, predictor set, tie rule, Spearman's coefficient and reported form, the STEP 3.7 commands run without a token and the controls that replace it, with the two pin files, the reading of §21.1 for the outputs of those commands, the statement that the statistics of §20 are not metrics of §13, and N-07 (ii) of the review of version 1, addressed by the registration of UD-58, and, in §26, the process deviations of STEP 3.5 and STEP 3.6; none of these touches what enters a fold-job of U, of T or of a configuration run, or a refit job: §11.4 names which records supply the parameters, the rounds and the leaf share of a refit job, as §9.4, §10.6 and §19.2 register them, and changes none of them; no run is re-run, and it replaces version 10. The table lists the changes from version 1 to version 11; "Review item"
names a finding of the review (F-, N-), of the first re-check (R-), of the second re-check (S-), of the third re-check
(T-), of the review of version 5 (PV5-), of the review of version 6 (PV6-), of the review S32-b of the STEP 3.2 outputs
(S32b-), of the review of version 7 (PV7-), of the review S34-b of the STEP 3.4 outputs (S34b-), of the review of version 10 (PV10-) or of the review of version 11 (PV11-).

| Change | Sections | Review item | Basis |
|---|---|---|---|
| stage 2 required before the budget proposal, the S1 amendment and the U scoring approval, with its evidence named; the U comparison EQUAL only over all 25 U jobs, otherwise BLOCKED with a reason | §19.5, §19.10, §19.12, §19.14 | F-01, R-06 | QD-A (OD-P3-98); step draft §4.1; OD-P3-101 |
| a `RUN: <run_id>` approval overrides only `hash-differs` or `cross-version-change`; any other reason is never overridden, beside `cross-version-change` or not; an outcome for each of the 25 jobs, several reasons per job, one list of reason codes; a positive approval check | §19.10 items 2, 4, 5, 6 | R-01, S-01 | OD-P3-100 to OD-P3-103 |
| run-time DEC-060 checks apply the rule registered in §18.1; the evidence file is never opened, parsed, read or searched; SHA-256 only where a contract allows | §18.1 | F-02 | QD-B (OD-P3-98) |
| the missing bin of a string predictor counted once; test W-T13 | §6.3, §7 | N-01 | OD-P3-98 |
| an earlier U scoring run defined; the register-row step listed | §19.10, §19.14 | N-03 | OD-P3-98 |
| U scoring jobs in the N_max scope table | §9.4 | N-04 | OD-P3-98 |
| only the booster refit persisted | §21.3, §21.7 | N-06 | OD-P3-98 |
| the `[UNVERIFIED]` label of option (d) restored verbatim from the methodology note, with the open item UD-73 | §16, §25 | N-07 (i), R-04 | OD-P3-74, OD-P3-98, OD-P3-101 |
| the optimism of tuned-CV readings stated, labelled [PROTOCOL; UD-72] | §14 | N-08, R-05 | plan §14, OD-P3-98, OD-P3-101 |
| the cross-version comparison for the S1 version; §7 and §9 among what enters a U job; the reason `cross-version-change` | §19.10, §19.14 | N-12, R-07 | OD-P3-98, OD-P3-101 |
| open items UD-69 to UD-73, UD-73 in the first table of §25 | §25 | N-09, N-10, N-11, R-04, S-03 | OD-P3-98, OD-P3-101, OD-P3-103 |
| document control (the commit id removed from "Written"), provenance and implementation-detail rows; the Owner decision labels written QD-A to QD-D; "added after version 1" in the text, one label style in §27.1 and the §27.2 introduction | document control, §7, §9.4, §27.1, §27.2 | R-05, R-08, S-03 | OD-P3-98, OD-P3-101, OD-P3-103 |
| slot S2: the value 365243 of `DAYS_EMPLOYED` replaced by missing, with an indicator; none added in the LR + WOE branch; in A1 the indicator maps to `DAYS_EMPLOYED` as a missing indicator | §6.4, §23, §25 | PV5-5 | OD-P3-116 |
| slot S3: `c_min` = 50 | §6.1, §23, §25 | — | OD-P3-118 |
| slot S4: the three bureau aggregates of CF-H-6.r4 clipped at the 0.01 and 0.99 quantiles of F in LR on the one-hot branch; CF-H-8.D5 left open | §6.4, §23, §25 | — | OD-P3-117 |
| the three UD-63 cases decided, case 3 settled by the §6.4 row and classified as binary 0/1; the BLOCKED clauses of §6.2 and of §27.2 item 2 removed; §27.2 item 2 approved | §6.2, §25, §27.2 | N-02, PV5-6 | OD-P3-119 |
| the wording of T-01 (when an approval row is committed) and T-04 (who approves the conditions of §19.10 item 4 step 9) | §19.10 item 2, §27.2 item 24 | T-01, T-04, PV5-2 | OD-P3-104 |
| the status of §27.2 items 14 to 23 and of UD-72 after the approval of version 4; the rows "Version", "Written" and "Changes from version 1" | document control, §25, §27.2 | PV5-1 | OD-P3-104, OD-P3-121 |
| the statuses of UD-66, UD-67 and UD-68 and of §27.2 items 1, 5, 6 and 8 to 13, decided at AG-4 and after it | §25, §27.2 | PV5-7, PV5-9 | OD-P3-97, OD-P3-105, OD-P3-106 |
| the implementer's proposals of version 5 listed as §27.2 items 25 to 34, and the §27.2 introduction for version 5 | §6.2, §6.4, §27.2 | PV5-3, PV5-11 | OD-P3-121 |
| the STEP 3.1 evidence names of §23 mapped to the items of the STEP 3.1 contract | §23 | PV5-8 | OD-P3-121 |
| §27.1: the outcome of the Pha 4 independent review and of its first and second re-checks, with its source | §27.1 | PV5-10, PV5-12 | OD-P3-98, OD-P3-100, OD-P3-102, OD-P3-121 |
| §26: the deviation log after the commits of versions 1 to 4 | §26 | PV5-11, PV5-13 | OD-P3-105, OD-P3-106, OD-P3-121 |
| line breaks of three paragraphs of §6.2 and §6.4 | §6.2, §6.4 | PV5-11 | OD-P3-121 |
| the LightGBM n_run of the stop confirmation read from the length of the inner-validation list of the stopping metric in `evals_result_`, not from `booster_.current_iteration()` | §9.3 | — | OD-P3-129 |
| the statuses of §27.2 items 25 to 34 after the approval of version 5; item 25 with the Owner's decision on cases 2 and 3 | §27.2 | PV6-1 | OD-P3-122, OD-P3-128, OD-P3-129 |
| the `[EVIDENCE]` label of §2 extended to a reading of a pinned library source made in a later STEP; the tag of §9.3 with its provenance | §2, §9.3 | PV6-2 | OD-P3-129 |
| §26: the process deviations recorded in STEP 3.2 before the approval of version 6; the first sentence worded as OD-P3-129 (no run of the PHASE 3 runner) | §26 | PV6-3 | OD-P3-129 |
| the rows "Version", "Written" and "Changes from version 1"; the §27.2 introduction and item 35 for version 6, item 35 with its source | document control, §27.2 | PV6-11 | OD-P3-129 |
| the LightGBM `data_random_seed=42` as a fixed setting and a seeded component; `subsample_for_bin` written out; the LightGBM sentence of §17.2 | §9.6, §10.5, §17.2 | — | OD-P3-131 |
| slot S8: the tolerance 1e-15 for every model, with the checks setting S-i ran stated and the U against U re-run of the timing run as a condition; the random forest's prediction with one thread | §10.3, §17.2, §17.3, §19.6, §23, §25 | PV7-1, PV7-7, PV7-16 | OD-P3-131 |
| LightGBM `min_child_samples` described as a leaf count estimated from the hessians; the status of UD-60 | §10.6, §25 | — | OD-P3-131 |
| the provenance of the two LightGBM `[EVIDENCE]` tags: the C++ sources of the tag, the behaviour shown by the STEP 3.2 checks, and in §10.5 the `data_random_seed` override as a source reading first tested in the STEP 3.3 code Pha | §10.5, §10.6 | PV7-2, PV7-17 | OD-P3-131 |
| the mapping of UD-50 to the behaviour of optuna 5.0.0; the start-up share of §10.7 | §10.7, §11, §25 | — | OD-P3-131 |
| §9.6: the STEP 3.2 result for LR and LR + WOE in place of "to be confirmed in STEP 3.2" | §9.6 | PV7-5 | OD-P3-131 |
| a non-empty storage check among the stops of the timing run | §19.13 | S32b-1 | OD-P3-131 |
| the clip of slot S4 before the binary classification; the gate report, the report after stage 2 and that of the U scoring run | §6.2, §6.4, §19.5 | S32b-4, PV7-8 | OD-P3-131 |
| the STEP 3.2 neutrality result of the UD-63 cases and the stop on cases 2 and 3 | §6.2, §19.13, §25 | — | OD-P3-128, OD-P3-131 |
| an S8 check that does not behave as expected after version 7 BLOCKED before the next run of the PHASE 3 runner | §17.2 | — | OD-P3-131 |
| every comparison that uses a result held under DEC-060 held; a flagged result of U, X, A, B or C held; the status of UD-69 | §14, §18.3, §25 | N-09, PV7-3 | OD-P3-131 |
| peak memory, times and rounds published only as bands, ratios and integers, the band edges in the STEP 3.3 contract; the run manifest and the timing records in committed evidence only by SHA-256 or in those forms, with no absolute Development count, and §21.1 pointing to §22; the S1 values written as values; the status of UD-70 | §19.5, §19.12, §21.1, §22, §25 | N-10, PV7-4, PV7-10, PV7-19 | OD-P3-131 |
| UD-71 left open, with its deadline and the row that decides it | §25 | PV7-6 | OD-P3-131 |
| UD-58 and §21.5: the importance APIs and the column names checked in STEP 3.2 | §21.5, §25 | PV7-12 | OD-P3-131 |
| §26: the process deviations of STEP 3.2 after the approval of version 6, in the words of the contract rows and with OD32-34, and those up to the approval of version 7, ER-1 as its record states it | §26 | PV7-11, PV7-18 | OD-P3-131 |
| the rows "Version", "Written" and "Changes from version 1"; the §27.2 introduction, the statuses of items 6, 25 and 35, the kinds of items 39 and 42, and items 36 to 49 for version 7 | document control, §27.2 | PV7-9 | OD-P3-131 |
| line breaks of two paragraphs | §6.2, §26 | PV7-13 | OD-P3-131 |
| slot S1 filled: n_m and W_m of each model, the rule that sets them and the limitations of the STEP 3.4 studies recorded in advance; the status of S1 and of UD-13 | §19.12, §23, §25 | — | OD-P3-139 |
| §26: the statement limited to the time up to the approval of version 7; the process deviations of STEP 3.3 recorded in the STEP 3.3 records and checked in the next protocol version | §26 | — | OD-P3-139 |
| the statuses of §27.2 items 6, 25 and 36 to 49 after the approval of version 7 | §27.2 | — | OD-P3-132, OD-P3-139 |
| the rows "Version", "Written" and "Changes from version 1" for version 8 | document control | — | OD-P3-139 |
| the scoring of the objective inside a study by the parent in memory; the two tuning approval tokens and their checks; the scoring of the tuned main run by the scorer after its comparison with the best trial | §11, §11.1, §11.2, §21.4 | — | OD-P3-146 |
| the out-of-fold file of each complete trial kept; the comparison of T with the best trial BLOCKED on a missing vector or hashes only | §17.6, §21.2, §21.4 | N-05 | OD-P3-146 |
| the A2 values of a string predictor; A2 constraint (3) when K exceeds the eligible count | §21.5 | — | OD-P3-146 |
| §26: the process deviations of STEP 3.3 that the rows of its contract record, under any code or with the word and no code, and those after AG-4 of STEP 3.3 up to the approval of this version; question OD33-160 recorded as an open item of the Owner (OD33-341) | §26 | — | OD-P3-146 |
| the rows "Version", "Written" and "Changes from version 1"; the §27.2 introduction and items 50 to 55 for version 9 | document control, §27.2 | — | OD-P3-146 |
| the configuration-run token and its checks; the configuration-run token kept apart from the other tokens; the heading of §11 | §11, §11.1, §11.3 | PV10-5, PV10-9 | OD-P3-157 |
| the configuration runs not scored in memory; the OS and US re-run comparison before scoring; the scoring by a separate command; the manifest fields and the scores file of a configuration run | §11.3, §21.4 | PV10-6 | OD-P3-157 |
| the record of `dec060_status` of a scored configuration in its scores file | §18.3, §21.4 | S34b-3 | OD34-36, OD-P3-157 |
| §26: the process deviations of STEP 3.4; the event of OD33-341; question OD33-160 in the Owner's sentence | §26 | PV10-1, PV10-2, PV10-8, PV10-11, PV10-12 | OD-P3-157 |
| the rows "Version", "Written" and "Changes from version 1"; the §27.2 introduction, the statuses of items 50 to 55 and items 56 to 58 for version 10; the review prefixes of §28 | document control, §27.2, §28 | PV10-7 | OD-P3-157 |
| the refit token of STEP 3.8 and its checks, the source-run, parameter and carried-list steps and the carried-list record; the refit token kept apart from the other tokens; the heading of §11 | §11, §11.1, §11.4 | PV11-4, PV11-10, PV11-11, PV11-17, PV11-22 | OD-P3-170 |
| the refit run: one refit job and its re-run, the in-memory comparison under the rule of OD-P3-51, the rounds and their descriptions from the source run, the leaf share of the refit fit, the stop on a predictor of the LR branch in UD-63 case 2 or case 3, the manifest fields; A1 and A2 not written by a refit run | §11.4, §17.6, §21.4, §21.5 | PV11-3, PV11-10, PV11-25, PV11-30 | OD-P3-170 |
| the tolerance of the refit re-runs (UD-47) and the registration of UD-58 with its inputs, importance, predictor set, tie rule and reported form; their statuses | §17.6, §20, §25 | PV11-1, PV11-7, PV11-12, PV11-14, PV11-15, PV11-21 | OD-P3-170 |
| the definitions of the rankings and fold stability and the contents of the STEP 3.7 comparison results; the STEP 3.7 commands without a token and the controls that replace it, with the two pin files and the reading of §21.1 for their outputs; the statistics of §20 not metrics of §13 | §20, §21.1 | PV11-2, PV11-8, PV11-11, PV11-12, PV11-13, PV11-14, PV11-20, PV11-24 | OD-P3-170 |
| the rows "Version", "Written" and "Changes from version 1"; the review prefixes of §28; N-07 (ii) of the review of version 1, addressed by the registration of UD-58, in §27.1, and dropped from the "Not changed" list of §28 | document control, §27.1, §28 | PV11-16, PV11-18, PV11-26, PV11-27 | OD-P3-170 |
| §26: the process deviations of STEP 3.5 and STEP 3.6; §27.2: the introduction, the statuses of items 56 to 58 and items 59 to 65 for version 11 | §26, §27.2 | PV11-6, PV11-19, PV11-23, PV11-26, PV11-27 | OD-P3-170 |

Not changed: F-03 (recorded in the decision record, OD-P3-99); N-13 (informational);
R-02 and R-03 (settled in the decision record, OD-P3-101);
S-02 (the approval row cites the report by line count and SHA-256, OD-P3-102); T-02 and T-03 (readings recorded in
OD-P3-104). No other section changed.
