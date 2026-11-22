"""The cell set of the simulated scorecard, its validation, the composite of a set of rows and the export record."""

from __future__ import annotations

import math
from dataclasses import dataclass, fields

import numpy as np

from . import grades as grading
from . import limit as limiting
from . import score as scoring
from .score import ScoringRefused

CELL_OF_FIELD = {
    "pdo": "C-1", "anchor_score": "C-2", "anchor_odds": "C-3", "decimals": "C-4", "score_low": "C-5",
    "score_high": "C-5", "n_grades": "C-6", "quantiles": "C-7", "caps": "C-8", "multiples": "C-9",
    "income_field": "C-10", "no_limit_grades": "C-11", "limit_unit": "C-12", "missing_income_rule": "C-13",
    "missing_income_amount": "C-13", "min_grades": "C-14",
}


@dataclass(frozen=True)
class Cells:
    """The values of cells C-1 to C-14; None means unset."""

    pdo: object = None
    anchor_score: object = None
    anchor_odds: object = None
    decimals: object = None
    score_low: object = None
    score_high: object = None
    n_grades: object = None
    quantiles: object = None
    caps: object = None
    multiples: object = None
    income_field: object = None
    no_limit_grades: object = None
    limit_unit: object = None
    missing_income_rule: object = None
    missing_income_amount: object = None
    min_grades: object = None


def _is_integer(value) -> bool:
    return not isinstance(value, (bool, np.bool_)) and isinstance(value, (int, np.integer))


def _is_real(value) -> bool:
    return (not isinstance(value, (bool, np.bool_)) and isinstance(value, (int, float, np.integer, np.floating))
            and math.isfinite(float(value)))


def _is_sequence(value) -> bool:
    return isinstance(value, (tuple, list))


def _unset(cells) -> list:
    reasons = []
    for item in fields(Cells):
        if item.name == "missing_income_amount":
            continue
        reason = f"cell-{CELL_OF_FIELD[item.name]}-unset"
        if getattr(cells, item.name) is None and reason not in reasons:
            reasons.append(reason)
    return reasons


def validate_cells(cells) -> None:
    """Refuse unless every cell is set and valid; all the reasons found are carried together."""
    if not isinstance(cells, Cells):
        raise ScoringRefused(["cells-malformed"])
    unset = _unset(cells)
    if unset:
        raise ScoringRefused(unset)
    reasons = []
    if not (_is_real(cells.pdo) and cells.pdo > 0):
        reasons.append("pdo-not-positive")
    if not _is_real(cells.anchor_score):
        reasons.append("anchor-score-not-finite")
    if not (_is_real(cells.anchor_odds) and cells.anchor_odds > 0):
        reasons.append("anchor-odds-not-positive")
    if not (_is_integer(cells.decimals) and cells.decimals >= 0):
        reasons.append("decimals-malformed")
    if not (_is_real(cells.score_low) and _is_real(cells.score_high) and cells.score_low < cells.score_high):
        reasons.append("score-range-malformed")
    if not isinstance(cells.income_field, str) or not cells.income_field:
        reasons.append("income-field-malformed")
    if not (_is_real(cells.limit_unit) and cells.limit_unit > 0):
        reasons.append("limit-unit-not-positive")
    if cells.missing_income_rule not in limiting.MISSING_INCOME_RULES:
        reasons.append("missing-income-rule-malformed")
    elif cells.missing_income_rule == limiting.FIXED:
        if not (_is_real(cells.missing_income_amount) and cells.missing_income_amount >= 0):
            reasons.append("missing-income-amount-malformed")
    elif cells.missing_income_amount is not None:
        reasons.append("missing-income-amount-without-fixed-rule")
    if not (_is_integer(cells.n_grades) and cells.n_grades >= 2):
        reasons.append("grade-count-malformed")
        raise ScoringRefused(reasons)
    n = int(cells.n_grades)
    q = cells.quantiles
    if not _is_sequence(q) or len(q) != n - 1 or not all(_is_real(value) for value in q):
        reasons.append("quantiles-length-or-type-malformed")
    elif not all(0 < value < 1 for value in q):
        reasons.append("quantiles-outside-the-open-interval")
    elif not all(a < b for a, b in zip(q, q[1:])):
        reasons.append("quantiles-not-increasing")
    if not (_is_integer(cells.min_grades) and 2 <= cells.min_grades <= n):
        reasons.append("minimum-grade-count-malformed")
    for name, values in (("caps", cells.caps), ("multiples", cells.multiples)):
        if not _is_sequence(values) or len(values) != n or not all(_is_real(v) and v >= 0 for v in values):
            reasons.append(f"{name}-malformed")
    names = grading.grade_names(n)
    no_limit = cells.no_limit_grades
    if (not _is_sequence(no_limit) or len(set(no_limit)) != len(no_limit)
            or any(name not in names for name in no_limit)):
        reasons.append("no-limit-grades-malformed")
    if reasons:
        raise ScoringRefused(reasons)


def _limit_parameters(cells, cut_points, old_to_new) -> tuple:
    cuts = grading.check_cut_points(cut_points)
    if old_to_new is None:
        if len(cuts) + 1 != cells.n_grades:
            raise ScoringRefused(["cut-points-differ-from-the-grade-count"])
        return cuts, tuple(cells.caps), tuple(cells.multiples), tuple(cells.no_limit_grades)
    merged = limiting.merged_parameters(old_to_new, caps=list(cells.caps), multiples=list(cells.multiples),
                                        no_limit_grades=list(cells.no_limit_grades))
    if len(cuts) + 1 != len(merged["caps"]):
        raise ScoringRefused(["cut-points-differ-from-the-grade-count"])
    return cuts, merged["caps"], merged["multiples"], merged["no_limit_grades"]


def assess(log_odds, base, chosen, income, *, cells, cut_points, old_to_new=None) -> dict:
    """Return the score, clip flag, shown lines, grade and limit of each row.

    ``log_odds`` is the calibrated log-odds of default of each row, ``base`` its base value in log-odds, ``chosen``
    the ordered (feature, contribution in log-odds) pairs of its reason codes and ``income`` its income. A clipped
    row shows the clipped score and its reason-code points marked approximate, with no "other features" line. The
    grade is assigned on the unclipped score. With ``old_to_new`` the grades are the merged ones.
    """
    validate_cells(cells)
    cuts, caps, multiples, no_limit = _limit_parameters(cells, cut_points, old_to_new)
    formula = {"pdo": cells.pdo, "anchor_score": cells.anchor_score, "anchor_odds": cells.anchor_odds}
    values = scoring.score_from_log_odds(log_odds, **formula).ravel()
    base = np.asarray(base, dtype=np.float64).ravel()
    if base.shape != values.shape or len(chosen) != values.size:
        raise ScoringRefused(["rows-differ-in-length"])
    clipped, flags = scoring.clip(values, score_low=cells.score_low, score_high=cells.score_high)
    base_points, _ = scoring.points(base, np.zeros(0), **formula)
    grade = grading.assign_grades(values, cut_points=cuts)
    limit = limiting.limits(grade, income, caps=list(caps), multiples=list(multiples), no_limit_grades=list(no_limit),
                            unit=cells.limit_unit, missing_income_rule=cells.missing_income_rule,
                            missing_income_amount=cells.missing_income_amount)
    names = grading.grade_names(len(caps))
    rows = []
    for row in range(values.size):
        features = [name for name, _ in chosen[row]]
        _, feature_points = scoring.points(0.0, [part for _, part in chosen[row]], **formula)
        pairs = list(zip(features, (float(v) for v in feature_points)))
        if flags[row]:
            shown = {"decimals": int(cells.decimals), "score": scoring.to_units(clipped[row], decimals=cells.decimals),
                     "base": scoring.to_units(base_points[row], decimals=cells.decimals),
                     "features": [(name, scoring.to_units(v, decimals=cells.decimals)) for name, v in pairs],
                     "other": None, "approximate": True}
        else:
            shown = {**scoring.shown_lines(values[row], base_points[row], pairs, decimals=cells.decimals),
                     "approximate": False}
        rows.append({"score": float(values[row]), "clipped": bool(flags[row]), "shown": shown,
                     "grade": names[grade[row] - 1], "limit": float(limit["limits"][row]),
                     "limit_excluded": bool(limit["excluded"][row])})
    return {"rows": rows}


def score_bands(cells, *, cut_points, merged_map=None) -> dict:
    """Return the export record of the cells and the cut points; it holds no value derived from any row."""
    validate_cells(cells)
    cuts, caps, multiples, no_limit = _limit_parameters(cells, cut_points, merged_map)
    return {
        "simulated": True,
        "score": {"pdo": cells.pdo, "anchor_score": cells.anchor_score, "anchor_odds": cells.anchor_odds,
                  "factor": scoring.factor(pdo=cells.pdo),
                  "offset": scoring.offset(pdo=cells.pdo, anchor_score=cells.anchor_score,
                                           anchor_odds=cells.anchor_odds),
                  "decimals": cells.decimals, "score_low": cells.score_low, "score_high": cells.score_high},
        "grades": {"names": list(grading.grade_names(len(caps))), "cut_points": list(cuts),
                   "merged_map": None if merged_map is None else {str(k): v for k, v in sorted(merged_map.items())}},
        "limit": {"caps": list(caps), "multiples": list(multiples), "no_limit_grades": list(no_limit),
                  "unit": cells.limit_unit, "income_field": cells.income_field,
                  "missing_income_rule": cells.missing_income_rule,
                  "missing_income_amount": cells.missing_income_amount},
    }
