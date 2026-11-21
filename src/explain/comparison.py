"""Comparison of the locked explanations with the contributions of the WOE logistic regression.

The WOE model is linear in its WOE columns, so its exact SHAP value is beta_j * (WOE_j(x) - mean of WOE_j over the
rows explained). The measures compare the two models on the source features they share, matched by exact name
equality after the WOE column prefix is removed, and return aggregates and shares only.
"""

from __future__ import annotations

import numpy as np
from scipy.stats import rankdata

from .locked_model import ExplanationRefused

WOE_PREFIX = "woe__"


def source_name(name) -> str:
    """Return the source-feature name of a WOE column name, or the name unchanged."""
    return name[len(WOE_PREFIX):] if name.startswith(WOE_PREFIX) else name


def woe_contributions(fitted, rows) -> tuple:
    """Return the source names and the centred linear contributions of a fitted WOE logistic regression."""
    preprocessing, estimator = fitted["preprocessing"], fitted["estimator"]
    matrix = np.asarray(preprocessing.transform(rows), dtype=np.float64)
    coefficients = np.asarray(estimator.coef_, dtype=np.float64)
    schema = preprocessing.schema_
    if matrix.ndim != 2 or coefficients.shape != (1, matrix.shape[1]) or len(schema) != matrix.shape[1]:
        raise ExplanationRefused(["woe-coefficients-differ-from-the-columns"])
    names = [source_name(item["source_predictor"]) for item in schema]
    if len(set(names)) != len(names):
        raise ExplanationRefused(["woe-source-repeated"])
    return names, coefficients[0] * (matrix - matrix.mean(axis=0))


def _spearman(locked_mean, woe_mean):
    ranks_a = rankdata(locked_mean, method="average")
    ranks_b = rankdata(woe_mean, method="average")
    if np.ptp(ranks_a) == 0 or np.ptp(ranks_b) == 0:
        return None
    return float(np.corrcoef(ranks_a, ranks_b)[0, 1])


def _top_k_overlap(a, b, k) -> float:
    width = min(k, a.shape[1])
    # A stable sort keeps tied contributions in the order of the shared set.
    top_a = np.argsort(-np.abs(a), axis=1, kind="stable")[:, :width]
    top_b = np.argsort(-np.abs(b), axis=1, kind="stable")[:, :width]
    shares = [len(set(row_a) & set(row_b)) / width for row_a, row_b in zip(top_a, top_b)]
    return float(np.mean(shares))


def _sign_agreement(a, b) -> tuple:
    counted = (a != 0) & (b != 0)
    denominators = counted.sum(axis=1)
    kept = denominators > 0
    agreements = ((np.sign(a) == np.sign(b)) & counted).sum(axis=1)
    mean = float(np.mean(agreements[kept] / denominators[kept])) if kept.any() else None
    return mean, float(1.0 - kept.mean())


def comparison_measures(locked_names, locked_parts, woe_names, woe_parts, k, s_min) -> dict:
    """Return the measures of the comparison on the shared source features, aggregates and shares only."""
    locked_parts = np.asarray(locked_parts, dtype=np.float64)
    woe_parts = np.asarray(woe_parts, dtype=np.float64)
    if locked_parts.shape != (locked_parts.shape[0], len(locked_names)) or woe_parts.shape != (
            woe_parts.shape[0], len(woe_names)):
        raise ExplanationRefused(["contributions-differ-from-the-names"])
    if locked_parts.shape[0] != woe_parts.shape[0] or locked_parts.shape[0] == 0:
        raise ExplanationRefused(["row-counts-differ"])
    woe_index = {source_name(name): position for position, name in enumerate(woe_names)}
    shared = [name for name in locked_names if name in woe_index]
    locked_index = {name: position for position, name in enumerate(locked_names)}
    result = {"shared_features": len(shared), "locked_features": len(locked_names),
              "overlap_share": len(shared) / len(locked_names) if locked_names else 0.0, "k": int(k),
              "s_min": int(s_min)}
    if not shared:
        result.update({"spearman": None, "spearman_reason": "no-shared-feature", "top_k_overlap": None,
                       "sign_agreement": None, "rows_without_sign_comparison_share": 1.0})
        return result
    a = locked_parts[:, [locked_index[name] for name in shared]]
    b = woe_parts[:, [woe_index[name] for name in shared]]
    if len(shared) < s_min:
        spearman, reason = None, "shared-set-below-s-min"
    else:
        spearman = _spearman(np.abs(a).mean(axis=0), np.abs(b).mean(axis=0))
        reason = None if spearman is not None else "constant-ranks"
    sign, left_out = _sign_agreement(a, b)
    result.update({"spearman": spearman, "spearman_reason": reason, "top_k_overlap": _top_k_overlap(a, b, k),
                   "sign_agreement": sign, "rows_without_sign_comparison_share": left_out})
    return result
