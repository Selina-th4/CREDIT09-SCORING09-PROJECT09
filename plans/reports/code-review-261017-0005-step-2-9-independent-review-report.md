# STEP 2.9 — Review R: independent closure review

**Written by** a separate read-only review session that had no access to the authoring conversation.
**Review run on** 2026-10-17, launched at 00:05 local time (the launch time given by the launching session).
**Limits of independence:** the same tooling as the authoring sessions, and the same repository. I ran no Python, no pytest and no gate. I did not access `data/`, `.venv` or the four Owner files. I changed, staged and committed nothing.

## 1. Preflight

| Item | Result |
|---|---|
| Branch | `main` |
| HEAD | `64da99c6329dc014d317451b23bd79c89163e1d8` |
| origin/main (local ref) | `64da99c6329dc014d317451b23bd79c89163e1d8`, equal to HEAD. No fetch, so the remote itself is not verified. |
| Staged files | none |
| Tracked changes | only `plans/260925-roadmap-phase-0-10/nhat-ky-thuc-thi.md`, 94 insertions: the A2 and D-70 entry and the V1 entry |
| Untracked under `scripts/`, `tests/`, `plans/` | `scripts/phase2_handoff.py`, `tests/test_phase2_handoff.py`, `execution-contract-step-2-9.md`, `execution-plan-step-2-9.md`, the P12 report, and the two Owner review reports (not read) |

SHA-256 of all nine expected files, plus the V1 log, **matched** the expected values:
- `scripts/phase2_handoff.py`
- `tests/test_phase2_handoff.py`
- `docs/evidence/16-phase-2-handoff/evidence.json`
- `docs/16-phase-2-handoff.md`
- `execution-contract-step-2-9.md`
- `execution-plan-step-2-9.md`
- the P12 report
- the journal
- `execution-plan-phase-2.md`
- the V1 log (`65021b53…3dc18`)

The review could proceed as planned.

## 2. Verdict

**ACCEPT WITH CONDITIONS.** No Critical, High or Medium finding is open under contract §N. There are six Low findings and five Info items, and the conditions on commit 1 are in F-01 and F-02.

## 3. Findings

| ID | Sev | Area | Location | Evidence | Impact | Minimum correction or Owner decision |
|---|---|---|---|---|---|---|
| F-01 | Low | R7 | Contract status line 3, §C row "Implementation", plan line 3 and line 33 | They still read "H6, H7, V1 … NOT AUTHORIZED" and "NO GATE PASSED". §S ends at D-81. The journal records H6, H7 and V1 as run under an "Owner directive of 2026-10-16". | The committed contract would contradict the V1 record. The authorization has no D-number, so it exists only as journal narrative. Syncing the status changes the hashes of two V1-listed files. The V1 entry says a later change to any listed file needs a new run. | Owner decides: (a) sync the status in commit 2 and let commit 1 carry the V1-hashed files, disclosed as stale; or (b) sync it and rerun V1. Either way, record the V1 authorization with an ID. |
| F-02 | Low | R7 | Contract §R commit 1; `COPY_EXTRA` in the script | Commit 1 lists "Script, tests, evidence 16, docs/16, contract, plan". The P12 report is in `COPY_EXTRA`, and `make_test_copy` refuses missing allowlisted files. | A clean checkout of commit 1 without P12 cannot rerun C9. P12 also records the contract and plan hashes and is updated by hash-only edits (D-58). | Decide whether P12 goes in commit 1, with its hash frozen after the final contract and plan edits. |
| F-03 | Low | R1/R2 | `gate_c8`; V1 log line 15; contract §D C8 vs §L | The log prints "PASS C8 … satisfied under the Owner-approved interpretation" and "VERDICT PASS 11 … exit 0". §D keeps C8 BLOCKED until the Owner accepts at AG-4. | D-80 and D-81(4) allow this reading: the printed status is the technical result only. A reader of the bare verdict, or of §L ("0 only when every gate is PASS") and §N ("C1–C11 are PASS"), could still take it as acceptance. The journal states the distinction correctly. | The closure record should repeat that C8 is a technical PASS awaiting AG-4. Optionally add that qualifier to the verdict line. |
| F-04 | Low | R1 | `gate_c5` (lines 767–770) | `FAIL` is chosen only if an edge is DIFFERENT, or if there are problems and no sealed edge is NOT RECORDED. | A splits-hash mismatch or a path overlap coexisting with a NOT RECORDED sealed edge would give BLOCKED, not FAIL, and exit 2 instead of 1. There is no such edge today (0 NOT RECORDED sealed edges). | Make a contradiction in `problems` a FAIL regardless of NOT RECORDED edges. |
| F-05 | Low | R2/R4 | Evidence 16 `c8.part_2_hash_chain.accepted_not_recorded`, the three edges with `acceptance`, and `docs/16` "Hash chain" | The acceptance field carries only "D-60 (n), C2-31x". | D-60's limitation (no direct pin; matching hashes are supporting evidence only) and the D-81 scope are not in the artifact. The scope is enforced only by `accepted_gap` in code. | Add one limitation sentence to the evidence and the report, or cite D-60 and D-81 in the closure record. |
| F-06 | Low | R3 | Evidence 16, `docs/16`, contract §H.2 | Neither artifact carries an incident or safety section. The contract says the incident is "recorded here and in the STEP 2.9 journal entry", and that entry does not exist yet. | Until commit 2 the repository holds the 2026-10-10 listing incident and the `.venv` record only in the contract and in earlier journal entries. | The closure journal entry must carry §H.2, the 2026-10-05 metadata record and the D-70 records, each with the three-way split. |
| I-01 | Info | R1 | `gate_c10`, `gate_c11`, `gate_c8`, `gate_c7` | C11 compares `HANDOFF_CONTRACT` with itself and does not check AG-3. C10 does not test that destinations are non-empty or check D-4 conditions (1)–(3). C8 does not test the part 4 limitation. C7 treats any `provenance` key in an ancestor as a source. | These gates cannot detect a change of signed content on their own. Today the stored-equals-fresh-build comparison and the tests catch drift, and I found no false PASS. | None required. State that these are structural checks. |
| I-02 | Info | R5 | Evidence 16 `closure_matrix` | In two-component rows (CF-H-5.r4, CF-NA, CF-SNE and others), both components carry the same row-level `basis` and `destination_recorded`. | §G.1.5 is met formally. Component-specific support appears only in the source text. | None required. |
| I-03 | Info | R1 | `dig`, `gate_c6`, `validate` | A missing input key raises `KeyError` and prints `ERROR script` with exit 1. A missing scan record in C6 gives FAIL, not BLOCKED. | This is conservative, never a false PASS. It is outside the §L vocabulary. | None required. |
| I-04 | Info | R1 | Plan F-L4; `committed_sha256`, `determinism` children | Plan F-L4 lists the cleaned Git environment as a known risk deferred under D-81. The evidence also records `environment.python` 3.12.4. | I could not verify the V1 caller environment. Evidence 16 reproduces only under the D-61 interpreter. | None required. |
| I-05 | Info | R6 | V1 journal entry | The log has no timestamps, no Owner-directive text and no environment-variable list. | Those parts of the entry rest on the author's report. | None required. |

## 4. Results

**R1 Gate logic — FINDING (Low: F-04, plus F-03 and I-01 to I-03).**
- C1 to C11 follow contract §D.
- Exit codes follow §L and D-61: any FAIL gives 1, all PASS gives 0, otherwise 2.
- D-81 holds: an accepted edge needs a consumer with no hash and a producer with a SHA-256 (`accepted_gap`). A DIFFERENT edge or a byte difference gives FAIL. A missing or failed build gives BLOCKED, and with nothing open C8 stays PENDING.
- D-72, D-73 and D-81(2) hold in `judge_repository_run`: a failure or error first, then a missing report, a wrong test set or a skipped test as BLOCKED, then a non-zero exit as FAIL.
- `judge_copy_run` handles non-zero exits, skips, the three deselected tests and tests outside the hygiene path as D-73 requires.
- `copy_result_findings` requires exactly the two expected runs, in order.
- I found no path that gives a false PASS.

**R2 C8 structure and limitation — PASS.**
- The C-2 counts in evidence 16 are 313 edges: 310 EQUAL, 0 DIFFERENT, 3 NOT RECORDED. This equals D-60.
- The three edges are exactly C2-310 to C2-312. Each has a null consumer value and a 64-hex producer value, and the producer values equal the current file hashes of evidence 09 and 14.
- The part 4 clause is verbatim in evidence 16 and in `docs/16`, matching §E.3 part 4 and D-61. The §E.6 limit sentence is also verbatim.
- The result wording equals E-5.
- Part 3 is stored as PENDING by design.
- The technical PASS is kept apart from AG-4 in the journal and in D-80/D-81. F-03 and F-05 are wording only.

**R3 Holdout boundary and incident record — PASS.**
- The script names `data/` only for `CHECKSUMS.txt` and a SHA-256 of `feature_table.parquet`, and for a `git ls-files` pathspec that excludes `data`.
- It never opens `data/sealed/`; `HOLDOUT_KEY` is used only as a key into recorded evidence.
- The test copy excludes `data/` twice, in `git ls-files` and in `copy_allowlist`. It refuses symbolic links and checks the copy's project root, `sys.path` and Git visibility before any test.
- I confirmed the D-70 source facts:
  - Seven modules have `real_seal_untouched`, and six call `sealed_file_stats` (`exists` and `stat`).
  - No test calls `sealed_dir_problems`.
  - The three repository tests use `git ls-tree` on the base commit and read four manifest paths: three `.gitkeep` files and `CHECKSUMS.txt`.
- The journal separates what is evidenced, what is reported and what is not verified. It states that `unlock_count = 0` does not show that no read took place. F-06 is the only gap.

**R4 Evidence correctness — PASS.**
- I hashed 21 of the 23 `inputs.pins`, and all matched. The two data pins, `feature_table.parquet` and `CHECKSUMS.txt`, were **not checked**.
- The stored statuses equal the build-mode derivation: C1–C7, C10 and C11 PASS, and C8 and C9 PENDING by design. V1 raised no FAIL line for evidence 16 or the report.
- `docs/16` matches evidence 16 on the 313/310/0/3 chain, the 64/72/34/5 matrix totals, the gate table, the handoff text and the ROC-AUC value 0.7772820932774078.
- The matrix component states in evidence 16 (SEMANTICALLY UNRESOLVED 58, HANDLING RESOLVED 6, DEFERRED TO LATER PHASE 3, RESOLVED 2, ACCEPTED LIMITATION 2, RECORDED_RESULT 1) equal §G.1.4 and §G.1.6 after D-63.

**R5 Closure matrix — PASS.**
- The `docs/16` table has 64 rows in the order and with the states of §G.1 (8 rows), §G.1.1 (50 rows) and §G.1.2 (6 rows). Eight rows have two components, which gives 72.
- Rows checked in depth against the contract and evidence 16, for original label, source, destination and state: CF-M-3, CF-M-4, CF-365243, CF-THRESHOLD, CF-N2, CF-SAME-PERSON, CF-DCL-2, CF-H-7.r2, CF-D6, CF-DCL-3, CF-DCL-4, CF-H-1.r3, CF-H-6.r4, CF-H-11.IDENTICAL_ROWS, CF-H-5.r4, CF-NA and CF-SNE.
- The five `not applicable` rows (PEC-B-05, PEC-B-07, PEC-B-10, PEC-D-06 and L1) each have a reason, a source and a tracking reference. None is a `cf_id` of evidence 07.
- No row is `ODR`, `UNMAPPED` or `PENDING_GATE`, and the SEMANTICALLY UNRESOLVED rows are not reported as resolved.
- I did not compare the 34 subitems one by one. Only their count and the IDs in `docs/16` and §J were checked.

**R6 V1 record — PASS.**
- The log hash matches. The journal reproduces the copy size and manifest SHA, the 822/3-deselected and 21 counts and durations, the three node IDs, HEAD, the C1–C11 PASS line, the verdict and the C8 note.
- The seven listed file hashes equal the current files.
- It states that V1 gives no Owner acceptance, authorizes no commit and closes neither STEP 2.9 nor PHASE 2.

**R7 Readiness for AG-4 — FINDING (Low: F-01, F-02, F-06).**
- Every file listed in the V1 entry is unchanged since V1.
- Commit 1 is consistent with V1 only if its content is exactly those hashed files. F-01 and F-02 are the open questions.

## 5. What was verified directly versus what rests on reasoning or reports

**Read or hashed directly:**
- All Git preflight results and the ten SHA-256 values.
- 21 of the 23 `inputs.pins` of evidence 16.
- The full script except the embedded data constants after line 1465.
- Contract §A to §E, §G.1 to §G.1.6 (partly), §H, §K to §N, and the §S rows D-60 to D-81.
- Evidence 16: the `c8`, `hash_chain` acceptance, `closure_matrix` counts and sample rows, `gates`, `handoff_contract`, `inputs` and `limitations` sections.
- All of `docs/16`.
- The V1 log and the journal from line 1861 to the end.
- The test names in `tests/test_phase2_handoff.py`.
- `splits.sealed_file_stats`, the `real_seal_untouched` fixtures, `regression.base_listing` and `regression.read_project_file`, and the manifest's data paths.

**Rests on reasoning or on reports:**
- The behaviour of the code (nothing was run).
- The A2 result (17 passed), reported and not re-verified.
- The V1 run times, the Owner directive and the caller's environment.
- The claim that nothing was read under `data/sealed/`, which is code-level reasoning only.
- The C-2 inventory behind D-60, which is a working file outside the repository.

## 6. Limits of the review

- Sections of the contract I did not read in full: §F, §G.1.7, §G.2 to §G.4, §I, §J and §O. Plan §R was not read separately.
- I did not open the test file bodies beyond names.
- I did not check `data/` pins, the 34 subitem statuses individually, or the matrix constants after line 1465.
- I did not verify the remote.
- I did not evaluate the content of the Owner decisions themselves.

## 7. Recommendation to the Owner on AG-4

Grant AG-4 for the technical results, conditional on three things before commit 1:
1. Decide F-01: whether the contract and plan status sync goes in commit 2, or in commit 1 with a new V1 run.
2. Decide F-02: whether the P12 report goes in commit 1, with its recorded hashes frozen last.
3. Record the V1 authorization with an ID.

AG-4 should state that the C8 PASS is the technical result of D-80/D-81 and that the acceptance of C8 evidence is a separate Owner act. Closure still needs AG-5 and AG-6, a fresh pre-commit test run for commit 2 (§M), and the §H.2 incident and safety records in the closure journal entry (F-06).

Unresolved questions: none beyond F-01, F-02 and F-06.
