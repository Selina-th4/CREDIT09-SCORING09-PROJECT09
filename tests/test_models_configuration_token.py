"""The approval check of the configuration-run token, on a temporary repository and a synthetic study run."""

import hashlib
import json
import os
import subprocess

import pytest

from src.models import artifacts, scorer, tuning

CODE = "OD-P3-9"
STUDY_CODE = "OD-P3-8"
S1_CODE = "OD-P3-1"
OTHER_CODE = "OD-P3-11"
STUDY_RUN = "step34-study-01"
RUN = "step35-os-01"
CONFIGURATION = "OS"
MODELS = ("xgboost", "lightgbm")
PROTOCOL_TEXT = "the protocol\n"
PROTOCOL_SHA = hashlib.sha256(PROTOCOL_TEXT.encode("utf-8")).hexdigest()
CALLERS = (scorer.LAUNCHER, scorer.SCORER)
CASES = {
    "missing": "approval-missing",
    "ambiguous": "approval-ambiguous",
    "revoked": "approval-revoked",
    "stale": "approval-stale",
    "consumed": "approval-consumed",
    "plan-not-committed": "uncommitted-change",
    "protocol-not-committed": "uncommitted-change",
    "slot-open": "s1-open",
}


def _study_token():
    return f"[TUNING APPROVAL: OWNER-APPROVED; RUN: NEXT; PROTOCOL-SHA256: {PROTOCOL_SHA}]"


def _tuned_token():
    return f"[TUNED RUN APPROVAL: OWNER-APPROVED; STUDY-RUN: {STUDY_RUN}; PROTOCOL-SHA256: {PROTOCOL_SHA}]"


def _token(configuration=CONFIGURATION, run=RUN, study=STUDY_RUN, digest=PROTOCOL_SHA):
    return (
        f"[CONFIGURATION RUN APPROVAL: OWNER-APPROVED; CONFIGURATION: {configuration}; RUN: {run}; "
        f"STUDY-RUN: {study}; PROTOCOL-SHA256: {digest}]"
    )


def _row(code, decision, source="source"):
    return f"| {code} | {decision} | {source} |"


def _git(root, *arguments):
    environment = {"PATH": "/usr/bin:/bin", "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull}
    command = ["git", "-C", str(root), "-c", "user.name=test", "-c", "user.email=test@example.invalid", *arguments]
    subprocess.run(command, env=environment, check=True, capture_output=True)


def _repository(tmp_path, rows, s1=True):
    lines = ["# Plan", "", "## 16. Decision record", "", "| ID | Decision | Source |", "|---|---|---|"]
    if s1:
        lines.append(_row(S1_CODE, scorer.S1_TOKEN))
    lines += [_row(STUDY_CODE, _study_token()), *rows]
    lines += ["", "## 17. Version register", "", "| Version | Commit | SHA-256 | Row |", "|---|---|---|---|"]
    lines += [f"| 10 | commit | `{PROTOCOL_SHA}` | {S1_CODE} |", ""]
    root = tmp_path / "repository"
    for relative, text in ((scorer.PLAN_PATH, "\n".join(lines)), (scorer.PROTOCOL_PATH, PROTOCOL_TEXT)):
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    _git(root, "init", "--quiet")
    _git(root, "add", "--", scorer.PLAN_PATH, scorer.PROTOCOL_PATH)
    _git(root, "commit", "--quiet", "-m", "records")
    return root


def _study_manifest(code=STUDY_CODE):
    return {"run_kind": artifacts.STUDY_RUN, "run_id": STUDY_RUN, "approval": {"approval_code": code}}


def study_run(tmp_path, held=(), differing=()):
    """Write a synthetic study run whose manifest lists a T record for every model of ``artifacts.MODELS``; nothing
    else is in it."""
    directory = tmp_path / "step-3-4" / STUDY_RUN
    listed = {}
    for model in artifacts.MODELS:
        (directory / model).mkdir(parents=True)
        oof_sha256 = hashlib.sha256(model.encode("utf-8")).hexdigest()
        record = {
            "model": model, "trial_number": 0, "params": {}, "oof_sha256": oof_sha256,
            "t_status": tuning.HELD_T if model in held else tuning.FINAL,
        }
        payload = artifacts.canonical_json(record)
        (directory / model / artifacts.T_RECORD_NAME).write_bytes(payload)
        listed[f"{model}/{artifacts.T_RECORD_NAME}"] = (
            "0" * 64 if model in differing else artifacts.sha256_bytes(payload)
        )
        listed[artifacts.trial_oof_path(model, 0)] = oof_sha256
    manifest = {
        **_study_manifest(),
        artifacts.MANIFEST_STATE: artifacts.MANIFEST_FINAL,
        "halted": False,
        "launch_status": tuning.COMPLETED_LAUNCH,
        "artifacts": listed,
    }
    (directory / artifacts.MANIFEST_NAME).write_bytes(artifacts.canonical_json(manifest))
    return directory


def _run_manifest(code=CODE, run_id=RUN, **changes):
    return {
        "run_kind": artifacts.CONFIGURATION_RUN,
        "run_id": run_id,
        "configuration": CONFIGURATION,
        "study_run_id": STUDY_RUN,
        "approval": {"approval_code": code},
        artifacts.RUN_END_FIELD: artifacts.run_end_record(),
        "rerun_comparison": scorer.WITHIN_TOLERANCE,
        **changes,
    }


def _arguments(tmp_path, caller, **study):
    arguments = {
        "token_kind": scorer.CONFIGURATION_TOKEN,
        "caller": caller,
        "run_manifests": [],
        "run_id": RUN,
        "study_run_id": STUDY_RUN,
        "configuration": CONFIGURATION,
        "study_manifests": [_study_manifest()],
        "study_directory": study_run(tmp_path, **study),
        "models": list(MODELS),
    }
    if caller == scorer.SCORER:
        arguments["run_manifest"] = _run_manifest()
        arguments["run_manifests"] = [_run_manifest()]
    return arguments


def _check(tmp_path, rows, code=CODE, s1=True, caller=scorer.LAUNCHER, **changes):
    arguments = {**_arguments(tmp_path, caller), **changes}
    return scorer.tuning_approval_check(_repository(tmp_path, rows, s1), code, **arguments)


@pytest.mark.parametrize("caller", CALLERS)
def test_configuration_token_is_approved_when_every_step_passes(tmp_path, caller):
    outcome = _check(tmp_path, [_row(CODE, _token())], caller=caller)
    assert outcome["status"] == scorer.APPROVED
    assert (outcome["configuration"], outcome["run"], outcome["study_run"]) == (CONFIGURATION, RUN, STUDY_RUN)


@pytest.mark.parametrize("case", sorted(CASES))
@pytest.mark.parametrize("caller", CALLERS)
def test_configuration_token_is_blocked_on_each_failed_step(tmp_path, caller, case):
    rows, code, s1 = [_row(CODE, _token())], CODE, True
    arguments = _arguments(tmp_path, caller)
    if case == "missing":
        code = "OD-P3-99"
    elif case == "ambiguous":
        rows.append(rows[-1])
    elif case == "revoked":
        rows.append(_row("OD-P3-10", f"[CONFIGURATION RUN APPROVAL REVOKED: {CODE}]"))
    elif case == "stale":
        rows = [_row(CODE, _token(digest="0" * 64))]
    elif case == "consumed":
        arguments["run_manifests"] = [*arguments["run_manifests"], _run_manifest(run_id="step35-os-00")]
    elif case == "slot-open":
        s1 = False
    root = _repository(tmp_path, rows, s1)
    if case == "plan-not-committed":
        (root / scorer.PLAN_PATH).write_text("changed\n", encoding="utf-8")
    elif case == "protocol-not-committed":
        (root / scorer.PROTOCOL_PATH).write_text("changed\n", encoding="utf-8")
    outcome = scorer.tuning_approval_check(root, code, **arguments)
    assert outcome["status"] == scorer.BLOCKED
    assert CASES[case] in outcome["reasons"]


def test_token_of_one_configuration_never_approves_another(tmp_path):
    outcome = _check(tmp_path, [_row(CODE, _token(configuration="CW"))])
    assert "configuration-mismatch" in outcome["reasons"]


def test_token_naming_another_run_identifier_is_blocked(tmp_path):
    outcome = _check(tmp_path, [_row(CODE, _token(run="step35-os-02"))])
    assert "run-identifier-mismatch" in outcome["reasons"]


def test_token_naming_another_study_run_is_blocked(tmp_path):
    outcome = _check(tmp_path, [_row(CODE, _token(study="step34-study-02"))])
    assert "study-run-mismatch" in outcome["reasons"]


def test_study_manifest_missing_is_blocked(tmp_path):
    outcome = _check(tmp_path, [_row(CODE, _token())], study_manifests=[])
    assert "study-manifest-missing" in outcome["reasons"]


def test_study_manifest_without_a_study_token_is_blocked(tmp_path):
    outcome = _check(tmp_path, [_row(CODE, _token())], study_manifests=[_study_manifest("OD-P3-77")])
    assert "study-manifest-without-token" in outcome["reasons"]


def test_matrix_model_without_a_final_t_is_blocked(tmp_path):
    arguments = _arguments(tmp_path, scorer.LAUNCHER, held=("lightgbm",))
    outcome = scorer.tuning_approval_check(_repository(tmp_path, [_row(CODE, _token())]), CODE, **arguments)
    assert "matrix-model-without-final-t" in outcome["reasons"]


def test_t_record_differing_from_its_manifest_blocks_the_check(tmp_path):
    arguments = _arguments(tmp_path, scorer.LAUNCHER, differing=("xgboost",))
    outcome = scorer.tuning_approval_check(_repository(tmp_path, [_row(CODE, _token())]), CODE, **arguments)
    assert "t-record-differs-from-the-study-manifest" in outcome["reasons"]


def test_t_records_not_given_are_blocked(tmp_path):
    outcome = _check(tmp_path, [_row(CODE, _token())], study_directory=None)
    assert "t-records-unchecked" in outcome["reasons"]


def test_run_under_check_is_never_an_earlier_run(tmp_path):
    outcome = _check(tmp_path, [_row(CODE, _token())], run_manifests=[_run_manifest()])
    assert outcome["status"] == scorer.APPROVED


def test_another_unconsumed_token_naming_the_same_configuration_is_ambiguous(tmp_path):
    rows = [_row(CODE, _token()), _row(OTHER_CODE, _token(run="step35-os-02"))]
    assert "approval-ambiguous" in _check(tmp_path, rows)["reasons"]


def test_a_token_naming_another_configuration_is_not_ambiguous(tmp_path):
    rows = [_row(CODE, _token()), _row(OTHER_CODE, _token(configuration="US", run="step35-us-01"))]
    assert _check(tmp_path, rows)["status"] == scorer.APPROVED


def test_scorer_needs_the_rerun_within_tolerance_for_os_and_us(tmp_path):
    manifest = _run_manifest(rerun_comparison="BLOCKED")
    outcome = _check(tmp_path, [_row(CODE, _token())], caller=scorer.SCORER, run_manifest=manifest,
                     run_manifests=[manifest])
    assert "rerun-not-within-tolerance" in outcome["reasons"]


def test_tuning_and_configuration_tokens_never_cross(tmp_path):
    assert "approval-missing" in _check(tmp_path, [_row(CODE, _tuned_token())])["reasons"]
    root = _repository(tmp_path, [_row(CODE, _token())])
    outcome = scorer.tuning_approval_check(
        root, CODE, token_kind=scorer.TUNED_TOKEN, caller=scorer.LAUNCHER, run_manifests=[_study_manifest()],
        run_id="step34-tmain-01", study_run_id=STUDY_RUN,
    )
    assert "approval-missing" in outcome["reasons"]


def test_configuration_token_never_approves_a_u_run(tmp_path):
    root = _repository(tmp_path, [_row(CODE, _token())])
    assert "approval-missing" in scorer.approval_check(root, CODE, caller=scorer.LAUNCHER, timing_manifest={})["reasons"]


def test_existing_tuning_case_unchanged_with_a_configuration_row_present(tmp_path):
    root = _repository(tmp_path, [_row(CODE, _tuned_token()), _row(OTHER_CODE, _token())])
    outcome = scorer.tuning_approval_check(
        root, CODE, token_kind=scorer.TUNED_TOKEN, caller=scorer.LAUNCHER, run_manifests=[_study_manifest()],
        run_id="step34-tmain-01", study_run_id=STUDY_RUN,
    )
    assert outcome["status"] == scorer.APPROVED
    assert outcome["run"] == STUDY_RUN


def test_launcher_entry_reads_its_request_and_writes_the_outcome(tmp_path, monkeypatch, capsysbinary):
    root = _repository(tmp_path, [_row(CODE, _token())])
    study = study_run(tmp_path)
    request = {
        "repository_root": str(root), "approval_code": CODE, "runs_directory": str(tmp_path / "step-3-5"),
        "run_id": RUN, "configuration": CONFIGURATION, "study_run_id": STUDY_RUN, "study_directory": str(study),
        "models": list(MODELS),
    }
    monkeypatch.setattr("sys.stdin", _Stdin(json.dumps(request).encode("utf-8")))
    assert scorer.configuration_approval_check_main() == 0
    assert json.loads(capsysbinary.readouterr().out)["status"] == scorer.APPROVED


class _Stdin:
    def __init__(self, payload):
        import io

        self.buffer = io.BytesIO(payload)
