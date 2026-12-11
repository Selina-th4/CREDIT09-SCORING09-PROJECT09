"""Single run of the model card measures on the Development out-of-fold predictions of the final configuration.

The run is bound to the commit given as an argument: it refuses when HEAD differs, when the tracked tree is dirty, when
a loaded code file lies outside the repository or differs from its blob at the commit, or when the result file of its
run name exists. The prediction file is the one of the fairness audit and passes the same manifest chain before it is
parsed. The result file holds rates rounded to four decimals, the ten calibration bins and the run record, never a
count; the printed lines hold check names with pass or fail and the result path, never a measure.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402

from src.models import evaluation_metrics as em  # noqa: E402

CODE_FILES = {"run_script": "scripts/measure_model_card.py", "metric_module": "src/models/evaluation_metrics.py",
              "input_module": "scripts/run_fairness_audit.py", "config": "src/config.py"}
DATA_PART = "Development, cross-fitted, not the test split"
DEFAULT_RATE_SOURCE = "mean of the label in the checked prediction file"
CUT_OFF_SOURCE = "evaluation_metrics.cut_off, reading share; predicted default when the probability is above it"
RUN_NAME = re.compile(r"model-card-measures-[0-9]{2}")
DECIMALS = 4


def _input_module():
    # Loaded by file path: the scripts folder is not a package.
    spec = importlib.util.spec_from_file_location("run_fairness_audit", ROOT / CODE_FILES["input_module"])
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


audit = _input_module()
RunRefused = audit.RunRefused


def result_path(result_folder, run_name) -> Path:
    """Return the result file of ``run_name``; a malformed run name refuses."""
    if not isinstance(run_name, str) or RUN_NAME.fullmatch(run_name) is None:
        raise RunRefused(["run-name-malformed"])
    return Path(result_folder) / f"{run_name}.json"


def loaded_code(config_source) -> dict:
    """Return the path of each code file this process runs, keyed as in ``CODE_FILES``."""
    return {"run_script": Path(__file__).resolve(), "metric_module": Path(em.__file__).resolve(),
            "input_module": Path(audit.__file__).resolve(), "config": Path(config_source.__file__).resolve()}


def code_bytes(root, paths) -> dict:
    """Return the bytes of each loaded code file keyed by its path relative to ``root``; a file loaded from elsewhere
    refuses."""
    repository = Path(root).resolve()
    if any(Path(paths[name]).resolve() != repository / relative for name, relative in CODE_FILES.items()):
        raise RunRefused(["repository-root-differs-from-the-loaded-code"])
    return {relative: Path(paths[name]).read_bytes() for name, relative in CODE_FILES.items()}


def check_columns(columns, n_folds) -> list:
    """Return the checks of the prediction columns as (name, passed) in order, stopping at the first that fails."""
    position, fold = np.asarray(columns["row_position"]), np.asarray(columns["fold"])
    label, probability = np.asarray(columns["label"]), np.asarray(columns["probability"], dtype=np.float64)
    tests = (
        ("row-positions", lambda: position.size > 0 and np.array_equal(np.sort(position), np.arange(position.size))),
        ("labels", lambda: np.isin(label, (0, 1)).all() and np.unique(label).size == 2),
        ("probabilities", lambda: ((probability > 0.0) & (probability < 1.0)).all()),
        ("folds", lambda: np.unique(fold).size == n_folds),
    )
    results = []
    for name, test in tests:
        results.append((name, bool(test())))
        if not results[-1][1]:
            break
    return results


def measures(y, p) -> dict:
    """Return the cut-off, the confusion matrix as shares of all rows and the rates at the cut-off, unrounded.

    The cut-off is the committed one for the default rate of ``y``. A row is predicted default only above the cut-off,
    so rows tied at it are predicted non-default and the predicted share may fall below the default rate.
    """
    y, p = np.asarray(y).astype(np.int64), np.asarray(p, dtype=np.float64)
    rate = float(y.mean())
    cut = em.cut_off(p, rate, em.CUT_OFF_AT_SHARE)
    predicted = p > cut
    predicted_share = float(predicted.mean())
    if predicted_share == 0.0:
        raise RunRefused(["no-row-predicted-default"])
    tp = float((predicted & (y == 1)).mean())
    fp = float((predicted & (y == 0)).mean())
    fn = float((~predicted & (y == 1)).mean())
    tn = float((~predicted & (y == 0)).mean())
    accuracy = em.pcc(y, p, cut, strict=True)
    if not math.isclose(accuracy, tp + tn, rel_tol=0.0, abs_tol=1e-12):
        raise RunRefused(["accuracy-differs-from-the-matrix"])
    return {"default_rate": rate, "cut_off": cut, "predicted_default_share": predicted_share,
            "true_negative_share": tn, "false_positive_share": fp, "false_negative_share": fn,
            "true_positive_share": tp, "accuracy": accuracy, "precision": tp / predicted_share, "recall": tp / rate,
            # Equal to the harmonic mean of precision and recall, and defined when both are zero.
            "f1": 2.0 * tp / (predicted_share + rate)}


def calibration_curve(y, p, order) -> list:
    """Return, for each equal-frequency bin from the lowest probabilities, its number, the mean predicted probability
    and the observed default rate, unrounded."""
    y, p = np.asarray(y), np.asarray(p, dtype=np.float64)
    bins = em.equal_frequency_bins(p, order, em.N_BINS)
    return [{"bin": b + 1, "mean_predicted_probability": float(p[bins == b].mean()),
             "observed_default_rate": float(y[bins == b].mean())} for b in range(em.N_BINS)]


def _rounded(values) -> dict:
    return {key: round(value, DECIMALS) if isinstance(value, float) else value for key, value in values.items()}


def run(root, commit, manifest_path, manifest_sha256, result_folder, run_name, config_source=None,
        printer=print) -> Path:
    """Measure once, write the result file and return its path."""
    if config_source is None:
        from src import config as config_source
    target = result_path(result_folder, run_name)
    audit.check_result_folder(root, result_folder)
    if target.exists():
        raise RunRefused(["result-file-exists"])
    code = code_bytes(root, loaded_code(config_source))
    state = audit.committed_state(root, commit, code)
    prediction, prediction_sha256 = audit.verified_prediction(manifest_path, manifest_sha256)
    printer("manifest-chain: pass")
    columns = audit._columns(prediction, audit.PREDICTION_COLUMNS)
    checks = check_columns(columns, config_source.N_FOLDS)
    for name, passed in checks:
        printer(f"{name}: {'pass' if passed else 'fail'}")
    if not all(passed for _, passed in checks):
        raise RunRefused(["integrity-check-failed"])
    result = {
        "data_part": DATA_PART, "configuration": audit.CONFIGURATION,
        "measures": _rounded(measures(columns["label"], columns["probability"])),
        "calibration_curve": [_rounded(row) for row in calibration_curve(
            columns["label"], columns["probability"], columns["row_position"])],
        "run_record": {
            "run_name": run_name, "code_commit": state["code_commit"],
            "code_sha256": {name: audit.sha256_bytes(code[relative]) for name, relative in CODE_FILES.items()},
            "input_sha256": {"manifest": manifest_sha256, "prediction": prediction_sha256},
            "default_rate_source": DEFAULT_RATE_SOURCE, "cut_off_source": CUT_OFF_SOURCE,
        },
    }
    data = (json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")
    with open(target, "xb") as handle:
        handle.write(data)
    return target


def main(argv=None, config_source=None) -> int:
    """Run the measures and print the check lines and the result path; return 0, or 2 when refused."""
    parser = argparse.ArgumentParser(prog="measure_model_card",
                                     description="Model card measures on the Development out-of-fold predictions.")
    parser.add_argument("--commit", required=True)
    parser.add_argument("--manifest-path", required=True, type=Path)
    parser.add_argument("--manifest-sha256", required=True)
    parser.add_argument("--result-folder", required=True, type=Path)
    parser.add_argument("--run-name", required=True)
    arguments = parser.parse_args(argv)
    try:
        target = run(ROOT, arguments.commit, arguments.manifest_path, arguments.manifest_sha256,
                     arguments.result_folder, arguments.run_name, config_source=config_source)
    except RunRefused as refusal:
        print(f"REFUSED: {refusal}")
        return 2
    except Exception as error:  # noqa: BLE001
        # Only the type is shown: the message of an error raised while a file is parsed could quote a value.
        print(f"ERROR: {type(error).__name__}")
        return 2
    print(f"result file: {target}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
