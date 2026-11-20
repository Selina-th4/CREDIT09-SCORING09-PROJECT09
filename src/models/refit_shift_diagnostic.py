"""Shift diagnostic of the selected entry's refit: the distribution of its scores on the Development rows against that
of the pooled out-of-fold scores of the same entry.

The score s is the raw margin of a model that has one and, for the forest, the logit of its probability clipped to
[eps, 1 - eps], as the Platt calibration defines it. Every input is hash-checked before it is parsed, and the entry is
read from the selection run, never given. The Development rows are read once through the pinned loader of the fit
runs, which never opens the sealed split. Both score vectors are held in memory only: the run writes a fixed set of
rounded quantiles and its manifest, and prints one status line. The comparison is in-sample for the refit, so it cannot
separate a change of scale from overfitting; it is descriptive and gates nothing.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import numpy as np

from . import artifacts, fold_procedure, platt_calibration, runner, selection_rule
from . import development_evaluation as de
from . import pipeline_common as common

RUN_ID = re.compile(r"step43-ud28-[0-9]{2}")
RUN_KIND = "refit-shift-diagnostic"
DIAGNOSTIC_NAME = "diagnostic.json"
QUANTILE_LEVELS = (0.01, 0.05, 0.10, 0.25, 0.50, 0.75, 0.90, 0.95, 0.99)
QUANTILE_METHOD = "linear"
DECIMALS = 4
BOOSTERS = (fold_procedure.XGBOOST, fold_procedure.LIGHTGBM)
PIN_FIELDS = ("split_file_sha256", "identifiers_sha256", "feature_table_sha256", "refits")
DEVELOPMENT_PINS = PIN_FIELDS[:3]
FILE_FIELDS = ("path", "sha256")
CONFIGURATION = "diagnostic"
NOTE = ("in-sample for the refit, which was trained on these rows: a change of scale cannot be separated from "
        "overfitting; descriptive, no gate")
_SHA256 = re.compile(r"[0-9a-f]{64}")
RunRefused = de.RunRefused


def diagnostic_directory(artifacts_root, run_id) -> Path:
    """Return the directory of run ``run_id`` under ``<root>/phase4/step-4-3``, not yet created; a malformed identifier
    or an existing directory refuses."""
    if not isinstance(run_id, str) or RUN_ID.fullmatch(run_id) is None:
        raise RunRefused(["run-id-malformed"])
    directory = Path(artifacts_root) / de.PHASE_DIRECTORY / de.STEP / run_id
    if directory.exists():
        raise RunRefused(["run-directory-exists"])
    return directory


def selected_entry(manifest_path, expected_sha256) -> str:
    """Return the entry that a completed selection run selected, read from its hash-checked selection file."""
    manifest = de._read_manifest(manifest_path, expected_sha256, de.SELECTION_RUN)
    selection = json.loads(de._run_file(manifest_path, manifest, de.SELECTION_NAME).decode("utf-8"))
    if (manifest.get("status") != selection_rule.SELECTED or not isinstance(selection, dict)
            or selection.get("status") != selection_rule.SELECTED):
        raise RunRefused(["selection-not-selected"])
    entry = selection.get("entry")
    if entry not in de.ENTRIES:
        raise RunRefused(["selection-entry-unknown"])
    return entry


def entry_oof_and_bound(manifest_path, expected_sha256, inputs_path, entry) -> tuple:
    """Return the out-of-fold file of ``entry``, its forest clipping bound (None for a model with a margin) and the
    SHA-256 of the inputs file, which must be the inputs file of the calibration run."""
    calibration = de._read_manifest(manifest_path, expected_sha256, de.CALIBRATION_RUN)
    inputs, inputs_sha256 = de.load_inputs(inputs_path)
    if inputs_sha256 != calibration.get("inputs_file_sha256"):
        raise RunRefused(["inputs-file-differs-from-the-calibration-run"])
    recorded = (calibration.get("entries") or {}).get(entry)
    if not isinstance(recorded, dict) or "eps_rf" not in recorded:
        raise RunRefused(["calibration-entry-missing"])
    return inputs["oof"][entry], recorded["eps_rf"], inputs_sha256


def _is_sha256(value) -> bool:
    return isinstance(value, str) and _SHA256.fullmatch(value) is not None


def read_pins(path, expected_sha256, entry) -> dict:
    """Return the pins file after checking its bytes and its form; a refusal names a field, never a value.

    The file holds the three Development pins and, per entry, the path and SHA-256 of its refit.
    """
    data = de._verified_bytes(path, expected_sha256, "pins-file-differs")
    try:
        pins = json.loads(data.decode("utf-8"))
    except ValueError:
        raise RunRefused(["pins-file-unreadable"]) from None
    if not isinstance(pins, dict) or sorted(pins) != sorted(PIN_FIELDS):
        raise RunRefused(["pins-file-fields-differ"])
    if not all(_is_sha256(pins[field]) for field in DEVELOPMENT_PINS):
        raise RunRefused(["pins-file-item-malformed"])
    refits = pins["refits"]
    if not isinstance(refits, dict) or sorted(refits) != sorted(de.ENTRIES):
        raise RunRefused(["pins-file-entries-differ"])
    item = refits[entry]
    if (not isinstance(item, dict) or sorted(item) != sorted(FILE_FIELDS) or not isinstance(item["path"], str)
            or not _is_sha256(item["sha256"])):
        raise RunRefused(["pins-file-item-malformed"])
    return pins


def predictor_columns(preprocessing) -> tuple:
    """Return the numeric and the string predictors that the fitted preprocessing was built with.

    A key, label or gender column among them refuses. The opening module holds the same check, but it imports the
    sealed-split reader, which this module never loads.
    """
    numeric = getattr(preprocessing, "numeric_predictors", None)
    string = getattr(preprocessing, "string_predictors", None)
    if numeric is None or string is None:
        raise RunRefused(["predictor-lists-missing"])
    if (set(numeric) | set(string)) & set(common.EXCLUDED_COLUMNS):
        raise RunRefused(["excluded-column-among-predictors"])
    return list(numeric), list(string)


def refit_scores(model, fitted, eps_rf, rows) -> np.ndarray:
    """Return the score s that the fitted refit gives each row: the raw margin, or for the forest the clipped logit.

    Only the preprocessing's own predictor columns are passed to ``transform``, and nothing is fitted.
    """
    numeric, string = predictor_columns(fitted["preprocessing"])
    columns = [*numeric, *string]
    if any(name not in rows.columns for name in columns):
        raise RunRefused(["predictor-column-missing"])
    matrix = fitted["preprocessing"].transform(rows.loc[:, columns])
    data = np.asarray(matrix, dtype=np.float64) if model in BOOSTERS else matrix
    estimator = fitted["estimator"]
    margin = fold_procedure.raw_margin(model, estimator, data)
    if margin is None:
        if isinstance(eps_rf, bool) or not isinstance(eps_rf, float) or not 0.0 < eps_rf < 0.5:
            raise RunRefused(["forest-clipping-bound-missing"])
        q = np.clip(fold_procedure.predict_positive(estimator, data), eps_rf, 1.0 - eps_rf)
        scores = np.log(q) - np.log1p(-q)
    else:
        scores = np.asarray(margin, dtype=np.float64)
    if scores.ndim != 1 or not np.isfinite(scores).all():
        raise RunRefused(["score-not-finite"])
    return scores


def check_rows(oof, load) -> None:
    """Refuse unless the out-of-fold rows, in row-position order, are the loaded Development rows in membership order:
    the same count, the same label and the same outer fold at every position."""
    frame = oof.sort_values("row_position", kind="mergesort")
    development = load.development
    if len(frame) != len(development):
        raise RunRefused(["row-count-differs"])
    same_labels = np.array_equal(frame["label"].to_numpy(dtype=np.int64),
                                 development[common.LABEL_COLUMN].to_numpy(dtype=np.int64))
    same_folds = np.array_equal(frame["fold"].to_numpy(dtype=np.int64), np.asarray(load.folds, dtype=np.int64))
    if not (same_labels and same_folds):
        raise RunRefused(["rows-differ-from-the-oof"])


def quantiles(scores) -> list:
    """Return the unrounded quantiles of ``scores`` at the fixed levels."""
    values = np.quantile(np.asarray(scores, dtype=np.float64), QUANTILE_LEVELS, method=QUANTILE_METHOD)
    return [float(value) for value in values]


def shift_summary(refit, pooled_oof) -> dict:
    """Return the rounded quantiles of both score vectors and their differences, each difference taken before
    rounding."""
    first, second = quantiles(refit), quantiles(pooled_oof)
    return {
        "refit": [round(value, DECIMALS) for value in first],
        "pooled_oof": [round(value, DECIMALS) for value in second],
        "refit_minus_pooled_oof": [round(a - b, DECIMALS) for a, b in zip(first, second)],
    }


def run_diagnostic(repository_root, artifacts_root, run_id, *, selection_manifest, selection_manifest_sha256,
                   calibration_manifest, calibration_manifest_sha256, inputs_file, pins_file, pins_file_sha256,
                   loader=runner.load_development_rows) -> dict:
    """Check every input, compute both score vectors in memory, then write the rounded quantiles and the manifest."""
    directory = diagnostic_directory(artifacts_root, run_id)
    state = de.committed_state(repository_root)
    entry = selected_entry(selection_manifest, selection_manifest_sha256)
    oof_item, eps_rf, inputs_sha256 = entry_oof_and_bound(calibration_manifest, calibration_manifest_sha256,
                                                          inputs_file, entry)
    pins = read_pins(pins_file, pins_file_sha256, entry)
    refit = pins["refits"][entry]
    fitted = de._load_refit(refit["path"], refit["sha256"])
    oof = de.read_entry_oof(oof_item["path"], oof_item["sha256"])
    de.check_shared_rows({entry: oof})
    try:
        oof_scores = platt_calibration.platt_scores(oof, eps_rf)
    except ValueError:
        raise RunRefused(["oof-scores-unavailable"]) from None
    numeric, string = predictor_columns(fitted["preprocessing"])
    load = loader(Path(repository_root), {CONFIGURATION: {
        "numeric_predictors": numeric, "string_predictors": string, "eligible_predictors": [*numeric, *string],
        "excluded_sources": []}}, pinned_split_file_sha256=pins["split_file_sha256"],
        pinned_identifiers_sha256=pins["identifiers_sha256"], pinned_feature_table_sha256=pins["feature_table_sha256"])
    if load.status != runner.LOADED:
        raise RunRefused(list(load.reasons) or ["development-rows-blocked"])
    check_rows(oof, load)
    scores = refit_scores(entry.rsplit("-", 1)[0], fitted, eps_rf, load.development)
    diagnostic = {"entry": entry, "score": "clipped forest logit" if eps_rf is not None else "raw margin",
                  "quantile_levels": list(QUANTILE_LEVELS), "method": QUANTILE_METHOD, "decimals": DECIMALS,
                  **shift_summary(scores, oof_scores), "gate": None, "note": NOTE}
    directory.mkdir(parents=True)
    files = {DIAGNOSTIC_NAME: de._write_once(directory / DIAGNOSTIC_NAME, artifacts.canonical_json(diagnostic))}
    manifest = {
        "run_kind": RUN_KIND, "run_id": run_id, **state, "entry": entry,
        "inputs": {"selection_manifest_sha256": selection_manifest_sha256,
                   "calibration_manifest_sha256": calibration_manifest_sha256, "inputs_file_sha256": inputs_sha256,
                   "pins_file_sha256": pins_file_sha256, "refit_sha256": refit["sha256"],
                   "oof_sha256": oof_item["sha256"]},
        "development_checks": dict(load.checks or {}),
        "files": files,
    }
    return {"status": de.COMPLETED, "manifest_sha256": artifacts.write_run_manifest(directory, manifest),
            "manifest": manifest}


def main(argv=None) -> int:
    """Run the diagnostic once and print one status line; return 0 when it completed and 2 otherwise."""
    parser = argparse.ArgumentParser(prog="refit_shift_diagnostic",
                                     description="Quantiles of the refit's scores against the pooled out-of-fold "
                                                 "scores of the selected entry.")
    parser.add_argument("--repository-root", required=True, type=Path)
    parser.add_argument("--artifacts-root", required=True, type=Path)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--selection-manifest", required=True, type=Path)
    parser.add_argument("--selection-manifest-sha256", required=True)
    parser.add_argument("--calibration-manifest", required=True, type=Path)
    parser.add_argument("--calibration-manifest-sha256", required=True)
    parser.add_argument("--inputs-file", required=True, type=Path)
    parser.add_argument("--pins-file", required=True, type=Path)
    parser.add_argument("--pins-file-sha256", required=True)
    arguments = parser.parse_args(argv)
    try:
        outcome = run_diagnostic(
            arguments.repository_root, arguments.artifacts_root, arguments.run_id,
            selection_manifest=arguments.selection_manifest,
            selection_manifest_sha256=arguments.selection_manifest_sha256,
            calibration_manifest=arguments.calibration_manifest,
            calibration_manifest_sha256=arguments.calibration_manifest_sha256, inputs_file=arguments.inputs_file,
            pins_file=arguments.pins_file, pins_file_sha256=arguments.pins_file_sha256)
    except RunRefused as refusal:
        print(f"REFUSED: {refusal}")
        return 2
    except Exception as error:  # noqa: BLE001
        # Only the type is shown: the message of an error raised while a file is parsed could quote a value.
        print(f"ERROR: {type(error).__name__}")
        return 2
    print(f"{RUN_KIND}: {outcome['status']}; manifest SHA-256 {outcome['manifest_sha256']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
