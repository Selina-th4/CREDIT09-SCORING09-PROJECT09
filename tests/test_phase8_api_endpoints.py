import importlib.util
import json
import os
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from src.api import constants, envelope
from src.api.app import create_app
from src.explain import whatif
from src.pipeline import whatif_runs as runs

ROOT = Path(__file__).resolve().parents[1]
ENVELOPE_KEYS = {"api_version", "simulated", "status", "refusals", "warnings", "result"}
DEEP = 100000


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
def served(tmp_path_factory):
    world = api.world(tmp_path_factory.mktemp("endpoints"))
    app = create_app(repository_root=world["root"], config_source=world["config"],
                     refit_manifest_path=world["manifest"], calibrator_path=world["calibrator"],
                     goods_field=api.GOODS, comparison_fields=(api.CREDIT, api.GOODS))
    return {"world": world, "app": app, "state": app.state.start, "client": TestClient(app)}


def get(served, path):
    return served["client"].get(constants.PREFIX + path)


def post(served, path, content):
    return served["client"].post(constants.PREFIX + path, content=content)


def written(value):
    return json.loads(envelope.dumps(value))


def document_labels(served, name):
    """Return the labels of ``name`` as the synthetic documents write them, not as the label module parsed them."""
    rows = {feature: (full, short) for feature, full, short in api.label_rows(served["world"]["names"])}
    english = dict(api.english_rows(served["world"]["names"]))
    return {"label_en": english[name], "label_mark": "official", "label_vi": rows[name][0],
            "label_vi_short": rows[name][1]}


def document_grade(served, code):
    rows = {row[0]: row for row in api.grade_rows(served["world"]["n_grades"])}
    return {"code": code, "name_vi": rows[code][1], "rank": rows[code][2], "count": len(rows)}


def labels_of(item):
    return {key: item[key] for key in ("label_en", "label_mark", "label_vi", "label_vi_short")}


def test_the_start_is_ready(served):
    assert served["state"].ready, served["state"].reasons


@pytest.mark.parametrize("path, simulated_output", [
    ("/health", False), ("/codes", False), ("/applications", False), ("/applications/demo-a", False),
    ("/applications/demo-a/assessment", True), ("/whatif/rules", False),
])
def test_every_response_carries_the_envelope(served, path, simulated_output):
    reply = get(served, path)
    assert reply.status_code == 200
    content = reply.json()
    expected = ENVELOPE_KEYS | ({"statement"} if simulated_output else set())
    assert set(content) == expected and content["api_version"] == constants.API_VERSION
    assert content["simulated"] is True
    if simulated_output:
        assert content["statement"] == whatif.STATEMENT
    assert "NaN" not in reply.text and "Infinity" not in reply.text


def test_the_applications_are_the_served_profiles(served):
    content = get(served, "/applications").json()
    assert content["status"] == constants.READY
    assert content["result"]["applications"] == [{"id": key, "display_name": name, "synthetic": True}
                                                 for key, name, _ in constants.PROFILES]


@pytest.mark.parametrize("identifier", [key for key, _, _ in constants.PROFILES])
def test_one_application_shows_its_fields_with_the_labels_of_the_documents(served, identifier):
    state = served["state"]
    content = get(served, f"/applications/{identifier}").json()["result"]
    names = [*state.whatif["editable"], *state.comparison_fields]
    assert [field["name"] for field in content["fields"]] == names
    for field in content["fields"]:
        assert labels_of(field) == document_labels(served, field["name"])
        assert field["editable"] == (field["name"] in state.whatif["editable"])
        assert field["value"] == written(state.profiles[identifier][field["name"]].iloc[0])
    assert content["synthetic"] is True


def test_the_profile_without_income_shows_a_null_income(served):
    content = get(served, "/applications/demo-c").json()["result"]
    assert next(field for field in content["fields"] if field["name"] == api.INCOME)["value"] is None


@pytest.mark.parametrize("identifier", ["demo-x", "DEMO-A", "1", "demo-a-"])
def test_an_identifier_outside_the_store_gives_one_identical_body(served, identifier):
    reference = get(served, "/applications/not-a-profile")
    for path in (f"/applications/{identifier}", f"/applications/{identifier}/assessment"):
        reply = get(served, path)
        assert reply.status_code == 404 and reply.content == reference.content
    reply = post(served, f"/applications/{identifier}/whatif", b'{"edits": []}')
    assert reply.status_code == 404 and reply.content == reference.content
    assert reference.json()["refusals"] == [{"code": constants.APPLICATION_NOT_FOUND, "field": None, "side": None}]


@pytest.mark.parametrize("identifier", [key for key, _, _ in constants.PROFILES])
def test_the_assessment_is_the_projection_of_the_composition_and_its_points(served, identifier):
    state = served["state"]
    row = state.profiles[identifier]
    composition = runs.phase6_composition(state.entry, row, income_field=state.cells.income_field, tau=state.tau,
                                          k=state.k, cells=state.cells, cut_points=state.cut_points, order=state.order)
    points = whatif.field_points(state.entry, composition, row, state.whatif["editable"],
                                 income_field=state.cells.income_field, cells=state.cells,
                                 cut_points=state.cut_points)
    reply = get(served, f"/applications/{identifier}/assessment")
    assert reply.status_code == 200 and reply.json()["status"] == constants.EVALUATED
    result = reply.json()["result"]
    summary = whatif.side_summary(composition)
    for key in ("score", "shown_score", "decimals", "clipped", "approximate", "grade", "limit", "limit_excluded"):
        assert result[key] == written(summary[key]), key
    assert written([(code["feature"], code["direction"], code["points"]) for code in result["reason_codes"]]) == written(
        [(code["feature"], code["direction"], code["points"]) for code in summary["reason_codes"]])
    for code in result["reason_codes"]:
        assert labels_of(code) == document_labels(served, code["feature"])
    shown = composition["assessed"]["rows"][0]["shown"]
    assert result["start_points"] == written(shown["base"])
    assert result["other_points"] == written(shown.get("other"))
    assert written([(item["field"], item["points"]) for item in result["editable_points"]]) == written(
        [(field, points[field]) for field in state.whatif["editable"]])
    for item in result["editable_points"]:
        assert labels_of(item) == document_labels(served, item["field"])
    assert result["grade_info"] == document_grade(served, summary["grade"])


def test_the_rules_are_the_committed_cells_with_their_range_codes(served):
    state = served["state"]
    result = get(served, "/whatif/rules").json()["result"]
    assert [field["name"] for field in result["editable_fields"]] == list(state.whatif["editable"])
    for field in result["editable_fields"]:
        hard, warning = state.whatif["hard_ends"][field["name"]], state.whatif["warning_ends"][field["name"]]
        assert field["hard_range"] == {"low": hard[0], "high": hard[1]}
        assert field["warning_range"] == {"low": warning[0], "high": warning[1]}
        assert field["range_codes"] == [
            {"code": whatif.VALUE_BELOW_HARD_RANGE, "ends": {"low": hard[0]}},
            {"code": whatif.VALUE_ABOVE_HARD_RANGE, "ends": {"high": hard[1]}},
            {"code": whatif.OUTSIDE_WARNING_RANGE, "ends": {"low": warning[0], "high": warning[1]}}]
        assert field["rule"] == state.whatif["rules"][field["name"]]
        assert labels_of(field) == document_labels(served, field["name"])
    assert [rule["code"] for rule in result["cross_field_rules"]] == [
        whatif.CROSS_FIELD_PREFIX + name for name in state.whatif["cross"]]
    assert all(set(item) == {"class", "code"} for item in result["never_editable"])


def test_the_code_list_is_the_enumerated_list_with_unique_codes(served):
    codes = get(served, "/codes").json()["result"]["codes"]
    assert codes == [dict(item) for item in constants.CODES]
    assert len({item["code"] for item in codes}) == len(codes)
    assert all(item["message_key"] == item["code"] for item in codes)


def test_an_unknown_path_and_a_wrong_method_give_their_codes(served):
    reply = get(served, "/not-a-path")
    assert reply.status_code == 404
    assert reply.json()["refusals"] == [{"code": constants.PATH_NOT_FOUND, "field": None, "side": None}]
    reply = served["client"].delete(constants.PREFIX + "/health")
    assert reply.status_code == 405
    assert reply.json()["refusals"] == [{"code": constants.METHOD_NOT_ALLOWED, "field": None, "side": None}]


@pytest.mark.parametrize("content", [b"not json", b"[]", b'"edits"', b"{}", b'{"edits": [], "extra": 1}',
                                     b'{"other": []}', b"\xff",
                                     b'{"edits": ' + b"[" * DEEP + b"]" * DEEP + b"}"],
                         ids=["not-json", "array", "string", "empty-object", "extra-key", "other-key", "not-utf8",
                              "nested-too-deeply"])
def test_a_body_that_is_not_one_object_with_edits_gives_request_malformed(served, content):
    reply = post(served, "/applications/demo-a/whatif", content)
    assert reply.status_code == 400
    assert reply.json()["refusals"] == [{"code": constants.REQUEST_MALFORMED, "field": None, "side": None}]
    assert "not json" not in reply.text and "extra" not in reply.text


def test_an_empty_scenario_is_evaluated_with_no_change(served):
    reply = post(served, "/applications/demo-a/whatif", b'{"edits": []}')
    assert reply.status_code == 200
    content = reply.json()
    assert content["status"] == constants.EVALUATED and content["statement"] == whatif.STATEMENT
    assert {"code": whatif.NO_CHANGE, "field": None, "side": None} in content["warnings"]
    assert content["result"]["status"] == constants.EVALUATED
    assert set(content["result"]) == {"status", "refusals", "warnings", "difference"}
    for name in ("base", "scenario"):
        assert "grade_info" in content["result"]["difference"][name]


def test_an_unexpected_exception_gives_internal_error_with_no_detail(served, monkeypatch):
    def broken(*arguments, **options):
        raise RuntimeError("a detail that must not be shown")

    monkeypatch.setattr(runs, "phase6_composition", broken)
    reply = get(served, "/applications/demo-a/assessment")
    assert reply.status_code == 500
    assert reply.json()["refusals"] == [{"code": constants.INTERNAL_ERROR, "field": None, "side": None}]
    assert "RuntimeError" not in reply.text and "detail" not in reply.text


def test_the_openapi_page_declares_the_whatif_body_and_the_assessment_example(served):
    paths = served["client"].get("/openapi.json").json()["paths"]
    body = paths[constants.PREFIX + "/applications/{identifier}/whatif"]["post"]["requestBody"]
    assert body["content"]["application/json"]["schema"] == constants.WHATIF_REQUEST_SCHEMA
    assert body["content"]["application/json"]["example"] == constants.WHATIF_REQUEST_EXAMPLE
    answer = paths[constants.PREFIX + "/applications/{identifier}/assessment"]["get"]["responses"]["200"]
    assert answer["content"]["application/json"]["example"] == constants.ASSESSMENT_EXAMPLE


def test_no_body_holds_a_path_of_the_world(served):
    root = str(served["world"]["root"])
    for path in ("/health", "/codes", "/applications", "/applications/demo-a", "/applications/demo-a/assessment",
                 "/whatif/rules"):
        assert root not in get(served, path).text


def test_the_replaced_validation_handler_answers_request_malformed_and_echoes_nothing(tmp_path):
    world = api.world(tmp_path)
    app = create_app(repository_root=world["root"], config_source=world["config"],
                     refit_manifest_path=world["manifest"], calibrator_path=world["calibrator"],
                     goods_field=api.GOODS, comparison_fields=(api.CREDIT, api.GOODS))

    # A probe route with an integer parameter: the API routes themselves have none the framework could refuse.
    @app.get(constants.PREFIX + "/probe/{number}")
    async def probe(number: int):
        return {}

    reply = TestClient(app).get(constants.PREFIX + "/probe/not-a-number")
    assert reply.status_code == 400
    assert reply.json()["refusals"] == [{"code": constants.REQUEST_MALFORMED, "field": None, "side": None}]
    assert "not-a-number" not in reply.text and "number" not in reply.text
