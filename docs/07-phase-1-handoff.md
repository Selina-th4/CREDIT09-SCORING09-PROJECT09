# STEP 1.8 — PHASE 1 Handoff

> **DESCRIPTIVE ONLY — NON-PARAMETER.** Handoff package of PHASE 1 for PHASE 2. Contract `plans/260925-roadmap-phase-0-10/execution-contract-step-1-8.md` · plan `plans/260925-roadmap-phase-0-10/execution-plan-step-1-8.md` · build date `2026-09-30` · hierarchy PHASE → STEP → PHA.

## 1. Scope and boundaries

- STEP 1.8 creates, reads, writes, or consults no split/Holdout artifact. No split is created, no Holdout is opened, no split or Holdout artifact is consulted, and no target-conditioned operation occurs.
- No label-column read, no target statistic, no bad rate, AUC, Gini, IV, WOE or MI; no feature engineering, feature selection, preprocessing, imputation or encoding; no model training, tuning, calibration or SHAP; no N2; no leakage threshold and no resolution of the threshold discrepancy; no leakage verdict and no KEEP, DROP, SAFE or UNSAFE decision; no business-importance ranking.
- Historical and governance conflicts are preserved and surfaced. No conflict is resolved implicitly. Any governance resolution requires an explicit Owner decision.
- Every STEP 1.8 number is descriptive context only; no number here is a preprocessing parameter.

Execution contract: [execution-contract-step-1-8.md](../plans/260925-roadmap-phase-0-10/execution-contract-step-1-8.md) · execution plan: [execution-plan-step-1-8.md](../plans/260925-roadmap-phase-0-10/execution-plan-step-1-8.md).

## 2. Erratum — STEP 1.3 customer coverage

**The historical STEP 1.3 K8 definition was incorrect.**

Cause: `scripts/khao_sat_bureau.py:137-138` at commit `0cb5627` — K8a counts the distinct SK_ID_CURR of bureau and K8b the distinct SK_ID_CURR reached from bureau_balance; neither intersects application_train.

| Quantity | Historical record (definition incorrect) | NEW replacement | Derived cross-check |
|---|---|---|---|
| bureau customer coverage | 305,811 (B_K8a_HIST) | 263,491 (M-1), ratio 85.6851% (DV-1) | X-1 = `B_K3 - B_K6b` = 263,491, equal to M-1 |
| bureau_balance customer coverage | 134,542 (B_K8b_HIST) | 92,231 (M-2), ratio 29.9927% (DV-2) | X-6 = `M-2.R - B_K8b_HIST` = 0 |

The historical K8b value equals the size of the structural route before the intersection (M-2.R = 134,542); the NEW M-2 intersects it with the application customers (M-2.R_minus_U = 42,311 route customers are absent from application_train).

No historical STEP 1.3 file was changed: `docs/02-khao-sat-bureau.md`, `docs/evidence/02-khao-sat-bureau/evidence.json`, `docs/evidence/02-khao-sat-bureau/figures/11-coverage.png`, `scripts/khao_sat_bureau.py`.

## 3. Dictionary reconciliation

`HomeCredit_columns_description.csv` (raw, latin-1) against `docs/tu-dien-du-lieu.md` §7, record by record.

| Check | Result | Record |
|---|---:|---|
| raw records | 219 | DR-1 |
| Markdown records | 219 | DR-1.md |
| table matches the mapped label | 219 | DR-2 |
| name fixes applied and matched | 6 | DR-3 |
| DICTIONARY_ONLY phantom records | 1 | DR-4 |
| MATCHED records | 218 | DR-4.matched |
| descriptions equal | 219 | DR-5 |
| equality needed rule (a) | 3 | DR-6 |
| Special equal | 219 | DR-7 |
| mismatches | 0 | DR-8 |

Per table: application_train.csv 122 (DR-1.APP) · bureau.csv 17 (DR-1.BUR) · bureau_balance.csv 3 (DR-1.BB) · previous_application.csv 38 (DR-1.PREV) · installments_payments.csv 8 (DR-1.INST) · POS_CASH_balance.csv 8 (DR-1.POS) · credit_card_balance.csv 23 (DR-1.CARD).

Closed normalisation set: (a) U+0085 (NEL) with any immediately adjacent whitespace becomes exactly one ASCII space; (b) Markdown \| is unescaped; (c) cell-boundary whitespace is trimmed.

Rule (a) is a narrow STEP 1.8 reconciliation rule: U+0085 (NEL) together with any immediately adjacent whitespace characters is replaced by exactly one ASCII space. It is not a whitespace-collapsing rule, it modifies no raw data and it does not modify the historical STEP 1.1 dictionary. The raw record bureau_balance.csv #144 (STATUS) contains U+0085 with adjacent whitespace; the historical STEP 1.1 artifact renders that record with the spacing already collapsed to one space; the STEP 1.1 wording did not fully describe this specific rendering behaviour; STEP 1.8 therefore adopts the narrow reconstruction rule, and this does not retroactively rewrite STEP 1.1.

Records whose equality needed rule (a): `application_{train|test}.csv #15`, `bureau_balance.csv #144`, `previous_application.csv #200`. Mismatches: none.

## 4. Coverage matrix

COVERED means that committed or NEW STEP 1.8 evidence exists and is traced; it does not mean complete or resolved.

"Important business columns" is UNDEFINED / OWNER DECISION REQUIRED and is never equated with the raw-column coverage universe.

Coverage universe: 218 (DV-3) raw columns of the seven tables.

### 4.1. `application_train.csv`

| Dimension | Status | Values | Sources | Note |
|---|---|---|---|---|
| raw integrity | COVERED | 8 (RI-1), 8 (RI-2) | `data/raw/CHECKSUMS.txt` | SHA-256 against the committed checksums |
| dictionary/semantic coverage | COVERED | 122 (DR-1.APP), 0 (DR-8) | `docs/tu-dien-du-lieu.md` | reconciled record by record |
| grain | COVERED | — | `docs/00-pham-vi-du-an.md` | section 3.1: one row is one loan application; SK_ID_CURR unique (01 F) |
| key structure | COVERED | — | `docs/evidence/01-khao-sat-application-train/evidence.json` · `F` | declared key SK_ID_CURR; unique on the declared key: True |
| cardinality | COVERED | 307,511 (ROWS_APP), 307,511 (A_N) | `docs/evidence/01-khao-sat-application-train/evidence.json` | rows and distinct keys |
| customer coverage | NOT_APPLICABLE | 307,511 (A_N) | `docs/evidence/01-khao-sat-application-train/evidence.json` | defines the customer universe U |
| relationship/structural context | NOT_APPLICABLE | — | `docs/evidence/01-khao-sat-application-train/evidence.json` | root of every customer relationship; edges are recorded on the child tables |
| temporal semantics | COVERED | 4 (DV-T.APP.A), 2 (DV-T.APP.B), 2 (DV-T.APP.C), 6 (DV-T.APP.TEMPORAL-RELATED), 108 (DV-T.APP.NOT_TEMPORAL) | `docs/evidence/05-temporal-semantics/evidence.json` · `inventory` | STEP 1.6 classification |
| anomaly observations | COVERED | 187 (G_APP) | `docs/evidence/01-khao-sat-application-train/evidence.json` | inventory items as inputs, not decisions |
| leakage evidence | COVERED | 16 (DV-L.APP) | `docs/evidence/06-leakage-evidence/evidence.json` · `constituents` | STEP 1.7 assessment units of this table; columns outside the register carry no STEP 1.7 status |
| PHASE 2 handoff implications | COVERED | — | `docs/evidence/07-phase-1-handoff/evidence.json` · `carry_forward.items` | carry-forward items: CF-365243, CF-D1, CF-D6, CF-DCL-2, CF-DCL-3, CF-DCL-4, CF-H-1.r3, CF-H-1.r4, CF-H-1.r5, CF-H-1.r7, CF-H-10.U1, CF-H-10.U2, CF-H-10.U4, CF-H-10.U5, CF-H-10.U9, CF-H-11.IDENTICAL_ROWS, CF-H-11.KEY_ROLE, CF-H-11.NO_TIMING, CF-H-11.OUTCOME_EVENTS, CF-H-11.OUTCOME_TIMING, CF-H-11.SAME_PERSON, CF-H-5.r4, CF-H-6.r4, CF-H-7.r2, CF-H-8.D4, CF-H-8.D5, CF-H-8.D7, CF-H-8.D8, CF-N2, CF-NA, CF-QUESTIONS, CF-SAME-PERSON, CF-SNE, CF-THRESHOLD |

### 4.2. `bureau.csv`

| Dimension | Status | Values | Sources | Note |
|---|---|---|---|---|
| raw integrity | COVERED | 8 (RI-1), 8 (RI-2) | `data/raw/CHECKSUMS.txt` | SHA-256 against the committed checksums |
| dictionary/semantic coverage | COVERED | 17 (DR-1.BUR), 0 (DR-8) | `docs/tu-dien-du-lieu.md` | reconciled record by record |
| grain | COVERED | — | `docs/evidence/02-khao-sat-bureau/evidence.json` | K.K1_hat.bureau: 1 dong = 1 khoan vay o to chuc tin dung khac |
| key structure | COVERED | — | `docs/evidence/02-khao-sat-bureau/evidence.json` · `bang.bureau.F` | declared key SK_ID_BUREAU; unique on the declared key: True |
| cardinality | COVERED | 1,716,428 (ROWS_BUR), 1,716,428 (B_SKB), 305,811 (B_K3) | `docs/evidence/02-khao-sat-bureau/evidence.json` | rows and distinct keys |
| customer coverage | COVERED_WITH_ERRATUM | 263,491 (M-1), 85.6851% (DV-1), 263,491 (X-1) | `docs/evidence/02-khao-sat-bureau/evidence.json` | NEW measurement; historical K8a in the erratum |
| relationship/structural context | COVERED | 42,320 (B_K6b), 263,491 (M-1) | `docs/evidence/02-khao-sat-bureau/evidence.json` | bureau to application_train |
| temporal semantics | COVERED | 3 (DV-T.BUR.A), 2 (DV-T.BUR.B), 0 (DV-T.BUR.C), 0 (DV-T.BUR.TEMPORAL-RELATED), 12 (DV-T.BUR.NOT_TEMPORAL) | `docs/evidence/05-temporal-semantics/evidence.json` · `inventory` | STEP 1.6 classification |
| anomaly observations | COVERED | 47 (G_BUR) | `docs/evidence/02-khao-sat-bureau/evidence.json` | inventory items as inputs, not decisions |
| leakage evidence | COVERED | 9 (DV-L.BUR) | `docs/evidence/06-leakage-evidence/evidence.json` · `constituents` | STEP 1.7 assessment units of this table; columns outside the register carry no STEP 1.7 status |
| PHASE 2 handoff implications | COVERED | — | `docs/evidence/07-phase-1-handoff/evidence.json` · `carry_forward.items` | carry-forward items: CF-365243, CF-D1, CF-D6, CF-DCL-2, CF-DCL-3, CF-DCL-4, CF-H-10.U1, CF-H-10.U2, CF-H-10.U4, CF-H-10.U5, CF-H-10.U9, CF-H-11.AS_OF_UNANCHORED, CF-H-11.CONTRADICTED_DAYS, CF-H-11.KEY_ROLE, CF-H-11.NO_TIMING, CF-H-11.OUTCOME_EVENTS, CF-H-11.OUTCOME_TIMING, CF-H-11.ZERO_NOT_DEFINED, CF-H-2.r3, CF-H-2.r4, CF-H-2.r5, CF-H-2.r6, CF-H-2.r8, CF-H-5.r4, CF-H-6.r4, CF-H-7.r2, CF-H-8.D2, CF-H-8.D3, CF-H-8.D4, CF-H-8.D5, CF-N2, CF-NA, CF-QUESTIONS, CF-SAME-PERSON, CF-SNE, CF-THRESHOLD |

### 4.3. `bureau_balance.csv`

| Dimension | Status | Values | Sources | Note |
|---|---|---|---|---|
| raw integrity | COVERED | 8 (RI-1), 8 (RI-2) | `data/raw/CHECKSUMS.txt` | SHA-256 against the committed checksums |
| dictionary/semantic coverage | COVERED | 3 (DR-1.BB), 0 (DR-8) | `docs/tu-dien-du-lieu.md` | reconciled record by record |
| grain | COVERED | — | `docs/evidence/02-khao-sat-bureau/evidence.json` | K.K1_hat.bureau_balance: 1 dong = 1 thang cua 1 khoan vay |
| key structure | COVERED | — | `docs/evidence/02-khao-sat-bureau/evidence.json` · `bang.bureau_balance.F` | declared key SK_ID_BUREAU, MONTHS_BALANCE; unique on the declared key: True |
| cardinality | COVERED | 27,299,925 (ROWS_BB), 817,395 (BB_SKB) | `docs/evidence/02-khao-sat-bureau/evidence.json` | rows and distinct keys |
| customer coverage | COVERED_WITH_ERRATUM | 92,231 (M-2), 29.9927% (DV-2), 0 (X-6) | `docs/evidence/02-khao-sat-bureau/evidence.json` | NEW measurement; historical K8b in the erratum |
| relationship/structural context | COVERED | 43,041 (B_K6a), 942,074 (B_K7a), 92,231 (M-2) | `docs/evidence/02-khao-sat-bureau/evidence.json` | bureau_balance to bureau, then to application_train |
| temporal semantics | COVERED | 1 (DV-T.BB.A), 0 (DV-T.BB.B), 0 (DV-T.BB.C), 1 (DV-T.BB.TEMPORAL-RELATED), 1 (DV-T.BB.NOT_TEMPORAL) | `docs/evidence/05-temporal-semantics/evidence.json` · `inventory` | STEP 1.6 classification |
| anomaly observations | COVERED | 3 (G_BB) | `docs/evidence/02-khao-sat-bureau/evidence.json` | inventory items as inputs, not decisions |
| leakage evidence | COVERED | 1 (DV-L.BB) | `docs/evidence/06-leakage-evidence/evidence.json` · `constituents` | STEP 1.7 assessment units of this table; columns outside the register carry no STEP 1.7 status |
| PHASE 2 handoff implications | COVERED | — | `docs/evidence/07-phase-1-handoff/evidence.json` · `carry_forward.items` | carry-forward items: CF-365243, CF-D1, CF-D6, CF-DCL-2, CF-DCL-3, CF-DCL-4, CF-H-10.U1, CF-H-10.U2, CF-H-10.U4, CF-H-10.U5, CF-H-10.U9, CF-H-11.CONTRADICTED_MONTHS, CF-H-11.OUTCOME_TIMING, CF-H-2.r3, CF-H-2.r4, CF-H-2.r5, CF-H-2.r6, CF-H-2.r8, CF-H-5.r4, CF-H-6.r4, CF-H-7.r2, CF-H-8.D4, CF-H-8.D5, CF-N2, CF-NA, CF-QUESTIONS, CF-SAME-PERSON, CF-SNE, CF-THRESHOLD |

### 4.4. `previous_application.csv`

| Dimension | Status | Values | Sources | Note |
|---|---|---|---|---|
| raw integrity | COVERED | 8 (RI-1), 8 (RI-2) | `data/raw/CHECKSUMS.txt` | SHA-256 against the committed checksums |
| dictionary/semantic coverage | COVERED | 38 (DR-1.PREV), 0 (DR-8) | `docs/tu-dien-du-lieu.md` | reconciled record by record |
| grain | COVERED | — | `docs/evidence/03-khao-sat-previous/evidence.json` | K.K1_hat.previous_application: 1 dong = 1 ho so vay truoc do |
| key structure | COVERED | — | `docs/evidence/03-khao-sat-previous/evidence.json` · `bang.previous_application.F` | declared key SK_ID_CURR, SK_ID_PREV; unique on the declared key: True |
| cardinality | COVERED | 1,670,214 (ROWS_PREV), 1,670,214 (PV_K3), 338,857 (P_K3) | `docs/evidence/03-khao-sat-previous/evidence.json` | rows and distinct keys |
| customer coverage | COVERED | 291,057 (P_K8), 94.6493% (P_K8_RATIO), 291,057 (X-2) | `docs/evidence/03-khao-sat-previous/evidence.json` | REUSED; definition validated by X-2 |
| relationship/structural context | COVERED | 47,800 (P_K6b), 711,309 (P_K7a), 1,670,214 (PV_K3) | `docs/evidence/03-khao-sat-previous/evidence.json` | previous_application to application_train |
| temporal semantics | COVERED | 6 (DV-T.PREV.A), 1 (DV-T.PREV.B), 2 (DV-T.PREV.C), 2 (DV-T.PREV.TEMPORAL-RELATED), 27 (DV-T.PREV.NOT_TEMPORAL) | `docs/evidence/05-temporal-semantics/evidence.json` · `inventory` | STEP 1.6 classification |
| anomaly observations | COVERED | 151 (G_PREV) | `docs/evidence/03-khao-sat-previous/evidence.json` | inventory items as inputs, not decisions |
| leakage evidence | COVERED | 10 (DV-L.PREV) | `docs/evidence/06-leakage-evidence/evidence.json` · `constituents` | STEP 1.7 assessment units of this table; columns outside the register carry no STEP 1.7 status |
| PHASE 2 handoff implications | COVERED | — | `docs/evidence/07-phase-1-handoff/evidence.json` · `carry_forward.items` | carry-forward items: CF-365243, CF-D1, CF-D6, CF-DCL-2, CF-DCL-3, CF-DCL-4, CF-H-10.U1, CF-H-10.U2, CF-H-10.U4, CF-H-10.U5, CF-H-10.U9, CF-H-11.EVENT_UNRESOLVED, CF-H-11.KEY_ROLE, CF-H-11.NO_TIMING, CF-H-11.OUTCOME_TIMING, CF-H-11.SCHEDULED_NO_AS_OF, CF-H-11.ZERO_NOT_DEFINED, CF-H-3.r1, CF-H-3.r3, CF-H-3.r4, CF-H-3.r5, CF-H-3.r6, CF-H-3.r8, CF-H-5.r4, CF-H-6.r4, CF-H-7.r2, CF-H-8.D4, CF-H-8.D5, CF-M-3, CF-M-4, CF-N2, CF-NA, CF-QUESTIONS, CF-SAME-PERSON, CF-THRESHOLD |

### 4.5. `installments_payments.csv`

| Dimension | Status | Values | Sources | Note |
|---|---|---|---|---|
| raw integrity | COVERED | 8 (RI-1), 8 (RI-2) | `data/raw/CHECKSUMS.txt` | SHA-256 against the committed checksums |
| dictionary/semantic coverage | COVERED | 8 (DR-1.INST), 0 (DR-8) | `docs/tu-dien-du-lieu.md` | reconciled record by record |
| grain | COVERED | — | `docs/evidence/03-khao-sat-previous/evidence.json` | K.K1_hat.installments_payments: 1 dong = 1 ban ghi du lieu thanh toan theo cau truc quan sat duoc |
| key structure | COVERED | — | `docs/evidence/03-khao-sat-previous/evidence.json` · `bang.installments_payments.F` | declared key SK_ID_CURR, SK_ID_PREV; unique on the declared key: False |
| cardinality | COVERED | 13,605,401 (ROWS_INST), 997,752 (I_PREV_K3), 339,587 (I_K3) | `docs/evidence/03-khao-sat-previous/evidence.json` | rows and distinct keys |
| customer coverage | COVERED | 291,643 (I_K8), 94.8399% (I_K8_RATIO), 291,643 (X-3) | `docs/evidence/03-khao-sat-previous/evidence.json` | REUSED; definition validated by X-3 |
| relationship/structural context | COVERED | 47,944 (I_K6b), 38,847 (I_K6a), 0 (I_K9_MISMATCH) | `docs/evidence/03-khao-sat-previous/evidence.json` | installments_payments to previous_application and application_train |
| temporal semantics | COVERED | 2 (DV-T.INST.A), 0 (DV-T.INST.B), 0 (DV-T.INST.C), 2 (DV-T.INST.TEMPORAL-RELATED), 4 (DV-T.INST.NOT_TEMPORAL) | `docs/evidence/05-temporal-semantics/evidence.json` · `inventory` | STEP 1.6 classification |
| anomaly observations | COVERED | 6 (G_INST) | `docs/evidence/03-khao-sat-previous/evidence.json` | inventory items as inputs, not decisions |
| leakage evidence | COVERED | 2 (DV-L.INST) | `docs/evidence/06-leakage-evidence/evidence.json` · `constituents` | STEP 1.7 assessment units of this table; columns outside the register carry no STEP 1.7 status |
| PHASE 2 handoff implications | COVERED | — | `docs/evidence/07-phase-1-handoff/evidence.json` · `carry_forward.items` | carry-forward items: CF-365243, CF-D1, CF-D6, CF-DCL-2, CF-DCL-3, CF-DCL-4, CF-H-10.U1, CF-H-10.U2, CF-H-10.U4, CF-H-10.U5, CF-H-10.U9, CF-H-11.OUTCOME_TIMING, CF-H-11.REALIZED_ONE_SIDE, CF-H-11.SCHEDULED_NO_AS_OF, CF-H-3.r1, CF-H-3.r3, CF-H-3.r4, CF-H-3.r5, CF-H-3.r6, CF-H-3.r8, CF-H-5.r4, CF-H-6.r4, CF-H-7.r2, CF-H-8.D4, CF-H-8.D5, CF-N2, CF-NA, CF-QUESTIONS, CF-SAME-PERSON, CF-THRESHOLD |

### 4.6. `POS_CASH_balance.csv`

| Dimension | Status | Values | Sources | Note |
|---|---|---|---|---|
| raw integrity | COVERED | 8 (RI-1), 8 (RI-2) | `data/raw/CHECKSUMS.txt` | SHA-256 against the committed checksums |
| dictionary/semantic coverage | COVERED | 8 (DR-1.POS), 0 (DR-8) | `docs/tu-dien-du-lieu.md` | reconciled record by record |
| grain | COVERED | — | `docs/evidence/04-khao-sat-pos-card/evidence.json` | K.K1_hat.POS_CASH_balance: 1 dong = 1 ban ghi MONTHS_BALANCE thuoc mot SK_ID_PREV |
| key structure | COVERED | — | `docs/evidence/04-khao-sat-pos-card/evidence.json` · `bang.POS_CASH_balance.F` | declared key SK_ID_CURR, SK_ID_PREV; unique on the declared key: False |
| cardinality | COVERED | 10,001,358 (ROWS_POS), 936,325 (PC_PREV_K3), 337,252 (PC_K3) | `docs/evidence/04-khao-sat-pos-card/evidence.json` | rows and distinct keys |
| customer coverage | COVERED | 289,444 (PC_K8), 94.1248% (PC_K8_RATIO), 289,444 (X-4) | `docs/evidence/04-khao-sat-pos-card/evidence.json` | REUSED; definition validated by X-4 |
| relationship/structural context | COVERED | 47,808 (PC_K6), 0 (PC_CC_PREV_BOTH), 37,422 (M-3), 898,903 (M-3.matched), 0 (M-5) | `docs/evidence/04-khao-sat-pos-card/evidence.json` | POS_CASH_balance to application_train and to previous_application |
| temporal semantics | COVERED | 1 (DV-T.POS.A), 3 (DV-T.POS.B), 0 (DV-T.POS.C), 1 (DV-T.POS.TEMPORAL-RELATED), 3 (DV-T.POS.NOT_TEMPORAL) | `docs/evidence/05-temporal-semantics/evidence.json` · `inventory` | STEP 1.6 classification |
| anomaly observations | COVERED | 16 (G_POS) | `docs/evidence/04-khao-sat-pos-card/evidence.json` | inventory items as inputs, not decisions |
| leakage evidence | COVERED | 1 (DV-L.POS) | `docs/evidence/06-leakage-evidence/evidence.json` · `constituents` | STEP 1.7 assessment units of this table; columns outside the register carry no STEP 1.7 status |
| PHASE 2 handoff implications | COVERED | — | `docs/evidence/07-phase-1-handoff/evidence.json` · `carry_forward.items` | carry-forward items: CF-365243, CF-D1, CF-D6, CF-DCL-2, CF-DCL-3, CF-DCL-4, CF-H-10.U1, CF-H-10.U2, CF-H-10.U4, CF-H-10.U5, CF-H-10.U9, CF-H-11.OUTCOME_TIMING, CF-H-4.r1, CF-H-4.r2, CF-H-4.r3, CF-H-4.r5, CF-H-4.r6, CF-H-4.r7, CF-H-4.r8, CF-H-5.r4, CF-H-6.r4, CF-H-7.r2, CF-H-8.D4, CF-H-8.D5, CF-M-3, CF-N2, CF-NA, CF-QUESTIONS, CF-SAME-PERSON, CF-THRESHOLD |

### 4.7. `credit_card_balance.csv`

| Dimension | Status | Values | Sources | Note |
|---|---|---|---|---|
| raw integrity | COVERED | 8 (RI-1), 8 (RI-2) | `data/raw/CHECKSUMS.txt` | SHA-256 against the committed checksums |
| dictionary/semantic coverage | COVERED | 23 (DR-1.CARD), 0 (DR-8) | `docs/tu-dien-du-lieu.md` | reconciled record by record |
| grain | COVERED | — | `docs/evidence/04-khao-sat-pos-card/evidence.json` | K.K1_hat.credit_card_balance: 1 dong = 1 ban ghi MONTHS_BALANCE thuoc mot SK_ID_PREV |
| key structure | COVERED | — | `docs/evidence/04-khao-sat-pos-card/evidence.json` · `bang.credit_card_balance.F` | declared key SK_ID_CURR, SK_ID_PREV; unique on the declared key: False |
| cardinality | COVERED | 3,840,312 (ROWS_CARD), 104,307 (CC_PREV_K3), 103,558 (CC_K3) | `docs/evidence/04-khao-sat-pos-card/evidence.json` | rows and distinct keys |
| customer coverage | COVERED | 86,905 (CC_K8), 28.2608% (CC_K8_RATIO), 86,905 (X-5) | `docs/evidence/04-khao-sat-pos-card/evidence.json` | REUSED; definition validated by X-5 |
| relationship/structural context | COVERED | 16,653 (CC_K6), 100,458 (PC_CC_CURR_BOTH), 11,372 (M-4), 92,935 (M-4.matched), 0 (M-6) | `docs/evidence/04-khao-sat-pos-card/evidence.json` | credit_card_balance to application_train and to previous_application |
| temporal semantics | COVERED | 1 (DV-T.CARD.A), 2 (DV-T.CARD.B), 0 (DV-T.CARD.C), 1 (DV-T.CARD.TEMPORAL-RELATED), 19 (DV-T.CARD.NOT_TEMPORAL) | `docs/evidence/05-temporal-semantics/evidence.json` · `inventory` | STEP 1.6 classification |
| anomaly observations | COVERED | 44 (G_CARD), 6 (G_CARD_NEG) | `docs/evidence/04-khao-sat-pos-card/evidence.json` | inventory items as inputs, not decisions |
| leakage evidence | COVERED | 1 (DV-L.CARD) | `docs/evidence/06-leakage-evidence/evidence.json` · `constituents` | STEP 1.7 assessment units of this table; columns outside the register carry no STEP 1.7 status |
| PHASE 2 handoff implications | COVERED | — | `docs/evidence/07-phase-1-handoff/evidence.json` · `carry_forward.items` | carry-forward items: CF-365243, CF-D1, CF-D6, CF-DCL-2, CF-DCL-3, CF-DCL-4, CF-H-10.U1, CF-H-10.U2, CF-H-10.U4, CF-H-10.U5, CF-H-10.U9, CF-H-11.OUTCOME_TIMING, CF-H-11.PER_TABLE_NO_POINT, CF-H-4.r1, CF-H-4.r2, CF-H-4.r3, CF-H-4.r5, CF-H-4.r6, CF-H-4.r7, CF-H-4.r8, CF-H-5.r4, CF-H-6.r4, CF-H-7.r2, CF-H-8.D4, CF-H-8.D5, CF-M-4, CF-N2, CF-NA, CF-QUESTIONS, CF-SAME-PERSON, CF-THRESHOLD |

## 5. Relationship/key audit

| Edge | Values | Class |
|---|---|---|
| bureau_balance -> bureau | 43,041 (B_K6a), 942,074 (B_K7a) | REUSED |
| bureau -> application_train | 42,320 (B_K6b), 263,491 (M-1) | REUSED; NEW |
| bureau_balance -> bureau -> application_train | 92,231 (M-2), 0 (X-6) | NEW |
| previous_application -> application_train | 47,800 (P_K6b), 291,057 (P_K8) | REUSED |
| installments_payments -> previous_application | 38,847 (I_K6a), 0 (I_K9_MISMATCH) | REUSED |
| installments_payments -> application_train | 47,944 (I_K6b), 291,643 (I_K8) | REUSED |
| POS_CASH_balance -> application_train | 47,808 (PC_K6), 289,444 (PC_K8) | REUSED |
| credit_card_balance -> application_train | 16,653 (CC_K6), 86,905 (CC_K8) | REUSED |
| POS_CASH_balance <-> credit_card_balance | 0 (PC_CC_PREV_BOTH), 100,458 (PC_CC_CURR_BOTH) | REUSED |
| POS_CASH_balance -> previous_application | 936,325 (P-2.pairs), 37,422 (M-3), 898,903 (M-3.matched), 0 (M-5) | NEW |
| credit_card_balance -> previous_application | 104,307 (P-3.pairs), 11,372 (M-4), 92,935 (M-4.matched), 0 (M-6) | NEW |

Preconditions: P-1 1,670,214 (P-1.rows) rows and 1,670,214 (P-1.distinct) SK_ID_PREV of previous_application; P-2 936,325 (P-2.pairs) pairs and 936,325 (P-2.distinct) SK_ID_PREV of POS_CASH_balance; P-3 104,307 (P-3.pairs) pairs and 104,307 (P-3.distinct) SK_ID_PREV of credit_card_balance.

Structural results: M-3 37,422 and M-4 11,372 SK_ID_PREV absent from previous_application; M-5 0 of 898,903 and M-6 0 of 92,935 matched SK_ID_PREV with a different SK_ID_CURR.

A non-zero M-3/M-4 is a structural unmatched-key finding only. It does not establish data corruption, semantic error, leakage, invalid data, feature rejection, DROP, SAFE or UNSAFE.

M-5/M-6 measure structural key consistency only. A non-zero mismatch count is a structural finding. It does not by itself establish semantic error, data corruption, leakage, or feature rejection.

NEW operations — keys only, no merge:

| Operation | Source grain | Target grain | Join key | Purpose | Expected cardinality | Output purpose | Carried columns |
|---|---|---|---|---|---|---|---|
| M-1 | ENTITY - bureau | CUSTOMER - application_train | SK_ID_CURR | coverage | N:1 | count distinct SK_ID_CURR present in both | SK_ID_CURR |
| M-2 | MONTH PANEL - bureau_balance | CUSTOMER - application_train | SK_ID_BUREAU -> bureau -> SK_ID_CURR | coverage | N:1, then N:1 | count distinct SK_ID_CURR reached | SK_ID_BUREAU, SK_ID_CURR |
| M-3, M-5 | MONTH PANEL - POS_CASH_balance | ENTITY - previous_application | SK_ID_PREV | key_relationship | N:1 | count absent SK_ID_PREV and SK_ID_CURR mismatches | SK_ID_PREV, SK_ID_CURR |
| M-4, M-6 | MONTH PANEL - credit_card_balance | ENTITY - previous_application | SK_ID_PREV | key_relationship | N:1 | count absent SK_ID_PREV and SK_ID_CURR mismatches | SK_ID_PREV, SK_ID_CURR |

## 6. Provenance register

Three classes only: REUSED, NEW, DERIVED CALCULATION. A derived formula references operand IDs; the number shown is its evaluated result.

### REUSED

| ID | Value | Source | Definition | PHASE 2 |
|---|---:|---|---|---|
| A_N | 307,511 | `docs/evidence/01-khao-sat-application-train/evidence.json` · `cd91980` · `F.id_phan_biet` | distinct SK_ID_CURR of application_train | DESCRIPTIVE_CONTEXT_ONLY |
| BB_SKB | 817,395 | `docs/evidence/02-khao-sat-bureau/evidence.json` · `0cb5627` · `K.K3_cardinality."bureau_balance.SK_ID_BUREAU_phan_biet"` | distinct SK_ID_BUREAU of bureau_balance | DESCRIPTIVE_CONTEXT_ONLY |
| B_K3 | 305,811 | `docs/evidence/02-khao-sat-bureau/evidence.json` · `0cb5627` · `K.K3_cardinality."bureau.SK_ID_CURR_phan_biet"` | distinct SK_ID_CURR of bureau | DESCRIPTIVE_CONTEXT_ONLY |
| B_K6a | 43,041 | `docs/evidence/02-khao-sat-bureau/evidence.json` · `0cb5627` · `K.K6a_mo_coi_bureau_balance_khong_co_o_bureau` | distinct SK_ID_BUREAU of bureau_balance absent from bureau | DESCRIPTIVE_CONTEXT_ONLY |
| B_K6b | 42,320 | `docs/evidence/02-khao-sat-bureau/evidence.json` · `0cb5627` · `K.K6b_mo_coi_bureau_khong_co_o_application_train` | distinct SK_ID_CURR of bureau absent from application_train | DESCRIPTIVE_CONTEXT_ONLY |
| B_K7a | 942,074 | `docs/evidence/02-khao-sat-bureau/evidence.json` · `0cb5627` · `K.K7a_bureau_khong_co_thang_nao` | distinct SK_ID_BUREAU of bureau without any month | DESCRIPTIVE_CONTEXT_ONLY |
| B_K8a_HIST | 305,811 | `docs/evidence/02-khao-sat-bureau/evidence.json` · `0cb5627` · `K.K8_do_phu.K8a_truc_tiep_bureau` | historical K8a; code-level definition: distinct SK_ID_CURR of bureau, no intersection with application_train (scripts/khao_sat_bureau.py:138) | NOT_REUSABLE |
| B_K8b_HIST | 134,542 | `docs/evidence/02-khao-sat-bureau/evidence.json` · `0cb5627` · `K.K8_do_phu.K8b_gian_tiep_bureau_balance_qua_bureau` | historical K8b; code-level definition: distinct SK_ID_CURR of bureau rows whose SK_ID_BUREAU occurs in bureau_balance (scripts/khao_sat_bureau.py:134-137) | NOT_REUSABLE |
| B_SKB | 1,716,428 | `docs/evidence/02-khao-sat-bureau/evidence.json` · `0cb5627` · `K.K3_cardinality."bureau.SK_ID_BUREAU_phan_biet"` | distinct SK_ID_BUREAU of bureau | DESCRIPTIVE_CONTEXT_ONLY |
| CC_K3 | 103,558 | `docs/evidence/04-khao-sat-pos-card/evidence.json` · `e851ba7` · `K.K3_cardinality."credit_card_balance.SK_ID_CURR_phan_biet"` | distinct SK_ID_CURR of credit_card_balance | DESCRIPTIVE_CONTEXT_ONLY |
| CC_K6 | 16,653 | `docs/evidence/04-khao-sat-pos-card/evidence.json` · `e851ba7` · `K.K6_mo_coi_khach.credit_card_balance_khong_co_o_application_train` | distinct SK_ID_CURR of credit_card_balance absent from application_train | DESCRIPTIVE_CONTEXT_ONLY |
| CC_K8 | 86,905 | `docs/evidence/04-khao-sat-pos-card/evidence.json` · `e851ba7` · `K.K8_do_phu.K8b_credit_card_balance` | application_train customers present in credit_card_balance (scripts/khao_sat_pos_card.py:468) | DESCRIPTIVE_CONTEXT_ONLY |
| CC_K8_RATIO | 28.2608% | `docs/evidence/04-khao-sat-pos-card/evidence.json` · `e851ba7` · `K.K8_do_phu.K8b_ty_le` | CC_K8 over the application_train customers | DESCRIPTIVE_CONTEXT_ONLY |
| CC_PAIRS | 104,307 | `docs/evidence/04-khao-sat-pos-card/evidence.json` · `e851ba7` · `bang.credit_card_balance.F.so_to_hop_khoa_phan_biet` | distinct (SK_ID_CURR, SK_ID_PREV) pairs of credit_card_balance | DESCRIPTIVE_CONTEXT_ONLY |
| CC_PREV_K3 | 104,307 | `docs/evidence/04-khao-sat-pos-card/evidence.json` · `e851ba7` · `K.K3_cardinality."credit_card_balance.SK_ID_PREV_phan_biet"` | distinct SK_ID_PREV of credit_card_balance | DESCRIPTIVE_CONTEXT_ONLY |
| E05_INVENTORY | list · sha256 `0c606f9895cb7ef1` | `docs/evidence/05-temporal-semantics/evidence.json` · `224c3c6` · `inventory` | the STEP 1.6 classification of the dictionary entries | DESCRIPTIVE_CONTEXT_ONLY |
| E06_ASSESSMENTS | list · sha256 `fc324ddd718ec1e1` | `docs/evidence/06-leakage-evidence/evidence.json` · `1b5a8c5` · `assessments` | the STEP 1.7 dimension assessments | DESCRIPTIVE_CONTEXT_ONLY |
| E06_CONSTITUENTS | list · sha256 `d947bf9b4dafcffe` | `docs/evidence/06-leakage-evidence/evidence.json` · `1b5a8c5` · `constituents` | the STEP 1.7 assessment units | DESCRIPTIVE_CONTEXT_ONLY |
| E06_SUMMARIES | list · sha256 `270c626e327c9ea4` | `docs/evidence/06-leakage-evidence/evidence.json` · `1b5a8c5` · `candidate_summaries` | the STEP 1.7 candidate summaries | DESCRIPTIVE_CONTEXT_ONLY |
| G_APP | 187 | `docs/evidence/01-khao-sat-application-train/evidence.json` · `cd91980` · `G.so_muc` | anomaly inventory items of application_train.csv | DESCRIPTIVE_CONTEXT_ONLY |
| G_BB | 3 | `docs/evidence/02-khao-sat-bureau/evidence.json` · `0cb5627` · `bang.bureau_balance.G.so_muc` | anomaly inventory items of bureau_balance.csv | DESCRIPTIVE_CONTEXT_ONLY |
| G_BUR | 47 | `docs/evidence/02-khao-sat-bureau/evidence.json` · `0cb5627` · `bang.bureau.G.so_muc` | anomaly inventory items of bureau.csv | DESCRIPTIVE_CONTEXT_ONLY |
| G_CARD | 44 | `docs/evidence/04-khao-sat-pos-card/evidence.json` · `e851ba7` · `bang.credit_card_balance.G.so_muc` | anomaly inventory items of credit_card_balance.csv | DESCRIPTIVE_CONTEXT_ONLY |
| G_CARD_NEG | 6 | `docs/evidence/04-khao-sat-pos-card/evidence.json` · `e851ba7` · `gia_tri_am_card.so_muc` | inventory items for negative values in credit_card_balance money columns | DESCRIPTIVE_CONTEXT_ONLY |
| G_INST | 6 | `docs/evidence/03-khao-sat-previous/evidence.json` · `18e5436` · `bang.installments_payments.G.so_muc` | anomaly inventory items of installments_payments.csv | DESCRIPTIVE_CONTEXT_ONLY |
| G_POS | 16 | `docs/evidence/04-khao-sat-pos-card/evidence.json` · `e851ba7` · `bang.POS_CASH_balance.G.so_muc` | anomaly inventory items of POS_CASH_balance.csv | DESCRIPTIVE_CONTEXT_ONLY |
| G_PREV | 151 | `docs/evidence/03-khao-sat-previous/evidence.json` · `18e5436` · `bang.previous_application.G.so_muc` | anomaly inventory items of previous_application.csv | DESCRIPTIVE_CONTEXT_ONLY |
| I_K3 | 339,587 | `docs/evidence/03-khao-sat-previous/evidence.json` · `18e5436` · `K.K3_cardinality."installments_payments.SK_ID_CURR_phan_biet"` | distinct SK_ID_CURR of installments_payments | DESCRIPTIVE_CONTEXT_ONLY |
| I_K6a | 38,847 | `docs/evidence/03-khao-sat-previous/evidence.json` · `18e5436` · `K.K6a_mo_coi_installments_khong_co_o_previous` | distinct SK_ID_PREV of installments_payments absent from previous_application | DESCRIPTIVE_CONTEXT_ONLY |
| I_K6b | 47,944 | `docs/evidence/03-khao-sat-previous/evidence.json` · `18e5436` · `K.K6b_mo_coi_khach.installments_payments_khong_co_o_application_train` | distinct SK_ID_CURR of installments_payments absent from application_train | DESCRIPTIVE_CONTEXT_ONLY |
| I_K8 | 291,643 | `docs/evidence/03-khao-sat-previous/evidence.json` · `18e5436` · `K.K8_do_phu.K8b_installments_payments` | application_train customers present in installments_payments (scripts/khao_sat_previous.py:235) | DESCRIPTIVE_CONTEXT_ONLY |
| I_K8_RATIO | 94.8399% | `docs/evidence/03-khao-sat-previous/evidence.json` · `18e5436` · `K.K8_do_phu.K8b_ty_le` | I_K8 over the application_train customers | DESCRIPTIVE_CONTEXT_ONLY |
| I_K9_MISMATCH | 0 | `docs/evidence/03-khao-sat-previous/evidence.json` · `18e5436` · `K.K9_nhat_quan_tham_chieu.so_cap_SK_ID_CURR_lech_nhau` | matched SK_ID_PREV pairs with differing SK_ID_CURR, installments vs previous_application | DESCRIPTIVE_CONTEXT_ONLY |
| I_PREV_K3 | 997,752 | `docs/evidence/03-khao-sat-previous/evidence.json` · `18e5436` · `K.K3_cardinality."installments_payments.SK_ID_PREV_phan_biet"` | distinct SK_ID_PREV of installments_payments | DESCRIPTIVE_CONTEXT_ONLY |
| PC_CC_CURR_BOTH | 100,458 | `docs/evidence/04-khao-sat-pos-card/evidence.json` · `e851ba7` · `K.K9b_chong_lan_SK_ID_CURR.ca_hai` | SK_ID_CURR present in both POS_CASH_balance and credit_card_balance | DESCRIPTIVE_CONTEXT_ONLY |
| PC_CC_PREV_BOTH | 0 | `docs/evidence/04-khao-sat-pos-card/evidence.json` · `e851ba7` · `K.K9a_chong_lan_SK_ID_PREV.ca_hai` | SK_ID_PREV present in both POS_CASH_balance and credit_card_balance | DESCRIPTIVE_CONTEXT_ONLY |
| PC_K3 | 337,252 | `docs/evidence/04-khao-sat-pos-card/evidence.json` · `e851ba7` · `K.K3_cardinality."POS_CASH_balance.SK_ID_CURR_phan_biet"` | distinct SK_ID_CURR of POS_CASH_balance | DESCRIPTIVE_CONTEXT_ONLY |
| PC_K6 | 47,808 | `docs/evidence/04-khao-sat-pos-card/evidence.json` · `e851ba7` · `K.K6_mo_coi_khach.POS_CASH_balance_khong_co_o_application_train` | distinct SK_ID_CURR of POS_CASH_balance absent from application_train | DESCRIPTIVE_CONTEXT_ONLY |
| PC_K8 | 289,444 | `docs/evidence/04-khao-sat-pos-card/evidence.json` · `e851ba7` · `K.K8_do_phu.K8a_POS_CASH_balance` | application_train customers present in POS_CASH_balance (scripts/khao_sat_pos_card.py:467) | DESCRIPTIVE_CONTEXT_ONLY |
| PC_K8_RATIO | 94.1248% | `docs/evidence/04-khao-sat-pos-card/evidence.json` · `e851ba7` · `K.K8_do_phu.K8a_ty_le` | PC_K8 over the application_train customers | DESCRIPTIVE_CONTEXT_ONLY |
| PC_PAIRS | 936,325 | `docs/evidence/04-khao-sat-pos-card/evidence.json` · `e851ba7` · `bang.POS_CASH_balance.F.so_to_hop_khoa_phan_biet` | distinct (SK_ID_CURR, SK_ID_PREV) pairs of POS_CASH_balance | DESCRIPTIVE_CONTEXT_ONLY |
| PC_PREV_K3 | 936,325 | `docs/evidence/04-khao-sat-pos-card/evidence.json` · `e851ba7` · `K.K3_cardinality."POS_CASH_balance.SK_ID_PREV_phan_biet"` | distinct SK_ID_PREV of POS_CASH_balance | DESCRIPTIVE_CONTEXT_ONLY |
| PV_K3 | 1,670,214 | `docs/evidence/03-khao-sat-previous/evidence.json` · `18e5436` · `K.K3_cardinality."previous_application.SK_ID_PREV_phan_biet"` | distinct SK_ID_PREV of previous_application | DESCRIPTIVE_CONTEXT_ONLY |
| P_K3 | 338,857 | `docs/evidence/03-khao-sat-previous/evidence.json` · `18e5436` · `K.K3_cardinality."previous_application.SK_ID_CURR_phan_biet"` | distinct SK_ID_CURR of previous_application | DESCRIPTIVE_CONTEXT_ONLY |
| P_K6b | 47,800 | `docs/evidence/03-khao-sat-previous/evidence.json` · `18e5436` · `K.K6b_mo_coi_khach.previous_application_khong_co_o_application_train` | distinct SK_ID_CURR of previous_application absent from application_train | DESCRIPTIVE_CONTEXT_ONLY |
| P_K7a | 711,309 | `docs/evidence/03-khao-sat-previous/evidence.json` · `18e5436` · `K.K7a_previous_khong_co_lan_tra_nao` | distinct SK_ID_PREV of previous_application without any payment record | DESCRIPTIVE_CONTEXT_ONLY |
| P_K8 | 291,057 | `docs/evidence/03-khao-sat-previous/evidence.json` · `18e5436` · `K.K8_do_phu.K8a_previous_application` | application_train customers present in previous_application (scripts/khao_sat_previous.py:234) | DESCRIPTIVE_CONTEXT_ONLY |
| P_K8_RATIO | 94.6493% | `docs/evidence/03-khao-sat-previous/evidence.json` · `18e5436` · `K.K8_do_phu.K8a_ty_le` | P_K8 over the application_train customers | DESCRIPTIVE_CONTEXT_ONLY |
| ROWS_APP | 307,511 | `docs/evidence/01-khao-sat-application-train/evidence.json` · `cd91980` · `A.so_dong` | rows of application_train.csv | DESCRIPTIVE_CONTEXT_ONLY |
| ROWS_BB | 27,299,925 | `docs/evidence/02-khao-sat-bureau/evidence.json` · `0cb5627` · `bang.bureau_balance.A.so_dong` | rows of bureau_balance.csv | DESCRIPTIVE_CONTEXT_ONLY |
| ROWS_BUR | 1,716,428 | `docs/evidence/02-khao-sat-bureau/evidence.json` · `0cb5627` · `bang.bureau.A.so_dong` | rows of bureau.csv | DESCRIPTIVE_CONTEXT_ONLY |
| ROWS_CARD | 3,840,312 | `docs/evidence/04-khao-sat-pos-card/evidence.json` · `e851ba7` · `bang.credit_card_balance.A.so_dong` | rows of credit_card_balance.csv | DESCRIPTIVE_CONTEXT_ONLY |
| ROWS_INST | 13,605,401 | `docs/evidence/03-khao-sat-previous/evidence.json` · `18e5436` · `bang.installments_payments.A.so_dong` | rows of installments_payments.csv | DESCRIPTIVE_CONTEXT_ONLY |
| ROWS_POS | 10,001,358 | `docs/evidence/04-khao-sat-pos-card/evidence.json` · `e851ba7` · `bang.POS_CASH_balance.A.so_dong` | rows of POS_CASH_balance.csv | DESCRIPTIVE_CONTEXT_ONLY |
| ROWS_PREV | 1,670,214 | `docs/evidence/03-khao-sat-previous/evidence.json` · `18e5436` · `bang.previous_application.A.so_dong` | rows of previous_application.csv | DESCRIPTIVE_CONTEXT_ONLY |
| SCHEMA_APP | list · sha256 `2140a3e023d980e4` | `docs/evidence/01-khao-sat-application-train/evidence.json` · `cd91980` · `A.cot_theo_thu_tu` | raw column names of application_train.csv | DESCRIPTIVE_CONTEXT_ONLY |
| SCHEMA_BB | list · sha256 `b512644f9b384500` | `docs/evidence/02-khao-sat-bureau/evidence.json` · `0cb5627` · `bang.bureau_balance.A.cot_theo_thu_tu` | raw column names of bureau_balance.csv | DESCRIPTIVE_CONTEXT_ONLY |
| SCHEMA_BUR | list · sha256 `6a20f6a503ff8ac0` | `docs/evidence/02-khao-sat-bureau/evidence.json` · `0cb5627` · `bang.bureau.A.cot_theo_thu_tu` | raw column names of bureau.csv | DESCRIPTIVE_CONTEXT_ONLY |
| SCHEMA_CARD | list · sha256 `dcecb067fc6abf8d` | `docs/evidence/04-khao-sat-pos-card/evidence.json` · `e851ba7` · `bang.credit_card_balance.A.cot_theo_thu_tu` | raw column names of credit_card_balance.csv | DESCRIPTIVE_CONTEXT_ONLY |
| SCHEMA_INST | list · sha256 `93182b60ee4265d1` | `docs/evidence/03-khao-sat-previous/evidence.json` · `18e5436` · `bang.installments_payments.A.cot_theo_thu_tu` | raw column names of installments_payments.csv | DESCRIPTIVE_CONTEXT_ONLY |
| SCHEMA_POS | list · sha256 `83ec0f6a014199d4` | `docs/evidence/04-khao-sat-pos-card/evidence.json` · `e851ba7` · `bang.POS_CASH_balance.A.cot_theo_thu_tu` | raw column names of POS_CASH_balance.csv | DESCRIPTIVE_CONTEXT_ONLY |
| SCHEMA_PREV | list · sha256 `f9fa2b649d6b00f4` | `docs/evidence/03-khao-sat-previous/evidence.json` · `18e5436` · `bang.previous_application.A.cot_theo_thu_tu` | raw column names of previous_application.csv | DESCRIPTIVE_CONTEXT_ONLY |
| SC_APP | 122 | `docs/evidence/01-khao-sat-application-train/evidence.json` · `cd91980` · `A.so_cot` | raw columns of application_train.csv | DESCRIPTIVE_CONTEXT_ONLY |
| SC_BB | 3 | `docs/evidence/02-khao-sat-bureau/evidence.json` · `0cb5627` · `bang.bureau_balance.A.so_cot` | raw columns of bureau_balance.csv | DESCRIPTIVE_CONTEXT_ONLY |
| SC_BUR | 17 | `docs/evidence/02-khao-sat-bureau/evidence.json` · `0cb5627` · `bang.bureau.A.so_cot` | raw columns of bureau.csv | DESCRIPTIVE_CONTEXT_ONLY |
| SC_CARD | 23 | `docs/evidence/04-khao-sat-pos-card/evidence.json` · `e851ba7` · `bang.credit_card_balance.A.so_cot` | raw columns of credit_card_balance.csv | DESCRIPTIVE_CONTEXT_ONLY |
| SC_INST | 8 | `docs/evidence/03-khao-sat-previous/evidence.json` · `18e5436` · `bang.installments_payments.A.so_cot` | raw columns of installments_payments.csv | DESCRIPTIVE_CONTEXT_ONLY |
| SC_POS | 8 | `docs/evidence/04-khao-sat-pos-card/evidence.json` · `e851ba7` · `bang.POS_CASH_balance.A.so_cot` | raw columns of POS_CASH_balance.csv | DESCRIPTIVE_CONTEXT_ONLY |
| SC_PREV | 37 | `docs/evidence/03-khao-sat-previous/evidence.json` · `18e5436` · `bang.previous_application.A.so_cot` | raw columns of previous_application.csv | DESCRIPTIVE_CONTEXT_ONLY |
| S_AVAILABILITY_NOT_ASSESSABLE | 30 | `docs/evidence/06-leakage-evidence/evidence.json` · `1b5a8c5` · `status_counts.AVAILABILITY.NOT_ASSESSABLE` | AVAILABILITY dimension assessments with status NOT_ASSESSABLE | DESCRIPTIVE_CONTEXT_ONLY |
| S_AVAILABILITY_NO_SIGNAL_OBSERVED | 7 | `docs/evidence/06-leakage-evidence/evidence.json` · `1b5a8c5` · `status_counts.AVAILABILITY.NO_SIGNAL_OBSERVED` | AVAILABILITY dimension assessments with status NO_SIGNAL_OBSERVED | DESCRIPTIVE_CONTEXT_ONLY |
| S_AVAILABILITY_SIGNAL_NOT_EXCLUDED | 3 | `docs/evidence/06-leakage-evidence/evidence.json` · `1b5a8c5` · `status_counts.AVAILABILITY.SIGNAL_NOT_EXCLUDED` | AVAILABILITY dimension assessments with status SIGNAL_NOT_EXCLUDED | DESCRIPTIVE_CONTEXT_ONLY |
| S_AVAILABILITY_SIGNAL_OBSERVED | 0 | `docs/evidence/06-leakage-evidence/evidence.json` · `1b5a8c5` · `status_counts.AVAILABILITY.SIGNAL_OBSERVED` | AVAILABILITY dimension assessments with status SIGNAL_OBSERVED | DESCRIPTIVE_CONTEXT_ONLY |
| S_OUTCOME_NOT_ASSESSABLE | 35 | `docs/evidence/06-leakage-evidence/evidence.json` · `1b5a8c5` · `status_counts.OUTCOME.NOT_ASSESSABLE` | OUTCOME dimension assessments with status NOT_ASSESSABLE | DESCRIPTIVE_CONTEXT_ONLY |
| S_OUTCOME_NO_SIGNAL_OBSERVED | 0 | `docs/evidence/06-leakage-evidence/evidence.json` · `1b5a8c5` · `status_counts.OUTCOME.NO_SIGNAL_OBSERVED` | OUTCOME dimension assessments with status NO_SIGNAL_OBSERVED | DESCRIPTIVE_CONTEXT_ONLY |
| S_OUTCOME_SIGNAL_NOT_EXCLUDED | 5 | `docs/evidence/06-leakage-evidence/evidence.json` · `1b5a8c5` · `status_counts.OUTCOME.SIGNAL_NOT_EXCLUDED` | OUTCOME dimension assessments with status SIGNAL_NOT_EXCLUDED | DESCRIPTIVE_CONTEXT_ONLY |
| S_OUTCOME_SIGNAL_OBSERVED | 0 | `docs/evidence/06-leakage-evidence/evidence.json` · `1b5a8c5` · `status_counts.OUTCOME.SIGNAL_OBSERVED` | OUTCOME dimension assessments with status SIGNAL_OBSERVED | DESCRIPTIVE_CONTEXT_ONLY |

### NEW

| ID | Value | Source | Definition | PHASE 2 |
|---|---:|---|---|---|
| DR-1 | 219 | `HomeCredit_columns_description.csv`, `docs/tu-dien-du-lieu.md` | records of the raw dictionary | DESCRIPTIVE_CONTEXT_ONLY |
| DR-1.APP | 122 | `HomeCredit_columns_description.csv`, `docs/tu-dien-du-lieu.md` | raw dictionary records of application_train.csv | DESCRIPTIVE_CONTEXT_ONLY |
| DR-1.BB | 3 | `HomeCredit_columns_description.csv`, `docs/tu-dien-du-lieu.md` | raw dictionary records of bureau_balance.csv | DESCRIPTIVE_CONTEXT_ONLY |
| DR-1.BUR | 17 | `HomeCredit_columns_description.csv`, `docs/tu-dien-du-lieu.md` | raw dictionary records of bureau.csv | DESCRIPTIVE_CONTEXT_ONLY |
| DR-1.CARD | 23 | `HomeCredit_columns_description.csv`, `docs/tu-dien-du-lieu.md` | raw dictionary records of credit_card_balance.csv | DESCRIPTIVE_CONTEXT_ONLY |
| DR-1.INST | 8 | `HomeCredit_columns_description.csv`, `docs/tu-dien-du-lieu.md` | raw dictionary records of installments_payments.csv | DESCRIPTIVE_CONTEXT_ONLY |
| DR-1.POS | 8 | `HomeCredit_columns_description.csv`, `docs/tu-dien-du-lieu.md` | raw dictionary records of POS_CASH_balance.csv | DESCRIPTIVE_CONTEXT_ONLY |
| DR-1.PREV | 38 | `HomeCredit_columns_description.csv`, `docs/tu-dien-du-lieu.md` | raw dictionary records of previous_application.csv | DESCRIPTIVE_CONTEXT_ONLY |
| DR-1.md | 219 | `HomeCredit_columns_description.csv`, `docs/tu-dien-du-lieu.md` | records of the Markdown dictionary | DESCRIPTIVE_CONTEXT_ONLY |
| DR-2 | 219 | `HomeCredit_columns_description.csv`, `docs/tu-dien-du-lieu.md` | records whose Markdown table equals the mapped raw label | DESCRIPTIVE_CONTEXT_ONLY |
| DR-3 | 6 | `HomeCredit_columns_description.csv`, `docs/tu-dien-du-lieu.md` | records whose raw Row needed a name fix and matches the Markdown column | DESCRIPTIVE_CONTEXT_ONLY |
| DR-4 | 1 | `HomeCredit_columns_description.csv`, `docs/tu-dien-du-lieu.md` | records DICTIONARY_ONLY and in DICTIONARY_PHANTOM_COLUMNS | DESCRIPTIVE_CONTEXT_ONLY |
| DR-4.matched | 218 | `HomeCredit_columns_description.csv`, `docs/tu-dien-du-lieu.md` | records with Raw Schema Status MATCHED | DESCRIPTIVE_CONTEXT_ONLY |
| DR-5 | 219 | `HomeCredit_columns_description.csv`, `docs/tu-dien-du-lieu.md` | records whose description matches under the closed normalisation set | DESCRIPTIVE_CONTEXT_ONLY |
| DR-6 | 3 | `HomeCredit_columns_description.csv`, `docs/tu-dien-du-lieu.md` | records whose match needed rule (a) | DESCRIPTIVE_CONTEXT_ONLY |
| DR-7 | 219 | `HomeCredit_columns_description.csv`, `docs/tu-dien-du-lieu.md` | records whose Special matches the Notes segment | DESCRIPTIVE_CONTEXT_ONLY |
| DR-8 | 0 | `HomeCredit_columns_description.csv`, `docs/tu-dien-du-lieu.md` | mismatching records | DESCRIPTIVE_CONTEXT_ONLY |
| M-1 | 263,491 | `application_train.csv`, `bureau.csv` | len(B ∩ U): application_train customers present in bureau | DESCRIPTIVE_CONTEXT_ONLY |
| M-1.B | 305,811 | `bureau.csv` | len(B): distinct SK_ID_CURR of bureau | DESCRIPTIVE_CONTEXT_ONLY |
| M-1.B_minus_U | 42,320 | `application_train.csv`, `bureau.csv` | len(B \ U): distinct SK_ID_CURR of bureau absent from application_train | DESCRIPTIVE_CONTEXT_ONLY |
| M-2 | 92,231 | `application_train.csv`, `bureau.csv`, `bureau_balance.csv` | len(R ∩ U): application_train customers reached from bureau_balance through bureau | DESCRIPTIVE_CONTEXT_ONLY |
| M-2.R | 134,542 | `bureau.csv`, `bureau_balance.csv` | len(R): distinct SK_ID_CURR of bureau rows whose SK_ID_BUREAU occurs in bureau_balance | DESCRIPTIVE_CONTEXT_ONLY |
| M-2.R_minus_U | 42,311 | `application_train.csv`, `bureau.csv`, `bureau_balance.csv` | len(R \ U): customers of the route absent from application_train | DESCRIPTIVE_CONTEXT_ONLY |
| M-3 | 37,422 | `previous_application.csv`, `POS_CASH_balance.csv` | len(PP \ PV): POS SK_ID_PREV absent from previous_application | DESCRIPTIVE_CONTEXT_ONLY |
| M-3.matched | 898,903 | `previous_application.csv`, `POS_CASH_balance.csv` | len(PP ∩ PV): POS SK_ID_PREV present in previous_application | DESCRIPTIVE_CONTEXT_ONLY |
| M-4 | 11,372 | `previous_application.csv`, `credit_card_balance.csv` | len(CP \ PV): CARD SK_ID_PREV absent from previous_application | DESCRIPTIVE_CONTEXT_ONLY |
| M-4.matched | 92,935 | `previous_application.csv`, `credit_card_balance.csv` | len(CP ∩ PV): CARD SK_ID_PREV present in previous_application | DESCRIPTIVE_CONTEXT_ONLY |
| M-5 | 0 | `previous_application.csv`, `POS_CASH_balance.csv` | matched POS SK_ID_PREV whose POS SK_ID_CURR differs from previous_application | DESCRIPTIVE_CONTEXT_ONLY |
| M-5.compared | 898,903 | `previous_application.csv`, `POS_CASH_balance.csv` | matched POS SK_ID_PREV compared | DESCRIPTIVE_CONTEXT_ONLY |
| M-6 | 0 | `previous_application.csv`, `credit_card_balance.csv` | matched CARD SK_ID_PREV whose CARD SK_ID_CURR differs from previous_application | DESCRIPTIVE_CONTEXT_ONLY |
| M-6.compared | 92,935 | `previous_application.csv`, `credit_card_balance.csv` | matched CARD SK_ID_PREV compared | DESCRIPTIVE_CONTEXT_ONLY |
| P-1.distinct | 1,670,214 | `previous_application.csv` | distinct SK_ID_PREV of previous_application in this run | DESCRIPTIVE_CONTEXT_ONLY |
| P-1.rows | 1,670,214 | `previous_application.csv` | rows of previous_application in this run | DESCRIPTIVE_CONTEXT_ONLY |
| P-2.distinct | 936,325 | `POS_CASH_balance.csv` | distinct SK_ID_PREV of POS_CASH_balance in this run | DESCRIPTIVE_CONTEXT_ONLY |
| P-2.pairs | 936,325 | `POS_CASH_balance.csv` | distinct (SK_ID_PREV, SK_ID_CURR) pairs of POS_CASH_balance in this run | DESCRIPTIVE_CONTEXT_ONLY |
| P-3.distinct | 104,307 | `credit_card_balance.csv` | distinct SK_ID_PREV of credit_card_balance in this run | DESCRIPTIVE_CONTEXT_ONLY |
| P-3.pairs | 104,307 | `credit_card_balance.csv` | distinct (SK_ID_PREV, SK_ID_CURR) pairs of credit_card_balance in this run | DESCRIPTIVE_CONTEXT_ONLY |
| RI-1 | 8 | `data/raw/CHECKSUMS.txt` | raw files passing the integrity check before the reads | DESCRIPTIVE_CONTEXT_ONLY |
| RI-2 | 8 | `data/raw/CHECKSUMS.txt` | raw files passing the integrity check after the reads | DESCRIPTIVE_CONTEXT_ONLY |

### DERIVED CALCULATION

| ID | Value | Formula | Check | Definition |
|---|---:|---|---|---|
| DV-1 | 85.6851% | `M-1 / A_N` | — | bureau customer coverage ratio |
| DV-10 | 8 | `S_OUTCOME_SIGNAL_NOT_EXCLUDED + S_AVAILABILITY_SIGNAL_NOT_EXCLUDED` | — | SIGNAL_NOT_EXCLUDED dimension assessments, both dimensions |
| DV-11 | 7 | `S_OUTCOME_NO_SIGNAL_OBSERVED + S_AVAILABILITY_NO_SIGNAL_OBSERVED` | — | NO_SIGNAL_OBSERVED dimension assessments, both dimensions |
| DV-12 | 65 | `S_OUTCOME_NOT_ASSESSABLE + S_AVAILABILITY_NOT_ASSESSABLE` | — | NOT_ASSESSABLE dimension assessments, both dimensions |
| DV-2 | 29.9927% | `M-2 / A_N` | — | bureau_balance customer coverage ratio |
| DV-3 | 218 | `SC_APP + SC_BUR + SC_BB + SC_PREV + SC_INST + SC_POS + SC_CARD` | — | N_RAW: raw columns of the seven tables |
| DV-4 | 37 | `count_distinct(E06_CONSTITUENTS by table, column where column_set = false)` | — | N_STATUS: physical columns with a STEP 1.7 status |
| DV-5 | 181 | `DV-3 - DV-4` | — | N_NO_STATUS: raw columns without a STEP 1.7 status |
| DV-6 | 40 | `count(E06_CONSTITUENTS)` | — | STEP 1.7 assessment units |
| DV-7 | 80 | `count(E06_ASSESSMENTS)` | — | STEP 1.7 dimension assessments |
| DV-8 | 34 | `count(E06_SUMMARIES)` | — | STEP 1.7 candidate summaries |
| DV-9 | 0 | `S_OUTCOME_SIGNAL_OBSERVED + S_AVAILABILITY_SIGNAL_OBSERVED` | — | SIGNAL_OBSERVED dimension assessments, both dimensions |
| DV-L.APP | 16 | `count(E06_CONSTITUENTS where table = "application_train.csv")` | — | STEP 1.7 assessment units of application_train.csv |
| DV-L.BB | 1 | `count(E06_CONSTITUENTS where table = "bureau_balance.csv")` | — | STEP 1.7 assessment units of bureau_balance.csv |
| DV-L.BUR | 9 | `count(E06_CONSTITUENTS where table = "bureau.csv")` | — | STEP 1.7 assessment units of bureau.csv |
| DV-L.CARD | 1 | `count(E06_CONSTITUENTS where table = "credit_card_balance.csv")` | — | STEP 1.7 assessment units of credit_card_balance.csv |
| DV-L.INST | 2 | `count(E06_CONSTITUENTS where table = "installments_payments.csv")` | — | STEP 1.7 assessment units of installments_payments.csv |
| DV-L.POS | 1 | `count(E06_CONSTITUENTS where table = "POS_CASH_balance.csv")` | — | STEP 1.7 assessment units of POS_CASH_balance.csv |
| DV-L.PREV | 10 | `count(E06_CONSTITUENTS where table = "previous_application.csv")` | — | STEP 1.7 assessment units of previous_application.csv |
| DV-T.APP.A | 4 | `count(E05_INVENTORY where classification = "A", table = "application_train.csv")` | — | STEP 1.6 entries of application_train.csv classified A |
| DV-T.APP.B | 2 | `count(E05_INVENTORY where classification = "B", table = "application_train.csv")` | — | STEP 1.6 entries of application_train.csv classified B |
| DV-T.APP.C | 2 | `count(E05_INVENTORY where classification = "C", table = "application_train.csv")` | — | STEP 1.6 entries of application_train.csv classified C |
| DV-T.APP.NOT_TEMPORAL | 108 | `count(E05_INVENTORY where classification = "NOT TEMPORAL", table = "application_train.csv")` | — | STEP 1.6 entries of application_train.csv classified NOT TEMPORAL |
| DV-T.APP.TEMPORAL-RELATED | 6 | `count(E05_INVENTORY where classification = "TEMPORAL-RELATED", table = "application_train.csv")` | — | STEP 1.6 entries of application_train.csv classified TEMPORAL-RELATED |
| DV-T.BB.A | 1 | `count(E05_INVENTORY where classification = "A", table = "bureau_balance.csv")` | — | STEP 1.6 entries of bureau_balance.csv classified A |
| DV-T.BB.B | 0 | `count(E05_INVENTORY where classification = "B", table = "bureau_balance.csv")` | — | STEP 1.6 entries of bureau_balance.csv classified B |
| DV-T.BB.C | 0 | `count(E05_INVENTORY where classification = "C", table = "bureau_balance.csv")` | — | STEP 1.6 entries of bureau_balance.csv classified C |
| DV-T.BB.NOT_TEMPORAL | 1 | `count(E05_INVENTORY where classification = "NOT TEMPORAL", table = "bureau_balance.csv")` | — | STEP 1.6 entries of bureau_balance.csv classified NOT TEMPORAL |
| DV-T.BB.TEMPORAL-RELATED | 1 | `count(E05_INVENTORY where classification = "TEMPORAL-RELATED", table = "bureau_balance.csv")` | — | STEP 1.6 entries of bureau_balance.csv classified TEMPORAL-RELATED |
| DV-T.BUR.A | 3 | `count(E05_INVENTORY where classification = "A", table = "bureau.csv")` | — | STEP 1.6 entries of bureau.csv classified A |
| DV-T.BUR.B | 2 | `count(E05_INVENTORY where classification = "B", table = "bureau.csv")` | — | STEP 1.6 entries of bureau.csv classified B |
| DV-T.BUR.C | 0 | `count(E05_INVENTORY where classification = "C", table = "bureau.csv")` | — | STEP 1.6 entries of bureau.csv classified C |
| DV-T.BUR.NOT_TEMPORAL | 12 | `count(E05_INVENTORY where classification = "NOT TEMPORAL", table = "bureau.csv")` | — | STEP 1.6 entries of bureau.csv classified NOT TEMPORAL |
| DV-T.BUR.TEMPORAL-RELATED | 0 | `count(E05_INVENTORY where classification = "TEMPORAL-RELATED", table = "bureau.csv")` | — | STEP 1.6 entries of bureau.csv classified TEMPORAL-RELATED |
| DV-T.CARD.A | 1 | `count(E05_INVENTORY where classification = "A", table = "credit_card_balance.csv")` | — | STEP 1.6 entries of credit_card_balance.csv classified A |
| DV-T.CARD.B | 2 | `count(E05_INVENTORY where classification = "B", table = "credit_card_balance.csv")` | — | STEP 1.6 entries of credit_card_balance.csv classified B |
| DV-T.CARD.C | 0 | `count(E05_INVENTORY where classification = "C", table = "credit_card_balance.csv")` | — | STEP 1.6 entries of credit_card_balance.csv classified C |
| DV-T.CARD.NOT_TEMPORAL | 19 | `count(E05_INVENTORY where classification = "NOT TEMPORAL", table = "credit_card_balance.csv")` | — | STEP 1.6 entries of credit_card_balance.csv classified NOT TEMPORAL |
| DV-T.CARD.TEMPORAL-RELATED | 1 | `count(E05_INVENTORY where classification = "TEMPORAL-RELATED", table = "credit_card_balance.csv")` | — | STEP 1.6 entries of credit_card_balance.csv classified TEMPORAL-RELATED |
| DV-T.INST.A | 2 | `count(E05_INVENTORY where classification = "A", table = "installments_payments.csv")` | — | STEP 1.6 entries of installments_payments.csv classified A |
| DV-T.INST.B | 0 | `count(E05_INVENTORY where classification = "B", table = "installments_payments.csv")` | — | STEP 1.6 entries of installments_payments.csv classified B |
| DV-T.INST.C | 0 | `count(E05_INVENTORY where classification = "C", table = "installments_payments.csv")` | — | STEP 1.6 entries of installments_payments.csv classified C |
| DV-T.INST.NOT_TEMPORAL | 4 | `count(E05_INVENTORY where classification = "NOT TEMPORAL", table = "installments_payments.csv")` | — | STEP 1.6 entries of installments_payments.csv classified NOT TEMPORAL |
| DV-T.INST.TEMPORAL-RELATED | 2 | `count(E05_INVENTORY where classification = "TEMPORAL-RELATED", table = "installments_payments.csv")` | — | STEP 1.6 entries of installments_payments.csv classified TEMPORAL-RELATED |
| DV-T.POS.A | 1 | `count(E05_INVENTORY where classification = "A", table = "POS_CASH_balance.csv")` | — | STEP 1.6 entries of POS_CASH_balance.csv classified A |
| DV-T.POS.B | 3 | `count(E05_INVENTORY where classification = "B", table = "POS_CASH_balance.csv")` | — | STEP 1.6 entries of POS_CASH_balance.csv classified B |
| DV-T.POS.C | 0 | `count(E05_INVENTORY where classification = "C", table = "POS_CASH_balance.csv")` | — | STEP 1.6 entries of POS_CASH_balance.csv classified C |
| DV-T.POS.NOT_TEMPORAL | 3 | `count(E05_INVENTORY where classification = "NOT TEMPORAL", table = "POS_CASH_balance.csv")` | — | STEP 1.6 entries of POS_CASH_balance.csv classified NOT TEMPORAL |
| DV-T.POS.TEMPORAL-RELATED | 1 | `count(E05_INVENTORY where classification = "TEMPORAL-RELATED", table = "POS_CASH_balance.csv")` | — | STEP 1.6 entries of POS_CASH_balance.csv classified TEMPORAL-RELATED |
| DV-T.PREV.A | 6 | `count(E05_INVENTORY where classification = "A", table = "previous_application.csv")` | — | STEP 1.6 entries of previous_application.csv classified A |
| DV-T.PREV.B | 1 | `count(E05_INVENTORY where classification = "B", table = "previous_application.csv")` | — | STEP 1.6 entries of previous_application.csv classified B |
| DV-T.PREV.C | 2 | `count(E05_INVENTORY where classification = "C", table = "previous_application.csv")` | — | STEP 1.6 entries of previous_application.csv classified C |
| DV-T.PREV.NOT_TEMPORAL | 27 | `count(E05_INVENTORY where classification = "NOT TEMPORAL", table = "previous_application.csv")` | — | STEP 1.6 entries of previous_application.csv classified NOT TEMPORAL |
| DV-T.PREV.TEMPORAL-RELATED | 2 | `count(E05_INVENTORY where classification = "TEMPORAL-RELATED", table = "previous_application.csv")` | — | STEP 1.6 entries of previous_application.csv classified TEMPORAL-RELATED |
| X-1 | 263,491 | `B_K3 - B_K6b` | = M-1 | bureau customers minus those absent from application_train |
| X-2 | 291,057 | `P_K3 - P_K6b` | = P_K8 | cross-check of P_K8 |
| X-3 | 291,643 | `I_K3 - I_K6b` | = I_K8 | cross-check of I_K8 |
| X-4 | 289,444 | `PC_K3 - PC_K6` | = PC_K8 | cross-check of PC_K8 |
| X-5 | 86,905 | `CC_K3 - CC_K6` | = CC_K8 | cross-check of CC_K8 |
| X-6 | 0 | `M-2.R - B_K8b_HIST` | = 0 | NEW route size minus the historical K8b value |
| X-7 | 936,325 | `M-3.matched + M-3` | = PC_PREV_K3 | matched plus absent POS SK_ID_PREV |
| X-8 | 104,307 | `M-4.matched + M-4` | = CC_PREV_K3 | matched plus absent CARD SK_ID_PREV |

## 7. Leakage handoff

The four STEP 1.7 statuses are carried per dimension assessment and are never collapsed into SAFE, UNSAFE, LEAK-FREE, DROP or KEEP.

SIGNAL_OBSERVED = 0 does not mean leakage-free.

STEP 1.7 carried 40 (DV-6) assessment units, 80 (DV-7) dimension assessments and 34 (DV-8) candidate summaries.

| Status | OUTCOME | AVAILABILITY | Dimension assessments |
|---|---:|---:|---:|
| SIGNAL_OBSERVED | 0 | 0 | 0 (DV-9) |
| SIGNAL_NOT_EXCLUDED | 5 | 3 | 8 (DV-10) |
| NO_SIGNAL_OBSERVED | 0 | 7 | 7 (DV-11) |
| NOT_ASSESSABLE | 35 | 30 | 65 (DV-12) |

**SIGNAL_NOT_EXCLUDED dimension assessments:**

| Assessment | Table | Column | Dimension |
|---|---|---|---|
| CS-02.C1.OUTCOME | `application_train.csv` | `OBS_30_CNT_SOCIAL_CIRCLE` | OUTCOME |
| CS-02.C2.OUTCOME | `application_train.csv` | `DEF_30_CNT_SOCIAL_CIRCLE` | OUTCOME |
| CS-02.C3.OUTCOME | `application_train.csv` | `OBS_60_CNT_SOCIAL_CIRCLE` | OUTCOME |
| CS-02.C4.OUTCOME | `application_train.csv` | `DEF_60_CNT_SOCIAL_CIRCLE` | OUTCOME |
| CS-04.C1.AVAILABILITY | `bureau.csv` | `DAYS_CREDIT_UPDATE` | AVAILABILITY |
| CS-05.C1.AVAILABILITY | `bureau.csv` | `DAYS_CREDIT_ENDDATE` | AVAILABILITY |
| CS-06.C4.OUTCOME | `bureau.csv` | `AMT_CREDIT_SUM_OVERDUE` | OUTCOME |
| CS-07.C1.AVAILABILITY | `bureau_balance.csv` | `MONTHS_BALANCE` | AVAILABILITY |

**NO_SIGNAL_OBSERVED dimension assessments:**

| Assessment | Table | Column | Dimension |
|---|---|---|---|
| CS-03.C1.AVAILABILITY | `application_train.csv` | `AMT_REQ_CREDIT_BUREAU_HOUR` | AVAILABILITY |
| CS-03.C2.AVAILABILITY | `application_train.csv` | `AMT_REQ_CREDIT_BUREAU_DAY` | AVAILABILITY |
| CS-03.C3.AVAILABILITY | `application_train.csv` | `AMT_REQ_CREDIT_BUREAU_WEEK` | AVAILABILITY |
| CS-03.C4.AVAILABILITY | `application_train.csv` | `AMT_REQ_CREDIT_BUREAU_MON` | AVAILABILITY |
| CS-03.C5.AVAILABILITY | `application_train.csv` | `AMT_REQ_CREDIT_BUREAU_QRT` | AVAILABILITY |
| CS-03.C6.AVAILABILITY | `application_train.csv` | `AMT_REQ_CREDIT_BUREAU_YEAR` | AVAILABILITY |
| CS-13.C1.AVAILABILITY | `POS_CASH_balance.csv` | `MONTHS_BALANCE` | AVAILABILITY |

**NOT_ASSESSABLE dimension assessments:** CS-01.C1.AVAILABILITY, CS-01.C1.OUTCOME, CS-01.C2.AVAILABILITY, CS-01.C2.OUTCOME, CS-01.C3.AVAILABILITY, CS-01.C3.OUTCOME, CS-02.C1.AVAILABILITY, CS-02.C2.AVAILABILITY, CS-02.C3.AVAILABILITY, CS-02.C4.AVAILABILITY, CS-03.C1.OUTCOME, CS-03.C2.OUTCOME, CS-03.C3.OUTCOME, CS-03.C4.OUTCOME, CS-03.C5.OUTCOME, CS-03.C6.OUTCOME, CS-04.C1.OUTCOME, CS-05.C1.OUTCOME, CS-06.C1.AVAILABILITY, CS-06.C1.OUTCOME, CS-06.C2.AVAILABILITY, CS-06.C2.OUTCOME, CS-06.C3.AVAILABILITY, CS-06.C3.OUTCOME, CS-06.C4.AVAILABILITY, CS-06.C5.AVAILABILITY, CS-06.C5.OUTCOME, CS-07.C1.OUTCOME, CS-08.C1.AVAILABILITY, CS-08.C1.OUTCOME, CS-09.C1.AVAILABILITY, CS-09.C1.OUTCOME, CS-10.C1.AVAILABILITY, CS-10.C1.OUTCOME, CS-11.C1.AVAILABILITY, CS-11.C1.OUTCOME, CS-11.C2.AVAILABILITY, CS-11.C2.OUTCOME, CS-11.C3.AVAILABILITY, CS-11.C3.OUTCOME, CS-11.C4.AVAILABILITY, CS-11.C4.OUTCOME, CS-11.C5.AVAILABILITY, CS-11.C5.OUTCOME, CS-12.C1.AVAILABILITY, CS-12.C1.OUTCOME, CS-12.C2.AVAILABILITY, CS-12.C2.OUTCOME, CS-13.C1.OUTCOME, CS-13.C2.AVAILABILITY, CS-13.C2.OUTCOME, CS-14.C1.AVAILABILITY, CS-14.C1.OUTCOME, CS-15.C1.AVAILABILITY, CS-15.C1.OUTCOME, CS-16.C1.AVAILABILITY, CS-16.C1.OUTCOME, CS-16.C2.AVAILABILITY, CS-16.C2.OUTCOME, CS-16.C3.AVAILABILITY, CS-16.C3.OUTCOME, CS-17.C1.AVAILABILITY, CS-17.C1.OUTCOME, CS-17.C2.AVAILABILITY, CS-17.C2.OUTCOME.

**SIGNAL_OBSERVED dimension assessments:** none.

Any feature derived from a raw column with SIGNAL_NOT_EXCLUDED requires a feature-level leakage audit record before entering the PHASE 2 feature contract. This is additional audit - not DROP, not UNSAFE, not automatic exclusion.

STEP 1.7 boundary statements, verbatim:

- B1. STEP 1.7 records evidence and status only. It does not recommend keeping, dropping or selecting any column, and it does not state that any column is safe, leak-free, approved or rejected.
- B2. A leakage-assessment status describes only the evidence observed within STEP 1.7 scope; NO_SIGNAL_OBSERVED does not mean leak-free, safe to use, an approved feature, or that no leakage is possible later.

### Candidate summaries and PHASE 2 questions

| Summary | Uniform status | Constituents by status | PHASE 2 question |
|---|---|---|---|
| CS-01.AVAILABILITY | NOT_ASSESSABLE | NOT_ASSESSABLE: CS-01.C1, CS-01.C2, CS-01.C3 | What evidence, if any, can PHASE 2 obtain to assess CS-01 (AVAILABILITY), which STEP 1.7 could not assess with its permitted evidence? |
| CS-01.OUTCOME | NOT_ASSESSABLE | NOT_ASSESSABLE: CS-01.C1, CS-01.C2, CS-01.C3 | What evidence, if any, can PHASE 2 obtain to assess CS-01 (OUTCOME), which STEP 1.7 could not assess with its permitted evidence? |
| CS-02.AVAILABILITY | NOT_ASSESSABLE | NOT_ASSESSABLE: CS-02.C1, CS-02.C2, CS-02.C3, CS-02.C4 | What evidence, if any, can PHASE 2 obtain to assess CS-02 (AVAILABILITY), which STEP 1.7 could not assess with its permitted evidence? |
| CS-02.OUTCOME | SIGNAL_NOT_EXCLUDED | SIGNAL_NOT_EXCLUDED: CS-02.C1, CS-02.C2, CS-02.C3, CS-02.C4 | Which feature-level audit evidence in PHASE 2 would settle the signal that STEP 1.7 could not exclude for CS-02 (OUTCOME)? |
| CS-03.AVAILABILITY | NO_SIGNAL_OBSERVED | NO_SIGNAL_OBSERVED: CS-03.C1, CS-03.C2, CS-03.C3, CS-03.C4, CS-03.C5, CS-03.C6 | What does the PHASE 2 feature-level audit show for features built from CS-03 (AVAILABILITY), given that STEP 1.7 observed no signal within its own scope only? |
| CS-03.OUTCOME | NOT_ASSESSABLE | NOT_ASSESSABLE: CS-03.C1, CS-03.C2, CS-03.C3, CS-03.C4, CS-03.C5, CS-03.C6 | What evidence, if any, can PHASE 2 obtain to assess CS-03 (OUTCOME), which STEP 1.7 could not assess with its permitted evidence? |
| CS-04.AVAILABILITY | SIGNAL_NOT_EXCLUDED | SIGNAL_NOT_EXCLUDED: CS-04.C1 | Which feature-level audit evidence in PHASE 2 would settle the signal that STEP 1.7 could not exclude for CS-04 (AVAILABILITY)? |
| CS-04.OUTCOME | NOT_ASSESSABLE | NOT_ASSESSABLE: CS-04.C1 | What evidence, if any, can PHASE 2 obtain to assess CS-04 (OUTCOME), which STEP 1.7 could not assess with its permitted evidence? |
| CS-05.AVAILABILITY | SIGNAL_NOT_EXCLUDED | SIGNAL_NOT_EXCLUDED: CS-05.C1 | Which feature-level audit evidence in PHASE 2 would settle the signal that STEP 1.7 could not exclude for CS-05 (AVAILABILITY)? |
| CS-05.OUTCOME | NOT_ASSESSABLE | NOT_ASSESSABLE: CS-05.C1 | What evidence, if any, can PHASE 2 obtain to assess CS-05 (OUTCOME), which STEP 1.7 could not assess with its permitted evidence? |
| CS-06.AVAILABILITY | NOT_ASSESSABLE | NOT_ASSESSABLE: CS-06.C1, CS-06.C2, CS-06.C3, CS-06.C4, CS-06.C5 | What evidence, if any, can PHASE 2 obtain to assess CS-06 (AVAILABILITY), which STEP 1.7 could not assess with its permitted evidence? |
| CS-06.OUTCOME | — (mixed) | NOT_ASSESSABLE: CS-06.C1, CS-06.C2, CS-06.C3, CS-06.C5; SIGNAL_NOT_EXCLUDED: CS-06.C4 | How should the PHASE 2 feature-level audit examine the constituents of CS-06 (OUTCOME), whose STEP 1.7 statuses differ? |
| CS-07.AVAILABILITY | SIGNAL_NOT_EXCLUDED | SIGNAL_NOT_EXCLUDED: CS-07.C1 | Which feature-level audit evidence in PHASE 2 would settle the signal that STEP 1.7 could not exclude for CS-07 (AVAILABILITY)? |
| CS-07.OUTCOME | NOT_ASSESSABLE | NOT_ASSESSABLE: CS-07.C1 | What evidence, if any, can PHASE 2 obtain to assess CS-07 (OUTCOME), which STEP 1.7 could not assess with its permitted evidence? |
| CS-08.AVAILABILITY | NOT_ASSESSABLE | NOT_ASSESSABLE: CS-08.C1 | What evidence, if any, can PHASE 2 obtain to assess CS-08 (AVAILABILITY), which STEP 1.7 could not assess with its permitted evidence? |
| CS-08.OUTCOME | NOT_ASSESSABLE | NOT_ASSESSABLE: CS-08.C1 | What evidence, if any, can PHASE 2 obtain to assess CS-08 (OUTCOME), which STEP 1.7 could not assess with its permitted evidence? |
| CS-09.AVAILABILITY | NOT_ASSESSABLE | NOT_ASSESSABLE: CS-09.C1 | What evidence, if any, can PHASE 2 obtain to assess CS-09 (AVAILABILITY), which STEP 1.7 could not assess with its permitted evidence? |
| CS-09.OUTCOME | NOT_ASSESSABLE | NOT_ASSESSABLE: CS-09.C1 | What evidence, if any, can PHASE 2 obtain to assess CS-09 (OUTCOME), which STEP 1.7 could not assess with its permitted evidence? |
| CS-10.AVAILABILITY | NOT_ASSESSABLE | NOT_ASSESSABLE: CS-10.C1 | What evidence, if any, can PHASE 2 obtain to assess CS-10 (AVAILABILITY), which STEP 1.7 could not assess with its permitted evidence? |
| CS-10.OUTCOME | NOT_ASSESSABLE | NOT_ASSESSABLE: CS-10.C1 | What evidence, if any, can PHASE 2 obtain to assess CS-10 (OUTCOME), which STEP 1.7 could not assess with its permitted evidence? |
| CS-11.AVAILABILITY | NOT_ASSESSABLE | NOT_ASSESSABLE: CS-11.C1, CS-11.C2, CS-11.C3, CS-11.C4, CS-11.C5 | What evidence, if any, can PHASE 2 obtain to assess CS-11 (AVAILABILITY), which STEP 1.7 could not assess with its permitted evidence? |
| CS-11.OUTCOME | NOT_ASSESSABLE | NOT_ASSESSABLE: CS-11.C1, CS-11.C2, CS-11.C3, CS-11.C4, CS-11.C5 | What evidence, if any, can PHASE 2 obtain to assess CS-11 (OUTCOME), which STEP 1.7 could not assess with its permitted evidence? |
| CS-12.AVAILABILITY | NOT_ASSESSABLE | NOT_ASSESSABLE: CS-12.C1, CS-12.C2 | What evidence, if any, can PHASE 2 obtain to assess CS-12 (AVAILABILITY), which STEP 1.7 could not assess with its permitted evidence? |
| CS-12.OUTCOME | NOT_ASSESSABLE | NOT_ASSESSABLE: CS-12.C1, CS-12.C2 | What evidence, if any, can PHASE 2 obtain to assess CS-12 (OUTCOME), which STEP 1.7 could not assess with its permitted evidence? |
| CS-13.AVAILABILITY | — (mixed) | NOT_ASSESSABLE: CS-13.C2; NO_SIGNAL_OBSERVED: CS-13.C1 | How should the PHASE 2 feature-level audit examine the constituents of CS-13 (AVAILABILITY), whose STEP 1.7 statuses differ? |
| CS-13.OUTCOME | NOT_ASSESSABLE | NOT_ASSESSABLE: CS-13.C1, CS-13.C2 | What evidence, if any, can PHASE 2 obtain to assess CS-13 (OUTCOME), which STEP 1.7 could not assess with its permitted evidence? |
| CS-14.AVAILABILITY | NOT_ASSESSABLE | NOT_ASSESSABLE: CS-14.C1 | What evidence, if any, can PHASE 2 obtain to assess CS-14 (AVAILABILITY), which STEP 1.7 could not assess with its permitted evidence? |
| CS-14.OUTCOME | NOT_ASSESSABLE | NOT_ASSESSABLE: CS-14.C1 | What evidence, if any, can PHASE 2 obtain to assess CS-14 (OUTCOME), which STEP 1.7 could not assess with its permitted evidence? |
| CS-15.AVAILABILITY | NOT_ASSESSABLE | NOT_ASSESSABLE: CS-15.C1 | What evidence, if any, can PHASE 2 obtain to assess CS-15 (AVAILABILITY), which STEP 1.7 could not assess with its permitted evidence? |
| CS-15.OUTCOME | NOT_ASSESSABLE | NOT_ASSESSABLE: CS-15.C1 | What evidence, if any, can PHASE 2 obtain to assess CS-15 (OUTCOME), which STEP 1.7 could not assess with its permitted evidence? |
| CS-16.AVAILABILITY | NOT_ASSESSABLE | NOT_ASSESSABLE: CS-16.C1, CS-16.C2, CS-16.C3 | What evidence, if any, can PHASE 2 obtain to assess CS-16 (AVAILABILITY), which STEP 1.7 could not assess with its permitted evidence? |
| CS-16.OUTCOME | NOT_ASSESSABLE | NOT_ASSESSABLE: CS-16.C1, CS-16.C2, CS-16.C3 | What evidence, if any, can PHASE 2 obtain to assess CS-16 (OUTCOME), which STEP 1.7 could not assess with its permitted evidence? |
| CS-17.AVAILABILITY | NOT_ASSESSABLE | NOT_ASSESSABLE: CS-17.C1, CS-17.C2 | What evidence, if any, can PHASE 2 obtain to assess CS-17 (AVAILABILITY), which STEP 1.7 could not assess with its permitted evidence? |
| CS-17.OUTCOME | NOT_ASSESSABLE | NOT_ASSESSABLE: CS-17.C1, CS-17.C2 | What evidence, if any, can PHASE 2 obtain to assess CS-17 (OUTCOME), which STEP 1.7 could not assess with its permitted evidence? |

### Raw columns without a STEP 1.7 status

Raw columns outside the STEP 1.7 register have NO LEAKAGE STATUS FROM STEP 1.7; they are never called NO_SIGNAL_OBSERVED.

181 (DV-5) = 218 (DV-3) − 37 (DV-4); the no-status set is the raw-column set minus the status set, and the two are disjoint.

| Table | Columns — NO LEAKAGE STATUS FROM STEP 1.7 |
|---|---|
| `application_train.csv` | `AMT_ANNUITY` (member of the CS-15 structural set only), `AMT_CREDIT` (member of the CS-15 structural set only), `AMT_GOODS_PRICE` (member of the CS-15 structural set only), `AMT_INCOME_TOTAL` (member of the CS-15 structural set only), `APARTMENTS_AVG` (member of the CS-15 structural set only), `APARTMENTS_MEDI` (member of the CS-15 structural set only), `APARTMENTS_MODE` (member of the CS-15 structural set only), `BASEMENTAREA_AVG` (member of the CS-15 structural set only), `BASEMENTAREA_MEDI` (member of the CS-15 structural set only), `BASEMENTAREA_MODE` (member of the CS-15 structural set only), `CNT_CHILDREN` (member of the CS-15 structural set only), `CNT_FAM_MEMBERS` (member of the CS-15 structural set only), `CODE_GENDER` (member of the CS-15 structural set only), `COMMONAREA_AVG` (member of the CS-15 structural set only), `COMMONAREA_MEDI` (member of the CS-15 structural set only), `COMMONAREA_MODE` (member of the CS-15 structural set only), `DAYS_BIRTH` (member of the CS-15 structural set only), `DAYS_EMPLOYED` (member of the CS-15 structural set only), `DAYS_ID_PUBLISH` (member of the CS-15 structural set only), `DAYS_LAST_PHONE_CHANGE` (member of the CS-15 structural set only), `DAYS_REGISTRATION` (member of the CS-15 structural set only), `ELEVATORS_AVG` (member of the CS-15 structural set only), `ELEVATORS_MEDI` (member of the CS-15 structural set only), `ELEVATORS_MODE` (member of the CS-15 structural set only), `EMERGENCYSTATE_MODE` (member of the CS-15 structural set only), `ENTRANCES_AVG` (member of the CS-15 structural set only), `ENTRANCES_MEDI` (member of the CS-15 structural set only), `ENTRANCES_MODE` (member of the CS-15 structural set only), `FLAG_CONT_MOBILE` (member of the CS-15 structural set only), `FLAG_DOCUMENT_10` (member of the CS-15 structural set only), `FLAG_DOCUMENT_11` (member of the CS-15 structural set only), `FLAG_DOCUMENT_12` (member of the CS-15 structural set only), `FLAG_DOCUMENT_13` (member of the CS-15 structural set only), `FLAG_DOCUMENT_14` (member of the CS-15 structural set only), `FLAG_DOCUMENT_15` (member of the CS-15 structural set only), `FLAG_DOCUMENT_16` (member of the CS-15 structural set only), `FLAG_DOCUMENT_17` (member of the CS-15 structural set only), `FLAG_DOCUMENT_18` (member of the CS-15 structural set only), `FLAG_DOCUMENT_19` (member of the CS-15 structural set only), `FLAG_DOCUMENT_2` (member of the CS-15 structural set only), `FLAG_DOCUMENT_20` (member of the CS-15 structural set only), `FLAG_DOCUMENT_21` (member of the CS-15 structural set only), `FLAG_DOCUMENT_3` (member of the CS-15 structural set only), `FLAG_DOCUMENT_4` (member of the CS-15 structural set only), `FLAG_DOCUMENT_5` (member of the CS-15 structural set only), `FLAG_DOCUMENT_6` (member of the CS-15 structural set only), `FLAG_DOCUMENT_7` (member of the CS-15 structural set only), `FLAG_DOCUMENT_8` (member of the CS-15 structural set only), `FLAG_DOCUMENT_9` (member of the CS-15 structural set only), `FLAG_EMAIL` (member of the CS-15 structural set only), `FLAG_EMP_PHONE` (member of the CS-15 structural set only), `FLAG_MOBIL` (member of the CS-15 structural set only), `FLAG_OWN_CAR` (member of the CS-15 structural set only), `FLAG_OWN_REALTY` (member of the CS-15 structural set only), `FLAG_PHONE` (member of the CS-15 structural set only), `FLAG_WORK_PHONE` (member of the CS-15 structural set only), `FLOORSMAX_AVG` (member of the CS-15 structural set only), `FLOORSMAX_MEDI` (member of the CS-15 structural set only), `FLOORSMAX_MODE` (member of the CS-15 structural set only), `FLOORSMIN_AVG` (member of the CS-15 structural set only), `FLOORSMIN_MEDI` (member of the CS-15 structural set only), `FLOORSMIN_MODE` (member of the CS-15 structural set only), `FONDKAPREMONT_MODE` (member of the CS-15 structural set only), `HOUR_APPR_PROCESS_START` (member of the CS-15 structural set only), `HOUSETYPE_MODE` (member of the CS-15 structural set only), `LANDAREA_AVG` (member of the CS-15 structural set only), `LANDAREA_MEDI` (member of the CS-15 structural set only), `LANDAREA_MODE` (member of the CS-15 structural set only), `LIVE_CITY_NOT_WORK_CITY` (member of the CS-15 structural set only), `LIVE_REGION_NOT_WORK_REGION` (member of the CS-15 structural set only), `LIVINGAPARTMENTS_AVG` (member of the CS-15 structural set only), `LIVINGAPARTMENTS_MEDI` (member of the CS-15 structural set only), `LIVINGAPARTMENTS_MODE` (member of the CS-15 structural set only), `LIVINGAREA_AVG` (member of the CS-15 structural set only), `LIVINGAREA_MEDI` (member of the CS-15 structural set only), `LIVINGAREA_MODE` (member of the CS-15 structural set only), `NAME_CONTRACT_TYPE` (member of the CS-15 structural set only), `NAME_EDUCATION_TYPE` (member of the CS-15 structural set only), `NAME_FAMILY_STATUS` (member of the CS-15 structural set only), `NAME_HOUSING_TYPE` (member of the CS-15 structural set only), `NAME_INCOME_TYPE` (member of the CS-15 structural set only), `NAME_TYPE_SUITE` (member of the CS-15 structural set only), `NONLIVINGAPARTMENTS_AVG` (member of the CS-15 structural set only), `NONLIVINGAPARTMENTS_MEDI` (member of the CS-15 structural set only), `NONLIVINGAPARTMENTS_MODE` (member of the CS-15 structural set only), `NONLIVINGAREA_AVG` (member of the CS-15 structural set only), `NONLIVINGAREA_MEDI` (member of the CS-15 structural set only), `NONLIVINGAREA_MODE` (member of the CS-15 structural set only), `OCCUPATION_TYPE` (member of the CS-15 structural set only), `ORGANIZATION_TYPE` (member of the CS-15 structural set only), `OWN_CAR_AGE` (member of the CS-15 structural set only), `REGION_POPULATION_RELATIVE` (member of the CS-15 structural set only), `REGION_RATING_CLIENT` (member of the CS-15 structural set only), `REGION_RATING_CLIENT_W_CITY` (member of the CS-15 structural set only), `REG_CITY_NOT_LIVE_CITY` (member of the CS-15 structural set only), `REG_CITY_NOT_WORK_CITY` (member of the CS-15 structural set only), `REG_REGION_NOT_LIVE_REGION` (member of the CS-15 structural set only), `REG_REGION_NOT_WORK_REGION` (member of the CS-15 structural set only), `TARGET` (label column (identified by its dictionary description)), `TOTALAREA_MODE` (member of the CS-15 structural set only), `WALLSMATERIAL_MODE` (member of the CS-15 structural set only), `WEEKDAY_APPR_PROCESS_START` (member of the CS-15 structural set only), `YEARS_BEGINEXPLUATATION_AVG` (member of the CS-15 structural set only), `YEARS_BEGINEXPLUATATION_MEDI` (member of the CS-15 structural set only), `YEARS_BEGINEXPLUATATION_MODE` (member of the CS-15 structural set only), `YEARS_BUILD_AVG` (member of the CS-15 structural set only), `YEARS_BUILD_MEDI` (member of the CS-15 structural set only), `YEARS_BUILD_MODE` (member of the CS-15 structural set only) |
| `bureau.csv` | `AMT_ANNUITY`, `AMT_CREDIT_MAX_OVERDUE`, `CNT_CREDIT_PROLONG`, `CREDIT_CURRENCY`, `CREDIT_DAY_OVERDUE`, `CREDIT_TYPE`, `DAYS_ENDDATE_FACT`, `SK_ID_CURR` |
| `bureau_balance.csv` | `SK_ID_BUREAU`, `STATUS` |
| `previous_application.csv` | `AMT_ANNUITY`, `AMT_APPLICATION`, `AMT_CREDIT`, `AMT_DOWN_PAYMENT`, `AMT_GOODS_PRICE`, `CHANNEL_TYPE`, `CNT_PAYMENT`, `FLAG_LAST_APPL_PER_CONTRACT`, `HOUR_APPR_PROCESS_START`, `NAME_CASH_LOAN_PURPOSE`, `NAME_CLIENT_TYPE`, `NAME_CONTRACT_TYPE`, `NAME_GOODS_CATEGORY`, `NAME_PAYMENT_TYPE`, `NAME_PORTFOLIO`, `NAME_PRODUCT_TYPE`, `NAME_SELLER_INDUSTRY`, `NAME_TYPE_SUITE`, `NAME_YIELD_GROUP`, `NFLAG_INSURED_ON_APPROVAL`, `NFLAG_LAST_APPL_IN_DAY`, `PRODUCT_COMBINATION`, `RATE_DOWN_PAYMENT`, `RATE_INTEREST_PRIMARY`, `RATE_INTEREST_PRIVILEGED`, `SELLERPLACE_AREA`, `SK_ID_CURR`, `WEEKDAY_APPR_PROCESS_START` |
| `installments_payments.csv` | `AMT_INSTALMENT`, `AMT_PAYMENT`, `NUM_INSTALMENT_NUMBER`, `NUM_INSTALMENT_VERSION`, `SK_ID_CURR`, `SK_ID_PREV` |
| `POS_CASH_balance.csv` | `CNT_INSTALMENT`, `CNT_INSTALMENT_FUTURE`, `NAME_CONTRACT_STATUS`, `SK_DPD`, `SK_DPD_DEF`, `SK_ID_CURR`, `SK_ID_PREV` |
| `credit_card_balance.csv` | `AMT_BALANCE`, `AMT_CREDIT_LIMIT_ACTUAL`, `AMT_DRAWINGS_ATM_CURRENT`, `AMT_DRAWINGS_CURRENT`, `AMT_DRAWINGS_OTHER_CURRENT`, `AMT_DRAWINGS_POS_CURRENT`, `AMT_INST_MIN_REGULARITY`, `AMT_PAYMENT_CURRENT`, `AMT_PAYMENT_TOTAL_CURRENT`, `AMT_RECEIVABLE_PRINCIPAL`, `AMT_RECIVABLE`, `AMT_TOTAL_RECEIVABLE`, `CNT_DRAWINGS_ATM_CURRENT`, `CNT_DRAWINGS_CURRENT`, `CNT_DRAWINGS_OTHER_CURRENT`, `CNT_DRAWINGS_POS_CURRENT`, `CNT_INSTALMENT_MATURE_CUM`, `NAME_CONTRACT_STATUS`, `SK_DPD`, `SK_DPD_DEF`, `SK_ID_CURR`, `SK_ID_PREV` |

## 8. Carry-forward register

The category of a carry-forward item is a source-level default, not a semantic classification.

| Item | Category | Title | Tables | Source records | Why unresolved | PHASE 2 boundary | Owner decision | Blocks PHASE 2 start |
|---|---|---|---|---|---|---|---|---|
| CF-365243 | SEMANTIC | The value 365243 keeps the status [CHƯA XÁC ĐỊNH] | ALL | H-10.U3, H-6.r3, H-9.365243 | unresolved in the cited sources | carried as unresolved; no decision is taken in STEP 1.8 | required | no |
| CF-D1 | TEMPORAL | D1 - MONTHS_BALANCE value 0 across the three tables | ALL | H-10.U6, H-8.D1 | unresolved in the cited sources | carried as unresolved; no decision is taken in STEP 1.8 | — | no |
| CF-D6 | TEMPORAL | D6 - one reference point for every application_train DAYS_ column | ALL | H-10.U7, H-8.D6 | unresolved in the cited sources | carried as unresolved; no decision is taken in STEP 1.8 | — | no |
| CF-DCL-2 | GOVERNANCE | important business columns are not defined | ALL | DCL-2 | the roadmap criterion names important columns but no source defines them | no importance ranking is derived; the raw-column coverage universe is not a substitute | required | no |
| CF-DCL-3 | STRUCTURAL | orphan SK_ID_CURR in auxiliary tables; origin not investigated | ALL | DCL-3 | SK_ID_CURR values of auxiliary tables that are absent from application_train | their origin is not investigated; the excluded test file is not opened (DEC-005) | — | no |
| CF-DCL-4 | STRUCTURAL | per-customer K5 counts include IDs outside application_train | ALL | DCL-4 | per-customer K5 counts cover every SK_ID_CURR present in the auxiliary table | not read as distributions over application_train customers | — | no |
| CF-H-1.r3 | DATA_QUALITY | Anomaly inventory kèm bằng chứng | APP | H-1.r3 | handed to PHASE 2 by the source table; not settled within PHASE 1 | an input to PHASE 2, not a decision; PHASE 2 records its own decision and evidence | — | no |
| CF-H-1.r4 | DATA_QUALITY | Bảng missingness đầy đủ — **đầu vào** cho quyết định, không phải quyết định | APP | H-1.r4 | handed to PHASE 2 by the source table; not settled within PHASE 1 | an input to PHASE 2, not a decision; PHASE 2 records its own decision and evidence | — | no |
| CF-H-1.r5 | DATA_QUALITY | Thống kê phân phối | APP | H-1.r5 | handed to PHASE 2 by the source table; not settled within PHASE 1 | an input to PHASE 2, not a decision; PHASE 2 records its own decision and evidence | — | no |
| CF-H-1.r7 | DATA_QUALITY | Quan hệ cộng/trừ giữa các cột — cần đọc thủ công, từ điển không khai báo máy đọc được | APP | H-1.r7 | handed to PHASE 2 by the source table; not settled within PHASE 1 | an input to PHASE 2, not a decision; PHASE 2 records its own decision and evidence | — | no |
| CF-H-10.U1 | TEMPORAL | U1 - DAYS_ sign convention not published; not inferred from MONTHS_BALANCE (P2) | ALL | H-10.U1 | listed as unresolved by the STEP 1.7 contract | carried as unresolved; PHASE 2 does not infer an answer | — | no |
| CF-H-10.U2 | TEMPORAL | U2 - outcome window: X and Y of the outcome description not published | ALL | H-10.U2 | listed as unresolved by the STEP 1.7 contract | carried as unresolved; PHASE 2 does not infer an answer | — | no |
| CF-H-10.U4 | TEMPORAL | U4 - observation time of the 'Current' bureau columns | ALL | H-10.U4 | listed as unresolved by the STEP 1.7 contract | carried as unresolved; PHASE 2 does not infer an answer | — | no |
| CF-H-10.U5 | TEMPORAL | U5 - availability time and construction of EXT_SOURCE_1/2/3 | ALL | H-10.U5 | listed as unresolved by the STEP 1.7 contract | carried as unresolved; PHASE 2 does not infer an answer | — | no |
| CF-H-10.U9 | TEMPORAL | U9 - STEP 1.6 discrepancies D1–D8, all UNRESOLVED | ALL | H-10.U9 | listed as unresolved by the STEP 1.7 contract | carried as unresolved; PHASE 2 does not infer an answer | — | no |
| CF-H-11.AS_OF_UNANCHORED | LEAKAGE | AS_OF_UNANCHORED - The word 'Current' names no reference instant; this is insufficient timing evidence, not a signal (Q2). | BUR | H-11.AS_OF_UNANCHORED | recorded during the STEP 1.7 build as the reason for its statuses | the related statuses stay as recorded; the reason is not treated as a verdict | — | no |
| CF-H-11.CONTRADICTED_DAYS | LEAKAGE | CONTRADICTED_DAYS - The published timing statement is contradicted by the raw data; the contradicting values cannot be positioned because the DAYS_ sign convention is UNRESOLVED (U1). | BUR | H-11.CONTRADICTED_DAYS | recorded during the STEP 1.7 build as the reason for its statuses | the related statuses stay as recorded; the reason is not treated as a verdict | — | no |
| CF-H-11.CONTRADICTED_MONTHS | LEAKAGE | CONTRADICTED_MONTHS - Values at 0 lie beyond the period the description calls the freshest (D1); 0 is not read as the application month (C3). | BB | H-11.CONTRADICTED_MONTHS | recorded during the STEP 1.7 build as the reason for its statuses | the related statuses stay as recorded; the reason is not treated as a verdict | — | no |
| CF-H-11.EVENT_UNRESOLVED | LEAKAGE | EVENT_UNRESOLVED - The description gives event timing relative to the current application but does not establish whether the event is scheduled or realized (Q5, C2). | PREV | H-11.EVENT_UNRESOLVED | recorded during the STEP 1.7 build as the reason for its statuses | the related statuses stay as recorded; the reason is not treated as a verdict | — | no |
| CF-H-11.IDENTICAL_ROWS | LEAKAGE | IDENTICAL_ROWS - Different outcomes cannot be compared without TARGET, and the structural row comparison is deferred (see the deferred item); the column set is one structural/key unit (R1). | APP | H-11.IDENTICAL_ROWS | recorded during the STEP 1.7 build as the reason for its statuses | the related statuses stay as recorded; the reason is not treated as a verdict | — | no |
| CF-H-11.KEY_ROLE | LEAKAGE | KEY_ROLE - An identifier or key role is not by itself a signal (A5); no permitted check assesses whether the coding carries outcome or timing information. | APP, BUR, PREV | H-11.KEY_ROLE | recorded during the STEP 1.7 build as the reason for its statuses | the related statuses stay as recorded; the reason is not treated as a verdict | — | no |
| CF-H-11.NO_TIMING | LEAKAGE | NO_TIMING - The description carries no timing wording; availability at the application is not established. | APP, BUR, PREV | H-11.NO_TIMING | recorded during the STEP 1.7 build as the reason for its statuses | the related statuses stay as recorded; the reason is not treated as a verdict | — | no |
| CF-H-11.OUTCOME_EVENTS | LEAKAGE | OUTCOME_EVENTS - The published wording ties the column to default or payment-difficulty events and does not place them before the application; the outcome window of the current loan is unpublished (U2). | APP, BUR | H-11.OUTCOME_EVENTS | recorded during the STEP 1.7 build as the reason for its statuses | the related statuses stay as recorded; the reason is not treated as a verdict | — | no |
| CF-H-11.OUTCOME_TIMING | LEAKAGE | OUTCOME_TIMING - No permitted source establishes when this information is fixed relative to the outcome of the current loan; the outcome window is unpublished (U2) and the TARGET description is not used to infer timing (Q1). | APP, BUR, BB, PREV, INST, POS, CARD | H-11.OUTCOME_TIMING | recorded during the STEP 1.7 build as the reason for its statuses | the related statuses stay as recorded; the reason is not treated as a verdict | — | no |
| CF-H-11.PER_TABLE_NO_POINT | LEAKAGE | PER_TABLE_NO_POINT - The table's own description names only the freshest period, -1, not where the application point lies (A2, Q3). | CARD | H-11.PER_TABLE_NO_POINT | recorded during the STEP 1.7 build as the reason for its statuses | the related statuses stay as recorded; the reason is not treated as a verdict | — | no |
| CF-H-11.REALIZED_ONE_SIDE | LEAKAGE | REALIZED_ONE_SIDE - The event is published as realized, but every non-missing value lies on one side of zero and the DAYS_ sign convention is UNRESOLVED (U1), so its position relative to the application cannot be established. | INST | H-11.REALIZED_ONE_SIDE | recorded during the STEP 1.7 build as the reason for its statuses | the related statuses stay as recorded; the reason is not treated as a verdict | — | no |
| CF-H-11.SAME_PERSON | LEAKAGE | SAME_PERSON - Same-person linkage across SK_ID_CURR is NOT_TESTABLE; no identity inference is made (OD-L). | APP | H-11.SAME_PERSON | recorded during the STEP 1.7 build as the reason for its statuses | the related statuses stay as recorded; the reason is not treated as a verdict | — | no |
| CF-H-11.SCHEDULED_NO_AS_OF | LEAKAGE | SCHEDULED_NO_AS_OF - Scheduled or expected wording without an as-of-application statement; availability is not inferred from it (A4), and a future position is not a signal (OD-F). | PREV, INST | H-11.SCHEDULED_NO_AS_OF | recorded during the STEP 1.7 build as the reason for its statuses | the related statuses stay as recorded; the reason is not treated as a verdict | — | no |
| CF-H-11.ZERO_NOT_DEFINED | LEAKAGE | ZERO_NOT_DEFINED - The column's own description does not state what the value 0 denotes, so records at 0 are not read as the reference day (Q4, A1). | BUR, PREV | H-11.ZERO_NOT_DEFINED | recorded during the STEP 1.7 build as the reason for its statuses | the related statuses stay as recorded; the reason is not treated as a verdict | — | no |
| CF-H-2.r3 | DATA_QUALITY | Anomaly inventory kèm bằng chứng | BUR, BB | H-2.r3 | handed to PHASE 2 by the source table; not settled within PHASE 1 | an input to PHASE 2, not a decision; PHASE 2 records its own decision and evidence | — | no |
| CF-H-2.r4 | DATA_QUALITY | Hạn chế phương pháp của G1 trên biến nhị phân và biến bị chặn | BUR, BB | H-2.r4 | handed to PHASE 2 by the source table; not settled within PHASE 1 | an input to PHASE 2, not a decision; PHASE 2 records its own decision and evidence | — | no |
| CF-H-2.r5 | DATA_QUALITY | Bảng missingness — **đầu vào** cho quyết định, không phải quyết định | BUR, BB | H-2.r5 | handed to PHASE 2 by the source table; not settled within PHASE 1 | an input to PHASE 2, not a decision; PHASE 2 records its own decision and evidence | — | no |
| CF-H-2.r6 | DATA_QUALITY | Quan hệ hai tầng và cardinality K5a/K5b — đầu vào cho thiết kế tổng hợp | BUR, BB | H-2.r6 | handed to PHASE 2 by the source table; not settled within PHASE 1 | an input to PHASE 2, not a decision; PHASE 2 records its own decision and evidence | — | no |
| CF-H-2.r8 | DATA_QUALITY | Quan hệ cộng/trừ giữa các cột — cần đọc thủ công | BUR, BB | H-2.r8 | handed to PHASE 2 by the source table; not settled within PHASE 1 | an input to PHASE 2, not a decision; PHASE 2 records its own decision and evidence | — | no |
| CF-H-3.r1 | DATA_QUALITY | Ý nghĩa nghiệp vụ của nhiều dòng cùng bộ ba khóa ứng viên — `[CHƯA XÁC ĐỊNH]` | PREV, INST | H-3.r1 | handed to PHASE 2 by the source table; not settled within PHASE 1 | an input to PHASE 2, not a decision; PHASE 2 records its own decision and evidence | — | no |
| CF-H-3.r3 | DATA_QUALITY | Anomaly inventory kèm bằng chứng | PREV, INST | H-3.r3 | handed to PHASE 2 by the source table; not settled within PHASE 1 | an input to PHASE 2, not a decision; PHASE 2 records its own decision and evidence | — | no |
| CF-H-3.r4 | DATA_QUALITY | Hạn chế phương pháp của G1 trên biến nhị phân và biến bị chặn | PREV, INST | H-3.r4 | handed to PHASE 2 by the source table; not settled within PHASE 1 | an input to PHASE 2, not a decision; PHASE 2 records its own decision and evidence | — | no |
| CF-H-3.r5 | DATA_QUALITY | Bảng missingness — **đầu vào** cho quyết định, không phải quyết định | PREV, INST | H-3.r5 | handed to PHASE 2 by the source table; not settled within PHASE 1 | an input to PHASE 2, not a decision; PHASE 2 records its own decision and evidence | — | no |
| CF-H-3.r6 | DATA_QUALITY | Cardinality K5a/K5b — đầu vào cho thiết kế tổng hợp | PREV, INST | H-3.r6 | handed to PHASE 2 by the source table; not settled within PHASE 1 | an input to PHASE 2, not a decision; PHASE 2 records its own decision and evidence | — | no |
| CF-H-3.r8 | DATA_QUALITY | Quan hệ cộng/trừ giữa các cột — cần đọc thủ công | PREV, INST | H-3.r8 | handed to PHASE 2 by the source table; not settled within PHASE 1 | an input to PHASE 2, not a decision; PHASE 2 records its own decision and evidence | — | no |
| CF-H-4.r1 | DATA_QUALITY | Ngữ nghĩa `NaN` ở mọi khối của cả hai bảng — `[CHƯA XÁC ĐỊNH]` | POS, CARD | H-4.r1 | handed to PHASE 2 by the source table; not settled within PHASE 1 | an input to PHASE 2, not a decision; PHASE 2 records its own decision and evidence | — | no |
| CF-H-4.r2 | DATA_QUALITY | Ngữ nghĩa giá trị âm ở cột tiền `credit_card_balance` — `[CHƯA XÁC ĐỊNH]` | POS, CARD | H-4.r2 | handed to PHASE 2 by the source table; not settled within PHASE 1 | an input to PHASE 2, not a decision; PHASE 2 records its own decision and evidence | — | no |
| CF-H-4.r3 | DATA_QUALITY | Ngữ nghĩa mode bằng 0 ở các cột được G1 sàng lọc | POS, CARD | H-4.r3 | handed to PHASE 2 by the source table; not settled within PHASE 1 | an input to PHASE 2, not a decision; PHASE 2 records its own decision and evidence | — | no |
| CF-H-4.r5 | DATA_QUALITY | Nguyên nhân các chuỗi tháng có lỗ hổng | POS, CARD | H-4.r5 | handed to PHASE 2 by the source table; not settled within PHASE 1 | an input to PHASE 2, not a decision; PHASE 2 records its own decision and evidence | — | no |
| CF-H-4.r6 | DATA_QUALITY | Nguyên nhân mức chồng lấn `SK_ID_PREV` giữa hai bảng | POS, CARD | H-4.r6 | handed to PHASE 2 by the source table; not settled within PHASE 1 | an input to PHASE 2, not a decision; PHASE 2 records its own decision and evidence | — | no |
| CF-H-4.r7 | DATA_QUALITY | Anomaly inventory kèm bằng chứng | POS, CARD | H-4.r7 | handed to PHASE 2 by the source table; not settled within PHASE 1 | an input to PHASE 2, not a decision; PHASE 2 records its own decision and evidence | — | no |
| CF-H-4.r8 | DATA_QUALITY | Bảng missingness — **đầu vào** cho quyết định, không phải quyết định | POS, CARD | H-4.r8 | handed to PHASE 2 by the source table; not settled within PHASE 1 | an input to PHASE 2, not a decision; PHASE 2 records its own decision and evidence | — | no |
| CF-H-5.r4 | SEMANTIC | Làm sạch, impute, encoding, tổng hợp, feature engineering | ALL | H-5.r4 | handed to PHASE 2 by the source table; not settled within PHASE 1 | an input to PHASE 2, not a decision; PHASE 2 records its own decision and evidence | — | no |
| CF-H-6.r4 | TEMPORAL | Decision on handling unexpected positive values and extreme lower bounds | ALL | H-6.r4 | handed to PHASE 2 by the source table; not settled within PHASE 1 | an input to PHASE 2, not a decision; PHASE 2 records its own decision and evidence | — | no |
| CF-H-7.r2 | GOVERNANCE | Chưa có cơ chế cưỡng chế niêm phong Holdout | ALL | H-7.r2 | handed to PHASE 2 by the source table; not settled within PHASE 1 | an input to PHASE 2, not a decision; PHASE 2 records its own decision and evidence | — | no |
| CF-H-8.D2 | TEMPORAL | D2 - DAYS_CREDIT_UPDATE has positive values (UNRESOLVED) | BUR | H-8.D2 | resolution_status UNRESOLVED in evidence 05 | no semantic transfer and no inference beyond the published statements (STEP 1.6 rules) | — | no |
| CF-H-8.D3 | TEMPORAL | D3 - DAYS_CREDIT_ENDDATE is published as a remaining duration (UNRESOLVED) | BUR | H-8.D3 | resolution_status UNRESOLVED in evidence 05 | no semantic transfer and no inference beyond the published statements (STEP 1.6 rules) | — | no |
| CF-H-8.D4 | TEMPORAL | D4 - DAYS_ENTRY_PAYMENT reaches further back than DAYS_INSTALMENT (UNRESOLVED) | ALL | H-8.D4 | resolution_status UNRESOLVED in evidence 05 | no semantic transfer and no inference beyond the published statements (STEP 1.6 rules) | — | no |
| CF-H-8.D5 | TEMPORAL | D5 - Extreme lower bounds in bureau (UNRESOLVED) | ALL | H-8.D5 | resolution_status UNRESOLVED in evidence 05 | no semantic transfer and no inference beyond the published statements (STEP 1.6 rules) | — | no |
| CF-H-8.D7 | TEMPORAL | D7 - DAYS_BIRTH is published as an age but every value is negative (UNRESOLVED) | APP | H-8.D7 | resolution_status UNRESOLVED in evidence 05 | no semantic transfer and no inference beyond the published statements (STEP 1.6 rules) | — | no |
| CF-H-8.D8 | TEMPORAL | D8 - DAYS_EMPLOYED has a positive subset (UNRESOLVED) | APP | H-8.D8 | resolution_status UNRESOLVED in evidence 05 | no semantic transfer and no inference beyond the published statements (STEP 1.6 rules) | — | no |
| CF-M-3 | STRUCTURAL | structural finding: M-3 is not zero | POS, PREV | M-3 | a structural finding of STEP 1.8 | structural finding only; escalated to the Owner; not a blocker by default | required | no |
| CF-M-4 | STRUCTURAL | structural finding: M-4 is not zero | CARD, PREV | M-4 | a structural finding of STEP 1.8 | structural finding only; escalated to the Owner; not a blocker by default | required | no |
| CF-N2 | DEFERRED | N2 - structural row comparison, PENDING / DEFERRED | ALL | H-10.U10, H-13.N2 | unresolved in the cited sources | carried as unresolved; no decision is taken in STEP 1.8 | required | no |
| CF-NA | LEAKAGE | NOT_ASSESSABLE dimension assessments of STEP 1.7 | APP, BUR, BB, PREV, INST, POS, CARD | H-14.CS-01.C1.AVAILABILITY, H-14.CS-01.C1.OUTCOME, H-14.CS-01.C2.AVAILABILITY … H-14.CS-17.C2.OUTCOME | statuses of STEP 1.7 dimension assessments | carried exactly; features derived from these columns follow the PHASE 2 Entry Contract | — | no |
| CF-QUESTIONS | LEAKAGE | Questions handed to PHASE 2 by STEP 1.7 | APP, BUR, BB, PREV, INST, POS, CARD | H-12.CS-01.AVAILABILITY, H-12.CS-01.OUTCOME, H-12.CS-02.AVAILABILITY … H-12.CS-17.OUTCOME | questions STEP 1.7 handed to PHASE 2 | each question stays open until PHASE 2 answers it or records why it cannot | — | no |
| CF-SAME-PERSON | STRUCTURAL | Same person under several SK_ID_CURR - question for the split | ALL | DCL-5, H-10.U8 | unresolved in the cited sources | carried as unresolved; no decision is taken in STEP 1.8 | required | no |
| CF-SNE | LEAKAGE | SIGNAL_NOT_EXCLUDED dimension assessments of STEP 1.7 | APP, BUR, BB | H-14.CS-02.C1.OUTCOME, H-14.CS-02.C2.OUTCOME, H-14.CS-02.C3.OUTCOME … H-14.CS-07.C1.AVAILABILITY | statuses of STEP 1.7 dimension assessments | carried exactly; features derived from these columns follow the PHASE 2 Entry Contract | — | no |
| CF-THRESHOLD | GOVERNANCE | Leakage-threshold discrepancy between governance sources | ALL | DCL-1, H-10.U11, H-5.r5, H-6.r5 | unresolved in the cited sources | carried as unresolved; no decision is taken in STEP 1.8 | required | no |

Records consumed without carry-forward:

| Record | Classification | Text | Destination |
|---|---|---|---|
| H-1.r1 | CONSUMED_BY_EARLIER_STEP | Miền giá trị thực tế của các cột, để định nghĩa ngữ nghĩa thời gian | **STEP 1.6** |
| H-1.r2 | CONSUMED_BY_EARLIER_STEP | Các cột có giá trị âm — cột nào hợp lệ theo ngữ nghĩa cần STEP 1.6 phán định | **STEP 1.6** |
| H-1.r6 | CONSUMED_BY_STEP_1_8 | `SK_ID_CURR` phân biệt = 307.511 — mẫu số của bảng độ phủ | **STEP 1.8** |
| H-2.r1 | CONSUMED_BY_EARLIER_STEP | Miền giá trị `MONTHS_BALANCE`, `DAYS_CREDIT`, `DAYS_CREDIT_ENDDATE`, `DAYS_ENDDATE_FACT`, `DAYS_CREDIT_UPDATE` — để định nghĩa ngữ nghĩa thời gian | **STEP 1.6** |
| H-2.r2 | CONSUMED_BY_EARLIER_STEP | Các cột có giá trị âm — cột nào hợp lệ theo ngữ nghĩa cần STEP 1.6 phán định | **STEP 1.6** |
| H-2.r7 | CONSUMED_BY_STEP_1_8 | Độ phủ K8a = 305.811, K8b = 134.542 — mẫu số bảng độ phủ | **STEP 1.8** |
| H-3.r2 | CONSUMED_BY_EARLIER_STEP | Miền giá trị tám cột `DAYS_*` — để định nghĩa ngữ nghĩa thời gian | **STEP 1.6** |
| H-3.r7 | CONSUMED_BY_STEP_1_8 | Độ phủ K8a = 291.057, K8b = 291.643 — mẫu số bảng độ phủ | **STEP 1.8** |
| H-4.r4 | CONSUMED_BY_EARLIER_STEP | Miền giá trị `MONTHS_BALANCE` — để định nghĩa ngữ nghĩa thời gian | **STEP 1.6** |
| H-4.r9 | CONSUMED_BY_STEP_1_8 | Độ phủ K8a = 289.444, K8b = 86.905 — mẫu số bảng độ phủ | **STEP 1.8** |
| H-5.r1 | CONSUMED_BY_EARLIER_STEP | **Ngữ nghĩa thời gian** — cột nào là cột thời gian, mốc quy chiếu, chiều đếm | **STEP 1.6** |
| H-5.r2 | CONSUMED_BY_EARLIER_STEP | Bằng chứng và kết luận về rò rỉ | **STEP 1.7** |
| H-5.r3 | CONSUMED_BY_EARLIER_STEP | Thống kê mô tả, missing, anomaly, phân bố | STEP 1.2–1.5 |
| H-6.r1 | CONSUMED_BY_EARLIER_STEP | Leakage conclusions | **STEP 1.7** |
| H-6.r2 | CONSUMED_BY_STEP_1_8 | Consolidated coverage table across all keys | **STEP 1.8** |
| H-6.r6 | NO_DESTINATION | Every operation in §14 | — |
| H-7.r1 | CONSUMED_BY_EARLIER_STEP | `tests/` chưa bảo vệ `SEED`, `HOLDOUT_RATIO`, `N_FOLDS` | **Đã xử lý ở STEP 1.0** — `tests/test_config.py`, 3 test |

Harvest sources: H-1 `docs/01-khao-sat-application-train.md` ## Bàn giao; H-2 `docs/02-khao-sat-bureau.md` ## Bàn giao; H-3 `docs/03-khao-sat-previous.md` ## 11. Hạn chế và bàn giao; H-4 `docs/04-khao-sat-pos-card.md` ## 12. Hạn chế và bàn giao; H-5 `docs/tu-dien-du-lieu.md` ## 9. Limitations / unresolved; H-6 `plans/260925-roadmap-phase-0-10/execution-contract-step-1-6.md` ## 2. Out of scope; H-7 `plans/260925-roadmap-phase-0-10/nhat-ky-thuc-thi.md` ### STEP 0.8 — Pre-Phase-1 Readiness Audit; H-8 evidence 05 `discrepancy_registry[]`; H-9 evidence 05 `value_365243; 06 value_365243_status`; H-10 evidence 06 `unresolved.contract[]`; H-11 evidence 06 `unresolved.build_recorded[]`; H-12 evidence 06 `candidate_summaries[].phase2_question`; H-13 evidence 06 `deferred`; H-14 evidence 06 `assessments[] (SIGNAL_NOT_EXCLUDED, NOT_ASSESSABLE)`.

Declared items: DCL-1 — leakage-threshold discrepancy between governance sources (`plans/260925-roadmap-phase-0-10/plan.md` `Ngưỡng cụ thể cho phạm vi 7 bảng sẽ chốt ở đầu PHASE 3`, `docs/quyet-dinh-da-chot.md` `ngưỡng này được xác định ở **PHASE 2**`, `docs/00-pham-vi-du-an.md` `\| 1 \| Ngưỡng cảnh báo rò rỉ cho phạm vi 7 bảng \| **2** \|`); DCL-2 — important business columns are not defined (`plans/260925-roadmap-phase-0-10/plan.md` `ý nghĩa nghiệp vụ của các cột quan trọng`); DCL-3 — orphan SK_ID_CURR in auxiliary tables; origin not investigated (`docs/evidence/02-khao-sat-bureau/evidence.json` `K.K6b_mo_coi_bureau_khong_co_o_application_train`, `docs/evidence/03-khao-sat-previous/evidence.json` `K.K6b_mo_coi_khach`, `docs/evidence/04-khao-sat-pos-card/evidence.json` `K.K6_mo_coi_khach`); DCL-4 — per-customer K5 counts include IDs outside application_train (`docs/evidence/02-khao-sat-bureau/evidence.json` `K.K5b_khoan_vay_moi_khach`, `docs/evidence/03-khao-sat-previous/evidence.json` `K.K5b_ho_so_moi_khach`); DCL-5 — same-person question for the PHASE 2 split (`docs/evidence/06-leakage-evidence/evidence.json` `constituents[CS-14.C1]`).

Neither DEC-030 nor plan.md overrides the other; STEP 1.8 does not state which source governs, sets no threshold, and leaves [CHƯA CHỐT] item 1 unchanged.

## 9. PHASE 2 Entry Contract

### A. PHASE 2 MAY USE

| ID | Statement | Sources | How PHASE 2 checks |
|---|---|---|---|
| PEC-A-01 | The customer coverage table of this report: M-1 and M-2 for bureau and bureau_balance, and the validated STEP 1.4/1.5 coverage values for the other tables. | `docs/evidence/07-phase-1-handoff/evidence.json` · `records.M-1`; `docs/evidence/07-phase-1-handoff/evidence.json` · `records.M-2` | read the records by ID from the STEP 1.8 evidence |
| PEC-A-02 | Key, grain and cardinality facts of the seven tables, as descriptive context. | `docs/evidence/02-khao-sat-bureau/evidence.json` · `K.K1_hat`; `docs/evidence/03-khao-sat-previous/evidence.json` · `K.K1_hat`; `docs/evidence/04-khao-sat-pos-card/evidence.json` · `K.K1_hat`; `docs/evidence/01-khao-sat-application-train/evidence.json` · `F` | cite the pinned evidence key; re-measure before relying on it in code |
| PEC-A-03 | The official column descriptions of the data dictionary, reconciled with the raw dictionary in this STEP. | `docs/tu-dien-du-lieu.md` · heading `7. Data dictionary chính thức`; `docs/evidence/07-phase-1-handoff/evidence.json` · `records.DR-8` | use the dictionary with DR-8 as its reconciliation record |
| PEC-A-04 | The STEP 1.6 temporal classification and its two axes. | `docs/evidence/05-temporal-semantics/evidence.json` · `inventory` | cite the classification of each column from evidence 05 |
| PEC-A-05 | The STEP 1.7 register as evidence, with its four statuses per dimension assessment. | `docs/evidence/06-leakage-evidence/evidence.json` · `assessments` | cite the assessment ID and its status |
| PEC-A-06 | The anomaly inventories and missingness tables of STEP 1.2 to 1.5 as inputs, not as decisions. | `docs/evidence/01-khao-sat-application-train/evidence.json` · `G.so_muc`; `docs/evidence/02-khao-sat-bureau/evidence.json` · `bang.bureau.G.so_muc` | record each PHASE 2 decision with its own evidence |
| PEC-A-07 | The structural relationship results M-3 to M-6. | `docs/evidence/07-phase-1-handoff/evidence.json` · `records.M-3`; `docs/evidence/07-phase-1-handoff/evidence.json` · `records.M-6` | read the records by ID from the STEP 1.8 evidence |

### B. PHASE 2 MUST PRESERVE

| ID | Statement | Sources | How PHASE 2 checks |
|---|---|---|---|
| PEC-B-01 | The four STEP 1.7 statuses are carried per dimension assessment and never collapsed. | `docs/evidence/06-leakage-evidence/evidence.json` · `enums.status` | every feature audit cites the STEP 1.7 status of its raw columns |
| PEC-B-02 | The STEP 1.7 boundary statements B1 and B2. | `docs/evidence/06-leakage-evidence/evidence.json` · `boundary_statements.B1`; `docs/evidence/06-leakage-evidence/evidence.json` · `boundary_statements.B2` | no PHASE 2 text contradicts them |
| PEC-B-03 | D1 to D8 stay UNRESOLVED unless new authoritative evidence is recorded. | `docs/evidence/05-temporal-semantics/evidence.json` · `discrepancy_registry` | a change of status cites its new evidence |
| PEC-B-04 | The value 365243 keeps the status [CHƯA XÁC ĐỊNH] until an Owner decision. | `docs/evidence/06-leakage-evidence/evidence.json` · `value_365243_status` | no handling is applied without that decision |
| PEC-B-05 | The eight [CHƯA CHỐT] groups stay open until decided at their PHASE (DEC-043). | `docs/00-pham-vi-du-an.md` · heading `13. Danh sách [CHƯA CHỐT]` | count the groups before and after each PHASE 2 STEP |
| PEC-B-06 | The conflict principle of the STEP 1.8 contract. | `plans/260925-roadmap-phase-0-10/execution-contract-step-1-8.md` · text `Historical and governance conflicts are preserved and surfaced` | a governance conflict is escalated, never resolved implicitly |
| PEC-B-07 | DEC-028: the Holdout is separated first in PHASE 2 and sealed before any target-conditioned operation; it is opened exactly once in PHASE 4. | `docs/quyet-dinh-da-chot.md` · heading `DEC-028 — Niêm phong Holdout, mở đúng một lần` | the split is committed before the first target-conditioned operation |
| PEC-B-08 | DEC-029: preprocessing is fitted inside each fold-train. | `docs/quyet-dinh-da-chot.md` · heading `DEC-029 — Tiền xử lý fit bên trong từng fold-train` | no statistic of STEP 1.1 to 1.8 is used as a fitted parameter |
| PEC-B-09 | DEC-039: CODE_GENDER stays outside the model feature set. | `docs/quyet-dinh-da-chot.md` · heading `DEC-039 — `CODE_GENDER` tách riêng cho fairness audit` | the feature contract excludes it |
| PEC-B-10 | DEC-041 and DEC-045: 20/80 split, 5-fold stratified CV on Development, seed 42. | `docs/quyet-dinh-da-chot.md` · heading `DEC-041 — Tách dữ liệu 20/80 và 5-fold Stratified CV`; `docs/quyet-dinh-da-chot.md` · heading `DEC-045 — Random seed chính thức` | the split artifact records these parameters |
| PEC-B-11 | bureau_balance reaches customers only through bureau. | `docs/02-khao-sat-bureau.md` · text `**`bureau_balance` KHÔNG có cột `SK_ID_CURR`.**` | aggregation goes month to loan to customer |
| PEC-B-12 | The OQ-6 audit rule for SIGNAL_NOT_EXCLUDED columns. | `plans/260925-roadmap-phase-0-10/execution-contract-step-1-8.md` · heading `15. Leakage handoff rules` | each affected feature has an audit record before the feature contract |
| PEC-B-13 | P3: an arithmetic reconstruction is never labelled REUSED. | `plans/260925-roadmap-phase-0-10/execution-contract-step-1-8.md` · heading `8. Provenance rules` | every PHASE 2 number keeps one of the three provenance classes |
| PEC-B-14 | Historical STEP 1.1 to 1.8 artifacts are immutable; corrections use erratum, NEW measurement and provenance trace. | `plans/260925-roadmap-phase-0-10/execution-contract-step-1-8.md` · heading `9. Historical immutability` | no committed PHASE 1 artifact is edited |

### C. PHASE 2 MUST NOT INFER

| ID | Statement | Sources | How PHASE 2 checks |
|---|---|---|---|
| PEC-C-01 | Do not read NO_SIGNAL_OBSERVED as evidence of safety or as an approved feature. | `docs/evidence/06-leakage-evidence/evidence.json` · `boundary_statements.B2` | audit text review |
| PEC-C-02 | Do not treat a column without a STEP 1.7 status as NO_SIGNAL_OBSERVED. | `docs/evidence/07-phase-1-handoff/evidence.json` · `leakage_handoff.no_status` | audit text review |
| PEC-C-03 | Do not infer the sign convention of a DAYS_ column from MONTHS_BALANCE. | `docs/evidence/06-leakage-evidence/evidence.json` · `sign_convention` | audit text review |
| PEC-C-04 | Do not transfer meaning between tables because two columns share a name. | `docs/evidence/06-leakage-evidence/evidence.json` · `boundary_statements.B3` | audit text review |
| PEC-C-05 | Do not read scheduled or expected wording as a realized event. | `docs/evidence/06-leakage-evidence/evidence.json` · `wording_classes.SCHEDULED` | audit text review |
| PEC-C-06 | Do not read the word Current as a statement made as of the application. | `docs/evidence/06-leakage-evidence/evidence.json` · `wording_classes.AS_OF_UNANCHORED` | audit text review |
| PEC-C-07 | Do not infer outcome timing from the description of the label column. | `docs/evidence/06-leakage-evidence/evidence.json` · `boundary_statements.B6` | audit text review |
| PEC-C-08 | Do not infer that two SK_ID_CURR values belong to the same person. | `docs/evidence/06-leakage-evidence/evidence.json` · `constituents` | audit text review |
| PEC-C-09 | Do not assign a meaning to NaN, to the value 0 or to 365243 without an authoritative source or an Owner decision. | `docs/04-khao-sat-pos-card.md` · heading `8. Ngữ nghĩa `NaN` — `[CHƯA XÁC ĐỊNH]`` | audit text review |
| PEC-C-10 | Do not infer the origin of SK_ID_CURR values absent from application_train. | `docs/evidence/02-khao-sat-bureau/evidence.json` · `K.K6b_mo_coi_bureau_khong_co_o_application_train` | audit text review |
| PEC-C-11 | Do not read per-customer K5 counts as distributions over application_train customers. | `docs/evidence/02-khao-sat-bureau/evidence.json` · `K.K5b_khoan_vay_moi_khach` | audit text review |
| PEC-C-12 | Do not read a structural finding of M-3 to M-6 as data corruption or a semantic error. | `plans/260925-roadmap-phase-0-10/execution-contract-step-1-8.md` · heading `11. Semantics of structural findings` | audit text review |
| PEC-C-13 | Do not rank columns by importance; important business columns are not defined. | `plans/260925-roadmap-phase-0-10/plan.md` · text `ý nghĩa nghiệp vụ của các cột quan trọng` | audit text review |

### D. PHASE 2 MUST REVALIDATE

| ID | Statement | Sources | How PHASE 2 checks |
|---|---|---|---|
| PEC-D-01 | Raw integrity against the committed checksums, before and after each run. | `data/raw/CHECKSUMS.txt` | run verify_raw_data() |
| PEC-D-02 | The key uniqueness each piece of PHASE 2 code relies on. | `docs/evidence/03-khao-sat-previous/evidence.json` · `bang.previous_application.F`; `docs/evidence/04-khao-sat-pos-card/evidence.json` · `bang.POS_CASH_balance.F` | re-measure the key on the data the code reads |
| PEC-D-03 | The dictionary name fixes applied when descriptions are joined to columns. | `src/loading.py` · text `DICTIONARY_NAME_FIXES = {` | apply src/loading.py, then check |
| PEC-D-04 | Coverage after every join, through the feature-coverage gate. | `plans/260925-roadmap-phase-0-10/plan.md` · text `Cổng đếm feature coverage` | count predictors per branch |
| PEC-D-05 | Every PHASE 1 number that PHASE 2 code consumes, by SHA-256 pin or re-measurement. | `plans/260925-roadmap-phase-0-10/nhat-ky-thuc-thi.md` · heading `Thống kê EDA không tự thành tham số` | pin or re-measure; never copy a number by hand |
| PEC-D-06 | Split integrity after the split is created. | `docs/quyet-dinh-da-chot.md` · heading `DEC-041 — Tách dữ liệu 20/80 và 5-fold Stratified CV` | check the proportions, the folds and the seed |

### E. PHASE 2 REQUIRES OWNER DECISION

| ID | Statement | Sources | How PHASE 2 checks |
|---|---|---|---|
| PEC-E-01 | The leakage threshold and the preserved discrepancy about the PHASE in which it is set. | `docs/00-pham-vi-du-an.md` · text `\| 1 \| Ngưỡng cảnh báo rò rỉ cho phạm vi 7 bảng \| **2** \|` | carry-forward item CF-THRESHOLD |
| PEC-E-02 | Handling of the value 365243. | `docs/evidence/06-leakage-evidence/evidence.json` · `value_365243_status` | carry-forward item CF-365243 |
| PEC-E-03 | N2, as a structural check before the split. | `docs/evidence/06-leakage-evidence/evidence.json` · `deferred` | carry-forward item CF-N2 |
| PEC-E-04 | The same-person question for the split. | `docs/evidence/06-leakage-evidence/evidence.json` · `constituents` | carry-forward item CF-SAME-PERSON |
| PEC-E-05 | The format of the feature-level leakage audit record for SIGNAL_NOT_EXCLUDED columns. | `plans/260925-roadmap-phase-0-10/execution-contract-step-1-8.md` · heading `15. Leakage handoff rules` | an Owner-approved template |
| PEC-E-06 | Important business columns, if the concept is needed. | `plans/260925-roadmap-phase-0-10/plan.md` · text `ý nghĩa nghiệp vụ của các cột quan trọng` | carry-forward item CF-DCL-2 |
| PEC-E-07 | Strategies for NaN and for negative values of credit_card_balance money columns. | `docs/04-khao-sat-pos-card.md` · heading `12. Hạn chế và bàn giao` | an Owner decision per strategy |
| PEC-E-08 | Any structural finding of M-3 to M-6. | `plans/260925-roadmap-phase-0-10/execution-contract-step-1-8.md` · heading `11. Semantics of structural findings` | Owner review packet |
| PEC-E-09 | Any new DEC. | `docs/quyet-dinh-da-chot.md` · heading `DEC-048 — Cách ghi dải điểm thực tế trong danh sách chưa chốt` | decision log count |

## 10. Readiness verdict

**Verdict: READY WITH CARRY-FORWARD**

READY WITH CARRY-FORWARD means that the PHASE 1 handoff and evidence package is complete enough to enter PHASE 2 within the execution boundary, while unresolved or carry-forward items remain that are not prerequisites of PHASE 2 start. It does not mean that every issue is resolved, that the data is proven leak-free, that all temporal semantics are resolved, that any feature is approved, or that the model methodology is complete. It is a PHASE 1 handoff/readiness state only.

| Condition | Meaning when it holds | Holds |
|---|---|---|
| RG-1 | raw integrity is not 8/8 | no |
| RG-10 | an Owner-backed blocker | no |
| RG-2 | a pin fails, or a historical artifact was mutated | no |
| RG-3 | B1 open | no |
| RG-4 | B2 open | no |
| RG-5 | DR-8 > 0 | no |
| RG-6 | provenance incomplete | no |
| RG-7 | carry-forward exact cover fails | no |
| RG-8 | the Entry Contract is incomplete | no |
| RG-9 | a governance violation | no |

## 11. Provenance and determinism

| Item | Value |
|---|---|
| Build date | `2026-09-30` |
| Base commit | `6682940649df1ceaccb884ccaa09d5c517560e57` |
| Script SHA-256 | `4a3f3613d3c28c50f886b1fa49a7bbe890a01b07ee7179d562327de9123b35fe` |
| Contract SHA-256 | `c9386b71ee2ce5cca024cde947090dae0f64613b7bb86808aeaaaedc303f4380` |
| Plan SHA-256 | `b0174a32b14fbe12add7e8f982f38b28f8a11faf6e8984ae1f9859614677545b` |
| Frozen module | `scripts/khao_sat_chung.py` `a0d19bd42aa66c5cff16f89b2cc4de14e2875ff66d3ac0b9810d898fd513f4ff` — not imported |
| `docs/evidence/01-khao-sat-application-train/evidence.json` | `cd91980` · `6d62d55c56bedf37d5a7a5cc61f467abce9bbe8dd791953f76d1db119e6526d5` |
| `docs/evidence/02-khao-sat-bureau/evidence.json` | `0cb5627` · `b8d8ecb17b44b364880c3270ec5297f65d47e0d72ebc0c2a9d70321e8dfa7db8` |
| `docs/evidence/03-khao-sat-previous/evidence.json` | `18e5436` · `b9348465daa2b73761406681f5f09b80f8a7c6d147a65c13afcca6f0ef847cb2` |
| `docs/evidence/04-khao-sat-pos-card/evidence.json` | `e851ba7` · `1146b795792ca5f59ccd15dad12ca754332d78446703cb1f23d2f4e48a2576ce` |
| `docs/evidence/05-temporal-semantics/evidence.json` | `224c3c6` · `6f5e4b271ef441ea3d1b6965fffcee1668bb8b2feca577757ed18d036f2d9983` |
| `docs/evidence/06-leakage-evidence/evidence.json` | `1b5a8c5` · `ecde38cc8b1578d894dc8b83a8c8e0e9fa5b2e9ba3ec50ca7ba58df18988be0d` |
| `docs/00-pham-vi-du-an.md` | `6682940` · `9aff0f50a735a2aef85202a75b8fb51b7c02f939958844fa7a7143d2753cd0e8` |
| `docs/01-khao-sat-application-train.md` | `cd91980` · `372118f1816d72cfb853e7a685c52b94f1431419cda7a374f08f175a2ad30cbe` |
| `docs/02-khao-sat-bureau.md` | `0cb5627` · `47d5cf2d31ec877ec8cb35e6df9e58c326a5cae476823f53f9162f6d0348b573` |
| `docs/03-khao-sat-previous.md` | `18e5436` · `f2a7eedf6ae1d4778f1c3e978f59d0e4a3800eb48b97ad6a24cb8485d1c62a09` |
| `docs/04-khao-sat-pos-card.md` | `e851ba7` · `3c4473c9ad2546e7feb821c9e661fdce652f00933106e32aa5f5dab09d08e588` |
| `docs/05-temporal-semantics.md` | `224c3c6` · `184f6b831ac2b910bbb0ddeb9fef88071d9878f34f505048a33c926d36a96c38` |
| `docs/06-leakage-evidence.md` | `1b5a8c5` · `43a2348326c752efbaf25fa36e69e98c3bff64b45da9dbf49753aad389d5de23` |
| `docs/quyet-dinh-da-chot.md` | `6682940` · `553a648c0c9719b5c3ae3cba91ead01487e0afc41fc19f96caf7c7bc2861ed61` |
| `docs/tu-dien-du-lieu.md` | `fe60fc6` · `3b78e35f89c381180d48fcf02f157b1f9767f7aef229894c8f7250bbce3e03f8` |
| `plans/260925-roadmap-phase-0-10/execution-contract-step-1-6.md` | `6682940` · `98d99290b76b12dfe4c4fb5ea8c6c8b4e642d86600ef9f4427fee0072fdd1e62` |
| `plans/260925-roadmap-phase-0-10/nhat-ky-thuc-thi.md` | `6682940` · `286edb348fe0e43b8e2a841e5bfa60a7b6059616fc95e7d4ccfd4b3909d625f4` |
| `plans/260925-roadmap-phase-0-10/plan.md` | `6682940` · `6ae69a779e31286d3039ab38c1a6182d25b780a56214d42996abe612e701d42f` |
| Raw integrity | before 8 (RI-1), after 8 (RI-2) |
| Raw reads | `HomeCredit_columns_description.csv` ['Description', 'Row', 'Special', 'Table', 'Unnamed: 0']; `POS_CASH_balance.csv` ['SK_ID_CURR', 'SK_ID_PREV']; `application_train.csv` ['SK_ID_CURR']; `bureau.csv` ['SK_ID_BUREAU', 'SK_ID_CURR']; `bureau_balance.csv` ['SK_ID_BUREAU']; `credit_card_balance.csv` ['SK_ID_CURR', 'SK_ID_PREV']; `previous_application.csv` ['SK_ID_CURR', 'SK_ID_PREV'] |
| Boundary listing | `artifacts/.gitkeep`, `data/interim/.gitkeep`, `data/processed/.gitkeep` — unchanged |
| Python · pandas · numpy | 3.12.4 · 2.2.3 · 2.5.3 |
| Determinism | 3 builds with PYTHONHASHSEED 0 -> 1 -> 0 and the repository build; byte comparison of the report and the evidence; JSON sort_keys=True, allow_nan=False; the clock is never read |
