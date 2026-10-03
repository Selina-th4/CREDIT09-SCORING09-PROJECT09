# STEP 2.4 Execution Plan — `bureau` and `bureau_balance` aggregation

**Status:** `[IMPLEMENTED]` 2026-10-03. Cook authorized by the Owner; results in `docs/11-bureau-aggregation.md` and the execution journal.
**Contract:** [`execution-contract-step-2-4.md`](execution-contract-step-2-4.md). This plan implements the
contract and adds no rule of its own. Section letters refer to the contract.

---

## 0. Decisions encoded

| Owner decision | Where |
|---|---|
| B1 — routing boundary separate from aggregation | §C (`route_rows` in `splits.py`; aggregation in `src/features/bureau.py`) |
| B2 — no source rows: count 0, flag 0, aggregate NaN, `NO_SOURCE_ROWS` | §E, §F |
| B3 / DEC-058 — inherited provenance, from substantive source columns | §H |
| O-2 (revised) — regression vs governance baseline drift vs later-STEP scope baseline | §R |
| O-5 (revised) — substantive `source_columns` vs structural `grain_path`; block-level structural provenance | §G, §H |
| B4 — families F1–F5 only | §E |
| B5 — STEP 1.3 vocabulary plus UNLISTED | §B, §E |
| B6 — monetary aggregates over currency 1 only; currency counts | §E |
| B7 — month 0 kept | §E |
| B8 — raw STATUS counts only | §E |
| B9 — DAYS min/max/mean with raw sign | §E |
| B10 — no reverse-engineerable count | §I |
| B11 — orphans excluded and counted | §C, §D |
| B12 — additive contract vocabulary | §G |

## 1. Files

| File | Change | Content |
|---|---|---|
| `src/features/bureau.py` | new | `vocabularies(evidence02)` (names only); `attach_customer(bb_rows, bureau_keys)` (key-only join); `build_bureau(rows, ids, chunk_size)`; `build_bureau_balance(rows, ids, chunk_size)`; `bureau_columns(vocab)` and `bureau_balance_columns(vocab)` (the contract column lists of §E); `contract_entries(block, vocab, assessments)`. Pure functions; aggregation by customer key only |
| `src/pipeline/splits.py` | add | `route_rows(...)` (§C) with its partition helpers; `SEALED_BLOCKS` entries `bureau` and `bureau_balance`; `SEALED_MARKERS` gains `holdout_bureau`. `route_block` and every other existing function unchanged |
| `src/contracts/feature_contract.py` | add | `DERIVED_TRANSFORMS`, `DERIVED_MISSING_SEMANTICS`, missing-semantics class rule; `validate` accepts a block without a label and the derived vocabulary. Base constants unchanged |
| `src/contracts/leakage_audit.py` | add | `table_assessments(evidence06, tables)` (keyed by `table.csv:COLUMN`); `inherited_leakage(assessments, source_columns)` (DEC-058, substantive columns only); `structural_provenance(assessments, grain_keys)` (block level); `inheritance_coverage(...)` (feature and block levels); `derived_records(entries, ...)`. Existing functions unchanged |
| `scripts/aggregate_bureau.py` | new | `build`, `validate`, `determinism`, `--out-root`; gates G1–G23; reference oracle; invariance checks; render; scans; governance counts; write scope |
| `tests/test_bureau.py` | new | Contract §O |
| `tests/test_feature_contract.py`, `tests/test_leakage_audit.py` | additions | Derived vocabulary and inheritance |
| `docs/11-bureau-aggregation.md`, `docs/evidence/11-bureau-aggregation/evidence.json` | new, generated | |
| `plans/260925-roadmap-phase-0-10/nhat-ky-thuc-thi.md` | append | Planning record and STEP 2.4 result |

## 2. Phase sequence

| Pha | Content | Ends with |
|---|---|---|
| 1 | Contract and audit additions, `route_rows`, `bureau.py`, all tests on synthetic data | `pytest` green, including every earlier suite |
| 2 | Canonical build on the real sources | Development and sealed BUR and BB blocks, evidence 11, report |
| 3 | `validate`, `determinism`, `pytest`, then regressions: STEP 2.3, 2.2, 2.1, 1.8, compared against the §R baseline. Seal and STEP 2.3 output immutability (SHA-256, size, mtime) | Gate table |
| 4 | Independent code review; corrective changes if needed; repeat Pha 3 | Clean review |
| 5 | Journal, then stop for Owner review | Owner decision on the commit; no push without approval |

## 3. Pins and source references (current values)

| File | SHA-256 |
|---|---|
| `docs/evidence/02-khao-sat-bureau/evidence.json` | `b8d8ecb17b44b364880c3270ec5297f65d47e0d72ebc0c2a9d70321e8dfa7db8` |
| `docs/evidence/05-temporal-semantics/evidence.json` | `6f5e4b271ef441ea3d1b6965fffcee1668bb8b2feca577757ed18d036f2d9983` |
| `docs/evidence/06-leakage-evidence/evidence.json` | `ecde38cc8b1578d894dc8b83a8c8e0e9fa5b2e9ba3ec50ca7ba58df18988be0d` |
| `docs/evidence/07-phase-1-handoff/evidence.json` | `bbf9a42cea7e13d2f3cf396135d8bc25bd4d51e5bcfbb060ec525a4a49da2b76` |
| `docs/evidence/08-input-staging/evidence.json` | `d8ce45e401931142080d2cbdfc9eb1e816a2ebce5e946c1a2a96a9fdf8d8668a` |
| `docs/evidence/09-holdout-seal/evidence.json` | `a08e2708d85a6d4fd1f81d7ab402eb8ee647c6eefa49441f1f79acd4d3973508` |
| `docs/evidence/10-application-block/evidence.json` | `fc949385e0d41797e7c7b8c7a8888cdbde3a1b305f005d5185d63e9232be2b83` |

| Source | SHA-256 (evidence 08) | Rows (REUSED) |
|---|---|---:|
| `data/interim/bureau.parquet` | `8b2f1f7ad5f9880110b77ad99faed8a5d140d1d1f765664514c2a5ed7cc75937` | 1,716,428 |
| `data/interim/bureau_balance.parquet` | `ac476f814147f43c5eafea4b80e6e00aef22ea3cedc89947ff0c13d90aa0b228` | 27,299,925 |

## 4. Build sequence

1. Pre-read checks (contract §B). Snapshot the seal and the STEP 2.3 outputs.
2. Read `bureau` with the columns of §E. Load the vocabularies from evidence 02 and the assessments from
   evidence 06.
3. **BUR block.** Call `route_rows(PROJECT_ROOT, out_root, bureau, "SK_ID_CURR", build_bureau, "bureau",
   bureau_columns(vocab), expected_covered=M-1, recorded)`, then write the Development block (settle
   rule: an existing file must have equal bytes).
4. **BB block.** Read `bureau_balance` (three columns) and attach `SK_ID_CURR` from the `bureau` keys
   (K6a rows get a null key). Call `route_rows(..., build_bureau_balance, "bureau_balance",
   bureau_balance_columns(vocab), expected_covered=M-2, ...)`, then write the Development block.
5. **Development-only checks.**
   - Reference oracle: an independent pandas implementation in the script recomputes every Development
     feature from the Development rows; the comparison is canonical.
   - Chunk-size invariance: two chunk sizes.
   - Row-order invariance: shuffled Development rows, fixed seed 42.
   - `TARGET` independence: a static check that `bureau.py` never references the label.
6. Contract entries and `validate`; inherited leakage; inheritance coverage; audit records.
7. Scans; raw integrity after; snapshots unchanged; governance counts.
8. Write the evidence, then render the report.

**Memory.**

- `bureau_balance` is read as three columns.
- Builds process customers in ascending-ID chunks with a fixed default chunk size (a constant in
  `bureau.py`).
- Peak RSS is printed to stdout only.

## 5. Validate sequence

1. Recompute G1–G6.
2. Run `route_rows(..., compare_only=True)` for BUR and BB, for G7, G9, G13 and G18.
3. Compare the Development files with the returned blocks: byte and canonical equality.
4. Re-run the reference oracle and the invariance checks (G8, G11), the contract and leakage checks (G14,
   G15), the scans (G16, G17), the render compare (G19), write scope (G21) and governance (G23).

## 6. Determinism

- Two builds into temporary roots with `PYTHONHASHSEED` 0 and 1; membership is read from the project root.
- Compare M, A and E with the canonical outputs.

## 7. Commands and expected results

```
.venv/bin/python -m pytest -q
.venv/bin/python scripts/aggregate_bureau.py build
.venv/bin/python scripts/aggregate_bureau.py validate
.venv/bin/python scripts/aggregate_bureau.py determinism
.venv/bin/python scripts/clean_application.py validate
.venv/bin/python scripts/clean_application.py determinism
.venv/bin/python scripts/split_holdout.py validate
.venv/bin/python scripts/split_holdout.py determinism
.venv/bin/python scripts/prepare_inputs.py validate
.venv/bin/python scripts/phase1_handoff.py validate
```

| Command | Expected |
|---|---|
| `pytest -q` | all pass |
| `aggregate_bureau.py` build / validate / determinism | PASS; G1–G19, G21, G23 PASS; G20 PASS |
| `clean_application.py` validate / determinism | governance drift: G21, determinism G18 (by the §R rule); later-STEP scope: G19 |
| `split_holdout.py` validate / determinism | governance drift: G22, determinism G19 (by the §R rule); later-STEP scope: G20 |
| `prepare_inputs.py validate` | governance drift: G18; later-STEP scope: G15 |
| `phase1_handoff.py validate` | 47 PASS, the six accepted failures |

Results are reported in three separate tables: implementation regression, governance baseline drift and
later-STEP scope baseline. Only the first can hold a NEW FAILURE. Any implementation regression is a
STOP + OWNER REVIEW REQUIRED.

**Determinism-drift check.** For STEP 2.2 and STEP 2.3, the STEP 2.4 validation runs the comparison rule of
contract §R and records the result: byte-identical artifacts, equal content hashes, and evidence equal
once `governance` and `verdict` are removed.

## 8. Expected shape (DERIVED from the contract and evidence 02, verified at build)

| Item | Expected |
|---|---|
| BUR | key + 72 predictors |
| BB | key + 17 predictors |
| Development rows per block | 246,008 (the membership size, already public) |
| Audit records | 12, derived at build: BUR from `DAYS_CREDIT_UPDATE` (3), `DAYS_CREDIT_ENDDATE` (3), `AMT_CREDIT_SUM_OVERDUE` (4); BB `MONTHS_BALANCE` min and max (2) |
| Structural provenance | BUR: CS-16.C2. BB: CS-16.C2 (join) and CS-07.C1 (month grain) |
| Coverage | 20 of 20 assessments on `bureau.csv` and `bureau_balance.csv`, each at feature level, block level or both; none missing |

## 9. Risks

| Risk | Mitigation |
|---|---|
| A cross-customer statistic slips into a build | Layer 3 of partition invariance; chunk-size invariance; independent reference oracle |
| A Holdout figure becomes derivable from Development counts | §I rule; evidence holds no Development count with a PHASE 1 full-table counterpart; a G13 key scan |
| The contract extension breaks the STEP 2.3 gates | Additive constants only; STEP 2.3 G12 and G13 are part of the regression |
| A new DEC breaks the historical governance gates | Classified as governance baseline drift under the §R rule, reported apart from regressions; historical evidence untouched |
| `bureau_balance` memory | Read three columns; customer chunks; chunk-size invariance |

## 10. Open points

| Point | Status |
|---|---|
| O-1 … O-5 | See contract §T — [REQUIRES OWNER DECISION] |
| Authorization to cook | [REQUIRES OWNER DECISION] |

## 11. Final reconciliation after DEC-059 (Owner-approved 2026-10-03)

DEC-059 was approved by the Owner on 2026-10-03 and moved the current governance counts to DEC 59 · DEC-049+ 11 ·
`[CHƯA CHỐT]` 8. This section is the approved reconciliation plan. The tree that is verified is the tree that is
committed.

**Commit A** (`620a0e8`, parent `ea8a46f`): `docs/quyet-dinh-da-chot.md` with the DEC-059 block only (28 lines, no
DEC-058) and the one approved line of `plan.md` (PHASE 5 labels in English). The registry hunk was staged with
`git apply --cached` from a reviewed patch; the oracle checked 2 paths, 29 insertions and 1 deletion, a clean
`--check`, and an unchanged working tree.

**Reconciliation, STEP 2.4 files only:**

| # | File | Change |
|---|---|---|
| C1 | `scripts/aggregate_bureau.py` | expected governance 59 · 11 · 8; the G23 title is rendered from that constant |
| C2 | same | manifest pin follows the re-pinned manifest |
| C3 | same | `classify()` without an earlier baseline marks every accepted handoff failure `CAUSE_NOT_PROVEN` |
| C4 | same | the L4.19 cause also needs the handoff evidence to match its pinned SHA-256 |
| C5 | `docs/evidence/11-bureau-aggregation/phase1-baseline-manifest.json` | only `sha256` of the decision registry and `plan.md`, and `changed_in` of the 15 changed files as the full list of existing commits, oldest first |
| C6 | `tests/test_regression.py` | current counts 59 · 11 · 8; missing baseline; pinned handoff evidence |
| C7 | evidence 11 and report 11 | rebuilt; only the governance block may change |
| C8 | `execution-contract-step-2-4.md` | reconciliation notes; no earlier wording removed |
| C9 | this plan | this section |
| C10 | `nhat-ky-thuc-thi.md` | appended entry with the final results |

Unchanged: B10, the byte gate on sealed blocks, the content comparison of Development candidates, base commit
`6682940`, the 105 manifest paths and their classification, every historical artifact, and the DEC count beyond
DEC-059.

**Validation order, on the final tree:** targeted tests, full `pytest`, hygiene, clean scope, build, G1–G23,
determinism with `PYTHONHASHSEED` 0 and 1 (M, A, E: 6 of 6), regression (implementation 0, governance drift 6,
later-STEP scope 3, earlier baseline 5, exit 0, empty stderr), seal SHA-256, mtime and inode with `unlock_count` 0,
raw 8/8, provenance 20/20 with 12 audit records, the independent Development oracle, an independent review, then
Owner review.

**Commit B**, after the Owner's final review: the remaining STEP 2.4 files, including the DEC-058 block of the
decision registry. It does not contain DEC-059, `plan.md`, the PHASE 4 documents or any file outside the STEP 2.4
scope.

**Stop conditions:** any file outside the expected scope, a working-tree change during validation, a manifest
change beyond the two allowed fields, an implementation regression, an M, A or E mismatch, an evidence change
outside the governance block, any seal or raw change, provenance other than 20/20 with 12 records, or a High or
Medium review finding.
