# STEP 3.2 — Pha 1 record (draft 06, closing)

**Status:** Pha 1 passed by the Owner's decision (G-M2, Owner, 2026-10-26 21:20 +07); M2 recorded as BLOCKED on BJ and
BK. Written by the implementer on 2026-10-26 at 21:23 +07 (`date` before the write: 21:23:09), in the session "Step 3.2
Pha 1". Drafts 01 to 05 stand; this draft closes the record and adds no new check. The decisions are in
`decision-sheet-2026-10-26-draft-10.md` (SHA-256 `688df46dfa9fc2e8079cf250b185ce6ca6cadfc135f163e053d97dd724e5bab4`).
Pha 2 does not start in this session.

## 1. What Pha 1 produced

| Item | Value | Record |
|---|---|---|
| Pha 1 commit on `step-3-2-models` | `1cc56c555b111a4a642c1573aaed8186042fcf2d`, five new files, 1282 insertions; pushed, `ls-remote` equal (P-1); not merged into `main` | draft 03 §1 |
| `src/models/pipeline_common.py` | `436eb40f9ec7fa6c8e8af449bdbcd825b586fd31a19d3e36d8152c5a2ab4f35f` | draft 02 §2 |
| `src/models/pipeline_onehot.py` | `a4baeeb7884ed7b963a4f98a4612d0e610c7b01d9de0d9174b984e2daa1b8ee2` | draft 02 §2 |
| `tests/test_models_pipeline_common.py` | `639d27c8a11632c882828fc38059e364b12066f79dd96487921a23b8f202fb3a` | draft 02 §2 |
| `tests/test_models_pipeline_onehot.py` | `53ed2b83270b328736bbd300055ad1273ddc423150fb26c4d5ac9814e527601e` | draft 02 §2 |
| `tests/test_models_import_origin.py` | `26d8c4af6b56e0b942a53e6f8b692cd150166beb1798078d7511d946ad51336d` | draft 02 §2 |
| copy 02 | `/Users/tranhien/credit09-test-copies/02-1cc56c555b11/`, archive `60ec8a792628abc9bf37edb545a620c40a647fca3ed8825a67b04f8baa10fac1`, name list `f5fa75998c5bedda199f2f1b527cef6cc5f14733526f1ee8d5f4cd074f3fba8f` (viewed by the Owner, N-P1-1) | drafts 03, 04 |
| proof P1-R | `pha1-proof-tests-copy02-draft-01.md`, `2bb11142774b0e93753498cd8ad9a2834beee57db2963e71549423ef4b4a1d1d`, accepted by the Owner (PR-P1-1 (a)) | draft 04 |
| runs | run 1: exit one, 66 rows, passed BL, failed B (BJ, BK); run 2: exit zero, passed B; run 3: exit zero, passed B; tables in draft 05 §4 | draft 05 |

## 2. Gates at Pha 1

| Gate | Status | Basis |
|---|---|---|
| M1 at the start of Pha 1 | PASS, run late (after the files were written, before any commit, copy or test) | draft 01, P1-4 |
| M1 at the Pha 1 commit | PASS | draft 03, P1-6 |
| M10, this copy | the copy made by the path-list command; name list only `src/` and `tests/`, viewed by the Owner before the extraction; reads through the structure view, except P1-D2; no test console output shown; the outcome only as the results table; the tree unchanged by the runs | drafts 03 to 05; P1-D2 |
| M2 | BLOCKED on BJ (`test_predictor_all_one_in_fold_train_is_neutral_at_prediction`) and BK (`test_predictor_missing_in_fold_train_is_neutral_at_prediction`); every other row of the three runs passed | draft 05 |
| Pha 1 gate | passed by the Owner's decision under R-P1-1 (1) (Owner, 21:20 +07); Pha 2 allowed | decision sheet draft 10 |

M2 is not recorded as passed.

## 3. Deviations of Pha 1

| ID | Deviation | Owner's decision |
|---|---|---|
| — | M1 run after the five files were written, not first | Owner's note of 20:31: M1 runs first from the next Pha on (draft 07) |
| — | status times of decision sheet drafts 05, 06 and 07 and of record draft 02 not taken from `date` at the write | corrected in draft 07 and record draft 03; times from `date` since then |
| P1-D1 | `git -C <copy>/tree rev-parse --show-toplevel` inside copy 02, a stop condition of contract §Q | G-P1-1 (a): no effect; the stop lifted by the Owner |
| P1-D2 | `grep` on the three Pha 1 test files in copy 02, outside the structure view | G-P1-1 (a): no effect |

## 4. Carried forward

- **OD-P3-128** (draft in decision sheet draft 10, Part C): the decision R-P1-1 (1) and its condition, committed by the
  Owner on `main` at AG-1 with the `OD32-n` rows of the day's sheets.
- **STEP 3.3 contract clause** (condition of R-P1-1 (1)): in each fold, a predictor of the LR branch in case 2 or case
  3 is reported and the run stops for the Owner's decision before the result of that fold is used.
- **Limitation text** for evidence 18 and `docs/18` (Pha 7) and for the thesis: cases 2 and 3 are neutral at prediction
  only within the precision of the registered fit; on real data the deviation can be larger, since the bound grows with
  `n_F`.
- **L7-1**: before Pha 4.
- **Next Pha**: M1 first (Owner's note of 20:31); copies, proofs and records as in Pha 1; no git and no direct read in a
  copy (P1-D1, P1-D2).

## 5. State left

- Repository: branch `step-3-2-models` at `1cc56c555b111a4a642c1573aaed8186042fcf2d`, clean for the five Pha 1 files;
  `main` untouched by this session.
- Copy root `/Users/tranhien/credit09-test-copies/`: `00-synthetic-junitxml/`, `01-4cec8b2328ff/`, `02-1cc56c555b11/`
  (with `tree/`, `pytest-tmp/report.xml`, never opened, and `table-stderr-1.txt` to `-3.txt`); the implementer deletes
  none of them; the Owner deletes the copies when the STEP closes.
- Records: `step32-execution/`, Pha 1 record drafts 01 to 06, decision sheet drafts 05 to 10, the proof, the name list
  of copy 02; backed up under the manifests `-u`, `-v`, `-w`, `-z`, `step32-01`, `step32-02` and the one of this draft.
- Time: AG-0 at 17:10 +07; Pha 1 worked from about 19:14 to 21:23 +07 in this session, inside the 0.75 day of plan §3.
