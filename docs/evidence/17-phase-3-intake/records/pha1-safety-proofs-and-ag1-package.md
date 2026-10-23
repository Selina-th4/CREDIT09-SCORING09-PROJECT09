# STEP 3.1 — Pha 1 outputs: safety proofs (§E) and the AG-1 package (outside the repository)

**Status:** `[DRAFT FOR AG-1 — NOT ACCEPTED]`. Written on 2026-10-23 (about 03:30 +07) by the implementer under AG-0
(Pha 1). No test, no script run and no Development read has happened. Nothing is staged or committed. HEAD
`bc1b4a07add15e06191cfd98efb6cf9e11466885`.

## 1. Files for AG-1

| File | State | Lines | SHA-256 |
|---|---|---|---|
| `scripts/phase3_intake.py` | new, untracked, working tree only | 1345 | `ea3d8362b82a8dc53ba99d96ce68fe64898784d46129bf0e7509d36ab9bfd420` |
| `tests/test_phase3_intake.py` | new, untracked, working tree only | 737 | `f4777d43f7f59ad6730bb3fa9c124d90a77b4ed703f29b8373a3e45a34852550` |
| `~/CREDIT09-local-drafts/step31-execution/pytest-step31-empty.ini` | new, outside the repository; the `-c` file of the test command; content `[pytest]` | 1 | `8250d20f42b419af40706490ead78aabab9feba93eab09a3f626e3de5256e1f4` |

The first script version is kept, superseded, at `~/CREDIT09-local-drafts/step31-execution/pha1-code-v1/phase3_intake.py`
(SHA-256 `7d9524fd6e366bcb1e9a56491bfdcd60992d4d8ef89dc6b048d3c10502877283`); it was written before the frozen
contract's schema was read and assumed field names that do not exist.

## 2. What the run mode does, in order

1. **Static scan.** `src.pipeline.splits.access_scan` on the repository; a violation that names one of the two new
   files stops the run (I9 FAIL), before any input is read.
2. **Evidence 16 extract.** Read through the open function C-2; its SHA-256 is compared with the recorded value
   (`5b28573e…5845`; BLOCKED on a difference); only `inputs.pins` and `closure_matrix.items` are used.
3. **I1.** The byte-only SHA-256 of the frozen contract, the feature table and `splits.json`, in that order, each
   compared at once with its pin; the first result other than EQUAL stops the run (DIFFERENT: FAIL; MISSING or
   REPEATED: BLOCKED), so no further file is read.
4. **Frozen contract.** Read; its SHA-256 must equal the I1 value (FAIL otherwise); parsed; only `entries`, `fields`,
   `header.ablation`, `header.eligibility` and `header.policies` are accessed (`OD31-12`); a schema check stops with I2
   BLOCKED and the failing field name.
5. **I2, contract part.** The input-contract facts, the binary-predictor record and the EXT_SOURCE lineage.
6. **I4 and I5,** before any Development read.
7. **`load_development`** inside one guard: on any exception only its class and the call name are recorded, status
   ERROR, exit 3; `splits.json` is hashed again after the call (I1 FAIL if it changed). Only the IDs and the folds
   are taken from the returned value, by name (`splits.ID`, `"fold"`).
8. **Feature table.** Hashed and read through the same file handle; only the columns of the frozen contract (key,
   label, 15 string and 491 numeric predictors); a missing column is I2 FAIL.
9. **I2, data part.** The positive-class fact (decision D-B).
10. **I3 (a).** The identifier checks in memory; the two membership hashes (canonical texts); the per-fold positive
    rates.
11. **I6.** The 365243 scan of every numeric predictor; BLOCKED when an official description is not supplied
    (decision D-C), before any Owner-only record is written.
12. **Reserved-token flags** (UD-19 option (a)).
13. **A.10.** Computed, checked against its schema, written once to `<OWNER_FOLDER>/step31-a10-owner-record.json`
    (exclusive create; refused inside the repository or the records folder); any failure writes nothing and makes
    I12-a BLOCKED.
14. **A.14.** The same safeguards, `step31-a14-owner-record.json`; a failure is the §Q stop "A.14: STOPPED".
15. **Evidence.** Assembled; the I8 allow-list check; I12-b (the A.10 item (6) statement present in the evidence and
    in the rendered `docs/17`); the allow-list check again on the exact bytes; the folder-argument check on the bytes
    (I9 FAIL); the atomic writes of evidence 17 and `docs/17` (EV17-WRITE); both read back and compared with the
    checked bytes (I8 FAIL on a difference).

On a stop, only a stop record is written to evidence 17: the point, the kind, the gate and the status, never a value.
The exit code follows 3 > 1 > 2 > 0. The validate mode reads evidence 17 and `docs/17` only and compares the
re-rendered bytes (I10).

## 3. The evidence-17 allow-list (fixed in the code)

Field names: `additivity`, `affected`, `baseline_comparability`, `binary_predictors`, `category_frequency`,
`cf_365243`, `cf_h_6_r4_inventory`, `cf_id`, `check`, `checked_fields`, `checks`, `class`, `column`, `complete`,
`completion_criterion`, `component`, `components`, `constant_columns`, `derived_from`, `derived_from_drop_list`,
`development_ids_sha256`, `drop_list`, `environment`, `evaluated_at`, `evidence_13_reading`, `ext_source_lineage`,
`f01`, `fact`, `facts`, `features`, `files`, `finished_utc`, `flags`, `fold_assignment_sha256`, `fold_label`, `folds`,
`function`, `gate`, `gates`, `id`, `identified`, `input_contract`, `interpretability`, `inventory`, `is_raw_input`,
`item`, `kind`, `level`, `levels`, `lineage`, `missing_semantics`, `missingness`, `mode`, `note`, `numpy`,
`obligations`, `official_descriptions`, `open_record`, `option`, `options`, `owner_comparison`, `pandas`, `part`,
`parts`, `path`, `pending`, `pins`, `pinned_sha256`, `point`, `policy`, `positive_rate`, `positive_rates`, `predictor`,
`predictors`, `presence_aggregates`, `publication_rule`, `pyarrow`, `python`, `reason`, `receiving_step`,
`recomputed_sha256`, `reserved_token_present`, `result`, `rule`, `run`, `schema`, `sha256`, `share`, `share_by_fold`,
`share_missing`, `share_of_rows`, `source`, `source_columns`, `source_tables`, `started_utc`, `statement`,
`states_unchanged`, `static_scan`, `status`, `step`, `stop`, `text`, `title`, `token_flags`, `transform_ref`, `triage`.

Numbers are allowed only in `positive_rate`, `share`, `share_missing` and `share_of_rows`, each a float from 0 to 1
with at most four decimals, or the string `"< 0.0001"`. Any other number, any field outside the list, a count field,
a per-category count, a category-band count or a share-class field makes I8 FAIL. Other values are strings, booleans
or null.

## 4. Safety proofs (§E: the eight items of the revision-5 draft §E)

### 4.1 `tests/test_phase3_intake.py` — 48 test functions, 80 node IDs expected at collection

Exact command (run by the implementer in Pha 2, after AG-1; `<BASETEMP>` is a new, empty folder outside the
repository and the Owner-only folder, given as a real path without a symlink, for example under the session
scratchpad `/private/tmp/claude-501/…/scratchpad/pytest-basetemp-step31`):

```bash
cd /Users/tranhien/CREDIT09-SCORING09-PROJECT09 && env -i HOME="$HOME" PATH=/usr/bin:/bin PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 /Users/tranhien/venvs/credit09-py312/bin/python -I -B -m pytest -c /Users/tranhien/CREDIT09-local-drafts/step31-execution/pytest-step31-empty.ini --rootdir=/Users/tranhien/CREDIT09-SCORING09-PROJECT09 --noconftest -p no:cacheprovider --import-mode=importlib --basetemp=<BASETEMP> -v tests/test_phase3_intake.py
```

| # | Item | Proof | Status |
|---|---|---|---|
| 1 | Exact command | as above: the interpreter `~/venvs/credit09-py312` lies outside the repository (decision D-A); the explicit file covers every node ID; the working directory is the repository; `-B` replaces `PYTHONDONTWRITEBYTECODE=1`, which `-I` would ignore; `-p no:cacheprovider` | READY, subject to D-A |
| 2 | No pytest configuration; `PYTEST_ADDOPTS` and `PYTEST_PLUGINS` unset | `-c` names an empty file outside the repository, so no repository configuration file is read; none exists at the root (checked: no `pytest.ini`, `pyproject.toml`, `tox.ini`, `setup.cfg`); `env -i` clears every environment variable | PROVEN |
| 3 | Auto-loaded plugins | `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1`; the only entry-point plugin of the interpreter is `anyio`, not loaded; built-in plugins only, with the cache provider off | PROVEN |
| 4 | No `conftest.py` | `--noconftest`; none exists at the root, in `tests/` or in `scripts/` (checked) | PROVEN |
| 5 | Import closure, including files executed through `importlib` | the test module imports the standard library, numpy, pandas, pyarrow and pytest from the interpreter outside the repository, and executes `scripts/phase3_intake.py` through `importlib` (written by the implementer, read in full). The script's top level imports the standard library, numpy, pandas and pyarrow and defines constants only (`Path(__file__).resolve()` and `Path.home()`; no file is opened). `src` is imported only inside `splits_module`, reached only from `default_loader` and `default_scanner`; no test calls them: every test that runs the intake passes its own loader and scanner, and the validate mode reaches neither. `tests/__init__.py` is empty (0 bytes, unchanged against HEAD). The end-to-end test asserts that `src.pipeline.splits` is not in `sys.modules` | PROVEN (static) |
| 6 | Fixtures | requested: `tmp_path`, `monkeypatch` and `capsys`, built-in; no autouse fixture in the module; no conftest fixture | PROVEN |
| 7 | Paths opened; glob roots; symlinks | every path the tests open or write lies under `<BASETEMP>` (a synthetic repository, records folder and Owner-only folder); in addition the import reads the script and pytest reads the test file; no glob or directory walk in either file (static scan); with `--basetemp`, pytest creates no `pytest-current` symlink; neither new file is a symlink (checked) | PROVEN, `<BASETEMP>` fixed at run time |
| 8 | Tracked tree and file list unchanged | `-B` writes no bytecode, the cache provider is off and every write goes to `<BASETEMP>`; after the run: `git status --porcelain --` on the STEP files and `git diff --quiet HEAD --` on the protocol and `docs/00-pham-vi-du-an.md`. The implementer cannot list `__pycache__` (a project hook blocks it; not worked around); the Owner may check it | READY; limit stated |

### 4.2 The Development run (launched by the Owner, P6)

```bash
cd /Users/tranhien/CREDIT09-SCORING09-PROJECT09 && env -i HOME="$HOME" PATH=/usr/bin:/bin /Users/tranhien/venvs/credit09-py312/bin/python -I -B scripts/phase3_intake.py run --owner-folder <OWNER_FOLDER>
```

| # | Item | Proof | Status |
|---|---|---|---|
| 1 | Exact command | as above, with the placeholder; the Owner replaces it in the Owner's own terminal outside the Claude application, with history saving off (P6) | READY, subject to D-A |
| 2–4, 6 | pytest items | not applicable | — |
| 5 | Import closure | the script's own imports as in 4.1, plus `src.pipeline.splits` and its module-level imports (`src.config`, `src.pipeline.evidence`, `src.pipeline.staging`, scikit-learn, `pyarrow.compute`, …). The module-level code of these `src` files has not been read: R-C1 covered `load_development` only and R-C7 the import lines and `read_json` | **BLOCKED until R-C9 (decision D-E)** |
| 7 | Paths opened | the allow-list of C-2 (the extract, the frozen contract, the feature table, `splits.json`, evidence 17 and `docs/17` with their temporary files, the two Owner-only records); in addition `access_scan` reads the text of every `*.py` file under `src/`, `scripts/` and `tests/`, and the import system reads the `src` modules, both outside the C-2 function. The symlink check of the two data files (`test -L`, no open) is made immediately before the run, in Pha 2 | READY after AG-1 |
| 8 | Tracked tree unchanged | after the run only evidence 17 and `docs/17` are new: `git status --porcelain --` on the exact files; `git diff --quiet HEAD --` on the protected files; the Owner's S-1 after the run | READY |

### 4.3 The validate mode

```bash
cd /Users/tranhien/CREDIT09-SCORING09-PROJECT09 && env -i HOME="$HOME" PATH=/usr/bin:/bin /Users/tranhien/venvs/credit09-py312/bin/python -I -B scripts/phase3_intake.py validate
```

Items 5 and 7: the validate mode imports only the script's own modules (no `src` import) and opens only evidence 17 and
`docs/17`. PROVEN (static). Item 8 as in 4.2.

### 4.4 The static scan as a direct call (only if chosen under D-E)

Its import closure is that of 4.2 item 5: **BLOCKED until R-C9.**

## 5. Static and allow-list results (no execution)

- `ast.parse` and `compile` of both files: OK.
- Comments and docstrings against the constraints of R-C5 (no decision code, no PHASE or STEP progress, no `plans/`
  path, no contract or plan section, no run instruction, no runtime estimate, no Owner decision), and no bare string
  statement: no finding.
- C-3 markers (`data/sealed`, `holdout_ids`, `holdout_feature_table`, `unlock_log`, case-insensitive) and the gated
  names: absent from both files. No glob or directory walk. No path literal under `data/` other than
  `data/processed/feature_table.parquet`. No hidden Cf or Cc character. No line over 120 characters.
- Attributes of the `splits` module used by the script: `ID`, `load_development`, and `access_scan` through
  `splits_module`. No seal function, no other loader.
- The test file uses no attribute of `splits` and imports no `src` module.
- The triage table equals the 58 SEMANTICALLY UNRESOLVED components of the extract (checked at 03:12:30 +07).
- Not yet available: the result of `access_scan` itself (decision D-E).

## 6. Decisions for AG-1

| # | Point | Options | Recommendation |
|---|---|---|---|
| D-A | Interpreter outside the repository (§B item 7, "TO BE CONFIRMED") | (1) `~/venvs/credit09-py312`, Python 3.12.4, numpy 2.5.3, pandas 2.2.3, pyarrow 25.0.1, scikit-learn 1.9.0, pytest 9.1.1; (2) another interpreter named by the Owner | (1); it is the only one outside the repository with both pyarrow and pytest |
| D-B | Positive class of `TARGET` (A.2). The frozen contract states only that `TARGET` is the label (`kind`), with `dtype` int64 and `categories` null; no field states the positive class | (1) record the fact as VERIFIED from two sources outside the frozen contract, stated in its source field: `TARGET` takes only the values 0 and 1 on Development with no missing value (read in the run, a column A.5 needs), and the protocol's "predicted probability of class 1"; (2) keep "from the frozen contract only": the fact is UNVERIFIABLE, I2 is BLOCKED and the run stops before the Development read | (1), as the code does now |
| D-C | The official column description in the 365243 evidence (A.9, from the revision-5 draft §A.6). It is in `HomeCredit_columns_description.csv`, which STEP 3.1 does not read; the frozen contract has no description field. Which predictors hold 365243 is known only in the run: `DAYS_EMPLOYED` is expected; aggregates of the previous-application DAYS columns may also hold it (an inference from the public data, not verified here) | (1) before the run, the Owner copies with the Owner's own means the description of each candidate source column into the script; an affected predictor whose column has none makes I6 BLOCKED, and the run stops before the Owner-only records; (2) STEP 3.1 records, for each affected predictor, its source columns and "not quoted: the description file is not read in STEP 3.1"; the quote is added when S2 is decided before the STEP 3.2 contract; I6 PASS on the evidence and the option table (an `OD31-n` row; a one-line change of the code and one test) | (2): it needs no read of a raw-data folder and cannot stop the run on an unforeseen column; the quote serves the S2 decision, which comes later |
| D-D | Purpose of R-D5 | (1) extend it to A.9 (lineage and the 365243 policy), A.10 and A.14 (the predictor lists) and A.11 (the inventory), for Pha 1 and Pha 2, and record the read of 02:43 +07 as a purpose deviation (feature names only); (2) keep A.2 to A.4: then A.9 to A.14 cannot use the contract and the run cannot complete as designed | (1) |
| D-E | Import closure of the run and how C-3 runs | (1) grant R-C9: the module-level statements only (imports, constants, top-level calls; no function body) of `src/pipeline/splits.py`, `src/config.py`, `src/pipeline/evidence.py` and `src/pipeline/staging.py`; then a direct call of `access_scan` before AG-1 with its proof, so that the static result is known; the run also calls it first and records the result in evidence 17; (2) only the call inside the run, after R-C9; a violation then stops the run at its start; (3) its pytest: not proposed (`tests/test_holdout_seal.py` is a scan owner and is not read) | (1) |
| D-F | Mode names (U17-MODES) | accept `run` (the single Development run) and `validate` (the I10 re-render, which reads only evidence 17 and `docs/17`); the §E row that reads "`scripts/phase3_intake.py validate` — the single Development run" is wording kept from the revision-5 draft and means the run mode | accept |
| D-G | Order of evaluation | I4 and I5 are computed before the Development read and I6 before the Owner-only records; a FAIL or BLOCKED there stops the run (§Q) and is written in the stop record; on a complete run they are recorded when evidence 17 is written. I8 is computed on the exact bytes before the atomic write, then confirmed on the written bytes | accept |
| D-H | CF-H-6.r4 inventory: the bureau columns of CF-H-8.D5 are not named in the sources read | (1) recorded as pending, completed before the STEP 3.2 contract (slot S4); (2) the Owner names the columns now | (1) |
| D-I | Wording of the grants of 02:19 +07 (R-C8, `OD31-16`) | the Owner confirms or restates them for the record | confirm |
| D-J | Untracked files present at the start of this session: `docs/khao-sat-chi-so-credit-scoring.md`, `docs/tieu-chi-danh-gia-du-an.md`, `plans/reports/code-review-261002-2236-step-2-4-review-2-report.md`, `plans/reports/code-review-261003-1546-step-2-4-review-3-report.md` | none for STEP 3.1: not opened, not touched; reported only | — |

After the decisions: the implementer applies D-C (2) if chosen and any other change, repeats the static checks and
reports the new SHA-256 values; under D-E (1) the R-C9 read, its proof and the scan call follow; then AG-1.

## 7. Pha 2, after AG-1 (nothing below is run before AG-1)

1. The implementer runs the tests (4.1) and records each node ID with its result (I11).
2. The Owner runs S-1 immediately before the run; on a failure or without it, the run does not start (I9).
3. The Owner checks that the two data files are not symlinks (`test -L`, no open).
4. The Owner launches the run (4.2) in the Owner's own terminal, history off, and attests it.
5. The Owner runs S-1 immediately after the run.
6. The implementer runs validate (4.3): I10.
7. The Owner compares the three hashes with evidence 09 (J-2, §F.3).
8. The Owner attests, without opening it, that the A.10 record exists under its approved name (P8).
9. At the AG-2 review the Owner reads the F-01 keys of evidence 13 (I7, P11).

## 8. Deviations and limits

- The R-D5 read of 02:43 +07 went beyond its named purpose (D-D); feature names only.
- The `__pycache__` check of §E item 8 is not available to the implementer (project hook); it was not worked around.
- `access_scan` reads source files outside the C-2 open function; C-3 is the control that requires these reads.
- The positive-class fact rests on sources outside the frozen contract under D-B (1).
- I4, I5 and I6 are evaluated earlier than their recorded point so that a stop comes before the Development read or
  before the Owner-only records (D-G).
- The exact wording of the 02:19 grants is not in the implementer's records (D-I).
