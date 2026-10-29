# STEP 3.2 — Pha 2 record (draft 03: commit, push and copy 03)

**Status:** written by the implementer on 2026-10-26 at 22:44 +07 (`date` before the write: 22:43:29), in the session
"Step 3.2 Pha 2-3". Drafts 01 and 02 stand. This draft records the Owner's commit and push of the Pha 2 files, the
check of M1 at the new branch head, and copy 03 with its name list. Copy 03 is not extracted: the Owner's view of its
name list comes first (N-P2-1). No test ran.

## 1. Commit and push, run by the Owner in this session's terminal (outputs shown in the session)

| # | Output | Status |
|---|---|---|
| K1 | `step-3-2-models`; `1cc56c555b111a4a642c1573aaed8186042fcf2d` | as expected |
| K2 | `a525d978f1c39d9837449dc9a92012bf54874cfb9d5500be8d85f48a080cfe5e`, `990bab75f83dfd1aef9eaf6379858bfcb893fc129f33ce35ba3372d7b2f0dd7b`, `76679da43c6d92b0ff6ebff566e6822af12d7535cdb7b87f05a52db6c04e391d`, `7033604cf069e9bfbda652e7f341ea76c9a009e66ceff32763df23380ddeae33`, equal to draft 02 §4 | as expected |
| K3 | `21 passed in 1.12s` | as expected |
| K4 | no output | as expected |
| K5 | `src/models/fold_procedure.py`, `src/models/pipeline_woe.py`, `tests/test_models_fold_procedure.py`, `tests/test_models_pipeline_woe.py` | as expected |
| K6 | `[step-3-2-models ef770fb] feat(models): add the WOE preprocessing, class weights and resampling`; `4 files changed, 1224 insertions(+)`; four `create mode 100644` lines | as expected |
| K7 | `ef770fba06a90f80de24d130d53afdf7e6920ba0`; no status line | as expected |
| P-2 | `1cc56c5..ef770fb  step-3-2-models -> step-3-2-models` on `Selina-th4/CREDIT09-SCORING09-PROJECT09`; `ls-remote` `ef770fba06a90f80de24d130d53afdf7e6920ba0 refs/heads/step-3-2-models`, equal to K7 | as expected |

No merge into `main`. The Pha 2 commit is `ef770fba06a90f80de24d130d53afdf7e6920ba0`. The Owner ran the set without a
text answer to C-P2-1; the decision sheet records the runs as C-P2-1 (a).

## 2. Checks by the implementer before the copy

| # | Check | Command as executed | Result | Status |
|---|---|---|---|---|
| P2-8 | M1 at the new branch head | `git rev-parse --abbrev-ref HEAD && git rev-parse HEAD`; `git show main:$P/protocol-phase-3.md \| shasum -a 256` and the same with `ef770fba06a90f80de24d130d53afdf7e6920ba0:`, the same two for `execution-plan-phase-3.md`; `git diff --quiet HEAD --` on both | `step-3-2-models`, `ef770fba06a90f80de24d130d53afdf7e6920ba0`; protocol `44031120fbdb415cb6c16e360f94b52d51020b4c8bc8fa98b4704bf576b750a9` on both sides, equal to the version 5 row of §17, the latest; PHASE 3 plan `d9a7d6015a46d3bb050bb675eb7eed08810bbeed0ce54c4fdcd14d559825b533` on both sides; both exit 0 | PASS |

## 3. Copy 03 (contract §E)

`C` = `/Users/tranhien/credit09-test-copies/03-ef770fba06a9`.

| # | Step | Command as executed | Result | Status |
|---|---|---|---|---|
| P2-9 | the copy folder | `ls -A /Users/tranhien/credit09-test-copies` (`00-synthetic-junitxml`, `01-4cec8b2328ff`, `02-1cc56c555b11`); `test -e` on the new folder (absent); `mkdir $C` | created | PASS |
| P2-10 | the archive, path list only | from the repository root, `git archive --format=tar -o $C/archive.tar ef770fba06a90f80de24d130d53afdf7e6920ba0 src tests` | exit 0; `archive.tar` `97f7d312c26ff4d6af8ff893ac9f468f234552b8ebb7a85feaf62fa92c7a66cc` | PASS |
| P2-11 | the empty configuration file | `cp -n` of `01-4cec8b2328ff/pytest-step32-empty.ini` into `$C` | exit 0; `8250d20f42b419af40706490ead78aabab9feba93eab09a3f626e3de5256e1f4`, equal to P0-17 | PASS |
| P2-12 | the name list (§E; M10) | `tar -tf $C/archive.tar > $C/name-list.txt`; counts with `wc -l` and `grep -c`; `tar -tvf $C/archive.tar \| cut -c1 \| sort \| uniq -c` (types only); `comm -3` with the copy 02 list, both sorted with `LC_ALL=C sort` | exit 0; `name-list.txt` `36e4b37ee83559f1f3fcc04d9864bd4c1a676914276be4fc851cc608494a69a0`, copied as `pha2-name-list-03-ef770fba06a9.txt` (same SHA-256); 61 entries, 36 under `src/`, 25 under `tests/`, none outside them; no `data/`, `artifacts/` or `docs/` path; no `conftest`; 53 regular files and 8 directories, no symlink and no other type; 23 files `tests/test_*.py`; against copy 02: added exactly the four files of the Pha 2 commit, nothing removed | PASS |

The folder holds `archive.tar`, `name-list.txt` and `pytest-step32-empty.ini`; no `tree/` and no pytest base folder.
No git command ran in the copy; no file of the copy was read.

## 4. Next

1. The Owner views `name-list.txt` of copy 03 (N-P2-1) and decides N-P2-2.
2. After that line: `mkdir $C/tree && tar -xf $C/archive.tar -C $C/tree`, and the SHA-256 of the four Pha 2 files in
   the tree against K2.
3. The Pha 2 proof: the import closure through the structure view (the package `__init__.py` files under L-4 and G-2
   in the module-level mode; the Pha 1 and Pha 2 files of the closure); the runs split as at Pha 1 (the boosters
   apart); the reading of the three diagnostic files through the inner mask right after their runs; then the Owner's
   acceptance line naming the proof's SHA-256.
