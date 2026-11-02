# S33-c — initial independent review of the STEP 3.3 Pha 1 code (draft 01)

**Status:** draft 01, written on 2026-11-02 (`date` before the write: 02:47:53 +07) by the review session of S33-c
and S33-p (manual mode), turn 1, under the Owner's kickoff message of 02:09 +07 (§1 of
`review-s33c-s33p-kickoff-prompt-draft-02.md`, SHA-256 `5db1f210be084373981008dbcadfa7902c4443e2f7ad89ba875fcadca69e71fe`)
and the Owner's answer of this turn "Viết tiếp báo cáo" to the stop of §6. This is the initial independent review of
the subject S33-c under OD-P3-107 item (1), OD-P3-135 item (2) and OD-P3-136 (one fresh session with S33-p, each
subject with its own findings, IDs, rounds and limits). The reviewer classifies and marks; no finding is closed,
resolved or downgraded here. Not a decision.

## 1. Subject and integrity

- Range on the branch `step-3-3-timing`, base `924bf8ba582a9ef7c74fcef46c464734274778f7`: C-1
  `1ff58f5c2ac4b30432fdbe1b7c86ffabf2985ab3`, C-2 `a361865678dd10897160fc42a720dfde51d0ad8c`, C-3
  `fe9459b87d55c1e23fb6b47baee777e733f9fd64`, C-4 `80554763335bca4677ddeb9c6f9ee170eb62ed23`
  (`git log --oneline` of the range: these four, exit 0).
- `git diff --name-status` base..C-4: exactly the ten files of item A.1 (M `artifacts.py`, `fold_procedure.py`,
  `runner.py`, `scorer.py`; A `run_report.py` and the five new test files), exit 0. No file outside the list.
- Every file of items A.1, A.3 and C, written by `git show <commit>:<file>` or `git show main:<file>` into the
  session's temporary folder, and every file of items A.2 and B, hashed with `shasum -a 256`: each equal to the list
  of the kickoff prompt (§7).
- Hook check: the bare `wc -l` on the PHASE 3 plan and protocol ended with `2238 total`; no `Σ`.

## 2. Method

Read: the STEP 3.3 contract in full; plan §3, §11, §16 rows OD-P3-104, OD-P3-107, OD-P3-128, OD-P3-131 to OD-P3-136,
§17; protocol §4, §5 (and §5.2), §6.2, §6.4, §9.6, §10.3, §10.5, §10.6, §12, §17, §19, §21, §22; the STEP 3.2
contract rows OD32-31, OD32-38, OD32-44, OD32-50; the STEP 3.3 plan. Code at C-4: `runner.py` and `run_report.py` in
full; `fold_procedure.py`, `artifacts.py` and `scorer.py` through their diff from the base and the parts named below;
the five new test files in full; the context files of A.3 only by `grep -F` where named. The Pha 1 record §1 to §11
(not its appendices), the copy-04 proof lines 1 to 120, the day's sheets of item B. No test, no code of the
repository, of the drafts folder or of a library was run; no evidence folder, data or artifacts path was opened.

## 3. Findings

Classification under OD-P3-107 item (5); "rule-4" marks a finding under item (4). Line numbers are those of the files
at C-4.

### S33c-1 — MATERIAL; not rule-4

**The outcome of the identifier check is neither recorded in the run manifest nor printed by the report tool.**

- Where: `src/models/runner.py:406-448` (`load_development_rows`), `:1373-1375` (`launch_timing_stage`),
  `:1535-1537` (`launch_u_scoring`), `:1158-1182` (manifest fields), `:1310-1322` (`_fit_inputs`);
  `src/models/run_report.py:213-222` (`_header`), `:225-248`, `:255-283`, `:325-350`.
- Evidence: contract §F.4, row "Identifier check" (contract line 424): "... recorded as equal or different, never with
  a count; the report tool prints equal or different only". The manifest records the inputs (the pinned hash, its
  source key and file SHA-256, the split-file pin) but no field with the outcome of
  `check_development_identifier_hash` or of the split-file comparison; `DevelopmentLoad.split_file_sha256` is not
  written. A failed check returns BLOCKED before `run_fold_jobs`, so no run directory and no manifest exist; the only
  trace is the console line `BLOCKED: <reasons>`. None of the four reports holds an identifier-check line; "equal" can
  only be inferred from the existence of a manifest.
- Why MATERIAL: a requirement of the contract is not met (item (4), contract violation); it removes the record that
  S33-b reviews (contract §H item 2, "the identifier checks") and that the closure statement of §G relies on. Not
  rule-4: the check itself fails closed before any fold-job (`runner.py:431-440`; tests
  `test_rows_whose_identifiers_differ_from_the_pinned_hash_are_refused`,
  `test_rows_with_a_repeated_identifier_are_refused_before_hashing`); what is missing is its record, not the control.
- Remedy: write the outcomes into the manifest of a loaded run (for example `identifier_check: "equal"`,
  `split_file_check: "equal"`); fix in P-TR how a `BLOCKED:` load is recorded (the Owner's line in the day's sheet),
  or write a minimal record for it; print "identifier check: equal" or "different" and the split-file outcome in the
  gate report, the report after stage 2 and the U scoring report; tests. A fix commit, a new copy, a new proof
  (contract §E, §R).

### S33c-2 — MATERIAL; not rule-4

**O-3 records a null for every XGBoost value that U takes from the library.**

- Where: `src/models/fold_procedure.py:66-71` (`U_LIBRARY_PARAMETERS`), `:315-332` (`u_library_defaults`; its
  docstring, line 318: "A value the XGBoost wrapper leaves unset is None"); `src/models/runner.py:723-724`,
  `:1169-1173`; `tests/test_models_estimator_settings.py:215-224`.
- Evidence: protocol §5.2 (protocol lines 133-136): "The library default values U uses are read from the fitted
  estimators and recorded in the run manifest; the drafts state the booster default learning rates as 0.3 for XGBoost
  and 0.1 for LightGBM, not checked in STEP 3.0"; §21.4 (line 1229): the manifest lists "the library default values
  that U uses (§5.2)"; contract §A item 1.6: "O-3, the library defaults of U in the run manifest (§21.4)". The
  function reads `get_params()` of the unfitted estimator that U builds (`runner.py:724` calls it before any fit).
  The XGBoost wrapper leaves `max_depth`, `min_child_weight`, `subsample`, `colsample_bytree` and `learning_rate`
  unset, so all five are recorded as null; the test compares the result with `XGBClassifier().get_params()` and so
  pins the nulls instead of a value. For LR, the forest and LightGBM the wrapper holds explicit values, which equal
  those of the fitted estimator.
- Why MATERIAL: a protocol and contract requirement is not met for one of the five models; the learning-rate
  exception of U (§5.2, §10.7; CMP-04 and CMP-05) stays without its recorded value for XGBoost. Not rule-4: the fit
  is unchanged and the library versions are recorded (`library_versions`), so the run stays reproducible; what is
  missing is the record of the value.
- Remedy: read the values from the fitted XGBoost booster in the child after the fit (its configuration, for example
  `get_booster().save_config()`), or resolve them from the pinned library with their source, and record values, never
  nulls; read the others after the fit too if §5.2 is to hold literally; a test on a fitted estimator that fails on a
  null.

### S33c-3 — MATERIAL; not rule-4

**The budget proposal leaves out the estimate of the fold-jobs outside the studies.**

- Where: `src/models/run_report.py:286-322` (`budget_report`).
- Evidence: protocol §19.12 (lines 1157-1159), after the trial count: "Fold-jobs outside the studies are estimated as
  count × t_f,m × size factor (OS ≈ 1.15, US ≈ 0.40)"; contract §A item 7: "The budget proposal of protocol §19.12
  from all 55 fold-jobs"; M11: "the budget proposal of §19.12". The report gives, per model, n_m, the count with the
  U-job median, o_t,m, o_s,m and the window, and nothing on the fold-jobs outside the studies. P-TR §10 describes the
  same content.
- Why MATERIAL: an element of the protocol's budget proposal is missing from a contract deliverable that the S1
  decision uses (M12, AG-2; a registered decision). Not rule-4.
- Remedy: add per model the count of fold-jobs outside the studies from the matrix of protocol §5.3, with the size
  factors, and the estimate as a band of §F.3 with its assumptions; a test. Or the Owner records a reading that the
  sentence is not part of the proposal.

### S33c-4 — NON-MATERIAL (note N-1); not rule-4

Proposed destination (item (7)): the Owner's reading in a confirmed record before AG-1, as an `OD33-n` row of this
STEP's contract with the row of Q-1; or the change in the fix commit of S33c-1.

- Where: `src/models/run_report.py:213-222` (header: source manifest SHA-256, run identifier, halted, storage check),
  `:330` (approval code).
- Evidence: contract §F.2 item 8, last bullet: "for the U scoring run and the scorer, only the per-job outcomes,
  `hash_comparison`, scored or BLOCKED, and `dec060_status`". The U scoring report also prints the run identifier, the
  approval code, halted, the storage-check word, the source manifest SHA-256, each fold-job's status and stop
  reasons, and the clip and UD-63 lines. The clip lines are required in that report by protocol §19.5 (line 1024) and
  §A item 1.5, so the "only" list cannot be exhaustive for the whole report; in its context (C33-Q5 (a), how every
  number of a run is handled) it restricts metric outputs. The identifiers and words are not numbers of the run and
  carry no Development figure.
- Remedy: the Owner's reading that the run identifier, the approval code, the manifest SHA-256 and the status words
  may appear; or their removal from the U scoring report.

### S33c-5 — NON-MATERIAL (note N-2); not rule-4

Proposed destination: as S33c-4.

- Where: `src/models/run_report.py:172`.
- Evidence: §F.2 item 8 names "rounds as integers"; estimator fit calls are an output of protocol §19.6 (line 1035)
  named neither in §F.2 item 8 nor in §F.3. Their value is 0, 1 or 2, set by the fit path of §19.3; it reveals no
  Development count and says less than the rounds that §F.3 allows; protocol §22 restricts absolute Development
  counts, times, memory and rounds, not fit calls.
- Remedy: the Owner's reading that fit calls, a count of the protocol's fit path, are printed as integers like
  rounds; or printed as words.

### S33c-6 — NON-MATERIAL; not rule-4

Proposed destination: the fix commit of S33c-1 (this STEP's contract); otherwise the Owner's reading recorded with
the form of the gate report.

**The clipped-predictor section prints "none" when the three predictors are absent from the configuration.**

- Where: `src/models/runner.py:747`; `src/models/run_report.py:176-185`.
- Evidence: `clipped_predictor_classes` keeps only the clipped predictors present among the fold-job's numeric kinds;
  with none present the record is `{}` and the report prints `- none`, the same line as when all three are
  continuous. `configuration-d.json` holds none of the three (S33p-3 of the S33-p report), so every LR fold-job of the
  timing run gives `- none`, which reads as "all three continuous" against protocol §6.4, §19.5 and PV7-8.
- Remedy: print "not in the configuration" for a clipped predictor absent from the fold-job's numeric predictors; a
  test.

### S33c-7 — OBSERVATION

**No consistency check between the two stages.** `runner.py:1365-1371` checks only the run kind, the stage, `halted`
and `storage_violations` of the stage-1 manifest; `build_timing_record` (`:1405-1450`) does not compare the stage-2
manifest's `inputs.stage_1_manifest_sha256` with the stage-1 SHA-256 given to it, nor `code_commit`,
`configuration_sha256`, `split_file_pin_sha256`, `pinned_identifiers_source_file_sha256` or `protocol_sha256` across
the stages. Not required by §A item 2.6; a mismatch would show later only in part (the U hash comparison). Remedy:
refuse unequal inputs in both places; tests.

### S33c-8 — OBSERVATION

**The configuration meets the column guard only after the Development load.** `load_configuration`
(`runner.py:1252-1267`) checks the SHA-256 and the four lists; `check_predictor_columns` runs inside `run_fold_jobs`
(`:1091-1097`), after `load_development_rows` (`:1373`). A configuration that lists the key, the label or the gender
column, repeats a name or names one outside the eligible list is refused (`ERROR: ColumnGuardError`) only after the
first real load. Fail-closed; `configuration-d.json` passes these checks (S33-p report §4). Remedy: run the guard in
the launcher before the load.

### S33c-9 — OBSERVATION

**Argument errors are printed by argparse before the launcher's own handling.** `runner.py:1579-1603`:
`parse_args` runs outside the `try`; argparse writes its usage and message to standard error ("unrecognized
arguments" echoes stray tokens; an ambiguous abbreviation written as `--option=value` echoes the token with its value);
`allow_abbrev` stays True. With the P-TR blocks as written no path prints the pinned value; a mistyped block could.
Remedy: `allow_abbrev=False` and an error handler that prints no argument value, or P-TR states that the blocks run
verbatim only.

### S33c-10 — OBSERVATION

**The Pha 1 record does not state the row-C reading of §A item 1.1.** Contract §A item 1.1 (lines 83-85) asks for row C
of P5-R2 run 3 to be read again against PV7-15 (a); `pha1-record-draft-01.md` §5 (lines 89-91) gives the outcome of row
T (`passed`) but no such reading. It may sit in a turn report or sheet that this review was not given. Remedy: the
Owner points to its record, or the reading is added to the next record.

### S33c-11 — OBSERVATION

**Scorer changes beyond §A item 2.3, against "the scorer ... not changed".** Contract §0, row of C33-Q33 (line 66), and
§A item 2.6 (line 198) say that the scorer and its approval check are not changed, in the context of the timing
record; `timing_evidence_complete` keeps its behaviour (its helpers moved to `artifacts.py`). C-2 also changes the
scorer for one out-of-fold file per model (`scorer.py:425`, `score_run(..., model)`; `:511`, `--model`; scores written
beside the model's file) and adds `approval_check_main` (`:481`) for the launcher's child; §A item 2.3 requires the
marker change. The Pha 1 record (§1, row C-2) names the marker, not the per-model change. Remedy: the Owner records the
reading (per-model files and the scorer change as part of O-1 and O-4) with the AG-1 rows.

No finding under OD-P3-107 item (3).

## 4. The checks of item F (S33-c), one by one

1. **§A items 1 and 2 against code, source and test.**
   - 1.1: `data_random_seed=42`, `subsample_for_bin=200000` (`fold_procedure.py:298` and the constant); `seeds`
     records `data_random_seed` (`runner.py:1162-1167`); override test, S8 check-5 test (same mechanism as
     `test_models_s8_study.py:255-306`), manifest test: present and able to fail. Row-C reading: S33c-10.
   - 1.2: `predict_positive` (`fold_procedure.py:147`), used by `fit_once` and `_fit_single`; tests check one thread
     at prediction, eight at fit, the pipeline case and the thread count restored.
   - 1.3: block before the estimator fit (`runner.py:744-756`), run halts; tests: the stop, a listed case, three
     unlisted cases, run halts; the report line names model, fold, predictor and case (`run_report.py:188-198`).
   - 1.4: storage check after every fold-job, `halted` and BLOCKED at the first violation (`runner.py:1120-1134`);
     tests with a stray file and a stray folder.
   - 1.5: per-fold-job record of the clipped predictors' classes (`runner.py:747`) and report lines; see S33c-6.
   - 1.6: O-2 writer (`artifacts.write_fold_records`) built and tested, called by no run; O-3: S33c-2.
   - 1.7: stub of the assumed form (`test_rows_of_the_assumed_form_pass_the_pinned_identifier_hash`); the
     wrong-form checks of `development_form_problems` stay tested in `test_models_runner.py:430-441`.
   - 1.8: list refused on a SHA-256 mismatch and on a malformed entry, before any fold-job; listed cases recorded with
     their row in the manifest.
   - 1.9: the hash function (`runner.py:282-315`) follows the quoted definition; the six tests are present
     (`test_models_runner_stops.py:265-308`); the static test of imports, seal words and data paths
     (`:415-424`); the launchers pass only the pinned hash (`:427-437`).
   - 2.1: writer with `output_kind` and a null margin for the forest; allowed-file rule only with `u_scoring`
     (`artifacts.py` storage check; test `test_storage_check_accepts_the_predictions_files_in_a_u_scoring_run_only`).
   - 2.2: the U scoring launcher loads nothing before the approval check in its child; tests.
   - 2.3: `RUN: NEXT` needs EQUAL (in `score_run`, tested through `scorer.main`); the coincidence cases; the marker
     with its four failing forms and the equal marker still refused (`run-approval-closed`); tests.
   - 2.4: the A2 string values pinned by a test.
   - 2.5: forms of §F.3 (bands, edges tested); selection by `run_kind` and SHA-256 (tested with a misleading directory
     name); refusal of a forbidden value; see S33c-1, S33c-3, S33c-4, S33c-5, S33c-6.
   - 2.6: inputs with refusals, one-entry rule, source rule, directory and name, `run_kind` `timing_record`, record
     accepted by the committed `timing_evidence_complete`; tests as listed in the contract. Configuration file: read by
     `load_configuration` (SHA-256 given with it, exactly the four lists of strings), checked by the column guard
     (S33c-8) and by `development_form_problems` (each listed column present once, dtypes), recorded as
     `inputs.configuration_file` and `inputs.configuration_sha256` and through `column_guard.predictor_set_sha256`.
2. **Stops** of §19.13 and §Q implemented in the code: fold-job error, crash, malformed output; unconfirmed stop and
   inconsistent stop record; timeout; memory error (error or crash); re-run difference beyond the tolerance or a
   row-identity mismatch; non-finite prediction or repeated key; storage violation and a non-empty work directory;
   UD-63 cases; identifier, split-file and form checks; approval check. Each fails closed and halts; a malformed
   accepted-case list, configuration or stage-1 manifest is refused before any load. Record gap: S33c-1.
3. **Data boundary:** `splits` imported only inside `load_development_rows` (`runner.py:421`); children receive their
   rows as Parquet bytes on standard input; the new code imports no other module of `src/pipeline/`; the identifier
   hash and its six tests as above; no launcher line and no report prints the pinned value (tests).
4. **Storage:** checked after each fold-job; the allowed-file rule only in a U scoring run; a timing run writes no
   prediction file, model object or early-stopping score (no writer is called; the O-2 writer is never called).
5. **Report tool:** see item 1, row 2.5.
6. **Launchers and timing record:** see item 1, row 2.6; S33c-7, S33c-8, S33c-9.
7. **Approval check:** see item 1, row 2.3.
8. **Known failures:** the range changes no STEP 3.2 test file (`git diff --name-status`), so no test of BJ, BK or S
   is edited, skipped or marked; the scorer refactor keeps the existing expectations (the full suite outcome of the Pha
   1 record §5).
9. **Reproducibility:** seed 42 for every seeded component and `data_random_seed`; `subsample_for_bin` written out;
   the forest predicts with one thread; the re-run tolerance `1e-15` passed by the stage launcher, bounded by `1e-9`.
10. **Pha 1 record:** no statement about the code found that the code does not support; see S33c-10 and S33c-11.

## 5. Verdict

**FAIL.** Open: S33c-1, S33c-2 and S33c-3, MATERIAL; none marked rule-4; S33c-4 to S33c-6 NON-MATERIAL; S33c-7 to
S33c-11 OBSERVATION. AG-1 needs S33-c with no open MATERIAL or rule-4 finding (M7).

## 6. Deviations of this session (both subjects)

- **Data figure read.** Lines 75 to 81 of `docs/17-phase-3-intake.md` (item C, read from the `git show main:` copy,
  lines 62 to 89) hold a table of per-fold positive rates, a figure of the data published in that committed file;
  lines 83 and 84 hold two SHA-256 values (Development identifiers, fold assignment). Nothing of them is reproduced
  here or elsewhere. The session did not stop at once: three more read-only steps ran (a `grep -F` of
  `test_models_runner.py`, a read of protocol §10.6 to §12, a `grep -F` of three context test files), each exit 0 and
  on files of items A.3 and C only; it then stopped and reported, and wrote this report on the Owner's answer
  "Viết tiếp báo cáo".
- **Expected exit status not stated in words before six read-only commands** (`grep -F` of the decision rows of the
  PHASE 3 plan, of the OD32 rows, of `_scoring_manifests`, of the headings of the Pha 1 record, of
  `test_models_s8_study.py` and of `test_models_runner.py`); each ended with exit 0.
- The harness kept the long output of the `grep -F` of the decision rows in its own file under
  `~/.claude/projects/…/tool-results/`; not written by a command of the session and not read.

## 7. SHA-256 of the files read or hashed

| File | SHA-256 | Use |
|---|---|---|
| `src/models/artifacts.py` (C-4) | `79dc00c3f5f3f7e25a1c8e67b4c61ffb09e1479c06385316d02641177b0b20d5` | diff and parts read |
| `src/models/fold_procedure.py` (C-4) | `5223fb7ae8d056859b20a620a30fc23e9281d93502880775d22bb4931970e9a3` | diff and grep |
| `src/models/run_report.py` (C-4) | `56ff075fefd110d1f509fcf31f042d2c35456397e9f1fe5cda9acf60aa40ed60` | read in full |
| `src/models/runner.py` (C-4) | `e681d8bccf17f0497e1388cbd4b65ac41585881766e2d79931510651eecbf82a` | read in full |
| `src/models/scorer.py` (C-4) | `7687712900f2129fffc80015fdfd9caf4c43b329b2ebef82ae0c981d2e4c469d` | diff and lines 60-389, 466-479 |
| `tests/test_models_approval_check.py` (C-4) | `746f88732b1d8d5100549a25a13d59e7d028256027f1306a0e92f89e80a82a6b` | read in full |
| `tests/test_models_estimator_settings.py` (C-4) | `8d4035e31b22109c02f4436c0c0584a16f410673a33ede5d258168d8e7590241` | read in full |
| `tests/test_models_oof_writer.py` (C-4) | `24344048bc25709622cb85a062fa65ec9c97b3b797a57b04b46696a363d5f0ae` | read in full |
| `tests/test_models_run_report.py` (C-4) | `3f0ed8f3e854e13d8e42969d6f5d2d2f4201aa69e5332e596dd7bbc007ea4cd0` | read in full |
| `tests/test_models_runner_stops.py` (C-4) | `2f0127f0401ab3e42ed7e65462450a89dd5ff2ccc8dcb5d9fe17837174e087d9` | read in full |
| `src/models/__init__.py` (C-4) | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | hashed |
| `src/models/pipeline_common.py` (C-4) | `436eb40f9ec7fa6c8e8af449bdbcd825b586fd31a19d3e36d8152c5a2ab4f35f` | lines 20-119, grep |
| `src/models/pipeline_onehot.py` (C-4) | `a4baeeb7884ed7b963a4f98a4612d0e610c7b01d9de0d9174b984e2daa1b8ee2` | grep |
| `src/models/pipeline_woe.py` (C-4) | `a525d978f1c39d9837449dc9a92012bf54874cfb9d5500be8d85f48a080cfe5e` | hashed |
| `tests/test_models_fold_procedure.py` (C-4) | `c508f567c4ef4a15177fbe84c49784af736fe90e1f0ad332dbb9a26d4d64b55d` | grep |
| `tests/test_models_import_origin.py` (C-4) | `26d8c4af6b56e0b942a53e6f8b692cd150166beb1798078d7511d946ad51336d` | hashed |
| `tests/test_models_library_checks.py` (C-4) | `6b6a54a417f7fadb0ac5923f8801ca2fd380490ca22400cee48350b2a0bcf376` | hashed |
| `tests/test_models_pipeline_common.py` (C-4) | `639d27c8a11632c882828fc38059e364b12066f79dd96487921a23b8f202fb3a` | hashed |
| `tests/test_models_pipeline_onehot.py` (C-4) | `53ed2b83270b328736bbd300055ad1273ddc423150fb26c4d5ac9814e527601e` | hashed |
| `tests/test_models_pipeline_woe.py` (C-4) | `76679da43c6d92b0ff6ebff566e6822af12d7535cdb7b87f05a52db6c04e391d` | hashed |
| `tests/test_models_runner.py` (C-4) | `f743d4fc09b39a0321fbac08224d1a90d7673173fdaaddd784caf668941c85a7` | grep |
| `tests/test_models_s8_study.py` (C-4) | `9bf630188e605bc1a86f9c136b77fa7538b1eb671a6effe08c24eebcd03eb6f8` | grep |
| `ptr-timing-run-proof-draft-02.md` | `d013e4491c8007bef4db6533c5612ea56aa401d712ffb00d250139cdc9430771` | read in full (S33-p) |
| `build_configuration_d_r2.py` | `70bf18090339c0a49b24c191520107db1081ab0dd1f7f3a67d4ded0cf7f298e0` | read in full (S33-p) |
| `configuration-d.json` | `371e5e3fd58db72b9e2afab7240fecdde0c0bd527dd438402e751375302c9b17` | parsed with `ast` only, counts printed |
| `pha1-record-draft-01.md` | `8e95ba5dbc3d85c5310f44a35d1992bb38f2947ff4554d6548b9f873e3899335` | lines 1-161 |
| `pha1-proof-tests-copy04-draft-01.md` | `315946cf6fcf057967e67048ac6e60f9fbeb1bf35c46213ee36ec56d0746edbf` | lines 1-120 |
| `decision-sheet-2026-11-01-draft-07.md` | `e78d98ef1641dca17daabc94f092e18d59a6f9668d243d729c86a000ec327e2f` | read in full |
| `decision-sheet-2026-11-02-draft-01.md` | `5ca21c8aca5a687de514df897db668119826726c15c2af85bb38a9c0bff4179c` | read in full |
| `decision-sheet-2026-11-02-draft-02.md` | `1081eeda080fb2d3bc02c941b11b1bbaf9afe93e74de0fe2ce2b5e250fde7680` | read in full |
| `decision-sheet-2026-11-02-draft-03.md` | `36cb368fef80c16747f732cc7fbde2f75bac2198f29d728e705011067ef61f02` | read in full |
| `decision-sheet-2026-11-02-draft-04.md` | `e1b24e26c0ae9e5d9c704fb18f781a80bd488fec512c2c4be2e7f367345b52f2` | read in full |
| `decision-sheet-2026-11-02-draft-05.md` | `1776b4a709dc0e97e78aaad0a076014b9cc28711e807d996438bfa59219ce0d3` | read in full |
| `ptr-timing-run-proof-draft-01.md` | `694d3a5e72120a085cc0367368f63b9cdd6f0fbfe77d1b3ae19714da4e077f61` | hashed |
| `build_configuration_d.py` | `481f2fcbbb272ba403fe2ed60e5d7b29a8ee5329bd3011784a52b4cd0ac0f389` | hashed |
| `turn-report-16.md` | `530fed981075c06be676d27cb4848eeb425d67ec815c7adb7d7a60f0966315d0` | hashed |
| `execution-contract-step-3-3.md` (main) | `94ee49fdc6a39895bb58e4c759b7fa159fb630c07e47c310b2d488e4b31ce691` | read in full |
| `execution-plan-step-3-3.md` (main) | `14a5035b96c23b09bc366c662f32ae3ae0acc5cdd13d04b6983d286c482cd6f3` | read in full |
| `execution-plan-phase-3.md` (main) | `02c9139145bc3e918f1cdcce399f05b7244f1ae164cb64c0f2ac733020043f5f` | sections of §2 |
| `protocol-phase-3.md` (main, version 7) | `4acfea8c7899504530079f012d907eb9e610fd01125c8158a2db9cfa96db99d6` | sections of §2 |
| `execution-contract-step-3-2.md` (main) | `e95a6b36e89a37a7ec115db7b4bf71476d78293408ff32353c610837b839d874` | rows OD32-31, -38, -44, -50 |
| `docs/17-phase-3-intake.md` (main) | `dbdc2fda23aedc3bf0cf985bdfa91299b614d4d9fd04bcb1cb5efe8a7c7b8bc8` | lines 30-89, 190-209, grep |
| `docs/18-phase-3-model-code.md` (main) | `785712246b31eeb4ad1ae2fae1450b282b2c614802a66f9e59cbb7c3fc3b5334` | grep |
