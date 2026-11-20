"""Single evaluation of the locked entry on the sealed split, driven by one reviewed command file.

The command file is read once as bytes; its SHA-256 must equal the value of the grant row of the contract at HEAD before
it is parsed, so this module is the extractor of the command file. ``check`` runs every refusal and writes nothing. ``open``
runs the single opening through ``opening.run_opening``: the prediction-file SHA-256 is written to its own file and
printed before any metric is computed, then the metrics file and the run manifest are written once. The cut-off, the
Development default rate and the cross-validation band come from the hash-checked evaluation run, never from the
command line. ``metrics-from-predictions`` recomputes the metrics from an existing prediction file with its recorded
hash and never calls the reader. No measured value, count or input path is printed.
"""

from __future__ import annotations

import argparse
import json
import re
import statistics
import sys
from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq

from . import artifacts, inference, opening, scorer
from . import development_evaluation as de
from . import evaluation_metrics as em

STEP = "step-4-4"
RUN_ID = re.compile(r"step44-opening-[0-9]{2}")
RUN_KIND = "sealed-evaluation"
CHECK, OPEN, RECOMPUTE = "check", "open", "metrics-from-predictions"
PREDICTIONS_NAME = "predictions.parquet"
PREDICTIONS_HASH_NAME = "predictions.sha256"
METRICS_NAME = "metrics.json"
PATH_FIELDS = ("artifacts_root", "sealed_root", "refit_path", "refit_manifest_path", "calibrator_path",
               "evaluation_manifest_path")
COMMAND_FIELDS = ("run_id", *PATH_FIELDS, "evaluation_manifest_sha256", "settings", "tie_order")
# The settings of the Development evaluation runs; the command file must state exactly these.
FIXED_SETTINGS = {
    "strict": True,
    "partial_gini": {"axis": em.AXIS_PREDICTED_PD, "lower": de.PARTIAL_GINI_RANGE[0],
                     "upper": de.PARTIAL_GINI_RANGE[1]},
    "h_measure": {"alpha": de.H_MEASURE_PRIOR[0], "beta": de.H_MEASURE_PRIOR[1]},
    "n_samples": inference.BOOTSTRAP_SAMPLES,
    "seed": inference.SEED,
}
# The row order that ``opening.run_opening`` applies before writing the prediction file; ties follow it.
TIE_ORDER = "identifier ascending"
VECTOR_METRICS = ("lift", "cumulative_gain")
BAND_NOTE = "Development cross-validation mean plus or minus SD of the five folds; descriptive, no gate"
_SHA256 = re.compile(r"[0-9a-f]{64}")
RunRefused = de.RunRefused


def committed_tokens(repository_root) -> dict:
    """Return the commit at HEAD and the grant and lock tokens of the committed contract."""
    try:
        state = opening.committed_texts(repository_root)
        rows = opening.decision_rows(state["contract"].decode("utf-8"))
    except scorer._Blocked as blocked:
        raise RunRefused([blocked.reason]) from None
    except UnicodeDecodeError:
        raise RunRefused(["malformed-contract"]) from None
    return {
        "commit": state["commit"],
        "grant": opening.row_token(rows, opening.GRANT_ROW, opening.TOKENS[opening.GRANT_ROW]),
        "lock": opening.row_token(rows, opening.LOCK_ROW, opening.TOKENS[opening.LOCK_ROW]),
    }


def checked_command(command) -> dict:
    """Return the command file content after checking its form; a refusal names a field, never a value."""
    if not isinstance(command, dict) or sorted(command) != sorted(COMMAND_FIELDS):
        raise RunRefused(["command-file-fields-differ"])
    if any(not isinstance(command[field], str) or not command[field] for field in PATH_FIELDS):
        raise RunRefused(["command-file-item-malformed"])
    sha256 = command["evaluation_manifest_sha256"]
    if not isinstance(sha256, str) or _SHA256.fullmatch(sha256) is None:
        raise RunRefused(["command-file-item-malformed"])
    if not isinstance(command["run_id"], str) or RUN_ID.fullmatch(command["run_id"]) is None:
        raise RunRefused(["run-id-malformed"])
    if command["settings"] != FIXED_SETTINGS:
        raise RunRefused(["settings-differ-from-the-development-runs"])
    if command["tie_order"] != TIE_ORDER:
        raise RunRefused(["tie-order-differs"])
    return command


def read_command_file(repository_root, command_file) -> tuple:
    """Return the checked command, its SHA-256 and the committed tokens.

    The bytes are read once and hashed; they are parsed only when the hash equals the grant row's value.
    """
    data = Path(command_file).read_bytes()
    sha256 = artifacts.sha256_bytes(data)
    tokens = committed_tokens(repository_root)
    if tokens["grant"] is None:
        raise RunRefused([f"{opening.GRANT_ROW}-missing-or-not-approved"])
    if tokens["lock"] is None:
        raise RunRefused([f"{opening.LOCK_ROW}-missing-or-not-approved"])
    if sha256 != tokens["grant"][0]:
        raise RunRefused(["command-file-differs"])
    try:
        command = json.loads(data.decode("utf-8"))
    except ValueError:
        raise RunRefused(["command-file-unreadable"]) from None
    return checked_command(command), sha256, tokens


def run_directory(command) -> Path:
    """Return the run directory named by the command file under ``<artifacts root>/phase4/step-4-4``."""
    return Path(command["artifacts_root"]) / de.PHASE_DIRECTORY / STEP / command["run_id"]


def evaluation_inputs(manifest_path, manifest_sha256, entry) -> dict:
    """Return the cut-off, the Development default rate and the per-fold metrics of ``entry`` from a completed,
    hash-checked evaluation run."""
    manifest = de._read_manifest(manifest_path, manifest_sha256, de.EVALUATION_RUN)
    if manifest.get("status") != de.COMPLETED:
        raise RunRefused(["evaluation-not-completed"])
    result = json.loads(de._run_file(manifest_path, manifest, de.EVALUATION_NAME).decode("utf-8"))
    try:
        item = result["entries"][entry]
        inputs = {"cut_off": float(item["cut_off"]), "rate": float(result["rate"]),
                  "fold_summary": dict(item["fold_summary"]), "per_fold": dict(item["per_fold"])}
        if any(str(fold) not in inputs["per_fold"] for fold in artifacts.FOLDS):
            raise KeyError("fold")
    except (KeyError, TypeError, ValueError):
        raise RunRefused(["evaluation-file-malformed"]) from None
    return inputs


def point_extras(predictions_path, expected_sha256, inputs) -> dict:
    """Return the achieved share predicted default at the cut-off and the convergence of the point slope and
    intercept fits, from the hash-checked prediction file."""
    data = Path(predictions_path).read_bytes()
    if artifacts.sha256_bytes(data) != expected_sha256:
        raise RunRefused(["prediction-file-differs"])
    table = pq.read_table(pa.BufferReader(data))
    y = table.column("label").to_numpy()
    p = table.column("probability").to_numpy()
    predicted = p > inputs["cut_off"] if FIXED_SETTINGS["strict"] else p >= inputs["cut_off"]
    return {
        "cut_off": inputs["cut_off"],
        "development_rate": inputs["rate"],
        "achieved_share": float(np.mean(predicted)),
        "calibration_slope_converged": bool(em.calibration_slope(y, p)["converged"]),
        "calibration_intercept_converged": bool(em.calibration_intercept(y, p)["converged"]),
    }


def band(estimate, mean, sd) -> dict:
    """Return the cross-validation band of one value and whether the value lies outside mean plus or minus SD."""
    if estimate is None or mean is None or sd is None:
        return {"cv_mean": mean, "cv_sd": sd, "outside_band": None}
    return {"cv_mean": mean, "cv_sd": sd, "outside_band": bool(estimate < mean - sd or estimate > mean + sd)}


def vector_band(estimate, per_fold, name) -> list:
    """Return the band of each component of a per-decile metric from its five per-fold vectors."""
    vectors = [per_fold[str(fold)][name] for fold in artifacts.FOLDS]
    bands = []
    for index, values in enumerate(zip(*vectors)):
        value = None if estimate is None else estimate[index]
        bands.append(band(value, statistics.fmean(values), statistics.stdev(values)))
    return bands


def metrics_record(entry, metrics, inputs, extras) -> dict:
    """Return the metrics file: every metric with its interval and its cross-validation band, and the extras."""
    records = {}
    delong = metrics["auc_and_gini"]
    for name in ("auc", "gini"):
        records[name] = {"estimate": delong[name], "lower": delong[f"{name}_lower"],
                         "upper": delong[f"{name}_upper"], "level": delong["level"], "interval": "delong"}
    for name, value in metrics.items():
        if name != "auc_and_gini":
            records[name] = {**value, "interval": "bootstrap"}
    for name, record in records.items():
        if name in VECTOR_METRICS:
            record["cv_band"] = vector_band(record["estimate"], inputs["per_fold"], name)
        else:
            summary = inputs["fold_summary"].get(name) or {}
            record["cv_band"] = band(record["estimate"], summary.get("mean"), summary.get("sd"))
    return {"entry": entry, "metrics": records, "band": BAND_NOTE, "tie_order": TIE_ORDER, **extras}


def check(repository_root, command_file, today=None) -> dict:
    """Run every refusal of the opening and of this module; nothing is written and the reader is not called."""
    command, command_sha256, tokens = read_command_file(repository_root, command_file)
    entry = tokens["lock"][0]
    inputs = evaluation_inputs(command["evaluation_manifest_path"], command["evaluation_manifest_sha256"], entry)
    directory = run_directory(command)
    if directory.exists():
        raise RunRefused(["run-directory-exists"])
    checks = opening.opening_refusals(
        repository_root, refit_path=command["refit_path"], refit_manifest_path=command["refit_manifest_path"],
        calibrator_path=command["calibrator_path"], command_file_path=command_file,
        predictions_path=directory / PREDICTIONS_NAME, today=today)
    if checks["status"] != opening.APPROVED:
        raise opening.OpeningRefused(checks["reasons"])
    return {"status": opening.APPROVED, "command": command, "command_file_sha256": command_sha256, "entry": entry,
            "inputs": inputs, "directory": directory, "commit": checks["commit"]}


def _finish(prepared, predictions_sha256, metrics, files, recomputed) -> dict:
    directory = prepared["directory"]
    extras = point_extras(directory / PREDICTIONS_NAME, predictions_sha256, prepared["inputs"])
    record = metrics_record(prepared["entry"], metrics, prepared["inputs"], extras)
    files[METRICS_NAME] = de._write_once(directory / METRICS_NAME, artifacts.canonical_json(record))
    manifest = {
        "run_kind": RUN_KIND, "run_id": prepared["command"]["run_id"], "code_commit": prepared["commit"],
        "entry": prepared["entry"], "lock_row": opening.LOCK_ROW, "grant_row": opening.GRANT_ROW,
        "command_file_sha256": prepared["command_file_sha256"],
        "evaluation_manifest_sha256": prepared["command"]["evaluation_manifest_sha256"],
        "predictions_sha256": predictions_sha256, "tie_order": TIE_ORDER, "recomputed": recomputed, "files": files,
    }
    return {"status": de.COMPLETED, "metrics_sha256": files[METRICS_NAME],
            "manifest_sha256": artifacts.write_run_manifest(directory, manifest)}


def open_once(repository_root, command_file, today=None, reader=None, out=print) -> dict:
    """Run the single opening; the prediction-file hash is written and handed to ``out`` before any metric."""
    prepared = check(repository_root, command_file, today=today)
    command, directory = prepared["command"], prepared["directory"]
    directory.mkdir(parents=True)
    files = {}

    def record_predictions(sha256):
        files[PREDICTIONS_NAME] = sha256
        files[PREDICTIONS_HASH_NAME] = de._write_once(directory / PREDICTIONS_HASH_NAME, f"{sha256}\n".encode("ascii"))
        out(f"predictions SHA-256 {sha256}")

    settings = {**FIXED_SETTINGS, "cut_off": prepared["inputs"]["cut_off"]}
    outcome = opening.run_opening(
        repository_root, Path(command["sealed_root"]), refit_path=command["refit_path"],
        refit_manifest_path=command["refit_manifest_path"], calibrator_path=command["calibrator_path"],
        command_file_path=command_file, predictions_path=directory / PREDICTIONS_NAME, settings=settings,
        today=today, reader=reader, on_predictions=record_predictions)
    return _finish(prepared, outcome["predictions_sha256"], outcome["metrics"], files, recomputed=False)


def metrics_from_predictions(repository_root, command_file) -> dict:
    """Recompute the metrics from the prediction file of the run and its recorded hash; the reader is never called."""
    command, command_sha256, tokens = read_command_file(repository_root, command_file)
    entry = tokens["lock"][0]
    inputs = evaluation_inputs(command["evaluation_manifest_path"], command["evaluation_manifest_sha256"], entry)
    directory = run_directory(command)
    predictions, hash_file = directory / PREDICTIONS_NAME, directory / PREDICTIONS_HASH_NAME
    if not predictions.is_file() or not hash_file.is_file():
        raise RunRefused(["prediction-file-or-hash-missing"])
    if (directory / METRICS_NAME).exists() or (directory / artifacts.MANIFEST_NAME).exists():
        raise RunRefused(["metrics-already-written"])
    hash_bytes = hash_file.read_bytes()
    recorded = hash_bytes.decode("ascii", "replace").strip()
    if _SHA256.fullmatch(recorded) is None:
        raise RunRefused(["prediction-hash-malformed"])
    settings = {**FIXED_SETTINGS, "cut_off": inputs["cut_off"]}
    metrics = opening.metrics_from_file(predictions, recorded, settings)
    prepared = {"command": command, "command_file_sha256": command_sha256, "entry": entry, "inputs": inputs,
                "directory": directory, "commit": tokens["commit"]}
    files = {PREDICTIONS_NAME: recorded, PREDICTIONS_HASH_NAME: artifacts.sha256_bytes(hash_bytes)}
    return _finish(prepared, recorded, metrics, files, recomputed=True)


def main(argv=None) -> int:
    """Run one command and print its status lines; return 0 when it completed and 2 otherwise."""
    parser = argparse.ArgumentParser(prog="sealed_evaluation",
                                     description="Single evaluation of the locked entry from one reviewed command file.")
    commands = parser.add_subparsers(dest="command", required=True)
    for name in (CHECK, OPEN, RECOMPUTE):
        command = commands.add_parser(name)
        command.add_argument("--repository-root", required=True, type=Path)
        command.add_argument("--command-file", required=True, type=Path)
    arguments = parser.parse_args(argv)
    try:
        if arguments.command == CHECK:
            prepared = check(arguments.repository_root, arguments.command_file)
            print(f"{CHECK}: {prepared['status']}; command file SHA-256 {prepared['command_file_sha256']}")
            return 0
        if arguments.command == OPEN:
            outcome = open_once(arguments.repository_root, arguments.command_file)
        else:
            outcome = metrics_from_predictions(arguments.repository_root, arguments.command_file)
    except (RunRefused, opening.OpeningRefused) as refusal:
        print(f"REFUSED: {refusal}")
        return 2
    except Exception as error:  # noqa: BLE001
        # Only the type is shown: the message of an error raised while a file is parsed could quote a value.
        print(f"ERROR: {type(error).__name__}")
        return 2
    print(f"metrics SHA-256 {outcome['metrics_sha256']}")
    print(f"{arguments.command}: {outcome['status']}; manifest SHA-256 {outcome['manifest_sha256']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
