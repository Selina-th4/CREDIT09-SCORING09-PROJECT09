# STEP 3.2 Execution Plan — Model code and PHASE 3 runner (approved at AG-0: candidate r7, revision 3)

**Status:** `[APPROVED AT AG-0 — Owner, 2026-10-26 17:10 +07; OD32-1]` `[CLOSED AT AG-4 — Owner, 2026-10-29; OD32-50]`. This is plan revision 3 of candidate r7
(`step32-contract-r7/execution-plan-candidate-r7-rev3.md`, SHA-256
`1bd3ee99063bd3653508c12b636db49d9b604c52dea24df75da9e068e66396a0`), approved at AG-0 with the contract
`execution-contract-step-3-2.md`; only this title and this status paragraph differ from it. The Pha breakdown is that
of plan r3 phase 4 (`step32-plan-r3/phase-04-step32-pha-breakdown.md`), the basis decided by the Owner (DS-1 k1,
journal 2026-10-24); it binds from AG-0. The stop on S32a-1, S32a-13, S32a-16, S32a-18, S32a-22 and S32a-28 was lifted
by the Owner on 2026-10-26 at 15:58 +07. Pha 0 starts only after the AG-0 commit is pushed and the Owner has turned
the `rtk` hook off (contract, status line; OD32-13). Decision status: contract §0; blockers: contract §U.

## 1. Preconditions

As in the contract §B, items 1 to 9. Protocol version 5 is in force, OD-P3-114 to OD-P3-127 are committed, the stop of
S32a-1, S32a-13, S32a-16, S32a-18, S32a-22 and S32a-28 is lifted, the tools of the contract §F.2 are approved with
their self-test result, the question list and the result forms of `OD32-11` are fixed, the reads of the contract §F.1
and §F.2 are decided before Pha 0, and the Owner has turned the `rtk` hook off for the STEP 3.2 sessions.

## 2. Order

The re-check outside the limit ordered under OD-P3-107 item (8) (OD-P3-127; one fresh session, held after the journal
entry of the order is committed; on a MATERIAL finding the Owner decides then) → the Owner's decisions on the
findings, the lifting of the stop on S32a-1, S32a-13, S32a-16, S32a-18, S32a-22 and S32a-28 and the continuation
decision → the Owner's rerun of the self-test of the tools of the contract §F.2, written before the re-check, and
their approval (U-8) → approval and commit of protocol version 5 with OD-P3-116 to OD-P3-127, T5 check, §17 row →
AG-0, with this contract, its plan, the approval of the tools and the AG-0 rows committed on `main` → Pha 0 preflight
→ Pha 1 to Pha 6, each in the order of the Pha table, each code Pha as: code and tests written on the branch → the
Owner's commit on the branch → the implementer's copy of that commit by the path-list command (the Owner views the
name list before the first extraction only and marks the tests of U-3) → the proofs, every read of an existing file
under `src/` or `tests/` through the structure view, with the questions it cannot answer put to the Owner from the
fixed list → **the Owner accepts each proof, one line of the day's decision sheet** → tests run in the copy after the
old JUnit report is removed, their outcome shown only as the results table, for an exit code of 0 or 1 taken right
after the pytest command → the Pha gate in the day's decision sheet → AG-1 → Pha 7: the proof of the full suite →
**review of S32-p in a fresh session** → the Owner's acceptance → the full suite → the L4 impact evaluation → AG-2 →
Pha 8 review of S32-b in a fresh session → AG-3 → the Owner's merge into `main` → Pha 9: the suite on the copy of the
merge commit (M13), the closure record → AG-4 → commit proposal. When each record is written and committed: contract
§R.1.

## 3. Pha detail

| Pha | Content | Protocol sections | Gates of the contract §D | Output | Target |
|---|---|---|---|---|---|
| 0 Preflight | M1 (the protocol and §17 on `main` and on the branch head, by `git show`, against the register); `git rev-parse HEAD` on `main` recorded as the base; `git status --porcelain` on the exact files; the branch created by the Owner from the base; the reads confirmed as granted; the Owner's checks of the copy root (no enclosing git repository, no backup); the path-list command checked on the base commit, its name list viewed by the Owner before the first extraction, with the Owner's marks of the tests of U-3; the empty configuration file written; the code-unused check for `OD32-` (U-4); the check that the `rtk` hook is off: `wc -l` on two files, run as a command of its own (`[PROPOSED]`), ends with a line `total`, not `Σ` (BLOCKED and reported to the Owner otherwise; S32a-25); the `--junitxml` report checked on a synthetic test; the Owner's seal checks S-1 to S-3 (M10, first part); the `src/` names checked against the UD-23 list | §1; plan §3 rule 7 | M1; M10 | Pha 0 record in `step32-execution/` | 0.3 day |
| 1 Shared steps and one-hot branch | `pipeline_common.py`, `pipeline_onehot.py`: the DQ11 normaliser with `c_min` = 50, token-collision checks, encoder E-1, the fallback binary rule and the UD-63 cases with their neutrality checks, the missing-value rules, the S2 replacement and indicator, the S4 clip, its quantile method and the case-3 precedence; the column guard against ineligible, key, label and gender columns; the fold-train-only fitting spy over every step fitted on F; the import-origin test; tests D-T1 to D-T11 and the S2, S4, binary and UD-63 tests | §6.1–§6.7 | M2 | commit on the branch; proofs and their acceptance lines; results | 0.75 day |
| 2 WOE branch, weights, sampling | `pipeline_woe.py`; in `fold_procedure.py`: class weights from fold-train counts, sampling after the inner split; tests W-T1 to W-T13, the `__RARE__` case with `c_min` = 50, the fitting spy over the WOE binning and mapping, D-T12; the `sample_weight` and RF `max_samples` checks | §6.3, §7, §8 | M2 (D-T12); M3; M4 | as Pha 1 | 0.5 day |
| 3 Estimators and the F1 procedure | in `fold_procedure.py`: estimator construction with the fixed settings, the inner split, N_max, patience, stop confirmation, refit; seeds; tests F1-T1 to F1-T11; determinism tests | §9, §10 | M5 | as Pha 1 | 0.5 day |
| 4 Runner and artifacts | `runner.py`, `scorer.py`, `artifacts.py`: separate fit and scoring commands, the scorer's refusal, its explicit repository root and its tests on a temporary repository; one subprocess per fold-job, threads, timeout; `load_development` only; environment cleaning; structured classification; P-2 and the timing-mode storage controls; the UD-71 identifier check; manifest with the fitted-step record (CF-H-5.r4 component 2) and the per-configuration column-guard record (CF-NA component 2); A1 with the S2 indicator entry and the `SK_ID_CURR` constraint (CF-NA component 2); WOE tables (format tested, never published); no early-stopping score in outputs, logs or artifacts; the structure-view read G-1, in its module-level mode, for the import-closure proof | plan §11; §17.4, §17.6, §19.1, §19.7, §19.9, §21 | M6 | as Pha 1 | 0.8 day |
| 5 Library checks | the checks of the contract §A item 4, on synthetic data | §10.6, §11, §17.2; UD-50, UD-58, UD-60 | M7 | results recorded in the forms of the contract §A item 4, words only | 0.5 day |
| 6 S8 study | checks 1 to 6 of §17.2; the LightGBM question of §17.2; peak resident memory per fold-job on synthetic data | §17.2, §17.3, §6.5 | M8 | results recorded in the forms of the contract §A item 5 (words, band letters and letter codes); the evidence for UD-17 | 0.25 day |
| 7 Full suite and evidence | the reads of G-3 through the module-level mode of the structure view, with the questions of the contract §F.2 item 6, without the tests marked at the name-list view; the proof of the full suite, with the U-3 list; the S32-p review of that proof in a fresh session; the Owner's acceptance; the full suite and the hygiene test in the copy of the branch head, their outcomes shown only as the results table; static scan (M10, second part); the L4 impact evaluation (contract §A item 9, option A); evidence 18 and `docs/18` | plan §3 rule 5; OD-P3-3 | M12; M9; M10 | S32-p report; evidence; results | 0.55 day |
| 8 Output review | review of S32-b (the branch commit range) in a fresh session (OD-P3-107) | plan §3 rule 4 | M11 | review report outside the repository | 0.5 day |
| 9 Closure | after the Owner's merge: the copy of the merge commit compared with the branch-head copy by a command that answers only same or different, with no hash list, the node-ID set of M9 run under its accepted proof (M13); the closure record (journal entry, status lines, `OD32-n` rows, the list of copies for the Owner to delete); the Owner's seal checks at closure (M10, last part); commits approved separately; push by the Owner | plan §3 rule 6 | M13; AG-4 | closure record | 0.3 day |

The targets add up to 4.95 days, inside the 4 to 5 days accepted (DS-1 j1), and accepted as such by the Owner
(2026-10-25 19:13 +07, S32a-17 (c)); 0.05 day of slack.

## 4. Pha, files and commits

| Pha | Files created or modified (on the branch) | Commit |
|---|---|---|
| 1 | `src/models/pipeline_common.py`, `src/models/pipeline_onehot.py`; `tests/test_models_pipeline_common.py`, `tests/test_models_pipeline_onehot.py`, `tests/test_models_import_origin.py` | one, by the Owner, before the Pha 1 tests run |
| 2 | `src/models/pipeline_woe.py`, `src/models/fold_procedure.py` (weights and sampling); `tests/test_models_pipeline_woe.py`, `tests/test_models_fold_procedure.py` | one |
| 3 | `src/models/fold_procedure.py` (estimators, F1); `tests/test_models_fold_procedure.py` | one |
| 4 | `src/models/runner.py`, `src/models/scorer.py`, `src/models/artifacts.py`; `tests/test_models_runner.py` | one |
| 5 | `tests/test_models_library_checks.py` | one |
| 6 | `tests/test_models_s8_study.py` | one |
| 7 | `docs/evidence/18-phase-3-model-code/evidence.json`, `docs/18-phase-3-model-code.md` | one |

On `main`, by the Owner (contract §R.1): the AG-0 commit (this contract and plan, the DS-1 record, `OD32-1` to `OD32-11`, the approval of the tools);
one commit of `OD32-n` rows at each of AG-1, AG-2, AG-3 and AG-4; OD-P3-108 entries and amendments under OD-P3-123, each
before the step it affects; the closure record after M13. A failure is fixed in a new commit on the branch and tested
again in a new copy; the Pha is complete when the tests of its last commit pass. File names are `[PROPOSED]` until AG-0.

## 5. Effort

4.95 days from AG-0 (contract §T). Time targets are estimates, not measurements.

## 6. Risks and stop conditions

- The stop on S32a-1, S32a-13, S32a-16, S32a-18, S32a-22 and S32a-28 holds every Pha until it is lifted (contract
  U-0); the schedule moves by its length. If the re-check of r7 finds a MATERIAL finding, the Owner decides then;
  option (ii), a separate maintenance checkpoint, would be outside these 4.95 days.
- Every read of an existing file under `src/` or `tests/` goes through the structure view, which shows literals only
  as their types except the masked string arguments of the listed calls, and never a numeric character; the view is
  not widened, so a proof question it cannot answer goes to the Owner as a yes-or-no question of the fixed list
  (about 0.25 day of the Owner's time, outside the 4.95 days [I]) or the test goes to U-3.
- The inner mask M-B replaces every prefixed hexadecimal, octal or binary integer whole and removes every numeric
  character, so no output of a command that reads or runs an existing file, and no record taken from such output,
  shows a number in those forms; commands, copy folder names and the Owner's SHA-256 in a proof acceptance line are
  not such output (contract §F.2 item 4; S32a-29 (j)). The residual risks the Owner accepts are in the contract §F.2
  item 7. The result forms of the contract §A items 4 and 5 are fixed words, band letters and letter codes, written
  verbatim before AG-0.
- A library behaviour that differs from the registered one is BLOCKED by design and may slip the schedule (M7).
- Pha 4 is the largest; the subprocess and environment rules carry the five low findings of the STEP 2.9 runner (plan
  §11, items 3 and 4).
- How the tests resolve `src` under `-I` is not known; the import-origin test stops a run that would test code outside
  the copy.
- Tests that need `data/` or a forbidden read cannot run in the copy (U-3).
- A proof accepted once per run, and a new copy per fix commit, may add a day's decision sheet when a Pha needs a fix.
- A re-check round of S32-p or S32-b is not in the 4.95 days.
- Stop conditions: contract §Q.

## 7. Open points before AG-0

The blockers U-0 to U-9 of the contract §U.
