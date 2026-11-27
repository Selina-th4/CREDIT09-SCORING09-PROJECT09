import ast
import importlib.util
import inspect
import json
import math
import os
import sys
from pathlib import Path

import numpy as np
import pytest

from src.api import app as app_module
from src.api import constants, envelope, projections
from src.api.app import create_app
from src.api.start import StartState
from src.explain import whatif
from src.models import artifacts
from src.pipeline import api_check_runs as check_runs
from src.pipeline import api_oracle
from src.pipeline import whatif_runs as runs

ROOT = Path(__file__).resolve().parents[1]
FIXTURE_IDS = [f"F-{number:02d}" for number in range(1, 43)]
SERVICE_LEVEL = {"F-41", "F-42"}
PROFILE_IDS = [identifier for identifier, _, _ in constants.PROFILES]
ORACLE_MODULES = ("api_oracle.py", "demo_profiles.py", "display_labels.py")
API_PACKAGE = "src.api"
PLANTED = (
    "from src.api import constants\n",
    "import src.api.app\n",
    "from src import api\n",
    "from ..api import envelope\n",
    "from src.api.envelope import plain\n",
)
ASSESSMENT_LINES = [f"{check_runs.ASSESSMENT} {identifier}: {check_runs.EQUAL}" for identifier in PROFILE_IDS]
COMMAND = ["check", "--repository-root", "r", "--artifacts-root", "a", "--refit-manifest", "m", "--calibrator", "c"]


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


@pytest.mark.parametrize("value, expected", [
    (np.int64(3), 3), (np.float64(1.5), 1.5), (np.bool_(True), True), ((1, 2), [1, 2]),
    (np.array([1.0, np.nan]), [1.0, None]), ({"a": (math.inf, -math.inf)}, {"a": [None, None]}), (None, None),
    ("x", "x"),
])
def test_the_encoder_writes_plain_values(value, expected):
    encoded = api_oracle.encode(value)
    assert encoded == expected and type(encoded) is type(expected)


def test_the_encoder_refuses_a_value_of_another_type():
    with pytest.raises(TypeError):
        api_oracle.encode(object())


def _absolute(module, level, package="src.pipeline") -> str:
    if level == 0:
        return module or ""
    parts = package.split(".")
    base = parts[:len(parts) - (level - 1)]
    return ".".join([*base, module] if module else base)


def api_imports(source) -> list:
    """Return each import of ``source`` that names the API package, relative imports resolved."""
    found = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            found += [alias.name for alias in node.names
                      if alias.name == API_PACKAGE or alias.name.startswith(API_PACKAGE + ".")]
        elif isinstance(node, ast.ImportFrom):
            module = _absolute(node.module, node.level)
            if module == API_PACKAGE or module.startswith(API_PACKAGE + "."):
                found.append(module)
            elif module == "src" and any(alias.name == "api" for alias in node.names):
                found.append("src.api")
    return found


@pytest.mark.parametrize("name", ORACLE_MODULES)
def test_the_oracle_and_the_modules_it_imports_import_nothing_of_the_api_package(name):
    path = ROOT / "src" / "pipeline" / name
    # The source comes from the import system's own file loader; nothing is imported or run.
    source = importlib.util.spec_from_file_location(path.stem, path).loader.get_source(path.stem) or ""
    assert api_imports(source) == []


@pytest.mark.parametrize("source", PLANTED)
def test_each_planted_import_of_the_api_package_is_refused(source):
    assert api_imports(source), source


@pytest.fixture(scope="module")
def world(tmp_path_factory):
    return api.world(tmp_path_factory.mktemp("oracle"))


@pytest.fixture(scope="module")
def checked(world):
    app = create_app(repository_root=world["root"], config_source=world["config"],
                     refit_manifest_path=world["manifest"], calibrator_path=world["calibrator"],
                     goods_field=api.GOODS, comparison_fields=(api.CREDIT, api.GOODS))
    state = app.state.start
    assert state.ready, state.reasons
    outcome = api_oracle.oracle(state.entry, cells=state.cells, cut_points=state.cut_points, tau=state.tau, k=state.k,
                                whatif_cells=state.whatif, entries=runs.feature_contract_entries(world["root"]),
                                tables=state.labels, goods_field=api.GOODS, non_predictors=runs.NON_PREDICTORS)
    return {"state": state, "oracle": outcome, "by_id": {item["id"]: item for item in outcome["fixtures"]}}


def test_the_fixtures_are_f01_to_f42_in_order_and_only_f41_and_f42_have_no_response(checked):
    fixtures = checked["oracle"]["fixtures"]
    assert [item["id"] for item in fixtures] == FIXTURE_IDS
    assert {item["id"] for item in fixtures if item["body"] is None} == SERVICE_LEVEL
    assert all(item["base"] is None for item in fixtures if item["id"] in SERVICE_LEVEL)


@pytest.mark.parametrize("identifier", FIXTURE_IDS)
def test_each_engine_outcome_gives_the_status_and_codes_of_the_spec(checked, identifier):
    fixture = checked["by_id"][identifier]
    assert fixture["outcome_status"] == fixture["status"]
    assert fixture["codes"] == fixture["expected"]


def test_the_order_of_the_oracle_is_the_order_of_the_start(checked):
    assert checked["oracle"]["order"] == checked["state"].order


def test_the_oracle_builds_one_evaluated_assessment_with_the_points_of_each_editable_field_per_profile(checked):
    assessments = checked["oracle"]["assessments"]
    editable = list(checked["state"].whatif["editable"])
    assert [item["base"] for item in assessments] == [base for _, _, base in constants.PROFILES]
    for item in assessments:
        assert item["status_code"] == 200 and item["body"]["status"] == whatif.EVALUATED
        result = item["body"]["result"]
        assert [point["field"] for point in result["editable_points"]] == editable
        assert {"start_points", "other_points", "grade_info", "reason_codes"} <= set(result)


def run(world, root, run_id):
    return check_runs.check_run(world["root"], root, run_id, refit_manifest_path=world["manifest"],
                                calibrator_path=world["calibrator"], config_source=world["config"],
                                goods_field=api.GOODS, comparison_fields=(api.CREDIT, api.GOODS))


@pytest.fixture(scope="module")
def runs_root(tmp_path_factory):
    return tmp_path_factory.mktemp("check-runs")


def test_the_check_run_gives_equal_for_every_fixture_and_assessment_and_writes_its_lines_once(world, runs_root, checked):
    outcome = run(world, runs_root, "step83-api-check-01")
    assert outcome["lines"] == [*(f"{identifier}: {check_runs.EQUAL}" for identifier in FIXTURE_IDS),
                                f"{check_runs.EQUAL} 42 of 42", *ASSESSMENT_LINES,
                                f"{check_runs.ASSESSMENT} {check_runs.EQUAL} 3 of 3"]
    directory = runs_root / check_runs.PHASE_DIRECTORY / check_runs.STEP / "step83-api-check-01"
    payload = (directory / check_runs.CHECK_NAME).read_bytes()
    written = json.loads(payload)
    assert written["total"] == f"{check_runs.EQUAL} 42 of 42" and written["assessment_total"] == outcome["lines"][-1]
    manifest = json.loads((directory / artifacts.MANIFEST_NAME).read_bytes())
    assert manifest["code_commit"] == checked["state"].commit and manifest["run_kind"] == check_runs.CHECK_RUN_KIND
    assert manifest["files"] == {check_runs.CHECK_NAME: api.sha256_bytes(payload)}


def test_a_second_run_into_the_same_folder_refuses_before_the_start(world, runs_root, monkeypatch):
    run(world, runs_root, "step83-api-check-02")
    monkeypatch.setattr(check_runs, "create_app", lambda **options: pytest.fail("started"))
    with pytest.raises(check_runs.CheckRefused) as refused:
        run(world, runs_root, "step83-api-check-02")
    assert refused.value.reasons == ["run-directory-exists"]


@pytest.mark.parametrize("run_id", ["step83-api-check-1", "step73-whatif-check-01", "", "step83-api-check-01x"])
def test_a_malformed_run_id_refuses(world, tmp_path, run_id):
    with pytest.raises(check_runs.CheckRefused) as refused:
        run(world, tmp_path, run_id)
    assert refused.value.reasons == ["run-id-malformed"]


def test_a_planted_difference_from_the_spec_gives_its_reason(world, tmp_path, monkeypatch):
    original = api_oracle.fixture_rows

    def planted(*arguments):
        rows = original(*arguments)
        return [(row[0], row[1], row[2], row[3], [(whatif.NO_CHANGE, None)]) if row[0] == "F-03" else row
                for row in rows]

    monkeypatch.setattr(api_oracle, "fixture_rows", planted)
    lines = run(world, tmp_path, "step83-api-check-03")["lines"]
    assert f"F-03: {check_runs.CODES_DIFFER}" in lines and lines[42] == f"{check_runs.EQUAL} 41 of 42"


def test_a_planted_difference_of_the_whatif_body_gives_its_reason(world, tmp_path, monkeypatch):
    original = projections.whatif_result
    monkeypatch.setattr(projections, "whatif_result",
                        lambda state, result: {**original(state, result), "status": "planted"})
    lines = run(world, tmp_path, "step83-api-check-04")["lines"]
    assert all(line == f"{identifier}: {check_runs.BODY_DIFFERS}"
               for identifier, line in zip(FIXTURE_IDS[:40], lines))
    assert lines[40:43] == ["F-41: equal", "F-42: equal", f"{check_runs.EQUAL} 2 of 42"]
    assert lines[43:] == [*ASSESSMENT_LINES, f"{check_runs.ASSESSMENT} {check_runs.EQUAL} 3 of 3"]


def test_a_planted_difference_of_the_assessment_body_gives_its_reason(world, tmp_path, monkeypatch):
    original = projections.assessment
    monkeypatch.setattr(projections, "assessment",
                        lambda state, composition, points: {**original(state, composition, points), "score": None})
    lines = run(world, tmp_path, "step83-api-check-06")["lines"]
    assert lines[42] == f"{check_runs.EQUAL} 42 of 42"
    assert lines[43:] == [*(f"{check_runs.ASSESSMENT} {identifier}: {check_runs.BODY_DIFFERS}"
                            for identifier in PROFILE_IDS), f"{check_runs.ASSESSMENT} {check_runs.EQUAL} 0 of 3"]


def test_a_start_that_is_not_ready_refuses_with_its_codes(world, tmp_path, monkeypatch):
    refused_state = StartState(ready=False, reasons=(envelope.record(constants.START_CHECK_FAILED),))
    monkeypatch.setattr(app_module, "start", lambda **options: refused_state)
    with pytest.raises(check_runs.CheckRefused) as refused:
        run(world, tmp_path, "step83-api-check-05")
    assert refused.value.reasons == [constants.START_CHECK_FAILED]


def test_the_check_run_has_no_default_configuration_source():
    parameter = inspect.signature(check_runs.check_run).parameters["config_source"]
    assert parameter.kind is inspect.Parameter.KEYWORD_ONLY and parameter.default is inspect.Parameter.empty


def outcome_of(equal, assessment_equal):
    return {"lines": ["F-01: equal", "equal 1 of 1"], "equal": equal, "total": 1,
            "assessment_equal": assessment_equal, "assessment_total": 1}


@pytest.mark.parametrize("equal, assessment_equal, code", [(1, 1, 0), (0, 1, 1), (1, 0, 1)])
def test_the_command_prints_each_line_and_returns_zero_only_when_every_line_is_equal(
        monkeypatch, capsys, equal, assessment_equal, code):
    received = {}

    def completed(*arguments, **options):
        received.update(options)
        return outcome_of(equal, assessment_equal)

    monkeypatch.setattr(check_runs, "check_run", completed)
    assert check_runs.main(COMMAND) == code
    assert capsys.readouterr().out == "F-01: equal\nequal 1 of 1\n"
    assert received["config_source"] is check_runs.config


@pytest.mark.parametrize("error, printed", [
    (check_runs.CheckRefused(["run-directory-exists"]), "REFUSED: run-directory-exists\n"),
    (ValueError("a detail that must not be shown"), "ERROR: ValueError\n"),
])
def test_the_command_prints_the_refusal_or_the_error_type_and_returns_two(monkeypatch, capsys, error, printed):
    def failing(*arguments, **options):
        raise error

    monkeypatch.setattr(check_runs, "check_run", failing)
    assert check_runs.main(COMMAND) == 2
    assert capsys.readouterr().out == printed
