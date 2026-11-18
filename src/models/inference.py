"""Interval estimates for a single evaluation: DeLong's variance of the AUC and the percentile case bootstrap.

DeLong's variance is computed from mid-rank placement values, with no loop over pairs. The bootstrap resamples rows
with replacement from one seeded generator; a metric that bins its rows bins each sample anew, since it receives the
sample's own scores and order positions.
"""

from __future__ import annotations

import math
from statistics import NormalDist

import numpy as np

from .evaluation_metrics import NotAvailable, _arrays, _class_sizes, average_ranks

BOOTSTRAP_SAMPLES = 2000
SEED = 42
LEVEL = 0.95


def delong(y, p) -> dict:
    """Return the AUC and DeLong's variance of it.

    With m defaults X and n non-defaults Y, V10(X_i) is the share of Y below X_i and V01(Y_j) the share of X above
    Y_j, a tie counting one half; the variance is var(V10) / m + var(V01) / n with sample variances.
    """
    labels, scores = _arrays(y, p)
    n_negative, n_positive = _class_sizes(labels)
    if n_positive < 2 or n_negative < 2:
        raise ValueError("at least two rows of each class are required")
    positives, negatives = scores[labels == 1], scores[labels == 0]
    combined = average_ranks(np.concatenate([positives, negatives]))
    v10 = (combined[:n_positive] - average_ranks(positives)) / n_negative
    v01 = 1.0 - (combined[n_positive:] - average_ranks(negatives)) / n_positive
    variance = np.var(v10, ddof=1) / n_positive + np.var(v01, ddof=1) / n_negative
    return {"auc": float(v10.mean()), "variance": float(variance)}


def delong_interval(y, p, level=LEVEL) -> dict:
    """Return the AUC with its normal interval from DeLong's variance, and the Gini with that interval mapped by
    2 * AUC - 1. The bounds are not clipped to [0, 1]."""
    if not 0.0 < level < 1.0:
        raise ValueError("the level must lie strictly between 0 and 1")
    result = delong(y, p)
    half = NormalDist().inv_cdf(0.5 + level / 2.0) * math.sqrt(result["variance"])
    lower, upper = result["auc"] - half, result["auc"] + half
    return {
        "auc": result["auc"],
        "variance": result["variance"],
        "auc_lower": lower,
        "auc_upper": upper,
        "gini": 2.0 * result["auc"] - 1.0,
        "gini_lower": 2.0 * lower - 1.0,
        "gini_upper": 2.0 * upper - 1.0,
        "level": level,
    }


def bootstrap_interval(metric, y, p, order=None, n_samples=BOOTSTRAP_SAMPLES, seed=SEED, level=LEVEL) -> dict:
    """Return the percentile case-bootstrap interval of ``metric(y, p, order)``.

    Each of ``n_samples`` samples draws N row positions with replacement from ``numpy.random.default_rng(seed)``; the
    metric gets the labels, scores and order positions of those rows. A metric that returns a vector gets one interval
    per component. The bounds are the linear-interpolation quantiles at (1 - level) / 2 and (1 + level) / 2. A sample
    on which the metric fails raises, so no failed sample is dropped silently. A sample on which the metric returns
    ``NotAvailable`` is counted, with its reason, in ``n_not_available``; the bounds use the other samples, and are
    None when no sample is available. An estimate that is ``NotAvailable`` is reported as None with its reason.
    """
    if not 0.0 < level < 1.0:
        raise ValueError("the level must lie strictly between 0 and 1")
    if isinstance(n_samples, bool) or not isinstance(n_samples, int) or n_samples < 1:
        raise ValueError("the number of samples must be a positive integer")
    labels, scores = _arrays(y, p)
    tie_order = np.arange(labels.size) if order is None else np.asarray(order)
    if tie_order.shape != labels.shape:
        raise ValueError("one order position per row is required")
    point = metric(labels, scores, tie_order)
    estimate_reason = point.reason if isinstance(point, NotAvailable) else None
    estimate = None if estimate_reason else np.asarray(point, dtype=np.float64)
    generator = np.random.default_rng(seed)
    kept, reasons = [], {}
    for sample in range(n_samples):
        rows = generator.integers(0, labels.size, size=labels.size)
        value = metric(labels[rows], scores[rows], tie_order[rows])
        if isinstance(value, NotAvailable):
            reasons[value.reason] = reasons.get(value.reason, 0) + 1
            continue
        kept.append(np.asarray(value, dtype=np.float64))
    values = np.asarray(kept, dtype=np.float64)
    vector = bool(kept) and values.ndim > 1 or (estimate is not None and estimate.ndim > 0)
    tail = (1.0 - level) / 2.0
    lower = upper = None
    if kept:
        low, high = np.quantile(values, [tail, 1.0 - tail], axis=0)
        lower, upper = (low.tolist(), high.tolist()) if vector else (float(low), float(high))
    if estimate is not None:
        estimate = estimate.tolist() if estimate.ndim else float(estimate)
    return {
        "estimate": estimate,
        "estimate_not_available": estimate_reason,
        "lower": lower,
        "upper": upper,
        "values": values,
        "n_samples": n_samples,
        "n_not_available": sum(reasons.values()),
        "not_available_reasons": reasons,
        "seed": seed,
        "level": level,
    }
