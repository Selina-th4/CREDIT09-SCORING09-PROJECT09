# STEP 1.8 Execution Contract — PHASE 1 Handoff

**Status:** `[OWNER-APPROVED]` 2026-09-30 — decisions OQ-1 … OQ-11, the historical-immutability rule, the
review corrections C1–C6, R7, R8 and the final review points FP-A, FP-B, FP-C. `ck cook` is authorized
after the consistency check of this contract and of the execution plan.
**Execution plan:** [`execution-plan-step-1-8.md`](execution-plan-step-1-8.md), pinned to this contract.
**Baseline:** `HEAD = origin/main = 6682940` · DEC 48 · `DEC-049+` 0 · `[CHƯA CHỐT]` 8
**`BUILD_DATE`:** `2026-09-30` — provenance metadata only; the clock is never read.
**Order:** `1.7` closed → `1.8`. No automatic continuation into PHASE 2.

---

## Document control

| Item | Value |
|---|---|
| Language | English — project convention from STEP 1.6 onward; a documentation convention, not a DEC |
| Hierarchy | **PHASE → STEP → PHA** (§2) |
| Derived from | the STEP 1.8 brainstorm, the Owner decisions of 2026-09-30, the committed STEP 1.1–1.7 artifacts at `6682940` |
| Decisions created | none — no DEC, no `[CHƯA CHỐT]` entry filled |
| Open before cook | none; the consistency check of this contract and the plan |

---

## 1. Purpose

STEP 1.8 is the final PHASE 1 handoff gate:

```
PHASE 1 evidence → coverage audit → provenance audit → relationship audit
  → carry-forward register → PHASE 2 Entry Contract → readiness verdict
```

It is **not** another EDA round, and it produces no feature, no model and no threshold.

## 2. Terminology and hierarchy

`[OWNER-LOCKED]` The project hierarchy is **PHASE → STEP → PHA**:

| Level | Meaning | Example |
|---|---|---|
| PHASE | roadmap level | PHASE 1, PHASE 2 |
| STEP | unit of work inside a PHASE | STEP 1.8 |
| PHA | sub-stage or execution cluster inside a STEP, when one is needed | — |

`EXEC-1 … EXEC-16` are the execution stages of STEP 1.8. They are never called PHASE. Historical
artifacts keep their committed wording; they are not renamed.

## 3. Owner decisions

| ID | Decision | Applied in |
|---|---|---|
| OQ-1 | **Option B.** Historical STEP 1.3 artifacts are immutable. The K8 defect is handled by an erratum, NEW measurements M-1 and M-2, and a provenance trace | §9, §10, §17 |
| OQ-2 | `application_train.csv` is read only with `usecols=["SK_ID_CURR"]`; `TARGET` is never read; an AST and runtime guard detects any `TARGET` access | §6 |
| OQ-3 | exactly three provenance classes: `REUSED`, `NEW`, `DERIVED CALCULATION`; P3 applies exactly | §8 |
| OQ-4 | (a) structural measurements M-1 … M-6; (c) exact dictionary-source reconciliation. No six-table customer-presence profile | §10, §12 |
| OQ-5 | N2 stays DEFERRED to PHASE 2; it is recorded in the carry-forward register | §14 |
| OQ-6 | a feature derived from a raw column with SIGNAL_NOT_EXCLUDED needs a feature-level leakage audit record before it enters the PHASE 2 feature contract — additional audit, not exclusion | §15, §16 |
| OQ-7 | the leakage-threshold discrepancy is preserved and surfaced, not resolved; `[CHƯA CHỐT]` item 1 and `plan.md` are unchanged; neither DEC-030 nor `plan.md` overrides the other | §7, §14 |
| OQ-8 | the coverage universe is the 218 distinct physical raw columns; "important business columns" stays UNDEFINED / OWNER DECISION REQUIRED | §13, §14 |
| OQ-9 | historical journal entries are immutable; bookkeeping only appends | §9, §19 |
| OQ-10 | English artifacts; five files; 0 figures | §18 |
| OQ-11 | the PHASE 2 Entry Contract is a formal deliverable: a dedicated report section and a structured `phase2_entry_contract` object | §16 |
| IMM | historical STEP 1.1–1.7 artifacts are immutable; a correction found after closure is handled by erratum + NEW measurement + provenance trace | §9 |
| C1 | conflict principle, §7 | §7 |
| C2 | derived formulas reference operand IDs, never numeric literals | §8, §10 |
| C3 | non-zero M-5/M-6 is a structural finding only | §11 |
| C4 | the carry-forward harvest is deterministic; no inference from prose | §14 |
| C5 | units, dimension assessments, candidate summaries and per-status counts are never collapsed | §15 |
| C6 | Holdout wording: the execution-boundary statement of §5 | §5 |
| R7 | references are repository-relative path, line range, JSON key and commit SHA; no user-interface URL | §8 |
| R8 | the 181 no-status columns are derived, never hard-coded | §10, §15 |
| FP-A | semantics of READY WITH CARRY-FORWARD | §17 |
| FP-B | semantics of non-zero M-3/M-4 | §11 |
| FP-C | meaning of the coverage-matrix gate | §13 |
| OD-DR8 | narrow dictionary normalisation rule (a): U+0085 with adjacent whitespace becomes one ASCII space; DR-8 stays a hard gate | §12 |

`[CONSEQUENCE]` None of these creates a DEC. DEC stays 48, `DEC-049+` stays 0, `[CHƯA CHỐT]` stays 8.

## 4. Scope

1. **B1 — blocker.** STEP 1.3 measured K8 without intersecting `application_train`
   (`scripts/khao_sat_bureau.py:137-138`). STEP 1.8 measures `bureau` and `bureau_balance` customer
   coverage anew (M-1, M-2) and records an erratum.
2. **B2 — blocker.** The relationship of POS/CARD `SK_ID_PREV` to `previous_application` was left to
   STEP 1.8 (`plans/260925-roadmap-phase-0-10/phu-luc-step-1-5-pos-card.md` §2). STEP 1.8 measures it
   (P-1 … P-3, M-3 … M-6).
3. Exact reconciliation of `HomeCredit_columns_description.csv` with `docs/tu-dien-du-lieu.md`.
4. A 7 × 11 coverage matrix, a relationship/key audit, a provenance register, a deterministic
   carry-forward register, the leakage handoff, the PHASE 2 Entry Contract and a computed readiness
   verdict.

## 5. Non-goals

- no `TARGET` read, no target statistic, no bad rate, AUC, Gini, IV, WOE or MI;
- no feature engineering, feature selection, preprocessing, imputation or encoding;
- no model training, tuning, calibration or SHAP;
- no N2;
- no leakage threshold and no resolution of the threshold discrepancy;
- no leakage verdict and no KEEP, DROP, SAFE or UNSAFE decision;
- no business-importance ranking;
- no six-table customer-presence profile;
- no new data dictionary;
- no figure;
- no edit to `plan.md` or to any historical artifact.

`[OWNER-LOCKED]` C6 — **STEP 1.8 creates, reads, writes, or consults no split/Holdout artifact.** No
split is created, no Holdout is opened, no split or Holdout artifact is consulted, and no
target-conditioned operation occurs. This is an execution-boundary statement for the governed STEP 1.8
execution; it makes no claim about files outside that boundary.

## 6. Raw-read registry

`[OWNER-LOCKED]` OQ-2, OQ-4. The only raw reads. The validator compares the script's registry with this
table; any difference, and any other raw read, is a hard stop.

| # | Raw file | usecols | Encoding |
|---|---|---|---|
| 1 | `HomeCredit_columns_description.csv` | `["Unnamed: 0", "Table", "Row", "Description", "Special"]` | latin-1 |
| 2 | `application_train.csv` | `["SK_ID_CURR"]` | utf-8 |
| 3 | `bureau.csv` | `["SK_ID_CURR", "SK_ID_BUREAU"]` | utf-8 |
| 4 | `bureau_balance.csv` | `["SK_ID_BUREAU"]` | utf-8 |
| 5 | `previous_application.csv` | `["SK_ID_PREV", "SK_ID_CURR"]` | utf-8 |
| 6 | `POS_CASH_balance.csv` | `["SK_ID_PREV", "SK_ID_CURR"]` | utf-8 |
| 7 | `credit_card_balance.csv` | `["SK_ID_PREV", "SK_ID_CURR"]` | utf-8 |

`installments_payments.csv` is not read. `application_test.csv` and `sample_submission.csv` are never
referenced (DEC-005, DEC-006). `data/raw/CHECKSUMS.txt` integrity is verified with `verify_raw_data()`
before and after every build and every validation run.

## 7. Conflict principle and source roles

`[OWNER-LOCKED]` C1:

> Historical and governance conflicts are preserved and surfaced. No conflict is resolved implicitly.
> Any governance resolution requires an explicit Owner decision.

| Type of fact | Authoritative source | Rule on disagreement |
|---|---|---|
| Observed raw facts | raw data, checksummed | a disagreement with the dictionary is recorded as a discrepancy; neither source wins |
| Published semantics | `HomeCredit_columns_description.csv`; `docs/tu-dien-du-lieu.md` is its rendering | a reconciliation mismatch is a stop |
| Committed numbers | evidence JSON 01–06 at their pinned commits; reports R01–R06 are build outputs of them | a report/evidence disagreement is a stop |
| Governance | the decision log, `plan.md`, `docs/00-pham-vi-du-an.md`, the STEP 1.2–1.7 contracts and plans, the STEP 1.8 decisions | not ranked against each other; a conflict is preserved and surfaced |

`[OWNER-LOCKED]` OQ-7 — the leakage-threshold discrepancy is recorded as declared item DCL-1 (§14) with
three anchors and the status `UNRESOLVED`:

| Source | Exact anchor |
|---|---|
| `plans/260925-roadmap-phase-0-10/plan.md:155` | `Ngưỡng cụ thể cho phạm vi 7 bảng sẽ chốt ở đầu PHASE 3` |
| `docs/quyet-dinh-da-chot.md`, DEC-030 | `ngưỡng này được xác định ở **PHASE 2**` |
| `docs/00-pham-vi-du-an.md` §13 | `\| 1 \| Ngưỡng cảnh báo rò rỉ cho phạm vi 7 bảng \| **2** \|` |

STEP 1.8 does not state which source governs. The threshold remains an OWNER DECISION REQUIRED item at the
appropriate PHASE 2 boundary.

## 8. Provenance rules

`[OWNER-LOCKED]` OQ-3, P3, C2, R7.

- **Classes.** Exactly `REUSED`, `NEW`, `DERIVED CALCULATION`. No other class exists.
- **REUSED** only if all four hold: same definition, same population, same computation, provenance
  recorded as evidence file, commit and JSON key (contract STEP 1.7 §14).
- **NEW** is measured in this run from the raw registry of §6. A NEW value is never labelled REUSED.
- **DERIVED CALCULATION** records a formula over operand IDs and one operand record per operand (ID,
  source key, value, class, source). A formula never contains a numeric literal; a runtime value appears
  only as the evaluated result. An arithmetic reconstruction is never REUSED.
- **Every numeric claim** carries: ID, value, class, source, definition, population, and
  `reusable_in_phase2` ∈ {`DESCRIPTIVE_CONTEXT_ONLY`, `NOT_REUSABLE`}.
- **No silent reuse.** An old number whose definition differs from the new definition is never reused as
  that new quantity. The STEP 1.3 values of K8a and K8b appear only in the erratum, with the role
  `HISTORICAL_VALUE_DEFINITION_INCORRECT`; the K8b value is also an X-6 operand under its code-level
  definition (§10).
- **PHASE 2 reuse.** A STEP 1.8 number is descriptive context only, never a preprocessing parameter.
- **References.** Repository-relative path, line range, JSON key and commit SHA. No absolute path and no
  user-interface URL.

## 9. Historical immutability

`[OWNER-LOCKED]` OQ-1, OQ-9, IMM.

| Item | Rule |
|---|---|
| Base commit | `6682940` |
| Immutable | every file tracked at `6682940` under `docs/`, `plans/`, `scripts/`, `src/`, `tests/` and `data/`, except the append-only files below |
| Append-only | `README.md` (rows may be added); `plans/260925-roadmap-phase-0-10/nhat-ky-thuc-thi.md` (sections and a current-state reconciliation note may be appended; historical entries are never rewritten) |
| Enforcement | byte identity of each immutable path with its blob at `6682940`, before and after the build |
| Correction pattern | erratum + NEW measurement + provenance trace; never mutation |

The erratum records: the historical keys and values, the code cause
(`scripts/khao_sat_bureau.py:137-138`, no intersection with `application_train`), the statement *the
historical STEP 1.3 K8 definition was incorrect*, the NEW replacements, the cross-checks X-1 and X-6, and
the fact that no STEP 1.3 file was changed.

## 10. Measurement definitions

Set algebra uses `pandas.Index` (`intersection`, `difference`) and `Series.isin` only.

| Symbol | Definition |
|---|---|
| `U` | `Index` of the distinct `application_train.SK_ID_CURR` |
| `B` | `Index` of the distinct `bureau.SK_ID_CURR` |
| `BB` | `Index` of the distinct `bureau_balance.SK_ID_BUREAU` |
| `R` | `Index` of the distinct `bureau.SK_ID_CURR` over rows whose `SK_ID_BUREAU` is in `BB` |
| `PV`, `PP`, `CP` | `Index` of the distinct `SK_ID_PREV` of `previous_application`, POS, CARD |

| ID | Class | Definition | Components (NEW) |
|---|---|---|---|
| M-1 | NEW | `len(B ∩ U)` | `M-1.B = len(B)`, `M-1.B_minus_U = len(B \ U)` |
| M-2 | NEW | `len(R ∩ U)` | `M-2.R = len(R)`, `M-2.R_minus_U = len(R \ U)` |
| M-3 | NEW | `len(PP \ PV)` | `M-3.matched = len(PP ∩ PV)` |
| M-4 | NEW | `len(CP \ PV)` | `M-4.matched = len(CP ∩ PV)` |
| M-5 | NEW | number of `SK_ID_PREV` in `PP ∩ PV` whose POS `SK_ID_CURR` differs from the `previous_application` `SK_ID_CURR`; `NOT_APPLICABLE` when `PP ∩ PV` is empty | `M-5.compared` |
| M-6 | NEW | the same for CARD | `M-6.compared` |

Preconditions, in-run and against REUSED operands; a failure is a stop:

| ID | Condition |
|---|---|
| P-1 | `previous_application` rows == `len(PV)` in this run, and `PV_K3 == PV_ROWS` |
| P-2 | distinct POS `(SK_ID_PREV, SK_ID_CURR)` pairs == `len(PP)` in this run, and `PC_PAIRS == PC_PREV_K3` |
| P-3 | the same for CARD, with `CC_PAIRS == CC_PREV_K3` |

Operands (REUSED; `file · key` in the pinned evidence):

| Operand | Source |
|---|---|
| `A_N` | 01 · `F.id_phan_biet` |
| `B_K3` | 02 · `K.K3_cardinality."bureau.SK_ID_CURR_phan_biet"` |
| `B_K6b` | 02 · `K.K6b_mo_coi_bureau_khong_co_o_application_train` |
| `B_K8a_HIST` | 02 · `K.K8_do_phu.K8a_truc_tiep_bureau` — erratum role only |
| `B_K8b_HIST` | 02 · `K.K8_do_phu.K8b_gian_tiep_bureau_balance_qua_bureau` — erratum role; X-6 operand under its code-level definition `len(R)` (`scripts/khao_sat_bureau.py:134-137`) |
| `P_K3`, `P_K6b`, `P_K8` | 03 · `K.K3_cardinality."previous_application.SK_ID_CURR_phan_biet"`, `K.K6b_mo_coi_khach.previous_application_khong_co_o_application_train`, `K.K8_do_phu.K8a_previous_application` |
| `I_K3`, `I_K6b`, `I_K8` | 03 · `K.K3_cardinality."installments_payments.SK_ID_CURR_phan_biet"`, `K.K6b_mo_coi_khach.installments_payments_khong_co_o_application_train`, `K.K8_do_phu.K8b_installments_payments` |
| `PC_K3`, `PC_K6`, `PC_K8` | 04 · `K.K3_cardinality."POS_CASH_balance.SK_ID_CURR_phan_biet"`, `K.K6_mo_coi_khach.POS_CASH_balance_khong_co_o_application_train`, `K.K8_do_phu.K8a_POS_CASH_balance` |
| `CC_K3`, `CC_K6`, `CC_K8` | 04 · `K.K3_cardinality."credit_card_balance.SK_ID_CURR_phan_biet"`, `K.K6_mo_coi_khach.credit_card_balance_khong_co_o_application_train`, `K.K8_do_phu.K8b_credit_card_balance` |
| `PV_K3`, `PV_ROWS` | 03 · `K.K3_cardinality."previous_application.SK_ID_PREV_phan_biet"`, `bang.previous_application.A.so_dong` |
| `PC_PREV_K3`, `PC_PAIRS` | 04 · `K.K3_cardinality."POS_CASH_balance.SK_ID_PREV_phan_biet"`, `bang.POS_CASH_balance.F.so_to_hop_khoa_phan_biet` |
| `CC_PREV_K3`, `CC_PAIRS` | 04 · `K.K3_cardinality."credit_card_balance.SK_ID_PREV_phan_biet"`, `bang.credit_card_balance.F.so_to_hop_khoa_phan_biet` |

The definition basis of the four valid K8 operands is `scripts/khao_sat_previous.py:234-235` and
`scripts/khao_sat_pos_card.py:467-468`.

Derived cross-checks (DERIVED CALCULATION; formulas over operand IDs):

| ID | Formula | Must equal |
|---|---|---|
| X-1 | `B_K3 − B_K6b` | M-1 |
| X-2 | `P_K3 − P_K6b` | `P_K8` |
| X-3 | `I_K3 − I_K6b` | `I_K8` |
| X-4 | `PC_K3 − PC_K6` | `PC_K8` |
| X-5 | `CC_K3 − CC_K6` | `CC_K8` |
| X-6 | `M-2.R − B_K8b_HIST` | 0 |
| X-7 | `M-3.matched + M-3` | `PC_PREV_K3` |
| X-8 | `M-4.matched + M-4` | `CC_PREV_K3` |

Derived values (DERIVED CALCULATION):

| ID | Formula |
|---|---|
| DV-1 | `M-1 / A_N` |
| DV-2 | `M-2 / A_N` |
| DV-3 `N_RAW` | sum of the lengths of the seven committed schema lists `A.cot_theo_thu_tu` (01) and `bang.<table>.A.cot_theo_thu_tu` (02–04) |
| DV-4 `N_STATUS` | number of distinct `(table, column)` pairs in evidence 06 `constituents[]` with `column_set` false |
| DV-5 `N_NO_STATUS` | `N_RAW − N_STATUS`; the set `NO_STATUS_SET = RAW_SET \ STATUS_SET` |

Further derived counts used by the coverage matrix and the leakage handoff (DV-6 onward) follow the same
rules: a formula over operand IDs, no numeric literal.

## 11. Semantics of structural findings

`[OWNER-LOCKED]` C3, FP-B.

> M-5/M-6 measure structural key consistency only. A non-zero mismatch count is a structural finding. It
> does not by itself establish semantic error, data corruption, leakage, or feature rejection.

> A non-zero M-3/M-4 is a structural unmatched-key finding only. It does not establish data corruption,
> semantic error, leakage, invalid data, feature rejection, DROP, SAFE or UNSAFE.

A non-zero M-3 … M-6 is recorded, becomes a carry-forward item with `blocks_phase2_start = false`, and is
escalated in the Owner review packet. It becomes a blocker only with a concrete reason **and** an explicit
Owner decision ID.

## 12. Dictionary reconciliation rules

`[OWNER-LOCKED]` OQ-4(c). Reconciliation only; no new dictionary.

- Raw side: read #1 of §6. Record key: `Table` + `Unnamed: 0`.
- Markdown side: the rows of `docs/tu-dien-du-lieu.md` §7.1–7.7 (table header
  `| Table | Column | Official Description | Dictionary Source | Raw Schema Status | Notes |`). Record key:
  the label and `#N` of `Dictionary Source`.
- Checks DR-1 … DR-8:

| ID | Check |
|---|---|
| DR-1 | record count, overall and per label |
| DR-2 | the md `Table` equals the raw label mapped to the raw table name (`application_{train\|test}.csv` → `application_train.csv`; the other labels unchanged) |
| DR-3 | the raw `Row` mapped through `DICTIONARY_NAME_FIXES` equals the md `Column` |
| DR-4 | records with `Raw Schema Status` = `DICTIONARY_ONLY`, and their columns in `DICTIONARY_PHANTOM_COLUMNS` |
| DR-5 | the raw `Description` equals the md description under the closed normalisation set |
| DR-6 | records whose equality needs rule (a) |
| DR-7 | the raw `Special` equals the md `Special:` segment of `Notes`; a missing `Special` means no such segment |
| DR-8 | mismatches: any record failing DR-2, DR-3, DR-5 or DR-7, or present on one side only. **DR-8 > 0 is a stop** |

- Closed normalisation set: (a) U+0085 (NEL) together with any immediately adjacent whitespace
  characters is replaced by exactly one ASCII space; (b) Markdown `\|` is unescaped; (c) whitespace at
  the cell boundary is trimmed. `Notes` segments are separated by `; `. No other rule may be added during
  cook; needing one is a stop.

`[OWNER-LOCKED]` OD-DR8 of 2026-09-30 — rule (a) is intentionally narrow. It applies to U+0085 only. It is
not a generic whitespace-collapsing rule, it normalises no other whitespace, it modifies no raw data and it
does not modify `docs/tu-dien-du-lieu.md`. It only reconstructs the rendering already present in the
historical STEP 1.1 artifact, so that DR-8 stays a hard gate. DR-8 > 0 remains a stop and RG-5 is unchanged.

Provenance of the rule, recorded in the report and the evidence:

- the raw dictionary record `bureau_balance.csv #144` (`STATUS`) contains U+0085 with adjacent whitespace;
- the historical STEP 1.1 artifact renders that record with the spacing already collapsed to one space;
- the STEP 1.1 wording (section 8.1 of the dictionary: U+0085 replaced by one space) did not fully describe
  this specific rendering behaviour;
- STEP 1.8 therefore adopts rule (a) as a STEP 1.8 reconciliation rule, and this does not retroactively
  rewrite STEP 1.1.

## 13. Coverage matrix semantics

`[OWNER-LOCKED]` FP-C, OQ-8.

- Rows: the 7 raw feature tables. Dimensions (11): raw integrity; dictionary/semantic coverage; grain; key
  structure; cardinality; customer coverage; relationship/structural context; temporal semantics; anomaly
  observations; leakage evidence; PHASE 2 handoff implications.
- Cell status vocabulary: `COVERED` (committed or NEW STEP 1.8 evidence exists and is traced — this does
  not mean complete or resolved) · `COVERED_WITH_ERRATUM` · `NOT_ASSESSED` · `OUT_OF_SCOPE` ·
  `NOT_APPLICABLE`. `NOT_ASSESSED` and `OUT_OF_SCOPE` carry a reason and, where applicable, a
  carry-forward item.
- The coverage-matrix gate requires that the cells STEP 1.8 declared as the B1/B2 deliverables are
  assessed: customer coverage of `bureau` and `bureau_balance` (M-1, M-2) and the relationship of POS and
  CARD to `previous_application` (M-3 … M-6). It does **not** require every possible relationship in the
  dataset to be `COVERED`. A relationship or question outside scope, or without enough evidence, is not
  fabricated, not inferred, not forced to `COVERED` and not re-labelled to pass a gate; it is recorded as
  `OUT_OF_SCOPE`, `NOT_ASSESSED` or carry-forward.
- "Important business columns" is `UNDEFINED / OWNER DECISION REQUIRED` and is never equated with the
  218-column coverage universe.

## 14. Carry-forward harvest

`[OWNER-LOCKED]` C4. Only deterministic, machine-readable structures are parsed. A Markdown table is
located by its exact heading **and** the exact header row of the first table after it. No prose is
interpreted, and no unresolved item is inferred from narrative text.

| ID | Source | Anchor | Destination column |
|---|---|---|---|
| H-1 | `docs/01-khao-sat-application-train.md` | `## Bàn giao` · `\| Nội dung \| Đích \|` | 2 |
| H-2 | `docs/02-khao-sat-bureau.md` | `## Bàn giao` · `\| Nội dung \| Đích \|` | 2 |
| H-3 | `docs/03-khao-sat-previous.md` | `## 11. Hạn chế và bàn giao` · `\| Nội dung \| Đích \|` | 2 |
| H-4 | `docs/04-khao-sat-pos-card.md` | `## 12. Hạn chế và bàn giao` · `\| Nội dung \| Đích \|` | 2 |
| H-5 | `docs/tu-dien-du-lieu.md` | `## 9. Limitations / unresolved` · `\| Nội dung \| Thuộc \|` | 2 |
| H-6 | `plans/260925-roadmap-phase-0-10/execution-contract-step-1-6.md` | `## 2. Out of scope` · `\| Not done \| Belongs to \|` | 2 |
| H-7 | `plans/260925-roadmap-phase-0-10/nhat-ky-thuc-thi.md` at `6682940` | `### STEP 0.8 — Pre-Phase-1 Readiness Audit` · `\| # \| Khoảng trống \| Trạng thái hiện tại \|` | 3 |
| H-8 | 05 | `discrepancy_registry[]` | — |
| H-9 | 05, 06 | `value_365243`; `value_365243_status` | — |
| H-10 | 06 | `unresolved.contract[]` (U1–U11) | — |
| H-11 | 06 | `unresolved.build_recorded[]` | — |
| H-12 | 06 | `candidate_summaries[].phase2_question` | — |
| H-13 | 06 | `deferred` (N2) | — |
| H-14 | 06 | `assessments[]` with status SIGNAL_NOT_EXCLUDED or NOT_ASSESSABLE | — |

Row classification — a fixed token rule on the destination cell only: `PHASE 2` → `CARRY_FORWARD`;
otherwise `STEP 1.8` → `CONSUMED_BY_STEP_1_8`; otherwise a `STEP 1.0` … `STEP 1.7` reference →
`CONSUMED_BY_EARLIER_STEP`; a cell equal to `—` → `NO_DESTINATION`. A cell matching none is a stop. JSON
records H-8 … H-14 are `CARRY_FORWARD`.

Declared items — a fixed list; each anchor must be found exactly:

| ID | Item | Anchors |
|---|---|---|
| DCL-1 | leakage-threshold discrepancy — `GOVERNANCE`, `UNRESOLVED`, OWNER DECISION REQUIRED | the three anchors of §7 |
| DCL-2 | "important business columns" not defined | `plan.md`: `ý nghĩa nghiệp vụ của các cột quan trọng` |
| DCL-3 | orphan `SK_ID_CURR` in auxiliary tables; origin not investigated (DEC-005) | 02 `K.K6b_mo_coi_bureau_khong_co_o_application_train`; 03 `K.K6b_mo_coi_khach`; 04 `K.K6_mo_coi_khach` |
| DCL-4 | per-customer K5 counts include IDs outside `application_train` | 02 `K.K5b_khoan_vay_moi_khach`; 03 `K.K5b_ho_so_moi_khach` |
| DCL-5 | same-person question for the PHASE 2 split | 06 `constituents[]` `CS-14.C1` |

Grouping — a fixed map; every other record is its own item:

| Item | Records |
|---|---|
| threshold | DCL-1; H-5 row `Ngưỡng cảnh báo rò rỉ`; H-6 row `Leakage warning threshold`; H-10 `U11` |
| `365243` | H-9; H-10 `U3`; H-6 row ``Decision on handling `365243` `` |
| D1 | H-8 `D1`; H-10 `U6` |
| D6 | H-8 `D6`; H-10 `U7` |
| N2 | H-13; H-10 `U10` |
| same person | DCL-5; H-10 `U8` |
| SIGNAL_NOT_EXCLUDED | every H-14 record with that status |
| NOT_ASSESSABLE | every H-14 record with that status |
| PHASE 2 questions | every H-12 record |

Generated items: a non-zero M-3 … M-6 (§11).

Exact cover: every harvested record appears in exactly one register item or consumed list, and no item
cites a record outside the harvest or declared set. A missing anchor, an unparseable source or a
grouped row whose first cell differs from the map is a stop. D1–D8, `365243`, U1–U11,
SIGNAL_NOT_EXCLUDED and NOT_ASSESSABLE are never blockers by default.

## 15. Leakage handoff rules

`[OWNER-LOCKED]` C5, R8, OQ-6.

- Carried distinctly from evidence 06: 40 assessment units (39 constituent columns and 1 column-set unit),
  80 dimension assessments, 34 candidate summaries; per status: 8 SIGNAL_NOT_EXCLUDED dimension
  assessments, 7 NO_SIGNAL_OBSERVED dimension assessments, 65 NOT_ASSESSABLE dimension assessments,
  0 SIGNAL_OBSERVED dimension assessments. Every count is recomputed from evidence 06, never typed.
- The four statuses are never collapsed into SAFE, UNSAFE, LEAK-FREE, DROP or KEEP.
  *"SIGNAL_OBSERVED = 0 does not mean leakage-free."*
- Raw columns outside the STEP 1.7 register have **NO LEAKAGE STATUS FROM STEP 1.7**; they are never
  called NO_SIGNAL_OBSERVED. The set is derived (DV-3 … DV-5), and it must be disjoint from the status set.
- OQ-6 rule: *any feature derived from a raw column with SIGNAL_NOT_EXCLUDED requires a feature-level
  leakage audit record before entering the PHASE 2 feature contract. This is additional audit — not DROP,
  not UNSAFE, not automatic exclusion.*
- Evidence 06 is frozen. A later change of status is a new PHASE 2 assessment.

## 16. PHASE 2 Entry Contract requirements

`[OWNER-LOCKED]` OQ-11. A dedicated section of `docs/07-phase-1-handoff.md` and a `phase2_entry_contract`
object in `evidence.json`. Each item: `PEC-<A–E>-NN`, statement, sources, how PHASE 2 checks it.

| Section | Minimum content |
|---|---|
| A. PHASE 2 may use | the coverage table; key, grain and cardinality facts; the reconciled dictionary; STEP 1.6 classification and axes; the STEP 1.7 register as evidence; anomaly inventories and missingness as inputs; M-3 … M-6 |
| B. PHASE 2 must preserve | the four statuses; STEP 1.7 B1 and B2; D1–D8 UNRESOLVED; `365243` `[CHƯA XÁC ĐỊNH]`; the 8 `[CHƯA CHỐT]` groups; the conflict principle; DEC-028; DEC-029; DEC-039; DEC-041 and DEC-045; the `bureau_balance → bureau` route; the OQ-6 audit rule; P3; historical immutability |
| C. PHASE 2 must not infer | NO_SIGNAL_OBSERVED as evidence of safety; no status as NO_SIGNAL_OBSERVED; the `DAYS_` sign from `MONTHS_BALANCE`; cross-table meaning from a column name; scheduled as realized; "Current" as as-of application; outcome timing from the `TARGET` description; identity across `SK_ID_CURR`; the meaning of `NaN`, 0 or `365243`; the origin of orphan IDs; K5 counts as distributions over `application_train` customers; a structural finding as corruption; an importance ranking |
| D. PHASE 2 must revalidate | raw integrity; the key uniqueness its code relies on; the name fixes; coverage after every join; every PHASE 1 number its code consumes; split integrity |
| E. PHASE 2 requires Owner decision | the leakage threshold and the preserved discrepancy; handling of `365243`; N2; the same-person split question; the format of the SNE audit record; "important business columns" if needed; `NaN` and negative-value strategies; any structural finding of M-3 … M-6; any new DEC |

## 17. Readiness semantics and conditions

`[OWNER-LOCKED]` FP-A:

> READY WITH CARRY-FORWARD means that the PHASE 1 handoff and evidence package is complete enough to enter
> PHASE 2 within the execution boundary, while unresolved or carry-forward items remain that are not
> prerequisites of PHASE 2 start. It does not mean that every issue is resolved, that the data is proven
> leak-free, that all temporal semantics are resolved, that any feature is approved, or that the model
> methodology is complete. It is a PHASE 1 handoff/readiness state only.

The verdict is computed by the script and recomputed by the validator. **BLOCKED** if any holds:

| ID | Condition |
|---|---|
| RG-1 | raw integrity is not 8/8 |
| RG-2 | a pin fails, or a historical artifact was mutated |
| RG-3 | B1 open: M-1 or M-2 missing, or X-1, X-6 or `M-2 ≤ M-1` fails |
| RG-4 | B2 open: M-3 … M-6 missing, or X-7, X-8 or P-1 … P-3 fails |
| RG-5 | DR-8 > 0 |
| RG-6 | provenance incomplete |
| RG-7 | carry-forward exact cover fails, or an item lacks a field |
| RG-8 | the Entry Contract is incomplete |
| RG-9 | a governance violation: DEC ≠ 48, `DEC-049+`, `[CHƯA CHỐT]` ≠ 8, prohibited wording, `TARGET` access, a split/Holdout artifact touched within the boundary, a governance conflict resolved implicitly |
| RG-10 | an item has `blocks_phase2_start = true` with a concrete reason and an Owner decision ID |

**READY WITH CARRY-FORWARD:** no RG condition and a non-empty register. **READY:** no RG condition and no
item with `owner_decision_required` or a PHASE 2 boundary — unavailable while unresolved methodology
decisions remain.

## 18. Artifacts

| # | File | Created at |
|---|---|---|
| 1 | `plans/260925-roadmap-phase-0-10/execution-contract-step-1-8.md` | this document |
| 2 | `plans/260925-roadmap-phase-0-10/execution-plan-step-1-8.md` | plan stage; pinned to this contract |
| 3 | `scripts/phase1_handoff.py` | cook; `build` / `validate` modes, `--out-dir` |
| 4 | `docs/07-phase-1-handoff.md` | cook |
| 5 | `docs/evidence/07-phase-1-handoff/evidence.json` | cook |

0 figures. The two untracked PHASE 4 files are never touched.

## 19. Commit and bookkeeping boundary

- After cook: no commit, no push. Report to the Owner and stop.
- Technical commit — only with Owner permission: exactly the five files, explicit paths, message
  `feat: complete phase 1 step 1.8 phase 1 handoff`.
- Bookkeeping commit — only with Owner permission, separate: `README.md` rows and journal sections appended
  (§9); message `docs: sync phase 1 step 1.8 bookkeeping`.
- Push — only with Owner permission. No amend, no force.
- Declaring PHASE 1 closed is a separate Owner decision.

## 20. Stop conditions

Any L1 or L2 failure; a hard L3 failure; DR-8 > 0 or a new normalisation rule needed; a missing operand
key; a harvest or declared anchor not found or not deterministically parseable; any need to read another
file or column; `TARGET` access; any need for a threshold, a DEC or a `[CHƯA CHỐT]` value; any need to
resolve a governance conflict; a BLOCKED verdict after execution. A stop is reported to the Owner, never
patched around, and never fixed by mutating a historical file.

## 21. Execution status

| Item | Status |
|---|---|
| `ck brainstorm` | complete |
| Owner decisions OQ-1 … OQ-11 | complete — 2026-09-30 |
| Plan review corrections C1–C6, R7, R8 | complete — 2026-09-30 |
| Final review points FP-A, FP-B, FP-C | complete — 2026-09-30 |
| Execution contract | **approved — this document** |
| `ck cook` | authorized after the consistency check |
| Commit / push | none |
| PHASE 2 | not started |
