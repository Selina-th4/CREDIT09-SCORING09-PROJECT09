"""Simulated scorecard score from the calibrated probability of default, its points, rounding and range rule.

The score is S = Offset - Factor * logit(p) with Factor = PDO / ln 2 and Offset = anchor score - Factor * ln(anchor
odds of good to bad), so a higher score means a lower risk. Every value comes in as a parameter.
"""

from __future__ import annotations

import math

import numpy as np


class ScoringRefused(Exception):
    """A scoring step is refused; only reason codes are carried."""

    def __init__(self, reasons):
        super().__init__(", ".join(reasons))
        self.reasons = list(reasons)


def _number(value, reason) -> float:
    if isinstance(value, (bool, np.bool_)) or not isinstance(value, (int, float, np.integer, np.floating)):
        raise ScoringRefused([reason])
    value = float(value)
    if not math.isfinite(value):
        raise ScoringRefused([reason])
    return value


def _decimals(decimals) -> int:
    if isinstance(decimals, (bool, np.bool_)) or not isinstance(decimals, (int, np.integer)) or decimals < 0:
        raise ScoringRefused(["decimals-malformed"])
    return int(decimals)


def factor(*, pdo) -> float:
    """Return PDO / ln 2; a PDO that is not a positive finite number refuses."""
    pdo = _number(pdo, "pdo-not-positive")
    if not pdo > 0.0:
        raise ScoringRefused(["pdo-not-positive"])
    return pdo / math.log(2.0)


def offset(*, pdo, anchor_score, anchor_odds) -> float:
    """Return anchor score - Factor * ln(anchor odds); anchor odds that are not positive refuse."""
    anchor = _number(anchor_score, "anchor-score-not-finite")
    odds = _number(anchor_odds, "anchor-odds-not-positive")
    if not odds > 0.0:
        raise ScoringRefused(["anchor-odds-not-positive"])
    return anchor - factor(pdo=pdo) * math.log(odds)


def logit(p) -> np.ndarray:
    """Return log(p) - log1p(-p); any probability outside the open interval (0, 1) refuses the whole call."""
    p = np.asarray(p, dtype=np.float64)
    if not ((p > 0.0) & (p < 1.0)).all():
        raise ScoringRefused(["probability-outside-the-open-interval"])
    return np.log(p) - np.log1p(-p)


def score_from_log_odds(log_odds, *, pdo, anchor_score, anchor_odds) -> np.ndarray:
    """Return the unrounded score of each log-odds of default, in double precision."""
    z = np.asarray(log_odds, dtype=np.float64)
    if not np.isfinite(z).all():
        raise ScoringRefused(["log-odds-not-finite"])
    return offset(pdo=pdo, anchor_score=anchor_score, anchor_odds=anchor_odds) - factor(pdo=pdo) * z


def score_from_pd(p, *, pdo, anchor_score, anchor_odds) -> np.ndarray:
    """Return the unrounded score of each probability of default."""
    return score_from_log_odds(logit(p), pdo=pdo, anchor_score=anchor_score, anchor_odds=anchor_odds)


def points(base, parts, *, pdo, anchor_score, anchor_odds) -> tuple:
    """Return (P_0, P_g): Offset - Factor * base and -Factor * part for each contribution to the log-odds.

    A contribution that raises the risk has negative points; before rounding, P_0 plus the points equals the score
    of base plus parts.
    """
    base = np.asarray(base, dtype=np.float64)
    parts = np.asarray(parts, dtype=np.float64)
    if not (np.isfinite(base).all() and np.isfinite(parts).all()):
        raise ScoringRefused(["contribution-not-finite"])
    scale = factor(pdo=pdo)
    return offset(pdo=pdo, anchor_score=anchor_score, anchor_odds=anchor_odds) - scale * base, -scale * parts


def to_units(value, *, decimals) -> int:
    """Return ``value`` rounded by Python ``round`` to ``decimals`` places, as an integer count of 10 ** -decimals."""
    places = _decimals(decimals)
    return int(round(round(_number(value, "shown-value-not-finite"), places) * 10 ** places))


def from_units(units, *, decimals) -> float:
    """Return the shown value of an integer count of units."""
    places = _decimals(decimals)
    return int(units) if places == 0 else int(units) / 10 ** places


def shown_lines(score, base_points, chosen, *, decimals) -> dict:
    """Return the shown lines of one row in integer units of 10 ** -decimals.

    The score, the base and each chosen feature's points are rounded on their own; the "other features" line is the
    shown score minus the shown base minus the shown feature points, so the shown lines sum to the shown score.
    ``chosen`` is the ordered list of (feature, points) of the reason codes.
    """
    places = _decimals(decimals)
    names = [name for name, _ in chosen]
    if len(set(names)) != len(names):
        raise ScoringRefused(["chosen-feature-repeated"])
    score_units = to_units(score, decimals=places)
    base_units = to_units(base_points, decimals=places)
    feature_units = [(name, to_units(value, decimals=places)) for name, value in chosen]
    other_units = score_units - base_units - sum(units for _, units in feature_units)
    return {"decimals": places, "score": score_units, "base": base_units, "features": feature_units,
            "other": other_units}


def _score_range(score_low, score_high) -> tuple:
    low = _number(score_low, "score-range-malformed")
    high = _number(score_high, "score-range-malformed")
    if not low < high:
        raise ScoringRefused(["score-range-malformed"])
    return low, high


def clip(score, *, score_low, score_high) -> tuple:
    """Return the score clipped to [score_low, score_high] and the flag of the rows that were clipped."""
    low, high = _score_range(score_low, score_high)
    values = np.asarray(score, dtype=np.float64)
    if not np.isfinite(values).all():
        raise ScoringRefused(["score-not-finite"])
    return np.clip(values, low, high), (values < low) | (values > high)


def distribution(scores, *, score_low, score_high) -> dict:
    """Return the quartiles, IQR, achieved minimum and maximum of the unclipped scores and the clipped share."""
    low, high = _score_range(score_low, score_high)
    values = np.asarray(scores, dtype=np.float64).ravel()
    if values.size == 0 or not np.isfinite(values).all():
        raise ScoringRefused(["scores-empty-or-not-finite"])
    q1, median, q3 = (float(v) for v in np.percentile(values, (25.0, 50.0, 75.0), method="linear"))
    return {"q1": q1, "median": median, "q3": q3, "iqr": q3 - q1, "minimum": float(values.min()),
            "maximum": float(values.max()), "clipped_share": float(((values < low) | (values > high)).mean())}
