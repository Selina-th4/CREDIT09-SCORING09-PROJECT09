import importlib.util
import inspect
import os
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from src.api import constants
from src.api.app import create_app
from src.explain import locked_model, whatif
from src.explain.locked_model import ExplanationRefused
from src.explain.whatif import WhatifRefused
from src.pipeline import demo_profiles, display_labels, scoring_runs
from src.pipeline import whatif_runs as runs
from src.pipeline.demo_profiles import ProfileRefused
from src.pipeline.display_labels import LabelsRefused
from src.scoring.assessment import ScoringRefused

ROOT = Path(__file__).resolve().parents[1]
PLANTED = "planted-refusal"
FACTORY_PARAMETERS = ("repository_root", "config_source", "refit_manifest_path", "calibrator_path", "goods_field",
                      "comparison_fields")


def _helper():
    # Loaded by file path: under --import-mode=importlib the package ``tests`` is not importable by name.
    if "api_synthetic" not in sys.modules:
        spec = importlib.util.spec_from_file_location("api_synthetic", Path(__file__).with_name("api_synthetic.py"))
        module = importlib.util.module_from_spec(spec)
        sys.modules["api_synthetic"] = module
        spec.loader.exec_module(module)
    return sys.modules["api_synthetic"]


api = _helper()


@pytest.fixture(autouse=True, scope="module")
def isolated():
    # Only inside an isolated copy, recognised by the git ceiling of its run, must data and artifacts be absent.
    ceilings = [Path(item) for item in os.environ.get("GIT_CEILING_DIRECTORIES", "").split(os.pathsep) if item]
    if any(folder in ROOT.parents for folder in ceilings):
        for name in ("data", "artifacts"):
            assert not (ROOT / name).exists(), f"{name} exists beside the tests"


@pytest.fixture(scope="module")
def world(tmp_path_factory):
    return api.world(tmp_path_factory.mktemp("start"))


def build(world, comparison_fields=(api.CREDIT, api.GOODS)):
    return create_app(repository_root=world["root"], config_source=world["config"],
                      refit_manifest_path=world["manifest"], calibrator_path=world["calibrator"],
                      goods_field=api.GOODS, comparison_fields=comparison_fields)


def health(world, **options):
    reply = TestClient(build(world, **options)).get(constants.PREFIX + "/health")
    return reply.status_code, reply.json()


def test_a_complete_world_starts_ready_and_names_the_commit(world):
    status, content = health(world)
    assert status == 200 and content["status"] == constants.READY and content["refusals"] == []
    assert content["result"] == {"state": constants.READY, "commit": runs.phase7_tokens(world["root"])["commit"]}
    assert "statement" not in content and content["simulated"] is True


def _raise(error):
    def planted(*arguments, **options):
        raise error([PLANTED])
    return planted


STEPS = [
    (scoring_runs, "phase6_tokens", _raise(ScoringRefused), PLANTED),
    (scoring_runs, "compare_with_tokens", _raise(ScoringRefused), PLANTED),
    (scoring_runs, "committed_cut_points", _raise(ScoringRefused), PLANTED),
    (scoring_runs, "committed_grade_map", lambda *arguments: {1: 1}, constants.MERGED_GRADES_NOT_EXPECTED),
    (locked_model, "phase5_tokens", _raise(ExplanationRefused), PLANTED),
    (locked_model, "phase5_tokens", lambda root: {"tau": None, "k": 4}, constants.TAU_TOKEN_MISSING),
    (runs, "phase7_tokens", _raise(WhatifRefused), PLANTED),
    (runs, "compare_whatif_cells", _raise(WhatifRefused), PLANTED),
    (locked_model, "load_locked_entry", _raise(ExplanationRefused), PLANTED),
    (whatif, "validate_cells", _raise(WhatifRefused), PLANTED),
    (runs, "feature_contract_entries", _raise(WhatifRefused), PLANTED),
    (whatif, "editable_guard", lambda *arguments, **options: [{"code": PLANTED, "field": api.INCOME, "side": None}],
     PLANTED),
    (display_labels, "check_documents", _raise(LabelsRefused), PLANTED),
    (display_labels, "check_grade_table", _raise(LabelsRefused), PLANTED),
    (demo_profiles, "build_profiles", _raise(ProfileRefused), PLANTED),
    (runs, "phase6_composition", _raise(ExplanationRefused), PLANTED),
]
# Each start step once, in start order; the steps after a planted refusal must not run.
ORDERED_STEPS = list(dict.fromkeys((module, name) for module, name, _, _ in STEPS))


def spy_on_later_steps(monkeypatch, module, name) -> list:
    called = []
    for later_module, later_name in ORDERED_STEPS[ORDERED_STEPS.index((module, name)) + 1:]:
        original = getattr(later_module, later_name)

        def spy(*arguments, _name=later_name, _original=original, **options):
            called.append(_name)
            return _original(*arguments, **options)

        monkeypatch.setattr(later_module, later_name, spy)
    return called


@pytest.mark.parametrize("module, name, planted, code", STEPS,
                         ids=[f"{index:02d}-{step[1]}" for index, step in enumerate(STEPS, start=1)])
def test_a_refusal_at_each_start_step_gives_not_ready_with_its_code_and_runs_no_later_step(
        world, monkeypatch, module, name, planted, code):
    called = spy_on_later_steps(monkeypatch, module, name)
    monkeypatch.setattr(module, name, planted)
    status, content = health(world)
    assert status == 503 and content["status"] == constants.NOT_READY
    assert content["refusals"] == [{"code": code, "field": None, "side": None}]
    assert content["result"]["state"] == constants.NOT_READY
    assert called == []


def test_an_unexpected_exception_at_start_gives_the_fixed_code_and_no_type_name(world, monkeypatch):
    def broken(*arguments, **options):
        raise ZeroDivisionError("a detail that must not be shown")

    monkeypatch.setattr(display_labels, "check_documents", broken)
    reply = TestClient(build(world)).get(constants.PREFIX + "/health")
    assert reply.status_code == 503
    assert reply.json()["refusals"] == [{"code": constants.START_CHECK_FAILED, "field": None, "side": None}]
    assert "ZeroDivisionError" not in reply.text and "detail" not in reply.text


def test_a_real_display_check_fault_gives_its_own_code(tmp_path):
    def build_document(names, n_grades):
        rows = api.label_rows(names)
        return api.vietnamese_document([(rows[0][0], rows[0][1], rows[1][2]), *rows[1:]], api.grade_rows(n_grades))

    status, content = health(api.world(tmp_path, vietnamese=build_document))
    assert status == 503 and content["refusals"] == [
        {"code": display_labels.FEATURES_DIFFER, "field": None, "side": None}]


@pytest.mark.parametrize("comparison_fields", [(api.CREDIT, "NOT_A_FEATURE"), (api.GOODS, api.CREDIT)],
                         ids=["field-without-a-label", "fields-not-the-credit-and-goods-roles"])
def test_comparison_fields_without_labels_or_other_than_the_roles_give_not_ready(world, comparison_fields):
    status, content = health(world, comparison_fields=comparison_fields)
    assert status == 503 and content["refusals"] == [
        {"code": display_labels.FEATURES_DIFFER, "field": None, "side": None}]


@pytest.mark.parametrize("method, path", [
    ("get", "/applications"), ("get", "/applications/demo-a"), ("get", "/applications/demo-a/assessment"),
    ("post", "/applications/demo-a/whatif"), ("get", "/whatif/rules"),
])
def test_every_business_endpoint_answers_service_not_ready_when_the_start_refused(world, monkeypatch, method, path):
    monkeypatch.setattr(scoring_runs, "phase6_tokens", _raise(ScoringRefused))
    client = TestClient(build(world))
    reply = getattr(client, method)(constants.PREFIX + path, **({"content": b'{"edits": []}'} if method == "post" else {}))
    assert reply.status_code == 503
    assert reply.json()["status"] == constants.ERROR
    assert reply.json()["refusals"] == [{"code": constants.SERVICE_NOT_READY, "field": None, "side": None}]


def test_the_code_list_is_served_when_the_start_refused(world, monkeypatch):
    monkeypatch.setattr(scoring_runs, "phase6_tokens", _raise(ScoringRefused))
    reply = TestClient(build(world)).get(constants.PREFIX + "/codes")
    assert reply.status_code == 200 and reply.json()["status"] == constants.READY
    assert reply.json()["result"]["codes"] == [dict(item) for item in constants.CODES]


def test_the_factory_has_six_required_keyword_parameters_and_no_default():
    parameters = inspect.signature(create_app).parameters
    assert tuple(parameters) == FACTORY_PARAMETERS
    assert all(parameter.kind is inspect.Parameter.KEYWORD_ONLY and parameter.default is inspect.Parameter.empty
               for parameter in parameters.values())
    with pytest.raises(TypeError):
        create_app()
