# Timing run and baseline scoring

Final text of `docs/19-phase-3-timing-and-baseline.md`, built by script from `docs-19-draft-03.md` (SHA-256
`e0c1a6b459f8050c23d106e66e5b286471e328504b0db5438b925f6a7cc977e4`), with this paragraph alone changed. It took effect
at AG-3, granted by the Owner at 03:34 +07 on 2026-11-05, the AG-3 row committed in AG3-C
`b05f19d6a01550285a682e9d01462880da14fc1a`, after the review S33-b (`s33b-initial-review-report.md`,
`s33b-recheck-1-report.md` and `s33b-recheck-2-report.md` in the shared review folder of STEP 3.3); it enters `main` in
the docs commit of Pha 10 (contract lines 511, 512 and 528).
Its gate table gives the state that the review S33-b examined: M15 PASS and AG-3 are rows OD33-557 and OD33-562 of the
STEP 3.3 contract, and the Pha 10 part of M2 and M16 are to be recorded at AG-4.

STEP 3.3 measured the time of every model on the Development five-fold protocol, filled slot S1, ran the untuned
configuration U of the five models once more for scoring, and scored it. The timing run ran on commit
`b68a1e511ae40cfe7e1d1749dd11a94e3a4d97da` under protocol version 7; the U scoring run and the scorer ran on commit
`d9000a918d8ab09ae8a06e2fd1ee5eb7d9f5c885` under protocol version 8 (protocol commit
`749bb7e475c75514ed8c6ebdc9dc74c852f606cc`, SHA-256 `8532e880590f1263f1865a7d32ba6551a3e83d7fb213fed238fb7103ee460d7c`).
The evidence file is `docs/evidence/19-phase-3-timing-and-baseline/evidence.json`; it holds the run identifiers, the
manifest codes, every fold-job in its published form and the sources with their SHA-256. Times appear only as bands or
ratios, peak memory only as a band of the machine's physical memory, rounds as integers and statuses as words (contract
§F.2 item 8 and §F.3; protocol §22). No metric value of U appears here or in the evidence file.

## Runs

| Run | What | Code commit | Protocol | Manifest SHA-256 | Outcome |
|---|---|---|---|---|---|
| `step33-timing-01` | timing run, stage 1 | `4d5fc4bf22275523286f716b57962a35ce15ea75` | 7 | `d3e4473dbc74459a607870f01b40754e013347088552e7d75dd6aad06585cc0d` | 15 of 15 completed; not halted; storage check empty; the four input checks equal; U against U re-run 5 of 5 EQUAL; its stage 2 halted (next row); a first launch on `f143276f14ac66fa1bb43461fd85f3a02cb31681` had stopped before any data was read (OD33-143 to OD33-145) |
| `step33-timing-02` | timing run, stage 2 | `4d5fc4bf22275523286f716b57962a35ce15ea75` | 7 | stage 2 `fe2766d08a38841d63e26c4e3931b25f802b02a0b2c5cb2e0654a4e472b1dd20` | halted: FLAG_MOBIL all one for model lr on fold 4 (UD-63 case two), accepted by OD33-225; both stages launched again |
| `step33-timing-03` | timing run, stage 1, relaunched | `b68a1e511ae40cfe7e1d1749dd11a94e3a4d97da` | 7 | `fce5df6fc0650904f0ef5826f19b62fd45b9a351f48fc9ee0a9758b5106bb5e1` | 15 of 15 fold-jobs completed; not halted; storage check empty; the four input checks equal |
| `step33-timing-04` | timing run, stage 2 | `b68a1e511ae40cfe7e1d1749dd11a94e3a4d97da` | 7 | `2c8cd089e68a54203f8bd5c50f701d9466c218673a57ca40a5d31b8506a841ae` | 40 of 40 completed; not halted; storage check empty; the four input checks equal |
| `step33-record-01` | timing record of the two stages | — | — | record `bc7cd44fa071a74acb8d1ed5c9ca12bc98fbe6e6b61bc72d95e632d839af080c` | written after stage 2 |
| `step33-uscoring-01` | U scoring run, then the scorer | `d9000a918d8ab09ae8a06e2fd1ee5eb7d9f5c885` | 8 | `4189d0042895e137baa5c4599a3962f7f896fa5894aa51e9780b53cd5af812b2` | 25 of 25 completed; approval code OD-P3-141; hash comparison EQUAL; five models scored |

The four input checks are the identifier check, the split-file check, the feature-table check and the
feature-identifier check, each recorded as equal or different only. The source tree of every launch from copy 10 on was the same as
that of copy `08-3ebb4167d04b`, the copy of the full suite (M8).

## Gates

| Gate | Result | Evaluated at | Record |
|---|---|---|---|
| M1 | PASS | every Pha, every run launch, every merge commit | the day's sheets; OD33-226; OD33-278 |
| M2 | PASS at Pha 0 for its parts there (the `rtk` hook off; S-1 to S-3; copy 01 by the path-list command, its name list viewed, the U-3 files marked; no read of the data or artifacts folders by the implementer); PASS for the Pha 1 part (`access_scan` none); scan part PASS for F-1; the Pha 10 part PENDING | Pha 0, Pha 1, the fix branch, Pha 10 | OD33-13; OD33-47; OD33-207; the row amended by OD33-138 (A7) |
| M3 to M6 | PASS for the fix commit `3ebb4167d04bf5b73a567460520b72435edfe755` | Pha 1 and the fix branch | OD33-224 |
| M7 | re-check 2 of S33-c and S33-p PASS WITH CONDITIONS, no open MATERIAL or rule-4 finding | Pha 2 and the fix branch | OD33-224 |
| M8 | same at the AG-1 merge (copy 06), before the first launch of stage 1 (copy 07, stopped before any data was read), at the merge of the fix branch (copy 09), and before each launch from copy 10 on (copies 10 to 13, copy 14 for the timing record, copies 15 and 16) | Pha 2, 4, 5, 7, 8 and the merge of the fix branch | OD33-226; OD33-143; OD33-251; OD33-256; OD33-260; OD33-278; OD33-282; sheets 2026-11-04 drafts 18 and 23 |
| M9 | PASS at the G-R line of 2026-11-03 (P-TR draft 10 accepted, Q-7 yes, S-1 to S-3, the advisory check of block L-1); an earlier M9 PASS for P-TR draft 08 not reused | Pha 3 | OD33-256; OD33-257; OD33-141 |
| M10 | PASS on `step33-timing-03` | Pha 4 (G-a) | OD33-282 |
| M11 | PASS | Pha 5 | sheet 2026-11-03 draft 20 |
| M12 | PASS | Pha 6 (AG-2) | OD33-362 |
| M13 | PASS | Pha 7 | sheet 2026-11-04 draft 18 |
| M14 | PASS | Pha 8 | sheet 2026-11-04 draft 24 |
| M15 | PENDING: the review S33-b | Pha 9 | [CHƯA XÁC ĐỊNH] |
| M16 | PENDING: the docs commit and the final run | Pha 10 | [CHƯA XÁC ĐỊNH] |

## Times and memory

Every fold-job of both stages completed with no stop reason; its start-up time was below 1 minute; its peak memory
band was the same as the child reported it and as the parent saw it.

Stage 1, run `step33-timing-03` (fold 0; the U job, its re-run and the pilot job of each model):

| Model | U job | U re-run | Pilot job | Peak memory | Rounds run / best (U, re-run, pilot) |
|---|---|---|---|---|---|
| lr_woe | below 1 minute | below 1 minute | below 1 minute | below a quarter | — |
| lr | below 1 minute | below 1 minute | below 1 minute | a quarter to below a half | — |
| rf | 1 to below 2 minutes | 1 to below 2 minutes | 16 to below 32 minutes | below a quarter | — |
| xgboost | below 1 minute | below 1 minute | below 1 minute | a quarter to below a half | 157/57, 157/57, 259/159 |
| lightgbm | below 1 minute | below 1 minute | 1 to below 2 minutes | a quarter to below a half | 220/120, 220/120, 247/147 |

Stage 2, run `step33-timing-04` (folds 1 to 4; total time of each fold-job, folds 1, 2, 3, 4):

| Model, job | Fold 1 | Fold 2 | Fold 3 | Fold 4 |
|---|---|---|---|---|
| lr_woe, U | below 1 minute | below 1 minute | below 1 minute | below 1 minute |
| lr_woe, pilot | below 1 minute | below 1 minute | below 1 minute | below 1 minute |
| lr, U | below 1 minute | below 1 minute | below 1 minute | below 1 minute |
| lr, pilot | below 1 minute | below 1 minute | below 1 minute | below 1 minute |
| rf, U | 1 to below 2 minutes | 1 to below 2 minutes | 1 to below 2 minutes | 2 to below 4 minutes |
| rf, pilot | 16 to below 32 minutes | 16 to below 32 minutes | 16 to below 32 minutes | 16 to below 32 minutes |
| xgboost, U | below 1 minute | below 1 minute | below 1 minute | below 1 minute |
| xgboost, pilot | 1 to below 2 minutes | 1 to below 2 minutes | below 1 minute | 1 to below 2 minutes |
| lightgbm, U | below 1 minute | below 1 minute | below 1 minute | below 1 minute |
| lightgbm, pilot | 1 to below 2 minutes | 1 to below 2 minutes | 1 to below 2 minutes | 1 to below 2 minutes |

Peak memory in stage 2: below a quarter for lr_woe and rf, and for lightgbm on fold 2; a quarter to below a half for
lr, xgboost and the other lightgbm fold-jobs. Rounds run and best rounds of the boosters in stage 2 are in the evidence
file; for every booster fold-job of both stages, N_max was not reached without a confirmed stop.

| Stage times | Band or ratio |
|---|---|
| stage 1 | 16 to below 32 minutes |
| stage 2 | 64 minutes to below two hours |
| stage 2 against stage 1 | 4 |
| stage-2 projection at the gate, from fold 0 | 64 minutes to below two hours |

Ratios between models in stage 2 (mean fold-job time against the fastest model, one significant figure): U job, lr_woe
1, lr 3, rf 7, xgboost 1, lightgbm 2; pilot job, lr_woe 1, lr 2, rf 70, xgboost 4, lightgbm 6.

## Reproducibility

- **U against its re-run, stage 1** (protocol §17.6 row 1, judged under §17.5 at the S8 tolerance 1e-15): lr_woe,
  lr, rf, xgboost and lightgbm each EQUAL on fold 0, so none needed the tolerance. M10 PASS.
- **U scoring run against the timing run** (protocol §19.10 item 5): the 25 pairs of U-job predictions, five models on
  five folds, each EQUAL; `hash_comparison: EQUAL`. The U scoring run ran under version 8 and the timing run under
  version 7; the sections version 8 changed do not affect what enters a U job, so the comparison holds (OD-P3-139).
  M13 PASS.

## Slot S1

Filled by OD-P3-139 and approved by OD-P3-140, from the budget proposal of the timing run (all 55 fold-jobs); the
values are limits, not measurements.

| Model | Proposed from the pilot-job maximum | With the U-job median | n_m | W_m |
|---|---|---|---|---|
| lr_woe | 20, at the cap (pilot maximum below 1 minute) | 20 | 20 | 60 minutes |
| lr | 16, below the cap (below 1 minute) | 17 | 16 | 60 minutes |
| rf | 0, BLOCKED (16 to below 32 minutes) | 6 (U median 1 to below 2 minutes) | 6, by the Owner's option (B) | 60 minutes |
| xgboost | 7, below the cap (1 to below 2 minutes) | 20 | 7 | 60 minutes |
| lightgbm | 6, below the cap (1 to below 2 minutes) | 20 | 6 | 60 minutes |

No AUC or other metric entered the proposal or the values. M11 and M12 PASS; AG-2 granted.

## U status

The scorer ran once per model on the U scoring run `step33-uscoring-01`, its approval check passing each time: lr_woe,
lr, rf, xgboost and lightgbm each scored, with `dec060_status` not-flagged under the trigger rule registered in protocol
§18.1, so no model of U is held and no investigation is opened. M14 PASS. By the Owner's decision (Q-P9-1 (a)), no U
metric is published here: the metrics stay in the untracked scores files of the run, read by the Owner only.

## Accepted case

FLAG_MOBIL, all one in the fold-train of outer fold 4 for model lr (UD-63 case two), accepted by OD33-225
(`accepted-case-list-01.json`), committed at A-C `b68a1e511ae40cfe7e1d1749dd11a94e3a4d97da` and recorded by OD33-278. It
appears, each time as "accepted by OD33-225", in the report after stage 2 (the two lr fold-jobs of fold 4) and in the
U scoring reports (the lr fold-job of fold 4); any other case stays BLOCKED.

## Limitations

- **UD-63 cases two and three (OD-P3-128).** Neutral at prediction within the precision of the registered fit, not at
  1e-9; on real data the deviation can be larger, since the bound grows with n_F. One case met it, accepted with that
  limitation (above).
- **Known failures BJ, BK and S.** They keep failing and are not edited, skipped or marked (contract §A item 6).
  T, W and LH pass on copy 04 with the code of Pha 1, where only BJ, BK and S fail, exactly the set of contract section A item 6 (OD33-47, contract line 636); M5 PASS for F-1 on copy 08 (OD33-224, contract line 813). The same rule applies at the final run.
- **Memory (L-P6-1).** Read against the measured bands: no fold-job of the timing run reached a half of the physical
  memory; the largest band, a quarter to below a half, is that of lr, xgboost and lightgbm. One machine; the
  Development part only.
- **Diagnostic line (D-P2-2 (a)).** The logistic-regression line of STEP 3.2, largest difference exponent minus
  fifteen, is of the order of the S8 tolerance 1e-15; an exponent alone does not tell whether the difference lies at
  or below it `[I]`; the line decides no gate.
- **Where `dec060_status` lies (Q-P8-2 (a)).** In each model's scores file and the line of the U scoring report after
  scoring, not in the run manifest that protocol §18.3 and §21.4 name; for the next protocol version and the thesis.
- **Registered metrics only.** That the scorer computed only the registered metrics rests on the code at S-C and on M8
  "same", since no session opens the scores files `[I]`.
- **A trigger not hit** does not establish that leakage is absent (protocol §18.1, §18.4).
- **Slot S1.** The limitations recorded in advance with OD-P3-139 hold: the RF study may end by its window with fewer
  complete trials and be labelled budget-limited, its number of trials then depending on the elapsed time; a trial of
  XGBoost or LightGBM can take longer than the pilot-job maximum; the interval that n_m and W_m imply for the RF U-job
  median time is accepted as PV7-20 reads it.
- **Process deviations** of STEP 3.3 are left to the next protocol version and the thesis (Q-P9-8 (a)).

## Records

The sources, each with its SHA-256, are listed in the section `sources` of the evidence file: the contract, the two
plans and the protocol at S-C; the gate report, the reports after stage 2, the budget proposal and the two U scoring
reports; the assessments of M10, M11 (draft 02; draft 01 is the M11 BLOCKED reading of the halted stage 2 of `step33-timing-02`), M12, M13 and M14; the proofs P-TR draft 10 and P-US drafts 01 and 02; the accepted-case list;
the day's sheets that record the gate lines. The run manifests and the timing record are named by their SHA-256 only.
