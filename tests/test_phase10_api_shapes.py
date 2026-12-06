import copy
import importlib.util
import json
import os
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from src.api import constants
from src.api.app import create_app
from src.pipeline import demo_profiles

ROOT = Path(__file__).resolve().parents[1]
P = constants.PREFIX
ANY = "any value"


class MapOf:
    """An object whose keys are names chosen by the data, each holding a value of one shape."""

    def __init__(self, shape):
        self.shape = shape


class OneOf:
    """A value of one of several shapes."""

    def __init__(self, *shapes):
        self.shapes = shapes


def keys(*names) -> dict:
    return {name: ANY for name in names}


LABELS = keys("label_en", "label_mark", "label_vi", "label_vi_short")
CODE_RECORD = keys("code", "field", "side")
REASON_CODE = {**keys("feature", "direction", "points"), **LABELS}
SIDE = {**keys("score", "shown_score", "decimals", "clipped", "approximate", "grade", "limit", "limit_excluded"),
        "reason_codes": [REASON_CODE], "grade_info": keys("code", "name_vi", "rank", "count")}
ASSESSMENT = {**SIDE, **keys("start_points", "other_points"),
              "editable_points": [{**keys("field", "points"), **LABELS}]}
DIFFERENCE = {**keys("simulated", "statement", "score_change", "shown_score_change", "grade_changed", "limit_change"),
              "base": SIDE, "scenario": SIDE, "reason_codes": {"added": [ANY], "removed": [ANY], "kept": [ANY]},
              "edited_field_points": MapOf(keys("base", "scenario", "change"))}
WHATIF = {"status": ANY, "refusals": [CODE_RECORD], "warnings": [CODE_RECORD], "difference": DIFFERENCE}
RANGE = keys("low", "high")
RULES = {
    "editable_fields": [{**keys("name", "levels"), "rule": keys("integer", "sign"), "hard_range": RANGE,
                         "warning_range": RANGE,
                         "range_codes": [{"code": ANY, "ends": OneOf(keys("low"), keys("high"), RANGE)}], **LABELS}],
    "cross_field_rules": [keys("name", "code", "edited_field", "base_field")],
    "never_editable": [keys("class", "code")],
}
CODES = {"codes": [keys("code", "class", "http_status", "side", "message_key", "test")]}
HEALTH = keys("state", "commit")
APPLICATIONS = {"applications": [keys("id", "display_name", "synthetic")]}
APPLICATION = {**keys("id", "display_name", "synthetic"), "fields": [{**keys("name", "value", "editable"), **LABELS}]}


def envelope(result, *, statement) -> dict:
    """Return the envelope shape; the statement is present only with a simulated output."""
    shape = {**keys("api_version", "simulated", "status"), "refusals": [CODE_RECORD], "warnings": [CODE_RECORD],
             "result": result}
    return {**shape, "statement": ANY} if statement else shape


def shape_errors(value, shape, path="body") -> list:
    """Return the path of each object whose key set is not exactly the one its shape names; null fits any shape."""
    if shape is ANY or value is None:
        return []
    if isinstance(shape, OneOf):
        return [] if any(not shape_errors(value, option, path) for option in shape.shapes) else [path]
    if isinstance(shape, MapOf):
        if not isinstance(value, dict):
            return [path]
        return [error for name, item in value.items() for error in shape_errors(item, shape.shape, f"{path}.{name}")]
    if isinstance(shape, list):
        if not isinstance(value, list):
            return [path]
        return [error for index, item in enumerate(value) for error in shape_errors(item, shape[0], f"{path}[{index}]")]
    if not isinstance(value, dict) or set(value) != set(shape):
        return [path]
    return [error for name in shape for error in shape_errors(value[name], shape[name], f"{path}.{name}")]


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


def _request(edits) -> bytes:
    return json.dumps({"edits": edits}).encode("utf-8")


@pytest.fixture(scope="module")
def replies(tmp_path_factory):
    """(name, status code, body, expected shape) of every endpoint, profile and What-if outcome, and the errors."""
    world = api.world(tmp_path_factory.mktemp("shapes"))
    app = create_app(repository_root=world["root"], config_source=world["config"],
                     refit_manifest_path=world["manifest"], calibrator_path=world["calibrator"],
                     goods_field=api.GOODS, comparison_fields=(api.CREDIT, api.GOODS))
    state = app.state.start
    assert state.ready
    client = TestClient(app)
    found = []

    def keep(name, reply, shape):
        found.append((name, reply.status_code, reply.json(), shape))

    keep("health", client.get(P + "/health"), envelope(HEALTH, statement=False))
    keep("codes", client.get(P + "/codes"), envelope(CODES, statement=False))
    keep("applications", client.get(P + "/applications"), envelope(APPLICATIONS, statement=False))
    keep("rules", client.get(P + "/whatif/rules"), envelope(RULES, statement=False))
    for identifier, _, _ in constants.PROFILES:
        keep(f"application {identifier}", client.get(f"{P}/applications/{identifier}"),
             envelope(APPLICATION, statement=False))
        keep(f"assessment {identifier}", client.get(f"{P}/applications/{identifier}/assessment"),
             envelope(ASSESSMENT, statement=True))
        for field in state.whatif["editable"]:
            for form, value in demo_profiles.edit_values(state.whatif, field).items():
                keep(f"whatif {identifier} {field} {form}",
                     client.post(f"{P}/applications/{identifier}/whatif",
                                 content=_request([{"field": field, "value": value}])),
                     envelope(WHATIF, statement=True))
    keep("element not an object", client.post(f"{P}/applications/demo-a/whatif", content=_request([["N1", 1.0]])),
         envelope(WHATIF, statement=True))
    for name, reply in (("request malformed", client.post(f"{P}/applications/demo-a/whatif", content=b"[")),
                        ("application not found", client.get(f"{P}/applications/not-a-profile")),
                        ("path not found", client.get(f"{P}/not-a-path"))):
        keep(name, reply, envelope(None, statement=False))
    statuses = {status for _, status, _, _ in found}
    assert {200, 400, 404, 422} <= statuses
    return found


def test_every_body_holds_exactly_the_keys_of_its_shape(replies):
    found = {name: shape_errors(content, shape) for name, _, content, shape in replies}
    assert {name: errors for name, errors in found.items() if errors} == {}


def test_an_evaluated_and_a_refused_whatif_body_are_both_checked(replies):
    results = [content["result"] for name, _, content, _ in replies if name.startswith("whatif ")]
    assert any(result["difference"] is not None for result in results)
    assert any(result["difference"] is None for result in results)


def _assessment(replies) -> tuple:
    return next((content, shape) for name, status, content, shape in replies
                if name.startswith("assessment ") and status == 200)


def test_a_planted_key_at_the_top_of_the_result_is_found(replies):
    content, shape = _assessment(replies)
    planted = copy.deepcopy(content)
    planted["result"]["extra"] = 1
    assert shape_errors(planted, shape) == ["body.result"]
    assert shape_errors(content, shape) == []


def test_a_planted_key_inside_a_reason_code_is_found(replies):
    content, shape = _assessment(replies)
    assert content["result"]["reason_codes"]
    planted = copy.deepcopy(content)
    planted["result"]["reason_codes"][0]["extra"] = 1
    assert shape_errors(planted, shape) == ["body.result.reason_codes[0]"]
