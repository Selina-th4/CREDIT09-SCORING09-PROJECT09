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
