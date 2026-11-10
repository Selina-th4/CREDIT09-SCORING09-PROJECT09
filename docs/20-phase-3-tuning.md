# PHASE 3, STEP 3.4: Tuning

## D-1 Purpose

STEP 3.4 tunes one configuration, D, for each of the five models (`lr_woe`, `lr`, `rf`, `xgboost`, `lightgbm`) under the registered protocol, version 9. Its output for STEP 3.5 is the tuned configuration T of each model with its status: all five T are FINAL; the trial selected as T is not flagged under DEC-060 for any model (evidence 20, E-4), and neither is the scored T (evidence 20, E-7).

## D-2 Method

- One Optuna study per model, run in sequence in one study launch, each under the trial count n_m and window W_m of slot S1 (protocol §11 and §19.12; the values of slot S1 are registered limits, not measurements, and are not repeated here).
- Inside a trial, the parent process computes each per-fold ROC-AUC in memory as the objective; the values stay in the untracked trial log and are never printed (contract §0).
- Each run is approved by its own token row in the PHASE 3 plan, committed before the run: OD-P3-149 for the study launch and OD-P3-150 for the tuned main run and the scorer's command on it; the launcher and the scorer check the token before any fold-job or metric (protocol §11.1).
- The tuned main run refits T on the five outer folds and compares its predictions with those of the best trial within the tolerance of slot S8 under protocol §17.5, before any scoring (protocol §17.6).
- T is scored by the scorer's separate command, with ROC-AUC, Brier score and log loss per outer fold (protocol §11.2); the out-of-fold predictions of each complete trial are kept in one untracked file (protocol §21.2).
- `best_params.json` records, per model, the trial selected as T, its parameters, its statuses and the trial counts, with no metric value, row count or class count (protocol §21.6).

## D-3 Runs and gates

The study launch `step34-study-01` ran after G-R (02:48 on 2026-11-10); M10 passed and G-s was granted at 07:41; the tuned main run `step34-tmain-01` and the scorer's command on it ran under OD-P3-150; M11 passed from 09:11. Evidence 20, E-2 and E-3, gives the commits, the run manifest SHA-256 values and the result lines.

## D-4 Results

- Study outcome per model: evidence 20, E-4. The RF study ended budget-limited, as protocol §19.12 recorded in advance.
- T of each model: FINAL; DEC-060 status not-flagged for the trial selected as T (evidence 20, E-4) and for T after scoring, recorded in its scores file (evidence 20, E-7).
- Per-fold ROC-AUC, Brier score and log loss of T: not published in STEP 3.4, by the Owner's decision at AG-3; the values stay in the scores files, named by their SHA-256 in evidence 20, E-7, and are published at the later step that compares the models.
- Times and memory: not published for STEP 3.4.

## D-5 Reproducibility

For each of the five models, the predictions of T on the outer folds were within the tolerance of slot S8 of those of the best trial, and this was recorded before the scorer's command ran (evidence 20, E-6). The scorer refuses to score unless every model is within the tolerance in the run manifest.

## D-6 Limitations

Evidence 20, E-12: L-1 to L-3 recorded in advance in protocol §19.12; L-4 the RF study budget-limited; L-5 to L-10 recorded in the contract; L-11 two observations of the code review of Pha 2 (S34c-13, S34c-14), stated in evidence 20; L-12 a comparison within the tolerance does not tell an exact repeat from a difference within it (S34b-9).

## D-7 Decisions

OD-P3-149 and OD-P3-150 in the PHASE 3 plan; the `OD34-n` rows of the STEP 3.4 contract §V, among them OD34-18 to OD34-38, recorded at AG-3.

## D-8 For the thesis

The evidence a committee would see: the two token rows and the checks that refuse a run without them; the comparison of T with the best trial, made before scoring; the copy of `best_params.json` with its SHA-256; the list of limitations recorded in advance and observed.
