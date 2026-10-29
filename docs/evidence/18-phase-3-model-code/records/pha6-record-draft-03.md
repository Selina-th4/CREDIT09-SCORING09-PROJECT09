# STEP 3.2 — Pha 6 record (draft 03: the three runs of proof P6-R on copy 11; M8)

**Status:** written by the implementer on 2026-10-27 at 23:22 +07 (`date` before the write: 23:22:30), in the session
"Step 3.2 pha 6", under the Owner's message headed "Owner, 23:15 NGÀY 27/10/2026" (SC-P6-1 (a), SC-P6-2 (a); PR-P6-1
(a): proof P6-R accepted, SHA-256 `84c5473452b4052ab5514c072b9214f8a6f1e115936ff9fd473c817b48e5553b` computed by the
Owner, equal to the file, rechecked by the implementer at about 23:19 +07). Drafts 01 and 02 stand. The decisions are in
`decision-sheet-2026-10-27-draft-36.md`. The Pha 6 gate line (G-P6) is the Owner's.

## 1. Before the runs

- `rtk` hook check: `wc -l` on `pha6-record-draft-02.md` and `decision-sheet-2026-10-27-draft-35.md`, a command of its
  own: last line `112 total`, no `Σ`; exit 0.
- M1 at `9a474728c7e44f3aa35bba76a9ef71da8215ffb3` (`m1_check.py`): PASS; exit 0.
- `decision-sheet-2026-10-27-draft-36.md` (SHA-256 `32788120d7a171c59f7bcfe535bc3131b2307dd3cb3df5a8ad912c8b4559b09b`)
  scanned under P6-N1 (b): every count zero. Backup B-1: the four files of turn 2 and draft 36 under
  `MANIFEST-drafts-2026-10-27-step32-39.sha256`; in one block the manifest name unused, the five targets absent and
  nothing staged were checked before the copy; six paths staged; commit `a12fd51832ca05a0c2c1146cb4eb1147375a5dc3`
  (6 files changed); pushed, the remote `main` equal to it; the repository `PRIVATE`; a fresh clone in the session
  scratchpad gave `OK` for the five files.
- The SHA-256 of the proof rechecked against the acceptance line: equal; exit 0.

## 2. The runs, each exactly as written in the proof

Copy 11 (`/Users/tranhien/credit09-test-copies/11-9a474728c7e4`) of commit `9a474728c7e44f3aa35bba76a9ef71da8215ffb3`,
under protocol version 6. Each block was given to `/bin/bash` as a quoted here-document, its text that of the proof §7,
started in the background of the implementer's session and read when it ended; run 1 started at 23:19 +07 and the three
ran one after the other, all ended by 23:22 +07. Each run was run once.

| Run | pytest exit | Table tool | Rows | Total line | Mask tool | Tree |
|---|---|---|---|---|---|---|
| 1 | one | exit zero, standard error empty | X | `total: passed W, failed A, error none, skipped none` | three files, each exit zero, standard error empty | 59 files, 9 directories, no symlink; names as the archive |
| 2 | zero | exit zero, standard error empty | B | `total: passed B, failed none, error none, skipped none` | one file, exit zero, standard error empty | as run 1 |
| 3 | one | exit zero, standard error empty | C | `total: passed B, failed A, error none, skipped none` | two files, each exit zero, standard error empty | as run 1 |

- In each run the import-origin row A passed. No table or mask tool exit other than zero, so OD32-12 was not triggered.
- Run 1 ended "pytest exit: one" only because of its failed row X, and run 3 only because of its failed row C, as
  predicted `[I]` in the proof §8; under the PASS rule neither stopped the next run.
- No test, code, expectation or tolerance was changed, and nothing was rerun.

`C` = the copy above. The runs wrote only `$C/pytest-tmp/` (now holding the report and the two result files of run 3,
never opened directly; pytest cleared the files of each earlier run at the start of the next), `$C/table-stderr-1.txt`
to `-3.txt`, `$C/mask-stderr-1-1.txt` to `-1-3.txt`, `-2-1.txt` and `-3-1.txt`, `-3-2.txt`, each tested empty and never
shown. No git, `cat` or `grep` command ran in the copy.

## 3. The outputs as printed

Run 1:

```text
pytest exit: one
position | test | outcome
A | tests.test_models_import_origin::test_src_package_is_imported_from_the_tree_of_this_run | passed
B | tests.test_models_s<N>_study::test_result_labels_hold_no_numeric_character | passed
C | tests.test_models_s<N>_study::test_difference_words_use_the_fixed_result_form | passed
D | tests.test_models_s<N>_study::test_difference_words_use_the_fixed_result_form | passed
E | tests.test_models_s<N>_study::test_difference_words_use_the_fixed_result_form | passed
F | tests.test_models_s<N>_study::test_difference_words_use_the_fixed_result_form | passed
G | tests.test_models_s<N>_study::test_difference_words_use_the_fixed_result_form | passed
H | tests.test_models_s<N>_study::test_difference_words_use_the_fixed_result_form | passed
I | tests.test_models_s<N>_study::test_difference_words_use_the_fixed_result_form | passed
J | tests.test_models_s<N>_study::test_difference_words_use_the_fixed_result_form | passed
K | tests.test_models_s<N>_study::test_difference_words_use_the_fixed_result_form | passed
L | tests.test_models_s<N>_study::test_memory_band_follows_the_ratio_to_the_estimate | passed
M | tests.test_models_s<N>_study::test_memory_band_follows_the_ratio_to_the_estimate | passed
N | tests.test_models_s<N>_study::test_memory_band_follows_the_ratio_to_the_estimate | passed
O | tests.test_models_s<N>_study::test_memory_band_follows_the_ratio_to_the_estimate | passed
P | tests.test_models_s<N>_study::test_memory_band_follows_the_ratio_to_the_estimate | passed
Q | tests.test_models_s<N>_study::test_memory_band_follows_the_ratio_to_the_estimate | passed
R | tests.test_models_s<N>_study::test_memory_band_follows_the_ratio_to_the_estimate | passed
S | tests.test_models_s<N>_study::test_memory_band_follows_the_ratio_to_the_estimate | passed
T | tests.test_models_s<N>_study::test_comparison_lines_use_the_fixed_forms | passed
U | tests.test_models_s<N>_study::test_fold_train_holds_a_category_that_only_the_changed_minimum_makes_rare | passed
V | tests.test_models_s<N>_study::test_logistic_regression_determinism_study | passed
W | tests.test_models_s<N>_study::test_woe_logistic_regression_determinism_study | passed
X | tests.test_models_s<N>_study::test_random_forest_determinism_study | failed
total: passed W, failed A, error none, skipped none
table tool exit: zero
table tool stderr: empty
result file: logistic-regression
logistic regression, library defaults, check one, twice in one process: pass
logistic regression, library defaults, check one, twice in one process: identical
logistic regression, library defaults, check one, twice in one process: above the limit: no
logistic regression, library defaults, check two, two processes with eight threads: pass
logistic regression, library defaults, check two, two processes with eight threads: identical
logistic regression, library defaults, check two, two processes with eight threads: above the limit: no
logistic regression, library defaults, check two, two processes with eight threads, first process, as the child reports it: peak memory band: G
logistic regression, library defaults, check two, two processes with eight threads, first process, as the parent sees it: peak memory band: G
logistic regression, library defaults, check two, two processes with eight threads, second process, as the child reports it: peak memory band: G
logistic regression, library defaults, check two, two processes with eight threads, second process, as the parent sees it: peak memory band: G
logistic regression, library defaults, check three, one thread against eight threads: pass
logistic regression, library defaults, check three, one thread against eight threads: identical
logistic regression, library defaults, check three, one thread against eight threads: above the limit: no
logistic regression, library defaults, check four a, the validation rows in another order at prediction: pass
logistic regression, library defaults, check four a, the validation rows in another order at prediction: identical
logistic regression, library defaults, check four a, the validation rows in another order at prediction: above the limit: no
logistic regression, library defaults, check four b, the fold-train rows in another order: pass
logistic regression, library defaults, check four b, the fold-train rows in another order: largest difference exponent: minus fifteen
logistic regression, library defaults, check four b, the fold-train rows in another order: above the limit: no
logistic regression, library defaults, check five, only the estimator seed changed: pass
logistic regression, library defaults, check five, only the estimator seed changed: identical
logistic regression, library defaults, check five, only the estimator seed changed: above the limit: no
logistic regression, library defaults, check five, the same rows reach every fitted step: pass
logistic regression, library defaults, check six, the preprocessing changed: pass
logistic regression, library defaults, check six, the preprocessing changed: largest difference exponent: zero
logistic regression, library defaults, check six, the preprocessing changed: above the limit: yes
mask tool exit: zero
mask tool stderr: empty
result file: woe-logistic-regression
logistic regression on woe, check one, twice in one process: pass
logistic regression on woe, check one, twice in one process: identical
logistic regression on woe, check one, twice in one process: above the limit: no
logistic regression on woe, check two, two processes with eight threads: pass
logistic regression on woe, check two, two processes with eight threads: identical
logistic regression on woe, check two, two processes with eight threads: above the limit: no
logistic regression on woe, check two, two processes with eight threads, first process, as the child reports it: peak memory band: G
logistic regression on woe, check two, two processes with eight threads, first process, as the parent sees it: peak memory band: G
logistic regression on woe, check two, two processes with eight threads, second process, as the child reports it: peak memory band: G
logistic regression on woe, check two, two processes with eight threads, second process, as the parent sees it: peak memory band: G
logistic regression on woe, check three, one thread against eight threads: pass
logistic regression on woe, check three, one thread against eight threads: identical
logistic regression on woe, check three, one thread against eight threads: above the limit: no
logistic regression on woe, check four a, the validation rows in another order at prediction: pass
logistic regression on woe, check four a, the validation rows in another order at prediction: identical
logistic regression on woe, check four a, the validation rows in another order at prediction: above the limit: no
logistic regression on woe, check four b, the fold-train rows in another order: pass
logistic regression on woe, check four b, the fold-train rows in another order: largest difference exponent: minus fifteen
logistic regression on woe, check four b, the fold-train rows in another order: above the limit: no
logistic regression on woe, check five, only the estimator seed changed: pass
logistic regression on woe, check five, only the estimator seed changed: identical
logistic regression on woe, check five, only the estimator seed changed: above the limit: no
logistic regression on woe, check five, the same rows reach every fitted step: pass
logistic regression on woe, check six, the preprocessing changed: pass
logistic regression on woe, check six, the preprocessing changed: largest difference exponent: zero
logistic regression on woe, check six, the preprocessing changed: above the limit: yes
mask tool exit: zero
mask tool stderr: empty
result file: random-forest
random forest, library defaults, check one, twice in one process: pass
random forest, library defaults, check one, twice in one process: identical
random forest, library defaults, check one, twice in one process: above the limit: no
random forest, library defaults, check two, two processes with eight threads: pass
random forest, library defaults, check two, two processes with eight threads: identical
random forest, library defaults, check two, two processes with eight threads: above the limit: no
random forest, library defaults, check two, two processes with eight threads, first process, as the child reports it: peak memory band: G
random forest, library defaults, check two, two processes with eight threads, first process, as the parent sees it: peak memory band: G
random forest, library defaults, check two, two processes with eight threads, second process, as the child reports it: peak memory band: G
random forest, library defaults, check two, two processes with eight threads, second process, as the parent sees it: peak memory band: G
random forest, library defaults, check three, one thread against eight threads: pass
random forest, library defaults, check three, one thread against eight threads: identical
random forest, library defaults, check three, one thread against eight threads: above the limit: no
random forest, library defaults, check four a, the validation rows in another order at prediction: pass
random forest, library defaults, check four a, the validation rows in another order at prediction: identical
random forest, library defaults, check four a, the validation rows in another order at prediction: above the limit: no
random forest, library defaults, check four b, the fold-train rows in another order: pass
random forest, library defaults, check four b, the fold-train rows in another order: largest difference exponent: zero
random forest, library defaults, check four b, the fold-train rows in another order: above the limit: yes
random forest, library defaults, check five, only the estimator seed changed: pass
random forest, library defaults, check five, only the estimator seed changed: largest difference exponent: minus one
random forest, library defaults, check five, only the estimator seed changed: above the limit: yes
random forest, library defaults, check five, the same rows reach every fitted step: pass
random forest, library defaults, check six, the preprocessing changed: pass
random forest, library defaults, check six, the preprocessing changed: largest difference exponent: zero
random forest, library defaults, check six, the preprocessing changed: above the limit: yes
random forest, float leaf share and float row share, check one, twice in one process: fail
random forest, float leaf share and float row share, check one, twice in one process: largest difference exponent: minus fifteen
random forest, float leaf share and float row share, check one, twice in one process: above the limit: no
random forest, float leaf share and float row share, check two, two processes with eight threads: fail
random forest, float leaf share and float row share, check two, two processes with eight threads: largest difference exponent: minus fifteen
random forest, float leaf share and float row share, check two, two processes with eight threads: above the limit: no
random forest, float leaf share and float row share, check two, two processes with eight threads, first process, as the child reports it: peak memory band: G
random forest, float leaf share and float row share, check two, two processes with eight threads, first process, as the parent sees it: peak memory band: G
random forest, float leaf share and float row share, check two, two processes with eight threads, second process, as the child reports it: peak memory band: G
random forest, float leaf share and float row share, check two, two processes with eight threads, second process, as the parent sees it: peak memory band: G
random forest, float leaf share and float row share, check three, one thread against eight threads: pass
random forest, float leaf share and float row share, check three, one thread against eight threads: largest difference exponent: minus fifteen
random forest, float leaf share and float row share, check three, one thread against eight threads: above the limit: no
random forest, float leaf share and float row share, check four a, the validation rows in another order at prediction: pass
random forest, float leaf share and float row share, check four a, the validation rows in another order at prediction: identical
random forest, float leaf share and float row share, check four a, the validation rows in another order at prediction: above the limit: no
random forest, float leaf share and float row share, check four b, the fold-train rows in another order: pass
random forest, float leaf share and float row share, check four b, the fold-train rows in another order: largest difference exponent: minus one
random forest, float leaf share and float row share, check four b, the fold-train rows in another order: above the limit: yes
random forest, float leaf share and float row share, check five, only the estimator seed changed: pass
random forest, float leaf share and float row share, check five, only the estimator seed changed: largest difference exponent: minus one
random forest, float leaf share and float row share, check five, only the estimator seed changed: above the limit: yes
random forest, float leaf share and float row share, check five, the same rows reach every fitted step: pass
random forest, float leaf share and float row share, check six, the preprocessing changed: pass
random forest, float leaf share and float row share, check six, the preprocessing changed: largest difference exponent: zero
random forest, float leaf share and float row share, check six, the preprocessing changed: above the limit: yes
mask tool exit: zero
mask tool stderr: empty
tree: files 59, directories 9, symlinks 0
tree names: as the archive
```

Run 2:

```text
pytest exit: zero
position | test | outcome
A | tests.test_models_import_origin::test_src_package_is_imported_from_the_tree_of_this_run | passed
B | tests.test_models_s<N>_study::test_xgboost_determinism_study | passed
total: passed B, failed none, error none, skipped none
table tool exit: zero
table tool stderr: empty
result file: xgboost
xgboost, library defaults, both shares at one, check one, twice in one process: pass
xgboost, library defaults, both shares at one, check one, twice in one process: identical
xgboost, library defaults, both shares at one, check one, twice in one process: above the limit: no
xgboost, library defaults, both shares at one, check two, two processes with eight threads: pass
xgboost, library defaults, both shares at one, check two, two processes with eight threads: identical
xgboost, library defaults, both shares at one, check two, two processes with eight threads: above the limit: no
xgboost, library defaults, both shares at one, check two, two processes with eight threads, first process, as the child reports it: peak memory band: G
xgboost, library defaults, both shares at one, check two, two processes with eight threads, first process, as the parent sees it: peak memory band: G
xgboost, library defaults, both shares at one, check two, two processes with eight threads, second process, as the child reports it: peak memory band: G
xgboost, library defaults, both shares at one, check two, two processes with eight threads, second process, as the parent sees it: peak memory band: G
xgboost, library defaults, both shares at one, check three, one thread against eight threads: pass
xgboost, library defaults, both shares at one, check three, one thread against eight threads: identical
xgboost, library defaults, both shares at one, check three, one thread against eight threads: above the limit: no
xgboost, library defaults, both shares at one, check four a, the validation rows in another order at prediction: pass
xgboost, library defaults, both shares at one, check four a, the validation rows in another order at prediction: identical
xgboost, library defaults, both shares at one, check four a, the validation rows in another order at prediction: above the limit: no
xgboost, library defaults, both shares at one, check four b, the fold-train rows in another order: pass
xgboost, library defaults, both shares at one, check four b, the fold-train rows in another order: largest difference exponent: zero
xgboost, library defaults, both shares at one, check four b, the fold-train rows in another order: above the limit: yes
xgboost, library defaults, both shares at one, check five, only the estimator seed changed: pass
xgboost, library defaults, both shares at one, check five, only the estimator seed changed: identical
xgboost, library defaults, both shares at one, check five, only the estimator seed changed: above the limit: no
xgboost, library defaults, both shares at one, check five, the same rows reach every fitted step: pass
xgboost, library defaults, both shares at one, check six, the preprocessing changed: pass
xgboost, library defaults, both shares at one, check six, the preprocessing changed: largest difference exponent: zero
xgboost, library defaults, both shares at one, check six, the preprocessing changed: above the limit: yes
xgboost, both shares below one, check one, twice in one process: pass
xgboost, both shares below one, check one, twice in one process: identical
xgboost, both shares below one, check one, twice in one process: above the limit: no
xgboost, both shares below one, check two, two processes with eight threads: pass
xgboost, both shares below one, check two, two processes with eight threads: identical
xgboost, both shares below one, check two, two processes with eight threads: above the limit: no
xgboost, both shares below one, check two, two processes with eight threads, first process, as the child reports it: peak memory band: G
xgboost, both shares below one, check two, two processes with eight threads, first process, as the parent sees it: peak memory band: G
xgboost, both shares below one, check two, two processes with eight threads, second process, as the child reports it: peak memory band: G
xgboost, both shares below one, check two, two processes with eight threads, second process, as the parent sees it: peak memory band: G
xgboost, both shares below one, check three, one thread against eight threads: pass
xgboost, both shares below one, check three, one thread against eight threads: identical
xgboost, both shares below one, check three, one thread against eight threads: above the limit: no
xgboost, both shares below one, check four a, the validation rows in another order at prediction: pass
xgboost, both shares below one, check four a, the validation rows in another order at prediction: identical
xgboost, both shares below one, check four a, the validation rows in another order at prediction: above the limit: no
xgboost, both shares below one, check four b, the fold-train rows in another order: pass
xgboost, both shares below one, check four b, the fold-train rows in another order: largest difference exponent: zero
xgboost, both shares below one, check four b, the fold-train rows in another order: above the limit: yes
xgboost, both shares below one, check five, only the estimator seed changed: pass
xgboost, both shares below one, check five, only the estimator seed changed: largest difference exponent: zero
xgboost, both shares below one, check five, only the estimator seed changed: above the limit: yes
xgboost, both shares below one, check five, the same rows reach every fitted step: pass
xgboost, both shares below one, check six, the preprocessing changed: pass
xgboost, both shares below one, check six, the preprocessing changed: largest difference exponent: minus one
xgboost, both shares below one, check six, the preprocessing changed: above the limit: yes
mask tool exit: zero
mask tool stderr: empty
tree: files 59, directories 9, symlinks 0
tree names: as the archive
```

Run 3:

```text
pytest exit: one
position | test | outcome
A | tests.test_models_import_origin::test_src_package_is_imported_from_the_tree_of_this_run | passed
B | tests.test_models_s<N>_study::test_lightgbm_determinism_study | passed
C | tests.test_models_s<N>_study::test_lightgbm_seed_with_more_fold_train_rows_than_the_bin_construction_sample | failed
total: passed B, failed A, error none, skipped none
table tool exit: zero
table tool stderr: empty
result file: lightgbm
lightgbm, library defaults, both shares at one, check one, twice in one process: pass
lightgbm, library defaults, both shares at one, check one, twice in one process: identical
lightgbm, library defaults, both shares at one, check one, twice in one process: above the limit: no
lightgbm, library defaults, both shares at one, check two, two processes with eight threads: pass
lightgbm, library defaults, both shares at one, check two, two processes with eight threads: identical
lightgbm, library defaults, both shares at one, check two, two processes with eight threads: above the limit: no
lightgbm, library defaults, both shares at one, check two, two processes with eight threads, first process, as the child reports it: peak memory band: G
lightgbm, library defaults, both shares at one, check two, two processes with eight threads, first process, as the parent sees it: peak memory band: G
lightgbm, library defaults, both shares at one, check two, two processes with eight threads, second process, as the child reports it: peak memory band: G
lightgbm, library defaults, both shares at one, check two, two processes with eight threads, second process, as the parent sees it: peak memory band: G
lightgbm, library defaults, both shares at one, check three, one thread against eight threads: pass
lightgbm, library defaults, both shares at one, check three, one thread against eight threads: identical
lightgbm, library defaults, both shares at one, check three, one thread against eight threads: above the limit: no
lightgbm, library defaults, both shares at one, check four a, the validation rows in another order at prediction: pass
lightgbm, library defaults, both shares at one, check four a, the validation rows in another order at prediction: identical
lightgbm, library defaults, both shares at one, check four a, the validation rows in another order at prediction: above the limit: no
lightgbm, library defaults, both shares at one, check four b, the fold-train rows in another order: pass
lightgbm, library defaults, both shares at one, check four b, the fold-train rows in another order: largest difference exponent: zero
lightgbm, library defaults, both shares at one, check four b, the fold-train rows in another order: above the limit: yes
lightgbm, library defaults, both shares at one, check five, only the estimator seed changed: pass
lightgbm, library defaults, both shares at one, check five, only the estimator seed changed: identical
lightgbm, library defaults, both shares at one, check five, only the estimator seed changed: above the limit: no
lightgbm, library defaults, both shares at one, check five, the same rows reach every fitted step: pass
lightgbm, library defaults, both shares at one, check six, the preprocessing changed: pass
lightgbm, library defaults, both shares at one, check six, the preprocessing changed: largest difference exponent: zero
lightgbm, library defaults, both shares at one, check six, the preprocessing changed: above the limit: yes
lightgbm, both shares below one, check one, twice in one process: pass
lightgbm, both shares below one, check one, twice in one process: identical
lightgbm, both shares below one, check one, twice in one process: above the limit: no
lightgbm, both shares below one, check two, two processes with eight threads: pass
lightgbm, both shares below one, check two, two processes with eight threads: identical
lightgbm, both shares below one, check two, two processes with eight threads: above the limit: no
lightgbm, both shares below one, check two, two processes with eight threads, first process, as the child reports it: peak memory band: G
lightgbm, both shares below one, check two, two processes with eight threads, first process, as the parent sees it: peak memory band: G
lightgbm, both shares below one, check two, two processes with eight threads, second process, as the child reports it: peak memory band: G
lightgbm, both shares below one, check two, two processes with eight threads, second process, as the parent sees it: peak memory band: G
lightgbm, both shares below one, check three, one thread against eight threads: pass
lightgbm, both shares below one, check three, one thread against eight threads: identical
lightgbm, both shares below one, check three, one thread against eight threads: above the limit: no
lightgbm, both shares below one, check four a, the validation rows in another order at prediction: pass
lightgbm, both shares below one, check four a, the validation rows in another order at prediction: identical
lightgbm, both shares below one, check four a, the validation rows in another order at prediction: above the limit: no
lightgbm, both shares below one, check four b, the fold-train rows in another order: pass
lightgbm, both shares below one, check four b, the fold-train rows in another order: largest difference exponent: zero
lightgbm, both shares below one, check four b, the fold-train rows in another order: above the limit: yes
lightgbm, both shares below one, check five, only the estimator seed changed: pass
lightgbm, both shares below one, check five, only the estimator seed changed: largest difference exponent: zero
lightgbm, both shares below one, check five, only the estimator seed changed: above the limit: yes
lightgbm, both shares below one, check five, the same rows reach every fitted step: pass
lightgbm, both shares below one, check six, the preprocessing changed: pass
lightgbm, both shares below one, check six, the preprocessing changed: largest difference exponent: zero
lightgbm, both shares below one, check six, the preprocessing changed: above the limit: yes
mask tool exit: zero
mask tool stderr: empty
result file: lightgbm-bin-construction-sample
lightgbm, library defaults, both shares at one, more fold-train rows than the bin construction sample, check one, twice in one process: pass
lightgbm, library defaults, both shares at one, more fold-train rows than the bin construction sample, check one, twice in one process: identical
lightgbm, library defaults, both shares at one, more fold-train rows than the bin construction sample, check one, twice in one process: above the limit: no
lightgbm, library defaults, both shares at one, more fold-train rows than the bin construction sample, check five, only the estimator seed changed: fail
lightgbm, library defaults, both shares at one, more fold-train rows than the bin construction sample, check five, only the estimator seed changed: largest difference exponent: minus one
lightgbm, library defaults, both shares at one, more fold-train rows than the bin construction sample, check five, only the estimator seed changed: above the limit: yes
lightgbm, library defaults, both shares at one, more fold-train rows than the bin construction sample, check five, the same rows reach every fitted step: pass
mask tool exit: zero
mask tool stderr: empty
tree: files 59, directories 9, symlinks 0
tree names: as the archive
```

## 4. Against the expectations and the predictions fixed before the runs

**By run** (proof P6-R §8; record draft 01 §4):

| Run | Registered expectation | Predicted `[I]` | Result | Reading |
|---|---|---|---|---|
| 1 | X rows passed, `passed X`, exit zero | as registered, or row X failed on the RF setting with a float leaf share in check one or two, exponent from minus seventeen to minus fifteen, not above the limit | row X failed: that setting reads `fail` in check one and check two, `largest difference exponent: minus fifteen`, `above the limit: no`; every other line as registered | as predicted; the two check lines go to the Owner (§17.2) |
| 2 | B rows passed, `passed B`, exit zero | as registered | as registered; every check line `pass` | as expected |
| 3 | C rows passed, `passed C`, exit zero | row C failed: S-i check five `fail`, a difference above the limit | row C failed: S-i check five `fail`, `largest difference exponent: minus one`, `above the limit: yes`; check one and the fitted-step line `pass`; every LightGBM study line as registered | as predicted; the check line goes to the Owner (§17.2) |

**By setting and check** (the comparison lines in words; "identical" means a largest difference of zero; "yes" or "no"
is the limit line):

| Setting | Check one | Check two | Check three | Check four a | Check four b | Check five | Check six |
|---|---|---|---|---|---|---|---|
| S-a LR, library defaults | identical | identical | identical | identical | minus fifteen, no | identical | zero, yes |
| S-b LR + WOE | identical | identical | identical | identical | minus fifteen, no | identical | zero, yes |
| S-c RF, library defaults | identical | identical | identical | identical | zero, yes | minus one, yes | zero, yes |
| S-d RF, float leaf share and float row share | **minus fifteen, no (fail)** | **minus fifteen, no (fail)** | minus fifteen, no | identical | minus one, yes | minus one, yes | zero, yes |
| S-e XGBoost, library defaults, both shares at one | identical | identical | identical | identical | zero, yes | identical | zero, yes |
| S-f XGBoost, both shares below one | identical | identical | identical | identical | zero, yes | zero, yes | minus one, yes |
| S-g LightGBM, library defaults, both shares at one | identical | identical | identical | identical | zero, yes | identical | zero, yes |
| S-h LightGBM, both shares below one | identical | identical | identical | identical | zero, yes | zero, yes | zero, yes |
| S-i LightGBM, library defaults, more fold-train rows than the bin construction sample | identical | — | — | — | — | **minus one, yes (fail)** | — |

Every fitted-step line of check five reads `pass`: the inner split and the resampling kept their seed in every
setting. Every peak memory band, as the child reports it and as the parent sees it, is `G` (L-P6-1).

Against the predictions of draft 01 §4: check one and check two identical everywhere but S-d, as predicted; check three
identical everywhere but S-d, inside the prediction; check four a identical everywhere, as predicted; check four b far
below the limit for LR and LR + WOE and above it for RF and the boosters, as predicted; check five as predicted for
every setting, S-i included; check six differs everywhere, as predicted; every band `G`, as predicted.

## 5. Source readings behind the two results (implementer, read only, not reviewed)

- **S-d, checks one, two and three (CF-P5-1):** scikit-learn 1.9.0 `ensemble/_forest.py`, lines 704 to 717 and 951
  to 962: `predict_proba` runs `_accumulate_prediction` for every tree in threads (`require="sharedmem"`), and each
  adds its tree's probabilities into one shared array under a lock, in the order the threads finish; the sum is then
  divided by the number of trees. Floating-point addition depends on its order, so two predictions of the same fitted
  forest can differ in their last bits when the leaves hold class fractions. With the library defaults every leaf is
  pure, its probabilities are zero or one and their sums are exact, which agrees with S-c reading `identical` `[I]`;
  check four a passes one call, one order for every row, and reads `identical`.
- **S-i, check five (CF-P5-3):** LightGBM's seed drives the row sample of the bin construction when the rows exceed it
  (P5-R2 run 3 row C, third line `no`; G-P5-3). Here it shows at the level of a fold-job with the registered settings,
  LightGBM's default sample and more fold-train rows than it.

## 6. Map of the results to M8 (contract §D), on one commit (`9a47472`), one copy (11), protocol version 6

| M8 item | Result |
|---|---|
| checks 1 to 6 run | every planned check of the nine settings ran; no check line `fail` without its comparison lines; every result file present (mask tool exit zero for all six) |
| recorded | the result lines of §3, through the inner mask |
| expectations unchanged | the expectations of draft 01 §4 and proof §8, accepted before the runs (R-P6-1 (a), PR-P6-1 (a)); nothing changed after the results |
| the LightGBM question of §17.2 | answered at Pha 5 (P5-R2 run 3 row C; G-P5-3); S-i shows the same at the level of a fold-job |
| an unexpected result recorded and sent to the Owner (§17.2) | S-d check one and check two (minus fifteen, not above the limit); S-i check five (minus one, above the limit) |
| S8 | AWAITING EVIDENCE (UD-17); no STEP 3.3 contract until the Owner has reviewed these results (§17.2) |

**Inputs for the tolerance of §17.3 (UD-17; evidence only, no value chosen here):** exact repeats in checks one and two
for every setting but S-d; for S-d the largest difference in checks one and two is covered by ten to the minus
fifteen and is not above the limit. Under §17.3 the tolerance would be that power of ten if the Owner accepts the
explanation of §5, and BLOCKED without an accepted explanation; the Owner decides before the STEP 3.3 contract.

**Reading:** the PASS condition of M8 holds (checks run and recorded, expectations unchanged, the LightGBM question
answered); the two results that differ from the registered expectations go to the Owner under §17.2, as M8's own rule
states. The gate line is the Owner's.

## 7. Proposed gate line G-P6 (for the Owner)

> G-P6: M8 at `9a474728c7e44f3aa35bba76a9ef71da8215ffb3` on proof P6-R (`pha6-proof-tests-copy11-draft-01.md`, SHA-256
> `84c5473452b4052ab5514c072b9214f8a6f1e115936ff9fd473c817b48e5553b`): checks 1 to 6 run and recorded for the nine
> settings, their expectations unchanged; the LightGBM question of §17.2 answered at Pha 5 (G-P5-3). Two results differ
> from the registered expectations and go to the Owner under §17.2: S-d checks 1 and 2 (random forest with a float
> leaf share, largest difference exponent minus fifteen, not above the limit; the threaded sum of `predict_proba`,
> CF-P5-1) and S-i check 5 (LightGBM with more fold-train rows than its bin construction sample, exponent minus one,
> above the limit; CF-P5-3). Run 1 rows A to W passed and X failed, run 2 both rows passed, run 3 rows A and B passed
> and C failed, each as predicted. M8 PASS under contract §D with these two results for the Owner; S8 stays AWAITING
> EVIDENCE; no STEP 3.3 contract until the Owner has reviewed them. Carried forward: CF-P6-1, CF-P6-2, L-P6-1.

The other reading, for the Owner's choice: M8 recorded BLOCKED on these two results until the Owner's review, as M7 at
G-P5. The implementer proposes the line above, since contract §D sends an unexpected result of M8 to the Owner and
keeps BLOCKED for a check that cannot be run.

| Item | Content | Goes to |
|---|---|---|
| CF-P6-1 | a random forest whose leaves hold class fractions gives predictions that differ in their last bits between two predictions of the same fit with eight threads (S-d: minus fifteen, not above the limit), from the threaded sum of `predict_proba` (§5); with pure leaves (library defaults) the predictions are identical | the tolerance of UD-17; the STEP 3.3 contract (the U against U re-run comparison, where RF uses the library defaults) and the STEP 3.4 contract (T against the best trial) |
| CF-P6-2 | LightGBM's seed changes the predictions of a fold-job when the fold-train rows exceed the default bin construction sample (S-i: minus one, above the limit); confirms CF-P5-3 at the level of a fold-job | the LightGBM options to the Owner before the STEP 3.3 contract (CF-P5-3) |
| L-P6-1 | the memory limitation of draft 02 §5: every band `G` | evidence 18, `docs/18`, the thesis |

## 8. State left

- Repository: branch `step-3-2-models` at `9a474728c7e44f3aa35bba76a9ef71da8215ffb3`, nothing written by these runs.
- Copy 11: `pytest-tmp/` holds the report and the two result files of run 3 (never opened directly); the
  standard-error files of §2 and `sv-stderr-1.txt`, all tested empty and never shown. Nothing is deleted. Copies 01 to
  10 untouched since their runs.
- AG-1 (Pha 1 to 6 complete) is the Owner's next gate; Pha 7 is not started.
