"""The scoring command of a configuration run, on a temporary repository: each refusal, its marker and the scores."""

import hashlib
import json
import os
import subprocess

import numpy as np

from src.models import artifacts, scorer, tuning

CODE = "OD-P3-9"
STUDY_CODE = "OD-P3-8"
S1_CODE = "OD-P3-1"
OTHER_CODE = "OD-P3-11"
STUDY_RUN = "step34-study-01"
RUN = "step35-os-01"
MODELS = ("xgboost", "lightgbm")
ROWS = 40
PROTOCOL_TEXT = "the protocol\n"
PROTOCOL_SHA = hashlib.sha256(PROTOCOL_TEXT.encode("utf-8")).hexdigest()


def _row(code, decision):
    return f"| {code} | {decision} | source |"


def _token():
    return (
        f"[CONFIGURATION RUN APPROVAL: OWNER-APPROVED; CONFIGURATION: OS; RUN: {RUN}; STUDY-RUN: {STUDY_RUN}; "
        f"PROTOCOL-SHA256: {PROTOCOL_SHA}]"
    )


def _git(root, *arguments):
    environment = {"PATH": "/usr/bin:/bin", "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull}
    command = ["git", "-C", str(root), "-c", "user.name=test", "-c", "user.email=test@example.invalid", *arguments]
    subprocess.run(command, env=environment, check=True, capture_output=True)


def _repository(tmp_path, rows):
    study_token = f"[TUNING APPROVAL: OWNER-APPROVED; RUN: NEXT; PROTOCOL-SHA256: {PROTOCOL_SHA}]"
    lines = ["# Plan", "", "## 16. Decision record", "", "| ID | Decision | Source |", "|---|---|---|"]
    lines += [_row(S1_CODE, scorer.S1_TOKEN), _row(STUDY_CODE, study_token), *rows]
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


def study_run(tmp_path):
    """Write a synthetic study run whose manifest lists a FINAL T record for every model of ``artifacts.MODELS``."""
    directory = tmp_path / "step-3-4" / STUDY_RUN
    listed = {}
    for model in artifacts.MODELS:
        (directory / model).mkdir(parents=True)
        oof_sha256 = hashlib.sha256(model.encode("utf-8")).hexdigest()
        record = {"model": model, "trial_number": 0, "params": {}, "oof_sha256": oof_sha256, "t_status": tuning.FINAL}
        payload = artifacts.canonical_json(record)
        (directory / model / artifacts.T_RECORD_NAME).write_bytes(payload)
        listed[f"{model}/{artifacts.T_RECORD_NAME}"] = artifacts.sha256_bytes(payload)
        listed[artifacts.trial_oof_path(model, 0)] = oof_sha256
    manifest = {
        "run_kind": artifacts.STUDY_RUN, "run_id": STUDY_RUN, "approval": {"approval_code": STUDY_CODE},
        artifacts.MANIFEST_STATE: artifacts.MANIFEST_FINAL, "halted": False, "launch_status": tuning.COMPLETED_LAUNCH,
        "artifacts": listed,
    }
    (directory / artifacts.MANIFEST_NAME).write_bytes(artifacts.canonical_json(manifest))
    return directory


def _configuration_run(tmp_path, **changes):
    directory = tmp_path / "step-3-5" / RUN
    positions = np.arange(ROWS, dtype=np.int64)
    labels = positions % 2
    values = np.random.default_rng(29).random(ROWS)
    listed = {}
    for model in MODELS:
        relative = artifacts.oof_predictions_path(model)
        listed[relative] = artifacts.write_oof_predictions(directory / relative, positions % 5, positions, labels, values)
    manifest = {
        "run_kind": artifacts.CONFIGURATION_RUN,
        "run_id": RUN,
        "configuration": "OS",
        "study_run_id": STUDY_RUN,
        "approval": {"approval_code": CODE},
        "models": list(MODELS),
        "rerun_comparison": scorer.WITHIN_TOLERANCE,
        "halted": False,
        artifacts.RUN_END_FIELD: artifacts.run_end_record(),
        "artifacts": listed,
        **changes,
    }
    (directory / artifacts.MANIFEST_NAME).write_bytes(artifacts.canonical_json(manifest))
    return directory


def _setup(tmp_path, rows=None, **changes):
    root = _repository(tmp_path, rows or [_row(CODE, _token())])
    study = study_run(tmp_path)
    return root, study, _configuration_run(tmp_path, **changes)


def _command(root, directory, study, code=CODE):
    return scorer.dispatch([
        scorer.CONFIGURATION_RUN_COMMAND, "--repository-root", str(root), "--approval-code", code,
        "--run-directory", str(directory), "--study-run-directory", str(study),
    ])


def _assert_refused(directory, capsys, reason):
    assert not list(directory.rglob(artifacts.SCORES_NAME))
    assert (directory / artifacts.SCORER_BLOCKED_NAME).is_file()
    assert reason in capsys.readouterr().out


def test_scorer_writes_one_scores_file_per_model_with_dec060_status(tmp_path, capsys):
    root, study, directory = _setup(tmp_path)
    assert _command(root, directory, study) == 0
    for model in MODELS:
        scores = json.loads((directory / model / artifacts.SCORES_NAME).read_bytes())
        assert scores["model"] == model
        assert scores["dec060_status"] in (scorer.TRIGGERED, scorer.NOT_TRIGGERED)
        assert [item["fold"] for item in scores["per_fold"]] == list(artifacts.FOLDS)
        assert scores["approval"]["configuration"] == "OS"
        assert scores["approval"]["run"] == RUN
    assert artifacts.configuration_run_storage_violations(directory, after_scoring=True) == []


def test_no_metric_reaches_an_output(tmp_path, capsys):
    root, study, directory = _setup(tmp_path)
    assert _command(root, directory, study) == 0
    assert capsys.readouterr().out == "SCORED\n"


def test_scorer_refuses_without_a_clean_run_end_record(tmp_path, capsys):
    root, study, directory = _setup(tmp_path, **{artifacts.RUN_END_FIELD: None})
    assert _command(root, directory, study) == 2
    _assert_refused(directory, capsys, "run-end-not-clean")


def test_scorer_refuses_os_or_us_without_a_rerun_within_tolerance(tmp_path, capsys):
    root, study, directory = _setup(tmp_path, rerun_comparison="BLOCKED")
    assert _command(root, directory, study) == 2
    _assert_refused(directory, capsys, "rerun-not-within-tolerance")


def test_token_other_than_the_manifest_code_refused(tmp_path, capsys):
    root, study, directory = _setup(tmp_path, rows=[_row(CODE, _token()), _row(OTHER_CODE, _token())])
    assert _command(root, directory, study, OTHER_CODE) == 2
    _assert_refused(directory, capsys, "run-manifest-code-differs")


def test_blocked_command_writes_the_marker_and_a_later_command_is_refused(tmp_path, capsys):
    root, study, directory = _setup(tmp_path)
    assert _command(root, directory, study, "OD-P3-99") == 2
    _assert_refused(directory, capsys, "approval-missing")
    assert _command(root, directory, study) == 2
    _assert_refused(directory, capsys, "scorer-marker-present")


def test_second_scoring_refused(tmp_path, capsys):
    root, study, directory = _setup(tmp_path)
    assert _command(root, directory, study) == 0
    capsys.readouterr()
    assert _command(root, directory, study) == 2
    assert "already-scored" in capsys.readouterr().out


def test_halted_run_refused(tmp_path, capsys):
    root, study, directory = _setup(tmp_path, halted=True)
    assert _command(root, directory, study) == 2
    _assert_refused(directory, capsys, "run-halted")


def test_a_run_of_another_kind_refused(tmp_path, capsys):
    root, study, directory = _setup(tmp_path, run_kind=artifacts.TUNED_MAIN_RUN)
    assert _command(root, directory, study) == 2
    _assert_refused(directory, capsys, "not-a-configuration-run")
