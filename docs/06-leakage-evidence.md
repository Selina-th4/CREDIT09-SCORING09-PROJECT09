# STEP 1.7 — Leakage Evidence

> **DESCRIPTIVE ONLY — NON-PARAMETER.** Evidence and status only. Contract `plans/260925-roadmap-phase-0-10/execution-contract-step-1-7.md` · plan `plans/260925-roadmap-phase-0-10/execution-plan-step-1-7.md` · build date `2026-09-29`.

## 1. Scope and boundaries

- **B1.** STEP 1.7 records evidence and status only. It does not recommend keeping, dropping or selecting any column, and it does not state that any column is safe, leak-free, approved or rejected.
- **B2.** A leakage-assessment status describes only the evidence observed within STEP 1.7 scope; NO_SIGNAL_OBSERVED does not mean leak-free, safe to use, an approved feature, or that no leakage is possible later.
- **B3.** The MONTHS_BALANCE sign convention is not used to infer the sign convention of any DAYS_ column, which remains UNRESOLVED; each table's MONTHS_BALANCE uses only its own description.
- **B4.** N2 is PENDING / DEFERRED and was not executed.
- **B5.** STEP 1.7 defines no leakage threshold; the feature-level leakage audit, the threshold and its application belong to PHASE 2.
- **B6.** TARGET was not read, no new TARGET-based measurement was made, and the TARGET description is not used to infer when any other column is available.
- **B7.** The value 365243 keeps the status [CHƯA XÁC ĐỊNH].
- **B8.** The phase in which the leakage threshold is fixed is worded differently in plan.md PHASE 3 and in DEC-030; this report records the difference and does not resolve it.

The register holds 17 candidates, 40 assessment units — 39 constituent columns and 1 predefined column-set structural/key unit — 80 dimension assessments and 34 derived candidate summaries.

## 2. Method

Two leakage dimensions are assessed separately: **OUTCOME** — does the information derive from, or follow, the outcome of the current loan — and **AVAILABILITY** — is the information available at the reference point, the current application. Temporal evidence and structural/key evidence are evidence layers, not dimensions. Each check carries two independent axes, the evidence level of the published statement and the consistency of the raw data with it; each assessment carries one status.

### 2.1. Wording classes

| Class | Units |
|---|---|
| `BEFORE_OR_AT` | CS-03.C1, CS-03.C2, CS-03.C3, CS-03.C4, CS-03.C5, CS-03.C6, CS-04.C1, CS-08.C1 |
| `SCHEDULED_AS_OF_APPLICATION` | CS-05.C1 |
| `SCHEDULED` | CS-11.C3, CS-11.C5, CS-12.C1 |
| `REALIZED` | CS-12.C2 |
| `EVENT_CLASS_UNRESOLVED` | CS-09.C1, CS-10.C1, CS-11.C1, CS-11.C2, CS-11.C4 |
| `AS_OF_UNANCHORED` | CS-06.C1, CS-06.C2, CS-06.C3, CS-06.C4 |
| `NONE` | CS-01.C1, CS-01.C2, CS-01.C3, CS-02.C1, CS-02.C2, CS-02.C3, CS-02.C4, CS-06.C5, CS-14.C1, CS-15.C1, CS-16.C1, CS-16.C2, CS-16.C3, CS-17.C1, CS-17.C2 |
| `PER_TABLE_CONVENTION` | CS-07.C1, CS-13.C1, CS-13.C2 |

### 2.2. Check results and status rules

| Rule | Dimensions | Result | Condition |
|---|---|---|---|
| AE1 | AVAILABILITY | ESTABLISHED | a published statement, at least INFERRED, that the information is realized after the reference point; closed for DAYS_ columns while the sign convention is UNRESOLVED |
| AN1 | AVAILABILITY | ABSENT | before-or-at statement, consistency CONSISTENT or NOT_TESTABLE |
| AN2 | AVAILABILITY | ABSENT | scheduled statement stated as of the application, not contradicted |
| AN3 | AVAILABILITY | ABSENT | the table's own description states where the application point is, and no observed period lies at or after it |
| AT1 | AVAILABILITY | TRIGGER | a before-or-at, as-of-application or per-table statement is contradicted by the raw data and the contradicting values cannot be positioned |
| AT2 | AVAILABILITY | TRIGGER | explicitly realized wording with values on both sides of zero, the positive side counted without 365243 |
| OA1 | OUTCOME | ABSENT | permitted evidence other than the TARGET description establishes that the information is fixed before the outcome can occur, with no outcome-event wording |
| OE1 | OUTCOME | ESTABLISHED | a published statement, at least INFERRED with a basis other than the TARGET description, that the constituent derives from the current loan's outcome |
| OT1 | OUTCOME | TRIGGER | published wording ties the constituent to default, DPD, overdue or payment-difficulty events and does not place them before the reference point |
| XN1 | OUTCOME, AVAILABILITY | ABSENT | the zero-offset check of a Q4-qualified constituent found 0 records |
| XT1 | OUTCOME, AVAILABILITY | TRIGGER | records at 0 in a constituent whose own description states that 0 is the reference point, with no key linking or separating them |

Per assessment: any `ESTABLISHED` check gives `SIGNAL_OBSERVED`; else any `TRIGGER` gives `SIGNAL_NOT_EXCLUDED`; else, when every check is `ABSENT`, `NO_SIGNAL_OBSERVED`; otherwise `NOT_ASSESSABLE`. The order applies within one unit only.

Candidate summaries: status_profile counts the constituents in each of the four statuses; uniform_status is present only when every constituent has the same status; no precedence rule is used and no constituent status is replaced, erased or collapsed.

Numbers are labelled `REUSED` (committed, unchanged, traced by file, commit and key), `NEW` (measured directly from raw data) or `derived calculation`; no derived calculation was needed.

## 3. Assessment-unit registry

| Unit | Table | Column | Class | Evidence question |
|---|---|---|---|---|
| CS-01.C1 | `application_train.csv` | `EXT_SOURCE_1` | `NONE` | is the availability time or construction of the external scores documented? |
| CS-01.C2 | `application_train.csv` | `EXT_SOURCE_2` | `NONE` | is the availability time or construction of the external scores documented? |
| CS-01.C3 | `application_train.csv` | `EXT_SOURCE_3` | `NONE` | is the availability time or construction of the external scores documented? |
| CS-02.C1 | `application_train.csv` | `OBS_30_CNT_SOCIAL_CIRCLE` | `NONE` | does the social-circle default wording carry outcome information, and when is it observed? |
| CS-02.C2 | `application_train.csv` | `DEF_30_CNT_SOCIAL_CIRCLE` | `NONE` | does the social-circle default wording carry outcome information, and when is it observed? |
| CS-02.C3 | `application_train.csv` | `OBS_60_CNT_SOCIAL_CIRCLE` | `NONE` | does the social-circle default wording carry outcome information, and when is it observed? |
| CS-02.C4 | `application_train.csv` | `DEF_60_CNT_SOCIAL_CIRCLE` | `NONE` | does the social-circle default wording carry outcome information, and when is it observed? |
| CS-03.C1 | `application_train.csv` | `AMT_REQ_CREDIT_BUREAU_HOUR` | `BEFORE_OR_AT` | are the bureau enquiry counts published as information before the application? |
| CS-03.C2 | `application_train.csv` | `AMT_REQ_CREDIT_BUREAU_DAY` | `BEFORE_OR_AT` | are the bureau enquiry counts published as information before the application? |
| CS-03.C3 | `application_train.csv` | `AMT_REQ_CREDIT_BUREAU_WEEK` | `BEFORE_OR_AT` | are the bureau enquiry counts published as information before the application? |
| CS-03.C4 | `application_train.csv` | `AMT_REQ_CREDIT_BUREAU_MON` | `BEFORE_OR_AT` | are the bureau enquiry counts published as information before the application? |
| CS-03.C5 | `application_train.csv` | `AMT_REQ_CREDIT_BUREAU_QRT` | `BEFORE_OR_AT` | are the bureau enquiry counts published as information before the application? |
| CS-03.C6 | `application_train.csv` | `AMT_REQ_CREDIT_BUREAU_YEAR` | `BEFORE_OR_AT` | are the bureau enquiry counts published as information before the application? |
| CS-04.C1 | `bureau.csv` | `DAYS_CREDIT_UPDATE` | `BEFORE_OR_AT` | do the values on the other side of zero place bureau updates after the application? |
| CS-05.C1 | `bureau.csv` | `DAYS_CREDIT_ENDDATE` | `SCHEDULED_AS_OF_APPLICATION` | is the remaining duration stated as of the application consistent with the raw data? |
| CS-06.C1 | `bureau.csv` | `AMT_CREDIT_SUM` | `AS_OF_UNANCHORED` | does 'Current' establish when the bureau amounts and status are observed? |
| CS-06.C2 | `bureau.csv` | `AMT_CREDIT_SUM_DEBT` | `AS_OF_UNANCHORED` | does 'Current' establish when the bureau amounts and status are observed? |
| CS-06.C3 | `bureau.csv` | `AMT_CREDIT_SUM_LIMIT` | `AS_OF_UNANCHORED` | does 'Current' establish when the bureau amounts and status are observed? |
| CS-06.C4 | `bureau.csv` | `AMT_CREDIT_SUM_OVERDUE` | `AS_OF_UNANCHORED` | does 'Current' establish when the bureau amounts and status are observed? |
| CS-06.C5 | `bureau.csv` | `CREDIT_ACTIVE` | `NONE` | does 'Current' establish when the bureau amounts and status are observed? |
| CS-07.C1 | `bureau_balance.csv` | `MONTHS_BALANCE` | `PER_TABLE_CONVENTION` | what do the bureau_balance values at 0 denote relative to the freshest published period? |
| CS-08.C1 | `bureau.csv` | `DAYS_CREDIT` | `BEFORE_OR_AT` | do bureau records at 0 denote a credit applied on the day of the current application? |
| CS-09.C1 | `previous_application.csv` | `DAYS_DECISION` | `EVENT_CLASS_UNRESOLVED` | do previous-application records sit at 0, possibly the current application? |
| CS-10.C1 | `previous_application.csv` | `DAYS_LAST_DUE_1ST_VERSION` | `EVENT_CLASS_UNRESOLVED` | is the first-due event established as realized or scheduled, and where does it lie? |
| CS-11.C1 | `previous_application.csv` | `DAYS_DECISION` | `EVENT_CLASS_UNRESOLVED` | is the timing of each previous-application event available at the reference point? |
| CS-11.C2 | `previous_application.csv` | `DAYS_FIRST_DRAWING` | `EVENT_CLASS_UNRESOLVED` | is the timing of each previous-application event available at the reference point? |
| CS-11.C3 | `previous_application.csv` | `DAYS_FIRST_DUE` | `SCHEDULED` | is the timing of each previous-application event available at the reference point? |
| CS-11.C4 | `previous_application.csv` | `DAYS_LAST_DUE` | `EVENT_CLASS_UNRESOLVED` | is the timing of each previous-application event available at the reference point? |
| CS-11.C5 | `previous_application.csv` | `DAYS_TERMINATION` | `SCHEDULED` | is the timing of each previous-application event available at the reference point? |
| CS-12.C1 | `installments_payments.csv` | `DAYS_INSTALMENT` | `SCHEDULED` | is the timing of instalments and payments available at the reference point? |
| CS-12.C2 | `installments_payments.csv` | `DAYS_ENTRY_PAYMENT` | `REALIZED` | is the timing of instalments and payments available at the reference point? |
| CS-13.C1 | `POS_CASH_balance.csv` | `MONTHS_BALANCE` | `PER_TABLE_CONVENTION` | does each table's own convention place its periods before the application? |
| CS-13.C2 | `credit_card_balance.csv` | `MONTHS_BALANCE` | `PER_TABLE_CONVENTION` | does each table's own convention place its periods before the application? |
| CS-14.C1 | `application_train.csv` | `SK_ID_CURR` | `NONE` | can one person appear under several SK_ID_CURR? |
| CS-15.C1 | `application_train.csv` | column set (120 columns) | `NONE` | can identical applications carry different outcomes across rows? |
| CS-16.C1 | `application_train.csv` | `SK_ID_CURR` | `NONE` | what does the key-defining identifier record, and is it unique? |
| CS-16.C2 | `bureau.csv` | `SK_ID_BUREAU` | `NONE` | what does each key-defining identifier record, and is it unique? |
| CS-16.C3 | `previous_application.csv` | `SK_ID_PREV` | `NONE` | what does each key-defining identifier record, and is it unique? |
| CS-17.C1 | `previous_application.csv` | `NAME_CONTRACT_STATUS` | `NONE` | when is the status of a previous application observed? |
| CS-17.C2 | `previous_application.csv` | `CODE_REJECT_REASON` | `NONE` | when is the status of a previous application observed? |

## 4. Candidate summaries

| Candidate | Dimension | NO_SIGNAL_OBSERVED | SIGNAL_OBSERVED | SIGNAL_NOT_EXCLUDED | NOT_ASSESSABLE | Uniform status |
|---|---|---:|---:|---:|---:|---|
| CS-01 | OUTCOME | 0 | 0 | 0 | 3 | NOT_ASSESSABLE |
| CS-01 | AVAILABILITY | 0 | 0 | 0 | 3 | NOT_ASSESSABLE |
| CS-02 | OUTCOME | 0 | 0 | 4 | 0 | SIGNAL_NOT_EXCLUDED |
| CS-02 | AVAILABILITY | 0 | 0 | 0 | 4 | NOT_ASSESSABLE |
| CS-03 | OUTCOME | 0 | 0 | 0 | 6 | NOT_ASSESSABLE |
| CS-03 | AVAILABILITY | 6 | 0 | 0 | 0 | NO_SIGNAL_OBSERVED |
| CS-04 | OUTCOME | 0 | 0 | 0 | 1 | NOT_ASSESSABLE |
| CS-04 | AVAILABILITY | 0 | 0 | 1 | 0 | SIGNAL_NOT_EXCLUDED |
| CS-05 | OUTCOME | 0 | 0 | 0 | 1 | NOT_ASSESSABLE |
| CS-05 | AVAILABILITY | 0 | 0 | 1 | 0 | SIGNAL_NOT_EXCLUDED |
| CS-06 | OUTCOME | 0 | 0 | 1 | 4 | — |
| CS-06 | AVAILABILITY | 0 | 0 | 0 | 5 | NOT_ASSESSABLE |
| CS-07 | OUTCOME | 0 | 0 | 0 | 1 | NOT_ASSESSABLE |
| CS-07 | AVAILABILITY | 0 | 0 | 1 | 0 | SIGNAL_NOT_EXCLUDED |
| CS-08 | OUTCOME | 0 | 0 | 0 | 1 | NOT_ASSESSABLE |
| CS-08 | AVAILABILITY | 0 | 0 | 0 | 1 | NOT_ASSESSABLE |
| CS-09 | OUTCOME | 0 | 0 | 0 | 1 | NOT_ASSESSABLE |
| CS-09 | AVAILABILITY | 0 | 0 | 0 | 1 | NOT_ASSESSABLE |
| CS-10 | OUTCOME | 0 | 0 | 0 | 1 | NOT_ASSESSABLE |
| CS-10 | AVAILABILITY | 0 | 0 | 0 | 1 | NOT_ASSESSABLE |
| CS-11 | OUTCOME | 0 | 0 | 0 | 5 | NOT_ASSESSABLE |
| CS-11 | AVAILABILITY | 0 | 0 | 0 | 5 | NOT_ASSESSABLE |
| CS-12 | OUTCOME | 0 | 0 | 0 | 2 | NOT_ASSESSABLE |
| CS-12 | AVAILABILITY | 0 | 0 | 0 | 2 | NOT_ASSESSABLE |
| CS-13 | OUTCOME | 0 | 0 | 0 | 2 | NOT_ASSESSABLE |
| CS-13 | AVAILABILITY | 1 | 0 | 0 | 1 | — |
| CS-14 | OUTCOME | 0 | 0 | 0 | 1 | NOT_ASSESSABLE |
| CS-14 | AVAILABILITY | 0 | 0 | 0 | 1 | NOT_ASSESSABLE |
| CS-15 | OUTCOME | 0 | 0 | 0 | 1 | NOT_ASSESSABLE |
| CS-15 | AVAILABILITY | 0 | 0 | 0 | 1 | NOT_ASSESSABLE |
| CS-16 | OUTCOME | 0 | 0 | 0 | 3 | NOT_ASSESSABLE |
| CS-16 | AVAILABILITY | 0 | 0 | 0 | 3 | NOT_ASSESSABLE |
| CS-17 | OUTCOME | 0 | 0 | 0 | 2 | NOT_ASSESSABLE |
| CS-17 | AVAILABILITY | 0 | 0 | 0 | 2 | NOT_ASSESSABLE |

## 5. Evidence per candidate

### CS-01 — EXT_SOURCE_1/2/3

Evidence classes: CE-6.

| Unit | Column | OUTCOME | AVAILABILITY |
|---|---|---|---|
| CS-01.C1 | `EXT_SOURCE_1` | NOT_ASSESSABLE (step 4 — no rule decides) | NOT_ASSESSABLE (step 4 — no rule decides) |
| CS-01.C2 | `EXT_SOURCE_2` | NOT_ASSESSABLE (step 4 — no rule decides) | NOT_ASSESSABLE (step 4 — no rule decides) |
| CS-01.C3 | `EXT_SOURCE_3` | NOT_ASSESSABLE (step 4 — no rule decides) | NOT_ASSESSABLE (step 4 — no rule decides) |

| Check | Kind | Claim | Evidence | Consistency | Result |
|---|---|---|---|---|---|
| CS-01.C1.O1 | WORDING | A permitted source establishes whether the information derives from, or follows, the outcome of the current loan. | UNRESOLVED | NOT_TESTABLE | NONE (—) |
| CS-01.C1.A1 | WORDING | The published description states when the information is available relative to the application. | UNRESOLVED | NOT_TESTABLE | NONE (—) |
| CS-01.C2.O1 | WORDING | A permitted source establishes whether the information derives from, or follows, the outcome of the current loan. | UNRESOLVED | NOT_TESTABLE | NONE (—) |
| CS-01.C2.A1 | WORDING | The published description states when the information is available relative to the application. | UNRESOLVED | NOT_TESTABLE | NONE (—) |
| CS-01.C3.O1 | WORDING | A permitted source establishes whether the information derives from, or follows, the outcome of the current loan. | UNRESOLVED | NOT_TESTABLE | NONE (—) |
| CS-01.C3.A1 | WORDING | The published description states when the information is available relative to the application. | UNRESOLVED | NOT_TESTABLE | NONE (—) |

| Unit | Quantity | Value | Label | Source |
|---|---|---:|---|---|
| CS-01.C1 | non_missing_rows | 134,133 | REUSED | `01-khao-sat-application-train` · `D.EXT_SOURCE_1.count` |
| CS-01.C1 | table_rows | 307,511 | REUSED | `01-khao-sat-application-train` · `A.so_dong` |
| CS-01.C2 | non_missing_rows | 306,851 | REUSED | `01-khao-sat-application-train` · `D.EXT_SOURCE_2.count` |
| CS-01.C2 | table_rows | 307,511 | REUSED | `01-khao-sat-application-train` · `A.so_dong` |
| CS-01.C3 | non_missing_rows | 246,546 | REUSED | `01-khao-sat-application-train` · `D.EXT_SOURCE_3.count` |
| CS-01.C3 | table_rows | 307,511 | REUSED | `01-khao-sat-application-train` · `A.so_dong` |

Unresolved notes:

- **CS-01.C1.OUTCOME** — No permitted source establishes when this information is fixed relative to the outcome of the current loan; the outcome window is unpublished (U2) and the TARGET description is not used to infer timing (Q1).
- **CS-01.C1.AVAILABILITY** — The description carries no timing wording; availability at the application is not established.
- **CS-01.C2.OUTCOME** — No permitted source establishes when this information is fixed relative to the outcome of the current loan; the outcome window is unpublished (U2) and the TARGET description is not used to infer timing (Q1).
- **CS-01.C2.AVAILABILITY** — The description carries no timing wording; availability at the application is not established.
- **CS-01.C3.OUTCOME** — No permitted source establishes when this information is fixed relative to the outcome of the current loan; the outcome window is unpublished (U2) and the TARGET description is not used to infer timing (Q1).
- **CS-01.C3.AVAILABILITY** — The description carries no timing wording; availability at the application is not established.

### CS-02 — OBS/DEF_30/60_CNT_SOCIAL_CIRCLE

Evidence classes: CE-1, CE-6.

| Unit | Column | OUTCOME | AVAILABILITY |
|---|---|---|---|
| CS-02.C1 | `OBS_30_CNT_SOCIAL_CIRCLE` | SIGNAL_NOT_EXCLUDED (step 2 — OT1) | NOT_ASSESSABLE (step 4 — no rule decides) |
| CS-02.C2 | `DEF_30_CNT_SOCIAL_CIRCLE` | SIGNAL_NOT_EXCLUDED (step 2 — OT1) | NOT_ASSESSABLE (step 4 — no rule decides) |
| CS-02.C3 | `OBS_60_CNT_SOCIAL_CIRCLE` | SIGNAL_NOT_EXCLUDED (step 2 — OT1) | NOT_ASSESSABLE (step 4 — no rule decides) |
| CS-02.C4 | `DEF_60_CNT_SOCIAL_CIRCLE` | SIGNAL_NOT_EXCLUDED (step 2 — OT1) | NOT_ASSESSABLE (step 4 — no rule decides) |

| Check | Kind | Claim | Evidence | Consistency | Result |
|---|---|---|---|---|---|
| CS-02.C1.O1 | WORDING | The published wording ties the column to default, DPD, overdue or payment-difficulty events. | DIRECT | NOT_TESTABLE | TRIGGER (OT1) |
| CS-02.C1.A1 | WORDING | The published description states when the information is available relative to the application. | UNRESOLVED | NOT_TESTABLE | NONE (—) |
| CS-02.C2.O1 | WORDING | The published wording ties the column to default, DPD, overdue or payment-difficulty events. | DIRECT | NOT_TESTABLE | TRIGGER (OT1) |
| CS-02.C2.A1 | WORDING | The published description states when the information is available relative to the application. | UNRESOLVED | NOT_TESTABLE | NONE (—) |
| CS-02.C3.O1 | WORDING | The published wording ties the column to default, DPD, overdue or payment-difficulty events. | DIRECT | NOT_TESTABLE | TRIGGER (OT1) |
| CS-02.C3.A1 | WORDING | The published description states when the information is available relative to the application. | UNRESOLVED | NOT_TESTABLE | NONE (—) |
| CS-02.C4.O1 | WORDING | The published wording ties the column to default, DPD, overdue or payment-difficulty events. | DIRECT | NOT_TESTABLE | TRIGGER (OT1) |
| CS-02.C4.A1 | WORDING | The published description states when the information is available relative to the application. | UNRESOLVED | NOT_TESTABLE | NONE (—) |

| Unit | Quantity | Value | Label | Source |
|---|---|---:|---|---|
| CS-02.C1 | non_missing_rows | 306,490 | REUSED | `01-khao-sat-application-train` · `D.OBS_30_CNT_SOCIAL_CIRCLE.count` |
| CS-02.C1 | table_rows | 307,511 | REUSED | `01-khao-sat-application-train` · `A.so_dong` |
| CS-02.C2 | non_missing_rows | 306,490 | REUSED | `01-khao-sat-application-train` · `D.DEF_30_CNT_SOCIAL_CIRCLE.count` |
| CS-02.C2 | table_rows | 307,511 | REUSED | `01-khao-sat-application-train` · `A.so_dong` |
| CS-02.C3 | non_missing_rows | 306,490 | REUSED | `01-khao-sat-application-train` · `D.OBS_60_CNT_SOCIAL_CIRCLE.count` |
| CS-02.C3 | table_rows | 307,511 | REUSED | `01-khao-sat-application-train` · `A.so_dong` |
| CS-02.C4 | non_missing_rows | 306,490 | REUSED | `01-khao-sat-application-train` · `D.DEF_60_CNT_SOCIAL_CIRCLE.count` |
| CS-02.C4 | table_rows | 307,511 | REUSED | `01-khao-sat-application-train` · `A.so_dong` |

Unresolved notes:

- **CS-02.C1.OUTCOME** — The published wording ties the column to default or payment-difficulty events and does not place them before the application; the outcome window of the current loan is unpublished (U2).
- **CS-02.C1.AVAILABILITY** — The description carries no timing wording; availability at the application is not established.
- **CS-02.C2.OUTCOME** — The published wording ties the column to default or payment-difficulty events and does not place them before the application; the outcome window of the current loan is unpublished (U2).
- **CS-02.C2.AVAILABILITY** — The description carries no timing wording; availability at the application is not established.
- **CS-02.C3.OUTCOME** — The published wording ties the column to default or payment-difficulty events and does not place them before the application; the outcome window of the current loan is unpublished (U2).
- **CS-02.C3.AVAILABILITY** — The description carries no timing wording; availability at the application is not established.
- **CS-02.C4.OUTCOME** — The published wording ties the column to default or payment-difficulty events and does not place them before the application; the outcome window of the current loan is unpublished (U2).
- **CS-02.C4.AVAILABILITY** — The description carries no timing wording; availability at the application is not established.

### CS-03 — AMT_REQ_CREDIT_BUREAU_*

Evidence classes: CE-2.

| Unit | Column | OUTCOME | AVAILABILITY |
|---|---|---|---|
| CS-03.C1 | `AMT_REQ_CREDIT_BUREAU_HOUR` | NOT_ASSESSABLE (step 4 — no rule decides) | NO_SIGNAL_OBSERVED (step 3 — AN1) |
| CS-03.C2 | `AMT_REQ_CREDIT_BUREAU_DAY` | NOT_ASSESSABLE (step 4 — no rule decides) | NO_SIGNAL_OBSERVED (step 3 — AN1) |
| CS-03.C3 | `AMT_REQ_CREDIT_BUREAU_WEEK` | NOT_ASSESSABLE (step 4 — no rule decides) | NO_SIGNAL_OBSERVED (step 3 — AN1) |
| CS-03.C4 | `AMT_REQ_CREDIT_BUREAU_MON` | NOT_ASSESSABLE (step 4 — no rule decides) | NO_SIGNAL_OBSERVED (step 3 — AN1) |
| CS-03.C5 | `AMT_REQ_CREDIT_BUREAU_QRT` | NOT_ASSESSABLE (step 4 — no rule decides) | NO_SIGNAL_OBSERVED (step 3 — AN1) |
| CS-03.C6 | `AMT_REQ_CREDIT_BUREAU_YEAR` | NOT_ASSESSABLE (step 4 — no rule decides) | NO_SIGNAL_OBSERVED (step 3 — AN1) |

| Check | Kind | Claim | Evidence | Consistency | Result |
|---|---|---|---|---|---|
| CS-03.C1.O1 | WORDING | A permitted source establishes whether the information derives from, or follows, the outcome of the current loan. | UNRESOLVED | NOT_TESTABLE | NONE (—) |
| CS-03.C1.A1 | WORDING | Published as information dated before the application. | DIRECT | NOT_TESTABLE | ABSENT (AN1) |
| CS-03.C2.O1 | WORDING | A permitted source establishes whether the information derives from, or follows, the outcome of the current loan. | UNRESOLVED | NOT_TESTABLE | NONE (—) |
| CS-03.C2.A1 | WORDING | Published as information dated before the application. | DIRECT | NOT_TESTABLE | ABSENT (AN1) |
| CS-03.C3.O1 | WORDING | A permitted source establishes whether the information derives from, or follows, the outcome of the current loan. | UNRESOLVED | NOT_TESTABLE | NONE (—) |
| CS-03.C3.A1 | WORDING | Published as information dated before the application. | DIRECT | NOT_TESTABLE | ABSENT (AN1) |
| CS-03.C4.O1 | WORDING | A permitted source establishes whether the information derives from, or follows, the outcome of the current loan. | UNRESOLVED | NOT_TESTABLE | NONE (—) |
| CS-03.C4.A1 | WORDING | Published as information dated before the application. | DIRECT | NOT_TESTABLE | ABSENT (AN1) |
| CS-03.C5.O1 | WORDING | A permitted source establishes whether the information derives from, or follows, the outcome of the current loan. | UNRESOLVED | NOT_TESTABLE | NONE (—) |
| CS-03.C5.A1 | WORDING | Published as information dated before the application. | DIRECT | NOT_TESTABLE | ABSENT (AN1) |
| CS-03.C6.O1 | WORDING | A permitted source establishes whether the information derives from, or follows, the outcome of the current loan. | UNRESOLVED | NOT_TESTABLE | NONE (—) |
| CS-03.C6.A1 | WORDING | Published as information dated before the application. | DIRECT | NOT_TESTABLE | ABSENT (AN1) |

| Unit | Quantity | Value | Label | Source |
|---|---|---:|---|---|
| CS-03.C1 | non_missing_rows | 265,992 | REUSED | `01-khao-sat-application-train` · `D.AMT_REQ_CREDIT_BUREAU_HOUR.count` |
| CS-03.C1 | table_rows | 307,511 | REUSED | `01-khao-sat-application-train` · `A.so_dong` |
| CS-03.C2 | non_missing_rows | 265,992 | REUSED | `01-khao-sat-application-train` · `D.AMT_REQ_CREDIT_BUREAU_DAY.count` |
| CS-03.C2 | table_rows | 307,511 | REUSED | `01-khao-sat-application-train` · `A.so_dong` |
| CS-03.C3 | non_missing_rows | 265,992 | REUSED | `01-khao-sat-application-train` · `D.AMT_REQ_CREDIT_BUREAU_WEEK.count` |
| CS-03.C3 | table_rows | 307,511 | REUSED | `01-khao-sat-application-train` · `A.so_dong` |
| CS-03.C4 | non_missing_rows | 265,992 | REUSED | `01-khao-sat-application-train` · `D.AMT_REQ_CREDIT_BUREAU_MON.count` |
| CS-03.C4 | table_rows | 307,511 | REUSED | `01-khao-sat-application-train` · `A.so_dong` |
| CS-03.C5 | non_missing_rows | 265,992 | REUSED | `01-khao-sat-application-train` · `D.AMT_REQ_CREDIT_BUREAU_QRT.count` |
| CS-03.C5 | table_rows | 307,511 | REUSED | `01-khao-sat-application-train` · `A.so_dong` |
| CS-03.C6 | non_missing_rows | 265,992 | REUSED | `01-khao-sat-application-train` · `D.AMT_REQ_CREDIT_BUREAU_YEAR.count` |
| CS-03.C6 | table_rows | 307,511 | REUSED | `01-khao-sat-application-train` · `A.so_dong` |

Unresolved notes:

- **CS-03.C1.OUTCOME** — No permitted source establishes when this information is fixed relative to the outcome of the current loan; the outcome window is unpublished (U2) and the TARGET description is not used to infer timing (Q1).
- **CS-03.C2.OUTCOME** — No permitted source establishes when this information is fixed relative to the outcome of the current loan; the outcome window is unpublished (U2) and the TARGET description is not used to infer timing (Q1).
- **CS-03.C3.OUTCOME** — No permitted source establishes when this information is fixed relative to the outcome of the current loan; the outcome window is unpublished (U2) and the TARGET description is not used to infer timing (Q1).
- **CS-03.C4.OUTCOME** — No permitted source establishes when this information is fixed relative to the outcome of the current loan; the outcome window is unpublished (U2) and the TARGET description is not used to infer timing (Q1).
- **CS-03.C5.OUTCOME** — No permitted source establishes when this information is fixed relative to the outcome of the current loan; the outcome window is unpublished (U2) and the TARGET description is not used to infer timing (Q1).
- **CS-03.C6.OUTCOME** — No permitted source establishes when this information is fixed relative to the outcome of the current loan; the outcome window is unpublished (U2) and the TARGET description is not used to infer timing (Q1).

### CS-04 — bureau.DAYS_CREDIT_UPDATE positive values

Evidence classes: CE-3.

| Unit | Column | OUTCOME | AVAILABILITY |
|---|---|---|---|
| CS-04.C1 | `DAYS_CREDIT_UPDATE` | NOT_ASSESSABLE (step 4 — no rule decides) | SIGNAL_NOT_EXCLUDED (step 2 — AT1) |

| Check | Kind | Claim | Evidence | Consistency | Result |
|---|---|---|---|---|---|
| CS-04.C1.O1 | WORDING | A permitted source establishes whether the information derives from, or follows, the outcome of the current loan. | UNRESOLVED | NOT_TESTABLE | NONE (—) |
| CS-04.C1.A1 | WORDING | Published statement: "How many days before loan application did last information about the Credit Bureau credit come" | DIRECT | PARTIALLY_CONSISTENT | TRIGGER (AT1) |

| Unit | Quantity | Value | Label | Source |
|---|---|---:|---|---|
| CS-04.C1 | non_missing_rows | 1,716,428 | REUSED | `02-khao-sat-bureau` · `bang.bureau.D.DAYS_CREDIT_UPDATE.count` |
| CS-04.C1 | negative_rows | 1,715,806 | REUSED | `02-khao-sat-bureau` · `bang.bureau.D.DAYS_CREDIT_UPDATE.so_am` |
| CS-04.C1 | rows_at_0 | 605 | REUSED | `02-khao-sat-bureau` · `bang.bureau.D.DAYS_CREDIT_UPDATE.so_bang_0` |
| CS-04.C1 | positive_rows | 17 | REUSED | `05-temporal-semantics` · `inventory[table=bureau.csv,column=DAYS_CREDIT_UPDATE].raw_evidence[quantity=positive_rows].value` |

Unresolved notes:

- **CS-04.C1.OUTCOME** — No permitted source establishes when this information is fixed relative to the outcome of the current loan; the outcome window is unpublished (U2) and the TARGET description is not used to infer timing (Q1).
- **CS-04.C1.AVAILABILITY** — The published timing statement is contradicted by the raw data; the contradicting values cannot be positioned because the DAYS_ sign convention is UNRESOLVED (U1). Related STEP 1.6 discrepancies: D2, D5.

### CS-05 — bureau.DAYS_CREDIT_ENDDATE positive values

Evidence classes: CE-4.

| Unit | Column | OUTCOME | AVAILABILITY |
|---|---|---|---|
| CS-05.C1 | `DAYS_CREDIT_ENDDATE` | NOT_ASSESSABLE (step 4 — no rule decides) | SIGNAL_NOT_EXCLUDED (step 2 — AT1) |

| Check | Kind | Claim | Evidence | Consistency | Result |
|---|---|---|---|---|---|
| CS-05.C1.O1 | WORDING | A permitted source establishes whether the information derives from, or follows, the outcome of the current loan. | UNRESOLVED | NOT_TESTABLE | NONE (—) |
| CS-05.C1.A1 | WORDING | Published statement: "Remaining duration of CB credit (in days) at the time of application in Home Credit" | DIRECT | CONFLICT | TRIGGER (AT1) |

| Unit | Quantity | Value | Label | Source |
|---|---|---:|---|---|
| CS-05.C1 | non_missing_rows | 1,610,875 | REUSED | `02-khao-sat-bureau` · `bang.bureau.D.DAYS_CREDIT_ENDDATE.count` |
| CS-05.C1 | negative_rows | 1,007,389 | REUSED | `02-khao-sat-bureau` · `bang.bureau.D.DAYS_CREDIT_ENDDATE.so_am` |
| CS-05.C1 | rows_at_0 | 883 | REUSED | `02-khao-sat-bureau` · `bang.bureau.D.DAYS_CREDIT_ENDDATE.so_bang_0` |
| CS-05.C1 | positive_rows | 602,603 | REUSED | `05-temporal-semantics` · `inventory[table=bureau.csv,column=DAYS_CREDIT_ENDDATE].raw_evidence[quantity=positive_rows].value` |

Unresolved notes:

- **CS-05.C1.OUTCOME** — No permitted source establishes when this information is fixed relative to the outcome of the current loan; the outcome window is unpublished (U2) and the TARGET description is not used to infer timing (Q1).
- **CS-05.C1.AVAILABILITY** — The published timing statement is contradicted by the raw data; the contradicting values cannot be positioned because the DAYS_ sign convention is UNRESOLVED (U1). Related STEP 1.6 discrepancies: D3, D5.

### CS-06 — bureau "Current …" columns and CREDIT_ACTIVE

Evidence classes: CE-2, CE-6.

| Unit | Column | OUTCOME | AVAILABILITY |
|---|---|---|---|
| CS-06.C1 | `AMT_CREDIT_SUM` | NOT_ASSESSABLE (step 4 — no rule decides) | NOT_ASSESSABLE (step 4 — no rule decides) |
| CS-06.C2 | `AMT_CREDIT_SUM_DEBT` | NOT_ASSESSABLE (step 4 — no rule decides) | NOT_ASSESSABLE (step 4 — no rule decides) |
| CS-06.C3 | `AMT_CREDIT_SUM_LIMIT` | NOT_ASSESSABLE (step 4 — no rule decides) | NOT_ASSESSABLE (step 4 — no rule decides) |
| CS-06.C4 | `AMT_CREDIT_SUM_OVERDUE` | SIGNAL_NOT_EXCLUDED (step 2 — OT1) | NOT_ASSESSABLE (step 4 — no rule decides) |
| CS-06.C5 | `CREDIT_ACTIVE` | NOT_ASSESSABLE (step 4 — no rule decides) | NOT_ASSESSABLE (step 4 — no rule decides) |

| Check | Kind | Claim | Evidence | Consistency | Result |
|---|---|---|---|---|---|
| CS-06.C1.O1 | WORDING | A permitted source establishes whether the information derives from, or follows, the outcome of the current loan. | UNRESOLVED | NOT_TESTABLE | NONE (—) |
| CS-06.C1.A1 | WORDING | Published as 'Current'; the reference instant is not stated. | UNRESOLVED | NOT_TESTABLE | NONE (—) |
| CS-06.C2.O1 | WORDING | A permitted source establishes whether the information derives from, or follows, the outcome of the current loan. | UNRESOLVED | NOT_TESTABLE | NONE (—) |
| CS-06.C2.A1 | WORDING | Published as 'Current'; the reference instant is not stated. | UNRESOLVED | NOT_TESTABLE | NONE (—) |
| CS-06.C3.O1 | WORDING | A permitted source establishes whether the information derives from, or follows, the outcome of the current loan. | UNRESOLVED | NOT_TESTABLE | NONE (—) |
| CS-06.C3.A1 | WORDING | Published as 'Current'; the reference instant is not stated. | UNRESOLVED | NOT_TESTABLE | NONE (—) |
| CS-06.C4.O1 | WORDING | The published wording ties the column to default, DPD, overdue or payment-difficulty events. | DIRECT | NOT_TESTABLE | TRIGGER (OT1) |
| CS-06.C4.A1 | WORDING | Published as 'Current'; the reference instant is not stated. | UNRESOLVED | NOT_TESTABLE | NONE (—) |
| CS-06.C5.O1 | WORDING | A permitted source establishes whether the information derives from, or follows, the outcome of the current loan. | UNRESOLVED | NOT_TESTABLE | NONE (—) |
| CS-06.C5.A1 | WORDING | The published description states when the information is available relative to the application. | UNRESOLVED | NOT_TESTABLE | NONE (—) |

| Unit | Quantity | Value | Label | Source |
|---|---|---:|---|---|
| CS-06.C1 | non_missing_rows | 1,716,415 | REUSED | `02-khao-sat-bureau` · `bang.bureau.D.AMT_CREDIT_SUM.count` |
| CS-06.C2 | non_missing_rows | 1,458,759 | REUSED | `02-khao-sat-bureau` · `bang.bureau.D.AMT_CREDIT_SUM_DEBT.count` |
| CS-06.C3 | non_missing_rows | 1,124,648 | REUSED | `02-khao-sat-bureau` · `bang.bureau.D.AMT_CREDIT_SUM_LIMIT.count` |
| CS-06.C4 | non_missing_rows | 1,716,428 | REUSED | `02-khao-sat-bureau` · `bang.bureau.D.AMT_CREDIT_SUM_OVERDUE.count` |
| CS-06.C5 | category_frequencies | Closed 1,079,273 · Active 630,607 · Sold 6,527 · Bad debt 21 | REUSED | `02-khao-sat-bureau` · `bang.bureau.E.CREDIT_ACTIVE.tan_so` |

Unresolved notes:

- **CS-06.C1.OUTCOME** — No permitted source establishes when this information is fixed relative to the outcome of the current loan; the outcome window is unpublished (U2) and the TARGET description is not used to infer timing (Q1).
- **CS-06.C1.AVAILABILITY** — The word 'Current' names no reference instant; this is insufficient timing evidence, not a signal (Q2).
- **CS-06.C2.OUTCOME** — No permitted source establishes when this information is fixed relative to the outcome of the current loan; the outcome window is unpublished (U2) and the TARGET description is not used to infer timing (Q1).
- **CS-06.C2.AVAILABILITY** — The word 'Current' names no reference instant; this is insufficient timing evidence, not a signal (Q2).
- **CS-06.C3.OUTCOME** — No permitted source establishes when this information is fixed relative to the outcome of the current loan; the outcome window is unpublished (U2) and the TARGET description is not used to infer timing (Q1).
- **CS-06.C3.AVAILABILITY** — The word 'Current' names no reference instant; this is insufficient timing evidence, not a signal (Q2).
- **CS-06.C4.OUTCOME** — The published wording ties the column to default or payment-difficulty events and does not place them before the application; the outcome window of the current loan is unpublished (U2).
- **CS-06.C4.AVAILABILITY** — The word 'Current' names no reference instant; this is insufficient timing evidence, not a signal (Q2).
- **CS-06.C5.OUTCOME** — No permitted source establishes when this information is fixed relative to the outcome of the current loan; the outcome window is unpublished (U2) and the TARGET description is not used to infer timing (Q1).
- **CS-06.C5.AVAILABILITY** — The description carries no timing wording; availability at the application is not established.

### CS-07 — bureau_balance MONTHS_BALANCE = 0

Evidence classes: CE-7.

| Unit | Column | OUTCOME | AVAILABILITY |
|---|---|---|---|
| CS-07.C1 | `MONTHS_BALANCE` | NOT_ASSESSABLE (step 4 — no rule decides) | SIGNAL_NOT_EXCLUDED (step 2 — AT1) |

| Check | Kind | Claim | Evidence | Consistency | Result |
|---|---|---|---|---|---|
| CS-07.C1.O1 | WORDING | A permitted source establishes whether the information derives from, or follows, the outcome of the current loan. | UNRESOLVED | NOT_TESTABLE | NONE (—) |
| CS-07.C1.A1 | WORDING | Published statement: "Month of balance relative to application date (-1 means the freshest balance date)" | DIRECT | CONFLICT | TRIGGER (AT1) |

| Unit | Quantity | Value | Label | Source |
|---|---|---:|---|---|
| CS-07.C1 | non_missing_rows | 27,299,925 | REUSED | `02-khao-sat-bureau` · `bang.bureau_balance.D.MONTHS_BALANCE.count` |
| CS-07.C1 | maximum | 0 | REUSED | `02-khao-sat-bureau` · `bang.bureau_balance.D.MONTHS_BALANCE.max` |
| CS-07.C1 | rows_at_0 | 610,965 | REUSED | `02-khao-sat-bureau` · `bang.bureau_balance.D.MONTHS_BALANCE.so_bang_0` |

Unresolved notes:

- **CS-07.C1.OUTCOME** — No permitted source establishes when this information is fixed relative to the outcome of the current loan; the outcome window is unpublished (U2) and the TARGET description is not used to infer timing (Q1).
- **CS-07.C1.AVAILABILITY** — Values at 0 lie beyond the period the description calls the freshest (D1); 0 is not read as the application month (C3). Related STEP 1.6 discrepancies: D1.

### CS-08 — bureau record possibly being the current loan

Evidence classes: CE-5.

| Unit | Column | OUTCOME | AVAILABILITY |
|---|---|---|---|
| CS-08.C1 | `DAYS_CREDIT` | NOT_ASSESSABLE (step 4 — no rule decides) | NOT_ASSESSABLE (step 4 — no rule decides; also met: AN1) |

| Check | Kind | Claim | Evidence | Consistency | Result |
|---|---|---|---|---|---|
| CS-08.C1.O1 | STRUCTURAL | Records at 0 denote the day of the current application. | UNRESOLVED | NOT_TESTABLE | NONE (—) |
| CS-08.C1.A1 | STRUCTURAL | Records at 0 denote the day of the current application. | UNRESOLVED | NOT_TESTABLE | NONE (—) |
| CS-08.C1.A2 | WORDING | Published statement: "How many days before current application did client apply for Credit Bureau credit" | DIRECT | CONSISTENT | ABSENT (AN1) |

| Unit | Quantity | Value | Label | Source |
|---|---|---:|---|---|
| CS-08.C1 | non_missing_rows | 1,716,428 | REUSED | `02-khao-sat-bureau` · `bang.bureau.D.DAYS_CREDIT.count` |
| CS-08.C1 | rows_at_0 | 25 | REUSED | `02-khao-sat-bureau` · `bang.bureau.D.DAYS_CREDIT.so_bang_0` |

Unresolved notes:

- **CS-08.C1.OUTCOME** — The column's own description does not state what the value 0 denotes, so records at 0 are not read as the reference day (Q4, A1).
- **CS-08.C1.AVAILABILITY** — The column's own description does not state what the value 0 denotes, so records at 0 are not read as the reference day (Q4, A1).

### CS-09 — previous_application possibly containing the current application

Evidence classes: CE-3, CE-5.

| Unit | Column | OUTCOME | AVAILABILITY |
|---|---|---|---|
| CS-09.C1 | `DAYS_DECISION` | NOT_ASSESSABLE (step 4 — no rule decides) | NOT_ASSESSABLE (step 4 — no rule decides) |

| Check | Kind | Claim | Evidence | Consistency | Result |
|---|---|---|---|---|---|
| CS-09.C1.O1 | STRUCTURAL | Records at 0 denote the day of the current application. | UNRESOLVED | NOT_TESTABLE | NONE (—) |
| CS-09.C1.A1 | STRUCTURAL | Records at 0 denote the day of the current application. | UNRESOLVED | NOT_TESTABLE | NONE (—) |
| CS-09.C1.A2 | WORDING | Published statement: "Relative to current application when was the decision about previous application made" | DIRECT | NOT_TESTABLE | NONE (—) |

| Unit | Quantity | Value | Label | Source |
|---|---|---:|---|---|
| CS-09.C1 | non_missing_rows | 1,670,214 | REUSED | `03-khao-sat-previous` · `bang.previous_application.D.DAYS_DECISION.count` |
| CS-09.C1 | maximum | -1 | REUSED | `03-khao-sat-previous` · `bang.previous_application.D.DAYS_DECISION.max` |
| CS-09.C1 | rows_at_0 | 0 | REUSED | `03-khao-sat-previous` · `bang.previous_application.D.DAYS_DECISION.so_bang_0` |

Unresolved notes:

- **CS-09.C1.OUTCOME** — The column's own description does not state what the value 0 denotes, so records at 0 are not read as the reference day (Q4, A1).
- **CS-09.C1.AVAILABILITY** — The column's own description does not state what the value 0 denotes, so records at 0 are not read as the reference day (Q4, A1). The description gives event timing relative to the current application but does not establish whether the event is scheduled or realized (Q5, C2).

### CS-10 — DAYS_LAST_DUE_1ST_VERSION positive values

Evidence classes: CE-3, CE-4.

| Unit | Column | OUTCOME | AVAILABILITY |
|---|---|---|---|
| CS-10.C1 | `DAYS_LAST_DUE_1ST_VERSION` | NOT_ASSESSABLE (step 4 — no rule decides) | NOT_ASSESSABLE (step 4 — no rule decides) |

| Check | Kind | Claim | Evidence | Consistency | Result |
|---|---|---|---|---|---|
| CS-10.C1.O1 | WORDING | A permitted source establishes whether the information derives from, or follows, the outcome of the current loan. | UNRESOLVED | NOT_TESTABLE | NONE (—) |
| CS-10.C1.A1 | WORDING | Published statement: "Relative to application date of current application when was the first due of the previous application" | DIRECT | NOT_TESTABLE | NONE (—) |

| Unit | Quantity | Value | Label | Source |
|---|---|---:|---|---|
| CS-10.C1 | non_missing_rows | 997,149 | REUSED | `03-khao-sat-previous` · `bang.previous_application.D.DAYS_LAST_DUE_1ST_VERSION.count` |
| CS-10.C1 | negative_rows | 678,188 | REUSED | `03-khao-sat-previous` · `bang.previous_application.D.DAYS_LAST_DUE_1ST_VERSION.so_am` |
| CS-10.C1 | rows_at_0 | 705 | REUSED | `03-khao-sat-previous` · `bang.previous_application.D.DAYS_LAST_DUE_1ST_VERSION.so_bang_0` |
| CS-10.C1 | positive_rows | 318,256 | REUSED | `05-temporal-semantics` · `inventory[table=previous_application.csv,column=DAYS_LAST_DUE_1ST_VERSION].raw_evidence[quantity=positive_rows].value` |
| CS-10.C1 | rows_equal_365243 | 93,864 | REUSED | `05-temporal-semantics` · `value_365243.op1_frequency[table=previous_application.csv,column=DAYS_LAST_DUE_1ST_VERSION].count.value` |
| CS-10.C1 | positive_values_not_equal_365243 | 224,392 | NEW | N-01 · raw `previous_application.csv` · `DAYS_LAST_DUE_1ST_VERSION` |

Unresolved notes:

- **CS-10.C1.OUTCOME** — No permitted source establishes when this information is fixed relative to the outcome of the current loan; the outcome window is unpublished (U2) and the TARGET description is not used to infer timing (Q1).
- **CS-10.C1.AVAILABILITY** — The description gives event timing relative to the current application but does not establish whether the event is scheduled or realized (Q5, C2).

### CS-11 — other previous_application date columns

Evidence classes: CE-3.

| Unit | Column | OUTCOME | AVAILABILITY |
|---|---|---|---|
| CS-11.C1 | `DAYS_DECISION` | NOT_ASSESSABLE (step 4 — no rule decides) | NOT_ASSESSABLE (step 4 — no rule decides) |
| CS-11.C2 | `DAYS_FIRST_DRAWING` | NOT_ASSESSABLE (step 4 — no rule decides) | NOT_ASSESSABLE (step 4 — no rule decides) |
| CS-11.C3 | `DAYS_FIRST_DUE` | NOT_ASSESSABLE (step 4 — no rule decides) | NOT_ASSESSABLE (step 4 — no rule decides) |
| CS-11.C4 | `DAYS_LAST_DUE` | NOT_ASSESSABLE (step 4 — no rule decides) | NOT_ASSESSABLE (step 4 — no rule decides) |
| CS-11.C5 | `DAYS_TERMINATION` | NOT_ASSESSABLE (step 4 — no rule decides) | NOT_ASSESSABLE (step 4 — no rule decides) |

| Check | Kind | Claim | Evidence | Consistency | Result |
|---|---|---|---|---|---|
| CS-11.C1.O1 | WORDING | A permitted source establishes whether the information derives from, or follows, the outcome of the current loan. | UNRESOLVED | NOT_TESTABLE | NONE (—) |
| CS-11.C1.A1 | WORDING | Published statement: "Relative to current application when was the decision about previous application made" | DIRECT | NOT_TESTABLE | NONE (—) |
| CS-11.C2.O1 | WORDING | A permitted source establishes whether the information derives from, or follows, the outcome of the current loan. | UNRESOLVED | NOT_TESTABLE | NONE (—) |
| CS-11.C2.A1 | WORDING | Published statement: "Relative to application date of current application when was the first disbursement of the previous application" | DIRECT | NOT_TESTABLE | NONE (—) |
| CS-11.C3.O1 | WORDING | A permitted source establishes whether the information derives from, or follows, the outcome of the current loan. | UNRESOLVED | NOT_TESTABLE | NONE (—) |
| CS-11.C3.A1 | WORDING | Published statement: "Relative to application date of current application when was the first due supposed to be of the previous application" | DIRECT | NOT_TESTABLE | NONE (—) |
| CS-11.C4.O1 | WORDING | A permitted source establishes whether the information derives from, or follows, the outcome of the current loan. | UNRESOLVED | NOT_TESTABLE | NONE (—) |
| CS-11.C4.A1 | WORDING | Published statement: "Relative to application date of current application when was the last due date of the previous application" | DIRECT | NOT_TESTABLE | NONE (—) |
| CS-11.C5.O1 | WORDING | A permitted source establishes whether the information derives from, or follows, the outcome of the current loan. | UNRESOLVED | NOT_TESTABLE | NONE (—) |
| CS-11.C5.A1 | WORDING | Published statement: "Relative to application date of current application when was the expected termination of the previous application" | DIRECT | NOT_TESTABLE | NONE (—) |

| Unit | Quantity | Value | Label | Source |
|---|---|---:|---|---|
| CS-11.C1 | non_missing_rows | 1,670,214 | REUSED | `03-khao-sat-previous` · `bang.previous_application.D.DAYS_DECISION.count` |
| CS-11.C1 | negative_rows | 1,670,214 | REUSED | `03-khao-sat-previous` · `bang.previous_application.D.DAYS_DECISION.so_am` |
| CS-11.C1 | rows_at_0 | 0 | REUSED | `03-khao-sat-previous` · `bang.previous_application.D.DAYS_DECISION.so_bang_0` |
| CS-11.C1 | positive_rows | 0 | REUSED | `05-temporal-semantics` · `inventory[table=previous_application.csv,column=DAYS_DECISION].raw_evidence[quantity=positive_rows].value` |
| CS-11.C1 | positive_values_not_equal_365243 | 0 | NEW | N-02 · raw `previous_application.csv` · `DAYS_DECISION` |
| CS-11.C2 | non_missing_rows | 997,149 | REUSED | `03-khao-sat-previous` · `bang.previous_application.D.DAYS_FIRST_DRAWING.count` |
| CS-11.C2 | negative_rows | 62,705 | REUSED | `03-khao-sat-previous` · `bang.previous_application.D.DAYS_FIRST_DRAWING.so_am` |
| CS-11.C2 | rows_at_0 | 0 | REUSED | `03-khao-sat-previous` · `bang.previous_application.D.DAYS_FIRST_DRAWING.so_bang_0` |
| CS-11.C2 | positive_rows | 934,444 | REUSED | `05-temporal-semantics` · `inventory[table=previous_application.csv,column=DAYS_FIRST_DRAWING].raw_evidence[quantity=positive_rows].value` |
| CS-11.C2 | rows_equal_365243 | 934,444 | REUSED | `05-temporal-semantics` · `value_365243.op1_frequency[table=previous_application.csv,column=DAYS_FIRST_DRAWING].count.value` |
| CS-11.C2 | positive_values_not_equal_365243 | 0 | NEW | N-03 · raw `previous_application.csv` · `DAYS_FIRST_DRAWING` |
| CS-11.C3 | non_missing_rows | 997,149 | REUSED | `03-khao-sat-previous` · `bang.previous_application.D.DAYS_FIRST_DUE.count` |
| CS-11.C3 | negative_rows | 956,504 | REUSED | `03-khao-sat-previous` · `bang.previous_application.D.DAYS_FIRST_DUE.so_am` |
| CS-11.C3 | rows_at_0 | 0 | REUSED | `03-khao-sat-previous` · `bang.previous_application.D.DAYS_FIRST_DUE.so_bang_0` |
| CS-11.C3 | positive_rows | 40,645 | REUSED | `05-temporal-semantics` · `inventory[table=previous_application.csv,column=DAYS_FIRST_DUE].raw_evidence[quantity=positive_rows].value` |
| CS-11.C3 | rows_equal_365243 | 40,645 | REUSED | `05-temporal-semantics` · `value_365243.op1_frequency[table=previous_application.csv,column=DAYS_FIRST_DUE].count.value` |
| CS-11.C3 | positive_values_not_equal_365243 | 0 | NEW | N-04 · raw `previous_application.csv` · `DAYS_FIRST_DUE` |
| CS-11.C4 | non_missing_rows | 997,149 | REUSED | `03-khao-sat-previous` · `bang.previous_application.D.DAYS_LAST_DUE.count` |
| CS-11.C4 | negative_rows | 785,928 | REUSED | `03-khao-sat-previous` · `bang.previous_application.D.DAYS_LAST_DUE.so_am` |
| CS-11.C4 | rows_at_0 | 0 | REUSED | `03-khao-sat-previous` · `bang.previous_application.D.DAYS_LAST_DUE.so_bang_0` |
| CS-11.C4 | positive_rows | 211,221 | REUSED | `05-temporal-semantics` · `inventory[table=previous_application.csv,column=DAYS_LAST_DUE].raw_evidence[quantity=positive_rows].value` |
| CS-11.C4 | rows_equal_365243 | 211,221 | REUSED | `05-temporal-semantics` · `value_365243.op1_frequency[table=previous_application.csv,column=DAYS_LAST_DUE].count.value` |
| CS-11.C4 | positive_values_not_equal_365243 | 0 | NEW | N-05 · raw `previous_application.csv` · `DAYS_LAST_DUE` |
| CS-11.C5 | non_missing_rows | 997,149 | REUSED | `03-khao-sat-previous` · `bang.previous_application.D.DAYS_TERMINATION.count` |
| CS-11.C5 | negative_rows | 771,236 | REUSED | `03-khao-sat-previous` · `bang.previous_application.D.DAYS_TERMINATION.so_am` |
| CS-11.C5 | rows_at_0 | 0 | REUSED | `03-khao-sat-previous` · `bang.previous_application.D.DAYS_TERMINATION.so_bang_0` |
| CS-11.C5 | positive_rows | 225,913 | REUSED | `05-temporal-semantics` · `inventory[table=previous_application.csv,column=DAYS_TERMINATION].raw_evidence[quantity=positive_rows].value` |
| CS-11.C5 | rows_equal_365243 | 225,913 | REUSED | `05-temporal-semantics` · `value_365243.op1_frequency[table=previous_application.csv,column=DAYS_TERMINATION].count.value` |
| CS-11.C5 | positive_values_not_equal_365243 | 0 | NEW | N-06 · raw `previous_application.csv` · `DAYS_TERMINATION` |

Unresolved notes:

- **CS-11.C1.OUTCOME** — No permitted source establishes when this information is fixed relative to the outcome of the current loan; the outcome window is unpublished (U2) and the TARGET description is not used to infer timing (Q1).
- **CS-11.C1.AVAILABILITY** — The description gives event timing relative to the current application but does not establish whether the event is scheduled or realized (Q5, C2).
- **CS-11.C2.OUTCOME** — No permitted source establishes when this information is fixed relative to the outcome of the current loan; the outcome window is unpublished (U2) and the TARGET description is not used to infer timing (Q1).
- **CS-11.C2.AVAILABILITY** — The description gives event timing relative to the current application but does not establish whether the event is scheduled or realized (Q5, C2).
- **CS-11.C3.OUTCOME** — No permitted source establishes when this information is fixed relative to the outcome of the current loan; the outcome window is unpublished (U2) and the TARGET description is not used to infer timing (Q1).
- **CS-11.C3.AVAILABILITY** — Scheduled or expected wording without an as-of-application statement; availability is not inferred from it (A4), and a future position is not a signal (OD-F).
- **CS-11.C4.OUTCOME** — No permitted source establishes when this information is fixed relative to the outcome of the current loan; the outcome window is unpublished (U2) and the TARGET description is not used to infer timing (Q1).
- **CS-11.C4.AVAILABILITY** — The description gives event timing relative to the current application but does not establish whether the event is scheduled or realized (Q5, C2).
- **CS-11.C5.OUTCOME** — No permitted source establishes when this information is fixed relative to the outcome of the current loan; the outcome window is unpublished (U2) and the TARGET description is not used to infer timing (Q1).
- **CS-11.C5.AVAILABILITY** — Scheduled or expected wording without an as-of-application statement; availability is not inferred from it (A4), and a future position is not a signal (OD-F).

### CS-12 — installments_payments date columns

Evidence classes: CE-3.

| Unit | Column | OUTCOME | AVAILABILITY |
|---|---|---|---|
| CS-12.C1 | `DAYS_INSTALMENT` | NOT_ASSESSABLE (step 4 — no rule decides) | NOT_ASSESSABLE (step 4 — no rule decides) |
| CS-12.C2 | `DAYS_ENTRY_PAYMENT` | NOT_ASSESSABLE (step 4 — no rule decides) | NOT_ASSESSABLE (step 4 — no rule decides) |

| Check | Kind | Claim | Evidence | Consistency | Result |
|---|---|---|---|---|---|
| CS-12.C1.O1 | WORDING | A permitted source establishes whether the information derives from, or follows, the outcome of the current loan. | UNRESOLVED | NOT_TESTABLE | NONE (—) |
| CS-12.C1.A1 | WORDING | Published statement: "When the installment of previous credit was supposed to be paid (relative to application date of current loan)" | DIRECT | NOT_TESTABLE | NONE (—) |
| CS-12.C2.O1 | WORDING | A permitted source establishes whether the information derives from, or follows, the outcome of the current loan. | UNRESOLVED | NOT_TESTABLE | NONE (—) |
| CS-12.C2.A1 | WORDING | Published statement: "When was the installments of previous credit paid actually (relative to application date of current loan)" | DIRECT | NOT_TESTABLE | NONE (—) |

| Unit | Quantity | Value | Label | Source |
|---|---|---:|---|---|
| CS-12.C1 | non_missing_rows | 13,605,401 | REUSED | `03-khao-sat-previous` · `bang.installments_payments.D.DAYS_INSTALMENT.count` |
| CS-12.C1 | maximum | -1 | REUSED | `03-khao-sat-previous` · `bang.installments_payments.D.DAYS_INSTALMENT.max` |
| CS-12.C1 | rows_at_0 | 0 | REUSED | `03-khao-sat-previous` · `bang.installments_payments.D.DAYS_INSTALMENT.so_bang_0` |
| CS-12.C1 | negative_rows | 13,605,401 | REUSED | `03-khao-sat-previous` · `bang.installments_payments.D.DAYS_INSTALMENT.so_am` |
| CS-12.C2 | non_missing_rows | 13,602,496 | REUSED | `03-khao-sat-previous` · `bang.installments_payments.D.DAYS_ENTRY_PAYMENT.count` |
| CS-12.C2 | maximum | -1 | REUSED | `03-khao-sat-previous` · `bang.installments_payments.D.DAYS_ENTRY_PAYMENT.max` |
| CS-12.C2 | rows_at_0 | 0 | REUSED | `03-khao-sat-previous` · `bang.installments_payments.D.DAYS_ENTRY_PAYMENT.so_bang_0` |
| CS-12.C2 | negative_rows | 13,602,496 | REUSED | `03-khao-sat-previous` · `bang.installments_payments.D.DAYS_ENTRY_PAYMENT.so_am` |

Unresolved notes:

- **CS-12.C1.OUTCOME** — No permitted source establishes when this information is fixed relative to the outcome of the current loan; the outcome window is unpublished (U2) and the TARGET description is not used to infer timing (Q1).
- **CS-12.C1.AVAILABILITY** — Scheduled or expected wording without an as-of-application statement; availability is not inferred from it (A4), and a future position is not a signal (OD-F).
- **CS-12.C2.OUTCOME** — No permitted source establishes when this information is fixed relative to the outcome of the current loan; the outcome window is unpublished (U2) and the TARGET description is not used to infer timing (Q1).
- **CS-12.C2.AVAILABILITY** — The event is published as realized, but every non-missing value lies on one side of zero and the DAYS_ sign convention is UNRESOLVED (U1), so its position relative to the application cannot be established.

### CS-13 — POS_CASH_balance and credit_card_balance MONTHS_BALANCE

Evidence classes: CE-3.

| Unit | Column | OUTCOME | AVAILABILITY |
|---|---|---|---|
| CS-13.C1 | `MONTHS_BALANCE` | NOT_ASSESSABLE (step 4 — no rule decides) | NO_SIGNAL_OBSERVED (step 3 — AN3) |
| CS-13.C2 | `MONTHS_BALANCE` | NOT_ASSESSABLE (step 4 — no rule decides) | NOT_ASSESSABLE (step 4 — no rule decides) |

| Check | Kind | Claim | Evidence | Consistency | Result |
|---|---|---|---|---|---|
| CS-13.C1.O1 | WORDING | A permitted source establishes whether the information derives from, or follows, the outcome of the current loan. | UNRESOLVED | NOT_TESTABLE | NONE (—) |
| CS-13.C1.A1 | WORDING | Published statement: "Month of balance relative to application date (-1 means the information to the freshest monthly snapshot, 0 means the information at application - often it will be the same as -1 as many banks are not updating the information to Credit Bureau regularly )" | DIRECT | CONSISTENT | ABSENT (AN3) |
| CS-13.C2.O1 | WORDING | A permitted source establishes whether the information derives from, or follows, the outcome of the current loan. | UNRESOLVED | NOT_TESTABLE | NONE (—) |
| CS-13.C2.A1 | WORDING | Published statement: "Month of balance relative to application date (-1 means the freshest balance date)" | DIRECT | CONSISTENT | NONE (—) |

| Unit | Quantity | Value | Label | Source |
|---|---|---:|---|---|
| CS-13.C1 | maximum | -1 | REUSED | `04-khao-sat-pos-card` · `bang.POS_CASH_balance.D.MONTHS_BALANCE.max` |
| CS-13.C1 | rows_at_0 | 0 | REUSED | `04-khao-sat-pos-card` · `bang.POS_CASH_balance.D.MONTHS_BALANCE.so_bang_0` |
| CS-13.C2 | maximum | -1 | REUSED | `04-khao-sat-pos-card` · `bang.credit_card_balance.D.MONTHS_BALANCE.max` |
| CS-13.C2 | rows_at_0 | 0 | REUSED | `04-khao-sat-pos-card` · `bang.credit_card_balance.D.MONTHS_BALANCE.so_bang_0` |

Unresolved notes:

- **CS-13.C1.OUTCOME** — No permitted source establishes when this information is fixed relative to the outcome of the current loan; the outcome window is unpublished (U2) and the TARGET description is not used to infer timing (Q1).
- **CS-13.C2.OUTCOME** — No permitted source establishes when this information is fixed relative to the outcome of the current loan; the outcome window is unpublished (U2) and the TARGET description is not used to infer timing (Q1).
- **CS-13.C2.AVAILABILITY** — The table's own description names only the freshest period, -1, not where the application point lies (A2, Q3).

### CS-14 — same person under several SK_ID_CURR

Evidence classes: CE-5.

| Unit | Column | OUTCOME | AVAILABILITY |
|---|---|---|---|
| CS-14.C1 | `SK_ID_CURR` | NOT_ASSESSABLE (step 4 — no rule decides) | NOT_ASSESSABLE (step 4 — no rule decides) |

| Check | Kind | Claim | Evidence | Consistency | Result |
|---|---|---|---|---|---|
| CS-14.C1.O1 | STRUCTURAL | One person may appear under several SK_ID_CURR. | UNRESOLVED | NOT_TESTABLE | NONE (—) |
| CS-14.C1.A1 | STRUCTURAL | One person may appear under several SK_ID_CURR. | UNRESOLVED | NOT_TESTABLE | NONE (—) |

Unresolved notes:

- **CS-14.C1.OUTCOME** — Same-person linkage across SK_ID_CURR is NOT_TESTABLE; no identity inference is made (OD-L).
- **CS-14.C1.AVAILABILITY** — Same-person linkage across SK_ID_CURR is NOT_TESTABLE; no identity inference is made (OD-L).

### CS-15 — identical applications with different outcomes

Evidence classes: CE-5.

| Unit | Column | OUTCOME | AVAILABILITY |
|---|---|---|---|
| CS-15.C1 | column set | NOT_ASSESSABLE (step 4 — no rule decides) | NOT_ASSESSABLE (step 4 — no rule decides) |

| Check | Kind | Claim | Evidence | Consistency | Result |
|---|---|---|---|---|---|
| CS-15.C1.O1 | STRUCTURAL | Identical applications may carry different outcomes across rows. | UNRESOLVED | NOT_TESTABLE | NONE (—) |
| CS-15.C1.A1 | STRUCTURAL | Identical applications may carry different outcomes across rows. | UNRESOLVED | NOT_TESTABLE | NONE (—) |

| Unit | Quantity | Value | Label | Source |
|---|---|---:|---|---|
| CS-15.C1 | duplicate_rows_excluding_only_SK_ID_CURR (context only) | 0 | REUSED | `01-khao-sat-application-train` · `F.trung_lap_bo_id` |

Unresolved notes:

- **CS-15.C1.OUTCOME** — Different outcomes cannot be compared without TARGET, and the structural row comparison is deferred (see the deferred item); the column set is one structural/key unit (R1).
- **CS-15.C1.AVAILABILITY** — Different outcomes cannot be compared without TARGET, and the structural row comparison is deferred (see the deferred item); the column set is one structural/key unit (R1).

### CS-16 — identifiers (SK_ID_*)

Evidence classes: CE-5.

| Unit | Column | OUTCOME | AVAILABILITY |
|---|---|---|---|
| CS-16.C1 | `SK_ID_CURR` | NOT_ASSESSABLE (step 4 — no rule decides) | NOT_ASSESSABLE (step 4 — no rule decides) |
| CS-16.C2 | `SK_ID_BUREAU` | NOT_ASSESSABLE (step 4 — no rule decides) | NOT_ASSESSABLE (step 4 — no rule decides) |
| CS-16.C3 | `SK_ID_PREV` | NOT_ASSESSABLE (step 4 — no rule decides) | NOT_ASSESSABLE (step 4 — no rule decides) |

| Check | Kind | Claim | Evidence | Consistency | Result |
|---|---|---|---|---|---|
| CS-16.C1.O1 | STRUCTURAL | The column is the key-defining identifier of its table. | DIRECT | NOT_TESTABLE | NONE (—) |
| CS-16.C1.A1 | STRUCTURAL | The column is the key-defining identifier of its table. | DIRECT | NOT_TESTABLE | NONE (—) |
| CS-16.C2.O1 | STRUCTURAL | The column is the key-defining identifier of its table. | DIRECT | NOT_TESTABLE | NONE (—) |
| CS-16.C2.A1 | STRUCTURAL | The column is the key-defining identifier of its table. | DIRECT | NOT_TESTABLE | NONE (—) |
| CS-16.C3.O1 | STRUCTURAL | The column is the key-defining identifier of its table. | DIRECT | NOT_TESTABLE | NONE (—) |
| CS-16.C3.A1 | STRUCTURAL | The column is the key-defining identifier of its table. | DIRECT | NOT_TESTABLE | NONE (—) |

| Unit | Quantity | Value | Label | Source |
|---|---|---:|---|---|
| CS-16.C1 | key_unique | true | REUSED | `01-khao-sat-application-train` · `F.khoa_duy_nhat` |
| CS-16.C2 | distinct_keys | 1,716,428 | REUSED | `02-khao-sat-bureau` · `K.K3_cardinality.'bureau.SK_ID_BUREAU_phan_biet'` |
| CS-16.C3 | distinct_keys | 1,670,214 | REUSED | `03-khao-sat-previous` · `K.K3_cardinality.'previous_application.SK_ID_PREV_phan_biet'` |

Unresolved notes:

- **CS-16.C1.OUTCOME** — An identifier or key role is not by itself a signal (A5); no permitted check assesses whether the coding carries outcome or timing information.
- **CS-16.C1.AVAILABILITY** — An identifier or key role is not by itself a signal (A5); no permitted check assesses whether the coding carries outcome or timing information.
- **CS-16.C2.OUTCOME** — An identifier or key role is not by itself a signal (A5); no permitted check assesses whether the coding carries outcome or timing information.
- **CS-16.C2.AVAILABILITY** — An identifier or key role is not by itself a signal (A5); no permitted check assesses whether the coding carries outcome or timing information.
- **CS-16.C3.OUTCOME** — An identifier or key role is not by itself a signal (A5); no permitted check assesses whether the coding carries outcome or timing information.
- **CS-16.C3.AVAILABILITY** — An identifier or key role is not by itself a signal (A5); no permitted check assesses whether the coding carries outcome or timing information.

### CS-17 — previous_application status columns

Evidence classes: CE-2.

| Unit | Column | OUTCOME | AVAILABILITY |
|---|---|---|---|
| CS-17.C1 | `NAME_CONTRACT_STATUS` | NOT_ASSESSABLE (step 4 — no rule decides) | NOT_ASSESSABLE (step 4 — no rule decides) |
| CS-17.C2 | `CODE_REJECT_REASON` | NOT_ASSESSABLE (step 4 — no rule decides) | NOT_ASSESSABLE (step 4 — no rule decides) |

| Check | Kind | Claim | Evidence | Consistency | Result |
|---|---|---|---|---|---|
| CS-17.C1.O1 | WORDING | A permitted source establishes whether the information derives from, or follows, the outcome of the current loan. | UNRESOLVED | NOT_TESTABLE | NONE (—) |
| CS-17.C1.A1 | WORDING | The published description states when the information is available relative to the application. | UNRESOLVED | NOT_TESTABLE | NONE (—) |
| CS-17.C2.O1 | WORDING | A permitted source establishes whether the information derives from, or follows, the outcome of the current loan. | UNRESOLVED | NOT_TESTABLE | NONE (—) |
| CS-17.C2.A1 | WORDING | The published description states when the information is available relative to the application. | UNRESOLVED | NOT_TESTABLE | NONE (—) |

| Unit | Quantity | Value | Label | Source |
|---|---|---:|---|---|
| CS-17.C1 | category_frequencies | Approved 1,036,781 · Canceled 316,319 · Refused 290,678 · Unused offer 26,436 | REUSED | `03-khao-sat-previous` · `bang.previous_application.E.NAME_CONTRACT_STATUS.tan_so` |
| CS-17.C2 | category_frequencies | XAP 1,353,093 · HC 175,231 · LIMIT 55,680 · SCO 37,467 · CLIENT 26,436 · SCOFR 12,811 · XNA 5,244 · VERIF 3,535 · SYSTEM 717 | REUSED | `03-khao-sat-previous` · `bang.previous_application.E.CODE_REJECT_REASON.tan_so` |

Unresolved notes:

- **CS-17.C1.OUTCOME** — No permitted source establishes when this information is fixed relative to the outcome of the current loan; the outcome window is unpublished (U2) and the TARGET description is not used to infer timing (Q1).
- **CS-17.C1.AVAILABILITY** — The description carries no timing wording; availability at the application is not established.
- **CS-17.C2.OUTCOME** — No permitted source establishes when this information is fixed relative to the outcome of the current loan; the outcome window is unpublished (U2) and the TARGET description is not used to infer timing (Q1).
- **CS-17.C2.AVAILABILITY** — The description carries no timing wording; availability at the application is not established.

## 6. Status counts per dimension

| Dimension | NO_SIGNAL_OBSERVED | SIGNAL_OBSERVED | SIGNAL_NOT_EXCLUDED | NOT_ASSESSABLE | Units |
|---|---:|---:|---:|---:|---:|
| OUTCOME | 0 | 0 | 5 | 35 | 40 |
| AVAILABILITY | 7 | 0 | 3 | 30 | 40 |

Counts are descriptive only.

## 7. Unresolved items

| # | Item |
|---|---|
| U1 | DAYS_ sign convention not published; not inferred from MONTHS_BALANCE (P2) |
| U2 | outcome window: X and Y of the outcome description not published |
| U3 | 365243 keeps the status [CHƯA XÁC ĐỊNH] |
| U4 | observation time of the 'Current' bureau columns |
| U5 | availability time and construction of EXT_SOURCE_1/2/3 |
| U6 | meaning of MONTHS_BALANCE = 0 in bureau_balance |
| U7 | whether all application_train DAYS_ columns share one reference instant (D6) |
| U8 | same person under several SK_ID_CURR |
| U9 | STEP 1.6 discrepancies D1–D8, all UNRESOLVED |
| U10 | the deferred structural row comparison (see the deferred item) |
| U11 | phase wording of the PHASE 2 audit gate (see boundary statement B8) |

Recorded during the build:

| Reason | Units | Note |
|---|---|---|
| AS_OF_UNANCHORED | CS-06.C1, CS-06.C2, CS-06.C3, CS-06.C4 | The word 'Current' names no reference instant; this is insufficient timing evidence, not a signal (Q2). |
| CONTRADICTED_DAYS | CS-04.C1, CS-05.C1 | The published timing statement is contradicted by the raw data; the contradicting values cannot be positioned because the DAYS_ sign convention is UNRESOLVED (U1). |
| CONTRADICTED_MONTHS | CS-07.C1 | Values at 0 lie beyond the period the description calls the freshest (D1); 0 is not read as the application month (C3). |
| EVENT_UNRESOLVED | CS-09.C1, CS-10.C1, CS-11.C1, CS-11.C2, CS-11.C4 | The description gives event timing relative to the current application but does not establish whether the event is scheduled or realized (Q5, C2). |
| IDENTICAL_ROWS | CS-15.C1 | Different outcomes cannot be compared without TARGET, and the structural row comparison is deferred (see the deferred item); the column set is one structural/key unit (R1). |
| KEY_ROLE | CS-16.C1, CS-16.C2, CS-16.C3 | An identifier or key role is not by itself a signal (A5); no permitted check assesses whether the coding carries outcome or timing information. |
| NO_TIMING | CS-01.C1, CS-01.C2, CS-01.C3, CS-02.C1, CS-02.C2, CS-02.C3, CS-02.C4, CS-06.C5, CS-17.C1, CS-17.C2 | The description carries no timing wording; availability at the application is not established. |
| OUTCOME_EVENTS | CS-02.C1, CS-02.C2, CS-02.C3, CS-02.C4, CS-06.C4 | The published wording ties the column to default or payment-difficulty events and does not place them before the application; the outcome window of the current loan is unpublished (U2). |
| OUTCOME_TIMING | CS-01.C1, CS-01.C2, CS-01.C3, CS-03.C1, CS-03.C2, CS-03.C3, CS-03.C4, CS-03.C5, CS-03.C6, CS-04.C1, CS-05.C1, CS-06.C1, CS-06.C2, CS-06.C3, CS-06.C5, CS-07.C1, CS-10.C1, CS-11.C1, CS-11.C2, CS-11.C3, CS-11.C4, CS-11.C5, CS-12.C1, CS-12.C2, CS-13.C1, CS-13.C2, CS-17.C1, CS-17.C2 | No permitted source establishes when this information is fixed relative to the outcome of the current loan; the outcome window is unpublished (U2) and the TARGET description is not used to infer timing (Q1). |
| PER_TABLE_NO_POINT | CS-13.C2 | The table's own description names only the freshest period, -1, not where the application point lies (A2, Q3). |
| REALIZED_ONE_SIDE | CS-12.C2 | The event is published as realized, but every non-missing value lies on one side of zero and the DAYS_ sign convention is UNRESOLVED (U1), so its position relative to the application cannot be established. |
| SAME_PERSON | CS-14.C1 | Same-person linkage across SK_ID_CURR is NOT_TESTABLE; no identity inference is made (OD-L). |
| SCHEDULED_NO_AS_OF | CS-11.C3, CS-11.C5, CS-12.C1 | Scheduled or expected wording without an as-of-application statement; availability is not inferred from it (A4), and a future position is not a signal (OD-F). |
| ZERO_NOT_DEFINED | CS-08.C1, CS-09.C1 | The column's own description does not state what the value 0 denotes, so records at 0 are not read as the reference day (Q4, A1). |

## 8. D1–D8 cross-reference

| Code | Title | Consistency | Resolution | Units |
|---|---|---|---|---|
| D1 | MONTHS_BALANCE value 0 across the three tables | CONFLICT | UNRESOLVED | CS-07.C1, CS-13.C1, CS-13.C2 |
| D2 | DAYS_CREDIT_UPDATE has positive values | PARTIALLY_CONSISTENT | UNRESOLVED | CS-04.C1 |
| D3 | DAYS_CREDIT_ENDDATE is published as a remaining duration | CONFLICT | UNRESOLVED | CS-05.C1 |
| D4 | DAYS_ENTRY_PAYMENT reaches further back than DAYS_INSTALMENT | NOT_TESTABLE | UNRESOLVED | CS-12.C1, CS-12.C2 |
| D5 | Extreme lower bounds in bureau | NOT_TESTABLE | UNRESOLVED | CS-04.C1, CS-05.C1, CS-08.C1 |
| D6 | One reference point for every application_train DAYS_* column | NOT_TESTABLE | UNRESOLVED | — |
| D7 | DAYS_BIRTH is published as an age but every value is negative | CONFLICT | UNRESOLVED | — |
| D8 | DAYS_EMPLOYED has a positive subset | PARTIALLY_CONSISTENT | UNRESOLVED | — |

Cited from STEP 1.6, unchanged.

## 9. Deferred item

N2 is PENDING / DEFERRED and was not executed.

## 10. Questions handed to PHASE 2

- **CS-01.OUTCOME** — What evidence, if any, can PHASE 2 obtain to assess CS-01 (OUTCOME), which STEP 1.7 could not assess with its permitted evidence?
- **CS-01.AVAILABILITY** — What evidence, if any, can PHASE 2 obtain to assess CS-01 (AVAILABILITY), which STEP 1.7 could not assess with its permitted evidence?
- **CS-02.OUTCOME** — Which feature-level audit evidence in PHASE 2 would settle the signal that STEP 1.7 could not exclude for CS-02 (OUTCOME)?
- **CS-02.AVAILABILITY** — What evidence, if any, can PHASE 2 obtain to assess CS-02 (AVAILABILITY), which STEP 1.7 could not assess with its permitted evidence?
- **CS-03.OUTCOME** — What evidence, if any, can PHASE 2 obtain to assess CS-03 (OUTCOME), which STEP 1.7 could not assess with its permitted evidence?
- **CS-03.AVAILABILITY** — What does the PHASE 2 feature-level audit show for features built from CS-03 (AVAILABILITY), given that STEP 1.7 observed no signal within its own scope only?
- **CS-04.OUTCOME** — What evidence, if any, can PHASE 2 obtain to assess CS-04 (OUTCOME), which STEP 1.7 could not assess with its permitted evidence?
- **CS-04.AVAILABILITY** — Which feature-level audit evidence in PHASE 2 would settle the signal that STEP 1.7 could not exclude for CS-04 (AVAILABILITY)?
- **CS-05.OUTCOME** — What evidence, if any, can PHASE 2 obtain to assess CS-05 (OUTCOME), which STEP 1.7 could not assess with its permitted evidence?
- **CS-05.AVAILABILITY** — Which feature-level audit evidence in PHASE 2 would settle the signal that STEP 1.7 could not exclude for CS-05 (AVAILABILITY)?
- **CS-06.OUTCOME** — How should the PHASE 2 feature-level audit examine the constituents of CS-06 (OUTCOME), whose STEP 1.7 statuses differ?
- **CS-06.AVAILABILITY** — What evidence, if any, can PHASE 2 obtain to assess CS-06 (AVAILABILITY), which STEP 1.7 could not assess with its permitted evidence?
- **CS-07.OUTCOME** — What evidence, if any, can PHASE 2 obtain to assess CS-07 (OUTCOME), which STEP 1.7 could not assess with its permitted evidence?
- **CS-07.AVAILABILITY** — Which feature-level audit evidence in PHASE 2 would settle the signal that STEP 1.7 could not exclude for CS-07 (AVAILABILITY)?
- **CS-08.OUTCOME** — What evidence, if any, can PHASE 2 obtain to assess CS-08 (OUTCOME), which STEP 1.7 could not assess with its permitted evidence?
- **CS-08.AVAILABILITY** — What evidence, if any, can PHASE 2 obtain to assess CS-08 (AVAILABILITY), which STEP 1.7 could not assess with its permitted evidence?
- **CS-09.OUTCOME** — What evidence, if any, can PHASE 2 obtain to assess CS-09 (OUTCOME), which STEP 1.7 could not assess with its permitted evidence?
- **CS-09.AVAILABILITY** — What evidence, if any, can PHASE 2 obtain to assess CS-09 (AVAILABILITY), which STEP 1.7 could not assess with its permitted evidence?
- **CS-10.OUTCOME** — What evidence, if any, can PHASE 2 obtain to assess CS-10 (OUTCOME), which STEP 1.7 could not assess with its permitted evidence?
- **CS-10.AVAILABILITY** — What evidence, if any, can PHASE 2 obtain to assess CS-10 (AVAILABILITY), which STEP 1.7 could not assess with its permitted evidence?
- **CS-11.OUTCOME** — What evidence, if any, can PHASE 2 obtain to assess CS-11 (OUTCOME), which STEP 1.7 could not assess with its permitted evidence?
- **CS-11.AVAILABILITY** — What evidence, if any, can PHASE 2 obtain to assess CS-11 (AVAILABILITY), which STEP 1.7 could not assess with its permitted evidence?
- **CS-12.OUTCOME** — What evidence, if any, can PHASE 2 obtain to assess CS-12 (OUTCOME), which STEP 1.7 could not assess with its permitted evidence?
- **CS-12.AVAILABILITY** — What evidence, if any, can PHASE 2 obtain to assess CS-12 (AVAILABILITY), which STEP 1.7 could not assess with its permitted evidence?
- **CS-13.OUTCOME** — What evidence, if any, can PHASE 2 obtain to assess CS-13 (OUTCOME), which STEP 1.7 could not assess with its permitted evidence?
- **CS-13.AVAILABILITY** — How should the PHASE 2 feature-level audit examine the constituents of CS-13 (AVAILABILITY), whose STEP 1.7 statuses differ?
- **CS-14.OUTCOME** — What evidence, if any, can PHASE 2 obtain to assess CS-14 (OUTCOME), which STEP 1.7 could not assess with its permitted evidence?
- **CS-14.AVAILABILITY** — What evidence, if any, can PHASE 2 obtain to assess CS-14 (AVAILABILITY), which STEP 1.7 could not assess with its permitted evidence?
- **CS-15.OUTCOME** — What evidence, if any, can PHASE 2 obtain to assess CS-15 (OUTCOME), which STEP 1.7 could not assess with its permitted evidence?
- **CS-15.AVAILABILITY** — What evidence, if any, can PHASE 2 obtain to assess CS-15 (AVAILABILITY), which STEP 1.7 could not assess with its permitted evidence?
- **CS-16.OUTCOME** — What evidence, if any, can PHASE 2 obtain to assess CS-16 (OUTCOME), which STEP 1.7 could not assess with its permitted evidence?
- **CS-16.AVAILABILITY** — What evidence, if any, can PHASE 2 obtain to assess CS-16 (AVAILABILITY), which STEP 1.7 could not assess with its permitted evidence?
- **CS-17.OUTCOME** — What evidence, if any, can PHASE 2 obtain to assess CS-17 (OUTCOME), which STEP 1.7 could not assess with its permitted evidence?
- **CS-17.AVAILABILITY** — What evidence, if any, can PHASE 2 obtain to assess CS-17 (AVAILABILITY), which STEP 1.7 could not assess with its permitted evidence?

## 11. Diagnostic cross-tab

**This cross-tab is a DIAGNOSTIC, NOT mathematical evidence of independence.** Independence of the two axes rests on the document and source-code checks.

| Evidence level | CONSISTENT | PARTIALLY_CONSISTENT | CONFLICT | NOT_TESTABLE |
|---|---:|---:|---:|---:|
| DIRECT | 3 | 1 | 2 | 26 |
| SUPPORTED | 0 | 0 | 0 | 0 |
| INFERRED | 0 | 0 | 0 | 0 |
| UNRESOLVED | 0 | 0 | 0 | 50 |

## 12. Provenance and determinism

| Item | Value |
|---|---|
| Build date | `2026-09-29` |
| Raw integrity | PASS 8/8 SHA-256, before and after the build |
| Script SHA-256 | `fdd367b50ecfbb43a224f87475aedc699b27727c0eeab1d9e04d3d9d848ad746` |
| Common module SHA-256 | `a0d19bd42aa66c5cff16f89b2cc4de14e2875ff66d3ac0b9810d898fd513f4ff` (frozen, `e851ba7`) |
| Dictionary SHA-256 | `3b78e35f89c381180d48fcf02f157b1f9767f7aef229894c8f7250bbce3e03f8` |
| Contract SHA-256 | `ce061cf95147b5208dded62517f65e9dcb09b9cfd5bf2103c748a725d62cff5c` |
| Plan SHA-256 | `b1b97b7acaf9d9de3f198ef49eb796e485b5a5f39170253c14ad4322c41447e8` |
| `docs/evidence/01-khao-sat-application-train/evidence.json` | `cd91980` · `6d62d55c56bedf37d5a7a5cc61f467abce9bbe8dd791953f76d1db119e6526d5` |
| `docs/evidence/02-khao-sat-bureau/evidence.json` | `0cb5627` · `b8d8ecb17b44b364880c3270ec5297f65d47e0d72ebc0c2a9d70321e8dfa7db8` |
| `docs/evidence/03-khao-sat-previous/evidence.json` | `18e5436` · `b9348465daa2b73761406681f5f09b80f8a7c6d147a65c13afcca6f0ef847cb2` |
| `docs/evidence/04-khao-sat-pos-card/evidence.json` | `e851ba7` · `1146b795792ca5f59ccd15dad12ca754332d78446703cb1f23d2f4e48a2576ce` |
| `docs/evidence/05-temporal-semantics/evidence.json` | `224c3c6` · `6f5e4b271ef441ea3d1b6965fffcee1668bb8b2feca577757ed18d036f2d9983` |
| Python · pandas · numpy | 3.12.4 · 2.2.3 · 2.5.3 |
| Determinism | 3 builds with PYTHONHASHSEED 0 → 1 → 0, byte comparison of the report and the evidence |
