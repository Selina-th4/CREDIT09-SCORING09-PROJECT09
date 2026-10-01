# PHASE 2 Execution Plan — Feature engineering và kiểm định dữ liệu

**Status:** `[OWNER-APPROVED WITH CONDITIONS]` 2026-10-01 — planning approved; implementation of each STEP
requires its own approved execution contract and execution plan. No STEP has started.
**Baseline:** `HEAD = origin/main = 3149051` · tag `phase1-closed` → `5ef25a0` · `[CHƯA CHỐT]` 8
**Decisions recorded:** DEC-049 … DEC-054 (Owner decisions OD-P2-1 … OD-P2-9 of 2026-10-01)

---

## Document control

| Item | Value |
|---|---|
| Language | English — project convention from STEP 1.6 onward |
| Hierarchy | PHASE → STEP → PHA (DEC-002) |
| Role | Canonical execution plan of PHASE 2. Each STEP adds `execution-contract-step-2-N.md` and `execution-plan-step-2-N.md` |
| Inputs | PHASE 1 handoff `docs/07-phase-1-handoff.md` and its evidence; DEC-001 … DEC-054; `plan.md` |
| Labels | `[LOCKED]` · `[OWNER-DECIDED]` · `[PROPOSED]` · `[UNRESOLVED]` · `[REQUIRES OWNER DECISION]` |

---

## 1. Objective

Turn the seven source tables (58,441,149 rows) into one customer-level feature table with a feature
contract, a leakage audit and a sealed Holdout, and hand a clean, reproducible package to PHASE 3.

## 2. Constraints

**[LOCKED]**

- Raw data is immutable (DEC-008); processed data is reproducible from raw data and code.
- Seed 42 (DEC-045); 20 % Holdout, 80 % Development, 5-fold stratified CV on Development (DEC-041).
- The Holdout is separated first and opened exactly once, in PHASE 4 (DEC-028).
- Preprocessing is fitted inside each fold-train (DEC-029): the PHASE 2 feature table holds no parameter
  learned from data.
- The feature contract is the single source of truth (DEC-017).
- `TARGET` and `CODE_GENDER` are not predictors (DEC-039).
- No CatBoost, no ensemble, no final-model choice, no SHAP, no FastAPI, no Next.js in PHASE 2.
- The PHASE 1 Entry Contract (`docs/07` §9, A–E) binds every STEP.
- Historical PHASE 1 artifacts are immutable (PEC-B-14).

**[OWNER-DECIDED]**

| ID | Decision | DEC |
|---|---|---|
| OD-P2-1 | Nine STEPs, dependency 2.1 → 2.2 → 2.3 → {2.4, 2.5, 2.6} → 2.7 → 2.8 → 2.9; 2.4–2.6 run in parallel only after the schema and the leakage-audit template of 2.3 are approved | — |
| OD-P2-2 | build → evidence → validate → report; no manually typed measurement; every number is REUSED, NEW or DERIVED | DEC-053 |
| OD-P2-3 | N2 runs before the split; any duplicate group of two or more rows stops dependent STEPs until the Owner decides | DEC-049 |
| OD-P2-4 | Split by `SK_ID_CURR`, seed 42, 80/20, with the verbatim same-person limitation | DEC-050 |
| OD-P2-5 | Physically separate Holdout, SHA-256, gated loader, explicit unlock, committed unlock log; no unlock in PHASE 2 or 3; decision statistics on Development only | DEC-051 |
| OD-P2-6 | Fourteen-field lineage schema, no `whatif_editable` | DEC-052 |
| OD-P2-7 | The leakage-audit template is designed in 2.3 and reused in 2.4, 2.5, 2.6 and 2.8 | — |
| OD-P2-8 | The decision registry is reopened for PHASE 2; DEC only for substantive Owner-level decisions | — |
| OD-P2-9 | The leakage warning threshold is decided in STEP 2.8; any baseline is Development-only, fixed, untuned, not used for model selection | DEC-054 |

**Same-person limitation, verbatim (DEC-050):**
*"Different `SK_ID_CURR` values cannot be assumed to represent different real-world persons beyond what the
available dataset evidence can establish; same-person leakage across `SK_ID_CURR` is not claimed to be
solved."*

## 3. Common rules for every STEP

**[PROPOSED]**

1. A shared helper `src/pipeline/evidence.py` provides pinning, serialization, provenance labels and
   report re-rendering. `scripts/khao_sat_chung.py` is never modified.
2. Each STEP has one entry-point script, `docs/NN-<name>.md` and `docs/evidence/NN-<name>/evidence.json`
   (NN = 08 … 16). Entry points are chosen per STEP; identical `build` / `validate` interfaces are not
   required (DEC-053).
3. Feature construction is deterministic, per customer and label-free. Cross-customer statistics
   (ranks, scaling, imputation values, data-derived clip values) belong to the fold-internal pipeline of
   PHASE 3.
4. Large tables are read as Parquet, column-selected, and processed in chunks where memory requires it.
5. `data/` and `artifacts/` are not committed (DEC-014): every output is pinned by SHA-256 in committed
   evidence and is reproduced by rebuilding.
6. Common gates: raw integrity 8/8 before and after; PHASE 1 pins intact; `pytest` including the hygiene
   test passes; two builds are byte-identical; DEC and `[CHƯA CHỐT]` counts reported before and after.
7. Common stop conditions: raw-hash mismatch; broken pin; Holdout read outside the gated loader; a join
   that changes the customer count; an `[UNRESOLVED]` item resolved without an Owner decision; a
   governance conflict. Action: stop, surface evidence, wait for the Owner (PEC-B-06).

## 4. Output paths

| Output | Path | Status |
|---|---|---|
| Parquet staging of the raw tables | `data/interim/<table>.parquet` | [PROPOSED] |
| Split definition | `artifacts/splits.json` — parameters, input hashes, Development IDs with folds, SHA-256 of the Holdout ID list | [LOCKED] name, [PROPOSED] content |
| Holdout ID list | `data/sealed/holdout_ids.parquet` | [PROPOSED] |
| Development feature table | `data/processed/feature_table.parquet` — **Development rows only** | [OWNER-DECIDED] |
| Holdout feature table | `data/sealed/holdout_feature_table.parquet` — outside `data/processed/`, reachable only through the gated loader | [OWNER-DECIDED] |
| Feature contract | `artifacts/feature_contract.json` | [LOCKED] |
| Unlock log | `docs/evidence/09-holdout-seal/unlock_log.json`, initial state `{"unlock_count": 0, "events": []}` | [OWNER-DECIDED] |
| Fairness column | `CODE_GENDER` kept outside the feature table for the PHASE 11 audit; path set in the 2.3 contract | [PROPOSED] |

A separate `data/sealed/` directory keeps the Holdout out of any glob or loader over `data/processed/`.

---

## 5. STEP map

### STEP 2.1 — Input validation and data preparation

| Item | Content |
|---|---|
| Objective | Verify raw integrity, stage the seven tables as Parquet with a value-equivalence oracle, run N2 |
| Inputs | `data/raw/*`, `data/raw/CHECKSUMS.txt`, PHASE 1 evidence 01–04 and 07 (pins) |
| Outputs | `data/interim/*.parquet`; `docs/08-input-staging.md`; `docs/evidence/08-input-staging/evidence.json` |
| Files | `src/pipeline/evidence.py`, `src/pipeline/staging.py`, `scripts/prepare_inputs.py`, `tests/test_staging.py` |
| Gates | Integrity before/after; Parquet vs CSV oracle; key re-measurement vs PHASE 1; N2 executed and recorded; two builds byte-identical |
| Carry-forward | CF-N2, CF-H-11.IDENTICAL_ROWS, CF-DCL-3, CF-DCL-4, PEC-D-01, PEC-D-02, PEC-D-05 |
| Owner decisions | [OWNER-DECIDED] N2 definition and material-finding rule (DEC-049); exactly the seven data tables are staged, the data dictionary is not; `zstd` at a fixed level. [REQUIRES OWNER DECISION] any N2 finding |
| Non-goals | No cleaning, imputation, encoding, scaling, clipping, aggregation, split, leakage selection or training |
| Stop | N2 group of size ≥ 2; oracle mismatch; integrity mismatch; unexpected NA token (see contract) |

Detail: [`execution-contract-step-2-1.md`](execution-contract-step-2-1.md),
[`execution-plan-step-2-1.md`](execution-plan-step-2-1.md).

### STEP 2.2 — Development/Holdout split and sealing

| Item | Content |
|---|---|
| Objective | Split 80/20 by `SK_ID_CURR` and seal the Holdout |
| Inputs | `data/interim/application_train.parquet` (`SK_ID_CURR`, `TARGET` only); `src/config.py` constants |
| Outputs | `artifacts/splits.json`; `data/sealed/holdout_ids.parquet`; `docs/evidence/09-holdout-seal/unlock_log.json`; `docs/09-holdout-seal.md` and evidence 09 |
| Files | `src/pipeline/splits.py` (split, `load_development()`, gated Holdout loader with explicit unlock and logging), `scripts/split_holdout.py`, `tests/test_holdout_seal.py` |
| Gates | 80/20 proportion; stratified folds; Development ∩ Holdout = ∅ and union = all IDs; Holdout hash recorded; static scan finds no Holdout access outside the loader; unlock count 0 |
| Dependencies | 2.1 PASS and every N2 finding reviewed by the Owner |
| Carry-forward | CF-SAME-PERSON, CF-H-7.r2, CF-H-11.SAME_PERSON, PEC-B-07, PEC-B-10, PEC-C-08, PEC-D-06 |
| Owner decisions | [OWNER-DECIDED] DEC-050, DEC-051 |
| Non-goals | No features, no statistics beyond the split, no unlock |
| Stop | Proportion or stratification failure; overlap; unauthorized access path |

### STEP 2.3 — `application_train` cleaning

| Item | Content |
|---|---|
| Objective | Application-level features; the lineage schema and the leakage-audit template |
| Outputs | APP feature block (Development and sealed Holdout written separately); `src/contracts/feature_contract.py`; `src/contracts/leakage_audit.py`; evidence 10 and `docs/10` |
| Files | `src/features/application.py`, `src/contracts/*`, `scripts/clean_application.py`, tests |
| Gates | 307,511 customers across both partitions; no `TARGET` or `CODE_GENDER` among predictors; every source column without a STEP 1.7 status labelled `NO LEAKAGE STATUS FROM STEP 1.7`; audit records for CS-02 keep the four STEP 1.7 statuses |
| Carry-forward | CF-365243, CF-H-1.r3–r7, CF-H-8.D7, CF-H-8.D8, CF-D6, CF-H-10.U5, CF-H-6.r4, CF-SNE (CS-02), PEC-C-09 |
| Owner decisions | [REQUIRES OWNER DECISION] handling of 365243 (decided here, applied unchanged in 2.5); approval of the schema and of the audit template. [UNRESOLVED] D6, D7, D8, U5 stay unresolved without new evidence (PEC-B-03) |
| Non-goals | No imputation, scaling, encoding or data-derived clipping; no meaning assigned to NaN, 0 or 365243 without a decision |
| Stop | A transform that needs a learned parameter; a SIGNAL_NOT_EXCLUDED column without an audit record; a needed decision missing |

**Leakage-audit template [PROPOSED, approved in 2.3]:** `feature`, `source_columns`,
`step17_assessments` (assessment ID, dimension, verbatim status), `phase2_evidence`, `finding` (templated
wording, never SAFE / UNSAFE / DROP / KEEP), `status_source` (`STEP 1.7` or
`NO LEAKAGE STATUS FROM STEP 1.7`), `owner_decision_ref`.

### STEP 2.4 — `bureau` + `bureau_balance`

| Item | Content |
|---|---|
| Objective | Bureau feature block at customer level |
| Scope | Two-level aggregation month → loan (`SK_ID_BUREAU`) → customer (PEC-B-11); has-history flags; chunked processing; audit records for CS-04, CS-05, CS-06.C4, CS-07 |
| Outputs | BUR block; evidence 11 and `docs/11` |
| Files | `src/features/bureau.py`, `scripts/aggregate_bureau.py`, tests |
| Gates | Coverage reconciles with M-1 = 263,491 and M-2 = 92,231; customer count invariant; no row fan-out; `ablation_groups` per DEC-027; audit records complete |
| Carry-forward | CF-H-2.r3–r8, CF-H-8.D2, CF-H-8.D3, CF-H-8.D5, CF-D1, CF-H-10.U4, CF-H-11.AS_OF_UNANCHORED, CF-H-11.CONTRADICTED_DAYS, CF-H-11.CONTRADICTED_MONTHS, CF-SNE, PEC-C-03, PEC-C-04, PEC-C-05, PEC-C-06, PEC-C-10, PEC-C-11 |
| Owner decisions | [UNRESOLVED] D1–D5, U4. [REQUIRES OWNER DECISION] only when a feature depends on them |
| Non-goals | No DAYS_ sign convention inferred from MONTHS_BALANCE; no meaning transferred between same-named columns |
| Stop | Coverage mismatch without explanation; fan-out |

### STEP 2.5 — `previous_application` + `installments_payments`

| Item | Content |
|---|---|
| Objective | Previous-application and installment feature blocks |
| Scope | Aggregation by `SK_ID_PREV`, then by customer; has-history flags; chunked processing; 365243 as decided in 2.3 |
| Outputs | PREV and INST blocks; evidence 12 and `docs/12` |
| Files | `src/features/previous.py`, `scripts/aggregate_previous.py`, tests |
| Gates | As 2.4; coverage reconciles with STEP 1.4 |
| Carry-forward | CF-H-3.r1–r8, CF-H-8.D4, CF-365243, CF-H-11.EVENT_UNRESOLVED, CF-H-11.SCHEDULED_NO_AS_OF, CF-H-11.REALIZED_ONE_SIDE, CF-H-11.ZERO_NOT_DEFINED |
| Owner decisions | [UNRESOLVED] D4; meaning of repeated key triples (CF-H-3.r1) |
| Stop | As 2.4 |

### STEP 2.6 — `POS_CASH_balance` + `credit_card_balance`

| Item | Content |
|---|---|
| Objective | POS and card feature blocks |
| Scope | Aggregation by `SK_ID_PREV`, then by customer; has-history flags; handling of card NaN / negative money values and of M-3 / M-4 |
| Outputs | POS and CARD blocks; evidence 13 and `docs/13` |
| Files | `src/features/pos_card.py`, `scripts/aggregate_pos_card.py`, tests |
| Gates | As 2.4; M-5 = M-6 = 0 re-checked |
| Carry-forward | CF-H-4.r1, CF-H-4.r2, CF-H-4.r3–r8, CF-M-3, CF-M-4, CF-H-11.PER_TABLE_NO_POINT |
| Owner decisions | [REQUIRES OWNER DECISION] NaN and negative-value strategy (PEC-E-07); M-3 = 37,422 and M-4 = 11,372 (PEC-E-08); evidence prepared on Development |
| Non-goals | No structural finding read as corruption (PEC-C-12) |
| Stop | A needed decision missing |

### STEP 2.7 — Feature-table assembly and feature-contract completion

| Item | Content |
|---|---|
| Objective | One customer-level feature table per partition and a complete feature contract |
| Outputs | `data/processed/feature_table.parquet` (Development); `data/sealed/holdout_feature_table.parquet`; `artifacts/feature_contract.json` (draft); evidence 14 and `docs/14` |
| Files | `src/features/assemble.py`, `scripts/assemble_features.py`, tests |
| Gates | Feature count: contract = table columns = sum of blocks, every difference explained per column; Development + Holdout = 307,511; no `TARGET` or `CODE_GENDER` among predictors; ablation configurations A–D selectable; lineage 14 fields complete; dtypes and categories match the contract |
| Carry-forward | PEC-D-03, PEC-D-04, CF-DCL-2, CF-H-5.r4 |
| Owner decisions | [REQUIRES OWNER DECISION] whether business-critical columns need a definition (CF-DCL-2); clip policy (domain rule or fold-fitted). [PROPOSED] the contract records a clip policy, never a data-derived value |
| Non-goals | No importance ranking (PEC-C-13); no fitted preprocessing |
| Stop | Count mismatch; incomplete lineage |

### STEP 2.8 — Data-quality validation and leakage audit

| Item | Content |
|---|---|
| Objective | Data-quality report on Development; complete audit records; leakage warning threshold; frozen contract |
| Outputs | Validation report; frozen `artifacts/feature_contract.json` (SHA-256 pinned); evidence 15 and `docs/15` |
| Files | `src/pipeline/leakage_baseline.py` (only if a baseline is needed), `scripts/audit_features.py`, tests |
| Gates | Audit records for every feature with a SIGNAL_NOT_EXCLUDED source column; statuses never collapsed; any baseline uses Development CV only, fixed configuration, no tuning, unlock count 0; contract frozen by hash |
| Carry-forward | CF-THRESHOLD, CF-NA, CF-QUESTIONS, CF-SNE, CF-H-11.OUTCOME_TIMING, CF-H-11.OUTCOME_EVENTS, CF-H-11.NO_TIMING, CF-H-11.KEY_ROLE, CF-H-10.U1, CF-H-10.U2, CF-H-10.U9 |
| Owner decisions | [OWNER-DECIDED] the threshold is decided here (DEC-054). [REQUIRES OWNER DECISION] the threshold value ([CHƯA CHỐT] 1) and the baseline design |
| Non-goals | No model selection, tuning, Holdout or SHAP |
| Stop | Missing audit record; baseline touching the Holdout; threshold without evidence |

### STEP 2.9 — PHASE 2 closure and PHASE 3 handoff

| Item | Content |
|---|---|
| Objective | Close PHASE 2 on objective gates and hand over to PHASE 3 |
| Outputs | `docs/16-phase-2-handoff.md` and evidence 16; journal closure entry; tag `phase2-closed` created by the Owner |
| Files | `scripts/phase2_handoff.py` |
| Gates | Closure gates C1–C11 (§7) |
| Carry-forward | All 64 PHASE 1 items (closure matrix); PEC-B-05 |
| Non-goals | No change to any closed PHASE 1 or STEP 2.x artifact |

---

## 6. Sequencing

```
2.1 → 2.2 → 2.3 ──(schema + audit template approved)──┬→ 2.4 ┐
                                                      ├→ 2.5 ┼→ 2.7 → 2.8 → 2.9
                                                      └→ 2.6 ┘
```

Every STEP has its own contract, plan, cook, validation, checkpoint commit and Owner review.

## 7. PHASE 2 closure gates

| # | Gate |
|---|---|
| C1 | Feature-count reconciliation: contract = table = sum of blocks; every difference explained per column |
| C2 | Row and customer invariants: Development + Holdout = 307,511; no fan-out in any join |
| C3 | Lineage completeness: the fourteen DEC-052 fields for every feature; no `whatif_editable` |
| C4 | Leakage-audit completeness: a record for every feature with a SIGNAL_NOT_EXCLUDED source column; four statuses kept |
| C5 | Development/Holdout physical separation; hashes match |
| C6 | Sealing evidence: static scan clean; unlock count 0 |
| C7 | Artifact-first reporting: every number traceable; reports re-render byte-identically |
| C8 | Reproducible rebuild: two builds byte-identical |
| C9 | Test suite passes, including the hygiene and sealing tests |
| C10 | Unresolved-item accounting: every carry-forward and `[UNRESOLVED]` item has a status; [CHƯA CHỐT] 1 decided |
| C11 | PHASE 3 handoff contract (§8) |

## 8. PHASE 2 → PHASE 3 handoff [PROPOSED]

Same structure as the PHASE 1 Entry Contract:

- **A. May use:** the Development loader, the frozen contract, the folds, the ablation tags.
- **B. Must preserve:** sealing (DEC-051), DEC-029, the same-person limitation (DEC-050), the four leakage
  statuses, the leakage threshold as an investigation gate only (DEC-054).
- **C. Must not infer:** an audit record is not a licence to use a feature.
- **D. Must revalidate:** SHA-256 of the feature table, the contract and `splits.json`.
- **E. Requires Owner decision:** items still open at closure.

## 9. Documentation reconciliation

`plan.md` PHASE 3 previously said the leakage threshold would be decided at the start of PHASE 3. DEC-030
and `docs/00-pham-vi-du-an.md` §13 place it in PHASE 2. Under DEC-054 the roadmap was reconciled on
2026-10-01 with an explicit split: the current governing decision (DEC-030 / DEC-054, PHASE 2 STEP 2.8)
comes first; the old sentence follows, labelled as the historical DCL-1 statement retained only for PHASE 1
provenance, because the STEP 1.8 evidence cites it verbatim as the anchor of the discrepancy. The change is recorded in
`nhat-ky-thuc-thi.md`. No historical record was rewritten.

## 10. Risks

| Risk | Mitigation |
|---|---|
| Lineage schema settled late, forcing rework of 2.4–2.6 | Schema approved in 2.3 before the parallel STEPs |
| Decision statistics touching the Holdout | Split in 2.2; Development-only loader; static scan; unlock log |
| Join fan-out | Customer-count invariant after every join |
| Memory on `bureau_balance` and `installments_payments` | Parquet, column selection, chunking; chunk-size invariance test |
| Owner decisions in 2.3 and 2.6 delaying the parallel group | Evidence packets prepared early in each STEP contract |
| The 2.8 baseline drifting into model selection | Fixed configuration, no tuning, explicit scope (DEC-054) |

## 11. Open items

| Item | Status | Decided at |
|---|---|---|
| Handling of 365243 | [UNRESOLVED] | 2.3 |
| Card NaN / negative money values | [UNRESOLVED] | 2.6 |
| M-3 / M-4 | [UNRESOLVED] | 2.6 |
| Business-critical columns | [UNRESOLVED] | 2.7 |
| Clip policy | [UNRESOLVED] | 2.7 |
| Leakage threshold value | [UNRESOLVED] ([CHƯA CHỐT] 1) | 2.8 |
| Temporal D1–D8, U1–U9 | [UNRESOLVED] | when a STEP depends on them |
| What-if editable fields | [UNRESOLVED] ([CHƯA CHỐT] 8) | PHASE 7 |
| Project deadline around 27/12/2026 | [UNRESOLVED] — unconfirmed planning reference, not a hard deadline | Owner |
