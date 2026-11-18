"""Evaluation metrics of default probabilities and the equal-frequency binning they share.

Every metric takes the labels ``y`` (1 for default, 0 otherwise) and the scores ``p`` of the same rows. Settings that
a later amendment of the evaluation protocol may change (the partial Gini restriction and normalisation, the H-measure
prior, the cut-off reading) are arguments, never module constants. A tie in ``p`` is broken by ``order``, the position
of each row in its order source; without it the row position is used.
"""

from __future__ import annotations

import warnings
from dataclasses import dataclass

import numpy as np
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression

N_BINS = 10
LOG_LOSS_EPSILON = 1e-15
CUT_OFF_AT_RATE = "rate"
CUT_OFF_AT_SHARE = "share"
CUT_OFF_READINGS = (CUT_OFF_AT_RATE, CUT_OFF_AT_SHARE)
AXIS_FALSE_POSITIVE_RATE = "false_positive_rate"
AXIS_PREDICTED_PD = "predicted_pd"
AXES = (AXIS_FALSE_POSITIVE_RATE, AXIS_PREDICTED_PD)
NORMALISE_NONE = "none"
NORMALISE_RANGE = "range"
NORMALISATIONS = (NORMALISE_NONE, NORMALISE_RANGE)
# Unpenalised joint logistic fit of y on logit(p) for the calibration slope.
SLOPE_FIT = {"penalty": None, "solver": "lbfgs", "tol": 1e-8, "max_iter": 1000}
# Root search of the calibration intercept, the slope being fixed at 1 through an offset.
OFFSET_TOLERANCE = 1e-12
OFFSET_MAX_STEPS = 200
H_MEASURE_GRID = 10001
_GRID_CHUNK = 1000
ONE_CLASS_IN_RANGE = "one-class-in-range"


@dataclass(frozen=True)
class NotAvailable:
    """A metric that cannot be computed on the rows given, with the reason code; never a number."""

    reason: str


def _arrays(y, p) -> tuple:
    labels = np.asarray(y)
    scores = np.asarray(p, dtype=np.float64)
    if labels.ndim != 1 or labels.shape != scores.shape or labels.size == 0:
        raise ValueError("one label and one score per row are required")
    if not np.isin(labels, (0, 1)).all():
        raise ValueError("labels must be 0 or 1")
    if not np.isfinite(scores).all():
        raise ValueError("scores must be finite")
    return labels.astype(np.int64), scores


def _class_sizes(labels) -> tuple:
    n_positive = int(labels.sum())
    n_negative = int(labels.size - n_positive)
    if n_positive == 0 or n_negative == 0:
        raise ValueError("both classes are required")
    return n_negative, n_positive


def _require_probabilities(scores) -> None:
    if ((scores < 0.0) | (scores > 1.0)).any():
        raise ValueError("probabilities must lie in [0, 1]")


def _sigmoid(z):
    return 0.5 * (1.0 + np.tanh(0.5 * z))


def _logit(scores, epsilon):
    clipped = np.clip(scores, epsilon, 1.0 - epsilon)
    return np.log(clipped) - np.log1p(-clipped)


def average_ranks(values) -> np.ndarray:
    """Return the 1-based ranks of ``values``, tied values sharing the mean of their ranks."""
    values = np.asarray(values, dtype=np.float64)
    order = np.argsort(values, kind="mergesort")
    ordered = values[order]
    starts = np.flatnonzero(np.r_[True, ordered[1:] != ordered[:-1]])
    ends = np.r_[starts[1:], values.size]
    ranks = np.empty(values.size, dtype=np.float64)
    ranks[order] = np.repeat((starts + ends + 1) / 2.0, ends - starts)
    return ranks


def _roc_counts(labels, scores) -> tuple:
    """Return the cumulative true and false positives at each distinct score, thresholds from the highest down."""
    order = np.argsort(-scores, kind="mergesort")
    ordered, hits = scores[order], labels[order]
    last = np.r_[ordered[1:] != ordered[:-1], True]
    return np.cumsum(hits)[last], np.cumsum(1 - hits)[last]


def roc_points(y, p) -> tuple:
    """Return the false and true positive rates of the ROC curve, from (0, 0) to (1, 1), one point per distinct score."""
    labels, scores = _arrays(y, p)
    n_negative, n_positive = _class_sizes(labels)
    tp, fp = _roc_counts(labels, scores)
    return np.r_[0.0, fp / n_negative], np.r_[0.0, tp / n_positive]


def auc(y, p) -> float:
    """Return the probability that a default scores higher than a non-default, a tie counting one half."""
    labels, scores = _arrays(y, p)
    n_negative, n_positive = _class_sizes(labels)
    ranks = average_ranks(scores)
    return float((ranks[labels == 1].sum() - n_positive * (n_positive + 1) / 2.0) / (n_positive * n_negative))


def gini(y, p) -> float:
    """Return 2 * AUC - 1."""
    return 2.0 * auc(y, p) - 1.0


def ks(y, p) -> float:
    """Return the largest distance between the score distributions of the defaults and the non-defaults."""
    fpr, tpr = roc_points(y, p)
    return float(np.max(np.abs(tpr - fpr)))


def _predicted_default(scores, cut_off, strict):
    return scores > cut_off if strict else scores >= cut_off


def ks_at(y, p, cut_off, strict=True) -> float:
    """Return the distance between the two distributions at ``cut_off``, a row being predicted default when p >= it,
    or when p > it with ``strict``."""
    labels, scores = _arrays(y, p)
    _class_sizes(labels)
    predicted = _predicted_default(scores, cut_off, strict)
    return float(abs(predicted[labels == 1].mean() - predicted[labels == 0].mean()))


def pcc(y, p, cut_off, strict=True) -> float:
    """Return the share of rows whose class at ``cut_off`` equals the label, a row being predicted default when p >= it,
    or when p > it with ``strict``."""
    labels, scores = _arrays(y, p)
    return float((_predicted_default(scores, cut_off, strict).astype(np.int64) == labels).mean())


def cut_off(p, rate, reading) -> float:
    """Return the cut-off of ``reading`` for the default rate ``rate``.

    ``rate``: the rate itself. ``share``: the (k + 1)-th highest score, k = round(rate * N) kept within 1 and N - 1,
    so that with a row predicted default only when p > c at most k rows are predicted default; rows tied at the
    cut-off are predicted non-default.
    """
    if reading not in CUT_OFF_READINGS:
        raise ValueError(f"reading must be one of {CUT_OFF_READINGS}, got {reading!r}")
    if not 0.0 < rate < 1.0:
        raise ValueError("the default rate must lie strictly between 0 and 1")
    if reading == CUT_OFF_AT_RATE:
        return float(rate)
    scores = np.sort(np.asarray(p, dtype=np.float64))[::-1]
    if scores.size < 2 or not np.isfinite(scores).all():
        raise ValueError("at least two finite scores are required")
    k = min(max(int(round(rate * scores.size)), 1), scores.size - 1)
    return float(scores[k])


def brier(y, p) -> float:
    """Return the mean of (p - y) squared."""
    labels, scores = _arrays(y, p)
    _require_probabilities(scores)
    return float(np.mean((scores - labels) ** 2))


def log_loss(y, p, epsilon=LOG_LOSS_EPSILON) -> float:
    """Return the mean negative log-likelihood, p clipped to [epsilon, 1 - epsilon]."""
    labels, scores = _arrays(y, p)
    _require_probabilities(scores)
    clipped = np.clip(scores, epsilon, 1.0 - epsilon)
    return float(-np.mean(labels * np.log(clipped) + (1 - labels) * np.log1p(-clipped)))


def equal_frequency_bins(p, order=None, n_bins=N_BINS) -> np.ndarray:
    """Return the bin of each row: rows sorted by p ascending, ties by ``order``, cut into ``n_bins`` contiguous groups.

    When N is not a multiple of ``n_bins`` the first N mod ``n_bins`` bins, in ascending p, hold one extra row.
    Bin 0 holds the lowest scores.
    """
    scores = np.asarray(p, dtype=np.float64)
    n = scores.size
    if scores.ndim != 1 or n < n_bins:
        raise ValueError("at least one row per bin is required")
    tie_order = np.arange(n) if order is None else np.asarray(order)
    if tie_order.shape != scores.shape:
        raise ValueError("one order position per row is required")
    ranked = np.lexsort((tie_order, scores))
    base, extra = divmod(n, n_bins)
    sizes = np.full(n_bins, base, dtype=np.int64)
    sizes[:extra] += 1
    bins = np.empty(n, dtype=np.int64)
    bins[ranked] = np.repeat(np.arange(n_bins), sizes)
    return bins


def deciles(p, order=None, n_bins=N_BINS) -> np.ndarray:
    """Return the decile of each row, decile 1 holding the highest scores."""
    return n_bins - equal_frequency_bins(p, order, n_bins)


def ece(y, p, order=None, n_bins=N_BINS) -> float:
    """Return the sum over equal-frequency bins of (n_b / N) * |mean p - mean y| in the bin."""
    labels, scores = _arrays(y, p)
    _require_probabilities(scores)
    bins = equal_frequency_bins(scores, order, n_bins)
    total = 0.0
    for b in range(n_bins):
        rows = bins == b
        total += rows.sum() / labels.size * abs(scores[rows].mean() - labels[rows].mean())
    return float(total)


def lift_and_gain(y, p, order=None, n_bins=N_BINS) -> dict:
    """Return, per decile from decile 1, the lift (decile default rate / overall default rate) and the cumulative gain
    (share of all defaults in deciles 1 to d)."""
    labels, scores = _arrays(y, p)
    _, n_positive = _class_sizes(labels)
    decile = deciles(scores, order, n_bins)
    overall = labels.mean()
    lift, gain, found = [], [], 0
    for d in range(1, n_bins + 1):
        rows = decile == d
        lift.append(float(labels[rows].mean() / overall))
        found += int(labels[rows].sum())
        gain.append(found / n_positive)
    return {"lift": lift, "cumulative_gain": gain}


def pr_auc(y, p) -> float:
    """Return the average precision: the sum over distinct scores of the recall step times the precision there."""
    labels, scores = _arrays(y, p)
    _, n_positive = _class_sizes(labels)
    tp, fp = _roc_counts(labels, scores)
    precision = tp / (tp + fp)
    recall = tp / n_positive
    return float(np.sum((recall - np.r_[0.0, recall[:-1]]) * precision))


def _area_between(fpr, tpr, lower, upper) -> float:
    """Return the area under the piecewise-linear ROC curve between the false positive rates ``lower`` and ``upper``."""
    x0, x1, y0, y1 = fpr[:-1], fpr[1:], tpr[:-1], tpr[1:]
    moving = x1 > x0
    x0, x1, y0, y1 = x0[moving], x1[moving], y0[moving], y1[moving]
    a = np.maximum(x0, lower)
    b = np.minimum(x1, upper)
    inside = b > a
    x0, x1, y0, y1, a, b = x0[inside], x1[inside], y0[inside], y1[inside], a[inside], b[inside]
    slope = (y1 - y0) / (x1 - x0)
    ya = y0 + slope * (a - x0)
    yb = y0 + slope * (b - x0)
    return float(np.sum((b - a) * (ya + yb) / 2.0))


def partial_gini(y, p, axis, lower, upper, normalisation=NORMALISE_RANGE) -> float:
    """Return the Gini of the ROC curve restricted to [``lower``, ``upper``] on ``axis``.

    ``predicted_pd``: the Gini of the rows whose p lies in the range, or ``NotAvailable`` when those rows hold one class
    or none. ``false_positive_rate``: from the area A under the
    curve over the range and the area D under the diagonal there, 2 * (A - D) with ``none``, or (A - D) divided by its
    largest value with ``range``; over [0, 1] both give the Gini.
    """
    if axis not in AXES:
        raise ValueError(f"axis must be one of {AXES}, got {axis!r}")
    if not 0.0 <= lower < upper <= 1.0:
        raise ValueError("the range must satisfy 0 <= lower < upper <= 1")
    labels, scores = _arrays(y, p)
    if axis == AXIS_PREDICTED_PD:
        rows = (scores >= lower) & (scores <= upper)
        if labels[rows].sum() in (0, rows.sum()):
            return NotAvailable(ONE_CLASS_IN_RANGE)
        return gini(labels[rows], scores[rows])
    if normalisation not in NORMALISATIONS:
        raise ValueError(f"normalisation must be one of {NORMALISATIONS}, got {normalisation!r}")
    fpr, tpr = roc_points(labels, scores)
    area = _area_between(fpr, tpr, lower, upper)
    diagonal = (upper ** 2 - lower ** 2) / 2.0
    if normalisation == NORMALISE_NONE:
        return float(2.0 * (area - diagonal))
    return float((area - diagonal) / ((upper - lower) - diagonal))


def _upper_hull(fpr, tpr) -> tuple:
    hull = []
    for point in sorted(set(zip(fpr.tolist(), tpr.tolist()))):
        while len(hull) >= 2:
            (ox, oy), (ax, ay) = hull[-2], hull[-1]
            if (ax - ox) * (point[1] - oy) - (ay - oy) * (point[0] - ox) >= 0:
                hull.pop()
            else:
                break
        hull.append(point)
    points = np.asarray(hull, dtype=np.float64)
    return points[:, 0], points[:, 1]


def h_measure(y, p, alpha, beta, grid_size=H_MEASURE_GRID) -> float:
    """Return the H-measure with a Beta(``alpha``, ``beta``) weight on the cost c of misclassifying a non-default.

    The loss at c is c * pi0 * FPR + (1 - c) * pi1 * (1 - TPR), minimised over the ROC curve; H = 1 - (expected minimum
    loss) / (expected loss of the better trivial classifier). The expectation is a midpoint sum over ``grid_size``
    values of c; the Beta normalising constant cancels in the ratio.
    """
    if alpha <= 0 or beta <= 0:
        raise ValueError("the Beta parameters must be positive")
    labels, scores = _arrays(y, p)
    n_negative, n_positive = _class_sizes(labels)
    pi0, pi1 = n_negative / labels.size, n_positive / labels.size
    fpr, tpr = roc_points(labels, scores)
    hull_fpr, hull_tpr = _upper_hull(fpr, tpr)
    c = (np.arange(grid_size) + 0.5) / grid_size
    log_weight = (alpha - 1.0) * np.log(c) + (beta - 1.0) * np.log1p(-c)
    weight = np.exp(log_weight - log_weight.max())
    loss = np.empty(grid_size, dtype=np.float64)
    for start in range(0, grid_size, _GRID_CHUNK):
        part = c[start:start + _GRID_CHUNK, None]
        loss[start:start + _GRID_CHUNK] = np.min(
            part * pi0 * hull_fpr[None, :] + (1.0 - part) * pi1 * (1.0 - hull_tpr[None, :]), axis=1)
    worst = np.minimum(c * pi0, (1.0 - c) * pi1)
    return float(1.0 - np.sum(weight * loss) / np.sum(weight * worst))


def calibration_slope(y, p, settings=SLOPE_FIT, epsilon=LOG_LOSS_EPSILON) -> dict:
    """Return the slope of the joint logistic fit of y on logit(p), with whether the fit converged."""
    labels, scores = _arrays(y, p)
    _require_probabilities(scores)
    _class_sizes(labels)
    x = _logit(scores, epsilon).reshape(-1, 1)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", ConvergenceWarning)
        fit = LogisticRegression(fit_intercept=True, **settings).fit(x, labels)
    converged = not any(issubclass(item.category, ConvergenceWarning) for item in caught)
    return {"slope": float(fit.coef_[0, 0]), "converged": converged}


def calibration_intercept(y, p, tolerance=OFFSET_TOLERANCE, max_steps=OFFSET_MAX_STEPS,
                          epsilon=LOG_LOSS_EPSILON) -> dict:
    """Return the intercept b of the logistic fit of y with logit(p) as an offset (slope fixed at 1).

    b solves sum(y - sigmoid(b + logit p)) = 0, a decreasing function of b, found by bracketing and bisection to
    ``tolerance``; ``converged`` is False when ``max_steps`` do not reach it.
    """
    labels, scores = _arrays(y, p)
    _require_probabilities(scores)
    _class_sizes(labels)
    x = _logit(scores, epsilon)

    def score(b):
        return float(np.sum(labels - _sigmoid(b + x)))

    lower, upper, steps = -1.0, 1.0, 0
    while score(lower) < 0.0 and steps < max_steps:
        lower, steps = lower * 2.0, steps + 1
    while score(upper) > 0.0 and steps < max_steps:
        upper, steps = upper * 2.0, steps + 1
    while upper - lower > tolerance and steps < max_steps:
        middle = (lower + upper) / 2.0
        if score(middle) > 0.0:
            lower = middle
        else:
            upper = middle
        steps += 1
    converged = upper - lower <= tolerance and score(lower) >= 0.0 >= score(upper)
    return {"intercept": float((lower + upper) / 2.0), "converged": bool(converged)}
