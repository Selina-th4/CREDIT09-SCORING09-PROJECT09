"""Comparison command: the registered paired comparisons of the configuration runs against their reference.

Each comparison reads the per-fold ROC-AUC that the scorer wrote once in the scores file of each side, and computes the
five differences on the same folds, their mean, the sample SD of the differences and the sample SD of the reference's
fold values, and the reading of the registered rule. A comparison with a side held under the investigation trigger is
neither computed nor used; one with a side missing is BLOCKED. The scores files of the reference run T are checked
against the SHA-256 values given, and each scores file of a configuration run must name, in its approval, the
configuration and the run that the command maps it to. For the imbalance comparisons TB1 gives each model's choice.

The analysis step reads the scores file of every model of every configuration, each through the pin file it is given,
and adds the tuning comparisons of T against U, the cross-model comparisons of each model against LR + WOE within T,
and per configuration the ranking of the usable models by their mean fold ROC-AUC with their fold stability. A scores
file that records no investigation status gives a BLOCKED side; no status is assumed.

The results are written once in a new comparison directory, which no report publishes; the command prints one status
line and no value.
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
from pathlib import Path

from . import artifacts, pin_files, scorer

IMB, EXT, TAB, TUNE, XMOD = "IMB", "EXT", "TAB", "TUNE", "XMOD"
REFERENCE = "T"
UNTUNED = "U"
REPORTED, HELD, BLOCKED = "reported", "HELD", "BLOCKED"
IMPROVEMENT, CONTRIBUTION, LOWER, NO_DIFFERENCE = "improvement", "contribution observed", "lower", "no difference shown"
READINGS = (IMPROVEMENT, CONTRIBUTION, LOWER, NO_DIFFERENCE)
# Purposes whose reading above SD_B is an improvement; the others read a contribution observed.
IMPROVEMENT_PURPOSES = (TUNE, IMB, XMOD)
# Statuses of a result that a comparison may use; any other blocks its use until the investigation is decided.
USABLE_STATUSES = (scorer.NOT_TRIGGERED, "cleared")
STATUS_NOT_RECORDED = "status not recorded"
TB1_ORDER = ("CW", "OS", "US")
KEEP_T = "keep T"
STEP_DIRECTORIES = {"3.5": "step-3-5", "3.6": "step-3-6", "3.7": "step-3-7"}
REFERENCE_STEP = "step-3-4"
STORAGE_VIOLATION = "storage-violation"
ANALYSIS_STEP = "3.7"
# The step directory of the runs whose scores files the analysis step reads, in the order of its rankings.
CONFIGURATION_STEPS = {
    UNTUNED: "step-3-3", REFERENCE: REFERENCE_STEP, "CW": "step-3-5", "OS": "step-3-5", "US": "step-3-5",
    "X": "step-3-6", "A": "step-3-6", "B": "step-3-6", "C": "step-3-6",
}
RESAMPLED_CONFIGURATIONS = ("OS", "US")
BOOSTERS = ("xgboost", "lightgbm")
XMOD_REFERENCE_MODEL = "lr_woe"


def configuration_models(configuration) -> tuple:
    """Return the models that ``configuration`` runs: the boosters only for the resampled configurations."""
    return BOOSTERS if configuration in RESAMPLED_CONFIGURATIONS else tuple(artifacts.MODELS)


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


def _tuning_and_cross_model():
    rows = [(f"CMP-{number:02d}", TUNE, model, REFERENCE, UNTUNED) for number, model in enumerate(artifacts.MODELS, 1)]
    others = [model for model in artifacts.MODELS if model != XMOD_REFERENCE_MODEL]
    rows += [(f"CMP-{number:02d}", XMOD, model, REFERENCE, REFERENCE) for number, model in enumerate(others, 35)]
    return rows


# (comparison ID, purpose, model, new configuration, reference configuration); D is T. A cross-model comparison sets
# the model of its new side; its reference side is LR + WOE in the same configuration.
COMPARISONS = {"3.5": _imbalance(), "3.6": _ablations(), ANALYSIS_STEP: _tuning_and_cross_model()}


class ComparisonBlocked(Exception):
    """The command ends BLOCKED; only reason codes are carried."""

    def __init__(self, reasons):
        super().__init__(", ".join(reasons))
        self.reasons = list(reasons)


def _fold_values(scores) -> list:
    per_fold = sorted(scores["per_fold"], key=lambda item: item["fold"])
    if [item["fold"] for item in per_fold] != list(artifacts.FOLDS):
        raise ValueError("a scores file holds one ROC-AUC per outer fold")
    return [float(item["roc_auc"]) for item in per_fold]


def load_scores(path) -> tuple:
    """Return the per-fold ROC-AUC in fold order and the investigation status of one scores file."""
    scores = json.loads(Path(path).read_bytes())
    return _fold_values(scores), scores["dec060_status"]


def analysis_side(scores) -> tuple:
    """Return the per-fold ROC-AUC and the investigation status of one parsed scores file of the analysis step; a file
    that records no status gives ``STATUS_NOT_RECORDED``."""
    status = scores.get("dec060_status")
    return _fold_values(scores), status if isinstance(status, str) else STATUS_NOT_RECORDED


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
    """Return the reading of the registered rule: above SD_B strictly is an improvement (TUNE, IMB, XMOD) or a
    contribution observed (EXT, TAB); below minus SD_B is lower; otherwise no difference is shown."""
    if mean_delta > sd_b:
        return IMPROVEMENT if purpose in IMPROVEMENT_PURPOSES else CONTRIBUTION
    if mean_delta < -sd_b:
        return LOWER
    return NO_DIFFERENCE


def compare(row, sides) -> dict:
    """Return one comparison from the scores of its two sides; ``sides`` maps (configuration, model) to (values, status)
    and lacks a side whose scores are missing; a side whose file records no status is BLOCKED as a missing one is."""
    identifier, purpose, model, new, reference = row
    result = {"id": identifier, "purpose": purpose, "model": model, "new": new, "reference": reference}
    reference_model = model
    if purpose == XMOD:
        reference_model = XMOD_REFERENCE_MODEL
        result["reference_model"] = reference_model
    pair = (sides.get((new, model)), sides.get((reference, reference_model)))
    if any(side is None or side[1] == STATUS_NOT_RECORDED for side in pair):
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


def competition_ranks(values) -> dict:
    """Return the rank of each key by its value, the highest first; equal values share the better rank (1, 2, 2, 4)."""
    return {key: 1 + sum(other > value for other in values.values()) for key, value in values.items()}


def rankings(sides) -> list:
    """Return, per configuration, its usable models ranked by their unrounded mean fold ROC-AUC with their fold
    stability, and its other models with their status only."""
    output = []
    for configuration in CONFIGURATION_STEPS:
        models = configuration_models(configuration)
        ranked = [model for model in models if sides[(configuration, model)][1] in USABLE_STATUSES]
        order = competition_ranks({model: statistics.fmean(sides[(configuration, model)][0]) for model in ranked})
        fold_ranks = [
            competition_ranks({model: sides[(configuration, model)][0][position] for model in ranked})
            for position in range(len(artifacts.FOLDS))
        ]
        not_ranked = []
        for model in models:
            status = sides[(configuration, model)][1]
            if model in ranked:
                continue
            if status == STATUS_NOT_RECORDED:
                not_ranked.append({"model": model, "status": BLOCKED, "reason": "status-not-recorded"})
            else:
                not_ranked.append({"model": model, "status": status})
        output.append({
            "configuration": configuration,
            "ranked": [
                {"model": model, "rank": order[model], "fold_sd": statistics.stdev(sides[(configuration, model)][0]),
                 "fold_ranks": [ranks[model] for ranks in fold_ranks]}
                for model in sorted(ranked, key=lambda name: (order[name], models.index(name)))
            ],
            "not_ranked": not_ranked,
        })
    return output


def run_analysis(sides) -> dict:
    """Return the results of the analysis step from the side of every (configuration, model): the tuning and
    cross-model comparisons, the per-fold ROC-AUC as read, and the rankings with the cross-model readings beside T."""
    results = [compare(row, sides) for row in COMPARISONS[ANALYSIS_STEP]]
    ranks = rankings(sides)
    beside = [
        {"id": item["id"], "model": item["model"], "status": item["status"],
         **({"reading": item["reading"]} if item["status"] == REPORTED else {})}
        for item in results if item["purpose"] == XMOD
    ]
    for entry in ranks:
        if entry["configuration"] == REFERENCE:
            entry["cross_model_readings"] = beside
    per_fold = [
        {"configuration": configuration, "model": model, "status": status, "roc_auc": values}
        for (configuration, model), (values, status) in sides.items()
    ]
    return {"step": ANALYSIS_STEP, "comparisons": results, "per_fold_roc_auc": per_fold, "rankings": ranks}


def analysis_scores_paths(artifacts_root, runs, reference_run_id) -> dict:
    """Return the scores file of every model of every configuration that the analysis step reads."""
    root = Path(artifacts_root) / "phase3"
    paths = {}
    for configuration, step_directory in CONFIGURATION_STEPS.items():
        run = reference_run_id if configuration == REFERENCE else runs.get(configuration)
        if run is None:
            raise ComparisonBlocked(["configuration-run-missing"])
        for model in configuration_models(configuration):
            paths[(configuration, model)] = root / step_directory / run / model / artifacts.SCORES_NAME
    return paths


def read_analysis_sides(paths, runs, pins, repository_root) -> dict:
    """Return the side of every (configuration, model), each scores file read once through pin file 1; a file of a
    configuration run must name, in its approval, the configuration and the run that ``runs`` maps it to."""
    root = Path(repository_root).absolute()
    sides = {}
    for (configuration, model), path in paths.items():
        relative = Path(path).absolute().relative_to(root).as_posix()
        scores = json.loads(pin_files.read_pinned(pins, root, relative, pin_files.SCORES))
        if configuration not in (REFERENCE, UNTUNED) and not _names_its_run(scores, configuration, runs[configuration]):
            raise ComparisonBlocked(["run-mapping-differs"])
        sides[(configuration, model)] = analysis_side(scores)
    return sides


def _analysis_results(arguments, runs) -> dict:
    needed = (arguments.repository_root, arguments.pin_file_1, arguments.pin_file_1_sha256, arguments.protocol,
              arguments.protocol_sha256, arguments.protocol_version)
    if any(value is None for value in needed):
        raise ComparisonBlocked(["analysis-input-missing"])
    if artifacts.file_sha256(arguments.protocol) != arguments.protocol_sha256:
        raise ComparisonBlocked(["protocol-differs"])
    pins = pin_files.read_pin_file(arguments.pin_file_1, arguments.pin_file_1_sha256)
    paths = analysis_scores_paths(arguments.artifacts_root, runs, arguments.reference_run_id)
    results = run_analysis(read_analysis_sides(paths, runs, pins, arguments.repository_root))
    return {**results, "protocol": {"version": arguments.protocol_version, "sha256": arguments.protocol_sha256}}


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
        if not _names_its_run(json.loads(path.read_bytes()), configuration, runs.get(configuration)):
            raise ComparisonBlocked(["run-mapping-differs"])


def _names_its_run(scores, configuration, run) -> bool:
    approval = scores.get("approval") if isinstance(scores, dict) else None
    return isinstance(approval, dict) and (approval.get("configuration"), approval.get("run")) == (configuration, run)


def main(argv=None) -> int:
    """Run the comparisons of one step and print one status line, no value; return 0, or 2 when BLOCKED."""
    parser = argparse.ArgumentParser(prog="comparisons", description="Write the registered comparisons of one step.")
    parser.add_argument("--step", required=True, choices=tuple(COMPARISONS))
    parser.add_argument("--artifacts-root", required=True, type=Path)
    parser.add_argument("--comparison-number", required=True, type=int)
    parser.add_argument("--run", action="append", metavar="CONFIGURATION=RUN_ID")
    parser.add_argument("--reference-run-id", required=True)
    parser.add_argument("--reference-scores-sha256", action="append", metavar="MODEL=SHA256")
    parser.add_argument("--repository-root", type=Path)
    parser.add_argument("--pin-file-1", type=Path)
    parser.add_argument("--pin-file-1-sha256")
    parser.add_argument("--protocol", type=Path)
    parser.add_argument("--protocol-sha256")
    parser.add_argument("--protocol-version")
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
        if arguments.step == ANALYSIS_STEP:
            results = _analysis_results(arguments, runs)
        else:
            paths = scores_paths_for(arguments.step, arguments.artifacts_root, runs, arguments.reference_run_id)
            check_run_sides(paths, runs)
            results = run_comparisons(arguments.step, paths,
                                      _pairs(arguments.reference_scores_sha256, "reference-sha256"))
        with open(directory / artifacts.COMPARISON_RESULTS_NAME, "xb") as handle:
            handle.write(artifacts.canonical_json(results))
        if artifacts.comparison_storage_violations(directory):
            raise ComparisonBlocked([STORAGE_VIOLATION])
    except ComparisonBlocked as blocked:
        reasons = blocked.reasons
    except pin_files.PinFileRefused as refused:
        reasons = [refused.reason]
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
