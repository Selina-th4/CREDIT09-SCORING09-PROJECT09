"""The approval check of the two tuning tokens, on a temporary repository, and the two writes of a run manifest."""

import hashlib
import io
import json
import os
import subprocess
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from src.models import artifacts, scorer
from src.models import pipeline_common as common
from src.models import runner, tuning

CODE = "OD-P3-9"
STUDY_CODE = "OD-P3-8"
S1_CODE = "OD-P3-1"
OTHER_CODE = "OD-P3-11"
STUDY_RUN = "step34-study-01"
TUNED_RUN = "step34-tmain-01"
PROTOCOL_TEXT = "the protocol\n"
PROTOCOL_SHA = hashlib.sha256(PROTOCOL_TEXT.encode("utf-8")).hexdigest()
CALLERS = [
    (scorer.STUDY_TOKEN, scorer.LAUNCHER),
    (scorer.STUDY_TOKEN, scorer.METRIC),
    (scorer.TUNED_TOKEN, scorer.LAUNCHER),
    (scorer.TUNED_TOKEN, scorer.SCORER),
]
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
MISMATCHED = {scorer.STUDY_TOKEN: "approval-missing", scorer.TUNED_TOKEN: "study-run-mismatch"}


def _study_token(digest=PROTOCOL_SHA):
    return f"[TUNING APPROVAL: OWNER-APPROVED; RUN: NEXT; PROTOCOL-SHA256: {digest}]"


def _tuned_token(study=STUDY_RUN, digest=PROTOCOL_SHA):
    return f"[TUNED RUN APPROVAL: OWNER-APPROVED; STUDY-RUN: {study}; PROTOCOL-SHA256: {digest}]"


def _row(code, decision, source="source"):
    return f"| {code} | {decision} | {source} |"


def _plan(rows, s1):
    lines = ["# Plan", "", "## 16. Decision record", "", "| ID | Decision | Source |", "|---|---|---|"]
    if s1:
        lines.append(_row(S1_CODE, scorer.S1_TOKEN))
    lines += rows
    lines += ["", "## 17. Version register", "", "| Version | Commit | SHA-256 | Row |", "|---|---|---|---|"]
    lines += [f"| 9 | commit | `{PROTOCOL_SHA}` | {S1_CODE} |", ""]
    return "\n".join(lines)


def _git(root, *arguments):
    environment = {"PATH": "/usr/bin:/bin", "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull}
    command = ["git", "-C", str(root), "-c", "user.name=test", "-c", "user.email=test@example.invalid", *arguments]
    subprocess.run(command, env=environment, check=True, capture_output=True)


def _repository(tmp_path, rows, s1=True):
    root = tmp_path / "repository"
    for relative, text in ((scorer.PLAN_PATH, _plan(rows, s1)), (scorer.PROTOCOL_PATH, PROTOCOL_TEXT)):
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    _git(root, "init", "--quiet")
    _git(root, "add", "--", scorer.PLAN_PATH, scorer.PROTOCOL_PATH)
    _git(root, "commit", "--quiet", "-m", "records")
    return root


def _study_manifest(code=STUDY_CODE, run_id=STUDY_RUN):
    return {"run_kind": artifacts.STUDY_RUN, "run_id": run_id, "approval": {"approval_code": code}}


def _tuned_manifest(code=CODE, run_id=TUNED_RUN):
    return {
        "run_kind": artifacts.TUNED_MAIN_RUN,
        "run_id": run_id,
        "approval": {"approval_code": code},
        artifacts.RUN_END_FIELD: artifacts.run_end_record(),
    }


def _valid(token_kind, caller):
    if token_kind == scorer.STUDY_TOKEN:
        return [_row(CODE, _study_token())], {"token_kind": token_kind, "caller": caller, "run_manifests": [], "run_id": STUDY_RUN}
    rows = [_row(STUDY_CODE, _study_token()), _row(CODE, _tuned_token())]
    arguments = {
        "token_kind": token_kind,
        "caller": caller,
        "run_manifests": [_study_manifest()],
        "run_id": TUNED_RUN,
        "study_run_id": STUDY_RUN,
    }
    if caller == scorer.SCORER:
        arguments["run_manifest"] = _tuned_manifest()
        arguments["run_manifests"] = [_study_manifest(), _tuned_manifest()]
    return rows, arguments


def _earlier(token_kind, code=CODE):
    if token_kind == scorer.STUDY_TOKEN:
        return _study_manifest(code, "step34-study-00")
    return _tuned_manifest(code, "step34-tmain-00")


def _case_outcome(tmp_path, token_kind, caller, case):
    rows, arguments = _valid(token_kind, caller)
    code, s1 = CODE, True
    if case == "missing":
        code = "OD-P3-99"
    elif case == "ambiguous":
        rows.append(rows[-1])
    elif case == "revoked":
        rows.append(_row("OD-P3-10", f"[TUNING APPROVAL REVOKED: {CODE}]"))
    elif case == "stale":
        rows[-1] = _row(CODE, _study_token("0" * 64) if token_kind == scorer.STUDY_TOKEN else _tuned_token(digest="0" * 64))
    elif case == "consumed":
        arguments["run_manifests"] = [*arguments["run_manifests"], _earlier(token_kind)]
    elif case == "mismatched" and token_kind == scorer.STUDY_TOKEN:
        rows[-1] = _row(CODE, _tuned_token())
    elif case == "mismatched":
        arguments["study_run_id"] = "step34-study-77"
    elif case == "slot-open":
        s1 = False
    root = _repository(tmp_path, rows, s1)
    if case == "plan-not-committed":
        (root / scorer.PLAN_PATH).write_text("changed\n", encoding="utf-8")
    elif case == "protocol-not-committed":
        (root / scorer.PROTOCOL_PATH).write_text("changed\n", encoding="utf-8")
    return scorer.tuning_approval_check(root, code, **arguments)


@pytest.mark.parametrize("token_kind, caller", CALLERS)
def test_each_token_and_caller_is_approved_when_every_step_passes(tmp_path, token_kind, caller):
    rows, arguments = _valid(token_kind, caller)
    outcome = scorer.tuning_approval_check(_repository(tmp_path, rows), CODE, **arguments)
    assert outcome["status"] == scorer.APPROVED
    assert outcome["approval_code"] == CODE
    assert outcome["protocol_sha256"] == PROTOCOL_SHA


@pytest.mark.parametrize("case", sorted(CASES))
@pytest.mark.parametrize("token_kind, caller", CALLERS)
def test_each_token_and_caller_is_blocked_on_each_failed_step(tmp_path, token_kind, caller, case):
    outcome = _case_outcome(tmp_path, token_kind, caller, case)
    assert outcome["status"] == scorer.BLOCKED
    assert CASES[case] in outcome["reasons"]


@pytest.mark.parametrize("token_kind, caller", CALLERS)
def test_each_token_and_caller_is_blocked_on_a_mismatched_token(tmp_path, token_kind, caller):
    outcome = _case_outcome(tmp_path, token_kind, caller, "mismatched")
    assert outcome["status"] == scorer.BLOCKED
    assert MISMATCHED[token_kind] in outcome["reasons"]


@pytest.mark.parametrize("token_kind", [scorer.STUDY_TOKEN, scorer.TUNED_TOKEN])
def test_second_run_under_one_token_is_blocked(tmp_path, token_kind):
    rows, arguments = _valid(token_kind, scorer.LAUNCHER)
    arguments["run_manifests"] = [*arguments["run_manifests"], _earlier(token_kind)]
    outcome = scorer.tuning_approval_check(_repository(tmp_path, rows), CODE, **arguments)
    assert "approval-consumed" in outcome["reasons"]


def test_run_under_check_is_never_an_earlier_run(tmp_path):
    rows, arguments = _valid(scorer.STUDY_TOKEN, scorer.METRIC)
    arguments["run_manifests"] = [_study_manifest(CODE, STUDY_RUN)]
    outcome = scorer.tuning_approval_check(_repository(tmp_path, rows), CODE, **arguments)
    assert outcome["status"] == scorer.APPROVED


def test_study_token_never_approves_a_tuned_main_run(tmp_path):
    _, arguments = _valid(scorer.TUNED_TOKEN, scorer.LAUNCHER)
    outcome = scorer.tuning_approval_check(_repository(tmp_path, [_row(CODE, _study_token())]), CODE, **arguments)
    assert "approval-missing" in outcome["reasons"]


def test_tuned_run_token_never_approves_a_study(tmp_path):
    _, arguments = _valid(scorer.STUDY_TOKEN, scorer.LAUNCHER)
    outcome = scorer.tuning_approval_check(_repository(tmp_path, [_row(CODE, _tuned_token())]), CODE, **arguments)
    assert "approval-missing" in outcome["reasons"]


def test_u_token_never_approves_a_tuning_run(tmp_path):
    token = f"[U-SCORING APPROVAL: OWNER-APPROVED; RUN: NEXT; PROTOCOL-SHA256: {PROTOCOL_SHA}]"
    _, arguments = _valid(scorer.STUDY_TOKEN, scorer.LAUNCHER)
    outcome = scorer.tuning_approval_check(_repository(tmp_path, [_row(CODE, token)]), CODE, **arguments)
    assert "approval-missing" in outcome["reasons"]


@pytest.mark.parametrize("token", [_study_token(), _tuned_token()])
def test_tuning_tokens_never_approve_a_u_run(tmp_path, token):
    root = _repository(tmp_path, [_row(CODE, token)])
    outcome = scorer.approval_check(root, CODE, caller=scorer.LAUNCHER, timing_manifest={})
    assert "approval-missing" in outcome["reasons"]


def test_token_is_recognised_only_in_the_decision_cell_of_its_row(tmp_path):
    _, arguments = _valid(scorer.STUDY_TOKEN, scorer.LAUNCHER)
    root = _repository(tmp_path, [_row(CODE, "no token here", _study_token())])
    assert "approval-missing" in scorer.tuning_approval_check(root, CODE, **arguments)["reasons"]


def test_a_cell_with_two_tokens_is_ambiguous(tmp_path):
    _, arguments = _valid(scorer.STUDY_TOKEN, scorer.LAUNCHER)
    root = _repository(tmp_path, [_row(CODE, f"{_study_token()} {_tuned_token()}")])
    assert "approval-ambiguous" in scorer.tuning_approval_check(root, CODE, **arguments)["reasons"]


def test_a_malformed_token_is_ambiguous(tmp_path):
    _, arguments = _valid(scorer.STUDY_TOKEN, scorer.LAUNCHER)
    root = _repository(tmp_path, [_row(CODE, "[TUNING APPROVAL: OWNER-APPROVED; RUN: NEXT; PROTOCOL-SHA256: short]")])
    assert "approval-ambiguous" in scorer.tuning_approval_check(root, CODE, **arguments)["reasons"]


def test_another_unconsumed_study_token_is_ambiguous(tmp_path):
    rows, arguments = _valid(scorer.STUDY_TOKEN, scorer.LAUNCHER)
    root = _repository(tmp_path, [*rows, _row(OTHER_CODE, _study_token())])
    assert "approval-ambiguous" in scorer.tuning_approval_check(root, CODE, **arguments)["reasons"]


def test_another_consumed_study_token_is_not_ambiguous(tmp_path):
    rows, arguments = _valid(scorer.STUDY_TOKEN, scorer.LAUNCHER)
    arguments["run_manifests"] = [_earlier(scorer.STUDY_TOKEN, OTHER_CODE)]
    root = _repository(tmp_path, [*rows, _row(OTHER_CODE, _study_token())])
    assert scorer.tuning_approval_check(root, CODE, **arguments)["status"] == scorer.APPROVED


def test_another_unconsumed_t_token_naming_the_same_study_run_is_ambiguous(tmp_path):
    rows, arguments = _valid(scorer.TUNED_TOKEN, scorer.LAUNCHER)
    root = _repository(tmp_path, [*rows, _row(OTHER_CODE, _tuned_token())])
    assert "approval-ambiguous" in scorer.tuning_approval_check(root, CODE, **arguments)["reasons"]


def test_another_t_token_naming_another_study_run_is_not_ambiguous(tmp_path):
    rows, arguments = _valid(scorer.TUNED_TOKEN, scorer.LAUNCHER)
    root = _repository(tmp_path, [*rows, _row(OTHER_CODE, _tuned_token("step34-study-02"))])
    assert scorer.tuning_approval_check(root, CODE, **arguments)["status"] == scorer.APPROVED


def test_t_token_naming_another_study_run_is_blocked(tmp_path):
    rows, arguments = _valid(scorer.TUNED_TOKEN, scorer.LAUNCHER)
    arguments["study_run_id"] = "step34-study-02"
    outcome = scorer.tuning_approval_check(_repository(tmp_path, rows), CODE, **arguments)
    assert "study-run-mismatch" in outcome["reasons"]


@pytest.mark.parametrize(
    "manifests, reason",
    [([], "study-manifest-missing"), ([_study_manifest("OD-P3-50")], "study-manifest-without-token")],
)
def test_t_token_is_blocked_without_a_study_manifest_or_its_study_token(tmp_path, manifests, reason):
    rows, arguments = _valid(scorer.TUNED_TOKEN, scorer.LAUNCHER)
    arguments["run_manifests"] = manifests
    outcome = scorer.tuning_approval_check(_repository(tmp_path, rows), CODE, **arguments)
    assert reason in outcome["reasons"]


def test_scorer_check_is_blocked_when_the_run_manifest_records_another_code(tmp_path):
    rows, arguments = _valid(scorer.TUNED_TOKEN, scorer.SCORER)
    arguments["run_manifest"] = _tuned_manifest("OD-P3-50")
    outcome = scorer.tuning_approval_check(_repository(tmp_path, rows), CODE, **arguments)
    assert "run-manifest-code-differs" in outcome["reasons"]


@pytest.mark.parametrize("run_end", [None, {"stopped": True, "fold_jobs_done": True, "comparisons_done": True}])
def test_scorer_check_is_blocked_without_a_clean_run_end(tmp_path, run_end):
    rows, arguments = _valid(scorer.TUNED_TOKEN, scorer.SCORER)
    manifest = _tuned_manifest()
    if run_end is None:
        del manifest[artifacts.RUN_END_FIELD]
    else:
        manifest[artifacts.RUN_END_FIELD] = run_end
    arguments["run_manifest"] = manifest
    outcome = scorer.tuning_approval_check(_repository(tmp_path, rows), CODE, **arguments)
    assert "run-end-not-clean" in outcome["reasons"]


def test_scorer_check_is_blocked_when_the_marker_is_present(tmp_path):
    rows, arguments = _valid(scorer.TUNED_TOKEN, scorer.SCORER)
    outcome = scorer.tuning_approval_check(_repository(tmp_path, rows), CODE, marker_present=True, **arguments)
    assert "scorer-marker-present" in outcome["reasons"]


def test_a_caller_outside_the_token_is_refused(tmp_path):
    with pytest.raises(ValueError, match="does not check"):
        scorer.tuning_approval_check(tmp_path, CODE, token_kind=scorer.STUDY_TOKEN, caller=scorer.SCORER)


def test_launcher_child_answers_blocked_on_an_unreadable_earlier_manifest(tmp_path, monkeypatch, capsysbinary):
    folder = tmp_path / "runs" / "step34-study-00"
    folder.mkdir(parents=True)
    (folder / artifacts.MANIFEST_NAME).write_text("not json", encoding="utf-8")
    request = {
        "repository_root": str(tmp_path),
        "approval_code": CODE,
        "token_kind": scorer.STUDY_TOKEN,
        "runs_directory": str(tmp_path / "runs"),
        "run_id": STUDY_RUN,
    }
    monkeypatch.setattr(scorer.sys, "stdin", SimpleNamespace(buffer=io.BytesIO(json.dumps(request).encode("utf-8"))))
    assert scorer.tuning_approval_check_main() == 0
    assert json.loads(capsysbinary.readouterr().out)["reasons"] == ["unreadable-input"]


def _started(tmp_path):
    root = tmp_path / "run"
    (root / artifacts.WORK_DIRECTORY_NAME).mkdir(parents=True)
    manifest = {artifacts.MANIFEST_STATE: artifacts.MANIFEST_STARTED, "run_id": TUNED_RUN, "approval": {"approval_code": CODE}}
    artifacts.write_run_manifest(root, manifest)
    return root, manifest


def _final(manifest, **fields):
    return {**manifest, artifacts.MANIFEST_STATE: artifacts.MANIFEST_FINAL, **fields}


def test_final_manifest_replaces_a_started_manifest_and_leaves_the_work_directory_empty(tmp_path):
    root, manifest = _started(tmp_path)
    digest = artifacts.finalise_run_manifest(root, _final(manifest, halted=False))
    assert artifacts.file_sha256(root / artifacts.MANIFEST_NAME) == digest
    assert json.loads((root / artifacts.MANIFEST_NAME).read_bytes())["halted"] is False
    assert list((root / artifacts.WORK_DIRECTORY_NAME).iterdir()) == []


@pytest.mark.parametrize("change", [{"approval": {"approval_code": "OD-P3-50"}}, {"run_id": "another"}])
def test_final_manifest_keeps_the_fields_recorded_at_start(tmp_path, change):
    root, manifest = _started(tmp_path)
    before = (root / artifacts.MANIFEST_NAME).read_bytes()
    with pytest.raises(ValueError, match="recorded at the start"):
        artifacts.finalise_run_manifest(root, _final(manifest, **change))
    assert (root / artifacts.MANIFEST_NAME).read_bytes() == before


def test_final_manifest_must_keep_every_field_recorded_at_start(tmp_path):
    root, manifest = _started(tmp_path)
    final = _final(manifest)
    del final["approval"]
    with pytest.raises(ValueError, match="recorded at the start"):
        artifacts.finalise_run_manifest(root, final)


def test_final_manifest_must_be_in_state_final(tmp_path):
    root, manifest = _started(tmp_path)
    with pytest.raises(ValueError, match="state final"):
        artifacts.finalise_run_manifest(root, manifest)


def test_final_manifest_refuses_a_manifest_already_final(tmp_path):
    root, manifest = _started(tmp_path)
    artifacts.finalise_run_manifest(root, _final(manifest))
    with pytest.raises(FileExistsError, match="only once"):
        artifacts.finalise_run_manifest(root, _final(manifest))


def test_run_manifest_writer_still_refuses_an_existing_file(tmp_path):
    root, manifest = _started(tmp_path)
    with pytest.raises(FileExistsError, match="never replaced"):
        artifacts.write_run_manifest(root, manifest)


LAUNCHER_CASES = [
    ("study", "step34-study-01", ()),
    ("tuned-main", "step34-tmain-01", ("--study-run-id", "step34-study-01")),
]
LAUNCH_PREDICTORS = {
    "numeric_predictors": ["num_a"],
    "string_predictors": [],
    "eligible_predictors": ["num_a"],
    "excluded_sources": [],
}
LAUNCH_ROWS = 40
LAUNCH_APPROVAL = {
    "status": "approved", "approval_code": CODE, "commit": "c" * 40, "plan_sha256": "e" * 64, "protocol_sha256": "d" * 64,
}


def _launch_argv(tmp_path, command, run_id, extra):
    root = tmp_path / "repository"
    root.mkdir(exist_ok=True)
    configuration = tmp_path / "configuration.json"
    configuration.write_bytes(artifacts.canonical_json(LAUNCH_PREDICTORS))
    accepted = tmp_path / "accepted-cases.json"
    accepted.write_text("[]", encoding="utf-8")
    return [
        command, "--repository-root", str(root), "--split-file", str(root / runner.SPLIT_FILE_PATH),
        "--pinned-split-file-sha256", "a" * 64, "--feature-table", str(root / runner.FEATURE_TABLE_PATH),
        "--pinned-feature-table-sha256", "b" * 64, "--pinned-identifiers-sha256", "9" * 64,
        "--pinned-identifiers-source-sha256", "f" * 64, "--configuration-file", str(configuration),
        "--configuration-sha256", artifacts.file_sha256(configuration), "--artifacts-root", str(tmp_path / "artifacts"),
        "--run-id", run_id, "--code-commit", "c" * 40, "--protocol-version", "9", "--protocol-sha256", "d" * 64,
        "--approval-code", CODE, "--accepted-cases", str(accepted), "--accepted-cases-sha256", artifacts.file_sha256(accepted), *extra,
    ]


def _launch_load():
    frame = pd.DataFrame(
        {
            common.KEY_COLUMN: np.arange(LAUNCH_ROWS, dtype=np.int64),
            common.LABEL_COLUMN: (np.arange(LAUNCH_ROWS) % 2).astype(np.int64),
            "num_a": np.arange(LAUNCH_ROWS, dtype=np.float64),
        }
    )
    return runner.DevelopmentLoad(status=runner.LOADED, reasons=[], development=frame, folds=np.arange(LAUNCH_ROWS) % 5, checks={})


def _patch_launch(monkeypatch, job):
    monkeypatch.setattr(tuning, "run_launcher_approval_check", lambda *args, **kwargs: dict(LAUNCH_APPROVAL))
    monkeypatch.setattr(runner, "_load_for_launch", lambda *args, **kwargs: _launch_load())
    monkeypatch.setattr(runner, "run_fold_job", job)
    monkeypatch.setattr(
        tuning, "tuned_main_models", lambda directory: {"lr": {"params": {"C": 1.0}, "trial_number": 0, "oof_sha256": "a" * 64}}
    )


@pytest.mark.parametrize("command, run_id, extra", LAUNCHER_CASES)
def test_each_launcher_is_blocked_when_its_run_directory_exists(tmp_path, monkeypatch, capsys, command, run_id, extra):
    calls = []

    def job(spec, data, *, code_root, work_directory):
        calls.append(spec)
        raise AssertionError("no fold-job starts")

    _patch_launch(monkeypatch, job)
    directory = artifacts.run_directory(tmp_path / "artifacts", tuning.STEP, run_id)
    directory.mkdir(parents=True)
    assert tuning.main(_launch_argv(tmp_path, command, run_id, extra)) == 2
    assert calls == []
    assert list(directory.iterdir()) == []
    assert "run-directory-exists" in capsys.readouterr().out


def test_study_launch_is_blocked_when_its_run_directory_exists(tmp_path):
    directory = tmp_path / "step34-study-01"
    directory.mkdir()
    with pytest.raises(tuning.LaunchBlocked, match="run-directory-exists"):
        tuning.check_run_directory_free(directory)


def test_tuned_main_launch_is_blocked_when_its_run_directory_exists(tmp_path):
    directory = tmp_path / "step34-tmain-01"
    directory.symlink_to(tmp_path / "gone")
    with pytest.raises(tuning.LaunchBlocked, match="run-directory-exists"):
        tuning.check_run_directory_free(directory)
    tuning.check_run_directory_free(tmp_path / "step34-tmain-02")


@pytest.mark.parametrize("command, run_id, extra", LAUNCHER_CASES)
def test_launcher_records_the_code_commit_and_file_hashes_before_the_first_fold_job(tmp_path, monkeypatch, command, run_id, extra):
    seen = []

    def job(spec, data, *, code_root, work_directory):
        path = artifacts.run_directory(tmp_path / "artifacts", tuning.STEP, run_id) / artifacts.MANIFEST_NAME
        seen.append(json.loads(path.read_bytes()))
        raise RuntimeError("the launch ends at its first fold-job")

    _patch_launch(monkeypatch, job)
    monkeypatch.setattr(scorer, "tuning_approval_check", lambda *args, **kwargs: {"status": scorer.APPROVED})
    tuning.main(_launch_argv(tmp_path, command, run_id, extra))
    first = seen[0]
    assert first[artifacts.MANIFEST_STATE] == artifacts.MANIFEST_STARTED
    assert first["approval"] == LAUNCH_APPROVAL
    assert first["run_id"] == run_id


@pytest.mark.parametrize(
    "token_kind, study_run_id", [(tuning.STUDY_TOKEN, None), (tuning.TUNED_TOKEN, "step34-study-01")]
)
def test_launcher_check_answers_blocked_from_its_own_child(tmp_path, token_kind, study_run_id):
    outcome = tuning.run_launcher_approval_check(
        tmp_path / "not-a-repository", CODE, token_kind, tmp_path / "runs", "step34-any-01", study_run_id, work_parent=tmp_path
    )
    assert outcome["status"] == "blocked"


def test_the_token_names_of_the_two_modules_agree():
    assert (tuning.STUDY_TOKEN, tuning.TUNED_TOKEN) == (scorer.STUDY_TOKEN, scorer.TUNED_TOKEN)
    assert tuning.WITHIN_TOLERANCE == scorer.WITHIN_TOLERANCE
    assert tuning.FLAGGED == scorer.TRIGGERED


@pytest.mark.parametrize("command, run_id, extra", LAUNCHER_CASES)
def test_each_launcher_stops_on_a_blocked_token_before_any_directory_or_fold_job(tmp_path, monkeypatch, capsys, command, run_id, extra):
    calls = []

    def job(spec, data, *, code_root, work_directory):
        calls.append(spec)
        raise AssertionError("no fold-job starts")

    _patch_launch(monkeypatch, job)
    blocked = {"status": runner.BLOCKED, "reasons": ["approval-missing"]}
    monkeypatch.setattr(tuning, "run_launcher_approval_check", lambda *args, **kwargs: blocked)
    assert tuning.main(_launch_argv(tmp_path, command, run_id, extra)) == 2
    assert calls == []
    assert not artifacts.run_directory(tmp_path / "artifacts", tuning.STEP, run_id).exists()
    assert "approval-missing" in capsys.readouterr().out


def test_launcher_check_approves_from_its_own_child_on_a_temporary_repository(tmp_path):
    rows, _ = _valid(scorer.STUDY_TOKEN, scorer.LAUNCHER)
    root = _repository(tmp_path, rows)
    (tmp_path / "runs").mkdir()
    outcome = tuning.run_launcher_approval_check(root, CODE, tuning.STUDY_TOKEN, tmp_path / "runs", STUDY_RUN, work_parent=tmp_path)
    assert outcome["status"] == runner.APPROVED
    assert outcome["approval_code"] == CODE
