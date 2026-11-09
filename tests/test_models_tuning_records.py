"""The records of a study launch: the margins its children send, the out-of-fold paths and the files it may hold."""

import numpy as np
import pandas as pd
import pytest

from src.models import artifacts, runner
from src.models import pipeline_common as common

ROWS = 240
PREDICTORS = {
    "numeric_predictors": ["num_a", "num_b"],
    "string_predictors": ["str_a"],
    "eligible_predictors": ["num_a", "num_b", "str_a"],
    "excluded_sources": [],
}
CONFIGURATIONS = {"D": PREDICTORS, "T": PREDICTORS, "U": PREDICTORS}


def _fold():
    generator = np.random.default_rng(13)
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


def _job(job_kind, model, configuration):
    return {"job_kind": job_kind, "model": model, "configuration": configuration, "fold": 0}


def _study_directory(tmp_path):
    root = tmp_path / "run"
    (root / artifacts.WORK_DIRECTORY_NAME).mkdir(parents=True)
    (root / artifacts.MANIFEST_NAME).write_text("{}", encoding="utf-8")
    (root / artifacts.BEST_PARAMS_NAME).write_text("{}", encoding="utf-8")
    for model in artifacts.MODELS:
        (root / model / "trial-3").mkdir(parents=True)
        (root / model / artifacts.TRIAL_LOG_NAME).write_text("", encoding="utf-8")
        (root / model / artifacts.T_RECORD_NAME).write_text("{}", encoding="utf-8")
        (root / artifacts.trial_oof_path(model, 3)).write_text("", encoding="utf-8")
    return root


@pytest.mark.parametrize("job_kind, configuration", [("trial", "D"), ("configuration", "T")])
@pytest.mark.parametrize("model, sends", [("lr", True), ("rf", False)])
def test_trial_and_t_children_send_margins_except_the_forest(tmp_path, job_kind, configuration, model, sends):
    work = tmp_path / "work"
    work.mkdir()
    spec = runner.fold_job_spec(_job(job_kind, model, configuration), CONFIGURATIONS, tmp_path / "run", True, returns_margins=True)
    outcome = runner.run_fold_job(spec, _fold(), code_root=runner.CODE_ROOT, work_directory=work)
    assert outcome.status == runner.COMPLETED
    assert (outcome.margins is not None) is sends


def test_timing_and_u_jobs_are_unchanged_by_the_margin_key(tmp_path):
    data = _fold()
    timing = runner.fold_job_spec(_job("u", "lr", "U"), CONFIGURATIONS, tmp_path)
    scoring = runner.fold_job_spec(_job(runner.U_SCORING_JOB, "lr", "U"), CONFIGURATIONS, tmp_path, u_scoring=True)
    assert "returns_margins" not in timing and "returns_margins" not in scoring
    assert "writes_fold_records" not in timing and "writes_fold_records" not in scoring
    assert runner.fit_fold_job(timing, data.train, data.valid).margins is None
    assert runner.fit_fold_job(scoring, data.train, data.valid).margins is not None


def test_trial_specification_writes_no_fold_artifacts(tmp_path):
    spec = runner.fold_job_spec(_job("trial", "lr", "D"), CONFIGURATIONS, tmp_path, True)
    assert spec["fold_artifact_directory"] is None
    with pytest.raises(ValueError, match="per-fold records"):
        runner.fold_job_spec(_job("trial", "lr", "D"), CONFIGURATIONS, tmp_path, True, writes_fold_records=True)


def test_trial_out_of_fold_path_names_the_model_and_the_trial():
    assert artifacts.trial_oof_path("lr", 3) == f"lr/trial-3/{artifacts.OOF_PREDICTIONS_NAME}"


@pytest.mark.parametrize("model, number", [("lr", -1), ("lr", True), ("lr", "3"), ("unknown", 3)])
def test_trial_out_of_fold_path_refuses_a_wrong_model_or_number(model, number):
    with pytest.raises(ValueError):
        artifacts.trial_oof_path(model, number)


def test_study_storage_accepts_only_its_listed_files(tmp_path):
    assert artifacts.study_storage_violations(_study_directory(tmp_path)) == []


def test_study_storage_lists_a_stray_file_and_a_symlink(tmp_path):
    root = _study_directory(tmp_path)
    (root / "stray.txt").write_text("", encoding="utf-8")
    (root / artifacts.FOLD_JOB_LOG_NAME).write_text("", encoding="utf-8")
    (root / artifacts.WORK_DIRECTORY_NAME / "left-over").write_text("", encoding="utf-8")
    (root / "lr" / "trial-x").mkdir()
    (root / "lr" / "link").symlink_to(root / "stray.txt")
    assert set(artifacts.study_storage_violations(root)) == {
        "stray.txt",
        artifacts.FOLD_JOB_LOG_NAME,
        f"{artifacts.WORK_DIRECTORY_NAME}/left-over",
        "lr/trial-x",
        "lr/link",
    }
