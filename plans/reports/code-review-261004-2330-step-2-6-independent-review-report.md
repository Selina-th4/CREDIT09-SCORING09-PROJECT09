# STEP 2.6 — AI Independent-Context Review Report

| Item | Value |
|---|---|
| Reviewer | AI independent-context reviewer (fresh context) |
| Human-independent review | No. This is not an independent human review |
| Scope | STEP 2.6, `POS_CASH_balance` and `credit_card_balance` aggregation (POS 25 + CARD 71 = 96 candidates) |
| HEAD | `bb2a3bd` (`main` = `origin/main`); STEP 2.6 work is uncommitted (2 modified, 5 new STEP 2.6 files) |
| Report date | 2026-10-04 23:30 |
| Status | STEP 2.6 is not closed. This report does not close it |

---

## A. Executive verdict

**PASS WITH LOW FINDINGS.**

Critical 0 · High 0 · Medium 0 · Low 3 (F-01 to F-03). In contract §M terms that is A = 0, B = 0, C = 3. None of
the findings blocks closure.

The implementation matches contract §A–§N. Both builds use two-stage aggregation (monthly rows → loan/account →
customer) with equal loan weight. The final code sorts on all read columns, starting with
`[SK_ID_CURR, SK_ID_PREV, MONTHS_BALANCE]`, in both the build and the oracle. The seals were written only after the
compare-only checks passed. `unlock_count` stays 0, and no Holdout statistic appears in evidence 13 or report 13.
The reviewer ran its own numpy two-stage oracle on 3,000 Development customers per block and found 0 mismatches.
Re-running `pytest` on the final tree gave 328 passed.

## B. Review methodology

**Read:** contract and plan for STEP 2.6; `src/features/pos_card.py`; `scripts/aggregate_pos_card.py` (all 1,112
lines); `tests/test_pos_card.py`; `git diff` of `src/pipeline/splits.py` and `src/pipeline/regression.py`;
`src/features/aggregation.py`; the routing and seal code in `splits.py` (`_place`, `settle_parquet`,
`_verified_membership`, `route_rows`, `_settle_sealed`, `access_scan`); `regression.py` (`classify`,
`governance_cause`, `scope_cause`, `run`); the matching parts of `src/features/installments.py` and
`scripts/aggregate_installments.py` (the template); `tests/test_code_hygiene.py`; DEC-028, DEC-051, DEC-056 and
DEC-058 in `docs/quyet-dinh-da-chot.md`; the structure of evidence 09 (key names and recorded hashes only); evidence
04 (status vocabulary), 06 (CS-13.C1/C2) and 07 (`PC_K8`, `CC_K8`); evidence 13 and report 13; the raw run
logs and the before/after snapshots kept outside the repository; and the STEP 2.5 review report, used as the format reference.

**Ran (read-only):**

1. `pytest -p no:cacheprovider tests/test_pos_card.py tests/test_code_hygiene.py`: **53 passed**. Full suite:
   **328 passed**.
2. A reviewer check script, kept outside the repository:
   - Development `pos.parquet` and `card.parquet` against evidence 13: file SHA-256, canonical content SHA, column
     list, dtypes, row count, absence of schema metadata, and the ID set equal to the Development membership
     (`load_development`, which reads `artifacts/splits.json` only).
   - Structural invariants: integer columns never null or negative; status counts ≤ row count; `PRESENT` equals
     `ROW_COUNT > 0`; customers with no rows have every double missing; negative card minima are kept.
   - An **independent numpy two-stage oracle** (`np.nanmean`/`nanmin`/`nanmax` per loan, then a Python
     mean/min/max across loans, rtol 1e-9) on 3,000 randomly sampled Development customers per block, read
     straight from the staged inputs with a pyarrow `in` filter: **0 mismatches** on row count, loan count, status
     counts and every value statistic, for both blocks.
3. A second reviewer check script: `render(evidence) == report` (True); `exposure_problems` empty; `forbidden_features`
   empty; `scope_scan` empty; label independence True; Cf/Cc control-character scan of all seven STEP 2.6 files
   clean; report and evidence SHA-256 equal to the after-run snapshot.
4. `git diff --check`: clean. AST/grep hygiene scan of comments: no PHASE/STEP/DEC/Owner/AI narrative. Line-length
   scan, plus a search for lint configuration.
5. Probe of the M8 helper with a null `SK_ID_CURR` (F-01).
6. Comparison of file mtimes for point B, and a diff of the before/after snapshots.

**Not run, and why:** `aggregate_pos_card.py build`, `determinism` and `regression` were not run. They are heavy,
`build` writes outputs, and the brief forbids them; their logs were reviewed instead. `validate` was not re-run
either: it is a full routing pass over 10 M rows and was not in the permitted list. Nothing under `data/sealed/`,
`holdout_ids` or `unlock_log` was opened, read, hashed or loaded by the reviewer. Directory listings (metadata only)
were used. No Holdout statistic was computed.

## C. R01–R42 results

| ID | Item | Verdict | Evidence |
|---|---|---|---|
| R01 | Contract ↔ implementation | PASS WITH NOTE | §A–§N mapped to code (sections H–J). Note: G5 reuses `pre`, the same input as G4 (`aggregate_pos_card.py:913-917`), so it also fails on non-seal problems. This pattern is inherited from INST/PREV; the gate is stricter than its title, never weaker |
| R02 | Plan ↔ implementation | PASS | Plan §3 file list matches; every plan §5 test case is present (see test-quality section); plan §4 sequence reflected in the logs. F-02 covers the timing of the recorded pytest log |
| R03 | Source-column read boundary | PASS | `read_sources` reads only `SOURCE_COLUMNS` (`aggregate_pos_card.py:258`); `build_block` selects `COLUMNS` (`pos_card.py:138`); `read_problems` (`:242-252`) proves that read + not-read partition the staged columns; G24 checks `tables[b].column_names`; evidence `columns_read.verified = PASS` |
| R04 | Candidate count | PASS | POS: count 1 + presence 1 + two_stage 13 + count_by_category 10 = 25. CARD: 1 + 1 + 61 + 8 = 71 (evidence 13 contract entries). Columns 26/72 (G6, and reviewer check of the parquet files) |
| R05 | POS 25 scope | PASS | `pos_card.py:27`, `feature_specs` `:60-82`; names equal the independent `expected_columns` (`aggregate_pos_card.py:288-299`) |
| R06 | CARD 71 scope | PASS | 12 AMT + 5 CNT + 2 DPD columns × 3 = 57, plus 6 structural and 8 status; the `VALUES` order equals `CARD_VALUES` element by element (reviewer check) |
| R07 | `CNT_INSTALMENT_FUTURE` excluded | PASS | `NOT_READ` (`:89`); never read (`:258`); not in `pos_card.py` (test `:283`); `test_the_future_instalment_column_is_ignored_by_the_build` appends 1e9 values and the bytes stay identical |
| R08 | `MONTHS_BALANCE` not a feature | PASS | Used only in the row key and the sort; no spec uses it; G24 regex; test `:127`, `:280` |
| R09 | Status = monthly-observation count by status | PASS | `aggregation.code_mask` plus `row_counts` count rows, not loans; no ordering; NOTES["status"] wording; test `:197-205` (2 coded rows out of 3, so null is counted nowhere) |
| R10 | Observed SK_DPD aggregate, never a risk score | PASS | NOTES["dpd"] (`:121-123`), rendered in report §6; no score, rate or flag |
| R11 | Two-stage customer aggregation | PASS | `_loan_table` (`pos_card.py:99-107`) then `groupby(level=0)` (`:115`); the reviewer's numpy oracle agrees |
| R12 | Equal loan/account weighting | PASS | `test_two_stage_mean_weighs_every_loan_the_same` (2.0 against a row-weighted 3.0); CARD (10, 20 \| null \| 60) gives 37.5 |
| R13 | No direct row-weighted shortcut | PASS | Value features exist only through `by_customer` (`:132`); `test_the_oracle_catches_a_row_weighted_shortcut` shows the oracle rejects the shortcut |
| R14 | Missing / no-source semantics | PASS | Counts are int64 and `NOT_APPLICABLE`; statistics are double and `NO_SOURCE_ROWS`; G11; in the Development files, customers with no rows have every double missing and 0 counts (reviewer check) |
| R15 | Partial-null | PASS | pandas `mean`/`min`/`max` skip NaN; test `:170-174` (10, null, 30 gives 20; rows 3) |
| R16 | All-null | PASS | test `:156-167`: a null loan does not contribute (150); all loans null gives a missing value |
| R17 | Orphan | PASS | `route_rows` counts `rows_null_key`, `rows_outside_membership` and `keys_outside_membership`. Evidence: POS 0 / 1,457,983 / 47,808 and CARD 0 / 612,347 / 16,653, equal to contract §B whole-table figures. Routing test `:379-388` |
| R18 | UNLISTED; null counted nowhere | PASS | `code_mask(None)` is `notna & ~isin(vocab)`; test `:203-205`; oracle crosstab drops NaN |
| R19 | Negative CARD values preserved | PASS | No clip/replace/fillna (G17 scan list `:160-161`); test `:208-214`; negative `MIN_MIN` present in the Development card file (reviewer check, qualitative only) |
| R20 | No SUM/ratio/rate/utilisation/recency/latest/window/trend/transition/cross-table | PASS | Schema equals the closed independent list (G6), so no extra feature can exist; `forbidden_features` empty; each block reads only its own table |
| R21 | Temporal / leakage provenance | PASS | Block-level `MONTHS_BALANCE` carries CS-13.C1 (NOT_ASSESSABLE / NO_SIGNAL_OBSERVED) and CS-13.C2 (NOT_ASSESSABLE ×2) verbatim; `SK_ID_PREV` grouping has no assessments; NOTES["temporal"] |
| R22 | DEC-058 inheritance | PASS | Every feature `leakage.direct = NO_STATUS`, `block_references = []`; the assessment on the key column sits at block level only (DEC-058 text, lines 1101-1120); `structural_problems` empty |
| R23 | 14-field contract | PASS | 14 fields for each entry; `fc.validate` empty for both blocks; `grain_path [SK_ID_PREV, MONTHS_BALANCE, SK_ID_CURR]`; ablation `["C","D"]`; `derived_from` e.g. `POS_CASH_balance.csv:SK_DPD mean per SK_ID_PREV`; `feature_contract.py` unchanged |
| R24 | Provenance 4/4 | PASS | coverage POS expected 2 = 0 feature + 2 block, CARD 2 = 0 + 2; missing and altered empty (evidence 13) |
| R25 | Audit records 0 | PASS | `leakage_audit.records = []`, `problems = []` |
| R26 | Dev/Holdout routing | PASS | `route_rows(key=SK_ID_CURR)` on each table's own rows (`:518`); `previous_application` is read only for the M-5/M-6 check (`:276-281`, `:557`); M8 and grain are checked before routing (`:576-579`, stop before any write) and again in the build (`pos_card.py:142-144`); key checks PASS ×3 per block. See F-01 for a latent null-key gap |
| R27 | Holdout access boundary | PASS | Holdout rows are handled only inside `route_rows`; `development_checks` uses `load_development` rows; `exposure_problems` empty; evidence `holdout` = {path, file_sha256, content_sha256, columns} only. Special point A |
| R28 | unlock_count 0 | PASS | `unlock_log.json` SHA `0c16a6e8…` is the same in `snap_before`, `snap_after` and evidence 09; G5 PASS; `_verified_membership` refuses any non-initial log (`splits.py:504-505`) |
| R29 | Seal semantics | PASS | Special point A |
| R30 | Prior seal integrity | PASS | Size, mtime and inode of `application`, `bureau`, `bureau_balance`, `previous`, `installments`, `fairness` and `holdout_ids` unchanged between the snapshots; G3 pins on evidence 09; `protected_snapshot` |
| R31 | Raw integrity | PASS | All 8 raw files keep the same SHA, mtime and inode in both snapshots; G1-G2 |
| R32 | Previous STEP artifacts | PASS | 6 earlier Development files keep identical SHA and inode; `docs_before`/`docs_after` differ only by the two new files 13 |
| R33 | Regression classification | PASS | Regression section |
| R34 | Later-STEP findings classification | PASS | `scope_cause` (`regression.py:166-193`) accepts only allowed changes or exact later listings, and only when this step's own write-scope check is clean; the 6 later-STEP items are G23/G21/G19/G20/G15 write-scope gates |
| R35 | Determinism | PASS | `determinism.out`: M, A (sealed), A ×2 (Development), E ×2 all PASS; exit 0. The run started about 22:57:52, after the final code edit at 22:52:12, and reproduced the main-tree bytes |
| R36 | Partition invariance | PASS | `conservation`, `disjointness`, `membership_equal` and `canonical_equivalence` PASS for both blocks; test `:391-402` catches a customer-mixing build |
| R37 | Canonical sorting | PASS | Special point B |
| R38 | Independent oracle | PASS WITH NOTE | `reference_block` builds its own loan table, grouped on the loan key alone and using crosstab; G8 PASS. Note: it shares the pandas groupby primitives with the build, so its independence is in the code path, not the algorithm. The reviewer's numpy oracle (different primitives) adds algorithmic independence: 0 mismatches on 3,000 + 3,000 customers |
| R39 | Write scope | PASS | `git status` = §N new/modified files plus the four Owner files; data: only `blocks/{pos,card}.parquet` and `holdout_{pos,card}.parquet` new (snapshot diff); G23 PASS |
| R40 | Code hygiene | PASS | `test_code_hygiene.py` passes; no governance or AI narrative in comments. `STEP = "STEP 2.6"` and "STEP 1.4/1.7" occur only in runtime evidence/report strings, which the rule allows |
| R41 | Evidence ↔ report | PASS | `render(evidence) == report` (reviewer re-render, plus G21); report figures equal contract §B |
| R42 | Report ↔ actual outputs | PASS | Development parquet SHA `e231fe93…` (POS) and `e82ea417…` (CARD), content SHA, 26/72 columns, dtypes, 246,008 rows = Development membership; all equal to evidence 13 (reviewer check) |

## D. Findings

### F-01 — Whole-table M8 check does not reject a null `SK_ID_CURR` inside a loan

- **Severity:** Low (class C). **Blocks closure:** no.
- **Source:** `scripts/aggregate_pos_card.py:265-268`, `loan_customer_unique`. Inherited unchanged from
  `scripts/aggregate_installments.py:244-247`.
- **Reasoning:** pyarrow `count_distinct` defaults to `mode="only_valid"`, so a loan whose rows carry one customer
  key and a null key counts as having 1 owner. Contract §C says every `SK_ID_PREV` maps to exactly one
  `SK_ID_CURR`. If that happened, `route_rows` would treat the null-key rows as orphans and the loan would be split:
  partly aggregated, partly excluded. The in-build check (`pos_card.row_key_problems`) never sees null customer
  keys, because routing filters them out first.
- **Real-data impact:** none. Evidence 13 records `rows_null_key = 0` for both blocks, and contract §B lists no
  `SK_ID_CURR` nulls.
- **Reproduce:** a table with `SK_ID_CURR = [1, None]`, `SK_ID_PREV = [11, 11]`, `MONTHS_BALANCE = [-1, -2]` gives
  `loan_customer_unique(...) == True` (reviewer probe).
- **Recommendation:** add `rows.column(ID).null_count == 0` (or use `count_distinct` with `mode="all"`) in a later
  shared clean-up. Not required for STEP 2.6, because the data invariant is already proved by the evidence.

### F-02 — The recorded full-suite pytest log predates the final code edit

- **Severity:** Low (class C, process traceability). **Blocks closure:** no.
- **Source:** the recorded full-suite log, kept outside the repository, mtime 22:51:46; `src/features/pos_card.py` and
  `scripts/aggregate_pos_card.py` mtime 22:52:12.01.
- **Reasoning:** the G22 evidence on record was produced on code that changed 26 s later (presumably the sort
  correction of point B). Plan §4 requires the sequence "on the tree to be committed". `build` (started about
  22:52:53), `validate`, `determinism` and `regression` all ran after the edit, so only G22 is affected.
- **Mitigation already done:** the reviewer re-ran on the final tree: full suite 328 passed; `test_pos_card.py` plus
  hygiene 53 passed.
- **Recommendation:** re-run the full `pytest` immediately before the cook commit and keep that log as the G22
  record.

### F-03 — The authorisation to cook is not recorded in any repository artifact

- **Severity:** Low (class C, governance traceability). **Blocks closure:** no, provided the Owner confirms.
- **Source:** contract line 3 `[PLANNED — … AWAITING OWNER APPROVAL BEFORE COOK]`; contract §O "Authorization to
  cook: Waits for the Owner's approval"; plan line 3 and §11. Build outputs dated 2026-10-04 22:55.
- **Reasoning:** plan §10 defers status-line updates to the closure commit, so the stale status is expected. Still,
  the repository alone cannot show that the Owner's approval came before the cook (Pha 1). Under the brief's rule,
  this is recorded rather than assumed.
- **Recommendation:** in the closure update (Pha 4), record the date of the Owner's cook approval in contract §O and
  in the plan status, together with the journal entry.

**Non-findings, recorded on purpose:**

- **Special point C (long line).** `scripts/aggregate_pos_card.py:881` is 121 characters, copied from
  `aggregate_installments.py:843` (121; INST `:107` is 122). The repo has no lint configuration (no
  `pyproject.toml`, `setup.cfg`, `.flake8`, `ruff.toml`, `tox.ini` or pre-commit file), and
  `tests/test_code_hygiene.py` has no line-length rule. No enforced gate is violated, so there is no finding.
- **Multi-key sort.** pandas ignores `kind="mergesort"` when sorting on several columns, but its multi-key path
  (lexsort) is stable. Once `(SK_ID_PREV, MONTHS_BALANCE)` is unique, the order is total after the first three
  keys anyway. No effect on determinism, which G20 and G12 confirm.
- **Holdout IDs read by routing without an unlock.** `_verified_membership` reads `holdout_ids` inside
  `route_rows`. This is the established, unchanged routing design from STEP 2.3 onward, and DEC-051 states that the
  Holdout feature table is "một file riêng được niêm phong". STEP 2.6 does not modify it.

## E. Severity classification

| ID | Severity | Class (§M) | Area |
|---|---|---|---|
| F-01 | Low | C | Input guard (M8, null key), inherited |
| F-02 | Low | C | Verification traceability (G22 log timing) |
| F-03 | Low | C | Governance traceability (cook authorisation record) |

Totals: Critical 0 · High 0 · Medium 0 · Low 3, so **A = 0, B = 0, C = 3**.

## F. Blocking vs non-blocking

None of the findings blocks closure. The §M stop conditions are not triggered:

- invariants: ownership, grain, M-5/M-6 and coverage all PASS;
- partition, chunk-size and row-order checks PASS; oracle and invariants PASS;
- no Holdout statistic leaves routing; no seal was replaced; the unlock log is unchanged;
- provenance 4/4; audit records 0;
- no extra or missing column; no forbidden feature;
- M/A/E PASS; implementation regression 0; no earlier artifact changed;
- write scope clean, and the working tree is unchanged by this review;
- no Medium or higher finding; no new Owner-level question, beyond confirming F-03.

## G. Evidence references

- Code: `src/features/pos_card.py:37,60-82,85-96,99-107,110-133,136-149,160-180`;
  `scripts/aggregate_pos_card.py:87-89,242-262,265-281,288-299,306-337,344-388,471-491,523-539,563-671,857-872,895-1009,1012-1040,1048-1069`;
  `src/pipeline/splits.py:498-507,569-577,580-637`; `src/pipeline/regression.py:26-38,149-193,282-316,412-447`.
- Outputs: `docs/evidence/13-pos-card-aggregation/evidence.json` (SHA `e14bdc1e…`); `docs/13-pos-card-aggregation.md`
  (SHA `6ebe11b9…`); `data/processed/blocks/pos.parquet` (`e231fe93…`); `data/processed/blocks/card.parquet`
  (`e82ea417…`).
- Raw run logs, kept outside the repository:
  - `build.out`: PASS, exit 0, 158.8 s, peak RSS about 8.0 GB on a 32 GB machine;
  - `validate.out`: 24 PASS, 0 FAIL;
  - `determinism.out`: G20 PASS;
  - `regression.out`: 0 / 6 / 6 / 5, historical determinism PASS ×3, exit 0;
  - every `.err` file holds only `/usr/bin/time` output;
  - before/after snapshots of file metadata and evidence SHA-256.
- Reviewer check scripts: kept outside the repository.
- Governance: DEC-051 (physically separate sealed Holdout feature file; `unlock_count = 0` in PHASE 2), DEC-056,
  DEC-058; evidence 09 `unlock_log.sha256 = 0c16a6e8…`.

## H. Contract compliance

| § | Status | Note |
|---|---|---|
| A Scope | Met | No never-built feature present (closed schema) |
| B Source map | Met | Orphan and row figures in evidence equal §B |
| C Routing / seal transaction | Met | Own `SK_ID_CURR`; registry: 2 entries plus 2 markers only; M8, grain and M-5/M-6 checked before routing |
| D Orphans / coverage | Met | Coverage recorded as PASS/FAIL only, against `PC_K8`/`CC_K8` |
| E Matrix | Met | 25 + 71; required wording present in NOTES |
| F Aggregation design | Met | Full read-column sort (point B); customer chunks; local loan table; `installments.py` and `aggregation.py` unchanged |
| G Missing semantics | Met | No fill or imputation; negatives kept raw |
| H Contract | Met | 14 fields; existing vocabulary; `LOAN_COUNT` uses `aggregate.two_stage`, as the INST precedent does |
| I Provenance | Met | 2/2 per block; 0 audit records |
| J Holdout boundary | Met | Special point A |
| K Gates | Met | G1–G25 PASS (G20 in the determinism log; G22 re-run by the reviewer, see F-02) |
| L Regression | Met | Regression section |
| M Stop conditions | None triggered | |
| N Write scope | Met | |

## I. Implementation compliance

### Special point A — Holdout seal

**What "seal" means in the code.** A sealed block is a Parquet file at `SEALED_BLOCKS[block]`
(`data/sealed/holdout_pos.parquet`, `data/sealed/holdout_card.parquet`), written by `splits._settle_sealed`
(`splits.py:569-577`) through `_place` (`:233-242`):

- `_place` writes a `.tmp` file beside the target, checks its SHA-256 against the expected value and only then
  `replace`s it into place.
- An existing file is never overwritten. If its bytes differ from the rebuild, a `HoldoutAccessError` is raised.
- A recorded SHA that differs from the rebuild is also refused.

`route_rows` (`:580-637`) checks the membership on every call (`_verified_membership`: membership hashes equal
evidence 09, artifacts equal the evidence, unlock log in its initial state). It then builds Development, Holdout and
union blocks and runs `conservation`, `disjointness`, `membership_equal`, `canonical_equivalence`, `schema` and
`coverage`.

- With `compare_only=True` (`:626-631`) it writes nothing and only records `sealed_bytes_equal` and
  `sealed_conflict_free`.
- Otherwise it refuses on any failed check and then calls `_settle_sealed`.

Writing this file is not an unlock. The unlock log is touched only by `record_unlock` / `open_holdout_ids`, which no
STEP 2.6 code calls (access scan clean). DEC-051 requires the Holdout feature table to be a separate sealed file.

**Order.** `seal_after_checks` (`aggregate_pos_card.py:523-539`) runs these steps in order:

1. Both blocks are routed `compare_only=True`.
2. Every routing check except `sealed_bytes_equal` must hold.
3. `checks()` then runs the Development oracle, invariants, chunk/row-order checks, Development-file conflicts,
   contract/provenance/audit, no-fit and access scans, label independence and governance (`:589-602`).
4. `SealRefused` stops the run before any write.
5. Only then is a second routing pass made with `recorded` set to the candidate records, so the write must equal the
   checked candidate bytes. The Development rebuild is also compared with the candidate.

Development files are settled after this (`:612-616`), and the evidence and report after that.

The mtimes agree with this order: sealed POS at 22:55:07.10 and sealed CARD at 22:55:24.05 (the second pass, block
by block), then Development POS at 22:55:24.51, Development CARD at 22:55:24.84, and evidence at 22:55:31.90.

**`unlock_count`.** It stays 0, with the same `unlock_log.json` SHA before and after.

**No Holdout statistic in the outputs.** The evidence 13 keys were enumerated, along with every numeric leaf. The
only numbers are:

- the Development membership size (246,008, which equals evidence 09 `development.rows`);
- whole-table source row counts (REUSED from evidence 08);
- outside-membership orphan counts;
- governance counts, provenance counts and writer options.

The `holdout` objects hold only path, file SHA, content SHA and the column list. Report 13 states the same. All of
this is within contract §J.

**No Holdout use in model selection or tuning.** STEP 2.6 has no model, selection or tuning. Every design and
check computation (oracle, invariants, invariance checks) runs on Development rows, and Holdout is built only inside
routing.

**Established from the repo:** yes. No finding.

### Special point B — Sort

- **Build.** `pos_card.build_block` (`pos_card.py:141`):
  `frame.sort_values(list(COLUMNS[block]), kind="mergesort")`, where `COLUMNS[block] = (ID, LOAN, MONTH, STATUS, *VALUES[block])` (`:37`).
  So the sort covers all read columns, starting with `[SK_ID_CURR, SK_ID_PREV, MONTHS_BALANCE]`.
- **Oracle.** `aggregate_pos_card.reference_loans` (`:309`):
  `rows.sort_values(list(SOURCE_COLUMNS[block]), kind="mergesort")`, where `SOURCE_COLUMNS[block]` starts with the
  same three keys.
- **Same order in both.** The reviewer checked that `tuple(pos_card.COLUMNS[b]) == tuple(SOURCE_COLUMNS[b])` and
  `VALUES == VALUE_COLUMNS` element by element, for both blocks. Note that `read_problems` compares only sorted
  sets, so this equality is not gated, but it holds today.
- **Timing.** The final edit of `pos_card.py` was at 22:52:12.01. `build` started about 22:52:53 (end 22:55:32 minus
  158.8 s). Evidence 13 mtime is 22:55:31.90, and the Development and sealed files are 22:55:07–22:55:24. The
  evidence was therefore produced after the correction.
- **Independent confirmation.** `determinism` started about 22:57:52 and rebuilt twice with the final code. Its E
  and A layers show byte equality with the main-tree evidence, report, Development files and recorded sealed SHA.

### Regression review

- **Diffs.** `git diff src/pipeline/regression.py` adds only the `"STEP 2.5 INST": ("G25", (59, 11, 8),
  …installments/evidence.json)` row to `GOVERNANCE_GATES` and `"STEP 2.5 INST": "G23"` to `SCOPE_GATES`, plus a
  line wrap. No historical row changed. `git diff src/pipeline/splits.py` adds only the `"pos"` and `"card"` registry
  entries and the markers `holdout_pos` and `holdout_card`.
- **Validator order.** `BASELINE.validators` is 2.5 INST, 2.5 PREV, 2.4, 2.3, 2.2, 2.1, 1.8, matching contract §L.
  `later_listings` for 2.5 INST, 2.5 PREV, 2.4 and 2.3 include `blocks/card.parquet` and `blocks/pos.parquet`.
- **Tallies.**
  - Implementation regression **0**.
  - Governance drift **6**: four `GOVERNANCE_SNAPSHOT` items whose gate count, current registry and step evidence
    are each checked by `governance_cause`, plus two `GOVERNANCE_RENDERING_ONLY` determinism items for STEP 2.2 and
    2.3.
  - Later-STEP scope **6**: each item accepted only because its printed findings are allowed changes or exact later
    listings, and STEP 2.6's own `write_scope_problems` is clean.
  - Previously accepted **5**: STEP 1.8 L1.3, L1.4, L1.5, L3.20 and L4.19, each with unchanged printed detail and the
    manifest/handoff pins verified.
- **Determinism and exit.** Historical determinism PASS for 2.5 INST, 2.5 PREV and 2.4. Exit 0, and stderr holds
  only the time output.
- **Why the new rows are needed.** Without them, `classify` would raise `KeyError` on any failing STEP 2.5 INST
  gate, because it looks up `GOVERNANCE_GATES[step]`.

### Test-quality review

The tests discriminate, meaning each would fail on a wrong implementation:

| Case | Test | Discriminates? |
|---|---|---|
| Two-stage vs row-weighted | `:111-120`, `:130-142` | Yes (2.0 vs 3.0; the oracle rejects the substituted row mean) |
| `CNT_INSTALMENT_FUTURE` excluded | `:289-291`, `:283` | Yes (an appended column of 1e9 values leaves the bytes unchanged) |
| No `MONTHS_BALANCE` feature | `:127`, `:280`, `:285-286` | Yes (a planted name is caught) |
| Orphan | `:379-388` (routing counts) | Yes. Null-key orphans are covered by the shared `tests/test_bureau.py:224` |
| All-null loan / all loans null | `:156-167`; CARD `:217-226` | Yes |
| Partial-null | `:170-174` | Yes |
| Negative values | `:208-214` | Yes (min, mean and max with negatives) |
| UNLISTED / null status | `:197-205` | Yes (null counted nowhere: sum 2 of 3 rows) |
| Repeated (SK_ID_PREV, MONTHS_BALANCE) | `:245-254` | Yes (stops the build and fails `row_key_unique`) |
| Month gap | `:123-127` | Yes (3 observations over a span of 10) |
| Partition invariance | `:379-402` | Yes (a customer-mixing build raises `canonical_equivalence`) |
| Row-order / chunk-size invariance | `:265-271` | Yes (chunk sizes 1, 2, 1,000, shuffled; canonical hash and parquet bytes) |
| Seal placed once, never replaced | `:405-421` | Yes |

**Weakly tested (no finding):**

- The synthetic oracle data (`_synthetic`) has no negative values and no all-null CARD money block.
- UNLISTED is tested for POS only; CARD uses the same code path.
- Label independence is a substring check, by design of G13.
- The null-customer-key M8 gap of F-01 is untested.

## J. Data/integrity compliance

- **Raw:** 8/8 files with SHA, mtime and inode unchanged (snapshots); G1-G2 PASS.
- **Earlier seals:** six sealed blocks plus `holdout_ids`, with size, mtime and inode unchanged. Two new sealed files
  were placed once. `unlock_log` is unchanged.
- **Earlier Development files and docs:** byte-identical (snapshot and doc-hash diffs show only the additions).
- **Determinism:** M/A/E PASS. Development parquet equals evidence (reviewer re-hash).
- **Governance counts:** 59 · 11 · 8 (G25).
- **Working tree after this review:** `git status --porcelain --untracked-files=all` matches the 13 entries given in
  the brief exactly. HEAD is `bb2a3bd`; there are no stashes. Report 13 and evidence 13 SHAs still equal
  the after-run snapshot.

## K. Recommendation

STEP 2.6 can go to Owner review and the cook commit (plan Pha 3 exit: A = 0, B = 0).

Before the commit:

1. **F-02:** re-run the full `pytest` on the exact tree to be committed and keep the log.
2. **F-03:** at closure, record the Owner's cook-approval date in contract §O and the plan status lines.
3. **F-01:** a later, separate, Owner-approved shared clean-up can tighten `loan_customer_unique` against null
   customer keys in both `aggregate_installments.py` and `aggregate_pos_card.py`. It must not be patched inside the
   STEP 2.6 commit without scope approval.

## Limitations

- `build`, `validate`, `determinism` and `regression` were not re-run by the reviewer. Their logs were reviewed,
  and their behaviour was cross-checked by code reading and the reviewer's own read-only checks.
- Holdout bytes, `holdout_ids` and `unlock_log` were not opened by design. Holdout-side claims rest on code, the
  recorded hashes, file metadata and the run logs.
- The independent numpy oracle covered a random sample (3,000 Development customers per block), not the full
  Development set. The full-set oracle is G8.
- What changed in the 22:52:12 edit cannot be read from git (the files are untracked). Point B rests on the final
  code plus mtime ordering and the determinism byte-equality.
- Python imports and pytest may have written git-ignored `__pycache__` bytecode. `git status` is unchanged.

## L. Disposition at closure

Recorded at the STEP 2.6 closure, 2026-10-04, after the Owner spot-check. The reviewer's sections A–K above are
unchanged; this section records only what was decided about each finding.

| ID | Severity | Disposition | Record |
|---|---|---|---|
| F-01 | Low | DEFERRED | Owner decision: not fixed in STEP 2.6. `loan_customer_unique` in `scripts/aggregate_installments.py` and `scripts/aggregate_pos_card.py` is unchanged; no clean-up commit and no DEC. It is left for a separate, Owner-approved clean-up |
| F-02 | Low | RESOLVED | Before the code commit, the full `pytest` suite was re-run on the final code: 328 passed, exit 0, stderr empty apart from the timing output. Every code file was last edited before the build started and was unchanged since. The log is kept outside the repository, because the write scope (contract §N) has no path for it |
| F-03 | Low | RECORDED AT CLOSURE | The Owner approved the plan and the cook on 2026-10-04, before Pha 1 started; the approval is in the project conversation history. The contract and plan status lines, contract §O and the journal record it at closure. No earlier status line is rewritten and no earlier timestamp is created |

Review verdict: **PASS WITH LOW FINDINGS** (Critical 0, High 0, Medium 0, Low 3). The STEP 2.6 code is committed in
`302bbc975ac9032e74da20ee5d44a85c2da8a17c` ("feat: aggregate pos and card balances").
