"""Calibration, evaluation and selection of the entries on their Development out-of-fold predictions.

An entry is one candidate with one carried configuration. The calibration run fits, per entry, the cross-fitted Platt
calibrators and the final calibrator on its out-of-fold file; the evaluation run computes every metric per outer fold
and pooled on the cross-fitted calibrated probabilities and applies the calibration gates; the selection applies the
fixed rule. Every input file is hash-checked before it is parsed, every file is written once into a new run directory,
and the printed report holds rates and metrics at four decimals, never a count, an input path or an input hash. No
command reads the sealed split: the rows come from the out-of-fold files alone.
"""

from __future__ import annotations

import argparse
import itertools
import json
import pickle
import re
import statistics
import subprocess
import sys
from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq

from . import artifacts, comparisons, platt_calibration, scorer, selection_rule
from . import evaluation_metrics as em

STEP = "step-4-3"
PHASE_DIRECTORY = "phase4"
ENTRIES = selection_rule.SIMPLICITY_ORDER
RF_ENTRIES = ("rf-T", "rf-CW")
PROTOCOL_PATH = "plans/260925-roadmap-phase-0-10/protocol-phase-4.md"
RUN_ID = re.compile(r"step43-(calibration|evaluation|selection)-[0-9]{2}")
CALIBRATION_RUN, EVALUATION_RUN, SELECTION_RUN = "calibration-run", "evaluation-run", "selection"
COMPLETED, STOPPED = "completed", "stopped"
REPORT_DECIMALS = 4
# Gate values: the ECE ceiling is this factor times the Development default rate; both bands are inclusive.
ECE_RATE_FACTOR = 0.2
SLOPE_BAND = (0.9, 1.1)
INTERCEPT_BAND = (-0.1, 0.1)
PARTIAL_GINI_RANGE = (0.0, 0.4)
H_MEASURE_PRIOR = (2.0, 2.0)
GATE_FIT_NOT_CONVERGED = "gate-fit-not-converged"
CALIBRATOR_NAME = "calibrator.json"
FOLD_FITS_NAME = "fold-fits.json"
CALIBRATED_OOF_NAME = "calibrated-oof.parquet"
EVALUATION_NAME = "evaluation.json"
SELECTION_NAME = "selection.json"
INPUT_GROUPS = {"oof": ENTRIES, "rf_refits": RF_ENTRIES}
FILE_FIELDS = ("path", "sha256")
CALIBRATED_SCHEMA = pa.schema(
    [("row_position", pa.int64()), ("fold", pa.int64()), ("label", pa.int64()), ("probability", pa.float64())]
)
SCALAR_METRICS = (
    "auc", "gini", "ks", "ks_at_cut_off", "pcc", "partial_gini", "h_measure", "brier", "log_loss", "ece", "pr_auc",
    "calibration_slope", "calibration_intercept",
)
_SHA256 = re.compile(r"[0-9a-f]{64}")


class RunRefused(Exception):
    """A run is refused before it writes anything; only reason codes are carried."""

    def __init__(self, reasons):
        super().__init__(", ".join(reasons))
        self.reasons = list(reasons)


def _verified_bytes(path, expected_sha256, reason) -> bytes:
    data = Path(path).read_bytes()
    if artifacts.sha256_bytes(data) != expected_sha256:
        raise RunRefused([reason])
    return data


def _write_once(path, data) -> str:
    with open(path, "xb") as handle:
        handle.write(data)
    return artifacts.sha256_bytes(data)


def _parquet_bytes(table) -> bytes:
    sink = pa.BufferOutputStream()
    pq.write_table(table, sink)
    return sink.getvalue().to_pybytes()


def phase4_run_directory(artifacts_root, run_id, kind) -> Path:
    """Create and return the directory of run ``run_id`` of ``kind`` under ``<root>/phase4/step-4-3``.

    The identifier must name the kind; an existing directory is refused, so no run directory is reused.
    """
    found = RUN_ID.fullmatch(run_id) if isinstance(run_id, str) else None
    if found is None or found.group(1) != kind:
        raise RunRefused(["run-id-malformed"])
    directory = Path(artifacts_root) / PHASE_DIRECTORY / STEP / run_id
    if directory.exists():
        raise RunRefused(["run-directory-exists"])
    directory.mkdir(parents=True)
    return directory


def committed_state(repository_root) -> dict:
    """Return the commit at HEAD and the SHA-256 of the protocol there; an uncommitted change of the protocol or a
    failed git command refuses."""

    def git(*arguments):
        return subprocess.run(["git", "-C", str(repository_root), *arguments], env=scorer.git_environment(),
                              capture_output=True, timeout=scorer.GIT_TIMEOUT_SECONDS, check=False)

    try:
        status = git("diff", "--quiet", "HEAD", "--", PROTOCOL_PATH).returncode
        if status == 1:
            raise RunRefused(["protocol-uncommitted"])
        head, protocol = git("rev-parse", "HEAD"), git("show", f"HEAD:{PROTOCOL_PATH}")
    except (OSError, subprocess.TimeoutExpired):
        raise RunRefused(["git-command-failed"]) from None
    if status != 0 or head.returncode != 0 or protocol.returncode != 0:
        raise RunRefused(["git-command-failed"])
    return {"code_commit": head.stdout.decode("ascii").strip(), "protocol_sha256": artifacts.sha256_bytes(protocol.stdout)}


def load_inputs(path) -> tuple:
    """Return the inputs file and its SHA-256 after checking its form; a refusal names a field, never a value.

    The file maps ``oof`` to the out-of-fold file of each entry and ``rf_refits`` to the refit of each forest entry,
    each item with exactly a ``path`` and a ``sha256``.
    """
    data = Path(path).read_bytes()
    try:
        inputs = json.loads(data.decode("utf-8"))
    except ValueError:
        raise RunRefused(["inputs-file-unreadable"]) from None
    if not isinstance(inputs, dict) or sorted(inputs) != sorted(INPUT_GROUPS):
        raise RunRefused(["inputs-file-fields-differ"])
    for group, names in INPUT_GROUPS.items():
        items = inputs[group]
        if not isinstance(items, dict) or sorted(items) != sorted(names):
            raise RunRefused(["inputs-file-entries-differ"])
        for item in items.values():
            if (not isinstance(item, dict) or sorted(item) != sorted(FILE_FIELDS) or not isinstance(item["path"], str)
                    or not isinstance(item["sha256"], str) or not _SHA256.fullmatch(item["sha256"])):
                raise RunRefused(["inputs-file-item-malformed"])
    return inputs, artifacts.sha256_bytes(data)


def read_entry_oof(path, expected_sha256):
    """Return one out-of-fold file as a frame; it is refused before parsing when its bytes differ from
    ``expected_sha256`` and after parsing when it holds a column outside the out-of-fold schema."""
    data = _verified_bytes(path, expected_sha256, "oof-differs")
    frame = pq.read_table(pa.BufferReader(data)).to_pandas()
    try:
        platt_calibration.checked_frame(frame)
    except ValueError:
        raise RunRefused(["oof-columns-differ"]) from None
    if "row_position" not in frame.columns:
        raise RunRefused(["oof-columns-differ"])
    return frame


def check_shared_rows(frames) -> None:
    """Refuse unless every frame covers the row positions 0 to N - 1 once, with the same fold and label per position."""
    reference = None
    for frame in frames.values():
        positions = frame["row_position"].to_numpy()
        order = np.argsort(positions, kind="stable")
        if not np.array_equal(positions[order], np.arange(positions.size)):
            raise RunRefused(["oof-rows-not-covered-once"])
        rows = (frame["fold"].to_numpy()[order], frame["label"].to_numpy()[order])
        if reference is None:
            reference = rows
        elif not (np.array_equal(reference[0], rows[0]) and np.array_equal(reference[1], rows[1])):
            raise RunRefused(["oof-folds-or-labels-differ"])


def _load_refit(path, expected_sha256) -> dict:
    data = _verified_bytes(path, expected_sha256, "refit-differs")
    fitted = pickle.loads(data)
    if not isinstance(fitted, dict) or set(fitted) != {"preprocessing", "estimator"}:
        raise RunRefused(["refit-malformed"])
    return fitted


def rf_epsilon_from_refit(path, expected_sha256) -> float:
    """Return the clipping bound 1 / (2T) of a forest entry, T being the number of trees of its loaded refit."""
    estimator = _load_refit(path, expected_sha256)["estimator"]
    try:
        return platt_calibration.rf_epsilon(getattr(estimator, "n_estimators", None))
    except ValueError:
        raise RunRefused(["forest-tree-count-missing"]) from None


def calibrate_entry(frame, eps_rf=None) -> dict:
    """Return the cross-fitted calibrated probabilities of one entry, its five fold fits, its final fit on all pooled
    rows and the reason codes of those six fits."""
    crossed = platt_calibration.cross_fit(frame, eps_rf)
    final = platt_calibration.final_fit(frame, eps_rf)
    reasons = platt_calibration.entry_reasons([*crossed["fits"].values(), final])
    return {"calibrated": crossed["calibrated"], "fold_fits": crossed["fits"], "final": final, "reasons": reasons}


def _fit_record(fit) -> dict:
    return {"a": fit.a, "b": fit.b, "converged": fit.converged}


def calibrator_record(entry, fit, eps_rf) -> dict:
    """Return the calibrator artifact of an entry: the final Platt fit and the forest clipping bound (None otherwise)."""
    return {"entry": entry, **_fit_record(fit), "eps_rf": eps_rf}


def run_calibration(repository_root, inputs_path, artifacts_root, run_id) -> dict:
    """Calibrate the seven entries and write, per entry, the calibrated out-of-fold file, the fold fits and the
    calibrator, then the run manifest; return its SHA-256 with the manifest."""
    state = committed_state(repository_root)
    inputs, inputs_sha256 = load_inputs(inputs_path)
    frames = {entry: read_entry_oof(item["path"], item["sha256"]) for entry, item in inputs["oof"].items()}
    check_shared_rows(frames)
    eps = {entry: rf_epsilon_from_refit(item["path"], item["sha256"]) for entry, item in inputs["rf_refits"].items()}
    results = {entry: calibrate_entry(frames[entry], eps.get(entry)) for entry in ENTRIES}
    directory = phase4_run_directory(artifacts_root, run_id, "calibration")
    files = {}
    for entry in ENTRIES:
        frame, result = frames[entry], results[entry]
        (directory / entry).mkdir()
        table = pa.table({
            "row_position": frame["row_position"].to_numpy(dtype=np.int64),
            "fold": frame["fold"].to_numpy(dtype=np.int64),
            "label": frame["label"].to_numpy(dtype=np.int64),
            "probability": np.asarray(result["calibrated"], dtype=np.float64),
        }, schema=CALIBRATED_SCHEMA)
        written = {
            CALIBRATED_OOF_NAME: _parquet_bytes(table),
            FOLD_FITS_NAME: artifacts.canonical_json({str(fold): _fit_record(fit) for fold, fit in result["fold_fits"].items()}),
            CALIBRATOR_NAME: artifacts.canonical_json(calibrator_record(entry, result["final"], eps.get(entry))),
        }
        for name, data in written.items():
            files[f"{entry}/{name}"] = _write_once(directory / entry / name, data)
    manifest = {
        "run_kind": CALIBRATION_RUN, "run_id": run_id, **state, "inputs_file_sha256": inputs_sha256,
        "entries": {entry: {"reasons": results[entry]["reasons"], "eps_rf": eps.get(entry)} for entry in ENTRIES},
        "files": files,
    }
    return {"status": COMPLETED, "manifest_sha256": artifacts.write_run_manifest(directory, manifest), "manifest": manifest}


def _metric_set(y, p, order, cut_off) -> dict:
    partial = em.partial_gini(y, p, em.AXIS_PREDICTED_PD, *PARTIAL_GINI_RANGE)
    lift = em.lift_and_gain(y, p, order)
    slope = em.calibration_slope(y, p)
    intercept = em.calibration_intercept(y, p)
    return {
        "auc": em.auc(y, p), "gini": em.gini(y, p), "ks": em.ks(y, p),
        "ks_at_cut_off": em.ks_at(y, p, cut_off, True), "pcc": em.pcc(y, p, cut_off, True),
        "partial_gini": None if isinstance(partial, em.NotAvailable) else partial,
        "partial_gini_not_available": partial.reason if isinstance(partial, em.NotAvailable) else None,
        "h_measure": em.h_measure(y, p, *H_MEASURE_PRIOR), "brier": em.brier(y, p), "log_loss": em.log_loss(y, p),
        "ece": em.ece(y, p, order), "pr_auc": em.pr_auc(y, p),
        "lift": lift["lift"], "cumulative_gain": lift["cumulative_gain"],
        "calibration_slope": slope["slope"], "calibration_slope_converged": slope["converged"],
        "calibration_intercept": intercept["intercept"], "calibration_intercept_converged": intercept["converged"],
    }


def evaluate_entry(y, p, folds, order, rate) -> dict:
    """Return every metric of one entry per outer fold, with their mean and sample SD, and pooled.

    The cut-off c is computed once on the pooled probabilities, at the share ``rate`` predicted default, and used
    unchanged in every fold; ties in the binned metrics are broken by ``order``.
    """
    y, p, folds, order = (np.asarray(value) for value in (y, p, folds, order))
    cut_off = em.cut_off(p, rate, em.CUT_OFF_AT_SHARE)
    per_fold = {}
    for fold in artifacts.FOLDS:
        rows = folds == fold
        per_fold[fold] = _metric_set(y[rows], p[rows], order[rows], cut_off)
    summary = {}
    for name in SCALAR_METRICS:
        values = [per_fold[fold][name] for fold in artifacts.FOLDS]
        available = all(value is not None for value in values)
        summary[name] = {"mean": statistics.fmean(values) if available else None,
                         "sd": statistics.stdev(values) if available else None}
    return {"cut_off": cut_off, "achieved_share": float(np.mean(p > cut_off)), "pooled": _metric_set(y, p, order, cut_off),
            "per_fold": per_fold, "fold_summary": summary}


def gate_result(pooled, rate) -> dict:
    """Return the gate reasons of one entry from its pooled metrics.

    A pooled slope fit or intercept search that did not converge stops the run before any gate is read; otherwise the
    ECE ceiling is ``ECE_RATE_FACTOR`` times ``rate`` and the bands are inclusive.
    """
    ceiling = ECE_RATE_FACTOR * rate
    if not (pooled["calibration_slope_converged"] and pooled["calibration_intercept_converged"]):
        return {"stop": True, "reasons": [GATE_FIT_NOT_CONVERGED], "ece_ceiling": ceiling}
    values = {"ece": pooled["ece"], "slope": pooled["calibration_slope"], "intercept": pooled["calibration_intercept"]}
    return {"stop": False, "reasons": selection_rule.gate_reasons(values, ceiling, SLOPE_BAND, INTERCEPT_BAND),
            "ece_ceiling": ceiling}


def paired_reports(fold_auc) -> list:
    """Return the paired statistics of every pair of entries over the same five folds, each later entry of the
    simplicity order against each earlier one; descriptive only."""
    return [{"new": new, "reference": reference, **comparisons.paired_statistics(fold_auc[new], fold_auc[reference])}
            for reference, new in itertools.combinations(ENTRIES, 2)]


def _read_manifest(path, expected_sha256, kind) -> dict:
    manifest = json.loads(_verified_bytes(path, expected_sha256, "manifest-differs").decode("utf-8"))
    if not isinstance(manifest, dict) or manifest.get("run_kind") != kind or not isinstance(manifest.get("files"), dict):
        raise RunRefused(["manifest-kind-differs"])
    return manifest


def _run_file(manifest_path, manifest, name) -> bytes:
    return _verified_bytes(Path(manifest_path).parent / name, manifest["files"].get(name), "run-file-differs")


def run_evaluation(repository_root, calibration_manifest_path, expected_sha256, artifacts_root, run_id) -> dict:
    """Evaluate the seven calibrated entries, apply the gates and write the evaluation and its manifest.

    The status is ``stopped`` when any entry's pooled slope fit or intercept search did not converge; no selection is
    made here.
    """
    state = committed_state(repository_root)
    calibration = _read_manifest(calibration_manifest_path, expected_sha256, CALIBRATION_RUN)
    frames = {}
    for entry in ENTRIES:
        data = _run_file(calibration_manifest_path, calibration, f"{entry}/{CALIBRATED_OOF_NAME}")
        frame = pq.read_table(pa.BufferReader(data)).to_pandas()
        frames[entry] = frame.sort_values("row_position", kind="mergesort").reset_index(drop=True)
    check_shared_rows(frames)
    rate = float(frames[ENTRIES[0]]["label"].mean())
    entries = {}
    for entry in ENTRIES:
        frame = frames[entry]
        evaluation = evaluate_entry(frame["label"].to_numpy(dtype=np.int64), frame["probability"].to_numpy(),
                                    frame["fold"].to_numpy(dtype=np.int64), frame["row_position"].to_numpy(), rate)
        entries[entry] = {**evaluation, "gate": gate_result(evaluation["pooled"], rate),
                          "platt_reasons": list(calibration["entries"][entry]["reasons"])}
    fold_auc = {entry: [entries[entry]["per_fold"][fold]["auc"] for fold in artifacts.FOLDS] for entry in ENTRIES}
    result = {"rate": rate, "ece_ceiling": ECE_RATE_FACTOR * rate, "entries": entries, "fold_auc": fold_auc,
              "paired": paired_reports(fold_auc)}
    stopped = [entry for entry in ENTRIES if entries[entry]["gate"]["stop"]]
    status = STOPPED if stopped else COMPLETED
    directory = phase4_run_directory(artifacts_root, run_id, "evaluation")
    files = {EVALUATION_NAME: _write_once(directory / EVALUATION_NAME, artifacts.canonical_json(result))}
    manifest = {"run_kind": EVALUATION_RUN, "run_id": run_id, **state, "calibration_manifest_sha256": expected_sha256,
                "status": status, "stopped_entries": stopped, "files": files}
    return {"status": status, "manifest_sha256": artifacts.write_run_manifest(directory, manifest), "result": result}


def run_selection(repository_root, evaluation_manifest_path, expected_sha256, artifacts_root, run_id) -> dict:
    """Select one entry by the fixed rule from a completed evaluation and write the selection and its manifest."""
    state = committed_state(repository_root)
    evaluation = _read_manifest(evaluation_manifest_path, expected_sha256, EVALUATION_RUN)
    if evaluation.get("status") != COMPLETED:
        raise RunRefused(["evaluation-stopped"])
    result = json.loads(_run_file(evaluation_manifest_path, evaluation, EVALUATION_NAME).decode("utf-8"))
    fold_auc = {entry: result["fold_auc"][entry] for entry in ENTRIES}
    not_selectable = {entry: [*result["entries"][entry]["platt_reasons"], *result["entries"][entry]["gate"]["reasons"]]
                      for entry in ENTRIES}
    selection = selection_rule.select_entry(fold_auc, not_selectable)
    directory = phase4_run_directory(artifacts_root, run_id, "selection")
    files = {SELECTION_NAME: _write_once(directory / SELECTION_NAME, artifacts.canonical_json(selection))}
    manifest = {"run_kind": SELECTION_RUN, "run_id": run_id, **state, "evaluation_manifest_sha256": expected_sha256,
                "status": selection["status"], "files": files}
    return {"status": selection["status"], "manifest_sha256": artifacts.write_run_manifest(directory, manifest),
            "selection": selection}


def _decimal(value) -> str:
    return "not available" if value is None else f"{value:.{REPORT_DECIMALS}f}"


def calibration_report(outcome) -> list:
    """Return one line per entry: whether its six Platt fits leave it selectable."""
    entries = outcome["manifest"]["entries"]
    return [f"{entry}: calibrated; not selectable: {', '.join(entries[entry]['reasons'])}" if entries[entry]["reasons"]
            else f"{entry}: calibrated" for entry in ENTRIES]


def evaluation_report(outcome) -> list:
    """Return the rate, the ECE ceiling and, per entry, the mean fold AUC with its SD, the pooled ECE, slope and
    intercept and the gate reasons, at four decimals."""
    result = outcome["result"]
    lines = [f"Development default rate {_decimal(result['rate'])}; ECE ceiling {_decimal(result['ece_ceiling'])}"]
    for entry in ENTRIES:
        item = result["entries"][entry]
        auc, pooled = item["fold_summary"]["auc"], item["pooled"]
        reasons = [*item["platt_reasons"], *item["gate"]["reasons"]]
        lines.append(f"{entry}: mean fold AUC {_decimal(auc['mean'])} (SD {_decimal(auc['sd'])}); pooled ECE "
                     f"{_decimal(pooled['ece'])}, slope {_decimal(pooled['calibration_slope'])}, intercept "
                     f"{_decimal(pooled['calibration_intercept'])}; {', '.join(reasons) if reasons else 'gates pass'}")
    return lines


def selection_report(outcome) -> list:
    """Return the selected entry, or STOP, with the leader and whether it was replaced by a simpler entry."""
    selection = outcome["selection"]
    if selection["status"] != selection_rule.SELECTED:
        return ["no entry is selectable"]
    return [f"selected {selection['entry']}; leader {selection['leader']}; replaced {selection['replaced']}"]


def main(argv=None) -> int:
    """Run one command and print its report and one status line; return 0 when it completed and 2 otherwise."""
    parser = argparse.ArgumentParser(prog="development_evaluation",
                                     description="Calibration, evaluation and selection on the Development out-of-fold "
                                                 "predictions.")
    commands = parser.add_subparsers(dest="command", required=True)
    calibration = commands.add_parser(CALIBRATION_RUN)
    evaluation = commands.add_parser(EVALUATION_RUN)
    selection = commands.add_parser(SELECTION_RUN)
    for command in (calibration, evaluation, selection):
        command.add_argument("--repository-root", required=True, type=Path)
        command.add_argument("--artifacts-root", required=True, type=Path)
        command.add_argument("--run-id", required=True)
    calibration.add_argument("--inputs-file", required=True, type=Path)
    evaluation.add_argument("--calibration-manifest", required=True, type=Path)
    evaluation.add_argument("--calibration-manifest-sha256", required=True)
    selection.add_argument("--evaluation-manifest", required=True, type=Path)
    selection.add_argument("--evaluation-manifest-sha256", required=True)
    arguments = parser.parse_args(argv)
    try:
        if arguments.command == CALIBRATION_RUN:
            outcome = run_calibration(arguments.repository_root, arguments.inputs_file, arguments.artifacts_root,
                                      arguments.run_id)
            lines = calibration_report(outcome)
        elif arguments.command == EVALUATION_RUN:
            outcome = run_evaluation(arguments.repository_root, arguments.calibration_manifest,
                                     arguments.calibration_manifest_sha256, arguments.artifacts_root, arguments.run_id)
            lines = evaluation_report(outcome)
        else:
            outcome = run_selection(arguments.repository_root, arguments.evaluation_manifest,
                                    arguments.evaluation_manifest_sha256, arguments.artifacts_root, arguments.run_id)
            lines = selection_report(outcome)
    except RunRefused as refusal:
        print(f"REFUSED: {refusal}")
        return 2
    except Exception as error:  # noqa: BLE001
        # Only the type is shown: the message of an error raised while a file is parsed could quote a value.
        print(f"ERROR: {type(error).__name__}")
        return 2
    for line in lines:
        print(line)
    print(f"{arguments.command}: {outcome['status']}; manifest SHA-256 {outcome['manifest_sha256']}")
    return 0 if outcome["status"] in (COMPLETED, selection_rule.SELECTED) else 2


if __name__ == "__main__":
    sys.exit(main())
