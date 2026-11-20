"""Single opening of the sealed split for the locked entry: every refusal first, then one read, one prediction file,
and the metrics computed from that file only.

``opening_refusals`` reads the committed contract and protocol of the repository it is given and collects every reason
to refuse; ``run_opening`` calls the sealed-table reader only when that list is empty. The sealed rows pass through the
fitted preprocessing of the locked refit by ``transform`` only, and nothing is fitted on them. Each decision row is
recognised by a fixed token in its cell; a row without its token, or with a malformed or repeated one, refuses.
"""

from __future__ import annotations

import datetime
import json
import os
import pickle
import re
from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq

from src import config
from src.pipeline import splits

from . import evaluation_metrics as em
from . import fold_procedure, inference, pipeline_common, platt_calibration, scorer

CONTRACT_PATH = "plans/260925-roadmap-phase-0-10/execution-contract-phase-4.md"
PROTOCOL_PATH = "plans/260925-roadmap-phase-0-10/protocol-phase-4.md"
DECISION_SECTION = "H"
REGISTER_SECTION = "17"
LOCK_ROW, GRANT_ROW, UD27_ROW, F01_ROW = "OD-P4-6", "OD-P4-9", "OD-P4-10", "OD-P4-4"
APPROVED, BLOCKED = "approved", "blocked"
ID, TARGET = config.ID_COLUMN, config.TARGET_COLUMN
BOOSTERS = ("xgboost", "lightgbm")
_SHA = r"([0-9a-f]{64})"
ENTRY = r"((?:lr_woe|lr|rf|xgboost|lightgbm)-(?:T|CW))"

# Fixed tokens, written verbatim into the cell of each row when it is committed.
TOKENS = {
    LOCK_ROW: ("[LOCK ROW:", re.compile(
        rf"\[LOCK ROW: OWNER-APPROVED; ENTRY: {ENTRY}; PROTOCOL-VERSION: ([0-9]+); PROTOCOL-SHA256: {_SHA}; "
        rf"REFIT-SHA256: {_SHA}; REFIT-MANIFEST-SHA256: {_SHA}; CALIBRATOR-SHA256: {_SHA}\]")),
    GRANT_ROW: ("[AG-OPEN GRANT:", re.compile(
        rf"\[AG-OPEN GRANT: OWNER-APPROVED; COMMAND-FILE-SHA256: {_SHA}; FEATURE-TABLE-SHA256: {_SHA}\]")),
    UD27_ROW: ("[UD-27 RESOLUTION:", re.compile(r"\[UD-27 RESOLUTION: OWNER-APPROVED\]")),
    F01_ROW: ("[F-01 DECISION:", re.compile(r"\[F-01 DECISION: OWNER-APPROVED\]")),
}
F01_CASE_TOKEN = ("[F-01 CASE:", re.compile(r"\[F-01 CASE: OWNER-APPROVED; CASE: ([23])\]"))
SEAL_CHECKS_TOKEN = ("[SEAL CHECKS:", re.compile(
    r"\[SEAL CHECKS: OWNER-RECORDED; S-1: PASS; S-2: PASS; S-3: PASS; DATE: ([0-9]{4}-[0-9]{2}-[0-9]{2})\]"))


class OpeningRefused(Exception):
    """The opening is refused; only reason codes are carried."""

    def __init__(self, reasons):
        super().__init__(", ".join(reasons))
        self.reasons = list(reasons)


def committed_texts(root) -> dict:
    """Return the contract and the protocol at HEAD; uncommitted changes, a failed git command or a moving HEAD block."""
    try:
        for path in (CONTRACT_PATH, PROTOCOL_PATH):
            status = scorer._git(root, "diff", "--quiet", "HEAD", "--", path).returncode
            if status == 1:
                raise scorer._Blocked("uncommitted-change")
            if status != 0:
                raise scorer._Blocked("git-command-failed")
        head = scorer._git_output(root, "rev-parse", "HEAD").decode("ascii").strip()
        contract = scorer._git_output(root, "show", f"HEAD:{CONTRACT_PATH}")
        protocol = scorer._git_output(root, "show", f"HEAD:{PROTOCOL_PATH}")
        if scorer._git_output(root, "rev-parse", "HEAD").decode("ascii").strip() != head:
            raise scorer._Blocked("head-moved")
    except (OSError, UnicodeDecodeError):
        raise scorer._Blocked("git-command-failed") from None
    return {"commit": head, "contract": contract, "protocol": protocol}


def decision_rows(contract_text) -> list:
    """Return (ID, cell) for each row of the decision-row tables of the contract."""
    return [(cells[0], " ".join(cells[1:])) for header, cells, _ in
            scorer._table_rows(scorer._section_lines(contract_text, DECISION_SECTION)) if header[:1] == ["ID"]]


def register_versions(protocol_text) -> list:
    """Return the version numbers of the protocol's version register."""
    versions = [int(cells[0]) for header, cells, _ in
                scorer._table_rows(scorer._section_lines(protocol_text, REGISTER_SECTION))
                if header[:1] == ["Version"] and cells and cells[0].isdigit()]
    if not versions:
        raise scorer._Blocked("malformed-protocol")
    return versions


def _token_in(cell, token):
    opening, pattern = token
    found = pattern.findall(cell)
    if cell.count(opening) != 1 or len(found) != 1:
        return None
    return found[0] if isinstance(found[0], tuple) else (found[0],) if pattern.groups else ()


def row_token(rows, row_id, token):
    """Return the groups of ``token`` in the single row ``row_id``, or None when the row or its token is missing."""
    cells = [cell for code, cell in rows if code == row_id]
    return _token_in(cells[0], token) if len(cells) == 1 else None


def unique_token(rows, token):
    """Return the groups of ``token`` when exactly one row holds it, else None."""
    opening = token[0]
    cells = [cell for _, cell in rows if opening in cell]
    return _token_in(cells[0], token) if len(cells) == 1 else None


def file_sha256(path):
    path = Path(path)
    if path.is_symlink() or not path.is_file():
        return None
    return em_sha256(path.read_bytes())


def em_sha256(data) -> str:
    import hashlib

    return hashlib.sha256(data).hexdigest()


def opening_refusals(repository_root, *, refit_path, refit_manifest_path, calibrator_path, command_file_path,
                     predictions_path, today=None) -> dict:
    """Return every reason to refuse the opening, checked before the sealed split is touched, with the tokens read."""
    try:
        state = committed_texts(repository_root)
        contract_text = state["contract"].decode("utf-8")
        protocol_text = state["protocol"].decode("utf-8")
        rows = decision_rows(contract_text)
        versions = register_versions(protocol_text)
    except UnicodeDecodeError:
        return {"status": BLOCKED, "reasons": ["malformed-contract"]}
    except scorer._Blocked as blocked:
        return {"status": BLOCKED, "reasons": [blocked.reason]}
    reasons, tokens = [], {}
    for row_id, token in TOKENS.items():
        tokens[row_id] = row_token(rows, row_id, token)
        if tokens[row_id] is None:
            reasons.append(f"{row_id}-missing-or-not-approved")
    if unique_token(rows, F01_CASE_TOKEN) is None:
        reasons.append("f01-case-row-missing-or-not-approved")
    seal = unique_token(rows, SEAL_CHECKS_TOKEN)
    day = (today or datetime.date.today()).isoformat()
    if seal is None:
        reasons.append("seal-checks-missing")
    elif seal[0] != day:
        reasons.append("seal-checks-not-today")
    lock = tokens[LOCK_ROW]
    if lock is not None:
        _, version, protocol_sha256, refit_sha256, manifest_sha256, calibrator_sha256 = lock
        if em_sha256(state["protocol"]) != protocol_sha256:
            reasons.append("protocol-differs-from-the-lock-row")
        if int(version) != max(versions):
            reasons.append("protocol-version-differs-from-the-lock-row")
        for path, expected, reason in ((refit_path, refit_sha256, "refit-differs"),
                                       (refit_manifest_path, manifest_sha256, "refit-manifest-differs"),
                                       (calibrator_path, calibrator_sha256, "calibrator-differs")):
            if file_sha256(path) != expected:
                reasons.append(reason)
    grant = tokens[GRANT_ROW]
    if grant is not None and file_sha256(command_file_path) != grant[0]:
        reasons.append("command-file-differs")
    if os.path.lexists(predictions_path):
        reasons.append("prediction-file-exists")
    status = APPROVED if not reasons else BLOCKED
    return {"status": status, "reasons": reasons, "lock": lock, "grant": grant, "commit": state["commit"]}


def load_locked_model(path, expected_sha256) -> dict:
    """Return the fitted preprocessing and estimator of the locked refit, read once and hash-checked before unpickling."""
    data = Path(path).read_bytes()
    if em_sha256(data) != expected_sha256:
        raise OpeningRefused(["refit-differs"])
    fitted = pickle.loads(data)
    if not isinstance(fitted, dict) or set(fitted) != {"preprocessing", "estimator"}:
        raise OpeningRefused(["refit-malformed"])
    return fitted


def load_calibrator(path, expected_sha256) -> tuple:
    """Return the Platt fit and the forest clipping bound (None for a model with a margin) of the locked entry."""
    data = Path(path).read_bytes()
    if em_sha256(data) != expected_sha256:
        raise OpeningRefused(["calibrator-differs"])
    record = json.loads(data)
    fit = platt_calibration.PlattFit(a=float(record["a"]), b=float(record["b"]), converged=bool(record["converged"]))
    if fit.reasons:
        raise OpeningRefused(fit.reasons)
    return fit, record.get("eps_rf")


def predictor_columns(preprocessing) -> list:
    """Return the predictor columns that the fitted preprocessing was built with, numeric then string.

    A key, label or gender column among them refuses, so neither the identifier nor the label can reach it.
    """
    numeric = getattr(preprocessing, "numeric_predictors", None)
    string = getattr(preprocessing, "string_predictors", None)
    if numeric is None or string is None:
        raise OpeningRefused(["predictor-lists-missing"])
    columns = [*numeric, *string]
    if set(columns) & set(pipeline_common.EXCLUDED_COLUMNS):
        raise OpeningRefused(["excluded-column-among-predictors"])
    return columns


def calibrated_predictions(model, fitted, calibrator, eps_rf, rows) -> np.ndarray:
    """Return the calibrated probability of each row: transform by the fitted preprocessing, score, then Platt.

    Only the preprocessing's own predictor columns are passed to ``transform``. The score is the raw margin as the
    out-of-fold runs computed it, or the clipped logit of the forest probability.
    """
    columns = predictor_columns(fitted["preprocessing"])
    missing = [name for name in columns if name not in rows.columns]
    if missing:
        raise OpeningRefused(["predictor-column-missing"])
    matrix = fitted["preprocessing"].transform(rows.loc[:, columns])
    estimator = fitted["estimator"]
    data = np.asarray(matrix, dtype=np.float64) if model in BOOSTERS else matrix
    margin = fold_procedure.raw_margin(model, estimator, data)
    if margin is None:
        if eps_rf is None or not 0.0 < eps_rf < 0.5:
            raise OpeningRefused(["forest-clipping-bound-missing"])
        q = np.clip(fold_procedure.predict_positive(estimator, data), eps_rf, 1.0 - eps_rf)
        scores = np.log(q) - np.log1p(-q)
    else:
        scores = margin
    return platt_calibration.apply_platt(calibrator, scores)


def write_predictions(path, identifiers, labels, probabilities) -> str:
    """Write the prediction file once, never replacing one, and return the SHA-256 of its bytes."""
    table = pa.table({ID: pa.array(identifiers, pa.int64()), "label": pa.array(labels, pa.int64()),
                      "probability": pa.array(probabilities, pa.float64())})
    sink = pa.BufferOutputStream()
    pq.write_table(table, sink)
    data = sink.getvalue().to_pybytes()
    with open(path, "xb") as handle:
        handle.write(data)
    return em_sha256(data)


def metrics_from_file(path, expected_sha256, settings) -> dict:
    """Return every metric with its interval, computed only from the prediction file whose bytes have
    ``expected_sha256``.

    ``settings`` gives the cut-off and its strictness, the partial Gini axis, range and normalisation, the H-measure
    prior, the number of bootstrap samples and the seed. Ties are ordered by the row order of the file.
    """
    data = Path(path).read_bytes()
    if em_sha256(data) != expected_sha256:
        raise OpeningRefused(["prediction-file-differs"])
    table = pq.read_table(pa.BufferReader(data))
    y = table.column("label").to_numpy()
    p = table.column("probability").to_numpy()
    order = np.arange(y.size)
    c, strict = settings["cut_off"], settings.get("strict", True)
    pg, hm = settings["partial_gini"], settings["h_measure"]
    bootstrapped = {
        "ks": lambda y_, p_, o_: em.ks(y_, p_),
        "ks_at_cut_off": lambda y_, p_, o_: em.ks_at(y_, p_, c, strict),
        "pcc": lambda y_, p_, o_: em.pcc(y_, p_, c, strict),
        "partial_gini": lambda y_, p_, o_: em.partial_gini(y_, p_, pg["axis"], pg["lower"], pg["upper"],
                                                            pg.get("normalisation", em.NORMALISE_RANGE)),
        "h_measure": lambda y_, p_, o_: em.h_measure(y_, p_, hm["alpha"], hm["beta"]),
        "brier": lambda y_, p_, o_: em.brier(y_, p_),
        "log_loss": lambda y_, p_, o_: em.log_loss(y_, p_),
        "ece": lambda y_, p_, o_: em.ece(y_, p_, o_),
        "pr_auc": lambda y_, p_, o_: em.pr_auc(y_, p_),
        "lift": lambda y_, p_, o_: em.lift_and_gain(y_, p_, o_)["lift"],
        "cumulative_gain": lambda y_, p_, o_: em.lift_and_gain(y_, p_, o_)["cumulative_gain"],
        "calibration_slope": lambda y_, p_, o_: em.calibration_slope(y_, p_)["slope"],
        "calibration_intercept": lambda y_, p_, o_: em.calibration_intercept(y_, p_)["intercept"],
    }
    n_samples = settings.get("n_samples", inference.BOOTSTRAP_SAMPLES)
    seed = settings.get("seed", inference.SEED)
    results = {"auc_and_gini": inference.delong_interval(y, p)}
    for name, metric in bootstrapped.items():
        interval = inference.bootstrap_interval(metric, y, p, order, n_samples=n_samples, seed=seed)
        results[name] = {key: interval[key] for key in ("estimate", "estimate_not_available", "lower", "upper",
                                                        "n_samples", "n_not_available", "not_available_reasons",
                                                        "seed", "level")}
    return results


def run_opening(repository_root, sealed_root, *, refit_path, refit_manifest_path, calibrator_path, command_file_path,
                predictions_path, settings, today=None, reader=None, on_predictions=None) -> dict:
    """Run the opening: refuse unless every check passes, then read the sealed feature table once, write the
    prediction file once and compute every metric from it.

    ``reader`` defaults to the sealed-table reader and is called at most once, and only after the checks pass.
    ``on_predictions``, when given, is called once with the SHA-256 of the prediction file after the file is written
    and before any metric is computed, so that the hash can be recorded first; an error it raises stops the run there.
    """
    checks = opening_refusals(repository_root, refit_path=refit_path, refit_manifest_path=refit_manifest_path,
                              calibrator_path=calibrator_path, command_file_path=command_file_path,
                              predictions_path=predictions_path, today=today)
    if checks["status"] != APPROVED:
        raise OpeningRefused(checks["reasons"])
    entry, _, _, refit_sha256, _, calibrator_sha256 = checks["lock"]
    command_sha256, feature_table_sha256 = checks["grant"]
    fitted = load_locked_model(refit_path, refit_sha256)
    calibrator, eps_rf = load_calibrator(calibrator_path, calibrator_sha256)
    model = entry.rsplit("-", 1)[0]
    # Every check that depends only on the refit and the calibrator runs before the single read.
    predictor_columns(fitted["preprocessing"])
    if model == "rf" and (eps_rf is None or not 0.0 < eps_rf < 0.5):
        raise OpeningRefused(["forest-clipping-bound-missing"])
    event = {"phase": splits.UNLOCK_PHASE, "authorization": f"{GRANT_ROW} command file {command_sha256}"}
    table = (reader or splits.open_sealed_feature_table)(Path(sealed_root), event, feature_table_sha256)
    rows = table.to_pandas().sort_values(ID, kind="mergesort").reset_index(drop=True)
    probabilities = calibrated_predictions(model, fitted, calibrator, eps_rf, rows)
    predictions_sha256 = write_predictions(predictions_path, rows[ID].to_numpy(), rows[TARGET].to_numpy(),
                                           probabilities)
    if on_predictions is not None:
        on_predictions(predictions_sha256)
    return {"entry": entry, "commit": checks["commit"], "predictions_sha256": predictions_sha256,
            "metrics": metrics_from_file(predictions_path, predictions_sha256, settings)}
