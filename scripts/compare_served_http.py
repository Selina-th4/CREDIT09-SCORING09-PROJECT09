"""Compare what a running scoring service and the interface's What-if route answer with the oracle's expected answers.

The expected answers come from the oracle's own calls on the committed inputs, never from a state the service built for
itself. The service layer is asked over loopback for each What-if fixture and each served profile's assessment; the
interface layer is asked for each What-if fixture through the proxy route. Each decoded body is compared exactly,
floats included, on the keys the oracle states.

Printed lines hold only an identifier and a result from a closed list of words, and the totals; no body, value or hash.
The module starts no service and opens no server socket: both transports are plain callables
``(method, path, body) -> (status, bytes)``.
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from src.explain import locked_model, whatif
from src.pipeline import api_oracle, demo_profiles, display_labels, scoring_runs
from src.pipeline import whatif_runs as runs

EQUAL = "equal"
STATUS_DIFFERS = "status-differs"
BODY_DIFFERS = "body-differs"
LAYERS_DIFFER = "layers-differ"
OUTCOME_DIFFERS = "outcome-differs"
NO_ANSWER = "no-answer"
NOT_JSON = "not-json"
REASONS = (EQUAL, STATUS_DIFFERS, BODY_DIFFERS, LAYERS_DIFFER, OUTCOME_DIFFERS, NO_ANSWER, NOT_JSON)

LOOPBACK, INTERFACE = "loopback", "interface"
FIXTURES, ASSESSMENTS = "fixtures", "assessments"
# The keys of a body the oracle states; the keys around them belong to the envelope.
COMPARED_KEYS = ("status", "refusals", "warnings", "result")
# Identifier of each served profile, by the fixture base it is built from.
PROFILE_IDS = {demo_profiles.B1: "demo-a", demo_profiles.B2: "demo-b", demo_profiles.B3: "demo-c"}
GOODS_FIELD = "AMT_GOODS_PRICE"
LOOPBACK_HOST = "127.0.0.1"
DEFAULT_SERVICE_BASE = "http://127.0.0.1:8000/api/v1"
DEFAULT_INTERFACE_BASE = "http://127.0.0.1:3000"
LINES_NAME = "compared-lines.txt"
# Folders whose content a cloud service may copy elsewhere.
SYNCED_FOLDERS = ("Desktop", "Documents", "iCloud Drive", "Mobile Documents", "Dropbox", "OneDrive")

ADDRESS_NOT_LOOPBACK = "address-not-loopback"
RUN_ROOT_NOT_ABSOLUTE = "run-root-not-absolute"
RUN_ROOT_EXISTS = "run-root-exists"
RUN_ROOT_PARENT_MISSING = "run-root-parent-missing"
RUN_ROOT_IN_REPOSITORY = "run-root-in-repository"
RUN_ROOT_IN_SYNCED_FOLDER = "run-root-in-synced-folder"
MERGED_GRADES_NOT_EXPECTED = "merged-grades-not-expected"


class CompareRefused(Exception):
    """An argument or an input is refused before anything is asked of a service."""

    def __init__(self, reasons):
        super().__init__(", ".join(reasons))
        self.reasons = list(reasons)


def same(left, right) -> bool:
    """Return whether two decoded bodies are equal: numbers by value, a boolean only to a boolean."""
    if isinstance(left, bool) or isinstance(right, bool):
        return isinstance(left, bool) and isinstance(right, bool) and left == right
    if isinstance(left, dict):
        return isinstance(right, dict) and left.keys() == right.keys() and all(same(left[key], right[key]) for key in left)
    if isinstance(left, list):
        return isinstance(right, list) and len(left) == len(right) and all(same(a, b) for a, b in zip(left, right))
    if isinstance(left, (int, float)):
        return isinstance(right, (int, float)) and left == right
    return left == right


def http_transport(base, *, timeout=120.0):
    """Return the transport of one loopback address; any other address is refused."""
    parts = urllib.parse.urlsplit(base)
    if parts.scheme != "http" or parts.hostname != LOOPBACK_HOST or parts.query or parts.fragment:
        raise CompareRefused([ADDRESS_NOT_LOOPBACK])
    root = base.rstrip("/")
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))

    def call(method, path, body):
        headers = {"accept": "application/json"}
        if body is not None:
            headers["content-type"] = "application/json"
        request = urllib.request.Request(root + path, data=body, method=method, headers=headers)
        try:
            with opener.open(request, timeout=timeout) as reply:
                return reply.status, reply.read()
        except urllib.error.HTTPError as error:
            return error.code, error.read()

    return call


def _ask(transport, method, path, body=None):
    """Return (status, content) or None when the transport could not reach an answer."""
    try:
        return transport(method, path, body)
    except OSError:
        return None


def _decode(content):
    try:
        return json.loads(content.decode("utf-8")), True
    except (UnicodeDecodeError, ValueError, RecursionError):
        return None, False


def _compared(decoded) -> dict:
    return {key: decoded.get(key) for key in COMPARED_KEYS}


def _status_of(expected_body) -> int:
    return 200 if expected_body["status"] == whatif.EVALUATED else 422


def _request(edits) -> bytes:
    if isinstance(edits, list):
        edits = [{"field": field, "value": value} for field, value in edits]
    return json.dumps({"edits": edits}).encode("utf-8")


def _service_result(answer, expected_status, expected_body):
    """Return (result word, decoded full body or None) of one service answer."""
    if answer is None:
        return NO_ANSWER, None
    status, content = answer
    decoded, parsed = _decode(content)
    if not parsed or not isinstance(decoded, dict):
        return NOT_JSON, None
    if status != expected_status:
        return STATUS_DIFFERS, decoded
    return (EQUAL if same(_compared(decoded), expected_body) else BODY_DIFFERS), decoded


def _interface_result(answer, expected_status, expected_body, service_body):
    if answer is None:
        return NO_ANSWER
    decoded, parsed = _decode(answer[1])
    if not parsed or not isinstance(decoded, dict):
        return NOT_JSON
    if decoded.get("outcome") != "response" or not isinstance(decoded.get("body"), dict):
        return OUTCOME_DIFFERS
    if decoded.get("httpStatus") != expected_status:
        return STATUS_DIFFERS
    if not same(_compared(decoded["body"]), expected_body):
        return BODY_DIFFERS
    return EQUAL if service_body is None or same(decoded["body"], service_body) else LAYERS_DIFFER


def _total(layer, kind, results) -> str:
    return f"{layer} {kind} {EQUAL} {sum(1 for word in results if word == EQUAL)} of {len(results)}"


def compare_served(outcome, *, service, interface) -> dict:
    """Ask both transports for every fixture that has an expected body and every assessment; return the printed lines.

    The result holds ``lines`` (identifier and result word per item, then the total of each group) and ``all_equal``.
    """
    lines = []
    served = [item for item in outcome["fixtures"] if item["body"] is not None]
    service_bodies, loopback, through = {}, [], []
    for item in served:
        identifier = PROFILE_IDS[item["base"]]
        body = _request(item["edits"])
        expected_status = _status_of(item["body"])
        word, decoded = _service_result(_ask(service, "POST", f"/applications/{identifier}/whatif", body),
                                        expected_status, item["body"])
        service_bodies[item["id"]] = decoded
        loopback.append(word)
        lines.append(f"{LOOPBACK} {item['id']}: {word}")
    lines.append(_total(LOOPBACK, FIXTURES, loopback))
    assessments = []
    for item in outcome["assessments"]:
        identifier = PROFILE_IDS[item["base"]]
        word, _ = _service_result(_ask(service, "GET", f"/applications/{identifier}/assessment"),
                                  item["status_code"], item["body"])
        assessments.append(word)
        lines.append(f"{LOOPBACK} {ASSESSMENTS} {identifier}: {word}")
    lines.append(_total(LOOPBACK, ASSESSMENTS, assessments))
    for item in served:
        identifier = PROFILE_IDS[item["base"]]
        word = _interface_result(_ask(interface, "POST", f"/api/ho-so/{identifier}/kich-ban", _request(item["edits"])),
                                 _status_of(item["body"]), item["body"], service_bodies[item["id"]])
        through.append(word)
        lines.append(f"{INTERFACE} {item['id']}: {word}")
    lines.append(_total(INTERFACE, FIXTURES, through))
    words = [*loopback, *assessments, *through]
    return {"lines": lines, "all_equal": bool(words) and all(word == EQUAL for word in words)}


def expected_outcome(repository_root, config_source, refit_manifest_path, calibrator_path, goods_field) -> dict:
    """Return the oracle's expectations from inputs it loads by its own calls on the committed repository."""
    entry = locked_model.load_locked_entry(repository_root, refit_manifest_path, calibrator_path)
    phase6 = scoring_runs.phase6_tokens(repository_root)
    cells = scoring_runs.compare_with_tokens(scoring_runs.config_cells(config_source), phase6)
    cut_points = scoring_runs.committed_cut_points(config_source, phase6)
    if scoring_runs.committed_grade_map(config_source, phase6) is not None:
        raise CompareRefused([MERGED_GRADES_NOT_EXPECTED])
    phase5 = locked_model.phase5_tokens(repository_root)
    cells_w = runs.compare_whatif_cells(config_source, runs.phase7_tokens(repository_root), with_ends=True)
    tables = display_labels.check_documents(repository_root)
    return api_oracle.oracle(entry, cells=cells, cut_points=cut_points, tau=phase5["tau"], k=phase5["k"],
                             whatif_cells=cells_w, entries=runs.feature_contract_entries(repository_root),
                             tables=tables, goods_field=goods_field, non_predictors=runs.NON_PREDICTORS)


def check_run_root(run_root, repository_root) -> Path:
    """Return the run root when it is absolute, absent, beside an existing folder and outside the repository and the
    folders a cloud service copies; refuse it otherwise."""
    path = Path(run_root)
    if not path.is_absolute():
        raise CompareRefused([RUN_ROOT_NOT_ABSOLUTE])
    if path.exists():
        raise CompareRefused([RUN_ROOT_EXISTS])
    if not path.parent.is_dir():
        raise CompareRefused([RUN_ROOT_PARENT_MISSING])
    resolved, repository = path.parent.resolve() / path.name, Path(repository_root).resolve()
    if repository == resolved or repository in resolved.parents:
        raise CompareRefused([RUN_ROOT_IN_REPOSITORY])
    if any(part in SYNCED_FOLDERS for part in resolved.parts):
        raise CompareRefused([RUN_ROOT_IN_SYNCED_FOLDER])
    return path


def compare_run(*, repository_root, config_source, refit_manifest_path, calibrator_path, goods_field, run_root,
                service_base, interface_base, transports=None) -> dict:
    """Check the arguments, build the expectations, compare both layers and write the printed lines into the new run
    folder. ``transports`` is a (service, interface) pair of callables; the default pair talks to the two addresses."""
    path = check_run_root(run_root, repository_root)
    if transports is None:
        transports = (http_transport(service_base), http_transport(interface_base))
    outcome = expected_outcome(repository_root, config_source, refit_manifest_path, calibrator_path, goods_field)
    result = compare_served(outcome, service=transports[0], interface=transports[1])
    path.mkdir()
    (path / LINES_NAME).write_text("\n".join(result["lines"]) + "\n", encoding="utf-8")
    return result


def main(argv=None) -> int:
    """Print the lines and return 0 when every one is equal, 1 when any differs, 2 on a refusal or an error."""
    from src import config

    parser = argparse.ArgumentParser(prog="compare_served_http", description="Compare the served answers with the oracle.")
    parser.add_argument("--repository-root", required=True, type=Path)
    parser.add_argument("--refit-manifest", required=True, type=Path)
    parser.add_argument("--calibrator", required=True, type=Path)
    parser.add_argument("--run-root", required=True, type=Path)
    parser.add_argument("--service-base", default=DEFAULT_SERVICE_BASE)
    parser.add_argument("--interface-base", default=DEFAULT_INTERFACE_BASE)
    arguments = parser.parse_args(argv)
    try:
        result = compare_run(repository_root=arguments.repository_root, config_source=config,
                             refit_manifest_path=arguments.refit_manifest, calibrator_path=arguments.calibrator,
                             goods_field=GOODS_FIELD, run_root=arguments.run_root,
                             service_base=arguments.service_base, interface_base=arguments.interface_base)
    except CompareRefused as refused:
        print(f"REFUSED: {', '.join(refused.reasons)}")
        return 2
    except Exception as error:  # noqa: BLE001
        # Only the type is printed: the message of an unexpected exception could quote a value or a path.
        print(f"ERROR: {type(error).__name__}")
        return 2
    print("\n".join(result["lines"]))
    return 0 if result["all_equal"] else 1


if __name__ == "__main__":
    sys.exit(main())
