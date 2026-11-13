# Evidence 21, STEP 3.6: ablations

## E36-1 Scope

STEP 3.6 runs the predictor sets X, A, B and C on the five models, with no weighting, at T's parameters from the study run `step34-study-01`, under protocol version 10 (file SHA-256 `93444278df877fabd00dace0ddb6ec86e70fae05d3afaefa0ba796dc2596ea07`), in the chain of seven fits at the code commit `6c194b5b5389564bca4ae1227751ae4238051e92`. D, the set of T, is the reference of X; A is the reference of B, C and D.

## E36-2 Approvals

| Item | State |
|---|---|
| Token rows | OD-P3-164 (A), OD-P3-165 (B), OD-P3-166 (C), OD-P3-167 (X), committed at `6c194b5b5389564bca4ae1227751ae4238051e92` (OD356-17) |
| G-35 | granted by the Owner at 23:44 on 2026-11-12, before the STEP 3.6 scoring |
| M12 | PASS, by S36, R-C36 and R-S36 |
| M13 | PASS at 14:11 on 2026-11-13: the review S356-b complete, no MATERIAL or rule-4 finding open |
| AG-3 | granted by the Owner at 15:30 on 2026-11-13: M10, M11 and M12 PASS, M13 PASS, the report and its two evidence folders (OD356-28) |

## E36-3 Runs

| Run | Launch | Scoring | Manifest SHA-256 |
|---|---|---|---|
| `step36-a-01` | block CHAIN, copy `07-6c194b5b5389`: completed; launcher exit 0 | block S36, copy 09: SCORED; scorer exit 0 | `25c49375b227d0a88eb56c69912a800beb66807800b3ba45b2ce8aa28031977c` |
| `step36-b-01` | as above | as above | `89a254f87760d4b1ad9cf92b892654552c9783fbe2ff80e15459716ae8f25a77` |
| `step36-c-01` | as above | as above | `55ddc95d2f240ba7ed75a15764376f03606150a294530a0ff1ab8565abd4b3f4` |
| `step36-x-01` | as above | as above | `92ad1109f9b6e25139117056bfc4171d1addbc04543c3d261fd4d7a303c61b18` |

Every block exit 0.

## E36-4 Status of every configuration and model

| Configuration | `run_id` | Token row | Models | Run status | Re-run | Scored | `dec060_status` | Source |
|---|---|---|---|---|---|---|---|---|
| A | `step36-a-01` | OD-P3-164 | `lr_woe`, `lr`, `rf`, `xgboost`, `lightgbm` | completed; manifest final; stop reasons none | not applicable | 5 of 5 | not-flagged for every model | `configuration-run-report-a-02.md` |
| B | `step36-b-01` | OD-P3-165 | `lr_woe`, `lr`, `rf`, `xgboost`, `lightgbm` | completed; manifest final; stop reasons none | not applicable | 5 of 5 | not-flagged for every model | `configuration-run-report-b-02.md` |
| C | `step36-c-01` | OD-P3-166 | `lr_woe`, `lr`, `rf`, `xgboost`, `lightgbm` | completed; manifest final; stop reasons none | not applicable | 5 of 5 | not-flagged for every model | `configuration-run-report-c-02.md` |
| X | `step36-x-01` | OD-P3-167 | `lr_woe`, `lr`, `rf`, `xgboost`, `lightgbm` | completed; manifest final; stop reasons none | not applicable | 5 of 5 | not-flagged for every model | `configuration-run-report-x-02.md` |

No run was BLOCKED and the chain reached every run. The reports of A, B, C and X each print the case accepted by OD-P3-159; L-5 carries the limitation of OD-P3-128 for it.

## E36-5 Reproducibility

No registered re-run in STEP 3.6. Before its first fold-job each launch checked its inputs; the four predictor-list files are named in the launch command with their SHA-256 (E36-6).

## E36-6 Predictor lists

Block B-L, the predictor-list builder, run once by the Owner on 2026-11-12, wrote the four files, whose SHA-256 values are the cells of block CHAIN (OD356-15); the configuration file D is not named here and no count is shown.

| File | SHA-256 |
|---|---|
| `configuration-x.json` | `cd43f6b25ce74c497020a44d95b26e69d9a9fde50e57a592920d0c722ac7c4f2` |
| `configuration-a.json` | `76db884332ca35c11805e4c110fa9e489a6ee3b87bc44978b1e7e9a4391c3a6c` |
| `configuration-b.json` | `31807e210bad468ff29de95c15235cc5c98588cc9353b2a02c67702a1ef9fb6d` |
| `configuration-c.json` | `6f538e4490575d7e32e6c361b2a74c3aafc4b306717a5c9b5e7c6231e9ce6303` |

## E36-6b A1 and A2

In X, A1 (`column-map.parquet`) is present for every model and fold, and A2 (`woe-table.parquet`, `woe-selection.parquet`) for `lr_woe` only; the A, B and C runs list neither, as protocol §21.5 states (S36b-12). No weights or sampling record in any STEP 3.6 run.

## E36-7 Scoring

Every model of the four runs `scored`, `dec060_status` not-flagged (E36-4). SHA-256 of each scores file, computed and written by the fill script that the Owner ran once at Pha 5:

| Run | Model | `scores.json` SHA-256 |
|---|---|---|
| `step36-a-01` | `lr_woe` | `c5389efd77890aae73f17d593532f2ccd441779b83e1e05ef07e32948fb17832` |
| `step36-a-01` | `lr` | `1d086fc2ae206552d42708c82ab84d943b814dfc190a7966a92ba055f5fc6806` |
| `step36-a-01` | `rf` | `cefb7f384d3866d3fb38eda6cb6e0176b9ae82d9327f9ca6bd0bda0a6c5a2e2a` |
| `step36-a-01` | `xgboost` | `684727b28b85c9fc559c879f6c5396c620c1134e498dbef9c7ce88bdc8de399d` |
| `step36-a-01` | `lightgbm` | `7838138e6532b232b60ae5a5ab94e307e29b11dc87a9398c161c1a16f87839d3` |
| `step36-b-01` | `lr_woe` | `13a748f248cc9589d165494e8bf03bc4121782caf371240bd87c3bb6aad90659` |
| `step36-b-01` | `lr` | `fecb953a64a817263cee13a022e7ee8fe89e00ab76547aa7e097f0d91546f207` |
| `step36-b-01` | `rf` | `55eb1da116e05f85226d5b412a8970adff8d1e761a2d7a7fee51ad17efa4bd8c` |
| `step36-b-01` | `xgboost` | `9eef6fe102a82b3f33dc2c25c4b70201bbb5833ac50065589d4c4763748f9b7c` |
| `step36-b-01` | `lightgbm` | `27ae6716df44af8f93eeb0a26d17208903347cb93a4e24f293488fc5ae26b37d` |
| `step36-c-01` | `lr_woe` | `6c497bc18bd38185b6a62954b82cdbc596dd6e77b3483c89783432a16b526b8a` |
| `step36-c-01` | `lr` | `2c7768f71aae98b93960cb5d166378552ad41a53a8226e8405e4cb6502176e4d` |
| `step36-c-01` | `rf` | `907eac584c3383babf052c32d6df7e4e3d59bedece7def228b8f09f50f94fd5e` |
| `step36-c-01` | `xgboost` | `b839b63ffc2275707480a0e02852e84f9a2d9bcc218615c73ed8b4c61b0696aa` |
| `step36-c-01` | `lightgbm` | `222868a971f9cc5d7d9667f7269f5867f613353b8d501b45e7903fcdad9016e9` |
| `step36-x-01` | `lr_woe` | `d880dcc98dd5a825cdba502288835a4a72c1306078b676dd32ab5fd474c6df53` |
| `step36-x-01` | `lr` | `7bfe9400be123eed6ead2900abf09c997efc224cae94cd10a535300468c07817` |
| `step36-x-01` | `rf` | `2971f578aaa547fb557208599dcd89b577539ef8c8ecf5eeb2b57d1eac2b2633` |
| `step36-x-01` | `xgboost` | `a1bd2b9d01a563b692aeedc2f2fdddac36021a512c9d3d3b5489d4ab13971089` |
| `step36-x-01` | `lightgbm` | `923a9ad0679f7dab5fe8f2c17442ff22b818f8516d877eee71a2426e48762ddc` |

## E36-8 Comparisons CMP-15 to CMP-34

The rule of protocol §14, the reading "contribution observed" for EXT and TAB when Δ̄ > SD_B. The readings are printed by the report tool; "T" is the set D of T. Each reading is an association within these folds, these parameters and these predictor lists, and the 29 comparisons other than the IMB ones are descriptive and never select a model.

| Comparison | Model | New | Reference | Δ fold 0 | Δ fold 1 | Δ fold 2 | Δ fold 3 | Δ fold 4 | Δ̄ | SD_B | SD_A | Reading |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| CMP-15 | `lr_woe` | T | X | 0.0323 | 0.0371 | 0.0292 | 0.0302 | 0.0322 | 0.0322 | 0.0031 | 0.0050 | contribution observed |
| CMP-16 | `lr` | T | X | 0.0348 | 0.0386 | 0.0287 | 0.0300 | 0.0345 | 0.0333 | 0.0040 | 0.0056 | contribution observed |
| CMP-17 | `rf` | T | X | 0.0370 | 0.0407 | 0.0304 | 0.0319 | 0.0372 | 0.0354 | 0.0042 | 0.0055 | contribution observed |
| CMP-18 | `xgboost` | T | X | 0.0259 | 0.0283 | 0.0236 | 0.0242 | 0.0269 | 0.0258 | 0.0019 | 0.0023 | contribution observed |
| CMP-19 | `lightgbm` | T | X | 0.0248 | 0.0302 | 0.0223 | 0.0232 | 0.0281 | 0.0257 | 0.0033 | 0.0034 | contribution observed |
| CMP-20 | `lr_woe` | B | A | 0.0001 | -0.0003 | -0.0001 | 0.0002 | -0.0000 | -0.0000 | 0.0002 | 0.0018 | no difference shown |
| CMP-21 | `lr_woe` | C | A | 0.0048 | 0.0033 | 0.0035 | 0.0038 | 0.0027 | 0.0036 | 0.0008 | 0.0018 | contribution observed |
| CMP-22 | `lr_woe` | T | A | 0.0049 | 0.0031 | 0.0031 | 0.0038 | 0.0026 | 0.0035 | 0.0009 | 0.0018 | contribution observed |
| CMP-23 | `lr` | B | A | -0.0001 | -0.0004 | -0.0001 | 0.0003 | 0.0000 | -0.0001 | 0.0002 | 0.0020 | no difference shown |
| CMP-24 | `lr` | C | A | 0.0044 | 0.0036 | 0.0033 | 0.0041 | 0.0030 | 0.0037 | 0.0006 | 0.0020 | contribution observed |
| CMP-25 | `lr` | T | A | 0.0042 | 0.0035 | 0.0031 | 0.0043 | 0.0031 | 0.0036 | 0.0006 | 0.0020 | contribution observed |
| CMP-26 | `rf` | B | A | -0.0012 | -0.0006 | -0.0003 | -0.0007 | -0.0005 | -0.0007 | 0.0003 | 0.0020 | lower |
| CMP-27 | `rf` | C | A | 0.0026 | 0.0013 | 0.0035 | 0.0014 | 0.0023 | 0.0022 | 0.0009 | 0.0020 | contribution observed |
| CMP-28 | `rf` | T | A | 0.0026 | 0.0012 | 0.0029 | 0.0026 | 0.0031 | 0.0025 | 0.0007 | 0.0020 | contribution observed |
| CMP-29 | `xgboost` | B | A | -0.0004 | 0.0001 | 0.0011 | 0.0014 | 0.0008 | 0.0006 | 0.0007 | 0.0012 | no difference shown |
| CMP-30 | `xgboost` | C | A | 0.0026 | 0.0028 | 0.0027 | 0.0033 | 0.0026 | 0.0028 | 0.0003 | 0.0012 | contribution observed |
| CMP-31 | `xgboost` | T | A | 0.0032 | 0.0024 | 0.0023 | 0.0030 | 0.0037 | 0.0029 | 0.0006 | 0.0012 | contribution observed |
| CMP-32 | `lightgbm` | B | A | -0.0004 | 0.0007 | 0.0015 | -0.0008 | 0.0001 | 0.0002 | 0.0009 | 0.0006 | no difference shown |
| CMP-33 | `lightgbm` | C | A | 0.0035 | 0.0035 | 0.0030 | 0.0013 | 0.0013 | 0.0025 | 0.0011 | 0.0006 | contribution observed |
| CMP-34 | `lightgbm` | T | A | 0.0026 | 0.0033 | 0.0021 | 0.0014 | 0.0016 | 0.0022 | 0.0007 | 0.0006 | contribution observed |

Multiplicity illustration, printed beside this table as protocol §16 states, verbatim from protocol lines 858 to 873:

Multiplicity illustration, not a measured error rate. Assume, contrary to fact, that the five Δₖ of a comparison are
independent normal draws with mean zero. Then Δ̄ / (SD_B / √5) has a t distribution with 4 degrees of freedom and the
reading "improvement" happens when t₄ > √5.

| Quantity, under that assumption | Value |
|---|---|
| P(one null comparison reads "improvement") = P(t₄ > √5) | ≈ 0.0445 |
| P(it reads "improvement" or "lower") | ≈ 0.089 |
| Expected "improvement" readings among the 38 comparisons | ≈ 1.7 |
| Expected "improvement" readings among the 9 R-B comparisons | ≈ 0.4 |
| P(at least one of 38 independent null comparisons reads "improvement") | ≈ 0.82 |
| P(at least one of the 9 R-B comparisons reads "improvement"), if independent | ≈ 0.34 |
| Upper bound for that probability without independence (9 × 0.0445) | ≈ 0.40 |

The fold differences are not independent (the fold-train sets overlap), the comparisons share references (T for the 9
IMB comparisons, A for the 15 TAB comparisons) and the Δₖ need not be normal; the true rates can be higher or lower.

## E36-9 Per-fold metrics

Per-fold ROC-AUC, Brier score and log loss of each run and model, and the mean of the Brier score and of the log loss (protocol §13; S35b-7), written by the fill script; every cell published by the Owner's decision at AG-3:

| Run | Model | Metric | Fold 0 | Fold 1 | Fold 2 | Fold 3 | Fold 4 | Mean |
|---|---|---|---|---|---|---|---|---|
| `step36-a-01` | `lr_woe` | roc_auc | 0.7601 | 0.7559 | 0.7591 | 0.7598 | 0.7572 | — |
| `step36-a-01` | `lr_woe` | brier | 0.0680 | 0.0683 | 0.0679 | 0.0680 | 0.0680 | 0.0680 |
| `step36-a-01` | `lr_woe` | log_loss | 0.2461 | 0.2475 | 0.2461 | 0.2462 | 0.2467 | 0.2465 |
| `step36-a-01` | `lr` | roc_auc | 0.7657 | 0.7617 | 0.7666 | 0.7636 | 0.7630 | — |
| `step36-a-01` | `lr` | brier | 0.0679 | 0.0677 | 0.0674 | 0.0677 | 0.0676 | 0.0677 |
| `step36-a-01` | `lr` | log_loss | 0.2456 | 0.2460 | 0.2443 | 0.2456 | 0.2453 | 0.2453 |
| `step36-a-01` | `rf` | roc_auc | 0.7540 | 0.7534 | 0.7524 | 0.7574 | 0.7529 | — |
| `step36-a-01` | `rf` | brier | 0.0685 | 0.0685 | 0.0685 | 0.0685 | 0.0685 | 0.0685 |
| `step36-a-01` | `rf` | log_loss | 0.2492 | 0.2493 | 0.2492 | 0.2487 | 0.2493 | 0.2491 |
| `step36-a-01` | `xgboost` | roc_auc | 0.7815 | 0.7816 | 0.7818 | 0.7812 | 0.7790 | — |
| `step36-a-01` | `xgboost` | brier | 0.0665 | 0.0665 | 0.0663 | 0.0664 | 0.0663 | 0.0664 |
| `step36-a-01` | `xgboost` | log_loss | 0.2394 | 0.2394 | 0.2388 | 0.2391 | 0.2395 | 0.2392 |
| `step36-a-01` | `lightgbm` | roc_auc | 0.7799 | 0.7789 | 0.7802 | 0.7806 | 0.7802 | — |
| `step36-a-01` | `lightgbm` | brier | 0.0666 | 0.0667 | 0.0664 | 0.0665 | 0.0663 | 0.0665 |
| `step36-a-01` | `lightgbm` | log_loss | 0.2398 | 0.2403 | 0.2393 | 0.2396 | 0.2392 | 0.2397 |
| `step36-b-01` | `lr_woe` | roc_auc | 0.7601 | 0.7557 | 0.7589 | 0.7600 | 0.7571 | — |
| `step36-b-01` | `lr_woe` | brier | 0.0680 | 0.0683 | 0.0679 | 0.0680 | 0.0680 | 0.0680 |
| `step36-b-01` | `lr_woe` | log_loss | 0.2461 | 0.2476 | 0.2461 | 0.2462 | 0.2467 | 0.2465 |
| `step36-b-01` | `lr` | roc_auc | 0.7656 | 0.7613 | 0.7665 | 0.7638 | 0.7631 | — |
| `step36-b-01` | `lr` | brier | 0.0679 | 0.0677 | 0.0674 | 0.0677 | 0.0676 | 0.0677 |
| `step36-b-01` | `lr` | log_loss | 0.2457 | 0.2461 | 0.2443 | 0.2455 | 0.2453 | 0.2454 |
| `step36-b-01` | `rf` | roc_auc | 0.7528 | 0.7528 | 0.7521 | 0.7567 | 0.7524 | — |
| `step36-b-01` | `rf` | brier | 0.0686 | 0.0686 | 0.0685 | 0.0685 | 0.0685 | 0.0685 |
| `step36-b-01` | `rf` | log_loss | 0.2495 | 0.2495 | 0.2494 | 0.2489 | 0.2494 | 0.2493 |
| `step36-b-01` | `xgboost` | roc_auc | 0.7811 | 0.7816 | 0.7830 | 0.7826 | 0.7797 | — |
| `step36-b-01` | `xgboost` | brier | 0.0665 | 0.0665 | 0.0662 | 0.0663 | 0.0663 | 0.0664 |
| `step36-b-01` | `xgboost` | log_loss | 0.2394 | 0.2393 | 0.2383 | 0.2387 | 0.2394 | 0.2390 |
| `step36-b-01` | `lightgbm` | roc_auc | 0.7795 | 0.7795 | 0.7817 | 0.7798 | 0.7803 | — |
| `step36-b-01` | `lightgbm` | brier | 0.0667 | 0.0667 | 0.0662 | 0.0665 | 0.0663 | 0.0665 |
| `step36-b-01` | `lightgbm` | log_loss | 0.2401 | 0.2400 | 0.2387 | 0.2396 | 0.2393 | 0.2396 |
| `step36-c-01` | `lr_woe` | roc_auc | 0.7649 | 0.7592 | 0.7625 | 0.7636 | 0.7599 | — |
| `step36-c-01` | `lr_woe` | brier | 0.0677 | 0.0680 | 0.0677 | 0.0677 | 0.0677 | 0.0678 |
| `step36-c-01` | `lr_woe` | log_loss | 0.2447 | 0.2464 | 0.2452 | 0.2450 | 0.2458 | 0.2454 |
| `step36-c-01` | `lr` | roc_auc | 0.7701 | 0.7653 | 0.7699 | 0.7677 | 0.7660 | — |
| `step36-c-01` | `lr` | brier | 0.0676 | 0.0675 | 0.0672 | 0.0675 | 0.0674 | 0.0674 |
| `step36-c-01` | `lr` | log_loss | 0.2444 | 0.2448 | 0.2436 | 0.2443 | 0.2443 | 0.2443 |
| `step36-c-01` | `rf` | roc_auc | 0.7566 | 0.7547 | 0.7559 | 0.7588 | 0.7551 | — |
| `step36-c-01` | `rf` | brier | 0.0683 | 0.0684 | 0.0683 | 0.0683 | 0.0683 | 0.0684 |
| `step36-c-01` | `rf` | log_loss | 0.2483 | 0.2487 | 0.2484 | 0.2480 | 0.2486 | 0.2484 |
| `step36-c-01` | `xgboost` | roc_auc | 0.7841 | 0.7844 | 0.7846 | 0.7846 | 0.7816 | — |
| `step36-c-01` | `xgboost` | brier | 0.0663 | 0.0663 | 0.0661 | 0.0662 | 0.0662 | 0.0662 |
| `step36-c-01` | `xgboost` | log_loss | 0.2383 | 0.2384 | 0.2379 | 0.2380 | 0.2388 | 0.2383 |
| `step36-c-01` | `lightgbm` | roc_auc | 0.7834 | 0.7823 | 0.7832 | 0.7819 | 0.7816 | — |
| `step36-c-01` | `lightgbm` | brier | 0.0663 | 0.0664 | 0.0661 | 0.0662 | 0.0662 | 0.0663 |
| `step36-c-01` | `lightgbm` | log_loss | 0.2386 | 0.2391 | 0.2383 | 0.2388 | 0.2388 | 0.2387 |
| `step36-x-01` | `lr_woe` | roc_auc | 0.7326 | 0.7219 | 0.7329 | 0.7334 | 0.7277 | — |
| `step36-x-01` | `lr_woe` | brier | 0.0692 | 0.0700 | 0.0695 | 0.0694 | 0.0695 | 0.0695 |
| `step36-x-01` | `lr_woe` | log_loss | 0.2531 | 0.2563 | 0.2536 | 0.2535 | 0.2544 | 0.2542 |
| `step36-x-01` | `lr` | roc_auc | 0.7351 | 0.7266 | 0.7410 | 0.7379 | 0.7316 | — |
| `step36-x-01` | `lr` | brier | 0.0694 | 0.0699 | 0.0692 | 0.0694 | 0.0695 | 0.0695 |
| `step36-x-01` | `lr` | log_loss | 0.2541 | 0.2559 | 0.2527 | 0.2535 | 0.2545 | 0.2542 |
| `step36-x-01` | `rf` | roc_auc | 0.7196 | 0.7139 | 0.7248 | 0.7280 | 0.7188 | — |
| `step36-x-01` | `rf` | brier | 0.0702 | 0.0704 | 0.0701 | 0.0700 | 0.0702 | 0.0702 |
| `step36-x-01` | `rf` | log_loss | 0.2577 | 0.2588 | 0.2570 | 0.2564 | 0.2580 | 0.2576 |
| `step36-x-01` | `xgboost` | roc_auc | 0.7588 | 0.7556 | 0.7605 | 0.7601 | 0.7558 | — |
| `step36-x-01` | `xgboost` | brier | 0.0678 | 0.0683 | 0.0678 | 0.0678 | 0.0679 | 0.0679 |
| `step36-x-01` | `xgboost` | log_loss | 0.2459 | 0.2476 | 0.2458 | 0.2458 | 0.2468 | 0.2464 |
| `step36-x-01` | `lightgbm` | roc_auc | 0.7578 | 0.7519 | 0.7600 | 0.7588 | 0.7537 | — |
| `step36-x-01` | `lightgbm` | brier | 0.0679 | 0.0683 | 0.0679 | 0.0679 | 0.0680 | 0.0680 |
| `step36-x-01` | `lightgbm` | log_loss | 0.2464 | 0.2482 | 0.2461 | 0.2462 | 0.2473 | 0.2468 |

## E36-10 Times and memory

Omitted (Q3 (a)).

## E36-11 Controls

- Storage check: `empty` after scoring, for each run; before scoring as the `-01` reports print it.
- Identifier, split-file, feature-table and feature-identifier checks: `equal` for each run.
- Seal checks S-1 to S-3 by the Owner before block CHAIN (OD356-16); at closure: recorded in the closure record (the journal entry and the AG-4 row, record-only commit).
- `access_scan` on the new code of Pha 1: `access_scan: violations in the new files: none`, as STEP 3.4 cited it (S35b-8).
- Closure statement, in the words of contract §G: recorded in the closure record (the journal entry and the AG-4 row, record-only commit).

## E36-12 Limitations

- L-2 The RF T comes from a budget-limited study, carried from STEP 3.4.
- L-4 Tuned-CV optimism: T's parameters were selected on D, which favours D in the EXT and TAB comparisons.
- L-5 The limitation of OD-P3-128, carried into these runs, for the case accepted by OD-P3-159.
- L-9 The readings are associations within this design, not a cause.
- L-10 OBSERVATIONS of the reviews S356-c, S356-p and S356-b sent to the limitations by the Owner, in three groups, each code once in its group (OD356-24):
  - L-10a, limits of the tests: S356c-11, S356c-12, S356c-13, S356c-14 and S356c-27.
  - L-10b, code and operation, not touching the results: S356c-15, S356c-16, S356c-17, S356c-18, S356c-24, S356c-25, S356c-26, S356c-28, S356p-8, S356p-10 and S356p-13.
  - L-10c, of the output review S356-b and its two re-checks, the codes of STEP 3.6: S36b-10, S35b-11 / S36b-13, S35b-12 / S36b-14, S35b-13 / S36b-15, S35b-17 / S36b-19, S35b-18 / S36b-21, S35b-19 / S36b-22, S35b-21 / S36b-25, S35b-22 / S36b-26, S35b-23 / S36b-27, S36b-24 and S35b-24 / S36b-28; and, of the reviews of Pha 2, S356c-19, S356p-7, S356p-9, S356p-11, S356p-12, S356p-14, S356p-17, S356p-18 and S356p-19.
  - The review records: `pha2-review-s356c-record-draft-04.md` (SHA-256 `01741371c01ffb462f5ec1b380cc853c6212518ce1dbb766559b19125585a573`), `pha2-review-s356p-record-draft-04.md` (SHA-256 `73148b0fe5d5a9ad9f709e98033ca880baea2b4d69061f140cd42030b66a1602`), `s356b-review-report-draft-01.md` (SHA-256 `17bba08ef5f1398e2cd9588735d7b63c5897ec60d1910e5cac790f7aa4688e64`), `s356b-recheck1-report-draft-01.md` (SHA-256 `1f508d9b6d3bd5d636938803299eaeb006d3babced3014a8df5120581ff32910`) and `s356b-recheck2-report-draft-01.md` (SHA-256 `c1bd3f7deaf418ec3a3427666560297eef88bca21da2f9142f0021ea3cc0263c`).

## E36-13 File list

| File | SHA-256 |
|---|---|
| `ablation-evidence.md` | not given here: a file cannot hold its own SHA-256; recorded in OD356-31 of the shared contract, record-only commit |
| `configuration-run-report-a-01.md` | `260abfca8af6e08a5ab1859c6a9c3c2ced5964e53bbdd61fd37c041c37f4375a` |
| `configuration-run-report-b-01.md` | `db2777075d6a57f5eef8e6eee96fd6284d7117213c01b583573392fe4ff4231b` |
| `configuration-run-report-c-01.md` | `50af5e64e7d3c5f3ce6e42dbd1fffdd6d3c37266e4d963146b8330895446ede1` |
| `configuration-run-report-x-01.md` | `3afdffd6d17bb1d549ef7b197079ecf018b144a5498032bb2ce67eebf06ce686` |
| `configuration-run-report-a-02.md` | `b85d6f869b31eb15a853f44860f195259e26da29abef46d180e6d3992c352126` |
| `configuration-run-report-b-02.md` | `0271b08a1b42749c6387f4b9943a5f2aa468450e4d56c0b1d73be53cbcd662e7` |
| `configuration-run-report-c-02.md` | `dde1bc16649dfd4c3bb81f76d1b9fbfdb1b8245b42dab0cec619f5497f70bbcb` |
| `configuration-run-report-x-02.md` | `ff1fab53b90d7fbdb0eb90922151d40919a01cd76eb09f4fced7461f860de388` |
| `step-summary-3-6-01.md` | `dc27e916796a16f09b5eb046caf900444f13aab108e8514484abaacf6f6a006b` |

The reports enter the folder unchanged (Pha 4 Q6 (a), OD356-21), after the Owner's check of them before the copy (the Owner's decision of 16:39 on 2026-11-13).
