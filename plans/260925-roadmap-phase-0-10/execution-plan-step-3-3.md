# STEP 3.3 Execution Plan — Baseline, pilot, measured times (approved at AG-0: draft 09)

**Status:** `[APPROVED AT AG-0 — Owner, 2026-11-01 02:43 +07; OD33-1]` `[CLOSED AT AG-4 — Owner, 2026-11-05 06:12 +07; OD33-632]`. This is plan draft 09
(`execution-plan-step-3-3-draft-09.md`, SHA-256 `6cafdf15e285c602a4ecbebb403e3c36b6094d9b14e3adcf7ae67599108cee0b`),
approved at AG-0 with the contract `execution-contract-step-3-3.md`; only this title and this status paragraph differ
from it. The Pha breakdown is that of the Pha table `step33-pha-breakdown-draft-01.md` (SHA-256
`ba07e22a543ca54b59504c68379d8fcbb3d367252256668772aa129932a93fc6`), approved as the basis (C33-Q1 (a)) and merged by
C33-Q2 (b); it binds from AG-0. Protocol references are to protocol version 7 and carry `[V7]`. Pha 0 starts only
after the AG-0 commit is pushed and the Owner has turned the `rtk` hook off (contract U-9). Decision status: contract
§0; blockers: contract §U.

## 1. Preconditions

As in the contract §B, items 1 to 11: STEP 3.2 closed; protocol version 7 in force (OD-P3-131, OD-P3-132, T5, §17
row); the STEP 3.3 governance rows committed; this contract and plan approved at AG-0 after S33-a; the reads of the
contract §F.1 and §F.2 granted; the branch created by the Owner; the `rtk` hook off; the tools of §F.2 approved again.

## 2. Order

Version 7 committed → S33-a in a fresh session on the drafts checked against it (at most two re-checks, OD-P3-107) →
AG-0 with the contract, this plan, the governance rows and the `OD33-n` rows committed on `main` and pushed → Pha 0
preflight → Pha 1: the code and tests on the branch (the fit path, the scoring path and the report tool) → the
Owner's commits → one copy of the branch head by the path-list command → one proof for every node ID (the new tests,
the full suite, the hygiene test, the S8 checks) → **the Owner accepts the proof** → the run in the copy, outcome only
as the results table; `access_scan` → Pha gate in the day's decision sheet → Pha 2: the timing-run proof P-TR written
→ **S33-c and S33-p in one fresh session** → remedies → AG-1 → the Owner's merge into `main` → M8 → Pha 3: the UD-71
row committed, P-TR accepted, the seal checks, the command set checked → G-R → Pha 4: stage 1 in the Owner's terminal
→ the gate report → **G-a, the Owner's explicit permission** → Pha 5: stage 2 overnight → the report after stage 2 and
the budget proposal → Pha 6: the Owner's S1 decision → version 8 and its rows → **PV8 in a fresh session** → the
Owner's commit, T5, §17 row → AG-2 → Pha 7: the scoring approval row committed → P-US accepted → the U scoring run
overnight → the hash comparison → Pha 8: the scorer and the DEC-060 check → Pha 9: evidence 19 and `docs/19` →
**S33-b in a fresh session** → AG-3 → Pha 10: docs commit → final run → record-only commit → AG-4. When each record
is written and committed: contract §R.1. Schedule, option B: Pha 4 and Pha 5 by 3 November; Pha 6 to Pha 10 on 4 and
5 November (contract §T).

## 3. Pha detail

| Pha | Content | Protocol sections | Gates | Output | Target `[ƯỚC LƯỢNG]` |
|---|---|---|---|---|---|
| 0 Preflight | M1 on `main` and the branch head; base commit recorded; branch created by the Owner; `wc -l` on two files as a command of its own, ending `total`; the Owner's seal checks S-1 to S-3; copy root checked; path-list command checked on the base, its name list viewed by the Owner with the marks of U-3; `OD33-` unused (U-4) | §1 `[V7]`; plan §3 rule 7 | M1; M2 | Pha 0 record in the STEP 3.3 records folder | 1.5–2 h |
| 1 Code, suite and S8 | contract §A items 1 to 3, under one proof and one acceptance (C33-Q2 (b)): LightGBM `data_random_seed=42` and `subsample_for_bin`, `seeds` in the manifest, the row C reading (PV7-15 (a)) and the S8 check-5 test; the forest's prediction with one thread; the UD-63 case 2 and 3 stop in every LR-branch fold-job and the accepted-case list (C33-Q23 (a)); the storage check after each fold-job; the clip-class record; O-2 for the later STEPs (C33-Q39 (a)), O-3; O-5 with Q-7 and its stub test; the identifier check against the pinned hash: a new `hashlib`-only function in the path only the parent runs, the duplicate check before hashing, the identifiers sorted ascending and hashed under the definition the Owner confirmed, with its six tests (C33-Q29 (a), C33-Q43, C33-Q53; S33a-21, S33a-25, S33a-28); the O-1 writer with `output_kind` and margin, the allowed-file rule (S32b-2); the O-4 launcher; the timing-run launcher for stage 1, stage 2 and a relaunch, and its timing record across the runs, with its directory, name, `run_kind`, one-entry rule and source rule (C33-Q32, C33-Q33 (a), C33-Q45); the approval-check tests of OD-P3-104 and the `[MANIFEST-SHA256]` marker, the `RUN: <run_id>` branch closed (C33-Q36); the P7-BN (a) test; `src/models/run_report.py` and its tests; then, in one copy of the branch head, the full suite and the hygiene test under the known-failure rule, the S8 checks 1 to 6 (AQ-1) and `access_scan` | fit path: §6.2, §6.4, §9.6, §10.3, §10.5, §17.2, §19.5, §19.13, §21.3, §21.4 `[V7]`; scoring path: §19.5, §19.9, §19.10, §19.12, §21.2, §22 `[V7]`; suite and S8: §17.2 `[V7]`; plan §3 rule 5 | M1; M2; M3; M4; M5; M6 | commits on the branch; the proof and its acceptance line; results tables; S8 results in the STEP 3.2 forms | 17–24 h |
| 2 Review and merge | P-TR written; S33-c and S33-p in one fresh session; remedies in new commits, tested again in a new copy under a new proof; AG-1; the Owner's merge; M8 on the merge commit | plan §3 rule 4 | M7; M8; AG-1 | review reports outside the repository | 4–6 h |
| 3 Run readiness | the UD-71 row (contract §F.4) committed: the read in the parent process of each run, once, the identifier check there before any fold-job (C33-Q28), against the pinned hash given to the launcher with its source and obtained, with the SHA-256 of its file at the base commit, by one command that the Owner runs in the Owner's terminal and that prints exactly those two things (C33-Q29 (a); C33-Q44); Q-7 answered before the first real call (C33-Q34); P-TR accepted; the Owner's seal checks; the command set checked by the advisory session; M1 on `main` | §25 UD-71 `[V7]` | M9; G-R | the row; acceptance lines | 2–3 h |
| 4 Stage 1 | 15 fold-jobs on fold 0, launched by the Owner through the launcher of contract §A item 2.6 after M8; the identifier hash compared for the first time, "different" BLOCKED before any fold-job (C33-Q43); the run halts after stage 1; the gate report by the report tool; a halted stage 1 makes M10 BLOCKED (C33-Q31) | §17.6, §19.4–§19.7, §19.13 `[V7]` | M1; M8; M10; G-a | untracked run records; gate report | 1.5–2 h; compute 2–8 h |
| 5 Stage 2 and budget proposal | 40 fold-jobs on folds 1 to 4, only on the Owner's permission, through the launcher after M8, overnight; the report after stage 2; the budget proposal from all 55 fold-jobs by the report tool, o_s,m and o_t,m as labelled assumptions | §19.5 `[V7]`; §19.12 `[V7]` | M1; M8; M11 | run records; report; budget proposal | 3.5 h; compute 6–24 h |
| 6 Slot S1 | the Owner's S1 decision; version 8 with `[SLOT FILLED: S1]` and the cross-version statement; PV8 in a fresh session; the Owner's commit, T5, §17 row | §19.10 item 6, §19.14, §23 `[V7]` | M12; AG-2 | version 8; PV8 report | 4–6 h |
| 7 U scoring run | the approval row with its token committed; P-US accepted; M8; the launcher's approval check; 25 U scoring jobs on the merged code, overnight; the hash comparison | §19.9, §19.10 `[V7]` | M1; M8; M13 | persisted U predictions (untracked); U scoring report | 2 h; compute 2–8 h |
| 8 Scorer and DEC-060 | M8; the scorer's approval check; the registered metrics; the DEC-060 check by the registered rule; `dec060_status`; a trigger hit holds U | §13, §18.1–§18.4 `[V7]` | M8; M14 | scorer output (untracked); status words | 1.5–2 h |
| 9 Evidence and review | evidence 19 and `docs/19`: timings in the published forms, the two reproducibility comparisons, S1, U's status, limitations; S33-b in a fresh session; AG-3 | §22 `[V7]` | M15; AG-3 | evidence drafts; S33-b report | 6–8 h |
| 10 Closure | docs commit → final run (suite on the copy of that commit, known-failure rule, M8) → record-only commit (journal entry, status lines, copies listed for deletion); the Owner's seal checks at closure | plan §3 rule 6 | M1; M2; M8; M16; AG-4 | closure record | 2–3 h |

From AG-0: 45 to 61.5 work hours, about 7 to 9 working days with the Owner's gates, plus two or three overnight runs
(C33-Q14 (a)); Pha 0 to Pha 5, 29.5 to 40.5 hours plus the compute of stage 1 (schedule option B, contract §T)
`[ƯỚC LƯỢNG]`.

## 4. Pha, files and commits

| Pha | Files created or modified | Commit |
|---|---|---|
| 1 | `src/models/fold_procedure.py`, `src/models/runner.py`, `src/models/scorer.py`, `src/models/artifacts.py`, `src/models/run_report.py` (and `pipeline_onehot.py` if the clip-class record needs it); `tests/test_models_estimator_settings.py`, `tests/test_models_runner_stops.py`, `tests/test_models_oof_writer.py`, `tests/test_models_approval_check.py`, `tests/test_models_run_report.py` `[PROPOSED]` | one or two on the branch (the fit path; the scoring path and the report tool), by the Owner, before the Pha 1 run; one per fix |
| 2 | fixes only, if a finding needs one | one per fix, on the branch; then the Owner's merge into `main` |
| 3, 6, 7 | the UD-71 row; version 8 with its rows; the scoring approval row | each on `main`, by the Owner |
| 9, 10 | `docs/19-phase-3-timing-and-baseline.md`, `docs/evidence/19-phase-3-timing-and-baseline/` (C33-Q18 (a)); the journal, the status lines and `OD33-n` rows | the docs commit, then the record-only commit, on `main` |

On `main`, by the Owner (contract §R.1): the AG-0 commit; one commit of `OD33-n` rows at each of AG-1, AG-2, AG-3 and
AG-4; OD-P3-108 entries and contract amendments, each before the step it affects. A failure is fixed in a new commit on
the branch and tested again in a new copy under a new proof. File names are `[PROPOSED]` until AG-0.

## 5. Effort

Contract §T, with the schedule of option B (by 3 November: Pha 4 and Pha 5; on 4 and 5 November: Pha 6 to Pha 10).
Time targets are estimates, not measurements.

## 6. Risks and stop conditions

- Version 7: committed at `6e5fa7a32150ba819b8302dd40dc597fcf29194d`, byte-equal to draft 04 (K-7), so the check of
  every `[V7]` reference against draft 04 stands; a later protocol version before AG-0 would need a new check (U-2).
- Reading the files STEP 3.2 created (C33-Q16 (a)): a file whose SHA-256 or `git diff --quiet` check fails is read only
  through the structure view, and the Pha stops for the Owner.
- A fold-job reaches the 2-hour timeout or N_max without a confirmed stop: BLOCKED, the Owner decides; nothing reduced
  by the implementer.
- UD-63 case 2 or 3 on real data: the LR-branch fold-job is BLOCKED and the run halts; the Owner accepts the case by an
  `OD33-n` row and the stage is launched again whole with the accepted-case list, or stops the STEP (C33-Q23 (a)); a
  relaunch is outside the estimate.
- The U against U re-run differs (for LightGBM, only when a real fit has more rows than the bin construction sample,
  protocol §17.3 `[V7]`; PV7-16): judged under §17.5 at `1e-15`, or BLOCKED.
- U triggers DEC-060: U held; the investigation needs its own permission; outside the estimate.
- A report-tool output that could carry an absolute value: a stop; the tool is tested on synthetic records in Pha 1 and
  reviewed in S33-c.
- Compute longer than estimated: stage 2 and scoring overnight; the slip reported with options.
- Schedule option B: 3 November holds only if AG-0 is reached on 1 November and Pha 0 to Pha 5 fit into two to three
  days (contract §T); a slip is reported with its cause and options; nothing is cut.
- A re-check round of any review is not in the estimate.
- The review S33-a and its re-check 1 ended FAIL: re-check 2 (contract U-11), the last one, comes before AG-0, so AG-0
  on 1 November and the schedule of option B are at risk `[I]`.
- The identifier hash of contract §A item 1.9: a new `hashlib`-only function under the definition the Owner
  confirmed (C33-Q43); Pha 1 stops for the Owner if the new code imports any module of `src/pipeline/` or the static
  scan of PHASE 3 plan §11 item 2 reports a seal marker or a loader call; "different" at the first launch of Pha 4 is
  BLOCKED before any fold-job.
- Stop conditions: contract §Q.

## 7. Open points before AG-0

The blockers of the contract §U, of which U-11 (S33-a) is cleared when the Owner confirms decision sheet C33 draft 13
at AG-0; U-15, D10 and D11 are listed and do not hold AG-0 (C33-Q42 (a), C33-Q46); the answers recorded in the
decision sheets C33 drafts 02, 04, 05, 07, 08, 09, 10, 11, 12 and 13.
