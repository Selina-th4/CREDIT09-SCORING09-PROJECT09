"""The two reports of the tuning runs, on synthetic records with a sentinel in every field that must not appear."""

import json

import pytest

from src.models import artifacts, run_report, scorer
from src.models import pipeline_common as common

PINNED = "9" * 64
PREDICTION_HASH = "1" * 64
KEY_HASH = "2" * 64
SECONDS = 1234.5678
MEMORY = 987654321
FOLD_TRAIN_ROWS = 246813
ROW_COUNT = 61703
ROC_AUC = 0.7123456789
STUDY_ID = "step34-study-01"
TUNED_ID = "step34-tmain-01"


def _entry(model="lr", fold=0, status="completed", reasons=(), cases=()):
    return {
        "job": {"job_kind": "trial", "model": model, "fold": fold},
        "status": status,
        "reasons": list(reasons),
        "total_seconds": SECONDS,
        "startup_seconds": SECONDS,
        "peak_memory_bytes_seen_by_parent": MEMORY,
        "child": {"peak_memory_bytes": MEMORY, "fold_train_rows": FOLD_TRAIN_ROWS, "blocking_cases": list(cases)},
        "prediction": {"status": "hashed", "prediction_sha256": PREDICTION_HASH, "row_count": ROW_COUNT, "key_sha256": KEY_HASH},
    }


def _common(run_kind, run_id, fold_jobs):
    return {
        "run_kind": run_kind,
        artifacts.MANIFEST_STATE: artifacts.MANIFEST_FINAL,
        "run_id": run_id,
        "halted": False,
        "stop_reasons": [],
        "storage_violations": [],
        "development_checks": {"identifier_check": "equal"},
        "approval": {"approval_code": "OD-P3-9"},
        "inputs": {"pinned_identifiers_sha256": PINNED},
        "fold_jobs": fold_jobs,
    }


def _study_manifest(fold_jobs=None, **changes):
    studies = [
        {
            "model": "lr", "n_trials_started": 16, "n_trials_complete": 15, "trials_opened_after_window": 0,
            "study_status": "complete", "t_status": "FINAL", "dec060_status": "not-flagged", "window_overrun_seconds": SECONDS,
            "objective": ROC_AUC,
        }
    ]
    return {
        **_common(artifacts.STUDY_RUN, STUDY_ID, [_entry()] if fold_jobs is None else fold_jobs),
        "launch_status": "completed",
        "studies": studies,
        **changes,
    }


def _tuned_manifest(fold_jobs=None, **changes):
    return {
        **_common(artifacts.TUNED_MAIN_RUN, TUNED_ID, [_entry()] if fold_jobs is None else fold_jobs),
        "study_run_id": STUDY_ID,
        "models": ["lr", "rf"],
        "t_comparison": {"lr": "WITHIN-TOLERANCE", "rf": "BLOCKED"},
        **changes,
    }


def _write_run(tmp_path, manifest):
    directory = tmp_path / "runs" / manifest["run_id"]
    directory.mkdir(parents=True)
    return directory, artifacts.sha256_bytes(_save(directory, manifest))


def _save(directory, manifest):
    data = artifacts.canonical_json(manifest)
    (directory / artifacts.MANIFEST_NAME).write_bytes(data)
    return data


def _report(tmp_path, name, digest):
    output = tmp_path / "report.md"
    code = run_report.main(
        [name, "--runs-directory", str(tmp_path / "runs"), "--manifest-sha256", digest, "--output", str(output),
         "--physical-memory-bytes", "1000"]
    )
    return code, output


def _assert_no_excluded_value(text):
    for value in (PINNED, PREDICTION_HASH, KEY_HASH, str(SECONDS), str(MEMORY), str(FOLD_TRAIN_ROWS), str(ROW_COUNT), str(ROC_AUC)[:7]):
        assert value not in text


def test_study_report_shows_trials_statuses_and_no_metric(tmp_path):
    _, digest = _write_run(tmp_path, _study_manifest())
    code, output = _report(tmp_path, "study", digest)
    text = output.read_text(encoding="utf-8")
    assert code == 0
    for words in ("trials started 16", "trials complete 15", "study_status complete", "t_status FINAL", "dec060_status not-flagged"):
        assert words in text
    _assert_no_excluded_value(text)


def test_tuned_main_report_shows_the_comparison_and_no_metric(tmp_path):
    directory, _ = _write_run(tmp_path, _tuned_manifest())
    (directory / "lr").mkdir()
    scores = {"per_fold": [{"roc_auc": ROC_AUC, "brier_score": 0.1876543, "log_loss": 0.2876543}], "mean_roc_auc": ROC_AUC, "dec060_status": "not-flagged"}
    (directory / "lr" / scorer.SCORES_NAME).write_bytes(artifacts.canonical_json(scores))
    digest = artifacts.file_sha256(directory / artifacts.MANIFEST_NAME)
    code, output = _report(tmp_path, "tuned-main", digest)
    text = output.read_text(encoding="utf-8")
    assert code == 0
    assert "model lr: WITHIN-TOLERANCE" in text and "model rf: BLOCKED" in text
    assert "model lr: scored; dec060_status not-flagged" in text
    assert "model rf: not scored" in text
    assert f"study run: {STUDY_ID}" in text
    _assert_no_excluded_value(text)
    assert "0.1876543" not in text


@pytest.mark.parametrize(
    "report, manifest", [("study", _study_manifest()), ("tuned-main", _tuned_manifest())]
)
def test_reports_hold_no_time_memory_row_count_or_key_hash(tmp_path, report, manifest):
    _, digest = _write_run(tmp_path, manifest)
    code, output = _report(tmp_path, report, digest)
    assert code == 0
    _assert_no_excluded_value(output.read_text(encoding="utf-8"))


def test_report_is_refused_when_a_forbidden_value_reaches_it(tmp_path, capsys):
    manifest = _study_manifest(run_id=PINNED)
    directory = tmp_path / "runs" / STUDY_ID
    directory.mkdir(parents=True)
    digest = artifacts.sha256_bytes(_save(directory, manifest))
    code, output = _report(tmp_path, "study", digest)
    assert code == 2
    assert not output.exists()
    assert capsys.readouterr().out.startswith("REFUSED")


def test_a_scored_metric_is_a_forbidden_value(tmp_path):
    directory = tmp_path / "run"
    (directory / "lr").mkdir(parents=True)
    scores = {"per_fold": [{"roc_auc": ROC_AUC}], "mean_log_loss": 0.25}
    (directory / "lr" / scorer.SCORES_NAME).write_bytes(artifacts.canonical_json(scores))
    assert run_report.scored_metric_values({"models": ["lr", "rf"]}, directory) == {str(ROC_AUC), "0.25"}


@pytest.mark.parametrize("report, build", [("study", _study_manifest), ("tuned-main", _tuned_manifest)])
def test_report_names_model_fold_predictor_and_case_of_a_stopped_run(tmp_path, report, build):
    case = {"predictor": "flag", "case": common.ALL_ONE, "accepted_row": None}
    jobs = [_entry(status="blocked", reasons=["lr-predictor-all-one-or-all-missing"], cases=[case])]
    _, digest = _write_run(tmp_path, build(fold_jobs=jobs, halted=True, stop_reasons=["lr-predictor-all-one-or-all-missing"]))
    _, output = _report(tmp_path, report, digest)
    text = output.read_text(encoding="utf-8")
    assert "- model lr, fold 0, predictor flag, case two, all one: fold-job BLOCKED" in text
    assert "lr-predictor-all-one-or-all-missing" in text


def test_a_case_repeated_by_the_trials_of_one_model_is_named_once(tmp_path):
    case = {"predictor": "flag", "case": common.ALL_ONE, "accepted_row": "OD-P3-148"}
    _, digest = _write_run(tmp_path, _study_manifest(fold_jobs=[_entry(cases=[case]), _entry(cases=[case])]))
    _, output = _report(tmp_path, "study", digest)
    assert output.read_text(encoding="utf-8").count("accepted by OD-P3-148") == 1


def test_report_of_a_run_with_no_final_manifest_says_so(tmp_path):
    manifest = {"run_kind": artifacts.STUDY_RUN, artifacts.MANIFEST_STATE: artifacts.MANIFEST_STARTED, "run_id": STUDY_ID}
    _, digest = _write_run(tmp_path, manifest)
    code, output = _report(tmp_path, "study", digest)
    assert code == 0
    assert "started, the run has no final manifest" in output.read_text(encoding="utf-8")


def test_report_tool_opens_no_trial_log(tmp_path):
    directory, digest = _write_run(tmp_path, _study_manifest())
    (directory / "lr").mkdir()
    (directory / "lr" / artifacts.TRIAL_LOG_NAME).write_text(json.dumps({"per_fold_roc_auc": [ROC_AUC]}), encoding="utf-8")
    code, output = _report(tmp_path, "study", digest)
    assert code == 0
    _assert_no_excluded_value(output.read_text(encoding="utf-8"))
    source = (artifacts.Path(run_report.__file__)).read_text(encoding="utf-8")
    assert "TRIAL_LOG_NAME" not in source
