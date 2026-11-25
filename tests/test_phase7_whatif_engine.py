import dataclasses
import importlib.util
import os
import sys
import types
from pathlib import Path

import numpy as np
import pytest

from src.explain import reason_codes, tree_shap, whatif
from src.scoring import assessment, grades, limit
from src.scoring.assessment import Cells

ROOT = Path(__file__).resolve().parents[1]
CELLS = Cells(pdo=37.0, anchor_score=512.0, anchor_odds=13.0, decimals=0, score_low=101.0, score_high=977.0,
              n_grades=3, quantiles=(0.31, 0.67), caps=(1300.0, 3500.0, 7000.0), multiples=(0.75, 1.5, 2.25),
              income_field="N1", no_limit_grades=("G1",), limit_unit=25.0, missing_income_rule=limit.ZERO,
              missing_income_amount=None, min_grades=2)
CUTS = (360.0, 480.0)
TAU = 1e-3
WHATIF_CELLS = whatif.WhatifCells(
    editable_fields=("N1", "N2"),
    structural_rules={"N1": {"integer": False, "sign": "positive"}, "N2": {"integer": False, "sign": "positive"}},
    allowed_levels={}, hard_ranges={"N1": (0.05, 4.0), "N2": (0.05, 4.0)},
    warning_ranges={"N1": (0.5, 2.0), "N2": (0.5, 2.0)},
    cross_field_rules={"n1-above-n2": {"edited_field": "N1", "base_field": "N2"}})
APPLICATION = "application_syn"


def _helper():
    # Loaded by file path: under --import-mode=importlib the package ``tests`` is not importable by name.
    if "explain_synthetic" not in sys.modules:
        spec = importlib.util.spec_from_file_location("explain_synthetic",
                                                      Path(__file__).with_name("explain_synthetic.py"))
        module = importlib.util.module_from_spec(spec)
        sys.modules["explain_synthetic"] = module
        spec.loader.exec_module(module)
    return sys.modules["explain_synthetic"]


syn = _helper()
ORDER = list(syn.SOURCES)
NON_PREDICTORS = (syn.ID, "label")


@pytest.fixture(autouse=True, scope="module")
def isolated():
    # Only inside an isolated copy, recognised by the git ceiling of its run, must data and artifacts be absent.
    ceilings = [Path(item) for item in os.environ.get("GIT_CEILING_DIRECTORIES", "").split(os.pathsep) if item]
    if any(folder in ROOT.parents for folder in ceilings):
        for name in ("data", "artifacts"):
            assert not (ROOT / name).exists(), f"{name} exists beside the tests"


@pytest.fixture(scope="module")
def locked(tmp_path_factory):
    entry, setup = syn.locked_entry(tmp_path_factory.mktemp("whatif"))
    rows = setup["rows"].drop(columns=["label"])
    inside = (rows["N1"] > 0.6) & (rows["N1"] < 1.9) & (rows["N2"] > 0.1) & (rows["N2"] < 3.9)
    negative_income = (rows["N1"] < 0.0) & (rows["N2"] > 0.1) & (rows["N2"] < 3.9)
    return {"entry": entry, "rows": rows,
            "base": rows.loc[inside].iloc[[0]].reset_index(drop=True),
            "negative_income": rows.loc[negative_income].iloc[[0]].reset_index(drop=True)}


def run(locked, edits, base=None, cells=CELLS, tau=TAU, k=4):
    return whatif.run_scenario(locked["entry"], locked["base"] if base is None else base, edits,
                               whatif_cells=WHATIF_CELLS, cells=cells, cut_points=CUTS, tau=tau, k=k, order=ORDER,
                               non_predictors=NON_PREDICTORS)


def identity_edits(row):
    return [(name, float(row[name].iloc[0])) for name in WHATIF_CELLS.editable_fields]


def columns(locked):
    return whatif.required_columns(locked["entry"].fitted["preprocessing"], WHATIF_CELLS, CELLS.income_field)


def direct(locked, rows, cells=CELLS, k=4):
    explanation = tree_shap.explain_rows(locked["entry"], rows, tau=TAU)
    chosen = []
    for index in range(len(rows)):
        codes = reason_codes.reason_codes(locked["entry"], explanation["names"], explanation["parts"][index], ORDER, k)
        chosen.append([(code["feature"], code["contribution"]) for code in codes])
    income = rows[cells.income_field].to_numpy(dtype=np.float64)
    return explanation, assessment.assess(explanation["value"], explanation["base"], chosen, income, cells=cells,
                                          cut_points=CUTS)


def warning_codes(result):
    return [(item["code"], item["field"], item["side"]) for item in result["warnings"]]


def test_the_feature_order_is_the_order_of_the_feature_name_record(locked):
    explanation = tree_shap.explain_rows(locked["entry"], locked["base"], tau=TAU)
    assert explanation["names"] == ORDER


def test_the_identity_scenario_is_evaluated_by_its_own_calls_and_every_difference_is_zero(locked, monkeypatch):
    calls = []
    original = tree_shap.explain_rows

    def counting(*arguments, **options):
        calls.append(arguments[1])
        return original(*arguments, **options)

    monkeypatch.setattr(tree_shap, "explain_rows", counting)
    result = run(locked, identity_edits(locked["base"]))
    assert result["status"] == whatif.EVALUATED and len(calls) == 2 and calls[0] is not calls[1]
    assert result["scenario"] is not result["base"]
    assert result["scenario"]["explanation"] is not result["base"]["explanation"]
    assert result["scenario"]["assessed"] == result["base"]["assessed"]
    difference = result["difference"]
    assert difference["score_change"] == 0.0 and difference["shown_score_change"] == 0
    assert difference["limit_change"] == 0.0 and difference["grade_changed"] is False
    assert difference["reason_codes"]["added"] == [] and difference["reason_codes"]["removed"] == []
    assert all(item["change"] == 0 for item in difference["edited_field_points"].values())
    assert (whatif.NO_CHANGE, None, None) in warning_codes(result)


def test_the_empty_scenario_is_the_identity_with_no_change(locked):
    result = run(locked, [])
    assert result["status"] == whatif.EVALUATED and result["difference"]["score_change"] == 0.0
    assert warning_codes(result) == [(whatif.NO_CHANGE, None, None)]


def test_the_base_equals_assess_called_directly_on_the_explanation(locked):
    result = run(locked, [("N1", 1.75)])
    explanation, assessed = direct(locked, locked["base"].loc[:, columns(locked)])
    assert result["base"]["assessed"] == assessed
    assert np.array_equal(result["base"]["explanation"]["value"], explanation["value"])
    assert np.array_equal(result["base"]["explanation"]["parts"], explanation["parts"])


def test_the_edited_income_reaches_both_the_model_row_and_the_limit(locked):
    result = run(locked, [("N1", 1.75)])
    edited = locked["base"].loc[:, columns(locked)].copy()
    edited["N1"] = np.asarray([1.75], dtype=np.float64)
    explanation, assessed = direct(locked, edited)
    assert np.array_equal(result["scenario"]["explanation"]["value"], tree_shap.production_value(locked["entry"], edited))
    assert result["scenario"]["assessed"] == assessed
    row = assessed["rows"][0]
    grade = int(row["grade"][1:])
    expected = limit.limits(np.asarray([grade]), np.asarray([1.75]), caps=CELLS.caps, multiples=CELLS.multiples,
                            no_limit_grades=CELLS.no_limit_grades, unit=CELLS.limit_unit,
                            missing_income_rule=CELLS.missing_income_rule)["limits"][0]
    assert result["difference"]["scenario"]["limit"] == expected


def test_a_clipped_scenario_shows_approximate_points_and_keeps_the_grade_of_its_unclipped_score(locked):
    narrow = dataclasses.replace(CELLS, score_low=1.0, score_high=1.5)
    result = run(locked, [("N1", 1.75)], cells=narrow)
    scenario = result["difference"]["scenario"]
    assert scenario["clipped"] and scenario["approximate"]
    assert (whatif.SCORE_CLIPPED, None, whatif.SCENARIO) in warning_codes(result)
    assert (whatif.SCORE_CLIPPED, None, whatif.BASE) in warning_codes(result)
    assert scenario["grade"] == f"G{grades.assign_grades([scenario['score']], cut_points=CUTS)[0]}"
    edited = locked["base"].loc[:, columns(locked)].copy()
    edited["N1"] = np.asarray([1.75], dtype=np.float64)
    assert result["scenario"]["assessed"] == direct(locked, edited, cells=narrow)[1]


def test_a_residual_above_tau_refuses_with_its_side(locked):
    result = run(locked, [("N1", 1.75)], tau=-1.0)
    assert result["status"] == whatif.REFUSED and result["difference"] is None
    sides = {(item["code"], item["side"]) for item in result["refusals"]}
    assert sides == {(whatif.RESIDUAL_ABOVE_TAU, whatif.BASE), (whatif.RESIDUAL_ABOVE_TAU, whatif.SCENARIO)}


def test_a_reason_of_assess_is_carried_unchanged_with_its_side(locked):
    result = run(locked, [("N1", 1.75)], cells=dataclasses.replace(CELLS, pdo=0.0))
    assert result["status"] == whatif.REFUSED
    assert {"code": "pdo-not-positive", "field": None, "side": whatif.BASE} in result["refusals"]


def test_an_entry_not_built_by_the_locked_loader_refuses(locked):
    for entry in (dataclasses.replace(locked["entry"], origin=object()), types.SimpleNamespace(fitted={})):
        result = whatif.run_scenario(entry, locked["base"], [("N1", 1.75)], whatif_cells=WHATIF_CELLS, cells=CELLS,
                                     cut_points=CUTS, tau=TAU, k=4, order=ORDER, non_predictors=NON_PREDICTORS)
        assert result["status"] == whatif.REFUSED
        assert result["refusals"] == [{"code": whatif.MODEL_NOT_LOCKED, "field": None, "side": whatif.BASE}]


def test_a_refused_scenario_is_not_evaluated(locked, monkeypatch):
    monkeypatch.setattr(tree_shap, "explain_rows", lambda *arguments, **options: pytest.fail("evaluated"))
    result = run(locked, [("N1", 9.0)])
    assert result["status"] == whatif.REFUSED and result["base"] is None and result["scenario"] is None
    assert result["refusals"] == [{"code": whatif.VALUE_ABOVE_HARD_RANGE, "field": "N1", "side": None}]


def test_the_evaluation_is_deterministic(locked):
    edits = [("N1", 1.75), ("N2", 0.75)]
    assert run(locked, edits)["difference"] == run(locked, edits)["difference"]


def test_points_of_an_edited_field_outside_the_top_k_equal_its_points_when_it_is_shown(locked):
    edits = [("N1", 1.75), ("N2", 0.75)]
    narrow, wide = run(locked, edits, k=1), run(locked, edits, k=4)
    shown = {side: {code["feature"]: code["points"] for code in wide["difference"][side]["reason_codes"]}
             for side in (whatif.BASE, whatif.SCENARIO)}
    assert len(narrow["difference"]["scenario"]["reason_codes"]) == 1
    outside = [name for name in ("N1", "N2")
               if name not in {code["feature"] for code in narrow["difference"]["scenario"]["reason_codes"]}]
    assert outside
    for name in ("N1", "N2"):
        points = narrow["difference"]["edited_field_points"][name]
        assert points["base"] == shown[whatif.BASE][name] and points["scenario"] == shown[whatif.SCENARIO][name]
        assert points["change"] == points["scenario"] - points["base"]


def test_the_difference_holds_every_field_and_says_simulated(locked):
    difference = run(locked, [("N1", 1.75), ("N2", 0.75)])["difference"]
    assert set(difference) == {"simulated", "statement", "base", "scenario", "score_change", "shown_score_change",
                               "grade_changed", "limit_change", "reason_codes", "edited_field_points"}
    assert difference["simulated"] is True and difference["statement"] == whatif.STATEMENT
    assert set(difference["base"]) == {"score", "shown_score", "decimals", "clipped", "approximate", "grade", "limit",
                                       "limit_excluded", "reason_codes"}
    assert difference["score_change"] == difference["scenario"]["score"] - difference["base"]["score"]
    kept = difference["reason_codes"]["kept"]
    assert sorted(kept + difference["reason_codes"]["added"]) == sorted(
        code["feature"] for code in difference["scenario"]["reason_codes"])
    assert all(code["direction"] in (reason_codes.RAISES, reason_codes.LOWERS, reason_codes.NO_EFFECT)
               for code in difference["scenario"]["reason_codes"])


def test_an_excluded_limit_warns_once_and_has_no_limit_change(locked):
    # Without a no-limit grade every row of a non-positive income is excluded, whatever its grade.
    excluding = dataclasses.replace(CELLS, missing_income_rule=limit.EXCLUDE, no_limit_grades=())
    result = run(locked, [("N2", 0.75)], base=locked["negative_income"], cells=excluding)
    assert result["status"] == whatif.EVALUATED
    assert warning_codes(result).count((whatif.LIMIT_EXCLUDED, None, None)) == 1
    assert result["difference"]["limit_change"] is None


def test_the_cross_field_rule_warns_on_the_evaluated_scenario(locked):
    base_n2 = float(locked["base"]["N2"].iloc[0])
    value = min(3.9, base_n2 + 0.5)
    result = run(locked, [("N1", value)])
    assert ("cross-field-n1-above-n2", "N1", None) in warning_codes(result)


def _entries(*extra):
    def identity(name, table=APPLICATION):
        return {"name": name, "kind": "predictor", "transform_ref": "identity", "is_raw_input": True,
                "derived_from": [], "source_tables": [table], "source_columns": [name]}

    return [identity("N1"), identity("N2"), identity("S1"), *extra]


def test_the_guard_passes_identity_fields_with_no_predictor_derived_from_them():
    other_table = {"name": "BUR_N1_MEAN", "kind": "predictor", "transform_ref": "aggregate.mean",
                   "is_raw_input": False, "derived_from": ["bureau_syn.N1"], "source_tables": ["bureau_syn"],
                   "source_columns": ["N1"]}
    assert whatif.editable_guard(_entries(other_table), ("N1", "N2"), application_table=APPLICATION) == []


@pytest.mark.parametrize("entries, code, field", [
    (_entries({"name": "N1_N2_RATIO", "kind": "predictor", "transform_ref": "aggregate.mean", "is_raw_input": False,
               "derived_from": ["N1"], "source_tables": [APPLICATION], "source_columns": ["N1", "N2"]}),
     "predictor-derived-from-an-editable-field", "N1_N2_RATIO"),
    ([{"name": "N1", "kind": "predictor", "transform_ref": "aggregate.sum", "is_raw_input": False,
       "derived_from": ["X"], "source_tables": [APPLICATION], "source_columns": ["X"]},
      *_entries()[1:]], "editable-field-not-an-identity-predictor", "N1"),
    (_entries()[1:], "editable-field-not-an-identity-predictor", "N1"),
])
def test_the_guard_refuses_a_derived_predictor_or_an_editable_field_that_is_not_an_identity(entries, code, field):
    assert {"code": code, "field": field, "side": None} in whatif.editable_guard(entries, ("N1", "N2"),
                                                                                 application_table=APPLICATION)
