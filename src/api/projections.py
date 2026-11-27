"""Payloads of the endpoints: selections and projections of engine output and of the label documents.

Nothing is computed here: every score, grade, limit, range and point is taken from the engine output or the start
state, and every label from the label module.
"""

from __future__ import annotations

from src.explain import whatif
from src.pipeline import display_labels

from . import constants


def _labelled(tables, name, item) -> dict:
    return {**item, **display_labels.field_labels(tables, name)}


def applications(state) -> dict:
    return {"applications": [{"id": identifier, "display_name": name, "synthetic": True}
                             for identifier, name, _ in constants.PROFILES]}


def application(state, identifier) -> dict:
    name = next(display for key, display, _ in constants.PROFILES if key == identifier)
    profile = state.profiles[identifier]
    editable = tuple(state.whatif["editable"])
    fields = [_labelled(state.labels, field, {"name": field, "value": profile[field].iloc[0],
                                              "editable": field in editable})
              for field in (*editable, *state.comparison_fields)]
    return {"id": identifier, "display_name": name, "synthetic": True, "fields": fields}


def side(tables, summary) -> dict:
    """Return the fields of one ``side_summary`` with the labels of its reason codes and its grade row."""
    reason_codes = [_labelled(tables, code["feature"], code) for code in summary["reason_codes"]]
    return {**summary, "reason_codes": reason_codes,
            "grade_info": display_labels.grade_info(tables, summary["grade"])}


def assessment(state, composition, points) -> dict:
    """Return the assessment payload from one ``phase6_composition`` output and its ``field_points``."""
    shown = composition["assessed"]["rows"][0]["shown"]
    editable_points = [_labelled(state.labels, field, {"field": field, "points": points[field]})
                       for field in state.whatif["editable"]]
    return {**side(state.labels, whatif.side_summary(composition)), "start_points": shown["base"],
            "other_points": shown.get("other"), "editable_points": editable_points}


def whatif_result(state, result) -> dict:
    """Return the What-if payload: status, codes and the difference; the raw evaluations are not served."""
    difference = result["difference"]
    if difference is not None:
        difference = {**difference, "base": side(state.labels, difference["base"]),
                      "scenario": side(state.labels, difference["scenario"])}
    return {"status": result["status"], "refusals": result["refusals"], "warnings": result["warnings"],
            "difference": difference}


def rules(state) -> dict:
    cells = state.whatif
    fields = []
    for name in cells["editable"]:
        hard, warning = cells["hard_ends"][name], cells["warning_ends"][name]
        range_codes = [{"code": whatif.VALUE_BELOW_HARD_RANGE, "ends": {"low": hard[0]}},
                       {"code": whatif.VALUE_ABOVE_HARD_RANGE, "ends": {"high": hard[1]}},
                       {"code": whatif.OUTSIDE_WARNING_RANGE, "ends": {"low": warning[0], "high": warning[1]}}]
        fields.append(_labelled(state.labels, name, {
            "name": name, "rule": cells["rules"][name], "hard_range": {"low": hard[0], "high": hard[1]},
            "warning_range": {"low": warning[0], "high": warning[1]}, "levels": cells["levels"].get(name),
            "range_codes": range_codes}))
    cross = [{"name": rule_name, "code": whatif.CROSS_FIELD_PREFIX + rule_name, "edited_field": rule["edited_field"],
              "base_field": rule["base_field"]} for rule_name, rule in cells["cross"].items()]
    never = [{"class": kind, "code": code} for kind, code in constants.NEVER_EDITABLE]
    return {"editable_fields": fields, "cross_field_rules": cross, "never_editable": never}


def codes() -> dict:
    return {"codes": [dict(item) for item in constants.CODES]}
