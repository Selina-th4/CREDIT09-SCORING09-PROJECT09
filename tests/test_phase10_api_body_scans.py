import importlib.util
import json
import os
import re
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from src.api import constants, projections
from src.api.app import create_app
from src.pipeline import demo_profiles, scoring_runs
from src.pipeline import whatif_runs as runs
from src.scoring.score import ScoringRefused

ROOT = Path(__file__).resolve().parents[1]
P = constants.PREFIX
# Keys of the scorecard runs that describe the development distribution or the per-fold check; no body serves them.
D1_KEYS = {"d1", "d2", "d1_grade_shares", "d1_excluded_share", "d1_limits", "per_fold_monotone"}
D1_PREFIXES = ("d1_", "d2_", "per_fold")
STACK_TRACE = ("Traceback", 'File "')
INTERNAL_URLS = ("http://", "https://", "localhost", "127.0.0.1")
# Code names such as refit-manifest-missing are public, so the manifest is matched by its file name.
ARTIFACT_NAMES = ("artifacts/", ".pickle", ".pkl", ".joblib", ".parquet", "manifest.json")
ABSOLUTE_PATH = re.compile(r"(?:^|[\s(=:'\"])/[A-Za-z]")
HEX_DIGEST = re.compile(r"(?<![0-9a-f])(?:[0-9a-f]{64}|[0-9a-f]{40})(?![0-9a-f])")
PLANTED_LEAKS = {
    "stack trace": {"result": {"detail": 'Traceback (most recent call last):\n  File "app.py", line 1'}},
    "file path": {"result": {"detail": "/private/var/folders/x/model"}},
    "internal url": {"result": {"detail": "see http://127.0.0.1:8000/docs"}},
    "artifact name": {"result": {"detail": "artifacts/phase4/fitted-model.pickle"}},
    "hash": {"result": {"detail": "a" * 64}},
}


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


def build(world):
    return create_app(repository_root=world["root"], config_source=world["config"],
                      refit_manifest_path=world["manifest"], calibrator_path=world["calibrator"],
                      goods_field=api.GOODS, comparison_fields=(api.CREDIT, api.GOODS))


def _request(edits) -> bytes:
    return json.dumps({"edits": edits}).encode("utf-8")


def _failing(*arguments, **options):
    raise ScoringRefused(["planted-refusal"])


@pytest.fixture(scope="module")
def collected(tmp_path_factory):
    """Every body of every endpoint, stored profile and What-if edit form, a two-edit scenario, a refused assessment
    and one body of each error class."""
    directory = tmp_path_factory.mktemp("body-scans")
    world = api.world(directory)
    app = build(world)
    state = app.state.start
    assert state.ready
    client = TestClient(app)
    bodies = []

    def keep(name, reply):
        bodies.append((name, reply.status_code, reply.text))

    for path in ("/health", "/codes", "/applications", "/whatif/rules"):
        keep(path, client.get(P + path))
    for identifier, _, _ in constants.PROFILES:
        keep(f"application {identifier}", client.get(f"{P}/applications/{identifier}"))
        keep(f"assessment {identifier}", client.get(f"{P}/applications/{identifier}/assessment"))
        for field in state.whatif["editable"]:
            for form, value in demo_profiles.edit_values(state.whatif, field).items():
                keep(f"whatif {identifier} {field} {form}", client.post(
                    f"{P}/applications/{identifier}/whatif", content=_request([{"field": field, "value": value}])))
    editable = list(state.whatif["editable"])[:2]
    two_edits = [{"field": field, "value": next(iter(demo_profiles.edit_values(state.whatif, field).values()))}
                 for field in editable]
    keep("whatif two edits", client.post(f"{P}/applications/demo-a/whatif", content=_request(two_edits)))
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(runs, "phase6_composition", _failing)
        keep("assessment refused", client.get(f"{P}/applications/demo-a/assessment"))
    keep("request malformed", client.post(f"{P}/applications/demo-a/whatif", content=b"not a json document"))
    keep("element not an object", client.post(f"{P}/applications/demo-a/whatif", content=_request([["N1", 1.0]])))
    keep("application not found", client.get(f"{P}/applications/not-a-profile"))
    keep("path not found", client.get(f"{P}/not-a-path"))
    keep("method not allowed", client.put(f"{P}/health"))
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(projections, "codes", _failing)
        keep("internal error", client.get(f"{P}/codes"))
        patch.setattr(scoring_runs, "phase6_tokens", _failing)
        refused = TestClient(build(world))
        keep("not ready", refused.get(f"{P}/health"))
        keep("service not ready", refused.get(f"{P}/applications"))
    statuses = {status for _, status, _ in bodies}
    assert {200, 400, 404, 405, 422, 500, 503} <= statuses
    return {"bodies": bodies, "commit": state.commit, "roots": (str(directory), str(ROOT))}


def d1_keys(value) -> list:
    """Return each key, at any depth, that names a development distribution or the per-fold check."""
    found = []
    if isinstance(value, dict):
        for key, item in value.items():
            if key in D1_KEYS or str(key).startswith(D1_PREFIXES):
                found.append(key)
            found += d1_keys(item)
    elif isinstance(value, list):
        for item in value:
            found += d1_keys(item)
    return found


def test_no_body_serves_a_development_distribution_or_per_fold_key(collected):
    found = {name: d1_keys(json.loads(text)) for name, _, text in collected["bodies"]}
    assert {name: keys for name, keys in found.items() if keys} == {}


@pytest.mark.parametrize("body", [{"result": {"d1_grade_shares": []}},
                                  {"result": {"a": {"b": [{"per_fold_monotone": True}]}}},
                                  {"result": {"d2": None}}], ids=["depth-one", "depth-three", "exact-name"])
def test_a_planted_d1_key_is_found(body):
    assert d1_keys(body) != []
    assert d1_keys({"result": {"a": {"b": [{}]}}}) == []


def _texts(value, key=None):
    """Yield every key and string value, leaving out the edited field echoed in a code record."""
    if isinstance(value, dict):
        for name, item in value.items():
            yield str(name)
            yield from _texts(item, name)
    elif isinstance(value, list):
        for item in value:
            yield from _texts(item, key)
    elif isinstance(value, str) and key != "field":
        yield value


def leak_kinds(text, *, roots=(), allowed=()) -> list:
    """Return the kinds of technical detail in a body: a stack trace, a file path, an internal URL, an artifact name
    or a digest other than the allowed ones."""
    strings = list(_texts(json.loads(text)))
    checks = {
        "stack trace": any(marker in item for item in strings for marker in STACK_TRACE),
        "file path": any(ABSOLUTE_PATH.search(item) or any(root in item for root in roots) for item in strings),
        "internal url": any(marker in item for item in strings for marker in INTERNAL_URLS),
        "artifact name": any(marker in item for item in strings for marker in ARTIFACT_NAMES),
        "hash": any(match not in allowed for item in strings for match in HEX_DIGEST.findall(item)),
    }
    return [kind for kind, found in checks.items() if found]


def test_no_body_holds_a_trace_a_path_a_url_an_artifact_name_or_a_digest(collected):
    found = {name: leak_kinds(text, roots=collected["roots"], allowed={collected["commit"]})
             for name, _, text in collected["bodies"]}
    assert {name: kinds for name, kinds in found.items() if kinds} == {}


@pytest.mark.parametrize("kind", sorted(PLANTED_LEAKS))
def test_a_planted_leak_of_each_kind_is_found(kind):
    assert leak_kinds(json.dumps(PLANTED_LEAKS[kind])) == [kind]


def test_the_health_commit_and_the_field_echo_are_allowed():
    commit = "b" * 40
    assert leak_kinds(json.dumps({"result": {"state": "ready", "commit": commit}}), allowed={commit}) == []
    assert leak_kinds(json.dumps({"result": {"commit": commit}})) == ["hash"]
    echo = {"refusals": [{"code": "field-unknown", "field": "/planted/path", "side": None}]}
    assert leak_kinds(json.dumps(echo)) == []
