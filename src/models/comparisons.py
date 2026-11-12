"""Comparison command: the registered paired comparisons of the configuration runs against their reference.

Each comparison reads the per-fold ROC-AUC that the scorer wrote once in the scores file of each side, and computes the
five differences on the same folds, their mean, the sample SD of the differences and the sample SD of the reference's
fold values, and the reading of the registered rule. A comparison with a side held under the investigation trigger is
neither computed nor used; one with a side missing is BLOCKED. The scores files of the reference run T are checked
against the SHA-256 values given, and each scores file of a configuration run must name, in its approval, the
configuration and the run that the command maps it to. For the imbalance comparisons TB1 gives each model's choice.
The results are written once in a new comparison directory, which no report publishes; the command prints one status
line and no value.
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
from pathlib import Path

from . import artifacts, scorer

IMB, EXT, TAB = "IMB", "EXT", "TAB"
REFERENCE = "T"
REPORTED, HELD, BLOCKED = "reported", "HELD", "BLOCKED"
IMPROVEMENT, CONTRIBUTION, LOWER, NO_DIFFERENCE = "improvement", "contribution observed", "lower", "no difference shown"
READINGS = (IMPROVEMENT, CONTRIBUTION, LOWER, NO_DIFFERENCE)
# Statuses of a result that a comparison may use; any other blocks its use until the investigation is decided.
USABLE_STATUSES = (scorer.NOT_TRIGGERED, "cleared")
TB1_ORDER = ("CW", "OS", "US")
KEEP_T = "keep T"
STEP_DIRECTORIES = {"3.5": "step-3-5", "3.6": "step-3-6"}
REFERENCE_STEP = "step-3-4"
STORAGE_VIOLATION = "storage-violation"


def _imbalance():
    rows, number = [], 6
    for model, configurations in (("lr_woe", ("CW",)), ("lr", ("CW",)), ("rf", ("CW",)),
                                  ("xgboost", TB1_ORDER), ("lightgbm", TB1_ORDER)):
        for configuration in configurations:
            rows.append((f"CMP-{number:02d}", IMB, model, configuration, REFERENCE))
            number += 1
    return rows


def _ablations():
    rows, number = [], 15
    for model in artifacts.MODELS:
        rows.append((f"CMP-{number:02d}", EXT, model, REFERENCE, "X"))
        number += 1
    for model in artifacts.MODELS:
        for new in ("B", "C", REFERENCE):
            rows.append((f"CMP-{number:02d}", TAB, model, new, "A"))
            number += 1
    return rows


# (comparison ID, purpose, model, new configuration, reference configuration); D is T.
COMPARISONS = {"3.5": _imbalance(), "3.6": _ablations()}


class ComparisonBlocked(Exception):
    """The command ends BLOCKED; only reason codes are carried."""

    def __init__(self, reasons):
        super().__init__(", ".join(reasons))
        self.reasons = list(reasons)


def load_scores(path) -> tuple:
    """Return the per-fold ROC-AUC in fold order and the investigation status of one scores file."""
    scores = json.loads(Path(path).read_bytes())
    per_fold = sorted(scores["per_fold"], key=lambda item: item["fold"])
    if [item["fold"] for item in per_fold] != list(artifacts.FOLDS):
        raise ValueError("a scores file holds one ROC-AUC per outer fold")
    return [float(item["roc_auc"]) for item in per_fold], scores["dec060_status"]


def paired_statistics(new, reference) -> dict:
    """Return the five differences, their mean, the sample SD of the differences and that of the reference."""
    deltas = [a - b for a, b in zip(new, reference)]
    return {
        "deltas": deltas,
        "mean_delta": statistics.fmean(deltas),
        "sd_b": statistics.stdev(deltas),
        "sd_a": statistics.stdev(reference),
    }


def reading(purpose, mean_delta, sd_b) -> str:
    """Return the reading of the registered rule: above SD_B strictly is an improvement (IMB) or a contribution
    observed (EXT, TAB); below minus SD_B is lower; otherwise no difference is shown."""
    if mean_delta > sd_b:
        return IMPROVEMENT if purpose == IMB else CONTRIBUTION
    if mean_delta < -sd_b:
        return LOWER
    return NO_DIFFERENCE


def compare(row, sides) -> dict:
    """Return one comparison from the scores of its two sides; ``sides`` maps a configuration to (values, status) or
    None when its scores are missing."""
    identifier, purpose, model, new, reference = row
    result = {"id": identifier, "purpose": purpose, "model": model, "new": new, "reference": reference}
    pair = (sides.get((new, model)), sides.get((reference, model)))
    if any(side is None for side in pair):
        return {**result, "status": BLOCKED}
    if any(side[1] not in USABLE_STATUSES for side in pair):
        return {**result, "status": HELD}
    statistics_ = paired_statistics(pair[0][0], pair[1][0])
    return {**result, "status": REPORTED, **statistics_,
            "reading": reading(purpose, statistics_["mean_delta"], statistics_["sd_b"])}


def tb1_choice(results, model) -> str:
    """Return the TB1 choice of ``model`` from its imbalance comparisons: HELD or BLOCKED when one of them is, else the
    variant with the largest mean difference among those above SD_B, a tie going CW, OS, US, or T when none qualifies."""
    rows = [item for item in results if item["purpose"] == IMB and item["model"] == model]
    for status in (BLOCKED, HELD):
        if any(item["status"] == status for item in rows):
            return status
    qualifying = [item for item in rows if item["mean_delta"] > item["sd_b"]]
    if not qualifying:
        return KEEP_T
    best = max(item["mean_delta"] for item in qualifying)
    return next(name for name in TB1_ORDER for item in qualifying if item["new"] == name and item["mean_delta"] == best)


def run_comparisons(step, scores_paths, reference_sha256) -> dict:
    """Return the results of the comparisons of ``step`` from the scores file of each (configuration, model).

    ``scores_paths`` maps (configuration, model) to the path of its scores file; a T file whose SHA-256 differs from
    ``reference_sha256`` of its model ends the command BLOCKED.
    """
    sides = {}
    for (configuration, model), path in scores_paths.items():
        path = Path(path)
        if configuration == REFERENCE and (not path.is_file() or artifacts.file_sha256(path) != reference_sha256.get(model)):
            raise ComparisonBlocked(["reference-scores-differ"])
        if path.is_file():
            sides[(configuration, model)] = load_scores(path)
    results = [compare(row, sides) for row in COMPARISONS[step]]
    output = {"step": step, "comparisons": results}
    if step == "3.5":
        output["tb1"] = {model: tb1_choice(results, model) for model in artifacts.MODELS}
    return output


def _pairs(values, name) -> dict:
    pairs = {}
    for value in values or []:
        key, separator, item = value.partition("=")
        if not separator or key in pairs:
            raise ComparisonBlocked([f"malformed-{name}"])
        pairs[key] = item
    return pairs


def scores_paths_for(step, artifacts_root, runs, reference_run_id) -> dict:
    """Return the scores file of each (configuration, model) the comparisons of ``step`` use."""
    root = Path(artifacts_root) / "phase3"
    paths = {}
    for _, _, model, new, reference in COMPARISONS[step]:
        for configuration in (new, reference):
            if configuration == REFERENCE:
                directory = root / REFERENCE_STEP / reference_run_id
            elif configuration in runs:
                directory = root / STEP_DIRECTORIES[step] / runs[configuration]
            else:
                raise ComparisonBlocked(["configuration-run-missing"])
            paths[(configuration, model)] = directory / model / artifacts.SCORES_NAME
    return paths


def check_run_sides(scores_paths, runs) -> None:
    """End the command BLOCKED when the scores file of a configuration run names, in its approval, a configuration or a
    run other than the ones that ``runs`` maps it to; the scores files of T are checked by their SHA-256 instead."""
    for (configuration, _), path in scores_paths.items():
        path = Path(path)
        if configuration == REFERENCE or not path.is_file():
            continue
        scores = json.loads(path.read_bytes())
        approval = scores.get("approval") if isinstance(scores, dict) else None
        if not isinstance(approval, dict) or (approval.get("configuration"), approval.get("run")) != (
            configuration, runs.get(configuration)
        ):
            raise ComparisonBlocked(["run-mapping-differs"])


def main(argv=None) -> int:
    """Run the comparisons of one step and print one status line, no value; return 0, or 2 when BLOCKED."""
    parser = argparse.ArgumentParser(prog="comparisons", description="Write the registered comparisons of one step.")
    parser.add_argument("--step", required=True, choices=tuple(COMPARISONS))
    parser.add_argument("--artifacts-root", required=True, type=Path)
    parser.add_argument("--comparison-number", required=True, type=int)
    parser.add_argument("--run", action="append", metavar="CONFIGURATION=RUN_ID")
    parser.add_argument("--reference-run-id", required=True)
    parser.add_argument("--reference-scores-sha256", action="append", metavar="MODEL=SHA256")
    arguments = parser.parse_args(argv)
    directory = (Path(arguments.artifacts_root) / "phase3" / STEP_DIRECTORIES[arguments.step]
                 / f"comparisons-{arguments.comparison_number:02d}")
    try:
        directory.mkdir(parents=True, exist_ok=False)
    except FileExistsError:
        print("BLOCKED: comparison-directory-exists")
        return 2
    try:
        runs = _pairs(arguments.run, "run")
        paths = scores_paths_for(arguments.step, arguments.artifacts_root, runs, arguments.reference_run_id)
        check_run_sides(paths, runs)
        results = run_comparisons(arguments.step, paths, _pairs(arguments.reference_scores_sha256, "reference-sha256"))
        with open(directory / artifacts.COMPARISON_RESULTS_NAME, "xb") as handle:
            handle.write(artifacts.canonical_json(results))
        if artifacts.comparison_storage_violations(directory):
            raise ComparisonBlocked([STORAGE_VIOLATION])
    except ComparisonBlocked as blocked:
        reasons = blocked.reasons
    except (OSError, ValueError, KeyError, TypeError) as error:
        reasons = [f"exception-{type(error).__name__}"]
    else:
        digest = artifacts.file_sha256(directory / artifacts.COMPARISON_RESULTS_NAME)
        print(f"COMPARISONS {arguments.step}: written; results SHA-256 {digest}")
        return 0
    with open(directory / artifacts.COMPARISON_BLOCKED_NAME, "ab"):
        pass
    print("BLOCKED: " + ", ".join(dict.fromkeys(reasons)))
    return 2


if __name__ == "__main__":
    sys.exit(main())
