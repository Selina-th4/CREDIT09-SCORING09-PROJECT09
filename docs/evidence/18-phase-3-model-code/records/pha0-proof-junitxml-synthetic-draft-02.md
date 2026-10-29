# STEP 3.2 — Pha 0 proof P0-J: the `--junitxml` report on a synthetic test (draft 02)

**Status:** for the Owner's acceptance (contract §E; §F). Written on 2026-10-26 at 18:37 +07. Nothing of it has been
run. It replaces draft 01 (SHA-256 `8e00231a38349ceea5e0b7a9385f6464f9a06d4b9ecd2556ee19346a35a289e9`, accepted by the
Owner on 2026-10-26, decision D-2) for the second block only.

**Why a draft 02.** Draft 01 was run on 2026-10-26 between 18:30 and 18:37 +07. Its first block gave the two expected SHA-256
values. Its second block was typed into the session's shell, which is zsh, where `status` is a read-only variable: the
pytest command of line 3 ran (its console output went to `/dev/null`), the assignment `status=$?` failed with
`read-only variable: status`, and zsh stopped the block. The exit code was not kept, the table tool did not run, and
nothing of the run was shown. The run folder then held `pytest-tmp/report.xml`, which was not opened, and no
`table-stderr.txt`. The pytest command of contract §E carries the same `status=$?` (OD32-9).

**Change from draft 01.** Only this: the second block is given to `/bin/bash` as a quoted here-document, so that its
text, `status=$?` included, runs as written in a shell where `status` is an ordinary variable. The first block is not
run again: `R` already holds `tree/test_junitxml_check.py` and `pytest-step32-empty.ini` with the SHA-256 values that
draft 01 expects. The first command of the block removes the report of the failed run, which is never opened. Purpose,
synthetic test, place, expected results, PASS rule, OD32-12 handling and safety are those of draft 01, restated below.

**Synthetic test:** `R/tree/test_junitxml_check.py`, a copy of `step32-execution/pha0_synthetic_test_junitxml_check.py`
(SHA-256 `41f6b5d5d2d3c9cbf42f34de26dc68578ab40c1dd6dcc1b75c506ef6586cb1f9`): three test functions,
`test_synthetic_pass` (`assert True`), `test_synthetic_fail` (`assert False`) and `test_synthetic_skip`
(`pytest.skip("synthetic skip")`), with no import of the repository and no file access.

**Where:** `R` = `/Users/tranhien/credit09-test-copies/00-synthetic-junitxml/`, not a copy of a commit.

**Exact command** (after this acceptance):

```bash
/bin/bash <<'EOF'
R=/Users/tranhien/credit09-test-copies/00-synthetic-junitxml
rm -f "$R/pytest-tmp/report.xml"
cd "$R/tree" && env -i HOME="$HOME" PATH=/usr/bin:/bin PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONDONTWRITEBYTECODE=1 GIT_CEILING_DIRECTORIES=/Users/tranhien/credit09-test-copies /Users/tranhien/venvs/credit09-py312/bin/python -I -B -m pytest -c "$R/pytest-step32-empty.ini" --rootdir="$R/tree" --noconftest -p no:cacheprovider --import-mode=importlib --basetemp="$R/pytest-tmp" --junitxml="$R/pytest-tmp/report.xml" -q --tb=no -rN --disable-warnings test_junitxml_check.py > /dev/null 2>&1; status=$?
case "$status" in 0) echo "pytest exit: zero";; 1) echo "pytest exit: one";; *) echo "pytest exit: other";; esac
/Users/tranhien/venvs/credit09-py312/bin/python -I -B /Users/tranhien/CREDIT09-local-drafts/step32-contract-r7/tools-rev3/test_results_table_r7.py "$R/pytest-tmp/report.xml" "$status" 2> "$R/table-stderr.txt"; tool=$?
case "$tool" in 0) echo "table tool exit: zero";; 2) echo "table tool exit: two";; *) echo "table tool exit: other - stop (OD32-12)";; esac
if [ ! -s "$R/table-stderr.txt" ]; then echo "table tool stderr: empty"; elif [ "$(cat "$R/table-stderr.txt")" = "test_results_table_r7: nothing shown (exit code not accepted, or the report could not be read, parsed or masked)" ]; then echo "table tool stderr: the fixed line"; else echo "table tool stderr: other - stop (OD32-12)"; fi
EOF
```

The console output of pytest is discarded and never shown; the report is never opened directly; the standard error of
the tool is compared with its fixed line and never shown.

**Expected results:** `pytest exit: one`; then the table, whose test column is expected [I] to read as below:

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

**Safety:** as draft 01. No file of the repository is opened; no path under `src/` or `tests/` is used; no test of the
repository runs; no data is read; every file the run writes is inside `R`; no git command runs inside `R`.
