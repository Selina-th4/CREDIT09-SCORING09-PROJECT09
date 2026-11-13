# STEP 3.5 and STEP 3.6 Execution Plan — Imbalance variants and ablations (approved at AG-0: draft 07)

**Status:** `[APPROVED AT AG-0 — Owner, 2026-11-11 07:40 +07; OD356-1]` `[CLOSED AT AG-4 — Owner, 2026-11-13 18:50 +07; OD356-36]`. This is plan draft 07 (`execution-plan-step-3-5-3-6-draft-07.md`, SHA-256 `5e38d52b5b8a9ff3b5d43ab8f7f24864ec004216342d7fd96d18b3ccdf029b82`), approved at AG-0 with the contract `execution-contract-step-3-5-3-6.md`. This text is the AG-0 form of that draft, drafted as `execution-plan-step-3-5-3-6-ag0-draft-02.md` and committed as `<roadmap>/execution-plan-step-3-5-3-6.md`; it differs from draft 07 only by this title, this status paragraph, the citations of files outside the repository removed with their sources given in words, Appendix A limited to the files of the repository, and its citation register kept in the drafts folder as `citation-register-step356-ag0-draft-01.md` in place of Appendix B. The Pha breakdown is that of the Pha table `step35-36-pha-breakdown-draft-01.md` (SHA-256 `92f4376c4582112650bea5f158d2174aad0ae3a985972fd16ef8854ec8465838`), approved as the basis by the Owner's decision Q1 (a) of 2026-11-10, 13:24 +07; it binds from AG-0. Protocol references are to protocol version 10, in force from the AG-0 commit; a reference to version 9 carries `[V9]`. Pha 1 starts only after the AG-0 commit is pushed and the Owner has turned the `rtk` hook off. Decision status: contract §0; blockers: contract §U. A time in a question label is read as the contract's line on labels states.

## 1. Preconditions

As the contract §B, items 1 to 13: STEP 3.4 closed [C34:486]; protocol version 10 in force from the AG-0 commit, version 9 until then (the Owner's decision of 2026-11-10, 19:10 +07); the rows of AG-0 committed in that commit; the contract and this plan approved at AG-0 after S356-a with PV10 and its re-checks; the reads of §F.1 and §F.2 granted; the branch created by the Owner; the `rtk` hook off; every T FINAL and not flagged (the STEP 3.4 reports `study-report-01.md` and `tuned-main-report-02.md` of evidence 20, OD34-38); the lineage and DQ4 statuses read by the Owner at the preflight [P:191] [P:180].

## 2. Order

The drafts (version 10, the contract, this plan, the rows) → S356-a and PV10 in one fresh session → remedies (contract drafts 04 and 05 and their companions), a MATERIAL finding re-checked once (the Owner's decision of 2026-11-09, 18:51 +07), re-check 2 the last of S356-a (the Owner's decision of 2026-11-10, 20:08 +07) → after re-check 2 the work of S356-a stops under OD-P3-107 item (2); the remedies of contract draft 06; the supplementary re-check of S356-a that the Owner ordered under OD-P3-107 items (6) and (8), held only after the Owner confirms decision sheet draft 06 in writing (the Owner's decisions of 2026-11-10, 21:13 +07); the order lifts no stop and closes no finding (the Owner's decision of 2026-11-10, 21:13 +07) → the supplementary re-check, S356a-22 to S356a-24 RESOLVED; the Owner closed S356a-1 to S356a-4, S356a-18, S356a-22 and PV10-1 to PV10-3 (the Owner's decision of 2026-11-10, 22:24 +07) and lifted the stop of OD-P3-107 item (2) for S356-a, for the rest of the work of the contract up to AG-0 only (the Owner's decision of 2026-11-10, 22:24 +07); the remedies of contract draft 07 → the second supplementary re-check of S356-a, ordered by the Owner under OD-P3-107 items (6) and (8) and held after the Owner's written confirmation of decision sheet draft 07, found S356a-25 to S356a-28 RESOLVED and S356-a PASS (the Owner's decision of 2026-11-10, 23:32 +07) → the Owner's approval of version 10 (OD-P3-158) after the re-check, given at 23:32 on the file built in turn 8 → the Owner's commit of the file of version 10 with OD-P3-157 and OD-P3-158, Q1 (a) of 19:51 (the Owner's decision of 2026-11-10, 20:08 +07) → its T5 check → the AG-0 commit: the register row of version 10, the contract, this plan and the rows OD-P3-151 to OD-P3-156 and OD-P3-159, committed on `main` and pushed; version 10 and the contract in force from it, version 9 until then, no work of these STEPs between the two commits (the Owner's decision of 2026-11-10, 19:10 +07) → Pha 1: the preflight line, then the code and tests on the branch → the Owner's commits → one copy of the branch head → one proof for every node ID → **the Owner accepts the proof** → the run in the copy, outcome only as the results table; `access_scan` → Pha gate → Pha 2: the run proof P-RV → **S356-c and S356-p in one fresh session** → remedies → AG-1 → the Owner's merge into `main` → M8 → the seal checks, the command set checked, the seven token rows committed → G-R → Pha 3: the chain US, OS, CW, A, B, C, X in the Owner's terminal (the Owner's decision of 2026-11-11, 07:40 +07) → the report tool's forms → the STEP 3.5 scorer commands and comparisons → **G-35, the Owner's decision** → the STEP 3.6 scorer commands and comparisons → Pha 4: the report and its two evidence folders → **S356-b in a fresh session** → AG-3 → Pha 5: docs commit → final run → record-only commit [P:86-87] → AG-4.

## 3. Pha detail

| Pha | Content | Protocol sections | Gates | Output | Code | Target `[ƯỚC LƯỢNG]` |
|---|---|---|---|---|---|---|
| 1 Preflight, code, tests | preflight line: M1, base recorded, `wc -l`, seal checks, T statuses, lineage and DQ4 statuses, `OD356-` unused, the copy folder; then the contract §A items 1 to 3, the items of A-1 to A-3 among them; one copy, one proof, the full suite, the hygiene test, S8 checks, `access_scan` | §8, §11.3 `[V10]`, §17.5, §17.6, §18.3, §21 | M1 to M6 | commits on the branch; the proof and its acceptance; results tables | **yes** | 9–15 h [ƯỚC LƯỢNG] |
| 2 Review, merge, readiness | P-RV written; S356-c and S356-p in one fresh session; remedies in new commits, tested again; AG-1; the merge; M8; seal checks; command set checked; the seven token rows committed; G-R | plan §3 rule 4; §11.3 `[V10]` | M7, M8, M9; AG-1; G-R | review report; acceptance lines | fixes only | 4–7 h [ƯỚC LƯỢNG] |
| 3 Runs | the chain of seven fits; the forms; STEP 3.5 scoring and comparisons; G-35; STEP 3.6 scoring and comparisons; DEC-060 statuses | §11.3 `[V10]`, §14, §15, §17.6, §18.2, §18.3 | M1, M8, M10, M11, G-35, M12 | untracked run records; reports in published forms | no | 3–5 h [ƯỚC LƯỢNG], plus compute |
| 4 Evidence and review | the report, a section per STEP, and its two evidence folders in the published forms; S356-b; AG-3 | §16, §22 | M13; AG-3 | evidence drafts; review report | no | 4–6 h [ƯỚC LƯỢNG] |
| 5 Closure | docs commit → final run → record-only commit; seal checks at closure; a closure statement per STEP | plan §3 rule 6 | M1, M2, M8, M14; AG-4 | closure records | no | 1.5–2.5 h [ƯỚC LƯỢNG] |

From AG-0: 21.5–35.5 h [ƯỚC LƯỢNG] plus compute (the Pha breakdown approved by the Owner on 2026-11-10, 13:24 +07); the compute time is derived by the Owner, never written here.

## 4. Pha, files and commits

| Pha | Files created or modified | Commit |
|---|---|---|
| 1 | `src/models/configuration_runs.py`, `comparisons.py`, `predictor_lists.py`; `runner.py`, `artifacts.py`, `scorer.py`, `run_report.py`; `tuning.py` for the shared T-record check only; new test files named by behaviour `[ĐỀ XUẤT]` | one or two on the branch, by the Owner; one per fix |
| 2 | fixes only; the seven token rows on `main` | one per fix; the merge; the token rows on their own |
| 4, 5 | the report and its two evidence folders; the journal; the status lines and `OD356-n` rows | the docs commit, then the record-only commit |

## 5. Risks and stop conditions

- A re-run beyond the tolerance stops the run and the chain [P:180], Q3 (a) of 14:15.
- A UD-63 case not on the list halts an LR run [C34:63]; the known case is on the list, Q2 (a) of 14:15; the launcher takes the plan-row form and the acceptance commit of its row [C34:451] [C34:452].
- A flagged STEP 3.5 result holds the STEP 3.6 scoring at G-35 [V9:1003-1004]; a comparison with a held result is neither reported nor used [V9:1008-1012].
- WOE K above the eligible count on the smaller sets of A, B and C [P:512]: the selection behaviour tested in STEP 3.4 [C34:115-117] under OD34-7 [C34:447], and tested again in Pha 1 on a fold-job of A, B or C (contract §A item 1.10).
- A model of a matrix row whose T is not FINAL is skipped by the T-record check [TU:720-721]: the launcher is BLOCKED instead (contract §A item 1.1).
- The LightGBM leaf estimate moves with the class weights under CW [V9:586]: a limitation, recorded.
- RF's T comes from a budget-limited study [C34:463] (the STEP 3.4 report `study-report-01.md` of evidence 20, OD34-38): a limitation, carried.
- Per-fold records are refused outside T and X today [RN:666-668]: changed in Pha 1, Q8 (a) of 14:15, in effect only from AG-0.
- A causal reading of a STEP 3.6 difference [V9:142]: the association wording of A-2 (contract §A item 1.12).
- Stop conditions: contract §Q.

## 6. Open points before AG-0

The blockers of the contract §U; the questions of `question-sheet-step356-turn02-draft-01.md` are answered (the Owner's decision of 2026-11-10, 14:15 +07); the one question of `question-sheet-step356-turn04-draft-01.md`, the commit of OD-P3-158, is answered, Q1 (a) of 19:51 (the Owner's decision of 2026-11-10, 20:08 +07) (U-8).

## Appendix A. Files cited

Every file is read at commit `d63d4b6164b558a1cbf4a7ce1a80f9d879ad6b45`; `<roadmap>/` is the roadmap folder.

| Key | File | Commit | Lines | SHA-256 |
|---|---|---|---|---|
| P | `<roadmap>/execution-plan-phase-3.md` | `d63d4b6164b558a1cbf4a7ce1a80f9d879ad6b45` | 673 | b35d57313477133a9f67f6ea08354a7a5ccacf8663134250487c1b69021471c1 |
| V9 | `<roadmap>/protocol-phase-3.md`, version 9 | `d63d4b6164b558a1cbf4a7ce1a80f9d879ad6b45` | 1759 | 2bb36f4385d213b1e8f08fb587d25b1def51f9f2c1db2c3ebcaf9561c57e0c50 |
| C34 | `<roadmap>/execution-contract-step-3-4.md` | `d63d4b6164b558a1cbf4a7ce1a80f9d879ad6b45` | 486 | 6f2fe9386e42c273cce2de2647f9bd1712194cedf78ff793ecbd67cb4ae13ef8 |
| TU | `src/models/tuning.py` | `d63d4b6164b558a1cbf4a7ce1a80f9d879ad6b45` | 862 | c1be59b7383882a2146612ed4563129b36a5c1c1f314f2a6616bcad793f5fecd |
| RN | `src/models/runner.py` | `d63d4b6164b558a1cbf4a7ce1a80f9d879ad6b45` | 1785 | 2be26ec4a9a9645aa15ee5ec67c7a7894ed8ff45d025e0a49232af56877908ea |
| SC | `src/models/scorer.py` | `d63d4b6164b558a1cbf4a7ce1a80f9d879ad6b45` | 861 | b2275b7a8ee357e4fa49ccaad41a2a2c97fd957005d42927b02640fb67c0a1d6 |
| AR | `src/models/artifacts.py` | `d63d4b6164b558a1cbf4a7ce1a80f9d879ad6b45` | 631 | e4706aeda1477d19a393105e5cf730c77ee37003245f848ef4f4f5a2c937d5dd |
| FP | `src/models/fold_procedure.py` | `d63d4b6164b558a1cbf4a7ce1a80f9d879ad6b45` | 568 | 274997ceb41d8a2ed9beeeecb0017766efa13fec49ce90e8745a7d8e6bf9066f |
