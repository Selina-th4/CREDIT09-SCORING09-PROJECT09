# STEP 3.2 — Pha 0 proof P0-J: the `--junitxml` report on a synthetic test (draft 01)

**Status:** for the Owner's acceptance (contract §E, "Proof before each run"; §F "Must not execute: any test without
its accepted proof"). Written on 2026-10-26 at 18:13 +07. Nothing of it has been run.

**Purpose.** Contract §E marks `--junitxml` `[UNVERIFIED for the pinned pytest version; checked at Pha 0 on a
synthetic test]`. This run checks, with the pinned pytest (`requirements.txt`: `pytest==9.1.1`; the interpreter
reports pytest 9.1.1 and Python 3.12.4, Pha 0 record P0-10), that the command of §E writes a JUnit report that
`test_results_table_r7.py` turns into the table of §F.2 item 2, for a pytest exit code of one.

**What runs.** One synthetic test file written by the implementer, outside the repository, with no import of the
repository and no file access: `pha0_synthetic_test_junitxml_check.py` in `step32-execution/` (SHA-256
`41f6b5d5d2d3c9cbf42f34de26dc68578ab40c1dd6dcc1b75c506ef6586cb1f9`, no numeric character), copied as
`test_junitxml_check.py`. Its full text:

```python
import pytest


def test_synthetic_pass():
    assert True


def test_synthetic_fail():
    assert False


def test_synthetic_skip():
    pytest.skip("synthetic skip")
```

**Where.** `/Users/tranhien/credit09-test-copies/00-synthetic-junitxml/` (written `R` below), in the copy root, which
is outside every git working tree and every backup once the Owner's check of the copy root passes. It is not a copy of
a commit: it holds only `tree/test_junitxml_check.py`, `pytest-step32-empty.ini`, the pytest base folder `pytest-tmp/`
and `table-stderr.txt`. Its name does not follow `<nn>-<commit12>/` for that reason. The implementer does not delete
it; the Owner deletes it with the copies when the STEP closes.

**Exact commands** (after the Owner's check of the copy root and this acceptance; each block run as written):

```bash
R=/Users/tranhien/credit09-test-copies/00-synthetic-junitxml
test -e "$R" && echo "EXISTS - stop" || mkdir "$R" "$R/tree"
cp /Users/tranhien/CREDIT09-local-drafts/step32-execution/pha0_synthetic_test_junitxml_check.py "$R/tree/test_junitxml_check.py"
cd /Users/tranhien/CREDIT09-SCORING09-PROJECT09 && git show 4cec8b2328ffb1474647f0cee0cfd9ba8626ae17:docs/evidence/17-phase-3-intake/records/pytest-step31-empty.ini > "$R/pytest-step32-empty.ini"
shasum -a 256 "$R/tree/test_junitxml_check.py" "$R/pytest-step32-empty.ini"
```

```bash
R=/Users/tranhien/credit09-test-copies/00-synthetic-junitxml
rm -f "$R/pytest-tmp/report.xml"
cd "$R/tree" && env -i HOME="$HOME" PATH=/usr/bin:/bin PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONDONTWRITEBYTECODE=1 GIT_CEILING_DIRECTORIES=/Users/tranhien/credit09-test-copies /Users/tranhien/venvs/credit09-py312/bin/python -I -B -m pytest -c "$R/pytest-step32-empty.ini" --rootdir="$R/tree" --noconftest -p no:cacheprovider --import-mode=importlib --basetemp="$R/pytest-tmp" --junitxml="$R/pytest-tmp/report.xml" -q --tb=no -rN --disable-warnings test_junitxml_check.py > /dev/null 2>&1; status=$?
case "$status" in 0) echo "pytest exit: zero";; 1) echo "pytest exit: one";; *) echo "pytest exit: other";; esac
/Users/tranhien/venvs/credit09-py312/bin/python -I -B /Users/tranhien/CREDIT09-local-drafts/step32-contract-r7/tools-rev3/test_results_table_r7.py "$R/pytest-tmp/report.xml" "$status" 2> "$R/table-stderr.txt"; tool=$?
case "$tool" in 0) echo "table tool exit: zero";; 2) echo "table tool exit: two";; *) echo "table tool exit: other - stop (OD32-12)";; esac
if [ ! -s "$R/table-stderr.txt" ]; then echo "table tool stderr: empty"; elif [ "$(cat "$R/table-stderr.txt")" = "test_results_table_r7: nothing shown (exit code not accepted, or the report could not be read, parsed or masked)" ]; then echo "table tool stderr: the fixed line"; else echo "table tool stderr: other - stop (OD32-12)"; fi
```

The console output of pytest is discarded and never shown; the report is never opened directly; the standard error of
the tool is compared with its fixed line and never shown.

**Expected results.**
- First block: two SHA-256 values, `41f6b5d5d2d3c9cbf42f34de26dc68578ab40c1dd6dcc1b75c506ef6586cb1f9` and
  `8250d20f42b419af40706490ead78aabab9feba93eab09a3f626e3de5256e1f4`.
- Second block: `pytest exit: one`; then the table, whose test column is expected [I] to read as below:

  ```text
  position | test | outcome
  A | test_junitxml_check::test_synthetic_pass | passed
  B | test_junitxml_check::test_synthetic_fail | failed
  C | test_junitxml_check::test_synthetic_skip | skipped
  total: passed A, failed A, error none, skipped A
  ```

  then `table tool exit: zero` and `table tool stderr: empty`.

**PASS when:** pytest exit one; the table holds three rows in the order pass, fail, skip with those outcomes and the
total line; the tool exits zero with an empty standard error. A different test column with the same rows and outcomes
is recorded as found and is not a failure. Any other result is recorded by its words only and goes to the Owner; under
OD32-12 a tool exit other than zero and two, or a standard error other than the fixed line, stops the work and only
the exit word is reported.

**Safety.** No file of the repository is opened except the blob of the pytest configuration file at the base, through
the permitted form `git show <commit>:<exact file>`, redirected into the run folder and never shown. No path under
`src/` or `tests/` is used; no test of the repository runs; no data is read. `-I`, `env -i`,
`PYTEST_DISABLE_PLUGIN_AUTOLOAD=1`, `--noconftest`, `-c` with the empty file and `--rootdir` keep the run inside `R`;
every file the run writes is inside `R`. No git command runs inside `R`.
