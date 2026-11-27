"""The check run of the API: the demo fixtures and the assessment of each served profile through the API in process,
compared with the spec and with the oracle.

The service is built by the application factory on the entry named by the paths, so its start checks run first; the
oracle computes each expected response by direct engine calls. One line per fixture and per assessment and their two
totals are written once with a run manifest under ``<artifacts root>/phase8/step-8-3/<run id>``; only ``equal`` or a
reason is printed.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from fastapi.testclient import TestClient

from src import config
from src.api import constants
from src.api.app import create_app
from src.explain import whatif
from src.explain.locked_model import ExplanationRefused, sha256_bytes
from src.explain.whatif import WhatifRefused
from src.models import artifacts
from src.models.opening import OpeningRefused
from src.pipeline import api_oracle, whatif_runs
from src.pipeline.demo_profiles import ProfileRefused
from src.scoring.assessment import ScoringRefused

PHASE_DIRECTORY, STEP = "phase8", "step-8-3"
CHECK_RUN_ID = "step83-api-check-01"
RUN_ID = re.compile(r"step83-api-check-[0-9]{2}")
CHECK_NAME = "check.json"
CHECK_RUN_KIND = "phase8-api-check"
EQUAL = "equal"
ASSESSMENT = "assessment"
BODY_KEYS = ("status", "refusals", "warnings", "result")
STATUS_DIFFERS = "status-differs-from-the-spec"
CODES_DIFFER = "codes-differ-from-the-spec"
HTTP_STATUS_DIFFERS = "http-status-differs"
BODY_DIFFERS = "body-differs-from-the-oracle"
ORDER_DIFFERS = "order-differs-from-the-start"
REFUSALS = (WhatifRefused, ScoringRefused, ExplanationRefused, OpeningRefused, ProfileRefused,
            api_oracle.FixtureRefused)


class CheckRefused(Exception):
    """The check run cannot run; only reason codes are carried."""

    def __init__(self, reasons):
        super().__init__(", ".join(reasons))
        self.reasons = list(reasons)


def run_directory(artifacts_root, run_id) -> Path:
    if RUN_ID.fullmatch(run_id or "") is None:
        raise CheckRefused(["run-id-malformed"])
    directory = Path(artifacts_root) / PHASE_DIRECTORY / STEP / run_id
    if directory.exists():
        raise CheckRefused(["run-directory-exists"])
    return directory


def request_body(edits) -> bytes:
    """Return the What-if request body of a fixture; NaN and infinity are written as the reader's tokens."""
    if isinstance(edits, list):
        edits = [{"field": field, "value": value} for field, value in edits]
    return json.dumps({"edits": edits}).encode("utf-8")


def _reply_reasons(reply, status_code, body) -> list:
    reasons = [] if reply.status_code == status_code else [HTTP_STATUS_DIFFERS]
    content = reply.json()
    if ({key: content.get(key) for key in BODY_KEYS} != body or content.get("simulated") is not True
            or content.get("statement") != whatif.STATEMENT):
        reasons.append(BODY_DIFFERS)
    return reasons


def fixture_line(fixture, client, identifiers) -> str:
    """Return ``equal`` or the reasons a fixture differs from the spec or its API response from the oracle."""
    reasons = []
    if fixture["outcome_status"] != fixture["status"]:
        reasons.append(STATUS_DIFFERS)
    if fixture["codes"] != fixture["expected"]:
        reasons.append(CODES_DIFFER)
    if fixture["body"] is not None:
        reply = client.post(f"{constants.PREFIX}/applications/{identifiers[fixture['base']]}/whatif",
                            content=request_body(fixture["edits"]))
        status_code = 200 if fixture["outcome_status"] == whatif.EVALUATED else 422
        reasons += _reply_reasons(reply, status_code, fixture["body"])
    return ", ".join(reasons) or EQUAL


def assessment_line(expected, client, identifier) -> str:
    """Return ``equal`` or the reasons the assessment response of one profile differs from the oracle."""
    reply = client.get(f"{constants.PREFIX}/applications/{identifier}/assessment")
    return ", ".join(_reply_reasons(reply, expected["status_code"], expected["body"])) or EQUAL


def check_run(repository_root, artifacts_root, run_id=CHECK_RUN_ID, *, refit_manifest_path, calibrator_path,
              config_source, goods_field=constants.GOODS_FIELD, comparison_fields=constants.COMPARISON_FIELDS) -> dict:
    """Check each fixture against the spec and each API response against the oracle; write the lines once."""
    directory = run_directory(artifacts_root, run_id)
    app = create_app(repository_root=repository_root, config_source=config_source,
                     refit_manifest_path=refit_manifest_path, calibrator_path=calibrator_path, goods_field=goods_field,
                     comparison_fields=comparison_fields)
    state = app.state.start
    if not state.ready:
        raise CheckRefused([item["code"] for item in state.reasons])
    expected = api_oracle.oracle(state.entry, cells=state.cells, cut_points=state.cut_points, tau=state.tau, k=state.k,
                                 whatif_cells=state.whatif, entries=whatif_runs.feature_contract_entries(repository_root),
                                 tables=state.labels, goods_field=goods_field, non_predictors=whatif_runs.NON_PREDICTORS)
    if expected["order"] != state.order:
        raise CheckRefused([ORDER_DIFFERS])
    identifiers = {base: identifier for identifier, _, base in constants.PROFILES}
    client = TestClient(app)
    lines, records, equal = [], [], 0
    for fixture in expected["fixtures"]:
        line = fixture_line(fixture, client, identifiers)
        lines.append(f"{fixture['id']}: {line}")
        records.append({"fixture": fixture["id"], "line": line})
        equal += int(line == EQUAL)
    lines.append(f"{EQUAL} {equal} of {len(expected['fixtures'])}")
    by_base = {item["base"]: item for item in expected["assessments"]}
    assessment_records, assessment_equal = [], 0
    for identifier, _, base in constants.PROFILES:
        line = assessment_line(by_base[base], client, identifier)
        lines.append(f"{ASSESSMENT} {identifier}: {line}")
        assessment_records.append({"profile": identifier, "line": line})
        assessment_equal += int(line == EQUAL)
    lines.append(f"{ASSESSMENT} {EQUAL} {assessment_equal} of {len(constants.PROFILES)}")
    manifest = {"run_kind": CHECK_RUN_KIND, "run_id": run_id, "code_commit": state.commit}
    payload = artifacts.canonical_json({"fixtures": records, "total": lines[len(records)],
                                        "assessments": assessment_records, "assessment_total": lines[-1]})
    directory.mkdir(parents=True)
    with open(directory / CHECK_NAME, "xb") as handle:
        handle.write(payload)
    manifest = {**manifest, "files": {CHECK_NAME: sha256_bytes(payload)}}
    manifest_sha256 = artifacts.write_run_manifest(directory, manifest)
    return {"status": "completed", "lines": lines, "equal": equal, "total": len(expected["fixtures"]),
            "assessment_equal": assessment_equal, "assessment_total": len(constants.PROFILES),
            "manifest_sha256": manifest_sha256, "manifest": manifest}


def main(argv=None) -> int:
    """Run the check and print its lines; return 0 when every line is equal, 1 when one is not, 2 otherwise."""
    parser = argparse.ArgumentParser(prog="api_check_runs", description="The check run of the API.")
    commands = parser.add_subparsers(dest="command", required=True)
    command = commands.add_parser("check")
    command.add_argument("--repository-root", required=True, type=Path)
    command.add_argument("--artifacts-root", required=True, type=Path)
    command.add_argument("--refit-manifest", required=True, type=Path)
    command.add_argument("--calibrator", required=True, type=Path)
    arguments = parser.parse_args(argv)
    try:
        outcome = check_run(arguments.repository_root, arguments.artifacts_root,
                            refit_manifest_path=arguments.refit_manifest, calibrator_path=arguments.calibrator,
                            config_source=config)
    except (CheckRefused, *REFUSALS) as refused:
        print(f"REFUSED: {', '.join(refused.reasons)}")
        return 2
    except Exception as error:  # noqa: BLE001
        # Only the type is shown: the message of an unexpected error could quote a value or a path.
        print(f"ERROR: {type(error).__name__}")
        return 2
    for line in outcome["lines"]:
        print(line)
    every = outcome["equal"] == outcome["total"] and outcome["assessment_equal"] == outcome["assessment_total"]
    return 0 if every else 1


if __name__ == "__main__":
    sys.exit(main())
