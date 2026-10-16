# STEP 2.9 Execution Plan — PHASE 2 closure and PHASE 3 handoff

**Status:** `[CLOSURE RECORD — STRUCTURE ACCEPTED BY THE OWNER 2026-10-12 (AG-0); AG-3 DECISIONS RECORDED 2026-10-13 (D-6 TO D-25) AND 2026-10-14 (D-26 TO D-43) AND 2026-10-15 (D-44 TO D-65) AND 2026-10-16 (D-66 TO D-81) AND 2026-10-17 (D-82, D-83); FINAL AG-3 SIGN-OFF 2026-10-15 (D-59), §G AND §J ONLY; H1 TO H7 AND V1 DONE; C1–C11 PASS AT V1 ON 2026-10-16, ACCEPTED AT AG-4 WITHIN THE LIMITS OF D-83; REVIEW R WITH NO CRITICAL, HIGH OR MEDIUM FINDING OPEN; AG-4 AND AG-5 GRANTED 2026-10-17 (D-82); CODE COMMIT a506e23; CLOSURE RECORDED IN THE JOURNAL; VALIDATE --FINAL AFTER THE CLOSURE COMMIT AND ITS RECORD IN COMMIT 3 (D-83); THE PUSH, AG-6 AND THE TAG ARE THE OWNER'S; AG-1b NOT GRANTED]`.
**Contract:** [`execution-contract-step-2-9.md`](execution-contract-step-2-9.md). This plan implements the contract and
adds no rule of its own. Section letters refer to the contract; AG-n are its approval gates (§C); E-n are its open C8
decisions (§E.5); D-1 … D-5 are the Owner decisions of 2026-10-12 and D-6 … D-25 those of 2026-10-13 and D-26 … D-43 those of 2026-10-14 and D-44 … D-65 those of 2026-10-15 and D-66 … D-81 those of 2026-10-16 and D-82 and D-83 those of 2026-10-17, recorded in contract §S.

## 1. Preconditions

| Check | Expected |
|---|---|
| `HEAD` | equal to `origin/main` and to the commit named at AG-0 (`c6a793e` at drafting) |
| Working tree | the four Owner files untracked; this contract and plan uncommitted; nothing staged |
| Owner gates | decided on 2026-10-12 (contract §S): AG-0 structure, AG-1a direction of C8, AG-2 STEP 2.1–2.3, and D-1 to D-5; on 2026-10-13, D-6 to D-12 (item states with a source, components, items without a record, review findings, `not applicable` safeguards, PEC and gates, the revision pass after the independent review); D-13 to D-21 (per-ID principle, CF-H-3.r1, four citation bases, CF-M-3 and CF-M-4, group B and CF-QUESTIONS, AG-3 provenance, `not applicable` rows, CF-H-7.r2, C8 and AG-1b); D-22 to D-25 (CF-H-4.r3, r5, r6 and CF-DCL-3 as SEMANTICALLY UNRESOLVED, the other items of the matrix under their conditions, a proposed rule for items with several components, the wording of `not applicable` safeguard (2)); on 2026-10-14, D-26 to D-31 (the temporal items and CF-DCL-3 confirmed, CF-H-11.IDENTICAL_ROWS components, CF-H-5.r4 component 2, `not applicable` wording, the levels of count and state); D-32 to D-36 (the coverage rule for CF-H-11.IDENTICAL_ROWS component 1, the rename of FINAL to CLASSIFIED, CF-M-3 and CF-M-4 kept unmapped, the C10 pass criteria, no unsupported decision for the 36 IDs with an ODR component); D-37 to D-40 (the CF-N2 coverage of CF-H-11.IDENTICAL_ROWS component 1 approved, CLASSIFIED approved, no further coverage relationship, unresolved items and gate blockers preserved); D-41 to D-43 (CF-D1, CF-H-10.U4, CF-H-8.D2, CF-H-8.D3 and CF-H-8.D5 each SEMANTICALLY UNRESOLVED, by exact-ID decisions that classify a recorded state); on 2026-10-15, D-44 to D-53 (the last ODR and UNMAPPED components decided, the AG-3 principles approved, a permanent decision record), and D-54 (the read-only review findings: a PHASE 3 obligations register, supersession relations, reasons per question, a subitem schema, documentary corrections), and D-55 (PHASE 3 handoff obligations for CF-H-6.r4, CF-NA component 2, three CF-QUESTIONS subitems and F-01), and D-56 (the CF-QUESTIONS interpretation corrected for three subitems; recorded with it: the cases of F-01, the note of contract §S.1 and the scope of the AG-3 sign-off, contract §C.1), and D-57 (D-44 supersedes the D-40 statement that component 2 of CF-M-3 and CF-M-4 stays `UNMAPPED`, for those two components only), and D-58 (P12 records later hash-only updates of the contract and plan hashes; substantive changes are not exempted), and D-59 (the final AG-3 sign-off, for the content of contract §G and §J only; no gate passed, no implementation authorized), and D-60 (the NOT RECORDED edges C2-310, C2-311 and C2-312 of the read-only C-2 inventory accepted individually under contract §E.3 (b); C8 not passed), and D-61 (preflight of H and V: interpreter, §E.3 part 3, limitation statements, PENDING and exit codes, C9, script inputs), and D-62 (evidence 06 read by the script for the comparisons of contract §G.1.5 only), and D-63 (CF-H-7.r2 ACCEPTED LIMITATION, destination PHASE 4), D-64 (command line, paths, unlock-log allowlist, tests and error handling) and D-65 (C9 in a temporary copy built from a file allowlist; unlock-log symbolic-link and resolved-path checks; review fixes; DEC-052 read for C3). On 2026-10-16, D-66 (A1 no Git repository in the test copy; A2 evidence 06 read by fifteen tests inside the copy during C9; A3 three regression tests not run in C9, which cannot pass while they are not run; A4 the stale sentence of contract §J I kept as an open issue). On 2026-10-16, D-67 (evidence 06 copied byte for byte into the isolated test copy and checked by SHA-256; the selected tests read the copy only; nothing of evidence 06 printed; one verification run of the fifteen tests of D-66 A2 outside C9). On 2026-10-16, D-68 (option R1 for the three regression tests and a C9 in two parts; their run not authorized), D-69 (the CP-3e report as the source of the A2 result, 17 passed), D-70 (a journal entry on two safety findings, prepared) and D-71 (status sync; the §J I sentence on CF-H-7.r2 agrees with D-63). On 2026-10-16, D-72 (C9 part 2 run by `validate --final` and judged from the JUnit report of that run; the mode `repository-tests` and the stored record dropped). On 2026-10-16, D-73 (part 1 of C9 judged from per-run JUnit reports in a clean pytest environment; `git --no-optional-locks status`) and D-74 (option B: seven pytest configuration names checked in the repository root, the copied tree and their parent folders). On 2026-10-16, D-75 (option A: the seven pytest configuration names also checked in the `tests` folder of the repository and of the copied tree; C9 passes only with exactly the two expected copy runs in a complete part 1 result; hygiene node IDs of `tests/test_code_hygiene.py` only; the last pytest output line kept only in a recognised summary form). On 2026-10-16, D-76 (the CP-3p choices recorded: the configuration check repeated before each run of part 1, a `problems` field of another type BLOCKED, L-4 and L-6 kept, repeated node IDs in part 1 accepted, the plan comma kept). On 2026-10-16, D-77 (the stale C8 wording of the contract Open row corrected from D-2, D-60 and §E.3; C8 stays BLOCKED). On 2026-10-16, D-78 (contract §C.1 item 3 clarified following D-60; C8 stays BLOCKED). On 2026-10-16, D-79 (the C8 BLOCKED wording of contract §D and of this plan aligned with D-60, D-77 and contract §C.1; C8 stays BLOCKED). On 2026-10-16, D-80 (the C8 technical result and the Owner acceptance at AG-4 kept apart; the C8 statuses of the script: BLOCKED for missing evidence, FAIL for a contradiction). On 2026-10-16, D-81 (the D-60 acceptance narrowed to its stated scope; a real test error first in part 2 of C9; a missing build output BLOCKED in C8; the C8 cells clarified on the technical result and AG-4; F-L1 to F-L5 recorded as known risks). On 2026-10-17, D-82 (H6, H7, V1 and review R recorded; AG-4 and AG-5 granted; commit 1 `a506e23`; C8 accepted at AG-4). On 2026-10-17, D-83 (the limits of the AG-4 acceptance of C8, C10 and C11; for the closure only, `validate --final` after closure commit 2 and its journal record in commit 3). **Authorized and done:** H1 to H5 and the D-67 verification run (D-61, D-62, D-64 to D-67); H6, H7 and V1 (which includes the repository run of D-68 and D-72), review R, AG-4 with commit 1 `a506e23`, and AG-5 (D-82). **NOT GRANTED:** AG-1b (E-1 (i): no STEP 2.1 run is requested). Open (no component is `[OWNER DECISION REQUIRED]`, `UNMAPPED` or `PENDING_GATE` since D-63): one `validate --final` run after the closure commit and its record in commit 3 (D-83), the Owner push, AG-6 and the tag |
| Governance | DEC 60 · DEC-049+ 12 · `[CHƯA CHỐT]` 7 |
| Power | no heavy job is planned; no STEP 2.1 run |

## 2. Order

```
PF preflight ─► C reconciliation ─► M matrix ─► AG-3 ─► implementation authorization ─► H handoff script
   ─► V tests ─► R review ─► AG-4 ─► commit 1 ─► AG-5 ─► closure commit 2 ─► validate --final ─► commit 3 (D-83)
   ─► Owner push ─► AG-6 ─► Owner tag
```

Each arrow waits for its exit criteria; each AG is a separate Owner message. Nothing is chained in one run.

| Pha | State (synced on 2026-10-17, D-82) |
|---|---|
| PF, C, M | executed read-only; the C-2 inventory accepted with D-60 |
| AG-3 | signed on 2026-10-15 (D-59) |
| H1 to H5 | executed under D-61, D-62 and D-64 to D-67; evidence 16 and `docs/16` rebuilt at H6 |
| D-67 verification run | executed on 2026-10-16: 17 passed, as reported at CP-3e (D-69) |
| H6 | run on 2026-10-16 after its own Owner approval: `build`, exit 0 (D-82) |
| H7 | run on 2026-10-16 after its own Owner approval: `validate`, exit 2, PASS 9 and PENDING 2 (D-82) |
| V1 (with the repository run of D-68 and D-72) | run once on 2026-10-16 after its own Owner approval: `validate --final`, exit 0, C1 to C11 PASS (journal; D-82) |
| R | run on 2026-10-17: ACCEPT WITH CONDITIONS, no Critical, High or Medium finding open (D-82) |
| AG-4, commit 1 | granted on 2026-10-17; commit `a506e23` (D-82) |
| AG-5, closure commit 2 | granted on 2026-10-17 (D-82); the closure commit is the documentation package, and `validate --final` runs once after it on a clean tracked tree (D-83) |
| Commit 3 | the journal record of that run only (D-83) |
| Push, AG-6, tag | the Owner's (contract §N) |
| D1 (STEP 2.1 determinism run) | not planned |

## 3. Pha detail

### PF — Read-only preflight

| Item | Content |
|---|---|
| Goal | Confirm the starting state and contract P1–P11 without writing anything |
| May read | Git metadata; the PHASE 2 plan; contracts, plans and journal; evidence 07–15 and reports 07–15; the two fields `unlock_count` and `events` of `docs/evidence/09-holdout-seal/unlock_log.json`; script source code; `docs/quyet-dinh-da-chot.md`; `docs/00-pham-vi-du-an.md` |
| May write | nothing in the repository |
| Must not | list, open or hash anything under `data/sealed/`; open the four Owner files |
| PF-1 | `git status -sb`; `git rev-parse HEAD origin/main`; `git ls-remote origin refs/heads/main` |
| PF-2 | SHA-256 of evidence 07–15, the frozen contract, `artifacts/feature_contract.json`, `artifacts/splits.json`, the Development feature table |
| PF-3 | governance counts through the existing `governance_counts()` |
| PF-4 | not applicable: no STEP 2.1 run is planned (E-1 (i), D-1). Its questions are recorded in contract §E.4 for the case where the Owner reopens E-1 |
| PF-5 | unlock log `unlock_count` and `events` |
| PASS | every value matches contract P1–P11, or each difference is reported |
| FAIL / stop | `HEAD` moved; a pinned hash differs; governance ≠ 60 · 12 · 7; unlock count ≠ 0 |
| Rollback | nothing written |
| Gate | none |

### D1 — STEP 2.1 determinism run: NOT PLANNED

Decided on 2026-10-12 (D-1, E-1 (i)): only the existing historical evidence is used. `prepare_inputs.py determinism` is not rerun,
AG-1b stays NOT GRANTED, and no preflight, `TMPDIR` procedure or DEC-055 classification is required. The STEP 2.1 row of C8 is the
historical journal record; that record is not equivalent to a new run. If the Owner reopens E-1, contract §E.4 holds the facts read from
the source and the questions that would have to be answered first.

### C — Reconciliation of C1–C11

| Item | Content |
|---|---|
| Goal | For each gate, name the exact evidence key and set PASS, FAIL or BLOCKED on recorded evidence (contract §D) |
| May write | scratch notes outside the repository until Pha H |
| C-1 | map each gate to exact keys, for example evidence 14 `contract`, evidence 09 `membership` and `artifacts`, evidence 15 quality part `leakage` |
| C-2 | hash chain (contract §E.3 part 2): list every artifact dependency between STEPs from the recorded `inputs` of each evidence file; mark each edge EQUAL, DIFFERENT or NOT RECORDED |
| C-3 | C8 per-STEP table (contract §E.2) with provenance labels; `[EXTERNAL LOG]` rows labelled as such and never counted as archived repository evidence |
| C-4 | C6 and C7 (D-3): use the recorded scan keys, the unlock log fields and the recorded sources; no scan, render function or validator is rerun; scan results are read as the state recorded at the historical run; function names (contract §D.1) are not behaviour |
| PASS | every gate has an evidence key and a status; every C-2 edge is classified |
| FAIL / stop | a recorded value contradicts a gate; a check would need access under `data/sealed/` (the gate becomes BLOCKED) |
| Rollback | nothing written |

### M — Closure matrix

| Item | Content |
|---|---|
| Goal | The matrix of contract §G with its seven columns: item, source (file and key), original label quoted verbatim, normalized status (Owner-decided where a decision is cited, otherwise `[PROPOSED]`), explanation, destination as recorded, decision reference. §G is the single definition; this plan does not repeat the rows |
| M-1 | the 64 PHASE 1 items from evidence 07 `carry_forward.items[].cf_id`: reviewed one by one on the basis recorded in the evidence that consumed each (`carry_forward` keys of evidence 08–15 and the contract tracking tables); no bulk assignment (D-5); an item without a sufficient basis stays `[OWNER DECISION REQUIRED]` (D-8, D-12). At drafting the contract holds: §G.1.1, 50 one-component states recorded on a source; §G.1.2, six items split into components (CF-H-4.r1, CF-H-4.r2, CF-H-5.r4, CF-NA and CF-SNE with a state in each component, and CF-H-11.IDENTICAL_ROWS with a covered `RECORDED_RESULT` and a state, contract §G.1.5, D-32); §G.1.3, no item; §G.1.7, the 34 questions of CF-QUESTIONS one by one; the eight rows of the §G.1 table (RESOLVED 2, DEFERRED TO LATER PHASE 2, ACCEPTED LIMITATION 1, CF-M-3 and CF-M-4 with a state in each component 2, waiting for C5 and C6 1). IDs and components are counted apart (72 components in 64 IDs, contract §G.1.4), and unique IDs, components, component states, the aggregate state of an ID and the gate state are kept apart (contract §G.1.6). Arithmetic: 50 + 6 + 0 + 8 = 64; no ID is in two tables. The eight ⊂64 items of §G.1 are members of the 64, not additions |
| M-2 | the Owner-decided items with their recorded labels and the D-5 mappings, quoted as in §G.1 |
| M-3 | the entry-contract and review items of §G.2: the four PEC items and L1 as `not applicable` entries under D-4 and D-10, each with its reason, source basis and tracking reference, presented to the Owner as a separate list at AG-3; L4, F-01, L2, L3 and the STEP 2.5 note with their original labels, the explanatory mapping DEFERRED TO LATER PHASE (D-9) and destinations as recorded |
| M-4 | the nine plan §11 items of §G.3, each mapped to its row, a cross-reference to CF-H-4.r1 and CF-H-4.r2 (card NaN, D-10), RESOLVED within PHASE 2 (clip, apart from CF-H-6.r4), or excluded (deadline) |
| M-5 | the governance ledger of `[CHƯA CHỐT]` 2–8 (§G.4), kept apart from the carry-forward count |
| M-6 | STEP 2.1–2.3 closure rows: decided on 2026-10-12 as a prospective decision (contract §F.2), outside the five-status vocabulary |
| Counting | distinct keys; the 64 is not summed with its members; the ledger is not counted with the matrix |
| PASS | 64 PHASE 1 rows present; every row has a source, a verbatim original label and a destination; every row has a state or a `not applicable` entry that meets the four conditions of D-4 and the safeguards of D-10; no original label replaced; no state forced; no state merged |
| FAIL / stop | an item without a source; a label that is not verbatim; a `not applicable` entry without its reason or source basis |
| Open | CF-H-7.r2 is ACCEPTED LIMITATION with destination PHASE 4 since D-63 (2026-10-15); C10 stays PENDING and cannot become PASS while any component is `ODR`, `UNMAPPED` or `PENDING_GATE` (contract §D, row C10; D-35); none is `ODR` or `UNMAPPED` at drafting |
| Gate | AG-3 (signed on 2026-10-15, D-59) |

### H — Handoff script, evidence 16 and `docs/16` (after AG-0 to AG-3 and a separate implementation authorization, contract §C.1)

| Item | Content |
|---|---|
| Modes | `build` writes evidence 16 and `docs/16` at their canonical paths only, with no root or output-root option (D-64); `validate` prints one line per gate C1–C11 (PASS, FAIL, BLOCKED or PENDING) and a verdict, and reports C9 and part 3 of C8 PENDING unless they were actually run on the final tree (D-61); `validate --final` also runs the determinism builds, runs the full suite and the hygiene test inside a temporary copy built from a file allowlist (D-65) that holds no Git repository (D-66 A1) and leaves the three tests named in D-66 A3 out of the full suite, judging each of those two runs from its own JUnit report in a clean pytest environment (D-73), then runs those three tests on their own in the repository and judges each one from the JUnit report of that run (D-68, D-72), and evaluates part 3 of C8 and C9 from those runs (D-64); C9 is PASS only when both parts pass on one unchanged HEAD and tracked state (D-72); `determinism` builds twice in temporary folders that the script creates and manages (`PYTHONHASHSEED` 0 and 1) and compares both builds byte for byte with each other and with the canonical evidence 16 and `docs/16` written by `build` (contract §E.3 part 3, D-61); it tests the handoff package only |
| Inputs | evidence 07–15 pinned by SHA-256; evidence 06 (`docs/evidence/06-leakage-evidence/evidence.json`), read only for the comparisons of contract §G.1.5, keeping only `summary_id`, `phase2_question`, `status_profile` and `uniform_status` of `candidate_summaries[]`, its SHA-256 equal to the evidence 07 pin or the run stops (D-62); the frozen contract; the Development feature table SHA-256; `artifacts/splits.json`; the two unlock-log fields, read only at the allowlisted path (D-64), from a regular file reached through no symbolic link whose resolved path equals that path (D-65); the governance counts from `docs/quyet-dinh-da-chot.md` and `docs/00-pham-vi-du-an.md`; `data/raw/CHECKSUMS.txt` for the C-2 edges only, no raw dataset read or hashed; the journal, read only to quote the records of acceptance predicate (a) with their line numbers and not pinned as a whole file; no contract of an earlier STEP without a separate Owner decision (D-61); the closure matrix and the Owner decisions as constants in the script; the baseline ROC-AUC is read from `threshold.baseline_observation.mean_5fold_development_roc_auc` of the threshold evidence, never typed |
| Outputs | `docs/evidence/16-phase-2-handoff/evidence.json`; `docs/16-phase-2-handoff.md` |
| Validation behaviour | recompute every NEW and DERIVED value; compare every REUSED value with its pinned source; recheck source hashes at the end; report every C-2 edge; record each of the 64 items with its components and a derived `row_class` as in contract §G.1.5 (`[APPROVED, D-52; AG-3 SIGNED, D-59]`) and check that the class totals add up to 64; CLASSIFIED means only that the aggregate class can be derived, never "resolved", and the gate state of C10 is not derived from the class (contract §G.1.6); the CF-QUESTIONS component carries its 34 questions as subitems with the fields and checks of contract §G.1.5 (D-54), and the count stays 72 components; a `RECORDED_RESULT` component counts as covered only under the registered relationship of contract §G.1.5 (D-32); evidence 16 holds verbatim the clause of contract §E.3 part 4 and the limit sentence of contract §E.6 row 6, and records no result of its own determinism comparison and no run-specific test result (D-61) |
| Failure semantics | a missing source or key, a hash mismatch, an `[EXTERNAL LOG]` value offered as repository evidence, a label that is not verbatim, a row still marked `[OWNER DECISION REQUIRED]`, a `not applicable` entry without its reason or source basis, any `not applicable` entry for a `cf_id` of evidence 07, row totals that do not reconcile to 64 (contract §G.1.4, §G.1.5), a record whose `row_class` differs from the derived class, a `RECORDED_RESULT` component without a registered coverage relationship (NOT_DERIVABLE), a count other than 64 unique IDs and 72 components, or a check needing sealed access is FAIL or BLOCKED with its reason, never PASS; PENDING is never counted as PASS; exit 1 when any gate is FAIL, 0 only when every gate is PASS, 2 otherwise (contract §L, D-61) |
| Must not | fit or train; touch `data/sealed/`; write outside contract §P; edit a closed artifact; commit, tag or push |
| Tests (`tests/test_phase2_handoff.py`) | each gate on a temporary copy of the evidence with one value broken; missing key and hash mismatch; BLOCKED never reported as PASS; a `not applicable` entry without a reason or source fails; a `not applicable` entry for a `cf_id` of evidence 07 fails; the row totals reconcile to 64; a record whose `row_class` differs from the derived class fails; a `RECORDED_RESULT` component without a registered coverage relationship gives NOT_DERIVABLE and blocks C10; CF-QUESTIONS has exactly 34 subitems whose IDs, texts, source statuses and group memberships equal evidence 07, 06 and 15, and the JSON round trip loses no field; split components (two states, or a state and `ODR`) and an unmapped component are represented as in contract §G.1.5; render determinism; no reachable fit or `data/sealed` path in the script; fixed inputs only, never the live repository state |
| PASS | `validate` verdict PASS, or BLOCKED only on gates the Owner accepts as open |
| Rollback | the two outputs are new files; deleting them restores the earlier state before commit 1 |

### V — Tests (after AG-0)

| Item | Content |
|---|---|
| Interpreter | `$PY`: the Python 3.12.4 virtualenv created outside the repository on 2026-10-15 with only the dependencies of `requirements.txt` (D-61); commands run with `PYTHONDONTWRITEBYTECODE=1` |
| Commands | `$PY scripts/phase2_handoff.py build`; `… validate`; `… determinism`; `… validate --final`, which runs the determinism builds, and the full suite and `tests/test_code_hygiene.py` inside a temporary copy (D-65), as child processes and is the run from which C9 is evaluated (D-64); `git diff --check`; Cf/Cc scan of changed text files; exit code, count and duration of the two test runs recorded in the journal (contract §M, D-61, D-64). The copy holds only the tracked files outside `data/` and a fixed list of files, contains no sealed file and is compared with the repository by a SHA-256 manifest before and after the runs, so the existing fixtures that stat sealed paths resolve them inside the copy, where they do not exist; no test of a closed STEP is changed; the copy holds no Git repository and none is visible from it (D-66 A1); fifteen tests read evidence 06 inside the copy (D-66 A2); the full-suite run deselects the three tests of `tests/test_regression.py` named in D-66 A3, and a run whose recognised summary line does not report three deselected tests is BLOCKED (D-73, D-75); each run in the copy writes its own JUnit report beside the copied tree and is judged from it: no readable report, no executed test, a skipped test, a test left out reported by the full suite or a hygiene test whose node ID is not `tests/test_code_hygiene.py` followed by a test name is BLOCKED, and a failure, an error or a non-zero exit is FAIL (D-73, D-75); C9 passes only with exactly these two runs, the full suite then the hygiene run, in a part 1 result that holds all its fields (D-75); the last output line of a run is kept, printed or shown only when it fully matches a pytest summary form, and is replaced by a neutral text otherwise (D-75); `… validate --final` then runs those three tests on their own in the repository with `python -m pytest -q -p no:cacheprovider`, a JUnit report in a temporary folder of the script, no inherited `GIT_*`, `PYTHONPATH` or `PYTEST_PLUGINS`, `PYTHONDONTWRITEBYTECODE=1` and an empty `PYTEST_ADDOPTS`, after checking that the interpreter lies outside the repository, that the repository is the Git top folder, that the tracked files equal HEAD, that no pytest configuration file named `pytest.toml`, `.pytest.toml`, `pytest.ini`, `.pytest.ini`, `pyproject.toml`, `tox.ini` or `setup.cfg` exists in the repository root, a parent folder or the `tests` folder of the repository, and that neither `conftest.py` nor `tests/conftest.py` exists (D-74, D-75), the same check applying to the copied tree, its parent folders and its `tests` folder before part 1 runs and again just before each of its two runs (D-76); no result file is written or read (D-72); after the V1 approval, which states the R1 scope, `validate --final` runs on a tree whose tracked files equal HEAD, and the exit code, count, duration and outcome of each test of both parts are recorded in the journal at closure (D-64 (1)); the processes of the copy get no inherited variable that names the repository and no `PYTHONPATH` or `PYTEST_PLUGINS`, with an empty `PYTEST_ADDOPTS` (D-73), the interpreter lies outside it and the `sys.path` of the copy holds no entry inside it, and a run whose arguments would include a test left out is refused (D-66 A3, D-67); C9 runs only under a separate Owner authorization |
| Historical validators | not rerun (contract §M) |
| PASS | the commands exit as contract §L allows; full suite and hygiene pass |
| Stop | any failure, before any commit |

### R — Independent review

One read-only review in a fresh context, limited to material risks: gate logic, the C8 structure and its stated
limitation, the Holdout boundary and the incident record, evidence correctness and the closure matrix. The report is
written under `plans/reports/` with the existing naming convention and states who wrote it and when the review ran.
Gate: AG-4.

### Commits, closure and tag

| Step | Content | Gate |
|---|---|---|
| Commit 1 | contract §R row 1, staged path by path, after the full suite and hygiene | AG-4 |
| Closure commit 2 | journal entry (with the incident record of contract §H.2 and the Owner decisions), review report, contract and plan status | AG-5 |
| Commit 3 | the journal record of the `validate --final` run made after closure commit 2, an append only, with no code, test, configuration, contract, plan or P12 change (D-83) | after that run |
| Push | by the Owner | — |
| Tag | `phase2-closed` on the closure commit, created by the Owner after verifying remote `main`; under D-83 the Owner names that commit at AG-6 | AG-6 |

## 4. Evidence and report paths

| Path | Role |
|---|---|
| `docs/evidence/16-phase-2-handoff/evidence.json` | new; gates, closure matrix, hash chain, C8 record, handoff contract |
| `docs/16-phase-2-handoff.md` | new; rendered from evidence 16 only |
| `docs/evidence/07-phase-1-handoff/evidence.json` | read; 64 PHASE 1 items |
| `docs/evidence/08-input-staging/` to `docs/evidence/15-quality-leakage-audit/` | read; pinned by SHA-256 |
| `docs/evidence/15-quality-leakage-audit/feature_contract.json` | read; frozen contract |
| `docs/evidence/09-holdout-seal/unlock_log.json` | read; `unlock_count` and `events` only |

## 5. Gate matrix (summary of contract §D)

| Gate | Evidence route | Status at drafting |
|---|---|---|
| C1 | evidence 14, 10–13, frozen contract | PENDING |
| C2 | evidence 09, 11–14 recorded counts | PENDING; BLOCKED if a live Holdout read were needed |
| C3 | frozen contract, evidence 14 | PENDING |
| C4 | evidence 15 quality part, evidence 10–13 | PENDING |
| C5 | recorded hashes in evidence 09–14 | PENDING; BLOCKED if the records are insufficient |
| C6 | unlock log; recorded scan keys (historical results, no rerun, D-3) | PENDING |
| C7 | evidence and reports 08–16 (no earlier report re-rendered; `docs/16` from evidence 16, D-3) | PENDING |
| C8 | contract §E | **BLOCKED** until predicate (a), parts 3 and 4 of contract §E.3 and the C-2 result recorded in evidence 16 are met (D-60, D-77, contract §C.1) and the Owner has accepted that evidence at AG-4 (contract §E.3), a governance step separate from the technical result; the status that `validate` prints is that technical result only: it grants no Owner acceptance, authorizes no commit and closes nothing, and closing STEP 2.9 and PHASE 2 needs AG-5, AG-6 and the conditions of contract §N; a build that fails or leaves a compared output missing is BLOCKED, as no byte comparison can be made; C2-310 to C2-312 are accepted individually by D-60, only while the consumer records no hash and the committed producer file has one, and any other NOT RECORDED edge needs its own Owner decision; a C-2 inventory and two build outputs alone do not make C8 PASS or authorize closure, and the two handoff-package builds are not a rebuild of the whole pipeline; the interpretation was chosen on 2026-10-12 (D-2) and AG-1b is not granted; Owner approval of the interpretation is not a PASS |
| C9 | full suite and hygiene in a temporary copy (D-65, D-66 A1, A2, D-73); three tests run on their own in the repository by `validate --final` (D-68, D-72, D-74, D-75) | PENDING; PASS only when both parts pass on one unchanged tree, each pytest run judged from its own JUnit report and part 1 holding exactly its two expected runs (D-72, D-73, D-75); otherwise FAIL or BLOCKED |
| C10 | closure matrix; DEC-060 | PENDING; C10 cannot become PASS while any component is `ODR`, `UNMAPPED` or `PENDING_GATE` (at drafting: no ODR or UNMAPPED component; CF-H-7.r2 is PENDING_GATE and waits for C5 and C6), a classification conflict remains, or a `not applicable` entry lacks its reason or source; the six requirements are in contract §D, row C10 (D-35) |
| C11 | contract §J | PENDING; §J signed off at AG-3 (D-52, D-59); evidence 16 not written |

## 6. Carry-forward matrix

The matrix is defined once, in contract §G, with seven columns (item, source, original label verbatim, normalized status
(Owner-decided where a decision is cited, otherwise `[PROPOSED]`), explanation, destination as recorded, decision reference). This plan keeps no second copy of the rows, so
the two documents cannot diverge. The `not applicable` clause is the Owner-approved interpretation D-4 with the safeguards of D-10 (contract §G); it is not wording of
the PHASE 2 plan.

| Contract section | Rows |
|---|---|
| §G.1 | the 64 PHASE 1 items; CF-M-3, CF-M-4, CF-365243, CF-THRESHOLD, CF-N2, CF-SAME-PERSON, CF-DCL-2, CF-H-7.r2 as members of the 64; §G.1.1 states on a source; §G.1.2 items split into components; §G.1.3 items that stay `[OWNER DECISION REQUIRED]`; §G.1.4 reconciliation; §G.1.5 representation in evidence 16 `[APPROVED, D-52; AG-3 SIGNED, D-59]` |
| §G.2 | PEC-B-05, PEC-B-07, PEC-B-10, PEC-D-06 and L1 (`not applicable`); L4, F-01, L2, L3 and the STEP 2.5 note (DEFERRED TO LATER PHASE as an explanation; L2 and L3: "Later maintenance checkpoint; exact STEP to be assigned by the Owner") |
| §G.3 | the nine open items of PHASE 2 plan §11 |
| §G.4 | governance ledger, `[CHƯA CHỐT]` 2–8, apart from the carry-forward count |
| §J I | the PHASE 3 open-obligations register (D-54, D-55, D-56): work obligations (CF-H-6.r4, CF-NA component 2, the three CF-QUESTIONS subitems H-12.CS-03.AVAILABILITY, H-12.CS-06.OUTCOME and H-12.CS-13.AVAILABILITY as a documentary clarification of the scope and limits of their historical statuses, F-01 with its three cases) and deferred items with work (CF-H-5.r4 component 2, CF-365243, the STEP 2.5 note, L4), each with its condition and completion criterion; open questions without a work item, completed decisions and other deferred items are listed apart; no row changes a state |

## 7. Risks

| Risk | Mitigation |
|---|---|
| C8 cannot be satisfied with the approved evidence | C8 stays BLOCKED and PHASE 2 does not close; the gap is reported |
| Reopening E-1 would allow a STEP 2.1 run that leaves raw-derived copies behind | not applicable while E-1 (i) stands; contract §E.4 holds the facts and questions; nothing runs without AG-1b |
| `[EXTERNAL LOG]` results mistaken for archived evidence | labelled everywhere; the script fails a REUSED value without a repository source |
| Sealed access through an existing script | no historical validator, scan, render function or determinism mode is rerun (D-1, D-3); the handoff script has no sealed path |
| Tests depending on the live repository state | fixed inputs in every new test |
| Closure matrix too large to check by eye | built by the script from evidence 07; checked by count (64) and by source key |
| Deadline (STEP 2.9 target ~2026-10-16; project ~2026-12-27) | one Owner review cycle for wording; review limited to material risks; any slip reported with its cause |
| F-L1 (CP-3ab, deferred under D-81): `child_env` drops only `GIT_*`, `PYTHONPATH` and `PYTEST_PLUGINS` and empties `PYTEST_ADDOPTS`; other variables that change Python or pytest, such as `PYTEST_DISABLE_PLUGIN_AUTOLOAD`, `PYTHONSTARTUP`, `PYTHONHOME` or `PYTEST_DEBUG`, still reach the child processes; a run under one of them can behave differently; the reviewer expected a wrong FAIL or BLOCKED rather than a false PASS, which no run has checked | deferred because D-73 fixed the list of variables and the runs are started from a plain shell; revisit before V1 if the run is started by a tool or a shell that sets such a variable, or if a C9 result cannot be explained |
| F-L2 (CP-3ab, deferred under D-81): `gate_c8` tells a DIFFERENT edge from a gap by the text of the chain problem (`: DIFFERENT`); a change of that text would turn a FAIL into a BLOCKED | deferred because the text and its check sit in one module and the tests use the real `chain_problems`; revisit whenever the problem text or the edge model changes |
| F-L3 (CP-3ab, deferred under D-81): `junit_cases` builds a node ID from the JUnit class name, which is wrong for a test inside a class (`tests/test_x/Class.py::name`); a hygiene test in a class would be judged outside its file (BLOCKED), and a left-out test in a class would not be recognised | deferred because `tests/test_code_hygiene.py` and `tests/test_regression.py` hold no class today; revisit before a class is added to either file |
| F-L4 (CP-3ab, deferred under D-81): `committed_sha256` (`git show`) and the build children of `determinism` do not use the cleaned Git environment; a caller's `GIT_DIR` or `GIT_INDEX_FILE` could make the producer hashes or the builds read another repository; the expected effect is a wrong FAIL or BLOCKED | deferred because the runs are started from a plain shell without Git variables; revisit if V1 is started from a Git hook or a tool that sets `GIT_*` variables |
| F-L5 (CP-3ab, deferred under D-81): the tree checks of C9 compare only HEAD and a clean flag of the tracked files; a file that a run creates outside the copy manifest of part 1 and the hashes of `tests/test_regression.py` and `tests/test_bureau.py` of part 2 is not detected, and the untracked script and its tests are outside the clean flag | deferred because the runs write only to temporary folders by design and the script and its tests become tracked with the code commit of AG-4; revisit if a run is suspected of writing into the repository, and before the closure commit |
| F-04 (review R, deferred under D-82): `gate_c5` gives FAIL only for a DIFFERENT sealed or membership edge, or for problems when no such edge is NOT RECORDED; a splits-hash mismatch or a path overlap together with a NOT RECORDED sealed edge would be BLOCKED, exit 2, instead of FAIL, exit 1 | deferred because the 61 sealed-block and membership edges of the hash chain are all EQUAL (evidence 16) and a change to the script would need a new V1; revisit if such an edge becomes NOT RECORDED or before any change to `gate_c5` |

## 8. Stop conditions and rollback

As contract §Q. Every Pha H output is a new file; before commit 1, deleting them restores the earlier state. No step
of this plan writes to an existing tracked file other than the contract, the plan and, at closure, the journal.

## 9. Open points

Open: one `validate --final` run after the closure commit and its journal record in commit 3 (D-83); the Owner push, AG-6 and the tag `phase2-closed` (contract §N). AG-1b is NOT GRANTED and would need E-1 to be reopened. Deferred limits: a pin of the content of the three regression tests, deferred on 2026-10-16, and the known risks of §7. Decided on 2026-10-16 (D-67): the byte copy of evidence 06 into the test copy, which D-66 left open, and one verification run of the fifteen tests of D-66 A2 outside C9. Decided on 2026-10-16 (D-68 to D-71): option R1 and a C9 in two parts; the A2 result as reported at CP-3e; the journal entry on two safety findings; the status sync and the §J I wording. Decided on 2026-10-16 (D-72): C9 part 2 run by `validate --final` and judged from the JUnit report of its own run; the mode `repository-tests` and the stored record dropped. Decided on 2026-10-16 (D-73, D-74): per-run JUnit evidence and a clean pytest environment for part 1 of C9, `git --no-optional-locks status`, and the seven pytest configuration names checked in the repository root, the copied tree and their parent folders. Decided on 2026-10-16 (D-75): the seven pytest configuration names also checked in the `tests` folder of the repository and of the copied tree (option A), and three C9 safeguards: exactly the two expected copy runs in a complete result, hygiene node IDs of `tests/test_code_hygiene.py` only, and the last pytest output line kept only in a recognised summary form. Decided on 2026-10-16 (D-76): the CP-3p choices recorded, namely the configuration check repeated just before each run of part 1, a `problems` field of another type BLOCKED, L-4 and L-6 kept as they are, repeated node IDs in part 1 accepted and the plan comma kept; the remaining race window and the deferred pin stay open limits. Decided on 2026-10-16 (D-77): the C8 wording of the contract Open row corrected from D-2, D-60 and §E.3; C8 stays BLOCKED. Decided on 2026-10-16 (D-78): contract §C.1 item 3 clarified following D-60; C8 stays BLOCKED. Decided on 2026-10-16 (D-79): the C8 BLOCKED wording of contract §D and of this plan aligned with D-60, D-77 and contract §C.1, after the CP-3x-R review; C8 stays BLOCKED. Decided on 2026-10-16 (D-80): the C8 technical result and the Owner acceptance at AG-4 kept apart in contract §D and in this plan, and the C8 statuses of the script aligned with contract §L and §E.3, after the CP-3z review; C8 stays BLOCKED. Decided on 2026-10-16 (D-81): the D-60 acceptance narrowed to its stated scope, a real test error first in part 2 of C9, a missing build output BLOCKED in C8, the C8 cells clarified on the technical result and AG-4, and F-L1 to F-L5 recorded in §7, after the CP-3ab review; C8 stays BLOCKED. Decided on 2026-10-17 (D-82): H6, H7, V1 and review R recorded, the conditions of review R answered, AG-4 granted with commit 1 `a506e23` and the Owner acceptance of the C8 evidence, AG-5 granted, and the status of the contract, this plan and P12 synced. Decided on 2026-10-17 (D-83): the AG-4 acceptance of C8, C10 and C11 given within stated limits (the 58 SEMANTICALLY UNRESOLVED components stay open), and, for the STEP 2.9 closure only, an exception to contract §M and §R: `validate --final` after closure commit 2 on a clean tracked tree, and its record appended to the journal in commit 3, which holds nothing else.

**Work item RT-1 — the three regression tests left out of C9 (D-66 A3). Design only, not applied; any change to `src/`, a closed-STEP test or an assertion needs a separate Owner approval.**

Not pursued: on 2026-10-16, D-68 chose option R1 instead; this design is kept as a record.

- Tests: `test_real_manifest_covers_the_full_immutable_set`, `test_a_changed_non_governance_file_breaks_the_real_manifest_check` and `test_ignoring_the_governance_files_keeps_every_other_baseline_check` of `tests/test_regression.py`. Together they prove that (1) the 105 paths and base blob SHA-1 values of the manifest of evidence 11 equal the tree of the base commit `6682940649df1ceaccb884ccaa09d5c517560e57` under the roots `data`, `docs`, `plans`, `scripts`, `src` and `tests`; (2) each current file matches its pinned SHA-256 and its classification; (3) only the accepted governance delta and the recorded causes of the earlier baseline differ.
- Why they cannot run in the copy: part (1) needs the base commit, which only the object database of the repository holds (`base_listing` of `src/pipeline/regression.py`); `manifest_problems` also reads the four tracked files under `data/` (`data/interim/.gitkeep`, `data/processed/.gitkeep`, `data/raw/.gitkeep` and `data/raw/CHECKSUMS.txt`), which D-65 keeps out of the copy.
- Proposed direction (option R4): (a) a pinned record of the base listing, generated once by an Owner-authorized, read-only `git ls-tree -r` of the base commit over the six roots in the repository, committed with its SHA-256; the generation needs an Owner decision because it lists the `data` root of that commit, which the manifest shows as four non-sealed entries; (b) `base_listing` gains a second source, the pinned record, used only when Git history is not available and verified against its pin before use; the live Git listing stays the default; (c) the four tracked files under `data/` are added to the allowlist of the copy by explicit path, with no traversal of `data/`, which changes D-65; (d) the three tests and their assertions stay as they are; if the source cannot be chosen without a test change, that change is proposed separately.
- Effect on what the tests prove: with the record, part (1) proves that the manifest equals a pinned record of the base commit, not the live history; parts (2) and (3) are unchanged.
- Evidence required: the generation command, the commit and the SHA-256 of the record, in the journal; the path set of the record equal to the 105 manifest paths; for the 90 unchanged files, the blob SHA-1 of the current content equal to the record, which needs no Git; one Owner-authorized live run showing that the record equals the live listing; Owner approval of the pin.
- How regression validity is kept: the live-Git source is not removed; the same `manifest_problems` code compares both sources; any difference from the pin fails; the tests are not counted as passed before this work item is decided, implemented and run.
- Options kept for the Owner and refused for now (D-66 A3): R1, the three tests run in the repository; R2, the shared Git clone.

Decided on 2026-10-15 (D-59): the final AG-3 sign-off for the content of contract §G and §J only, including the representation of contract §G.1.5 (its coverage rule and the name CLASSIFIED approved by D-37 and D-38; no other coverage relationship, D-39) and the five `not applicable` rows of contract §G.2 as a separate list; it passes no gate, authorizes no implementation and closes nothing (contract §C.1).

Not open: the permanent decision record (contract P12) exists at `plans/reports/owner-decisions-261015-1514-step-2-9-ag-3-decision-packet-report.md` (D-53, D-54). It is kept consistent with the final contract and plan and is updated in place whenever an authorized documentation decision changes the approved packet; no further permanent artifact is required for the earlier question whether one should be added (recorded with D-57).

Decided on 2026-10-12 (contract §S): AG-0 (structure), AG-1a (direction of C8), AG-2 (STEP 2.1–2.3 closed, prospective), D-1 (E-1 (i): no STEP
2.1 run), D-2 (E-4 (a), E-5 (a); C8 BLOCKED), D-3 (C6 and C7 on historical evidence), D-4 (the `not applicable` clause), D-5 (the AG-3 items). Decided on 2026-10-13: D-6 to D-25, on 2026-10-14: D-26 to D-43, and on 2026-10-15: D-44 to D-65, and on 2026-10-16: D-66 to D-81, and on 2026-10-17: D-82 and D-83 (contract §S); OD-A is decided by D-9.
