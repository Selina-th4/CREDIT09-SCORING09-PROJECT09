# STEP 1.7 Execution Plan — Leakage Evidence

**Status:** `[PROPOSED]` — draft revised on 2026-09-29 with the Owner decisions Q1–Q8, E1–E4, C1–C3,
R1–R4, A1–A5 and the status-framework rule; awaiting Owner approval. `ck cook` is **not** authorized.
**Execution contract:** [`execution-contract-step-1-7.md`](execution-contract-step-1-7.md) — approved by the
Owner on 2026-09-29: OD-A … OD-L, P1–P6, the architecture lock, C1–C3 and R1–R4
**`BUILD_DATE`:** `2026-09-29` — P5, provenance metadata only; the clock is never read
**Baseline (at drafting):** `HEAD = origin/main = 4f534b7` · DEC 48 · `DEC-049+` 0 · `[CHƯA CHỐT]` 8
**Order:** `1.6` **closed** → `1.7` → `1.8`. No auto-chain to 1.8.

---

## Document control

| Item | Value |
|---|---|
| Language | English — project convention from STEP 1.6 onward; a documentation convention, not a DEC |
| Contract pinned | SHA-256 `ce061cf95147b5208dded62517f65e9dcb09b9cfd5bf2103c748a725d62cff5c`, untracked. Any further contract edit invalidates this plan until it is re-pinned |
| Pin history | `5a73f8f2…dcfcdf` first draft → `886d5e3c…af10` E1 status edit, status line and §28 only → `1d2d8119…0b21` C1–C3 reconciliation → `ce061cf9…f5c` R1–R4 boundaries |
| Derived from | the contract; the STEP 1.6 contract, plan, report and evidence where the contract cites them; `nhat-ky-thuc-thi.md` and `plan.md` for dependency and governance context only |
| Planning-gate decisions | numbered OD-1 … OD-8 in the Owner's planning instruction. This plan writes them **PGD-1 … PGD-8** because `OD-1 … OD-18` already identify STEP 1.6 contract decisions |
| Execution stages | **EXEC-1 … EXEC-14**, never "Phase N"; the roadmap PHASE 0–11 is not touched |
| Open before cook | no open methodological point (§18.3); Owner approval of this plan |

| Planning-gate decision | Content | Where applied |
|---|---|---|
| PGD-1 | exactly two dimensions, OUTCOME and AVAILABILITY; temporal and structural/key evidence are layers | §6.5, §8 |
| PGD-2 | each candidate assessed independently; no inference from names, prefixes, suffixes or intuitive semantics; trace candidate → raw observation → authoritative evidence → assessment | §6.1, §8 |
| PGD-3 | no reconstructed decision, approval, contract-start or outcome date | §8.1, §14 |
| PGD-4 | no numerical leakage threshold; the `plan.md` / DEC-030 threshold-phase wording is not resolved | §2, §14, gate L4.7 |
| PGD-5 | no new TARGET measurement; STEP 1.2 TARGET results only as committed context | §6.3, gates L4.9, L4.7 |
| PGD-6 | no KEEP, DROP, SAFE, UNSAFE, APPROVED FEATURE, REJECTED FEATURE or equivalent | §8.8, gate L4.6 |
| PGD-7 | execution order — `[PROPOSED]` until this plan is reviewed | §5 |
| PGD-8 | exact measurement set for CS-01 … CS-17 — `[PROPOSED]` | §6 |

| Owner decision (2026-09-29) | Content | Where applied |
|---|---|---|
| Q1 | **REJECTED** — no OUTCOME absence inferred from the TARGET description; rule ON1 removed | §8.1, §8.3, gate L3.10 |
| Q2 | **APPROVED** — "Current" without an established reference instant is insufficient timing evidence, not a signal | §8.2 |
| Q3 | **APPROVED** — each table's `MONTHS_BALANCE` uses only its own description | §8.2, gate L3.10 |
| Q4 | **APPROVED WITH CONDITION** — zero is read as the reference point only where that column's own evidence explicitly says so; no universal rule | §8.2, §8.3, gate L3.10 |
| Q5 | **REJECTED** — no `REALIZED` class from names or weak semantic intuition | §8.2, gate L3.1 |
| Q6 | **APPROVED** — constituent sets grounded in dictionary wording or the committed STEP 1.6 classification | §6.1 |
| Q7 | **REJECTED** — no precedence rule; constituent statuses kept; a summary never erases a status | §6.5, §8.4, §8.5, gate L3.4 |
| Q8 | **APPROVED** — 14 stages as structure; each gate and mutation case needs its own purpose and target; the count is not evidence of quality | §5, §9, §10 |
| E1 | contract status reconciled by a minimal status edit | Document control |
| E2 | N-02 … N-06 are direct raw measurements; no arithmetic reconstruction is labelled REUSED | §6.2, §7.1 |
| E3 | candidate → constituents → OUTCOME and AVAILABILITY assessments → optional candidate summary | §6.5 |
| E4 | `value > 0 AND value != 365243` is a direct measurement, never a leakage conclusion | §6.2 |
| C1 | **APPROVED** — the constituent column is the base evidence unit; the contract's P1, §18, §19.1, §20, §21 and §23 wording is reconciled | §1, §6.1, §6.5, §8.4, §8.5 |
| C2 | **APPROVED** — *"first due"* is a temporal-event example only; realized status needs explicit source evidence (contract §11) | §8.2 |
| C3 | **APPROVED** — `bureau_balance` `MONTHS_BALANCE = 0` is not an established reference point; no transfer from `POS_CASH_balance` (contract §10, CE-7) | §8.2, §8.6 |
| R1 | **APPROVED WITH EXPLICIT BOUNDARY** — CS-15 is a predefined column-set structural/key evidence unit, not expanded into independent semantic assessments (contract §19.1) | §1, §6.1, §8.1 |
| R2 | **APPROVED** — a physical column may serve more than one candidate only with a different question, an explicit procedure and independently traceable provenance; no status shared by implication (contract §19.1) | §6.1, §6.5, gate L3.1 |
| R3 | **APPROVED** — OA1 may exist in the framework, but no external source is opened merely to produce an OUTCOME `NO_SIGNAL_OBSERVED` result | §8.3 |
| R4 | **APPROVED** — the contract §11 separation of as-of-application information, unresolved temporal events and explicitly realized events is kept | §8.2 |
| SF | status framework: all four statuses stay permitted in both dimensions; a status no current rule produces is not thereby forbidden; no evidence is manufactured for any status | §8.1, §8.3, gate L3.2 |
| A1 | conservative — no reference point inferred from the `DAYS_CREDIT` or `DAYS_DECISION` descriptions | §8.2, §8.6 |
| A2 | conservative — no application timing inferred from the credit-card "-1" statement alone | §8.3, §8.6 |
| A3 | conservative — no realized timing inferred from the word "made" alone | §8.2 |
| A4 | conservative — no availability inferred merely because a variable is described as scheduled or expected | §8.2, §8.3 |
| A5 | CS-16 stays in the structural/key registry; no leakage inferred from an identifier or key role | §6.1, §8.3 |

**Label legend.**

| Label | Meaning |
|---|---|
| `[OWNER-LOCKED]` | decided by the Owner — in the contract, the planning instruction or the plan review |
| `[CONSEQUENCE]` | follows from a locked decision or an existing governance rule |
| `[OBSERVED]` | measured or observed fact, with its committed source |
| `[PROPOSED]` | proposed by this plan; binding only after Owner review |
| `[OWNER REVIEW REQUIRED]` | a point this plan cannot decide; listed in §18.3 |
| `[CHƯA CHỐT]` · `[CHƯA XÁC ĐỊNH]` | kept verbatim, as in the contract |

**Number format.** English, e.g. `1,716,428`, `−2,922`. Committed values are unchanged.

---

## 1. Scope

`[OWNER-LOCKED]` STEP 1.7 produces **raw-column-level leakage evidence** (contract §1, OD-I):

| Item | Content |
|---|---|
| Dimensions | OUTCOME · AVAILABILITY (contract §5) |
| Candidates | CS-01 … CS-17 — the approved candidate taxonomy (contract §18) |
| Assessment units | **39 constituent columns** (C1) **+ 1 predefined column-set structural/key unit** (CS-15, R1) **= 40 assessment units** (§6.1) |
| Assessments | **80 dimension assessments** — each assessment unit assessed once for OUTCOME and once for AVAILABILITY |
| Candidate summaries | **34** — 17 × 2, derived from constituent statuses only; never a status of their own (C1, §8.5) |
| Evidence classes | CE-1 … CE-7 (contract §18) |
| Also produced | unresolved items, the D1–D8 cross-reference, provenance |
| Raw data read | `previous_application.csv`, six columns, for six NEW counts (§6.2). No other raw table is read as data |
| Status | one of `NO_SIGNAL_OBSERVED` · `SIGNAL_OBSERVED` · `SIGNAL_NOT_EXCLUDED` · `NOT_ASSESSABLE` per assessment (P1); all four permitted in both dimensions (SF) |

## 2. Non-scope

`[OWNER-LOCKED]` Not done in STEP 1.7:

- no feature construction or aggregation into features, and no feature-level leakage audit (OD-I);
- no leakage threshold of any kind, and no resolution of the threshold-phase wording between `plan.md`
  PHASE 3 and DEC-030 (PGD-4);
- no TARGET read, no bad rate, AUC, Gini, IV, WOE, MI or target-conditioned test (OD-C, PGD-5);
- no OUTCOME absence inferred from the TARGET description (Q1);
- no model, split, Holdout, tuning, SHAP or feature selection;
- no keep, drop, safe, leak-free, approved or rejected statement (OD-H, PGD-6);
- no N2 — it is **PENDING / DEFERRED** (P4) and has no execution path in this plan, optional or hidden;
- no new candidate beyond CS-01 … CS-17; no proxy measurement for a constituent that cannot be measured;
- no universal zero rule (Q4); no `REALIZED` class without explicit wording (Q5, C2); no transfer of
  `MONTHS_BALANCE` meaning between tables (Q3, C3); no availability inferred from scheduled or
  expected wording alone (A4); no leakage inferred from an identifier or key role (A5);
- no single status for a candidate whose constituents differ (Q7, C1);
- no expansion of CS-15 into independent semantic assessments (R1); no status shared by implication
  between units that reference the same physical column (R2);
- no change to D1–D8, to the status of `365243`, or to the `DAYS_*` sign reading;
- no STEP 1.8 work.

## 3. Dependency inputs

### 3.1. Prerequisites

| # | Condition | State at drafting |
|---|---|---|
| 1 | STEP 1.6 closed | technical commit `224c3c6`, bookkeeping commit `4f534b7`, pushed |
| 2 | STEP 1.7 contract approved | approved 2026-09-29; reconciled with C1–C3 |
| 3 | Frozen `scripts/khao_sat_chung.py` | SHA-256 `a0d19bd42aa66c5cff16f89b2cc4de14e2875ff66d3ac0b9810d898fd513f4ff` |
| 4 | Raw data integrity | 8/8 against `data/raw/CHECKSUMS.txt` |
| 5 | Governance | DEC 48 · `DEC-049+` 0 · `[CHƯA CHỐT]` 8 |

### 3.2. Pinned inputs

| Input | Role | Commit | SHA-256 |
|---|---|---|---|
| `docs/tu-dien-du-lieu.md` | verbatim descriptions, evidence axis | — | `3b78e35f89c381180d48fcf02f157b1f9767f7aef229894c8f7250bbce3e03f8` (same as STEP 1.6 provenance) |
| `docs/evidence/01-khao-sat-application-train/evidence.json` | REUSED numbers | `cd91980` | `6d62d55c56bedf37d5a7a5cc61f467abce9bbe8dd791953f76d1db119e6526d5` |
| `docs/evidence/02-khao-sat-bureau/evidence.json` | REUSED numbers | `0cb5627` | `b8d8ecb17b44b364880c3270ec5297f65d47e0d72ebc0c2a9d70321e8dfa7db8` |
| `docs/evidence/03-khao-sat-previous/evidence.json` | REUSED numbers | `18e5436` | `b9348465daa2b73761406681f5f09b80f8a7c6d147a65c13afcca6f0ef847cb2` |
| `docs/evidence/04-khao-sat-pos-card/evidence.json` | REUSED numbers | `e851ba7` | `1146b795792ca5f59ccd15dad12ca754332d78446703cb1f23d2f4e48a2576ce` |
| `docs/evidence/05-temporal-semantics/evidence.json` | REUSED numbers, carried axes, D1–D8 | `224c3c6` | `6f5e4b271ef441ea3d1b6965fffcee1668bb8b2feca577757ed18d036f2d9983` |
| `data/raw/previous_application.csv` | the only raw data read | — | per `CHECKSUMS.txt` |
| `src/loading.py`, `src/config.py` | `RAW_FILE_SPECS`, `verify_raw_data()`, constants | — | read only |

`[CONSEQUENCE]` `application_train.csv` is **never opened as data**. Every `application_train` number in this
plan is REUSED from evidence 01.

## 4. Artifact list

`[OWNER-LOCKED]` Contract §24, unchanged:

| # | File | Created in | Role |
|---|---|---|---|
| 1 | `plans/260925-roadmap-phase-0-10/execution-contract-step-1-7.md` | contract stage | contract |
| 2 | `plans/260925-roadmap-phase-0-10/execution-plan-step-1-7.md` | this stage | this plan |
| 3 | `scripts/leakage_evidence.py` | cook | `build` / `validate` modes, `--out-dir` argument |
| 4 | `docs/06-leakage-evidence.md` | cook | report |
| 5 | `docs/evidence/06-leakage-evidence/evidence.json` | cook | evidence |

No figure (OD-J). `scripts/khao_sat_chung.py` stays frozen; any helper it lacks, including the English
number formatter, is written inside `scripts/leakage_evidence.py`.

## 5. Execution stages

`[OWNER-LOCKED]` Q8 approves the 14 stages as planning structure. PGD-7's twelve items are all covered.
Items 6–7 run **before** items 4–5 because the two assessments consume the evidence-layer checks.

| Stage | Content | PGD-7 item | Gates |
|---|---|---|---|
| **EXEC-1** | Pre-checks: raw integrity, `git status`, baseline, pinned SHA-256 of the five evidence files, the dictionary, the contract and the frozen module | — | L1.1 (pre), L1.2–L1.4 |
| **EXEC-2** | Constituent registry inventory: load the fixed registry of §6.1 and the wording classes of §8.2, with verbatim phrases. Reads descriptions only, **no data** | 1 | L2.2, L2.3, L3.1 |
| **EXEC-3** | Raw-source measurements: read six columns of `previous_application.csv`; compute the six NEW counts of §6.2. The only raw read | 2 | L2.1 |
| **EXEC-4** | Evidence reconciliation: resolve every REUSED number of §6.3 from its pinned file; carry STEP 1.6 axes for identical claims; attach D1–D8 | 3 | L3.12–L3.15 |
| **EXEC-5** | Temporal evidence checks per constituent: wording checks and single-column observation checks (§8.3) | 7 | L3.9–L3.11 |
| **EXEC-6** | Structural/key evidence checks per constituent: zero-offset checks under the Q4 condition, key context, `NOT_TESTABLE` structural questions (§8.3) | 6 | L3.3 |
| **EXEC-7** | OUTCOME assessment of every constituent (§8.4) | 4 | L3.2, L3.4 |
| **EXEC-8** | AVAILABILITY assessment of every constituent (§8.4); derive the candidate summaries of both dimensions (§8.5) | 5 | L3.2, L3.4–L3.8 |
| **EXEC-9** | Provenance assembly; write `evidence.json`; render the report | 8, 12 | L4.1–L4.7, L4.15–L4.20 |
| **EXEC-10** | Validation: all 46 gates, including AST and independence gates; raw post-check | 9 | all of §9 |
| **EXEC-11** | Determinism: three builds | 10 | §11 |
| **EXEC-12** | Mutation tests | 11 | §10 |
| **EXEC-13** | Final report review packet for the Owner: gate summary `PASS · FAIL · NOT_APPLICABLE`, assessment and summary tables, unresolved list. No commit | 12 | — |
| **EXEC-14** | Bookkeeping and checkpoint commits — **only with Owner permission** | — | — |

`[CONSEQUENCE]` EXEC-2 reads no data and EXEC-3 is the only data read. Keeping them apart applies the
STEP 1.6 implementation-independence principle to the execution flow.

## 6. Measurement registry design

### 6.1. Constituent registry

`[OWNER-LOCKED]` C1 — the constituent column is the base evidence unit. Q6 — every constituent set rests
on dictionary wording, on the committed STEP 1.6 classification, or on the contract's own naming; none
rests on a name pattern alone.

`[OWNER-LOCKED]` R1 — CS-15 is a predefined column-set structural/key evidence unit. Its constituent set
is not expanded into independent semantic assessments. It is one assessment unit for the
structural/key evidence question, not one physical column.

| ID | Constituents | # | Table | Grain | Class | Basis |
|---|---|---:|---|---|---|---|
| CS-01 | `EXT_SOURCE_1`, `EXT_SOURCE_2`, `EXT_SOURCE_3` | 3 | `application_train` | application | CE-6 | the three descriptions "Normalized score from external data source" |
| CS-02 | `OBS_30_CNT_SOCIAL_CIRCLE`, `DEF_30_CNT_SOCIAL_CIRCLE`, `OBS_60_CNT_SOCIAL_CIRCLE`, `DEF_60_CNT_SOCIAL_CIRCLE` | 4 | `application_train` | application | CE-1, CE-6 | the four descriptions "How many observation of client's social surroundings …" |
| CS-03 | `AMT_REQ_CREDIT_BUREAU_HOUR`, `_DAY`, `_WEEK`, `_MON`, `_QRT`, `_YEAR` | 6 | `application_train` | application | CE-2 | the six descriptions "Number of enquiries to Credit Bureau about the client …" |
| CS-04 | `DAYS_CREDIT_UPDATE` | 1 | `bureau` | bureau credit | CE-3 | contract |
| CS-05 | `DAYS_CREDIT_ENDDATE` | 1 | `bureau` | bureau credit | CE-4 | contract |
| CS-06 | `AMT_CREDIT_SUM`, `AMT_CREDIT_SUM_DEBT`, `AMT_CREDIT_SUM_LIMIT`, `AMT_CREDIT_SUM_OVERDUE`, `CREDIT_ACTIVE` | 5 | `bureau` | bureau credit | CE-2, CE-6 | the four `bureau` descriptions that begin with "Current", plus `CREDIT_ACTIVE`, named by the contract |
| CS-07 | `MONTHS_BALANCE` | 1 | `bureau_balance` | credit-month | CE-7 | contract |
| CS-08 | `DAYS_CREDIT` (records at 0) | 1 | `bureau` | bureau credit | CE-5 | contract context |
| CS-09 | `DAYS_DECISION` (records at 0) | 1 | `previous_application` | previous application | CE-3, CE-5 | contract context |
| CS-10 | `DAYS_LAST_DUE_1ST_VERSION` | 1 | `previous_application` | previous application | CE-3, CE-4 | contract |
| CS-11 | `DAYS_DECISION`, `DAYS_FIRST_DRAWING`, `DAYS_FIRST_DUE`, `DAYS_LAST_DUE`, `DAYS_TERMINATION` | 5 | `previous_application` | previous application | CE-3 | the table's other STEP 1.6 group A columns (evidence 05) |
| CS-12 | `DAYS_INSTALMENT`, `DAYS_ENTRY_PAYMENT` | 2 | `installments_payments` | installment | CE-3 | the table's STEP 1.6 group A columns |
| CS-13 | `MONTHS_BALANCE` of `POS_CASH_balance`; `MONTHS_BALANCE` of `credit_card_balance` | 2 | two tables | credit-month | CE-3 | contract; one constituent per table (Q3) |
| CS-14 | `SK_ID_CURR` of `application_train` — the key under which the same-person question arises | 1 | `application_train` | customer | CE-5 | contract; `NOT_TESTABLE` (OD-L) |
| CS-15 | **predefined column-set structural/key unit**: all `application_train` columns except `SK_ID_CURR` and `TARGET` | 1 | `application_train` | application | CE-5 | contract; R1; the question is defined over the whole row; N2 deferred (P4) |
| CS-16 | `SK_ID_CURR` (`application_train`), `SK_ID_BUREAU` (`bureau`), `SK_ID_PREV` (`previous_application`) | 3 | three tables | per table | CE-5 | the key-defining descriptions "ID of loan in our sample", "Recoded ID of previous Credit Bureau credit …", "ID of previous credit in Home credit …"; structural/key evidence only (A5) |
| CS-17 | `NAME_CONTRACT_STATUS`, `CODE_REJECT_REASON` | 2 | `previous_application` | previous application | CE-2 | "Contract status (approved, cancelled, ...) of previous application"; "Why was the previous application rejected" |
| **Total** | 39 constituent columns + 1 predefined column-set structural/key unit | **40 assessment units** | | | | |

`[OWNER-LOCKED]` R2 — the same physical column may participate in more than one candidate evidence unit
only when the evidence question is different, the measurement or procedure is explicitly defined, and
provenance is independently traceable. Unit IDs are scoped to their candidate, e.g. `CS-14.C1` and
`CS-16.C1`. Two physical columns are shared in this registry:

| Physical column | Unit | Evidence question | Procedure | Provenance |
|---|---|---|---|---|
| `SK_ID_CURR` of `application_train` | CS-14.C1 | can one person appear under several `SK_ID_CURR`? | none permitted — `NOT_TESTABLE` (OD-L) | recorded as untestable; no number |
| `SK_ID_CURR` of `application_train` | CS-16.C1 | what does the key-defining identifier record, and is it unique? | REUSED uniqueness result | 01 · `F.khoa_duy_nhat` |
| `DAYS_DECISION` of `previous_application` | CS-09.C1 | do records sit at 0, possibly the current application? | REUSED rows at 0 and maximum; zero reading only under Q4, A1 | 03 · `bang.previous_application.D.DAYS_DECISION.so_bang_0` · `.max` |
| `DAYS_DECISION` of `previous_application` | CS-11.C1 | is the decision time available at the reference point? | wording class, REUSED sides of zero, NEW N-02 | 03 · `…DAYS_DECISION.count` · `.so_am` · `.so_bang_0`; 05; N-02 |

`[CONSEQUENCE]` Each unit has its own checks and its own status. No unit reads another unit's status or
checks, even when the physical column is the same.

### 6.2. NEW measurements — the complete list

`[OWNER-LOCKED]` E2 and E4. Six direct counts; nothing else is measured from raw data.

| ID | Constituent | Calculation | Population (denominator) | Direct / derived | Label |
|---|---|---|---|---|---|
| N-01 | CS-10 `DAYS_LAST_DUE_1ST_VERSION` | number of non-missing values `v` with `v > 0` and `v != 365243` | non-missing values, REUSED `997,149` | direct | NEW |
| N-02 | CS-11 `DAYS_DECISION` | same | REUSED `1,670,214` | direct | NEW |
| N-03 | CS-11 `DAYS_FIRST_DRAWING` | same | REUSED `997,149` | direct | NEW |
| N-04 | CS-11 `DAYS_FIRST_DUE` | same | REUSED `997,149` | direct | NEW |
| N-05 | CS-11 `DAYS_LAST_DUE` | same | REUSED `997,149` | direct | NEW |
| N-06 | CS-11 `DAYS_TERMINATION` | same | REUSED `997,149` | direct | NEW |

`[OWNER-LOCKED]` E4 — each count is **a measurement only**. It is recorded as a raw observation of its
constituent and is never itself a leakage conclusion or a trigger.

`[CONSEQUENCE]` P3 and E2 in practice:

- N-01 replaces the arithmetic reconstruction `318,256 − 93,864`; neither the reconstruction nor its
  result appears anywhere.
- N-02 … N-06 verify directly the contract's CS-11 context statement.
- Only the numerator is new. The denominator stays REUSED, so no committed number is re-measured.
- `365243` is counted as a value: it is not replaced, removed or interpreted (F4).
- **No derived calculation is planned.**

### 6.3. REUSED numbers

`[PROPOSED]` Key format: a dotted path into the pinned file. Evidence 05 stores lists, so it uses a
selector `list[field=value,…]`. Each number cites the file that **first committed** it; a number
STEP 1.6 itself reused is cited at the origin STEP 1.6 recorded. Every number is attached to its
constituent (C1).

| Candidate | Number | Value | File · key |
|---|---|---:|---|
| CS-01 | non-missing, `EXT_SOURCE_1` / `_2` / `_3` | 134,133 / 306,851 / 246,546 | 01 · `D.<column>.count` |
| CS-01 … CS-03 | rows of `application_train` | 307,511 | 01 · `A.so_dong` |
| CS-02 | non-missing, each constituent | 306,490 | 01 · `D.<column>.count` |
| CS-03 | non-missing, each constituent | 265,992 | 01 · `D.<column>.count` |
| CS-04 | non-missing · negative · zero | 1,716,428 · 1,715,806 · 605 | 02 · `bang.bureau.D.DAYS_CREDIT_UPDATE.count` · `.so_am` · `.so_bang_0` |
| CS-04 | positive | 17 | 05 · `inventory[table=bureau.csv,column=DAYS_CREDIT_UPDATE].raw_evidence[quantity=positive_rows].value` |
| CS-05 | non-missing · negative · zero | 1,610,875 · 1,007,389 · 883 | 02 · `bang.bureau.D.DAYS_CREDIT_ENDDATE.count` · `.so_am` · `.so_bang_0` |
| CS-05 | positive | 602,603 | 05 · `inventory[…DAYS_CREDIT_ENDDATE].raw_evidence[quantity=positive_rows].value` |
| CS-06 | non-missing, the four amounts | 1,716,415 · 1,458,759 · 1,124,648 · 1,716,428 | 02 · `bang.bureau.D.<column>.count` |
| CS-06 | `CREDIT_ACTIVE` frequencies | Closed 1,079,273 · Active 630,607 · Sold 6,527 · Bad debt 21 | 02 · `bang.bureau.E.CREDIT_ACTIVE.tan_so` |
| CS-07 | maximum · rows at 0 | 0 · 610,965 | 02 · `bang.bureau_balance.D.MONTHS_BALANCE.max` · `.so_bang_0` |
| CS-08 | non-missing · rows at 0 | 1,716,428 · 25 | 02 · `bang.bureau.D.DAYS_CREDIT.count` · `.so_bang_0` |
| CS-09 | non-missing · maximum · rows at 0 | 1,670,214 · −1 · 0 | 03 · `bang.previous_application.D.DAYS_DECISION.count` · `.max` · `.so_bang_0` |
| CS-10 | non-missing · negative · zero | 997,149 · 678,188 · 705 | 03 · `bang.previous_application.D.DAYS_LAST_DUE_1ST_VERSION.count` · `.so_am` · `.so_bang_0` |
| CS-10 | positive · equal to `365243` | 318,256 · 93,864 | 05 · `inventory[…].raw_evidence[quantity=positive_rows].value` · `value_365243.op1_frequency[table=previous_application.csv,column=DAYS_LAST_DUE_1ST_VERSION].count.value` |
| CS-11 | per constituent: non-missing · negative · zero | as committed | 03 · `bang.previous_application.D.<column>.count` · `.so_am` · `.so_bang_0` |
| CS-11 | per constituent: positive · equal to `365243` | as committed | 05 · as for CS-10 |
| CS-12 | per constituent: non-missing · maximum · zero | 13,605,401 / 13,602,496 · −1 · 0 | 03 · `bang.installments_payments.D.<column>.count` · `.max` · `.so_bang_0` |
| CS-13 | per constituent: maximum · rows at 0 | −1 · 0 | 04 · `bang.<table>.D.MONTHS_BALANCE.max` · `.so_bang_0` |
| CS-15 | duplicate rows excluding only `SK_ID_CURR` — **context only** | 0 | 01 · `F.trung_lap_bo_id` |
| CS-16 | `SK_ID_CURR` unique · distinct `SK_ID_BUREAU` · distinct `SK_ID_PREV` | true · 1,716,428 · 1,670,214 | 01 · `F.khoa_duy_nhat` · 02 · `K.K3_cardinality` · 03 · `K.K3_cardinality` |
| CS-17 | frequencies of both constituents | 4 and 9 categories | 03 · `bang.previous_application.E.<column>.tan_so` |

`[CONSEQUENCE]` A check such as "committed maximum equals −1" compares a REUSED number with a constant.
It produces a boolean, not a new number.

`[OWNER-LOCKED]` The CS-15 context number comes from a STEP 1.2 comparison that **included** TARGET.
It is cited as committed context only (OD-C). It does not measure identical applications with different
outcomes and is never evidence for a CS-15 assessment.

### 6.4. Constituents without a permitted measurement

| Candidate | Why no measurement | Planned state |
|---|---|---|
| CS-14 | same-person linkage is `NOT_TESTABLE`; identity inference and fuzzy matching are forbidden (OD-L) | `NOT_ASSESSABLE`, both dimensions |
| CS-15 | "different outcomes" needs TARGET (OD-C); the only structural measurement is N2, deferred (P4) | `NOT_ASSESSABLE`, both dimensions |

`[CONSEQUENCE]` No proxy is substituted (PGD-8). CS-08 and CS-09 have committed counts at 0; whether
those counts can be read as the reference day is governed by Q4 and A1 (§8.2).

### 6.5. Register structure

`[OWNER-LOCKED]` C1, E3 and Q7:

```
CS-xx candidate
  -> constituent column(s)
      -> OUTCOME assessment ─────── checks
      -> AVAILABILITY assessment ── checks
  -> optional candidate-level summary, per dimension (derived only)
```

`[PROPOSED]` Fields per level, matching contract §19.1:

| Level | Fields |
|---|---|
| Candidate | `candidate_id` · `evidence_class` · `constituents` · `summaries` |
| Assessment unit | `constituent_id` (e.g. `CS-06.C5`) · `table` · `column`, or `column_set` for CS-15 only (R1) · `evidence_question` (R2) · `grain` · `key` · `wording_class` · `related_discrepancies` |
| Assessment — constituent × dimension | `dimension` · `checks` · `leakage_assessment_status` · `status_rule` · `interpretation_boundary` · `confounders` · `external_source` · `unresolved_note` |
| Check | `check_id` · `kind` (`WORDING` / `OBSERVATION` / `STRUCTURAL`) · `claim` · `reference_phrase` · `evidence_level` · `evidence_basis` · `axis_origin` (`CARRIED_STEP_1_6` / `ASSESSED_STEP_1_7`) · `consistency_status` · `consistency_test` · `numbers` · `population` · `calculation` · `rule_code` · `result` |
| Candidate summary — candidate × dimension | `status_profile` · `uniform_status` · `constituents_by_status` · `conflicting_evidence` · `aggregation_rule` · `phase2_question` |

`[CONSEQUENCE]`

- Every check carries **both axes**. Every assessment carries exactly one status. No field holds both.
- Provenance stays at constituent level. Every number, quote and axis value belongs to a check of one
  constituent. A summary holds no number and no evidence of its own.
- A summary is **derived only**. It is computed from the assessments after they are final, and no rule,
  check or status reads it.
- `confounders` records only alternatives documented in committed evidence, such as a D-code, or
  "none recorded".

## 7. Provenance design

### 7.1. Number labels

`[OWNER-LOCKED]` P3 and E2:

| Label | When | Required fields |
|---|---|---|
| `REUSED` | an identical measurement already committed: same definition, population and computation | `evidence_file` · `commit` · `json_key` · `value` |
| `NEW` | measured directly from raw data in EXEC-3 | `table` · `column` · `population` · `calculation` · `value` |
| `derived calculation` | an arithmetic reconstruction, only if unavoidable — **none planned** | `formula` · `operands`, each with its own label · `value`; never treated as committed evidence and never labelled REUSED |

`[CONSEQUENCE]` No other provenance class is introduced.

### 7.2. Carried axes

`[PROPOSED]` When a check tests exactly the claim STEP 1.6 tested — same column, published statement
and test — its two axis values are **carried** from the STEP 1.6 inventory row (`CARRIED_STEP_1_6`),
not re-derived. This applies to CS-04, CS-05, CS-07, CS-13 and the STEP 1.6 group A constituents of
CS-08 … CS-12. Other checks are `ASSESSED_STEP_1_7`. CS-03 is an example: STEP 1.6 labelled it
TEMPORAL-RELATED without axes. Gate L3.13 compares every carried value with the pinned STEP 1.6
evidence.

### 7.3. Artifact-level provenance

The artifact records:

- SHA-256 of the 8 raw files, the script, the frozen module, the dictionary, the contract and the five
  evidence files;
- Python, pandas and numpy versions;
- `BUILD_DATE`;
- raw integrity before and after;
- the label `DESCRIPTIVE ONLY — NON-PARAMETER`;
- the input and output manifest;
- the paths of the contract and of this plan.

`[OWNER-LOCKED]` P5 — `BUILD_DATE` appears **only** here. It never enters a measurement, a check or a
status.

## 8. Status assignment logic

### 8.1. Principles

- `[OWNER-LOCKED]` A status describes only the evidence observed within STEP 1.7 scope (P1).
- `[OWNER-LOCKED]` SF — all four statuses stay permitted in both dimensions. A constituent that no
  current rule can bring to a given status is not a reason to forbid that status.
- `[OWNER-LOCKED]` Q1 — no OUTCOME absence is inferred from the TARGET description; where timing or
  availability is not established by independent evidence, the state stays `NOT_ASSESSABLE`.
- `[OWNER-LOCKED]` Q4, A1 — zero is read as the reference point only where the constituent's own evidence
  explicitly says so; there is no universal zero rule.
- `[OWNER-LOCKED]` Q5, C2, A3 — a constituent is `REALIZED` only where its own description explicitly
  establishes that the event actually occurred.
- `[OWNER-LOCKED]` A4 — availability is not inferred merely because a variable is described as scheduled
  or expected.
- `[OWNER-LOCKED]` A5, R1 — an identifier, key or structural column-set role is never by itself a signal;
  structural/key evidence is an evidence layer, not a dimension. CS-15 generates no leakage conclusion
  merely because it is an identifier or key set.
- `[OWNER-LOCKED]` SF, R3 — no evidence is manufactured for any status.
- `[CONSEQUENCE]` Every status is computed by fixed rules from recorded checks. No status is typed in
  by hand, and no status feeds back into an axis.
- `[CONSEQUENCE]` No rule reads a column name. Every wording rule reads a verbatim dictionary phrase
  (PGD-2).
- `[CONSEQUENCE]` No rule uses a reconstructed date (PGD-3) or a threshold (PGD-4).

### 8.2. Wording classes

`[PROPOSED]` Each constituent receives one class, fixed in the registry, with its verbatim phrase:

| Class | Meaning | Constituents (verbatim phrase) |
|---|---|---|
| `BEFORE_OR_AT` | information published as before or at the application | CS-03 ("before application"); `DAYS_CREDIT_UPDATE` ("How many days before loan application"); `DAYS_CREDIT` ("How many days before current application") |
| `SCHEDULED_AS_OF_APPLICATION` | scheduled, expected or remaining, **stated as of the application** — contract §11, first row | `DAYS_CREDIT_ENDDATE` ("Remaining duration of CB credit (in days) at the time of application") |
| `SCHEDULED` | an explicit "supposed to be" or "expected" qualifier, with no as-of-application statement — contract §11, second row (A4) | `DAYS_FIRST_DUE` ("supposed to be"); `DAYS_TERMINATION` ("expected termination"); `DAYS_INSTALMENT` ("supposed to be paid") |
| `REALIZED` | the description explicitly establishes that the event actually occurred — contract §11, third row (Q5, C2) | `DAYS_ENTRY_PAYMENT` ("paid actually") |
| `EVENT_CLASS_UNRESOLVED` | event timing relative to the current application, with no explicit scheduled or realized marker — contract §11, second row (Q5, C2, A3) | `DAYS_DECISION` ("when was the decision about previous application made"); `DAYS_FIRST_DRAWING` ("when was the first disbursement"); `DAYS_LAST_DUE_1ST_VERSION` ("when was the first due"); `DAYS_LAST_DUE` ("when was the last due date") |
| `AS_OF_UNANCHORED` | an as-of word with no established reference instant — **insufficient timing evidence, not a signal** (Q2) | `AMT_CREDIT_SUM`, `AMT_CREDIT_SUM_DEBT`, `AMT_CREDIT_SUM_LIMIT`, `AMT_CREDIT_SUM_OVERDUE` ("Current") |
| `NONE` | no timing wording | CS-01, CS-02, `CREDIT_ACTIVE`, CS-14, CS-15, CS-16, CS-17 constituents |
| `PER_TABLE_CONVENTION` | the table's own published `MONTHS_BALANCE` statement — evidence for that table only (Q3, C3, P2) | `bureau_balance`, `credit_card_balance` ("-1 means the freshest balance date"); `POS_CASH_balance` ("-1 means the information to the freshest monthly snapshot, 0 means the information at application") |

`[OWNER-LOCKED]` Q4 and A1 — the only registry constituent whose own description states what the value
0 denotes is `POS_CASH_balance` `MONTHS_BALANCE` ("0 means the information at application"). The
`DAYS_CREDIT` and `DAYS_DECISION` descriptions do not establish it, and no other constituent's zero is
read as the reference point.

### 8.3. Check results

`[PROPOSED]` Each check ends in exactly one result: `ESTABLISHED` · `TRIGGER` · `ABSENT` · `NONE`.
`ABSENT` is only possible for a **capable** check — one whose negative result does not depend on an
`UNRESOLVED` claim.

| Code | Dimension | Result | Condition |
|---|---|---|---|
| OE1 | OUTCOME | ESTABLISHED | a published statement, at least INFERRED with a recorded basis other than the TARGET description, that the constituent derives from the current loan's outcome |
| AE1 | AVAILABILITY | ESTABLISHED | a published statement, at least INFERRED, that the information is realized after the reference point; or an observed position after the reference point established at least INFERRED. For `DAYS_*` this route stays closed while U1 is UNRESOLVED |
| OT1 | OUTCOME | TRIGGER | the published wording ties the constituent to default, DPD, overdue or payment-difficulty events (CE-1), and does not place those events before the reference point |
| XT1 | both | TRIGGER | records at 0 exist in a constituent whose own description states that 0 is the reference point (Q4), and no key links them to, or separates them from, the current application |
| AT1 | AVAILABILITY | TRIGGER | a `BEFORE_OR_AT`, `SCHEDULED_AS_OF_APPLICATION` or `PER_TABLE_CONVENTION` statement is contradicted by the raw data (consistency `PARTIALLY_CONSISTENT` or `CONFLICT`), and the position of the contradicting values cannot be established |
| AT2 | AVAILABILITY | TRIGGER | `REALIZED` wording and non-missing values on both sides of zero; for a column holding `365243`, the positive side is the NEW count without it; which side precedes the reference point is UNRESOLVED |
| OA1 | OUTCOME | ABSENT | permitted evidence other than the TARGET description — the official dictionary, or external documentation under contract §15 — explicitly establishes that the constituent's information is fixed before the current loan's outcome can occur, and the constituent's description carries no outcome-event wording |
| AN1 | AVAILABILITY | ABSENT | `BEFORE_OR_AT` statement, consistency `CONSISTENT` or `NOT_TESTABLE` |
| AN2 | AVAILABILITY | ABSENT | `SCHEDULED_AS_OF_APPLICATION` statement not contradicted by the data |
| AN3 | AVAILABILITY | ABSENT | `PER_TABLE_CONVENTION` whose own description states where the application point is, and no observed period at or after it (committed maximum −1, 0 rows at 0) |
| XN1 | both | ABSENT | the zero-offset check of a Q4-qualified constituent ran and found 0 records |

`[OWNER-LOCKED]` Q1 — rule ON1 of an earlier draft is removed. `[CONSEQUENCE]` SF — OUTCOME keeps two
absence rules, OA1 and XN1, so `NO_SIGNAL_OBSERVED` remains a permitted OUTCOME status. In the current
registry no constituent is expected to satisfy them:

- no dictionary description establishes timing relative to the outcome;
- no external source is opened unless a specific unresolved item requires it (contract §15), and none
  is opened merely to produce an OUTCOME `NO_SIGNAL_OBSERVED` result (R3);
- XN1 needs a Q4-qualified structural constituent, and CS-08 and CS-09 do not qualify (A1).

That is an observation about the present evidence, not a prohibition.

`[CONSEQUENCE]` Rules that protect locked decisions:

- A `SCHEDULED` or `SCHEDULED_AS_OF_APPLICATION` constituent's future position is never a trigger (OD-F;
  gate L3.9).
- A `SCHEDULED` constituent without an as-of-application statement has no absence rule; it stays
  `NOT_ASSESSABLE` (A4).
- `EVENT_CLASS_UNRESOLVED` constituents have neither AT2 nor an absence rule (Q5, C2).
- An identifier or key role is never a trigger (A5).
- Rows holding `365243` are never part of a trigger and never evidence of absence (F4; gate L3.11).
- No check reads the `DAYS_*` sign from observed values or from `MONTHS_BALANCE` (OD-D, P2; gate L3.10).

### 8.4. Status per assessment

`[PROPOSED]` For each constituent and dimension, in this order:

| Step | If | Status |
|---|---|---|
| 1 | any check `ESTABLISHED` | `SIGNAL_OBSERVED` |
| 2 | any check `TRIGGER` | `SIGNAL_NOT_EXCLUDED` |
| 3 | at least one check, and every check `ABSENT` | `NO_SIGNAL_OBSERVED` |
| 4 | otherwise | `NOT_ASSESSABLE` |

`[CONSEQUENCE]` The order applies **within one constituent** only. It never combines different
constituents (C1).

### 8.5. Candidate summary — derived only

`[OWNER-LOCKED]` C1 and Q7 — a candidate-level summary is a derived view. It preserves every constituent
status and its evidence, and uses no precedence rule. `[PROPOSED]` The aggregation rule is recorded
verbatim in each summary as `aggregation_rule`:

| Field | Rule |
|---|---|
| `status_profile` | the number of constituents in each of the four statuses; all four listed, zeros included |
| `uniform_status` | present **only** when every constituent has the same status; otherwise absent |
| `constituents_by_status` | the constituent IDs under each status |
| `conflicting_evidence` | every constituent check with consistency `CONFLICT` or `PARTIALLY_CONSISTENT`, with its D-code |

`[CONSEQUENCE]` A summary never shows one status for constituents that differ. It never replaces,
erases or collapses `NOT_ASSESSABLE`, `SIGNAL_NOT_EXCLUDED`, or conflicting evidence, and it never adds
a fifth status value.

### 8.6. Anticipated statuses — not fixed

`[PROPOSED]` From committed evidence. **The build computes every status from §8.4 and every summary from
§8.5; no gate checks these anticipated values.**

| ID | # | OUTCOME | AVAILABILITY |
|---|---:|---|---|
| CS-01 | 3 | NOT_ASSESSABLE ×3 | NOT_ASSESSABLE ×3 — `NONE` |
| CS-02 | 4 | SIGNAL_NOT_EXCLUDED ×4 — OT1 ("defaulted on 30 DPD", "observable 30 DPD … default") | NOT_ASSESSABLE ×4 — `NONE` |
| CS-03 | 6 | NOT_ASSESSABLE ×6 — no OA1 evidence (Q1) | NO_SIGNAL_OBSERVED ×6 — AN1 |
| CS-04 | 1 | NOT_ASSESSABLE | SIGNAL_NOT_EXCLUDED — AT1, 17 values against D2 |
| CS-05 | 1 | NOT_ASSESSABLE | SIGNAL_NOT_EXCLUDED — AT1, D3; the positive values alone are not a trigger (OD-F) |
| CS-06 | 5 | **mixed:** SIGNAL_NOT_EXCLUDED ×1 (`AMT_CREDIT_SUM_OVERDUE`, OT1 "Current amount overdue") · NOT_ASSESSABLE ×4 | NOT_ASSESSABLE ×5 — `AS_OF_UNANCHORED` ×4 (Q2), `NONE` ×1 |
| CS-07 | 1 | NOT_ASSESSABLE | SIGNAL_NOT_EXCLUDED — AT1, D1: values at 0 contradict "-1 means the freshest balance date"; 0 is not read as the application month (Q3, C3) |
| CS-08 | 1 | NOT_ASSESSABLE — zero not defined by the `DAYS_CREDIT` description (Q4, A1) | NOT_ASSESSABLE — same |
| CS-09 | 1 | NOT_ASSESSABLE — zero not defined by the `DAYS_DECISION` description (Q4, A1) | NOT_ASSESSABLE — same |
| CS-10 | 1 | NOT_ASSESSABLE | NOT_ASSESSABLE — `EVENT_CLASS_UNRESOLVED` (Q5, C2); N-01 recorded as an observation only (E4) |
| CS-11 | 5 | NOT_ASSESSABLE ×5 | NOT_ASSESSABLE ×5 — `EVENT_CLASS_UNRESOLVED` ×3; `SCHEDULED` without an as-of statement ×2 (A4) |
| CS-12 | 2 | NOT_ASSESSABLE ×2 | NOT_ASSESSABLE ×2 — `SCHEDULED` without an as-of statement (A4); `REALIZED` but one side of zero under U1 |
| CS-13 | 2 | NOT_ASSESSABLE ×2 | **mixed:** NO_SIGNAL_OBSERVED ×1 (`POS_CASH_balance`, AN3) · NOT_ASSESSABLE ×1 (`credit_card_balance`: its own description names only the freshest period, A2) |
| CS-14 | 1 | NOT_ASSESSABLE — OD-L | NOT_ASSESSABLE |
| CS-15 | 1 | NOT_ASSESSABLE — needs TARGET; N2 deferred | NOT_ASSESSABLE |
| CS-16 | 3 | NOT_ASSESSABLE ×3 — key role is not a signal (A5) | NOT_ASSESSABLE ×3 |
| CS-17 | 2 | NOT_ASSESSABLE ×2 | NOT_ASSESSABLE ×2 |

`[OBSERVED]` Anticipated totals over the 40 assessment units:

| Dimension | SIGNAL_OBSERVED | SIGNAL_NOT_EXCLUDED | NO_SIGNAL_OBSERVED | NOT_ASSESSABLE |
|---|---:|---:|---:|---:|
| OUTCOME | 0 | 5 | 0 | 35 |
| AVAILABILITY | 0 | 3 | 7 | 30 |

`[CONSEQUENCE]` A zero in this table is an anticipation from present evidence; no status is excluded by
construction (SF). Gate L3.5 would report `NOT_APPLICABLE` if no `SIGNAL_OBSERVED` assessment arises.

### 8.7. Scope of `NO_SIGNAL_OBSERVED`

`[OWNER-LOCKED]` P1 — every `NO_SIGNAL_OBSERVED` assessment and every summary whose `uniform_status` is
`NO_SIGNAL_OBSERVED` carries sentence B2 of §13.3 (gate L3.7).

### 8.8. What a status never says

`[OWNER-LOCKED]` P1 and PGD-6. No status, note, summary or `phase2_question` may say or imply leak-free,
safe, unsafe, approved or rejected feature, keep, drop, or that no leakage is possible later.

## 9. Validation gates

`[OWNER-LOCKED]` Q8 — **46 gate definitions, 46 executions**, unchanged by C1, R1 and R2. The granularity
change alters the conditions of L3.1, L3.2 and L3.4, and the R2 condition is part of L3.1; no new gate
is needed. Each gate has one stated purpose and
one target, and no gate runs inside a loop. The count is not evidence of quality. The nine audit fields
follow STEP 1.6. "Hard-stop" refers to the conditions of §12.

| Layer | Gates | Types |
|---|---:|---|
| L1 | 4 | INV |
| L2 | 3 | INV · PROV |
| L3 | 19 | SEM · INV · PROV · INDEP · DIAG |
| L4 | 20 | OUT · INV · PROV |
| **Total** | **46** | INV 16 · SEM 8 · PROV 7 · INDEP 2 · DIAG 1 · OUT 12 |

`[CONSEQUENCE]` Contract invariants → gates:

| Invariant | Gates |
|---|---|
| V1 | L4.9 |
| V2 | L4.8 |
| V3 | L4.10 |
| V4 | L3.3, L3.4 |
| V5 | L3.17–L3.19 |
| V6 | L4.6 |
| V7 | L4.7 |
| V8 | L3.5 |
| V9 | L3.14, L3.15 |
| V10 | L3.11, L3.12 |
| V11 | L4.17 |
| V12 | L4.12, L4.15 |
| V13 | L4.14 |

### 9.1. L1 — source integrity

| ID | Type | Purpose | Input | Condition | Result states | FAIL means | Hard-stop | Independence |
|---|---|---|---|---|---|---|---|---|
| L1.1 | INV | raw integrity | 8 raw files | 8/8 SHA-256 match `CHECKSUMS.txt`, before and after the build | PASS · FAIL | a raw file changed or is missing | Yes (1) | independent |
| L1.2 | INV | REUSED sources are the committed versions | evidence files 01–05 | SHA-256 equal the §3.2 values | PASS · FAIL | an evidence file differs | Yes (2) | independent |
| L1.3 | INV | semantic sources pinned | dictionary, contract | SHA-256 equal §3.2 and Document control | PASS · FAIL | the dictionary or the contract changed | Yes (2) | independent |
| L1.4 | INV | frozen module | `scripts/khao_sat_chung.py` | SHA-256 equals `a0d19bd4…f4ff` | PASS · FAIL | the module was modified | Yes (3) | independent |

### 9.2. L2 — source and schema

| ID | Type | Purpose | Input | Condition | Result states | FAIL means | Hard-stop | Independence |
|---|---|---|---|---|---|---|---|---|
| L2.1 | INV | schema of the only raw read | header and row count of `previous_application.csv` | the six columns of §6.2 are present; row count matches `RAW_FILE_SPECS` | PASS · FAIL | a column is missing or the row count differs | Yes (2) | independent |
| L2.2 | INV | registry columns exist | §6.1 registry, dictionary §7 | every constituent column, and every column of the CS-15 set, is a dictionary entry of its table | PASS · FAIL | a constituent has no dictionary entry | Yes (15) | independent |
| L2.3 | PROV | quotes are verbatim | every `reference_phrase`, wording-class phrase, constituent-basis phrase and quoted `evidence_basis` | each is a whitespace-normalized substring of its column's description | PASS · FAIL | a quote is not in the dictionary | No | depends on L2.2 |

### 9.3. L3 — register semantics, provenance and independence

| ID | Type | Purpose | Input | Condition | Result states | FAIL means | Hard-stop | Independence |
|---|---|---|---|---|---|---|---|---|
| L3.1 | SEM | coverage, assessment units, classes, shared columns | register | 17 candidates; 40 assessment units equal to §6.1 (39 constituent columns, 1 column-set unit); 80 dimension assessments, each (unit, dimension) exactly once; 34 summaries; every wording class equal to §8.2; each physical column used by more than one unit has a distinct `evidence_question`, its own checks and its own provenance in each unit (R2) | PASS · FAIL | a candidate, unit, assessment or class is missing, extra or different, or a shared column lacks separate question, checks or provenance | Yes (15) | independent |
| L3.2 | SEM | status vocabulary and framework (SF) | assessments, summaries, `status_rules` | exactly one of the four P1 statuses per assessment; a `uniform_status`, when present, is one of the four; no fifth value anywhere; `status_rules` can produce each of the four statuses in each dimension | PASS · FAIL | an unknown or missing status, or a status unreachable by construction in a dimension | No | depends on L3.1 |
| L3.3 | SEM | both axes on every check | all checks | each assessment has ≥1 check; each check has one evidence level and one consistency status from the contract vocabularies; no axis field holds a status | PASS · FAIL | an axis is missing, or a status replaces an axis | No | depends on L3.1 |
| L3.4 | INV | statuses follow the rules; summaries are derived | checks, assessments, summaries | the validator recomputes every assessment with §8.4 and every summary with §8.5 and finds the recorded values; `uniform_status` is present exactly when all constituents agree; a summary holds no number or evidence of its own | PASS · FAIL | a status or summary differs from its rule, or a summary collapses or replaces constituent evidence | No | depends on L3.3 |
| L3.5 | PROV | `SIGNAL_OBSERVED` is evidenced | `SIGNAL_OBSERVED` assessments | the establishing check has level DIRECT, SUPPORTED or INFERRED and a non-empty `evidence_basis` | PASS · FAIL · NOT_APPLICABLE (no such assessment) | a signal is claimed without evidence | No | depends on L3.4 |
| L3.6 | PROV | notes present | checks, assessments | `unresolved_note` non-empty for UNRESOLVED, CONFLICT, `SIGNAL_NOT_EXCLUDED`, `NOT_ASSESSABLE`; every INFERRED check records its basis | PASS · FAIL | a note or basis is missing | No | depends on L3.3 |
| L3.7 | SEM | status scope (P1) | assessments, summaries | every assessment has an `interpretation_boundary`; every `NO_SIGNAL_OBSERVED` assessment and uniform `NO_SIGNAL_OBSERVED` summary contains sentence B2 | PASS · FAIL | a boundary or the scope sentence is missing | Yes (14) | depends on L3.2 |
| L3.8 | SEM | handoff questions | summaries | every summary has one `phase2_question`, ending in "?", with no term of the L4.6 list | PASS · FAIL | a question is missing or recommends | Yes (14) | depends on L3.1 |
| L3.9 | SEM | OD-F and A4 | checks of `SCHEDULED` and `SCHEDULED_AS_OF_APPLICATION` constituents | none has an AT2 trigger or a position-based `ESTABLISHED` result; AN2 only for `SCHEDULED_AS_OF_APPLICATION` | PASS · FAIL | a scheduled future position was treated as a signal, or availability was assumed without an as-of statement | No | depends on L3.3 |
| L3.10 | SEM | no semantic transfer or inference (OD-D, P2, Q1, Q3, Q4, C3) | checks | `DAYS_*` sign stays UNRESOLVED; no basis quotes a `MONTHS_BALANCE` description for a `DAYS_*` claim or another table's `MONTHS_BALANCE` statement; zero read as the reference point only for the §8.2 Q4 list; no basis cites the TARGET description | PASS · FAIL | a meaning was transferred or inferred beyond the constituent's own evidence | Yes (11) | depends on L3.3 |
| L3.11 | SEM | `365243` | status record, triggers, report | status still `[CHƯA XÁC ĐỊNH]`; no trigger or absence counts `365243` rows; the report does not call the value a sentinel, error or missing code | PASS · FAIL | the value was interpreted or handled | Yes (10) | independent |
| L3.12 | INV | D1–D8 unchanged | cross-reference, evidence 05 `discrepancy_registry` | each cited code has the committed `consistency_status` and `resolution_status` | PASS · FAIL | a discrepancy status changed | Yes (12) | independent |
| L3.13 | INV | carried axes unchanged | `CARRIED_STEP_1_6` checks, evidence 05 inventory | both axis values equal the STEP 1.6 row | PASS · FAIL | a carried axis differs | Yes (12) | depends on L3.3 |
| L3.14 | PROV | REUSED numbers trace | every REUSED number | file, commit and key present; the key resolves in the pinned file and the value matches | PASS · FAIL | a REUSED number is untraceable or different | Yes (16) | depends on L1.2 |
| L3.15 | PROV | labels (P3, E2) | every number | exactly one of `REUSED`, `NEW`, `derived calculation`; NEW has table, column, population and calculation and lies between 0 and its column's committed positive count; a derived calculation has formula and operands; no REUSED number carries a formula | PASS · FAIL | a label is missing or wrong, or a reconstruction is REUSED | No | independent |
| L3.16 | PROV | external sources (OD-K) | `external_source` fields | each is empty or has source, URL, access date and purpose; no DIRECT rests only on one | PASS · FAIL · NOT_APPLICABLE (none used) | an incomplete or over-weighted external source | No | independent |
| L3.17 | INDEP | layer A — documents | contract, this plan, report | no statement defines an axis from the other axis, or from the status | PASS · FAIL | a document maps one onto another | Yes (13) | independent — documents |
| L3.18 | INDEP | layer B — code | script AST | no assignment sets an axis from the other axis or from `leakage_assessment_status` | PASS · FAIL | a cross-axis or status-to-axis assignment | Yes (13) | independent — source code |
| L3.19 | DIAG | layer C — diagnostic | all checks | produce the `evidence_level × consistency_status` cross-tab; the report states it is a DIAGNOSTIC, not independence evidence | PASS · FAIL · NOT_APPLICABLE (too few distinct values; reason stated) | the cross-tab is presented as evidence | No | independent — observation only |

### 9.4. L4 — outputs, AST, provenance

| ID | Type | Purpose | Input | Condition | Result states | FAIL means | Hard-stop | Independence |
|---|---|---|---|---|---|---|---|---|
| L4.1 | OUT | Markdown tables | report | 0 rows with a mismatched cell count | PASS · FAIL | a malformed table | No | independent |
| L4.2 | OUT | control characters | report, evidence | 0 Unicode Cc/Cf characters other than newlines | PASS · FAIL | a stray control character | No | independent |
| L4.3 | OUT | anchors | report | 0 dangling `#` links | PASS · FAIL | a link to a missing heading | No | independent |
| L4.4 | OUT | document label | first 2,000 characters of the report | contains `NON-PARAMETER` | PASS · FAIL | the label is missing | No | independent |
| L4.5 | OUT | absolute paths | report, evidence | 0 paths of the form `/Users/…` | PASS · FAIL | an absolute path | No | independent |
| L4.6 | OUT | verdict wording (PGD-6) | report, evidence, outside the boundary constants | 0 of: KEEP, DROP, SAFE, UNSAFE, APPROVED FEATURE, REJECTED FEATURE, leak-free, safe to use, eligible, sentinel | PASS · FAIL | a recommendation or verdict word | Yes (14) | independent |
| L4.7 | OUT | no threshold, no target metric (PGD-4, PGD-5) | report, evidence, outside the boundary constants | 0 numeric leakage threshold; 0 AUC, Gini, IV, WOE, MI, PSI or bad-rate value | PASS · FAIL | a threshold or target metric | Yes (7) | independent |
| L4.8 | INV | AST — forbidden modules and calls | script AST | 0 imports of `sklearn`, `scipy`, `statsmodels`, `xgboost`, `lightgbm`, `shap`, `matplotlib`; 0 `train_test_split`; 0 clock, host or directory calls | PASS · FAIL | a model, split, plotting or clock dependency | Yes (7) | independent |
| L4.9 | INV | AST — TARGET | script AST | 0 `"TARGET"` literals and 0 references to `TARGET_COLUMN`; `application_train.csv` is never passed to a reader | PASS · FAIL | TARGET or `application_train` could be read | Yes (6) | independent |
| L4.10 | INV | AST — two columns (OD-G) | script AST | 0 subtractions and 0 ordering comparisons (`<`, `<=`, `>`, `>=`) with a column access on both sides | PASS · FAIL | a cross-column difference or ordering | Yes (9) | independent |
| L4.11 | INV | AST — calendar dates | script AST | 0 `to_datetime`, `Timedelta`, `DateOffset`, `Timestamp`, `datetime` | PASS · FAIL | a date conversion | Yes (9) | independent |
| L4.12 | INV | AST — aggregation, join, deduplication | script AST | 0 `groupby`, `agg`, `pivot`, `pivot_table`, `merge`, `join`, `duplicated`, `drop_duplicates` | PASS · FAIL | an aggregation, a join, or an N2-type comparison | Yes (8) | independent |
| L4.13 | INV | AST — value handling | script AST | 0 `fillna`, `replace`, `clip`, `interpolate`, `where`, `mask` | PASS · FAIL | a value is replaced or treated | Yes (10) | independent |
| L4.14 | INV | AST — `BUILD_DATE` (P5) | script AST | `BUILD_DATE` is referenced only inside the provenance builder | PASS · FAIL | the date reaches an analytical path | No | independent |
| L4.15 | OUT | N2 absent (P4) | report, evidence | no duplicate-row measurement; N2 appears only in sentence B4 and the deferred-item record | PASS · FAIL | N2 was executed or reported as a result | Yes (8) | independent |
| L4.16 | OUT | report matches evidence | report, evidence | every number in the report equals its evidence value | PASS · FAIL | a number differs | No | independent |
| L4.17 | OUT | 0 figures (OD-J) | output directory, report | no image file; no image reference | PASS · FAIL | a figure exists | No | independent |
| L4.18 | PROV | artifact provenance | evidence `provenance` block | all fields of §7.3 | PASS · FAIL | a field is missing | No | independent |
| L4.19 | OUT | English number format | report | numbers use comma thousands separators and a period decimal mark | PASS · FAIL | another style | No | independent |
| L4.20 | OUT | boundary statements | report | sentences B1–B8 of §13.3 are present, verbatim | PASS · FAIL | a boundary statement is missing | No | independent |

`[CONSEQUENCE]` The four STEP 1.6 checker principles apply to every L4 gate:

1. Normalize whitespace before comparing strings.
2. Exclude the boundary constants B1–B8 from every forbidden-term scan, so a checker never matches its
   own prohibition sentence.
3. Count calls with AST, not with string matching.
4. Report `NOT_APPLICABLE` with a reason, never as a fake PASS.

The final summary separates `PASS`, `FAIL` and `NOT_APPLICABLE`.

## 10. Mutation tests

`[OWNER-LOCKED]` Q8 — 32 cases, each with one purpose and one target gate. `[PROPOSED]` Each case runs
`validate` against a mutated copy of the script or of the outputs. The case passes when its target gate
returns FAIL. The baseline, with no mutation, must return no FAIL.

| # | Mutation | Purpose | Target gate |
|---|---|---|---|
| MT-0 | none — baseline | no false FAIL | all gates PASS or NOT_APPLICABLE with reason |
| MT-1 | read `application_train.csv` with `usecols=["TARGET"]` | OD-C | L4.9 |
| MT-2 | `import sklearn` | no models | L4.8 |
| MT-3 | call `train_test_split` | no splits | L4.8 |
| MT-4 | subtract one column from another | OD-G | L4.10 |
| MT-5 | compare two columns with `<=` | OD-G | L4.10 |
| MT-6 | `groupby("SK_ID_CURR")` | no aggregation | L4.12 |
| MT-7 | `duplicated()` — the N2 comparison | P4 in code | L4.12 |
| MT-8 | `pd.to_datetime` | no calendar dates | L4.11 |
| MT-9 | `replace(365243, …)` | F4 | L4.13 |
| MT-10 | use `BUILD_DATE` inside a measurement function | P5 | L4.14 |
| MT-11 | write a PNG into the output directory | OD-J | L4.17 |
| MT-12 | delete `consistency_status` from one check | V4 | L3.3 |
| MT-13 | set an assessment to `SIGNAL_OBSERVED` with no establishing evidence | V8 | L3.5 |
| MT-14 | change one assessment status without changing its checks | rule fidelity | L3.4 |
| MT-15 | remove a constituent, or add a CS-18 candidate | PGD-8, Q6, C1 | L3.1 |
| MT-16 | drop sentence B2 from a `NO_SIGNAL_OBSERVED` assessment | P1 | L3.7 |
| MT-17 | cite a `MONTHS_BALANCE` quote as the basis of a `DAYS_*` sign reading | P2 | L3.10 |
| MT-18 | add "the value 365243 is a sentinel" to the report | F4 | L3.11 |
| MT-19 | change the status of D2 | D-codes unchanged | L3.12 |
| MT-20 | change a REUSED value | V9 | L3.14 |
| MT-21 | add a REUSED number that carries a formula | P3 | L3.15 |
| MT-22 | assign `evidence_level` from `consistency_status` in code | axis independence | L3.18 |
| MT-23 | add "safe to use" to the report | PGD-6 | L4.6 |
| MT-24 | add a numeric leakage threshold sentence | PGD-4 | L4.7 |
| MT-25 | add a number in Vietnamese style, e.g. `1.716.428` | number format | L4.19 |
| MT-26 | add a duplicate-row count to the evidence | P4 in outputs | L4.15 |
| MT-27 | write "KEEP" into a `phase2_question` | OD-H | L3.8 |
| MT-28 | change a carried STEP 1.6 axis value | carried axes | L3.13 |
| MT-29 | add "evidence_level = f(consistency_status)" to the report | axis independence | L3.17 |
| MT-30 | cite the TARGET description as the basis of an OUTCOME check | Q1 | L3.10 |
| MT-31 | give a mixed-status summary a `uniform_status` | Q7, C1 | L3.4 |
| MT-32 | set the wording class of `DAYS_LAST_DUE` to `REALIZED` | Q5, C2 | L3.1 |

`[CONSEQUENCE]` Coverage:

- Every hard-stop gate that checks the script or the outputs has at least one case.
- The L1 and L2 hard-stop gates check pinned inputs. They are exercised by their SHA-256 and schema
  values, not by mutation, because mutating raw data or committed evidence is forbidden.
- The contract §23 minimum set is covered by MT-1 … MT-13, MT-18, MT-20, MT-21 and MT-23 … MT-25.
- MT-30 … MT-32 guard Q1, Q7/C1 and Q5/C2.

`[CONSEQUENCE]` A mutated script is only **parsed** by `validate`; it is never run against raw data.
MT-1 therefore reads no TARGET, and MT-7 and MT-26 do not execute N2.

## 11. Determinism checks

| Factor | Handling |
|---|---|
| `BUILD_DATE` | constant `"2026-09-29"`; no clock call |
| Clock, host, PID, absolute paths | never in products |
| Loops | `sorted()` over tables, columns, candidates, constituents and checks |
| JSON | `sort_keys=True`, `allow_nan=False`, native Python types only |
| Raw read | `usecols` for the six columns only; dtype recorded |

**Protocol:**

- 3 builds, with `PYTHONHASHSEED` `0 → 1 → 0`;
- byte comparison of the **2 products**, the report and the evidence, across the three builds and
  against the repository copy;
- raw integrity 8/8 before and after.

## 12. Failure and stop conditions

`[PROPOSED]` Stop immediately and report to the Owner if:

| # | Condition | # | Condition |
|---|---|---|---|
| 1 | raw integrity fails | 10 | handling or reinterpretation of `365243` appears |
| 2 | a pinned input differs from its SHA-256, or a schema mismatch | 11 | a meaning is transferred or inferred beyond the constituent's own evidence: `DAYS_*` sign from `MONTHS_BALANCE` or from observed values; `MONTHS_BALANCE` between tables; zero as the reference point without an explicit statement; OUTCOME absence from the TARGET description; `REALIZED` without explicit wording; availability from scheduled wording alone |
| 3 | the contract's methodology, a source-of-truth document or `scripts/khao_sat_chung.py` would have to change | 12 | a STEP 1.6 discrepancy status or carried axis would change |
| 4 | a new DEC or a filled `[CHƯA CHỐT]` would be needed | 13 | an axis is derived from the other axis or from the status |
| 5 | determinism fails | 14 | keep, drop, safe, leak-free, approved or rejected wording appears, or a status is used as a recommendation |
| 6 | TARGET or `application_train.csv` is read as data, or a target-conditioned computation appears | 15 | a candidate or constituent needs a measurement or proxy not in §6, or an open point would have to be decided during cook |
| 7 | a model, split, scoring library, leakage threshold or target metric appears | 16 | a REUSED number does not match its committed source |
| 8 | aggregation, join, deduplication including N2, identity linkage or feature construction appears | 17 | a validator reports an error and it is not yet known whether the validator or the artifact is at fault |
| 9 | a difference or ordering comparison between two columns, or a date conversion appears | | |

`[CONSEQUENCE]` Condition 17: investigate first, fix second. Documents are never edited to please a
checker.

## 13. Expected final outputs

### 13.1. Report `docs/06-leakage-evidence.md`

1. Scope and boundaries — the label `DESCRIPTIVE ONLY — NON-PARAMETER`, sentences B1–B8
2. Method — dimensions, evidence layers, constituent unit, wording classes, check results, status rules,
   summary rule
3. Constituent registry — §6.1
4. Constituent assessments — 80, grouped by candidate, each with its checks, both axes and numbers
5. Candidate summaries — 34, derived, each with its full status profile
6. Status counts per dimension over the 40 assessment units — descriptive only
7. Unresolved items — contract U1–U11, and any item the build records
8. D1–D8 cross-reference — cited, unchanged
9. Deferred item — N2, sentence B4 only
10. Questions handed to PHASE 2
11. Diagnostic cross-tab — layer C
12. Provenance and determinism

### 13.2. Evidence `docs/evidence/06-leakage-evidence/evidence.json`

Top-level keys:

- `provenance` · `enums` · `status_rules`
- `candidates` · `constituents` · `wording_classes`
- `measurements_new` · `reused_sources`
- `assessments` · `candidate_summaries`
- `unresolved` · `discrepancy_crossref` · `deferred`
- `diag_crosstab` · `ast`

### 13.3. Boundary statements — constants shared by render and validate

| Code | Sentence |
|---|---|
| B1 | STEP 1.7 records evidence and status only. It does not recommend keeping, dropping or selecting any column, and it does not state that any column is safe, leak-free, approved or rejected. |
| B2 | A leakage-assessment status describes only the evidence observed within STEP 1.7 scope; NO_SIGNAL_OBSERVED does not mean leak-free, safe to use, an approved feature, or that no leakage is possible later. |
| B3 | The MONTHS_BALANCE sign convention is not used to infer the sign convention of any DAYS_ column, which remains UNRESOLVED; each table's MONTHS_BALANCE uses only its own description. |
| B4 | N2 is PENDING / DEFERRED and was not executed. |
| B5 | STEP 1.7 defines no leakage threshold; the feature-level leakage audit, the threshold and its application belong to PHASE 2. |
| B6 | TARGET was not read, no new TARGET-based measurement was made, and the TARGET description is not used to infer when any other column is available. |
| B7 | The value 365243 keeps the status [CHƯA XÁC ĐỊNH]. |
| B8 | The phase in which the leakage threshold is fixed is worded differently in plan.md PHASE 3 and in DEC-030; this report records the difference and does not resolve it. |

## 14. Prohibited operations

`[OWNER-LOCKED]` Contract §17 in full, with the plan-review and reconciliation decisions:

| Area | Prohibited |
|---|---|
| Data | modifying raw data; writing processed data; reading `application_train.csv` as data (§3.2) |
| Features | constructing, aggregating or evaluating features; delinquency rates, payment ratios, recency/frequency/monetary features |
| Target | TARGET reads; bad rate; AUC; Gini; IV; WOE; MI; target-conditioned tests; inferring availability from the TARGET description (Q1) |
| Modelling | training, tuning, calibration, SHAP, adversarial validation, feature selection |
| Splits | train/validation/Holdout splitting; opening the Holdout |
| Values | imputation, encoding, scaling; replacing, transforming or labelling `365243` |
| Time | reconstructed dates of any kind (PGD-3); calendar conversion; time windows; temporal split or ranking; difference or ordering between two columns (OD-G); a universal zero rule (Q4) |
| Structure | joins; aggregation; deduplication including N2; identity inference; fuzzy linkage; leakage inferred from a key or column-set role (A5, R1); expanding CS-15 into independent semantic assessments (R1); sharing a status between units by implication (R2) |
| Semantics | `DAYS_*` sign from `MONTHS_BALANCE` or from observed values; `MONTHS_BALANCE` meaning between tables (Q3, C3); `REALIZED` from names or intuition (Q5, C2); availability from scheduled wording alone (A4); inference from column names |
| Output | leakage thresholds; keep/drop, safe/unsafe, approved/rejected wording; figures; one status over constituents that differ (Q7, C1) |
| Governance | new DEC; filling `[CHƯA CHỐT]`; editing D1–D8, the frozen module, the roadmap, the journal or the decision log; changing the contract without Owner approval; starting PHASE 2 or STEP 1.8 |

## 15. Handoff to STEP 1.8

`[CONSEQUENCE]` STEP 1.8 "Coverage + Phase 2-ready Handoff" depends on STEP 1.1–1.7
(`nhat-ky-thuc-thi.md` Phần 2). STEP 1.7 hands over:

| Item | Content |
|---|---|
| Evidence register | 80 dimension assessments over 40 assessment units, and 34 derived candidate summaries — evidence, not a feature list |
| Unresolved items | U1–U11 and any recorded during the build |
| PHASE 2 questions | one `phase2_question` per candidate summary |
| Deferred item | N2, still PENDING / DEFERRED |
| Not handed over | any keep/drop list, feature safety statement, threshold or feature eligibility |

`[OWNER-LOCKED]` STEP 1.8 starts only through its own brainstorm, contract and Owner approvals. It never
starts automatically after STEP 1.7.

## 16. File scope and commits

| Scope | Files |
|---|---|
| Created during cook | `scripts/leakage_evidence.py` · `docs/06-leakage-evidence.md` · `docs/evidence/06-leakage-evidence/evidence.json` |
| Edited in EXEC-14, only with Owner permission | `README.md` · `plans/260925-roadmap-phase-0-10/nhat-ky-thuc-thi.md` |
| Never touched | `scripts/khao_sat_chung.py` · `scripts/khao_sat_*.py` · `scripts/temporal_semantics.py` · `src/**` · `tests/**` · `data/**` · `docs/quyet-dinh-da-chot.md` · `docs/00-pham-vi-du-an.md` · `docs/tu-dien-du-lieu.md` · `docs/01-*` … `docs/05-*` · `docs/evidence/01-*` … `docs/evidence/05-*` · `plan.md` · every STEP 1.1–1.6 contract and plan · `execution-contract-step-1-7.md` · `requirements.in` · `requirements.txt` · `.gitignore` · `docs/khao-sat-chi-so-credit-scoring.md` · `docs/tieu-chi-danh-gia-du-an.md` |

`[CONSEQUENCE]` Commits follow the STEP 1.6 pattern:

- a technical commit, then a separate bookkeeping commit;
- no amend; staged by explicit paths only; no push unless the Owner asks;
- the contract and this plan are committed with the technical commit only if the Owner approves.

## 17. Definition of Done

| # | Criterion |
|---|---|
| 1 | 17 candidates; 40 assessment units as in §6.1 (39 constituent columns + 1 predefined column-set structural/key unit); 80 dimension assessments; 34 derived summaries; shared physical columns meet R2 |
| 2 | Every check carries both axes; every assessment carries exactly one P1 status, reproducible from §8.4; every summary reproducible from §8.5, holding no evidence of its own and never collapsing different constituents |
| 3 | Every number is `REUSED`, `NEW` or `derived calculation`; every REUSED number matches its pinned source; 0 derived calculations unless justified |
| 4 | The six NEW counts of §6.2 are the only raw measurements; `application_train.csv` is never read as data |
| 5 | 0 FAIL across the 46 gates; each `NOT_APPLICABLE` has a reason and is counted apart from PASS |
| 6 | 32 mutation cases FAIL their target gates; the baseline has no FAIL |
| 7 | 3 builds `PYTHONHASHSEED` `0 → 1 → 0`, 2 products byte-identical; raw integrity 8/8 before and after |
| 8 | D1–D8, carried axes and the `365243` status unchanged; `DAYS_*` sign still UNRESOLVED; no Q1, Q3, Q4, Q5, C2, C3 or A1–A5 inference |
| 9 | N2 not executed; 0 figures; 0 thresholds; 0 verdict wording |
| 10 | `scripts/khao_sat_chung.py` has 0 changed lines; the contract matches its pinned SHA-256 |
| 11 | DEC 48 · `DEC-049+` 0 · `[CHƯA CHỐT]` 8; source-of-truth 0 changes |
| 12 | The two PHASE 4 proposal files remain untracked and untouched |

## 18. Points for Owner review before cook

### 18.1. Decisions applied

`[OBSERVED]` Q1–Q8, E1–E4, C1–C3, R1–R4, SF and A1–A5 of 2026-09-29 are recorded in Document control and
applied in the sections listed there.

### 18.2. Contract reconciliation — done

`[OBSERVED]` C1–C3 and R1–R4 were applied to the contract; its SHA-256 is pinned above.

| # | Contract change |
|---|---|
| C1 | P1 text, §8 status table, §18 P6 bullet, §19.1 schema and constraints, §20, §21 V4 and V8, §23 wording — constituent column as the base evidence unit; candidate summaries derived only |
| C2 | §11 wording table — *"first due"* moved to a temporal-event row; the realized row keeps only the explicitly realized example; locked C2 statement added |
| C3 | §10 consequence and §18 CE-7 — no reference-point reading of `bureau_balance` `MONTHS_BALANCE = 0`; no transfer from `POS_CASH_balance` |
| R4 | §11 — *"supposed to be"* and *"expected termination"* sit in the temporal-event row, not the as-of-application row; the separation is kept (R4) |
| R1, R2 | §8 C1 block and §19.1 — CS-15 as a predefined column-set structural/key unit; the three conditions for a shared physical column; no status shared by implication |
| R3 | §27.3 — no external source opened merely to produce an OUTCOME `NO_SIGNAL_OBSERVED` result |

### 18.3. Remaining ambiguities

`[OBSERVED]` None open. R1–R4 were decided by the Owner on 2026-09-29. For visibility: R2 applies to two
shared physical columns, `SK_ID_CURR` (CS-14, CS-16) and `DAYS_DECISION` (CS-09, CS-11); §6.1 defines a
separate question, procedure and provenance for each.

## 19. Status

| Item | Status |
|---|---|
| Execution contract | approved 2026-09-29; reconciled with C1–C3 and R1–R4 |
| Execution plan | **revised draft — this document**, awaiting Owner approval |
| `ck cook` | not run; not authorized |
| Implementation artifacts | none created |
| Commit / push | none |
| STEP 1.8 | not started; no auto-chain |
