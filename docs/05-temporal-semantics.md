# STEP 1.6 — Temporal Semantics

> **DESCRIPTIVE ONLY — NON-PARAMETER.** This report classifies columns from their official descriptions and compares published semantics with observed raw values. It transforms no data and builds no feature.
>
> Build date `2026-09-28` · contract `plans/260925-roadmap-phase-0-10/execution-contract-step-1-6.md` · plan `plans/260925-roadmap-phase-0-10/execution-plan-step-1-6.md` · script `scripts/temporal_semantics.py` · evidence `docs/evidence/05-temporal-semantics/evidence.json`

## 1. Scope and boundaries

STEP 1.6 answers four questions: what a temporal variable is in this dataset; which columns satisfy that definition and in which group; what each one measures, against which reference point and in which unit; and whether the observed raw data are consistent with the official description.

**STEP 1.6 draws no leakage conclusion.** No sentence of this report says that a column causes leakage, is safe, or sees the future; that question belongs to STEP 1.7.

**No difference between two columns was computed.** Value ranges of different columns are compared only as separately described ranges.

**No value was converted to an absolute calendar date.** Every number is reported as it appears in the raw files.

**No winner is picked between the raw data and the dictionary.** Raw data are authoritative for observed fact; the official dictionary is authoritative for published semantics.

## 2. Method

**Operational definition (contract §3).** A temporal variable is a variable whose value DIRECTLY represents a position in time relative to a reference point (group A), a span of time such as a duration, length or age (group B), or a calendar component (group C), and whose classification is backed by semantic evidence, preferably from the official dictionary. Column names, prefixes, keywords and data patterns were not used to classify.

| Round | Work | Input | Output |
|---|---|---|---|
| V1 | Quote each of the 219 official descriptions verbatim | `docs/tu-dien-du-lieu.md` | `dictionary_quote` |
| V2 | Apply the operational definition; assign exactly one of five labels | the quote only, no data | `classification` |
| V3 | For A, B, C columns: one evidence level and one consistency status | quote + structural evidence | two axes |

**How the contract's consistency statuses were applied.** A test is derived only from a statement the description publishes, quoted in §5. For a statement about each row (for example, an age is not negative) the applicable observations are the column's non-missing values. When all of them match, the status is CONSISTENT; otherwise contract §6 decides by the match rate: strictly above 0.50 gives PARTIALLY_CONSISTENT and the non-matching rows are counted; 0.50 or below gives CONFLICT. A statement about the column as a whole (for example, which value is the freshest) has no row-level match rate; a contradiction gives CONFLICT. A description that names a reference point but publishes no unit, direction or range gives NOT_TESTABLE.

**Sign convention.** The dictionary publishes a sign convention only for `MONTHS_BALANCE` ("-1 means the freshest …"). For the day-offset columns it says "before" or "since" but not which sign encodes that. Those tests therefore check only that the values lie on one side of zero; they do not assume which side means "before".

**Numbers.** Every number carries one label: `REUSED` (committed evidence of STEP 1.2–1.5, traced by file, commit and JSON key) or `NEW` (measured in this run). A number is REUSED COMMITTED EVIDENCE only when all four conditions hold: same definition, same population (every row of the raw file), same computation (non-missing values, NaN excluded) and traceable provenance (evidence file, commit, JSON key). The STEP 1.2-1.5 statistics reused here - count, missing, distinct, min, max, negative count, zero count, month-range continuity and month-sequence structure - were computed on the full raw tables with exactly these definitions. Everything else is a NEW STEP 1.6 MEASUREMENT.

## 3. Inventory 219/219

| Label | Meaning | Columns |
|---|---|---:|
| A | TEMPORAL POSITION / RELATIVE TIME | 18 |
| B | DURATION / TEMPORAL LENGTH | 10 |
| C | CALENDAR COMPONENT | 4 |
| TEMPORAL-RELATED | TEMPORAL-RELATED / NOT PRIMARY TEMPORAL VARIABLE | 13 |
| NOT TEMPORAL | NOT TEMPORAL | 174 |
| **Total** | | **219** |

### 3.1. Groups A, B and C

| Table | Column | Group | Reference point (quoted) | Unit (quoted) | Evidence | Consistency |
|---|---|:-:|---|---|---|---|
| `application_train.csv` | `DAYS_BIRTH` | B | at the time of application | in days | DIRECT | CONFLICT |
| `application_train.csv` | `DAYS_EMPLOYED` | A | before the application | How many days | DIRECT | PARTIALLY_CONSISTENT |
| `application_train.csv` | `DAYS_REGISTRATION` | A | before the application | How many days | DIRECT | CONSISTENT |
| `application_train.csv` | `DAYS_ID_PUBLISH` | A | before the application | How many days | DIRECT | CONSISTENT |
| `application_train.csv` | `OWN_CAR_AGE` | B | not stated | not stated | DIRECT | CONSISTENT |
| `application_train.csv` | `WEEKDAY_APPR_PROCESS_START` | C | not stated | day of the week | DIRECT | CONSISTENT |
| `application_train.csv` | `HOUR_APPR_PROCESS_START` | C | not stated | at what hour | DIRECT | CONSISTENT |
| `application_train.csv` | `DAYS_LAST_PHONE_CHANGE` | A | before application | How many days | DIRECT | CONSISTENT |
| `bureau.csv` | `DAYS_CREDIT` | A | before current application | How many days | DIRECT | CONSISTENT |
| `bureau.csv` | `CREDIT_DAY_OVERDUE` | B | at the time of application for related loan in our sample | Number of days past due | DIRECT | CONSISTENT |
| `bureau.csv` | `DAYS_CREDIT_ENDDATE` | B | at the time of application in Home Credit | (in days) | DIRECT | CONFLICT |
| `bureau.csv` | `DAYS_ENDDATE_FACT` | A | at the time of application in Home Credit | Days since | DIRECT | CONSISTENT |
| `bureau.csv` | `DAYS_CREDIT_UPDATE` | A | before loan application | How many days | DIRECT | PARTIALLY_CONSISTENT |
| `bureau_balance.csv` | `MONTHS_BALANCE` | A | relative to application date | Month of balance | DIRECT | CONFLICT |
| `previous_application.csv` | `WEEKDAY_APPR_PROCESS_START` | C | not stated | day of the week | DIRECT | CONSISTENT |
| `previous_application.csv` | `HOUR_APPR_PROCESS_START` | C | not stated | at what day hour | DIRECT | CONSISTENT |
| `previous_application.csv` | `DAYS_DECISION` | A | Relative to current application | not stated | DIRECT | NOT_TESTABLE |
| `previous_application.csv` | `CNT_PAYMENT` | B | at application of the previous application | not stated | DIRECT | CONSISTENT |
| `previous_application.csv` | `DAYS_FIRST_DRAWING` | A | Relative to application date of current application | not stated | DIRECT | NOT_TESTABLE |
| `previous_application.csv` | `DAYS_FIRST_DUE` | A | Relative to application date of current application | not stated | DIRECT | NOT_TESTABLE |
| `previous_application.csv` | `DAYS_LAST_DUE_1ST_VERSION` | A | Relative to application date of current application | not stated | DIRECT | NOT_TESTABLE |
| `previous_application.csv` | `DAYS_LAST_DUE` | A | Relative to application date of current application | not stated | DIRECT | NOT_TESTABLE |
| `previous_application.csv` | `DAYS_TERMINATION` | A | Relative to application date of current application | not stated | DIRECT | NOT_TESTABLE |
| `installments_payments.csv` | `DAYS_INSTALMENT` | A | relative to application date of current loan | not stated | DIRECT | NOT_TESTABLE |
| `installments_payments.csv` | `DAYS_ENTRY_PAYMENT` | A | relative to application date of current loan | not stated | DIRECT | NOT_TESTABLE |
| `POS_CASH_balance.csv` | `MONTHS_BALANCE` | A | relative to application date | Month of balance | DIRECT | CONSISTENT |
| `POS_CASH_balance.csv` | `CNT_INSTALMENT` | B | not stated | not stated | DIRECT | CONSISTENT |
| `POS_CASH_balance.csv` | `SK_DPD` | B | not stated | days past due | DIRECT | CONSISTENT |
| `POS_CASH_balance.csv` | `SK_DPD_DEF` | B | not stated | not stated | DIRECT | CONSISTENT |
| `credit_card_balance.csv` | `MONTHS_BALANCE` | A | relative to application date | Month of balance | DIRECT | CONSISTENT |
| `credit_card_balance.csv` | `SK_DPD` | B | not stated | Days past due | DIRECT | CONSISTENT |
| `credit_card_balance.csv` | `SK_DPD_DEF` | B | not stated | Days past due | DIRECT | CONSISTENT |

### 3.2. TEMPORAL-RELATED

| Table | Column | Quoted basis | Why not A, B or C |
|---|---|---|---|
| `application_train.csv` | `AMT_REQ_CREDIT_BUREAU_HOUR` | "one hour before application" | The value counts Credit Bureau enquiries inside a window that the description defines relative to the application. The window is temporal; the value is a count, not a position in time, a span of time or a calendar component. |
| `application_train.csv` | `AMT_REQ_CREDIT_BUREAU_DAY` | "one day before application" | The value counts Credit Bureau enquiries inside a window that the description defines relative to the application. The window is temporal; the value is a count, not a position in time, a span of time or a calendar component. |
| `application_train.csv` | `AMT_REQ_CREDIT_BUREAU_WEEK` | "one week before application" | The value counts Credit Bureau enquiries inside a window that the description defines relative to the application. The window is temporal; the value is a count, not a position in time, a span of time or a calendar component. |
| `application_train.csv` | `AMT_REQ_CREDIT_BUREAU_MON` | "one month before application" | The value counts Credit Bureau enquiries inside a window that the description defines relative to the application. The window is temporal; the value is a count, not a position in time, a span of time or a calendar component. |
| `application_train.csv` | `AMT_REQ_CREDIT_BUREAU_QRT` | "3 month before application" | The value counts Credit Bureau enquiries inside a window that the description defines relative to the application. The window is temporal; the value is a count, not a position in time, a span of time or a calendar component. |
| `application_train.csv` | `AMT_REQ_CREDIT_BUREAU_YEAR` | "one day year (excluding last 3 months before application)" | The value counts Credit Bureau enquiries inside a window that the description defines relative to the application. The window is temporal; the value is a count, not a position in time, a span of time or a calendar component. |
| `bureau_balance.csv` | `STATUS` | "Status of Credit Bureau loan during the month" | The value is a monthly status code, some of whose codes are days-past-due buckets. It relates to time through the month and the buckets, but it is a category, not a time value. |
| `previous_application.csv` | `FLAG_LAST_APPL_PER_CONTRACT` | "Flag if it was last application for the previous contract" | The value flags the last item of a sequence of applications. It relates to ordering, not to a position in time, a span of time or a calendar component. |
| `previous_application.csv` | `NFLAG_LAST_APPL_IN_DAY` | "Flag if the application was the last application per day of the client" | The value flags the last item of a sequence of applications. It relates to ordering, not to a position in time, a span of time or a calendar component. |
| `installments_payments.csv` | `NUM_INSTALMENT_VERSION` | "Version of installment calendar" | The value indexes a version of the instalment calendar. It does not directly represent a position in time, a span of time or a calendar component. |
| `installments_payments.csv` | `NUM_INSTALMENT_NUMBER` | "On which installment we observe payment" | The value is the ordinal position of an instalment in its sequence, not a position in time. |
| `POS_CASH_balance.csv` | `CNT_INSTALMENT_FUTURE` | "Installments left to pay on the previous credit" | The value counts instalments. The description states no time unit, so the value does not directly represent a span of time. |
| `credit_card_balance.csv` | `CNT_INSTALMENT_MATURE_CUM` | "Number of paid installments on the previous credit" | The value counts instalments. The description states no time unit, so the value does not directly represent a span of time. |

### 3.3. The four variables examined individually

| Column | Label | Official description | Basis for the label |
|---|---|---|---|
| `installments_payments.csv` · `NUM_INSTALMENT_NUMBER` | TEMPORAL-RELATED | On which installment we observe payment | The value is the ordinal position of an instalment in its sequence, not a position in time. |
| `installments_payments.csv` · `NUM_INSTALMENT_VERSION` | TEMPORAL-RELATED | Version of installment calendar (0 is for credit card) of previous credit. Change of installment version from month to month signifies that some parameter of payment calendar has changed | The value indexes a version of the instalment calendar. It does not directly represent a position in time, a span of time or a calendar component. |
| `POS_CASH_balance.csv` · `CNT_INSTALMENT_FUTURE` | TEMPORAL-RELATED | Installments left to pay on the previous credit | The value counts instalments. The description states no time unit, so the value does not directly represent a span of time. |
| `credit_card_balance.csv` · `CNT_INSTALMENT_MATURE_CUM` | TEMPORAL-RELATED | Number of paid installments on the previous credit | The value counts instalments. The description states no time unit, so the value does not directly represent a span of time. |

### 3.4. NOT TEMPORAL

| Group | Basis | Columns | Members |
|---|---|---:|---|
| identifier | The value is an identifier. It carries no time information. | 12 | `application_train.SK_ID_CURR`, `bureau.SK_ID_CURR`, `bureau.SK_ID_BUREAU`, `bureau_balance.SK_ID_BUREAU`, `previous_application.SK_ID_PREV`, `previous_application.SK_ID_CURR`, `installments_payments.SK_ID_PREV`, `installments_payments.SK_ID_CURR`, `POS_CASH_balance.SK_ID_PREV`, `POS_CASH_balance.SK_ID_CURR`, `credit_card_balance.SK_ID_PREV`, `credit_card_balance.SK_ID_CURR` |
| outcome_or_default_count | The value is a class label or a count of observed defaults. Time words in the description define the default event (days past due); the value itself is not a position in time, a span of time or a calendar component. | 5 | `application_train.TARGET`, `application_train.OBS_30_CNT_SOCIAL_CIRCLE`, `application_train.DEF_30_CNT_SOCIAL_CIRCLE`, `application_train.OBS_60_CNT_SOCIAL_CIRCLE`, `application_train.DEF_60_CNT_SOCIAL_CIRCLE` |
| categorical | The value is a category describing the client, the loan or the process. | 29 | `application_train.NAME_CONTRACT_TYPE`, `application_train.CODE_GENDER`, `application_train.NAME_TYPE_SUITE`, `application_train.NAME_INCOME_TYPE`, `application_train.NAME_EDUCATION_TYPE`, `application_train.NAME_FAMILY_STATUS`, `application_train.NAME_HOUSING_TYPE`, `application_train.OCCUPATION_TYPE`, `application_train.ORGANIZATION_TYPE`, `bureau.CREDIT_ACTIVE`, `bureau.CREDIT_CURRENCY`, `bureau.CREDIT_TYPE`, `previous_application.NAME_CONTRACT_TYPE`, `previous_application.NAME_CASH_LOAN_PURPOSE`, `previous_application.NAME_CONTRACT_STATUS`, `previous_application.NAME_PAYMENT_TYPE`, `previous_application.CODE_REJECT_REASON`, `previous_application.NAME_TYPE_SUITE`, `previous_application.NAME_CLIENT_TYPE`, `previous_application.NAME_GOODS_CATEGORY`, `previous_application.NAME_PORTFOLIO`, `previous_application.NAME_PRODUCT_TYPE`, `previous_application.CHANNEL_TYPE`, `previous_application.SELLERPLACE_AREA`, `previous_application.NAME_SELLER_INDUSTRY`, `previous_application.NAME_YIELD_GROUP`, `previous_application.PRODUCT_COMBINATION`, `POS_CASH_balance.NAME_CONTRACT_STATUS`, `credit_card_balance.NAME_CONTRACT_STATUS` |
| flag | The value is a binary indicator. | 35 | `application_train.FLAG_OWN_CAR`, `application_train.FLAG_OWN_REALTY`, `application_train.FLAG_MOBIL`, `application_train.FLAG_EMP_PHONE`, `application_train.FLAG_WORK_PHONE`, `application_train.FLAG_CONT_MOBILE`, `application_train.FLAG_PHONE`, `application_train.FLAG_EMAIL`, `application_train.REG_REGION_NOT_LIVE_REGION`, `application_train.REG_REGION_NOT_WORK_REGION`, `application_train.LIVE_REGION_NOT_WORK_REGION`, `application_train.REG_CITY_NOT_LIVE_CITY`, `application_train.REG_CITY_NOT_WORK_CITY`, `application_train.LIVE_CITY_NOT_WORK_CITY`, `application_train.FLAG_DOCUMENT_2`, `application_train.FLAG_DOCUMENT_3`, `application_train.FLAG_DOCUMENT_4`, `application_train.FLAG_DOCUMENT_5`, `application_train.FLAG_DOCUMENT_6`, `application_train.FLAG_DOCUMENT_7`, `application_train.FLAG_DOCUMENT_8`, `application_train.FLAG_DOCUMENT_9`, `application_train.FLAG_DOCUMENT_10`, `application_train.FLAG_DOCUMENT_11`, `application_train.FLAG_DOCUMENT_12`, `application_train.FLAG_DOCUMENT_13`, `application_train.FLAG_DOCUMENT_14`, `application_train.FLAG_DOCUMENT_15`, `application_train.FLAG_DOCUMENT_16`, `application_train.FLAG_DOCUMENT_17`, `application_train.FLAG_DOCUMENT_18`, `application_train.FLAG_DOCUMENT_19`, `application_train.FLAG_DOCUMENT_20`, `application_train.FLAG_DOCUMENT_21`, `previous_application.NFLAG_INSURED_ON_APPROVAL` |
| amount | The value is a monetary amount. Where the description says 'during the month', the month is the period of the amount, not the value. | 29 | `application_train.AMT_INCOME_TOTAL`, `application_train.AMT_CREDIT`, `application_train.AMT_ANNUITY`, `application_train.AMT_GOODS_PRICE`, `bureau.AMT_CREDIT_MAX_OVERDUE`, `bureau.AMT_CREDIT_SUM`, `bureau.AMT_CREDIT_SUM_DEBT`, `bureau.AMT_CREDIT_SUM_LIMIT`, `bureau.AMT_CREDIT_SUM_OVERDUE`, `bureau.AMT_ANNUITY`, `previous_application.AMT_ANNUITY`, `previous_application.AMT_APPLICATION`, `previous_application.AMT_CREDIT`, `previous_application.AMT_DOWN_PAYMENT`, `previous_application.AMT_GOODS_PRICE`, `installments_payments.AMT_INSTALMENT`, `installments_payments.AMT_PAYMENT`, `credit_card_balance.AMT_BALANCE`, `credit_card_balance.AMT_CREDIT_LIMIT_ACTUAL`, `credit_card_balance.AMT_DRAWINGS_ATM_CURRENT`, `credit_card_balance.AMT_DRAWINGS_CURRENT`, `credit_card_balance.AMT_DRAWINGS_OTHER_CURRENT`, `credit_card_balance.AMT_DRAWINGS_POS_CURRENT`, `credit_card_balance.AMT_INST_MIN_REGULARITY`, `credit_card_balance.AMT_PAYMENT_CURRENT`, `credit_card_balance.AMT_PAYMENT_TOTAL_CURRENT`, `credit_card_balance.AMT_RECEIVABLE_PRINCIPAL`, `credit_card_balance.AMT_RECIVABLE`, `credit_card_balance.AMT_TOTAL_RECEIVABLE` |
| count_or_quantity | The value is a count of people, events or items. Where the description says 'during this month', the month is the period of the count, not the value. | 7 | `application_train.CNT_CHILDREN`, `application_train.CNT_FAM_MEMBERS`, `bureau.CNT_CREDIT_PROLONG`, `credit_card_balance.CNT_DRAWINGS_ATM_CURRENT`, `credit_card_balance.CNT_DRAWINGS_CURRENT`, `credit_card_balance.CNT_DRAWINGS_OTHER_CURRENT`, `credit_card_balance.CNT_DRAWINGS_POS_CURRENT` |
| score_rate_rating | The value is a normalized score, rate or rating. | 9 | `application_train.REGION_POPULATION_RELATIVE`, `application_train.REGION_RATING_CLIENT`, `application_train.REGION_RATING_CLIENT_W_CITY`, `application_train.EXT_SOURCE_1`, `application_train.EXT_SOURCE_2`, `application_train.EXT_SOURCE_3`, `previous_application.RATE_DOWN_PAYMENT`, `previous_application.RATE_INTEREST_PRIMARY`, `previous_application.RATE_INTEREST_PRIVILEGED` |
| normalized_building | These 47 columns share one description: normalized information about the building where the client lives. It lists 'age of building' among its items but does not map that item to individual columns, and the source marks the values as normalized. Linking a specific column to building age would require the column name or a name part such as `_AVG`, `_MODE`, `_MEDI` or `YEARS_BUILD`, which the operational definition does not accept as semantic evidence. The label means only that STEP 1.6 lacks sufficient permitted evidence to classify these columns as primary temporal variables; it makes no claim that they have no business relationship to time. | 47 | `application_train.APARTMENTS_AVG`, `application_train.BASEMENTAREA_AVG`, `application_train.YEARS_BEGINEXPLUATATION_AVG`, `application_train.YEARS_BUILD_AVG`, `application_train.COMMONAREA_AVG`, `application_train.ELEVATORS_AVG`, `application_train.ENTRANCES_AVG`, `application_train.FLOORSMAX_AVG`, `application_train.FLOORSMIN_AVG`, `application_train.LANDAREA_AVG`, `application_train.LIVINGAPARTMENTS_AVG`, `application_train.LIVINGAREA_AVG`, `application_train.NONLIVINGAPARTMENTS_AVG`, `application_train.NONLIVINGAREA_AVG`, `application_train.APARTMENTS_MODE`, `application_train.BASEMENTAREA_MODE`, `application_train.YEARS_BEGINEXPLUATATION_MODE`, `application_train.YEARS_BUILD_MODE`, `application_train.COMMONAREA_MODE`, `application_train.ELEVATORS_MODE`, `application_train.ENTRANCES_MODE`, `application_train.FLOORSMAX_MODE`, `application_train.FLOORSMIN_MODE`, `application_train.LANDAREA_MODE`, `application_train.LIVINGAPARTMENTS_MODE`, `application_train.LIVINGAREA_MODE`, `application_train.NONLIVINGAPARTMENTS_MODE`, `application_train.NONLIVINGAREA_MODE`, `application_train.APARTMENTS_MEDI`, `application_train.BASEMENTAREA_MEDI`, `application_train.YEARS_BEGINEXPLUATATION_MEDI`, `application_train.YEARS_BUILD_MEDI`, `application_train.COMMONAREA_MEDI`, `application_train.ELEVATORS_MEDI`, `application_train.ENTRANCES_MEDI`, `application_train.FLOORSMAX_MEDI`, `application_train.FLOORSMIN_MEDI`, `application_train.LANDAREA_MEDI`, `application_train.LIVINGAPARTMENTS_MEDI`, `application_train.LIVINGAREA_MEDI`, `application_train.NONLIVINGAPARTMENTS_MEDI`, `application_train.NONLIVINGAREA_MEDI`, `application_train.FONDKAPREMONT_MODE`, `application_train.HOUSETYPE_MODE`, `application_train.TOTALAREA_MODE`, `application_train.WALLSMATERIAL_MODE`, `application_train.EMERGENCYSTATE_MODE` |
| dictionary_only | Described in the dictionary but absent from the raw file (known phantom column since STEP 1.1). There are no observed values, and the description is a flag. | 1 | `previous_application.NFLAG_MICRO_CASH` |

## 4. Keyword scan — auxiliary diagnostic

**The keyword scan is an auxiliary diagnostic, not a classification rule.** Its two difference lists are signals to re-read, not orders to change a label.

Rule: case-insensitive substring match of the 20 contract tokens in the official description, run after round V2. Tokens: time, date, day, month, year, hour, before, prior, relative, since, until, period, duration, age, ago, week, minute, when, calendar, timestamp.

Primary result: **112 / 219** descriptions match at least one token. The scan has no effect on any label.

Historical comparison, for provenance only: the read-only survey of 2026-09-28 used 23 tokens — the 20 above plus `days`, `months`, `previous` — with case-insensitive whole-word match (word boundary) in the official description. Recomputed on the same descriptions, it gives **146 / 219**; the figure reported at the time was 146 / 219. The two figures come from two differently defined auxiliary scans; neither is treated as universally correct, and only the primary scan feeds the difference lists below.

#### Caught by the scan, classified outside A/B/C — 81 columns

| Table | Column | Label |
|---|---|---|
| `application_train.csv` | `TARGET` | NOT TEMPORAL |
| `application_train.csv` | `NAME_TYPE_SUITE` | NOT TEMPORAL |
| `application_train.csv` | `APARTMENTS_AVG` | NOT TEMPORAL |
| `application_train.csv` | `BASEMENTAREA_AVG` | NOT TEMPORAL |
| `application_train.csv` | `YEARS_BEGINEXPLUATATION_AVG` | NOT TEMPORAL |
| `application_train.csv` | `YEARS_BUILD_AVG` | NOT TEMPORAL |
| `application_train.csv` | `COMMONAREA_AVG` | NOT TEMPORAL |
| `application_train.csv` | `ELEVATORS_AVG` | NOT TEMPORAL |
| `application_train.csv` | `ENTRANCES_AVG` | NOT TEMPORAL |
| `application_train.csv` | `FLOORSMAX_AVG` | NOT TEMPORAL |
| `application_train.csv` | `FLOORSMIN_AVG` | NOT TEMPORAL |
| `application_train.csv` | `LANDAREA_AVG` | NOT TEMPORAL |
| `application_train.csv` | `LIVINGAPARTMENTS_AVG` | NOT TEMPORAL |
| `application_train.csv` | `LIVINGAREA_AVG` | NOT TEMPORAL |
| `application_train.csv` | `NONLIVINGAPARTMENTS_AVG` | NOT TEMPORAL |
| `application_train.csv` | `NONLIVINGAREA_AVG` | NOT TEMPORAL |
| `application_train.csv` | `APARTMENTS_MODE` | NOT TEMPORAL |
| `application_train.csv` | `BASEMENTAREA_MODE` | NOT TEMPORAL |
| `application_train.csv` | `YEARS_BEGINEXPLUATATION_MODE` | NOT TEMPORAL |
| `application_train.csv` | `YEARS_BUILD_MODE` | NOT TEMPORAL |
| `application_train.csv` | `COMMONAREA_MODE` | NOT TEMPORAL |
| `application_train.csv` | `ELEVATORS_MODE` | NOT TEMPORAL |
| `application_train.csv` | `ENTRANCES_MODE` | NOT TEMPORAL |
| `application_train.csv` | `FLOORSMAX_MODE` | NOT TEMPORAL |
| `application_train.csv` | `FLOORSMIN_MODE` | NOT TEMPORAL |
| `application_train.csv` | `LANDAREA_MODE` | NOT TEMPORAL |
| `application_train.csv` | `LIVINGAPARTMENTS_MODE` | NOT TEMPORAL |
| `application_train.csv` | `LIVINGAREA_MODE` | NOT TEMPORAL |
| `application_train.csv` | `NONLIVINGAPARTMENTS_MODE` | NOT TEMPORAL |
| `application_train.csv` | `NONLIVINGAREA_MODE` | NOT TEMPORAL |
| `application_train.csv` | `APARTMENTS_MEDI` | NOT TEMPORAL |
| `application_train.csv` | `BASEMENTAREA_MEDI` | NOT TEMPORAL |
| `application_train.csv` | `YEARS_BEGINEXPLUATATION_MEDI` | NOT TEMPORAL |
| `application_train.csv` | `YEARS_BUILD_MEDI` | NOT TEMPORAL |
| `application_train.csv` | `COMMONAREA_MEDI` | NOT TEMPORAL |
| `application_train.csv` | `ELEVATORS_MEDI` | NOT TEMPORAL |
| `application_train.csv` | `ENTRANCES_MEDI` | NOT TEMPORAL |
| `application_train.csv` | `FLOORSMAX_MEDI` | NOT TEMPORAL |
| `application_train.csv` | `FLOORSMIN_MEDI` | NOT TEMPORAL |
| `application_train.csv` | `LANDAREA_MEDI` | NOT TEMPORAL |
| `application_train.csv` | `LIVINGAPARTMENTS_MEDI` | NOT TEMPORAL |
| `application_train.csv` | `LIVINGAREA_MEDI` | NOT TEMPORAL |
| `application_train.csv` | `NONLIVINGAPARTMENTS_MEDI` | NOT TEMPORAL |
| `application_train.csv` | `NONLIVINGAREA_MEDI` | NOT TEMPORAL |
| `application_train.csv` | `FONDKAPREMONT_MODE` | NOT TEMPORAL |
| `application_train.csv` | `HOUSETYPE_MODE` | NOT TEMPORAL |
| `application_train.csv` | `TOTALAREA_MODE` | NOT TEMPORAL |
| `application_train.csv` | `WALLSMATERIAL_MODE` | NOT TEMPORAL |
| `application_train.csv` | `EMERGENCYSTATE_MODE` | NOT TEMPORAL |
| `application_train.csv` | `OBS_30_CNT_SOCIAL_CIRCLE` | NOT TEMPORAL |
| `application_train.csv` | `DEF_30_CNT_SOCIAL_CIRCLE` | NOT TEMPORAL |
| `application_train.csv` | `OBS_60_CNT_SOCIAL_CIRCLE` | NOT TEMPORAL |
| `application_train.csv` | `DEF_60_CNT_SOCIAL_CIRCLE` | NOT TEMPORAL |
| `application_train.csv` | `AMT_REQ_CREDIT_BUREAU_HOUR` | TEMPORAL-RELATED |
| `application_train.csv` | `AMT_REQ_CREDIT_BUREAU_DAY` | TEMPORAL-RELATED |
| `application_train.csv` | `AMT_REQ_CREDIT_BUREAU_WEEK` | TEMPORAL-RELATED |
| `application_train.csv` | `AMT_REQ_CREDIT_BUREAU_MON` | TEMPORAL-RELATED |
| `application_train.csv` | `AMT_REQ_CREDIT_BUREAU_QRT` | TEMPORAL-RELATED |
| `application_train.csv` | `AMT_REQ_CREDIT_BUREAU_YEAR` | TEMPORAL-RELATED |
| `bureau.csv` | `AMT_CREDIT_MAX_OVERDUE` | NOT TEMPORAL |
| `bureau.csv` | `CNT_CREDIT_PROLONG` | NOT TEMPORAL |
| `bureau_balance.csv` | `STATUS` | TEMPORAL-RELATED |
| `previous_application.csv` | `FLAG_LAST_APPL_PER_CONTRACT` | TEMPORAL-RELATED |
| `previous_application.csv` | `NFLAG_LAST_APPL_IN_DAY` | TEMPORAL-RELATED |
| `previous_application.csv` | `NAME_TYPE_SUITE` | NOT TEMPORAL |
| `previous_application.csv` | `NAME_CLIENT_TYPE` | NOT TEMPORAL |
| `installments_payments.csv` | `NUM_INSTALMENT_VERSION` | TEMPORAL-RELATED |
| `POS_CASH_balance.csv` | `NAME_CONTRACT_STATUS` | NOT TEMPORAL |
| `credit_card_balance.csv` | `AMT_BALANCE` | NOT TEMPORAL |
| `credit_card_balance.csv` | `AMT_CREDIT_LIMIT_ACTUAL` | NOT TEMPORAL |
| `credit_card_balance.csv` | `AMT_DRAWINGS_ATM_CURRENT` | NOT TEMPORAL |
| `credit_card_balance.csv` | `AMT_DRAWINGS_CURRENT` | NOT TEMPORAL |
| `credit_card_balance.csv` | `AMT_DRAWINGS_OTHER_CURRENT` | NOT TEMPORAL |
| `credit_card_balance.csv` | `AMT_DRAWINGS_POS_CURRENT` | NOT TEMPORAL |
| `credit_card_balance.csv` | `AMT_INST_MIN_REGULARITY` | NOT TEMPORAL |
| `credit_card_balance.csv` | `AMT_PAYMENT_CURRENT` | NOT TEMPORAL |
| `credit_card_balance.csv` | `AMT_PAYMENT_TOTAL_CURRENT` | NOT TEMPORAL |
| `credit_card_balance.csv` | `CNT_DRAWINGS_ATM_CURRENT` | NOT TEMPORAL |
| `credit_card_balance.csv` | `CNT_DRAWINGS_CURRENT` | NOT TEMPORAL |
| `credit_card_balance.csv` | `CNT_DRAWINGS_OTHER_CURRENT` | NOT TEMPORAL |
| `credit_card_balance.csv` | `CNT_DRAWINGS_POS_CURRENT` | NOT TEMPORAL |

#### Classified A/B/C, not caught by the scan — 1 column

| Table | Column | Label |
|---|---|---|
| `previous_application.csv` | `CNT_PAYMENT` | B |

## 5. The two axes for the A, B and C columns

**Evidence level.** Assessed from the quality of the published statement and its source only; the data were not consulted. Levels of the 32 columns: DIRECT 32. No level was lowered because of a discrepancy.

### 5.1. Observed facts

| Table | Column | Non-missing (REUSED) | Missing (REUSED) | Distinct (REUSED) | Min (REUSED) | Max (REUSED) | Negative (REUSED) | Zero (REUSED) | Positive (NEW) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `application_train.csv` | `DAYS_BIRTH` | 307,511 | 0 | 17,460 | -25,229 | -7,489 | 307,511 | 0 | 0 |
| `application_train.csv` | `DAYS_EMPLOYED` | 307,511 | 0 | 12,574 | -17,912 | 365,243 | 252,135 | 2 | 55,374 |
| `application_train.csv` | `DAYS_REGISTRATION` | 307,511 | 0 | 15,688 | -24,672 | 0 | 307,431 | 80 | 0 |
| `application_train.csv` | `DAYS_ID_PUBLISH` | 307,511 | 0 | 6,168 | -7,197 | 0 | 307,495 | 16 | 0 |
| `application_train.csv` | `OWN_CAR_AGE` | 104,582 | 202,929 | 62 | 0 | 91 | 0 | 2,134 | 102,448 |
| `application_train.csv` | `WEEKDAY_APPR_PROCESS_START` | 307,511 | 0 | 7 | — | — | — | — | — |
| `application_train.csv` | `HOUR_APPR_PROCESS_START` | 307,511 | 0 | 24 | 0 | 23 | 0 | 40 | 307,471 |
| `application_train.csv` | `DAYS_LAST_PHONE_CHANGE` | 307,510 | 1 | 3,773 | -4,292 | 0 | 269,838 | 37,672 | 0 |
| `bureau.csv` | `DAYS_CREDIT` | 1,716,428 | 0 | 2,923 | -2,922 | 0 | 1,716,403 | 25 | 0 |
| `bureau.csv` | `CREDIT_DAY_OVERDUE` | 1,716,428 | 0 | 942 | 0 | 2,792 | 0 | 1,712,211 | 4,217 |
| `bureau.csv` | `DAYS_CREDIT_ENDDATE` | 1,610,875 | 105,553 | 14,096 | -42,060 | 31,199 | 1,007,389 | 883 | 602,603 |
| `bureau.csv` | `DAYS_ENDDATE_FACT` | 1,082,775 | 633,653 | 2,917 | -42,023 | 0 | 1,082,711 | 64 | 0 |
| `bureau.csv` | `DAYS_CREDIT_UPDATE` | 1,716,428 | 0 | 2,982 | -41,947 | 372 | 1,715,806 | 605 | 17 |
| `bureau_balance.csv` | `MONTHS_BALANCE` | 27,299,925 | 0 | 97 | -96 | 0 | 26,688,960 | 610,965 | 0 |
| `previous_application.csv` | `WEEKDAY_APPR_PROCESS_START` | 1,670,214 | 0 | 7 | — | — | — | — | — |
| `previous_application.csv` | `HOUR_APPR_PROCESS_START` | 1,670,214 | 0 | 24 | 0 | 23 | 0 | 109 | 1,670,105 |
| `previous_application.csv` | `DAYS_DECISION` | 1,670,214 | 0 | 2,922 | -2,922 | -1 | 1,670,214 | 0 | 0 |
| `previous_application.csv` | `CNT_PAYMENT` | 1,297,984 | 372,230 | 49 | 0 | 84 | 0 | 144,985 | 1,152,999 |
| `previous_application.csv` | `DAYS_FIRST_DRAWING` | 997,149 | 673,065 | 2,838 | -2,922 | 365,243 | 62,705 | 0 | 934,444 |
| `previous_application.csv` | `DAYS_FIRST_DUE` | 997,149 | 673,065 | 2,892 | -2,892 | 365,243 | 956,504 | 0 | 40,645 |
| `previous_application.csv` | `DAYS_LAST_DUE_1ST_VERSION` | 997,149 | 673,065 | 4,605 | -2,801 | 365,243 | 678,188 | 705 | 318,256 |
| `previous_application.csv` | `DAYS_LAST_DUE` | 997,149 | 673,065 | 2,873 | -2,889 | 365,243 | 785,928 | 0 | 211,221 |
| `previous_application.csv` | `DAYS_TERMINATION` | 997,149 | 673,065 | 2,830 | -2,874 | 365,243 | 771,236 | 0 | 225,913 |
| `installments_payments.csv` | `DAYS_INSTALMENT` | 13,605,401 | 0 | 2,922 | -2,922 | -1 | 13,605,401 | 0 | 0 |
| `installments_payments.csv` | `DAYS_ENTRY_PAYMENT` | 13,602,496 | 2,905 | 3,039 | -4,921 | -1 | 13,602,496 | 0 | 0 |
| `POS_CASH_balance.csv` | `MONTHS_BALANCE` | 10,001,358 | 0 | 96 | -96 | -1 | 10,001,358 | 0 | 0 |
| `POS_CASH_balance.csv` | `CNT_INSTALMENT` | 9,975,287 | 26,071 | 73 | 1 | 92 | 0 | 0 | 9,975,287 |
| `POS_CASH_balance.csv` | `SK_DPD` | 10,001,358 | 0 | 3,400 | 0 | 4,231 | 0 | 9,706,131 | 295,227 |
| `POS_CASH_balance.csv` | `SK_DPD_DEF` | 10,001,358 | 0 | 2,307 | 0 | 3,595 | 0 | 9,887,389 | 113,969 |
| `credit_card_balance.csv` | `MONTHS_BALANCE` | 3,840,312 | 0 | 96 | -96 | -1 | 3,840,312 | 0 | 0 |
| `credit_card_balance.csv` | `SK_DPD` | 3,840,312 | 0 | 917 | 0 | 3,260 | 0 | 3,686,957 | 153,355 |
| `credit_card_balance.csv` | `SK_DPD_DEF` | 3,840,312 | 0 | 378 | 0 | 3,260 | 0 | 3,750,972 | 89,340 |

For the two `WEEKDAY_APPR_PROCESS_START` columns the REUSED category counts are: `application_train.csv` — TUESDAY 53,901, WEDNESDAY 51,934, MONDAY 50,714, THURSDAY 50,591, FRIDAY 50,338, SATURDAY 33,852, SUNDAY 16,181; `previous_application.csv` — TUESDAY 255,118, WEDNESDAY 255,010, MONDAY 253,557, FRIDAY 252,048, THURSDAY 249,099, SATURDAY 240,631, SUNDAY 164,751.

### 5.2. Consistency tests

| Table | Column | Tested statement (quoted) | Expected | Scope | Rows not matching | Match rate | Status |
|---|---|---|---|---|---:|---:|---|
| `application_train.csv` | `DAYS_BIRTH` | "Client's age in days" | no negative value | row | 307,511 | 0.00% | CONFLICT |
| `application_train.csv` | `DAYS_EMPLOYED` | "How many days before the application" | all values on one side of zero (sign convention not published) | row | 55,374 | 81.99% | PARTIALLY_CONSISTENT |
| `application_train.csv` | `DAYS_REGISTRATION` | "How many days before the application" | all values on one side of zero (sign convention not published) | row | 0 | 100.00% | CONSISTENT |
| `application_train.csv` | `DAYS_ID_PUBLISH` | "How many days before the application" | all values on one side of zero (sign convention not published) | row | 0 | 100.00% | CONSISTENT |
| `application_train.csv` | `OWN_CAR_AGE` | "Age of client's car" | no negative value | row | 0 | 100.00% | CONSISTENT |
| `application_train.csv` | `WEEKDAY_APPR_PROCESS_START` | "On which day of the week" | every value is one of the seven day-of-week names | row | 0 | 100.00% | CONSISTENT |
| `application_train.csv` | `HOUR_APPR_PROCESS_START` | "at what hour" | integer values from 0 to 23 | column | 0 | — | CONSISTENT |
| `application_train.csv` | `DAYS_LAST_PHONE_CHANGE` | "How many days before application" | all values on one side of zero (sign convention not published) | row | 0 | 100.00% | CONSISTENT |
| `bureau.csv` | `DAYS_CREDIT` | "How many days before current application" | all values on one side of zero (sign convention not published) | row | 0 | 100.00% | CONSISTENT |
| `bureau.csv` | `CREDIT_DAY_OVERDUE` | "Number of days past due" | no negative value | row | 0 | 100.00% | CONSISTENT |
| `bureau.csv` | `DAYS_CREDIT_ENDDATE` | "Remaining duration of CB credit (in days)" | no negative value | row | 1,007,389 | 37.46% | CONFLICT |
| `bureau.csv` | `DAYS_ENDDATE_FACT` | "Days since CB credit ended" | all values on one side of zero (sign convention not published) | row | 0 | 100.00% | CONSISTENT |
| `bureau.csv` | `DAYS_CREDIT_UPDATE` | "How many days before loan application" | all values on one side of zero (sign convention not published) | row | 17 | 100.00% | PARTIALLY_CONSISTENT |
| `bureau_balance.csv` | `MONTHS_BALANCE` | "-1 means the freshest balance date" | the freshest observed value is -1 (column maximum = -1) | column | 610,965 | — | CONFLICT |
| `previous_application.csv` | `WEEKDAY_APPR_PROCESS_START` | "On which day of the week" | every value is one of the seven day-of-week names | row | 0 | 100.00% | CONSISTENT |
| `previous_application.csv` | `HOUR_APPR_PROCESS_START` | "at what day hour" | integer values from 0 to 23 | column | 0 | — | CONSISTENT |
| `previous_application.csv` | `CNT_PAYMENT` | "Term of previous credit" | no negative value | row | 0 | 100.00% | CONSISTENT |
| `POS_CASH_balance.csv` | `MONTHS_BALANCE` | "0 means the information at application" | no value above 0 (0 is the information at application) | column | 0 | — | CONSISTENT |
| `POS_CASH_balance.csv` | `CNT_INSTALMENT` | "Term of previous credit" | no negative value | row | 0 | 100.00% | CONSISTENT |
| `POS_CASH_balance.csv` | `SK_DPD` | "DPD (days past due)" | no negative value | row | 0 | 100.00% | CONSISTENT |
| `POS_CASH_balance.csv` | `SK_DPD_DEF` | "DPD during the month with tolerance" | no negative value | row | 0 | 100.00% | CONSISTENT |
| `credit_card_balance.csv` | `MONTHS_BALANCE` | "-1 means the freshest balance date" | the freshest observed value is -1 (column maximum = -1) | column | 0 | — | CONSISTENT |
| `credit_card_balance.csv` | `SK_DPD` | "DPD (Days past due)" | no negative value | row | 0 | 100.00% | CONSISTENT |
| `credit_card_balance.csv` | `SK_DPD_DEF` | "DPD (Days past due) during the month with tolerance" | no negative value | row | 0 | 100.00% | CONSISTENT |

NOT_TESTABLE — 8 columns: `previous_application.DAYS_DECISION`, `previous_application.DAYS_FIRST_DRAWING`, `previous_application.DAYS_FIRST_DUE`, `previous_application.DAYS_LAST_DUE_1ST_VERSION`, `previous_application.DAYS_LAST_DUE`, `previous_application.DAYS_TERMINATION`, `installments_payments.DAYS_INSTALMENT`, `installments_payments.DAYS_ENTRY_PAYMENT`. The description names the reference point but states no unit, no direction and no range, so the raw values cannot be tested against it.

### 5.3. Evidence level × consistency status

**This cross-tab is a DIAGNOSTIC, NOT mathematical evidence of independence.** Independence of the two axes rests on the structural and implementation checks.

| Evidence level | CONSISTENT | PARTIALLY_CONSISTENT | CONFLICT | NOT_TESTABLE |
|---|---:|---:|---:|---:|
| DIRECT | 19 | 2 | 3 | 8 |
| SUPPORTED | 0 | 0 | 0 | 0 |
| INFERRED | 0 | 0 | 0 | 0 |
| UNRESOLVED | 0 | 0 | 0 | 0 |

Diagnostic applicability: NOT_APPLICABLE. Only 1 evidence level and 4 consistency statuses occur; with a single row or column the table cannot show how the two axes vary together.

## 6. `MONTHS_BALANCE` — case study

Nine checks for each of the three tables, kept separate; no table was merged with another. Presented as tables; no figure.

| Check | `bureau_balance.csv` | `POS_CASH_balance.csv` | `credit_card_balance.csv` |
|---|---|---|---|
| 1. Observed value range | min -96 (REUSED); max 0 (REUSED) | min -96 (REUSED); max -1 (REUSED) | min -96 (REUSED); max -1 (REUSED) |
| 2. min and max | min -96 (REUSED); max 0 (REUSED) | min -96 (REUSED); max -1 (REUSED) | min -96 (REUSED); max -1 (REUSED) |
| 3. Distinct values | distinct_values 97 (REUSED) | distinct_values 96 (REUSED) | distinct_values 96 (REUSED) |
| 4. Continuity of the range | contiguous_range True (NEW) | contiguous_range True (REUSED) | contiguous_range True (REUSED) |
| 5. Boundary values and their frequencies | rows_at_min 43,147 (NEW); rows_at_max 610,965 (NEW) | rows_at_min 36,448 (NEW); rows_at_max 94,908 (NEW) | rows_at_min 11,722 (NEW); rows_at_max 62,356 (NEW) |
| 6. Rows at 0 and at -1 | rows_at_0 610,965 (REUSED); rows_at_minus_1 622,601 (NEW) | rows_at_0 0 (REUSED); rows_at_minus_1 94,908 (NEW) | rows_at_0 0 (REUSED); rows_at_minus_1 62,356 (NEW) |
| 7. Coverage by month | month_values_with_rows 97 (NEW) | month_values_with_rows 96 (NEW) | month_values_with_rows 96 (NEW) |
| 8. Sequence structure and gaps per parent key | per `SK_ID_BUREAU`, purpose structural; keys 817,395 (NEW); keys_with_repeated_month 0 (NEW); keys_with_gap 0 (NEW) | per `SK_ID_PREV`, purpose structural; keys 936,325 (REUSED); keys_with_repeated_month 0 (REUSED); keys_with_gap 1,950 (REUSED) | per `SK_ID_PREV`, purpose structural; keys 104,307 (REUSED); keys_with_repeated_month 0 (REUSED); keys_with_gap 14 (REUSED) |
| 9. Comparison with the table's own description | "Month of balance relative to application date (-1 means the freshest balance date)" → CONFLICT | "Month of balance relative to application date (-1 means the information to the freshest monthly snapshot, 0 means the information at application - often it will be the same as -1 as many banks are not updating the information to Credit Bureau regularly )" → CONSISTENT | "Month of balance relative to application date (-1 means the freshest balance date)" → CONSISTENT |

Coverage by month value (check 7, NEW): rows at each month value.

| Month value | `bureau_balance.csv` | `POS_CASH_balance.csv` | `credit_card_balance.csv` |
|---:|---:|---:|---:|
| -96 | 43,147 | 36,448 | 11,722 |
| -95 | 46,542 | 38,514 | 12,521 |
| -94 | 49,965 | 39,900 | 13,397 |
| -93 | 53,535 | 41,025 | 14,197 |
| -92 | 57,300 | 42,283 | 14,911 |
| -91 | 61,144 | 43,652 | 15,656 |
| -90 | 65,188 | 45,295 | 16,385 |
| -89 | 69,383 | 47,763 | 17,088 |
| -88 | 73,452 | 49,950 | 17,806 |
| -87 | 77,586 | 51,805 | 18,465 |
| -86 | 81,797 | 53,229 | 19,104 |
| -85 | 85,621 | 54,138 | 19,764 |
| -84 | 89,897 | 54,095 | 20,480 |
| -83 | 94,283 | 55,414 | 21,152 |
| -82 | 98,683 | 57,508 | 21,828 |
| -81 | 103,034 | 59,784 | 22,488 |
| -80 | 107,279 | 61,918 | 23,194 |
| -79 | 111,507 | 63,530 | 23,821 |
| -78 | 115,212 | 64,522 | 24,443 |
| -77 | 118,408 | 65,151 | 25,024 |
| -76 | 121,187 | 65,373 | 25,582 |
| -75 | 123,622 | 65,562 | 26,113 |
| -74 | 125,961 | 65,696 | 26,596 |
| -73 | 127,976 | 65,528 | 27,035 |
| -72 | 129,884 | 65,437 | 27,404 |
| -71 | 131,846 | 64,845 | 27,673 |
| -70 | 133,954 | 64,324 | 27,848 |
| -69 | 136,260 | 63,341 | 27,944 |
| -68 | 138,855 | 62,783 | 28,033 |
| -67 | 141,590 | 62,248 | 28,106 |
| -66 | 144,657 | 62,205 | 28,181 |
| -65 | 148,075 | 62,316 | 28,231 |
| -64 | 151,649 | 62,423 | 28,299 |
| -63 | 155,238 | 62,546 | 28,341 |
| -62 | 158,972 | 62,785 | 28,372 |
| -61 | 162,861 | 63,101 | 28,418 |
| -60 | 167,164 | 63,687 | 28,475 |
| -59 | 171,778 | 65,282 | 28,523 |
| -58 | 176,765 | 66,570 | 28,557 |
| -57 | 182,174 | 67,817 | 28,612 |
| -56 | 187,702 | 69,566 | 28,662 |
| -55 | 193,574 | 70,904 | 28,706 |
| -54 | 199,649 | 71,768 | 28,756 |
| -53 | 205,730 | 73,591 | 28,821 |
| -52 | 211,937 | 75,104 | 28,880 |
| -51 | 218,241 | 76,388 | 29,012 |
| -50 | 224,284 | 78,269 | 29,185 |
| -49 | 230,385 | 80,076 | 29,454 |
| -48 | 236,650 | 81,530 | 29,771 |
| -47 | 243,500 | 82,814 | 30,143 |
| -46 | 250,247 | 85,036 | 30,622 |
| -45 | 256,973 | 86,361 | 31,130 |
| -44 | 263,783 | 87,718 | 31,713 |
| -43 | 271,325 | 88,105 | 32,366 |
| -42 | 279,098 | 89,237 | 33,039 |
| -41 | 287,182 | 90,232 | 33,715 |
| -40 | 295,141 | 90,836 | 34,442 |
| -39 | 303,181 | 92,211 | 35,149 |
| -38 | 311,186 | 93,921 | 35,933 |
| -37 | 319,026 | 96,190 | 36,711 |
| -36 | 326,799 | 99,834 | 37,515 |
| -35 | 334,731 | 103,432 | 38,263 |
| -34 | 342,708 | 106,609 | 38,947 |
| -33 | 350,275 | 110,085 | 39,659 |
| -32 | 358,194 | 114,353 | 40,392 |
| -31 | 366,109 | 117,961 | 41,241 |
| -30 | 374,563 | 122,386 | 42,161 |
| -29 | 382,985 | 127,147 | 43,178 |
| -28 | 391,202 | 131,861 | 44,315 |
| -27 | 399,392 | 136,913 | 45,492 |
| -26 | 407,428 | 142,602 | 46,834 |
| -25 | 415,684 | 148,399 | 48,232 |
| -24 | 424,284 | 155,855 | 49,797 |
| -23 | 433,222 | 162,220 | 51,385 |
| -22 | 441,906 | 167,834 | 52,795 |
| -21 | 450,646 | 173,543 | 54,181 |
| -20 | 459,924 | 179,741 | 55,637 |
| -19 | 469,398 | 184,302 | 57,120 |
| -18 | 479,320 | 190,385 | 59,071 |
| -17 | 489,156 | 195,713 | 61,205 |
| -16 | 498,927 | 200,432 | 63,466 |
| -15 | 507,846 | 204,935 | 65,934 |
| -14 | 516,918 | 208,352 | 68,458 |
| -13 | 525,959 | 210,950 | 71,179 |
| -12 | 535,358 | 214,716 | 74,705 |
| -11 | 545,221 | 216,023 | 78,441 |
| -10 | 554,414 | 216,441 | 82,525 |
| -9 | 563,804 | 215,558 | 86,842 |
| -8 | 573,566 | 214,149 | 91,419 |
| -7 | 583,794 | 210,229 | 95,332 |
| -6 | 594,277 | 206,849 | 98,577 |
| -5 | 602,663 | 200,726 | 100,546 |
| -4 | 609,138 | 193,147 | 102,115 |
| -3 | 615,080 | 183,589 | 100,355 |
| -2 | 619,243 | 169,529 | 94,643 |
| -1 | 622,601 | 94,908 | 62,356 |
| 0 | 610,965 | 0 | 0 |

## 7. The value `365243`

The value `365243` keeps the status `[CHƯA XÁC ĐỊNH]`. This report does not call it a sentinel, encoded missing, special missing value or error, and makes no preprocessing decision about it.

Scan scope: every column of every table — 218 columns in 7 tables. The label in brackets is the column's classification from §3. In 5 columns classified as identifiers (application_train.csv.SK_ID_CURR, bureau.csv.SK_ID_CURR, previous_application.csv.SK_ID_CURR, installments_payments.csv.SK_ID_CURR, POS_CASH_balance.csv.SK_ID_CURR) the value occurs as an identifier value; operations 2 and 5 count every containing row, identifier rows included.

| Operation | Result |
|---|---|
| 1. Frequency | application_train.csv.SK_ID_CURR [identifier] 1; application_train.csv.DAYS_EMPLOYED [A] 55,374; bureau.csv.SK_ID_CURR [identifier] 8; previous_application.csv.SK_ID_CURR [identifier] 1; previous_application.csv.DAYS_FIRST_DRAWING [A] 934,444; previous_application.csv.DAYS_FIRST_DUE [A] 40,645; previous_application.csv.DAYS_LAST_DUE_1ST_VERSION [A] 93,864; previous_application.csv.DAYS_LAST_DUE [A] 211,221; previous_application.csv.DAYS_TERMINATION [A] 225,913; installments_payments.csv.SK_ID_CURR [identifier] 12; POS_CASH_balance.csv.SK_ID_CURR [identifier] 14; total 1,561,497 (NEW) |
| 2. Share of the rows of the table | application_train.csv 55,375 of 307,511 = 18.01%; bureau.csv 8 of 1,716,428 = <0.01%; previous_application.csv 997,144 of 1,670,214 = 59.70%; installments_payments.csv 12 of 13,605,401 = <0.01%; POS_CASH_balance.csv 14 of 10,001,358 = <0.01% (NEW) |
| 3. Tables and columns containing it | application_train.csv.SK_ID_CURR, application_train.csv.DAYS_EMPLOYED, bureau.csv.SK_ID_CURR, previous_application.csv.SK_ID_CURR, previous_application.csv.DAYS_FIRST_DRAWING, previous_application.csv.DAYS_FIRST_DUE, previous_application.csv.DAYS_LAST_DUE_1ST_VERSION, previous_application.csv.DAYS_LAST_DUE, previous_application.csv.DAYS_TERMINATION, installments_payments.csv.SK_ID_CURR, POS_CASH_balance.csv.SK_ID_CURR |
| 4. Boundary or maximum of its column | application_train.csv.SK_ID_CURR: max 456,255 (REUSED), is max False, is min False; application_train.csv.DAYS_EMPLOYED: max 365,243 (REUSED), is max True, is min False; bureau.csv.SK_ID_CURR: max 456,255 (REUSED), is max False, is min False; previous_application.csv.SK_ID_CURR: max 456,255 (REUSED), is max False, is min False; previous_application.csv.DAYS_FIRST_DRAWING: max 365,243 (REUSED), is max True, is min False; previous_application.csv.DAYS_FIRST_DUE: max 365,243 (REUSED), is max True, is min False; previous_application.csv.DAYS_LAST_DUE_1ST_VERSION: max 365,243 (REUSED), is max True, is min False; previous_application.csv.DAYS_LAST_DUE: max 365,243 (REUSED), is max True, is min False; previous_application.csv.DAYS_TERMINATION: max 365,243 (REUSED), is max True, is min False; installments_payments.csv.SK_ID_CURR: max 456,255 (REUSED), is max False, is min False; POS_CASH_balance.csv.SK_ID_CURR: max 456,255 (REUSED), is max False, is min False |
| 5. Common structural characteristic | application_train.csv: [DAYS_EMPLOYED] 55,374, [SK_ID_CURR] 1; bureau.csv: [SK_ID_CURR] 8; previous_application.csv: [DAYS_FIRST_DRAWING] 758,305, [DAYS_FIRST_DRAWING + DAYS_LAST_DUE + DAYS_TERMINATION] 134,103, [DAYS_LAST_DUE_1ST_VERSION + DAYS_LAST_DUE + DAYS_TERMINATION] 36,407, [DAYS_FIRST_DRAWING + DAYS_FIRST_DUE + DAYS_LAST_DUE_1ST_VERSION + DAYS_LAST_DUE + DAYS_TERMINATION] 26,509, [DAYS_LAST_DUE_1ST_VERSION + DAYS_TERMINATION] 16,127, [DAYS_LAST_DUE_1ST_VERSION] 7,787, [DAYS_FIRST_DRAWING + DAYS_FIRST_DUE + DAYS_LAST_DUE + DAYS_TERMINATION] 7,264, [DAYS_FIRST_DRAWING + DAYS_FIRST_DUE + DAYS_LAST_DUE_1ST_VERSION + DAYS_LAST_DUE] 4,551, [DAYS_FIRST_DRAWING + DAYS_TERMINATION] 3,606, [DAYS_FIRST_DUE + DAYS_LAST_DUE_1ST_VERSION + DAYS_LAST_DUE + DAYS_TERMINATION] 1,819, [DAYS_FIRST_DUE + DAYS_LAST_DUE_1ST_VERSION + DAYS_LAST_DUE] 502, [DAYS_FIRST_DRAWING + DAYS_LAST_DUE_1ST_VERSION + DAYS_TERMINATION] 71, [DAYS_LAST_DUE_1ST_VERSION + DAYS_LAST_DUE] 58, [DAYS_FIRST_DRAWING + DAYS_LAST_DUE_1ST_VERSION] 26, [DAYS_FIRST_DRAWING + DAYS_LAST_DUE_1ST_VERSION + DAYS_LAST_DUE + DAYS_TERMINATION] 7, [DAYS_FIRST_DRAWING + DAYS_LAST_DUE] 1, [SK_ID_CURR + DAYS_FIRST_DRAWING] 1; installments_payments.csv: [SK_ID_CURR] 12; POS_CASH_balance.csv: [SK_ID_CURR] 14 (rows by the set of columns holding the value in the same row, NEW) |
| 6. Official descriptions of those columns | 0 of the 219 descriptions mention 365243; none of the containing columns publishes a range, a unit or a special code. |

## 8. Discrepancy registry

Detecting a discrepancy does not resolve it. A discrepancy does not have to be resolved; `DIRECT` + `CONFLICT` + `UNRESOLVED` is a valid outcome. `resolution_status` answers a different question from `consistency_status`.

### D1 — MONTHS_BALANCE value 0 across the three tables

| Field | Content |
|---|---|
| observed_fact | bureau_balance: -96 … 0, 97 distinct values, 610,965 rows at 0. POS_CASH_balance: -96 … -1, 0 rows at 0. credit_card_balance: -96 … -1, 0 rows at 0. |
| dictionary_claim | bureau_balance.csv.MONTHS_BALANCE: "(-1 means the freshest balance date)"; POS_CASH_balance.csv.MONTHS_BALANCE: "0 means the information at application"; credit_card_balance.csv.MONTHS_BALANCE: "(-1 means the freshest balance date)" |
| evidence | The description that explains value 0 belongs to POS_CASH_balance, which has 0 rows at 0. bureau_balance has 610,965 rows at 0 and publishes -1 as the freshest balance date. Test of the published statement "-1 means the freshest balance date" (expected: the freshest observed value is -1 (column maximum = -1)): 610,965 rows do not match -> CONFLICT. Each table is compared only with its own description (§6, check 9). |
| consistency_status | CONFLICT |
| resolution_status | UNRESOLVED — Carrying the POS_CASH_balance meaning of 0 over to bureau_balance would be a cross-table inference without a published basis. |

### D2 — DAYS_CREDIT_UPDATE has positive values

| Field | Content |
|---|---|
| observed_fact | 17 positive rows (max 372), 1,715,806 negative and 605 zero, of 1,716,428 non-missing rows. |
| dictionary_claim | bureau.csv.DAYS_CREDIT_UPDATE: "How many days before loan application did last information about the Credit Bureau credit come" |
| evidence | Test of the published statement "How many days before loan application" (expected: all values on one side of zero (sign convention not published)): 17 rows on the positive side of zero do not match -> PARTIALLY_CONSISTENT. |
| consistency_status | PARTIALLY_CONSISTENT |
| resolution_status | UNRESOLVED — No in-project source explains the positive subset. |

### D3 — DAYS_CREDIT_ENDDATE is published as a remaining duration

| Field | Content |
|---|---|
| observed_fact | Range -42,060 … 31,199; 1,007,389 negative, 883 zero and 602,603 positive, of 1,610,875 non-missing rows. |
| dictionary_claim | bureau.csv.DAYS_CREDIT_ENDDATE: "Remaining duration of CB credit (in days) at the time of application in Home Credit" |
| evidence | Classification check: the variable is classified into Group A or Group B according to the operational definition; round V2 gave B, from the description alone, because it publishes a remaining duration, which is a span of time. The observed range played no part in the label. Consistency axis. Test of the published statement "Remaining duration of CB credit (in days)" (expected: no negative value): 1,007,389 rows do not match -> CONFLICT. |
| consistency_status | CONFLICT |
| resolution_status | UNRESOLVED — No in-project source explains the negative values. |

### D4 — DAYS_ENTRY_PAYMENT reaches further back than DAYS_INSTALMENT

| Field | Content |
|---|---|
| observed_fact | DAYS_ENTRY_PAYMENT: -4,921 … -1. DAYS_INSTALMENT: -2,922 … -1. The minimum of DAYS_ENTRY_PAYMENT is below the minimum of DAYS_INSTALMENT; the maximum of DAYS_ENTRY_PAYMENT is equal to that of DAYS_INSTALMENT. Two separately described ranges; no difference was computed. |
| dictionary_claim | installments_payments.csv.DAYS_INSTALMENT: "When the installment of previous credit was supposed to be paid (relative to application date of current loan)"; installments_payments.csv.DAYS_ENTRY_PAYMENT: "When was the installments of previous credit paid actually (relative to application date of current loan)" |
| evidence | Both descriptions share the reference point 'relative to application date of current loan' and publish no range, no unit and no relationship between the two columns. |
| consistency_status | NOT_TESTABLE |
| resolution_status | UNRESOLVED — Why actual payments reach further back than scheduled ones is not explained by any in-project source. |

### D5 — Extreme lower bounds in bureau

| Field | Content |
|---|---|
| observed_fact | Observed minima: DAYS_CREDIT -2,922; CREDIT_DAY_OVERDUE 0; DAYS_CREDIT_ENDDATE -42,060; DAYS_ENDDATE_FACT -42,023; DAYS_CREDIT_UPDATE -41,947. |
| dictionary_claim | bureau.csv.DAYS_CREDIT: "How many days before current application did client apply for Credit Bureau credit"; bureau.csv.CREDIT_DAY_OVERDUE: "Number of days past due on CB credit at the time of application for related loan in our sample"; bureau.csv.DAYS_CREDIT_ENDDATE: "Remaining duration of CB credit (in days) at the time of application in Home Credit"; bureau.csv.DAYS_ENDDATE_FACT: "Days since CB credit ended at the time of application in Home Credit (only for closed credit)"; bureau.csv.DAYS_CREDIT_UPDATE: "How many days before loan application did last information about the Credit Bureau credit come" |
| evidence | No bureau description publishes a lower bound or a range. |
| consistency_status | NOT_TESTABLE |
| resolution_status | UNRESOLVED — The descriptions give nothing to test the minima against. |

### D6 — One reference point for every application_train DAYS_* column

| Field | Content |
|---|---|
| observed_fact | Raw values are offsets only; no column carries its reference point. See §9 for the three-step procedure. |
| dictionary_claim | application_train.csv.DAYS_BIRTH: "at the time of application"; application_train.csv.DAYS_EMPLOYED: "before the application"; application_train.csv.DAYS_REGISTRATION: "before the application"; application_train.csv.DAYS_ID_PUBLISH: "before the application"; application_train.csv.DAYS_LAST_PHONE_CHANGE: "before application" |
| evidence | Named reference events: application. Same named event in every statement: True. The source defines that event as one instant: False. Procedure step applied: 2. |
| consistency_status | NOT_TESTABLE |
| resolution_status | UNRESOLVED — Result of the §9 procedure, not an assumption made in advance. |

### D7 — DAYS_BIRTH is published as an age but every value is negative

| Field | Content |
|---|---|
| observed_fact | All 307,511 non-missing values are negative; range -25,229 … -7,489. |
| dictionary_claim | application_train.csv.DAYS_BIRTH: "Client's age in days at the time of application" |
| evidence | Test of the published statement "Client's age in days" (expected: no negative value): 307,511 rows do not match -> CONFLICT. The sign convention is not published. |
| consistency_status | CONFLICT |
| resolution_status | UNRESOLVED — No in-project source states how the age is signed. |

### D8 — DAYS_EMPLOYED has a positive subset

| Field | Content |
|---|---|
| observed_fact | 55,374 positive rows, 252,135 negative and 2 zero, of 307,511. Rows holding 365243: 55,374; every positive row holds it: True. |
| dictionary_claim | application_train.csv.DAYS_EMPLOYED: "How many days before the application the person started current employment" |
| evidence | Test of the published statement "How many days before the application" (expected: all values on one side of zero (sign convention not published)): 55,374 rows on the positive side of zero do not match -> PARTIALLY_CONSISTENT. The value 365243 is investigated in §7 and keeps the status [CHƯA XÁC ĐỊNH]. |
| consistency_status | PARTIALLY_CONSISTENT |
| resolution_status | UNRESOLVED — No in-project source explains the positive subset. |

## 9. D6 — reference-point procedure

| Column | Reference phrase (quoted) | Named event | Source `Special` |
|---|---|---|---|
| `DAYS_BIRTH` | "at the time of application" | application | time only relative to the application |
| `DAYS_EMPLOYED` | "before the application" | application | time only relative to the application |
| `DAYS_REGISTRATION` | "before the application" | application | time only relative to the application |
| `DAYS_ID_PUBLISH` | "before the application" | application | time only relative to the application |
| `DAYS_LAST_PHONE_CHANGE` | "before application" | application | none |

| Step | Result |
|---|---|
| 1. Read each published reference statement | named events: application; same named event in every statement: True |
| 2. Does the source say whether the columns share one reference point? | the source defines the named event as one instant: False; source sufficient: False |
| Applied | step 2 → consistency_status NOT_TESTABLE, resolution_status UNRESOLVED |

Every statement names the same reference event; no description says whether that event is one instant for all columns. 1 column of 5 lacks the `Special` annotation: DAYS_LAST_PHONE_CHANGE. Raw offsets cannot reveal their own reference point. The result above follows from these facts, not from an assumption made in advance.

## 10. External documentation

No external document was opened. Escalation is per discrepancy and only when the in-project sources are not enough to investigate it; every discrepancy here could be recorded from the dictionary, the raw data and committed evidence, and an external source could at most support SUPPORTED or INFERRED. The unresolved discrepancies stay UNRESOLVED.

## 11. Figure

![Observed value range of the DAYS_* columns](evidence/05-temporal-semantics/figures/01-days-value-range.png)

The figure groups columns by the `DAYS_` name prefix for display only; every label in this report was assigned from the descriptions, and the prefix played no part in it. The raw files hold 17 columns whose names start with `DAYS_`; the figure shows 17 columns, in group(s) A, B. An earlier planning text said "more than 20" such columns; that figure was not based on a measurement (contract §20.1).

## 12. Provenance and determinism

| Item | Value |
|---|---|
| `data/raw/HomeCredit_columns_description.csv` | `eef7665398228a80f7367c9258220c5fbe1038f3f54094244f354d54e2d4fb03` |
| `data/raw/POS_CASH_balance.csv` | `0e13bc573ffa8fc29b3f00d975e557143193a405d675b0e4694b06fbdffcb0cd` |
| `data/raw/application_train.csv` | `52e96b895b1112e1c853f670e58372719c8441c5ed1c57ac2f7fad559d784f5f` |
| `data/raw/bureau.csv` | `9d799143423f280720cf51c1bfbbab2a0422da8ff2763335bb30bf43155494f7` |
| `data/raw/bureau_balance.csv` | `33e09f06174c26f0be6b8b7398886c69e7bf0abbb29b4122f7841ffe545729a9` |
| `data/raw/credit_card_balance.csv` | `a9cdc48900d55131c90f3128b991859aeb94ca1326fb5f4d1624b9fd03782247` |
| `data/raw/installments_payments.csv` | `428c2e2496e4d6d697ee8270e98497e5213c41be16d882eed1bc95b133726797` |
| `data/raw/previous_application.csv` | `5046cd657ee04df2eaa6dc8308ae86be6b3b1763674a3f63574886a2f2896505` |
| script `scripts/temporal_semantics.py` | `8eca68cf15a491cd469416ee50bf6ca9a050859a58ef53a68b7a346798206423` |
| common module `scripts/khao_sat_chung.py` (frozen at `e851ba7`) | `a0d19bd42aa66c5cff16f89b2cc4de14e2875ff66d3ac0b9810d898fd513f4ff` |
| dictionary `docs/tu-dien-du-lieu.md` | `3b78e35f89c381180d48fcf02f157b1f9767f7aef229894c8f7250bbce3e03f8` |
| Python · pandas · numpy · matplotlib | 3.12.4 · 2.2.3 · 2.5.3 · 3.11.2 |
| raw integrity | PASS 8/8 SHA-256 |

| Reused evidence file | Commit | SHA-256 |
|---|---|---|
| `docs/evidence/01-khao-sat-application-train/evidence.json` | `cd91980` | `6d62d55c56bedf37d5a7a5cc61f467abce9bbe8dd791953f76d1db119e6526d5` |
| `docs/evidence/02-khao-sat-bureau/evidence.json` | `0cb5627` | `b8d8ecb17b44b364880c3270ec5297f65d47e0d72ebc0c2a9d70321e8dfa7db8` |
| `docs/evidence/03-khao-sat-previous/evidence.json` | `18e5436` | `b9348465daa2b73761406681f5f09b80f8a7c6d147a65c13afcca6f0ef847cb2` |
| `docs/evidence/04-khao-sat-pos-card/evidence.json` | `e851ba7` | `1146b795792ca5f59ccd15dad12ca754332d78446703cb1f23d2f4e48a2576ce` |

Determinism: 3 builds with PYTHONHASHSEED 0 → 1 → 0, byte comparison of the report, the evidence and the figure. The clock is never read; the build date is the constant `2026-09-28`.
