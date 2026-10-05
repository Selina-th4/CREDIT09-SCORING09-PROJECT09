# STEP 2.7 — AI Independent-Context Review Report (reconstructed)

**Reconstruction notice:**
The original independent-review scratchpad report was lost following a machine restart after the review had completed. This report is reconstructed from the preserved independent-review result and findings recorded in the project conversation. It is not the original scratchpad artifact.

The reconstruction keeps the reviewer's verdict, findings and verification results as preserved. It adds no
finding and no claim beyond that record. Section 15 records the Owner's disposition at closure, which is not part of
the review itself.

| Item | Value |
|---|---|
| Reviewer | AI independent-context reviewer (fresh context, read-only) |
| Human-independent review | No. This is not an independent human review |
| Scope | STEP 2.7, feature-table assembly and final feature contract |
| Reviewed tree | `HEAD = origin/main = 597f7e2` with the STEP 2.7 work uncommitted (14 working-tree entries) |
| Review date | 2026-10-05, around 09:30 +0700 |
| Verdict | **PASS WITH LOW FINDINGS** — BLOCKER 0, HIGH 0, MEDIUM 0, LOW 4, OBSERVATION 4 |

## 1. Review scope

The review covered contract §A–§Q of `execution-contract-step-2-7.md` and the plan: assembly correctness, schema and
grain, the pure assembly function, the independent oracle, the feature contract, provenance, missing semantics,
ablation, the `CODE_GENDER` exclusion, determinism, regression, write scope, artifact integrity, reproducibility, the
Holdout boundary (a separate item), governance and carry-forward, the A15.2 fix and test coverage.

## 2. Read-only boundary

- Nothing in the repository was created, edited, staged, committed or deleted. `git status --porcelain
  --untracked-files=all` showed the same 14 entries at the end as at the start.
- Nothing under `data/sealed/`, `holdout_ids` or `unlock_log` was opened, read or hashed; sealed facts come only from
  recorded hashes and file metadata.
- `build`, `validate`, `determinism` and `regression` were not rerun; their logs were reviewed.
- Boundary behaviour was probed only on temporary memberships outside the repository.
- One command accidentally started an interactive Python process with no arguments; it was stopped and touched no
  file.

## 3. Test result

- Full suite: 352 passed (328 existing and 24 new).
- `tests/test_assemble.py` together with the hygiene test: 45 passed.

## 4. Development feature table integrity

- All 508 columns compared bit for bit against the seven source blocks: 0 mismatches.
- Shape 246,008 × 508. The key is `int64`, has no null, is strictly ascending and equals the Development membership.
- No schema metadata and no dictionary dtypes.

## 5. Feature contract

- `artifacts/feature_contract.json` is byte-identical to the copy inside evidence 14.
- 508 entries, each with the fourteen fields; `order` 0–507; `categories` null everywhere; one key, one label
  (`TARGET`), 506 predictors; no `CODE_GENDER`.
- Every entry equals its evidence 10–13 entry apart from `order`; the six other block key entries are kept verbatim
  in the header.

## 6. Missing semantics

Recomputed and correct: 119 raw `UNRESOLVED`, 220 `int64` `NOT_APPLICABLE`, 167 `double` `NO_SOURCE_ROWS` (the key
and the label are `NOT_APPLICABLE`).

## 7. Ablation counts

Recomputed from the entries: A 393, B 410, C 489, D 506.

## 8. Provenance

- 80 of 80 evidence 06 assessments are present, none missing or extra.
- All 176 occurrences match evidence 06 on constituent, dimension and status.
- Evidence 11's historical 18 + 4 against 20 is kept as recorded.
- 19 audit records.
- The same-person text matches DEC-050 verbatim.

## 9. A15.2 deterministic rendering

- Reverting the fix at `scripts/assemble_features.py:745` in a copy of the script makes the round-trip test fail;
  the repository file passes.
- Rendering the unchanged evidence with the old renderer reproduces exactly the recorded old report SHA-256
  `aacd8513…`. The evidence was therefore not edited to fit the report; only two policy lines moved.
- Artifact hashes: Development `d6ed122a…`, contract `7e323c5f…` and evidence `e683b818…` unchanged; only the report
  changed, `aacd8513…` → `abc7a61f…`. The sealed table's metadata is unchanged since its creation at 08:08:04, and
  `unlock_log` is unchanged. From the STEP 2.6 baseline to the final audit, the snapshots add only the two feature
  tables.

## 10. Holdout boundary

Probed on temporary memberships only:

- with the unlock log advanced past its initial state, the call is refused before any sealed read;
- a sealed block with one flipped byte is refused by its hash, not by the Parquet parser;
- an existing seal with different bytes is never replaced;
- error messages name only blocks or checks;
- the returned record holds only the six whitelisted keys.

## 11. Call graph and `assemble_sealed` access

- The only callers of `assemble_sealed` are `scripts/assemble_features.py` (real) and `tests/test_assemble.py`
  (temporary folders).
- `src/pipeline/splits.py` has 0 deleted lines: `route_rows`, `_settle_sealed`, `GATED_NAMES`, `SCAN_OWNERS` and the
  scan configuration are unchanged.
- `git diff --check` is clean; no Cf/Cc characters.

## 12. Regression classification

From the logs: implementation regression 0, governance drift 6, later-STEP scope 7, previously accepted 5;
historical determinism PASS; exactly as contract §L expects. The OD27-18 rule matches the exact finding string and
requires the real `artifacts` listing to equal the later listing; its tests tell the accepted and rejected cases
apart. Build, both validations and determinism were also reviewed from their logs.

## 13. Findings

| ID | Severity | Type | Finding |
|---|---|---|---|
| F-01 | LOW | governance | The A15.2 fix and the report re-render came after a gate failure; nothing in the repository records the Owner approving that, while plan §4 says to stop and report |
| F-02 | LOW | governance | The main-tree build ran on the script from before the fix, against contract §P. Mitigated: determinism on the final code reproduced every output byte for byte, and the final-code test run gave 352 |
| F-03 | LOW | governance | The cook authorization is not recorded in the repository: the status lines still say "awaiting" and the journal says "the plan has not started"; this repeats STEP 2.6 F-03 |
| F-04 | LOW | documentation | The `categories` policy says the vocabulary is not fitted on Development, while contract §F says "all of Development" (fold-train is part of Development); the CF-SAME-PERSON destination in the evidence omits "(PHASE 4, 11)" |
| F-05 | OBSERVATION | governance | Build and regression ran on battery, while plan §1 requires AC power |
| F-06 | OBSERVATION | documentation | Peak memory was about 10 GB against the plan's "about 1 GB" estimate, and the peak is not recorded in the repository |
| F-07 | OBSERVATION | inherited boundary design | The boundary trusts the assembly function and recorded hashes passed by its caller; only review and search keep other modules from calling it; the determinism builds place Holdout copies in temporary folders; a `ValueError` inside the boundary appears as a traceback rather than a STOP message (no data in it) |
| F-08 | OBSERVATION | test coverage | No test covers the boundary refusing a non-initial unlock log or `sealed_conflict_free` being False for `assemble_sealed`; `inputs_verified` is always True |

No finding triggers a stop condition of contract §N.

**Reviewer recommendation:** the Owner confirms F-01 and F-03 and they enter the closure record; the full test suite
is rerun right before the commit; the F-04 wording can be fixed at the STEP 2.8 contract freeze.

## 14. Limitations

- This is an AI independent-context review, not an independent human review.
- `build`, `validate`, `determinism` and `regression` were not rerun; those results rest on their logs.
- Holdout bytes, `holdout_ids` and `unlock_log` were not opened; Holdout-side statements rest on recorded hashes, file
  metadata, code reading and probes on temporary memberships.
- This document is a reconstruction (see the notice above); the original report's wording is not available.

## 15. Disposition at closure

Recorded at the STEP 2.7 closure on 2026-10-05; not part of the review.

| ID | Disposition |
|---|---|
| F-01 | Accepted as a governance and history finding. The Owner approved the root-cause fix of A15.2 after the hard stop; the closure journal entry records it |
| F-02 | Accepted as a governance and history finding; mitigated as stated |
| F-03 | Accepted as a governance and history finding; the cook authorization and the Pha 2 execution conditions are recorded in the contract, the plan and the closure journal entry |
| F-04 | DEFERRED to the STEP 2.8 contract freeze; the contract and evidence 14 are not changed in STEP 2.7 |
| F-05 to F-08 | Observations; recorded in the closure entry; they do not block the commit |

Pre-commit recheck: full suite 352 passed on the final code, artifact hashes unchanged, `unlock_count` 0. The STEP 2.7
code is committed in `80a57190081420dca6258208037ddc79fb5a84d6` ("feat: assemble feature table and contract").
