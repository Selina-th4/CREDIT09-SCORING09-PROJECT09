# STEP 2.3 Execution Plan — Application block, feature contract and leakage-audit template

**Status:** `[IMPLEMENTED]` 2026-10-02. Cook authorized by the Owner; results in `docs/10-application-block.md` and the execution journal.
**Contract:** [`execution-contract-step-2-3.md`](execution-contract-step-2-3.md). This plan implements the
contract and adds no rule of its own. Section letters refer to the contract.

---

## 0. Owner plan choices recorded

| # | Choice | Contract |
|---|---|---|
| P6 | Descriptive observations deferred to STEP 2.8 (365243 ↔ `XNA`, 365243 ↔ `NAME_INCOME_TYPE`, `OWN_CAR_AGE` ↔ `FLAG_OWN_CAR`, co-missing blocks, cross-column relations, domain anomaly diagnosis) | *Owner plan choices*, §A |
| P7 | Audit records for CS-01 and CS-02: 7 records, 14 assessments | §H |
| P8 | Entry point keeps the name `scripts/clean_application.py`, although no value is cleaned | *Owner plan choices* |
| P9 | No clip field and no clip policy. DEC-017 is the reference, DEC-052 the schema; clip policy is deferred to STEP 2.7 | *Owner plan choices*, §S |
| P10 | Sealed names `holdout_application.parquet` and `holdout_fairness_code_gender.parquet` | §C |
| Correction 1 | No Holdout statistic and no per-column count in the evidence or the report; preservation results are PASS/FAIL only | §E, §F, §J, G9, G11, S6 |
| Correction 2 | The only unlock log is `docs/evidence/09-holdout-seal/unlock_log.json`; no second log, copy or symlink | §B, §Q |
| Option A | Seven audit records are retained as the required audit artifact. Feature-level leakage provenance additionally preserves every applicable STEP 1.7 assessment (CS-01, CS-02, CS-03, CS-14.C1, CS-16.C1), while the block-level CS-15.C1 remains at block scope. Statuses are verbatim; `TARGET` stays `NOT_APPLICABLE`; no new decision or DEC | P4, §G, §H, §J, G12, G13, S8 |

## 1. Files

| File | Change | Content |
|---|---|---|
| `src/contracts/feature_contract.py` | new | `FIELDS`: the 14 DEC-052 names, in order. `KINDS = ("key", "label", "predictor")`. `MISSING = ("UNRESOLVED", "NOT_APPLICABLE")`. `TRANSFORMS = {"identity": "NONE"}`. `ABLATION = ("A", "B", "C", "D")`. `EXCLUDED_SOURCE_COLUMNS = {"CODE_GENDER": ...}`. `validate(entries) -> list[str]`. No data, no I/O |
| `src/contracts/leakage_audit.py` | new | `RECORD_FIELDS`, `STATUSES`, the fixed `finding` text, `FORBIDDEN_WORDS`, `records_from_step17(evidence06, columns, decision_refs)` (pure; CS-01 and CS-02 only, 7 records), `application_assessments(evidence06)` (every assessment on `application_train.csv`, split into feature-level and set-level), `feature_leakage(assessments, column, cs15_columns)` (`{direct, block_references}`), `coverage(assessments, entries, block_level)`, `validate(records, signal_columns) -> list[str]` |
| `src/features/application.py` | new | `block_columns(schema)`, `build_block(table)` (select in contract order, sort by ID), `build_fairness(table)`, `contract_entries(schema, leakage)`. Pure functions over `pyarrow.Table`; no counting function, since preservation is checked inside `route_block` |
| `src/pipeline/splits.py` | add only | `SEALED_BLOCKS` registry; `canonical(table, columns)` and a canonical content hash; `route_block(...)` with compare-only mode (§E, §F); the new names in `GATED_NAMES`. Reuses `_place`, `load_development`, `_ids_text`. No existing function or STEP 2.2 output changes |
| `scripts/clean_application.py` | new | Modes `build`, `validate`, `determinism`, and `--out-root`, following `scripts/split_holdout.py`. Gates G1–G21, render, scans, governance counts, write scope. Never names a sealed path and never receives Holdout data |
| `tests/test_application.py`, `tests/test_feature_contract.py`, `tests/test_leakage_audit.py` | new | Contract §O |
| `docs/10-application-block.md`, `docs/evidence/10-application-block/evidence.json` | new, generated | §J, §K |
| `plans/260925-roadmap-phase-0-10/nhat-ky-thuc-thi.md` | append | STEP 2.3 record |

**Not changed:** everything in contract §Q.

## 2. Phase sequence

| Pha | Content | Ends with |
|---|---|---|
| 1 | Contract and audit modules, block functions, canonicalization, `route_block`, all tests on synthetic data. No real data read | `pytest` green; STEP 2.2 tests unchanged and green |
| 2 | Canonical build on the real source | Development and Holdout blocks, fairness portions, evidence 10, report |
| 3 | `validate`, `determinism`, full `pytest`, then regressions: STEP 2.2, STEP 2.1, STEP 1.8 (§R). Seal-immutability check of `holdout_ids.parquet`, `splits.json` and `unlock_log.json` | Gate table |
| 4 | Code review by a reviewer subagent. Corrective changes if needed, then repeat Pha 3 | Clean review |
| 5 | Stop for Owner review of the schema (§G), the audit template (§H) and the results | Owner decision. Then the checkpoint commit; no push unless approved |

## 3. Pins (current values)

| File | SHA-256 |
|---|---|
| `docs/evidence/01-khao-sat-application-train/evidence.json` | `6d62d55c56bedf37d5a7a5cc61f467abce9bbe8dd791953f76d1db119e6526d5` |
| `docs/evidence/05-temporal-semantics/evidence.json` | `6f5e4b271ef441ea3d1b6965fffcee1668bb8b2feca577757ed18d036f2d9983` |
| `docs/evidence/06-leakage-evidence/evidence.json` | `ecde38cc8b1578d894dc8b83a8c8e0e9fa5b2e9ba3ec50ca7ba58df18988be0d` |
| `docs/evidence/07-phase-1-handoff/evidence.json` | `bbf9a42cea7e13d2f3cf396135d8bc25bd4d51e5bcfbb060ec525a4a49da2b76` |
| `docs/evidence/08-input-staging/evidence.json` | `d8ce45e401931142080d2cbdfc9eb1e816a2ebce5e946c1a2a96a9fdf8d8668a` |
| `docs/evidence/09-holdout-seal/evidence.json` | `a08e2708d85a6d4fd1f81d7ab402eb8ee647c6eefa49441f1f79acd4d3973508` |
| `docs/evidence/09-holdout-seal/unlock_log.json` | `0c16a6e89b6a4a50443896430f0c2f19ce4602cbadb511d6bf4dc8dc0678beba` |

## 4. Build sequence (`build`)

1. G1 raw integrity; G3 pins; G4 source, evidence 08 and evidence 09 status; G5 membership,
   `unlock_count` and the seal-file snapshot. Any failure stops before data is read.
2. Read the staged source (122 columns). Check the column names and dtypes against evidence 08.
3. Application block:
   `splits.route_block(PROJECT_ROOT, out_root, source, build_block, "application", recorded)`.
   - Inside the function: verify membership; construct the Development block and the Holdout block; run
     the three invariance layers and the value-preservation oracle; place the Holdout block.
   - Returned: the Development block and the metadata record. `recorded` is the committed evidence 10
     entry when it exists.
4. Write the Development block to `data/processed/blocks/application.parquet`. If the file exists, its
   bytes must equal the rebuild, otherwise STOP.
5. Fairness portions: the same procedure with `build_fairness` and the key `"fairness_code_gender"`. The
   Development portion goes to `data/processed/fairness_code_gender.parquet`.
6. Record the PASS/FAIL results returned by `route_block`. No per-column count is computed for the
   evidence (contract §F, Holdout statistics boundary).
7. Contract entries via `contract_entries`; run `feature_contract.validate`.
8. Leakage provenance from evidence 06 (REUSED):
   - feature-level `leakage` fields;
   - the block-level CS-15.C1 record;
   - the coverage check;
   - the 7 audit records.

   Then run `leakage_audit.validate` and the coverage check.
9. Scans: G14 no-fit; G15 access scan and STEP 2.2 scope scan.
10. G2 raw integrity after; governance counts; seal-file snapshot unchanged.
11. Write the evidence, then render the report.

Any STOP condition (§M) ends the build before evidence is written.

## 5. Validate sequence (`validate`)

1. Re-read the evidence and the report; recompute G1–G6.
2. Call `route_block(..., compare_only=True)` for the block and for the fairness artifact. It returns:
   - the invariance and oracle booleans;
   - the would-be Holdout byte and content hashes, compared with the sealed files and the evidence.

   It writes nothing, never touches the unlock log and returns no Holdout data.
3. Compare the returned Development block with `data/processed/blocks/application.parquet` and the
   fairness portion: canonical equality and byte equality.
4. Recompute the contract and audit validation, scans, the render compare (G17),
   write scope (G19) and the governance counts (G21).
5. Print one line per gate; exit non-zero on any FAIL.

G18 and G20 run separately.

**G19 write scope:** the `git status` paths must be exactly the files of contract §P, plus the two
tolerated PHASE 4 documents. In addition:

- `data/processed/` holds exactly `blocks/application.parquet`, `fairness_code_gender.parquet` and
  `.gitkeep`;
- `data/sealed/` holds exactly `holdout_ids.parquet` and the two new sealed files;
- `data/interim/` and `artifacts/` are unchanged.

## 6. Determinism (`determinism`, G18)

- Two builds into temporary output roots, with `PYTHONHASHSEED` 0 and 1. Membership is read from the
  project root.
- Compare M (canonical content hashes), A (Parquet bytes) and E (evidence and report bytes) across both
  builds and the canonical outputs.
- The temporary builds never touch the project's sealed files or the unlock log.

## 7. Commands and expected results

```
.venv/bin/python -m pytest -q
.venv/bin/python scripts/clean_application.py build
.venv/bin/python scripts/clean_application.py validate
.venv/bin/python scripts/clean_application.py determinism
.venv/bin/python scripts/split_holdout.py validate
.venv/bin/python scripts/prepare_inputs.py validate
.venv/bin/python scripts/phase1_handoff.py validate
```

| Command | Expected |
|---|---|
| `pytest -q` | all pass: the current 89 plus the new tests |
| `clean_application.py build` | verdict `PASS` |
| `clean_application.py validate` | G1–G17, G19, G21 PASS |
| `clean_application.py determinism` | G18 PASS |
| `split_holdout.py validate` | only G20 FAIL (accepted baseline) |
| `prepare_inputs.py validate` | only G15 and G18 FAIL (accepted baseline) |
| `phase1_handoff.py validate` | 47 PASS, only the six accepted failures |

Any other failure → STOP + OWNER REVIEW REQUIRED.

## 8. Expected shape (DERIVED, verified at build, not hard-coded)

| Item | Expected |
|---|---|
| Block columns | 121 = 122 − `CODE_GENDER` |
| Kinds | 1 key, 1 label, 119 predictor. Predictor dtypes: 65 `double`, 39 `int64`, 15 `string` |
| Development rows | 246,008 (membership fact, evidence 09) |
| Holdout | no Holdout figure is recorded by STEP 2.3 (contract §F) |
| Contract entries | 121 |
| Audit | 7 records, 14 assessments |
| Leakage provenance | 30 feature-level assessments on 14 columns (CS-01 6, CS-02 8, CS-03 12, `SK_ID_CURR` 4); 2 block-level assessments (CS-15.C1); coverage 32 of 32; `TARGET` `NOT_APPLICABLE`; 106 predictors with `NO LEAKAGE STATUS FROM STEP 1.7` |

## 9. Risks

| Risk | Mitigation |
|---|---|
| The routing addition breaks a STEP 2.2 gate (for example by calling `transform`) | The callable parameter is named `build`; STEP 2.2 validate runs in Pha 3 |
| Holdout data leaks through a return value or a log line | `route_block` returns only the Development block and metadata; G11 static check and unit test; no print of Holdout values |
| A Holdout statistic enters the evidence, directly or by subtraction from the PHASE 1 full-table counts | All preservation checks inside `route_block`, recorded as PASS/FAIL only; no Holdout row count; no per-column count of the Development block or the source |
| Canonicalization hides a difference (for example −0.0 against 0.0, or NaN against null) | Floats compared bit for bit; missing states unified on purpose and checked by position; dedicated tests |
| The schema needs a change in STEP 2.4–2.6 | Owner approval of §G and §H at the STEP 2.3 review |

## 10. Open points

| Point | Status |
|---|---|
| Approval of the finalized contract and plan | [REQUIRES OWNER DECISION] |
| Authorization to cook | [REQUIRES OWNER DECISION] |
| `BUILD_DATE` | `2026-10-01`, in the contract only |
