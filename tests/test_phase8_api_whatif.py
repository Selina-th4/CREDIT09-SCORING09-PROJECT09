import importlib.util
import json
import math
import os
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from src.api import constants, envelope
from src.api.app import create_app
from src.explain import locked_model, tree_shap, whatif
from src.explain.locked_model import ExplanationRefused
from src.pipeline import demo_profiles, scoring_runs
from src.pipeline import whatif_runs as runs
from src.scoring import limit

ROOT = Path(__file__).resolve().parents[1]
ENVELOPE_KEYS = {"api_version", "simulated", "statement", "status", "refusals", "warnings", "result"}
# Codes whose expectation depends on the model output; the fixture spec leaves them to the oracle.
MODEL_WARNINGS = {whatif.SCORE_CLIPPED, whatif.LIMIT_EXCLUDED}
E, R = whatif.EVALUATED, whatif.REFUSED
INSIDE_FORMS = ("W4 lower", "W4 upper", "W2 lower", "W2 upper", "low gap mid", "high gap mid")
STRICT_TAU = -1.0
# A shift of the Platt intercept that saturates every row, and the calibrated log-odds placed on the saturated side.
SHIFT, SPAN = 100.0, 80.0
SCORE_RANGE, NARROW_RANGE = "RANGE: 101, 977", "RANGE: 1, 2"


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


class Context:
    """The synthetic names and edit values a fixture is built from."""

    def __init__(self, state):
        self.state = state
        roles = demo_profiles.roles(state.whatif, income_field=state.cells.income_field, goods_field=api.GOODS)
        self.income, self.annuity, self.credit, self.goods = roles.fixed
        self.key, self.label, self.fairness = runs.NON_PREDICTORS[0], runs.NON_PREDICTORS[1], runs.NON_PREDICTORS[2]
        self.bureau = api.HISTORY_COUNT
        self.cross = whatif.CROSS_FIELD_PREFIX + next(
            name for name, rule in state.whatif["cross"].items() if rule["edited_field"] == self.annuity)

    def form(self, field, name):
        return demo_profiles.edit_values(self.state.whatif, field)[name]

    def set(self, field, name):
        return [(field, self.form(field, name))]

    def base(self, identifier, field):
        return float(self.state.profiles[identifier][field].iloc[0])


def build(tmp_path, config_source=None, **options):
    world = api.world(tmp_path, **options)
    app = create_app(repository_root=world["root"], config_source=config_source or world["config"],
                     refit_manifest_path=world["manifest"], calibrator_path=world["calibrator"],
                     goods_field=api.GOODS, comparison_fields=(api.CREDIT, api.GOODS))
    state = app.state.start
    assert state.ready, state.reasons
    return {"world": world, "app": app, "state": state, "client": TestClient(app), "context": Context(state)}


@pytest.fixture(scope="module")
def served(tmp_path_factory):
    return build(tmp_path_factory.mktemp("whatif"))


def body(edits) -> bytes:
    if isinstance(edits, list):
        edits = [{"field": field, "value": value} for field, value in edits]
    return json.dumps({"edits": edits}).encode("utf-8")


def post(served, identifier, content):
    return served["client"].post(f"{constants.PREFIX}/applications/{identifier}/whatif", content=content)


def get(served, path):
    return served["client"].get(constants.PREFIX + path)


def records(expected, side=None):
    return [{"code": code, "field": field, "side": side} for code, field in expected]


FIXTURES = {
    "F-01": ("demo-a", lambda c: ([(c.income, c.base("demo-a", c.income)), (c.annuity, c.base("demo-a", c.annuity))],
                                  E, [(whatif.NO_CHANGE, None)])),
    "F-02": ("demo-a", lambda c: ([], E, [(whatif.NO_CHANGE, None)])),
    "F-03": ("demo-a", lambda c: (c.set(c.income, "W4 mid"), E, [])),
    "F-04": ("demo-a", lambda c: (c.set(c.income, "W4 lower"), E, [])),
    "F-05": ("demo-a", lambda c: (c.set(c.income, "W4 upper"), E, [])),
    "F-06": ("demo-a", lambda c: (c.set(c.income, "W2 lower"), E, [(whatif.OUTSIDE_WARNING_RANGE, c.income)])),
    "F-07": ("demo-a", lambda c: (c.set(c.income, "W2 upper"), E, [(whatif.OUTSIDE_WARNING_RANGE, c.income)])),
    "F-08": ("demo-a", lambda c: (c.set(c.income, "low gap mid"), E, [(whatif.OUTSIDE_WARNING_RANGE, c.income)])),
    "F-09": ("demo-a", lambda c: (c.set(c.income, "high gap mid"), E, [(whatif.OUTSIDE_WARNING_RANGE, c.income)])),
    "F-10": ("demo-a", lambda c: (c.set(c.income, "below W2"), R, [(whatif.VALUE_BELOW_HARD_RANGE, c.income)])),
    "F-11": ("demo-a", lambda c: (c.set(c.income, "above W2"), R, [(whatif.VALUE_ABOVE_HARD_RANGE, c.income)])),
    "F-12": ("demo-a", lambda c: (c.set(c.annuity, "W4 mid"), E, [])),
    "F-13": ("demo-a", lambda c: (c.set(c.annuity, "W4 lower"), E, [])),
    "F-14": ("demo-a", lambda c: (c.set(c.annuity, "W4 upper"), E, [])),
    "F-15": ("demo-a", lambda c: (c.set(c.annuity, "W2 lower"), E, [(whatif.OUTSIDE_WARNING_RANGE, c.annuity)])),
    "F-16": ("demo-a", lambda c: (c.set(c.annuity, "W2 upper"), E, [(whatif.OUTSIDE_WARNING_RANGE, c.annuity)])),
    "F-17": ("demo-a", lambda c: (c.set(c.annuity, "low gap mid"), E, [(whatif.OUTSIDE_WARNING_RANGE, c.annuity)])),
    "F-18": ("demo-a", lambda c: (c.set(c.annuity, "high gap mid"), E, [(whatif.OUTSIDE_WARNING_RANGE, c.annuity)])),
    "F-19": ("demo-a", lambda c: (c.set(c.annuity, "below W2"), R, [(whatif.VALUE_BELOW_HARD_RANGE, c.annuity)])),
    "F-20": ("demo-a", lambda c: (c.set(c.annuity, "above W2"), R, [(whatif.VALUE_ABOVE_HARD_RANGE, c.annuity)])),
    "F-21": ("demo-a", lambda c: ([(c.annuity, 0)], R, [(whatif.VALUE_SIGN_NOT_ALLOWED, c.annuity)])),
    "F-22": ("demo-a", lambda c: (c.set(c.annuity, "negative"), R, [(whatif.VALUE_SIGN_NOT_ALLOWED, c.annuity)])),
    "F-23": ("demo-a", lambda c: ([(c.annuity, math.nan)], R, [(whatif.VALUE_MISSING_NOT_ALLOWED, c.annuity)])),
    "F-24": ("demo-a", lambda c: ([(c.annuity, None)], R, [(whatif.VALUE_MISSING_NOT_ALLOWED, c.annuity)])),
    "F-25": ("demo-a", lambda c: ([(c.annuity, math.inf)], R, [(whatif.VALUE_NOT_FINITE, c.annuity)])),
    "F-26": ("demo-a", lambda c: ([(c.annuity, True)], R, [(whatif.VALUE_TYPE_MALFORMED, c.annuity)])),
    "F-27": ("demo-a", lambda c: ([(c.annuity, "W4 mid")], R, [(whatif.VALUE_TYPE_MALFORMED, c.annuity)])),
    "F-28": ("demo-a", lambda c: ([(c.key, c.form(c.income, "W4 mid"))], R, [(whatif.FIELD_NOT_A_PREDICTOR, c.key)])),
    "F-29": ("demo-a", lambda c: ([(c.label, 0)], R, [(whatif.FIELD_NOT_A_PREDICTOR, c.label)])),
    "F-30": ("demo-a", lambda c: ([(c.fairness, "F")], R, [(whatif.FIELD_NOT_A_PREDICTOR, c.fairness)])),
    "F-31": ("demo-a", lambda c: ([(c.credit, c.form(c.income, "W4 mid"))], R,
                                  [(whatif.FIELD_NOT_EDITABLE, c.credit)])),
    "F-32": ("demo-a", lambda c: ([(c.goods, c.form(c.income, "W4 mid"))], R,
                                  [(whatif.FIELD_NOT_EDITABLE, c.goods)])),
    "F-33": ("demo-a", lambda c: ([(c.bureau, 0)], R, [(whatif.FIELD_NOT_EDITABLE, c.bureau)])),
    "F-34": ("demo-a", lambda c: ([("NOT_A_COLUMN", 0)], R, [(whatif.FIELD_UNKNOWN, "NOT_A_COLUMN")])),
    "F-35": ("demo-a", lambda c: ([*c.set(c.income, "W4 mid"), *c.set(c.income, "W4 upper")], R,
                                  [(whatif.FIELD_DUPLICATED, c.income)])),
    "F-36": ("demo-a", lambda c: ({c.income: c.form(c.income, "W4 mid")}, R, [(whatif.SCENARIO_MALFORMED, None)])),
    "F-37": ("demo-a", lambda c: ([(c.credit, c.form(c.income, "W4 mid")), (c.income, 0), *c.set(c.annuity, "above W2")],
                                  R, [(whatif.FIELD_NOT_EDITABLE, c.credit), (whatif.VALUE_SIGN_NOT_ALLOWED, c.income),
                                      (whatif.VALUE_ABOVE_HARD_RANGE, c.annuity)])),
    "F-38": ("demo-b", lambda c: (c.set(c.annuity, "W4 mid"), E, [(c.cross, c.annuity)])),
    "F-39": ("demo-c", lambda c: (c.set(c.income, "W4 mid"), E, [])),
    "F-40": ("demo-c", lambda c: ([(c.income, c.base("demo-c", c.income)), (c.annuity, c.base("demo-c", c.annuity))],
                                  R, [(whatif.VALUE_MISSING_NOT_ALLOWED, c.income)])),
}


@pytest.mark.parametrize("fixture", sorted(FIXTURES))
def test_each_fixture_gives_the_codes_of_the_spec_in_order(served, fixture):
    identifier, make = FIXTURES[fixture]
    edits, status, expected = make(served["context"])
    reply = post(served, identifier, body(edits))
    content = reply.json()
    assert set(content) == ENVELOPE_KEYS and content["statement"] == whatif.STATEMENT
    if status == E:
        assert reply.status_code == 200 and content["status"] == E and content["refusals"] == []
        assert [item for item in content["warnings"] if item["code"] not in MODEL_WARNINGS] == records(expected)
        assert content["result"]["difference"] is not None
    else:
        assert reply.status_code == 422 and content["status"] == R and content["warnings"] == []
        assert content["refusals"] == records(expected)
        assert content["result"]["difference"] is None
    assert content["result"]["status"] == status
    assert content["result"]["refusals"] == content["refusals"]
    assert content["result"]["warnings"] == content["warnings"]
    assert "NaN" not in reply.text and "Infinity" not in reply.text


def spy_on_the_engine(monkeypatch):
    calls = []
    original = whatif.run_scenario

    def spy(entry, base_row, edits, **options):
        calls.append({"base_row": base_row, "edits": edits})
        return original(entry, base_row, edits, **options)

    monkeypatch.setattr(whatif, "run_scenario", spy)
    return calls


@pytest.mark.parametrize("value, token", [(math.nan, b"NaN"), (math.inf, b"Infinity")])
def test_the_nan_and_infinity_tokens_reach_the_engine_as_floats(served, monkeypatch, value, token):
    annuity = served["context"].annuity
    content = body([(annuity, value)])
    assert token in content
    calls = spy_on_the_engine(monkeypatch)
    assert post(served, "demo-a", content).status_code == 422
    assert len(calls) == 1
    [(field, received)] = calls[0]["edits"]
    assert field == annuity and isinstance(received, float)
    assert math.isnan(received) if math.isnan(value) else received == value


# An array holding an element that is not an object with exactly "field" and "value": refused before the engine.
REFUSED_BEFORE_THE_ENGINE = {
    "element-without-value": lambda c: [{"field": c.income}],
    "element-with-another-key": lambda c: [{"field": c.income, "value": 1.0, "other": 1}],
    "element-without-field": lambda c: [{"value": 1.0}],
    "string-element": lambda c: [c.income],
    "number-element": lambda c: [3],
    "null-element": lambda c: [None],
    "short-array-element": lambda c: [[c.income]],
    "two-item-array-element": lambda c: [[c.income, c.form(c.income, "W4 mid")]],
    "nested-array-element": lambda c: [[[c.income, c.form(c.income, "W4 mid")]]],
    "object-then-string-element": lambda c: [{"field": c.income, "value": c.form(c.income, "W4 mid")}, c.income],
    "boolean-element": lambda c: [True],
}
# An edits value that is not an array, or an array of such objects: the engine gives the refusal.
REACHES_THE_ENGINE = {
    "mapping": lambda c: {c.income: 1.0},
    "field-not-a-string": lambda c: [{"field": 3, "value": 1.0}],
    "edits-a-string": lambda c: c.income,
    "edits-a-number": lambda c: 3,
    "edits-null": lambda c: None,
}


def post_edits(served, edits):
    return post(served, "demo-a", json.dumps({"edits": edits}).encode("utf-8"))


def refused_before_the_engine(reply, calls) -> list:
    """Return what differs from a scenario-malformed refusal answered without any engine call."""
    content = reply.json()
    failures = []
    if reply.status_code != 422 or content["status"] != R:
        failures.append("status")
    if content["refusals"] != records([(whatif.SCENARIO_MALFORMED, None)]) or content["warnings"] != []:
        failures.append("codes")
    if content.get("statement") != whatif.STATEMENT:
        failures.append("statement")
    if content["result"] != {"status": R, "refusals": content["refusals"], "warnings": [], "difference": None}:
        failures.append("result")
    if calls:
        failures.append("engine called")
    return failures


@pytest.mark.parametrize("case", sorted(REFUSED_BEFORE_THE_ENGINE))
def test_a_non_object_edit_element_is_refused_before_the_engine(served, monkeypatch, case):
    calls = spy_on_the_engine(monkeypatch)
    reply = post_edits(served, REFUSED_BEFORE_THE_ENGINE[case](served["context"]))
    assert refused_before_the_engine(reply, calls) == []


@pytest.mark.parametrize("case", ["two-item-array-element", "nested-array-element", "string-element",
                                  "object-then-string-element", "boolean-element"])
def test_a_route_that_passes_a_non_object_element_on_fails_the_check(served, monkeypatch, case):
    monkeypatch.setattr(envelope, "edits_malformed", lambda edits: False)
    calls = spy_on_the_engine(monkeypatch)
    reply = post_edits(served, REFUSED_BEFORE_THE_ENGINE[case](served["context"]))
    assert "engine called" in refused_before_the_engine(reply, calls)


@pytest.mark.parametrize("case", sorted(REACHES_THE_ENGINE))
def test_a_malformed_scenario_of_objects_reaches_the_engine_and_the_engine_refuses_it(served, monkeypatch, case):
    edits = REACHES_THE_ENGINE[case](served["context"])
    calls = spy_on_the_engine(monkeypatch)
    reply = post_edits(served, edits)
    assert reply.status_code == 422 and reply.json()["status"] == R
    assert reply.json()["refusals"] == records([(whatif.SCENARIO_MALFORMED, None)])
    assert len(calls) == 1 and calls[0]["edits"] == envelope.pairs(edits)


def test_a_residual_above_tau_is_refused_on_both_sides_through_the_whatif_endpoint(served, monkeypatch):
    original = whatif.run_scenario
    monkeypatch.setattr(whatif, "run_scenario",
                        lambda *arguments, **options: original(*arguments, **{**options, "tau": STRICT_TAU}))
    context = served["context"]
    reply = post(served, "demo-a", body(context.set(context.income, "W4 mid")))
    assert reply.status_code == 422 and reply.json()["status"] == R
    assert reply.json()["refusals"] == [*records([(whatif.RESIDUAL_ABOVE_TAU, None)], side=whatif.BASE),
                                        *records([(whatif.RESIDUAL_ABOVE_TAU, None)], side=whatif.SCENARIO)]


def test_a_residual_above_tau_is_refused_with_no_side_by_the_assessment(served, monkeypatch):
    original = runs.phase6_composition
    monkeypatch.setattr(runs, "phase6_composition",
                        lambda *arguments, **options: original(*arguments, **{**options, "tau": STRICT_TAU}))
    reply = get(served, "/applications/demo-a/assessment")
    assert reply.status_code == 422 and reply.json()["status"] == R and reply.json()["result"] is None
    assert reply.json()["refusals"] == records([(whatif.RESIDUAL_ABOVE_TAU, None)])


@pytest.mark.parametrize("probability", [0.0, 1.0])
def test_the_logit_refuses_a_probability_of_zero_or_one(probability):
    with pytest.raises(ExplanationRefused) as refused:
        tree_shap.logit([0.5, probability])
    assert refused.value.reasons == [whatif.PRODUCTION_VALUE_NOT_FINITE]


@pytest.fixture(scope="module")
def margins(served):
    """The Platt input of the stored B-1 row and of the scenario row whose input moves most under one edit."""
    state, context = served["state"], served["context"]
    row = state.profiles["demo-a"]
    preprocessing = state.entry.fitted["preprocessing"]
    columns = whatif.required_columns(preprocessing, state.whatif_cells, state.cells.income_field)
    numeric = set(preprocessing.numeric_predictors)

    def platt_input(rows):
        # The production value is the calibrated log-odds a * s + b, so s is recovered from it.
        return float((tree_shap.production_value(state.entry, rows)[0] - syn.PLATT_B) / syn.PLATT_A)

    candidates = []
    for field in (context.income, context.annuity):
        for form in INSIDE_FORMS:
            value = context.form(field, form)
            base_rows, scenario_rows = whatif.scenario_rows(row, {field: value}, columns, numeric)
            base, scenario = platt_input(base_rows), platt_input(scenario_rows)
            candidates.append((abs(scenario - base), field, form, value, base, scenario))
    gap, field, form, value, base, scenario = max(candidates, key=lambda item: item[0])
    assert gap > 0.0
    return {"gap": gap, "edits": [(field, value)], "base": base, "scenario": scenario}


def platt(margins, case):
    if case == "both":
        return syn.PLATT_A, syn.PLATT_B + SHIFT
    slope = SPAN / margins["gap"]
    # The side kept inside sits at calibrated log-odds zero; the other side lands SPAN away and saturates.
    inside = margins["base"] if case == whatif.SCENARIO else margins["scenario"]
    return slope, -slope * inside


SATURATED_SIDES = {"both": (whatif.BASE, whatif.SCENARIO), whatif.SCENARIO: (whatif.SCENARIO,),
                   whatif.BASE: (whatif.BASE,)}


@pytest.fixture(scope="module")
def saturated(tmp_path_factory, margins):
    entries = {}
    for case in SATURATED_SIDES:
        world = api.world(tmp_path_factory.mktemp(f"saturated-{case}"), platt=platt(margins, case))
        entries[case] = locked_model.load_locked_entry(world["root"], world["manifest"], world["calibrator"])
    return entries


@pytest.mark.parametrize("case", sorted(SATURATED_SIDES))
def test_a_saturated_calibrated_probability_is_refused_on_its_sides_by_the_engine_and_the_api(
        served, margins, saturated, monkeypatch, case):
    state = served["state"]
    options = {"whatif_cells": state.whatif_cells, "cells": state.cells, "cut_points": state.cut_points,
               "tau": None, "k": state.k, "order": state.order, "non_predictors": runs.NON_PREDICTORS}
    expected = [record for side in SATURATED_SIDES[case]
                for record in records([(whatif.PRODUCTION_VALUE_NOT_FINITE, None)], side=side)]
    direct = whatif.run_scenario(saturated[case], state.profiles["demo-a"], margins["edits"], **options)
    assert direct["status"] == R and direct["refusals"] == expected
    original = whatif.run_scenario

    def swapped(entry, *arguments, **keywords):
        return original(saturated[case], *arguments, **{**keywords, "tau": None})

    monkeypatch.setattr(whatif, "run_scenario", swapped)
    reply = post(served, "demo-a", body(margins["edits"]))
    assert reply.status_code == 422 and reply.json()["status"] == R
    assert reply.json()["refusals"] == expected


def test_a_saturated_calibrated_probability_is_refused_by_the_assessment(served, saturated, monkeypatch):
    state = served["state"]
    options = {"income_field": state.cells.income_field, "tau": None, "k": state.k, "cells": state.cells,
               "cut_points": state.cut_points, "order": state.order}
    with pytest.raises(ExplanationRefused) as refused:
        runs.phase6_composition(saturated["both"], state.profiles["demo-a"], **options)
    assert refused.value.reasons == [whatif.PRODUCTION_VALUE_NOT_FINITE]
    original = runs.phase6_composition

    def swapped(entry, *arguments, **keywords):
        return original(saturated["both"], *arguments, **{**keywords, "tau": None})

    monkeypatch.setattr(runs, "phase6_composition", swapped)
    reply = get(served, "/applications/demo-a/assessment")
    assert reply.status_code == 422 and reply.json()["status"] == R and reply.json()["result"] is None
    assert reply.json()["refusals"] == records([(whatif.PRODUCTION_VALUE_NOT_FINITE, None)])


def changed_p6_rows(replacements) -> bytes:
    rows = api.p6_rows()
    for old, new in replacements:
        assert sum(old in cell for _, cell in rows) == 1, old
        rows = [(row_id, cell.replace(old, new)) for row_id, cell in rows]
    return syn.contract(rows)


@pytest.fixture(scope="module")
def clipped(tmp_path_factory):
    contract = changed_p6_rows([(SCORE_RANGE, NARROW_RANGE)])
    return build(tmp_path_factory.mktemp("clipped"), config_source=api.config_source(SCORE_LOW=1.0, SCORE_HIGH=2.0),
                 files={scoring_runs.CONTRACT: contract})


@pytest.fixture(scope="module")
def excluded(tmp_path_factory):
    contract = changed_p6_rows([("NO-LIMIT: G1", "NO-LIMIT: NONE"),
                                ("MISSING-INCOME: zero", f"MISSING-INCOME: {limit.EXCLUDE}")])
    source = api.config_source(LIMIT_NO_LIMIT_GRADES=(), LIMIT_MISSING_INCOME=limit.EXCLUDE)
    return build(tmp_path_factory.mktemp("excluded"), config_source=source, files={scoring_runs.CONTRACT: contract})


def test_a_clipped_assessment_is_approximate_and_has_no_other_points(clipped):
    reply = get(clipped, "/applications/demo-a/assessment")
    assert reply.status_code == 200
    result = reply.json()["result"]
    assert result["clipped"] is True and result["approximate"] is True and result["other_points"] is None


def test_a_clipped_scenario_warns_score_clipped_on_both_sides(clipped):
    context = clipped["context"]
    reply = post(clipped, "demo-a", body(context.set(context.income, "W4 mid")))
    assert reply.status_code == 200 and reply.json()["status"] == E
    warnings = [item for item in reply.json()["warnings"] if item["code"] == whatif.SCORE_CLIPPED]
    assert warnings == [*records([(whatif.SCORE_CLIPPED, None)], side=whatif.BASE),
                        *records([(whatif.SCORE_CLIPPED, None)], side=whatif.SCENARIO)]


def test_an_excluded_limit_is_shown_by_the_assessment(excluded):
    reply = get(excluded, "/applications/demo-c/assessment")
    assert reply.status_code == 200 and reply.json()["result"]["limit_excluded"] is True


def test_an_excluded_limit_warns_once_and_has_no_limit_change(excluded):
    context = excluded["context"]
    reply = post(excluded, "demo-c", body(context.set(context.annuity, "W4 mid")))
    assert reply.status_code == 200 and reply.json()["status"] == E
    assert reply.json()["warnings"].count(records([(whatif.LIMIT_EXCLUDED, None)])[0]) == 1
    assert reply.json()["result"]["difference"]["limit_change"] is None
