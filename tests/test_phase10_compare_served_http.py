import ast
import importlib.util
import inspect
import json
import math
import re
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from src.api import constants
from src.api.app import create_app
from src.explain import locked_model

ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "scripts" / "compare_served_http.py"
FIXTURE = "F-03"
FIXTURE_COUNT, ASSESSMENT_COUNT = 40, 3
ITEM_COUNT = 2 * FIXTURE_COUNT + ASSESSMENT_COUNT
FORBIDDEN_IMPORTS = ("socket", "socketserver", "http.server", "uvicorn")
FORBIDDEN_TEXT = ("app.state", "create_app", "src.api", "uvicorn", "socketserver", "HTTPServer")
PLANTED_IMPORTS = (
    "from src.api import constants\n",
    "import src.api.app\n",
    "from src import api\n",
    "import socket\n",
    "from http.server import HTTPServer\n",
    "import uvicorn\n",
)


def _load(name, path):
    # Loaded by file path: under --import-mode=importlib neither package is importable by name.
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, path)
        module = importlib.util.module_from_spec(spec)
        sys.modules[name] = module
        spec.loader.exec_module(module)
    return sys.modules[name]


api = _load("api_synthetic", Path(__file__).with_name("api_synthetic.py"))
compare = _load("compare_served_http", MODULE_PATH)


def build(world):
    return create_app(repository_root=world["root"], config_source=world["config"],
                      refit_manifest_path=world["manifest"], calibrator_path=world["calibrator"],
                      goods_field=api.GOODS, comparison_fields=(api.CREDIT, api.GOODS))


def transport_of(client):
    def call(method, path, body):
        reply = client.request(method, constants.PREFIX + path, content=body)
        return reply.status_code, reply.content

    return call


def interface_of(service):
    """Return a transport that answers the proxy route's way: an outcome record around the service's own answer."""
    def call(method, path, body):
        found = re.fullmatch(r"/api/ho-so/([^/]+)/kich-ban", path)
        assert method == "POST" and found, path
        status, content = service("POST", f"/applications/{found[1]}/whatif", body)
        return 200, json.dumps({"outcome": "response", "httpStatus": status, "body": json.loads(content)}).encode("utf-8")

    return call


def request_bytes(edits) -> bytes:
    if isinstance(edits, list):
        edits = [{"field": field, "value": value} for field, value in edits]
    return json.dumps({"edits": edits}).encode("utf-8")


def alter_first(node, matches, change) -> bool:
    items = enumerate(node) if isinstance(node, list) else list(node.items()) if isinstance(node, dict) else ()
    for key, item in items:
        if matches(item):
            node[key] = change(item)
            return True
        if alter_first(item, matches, change):
            return True
    return False


def is_float(item) -> bool:
    return isinstance(item, float) and math.isfinite(item) and not item.is_integer()


def edit_body(edit, *, inner=None):
    """Return a change of an answer that decodes it, applies ``edit`` to the body (or to ``inner`` of it) and encodes it."""
    def change(status, content):
        decoded = json.loads(content)
        edit(decoded if inner is None else decoded[inner])
        return status, json.dumps(decoded).encode("utf-8")

    return change


def tampered(transport, selector, change):
    def call(method, path, body):
        status, content = transport(method, path, body)
        return change(status, content) if selector(method, path, body) else (status, content)

    return call


def one_float_up(decoded):
    assert alter_first(decoded["result"], is_float, lambda item: math.nextafter(item, math.inf))


def one_bool_to_integer(decoded):
    assert alter_first(decoded["result"], lambda item: isinstance(item, bool), int)


def add_key(decoded):
    decoded["extra"] = 1


def add_result_key(decoded):
    decoded["result"]["extra"] = 1


def remove_warnings(decoded):
    del decoded["warnings"]


def no_answer(status, content):
    raise OSError("no answer")


@pytest.fixture(scope="module")
def world(tmp_path_factory):
    return api.world(tmp_path_factory.mktemp("compare-served"))


@pytest.fixture(scope="module")
def client(world):
    return TestClient(build(world))


@pytest.fixture(scope="module")
def outcome(world):
    return compare.expected_outcome(world["root"], world["config"], world["manifest"], world["calibrator"], api.GOODS)


@pytest.fixture(scope="module")
def service(client):
    return transport_of(client)


@pytest.fixture(scope="module")
def target(outcome):
    """The identifier, request body and fixture id the faults are planted into."""
    item = next(entry for entry in outcome["fixtures"] if entry["id"] == FIXTURE)
    return compare.PROFILE_IDS[item["base"]], request_bytes(item["edits"])


def is_total(line) -> bool:
    return f" {compare.EQUAL} " in line and " of " in line


def item_lines(result) -> list:
    return [line for line in result["lines"] if not is_total(line)]


def test_every_layer_is_equal_on_the_synthetic_world(outcome, service):
    result = compare.compare_served(outcome, service=service, interface=interface_of(service))
    assert result["all_equal"] is True
    assert [line for line in result["lines"] if is_total(line)] == [
        f"loopback fixtures equal {FIXTURE_COUNT} of {FIXTURE_COUNT}",
        f"loopback assessments equal {ASSESSMENT_COUNT} of {ASSESSMENT_COUNT}",
        f"interface fixtures equal {FIXTURE_COUNT} of {FIXTURE_COUNT}",
    ]
    lines = item_lines(result)
    assert len(lines) == ITEM_COUNT and all(line.endswith(f": {compare.EQUAL}") for line in lines)


# The third value is the number of lines that stop being equal: a changed body also differs from the one the interface
# layer received for the same request, so its line gives the layers word.
@pytest.mark.parametrize("name, change, word, lost", [
    ("one float one step up", edit_body(one_float_up), compare.BODY_DIFFERS, 2),
    ("an added key", edit_body(add_result_key), compare.BODY_DIFFERS, 2),
    ("a removed key", edit_body(remove_warnings), compare.BODY_DIFFERS, 2),
    ("a boolean written as an integer", edit_body(one_bool_to_integer), compare.BODY_DIFFERS, 2),
    ("another status", lambda status, content: (500, content), compare.STATUS_DIFFERS, 1),
    ("a body that is not JSON", lambda status, content: (status, b"<html>not json</html>"), compare.NOT_JSON, 1),
    ("no answer", no_answer, compare.NO_ANSWER, 1),
])
def test_each_planted_fault_of_the_service_gives_its_word_and_lowers_the_total(
        outcome, service, target, name, change, word, lost):
    identifier, body = target
    faulty = tampered(service, lambda method, path, sent: path == f"/applications/{identifier}/whatif" and sent == body,
                      change)
    result = compare.compare_served(outcome, service=faulty, interface=interface_of(service))
    assert f"loopback {FIXTURE}: {word}" in result["lines"], name
    assert f"loopback fixtures equal {FIXTURE_COUNT - 1} of {FIXTURE_COUNT}" in result["lines"]
    assert result["all_equal"] is False
    assert sum(1 for line in item_lines(result) if line.endswith(f": {compare.EQUAL}")) == ITEM_COUNT - lost
    if lost == 2:
        assert f"interface {FIXTURE}: {compare.LAYERS_DIFFER}" in result["lines"]


@pytest.mark.parametrize("name, change, word", [
    ("one float one step up", edit_body(one_float_up, inner="body"), compare.BODY_DIFFERS),
    ("an added key of the compared keys", edit_body(add_result_key, inner="body"), compare.BODY_DIFFERS),
    ("an added key around them", edit_body(add_key, inner="body"), compare.LAYERS_DIFFER),
    ("another status", edit_body(lambda decoded: decoded.update(httpStatus=500)), compare.STATUS_DIFFERS),
    ("another outcome", lambda status, content: (status, b"{\"outcome\":\"unreachable\"}"), compare.OUTCOME_DIFFERS),
    ("a body that is not JSON", lambda status, content: (status, b"nope"), compare.NOT_JSON),
    ("no answer", no_answer, compare.NO_ANSWER),
])
def test_each_planted_fault_of_the_interface_gives_its_word_and_leaves_the_loopback_layer_equal(
        outcome, service, target, name, change, word):
    identifier, body = target
    faulty = tampered(interface_of(service),
                      lambda method, path, sent: path == f"/api/ho-so/{identifier}/kich-ban" and sent == body, change)
    result = compare.compare_served(outcome, service=service, interface=faulty)
    assert f"interface {FIXTURE}: {word}" in result["lines"], name
    assert f"interface fixtures equal {FIXTURE_COUNT - 1} of {FIXTURE_COUNT}" in result["lines"]
    assert f"loopback fixtures equal {FIXTURE_COUNT} of {FIXTURE_COUNT}" in result["lines"]
    assert result["all_equal"] is False


def test_two_swapped_identifiers_are_seen(outcome, service, target):
    identifier, body = target
    other = next(item for item in compare.PROFILE_IDS.values() if item != identifier)

    def swapped(method, path, sent):
        if path == f"/applications/{identifier}/whatif" and sent == body:
            path = f"/applications/{other}/whatif"
        return service(method, path, sent)

    result = compare.compare_served(outcome, service=swapped, interface=interface_of(service))
    line = next(item for item in result["lines"] if item.startswith(f"loopback {FIXTURE}:"))
    assert not line.endswith(compare.EQUAL) and result["all_equal"] is False


def test_a_service_whose_start_state_is_wrong_is_seen_by_the_oracle_on_its_own_inputs(world, outcome, monkeypatch):
    original = locked_model.phase5_tokens
    with monkeypatch.context() as patch:
        # One reason code fewer per side: every evaluated body changes, and the start still passes.
        patch.setattr(locked_model, "phase5_tokens", lambda root: {**original(root), "k": original(root)["k"] - 1})
        faulty = transport_of(TestClient(build(world)))
    result = compare.compare_served(outcome, service=faulty, interface=interface_of(faulty))
    assert result["all_equal"] is False
    assert any(line.endswith(compare.BODY_DIFFERS) for line in item_lines(result))


def test_the_printed_lines_hold_identifiers_and_words_only(outcome, service):
    result = compare.compare_served(outcome, service=service, interface=interface_of(service))
    for line in result["lines"]:
        assert not re.search(r"\d{3,}|\d+\.\d+|[0-9a-f]{40}", line), line
    words = {line.rsplit(": ", 1)[1] for line in item_lines(result)}
    assert words <= set(compare.REASONS)


def test_a_run_writes_its_printed_lines_into_a_new_folder_and_refuses_a_second_run_there(world, service, tmp_path):
    run_root = tmp_path / "run"
    options = {"repository_root": world["root"], "config_source": world["config"],
               "refit_manifest_path": world["manifest"], "calibrator_path": world["calibrator"],
               "goods_field": api.GOODS, "run_root": run_root, "service_base": compare.DEFAULT_SERVICE_BASE,
               "interface_base": compare.DEFAULT_INTERFACE_BASE, "transports": (service, interface_of(service))}
    result = compare.compare_run(**options)
    assert result["all_equal"] is True
    assert [item.name for item in run_root.iterdir()] == [compare.LINES_NAME]
    assert (run_root / compare.LINES_NAME).read_text(encoding="utf-8") == "\n".join(result["lines"]) + "\n"
    with pytest.raises(compare.CompareRefused) as refused:
        compare.compare_run(**options)
    assert refused.value.reasons == [compare.RUN_ROOT_EXISTS]


def test_a_refused_run_root_stops_before_the_oracle_is_built(world, tmp_path, monkeypatch):
    monkeypatch.setattr(compare, "expected_outcome", lambda *arguments: pytest.fail("the oracle was built"))
    (tmp_path / "Documents").mkdir()
    (tmp_path / "taken").mkdir()
    cases = [
        (Path("relative-run"), compare.RUN_ROOT_NOT_ABSOLUTE),
        (tmp_path / "taken", compare.RUN_ROOT_EXISTS),
        (tmp_path / "absent-parent" / "run", compare.RUN_ROOT_PARENT_MISSING),
        (Path(world["root"]) / "inside-run", compare.RUN_ROOT_IN_REPOSITORY),
        (tmp_path / "Documents" / "run", compare.RUN_ROOT_IN_SYNCED_FOLDER),
    ]
    for run_root, reason in cases:
        with pytest.raises(compare.CompareRefused) as refused:
            compare.compare_run(repository_root=world["root"], config_source=world["config"],
                                refit_manifest_path=world["manifest"], calibrator_path=world["calibrator"],
                                goods_field=api.GOODS, run_root=run_root, service_base=compare.DEFAULT_SERVICE_BASE,
                                interface_base=compare.DEFAULT_INTERFACE_BASE)
        assert refused.value.reasons == [reason], run_root


@pytest.mark.parametrize("base", ["http://10.0.0.1:8000", "http://localhost:8000", "https://127.0.0.1:8000",
                                  "http://127.0.0.1:8000?x=1", "ftp://127.0.0.1"])
def test_an_address_that_is_not_the_loopback_one_is_refused(base):
    with pytest.raises(compare.CompareRefused) as refused:
        compare.http_transport(base)
    assert refused.value.reasons == [compare.ADDRESS_NOT_LOOPBACK]


@pytest.mark.parametrize("base", [compare.DEFAULT_SERVICE_BASE, compare.DEFAULT_INTERFACE_BASE, "http://127.0.0.1:9"])
def test_a_loopback_address_gives_a_transport_that_opens_nothing_until_it_is_called(base):
    assert callable(compare.http_transport(base))


@pytest.mark.parametrize("left, right, expected", [
    (1, 1.0, True), (0.1, 0.1, True), (None, None, True), ("a", "a", True), ([1, {"a": True}], [1.0, {"a": True}], True),
    (True, 1, False), (1, True, False), (False, 0, False), (0.1, math.nextafter(0.1, 1), False),
    ({"a": 1}, {"a": 1, "b": 2}, False), ([1], [1, 2], False), ("1", 1, False), (None, 0, False),
])
def test_two_bodies_are_the_same_only_when_every_value_is(left, right, expected):
    assert compare.same(left, right) is expected


def _imports(source) -> list:
    found = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            found += [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            module = node.module or ""
            found.append(module)
            found += [f"{module}.{alias.name}" for alias in node.names]
    return found


def _refused_imports(source) -> list:
    return [name for name in _imports(source)
            if name == "src.api" or name.startswith("src.api.")
            or any(name == item or name.startswith(item + ".") for item in FORBIDDEN_IMPORTS)]


@pytest.mark.parametrize("source", PLANTED_IMPORTS)
def test_each_planted_import_is_refused(source):
    assert _refused_imports(source), source


def test_the_module_imports_nothing_of_the_api_package_and_no_server_and_names_no_start_state():
    source = MODULE_PATH.read_text(encoding="utf-8")
    assert _refused_imports(source) == []
    assert [name for name in FORBIDDEN_TEXT if name in source] == []


def test_the_module_takes_its_transports_as_required_keyword_arguments():
    parameters = inspect.signature(compare.compare_served).parameters
    assert all(parameters[name].kind is inspect.Parameter.KEYWORD_ONLY and parameters[name].default is inspect.Parameter.empty
               for name in ("service", "interface"))
    run_root = inspect.signature(compare.compare_run).parameters["run_root"]
    assert run_root.kind is inspect.Parameter.KEYWORD_ONLY and run_root.default is inspect.Parameter.empty


def _fake_run(result=None, error=None):
    def run(**options):
        if error is not None:
            raise error
        return result

    return run


COMMAND = ["--repository-root", "r", "--refit-manifest", "m", "--calibrator", "c", "--run-root", "/n/run"]


@pytest.mark.parametrize("all_equal, code", [(True, 0), (False, 1)])
def test_the_command_prints_the_lines_and_returns_zero_only_when_every_line_is_equal(monkeypatch, capsys, all_equal, code):
    monkeypatch.setattr(compare, "compare_run", _fake_run({"lines": ["loopback F-01: equal"], "all_equal": all_equal}))
    assert compare.main(COMMAND) == code
    assert capsys.readouterr().out == "loopback F-01: equal\n"


@pytest.mark.parametrize("error, printed", [
    (compare.CompareRefused([compare.RUN_ROOT_EXISTS]), f"REFUSED: {compare.RUN_ROOT_EXISTS}\n"),
    (ValueError("a detail that must not be shown"), "ERROR: ValueError\n"),
])
def test_the_command_prints_the_refusal_or_the_error_type_and_returns_two(monkeypatch, capsys, error, printed):
    monkeypatch.setattr(compare, "compare_run", _fake_run(error=error))
    assert compare.main(COMMAND) == 2
    assert capsys.readouterr().out == printed
