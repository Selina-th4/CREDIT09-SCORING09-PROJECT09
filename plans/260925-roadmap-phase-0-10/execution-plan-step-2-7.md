# STEP 2.7 Execution Plan — feature-table assembly and final feature contract

**Status:** `[CLOSED — Owner-approved 2026-10-05; code commit 80a5719; closure recorded in the journal]`.
**Contract:** [`execution-contract-step-2-7.md`](execution-contract-step-2-7.md). This plan implements the contract and
adds no rule of its own. Section letters refer to the contract.

## 1. Preconditions

| Check | Expected |
|---|---|
| `HEAD` | `597f7e2`, equal to `origin/main` (STEP 2.6 closed and pushed) |
| Working tree | the four Owner files untracked; the journal entry of 2026-10-05 and this contract and plan uncommitted |
| Owner decisions | OD27-01 to OD27-18, C1, C2, the seven carry-forward decisions, W-A and the test governance (contract §Q); no open point |
| Tests | `pytest` 328 passed on `597f7e2` |
| Governance | DEC 59 · DEC-049+ 11 · `[CHƯA CHỐT]` 8; `unlock_count` 0 |
| Machine | on AC power, lid open; long runs wrapped in `caffeinate -ims`; heavy jobs never run in parallel |

## 2. Pha order

```
Pha 0 decisions (done) ─► Pha 1 cook ─► Pha 2 verification ─► Pha 3 review ─► code commit ─► Pha 4 closure ─► push by the Owner
```

| Pha | Content | Exit criteria | Checkpoint |
|---|---|---|---|
| 0 | Owner decisions OD27-01 to OD27-18, C1, C2, carry-forward decisions | recorded in contract §Q and the journal | done 2026-10-05 |
| 1 | Cook (§3) | targeted tests and the full suite pass | Owner approval of this contract and plan before it starts |
| 2 | Verification (§4) | every gate of contract §K PASS; regression tallies of contract §L | Owner review of the results |
| 3 | AI independent-context review in a fresh context with a dedicated item for the Holdout boundary (§6); Owner spot-check | Critical 0, High 0, Medium 0 | Owner review, then the pre-commit recheck and the code commit |
| 4 | Closure: journal entry, contract and plan status, review report | Owner approval of the closure | closure commit; the Owner pushes |

Nothing is auto-chained: each Pha waits for the Owner (OD27-17: one cook).

## 3. Implementation order (Pha 1)

| # | File | Content |
|---|---|---|
| 1 | `src/pipeline/splits.py` | `SEALED_BLOCKS["feature_table"]`; one new boundary function as contract §E, built only on existing helpers (`_verified_membership`, `canonical_problems`, `canonical_sha256`, `_parquet_bytes`, `_settle_sealed`); no change to `route_rows`, `route_block`, `_settle_sealed`, their callees or the scan configuration |
| 2 | `src/features/assemble.py` | block order constant; the pure assembly function of contract §D; no label name, no cast, no fill, no computation on values |
| 3 | `src/pipeline/regression.py` | the `STEP 2.6` rows of `GOVERNANCE_GATES` and `SCOPE_GATES`; the `scope_cause` branch for the exact finding "artifacts holds unexpected files" (contract §L); nothing else |
| 4 | `scripts/assemble_features.py` | modes `build`, `validate`, `determinism`, `regression`; pins of evidence 02–13 and the manifest; input SHA checks; D2 oracle; contract assembly with header (contract §F); gates A0–A15; evidence 14 and report 14; write-scope list; `BASELINE`, `LATER_*` listings and `DETERMINISM_GATES` of contract §L |
| 5 | `tests/test_assemble.py` | §5; additive only |

The contract entries are read from the pinned evidence 10–13, not recomputed. `artifacts/feature_contract.json` is
written by `build` only after every check passes, in the same transaction order as the sealed table.

## 4. Validation sequence (Pha 2, on the tree to be committed)

1. `pytest tests/test_assemble.py`, then the full suite with hygiene: 328 existing tests plus every new test.
2. Snapshot: SHA-256 of evidence 10–13, reports 10–13, the seven Development blocks, the fairness file and the
   manifest; size, mtime and inode of every sealed file, raw file and split artifact; `unlock_count`.
3. `.venv/bin/python scripts/assemble_features.py build` under `caffeinate -ims /usr/bin/time -l` (wall time, peak
   memory, stderr, exit status recorded).
4. `.venv/bin/python scripts/assemble_features.py validate` — A0–A14 and A15.2–A15.4.
5. `.venv/bin/python scripts/assemble_features.py determinism` — `PYTHONHASHSEED` 0 and 1; M, A, E (A15.1).
6. `.venv/bin/python scripts/assemble_features.py regression` — contract §L tallies; STEP 2.6, 2.5 INST, 2.5 PREV and
   2.4 determinism PASS (A15.6).
7. Repeat the snapshot of step 2: earlier artifacts byte-identical; earlier seals unchanged; one new sealed file;
   `unlock_count` 0; raw 8/8.
8. Provenance 80/80, audit records 19; governance 59 · 11 · 8; `git diff --check`; Cf/Cc scan; working tree equals
   the write scope.
9. Before the code commit (after Pha 3): full `pytest` on the final code, recording exit code, test count, duration,
   and that every code file was last edited before the final build and test run (A15.5).

Any failure stops the work at that step and is reported to the Owner; nothing is fixed to make a gate pass.

## 5. Tests (`tests/test_assemble.py`)

| Case | What it proves |
|---|---|
| Key equality | a block missing a member, holding an extra key, a duplicate key or a null key stops the build |
| Column order and count | output columns follow contract §D; 508 for the real block schemas; a repeated column name stops the build |
| Value identity | every output column equals its block column bit for bit, including NaN, null strings, negative values and 365243 |
| No cast | an `int64`, a `double` and a `string` column keep their dtype; no category dtype |
| Row-order and block-order invariance | shuffled block rows and permuted block inputs give identical bytes |
| Oracle | the D2 merge equals D1; a D1 variant that drops a member or swaps two columns fails the comparison |
| Label | the label column is copied and never named in `assemble.py`; `CODE_GENDER` never appears |
| Contract | 14 fields per entry; `order` 0–507; `categories` null; one key entry; the six other key entries in the header verbatim |
| Key provenance | removing or changing one assessment of any block key entry fails the gate |
| Missing semantics | an `int64` derived entry marked `NO_SOURCE_ROWS`, or a `double` derived entry marked `NOT_APPLICABLE`, fails A9 |
| Ablation | counts A 393, B 410, C 489, D 506 from the real contract; a changed `ablation_groups` value changes the count |
| Provenance | 80/80 assessments; a dropped assessment fails A12; audit records 19 |
| Boundary | on a temporary membership: partition equivalence passes; a customer-mixing assembly is detected; compare-only writes nothing; the seal is placed once and never replaced; a sealed block with a changed hash is refused before use; the record exposes only whitelisted keys and boolean checks |
| Regression rule | "artifacts holds unexpected files" is accepted only when the actual `artifacts` listing equals the later listing; an extra file is an implementation regression; the `STEP 2.6` rows classify its gates |
| Access scan | the new test file and modules hold no sealed literal or gated name |

Tests never open real sealed files; temporary memberships are used for every boundary case.

## 6. Pha 3 review items

The review covers contract §A–§Q with an R-checklist. The Holdout boundary (contract §E, §J, A1, A3, A14) is a separate,
dedicated item: what the new function reads, in which order, what it returns, that it cannot replace a seal, and that
no Holdout value or statistic reaches evidence 14, report 14 or the contract file.

## 7. Determinism strategy

Stable sort by key; contract column order; block dtypes; shared writer options. Two independent builds under
`PYTHONHASHSEED` 0 and 1 are compared with the main-tree outputs on content hashes, Development bytes, sealed bytes,
the contract file, evidence and report.

## 8. Artifacts

| Artifact | Kind |
|---|---|
| `src/features/assemble.py`, `scripts/assemble_features.py`, `tests/test_assemble.py` | new code and tests |
| `src/pipeline/splits.py`, `src/pipeline/regression.py` | modifications limited by contract §E and §L |
| `docs/evidence/14-feature-assembly/evidence.json`, `docs/14-feature-assembly.md` | evidence and report |
| `data/processed/feature_table.parquet`, `data/sealed/holdout_feature_table.parquet`, `artifacts/feature_contract.json` | outputs, git-ignored |
| Review report under `plans/reports/` and the closure journal entry | Pha 3 and Pha 4, committed with the closure |

## 9. Risks

| Risk | Mitigation |
|---|---|
| The boundary function widens Holdout access | single function; reuse of reviewed helpers; whitelist record; exposure scan; dedicated review item |
| Old validators misclassify the new outputs | registry entry for the sealed file; exact later listings; narrow `scope_cause` branch with its own tests |
| A historical record looks inconsistent (P5 evidence 11 coverage) | per-block coverage reproduced as recorded; no global "exactly once" rule applied to closed evidence |
| Train/serve drift from unfitted categories | contract records the policy; fitted vocabularies follow the PHASE 3 pipeline (C1) |
| Regression runtime | about 40 minutes expected; sequential, on AC power |
| Memory | about 1 GB per partition table; peak recorded |

## 10. Stop conditions and rollback

As in contract §N. Nothing is committed before Pha 3 passes and the Owner approves. If a gate fails after files were
written, the new files are left uncommitted for the Owner's decision; no existing artifact is overwritten, and the
sealed-file rule never replaces a seal.

## 11. Commits

- Code commit (after Pha 3, the pre-commit recheck and Owner approval): the five new files, `splits.py`,
  `regression.py`, this contract and plan, and the journal entry of 2026-10-05. Subject without phase labels, for
  example `feat: assemble feature table and contract`.
- Closure commit (after Pha 4 approval): the journal closure entry, the review report, and the contract and plan
  status lines. Subject without phase labels, for example `docs: record step 2.7 closure`.
- No push by Claude; the Owner pushes.

## 12. Open points

| Point | Status |
|---|---|
| Owner decisions | Recorded 2026-10-05 (contract §Q) |
| Plan approval | Owner-approved with conditions 2026-10-05 (contract §Q) |
| Cook | Owner-authorized 2026-10-05 (contract §Q) |
| Pha 1 | Complete 2026-10-05: five code and test files; 351 tests passed |
| Pha 2 | Complete 2026-10-05 under Owner-approved execution conditions (contract §Q): A15.2 stopped validation once and was fixed at its root with Owner approval; every gate of contract §K PASS; regression 0 · 6 · 7 · 5 |
| Pha 3 | Complete 2026-10-05: AI independent-context review PASS WITH LOW FINDINGS (BLOCKER 0, HIGH 0, MEDIUM 0, LOW 4, OBSERVATION 4); report reconstructed after the original was lost in a machine restart |
| Code commit | `80a57190081420dca6258208037ddc79fb5a84d6` "feat: assemble feature table and contract", after the pre-commit recheck (352 tests passed) and Owner approval; not pushed |
| Pha 4 | Closure 2026-10-05 after Owner approval: review report, journal entry, contract and plan status; STEP 2.7 CLOSED |
| Open | None |
