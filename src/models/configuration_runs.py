"""Configuration runs: the T parameters of each model refit on the five folds under one configuration.

A configuration run reads the T records of its study run, checks its configuration-run token in a child process before
its first fold-job, runs the fold-jobs of the models of its matrix row with the weighting of its configuration and
writes one out-of-fold file per model and the per-fold records. It computes no metric. In an OS or US run, LightGBM on
the re-run fold is fitted a second time right after its reference fold-job and the two prediction vectors are compared
in memory; a re-run beyond the tolerance stops the run. The run manifest is written before the first fold-job and
replaced once at the end, the run-end record last.
"""

from __future__ import annotations

import json
import re
import signal
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

from . import artifacts, fold_procedure, predictor_lists, runner, tuning
from . import pipeline_common as common

CONFIGURATION_JOB = "configuration"
# The models of each configuration's row of the experiment matrix, in the order the run fits them.
MATRIX = {
    "CW": artifacts.MODELS,
    "OS": runner.BOOSTERS,
    "US": runner.BOOSTERS,
    "X": artifacts.MODELS,
    "A": artifacts.MODELS,
    "B": artifacts.MODELS,
    "C": artifacts.MODELS,
}
WEIGHTINGS = {
    "CW": fold_procedure.CLASS_WEIGHTING,
    "OS": fold_procedure.OVERSAMPLING,
    "US": fold_procedure.UNDERSAMPLING,
}
STEPS = {"CW": "step-3-5", "OS": "step-3-5", "US": "step-3-5", "X": "step-3-6", "A": "step-3-6", "B": "step-3-6",
         "C": "step-3-6"}
RUN_IDS = {
    name: re.compile(rf"step3{STEPS[name][-1]}-{name.lower()}-[0-9]{{2}}") for name in MATRIX
}
# The re-run of an OS or US run: LightGBM on this outer fold, right after its reference fold-job.
RERUN_CONFIGURATIONS = ("OS", "US")
RERUN_MODEL = fold_procedure.LIGHTGBM
RERUN_FOLD = 0
WITHIN_TOLERANCE = tuning.WITHIN_TOLERANCE
COMPLETED_LAUNCH = tuning.COMPLETED_LAUNCH
BLOCKED_LAUNCH = tuning.BLOCKED_LAUNCH
APPROVAL_CHECK_ENTRY = (
    "import sys; sys.path.insert(0, sys.argv[1]); "
    "from src.models import scorer; sys.exit(scorer.configuration_approval_check_main())"
)


def matrix_models(configuration, records) -> list:
    """Return the models of the configuration's matrix row, each with a FINAL T among ``records``.

    The T-record check returns only the models whose T is FINAL; a model of the row that it does not return ends the
    launch before its first fold-job.
    """
    models = list(MATRIX[configuration])
    if not set(models) <= set(records):
        raise tuning.LaunchBlocked(["matrix-model-without-final-t"])
    return models


def fold_job(configuration, model, fold, params) -> dict:
    """Return the fold-job of ``model`` on ``fold`` under ``configuration`` with the T parameters ``params``."""
    job = {"job_kind": CONFIGURATION_JOB, "model": model, "configuration": configuration, "fold": fold,
           "params": dict(params)}
    if WEIGHTINGS.get(configuration) is not None:
        job["weighting"] = WEIGHTINGS[configuration]
    return job


def storage_violations_of(configuration):
    """Return the storage check of a run of ``configuration``: only the models of its matrix row may hold files, and
    only an X run holds the column map and WOE tables."""
    fold_artifacts = configuration in runner.FOLD_ARTIFACT_CONFIGURATIONS
    models = MATRIX[configuration]
    return lambda directory: artifacts.configuration_run_storage_violations(
        directory, fold_artifacts=fold_artifacts, models=models
    )


def compare_rerun(positions, reference, rerun, tolerance=runner.RERUN_TOLERANCE) -> tuple:
    """Compare the predictions of the reference fold-job and of its re-run held in memory; return the outcome and
    its reasons.

    Both vectors must exist and cover the same rows; equal hashes, or a largest absolute difference no larger than the
    tolerance, are within the tolerance; anything else is BLOCKED.
    """
    if reference.values is None or rerun.status != runner.COMPLETED or rerun.values is None:
        return artifacts.COMPARISON_BLOCKED, ["vector-missing"]
    result = runner.compare_predictions(
        (positions, reference.values, reference.entry["prediction"]), (positions, rerun.values, rerun.entry["prediction"])
    )
    if result["comparison"] == runner.ROW_IDENTITY_MISMATCH:
        return artifacts.COMPARISON_BLOCKED, ["row-identity-mismatch"]
    if result["comparison"] == runner.EQUAL or result["largest_absolute_difference"] <= tolerance:
        return WITHIN_TOLERANCE, []
    return artifacts.COMPARISON_BLOCKED, ["difference-beyond-the-tolerance"]


@dataclass
class RerunOutcome:
    """The outcome of the re-run of an OS or US run, and the log entry of the re-run fold-job."""

    comparison: str | None = None
    reasons: list | None = None
    entry: dict | None = None


def run_configuration_models(configuration, models, records, context, rerun=None) -> RerunOutcome:
    """Run the fold-jobs of every model of the run and write the out-of-fold file of each; return the re-run outcome.

    Any fold-job that does not complete, a storage check that lists a path or a BLOCKED re-run ends the run with
    ``tuning.LaunchBlocked``; no later fold-job starts. The re-run writes no per-fold record. The outcome of the re-run
    is set on ``rerun`` before a BLOCKED re-run ends the run, so the caller records it.
    """
    violations_of = storage_violations_of(configuration)
    rerun = RerunOutcome() if rerun is None else rerun
    for model in models:
        outcomes = {}
        for fold in artifacts.FOLDS:
            job = fold_job(configuration, model, fold, records[model]["params"])
            spec = runner.fold_job_spec(
                job, context.configurations, context.run_directory, True, context.accepted_cases, returns_margins=True,
                writes_fold_records=True, allow_plan_rows=True,
            )
            outcome = tuning._checked_fold_job(spec, context, violations_of)
            if outcome.status != runner.COMPLETED:
                raise tuning.LaunchBlocked(outcome.entry.get("reasons") or [outcome.status])
            outcomes[fold] = outcome
            if configuration in RERUN_CONFIGURATIONS and model == RERUN_MODEL and fold == RERUN_FOLD:
                result = _rerun(job, outcome, context, violations_of)
                rerun.comparison, rerun.reasons, rerun.entry = result.comparison, result.reasons, result.entry
                if rerun.comparison != WITHIN_TOLERANCE:
                    raise tuning.LaunchBlocked(rerun.reasons)
        folds, positions, values, margins = tuning._out_of_fold(outcomes, context)
        artifacts.write_oof_predictions(
            context.run_directory / artifacts.oof_predictions_path(model), folds, positions, context.labels[positions],
            values, margins,
        )
        if violations_of(context.run_directory):
            raise tuning.LaunchBlocked([runner.STORAGE_VIOLATION])
    return rerun


def _rerun(job, reference, context, violations_of) -> RerunOutcome:
    spec = runner.fold_job_spec(
        job, context.configurations, context.run_directory, True, context.accepted_cases, returns_margins=True,
        allow_plan_rows=True,
    )
    outcome = runner.run_fold_job(
        spec, context.fold_data[spec["fold"]], code_root=runner.CODE_ROOT, work_directory=context.work_directory
    )
    if violations_of(context.run_directory):
        return RerunOutcome(artifacts.COMPARISON_BLOCKED, [runner.STORAGE_VIOLATION], outcome.entry)
    comparison, reasons = compare_rerun(context.fold_data[spec["fold"]].valid_positions, reference, outcome)
    return RerunOutcome(comparison, reasons, outcome.entry)


def finish_run(configuration, models, records, context, started) -> int:
    """Run the models, write the final manifest and print one status line; return 0 when the run ended with no stop.

    The final manifest records the re-run outcome of an OS or US run and holds the run-end record only when no stop
    occurred and every fold-job and the re-run are done; it is the last write of the launcher.
    """
    reasons, rerun = [], RerunOutcome()
    try:
        run_configuration_models(configuration, models, records, context, rerun)
    except Exception as error:  # noqa: BLE001
        reasons = tuning._stop_reasons(error)
    violations = storage_violations_of(configuration)(context.run_directory)
    if violations and not reasons:
        reasons = [runner.STORAGE_VIOLATION]
    final = tuning._final_manifest(started, context, reasons, violations)
    if configuration in RERUN_CONFIGURATIONS:
        final["rerun_comparison"] = rerun.comparison
        final["rerun_reasons"] = rerun.reasons
        final["rerun_jobs"] = [] if rerun.entry is None else [rerun.entry]
    if not reasons:
        final[artifacts.RUN_END_FIELD] = artifacts.run_end_record()
    artifacts.finalise_run_manifest(context.run_directory, final)
    state = BLOCKED_LAUNCH if reasons else COMPLETED_LAUNCH
    digest = artifacts.file_sha256(context.run_directory / artifacts.MANIFEST_NAME)
    print(f"CONFIGURATION RUN {configuration}: {state}; manifest SHA-256 {digest}")
    return 2 if reasons else 0


def run_configuration_approval_check(repository_root, approval_code, runs_directory, run_id, configuration,
                                     study_run_id, study_directory, models, *, code_root=runner.CODE_ROOT,
                                     python=None, timeout=runner.APPROVAL_CHECK_TIMEOUT_SECONDS, work_parent=None) -> dict:
    """Run the approval check of the configuration-run token in a child process of its own and return its outcome.

    A child that times out, fails or answers in another form blocks.
    """
    request = artifacts.canonical_json({
        "repository_root": str(Path(repository_root).absolute()),
        "approval_code": approval_code,
        "runs_directory": str(Path(runs_directory).absolute()),
        "run_id": run_id,
        "configuration": configuration,
        "study_run_id": study_run_id,
        "study_directory": str(Path(study_directory).absolute()),
        "models": list(models),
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


def check_configuration_file(configuration, configuration_sha256, predictors, study_directory) -> None:
    """Refuse a configuration file that does not belong to ``configuration``.

    CW, OS and US run on the configuration of the study run, so their file must have the SHA-256 that the study
    manifest records for its own; X, A, B and C run on predictor lists derived from it, so theirs must not have it; and
    no list of an X file may name one of the three EXT_SOURCE predictors.
    """
    try:
        manifest = json.loads((Path(study_directory) / artifacts.MANIFEST_NAME).read_bytes())
        study_sha256 = manifest["inputs"]["configuration_sha256"]
    except (OSError, ValueError, KeyError, TypeError):
        raise tuning.LaunchBlocked(["study-manifest-unreadable"]) from None
    if configuration in WEIGHTINGS:
        if configuration_sha256 != study_sha256:
            raise runner.LaunchRefused("the configuration file of this run is not the configuration of its study run")
    elif configuration_sha256 == study_sha256:
        raise runner.LaunchRefused("the predictor-list file of this run is the configuration of its study run")
    listed = {name for field in predictor_lists.LIST_FIELDS for name in predictors[field]}
    if configuration == "X" and listed & set(predictor_lists.EXT_SOURCES):
        raise runner.LaunchRefused("the predictor-list file of X names an EXT_SOURCE predictor")


@dataclass(frozen=True)
class PreparedConfigurationLaunch:
    """A configuration launch whose inputs passed and whose token is approved; nothing is loaded or created yet."""

    configuration: str
    directory: Path
    predictors: dict
    accepted: list
    inputs: dict
    approval: dict
    records: dict
    models: list


def prepare_configuration_launch(arguments, approval_check=None) -> PreparedConfigurationLaunch:
    """Check the inputs of a configuration launch, the directory of its run, the T records, the configuration file
    against the configuration and its token, in that order.

    The predictor-list file and the accepted-case list are refused when their SHA-256 differs from the command line; a
    listed case needs the commit of the row that accepted it; the directory of the run must not exist; the configuration
    file must belong to the configuration, as ``check_configuration_file`` states.
    """
    configuration = arguments.configuration
    if configuration not in MATRIX:
        raise runner.LaunchRefused("the configuration is not one of " + ", ".join(MATRIX))
    if not tuning.STUDY_RUN_ID.fullmatch(arguments.study_run_id):
        raise runner.LaunchRefused("the study run identifier does not have the form of its run")
    runner._check_fit_arguments(arguments, RUN_IDS[configuration])
    if arguments.accepted_cases is None or arguments.accepted_cases_sha256 is None:
        raise runner.LaunchRefused("a configuration launch needs the accepted-case list and its SHA-256")
    predictors = runner.load_configuration(arguments.configuration_file, arguments.configuration_sha256)
    accepted, acceptances = runner._accepted_inputs(arguments, allow_plan_rows=True)
    directory = artifacts.run_directory(arguments.artifacts_root, STEPS[configuration], arguments.run_id).absolute()
    tuning.check_run_directory_free(directory)
    study_directory = artifacts.run_directory(arguments.artifacts_root, tuning.STEP, arguments.study_run_id).absolute()
    records = tuning.tuned_main_models(study_directory)
    models = matrix_models(configuration, records)
    check_configuration_file(configuration, arguments.configuration_sha256, predictors, study_directory)
    check = approval_check or run_configuration_approval_check
    approval = check(
        arguments.repository_root, arguments.approval_code, directory.parent, arguments.run_id, configuration,
        arguments.study_run_id, study_directory, models,
    )
    if approval.get("status") != runner.APPROVED:
        raise tuning.LaunchBlocked(approval.get("reasons") or ["approval-check-failed"])
    inputs = {**runner._fit_inputs(arguments, acceptances), "approval_code": arguments.approval_code}
    return PreparedConfigurationLaunch(configuration, directory, predictors, accepted, inputs, approval, records, models)


def start_configuration_run(arguments, prepared, load) -> tuple:
    """Create the run directory and write its manifest before the first fold-job; return the context and the manifest."""
    configurations = {prepared.configuration: prepared.predictors}
    guard = [
        artifacts.column_guard_record(
            prepared.configuration, prepared.predictors["numeric_predictors"], prepared.predictors["string_predictors"],
            prepared.predictors["eligible_predictors"],
        )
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
        "run_kind": artifacts.CONFIGURATION_RUN,
        "configuration": prepared.configuration,
        "study_run_id": arguments.study_run_id,
        "models": list(prepared.models),
        "weighting": WEIGHTINGS.get(prepared.configuration),
        "seeds": {
            "estimator": fold_procedure.SEED,
            "inner_split": fold_procedure.SEED,
            "resampling": fold_procedure.SEED,
            "data_random_seed": fold_procedure.SEED,
        },
        "library_versions": runner.library_versions(),
        "accepted_cases": prepared.accepted,
        "column_guard": guard,
        "development_checks": dict(load.checks),
        "approval": prepared.approval,
        "rerun_tolerance": runner.RERUN_TOLERANCE,
    }
    artifacts.write_run_manifest(prepared.directory, started)
    context = tuning.RunContext(
        run_directory=prepared.directory, configurations=configurations, fold_data=fold_data,
        labels=load.development[common.LABEL_COLUMN].to_numpy(), accepted_cases=prepared.accepted,
    )
    return context, started


def launch_configuration_run(arguments) -> int:
    """Launch one configuration run and print one status line; return 0, or 2 when it ends BLOCKED."""
    prepared = prepare_configuration_launch(arguments)
    load = tuning.load_rows(arguments, {prepared.configuration: prepared.predictors})
    context, started = start_configuration_run(arguments, prepared, load)
    return finish_run(prepared.configuration, prepared.models, prepared.records, context, started)


def main(argv=None) -> int:
    """Run one configuration launch and print one status line; return 0 when it ended as required and 2 otherwise."""
    parser = runner._LauncherParser(prog="configuration_runs", description="Launch one configuration run.")
    tuning.add_study_arguments(parser)
    parser.add_argument("--configuration", required=True, choices=tuple(MATRIX))
    parser.add_argument("--study-run-id", required=True)
    arguments = parser.parse_args(argv)
    try:
        return launch_configuration_run(arguments)
    except runner.LaunchRefused as refusal:
        print(f"REFUSED: {refusal}")
        return 2
    except tuning.LaunchBlocked as blocked:
        print("BLOCKED: " + ", ".join(dict.fromkeys(blocked.reasons)))
        return 2
    except Exception as error:  # noqa: BLE001
        # Only the type is shown: the message of an error raised while the rows are read could quote a data value.
        print(f"ERROR: {type(error).__name__}")
        return 2


if __name__ == "__main__":
    sys.exit(main())
