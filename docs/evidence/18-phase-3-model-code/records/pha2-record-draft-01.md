# STEP 3.2 — Pha 2 record (draft 01: start checks, and a stop before any code)

**Status:** written by the implementer on 2026-10-26 at 21:58 +07 (`date` before the write: 21:57:54), in the session
"Step 3.2 Pha 2-3", under the Owner's message headed "Owner, 21:33 NGÀY 26/10/2026". No file of the repository was
written; nothing was staged, committed or pushed; no copy was made; no test ran; no file under `src/` or `tests/` was
read, not even through the structure view. The work stops at §4 for the Owner's decision B-P2-1
(`decision-sheet-2026-10-26-draft-11.md`).

## 1. Checks

| # | Check | Command as executed | Result | Status |
|---|---|---|---|---|
| P2-1 | the four sources named by the Owner at 21:33 | `shasum -a 256` on the contract, the plan, `pha1-record-draft-06.md`, `decision-sheet-2026-10-26-draft-10.md` | `fea0839779fd9ce117b9ddd6abb22e103162073db2064e3e00508ea69edccecf`, `3457acd575f595cf41cee79aa38a6d1fa2dc588de9e0c9f4f9b055838adfa6bc`, `5792a96d68a85e6d60ff98c0ec6d3dc9dfcf757936e9847bb1a5d0cca6c6e9a9`, `688df46dfa9fc2e8079cf250b185ce6ca6cadfc135f163e053d97dd724e5bab4`, in that order; all four equal to the message | PASS |
| P2-2 | M1 at the start of Pha 2, the first step of the Pha | from the repository root, `git rev-parse main`; `git rev-parse HEAD`; `git show main:$P/protocol-phase-3.md \| shasum -a 256`, the same with `step-3-2-models:`, the same two for `execution-plan-phase-3.md`; `git diff --quiet HEAD --` on both files; the rows of PHASE 3 plan §17 (lines 615 to 621) | `main` `4cec8b2328ffb1474647f0cee0cfd9ba8626ae17`, HEAD `1cc56c555b111a4a642c1573aaed8186042fcf2d`; protocol `44031120fbdb415cb6c16e360f94b52d51020b4c8bc8fa98b4704bf576b750a9` on both sides, equal to the version 5 row (line 621), the latest row; PHASE 3 plan `d9a7d6015a46d3bb050bb675eb7eed08810bbeed0ce54c4fdcd14d559825b533` on both sides, so §17 is the same on both; both `git diff --quiet` exit 0 | PASS |
| P2-3 | `rtk` hook off | `wc -l` on the contract and the plan, absolute paths, as a command of its own | last line `668 total`, no `Σ` | PASS |
| P2-4 | branch, HEAD and the Pha 2 files (the Owner's item 2) | `git rev-parse --abbrev-ref HEAD && git rev-parse HEAD && git status --porcelain --` on the four Pha 2 paths; `ls -A src/models tests` (names only) | `step-3-2-models`; `1cc56c555b111a4a642c1573aaed8186042fcf2d`; no status line; none of the four files exists | PASS |

Order: P2-1, then the reads of the contract, the plan and the Pha 0 and Pha 1 records that the Owner asked for before
the Pha, then P2-2 as the first step of Pha 2, then P2-3 and P2-4.

## 2. Reads

| Source | Grant | Scope read |
|---|---|---|
| the contract and the plan | §F "Read" | whole files |
| Pha 0 record drafts 01, 02 and 04; Pha 1 record drafts 01 to 06; proof P1-R; decision sheet draft 10 | the implementer's own records | whole files, or lines found with `grep` |
| `protocol-phase-3.md` | L-1 | the headings; §3 to §10 (lines 54 to 568); §21 (lines 1133 to 1250); §27.2 |
| `execution-plan-phase-3.md` | L-2 | the headings; §3; §4; §5, the STEP 3.1 to 3.3 cards; §16, rows OD-P3-13, OD-P3-20, OD-P3-35, OD-P3-36, OD-P3-71, OD-P3-82, OD-P3-121, OD-P3-122, OD-P3-123; §17 |
| `nhat-ky-thuc-thi.md` | L-2 | a count of the string `OD32-1` followed by a digit from 4 to 9 (none) |
| `requirements.txt` | L-6 | whole file |
| `step32-contract-r7/tools-rev3/structure_view_r7.py`; the header of `mask_numeric_r7.py` | the approved tools, in the drafts folder | whole file; the header and the argument form |
| `backup-guide-2026-10-23-draft-01.md`; the backup clone | D-3 (a); B-1 (a); B-2 (a) | the guide; the names at the clone root; the last manifest `step32-03`; the last three commits |
| the installed scikit-learn 1.9.0 (`/Users/tranhien/venvs/credit09-py312/lib/python3.12/site-packages/sklearn/`), outside the repository | not a repository file | `preprocessing/_discretization.py` (`KBinsDiscretizer.__init__`, `fit`, `transform`); `ensemble/_forest.py` (bootstrap draws, `estimators_samples_`); `ensemble/_bootstrap.py` |
| names only | — | `src/models/`, `tests/`, `step32-execution/`, the backup clone |

Not read: any file under `src/` or `tests/`, in any way; the eleven files marked under U-3; `data/`; `artifacts/`;
every path of contract §F "Must not read or open". L-3, L-4, L-5, L-7, G-1 and G-2 were not used. Nothing of the
library was run.

## 3. Deviation

**P2-D1.** The M1 command of P2-2 began with `git rev-parse main`, to name the `main` commit. Contract §F lists
`git rev-parse HEAD`, not this form. It is read-only and printed only `4cec8b2328ffb1474647f0cee0cfd9ba8626ae17`; the
M1 hashes were taken with `git show main:<path>`, a form of the list. Put to the Owner as DEV-P2-1. From now on the
`main` side of M1 is named only through `git show main:<path>`.

## 4. Stop: the interface of the Pha 1 code (B-P2-1)

Plan §3 row 2 puts the WOE branch in `src/models/pipeline_woe.py`. Protocol §6.3 requires "the same normaliser" as the
one-hot branch, and D-T12 "the same normaliser mapping". That normaliser, the column guard, the S2 replacement and the
checks of values outside every rule are in `src/models/pipeline_common.py` (Pha 1, commit `1cc56c5`). The Owner's item
4 of 21:33 reads every file under `src/` and `tests/`, the Pha 1 files included, only through the structure view, as
the Pha 1 deviation P1-D2 already treated them.

The structure view (`structure_view_r7.py`, read in full) shows, for a file: the kind of each module-level statement
(for example `FunctionDef`, `ClassDef`), the imported names, the called names, and the file-access and process calls
with their arguments. It shows no name of a function, class or method defined in the file, no parameter, no return
value. The implementer therefore cannot learn from it how to construct the normaliser, how it exposes `V_j`, or how to
call the guard and the S2 step. The view is not widened (S32a-24), and the fixed questions of §F.2 item 6 do not cover
an interface. The Pha 1 records hold the design choices, not the interface. Code written against an interface guessed
from called names could fail, or use a shared step wrongly without failing. Under contract §Q ("a needed decision
missing") the work stops here, before any file is written. The options are B-P2-1 (a) to (c) of the sheet; (a) is a
contract amendment under OD-P3-123, drafted in `execution-contract-step-3-2-amended-od32-14-draft-01.md`.

## 5. Pha 2 design, for the Owner's view (no code written)

**`src/models/pipeline_woe.py`.** A WOE encoder fitted on F with `TARGET`, placed after the shared steps (column guard,
S2 replacement, the normaliser), so that the LR + WOE preprocessing is guard → S2 → normaliser → WOE; the LR step is
attached at Pha 3 with the estimator construction, as the one-hot branch left its estimator to Pha 3.

- String predictor j: one bin per element of `V_j` taken from the fitted normaliser, `__MISSING__` counted once
  (W-T13); `__UNKNOWN__` → WOE 0; any other value → error.
- Numeric predictor j: `KBinsDiscretizer(n_bins=B, encode="ordinal", strategy="quantile", subsample=None)` fitted on
  the non-missing values of F (D-P2-4 for `quantile_method`), plus a missing bin when F has missing values; a predictor
  with no non-missing value in F has the missing bin only (§6.4); a missing value in V → the missing-bin WOE, or WOE 0
  when F had none (W-T8); an infinite value → error (W-T11); D-P2-6 for a finite value with no interval bin.
- Counts `g_b`, `d_b` from F, unweighted; π, the pseudo-counts with α = 1, `p_g`, `p_b`, WOE and IV exactly as §7; N_g
  = 0 or N_b = 0 → error (W-T12).
- Selection: IV rank and top K (K = all keeps every predictor), D-P2-3 for ties; output one WOE column per selected
  predictor, in the configured order.
- Fitted tables in the fields of protocol §21.5 A2 (`source_predictor`, `bin_id`, `bin_kind`, `lower`, `upper`,
  `category`, `good_count`, `bad_count`, `woe`; per predictor `iv`, `iv_rank`, `selected`, `bins_requested`,
  `bins_actual`); A2 files are written at Pha 4.
- W0 counts: the cases without fold-train support counted per case for the rows it maps.

**`src/models/fold_procedure.py` (weights and sampling).** CW weights `w_neg = 1`, `w_pos = n_neg / (4·n_pos)` from the
labels of the training partition passed in; OS and US row positions (D-P2-5) with seed 42; a fit helper that routes
`sample_weight` to the last step of a pipeline only, so that in LR + WOE only the LR step receives the weights and the
WOE tables use unweighted counts.

**Tests, on synthetic data only, no test name with a digit.** `tests/test_models_pipeline_woe.py`: W-T1 to W-T13, W-T2
and W-T4 also on a `__RARE__` bin with no bad row in F with `c_min` = 50, the fitting spy over the binning and the
mapping (no row of V seen), D-T12 (the WOE branch maps strings exactly as the shared normaliser does; W-T8 and W-T9),
the selection and `bins_actual` ≤ B, and the tables reproducing WOE and IV from their counts within 1e-12.
`tests/test_models_fold_procedure.py`: the CW weights and the 1:4 mass; the weights from training rows only; OS and US
counts, replacement, seed and order; resampling after the inner split, with the registered
`StratifiedShuffleSplit(n_splits=1, test_size=0.1, random_state=42)` built in the test (the function itself is Pha 3),
touching only inner-fit rows and leaving the inner validation unchanged; the weights reaching the fitted step for LR,
LR + WOE, RF, XGBoost and LightGBM (predictions change with the weights), each booster in its own test function
importing its library inside it, as at Pha 1; LR integer weights against duplicated rows (D-P2-1); the booster
diagnostics (D-P2-2); the WOE tables identical with and without weights; RF with a float `max_samples` and weights: the
drawn samples of `estimators_samples_` have the size `int(max_samples × Σw)` and equal an independent recomputation of
the weighted draw, a row with weight 0 is never drawn, and other weights give other draws.

**Gates of the Pha.** M2 (D-T12), M3 and M4, read from the results tables of the copy of the Pha 2 commit.

## 6. Observations from the library source (`[EVIDENCE: installed scikit-learn 1.9.0 source]`; nothing run)

1. `KBinsDiscretizer` in 1.9.0: `quantile_method` defaults to `averaged_inverted_cdf`; the edges come from
   `np.percentile(column, linspace(0, 100, B + 1), method=...)`; edges whose distance to the previous edge is at most
   1e-8 are removed, and `n_bins_` is reduced to match; a constant column gets one bin; `transform` places a value with
   `np.searchsorted(edges[1:-1], x, side="right")`, so a value outside the range of F falls into the first or the last
   bin. Consequence `[I]`, derived from the source, not run: for a 0/1 predictor with B = 10, the edges reduce to
   `[0, 1]`, one bin, unless one of the levels 0, 10, …, 100 falls exactly on its share of zeros, where the averaged
   edge 0.5 keeps two bins; with one bin the WOE is 0 on every row (`p_g = p_b = 1`), so the predictor carries no
   information in LR + WOE. With `linear`, an interpolated edge between 0 and 1 keeps two bins in most cases. This is
   the behaviour "`KBinsDiscretizer` with repeated quantiles" of contract §A item 4, checked at Pha 5 (M7); Pha 2
   implements the registered setting and records `bins_actual`.
2. RF with `bootstrap=True`, a float `max_samples` and `sample_weight`: each tree draws `max(int(max_samples × Σw),
   1)` row indices with replacement and probabilities `w / Σw`, through `RandomState(tree.random_state).choice`; the
   tree is fitted on the draw counts only; `estimators_samples_` regenerates the same draws from each tree's seed.
3. For Pha 3: OD-P3-35 fixes the CW counts "from the outer fold-train" and "each refit uses the rule with counts from
   its own training partition", so the booster inner fit takes the weights computed from the outer fold-train counts;
   no decision is needed.

## 7. State left

- Repository: branch `step-3-2-models` at `1cc56c555b111a4a642c1573aaed8186042fcf2d`; nothing written; `main` untouched.
- Copy root: unchanged; no new copy.
- New drafts in `step32-execution/`: this record, `decision-sheet-2026-10-26-draft-11.md` and
  `execution-contract-step-3-2-amended-od32-14-draft-01.md` (SHA-256
  `eba1ee9709bf94501b9bb52d91277e245f506a4023e8995d63f66eca931a679d`, 568 lines: the current contract with one status
  paragraph, lines 25 to 27, and the row OD32-14, line 568, added; `diff` shows nothing else); backed up under manifest
  `MANIFEST-drafts-2026-10-26-step32-04.sha256`.
