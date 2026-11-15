"""Report tool: the published forms of the run records of the timing run, the U scoring run and the tuning runs.

It reads the run manifests one level under a runs directory, selects each by its run kind and the SHA-256 of its
file, never by the name of its directory, and writes one report in create-new mode. Times appear only as bands or
as ratios between models and between stages, peak memory only as a band of the machine's physical memory, rounds
as integers, statuses and stop reasons as words, prediction hash pairs as EQUAL or differs and row counts and key
hashes as equal or different. No metric value, no absolute count and no pinned input is written.

The comparison results of the analysis step are read through the pin file they are given and reported as statuses,
readings, rank orders and counts of models only.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import statistics
import sys
from pathlib import Path

from . import artifacts, comparisons, pin_files, scorer
from . import pipeline_common as common

TIMING_RUN = "timing"
U_SCORING_RUN = "u-scoring"
ANALYSIS_REPORT = "analysis-comparisons"
RANK_STABILITY_REPORT = "rank-stability"
REFIT_REPORT = "refit-run"
REPORTS = ("gate", "stage-2", "budget", "u-scoring", "study", "tuned-main", "configuration-run", "step-summary",
           ANALYSIS_REPORT, RANK_STABILITY_REPORT, REFIT_REPORT)
PARTITION_WORDS = {artifacts.OUTER_FOLD_TRAIN: "outer fold-train", artifacts.INNER_FIT_PART: "inner-fit part"}
FIT_WORDS = {artifacts.EVERY_FIT: "every fit", artifacts.INNER_FIT: "inner fit", artifacts.REFIT: "refit"}
# The readings an ablation comparison may carry: association words only.
ASSOCIATION_WORDS = (comparisons.CONTRIBUTION, comparisons.LOWER, comparisons.NO_DIFFERENCE)
NOT_REACHED = "no run directory: not reached, or refused before its first fold-job"
METRIC_FIELDS = ("roc_auc", "brier_score", "log_loss")
MEAN_METRIC_FIELDS = ("mean_roc_auc", "mean_brier_score", "mean_log_loss")
STAGES = ("preprocessing_fit", "preprocessing_transform", "booster_fit", "main_fit", "predict", "output_write")
STAGE_TWO_FOLDS = (1, 2, 3, 4)
TWO_HOURS = 2 * 60 * 60
MINUTE_BANDS = (
    (60, "below 1 minute"),
    (120, "1 to below 2 minutes"),
    (240, "2 to below 4 minutes"),
    (480, "4 to below 8 minutes"),
    (960, "8 to below 16 minutes"),
    (1920, "16 to below 32 minutes"),
    (3840, "32 to below 64 minutes"),
    (TWO_HOURS, "64 minutes to below two hours"),
)
HOUR_BANDS = (
    (4 * 3600, "2 to below 4 hours"),
    (8 * 3600, "4 to below 8 hours"),
    (16 * 3600, "8 to below 16 hours"),
    (32 * 3600, "16 to below 32 hours"),
    (64 * 3600, "32 to below 64 hours"),
)
LONGEST_BAND = "64 hours or more"
TIMEOUT_BAND = "timeout reached"
NOT_MEASURED = "not measured"
MEMORY_BANDS = (
    (0.25, "below a quarter of physical memory"),
    (0.5, "a quarter to below a half of physical memory"),
    (0.75, "a half to below three quarters of physical memory"),
)
LARGEST_MEMORY_BAND = "three quarters of physical memory or more"
# Inputs of the budget formula: the trial cap, the preliminary window of each model and the fold-jobs of one trial.
TRIAL_CAP = 20
WINDOW_SECONDS = 60 * 60
FOLDS_PER_TRIAL = 5
# The configurations of the experiment matrix that run outside the studies, five fold-jobs each, the resampled ones
# for the boosters only, and the size factor of a fold-job of each against one on D, 1 where none is given.
MATRIX_CONFIGURATIONS = ("U", "T", "CW", "X", "A", "B", "C")
RESAMPLED_CONFIGURATIONS = ("OS", "US")
SIZE_FACTORS = {"OS": 1.15, "US": 0.40}
BOOSTER_MODELS = ("xgboost", "lightgbm")
CASE_WORDS = {common.ALL_ONE: "case two, all one", common.ALL_MISSING: "case three, entirely missing"}
COMPARISON_WORDS = {"EQUAL": "EQUAL", "DIFFERENT": "differs", "ROW-IDENTITY-MISMATCH": "row identity differs"}
CHECK_WORDS = {
    "identifier_check": "identifier check",
    "split_file_check": "split-file check",
    "feature_table_check": "feature-table check",
    "feature_identifiers_check": "feature-identifier check",
}
NOT_RECORDED = "not recorded"


def time_band(seconds, fold_job=False) -> str:
    """Return the published band of a time in seconds; a fold-job of two hours or more has reached its timeout."""
    if seconds is None:
        return NOT_MEASURED
    for upper, words in MINUTE_BANDS:
        if seconds < upper:
            return words
    if fold_job:
        return TIMEOUT_BAND
    for upper, words in HOUR_BANDS:
        if seconds < upper:
            return words
    return LONGEST_BAND


def memory_band(peak_bytes, physical_bytes) -> str:
    """Return the band of a peak resident memory as a share of the machine's physical memory."""
    if peak_bytes is None:
        return NOT_MEASURED
    share = peak_bytes / physical_bytes
    for upper, words in MEMORY_BANDS:
        if share < upper:
            return words
    return LARGEST_MEMORY_BAND


def ratio_words(numerator, denominator) -> str:
    """Return the ratio of two times rounded to one significant figure."""
    if not denominator or numerator is None:
        return "not defined"
    return f"{float(f'{numerator / denominator:.1g}'):g}"


def proposed_trials(fold_job_seconds, trial_overhead_seconds, setup_seconds) -> int:
    """Return the trial count of the budget formula, at most the trial cap and never below zero."""
    per_trial = FOLDS_PER_TRIAL * fold_job_seconds + trial_overhead_seconds
    return max(0, min(TRIAL_CAP, math.floor((WINDOW_SECONDS - setup_seconds) / per_trial)))


def outside_study_configurations(model) -> tuple:
    """Return the configurations of the experiment matrix that ``model`` runs outside its study."""
    return MATRIX_CONFIGURATIONS + (RESAMPLED_CONFIGURATIONS if model in BOOSTER_MODELS else ())


def outside_study_seconds(model, fold_job_seconds) -> float:
    """Return the estimate of the fold-jobs of ``model`` outside its study: count × t_f,m × size factor, summed over
    its configurations of the experiment matrix, one fold-job on each outer fold."""
    return sum(
        len(artifacts.FOLDS) * fold_job_seconds * SIZE_FACTORS.get(name, 1.0)
        for name in outside_study_configurations(model)
    )


def physical_memory_bytes() -> int:
    """Return the physical memory of this machine in bytes."""
    return os.sysconf("SC_PHYS_PAGES") * os.sysconf("SC_PAGE_SIZE")


def load_runs(runs_directory) -> list:
    """Return (directory, SHA-256, manifest) for every run manifest one level under ``runs_directory``."""
    runs = []
    for directory in sorted(Path(runs_directory).iterdir()):
        path = directory / artifacts.MANIFEST_NAME
        if directory.is_dir() and path.is_file():
            data = path.read_bytes()
            runs.append((directory, artifacts.sha256_bytes(data), json.loads(data.decode("utf-8"))))
    return runs


def select_run(runs, run_kind, sha256, stage=None) -> tuple:
    """Return the one run of ``run_kind`` (and of ``stage``) whose manifest has ``sha256``; names play no part."""
    found = [run for run in runs if run[1] == sha256 and run[2].get("run_kind") == run_kind]
    if stage is not None:
        found = [run for run in found if (run[2].get("inputs") or {}).get("stage") == stage]
    if len(found) != 1:
        raise ValueError(f"no single {run_kind} run has the manifest SHA-256 given")
    return found[0]


def _child(entry) -> dict:
    return entry.get("child") if isinstance(entry.get("child"), dict) else {}


def _job_words(entry) -> str:
    job = entry["job"]
    return f"{job['job_kind']} job, model {job['model']}, fold {job['fold']}"


def _total_seconds(manifest, job_kind, model, fold):
    for entry in manifest["fold_jobs"]:
        job = entry["job"]
        if (job["job_kind"], job["model"], job["fold"]) == (job_kind, model, fold):
            return entry.get("total_seconds")
    return None


def fold_job_lines(manifest, physical_bytes) -> list:
    """Return the lines of every fold-job: status and reasons, time bands, memory bands, rounds and fit calls."""
    lines = []
    for entry in manifest["fold_jobs"]:
        child = _child(entry)
        total = TIMEOUT_BAND if entry.get("timed_out") else time_band(entry.get("total_seconds"), fold_job=True)
        reasons = ", ".join(entry.get("reasons") or []) or "none"
        stages = child.get("stages") or {}
        stage_words = "; ".join(
            f"{name.replace('_', ' ')} {time_band(stages[name], fold_job=True)}"
            for name in STAGES if stages.get(name) is not None
        )
        lines.append(
            f"- {_job_words(entry)}: status {entry['status']}; stop reasons {reasons}; total {total}; "
            f"start-up {time_band(entry.get('startup_seconds'), fold_job=True)}"
        )
        lines.append(f"  stages: {stage_words or 'none recorded'}")
        lines.append(
            f"  peak memory: {memory_band(child.get('peak_memory_bytes'), physical_bytes)} as the child reports it; "
            f"{memory_band(entry.get('peak_memory_bytes_seen_by_parent'), physical_bytes)} as the parent sees it"
        )
        if child.get("n_run") is not None:
            best = "none" if child.get("n_best") is None else str(int(child["n_best"]))
            flag = "yes" if child.get("n_max_reached_without_stop") else "no"
            lines.append(
                f"  rounds run {int(child['n_run'])}; best rounds {best}; N_max reached without a confirmed stop: {flag}"
            )
        lines.append(f"  estimator fit calls {int(child.get('estimator_fit_calls') or 0)}")
    return lines


def clipped_predictor_lines(manifest) -> list:
    """Return one line for every LR fold-job in which a clipped predictor is not classified as continuous or is not
    among the numeric predictors of the fold-job."""
    lines = []
    for entry in manifest["fold_jobs"]:
        classes = _child(entry).get("clipped_predictor_classes")
        if not isinstance(classes, dict):
            continue
        for name in common.CLIPPED_PREDICTORS:
            kind = classes.get(name)
            if kind is None:
                lines.append(f"- {_job_words(entry)}: {name} not in the configuration")
            elif kind != common.CONTINUOUS:
                lines.append(f"- {_job_words(entry)}: {name} is classified {kind.replace('_', ' ')}, not continuous")
    return lines or ["- none"]


def constant_predictor_lines(manifest) -> list:
    """Return one line for every LR predictor that is all one or entirely missing in a fold-train, with its decision."""
    lines = []
    for entry in manifest["fold_jobs"]:
        for case in _child(entry).get("blocking_cases") or []:
            decision = f"accepted by {case['accepted_row']}" if case.get("accepted_row") else "fold-job BLOCKED"
            lines.append(
                f"- model {entry['job']['model']}, fold {entry['job']['fold']}, predictor {case['predictor']}, "
                f"{CASE_WORDS.get(case['case'], case['case'])}: {decision}"
            )
    return lines or ["- none"]


def rerun_lines(manifest) -> list:
    """Return the U against U re-run comparison of each model as EQUAL or differs, with the tolerance as yes or no."""
    lines = []
    for item in manifest.get("u_rerun_comparisons") or []:
        words = COMPARISON_WORDS.get(item["comparison"], item["comparison"])
        if item["comparison"] == "DIFFERENT":
            within = item["largest_absolute_difference"] <= manifest["rerun_tolerance"]
            words += f"; within the re-run tolerance: {'yes' if within else 'no'}"
        lines.append(f"- {item['model']}: {words}")
    return lines or ["- none"]


def _header(title, digests, manifest, checks=False, storage_words=None) -> list:
    storage = storage_words or ("empty" if not manifest.get("storage_violations") else "paths listed")
    lines = [f"# {title}", ""]
    lines += [f"- source manifest SHA-256 ({label}): {digest}" for label, digest in digests]
    lines += [
        f"- run identifier: {manifest.get('run_id')}",
        f"- halted: {'yes' if manifest.get('halted') else 'no'}",
        f"- storage check: {storage}",
    ]
    if checks:
        recorded = manifest.get("development_checks") or {}
        lines += [f"- {words}: {recorded.get(field, NOT_RECORDED)}" for field, words in CHECK_WORDS.items()]
    return [*lines, ""]


def gate_report(manifest, digest, physical_bytes) -> list:
    """Return the gate report after stage 1, with the stage-2 projection and its assumption."""
    projection = 0.0
    for model in artifacts.MODELS:
        u_time = _total_seconds(manifest, artifacts.U_JOB, model, 0)
        pilot_time = _total_seconds(manifest, "pilot", model, 0)
        if u_time is None or pilot_time is None:
            projection = None
            break
        projection += len(STAGE_TWO_FOLDS) * (u_time + pilot_time)
    lines = _header("Gate report after stage 1 of the timing run", [("stage 1", digest)], manifest, checks=True)
    lines += ["## Fold-jobs", "", *fold_job_lines(manifest, physical_bytes), ""]
    lines += ["## U against U re-run", "", *rerun_lines(manifest), ""]
    lines += ["## Clipped predictors not classified as continuous", "", *clipped_predictor_lines(manifest), ""]
    lines += ["## LR predictors all one or entirely missing", "", *constant_predictor_lines(manifest), ""]
    lines += [
        "## Stage-2 projection",
        "",
        f"- {'not available: a fold-0 U or pilot job is missing' if projection is None else time_band(projection)}",
        "- assumption: each of folds 1 to 4 takes as long as fold 0, for the U job and the pilot job of each model",
        "",
        "No AUC or other metric appears in this report.",
    ]
    return lines


def _stage_seconds(manifest) -> float:
    return sum(entry.get("total_seconds") or 0.0 for entry in manifest["fold_jobs"])


def stage_two_report(first, first_digest, second, second_digest, physical_bytes) -> list:
    """Return the report after stage 2: its fold-jobs, the stage times and the ratios between stages and models."""
    first_seconds, second_seconds = _stage_seconds(first), _stage_seconds(second)
    lines = _header(
        "Report after stage 2 of the timing run", [("stage 1", first_digest), ("stage 2", second_digest)], second,
        checks=True,
    )
    lines += ["## Fold-jobs of stage 2", "", *fold_job_lines(second, physical_bytes), ""]
    lines += ["## Clipped predictors not classified as continuous", "", *clipped_predictor_lines(second), ""]
    lines += ["## LR predictors all one or entirely missing", "", *constant_predictor_lines(second), ""]
    lines += [
        "## Stage times",
        "",
        f"- stage 1: {time_band(first_seconds)}",
        f"- stage 2: {time_band(second_seconds)}",
        f"- stage 2 against stage 1: {ratio_words(second_seconds, first_seconds)}",
        "",
        "## Ratios between models (stage 2, mean fold-job time against the fastest model)",
        "",
    ]
    for job_kind in (artifacts.U_JOB, "pilot"):
        means = {}
        for model in artifacts.MODELS:
            times = [_total_seconds(second, job_kind, model, fold) for fold in STAGE_TWO_FOLDS]
            if all(value is not None for value in times):
                means[model] = statistics.fmean(times)
        fastest = min(means.values()) if means else None
        lines += [f"- {job_kind} job, model {model}: {ratio_words(mean, fastest)}" for model, mean in means.items()]
    lines += ["", "No AUC or other metric appears in this report."]
    return lines


def budget_report(first, first_digest, second, second_digest) -> list:
    """Return the budget proposal from all 55 fold-jobs: per model the trial counts, the window, the estimate of the
    fold-jobs outside the studies and the assumptions."""
    lines = _header(
        "Budget proposal from the timing run", [("stage 1", first_digest), ("stage 2", second_digest)], second
    )
    lines += [f"- window W_m: {WINDOW_SECONDS // 60} minutes for each model (preliminary limit); trial cap {TRIAL_CAP}", ""]
    for model in artifacts.MODELS:
        pilot = [_total_seconds(first, "pilot", model, 0)] + [
            _total_seconds(second, "pilot", model, fold) for fold in STAGE_TWO_FOLDS
        ]
        u_times = [_total_seconds(first, artifacts.U_JOB, model, 0)] + [
            _total_seconds(second, artifacts.U_JOB, model, fold) for fold in STAGE_TWO_FOLDS
        ]
        startups = [
            entry.get("startup_seconds") for manifest in (first, second) for entry in manifest["fold_jobs"]
            if entry["job"]["job_kind"] == artifacts.U_JOB and entry["job"]["model"] == model
        ]
        lines.append(f"## Model {model}")
        lines.append("")
        if any(value is None for value in [*pilot, *u_times, *startups]) or len(startups) != len(artifacts.FOLDS):
            lines += ["- not available: a fold-job time is missing", ""]
            continue
        overhead = statistics.median(startups)
        pilot_max, u_median = max(pilot), statistics.median(u_times)
        trials = proposed_trials(pilot_max, overhead, overhead)
        median_trials = proposed_trials(u_median, overhead, overhead)
        state = "BLOCKED" if trials == 0 else "below the cap of 20, reported" if trials < TRIAL_CAP else "at the cap"
        configurations = outside_study_configurations(model)
        lines += [
            f"- proposed trial count n_m: {trials} ({state}), from the pilot-job maximum over the five folds, "
            f"{time_band(pilot_max)}",
            f"- trial count with the U-job median, {time_band(u_median)}: {median_trials}",
            f"- assumption o_t,m: the median start-up time of the U jobs of the model, {time_band(overhead)}",
            f"- assumption o_s,m: o_t,m once, {time_band(overhead)}",
            f"- fold-jobs outside the studies: {len(configurations) * len(artifacts.FOLDS)}, five for each of "
            f"{', '.join(configurations)}",
            f"- their estimate with the pilot-job maximum: {time_band(outside_study_seconds(model, pilot_max))}; "
            f"with the U-job median: {time_band(outside_study_seconds(model, u_median))}",
            "- assumption: count × t_f,m × size factor, the size factor OS ≈ 1.15, US ≈ 0.40 and 1 for the other "
            "configurations; source: the budget formula and the experiment matrix of the protocol",
            "",
        ]
    lines.append("No AUC or other metric enters this proposal.")
    return lines


def u_scoring_report(manifest, digest, run_directory) -> list:
    """Return the U scoring report: per-job statuses and outcomes, the hash comparison and the scoring status."""
    comparison = manifest.get("u_hash_comparison") or {}
    approval = manifest.get("approval") or {}
    lines = _header("U scoring run report", [("U scoring run", digest)], manifest, checks=True)
    lines += [f"- approval code: {approval.get('approval_code')}", ""]
    lines += ["## Fold-jobs", ""]
    lines += [
        f"- {_job_words(entry)}: status {entry['status']}; stop reasons {', '.join(entry.get('reasons') or []) or 'none'}"
        for entry in manifest["fold_jobs"]
    ]
    lines += ["", f"## Hash comparison with the timing run: {comparison.get('hash_comparison', 'not recorded')}", ""]
    for key, item in sorted((comparison.get("outcomes") or {}).items()):
        lines.append(f"- {key}: {', '.join(item.get('outcome') or [])}")
    lines += ["", "## Scoring", ""]
    for model in artifacts.MODELS:
        path = Path(run_directory) / model / scorer.SCORES_NAME
        if path.is_file():
            status = json.loads(path.read_bytes()).get("dec060_status")
            lines.append(f"- model {model}: scored; dec060_status {status}")
        else:
            lines.append(f"- model {model}: not scored")
    lines += ["", "## Clipped predictors not classified as continuous", "", *clipped_predictor_lines(manifest), ""]
    lines += ["## LR predictors all one or entirely missing", "", *constant_predictor_lines(manifest), ""]
    lines.append("No metric value appears in this report.")
    return lines


def _tuning_stop_lines(manifest) -> list:
    """Return the state of a tuning run: whether its manifest is final, its stop reasons and its approval code."""
    final = manifest.get(artifacts.MANIFEST_STATE) == artifacts.MANIFEST_FINAL
    approval = manifest.get("approval") or {}
    return [
        f"- manifest state: {'final' if final else 'started, the run has no final manifest'}",
        f"- stop reasons: {', '.join(manifest.get('stop_reasons') or []) or 'none'}",
        f"- approval code: {approval.get('approval_code')}",
    ]


def _case_lines(manifest) -> list:
    """Return each LR predictor case of a tuning run once; the trials of one model repeat the same fold and predictor."""
    return list(dict.fromkeys(constant_predictor_lines({"fold_jobs": manifest.get("fold_jobs") or []})))


def study_report(manifest, digest) -> list:
    """Return the study report: per model the trial counts and the statuses; no trial log is read."""
    lines = _header("Study launch report", [("study launch", digest)], manifest, checks=True)
    lines += [*_tuning_stop_lines(manifest), f"- launch status: {manifest.get('launch_status', NOT_RECORDED)}", ""]
    lines += ["## Studies", ""]
    lines += [
        f"- model {study['model']}: trials started {study['n_trials_started']}; trials complete "
        f"{study['n_trials_complete']}; trials opened after the window {study['trials_opened_after_window']}; "
        f"study_status {study['study_status']}; t_status {study['t_status']}; dec060_status {study['dec060_status']}"
        for study in manifest.get("studies") or []
    ] or ["- none recorded"]
    lines += ["", "## LR predictors all one or entirely missing", "", *_case_lines(manifest), ""]
    lines.append("No metric value appears in this report.")
    return lines


def _scorer_has_run(directory) -> bool:
    """Return whether a scoring command left its marker or a scores file in the directory of a tuned main run."""
    paths = [directory / artifacts.SCORER_BLOCKED_NAME, *(directory / model / scorer.SCORES_NAME for model in artifacts.MODELS)]
    return any(os.path.lexists(path) for path in paths)


def tuned_main_report(manifest, digest, run_directory) -> list:
    """Return the report of a tuned main run: fold-job statuses, the comparison of each model and its scoring status.

    The manifest is final before the scorer runs, so once the scorer has run the storage check is made here, on the
    directory as it stands, and only its conclusion is written.
    """
    directory = Path(run_directory)
    comparisons = manifest.get("t_comparison") or {}
    storage_words = None
    if _scorer_has_run(directory):
        storage_words = "paths listed" if artifacts.tuned_run_storage_violations(directory, after_scoring=True) else "empty"
    lines = _header("Tuned main run report", [("tuned main run", digest)], manifest, checks=True, storage_words=storage_words)
    lines += [
        *_tuning_stop_lines(manifest),
        f"- study run: {manifest.get('study_run_id')}",
        f"- run-end record: {'present, no stop' if artifacts.run_end_is_clean(manifest) else 'absent'}",
        f"- marker of a blocked scoring command: {'present' if (directory / artifacts.SCORER_BLOCKED_NAME).exists() else 'absent'}",
        "",
        "## Fold-jobs",
        "",
    ]
    lines += [
        f"- {_job_words(entry)}: status {entry['status']}; stop reasons {', '.join(entry.get('reasons') or []) or 'none'}"
        for entry in manifest.get("fold_jobs") or []
    ] or ["- none recorded"]
    lines += ["", "## Comparison with the trial selected", ""]
    lines += [f"- model {model}: {comparisons.get(model, NOT_RECORDED)}" for model in manifest.get("models") or []]
    lines += ["", "## Scoring", ""]
    for model in manifest.get("models") or []:
        path = directory / model / scorer.SCORES_NAME
        if path.is_file():
            lines.append(f"- model {model}: scored; dec060_status {json.loads(path.read_bytes()).get('dec060_status')}")
        else:
            lines.append(f"- model {model}: not scored")
    lines += ["", "## LR predictors all one or entirely missing", "", *_case_lines(manifest), ""]
    lines.append("No metric value appears in this report.")
    return lines


def scored_metric_values(manifest, run_directory) -> set:
    """Return the text of every metric value in the scores files of a tuned main run, which no report may hold."""
    values = set()
    for model in manifest.get("models") or []:
        path = Path(run_directory) / model / scorer.SCORES_NAME
        if path.is_file():
            scores = json.loads(path.read_bytes())
            items = [*(scores.get("per_fold") or []), scores]
            values.update(
                str(item[name]) for item in items for name in (*METRIC_FIELDS, *MEAN_METRIC_FIELDS) if name in item
            )
    return values


def forbidden_values(manifests) -> set:
    """Return the strings that no report may hold: the pinned input and every prediction hash and key hash."""
    values = set()
    for manifest in manifests:
        pinned = (manifest.get("inputs") or {}).get("pinned_identifiers_sha256")
        if isinstance(pinned, str):
            values.add(pinned)
        for entry in manifest.get("fold_jobs") or []:
            prediction = entry.get("prediction") if isinstance(entry.get("prediction"), dict) else {}
            values.update(prediction[field] for field in ("prediction_sha256", "key_sha256")
                          if isinstance(prediction.get(field), str))
        for item in ((manifest.get("u_hash_comparison") or {}).get("outcomes") or {}).values():
            values.update(item[field] for field in ("timing_sha256", "scoring_sha256") if isinstance(item.get(field), str))
    return values


def _fold_record(manifest, directory, relative):
    """Return the per-fold record at ``relative`` when the manifest lists it with the SHA-256 the file has, else None."""
    path = Path(directory) / relative
    listed = (manifest.get("artifacts") or {}).get(relative)
    if listed is None or not path.is_file() or artifacts.file_sha256(path) != listed:
        return None
    return json.loads(path.read_bytes())


def weighting_words(record) -> str:
    """Return the fit and the partition that each weights or sampling record of a per-fold record names, as words."""
    items = record.get(artifacts.WEIGHTING_RECORDS_FIELD)
    if items is None:
        return "no weights or sampling record"
    return "; ".join(
        f"{FIT_WORDS.get(item['fit'], NOT_RECORDED)}: {PARTITION_WORDS.get(item['partition'], NOT_RECORDED)}" for item in items
    )


def configuration_run_report(manifest, digest, run_directory) -> list:
    """Return the report of a configuration run: statuses, the presence of each file, the partition named by each
    weights or sampling record, the re-run outcome and the scoring status, all as words."""
    directory = Path(run_directory)
    configuration = manifest.get("configuration")
    storage_words = None
    if _scorer_has_run(directory):
        violations = artifacts.configuration_run_storage_violations(
            directory, fold_artifacts=configuration == "X", after_scoring=True, models=tuple(manifest.get("models") or ())
        )
        storage_words = "paths listed" if violations else "empty"
    lines = _header("Configuration run report", [("configuration run", digest)], manifest, checks=True,
                    storage_words=storage_words)
    rerun = manifest.get("rerun_comparison") if configuration in scorer.RERUN_CONFIGURATIONS else "not applicable"
    lines += [
        *_tuning_stop_lines(manifest),
        f"- configuration: {configuration}",
        f"- study run: {manifest.get('study_run_id')}",
        f"- re-run outcome: {rerun or NOT_RECORDED}",
        f"- run-end record: {'present, no stop' if artifacts.run_end_is_clean(manifest) else 'absent'}",
        f"- marker of a blocked scoring command: {'present' if (directory / artifacts.SCORER_BLOCKED_NAME).exists() else 'absent'}",
        "",
        "## Files of each model",
        "",
    ]
    listed = manifest.get("artifacts") or {}
    for model in manifest.get("models") or []:
        relative = artifacts.oof_predictions_path(model)
        present = relative in listed and (directory / relative).is_file()
        scores = directory / model / scorer.SCORES_NAME
        scoring = f"scored; dec060_status {json.loads(scores.read_bytes()).get('dec060_status')}" if scores.is_file() else "not scored"
        lines.append(f"- model {model}: out-of-fold file {'present' if present else 'absent'}; {scoring}")
    lines += ["", "## Per-fold records and the partition of each weights or sampling record", ""]
    for model in manifest.get("models") or []:
        for fold in artifacts.FOLDS:
            record = _fold_record(manifest, directory, f"fold-{fold}/{model}/{artifacts.FOLD_RECORD_NAME}")
            words = "per-fold record absent or differs from the manifest" if record is None else (
                f"per-fold record present; {weighting_words(record)}")
            lines.append(f"- model {model}, fold {fold}: {words}")
    lines += ["", "## Per-fold files of each model, as the manifest lists them", ""]
    names = (*artifacts.FOLD_RECORD_NAMES, *(artifacts.FOLD_ARTIFACT_NAMES if configuration == "X" else ()))
    for model in manifest.get("models") or []:
        for fold in artifacts.FOLDS:
            presence = []
            for name in names:
                relative = f"fold-{fold}/{model}/{name}"
                present = relative in listed and (directory / relative).is_file()
                presence.append(f"{name} {'present' if present else 'absent'}")
            lines.append(f"- model {model}, fold {fold}: {'; '.join(presence)}")
    lines += ["", "## LR predictors all one or entirely missing", "", *_case_lines(manifest), ""]
    lines.append("No metric value, weight, row hash or count appears in this report.")
    return lines


def configuration_forbidden_values(manifest, run_directory) -> set:
    """Return the strings no report of a configuration run may hold: its metric values, the positive-class weights
    and every row hash of its per-fold records."""
    values = scored_metric_values(manifest, run_directory)
    for relative in (manifest.get("artifacts") or {}):
        if not relative.endswith(artifacts.FOLD_RECORD_NAME):
            continue
        record = _fold_record(manifest, run_directory, relative)
        for item in (record or {}).get(artifacts.WEIGHTING_RECORDS_FIELD) or []:
            if "class_weights" in item:
                values.add(str(item["class_weights"]["positive"]))
            if "rows_identifiers_sha256" in item:
                values.add(item["rows_identifiers_sha256"])
        for step in (record or {}).get("fitted_steps") or []:
            values.add(step["identifiers_sha256"])
    return values


def _run_status(manifest) -> str:
    if manifest.get(artifacts.MANIFEST_STATE) != artifacts.MANIFEST_FINAL:
        return "started, no final manifest"
    return "BLOCKED" if manifest.get("halted") else "completed"


def step_summary_report(step, expected_run_ids, runs, results) -> list:
    """Return the summary of one step: every expected configuration run with its status, a BLOCKED run and the runs
    the chain did not reach included, then each comparison's reading and, for the imbalance step, the TB1 and R-B
    outcomes; the readings of the ablation step must be association words."""
    by_id = {manifest.get("run_id"): (directory, manifest) for directory, _, manifest in runs
             if manifest.get("run_kind") == artifacts.CONFIGURATION_RUN}
    lines = [f"# Summary of STEP {step}", "", "## Configuration runs", ""]
    for run_id in expected_run_ids:
        if run_id not in by_id:
            lines.append(f"- run {run_id}: {NOT_REACHED}")
            continue
        directory, manifest = by_id[run_id]
        scored = [model for model in manifest.get("models") or [] if (Path(directory) / model / scorer.SCORES_NAME).is_file()]
        lines.append(
            f"- run {run_id}: configuration {manifest.get('configuration')}; status {_run_status(manifest)}; "
            f"models scored {len(scored)} of {len(manifest.get('models') or [])}"
        )
    lines += ["", "## Comparisons", ""]
    for item in (results or {}).get("comparisons") or []:
        words = item.get("reading") if item["status"] == comparisons.REPORTED else item["status"]
        if step == "3.6" and item["status"] == comparisons.REPORTED and words not in ASSOCIATION_WORDS:
            raise ValueError("an ablation reading is not an association word")
        lines.append(f"- {item['id']} ({item['purpose']}), model {item['model']}, {item['new']} against "
                     f"{item['reference']}: {words}")
    if results is None:
        lines.append("- none recorded")
    if step == "3.5":
        lines += ["", "## TB1 and R-B", ""]
        for model, choice in ((results or {}).get("tb1") or {}).items():
            outcome = choice if choice in (comparisons.HELD, comparisons.BLOCKED) else (
                "baseline T kept" if choice == comparisons.KEEP_T else f"one alternative kept, {choice}")
            lines.append(f"- model {model}: TB1 {choice}; R-B outcome {outcome}")
    else:
        lines += ["", "Readings state an association between a predictor set and the fold results, not a cause."]
    lines += ["", "No metric value, difference or SD appears in this report."]
    return lines


def comparison_values(results) -> set:
    """Return the text of every number of a comparison results file, which no report may hold."""
    values = set()
    for item in (results or {}).get("comparisons") or []:
        values.update(str(value) for value in item.get("deltas") or [])
        values.update(str(item[name]) for name in ("mean_delta", "sd_b", "sd_a") if name in item)
    for item in (results or {}).get("per_fold_roc_auc") or []:
        values.update(str(value) for value in item.get("roc_auc") or [])
    for entry in (results or {}).get("rankings") or []:
        values.update(str(item["fold_sd"]) for item in entry.get("ranked") or [] if "fold_sd" in item)
    return values


def _comparison_words(item) -> str:
    return item.get("reading") if item["status"] == comparisons.REPORTED else item["status"]


def analysis_report(results) -> list:
    """Return the report of the comparison results of the analysis step: each comparison's status or reading, and
    per configuration the rank order of its ranked models with their fold ranks and its other models with their status;
    beside the order of T, the cross-model readings."""
    if results.get("step") != comparisons.ANALYSIS_STEP:
        raise ValueError("the results are not those of the analysis step")
    protocol = results.get("protocol") or {}
    lines = [f"# Comparisons of STEP {results['step']}", "",
             f"- protocol version {protocol.get('version')}; protocol SHA-256 {protocol.get('sha256')}", "",
             "## Comparisons", ""]
    for item in results.get("comparisons") or []:
        if item["purpose"] == comparisons.XMOD:
            sides = f"model {item['model']} against model {item['reference_model']}, both {item['new']}"
        else:
            sides = f"model {item['model']}, {item['new']} against {item['reference']}"
        lines.append(f"- {item['id']} ({item['purpose']}), {sides}: {_comparison_words(item)}")
    lines += ["", "## Rankings and fold stability", ""]
    for entry in results.get("rankings") or []:
        ranked, not_ranked = entry.get("ranked") or [], entry.get("not_ranked") or []
        lines += [f"### Configuration {entry['configuration']}", "",
                  f"- models ranked: {len(ranked)} of {len(ranked) + len(not_ranked)}"]
        for item in ranked:
            fold_ranks = ", ".join(str(rank) for rank in item["fold_ranks"])
            lines.append(f"- rank {item['rank']}: model {item['model']}; fold ranks {fold_ranks}")
        lines += [
            f"- not ranked: model {item['model']}, status {item['status']}"
            + (f", reason {item['reason']}" if item.get("reason") else "")
            for item in not_ranked
        ]
        for item in entry.get("cross_model_readings") or []:
            lines.append(f"- beside the order: {item['id']}, model {item['model']}: {_comparison_words(item)}")
        lines.append("")
    lines += ["No ranking or stability statement selects, carries or rejects a model.",
              "No metric value, difference or SD appears in this report."]
    return lines


def read_analysis_results(repository_root, pin_file, pin_file_sha256, results_path,
                          kind=pin_files.COMPARISON_RESULTS) -> dict:
    """Return an output of the analysis step, read once through pin file 2 at its path from the repository root:
    the comparison results, or with ``kind`` the rank stability output."""
    pins = pin_files.read_pin_file(pin_file, pin_file_sha256, kinds=pin_files.PIN_FILE_2_KINDS)
    data = pin_files.read_pinned(pins, repository_root, Path(results_path).as_posix(), kind)
    return json.loads(data)


def rank_stability_report(output) -> list:
    """Return the report of the rank stability output: per run and model its status, and for a reported analysis the
    count of its pairs of folds with a defined coefficient; no coefficient appears."""
    protocol = output.get("protocol") or {}
    lines = ["# Feature-importance rank stability of T and X", "",
             f"- protocol version {protocol.get('version')}; protocol SHA-256 {protocol.get('sha256')}", "",
             "## Analyses", ""]
    for item in output.get("analyses") or []:
        words = f"- run {item['run']}, model {item['model']}: {item['status']}"
        if item["status"] == "reported":
            pairs = item.get("pairs") or []
            defined = sum(pair["status"] == "reported" for pair in pairs)
            words += f"; pairs of folds with a defined coefficient {defined} of {len(pairs)}"
        elif item.get("reason"):
            words += f", reason {item['reason']}"
        else:
            words += f", result status {item.get('dec060_status')}"
        lines.append(words)
    lines += ["", "The analysis is descriptive and never selects, ranks or carries a model.",
              "No importance value, coefficient, bin count or WOE count appears in this report."]
    return lines


def refit_run_report(manifest, digest) -> list:
    """Return the report of a refit run: its status, what it refitted, the outcome of each refit job and of the re-run
    comparison and whether its fitted model is present, all as words."""
    evidence = manifest.get("rerun_evidence") if isinstance(manifest.get("rerun_evidence"), dict) else {}
    lines = _header("Refit run report", [("refit run", digest)], manifest, checks=True)
    lines += [
        *_tuning_stop_lines(manifest),
        f"- model: {manifest.get('model')}",
        f"- configuration: {manifest.get('configuration')}",
        f"- source run: {manifest.get('source_run_id')}",
        f"- study run: {manifest.get('study_run_id')}",
        f"- re-run outcome: {manifest.get('rerun_comparison') or NOT_RECORDED}",
        f"- run-end record: {'present, no stop' if artifacts.run_end_is_clean(manifest) else 'absent'}",
        f"- fitted model listed in the manifest: "
        f"{'yes' if artifacts.FITTED_MODEL_NAME in (manifest.get('artifacts') or {}) else 'no'}",
        "",
        "## Refit jobs",
        "",
    ]
    jobs = evidence.get("refit_jobs") or []
    lines += [f"- {name}: status {job.get('status')}; reasons {', '.join(job.get('reasons') or []) or 'none'}"
              for name, job in zip(("refit", "re-run"), jobs)] or ["- none recorded"]
    lines += ["", "No metric value, prediction, difference, round description or hash of a prediction appears in this "
              "report."]
    return lines


def refit_forbidden_values(manifest) -> set:
    """Return the strings that no report of a refit run may hold: the description of the fold rounds, the largest
    prediction difference and every prediction hash of its refit jobs."""
    values = set()
    description = manifest.get("rounds_description") if isinstance(manifest.get("rounds_description"), dict) else {}
    values.update(str(description[name]) for name in ("mean", "sd") if name in description)
    evidence = manifest.get("rerun_evidence") if isinstance(manifest.get("rerun_evidence"), dict) else {}
    if evidence.get("largest_absolute_difference") is not None:
        values.add(str(evidence["largest_absolute_difference"]))
    for job in evidence.get("refit_jobs") or []:
        prediction = job.get("prediction") if isinstance(job.get("prediction"), dict) else {}
        values.update(prediction[field] for field in ("prediction_sha256", "key_sha256")
                      if isinstance(prediction.get(field), str))
    return values


def rank_stability_values(output) -> set:
    """Return the text of every coefficient of the rank stability output, which no report may hold."""
    return {str(pair["spearman"]) for item in (output or {}).get("analyses") or []
            for pair in item.get("pairs") or [] if "spearman" in pair}


def write_report(path, lines, forbidden) -> None:
    """Write the report once; refuse it if a forbidden value reached its text."""
    text = "\n".join(lines) + "\n"
    if any(value in text for value in forbidden):
        raise ValueError("a value that the published forms exclude reached the report")
    with open(path, "x", encoding="utf-8") as handle:
        handle.write(text)


def main(argv=None) -> int:
    """Write one report; print one status line and return 0 when it is written or 2 when it is refused."""
    parser = argparse.ArgumentParser(
        prog="run_report", description="Write one report of a run in its published forms."
    )
    parser.add_argument("report", choices=REPORTS)
    parser.add_argument("--runs-directory", required=True, type=Path)
    parser.add_argument("--manifest-sha256")
    parser.add_argument("--stage-1-manifest-sha256")
    parser.add_argument("--stage-2-manifest-sha256")
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--physical-memory-bytes", type=int)
    parser.add_argument("--step", choices=tuple(comparisons.COMPARISONS))
    parser.add_argument("--expected-run-id", action="append")
    parser.add_argument("--comparison-results", type=Path)
    parser.add_argument("--repository-root", type=Path)
    parser.add_argument("--pin-file-2", type=Path)
    parser.add_argument("--pin-file-2-sha256")
    parser.add_argument("--rank-stability-output", type=Path)
    arguments = parser.parse_args(argv)
    try:
        if arguments.output.absolute().is_relative_to(arguments.runs_directory.absolute()):
            raise ValueError("a report is never written under the runs directory")
        runs = load_runs(arguments.runs_directory)
        physical = arguments.physical_memory_bytes or physical_memory_bytes()
        extra_forbidden = set()
        if arguments.report == "gate":
            _, digest, manifest = select_run(runs, TIMING_RUN, arguments.manifest_sha256, stage=1)
            lines, manifests = gate_report(manifest, digest, physical), [manifest]
        elif arguments.report == "u-scoring":
            directory, digest, manifest = select_run(runs, U_SCORING_RUN, arguments.manifest_sha256)
            lines, manifests = u_scoring_report(manifest, digest, directory), [manifest]
        elif arguments.report == "study":
            _, digest, manifest = select_run(runs, artifacts.STUDY_RUN, arguments.manifest_sha256)
            lines, manifests = study_report(manifest, digest), [manifest]
        elif arguments.report == "tuned-main":
            directory, digest, manifest = select_run(runs, artifacts.TUNED_MAIN_RUN, arguments.manifest_sha256)
            lines, manifests = tuned_main_report(manifest, digest, directory), [manifest]
            extra_forbidden = scored_metric_values(manifest, directory)
        elif arguments.report == "configuration-run":
            directory, digest, manifest = select_run(runs, artifacts.CONFIGURATION_RUN, arguments.manifest_sha256)
            lines, manifests = configuration_run_report(manifest, digest, directory), [manifest]
            extra_forbidden = configuration_forbidden_values(manifest, directory)
        elif arguments.report == ANALYSIS_REPORT:
            needed = (arguments.repository_root, arguments.pin_file_2, arguments.pin_file_2_sha256,
                      arguments.comparison_results)
            if any(value is None for value in needed):
                raise ValueError("the analysis report needs the repository root, pin file 2 and the results path")
            results = read_analysis_results(arguments.repository_root, arguments.pin_file_2,
                                            arguments.pin_file_2_sha256, arguments.comparison_results)
            lines, manifests = analysis_report(results), []
            extra_forbidden = comparison_values(results)
        elif arguments.report == REFIT_REPORT:
            _, digest, manifest = select_run(runs, artifacts.REFIT_RUN, arguments.manifest_sha256)
            lines, manifests = refit_run_report(manifest, digest), [manifest]
            extra_forbidden = refit_forbidden_values(manifest)
        elif arguments.report == RANK_STABILITY_REPORT:
            needed = (arguments.repository_root, arguments.pin_file_2, arguments.pin_file_2_sha256,
                      arguments.rank_stability_output)
            if any(value is None for value in needed):
                raise ValueError("the rank stability report needs the repository root, pin file 2 and the output path")
            output = read_analysis_results(arguments.repository_root, arguments.pin_file_2, arguments.pin_file_2_sha256,
                                           arguments.rank_stability_output, kind=pin_files.UD58_OUTPUT)
            lines, manifests = rank_stability_report(output), []
            extra_forbidden = rank_stability_values(output)
        elif arguments.report == "step-summary":
            if arguments.step is None or not arguments.expected_run_id:
                raise ValueError("a step summary needs the step and its expected run identifiers")
            if arguments.step == comparisons.ANALYSIS_STEP:
                raise ValueError("the comparisons of the analysis step have their own report")
            results = None
            if arguments.comparison_results is not None:
                results = json.loads(arguments.comparison_results.read_bytes())
            lines = step_summary_report(arguments.step, arguments.expected_run_id, runs, results)
            manifests = [manifest for _, _, manifest in runs]
            extra_forbidden = comparison_values(results)
            for directory, _, manifest in runs:
                if manifest.get("run_kind") == artifacts.CONFIGURATION_RUN:
                    extra_forbidden |= configuration_forbidden_values(manifest, directory)
        else:
            _, first_digest, first = select_run(runs, TIMING_RUN, arguments.stage_1_manifest_sha256, stage=1)
            _, second_digest, second = select_run(runs, TIMING_RUN, arguments.stage_2_manifest_sha256, stage=2)
            if arguments.report == "stage-2":
                lines = stage_two_report(first, first_digest, second, second_digest, physical)
            else:
                lines = budget_report(first, first_digest, second, second_digest)
            manifests = [first, second]
        write_report(arguments.output, lines, forbidden_values(manifests) | extra_forbidden)
    except (OSError, ValueError, KeyError, TypeError, pin_files.PinFileRefused) as error:
        print(f"REFUSED: {type(error).__name__}")
        return 2
    print(f"REPORT WRITTEN: {arguments.output.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
