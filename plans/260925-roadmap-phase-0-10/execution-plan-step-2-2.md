# STEP 2.2 Execution Plan — Development/Holdout split and Holdout seal

**Status:** `[OWNER-APPROVED]` 2026-10-01 — cook authorized for STEP 2.2 only.
**Contract:** [`execution-contract-step-2-2.md`](execution-contract-step-2-2.md). This plan implements the
contract and adds no rule of its own; section letters (§A … §T) refer to the contract.

---

## 1. Files

| File | Change | Why it is needed |
|---|---|---|
| `src/pipeline/splits.py` | new | Sole owner of the sealed paths. Pure split and fold assignment (§C–§E); membership texts and hashes (§F); writers with the authority check; integrity functions, class (a); access-controlled loader and unlock functions (§H, §I); access scan (§L). Imports `canonical_json`, `sha256_bytes`, `write_json`, `read_json` and the provenance labels from `src/pipeline/evidence.py`, and `PARQUET_OPTIONS` from `src/pipeline/staging.py`; neither file is changed |
| `scripts/split_holdout.py` | new | Entry point with modes `build`, `validate` and `determinism`, plus `--out-root`, following the pattern of `scripts/prepare_inputs.py`. Holds pins, gates G1–G23, the scope scan, governance counts, the write-scope check and `render()`. Never names a sealed path; it calls `splits.py` |
| `tests/test_holdout_seal.py` | new | §M, on synthetic data in `tmp_path`, plus the access scan over the real repository |
| `docs/09-holdout-seal.md` | new, generated | Report (§K) |
| `docs/evidence/09-holdout-seal/evidence.json` | new, generated | Evidence (§J) |
| `docs/evidence/09-holdout-seal/unlock_log.json` | new, generated | Initial unlock log (§I) |
| `docs/quyet-dinh-da-chot.md` | Pha 0 only | DEC-055 … 057 and their index rows, with the approved wording |
| `plans/260925-roadmap-phase-0-10/nhat-ky-thuc-thi.md` | append | Pha 0 entry; STEP 2.2 result after the build |
| this plan and the contract | status lines | Approval status only |

**Not changed:**

- `src/config.py` already holds `SEED`, `HOLDOUT_RATIO`, `N_FOLDS`, `ID_COLUMN` and `TARGET_COLUMN`.
- `src/paths.py` is left alone so that the sealed path has a single owner.
- `src/loading.py`, `requirements.txt` (`scikit-learn==1.9.0` is already pinned) and `.gitignore`
  (`data/**`, `artifacts/**` and `*.parquet` are already ignored).
- Every STEP 2.1 file and every PHASE 1 artifact.

**Duplicated logic.** `governance_counts()` and the write-scope check are re-implemented in
`scripts/split_holdout.py`, because `scripts/prepare_inputs.py` is frozen (§Q) and a script is not an
importable library. The governance-count logic is about eight lines and parses the same two documents with
the same patterns.

## 2. Phase sequence

| Pha | Content | Ends with |
|---|---|---|
| 0 | Record DEC-055 … 057 (approved wording), append the journal entry "STEP 2.2 planning", set this plan and the contract to approved | Commit `docs: record step 2.2 decisions and execution plan`; governance counts 57 / 9 / 8 |
| 1 | Write `splits.py`, `split_holdout.py` and `test_holdout_seal.py`; run `pytest` on synthetic data only. Real data is not read | `pytest` green, hygiene included |
| 2 | Canonical build on the real source (the establishing class (b) read) | Evidence, report, unlock log, `splits.json`, `holdout_ids.parquet` |
| 3 | `validate`, `determinism`, full `pytest`, STEP 2.1 and STEP 1.8 regressions (§R) | Gate table |
| 4 | Stop for Owner review | Owner decision; then the checkpoint commit `feat: implement phase 2 step 2.2 development/holdout split and seal` (same wording pattern as `f10668c`); no push |

A STOP anywhere (§O) halts the sequence. The evidence is reported and nothing is patched around it. Each
commit happens only after Owner approval and stages explicit paths only. The Owner runs the `.venv` tests
between commits.

## 3. Build sequence (`build`)

1. G1 raw integrity; G3 pins (evidence 01, 07, 08); G4 source SHA, evidence 08 verdict and N2 = 0. Any
   failure stops before the source is opened.
2. Read `SK_ID_CURR` and `TARGET` with `pyarrow.parquet.read_table(columns=[...])`. Check G5 and G6
   against the REUSED values.
3. `make_split` — sort, split, sort Development, assign folds — then build the membership texts and hashes.
4. Authority check (§F rules 2–3) against existing artifacts under the output root and, when present, the
   committed evidence 09. Different → STOP before any write.
5. Write `artifacts/splits.json` and `data/sealed/holdout_ids.parquet`. If they already exist and are
   equal under step 4, they are left untouched.
6. Unlock log: create the initial state if absent. If present, it must equal the initial state, otherwise
   STOP.
7. Seal record: file SHA-256, content SHA-256 and row count, through the class (a) integrity function.
8. Membership checks (G7–G12) and the access scan (G17).
9. G2 raw integrity after.
10. Write the evidence, then render the report from it. Print the verdict; peak RSS goes to stdout only.

## 4. Validate sequence (`validate`)

Re-read the evidence and the report. Then:

1. G1–G4 on the current files.
2. Recompute the split from the source; this is integrity re-execution (§H, O-3). Check G5–G13.
3. Check G14 (file hashes), G15 (unlock log) and G16 (the loader refuses on the real log).
4. Check G17 and G23 (scans), G18 (re-render and byte compare), G20 (write scope) and G22 (governance
   counts).

Print one line per gate; exit non-zero on any FAIL. G19 and G21 run separately.

**G20 write scope.** `git status` paths may only be the files of §P, plus the two pre-existing untracked
PHASE 4 documents, which are tolerated and never staged. In addition:

- `data/sealed/` holds exactly `holdout_ids.parquet`;
- `artifacts/` holds exactly `splits.json`;
- `data/processed/` holds only `.gitkeep`;
- `data/interim/` holds the seven Parquet files and `.gitkeep`, with `application_train.parquet`
  unchanged.

## 5. Determinism procedure (`determinism`, G19)

Build twice into two temporary output roots with `PYTHONHASHSEED` 0 and 1. Compare:

1. **M** — the membership hash sets of both builds and of the canonical evidence. Different → STOP,
   absolute.
2. **A** — bytes of `artifacts/splits.json`, `data/sealed/holdout_ids.parquet` and `unlock_log.json`
   across both builds and the canonical outputs. Different while M is equal → investigate; in the
   canonical environment, STOP.
3. **E** — bytes of the evidence and the report across both builds and the canonical outputs.

The temporary builds read only the staged source and write only under their temporary roots. They never
touch the real unlock log.

## 6. Test inventory (`tests/test_holdout_seal.py`)

Synthetic frames of a few hundred rows with an imbalanced binary label; `tmp_path` roots. The tests follow
the table of §M, one test per behaviour. Every loader test builds its own temporary unlock log and
temporary evidence. No test resolves a path under the project's `data/`, `artifacts/` or
`docs/evidence/09-holdout-seal/`. The repository access scan runs over the real source tree, read-only.

## 7. Commands

The commands are those of §R. Expected outcomes:

| Command | Expected |
|---|---|
| `split_holdout.py build` | verdict `PASS` |
| `split_holdout.py validate` | G1–G18, G20, G22, G23 PASS |
| `split_holdout.py determinism` | G19 PASS for layers M, A and E |
| `pytest -q` | all pass, including hygiene and sealing |
| `prepare_inputs.py validate` | only G15 and G18 FAIL, both known (§R, O-4) |
| `phase1_handoff.py validate` | 47 PASS, six known baseline FAIL, no new FAIL |

## 8. Risks

| Risk | Mitigation |
|---|---|
| A library change alters membership | Authority rule (§F); versions recorded in evidence; mismatch is a STOP |
| A dynamic path bypasses the scan | Single path owner; no path constant outside `splits.py`; limit stated in the report |
| The real unlock log is touched by a test | Loader functions take the log path as an argument; tests pass only `tmp_path` paths; G15 checks the real log bytes |
| A STEP 2.1 regression is read as a new failure | Expected failures listed in advance (§R) |
| Holdout class counts read as a model statistic | Labelled DERIVED split-integrity evidence; no rate or analysis is reported for the Holdout |

## 9. Open points

| Point | Status |
|---|---|
| O-1 … O-5 | [OWNER-DECIDED] 2026-10-01 — see contract §T |
| `BUILD_DATE` | `2026-10-01`, in the contract only |
