# STEP 2.6 Execution Plan — `POS_CASH_balance` and `credit_card_balance` aggregation

**Status:** `[CLOSED — Owner-approved 2026-10-04; code commit 302bbc9; closure recorded in the journal]`.
**Contract:** [`execution-contract-step-2-6.md`](execution-contract-step-2-6.md). This plan implements the contract and
adds no rule of its own. Section letters refer to the contract.

## 1. Preconditions

| Check | Expected |
|---|---|
| `HEAD` | `bb2a3bd`, equal to `origin/main` (STEP 2.5 closed and pushed) |
| Working tree | the four Owner files untracked, plus this contract and plan |
| Owner decisions | OD26-01 to OD26-14 (contract §O); no open point |
| Governance | DEC 59 · DEC-049+ 11 · `[CHƯA CHỐT]` 8 |
| Machine | on AC power, lid open; long runs wrapped in `caffeinate -ims`; heavy jobs never run in parallel |

## 2. Pha order

```
Pha 0 decisions (done) ─► Pha 1 cook ─► Pha 2 verification ─► Pha 3 review ─► commit ─► Pha 4 closure ─► push by the Owner
```

| Pha | Content | Exit criteria | Checkpoint |
|---|---|---|---|
| 0 | Owner decisions OD26-01 to OD26-14 | recorded in contract §O | done 2026-10-04 |
| 1 | Cook: registry entries; `pos_card.py`; `test_pos_card.py`; `aggregate_pos_card.py`; the two `STEP 2.5 INST` rows in `regression.py` | targeted tests pass | Owner approval of this plan before it starts |
| 2 | Verification (§4) | every gate of contract §K PASS; regression tallies of §L | Owner review of the results |
| 3 | AI independent-context review in a fresh context (R-checklist, classes A/B/C) and Owner spot-check | A = 0, B = 0 | Owner review, then the cook commit |
| 4 | Closure: journal entry, contract and plan status, review report | Owner approval of the closure | closure commit; the Owner pushes |

Nothing is auto-chained: each Pha waits for the Owner.

## 3. Implementation (Pha 1)

| File | Content |
|---|---|
| `src/pipeline/splits.py` | `SEALED_BLOCKS["pos"]`, `SEALED_BLOCKS["card"]`; markers `holdout_pos`, `holdout_card` |
| `src/features/pos_card.py` | per-block column lists and specs (contract §E); vocabularies from evidence 04 `bang.<table>.E.NAME_CONTRACT_STATUS.tan_so_day_du`; ownership check that rejects a null or multi-customer `SK_ID_PREV`; full-row stable sort; customer chunks; a local loan/account-level table followed by the customer step; direct counts for rows, presence and status; `build_pos`, `build_card`, `contract_entries` |
| `scripts/aggregate_pos_card.py` | modes `build`, `validate`, `determinism`, `regression`; pins of evidence 02–12 and the manifest; staged-source and grain checks; M8 and M-5/M-6 checks; independent oracle; invariants; seal-after-checks; evidence 13 and report 13; write-scope list; `BASELINE` and `DETERMINISM_GATES` of contract §L |
| `tests/test_pos_card.py` | §5 |
| `src/pipeline/regression.py` | the two `STEP 2.5 INST` rows only |

The script follows the structure of `scripts/aggregate_installments.py` for both blocks. No shared module is changed
beyond the two lines above.

## 4. Validation sequence (Pha 2, on the tree to be committed)

1. `pytest` targeted (`tests/test_pos_card.py`), then the full suite with hygiene.
2. Snapshot: SHA-256 of evidence 10, 11 and 12, reports 10–12, the Development blocks of earlier steps and the
   manifest; size, mtime and inode of every sealed file, raw file, split artifact and Development file.
3. `.venv/bin/python scripts/aggregate_pos_card.py build` under `/usr/bin/time -l` (peak memory recorded).
4. `.venv/bin/python scripts/aggregate_pos_card.py validate` — G1–G25 except G20 and G22.
5. `.venv/bin/python scripts/aggregate_pos_card.py determinism` — `PYTHONHASHSEED` 0 and 1; M, A and E for both blocks.
6. `.venv/bin/python scripts/aggregate_pos_card.py regression` — tallies of contract §L; STEP 2.5 INST, STEP 2.5 PREV
   and STEP 2.4 determinism PASS.
7. Repeat the snapshot of step 2: earlier artifacts byte-identical; seals of earlier steps unchanged; two new sealed
   files; `unlock_count` 0; raw 8/8.
8. Provenance 4/4, audit records 0; governance 59 · 11 · 8; `git diff --check`; Cf/Cc scan; working tree equals the
   write scope.

Any failure stops the work at that step and is reported to the Owner; nothing is fixed to make a gate pass.

## 5. Tests (`tests/test_pos_card.py`)

| Case | What it proves |
|---|---|
| No source rows | counts and presence 0; every value statistic missing |
| One row; multiple rows | hand-computed values |
| All-null loan/account plus a valued one | the null loan does not contribute (e.g. missing, 100, 200 → 150) |
| All loans null | customer value missing |
| Partial null | nulls skipped; rows still counted |
| Orphan customer | excluded by routing and counted as orphan |
| Unequal observation counts | loans `[0]` and `[4, 4, 4]` give a two-stage mean of 2.0; the row-weighted mean is 3.0 |
| Oracle catches the shortcut | replacing the two-stage mean by the row-weighted mean breaks the oracle comparison |
| Invariants can fail | broken min, max or mean values make each invariant false |
| Several loans per customer | loan count and row-count statistics |
| `SK_ID_PREV` null | the build stops |
| `SK_ID_PREV` in two customers | the build stops |
| Unlisted status code | counted as UNLISTED; null status counted nowhere |
| Negative money value | kept raw in min, mean and max |
| `MONTHS_BALANCE` gap | rows counted as observations; no month-span feature exists |
| Schema | names equal the independent list (POS 26, CARD 72 columns); no `MONTHS_BALANCE`, `CNT_INSTALMENT_FUTURE` or SUM feature |
| Chunk size and row order | identical canonical hash and parquet bytes |
| Routing | three-layer checks pass; a customer-mixing build is detected; compare-only writes nothing; a seal is placed once and never replaced; routing records expose no Holdout statistic |
| Provenance | 2/2 per block, 4/4 in total; structural records; audit records 0 |
| Regression rows | `STEP 2.5 INST` governance and scope rows classify its gates without error |
| Label independence | no label reference in the feature code |

## 6. Determinism strategy

- Full-row stable sort before any statistic; customer chunks; two independent builds under `PYTHONHASHSEED` 0 and 1
  compared on content hashes, sealed bytes, Development bytes, evidence and report.
- Row-order and chunk-size invariance checked on Development rows inside the build and in tests.

## 7. Artifacts

| Artifact | Kind |
|---|---|
| `src/features/pos_card.py`, `scripts/aggregate_pos_card.py`, `tests/test_pos_card.py` | new code and tests |
| `src/pipeline/splits.py`, `src/pipeline/regression.py` | minimal modifications (contract §C, §L) |
| `docs/evidence/13-pos-card-aggregation/evidence.json`, `docs/13-pos-card-aggregation.md` | evidence and report |
| `data/processed/blocks/{pos,card}.parquet`, `data/sealed/holdout_{pos,card}.parquet` | data, gitignored |
| Review report under `plans/reports/` and the journal entry | Pha 3 and Pha 4, committed with the closure |

## 8. Risks

| Risk | Mitigation |
|---|---|
| A two-stage shortcut | local loan table; oracle on its own loan table; synthetic discriminating test |
| Earlier gates recompute differently (P4) | no change to shared modules, routing functions or scan configuration beyond §C and §L |
| Memory on 10 million POS rows | read only the listed columns; customer chunks; record peak memory; stop on memory risk |
| DPD read as a risk measure | neutral wording in notes, report and evidence |
| Status counts read as loan counts | required wording "monthly-observation count by status" |
| Sleep or battery interruptions | AC power, lid open, `caffeinate`; an interrupted run is rerun in full |
| Holdout figure derivable | contract §J; exposure scan; PHASE 3 note |

## 9. Stop conditions and rollback

As in contract §M. Nothing is committed before Pha 3 passes and the Owner approves. If a gate fails after files were
written, the new files are left uncommitted for the Owner's decision; no existing artifact is overwritten, and the
sealed-file rule never replaces a seal.

## 10. Commits

- Cook commit (after Pha 3 and Owner approval): the five new files, `splits.py`, `regression.py`, the contract and the
  plan. Subject without phase labels, for example `feat: aggregate pos and card balances`.
- Closure commit (after Pha 4 approval): the journal entry, the review report, and the contract and plan status lines.
  Subject without phase labels, for example `docs: record step 2.6 closure`.
- No push by Claude; the Owner pushes.

## 11. Open points

| Point | Status |
|---|---|
| OD26-01 to OD26-14 | Owner-decided 2026-10-04 (contract §O) |
| Pha 0 | Complete 2026-10-04: Owner decisions OD26-01 to OD26-14 |
| Cook | Owner-approved 2026-10-04, before Pha 1 started; recorded at closure (review finding F-03) |
| Pha 1 | Complete 2026-10-04 |
| Pha 2 | Complete 2026-10-04: every gate of contract §K PASS; regression 0 · 6 · 6 · 5 |
| Pha 3 | Complete 2026-10-04: AI independent-context review PASS WITH LOW FINDINGS (A 0, B 0, C 3); Owner spot-check PASS; F-01 DEFERRED, F-02 RESOLVED, F-03 RECORDED AT CLOSURE |
| Code commit | `302bbc975ac9032e74da20ee5d44a85c2da8a17c` "feat: aggregate pos and card balances", after Owner approval; not pushed |
| Pha 4 | Closure 2026-10-04 after Owner approval: review report, journal entry, contract and plan status; STEP 2.6 CLOSED |
| Open | None |
