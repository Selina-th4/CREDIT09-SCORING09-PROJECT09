"""The scoring command of a tuned main run, on a temporary repository: each refusal, its marker and the scores written."""

import hashlib
import json
import os
import subprocess

import numpy as np
import pytest

from src.models import artifacts, run_report, scorer

CODE = "OD-P3-9"
STUDY_CODE = "OD-P3-8"
S1_CODE = "OD-P3-1"
OTHER_CODE = "OD-P3-11"
STUDY_RUN = "step34-study-01"
TUNED_RUN = "step34-tmain-01"
MODELS = ("lr", "rf")
ROWS = 40
PROTOCOL_TEXT = "the protocol\n"
PROTOCOL_SHA = hashlib.sha256(PROTOCOL_TEXT.encode("utf-8")).hexdigest()


def _row(code, decision):
    return f"| {code} | {decision} | source |"


def _study_token():
    return f"[TUNING APPROVAL: OWNER-APPROVED; RUN: NEXT; PROTOCOL-SHA256: {PROTOCOL_SHA}]"


def _tuned_token():
    return f"[TUNED RUN APPROVAL: OWNER-APPROVED; STUDY-RUN: {STUDY_RUN}; PROTOCOL-SHA256: {PROTOCOL_SHA}]"


def _git(root, *arguments):
    environment = {"PATH": "/usr/bin:/bin", "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull}
    command = ["git", "-C", str(root), "-c", "user.name=test", "-c", "user.email=test@example.invalid", *arguments]
    subprocess.run(command, env=environment, check=True, capture_output=True)


def _repository(tmp_path, extra_rows=()):
    lines = ["# Plan", "", "## 16. Decision record", "", "| ID | Decision | Source |", "|---|---|---|"]
    lines += [_row(S1_CODE, scorer.S1_TOKEN), _row(STUDY_CODE, _study_token()), _row(CODE, _tuned_token()), *extra_rows]
    lines += ["", "## 17. Version register", "", "| Version | Commit | SHA-256 | Row |", "|---|---|---|---|"]
    lines += [f"| 9 | commit | `{PROTOCOL_SHA}` | {S1_CODE} |", ""]
    root = tmp_path / "repository"
    for relative, text in ((scorer.PLAN_PATH, "\n".join(lines)), (scorer.PROTOCOL_PATH, PROTOCOL_TEXT)):
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    _git(root, "init", "--quiet")
    _git(root, "add", "--", scorer.PLAN_PATH, scorer.PROTOCOL_PATH)
    _git(root, "commit", "--quiet", "-m", "records")
    return root


def _tuned_run(tmp_path, probabilities=None, **changes):
    runs = tmp_path / "runs"
    study = runs / STUDY_RUN
    study.mkdir(parents=True)
    study_manifest = {"run_kind": artifacts.STUDY_RUN, "run_id": STUDY_RUN, "approval": {"approval_code": STUDY_CODE}}
    (study / artifacts.MANIFEST_NAME).write_bytes(artifacts.canonical_json(study_manifest))
    directory = runs / TUNED_RUN
    positions = np.arange(ROWS, dtype=np.int64)
    labels = positions % 2
    values = np.random.default_rng(23).random(ROWS) if probabilities is None else probabilities(labels)
    listed = {}
    for model in MODELS:
        relative = artifacts.oof_predictions_path(model)
        listed[relative] = artifacts.write_oof_predictions(directory / relative, positions % 5, positions, labels, values)
    manifest = {
        "run_kind": artifacts.TUNED_MAIN_RUN,
        "run_id": TUNED_RUN,
        "study_run_id": STUDY_RUN,
        "approval": {"approval_code": CODE},
        "models": list(MODELS),
        "t_comparison": dict.fromkeys(MODELS, scorer.WITHIN_TOLERANCE),
        "halted": False,
        artifacts.RUN_END_FIELD: artifacts.run_end_record(),
        "artifacts": listed,
        **changes,
    }
    (directory / artifacts.MANIFEST_NAME).write_bytes(artifacts.canonical_json(manifest))
    return directory


def _without(field):
    def change(manifest):
        del manifest[field]

    return change


def _edit_manifest(directory, change):
    path = directory / artifacts.MANIFEST_NAME
    manifest = json.loads(path.read_bytes())
    change(manifest)
    path.write_bytes(artifacts.canonical_json(manifest))


def _command(root, directory, code=CODE):
    return scorer.dispatch(
        [scorer.TUNED_MAIN_COMMAND, "--repository-root", str(root), "--approval-code", code, "--run-directory", str(directory)]
    )


def _assert_refused(directory, capsys, reason):
    assert not [path for path in directory.rglob(artifacts.SCORES_NAME)]
    assert (directory / artifacts.SCORER_BLOCKED_NAME).is_file()
    assert reason in capsys.readouterr().out


def test_token_other_than_the_manifest_code_is_blocked(tmp_path, capsys):
    root = _repository(tmp_path, [_row(OTHER_CODE, _tuned_token())])
    directory = _tuned_run(tmp_path)
    assert _command(root, directory, OTHER_CODE) == 2
    _assert_refused(directory, capsys, "run-manifest-code-differs")


def test_run_ended_blocked_stopped_or_halted_is_refused(tmp_path, capsys):
    root = _repository(tmp_path)
    directory = _tuned_run(tmp_path, halted=True)
    _edit_manifest(directory, _without(artifacts.RUN_END_FIELD))
    assert _command(root, directory) == 2
    _assert_refused(directory, capsys, "run-end-not-clean")


def test_halted_flag_is_refused_even_beside_a_clean_run_end(tmp_path, capsys):
    root = _repository(tmp_path)
    directory = _tuned_run(tmp_path, halted=True)
    assert _command(root, directory) == 2
    _assert_refused(directory, capsys, "run-halted")


def test_no_run_end_record_is_refused(tmp_path, capsys):
    root = _repository(tmp_path)
    directory = _tuned_run(tmp_path)
    _edit_manifest(directory, _without(artifacts.RUN_END_FIELD))
    assert _command(root, directory) == 2
    _assert_refused(directory, capsys, "run-end-not-clean")


@pytest.mark.parametrize(
    "run_end",
    [
        {"stopped": True, "fold_jobs_done": True, "comparisons_done": True},
        {"stopped": False, "fold_jobs_done": False, "comparisons_done": True},
        {"stopped": False, "fold_jobs_done": True, "comparisons_done": False},
    ],
)
def test_run_end_showing_a_stop_or_work_not_done_is_refused(tmp_path, capsys, run_end):
    root = _repository(tmp_path)
    directory = _tuned_run(tmp_path, **{artifacts.RUN_END_FIELD: run_end})
    assert _command(root, directory) == 2
    _assert_refused(directory, capsys, "run-end-not-clean")


def test_blocked_comparison_of_one_model_with_another_compared_scores_no_model(tmp_path, capsys):
    root = _repository(tmp_path)
    directory = _tuned_run(tmp_path, t_comparison={"lr": scorer.WITHIN_TOLERANCE, "rf": "BLOCKED"})
    assert _command(root, directory) == 2
    _assert_refused(directory, capsys, "comparison-not-within-tolerance")


def test_marker_is_written_and_a_later_command_is_refused(tmp_path, capsys):
    root = _repository(tmp_path)
    directory = _tuned_run(tmp_path, t_comparison={"lr": "BLOCKED", "rf": "BLOCKED"})
    assert _command(root, directory) == 2
    assert (directory / artifacts.SCORER_BLOCKED_NAME).is_file()
    capsys.readouterr()

    def repaired(manifest):
        manifest["t_comparison"] = dict.fromkeys(MODELS, scorer.WITHIN_TOLERANCE)

    _edit_manifest(directory, repaired)
    assert _command(root, directory) == 2
    _assert_refused(directory, capsys, "scorer-marker-present")


def test_missing_comparison_is_refused(tmp_path, capsys):
    root = _repository(tmp_path)
    directory = _tuned_run(tmp_path)
    _edit_manifest(directory, _without("t_comparison"))
    assert _command(root, directory) == 2
    _assert_refused(directory, capsys, "comparison-missing")


def test_failed_comparison_is_refused(tmp_path, capsys):
    root = _repository(tmp_path)
    directory = _tuned_run(tmp_path, t_comparison=dict.fromkeys(MODELS, "BLOCKED"))
    assert _command(root, directory) == 2
    _assert_refused(directory, capsys, "comparison-not-within-tolerance")


def test_failed_token_check_is_refused(tmp_path, capsys):
    root = _repository(tmp_path)
    directory = _tuned_run(tmp_path)
    assert _command(root, directory, "OD-P3-99") == 2
    _assert_refused(directory, capsys, "approval-missing")


def test_changed_predictions_are_refused(tmp_path, capsys):
    root = _repository(tmp_path)
    directory = _tuned_run(tmp_path)
    path = directory / artifacts.oof_predictions_path("rf")
    path.write_bytes(path.read_bytes() + b" ")
    assert _command(root, directory) == 2
    _assert_refused(directory, capsys, "predictions-missing-or-changed")


def test_second_scoring_is_refused(tmp_path, capsys):
    root = _repository(tmp_path)
    directory = _tuned_run(tmp_path)
    assert _command(root, directory) == 0
    before = (directory / "lr" / artifacts.SCORES_NAME).read_bytes()
    capsys.readouterr()
    assert _command(root, directory) == 2
    assert "already-scored" in capsys.readouterr().out
    assert (directory / artifacts.SCORER_BLOCKED_NAME).is_file()
    assert (directory / "lr" / artifacts.SCORES_NAME).read_bytes() == before


def test_no_metric_reaches_an_output(tmp_path, capsys):
    root = _repository(tmp_path)
    directory = _tuned_run(tmp_path)
    assert _command(root, directory) == 0
    captured = capsys.readouterr()
    assert captured.out == "SCORED\n"
    assert captured.err == ""


def test_scores_file_holds_the_code_commit_hashes_and_metrics_and_is_written_once(tmp_path):
    root = _repository(tmp_path)
    directory = _tuned_run(tmp_path)
    assert _command(root, directory) == 0
    for model in MODELS:
        path = directory / model / artifacts.SCORES_NAME
        scores = json.loads(path.read_bytes())
        approval = scores["approval"]
        assert approval["approval_code"] == CODE
        assert len(approval["commit"]) == 40
        assert approval["protocol_sha256"] == PROTOCOL_SHA
        assert len(approval["plan_sha256"]) == 64
        assert [item["fold"] for item in scores["per_fold"]] == list(artifacts.FOLDS)
        assert {"roc_auc", "brier_score", "log_loss"} <= set(scores["per_fold"][0])
        assert scores["model"] == model
        assert artifacts.canonical_json(scores) == path.read_bytes()


def test_trigger_check_runs_after_scoring(tmp_path, monkeypatch):
    root = _repository(tmp_path)
    directory = _tuned_run(tmp_path)
    order = []
    metrics, investigate = scorer.registered_metrics, scorer.investigation_status

    def spy_metrics(*args):
        order.append("metrics")
        return metrics(*args)

    def spy_investigate(value):
        order.append("trigger")
        return investigate(value)

    monkeypatch.setattr(scorer, "registered_metrics", spy_metrics)
    monkeypatch.setattr(scorer, "investigation_status", spy_investigate)
    assert _command(root, directory) == 0
    assert order == ["metrics", "metrics", "trigger", "trigger"]


def test_flag_on_t_is_recorded_and_held_in_the_scores_file(tmp_path):
    root = _repository(tmp_path)
    directory = _tuned_run(tmp_path, probabilities=lambda labels: 0.1 + 0.8 * labels)
    assert _command(root, directory) == 0
    assert json.loads((directory / "lr" / artifacts.SCORES_NAME).read_bytes())["dec060_status"] == "held"


def test_u_scoring_command_is_unchanged_by_the_routing(monkeypatch):
    seen = []
    monkeypatch.setattr(scorer, "main", lambda argv=None: seen.append(argv) or 0)
    monkeypatch.setattr(scorer, "score_tuned_main_run", lambda argv=None: pytest.fail("the U command never reaches it"))
    assert scorer.dispatch(["--repository-root", "x"]) == 0
    assert seen == [["--repository-root", "x"]]


def _report_text(tmp_path, directory):
    output = tmp_path / "report.md"
    digest = artifacts.file_sha256(directory / artifacts.MANIFEST_NAME)
    code = run_report.main(
        ["tuned-main", "--runs-directory", str(directory.parent), "--manifest-sha256", digest, "--output", str(output),
         "--physical-memory-bytes", "1000"]
    )
    assert code == 0
    return output.read_text(encoding="utf-8")


def test_report_after_scoring_says_empty_when_only_the_allowed_files_are_there(tmp_path):
    root = _repository(tmp_path)
    directory = _tuned_run(tmp_path)
    assert _command(root, directory) == 0
    assert "- storage check: empty" in _report_text(tmp_path, directory)


def test_stray_file_after_scoring_is_reported_as_a_word_and_never_by_its_path(tmp_path):
    root = _repository(tmp_path)
    directory = _tuned_run(tmp_path)
    assert _command(root, directory) == 0
    (directory / "stray-after-scoring.txt").write_text("", encoding="utf-8")
    text = _report_text(tmp_path, directory)
    assert "- storage check: paths listed" in text
    assert "stray-after-scoring" not in text


def test_stray_file_beside_the_marker_of_a_blocked_scoring_is_reported(tmp_path):
    root = _repository(tmp_path)
    directory = _tuned_run(tmp_path)
    assert _command(root, directory, "OD-P3-99") == 2
    assert (directory / artifacts.SCORER_BLOCKED_NAME).is_file()
    (directory / "stray-after-scoring.txt").write_text("", encoding="utf-8")
    assert "- storage check: paths listed" in _report_text(tmp_path, directory)


def test_report_before_the_scorer_takes_the_storage_line_from_the_manifest(tmp_path):
    directory = _tuned_run(tmp_path)
    (directory / "stray-before-scoring.txt").write_text("", encoding="utf-8")
    assert "- storage check: empty" in _report_text(tmp_path, directory)
