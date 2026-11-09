"""The outputs of a tuned main run: the per-fold records its children write and the files the run may hold."""

import ast
import json
import subprocess
import sys

import numpy as np
import pandas as pd
import pytest

from src.models import artifacts, runner
from src.models import pipeline_common as common
from src.models import scorer, tuning

ROWS = 240
PREDICTORS = {
    "numeric_predictors": ["num_a", "num_b"],
    "string_predictors": ["str_a"],
    "eligible_predictors": ["num_a", "num_b", "str_a"],
    "excluded_sources": [],
}
CONFIGURATIONS = {"T": PREDICTORS}


def _fold():
    generator = np.random.default_rng(17)
    development = pd.DataFrame(
        {
            common.KEY_COLUMN: np.arange(ROWS, dtype=np.int64),
            common.LABEL_COLUMN: (np.arange(ROWS) % 3 == 0).astype(np.int64),
            "num_a": generator.normal(size=ROWS),
            "num_b": generator.normal(size=ROWS),
            "str_a": ["x" if index % 2 else "y" for index in range(ROWS)],
        }
    )
    return runner.split_fold(development, np.arange(ROWS) % 5, 0)


def _tuned_directory(tmp_path):
    root = tmp_path / "run"
    (root / artifacts.WORK_DIRECTORY_NAME).mkdir(parents=True)
    (root / artifacts.MANIFEST_NAME).write_text("{}", encoding="utf-8")
    (root / "lr").mkdir()
    (root / artifacts.oof_predictions_path("lr")).write_text("", encoding="utf-8")
    fold_directory = artifacts.fold_job_directory(root, 0, "lr")
    fold_directory.mkdir(parents=True)
    for name in (artifacts.COLUMN_MAP_NAME, *artifacts.FOLD_RECORD_NAMES):
        (fold_directory / name).write_text("", encoding="utf-8")
    return root


def test_t_child_writes_fold_records_beside_the_column_map_and_woe_tables(tmp_path):
    run = tmp_path / "run"
    data = _fold()
    job = {
        "job_kind": "configuration",
        "model": "lr_woe",
        "configuration": "T",
        "fold": 0,
        "params": {"C": 1.0, "woe_bins": 5, "woe_top_k": "all"},
    }
    spec = runner.fold_job_spec(job, CONFIGURATIONS, run, True, returns_margins=True, writes_fold_records=True)
    result = runner.fit_fold_job(spec, data.train, data.valid)
    directory = artifacts.fold_job_directory(run, 0, "lr_woe")
    names = {*artifacts.FOLD_ARTIFACT_NAMES, *artifacts.FOLD_RECORD_NAMES}
    assert {path.name for path in directory.iterdir()} == names
    assert set(result.record["fold_artifacts"]) == names
    assert all(artifacts.file_sha256(directory / name) == digest for name, digest in result.record["fold_artifacts"].items())
    assert artifacts.tuned_run_storage_violations(run) == []


def test_a_run_with_fold_artifacts_only_still_refuses_fold_records(tmp_path):
    run = tmp_path / "run"
    data = _fold()
    job = {"job_kind": "configuration", "model": "lr", "configuration": "T", "fold": 0}
    runner.fit_fold_job(runner.fold_job_spec(job, CONFIGURATIONS, run, True), data.train, data.valid)
    directory = artifacts.fold_job_directory(run, 0, "lr")
    assert {path.name for path in directory.iterdir()} == {artifacts.COLUMN_MAP_NAME}
    (directory / artifacts.FOLD_RECORD_NAME).write_text("{}", encoding="utf-8")
    assert f"fold-0/lr/{artifacts.FOLD_RECORD_NAME}" in artifacts.storage_violations(run, fold_artifacts=True)


def test_tuned_run_storage_accepts_scores_and_marker_only_after_the_scorer(tmp_path):
    root = _tuned_directory(tmp_path)
    assert artifacts.tuned_run_storage_violations(root) == []
    (root / "lr" / artifacts.SCORES_NAME).write_text("{}", encoding="utf-8")
    (root / artifacts.SCORER_BLOCKED_NAME).write_text("", encoding="utf-8")
    assert set(artifacts.tuned_run_storage_violations(root)) == {f"lr/{artifacts.SCORES_NAME}", artifacts.SCORER_BLOCKED_NAME}
    assert artifacts.tuned_run_storage_violations(root, after_scoring=True) == []


def test_tuned_run_storage_lists_a_stray_file_and_a_symlink(tmp_path):
    root = _tuned_directory(tmp_path)
    (root / "stray.txt").write_text("", encoding="utf-8")
    (root / artifacts.FOLD_JOB_LOG_NAME).write_text("", encoding="utf-8")
    (root / "lr" / "link").symlink_to(root / "stray.txt")
    assert set(artifacts.tuned_run_storage_violations(root, after_scoring=True)) == {
        "stray.txt",
        artifacts.FOLD_JOB_LOG_NAME,
        "lr/link",
    }


LAUNCH_ROWS = 40
STUDY_ID = "step34-study-01"
TUNED_ID = "step34-tmain-01"
CODE = "OD-P3-9"
LAUNCH_APPROVAL = {
    "status": runner.APPROVED, "approval_code": CODE, "commit": "c" * 40, "plan_sha256": "e" * 64, "protocol_sha256": "d" * 64,
}
FAILURES = [
    (runner.ERROR, ["fold-job-error"]),
    (runner.BLOCKED, ["n-max-without-confirmed-stop"]),
    (runner.BLOCKED, ["inconsistent-stop-record"]),
    (runner.TIMEOUT, ["fold-job-timeout"]),
    (runner.CRASHED, ["no-record"]),
]


def _launch_load():
    frame = pd.DataFrame(
        {
            common.KEY_COLUMN: np.arange(LAUNCH_ROWS, dtype=np.int64),
            common.LABEL_COLUMN: (np.arange(LAUNCH_ROWS) % 2).astype(np.int64),
            "num_a": np.arange(LAUNCH_ROWS, dtype=np.float64),
            "num_b": np.arange(LAUNCH_ROWS, dtype=np.float64),
            "str_a": ["x"] * LAUNCH_ROWS,
        }
    )
    return runner.DevelopmentLoad(status=runner.LOADED, reasons=[], development=frame, folds=np.arange(LAUNCH_ROWS) % 5, checks={})


def _job_entry(spec, status=runner.COMPLETED, reasons=()):
    return {
        "job": {field: spec[field] for field in runner.JOB_SUMMARY_FIELDS},
        "status": status,
        "reasons": list(reasons),
        "startup_seconds": 1.0,
        "total_seconds": 2.0,
        "child": None,
        "prediction": None,
    }


def _good_job(spec, data, *, code_root, work_directory):
    values = (np.asarray(data.valid_positions) % 7 + 1) / 10.0
    margins = None if spec["model"] == "rf" else values - 0.5
    return runner.FoldJobOutcome(status=runner.COMPLETED, entry=_job_entry(spec), values=values, margins=margins)


def _launch_argv(tmp_path, command, run_id, extra=()):
    root = tmp_path / "repository"
    root.mkdir(exist_ok=True)
    configuration = tmp_path / "configuration.json"
    configuration.write_bytes(artifacts.canonical_json(PREDICTORS))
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


def _study(tmp_path, monkeypatch):
    monkeypatch.setattr(tuning, "run_launcher_approval_check", lambda *args, **kwargs: dict(LAUNCH_APPROVAL))
    monkeypatch.setattr(runner, "_load_for_launch", lambda *args, **kwargs: _launch_load())
    monkeypatch.setattr(runner, "run_fold_job", _good_job)
    monkeypatch.setattr(scorer, "tuning_approval_check", lambda *args, **kwargs: {"status": scorer.APPROVED})
    monkeypatch.setattr(tuning, "config_hash", lambda *args, **kwargs: "h" * 64)
    monkeypatch.setattr(tuning, "TRIAL_BUDGET", dict.fromkeys(artifacts.MODELS, 2))
    assert tuning.main(_launch_argv(tmp_path, "study", STUDY_ID)) == 0


def _tuned(tmp_path, monkeypatch, job=_good_job):
    monkeypatch.setattr(runner, "run_fold_job", job)
    return tuning.main(_launch_argv(tmp_path, "tuned-main", TUNED_ID, ("--study-run-id", STUDY_ID)))


def _directory(tmp_path, run_id):
    return artifacts.run_directory(tmp_path / "artifacts", tuning.STEP, run_id)


def _read_manifest(tmp_path, run_id):
    return json.loads((_directory(tmp_path, run_id) / artifacts.MANIFEST_NAME).read_bytes())


def _failing_at(model, fold, status, reasons):
    def job(spec, data, *, code_root, work_directory):
        if (spec["model"], spec["fold"]) == (model, fold):
            return runner.FoldJobOutcome(status=status, entry=_job_entry(spec, status, reasons), values=None)
        return _good_job(spec, data, code_root=code_root, work_directory=work_directory)

    return job


def _shifted(model):
    def job(spec, data, *, code_root, work_directory):
        outcome = _good_job(spec, data, code_root=code_root, work_directory=work_directory)
        if spec["model"] == model:
            outcome.values = outcome.values + 1e-3
        return outcome

    return job


def _trial_vector(tmp_path):
    positions = np.arange(10, dtype=np.int64)
    values = (positions + 1) / 20.0
    path = tmp_path / "trial" / artifacts.OOF_PREDICTIONS_NAME
    digest = artifacts.write_oof_predictions(path, positions % 5, positions, positions % 2, values)
    return path, digest, positions, values


def test_fold_job_error_leaves_no_run_end_record(tmp_path, monkeypatch):
    _study(tmp_path, monkeypatch)
    assert _tuned(tmp_path, monkeypatch, _failing_at("lightgbm", 2, runner.ERROR, ["fold-job-error"])) == 2
    manifest = _read_manifest(tmp_path, TUNED_ID)
    assert artifacts.RUN_END_FIELD not in manifest
    assert manifest["halted"] is True and manifest["stop_reasons"] == ["fold-job-error"]


def test_blocked_comparison_leaves_no_run_end_record(tmp_path, monkeypatch):
    _study(tmp_path, monkeypatch)
    assert _tuned(tmp_path, monkeypatch, _shifted("rf")) == 2
    manifest = _read_manifest(tmp_path, TUNED_ID)
    assert artifacts.RUN_END_FIELD not in manifest
    assert manifest["t_comparison"]["rf"] == artifacts.COMPARISON_BLOCKED


def test_no_fold_job_of_a_later_model_starts_after_a_blocked_comparison(tmp_path, monkeypatch):
    _study(tmp_path, monkeypatch)
    shifted, started = _shifted("lr"), []

    def job(spec, data, *, code_root, work_directory):
        started.append(spec["model"])
        return shifted(spec, data, code_root=code_root, work_directory=work_directory)

    assert _tuned(tmp_path, monkeypatch, job) == 2
    assert list(dict.fromkeys(started)) == ["lr_woe", "lr"]


def test_run_end_is_the_last_write_of_the_launcher(tmp_path, monkeypatch):
    _study(tmp_path, monkeypatch)
    finalise, seen = artifacts.finalise_run_manifest, {}

    def spy(directory, manifest):
        seen["files"] = artifacts.directory_artifacts(directory)
        seen["run_end"] = manifest.get(artifacts.RUN_END_FIELD)
        seen["digest"] = finalise(directory, manifest)
        return seen["digest"]

    monkeypatch.setattr(artifacts, "finalise_run_manifest", spy)
    assert _tuned(tmp_path, monkeypatch) == 0
    root = _directory(tmp_path, TUNED_ID)
    assert seen["run_end"] == artifacts.run_end_record()
    assert artifacts.directory_artifacts(root) == seen["files"]
    assert artifacts.file_sha256(root / artifacts.MANIFEST_NAME) == seen["digest"]


def test_manifest_of_a_killed_run_records_the_code_and_no_run_end(tmp_path, monkeypatch):
    _study(tmp_path, monkeypatch)

    def job(spec, data, *, code_root, work_directory):
        raise KeyboardInterrupt

    with pytest.raises(KeyboardInterrupt):
        _tuned(tmp_path, monkeypatch, job)
    manifest = _read_manifest(tmp_path, TUNED_ID)
    assert manifest[artifacts.MANIFEST_STATE] == artifacts.MANIFEST_STARTED
    assert manifest["approval"]["approval_code"] == CODE
    assert artifacts.RUN_END_FIELD not in manifest


@pytest.mark.parametrize("status, reasons", FAILURES)
def test_tuned_main_run_stops_on_each_fold_job_failure(tmp_path, monkeypatch, status, reasons):
    _study(tmp_path, monkeypatch)
    assert _tuned(tmp_path, monkeypatch, _failing_at("lr", 1, status, reasons)) == 2
    manifest = _read_manifest(tmp_path, TUNED_ID)
    assert manifest["halted"] is True and manifest["stop_reasons"] == reasons
    assert artifacts.RUN_END_FIELD not in manifest
    assert not (_directory(tmp_path, TUNED_ID) / "rf").exists()


def test_comparison_within_the_tolerance_is_recorded(tmp_path, monkeypatch):
    _study(tmp_path, monkeypatch)
    assert _tuned(tmp_path, monkeypatch) == 0
    manifest = _read_manifest(tmp_path, TUNED_ID)
    assert manifest["t_comparison"] == dict.fromkeys(artifacts.MODELS, tuning.WITHIN_TOLERANCE)
    assert manifest[artifacts.RUN_END_FIELD] == artifacts.run_end_record()
    path, digest, positions, values = _trial_vector(tmp_path)
    assert tuning.compare_with_best_trial(path, digest, positions, values + 1e-16)[0] == tuning.WITHIN_TOLERANCE


def test_difference_beyond_the_tolerance_is_blocked(tmp_path):
    path, digest, positions, values = _trial_vector(tmp_path)
    assert tuning.compare_with_best_trial(path, digest, positions, values + 1e-3) == (
        artifacts.COMPARISON_BLOCKED, ["difference-beyond-the-tolerance"]
    )


def test_missing_vector_is_blocked(tmp_path):
    path, digest, positions, values = _trial_vector(tmp_path)
    assert tuning.compare_with_best_trial(tmp_path / "absent", None, positions, values)[1] == ["vector-missing"]
    assert tuning.compare_with_best_trial(path, digest, positions, None)[1] == ["vector-missing"]


def test_hashes_only_is_blocked(tmp_path):
    _, digest, positions, values = _trial_vector(tmp_path)
    assert tuning.compare_with_best_trial(tmp_path / "absent", digest, positions, values) == (
        artifacts.COMPARISON_BLOCKED, ["hashes-only"]
    )


def test_row_identity_mismatch_is_blocked(tmp_path):
    path, digest, positions, values = _trial_vector(tmp_path)
    assert tuning.compare_with_best_trial(path, digest, positions + 100, values)[1] == ["row-identity-mismatch"]


def test_tuned_main_launch_never_imports_the_scoring_module():
    script = (
        "import sys; sys.path.insert(0, sys.argv[1]); from src.models import tuning; "
        "sys.exit(int('src.models.scorer' in sys.modules))"
    )
    assert subprocess.run([sys.executable, "-I", "-B", "-c", script, str(runner.CODE_ROOT)], check=False).returncode == 0
    tree = ast.parse((runner.CODE_ROOT / "src" / "models" / "tuning.py").read_text(encoding="utf-8"))
    launcher = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "launch_tuned_main")
    assert not [node for node in ast.walk(launcher) if isinstance(node, (ast.Import, ast.ImportFrom))]


def test_tuned_main_launch_computes_no_metric(tmp_path, monkeypatch):
    _study(tmp_path, monkeypatch)

    def refuse(*args, **kwargs):
        raise AssertionError("no metric is computed")

    for name in ("registered_metrics", "fold_roc_auc", "roc_auc_score"):
        monkeypatch.setattr(scorer, name, refuse)
    assert _tuned(tmp_path, monkeypatch) == 0


def test_tuned_main_launch_runs_only_the_final_models(tmp_path, monkeypatch):
    _study(tmp_path, monkeypatch)
    study_root = _directory(tmp_path, STUDY_ID)
    path = study_root / "xgboost" / artifacts.T_RECORD_NAME
    record = json.loads(path.read_bytes())
    path.write_bytes(artifacts.canonical_json({**record, "t_status": tuning.HELD_T}))
    manifest = json.loads((study_root / artifacts.MANIFEST_NAME).read_bytes())
    manifest["artifacts"][f"xgboost/{artifacts.T_RECORD_NAME}"] = artifacts.file_sha256(path)
    (study_root / artifacts.MANIFEST_NAME).write_bytes(artifacts.canonical_json(manifest))
    started = []

    def job(spec, data, *, code_root, work_directory):
        started.append(spec["model"])
        return _good_job(spec, data, code_root=code_root, work_directory=work_directory)

    assert _tuned(tmp_path, monkeypatch, job) == 0
    assert set(started) == set(artifacts.MODELS) - {"xgboost"}
    assert _read_manifest(tmp_path, TUNED_ID)["models"] == [model for model in artifacts.MODELS if model != "xgboost"]


def test_tuned_main_launch_opens_no_trial_log(tmp_path, monkeypatch):
    _study(tmp_path, monkeypatch)
    for model in artifacts.MODELS:
        (_directory(tmp_path, STUDY_ID) / model / artifacts.TRIAL_LOG_NAME).unlink()
    assert _tuned(tmp_path, monkeypatch) == 0


def test_tuned_main_launch_is_blocked_when_a_t_record_differs_from_the_study_manifest(tmp_path, monkeypatch, capsys):
    _study(tmp_path, monkeypatch)
    path = _directory(tmp_path, STUDY_ID) / "lr" / artifacts.T_RECORD_NAME
    path.write_bytes(path.read_bytes() + b" ")
    assert _tuned(tmp_path, monkeypatch) == 2
    assert not _directory(tmp_path, TUNED_ID).exists()
    assert "t-record-differs-from-the-study-manifest" in capsys.readouterr().out


def test_non_empty_tuned_run_storage_stops_the_run(tmp_path, monkeypatch):
    _study(tmp_path, monkeypatch)

    def job(spec, data, *, code_root, work_directory):
        (work_directory / "left-over").write_text("", encoding="utf-8")
        return _good_job(spec, data, code_root=code_root, work_directory=work_directory)

    assert _tuned(tmp_path, monkeypatch, job) == 2
    manifest = _read_manifest(tmp_path, TUNED_ID)
    assert manifest["stop_reasons"] == [runner.STORAGE_VIOLATION]
    assert artifacts.RUN_END_FIELD not in manifest


def test_manifest_names_the_study_run(tmp_path, monkeypatch):
    _study(tmp_path, monkeypatch)
    assert _tuned(tmp_path, monkeypatch) == 0
    manifest = _read_manifest(tmp_path, TUNED_ID)
    assert manifest["study_run_id"] == STUDY_ID
    assert manifest["run_kind"] == artifacts.TUNED_MAIN_RUN


def test_tuned_main_launch_is_blocked_when_the_study_launch_ended_blocked(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(tuning, "run_launcher_approval_check", lambda *args, **kwargs: dict(LAUNCH_APPROVAL))
    monkeypatch.setattr(runner, "_load_for_launch", lambda *args, **kwargs: _launch_load())
    monkeypatch.setattr(runner, "run_fold_job", _failing_at("rf", 0, runner.TIMEOUT, ["fold-job-timeout"]))
    monkeypatch.setattr(scorer, "tuning_approval_check", lambda *args, **kwargs: {"status": scorer.APPROVED})
    monkeypatch.setattr(tuning, "config_hash", lambda *args, **kwargs: "h" * 64)
    monkeypatch.setattr(tuning, "TRIAL_BUDGET", dict.fromkeys(artifacts.MODELS, 2))
    assert tuning.main(_launch_argv(tmp_path, "study", STUDY_ID)) == 2
    study = _read_manifest(tmp_path, STUDY_ID)
    assert study["halted"] is False and study["launch_status"] == "BLOCKED"
    capsys.readouterr()
    assert _tuned(tmp_path, monkeypatch) == 2
    assert "study-launch-not-ended-cleanly" in capsys.readouterr().out
    assert not _directory(tmp_path, TUNED_ID).exists()


def test_difference_just_above_the_tolerance_is_blocked(tmp_path):
    path, digest, positions, values = _trial_vector(tmp_path)
    assert tuning.compare_with_best_trial(path, digest, positions, values + 2e-15) == (
        artifacts.COMPARISON_BLOCKED, ["difference-beyond-the-tolerance"]
    )


def test_manifest_of_the_tuned_main_run_records_the_tolerance(tmp_path, monkeypatch):
    _study(tmp_path, monkeypatch)
    assert _tuned(tmp_path, monkeypatch) == 0
    assert _read_manifest(tmp_path, TUNED_ID)["rerun_tolerance"] == 1e-15
