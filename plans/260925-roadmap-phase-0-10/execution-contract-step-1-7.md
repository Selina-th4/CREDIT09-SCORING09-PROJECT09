# STEP 1.7 Execution Contract — Leakage Evidence

**Status:** approved by the Owner on 2026-09-29 — P1–P6 decided and reconciled with C1–C3 and R1–R4; the
planning stage (`ck plan`) is authorized. `ck cook` and implementation are **not** authorized.
**Baseline:** `HEAD = origin/main = 4f534b7` · DEC 48 · `DEC-049+` 0 · `[CHƯA CHỐT]` 8
**Contract date:** 2026-09-29
**Predecessor:** STEP 1.6 Temporal Semantics — complete, technical commit `224c3c6`, bookkeeping
commit `4f534b7`

---

## Document control

| Item | Value |
|---|---|
| Language | English — project convention from STEP 1.6 onward (Owner decision 2026-09-28; a documentation convention, not a DEC) |
| Workflow position | `ck brainstorm` complete → Owner methodology review complete → **this contract** → Owner review → `ck plan` → Owner approval → `ck cook` |
| Owner decisions encoded | OD-A … OD-L, P1–P6, the architecture lock and the reconciliation decisions C1–C3 and R1–R4, all of 2026-09-29, recorded in §27 |
| Items still open | none of P1–P6 or C1–C3; N2 is deferred, not open for this STEP (§19.3); see §27.4 |

**Label legend.** Statement labels are English. Register identifiers are kept verbatim because they
point to entries of Vietnamese source-of-truth documents and committed artifacts.

| Label | Meaning |
|---|---|
| `[OWNER-LOCKED]` | decided by the Owner |
| `[CONSEQUENCE]` | follows from a locked decision or from an existing governance rule |
| `[OBSERVED]` | observed or measured fact, with its committed source |
| `[PROPOSED]` | drafted by this contract; binding only after Owner review |
| `[CHƯA CHỐT]` | an entry of the open-items register, `docs/00-pham-vi-du-an.md` §13 (8 entries) |
| `[CHƯA XÁC ĐỊNH]` | "undetermined" semantic status, as used in committed artifacts |

---

## 1. Purpose

`[OBSERVED]` STEP 1.7 "Leakage Evidence" is an **EXECUTION ADDITION** in
`nhat-ky-thuc-thi.md` Part 2: it has no verbatim entry in `plan.md`. The only source-of-truth
definitions are its name and two dependencies: `1.6 → 1.7` — *temporal semantics are needed before
leakage evidence is assessed* — and `1.1–1.7 → 1.8` — *consolidated handoff*. The STEP 1.6 contract
§15 states the question STEP 1.7 consumes: *"Does this temporal information cause leakage?"*

`[OWNER-LOCKED]` STEP 1.7 establishes **evidence**, at the level of raw columns, about:

1. raw-column semantics that relate a column to the **outcome**;
2. the **temporal availability** of each column's information relative to the decision reference
   point;
3. **structural** signals through which information could travel between rows.

Its product is an **evidence register** plus documentation of unresolved items and discrepancies.

## 2. Scope

| In scope | Detail |
|---|---|
| Tables | the 7 feature tables of DEC-004; `application_test.csv` stays excluded (DEC-005) |
| Columns | the 219 dictionary entries and 218 raw columns inventoried in STEP 1.6 |
| Evidence sources | official dictionary · raw data (target-free) · committed evidence of STEP 1.1–1.6 · external documentation only under §15 |
| Output | an evidence register, an unresolved-items section, a discrepancy cross-reference, provenance |

## 3. Non-goals

`[OWNER-LOCKED]` STEP 1.7 does **not**:

- recommend keeping, dropping or selecting any column or feature (OD-H);
- define feature safety or final feature eligibility (OD-H, OD-I);
- claim that any column is "safe" or "leak-free" (OD-H; P1);
- define or apply a leakage threshold (OD-H; `[CHƯA CHỐT]` entry 1);
- perform the PHASE 2 feature-level leakage audit (OD-I);
- construct, aggregate or evaluate any feature;
- use TARGET for any new measurement (OD-C);
- resolve any STEP 1.6 discrepancy, the status of `365243`, or the `DAYS_*` sign convention by
  assumption;
- start PHASE 2 or STEP 1.8.

## 4. Source-of-truth hierarchy

`[CONSEQUENCE]` Carried over from the STEP 1.6 contract §7: sources are ranked **by the question they
answer**, never as winner and loser.

| Source | Authoritative for | Role in STEP 1.7 |
|---|---|---|
| Official dictionary, `docs/tu-dien-du-lieu.md` | published semantics, including published timing statements | primary basis of the evidence axis |
| Raw data, `data/raw/*.csv` | observed fact | basis of the consistency axis; read without TARGET |
| Committed evidence of STEP 1.1–1.6 | measured facts already under provenance | reused under §14 |
| Decision log, `docs/quyet-dinh-da-chot.md` | governance | binding; not edited |
| Roadmap, `plan.md`, and journal, `nhat-ky-thuc-thi.md` | plan and execution history | context; not edited |
| External documentation | nothing on its own | only under §15, capped |

`[CONSEQUENCE]` When the raw data and the dictionary disagree, STEP 1.7 records the disagreement and
does not pick a winner (STEP 1.6 contract §7).

## 5. Leakage taxonomy

`[OWNER-LOCKED]` OD-A — leakage is assessed along **two separate dimensions**, never collapsed:

| Dimension | Covers | Question |
|---|---|---|
| **OUTCOME** | target leakage; post-outcome information | does the column's information derive from, or follow, the outcome of the current loan? |
| **AVAILABILITY** | temporal leakage; realized future information | is the column's information available at the decision reference point? |

`[OWNER-LOCKED]` Architecture lock of 2026-09-29 — OUTCOME and AVAILABILITY are the **two primary
leakage dimensions**. Structural/key evidence is an **evidence layer** supporting the assessment,
**not** a third independent leakage dimension. The conceptual structure is:

```
OUTCOME
AVAILABILITY
  ├── temporal evidence
  └── structural/key evidence

→ Evidence Register
→ Leakage Assessment Status
```

`[CONSEQUENCE]` Reading applied in this contract: both evidence layers feed the assessment, and an
assessment built on structural/key evidence names the dimension it could carry (§19.1). This keeps
CE-5 as approved under P6 (§18).

`[CONSEQUENCE]` Train/serve and construction-time leakage are out of scope: no feature, pipeline or
serving path exists at STEP 1.7 (DEC-017, DEC-029 govern them at PHASE 2 and PHASE 3).

`[OBSERVED]` The TARGET description names the outcome window only as *"late payment more than X
days on at least one of the first Y installments of the loan in our sample"*; X and Y are not
published (`docs/tu-dien-du-lieu.md` §7.1). `[CONSEQUENCE]` The position of the outcome window
cannot be located, so most post-outcome questions are expected to be not assessable; this is an
evidence limit, not an assumed result.

## 6. Evidence model

`[OWNER-LOCKED]` OD-E — the STEP 1.6 evidence axis (STEP 1.6 contract §5) is reused unchanged. The
criteria are those of STEP 1.6; the second column only names what the claim is about in STEP 1.7:

| Level | Criterion (STEP 1.6 §5) | Typical STEP 1.7 claim |
|---|---|---|
| **DIRECT** | the official dictionary states the claim explicitly, and that statement is itself unambiguous; a verbatim quote is mandatory | a column's reference point; its derivation from default events |
| **SUPPORTED** | more than one evidence source supports the claim, but the official dictionary alone is not enough; a verbatim quote and an explicit second source are mandatory | as above |
| **INFERRED** | the claim depends on inference or external evidence; the dictionary does not state it directly; the basis of the inference must be recorded | a `DAYS_*` sign reading, only with independent documented support (§10) |
| **UNRESOLVED** | evidence is insufficient, or a semantic conflict cannot yet be resolved; the missing evidence must be recorded | availability time of an undocumented column |

`[CONSEQUENCE]` As in STEP 1.6, the evidence axis evaluates the **quality of the documented
statement only**. Observed data never lower it, and it is never raised without new grounds
(STEP 1.6 contract §14 items 21, 26). `DIRECT + CONFLICT` remains a valid combination.

`[CONSEQUENCE]` External documentation supports at most SUPPORTED or INFERRED (§15). Therefore the
official dictionary is the only source that can ground DIRECT in STEP 1.7.

## 7. Consistency model

`[OWNER-LOCKED]` OD-E — the STEP 1.6 consistency axis (STEP 1.6 contract §6) is reused unchanged:

| Status | Criterion (STEP 1.6 §6) |
|---|---|
| **CONSISTENT** | every observed characteristic checked lies within what the description allows |
| **PARTIALLY_CONSISTENT** | most observations match, but an identifiable subset does not; the subset is counted and described |
| **CONFLICT** | at least one observed characteristic directly contradicts the description |
| **NOT_TESTABLE** | the description makes no statement that can be tested against raw data |

`[CONSEQUENCE]` STEP 1.6 decisions 5 and 7 of 2026-09-29 carry over unchanged. For a row-level
check, the applicable observations are the **non-missing** values of the column; missing values
are not mismatches; when at least one applicable observation does not match, `match_rate > 0.50`
gives `PARTIALLY_CONSISTENT` and `match_rate <= 0.50` gives `CONFLICT`. Column- and table-level
checks keep their own evidence scope.

`[CONSEQUENCE]` In STEP 1.7, "raw data" means target-free raw data (§13): a statement testable only
with TARGET is `NOT_TESTABLE`.

`[CONSEQUENCE]` The two axes stay **independent**: neither is derived from the other, in documents
or in code (STEP 1.6 three-layer independence framework).

## 8. Leakage-assessment status model

`[OWNER-LOCKED]` OD-E — a separate STEP 1.7 status may exist but must not replace or collapse the
two axes. Every assessment keeps both axes **and** the status.

`[OWNER-LOCKED]` P1 of 2026-09-29, as reconciled by C1 — four leakage-assessment statuses, assigned once
per **constituent column** and **per dimension**. Each status describes **only the evidence observed
within STEP 1.7 scope**: the sources of §4 and §15 and the operations of §16. None of them is a
statement about the column outside that scope.

`[OWNER-LOCKED]` C1 of 2026-09-29 — column-level assessment. The constituent column is the base
evidence unit:

```
CS-xx candidate
  -> constituent column(s)
      -> OUTCOME assessment
      -> AVAILABILITY assessment
  -> optional candidate-level summary
```

- A candidate-level summary preserves all constituent statuses and evidence. It never replaces, erases
  or collapses heterogeneous constituent-column evidence.
- CS-01 … CS-17 remain the approved candidate taxonomy (§18).
- The only assessment unit that is not a single column is CS-15, a predefined column-set
  structural/key evidence unit (R1, §19.1).
- The same physical column may serve more than one candidate only under the R2 conditions (§19.1).

| Status | Definition | Does **not** mean |
|---|---|---|
| `NO_SIGNAL_OBSERVED` | within STEP 1.7 scope, the recorded evidence for this constituent column and dimension contains no signal of leakage | leak-free · safe to use · approved or eligible feature · no leakage possible later, for example after feature construction in PHASE 2 |
| `SIGNAL_OBSERVED` | the recorded evidence contains a signal of leakage in this dimension, with every evidence field its class requires (§19.1) — for example, a published statement that derives the column from default events, or realized information whose position after the reference point is established at least INFERRED under §10 | a final leakage verdict · a feature-level audit result · a keep or drop decision |
| `SIGNAL_NOT_EXCLUDED` | a signal is plausible from the recorded evidence, and the permitted evidence can neither establish it nor rule it out | leakage confirmed · no leakage |
| `NOT_ASSESSABLE` | the question cannot be assessed with the evidence STEP 1.7 is allowed to use — for example, it would need TARGET, an unpublished outcome window, or identity linkage | no leakage · safe to use |

`[CONSEQUENCE]` The status is assigned from the recorded evidence of both axes and the constituent's
class-specific rules (§9–§12). It never feeds back into either axis, and it is never a keep or drop
recommendation (OD-H). A candidate-level summary is derived from constituent statuses only; it is not
a status of its own (C1). Feature-level leakage and its threshold remain PHASE 2 work (§25).

## 9. Temporal reference-point rules

`[OWNER-LOCKED]` OD-B — the primary decision reference point is the **current application**, as the
official dictionary names it. No undocumented decision date is invented or reconstructed.

`[CONSEQUENCE]`

- The reference phrase of each column is quoted verbatim from its description ("before the
  application", "at the time of application in Home Credit", "relative to application date of
  current loan", …).
- STEP 1.6 found that whether all `application_train` `DAYS_*` columns share exactly one reference
  instant is `NOT_TESTABLE` (D6). STEP 1.7 does not assume more than that.
- No absolute calendar date is reconstructed; no timeline across columns is built.

## 10. `DAYS_*` sign handling

`[OWNER-LOCKED]` OD-D:

- "negative = before the application" is **never DIRECT** unless an authoritative source states it
  explicitly;
- **INFERRED** is allowed only when documented evidence supports it, and the basis is recorded;
- otherwise the sign reading is **UNRESOLVED**.

`[CONSEQUENCE]` Observed values alone cannot establish the sign convention: that would let the data
set the evidence axis, which §6 forbids.

`[OBSERVED]` The only published sign convention in the dictionary concerns `MONTHS_BALANCE`:
*"-1 means the freshest balance date"* (`bureau_balance`, `credit_card_balance`) and *"-1 means the
information to the freshest monthly snapshot, 0 means the information at application"*
(`POS_CASH_balance`). No `DAYS_*` description states a sign convention (STEP 1.6 report §2).

`[OWNER-LOCKED]` P2 of 2026-09-29 — **rejected**: the `MONTHS_BALANCE` semantics are **not** used to
infer the sign convention of `DAYS_*`.

- `MONTHS_BALANCE` and `DAYS_*` need **independent** semantic evidence.
- Semantic meaning is **not transferred** from one variable family to another.
- The `DAYS_*` sign convention stays **UNRESOLVED** unless independent authoritative evidence about
  `DAYS_*` itself supports it.

`[CONSEQUENCE]` The published `MONTHS_BALANCE` statements quoted above are evidence about the
`MONTHS_BALANCE` column of their own table only. The `POS_CASH_balance` meaning of 0 is not
transferred to `bureau_balance` (C3).

## 11. Scheduled-future information rule

`[OWNER-LOCKED]` OD-F — a future calendar position does **not** by itself imply leakage.

`[PROPOSED]` The distinction is drawn from the **published wording**:

| Wording class | Examples from the dictionary | Reading |
|---|---|---|
| Scheduled, expected or remaining, stated as of the application | *"Remaining duration of CB credit (in days) at the time of application"* | information knowable at the reference point; a future position is not a signal |
| Temporal event, not established as realized and not stated as of the application | *"when was the first due"*; *"supposed to be"*; *"expected termination"* | a temporal event only: it establishes neither a realized event, nor post-outcome information, nor availability at the reference point; a future position is not a signal; unresolved unless permitted source evidence establishes more |
| Realized event, explicitly established by the source | *"When was the installments … paid actually"* | a realized value positioned after the reference point is a signal only when its position is established at least INFERRED under §10 |
| No timing wording | — | availability `NOT_ASSESSABLE` unless other documented evidence exists |

`[OWNER-LOCKED]` C2 of 2026-09-29:

- *"first due"* is an example of a temporal event only.
- It does not establish a realized event or post-outcome availability unless the permitted source
  evidence explicitly establishes that the event was actually realized or observed.
- `DAYS_LAST_DUE` and related variables stay unresolved unless sufficient evidence establishes realized
  timing (plan-review decision Q5).

`[CONSEQUENCE]` The examples *"supposed to be"* and *"expected termination"* sit in the second row, not
the first: they state no as-of-application timing. Under the plan-review decision A4, availability is
not inferred merely because a variable is described as scheduled or expected. `[OWNER-LOCKED]` R4 of
2026-09-29 keeps this separation of as-of-application information, unresolved temporal events and
explicitly realized events.

## 12. Structural/key leakage boundary

`[CONSEQUENCE]` A structural relationship is not by itself leakage. A 1:N relation between a customer
and auxiliary records is the grain of the data, recorded as such.

| Allowed | Not allowed |
|---|---|
| key uniqueness, N:1 mapping and membership checks, mostly reused from STEP 1.3–1.5 (K blocks) | inferring that two `SK_ID_CURR` belong to one person |
| recording which structural questions cannot be tested | fuzzy or record linkage of any kind |
| — | changing or proposing changes to the DEC-041 split |
| — | executing N2, which the Owner deferred (§19.3) |

`[OWNER-LOCKED]` OD-L — possible same-person linkage across multiple `SK_ID_CURR` is `NOT_TESTABLE`
in STEP 1.7. It is recorded as an unresolved structural question for later PHASE 2 handling. DEC-041
is not altered.

## 13. TARGET exclusion

`[OWNER-LOCKED]` OD-C — STEP 1.7 **does not use TARGET for any new measurement**:

- no target-conditioned diagnostic of any kind;
- no extension of the STEP 1.2 target-association work.

`[CONSEQUENCE]` The implementation never reads the TARGET column from `application_train`. This is to
be enforced by a static check (§21).

`[CONSEQUENCE]` Committed STEP 1.2 target-association evidence may be **cited** only as provenance —
to record that such an analysis exists, when and on which columns — and never used as evidence for or
against leakage of any column.

`[CONSEQUENCE]` Rationale in the existing governance: STEP 1.x statistics are computed on the full
raw data, which includes the rows that PHASE 2 will seal as Holdout (DEC-028, DEC-041;
`nhat-ky-thuc-thi.md` Phần 3, "Thống kê EDA không tự thành tham số").

## 14. Reuse-vs-new-measurement rules

`[CONSEQUENCE]` STEP 1.6 hybrid rule carried over. A number is **REUSED COMMITTED EVIDENCE** if and
only if all four hold:

1. same definition;
2. same population;
3. same computation;
4. provenance recorded as evidence file, commit and JSON key.

Otherwise it is a **NEW STEP 1.7 MEASUREMENT**.

`[CONSEQUENCE]` No reuse may replace a check this contract requires, and no measurement is repeated
only to reproduce a committed number.

`[OWNER-LOCKED]` P3 of 2026-09-29 — a numeric value that was not itself committed as a measurement is
**never** labelled REUSED merely because it can be derived arithmetically from committed numbers:

| Case | Label |
|---|---|
| identical measurement previously committed (the four conditions above) | `REUSED` |
| newly measured from raw data | `NEW` |
| arithmetic reconstruction from previous measurements — for example, a count of positive values minus a count of `365243` | never `REUSED`; direct measurement from raw data, labelled `NEW`, is preferred |

`[OWNER-LOCKED]` If an arithmetic reconstruction is needed anyway, it is labelled explicitly as a
**derived calculation**, and it is not treated as committed evidence. No other provenance class is
introduced.

`[CONSEQUENCE]` Traceability: a derived calculation shows its formula and its operands, and each
operand keeps its own `REUSED` or `NEW` provenance.

## 15. External-source escalation policy

`[OWNER-LOCKED]` OD-K — the STEP 1.6 policy (STEP 1.6 contract §8) applies unchanged:

- opened only per specific unresolved item, after the in-project sources are exhausted;
- never overrides the official dictionary;
- never turns UNRESOLVED into DIRECT;
- supports at most SUPPORTED or INFERRED;
- records source, URL, access date and purpose.

## 16. Allowed operations

| # | Operation | Serves |
|---|---|---|
| 1 | Read and quote verbatim official descriptions, including timing and outcome wording | §9–§11, evidence axis |
| 2 | Reuse committed evidence under §14 | all |
| 3 | Count, in **one** column, values relative to a constant: below, equal to or above 0; equal to `365243`; equal to a specific documented value | consistency axis |
| 4 | Count missing values of one column | applicable-observation denominators |
| 5 | Key uniqueness, N:1 and membership checks — `pd.Index` operations, no joins that bring columns across tables | §12 |
| 6 | Tabulate one categorical column within one table, at its own grain, when the plan justifies it for a named candidate | evidence classes of §18 |
| 7 | Write the evidence register, unresolved items and discrepancy cross-references | output |

## 17. Forbidden operations

`[OWNER-LOCKED]` Absolutely forbidden, from the Owner's boundary list:

- modifying raw data or creating processed data;
- aggregating auxiliary tables to customer-level features;
- delinquency rates, payment ratios, recency/frequency/monetary features;
- WOE, IV, Gini, MI;
- model training, model AUC, adversarial validation;
- train, validation or Holdout splitting, opening the Holdout;
- tuning, SHAP, feature selection;
- imputation, encoding, scaling;
- defining a leakage threshold;
- keep or drop recommendations;
- "safe" or "leak-free" claims;
- starting PHASE 2 or STEP 1.8.

Also forbidden:

| # | Forbidden | Source |
|---|---|---|
| F1 | reading TARGET, or any target-conditioned computation | OD-C |
| F2 | row-wise ordering comparison between two temporal columns (`a <= b`) or any difference between columns | OD-G |
| F3 | absolute calendar dates, time windows, temporal split, temporal ranking | STEP 1.6 contract §14 items 3–6 |
| F4 | replacing, transforming, reinterpreting or labelling `365243` | STEP 1.6 OD-8 |
| F5 | inferring identity or fuzzy linkage | OD-L |
| F6 | removing, hiding or changing the status of a STEP 1.6 discrepancy, or resolving it by assumption | STEP 1.6 OD-17; STEP 1.6 contract §14 items 24, 26 |
| F7 | figures | OD-J |
| F8 | modifying `scripts/khao_sat_chung.py`, or adding helpers to it | STEP 1.6 frozen-module rule |
| F9 | creating a DEC or filling a `[CHƯA CHỐT]` entry | DEC-043; governance |

## 18. Candidate evidence classes

`[OWNER-LOCKED]` P6 of 2026-09-29 — approved with a boundary:

- **CE** = evidence classes; **CS** = candidate leakage signals.
- Neither is a leakage verdict. A candidate's presence in CS-01 … CS-17 is **not** proof of leakage.
- Every candidate is evaluated through the approved evidence framework (§6–§8, §19). Each of its
  constituent columns is assessed in both dimensions (C1), and each assessment may end in any of the
  four statuses: `NO_SIGNAL_OBSERVED`, `SIGNAL_OBSERVED`, `SIGNAL_NOT_EXCLUDED` or `NOT_ASSESSABLE`.

`[OWNER-LOCKED]` Seven evidence classes. The plan maps every candidate to at least one.

| Class | Dimension | What it records |
|---|---|---|
| CE-1 Outcome-derivation semantics | OUTCOME | published wording that ties a column to default or payment-difficulty events — for example the social-circle default counts |
| CE-2 Availability-time semantics | AVAILABILITY | published reference and as-of wording: "before the application", "at the time of application", "Current", "so far" |
| CE-3 Observed position relative to the reference point | AVAILABILITY | single-column counts relative to 0, subject to §10 |
| CE-4 Scheduled versus realized wording | AVAILABILITY | the §11 wording class of each future-positioned column |
| CE-5 Structural/key signals | both, as a carrier | §12 checks and the untestable same-person question |
| CE-6 Undocumented provenance | both | columns whose availability time or construction is not documented, for example `EXT_SOURCE_1/2/3` |
| CE-7 Boundary periods | AVAILABILITY | observed values at a temporal boundary named by the column's own description — for example, a value beyond the period the description calls the freshest. The class records the observation only; it does not assert that a boundary value is the application reference point (C3) |

`[OWNER-LOCKED]` Initial inventory of candidate leakage signals, carried from the brainstorm. The plan
may add candidates; it may not drop one without recording why. The "Committed context" column lists
existing evidence only, not an assessment.

| ID | Candidate | Class | Committed context |
|---|---|---|---|
| CS-01 | `EXT_SOURCE_1/2/3` | CE-6 | availability time undocumented |
| CS-02 | `OBS/DEF_30/60_CNT_SOCIAL_CIRCLE` | CE-1, CE-6 | observation window unpublished |
| CS-03 | `AMT_REQ_CREDIT_BUREAU_*` | CE-2 | published as windows before the application |
| CS-04 | `bureau.DAYS_CREDIT_UPDATE` positive values | CE-3 | 17 positive rows (STEP 1.6 evidence); D2 |
| CS-05 | `bureau.DAYS_CREDIT_ENDDATE` positive values | CE-4 | "Remaining duration … at the time of application"; D3 |
| CS-06 | `bureau` "Current …" columns and `CREDIT_ACTIVE` | CE-2, CE-6 | observation time unpublished |
| CS-07 | `bureau_balance` `MONTHS_BALANCE = 0` | CE-7 | 610,965 rows at 0 (STEP 1.6 evidence); D1 |
| CS-08 | `bureau` record possibly being the current loan | CE-5 | 25 rows with `DAYS_CREDIT = 0` (STEP 1.6 evidence); no linking key |
| CS-09 | `previous_application` possibly containing the current application | CE-3, CE-5 | `DAYS_DECISION` maximum −1 (STEP 1.6 evidence) |
| CS-10 | `DAYS_LAST_DUE_1ST_VERSION` positive values | CE-3, CE-4 | 318,256 positive values, 93,864 of them equal to `365243` (STEP 1.6 evidence) |
| CS-11 | other `previous_application` date columns | CE-3 | every positive value equals `365243` (STEP 1.6 evidence) |
| CS-12 | `installments_payments` date columns | CE-3 | all values ≤ −1 (STEP 1.6 evidence); D4 |
| CS-13 | `POS_CASH_balance` and `credit_card_balance` `MONTHS_BALANCE` | CE-3 | maximum −1 (STEP 1.6 evidence) |
| CS-14 | same person under several `SK_ID_CURR` | CE-5 | `NOT_TESTABLE` (OD-L) |
| CS-15 | identical applications with different outcomes | CE-5 | N2 deferred, not executed (§19.3) |
| CS-16 | identifiers (`SK_ID_*`) | CE-5 | recorded as identifiers; no eligibility statement |
| CS-17 | `previous_application` status columns | CE-2 | decision before the application; observation time of the status unpublished |

## 19. Proposed evidence-register schema

### 19.1. One assessment per constituent column and dimension

`[OWNER-LOCKED]` C1 of 2026-09-29 — the constituent column is the base evidence unit (§8). A
candidate holds one or more constituent columns. Each constituent column has one OUTCOME assessment
and one AVAILABILITY assessment. A candidate-level summary is optional and derived.

`[OWNER-LOCKED]` R1 of 2026-09-29 — CS-15 is a predefined column-set structural/key evidence unit. Its
constituent set is not expanded into independent semantic assessments. It is one assessment unit for
the structural/key evidence question, not one physical column. It generates no leakage conclusion
merely because it is an identifier or key set.

`[OWNER-LOCKED]` R2 of 2026-09-29 — the same physical column may participate in more than one candidate
evidence unit only when all three conditions hold:

- the evidence question is different;
- the measurement or procedure is explicitly defined;
- provenance is independently traceable.

`[CONSEQUENCE]` A status is never shared by implication between units that reference the same physical
column. No candidate reuses another candidate's status.

`[PROPOSED]` Fields, made concrete in the execution plan:

```
candidate:    candidate_id · evidence_class · constituents · summaries
constituent:  constituent_id · table · column · grain · key · related_discrepancies
assessment:   dimension · checks · leakage_assessment_status · interpretation_boundary ·
              confounders · external_source · unresolved_note
check:        reference_phrase · evidence_level · evidence_basis · consistency_status ·
              consistency_test · numbers · population · calculation
summary:      status_profile · uniform_status · phase2_question
```

| Field | Constraint |
|---|---|
| `dimension` | `OUTCOME` or `AVAILABILITY`; an assessment built on structural/key evidence names the dimension it could carry |
| `evidence_level` | §6 values only |
| `consistency_status` | §7 values only |
| `leakage_assessment_status` | §8 values only; exactly one per assessment; never replaces the two axes |
| `evidence_basis` | verbatim quote or documented source; mandatory for DIRECT, SUPPORTED, INFERRED |
| `numbers` | every number labelled `REUSED` or `NEW` under §14; a derived calculation, if any, is labelled as such, with its formula and operands |
| `interpretation_boundary` | what the assessment does **not** establish |
| `unresolved_note` | mandatory for UNRESOLVED, CONFLICT, SIGNAL_NOT_EXCLUDED and NOT_ASSESSABLE |
| `related_discrepancies` | STEP 1.6 codes D1–D8 where relevant; the discrepancy status is never changed |
| `status_profile` | every status present among the constituents, with the constituents that hold it |
| `uniform_status` | present only when every constituent has the same status; a summary never shows one status for constituents that differ (C1) |
| `phase2_question` | a question handed to PHASE 2; **never** a recommendation |

### 19.2. Unresolved-items section

`[PROPOSED]` Each unresolved item records: what is unknown · which evidence is missing · which
candidates depend on it · whether external escalation was opened.

### 19.3. N2 — PENDING / DEFERRED

`[OWNER-LOCKED]` P4 of 2026-09-29 — the brainstorm measurement *"duplicate rows in
`application_train` after excluding both `SK_ID_CURR` and `TARGET`"* is **deferred**. Its status is
**PENDING / DEFERRED**:

- it is **not approved**;
- it is **not executed in STEP 1.7** unless the Owner separately approves it later;
- it is **not part of the STEP 1.7 implementation scope**, and the execution plan must not include
  it, explicitly or silently.

Kept for traceability — the methodological review written before the deferral:

| Aspect | Content |
|---|---|
| Why it might be relevant | STEP 1.2 found 0 duplicates after excluding `SK_ID_CURR` only; that comparison **included** TARGET. Two applications identical in every other column but with different TARGET would not be counted. N2 would count identical applications regardless of their label |
| Why it might be unnecessary | STEP 1.2 already shows 0 identical rows when TARGET is included. Identical feature vectors are a data-quality and structural question rather than a leakage signal. The answer would change no STEP 1.7 status unless PHASE 2 decides how to use it |
| Leakage question it would answer | could the same application appear as several rows, so that information about one row's outcome is carried by another row that may land on the other side of the PHASE 2 split (structural carrier, CS-15) |
| Grain | one row of `application_train` = one application; comparison over all columns except `SK_ID_CURR` and `TARGET` |
| Boundary risks | (a) it must not read TARGET, which is enforceable by excluding the column at read time; (b) whole-row comparison across 120 columns is a data-quality check that could drift into cleaning or deduplication, which belongs to PHASE 2; (c) a non-zero count could tempt a keep/drop reading, which OD-H forbids |

## 20. Provenance requirements

`[CONSEQUENCE]` As in STEP 1.6:

- **Per constituent assessment:** the §19.1 fields, with every number labelled under §14.
- **Per reused number:** evidence file, commit and JSON key; the validator re-reads the file.
- **Artifact level:**
  - SHA-256 of the 8 raw files, the script, the frozen common module, the dictionary and every reused
    evidence file;
  - Python, pandas and numpy versions; `BUILD_DATE`;
  - raw integrity; the label `DESCRIPTIVE ONLY — NON-PARAMETER`;
  - input and output manifest; the paths of this contract and of the plan.

## 21. Validation philosophy

`[CONSEQUENCE]` STEP 1.6 validation principles carried over:

- four layers L1–L4;
- gates written as conditions, not expected results;
- `NOT_APPLICABLE` is reported with a reason and is never a fake PASS;
- the final summary separates `PASS`, `FAIL` and `NOT_APPLICABLE`;
- no gate exists only to raise the count;
- a validator error is investigated before any artifact is changed (STEP 1.6 contract §19, hard stop 17).

`[PROPOSED]` Invariants specific to STEP 1.7 that the plan must turn into gates:

| # | Invariant |
|---|---|
| V1 | the TARGET column is never read (static check of every read of `application_train`) |
| V2 | no model, split or scoring library is imported; no `train_test_split` |
| V3 | no subtraction and no ordering comparison between two column accesses (OD-G) |
| V4 | every constituent assessment carries both axes **and** the status; the status never replaces an axis; a candidate summary never collapses constituents that differ (C1) |
| V5 | evidence axis and consistency axis independent — structural, implementation and diagnostic layers as in STEP 1.6 |
| V6 | no keep, drop, selection, "safe" or "leak-free" wording in the report outside the boundary statements |
| V7 | no numeric leakage threshold anywhere in the outputs |
| V8 | every `SIGNAL_OBSERVED` assessment has the evidence fields its class requires |
| V9 | every REUSED number matches its committed source and is itself a committed measurement, never an arithmetic reconstruction (P3) |
| V10 | `365243` keeps `[CHƯA XÁC ĐỊNH]`; D1–D8 statuses are cited, never changed |
| V11 | exactly 0 figures |
| V12 | N2 is not executed: no duplicate comparison of `application_train` rows excluding `SK_ID_CURR` and `TARGET` appears in the implementation (P4) |
| V13 | `BUILD_DATE` appears only in provenance metadata, never as an analytical input (P5) |

## 22. Determinism requirements

`[CONSEQUENCE]` As in STEP 1.6:

- an explicit `BUILD_DATE` constant; the clock, host, PID and absolute paths never appear;
- sorted iteration; `pd.Index` for key sets; JSON with `sort_keys=True` and `allow_nan=False`;
- 3 builds with `PYTHONHASHSEED` `0 → 1 → 0`, byte-identical report and evidence;
- raw integrity 8/8 before and after every run;
- English number formatting.

`[OWNER-LOCKED]` P5 of 2026-09-29 — `BUILD_DATE = "2026-09-29"`. It is **provenance metadata only**:
it is never used as an analytical input, and never as evidence for temporal semantics. In
particular, it is not an anchor for converting day or month offsets to calendar dates, which F3
forbids anyway.

## 23. Mutation-test expectations

`[PROPOSED]` Each invariant of §21 has at least one mutation case that must turn its gate to FAIL.
Minimum set:

- inject a read of TARGET;
- inject a model-library import;
- inject `train_test_split`;
- inject a subtraction and an ordering comparison between two columns;
- inject an unlisted aggregation;
- remove an axis field from an assessment's check;
- mark an assessment `SIGNAL_OBSERVED` without its evidence fields;
- add keep, drop, "safe" or "leak-free" wording to the report;
- add a numeric threshold;
- call `365243` a sentinel;
- change a REUSED number;
- label an arithmetic reconstruction `REUSED`;
- inject the N2 duplicate comparison;
- read `BUILD_DATE` inside an analytical computation;
- add a Vietnamese-style number;
- add a figure.

Plus an unmodified baseline that must PASS.

## 24. Artifact boundary

`[OWNER-LOCKED]` Intended artifacts; none is created by this contract except the contract itself:

| # | File | Role |
|---|---|---|
| 1 | `plans/260925-roadmap-phase-0-10/execution-contract-step-1-7.md` | this contract |
| 2 | `plans/260925-roadmap-phase-0-10/execution-plan-step-1-7.md` | execution plan, after Owner review |
| 3 | `scripts/leakage_evidence.py` | `build` / `validate`, `--out-dir` |
| 4 | `docs/06-leakage-evidence.md` | report |
| 5 | `docs/evidence/06-leakage-evidence/evidence.json` | evidence |

No figure artifact (OD-J). `scripts/khao_sat_chung.py` stays frozen.

## 25. PHASE 2 boundary

`[OWNER-LOCKED]` OD-I:

- STEP 1.7 establishes evidence about raw-column semantics, temporal availability and structural
  leakage signals.
- PHASE 2 performs feature construction, the feature-level leakage audit, and the leakage threshold
  and its application (`plan.md` PHASE 2 "Audit rò rỉ dữ liệu"; `[CHƯA CHỐT]` entry 1).
- STEP 1.7 does **not** determine final feature eligibility.
- STEP 1.7 does **not** define the leakage threshold.
- STEP 1.7 does not duplicate or replace the PHASE 2 audit.

`[OBSERVED]` Existing governance context, recorded and **not** resolved here. The leakage
investigation gate of DEC-030 belongs to PHASE 3. The phase that fixes its 7-table threshold is
worded two ways:

- `plan.md` PHASE 3, "Cổng an toàn rò rỉ": *"Ngưỡng cụ thể cho phạm vi 7 bảng sẽ chốt ở đầu
  PHASE 3."*
- DEC-030, updated by the Owner on 2026-09-26, and `[CHƯA CHỐT]` entry 1: **PHASE 2**, "không phải
  PHASE 3 như ghi nhận ban đầu".

STEP 1.7 neither edits `plan.md` nor chooses between the two wordings.

## 26. Known unresolved items

| # | Item | Source |
|---|---|---|
| U1 | `DAYS_*` sign convention not published; not inferred from `MONTHS_BALANCE` (P2) | STEP 1.6; §10 |
| U2 | outcome window: X and Y of the TARGET description not published | §5 |
| U3 | `365243` semantic status `[CHƯA XÁC ĐỊNH]` | STEP 1.6 OD-8 |
| U4 | observation time of "Current" bureau columns | CS-06 |
| U5 | availability time and construction of `EXT_SOURCE_1/2/3` | CS-01 |
| U6 | meaning of `MONTHS_BALANCE = 0` in `bureau_balance` | D1; CS-07 |
| U7 | whether all `application_train` `DAYS_*` share one reference instant | D6 |
| U8 | same person under several `SK_ID_CURR` | OD-L; CS-14 |
| U9 | STEP 1.6 discrepancies D1–D8, all `UNRESOLVED` | STEP 1.6 registry |
| U10 | N2 — PENDING / DEFERRED; not executed in STEP 1.7 (P4) | §19.3 |
| U11 | leakage-threshold phase wording: `plan.md` PHASE 3 versus DEC-030 PHASE 2 | §25 |

## 27. Owner decision record

### 27.1. Methodology decisions of 2026-09-29

| ID | Decision | Applied in |
|---|---|---|
| OD-A | two separate leakage dimensions: outcome-related, and temporal / information-availability | §5 |
| OD-B | reference point = the current application as the dictionary names it; no reconstructed decision date | §9 |
| OD-C | no TARGET in new measurements; no target-conditioned diagnostics; STEP 1.2 evidence only as cited provenance | §13 |
| OD-D | `DAYS_*` sign: never DIRECT without explicit authority; INFERRED only with documented support; otherwise UNRESOLVED | §10 |
| OD-E | STEP 1.6 evidence and consistency axes reused; a separate status may exist but never replaces them | §6–§8 |
| OD-F | a future position is not leakage by itself; scheduled versus realized | §11 |
| OD-G | no row-wise ordering comparison or difference between two temporal columns | §17 |
| OD-H | output = evidence register and unresolved documentation; no keep/drop, selection, safety or threshold | §3, §8 |
| OD-I | STEP 1.7 = raw-column evidence; PHASE 2 = feature construction, feature-level audit, threshold | §25 |
| OD-J | 0 figures | §24 |
| OD-K | external sources only under the STEP 1.6 escalation policy | §15 |
| OD-L | same-person linkage `NOT_TESTABLE`; no identity inference; DEC-041 unchanged | §12 |

### 27.2. Contract-review decisions of 2026-09-29

| ID | Decision | Outcome | Applied in |
|---|---|---|---|
| P1 | four leakage-assessment statuses, per constituent column and dimension as reconciled by C1; `NO_SIGNAL_OBSERVED` is not leak-free, not safe, not an approved feature, not a guarantee against later leakage | **APPROVED** | §8 |
| P2 | `MONTHS_BALANCE` semantics are not used to infer the `DAYS_*` sign; no transfer of meaning between variable families | **REJECTED** | §10 |
| P3 | an arithmetic reconstruction is never `REUSED`; direct measurement as `NEW` preferred; otherwise an explicit derived calculation, not committed evidence; no new provenance class | **APPROVED** | §14 |
| P4 | N2 — PENDING / DEFERRED; not executed in STEP 1.7 unless separately approved | **DEFERRED** | §19.3 |
| P5 | `BUILD_DATE = "2026-09-29"`, provenance metadata only | **APPROVED** | §22 |
| P6 | CE-1 … CE-7 as evidence classes and CS-01 … CS-17 as candidate leakage signals; not leakage verdicts | **APPROVED WITH BOUNDARY** | §18 |
| Architecture lock | OUTCOME and AVAILABILITY are the two primary dimensions; structural/key evidence is an evidence layer, not a third dimension | **LOCKED** | §5 |

`[CONSEQUENCE]` None of these creates a DEC. DEC stays 48, `DEC-049+` stays 0, and no
`[CHƯA CHỐT]` entry is filled. Every boundary of §27.1 is unchanged.

### 27.3. Reconciliation decisions of 2026-09-29

Methodological clarifications made at the planning review. None is a DEC.

| ID | Decision | Outcome | Applied in |
|---|---|---|---|
| C1 | column-level assessment: the constituent column is the base evidence unit; a candidate-level summary preserves every constituent status and never collapses heterogeneous evidence; CS-01 … CS-17 stay the candidate taxonomy | **APPROVED** | §8, §18, §19.1, §20, §21, §23 |
| C2 | *"first due"* is a temporal-event example only; realized or post-outcome status needs explicit source evidence | **APPROVED** — rejects the automatic realized reading | §11 |
| C3 | `bureau_balance` `MONTHS_BALANCE = 0` is not an established application reference point; no transfer from `POS_CASH_balance` | **APPROVED** — rejects the reference-point reading | §10, §18 (CE-7) |
| R1 | CS-15 is a predefined column-set structural/key evidence unit, not expanded into independent semantic assessments | **APPROVED WITH EXPLICIT BOUNDARY** | §8, §19.1 |
| R2 | a physical column may serve more than one candidate only with a different question, an explicit procedure and independently traceable provenance; no status shared by implication | **APPROVED** | §8, §19.1 |
| R3 | an OUTCOME absence rule may exist in the framework, but no external source is opened merely to produce an OUTCOME `NO_SIGNAL_OBSERVED` result | **APPROVED** | §15; execution plan |
| R4 | the §11 separation of as-of-application information, unresolved temporal events and explicitly realized events is kept | **APPROVED** | §11 |

`[CONSEQUENCE]` The plan-review decisions Q1–Q8, E1–E4 and A1–A5 are recorded in the execution plan.
§11 cites Q5 and A4 because its example wording follows them.

### 27.4. Open points

None of P1–P6, C1–C3 or R1–R4 remains open. N2 is deferred and is not an open point of this STEP. Items still
labelled `[PROPOSED]` — the §11 wording classes, the §19 register fields, the §21 invariants and the
§23 mutation set — are made concrete in the execution plan and reviewed with it.

## 28. Execution status

Approved by the Owner on 2026-09-29; planning stage authorized; `ck cook` not authorized.

| Item | Status |
|---|---|
| `ck brainstorm` | complete |
| Owner methodology review | complete — OD-A … OD-L |
| Owner contract review | complete — P1–P6 and the architecture lock |
| Reconciliation at the planning review | complete — C1–C3 and R1–R4 applied in this revision |
| Execution contract | **approved — this document** |
| N2 | PENDING / DEFERRED — not executed |
| `ck plan` | authorized 2026-09-29 |
| `ck cook` | not run; not authorized |
| Implementation artifacts | none created |
| Commit / push | none |
| STEP 1.8 | not started |
