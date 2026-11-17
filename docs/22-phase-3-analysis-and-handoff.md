# PHASE 3, STEP 3.7 and STEP 3.8: Analysis and handoff to PHASE 4

STEP 3.7 and STEP 3.8 run under one shared contract and protocol version 11, with the internal gate G-37 between them. STEP 3.7 fits nothing: two commands launched by the Owner read the committed results of STEP 3.3 to STEP 3.6. Evidence: `docs/evidence/22-phase-3-analysis-and-handoff/step-3-7/`.

## STEP 3.7: analysis

### D37-1 Purpose

STEP 3.7 states what the cross-validation evidence says, with uncertainty only by the registered rule: the comparisons of T against U and of the models of T against LR + WOE, the rankings and fold stability of every configuration, and the stability of the feature-importance ranks of T and X across the five folds.

### D37-2 Method

- The comparison command for STEP 3.7 computes CMP-01 to CMP-05 (TUNE, T against U) and CMP-35 to CMP-38 (XMOD, each model of T against LR + WOE of T) by the rule of protocol §14, and the rankings and fold stability of protocol §20 within each of U, T, CW, OS, US, X, A, B and C.
- The UD-58 analysis command computes, for each model of T and of X, the ten pairwise Spearman coefficients of the importance ranks between the five outer folds, from the existing artifacts A1, A2 and the per-fold records, with no fit (protocol §20, §21.5).
- Neither command has an approval token: each has one completed run recorded in an `OD378-n` row; every input is checked against pin file 1 and every output against pin file 2 (protocol §20).
- CMP-06 to CMP-34 are those of STEP 3.5 and 3.6, published in docs/21 and evidence 21; the 38 comparisons are listed together in E37-5.

### D37-3 Runs and gates

Run `01` of each command, at the code commit `50da7b74203732623fe322ad0a0490bc34c37c04`, launched by the Owner between 07:44 and 07:56 on 2026-11-16 after G-R (00:18 on 2026-11-16); rows OD378-9 and OD378-10; pin file 2 in row OD378-11; the reports R-37a and R-37b; the review S37-b, its initial review and its re-check 1; M10 and M11 PASS; G-37 granted with the docs commit of STEP 3.7. Evidence E37-2 and E37-3.

### D37-4 Results

- Both runs completed; every comparison of STEP 3.7 is reported, none BLOCKED and none HELD (E37-3, E37-5).
- Readings of STEP 3.7 (E37-4): "no difference shown" for CMP-01; "improvement" for CMP-02, CMP-03, CMP-04, CMP-05, CMP-35, CMP-37, CMP-38; "lower" for CMP-36. Each is a tuned-CV reading, optimistic and descriptive.
- Rankings (E37-7): every model of every configuration ranked (U 5 of 5; T 5 of 5; CW 5 of 5; OS 2 of 2; US 2 of 2; X 5 of 5; A 5 of 5; B 5 of 5; C 5 of 5); no model `not ranked`; no U side without a status. The rank orders and fold ranks are in E37-7; no ranking or stability statement selects, carries or rejects a model.
- UD-58 (E37-8): the ten analyses of T and X `reported`, each with 10 of 10 pairs of folds with a defined coefficient; descriptive, never used to select, rank or carry a model.
- The values are in E37-4, E37-6, E37-7 and E37-8, each cell published by the Owner's list at G-37.

### D37-5 Reproducibility

No registered re-run in STEP 3.7: the commands compute statistics from committed results. Each input was checked against pin file 1 before use; each output was checked against pin file 2 by the report tool, and by the fill script in its one completed run, which wrote the values of the evidence (E37-9; the row of that run).

### D37-6 Limitations

Evidence E37-10: L37-1 tuned-CV optimism; L37-2 the cross-version reading; L37-3 the limits of UD-58; L37-4 the pin checks of the report tool; L37-5 the limitations of pin file 1; L37-6 the review observations; L37-7 the means of the ranking, neither stored nor published.

### D37-7 Decisions

OD-P3-168 to OD-P3-171 in the PHASE 3 plan; the `OD378-n` rows of the shared contract §V, among them OD378-9 to OD378-11 for the runs and pin file 2.

### D37-8 For the thesis

The evidence a committee would see: two commands with no fit and the controls that replace a token; the pin files that tie every input and output to a committed row; the 38 comparisons, each with its status; the rankings with their fold stability; the UD-58 coefficients, descriptive only; the limitations.

## STEP 3.8: refits and handoff to PHASE 4

### D38-1 Purpose

STEP 3.8 refits each carried configuration of each model once on full Development, checks each refit by a registered re-run, and hands the frozen candidates, their refits and their manifests to PHASE 4 with a draft of the PHASE 4 protocol and its lock list. It computes no metric of a refit and opens no sealed split. Evidence: `docs/evidence/22-phase-3-analysis-and-handoff/step-3-8/`.

### D38-2 Method

- The carried list comes from the `tb1` field of the STEP 3.5 comparison results only, recorded by the Owner at G-37 in the carried-list record OD-P3-172, which names the SHA-256 of pin file 1 (protocol version 11 §11.4 item 2): one baseline T per model, plus the TB1 choice of the model when that is CW, OS or US.
- Each refit has its own token row, OD-P3-173 to OD-P3-179, one model and one carried configuration each; the refit launcher checks the token with its source-run, parameter and carried-list steps before the fit (protocol version 11 §11.4 item 3).
- The parameters of a refit come from the T record of its model in the study run `step34-study-01`, FINAL only; the rounds of a booster refit are the median of the five fold n_best of its source run (protocol §9.4); the Development rows are read once, in the parent of the run, through the read path of contract §A item 1.3.
- Each refit is fitted a second time right after it; the two prediction vectors are compared in memory under OD-P3-51, with the tolerance of protocol §17.3 (protocol §17.5, §17.6).

### D38-3 Runs and gates

Seven refit runs, launched by the Owner after G-R8, at the code commit `50da7b74203732623fe322ad0a0490bc34c37c04`, each recorded in its own row of the shared contract, OD378-17 to OD378-23, which holds the SHA-256 of its run manifest; the report tool on each run, its report checked against that row (row OD378-7); M12 and M13; the review S38-b; AG-3. Evidence E38-2 and E38-3.

### D38-4 Results

- Every refit run completed; no run halted and no stop reason was recorded (E38-3).
- The re-run outcome of every refit: within the tolerance (E38-4).
- The manifest hashes are in E38-5; the rounds of the booster refits, as the median, the minimum and the maximum of the five fold n_best, in E38-7; the mean and the SD of the fold n_best are recorded in each run manifest and not published.
- No metric of a refit is computed or published, and no time or memory figure of a refit run.

### D38-5 Reproducibility

Each refit was checked by its registered re-run, the two prediction vectors held in memory by the parent and compared under OD-P3-51; the evidence of protocol §17.6 is in each run manifest, which the report tool and the fill script read only after checking it against the SHA-256 in the row of its run (E38-4, E38-9).

### D38-6 Handoff to PHASE 4

The frozen candidates with their configurations, refits, manifests and hashes in the structure of the PHASE 3 plan §13 (UD-56); the PHASE 4 protocol draft with its lock list, kept outside the repository until a gate of PHASE 4 approves it, named by its file name, SHA-256 and line count in the row of gate C7 (E38-8); the open items for PHASE 4, among them UD-24 and UD-28.

### D38-7 Limitations

Evidence E38-10: L38-1 the source-run step and the run that gave the `tb1` value (S378a-35 (ii)); L38-2 the field of the hash of the persisted model (row OD378-7 item (2)); L38-3 the report tool and pin file 1; L38-4 the review observations; L38-5 no time or memory figure.

### D38-8 Decisions

OD-P3-172 to OD-P3-179 in the PHASE 3 plan; the `OD378-n` rows of the shared contract §V, among them OD378-17 to OD378-23 for the refit runs and OD378-24 for the read of the review S38-b.

### D38-9 For the thesis

The evidence a committee would see: a carried list derived by a fixed rule from a recorded field, never from a ranking; one token per refit; the read-path checks before each fit; a registered re-run of each refit, compared in memory; the manifests tied to committed rows by their SHA-256; the handoff and the lock list fixed before the sealed split is opened; the limitations.
