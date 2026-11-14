"""Feature-importance rank stability of the tuned run T and the ablation run X across the five outer folds.

For each model of each run the command reads, from the run's existing per-fold files only, the importance of every
column of the transformed matrix, sums it to the source predictor through the column map, ranks the predictors of each
fold with average ranks over the union of the predictors of the five folds, an absent predictor counting 0, and writes
Spearman's coefficient, the Pearson correlation of the average ranks, for each of the ten pairs of folds. Nothing is
fitted, refitted or re-run, and nothing is computed from the ten coefficients.

The run manifests and the scores files of both runs are read through pin file 1; every per-fold file is checked against
the SHA-256 that its run manifest lists before it is parsed or unpickled. A model whose result is not usable is not
analysed; a per-fold file whose SHA-256 differs or a failed constraint blocks that model only; a required file missing,
or fewer than five valid folds, makes that model's analysis not available. The output is written once in a new
directory; the command prints one status line and no value.
"""

from __future__ import annotations

import argparse
import io
import itertools
import json
import math
import pickle
import statistics
import sys
from pathlib import Path

import pyarrow.parquet as pq

from . import artifacts, comparisons, pin_files

RUNS = {"T": comparisons.REFERENCE_STEP, "X": "step-3-6"}
REPORTED, NOT_ANALYSED, NOT_AVAILABLE, BLOCKED, UNDEFINED = (
    "reported", "not analysed", "NOT AVAILABLE", "BLOCKED", "UNDEFINED")
EXCLUDED_IN_X = ("EXT_SOURCE_1", "EXT_SOURCE_2", "EXT_SOURCE_3")
STORAGE_VIOLATION = "storage-violation"


class Ud58Blocked(Exception):
    """The command ends BLOCKED; only reason codes are carried."""

    def __init__(self, reasons):
        super().__init__(", ".join(reasons))
        self.reasons = list(reasons)


class ModelOutcome(Exception):
    """One model's analysis ends with a status other than reported; only its status and a reason code are carried."""

    def __init__(self, status, reason):
        super().__init__(reason)
        self.status = status
        self.reason = reason


def average_ranks(values) -> dict:
    """Return the rank of each key, the largest value ranked 1; equal values take the average of their ranks."""
    ranks = {}
    for key, value in values.items():
        greater = sum(other > value for other in values.values())
        equal = sum(other == value for other in values.values())
        ranks[key] = greater + (equal + 1) / 2
    return ranks


def spearman(first, second):
    """Return Spearman's coefficient of two folds' average ranks over the same predictors, or None when one fold has
    all its ranks equal."""
    keys = sorted(first)
    a, b = [first[key] for key in keys], [second[key] for key in keys]
    if len(set(a)) < 2 or len(set(b)) < 2:
        return None
    mean_a, mean_b = statistics.fmean(a), statistics.fmean(b)
    covariance = sum((x - mean_a) * (y - mean_b) for x, y in zip(a, b))
    return covariance / math.sqrt(sum((x - mean_a) ** 2 for x in a) * sum((y - mean_b) ** 2 for y in b))


def pairwise_coefficients(fold_importances) -> list:
    """Return the ten pairs of folds with their coefficient, or UNDEFINED with its reason; ``fold_importances`` maps
    each fold to the importance of each source predictor in that fold."""
    predictors = sorted(set().union(*fold_importances.values()))
    ranks = {
        fold: average_ranks({name: importances.get(name, 0.0) for name in predictors})
        for fold, importances in fold_importances.items()
    }
    pairs = []
    for first, second in itertools.combinations(sorted(fold_importances), 2):
        value = spearman(ranks[first], ranks[second])
        if value is None:
            pairs.append({"folds": [first, second], "status": UNDEFINED, "reason": "fold-ranks-all-equal"})
        else:
            pairs.append({"folds": [first, second], "status": REPORTED, "spearman": value})
    return pairs


def column_importances(model, estimator, fold_record, width) -> list:
    """Return the importance of each column of the transformed matrix of one fold, in matrix order: LR the absolute
    coefficient of the fold record, RF the impurity-based importance, XGBoost ``total_gain`` and LightGBM ``gain``; a
    column with no recorded importance counts 0."""
    if model == "lr":
        coefficients = (fold_record or {}).get("coefficients") or {}
        values = [abs(float(value)) for value in coefficients.get("coef") or []]
    elif model == "rf":
        values = [float(value) for value in estimator.feature_importances_]
    elif model == "xgboost":
        booster = estimator.get_booster() if hasattr(estimator, "get_booster") else estimator
        scores = booster.get_score(importance_type="total_gain")
        names = booster.feature_names or [f"f{position}" for position in range(width)]
        if len(names) != width or any(name not in names for name in scores):
            raise ModelOutcome(BLOCKED, "constraint-failed")
        values = [float(scores.get(name, 0.0)) for name in names]
    elif model == "lightgbm":
        booster = getattr(estimator, "booster_", estimator)
        values = [float(value) for value in booster.feature_importance(importance_type="gain")]
    else:
        raise ValueError(f"no importance is registered for model {model!r}")
    if len(values) != width:
        raise ModelOutcome(BLOCKED, "constraint-failed")
    return values


def predictor_importances(model, run, column_map, woe_selection, estimator, fold_record) -> dict:
    """Return the importance of each source predictor of one fold after the constraints of its files are checked; for
    LR + WOE the IV of each predictor of the WOE selection."""
    if [row["position"] for row in column_map] != list(range(len(column_map))):
        raise ModelOutcome(BLOCKED, "constraint-failed")
    if run == "X" and any(row["source_predictor"] in EXCLUDED_IN_X for row in column_map):
        raise ModelOutcome(BLOCKED, "constraint-failed")
    if model == "lr_woe":
        names = [row["source_predictor"] for row in woe_selection]
        selected = {row["source_predictor"] for row in woe_selection if row["selected"]}
        woe_columns = [row["source_predictor"] for row in column_map if row["kind"] == "woe"]
        if len(set(names)) != len(names) or len(set(woe_columns)) != len(woe_columns) or set(woe_columns) != selected:
            raise ModelOutcome(BLOCKED, "constraint-failed")
        return {row["source_predictor"]: float(row["iv"]) for row in woe_selection}
    try:
        values = column_importances(model, estimator, fold_record, len(column_map))
    except (AttributeError, TypeError):
        raise ModelOutcome(BLOCKED, "importance-unreadable") from None
    importances = {}
    for row, value in zip(column_map, values):
        importances[row["source_predictor"]] = importances.get(row["source_predictor"], 0.0) + value
    return importances


def required_files(model) -> tuple:
    """Return the per-fold files that the analysis of ``model`` reads, the column map first."""
    if model == "lr_woe":
        return (artifacts.COLUMN_MAP_NAME, artifacts.WOE_TABLE_NAME, artifacts.WOE_SELECTION_NAME)
    if model == "lr":
        return (artifacts.COLUMN_MAP_NAME, artifacts.FOLD_RECORD_NAME)
    return (artifacts.COLUMN_MAP_NAME, artifacts.FITTED_MODEL_NAME)


def _listed_bytes(run_directory, manifest, relative) -> bytes:
    """Return the bytes of a per-fold file read once, after they are checked against the SHA-256 that the run manifest
    lists for it."""
    listed = (manifest.get("artifacts") or {}).get(relative)
    path = Path(run_directory) / relative
    if listed is None or path.is_symlink() or not path.is_file():
        reason = "woe-tables-missing" if relative.endswith(("woe-table.parquet", "woe-selection.parquet")) else (
            "required-file-missing")
        raise ModelOutcome(NOT_AVAILABLE, reason)
    data = path.read_bytes()
    if artifacts.sha256_bytes(data) != listed:
        raise ModelOutcome(BLOCKED, "sha256-differs")
    return data


def analyse_model(run, model, run_directory, manifest) -> dict:
    """Return the analysis of one model of one run from its per-fold files."""
    fold_importances = {}
    for fold in artifacts.FOLDS:
        files = {}
        for name in required_files(model):
            files[name] = _listed_bytes(run_directory, manifest, f"fold-{fold}/{model}/{name}")
        column_map = pq.read_table(io.BytesIO(files[artifacts.COLUMN_MAP_NAME])).to_pylist()
        woe_selection = None
        if artifacts.WOE_SELECTION_NAME in files:
            woe_selection = pq.read_table(io.BytesIO(files[artifacts.WOE_SELECTION_NAME])).to_pylist()
        fold_record = json.loads(files[artifacts.FOLD_RECORD_NAME]) if artifacts.FOLD_RECORD_NAME in files else None
        estimator = pickle.loads(files[artifacts.FITTED_MODEL_NAME]) if artifacts.FITTED_MODEL_NAME in files else None
        fold_importances[fold] = predictor_importances(model, run, column_map, woe_selection, estimator, fold_record)
    return {"status": REPORTED, "pairs": pairwise_coefficients(fold_importances)}


def run_analysis(artifacts_root, repository_root, run_ids, pins) -> list:
    """Return the analysis of every model of T and X; the run manifests and the scores files are read through
    ``pins``."""
    root = Path(repository_root).absolute()
    analyses = []
    for run, step_directory in RUNS.items():
        directory = Path(artifacts_root).absolute() / "phase3" / step_directory / run_ids[run]
        manifest_path = (directory / artifacts.MANIFEST_NAME).relative_to(root).as_posix()
        manifest = json.loads(pin_files.read_pinned(pins, root, manifest_path, pin_files.RUN_MANIFEST))
        for model in artifacts.MODELS:
            scores_path = (directory / model / artifacts.SCORES_NAME).relative_to(root).as_posix()
            scores = json.loads(pin_files.read_pinned(pins, root, scores_path, pin_files.SCORES))
            _, status = comparisons.analysis_side(scores)
            entry = {"run": run, "run_id": run_ids[run], "model": model, "dec060_status": status}
            if status not in comparisons.USABLE_STATUSES:
                analyses.append({**entry, "status": NOT_ANALYSED})
                continue
            try:
                analyses.append({**entry, **analyse_model(run, model, directory, manifest)})
            except ModelOutcome as outcome:
                analyses.append({**entry, "status": outcome.status, "reason": outcome.reason})
            except (OSError, ValueError, KeyError, TypeError, AttributeError, ImportError, EOFError,
                    pickle.UnpicklingError):
                analyses.append({**entry, "status": BLOCKED, "reason": "file-unreadable"})
    return analyses


def main(argv=None) -> int:
    """Run the analysis and print one status line, no value; return 0, or 2 when BLOCKED."""
    parser = argparse.ArgumentParser(prog="ud58_analysis",
                                     description="Write the feature-importance rank stability of T and X.")
    parser.add_argument("--artifacts-root", required=True, type=Path)
    parser.add_argument("--repository-root", required=True, type=Path)
    parser.add_argument("--analysis-number", required=True, type=int)
    parser.add_argument("--t-run-id", required=True)
    parser.add_argument("--x-run-id", required=True)
    parser.add_argument("--pin-file-1", required=True, type=Path)
    parser.add_argument("--pin-file-1-sha256", required=True)
    parser.add_argument("--protocol", required=True, type=Path)
    parser.add_argument("--protocol-sha256", required=True)
    parser.add_argument("--protocol-version", required=True)
    arguments = parser.parse_args(argv)
    directory = Path(arguments.artifacts_root) / "phase3" / "step-3-7" / f"ud58-{arguments.analysis_number:02d}"
    try:
        directory.mkdir(parents=True, exist_ok=False)
    except FileExistsError:
        print("BLOCKED: ud58-directory-exists")
        return 2
    try:
        if artifacts.file_sha256(arguments.protocol) != arguments.protocol_sha256:
            raise Ud58Blocked(["protocol-differs"])
        pins = pin_files.read_pin_file(arguments.pin_file_1, arguments.pin_file_1_sha256)
        analyses = run_analysis(arguments.artifacts_root, arguments.repository_root,
                                {"T": arguments.t_run_id, "X": arguments.x_run_id}, pins)
        output = {"analyses": analyses,
                  "protocol": {"version": arguments.protocol_version, "sha256": arguments.protocol_sha256}}
        with open(directory / artifacts.UD58_OUTPUT_NAME, "xb") as handle:
            handle.write(artifacts.canonical_json(output))
        if artifacts.ud58_storage_violations(directory):
            raise Ud58Blocked([STORAGE_VIOLATION])
    except Ud58Blocked as blocked:
        reasons = blocked.reasons
    except pin_files.PinFileRefused as refused:
        reasons = [refused.reason]
    except (OSError, ValueError, KeyError, TypeError) as error:
        reasons = [f"exception-{type(error).__name__}"]
    else:
        digest = artifacts.file_sha256(directory / artifacts.UD58_OUTPUT_NAME)
        print(f"UD58: written; output SHA-256 {digest}")
        return 0
    with open(directory / artifacts.UD58_BLOCKED_NAME, "ab"):
        pass
    print("BLOCKED: " + ", ".join(dict.fromkeys(reasons)))
    return 2


if __name__ == "__main__":
    sys.exit(main())
