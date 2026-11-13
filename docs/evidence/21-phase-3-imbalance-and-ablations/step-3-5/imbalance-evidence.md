# Evidence 21, STEP 3.5: imbalance variants

## E35-1 Scope

STEP 3.5 runs the configurations US, OS and CW against T of STEP 3.4, at T's parameters from the study run `step34-study-01`, under protocol version 10 (file SHA-256 `93444278df877fabd00dace0ddb6ec86e70fae05d3afaefa0ba796dc2596ea07`). OS and US run on the two boosters, `xgboost` and `lightgbm`; CW on the five models. Every run was launched in one chain of seven fits at the code commit `6c194b5b5389564bca4ae1227751ae4238051e92`.

## E35-2 Approvals

| Item | State |
|---|---|
| Token rows | OD-P3-161 (US), OD-P3-162 (OS), OD-P3-163 (CW), committed at `6c194b5b5389564bca4ae1227751ae4238051e92` (OD356-17) |
| G-R | granted when the Owner ran block CHAIN, at about 20:40 or 20:41 on 2026-11-12 |
| M10 | PASS, by R-C1 |
| M11 | PASS, by S35, R-C35 and R-S35 |
| G-35 | granted by the Owner at 23:44 on 2026-11-12 |
| M13 | PASS at 14:11 on 2026-11-13: the review S356-b complete, no MATERIAL or rule-4 finding open |
| AG-3 | granted by the Owner at 15:30 on 2026-11-13: M10, M11 and M12 PASS, M13 PASS, the report and its two evidence folders (OD356-28) |

## E35-3 Runs

| Run | Launch | Scoring | Manifest SHA-256 |
|---|---|---|---|
| `step35-us-01` | block CHAIN, copy `07-6c194b5b5389`: completed; launcher exit 0 | block S35, copy 08: SCORED; scorer exit 0 | `66f1eab513434e6c369cbe55c5452eaa340e91f5cc33519189813bb1b91d2f70` |
| `step35-os-01` | as above | as above | `45c3741b952630027baf768cb593c300a675de89a6e0070a3e8853dc051392f3` |
| `step35-cw-01` | as above | as above | `925f1ceb9f0ffc78b30ac50d46c4f8fe0b2b170846f267934e59d77cec694fec` |

Every block exit 0. The reports before scoring (`-01`) show each model `not scored`; the reports after scoring (`-02`) show each model `scored`.

## E35-4 Status of every configuration and model

| Configuration | `run_id` | Token row | Models | Run status | Re-run | Scored | `dec060_status` | Source |
|---|---|---|---|---|---|---|---|---|
| US | `step35-us-01` | OD-P3-161 | `xgboost`, `lightgbm` | completed; manifest final; stop reasons none | WITHIN-TOLERANCE | 2 of 2 | not-flagged for every model | `configuration-run-report-us-02.md` |
| OS | `step35-os-01` | OD-P3-162 | `xgboost`, `lightgbm` | completed; manifest final; stop reasons none | WITHIN-TOLERANCE | 2 of 2 | not-flagged for every model | `configuration-run-report-os-02.md` |
| CW | `step35-cw-01` | OD-P3-163 | `lr_woe`, `lr`, `rf`, `xgboost`, `lightgbm` | completed; manifest final; stop reasons none | not applicable | 5 of 5 | not-flagged for every model | `configuration-run-report-cw-02.md` |

No run was BLOCKED and the chain reached every run. Sources per row: the `-02` report of the run.

## E35-5 Reproducibility: the OS and US re-runs

In the OS run and in the US run, LightGBM on fold 0 was fitted a second time right after its reference fold-job, and the launcher compared the two prediction vectors in memory under protocol §17.5 at the tolerance of slot S8 (protocol §17.3), named here by that rule and not by its value. Outcome in both runs: `WITHIN-TOLERANCE`. The scorer refuses an OS or US run whose manifest does not record that outcome. This is a STEP 3.5 design check, not a conclusion about the five model families. `WITHIN-TOLERANCE` covers both an exact repeat and a difference within the tolerance; the run records no difference value.

## E35-6 Weights and sampling records

| Run | Models | Folds | Partition named by each record |
|---|---|---|---|
| `step35-us-01` | `xgboost`, `lightgbm` | 0 to 4 | inner fit: inner-fit part; refit: outer fold-train |
| `step35-os-01` | `xgboost`, `lightgbm` | 0 to 4 | inner fit: inner-fit part; refit: outer fold-train |
| `step35-cw-01` | the five models | 0 to 4 | every fit: outer fold-train |

No record names the outer validation or the inner validation. No weight, row hash or count is shown. The rule: protocol §8.

## E35-7 Scoring

Every model of the three runs `scored`, `dec060_status` not-flagged (E35-4). SHA-256 of each scores file, computed and written by the fill script that the Owner ran once at Pha 5:

| Run | Model | `scores.json` SHA-256 |
|---|---|---|
| `step35-us-01` | `xgboost` | `ebd8dd5f6ab296eabaa8995f9cb5c9db85aaa1343aadb690f0021e1e7175c88f` |
| `step35-us-01` | `lightgbm` | `5905855cab6e0fcd614422b65729d2a63d7d049cde5f1d87e1eb68e5a1b77f69` |
| `step35-os-01` | `xgboost` | `cf7bca15fd34e8e87a8ee61c7edcd44f10383b082176ba7bffbf658bad40720c` |
| `step35-os-01` | `lightgbm` | `dc01a3e9c3bb2b86f87dd472ced4aa2272f1017a45bbc68eba9e15280e3327c9` |
| `step35-cw-01` | `lr_woe` | `cb7f3bde917fa0459226de1c9cb5e143d492b4b02ae87fc432fe3e38020bb364` |
| `step35-cw-01` | `lr` | `6678e5baeb3e6c43d975498631fc7e50677c8e1e51bc17390c63b16fc6686ee1` |
| `step35-cw-01` | `rf` | `4fefc395efdc306f5c121e7c90baefdc76ee7a5a2fb82de3da251ad2a3f0eddc` |
| `step35-cw-01` | `xgboost` | `63d8c781e8adbe63b9c67922262a47dcb2dd8221240178acbf0e357397d1ae7d` |
| `step35-cw-01` | `lightgbm` | `1482ec32fa5be37b314550d633e83915aa649af329f053d80b31eda81e350795` |

## E35-8 Comparisons CMP-06 to CMP-14, TB1 and R-B

The rule of protocol §14: Δₖ the AUC of the new configuration minus that of the reference on fold k; Δ̄ their mean; SD_B the sample SD of the five Δₖ; SD_A the sample SD of the reference's five fold AUCs; "improvement" when Δ̄ > SD_B, strictly. The readings are printed by the report tool; the values are written by the fill script.

| Comparison | Model | New | Reference | Δ fold 0 | Δ fold 1 | Δ fold 2 | Δ fold 3 | Δ fold 4 | Δ̄ | SD_B | SD_A | Reading |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| CMP-06 | `lr_woe` | CW | T | 0.0001 | 0.0002 | 0.0000 | -0.0002 | 0.0003 | 0.0001 | 0.0002 | 0.0025 | no difference shown |
| CMP-07 | `lr` | CW | T | 0.0005 | 0.0006 | 0.0003 | -0.0002 | 0.0002 | 0.0003 | 0.0003 | 0.0021 | no difference shown |
| CMP-08 | `rf` | CW | T | 0.0040 | 0.0051 | 0.0049 | 0.0041 | 0.0048 | 0.0046 | 0.0005 | 0.0021 | improvement |
| CMP-09 | `xgboost` | CW | T | -0.0003 | -0.0015 | -0.0002 | 0.0014 | 0.0000 | -0.0001 | 0.0011 | 0.0008 | no difference shown |
| CMP-10 | `xgboost` | OS | T | -0.0019 | -0.0032 | -0.0019 | -0.0022 | -0.0006 | -0.0019 | 0.0009 | 0.0008 | lower |
| CMP-11 | `xgboost` | US | T | -0.0008 | -0.0013 | -0.0016 | -0.0013 | -0.0012 | -0.0012 | 0.0003 | 0.0008 | lower |
| CMP-12 | `lightgbm` | CW | T | 0.0018 | 0.0001 | 0.0013 | 0.0005 | 0.0011 | 0.0009 | 0.0007 | 0.0003 | improvement |
| CMP-13 | `lightgbm` | OS | T | 0.0012 | -0.0022 | -0.0002 | -0.0005 | -0.0001 | -0.0004 | 0.0012 | 0.0003 | no difference shown |
| CMP-14 | `lightgbm` | US | T | -0.0014 | -0.0007 | -0.0011 | -0.0012 | -0.0010 | -0.0011 | 0.0003 | 0.0003 | lower |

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

TB1 and R-B, per model: `lightgbm` TB1 CW, R-B one alternative kept, CW; `lr` TB1 keep T, R-B baseline T kept; `lr_woe` TB1 keep T, R-B baseline T kept; `rf` TB1 CW, R-B one alternative kept, CW; `xgboost` TB1 keep T, R-B baseline T kept. TB1 takes its quantities from CMP-06 to CMP-14; it has no keyed cell of its own. Every reading is a tuned-CV reading, optimistic and descriptive.

## E35-9 Per-fold metrics

Per-fold ROC-AUC, Brier score and log loss of each run and model, and the mean of the Brier score and of the log loss (protocol §13; S35b-7), written by the fill script; every cell published by the Owner's decision at AG-3:

| Run | Model | Metric | Fold 0 | Fold 1 | Fold 2 | Fold 3 | Fold 4 | Mean |
|---|---|---|---|---|---|---|---|---|
| `step35-us-01` | `xgboost` | roc_auc | 0.7838 | 0.7827 | 0.7825 | 0.7830 | 0.7814 | — |
| `step35-us-01` | `xgboost` | brier | 0.0803 | 0.0810 | 0.0799 | 0.0796 | 0.0804 | 0.0802 |
| `step35-us-01` | `xgboost` | log_loss | 0.2837 | 0.2850 | 0.2839 | 0.2814 | 0.2841 | 0.2836 |
| `step35-us-01` | `lightgbm` | roc_auc | 0.7811 | 0.7814 | 0.7812 | 0.7808 | 0.7808 | — |
| `step35-us-01` | `lightgbm` | brier | 0.0802 | 0.0809 | 0.0804 | 0.0795 | 0.0802 | 0.0802 |
| `step35-us-01` | `lightgbm` | log_loss | 0.2842 | 0.2846 | 0.2832 | 0.2820 | 0.2835 | 0.2835 |
| `step35-os-01` | `xgboost` | roc_auc | 0.7827 | 0.7808 | 0.7822 | 0.7821 | 0.7821 | — |
| `step35-os-01` | `xgboost` | brier | 0.0781 | 0.0787 | 0.0779 | 0.0776 | 0.0772 | 0.0779 |
| `step35-os-01` | `xgboost` | log_loss | 0.2776 | 0.2792 | 0.2771 | 0.2771 | 0.2750 | 0.2772 |
| `step35-os-01` | `lightgbm` | roc_auc | 0.7837 | 0.7799 | 0.7820 | 0.7815 | 0.7817 | — |
| `step35-os-01` | `lightgbm` | brier | 0.0778 | 0.0776 | 0.0773 | 0.0770 | 0.0764 | 0.0772 |
| `step35-os-01` | `lightgbm` | log_loss | 0.2770 | 0.2751 | 0.2751 | 0.2746 | 0.2720 | 0.2748 |
| `step35-cw-01` | `lr_woe` | roc_auc | 0.7650 | 0.7592 | 0.7621 | 0.7634 | 0.7601 | — |
| `step35-cw-01` | `lr_woe` | brier | 0.0823 | 0.0831 | 0.0822 | 0.0820 | 0.0824 | 0.0824 |
| `step35-cw-01` | `lr_woe` | log_loss | 0.2921 | 0.2939 | 0.2921 | 0.2910 | 0.2925 | 0.2923 |
| `step35-cw-01` | `lr` | roc_auc | 0.7704 | 0.7658 | 0.7700 | 0.7677 | 0.7664 | — |
| `step35-cw-01` | `lr` | brier | 0.0820 | 0.0825 | 0.0817 | 0.0816 | 0.0817 | 0.0819 |
| `step35-cw-01` | `lr` | log_loss | 0.2916 | 0.2918 | 0.2905 | 0.2897 | 0.2902 | 0.2908 |
| `step35-cw-01` | `rf` | roc_auc | 0.7606 | 0.7597 | 0.7602 | 0.7641 | 0.7608 | — |
| `step35-cw-01` | `rf` | brier | 0.0783 | 0.0783 | 0.0782 | 0.0778 | 0.0780 | 0.0781 |
| `step35-cw-01` | `rf` | log_loss | 0.2889 | 0.2889 | 0.2888 | 0.2874 | 0.2883 | 0.2885 |
| `step35-cw-01` | `xgboost` | roc_auc | 0.7844 | 0.7824 | 0.7839 | 0.7857 | 0.7827 | — |
| `step35-cw-01` | `xgboost` | brier | 0.0784 | 0.0789 | 0.0783 | 0.0775 | 0.0782 | 0.0783 |
| `step35-cw-01` | `xgboost` | log_loss | 0.2784 | 0.2800 | 0.2784 | 0.2753 | 0.2780 | 0.2780 |
| `step35-cw-01` | `lightgbm` | roc_auc | 0.7843 | 0.7822 | 0.7835 | 0.7825 | 0.7829 | — |
| `step35-cw-01` | `lightgbm` | brier | 0.0782 | 0.0782 | 0.0782 | 0.0775 | 0.0769 | 0.0778 |
| `step35-cw-01` | `lightgbm` | log_loss | 0.2774 | 0.2768 | 0.2780 | 0.2759 | 0.2731 | 0.2762 |

## E35-10 Times and memory

Omitted (Q3 (a)).

## E35-11 Controls

- Storage check: `empty` before scoring and after scoring, for each run.
- Identifier, split-file, feature-table and feature-identifier checks: `equal` for each run.
- Token checks: each report names its approval code and the study run `step34-study-01`.
- Seal checks S-1 to S-3 by the Owner before block CHAIN: S-1 exit 0, S-2 one commit, S-3 no unlock and no event (OD356-16); at closure: recorded in the closure record (the journal entry and the AG-4 row, record-only commit).
- `access_scan` on the new code of Pha 1: `access_scan: violations in the new files: none`, as STEP 3.4 cited it (S35b-8).
- Closure statement, in the words of contract §G: recorded in the closure record (the journal entry and the AG-4 row, record-only commit).

## E35-12 Limitations

From the shared contract:
- L-1 CW, OS and US run at T's parameters, tuned for D; no retuning for a weighting.
- L-2 The RF T comes from a budget-limited study, carried from STEP 3.4.
- L-3 One re-run fold, LightGBM only.
- L-4 Tuned-CV optimism: T was chosen on the same five folds that these comparisons use.
- L-5 The limitation of OD-P3-128, carried into these runs, for the case accepted by OD-P3-159.
- L-6 The LightGBM leaf constraint, whose estimate moves with the class weights under CW.
From the records:
- L-7 The outcome word `WITHIN-TOLERANCE` does not tell an exact repeat from a difference within the tolerance; this evidence reads no prediction hash (E35-5).
- L-8 The check of test (2) of contract §A item 1.11 for undersampling was changed after a failing result, by the Owner's decision on the FAIL (OD356-6); a recorded deviation.
- L-10 OBSERVATIONS of the reviews S356-c, S356-p and S356-b sent to the limitations by the Owner, in three groups, each code once in its group (OD356-24):
  - L-10a, limits of the tests: S356c-11, S356c-12, S356c-13, S356c-14 and S356c-27.
  - L-10b, code and operation, not touching the results: S356c-15, S356c-16, S356c-17, S356c-18, S356c-24, S356c-25, S356c-26, S356c-28, S356p-8, S356p-10 and S356p-13.
  - L-10c, of the output review S356-b and its two re-checks, the codes of STEP 3.5: S35b-10, S35b-11 / S36b-13, S35b-12 / S36b-14, S35b-13 / S36b-15, S35b-17 / S36b-19, S35b-18 / S36b-21, S35b-19 / S36b-22, S35b-21 / S36b-25, S35b-22 / S36b-26, S35b-23 / S36b-27 and S35b-24 / S36b-28; and, of the reviews of Pha 2, S356c-19, S356p-7, S356p-9, S356p-11, S356p-12, S356p-14, S356p-17, S356p-18 and S356p-19.
  - The review records: `pha2-review-s356c-record-draft-04.md` (SHA-256 `01741371c01ffb462f5ec1b380cc853c6212518ce1dbb766559b19125585a573`), `pha2-review-s356p-record-draft-04.md` (SHA-256 `73148b0fe5d5a9ad9f709e98033ca880baea2b4d69061f140cd42030b66a1602`), `s356b-review-report-draft-01.md` (SHA-256 `17bba08ef5f1398e2cd9588735d7b63c5897ec60d1910e5cac790f7aa4688e64`), `s356b-recheck1-report-draft-01.md` (SHA-256 `1f508d9b6d3bd5d636938803299eaeb006d3babced3014a8df5120581ff32910`) and `s356b-recheck2-report-draft-01.md` (SHA-256 `c1bd3f7deaf418ec3a3427666560297eef88bca21da2f9142f0021ea3cc0263c`).

## E35-13 File list

| File | SHA-256 |
|---|---|
| `imbalance-evidence.md` | not given here: a file cannot hold its own SHA-256; recorded in OD356-31 of the shared contract, record-only commit |
| `configuration-run-report-us-01.md` | `22f51ace4914ab5d0a253ea161a11a1d5a7885ede4a9b2de091c549f35a142a9` |
| `configuration-run-report-os-01.md` | `709fced72b1e2b663b94cdb90740b267ed04f8fa1984a62958c572786082fea7` |
| `configuration-run-report-cw-01.md` | `86e9d8d7e2461d557aeb3ec3cf8c18a04a4be441070638fa19303072ee2fbe66` |
| `configuration-run-report-us-02.md` | `ed5697d725d32d41fe62f29466e012e59f0498f4220351cde16117b3699486f9` |
| `configuration-run-report-os-02.md` | `cd3abbdb3cdc81977084fa59a404a86e5a54c8ca4e6ee4bc4a33fd7f24568de3` |
| `configuration-run-report-cw-02.md` | `d59672f5d160046db796e9f77bfdeb0d564083bd3b7fc0d6406e32f05a365d58` |
| `step-summary-3-5-01.md` | `85a516149c4a6e8ceafe55309fa3741df177bd1842e1adda5f9fb246be5c495b` |

The reports enter the folder unchanged (Pha 4 Q6 (a), OD356-21), after the Owner's check of them before the copy (the Owner's decision of 16:39 on 2026-11-13).
