"""Tuning runs: one Optuna study per model on one configuration, and the tuned main run of the parameters selected.

A study launch runs the five studies in sequence. Each trial runs its five fold-jobs through the fold-job path of the
runner; the parent scores their predictions in memory, and the per-fold ROC-AUC reaches the trial log and nothing else.
A tuned main run fits the selected parameters on the five folds, compares its predictions with those the selected trial
kept and computes no metric. Each launcher writes its run manifest before its first fold-job and replaces it once when
it ends. The scoring module is imported only inside the study path.
"""

from __future__ import annotations

import json
import logging
import math
import os
import re
import signal
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import optuna
import pandas as pd

from . import artifacts, fold_procedure, runner
from . import pipeline_common as common
from .pipeline_onehot import LINEAR, TREE, OneHotPreprocessor
from .pipeline_woe import ALL, ALPHA

STEP = "step-3-4"
STEP_LABEL = "3.4"
STUDY_RUN_ID = re.compile(r"step34-study-[0-9]{2}")
TUNED_RUN_ID = re.compile(r"step34-tmain-[0-9]{2}")
STUDY_CONFIGURATION = "D"
TUNED_CONFIGURATION = "T"
TRIAL_JOB = "trial"
CONFIGURATION_JOB = "configuration"
BEST_PARAMS_SCHEMA_VERSION = "1"

# The two tokens, as the approval check names them.
STUDY_TOKEN = "study"
TUNED_TOKEN = "tuned"
# The approval check runs in a child of its own, so that a launcher never has to import the scoring module for it.
APPROVAL_CHECK_ENTRY = (
    "import sys; sys.path.insert(0, sys.argv[1]); "
    "from src.models import scorer; sys.exit(scorer.tuning_approval_check_main())"
)

# The trial budget and the window of each study.
TRIAL_BUDGET = {
    runner.LR_WOE: 20,
    runner.LR: 16,
    runner.RF: 6,
    fold_procedure.XGBOOST: 7,
    fold_procedure.LIGHTGBM: 6,
}
WINDOW_SECONDS = 3600

FLOAT_LOG, FLOAT_UNIFORM, INTEGER_UNIFORM, INTEGER_LOG, CATEGORICAL = "float-log", "float", "int", "int-log", "categorical"
LEAF_SHARE = "min_child_samples_share"
# The parameters of each model, in the order of their suggestion calls, which makes a study repeatable.
SEARCH_SPACES = {
    runner.LR_WOE: (
        ("C", FLOAT_LOG, 1e-4, 1e2),
        ("woe_bins", CATEGORICAL, (5, 10, 20)),
        ("woe_top_k", CATEGORICAL, (50, 100, 200, ALL)),
    ),
    runner.LR: (("C", FLOAT_LOG, 1e-4, 1e2),),
    runner.RF: (
        ("max_features", FLOAT_LOG, 0.02, 0.5),
        ("min_samples_leaf_share", FLOAT_LOG, 5e-5, 5e-3),
        ("max_samples", FLOAT_UNIFORM, 0.2, 1.0),
    ),
    fold_procedure.XGBOOST: (
        ("max_depth", INTEGER_UNIFORM, 3, 10),
        ("min_child_weight", FLOAT_LOG, 1.0, 200.0),
        ("subsample", FLOAT_UNIFORM, 0.5, 1.0),
        ("colsample_bytree", FLOAT_UNIFORM, 0.3, 1.0),
    ),
    fold_procedure.LIGHTGBM: (
        ("num_leaves", INTEGER_LOG, 15, 255),
        (LEAF_SHARE, FLOAT_LOG, 5e-5, 5e-3),
        ("colsample_bytree", FLOAT_UNIFORM, 0.3, 1.0),
        ("subsample", FLOAT_UNIFORM, 0.5, 1.0),
    ),
}

COMPLETE = "complete"
INCOMPLETE_TIMEOUT = "incomplete (timeout)"
INCOMPLETE_ERROR = "incomplete (error)"
INCOMPLETE_N_MAX = "incomplete (N_max)"
INCOMPLETE_STOP_RECORD = "incomplete (stop record)"
BUDGET_LIMITED = "budget-limited"
STUDY_BLOCKED = "BLOCKED"
FINAL = "FINAL"
HELD_T = "HELD-DEC060"
FLAGGED = "held"

COMPLETED_LAUNCH = "completed"
BLOCKED_LAUNCH = "BLOCKED"
WITHIN_TOLERANCE = "WITHIN-TOLERANCE"
PREDICTOR_LIST_PARAMETERS = ("numeric_predictors", "string_predictors", "eligible_predictors")


class IncompleteTrial(Exception):
    """A fold-job of the trial timed out, failed or was blocked by its stop record; the study goes on."""


class LaunchBlocked(Exception):
    """The launch ends here, with reason codes only."""

    def __init__(self, reasons):
        super().__init__(", ".join(reasons))
        self.reasons = list(reasons)


def _stop_reasons(error) -> list:
    """Return the reason codes of an exception, or its type name; its message could quote a data value."""
    reasons = getattr(error, "reasons", None)
    return list(reasons) if reasons else [f"exception-{type(error).__name__}"]


def silence_optuna() -> None:
    """Keep every message of Optuna, the one that states the value of a finished trial included, from any output."""
    optuna.logging.disable_default_handler()
    optuna.logging.disable_propagation()
    logging.getLogger("optuna").setLevel(logging.CRITICAL + 1)


def suggest_params(trial, model) -> dict:
    """Return the parameters of ``model`` that ``trial`` suggests, under their registered names and in their order."""
    params = {}
    for name, kind, *space in SEARCH_SPACES[model]:
        if kind == FLOAT_LOG:
            params[name] = trial.suggest_float(name, space[0], space[1], log=True)
        elif kind == FLOAT_UNIFORM:
            params[name] = trial.suggest_float(name, space[0], space[1])
        elif kind == INTEGER_LOG:
            params[name] = trial.suggest_int(name, space[0], space[1], log=True)
        elif kind == INTEGER_UNIFORM:
            params[name] = trial.suggest_int(name, space[0], space[1])
        else:
            params[name] = trial.suggest_categorical(name, space[0])
    return params


def create_study():
    """Return one new study with the registered direction, sampler and pruner, every sampler argument written out."""
    return optuna.create_study(
        direction="maximize",
        sampler=optuna.samplers.TPESampler(
            seed=fold_procedure.SEED, n_startup_trials=10, n_ei_candidates=24, multivariate=True, group=False,
            constant_liar=True,
        ),
        pruner=optuna.pruners.NopPruner(),
    )


def stop_at_n_m(n_m):
    """Return the callback that stops a study once ``n_m`` trials have started, counting every state."""

    def callback(study, trial) -> None:
        if len(study.get_trials(deepcopy=False)) >= n_m:
            study.stop()

    return callback


@dataclass
class RunContext:
    """What the fold-jobs of one launch share. ``fold_jobs`` collects their entries for the run manifest."""

    run_directory: Path
    configurations: dict
    fold_data: dict
    labels: np.ndarray
    accepted_cases: list
    fold_jobs: list = field(default_factory=list)
    metric: object = None
    investigate: object = None

    @property
    def work_directory(self) -> Path:
        return self.run_directory / artifacts.WORK_DIRECTORY_NAME


@dataclass
class StudyProgress:
    """The clock of one study, started by its first trial, against the window after which no trial may open."""

    window: float
    started: float | None = None
    opened_after_window: int = 0


class TrialLog:
    """The log of one study: one line of canonical JSON per trial, in the order the trials start."""

    def __init__(self, path):
        self.path = Path(path)
        with open(self.path, "xb"):
            pass
        self.records = []

    def append(self, record) -> None:
        artifacts.append_log_record(self.path, record)
        self.records.append(record)


def classify_fold_outcome(outcome) -> str:
    """Return the status of a trial as this fold-job leaves it; any outcome outside the closed list ends the launch."""
    if outcome.status == runner.COMPLETED:
        return COMPLETE
    if outcome.status == runner.TIMEOUT:
        return INCOMPLETE_TIMEOUT
    if outcome.status in (runner.ERROR, runner.CRASHED):
        return INCOMPLETE_ERROR
    if outcome.status == runner.BLOCKED:
        reasons = outcome.entry.get("reasons")
        if reasons == [runner.STOP_REASONS[fold_procedure.NOT_CONFIRMED]]:
            return INCOMPLETE_N_MAX
        if reasons == [runner.STOP_REASONS[fold_procedure.INCONSISTENT]]:
            return INCOMPLETE_STOP_RECORD
    raise LaunchBlocked(outcome.entry.get("reasons") or [outcome.status])


def _checked_fold_job(spec, context, violations_of) -> runner.FoldJobOutcome:
    """Run one fold-job, keep its entry and end the launch when the run directory holds a path it may not hold."""
    outcome = runner.run_fold_job(
        spec, context.fold_data[spec["fold"]], code_root=runner.CODE_ROOT, work_directory=context.work_directory
    )
    context.fold_jobs.append(outcome.entry)
    if violations_of(context.run_directory):
        raise LaunchBlocked([runner.STORAGE_VIOLATION])
    return outcome


def _fold_summary(fold, outcome) -> dict:
    return {
        "fold": fold,
        "status": outcome.status,
        "reasons": list(outcome.entry.get("reasons") or []),
        "startup_seconds": outcome.entry.get("startup_seconds"),
        "total_seconds": outcome.entry.get("total_seconds"),
    }


def run_trial_fold_jobs(model, params, context) -> tuple:
    """Run the fold-jobs of one trial, stopping at the first that does not complete.

    Return their outcomes by fold, their summaries for the trial log and the status of the trial.
    """
    outcomes, summaries = {}, []
    for fold in artifacts.FOLDS:
        job = {"job_kind": TRIAL_JOB, "model": model, "configuration": STUDY_CONFIGURATION, "fold": fold, "params": params}
        spec = runner.fold_job_spec(
            job, context.configurations, context.run_directory, True, context.accepted_cases, returns_margins=True,
            allow_plan_rows=True,
        )
        outcome = _checked_fold_job(spec, context, artifacts.study_storage_violations)
        summaries.append(_fold_summary(fold, outcome))
        status = classify_fold_outcome(outcome)
        if status != COMPLETE:
            return outcomes, summaries, status
        outcomes[fold] = outcome
    return outcomes, summaries, COMPLETE


def _out_of_fold(outcomes, context) -> tuple:
    """Return the fold, row position, probability and margin of every row of the five outcomes."""
    order = sorted(outcomes)
    positions = np.concatenate([context.fold_data[fold].valid_positions for fold in order])
    folds = np.concatenate([np.full(context.fold_data[fold].valid_positions.size, fold, dtype=np.int64) for fold in order])
    values = np.concatenate([outcomes[fold].values for fold in order])
    has_margins = all(outcomes[fold].margins is not None for fold in order)
    margins = np.concatenate([outcomes[fold].margins for fold in order]) if has_margins else None
    return folds, positions, values, margins


def write_trial_oof(model, number, arrays, context) -> str:
    """Write the out-of-fold file of one complete trial once and return its SHA-256."""
    folds, positions, values, margins = arrays
    path = context.run_directory / artifacts.trial_oof_path(model, number)
    return artifacts.write_oof_predictions(path, folds, positions, context.labels[positions], values, margins)


def make_objective(model, log, context, progress):
    """Return the objective of the study of ``model``: the mean of the five per-fold ROC-AUC values of a trial.

    An incomplete trial is written to the trial log before ``IncompleteTrial`` is raised. The per-fold values go to the
    trial log alone.
    """

    def objective(trial) -> float:
        now = time.perf_counter()
        if progress.started is None:
            progress.started = now
        elif now - progress.started > progress.window:
            progress.opened_after_window += 1
        params = suggest_params(trial, model)
        outcomes, summaries, status = run_trial_fold_jobs(model, params, context)
        entry = {
            "model": model,
            "trial_number": trial.number,
            "params": params,
            "status": status,
            "per_fold_roc_auc": None,
            "objective": None,
            "dec060_status": None,
            "oof_sha256": None,
            "fold_jobs": summaries,
        }
        if status != COMPLETE:
            log.append(entry)
            raise IncompleteTrial(status)
        arrays = _out_of_fold(outcomes, context)
        folds, positions, values, _ = arrays
        per_fold = context.metric.per_fold_roc_auc(folds, context.labels[positions], values)
        value = float(np.mean(per_fold))
        digest = write_trial_oof(model, trial.number, arrays, context)
        if artifacts.study_storage_violations(context.run_directory):
            raise LaunchBlocked([runner.STORAGE_VIOLATION])
        log.append(
            {**entry, "per_fold_roc_auc": per_fold, "objective": value, "dec060_status": context.investigate(value),
             "oof_sha256": digest}
        )
        return value

    return objective


def select_t(records):
    """Return the record of the best complete trial, the lowest trial number on a tie, or None when none is complete."""
    complete = [record for record in records if record["status"] == COMPLETE]
    if not complete:
        return None
    return min(complete, key=lambda record: (-record["objective"], record["trial_number"]))


def study_status(n_started, n_complete, n_m) -> str:
    """Return the status of a study; a study that started fewer than ``n_m`` trials was ended by its window."""
    if n_complete == 0:
        return STUDY_BLOCKED
    return BUDGET_LIMITED if n_started < n_m else COMPLETE


def t_status(dec060_status) -> str:
    """Return the status of T from the investigation status of the trial selected."""
    return HELD_T if dec060_status == FLAGGED else FINAL


def _plain_setting(value):
    """Return a setting in a form that canonical JSON accepts; a non-finite number becomes text."""
    if isinstance(value, np.generic):
        value = value.item()
    if isinstance(value, float) and not math.isfinite(value):
        return repr(value)
    if value is None or isinstance(value, (bool, int, float, str)):
        return value
    if isinstance(value, (list, tuple)):
        return [_plain_setting(item) for item in value]
    if isinstance(value, dict):
        return {str(key): _plain_setting(item) for key, item in value.items()}
    raise TypeError(f"a setting of type {type(value).__name__} has no canonical form")


def _estimator_and_preprocessing(model, params, configuration) -> tuple:
    numeric, string, eligible = (list(configuration[name]) for name in PREDICTOR_LIST_PARAMETERS)
    if model == runner.LR_WOE:
        pipeline = fold_procedure.woe_logistic_regression(numeric, string, eligible, params)
        return pipeline.named_steps["lr"], pipeline.named_steps["woe"]
    preprocessing = OneHotPreprocessor(
        numeric_predictors=numeric, string_predictors=string, eligible_predictors=eligible,
        branch=LINEAR if model == runner.LR else TREE,
    )
    if model == runner.LR:
        return fold_procedure.logistic_regression(params), preprocessing
    if model == runner.RF:
        return fold_procedure.random_forest(params), preprocessing
    if model == fold_procedure.XGBOOST:
        return fold_procedure.xgboost_classifier(params), preprocessing
    tuned = {name: value for name, value in params.items() if name != LEAF_SHARE}
    return fold_procedure.lightgbm_classifier(tuned), preprocessing


def configuration_settings(model, params, configuration) -> dict:
    """Return the full preprocessing and estimator configuration of a trial, fixed settings included.

    It comes from the registered constructors. The leaf-size share of LightGBM stays as sampled, since the count it
    becomes depends on the rows of each fit, and the predictor lists enter by their SHA-256.
    """
    estimator, preprocessing = _estimator_and_preprocessing(model, params, configuration)
    estimator_settings = estimator.get_params()
    if model == fold_procedure.LIGHTGBM:
        estimator_settings.pop("min_child_samples", None)
        estimator_settings[LEAF_SHARE] = params[LEAF_SHARE]
    lists = {name: list(configuration[name]) for name in runner.CONFIGURATION_FIELDS}
    return _plain_setting(
        {
            "model": model,
            "estimator": estimator_settings,
            "preprocessing": {
                name: value for name, value in preprocessing.get_params().items() if name not in PREDICTOR_LIST_PARAMETERS
            },
            "woe_alpha": ALPHA,
            "clip_quantiles": common.CLIP_QUANTILES,
            "clip_quantile_method": common.CLIP_QUANTILE_METHOD,
            "predictor_lists_sha256": artifacts.sha256_bytes(artifacts.canonical_json(lists)),
            "seed": fold_procedure.SEED,
            "n_max": fold_procedure.N_MAX,
            "patience": fold_procedure.PATIENCE,
            "inner_validation_share": fold_procedure.INNER_VALIDATION_SHARE,
            "threads": fold_procedure.N_JOBS,
        }
    )


def config_hash(model, params, configuration) -> str:
    """Return the SHA-256 of the canonical JSON of the configuration of a trial."""
    return artifacts.sha256_bytes(artifacts.canonical_json(configuration_settings(model, params, configuration)))


def build_t_record(model, study_name, records, n_m, configuration) -> dict:
    """Return the T record of a study from its trial records; it holds no metric, row count or class count."""
    n_started = len(records)
    n_complete = sum(1 for record in records if record["status"] == COMPLETE)
    selected = select_t(records)
    found = selected is not None
    return {
        "model": model,
        "study_name": study_name,
        "trial_number": selected["trial_number"] if found else None,
        "params": selected["params"] if found else None,
        "config_hash": config_hash(model, selected["params"], configuration) if found else None,
        "study_status": study_status(n_started, n_complete, n_m),
        "t_status": t_status(selected["dec060_status"]) if found else None,
        "dec060_status": selected["dec060_status"] if found else None,
        "oof_sha256": selected["oof_sha256"] if found else None,
        "n_trials_started": n_started,
        "n_trials_complete": n_complete,
    }


def _write_once(path, value) -> str:
    payload = artifacts.canonical_json(value)
    with open(path, "xb") as handle:
        handle.write(payload)
    return artifacts.sha256_bytes(payload)


def write_t_record(directory, record) -> str:
    """Write the T record of one study once, beside its trial log, and return its SHA-256."""
    return _write_once(Path(directory) / artifacts.T_RECORD_NAME, record)


def run_study(model, n_m, window, context) -> dict:
    """Run the study of ``model`` and return what the run manifest records of it; no metric is among it."""
    directory = context.run_directory / model
    directory.mkdir()
    log = TrialLog(directory / artifacts.TRIAL_LOG_NAME)
    progress = StudyProgress(window=window)
    study = create_study()
    study.optimize(
        make_objective(model, log, context, progress), n_trials=n_m, timeout=window, n_jobs=1, catch=(IncompleteTrial,),
        callbacks=[stop_at_n_m(n_m)],
    )
    elapsed = 0.0 if progress.started is None else time.perf_counter() - progress.started
    record = build_t_record(model, study.study_name, log.records, n_m, context.configurations[STUDY_CONFIGURATION])
    write_t_record(directory, record)
    return {
        **record,
        "trial_log_sha256": artifacts.file_sha256(log.path),
        "trials_opened_after_window": progress.opened_after_window,
        "window_overrun_seconds": max(0.0, elapsed - window),
    }


def build_best_params(arguments, results) -> dict:
    """Return the content of ``best_params.json`` from the five studies; it holds no metric, row count or class count."""
    fields = ("model", "study_name", "trial_number", "trial_log_sha256", "params", "config_hash", "study_status",
              "t_status", "dec060_status", "n_trials_started", "n_trials_complete")
    return {
        "schema_version": BEST_PARAMS_SCHEMA_VERSION,
        "protocol_version": arguments.protocol_version,
        "protocol_sha256": arguments.protocol_sha256,
        "step": STEP_LABEL,
        "run_id": arguments.run_id,
        "code_commit": arguments.code_commit,
        "configuration": STUDY_CONFIGURATION,
        "models": [{**{name: result[name] for name in fields}, "seed": fold_procedure.SEED} for result in results],
    }


def not_run_study(model) -> dict:
    """Return what ``best_params.json`` records of a study that never ran because an earlier study ended the launch."""
    return {
        "model": model,
        "study_name": None,
        "trial_number": None,
        "trial_log_sha256": None,
        "params": None,
        "config_hash": None,
        "study_status": STUDY_BLOCKED,
        "t_status": None,
        "dec060_status": None,
        "n_trials_started": 0,
        "n_trials_complete": 0,
    }


def write_best_params(run_directory, content) -> str:
    """Write ``best_params.json`` once and return its SHA-256."""
    return _write_once(Path(run_directory) / artifacts.BEST_PARAMS_NAME, content)


def check_run_directory_free(directory) -> None:
    """End the launch when the directory of its run already exists; the test comes before the directory is created."""
    if os.path.lexists(directory):
        raise LaunchBlocked(["run-directory-exists"])


def run_launcher_approval_check(repository_root, approval_code, token_kind, runs_directory, run_id, study_run_id=None, *,
                                code_root=runner.CODE_ROOT, python=None, timeout=runner.APPROVAL_CHECK_TIMEOUT_SECONDS,
                                work_parent=None) -> dict:
    """Run the approval check of a tuning launcher in a child process of its own and return its outcome.

    A child that times out, fails or answers in another form blocks.
    """
    request = artifacts.canonical_json({
        "repository_root": str(Path(repository_root).absolute()),
        "approval_code": approval_code,
        "token_kind": token_kind,
        "runs_directory": str(Path(runs_directory).absolute()),
        "run_id": run_id,
        "study_run_id": study_run_id,
    })
    with tempfile.TemporaryDirectory(dir=work_parent) as work:
        process = runner._start_child(
            [python or sys.executable, "-I", "-B", "-c", APPROVAL_CHECK_ENTRY, str(Path(code_root).absolute())], work,
        )
        try:
            output, _ = process.communicate(request, timeout=timeout)
        except subprocess.TimeoutExpired:
            runner._signal_group(process.pid, signal.SIGKILL)
            process.communicate()
            return {"status": runner.BLOCKED, "reasons": ["approval-check-timeout"]}
    try:
        outcome = json.loads(output.decode("utf-8"))
    except ValueError:
        outcome = None
    if process.returncode != 0 or not isinstance(outcome, dict) or outcome.get("status") not in (runner.APPROVED, runner.BLOCKED):
        return {"status": runner.BLOCKED, "reasons": ["approval-check-failed"]}
    return outcome


@dataclass(frozen=True)
class PreparedLaunch:
    """A launch whose arguments passed and whose token is approved; nothing has been loaded or created yet."""

    directory: Path
    configuration: dict
    accepted: list
    inputs: dict
    approval: dict


def prepare_launch(arguments, run_id_form, token_kind, study_run_id=None) -> PreparedLaunch:
    """Check the inputs of a launch, the directory of its run and its token, in that order."""
    runner._check_fit_arguments(arguments, run_id_form)
    if arguments.accepted_cases is None or arguments.accepted_cases_sha256 is None:
        raise runner.LaunchRefused("a tuning launch needs the accepted-case list and its SHA-256")
    configuration = runner.load_configuration(arguments.configuration_file, arguments.configuration_sha256)
    accepted, acceptances = runner._accepted_inputs(arguments, allow_plan_rows=True)
    directory = artifacts.run_directory(arguments.artifacts_root, STEP, arguments.run_id).absolute()
    check_run_directory_free(directory)
    approval = run_launcher_approval_check(
        arguments.repository_root, arguments.approval_code, token_kind, directory.parent, arguments.run_id, study_run_id
    )
    if approval.get("status") != runner.APPROVED:
        raise LaunchBlocked(approval.get("reasons") or ["approval-check-failed"])
    inputs = {**runner._fit_inputs(arguments, acceptances), "approval_code": arguments.approval_code}
    return PreparedLaunch(directory, configuration, accepted, inputs, approval)


def load_rows(arguments, configurations) -> runner.DevelopmentLoad:
    """Return the checked Development rows of a launch; a check that differs ends it before any fold-job."""
    load = runner._load_for_launch(arguments, configurations)
    if load.status != runner.LOADED:
        raise LaunchBlocked(load.reasons)
    return load


def start_run(arguments, prepared, configurations, load, run_kind, **recorded) -> tuple:
    """Create the run directory and write its manifest before the first fold-job; return the context and the manifest."""
    guard = [
        artifacts.column_guard_record(
            name, configuration["numeric_predictors"], configuration["string_predictors"],
            configuration["eligible_predictors"],
        )
        for name, configuration in configurations.items()
    ]
    fold_data = {fold: runner.split_fold(load.development, load.folds, fold) for fold in artifacts.FOLDS}
    for data in fold_data.values():
        runner._check_fold_data(data)
    prepared.directory.mkdir(parents=True, exist_ok=False)
    (prepared.directory / artifacts.WORK_DIRECTORY_NAME).mkdir()
    started = {
        "schema_version": artifacts.SCHEMA_VERSION,
        artifacts.MANIFEST_STATE: artifacts.MANIFEST_STARTED,
        **runner._run_metadata(arguments, prepared.inputs),
        "run_kind": run_kind,
        "seeds": {
            "estimator": fold_procedure.SEED,
            "inner_split": fold_procedure.SEED,
            "resampling": fold_procedure.SEED,
            "data_random_seed": fold_procedure.SEED,
            "sampler": fold_procedure.SEED,
        },
        "library_versions": {**runner.library_versions(), "optuna": optuna.__version__},
        "accepted_cases": prepared.accepted,
        "column_guard": guard,
        "development_checks": dict(load.checks),
        "approval": prepared.approval,
        **recorded,
    }
    artifacts.write_run_manifest(prepared.directory, started)
    context = RunContext(
        run_directory=prepared.directory, configurations=configurations, fold_data=fold_data,
        labels=load.development[common.LABEL_COLUMN].to_numpy(), accepted_cases=prepared.accepted,
    )
    return context, started


def _final_manifest(started, context, reasons, violations) -> dict:
    return {
        **started,
        artifacts.MANIFEST_STATE: artifacts.MANIFEST_FINAL,
        "halted": bool(reasons),
        "stop_reasons": list(dict.fromkeys(reasons)),
        "fold_jobs": context.fold_jobs,
        "storage_violations": violations,
        "artifacts": artifacts.directory_artifacts(context.run_directory),
    }


def _manifest_digest(directory) -> str:
    return artifacts.file_sha256(Path(directory) / artifacts.MANIFEST_NAME)


def launch_study(arguments) -> int:
    """Launch the five studies in sequence and print one status line; return 0, or 2 when the launch ends BLOCKED."""
    prepared = prepare_launch(arguments, STUDY_RUN_ID, STUDY_TOKEN)
    configurations = {STUDY_CONFIGURATION: prepared.configuration}
    load = load_rows(arguments, configurations)
    context, started = start_run(arguments, prepared, configurations, load, artifacts.STUDY_RUN)
    # Imported here so that the tuned main run, which computes no metric, never loads the scoring module.
    from . import scorer

    context.metric = scorer.TrialMetric(
        arguments.repository_root, arguments.approval_code, run_id=arguments.run_id, runs_directory=prepared.directory.parent
    )
    context.investigate = scorer.investigation_status
    silence_optuna()
    results, reasons = [], []
    try:
        for model in artifacts.MODELS:
            results.append(run_study(model, TRIAL_BUDGET[model], WINDOW_SECONDS, context))
            if results[-1]["study_status"] == STUDY_BLOCKED:
                break
        not_run = [not_run_study(model) for model in artifacts.MODELS[len(results):]]
        write_best_params(prepared.directory, build_best_params(arguments, [*results, *not_run]))
    except Exception as error:  # noqa: BLE001
        reasons = _stop_reasons(error)
    violations = artifacts.study_storage_violations(prepared.directory)
    if violations and not reasons:
        reasons = [runner.STORAGE_VIOLATION]
    blocked_studies = [result["model"] for result in results if result["study_status"] == STUDY_BLOCKED]
    status = BLOCKED_LAUNCH if reasons or blocked_studies else COMPLETED_LAUNCH
    final = {
        **_final_manifest(started, context, reasons, violations),
        "launch_status": status,
        "blocked_studies": blocked_studies,
        "studies": results,
    }
    artifacts.finalise_run_manifest(prepared.directory, final)
    print(f"STUDY LAUNCH: {status}; manifest SHA-256 {_manifest_digest(prepared.directory)}")
    return 0 if status == COMPLETED_LAUNCH else 2


def tuned_main_models(study_directory) -> dict:
    """Return the T record of each model of the study launch whose T is FINAL, every file checked against its manifest.

    Only the manifest, the T records and the digests of the out-of-fold files are used; no trial log is opened.
    """
    directory = Path(study_directory)
    try:
        manifest = json.loads((directory / artifacts.MANIFEST_NAME).read_bytes())
    except (OSError, ValueError):
        raise LaunchBlocked(["study-manifest-unreadable"]) from None
    if not isinstance(manifest, dict) or manifest.get("run_kind") != artifacts.STUDY_RUN:
        raise LaunchBlocked(["study-manifest-unreadable"])
    if (
        manifest.get(artifacts.MANIFEST_STATE) != artifacts.MANIFEST_FINAL
        or manifest.get("halted") is not False
        or manifest.get("launch_status") != COMPLETED_LAUNCH
    ):
        raise LaunchBlocked(["study-launch-not-ended-cleanly"])
    listed = manifest.get("artifacts") or {}
    records = {}
    for model in artifacts.MODELS:
        relative = f"{model}/{artifacts.T_RECORD_NAME}"
        path = directory / relative
        if not path.is_file() or artifacts.file_sha256(path) != listed.get(relative):
            raise LaunchBlocked(["t-record-differs-from-the-study-manifest"])
        record = json.loads(path.read_bytes())
        if record.get("t_status") != FINAL:
            continue
        if record.get("oof_sha256") != listed.get(artifacts.trial_oof_path(model, record["trial_number"])):
            raise LaunchBlocked(["t-record-differs-from-the-study-manifest"])
        records[model] = record
    if not records:
        raise LaunchBlocked(["no-final-t"])
    return records


def compare_with_best_trial(path, listed_sha256, positions, values, tolerance=runner.RERUN_TOLERANCE) -> tuple:
    """Compare the predictions of T with the out-of-fold file of the trial selected; return its outcome and reasons.

    The outcome is ``WITHIN-TOLERANCE`` or ``BLOCKED``. Both vectors must exist: a missing vector, a digest with no
    file behind it, a file that differs from its digest or rows that differ are each BLOCKED, as is a difference beyond
    the tolerance.
    """
    path = Path(path)
    if values is None or (listed_sha256 is None and not path.is_file()):
        return artifacts.COMPARISON_BLOCKED, ["vector-missing"]
    if not path.is_file():
        return artifacts.COMPARISON_BLOCKED, ["hashes-only"]
    if listed_sha256 is None or artifacts.file_sha256(path) != listed_sha256:
        return artifacts.COMPARISON_BLOCKED, ["out-of-fold-file-differs"]
    frame = pd.read_parquet(path, columns=["row_position", "probability"])
    trial_positions = frame["row_position"].to_numpy(dtype=np.int64)
    trial_values = frame["probability"].to_numpy(dtype=np.float64)
    tuned, trial = runner.prediction_hash(positions, values), runner.prediction_hash(trial_positions, trial_values)
    if tuned["status"] != runner.HASHED or trial["status"] != runner.HASHED:
        return artifacts.COMPARISON_BLOCKED, ["vector-not-hashable"]
    result = runner.compare_predictions((positions, values, tuned), (trial_positions, trial_values, trial))
    if result["comparison"] == runner.ROW_IDENTITY_MISMATCH:
        return artifacts.COMPARISON_BLOCKED, ["row-identity-mismatch"]
    if result["comparison"] == runner.EQUAL or result["largest_absolute_difference"] <= tolerance:
        return WITHIN_TOLERANCE, []
    return artifacts.COMPARISON_BLOCKED, ["difference-beyond-the-tolerance"]


def run_tuned_model(model, record, context, study_directory) -> tuple:
    """Run the five fold-jobs of one model with its T parameters, write its out-of-fold file and compare it.

    Any fold-job that does not complete ends the run. Return the outcome of the comparison and its reasons.
    """
    outcomes = {}
    for fold in artifacts.FOLDS:
        job = {
            "job_kind": CONFIGURATION_JOB, "model": model, "configuration": TUNED_CONFIGURATION, "fold": fold,
            "params": record["params"],
        }
        spec = runner.fold_job_spec(
            job, context.configurations, context.run_directory, True, context.accepted_cases, returns_margins=True,
            writes_fold_records=True, allow_plan_rows=True,
        )
        outcome = _checked_fold_job(spec, context, artifacts.tuned_run_storage_violations)
        if outcome.status != runner.COMPLETED:
            raise LaunchBlocked(outcome.entry.get("reasons") or [outcome.status])
        outcomes[fold] = outcome
    folds, positions, values, margins = _out_of_fold(outcomes, context)
    artifacts.write_oof_predictions(
        context.run_directory / artifacts.oof_predictions_path(model), folds, positions, context.labels[positions], values,
        margins,
    )
    trial_file = Path(study_directory) / artifacts.trial_oof_path(model, record["trial_number"])
    return compare_with_best_trial(trial_file, record["oof_sha256"], positions, values)


def launch_tuned_main(arguments) -> int:
    """Launch the tuned main run of the models whose T is FINAL and print one status line.

    It computes no metric. A blocked comparison of any model stops the run for every model. The final manifest holds the
    run-end record only when no stop occurred and every fold-job and comparison is done, and it is the last write.
    """
    if not STUDY_RUN_ID.fullmatch(arguments.study_run_id):
        raise runner.LaunchRefused("the study run identifier does not have the form of its run")
    prepared = prepare_launch(arguments, TUNED_RUN_ID, TUNED_TOKEN, study_run_id=arguments.study_run_id)
    study_directory = prepared.directory.parent / arguments.study_run_id
    records = tuned_main_models(study_directory)
    configurations = {TUNED_CONFIGURATION: prepared.configuration}
    load = load_rows(arguments, configurations)
    context, started = start_run(
        arguments, prepared, configurations, load, artifacts.TUNED_MAIN_RUN, study_run_id=arguments.study_run_id,
        models=list(records), rerun_tolerance=runner.RERUN_TOLERANCE,
    )
    comparisons, comparison_reasons, reasons = {}, {}, []
    try:
        for model, record in records.items():
            outcome, why = run_tuned_model(model, record, context, study_directory)
            comparisons[model], comparison_reasons[model] = outcome, why
            if outcome != WITHIN_TOLERANCE:
                raise LaunchBlocked(why)
    except Exception as error:  # noqa: BLE001
        reasons = _stop_reasons(error)
    violations = artifacts.tuned_run_storage_violations(prepared.directory)
    if violations and not reasons:
        reasons = [runner.STORAGE_VIOLATION]
    final = {
        **_final_manifest(started, context, reasons, violations),
        "t_comparison": comparisons,
        "t_comparison_reasons": comparison_reasons,
    }
    if not reasons:
        final[artifacts.RUN_END_FIELD] = artifacts.run_end_record()
    artifacts.finalise_run_manifest(prepared.directory, final)
    state = BLOCKED_LAUNCH if reasons else COMPLETED_LAUNCH
    print(f"TUNED MAIN RUN: {state}; manifest SHA-256 {_manifest_digest(prepared.directory)}")
    return 2 if reasons else 0


def add_study_arguments(command) -> None:
    """Add the inputs of the study launcher to ``command``."""
    runner._add_fit_arguments(command)
    command.add_argument("--approval-code", required=True)


def add_tuned_main_arguments(command) -> None:
    """Add the inputs of the tuned-main-run launcher to ``command``."""
    add_study_arguments(command)
    command.add_argument("--study-run-id", required=True)


def main(argv=None) -> int:
    """Run one launcher command and print one status line; return 0 when it ended as required and 2 otherwise."""
    parser = runner._LauncherParser(prog="tuning", description="Launch the five studies or the tuned main run.")
    commands = parser.add_subparsers(dest="command", required=True)
    add_study_arguments(commands.add_parser("study", help="the five studies, in sequence, under the study token"))
    add_tuned_main_arguments(commands.add_parser("tuned-main", help="the tuned main run, under its token"))
    arguments = parser.parse_args(argv)
    try:
        return launch_study(arguments) if arguments.command == "study" else launch_tuned_main(arguments)
    except runner.LaunchRefused as refusal:
        print(f"REFUSED: {refusal}")
        return 2
    except LaunchBlocked as blocked:
        print("BLOCKED: " + ", ".join(dict.fromkeys(blocked.reasons)))
        return 2
    except Exception as error:  # noqa: BLE001
        # Only the type is shown: the message of an error raised while the rows are read could quote a data value.
        print(f"ERROR: {type(error).__name__}")
        return 2


if __name__ == "__main__":
    sys.exit(main())
