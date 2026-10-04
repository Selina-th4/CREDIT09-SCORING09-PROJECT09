# STEP 2.5 — AI Independent-Context Review Report

## 1. Review identity

| Item | Value |
|---|---|
| Reviewer | AI independent-context reviewer |
| Review type | AI independent-context review |
| Human-independent review | No. This is not an independent human review |
| Scope | STEP 2.5 Pha 1 (shared modules), Pha A (`previous_application`), Pha B (`installments_payments`) |
| HEAD | `df5867b8c6b3ac386231557d4b799354bba4a206` (`main`, three commits ahead of `origin/main`, not pushed) |
| STEP 2.5 commits | `e3e6b08` (Pha 1), `c82ccf4` (Pha A), `df5867b` (Pha B) |
| Report date | 2026-10-04 21:24 +0700 |
| Status | STEP 2.5 is not closed. This report does not close it |

## 2. Review methodology

- **C0, clean-HEAD verification.** On `df5867b`, with only the four Owner files untracked, the full chain ran in
  sequence on AC power: `pytest`, INST `build`, INST `validate`, PREV `validate`, INST `determinism`, official
  `regression`, then SHA, metadata, provenance, governance and hygiene checks. The raw outputs were kept outside the
  repository.
- **C1, review in a fresh context.** A separate reviewer context received only the HEAD, the source-of-truth paths,
  the checklist R01–R20, the classification rules, read-only rules and the raw C0 logs without interpretation. It
  received no earlier conclusion and no expected figure. It derived the requirements from the contract and plan,
  read source and tests, and checked evidence. It ran `pytest` and both `validate` modes itself. It also built a
  separate two-stage oracle with pyarrow `group_by` on the real Development installment rows, and a small synthetic
  example of its own. It interpreted the raw C0 logs against contract §M.
- **C2, Owner spot-check.** The two discriminating two-stage tests were run, the provenance structure of evidence 12
  was read entry by entry, and the Holdout unlock log was read.
- The reviewer did not edit, commit or push anything, and opened nothing under `data/sealed/`.

## 3. R01–R20 results

| ID | Criterion | Verdict | Evidence | Severity |
|---|---|---|---|---|
| R01 | Scope | PASS | `git diff --stat` per commit: `e3e6b08` only the Pha 1 paths of contract §O; `c82ccf4` only Pha A paths, `splits.py` (one registry entry, one marker) and `regression.py` (STEP 2.4 rows); `df5867b` only Pha B paths, `splits.py` (one entry, one marker) and `regression.py` (`STEP 2.5 PREV` rows). `git diff e3e6b08..HEAD -- src/features/aggregation.py src/features/bureau.py scripts/aggregate_bureau.py tests/test_regression.py src/contracts` is empty; Pha B touched no PREV file | — |
| R02 | Candidate matrix | PASS | `src/features/previous.py:20-29,55-73` (15 code-count columns, 151 counts with UNLISTED; 5 monetary × sum/mean/min/max; 3 numeric × min/max/mean; 183 columns) equals the independent list in `scripts/aggregate_previous.py:247-256` (G6). `src/features/installments.py:17-51` (key + 20) equals `scripts/aggregate_installments.py:258-265`. No `_SUM` column (`tests/test_installments.py:189`); `NUM_INSTALMENT_*` maximum only; excluded and not-built columns never read (`aggregate_previous.py:218-227`, G24) | — |
| R03 | CANDIDATE ≠ final predictor | PASS | `NOTES["candidate"]` in both scripts, rendered at the top of `docs/12-previous-aggregation.md` and `docs/12-installments-aggregation.md`; `kind = predictor` explained as a schema role; "final" and "selected" occur only in negations | — |
| R04 | PREV grain | PASS | `previous.py:99-102` rejects a missing or repeated `SK_ID_PREV` and sorts by `[SK_ID_CURR, SK_ID_PREV]`; rows grouped by `SK_ID_CURR`; `route_rows(key=SK_ID_CURR)` (`aggregate_previous.py:423-427`); `loan_key_unique` (`:238`) enforced in the build and in G10 | — |
| R05 | INST routing | PASS | `aggregate_installments.py:474-478` routes on the table's own `SK_ID_CURR`; the INST script reads no `previous_application` source | — |
| R06 | M8 | PASS | Whole table before routing: `loan_customer_unique` (`aggregate_installments.py:244-247`, called at `:539-541`, and in G10). Inside the build: `loan_owner_problems` (`installments.py:54-63`) rejects a missing `SK_ID_PREV`, then any loan in more than one customer; called in `build_installments`. Tests `test_a_loan_with_two_customers_stops_the_build`, `test_a_missing_loan_key_stops_the_build` | — |
| R07 | Two-stage | PASS | `_loan_table` (`installments.py:66-76`) builds the per-loan table; `_chunk_frame` (`:84-98`) reduces only that table. `test_two_stage_mean_weighs_every_loan_the_same` and `test_the_oracle_catches_a_record_weighted_shortcut`. Reviewer's own example (loans `[0]`, `[10, 10, 10, 10]`, `[NaN, NaN]`, `[NaN, 6]`; shuffled; chunk sizes 1, 2, 50,000) gives 5.333 in every run, where a record-weighted shortcut gives 7.667 | — |
| R08 | Mean semantics | PASS | `VALUE_STAGES` (`mean`, `mean`); oracle `reference_installments` (`aggregate_installments.py:285-290`); the reviewer's pyarrow oracle on Development rows agrees | — |
| R09 | Min/max semantics | PASS | `VALUE_STAGES` (`min`, `min`), (`max`, `max`); `SEQUENCES` max of max; G8 `min_of_min` and `max_of_max` | — |
| R10 | Repeated rows | PASS | No deduplication call in `src/features/`; full-row sort only; `test_repeated_triples_and_identical_rows_are_all_kept`; G7 `row_conservation` | — |
| R11 | All-missing loan | PASS | Missing values skipped at the loan and the customer stage (`installments.py:73,98`); `tests/test_installments.py:124-136` (loans missing, 100, 200 give 150; all loans missing give a missing value); the reviewer's example agrees | — |
| R12 | Count semantics | PASS | `installments.py:40-44`; `NOTES["loan_rows"]` ("source-row count per loan … not a number of payments"); on Development rows `INST_LOAN_ROW_COUNT_MEAN × INST_LOAN_COUNT = INST_ROW_COUNT` for every customer (reviewer check) | — |
| R13 | Orphans | PASS | `splits.route_rows:612-616` counts rows and distinct keys outside the membership; INST 47,944 and PREV 47,800 outside keys, as in contract §B; installment loans absent from `previous_application` are not counted, since the INST code never reads that table | — |
| R14 | Missing semantics | PASS | `aggregation.summary` uses `min_count = 1`; no `fillna`, `replace`, `clip`, `drop_duplicates` or `dropna` in `src/features/{aggregation,previous,installments}.py`; counts `NOT_APPLICABLE`, value aggregates `NO_SOURCE_ROWS`; G11 | — |
| R15 | Leakage and temporal scope | PASS | No difference, ratio, recency, window, label, `WEEKDAY_APPR_PROCESS_START` or `HOUR_APPR_PROCESS_START` feature (code search and schema); G13 label independence; eligibility left to a later step | — |
| R16 | Provenance | PASS | Per-feature check of `source_columns`, `transform_ref`, `grain_path`, `derived_from`, `missing_semantics` and inherited leakage (section 5); contract problems empty for both blocks | — |
| R17 | Holdout boundary | PASS | Holdout handled only inside `route_rows`; the record returned holds path, hashes, columns, boolean checks and orphans; `exposure_problems` and G14; oracle and invariance checks use `load_development` rows only; evidence holds the Development membership size, whole-table and outside-membership counts only, as contract §K allows | — |
| R18 | Determinism and invariance | PASS | G7 canonical equivalence; G12 chunk sizes 50,000 and 7,777 and a shuffled order; unit tests at chunk sizes 1, 2 and 1,000; independent oracle (G8); C0 logs: G20 for INST, PREV and STEP 2.4 | — |
| R19 | Regression and compatibility | PASS | The Pha 1 move is mechanical (diff of the earlier `aggregate_bureau.py` regression code against `src/pipeline/regression.py`: only the `Baseline` parameterisation differs); Pha A and Pha B add table rows only; C0 regression log matches contract §M (Pha B); evidence 11, report 11 and the PHASE 1 baseline manifest unchanged | — |
| R20 | Scope and file hygiene | PASS | Only allowed paths committed; `git ls-files data` lists `.gitkeep` only; `tests/test_code_hygiene.py` passes; nothing pushed; working tree holds the four Owner files only. Commit subjects: finding C-01 | C |

Totals: **A = 0, B = 0, C = 3**. Mapping: A = Critical/High, B = Medium, C = Low.

## 4. Findings

### C-01 — Commit subject convention

- **Severity:** C / Low.
- **Observed:** the subjects of `c82ccf4` ("feat: implement phase 2 step 2.5 previous aggregation") and `df5867b`
  ("feat: finalize installments aggregation phase B") carry phase or Pha labels, which departs from the current rule
  in `.claude/rules/review-audit-self-decision.md` ("Stable Code Artifacts"). Earlier repository practice
  (`3336aa1`, `ea8a46f`) used the same pattern.
- **Impact:** none on runtime or data.
- **Owner disposition:** the historical commits stay as they are; history is not rewritten; carried forward. The
  intended subject of the closure commit is "docs: record step 2.5 closure". No commit is made in this review.

### C-02 — G24 repeated-triple clause, wording and evidence scope

- **Severity:** C / Low.
- **Observed:** the clause at `scripts/aggregate_installments.py:948-950` recomputes the whole-table repeated-triple
  counts of the staged source and compares them with the evidence; it does not inspect the build output, although
  the gate title says "repeated triples kept".
- **Impact:** the gate claims more than this clause proves. It is not evidence of incorrect aggregation: the
  preservation of every row is shown by G7 `row_conservation`, `test_repeated_triples_and_identical_rows_are_all_kept`,
  the two-stage oracle and its invariants.
- **Owner disposition:** carried forward; G24 and the implementation are not changed in the STEP 2.5 closure.

### C-03 — PREV no-fit defensive list

- **Severity:** C / Low.
- **Observed:** `NO_FIT_CALLS` in `scripts/aggregate_previous.py:136-137` does not list `drop_duplicates`, while the
  INST list does (`scripts/aggregate_installments.py:146-147`).
- **Impact:** a completeness gap in a defensive scan only. The PREV implementation performs no deduplication (no such
  call in `src/features/previous.py` or `src/features/aggregation.py`), and `SK_ID_PREV` uniqueness is verified (G10),
  so it is not evidence of incorrect aggregation.
- **Owner disposition:** carried forward; the committed Pha A implementation is not changed.

Owner decisions taken earlier and not raised again: L2 (accepted), L3 and L4 (deferred).

## 5. Provenance

| Block | Assessments | Detail |
|---|---|---|
| PREV | 20 | PREV provenance comprises 20 assessments: 8 feature-level assessments and 12 block-level assessments |
| INST | 4 | 4/4 feature-level |
| Package | 24 | 24/24 (evidence 12 package: `expected 24`, `previous 20`, `installments 4`, `previous_missing 0`) |
| Audit records | 0 | PREV 0, INST 0 |

- PREV feature level: CS-09.C1 and CS-11.C1 on the `DAYS_DECISION` features; CS-17.C1 on the
  `NAME_CONTRACT_STATUS` counts; CS-17.C2 on the `CODE_REJECT_REASON` counts.
- PREV block level: `SK_ID_PREV` (entity identification, CS-16.C3) and the five excluded `DAYS_` columns (role
  "excluded from aggregation", CS-10.C1 and CS-11.C2–C5). The assessments of excluded columns are recorded at block
  level, as contract §J requires. None is missing, none is altered, and none appears at both levels.
- INST feature level: CS-12.C1 on the `DAYS_INSTALMENT` features and CS-12.C2 on the `DAYS_ENTRY_PAYMENT` features.
  `SK_ID_PREV` is recorded at block level with the role "grouping" and no assessment.
- Every entry has the 14 contract fields; `grain_path` is `[SK_ID_PREV, SK_ID_CURR]` for every candidate;
  `derived_from` is present and `is_raw_input` is false for every candidate.

## 6. Holdout

- `docs/evidence/09-holdout-seal/unlock_log.json`: `unlock_count` 0, `events` [], unchanged since `4791de8`.
- C1 and C2 opened nothing under `data/sealed/`; the sealed files were checked through metadata and gate results only.
- This review contains no Holdout statistic.

## 7. Limitations

- The reviewer is an AI independent-context reviewer. This is not an independent human review.
- It belongs to the same underlying model family as the implementer, was started by the implementation side, and ran
  on the same machine and environment.
- C1 did not rebuild the blocks and did not rerun `determinism` or `regression`; those results rest on the raw C0 logs.
- Statements about Owner reviews and approvals in the contract and plan could not be checked against anything outside
  the repository.
- The Holdout was checked only through metadata and the boundary checks within the scope of this review.
- The additional Development-row oracle used pyarrow in the same environment as the code under review.

## 8. Final verdict

**PASS — READY FOR C4 / FINALIZATION.**

- R01–R20: PASS.
- A = 0, B = 0, C = 3.
- C2 Owner spot-check: PASS (two-stage tests, provenance 20 + 4 = 24 with 0 audit records, `unlock_count` 0).
- No blocker for closure.

STEP 2.5 is not closed. This report is the C3 output only; the journal entry (C4), the final pre-commit check (C5),
the Owner approval (C6) and the closure commit (C7) have not taken place.
