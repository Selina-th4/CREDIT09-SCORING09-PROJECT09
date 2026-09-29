# STEP 1.6 Execution Contract — Temporal Semantics

**Status:** `[OWNER-LOCKED]` — approved by the Owner (review Q1–Q8, 2026-09-28) · execution completed and accepted by the Owner on 2026-09-29
**Baseline (at drafting):** `HEAD = 9630429` · `origin/main = 7a18a6f` · DEC 48 · `DEC-049+` 0 · `[CHƯA CHỐT]` 8
**`BUILD_DATE`:** **`2026-09-28`** — `[OWNER-LOCKED]` OD-10. Explicit constant; the clock is never read.
**Contract date:** 2026-09-28

---

## Document control

| Item | Value |
|---|---|
| Language | English — project convention from STEP 1.6 onward, Owner decision 2026-09-28. A documentation convention, **not** a DEC entry: DEC stays 48 |
| Migrated from | Vietnamese draft `hop-dong-thuc-thi-step-1-6.md`, 679 lines, SHA-256 `4f775cee377e2113e95b7af29826d28530c3510e7bdbfcd8fa266dc2547215d5`, never committed |
| Migration rule | Language and documentation migration only. No decision, threshold, semantic interpretation, evidence rule or consistency rule was added or changed by the migration. Later content changes are the Owner decisions listed below |
| Section numbering | Identical to the Vietnamese draft (§0–§23), so every existing `§` reference stays valid |
| Observed at migration | `HEAD = origin/main = 9630429` |
| Execution status | Technical execution completed · validation completed (57 gates: 55 PASS, 0 FAIL, 2 NOT_APPLICABLE; mutation tests 14/14; 3 deterministic builds byte-identical; raw integrity 8/8) · Owner acceptance completed on 2026-09-29 · technical commit pending Owner approval · STEP 1.7 has **not** started |

Owner decisions of 2026-09-28, recorded here for traceability:

| # | Decision | Applied in |
|---|---|---|
| 1 | Contract approved (review Q1–Q8). The Vietnamese draft's status line was never updated and still read "proposed — not approved" | Status line, §23 |
| 2 | Repository artifacts from STEP 1.6 onward are written in English; STEP 1.1–1.5 artifacts stay in Vietnamese and are not modified | this document |
| 3 | English artifact names replace the Vietnamese names of the draft | §20, §20.1 |
| 4 | Two-axis independence is checked in three layers: structural, implementation, result-level diagnostic | note under §18.3; execution plan §8.3 |
| 5 | This English contract and the English plan are the sole repository source-of-truth for STEP 1.6; the Vietnamese drafts stay outside the repository | this document |

Owner decisions of 2026-09-29, post-cook review, recorded here for traceability:

| Decision | Content | Applied in |
|---|---|---|
| 1 | The primary keyword scan stays the contract-compliant 20-token, case-insensitive substring scan (112/219). The historical 146/219 result is kept only as a provenance comparison (23 tokens, whole-word matching) | §9.2 |
| 2 | The observed number of raw columns whose names start with `DAYS_` is 17; the earlier "more than 20" wording was an inaccurate planning observation. The figure scope does not change | §20.1 |
| 3 | Discrepancies found during execution (D7, D8) stay in the existing five-field framework: no origin field, no new category, no DEC | §12 |
| 4 | The 47 building columns stay NOT TEMPORAL; names and name parts are not independent semantic evidence; the operational definition is unchanged | §4.3 |
| 5 | "Most observations match" means a match rate strictly above 0.50 of the applicable observations, for row-level checks only | §6 |
| 6 | The `dictionary_source` provenance field is written without a stray backtick; formatting only | execution plan, document control |
| 7 | For a row-level check, an applicable observation is a non-missing observation; `match_rate` = matching applicable observations / applicable observations; missing values are not semantic mismatches; row-level checks only | §6 |

**Label legend.** Statement labels are translated. Register identifiers are kept verbatim because they
point to entries of Vietnamese source-of-truth documents and committed artifacts that are not
translated.

| Label | Vietnamese original | Meaning |
|---|---|---|
| `[OWNER-LOCKED]` | `[OWNER-CHỐT]` | decided by the Owner |
| `[CONSEQUENCE]` | `[HỆ QUẢ]` | follows from a locked decision |
| `[OBSERVED]` | `[QUAN SÁT]` | observed or measured fact |
| `[PROPOSED]` | `[ĐỀ XUẤT]` | proposal, not yet approved |
| `[CHƯA CHỐT]` | kept verbatim | an entry of the open-items register, `docs/00-pham-vi-du-an.md` §13 (8 entries) |
| `[CHƯA XÁC ĐỊNH]` | kept verbatim | "undetermined" semantic status, as used in committed STEP 1.4–1.5 artifacts |

**Renamed identifier.** The build-date constant `NGAY_LAP` of the draft is written `BUILD_DATE`.
Same value, same rule.

**Number format.** Numbers use English formatting, e.g. `−42,060`. Values are unchanged from the
draft, which wrote `−42.060`.

---

## 0. What this contract is, and why it stands alone — `[OWNER-LOCKED]` OD-9

`[OWNER-LOCKED]` STEP 1.6 is an **EXECUTION ADDITION** per `nhat-ky-thuc-thi.md` Part 2 — it has no
verbatim entry in `plan.md`.

`[OWNER-LOCKED]` [`hop-dong-chung-step-1-3-1-5.md`](hop-dong-chung-step-1-3-1-5.md) limits its own
scope to **STEP 1.3–1.5** and mentions STEP 1.6 only in the dependency graph. It does **not** cover
STEP 1.6 and **must not be edited** to cover it. STEP 1.6 therefore has its own contract: this
document.

`[OBSERVED]` The dependency-graph prerequisites are met: STEP 1.3 closed at `0cb5627`, STEP 1.4 at
`18e5436`, STEP 1.5 at `e851ba7`.

`[OWNER-LOCKED]` This contract does **not** create a DEC, does **not** resolve any `[CHƯA CHỐT]`
entry, and does **not** modify source-of-truth. It only locks how one STEP is carried out.

`[OBSERVED]` **In force does not mean executed.** STEP 1.6 has **not been executed**.

### 0.1. Binding sources

| Source | Role for STEP 1.6 |
|---|---|
| `docs/quyet-dinh-da-chot.md` | 48 DECs; STEP 1.6 complies, does not edit, does not add |
| `docs/00-pham-vi-du-an.md` | scope, 12 cross-cutting principles, 8 `[CHƯA CHỐT]` entries |
| `plans/.../plan.md` | PHASE-level roadmap; not edited |
| `plans/.../nhat-ky-thuc-thi.md` | STEP provenance; its UNRESOLVED item assigns the definition of time columns to STEP 1.6 |
| `docs/tu-dien-du-lieu.md` | **219 official descriptions** — the source of published semantics |
| `src/loading.py`, `src/config.py` | `RAW_FILE_SPECS`, constants; not edited |
| Committed STEP 1.2–1.5 artifacts | structural evidence reusable under §9.3 |

---

## 1. Scope

STEP 1.6 answers **four questions**, no more:

| # | Question |
|---|---|
| 1 | What is a **temporal variable** in this dataset? |
| 2 | Which variables satisfy that definition, and which **group** does each belong to? |
| 3 | What does each variable measure, against which **reference point**, in which unit? |
| 4 | Are the observed raw data **consistent** with the official description? |

The product is a **semantic inventory** with evidence, consistency, a discrepancy registry and
provenance.

`[OWNER-LOCKED]` STEP 1.6 is a **semantic investigation**. It is **not** distribution EDA, **not** a
modelling framework, **not** a leakage framework, **not** a feature framework.

## 2. Out of scope

| Not done | Belongs to |
|---|---|
| Leakage conclusions | **STEP 1.7** |
| Consolidated coverage table across all keys | **STEP 1.8** |
| Decision on handling `365243` | **PHASE 2** |
| Decision on handling unexpected positive values and extreme lower bounds | **PHASE 2** |
| Leakage warning threshold | **PHASE 2** — `[CHƯA CHỐT]` entry 1, not touched |
| Every operation in §14 | — |

---

## 3. Operational definition — `[OWNER-LOCKED]` OD-1

> **A temporal variable is a variable whose value DIRECTLY represents at least one of three forms:**
>
> **A.** a position or point in time **relative to a reference point**;
> **B.** a **span of time** — duration, temporal length, or age;
> **C.** a **calendar component**.
>
> **and** the classification must be backed by **semantic evidence**, preferably from the official
> dictionary.

`[OWNER-LOCKED]` **Forbidden** to identify a temporal variable by any of the following:

| # | Forbidden method | Why |
|---|---|---|
| 1 | Column name | explicitly forbidden by `nhat-ky-thuc-thi.md` Part 4 |
| 2 | `DAYS_` or `MONTHS_` prefix | same; restated in `docs/tu-dien-du-lieu.md` §9 |
| 3 | Keyword search in descriptions | see §9.2 — measured to be useless |
| 4 | Data patterns | data say *what is*, not *what it means* |

`[CONSEQUENCE]` The word **DIRECTLY** carries the load of the definition. A variable merely *related*
to time that does not **directly represent** one of the three forms does **not** enter the main
inventory — see §4.

---

## 4. Temporal classification — `[OWNER-LOCKED]` OD-2

### 4.1. The three groups of the main inventory

| Group | Name | What the value represents |
|---|---|---|
| **A** | TEMPORAL POSITION / RELATIVE TIME | a position on the time axis, measured from a reference point |
| **B** | DURATION / TEMPORAL LENGTH | the length of a span, not anchored to a reference point |
| **C** | CALENDAR COMPONENT | a component of the calendar, e.g. hour of day, day of week |

### 4.2. Fourth label — outside the main inventory

**`TEMPORAL-RELATED / NOT PRIMARY TEMPORAL VARIABLE`**

For variables related to instalment sequence or to time that do **not directly represent** form A, B
or C.

`[OWNER-LOCKED]` The following four variables **must be examined individually**, with the basis for
the assigned label recorded:

`NUM_INSTALMENT_NUMBER` · `NUM_INSTALMENT_VERSION` · `CNT_INSTALMENT_FUTURE` ·
`CNT_INSTALMENT_MATURE_CUM`

`[OWNER-LOCKED]` **Forbidden** to put them in the main inventory merely because their description
contains *month*, *future*, *paid*, *version* or similar.

`[OBSERVED]` `nhat-ky-thuc-thi.md` Part 4 recorded `NUM_INSTALMENT_VERSION` and
`NUM_INSTALMENT_NUMBER` as **instalment sequence numbers, not points in time**. The STEP 1.5 appendix
§6 records the same for `CNT_INSTALMENT_FUTURE` and `CNT_INSTALMENT_MATURE_CUM`. STEP 1.6 must
**re-check them against the operational definition**, not merely copy the earlier conclusion.

### 4.3. Fifth label

**`NOT TEMPORAL`** — does not satisfy the operational definition in any form.

`[OWNER-LOCKED]` Each column among the 219 descriptions receives **exactly one** of the five labels:
`A`, `B`, `C`, `TEMPORAL-RELATED`, `NOT TEMPORAL`.

`[OWNER-LOCKED]` Decision 4 of 2026-09-29 — the 47 building columns of `application_train`. They share
one official description, which mentions *"age of building"* but does not map that item to
individual columns. The evidence permitted by the operational definition is therefore insufficient
to classify any of them into A, B or C, and all 47 stay **NOT TEMPORAL**. Column names and name
parts — `_AVG`, `_MODE`, `_MEDI`, `YEARS_BUILD` and any other suffix or name — are **not** used as
independent semantic evidence. The label means only that STEP 1.6 lacks sufficient permitted
evidence to classify these columns as primary temporal variables; it makes **no** claim that they
have no business relationship to time.

---

## 5. Evidence model — first axis — `[OWNER-LOCKED]` OD-3

`[OWNER-LOCKED]` This axis evaluates **only** the **quality of the semantic statement** and its
**source**. It says **nothing** about the raw data. Read this carefully before assigning a level.

| Level | Testable criterion |
|---|---|
| **DIRECT** | The official dictionary **states explicitly** the semantics, reference point or unit, **and** that statement is itself **unambiguous**. A **verbatim quote** is mandatory |
| **SUPPORTED** | The semantics are supported by **more than one** evidence source, but **the official dictionary alone is not enough** to establish them. A verbatim quote and an explicit second source are mandatory |
| **INFERRED** | The semantic conclusion **depends on inference** or external evidence; the official dictionary does **not** state it directly. The basis of the inference must be recorded |
| **UNRESOLVED** | Evidence is **insufficient**, or a semantic conflict **cannot yet be resolved**. What evidence is missing must be recorded |

`[OWNER-LOCKED]` **It is strictly forbidden to lower an evidence level merely because the raw data
show a discrepancy.** If the dictionary is explicit and the data contradict it, the level stays
**DIRECT**; the discrepancy is recorded on the **second axis**.

`[CONSEQUENCE]` A combination such as `DIRECT + CONFLICT` is **valid and honest**: the published
statement is clear, and the observed data contradict it. Flattening it to `SUPPORTED + CONSISTENT`
**erases information**, and is forbidden.

---

## 6. Consistency model — second axis — `[OWNER-LOCKED]` OD-3

`[OWNER-LOCKED]` This axis evaluates **only** the relationship between the **observed raw data** and
the **published description**. It says **nothing** about source quality.

| Status | Testable criterion |
|---|---|
| **CONSISTENT** | Every observed characteristic checked lies within what the description allows |
| **PARTIALLY_CONSISTENT** | Most observations match, but an **identifiable subset** does not; that subset must be counted and described |
| **CONFLICT** | **At least one** observed characteristic **directly contradicts** the description |
| **NOT_TESTABLE** | The description **makes no statement** that can be tested against raw data |

`[OWNER-LOCKED]` Decision 5 of 2026-09-29 — definition of "most". For a **row-level** check, "most
observations match" means that **strictly more than 50%** of the applicable observations match the
dictionary-described semantic. When at least one applicable observation does not match:

```
match_rate >  0.50   ->  PARTIALLY_CONSISTENT
match_rate <= 0.50   ->  CONFLICT
```

When every applicable observation matches, the status is `CONSISTENT`. The rule is evaluated from
measured evidence; no outcome is fixed in advance for any variable. It applies to row-level checks
only and is **not** forced onto a check whose evidence is defined at column or table level.

`[OWNER-LOCKED]` Decision 7 of 2026-09-29 — applicable observations. For a **row-level** check, an
applicable observation is a **non-missing** observation of the variable being evaluated:

```
match_rate = applicable observations matching the dictionary-described semantic
             / applicable observations
applicable observations = non-missing observations of the variable
```

Missing values are **not** semantic mismatches: they enter neither the numerator nor the denominator.
The rule `match_rate > 0.50 -> PARTIALLY_CONSISTENT`, `match_rate <= 0.50 -> CONFLICT` applies to
row-level checks only. Column- and table-level checks keep their explicitly defined evidence scope and
are **not** forced into a row-level `match_rate`.

`[CONSEQUENCE]` A column- or table-level statement — for example, which value is the freshest — has
no row-level match rate. When the observed column contradicts it, that is a direct contradiction
under the `CONFLICT` criterion above.

`[OWNER-LOCKED]` Each column in group A, B or C receives **exactly one** evidence level **and exactly
one** consistency status. The two axes are **independent**; deriving one axis from the other is
**forbidden**.

---

## 7. Source roles — `[OWNER-LOCKED]` OD-4

`[OWNER-LOCKED]` **No winner/loser ranking** between raw data and the dictionary. No hierarchy of the
form `raw > dictionary` or `dictionary > raw`.

| Source | Authoritative for |
|---|---|
| **Raw data** | **observed fact** — which values exist, how often, what range |
| **Official dictionary** | **published semantic description** — what the variable is published to measure |

`[CONSEQUENCE]` The two sources answer **two different questions**, so in principle they cannot
refute each other. When they do not match:

| Step | Required action |
|---|---|
| 1 | Record the **observed fact**, with numbers |
| 2 | Record the **published description**, verbatim |
| 3 | Set `consistency_status = CONFLICT` or `PARTIALLY_CONSISTENT` |
| 4 | **Do not pick a winner. Do not flatten the discrepancy. Do not force an explanation.** |

---

## 8. External documentation policy — `[OWNER-LOCKED]` OD-5, OD-15

`[OWNER-LOCKED]` **External documentation is not opened from the start.** It is opened only by
**per-discrepancy escalation**, when the three in-project sources — official dictionary, raw
observation, committed evidence — are **not enough** to investigate one **specific** discrepancy.

| Constraint | Content |
|---|---|
| Not source-of-truth | external documentation is **not** a project source of truth |
| No override | it **must not** override the official dictionary |
| Evidence-level ceiling | supports at most **SUPPORTED** or **INFERRED** |
| Forbidden | **must not** be used to assert **DIRECT** |
| Forbidden | **must not** turn `UNRESOLVED` into `DIRECT` |
| Must record | source · URL · access date · **purpose** of use |

`[CONSEQUENCE]` If external documentation is not needed, it is **not used**. Every opening of an
external source must trace back to exactly one discrepancy in the §12 registry.

---

## 9. Method for the 219-column inventory — `[OWNER-LOCKED]` OD-6, OD-14

### 9.1. Scan scope

`[OWNER-LOCKED]` Scan **all 219 descriptions** in `docs/tu-dien-du-lieu.md`. **Forbidden** to skip a
column because its name does not look temporal. **Forbidden** to use keyword search as the final
filter.

### 9.2. Why keyword search is forbidden — measured evidence

`[OWNER-LOCKED]` Decision 1 of 2026-09-29. The **primary** keyword scan of STEP 1.6 uses the 20 time
tokens of this contract (`time, date, day, month, year, hour, before, prior, relative, since, until,
period, duration, age, ago, week, minute, when, calendar, timestamp`) with **case-insensitive
substring** matching over the official descriptions. A **historical** scan is kept only as a
provenance comparison.

| Scan | Tokens | Matching | Descriptions matching at least one token | Role |
|---|---|---|---:|---|
| Primary, contract-compliant | the 20 tokens above | case-insensitive substring | **112 / 219** | the auxiliary diagnostic of this section |
| Historical read-only survey of 2026-09-28 | 23: the 20 above plus `days`, `months`, `previous` | case-insensitive whole word (word boundary) | **146 / 219** | provenance comparison only |

`[OBSERVED]` Both results are reproducible from `docs/tu-dien-du-lieu.md`. An earlier version of this
section described the 146/219 survey as a scan of "20 time tokens"; that was inaccurate — the survey
used the 23 tokens and the whole-word rule above. The two results come from two differently defined
auxiliary scans; neither is treated as universally correct.

`[OBSERVED]` Both scans match `APARTMENTS_AVG`, `YEARS_BUILD_AVG`, `TOTALAREA_MODE` — because the
housing descriptions contain the phrase *"age of building"* — and even **`TARGET`**, because its
description contains *"late payment more than X days"*.

`[CONSEQUENCE]` Keyword search has a **very high false-positive rate** and would create selection
bias. It is kept **only as an auxiliary diagnostic**, to check whether manual classification missed
a column that the token scan catches. It is **not** a classification rule.

### 9.3. Reuse of committed evidence — `[OWNER-LOCKED]` OD-14, HYBRID strategy

`[OWNER-LOCKED]` Committed STEP 1.2–1.5 evidence may be reused **if and only if all four hold**:

| # | Condition |
|---|---|
| 1 | **Same definition** — the quantity is computed under exactly the same definition |
| 2 | **Same population** — computed on exactly the same set of rows |
| 3 | **Same computation** — same formula, same `NaN` handling |
| 4 | **Traceable provenance** — evidence file, commit and JSON key stated |

`[OWNER-LOCKED]` **However**, STEP 1.6 **must still perform in full** every check this contract
requires. **Forbidden** to use old evidence to **replace** a new check that STEP 1.6 must perform.
**Forbidden** to re-measure only to reproduce an old number.

`[OWNER-LOCKED]` Evidence must **explicitly distinguish two kinds**, never mixed:

```
REUSED COMMITTED EVIDENCE   — with source file, commit, JSON key
NEW STEP 1.6 MEASUREMENT    — measured fresh in this run
```

`[CONSEQUENCE]` One inventory row may use both kinds; it must then state which part is which.

### 9.4. Three classification rounds

| Round | Action | Output |
|---|---|---|
| 1 | Read the **official description** of each of the 219 columns | verbatim quote |
| 2 | Apply the **operational definition** of §3 → assign **one** of the five labels of §4 | classification |
| 3 | For group A, B, C columns: assign **one** evidence level and **one** consistency status | two axes |

---

## 10. `MONTHS_BALANCE` — main case study — `[OWNER-LOCKED]` OD-7

`[OWNER-LOCKED]` Check the three tables **separately**: `bureau_balance` · `POS_CASH_balance` ·
`credit_card_balance`. Merging the three tables is **forbidden**.

### 10.1. Nine mandatory checks, per table

| # | Check |
|---|---|
| 1 | Observed value range |
| 2 | min and max |
| 3 | Number of distinct values |
| 4 | Continuity of the range |
| 5 | Boundary values and their frequencies |
| 6 | Frequency of **value 0** and **value −1**, reported separately |
| 7 | Coverage by month — number of rows at each month value |
| 8 | Sequence structure and gaps per parent key |
| 9 | **Comparison with that table's own official description**, verbatim |

### 10.2. Known discrepancy, must be kept

`[OBSERVED]` The three tables have **three different descriptions**, and the description that
explains value 0 belongs to the table that **does not have** value 0. Details in the §12 registry,
entry **D1**.

### 10.3. Forbidden

`[OWNER-LOCKED]` **Forbidden** to create features · **forbidden** to create time windows ·
**forbidden** to slice data by `MONTHS_BALANCE` · **forbidden** to convert to absolute calendar
dates · **forbidden** to make a statement such as *"value −12 means 12 months before the application
was submitted"* unless that statement carries an evidence level and a verbatim quote as its basis.

`[OWNER-LOCKED]` If the semantics are not certain enough, the valid result is **UNRESOLVED**.

---

## 11. Investigating `365243` — `[OWNER-LOCKED]` OD-8

`[OWNER-LOCKED]` The semantic status stays **`[CHƯA XÁC ĐỊNH]`**.

`[OWNER-LOCKED]` **Forbidden** to call this value a *sentinel*, *encoded missing*, *special missing
value*, or *error* — unless STEP 1.6 produces sufficiently strong evidence **and** the Owner reviews
it.

### 11.1. Six permitted operations

| # | Operation |
|---|---|
| 1 | Frequency of occurrence |
| 2 | Share of the rows of the table containing it |
| 3 | List of **tables and columns** containing it — scan **every table, every column**, not limited to `DAYS_*` |
| 4 | Whether this value is the **boundary** or the **max** of the column containing it |
| 5 | Whether the rows containing it share any **common structural characteristic** |
| 6 | Comparison with the official description of the column containing it |

### 11.2. Forbidden

`[OWNER-LOCKED]` **Forbidden** to decide preprocessing. **Forbidden** to replace, remove, clip, or
flag it as missing.

`[OBSERVED]` Current status in committed artifacts: `candidate sentinel / candidate anomaly`,
`semantic_interpretation = unresolved`, `handoff for PHASE 2`. The STEP 1.4 appendix §6.1 records
*"Cấm hard-code sentinel, kể cả 365243"* (forbidden to hard-code a sentinel, including 365243).
STEP 1.6 **does not upgrade** this status without new evidence.

---

## 12. Discrepancy registry — `[OWNER-LOCKED]` OD-17

`[OWNER-LOCKED]` **A discrepancy does NOT have to be resolved.** The goal is **honesty about
evidence**, not forcing every discrepancy to have an answer.

`[OWNER-LOCKED]` A fully valid result is:

```
evidence_level      = DIRECT
consistency_status  = CONFLICT
resolution_status   = UNRESOLVED
```

### 12.1. Five mandatory fields per discrepancy

`observed_fact` · `dictionary_claim` · `evidence` · `consistency_status` · `resolution_status`

### 12.2. Six known discrepancies — **must not be removed, must not be hidden**

| Code | Discrepancy | Existing observation |
|---|---|---|
| **D1** | `MONTHS_BALANCE` has value **0** in `bureau_balance` but **not** in POS and CARD, while the description explaining value 0 sits in `POS_CASH_balance` | `bureau_balance` −96…0 with 97 distinct values; POS and CARD −96…−1 with 96 |
| **D2** | `DAYS_CREDIT_UPDATE` has **positive** values although the description says *"before"* | observed max **+372** |
| **D3** | `DAYS_CREDIT_ENDDATE` has a large positive range, consistent with *"remaining duration"* but not a purely negative offset | −42,060 … **+31,199** |
| **D4** | `DAYS_ENTRY_PAYMENT` has a range much earlier than `DAYS_INSTALMENT` despite the **same** description *relative to application date of current loan* | −4,921 versus −2,922 |
| **D5** | Extreme lower bound in many `DAYS_*` columns of `bureau` | about **−42,060** days |
| **D6** | Not yet permitted to conclude that **all** `DAYS_*` columns of `application_train` use **exactly one** reference point | to be checked, not concluded |

`[OWNER-LOCKED]` New discrepancies **may arise** during execution; each must be recorded with all
five fields. **Forbidden** to remove a discrepancy just because it is hard to explain.

`[OWNER-LOCKED]` Decision 3 of 2026-09-29. Discrepancies found during execution — D7 and D8 in the
first cook — stay in this same five-field framework, with the evidence level, the consistency status
and the resolution status kept separate. No origin field, no separate discrepancy category and no
DEC is introduced for them. D7 and D8 remain `UNRESOLVED` and are not turned into semantic
conclusions.

---

## 13. Permitted operations

| # | Operation | Serves |
|---|---|---|
| 1 | Read and quote verbatim the official description of any of the 219 columns | every question |
| 2 | Read the header and schema of the 8 raw files | classification, comparison |
| 3 | Describe the **value range** of a column: min, max, number of distinct values, continuity, endpoints | questions 3, 4 |
| 4 | Count the **frequency of a specific value** in a column | D1, D2, §11 |
| 5 | Count the `NaN` share of a column | description |
| 6 | Describe the **coverage by month value** of `MONTHS_BALANCE` | §10 |
| 7 | Describe the **sequence structure and gaps** per parent key, declaring `purpose = structural` | §10 |
| 8 | **Compare two separately described value ranges**, at the descriptive level | D4 |
| 9 | Compare the official description with the observed range, marking match or mismatch | axis 2 |
| 10 | Reuse committed evidence under the four conditions of §9.3 | efficiency |

`[OWNER-LOCKED]` Operation 8 **only compares two separately described ranges**. It must **never** be
performed by computing the difference of two columns. This boundary is identical to the one applied
in STEP 1.4 to the pair `DAYS_ENTRY_PAYMENT` and `DAYS_INSTALMENT`, and in STEP 1.5 to the `AMT_*`
pair.

---

## 14. Forbidden operations

`[OWNER-LOCKED]` Absolutely forbidden, no exceptions:

| # | Forbidden | # | Forbidden |
|---|---|---|---|
| 1 | feature engineering | 11 | encoding for modelling |
| 2 | **difference between two columns** | 12 | scaling (normalization) |
| 3 | conversion to **absolute calendar dates** | 13 | extreme-value treatment |
| 4 | creating **time windows** | 14 | **leakage conclusions** |
| 5 | **temporal split** | 15 | Holdout split |
| 6 | temporal ranking | 16 | **handling `365243`** |
| 7 | aggregation to customer grain or loan grain | 17 | modifying raw data |
| 8 | target association | 18 | **modifying the common contract** |
| 9 | WOE, IV | 19 | creating a new DEC |
| 10 | training, tuning, calibrating models | 20 | self-filling `[CHƯA CHỐT]` |

`[OWNER-LOCKED]` Additional prohibitions, specific to the two-axis model:

| # | Forbidden |
|---|---|
| 21 | **Lowering an evidence level because the data show a discrepancy** — violates OD-3 |
| 22 | **Picking a winner between raw data and the dictionary** — violates OD-4 |
| 23 | **Using external documentation to assert DIRECT** — violates OD-5 |
| 24 | **Removing or hiding a discrepancy** — violates OD-17 |
| 25 | Using keyword search as a classification rule — violates OD-6 |
| 26 | Raising an evidence level **without new grounds** |

`[OWNER-LOCKED]` **STEP 1.6 must NOT do STEP 1.7.**

---

## 15. Boundary between STEP 1.6 and STEP 1.7

| | STEP 1.6 | STEP 1.7 |
|---|---|---|
| Question | *What does this variable measure? What is the reference point? What are the unit and semantic type? Are the observed data consistent with the description?* | *Does this temporal information cause leakage?* |
| Output | semantic inventory, evidence, consistency, discrepancy registry | leakage evidence |
| Relationship | **provides input** to 1.7 | **consumes** the output of 1.6 |

`[OWNER-LOCKED]` STEP 1.6 **forbids** any statement of the form *"this column causes leakage"*,
*"this column is safe"*, *"this column sees the future"*. An observation such as *"this column has
positive values"* is a **description**; the sentence *"positive values mean it sees the future, so
it leaks"* is a **leakage conclusion** and belongs to STEP 1.7.

`[OBSERVED]` DEC-030 places the leakage investigation gate in **PHASE 3**; `[CHƯA CHỐT]` entry 1
places the leakage warning threshold in **PHASE 2**. STEP 1.6 touches neither.

---

## 16. Provenance

### 16.1. Ten mandatory fields for **each inventory row**

```
table · column · classification · evidence_level · consistency_status ·
dictionary_quote · raw_evidence · external_source · semantic_conclusion · unresolved_note
```

| Field | Constraint |
|---|---|
| `classification` | exactly one of the five labels of §4 |
| `evidence_level` | exactly one of the four levels of §5; mandatory for group A, B, C columns |
| `consistency_status` | exactly one of the four statuses of §6; mandatory for group A, B, C columns |
| `dictionary_quote` | **verbatim**; mandatory for DIRECT and SUPPORTED |
| `raw_evidence` | concrete numbers, labelled `REUSED` or `NEW` per §9.3 |
| `external_source` | empty if unused; if used, must have source, URL, access date, purpose |
| `semantic_conclusion` | a semantic statement, or `UNRESOLVED` |
| `unresolved_note` | mandatory when the level is `UNRESOLVED` or the status is `CONFLICT` |

`[OWNER-LOCKED]` **Forbidden** to have a `semantic_conclusion` that cannot be traced to a source.

### 16.2. Artifact-level provenance

SHA-256 of each raw file · SHA-256 of the script · SHA-256 of the common module · SHA-256 of the
dictionary · Python, pandas, numpy, matplotlib versions · `BUILD_DATE` · `raw_integrity` · label
`DESCRIPTIVE ONLY — NON-PARAMETER` · input and output manifest · deterministic-build metadata.

---

## 17. Determinism

| Factor | Handling |
|---|---|
| `BUILD_DATE` | constant `"2026-09-28"`, the clock is **never** read |
| Clock, host, PID, absolute paths | **never** appear in products |
| Loops | `sorted()` for every loop over column names, table names, categories |
| Key sets | `pd.Index`, **not** a Python `set` |
| JSON | `sort_keys=True`, `allow_nan=False`, no numpy scalars |
| PNG | `metadata={"Software": None}` |
| Peak RSS | printed to stdout only, **not** in evidence, **not** an acceptance criterion |

**Protocol:** 3 builds, `PYTHONHASHSEED` `0 → 1 → 0`, **byte** comparison of the report, the evidence
and every figure.

`[OWNER-LOCKED]` `scripts/khao_sat_chung.py` is **FROZEN**. 0 changed lines, 0 added helpers, SHA
unchanged. Reason: the committed evidence of STEP 1.3, 1.4 and 1.5 all record
`module_chung_sha256`; modifying the module would make the products of three closed STEPs **no
longer reproducible**. If a change turns out to be mandatory → **HARD STOP + report to the Owner**.

`[OWNER-LOCKED]` **Forbidden to modify the common contract** just to serve STEP 1.6.

---

## 18. Validation framework

`[OWNER-LOCKED]` The contract locks only the **framework**; the concrete number of gates is proposed
by the plan and approved by the Owner.

| Layer | Content |
|---|---|
| **L1** | raw data integrity, before and after the build |
| **L2** | source and schema integrity: the 8 raw files match `RAW_FILE_SPECS`; **219** descriptions in the dictionary |
| **L3** | invariants of the semantic inventory — see 18.1 |
| **L4** | safety of documents, evidence, scope, AST, provenance — see 18.2 |

### 18.1. Mandatory L3 invariants

| # | Invariant |
|---|---|
| 1 | Inventory coverage **219 / 219** |
| 2 | Each column has **exactly one** classification |
| 3 | Each group A, B, C column has **exactly one** evidence level |
| 4 | Each group A, B, C column has **exactly one** consistency status |
| 5 | **The two axes are independent** — see 18.3 |
| 6 | **No** evidence level is lowered because of a discrepancy |
| 7 | **Nowhere** is a winner picked between raw data and the dictionary |
| 8 | **No** external documentation is used to assert DIRECT |
| 9 | **All six** known discrepancies D1–D6 are in the registry |
| 10 | Each discrepancy has all **five fields** of §12.1 |
| 11 | Each DIRECT and SUPPORTED entry has a **verbatim quote** |
| 12 | Each UNRESOLVED entry records **what evidence is missing** |
| 13 | Every `REUSED` number traces to an evidence file, commit and JSON key |
| 14 | Every reused number **matches** the value in the committed evidence |

### 18.2. Mandatory L4 invariants

**0** differences between two columns · **0** conversions to absolute calendar dates · **0** leakage
conclusions · **0** aggregations to a higher grain · **0** handling of `365243` · **0** imports of
forbidden modules · **0** calls reading the clock, host or directory · **0** absolute paths in
products · all 10 provenance fields on every inventory row · the report contains an explicit
prohibition statement for each kind of operation · the report states the STEP 1.6 / 1.7 boundary
explicitly.

### 18.3. How to check **independence of the two axes** — `[OWNER-LOCKED]` OD-18

`[OWNER-LOCKED]` **Forbidden to hard-code that a `DIRECT + CONFLICT` combination must exist.** If the
data have no discrepancy, the absence of that combination is **correct**, not an error.

Gates must check **conditions**, not expected results:

| # | What must be checked |
|---|---|
| 1 | **If** a discrepancy really exists in a column, **then** that column's `consistency_status` must reflect it — `CONFLICT` or `PARTIALLY_CONSISTENT`, **never** `CONSISTENT` |
| 2 | That column's `evidence_level` must **not** be lower than the level justified by **the quality of the dictionary statement alone** |
| 3 | No functional relationship exists between the two axes across the whole inventory — i.e. neither axis **can be derived** from the other |

`[OWNER-LOCKED]` Traceability — Owner decision 2026-09-28: item 3 is enforced through the three-layer
independence framework of the execution plan §8.3. Structural checks of the documents and
implementation checks of the code are the evidence; a result-level cross-tab of the two axes is a
diagnostic only, never proof. This note records that decision; it does not change items 1–3.

### 18.4. Three mandatory principles for every Layer 4 gate

| # | Principle |
|---|---|
| 1 | **Normalize whitespace before comparing strings.** Markdown wraps lines freely; a raw string search raises false alarms |
| 2 | **A checker must not match its own prohibition sentence.** The boundary statement contains exactly the words being scanned for; extract it into a constant shared by render and validate, and exclude it from the scan region |
| 3 | **Count function calls with AST, not by string counting.** The gate's own counting expression matches itself if `src.count(...)` is used |

`[CONSEQUENCE]` These three principles come from **eleven** checker false alarms in this project,
most recently three gates of STEP 1.5. Each time, the documents and data were correct; the checker
was wrong.

### 18.5. AST is a safety net, not evidence

`[OWNER-LOCKED]` Every AST finding must be assessed along **six dimensions**: `grain` · `column
source` · `intent` · `purpose` · `output_purpose` · `column provenance`. A call to `.max()`, `.min()`
or `.groupby()` is **not** by itself a violation.

---

## 19. Hard stop

`[OWNER-LOCKED]` Stop immediately and report to the Owner if any of the following occurs:

| # | Condition | # | Condition |
|---|---|---|---|
| 1 | raw data integrity fails | 10 | aggregation to a higher grain appears |
| 2 | schema or source mismatch | 11 | **an evidence level is lowered because of a discrepancy** |
| 3 | the common contract must be modified | 12 | **a winner is picked between raw data and the dictionary** |
| 4 | source-of-truth outside scope must be modified | 13 | **external documentation is used as DIRECT** |
| 5 | a new DEC is needed | 14 | **a discrepancy is removed or hidden** |
| 6 | `[CHƯA CHỐT]` is self-filled | 15 | `scripts/khao_sat_chung.py` must be modified |
| 7 | determinism fails | 16 | an evidence level is raised without new grounds |
| 8 | feature engineering appears | 17 | **a validator reports an error and it is not yet known whether the fault lies in the validator or in the artifact** |
| 9 | a leakage conclusion, a two-column subtraction, or an absolute-date conversion appears | | |

`[CONSEQUENCE]` Condition 17 is the project's most expensive lesson: eleven times the checker was
wrong, never once the documents. **Investigate first, fix second.** Do not edit documents to please
the checker.

---

## 20. Expected outputs — `[OWNER-LOCKED]` OD-11

| # | File | Note |
|---|---|---|
| 1 | `scripts/temporal_semantics.py` | `build` / `validate` modes, `--out-dir` argument |
| 2 | `docs/05-temporal-semantics.md` | report |
| 3 | `docs/evidence/05-temporal-semantics/evidence.json` | evidence |
| 4 | `docs/evidence/05-temporal-semantics/figures/` | figure |

`[OWNER-LOCKED]` Owner decision 2026-09-28: these English names replace the draft names
`scripts/khao_sat_thoi_gian.py`, `docs/05-ngu-nghia-thoi-gian.md` and
`docs/evidence/05-ngu-nghia-thoi-gian/`.

`[OWNER-LOCKED]` `README.md` and `nhat-ky-thuc-thi.md` are edited **only in the bookkeeping step**,
and **only with Owner permission**.

### 20.1. Figure — `[OWNER-LOCKED]` OD-12

`[OWNER-LOCKED]` Target **1 figure**: `01-days-value-range.png` (draft name
`01-mien-gia-tri-days.png`, replaced by Owner decision 2026-09-28).

`[OWNER-LOCKED]` The plan **may reduce this to 0** if it demonstrates that the tables are fully
sufficient. **Forbidden** to create a figure only to meet a count.

`[OBSERVED]` Why exactly this figure: **17** raw columns whose names start with `DAYS_` span roughly
**−42,060** to **+365,243**. Tables give exact numbers but do not show the **relative spread** between column
groups. Two other figure candidates were rejected because tables convey them better:
`MONTHS_BALANCE` across three tables — the question is range and boundary values, not distribution
shape; `365243` — only a few columns, and a frequency table is sufficient and more precise.

`[OWNER-LOCKED]` Decision 2 of 2026-09-29. 17 is the independently verified number of raw columns whose
names start with `DAYS_`. An earlier version of the sentence above said "more than 20 `DAYS_*`
columns"; that was an inaccurate planning observation, not supported by a measurement. The figure
scope does not change.

`[OWNER-LOCKED]` **Prefer tables over figures.** STEP 1.6 is classification and quotation work.

---

## 21. Definition of Done

| # | Criterion |
|---|---|
| 1 | Inventory covers **219 / 219** descriptions |
| 2 | Each column has **exactly one** of the five labels |
| 3 | Each group A, B, C column has **exactly one** evidence level and **exactly one** consistency status |
| 4 | The four variables of §4.2 are examined individually, with the basis for the assigned label recorded |
| 5 | **0** evidence levels lowered because of a discrepancy; **0** winners picked between the two sources |
| 6 | `MONTHS_BALANCE`: all **9 checks × 3 tables**, compared with **each table's own description** |
| 7 | `365243`: all **6 operations**, every table and every column scanned, status still `[CHƯA XÁC ĐỊNH]` |
| 8 | The registry has **all of D1–D6**, each with 5 fields; any new discrepancy also has 5 fields |
| 9 | Every inventory row has all **10** provenance fields |
| 10 | Every number clearly distinguishes **REUSED COMMITTED EVIDENCE** and **NEW STEP 1.6 MEASUREMENT** |
| 11 | `scripts/khao_sat_chung.py` has **0 changed lines**, SHA matches the version in `e851ba7` |
| 12 | `BUILD_DATE = 2026-09-28` is an explicit constant, **0** clock calls |
| 13 | Determinism: 3 builds `PYTHONHASHSEED` `0 → 1 → 0`, every product byte-identical |
| 14 | **0** leakage conclusions; the report states the boundary with STEP 1.7 |
| 15 | **0** operations from the §14 forbidden list |
| 16 | `DEC = 48` · `DEC-049+ = 0` · `[CHƯA CHỐT] = 8` · source-of-truth **0** changes |
| 17 | Common contract **0** changes |
| 18 | The two PHASE 4 proposal files remain **untracked** and untouched |

---

## 22. Governance and Owner gates

### 22.1. Mandatory sequence — `[OWNER-LOCKED]` OD-13

```
Execution Contract  →  Owner Review  →  ck plan  →  Owner Review  →  ck cook
```

`[OWNER-LOCKED]` **Do not merge steps.** Do not advance on your own. Each arrow is a stop.

### 22.2. Commits — `[OWNER-LOCKED]` OD-16

STEP 1.6 will have **one technical commit**, followed by **one separate bookkeeping commit**. **Do
not amend** the technical commit. **Do not push** unless the Owner requests it.

### 22.3. Governance

`[OWNER-LOCKED]` **Do not create DEC-049+.** STEP 1.6-specific decisions are recorded in this
contract, in the plan and in the report — **not** in the decision log. A DEC is created only for a
genuinely **project-wide** governance decision that belongs in the decision log, and that is the
Owner's call.

`[OWNER-LOCKED]` **Do not self-fill `[CHƯA CHỐT]`.** The 8 entries stay as they are.

### 22.4. No over-engineering

`[OWNER-LOCKED]` STEP 1.6 is a **semantic investigation**. This contract **must not** turn into a
full EDA framework, modelling framework, leakage framework or feature framework.

The right goal is five things, no more:

```
SEMANTIC INVENTORY + EVIDENCE + CONSISTENCY + DISCREPANCY REGISTRY + PROVENANCE
```

---

## 23. Status

`[OWNER-LOCKED]` Approved by the Owner (review Q1–Q8). The execution plan and this English migration
were approved on 2026-09-28. The post-cook Owner decisions of 2026-09-29 are recorded in Document
control.

| Item | Status |
|---|---|
| Technical execution | **completed** — `scripts/temporal_semantics.py`, `docs/05-temporal-semantics.md`, `docs/evidence/05-temporal-semantics/evidence.json`, `docs/evidence/05-temporal-semantics/figures/01-days-value-range.png` |
| Validation | **completed** — 57 gates: 55 PASS, 0 FAIL, 2 NOT_APPLICABLE; mutation tests 14/14; 3 deterministic builds byte-identical; raw integrity 8/8 |
| Owner acceptance | **completed** on 2026-09-29 |
| Technical commit | pending Owner approval |
| Push | not pushed |
| STEP 1.7 | **not started**; no auto-chain |
