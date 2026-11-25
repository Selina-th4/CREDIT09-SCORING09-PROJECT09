import dataclasses
import os
import re
import types
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.explain import whatif
from src.explain.whatif import WhatifCells, WhatifRefused

ROOT = Path(__file__).resolve().parents[1]
NUMERIC = ("INCOME_SYN", "ANNUITY_SYN", "COUNT_SYN", "CREDIT_SYN", "GOODS_SYN", "EXT_SYN", "AGE_SYN", "BUR_SYN_COUNT",
           "DERIVED_SYN_RATIO")
STRING = ("LEVEL_SYN", "REGION_SYN")
NON_PREDICTORS = ("SK_ID_CURR", "TARGET", "CODE_GENDER")
CELLS = WhatifCells(
    editable_fields=("INCOME_SYN", "ANNUITY_SYN", "COUNT_SYN", "LEVEL_SYN"),
    structural_rules={"INCOME_SYN": {"integer": False, "sign": "positive"},
                      "ANNUITY_SYN": {"integer": False, "sign": "positive"},
                      "COUNT_SYN": {"integer": True, "sign": "positive"}},
    allowed_levels={"LEVEL_SYN": ("alpha", "beta")},
    hard_ranges={"INCOME_SYN": (10.0, 900.0), "ANNUITY_SYN": (1.0, 90.0), "COUNT_SYN": (1.0, 12.0)},
    warning_ranges={"INCOME_SYN": (20.0, 450.0), "ANNUITY_SYN": (2.0, 45.0), "COUNT_SYN": (2.0, 6.0)},
    cross_field_rules={"annuity-above-credit-syn": {"edited_field": "ANNUITY_SYN", "base_field": "CREDIT_SYN"}},
)
CROSS = "cross-field-annuity-above-credit-syn"


@pytest.fixture(autouse=True, scope="module")
def isolated():
    # Only inside an isolated copy, recognised by the git ceiling of its run, must data and artifacts be absent.
    ceilings = [Path(item) for item in os.environ.get("GIT_CEILING_DIRECTORIES", "").split(os.pathsep) if item]
    if any(folder in ROOT.parents for folder in ceilings):
        for name in ("data", "artifacts"):
            assert not (ROOT / name).exists(), f"{name} exists beside the tests"


def preprocessing(clip=None):
    """Return a stand-in for a fitted preprocessing: predictor lists, one vocabulary and optional clip bounds."""
    stub = types.SimpleNamespace(numeric_predictors=list(NUMERIC), string_predictors=list(STRING),
                                 normaliser_=types.SimpleNamespace(vocabularies_={"LEVEL_SYN": ["alpha", "beta",
                                                                                                "gamma"],
                                                                                  "REGION_SYN": ["north", "south"]}))
    if clip is not None:
        stub.clipper_ = types.SimpleNamespace(bounds_=clip)
    return stub


def base_row(**changes):
    values = {"SK_ID_CURR": 1, "INCOME_SYN": 100.0, "ANNUITY_SYN": 10.0, "COUNT_SYN": 3.0, "CREDIT_SYN": 50.0,
              "GOODS_SYN": 45.0, "EXT_SYN": 0.5, "AGE_SYN": -12000.0, "BUR_SYN_COUNT": 3.0, "DERIVED_SYN_RATIO": 0.1,
              "LEVEL_SYN": "alpha", "REGION_SYN": "north", **changes}
    return pd.DataFrame({name: [value] for name, value in values.items()})


def check(edits, row=None, cells=CELLS, clip=None):
    return whatif.check_scenario(edits, base_row() if row is None else row, whatif_cells=cells,
                                 preprocessing=preprocessing(clip), non_predictors=NON_PREDICTORS)


def codes(result, key="refusals"):
    return [(item["code"], item["field"]) for item in result[key]]


def test_a_complete_cell_set_is_valid():
    whatif.validate_cells(CELLS, preprocessing())


@pytest.mark.parametrize("change, reason", [
    ({"editable_fields": ()}, "cell-W-1-malformed"),
    ({"editable_fields": ("INCOME_SYN", "INCOME_SYN")}, "cell-W-1-malformed"),
    ({"editable_fields": ("INCOME_SYN", "ANNUITY_SYN", "COUNT_SYN", "LEVEL_SYN", "NOPE")},
     "cell-W-1-field-not-a-predictor"),
    ({"structural_rules": {"INCOME_SYN": {"integer": False, "sign": "positive"},
                           "ANNUITY_SYN": {"integer": False, "sign": "positive"}}}, "cell-W-3-malformed"),
    ({"structural_rules": {**CELLS.structural_rules, "COUNT_SYN": {"integer": 1, "sign": "positive"}}},
     "cell-W-3-malformed"),
    ({"structural_rules": {**CELLS.structural_rules, "COUNT_SYN": {"integer": True, "sign": "negative"}}},
     "cell-W-3-malformed"),
    ({"hard_ranges": {**CELLS.hard_ranges, "INCOME_SYN": (900.0, 10.0)}}, "cell-W-2-malformed"),
    ({"hard_ranges": {**CELLS.hard_ranges, "INCOME_SYN": (10.0, float("inf"))}}, "cell-W-2-malformed"),
    ({"warning_ranges": {**CELLS.warning_ranges, "INCOME_SYN": (20.0, 20.0)}}, "cell-W-4-malformed"),
    ({"warning_ranges": {**CELLS.warning_ranges, "INCOME_SYN": (5.0, 450.0)}}, "cell-W-4-outside-W-2"),
    ({"hard_ranges": {**CELLS.hard_ranges, "COUNT_SYN": (1.5, 12.0)}}, "cell-end-not-allowed-by-W-3"),
    ({"hard_ranges": {**CELLS.hard_ranges, "INCOME_SYN": (0.0, 900.0)}}, "cell-end-not-allowed-by-W-3"),
    ({"allowed_levels": {"LEVEL_SYN": ("delta",)}}, "cell-W-5-malformed"),
    ({"allowed_levels": {"LEVEL_SYN": ()}}, "cell-W-5-malformed"),
    ({"allowed_levels": {}}, "cell-W-5-malformed"),
    ({"cross_field_rules": {"rule": {"edited_field": "LEVEL_SYN", "base_field": "CREDIT_SYN"}}}, "cell-W-6-malformed"),
    ({"cross_field_rules": {"rule": {"edited_field": "ANNUITY_SYN", "base_field": "NOPE"}}}, "cell-W-6-malformed"),
    ({"cross_field_rules": {"rule": {"edited_field": "ANNUITY_SYN"}}}, "cell-W-6-malformed"),
])
def test_each_invalid_cell_refuses_with_its_reason(change, reason):
    with pytest.raises(WhatifRefused) as refused:
        whatif.validate_cells(dataclasses.replace(CELLS, **change), preprocessing())
    assert reason in refused.value.reasons


def test_a_cell_set_of_another_type_refuses():
    with pytest.raises(WhatifRefused, match="whatif-cells-malformed"):
        whatif.validate_cells({"editable_fields": ("INCOME_SYN",)}, preprocessing())


@pytest.mark.parametrize("edits", ["INCOME_SYN", b"x", {"INCOME_SYN": 100.0}, [("INCOME_SYN",)], [(1, 2.0)],
                                   [["INCOME_SYN", 1.0, 2.0]], None, 3])
def test_a_malformed_scenario_refuses_alone(edits):
    assert codes(check(edits)) == [(whatif.SCENARIO_MALFORMED, None)]


def test_a_field_given_twice_is_refused():
    assert (whatif.FIELD_DUPLICATED, "INCOME_SYN") in codes(check([("INCOME_SYN", 120.0), ("INCOME_SYN", 130.0)]))


@pytest.mark.parametrize("field, code", [
    ("SK_ID_CURR", whatif.FIELD_NOT_A_PREDICTOR),
    ("TARGET", whatif.FIELD_NOT_A_PREDICTOR),
    ("CODE_GENDER", whatif.FIELD_NOT_A_PREDICTOR),
    ("BUR_SYN_COUNT", whatif.FIELD_NOT_EDITABLE),
    ("DERIVED_SYN_RATIO", whatif.FIELD_NOT_EDITABLE),
    ("EXT_SYN", whatif.FIELD_NOT_EDITABLE),
    ("AGE_SYN", whatif.FIELD_NOT_EDITABLE),
    ("REGION_SYN", whatif.FIELD_NOT_EDITABLE),
    ("CREDIT_SYN", whatif.FIELD_NOT_EDITABLE),
    ("GOODS_SYN", whatif.FIELD_NOT_EDITABLE),
    ("NOPE", whatif.FIELD_UNKNOWN),
])
def test_each_never_editable_class_and_an_unknown_field_refuse(field, code):
    assert codes(check([(field, 5.0)])) == [(code, field)]


@pytest.mark.parametrize("field, value, code", [
    ("INCOME_SYN", True, whatif.VALUE_TYPE_MALFORMED),
    ("INCOME_SYN", np.bool_(False), whatif.VALUE_TYPE_MALFORMED),
    ("INCOME_SYN", "100", whatif.VALUE_TYPE_MALFORMED),
    ("INCOME_SYN", [100.0], whatif.VALUE_TYPE_MALFORMED),
    ("INCOME_SYN", None, whatif.VALUE_MISSING_NOT_ALLOWED),
    ("INCOME_SYN", float("nan"), whatif.VALUE_MISSING_NOT_ALLOWED),
    ("INCOME_SYN", np.float64("nan"), whatif.VALUE_MISSING_NOT_ALLOWED),
    ("INCOME_SYN", float("inf"), whatif.VALUE_NOT_FINITE),
    ("INCOME_SYN", -float("inf"), whatif.VALUE_NOT_FINITE),
    ("COUNT_SYN", 3.5, whatif.VALUE_NOT_INTEGER),
    ("INCOME_SYN", -5.0, whatif.VALUE_SIGN_NOT_ALLOWED),
    ("INCOME_SYN", 0.0, whatif.VALUE_SIGN_NOT_ALLOWED),
    ("INCOME_SYN", 9.0, whatif.VALUE_BELOW_HARD_RANGE),
    ("INCOME_SYN", 901.0, whatif.VALUE_ABOVE_HARD_RANGE),
    ("INCOME_SYN", float(np.nextafter(10.0, -np.inf)), whatif.VALUE_BELOW_HARD_RANGE),
    ("INCOME_SYN", float(np.nextafter(900.0, np.inf)), whatif.VALUE_ABOVE_HARD_RANGE),
    ("ANNUITY_SYN", float(np.nextafter(1.0, -np.inf)), whatif.VALUE_BELOW_HARD_RANGE),
    ("ANNUITY_SYN", float(np.nextafter(90.0, np.inf)), whatif.VALUE_ABOVE_HARD_RANGE),
    ("LEVEL_SYN", "gamma", whatif.LEVEL_NOT_ALLOWED),
    ("LEVEL_SYN", 3, whatif.VALUE_TYPE_MALFORMED),
    ("LEVEL_SYN", None, whatif.VALUE_MISSING_NOT_ALLOWED),
])
def test_each_step_of_the_field_chain_refuses_with_one_code(field, value, code):
    assert codes(check([(field, value)])) == [(code, field)]


@pytest.mark.parametrize("field, value", [
    ("INCOME_SYN", 10.0), ("INCOME_SYN", 900.0), ("ANNUITY_SYN", 1.0), ("ANNUITY_SYN", 90.0), ("INCOME_SYN", 250),
    ("INCOME_SYN", np.float32(250.0)), ("COUNT_SYN", 3.0), ("COUNT_SYN", np.int64(3)), ("LEVEL_SYN", "beta"),
])
def test_values_at_the_hard_ends_and_inside_are_accepted(field, value):
    result = check([(field, value)])
    assert result["refusals"] == [] and result["edits"] == {field: value}


def test_refusals_come_in_order_scenario_then_fields_then_base_row():
    row = base_row().drop(columns=["REGION_SYN"])
    result = check([("NOPE", 1.0), ("INCOME_SYN", 5.0), ("INCOME_SYN", 6.0), ("TARGET", 1.0)], row=row)
    assert codes(result) == [(whatif.FIELD_DUPLICATED, "INCOME_SYN"), (whatif.FIELD_UNKNOWN, "NOPE"),
                             (whatif.VALUE_BELOW_HARD_RANGE, "INCOME_SYN"), (whatif.FIELD_NOT_A_PREDICTOR, "TARGET"),
                             (whatif.PREDICTOR_COLUMN_MISSING, "REGION_SYN")]


def test_a_base_row_that_is_not_one_row_refuses():
    two = pd.concat([base_row(), base_row()], ignore_index=True)
    assert codes(check([("INCOME_SYN", 120.0)], row=two)) == [(whatif.BASE_ROW_MALFORMED, None)]
    assert codes(check([("INCOME_SYN", 120.0)], row={"INCOME_SYN": 100.0})) == [(whatif.BASE_ROW_MALFORMED, None)]


def test_a_value_outside_the_warning_range_warns_and_an_end_does_not():
    assert codes(check([("INCOME_SYN", 15.0)]), "warnings") == [(whatif.OUTSIDE_WARNING_RANGE, "INCOME_SYN")]
    assert codes(check([("INCOME_SYN", 460.0)]), "warnings") == [(whatif.OUTSIDE_WARNING_RANGE, "INCOME_SYN")]
    for value in (20.0, 450.0):
        assert codes(check([("INCOME_SYN", value)]), "warnings") == []


def test_a_value_beyond_the_fitted_clip_warns_without_its_bound():
    result = check([("INCOME_SYN", 12.0)], clip={"INCOME_SYN": (15.0, 600.0)})
    assert codes(result, "warnings") == [(whatif.OUTSIDE_WARNING_RANGE, "INCOME_SYN"),
                                         (whatif.BEYOND_MODEL_CLIP, "INCOME_SYN")]
    assert all(set(item) == {"code", "field", "side"} for item in result["warnings"])
    assert codes(check([("INCOME_SYN", 15.0)], clip={"INCOME_SYN": (15.0, 600.0)}), "warnings") == [
        (whatif.OUTSIDE_WARNING_RANGE, "INCOME_SYN")]
    assert whatif.model_clip_bounds(preprocessing()) == {}


def test_the_cross_field_rule_warns_only_when_the_edit_is_strictly_above_the_base_field():
    assert codes(check([("ANNUITY_SYN", 40.0)]), "warnings") == []
    assert codes(check([("ANNUITY_SYN", 50.0)]), "warnings") == [(whatif.OUTSIDE_WARNING_RANGE, "ANNUITY_SYN")]
    assert codes(check([("ANNUITY_SYN", 60.0)]), "warnings") == [(whatif.OUTSIDE_WARNING_RANGE, "ANNUITY_SYN"),
                                                                  (CROSS, "ANNUITY_SYN")]
    assert (CROSS, "ANNUITY_SYN") not in codes(check([("ANNUITY_SYN", 60.0)], row=base_row(CREDIT_SYN=np.nan)),
                                               "warnings")
    assert check([("ANNUITY_SYN", 60.0)])["refusals"] == []


def test_no_change_is_warned_for_an_empty_or_identical_scenario_only():
    assert codes(check([]), "warnings") == [(whatif.NO_CHANGE, None)]
    assert codes(check([("INCOME_SYN", 100.0), ("LEVEL_SYN", "alpha")]), "warnings") == [(whatif.NO_CHANGE, None)]
    assert (whatif.NO_CHANGE, None) not in codes(check([("INCOME_SYN", 101.0)]), "warnings")


def test_a_refused_scenario_carries_no_warning():
    assert check([("INCOME_SYN", 5.0), ("ANNUITY_SYN", 60.0)])["warnings"] == []


def test_the_code_lists_are_unique_kebab_case_and_in_their_fixed_order():
    pattern = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
    warnings = whatif.warning_codes(CELLS.cross_field_rules)
    assert len(whatif.REFUSAL_CODES) == 19 and len(set(whatif.REFUSAL_CODES)) == 19
    assert warnings == (whatif.OUTSIDE_WARNING_RANGE, whatif.BEYOND_MODEL_CLIP, CROSS, whatif.SCORE_CLIPPED,
                        whatif.LIMIT_EXCLUDED, whatif.NO_CHANGE)
    assert all(pattern.fullmatch(code) for code in (*whatif.REFUSAL_CODES, *warnings))


def test_the_required_columns_add_the_income_and_cross_field_fields_once():
    columns = whatif.required_columns(preprocessing(), CELLS, "OTHER_INCOME")
    assert columns == [*NUMERIC, *STRING, "OTHER_INCOME"]
    assert whatif.required_columns(preprocessing(), CELLS, "INCOME_SYN") == [*NUMERIC, *STRING]
