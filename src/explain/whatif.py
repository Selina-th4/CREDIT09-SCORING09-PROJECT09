"""What-if scenarios on the locked entry: edit checks, the scenario row, evaluation and the difference.

A scenario replaces the values of editable identity predictors in one base row. The base and the scenario pass through
the same calls, ``explain_rows``, ``reason_codes`` and ``assess``, so the score, the grade and the limit come from
``assess`` alone. Every cell, row and entry is a parameter; nothing is read, written or printed. A result is a
simulated model response, not a cause.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
import pandas as pd

from src.explain import reason_codes as reasons
from src.explain import tree_shap
from src.explain.locked_model import ExplanationRefused, is_locked
from src.models.opening import OpeningRefused, predictor_columns
from src.scoring.assessment import ScoringRefused, assess

SCENARIO_MALFORMED = "scenario-malformed"
FIELD_UNKNOWN = "field-unknown"
FIELD_DUPLICATED = "field-duplicated"
FIELD_NOT_A_PREDICTOR = "field-not-a-predictor"
FIELD_NOT_EDITABLE = "field-not-editable"
VALUE_TYPE_MALFORMED = "value-type-malformed"
VALUE_NOT_FINITE = "value-not-finite"
VALUE_NOT_INTEGER = "value-not-integer"
VALUE_SIGN_NOT_ALLOWED = "value-sign-not-allowed"
VALUE_MISSING_NOT_ALLOWED = "value-missing-not-allowed"
VALUE_BELOW_HARD_RANGE = "value-below-hard-range"
VALUE_ABOVE_HARD_RANGE = "value-above-hard-range"
LEVEL_NOT_ALLOWED = "level-not-allowed"
BASE_ROW_MALFORMED = "base-row-malformed"
PREDICTOR_COLUMN_MISSING = "predictor-column-missing"
BASE_ROW_NOT_DEVELOPMENT = "base-row-not-development"
RESIDUAL_ABOVE_TAU = "residual-above-tau"
PRODUCTION_VALUE_NOT_FINITE = "production-value-not-finite"
MODEL_NOT_LOCKED = "model-not-loaded-through-the-locked-loader"
REFUSAL_CODES = (
    SCENARIO_MALFORMED, FIELD_UNKNOWN, FIELD_DUPLICATED, FIELD_NOT_A_PREDICTOR, FIELD_NOT_EDITABLE,
    VALUE_TYPE_MALFORMED, VALUE_NOT_FINITE, VALUE_NOT_INTEGER, VALUE_SIGN_NOT_ALLOWED, VALUE_MISSING_NOT_ALLOWED,
    VALUE_BELOW_HARD_RANGE, VALUE_ABOVE_HARD_RANGE, LEVEL_NOT_ALLOWED, BASE_ROW_MALFORMED, PREDICTOR_COLUMN_MISSING,
    BASE_ROW_NOT_DEVELOPMENT, RESIDUAL_ABOVE_TAU, PRODUCTION_VALUE_NOT_FINITE, MODEL_NOT_LOCKED,
)
OUTSIDE_WARNING_RANGE = "value-outside-warning-range"
BEYOND_MODEL_CLIP = "value-beyond-model-clip"
SCORE_CLIPPED = "score-clipped"
LIMIT_EXCLUDED = "limit-excluded"
NO_CHANGE = "no-change"
CROSS_FIELD_PREFIX = "cross-field-"
BASE, SCENARIO = "base", "scenario"
REFUSED, EVALUATED = "refused", "evaluated"
STATEMENT = "simulated model response, not a cause"
SIGNS = {"positive": lambda value: value > 0.0}
RULE_KEYS = {"integer", "sign"}
CROSS_FIELD_KEYS = {"edited_field", "base_field"}


class WhatifRefused(Exception):
    """A What-if cell set or entry is refused; only reason codes are carried."""

    def __init__(self, reasons_found):
        super().__init__(", ".join(reasons_found))
        self.reasons = list(reasons_found)


@dataclass(frozen=True)
class WhatifCells:
    """The editable fields, their structural rules, levels, hard and warning ranges and the cross-field rules."""

    editable_fields: object = None
    structural_rules: object = None
    allowed_levels: object = None
    hard_ranges: object = None
    warning_ranges: object = None
    cross_field_rules: object = None


def warning_codes(cross_field_rules) -> tuple:
    """Return every warning code in its fixed order, with one cross-field code per rule."""
    cross = tuple(f"{CROSS_FIELD_PREFIX}{name}" for name in cross_field_rules)
    return (OUTSIDE_WARNING_RANGE, BEYOND_MODEL_CLIP, *cross, SCORE_CLIPPED, LIMIT_EXCLUDED, NO_CHANGE)


def _code(code, field=None, side=None) -> dict:
    return {"code": code, "field": field, "side": side}


def _is_real(value) -> bool:
    return (not isinstance(value, (bool, np.bool_)) and isinstance(value, (int, float, np.integer, np.floating))
            and math.isfinite(float(value)))


def _interval(value):
    if not isinstance(value, (tuple, list)) or len(value) != 2 or not all(_is_real(end) for end in value):
        return None
    low, high = float(value[0]), float(value[1])
    return (low, high) if low < high else None


def _rule_ok(rule) -> bool:
    return (isinstance(rule, dict) and set(rule) == RULE_KEYS and isinstance(rule["integer"], bool)
            and rule["sign"] in SIGNS)


def _allowed_by_rule(end, rule) -> bool:
    return (not rule["integer"] or float(end).is_integer()) and SIGNS[rule["sign"]](float(end))


def _columns(preprocessing) -> tuple:
    try:
        columns = predictor_columns(preprocessing)
    except OpeningRefused as refused:
        raise WhatifRefused(refused.reasons) from None
    return columns, set(preprocessing.numeric_predictors)


def _vocabulary(preprocessing, field) -> list:
    vocabularies = getattr(getattr(preprocessing, "normaliser_", None), "vocabularies_", None) or {}
    return list(vocabularies.get(field, ()))


def validate_cells(cells, preprocessing) -> None:
    """Refuse unless every What-if cell is set and valid against the fitted preprocessing; reasons come together."""
    if not isinstance(cells, WhatifCells):
        raise WhatifRefused(["whatif-cells-malformed"])
    columns, numeric = _columns(preprocessing)
    editable = cells.editable_fields
    if (not isinstance(editable, tuple) or not editable or len(set(editable)) != len(editable)
            or any(not isinstance(name, str) or not name for name in editable)):
        raise WhatifRefused(["cell-W-1-malformed"])
    found = []
    if any(name not in columns for name in editable):
        found.append("cell-W-1-field-not-a-predictor")
    numeric_fields = [name for name in editable if name in numeric]
    level_fields = [name for name in editable if name in columns and name not in numeric]
    rules = cells.structural_rules
    rules_ok = (isinstance(rules, dict) and set(rules) == set(numeric_fields)
                and all(_rule_ok(rules[name]) for name in numeric_fields))
    if not rules_ok:
        found.append("cell-W-3-malformed")
    ranges = {}
    for cell, value in (("W-2", cells.hard_ranges), ("W-4", cells.warning_ranges)):
        ok = (isinstance(value, dict) and set(value) == set(numeric_fields)
              and all(_interval(value[name]) is not None for name in numeric_fields))
        if not ok:
            found.append(f"cell-{cell}-malformed")
        else:
            ranges[cell] = {name: _interval(value[name]) for name in numeric_fields}
    if len(ranges) == 2:
        if any(not (ranges["W-2"][name][0] <= ranges["W-4"][name][0] and ranges["W-4"][name][1] <= ranges["W-2"][name][1])
               for name in numeric_fields):
            found.append("cell-W-4-outside-W-2")
        if rules_ok and any(not _allowed_by_rule(end, rules[name]) for cell in ranges for name in numeric_fields
                            for end in ranges[cell][name]):
            found.append("cell-end-not-allowed-by-W-3")
    levels = cells.allowed_levels
    if not (isinstance(levels, dict) and set(levels) == set(level_fields) and all(
            isinstance(levels[name], tuple) and levels[name] and len(set(levels[name])) == len(levels[name])
            and all(isinstance(level, str) and level in _vocabulary(preprocessing, name) for level in levels[name])
            for name in level_fields)):
        found.append("cell-W-5-malformed")
    cross = cells.cross_field_rules
    if not (isinstance(cross, dict) and all(
            isinstance(name, str) and name and isinstance(rule, dict) and set(rule) == CROSS_FIELD_KEYS
            and rule["edited_field"] in numeric_fields and rule["base_field"] in columns
            and rule["base_field"] in numeric for name, rule in cross.items())):
        found.append("cell-W-6-malformed")
    if found:
        raise WhatifRefused(found)


def model_clip_bounds(preprocessing) -> dict:
    """Return the clip bounds of the fitted preprocessing by column; a branch without a clipper has none."""
    bounds = getattr(getattr(preprocessing, "clipper_", None), "bounds_", None)
    return dict(bounds) if isinstance(bounds, dict) else {}


def _pairs(edits):
    if isinstance(edits, (str, bytes, dict)) or not isinstance(edits, (list, tuple)):
        return None
    pairs = []
    for item in edits:
        if not isinstance(item, (list, tuple)) or len(item) != 2 or not isinstance(item[0], str):
            return None
        pairs.append((item[0], item[1]))
    return pairs


def _is_missing(value) -> bool:
    return value is None or (isinstance(value, (float, np.floating)) and math.isnan(float(value)))


def _numeric_code(value, rule, hard):
    # Chain: type, finite, integer, sign, missing, range; a missing value goes straight to the missing step.
    if not _is_missing(value):
        if isinstance(value, (bool, np.bool_)) or not isinstance(value, (int, float, np.integer, np.floating)):
            return VALUE_TYPE_MALFORMED
        number = float(value)
        if not math.isfinite(number):
            return VALUE_NOT_FINITE
        if rule["integer"] and not number.is_integer():
            return VALUE_NOT_INTEGER
        if not SIGNS[rule["sign"]](number):
            return VALUE_SIGN_NOT_ALLOWED
    else:
        return VALUE_MISSING_NOT_ALLOWED
    low, high = hard
    if number < low:
        return VALUE_BELOW_HARD_RANGE
    if number > high:
        return VALUE_ABOVE_HARD_RANGE
    return None


def _level_code(value, levels):
    if _is_missing(value):
        return VALUE_MISSING_NOT_ALLOWED
    if not isinstance(value, str):
        return VALUE_TYPE_MALFORMED
    return None if value in levels else LEVEL_NOT_ALLOWED


def required_columns(preprocessing, cells, income_field=None) -> list:
    """Return the predictor columns, then the income field and the cross-field base fields not among them."""
    columns, _ = _columns(preprocessing)
    extra = [income_field] if income_field is not None else []
    if isinstance(cells.cross_field_rules, dict):
        extra += [rule["base_field"] for rule in cells.cross_field_rules.values()]
    return columns + [name for index, name in enumerate(extra) if name not in columns and name not in extra[:index]]


def _base_codes(base_row, required) -> list:
    if not isinstance(base_row, pd.DataFrame) or len(base_row) != 1:
        return [_code(BASE_ROW_MALFORMED)]
    return [_code(PREDICTOR_COLUMN_MISSING, name) for name in required if name not in base_row.columns]


def _same(base_value, value) -> bool:
    if _is_missing(base_value):
        return False
    if isinstance(value, str) or isinstance(base_value, str):
        return value == base_value
    return float(base_value) == float(value)


def check_scenario(edits, base_row, *, whatif_cells, preprocessing, non_predictors, income_field=None) -> dict:
    """Return the refusals, the input warnings and the accepted edits of a scenario on one base row.

    Refusals come in order: scenario codes, field codes in request order, then base-row codes. Warnings are computed
    only when nothing is refused.
    """
    validate_cells(whatif_cells, preprocessing)
    columns, numeric = _columns(preprocessing)
    pairs = _pairs(edits)
    if pairs is None:
        return {"refusals": [_code(SCENARIO_MALFORMED)], "warnings": [], "edits": {}}
    names = [name for name, _ in pairs]
    refusals = [_code(FIELD_DUPLICATED, name) for index, name in enumerate(names)
                if names.count(name) > 1 and names.index(name) == index]
    editable = whatif_cells.editable_fields
    accepted = {}
    for index, (name, value) in enumerate(pairs):
        if names.index(name) != index:
            continue
        if name in non_predictors:
            code = FIELD_NOT_A_PREDICTOR
        elif name in editable and name in numeric:
            code = _numeric_code(value, whatif_cells.structural_rules[name], whatif_cells.hard_ranges[name])
        elif name in editable:
            code = _level_code(value, whatif_cells.allowed_levels[name])
        elif name in columns:
            code = FIELD_NOT_EDITABLE
        else:
            code = FIELD_UNKNOWN
        if code is None:
            accepted[name] = value
        else:
            refusals.append(_code(code, name))
    refusals += _base_codes(base_row, required_columns(preprocessing, whatif_cells, income_field))
    if refusals:
        return {"refusals": refusals, "warnings": [], "edits": accepted}
    warnings = []
    clip = model_clip_bounds(preprocessing)
    for name, value in accepted.items():
        if name not in numeric:
            continue
        low, high = whatif_cells.warning_ranges[name]
        if float(value) < low or float(value) > high:
            warnings.append(_code(OUTSIDE_WARNING_RANGE, name))
        if name in clip and (float(value) < clip[name][0] or float(value) > clip[name][1]):
            warnings.append(_code(BEYOND_MODEL_CLIP, name))
    for rule_name, rule in whatif_cells.cross_field_rules.items():
        edited, base_field = rule["edited_field"], rule["base_field"]
        if edited not in accepted:
            continue
        base_value = base_row[base_field].iloc[0]
        if not _is_missing(base_value) and math.isfinite(float(base_value)) and float(accepted[edited]) > float(base_value):
            warnings.append(_code(f"{CROSS_FIELD_PREFIX}{rule_name}", edited))
    if all(_same(base_row[name].iloc[0], value) for name, value in accepted.items()):
        warnings.append(_code(NO_CHANGE))
    return {"refusals": [], "warnings": warnings, "edits": accepted}


def scenario_rows(base_row, edits, columns, numeric) -> tuple:
    """Return the base row and a new scenario row, both holding ``columns`` only; the edits replace their columns."""
    base = base_row.loc[:, list(columns)].reset_index(drop=True).copy()
    scenario = base.copy()
    for name, value in edits.items():
        dtype = np.float64 if name in numeric else object
        scenario[name] = np.asarray([value], dtype=dtype)
    return base, scenario


def evaluate(entry, rows, *, income_field, tau, k, order, cells, cut_points) -> dict:
    """Return the explanation, the reason codes and the assessment of ``rows`` through the one scoring path."""
    explanation = tree_shap.explain_rows(entry, rows, tau=tau)
    codes, chosen = [], []
    for index in range(len(rows)):
        row_codes = reasons.reason_codes(entry, explanation["names"], explanation["parts"][index], order, k)
        codes.append(row_codes)
        chosen.append([(code["feature"], code["contribution"]) for code in row_codes])
    income = rows[income_field].to_numpy(dtype=np.float64)
    assessed = assess(explanation["value"], explanation["base"], chosen, income, cells=cells, cut_points=cut_points)
    return {"explanation": explanation, "reason_codes": codes, "assessed": assessed}


def _evaluated_side(entry, rows, side, options) -> tuple:
    try:
        return evaluate(entry, rows, **options), []
    except (ExplanationRefused, ScoringRefused, OpeningRefused) as refused:
        return None, [_code(reason, side=side) for reason in refused.reasons]


def field_points(entry, evaluation, rows, fields, *, income_field, cells, cut_points) -> dict:
    """Return the shown points of each field from a separate ``assess`` call whose chosen list holds that field."""
    explanation = evaluation["explanation"]
    income = rows[income_field].to_numpy(dtype=np.float64)
    points = {}
    for name in fields:
        if name not in explanation["names"]:
            points[name] = None
            continue
        part = float(explanation["parts"][0][explanation["names"].index(name)])
        row = assess(explanation["value"], explanation["base"], [[(name, part)]], income, cells=cells,
                     cut_points=cut_points)["rows"][0]
        points[name] = row["shown"]["features"][0][1]
    return points


def side_summary(evaluation) -> dict:
    """Return the shown and unclipped score, clip flag, grade, limit and reason codes with their points of one row."""
    row = evaluation["assessed"]["rows"][0]
    shown = row["shown"]
    points = dict(shown["features"])
    return {"score": row["score"], "shown_score": shown["score"], "decimals": shown["decimals"],
            "clipped": row["clipped"], "approximate": shown["approximate"], "grade": row["grade"],
            "limit": row["limit"], "limit_excluded": row["limit_excluded"],
            "reason_codes": [{"feature": code["feature"], "direction": code["direction"],
                              "points": points[code["feature"]]} for code in evaluation["reason_codes"][0]]}


def difference(base, scenario, base_points, scenario_points) -> dict:
    """Return the difference between the base and the scenario as outputs of ``assess`` and the reason codes."""
    first, second = side_summary(base), side_summary(scenario)
    before = [code["feature"] for code in first["reason_codes"]]
    after = [code["feature"] for code in second["reason_codes"]]
    excluded = first["limit_excluded"] or second["limit_excluded"]
    edited = {}
    for name in base_points:
        a, b = base_points[name], scenario_points[name]
        edited[name] = {"base": a, "scenario": b, "change": None if a is None or b is None else b - a}
    return {
        "simulated": True, "statement": STATEMENT, "base": first, "scenario": second,
        "score_change": second["score"] - first["score"],
        "shown_score_change": second["shown_score"] - first["shown_score"],
        "grade_changed": first["grade"] != second["grade"],
        "limit_change": None if excluded else second["limit"] - first["limit"],
        "reason_codes": {"added": [name for name in after if name not in before],
                         "removed": [name for name in before if name not in after],
                         "kept": [name for name in after if name in before]},
        "edited_field_points": edited,
    }


def run_scenario(entry, base_row, edits, *, whatif_cells, cells, cut_points, tau, k, order, non_predictors) -> dict:
    """Check a scenario, evaluate the base and the scenario by their own calls, and return codes and the difference.

    The status is ``refused`` with every refusal found, or ``evaluated`` with the warnings, both evaluations and the
    difference. Evaluation refusals carry the side they came from.
    """
    if not is_locked(entry):
        return {"status": REFUSED, "refusals": [_code(MODEL_NOT_LOCKED, side=BASE)], "warnings": [],
                "base": None, "scenario": None, "difference": None}
    preprocessing = entry.fitted["preprocessing"]
    checked = check_scenario(edits, base_row, whatif_cells=whatif_cells, preprocessing=preprocessing,
                             non_predictors=non_predictors, income_field=cells.income_field)
    if checked["refusals"]:
        return {"status": REFUSED, "refusals": checked["refusals"], "warnings": [], "base": None, "scenario": None,
                "difference": None}
    _, numeric = _columns(preprocessing)
    columns = required_columns(preprocessing, whatif_cells, cells.income_field)
    base_rows, scenario_rows_ = scenario_rows(base_row, checked["edits"], columns, numeric)
    options = {"income_field": cells.income_field, "tau": tau, "k": k, "order": order, "cells": cells,
               "cut_points": cut_points}
    base, base_refusals = _evaluated_side(entry, base_rows, BASE, options)
    scenario, scenario_refusals = _evaluated_side(entry, scenario_rows_, SCENARIO, options)
    if base_refusals or scenario_refusals:
        return {"status": REFUSED, "refusals": base_refusals + scenario_refusals, "warnings": [], "base": None,
                "scenario": None, "difference": None}
    fields = list(checked["edits"])
    points_options = {"income_field": cells.income_field, "cells": cells, "cut_points": cut_points}
    base_points = field_points(entry, base, base_rows, fields, **points_options)
    scenario_points = field_points(entry, scenario, scenario_rows_, fields, **points_options)
    warnings = list(checked["warnings"])
    for side, evaluation in ((BASE, base), (SCENARIO, scenario)):
        if evaluation["assessed"]["rows"][0]["clipped"]:
            warnings.append(_code(SCORE_CLIPPED, side=side))
    if any(evaluation["assessed"]["rows"][0]["limit_excluded"] for evaluation in (base, scenario)):
        warnings.append(_code(LIMIT_EXCLUDED))
    return {"status": EVALUATED, "refusals": [], "warnings": warnings, "base": base, "scenario": scenario,
            "difference": difference(base, scenario, base_points, scenario_points)}


def editable_guard(entries, editable_fields, *, application_table) -> list:
    """Return a reason for each editable field that is not an identity predictor of the application block, and for
    each predictor derived from an editable field of that block."""
    found = []
    by_name = {entry.get("name"): entry for entry in entries if isinstance(entry, dict)}
    for name in editable_fields:
        entry = by_name.get(name)
        if (entry is None or entry.get("kind") != "predictor" or entry.get("transform_ref") != "identity"
                or entry.get("is_raw_input") is not True or entry.get("derived_from") != []
                or entry.get("source_tables") != [application_table] or entry.get("source_columns") != [name]):
            found.append(_code("editable-field-not-an-identity-predictor", name))
    for entry in by_name.values():
        if entry.get("is_raw_input") is True:
            continue
        sources = entry.get("source_columns") or []
        derived = entry.get("derived_from") or []
        for name in editable_fields:
            if (application_table in (entry.get("source_tables") or []) and name in sources) or name in derived:
                found.append(_code("predictor-derived-from-an-editable-field", entry.get("name")))
                break
    return found
