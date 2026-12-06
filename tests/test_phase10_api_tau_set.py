import importlib.util
import json
import os
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from src.api import constants
from src.api.app import create_app
from src.explain import locked_model, tree_shap, whatif
from src.explain.locked_model import ExplanationRefused
from src.pipeline import demo_profiles
from src.pipeline import whatif_runs as runs

ROOT = Path(__file__).resolve().parents[1]
R = whatif.REFUSED
INSIDE_FORMS = ("W4 lower", "W4 upper", "W2 lower", "W2 upper", "low gap mid", "high gap mid")
# A shift of the Platt intercept that saturates every row, and the calibrated log-odds placed on the saturated side.
SHIFT, SPAN = 100.0, 80.0
SATURATED_SIDES = {"both": (whatif.BASE, whatif.SCENARIO), whatif.SCENARIO: (whatif.SCENARIO,),
                   whatif.BASE: (whatif.BASE,)}


def _helper():
    # Loaded by file path: under --import-mode=importlib the package ``tests`` is not importable by name.
    if "api_synthetic" not in sys.modules:
        spec = importlib.util.spec_from_file_location("api_synthetic", Path(__file__).with_name("api_synthetic.py"))
        module = importlib.util.module_from_spec(spec)
        sys.modules["api_synthetic"] = module
        spec.loader.exec_module(module)
    return sys.modules["api_synthetic"]


api = _helper()
syn = api.syn


@pytest.fixture(autouse=True, scope="module")
def isolated():
    # Only inside an isolated copy, recognised by the git ceiling of its run, must data and artifacts be absent.
    ceilings = [Path(item) for item in os.environ.get("GIT_CEILING_DIRECTORIES", "").split(os.pathsep) if item]
    if any(folder in ROOT.parents for folder in ceilings):
        for name in ("data", "artifacts"):
            assert not (ROOT / name).exists(), f"{name} exists beside the tests"


@pytest.fixture(scope="module")
def served(tmp_path_factory):
    world = api.world(tmp_path_factory.mktemp("tau-set"))
    app = create_app(repository_root=world["root"], config_source=world["config"],
                     refit_manifest_path=world["manifest"], calibrator_path=world["calibrator"],
                     goods_field=api.GOODS, comparison_fields=(api.CREDIT, api.GOODS))
    state = app.state.start
    assert state.ready and state.tau == api.TAU
    return {"state": state, "client": TestClient(app)}


def records(code, side=None) -> list:
    return [{"code": code, "field": None, "side": side}]


def post(served, edits):
    content = json.dumps({"edits": [{"field": field, "value": value} for field, value in edits]}).encode("utf-8")
    return served["client"].post(f"{constants.PREFIX}/applications/demo-a/whatif", content=content)


@pytest.fixture(scope="module")
def margins(served):
    """The Platt input of the stored B-1 row and of the scenario row whose input moves most under one edit."""
    state = served["state"]
    row = state.profiles["demo-a"]
    preprocessing = state.entry.fitted["preprocessing"]
    columns = whatif.required_columns(preprocessing, state.whatif_cells, state.cells.income_field)
    numeric = set(preprocessing.numeric_predictors)

    def platt_input(rows):
        # The production value is the calibrated log-odds a * s + b, so s is recovered from it.
        return float((tree_shap.production_value(state.entry, rows)[0] - syn.PLATT_B) / syn.PLATT_A)

    candidates = []
    for field in state.whatif["editable"]:
        for form in INSIDE_FORMS:
            value = demo_profiles.edit_values(state.whatif, field)[form]
            base_rows, scenario_rows = whatif.scenario_rows(row, {field: value}, columns, numeric)
            base, scenario = platt_input(base_rows), platt_input(scenario_rows)
            candidates.append((abs(scenario - base), field, value, base, scenario))
    gap, field, value, base, scenario = max(candidates, key=lambda item: item[0])
    assert gap > 0.0
    return {"gap": gap, "edits": [(field, value)], "base": base, "scenario": scenario}


def platt(margins, case):
    if case == "both":
        return syn.PLATT_A, syn.PLATT_B + SHIFT
    slope = SPAN / margins["gap"]
    # The side kept inside sits at calibrated log-odds zero; the other side lands SPAN away and saturates.
    inside = margins["base"] if case == whatif.SCENARIO else margins["scenario"]
    return slope, -slope * inside


@pytest.fixture(scope="module")
def saturated(tmp_path_factory, margins):
    entries = {}
    for case in SATURATED_SIDES:
        world = api.world(tmp_path_factory.mktemp(f"tau-set-saturated-{case}"), platt=platt(margins, case))
        entries[case] = locked_model.load_locked_entry(world["root"], world["manifest"], world["calibrator"])
    return entries


def scenario_options(state) -> dict:
    return {"whatif_cells": state.whatif_cells, "cells": state.cells, "cut_points": state.cut_points,
            "tau": state.tau, "k": state.k, "order": state.order, "non_predictors": runs.NON_PREDICTORS}


@pytest.mark.parametrize("case", sorted(SATURATED_SIDES))
def test_a_saturated_probability_is_refused_on_its_sides_with_tau_set_by_the_engine_and_the_api(
        served, margins, saturated, monkeypatch, case):
    state = served["state"]
    expected = [record for side in SATURATED_SIDES[case]
                for record in records(whatif.PRODUCTION_VALUE_NOT_FINITE, side=side)]
    direct = whatif.run_scenario(saturated[case], state.profiles["demo-a"], margins["edits"],
                                 **scenario_options(state))
    assert direct["status"] == R and direct["refusals"] == expected
    original = whatif.run_scenario

    def swapped(entry, *arguments, **keywords):
        assert keywords["tau"] == state.tau
        return original(saturated[case], *arguments, **keywords)

    monkeypatch.setattr(whatif, "run_scenario", swapped)
    reply = post(served, margins["edits"])
    assert reply.status_code == 422 and reply.json()["status"] == R
    assert reply.json()["refusals"] == expected


def test_the_unsaturated_line_on_the_same_edits_gives_no_such_refusal_with_tau_set(served, margins):
    state = served["state"]
    direct = whatif.run_scenario(state.entry, state.profiles["demo-a"], margins["edits"], **scenario_options(state))
    assert all(item["code"] != whatif.PRODUCTION_VALUE_NOT_FINITE for item in direct["refusals"])
    assert post(served, margins["edits"]).json()["refusals"] == direct["refusals"]


def test_a_saturated_probability_is_refused_by_the_assessment_with_tau_set(served, saturated, monkeypatch):
    state = served["state"]
    options = {"income_field": state.cells.income_field, "tau": state.tau, "k": state.k, "cells": state.cells,
               "cut_points": state.cut_points, "order": state.order}
    with pytest.raises(ExplanationRefused) as refused:
        runs.phase6_composition(saturated["both"], state.profiles["demo-a"], **options)
    assert refused.value.reasons == [whatif.PRODUCTION_VALUE_NOT_FINITE]
    original = runs.phase6_composition

    def swapped(entry, *arguments, **keywords):
        assert keywords["tau"] == state.tau
        return original(saturated["both"], *arguments, **keywords)

    monkeypatch.setattr(runs, "phase6_composition", swapped)
    reply = served["client"].get(f"{constants.PREFIX}/applications/demo-a/assessment")
    assert reply.status_code == 422 and reply.json()["status"] == R and reply.json()["result"] is None
    assert reply.json()["refusals"] == records(whatif.PRODUCTION_VALUE_NOT_FINITE)
