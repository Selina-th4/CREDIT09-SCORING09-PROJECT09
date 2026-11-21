"""Path-dependent TreeSHAP of the locked booster on its raw margin, grouping, Platt composition and additivity.

The explanation path transforms the rows with the fitted preprocessing of the refit, computes the booster's own
contributions over the tree range read from the refit, sums the output columns of each source predictor, and maps
them through the Platt line a * s + b. The value it must add up to, v(x), comes from a separate call of the PHASE 4
scoring function on the same raw rows: the logit of the calibrated probability that function returns.
"""

from __future__ import annotations

import numpy as np

from src.models import opening

from .locked_model import ExplanationRefused, is_locked

YES, NO = "yes", "no"


def _require_locked(entry) -> None:
    if not is_locked(entry):
        raise ExplanationRefused(["model-not-loaded-through-the-locked-loader"])


def tree_range(estimator) -> tuple:
    """Return the iteration range the wrapper's margin call uses: up to the best iteration when one is set."""
    rounds = int(estimator.get_booster().num_boosted_rounds())
    try:
        best = int(estimator.best_iteration)
    except (AttributeError, KeyError, TypeError, ValueError):
        best = None
    return (0, rounds if best is None else best + 1)


def transformed(entry, rows) -> np.ndarray:
    """Return the matrix the booster reads, built by this path's own ``transform`` call."""
    preprocessing = entry.fitted["preprocessing"]
    columns = opening.predictor_columns(preprocessing)
    if any(name not in rows.columns for name in columns):
        raise ExplanationRefused(["predictor-column-missing"])
    return np.asarray(preprocessing.transform(rows.loc[:, columns]), dtype=np.float64)


def margin_contributions(estimator, matrix, iteration_range) -> tuple:
    """Return (phi_0, phi, margin) over ``iteration_range``: the bias, one contribution per column, the raw margin."""
    from xgboost import DMatrix

    booster = estimator.get_booster()
    data = DMatrix(np.asarray(matrix, dtype=np.float64), missing=np.nan)
    contributions = np.asarray(booster.predict(data, pred_contribs=True, iteration_range=iteration_range),
                               dtype=np.float64)
    margin = np.asarray(booster.predict(data, output_margin=True, iteration_range=iteration_range), dtype=np.float64)
    if contributions.ndim != 2 or contributions.shape != (matrix.shape[0], matrix.shape[1] + 1):
        raise ExplanationRefused(["contribution-shape-differs"])
    return contributions[:, -1], contributions[:, :-1], margin


def grouped(phi, schema) -> tuple:
    """Return the source predictors in schema order and the sum of the contributions of each one's columns."""
    phi = np.asarray(phi, dtype=np.float64)
    if phi.ndim != 2 or phi.shape[1] != len(schema):
        raise ExplanationRefused(["schema-length-differs-from-the-contributions"])
    names, index = [], {}
    for item in schema:
        source = item.get("source_predictor") if isinstance(item, dict) else None
        if not source:
            raise ExplanationRefused(["column-without-source"])
        if source not in index:
            index[source] = len(names)
            names.append(source)
    totals = np.zeros((phi.shape[0], len(names)), dtype=np.float64)
    for column, item in enumerate(schema):
        totals[:, index[item["source_predictor"]]] += phi[:, column]
    return names, totals


def calibrated_parts(calibrator, phi0, grouped_phi) -> tuple:
    """Return the base value a * phi_0 + b and the grouped contributions a * Phi in calibrated log-odds."""
    a, b = float(calibrator.a), float(calibrator.b)
    if not a > 0.0:
        raise ExplanationRefused(["platt-slope-not-positive"])
    return a * np.asarray(phi0, dtype=np.float64) + b, a * np.asarray(grouped_phi, dtype=np.float64)


def logit(p) -> np.ndarray:
    """Return log(p) - log1p(-p); a probability of 0 or 1 refuses."""
    p = np.asarray(p, dtype=np.float64)
    if not ((p > 0.0) & (p < 1.0)).all():
        raise ExplanationRefused(["production-value-not-finite"])
    return np.log(p) - np.log1p(-p)


def production_value(entry, rows) -> np.ndarray:
    """Return v(x): the logit of the calibrated probability of the unmodified PHASE 4 scoring function."""
    _require_locked(entry)
    try:
        p = opening.calibrated_predictions(entry.model, entry.fitted, entry.calibrator, entry.eps_rf, rows)
    except opening.OpeningRefused as refused:
        raise ExplanationRefused(refused.reasons) from None
    return logit(p)


def residuals(v, base, parts) -> np.ndarray:
    """Return R(x) = abs(v(x) - (base(x) + sum of the grouped parts of x))."""
    return np.abs(np.asarray(v, dtype=np.float64) - (np.asarray(base) + np.asarray(parts).sum(axis=1)))


def explain_rows(entry, rows, tau=None) -> dict:
    """Return the grouped explanation of ``rows`` with v(x) and R(x); with ``tau``, an R(x) above it refuses."""
    _require_locked(entry)
    estimator = entry.fitted["estimator"]
    matrix = transformed(entry, rows)
    phi0, phi, _ = margin_contributions(estimator, matrix, tree_range(estimator))
    names, grouped_phi = grouped(phi, entry.fitted["preprocessing"].schema_)
    base, parts = calibrated_parts(entry.calibrator, phi0, grouped_phi)
    v = production_value(entry, rows)
    r = residuals(v, base, parts)
    if tau is not None and bool((r > tau).any()):
        raise ExplanationRefused(["residual-above-tau"])
    return {"names": names, "base": base, "parts": parts, "value": v, "residuals": r}


def gate_line(max_residual, tau) -> str:
    """Return the published line of the additivity gate."""
    return f"max R ≤ τ: {YES if max_residual <= tau else NO} (τ = {tau})"
