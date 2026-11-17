# Evidence 22, STEP 3.8: refits and handoff

## E38-1 Scope

STEP 3.8 runs one refit per model and carried configuration, launched by the Owner on the merged code, at the code commit `50da7b74203732623fe322ad0a0490bc34c37c04`, under protocol version 11 (file SHA-256 `1ad2c828ba87615a5291a39f866d2150ad8d5c9ccc4e29abd25ec94eebce8ec5`): each refit fits its carried configuration on full Development with the parameters of its T record and the rounds of its source run, and is fitted a second time for the registered re-run (protocol version 11 §11.4; contract §A items 1.3 to 1.6 and 6). No metric of a refit is computed (protocol §17.6).

## E38-2 Approvals

| Item | State |
|---|---|
| Carried-list record | OD-P3-172, recorded by the Owner at G-37 after the STEP 3.7 docs commit `d0e94f0084da2574ca4ef782cce1f86314ce7ac3` (E38-6) |
| Tokens | OD-P3-173 to OD-P3-179, one per model and carried configuration, committed on their own at `7e3122972d9d51d8551e0ec9dba805629eff0bf9` |
| G-R8 | granted by the Owner: the STEP 3.7 docs commit pushed, the carried-list record and the token rows committed, the refit command set checked, the seal checks S-1 to S-3 |
| Run rows | OD378-17 to OD378-23, one per refit run, each with the SHA-256 of its run manifest, committed at `5cbda0b691226fab83a3a5de739d91580b2901ba` |
| M12 | PASS: for each refit run the token check passed with its source-run, parameter and carried-list steps, the read-path checks equal, the refit and its re-run complete, the re-run within the tolerance, the evidence of protocol §17.6 in its run manifest, the run-end record present, the storage check empty (E38-3, E38-4); the token steps, the carried-list step and the evidence of protocol §17.6 are read from a completed, not-halted run under the code at `50da7b74203732623fe322ad0a0490bc34c37c04`, not from a line of the reports; M12 stays the Owner's gate record |
| M13 | PASS: S38-b complete, its initial review `review-s38b-report-draft-01.md` with the verdict PASS WITH CONDITIONS, no MATERIAL or rule-4 finding, its NON-MATERIAL findings remedied with no re-check (contract §H item 3) |
| AG-3 | granted by the Owner (`owner-msg-step378-pha5-turn09a-1839.txt`, its first part): M10 to M13 passed; every key of the key list published, in the forms of the row of the publication list; the last Pha allowed once the pin row of the fill script and the row of the publication list are committed, each on its own |

## E38-3 Runs

| Run | Model | Configuration | Source run | Study run | Token | Row | Outcome |
|---|---|---|---|---|---|---|---|
| `step38-refit-lr_woe-T-01` | LR + WOE | T | `step34-tmain-01` | `step34-study-01` | OD-P3-173 | OD378-17 | completed: halted no, manifest state final, stop reasons none, run-end record present with no stop, storage check empty |
| `step38-refit-lr-T-01` | LR | T | `step34-tmain-01` | `step34-study-01` | OD-P3-174 | OD378-18 | completed: halted no, manifest state final, stop reasons none, run-end record present with no stop, storage check empty |
| `step38-refit-rf-T-01` | RF | T | `step34-tmain-01` | `step34-study-01` | OD-P3-175 | OD378-19 | completed: halted no, manifest state final, stop reasons none, run-end record present with no stop, storage check empty |
| `step38-refit-rf-CW-01` | RF | CW | `step35-cw-01` | `step34-study-01` | OD-P3-176 | OD378-20 | completed: halted no, manifest state final, stop reasons none, run-end record present with no stop, storage check empty |
| `step38-refit-xgboost-T-01` | XGBoost | T | `step34-tmain-01` | `step34-study-01` | OD-P3-177 | OD378-21 | completed: halted no, manifest state final, stop reasons none, run-end record present with no stop, storage check empty |
| `step38-refit-lightgbm-T-01` | LightGBM | T | `step34-tmain-01` | `step34-study-01` | OD-P3-178 | OD378-22 | completed: halted no, manifest state final, stop reasons none, run-end record present with no stop, storage check empty |
| `step38-refit-lightgbm-CW-01` | LightGBM | CW | `step35-cw-01` | `step34-study-01` | OD-P3-179 | OD378-23 | completed: halted no, manifest state final, stop reasons none, run-end record present with no stop, storage check empty |

Every read-path check of each run is equal: the identifiers, the split file, the feature table and the feature identifiers (contract §A item 1.3). The words of this section are those of the report of each run, made by the report tool and checked against the row of its run (row OD378-7 item (4)).

## E38-4 Re-run outcomes

| Run | Refit job | Re-run job | Re-run outcome |
|---|---|---|---|
| `step38-refit-lr_woe-T-01` | completed, no reason | completed, no reason | within the tolerance (WITHIN-TOLERANCE) |
| `step38-refit-lr-T-01` | completed, no reason | completed, no reason | within the tolerance (WITHIN-TOLERANCE) |
| `step38-refit-rf-T-01` | completed, no reason | completed, no reason | within the tolerance (WITHIN-TOLERANCE) |
| `step38-refit-rf-CW-01` | completed, no reason | completed, no reason | within the tolerance (WITHIN-TOLERANCE) |
| `step38-refit-xgboost-T-01` | completed, no reason | completed, no reason | within the tolerance (WITHIN-TOLERANCE) |
| `step38-refit-lightgbm-T-01` | completed, no reason | completed, no reason | within the tolerance (WITHIN-TOLERANCE) |
| `step38-refit-lightgbm-CW-01` | completed, no reason | completed, no reason | within the tolerance (WITHIN-TOLERANCE) |

The two prediction vectors of each refit were held in memory by the parent only and compared under OD-P3-51, with the tolerance of protocol §17.3 read from the protocol file in force; no in-sample metric was computed (protocol §17.6). The hash of the persisted model is recorded separately and is never read as proof that two models are equal or different (L38-2).

## E38-5 Manifest hashes

| Run | Row | SHA-256 of the run manifest |
|---|---|---|
| `step38-refit-lr_woe-T-01` | OD378-17 | 5cef92ef31e74b4ddc4bc60883b73db1fc7c7d9337ab43a14deb07ff76b3e06e |
| `step38-refit-lr-T-01` | OD378-18 | a2786bddfa03d9617f624774534b0861b21bf7e493ebc8564d020abba9bb5b19 |
| `step38-refit-rf-T-01` | OD378-19 | 29c9662a9eca932e03cf66e52c97f4ed8c45f1b0b82ebef618a5d7c55ad8f3fa |
| `step38-refit-rf-CW-01` | OD378-20 | f6d18872aa4aeff6e0c1086416b6a5bef2d4dc55a10d7d84c0badafb0a21a27b |
| `step38-refit-xgboost-T-01` | OD378-21 | 17dace8f5d765fa8ce270e75a2a591cc960646a2f9f02db91416ee9dc6e83fc5 |
| `step38-refit-lightgbm-T-01` | OD378-22 | e0b9c7fa606d33e7b734ac21888b076244dc231b49c7dde782edbba8a857b1a5 |
| `step38-refit-lightgbm-CW-01` | OD378-23 | 5892f3f1f30541135cd5b248d184137b2843136293857c15d83297e6401bf628 |

Each value is that of the row of its run; the fill script reads it from the row and checks the run manifest against it.

## E38-6 Carried list and its source

- The carried-list record OD-P3-172: `[CARRIED LIST: OWNER-RECORDED; PIN-FILE-1-SHA256: 47d921174047a71d123d13277081adb5b87070b7cee1343d3444fad24b320af8; lr_woe: T; lr: T; rf: T+CW; xgboost: T; lightgbm: T+CW]`.
- Source: the `tb1` field of the STEP 3.5 comparison results, that file checked against pin file 1 (row OD378-2, which names the SHA-256 of pin file 1 written in the record); for each model, T, plus its TB1 choice when that is CW, OS or US. No ranking, importance or STEP 3.6 reading enters it (contract §C row G-37).
- The refit launcher derived the list again from the `tb1` field at each launch and found no difference (M12; protocol version 11 §11.4 item 3).

## E38-7 Rounds of the booster refits

| Run | Median of the fold n_best | Minimum | Maximum |
|---|---|---|---|
| `step38-refit-xgboost-T-01` | 798 | 687 | 1380 |
| `step38-refit-lightgbm-T-01` | 337 | 309 | 407 |
| `step38-refit-lightgbm-CW-01` | 313 | 274 | 505 |

Integers, as protocol §22 publishes rounds; the mean and the SD of the fold n_best are recorded in the run manifest and not published (T-5). The refits of LR + WOE, LR and RF have no rounds.

## E38-8 Handoff to PHASE 4

- The frozen candidates, with their configurations, refits, manifests and hashes, in the structure of the PHASE 3 plan §13 (UD-56): `lr_woe` with T, `lr` with T, `rf` with T and CW, `xgboost` with T and `lightgbm` with T and CW (OD-P3-172); the refits `step38-refit-lr_woe-T-01` (OD378-17), `step38-refit-lr-T-01` (OD378-18), `step38-refit-rf-T-01` (OD378-19), `step38-refit-rf-CW-01` (OD378-20), `step38-refit-xgboost-T-01` (OD378-21), `step38-refit-lightgbm-T-01` (OD378-22) and `step38-refit-lightgbm-CW-01` (OD378-23), each manifest hash a cell of E38-5; the parts A to E of the handoff in the PHASE 4 protocol draft (gate C7, below).
- The PHASE 4 protocol draft with its lock list, a file outside the repository until a gate of PHASE 4 approves it (Q-17 (b)): gate C7, `phase4-protocol-draft-02.md`, SHA-256 `d33d4a0b2fae623a96a1e7404dd6b9b5fc0c0e28ccba7d3930760d1be4bec10d`, 91 lines, as the row OD378-25 records them.
- Open items for PHASE 4, among them UD-24 (the PHASE 4 inference method) and UD-28 (the calibrator note, pooled OOF applied to a refit).

## E38-9 Controls

- Pin file 1: row OD378-2, SHA-256 `47d921174047a71d123d13277081adb5b87070b7cee1343d3444fad24b320af8`; the source-run manifest, the study-run manifest and the STEP 3.5 comparison results of each refit checked against it by the refit launcher.
- The run manifest of each refit: checked against the SHA-256 in the row of its run by the report tool (row OD378-7 item (4)) and by the fill script.
- Read path: the Development rows read once in the parent of each run, the refit job receiving them from the parent only; no seal function called; no sealed split opened (contract §G).
- Storage checks: each run directory holds only its allowed files (contract §A item 1.6).

## E38-10 Limitations

- L38-1 The source-run step checks the run that the token names, but cannot see which run of a configuration gave the `tb1` value of the STEP 3.5 comparison results; it relies on one run per configuration (S378a-35 (ii)).
- L38-2 The field `fitted_model_sha256` is the SHA-256 of the bytes of the persisted model file, recorded separately and never read as proof (row OD378-7 item (2); protocol §17.4).
- L38-3 The report tool makes no check of pin file 1 (row OD378-7).
- L38-4 The observations of the review S38-b and its re-checks, which contract §H item 3 places among the limitations: S38b-7, the open labels of the drafts, closed in this draft before the fill run and counted again by the Owner's check after it; S38b-8, the staging folder of the fill script, present only during its run and removed on a failure; S38b-9, UD-23 and UD-71 still proposed in protocol §25, for the closure check; S38b-10, the record of G-R8, RC-P4-4A, quoted in part BM of the decision sheet.
- L38-5 No time or memory figure of a refit run is published (S378a-40 (d)).

## E38-11 File list

| File | SHA-256 |
|---|---|
| `handoff-evidence.md` | not given here: a file cannot hold its own SHA-256 |

The seven refit reports stay in the records folder, outside this folder and every backup, and are named here only (Q-P5-13 (a)): `report-step38-refit-lr_woe-T-01.md`, `report-step38-refit-lr-T-01.md`, `report-step38-refit-rf-T-01.md`, `report-step38-refit-rf-CW-01.md`, `report-step38-refit-xgboost-T-01.md`, `report-step38-refit-lightgbm-T-01.md`, `report-step38-refit-lightgbm-CW-01.md`.
