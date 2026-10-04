# STEP 2.6 Execution Contract — `POS_CASH_balance` and `credit_card_balance` aggregation

**Status:** `[CLOSED — Owner-approved 2026-10-04; code commit 302bbc9; closure recorded in the journal]`
**Execution plan:** [`execution-plan-step-2-6.md`](execution-plan-step-2-6.md)
**PHASE plan:** [`execution-plan-phase-2.md`](execution-plan-phase-2.md) §STEP 2.6
**Baseline:** `HEAD = origin/main = bb2a3bd` (STEP 2.5 closure) · tag `phase1-closed` → `5ef25a0`
**Governing decisions:** DEC-008, DEC-014, DEC-017, DEC-027, DEC-043, DEC-051, DEC-052, DEC-053, DEC-054,
DEC-055, DEC-056, DEC-057, DEC-058

---

## Document control

| Item | Value |
|---|---|
| Language | English — project convention from STEP 1.6 onward |
| Source of the rules | Owner review of the STEP 2.6 brainstorm, 2026-10-04: decisions OD26-01 to OD26-14 (cited as OD26-n). The STEP 2.4 and STEP 2.5 contracts are reused where this contract says so |
| Decisions created | None. No DEC is planned; governance stays DEC 59 · DEC-049+ 11 · `[CHƯA CHỐT]` 8 |
| Labels | `[OWNER-DECIDED OD26-n]` · `[OBSERVED]` (whole-table fact measured on the staged inputs or PHASE 1 evidence) · `[OWNER DECISION REQUIRED]` (needs the Owner before cook) |

## Provenance notes

| # | Note |
|---|---|
| P1 | PHASE 2 plan §STEP 2.6 names the files `src/features/pos_card.py` and `scripts/aggregate_pos_card.py`, evidence 13 and `docs/13`; it lists PEC-E-07 (NaN and negative money values of the card table) and PEC-E-08 (M-3 = 37,422, M-4 = 11,372) as Owner decisions. OD26-02, OD26-09 and OD26-10 settle them for STEP 2.6 |
| P2 | Coverage references: `PC_K8` = 289,444 and `CC_K8` = 86,905 (evidence 07, REUSED from STEP 1.4) |
| P3 | STEP 1.7 holds 4 assessments for the two tables, all on `MONTHS_BALANCE`: POS CS-13.C1 (OUTCOME `NOT_ASSESSABLE`, AVAILABILITY `NO_SIGNAL_OBSERVED`), CARD CS-13.C2 (both `NOT_ASSESSABLE`). None is `SIGNAL_NOT_EXCLUDED`, so the expected number of audit records is 0 |
| P4 | The closed STEP 2.4 validator and the committed STEP 2.5 PREV and INST validators recompute their contracts, provenance, no-fit scans and access scans from the current code. STEP 2.6 must not change the derived-feature vocabulary, the leakage-audit results of earlier inputs, the routing functions or the scan configuration seen by those gates |
| P5 | Lessons from the STEP 2.5 review are applied: commit subjects carry no phase labels (C-01); every gate title states exactly what it checks (C-02); the no-fit scan names `drop_duplicates` (C-03) |

---

## A. Scope and non-scope

**In scope:** a customer-level POS block from `POS_CASH_balance` and a CARD block from `credit_card_balance`; each
with a Development file and a sealed Holdout file; feature-contract entries, leakage provenance, evidence 13 and one
report (OD26-01, OD26-13).

**Out of scope:** assembly and the final contract (STEP 2.7); eligibility and the leakage threshold (STEP 2.8); PHASE 2
closure (STEP 2.9); any model, target association, WOE, IV, MI, calibration, SHAP or final predictor selection.

**Never built in STEP 2.6:** any `MONTHS_BALANCE` aggregate, recency, latest status, recent window, trend, status
transition, utilization, payment/balance or drawing/limit ratio, DPD rate, ever-delinquent flag, SUM of any kind,
cross-table POS/CARD/PREV feature, `CNT_INSTALMENT_FUTURE` feature.

**Kept unresolved:** NaN meaning (CF-H-4.r1), negative money values (CF-H-4.r2), zero modes (CF-H-4.r3), month gaps
(CF-H-4.r5), POS/CARD key overlap (CF-H-4.r6, observed 0), CF-H-11.PER_TABLE_NO_POINT, U1, the as-of reference.

## B. Source and grain map `[OBSERVED]`

| Item | `POS_CASH_balance` | `credit_card_balance` |
|---|---|---|
| Staged input | `data/interim/POS_CASH_balance.parquet`, 10,001,358 rows × 8 | `data/interim/credit_card_balance.parquet`, 3,840,312 rows × 23 |
| Grain | one monthly observation of one `SK_ID_PREV`; `(SK_ID_PREV, MONTHS_BALANCE)` unique; no full-row duplicate | same |
| Loans / accounts | 936,325 `SK_ID_PREV`; 1–96 rows each | 104,307 `SK_ID_PREV`; 1–96 rows each |
| Customers | 337,252; up to 26 loans; 233,516 with more than one loan | 103,558; up to 4 accounts; 740 with more than one |
| Ownership | every `SK_ID_PREV` belongs to one `SK_ID_CURR` | same |
| Link to `previous_application` | M-3 = 37,422 absent; M-5 = 0 mismatching | M-4 = 11,372 absent; M-6 = 0 mismatching |
| Outside `application_train` | 1,457,983 rows, 47,808 keys | 612,347 rows, 16,653 keys |
| Coverage reference | `PC_K8` = 289,444 | `CC_K8` = 86,905 |
| `MONTHS_BALANCE` | −96 … −1; no 0; 1,950 loans with month gaps | −96 … −1; no 0; 14 accounts with month gaps |
| `NAME_CONTRACT_STATUS` | 9 codes, evidence 04 vocabulary complete | 7 codes, evidence 04 vocabulary complete |
| Nulls | `CNT_INSTALMENT` 26,071; `CNT_INSTALMENT_FUTURE` 26,087 | null blocks on shared rows: 749,816 (ATM, OTHER, POS drawings and counts), 305,236 (`AMT_INST_MIN_REGULARITY`, `CNT_INSTALMENT_MATURE_CUM`); `AMT_PAYMENT_CURRENT` 767,988 |
| Negative money values | none | `AMT_RECIVABLE` 109,338; `AMT_TOTAL_RECEIVABLE` 109,330; `AMT_RECEIVABLE_PRINCIPAL` 2,428; `AMT_BALANCE` 2,345; `AMT_DRAWINGS_CURRENT` 3; `AMT_DRAWINGS_ATM_CURRENT` 1 |
| 365243 | none | none |

## C. Routing and security boundary

- **Routing** `[OWNER-DECIDED OD26-02]`. Each block uses `splits.route_rows` unchanged with `key = SK_ID_CURR` of its own
  table. Neither table is routed through `previous_application`; M-3 and M-4 loans stay in their blocks. Aggregation
  logic stays in `src/features/pos_card.py`.
- **Changes to `splits.py`.** Only two registry entries, `"pos"` → `data/sealed/holdout_pos.parquet` and `"card"` →
  `data/sealed/holdout_card.parquet`, plus the markers `holdout_pos` and `holdout_card`.
- **Ownership invariant (M8).** Every `SK_ID_PREV` maps to exactly one `SK_ID_CURR` and is never null. It is checked
  on each full staged table before routing (a violation stops the build before any write), and again inside each
  build on the rows it receives.
- **Grain invariant.** `(SK_ID_PREV, MONTHS_BALANCE)` is unique in each staged table; checked before routing.
- **M-5 = M-6 = 0.** Rechecked on the staged tables against `previous_application` (PHASE 2 plan gate).
- **Seal transaction.** As in STEP 2.4 and 2.5: compare-only routing → Development checks → place or confirm each
  Holdout block, never replacing an existing seal → Development files, evidence and report.

## D. Orphans and coverage

- Rows whose `SK_ID_CURR` is outside the membership are excluded from the aggregates and counted as rows and
  distinct keys per block. Their origin is not inferred.
- Members with at least one row must equal `PC_K8` and `CC_K8`; recorded as PASS/FAIL only.
- M-3 and M-4 loans are not orphans; they are not counted in evidence 13 (M-3 and M-4 are REUSED by reference).

## E. Candidate feature matrix `[OWNER-DECIDED]`

**CANDIDATE ≠ FINAL PREDICTOR.** All 96 features are candidates. STEP 2.6 performs no feature selection.

**POS — 25 candidates and the key.**

| Group | Features | Transform | Count |
|---|---|---|---|
| Structural | `POS_ROW_COUNT`, `POS_PRESENT`; `POS_LOAN_COUNT`; `POS_LOAN_ROW_COUNT_MIN`, `_MAX`, `_MEAN` | count, presence; two_stage | 6 |
| Status (OD26-04) | `POS_NAME_CONTRACT_STATUS_<code>_COUNT` for the 9 codes, `POS_NAME_CONTRACT_STATUS_UNLISTED_COUNT` | count_by_category | 10 |
| `CNT_INSTALMENT` (OD26-07) | `POS_CNT_INSTALMENT_LOAN_MEAN_MEAN`, `_LOAN_MIN_MIN`, `_LOAN_MAX_MAX` | two_stage | 3 |
| DPD (OD26-06) | `POS_SK_DPD_LOAN_{MEAN_MEAN,MIN_MIN,MAX_MAX}`, `POS_SK_DPD_DEF_LOAN_{MEAN_MEAN,MIN_MIN,MAX_MAX}` | two_stage | 6 |

**CARD — 71 candidates and the key.**

| Group | Features | Transform | Count |
|---|---|---|---|
| Structural | `CC_ROW_COUNT`, `CC_PRESENT`; `CC_ACCOUNT_COUNT`; `CC_ACCOUNT_ROW_COUNT_MIN`, `_MAX`, `_MEAN` | count, presence; two_stage | 6 |
| Status (OD26-04) | `CC_NAME_CONTRACT_STATUS_<code>_COUNT` for the 7 codes, `CC_NAME_CONTRACT_STATUS_UNLISTED_COUNT` | count_by_category | 8 |
| Money (OD26-08, OD26-09) | for each of `AMT_BALANCE`, `AMT_CREDIT_LIMIT_ACTUAL`, `AMT_DRAWINGS_ATM_CURRENT`, `AMT_DRAWINGS_CURRENT`, `AMT_DRAWINGS_OTHER_CURRENT`, `AMT_DRAWINGS_POS_CURRENT`, `AMT_INST_MIN_REGULARITY`, `AMT_PAYMENT_CURRENT`, `AMT_PAYMENT_TOTAL_CURRENT`, `AMT_RECEIVABLE_PRINCIPAL`, `AMT_RECIVABLE`, `AMT_TOTAL_RECEIVABLE`: `CC_<col>_ACCOUNT_{MEAN_MEAN,MIN_MIN,MAX_MAX}`, raw values | two_stage | 36 |
| Counts | the same three statistics for `CNT_DRAWINGS_ATM_CURRENT`, `CNT_DRAWINGS_CURRENT`, `CNT_DRAWINGS_OTHER_CURRENT`, `CNT_DRAWINGS_POS_CURRENT`, `CNT_INSTALMENT_MATURE_CUM` | two_stage | 15 |
| DPD (OD26-06) | `CC_SK_DPD_ACCOUNT_{…}`, `CC_SK_DPD_DEF_ACCOUNT_{…}` | two_stage | 6 |

**Columns read.** POS: `SK_ID_CURR`, `SK_ID_PREV`, `MONTHS_BALANCE` (grain key only), `CNT_INSTALMENT`,
`NAME_CONTRACT_STATUS`, `SK_DPD`, `SK_DPD_DEF`; `CNT_INSTALMENT_FUTURE` is never read. CARD: all 23 columns, with
`MONTHS_BALANCE` used as the grain key only.

**Required wording.**

- Status features are a **monthly-observation count by status**, never a number of loans or accounts in a status.
- DPD features are an **observed SK_DPD aggregate** (or observed `SK_DPD_DEF` aggregate), never a risk, delinquency
  or credit-risk score.
- Row counts per loan or account are the **number of monthly observations**, which may differ from the month span
  (CF-H-4.r5).
- Two-stage means are the **customer-level mean of loan-level (account-level) means**.

## F. Aggregation design (OD26-03)

1. Read only the listed columns; check types against the staging evidence.
2. Check the grain and ownership invariants (§C).
3. Sort by all read columns, starting with `[SK_ID_CURR, SK_ID_PREV, MONTHS_BALANCE]`, with a stable sort.
4. Chunk by customer ID. Correctness rests on the ownership invariant and on no chunk or partition boundary changing
   a loan-level statistic; chunking is an implementation choice.
5. Row count, presence and status counts are counted per customer directly (additive counts).
6. Every other feature goes source monthly rows → loan or account statistic → customer statistic. The mean gives every
   loan or account the same weight; min and max take the loan-level min or max, then the min or max across loans.
7. The two-stage helper is local to `pos_card.py`; `src/features/installments.py` and `src/features/aggregation.py` are
   not changed.

## G. Missing and no-source semantics (OD26-10)

- **No source rows:** counts and presence 0 (`NOT_APPLICABLE`); value statistics missing (`NO_SOURCE_ROWS`).
- **Rows exist, all values of a column missing in a loan or account:** that loan-level statistic is missing and does
  not contribute at customer level; the customer value is missing only when no loan-level value remains.
- **Partial nulls:** ignored in the statistic; the rows still count in the row counts.
- No `fillna`, imputation, clipping, replacement or dropping. Negative money values are kept raw with no meaning
  assigned (OD26-09). No new missing-semantics value.

## H. Feature contract (14 fields, unchanged)

| Field | POS / CARD |
|---|---|
| `kind` / `categories` | `predictor` / `null`; key `SK_ID_CURR`: `key` |
| `source_tables` | `["POS_CASH_balance.csv"]` / `["credit_card_balance.csv"]` |
| `source_columns` | the substantive column; empty for row count, presence, loan/account count and row counts per loan/account |
| `transform_ref` | `aggregate.count`, `aggregate.presence`, `aggregate.count_by_category`, `aggregate.two_stage` (existing vocabulary) |
| `grain_path` | `[SK_ID_PREV, MONTHS_BALANCE, SK_ID_CURR]` |
| `ablation_groups` | `["C","D"]` (DEC-027, OD26-14) |
| `missing_semantics` | `NOT_APPLICABLE` for row count, presence, status counts, loan/account count; `NO_SOURCE_ROWS` otherwise |
| `is_raw_input` / `derived_from` | `false` / the loan-level intermediate, e.g. `POS_CASH_balance.csv:SK_DPD mean per SK_ID_PREV` |

`feature_contract.py` is not changed; no `whatif_editable` field. `kind = predictor` is a schema role only.

## I. Leakage provenance (DEC-058)

- Feature level: no substantive source column of either table has a STEP 1.7 constituent, so every feature carries the
  no-status marker.
- Block level: `SK_ID_PREV` (role "grouping", no assessment) and `MONTHS_BALANCE` (role "month row identification",
  carrying CS-13.C1 for POS and CS-13.C2 for CARD, verbatim).
- Coverage 2/2 per block, 4/4 in total; audit records 0. No leakage verdict is drawn; eligibility is STEP 2.8.

## J. Holdout boundary

As STEP 2.4 §I and STEP 2.5 §K: evidence and report hold only PASS/FAIL results, hashes, paths, schemas, the
Development membership size, whole-table counts and orphan counts outside the membership. No Holdout statistic and no
Development row or loan count of a source table. `unlock_count` stays 0. Holdout values never inform design.

## K. Hard gates (per block where relevant)

| Gate | Check |
|---|---|
| G1–G2 | raw integrity before and after; raw SHA-256 unchanged |
| G3 | pinned evidence 02–12 (including the evidence 12 package) and the PHASE 1 baseline manifest intact |
| G4 | staged sources equal the staging evidence; staging, seal, application, bureau, previous and installments evidence PASS |
| G5 | membership, seal hashes, unlock log verified; `unlock_count` 0 |
| G6 | schemas equal the independently built column lists (POS 26, CARD 72 columns) |
| G7 | partition invariance: conservation, disjointness and membership, canonical equivalence; row and loan/account conservation on Development rows |
| G8 | independent oracle with its own loan-level table; min-of-min, max-of-max and mean-of-means range invariants |
| G9 | coverage against `PC_K8` and `CC_K8` (PASS/FAIL only) |
| G10 | ownership invariant (M8) and grain uniqueness on each full staged table; M-5 = M-6 = 0 |
| G11 | no-source rule (§G) |
| G12 | chunk-size and row-order invariance |
| G13 | label independence |
| G14 | routing exposes only Development data and allowed metadata; compare-only wrote nothing |
| G15 | feature contract valid; the STEP 2.3, 2.4 and 2.5 contracts still valid |
| G16 | provenance: structural records, coverage 4/4, audit records 0 |
| G17 | no-fit scan of `pos_card.py` and `aggregation.py`, including `drop_duplicates` |
| G18 | access scan clean |
| G19 | sealed blocks equal the recorded bytes and are never replaced; Development files equal the rebuild |
| G20 | determinism M/A/E (`PYTHONHASHSEED` 0 and 1) |
| G21 | report equals the rendering of the evidence |
| G22 | `pytest`, hygiene included |
| G23 | writes only in the allowed paths |
| G24 | columns read equal the listed columns; `CNT_INSTALMENT_FUTURE` never read; no `MONTHS_BALANCE` feature |
| G25 | governance counts DEC 59 · DEC-049+ 11 · `[CHƯA CHỐT]` 8 |

No real-data comparison of two-stage and row-weighted means is a gate (STEP 2.5 ODR-B5 applies).

## L. Regression baseline (OD26-12)

- Historical validators, in order: STEP 2.5 INST, STEP 2.5 PREV, STEP 2.4, 2.3, 2.2, 2.1, 1.8.
- `src/pipeline/regression.py`: add only `"STEP 2.5 INST": ("G25", (59, 11, 8), docs/evidence/12-previous-installments-aggregation/installments/evidence.json)`
  to `GOVERNANCE_GATES` and `"STEP 2.5 INST": "G23"` to `SCOPE_GATES`. No other change.
- Later-STEP listings of the STEP 2.5 INST, STEP 2.5 PREV, 2.4 and 2.3 write-scope gates include
  `blocks/card.parquet` and `blocks/pos.parquet`.
- Determinism that must pass outright: STEP 2.5 INST, STEP 2.5 PREV, STEP 2.4.
- Expected tallies: implementation regression 0; governance drift 6; later-STEP scope 6; previously accepted 5;
  exit 0, empty stderr.

## M. Stop conditions

- An ownership, grain or M-5/M-6 invariant fails; a coverage mismatch.
- A partition, chunk-size or row-order failure; an oracle or invariant failure.
- Holdout data, IDs or statistics leave the routing function; an existing seal would be replaced; the unlock log changes.
- Provenance coverage incomplete, or audit records not 0.
- A listed column is missing, an extra column is read, or a forbidden feature (§A) appears.
- An M, A or E mismatch; any implementation regression; a change to an earlier step's artifact or output.
- A file outside the allowed paths changes, or the working tree is changed by another session.
- A review finding of class A or B (Critical, High or Medium).
- A memory risk (OD-4 rule); no code is cut to avoid it.
- A new Owner-level question.

## N. Write scope

| Kind | Paths |
|---|---|
| New | `src/features/pos_card.py`, `scripts/aggregate_pos_card.py`, `tests/test_pos_card.py`, `docs/evidence/13-pos-card-aggregation/evidence.json`, `docs/13-pos-card-aggregation.md` |
| Modified | `src/pipeline/splits.py` (two registry entries and markers), `src/pipeline/regression.py` (the two `STEP 2.5 INST` rows), this contract and the plan, `plans/260925-roadmap-phase-0-10/nhat-ky-thuc-thi.md` (append only, at closure) |
| Data (gitignored) | `data/processed/blocks/pos.parquet`, `data/processed/blocks/card.parquet`, `data/sealed/holdout_pos.parquet`, `data/sealed/holdout_card.parquet` |
| Forbidden | `data/raw/`, existing `data/sealed/` files, `holdout_ids`, `splits.json`, `unlock_log`, evidence and reports 01–12, the PHASE 1 baseline manifest, `docs/quyet-dinh-da-chot.md`, `docs/00-pham-vi-du-an.md`, `plan.md`, `execution-plan-phase-2.md`, README, contracts and plans of STEP 2.1–2.5, `src/contracts/`, `src/features/{aggregation,bureau,previous,installments}.py`, `scripts/aggregate_{bureau,previous,installments}.py`, the four Owner files, tag `phase1-closed` |

## O. Owner decision record

| Point | Status |
|---|---|
| OD26-01 Structure | `[OWNER-DECIDED]` 2026-10-04: one module `pos_card.py`, one script `aggregate_pos_card.py`, two blocks POS and CARD |
| OD26-02 Routing | `[OWNER-DECIDED]` 2026-10-04: route on each table's own `SK_ID_CURR`; never through `previous_application`; M-3/M-4 rows kept; M8 before routing and in the build |
| OD26-03 Two-stage | `[OWNER-DECIDED]` 2026-10-04: monthly rows → loan/account → customer; equal loan/account weight in the mean |
| OD26-04 Status | `[OWNER-DECIDED]` 2026-10-04: monthly-observation count by status plus UNLISTED; no ordering or severity |
| OD26-05 `MONTHS_BALANCE` | `[OWNER-DECIDED]` 2026-10-04: no feature; grain key only; its assessments at block level |
| OD26-06 DPD | `[OWNER-DECIDED]` 2026-10-04: mean/min/max two-stage for `SK_DPD` and `SK_DPD_DEF` in both blocks; neutral wording |
| OD26-07 `CNT_INSTALMENT` | `[OWNER-DECIDED]` 2026-10-04: build `CNT_INSTALMENT`; `CNT_INSTALMENT_FUTURE` not built |
| OD26-08 CARD columns | `[OWNER-DECIDED]` 2026-10-04: all 17 numeric columns kept in the candidate layer |
| OD26-09 Negative values | `[OWNER-DECIDED]` 2026-10-04: kept raw; no clip, drop, replacement or meaning |
| OD26-10 Missing | `[OWNER-DECIDED]` 2026-10-04: §G |
| OD26-11 SUM | `[OWNER-DECIDED]` 2026-10-04: no SUM; flow sums deferred |
| OD26-12 Regression rows | `[OWNER-DECIDED]` 2026-10-04: the two `STEP 2.5 INST` rows only (§L) |
| OD26-13 Evidence | `[OWNER-DECIDED]` 2026-10-04: evidence 13 single file and report 13 |
| OD26-14 Ablation | `[OWNER-CONFIRMED]` 2026-10-04: `["C","D"]` (DEC-027) |
| Authorization to cook | Owner-approved 2026-10-04, before Pha 1 started; recorded at closure (review finding F-03) |
| Review findings | AI independent-context review: PASS WITH LOW FINDINGS. F-01 DEFERRED to a separate clean-up; F-02 RESOLVED before the code commit; F-03 RECORDED AT CLOSURE (`plans/reports/code-review-261004-2330-step-2-6-independent-review-report.md`) |
| Open | None |
