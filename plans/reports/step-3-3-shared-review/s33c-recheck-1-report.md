# S33-c — re-check 1 of the STEP 3.3 code, fix commit C-5 (draft 01)

**Status:** draft 01, written on 2026-11-02 (`date` before the write: 19:27:08 +07) by the review session of re-check 1
of S33-c and S33-p (manual mode), turn 1, under the Owner's message of 18:50 +07 (§1 of
`review-s33c-s33p-recheck1-prompt-draft-01.md`, as the Owner gave it; that file is not among items A to C and was not
hashed by this session). This is re-check 1 of the subject S33-c under OD-P3-107 item (1), OD-P3-135 item (2) and
OD-P3-136, the first of at most two targeted re-checks; S33-p is re-checked in the same session with its own findings,
IDs, rounds and limits. The reviewer reports, classifies and marks; no finding is closed or downgraded here. Not a
decision.

## 1. Subject and integrity

- Range: C-4 `80554763335bca4677ddeb9c6f9ee170eb62ed23` → C-5 `d6607713a183dbaaa9ada4d42b99f7e99b33c01f`.
  `git log --oneline` of the range: `d660771 fix(models): record the load checks and read the U values after the fit`,
  exit 0. `git diff --name-status` C-4 C-5: exactly the seven files of item A.1, each `M`, exit 0.
- Every file of items A.1 (at C-5), A.3 (at C-5) and C (at `main`), written by `git show <commit>:<file>` into the
  session's temporary folder, and every file of items A.2, B.1, B.2 and B.3, hashed with `shasum -a 256`: 52 values, each
  equal to the list of the prompt (`diff` of the expected and computed lists, exit 0); the same 52 hashed again before
  this write, unchanged. The seven files of A.1 at C-4 equal the values of the round-1 kickoff list (item B.3, lines
  65-73) and of the round-1 report §7.
- The seven blobs at C-5 equal the seven "After C-5" values of `turn-report-21.md` §5 (lines 103-111).
- Hook check: the `wc -l` on the PHASE 3 plan and the protocol, run first, under `/bin/bash`, ended with `2238 total`;
  no `Σ`.

## 2. Method

Read: the diff C-4 → C-5 of the seven files in full; at C-5, `runner.py` lines 1-480, 690-840 and 1088-1677,
`run_report.py` in full, `pipeline_common.py` in full, parts of the test files named below; `artifacts.py`,
`pipeline_onehot.py`, `pipeline_woe.py` and three context test files by `grep -F` only. The STEP 3.3 contract and plan in
full; PHASE 3 plan §3, §11, §16.9 to §16.11 (OD-P3-128, OD-P3-131 to OD-P3-136), rows OD-P3-104 and OD-P3-107, §17;
protocol §4, §5, §6.2 to §6.4, §9.6, §10.3 to §10.5, §17, §19, §21, §22; STEP 3.2 contract rows OD32-31, OD32-38,
OD32-44, OD32-50. Sheets 2026-11-02 drafts 03, 06, 07, 10 in full; `pha2-record-draft-01.md` §1 to §6 and its result
rows of C-5 (by `grep -F`); proof copy 05 lines 1-34 and §6; `turn-report-21.md` lines 96-165; sheet 2026-11-01 draft 04
lines 40-66; `turn-report-04.md` line 94; Pha 1 record §7 (U-3 list). No test, no code of the repository, of the drafts
folder or of a library was run; one script of the session (`python3 -I`, `ast` only) parsed `configuration-d.json` and
`pipeline_common.py` and printed counts and true or false. No evidence, data or artifacts path was opened. Line numbers
below are those of the files at C-5 unless stated.

## 3. Findings of round 1

The decisions are those of sheet draft 06 §B (Owner, 03:06 +07) and, for S33c-2 and S33c-7, C5-Q1 (a) and C5-Q2 (a) of
sheet draft 07 §B (Owner, 16:48 +07). "Resolved as decided" is the reviewer's report under OD-P3-107 item (5); closing is
the Owner's.

| ID (round 1) | Decision | Status in re-check 1 | Evidence |
|---|---|---|---|
| S33c-1 MATERIAL | fix in C-5: the manifest of a loaded run records both checks; three reports print both lines; a BLOCKED load writes no run directory, its record the launcher's line and the Owner's line in the day's sheet, stated in P-TR draft 03; tests | **resolved as decided** | `runner.py:104-107` (`CHECK_EQUAL`, `CHECK_DIFFERENT`, `SPLIT_FILE_DIFFERS`); `:246-255` (`DevelopmentLoad.checks`, None when the form check failed); `:1203-1204` (`development_checks` written into the manifest); `:1411`, `:1589` (`load.checks` passed by both launchers); `:1404-1405`, `:1572-1573` (a BLOCKED load prints `BLOCKED: <reasons>` and returns before `run_fold_jobs` creates the directory). `run_report.py:67-68`, `:240-251` (the two header lines, `not recorded` when absent), `:264` gate, `:287-290` stage 2, `:367` U scoring. Tests, each able to fail without the fix: RC `test_load_gives_the_identifier_check_and_the_split_file_check_as_equal_or_different` (equal/equal, split different, both different, None on a wrong form); RD `test_launched_run_records_the_identifier_check_and_the_split_file_check`; NI `test_u_scoring_run_records_the_identifier_check_and_the_split_file_check`; OW `test_gate_stage_two_and_u_scoring_reports_print_the_identifier_and_split_file_checks` (all three reports). P-TR draft 03 §7 (L-1 expected lines), §8, §9 state the BLOCKED record. |
| S33c-2 MATERIAL | fix in C-5: values read from the fitted estimator in the child after the fit (XGBoost from the fitted booster's configuration), never null, nothing changed in the fit or prediction, a test on a fitted estimator that fails on null, the null-pinning test fixed; C5-Q1 (a): the forest's `max_samples` of None recorded as the share 1.0 | **resolved as decided** | `fold_procedure.py` (diff hunk 2): `FULL_BOOTSTRAP_SHARE = 1.0` with its comment stating the library's meaning; `_booster_configuration_values` reads `get_booster().save_config()` and requires one value of each name; `u_library_defaults(model, estimator)` raises on any value still unknown. `runner.py:790-791`: called only for U job kinds, after the predictions and before the margins; the pre-fit call of C-4 removed (diff, old lines 723-724); the fit and the prediction code unchanged. Tests: F-I (four models fitted, every value not None), NM (unknown value raises), NN (LR and the forest equal to the library defaults, `max_samples` 1.0), NO (the fold job reads from its fitted forest, `estimators_` present), J-K (booster; see S33c-12), and the unchanged `test_run_manifest_records_the_bin_sample_seed_and_the_u_library_defaults` (LR U jobs in real children), each `passed` on copy 05. The weighting caveat of C5-Q1 (a) is for its `OD33-n` row at AG-1 (sheet 07 §B). |
| S33c-3 MATERIAL | fix in C-5: per model, count of fold-jobs outside the studies from the matrix of protocol §5.3 × t_f,m × size factor (OS ≈ 1.15, US ≈ 0.40), in bands of §F.3 with assumptions and source; test | **resolved as decided** | `run_report.py:59-64`, `:110-121`, `:344-357`. Protocol §5.3 (lines 146-152): LR + WOE, LR and RF run U, T, CW, X, A, B, C (seven configurations, 35 fold-jobs); XGBoost and LightGBM also OS and US (nine, 45); §19.12 (lines 1158-1159). Both estimates (pilot-job maximum and U-job median) printed through `time_band` (minute bands, then the hour bands of §F.3 from two hours); the assumption line names the factors and "1 for the other configurations" and its source. Test OY pins the counts, the configuration lists, the formula (`outside_study_seconds("lr", 1.0) == 35`, `("xgboost", 1.0) == 5 × 8.55`) and the bands. |
| S33c-4 NON-MATERIAL | the Owner's reading (identifiers, approval code, manifest SHA-256 and status words in the U scoring report); `OD33-n` row at AG-1; no code change | **recorded at its destination** | sheet 06 §B, for an `OD33-n` row at AG-1 (contract §R.1). C-5 leaves the run identifier and approval code lines unchanged (`run_report.py:244`, `:368`); the two check lines it adds are status words within that reading and are required by S33c-1 and contract §F.4 ("prints equal or different only"). |
| S33c-5 NON-MATERIAL | as S33c-4 (fit calls as integers) | **recorded at its destination** | sheet 06 §B; `run_report.py:194` unchanged. |
| S33c-6 NON-MATERIAL | fix in C-5: "not in the configuration" for a clipped predictor absent from the fold-job's numeric predictors; test | **resolved as decided** | `run_report.py:198-212`; `runner.py:649` (`clipped_predictor_classes` None for every fold-job outside model `lr`) and `:761-764` (a dict for model `lr`), so only LR fold-jobs give lines. Test OX: an empty dict gives three lines per LR fold-job, all continuous gives `- none`. |
| S33c-7 OBSERVATION | fix in C-5: stage 2 and the timing record refuse a stage-2 manifest whose `inputs.stage_1_manifest_sha256` differs from the given stage-1 SHA-256, or stages that differ in `code_commit`, `configuration_sha256`, `split_file_pin_sha256`, `pinned_identifiers_source_file_sha256` or `protocol_sha256`; tests; C5-Q2 (a) | **resolved as decided**; a consequence of the field `code_commit` is the new finding S33c-13 | `runner.py:173-176`, `:1372-1374`, `:1399-1400` (before any data is read), `:1461-1464`. The launcher compares the stage-1 manifest with `_run_metadata(arguments, inputs)`, so all five fields are compared like with like. Tests: OQ, OR-OV (each of the five fields refused, equal values accepted), RE-RH and RI (the launcher refuses each field, no run directory). Fixtures: `_stage(2)` and the relaunch test gain only `inputs.stage_1_manifest_sha256` (`test_models_run_report.py:74-77`, `:315-317`), no assertion changed (C5-Q2 (a)). |
| S33c-8 OBSERVATION | recorded, not fixed | **recorded as decided** | sheet 06 §B; the column guard still runs in `run_fold_jobs` (`runner.py:1111-1117`) after the load; unchanged. |
| S33c-9 OBSERVATION | fix in C-5: `allow_abbrev=False` and one fixed line `REFUSED: invalid arguments`, exit 2, no argument value printed; test | **resolved as decided** | `runner.py:1598-1611` (`_LauncherParser`), `:1636`; the subcommand parsers are created by `add_subparsers`, whose parser class defaults to the type of the parent parser `[I: argparse behaviour as known, the library not read]`, which tests RJ-RL exercise on a subcommand option. Tests RJ-RL: an abbreviated option, an abbreviated option with `=value` and an unknown option each give exactly the fixed line on standard output, nothing on standard error, no pinned value, exit 2, no artifacts folder. |
| S33c-10 OBSERVATION | find the record of the row-C reading (contract §A item 1.1) in the Pha 1 records and report the path | **resolved as decided** | `decision-sheet-2026-11-01-draft-04.md` §C, line 52 ("The reading of library-check row C (contract §A item 1.1; PV7-15 (a))"), the reading at lines 54-66; cited by `turn-report-04.md` line 94 ("The row C reading: sheet draft 04, §C."); the path is recorded in sheet 06 §C (C5-1). |
| S33c-11 OBSERVATION | the Owner's reading (per-model OOF files, the scorer's `--model`, `approval_check_main` part of O-1 and O-4 under P1-Q4 (a)); `OD33-n` row at AG-1 | **recorded at its destination** | sheet 06 §B; `scorer.py` unchanged at C-5 (SHA-256 equal to C-4). |

## 4. New findings of re-check 1

### S33c-12 — OBSERVATION; not rule-4 (the advisory OBSERVATION of sheet draft 07 §B)

**The booster test pins the type and sign of the XGBoost values, not that they are the library's defaults.**

- Where: `tests/test_models_estimator_settings.py:250-263`
  (`test_u_library_defaults_of_a_booster_keep_its_library_learning_rate`), XGBoost branch lines 260-263;
  `src/models/fold_procedure.py` (C-5) `_booster_configuration_values`.
- Evidence: protocol §5.2 (lines 134-136): the library default values U uses "are read from the fitted estimators and
  recorded in the run manifest; the drafts state the booster default learning rates as 0.3 for XGBoost ... not checked
  in STEP 3.0". For LightGBM the test compares with `LGBMClassifier().get_params()`; for XGBoost, whose wrapper leaves
  the five values unset, it asserts only that `max_depth` is a positive integer and the other four positive floats. A
  wrong mapping in the configuration walker (another section, another alias) that still gave positive numbers would pass.
  The decision's test condition for S33c-2 ("fail nếu gặp null") is met, so S33c-2 stays resolved.
- Why OBSERVATION: the values are recorded only; the fit and the prediction are unchanged, and nothing of the run
  depends on them. No rule-4 effect.
- Remedy (proposed): if a later commit is made, assert the five XGBoost values against the defaults of the pinned
  `xgboost` version `[UNVERIFIED: the defaults are not read by this session]`; or the Owner records the five values from
  the stage-1 manifest in evidence 19 as the check that protocol §5.2 leaves open (they are library constants, not data
  figures). OD-P3-107 item (7): an OBSERVATION is recorded in this report only.

### S33c-13 — MATERIAL; not rule-4

**The stage comparison on `code_commit` refuses a relaunched stage 2 after any commit on `main`, the acceptance row that
contract §A item 1.3 requires on `main` before that relaunch included.**

- Where: `src/models/runner.py:173-176` (`SHARED_STAGE_FIELDS` holds `code_commit`), `:1372-1374`, `:1399-1400`
  (`launch_timing_stage`, stage 2), `:1461-1464` (`build_timing_record`); P-TR draft 03 §6 (the R-7 guard, line 467) and
  §9 (lines 689-692).
- Evidence: `code_commit` is the commit of `main` at launch (P-TR §4: `git rev-parse HEAD` on `main`). Contract §A item
  1.3 (lines 92-99): on a UD-63 case the Owner "(i) accepts the case ... by an `OD33-n` row, after which the stage, or the
  U scoring run, is launched again whole as a new run with the accepted-case list"; "The `OD33-n` acceptance row ... is
  committed on `main` before the relaunch that relies on it". §A item 2.6 (lines 166-168, 182-183, 195-196): the launcher
  provides "a relaunch of a stage", takes "for a relaunch and for the timing record, the commit and the `OD33-n` row of
  each acceptance", and "a relaunched stage enters [the timing record] only with its committed `OD33-n` acceptance row".
  §R.1 row "Acceptance of a UD-63 case" (line 519): "on `main`, on its own, before the relaunch". STEP 3.3 plan §6
  (lines 82-84): "the stage is launched again whole". A case first met in stage 2 (folds 1 to 4; each fold-train
  differs from that of fold 0) therefore puts a commit on `main` between stage 1 and the relaunched stage 2; the
  relaunched stage 2 then carries another `code_commit` than stage 1, the launcher refuses it (`STAGES_DIFFER`, line
  1400) and the timing record refuses to join it with stage 1 (line 1464). The same follows from any other commit on
  `main` between the stages, such as an amendment under OD-P3-134 or an OD-P3-108 journal entry "before the step it
  affects", although `src/` and `tests/`, the code that M8 compares, are unchanged. At C-4 neither refusal existed. The
  test of the relaunch path (`test_models_run_report.py:312-323`) uses synthetic manifests without `code_commit`
  (`_stage`, lines 72-93: both stages None), so it does not show the refusal. P-TR draft 03 §9 records the consequence
  as `[I]` and leaves "how a stage is relaunched after such a commit" to the Owner. Within the code as it stands, the
  contract path is reachable only by also relaunching stage 1 on the new commit (15 fold-jobs, a new gate report and
  G-a), which no clause names.
- Why MATERIAL: a path that contract §A items 1.3 and 2.6 and §R.1 require (relaunch of the stage, entering the timing
  record with its committed acceptance row) cannot be carried out for stage 2 as they state it: a contract violation
  introduced by C-5, which can affect the registered decision C33-Q23 (a). Not rule-4: every effect is a refusal before
  any data is read or any record is written; no leakage, false PASS, metric, reproducibility or data-protection effect.
- Bears on: the resolution of S33c-7. The code follows the decision, which named `code_commit`.
- The Owner's decision, the concern, the trade-off and the options (review rules: no user decision is undone by the
  reviewer):
  - (a) Keep the code; the Owner amends contract §A item 1.3 under OD-P3-134 (or, if the Owner so reads it, records the
    reading at AG-1) so that a relaunch of stage 2 after a commit on `main` relaunches stage 1 too, on the new commit,
    with a new gate report and G-a, and P-TR states it. No code change. Cost: stage-1 compute and one gate in that case
    only; no commit on `main` between the stages otherwise.
  - (b) Narrow the compared field from the commit to the code: refuse unless `src/` and `tests/` at the two commits are
    equal (for example a SHA-256 of the archived `src tests` recorded in the manifest and compared), as M8 already
    judges "the code". Keeps every contract path as written. Needs a fix commit, a new copy, a new proof and a change of
    the field list of the S33c-7 decision.
  - (c) Keep the code; for a relaunch the block passes the stage-1 commit as `--code-commit` and its guard checks that
    `src/` and `tests/` at `HEAD` equal those of that commit. No code change; changes what `code_commit` means in that
    manifest; needs a P-TR change and the Owner's reading.
  - Proposed remedy: (a), the smallest change before AG-1 if the Owner accepts the extra stage-1 run in that case;
    (b) if the relaunch of a single stage is to stay as contract §A item 1.3 writes it.

No finding under OD-P3-107 item (3).

## 5. The checks of item F (S33-c)

1. Round-1 findings: §3.
2. New defects in C-5: S33c-13. Otherwise none found. Against the sources the decisions cite: protocol §5.2 and §21.4
   (values read from the fitted estimators, recorded in the manifest), §19.12 and §5.3 (S33c-3), contract §F.3 (bands),
   §F.4 ("recorded as equal or different ... prints equal or different only"), §A item 2.6. The fit and the prediction
   are unchanged: the only change in `fit_fold_job` is the read of the U values after the predictions
   (`runner.py:790-791`); `fold_procedure.py` adds a reader and changes no estimator setting. No data value, pinned value
   or argument value is printed by the new code: `STAGES_DIFFER`, the stage-1 message and the fixed argument line hold
   no value; the errors of the U-value reader name the model only and reach the child record only as an error type. Data
   boundary of round 1's item F S33-c 3 unchanged: no new import of `src/pipeline/` (`fold_procedure.py` adds `json`;
   `runner.py` and `run_report.py` add none); `splits` is still imported only inside `load_development_rows`
   (`runner.py:440`).
3. Test evidence: `pha2-record-draft-01.md` §4 and §5 show `passed` for the 14 functions (26 cases) of C-5, rows NI, NM,
   NO, OQ to OY, RC to RL (run 1) and F to I (run 4), and for the two changed tests NN (run 1) and J, K (run 4)
   (`grep -F` of the record, lines 476-583 and 932-937); the proof's §6 maps them. Each pins its fix and can fail
   without it (column "Evidence" of §3), except that the XGBoost values are pinned only in type and sign (S33c-12), and
   the relaunch test does not model stages on different commits (S33c-13).
4. The advisory OBSERVATION: classified S33c-12, OBSERVATION, not rule-4.

## 6. Notes (unclassified)

- The heading "Clipped predictors not classified as continuous" (`run_report.py:267`, `:292`, `:385`) now also heads
  the "not in the configuration" lines.
- The stage comparison does not compare `inputs.pinned_identifiers_sha256` itself, only the SHA-256 of its source file;
  a different value would fail the identifier check of stage 2 before any fold-job. No defect.
- The row-C reading found for S33c-10 leaves two LightGBM points `[UNVERIFIED]` (sheet 2026-11-01 draft 04, lines 59-64);
  outside this re-check.
- The decisions of sheets 06 §B and 07 §B (S33c-4, S33c-5, S33c-8, S33c-11, C5-Q1 (a)) are day's-sheet records until
  their `OD33-n` rows are committed at AG-1 (contract §R.1).

## 7. Verdict

**FAIL.** S33c-1, S33c-2, S33c-3, S33c-6, S33c-7, S33c-9 and S33c-10 resolved as decided; S33c-4, S33c-5, S33c-8 and
S33c-11 recorded at their destinations. New: S33c-13 MATERIAL, not rule-4, open; S33c-12 OBSERVATION. AG-1 needs S33-c
with no open MATERIAL or rule-4 finding (M7). This was re-check 1 of at most two.

## 8. Deviations of this session

- The first tool call of the turn was the app's task-list update, sent together with the `wc -l`; it reads and runs
  nothing. The `wc -l` ran as `/bin/bash -c 'wc -l <two paths>'`, to run it under `/bin/bash` as the Rules ask.
- The harness placed the memory index and the output of the start-up hooks into the session's context with the
  Owner's message; no memory file or hook output file was opened by the session, and none was used.
- `decision-sheet-2026-11-01-draft-04.md` was read at lines 40-66 (its §C and the end of §B), not line 52 alone; the
  prompt names line 52 as the place of S33c-10 and restricts only `turn-report-04.md` to line 94.
- One `grep -F` used the context option `-A 4` (`artifacts.py`).

## 9. Files read or hashed, with the SHA-256 computed by this session

| File | SHA-256 | Use |
|---|---|---|
| `src/models/fold_procedure.py` (C-5) | `274997ceb41d8a2ed9beeeecb0017766efa13fec49ce90e8745a7d8e6bf9066f` | diff from C-4 |
| `src/models/run_report.py` (C-5) | `c6d86f42255af5eae3169195390325024668e806833ea15656037f273c0e89b0` | read in full; diff |
| `src/models/runner.py` (C-5) | `fb88aa2d951f1527ec25d457ccb53e3d4ca7201f0d7bd11a40121f7af09e3a0c` | lines 1-480, 690-840, 1088-1677; diff; grep |
| `tests/test_models_approval_check.py` (C-5) | `52054c106c7731e4d08814895fb5a15bcc8fb1d9af952e7aa267e286cf267f51` | diff |
| `tests/test_models_estimator_settings.py` (C-5) | `3e1d484c5c560d043a0725a44bb6a72584bad52af20617c6d540c9fa4e2e5ed1` | diff; lines 1-60, 276-298 |
| `tests/test_models_run_report.py` (C-5) | `1dcf30d153db808e1ca9305cb52b032603605db4c8d4d577b46e86a3ad2a3b8d` | diff; lines 72-101, 308-323 |
| `tests/test_models_runner_stops.py` (C-5) | `76b44fbdfe5e2a4acf88eb53a068d7369d32a12bc9f8f5ab638ca07099bf8702` | diff |
| the same seven files at C-4 | `5223fb7ae8d056859b20a620a30fc23e9281d93502880775d22bb4931970e9a3`, `56ff075fefd110d1f509fcf31f042d2c35456397e9f1fe5cda9acf60aa40ed60`, `e681d8bccf17f0497e1388cbd4b65ac41585881766e2d79931510651eecbf82a`, `746f88732b1d8d5100549a25a13d59e7d028256027f1306a0e92f89e80a82a6b`, `8d4035e31b22109c02f4436c0c0584a16f410673a33ede5d258168d8e7590241`, `3f0ed8f3e854e13d8e42969d6f5d2d2f4201aa69e5332e596dd7bbc007ea4cd0`, `2f0127f0401ab3e42ed7e65462450a89dd5ff2ccc8dcb5d9fe17837174e087d9` (in the order of the row above) | hashed |
| `src/models/__init__.py` (C-5) | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | hashed |
| `src/models/artifacts.py` (C-5) | `79dc00c3f5f3f7e25a1c8e67b4c61ffb09e1479c06385316d02641177b0b20d5` | grep |
| `src/models/pipeline_common.py` (C-5) | `436eb40f9ec7fa6c8e8af449bdbcd825b586fd31a19d3e36d8152c5a2ab4f35f` | read in full; parsed with `ast` |
| `src/models/pipeline_onehot.py` (C-5) | `a4baeeb7884ed7b963a4f98a4612d0e610c7b01d9de0d9174b984e2daa1b8ee2` | grep |
| `src/models/pipeline_woe.py` (C-5) | `a525d978f1c39d9837449dc9a92012bf54874cfb9d5500be8d85f48a080cfe5e` | grep |
| `src/models/scorer.py` (C-5) | `7687712900f2129fffc80015fdfd9caf4c43b329b2ebef82ae0c981d2e4c469d` | hashed |
| `tests/test_models_fold_procedure.py` (C-5) | `c508f567c4ef4a15177fbe84c49784af736fe90e1f0ad332dbb9a26d4d64b55d` | hashed |
| `tests/test_models_import_origin.py` (C-5) | `26d8c4af6b56e0b942a53e6f8b692cd150166beb1798078d7511d946ad51336d` | hashed |
| `tests/test_models_library_checks.py` (C-5) | `6b6a54a417f7fadb0ac5923f8801ca2fd380490ca22400cee48350b2a0bcf376` | hashed |
| `tests/test_models_oof_writer.py` (C-5) | `24344048bc25709622cb85a062fa65ec9c97b3b797a57b04b46696a363d5f0ae` | hashed |
| `tests/test_models_pipeline_common.py` (C-5) | `639d27c8a11632c882828fc38059e364b12066f79dd96487921a23b8f202fb3a` | grep |
| `tests/test_models_pipeline_onehot.py` (C-5) | `53ed2b83270b328736bbd300055ad1273ddc423150fb26c4d5ac9814e527601e` | grep |
| `tests/test_models_pipeline_woe.py` (C-5) | `76679da43c6d92b0ff6ebff566e6822af12d7535cdb7b87f05a52db6c04e391d` | grep |
| `tests/test_models_runner.py` (C-5) | `f743d4fc09b39a0321fbac08224d1a90d7673173fdaaddd784caf668941c85a7` | hashed |
| `tests/test_models_s8_study.py` (C-5) | `9bf630188e605bc1a86f9c136b77fa7538b1eb671a6effe08c24eebcd03eb6f8` | hashed |
| `ptr-timing-run-proof-draft-03.md` | `2677d6bb1d90419fec306901a18a7f861f25d2d261312b1768124a5de39431a0` | read in full (S33-p) |
| `ptr-timing-run-proof-draft-02.md` | `d013e4491c8007bef4db6533c5612ea56aa401d712ffb00d250139cdc9430771` | diff with draft 03 (S33-p) |
| `s33p3_clip_names_check.py` | `0750fdb90f71b6517102b8af9680b4bb1b834e8a39d0fce072c549b89b785ba7` | read in full, not run (S33-p) |
| `build_configuration_d_r2.py` | `70bf18090339c0a49b24c191520107db1081ab0dd1f7f3a67d4ded0cf7f298e0` | hashed |
| `configuration-d.json` | `371e5e3fd58db72b9e2afab7240fecdde0c0bd527dd438402e751375302c9b17` | parsed with `ast` only; counts and true or false printed |
| `s33c-review-report-draft-01.md` (round 1) | `596551867c10df883c1a9e63b5ff8be0a69a86865a938018d29c09a010bd37c4` | read in full |
| `s33p-review-report-draft-01.md` (round 1) | `94e52198a837e1ca7740f2b1b2c99b5b358a89815e12d533f992c1ed07fb0551` | read in full |
| `turn-report-01.md` (round 1) | `97cd0913cacb72adaac97a06db5e8cf04d1bf1ac28b66ccdd1a2da8f11d6d316` | hashed |
| `decision-sheet-2026-11-02-draft-06.md` | `4c01cd0419b2596ad22bba5937b5887d8b7df6d75596a0c6ef491a15d22b89c7` | read in full |
| `decision-sheet-2026-11-02-draft-07.md` | `00151457db1014d3e38f6d570d4a77f12a59dd1f27d5e9268e726b7dc31bda5f` | read in full |
| `decision-sheet-2026-11-02-draft-10.md` | `30342d3a1c0b1de6c471755f3e7c398c7533f19b8c57f4bd4ce05f6c45ebe30e` | read in full |
| `pha2-record-draft-01.md` | `09c3a0d7749f6a053d89daec961abb2104b6be18a677a4db23a3b8950cfe3ade` | lines 1-98; result rows by grep |
| `pha2-proof-tests-copy05-draft-02.md` | `2f3f8ab8d6d82c33a7542bf7c2cec3341462791eed73804c1f1e7b7a1553bb9b` | lines 1-34, 344-393; headings |
| `turn-report-21.md` | `6cce8355705f7f8531939d566521c1cd6e3e448357bd0cfd1763da7ef397934a` | lines 96-165 |
| `decision-sheet-2026-11-01-draft-04.md` | `f18b4100913fc3a92b3629eba7a7550bee89499a65730122be9dbec9f760dba8` | lines 40-66 |
| `turn-report-04.md` | `23964403153b63dc1207eea97c57c3d919c1eb42837523e1de3b61e3c8006bee` | line 94 only |
| `pha1-record-draft-01.md` | `8e95ba5dbc3d85c5310f44a35d1992bb38f2947ff4554d6548b9f873e3899335` | lines 106-128 (§7); headings |
| `decision-sheet-2026-11-02-draft-03.md` | `36cb368fef80c16747f732cc7fbde2f75bac2198f29d728e705011067ef61f02` | read in full |
| `decision-sheet-2026-11-02-draft-04.md` | `e1b24e26c0ae9e5d9c704fb18f781a80bd488fec512c2c4be2e7f367345b52f2` | hashed |
| `decision-sheet-2026-11-02-draft-05.md` | `1776b4a709dc0e97e78aaad0a076014b9cc28711e807d996438bfa59219ce0d3` | hashed |
| `pha1-proof-tests-copy04-draft-01.md` | `315946cf6fcf057967e67048ac6e60f9fbeb1bf35c46213ee36ec56d0746edbf` | lines 40-53 |
| `turn-report-16.md` | `530fed981075c06be676d27cb4848eeb425d67ec815c7adb7d7a60f0966315d0` | hashed |
| `review-s33c-s33p-kickoff-prompt-draft-02.md` | `5db1f210be084373981008dbcadfa7902c4443e2f7ad89ba875fcadca69e71fe` | read in full |
| `execution-contract-step-3-3.md` (main) | `94ee49fdc6a39895bb58e4c759b7fa159fb630c07e47c310b2d488e4b31ce691` | read in full |
| `execution-plan-step-3-3.md` (main) | `14a5035b96c23b09bc366c662f32ae3ae0acc5cdd13d04b6983d286c482cd6f3` | read in full |
| `execution-plan-phase-3.md` (main) | `02c9139145bc3e918f1cdcce399f05b7244f1ae164cb64c0f2ac733020043f5f` | §3, §11, §16.9-§16.11, rows OD-P3-104 and OD-P3-107, §17 |
| `protocol-phase-3.md` (main, version 7) | `4acfea8c7899504530079f012d907eb9e610fd01125c8158a2db9cfa96db99d6` | §4, §5, §6.2-§6.4, §9.6, §10.3-§10.5, §17, §19, §21, §22 |
| `execution-contract-step-3-2.md` (main) | `e95a6b36e89a37a7ec115db7b4bf71476d78293408ff32353c610837b839d874` | rows OD32-31, -38, -44, -50 |
| `docs/17-phase-3-intake.md` (main) | `dbdc2fda23aedc3bf0cf985bdfa91299b614d4d9fd04bcb1cb5efe8a7c7b8bc8` | hashed whole; lines 36 and 194-199 only |
| `docs/18-phase-3-model-code.md` (main) | `785712246b31eeb4ad1ae2fae1450b282b2c614802a66f9e59cbb7c3fc3b5334` | hashed |
