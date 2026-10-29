# STEP 3.2 — Pha 7: the check of `bins_requested` and `bins_actual` (AG1-Q8 (a)) (draft 01)

**Status:** written by the implementer on 2026-10-28 at 18:57 +07 (`date` before the write: 18:56:38), in turn 2 of
Pha 7 of the session "STEP 3.2 Pha 7 — Full suite and evidence", under the Owner's message headed "Owner, 18:46 NGÀY
28/10/2026" (P7-T2 (a)) and AG1-Q8 (a) (`decision-sheet-2026-10-28-draft-01.md`, recorded in draft 02): the check is
made at Pha 7 by the implementer in `src/models/artifacts.py` under OD32-14, its result going to evidence 18. No test
and no code was run; no file was changed.

## 1. The question

- Carried from `pha2-record-draft-02.md` §6 item 2 to "the A2 format at Pha 4" (`decision-sheet-2026-10-26-draft-18.md`,
  line 20); OD32-31 lists it among the items carried with no later record of their outcome.
- Protocol §21, A2 (lines 1197 to 1207 of the protocol on `main`, SHA-256
  `7ae0707f895f39dee4e4ec8e5c3b92bafac28c6c583750fa7875205f65490fb3`): `woe-selection.parquet` holds, per predictor,
  `bins_requested` (int, B) and `bins_actual` (int); constraint (4) is `bins_actual` ≤ `bins_requested` for every
  continuous predictor. Protocol §10.6 (the row `woe_bins`) defines B as the binning resolution of continuous
  predictors, with the actual bins recorded when fewer than B.

## 2. Reads under OD32-14 (repository working tree)

| File | Last commit (`git log -1 --format=%H --`) | SHA-256 in the working tree | Value recorded for that commit | `git diff --quiet HEAD --` |
|---|---|---|---|---|
| `src/models/artifacts.py` | `011030dee8788c9e2eab2e153872b3ec49bd4f86` | `7428dd2409d9ba86e92d751d18dda936eaec824349ad110b210f6885b0cb291e` | equal: `commit-set-pha4-draft-01.md`, K2 | exit zero |
| `src/models/pipeline_woe.py` | `ef770fba06a90f80de24d130d53afdf7e6920ba0` | `a525d978f1c39d9837449dc9a92012bf54874cfb9d5500be8d85f48a080cfe5e` | equal: `pha2-record-draft-02.md` §4 | exit zero |
| `tests/test_models_runner.py` | `eb04b8de…` | `f743d4fc…` | equal (turn 1, `pha7-record-draft-01.md` §3) | exit zero |
| `tests/test_models_pipeline_woe.py` | `ef770fba…` | `76679da4…` | equal (turn 1, `pha7-record-draft-01.md` §3) | exit zero |

Read: `src/models/artifacts.py` whole; `src/models/pipeline_woe.py` lines 150 to 209, found with `grep -n` for the two
field names; the lines of the two test files that `grep -n` for `bins_` found.

## 3. What the code writes

- **Numeric predictor** (`pipeline_woe.py`, lines 157 to 175): `bins_requested` is B (`self.n_bins`); `bins_actual` is
  the number of interval bins that `KBinsDiscretizer` fitted on the non-missing fold-train values (`n_bins_`), the
  missing bin apart; it is zero when the predictor has no non-missing value in the fold-train.
- **String predictor** (lines 177 to 187): `bins_requested` is null (`None`); `bins_actual` is the number of elements of
  the predictor's fold-train vocabulary, the missing token among them when it is present.
- The selection rows carry both values unchanged (lines 189 to 205). `artifacts.py` takes them through `woe_tables`
  (lines 183 to 188) and writes them with `WOE_SELECTION_SCHEMA`, both fields `pa.int64()`, which Arrow allows to be
  null (lines 63 to 72). `check_woe_tables` applies constraint (4) only when `bins_requested` is not null (line 219),
  before any file is written (`write_fold_artifacts`, lines 242 to 261).

## 4. Against the protocol and the tests

- Constraint (4) holds for every numeric predictor and is checked before anything is written; it is not applied to
  string predictors, which the protocol does not name in it.
- The protocol types `bins_requested` as "int, B" and defines B for continuous predictors only; for a string predictor
  the code writes null. This is a reading of the format; the protocol does not state it.
- `bins_actual` counts different things by kind: the interval bins without the missing bin for a numeric predictor,
  every bin with the missing bin for a string predictor. The protocol does not define `bins_actual` for a string
  predictor.
- `tests/test_models_pipeline_woe.py` lines 372 to 381 pin the numeric values (`bins_requested` equal to B,
  `bins_actual` equal to the fitted bin count and at most B); `tests/test_models_runner.py` lines 621 and 622 check
  constraint (4) where `bins_requested` is not null. No test pins the two values written for a string predictor.

## 5. Result

No breach of the A2 constraints of the protocol. Two points of the format are not fixed by the protocol: the null
`bins_requested` of a string predictor, and the meaning of `bins_actual` by kind; and the string values are not pinned
by a test. None of them changes a result of STEP 3.2, and no A2 file is written before STEP 3.3.

For evidence 18 and the Owner (P7-BN): (a) record the format as it stands in evidence 18 and carry to the STEP 3.3
contract, before the first A2 file is written, a test that pins the string values and, if the Owner wants it, a
protocol wording under OD-P3-123; (b) a code and test change now, which needs a fix commit, a new copy and a new proof
of the full suite. Recommendation: (a).
