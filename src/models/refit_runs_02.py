"""Refit runs: one model of one carried configuration refitted on full Development, then refitted again and compared.

The launcher reads its inputs in the parent and checks each before any fit: pin file 1 against the SHA-256 it is given;
the run manifest of the source run, the run manifest of the study run that it names and the results of the imbalance
comparisons, each against pin file 1; the configuration file against the SHA-256 it is given and the value that both
manifests record; and the refit token, checked in a child process of its own. The re-run tolerance is read from the
protocol file whose SHA-256 the token names and must equal the registered value of the runner. The Development rows are
read once, in the parent, through the read path of the fit runs; the refit job runs in a child that receives its rows
from the parent through a pipe and never opens the feature table. No accepted-case list is read: a predictor of the LR
branch that is all one or entirely missing blocks the refit.

The refit job fits the preprocessing and the estimator on all Development rows with the parameters of the T record,
the median of the five fold n_best of the source run as the rounds of a booster, the class weights or the resampling of
the configuration, and predicts the Development rows. The parent compares the predictions of the refit and of its re-run
in memory, writes the fitted model of the refit, writes the run manifest before the first refit job and replaces it
once at the end, the run-end record last. It computes no metric and prints one status line.
"""

from __future__ import annotations

import contextlib
import io
import json
import os
import pickle
import re
import signal
import statistics
import subprocess
import sys
import tempfile
import threading
import time
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.exceptions import ConvergenceWarning

from . import artifacts, configuration_runs, fold_procedure, pin_files, runner, tuning
from . import pipeline_common as common
from .pipeline_onehot import LINEAR, TREE, OneHotPreprocessor

STEP = "step-3-8"
SOURCE_STEPS = {"T": tuning.STEP, "CW": "step-3-5", "OS": "step-3-5", "US": "step-3-5"}
RUN_ID = re.compile(rf"step38-refit-({'|'.join(artifacts.MODELS)})-({'|'.join(SOURCE_STEPS)})-[0-9]{{2}}")
WEIGHTINGS = configuration_runs.WEIGHTINGS
REFIT_JOB = "refit"
WITHIN_TOLERANCE = tuning.WITHIN_TOLERANCE
COMPLETED_LAUNCH = tuning.COMPLETED_LAUNCH
BLOCKED_LAUNCH = tuning.BLOCKED_LAUNCH
MODEL_FRAME = b"F"
SPEC_FIELDS = ("model", "configuration", "params", "rounds", "weighting", *runner.CONFIGURATION_FIELDS)
CHILD_ENTRY = (
    "import sys; sys.path.insert(0, sys.argv[1]); "
    "from src.models import refit_runs; sys.exit(refit_runs.child_main(sys.argv[1]))"
)
APPROVAL_CHECK_ENTRY = (
    "import sys; sys.path.insert(0, sys.argv[1]); "
    "from src.models import scorer; sys.exit(scorer.refit_approval_check_main())"
)
_TOLERANCE_SECTION = "### 17.3 "
_REGISTERED_TOLERANCE = re.compile(r"Final tolerance \[[^\]]*\] \([^)]*\): ([0-9.]+e-[0-9]+) for every model\.")


def registered_tolerance(protocol_bytes) -> float:
    """Return the final tolerance of the protocol's tolerance section; raise ``tuning.LaunchBlocked`` when the section
    does not give exactly one."""
    lines = protocol_bytes.decode("utf-8").splitlines()
    starts = [index for index, line in enumerate(lines) if line.startswith(_TOLERANCE_SECTION)]
    if len(starts) != 1:
        raise tuning.LaunchBlocked(["tolerance-not-registered"])
    end = next((index for index in range(starts[0] + 1, len(lines)) if lines[index].startswith("#")), len(lines))
    found = _REGISTERED_TOLERANCE.findall(" ".join(lines[starts[0] + 1:end]))
    if len(found) != 1:
        raise tuning.LaunchBlocked(["tolerance-not-registered"])
    return float(found[0])


def check_tolerance(protocol_bytes) -> float:
    """Return the re-run tolerance after checking that the protocol registers the value the runner holds."""
    tolerance = registered_tolerance(protocol_bytes)
    if tolerance != runner.RERUN_TOLERANCE:
        raise tuning.LaunchBlocked(["tolerance-differs-from-the-runner"])
    return tolerance


def refit_rounds(model, fold_n_best) -> tuple:
    """Return the rounds of a booster refit, the median of the five fold n_best, and their description; LR, LR + WOE
    and RF take no rounds."""
    if model not in runner.BOOSTERS:
        return None, None
    values = list(fold_n_best or [])
    if len(values) != len(artifacts.FOLDS) or any(isinstance(value, bool) or not isinstance(value, int) or value < 1
                                                 for value in values):
        raise tuning.LaunchBlocked(["fold-n-best-missing"])
    description = {
        "median": int(statistics.median(values)),
        "mean": statistics.fmean(values),
        "minimum": min(values),
        "maximum": max(values),
        "sd": statistics.stdev(values),
    }
    return description["median"], description


def refit_spec(model, configuration, params, rounds, predictors) -> dict:
    """Return the specification that a refit child receives."""
    return {
        "model": model,
        "configuration": configuration,
        "params": dict(params or {}),
        "rounds": rounds,
        "weighting": WEIGHTINGS.get(configuration),
        **{field: list(predictors[field]) for field in runner.CONFIGURATION_FIELDS},
    }


def _new_record(spec) -> dict:
    spec = spec if isinstance(spec, dict) else {}
    return {
        "status": runner.COMPLETED,
        "reasons": [],
        "error_type": None,
        "model": spec.get("model"),
        "configuration": spec.get("configuration"),
        "rounds": spec.get("rounds"),
        "rows": None,
        "identifiers_sha256": None,
        "fit_rows_identifiers_sha256": None,
        "estimator_fit_calls": 0,
        "convergence_warnings": 0,
        "blocking_cases": None,
        "fitted_model_sha256": None,
        "sent_predictions_sha256": None,
    }


def fit_refit_job(spec, rows) -> tuple:
    """Fit one refit job on the Development ``rows`` and predict them; return its record, the predictions and the
    pickled fitted preprocessing and estimator, the last two None when the job is blocked."""
    unknown = sorted(set(spec) - set(SPEC_FIELDS))
    if unknown:
        raise ValueError(f"unknown refit fields: {unknown}")
    model, params, rounds, weighting = spec["model"], spec["params"], spec["rounds"], spec["weighting"]
    labels = runner._fold_train_labels(rows)
    identifiers = rows[common.KEY_COLUMN].to_numpy(dtype=np.int64)
    record = _new_record(spec)
    record["rows"] = int(len(rows))
    record["identifiers_sha256"] = artifacts.identifiers_sha256(identifiers)
    estimator = None
    if model == runner.LR_WOE:
        pipeline = fold_procedure.woe_logistic_regression(
            spec["numeric_predictors"], spec["string_predictors"], spec["eligible_predictors"], params
        )
        preprocessor, estimator = pipeline.named_steps["woe"], pipeline.named_steps["lr"]
        preprocessor.fit(rows, labels)
    else:
        preprocessor = OneHotPreprocessor(
            numeric_predictors=list(spec["numeric_predictors"]), string_predictors=list(spec["string_predictors"]),
            eligible_predictors=list(spec["eligible_predictors"]), branch=LINEAR if model == runner.LR else TREE,
        )
        preprocessor.fit(rows)
    if model == runner.LR:
        kinds = dict(preprocessor.numeric_kinds_)
        record["blocking_cases"] = [{"predictor": name, "case": kind} for name, kind in kinds.items()
                                    if kind in runner.BLOCKING_CASES]
        if record["blocking_cases"]:
            record.update(status=runner.BLOCKED, reasons=[runner.BLOCKED_CASE])
            return record, None, None
    matrix = preprocessor.transform(rows)
    positions, weights = fold_procedure.training_rows(labels, weighting)
    record["fit_rows_identifiers_sha256"] = artifacts.identifiers_sha256(identifiers[positions])
    if model == fold_procedure.XGBOOST:
        estimator = fold_procedure.xgboost_classifier(params, n_estimators=rounds)
    elif model == fold_procedure.LIGHTGBM:
        estimator = fold_procedure.lightgbm_classifier(params, n_estimators=rounds, n_fit_rows=int(positions.size))
    elif model == runner.LR:
        estimator = fold_procedure.logistic_regression(params)
    elif model == runner.RF:
        estimator = fold_procedure.random_forest(params)
    if model in runner.BOOSTERS and not fold_procedure.check_refit_rounds(estimator, rounds):
        raise ValueError("the refit is not set to the median rounds")
    dense = np.asarray(matrix, dtype=np.float64) if model in runner.BOOSTERS else matrix
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", ConvergenceWarning)
        if model == fold_procedure.XGBOOST:
            estimator.fit(dense[positions], labels[positions], sample_weight=weights, verbose=False)
        elif model == fold_procedure.LIGHTGBM:
            estimator.fit(dense[positions], labels[positions], sample_weight=weights, categorical_feature=[])
        else:
            # Only the boosters resample, so the other models fit every row, with the class weights of CW.
            fold_procedure.fit_weighted(estimator, matrix, labels, weights)
    record["estimator_fit_calls"] = 1
    record["convergence_warnings"] = sum(1 for item in caught if issubclass(item.category, ConvergenceWarning))
    if model in runner.BOOSTERS:
        predictions = estimator.predict_proba(dense)[:, 1]
    else:
        predictions = fold_procedure.predict_positive(estimator, matrix)
    fitted = pickle.dumps({"preprocessing": preprocessor, "estimator": estimator}, protocol=5)
    record["fitted_model_sha256"] = artifacts.sha256_bytes(fitted)
    return record, np.asarray(predictions, dtype=np.float64), fitted


def child_main(code_root) -> int:
    """Run one refit job in this child process; return 0 after a completed or blocked job and 1 after an error.

    Standard input holds the specification and the Development rows; standard output carries frames only: a ready
    signal, the predictions, the pickled fitted model and the record, in that order. An error record names the
    exception type only, never its message.
    """
    frames = os.fdopen(os.dup(1), "wb")
    null = os.open(os.devnull, os.O_WRONLY)
    os.dup2(null, 1)
    os.close(null)
    spec = None
    try:
        source = sys.stdin.buffer
        spec = json.loads(runner._read_payload(source).decode("utf-8"))
        rows = pd.read_parquet(io.BytesIO(runner._read_payload(source)))
        runner._write_frame(frames, runner.READY)
        record, predictions, fitted = fit_refit_job(spec, rows)
        if predictions is not None:
            payload = predictions.astype("<f8").tobytes()
            runner._write_frame(frames, runner.PREDICTIONS, payload)
            record["sent_predictions_sha256"] = artifacts.sha256_bytes(payload)
            runner._write_frame(frames, MODEL_FRAME, fitted)
        runner._write_frame(frames, runner.RECORD, artifacts.canonical_json(record))
        return 0
    except Exception as error:
        record = {**_new_record(spec), "status": runner.ERROR, "error_type": type(error).__name__}
        with contextlib.suppress(OSError):
            runner._write_frame(frames, runner.RECORD, artifacts.canonical_json(record))
        return 1


def classify_refit_job(*, timed_out, exit_code, frames, malformed, expected_rows) -> tuple:
    """Return (status, reasons, record, prediction bytes, fitted model bytes) of a finished refit child, from its exit
    status, its frames and its record's status field only."""
    if timed_out:
        return runner.TIMEOUT, ["refit-job-timeout"], None, None, None
    tags = [tag for tag, _, _ in frames]
    payloads = {tag: payload for tag, payload, _ in frames}
    known = {runner.READY, runner.PREDICTIONS, MODEL_FRAME, runner.RECORD}
    if malformed or len(tags) != len(set(tags)) or not set(tags) <= known or runner.RECORD not in payloads:
        return runner.PROTOCOL_ERROR, ["malformed-output"], None, None, None
    try:
        record = json.loads(payloads[runner.RECORD].decode("utf-8"))
    except ValueError:
        return runner.PROTOCOL_ERROR, ["unreadable-record"], None, None, None
    if not isinstance(record, dict) or set(record) != set(_new_record(None)):
        return runner.PROTOCOL_ERROR, ["unexpected-record-fields"], None, None, None
    predictions, fitted = payloads.get(runner.PREDICTIONS), payloads.get(MODEL_FRAME)
    status = record["status"]
    if status == runner.ERROR and exit_code == 1 and predictions is None:
        return runner.ERROR, ["refit-job-error"], record, None, None
    if status == runner.BLOCKED and exit_code == 0 and predictions is None and record["reasons"]:
        return runner.BLOCKED, list(record["reasons"]), record, None, None
    if status == runner.COMPLETED and exit_code == 0 and predictions is not None and fitted is not None:
        if len(predictions) != 8 * expected_rows or artifacts.sha256_bytes(predictions) != record["sent_predictions_sha256"]:
            return runner.PROTOCOL_ERROR, ["prediction-bytes-differ"], record, None, None
        if artifacts.sha256_bytes(fitted) != record["fitted_model_sha256"]:
            return runner.PROTOCOL_ERROR, ["fitted-model-bytes-differ"], record, None, None
        return runner.COMPLETED, [], record, predictions, fitted
    return runner.PROTOCOL_ERROR, ["exit-status-and-record-disagree"], record, None, None


def run_refit_job(spec, rows, *, code_root=runner.CODE_ROOT, work_directory, python=None,
                  timeout=runner.FOLD_JOB_TIMEOUT_SECONDS) -> dict:
    """Run one refit job in its own child process and return its status, reasons, record, predictions in memory, their
    hash against the Development row positions and the fitted model bytes."""
    work_directory = Path(work_directory).absolute()
    payloads = [artifacts.canonical_json(spec), runner._parquet_bytes(rows)]
    started = time.perf_counter()
    process = runner._start_child(
        [python or sys.executable, "-I", "-B", "-c", CHILD_ENTRY, str(Path(code_root).absolute())], work_directory,
    )
    writer = threading.Thread(target=runner._send_payloads, args=(process.stdin, payloads), daemon=True)
    reader = runner._FrameReader(process.stdout)
    writer.start()
    reader.start()
    timed_out, exit_code, _ = runner._wait(process, started + timeout)
    writer.join()
    reader.join()
    status, reasons, record, payload, fitted = classify_refit_job(
        timed_out=timed_out, exit_code=exit_code, frames=reader.frames, malformed=reader.malformed,
        expected_rows=len(rows),
    )
    values, prediction = None, None
    if status == runner.COMPLETED:
        values = np.frombuffer(payload, dtype="<f8").astype(np.float64)
        prediction = runner.prediction_hash(np.arange(len(rows), dtype=np.int64), values)
        if prediction["status"] != runner.HASHED:
            status, reasons, values, fitted = runner.BLOCKED, [prediction["reason"]], None, None
    return {"status": status, "reasons": reasons, "record": record, "values": values, "prediction": prediction,
            "fitted": fitted, "exit_code": exit_code, "timed_out": timed_out}


def compare_refits(reference, rerun, tolerance) -> tuple:
    """Compare the predictions of a refit and of its re-run held in memory; return the outcome, its reasons and the
    largest absolute difference.

    Both vectors must exist and cover the same rows; equal hashes, or a largest absolute difference no larger than the
    tolerance, are within the tolerance; anything else is BLOCKED.
    """
    if reference.get("values") is None or rerun.get("values") is None:
        return artifacts.COMPARISON_BLOCKED, ["vector-missing"], None
    keys = np.arange(reference["values"].size, dtype=np.int64)
    result = runner.compare_predictions(
        (keys, reference["values"], reference["prediction"]), (keys, rerun["values"], rerun["prediction"])
    )
    if result["comparison"] == runner.ROW_IDENTITY_MISMATCH:
        return artifacts.COMPARISON_BLOCKED, ["row-identity-mismatch"], None
    largest = 0.0 if result["comparison"] == runner.EQUAL else result["largest_absolute_difference"]
    if largest <= tolerance:
        return WITHIN_TOLERANCE, [], largest
    return artifacts.COMPARISON_BLOCKED, ["difference-beyond-the-tolerance"], largest


def check_configuration_sha256(configuration_sha256, source_manifest, study_manifest) -> None:
    """End the launch when the configuration file given differs from the configuration of the source run or of the
    study run."""
    recorded = [((manifest or {}).get("inputs") or {}).get("configuration_sha256")
                for manifest in (source_manifest, study_manifest)]
    if any(value != configuration_sha256 for value in recorded):
        raise tuning.LaunchBlocked(["configuration-differs-from-the-source-run"])


def run_refit_approval_check(request, *, code_root=runner.CODE_ROOT, python=None,
                             timeout=runner.APPROVAL_CHECK_TIMEOUT_SECONDS, work_parent=None) -> dict:
    """Run the approval check of the refit token in a child process of its own and return its outcome; a child that
    times out, fails or answers in another form blocks."""
    with tempfile.TemporaryDirectory(dir=work_parent) as work:
        process = runner._start_child(
            [python or sys.executable, "-I", "-B", "-c", APPROVAL_CHECK_ENTRY, str(Path(code_root).absolute())], work,
        )
        try:
            output, _ = process.communicate(artifacts.canonical_json(request), timeout=timeout)
        except subprocess.TimeoutExpired:
            runner._signal_group(process.pid, signal.SIGKILL)
            process.communicate()
            return {"status": runner.BLOCKED, "reasons": ["approval-check-timeout"]}
    try:
        outcome = json.loads(output.decode("utf-8"))
    except ValueError:
        outcome = None
    if process.returncode != 0 or not isinstance(outcome, dict) or outcome.get("status") not in (runner.APPROVED,
                                                                                               runner.BLOCKED):
        return {"status": runner.BLOCKED, "reasons": ["approval-check-failed"]}
    return outcome


def _pinned_json(pins, root, path, kind):
    try:
        return json.loads(pin_files.read_pinned(pins, root, Path(path).absolute().relative_to(root).as_posix(), kind))
    except pin_files.PinFileRefused as refused:
        raise tuning.LaunchBlocked([refused.reason]) from None


def prepare_refit_launch(arguments, approval_check=None) -> dict:
    """Check every input of a refit launch before any row is read, in the order of the launcher's docstring; return
    what the launch needs."""
    match = RUN_ID.fullmatch(arguments.run_id)
    if match is None or match.groups() != (arguments.model, arguments.configuration):
        raise runner.LaunchRefused("the run identifier does not name the model and configuration of the refit")
    runner._check_fit_arguments(arguments, RUN_ID)
    if arguments.accepted_cases is not None or arguments.accepted_cases_sha256 is not None or arguments.acceptance:
        raise runner.LaunchRefused("a refit launch reads no accepted-case list")
    root = Path(arguments.repository_root).absolute()
    try:
        pins = pin_files.read_pin_file(arguments.pin_file_1, arguments.pin_file_1_sha256)
    except pin_files.PinFileRefused as refused:
        raise tuning.LaunchBlocked([refused.reason]) from None
    source_directory = artifacts.run_directory(arguments.artifacts_root, SOURCE_STEPS[arguments.configuration],
                                               arguments.source_run_id).absolute()
    # Seed runs are pinned by their path from the output root, the parent of the artifacts root.
    seed_root = Path(arguments.artifacts_root).absolute().parent
    source_manifest = _pinned_json(pins, seed_root, source_directory / artifacts.MANIFEST_NAME, pin_files.RUN_MANIFEST)
    study_run_id = source_manifest.get("study_run_id") if isinstance(source_manifest, dict) else None
    if not isinstance(study_run_id, str) or not tuning.STUDY_RUN_ID.fullmatch(study_run_id):
        raise tuning.LaunchBlocked(["source-manifest-names-no-study-run"])
    study_directory = artifacts.run_directory(arguments.artifacts_root, tuning.STEP, study_run_id).absolute()
    study_manifest = _pinned_json(pins, seed_root, study_directory / artifacts.MANIFEST_NAME, pin_files.RUN_MANIFEST)
    results = _pinned_json(pins, root, root / arguments.imbalance_results, pin_files.COMPARISON_RESULTS)
    if not isinstance(results, dict) or results.get("step") != "3.5" or not isinstance(results.get("tb1"), dict):
        raise tuning.LaunchBlocked(["imbalance-results-unreadable"])
    check_configuration_sha256(arguments.configuration_sha256, source_manifest, study_manifest)
    predictors = runner.load_configuration(arguments.configuration_file, arguments.configuration_sha256)
    directory = artifacts.run_directory(arguments.artifacts_root, STEP, arguments.run_id).absolute()
    tuning.check_run_directory_free(directory)
    request = {
        "repository_root": str(root), "approval_code": arguments.approval_code, "runs_directory": str(directory.parent),
        "run_id": arguments.run_id, "model": arguments.model, "configuration": arguments.configuration,
        "source_run_id": arguments.source_run_id, "source_manifest": source_manifest,
        "source_directory": str(source_directory), "study_manifest": study_manifest,
        "study_directory": str(study_directory), "pin_file_1_sha256": arguments.pin_file_1_sha256,
        "tb1": results["tb1"],
    }
    approval = (approval_check or run_refit_approval_check)(request)
    if approval.get("status") != runner.APPROVED:
        raise tuning.LaunchBlocked(approval.get("reasons") or ["approval-check-failed"])
    protocol = Path(arguments.protocol).read_bytes()
    if artifacts.sha256_bytes(protocol) != approval.get("protocol_sha256") or (
            arguments.protocol_sha256 != approval.get("protocol_sha256")):
        raise tuning.LaunchBlocked(["protocol-differs-from-the-token"])
    tolerance = check_tolerance(protocol)
    rounds, description = refit_rounds(arguments.model, approval.get("fold_n_best"))
    spec = refit_spec(arguments.model, arguments.configuration, approval.get("params"), rounds, predictors)
    return {"directory": directory, "predictors": predictors, "approval": approval, "tolerance": tolerance,
            "rounds": rounds, "rounds_description": description, "spec": spec, "study_run_id": study_run_id}


def _evidence(prepared, reference, rerun, comparison, reasons, largest) -> dict:
    """Return the evidence of the refit and its re-run that the run manifest records."""
    jobs = []
    for outcome in (reference, rerun):
        record = outcome.get("record") or {}
        jobs.append({"status": outcome.get("status"), "reasons": outcome.get("reasons"),
                     "fitted_model_sha256": record.get("fitted_model_sha256"), "prediction": outcome.get("prediction"),
                     "convergence_warnings": record.get("convergence_warnings"),
                     "estimator_fit_calls": record.get("estimator_fit_calls")})
    return {
        "configuration_hash": artifacts.sha256_bytes(artifacts.canonical_json(prepared["spec"])),
        "seeds": {"estimator": fold_procedure.SEED, "resampling": fold_procedure.SEED,
                  "data_random_seed": fold_procedure.SEED},
        "rounds": prepared["rounds"],
        "refit_jobs": jobs,
        "largest_absolute_difference": largest,
        "status": comparison,
        "reasons": reasons,
    }


def launch_refit_run(arguments) -> int:
    """Launch one refit run and print one status line; return 0, or 2 when it ends BLOCKED."""
    prepared = prepare_refit_launch(arguments)
    configurations = {arguments.configuration: prepared["predictors"]}
    load = tuning.load_rows(arguments, configurations)
    directory = prepared["directory"]
    directory.mkdir(parents=True, exist_ok=False)
    (directory / artifacts.WORK_DIRECTORY_NAME).mkdir()
    inputs = {**runner._fit_inputs(arguments, []), "approval_code": arguments.approval_code,
              "pin_file_1_sha256": arguments.pin_file_1_sha256, "imbalance_results": str(arguments.imbalance_results)}
    started = {
        "schema_version": artifacts.SCHEMA_VERSION,
        artifacts.MANIFEST_STATE: artifacts.MANIFEST_STARTED,
        **runner._run_metadata(arguments, inputs),
        "run_kind": artifacts.REFIT_RUN,
        "model": arguments.model,
        "configuration": arguments.configuration,
        "source_run_id": arguments.source_run_id,
        "study_run_id": prepared["study_run_id"],
        "weighting": WEIGHTINGS.get(arguments.configuration),
        "rounds": prepared["rounds"],
        "rounds_description": prepared["rounds_description"],
        "library_versions": runner.library_versions(),
        "accepted_cases": [],
        "development_checks": dict(load.checks),
        "approval": prepared["approval"],
        "rerun_tolerance": prepared["tolerance"],
    }
    artifacts.write_run_manifest(directory, started)
    reasons, comparison, evidence = [], None, None
    rows = load.development
    try:
        work = directory / artifacts.WORK_DIRECTORY_NAME
        reference = run_refit_job(prepared["spec"], rows, work_directory=work)
        if reference["status"] != runner.COMPLETED:
            raise tuning.LaunchBlocked(reference["reasons"] or [reference["status"]])
        rerun = run_refit_job(prepared["spec"], rows, work_directory=work)
        comparison, comparison_reasons, largest = compare_refits(reference, rerun, prepared["tolerance"])
        evidence = _evidence(prepared, reference, rerun, comparison, comparison_reasons, largest)
        if comparison != WITHIN_TOLERANCE:
            raise tuning.LaunchBlocked(comparison_reasons)
        with open(directory / artifacts.FITTED_MODEL_NAME, "xb") as handle:
            handle.write(reference["fitted"])
    except Exception as error:  # noqa: BLE001
        reasons = tuning._stop_reasons(error)
    violations = artifacts.refit_run_storage_violations(directory)
    if violations and not reasons:
        reasons = [runner.STORAGE_VIOLATION]
    final = {
        **started,
        artifacts.MANIFEST_STATE: artifacts.MANIFEST_FINAL,
        "halted": bool(reasons),
        "stop_reasons": list(dict.fromkeys(reasons)),
        "rerun_comparison": comparison,
        "rerun_evidence": evidence,
        "storage_violations": violations,
        "artifacts": artifacts.directory_artifacts(directory),
    }
    if not reasons:
        final[artifacts.RUN_END_FIELD] = artifacts.run_end_record()
    artifacts.finalise_run_manifest(directory, final)
    state = BLOCKED_LAUNCH if reasons else COMPLETED_LAUNCH
    digest = artifacts.file_sha256(directory / artifacts.MANIFEST_NAME)
    print(f"REFIT RUN {arguments.model} {arguments.configuration}: {state}; manifest SHA-256 {digest}")
    return 2 if reasons else 0


def main(argv=None) -> int:
    """Run one refit launch and print one status line; return 0 when it ended as required and 2 otherwise."""
    parser = runner._LauncherParser(prog="refit_runs", description="Launch one refit run on full Development.")
    runner._add_fit_arguments(parser)
    parser.add_argument("--approval-code", required=True)
    parser.add_argument("--model", required=True, choices=artifacts.MODELS)
    parser.add_argument("--configuration", required=True, choices=tuple(SOURCE_STEPS))
    parser.add_argument("--source-run-id", required=True)
    parser.add_argument("--pin-file-1", required=True, type=Path)
    parser.add_argument("--pin-file-1-sha256", required=True)
    parser.add_argument("--imbalance-results", required=True, type=Path)
    parser.add_argument("--protocol", required=True, type=Path)
    arguments = parser.parse_args(argv)
    try:
        return launch_refit_run(arguments)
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
