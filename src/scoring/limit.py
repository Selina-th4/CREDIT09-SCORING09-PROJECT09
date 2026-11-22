"""Simulated credit limit by risk grade: a cap and an income multiple per grade, floored exactly to a unit.

The floor runs on ``fractions.Fraction`` values built from the binary inputs, so no floating division decides it.
"""

from __future__ import annotations

import math
from fractions import Fraction

import numpy as np

from .grades import grade_names
from .score import ScoringRefused

ZERO, FIXED, EXCLUDE = "zero", "fixed", "exclude"
MISSING_INCOME_RULES = (ZERO, FIXED, EXCLUDE)
EXCLUDED_REASON = "income-missing-or-not-positive"


def _real(value, reason) -> float:
    if isinstance(value, (bool, np.bool_)) or not isinstance(value, (int, float, np.integer, np.floating)):
        raise ScoringRefused([reason])
    value = float(value)
    if not math.isfinite(value):
        raise ScoringRefused([reason])
    return value


def _per_grade(values, reason) -> tuple:
    if isinstance(values, (str, bytes)) or not isinstance(values, (tuple, list)):
        raise ScoringRefused([reason])
    numbers = tuple(_real(value, reason) for value in values)
    if len(numbers) < 2 or any(number < 0.0 for number in numbers):
        raise ScoringRefused([reason])
    return numbers


def _grade_indices(names, n_grades) -> set:
    if isinstance(names, (str, bytes)) or not isinstance(names, (tuple, list)):
        raise ScoringRefused(["no-limit-grades-malformed"])
    known = grade_names(n_grades)
    if len(set(names)) != len(names) or any(name not in known for name in names):
        raise ScoringRefused(["no-limit-grades-malformed"])
    return {known.index(name) + 1 for name in names}


def _grades(grades, n_grades) -> np.ndarray:
    g = np.asarray(grades)
    if g.ndim != 1 or not np.issubdtype(g.dtype, np.integer) or (g < 1).any() or (g > n_grades).any():
        raise ScoringRefused(["grades-malformed"])
    return g.astype(np.int64)


def floor_to_unit(value, unit) -> Fraction:
    """Return floor(value / unit) * unit computed exactly on the binary values."""
    unit = Fraction(unit)
    return (Fraction(value) // unit) * unit


def limits(grades, income, *, caps, multiples, no_limit_grades, unit, missing_income_rule,
           missing_income_amount=None) -> dict:
    """Return the simulated limit of each row and the flags of the rows excluded for their income.

    A no-limit grade has limit 0. Otherwise the limit is min(cap, multiple * income) of the row's grade, floored to
    ``unit``. A row whose income is missing or not positive follows ``missing_income_rule``: ``zero`` gives 0,
    ``fixed`` gives ``missing_income_amount``, ``exclude`` gives no limit (NaN) and flags the row.
    """
    caps = _per_grade(caps, "caps-malformed")
    multiples = _per_grade(multiples, "multiples-malformed")
    if len(multiples) != len(caps):
        raise ScoringRefused(["per-grade-cells-differ-in-length"])
    n = len(caps)
    no_limit = _grade_indices(no_limit_grades, n)
    step = _real(unit, "limit-unit-not-positive")
    if not step > 0.0:
        raise ScoringRefused(["limit-unit-not-positive"])
    if missing_income_rule not in MISSING_INCOME_RULES:
        raise ScoringRefused(["missing-income-rule-malformed"])
    if missing_income_rule == FIXED:
        amount = _real(missing_income_amount, "missing-income-amount-malformed")
        if amount < 0.0:
            raise ScoringRefused(["missing-income-amount-malformed"])
    elif missing_income_amount is not None:
        raise ScoringRefused(["missing-income-amount-without-fixed-rule"])
    g = _grades(grades, n)
    try:
        values = np.asarray(income, dtype=np.float64)
    except (TypeError, ValueError):
        raise ScoringRefused(["income-malformed"]) from None
    if values.shape != g.shape:
        raise ScoringRefused(["income-differs-from-the-grades"])
    out = np.zeros(g.size, dtype=np.float64)
    excluded = np.zeros(g.size, dtype=bool)
    for row, (grade, value) in enumerate(zip(g, values)):
        if grade in no_limit:
            continue
        if not (math.isfinite(value) and value > 0.0):
            if missing_income_rule == FIXED:
                out[row] = amount
            elif missing_income_rule == EXCLUDE:
                out[row] = np.nan
                excluded[row] = True
            continue
        raw = min(Fraction(caps[grade - 1]), Fraction(multiples[grade - 1]) * Fraction(float(value)))
        out[row] = float(floor_to_unit(raw, step))
    return {"limits": out, "excluded": excluded, "reason": EXCLUDED_REASON}


def merged_parameters(old_to_new, *, caps, multiples, no_limit_grades) -> dict:
    """Return the cap, multiple and no-limit status of each merged grade, taken from its worst old grade."""
    caps = _per_grade(caps, "caps-malformed")
    multiples = _per_grade(multiples, "multiples-malformed")
    if len(multiples) != len(caps):
        raise ScoringRefused(["per-grade-cells-differ-in-length"])
    n = len(caps)
    no_limit = _grade_indices(no_limit_grades, n)
    if not isinstance(old_to_new, dict) or sorted(old_to_new) != list(range(1, n + 1)):
        raise ScoringRefused(["grade-map-malformed"])
    new = [old_to_new[old] for old in range(1, n + 1)]
    if new[0] != 1 or any(b - a not in (0, 1) for a, b in zip(new, new[1:])):
        raise ScoringRefused(["grade-map-malformed"])
    worst = [new.index(index) + 1 for index in range(1, new[-1] + 1)]
    names = grade_names(new[-1])
    return {"caps": tuple(caps[old - 1] for old in worst), "multiples": tuple(multiples[old - 1] for old in worst),
            "no_limit_grades": tuple(names[index] for index, old in enumerate(worst) if old in no_limit)}


def limit_summary(limits_by_row, grades, *, n_grades) -> tuple:
    """Return per grade the share of non-excluded rows with a non-zero limit and the median and IQR of those limits."""
    n = len(grade_names(n_grades))
    g = _grades(grades, n)
    values = np.asarray(limits_by_row, dtype=np.float64)
    if values.shape != g.shape:
        raise ScoringRefused(["limits-differ-from-the-grades"])
    summary = []
    for grade in range(1, n + 1):
        kept = values[(g == grade) & np.isfinite(values)]
        positive = kept[kept > 0.0]
        if positive.size:
            q1, median, q3 = (float(v) for v in np.percentile(positive, (25.0, 50.0, 75.0), method="linear"))
        else:
            q1 = median = q3 = None
        summary.append({"share_non_zero": float((kept > 0.0).mean()) if kept.size else None, "median": median,
                        "iqr": None if median is None else q3 - q1})
    return tuple(summary)
