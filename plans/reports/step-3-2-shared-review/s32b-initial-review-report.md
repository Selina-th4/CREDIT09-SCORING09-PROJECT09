# STEP 3.2 — Review S32-b of the STEP 3.2 outputs (Pha 8): report (draft 01)

**Status:** independent review of the review subject S32-b (OD-P3-107 item (1); PHASE 3 plan §16; contract §H items
1 and 2; gate M11 of contract §D; the Pha 8 row of the STEP 3.2 plan), held in a fresh session of its own ("Review
S32-b"), on the branch head `6b722550fe2c06c54ab0a8dc252d868db9884949` under AG-2 (OD32-39). Written by the reviewer
on 2026-10-29 at 00:31 +07 (`date` before the write: 00:31:24 +07 29/10/2026). The reviewer edited, ran, staged,
committed, pushed, merged and switched nothing in the repository; this report is the only file created outside the
session's temporary folder. Findings `S32b-n`, classified under OD-P3-107 item (5); rule-4 marks under item (4) are
the reviewer's. No finding is closed, resolved or downgraded here; no gate is re-decided. The reviewer's context was
not compacted during the review; every check result was appended to a notes file in the session's temporary folder
after the check, and the report was written from that file and the listed files.

**Verdict: PASS WITH CONDITIONS** (§5). No MATERIAL finding and no rule-4 finding; one NON-MATERIAL finding (S32b-1)
and four OBSERVATIONS (S32b-2 to S32b-5). No finding about unauthorized access, data leakage, the boundary of
contract §G or a breach of scope was found, so the review was not stopped under OD-P3-107 item (3).

## 1. Checks before the review

| Check | Result |
|---|---|
| `wc -l` on the STEP 3.2 plan and the protocol, a command of its own, run verbatim as the hook probe | `105`, `1468`, last line `1573 total`; no line `Σ` |
| `git rev-parse HEAD` under `/bin/bash` | `6b722550fe2c06c54ab0a8dc252d868db9884949`, exit 0 |
| `git rev-parse --abbrev-ref HEAD` under `/bin/bash` | `step-3-2-models`, exit 0 |
| item A, each file: `git log -1 --format=%H -- <file>` | the commit of its row, exit 0, fifteen of fifteen |
| item A, each file: `git diff --quiet HEAD -- <file>` | exit 0, fifteen of fifteen |
| item A, each file: `shasum -a 256 <file>` | the value of its row, exit 0, fifteen of fifteen; then `shasum -a 256 -c` on the fifteen expected values: fifteen `OK`, exit 0 |
| item B: `git show <commit>:<file>` of the two files, each written to the session's temporary folder and hashed | both values of the prompt, `shasum -c` two `OK`, exit 0 |
| item E: `git show main:<file>` of the four files, each written to the session's temporary folder and hashed | all four values of the prompt, `shasum -c` four `OK`, exit 0; the contract 605 lines |
| items C and D: `shasum -a 256 -c` on the seventy-three listed values, the files in place | seventy-three `OK`, exit 0 |
| line counts of item A | `7579 total`, as the prompt states |

Every command that took an exit status ran under `/bin/bash -c` with `echo "exit=$?"` right after it, with no pipe
character; the expected exit status was stated before each command; a filter wrote to a file in the session's
temporary folder, read with the next tool call. Git ran only in the forms the prompt allows, each with an exact file
path: `git rev-parse HEAD`, `git rev-parse --abbrev-ref HEAD`, `git log -1 --format=%H -- <file>` and `git diff
--quiet HEAD -- <file>` for the fifteen files of item A, `git show <commit>:<file>` for the two files of item B and
`git show main:<file>` for the four files of item E. No other git command ran; no test, no code of the repository and
none of the scripts of items A, C and D ran. The two sheets draft 35 and draft 36 of 2026-10-27 were not opened.

## 2. Scope, method and limits

- **Read in full (item A, in the repository working tree after the checks of §1):** all fifteen files, 7579 lines:
  `pipeline_common.py` (211), `pipeline_onehot.py` (184), `pipeline_woe.py` (284), `fold_procedure.py` (478),
  `runner.py` (944), `scorer.py` (553), `artifacts.py` (316), `test_models_import_origin.py` (18),
  `test_models_pipeline_common.py` (217), `test_models_pipeline_onehot.py` (652), `test_models_pipeline_woe.py` (479),
  `test_models_fold_procedure.py` (877), `test_models_runner.py` (1203), `test_models_library_checks.py` (732),
  `test_models_s8_study.py` (432).
- **Read in full (item B, from `git show` at the Pha 7 commit):** `docs/18-phase-3-model-code.md` (208 lines) and
  `docs/evidence/18-phase-3-model-code/evidence.json` (904 lines).
- **Read in full (item E, from `git show main:`):** the contract (605 lines); the STEP 3.2 plan (105 lines). **Read in
  part:** the PHASE 3 plan §3, §5 (the STEP 3.2 card), §11, §16 rows OD-P3-3, OD-P3-107, OD-P3-108 and OD-P3-116 to
  OD-P3-130 (found by a line search for their IDs), §17; the protocol §6, §7, §8, §9, §10, §17, §18, §19, §21.
- **Read in full (item C):** `s32p-review-report-draft-01.md` (the form of this report);
  `pha7-proof-tests-copy12-draft-02.md`; `pha7-proof-m10-access-scan-draft-03.md`; `pha7_m10_access_scan_r2.py` and
  `pha7_copy_tree_check_r2.py` (read, never run); `pha0-preflight-record-draft-04.md`; `ag2-record-draft-02.md`;
  `pha7-l4-impact-evaluation-draft-01.md`; `pha7-bins-check-draft-01.md`; `pha7-name-list-12-f4b35a1abe6f.txt`;
  `decision-sheet-2026-10-28-draft-10.md`. **Read in part:** `pha7-record-draft-05.md` (§2, §4 to §6, and its
  headings and total lines by a line search); `decision-sheet-2026-10-27-draft-18.md` and
  `decision-sheet-2026-10-27-draft-21.md` (lines 1 to 30); the ten earlier proofs P1-R to P6-R by their copy-command
  and name-list lines (a line search for `git archive`, `tar -tf` and `name list`); `pha5-record-draft-04.md` and
  `pha6-record-draft-03.md` by their result lines `fail`, `as registered: no` and `above the limit: yes` (a line
  search); the other thirty-one listed decision sheets by the lines that hold a proof SHA-256 (a line search for the
  fourteen proof values, draft 35 and draft 36 excluded). **Hashed only:** the other records of item C
  (`pha1-record-draft-06.md`, `pha2-record-draft-03.md`, `pha2-record-draft-05.md`, `pha3-record-draft-01.md`,
  `pha3-record-draft-04.md`, `pha4-record-draft-01.md`, `pha4-record-draft-06.md`, `pha5-record-draft-01.md`,
  `pha5-record-draft-03.md`, `pha6-record-draft-01.md`, `pha7-record-draft-01.md`, `pha7-record-draft-08.md`,
  `ag1-record-draft-01.md`) and the two P0-J proofs; what they record is taken from the contract rows OD32-18 to
  OD32-39, which cite them with their SHA-256.
- **Read in full (item D, never run):** `structure_view_r7.py`, `test_results_table_r7.py`, `mask_numeric_r7.py`,
  `selftest_r7.py`, and the two fixed-line files. `selftest_r7.py` has no earlier recorded SHA-256; its value hashed
  here is the one the prompt gives (§6). The self-test result relied on is the Owner's own rerun recorded in OD32-2;
  the reviewer did not run it.
- **Not read:** any file under `src/` or `tests/` other than the fifteen of item A; any copy; the data and artifacts
  folders; the never-read list of contract §F; the `rtk` folder; transcripts and shell history; the two sheets named
  at the end of item C. For P6-R the acceptance line itself was not read: the review rests on OD32-24 and on sheet
  draft 37 of 2026-10-27 (lines 15 and 29), which name the SHA-256 of P6-R.
- **Limits:** the base files of `src/` and `tests/` are closed to the reviewer, so what the structure views showed
  of them (the import closure, the U-3 decisions) rests on the records of item C and the Owner's answers of §F.2 item
  6 (OD32-25, OD32-35). The behaviour of the pinned libraries is taken from the recorded test results, not re-run.
- **Reviewer deviations:** none found. Every measured command ran under `/bin/bash` with no pipe character; no
  folder was searched recursively; every line search named its files.

## 3. Results by item of F

**F.1, the data boundary: PASS.** No file of item A opens, lists or writes a path of the data folder, the artifacts
folder or the never-read list: the four pipeline and fold-procedure modules make no file, environment or process
call; `artifacts.py` and `runner.py` take every root from the caller (`run_directory`, `work_directory`, `code_root`,
`split_file`) and list only inside the run directory (`artifacts.py` lines 270 to 277 and 290 to 316); `scorer.py`
reads the PHASE 3 plan and the protocol only through `git -C <root>` on their two exact paths (lines 25, 26, 94 to
133) and the run directories it is given; the tests write only under `tmp_path`, the pytest base folder or the tree
of the run. The runner's only use of the split module is one call `splits.load_development(<Path>)` inside
`load_development_rows` (`runner.py` lines 281 to 284), imported there so that a fold-job child never imports it;
never run on real data in STEP 3.2 (S-P4-1; the runner test loads through an in-memory stand-in, lines 383 to 424,
and asserts by `ast` that the source calls `load_development` once with one argument, lines 423, 424). The runner
test (lines 799 to 814) asserts that `runner.py`, `scorer.py` and `artifacts.py` import no loading module, use no
attribute of the split module but `load_development`, hold no word `seal` or `holdout` and no string naming the two
never-read folders, and make no shell call. The `access_scan` of P7-M10 ran once on the tree of copy 12 under the
accepted proof draft 03 with the pinned driver and reported `violations in the new files: none` (evidence line 105;
`pha7-record-draft-05.md` §2; OD32-33); the driver (84 lines) keeps only the entries of the fifteen new files and
fails closed. The U-3 list holds seventeen files, the eleven marked at the name-list view of copy 01 (OD32-18,
OD32-26, Pha 0 record §3) and the six decided at proof P7-R (OD32-35); none ran, none is counted as PASS (evidence
`not_run_in_the_copy`; `docs/18` lines 91 to 111; `pha7-record-draft-05.md` §5); none of the eleven marked files was
viewed (the views of P7-R §3 are the six other base test files, the L-4 modules, G-1 and G-2, and the hygiene test).

**F.2, the copies: PASS.** Every run ran on a copy made by `git archive --format=tar -o $C/archive.tar <commit> src
tests` followed by `tar -tf` (P1-R line 12, P2-R line 11, P3-R line 11, P3-R2 line 20, P4-R2 and P4-R3 line 23, P5-R
line 24, P5-R2 line 26, P6-R lines 21 and 22, P7-R §1). The name lists and their checks are recorded per copy with
SHA-256 values equal to the contract rows: copy 02 (57 entries), copies 03 to 05 (61), copies 06 to 08 (65), copies 09
and 10 (66), copies 11 and 12 (67); each holds only `src/` and `tests/`, no `conftest`, no symlink. The Owner viewed
the name list of copy 01 before the first extraction and marked the U-3 tests (OD32-18, OD32-25), and the lists of
copies 02 and 03 (OD32-25); copies 04 to 12 were checked against the previous copy under N-P2-2 (a) (OD32-29 (5)).
The name list of copy 12 (67 lines, read) holds twenty-six test files: the seventeen of U-3, the eight new files and
the hygiene test.

**F.3, the tools of §F.2: PASS.** `structure_view_r7.py` builds its view with `ast` only, never runs the file,
refuses a declared encoding other than UTF-8, suppresses the parser's warnings, keeps function and lambda bodies out
of the module-level mode (decorators, defaults and class bodies in), shows literals as types except the string
arguments of listed calls through the mask, resolves `from` imports, lists process and environment calls apart,
masks the whole view, and on any error prints its fixed line on standard error and exits two (lines 17 to 61, 131 to
201, 204 to 243). `test_results_table_r7.py` accepts the exit codes 0 and 1 only, reads no message, traceback,
captured output or property, writes position, `classname::name` without the parameter part and outcome, counts as
letter codes, masks the whole table and fails closed (lines 18 to 21, 32 to 55, 58 to 72). `mask_numeric_r7.py`
is the mask M-B of §F.2 item 3 (NFKC per character, Nd written as ASCII digits for the prefixed rule, the
prefixed-number pattern with the adjacent-token rule, every numeric character by category, value or NFKD/NFKC form,
runs replaced by `<N>`, the result re-checked, fail closed; lines 24 to 32, 36 to 86, 89 to 99). The two fixed-line
files are byte-equal to the `FAILURE_TEXT` constants of the table tool and the mask tool. `selftest_r7.py` holds the
checks of §F.2 item 5 (every code point, the seven reference masks, the Python readers, the over-masking, the fixed
result forms and letter codes, the synthetic log, the structure view in both modes with the escape and encoding
cases, the never-executed synthetic modules, the results table); its result is the Owner's rerun of OD32-2. The
records hold no numeric character taken from tool output: the tables of evidence 18 hold letter codes and masked
names, the cause lines words only; the SHA-256 values, commit ids, times and line numbers in the records come from
the Owner's acceptance lines, git commands and the contract, which §F.2 item 4 keeps outside the mask.

**F.4, the proofs and their acceptance lines: PASS.** Each run had an accepted proof whose acceptance line names its
SHA-256 before the run: P0-J drafts 01 and 02 (sheets of 2026-10-26 drafts 02, 03, 04), P1-R (draft 09, PR-P1-1 (a)),
P2-R (draft 17; the line of draft 15/16 held a placeholder, was recorded as BLOCKED and nothing ran under it), P3-R
(2026-10-27 draft 01), P3-R2 (draft 18 A.1, 05:30 +07), P4-R2 (draft 23, the Owner's words), P4-R3 (draft 27, the
Owner's words), P5-R (draft 30), P5-R2 (draft 33), P6-R (OD32-24; the SHA-256 named in draft 37 lines 15 and 29; the
acceptance line itself not read, see §2), P7-M10 and P7-R (2026-10-28 draft 10 A.2, 19:38 +07, each with the SHA-256
of the scripts its blocks run, as S32p-2 asked). P4-R was not accepted and not run (draft 21 A.1; OD32-22). P7-R
holds every item of §E "Proof before each run" (the commands, the name list, the U-3 list, the import closure
through the structure view with the questions of §F.2 item 6, the paths and glob roots, no symlink, git only in
the tests' temporary repositories); its four blocks equal the commands recorded in evidence 18, and its predictions
equal the recorded results.

**F.5, runner isolation and storage controls: PASS, with S32b-1.** One child process per fold-job, sequential
(`runner.py` lines 797 to 852, 899 to 903); the child runs the interpreter with `-I -B`, pipes for standard input
and output, standard error to the null device, its own session, the work directory as working directory, and an
environment built from an allow-list only (`PATH`, `HOME` and `TMPDIR` set to the work directory,
`PYTHONDONTWRITEBYTECODE`, `PYTEST_DISABLE_PLUGIN_AUTOLOAD`, the five thread variables at eight; lines 44 to 55, 353
to 369, 809 to 817); the child records its environment names before any import but `os` and `sys` (lines 126 to
129, F-2 (b)); a two-hour deadline ends the process group with `SIGTERM`, then `SIGKILL` (lines 767 to 788); the work
directory must be empty after every completed job, else the job is BLOCKED (lines 904 to 908); results are
classified from the exit code, the frames, the record's status and its exact field set, never from message text
(lines 688 to 722). The scorer is a separate command that takes the repository root as an explicit argument, runs
every git command as `git -C <root>` in an allow-list environment (`scorer.py` lines 83 to 103, 524), and refuses
while S1 is open or the approval record is missing, ambiguous, revoked, stale or consumed, or the timing evidence is
incomplete (lines 355 to 427), printing one status line and never a metric (lines 516 to 549). Git runs in the tests
only in the temporary repository they create with `git init` under the pytest base folder, with
`GIT_CONFIG_GLOBAL` at the null device, `GIT_CONFIG_NOSYSTEM`, a fixed author and fixed dates, and that root is what
the scorer receives (runner test lines 881 to 935, 1172). The tests cover the allow-list, the isolated child, the
timeout, the error classification, the sixteen classification cases, the cleaned environment of every `subprocess`
call and the storage check (lines 143 to 265, 828 to 838, 870 to 878). Protocol §19.1, §19.6, §19.7 and §21.7 and
plan §11 items 1 to 7 are met. The storage check records its result but does not halt the run (S32b-1).

**F.6, prediction passing P-2: PASS.** The child writes the predictions as little-endian float64 bytes into the
prediction frame of the pipe (a duplicate of its original standard output; the file descriptor itself points at the
null device), before the record, which carries the SHA-256 of the bytes sent (`runner.py` lines 655 to 676); the
parent reads the frame into memory, hashes it with the row positions of the validation rows under §19.9 (lines 306
to 331, 832 to 835) and compares the fold-0 U and U re-run pair in memory (lines 334 to 350, 914 to 928); the
fold-train and validation rows reach the child as parquet bytes on standard input, from memory (lines 791 to 794,
807). The storage check lists any other file of the run directory, a prediction or temporary file included
(`artifacts.py` lines 290 to 316). The runner tests show the pipe, the hash, the empty work directory, a timing run
whose directory holds only the log, the manifest and the empty work directory, no numeric list as long as the
validation rows anywhere in the manifest, the comparison in memory and the serialisation of the hash (lines 281 to
364). OD32-3 is met.

**F.7, the S2, S4, binary and UD-63 code and tests: PASS, with the two neutrality rows BLOCKED as recorded.** The
sentinel is replaced by exact match (`==`) with nothing learned, before any step fitted on F (`pipeline_common.py`
lines 78 to 90; `pipeline_onehot.py` line 121; `pipeline_woe.py` line 155); the tree indicator is read from the raw
values before the replacement and named `DAYS_EMPLOYED_EQ_365243` (lines 29, 93 to 95; `pipeline_onehot.py` lines 117
to 123, 152, 153), with the A1 entry `source_predictor` `DAYS_EMPLOYED`, `kind` `missing_indicator` (lines 171, 172);
the LR branch flags it through the §6.2 missing indicator only, and the WOE branch adds no indicator. The clip
takes `numpy.quantile(..., method="linear")` of the non-missing fold-train values at 0.01 and 0.99 and computes no
bounds for a predictor with no non-missing value in F (`pipeline_common.py` lines 31 to 37, 121 to 148), applied in
the linear branch only, before imputation and scaling (`pipeline_onehot.py` lines 85 to 88, 101, 102). The fallback
binary rule is decided from the non-missing values of F per fold, with the three UD-63 cases named (lines 98 to 118),
and the binary group gets the median imputer without scaling (lines 139 to 145); the classification is recorded per
fold in the runner record (`runner.py` lines 585, 586). The tests cover the exact match, the indicator, the clip
bounds, the case-3 precedence, the per-fold classification, the linear and tree treatments of the sentinel, the
clip for LR only, the imputation under `keep_empty_features=True`, the scaling of continuous predictors only
(`test_models_pipeline_common.py` lines 110 to 183; `test_models_pipeline_onehot.py` lines 245 to 364;
`test_models_pipeline_woe.py` lines 456 to 472), and the neutrality checks at `1e-9` with the two diagnostic
solver-bound tests and the intercept test (`test_models_pipeline_onehot.py` lines 598 to 652). The failures of cases
2 and 3 at `1e-9` are the rows BJ and BK recorded under OD32-19 and OD-P3-128 and stated as a limitation in `docs/18`
and evidence 18 (R-P1-1 (1)). Contract §A item 2, protocol §6.2 and §6.4, OD-P3-116 to OD-P3-119 and OD32-4 are met.
S32b-4 notes the order of the clip and the classification.

**F.8, the column guard: PASS.** `check_predictor_columns` refuses a key, label or gender column, a repeated
predictor and a predictor outside the eligible set (`pipeline_common.py` lines 54 to 65); both preprocessors call it
in `fit` (`pipeline_onehot.py` line 83; `pipeline_woe.py` line 114); `column_guard_record` writes the
per-configuration record (`artifacts.py` lines 113 to 127), and the runner builds it for every configuration before
the run directory exists and writes it to the manifest (`runner.py` lines 879 to 885, 935). Tests:
`test_models_pipeline_common.py` lines 197 to 217; `test_models_pipeline_onehot.py` lines 168 to 188;
`test_models_pipeline_woe.py` lines 475 to 479; `test_models_runner.py` lines 480 to 501 and 316 to 318.

**F.9, the fold-train-only fitting spy: PASS.** The one-hot test spies on the normaliser, the clipper, the
classification, the encoder, the imputer, the missing indicator and the scaler, and asserts for the linear branch
that each was fitted on the fold-train rows only, with no validation-only value and no sentinel, and for the tree
branch that only the normaliser and the encoders were fitted; a transform adds no fit (lines 367 to 447). The WOE
test spies on the binning, the normaliser and the mapping and asserts the rows of the non-missing fold-train
values, no validation value, and mapping counts equal to the fold-train class counts (lines 316 to 359). Every step
of contract §A item 3 is covered in both branches.

**F.10, the §8 weights and sampling (M4): PASS.** `class_weights` gives negatives 1 and positives n_neg / (4 n_pos)
from the training partition; oversampling adds ceil(n_neg / 4) − n_pos positives with replacement after every row in
order; undersampling keeps every positive and min(n_neg, 4 n_pos) negatives without replacement, sorted; each
resampling draws from a new generator seeded 42; the weights reach only the last step of a pipeline
(`fold_procedure.py` lines 63 to 133). The tests cover the weights, the orders, the errors, the resampling after the
inner split, the weights reaching every estimator, the LR integer weights against duplicated rows within `1e-9`
(D-P2-1 (a)), the recorded booster lines (D-P2-2 (a)), the identical WOE tables with and without weights and the
weighted bootstrap of the forest through `estimators_samples_` (`test_models_fold_procedure.py` lines 191 to 393).

**F.11, WOE leakage (M3): PASS.** The mapping follows protocol §7 (α = 1, the smoothed distributions, WOE and IV,
the degenerate-F error; `pipeline_woe.py` lines 44 to 83), the W0 cases give WOE 0 and are counted per fold (lines
207 to 253; recorded by the runner at line 588), the binning is `KBinsDiscretizer(subsample=None)` with quantile
bins and the registered default of `quantile_method` (line 165; D-P2-4 (a)), the selection ranks by fold-train IV
with ties in the configured order (lines 189 to 205; D-P2-3 (a)), and a numeric value with no fold-train value to bin
it raises (lines 233, 234; D-P2-6 (a)). W-T1 to W-T13 are present (`test_models_pipeline_woe.py` lines 125 to 301),
W-T2 and W-T4 also on a `__RARE__` bin with no bad row at `c_min` = 50 (lines 155 to 169), the leakage test W-T10
with changed validation rows (lines 238 to 253) and the spy (F.9).

**F.12, the F1 procedure (M5): PASS.** The inner split, N_max, patience, the recording callbacks, the stop
confirmation K1 to K7, rule L-b, the refit with exactly n_best rounds, the scopes of §9.4 and the seeds follow
protocol §9 and §10 (`fold_procedure.py` lines 22 to 60, 272 to 478); the LightGBM n_run is the length of the
inner-validation list of the stopping metric in `evals_result_`, the source of version 6 §9.3 (lines 437 to 439;
OD-P3-129; the fix commit changed only this file, OD32-28); the tree preprocessing is fitted once on F and the inner
split is made on that matrix (D-P3-1 (a); `runner.py` lines 571 to 583). F1-T1 to F1-T11 and the determinism tests
are present (`test_models_fold_procedure.py` lines 462 to 877), including the LightGBM negative control for the
evaluated metric list (lines 858 to 871).

**F.13, A1 and the fitted-step record: PASS.** The identifiers hash is the SHA-256 of the sorted int64 identifiers,
repeats kept, and a fitted step records its name, row count and that hash (`artifacts.py` lines 99 to 110); the
runner records every preprocessing step with the fold-train identifiers, the estimator with the same, and for a
booster the inner fit and the refit with their own rows (`runner.py` lines 504, 530, 537, 580). A1 refuses the key
column as a source, a source outside the eligible set, an excluded source, an unknown kind and a category on a
column that is not one-hot (`artifacts.py` lines 146 to 180); the S2 indicator entry is present (F.7). The A2 check
enforces constraints (1) to (5) of §21.5, the eligible count taken from the configuration's eligible list and a K
above it failing (lines 191 to 231; R-P4-1 (b)). Tests: `test_models_runner.py` lines 504 to 539 (the record, every
step with the fold-train rows), 542 to 593 (the column map with the sentinel entry and never the key column), 596 to
678 (the WOE tables and their constraints).

**F.14, the library-check and S8 records: PASS.** The tests write only the R-C forms of contract §A items 4 and 5
(`test_models_library_checks.py` lines 219 to 238 and 398 to 413, which assert that no label holds a numeric
character; `test_models_s8_study.py` lines 106 to 148 and 339 to 344), each test asserting its own all-yes or
expected value so that a differing behaviour fails the test. The records hold the same lines, words only:
`pha5-record-draft-04.md` lines 166 to 177 (the two LightGBM checks, `fail`, with the `as registered: no` lines) and
`pha6-record-draft-03.md` lines 164 to 189 and 332 to 338 (the RF float-share setting, checks one and two `fail` at
`minus fifteen`, not above the limit; the S-i setting, check five `fail` at `minus one`, above the limit); evidence
18 repeats them as the cause lines of runs one and three. The two BLOCKED LightGBM checks are recorded BLOCKED with
G-P5-2 (a) and G-P5-3 (a) (OD32-23; `docs/18` M7), and the two S8 results that differ from the registered
expectations are recorded as such, the expectations unchanged and S8 AWAITING EVIDENCE (OD32-24; `docs/18` M8 and
"Limitations").

**F.15, no early-stopping score: PASS.** The recorders keep iteration, best iteration, metric name and data-set name
only; the fold record holds counts, records, metric names, row counts, the refit model and the predictions, never a
score; the inner model is deleted (`fold_procedure.py` lines 280 to 336, 447 to 461); the child record has a fixed
field set with no score field, and a record with any other field set is a protocol error (`runner.py` lines 106 to
119, 708, 709). Tests: `test_models_fold_procedure.py` lines 496 to 503, 731 to 735, 841 to 844;
`test_models_runner.py` lines 717 to 761, which reads the inner AUC curve in memory and asserts that no value appears
as text or as a little-endian double in any file of a fold-artifacts run.

**F.16, the L4 impact evaluation: PASS.** `pha7-l4-impact-evaluation-draft-01.md` names its sources within §F.1
only, the STEP 2.5 contract not read, lists six controls on the column names independent of G24, evaluates them and
their limits, and changes no code of STEP 2.5; its §3 and §4 are the `docs/18` section (lines 134 to 162) and the
evidence item `l4_impact_evaluation`; the Owner's reading P7-L4 (a) is recorded there and in OD32-38.

**F.17, evidence 18 and `docs/18` against the records: PASS, with S32b-3 and S32b-5.** The gates table states each
gate result, exception and limitation as the contract rows record them (OD32-18 to OD32-24, OD32-32 to OD32-35,
OD32-39): M2 BLOCKED on rows BJ and BK; M5 PASS at the fix commit, BLOCKED kept at the earlier one; M6 PASS at the
runner fix, BLOCKED kept at the test fix; M7 BLOCKED on the two LightGBM checks; M8 PASS under its row with S-d and
S-i stated; M9 FAIL with the six exceptions; M10 in three parts; M11 and M13 PENDING; M12 PASS. The full-suite
section equals `pha7-record-draft-05.md` §3 to §5 and sheet draft 10 A.3 (four runs, exits one, zero, one, zero;
totals LZ + C, R, T + C, E; the six rows with their earlier records; the seventeen U-3 lines; the hygiene rows LI to
MC). The commands of evidence 18 are the blocks of the accepted proofs. The obligations table maps to passed rows of
runs one and four. The limitations are those of OD32-31 and OD32-38, the diagnostic lines those of OD32-20. The M10
section cites `pha7-record-draft-05.md` §2, which is the P7-M10 run. No statement was found that items A, C and E do
not support. The evidence entry `contract` names the AG-1 text of the contract on `main` at the time of the Pha 7
commit, since superseded by the AG-2 rows, consistent with its date.

**F.18, anything else: one NON-MATERIAL, four OBSERVATIONS.** Nothing in the fifteen files reads, writes or shows
what the contract forbids, gives a false PASS, changes a registered decision or makes a result irreproducible:
every tolerance, seed and fixed setting is the registered one (`1e-9`, 42 and 43 only in the S8 seed check, N_max
5000, patience 100, `c_min` 50, the class ratio 4), the library versions are recorded in the manifest, the threads
are fixed, every test asserts its result, and no test opens an input file. The findings are in §4.

## 4. Findings

### S32b-1 — NON-MATERIAL; not a rule-4 finding

- **File and lines:** `src/models/runner.py` lines 929 to 944 (the manifest), 904 to 913 (the halt), 940 (the
  storage check); `src/models/artifacts.py` lines 290 to 316.
- **Evidence:** `run_fold_jobs` computes `storage_violations` once, after the last job, and writes the list into the
  manifest; a non-empty list does not set `halted`, gives no job or run a BLOCKED status, and raises nothing, while
  the halt of the run reads only the job statuses and the re-run comparison. The per-job check covers the work
  directory only (a file left there blocks that job). A prediction, model or temporary file written anywhere else in
  the run directory would therefore be recorded and the run still reported with every job `completed` and `halted`
  false.
- **Why not MATERIAL:** in STEP 3.2 nothing runs on real data; every runner test asserts `storage_violations == []`
  (`test_models_runner.py` lines 183, 196, 278, 311, 756), so no result rests on an unchecked list; the manifest
  exposes any violation; protocol §19.7 and plan §11 item 6 state the rule and require the check, not the halt. The
  gap is in how the run outcome carries the check, which the STEP 3.3 contract can close before the first timing
  run.
- **Remedy:** the STEP 3.3 contract states that the launcher and gate G-a treat a non-empty `storage_violations` as
  a BLOCKED run; or, in a later code change with its test, the runner sets `halted` and a run status when the list is
  not empty. No change to the STEP 3.2 outputs is needed for this finding.

### S32b-2 — OBSERVATION

- **File and lines:** `src/models/scorer.py` lines 470 to 496; `src/models/artifacts.py` lines 290 to 316; protocol
  §21.2; OD32-31 item O-1.
- **Evidence:** the scorer scores the file `oof-predictions.parquet` listed in the run manifest of a U scoring run,
  while the storage check of `artifacts.py` would list that file as a violation and no writer of it exists yet (O-1
  is carried to the STEP 3.3 contract). Nothing of STEP 3.2 is wrong by it; the STEP 3.3 contract needs the writer,
  the `output_kind` and margin columns of §21.2, and an allowed-file rule for the U scoring run.

### S32b-3 — OBSERVATION

- **File and lines:** `docs/evidence/18-phase-3-model-code/evidence.json` lines 885 to 890.
- **Evidence:** the field `register_row_commit` holds the value of the "Commit" column of the version 6 row of PHASE 3
  plan §17 (the commit of the protocol text), while the row itself was added at the commit OD32-28 names. The value
  is right; the name can be read as the latter. A later evidence version could name it `protocol_commit`.

### S32b-4 — OBSERVATION

- **File and lines:** `src/models/pipeline_onehot.py` lines 86 to 89.
- **Evidence:** in the linear branch the clipper is fitted and applied before `classify_numeric_predictors`, so the
  per-fold binary classification of the three clipped predictors reads the clipped values. Protocol §6.2 defines the
  rule on the non-missing values of F and §6.4 places the clip before imputation and scaling; neither fixes the
  order between the clip and the classification. No effect for day-count predictors; a note for the STEP 3.3
  contract if the Owner wants the order stated.

### S32b-5 — OBSERVATION

- **File and lines:** `docs/18-phase-3-model-code.md` lines 83, 86, 98, 106; `evidence.json` lines 132, 150, 158, 166.
- **Evidence:** the names of the S8 test file and of two U-3 files show with their digit masked, as §F.2 item 4
  requires for records taken from tool output; the contract rows OD32-26 and OD32-35 and P7-R §2 hold the names in
  full. A reader of the evidence maps the masked names through the contract; the thesis chapter should use the
  contract's names.

## 5. Verdict

**PASS WITH CONDITIONS.** No MATERIAL and no rule-4 finding: the fifteen files open no path of the data folder,
the artifacts folder or the never-read list, fit every step on the fold-train rows only, pass the predictions
through a pipe and hash them in memory, record no early-stopping score, keep every registered tolerance, seed and
setting, and the records of items B and C state every gate result, exception and limitation as the contract rows
record them. Conditions:

1. The Owner decides S32b-1 under OD-P3-107 item (7) and records it with its destination (the STEP 3.3 contract) in
   a confirmed record before AG-3.
2. The OBSERVATIONS S32b-2 to S32b-5 stay in this report; the Owner may order any of them into the STEP 3.3
   contract or a later evidence version.

M11 is the Owner's to decide; this report finds no open MATERIAL or rule-4 finding.

## 6. SHA-256 of the files read or hashed

Item A, in the repository working tree (each read in full; commit and clean-tree checks in §1):

| File | SHA-256 |
|---|---|
| `src/models/pipeline_common.py` | `436eb40f9ec7fa6c8e8af449bdbcd825b586fd31a19d3e36d8152c5a2ab4f35f` |
| `src/models/pipeline_onehot.py` | `a4baeeb7884ed7b963a4f98a4612d0e610c7b01d9de0d9174b984e2daa1b8ee2` |
| `src/models/pipeline_woe.py` | `a525d978f1c39d9837449dc9a92012bf54874cfb9d5500be8d85f48a080cfe5e` |
| `src/models/fold_procedure.py` | `c261711dbb9f41425d048edff4c4f7a2164ad85dd98405194ae78500472e8317` |
| `src/models/runner.py` | `f9b85ad26a683fdb9537bc092a8e7ade81deb7f27e6fdf347f657c2a9737954b` |
| `src/models/scorer.py` | `105544d5a95a1cf206a0f329b11042fc892935dbc537db4e6c8b21c3d7302274` |
| `src/models/artifacts.py` | `7428dd2409d9ba86e92d751d18dda936eaec824349ad110b210f6885b0cb291e` |
| `tests/test_models_import_origin.py` | `26d8c4af6b56e0b942a53e6f8b692cd150166beb1798078d7511d946ad51336d` |
| `tests/test_models_pipeline_common.py` | `639d27c8a11632c882828fc38059e364b12066f79dd96487921a23b8f202fb3a` |
| `tests/test_models_pipeline_onehot.py` | `53ed2b83270b328736bbd300055ad1273ddc423150fb26c4d5ac9814e527601e` |
| `tests/test_models_pipeline_woe.py` | `76679da43c6d92b0ff6ebff566e6822af12d7535cdb7b87f05a52db6c04e391d` |
| `tests/test_models_fold_procedure.py` | `c508f567c4ef4a15177fbe84c49784af736fe90e1f0ad332dbb9a26d4d64b55d` |
| `tests/test_models_runner.py` | `f743d4fc09b39a0321fbac08224d1a90d7673173fdaaddd784caf668941c85a7` |
| `tests/test_models_library_checks.py` | `6b6a54a417f7fadb0ac5923f8801ca2fd380490ca22400cee48350b2a0bcf376` |
| `tests/test_models_s8_study.py` | `9bf630188e605bc1a86f9c136b77fa7538b1eb671a6effe08c24eebcd03eb6f8` |

Item B, `git show` at the Pha 7 commit (each read in full):

| File | SHA-256 |
|---|---|
| `docs/evidence/18-phase-3-model-code/evidence.json` | `b54f1085969eb0f197c3d90bec7a9a3df7c228cbdd740744f5bedec30149a3f5` |
| `docs/18-phase-3-model-code.md` | `785712246b31eeb4ad1ae2fae1450b282b2c614802a66f9e59cbb7c3fc3b5334` |

Item E, `git show main:` in the folder of the PHASE 3 plans:

| File | SHA-256 | Read |
|---|---|---|
| `execution-contract-step-3-2.md` | `2848e6a42e8af33c048f1c8fc426e44e8e88431e0541e06ab21b5d274c71a677` | in full |
| `execution-plan-step-3-2.md` | `3457acd575f595cf41cee79aa38a6d1fa2dc588de9e0c9f4f9b055838adfa6bc` | in full |
| `execution-plan-phase-3.md` | `6129aaa83342671766876ceb6ac93f5d0e2b8568fd41621b8bd0345efa77aade` | in part (§2) |
| `protocol-phase-3.md` | `7ae0707f895f39dee4e4ec8e5c3b92bafac28c6c583750fa7875205f65490fb3` | in part (§2) |

Item C, in `step32-execution/` (F = read in full; P = read in part, as §2 states; H = hashed only, or hashed and
searched for the lines §2 names):

| File | SHA-256 | Read |
|---|---|---|
| `pha0-proof-junitxml-synthetic-draft-01.md` | `8e00231a38349ceea5e0b7a9385f6464f9a06d4b9ecd2556ee19346a35a289e9` | H |
| `pha0-proof-junitxml-synthetic-draft-02.md` | `475fc1cbe92303564b2960c1eecffac412a16be1df78e4f94f2cbdcf16223ebb` | H |
| `pha1-proof-tests-copy02-draft-01.md` | `2bb11142774b0e93753498cd8ad9a2834beee57db2963e71549423ef4b4a1d1d` | P |
| `pha2-proof-tests-copy03-draft-01.md` | `d2527a2a39088046c50a00ad7f08a4e44756a4287d4aa218cb353e107e10eb99` | P |
| `pha3-proof-tests-copy04-draft-01.md` | `8c602375fe46861d2a642a38e55a8af17d3e55326c5ad65d4a6bf93bc04cfe15` | P |
| `pha3-proof-tests-copy05-draft-01.md` | `13f4f6770606b564091bee5bdc79475b48b3def7039764b289e6df305babc4af` | P |
| `pha4-proof-tests-copy07-draft-01.md` | `4f0312f4586d036eb3bf268665d5f91b7857d328ac3f806d60a3d0f7dcaa7c08` | P |
| `pha4-proof-tests-copy08-draft-01.md` | `42866f63627d550dd1f27cdde4007e3e3a6a2b079b1b351fa69bb9c5836f83f9` | P |
| `pha5-proof-tests-copy09-draft-01.md` | `dd6a8d21be841ad0ed5c245be583b8bf99d0fa2447a61fcc233f2bcff994278d` | P |
| `pha5-proof-tests-copy10-draft-01.md` | `d7a126b5cf7c53cd67c77d361f728abb68e2f63531620a83b54bb26c1260e9d6` | P |
| `pha6-proof-tests-copy11-draft-01.md` | `84c5473452b4052ab5514c072b9214f8a6f1e115936ff9fd473c817b48e5553b` | P |
| `pha7-proof-m10-access-scan-draft-03.md` | `950434dd95594bdd5365a640f1a1d32a883fe4b13f158dd49f288e04591db8b5` | F |
| `pha7-proof-tests-copy12-draft-02.md` | `e64cdd95da680d9a0d484714ff50647339661c92086a80ddaf144d4b323f35f5` | F |
| `pha7_m10_access_scan_r2.py` | `d77c4a5e84ea2771660ac2ff429094e58c8e9d312dff748fcb5564fa7e9817e2` | F |
| `pha7_copy_tree_check_r2.py` | `080bd40e8a7e1600aefc56e5e985acc46277cba9284609f0eeba6243a725355b` | F |
| `pha0-preflight-record-draft-04.md` | `5d05d365a23b12c5706d9a563128e0b8c021755fd80ae747086eb1cac109c599` | F |
| `pha1-record-draft-06.md` | `5792a96d68a85e6d60ff98c0ec6d3dc9dfcf757936e9847bb1a5d0cca6c6e9a9` | H |
| `pha2-record-draft-03.md` | `eebc22d6d866087d47015c9dcb36f8ac6ecf2d6d095ae66aa1933f7be43c7075` | H |
| `pha2-record-draft-05.md` | `f30ffb73144a912c4743f46c6eb348f83f36741594458384693e3aa0b57a950d` | H |
| `pha3-record-draft-01.md` | `ee2fe411ab92653768b63d2c78eb62f7692a80f0dad63d783d4d0eb172827798` | H |
| `pha3-record-draft-04.md` | `7eef65bc7e4a6d914490d6eb17b49fb64eadf3e4d43996f42627a17cf500bee2` | H |
| `pha4-record-draft-01.md` | `18cd1e07f1dda77b355c675e9d8f5c856b2ad1f5577c0471cf9c18330a6fb8f0` | H |
| `pha4-record-draft-06.md` | `e84c3545d24844624c0c03e1e4d34fea316397d2be057f9e252ba5758f831657` | H |
| `pha5-record-draft-01.md` | `e7da27b271fbcc54ccfff04c7fa55b681bd54f930aed0323b2bdfe6a64211088` | H |
| `pha5-record-draft-03.md` | `b0d5b080bf77e53864d159731144d77cf26757ecf44acf1476659395f3044487` | H |
| `pha5-record-draft-04.md` | `e31dc114ff1987586bcf043e61c6c55e512e3e741ad0ad8d12b50460111d1875` | P |
| `pha6-record-draft-01.md` | `9ebbe8b34617d58f98d3815c2ac3d0460190aae048bf27bfc8ffcaa931c6916b` | H |
| `pha6-record-draft-03.md` | `900764704010d3a97522dc18e0f13dbb2fdccdcd1b50edc1cba476df3bb217fc` | P |
| `pha7-record-draft-01.md` | `5ca1b40bc871f34680f32a56bd4102c5aaa1f935aa5209690cf7ab61667a35b8` | H |
| `pha7-record-draft-05.md` | `a220dff5127ea201ca89febf149feaa1eb3070350818529ce8b88ee23b39d7c9` | P |
| `pha7-record-draft-08.md` | `abeaa8952639c51564bf7f648c78e8bdfa3401be6c8b4f331a66abe7a87ac25f` | H |
| `ag1-record-draft-01.md` | `6a6f9723ebe9260dbd78198beec595be20f15351294da59075d3fb61e49deb9d` | H |
| `ag2-record-draft-02.md` | `a55778eb0d0a34577c6d116260e6f309a40901ef237819d640ca8332e9a560a0` | F |
| `pha7-l4-impact-evaluation-draft-01.md` | `47354a41ea1c7f36e78e6d270db92897263590cbf054a6926c44827975c469e2` | F |
| `pha7-bins-check-draft-01.md` | `8f94c53a8861583d4c034fa5553e4a966e704b085295087bf3a6706f7baa5bfc` | F |
| `pha7-name-list-12-f4b35a1abe6f.txt` | `d3abff80f10061b0da7fee618b4472900f470354c7e9e8a032b0b47a3e629d08` | F |
| `s32p-review-report-draft-01.md` | `54656424c2938931fc88450aeb02ca2bb8cda0f75081e396b1e188483b35bffb` | F |
| `decision-sheet-2026-10-26-draft-02.md` | `a6c148601db8b8fade8070a6309a26f471f33d2c753f5fcfa99db5fde052b0a0` | H |
| `decision-sheet-2026-10-26-draft-03.md` | `b4e9a73cbfab74c070efcc6e2ae770b864468e87bd15cab026be4c8d0966160e` | H |
| `decision-sheet-2026-10-26-draft-04.md` | `28d67b91bcee2ee4f8a191449acf4d2f2d342427e785b8356d21c8d1f882a64c` | H |
| `decision-sheet-2026-10-26-draft-09.md` | `75ed8a8a778860bafd2dd90869ce0103984125b8ab787da74d471f453797e6d4` | H |
| `decision-sheet-2026-10-26-draft-15.md` | `f09f582aa8b41ec043a2493f26a06a8ef0b0393e8d2f4153ec38a5d22331299e` | H |
| `decision-sheet-2026-10-26-draft-16.md` | `8b8ec930faab622373c316f323372ede9838968ce7948872f91491ef20f36dce` | H |
| `decision-sheet-2026-10-26-draft-17.md` | `9e9ef11b85e70c3e4b9b10aeaacbd30ee8388dfd98a82608c4a9b0ec1ab45e81` | H |
| `decision-sheet-2026-10-26-draft-21.md` | `af84cd1494fa81ad3991745b0a2caf64b9cf0afafb5988427cd58eb634432f43` | H |
| `decision-sheet-2026-10-27-draft-01.md` | `f34b64095b8edd5b37620bfc9f5ccb7b24d30e7b175e55207f0da9da2f876649` | H |
| `decision-sheet-2026-10-27-draft-06.md` | `39acac463fa566e08bcc5e0ca3c6fafebf46989d194724a5cd5c4aa555a24ddc` | H |
| `decision-sheet-2026-10-27-draft-16.md` | `f2ee9d5049c8613d639f3bade4bd14719a55cb7c791e05f7fa7f520f4f382665` | H |
| `decision-sheet-2026-10-27-draft-17.md` | `872acf73633fcf1a050fd7ad2ea6fd016e486c247022f4df5c6c08a03376c1d9` | H |
| `decision-sheet-2026-10-27-draft-18.md` | `3653103d0b172b3732b17e106248eb62237f2a4313b70c04ee146f1263aed96b` | P |
| `decision-sheet-2026-10-27-draft-19.md` | `74e3a9197d24e004db44dfc2c533a89e3c979db4c78eb703ef0d49c48a1e22dd` | H |
| `decision-sheet-2026-10-27-draft-21.md` | `c3b721f3b2da78fa09bd1f57c86a2d23d78b355533f48e45e8f124777cbeddfe` | P |
| `decision-sheet-2026-10-27-draft-22.md` | `b72ba4488a6b73ccd6bc83d2e21b8302dfe3e1942b0a8c53dd5af82cc913549a` | H |
| `decision-sheet-2026-10-27-draft-23.md` | `5f55922a160f48b82bf8aafe62f92606970905e4837f3be7552d900f7ddf9ebb` | H |
| `decision-sheet-2026-10-27-draft-25.md` | `01665acb777472d2fe37abbfef0da6e10d1655022ddf4a3fd05f6fee609c8783` | H |
| `decision-sheet-2026-10-27-draft-26.md` | `5561336d7d89e986904a2814d6fc4cf1ece643e5a25a385701685cabd45fa092` | H |
| `decision-sheet-2026-10-27-draft-27.md` | `e72f7d9765aef861e692fa9c2a098525d2684428982f02d3bf925c282cfcf530` | H |
| `decision-sheet-2026-10-27-draft-28.md` | `facc5d1c234108cdab45de08714f683307b6ecc0427e0608ed98ad67e91c7b4c` | H |
| `decision-sheet-2026-10-27-draft-29.md` | `dd7ecfd7ffd9cb9a1b164eb63dde9113db623a0e72df463afd04f208bb4a6bca` | H |
| `decision-sheet-2026-10-27-draft-30.md` | `9713064b6ca94c495bd03a5998aa21bfade0ec58d77de55d722c969ca6c738af` | H |
| `decision-sheet-2026-10-27-draft-31.md` | `675c0297e6c71b8cab7fbd7016dbd11aafd94dbbc0e1122621c4229c2864c51e` | H |
| `decision-sheet-2026-10-27-draft-32.md` | `f0feea3d5af36461385ae96b71bb3f731c6b9a162c2e88c4a8606362fa6815ec` | H |
| `decision-sheet-2026-10-27-draft-33.md` | `d553c6714012d2b8e5b8b71443a7e9f23a3863e2ed785226dcf547b3063981b7` | H |
| `decision-sheet-2026-10-27-draft-34.md` | `1fd6515a62a476e2d3250413a2d562920becb8cbd91462c1a954b725c17ac7ad` | H |
| `decision-sheet-2026-10-27-draft-37.md` | `73aff38782c3e09fa8a9182d09204421ca4e2ead1bf0d9c178a5fb806245ca35` | H |
| `decision-sheet-2026-10-28-draft-09.md` | `f121517fa9d9b6df4f4f7c4dc9f8e686a0414bd5e3548f972f3760e1930c2b72` | H |
| `decision-sheet-2026-10-28-draft-10.md` | `4b2dc049f999a94faa729e6ffa8179cdcd4f24eaeadec54ef8acf46646fdaa87` | F |
| `decision-sheet-2026-10-28-draft-15.md` | `0deee262d3b276bf5d6afc1d869340241119b44347ed462065512ee678d9d59b` | H |

Item D (the tools in `step32-contract-r7/tools-rev3/`, the fixed lines in `step32-execution/`; each read in full,
none run):

| File | SHA-256 |
|---|---|
| `structure_view_r7.py` | `f5a0bb64a9b8ad0e3cfe686d59c04903ea079d2d61edd6e9208f904e45debadb` |
| `test_results_table_r7.py` | `9a7b7361bbcea2577b46846d920f5b0b4bedd21eaa1735a936dedc3928aa6eeb` |
| `mask_numeric_r7.py` | `7999162b73f501d2f46ca97479fd8ab3706a40486628b4cc6f5abee7f619ef6b` |
| `selftest_r7.py` (no earlier recorded value; see §2) | `b74ad033ca2f3ca023a27630f90b5cc0cdd88f12356ed0ef0c87d213175335bf` |
| `fixed-line-table-tool-r7.txt` | `81b272ebe1f6c8b30fd10c8d842632b68fe5954fbd916f547d5d229510e6abff` |
| `fixed-line-mask-tool-r7.txt` | `f91b31a915d568059179b922a32feb22a1e1bac2e969e6b51502b31626eabfa1` |

**This report:** a file cannot hold its own SHA-256; the reviewer computes it after the write and gives it to the
Owner in the closing message, with the path.

## 7. Open questions for the Owner

- S32b-1: should the STEP 3.3 contract close the gap at the launcher and gate G-a (no code change), or should a
  runner change with its test be made before the timing run?
- S32b-2: the OOF writer and the allowed-file rule of the U scoring run (O-1) are not in STEP 3.2; the reviewer
  assumes the STEP 3.3 contract covers them.
- The acceptance line of P6-R lies in the two sheets the reviewer was told not to open; the review relies on
  OD32-24 and the SHA-256 named in draft 37 of 2026-10-27.
