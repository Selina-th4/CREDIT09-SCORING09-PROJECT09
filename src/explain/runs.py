"""Run commands of the explanation runs: additivity, global, local, comparison and timing.

Each command reads its tokens from the committed PHASE 5 contract, loads the locked entry through the hash-checked
loader, runs the Development-only guard, and writes its outputs and a run manifest once under
``<artifacts root>/phase5/step-5-2/<run id>``. The comparison also loads the hash-checked WOE refit and explains the
same Development rows with both models. Only status lines and SHA-256 values are printed, never a value.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import numpy as np

from src.models import artifacts, fold_procedure, opening

from . import business_labels, comparison
from . import development_rows as guard
from . import feasibility, reason_codes, tree_shap
from .locked_model import (ExplanationRefused, committed_files, load_comparison_model, load_locked_entry,
                           phase5_tokens)

ADDITIVITY, GLOBAL, LOCAL, COMPARISON, TIMING = "additivity", "global", "local", "comparison", "timing"
KINDS = (ADDITIVITY, GLOBAL, LOCAL, COMPARISON)
PHASE_DIRECTORY, STEP = "phase5", "step-5-2"
RUN_ID = re.compile(r"step52-(additivity|global|local|comparison)-[0-9]{2}")
RESULTS_NAME = "results.json"
RUN_KIND = "phase5-explanation"
SEED = 42
PERCENTILES = (10.0, 50.0, 90.0)
DECIMALS = 4
ALL, SAMPLE = "ALL", "SAMPLE"
LABELS_DOCUMENT = "docs/business-labels.md"


def check_labelled_sources(repository_root, schema) -> None:
    """Refuse when a source predictor of ``schema`` has no row in the labels document committed at HEAD."""
    try:
        data = committed_files(repository_root, (LABELS_DOCUMENT,))["files"][LABELS_DOCUMENT]
        labelled = {row[0] for row in business_labels.parse_document(data.decode("utf-8"))}
    except (ExplanationRefused, UnicodeDecodeError):
        raise ExplanationRefused(["labels-document-not-committed"]) from None
    if any(item["source_predictor"] not in labelled for item in schema):
        raise ExplanationRefused(["source-feature-without-label"])


def explained_identifiers(development, tokens) -> np.ndarray:
    """Return the rows explained: all Development rows, or one sample without replacement over the split order."""
    choice = tokens["global_rows"]
    if choice == ALL:
        return np.asarray(development)
    if choice != SAMPLE:
        raise ExplanationRefused(["global-rows-token-missing"])
    n = tokens["n"]
    if n >= len(development):
        raise ExplanationRefused(["sample-size-not-below-the-development-size"])
    positions = np.sort(np.random.default_rng(SEED).choice(len(development), size=n, replace=False))
    return np.asarray(development)[positions]


def example_positions(probabilities) -> list:
    """Return the positions of the rows whose calibrated PD is closest to the 10th, 50th and 90th percentiles.

    Percentiles use linear interpolation; on a tie the first row in the order given is taken.
    """
    p = np.asarray(probabilities, dtype=np.float64)
    targets = np.percentile(p, PERCENTILES, method="linear")
    return [int(np.argmin(np.abs(p - target))) for target in targets]


def _example(entry, result, position, order, k) -> dict:
    parts = result["parts"][position]
    codes = reason_codes.reason_codes(entry, result["names"], parts, order, k)
    shown = {code["feature"] for code in codes}
    remainder = float(sum(value for name, value in zip(result["names"], parts) if name not in shown))
    probability = 1.0 / (1.0 + np.exp(-result["value"][position]))
    return {
        "base": round(float(result["base"][position]), DECIMALS),
        "reason_codes": [{**code, "contribution": round(code["contribution"], DECIMALS)} for code in codes],
        "remainder": round(remainder, DECIMALS),
        "calibrated_pd": round(float(probability), DECIMALS),
    }


def run_directory(artifacts_root, run_id, kind) -> Path:
    found = RUN_ID.fullmatch(run_id or "")
    if found is None or found.group(1) != kind:
        raise ExplanationRefused(["run-id-malformed"])
    directory = Path(artifacts_root) / PHASE_DIRECTORY / STEP / run_id
    if directory.exists():
        raise ExplanationRefused(["run-directory-exists"])
    return directory


def _columns(entry, model) -> list:
    """Return the predictor columns of the locked preprocessing, then those only the WOE preprocessing needs."""
    try:
        columns = opening.predictor_columns(entry.fitted["preprocessing"])
        if model is not None:
            columns += [name for name in opening.predictor_columns(model.fitted["preprocessing"])
                        if name not in columns]
    except opening.OpeningRefused as refused:
        raise ExplanationRefused(refused.reasons) from None
    return columns


def run(kind, repository_root, artifacts_root, run_id, refit_manifest_path, calibrator_path, identifiers=None,
        reader=None, lrwoe_manifest_path=None) -> dict:
    """Run one explanation command and write its outputs once; return the status and the manifest SHA-256."""
    if kind not in KINDS:
        raise ExplanationRefused(["unknown-run-kind"])
    directory = run_directory(artifacts_root, run_id, kind)
    tokens = phase5_tokens(repository_root)
    if tokens["tau"] is None:
        raise ExplanationRefused(["tau-token-missing"])
    if kind != LOCAL or identifiers is None:
        if tokens["global_rows"] is None:
            raise ExplanationRefused(["global-rows-token-missing"])
    if kind == COMPARISON and lrwoe_manifest_path is None:
        raise ExplanationRefused(["lrwoe-manifest-missing"])
    entry = load_locked_entry(repository_root, refit_manifest_path, calibrator_path)
    check_labelled_sources(repository_root, entry.fitted["preprocessing"].schema_)
    model = load_comparison_model(repository_root, lrwoe_manifest_path) if kind == COMPARISON else None
    split_sha256 = guard.committed_split_sha256(repository_root)
    feature_path, feature_sha256 = guard.committed_feature_file(repository_root)
    development = guard.development_identifiers(repository_root, split_sha256)
    requested = identifiers if (kind == LOCAL and identifiers is not None) else explained_identifiers(development,
                                                                                                      tokens)
    columns = _columns(entry, model)
    ids = guard.checked_request(requested, development)
    rows = guard.development_feature_rows(feature_path, feature_sha256, ids, columns, reader=reader)
    result = tree_shap.explain_rows(entry, rows, tau=tokens["tau"] if kind == LOCAL else None)
    max_residual = float(result["residuals"].max())
    if kind == COMPARISON:
        woe_names, woe_parts = comparison.woe_contributions(model.fitted, rows)
        record = comparison.comparison_measures(result["names"], result["parts"], woe_names, woe_parts, tokens["k"],
                                                tokens["s_min"])
    elif kind == ADDITIVITY:
        record = {"gate": tree_shap.gate_line(max_residual, tokens["tau"]),
                  "passed": bool(max_residual <= tokens["tau"]), "tau": tokens["tau"]}
    elif kind == GLOBAL:
        means = np.abs(result["parts"]).mean(axis=0)
        record = {"mean_absolute_contribution": {name: float(value) for name, value in zip(result["names"], means)},
                  "top_m": tokens["m"]}
    else:
        order = result["names"]
        if identifiers is None:
            probabilities = 1.0 / (1.0 + np.exp(-result["value"]))
            chosen = example_positions(probabilities)
        else:
            chosen = list(range(len(ids)))
        record = {"examples": [_example(entry, result, position, order, tokens["k"]) for position in chosen]}
    directory.mkdir(parents=True)
    data = artifacts.canonical_json(record)
    with open(directory / RESULTS_NAME, "xb") as handle:
        handle.write(data)
    manifest = {"run_kind": RUN_KIND, "kind": kind, "run_id": run_id, "code_commit": tokens["commit"],
                "files": {RESULTS_NAME: artifacts.sha256_bytes(data)}}
    return {"status": "completed", "manifest_sha256": artifacts.write_run_manifest(directory, manifest)}


def timing(repository_root, refit_manifest_path, calibrator_path) -> str:
    """Return ``fits`` or ``does not fit`` for the explanation of all Development rows within the limit L."""
    tokens = phase5_tokens(repository_root)
    entry = load_locked_entry(repository_root, refit_manifest_path, calibrator_path)
    estimator = entry.fitted["estimator"]
    tree_count = tree_shap.tree_range(estimator)[1]
    depth = fold_procedure._booster_configuration_values(estimator, ("max_depth",))["max_depth"]
    width = len(entry.fitted["preprocessing"].schema_)
    development = guard.development_identifiers(repository_root, guard.committed_split_sha256(repository_root))
    synthetic, matrix = feasibility.synthetic_like(tree_count, depth, width)
    return feasibility.projected(feasibility.seconds_per_row(synthetic, matrix), len(development), tokens["l_minutes"])


def _identifiers(path) -> np.ndarray:
    text = Path(path).read_text(encoding="ascii")
    return np.asarray([int(line) for line in text.split() if line], dtype=np.int64)


def main(argv=None) -> int:
    """Run one command and print its status line; return 0 when it completed and 2 otherwise."""
    parser = argparse.ArgumentParser(prog="runs", description="Explanation runs of the locked entry.")
    commands = parser.add_subparsers(dest="command", required=True)
    for name in (*KINDS, TIMING):
        command = commands.add_parser(name)
        command.add_argument("--repository-root", required=True, type=Path)
        command.add_argument("--refit-manifest", required=True, type=Path)
        command.add_argument("--calibrator", required=True, type=Path)
        if name != TIMING:
            command.add_argument("--artifacts-root", required=True, type=Path)
            command.add_argument("--run-id", required=True)
        if name == LOCAL:
            command.add_argument("--identifiers-file", type=Path, default=None)
        if name == COMPARISON:
            command.add_argument("--lrwoe-manifest", required=True, type=Path)
    arguments = parser.parse_args(argv)
    try:
        if arguments.command == TIMING:
            print("timing: " + timing(arguments.repository_root, arguments.refit_manifest, arguments.calibrator))
            return 0
        identifiers = None
        if arguments.command == LOCAL and arguments.identifiers_file is not None:
            identifiers = _identifiers(arguments.identifiers_file)
        outcome = run(arguments.command, arguments.repository_root, arguments.artifacts_root, arguments.run_id,
                      arguments.refit_manifest, arguments.calibrator, identifiers=identifiers,
                      lrwoe_manifest_path=getattr(arguments, "lrwoe_manifest", None))
    except ExplanationRefused as refused:
        print(f"REFUSED: {refused}")
        return 2
    except Exception as error:  # noqa: BLE001
        # Only the type is shown: the message of an error raised while a file is parsed could quote a value.
        print(f"ERROR: {type(error).__name__}")
        return 2
    print(f"{arguments.command}: {outcome['status']}; manifest SHA-256 {outcome['manifest_sha256']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
