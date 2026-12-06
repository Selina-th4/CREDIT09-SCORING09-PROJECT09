import ast
import importlib.util
import json
import os
import socket
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from src.api import constants
from src.api.app import create_app
from src.explain import whatif
from src.pipeline import demo_profiles
from src.pipeline import whatif_runs as runs

ROOT = Path(__file__).resolve().parents[1]
API = ROOT / "src" / "api"
PACKAGE = "src.api"
CONFIG = "src.config"
SERVE = "serve.py"
CONSTANTS = "constants.py"
LAUNCHER = ROOT / "tests" / "run_synthetic_api.py"
LOOPBACK = "127.0.0.1"
API_FILES = {"__init__.py", "app.py", "constants.py", "envelope.py", "projections.py", "serve.py", "start.py"}
ALLOWED_IMPORTS = {
    "__future__", "argparse", "dataclasses", "json", "math", "sys", "pathlib", "numpy", "fastapi",
    "fastapi.exceptions", "fastapi.responses", "starlette.exceptions", "uvicorn", "src.explain.whatif",
    "src.explain.locked_model", "src.models.opening", "src.pipeline.whatif_runs", "src.pipeline.scoring_runs",
    "src.pipeline.demo_profiles", "src.pipeline.display_labels", "src.scoring.assessment.ScoringRefused",
    "src.api.constants", "src.api.envelope", "src.api.projections", "src.api.start", "src.api.app",
}
# The only calls of each engine, start-check, profile and label module the API package may make.
ALLOWED_CALLS = {
    "whatif": {"run_scenario", "side_summary", "field_points", "validate_cells", "editable_guard"},
    "whatif_runs": {"phase6_composition", "phase7_tokens", "compare_whatif_cells", "feature_contract_entries"},
    "locked_model": {"phase5_tokens", "load_locked_entry"},
    "scoring_runs": {"phase6_tokens", "compare_with_tokens", "config_cells", "committed_cut_points",
                     "committed_grade_map"},
    "demo_profiles": {"build_profiles", "roles"},
    "display_labels": {"check_documents", "check_grade_table", "field_labels", "grade_info"},
}
# The names each of those modules may give by a from-import: its allowed functions and its refusal and cell classes.
ALLOWED_FROM = {
    "src.explain.whatif": ALLOWED_CALLS["whatif"] | {"WhatifCells", "WhatifRefused"},
    "src.pipeline.whatif_runs": ALLOWED_CALLS["whatif_runs"],
    "src.explain.locked_model": ALLOWED_CALLS["locked_model"] | {"ExplanationRefused"},
    "src.pipeline.scoring_runs": ALLOWED_CALLS["scoring_runs"],
    "src.pipeline.demo_profiles": ALLOWED_CALLS["demo_profiles"] | {"ProfileRefused"},
    "src.pipeline.display_labels": ALLOWED_CALLS["display_labels"] | {"LabelsRefused"},
    "src.models.opening": {"OpeningRefused"},
}
FORBIDDEN_ATTRIBUTES = {"evaluate", "difference", "check_run", "w4_run"}
LOG_EXP = {"log", "log1p", "log2", "log10", "exp", "expm1", "exp2"}
FORBIDDEN_CALLS = {"open", "print", "input", "exec", "eval", "compile", "breakpoint", "__import__", "round", "abs",
                   "sum", "min", "max", "pow", "divmod"}
PLANTED = (
    "from src.scoring import score\n",
    "import src.scoring.grades\n",
    "from src.scoring.limit import limits\n",
    "from src.scoring.assessment import assess\n",
    "import src.scoring.assessment\n",
    "from ..scoring import grades\n",
    "from src.explain import tree_shap\n",
    "import src.explain.reason_codes\n",
    "from src.explain.development_rows import development_frame\n",
    "from src import config\n",
    "import src.config\n",
    "import math\nmath.log(2.0)\n",
    "import numpy as np\nnp.exp(2.0)\n",
    "from math import exp\n",
    "from numpy import log\n",
    "from src.explain.whatif import evaluate\n",
    "whatif.evaluate(1)\n",
    "whatif.difference(1, 2, 3, 4)\n",
    "whatif_runs.check_run()\n",
    "whatif_runs.w4_run()\n",
    "whatif.explain_rows(1)\n",
    "x = a - b\n",
    "x = a * 2\n",
    "x = -a\n",
    "x -= 1\n",
    "x = round(a)\n",
    "open('x')\n",
    "print(1)\n",
    "whatif_runs.tree_shap.explain_rows(1)\n",
    "whatif_runs.assessment.assess(1)\n",
    "from src.pipeline.whatif_runs import round_outward\nround_outward(1)\n",
)
CONVERSIONS_AND_ORDERINGS = {"int", "float", "sorted", "reversed", "len", "getattr"}
# The modules whose names an alias may hide; the last one is the locked-model loader, of which only the refusal
# class may be named.
ALIASED_MODULES = {*ALLOWED_CALLS, "opening"}
# The full dotted path of each of those modules, by which an import without an alias reaches it.
MODULE_PATHS = {
    "src.explain.whatif": "whatif", "src.explain.locked_model": "locked_model",
    "src.pipeline.whatif_runs": "whatif_runs", "src.pipeline.scoring_runs": "scoring_runs",
    "src.pipeline.demo_profiles": "demo_profiles", "src.pipeline.display_labels": "display_labels",
    "src.models.opening": "opening",
}
# The one test module that names the artifacts folder, because it looks for it in the bodies it scans.
ARTIFACT_NAME_SCANNER = "test_phase10_api_body_scans.py"
# Each site of the API package where a stricter construct is kept, by (module, function, construct), with its reason.
ALLOWED_CONSTRUCTS = {
    ("constants.py", "_code_list", "numeric-addition"): ("joins the lists of the code classes into the one code "
                                                         "list; the operands are lists"),
    ("envelope.py", "plain", "int"): "the JSON writer turns a numpy integer into a Python integer",
    ("envelope.py", "plain", "float"): "the JSON writer turns a numpy float into a Python float",
    ("projections.py", "application", "comprehension-filter"): "selects the display name of the requested identifier",
    ("projections.py", "rules", "numeric-addition"): "joins the cross-field code prefix and the rule name, two strings",
}
# One planted module per stricter construct; each passes the older checks and must be refused by the stricter ones.
PLANTED_CONSTRUCTS = (
    "x = a + b\n",
    "x = a + 1.5\n",
    "x += a\n",
    "x = int(a)\n",
    "x = float(a)\n",
    "x = sorted(a)\n",
    "x = reversed(a)\n",
    "x = len(a)\n",
    "x = getattr(a, 'b')\n",
    "x = a[1:]\n",
    "x = [item for item in a if item]\n",
    "x = f'{a:.2f}'\n",
    "from src.explain import whatif as w\nw.scenario_rows(1)\n",
    "import src.explain.whatif as w\nw.scenario_rows(1)\n",
    "from src.models import opening\nopening.calibrated_predictions(1)\n",
    "from src.models import opening\nx = opening.scorer._git\n",
    "import src.explain.whatif\nsrc.explain.whatif.scenario_rows(1)\n",
    "import src.models.opening\nsrc.models.opening.calibrated_predictions(1)\n",
    "from src.explain import whatif\nw = whatif\nw.scenario_rows(1)\n",
    "from src.models import opening\nalias = opening\nalias.calibrated_predictions(1)\n",
)
PLANTED_TEST_MODULES = (
    "from src.api import serve\n",
    "import src.api.serve\n",
    "from src.api.serve import main\n",
    "ROOT = 'artifacts/phase8'\n",
    "import run_synthetic_api\n",
    "app = create_app(repository_root=ROOT)\n",
)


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


def _source(path) -> str:
    # The source comes from the import system's own file loader; nothing is imported or run.
    return importlib.util.spec_from_file_location(path.stem, path).loader.get_source(path.stem) or ""


def api_sources() -> dict:
    return {path.name: _source(path) for path in sorted(API.glob("*.py"))}


def _absolute(module, level, package=PACKAGE) -> str:
    if level == 0:
        return module or ""
    parts = package.split(".")
    base = parts[:len(parts) - (level - 1)]
    return ".".join([*base, module] if module else base)


def import_violations(source, allowed=ALLOWED_IMPORTS) -> list:
    """Return each imported module or name outside ``allowed``, relative imports resolved against the package, and
    each name taken by a from-import of an engine, start-check, profile or label module outside its allowed names."""
    found = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            found += [alias.name for alias in node.names if alias.name not in allowed]
        elif isinstance(node, ast.ImportFrom):
            module = _absolute(node.module, node.level)
            if module in ALLOWED_FROM:
                found += [f"{module}.{alias.name}" for alias in node.names if alias.name not in ALLOWED_FROM[module]]
                continue
            if module in allowed:
                continue
            found += [f"{module}.{alias.name}" for alias in node.names if f"{module}.{alias.name}" not in allowed]
    return found


def call_violations(source) -> list:
    """Return each call of an engine, start-check, profile or label module outside its allowed calls, and each
    attribute reached through such a module's own imports."""
    found = []
    for node in ast.walk(ast.parse(source)):
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                and isinstance(node.func.value, ast.Name) and node.func.value.id in ALLOWED_CALLS
                and node.func.attr not in ALLOWED_CALLS[node.func.value.id]):
            found.append(f"{node.func.value.id}.{node.func.attr}")
        if (isinstance(node, ast.Attribute) and isinstance(node.value, ast.Attribute)
                and isinstance(node.value.value, ast.Name) and node.value.value.id in ALLOWED_CALLS):
            found.append(f"{node.value.value.id}.{node.value.attr}.{node.attr}")
    return found


def name_violations(source) -> list:
    """Return each forbidden call, engine name, logarithm or exponential and arithmetic operator of ``source``.

    Addition is allowed because the package joins strings with it.
    """
    found = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in FORBIDDEN_CALLS:
            found.append(node.func.id)
        if isinstance(node, ast.Attribute) and node.attr in LOG_EXP | FORBIDDEN_ATTRIBUTES:
            found.append(node.attr)
        if isinstance(node, ast.Name) and node.id in LOG_EXP:
            found.append(node.id)
        if isinstance(node, ast.ImportFrom):
            found += [alias.name for alias in node.names if alias.name in LOG_EXP | FORBIDDEN_ATTRIBUTES]
        if isinstance(node, ast.BinOp) and not isinstance(node.op, ast.Add):
            found.append(type(node.op).__name__)
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
            found.append(type(node.op).__name__)
        if isinstance(node, ast.AugAssign) and not isinstance(node.op, ast.Add):
            found.append(type(node.op).__name__)
    return found


def _is_text(node) -> bool:
    return isinstance(node, ast.JoinedStr) or (isinstance(node, ast.Constant) and isinstance(node.value, str))


def _scoped(tree):
    """Yield (name of the innermost enclosing function, node) for every node; ``<module>`` outside any function."""
    stack = [(tree, "<module>")]
    while stack:
        node, scope = stack.pop()
        yield scope, node
        inner = node.name if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) else scope
        stack.extend((child, inner) for child in ast.iter_child_nodes(node))


def construct_violations(source) -> list:
    """Return (function, construct) for each addition without a text operand, conversion or ordering call, slice,
    comprehension filter and format specification of ``source``."""
    found = []
    for scope, node in _scoped(ast.parse(source)):
        if (isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add)
                and not (_is_text(node.left) or _is_text(node.right))):
            found.append((scope, "numeric-addition"))
        if isinstance(node, ast.AugAssign) and isinstance(node.op, ast.Add) and not _is_text(node.value):
            found.append((scope, "numeric-addition"))
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in CONVERSIONS_AND_ORDERINGS:
            found.append((scope, node.func.id))
        if isinstance(node, ast.Subscript) and isinstance(node.slice, ast.Slice):
            found.append((scope, "slice"))
        if isinstance(node, ast.comprehension) and node.ifs:
            found.append((scope, "comprehension-filter"))
        if isinstance(node, ast.FormattedValue) and node.format_spec is not None:
            found.append((scope, "format-spec"))
    return found


def _dotted(node):
    """Return the parts of a dotted name such as ``src.explain.whatif``, or None when the chain does not start at a
    plain name."""
    parts = []
    while isinstance(node, ast.Attribute):
        parts.append(node.attr)
        node = node.value
    if not isinstance(node, ast.Name):
        return None
    return [node.id, *reversed(parts)]


def _reached(parts, aliases, direct=()):
    """Return (module, remaining parts) when ``parts`` starts at a checked module, through an alias, through a name in
    ``direct`` or through the full dotted path of an import; otherwise None."""
    if not parts:
        return None
    if parts[0] in aliases:
        return aliases[parts[0]], parts[1:]
    if parts[0] in direct:
        return parts[0], parts[1:]
    path = ".".join(parts[:3])
    if path in MODULE_PATHS:
        return MODULE_PATHS[path], parts[3:]
    return None


def _aliases(tree) -> dict:
    """Return the module each name stands for through an import alias or a plain assignment of a checked module, for
    the modules whose use is checked."""
    found = {}
    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            for alias in node.names:
                name = alias.name.rsplit(".", 1)[-1]
                if alias.asname and name in ALIASED_MODULES:
                    found[alias.asname] = name
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            reached = _reached(_dotted(node.value), found, ALIASED_MODULES)
            if reached and not reached[1]:
                found[node.targets[0].id] = reached[0]
    return found


def alias_and_chain_violations(source) -> list:
    """Return each call of an engine, start-check, profile or label module outside its allowed calls, and each
    attribute chain through such a module, when the module is reached through an alias, an assignment of it or its
    full dotted path; and each attribute of the locked-model loader module other than its refusal class."""
    tree = ast.parse(source)
    aliases = _aliases(tree)
    called = {id(node.func) for node in ast.walk(tree) if isinstance(node, ast.Call)}
    found = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Attribute):
            continue
        reached = _reached(_dotted(node), aliases, ("opening",))
        if reached is None or not reached[1]:
            continue
        module, rest = reached
        if module == "opening":
            if rest[0] not in ALLOWED_FROM["src.models.opening"]:
                found.append(f"opening.{rest[0]}")
        elif len(rest) > 1 or (id(node) in called and rest[0] not in ALLOWED_CALLS[module]):
            found.append(f"{module}.{'.'.join(rest)}")
    return found


def older_violations(source, allowed=ALLOWED_IMPORTS) -> list:
    return import_violations(source, allowed) + call_violations(source) + name_violations(source)


def violations(source, allowed=ALLOWED_IMPORTS) -> list:
    return (older_violations(source, allowed) + alias_and_chain_violations(source)
            + [construct for _, construct in construct_violations(source)])


def names_configuration(source) -> bool:
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import) and any(alias.name == CONFIG or alias.name.startswith(CONFIG + ".")
                                                for alias in node.names):
            return True
        if isinstance(node, ast.ImportFrom):
            module = _absolute(node.module, node.level)
            if module == CONFIG or module.startswith(CONFIG + ".") or (
                    module == "src" and any(alias.name == "config" for alias in node.names)):
                return True
    return False


def test_the_api_package_holds_the_listed_modules():
    assert set(api_sources()) == API_FILES


def test_the_api_package_imports_only_the_allowed_modules():
    found = {name: import_violations(source, ALLOWED_IMPORTS | ({CONFIG} if name == SERVE else set()))
             for name, source in api_sources().items()}
    assert all(not items for items in found.values()), found


def test_the_api_package_calls_only_the_allowed_functions():
    found = {name: call_violations(source) for name, source in api_sources().items()}
    assert all(not items for items in found.values()), found


def test_the_api_package_holds_no_forbidden_name_and_no_arithmetic():
    found = {name: name_violations(source) for name, source in api_sources().items()}
    assert all(not items for items in found.values()), found


@pytest.mark.parametrize("source", PLANTED)
def test_each_planted_forbidden_import_call_or_name_is_refused(source):
    assert violations(source), source


def test_the_api_package_keeps_stricter_constructs_only_at_the_named_sites():
    found = {(name, scope, construct) for name, source in api_sources().items()
             for scope, construct in construct_violations(source)}
    assert found - set(ALLOWED_CONSTRUCTS) == set()
    assert set(ALLOWED_CONSTRUCTS) - found == set()
    assert all(reason.strip() for reason in ALLOWED_CONSTRUCTS.values())


def test_the_api_package_reaches_no_engine_module_through_an_alias_or_the_loader_module():
    found = {name: alias_and_chain_violations(source) for name, source in api_sources().items()}
    assert all(not items for items in found.values()), found


@pytest.mark.parametrize("source", PLANTED_CONSTRUCTS)
def test_each_planted_stricter_construct_is_refused_only_by_the_stricter_checks(source):
    assert older_violations(source) == [], source
    assert violations(source), source
    assert violations("x = a\n") == []


def test_only_the_serve_module_names_the_configuration_module():
    assert [name for name, source in api_sources().items() if names_configuration(source)] == [SERVE]


def module_violations(source) -> list:
    """Return why a PHASE 8 test module could reach the real entry or the artifacts folder."""
    found = []
    if "artifacts/" in source:
        found.append("artifacts folder")
    if "run_synthetic_api" in source:
        found.append("launcher")
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import) and any(alias.name == f"{PACKAGE}.serve" for alias in node.names):
            found.append("serve")
        if isinstance(node, ast.ImportFrom) and (node.module == f"{PACKAGE}.serve" or (
                node.module == PACKAGE and any(alias.name == "serve" for alias in node.names))):
            found.append("serve")
    if "create_app(" in source and "api_synthetic" not in source:
        found.append("factory without the synthetic helper")
    return found


def module_findings(name, source) -> list:
    """Return the findings of ``module_violations``, leaving out the artifacts folder for the one test module that
    scans bodies for its name."""
    found = module_violations(source)
    if name == ARTIFACT_NAME_SCANNER:
        found = [item for item in found if item != "artifacts folder"]
    return found


def test_no_api_test_module_reaches_the_launchers_or_the_artifacts_folder():
    folder = ROOT / "tests"
    paths = [path for pattern in ("test_phase8_api_*.py", "test_phase10_api_*.py") for path in sorted(folder.glob(pattern))
             if path.name != Path(__file__).name]
    assert len(paths) >= 8
    assert ARTIFACT_NAME_SCANNER in {path.name for path in paths}
    found = {path.name: module_findings(path.name, _source(path)) for path in paths}
    assert all(not items for items in found.values()), found


@pytest.mark.parametrize("name, source", [("test_phase10_api_other.py", "ROOT = 'artifacts/phase8'\n"),
                                          (ARTIFACT_NAME_SCANNER, "import run_synthetic_api\n"),
                                          (ARTIFACT_NAME_SCANNER, "from src.api import serve\n")],
                         ids=["another-module-names-the-folder", "scanner-names-the-launcher",
                              "scanner-imports-the-serve-module"])
def test_the_artifact_marker_exception_hides_nothing_else(name, source):
    assert module_findings(name, source)


def test_the_scanner_may_name_the_artifacts_folder():
    assert module_violations("x = 'artifacts/'\n") == ["artifacts folder"]
    assert module_findings(ARTIFACT_NAME_SCANNER, "x = 'artifacts/'\n") == []


@pytest.mark.parametrize("source", PLANTED_TEST_MODULES)
def test_each_planted_test_module_violation_is_refused(source):
    assert module_violations(source), source


def _assigned_constant(source, name):
    for node in ast.walk(ast.parse(source)):
        if (isinstance(node, ast.Assign) and any(isinstance(target, ast.Name) and target.id == name
                                                 for target in node.targets)
                and isinstance(node.value, ast.Constant)):
            return node.value.value
    return None


def test_the_launcher_binds_the_address_of_the_api_constants_which_is_the_loopback_address():
    assert _assigned_constant(_source(API / CONSTANTS), "HOST") == LOOPBACK
    tree = ast.parse(_source(LAUNCHER))
    imported = {(node.module, alias.name) for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)
                for alias in node.names}
    assert (f"{PACKAGE}.constants", "HOST") in imported
    runs_ = [node for node in ast.walk(tree) if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
             and node.func.attr == "run"]
    assert len(runs_) == 1
    hosts = [keyword.value for keyword in runs_[0].keywords if keyword.arg == "host"]
    assert len(hosts) == 1 and isinstance(hosts[0], ast.Name) and hosts[0].id == "HOST"


@pytest.fixture(scope="module")
def served(tmp_path_factory):
    world = api.world(tmp_path_factory.mktemp("purity"))
    app = create_app(repository_root=world["root"], config_source=world["config"],
                     refit_manifest_path=world["manifest"], calibrator_path=world["calibrator"],
                     goods_field=api.GOODS, comparison_fields=(api.CREDIT, api.GOODS))
    assert app.state.start.ready, app.state.start.reasons
    return {"state": app.state.start, "client": TestClient(app)}


def whatif_body(state) -> bytes:
    value = demo_profiles.edit_values(state.whatif, state.cells.income_field)["W4 mid"]
    return json.dumps({"edits": [{"field": state.cells.income_field, "value": value}]}).encode("utf-8")


def spies(monkeypatch) -> dict:
    calls = {"composition": [], "points": [], "scenario": []}
    composition, points, scenario = runs.phase6_composition, whatif.field_points, whatif.run_scenario

    def spy_composition(entry, rows, **options):
        output = composition(entry, rows, **options)
        calls["composition"].append({"rows": rows, "output": output})
        return output

    def spy_points(entry, evaluation, rows, fields, **options):
        calls["points"].append({"evaluation": evaluation, "rows": rows, "fields": list(fields)})
        return points(entry, evaluation, rows, fields, **options)

    def spy_scenario(entry, base_row, edits, **options):
        calls["scenario"].append({"base_row": base_row})
        return scenario(entry, base_row, edits, **options)

    monkeypatch.setattr(runs, "phase6_composition", spy_composition)
    monkeypatch.setattr(whatif, "field_points", spy_points)
    monkeypatch.setattr(whatif, "run_scenario", spy_scenario)
    return calls


@pytest.mark.parametrize("identifier", [key for key, _, _ in constants.PROFILES])
def test_each_assessment_calls_the_composition_once_and_the_field_points_once(served, monkeypatch, identifier):
    state = served["state"]
    calls = spies(monkeypatch)
    reply = served["client"].get(f"{constants.PREFIX}/applications/{identifier}/assessment")
    assert reply.status_code == 200
    assert len(calls["composition"]) == 1 and len(calls["points"]) == 1 and calls["scenario"] == []
    composition, points = calls["composition"][0], calls["points"][0]
    assert composition["rows"] is state.profiles[identifier] and points["rows"] is composition["rows"]
    assert points["evaluation"] is composition["output"]
    assert points["fields"] == list(state.whatif["editable"])


@pytest.mark.parametrize("identifier", [key for key, _, _ in constants.PROFILES])
def test_each_whatif_request_calls_the_engine_once_with_its_stored_row(served, monkeypatch, identifier):
    state = served["state"]
    calls = spies(monkeypatch)
    reply = served["client"].post(f"{constants.PREFIX}/applications/{identifier}/whatif", content=whatif_body(state))
    assert reply.status_code in (200, 422)
    assert len(calls["scenario"]) == 1 and calls["scenario"][0]["base_row"] is state.profiles[identifier]


@pytest.mark.parametrize("identifier", ["demo-x", "DEMO-A", "1", "demo-a-"])
def test_an_identifier_outside_the_store_calls_no_engine(served, monkeypatch, identifier):
    calls = spies(monkeypatch)
    client = served["client"]
    assert client.get(f"{constants.PREFIX}/applications/{identifier}/assessment").status_code == 404
    reply = client.post(f"{constants.PREFIX}/applications/{identifier}/whatif", content=whatif_body(served["state"]))
    assert reply.status_code == 404
    assert calls == {"composition": [], "points": [], "scenario": []}


def test_a_malformed_request_body_calls_no_engine(served, monkeypatch):
    calls = spies(monkeypatch)
    reply = served["client"].post(f"{constants.PREFIX}/applications/demo-a/whatif", content=b"[]")
    assert reply.status_code == 400 and calls["scenario"] == []


def _refuse(*arguments, **options):
    raise AssertionError("socket access")


def test_the_test_client_opens_no_socket(served, monkeypatch):
    client, state = served["client"], served["state"]

    def requests():
        return [client.get(f"{constants.PREFIX}/health"),
                client.get(f"{constants.PREFIX}/applications/demo-a/assessment"),
                client.post(f"{constants.PREFIX}/applications/demo-a/whatif", content=whatif_body(state))]

    # One round before the patch, so every library the client imports lazily is already loaded.
    before = requests()
    for attribute in ("connect", "connect_ex", "bind"):
        monkeypatch.setattr(socket.socket, attribute, _refuse)
    monkeypatch.setattr(socket, "create_connection", _refuse)
    after = requests()
    assert [reply.status_code for reply in after] == [200, 200, 200]
    assert [reply.content for reply in after] == [reply.content for reply in before]
