# STEP 3.2 — Pha 0 preflight record (draft 04, closing)

**Status:** Pha 0 passed (G-0 (a), Owner, 2026-10-26 19:04 +07). Written by the implementer on 2026-10-26 at 19:05
+07. Checks P0-1 to P0-13 are in draft 01 (SHA-256
`9435cbe5514863ee846ce7fac3e5a3e82ae5eca936bdd2fea59c588fdbc48c16`), P0-14 to P0-20 in draft 02 (SHA-256
`842c046f8ad311df3d0a62f7a9e394d8eb20afcb04d979a10f2ac6f516017f3a`) and P0-21 to P0-22 in draft 03 (SHA-256
`c0dc485b624802d415d73a5b0a7a976d54d5bf96be757ea5791a17ece18acb47`); they stand. The Owner's decisions of 19:04 are in
`decision-sheet-2026-10-26-draft-04.md`. In this part nothing was written, staged, committed or pushed in the
repository; no branch was created or switched by the implementer; nothing was extracted; no test ran.

## 1. Last check

| # | Check | Command as executed | Result | Status |
|---|---|---|---|---|
| P0-23 | HEAD after the Owner's switch to `step-3-2-models` (O-5, 19:03 +07) | `git rev-parse HEAD` | `4cec8b2328ffb1474647f0cee0cfd9ba8626ae17`, the base; the branch name rests on the Owner's O-5, since no branch command is in contract §F | recorded |

## 2. Gates at Pha 0

| Gate or part | Sources | Status |
|---|---|---|
| M1, protocol integrity | P0-4 (`main`), P0-14 (branch) | PASS |
| M10, first part: the `rtk` hook off | P0-1 | PASS |
| M10, first part: the copy root outside the drafts folder, every git working tree and every backup | O-2 (Owner, confirmed in full at 19:04 +07) | PASS |
| M10, first part: the first copy by the path-list command, no path outside `src/` and `tests/` | P0-15, P0-16 | PASS |
| M10, first part: the name list viewed by the Owner before the first extraction, the tests of U-3 marked | O-4 (Owner): view at about 18:49 +07; marks at 19:04 +07 | PASS |
| M10, first part: the Owner's seal checks at Pha 0 | O-3 (Owner) | PASS |
| other Pha 0 items of plan §3 | base (P0-3), files clean (P0-5), reads granted (P0-8), the configuration file written (P0-17), U-4 (P0-7), `src/` names (P0-6), `--junitxml` (P0-22) | PASS or recorded |
| Pha 0 gate | G-0 (a) (Owner, 19:04 +07) | PASSED; Pha 1 starts in a new implementer session |

## 3. Tests marked under U-3 (OD32-10)

Eleven files, never read and not run in the copy, listed by the Owner at 19:04 +07: `tests/test_assemble.py`,
`tests/test_holdout_seal.py`, `tests/test_installments.py`, `tests/test_loading.py`, `tests/test_phase2_handoff.py`,
`tests/test_pos_card.py`, `tests/test_previous.py`, `tests/test_regression.py`, `tests/test_staging.py`,
`tests/test_duplicates.py`, `tests/test_config.py`. The seven other test files of the base are
`tests/test_application.py`, `tests/test_audit_features.py`, `tests/test_bureau.py`, `tests/test_code_hygiene.py`,
`tests/test_feature_contract.py`, `tests/test_leakage_audit.py` and `tests/test_phase3_intake.py`; whether each of them
can run in the copy is decided by the Pha 7 proof (U-3). For contract §T, Q-1 of §F.2 item 6 is now asked at most
seven times for the existing tests at Pha 7.

## 4. Open point found when recording the marks

Read L-7 of contract §F.1 grants "the manifest tests of `tests/test_regression.py`", through the structure view in its
full mode, so that the new files do not break the manifest or the counts. That file is now marked under U-3, and a
marked test is never read (contract §E, §F "Must not read or open"). The never-read rule is applied: the test part of
L-7 is not read. The decision on how the check of L-7 is made without it is the Owner's, before the first use of L-7;
Pha 1 does not use L-7 (decision sheet draft 04, item L7-1).

## 5. State left for Pha 1

- Branch `step-3-2-models` at `4cec8b2328ffb1474647f0cee0cfd9ba8626ae17`, checked out by the Owner.
- Copy root `/Users/tranhien/credit09-test-copies/`: `00-synthetic-junitxml/` (the P0-J run) and `01-4cec8b2328ff/`
  (`archive.tar`, `name-list.txt`, `pytest-step32-empty.ini`; not extracted). Neither is deleted by the implementer.
- D-4 (a): every pytest command of §E and of every proof is given to `/bin/bash` as a quoted here-document, its text
  unchanged.
- Records and backups: `/Users/tranhien/CREDIT09-local-drafts/step32-execution/`, backed up with manifests
  `MANIFEST-drafts-2026-10-26-r.sha256`, `-s` and the manifest of this draft.
