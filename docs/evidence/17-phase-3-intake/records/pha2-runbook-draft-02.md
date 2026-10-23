# STEP 3.1 — Pha 2 runbook (draft 02)

**Status:** `[DRAFT — NOT TO BE USED BEFORE AG-1]`. Written by the implementer on 2026-10-23 (about 18:30 +07) under
the Owner's decision of 18:11. Draft 01 (`pha2-runbook-draft-01.md`) is kept. Changes from draft 01: §0 names the
current bases (R-D8 through `OD31-17`; the AG-1 rows); a new step 1 checks the code before the tests; the review order
of S-b is no longer open. The folder argument stays the placeholder `<OWNER_FOLDER>` everywhere; the Owner replaces it
only in the Owner's own terminal (FOLDER-PATH, P6). The implementer writes no command that reads evidence 09 (§F.2
item 9).

## 0. Before Pha 2

- R-D8: for `artifacts/splits.json`, granted at AG-0 (`OD31-7`, U-22); for `data/processed/feature_table.parquet`,
  `OD31-17` (commit `b8cda628acd7f0e54ec6a9a7e33d7a5bade60313`). Both hashes are taken only by the script, in the run.
- The amendments `OD31-18` (the purpose of R-D5) and, if issued, `OD31-19` (the positive class), each committed.
- AG-1 granted in writing with its time, and the AG-1 rows (`OD31-10` to `OD31-16`, `OD31-20` to `OD31-23`) committed.
- The review of S-b: at Pha 3, after the run, on the outputs (Owner decision of 16:29).

## 1. Code check — the implementer

Recompute the SHA-256 of the two accepted files and compare them with `OD31-23`:

```bash
cd /Users/tranhien/CREDIT09-SCORING09-PROJECT09 && shasum -a 256 scripts/phase3_intake.py tests/test_phase3_intake.py
```

Expected: `e8bdc309a7c0268f19216f3c0377c5c3a388de76e6566f29fd4ec8cad017bbc2` and
`f4777d43f7f59ad6730bb3fa9c124d90a77b4ed703f29b8373a3e45a34852550`. A different value stops Pha 2.

## 2. Tests — the implementer (I11)

`<BASETEMP>`: a new, empty folder outside the repository and outside the Owner-only folder, as a real path, for
example `pytest-basetemp-step31` under the session scratchpad.

```bash
cd /Users/tranhien/CREDIT09-SCORING09-PROJECT09 && env -i HOME="$HOME" PATH=/usr/bin:/bin PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 /Users/tranhien/venvs/credit09-py312/bin/python -I -B -m pytest -c /Users/tranhien/CREDIT09-local-drafts/step31-execution/pytest-step31-empty.ini --rootdir=/Users/tranhien/CREDIT09-SCORING09-PROJECT09 --noconftest -p no:cacheprovider --import-mode=importlib --basetemp=<BASETEMP> -v tests/test_phase3_intake.py; echo "exit $?"
```

Record every node ID with its result, the exit code and the summary line (80 node IDs expected). Then
`git status --porcelain --` on the STEP files. On any failure, stop: the result is kept and the Owner decides
(`OD31-22`; standby row `d-k-od31-standby-draft-01.md`).

## 3. S-1 immediately before the run — the Owner (§G.1)

```bash
git diff --quiet HEAD -- docs/evidence/09-holdout-seal/unlock_log.json; echo "exit $?"
```

Expected `exit 0`. Otherwise the run does not start: I9 FAIL on a failed check, BLOCKED on a missing one.

## 4. The two data files are not symlinks — the Owner (no file is opened)

```bash
test -L data/processed/feature_table.parquet && echo "symlink" || echo "not a symlink"
```

```bash
test -L artifacts/splits.json && echo "symlink" || echo "not a symlink"
```

Expected `not a symlink` twice. Otherwise stop and report.

## 5. Terminal and shell history — the Owner (P6)

In a new window of the macOS Terminal application, not the terminal inside the Claude application:

```bash
unset HISTFILE; setopt HIST_IGNORE_SPACE; echo "history file: ${HISTFILE:-off}"
```

Expected `history file: off`. With `HIST_IGNORE_SPACE`, a command typed with a leading space is not kept in the
history list once the next command is entered (zsh behaviour as documented; the Owner checks it in step 6).

## 6. The single Development run — the Owner

Type the command with **one leading space**, after replacing `<OWNER_FOLDER>` in the Owner's terminal:

```bash
 cd /Users/tranhien/CREDIT09-SCORING09-PROJECT09 && env -i HOME="$HOME" PATH=/usr/bin:/bin /Users/tranhien/venvs/credit09-py312/bin/python -I -B scripts/phase3_intake.py run --owner-folder <OWNER_FOLDER>; echo "exit $?"
```

Then enter `echo done` and check that the run command is absent from `history | tail -3`.

The run calls `access_scan` first (D-E), then hashes the inputs for I1 (R-D8, `OD31-17`) before any other read.
Expected output on a complete run: `A.10: recorded in the Owner-only record`, `A.14: recorded in the Owner-only
record`, a line that the three recomputed values were written to evidence 17, one line per gate, and `exit 0`. On a
stop: `stopped at <point>: <kind>` and `exit 1`, `2` or `3`. The Owner pastes the output with the folder path removed,
if it ever appears; it should not.

## 7. S-1 immediately after the run — the Owner

The command of step 3. A failure stops the STEP: no AG-2, nothing committed, the evidence frozen, I9 FAIL.

## 8. Validate — the implementer (I10)

```bash
cd /Users/tranhien/CREDIT09-SCORING09-PROJECT09 && env -i HOME="$HOME" PATH=/usr/bin:/bin /Users/tranhien/venvs/credit09-py312/bin/python -I -B scripts/phase3_intake.py validate; echo "exit $?"
```

Expected `I10 PASS` and `exit 0`. Then `git status --porcelain --` on the STEP files and `git diff --quiet HEAD --` on
the protocol and `docs/00-pham-vi-du-an.md`.

## 9. J-2 — the Owner, with the Owner's own means (§F.3)

Compare, pair by pair, the three values of evidence 09 (`membership.hashes.development_ids`,
`membership.hashes.fold_assignment`, `artifacts.splits.sha256`) with evidence 17 (`folds.development_ids_sha256`,
`folds.fold_assignment_sha256`, and the recomputed SHA-256 of `artifacts/splits.json` in `pins`). Record per pair, with
the date: MATCH, MISMATCH, or BLOCKED with the kind of problem. Copy no hash value into the record. I3 part (b) is PASS
only on three MATCH results.

## 10. Before AG-2 — the Owner

- Attest, without opening it, that `step31-a10-owner-record.json` exists in the Owner-only folder (P8).
- At the AG-2 review, read the F-01 keys of evidence 13 and record the four-level F-01 record (I7, P11; `OD31-13`).
