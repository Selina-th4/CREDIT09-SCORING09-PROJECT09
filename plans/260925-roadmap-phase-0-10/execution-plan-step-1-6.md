# STEP 1.6 Execution Plan — Temporal Semantics

**Status:** execution complete — technical execution and validation completed, accepted by the Owner on 2026-09-29 · technical commit pending Owner approval · STEP 1.7 not started
**Execution contract:** [`execution-contract-step-1-6.md`](execution-contract-step-1-6.md) — **`[OWNER-LOCKED]`**, approved Q1–Q8
**`BUILD_DATE`:** `2026-09-28` — taken from the contract, not self-filled, the clock is never read
**Baseline (at drafting):** `HEAD = 9630429` · `origin/main = 7a18a6f` · DEC 48 · `DEC-049+` 0 · `[CHƯA CHỐT]` 8
**Order:** `1.3` `1.4` `1.5` **closed** → `1.6` → `1.7` → `1.8`. No auto-chain to 1.7.

---

## Document control

| Item | Value |
|---|---|
| Language | English — project convention from STEP 1.6 onward, Owner decision 2026-09-28. A documentation convention, **not** a DEC entry: DEC stays 48 |
| Migrated from | Vietnamese draft `ke-hoach-thuc-thi-step-1-6.md`, 610 lines, SHA-256 `1d39bee26445175e2cd70d8c84abf608610fd4ba0e71f422b800818f2ea8cf4a`, never committed |
| Migration rule | Language and documentation migration only. No decision, threshold, semantic interpretation, evidence rule or consistency rule was added or changed by the migration. The only content changes are Owner decisions 6–8 of 2026-09-28 and the post-cook Owner decisions of 2026-09-29, both listed below |
| Section numbering | Identical to the Vietnamese draft (§1–§24), so every existing `§` reference stays valid. In the gate tables, `§19-N` means condition N of **this plan's** §19 |
| Observed at migration | `HEAD = origin/main = 9630429` |
| Execution status | Technical execution completed · validation completed (57 gates: 55 PASS, 0 FAIL, 2 NOT_APPLICABLE; mutation tests 14/14; 3 deterministic builds byte-identical; raw integrity 8/8) · Owner acceptance completed on 2026-09-29 · technical commit pending Owner approval · STEP 1.7 has **not** started |

Owner decisions of 2026-09-28, recorded here for traceability:

| # | Decision | Applied in |
|---|---|---|
| 1 | The revised plan is approved at the methodological level; cook is not yet approved | Status line, §24 |
| 2 | Internal execution stages are named EXEC-1 … EXEC-9, never "Phase N"; the project roadmap PHASE 0–11 is not modified | §16 |
| 3 | 57 gates are approved. The two added gates — the result-level cross-tab diagnostic and the `resolution_status` independence check — each have a distinct purpose. No gate may be added only to raise the count | §17 |
| 4 | Repository artifacts from STEP 1.6 onward are written in English; STEP 1.1–1.5 artifacts stay in Vietnamese and are not modified | this document |
| 5 | English artifact names replace the Vietnamese names approved at Q7 | §15, §20 |
| 6 | L4.21: the STEP 1.6 report uses English number formatting. Textual rendering only; the frozen common module is not modified | §17.4 |
| 7 | D3: neutral check wording — the classification procedure is validated, the resulting group is not prescribed | §12 |
| 8 | §19-10 stays the shared hard-stop code of the independence gates; no new hard-stop taxonomy | §17.3, §23 |
| 9 | This English plan and the English contract are the sole repository source-of-truth for STEP 1.6; the Vietnamese drafts stay outside the repository | this document |

Owner decisions of 2026-09-29, post-cook review, recorded here for traceability:

| Decision | Content | Applied in |
|---|---|---|
| 1 | The primary keyword scan stays the contract-compliant 20-token, case-insensitive substring scan (112/219). The historical 146/219 result is kept only as a provenance comparison (23 tokens, whole-word matching); the wording that its rule was "not recorded" is corrected | §7; contract §9.2 |
| 2 | The observed number of raw columns whose names start with `DAYS_` is 17; the earlier "more than 20" wording was an inaccurate planning observation. The figure scope does not change | contract §20.1 |
| 3 | D7 and D8 stay in the existing five-field discrepancy framework: no origin field, no new category, no DEC; they remain `UNRESOLVED` | §12; contract §12 |
| 4 | The 47 building columns stay NOT TEMPORAL; names and name parts are not independent semantic evidence; the operational definition is unchanged | §6; contract §4.3 |
| 5 | "Most observations match" means a match rate strictly above 0.50 of the applicable observations, for row-level checks only | §8.2; contract §6 |
| 6 | The `dictionary_source` field of every inventory row is written without a stray backtick. Formatting of a provenance field only: raw dictionary, encoding, descriptions, classification and evidence semantics are unchanged | implementation |
| 7 | For a row-level check, an applicable observation is a non-missing observation; `match_rate` = matching applicable observations / applicable observations; missing values are not semantic mismatches; row-level checks only | §8.2; contract §6 |

The Owner review of 2026-09-28 cited gate IDs from before the revision. Mapping to current IDs:

| ID in the Owner review | Current ID | Review section |
|---|---|---|
| L3.12, L3.13 — functional-mapping test on the data | L3.12 (layer A), L3.13 (layer B), L3.14 (layer C, `DIAG`) | IV, VII |
| L3.14 — a discrepancy must be reflected | L3.15, content unchanged | V |
| L3.15 — `evidence_level = f(evidence_basis_code)` | L3.16, revised to "metadata only" | VI |
| — | L3.17, new | OR-2 |
| L3.16 … L3.27 | L3.18 … L3.29, renumbered +2, content unchanged | — |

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

**Number format.** Numbers in this document use English formatting, e.g. `−42,060`; values are
unchanged. The future **report** also uses English number formatting — gate L4.21, Owner decision 6.

---

## 1. Objective of the STEP

Turn the four questions of contract §1 into an executable, checkable procedure:

| # | Question | Product |
|---|---|---|
| 1 | What is a temporal variable? | the operational definition locked in contract §3, implemented as a classification function |
| 2 | Which variables satisfy it, and in which group? | **219/219 inventory** with exactly one label per column |
| 3 | What does each variable measure, against which reference point, in which unit? | two independent axes for each group A, B, C column |
| 4 | Are the data consistent with the description? | consistency status + **discrepancy registry** |

`[OWNER-LOCKED]` STEP 1.6 is a **semantic investigation**. No distribution EDA, no modelling
framework, no leakage framework, no feature framework.

## 2. Prerequisites

| # | Condition | Status |
|---|---|---|
| 1 | STEP 1.3, 1.4, 1.5 closed | `0cb5627` · `18e5436` · `e851ba7` — **closed** |
| 2 | STEP 1.6 execution contract approved by the Owner | approved Q1–Q8 |
| 3 | `scripts/khao_sat_chung.py` is still the frozen version | SHA matches the version in `e851ba7` |
| 4 | Raw data integrity | 8/8 SHA-256 |
| 5 | Governance | DEC 48 · `DEC-049+` 0 · `[CHƯA CHỐT]` 8 |

## 3. Input sources

| Source | Content used | Role |
|---|---|---|
| `data/raw/*.csv` — 8 files | header, schema, value ranges, frequencies | **observed fact** |
| `docs/tu-dien-du-lieu.md` | **219 official descriptions**, verbatim | **published semantics** |
| `src/loading.py` | `RAW_FILE_SPECS`, `DICTIONARY_PHANTOM_COLUMNS` | source metadata |
| `src/config.py` | `ID_COLUMN`, `TARGET_COLUMN`, `APPLICATION_TABLE` | constants |
| `docs/evidence/01…04/evidence.json` | committed structural measurements | reused per §9 |

## 4. Source roles — no winner/loser ranking

`[OWNER-LOCKED]` Contract §7. Raw data are authoritative for **observed fact**; the official
dictionary is authoritative for the **published semantic description**. The two sources answer two
different questions.

`[OWNER-LOCKED]` **Detecting a discrepancy does not mean resolving it.** When the two sources differ,
the mandatory procedure is: record the observed fact → record the published description verbatim →
set `consistency_status` to reflect the degree of mismatch → assess `evidence_level`
**independently** → if evidence is insufficient, keep `UNRESOLVED`. **Forbidden** to infer which side
is more correct.

## 5. Classification procedure — three rounds

| Round | Action | Input | Output |
|---|---|---|---|
| **V1** | Read and quote **verbatim** the official description of each column | 219 descriptions | `dictionary_quote` |
| **V2** | Apply the contract §3 **operational definition** → assign **exactly one** of the five labels | `dictionary_quote` | `classification` |
| **V3** | For group A, B, C columns: assign **one** evidence level and **one** consistency status | `dictionary_quote` + structural evidence | `evidence_level`, `consistency_status` |

`[CONSEQUENCE]` V2 reads only the descriptions and does **not** look at the data. V3 is the first
round that brings data in, and only for the **second axis**. Separating the rounds this way directly
implements the two-axis independence requirement.

`[OWNER-LOCKED]` **Forbidden** to use column names, prefixes, suffixes, keyword search or data
patterns as the operational definition.

## 6. Inventory 219/219

`[OWNER-LOCKED]` Scan **all 219 descriptions**. No column is skipped because its name does not look
temporal.

| Label | Meaning | Has the two axes |
|---|---|:-:|
| **A** | TEMPORAL POSITION / RELATIVE TIME | **yes** |
| **B** | DURATION / TEMPORAL LENGTH | **yes** |
| **C** | CALENDAR COMPONENT | **yes** |
| **TEMPORAL-RELATED** | related to instalment sequence or to time, **not directly** representing A/B/C | no |
| **NOT TEMPORAL** | does not satisfy the definition | no |

`[OWNER-LOCKED]` Four variables must be examined individually, with the basis for the assigned label
recorded: `NUM_INSTALMENT_NUMBER` · `NUM_INSTALMENT_VERSION` · `CNT_INSTALMENT_FUTURE` ·
`CNT_INSTALMENT_MATURE_CUM`.

`[OWNER-LOCKED]` Decision 4 of 2026-09-29 — contract §4.3. The 47 building columns of
`application_train` share one description that mentions *"age of building"* without mapping it to
individual columns, so they stay NOT TEMPORAL. Names and name parts (`_AVG`, `_MODE`, `_MEDI`,
`YEARS_BUILD`, any other suffix or name) are not independent semantic evidence. The label means only
that STEP 1.6 lacks sufficient permitted evidence to classify them as primary temporal variables; it
makes no claim that they have no business relationship to time.

## 7. Keyword scan — auxiliary diagnostic only

`[OWNER-LOCKED]` The keyword scan is **not** a classification rule. It runs **after** V2, with exactly
one purpose: to check whether manual classification missed a column that the scan catches.

`[OWNER-LOCKED]` Decision 1 of 2026-09-29 — contract §9.2. The primary scan uses the contract's 20
tokens with case-insensitive substring matching; its result is **112/219**. The historical read-only
survey of 2026-09-28 used 23 tokens (the 20 plus `days`, `months`, `previous`) with case-insensitive
whole-word matching; its result is **146/219**. The historical result is kept only as a provenance
comparison and is recomputed from the same descriptions at build time. The two results come from two
differently defined auxiliary scans; neither is treated as universally correct. Both scans match
`APARTMENTS_AVG` and `YEARS_BUILD_AVG` (the housing descriptions contain *"age of building"*) and
**`TARGET`** (its description contains *"late payment more than X days"*).

`[CONSEQUENCE]` The scan outputs **two difference lists**, written to the evidence for the Owner to
read: columns the scan catches but V2 places outside A/B/C · columns V2 places in A/B/C but the scan
does not catch. Both lists are **signals to re-read**, not orders to change the classification.

## 8. The two axes — implementation

### 8.1. Axis 1 — evidence level

`[OWNER-LOCKED]` Evaluates only the **quality of the semantic statement and its source**. Does not
look at the data.

`[OR-1 — REVISED 2026-09-28]` The Owner keeps the proposed field `evidence_basis_code`, but
**rejects** turning it into a decision function. The Owner's instruction, recorded as given:

| Forbidden | Allowed |
|---|---|
| `evidence_basis_code → evidence_level` as a **mandatory mapping** | `evidence_basis_code` is **metadata describing the evidence basis**, for provenance and audit |
| Hard-locking a table that maps four codes to four levels | `evidence_level` is assessed from **all valid evidence** per contract §5, not derived from a single field |
| `DICT_SILENT` automatically meaning `INFERRED` | `DICT_SILENT` **may** lead to `UNRESOLVED` if no other valid evidence supports it |

`[OWNER-LOCKED]` This is an **ontology the contract has not locked**. The plan does **not** lock a
four-code mapping table. If the field is kept in the schema, it is **one of several pieces of
evidence** the executor reads to assign `evidence_level`, **not** a formula for computing
`evidence_level`.

`[CONSEQUENCE]` The requirement *"the evidence level must not be lowered because the data diverge"*
is **not** implemented by forcing `evidence_level = f(evidence_basis_code)`. It is protected by
**three separate independence layers** in §8.3: a structural check of the documents, an
implementation check of the source code, and a result-level diagnostic — not by a function between
two data fields.

### 8.2. Axis 2 — consistency status

`[OWNER-LOCKED]` Evaluates only the relationship between the **observed data** and the **published
description**.

| Status | Assignment condition |
|---|---|
| `CONSISTENT` | every characteristic checked lies within what the description allows |
| `PARTIALLY_CONSISTENT` | an **identifiable subset** does not match; the subset must be counted |
| `CONFLICT` | at least one characteristic **directly contradicts** the description |
| `NOT_TESTABLE` | the description makes **no** statement testable against raw data |

`[OWNER-LOCKED]` Decision 5 of 2026-09-29 — contract §6. For a row-level check with at least one
applicable observation that does not match: `match_rate > 0.50` gives `PARTIALLY_CONSISTENT`, and
`match_rate <= 0.50` gives `CONFLICT`. When every applicable observation matches, the status is
`CONSISTENT`. The rule is evaluated from measured evidence, with no outcome fixed in advance, and is
not applied to checks whose evidence is defined at column or table level.

`[OWNER-LOCKED]` Decision 7 of 2026-09-29 — contract §6. For a row-level check, an applicable
observation is a non-missing observation of the variable being evaluated, and
`match_rate` = matching applicable observations / applicable observations. Missing values are not
semantic mismatches: they enter neither the numerator nor the denominator. Column- and table-level
checks keep their explicitly defined evidence scope and get no `match_rate`.

`[PROPOSED]` Implementation detail: the evidence records the measured `match_rate` of each row-level
check.

`[OWNER-LOCKED]` **Forbidden:** any functional mapping between the two axes, in either direction.

### 8.3. Two-axis independence framework — three layers — `[OWNER-LOCKED]` added 2026-09-28

`[OWNER-LOCKED]` STEP 1.6 checks two-axis independence in **three layers**; no layer on its own is
sufficient evidence:

| Layer | Name | What it checks | Mathematical evidence? |
|---|---|---|:-:|
| **A** | STRUCTURAL INDEPENDENCE | The classification schema — contract, plan, documents — contains **no** statement defining `consistency → evidence` or `evidence → consistency` | yes — text check |
| **B** | IMPLEMENTATION INDEPENDENCE | Source code does **not** compute `evidence_level` from `consistency_status`, and does **not** compute `consistency_status` from `evidence_level` | yes — AST check of source code |
| **C** | RESULT-LEVEL DIAGNOSTIC | Cross-tab `evidence_level × consistency_status` on the actual inventory, for **observation** | **no** — diagnostic only |

`[OWNER-LOCKED]` Layer C **may be produced** to observe the actual data, but interpreting it as
independence evidence is **forbidden**:

| Forbidden interpretation | Why it is wrong |
|---|---|
| Cross-tab with many combinations → "proves" the axes are independent | An observed distribution does not prove that the classification logic imposes no function; it may be coincidence |
| Cross-tab with a single combination → "proves" the axes depend on each other | A small inventory or low-diversity data also produce this, without any functional relationship |

`[CONSEQUENCE]` Real independence evidence comes from **layers A and B** — the documents do not write
a mapping, and the code does not compute one. Layer C is only a **snapshot** of one run, used to spot
suspicious anomalies, **not** to draw conclusions.

## 9. Evidence reuse — HYBRID

`[OWNER-LOCKED]` A number is marked **`REUSED COMMITTED EVIDENCE`** if and only if **all four** hold:
same operational definition · same population · same computation · provenance sufficient to check
and reproduce. Otherwise it must be **`NEW STEP 1.6 MEASUREMENT`**.

`[OWNER-LOCKED]` **Forbidden** to use the word *"reuse"* to hide a change of definition, population
or computation. **Forbidden** to use old evidence in place of a check the contract requires.
**Forbidden** to re-measure only to reproduce an old number.

`[PROPOSED]` Each reused number records three trace fields: `evidence_file` · `commit` · `json_key`.
The validator **re-reads that very file** and compares the value — see gate L3.23.

`[PROPOSED]` Expected allocation; the final call is made at execution time by checking the four
conditions:

| Data group | Expected |
|---|---|
| Value range, min, max, number of distinct values of the `DAYS_*` and `MONTHS_BALANCE` columns | mostly **REUSED** from STEP 1.2–1.5 evidence |
| Frequency of a **specific value** such as `365243`, `0`, `−1` across every table and column | **NEW** — no STEP measured it comprehensively |
| Coverage by month value | **REUSED** where available, **NEW** for the rest |
| Sequence structure and gaps | **REUSED** for POS and CARD; **NEW** for `bureau_balance` |

## 10. `MONTHS_BALANCE` — case study

`[OWNER-LOCKED]` Nine checks × three tables = **27 result cells**, none missing. Three tables:
`bureau_balance` · `POS_CASH_balance` · `credit_card_balance`. **Merging is forbidden.**

| # | Check |
|---|---|
| 1 | observed value range |
| 2 | min and max |
| 3 | number of distinct values |
| 4 | continuity of the range |
| 5 | boundary values and their frequencies |
| 6 | frequency of **value 0** and **value −1**, reported separately |
| 7 | coverage by month — number of rows at each month value |
| 8 | sequence structure and gaps per parent key, declaring `purpose = structural` |
| 9 | comparison with **that table's own official description**, verbatim |

`[OWNER-LOCKED]` Presented as **tables**, no figure. Forbidden to create features, time windows,
slices, or absolute dates. If not certain enough, keep `UNRESOLVED`.

## 11. Investigating `365243`

`[OWNER-LOCKED]` Six operations; the status stays **`[CHƯA XÁC ĐỊNH]`**:

| # | Operation | Note |
|---|---|---|
| 1 | frequency of occurrence | |
| 2 | share of the rows of the table containing it | |
| 3 | list of **tables and columns** containing it | scan **every table, every column**, not limited to `DAYS_*` |
| 4 | whether it is the boundary or the max of the column containing it | |
| 5 | whether the rows containing it share any common structural characteristic | |
| 6 | comparison with the official description of the column containing it | |

`[OWNER-LOCKED]` **Forbidden** to call it a sentinel, encoded missing, special missing value or
error. **Forbidden** to decide preprocessing. Presented as **tables**, no figure.

## 12. Discrepancy registry D1–D6

`[OWNER-LOCKED]` Five fields per entry: `observed_fact` · `dictionary_claim` · `evidence` ·
`consistency_status` · `resolution_status`.

| Code | Discrepancy | How STEP 1.6 checks it |
|---|---|---|
| **D1** | `MONTHS_BALANCE` has 0 in `bureau_balance` but not in POS and CARD; the description explaining value 0 sits in `POS_CASH_balance` | §10 checks 6 and 9, three tables |
| **D2** | `DAYS_CREDIT_UPDATE` has positive values although the description says *before* | value range + verbatim quote |
| **D3** | `DAYS_CREDIT_ENDDATE` has a large positive range, consistent with *remaining duration* | value range + check whether the variable is classified into Group A or Group B according to the operational definition |
| **D4** | `DAYS_ENTRY_PAYMENT` has a range much earlier than `DAYS_INSTALMENT` despite the same description | **compare the two separately described ranges**, never compute a difference |
| **D5** | extreme lower bound of about −42,060 days in many `bureau` columns | value range + comparison with the description |
| **D6** | not yet permitted to conclude that **all** `DAYS_*` columns of `application_train` use **exactly one** reference point | compare the **reference points named** in each verbatim quote |

`[OWNER-LOCKED]` **A discrepancy does not have to be resolved.** A valid outcome is
`evidence_level = DIRECT` · `consistency_status = CONFLICT` · `resolution_status = UNRESOLVED`.
**Forbidden** to self-resolve through business guesswork, naming conventions, keywords, external
documentation without sufficient authority, or assumptions without evidence.

`[OR-2 — APPROVED]` `resolution_status` takes exactly one of three values: `RESOLVED` ·
`PARTIALLY_RESOLVED` · `UNRESOLVED`.

`[OWNER-LOCKED]` **`resolution_status` is independent of `consistency_status`.** The combination
`CONFLICT` + `UNRESOLVED` is **valid and common**: the data contradict the description, and there is
not yet enough evidence to say which side is right. **Forbidden** to use `resolution_status` to
**replace** `consistency_status` — the two fields answer two different questions: one asks *"do the
data match the description?"*, the other asks *"does the discrepancy have an answer yet?"*.

`[OR-3 — APPROVED WITH REVISION]` **Do not hard-code `D6 → NOT_TESTABLE`.** Instead, the procedure
is:

| Step | Action |
|---|---|
| 1 | Assess the reference point from the **semantic statement** published by the authoritative source — that is, read each verbatim quote of the `DAYS_*` columns |
| 2 | **If** the source does not provide enough information to determine whether the columns use the **same** or **different** reference points, **then** `consistency_status = NOT_TESTABLE` **and** `resolution_status = UNRESOLVED` |
| 3 | **If** the source provides enough information, assess it per step 1 and record the actual result — which may be `CONSISTENT`, `PARTIALLY_CONSISTENT`, or `CONFLICT` |

`[OWNER-LOCKED]` **`NOT_TESTABLE` must be the result of insufficient evidence, not an assumption
locked in before the data are read.** D6 will be assessed with exactly the three steps above during
execution; the plan does **not** lock the result of D6 in advance.

`[OWNER-LOCKED]` Decision 3 of 2026-09-29 — contract §12. Discrepancies found during execution (D7 and
D8 in the first cook) are recorded in this same five-field framework. No origin field, no new
category and no DEC is introduced; evidence level, consistency status and resolution status stay
separate, and D7 and D8 remain `UNRESOLVED`.

## 13. External documentation escalation

`[OWNER-LOCKED]` **Not opened from the start.** Opened only per specific discrepancy, when the three
in-project sources are not enough.

| Step | Condition |
|---|---|
| 1 | A registry discrepancy is in the `UNRESOLVED` state |
| 2 | Already exhausted: official dictionary · raw observation · committed evidence |
| 3 | Record **what evidence is missing** that forces opening an external source |
| 4 | Record `source` · `URL` · `access_date` · `purpose` |
| 5 | Level ceiling: supports only up to `SUPPORTED` or `INFERRED` |

`[OWNER-LOCKED]` **Forbidden** to use an external source to assert `DIRECT`, to override the
dictionary, or to turn `UNRESOLVED` into `DIRECT`.

## 14. Provenance schema

### 14.1. Each inventory row — 10 mandatory fields, plus 1 optional metadata field

```
table · column · classification · evidence_level · consistency_status ·
dictionary_quote · raw_evidence · external_source · semantic_conclusion · unresolved_note
[+ evidence_basis_code — optional, metadata only, see §8.1 OR-1 REVISED]
```

| Field | Testable constraint |
|---|---|
| `classification` | exactly one of the five labels |
| `evidence_level` | mandatory for A, B, C; **empty** for the other two labels; assessed from **all valid evidence**, not derived from a single field |
| `consistency_status` | mandatory for A, B, C; **empty** for the other two labels |
| `dictionary_quote` | a **verbatim substring** of the dictionary description; mandatory for `DIRECT` and `SUPPORTED` |
| `raw_evidence` | concrete numbers, labelled `REUSED` or `NEW` |
| `external_source` | empty, or all four components of §13 |
| `semantic_conclusion` | a semantic statement, or `UNRESOLVED` |
| `unresolved_note` | mandatory when the level is `UNRESOLVED` or the status is `CONFLICT` |
| `evidence_basis_code` *(optional)* | `[OR-1 — REVISED]` **metadata describing the evidence basis**, for provenance/audit; **forbidden** as a decision function for `evidence_level`; two rows with the same code may have different `evidence_level` — see gate L3.16 |

### 14.2. Artifact level

SHA-256 of the 8 raw files · SHA-256 of the script · SHA-256 of the common module · SHA-256 of the
dictionary · Python, pandas, numpy, matplotlib versions · `BUILD_DATE` · `raw_integrity` · label
`DESCRIPTIVE ONLY — NON-PARAMETER` · input and output manifest.

## 15. Outputs

| # | File | Note |
|---|---|---|
| 1 | `scripts/temporal_semantics.py` | `build` / `validate` modes, `--out-dir` argument |
| 2 | `docs/05-temporal-semantics.md` | report |
| 3 | `docs/evidence/05-temporal-semantics/evidence.json` | evidence |
| 4 | `docs/evidence/05-temporal-semantics/figures/01-days-value-range.png` | **exactly 1 figure** |

`[OWNER-LOCKED]` The names approved at Q7 were replaced by these English names by Owner decision
2026-09-28. **Not changed during cook.**

`[OWNER-LOCKED]` **Figure = 1.** `MONTHS_BALANCE` and `365243` are presented through tables,
evidence, the discrepancy registry and prose. Changing the figure count must be submitted to the
Owner **before** cook.

## 16. Execution sequence — 9 stages EXEC-1…EXEC-9

`[OWNER-LOCKED]` The draft's internal stages ("Pha 0–8") are renamed **EXEC-N** so they cannot be
confused with the project roadmap `PHASE 0–11`. These are nine internal stages of STEP 1.6 only,
**not** roadmap PHASEs. Approved by the Owner on 2026-09-28.

| Stage | Content | Gates |
|---|---|---|
| **EXEC-1** | `verify_raw_data()` pre-check · `git status` · confirm the baseline · confirm the SHA of `khao_sat_chung.py` matches the version in `e851ba7` | L1.1 |
| **EXEC-2** | Load the **219 descriptions** from the dictionary · load header and schema of the 8 raw files · two-way reconciliation | L2.1–L2.6 |
| **EXEC-3** | **Rounds V1 and V2** — verbatim quotes, labels for **all 219 columns**; the 4 variables of §6 examined individually | L3.1, L3.2, L3.6 |
| **EXEC-4** | **Auxiliary keyword scan** — produce the two difference lists, **no** classification change | L4.16 |
| **EXEC-5** | **Round V3** — assign the two axes to group A, B, C columns; collect structural evidence, label `REUSED` and `NEW` | L3.3–L3.5, L3.7–L3.11, L3.22–L3.26 |
| **EXEC-6** | `MONTHS_BALANCE` case study — 27 cells; `365243` — 6 operations | L3.27–L3.29 |
| **EXEC-7** | **Discrepancy registry** — D1–D6 and any new discrepancy | L3.18–L3.21 |
| **EXEC-8** | 1 figure · render the report · **three-layer A/B/C independence check** · Layer 4 · determinism 3 builds · raw post-check | L3.12–L3.17, L4.1–L4.21 |
| **EXEC-9** | Bookkeeping + checkpoint commit — **only with Owner permission** | — |

`[CONSEQUENCE]` **EXEC-3 reads only descriptions, not data.** EXEC-5 is the first stage to bring data
in, and only for the second axis. Separating the two stages directly implements **layer B**
(implementation independence, §8.3) in the execution flow — not only as a final check.

## 17. Validation matrix — **57 gate definitions, 57 executions**

`[PROPOSED]` The plan **deliberately has no gate that runs inside a loop**, so the number of
definitions equals the number of executions. This proactively fixes an ambiguity from STEP 1.4 and
1.5, where 4 gates ran twice and produced two different counts.

`[OWNER-LOCKED]` **Change from the previous version: 55 to 57 — exactly 2 more, for stated reasons,
not to make the count look good.** The Owner review, sections IV/VI/VII, required separating
"diagnostic" from "real independence evidence" into layers A/B/C (§8.3), and a separate check of the
independence of `resolution_status` from `consistency_status` (OR-2 approved). The four old
independence gates (L3.12–L3.15) became six new gates (L3.12–L3.17): no gate was removed, no gate was
added only to raise the count. All 29 L3 gates were reviewed for duplicate assertions — none found;
each gate checks a different aspect of the inventory. The Owner approved 57 gates on 2026-09-28.

| Layer | Gates | Dominant gate types |
|---|---:|---|
| L1 | 1 | INV |
| L2 | 6 | INV |
| L3 | 29 | SEM · PROV · INDEP |
| L4 | 21 | OUT · INV · PROV |
| **Total** | **57** | |

**Six gate types**, per the Owner's classification requirement — `DIAG` is added versus the previous
version, separated from `INDEP` exactly as review section IV instructs (*"change the classification
to DIAGNOSTIC"*):

| Code | Type | What it checks | Gates |
|---|---|---|---:|
| **INV** | invariant | arithmetic and structural invariants | 15 |
| **SEM** | semantic classification | completeness and uniqueness of the semantic classification | 10 |
| **PROV** | provenance | source traceability of every conclusion and every number | 12 |
| **INDEP** | independence | **real independence evidence** — layers A and B of §8.3, plus related checks | 5 |
| **DIAG** | diagnostic | **a diagnostic, not evidence** — layer C of §8.3 | 1 |
| **OUT** | output integrity | integrity of documents, evidence, figure | 14 |

`[OWNER-LOCKED]` Every gate below carries all **nine audit fields** required by Owner review section
X: `ID` · `Type` · `Purpose` · `Input` · `Condition` · `Result states` (the possible result states) ·
`FAIL means` · `Hard-stop` (yes/no, with this plan's §19 condition number) · `Independence from
other gates` (whether the gate depends on another gate's result).

### 17.1. L1 — source integrity

| ID | Type | Purpose | Input | Condition | Result states | FAIL means | Hard-stop | Independence from other gates |
|---|---|---|---|---|---|---|---|---|
| L1.1 | INV | integrity of the 8 raw files, before and after the build | the 8 files `data/raw/*.csv` | 8/8 SHA-256 match `CHECKSUMS.txt` | PASS · FAIL | a file differs in SHA-256 or is missing | Yes (§19-1) | Independent of other gates |

### 17.2. L2 — source and schema

| ID | Type | Purpose | Input | Condition | Result states | FAIL means | Hard-stop | Independence from other gates |
|---|---|---|---|---|---|---|---|---|
| L2.1 | INV | the 8 raw files match `RAW_FILE_SPECS` | header + row count of the 8 raw files | row count, column count and key columns match for all 8 files | PASS · FAIL | a file differs in rows/columns/keys | Yes (§19-2) | Independent of other gates |
| L2.2 | INV | number of descriptions in the dictionary | `docs/tu-dien-du-lieu.md` §7 | exactly 219 descriptions | PASS · FAIL | the count differs from 219 | Yes (§19-2) | Independent of other gates |
| L2.3 | INV | two-way coverage inventory ↔ raw schema | 219-row inventory + headers of the 8 files | every raw-schema column is present in the inventory | PASS · FAIL | a raw-schema column is missing from the inventory | Yes (§19-2) | Depends on L2.2 |
| L2.4 | INV | phantom column `NFLAG_MICRO_CASH` | header of `previous_application.csv` + dictionary | still the known discrepancy from STEP 1.1, not "fixed" | PASS · FAIL | the column is added to the header, or its description is removed | Yes (§19-2) | Independent of other gates |
| L2.5 | INV | the three tables with `MONTHS_BALANCE` | headers of 3 raw files | exactly `bureau_balance`, `POS_CASH_balance`, `credit_card_balance` | PASS · FAIL | one of the three is missing, or the column is present in a fourth table | Yes (§19-2) | Independent of other gates |
| L2.6 | INV | `AMT_RECIVABLE` | header of `credit_card_balance.csv` | the source's spelling without the `E` is kept | PASS · FAIL | the column name is "fixed" to `AMT_RECEIVABLE` | Yes (§19-2) | Independent of other gates |

### 17.3. L3 — semantic inventory invariants, including the three-layer independence framework

| ID | Type | Purpose | Input | Condition | Result states | FAIL means | Hard-stop | Independence from other gates |
|---|---|---|---|---|---|---|---|---|
| L3.1 | SEM | inventory coverage | 219-row inventory | 219/219 columns present exactly once | PASS · FAIL | a column is missing or duplicated in the inventory | No | Independent of other gates |
| L3.2 | SEM | uniqueness of the classification | the `classification` column of every row | each column has exactly one of the five labels of §6 | PASS · FAIL | a column has 0 or ≥2 labels | No | Depends on L3.1 |
| L3.3 | SEM | evidence level for A/B/C | `evidence_level` of each A/B/C row | each A/B/C column has exactly one level | PASS · FAIL | an A/B/C column has no level or ≥2 levels | No | Depends on L3.2 |
| L3.4 | SEM | consistency status for A/B/C | `consistency_status` of each A/B/C row | each A/B/C column has exactly one status | PASS · FAIL | an A/B/C column has no status or ≥2 statuses | No | Depends on L3.2 |
| L3.5 | SEM | labels outside A/B/C leave both axes empty | rows labelled TEMPORAL-RELATED / NOT TEMPORAL | `evidence_level` and `consistency_status` empty | PASS · FAIL | a row outside A/B/C has a value on either axis | No | Depends on L3.2 |
| L3.6 | SEM | the four §6 variables examined individually | the 4 rows `NUM_INSTALMENT_NUMBER`/`VERSION`, `CNT_INSTALMENT_FUTURE`, `CNT_INSTALMENT_MATURE_CUM` | present, labelled, with the basis for the assigned label recorded | PASS · FAIL | one of the four is missing, or labelled without a recorded basis | No | Independent of other gates |
| L3.7 | PROV | quote for DIRECT and SUPPORTED | `dictionary_quote`, `evidence_level` | every DIRECT/SUPPORTED row has a non-empty `dictionary_quote` | PASS · FAIL | a DIRECT/SUPPORTED row has an empty `dictionary_quote` | No | Depends on L3.3 |
| L3.8 | PROV | the quote is verbatim | `dictionary_quote` + the original description in the dictionary | each `dictionary_quote` is a substring of the corresponding description | PASS · FAIL | a quote is not a substring of the dictionary | No | Depends on L3.7 |
| L3.9 | PROV | basis for INFERRED | rows with `evidence_level = INFERRED` | the inference basis is recorded in `semantic_conclusion` | PASS · FAIL | an INFERRED row records no basis | No | Depends on L3.3 |
| L3.10 | PROV | note for UNRESOLVED | rows with `evidence_level = UNRESOLVED` | `unresolved_note` is non-empty | PASS · FAIL | an UNRESOLVED row has an empty `unresolved_note` | No | Depends on L3.3 |
| L3.11 | PROV | note for CONFLICT | rows with `consistency_status = CONFLICT` | `unresolved_note` is non-empty | PASS · FAIL | a CONFLICT row has an empty `unresolved_note` | No | Depends on L3.4 |
| L3.12 | INDEP | structural independence — layer A | contract §5, §6 and the text of this plan | the documents contain no statement defining `evidence_level` in terms of `consistency_status`, or the reverse | PASS · FAIL | the documents contain a definition that maps one axis onto the other | Yes (§19-10) | Independent of other gates — checks documents, not data |
| L3.13 | INDEP | implementation independence — layer B | source code `scripts/temporal_semantics.py` (AST) | no expression assigns `evidence_level` from `consistency_status` or the reverse; `evidence_basis_code` is not the sole argument deciding `evidence_level` | PASS · FAIL | AST finds a cross-axis assignment | Yes (§19-10) | Independent of other gates — checks source code, not data |
| L3.14 | DIAG | two-axis cross-tab — layer C, diagnostic only | the complete inventory of A/B/C columns | produce the `evidence_level × consistency_status` cross-tab for observation; the report must state that it is a DIAGNOSTIC, NOT mathematical evidence of independence | PASS · FAIL · NOT_APPLICABLE | the report interprets the cross-tab as independence evidence, or the inventory is too small for the table to be meaningful and this is not stated | No | Independent of other gates — observes results, not a proof check |
| L3.15 | INDEP | a discrepancy must be reflected | discrepancy registry + `consistency_status` | if a column has a discrepancy recorded in the registry, its `consistency_status` is CONFLICT or PARTIALLY_CONSISTENT; a column without a discrepancy is not forced into CONFLICT | PASS · FAIL | a discrepancy exists but consistency = CONSISTENT, or a fake CONFLICT without a corresponding discrepancy | Yes (§19-10) | Depends on L3.18 (registry present) |
| L3.16 | INDEP | `evidence_basis_code` is metadata only | the `evidence_basis_code` column, if used | two rows with the same basis code may have different `evidence_level`; no "one basis code = one level" constraint exists | PASS · FAIL · NOT_APPLICABLE (if the field is not used) | the system or the report imposes a fixed level per basis code | Yes (§19-10) | Independent of other gates |
| L3.17 | INDEP | `resolution_status` independent of `consistency_status` | `resolution_status`, `consistency_status` | `resolution_status` is not derived automatically from `consistency_status`; the combination CONFLICT + UNRESOLVED is representable | PASS · FAIL | the system forces `resolution_status` as a fixed function of `consistency_status` | No | Depends on L3.18 (registry present) |
| L3.18 | INV | discrepancy registry | discrepancy registry | D1–D6 all present | PASS · FAIL | one of D1–D6 is missing or removed | Yes (§19-13) | Independent of other gates |
| L3.19 | INV | fields of a discrepancy | each registry entry | each entry has the five fields of §12 | PASS · FAIL | an entry lacks one of the five fields | No | Depends on L3.18 |
| L3.20 | INV | `resolution_status` within the locked set | `resolution_status` of each registry entry | value in {RESOLVED, PARTIALLY_RESOLVED, UNRESOLVED} | PASS · FAIL | a value outside the three locked values | No | Depends on L3.18 |
| L3.21 | PROV | how a discrepancy is resolved | registry entries with `resolution_status = RESOLVED` | if RESOLVED, the evidence does not rest solely on `external_source` | PASS · FAIL | a RESOLVED entry has evidence from external sources only | No | Depends on L3.20 |
| L3.22 | PROV | tracing REUSED numbers | every number labelled REUSED | all three fields `evidence_file`, `commit`, `json_key` | PASS · FAIL | a REUSED number lacks one of the three fields | No | Independent of other gates |
| L3.23 | PROV | checking REUSED numbers | the REUSED number + the original evidence file on disk | the validator re-reads that very evidence file and the value matches | PASS · FAIL | a REUSED value does not match the original evidence file | No | Depends on L3.22 |
| L3.24 | PROV | label of each number | every number in the inventory | each number carries exactly one label, REUSED or NEW | PASS · FAIL | a number has no label or both labels | No | Independent of other gates |
| L3.25 | PROV | external source is complete | every non-empty `external_source` | all four components `source`, `URL`, `access_date`, `purpose` | PASS · FAIL | an `external_source` lacks one of the four components | No | Independent of other gates |
| L3.26 | SEM | evidence-level ceiling of external sources | rows with `evidence_level = DIRECT` and a non-empty `external_source` | no DIRECT column whose sole basis is an external source | PASS · FAIL | a DIRECT column has only an external source as its basis | Yes (§19-12) | Depends on L3.25 |
| L3.27 | SEM | `MONTHS_BALANCE` case study | §10 results, three tables | all 27 cells — 9 checks × 3 tables, none missing | PASS · FAIL | one of the 27 cells is missing | No | Independent of other gates |
| L3.28 | SEM | `365243` investigation | §11 results | all 6 operations, scan scope is every table and every column | PASS · FAIL | one of the 6 operations is missing, or the scan is limited to `DAYS_*` | No | Independent of other gates |
| L3.29 | SEM | status of `365243` | the report's conclusion about `365243` | still [CHƯA XÁC ĐỊNH] | PASS · FAIL | the report calls `365243` a sentinel/error/encoded missing | Yes (§19-16) | Depends on L3.28 |

`[OWNER-LOCKED]` **L3.15 is written as a condition, not as an expected result** — this is the old gate
the Owner approved in review section V under the old ID L3.14. The gate does **not** require the
combination `DIRECT + CONFLICT` to exist, and does **not** require any specific combination to exist.
If the data have no discrepancy, the absence of `CONFLICT` is **correct**, and creating a fake
`CONFLICT` is **forbidden**.

`[OWNER-LOCKED]` **L3.12 and L3.13 are NOT mathematical evidence obtained by grouping the data.** This
is a direct fix per Owner review section IV: an observed cross-tab only shows a **distribution**; it
does not prove that the classification logic **imposes** a function. L3.12 checks the **documents**
(layer A); L3.13 checks the **source code with AST** (layer B) — both are real checks, not inferences
from a data distribution. L3.14 (DIAG) is the only place the cross-tab appears, and it is **used only
as a diagnostic**, never as evidence.

`[CONSEQUENCE]` A `NOT_APPLICABLE` gate is not a fake PASS. Two gates, L3.14 and L3.16, may return
`NOT_APPLICABLE` when their applicability condition does not exist in a given run — for example
L3.14 when the inventory is too uniform for the cross-tab to be meaningful to observe, or L3.16 when
the `evidence_basis_code` field is not used in that cook. The validator must distinguish the three
result states `PASS` · `FAIL` · `NOT_APPLICABLE` in the final summary, and must not fold
`NOT_APPLICABLE` into `PASS`.

### 17.4. L4 — documents, AST, provenance, outputs

| ID | Type | Purpose | Input | Condition | Result states | FAIL means | Hard-stop | Independence from other gates |
|---|---|---|---|---|---|---|---|---|
| L4.1 | OUT | Markdown tables | full report text | 0 rows with a mismatched cell count | PASS · FAIL | a table row has a mismatched column count | No | Independent of other gates |
| L4.2 | OUT | control characters | full report text | 0 Unicode Cc/Cf characters other than newlines | PASS · FAIL | a stray control character is found | No | Independent of other gates |
| L4.3 | OUT | internal anchors | `#...` links in the report | 0 dangling anchors | PASS · FAIL | a link points to a heading that does not exist | No | Independent of other gates |
| L4.4 | OUT | document label | first 2000 characters of the report | contains `NON-PARAMETER` | PASS · FAIL | the label is missing from the top of the document | No | Independent of other gates |
| L4.5 | OUT | absolute paths | report + evidence | 0 paths of the form `/Users/...` | PASS · FAIL | an absolute path is found | No | Independent of other gates |
| L4.6 | OUT | forbidden terms | report | 0 terms from `kc.TU_BI_CAM` | PASS · FAIL | a forbidden term is found | No | Independent of other gates |
| L4.7 | INV | AST — forbidden modules | source code (AST) | 0 imports of forbidden modules, 0 calls reading the clock/host/directory | PASS · FAIL | a forbidden import or call is found | No | Independent of other gates |
| L4.8 | INV | AST — two-column subtraction | source code (AST) | 0 subtractions between two column accesses | PASS · FAIL | a `BinOp Sub` between two column accesses is found | Yes (§19-15) | Independent of other gates |
| L4.9 | INV | AST — absolute calendar dates | source code (AST) | 0 calls to `to_datetime`/`Timedelta`/`DateOffset`/`Timestamp` | PASS · FAIL | one of the four calls is found | Yes (§19-15) | Independent of other gates |
| L4.10 | INV | AST — aggregation | source code (AST) | every `groupby`/`agg` is on the allowed list, assessed along six dimensions | PASS · FAIL | an aggregation call lies outside the allowed list after assessment | Yes (§19-8, §19-15) | Independent of other gates |
| L4.11 | INV | AST — value handling | source code (AST) | 0 `fillna`, 0 `replace` with arguments involving NaN or 365243 | PASS · FAIL | a forbidden value-handling call is found | Yes (§19-16) | Independent of other gates |
| L4.12 | OUT | prohibition statement on leakage conclusions | report | the statement is present, pointing to STEP 1.7 | PASS · FAIL | the statement is missing | No | Independent of other gates |
| L4.13 | OUT | prohibition statement on two-column differences | report | the statement is present | PASS · FAIL | the statement is missing | No | Independent of other gates |
| L4.14 | OUT | prohibition statement on absolute-date conversion | report | the statement is present | PASS · FAIL | the statement is missing | No | Independent of other gates |
| L4.15 | OUT | prohibition statement on picking a winner | report | the statement is present | PASS · FAIL | the statement is missing | No | Independent of other gates |
| L4.16 | OUT | the keyword scan is auxiliary | report | states the auxiliary role, with the two difference lists of §7 | PASS · FAIL | the report uses the keyword scan as a classification rule, or lacks the difference lists | No | Independent of other gates |
| L4.17 | OUT | report matches evidence | report + evidence.json | key numbers appear identically in both | PASS · FAIL | a number differs between the report and the evidence | No | Independent of other gates |
| L4.18 | OUT | figure | evidence + figures folder | exactly 1 figure, matching the manifest, referenced by the report | PASS · FAIL | the figure count differs from 1, or the manifest does not match the disk | No | Independent of other gates |
| L4.19 | PROV | artifact-level provenance | the `provenance` block in the evidence | all fields of §14.2 | PASS · FAIL | a provenance field is missing | No | Independent of other gates |
| L4.20 | PROV | common module unchanged | SHA-256 of `scripts/khao_sat_chung.py` | matches the version in commit `e851ba7` | PASS · FAIL | the SHA differs from the frozen version | Yes (§19-3) | Independent of other gates |
| L4.21 | OUT | number format | report | numbers written in English style (comma as thousands separator, period as decimal mark), e.g. `-42,060`, `31,199`, `365,243`; textual rendering only | PASS · FAIL | a number written in another style is found | No | Independent of other gates |

`[OWNER-LOCKED]` **L4.21 — Owner decision 2026-09-28.** STEP 1.6 artifacts are English, so the report
uses English number formatting: `-42,060` · `31,199` · `4,921` · `2,922` · `365,243`. This changes
**textual rendering only** — never numeric values, calculations, analytical results, thresholds or
semantic interpretation. `scripts/khao_sat_chung.py` stays frozen; its formatting helpers produce
Vietnamese format, so any STEP 1.6-specific formatter is implemented inside
`scripts/temporal_semantics.py` during cook.

### 17.5. Four mandatory principles for every Layer 4 gate

| # | Principle |
|---|---|
| 1 | **Normalize whitespace before comparing strings** |
| 2 | **A checker must not match its own prohibition sentence** — extract the sentence into a constant shared by render and validate, and exclude it from the scan region |
| 3 | **Count function calls with AST, not by string counting** |
| 4 | **A gate that is not applicable must report `NOT_APPLICABLE` with a reason, never a fake PASS** |

`[CONSEQUENCE]` The first three principles come from **eleven** checker false alarms in this project,
most recently three gates of STEP 1.5. Each time, the documents and data were correct; the checker
was wrong. The fourth principle — `[OWNER-LOCKED]` — applies directly to L3.14 and L3.16. L3.12 has no
such state because its input — the contract and the plan — always exists.

## 18. Determinism

| Factor | Handling |
|---|---|
| `BUILD_DATE` | constant `"2026-09-28"`, the clock is never read |
| Clock, host, PID, absolute paths | never appear in products |
| Loops | `sorted()` for every loop over table names, column names, labels |
| Key sets | `pd.Index`, not a Python `set` |
| JSON | `sort_keys=True`, `allow_nan=False`, no numpy scalars |
| PNG | `metadata={"Software": None}` |
| Peak RSS | printed to stdout only, not in evidence, not an acceptance criterion |

**Protocol:** 3 builds, `PYTHONHASHSEED` `0 → 1 → 0`, **byte** comparison of the report, the evidence
and the figure — **3 products** in total.

`[OWNER-LOCKED]` `scripts/khao_sat_chung.py` is **FROZEN**. All STEP 1.6-specific logic lives in
`scripts/temporal_semantics.py`. Finding that the common module must be modified → **HARD STOP**.

## 19. Hard stop

| # | Condition | # | Condition |
|---|---|---|---|
| 1 | raw data integrity fails | 10 | **an evidence level is lowered because of a discrepancy** |
| 2 | schema or source mismatch | 11 | **a winner is picked between raw data and the dictionary** |
| 3 | `scripts/khao_sat_chung.py` must be modified | 12 | **external documentation is used as DIRECT** |
| 4 | the contract or source-of-truth must be modified | 13 | **a discrepancy is removed or hidden** |
| 5 | a new DEC is needed | 14 | an evidence level is raised without new grounds |
| 6 | `[CHƯA CHỐT]` is self-filled | 15 | a two-column subtraction, an absolute-date conversion, or an aggregation to a higher grain appears |
| 7 | determinism fails | 16 | handling of `365243` appears |
| 8 | feature engineering appears | 17 | a point that is not yet locked would have to be decided by the plan itself |
| 9 | a leakage conclusion appears | 18 | **a validator reports an error and it is not yet known whether the fault lies in the validator or in the artifact** |

`[CONSEQUENCE]` Condition 18 is the project's most expensive lesson. **Investigate first, fix
second.** Do not edit documents to please the checker.

## 20. File scope — exact

### Created during cook

`scripts/temporal_semantics.py` · `docs/05-temporal-semantics.md` ·
`docs/evidence/05-temporal-semantics/evidence.json` ·
`docs/evidence/05-temporal-semantics/figures/01-days-value-range.png`

### Edited in EXEC-9, only with Owner permission

`README.md` · `plans/260925-roadmap-phase-0-10/nhat-ky-thuc-thi.md`

### Never touched

`scripts/khao_sat_chung.py` · `scripts/khao_sat_application_train.py` · `scripts/khao_sat_bureau.py` ·
`scripts/khao_sat_previous.py` · `scripts/khao_sat_pos_card.py` · `src/**` · `tests/**` · `data/**` ·
`docs/quyet-dinh-da-chot.md` · `docs/00-pham-vi-du-an.md` · `docs/tu-dien-du-lieu.md` ·
`docs/01-*` · `docs/02-*` · `docs/03-*` · `docs/04-*` · `docs/evidence/01-*` · `docs/evidence/02-*` ·
`docs/evidence/03-*` · `docs/evidence/04-*` · `plan.md` · `hop-dong-chung-step-1-3-1-5.md` ·
`hop-dong-thuc-thi-step-1-2.md` · `execution-contract-step-1-6.md` · the four appendices ·
the four earlier STEP plans · `requirements.in` · `requirements.txt` · `.gitignore` ·
`docs/khao-sat-chi-so-credit-scoring.md` · `docs/tieu-chi-danh-gia-du-an.md`

### Commits

`[OWNER-LOCKED]` One **technical commit**, then a **separate bookkeeping commit**. No amend. Stage by
explicit paths, never `git add -A`. **No push.**

## 21. Definition of Done

| # | Criterion |
|---|---|
| 1 | Inventory covers **219 / 219** |
| 2 | Each column has **exactly one** classification; A, B, C columns have exactly one level and one status; the other labels leave both axes empty |
| 3 | The four variables of §6 are examined individually, with the basis recorded |
| 4 | **0** evidence levels lowered because of a discrepancy; **0** winners picked between the two sources |
| 5 | **0** functional mappings between the two axes in either direction; all three layers A/B/C of §8.3 are executed |
| 6 | `MONTHS_BALANCE` has all **27 cells**; `365243` has all **6 operations**, status still `[CHƯA XÁC ĐỊNH]` |
| 7 | The registry has **D1–D6**, each with 5 fields; D6 is assessed with the three steps of §12, not hard-coded |
| 8 | Every inventory row has all **10** mandatory provenance fields; if `evidence_basis_code` is used, it is metadata only, not a decision function |
| 9 | Every number is clearly **REUSED** or **NEW**; every `REUSED` number matches the original evidence file |
| 10 | **0 FAIL** across the 57 gates of the new build; each `NOT_APPLICABLE` gate has a reason and is counted separately from PASS in the `PASS · FAIL · NOT_APPLICABLE` summary |
| 11 | Determinism: 3 builds `PYTHONHASHSEED` `0 → 1 → 0`, **3 products** byte-identical |
| 12 | `scripts/khao_sat_chung.py` has **0 changed lines**, SHA matches the version in `e851ba7` |
| 13 | `BUILD_DATE = 2026-09-28` is an explicit constant, **0** clock calls |
| 14 | **Exactly 1** figure |
| 15 | **0** leakage conclusions; the report states the boundary with STEP 1.7 |
| 16 | **0** operations from the forbidden list of contract §14 |
| 17 | `DEC = 48` · `DEC-049+ = 0` · `[CHƯA CHỐT] = 8` · source-of-truth **0** changes |
| 18 | The common contract and the STEP 1.6 contract have **0** changes |
| 19 | The two PHASE 4 proposal files remain **untracked** and untouched |

## 22. Owner gate before cook

`[OWNER-LOCKED]` Sequence: `Contract → Review → plan → Review → cook`. **Do not merge steps.**

Before `ck cook`, the Owner confirms:

| # | Item |
|---|---|
| 1 | The 9-stage sequence EXEC-1…EXEC-9 of §16, in particular separating EXEC-3 from EXEC-5 to enforce layer B (implementation independence) |
| 2 | The **57-gate** matrix, the six gate types (`DIAG` added), and the condition-based wording of L3.15 |
| 3 | The three-layer independence framework of §8.3 and its six gates L3.12 (structural) · L3.13 (implementation) · L3.14 (diagnostic) · L3.15 (discrepancy reflected) · L3.16 (basis code) · L3.17 (resolution status) |
| 4 | Handling of **OR-1, OR-2, OR-3** exactly as instructed by the Owner on 2026-09-28 — see §23 |
| 5 | The expected `REUSED` / `NEW` allocation of §9 |
| 6 | The file scope of §20 |
| 7 | The 19 DoD items of §21 |

`[OBSERVED]` 2026-09-28: the Owner approved the methodology, EXEC-1…EXEC-9, the 57 gates and the
English migration, and decided L4.21, D3 and §19-10. Remaining before cook: final Owner approval.

`[OBSERVED]` 2026-09-29: cook approved and executed; post-cook Owner decisions 1–7 recorded in Document
control; the rebuild was accepted by the Owner. EXEC-1…EXEC-8 are complete; EXEC-9 bookkeeping is in
preparation, and its commit waits for Owner approval.

## 23. Points decided by the Owner on 2026-09-28

`[OBSERVED]` Every open point of the previous plan versions was decided by the Owner on 2026-09-28.
No Owner-review blocker remains open.

| Code | Owner decision | Where the plan implements it |
|---|---|---|
| **OR-1** | REVISE — keep `evidence_basis_code` but do **not** turn it into a decision function; `DICT_SILENT` does not automatically mean `INFERRED` | §8.1, §8.3, §14.1, gate L3.16 |
| **OR-2** | APPROVED — `resolution_status` ∈ {RESOLVED, PARTIALLY_RESOLVED, UNRESOLVED}, independent of `consistency_status` | §12, gates L3.17, L3.20 |
| **OR-3** | APPROVED WITH REVISION — do not hard-code `D6 → NOT_TESTABLE`; assess with three steps, `NOT_TESTABLE` only as the result of insufficient evidence | §12 |
| **L4.21** | APPROVED REVISION — English number formatting in the report; textual rendering only | §17.4 |
| **D3** | APPROVED REVISION — neutral check wording, no prescribed group | §12 |
| **§19-10** | APPROVED AS-IS — shared hard-stop code kept | §17.3, §23 |

`[OWNER-LOCKED]` **§19-10 — approved as-is, 2026-09-28.** The independence gates L3.12, L3.13,
L3.15, L3.16 keep **Hard-stop = Yes (§19-10)** — the condition *"an evidence level is lowered because
of a discrepancy"* — although §19-10 was first written for data-level violations and these gates
check documents and source code: they protect the same invariant. No new hard-stop code and no
independence-specific hard-stop taxonomy is created. Gate metadata — ID, type, purpose, condition,
result states, hard-stop status — is enough to tell the gates apart.

## 24. Status

| Item | Status |
|---|---|
| Methodology and English migration | approved by the Owner on 2026-09-28 |
| Technical execution (EXEC-1…EXEC-8) | **completed** |
| Validation | **completed** — 57 gates: 55 PASS, 0 FAIL, 2 NOT_APPLICABLE; mutation tests 14/14; 3 deterministic builds byte-identical; raw integrity 8/8 |
| Owner acceptance | **completed** on 2026-09-29 |
| EXEC-9 bookkeeping | in preparation; technical and bookkeeping commits pending Owner approval |
| Push | not pushed |
| STEP 1.7 | **not started**; no auto-chain |
