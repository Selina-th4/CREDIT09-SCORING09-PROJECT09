# STEP 3.4 Execution Plan — Tuning (approved at AG-0: draft 06)

**Status:** `[APPROVED AT AG-0 — Owner, 2026-11-09 13:17 +07; OD34-1]` `[CLOSED AT AG-4 — Owner, 2026-11-10 12:48 +07; OD34-46]`. This is plan draft 06
(`execution-plan-step-3-4-draft-06.md`, SHA-256 `b1e75717c27237b30d6417976158c18b07cb7f29b17df1de9761c04f1001f71a`),
approved at AG-0 with the contract `execution-contract-step-3-4.md`; only this title and this status paragraph differ
from it. The Pha breakdown is that of the Pha table `step34-pha-breakdown-draft-02.md` (SHA-256
`df6a6ddd925cb0346b06314ebb175af7a5c0fe954a63b542acda04419350f857`), approved as the basis (SQ34-1 (a)); it binds from AG-0.
Protocol references are to protocol version 9 and carry `[V9]`, or to version 8 and carry `[V8]`. Pha 0 starts only
after the AG-0 commit is pushed and the Owner has turned the `rtk` hook off (contract §B item 10). Decision status:
contract §0; blockers: contract §U.

## 1. Preconditions

As in the contract §B, items 1 to 10: STEP 3.3 closed; protocol version 9 in force (OD-P3-146, OD-P3-147, T5, §17 row);
the STEP 3.4 governance rows committed; this contract and plan approved at AG-0 after S34-a; the reads of §F.1 and
§F.2 granted; the branch created by the Owner; the `rtk` hook off.

## 2. Order

The drafts (version 9, the contract, this plan, the rows) → S34-a and PV9 in one fresh session (at most two
re-checks each, OD-P3-107) → remedies → the re-checks, two at most, each in one new independent session, the second the last ordinary round allowed; a re-check that the Owner orders under OD-P3-107 item (8) is outside that limit → the Owner's approval of version 9
(OD-P3-147), its commit, T5, §17 row → AG-0
with the contract, this plan, the governance rows and the acceptance row OD-P3-148, the only change to the PHASE 3
plan, committed on `main` and pushed → Pha 0 preflight → Pha 1: the code and tests on the branch → the Owner's commits → one copy of the
branch head → one proof for every node ID → **the Owner accepts the proof** → the run in the copy, outcome only as the
results table; `access_scan` → Pha gate → Pha 2: the run proof P-ST → **S34-c and S34-p in one fresh session** →
remedies → AG-1 → the Owner's merge into `main` → M8 → the seal checks, the command set checked, the study token row
committed → G-R → Pha 3: the study launch in the Owner's terminal, overnight → the report tool's study forms →
**G-s, the Owner's decision** → the T token row committed → the tuned main run for the models whose T is FINAL → the
comparison with the best trial → the scorer's command on T; the DEC-060 status of T → Pha 4: evidence 20 and `docs/20` → **S34-b in a fresh session** → AG-3 → Pha 5: docs
commit → final run → record-only commit → AG-4.

## 3. Pha detail

| Pha | Content | Protocol sections | Gates | Output | Code | Target `[ƯỚC LƯỢNG]` |
|---|---|---|---|---|---|---|
| 0 Preflight | M1 on `main`; base commit recorded; branch created by the Owner; `wc -l` on two files ending `total`; the Owner's seal checks; `OD34-` unused; the copy folder checked; optuna present in the interpreter (U-11) | §1 `[V9]` | M1; M2 | Pha 0 record | no | 1–1.5 h |
| 1 Code and tests | contract §A items 1 to 3: the study driver, the trial log, the T record and `best_params.json`, the out-of-fold file per trial, scoring of a trial in memory, the checks of the two tuning tokens, the tuned main run, the scoring of T by the scorer, the UD-63 stop with the accepted-case list, the inputs of the two launchers, A2 constraint (3), the report tool; then one copy, one proof, the full suite, the hygiene test, S8 checks 1 to 6, `access_scan` | §11, §11.1, §11.2, §17.2, §17.6, §18.3, §21.2 to §21.6 `[V9]` | M1; M2; M3; M4; M5; M6 | commits on the branch; the proof and its acceptance; results tables | **yes** | 14–22 h |
| 2 Review, merge, readiness | P-ST written; S34-c and S34-p in one fresh session; remedies in new commits, tested again; AG-1; the Owner's merge; M8; seal checks; command set checked; the study token row committed; G-R | plan §3 rule 4; §11.1 `[V9]` | M7; M8; M9; AG-1; G-R | review reports; acceptance lines | fixes only | 5–8 h |
| 3 Runs | the study launch (five studies, overnight); the study forms; G-s; the T token row committed; the tuned main run for the FINAL models; the comparison with the best trial; the scorer's command on T; the DEC-060 status of T | §11, §11.1, §11.2, §17.6, §18.2, §18.3 `[V9]` | M1; M8; M10; G-s; M11 | untracked run records; reports in published forms | no | 3.5–5 h plus two nights of compute |
| 4 Evidence and review | evidence 20 and `docs/20` in the published forms; a copy of `best_params.json`, made by the Owner (contract §A item 6); S34-b in a fresh session; AG-3 | §22 `[V8]` | M12; AG-3 | evidence drafts; S34-b report | no | 5–7 h |
| 5 Closure | docs commit → final run (the suite on the copy of that commit, M8) → record-only commit; the seal checks at closure | plan §3 rule 6 | M1; M2; M8; M13; AG-4 | closure record | no | 2–3 h |

From AG-0: 30.5–46.5 work hours plus two nights of compute `[ƯỚC LƯỢNG]`.

## 4. Pha, files and commits

| Pha | Files created or modified | Commit |
|---|---|---|
| 1 | a tuning module in `src/models/`; `runner.py`, `artifacts.py`, `scorer.py`, `run_report.py`; new test files named by behaviour `[PROPOSED]` | one or two on the branch, by the Owner; one per fix |
| 2 | fixes only, if a finding needs one | one per fix; then the Owner's merge into `main` |
| 2 | the study token row | on `main`, on its own, by the Owner |
| 3 | the T token row, after G-s | on `main`, on its own, by the Owner |
| 4, 5 | `docs/20` and evidence 20 `[I]`; the journal, the status lines and `OD34-n` rows | the docs commit, then the record-only commit |

## 5. Risks and stop conditions

- Version 9 records in §26 the process deviations of STEP 3.3 and question OD33-160 as an open item of
  the Owner (OD33-341); PV9 checks it (contract U-3).
- The RF study may end by its window with fewer complete trials than n_m ("budget-limited"); the number of RF trials and
  T then depend on the elapsed time (protocol §19.12 `[V8]`); recorded in advance as limitations.
- Every trial of the RF, XGBoost and LightGBM studies is a random start-up draw (protocol §19.12 `[V8]`).
- A failed trial lengthens the random start-up (protocol §11 `[V8]`).
- A trial flagged under DEC-060: T HELD; STEP 3.5 and 3.6 wait (protocol §18.3 `[V8]`).
- T differs from the best trial beyond the tolerance, or a vector is missing: BLOCKED, the run stopped for every model
  and no model scored on its own (protocol §11.2 `[V9]`).
- A ROC-AUC reaching an output: tests in Pha 1; reviewed in S34-c.
- A UD-63 case 2 or 3 in an LR fold-job of a trial or of T, outside the accepted-case list: the run ends, BLOCKED
  (SQ34-7 (a); contract §A item 1.10). The known case of `OD33-225` is accepted for STEP 3.4 by OD-P3-148, and the
  limitation of OD-P3-128 is carried into T.
- A DEC-060 flag on a trial does not end the launch and is reported at G-s; T is HELD only when its best complete trial
  is flagged (S34a-12), recorded among the limitations.
- The out-of-fold file is kept for each complete trial only, not for each trial (PV9-7), recorded among the limitations.
- Any command of the scorer that ends BLOCKED, a mistyped code included, ends the scoring of that T run, so that the proof
  S34-p checks the command beforehand (PV9-15), recorded among the limitations.
- A2 constraint (3) with K above the eligible count (O-6): taken into version 9; the selection behaviour of the WOE
  code not read in this drafting `[I]`; a failure of its Pha 1 test is BLOCKED and goes to the Owner, and the statement
  of OD-P3-146 is examined again.
- Stop conditions: contract §Q.

## 6. Open points before AG-0

The blockers of the contract §U.
