"""Group fairness measures of the calibrated out-of-fold probability across the categories of the gender column.

Every function takes values passed in and reads no file. The scorecard grade and the simulated limit come from the
committed functions of ``src.scoring`` with the constants given by the caller. Each primary measure is split into
cells for the one pair 'F' against 'M'; each cell gets exactly one class from a percentile bootstrap that resamples
rows within group and within label. A category other than the pair is reported and never classed.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from src.scoring import grades as grading
from src.scoring import limit as limiting
from src.scoring import score as scoring

from . import evaluation_metrics as em

COMPARED, REFERENCE, OTHER = "F", "M", "XNA"
CATEGORIES = (COMPARED, REFERENCE, OTHER)
PAIR = (COMPARED, REFERENCE)

NO_FINDING = "no finding"
FINDING = "finding"
INCONCLUSIVE = "inconclusive"
EXCLUDES_ZERO = "interval only: excludes zero"
INCLUDES_ZERO = "interval only: includes zero"
CLASSES = (NO_FINDING, FINDING, INCONCLUSIVE, EXCLUDES_ZERO, INCLUDES_ZERO)

AUC_GAP = "auc_gap"
CITL_GAP = "calibration_in_the_large_gap"
SLOPE_GAP = "calibration_slope_gap"
BAND_RATIO = "band_assignment_ratio"
BAND_BAD_RATE_GAP = "within_band_bad_rate_gap"
WHOLE_GROUP_MEASURES = (AUC_GAP, CITL_GAP, SLOPE_GAP)
BOUNDED_MEASURES = (BAND_RATIO,)

NOT_AVAILABLE = "not available"
BELOW_FLOOR = "below the display floor"
CHECK_IDS = ("i1", "i2", "i3", "i4", "i5", "i6")

# Minimum cell size, ratio bound, bootstrap and binning settings of the audit; the run record restates them.
MIN_ROWS = 100
MIN_POSITIVES = 30
RATIO_BOUND = (0.8, 1.25)
REPLICATES = 2000
LEVEL = 0.95
ECE_BINS = 10


class AuditRefused(Exception):
    """The audit is refused; only reason codes are carried, never a value."""

    def __init__(self, reasons):
        super().__init__(", ".join(reasons))
        self.reasons = list(reasons)


@dataclass(frozen=True)
class Settings:
    """Cell minimums, display floor, ratio bound and bootstrap settings."""

    min_rows: int
    min_positives: int
    floor_rows: int
    floor_positives: int
    bound: tuple
    replicates: int
    level: float
    ece_bins: int
    seed: int
    n_folds: int


@dataclass(frozen=True)
class Scoring:
    """The score formula, cut points and limit parameters passed to ``src.scoring``."""

    pdo: float
    anchor_score: float
    anchor_odds: float
    cut_points: tuple
    caps: tuple
    multiples: tuple
    no_limit_grades: tuple
    unit: float
    missing_income_rule: str
    missing_income_amount: object = None


@dataclass(frozen=True)
class Inputs:
    """The columns of the three inputs, as arrays in their file order."""

    row_position: object
    fold: object
    label: object
    probability: object
    ids: object
    target: object
    income: object
    gender_ids: object
    gender_codes: object


def check_settings(settings) -> Settings:
    """Return ``settings``; a floor above a minimum, a bound that excludes 1 or a malformed count refuses."""
    s = settings
    counts = (s.min_rows, s.min_positives, s.floor_rows, s.floor_positives, s.replicates, s.ece_bins, s.n_folds)
    if any(isinstance(v, bool) or not isinstance(v, (int, np.integer)) or v < 1 for v in counts):
        raise AuditRefused(["settings-count-malformed"])
    if s.floor_rows > s.min_rows or s.floor_positives > s.min_positives:
        raise AuditRefused(["display-floor-above-the-minimum"])
    low, high = s.bound
    if not (0.0 < low < 1.0 < high and math.isfinite(high)):
        raise AuditRefused(["ratio-bound-malformed"])
    if not 0.0 < s.level < 1.0:
        raise AuditRefused(["interval-level-malformed"])
    return s


def settings_from(config) -> Settings:
    """Return the audit settings with the seed and the fold count of the configuration; the floor equals the minimum."""
    return check_settings(Settings(min_rows=MIN_ROWS, min_positives=MIN_POSITIVES, floor_rows=MIN_ROWS,
                                   floor_positives=MIN_POSITIVES, bound=RATIO_BOUND, replicates=REPLICATES,
                                   level=LEVEL, ece_bins=ECE_BINS, seed=config.SEED, n_folds=config.N_FOLDS))


def scoring_from(config) -> Scoring:
    """Return the scoring values of the configuration; a merged grade map or grade counts that differ refuse."""
    if config.SCORE_MERGED_GRADE_MAP is not None:
        raise AuditRefused(["merged-grade-map-not-supported"])
    cuts = grading.check_cut_points(config.SCORE_CUT_POINTS)
    if not len(cuts) + 1 == config.GRADE_COUNT == len(config.LIMIT_CAPS) == len(config.LIMIT_MULTIPLES):
        raise AuditRefused(["grade-count-differs"])
    return Scoring(pdo=config.SCORE_PDO, anchor_score=config.SCORE_ANCHOR_SCORE, anchor_odds=config.SCORE_ANCHOR_ODDS,
                   cut_points=cuts, caps=tuple(config.LIMIT_CAPS), multiples=tuple(config.LIMIT_MULTIPLES),
                   no_limit_grades=tuple(config.LIMIT_NO_LIMIT_GRADES), unit=config.LIMIT_UNIT,
                   missing_income_rule=config.LIMIT_MISSING_INCOME,
                   missing_income_amount=config.LIMIT_MISSING_INCOME_AMOUNT)


def check_inputs(inputs, n_folds) -> list:
    """Return the integrity checks as (id, passed) in order, stopping at the first that fails."""
    position = np.asarray(inputs.row_position)
    label = np.asarray(inputs.label)
    probability = np.asarray(inputs.probability, dtype=np.float64)
    fold = np.asarray(inputs.fold)
    ids = np.asarray(inputs.ids)
    gender_ids = np.asarray(inputs.gender_ids)
    n = position.size
    sizes = {a.size for a in (position, label, probability, fold)}
    sizes |= {ids.size, np.asarray(inputs.target).size, np.asarray(inputs.income).size, gender_ids.size,
              np.asarray(inputs.gender_codes).size}
    tests = (
        ("i1", lambda: sizes == {n} and n > 0),
        ("i2", lambda: np.array_equal(np.sort(position), np.arange(n))),
        ("i3", lambda: np.unique(ids).size == n and np.unique(gender_ids).size == n
         and np.array_equal(np.sort(ids), np.sort(gender_ids))),
        ("i4", lambda: np.array_equal(label[np.argsort(position, kind="stable")], np.asarray(inputs.target))),
        ("i5", lambda: set(np.asarray(inputs.gender_codes).tolist()) <= set(CATEGORIES)),
        ("i6", lambda: bool(np.isfinite(probability).all() and ((probability > 0.0) & (probability < 1.0)).all()
                            and np.isin(label, (0, 1)).all() and np.unique(fold).size == n_folds)),
    )
    results = []
    for check, test in tests:
        passed = bool(test())
        results.append((check, passed))
        if not passed:
            break
    return results


def join_inputs(inputs, n_folds) -> dict:
    """Return the rows in ``row_position`` order with their group; any failed check refuses, nothing is filtered."""
    checks = check_inputs(inputs, n_folds)
    failed = [check for check, passed in checks if not passed]
    if failed:
        raise AuditRefused([f"integrity-{failed[0]}-failed"])
    order = np.argsort(np.asarray(inputs.row_position), kind="stable")
    ids = np.asarray(inputs.ids)
    gender_ids = np.asarray(inputs.gender_ids)
    by_id = np.argsort(gender_ids, kind="stable")
    codes = np.asarray(inputs.gender_codes)[by_id][np.searchsorted(gender_ids[by_id], ids)]
    return {"row_position": np.asarray(inputs.row_position)[order], "fold": np.asarray(inputs.fold)[order],
            "label": np.asarray(inputs.label).astype(np.int64)[order],
            "probability": np.asarray(inputs.probability, dtype=np.float64)[order],
            "income": np.asarray(inputs.income, dtype=np.float64), "group": codes.astype(str),
            "checks": checks}


def grades_of(probability, scoring_values) -> np.ndarray:
    """Return the grade index of each probability from its unrounded, unclipped score (G1 the worst)."""
    s = scoring_values
    values = scoring.score_from_pd(probability, pdo=s.pdo, anchor_score=s.anchor_score, anchor_odds=s.anchor_odds)
    return grading.assign_grades(values, cut_points=s.cut_points)


def limits_of(grade, income, scoring_values) -> np.ndarray:
    """Return the simulated limit of each row from its grade and income."""
    s = scoring_values
    return limiting.limits(grade, income, caps=list(s.caps), multiples=list(s.multiples),
                           no_limit_grades=list(s.no_limit_grades), unit=s.unit,
                           missing_income_rule=s.missing_income_rule,
                           missing_income_amount=s.missing_income_amount)["limits"]


def _available(function, *arguments):
    try:
        value = function(*arguments)
    except ValueError:
        return NOT_AVAILABLE
    return value


def _slope(y, p):
    fit = em.calibration_slope(y, p)
    return fit["slope"] if fit["converged"] else NOT_AVAILABLE


def _intercept(y, p):
    fit = em.calibration_intercept(y, p)
    return fit["intercept"] if fit["converged"] else NOT_AVAILABLE


def _mean(values):
    return float(np.mean(values)) if np.size(values) else NOT_AVAILABLE


def primary_points(y, p, grade, n_bands) -> dict:
    """Return the per-group values behind the primary cells: AUC, calibration in the large, slope, the share at or
    better than each boundary and the bad rate inside each band."""
    y, p, grade = np.asarray(y), np.asarray(p, dtype=np.float64), np.asarray(grade)
    bands = [y[grade == band] for band in range(1, n_bands + 1)]
    return {
        AUC_GAP: _available(em.auc, y, p),
        CITL_GAP: float(p.mean() - y.mean()) if y.size else NOT_AVAILABLE,
        SLOPE_GAP: _available(_slope, y, p),
        BAND_RATIO: [_mean(grade >= boundary + 1) for boundary in range(1, n_bands)],
        BAND_BAD_RATE_GAP: [float(rows.mean()) if rows.size and rows.sum() > 0 else NOT_AVAILABLE for rows in bands],
    }


def _gap(compared, reference):
    if NOT_AVAILABLE in (compared, reference):
        return NOT_AVAILABLE
    return float(compared - reference)


def _ratio(compared, reference):
    if NOT_AVAILABLE in (compared, reference) or reference == 0.0:
        return NOT_AVAILABLE
    return float(compared / reference)


def pair_values(points) -> dict:
    """Return the value of every cell, keyed (measure, index), from the primary points of 'F' and 'M'."""
    f, m = points[COMPARED], points[REFERENCE]
    values = {(measure, None): _gap(f[measure], m[measure]) for measure in WHOLE_GROUP_MEASURES}
    for index, (a, b) in enumerate(zip(f[BAND_RATIO], m[BAND_RATIO]), start=1):
        values[(BAND_RATIO, index)] = _ratio(a, b)
    for index, (a, b) in enumerate(zip(f[BAND_BAD_RATE_GAP], m[BAND_BAD_RATE_GAP]), start=1):
        values[(BAND_BAD_RATE_GAP, index)] = _gap(a, b)
    return values


def classify_ratio(point, interval, *, below_minimum, degenerate, bound) -> str:
    """Return the class of a bounded ratio cell by the four cases, checked in order."""
    if below_minimum or degenerate or point == NOT_AVAILABLE or interval is None:
        return INCONCLUSIVE
    low, high = interval
    if bound[0] <= low and high <= bound[1]:
        return NO_FINDING
    if (low > 1.0 or high < 1.0) and not bound[0] <= point <= bound[1]:
        return FINDING
    return INCONCLUSIVE


def classify_difference(interval, *, below_minimum, degenerate) -> str:
    """Return the class of an unbounded difference cell by the three cases, checked in order."""
    if below_minimum or degenerate or interval is None:
        return INCONCLUSIVE
    low, high = interval
    return EXCLUDES_ZERO if low > 0.0 or high < 0.0 else INCLUDES_ZERO


def beyond_bound_not_distinguishable(cell_class, point, bound) -> bool:
    """Return whether an inconclusive ratio has its point estimate outside the bound."""
    return cell_class == INCONCLUSIVE and point != NOT_AVAILABLE and not bound[0] <= point <= bound[1]


def cell_label(measure, index) -> str:
    """Return the words that name a cell in the result and in the report."""
    names = {AUC_GAP: "AUC gap", CITL_GAP: "calibration in the large gap", SLOPE_GAP: "calibration slope gap"}
    if measure in names:
        return names[measure]
    if measure == BAND_RATIO:
        return f"band assignment ratio at boundary {index}"
    return f"within-band bad-rate gap in band {index}"


def group_floor_label(group) -> str:
    """Return the words that name a group under the display floor."""
    return f"group {group} is {BELOW_FLOOR}"


def direction(measure, point) -> str:
    """Return the direction of a cell value in neutral words."""
    if point == NOT_AVAILABLE:
        return NOT_AVAILABLE
    neutral = 1.0 if measure in BOUNDED_MEASURES else 0.0
    if point > neutral:
        return "F higher than M"
    if point < neutral:
        return "F lower than M"
    return "F equal to M"


def _counts(y, mask):
    return int(mask.sum()), int(y[mask].sum())


def _below(counts, rows, positives) -> bool:
    return counts[0] < rows or counts[1] < positives


def _cell_counts(measure, index, y, group, grade):
    found = {}
    for g in PAIR:
        mask = group == g
        if measure == BAND_BAD_RATE_GAP:
            mask = mask & (grade == index)
        found[g] = _counts(y, mask)
    return found


def bootstrap(y, p, grade, group, n_bands, settings) -> dict:
    """Return the replicate values of every cell; rows are resampled within group and within label.

    A replicate value that cannot be computed is NaN and counted as degenerate, never dropped.
    """
    rng = np.random.default_rng(settings.seed)
    strata = {g: [np.flatnonzero((group == g) & (y == label)) for label in (1, 0)] for g in PAIR}
    replicates = {}
    for _ in range(settings.replicates):
        points = {}
        for g in PAIR:
            rows = np.concatenate([rng.choice(part, size=part.size, replace=True) if part.size else part
                                   for part in strata[g]])
            points[g] = primary_points(y[rows], p[rows], grade[rows], n_bands)
        for key, value in pair_values(points).items():
            replicates.setdefault(key, []).append(np.nan if value == NOT_AVAILABLE else value)
    return {key: np.asarray(values, dtype=np.float64) for key, values in replicates.items()}


def interval_of(values, level):
    """Return the percentile interval of the computable replicate values, or None when there is none."""
    kept = values[np.isfinite(values)]
    if kept.size == 0:
        return None
    tail = 100.0 * (1.0 - level) / 2.0
    low, high = np.percentile(kept, (tail, 100.0 - tail), method="linear")
    return [float(low), float(high)]


def _descriptive(y, p, order, grade, n_bands, limit_values, ece_bins) -> dict:
    declined = [grade <= boundary for boundary in range(1, n_bands)]
    good, bad = y == 0, y == 1
    return {
        "observed_bad_rate": _mean(y), "mean_probability": _mean(p),
        "auc": _available(em.auc, y, p), "ks": _available(em.ks, y, p), "brier": _available(em.brier, y, p),
        "ece": _available(em.ece, y, p, order, ece_bins), "calibration_slope": _available(_slope, y, p),
        "calibration_intercept": _available(_intercept, y, p),
        "share_at_or_better_than_boundary": [_mean(~rows) for rows in declined],
        "bad_rate_in_band": [_mean(y[grade == band]) if (grade == band).any() else NOT_AVAILABLE
                             for band in range(1, n_bands + 1)],
        "false_decline_rate_at_boundary": [_mean(rows[good]) for rows in declined],
        "false_accept_rate_at_boundary": [_mean(~rows[bad]) for rows in declined],
        "limit_mean": _mean(limit_values[np.isfinite(limit_values)]),
        "limit_median": (float(np.median(limit_values[np.isfinite(limit_values)]))
                         if np.isfinite(limit_values).any() else NOT_AVAILABLE),
        "limit_share_with_no_limit": _mean(limit_values == 0.0),
        "limit_share_excluded": _mean(~np.isfinite(limit_values)),
    }


def _group_record(g, y, p, order, grade, group, n_bands, limit_values, total, settings) -> dict:
    mask = group == g
    rows, positives = _counts(y, mask)
    below = _below((rows, positives), settings.floor_rows, settings.floor_positives)
    record = {"rows": rows, "positives": positives, "share_of_development_rows": rows / total,
              "below_display_floor": below}
    band_rows = []
    for band in range(1, n_bands + 1):
        inside = _counts(y, mask & (grade == band))
        band_rows.append({"band": band, "rows": inside[0], "positives": inside[1],
                          "share_of_development_rows": inside[0] / total,
                          "below_display_floor": _below(inside, settings.floor_rows, settings.floor_positives)})
    record["bands"] = band_rows
    if below:
        record["measures"] = BELOW_FLOOR
        return record
    measures = _descriptive(y[mask], p[mask], order[mask], grade[mask], n_bands, limit_values[mask],
                            settings.ece_bins)
    for band in band_rows:
        if band["below_display_floor"]:
            measures["bad_rate_in_band"][band["band"] - 1] = BELOW_FLOOR
    record["measures"] = measures
    return record


def _cells(values, replicates, y, group, grade, settings) -> list:
    cells = []
    for (measure, index), point in values.items():
        counts = _cell_counts(measure, index, y, group, grade)
        if measure in WHOLE_GROUP_MEASURES or measure == BAND_RATIO:
            counts = {g: _counts(y, group == g) for g in PAIR}
        below_minimum = any(_below(c, settings.min_rows, settings.min_positives) for c in counts.values())
        below_floor = any(_below(c, settings.floor_rows, settings.floor_positives) for c in counts.values())
        replicate = replicates[(measure, index)]
        degenerate = int(np.count_nonzero(~np.isfinite(replicate)))
        interval = interval_of(replicate, settings.level)
        if measure in BOUNDED_MEASURES:
            cell_class = classify_ratio(point, interval, below_minimum=below_minimum,
                                        degenerate=degenerate > 0 or point == NOT_AVAILABLE, bound=settings.bound)
            beyond = beyond_bound_not_distinguishable(cell_class, point, settings.bound)
        else:
            cell_class = classify_difference(interval, below_minimum=below_minimum,
                                             degenerate=degenerate > 0 or point == NOT_AVAILABLE)
            beyond = False
        cell = {"measure": measure, "index": index, "label": cell_label(measure, index), "class": cell_class,
                "bounded": measure in BOUNDED_MEASURES, "degenerate_replicates": degenerate,
                "below_minimum": below_minimum, "below_display_floor": below_floor,
                "beyond_bound_not_distinguishable": beyond and not below_floor}
        if not below_floor:
            cell.update({"point": point, "interval": interval, "direction": direction(measure, point)})
        cells.append(cell)
    return cells


def _descriptive_gaps(groups) -> dict:
    f, m = groups[COMPARED]["measures"], groups[REFERENCE]["measures"]
    if BELOW_FLOOR in (f, m):
        return BELOW_FLOOR
    gaps = {}
    for name, value in f.items():
        if isinstance(value, list):
            gaps[name] = [BELOW_FLOOR if BELOW_FLOOR in (a, b) else _gap(a, b) for a, b in zip(value, m[name])]
        else:
            gaps[name] = _gap(value, m[name])
    return gaps


def fold_stability(y, p, grade, group, fold, n_bands, settings) -> dict:
    """Return the point value of every cell in each fold, descriptive only; a fold cell under the minimum is
    not available."""
    table = {}
    for k in np.unique(fold).tolist():
        rows = fold == k
        points = {g: primary_points(y[rows & (group == g)], p[rows & (group == g)], grade[rows & (group == g)],
                                    n_bands) for g in PAIR}
        values = pair_values(points)
        for (measure, index), value in values.items():
            counts = _cell_counts(measure, index, y[rows], group[rows], grade[rows])
            if measure in WHOLE_GROUP_MEASURES or measure == BAND_RATIO:
                counts = {g: _counts(y[rows], group[rows] == g) for g in PAIR}
            if any(_below(c, settings.min_rows, settings.min_positives) for c in counts.values()):
                value = NOT_AVAILABLE
            table.setdefault(cell_label(measure, index), {})[str(k)] = value
    return table


def audit(inputs, *, scoring_values, settings) -> dict:
    """Return the group-level result: the integrity checks, each group with its size share and measures, every cell
    with its class, the descriptive gaps, the fold table and the class counts. No row-level value is returned."""
    settings = check_settings(settings)
    joined = join_inputs(inputs, settings.n_folds)
    y, p, group = joined["label"], joined["probability"], joined["group"]
    order, fold = joined["row_position"], joined["fold"]
    n_bands = len(scoring_values.cut_points) + 1
    grade = grades_of(p, scoring_values)
    limit_values = limits_of(grade, joined["income"], scoring_values)
    total = y.size
    groups = {g: _group_record(g, y, p, order, grade, group, n_bands, limit_values, total, settings)
              for g in CATEGORIES if (group == g).any() or g in PAIR}
    points = {g: primary_points(y[group == g], p[group == g], grade[group == g], n_bands) for g in PAIR}
    values = pair_values(points)
    replicates = bootstrap(y, p, grade, group, n_bands, settings)
    cells = _cells(values, replicates, y, group, grade, settings)
    counts = {name: sum(cell["class"] == name for cell in cells) for name in CLASSES}
    return {"checks": [[check, "pass" if passed else "fail"] for check, passed in joined["checks"]],
            "groups": groups, "pair": list(PAIR), "cells": cells, "cell_count": len(cells), "class_counts": counts,
            "descriptive_gaps": _descriptive_gaps(groups),
            "fold_stability": fold_stability(y, p, grade, group, fold, n_bands, settings),
            "boundaries": len(scoring_values.cut_points), "bands": n_bands}
