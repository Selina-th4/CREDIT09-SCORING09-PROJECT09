import importlib.util
import json
import os
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from src.api import constants
from src.api.app import create_app
from src.explain import locked_model, whatif
from src.pipeline import api_oracle, display_labels, scoring_runs
from src.pipeline import whatif_runs as runs

ROOT = Path(__file__).resolve().parents[1]
# The keys the oracle states for each body; the envelope keys around them are checked by other tests.
COMPARED_KEYS = ("status", "refusals", "warnings", "result")
IDENTIFIER_OF = {base: identifier for identifier, _, base in constants.PROFILES}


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
    return api.world(tmp_path_factory.mktemp("own-inputs"))


def build(world):
    return create_app(repository_root=world["root"], config_source=world["config"],
                      refit_manifest_path=world["manifest"], calibrator_path=world["calibrator"],
                      goods_field=api.GOODS, comparison_fields=(api.CREDIT, api.GOODS))


def own_oracle(world) -> dict:
    """Return the oracle's expectations from inputs it loads by its own calls on the committed world, not the API's."""
    root, source = world["root"], world["config"]
    entry = locked_model.load_locked_entry(root, world["manifest"], world["calibrator"])
    p6 = scoring_runs.phase6_tokens(root)
    cells = scoring_runs.compare_with_tokens(scoring_runs.config_cells(source), p6)
    cut_points = scoring_runs.committed_cut_points(source, p6)
    assert scoring_runs.committed_grade_map(source, p6) is None
    p5 = locked_model.phase5_tokens(root)
    cells_w = runs.compare_whatif_cells(source, runs.phase7_tokens(root), with_ends=True)
    tables = display_labels.check_documents(root)
    return api_oracle.oracle(entry, cells=cells, cut_points=cut_points, tau=p5["tau"], k=p5["k"],
                             whatif_cells=cells_w, entries=runs.feature_contract_entries(root), tables=tables,
                             goods_field=api.GOODS, non_predictors=runs.NON_PREDICTORS)


def state_oracle(world, state) -> dict:
    """Return the oracle's expectations fed with the start state of an application."""
    return api_oracle.oracle(state.entry, cells=state.cells, cut_points=state.cut_points, tau=state.tau, k=state.k,
                             whatif_cells=state.whatif, entries=runs.feature_contract_entries(world["root"]),
                             tables=state.labels, goods_field=api.GOODS, non_predictors=runs.NON_PREDICTORS)


def _request(edits) -> bytes:
    if isinstance(edits, list):
        edits = [{"field": field, "value": value} for field, value in edits]
    return json.dumps({"edits": edits}).encode("utf-8")


def _compared(reply) -> dict:
    content = reply.json()
    return {key: content.get(key) for key in COMPARED_KEYS}


def differences(client, outcome) -> list:
    """Return the identifier of each fixture and profile whose API status code or body differs from the oracle."""
    found = []
    for fixture in outcome["fixtures"]:
        if fixture["body"] is None:
            continue
        identifier = IDENTIFIER_OF[fixture["base"]]
        reply = client.post(f"{constants.PREFIX}/applications/{identifier}/whatif",
                            content=_request(fixture["edits"]))
        status_code = 200 if fixture["body"]["status"] == whatif.EVALUATED else 422
        if reply.status_code != status_code or _compared(reply) != fixture["body"]:
            found.append(fixture["id"])
    for item in outcome["assessments"]:
        identifier = IDENTIFIER_OF[item["base"]]
        reply = client.get(f"{constants.PREFIX}/applications/{identifier}/assessment")
        if reply.status_code != item["status_code"] or _compared(reply) != item["body"]:
            found.append(f"assessment {identifier}")
    return found


def test_the_api_answers_each_fixture_and_assessment_as_the_oracle_on_its_own_inputs(world):
    app = build(world)
    assert app.state.start.ready
    outcome = own_oracle(world)
    assert len([item for item in outcome["fixtures"] if item["body"] is not None]) == 40
    assert differences(TestClient(app), outcome) == []


def test_a_planted_fault_of_the_start_state_is_seen_only_by_the_oracle_on_its_own_inputs(world, monkeypatch):
    original = locked_model.phase5_tokens
    with monkeypatch.context() as patch:
        # One reason code fewer per side: every evaluated body changes, and the start still passes.
        patch.setattr(locked_model, "phase5_tokens", lambda root: {**original(root), "k": original(root)["k"] - 1})
        corrupted = build(world)
    state = corrupted.state.start
    assert state.ready and state.k == original(world["root"])["k"] - 1
    client = TestClient(corrupted)
    seen_by_own_inputs = differences(client, own_oracle(world))
    seen_by_the_state = differences(client, state_oracle(world, state))
    assert seen_by_own_inputs != [] and seen_by_the_state == []
