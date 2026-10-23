# STEP 3.1 — Pha 1 read record (outside the repository)

Reads made by the implementer on 2026-10-23 (after 02:00 +07) under AG-0 (01:38 +07; `OD31-7`), each within its §F.1
scope and read method. HEAD `bc1b4a07add15e06191cfd98efb6cf9e11466885`. No value restricted by a never-output column
is copied here.

## R-C1 — `src/pipeline/splits.py`, `load_development` only

- Method: `grep -n 'def '` on the file to locate the function (lines 289 to 293, before `seal_record` at 294), then
  `sed -n '289,293p'`.
- Text read (lines 289 to 291; 292 and 293 are blank):
  ```python
  def load_development(root: Path) -> pd.DataFrame:
      dev = ev.read_json(root / SPLITS_REL)["development"]
      return pd.DataFrame({ID: np.asarray(dev["ids"], dtype=np.int64), "fold": np.asarray(dev["folds"], dtype=np.int64)})
  ```
- Against STEP 2.2 §H (design, as recorded in `step31-decisions-r1/decision-resolution-report.md`: "free access:
  Development `SK_ID_CURR` and `fold` from `splits.json`"): consistent.
- Against Q-N1 (contract A.5):
  - the function itself prints nothing, logs nothing and writes no file, cache or copy;
  - its return value holds only the Development IDs and the folds, under two names; the Holdout row count is not in
    the returned value, which is stricter than condition (b) allows;
  - it opens no path under `data/sealed/` and calls no seal function;
  - it parses the whole of `splits.json` through `ev.read_json`, a function of another module. What `ev.read_json`
    prints, logs, caches or carries in an error is outside the R-C1 scope ("that function only") and is not verified.
- Result: Q-N1 (a) and (d) verified for the lines of `load_development`; **UNVERIFIED for the call to `ev.read_json`**.
  Under A.5 (d) and (e), the Pha 2 run stays BLOCKED and AG-1 is not granted until that call is checked; the Owner is
  informed. No wider read was made.

## R-C2 — `src/pipeline/splits.py`, `access_scan` and the definitions it uses

- Method: `grep -n 'def '` (the function starts at line 713 and runs to the end of the 725-line file); `sed -n
  '713,725p'`; `grep -n` for the three `SCAN_` names it uses.
- Text read: `access_scan(root)` walks every `*.py` under `SCAN_DIRS = ("src", "scripts", "tests")` (line 49),
  skipping `__pycache__`, passes each file's text to `scan_source(rel, source)` and returns a dict with the keys
  `scope`, `owners`, `allowed_literals` and `violations`. `SCAN_OWNERS = ("src/pipeline/splits.py",
  "tests/test_holdout_seal.py")` (line 50); `SCAN_ALLOWED_LITERALS` begins at line 52 with an entry for
  `scripts/prepare_inputs.py`.
- It reads source files only. `scan_source` and the marker definitions it uses were not read; they stay UNVERIFIED
  (R-C2 stop column). For control C-3, the new script and test must produce no entry in `violations`; how the scan is
  run is decided at AG-1.

## R-C3 — `src/paths.py`, the constants only

- Method: `grep -n` on the constant assignments, then `sed -n '6,21p'`.
- Constants: `PROJECT_ROOT`, `DATA_DIR`, `DATA_RAW`, `DATA_INTERIM`, `DATA_PROCESSED`, `ARTIFACTS_DIR`, `DOCS_DIR`,
  `PLANS_DIR`, `NOTEBOOKS_DIR`, `SCRIPTS_DIR`, `WRITABLE_DIRS`. None names a path under `data/sealed/`.

## R-C4 — `src/loading.py`, narrowed

- Method (narrowed grant): `grep -n` for `def ` and for the lines with `open(`, `Path(`, a data path or a raw-file name.
- Finding: the module is the raw-data loader and checker (raw-file specifications for the Kaggle CSV files; functions
  `sha256_of`, `count_data_rows`, `read_header`, `write_checksums`, `read_checksums`, `verify_raw_data`). It reaches raw
  data, so nothing in it is used or imported by the new code (R-C4 stop column). The lines after a comment on the
  target distribution were not read.

## R-C5 — `tests/test_code_hygiene.py`

- The whole file was read in the Owner's reading under OD-P3-111 item (2)(d) (SHA-256 `8c2167b7…4da0`, unchanged).
  Constraints for the new files: no comment or docstring that records an Owner decision, cites a `DEC-nnn` code,
  reports PHASE or STEP progress, cites a `plans/….md` path or a "contract §" or "plan section", gives run instructions
  (`Run:`, `.venv/bin/python`, `python scripts/….py`) or a runtime estimate; no bare string statements. Runtime strings
  (print, error and argparse text) are not checked.

## R-C6 — `src/pipeline/regression.py` (`governance_counts`) and the manifest tests of `tests/test_regression.py`

- Method: `grep -n 'def '` on both files; `sed -n '128,136p'` (regression.py); `sed -n '488,510p'` and `sed -n
  '555,580p'` (test_regression.py).
- `governance_counts()` reads `docs/quyet-dinh-da-chot.md` (it counts the DEC headings) and `docs/00-pham-vi-du-an.md`
  §13. It is therefore never run or imported in STEP 3.1: running it would read the decision record (OD-P3-42).
- The manifest tests compare the files the manifest lists (105 entries) with their recorded classifications and hashes;
  the listing is built from the manifest (`set(listing) == set(files)`). The four new STEP 3.1 files are not in the
  manifest, and the governance counts depend only on the two documents above. As far as the text read shows, the new
  files change neither. `base_listing` and `manifest_problems` were not read (outside R-C6): UNVERIFIED beyond that.

## R-D1 — `docs/16-phase-2-handoff.md` (SHA-256 `46aec99ce02ccd7a8cc64fc129f33b9f6b1075e8734e1619151d7ea7ebcab6f7`, 192 lines)

- Method: `grep -n '^#'` for the titles; then `sed -n '134,186p'` for §J.
- **STOPPED under the R-D1 stop column ("a granted section shows one of them").** §J shows DEC-060 content: the
  Development figure that protocol §18.1 keeps out of every output, in item B (an approximate value) and in the last
  line of §J (the exact value with its source key); the paragraph "Source of the baseline figure" between them names
  the source without the value. The value is not copied into this record or any other output, and it is used for
  nothing. No absolute Development or Holdout count and no ID was seen in §J.
- The rest of §J was read in the same command: items A and C to H, the register of item I (eight rows: CF-H-6.r4,
  CF-NA component 2, CF-QUESTIONS subitems, F-01, CF-H-5.r4 component 2, CF-365243, STEP 2.5 note, L4) and the list
  of the kinds of items.
- No further read of `docs/16` is made until the Owner decides.

## Not yet read

- R-D2, R-D4, R-D5: the §F.2 steps come first (key names and types by the Owner; the Owner's confirmation under item 4).
- R-D3: read by the Owner only (J-2).
- R-D6, R-D7, R-D8: Pha 2 only, after AG-1.

## Owner decisions of 2026-10-23 on the reads above

- `OD31-10` (02:06 +07): R-C7 granted — the import lines of `src/pipeline/splits.py`, and in the module they name only
  the function `read_json`, to complete the Q-N1 check of A.5 (d) for the call inside `load_development`.
- `OD31-11` (02:06 +07): the R-D1 stop recorded; R-D1 narrowed to the register of §J item I and the list of the kinds of
  items (from the line starting "- **I. PHASE 3 open-obligations register" to the line starting "  CF-H-7.r2 is not a
  PHASE 3 item"), for I4; recorded here and in the PHASE 3 report with C5; not a stop under OD-P3-107 item (3).

## R-C7 — the module bound to `ev`, function `read_json` only

- Method: `grep -n -E '^(import|from) '` on `src/pipeline/splits.py`; then `grep -n 'def '` on the module it names to
  locate the function (lines 29 to 32, before the next function at line 33); `sed -n '29,32p'`.
- `ev` is `src.pipeline.evidence` (splits.py line 16: `from src.pipeline import evidence as ev`).
- Text read (lines 29 and 30; 31 and 32 are blank):
  ```python
  def read_json(path: Path):
      return json.loads(path.read_text(encoding="utf-8"))
  ```
- It prints nothing, logs nothing and writes no file, cache or copy. Its possible errors: a missing or unreadable file
  (the message names the path), a decoding error (the message names a byte position and one byte), a JSON error (the
  message names a line, a column and a character position). None of these messages holds the file's content; the JSON
  error object keeps the document as an attribute in memory, which is never output, since the guard of A.5 (c) records
  only the exception class and the name of the call.
- **Result: Q-N1 (a) and (d) verified for `load_development` and the call it makes**, on the condition that the guard
  of A.5 (c) records only the exception class and the call name, as the contract states. Q-N1 no longer blocks the
  Pha 2 run; AG-1 still follows §C.

## §F.2 item 1 — key names and types listed by the Owner (2026-10-23, about 02:07 +07)

The Owner ran a command printing key names and value types only (no value, no length) and pasted its output.

| File | SHA-256 at listing | Keys that bear on item 4 (restricted content) |
|---|---|---|
| `docs/evidence/16-phase-2-handoff/evidence.json` | `0391a44459578e5fb08c22f124d48cfc5d7c072abc322fba0846a6b9e038ce39` | `handoff_contract.baseline_roc_auc.value` (float): the DEC-060 Development figure; `handoff_contract.text` (string) may hold it too. The keys needed are `inputs.pins` (I1) and `closure_matrix` (I5); no key named for the obligations |
| `docs/evidence/13-pos-card-aggregation/evidence.json` | `e14bdc1e05abc7e816fc3904f2f893493cd594bacc0ea28075c142c1df4b610f` | `membership.hashes.value.holdout_ids` (string): the Holdout membership hash; `sources.{card,pos}.rows.value` with `blocks.{card,pos}.development.rows` (int): source and Development row counts, from which the Holdout counts follow by subtraction; `blocks.{card,pos}.holdout.*` (sealed paths and hashes). The keys needed for F-01 are `blocks.{card,pos}.orphans.rows_null_key`, `blocks.{card,pos}.key_checks.loan_customer_unique` and the provenance strings |
| `docs/evidence/15-quality-leakage-audit/feature_contract.json` | `0f9e26a1f659bd957b32c75e9407832e22f52090c990ef1ed191102d87c5aeb4` | `header.blocks[].holdout.*` (sealed block paths and file hashes); `header.threshold.*` (strings: authority, dec, reference, rule). No count, figure or customer identifier of the Holdout is named; the keys needed for A.2 to A.4 are `entries[]`, `fields`, `header.ablation`, `header.eligibility`, `header.policies` |

The determinations under item 4 are the Owner's.

## Owner decisions of 2026-10-23 (02:12 +07) under §F.2

- `OD31-12` (J1): `feature_contract.json` (SHA-256 `0f9e26a1…aeb4`) holds no Holdout count, figure or identifier and
  no DEC-060 content; the script may parse it and accesses only `entries`, `fields`, `header.ablation`,
  `header.eligibility` and `header.policies`; it never accesses or outputs `header.blocks` or `header.threshold`.
- `OD31-13` (J2): evidence 13 (SHA-256 `e14bdc1e…610f`) holds restricted content and is not parsed; F-01 (A.12, I7)
  is handled under item 9: at the AG-2 review the Owner reads `blocks.card` and `blocks.pos` `.orphans.rows_null_key`
  and `.key_checks.loan_customer_unique` with the provenance strings and records the F-01 record; the script writes only
  the record's frame, awaiting the Owner.
- `OD31-14` (J3): evidence 16 (SHA-256 `0391a444…ce39`) holds DEC-060 content and is not parsed; under item 12 the
  Owner extracts, with the Owner's own command, only `inputs.pins` and `closure_matrix` into
  `~/CREDIT09-local-drafts/step31-execution/inputs/evidence16-pins-and-closure.json` and records its SHA-256; R-D9
  granted: the script parses that extract only; I1 compares the recomputed SHA-256 of the pinned files with the
  extract's pins before any other read; I5 triages the extract's closure items; the script outputs no `basis.quote`.

## Evidence 16 extract (Owner, 2026-10-23, about 02:14 +07)

`~/CREDIT09-local-drafts/step31-execution/inputs/evidence16-pins-and-closure.json`, SHA-256
`5b28573e0f63924d404e964e47131ba564e6d81dd972584418ce872b36845664`, made by the Owner's command from evidence 16 at
`0391a444…ce39` with the keys `inputs.pins` and `closure_matrix` only; the command checked in memory that the extract
holds neither the DEC-060 figure nor the restricted key names, and printed only the path, the SHA-256, the number of
pins (23) and the number of `closure_matrix.items` (64). The contract states 58 items for I5; the script counts the
closure entries by `cf_id` and reports a difference instead of assuming a number.

## R-C8 and the grants of 2026-10-23, 02:19 +07

- R-C8 and `OD31-16` were granted by the Owner at 02:19 +07 (the R-C8 grant may be the row `OD31-15`). Their exact
  wording is in the Owner's chat message of that time and is not reproduced here: **TO BE CONFIRMED by the Owner.**
- R-C8 result, as used in the new code: the canonical texts are `"<int ID>\n"` per Development ID and
  `"<int ID>,<int fold>\n"` per pair, UTF-8, in ascending ID order, hashed with SHA-256 (`ids_text`, `folds_text` and
  `membership_hashes` in `scripts/phase3_intake.py`). The exact command and line range of the R-C8 read were not kept.

## R-D5 — `docs/evidence/15-quality-leakage-audit/feature_contract.json` (Pha 1; `OD31-7`, `OD31-12`)

- 02:41:58 +07, `python3 -I` from the session scratchpad: SHA-256 checked first (EQUAL `0f9e26a1…aeb4`); then only the
  keys `entries`, `fields`, `header.ablation`, `header.eligibility` and `header.policies`. Printed: the field list; per
  entry field the value types, and the distinct values of short categorical fields with the number of entries holding
  each (feature counts); the fields of seven named entries, numbers shown as types only; the predictor count of each
  ablation set and the eligibility tally (feature counts); the eligibility groups (group, state, title, number of
  features); the policy texts. Any string holding a figure-like number was withheld by the command. No row count, no
  figure, no Holdout content and no DEC-060 content was printed. `header.blocks` and `header.threshold` were not
  accessed.
- 02:43:10 +07, same rules: element formats of `source_columns` and `derived_from` (twelve samples each); one entry per
  transform with a non-empty `derived_from`; the predictors whose lineage names `EXT_SOURCE`, `DAYS_EMPLOYED`,
  `DAYS_CREDIT_UPDATE` or `DAYS_CREDIT_ENDDATE`; the presence aggregates; the features of groups E02 and E05; the string
  predictors. Feature names and feature counts only.
- Findings used in the code: `fields` is a list of 14 field names; 508 entries (1 key, 1 label, 506 predictors);
  dtypes `int64`, `double`, `string`; `categories` is null for every entry; `ablation_groups`, `source_tables`,
  `source_columns`, `derived_from` are lists of strings; `is_raw_input` is boolean; the application lineage names bare
  columns and the other tables `table.csv:COLUMN`; `derived_from` elements are `table.csv:COLUMN …` or
  `table.csv rows`; 19 eligibility groups with `group`, `state`, `features`; the tally equals the expected
  460-43-3-0; the ablation header counts are 393-410-489-506 (all predictors; the expected 390-407-486-503 are the
  usable sets); `CODE_GENDER` is absent; the policy `value_365243` is a string; no field states the positive class
  of `TARGET` and no field holds an official column description.
- **Purpose deviation, reported to the Owner:** R-D5 names the purpose A.2 to A.4. The read of 02:43 also listed the
  predictors whose lineage names `DAYS_EMPLOYED`, `DAYS_CREDIT_UPDATE` and `DAYS_CREDIT_ENDDATE`, for the design of
  A.9 and A.11, which R-D5 does not name; under §F.2 item 10 an approval covers its named purpose. The output was
  feature names only. The script also uses the frozen contract for A.9, A.10, A.11 and A.14; the purpose needs the
  Owner's confirmation at AG-1.

## Interpreter outside the repository (about 02:45 +07)

- `which -a` and `find "$HOME" -maxdepth 4 -name pyvenv.cfg` (outside `Library` and the repository), then
  `importlib.util.find_spec` and `importlib.metadata` only; no repository code was run.
- `~/venvs/credit09-py312` (created 2026-10-15 from Homebrew Python 3.12.4): numpy 2.5.3, pandas 2.2.3, pyarrow
  25.0.1, scikit-learn 1.9.0, pytest 9.1.1; one entry-point plugin (`anyio`). No other interpreter outside the
  repository has both pyarrow and pytest.

## Evidence 16 extract — check of the triage table (03:12:30 +07; under the 02:19 grant, wording TO BE CONFIRMED)

- About 03:11 +07: `grep -rl SAME_PERSON` on the STEP 3.1 draft folders and `step31-execution` printed only one file
  name, the extract; no line was printed.
- 03:12:30 +07: SHA-256 EQUAL `5b28573e…5845`. Printed key names only: top `closure_matrix`, `inputs`, `source`;
  `inputs.pins` has 23 elements with the keys `path` and `sha256`, and each of the three pinned paths appears once;
  `closure_matrix` keys `counts`, `entry_and_review_items`, `items`, `not_applicable`, `problems`; item keys `cf_id`,
  `components`, `original_label`, `row_class`; component keys `basis`, `coverage`, `decision_refs`,
  `destination_recorded`, `name`, `state`, `subitems`. The (`cf_id`, `name`) pairs in state SEMANTICALLY UNRESOLVED:
  58, equal to the 58 rows of the script's triage table; none missing, none extra. No `basis` text or other value was
  printed.

## Static checks of the new files (Pha 1, no execution)

- `ast.parse` and `compile` only (venv interpreter, `-I -B`, from the scratchpad); a tokenize and AST scan of comments
  and docstrings for the hygiene constraints of R-C5; the C-3 markers and gated names; glob or directory-walk calls;
  path literals under `data/` other than the allowed file; hidden Cf/Cc characters; lines over 120 characters.
  Result: no finding in either file (after one long test line was wrapped).
- Existence checks only: no `conftest.py` at the repository root, in `tests/` or in `scripts/`; no `pytest.ini`,
  `pyproject.toml`, `tox.ini` or `setup.cfg` at the root; `tests/__init__.py` exists, 0 bytes, unchanged against HEAD;
  neither new file is a symlink. A project hook blocks access to `__pycache__` paths; that check was dropped, not
  worked around.

## R-C9 — grant and read (2026-10-23)

- **Grant:** the Owner's message "DUYỆT" with the R-C9 text, received at about 03:48 +07 (the message gives no time).
  Text as given: "R-C9 (Pha 1, before AG-1). Paths: src/pipeline/splits.py, src/config.py, src/pipeline/evidence.py,
  src/pipeline/staging.py, these four only. Purpose: §E item 5, the import closure of the Development run and of a
  direct call of access_scan. Scope: module-level statements only (imports, assignments, top-level calls, decorators,
  the bodies of top-level if/try/with/for, class-level statements); never a function or method body. Read method: the
  SHA-256 of each file first; grep -n -E '^[^[:space:]#]' to list the top-level lines; sed -n only on the line range of
  a top-level statement that spans several lines and is not a def. Never output: a Holdout count, ID or hash; DEC-060
  content; a path under data/sealed/ copied into code, a report or a record (reported only as "a constant names a
  sealed path"). Stop: a module-level statement opens, reads, lists or hashes a file, or reads an environment variable;
  an import names a src module outside the four; reading would need a function body; the file's SHA-256 changes during
  the read; content outside the scope appears."
- **03:49:02 +07, SHA-256 at the start, all four unchanged against HEAD** (`git status --porcelain --` on the four
  paths, no output): `src/pipeline/splits.py` `d37a364ef471e0afe33aeb642db34c3380a1d56960b2dd2c4beffc582a986b5e` (725
  lines); `src/config.py` `5f9af2ec19444726926abfb251d6a6546016d0a8e00417a2e930fa7674dc7a28` (55);
  `src/pipeline/evidence.py` `25002c1ab34f9a05da8b576bbd1642e7245beb2cc4b505331e08208119046e6f` (34);
  `src/pipeline/staging.py` `5dfa2f8082d2f64c311044840a36e0aa08af0fa376d8b69dce41678d1b71a506` (138).
- **Top-level lines** (one `grep` per file, output masked for hex runs of 32 or more, numbers of five digits or more and
  sealed paths; nothing was masked):
  - `src/config.py`: `from __future__ import annotations`; literal assignments only: `SEED`, `TARGET_COLUMN`,
    `ID_COLUMN`, `POSITIVE_CLASS = 1` (line 14), `APPLICATION_TABLE`, `AUXILIARY_TABLES` (lines 20–27),
    `COLUMNS_DESCRIPTION_TABLE`, `REQUIRED_RAW_FILES` (33–37), `EXCLUDED_RAW_FILES` (41–44), `FAIRNESS_ONLY_COLUMNS`,
    `HOLDOUT_RATIO`, `N_FOLDS`. No import of another module, no call. The three multi-line tuples were not viewed
    (the read stopped first).
  - `src/pipeline/evidence.py`: imports `hashlib`, `json`, `pathlib.Path`; the constants `NEW`, `REUSED`, `DERIVED`;
    six `def` headers. No module-level call. Complete within the scope.
  - `src/pipeline/staging.py`: imports `hashlib`, `pathlib.Path`, numpy, pandas, pyarrow, `pyarrow.compute`,
    `pyarrow.csv`, `pyarrow.parquet`, and **line 13 `from src.loading import read_header`**; the constants
    `READ_OPTIONS`, `PARQUET_OPTIONS` (lines 16–23), `NA_TOKENS` (25–28); `def` headers.
- **STOPPED** under the R-C9 stop condition "an import names a src module outside the four": `src/pipeline/staging.py`
  line 13 imports `src.loading`, the raw-data loader module (R-C4). Its module-level code runs when the run imports
  `src.pipeline.splits`. The R-C4 record stated that nothing in it is used or imported by the new code; it is imported
  transitively. Not read after the stop: the multi-line statements of `config.py` and `staging.py`, and every top-level
  line of `splits.py`. The package files `src/__init__.py` and `src/pipeline/__init__.py`, which also run on import,
  were neither read nor checked. The finding goes to the Owner.

## R-C9 extension — grant, read and output-control incident (2026-10-23)

- **Grant:** "DUYỆT LÚC 03:51 NGÀY 23/10/2026": `src/loading.py`, `src/__init__.py`, `src/pipeline/__init__.py`,
  `src/paths.py`, these four only; module-level statements only, never a function body; the R-C9 read method and stop
  conditions; never output, in addition to the R-C9 list, an absolute row count of `application_train`, of
  Development or of a raw file, reported only as "a constant holds a count"; stop again on an import of another `src`
  module.
- **03:52:14 +07, SHA-256 at the start, all four unchanged against HEAD:** `src/loading.py`
  `57b853711fb33605d0c3274347563d65d95c23e17f305d25718f1e63d1281c43` (5270 bytes); `src/__init__.py` and
  `src/pipeline/__init__.py` `e3b0c442…b855`, 0 bytes each, so no code runs from them; `src/paths.py`
  `446d8ff4486ca4fcef72f361ab6df6407c2e15972a45c13e81dae4f599afafad` (954 bytes). Unchanged after the read.
- **Top-level lines, one masked `grep` per file:**
  - `src/paths.py`: `from __future__`, `from pathlib import Path`; path constants built from
    `Path(__file__).resolve()`; `WRITABLE_DIRS`; one `def` header. No file is opened, read, listed or hashed at module
    level.
  - `src/loading.py`: imports `csv`, `hashlib`, `dataclasses.dataclass`, `pathlib.Path` and `from .paths import
    DATA_RAW` (within the grant); a path constant for the checksum file (built, not opened); a chunk-size constant; a
    frozen dataclass `RawFileSpec` (lines 16–26); `RAW_FILE_SPECS` (lines 27–54); line 57, a constant holding the
    class counts of `TARGET` in `application_train`; line 58, a rate constant (masked); `DICTIONARY_NAME_FIXES`
    (62–65); `DICTIONARY_PHANTOM_COLUMNS`; six `def` headers.
- **Output-control incident:** the masking pattern caught digit runs of five or more but not Python integer literals
  written with `_` separators. The two absolute class counts of line 57 were therefore printed in the implementer's
  tool output at 03:52:14 +07. They are a never-output item of the extension ("a constant holds a count"). They were
  not copied into this record, any other file, a report or a message. No Development count, no Holdout value, ID or
  hash and no sealed path appeared. Cause: an incomplete mask written by the implementer.
- **STOPPED** under the common stop condition "content outside the granted scope appears (a count …): the reading
  stops". Not read after the stop: the fields of `RawFileSpec`, `RAW_FILE_SPECS`, `DICTIONARY_NAME_FIXES`, and the
  remaining R-C9 parts (the multi-line statements of `config.py` and `staging.py`, and the top-level lines of
  `splits.py`). The finding goes to the Owner.

## Masked read of the remaining code (Owner decision of 2026-10-23, about 04:08 +07)

- **Mask:** `/private/tmp/claude-501/…/scratchpad/mask_filter.py`, applied to every `grep` and `sed` output: comments
  withheld; paths under `data/sealed` withheld; hex runs of 16 or more withheld; decimals and exponents withheld;
  digit groups separated by spaces withheld; integers of four or more digits, with or without `_` or `,`, withheld.
  Self-test on the six synthetic strings named by the Owner: all six PASS, before any real code was read.
- **04:09:58 +07, SHA-256 unchanged** for `src/pipeline/splits.py`, `src/config.py`, `src/pipeline/staging.py`,
  `src/loading.py` (as recorded above), at the start and at the end of the read.
- **Read, masked:** `src/config.py` lines 20–27, 33–37, 41–44 (tuples of file names); `src/pipeline/staging.py` lines
  16–23, 25–28 (a dict of Parquet options, a tuple of missing-value tokens); `src/loading.py` lines 16–65 (the
  dataclass `RawFileSpec` with its fields, the dict `RAW_FILE_SPECS` of `RawFileSpec(...)` constructions, the
  class-count and rate constants, `DICTIONARY_NAME_FIXES`); every top-level line of `src/pipeline/splits.py`; its
  multi-line constants (`SEALED_BLOCKS`, `MEMBERSHIP_HELPERS`, `SCAN_ALLOWED_LITERALS`, `SEALED_MARKERS`,
  `GATED_NAMES`); the classes `HoldoutAccessError` and `ArtifactMismatch` (`pass` only); the body of `scan_source`
  (lines 696–712). Every count, path under `data/sealed` and long number appeared masked; nothing sensitive was shown.
- **Access findings:** no module-level statement of the import closure (`src/__init__.py`, `src/pipeline/__init__.py`,
  `src/config.py`, `src/pipeline/evidence.py`, `src/pipeline/staging.py`, `src/loading.py`, `src/paths.py`,
  `src/pipeline/splits.py`) opens, reads, lists or hashes a file or reads an environment variable; the only filesystem
  call is `Path(__file__).resolve()` in `src/paths.py`, which resolves a path without opening a file. No import names a
  `src` module outside the granted files. `scan_source` parses the source text it receives with `ast`, opens no file
  and writes nothing; it uses only `SCAN_OWNERS`, `SCAN_ALLOWED_LITERALS`, `SEALED_MARKERS` and `GATED_NAMES`, and no
  helper function of the module. It returns strings that begin with the repository-relative path of the scanned file.

## Owner decisions of 2026-10-23, 04:21 +07, and the work done under them

- **In effect from 04:21 +07 (the Owner's message):** R-D8 for `data/processed/feature_table.parquet` NOT confirmed
  (no hash of that file; I1 not evaluated); I6 unchanged (official quotes required, none supplied yet); D-D issued (the
  purpose of R-D5 extended to A.9, A.10, A.11 and A.14 for Pha 1 and Pha 2; the 02:43 read stays a purpose deviation);
  D-A, D-B, D-F, D-G and D-H issued within the scope presented; the Pha 1 work package; the 03:52 incident approved for
  the official record, the journal entry drafted by the implementer; no backup push.
- **04:22 +07, previous code version kept:** `step31-execution/pha1-code-v2/phase3_intake.py`
  (`ea3d8362b82a8dc53ba99d96ce68fe64898784d46129bf0e7509d36ab9bfd420`) and `pha1-code-v2/test_phase3_intake.py`
  (`f4777d43f7f59ad6730bb3fa9c124d90a77b4ed703f29b8373a3e45a34852550`).
- **04:22 +07, script edit under D-B:** line 652 of `scripts/phase3_intake.py`, the source text of the positive-class
  fact, now also names `POSITIVE_CLASS = 1` in `src/config.py` and states that no business meaning of class 1 is
  asserted (lines 652–654). New SHA-256 `51a832ae1b0198df20661bd9aec8e08013587ef7358531feb2f72bfd74b7ddd5`, 1347
  lines. Static checks repeated: parse and compile OK; no hygiene, marker, walk, data-literal, hidden-character or
  line-length finding; the scan rules of `scan_source` find nothing.
- **04:23:03 +07, R-D5 read for A.9 (under D-D):** SHA-256 EQUAL `0f9e26a1…aeb4`; key `entries` only; output through
  the tested mask (nothing masked). For the 491 numeric predictors, the source columns whose name begins with `DAYS_`:
  12 columns. `application_train.csv`: `DAYS_BIRTH`, `DAYS_EMPLOYED`, `DAYS_ID_PUBLISH`, `DAYS_LAST_PHONE_CHANGE`,
  `DAYS_REGISTRATION` (one raw predictor each). `bureau.csv`: `DAYS_CREDIT`, `DAYS_CREDIT_ENDDATE`,
  `DAYS_CREDIT_UPDATE`, `DAYS_ENDDATE_FACT` (MIN, MAX, MEAN each). `installments_payments.csv`: `DAYS_ENTRY_PAYMENT`,
  `DAYS_INSTALMENT` (two-stage MIN, MAX, MEAN each). `previous_application.csv`: `DAYS_DECISION` (MIN, MAX, MEAN).
  Limit: which predictors hold 365243 is known only in the run; this list is a candidate list by a name rule, not a
  complete list.

## C-3 static scan — direct call of `access_scan` (2026-10-23, 04:26:15 +07)

- **Approval:** the Owner's message "DUYỆT CHẠY LỆNH ACCESS_SCAN TRÊN", for the exact command of
  `pha1-ag1-decision-drafts-02.md` §3 (received about 04:26 +07; no time in the message).
- **Command:** run verbatim as submitted, by the implementer, from the repository root, with
  `~/venvs/credit09-py312/bin/python -I -B` under `env -i`.
- **Output:** `violations in the new files: 0`, then an empty line; exit 0. No error line.
- **After the call:** `git status --porcelain --` on the four STEP files shows only the two untracked new files
  (evidence 17 and `docs/17` absent); `git diff --quiet HEAD --` exit 0 for the protocol and for
  `docs/00-pham-vi-du-an.md`; SHA-256 of the script `51a832ae…ddd5` and of the test `f4777d43…2550`, unchanged.
- **Result:** C-3 static scan of the new code: no marker and no gated name in `scripts/phase3_intake.py` or
  `tests/test_phase3_intake.py`. The scan reads source text only; it says nothing about data access at run time,
  which C-2 covers.

## I6 — official descriptions supplied by the Owner (2026-10-23, about 04:28 +07)

- **Source:** the Owner ran, in the Owner's own terminal, `grep -E '<the 12 DAYS_ names>|TARGET'
  .../data/raw/HomeCredit_columns_description.csv | iconv -f latin1 -t utf-8` and pasted the 13 output rows into the
  chat. The implementer did not open the description file. Its SHA-256 was not recorded.
- **Used:** the 12 `DAYS_` rows, copied verbatim into `_DESCRIPTION_ROWS` and `OFFICIAL_DESCRIPTIONS` of
  `scripts/phase3_intake.py` (lines 71–114), each with its index, Table, Row and Special field, under the Owner's
  decision of 04:21 +07 (I6 item: a script edit only after the Owner supplies the verbatim text; the Pha 1 work
  package). A check with `ast.literal_eval` against the pasted rows: 12 MATCH, 0 different.
- **Not used:** the `TARGET` row (index 2). D-B as issued asserts no business meaning of class 1; quoting this row in
  the positive-class fact needs the Owner's decision.
- **Code versions:** before, `pha1-code-v3/phase3_intake.py` `51a832ae…ddd5`; after, `scripts/phase3_intake.py`
  `4d90cfc9bcbbc9c68aadc093af0be72cbedbefd78e893ce19dd8e10950d9ce32`, 1388 lines. Static checks repeated: no finding;
  the scan rules of `scan_source`: no finding.
- **Limit:** I6 can PASS only in the run, and only if every source column of every predictor that holds 365243 has a
  quote; a predictor outside the 12 columns makes I6 BLOCKED.

## Owner decisions of about 04:33 +07 and the work done under them

- **Decisions (message received about 04:33 +07, no time stated):** D-B updated with the verbatim official
  description of `TARGET`; I6 accepted with the 12 `DAYS_` descriptions and the `TARGET` description; R-D8 not granted,
  an `OD31-n` proposal drafted outside the repository; the 02:19 grants to be verified, not reconstructed; the final
  journal draft; backup preparation only.
- **04:34 +07, previous code version kept:** `pha1-code-v4/phase3_intake.py` `4d90cfc9…ce32` and
  `pha1-code-v4/test_phase3_intake.py` `f4777d43…2550`.
- **04:34 +07, script edit under D-B:** a constant `TARGET_DESCRIPTION` (lines 115–121) with the verbatim description
  of `TARGET` (index 2) and its source; the source text of the positive-class fact (lines 700–705) now quotes it and
  states that class 1 is "client with payment difficulties" and class 0 is "all other cases", with no other meaning
  asserted. Check against the pasted row: MATCH. New SHA-256
  `e8bdc309a7c0268f19216f3c0377c5c3a388de76e6566f29fd4ec8cad017bbc2`, 1397 lines. Static checks and the scan rules:
  no finding.
- **About 04:36 +07, search for the 02:19 wording:** `grep` of the STEP 3.1 records for `OD31-15`, `OD31-16`, `02:19`
  and `R-C8`: no verbatim text; see `d-i-grants-0219-record-draft-01.md`.
- **Correction (about 04:40 +07):** in the entry above, the source text of the positive-class fact is at lines 699–704 of the script, not 700–705.

## Journal commit by the Owner (2026-10-23, about 04:40 +07)

- Commit `65dbf190b3cfdc9f4d876d6c3c91fd305681f39f` "docs: record the intake code reads, decisions, scan result and deviations before AG-1": the Owner appended `journal-drafts/journal-insert-2026-10-23-pha1-final-01.md` (`64db67d2…c1a5`, 5730 bytes) to `plans/260925-roadmap-phase-0-10/nhat-ky-thuc-thi.md`; 1 file, 73 insertions. Checked by the implementer: `git rev-parse HEAD` as above; `git status --porcelain --` on the journal, no output; the last 5730 bytes of the journal hash to `64db67d2…c1a5`; journal SHA-256 `de28b17744f748549be9c5e3989ccc6ca19decd6e69a0952f2b4dae385faa8db`.
- The pasted terminal output shows no run of the hygiene test between the append and `git add` (OD-P3-53, OD-P3-59); reported to the Owner.

## Owner decisions of 16:11 (2026-10-23) and the work done under them

- In effect from 16:11 +07: the D-K addendum to the journal (the committed entry stays as it is); the Pha 0 correction accepted; the governance-budget proposal as the basis after STEP 3.1, with no control on Development, Holdout, leakage, access or stop conditions relaxed; 12 PHASEs (PHASE 0 to 11) for new documents, README and other documents unchanged in STEP 3.1; R-D8 not issued, a short confirmation request drafted; the hygiene-test result awaited from the Owner; the 02:19 grants verified, not reconstructed; backup preparation only.
- About 16:14 +07: second search for the 02:19 wording, same result (no verbatim text).
- About 16:15 to 16:22 +07, drafts written outside the repository: `journal-drafts/journal-insert-2026-10-23-pha1-addendum-draft-02.md`, `r-d8-confirmation-request-draft-02.md`, `d-i-grants-0219-record-draft-02.md`, `pha2-runbook-draft-01.md`, `ag1-package-draft-03.md`; current code copied to `pha1-code-v5/`. No test, script or data-access command was run.

## Owner decisions of 16:29 (2026-10-23) and the work done under them

- Hygiene test after commit `65dbf19`, from the Owner's pasted output (supplied at 16:29 +07): `~/venvs/credit09-py312/bin/python -B -m pytest -q -p no:cacheprovider tests/test_code_hygiene.py` printed `21 passed in 0.99s`, `exit 0`; the exact time of the run is not shown. The test ran after the commit.
- In effect from 16:29 +07: S-b stays at Pha 3 after the run, no code review added before it; the 02:19 grants unverified in the record and the reads relying on them classified as deviations; R-D8 still not established, no hash of the feature table; backup preparation only.
- About 16:33 to 16:36 +07: `journal-drafts/journal-insert-2026-10-23-pha1-addendum-draft-03.md` and `~/CREDIT09-local-drafts/backup-guide-2026-10-23-draft-01.md` written; manifest draft 05 built after them. No test, script or data-access command was run.
