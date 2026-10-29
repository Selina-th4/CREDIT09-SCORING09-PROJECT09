# STEP 3.2 — Pha 5 record (draft 01: library-check tests written and committed; fix of R-P5-1 written; turns 1 and 2)

**Status:** written by the implementer on 2026-10-27 at 19:39 +07 (`date` before the write: 19:39:50), in the session
"Step 3.2 pha 5", under the Owner's messages headed "Owner, 18:57 NGÀY 27/10/2026" (kickoff of Pha 5) and "Owner, 19:35
NGÀY 27/10/2026" (decisions E1-P5 to T2-P5). The first test file is committed by the Owner at
`7b77c5fc491de026c029b3de5b5ceeb15ffdaabb`; the fix of R-P5-1 (b) is written in the working tree and not committed. No
copy was made, no proof written, no test run; gate M7 is not evaluated. The Pha 5 gate line (G-P5) is the Owner's.

## 1. Checks at the start of each turn

| Turn | `rtk` hook check (own command) | M1 at the branch head (contract §D form) |
|---|---|---|
| 1 (about 19:00 +07) | `wc -l` on `pha4-record-draft-06.md` and `decision-sheet-2026-10-27-draft-28.md`; last line `267 total`; exit 0 | PASS at `5c4db9df3e0c44b66063609ec0b637d2691ed652` |
| 2 (about 19:36 +07) | same command; `267 total`; exit 0 | PASS at `7b77c5fc491de026c029b3de5b5ceeb15ffdaabb` |

M1, both turns, by a script in the session scratchpad (`m1_check.py`) running `git rev-parse --abbrev-ref HEAD`,
`git rev-parse HEAD` and `git show <ref>:<path>` for `main`, `91b7e3eb0f1ef35783df253f50ce9765857a9641` and the branch
head: protocol `7ae0707f895f39dee4e4ec8e5c3b92bafac28c6c583750fa7875205f65490fb3` and PHASE 3 plan
`6129aaa83342671766876ceb6ac93f5d0e2b8568fd41621b8bd0345efa77aade` at all three; §17 the same at all three
(`e711412227488fb621778ee6eb168a1a998ee08e3e6fbfb70513710bb2246163`); latest §17 row version 6, register SHA-256 equal
to the protocol. Exit 0 both times.

Base documents checked in turn 1 by a script (`sha_check.py`, exit 0), all ten equal to the Owner's values:

| File | SHA-256 |
|---|---|
| contract (`git show main:`) | `e56dd123e70266aa705d46fa1af7282161f4b1b91651b6eb6e90030f50719804` |
| STEP 3.2 plan (`git show main:`) | `3457acd575f595cf41cee79aa38a6d1fa2dc588de9e0c9f4f9b055838adfa6bc` |
| protocol (`git show main:`) | `7ae0707f895f39dee4e4ec8e5c3b92bafac28c6c583750fa7875205f65490fb3` |
| PHASE 3 plan (`git show main:`) | `6129aaa83342671766876ceb6ac93f5d0e2b8568fd41621b8bd0345efa77aade` |
| `pha1-record-draft-06.md` | `5792a96d68a85e6d60ff98c0ec6d3dc9dfcf757936e9847bb1a5d0cca6c6e9a9` |
| `pha2-record-draft-05.md` | `f30ffb73144a912c4743f46c6eb348f83f36741594458384693e3aa0b57a950d` |
| `pha3-record-draft-04.md` | `7eef65bc7e4a6d914490d6eb17b49fb64eadf3e4d43996f42627a17cf500bee2` |
| `pha4-record-draft-06.md` | `e84c3545d24844624c0c03e1e4d34fea316397d2be057f9e252ba5758f831657` |
| `decision-sheet-2026-10-26-draft-21.md` | `af84cd1494fa81ad3991745b0a2caf64b9cf0afafb5988427cd58eb634432f43` |
| `decision-sheet-2026-10-27-draft-28.md` | `facc5d1c234108cdab45de08714f683307b6ecc0427e0608ed98ad67e91c7b4c` |

## 2. Reads

| Source | Grant | Scope read |
|---|---|---|
| the contract and the STEP 3.2 plan (`git show main:` copies in the scratchpad, SHA-256 checked) | §F "Read" | whole files |
| `protocol-phase-3.md` (same) | L-1 | whole file |
| `execution-plan-phase-3.md` (same) | L-2 | headings; §5 STEP 3.2 card; §15 rows UD-14 to UD-61; §16 rows OD-P3-65, -71, -76, -88, -128, -129, -130; §17 |
| `requirements.txt` | L-6 | whole file |
| the six base records of the kickoff | the implementer's own records | whole files; `pha1-record-draft-06.md` only in turn 2 (P5-D3) |
| `commit-set-pha4-draft-01.md`, `pha4-record-draft-01.md`, `pha2-record-draft-01.md` lines 20 to 49, `pha0-preflight-record-draft-02.md` lines 36 to 50, `backup-guide-2026-10-23-draft-01.md` | the implementer's own records | the forms of the commit set, the reads table and the backup |
| files created on the branch, under OD32-14 (§2.1) | OD32-14 | whole files |
| the installed libraries, outside the repository (`/Users/tranhien/venvs/credit09-py312/lib/python3.12/site-packages/`) | not a repository file (as Pha 2) | §5 |
| names only | — | `step32-execution/`, the drafts root, the backup clone root |

Not read: any other file under `src/` or `tests/`; `tests/test_code_hygiene.py` (the Owner runs it); `data/`;
`artifacts/`; every path of contract §F "Must not read or open". Nothing of a library was run.

### 2.1 OD32-14 conditions

| File | Latest commit that changed it | SHA-256 at that commit = working tree | `git diff --quiet HEAD --` |
|---|---|---|---|
| `src/models/pipeline_common.py` | `1cc56c555b111a4a642c1573aaed8186042fcf2d` | `436eb40f…b4f35f` | exit 0 |
| `src/models/pipeline_onehot.py` | `1cc56c5…` | `a4baeeb7…1b8ee2` | exit 0 |
| `src/models/pipeline_woe.py` | `ef770fba06a90f80de24d130d53afdf7e6920ba0` | `a525d978…80cfe5e` | exit 0 |
| `src/models/fold_procedure.py` | `1dd8c139d1dac07c36a48c3d3a310d075c79399f` | `c261711d…72e8317` | exit 0 |
| `src/models/artifacts.py` | `011030dee8788c9e2eab2e153872b3ec49bd4f86` | `7428dd24…b0cb291e` | exit 0 |
| `tests/test_models_fold_procedure.py` | `c25af0fd260e02e0cde97ffacb61fe2ae65bf5ac` | `c508f567…d64b55d` | exit 0 |
| `tests/test_models_runner.py` | `eb04b8de3c048fc45c21d24b36caf45ce3697b79` | `f743d4fc…941c85a7` | exit 0 |
| `tests/test_models_pipeline_onehot.py` | `1cc56c5…` | `53ed2b83…d5ac9814e527601e` | exit 0 |
| `tests/test_models_library_checks.py` (turn 2, before the fix) | `7b77c5fc491de026c029b3de5b5ceeb15ffdaabb` | `a7c174278b013d82243a8bbaa1874ace753aed506657b4624cd47fa4a9238c62` | exit 0 |

The test files were read in part (the helpers, the record form and the weight tests of `test_models_fold_procedure.py`
lines 1 to 200 and 320 to 400); the source files in full.

## 3. Files written

### 3.1 Turn 1: `tests/test_models_library_checks.py`

702 lines, SHA-256 `a7c174278b013d82243a8bbaa1874ace753aed506657b4624cd47fa4a9238c62`; committed by the Owner at
`7b77c5f` (§5). 17 test functions, no digit in any name. Each check writes `library-check-<stem>.txt` in the pytest
base folder: the check line `<check>: pass` or `<check>: fail`, then one line `<label>: as registered: yes` or
`<label>: as registered: no` per behaviour; the test asserts every behaviour after the write. The labels and their
registered references are in §6. Static check (parse only): no governance note, no control or format character, no
`data/` or `artifacts/` path string, no seal or holdout word, no test name with a digit, no label with a numeric
character, a colon or a non-ASCII character.

### 3.2 Turn 2: the fix of R-P5-1 (b), not committed

708 lines, SHA-256 `815b81df44de857fdab8163c2913add9cabe0294ebfefca1e44eec18d65e82b3`; same static check, all "none";
17 test functions, 65 strings in `CHECKS`. `git --no-pager diff -U0 -- tests/test_models_library_checks.py` (exit 0):

```text
@@ -95,0 +96 @@ CHECKS = {
+            "lightgbm, with every row weighted alike the leaf minimum still counts rows and the trees are unchanged",
@@ -201,0 +203,3 @@ LEAF_SHARE = 5e-3
+# A power of two scales every gradient and hessian exactly, so a weight shared by all rows changes a tree only
+# where a leaf minimum counted in weight, not in rows, would allow a smaller leaf.
+UNIFORM_WEIGHT = 8.0
@@ -572,0 +577 @@ def test_lightgbm_leaf_minimum_counts_the_bagged_rows_of_each_tree(tmp_path_fact
+    alike = _lightgbm_leaf_counts(fit(np.full(rows, UNIFORM_WEIGHT)))
@@ -576 +581,2 @@ def test_lightgbm_leaf_minimum_counts_the_bagged_rows_of_each_tree(tmp_path_fact
-    assert _record(tmp_path_factory, "lightgbm-leaf-minimum", [bagging_held, leaf_held, weighted_held])
+    alike_held = alike == unweighted and all(min(counts) >= minimum for counts in alike)
+    assert _record(tmp_path_factory, "lightgbm-leaf-minimum", [bagging_held, leaf_held, weighted_held, alike_held])
```

The class-weight line is kept. The commit set of the fix is Part B of `commit-set-pha5-draft-01.md`.

## 4. Owner decisions recorded (19:35 +07)

| Item | Decision |
|---|---|
| E1-P5 | (a) a correct stop under TS-2; cause: the stated expected exit was wrong (a `grep` without a match exits 1); from now on a command whose `grep` may match nothing states "0 or 1" |
| P5-D1 | (a) a process deviation without effect; recorded here (§7) |
| R-P5-1 | (b) the registered references of §6 approved, except the LightGBM class-weight line: a fit with every row weighted 8 added; every leaf still holds at least `min_child_samples` rows and the leaf row counts equal those of the unweighted fit; the new label as in §3.2; the class-weight line kept. A "no" on a documenting line (the RF leaf counted on the distinct drawn rows; LightGBM bagging) is BLOCKED and goes to the Owner like the others |
| U50-P5 | (a) the two counting questions (`n_trials`, `n_startup_trials`) settled by the optuna 5.0.0 source reading of §5, recorded here as the basis of the UD-50 protocol amendment; no test line |
| U17-P5 | (a) the reference is the check-5 expectation of protocol §17.2; a "no" makes that check BLOCKED and goes to the Owner; the expectation is not edited |
| C-P5 | (a) K1 to K7 run; commit `7b77c5fc491de026c029b3de5b5ceeb15ffdaabb`; hygiene N = 21 |
| T2-P5 | (a) turn 2: `rtk` check; M1 at `7b77c5f`; the fix, its static check and its commit set, then a stop for the Owner's commit; this record, the commit-set file, the path scan and the B-1 backup. After the Owner pastes the fix commit results: M1 at the new commit; copy 09 of that commit under contract §E; proof P5-R in three runs (scikit-learn and optuna; XGBoost; LightGBM), the import-origin test first in each; stop before any test runs for the Owner's acceptance of the proof |

## 5. Source readings (implementer, read only, not reviewed)

| Finding | Source |
|---|---|
| F-1 `n_trials` counts every trial that the `optimize` call starts, failed ones included: the counter rises before each trial runs | optuna 5.0.0 `study/_optimize.py` lines 150 to 157 |
| F-2 the TPE start-up counts only `COMPLETE` and `PRUNED` trials: while fewer than `n_startup_trials` of them exist, the parameters come from the random sampler, so failed trials lengthen the random start-up beyond the first ten trials | `samplers/_tpe/sampler.py` lines 499 to 503 and 514 to 521; `self._random_sampler = RandomSampler(seed=seed)` line 384 |
| F-3 `timeout` is checked only before a new trial starts (`elapsed_seconds >= timeout`); a running trial is not interrupted | `study/_optimize.py` lines 159 to 162 |
| F-4 an exception outside `catch` is raised after its trial is told as `FAIL`, before the callbacks of that trial run; a caught one returns and the callbacks receive the trial | `study/_optimize.py` lines 174 to 177, 211 to 214 and 258 to 263 |
| F-5 `study.stop()` sets a flag read at the start of the next loop; outside an objective or a callback it raises | `study/_optimize.py` line 151; `study/study.py` lines 834 to 840 |
| F-6 integer suggestions: drawn on `[low − 0.5, high + 0.5]` (log of those bounds for `log=True`), rounded to the nearest integer and clipped to `[low, high]`; float suggestions clipped below `high` | `_transform.py` lines 219 to 228 and 269 to 300 |
| F-7 TPESampler 5.0.0 takes keyword arguments only; `n_startup_trials` 10, `n_ei_candidates` 24, `constant_liar` True, `group` False by default | `samplers/_tpe/sampler.py` lines 330 to 347 |
| F-8 RF: a float `min_samples_leaf` becomes `ceil(share × X.shape[0])`, the rows passed to the fit; with `bootstrap=True` every tree is fitted on all rows with the draw counts as weights, and rows with weight 0 are left out of the node counts, so the leaf minimum counts distinct drawn rows | scikit-learn 1.9.0 `tree/_classes.py` lines 275 and 317 to 320; `ensemble/_forest.py` lines 150 to 169; `tree/_splitter.pyx` lines 168 to 179 |
| F-9 a float `max_samples` draws `max_samples × n` unweighted samples or `max_samples × Σw` weighted samples | `ensemble/_bootstrap.py` lines 10 to 50 |
| F-10 `KBinsDiscretizer` 1.9.0: `quantile_method` defaults to `"averaged_inverted_cdf"`; quantile edges with a width of at most `1e-8` are removed with a warning and `n_bins_` lowered; a constant column gets one bin. `pipeline_woe.py` does not set `quantile_method`; protocol §7 registers `KBinsDiscretizer(subsample=None)` with quantile bins only, so this is recorded, not a difference | `preprocessing/_discretization.py` lines 225, 302 to 353 and 380 to 393 |
| F-11 XGBoost `get_score` leaves out the columns never used in a split and returns float32 values | xgboost 3.4.1 `core.py` lines 3036 to 3100 |
| F-12 LightGBM `feature_importance(importance_type="gain")` returns one value per feature, in feature order; `set_params` keeps an unknown parameter in `_other_params` | lightgbm 4.7.0 `basic.py` `feature_importance`; `sklearn.py` `set_params` |

The LightGBM engine is compiled; whether `seed` drives `data_random_seed` and the bin-construction sample, and whether
`leaf_count` in the dump counts the bagged rows, could not be read (§8).

## 6. Checks, behaviour lines and registered references (R-P5-1)

| Stem | Check line | Behaviour lines | Reference |
|---|---|---|---|
| `library-versions` | library versions as pinned | each installed version equals its pinned version | protocol §2; `requirements.txt` |
| `optuna-search-spaces` | optuna, the registered search spaces under the registered sampler | every suggestion recorded with its registered distribution; every float within its bounds; every integer a whole number within its bounds; every categorical one of its choices | §10.6, §11 sampler |
| `optuna-scales` | optuna, the log and integer suggestions of the start-up sampler | log-uniform float on the log scale within its bounds; log-uniform integer on the log scale and rounded within its bounds; uniform integer rounded within its bounds and reaching both | §10.6 |
| `optuna-caught-failure` | optuna, a failed trial under catch | a caught exception marks its trial failed and the study goes on; with failed trials no more trials start than the trial limit | §11 |
| `optuna-uncaught-exception` | optuna, an exception outside catch | it marks its trial failed and stops the study | §11 |
| `optuna-callback-stop` | optuna, a stop requested by a callback | a callback receives every finished trial, failed ones included; the stop starts no further trial | §11 (`stop_at_n_m`, every state) |
| `optuna-time-limit` | optuna, the time limit of a study | a trial running when the limit passes ends normally; no trial starts after the limit | §11 (window) |
| `random-forest-leaf-share` | random forest, a float leaf share with bootstrap and a float max_samples | the share is taken of the fit rows and rounded up; a float max_samples draws that share of the fit rows per tree; every leaf holds at least the leaf minimum of the distinct rows drawn for its tree (documenting) | §10.6; OD-P3-71; §8 |
| `lightgbm-leaf-minimum` | lightgbm, min_child_samples under bagging with subsample_freq | bagging draws a part of the fit rows per tree (documenting); every leaf holds at least the leaf minimum of its bagged rows; with class weights every leaf still holds at least the leaf minimum of rows; with every row weighted alike the leaf minimum still counts rows and the trees are unchanged | §10.5, §10.6 (`n_fit_rows`), §8 CW |
| `quantile-binning` | quantile binning with repeated quantile edges | repeated edges removed and fewer bins than requested reported; every fold-train value in a reported bin; a constant column one bin | §7; OD-P3-71 |
| `lightgbm-bin-sample-seed` | lightgbm, the seed and the bin construction sample | the same seed twice identical; both shares at one and every row in the sample: a changed seed changes nothing; both shares at one and more rows than the sample: a changed seed changes nothing | §17.2 checks 1 and 5 (UD-17) |
| `importance-logistic-regression` | logistic regression, coefficients by source predictor | the class-one coefficients follow the matrix columns and sum by the column map to their source predictors | OD-P3-65; §21.5 |
| `importance-woe-logistic-regression` | logistic regression on woe, coefficients by selected predictor | one coefficient per selected predictor in column-map order, negative for an informative predictor | OD-P3-65; §7 sign |
| `importance-random-forest` | random forest, impurity importance by source predictor | the importances follow the matrix columns and sum by the column map to their sources | OD-P3-65 |
| `importance-xgboost` | xgboost, total gain by source predictor | total gain given for every column used in a split and summed by the column map | OD-P3-65 |
| `importance-lightgbm` | lightgbm, gain by source predictor | gain follows the matrix columns and sums by the column map | OD-P3-65 |

The importance checks sum absolute values only to test the mapping (each informative predictor must outrank the noise
predictor of its kind); no aggregation rule of the deferred UD-58 analysis is chosen.

## 7. Incidents and process deviations

- **E1-P5 (turn 1, about 19:26 +07):** `ls <drafts root> | grep -i -E "backup|guide"; ls <step32-execution> | grep -i
  -E "backup"; echo "exit=$?"`, expected exit stated 0; output the backup names of the drafts root; exit 1 from the
  second `grep`, which matched nothing. Stopped under TS-2; nothing rerun. Owner 19:35: E1-P5 (a).
- **P5-D1 (turn 1):** no expected exit stated beforehand for these measured commands: the first `wc -l` (stated
  after), the `grep` searches of the PHASE 3 plan copy (headings, decision rows, STEP 3.2 lines), the `grep` and `sed`
  reads of the library sources, `ls` of the new test path (exit 1, the file absent), `grep "git add -- …"` (exit 1).
  Every status was what a correctly stated expectation gives. Owner 19:35: P5-D1 (a).
- **P5-D2 (turns 1 and 2):** a pipe before `$?` in search commands (`grep … | cut`, `| head`, `| tail`, and `ls … |
  grep` of E1-P5), against rule 6 of the kickoff; the printed status was that of the last command of the pipe. No
  decision rests on those statuses except the stop of E1-P5, whose status came from the `grep` it concerned. Found in
  turn 2; no pipe before `$?` since.
- **P5-D3 (turn 1):** `pha1-record-draft-06.md`, one of the base records, was hashed in turn 1 but read only in turn 2,
  before this record; nothing in it changes the Pha 5 work.

## 8. Unverified assumptions and expected outcomes `[I]`

- A-1 `leaf_count` in the LightGBM dump counts the rows of the tree's bag; if not, the bagging line reads "no" from the
  measurement, not from the library.
- A-2 with every weight equal to 8 the LightGBM trees are bit-identical to the unweighted ones when the leaf minimum
  counts rows (exact power-of-two scaling, `reg_lambda` 0, `min_child_weight` not binding).
- A-3 the LightGBM `seed` (`random_state`) drives the row sample of the bin construction, from the LightGBM parameter
  documentation, not from a source reading; the third line of `lightgbm-bin-sample-seed` is then expected to read
  "no", which makes that check BLOCKED for the Owner (U17-P5 (a)).
- A-4 the tests run in under a minute per run; the time-limit test sleeps about one second.

## 9. Proof plan (after the fix commit)

Copy 09 of the fix commit by the path-list command of contract §E; the name list recorded and checked for M10; proof
P5-R with three runs, each with `tests/test_models_import_origin.py::test_src_package_is_imported_from_the_tree_of_this_run`
first: run 1, the 13 tests that load neither booster; run 2, the XGBoost test; run 3, the three LightGBM tests. After
each run the result lines are shown through the inner mask. No process loads both boosters.

## 10. State left

- Repository: branch `step-3-2-models` at `7b77c5fc491de026c029b3de5b5ceeb15ffdaabb` (pushed); the fix of §3.2 in the
  working tree, not staged. The other untracked files of the session start were not touched.
- Commit set: `commit-set-pha5-draft-01.md`, Part B not run.
- Scratchpad (session-only): `base/` (`git show` copies), `scripts/` (`sha_check.py`, `m1_check.py`,
  `od32_14_check.py`, `static_check_pha5.py`).
- No copy, no proof, no test run; Pha 6 not started.
