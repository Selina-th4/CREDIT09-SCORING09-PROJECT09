# Evidence 20: STEP 3.4 tuning

Files of the folder `docs/evidence/20-phase-3-tuning/`, as the Owner decided at AG-3:

| File | Content |
|---|---|
| `tuning-evidence.md` | this text, from E-1 to E-13 |
| `best_params.json` | the Owner's copy of the file of `step34-study-01` (already in the folder, untracked) |
| `study-report-01.md` | R-1, the report of the study launch, unchanged |
| `tuned-main-report-01.md` | R-2, the report of the tuned main run before scoring, unchanged |
| `tuned-main-report-02.md` | R-3, the report of the tuned main run after scoring, unchanged |

The three reports and `tuning-evidence.md` are written into the folder at the docs commit of Pha 5; `best_params.json` is there already.

---

## E-1 Scope

STEP 3.4 tunes configuration D for the five models `lr_woe`, `lr`, `rf`, `xgboost` and `lightgbm` under protocol version 9 (file SHA-256 `2bb36f4385d213b1e8f08fb587d25b1def51f9f2c1db2c3ebcaf9561c57e0c50`, R-1). The study run `step34-study-01` ran at `96b882e2dc8fdb214a400085a1d741ecee8ba2be`, the commit of its token row OD-P3-149; the tuned main run `step34-tmain-01` and the scorer's command on it ran at `894b491228801028a5664380461809a9d78ef02f`, the commit of OD-P3-150 (R-2, R-3). Each launch block requires HEAD to be the commit of its token row and the code at that commit to equal the merged code, by M8 on a new copy (E-3).

## E-2 Approvals

| Item | State |
|---|---|
| Study token row OD-P3-149 | approved at 02:40 on 2026-11-10; committed at `96b882e2dc8fdb214a400085a1d741ecee8ba2be` |
| G-R | granted at 02:48 on 2026-11-10 |
| M10 | PASS at 07:41 on 2026-11-10 |
| G-s | granted at 07:41 on 2026-11-10, for the five models, whose T is FINAL |
| T token row OD-P3-150 | approved at 07:54 on 2026-11-10; committed at `894b491228801028a5664380461809a9d78ef02f` |
| M11 | PASS, in force from 09:11 on 2026-11-10 |
| M12 | PASS at 11:16 on 2026-11-10 |
| AG-3 | granted at 11:16 on 2026-11-10 |

OD-P3-149 binds its launch by its approval code; R-1 shows that the one run that consumed it is `step34-study-01`.

## E-3 Runs

| Launch | Run | Code commit | Run manifest SHA-256 | Result |
|---|---|---|---|---|
| 1, study | `step34-study-01` | `96b882e2dc8fdb214a400085a1d741ecee8ba2be` | `463ac627ef37ee9aa9d14c7405caf7087df951c7f94837b0209296cf22c63bb1` | completed; launcher exit 0; block exit 0 |
| 2, tuned main run | `step34-tmain-01` | `894b491228801028a5664380461809a9d78ef02f` | `85a61a0eaa95ffc713d7338ba20914bcffcc388a96a1568e50cb37c55dc11da3` | completed; launcher exit 0; block exit 0 |
| 3, scorer's command on T | `step34-tmain-01` | `894b491228801028a5664380461809a9d78ef02f` | the manifest of launch 2, unchanged | `SCORED`; launcher exit 0; block exit 0 |

Before each launch, the block checked M1, the two ancestor commits, the committed state of the plan, the protocol, `src` and `tests`, and M8 on a new copy of `src` and `tests`; for launches 1 and 2 also the evidence-09 file. The lines printed were kept verbatim for launch 3 only; for launches 1 and 2, launcher exit 0 and block exit 0 show that every check passed, since each check ends the block with exit 2. Copy folders of the M8 check, read by the Owner with `ls`: launch 1 `05-96b882e2dc8f`, launch 2 `06-894b49122880`, launch 3 `07-894b49122880` (OD34-37).

Reports of the report tool, each ending with the line that no metric value appears in it:

| Report | File | SHA-256 |
|---|---|---|
| R-1, study | `study-report-01.md` | `ad66cd407e6248e6f1720924c805efeb71e93e5d60bc857e1051dc25e520342f` |
| R-2, tuned main run before scoring | `tuned-main-report-01.md` | `9ffad3e9099c862694fb8648dd5f9044361d86007bbb7ff4c70ba98733721b9d` |
| R-3, tuned main run after scoring | `tuned-main-report-02.md` | `fcd4cdb9ae992a22ee495905dee5fe6731c1dc0e144159ce2e88d6afcba13090` |

The three reports enter the evidence folder under their names, by the Owner's decision at AG-3.

## E-4 Study outcome per model

| Model | `study_status` | `t_status` | `dec060_status` of the trial selected as T (R-1) | Trials started | Trials complete | Trials opened after the window |
|---|---|---|---|---|---|---|
| `lr_woe` | complete | FINAL | not-flagged | 20 | 20 | 0 |
| `lr` | complete | FINAL | not-flagged | 16 | 16 | 0 |
| `rf` | budget-limited | FINAL | not-flagged | 5 | 5 | 0 |
| `xgboost` | complete | FINAL | not-flagged | 7 | 7 | 0 |
| `lightgbm` | complete | FINAL | not-flagged | 6 | 6 | 0 |

Sources: R-1 lines 19 to 23, words and integers printed by the report tool, not measurements; the last column shows the window clause of M10 (contract line 249). The DEC-060 status of the scored T is in E-7. R-1, R-2 and R-3 each print one UD-63 line, the case accepted by OD-P3-148, and no line of a fold-job BLOCKED.

## E-5 Tuned parameters

`best_params.json` of `step34-study-01`, copied whole by the Owner in the Owner's terminal (contract §A item 6): SHA-256 `07f25b5281071a1f36ea3fb654148de8e0314d47bda3e345847c3eadc93f5b53`, equal to the source, and found in the study run manifest; M11 part 16 showed the digest of the source file equal to the manifest entry of `best_params.json`. The file holds no ROC-AUC or other metric value, no row count and no class count. The parameters are not repeated here; S34-b checks the copy by that SHA-256 and by the schema of protocol §21.6, without reading it.

## E-6 Reproducibility: T against the best trial

| Model | Comparison (R-2) |
|---|---|
| `lr_woe` | WITHIN-TOLERANCE |
| `lr` | WITHIN-TOLERANCE |
| `rf` | WITHIN-TOLERANCE |
| `xgboost` | WITHIN-TOLERANCE |
| `lightgbm` | WITHIN-TOLERANCE |

The comparison was made before the scoring, with the tolerance of slot S8 under protocol §17.5, named here by that rule and not by its value.

## E-7 Scoring of T

All five models `scored`. SHA-256 of each scores file of `step34-tmain-01`, computed by the Owner in the Owner's terminal:

| Model | `scores.json` SHA-256 | `dec060_status` of T after scoring (R-3) |
|---|---|---|
| `lr_woe` | `9b19977d945e2ee7818de4c642dbdbaa9ac88c6c676324b4f56b5f29304e9761` | not-flagged |
| `lr` | `d8eb3258375b4e9e3331068e4b49c1f5ce8af7ae10bafd8fa8e42425cb8b0ee2` | not-flagged |
| `rf` | `cbc623c87bad49ace6120dbacc8d4d9a48609f5ae66735041509cedc54731477` | not-flagged |
| `xgboost` | `21092f30debe26024e026f93cd2c19010e1f2b906745f1f9238c9a82ab6723e8` | not-flagged |
| `lightgbm` | `c915943458191bac0fd36ed8711750bd46ad66c8b18eede555698dd869ec7b1c` | not-flagged |

The record of the DEC-060 status of T is the scores file of each model, read by the report tool; the run manifest, complete before scoring, does not hold it (OD34-36).

## E-8 Per-fold ROC-AUC of T

Not published in the evidence of STEP 3.4, by the Owner's decision at AG-3: the per-fold ROC-AUC of T stays in the scores file of each model, named here only by its SHA-256 (E-7), and is published at the later step that compares the models.

## E-9 Per-fold Brier score and log loss of T

Not published in the evidence of STEP 3.4, for the same reason and by the same decision.

## E-10 Times and memory

Omitted (Q5 (a)).

## E-11 Controls

- Storage check: empty for the study launch and for the tuned main run before scoring (R-2 line 6); after the scorer's command, the report tool checked the directory as it stood when R-3 was written, empty; the scorer makes no storage check of its own (S34b-2).
- Seal checks S-1 to S-3 by the Owner before the study launch: exit 0; at closure: recorded in the closure record of the STEP (record-only commit).
- Identifier, split-file, feature-table and feature-identifier checks, in the parent before any fold-job: each `equal`, for the study launch (R-1 lines 7 to 10) and for the tuned main run (R-2 lines 7 to 10). They show the identifier check and the two pins. The membership and Development form checks, the check of the evidence-09 file, and the SHA-256 checks of the configuration file and of the accepted-case list print no line; each stops the launch before its run directory and manifest exist, so a final manifest with the four `equal` lines implies that each passed. This is an inference from the code, as the review S34-b reads it (S34b-2), not a shown result.
- `access_scan` on the new files of the branch, on copy `03-4b7c116ecf8b`: none.
- Closure statement, limited to the words of contract §G: recorded in the closure record of the STEP (record-only commit).

## E-12 Limitations

Recorded in advance in protocol §19.12:
- L-1 With `n_startup_trials=10`, every trial of the RF, XGBoost and LightGBM studies is a random start-up draw.
- L-2 One RF trial near its pilot corner can take longer than W_m, so the RF study may end by its window with fewer complete trials than n_m ("budget-limited"); the number of RF trials started, and with it T, depends on the elapsed time, and a repeat of the study may start a different number.
- L-3 A trial of XGBoost or LightGBM can take longer than the pilot-job maximum, so the window can end those studies too.

Observed in this STEP:
- L-4 RF budget-limited in `step34-study-01`, within the limit recorded in advance; no re-run, no wider window.

Recorded in the contract (lines 189 to 198):
- L-5 A DEC-060 flag on a trial does not end the launch and is reported at G-s; the T of a model is HELD only when its best complete trial is flagged.
- L-6 The out-of-fold file is kept for each complete trial only, harmless because only a complete trial can be T.
- L-7 The limitation of OD-P3-128, carried into T.
- L-8 "Halted" ends at the last fold-job; a kill between it and the run-end record falls under none of the three names, protocol §11.1 item 4 still refusing that run.
- L-9 Any scorer command that ends BLOCKED ends the scoring of that T run; whether a refused second scoring counts as ending BLOCKED is not stated.
- L-10 Whether a launch refused before its manifest is written loses its token is not stated.

Recorded by the Owner at 01:55 on 2026-11-10:
- L-11 From the code review of Pha 2 (S34c-13 and S34c-14, OBSERVATIONS of `s34c-recheck1-report-draft-01.md`, SHA-256 `0eaa53e60560365811beca4ce528a989174cb583ae2d3b1b34bc7d8a4e6cd729`), recorded as limitations by the Owner at 01:55 on 2026-11-10: a launch ended at a study with no complete trial reports the later studies only by their absence; the storage check after scoring allows a scores file for any of the five models, not only those of the run; and the test of the studies not run checks their two entries, not that there are five entries.
- L-12 `WITHIN-TOLERANCE` covers both an exact match and a difference no larger than the tolerance, and the run records no difference value, so neither this evidence nor the thesis can say that T repeated its best trial exactly (S34b-9).

Not limitations of the STEP: S34c-11, S34c-12, S34p-11 and S34p-12 of the code and proof reviews of Pha 2 have their destinations in the drafts, as OD34-15 records (S34b-12).

## E-13 File list

| File | SHA-256 |
|---|---|
| `tuning-evidence.md` | in the OD34 row of the docs commit and in the journal, since a file cannot hold its own SHA-256 |
| `best_params.json` | `07f25b5281071a1f36ea3fb654148de8e0314d47bda3e345847c3eadc93f5b53` |
| `study-report-01.md` | `ad66cd407e6248e6f1720924c805efeb71e93e5d60bc857e1051dc25e520342f` |
| `tuned-main-report-01.md` | `9ffad3e9099c862694fb8648dd5f9044361d86007bbb7ff4c70ba98733721b9d` |
| `tuned-main-report-02.md` | `fcd4cdb9ae992a22ee495905dee5fe6731c1dc0e144159ce2e88d6afcba13090` |
