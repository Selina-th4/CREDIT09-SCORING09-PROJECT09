"""The records of a study launch: the margins its children send, the out-of-fold paths and the files it may hold."""

import json

import numpy as np
import pandas as pd
import pytest
from sklearn.linear_model import LogisticRegression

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


LAUNCH_ROWS = 60
SENTINEL = 0.7123456789
RUN_ID = "step34-study-01"
LAUNCH_APPROVAL = {
    "status": runner.APPROVED, "approval_code": "OD-P3-9", "commit": "c" * 40, "plan_sha256": "e" * 64, "protocol_sha256": "d" * 64,
}
FORBIDDEN_FIELDS = {"roc_auc", "per_fold_roc_auc", "objective", "rows", "row_count", "good_count", "bad_count", "fold_train_rows"}
BEST_PARAMS_FIELDS = {
    "schema_version", "protocol_version", "protocol_sha256", "step", "run_id", "code_commit", "configuration", "models",
}
BEST_PARAMS_MODEL_FIELDS = {
    "model", "study_name", "trial_number", "trial_log_sha256", "params", "config_hash", "seed", "study_status", "t_status",
    "dec060_status", "n_trials_started", "n_trials_complete",
}


class _FixedMetric:
    def __init__(self, value=0.75):
        self.value = value

    def per_fold_roc_auc(self, folds, labels, probabilities):
        return [self.value] * len(artifacts.FOLDS)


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


def _entry(spec, status=runner.COMPLETED, reasons=()):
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
    return runner.FoldJobOutcome(status=runner.COMPLETED, entry=_entry(spec), values=values, margins=margins)


def _context(tmp_path, monkeypatch, job=_good_job, metric=None):
    monkeypatch.setattr(runner, "run_fold_job", job)
    monkeypatch.setattr(tuning, "config_hash", lambda *args, **kwargs: "h" * 64)
    tuning.silence_optuna()
    root = tmp_path / "run"
    (root / artifacts.WORK_DIRECTORY_NAME).mkdir(parents=True)
    (root / artifacts.MANIFEST_NAME).write_text("{}", encoding="utf-8")
    load = _launch_load()
    context = tuning.RunContext(
        run_directory=root,
        configurations={tuning.STUDY_CONFIGURATION: PREDICTORS},
        fold_data={fold: runner.split_fold(load.development, load.folds, fold) for fold in artifacts.FOLDS},
        labels=load.development[common.LABEL_COLUMN].to_numpy(),
        accepted_cases=[],
    )
    context.metric = metric or _FixedMetric()
    context.investigate = scorer.investigation_status
    return context


def _launch(tmp_path, monkeypatch, job=_good_job):
    monkeypatch.setattr(tuning, "run_launcher_approval_check", lambda *args, **kwargs: dict(LAUNCH_APPROVAL))
    monkeypatch.setattr(runner, "_load_for_launch", lambda *args, **kwargs: _launch_load())
    monkeypatch.setattr(runner, "run_fold_job", job)
    monkeypatch.setattr(scorer, "tuning_approval_check", lambda *args, **kwargs: {"status": scorer.APPROVED})
    monkeypatch.setattr(tuning, "config_hash", lambda *args, **kwargs: "h" * 64)
    monkeypatch.setattr(tuning, "TRIAL_BUDGET", dict.fromkeys(artifacts.MODELS, 2))
    root = tmp_path / "repository"
    root.mkdir(exist_ok=True)
    configuration = tmp_path / "configuration.json"
    configuration.write_bytes(artifacts.canonical_json(PREDICTORS))
    accepted = tmp_path / "accepted-cases.json"
    accepted.write_text("[]", encoding="utf-8")
    code = tuning.main(
        [
            "study", "--repository-root", str(root), "--split-file", str(root / runner.SPLIT_FILE_PATH),
            "--pinned-split-file-sha256", "a" * 64, "--feature-table", str(root / runner.FEATURE_TABLE_PATH),
            "--pinned-feature-table-sha256", "b" * 64, "--pinned-identifiers-sha256", "9" * 64,
            "--pinned-identifiers-source-sha256", "f" * 64, "--configuration-file", str(configuration),
            "--configuration-sha256", artifacts.file_sha256(configuration), "--artifacts-root", str(tmp_path / "artifacts"),
            "--run-id", RUN_ID, "--code-commit", "c" * 40, "--protocol-version", "9", "--protocol-sha256", "d" * 64,
            "--approval-code", "OD-P3-9", "--accepted-cases", str(accepted),
            "--accepted-cases-sha256", artifacts.file_sha256(accepted),
        ]
    )
    return code, artifacts.run_directory(tmp_path / "artifacts", tuning.STEP, RUN_ID)


def _trial(number, status=tuning.COMPLETE, objective=0.5, dec060=scorer.NOT_TRIGGERED):
    return {
        "trial_number": number, "status": status, "objective": objective, "params": {"C": 1.0}, "dec060_status": dec060,
        "oof_sha256": "a" * 64,
    }


def _field_names(value) -> set:
    if isinstance(value, dict):
        return set(value) | {name for item in value.values() for name in _field_names(item)}
    if isinstance(value, list):
        return {name for item in value for name in _field_names(item)}
    return set()


def test_trial_log_holds_one_canonical_line_per_trial_in_start_order(tmp_path, monkeypatch):
    context = _context(tmp_path, monkeypatch)
    tuning.run_study("lr", 3, 3600, context)
    lines = (context.run_directory / "lr" / artifacts.TRIAL_LOG_NAME).read_bytes().splitlines(keepends=True)
    assert [json.loads(line)["trial_number"] for line in lines] == [0, 1, 2]
    assert all(artifacts.canonical_json(json.loads(line)) == line for line in lines)


@pytest.mark.parametrize(
    "status, reasons, expected",
    [
        (runner.TIMEOUT, ["fold-job-timeout"], "incomplete (timeout)"),
        (runner.ERROR, ["fold-job-error"], "incomplete (error)"),
        (runner.BLOCKED, ["n-max-without-confirmed-stop"], "incomplete (N_max)"),
        (runner.BLOCKED, ["inconsistent-stop-record"], "incomplete (stop record)"),
        (runner.COMPLETED, [], "complete"),
    ],
)
def test_trial_log_records_each_status_of_the_protocol(tmp_path, monkeypatch, status, reasons, expected):
    def job(spec, data, *, code_root, work_directory):
        if status == runner.COMPLETED:
            return _good_job(spec, data, code_root=code_root, work_directory=work_directory)
        return runner.FoldJobOutcome(status=status, entry=_entry(spec, status, reasons), values=None)

    context = _context(tmp_path, monkeypatch, job)
    tuning.run_study("lr", 1, 3600, context)
    written = json.loads((context.run_directory / "lr" / artifacts.TRIAL_LOG_NAME).read_bytes())
    assert written["status"] == expected


def test_t_is_the_best_complete_trial_and_the_lowest_number_on_a_tie():
    records = [_trial(0, objective=0.6), _trial(1, objective=0.8), _trial(2, objective=0.8), _trial(3, objective=0.7)]
    assert tuning.select_t(records)["trial_number"] == 1


def test_incomplete_trial_is_never_t():
    records = [_trial(0, status="incomplete (error)", objective=0.99), _trial(1, objective=0.5)]
    assert tuning.select_t(records)["trial_number"] == 1
    assert tuning.select_t([_trial(0, status="incomplete (error)")]) is None


def test_budget_limited_label():
    assert tuning.study_status(3, 3, 5) == "budget-limited"
    assert tuning.study_status(5, 3, 5) == "complete"
    assert tuning.study_status(2, 0, 5) == "BLOCKED"


def _rf_times_out(spec, data, *, code_root, work_directory):
    if spec["model"] == "rf":
        return runner.FoldJobOutcome(status=runner.TIMEOUT, entry=_entry(spec, runner.TIMEOUT, ["fold-job-timeout"]), values=None)
    return _good_job(spec, data, code_root=code_root, work_directory=work_directory)


def test_study_with_no_complete_trial_is_blocked_and_the_launch_ends_blocked(tmp_path, monkeypatch, capsys):
    code, root = _launch(tmp_path, monkeypatch, _rf_times_out)
    manifest = json.loads((root / artifacts.MANIFEST_NAME).read_bytes())
    assert code == 2
    assert manifest["blocked_studies"] == ["rf"]
    assert manifest["launch_status"] == "BLOCKED" and manifest["halted"] is False
    assert [study["model"] for study in manifest["studies"]] == ["lr_woe", "lr", "rf"]
    assert "BLOCKED" in capsys.readouterr().out


def test_best_params_holds_five_entries_with_null_params_for_a_blocked_study(tmp_path, monkeypatch):
    _, root = _launch(tmp_path, monkeypatch, _rf_times_out)
    entries = {item["model"]: item for item in json.loads((root / artifacts.BEST_PARAMS_NAME).read_bytes())["models"]}
    assert set(entries) == set(artifacts.MODELS)
    assert entries["rf"]["params"] is None and entries["rf"]["study_status"] == "BLOCKED"
    assert entries["lr"]["params"] is not None and entries["lr"]["t_status"] == "FINAL"


def test_best_trial_flagged_gives_held_t_and_held_status(monkeypatch):
    monkeypatch.setattr(tuning, "config_hash", lambda *args, **kwargs: "h" * 64)
    record = tuning.build_t_record("lr", "study", [_trial(0, objective=0.95, dec060=scorer.TRIGGERED)], 1, PREDICTORS)
    assert record["t_status"] == "HELD-DEC060"
    assert record["dec060_status"] == "held"


def test_best_params_schema_and_canonical_form(tmp_path, monkeypatch):
    _, root = _launch(tmp_path, monkeypatch)
    data = (root / artifacts.BEST_PARAMS_NAME).read_bytes()
    content = json.loads(data)
    assert artifacts.canonical_json(content) == data
    assert set(content) == BEST_PARAMS_FIELDS
    assert (content["schema_version"], content["step"], content["configuration"]) == ("1", "3.4", "D")
    assert all(set(item) == BEST_PARAMS_MODEL_FIELDS and item["seed"] == 42 for item in content["models"])
    assert [item["model"] for item in content["models"]] == list(artifacts.MODELS)


def test_best_params_and_t_record_hold_no_metric_row_count_or_class_count(tmp_path, monkeypatch):
    monkeypatch.setattr(scorer.TrialMetric, "per_fold_roc_auc", lambda self, *args: [SENTINEL] * len(artifacts.FOLDS))
    _, root = _launch(tmp_path, monkeypatch)
    paths = [root / artifacts.BEST_PARAMS_NAME, *(root / model / artifacts.T_RECORD_NAME for model in artifacts.MODELS)]
    for path in paths:
        assert str(SENTINEL)[:7].encode() not in path.read_bytes()
        assert not _field_names(json.loads(path.read_bytes())) & FORBIDDEN_FIELDS


def test_config_hash_changes_when_a_fixed_setting_changes(monkeypatch):
    before = tuning.config_hash("lr", {"C": 1.0}, PREDICTORS)
    monkeypatch.setattr(tuning.fold_procedure, "logistic_regression", lambda params: LogisticRegression(max_iter=7, **params))
    assert tuning.config_hash("lr", {"C": 1.0}, PREDICTORS) != before


def test_config_hash_holds_no_row_count():
    params = {"num_leaves": 31, tuning.LEAF_SHARE: 1e-3, "colsample_bytree": 0.5, "subsample": 0.5}
    estimator = tuning.configuration_settings("lightgbm", params, PREDICTORS)["estimator"]
    assert "min_child_samples" not in estimator
    assert estimator[tuning.LEAF_SHARE] == 1e-3


@pytest.mark.parametrize("model", artifacts.MODELS)
def test_config_hash_is_canonical_with_every_registered_setting(model):
    settings = tuning.configuration_settings(model, runner.PILOT_PARAMS[model], PREDICTORS)
    assert tuning.config_hash(model, runner.PILOT_PARAMS[model], PREDICTORS) == artifacts.sha256_bytes(artifacts.canonical_json(settings))
    if model == "xgboost":
        assert settings["estimator"]["missing"] == "nan"


def test_complete_trial_writes_its_out_of_fold_file_once_after_its_fifth_fold_job(tmp_path, monkeypatch):
    context = _context(tmp_path, monkeypatch)
    calls, write = [], artifacts.write_oof_predictions

    def spy(path, *args, **kwargs):
        calls.append(len(context.fold_jobs))
        return write(path, *args, **kwargs)

    monkeypatch.setattr(artifacts, "write_oof_predictions", spy)
    tuning.run_study("lr", 1, 3600, context)
    assert calls == [len(artifacts.FOLDS)]
    assert (context.run_directory / artifacts.trial_oof_path("lr", 0)).is_file()


def test_out_of_fold_sha256_enters_the_trial_log(tmp_path, monkeypatch):
    context = _context(tmp_path, monkeypatch)
    tuning.run_study("lr", 1, 3600, context)
    written = json.loads((context.run_directory / "lr" / artifacts.TRIAL_LOG_NAME).read_bytes())
    assert written["oof_sha256"] == artifacts.file_sha256(context.run_directory / artifacts.trial_oof_path("lr", 0))


def test_incomplete_trial_writes_no_out_of_fold_file(tmp_path, monkeypatch):
    context = _context(tmp_path, monkeypatch, _rf_times_out)
    tuning.run_study("rf", 1, 3600, context)
    assert not (context.run_directory / "rf" / "trial-0").exists()
    assert artifacts.study_storage_violations(context.run_directory) == []


def test_non_empty_study_storage_ends_the_launch_blocked(tmp_path, monkeypatch):
    def job(spec, data, *, code_root, work_directory):
        (work_directory / "left-over").write_text("", encoding="utf-8")
        return _good_job(spec, data, code_root=code_root, work_directory=work_directory)

    code, root = _launch(tmp_path, monkeypatch, job)
    manifest = json.loads((root / artifacts.MANIFEST_NAME).read_bytes())
    assert code == 2
    assert manifest["stop_reasons"] == [runner.STORAGE_VIOLATION]
    assert manifest["storage_violations"] == [f"{artifacts.WORK_DIRECTORY_NAME}/left-over"]


def test_studies_after_the_first_with_no_complete_trial_do_not_run_and_are_recorded_blocked(tmp_path, monkeypatch):
    started = []

    def job(spec, data, *, code_root, work_directory):
        started.append(spec["model"])
        return _rf_times_out(spec, data, code_root=code_root, work_directory=work_directory)

    _, root = _launch(tmp_path, monkeypatch, job)
    entries = {item["model"]: item for item in json.loads((root / artifacts.BEST_PARAMS_NAME).read_bytes())["models"]}
    assert set(started) == {"lr_woe", "lr", "rf"}
    for model in ("xgboost", "lightgbm"):
        entry = entries[model]
        assert entry["study_status"] == "BLOCKED"
        assert entry["params"] is None
        assert entry["n_trials_started"] == 0 and entry["n_trials_complete"] == 0
        for field in ("study_name", "trial_number", "trial_log_sha256", "config_hash", "t_status", "dec060_status"):
            assert entry[field] is None
        assert entry["seed"] == 42
