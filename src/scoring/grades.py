"""Risk grades from cut points on the unclipped score, the bad rate by grade and the pre-registered monotone merge.

G1 is the worst grade, the one with the lowest scores. Cut points are computed from scores alone, never from labels.
"""

from __future__ import annotations

import numpy as np

from .score import ScoringRefused


def _count(value, reason, minimum) -> int:
    if isinstance(value, (bool, np.bool_)) or not isinstance(value, (int, np.integer)) or value < minimum:
        raise ScoringRefused([reason])
    return int(value)


def _scores(scores) -> np.ndarray:
    values = np.asarray(scores, dtype=np.float64).ravel()
    if values.size == 0 or not np.isfinite(values).all():
        raise ScoringRefused(["scores-empty-or-not-finite"])
    return values


def _quantiles(quantiles) -> np.ndarray:
    try:
        q = np.asarray(quantiles, dtype=np.float64).ravel()
    except (TypeError, ValueError):
        raise ScoringRefused(["quantiles-malformed"]) from None
    if q.size == 0 or not np.isfinite(q).all() or not ((q > 0.0) & (q < 1.0)).all():
        raise ScoringRefused(["quantiles-outside-the-open-interval"])
    if not (np.diff(q) > 0.0).all():
        raise ScoringRefused(["quantiles-not-increasing"])
    return q


def check_cut_points(cut_points) -> tuple:
    """Return the cut points as floats; empty, non-finite, equal or decreasing cut points refuse."""
    try:
        c = np.asarray(cut_points, dtype=np.float64).ravel()
    except (TypeError, ValueError):
        raise ScoringRefused(["cut-points-malformed"]) from None
    if c.size == 0 or not np.isfinite(c).all():
        raise ScoringRefused(["cut-points-malformed"])
    if not (np.diff(c) > 0.0).all():
        raise ScoringRefused(["cut-points-equal-or-decreasing"])
    return tuple(float(v) for v in c)


def grade_names(n_grades) -> tuple:
    """Return ("G1", ..., "G<n_grades>"); fewer than two grades refuse."""
    n = _count(n_grades, "grade-count-malformed", 2)
    return tuple(f"G{index}" for index in range(1, n + 1))


def cut_points(scores, *, quantiles) -> tuple:
    """Return the quantiles of the unrounded scores by linear interpolation; two equal cut points refuse."""
    cuts = np.quantile(_scores(scores), _quantiles(quantiles), method="linear")
    if not (np.diff(cuts) > 0.0).all():
        raise ScoringRefused(["cut-points-equal"])
    return tuple(float(v) for v in cuts)


def assign_grades(scores, *, cut_points) -> np.ndarray:
    """Return the grade index of each score: 1 below the first cut point, i for c_(i-1) <= S < c_i, last above."""
    cuts = np.asarray(check_cut_points(cut_points), dtype=np.float64)
    return np.searchsorted(cuts, _scores(scores), side="right").astype(np.int64) + 1


def boundaries(scores, *, quantiles) -> tuple:
    """Return the cut points of ``scores``; a grade that holds no score refuses."""
    cuts = cut_points(scores, quantiles=quantiles)
    counts = np.bincount(assign_grades(scores, cut_points=cuts), minlength=len(cuts) + 2)[1:]
    if (counts == 0).any():
        raise ScoringRefused(["grade-without-row"])
    return cuts


def _grades(grades, n_grades) -> np.ndarray:
    g = np.asarray(grades)
    if g.ndim != 1 or g.size == 0 or not np.issubdtype(g.dtype, np.integer) or (g < 1).any() or (g > n_grades).any():
        raise ScoringRefused(["grades-malformed"])
    return g.astype(np.int64)


def _labels(labels, size) -> np.ndarray:
    y = np.asarray(labels)
    if y.shape != (size,) or not np.isin(y, (0, 1)).all():
        raise ScoringRefused(["labels-malformed"])
    return y.astype(np.float64)


def bad_rates(grades, labels, *, n_grades) -> np.ndarray:
    """Return the mean label of each grade; a label outside {0, 1} or a grade without rows refuses."""
    n = _count(n_grades, "grade-count-malformed", 2)
    g = _grades(grades, n)
    y = _labels(labels, g.size)
    counts = np.bincount(g, minlength=n + 1)[1:]
    if (counts == 0).any():
        raise ScoringRefused(["grade-without-row"])
    return np.bincount(g, weights=y, minlength=n + 1)[1:] / counts


def _renumbered(g, groups) -> np.ndarray:
    lookup = np.zeros(sum(len(group) for group in groups) + 1, dtype=np.int64)
    for new, group in enumerate(groups, start=1):
        lookup[group] = new
    return lookup[g]


def monotone_merge(grades, labels, *, cut_points, min_grades) -> dict:
    """Merge adjacent grades until the bad rate strictly decreases from G1 to the last grade.

    While a pair (G_i, G_(i+1)) has bad rate of G_(i+1) >= bad rate of G_i, the first such pair from G1 is merged and
    its cut point removed; the grades are then numbered again from G1. Fewer remaining grades than ``min_grades``
    refuses. Returns the remaining cut points, the number of merges, the map old grade to new grade and the bad rates.
    """
    cuts = check_cut_points(cut_points)
    n = len(cuts) + 1
    minimum = _count(min_grades, "minimum-grade-count-malformed", 2)
    if minimum > n:
        raise ScoringRefused(["minimum-grade-count-malformed"])
    g = _grades(grades, n)
    groups = [[index] for index in range(1, n + 1)]
    merges = 0
    while True:
        rates = bad_rates(_renumbered(g, groups), labels, n_grades=len(groups))
        pair = next((i for i in range(len(groups) - 1) if rates[i + 1] >= rates[i]), None)
        if pair is None:
            break
        groups[pair:pair + 2] = [groups[pair] + groups[pair + 1]]
        merges += 1
        if len(groups) < minimum:
            raise ScoringRefused(["fewer-grades-than-the-minimum"])
    old_to_new = {old: new for new, group in enumerate(groups, start=1) for old in group}
    remaining = tuple(cuts[group[-1] - 1] for group in groups[:-1])
    return {"cut_points": remaining, "merges": merges, "old_to_new": old_to_new,
            "bad_rates": tuple(float(rate) for rate in rates)}


def gate_line(merges) -> str:
    """Return the line of the monotone gate: ``PASS without merge`` or ``PASS after k merges``."""
    k = _count(merges, "merge-count-malformed", 0)
    return "PASS without merge" if k == 0 else f"PASS after {k} merges"


def lift(bad_rates, overall_bad_rate) -> np.ndarray:
    """Return the bad rate of each grade divided by the overall bad rate."""
    overall = np.float64(overall_bad_rate)
    if not (np.isfinite(overall) and overall > 0.0):
        raise ScoringRefused(["overall-bad-rate-not-positive"])
    rates = np.asarray(bad_rates, dtype=np.float64)
    if not np.isfinite(rates).all():
        raise ScoringRefused(["bad-rates-not-finite"])
    return rates / overall


def shares(grades, *, n_grades) -> np.ndarray:
    """Return the share of rows in each grade."""
    n = _count(n_grades, "grade-count-malformed", 2)
    g = _grades(grades, n)
    return np.bincount(g, minlength=n + 1)[1:] / g.size
