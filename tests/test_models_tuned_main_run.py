"""The outputs of a tuned main run: the per-fold records its children write and the files the run may hold."""

import numpy as np
import pandas as pd

from src.models import artifacts, runner
from src.models import pipeline_common as common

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
