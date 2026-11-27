"""The oracle of the API check: the demo fixtures built by forms of the committed cells, their expected codes, and the
expected response of each fixture and of each served profile's assessment from direct calls of the What-if engine.

Nothing of the API package is imported: the encoder, the labelled sides and the grade rows are built here on their
own, from the engine output and the label module.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from src.explain import whatif
from src.explain.locked_model import ExplanationRefused
from src.explain.whatif import WhatifCells
from src.models.opening import OpeningRefused, predictor_columns
from src.pipeline import demo_profiles, display_labels, whatif_runs
from src.scoring.assessment import ScoringRefused

NAME_MISSING = "fixture-name-missing"
NOT_A_COLUMN = "NOT_A_COLUMN"
# Warnings whose expectation depends on the model output; the spec leaves them to the oracle.
MODEL_WARNINGS = (whatif.SCORE_CLIPPED, whatif.LIMIT_EXCLUDED)
EVALUATION_REFUSALS = (ExplanationRefused, ScoringRefused, OpeningRefused)
E, R = whatif.EVALUATED, whatif.REFUSED
B1, B2, B3 = demo_profiles.B1, demo_profiles.B2, demo_profiles.B3


class FixtureRefused(Exception):
    """A name a fixture needs cannot be taken from the cells, the feature contract or the non-predictors."""

    def __init__(self, reasons):
        super().__init__(", ".join(reasons))
        self.reasons = list(reasons)


def encode(value):
    """Return ``value`` with numpy values as Python values, tuples as lists and non-finite floats as None."""
    if isinstance(value, dict):
        return {str(key): encode(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [encode(item) for item in value]
    if isinstance(value, np.ndarray):
        return encode(value.tolist())
    if isinstance(value, (bool, np.bool_)):
        return bool(value)
    if isinstance(value, (int, np.integer)):
        return int(value)
    if isinstance(value, (float, np.floating)):
        number = float(value)
        return number if math.isfinite(number) else None
    if value is None or isinstance(value, str):
        return value
    raise TypeError("a value of this type is not encoded")


@dataclass(frozen=True)
class Names:
    """The columns the fixtures name: the four fixed fields, the key, label and fairness-only columns, one predictor
    of a history block and the code of the cross-field rule on the annuity."""

    income: str
    annuity: str
    credit: str
    goods: str
    key: str
    label: str
    fairness: str
    bureau: str
    cross: str


def names(cells_w, entries, preprocessing, *, income_field, goods_field, non_predictors) -> Names:
    """Return the names of the fixtures; the history predictor is the first of the bureau block, else of any block."""
    roles = demo_profiles.roles(cells_w, income_field=income_field, goods_field=goods_field)
    if len(non_predictors) < 3:
        raise FixtureRefused([NAME_MISSING])
    by_name = {entry.get("name"): entry for entry in entries if isinstance(entry, dict)}
    history = [name for name in predictor_columns(preprocessing)
               if isinstance(by_name.get(name), dict) and by_name[name].get("is_raw_input") is False]
    bureau = [name for name in history if any("bureau" in str(table) for table in by_name[name].get("source_tables") or [])]
    cross = [name for name, rule in cells_w["cross"].items() if rule["edited_field"] == roles.annuity]
    if not history or len(cross) != 1:
        raise FixtureRefused([NAME_MISSING])
    return Names(income=roles.income, annuity=roles.annuity, credit=roles.credit, goods=roles.goods,
                 key=non_predictors[0], label=non_predictors[1], fairness=non_predictors[2],
                 bureau=(bureau or history)[0], cross=whatif.CROSS_FIELD_PREFIX + cross[0])


def fixture_rows(n, forms, base_values) -> list:
    """Return (identifier, base, edits, status, expected codes) of F-01 to F-40, in the order of the spec."""
    def one(field, form):
        return [(field, forms[field][form])]

    i, a = n.income, n.annuity
    mid = forms[i]["W4 mid"]
    outside, below, above = whatif.OUTSIDE_WARNING_RANGE, whatif.VALUE_BELOW_HARD_RANGE, whatif.VALUE_ABOVE_HARD_RANGE
    sign, missing = whatif.VALUE_SIGN_NOT_ALLOWED, whatif.VALUE_MISSING_NOT_ALLOWED
    malformed, predictor, editable = whatif.VALUE_TYPE_MALFORMED, whatif.FIELD_NOT_A_PREDICTOR, whatif.FIELD_NOT_EDITABLE
    return [
        ("F-01", B1, [(i, base_values[B1][i]), (a, base_values[B1][a])], E, [(whatif.NO_CHANGE, None)]),
        ("F-02", B1, [], E, [(whatif.NO_CHANGE, None)]),
        ("F-03", B1, one(i, "W4 mid"), E, []),
        ("F-04", B1, one(i, "W4 lower"), E, []),
        ("F-05", B1, one(i, "W4 upper"), E, []),
        ("F-06", B1, one(i, "W2 lower"), E, [(outside, i)]),
        ("F-07", B1, one(i, "W2 upper"), E, [(outside, i)]),
        ("F-08", B1, one(i, "low gap mid"), E, [(outside, i)]),
        ("F-09", B1, one(i, "high gap mid"), E, [(outside, i)]),
        ("F-10", B1, one(i, "below W2"), R, [(below, i)]),
        ("F-11", B1, one(i, "above W2"), R, [(above, i)]),
        ("F-12", B1, one(a, "W4 mid"), E, []),
        ("F-13", B1, one(a, "W4 lower"), E, []),
        ("F-14", B1, one(a, "W4 upper"), E, []),
        ("F-15", B1, one(a, "W2 lower"), E, [(outside, a)]),
        ("F-16", B1, one(a, "W2 upper"), E, [(outside, a)]),
        ("F-17", B1, one(a, "low gap mid"), E, [(outside, a)]),
        ("F-18", B1, one(a, "high gap mid"), E, [(outside, a)]),
        ("F-19", B1, one(a, "below W2"), R, [(below, a)]),
        ("F-20", B1, one(a, "above W2"), R, [(above, a)]),
        ("F-21", B1, [(a, 0)], R, [(sign, a)]),
        ("F-22", B1, one(a, "negative"), R, [(sign, a)]),
        ("F-23", B1, [(a, math.nan)], R, [(missing, a)]),
        ("F-24", B1, [(a, None)], R, [(missing, a)]),
        ("F-25", B1, [(a, math.inf)], R, [(whatif.VALUE_NOT_FINITE, a)]),
        ("F-26", B1, [(a, True)], R, [(malformed, a)]),
        ("F-27", B1, [(a, "W4 mid")], R, [(malformed, a)]),
        ("F-28", B1, [(n.key, mid)], R, [(predictor, n.key)]),
        ("F-29", B1, [(n.label, 0)], R, [(predictor, n.label)]),
        ("F-30", B1, [(n.fairness, "F")], R, [(predictor, n.fairness)]),
        ("F-31", B1, [(n.credit, mid)], R, [(editable, n.credit)]),
        ("F-32", B1, [(n.goods, mid)], R, [(editable, n.goods)]),
        ("F-33", B1, [(n.bureau, 0)], R, [(editable, n.bureau)]),
        ("F-34", B1, [(NOT_A_COLUMN, 0)], R, [(whatif.FIELD_UNKNOWN, NOT_A_COLUMN)]),
        ("F-35", B1, [*one(i, "W4 mid"), *one(i, "W4 upper")], R, [(whatif.FIELD_DUPLICATED, i)]),
        ("F-36", B1, {i: mid}, R, [(whatif.SCENARIO_MALFORMED, None)]),
        ("F-37", B1, [(n.credit, mid), (i, 0), *one(a, "above W2")], R, [(editable, n.credit), (sign, i), (above, a)]),
        ("F-38", B2, one(a, "W4 mid"), E, [(n.cross, a)]),
        ("F-39", B3, one(i, "W4 mid"), E, []),
        ("F-40", B3, [(i, base_values[B3][i]), (a, base_values[B3][a])], R, [(missing, i)]),
    ]


def input_codes(outcome) -> list:
    """Return (code, field, side) of the refusals, or of the input warnings when the scenario was evaluated."""
    items = outcome["refusals"] if outcome["status"] == R else [
        item for item in outcome["warnings"] if item["code"] not in MODEL_WARNINGS]
    return [(item["code"], item["field"], item["side"]) for item in items]


def labelled_side(tables, summary) -> dict:
    """Return one side summary with the labels of each reason code and the row of its grade."""
    reason_codes = [{**code, **display_labels.field_labels(tables, code["feature"])} for code in summary["reason_codes"]]
    return {**summary, "reason_codes": reason_codes, "grade_info": display_labels.grade_info(tables, summary["grade"])}


def expected_body(outcome, tables) -> dict:
    """Return the encoded status, codes and What-if result the API must answer for one engine outcome."""
    difference = outcome["difference"]
    if difference is not None:
        difference = {**difference, "base": labelled_side(tables, difference["base"]),
                      "scenario": labelled_side(tables, difference["scenario"])}
    codes = {"status": outcome["status"], "refusals": outcome["refusals"], "warnings": outcome["warnings"]}
    return encode({**codes, "result": {**codes, "difference": difference}})


def expected_assessment(entry, row, *, order, options, editable, tables) -> dict:
    """Return the HTTP status and the encoded body the API must answer for the assessment of one stored profile.

    The body comes from the oracle's own composition with the given order and its own ``field_points`` call on it;
    a refusal of either gives the refused body with its reasons and no side.
    """
    try:
        composition = whatif_runs.phase6_composition(entry, row, order=order, **options)
        points = whatif.field_points(entry, composition, row, editable, income_field=options["income_field"],
                                     cells=options["cells"], cut_points=options["cut_points"])
    except EVALUATION_REFUSALS as refused:
        refusals = [{"code": reason, "field": None, "side": None} for reason in refused.reasons]
        return {"status_code": 422, "body": encode({"status": R, "refusals": refusals, "warnings": [], "result": None})}
    shown = composition["assessed"]["rows"][0]["shown"]
    editable_points = [{"field": field, "points": points[field], **display_labels.field_labels(tables, field)}
                       for field in editable]
    result = {**labelled_side(tables, whatif.side_summary(composition)), "start_points": shown["base"],
              "other_points": shown.get("other"), "editable_points": editable_points}
    return {"status_code": 200, "body": encode({"status": E, "refusals": [], "warnings": [], "result": result})}


def oracle(entry, *, cells, cut_points, tau, k, whatif_cells, entries, tables, goods_field, non_predictors) -> dict:
    """Build the profiles and the fixtures F-01 to F-42, evaluate each by a direct ``run_scenario`` call, and build
    the expected assessment of each profile.

    The order of the reason codes is the grouped names of the oracle's own composition of B-1. F-41 and F-42 are
    service-level fixtures: their base is not a served profile, so they have no expected response.
    """
    preprocessing = entry.fitted["preprocessing"]
    engine_cells = WhatifCells(editable_fields=whatif_cells["editable"], structural_rules=whatif_cells["rules"],
                               allowed_levels=whatif_cells["levels"], hard_ranges=whatif_cells["hard_ends"],
                               warning_ranges=whatif_cells["warning_ends"], cross_field_rules=whatif_cells["cross"])
    profiles = demo_profiles.build_profiles(preprocessing, entries, whatif_cells, income_field=cells.income_field,
                                            goods_field=goods_field)
    options = {"income_field": cells.income_field, "tau": tau, "k": k, "cells": cells, "cut_points": cut_points}
    order = whatif_runs.phase6_composition(entry, profiles[B1], **options)["explanation"]["names"]
    n = names(whatif_cells, entries, preprocessing, income_field=cells.income_field, goods_field=goods_field,
              non_predictors=non_predictors)
    forms = {field: demo_profiles.edit_values(whatif_cells, field) for field in (n.income, n.annuity)}
    base_values = {base: {field: float(row[field].iloc[0]) for field in (n.income, n.annuity)}
                   for base, row in profiles.items()}
    roles = demo_profiles.roles(whatif_cells, income_field=cells.income_field, goods_field=goods_field)
    dropped, without = demo_profiles.without_one_predictor(profiles[B1], preprocessing, roles)
    service = [("F-41", without, one_edit := [(n.income, forms[n.income]["W4 mid"])], R,
                [(whatif.PREDICTOR_COLUMN_MISSING, dropped)]),
               ("F-42", demo_profiles.two_rows(profiles[B1]), one_edit, R, [(whatif.BASE_ROW_MALFORMED, None)])]
    fixtures = []
    for identifier, base, edits, status, expected in fixture_rows(n, forms, base_values) + service:
        served = isinstance(base, str)
        row = profiles[base] if served else base
        outcome = whatif.run_scenario(entry, row, edits, whatif_cells=engine_cells, cells=cells, cut_points=cut_points,
                                      tau=tau, k=k, order=order, non_predictors=non_predictors)
        fixtures.append({"id": identifier, "base": base if served else None, "edits": edits, "status": status,
                         "expected": [(code, field, None) for code, field in expected],
                         "outcome_status": outcome["status"], "codes": input_codes(outcome),
                         "body": expected_body(outcome, tables) if served else None})
    assessments = [{"base": base, **expected_assessment(entry, profiles[base], order=order, options=options,
                                                        editable=whatif_cells["editable"], tables=tables)}
                   for base in demo_profiles.BASES]
    return {"order": order, "fixtures": fixtures, "assessments": assessments}
