# STEP 3.2 — Pha 4 record (draft 01: runner, scorer and artifacts written; turns 1 and 2)

**Status:** written by the implementer on 2026-10-27 at 16:35 +07 (`date` before the write: 16:35:45), in the session
"Step 3.2 Pha 4", under the Owner's messages headed "Owner, 05:49 NGÀY 27/10/2026" (kickoff), "Owner, 16:06 NGÀY
27/10/2026" (decisions on turn 1; scope of turn 2) and "Owner, 16:24 NGÀY 27/10/2026" (decisions on the stop of turn 2).
Nothing is committed: the four files are untracked on `step-3-2-models` at `1dd8c139d1dac07c36a48c3d3a310d075c79399f`.
No copy was made, no proof written, no test run; gate M6 is not evaluated. The Pha 4 gate line is the Owner's.

## 1. Checks at the start of each turn

| Turn | `rtk` hook check (own command) | M1 at the branch head (contract §D form) |
|---|---|---|
| 1 | `wc -l` on `pha3-record-draft-04.md` and `decision-sheet-2026-10-27-draft-19.md`; last line `total` | PASS at `1dd8c13`, after P4-D2 (§5) |
| 2, start (about 16:10 +07) | same command; `243 total`; exit 0 | PASS: `git show main:<path>` and `git show 1dd8c13…:<path>` for the protocol and the PHASE 3 plan, hashed with `shasum -a 256`: protocol `7ae0707f895f39dee4e4ec8e5c3b92bafac28c6c583750fa7875205f65490fb3`, plan `6129aaa83342671766876ceb6ac93f5d0e2b8568fd41621b8bd0345efa77aade` on both; `cmp` of the two copies of each file exit 0; latest §17 row: version 6, `bb5e224a821527a06e4cabc801a765df925b5e36`, `7ae0707f…` |
| 2, after the 16:24 message (about 16:27 +07) | same command; `243 total`; exit 0 | PASS, same values |

Governing files checked in turn 2 from `main`: contract `e56dd123e70266aa705d46fa1af7282161f4b1b91651b6eb6e90030f50719804`,
STEP 3.2 plan `3457acd575f595cf41cee79aa38a6d1fa2dc588de9e0c9f4f9b055838adfa6bc`, `docs/17-phase-3-intake.md`
`dbdc2fda23aedc3bf0cf985bdfa91299b614d4d9fd04bcb1cb5efe8a7c7b8bc8` (row L-3, whole file). Files of earlier Pha read
under OD32-14 in turn 2, both conditions checked first: `src/models/pipeline_woe.py` (`a525d978…`, last commit
`ef770fb`, `git diff --quiet HEAD --` exit 0) and `src/models/pipeline_common.py` (`436eb40f…`, last commit `1cc56c5`,
exit 0).

## 2. Files written

| File | Lines | SHA-256 now | SHA-256 at the end of turn 1 |
|---|---|---|---|
| `src/models/artifacts.py` | 316 | `7428dd2409d9ba86e92d751d18dda936eaec824349ad110b210f6885b0cb291e` | `b3ca59fa21eea96c62f95e042015a03353de21226404f1a20cf2b91797e13992` |
| `src/models/runner.py` | 939 | `9b62b0395b8ca5791006d82726e9c96d5a7847da19933ea6fc833bed9b82637c` | `c8e54d8b2d89817aa1a0cfa000059079d2bc24cb640ec05f8a1ab84d66b2a196` |
| `src/models/scorer.py` | 553 | `105544d5a95a1cf206a0f329b11042fc892935dbc537db4e6c8b21c3d7302274` (unchanged, SC-1) | same |
| `tests/test_models_runner.py` | 1195 | `a423b35f117ba63252e7b4ea322eb712208993219d85ade0f99e23cd7e8f5fdb` | `0f9284ac3f7a5c4b4d84a79d56dc2404db5d494352f5ecb4bb3b994291df7f15` |

Total 3003 lines; 50 test functions (44 at the end of turn 1), none with a digit in its name.

- `artifacts.py`: hashes, canonical JSON, identifier hash; fitted-step record (CF-H-5.r4 component 2); per-configuration
  column-guard record (CF-NA component 2); run and fold-job directories; A1 with its constraints; A2 with constraints
  (1) to (5), constraint (3) as §21.5 states it (R-P4-1 (b)); every constraint checked before any file is written;
  run manifest and JSON Lines log written once; allow-list storage check.
- `runner.py`: one isolated child per fold-job (`python -I -B`, own process group, standard error discarded,
  environment from an allow-list, home, temporary and working directory in `work/`, 8 threads, 2-hour timeout); P-2
  (ready frame, float64 little-endian predictions, record with the SHA-256 of the bytes sent; hashed in memory under
  §19.9); fold-0 U and U re-run comparison in memory; structured classification; UD-71 check; the fit command's
  Development load through `splits.load_development` with its form check (LD-1, §6); `split_fold` keeps the label out
  of the validation rows; the run halts at the first job that does not complete.
- `scorer.py`: separate scoring command with an explicit repository root; the approval check of §19.10 item 4 steps 1
  to 10, fail-closed; the U hash comparison of item 5; §13 metrics per fold; DEC-060 status; exit 0 when scored, 2 when
  blocked; one status line, never a metric value.

## 3. Changes of turn 2, exact text

### 3.1 `src/models/runner.py`

Module docstring, a paragraph added after the first one:

```text
+A fit run takes its Development rows from one call of ``splits.load_development``; the rows are checked
+against their assumed form and the identifier check before any fold-job starts.
```

After `LIBRARIES = (...)`:

```text
+# The outer-fold column of the rows that ``splits.load_development`` is assumed to return.
+FOLD_COLUMN = "fold"
```

After `HASHED = "hashed"`:

```text
+LOADED = "loaded"
```

After the class `FoldJobOutcome`:

```python
@dataclass(frozen=True)
class DevelopmentLoad:
    """The Development rows of a fit run with the outer fold of each row, or the reasons they were refused.

    ``development`` holds the key, the label and the predictors of the run's configurations, in the order of
    the loaded rows, and ``folds`` the outer fold of each row; both are None when the load is blocked.
    """

    status: str
    reasons: list
    development: pd.DataFrame | None = None
    folds: np.ndarray | None = None
    split_file_sha256: str | None = None
```

After `check_development_identifiers`:

```python
def configuration_predictors(configurations) -> tuple:
    """Return the numeric and the string predictors of all configurations, each listed once in first-use order."""
    numeric, string = {}, {}
    for configuration in configurations.values():
        numeric.update(dict.fromkeys(configuration["numeric_predictors"]))
        string.update(dict.fromkeys(configuration["string_predictors"]))
    return list(numeric), list(string)


def _integer_without_missing(series) -> bool:
    return pd.api.types.is_integer_dtype(series) and not series.isna().any()


def development_form_problems(development, numeric_predictors, string_predictors) -> list:
    """Return how loaded Development rows differ from their assumed form; an empty list means they match it.

    The assumed form is a pandas DataFrame, one row per Development identifier, holding each of these columns
    once: the key with an integer dtype and no missing value; the label with an integer dtype and the values
    0 and 1 only; the outer fold column with an integer dtype, the values 0 to 4 only and each of them
    present; every numeric predictor with a numeric dtype; every string predictor with an object or string
    dtype. Other columns are allowed and not used. Nothing is converted.
    """
    if not isinstance(development, pd.DataFrame):
        return ["development-not-a-data-frame"]
    required = [common.KEY_COLUMN, common.LABEL_COLUMN, FOLD_COLUMN, *numeric_predictors, *string_predictors]
    columns = list(development.columns)
    reasons = []
    if any(columns.count(name) > 1 for name in required):
        reasons.append("development-column-repeated")
    if set(required) - set(columns):
        reasons.append("development-column-missing")
    if reasons:
        return reasons
    if not _integer_without_missing(development[common.KEY_COLUMN]):
        reasons.append("development-key-not-integer")
    label = development[common.LABEL_COLUMN]
    if not (_integer_without_missing(label) and label.isin((0, 1)).all()):
        reasons.append("development-label-not-zero-or-one")
    folds = development[FOLD_COLUMN]
    if not (_integer_without_missing(folds) and set(folds.unique().tolist()) == set(artifacts.FOLDS)):
        reasons.append("development-fold-not-zero-to-four")
    numeric_ok = all(pd.api.types.is_numeric_dtype(development[name]) for name in numeric_predictors)
    string_ok = all(
        pd.api.types.is_object_dtype(development[name]) or isinstance(development[name].dtype, pd.StringDtype)
        for name in string_predictors
    )
    if not (numeric_ok and string_ok):
        reasons.append("development-predictor-dtype-differs")
    return reasons


def load_development_rows(split_file, configurations, feature_table_identifiers,
                          pinned_split_file_sha256) -> DevelopmentLoad:
    """Load the Development rows of a fit run through ``splits.load_development`` and check them before any fit.

    ``split_file`` is the path of the split file that the caller of the fit command gives; it is the only
    argument of the call, passed as a ``Path``, and the file is hashed after the call. The rows must have
    the form that ``development_form_problems`` describes, and their identifiers must pass
    ``check_development_identifiers`` against ``feature_table_identifiers`` and the pinned hash; otherwise
    the result is blocked with its reasons and holds no rows. Return a ``DevelopmentLoad``.
    """
    # Imported here so that a fold-job child, which receives its rows from the parent, never imports it.
    from src.pipeline import splits

    split_file = Path(split_file)
    development = splits.load_development(split_file)
    numeric, string = configuration_predictors(configurations)
    reasons = development_form_problems(development, numeric, string)
    if reasons:
        return DevelopmentLoad(status=BLOCKED, reasons=reasons)
    split_file_sha256 = artifacts.file_sha256(split_file)
    reasons = check_development_identifiers(
        development[common.KEY_COLUMN].to_numpy(), feature_table_identifiers, split_file_sha256,
        pinned_split_file_sha256,
    )
    if reasons:
        return DevelopmentLoad(status=BLOCKED, reasons=reasons, split_file_sha256=split_file_sha256)
    columns = [common.KEY_COLUMN, common.LABEL_COLUMN, *numeric, *string]
    return DevelopmentLoad(
        status=LOADED,
        reasons=[],
        development=development[columns].reset_index(drop=True),
        folds=development[FOLD_COLUMN].to_numpy(dtype=np.int64),
        split_file_sha256=split_file_sha256,
    )
```

### 3.2 `src/models/artifacts.py`

```text
-def check_woe_tables(table, selection, labels, top_k, column_map) -> None:
+def check_woe_tables(table, selection, labels, top_k, column_map, eligible_predictors) -> None:
-    information value; the selection holds K predictors, or every predictor when K is ``"all"`` or exceeds
-    their number; no continuous predictor has more bins than requested; and the WOE columns of the column
-    map are exactly the selected predictors, one column each.
+    information value; the selection holds K predictors, or as many as the configuration's eligible
+    predictors when K is ``"all"``, and a K above that number fails; no continuous predictor has more bins
+    than requested; and the WOE columns of the column map are exactly the selected predictors, one column each.
-    # A configuration with fewer predictors than K keeps every predictor, as the preprocessing does.
-    expected = len(names) if top_k == ALL else min(top_k, len(names))
+    # The expected count comes from the configuration's eligible list, never from the selection table itself.
+    eligible = len(set(eligible_predictors))
+    if top_k != ALL and top_k > eligible:
+        raise ArtifactConstraintError("K exceeds the number of eligible predictors of the configuration")
+    expected = eligible if top_k == ALL else top_k
```

In `write_fold_artifacts`:

```text
-    ``labels`` are the fold-train labels the preprocessing was fitted with. The directory is created here
-    and must not exist.
+    ``labels`` are the fold-train labels the preprocessing was fitted with. Every constraint is checked
+    before anything is written, so a failed constraint leaves no file. The directory is created here and
+    must not exist.
     """
     directory = Path(directory)
-    directory.mkdir(parents=True, exist_ok=False)
     column_map = column_map_rows(preprocessor.schema_, eligible_predictors, excluded_sources)
+    tables = None
+    if isinstance(preprocessor, WoePreprocessor):
+        tables = woe_tables(preprocessor)
+        check_woe_tables(*tables, labels, preprocessor.top_k, column_map, eligible_predictors)
+    directory.mkdir(parents=True, exist_ok=False)
     written = {COLUMN_MAP_NAME: _write_parquet(directory / COLUMN_MAP_NAME, column_map, COLUMN_MAP_SCHEMA)}
-    if isinstance(preprocessor, WoePreprocessor):
-        table, selection = woe_tables(preprocessor)
-        check_woe_tables(table, selection, labels, preprocessor.top_k, column_map)
+    if tables is not None:
+        table, selection = tables
         written[WOE_TABLE_NAME] = _write_parquet(directory / WOE_TABLE_NAME, table, WOE_TABLE_SCHEMA)
```

The committed WOE preprocessing (`pipeline_woe.py`, its `min(K, n)` selection) is not changed.

### 3.3 `tests/test_models_runner.py`

- Added `SPLIT_FILE_BYTES`, `LOADED_COLUMNS`, `_loaded_development` (the synthetic rows with a `fold` column) and
  `_load`, which replaces `src.pipeline.splits.load_development` with a stand-in through
  `monkeypatch.setattr("src.pipeline.splits.load_development", ...)` (in memory; the target must exist), records its
  arguments, and calls `runner.load_development_rows` on a synthetic split file under the pytest base folder.
- Added `test_development_rows_come_from_one_load_development_call_and_pass_their_checks`: one call with one
  positional `Path` and no keyword; status `loaded`; the split-file hash; the returned columns, rows and folds; the rows
  feed `split_fold`; a static check that the runner source holds exactly one call on `splits`,
  `load_development` with one positional argument and no keyword.
- Added `test_development_rows_of_another_form_are_refused_before_any_fit`, ten cases: not a data frame; fold column
  missing; string predictor missing; label column repeated; key as float; label 0 and 2; folds 1 to 5; one fold only;
  numeric predictor as text; string predictor as integers. Each is `blocked` with its reason and holds no rows.
- Added `test_development_rows_that_fail_the_identifier_check_are_refused`: an identifier outside the feature-table
  identifiers; a split-file hash other than the pin.
- Changed `test_woe_table_check_refuses_tables_that_break_a_constraint`: `check_woe_tables(..., ELIGIBLE)` in its two
  calls.
- Added `_woe_fold_tables`, `test_woe_selection_holds_k_predictors_when_k_is_at_most_the_eligible_count` (K = 3,
  K = the eligible count, K = all) and `test_woe_selection_constraint_fails_when_k_exceeds_the_eligible_count`
  (K = the eligible count + 1: the check and `write_fold_artifacts` raise and no directory is created; K = all with one
  more eligible predictor than the WOE step received also fails).
- Changed `test_new_code_calls_no_data_loader_and_no_seal_function`: no string constant of the three source files holds
  `data/` or `artifacts/`.
- Changed `test_approval_check_blocks_an_uncommitted_plan_or_protocol`: parametrised over the plan path and the protocol
  path, each changed alone.
- Added `test_scorer_checks_and_reads_only_the_committed_plan_and_protocol`: the two path constants; the only `show`
  targets are `HEAD:{PLAN_PATH}` and `HEAD:{PROTOCOL_PATH}`; one `diff` call with `diff --quiet HEAD --`.

## 4. Owner decisions recorded

| Item | Decision | Owner message |
|---|---|---|
| E1-P4 | (a) the reading accepted; `static_check_pha4.py` not rerun | 16:06 |
| S-P4-1 | split: item 1 (the `splits.load_development` call and the data loading of the fit command) done in Pha 4, under the Pha 4 row of plan §3 ("`load_development` only"; G-1 for the import-closure proof) and PHASE 3 plan §11 item 2; signature through Q-4 (row L-4 of §F.1); not run on real data in STEP 3.2 (§G); items 2 to 5 open for the STEP 3.3 contract (§9) | 16:06 |
| L7-P4 | (a) no structure view on the whole `src/pipeline/regression.py`; recorded as a limitation; the Owner's own run outside the copy is considered at Pha 7 | 16:06 |
| R-P4-1 | (b) A2 constraint (3) as §21.5 states it: K selected rows when K is a number, the eligible count when K = all; K above the eligible count fails; the preprocessing not changed; one passing and one failing synthetic case. Clarification: "the eligible count" is the eligible list of the run's configuration (the list of A1 constraint (2)), never counted from the woe-selection table; stop if a protocol rule drops predictors before the WOE fit | 16:06; 16:24 |
| C-P4 | (b) one commit after turn 2 | 16:06 |
| E2-P4 | (b) the journal skipped | 16:24 |
| LD-1 | (a) with conditions (1) to (3) (§6); (b) not chosen: a question outside the fixed list changes §F.2 item 6 (OD32-11) and needs a committed `OD32-n` row first (OD-P3-123); (c) not chosen: the Pha 4 row of plan §3 says "`load_development` only" | 16:24 |
| SC-1 | (a) tests only; `scorer.py` not changed | 16:24 |
| CL-1 | (b) a process deviation with no effect; from now on an error of the permission classifier counts as an unexpected output: stop and report before any rerun | 16:24 |

Protocol check for R-P4-1 (protocol version 6, read in turn 2): no rule drops a predictor before the WOE fit. §7: "K
selects the top K of the current configuration's eligible predictors by fold-train-only IV" and "no unregistered
selection or merging step"; §6.4: a numeric predictor entirely missing in F gets "missing bin only" on the WOE branch;
the UD-63 table of §6.2 ("kept") is for the LR branch. The WOE step bins the configuration's numeric and string
predictors, which the column guard keeps inside the eligible list; a configuration whose WOE lists are shorter than its
eligible list therefore fails constraint (3) under K = all, as the failing test shows.

## 5. Incidents and process deviations

- **E1-P4 (turn 1):** `static_check_pha4.py` (scratchpad) ended with exit 1, expected 0: the test file holds `seal`
  and `holdout` as the search patterns of its own static-scan test; the three source files were "none" on every item.
  Stopped under TS-2; not fixed, not rerun. Owner 16:06: E1-P4 (a). Turn 2 used a new script,
  `static_check_pha4_t3.py`, which applies the seal or holdout check and the path-string check to the source files only
  (§8).
- **E2-P4 (turn 2, about 16:1x +07):** `ls nhat-ky-thuc-thi.md && grep -c "load_development" nhat-ky-thuc-thi.md;
  echo "exit: $?"` at the repository root, expected exit 0 or 1 (from `grep`); output `ls: nhat-ky-thuc-thi.md: No such
  file or directory` and `exit: 1` from `ls`. Stopped under TS-2; not rerun, no other search. Owner 16:24: a correct stop
  under TS-2, caused by guessing the path. The advisory session checked that the journal is
  `plans/260925-roadmap-phase-0-10/nhat-ky-thuc-thi.md` (committed, equal to HEAD) and holds no line with
  `load_development`, and that the contract, the two plans and the protocol state neither the signature nor the return
  form.
- **CL-1 (turn 2, process deviation, no effect):** the first `shasum -a 256` of the four new files returned the
  permission classifier's "no verdict (error)"; the same command was run again once, exit 0, the SHA-256 values equal to
  those of turn 1. Owner 16:24: CL-1 (b).
- **P4-D1 (turn 1):** the grep of the §17 heading had a pipe before `$?` and no expected exit stated beforehand; the
  output was as needed; no effect.
- **P4-D2 (turn 1):** the first branch-head step of M1 hashed the working tree with `git diff --quiet` instead of
  `git show <head>:<path>`; redone in the §D form; both passed.

## 6. LD-1: the call and the assumed return form

**The call (for the proof and Q-4).** `runner.load_development_rows` calls `splits.load_development(split_file)` once,
after `from src.pipeline import splits` inside that function (a fold-job child never imports the split module). The
only argument is positional: a `pathlib.Path` built from the split-file path that the caller of the fit command gives;
no keyword argument. The new code holds no path into `data/` or `artifacts/` (static check §8 and the changed static
test). The split file is hashed after the call (as the open record of `docs/17` states for STEP 3.1: "parsed by
load_development only; hashed after the call"). The new code does not call `access_scan`. In STEP 3.2 the call runs only
against the in-memory stand-in of the tests, never on real data (contract §G).

**The assumed return form**, checked strictly right after the call by `development_form_problems`, with nothing
converted:

| Part | Assumed form | Reason code when it differs |
|---|---|---|
| Type | a `pandas.DataFrame`, one row per Development identifier, in the Development order that defines the row positions | `development-not-a-data-frame` |
| Columns | each required column present exactly once; other columns allowed and not used | `development-column-repeated`, `development-column-missing` |
| Key `SK_ID_CURR` | integer dtype, no missing value | `development-key-not-integer` |
| Label `TARGET` | integer dtype, no missing value, values 0 and 1 only | `development-label-not-zero-or-one` |
| Outer fold `fold` | integer dtype, no missing value, values 0 to 4 only, each present | `development-fold-not-zero-to-four` |
| Predictors | every numeric predictor of the run's configurations with a numeric dtype; every string predictor with an object or pandas string dtype | `development-predictor-dtype-differs` |

A form that differs returns `DevelopmentLoad(status="blocked", reasons=[...])` with no rows and no folds, before any fit
and before the identifier check. A matching form then goes to UD-71 (`check_development_identifiers`: the loaded
identifiers against the feature-table Development identifiers that the caller gives, and the split-file hash against its
pin), blocked with that check's reasons when it fails. Only then does the result hold the key, the label and the
predictors (`status="loaded"`) and the folds, for `split_fold`. The column name `fold` and the whole return form are
assumptions (§7 A-6); the arguments are asked through Q-4 at the Pha 4 proof.

## 7. Unverified assumptions

- A-1 XGBoost `predict_proba` returns float32 on the synthetic data (a timing-run test asserts `prediction_dtype`
  `float32` for the pilot booster).
- A-2 macOS adds only `LC_CTYPE` and `__CF_USER_TEXT_ENCODING` to a child's environment.
- A-3 the boosters reach a confirmed stop on the synthetic data at N_max 1000 (oversampling and the pilot corner).
- A-4 the hygiene test passes with the four new files; its count is recorded by the Owner at K3.
- A-5 the signature of `splits.load_development` accepts one positional `pathlib.Path` (Q-4 at the proof).
- A-6 the return form of §6 (open item O-5).
- A-7 `src.pipeline.splits` imports cleanly in the copy and has the attribute `load_development`; otherwise the LD-1
  tests fail at the stand-in.
- A-8 the pandas 2.2.3 dtype predicates behave as used (`is_integer_dtype` false for float64; `is_object_dtype` true
  for an `astype(str)` column; `is_numeric_dtype` false for it).
- A-9 with K = the eligible count + 1 the committed WOE preprocessing fits and selects every synthetic predictor
  (`min(K, n)`), so the failure in the R-P4-1 test comes from constraint (3), not from the preprocessing.
- No code was run and no test ran in either turn.

## 8. Static check of turn 2 (parse only, no import, no run)

Script `/private/tmp/claude-501/-Users-tranhien-CREDIT09-SCORING09-PROJECT09/78e4394b-58d8-4be9-942f-c8ce36e64e9f/scratchpad/static_check_pha4_t3.py`,
run with `/Users/tranhien/venvs/credit09-py312/bin/python -I -B`, expected exit 0; exit 0:

```text
runner.py: parse ok; governance notes: none; control or format chars: none; seal or holdout words: none; data or artifacts path strings: none; split-module calls: ['load_development/1 args/0 keywords']
scorer.py: parse ok; governance notes: none; control or format chars: none; seal or holdout words: none; data or artifacts path strings: none; split-module calls: none
artifacts.py: parse ok; governance notes: none; control or format chars: none; seal or holdout words: none; data or artifacts path strings: none; split-module calls: none
test_models_runner.py: parse ok; governance notes: none; control or format chars: none; test functions: 50; test names with digits: none
```

## 9. Item (3) of the 16:06 message: the scorer's git checks

`committed_state` in `scorer.py` runs `git diff --quiet HEAD -- <path>` on its own for `PLAN_PATH` (the PHASE 3 plan)
and then for `PROTOCOL_PATH` (the protocol), then reads exactly those two paths with `git show HEAD:<path>`, every git
command going through `_git` with `env=git_environment()` (§19.10 item 4 step 2). Tests:
`test_approval_check_blocks_an_uncommitted_plan_or_protocol` (now each path changed alone),
`test_scorer_checks_and_reads_only_the_committed_plan_and_protocol` (new),
`test_every_child_and_git_command_runs_in_a_cleaned_environment`, and
`test_approval_check_passes_with_s_one_filled_and_a_committed_next_approval` (the read path and the plan SHA-256).

## 10. Open items

For the STEP 3.3 contract:

- O-1 §21.2 OOF predictions writer (Parquet).
- O-2 §21.3 per-fold records.
- O-3 §21.4 library defaults of U in the run manifest.
- O-4 the launcher of the U scoring run, with the inputs the fit command's caller gives (the split-file path, the
  feature-table Development identifiers and the pin of the split file).
- Reason for O-1 to O-4 (Owner 16:06): not in M6 or the Pha 4 row; first used at step (4) of STEP 3.3, after S1; the
  `output_kind` values are not registered; §19.10 item 4 step 9 leaves the rest to the STEP 3.3 contract.
- O-5 confirm the return form of `splits.load_development` (§6) before its first real call (LD-1 condition (3)).

For the Owner, outside STEP 3.3:

- O-6 R-P4-1 consequence: with constraint (3) fail-closed and the preprocessing unchanged, an LR + WOE fold-job of the T
  or X run whose K (from {50, 100, 200, all}) exceeds the eligible count of its configuration fails at the artifact
  check, ends in error and halts its run. No count is stated here; the contracts of STEP 3.4 (T) and STEP 3.6 (X) may
  need a check of K against those counts before the runs.
- O-7 L7-P4: L-7 not read; `tests/test_regression.py` stays under U-3, not run in the copy, its earlier STEP evidence
  kept; the Owner's own run outside the copy is considered at Pha 7.
- O-8 the Pha 4 proof: the LD-1 tests import `src.pipeline.splits` through the stand-in target, so their import
  closure needs the L-4 module-level reads and G-1 (`src/loading.py`, module-level mode).

## 11. State left

- Repository: branch `step-3-2-models` at `1dd8c139d1dac07c36a48c3d3a310d075c79399f`; the four files of §2 untracked;
  nothing staged or committed by the implementer. Other untracked files seen in the session-start status
  (`docs/khao-sat-chi-so-credit-scoring.md`, `docs/tieu-chi-danh-gia-du-an.md`, two reports under `plans/reports/`) were
  not touched and are not part of the commit set.
- Commit set: `commit-set-pha4-draft-01.md` (same folder), not run.
- Scratchpad (session-only, kept): the `git show` copies `t2-*` and `t3-*`, `t3-protocol-woe-a1-a2.md`,
  `t3-od3214-pipeline_woe.py`, `t3-od3214-pipeline_common.py`, `static_check_pha4.py`, `static_check_pha4_t3.py`.
- No copy, no proof, no test run; Pha 5 not started.
