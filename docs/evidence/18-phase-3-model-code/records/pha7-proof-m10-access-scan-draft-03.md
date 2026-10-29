# STEP 3.2 — Pha 7 proof P7-M10: `access_scan` on the new files in copy 12 (draft 03)

**Status:** for the Owner's acceptance, after the advisory session reads it and its diff from draft 02. Draft 03,
written by the implementer on 2026-10-28 at 19:26 +07 (`date` before the write: 19:26:10), in turn 2 of Pha 7 of the
session "STEP 3.2 Pha 7 — Full suite and evidence", under the Owner's message headed "Owner, 19:17 NGÀY 28/10/2026"
(part B, P7-M10 (b): a new driver that checks where the split module is imported from, the script pins, every
departure from §7 a stop, and the per-file count of two words in the new files). Draft 02
(`pha7-proof-m10-access-scan-draft-02.md`, SHA-256 `2eab55ddb9597422e87e394d9a66f60a79f3562664e0b9dbae39b338121d17f4`),
written under the Owner's message headed "Owner, 19:05 NGÀY 28/10/2026" (M10-Q1 (a), M10-Q2, M10-Q3, P7-M10), and
draft 01 (`pha7-proof-m10-access-scan-draft-01.md`, SHA-256
`104d3962145dcd2acdcde4e4a7d2c2e7d045132a9c232a1d72fe4af328ab6428`) are kept as written. Nothing of it has been run. A
run without the Owner's acceptance line naming the SHA-256 of this file and of the three scripts its block runs (§6)
is BLOCKED.

## 1. What and why

- M10 (contract §D): "`access_scan` on the new files reports no violation"; §G: the new code and tests open no path
  under `data/` or `artifacts/` (static scan with `access_scan`; M10); OD32-31: the `access_scan` part of M10 on the
  new files, carried to Pha 7.
- `access_scan` is `src.pipeline.splits.access_scan` (`docs/17-phase-3-intake.md` line 28). It is code of the
  repository, so it runs in copy 12 only, whose tree is byte-equal to the branch head
  `f4b35a1abe6ffcba513131cd07ab554a74cd0341` (P7-R §1).

## 2. The call (M10-Q2, Q-4 of §F.2 item 6: yes, with this form only)

From the two STEP 3.1 records the Owner named, read by those parts only, each SHA-256 checked first:
`~/CREDIT09-local-drafts/step31-execution/pha1-reads-record.md` (SHA-256
`0ab6470d67ba350d411a75cc2a816e08c3cfc2525af20b8598d06c4e5c51d028`), R-C2 (lines 30 to 40) and C-3 (lines 339 to
352); `~/CREDIT09-local-drafts/step31-execution/pha1-ag1-decision-drafts-02.md` (SHA-256
`f5ebcfbc48432d2acb24029b355eb98144bb9cab50825405fb192754f67666ec`), §3 (lines 56 to 84):

- `access_scan(root)` takes one argument, the resolved root; it walks every `*.py` file under `root/src`,
  `root/scripts` and `root/tests`, skipping `__pycache__`, passes each file's text to `scan_source`, and returns a dict
  whose key `violations` holds the entries, each naming a relative path and a line (the STEP 3.1 output form
  `<path>:<line> …`).
- The STEP 3.1 command (§3 of the second record) called it once on the whole tree with `Path('.').resolve()`, kept the
  entries whose text named its new files, printed their count and the entries, and printed only the class name of an
  error.

The driver keeps that form: one call, root the resolved tree of copy 12. Any other form of the call stops the work
for the Owner.

## 3. The files whose entries are kept

The fifteen files new on the branch (`src/models/__init__.py` existed at the base and is not new):

- `src/models/pipeline_common.py`, `src/models/pipeline_onehot.py`, `src/models/pipeline_woe.py`,
  `src/models/fold_procedure.py`, `src/models/runner.py`, `src/models/scorer.py`, `src/models/artifacts.py`;
- `tests/test_models_import_origin.py`, `tests/test_models_pipeline_common.py`, `tests/test_models_pipeline_onehot.py`,
  `tests/test_models_pipeline_woe.py`, `tests/test_models_fold_procedure.py`, `tests/test_models_runner.py`,
  `tests/test_models_library_checks.py`, `tests/test_models_s8_study.py`.

## 4. Import closure and reads (M10-Q1 (a), M10-Q3)

- **Module-level views in copy 12** (structure view, module-level mode, each a command of its own, exit zero,
  standard error in the session's scratchpad and empty): `src/pipeline/splits.py` (view 13 of P7-R §3), `src/config.py`
  (10), `src/pipeline/evidence.py` (12), `src/paths.py` (9), `src/loading.py` (14, G-1), `src/__init__.py` (8),
  `src/pipeline/__init__.py` (11), and **view 23, `src/pipeline/staging.py`** (L-4, this turn): imports of
  `__future__`, `hashlib`, `pathlib.Path`, `numpy`, `pandas`, `pyarrow` (with `compute`, `csv`, `parquet`) and
  `src.loading.read_header`; three assignments; no call at import time; no file-access call; no process or
  environment call. The closure is the eight files; at import time only `Path(__file__)` in `src/paths.py` and the
  thirteen `Path` constructions of `src/pipeline/splits.py` (constructions only, resolving under `$C/tree`, where
  neither the data folder nor the artifacts folder exists).
- The journal on `main` (lines 2448 to 2451) records the same reading for STEP 3.1, and that `scan_source` parses the
  text it receives with `ast` and opens no file.
- **M10-Q3 (the Owner, 19:05 +07): no.** `access_scan` only lists and reads the text of the `*.py` files under the
  root and parses them with `ast`; it writes nothing and reads no environment variable that changes a path. With the
  root the tree of copy 12, the call touches nothing outside the tree. It reads the text of every `*.py` file under
  `$C/tree/src` and `$C/tree/tests`, the files of U-3 included; that text stays inside the call, and the driver writes
  nothing about any file but the fifteen of §3. The copy has no `scripts/` folder.

## 5. The driver

`pha7_m10_access_scan_r2.py` in `$R` (SHA-256 `d77c4a5e84ea2771660ac2ff429094e58c8e9d312dff748fcb5564fa7e9817e2`;
checked with `compile()` only, never run), which replaces `pha7_m10_access_scan.py` of draft 02, kept as written: it
puts the tree first on `sys.path`, imports `src.pipeline.splits`, checks that the resolved path of that module's file
lies under the resolved tree, as the import-origin test does for the copy's `src` package (§E), calls `access_scan`
once with the resolved tree, and writes to the result file:

- `access_scan: violations in the new files: <count>`, the count as a letter code, `none` for zero (contract §A item 5,
  so that the inner mask leaves it whole), then each entry whose text starts with the path of a file of §3 and a
  colon, one per line;
- or one line `access_scan: stopped, <class name>` when the split module was imported from outside the tree
  (`ImportOriginError`), when the call fails, when `violations` is not a list, or when an entry names a file of §3 in
  another form (fail closed: nothing of that entry is written).

It prints nothing; it exits zero after writing a result and two after writing the stop line. It never writes an entry,
a count or a name of any other file.

## 6. Exact command (after the acceptance)

```bash
/bin/bash <<'EOF'
C=/Users/tranhien/credit09-test-copies/12-f4b35a1abe6f
R=/Users/tranhien/CREDIT09-local-drafts/step32-execution
T=/Users/tranhien/CREDIT09-local-drafts/step32-contract-r7/tools-rev3
PY=/Users/tranhien/venvs/credit09-py312/bin/python
shasum -a 256 -c <<<"d77c4a5e84ea2771660ac2ff429094e58c8e9d312dff748fcb5564fa7e9817e2  $R/pha7_m10_access_scan_r2.py
7999162b73f501d2f46ca97479fd8ab3706a40486628b4cc6f5abee7f619ef6b  $T/mask_numeric_r7.py
080bd40e8a7e1600aefc56e5e985acc46277cba9284609f0eeba6243a725355b  $R/pha7_copy_tree_check_r2.py" > /dev/null 2>&1; pins=$?
case "$pins" in 0) echo "script pins: as accepted";; *) echo "script pins: differ - stop"; exit 7;; esac
rm -f "$C/m10-access-scan.txt"
cd "$C/tree" && env -i HOME="$HOME" PATH=/usr/bin:/bin PYTHONDONTWRITEBYTECODE=1 GIT_CEILING_DIRECTORIES=/Users/tranhien/credit09-test-copies "$PY" -I -B "$R/pha7_m10_access_scan_r2.py" "$C/tree" "$C/m10-access-scan.txt" > /dev/null 2>&1; status=$?
case "$status" in 0) echo "driver exit: zero";; 2) echo "driver exit: two";; *) echo "driver exit: other";; esac
"$PY" -I -B "$T/mask_numeric_r7.py" "$C/m10-access-scan.txt" 2> "$C/mask-stderr-m10.txt"; mask=$?
case "$mask" in 0) echo "mask tool exit: zero";; 2) echo "mask tool exit: two";; *) echo "mask tool exit: other - stop (OD32-12)";; esac
if [ ! -s "$C/mask-stderr-m10.txt" ]; then echo "mask tool stderr: empty"; elif cmp -s "$C/mask-stderr-m10.txt" "$R/fixed-line-mask-tool-r7.txt"; then echo "mask tool stderr: the fixed line"; else echo "mask tool stderr: other - stop (OD32-12)"; fi
"$PY" -I -B "$R/pha7_copy_tree_check_r2.py" "$C" 2> "$C/tree-check-stderr-m10.txt"; check=$?
case "$check" in 0) echo "tree check exit: zero";; *) echo "tree check exit: other - stop";; esac
if [ ! -s "$C/tree-check-stderr-m10.txt" ]; then echo "tree check stderr: empty"; else echo "tree check stderr: not empty - stop"; fi
EOF
```

- Given to `/bin/bash` as a quoted here-document, its text unchanged; no pipe character (P7-R1); the console output of
  the driver discarded; its result shown only through the inner mask (`mask_numeric_r7.py`, SHA-256
  `7999162b73f501d2f46ca97479fd8ab3706a40486628b4cc6f5abee7f619ef6b`).
- Script pins (as S32p-2 for P7-R): before any other command the block checks the SHA-256 of the three scripts it
  runs, with `shasum -a 256 -c` on a here-string, with no pipe character: the driver, `mask_numeric_r7.py` and
  `pha7_copy_tree_check_r2.py` (`080bd40e8a7e1600aefc56e5e985acc46277cba9284609f0eeba6243a725355b`, tried once on copy 12,
  `pha7-proof-tests-copy12-draft-02.md` §1); a mismatch prints `script pins: differ - stop` and ends the block.
- Writes: `$C/m10-access-scan.txt` and the two standard-error files, in the copy folder, outside `$C/tree` (P7-W (a));
  nothing in the tree (`-B`, `PYTHONDONTWRITEBYTECODE=1`; the tree check afterwards).
- Reads: the modules of §4 and the text of the `*.py` files under `$C/tree/src` and `$C/tree/tests`; installed
  libraries of the venv, read only; nothing under `data/` or `artifacts/`, neither of which exists in the copy.
- No git command; no test; no file of the repository is opened.

## 7. Expected result (fixed before the run)

```text
script pins: as accepted
driver exit: zero
access_scan: violations in the new files: none
mask tool exit: zero
mask tool stderr: empty
tree: files 59, directories 9, symlinks 0, other 0
tree names: as the archive
tree check exit: zero
tree check stderr: empty
```

**Map to M10:** the second part of M10 PASS when the result is as expected; a violation in a new file is recorded by
its masked entry and is a FAIL of M10 (contract §D) that goes to the Owner.

## 8. Stops

- Every departure from §7 stops the work and is reported; nothing is rerun (the Owner, 19:17 +07, as S32p-3 for
  P7-R). The departures include: `script pins: differ - stop`; `driver exit: two` (the stop line: the split module
  imported from outside the tree, an error because the copy has no `scripts/` folder, a result of another form, or an
  entry that names a new file in another form) or `driver exit: other`, reported by the masked line (M10-Q3;
  OD32-12); a mask tool exit other than zero, two included; a tree check exit other than zero; a standard error other
  than empty or its fixed line, reported by its exit word only (OD32-12); `tree names: differ - stop`; or counts other
  than 59, 9, 0 and 0.
- A violation in a new file is recorded by its masked entry: M10 FAIL (contract §D), which goes to the Owner.
- An error of the permission classifier is an unexpected output (CL-1). No expectation is changed after a result.

**Known risks `[UNVERIFIED]`:** how `access_scan` walks a folder that does not exist (`scripts/` in the copy); the exact
text form of an entry, which the driver checks rather than assumes; what third-party libraries read inside their own
package folders at import.

**The two words in the new files (the Owner, 19:17 +07).** The fifteen files of §3 were read under OD32-14: for each,
the SHA-256 equals the value recorded for its last commit and `git diff --quiet HEAD --` ends with exit zero
(`pha7-record-draft-04.md` §4). A script counted, per file, the lines that hold either of the words `sealed` and
`holdout`, in any case; the counts, as letter codes:

| File | Lines |
|---|---|
| `src/models/pipeline_common.py` | none |
| `src/models/pipeline_onehot.py` | none |
| `src/models/pipeline_woe.py` | none |
| `src/models/fold_procedure.py` | none |
| `src/models/runner.py` | none |
| `src/models/scorer.py` | none |
| `src/models/artifacts.py` | none |
| `tests/test_models_import_origin.py` | none |
| `tests/test_models_pipeline_common.py` | none |
| `tests/test_models_pipeline_onehot.py` | none |
| `tests/test_models_pipeline_woe.py` | none |
| `tests/test_models_fold_procedure.py` | none |
| `tests/test_models_runner.py` | A |
| `tests/test_models_library_checks.py` | none |
| `tests/test_models_s8_study.py` | none |

The one line is in `tests/test_models_runner.py`, line 805, in the test
`test_new_code_calls_no_data_loader_and_no_seal_function`: an assertion that no word of the parsed runner, scorer or
artifact module holds either word; the two words stand there only as string literals of the test. In the same test,
line 807 holds the names of the two never-read folders as string literals, for the same kind of check.

Prediction `[I]`: `access_scan: violations in the new files: none`, if the markers of `scan_source` are sealed paths and
gated names, as the STEP 3.1 output forms `sealed path literal` and `reference <name>` suggest. Those markers were
never read (STEP 3.1, R-C2): if a bare word or folder name among these literals counts as a marker, the result is one
or two entries of `tests/test_models_runner.py`, M10 then FAIL by §D, which goes to the Owner with the reading that
these literals are the test's own check words, not paths and not calls.
