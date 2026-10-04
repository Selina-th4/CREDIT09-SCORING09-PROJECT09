# STEP 2.5 Execution Plan — `previous_application` and `installments_payments` aggregation

**Status:** `[CLOSED — Owner-approved 2026-10-04; Pha A c82ccf4, Pha B df5867b; closure recorded in the journal]`.
**Contract:** [`execution-contract-step-2-5.md`](execution-contract-step-2-5.md). This plan implements the
contract and adds no rule of its own. Section letters refer to the contract.

## 1. Preconditions

| Check | Expected |
|---|---|
| `HEAD` | `0832caf` (STEP 2.4 closure), equal to `origin/main` |
| Working tree | clean, apart from the two PHASE 4 documents and the two STEP 2.4 review reports |
| Owner decisions | M1–M12; candidate build per contract §E (every feature a CANDIDATE, never a final predictor); excluded-column provenance (§J); R1–R4, OD-3 to OD-12 and FR-1 to FR-10 (contract §R); no open point |
| Pha B | `HEAD` `c82ccf4` (Pha A committed); Owner decisions IR-1 to IR-12 and ODR-B1 to ODR-B5 (contract §R) |
| Governance | DEC 59 · DEC-049+ 11 · `[CHƯA CHỐT]` 8 |
| Other sessions | paused during the official runs |

## 2. Pha order and dependencies

```
Pha 0 decisions ─► Pha 1 shared modules (done, e3e6b08) ─► Pha A PREV ─► Pha B INST ─► Pha C review and closure
```

Each Pha ends at an Owner review and its own commit; the next Pha starts only after that approval (R4). Nothing
is auto-chained.

| Pha | Content | Exit criteria | Checkpoint commit |
|---|---|---|---|
| 0 | Owner decisions M1–M12, R1–R4, OD-3 to OD-12, FR-1 to FR-10 | recorded in the contract | — |
| 1 | Shared modules `aggregation.py`, `regression.py` | Owner-accepted: historical compatibility PASS, STEP 2.4 validate 21/22 with G21 `LATER_STEP_SCOPE` | `e3e6b08` `refactor: share aggregation and regression helpers` |
| A | PREV: `src/features/previous.py`, `scripts/aggregate_previous.py`, `tests/test_previous.py`, registry entry; tests → build → validation → independent oracle → partition invariance → customer conservation → provenance (20 PREV assessments) → contract → determinism → regression → `previous/evidence.json` of evidence package 12 and `docs/12-previous-aggregation.md` | every PREV gate PASS; regression tallies of contract §M | after Owner review, e.g. `feat: aggregate previous applications` |
| B | INST: `src/features/installments.py`, `scripts/aggregate_installments.py`, `tests/test_installments.py`, registry entry, the `STEP 2.5 PREV` rows of `regression.py` (ODR-B2); 20 CANDIDATE features of the Pha B matrix (contract §E, ODR-B3); two-stage transaction → loan-level intermediate → customer (mean of loan means, min/max across loans, max only for `NUM_INSTALMENT_*`; an all-missing loan does not contribute, ODR-B1) → M8 → tests (synthetic discriminating two-stage test) → build → validation → oracle with the min/max/mean-range invariants → invariance → provenance (4 INST assessments) → contract → determinism → regression (with the PREV validator) → `installments/evidence.json`, the package `evidence.json` and `docs/12-installments-aggregation.md` | every INST gate PASS; regression tallies of contract §M (Pha B) | after Owner review, e.g. `feat: aggregate installment payments` |
| C | Independent review, journal entry, Owner review | no Critical, High or Medium finding | closure commit after Owner approval |

## 3. Pha 1 acceptance procedure

1. Snapshot the following before any change:
   - SHA-256 of evidence 11, report 11 and the baseline manifest;
   - size, mtime and inode of the seals;
   - the regression output.
2. Move the helpers. Keep names and behaviour; the STEP 2.4 scans must still see the same results (contract P4).
3. Run `pytest`, then the STEP 2.4 `build`, `validate`, `determinism` and `regression`.
4. Compare every item with the snapshot. Any difference stops the work, and the refactor is reverted (contract §P).

**Result, Owner-accepted 2026-10-03.**

- Evidence 11, report 11 and the manifest were byte-identical; the seals, Development files, raw data and artifacts
  were unchanged.
- STEP 2.4 validate: 21/22 PASS, with G21 classified `LATER_STEP_SCOPE` (uncommitted STEP 2.5 files; it failed
  before the change too).
- Determinism 6/6; regression items, classes and reason codes identical; `pytest` 254/254.
- The Owner then ordered the next work: Pha A for PREV and Pha B for INST, one after the other, each ending at an
  Owner checkpoint and its own commit.

## 4. Validation sequence (Pha A and Pha B, each on the tree to be committed)

1. Targeted tests: `test_previous.py`, `test_installments.py`, `test_regression.py`.
2. Full `pytest`, hygiene included.
3. Clean-scope check: `git status` equals the expected set. Record a SHA-256 snapshot of every listed path.
4. `build` with the Pha's script: `scripts/aggregate_previous.py` (A) or `scripts/aggregate_installments.py` (B).
5. `validate`: G1–G25.
6. `determinism`: `PYTHONHASHSEED` 0 and 1; M, A and E.
7. `regression`: STEP 2.4, 2.3, 2.2, 2.1 and 1.8, and in Pha B also the PREV validator (ODR-B2); manifest; reason codes.
8. Seals: SHA-256, mtime and inode of every sealed file, including the STEP 2.4 seals; `unlock_count` 0.
9. Raw 8/8.
10. Provenance: 24/24 coverage, audit records 0, structural and excluded-column provenance.
11. Independent Development oracle (G8) and the synthetic UNLISTED, MISSING and two-stage tests; for INST the
    min-of-min, max-of-max and mean-of-means range invariants. A real-data discrimination comparison is at most
    descriptive and never a gate (ODR-B5).
12. Repeat the snapshot of step 3 and compare. Any change by another session stops the work.

## 5. Expected results

| Item | Expected |
|---|---|
| Blocks | PREV and INST: key plus the CANDIDATE features built per contract §E (PREV 183 columns, INST 21 columns); Development rows equal the Development membership size |
| Holdout | two sealed files; no Holdout statistic in the evidence or report |
| Orphans | PREV and INST rows and distinct keys outside the membership; no null keys |
| Coverage | `P_K8` and `I_K8`: PASS |
| Invariants | `SK_ID_PREV` unique in PREV; M8 in INST: PASS |
| Provenance | 24 of 24 assessments; audit records 0 |
| Regression | Pha A: implementation 0; governance drift 6; later-STEP scope 4; previously accepted 5; STEP 2.4 determinism PASS. Pha B: later-STEP scope 5 (PREV G23 added); STEP 2.4 and PREV determinism PASS; other tallies unchanged |
| Governance | 59 · 11 · 8 |

## 6. Artifacts

| Artifact | Pha |
|---|---|
| `src/features/aggregation.py`, `src/pipeline/regression.py` | 1 (committed) |
| `src/pipeline/regression.py`: STEP 2.4 rows (A, committed `c82ccf4`); `STEP 2.5 PREV` rows only (B, ODR-B2) | A, B |
| `src/features/previous.py`, `scripts/aggregate_previous.py`, `tests/test_previous.py` | A |
| `src/features/installments.py`, `scripts/aggregate_installments.py`, `tests/test_installments.py` | B |
| Evidence package 12 `docs/evidence/12-previous-installments-aggregation/`: `previous/evidence.json` (A), `installments/evidence.json` and the package `evidence.json` (B); reports `docs/12-previous-aggregation.md` (A), `docs/12-installments-aggregation.md` (B) | A, B |
| `src/pipeline/splits.py` (one registry entry and marker per block) | A, B |
| `plans/260925-roadmap-phase-0-10/nhat-ky-thuc-thi.md` | append only, C |
| `data/processed/blocks/previous.parquet`, `data/sealed/holdout_previous.parquet` | A, data, gitignored |
| `data/processed/blocks/installments.parquet`, `data/sealed/holdout_installments.parquet` | B, data, gitignored |

## 7. Risks

| Risk | Mitigation |
|---|---|
| The refactor changes STEP 2.4 behaviour | Pha 1 acceptance with byte-identical evidence; revert on any difference |
| A STEP 2.4 gate recomputes differently (G14–G17) | No change to the derived vocabulary, leakage audit, routing functions or scan configuration (contract P4) |
| Two-stage aggregation mixes customers or loans | M8 invariant before routing and inside the build; partition, chunk-size and row-order gates; chunking by customer is an implementation choice, not the guarantee (contract §G.5) |
| Sums depend on row order with repeated triples | Full-row stable sort; row-order invariance gate |
| 365243 or −1 enters a statistic | Excluded columns are never read; G24 |
| Coverage of provenance fails for excluded columns | Excluded-column provenance (J), Owner-decided (AC) |
| Feature volume | Column-by-column Owner approval (E) |
| Memory on 13.6 million rows | Read only the columns with a built candidate; customer chunks; chunk-size invariance; stop on memory risk (OD-4) |
| Holdout figure derivable | §K boundary; exposure scan |

## 8. Stop conditions

As in contract §N. In addition:

- a new Owner-level question found during cook stops the work; it is reported as `[OWNER DECISION REQUIRED]`;
- a large candidate count or a memory risk stops the cook (OD-4); no code is cut to avoid it;
- a candidate outside the build status of contract §E, or an `AMT_INSTALMENT`/`AMT_PAYMENT` sum, is never built.

## 9. Open points

| Point | Status |
|---|---|
| R1–R4, OD-3 to OD-12 | Owner-decided 2026-10-03 (contract §R) |
| FR-1 `WEEKDAY_APPR_PROCESS_START` | NOT BUILT, outside the current candidate-build approval |
| FR-2 Evidence package | one package 12 with `previous/` and `installments/`; two reports |
| FR-3 `NUM_INSTALMENT_NUMBER`, `NUM_INSTALMENT_VERSION` | MAX only, transaction → loan → customer; candidate structural/sequence aggregates |
| FR-4 INST mean | customer-level mean of loan-level transaction means |
| FR-5 INST min/max | loan-level, then across loans |
| FR-6 Installment sums | NOT BUILT |
| IR-1 to IR-12 | Owner-decided 2026-10-04 (contract §R): route, source rows, two-stage architecture, sums, mean, min/max, `NUM_INSTALMENT_*`, missing, orphans, temporal, candidates |
| ODR-B1 to ODR-B4 | Owner-decided 2026-10-04: all-missing loan does not contribute; `STEP 2.5 PREV` regression rows; loan row-count candidates built; triple wording corrected |
| ODR-B5 | Owner-decided 2026-10-04: real-data discrimination is not a gate |
| Cook of Pha A | Authorized 2026-10-03; committed in `c82ccf4` after Owner review; not pushed |
| Cook of Pha B | Decisions recorded 2026-10-04; cook authorized 2026-10-04; review findings L1 FIXED, L2 ACCEPTED, L3 DEFERRED, L4 DEFERRED (contract §R); committed after every gate passed; not pushed |
| Pha C | Closed 2026-10-04 after Owner approval; review report and journal entry recorded (contract §O, journal) |
| Open | None |
