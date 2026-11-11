"""The storage checks of a configuration run and of a comparison directory, and the fold-job specification of the
jobs that write per-fold records, on synthetic inputs."""

import pytest

from src.models import artifacts, fold_procedure, runner

PREDICTORS = {"numeric_predictors": ["AMT_X"], "string_predictors": [], "eligible_predictors": ["AMT_X"],
              "excluded_sources": []}
CONFIGURATIONS = {name: dict(PREDICTORS) for name in ("T", "X", "CW", "D", "U")}


def _configuration_run(tmp_path, fold_artifacts=False):
    directory = tmp_path / "step35-cw-01"
    (directory / artifacts.WORK_DIRECTORY_NAME).mkdir(parents=True)
    (directory / artifacts.MANIFEST_NAME).write_bytes(b"{}\n")
    for model in ("lr", "rf"):
        (directory / model).mkdir()
        (directory / artifacts.oof_predictions_path(model)).write_bytes(b"oof")
        for fold in artifacts.FOLDS:
            fold_directory = directory / f"fold-{fold}" / model
            fold_directory.mkdir(parents=True)
            for name in artifacts.FOLD_RECORD_NAMES:
                (fold_directory / name).write_bytes(b"record")
            if fold_artifacts:
                (fold_directory / artifacts.COLUMN_MAP_NAME).write_bytes(b"map")
    return directory


def test_configuration_storage_check_is_empty_for_the_allowed_files(tmp_path):
    assert artifacts.configuration_run_storage_violations(_configuration_run(tmp_path)) == []


def test_configuration_storage_check_reports_an_extra_file(tmp_path):
    directory = _configuration_run(tmp_path)
    (directory / "lr" / "extra.parquet").write_bytes(b"extra")
    assert artifacts.configuration_run_storage_violations(directory) == ["lr/extra.parquet"]


def test_configuration_storage_check_after_scoring_allows_scores_and_marker(tmp_path):
    directory = _configuration_run(tmp_path)
    (directory / "lr" / artifacts.SCORES_NAME).write_bytes(b"{}\n")
    (directory / artifacts.SCORER_BLOCKED_NAME).write_bytes(b"")
    assert sorted(artifacts.configuration_run_storage_violations(directory)) == sorted(
        [artifacts.SCORER_BLOCKED_NAME, f"lr/{artifacts.SCORES_NAME}"]
    )
    assert artifacts.configuration_run_storage_violations(directory, after_scoring=True) == []


def test_a1_in_a_cw_run_is_an_extra_file(tmp_path):
    directory = _configuration_run(tmp_path, fold_artifacts=True)
    violations = artifacts.configuration_run_storage_violations(directory)
    assert violations and all(path.endswith(artifacts.COLUMN_MAP_NAME) for path in violations)
    assert artifacts.configuration_run_storage_violations(directory, fold_artifacts=True) == []


def test_comparison_storage_check_reports_an_extra_file(tmp_path):
    directory = tmp_path / "comparisons-01"
    directory.mkdir()
    (directory / artifacts.COMPARISON_RESULTS_NAME).write_bytes(b"{}\n")
    (directory / artifacts.COMPARISON_BLOCKED_NAME).write_bytes(b"")
    assert artifacts.comparison_storage_violations(directory) == []
    (directory / "scores.json").write_bytes(b"{}\n")
    (directory / "nested").mkdir()
    assert artifacts.comparison_storage_violations(directory) == ["nested", "scores.json"]


def _job(job_kind, configuration, model="lr", fold=0):
    return {"job_kind": job_kind, "model": model, "configuration": configuration, "fold": fold}


@pytest.mark.parametrize("configuration", ["T", "X"])
def test_t_and_x_fold_job_specification_unchanged(tmp_path, configuration):
    spec = runner.fold_job_spec(
        _job("configuration", configuration), CONFIGURATIONS, tmp_path, True, returns_margins=True,
        writes_fold_records=True, allow_plan_rows=True,
    )
    assert spec == {
        "job_kind": "configuration",
        "context": "configuration",
        "model": "lr",
        "configuration": configuration,
        "fold": 0,
        "params": {},
        "baseline": False,
        "weighting": None,
        "n_max": fold_procedure.N_MAX,
        **{field: list(PREDICTORS[field]) for field in runner.CONFIGURATION_FIELDS},
        "fold_artifact_directory": str(artifacts.fold_job_directory(tmp_path, 0, "lr")),
        "accepted_cases": [],
        "returns_margins": True,
        "writes_fold_records": True,
    }
    without_records = runner.fold_job_spec(_job("configuration", configuration), CONFIGURATIONS, tmp_path, True)
    assert without_records["fold_artifact_directory"] == spec["fold_artifact_directory"]
    assert "writes_fold_records" not in without_records and "writes_fold_artifacts" not in without_records


@pytest.mark.parametrize("job, fold_artifacts", [
    (_job("trial", "D"), True),
    (_job("configuration", "D"), True),
    (_job("u", "U"), False),
])
def test_trial_and_u_jobs_still_refused_per_fold_records(tmp_path, job, fold_artifacts):
    with pytest.raises(ValueError, match="per-fold records are written only for a configuration job"):
        runner.fold_job_spec(job, CONFIGURATIONS, tmp_path, fold_artifacts, writes_fold_records=True)
