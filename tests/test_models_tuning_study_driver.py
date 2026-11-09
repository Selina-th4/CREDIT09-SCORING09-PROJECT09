"""The metric function of a study: the ROC-AUC of a trial in memory, under the study token."""

import ast
import json
import logging
import subprocess
import sys
import time

import numpy as np
import optuna
import pandas as pd
import pytest
from sklearn.metrics import brier_score_loss, log_loss, roc_auc_score

from src.models import artifacts, scorer
from src.models import pipeline_common as common
from src.models import runner, tuning

ROWS_PER_FOLD = 20
FOLDS = np.repeat(np.array(artifacts.FOLDS), ROWS_PER_FOLD)
LABELS = np.arange(FOLDS.size) % 2
SCORES = np.random.default_rng(19).random(FOLDS.size)
APPROVED = {"status": scorer.APPROVED}
CODE = "OD-P3-9"
RUN = "step34-study-01"


def _metric(tmp_path):
    return scorer.TrialMetric(tmp_path, CODE, run_id=RUN, runs_directory=tmp_path / "runs")


def test_registered_metrics_give_the_same_values_after_the_split():
    result = scorer.registered_metrics(FOLDS, LABELS, SCORES)
    for item in result["per_fold"]:
        rows = FOLDS == item["fold"]
        assert item["roc_auc"] == float(roc_auc_score(LABELS[rows], SCORES[rows]))
        assert item["brier_score"] == float(brier_score_loss(LABELS[rows], SCORES[rows]))
        assert item["log_loss"] == float(log_loss(LABELS[rows], SCORES[rows], labels=[0, 1]))
    assert result["mean_roc_auc"] == float(np.mean([item["roc_auc"] for item in result["per_fold"]]))


def test_trial_metric_returns_the_roc_auc_of_each_fold_in_fold_order(tmp_path, monkeypatch):
    monkeypatch.setattr(scorer, "tuning_approval_check", lambda *args, **kwargs: APPROVED)
    values = _metric(tmp_path).per_fold_roc_auc(FOLDS, LABELS, SCORES)
    assert values == [float(roc_auc_score(LABELS[FOLDS == fold], SCORES[FOLDS == fold])) for fold in artifacts.FOLDS]


def test_trial_metric_checks_the_token_before_the_first_roc_auc(tmp_path, monkeypatch):
    order, arguments = [], {}

    def check(*args, **kwargs):
        order.append("check")
        arguments.update(kwargs)
        return APPROVED

    def score(y_true, y_score):
        order.append("score")
        return 0.5

    monkeypatch.setattr(scorer, "tuning_approval_check", check)
    monkeypatch.setattr(scorer, "fold_roc_auc", score)
    _metric(tmp_path).per_fold_roc_auc(FOLDS, LABELS, SCORES)
    assert order == ["check", *["score"] * len(artifacts.FOLDS)]
    assert arguments["token_kind"] == scorer.STUDY_TOKEN
    assert arguments["caller"] == scorer.METRIC
    assert arguments["run_id"] == RUN


def test_trial_metric_checks_once_per_launch(tmp_path, monkeypatch):
    calls = []
    monkeypatch.setattr(scorer, "tuning_approval_check", lambda *args, **kwargs: calls.append(1) or APPROVED)
    metric = _metric(tmp_path)
    metric.per_fold_roc_auc(FOLDS, LABELS, SCORES)
    metric.per_fold_roc_auc(FOLDS, LABELS, SCORES)
    assert len(calls) == 1


def test_trial_metric_scores_nothing_when_the_token_is_blocked(tmp_path, monkeypatch):
    def score(y_true, y_score):
        raise AssertionError("no ROC-AUC is computed without the approval")

    outcome = {"status": scorer.BLOCKED, "reasons": ["approval-missing"]}
    monkeypatch.setattr(scorer, "tuning_approval_check", lambda *args, **kwargs: outcome)
    monkeypatch.setattr(scorer, "fold_roc_auc", score)
    with pytest.raises(scorer.TuningApprovalBlocked) as blocked:
        _metric(tmp_path).per_fold_roc_auc(FOLDS, LABELS, SCORES)
    assert blocked.value.reasons == ["approval-missing"]


def test_trial_metric_records_nothing(tmp_path, monkeypatch):
    monkeypatch.setattr(scorer, "tuning_approval_check", lambda *args, **kwargs: APPROVED)
    (tmp_path / "runs").mkdir()
    before = sorted(tmp_path.rglob("*"))
    _metric(tmp_path).per_fold_roc_auc(FOLDS, LABELS, SCORES)
    assert sorted(tmp_path.rglob("*")) == before


def test_unreadable_earlier_manifest_is_undecidable_and_blocked(tmp_path):
    folder = tmp_path / "runs" / "step34-study-00"
    folder.mkdir(parents=True)
    (folder / artifacts.MANIFEST_NAME).write_text("not json", encoding="utf-8")
    with pytest.raises(scorer.TuningApprovalBlocked) as blocked:
        _metric(tmp_path).per_fold_roc_auc(FOLDS, LABELS, SCORES)
    assert blocked.value.reasons == ["unreadable-input"]


ROW_COUNT = 40
PINNED = "9" * 64
SENTINEL = 0.7123456789
PREDICTOR_LISTS = {
    "numeric_predictors": ["num_a"],
    "string_predictors": [],
    "eligible_predictors": ["num_a"],
    "excluded_sources": [],
}
LAUNCH_APPROVAL = {
    "status": runner.APPROVED, "approval_code": CODE, "commit": "c" * 40, "plan_sha256": "e" * 64, "protocol_sha256": "d" * 64,
}
LAUNCHERS = [("study", "step34-study-01", ()), ("tuned-main", "step34-tmain-01", ("--study-run-id", "step34-study-01"))]
REQUIRED_OPTIONS = (
    "--repository-root", "--split-file", "--pinned-split-file-sha256", "--feature-table", "--pinned-feature-table-sha256",
    "--pinned-identifiers-sha256", "--pinned-identifiers-source-sha256", "--configuration-file", "--configuration-sha256",
    "--artifacts-root", "--run-id", "--code-commit", "--protocol-version", "--protocol-sha256", "--approval-code",
)
REGISTERED_SPACES = {
    "lr_woe": [
        ("C", "float", 1e-4, 1e2, True),
        ("woe_bins", "categorical", (5, 10, 20)),
        ("woe_top_k", "categorical", (50, 100, 200, "all")),
    ],
    "lr": [("C", "float", 1e-4, 1e2, True)],
    "rf": [
        ("max_features", "float", 0.02, 0.5, True),
        ("min_samples_leaf_share", "float", 5e-5, 5e-3, True),
        ("max_samples", "float", 0.2, 1.0, False),
    ],
    "xgboost": [
        ("max_depth", "int", 3, 10, False),
        ("min_child_weight", "float", 1.0, 200.0, True),
        ("subsample", "float", 0.5, 1.0, False),
        ("colsample_bytree", "float", 0.3, 1.0, False),
    ],
    "lightgbm": [
        ("num_leaves", "int", 15, 255, True),
        ("min_child_samples_share", "float", 5e-5, 5e-3, True),
        ("colsample_bytree", "float", 0.3, 1.0, False),
        ("subsample", "float", 0.5, 1.0, False),
    ],
}


class _RecordingTrial:
    def __init__(self):
        self.calls = []

    def suggest_float(self, name, low, high, log=False):
        self.calls.append((name, "float", low, high, log))
        return low

    def suggest_int(self, name, low, high, log=False):
        self.calls.append((name, "int", low, high, log))
        return low

    def suggest_categorical(self, name, choices):
        self.calls.append((name, "categorical", tuple(choices)))
        return choices[0]


class _FixedMetric:
    def __init__(self, value=0.75):
        self.value = value

    def per_fold_roc_auc(self, folds, labels, probabilities):
        return [self.value] * len(artifacts.FOLDS)


def _loaded():
    development = pd.DataFrame(
        {
            common.KEY_COLUMN: np.arange(ROW_COUNT, dtype=np.int64),
            common.LABEL_COLUMN: (np.arange(ROW_COUNT) % 2).astype(np.int64),
            "num_a": np.arange(ROW_COUNT, dtype=np.float64),
        }
    )
    return runner.DevelopmentLoad(
        status=runner.LOADED, reasons=[], development=development, folds=np.arange(ROW_COUNT) % 5,
        checks={"identifier_check": "equal"},
    )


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


def _completed_job(spec, data, *, code_root, work_directory):
    values = (np.asarray(data.valid_positions) % 7 + 1) / 10.0
    margins = None if spec["model"] == "rf" else values - 0.5
    return runner.FoldJobOutcome(status=runner.COMPLETED, entry=_job_entry(spec), values=values, margins=margins)


def _failed_job(spec, status, reasons):
    return runner.FoldJobOutcome(status=status, entry=_job_entry(spec, status, reasons), values=None)


def _context(tmp_path, monkeypatch, job=_completed_job, metric=None):
    monkeypatch.setattr(runner, "run_fold_job", job)
    monkeypatch.setattr(tuning, "config_hash", lambda *args, **kwargs: "h" * 64)
    root = tmp_path / "run"
    (root / artifacts.WORK_DIRECTORY_NAME).mkdir(parents=True)
    (root / artifacts.MANIFEST_NAME).write_text("{}", encoding="utf-8")
    load = _loaded()
    context = tuning.RunContext(
        run_directory=root,
        configurations={tuning.STUDY_CONFIGURATION: PREDICTOR_LISTS},
        fold_data={fold: runner.split_fold(load.development, load.folds, fold) for fold in artifacts.FOLDS},
        labels=load.development[common.LABEL_COLUMN].to_numpy(),
        accepted_cases=[],
    )
    context.metric = metric or _FixedMetric()
    context.investigate = scorer.investigation_status
    return context


def _launch_argv(tmp_path, command, run_id, extra=()):
    root = tmp_path / "repository"
    root.mkdir(exist_ok=True)
    configuration = tmp_path / "configuration.json"
    configuration.write_bytes(artifacts.canonical_json(PREDICTOR_LISTS))
    accepted = tmp_path / "accepted-cases.json"
    accepted.write_text("[]", encoding="utf-8")
    return [
        command, "--repository-root", str(root), "--split-file", str(root / runner.SPLIT_FILE_PATH),
        "--pinned-split-file-sha256", "a" * 64, "--feature-table", str(root / runner.FEATURE_TABLE_PATH),
        "--pinned-feature-table-sha256", "b" * 64, "--pinned-identifiers-sha256", PINNED,
        "--pinned-identifiers-source-sha256", "f" * 64, "--configuration-file", str(configuration),
        "--configuration-sha256", artifacts.file_sha256(configuration), "--artifacts-root", str(tmp_path / "artifacts"),
        "--run-id", run_id, "--code-commit", "c" * 40, "--protocol-version", "9", "--protocol-sha256", "d" * 64,
        "--approval-code", CODE, "--accepted-cases", str(accepted), "--accepted-cases-sha256", artifacts.file_sha256(accepted), *extra,
    ]


def _patch_launch(monkeypatch, job=_completed_job, budget=2):
    monkeypatch.setattr(tuning, "run_launcher_approval_check", lambda *args, **kwargs: dict(LAUNCH_APPROVAL))
    monkeypatch.setattr(runner, "_load_for_launch", lambda *args, **kwargs: _loaded())
    monkeypatch.setattr(runner, "run_fold_job", job)
    monkeypatch.setattr(scorer, "tuning_approval_check", lambda *args, **kwargs: {"status": scorer.APPROVED})
    monkeypatch.setattr(tuning, "config_hash", lambda *args, **kwargs: "h" * 64)
    monkeypatch.setattr(tuning, "TRIAL_BUDGET", dict.fromkeys(artifacts.MODELS, budget))


def _run_directory(tmp_path, run_id):
    return artifacts.run_directory(tmp_path / "artifacts", tuning.STEP, run_id)


def _manifest(tmp_path, run_id):
    return json.loads((_run_directory(tmp_path, run_id) / artifacts.MANIFEST_NAME).read_bytes())


def _fixed_trial(params, number=0):
    return optuna.trial.FixedTrial(params, number)


@pytest.mark.parametrize("model", sorted(REGISTERED_SPACES))
def test_suggestions_follow_the_registered_names_order_and_distributions(model):
    trial = _RecordingTrial()
    params = tuning.suggest_params(trial, model)
    assert trial.calls == REGISTERED_SPACES[model]
    assert list(params) == [call[0] for call in REGISTERED_SPACES[model]]


def test_budget_and_window_are_the_registered_values():
    assert tuning.TRIAL_BUDGET == {"lr_woe": 20, "lr": 16, "rf": 6, "xgboost": 7, "lightgbm": 6}
    assert tuning.WINDOW_SECONDS == 3600


def test_study_uses_the_registered_sampler_pruner_and_arguments(tmp_path, monkeypatch):
    sampler, created, optimized = {}, {}, {}

    class FakeStudy:
        study_name = "fake"

        def optimize(self, objective, **kwargs):
            optimized.update(kwargs)

    monkeypatch.setattr(tuning.optuna.samplers, "TPESampler", lambda **kwargs: sampler.update(kwargs) or "sampler")
    monkeypatch.setattr(tuning.optuna.pruners, "NopPruner", lambda: "pruner")
    monkeypatch.setattr(tuning.optuna, "create_study", lambda **kwargs: created.update(kwargs) or FakeStudy())
    tuning.run_study("lr", 16, 3600, _context(tmp_path, monkeypatch))
    assert sampler == {
        "seed": 42, "n_startup_trials": 10, "n_ei_candidates": 24, "multivariate": True, "group": False, "constant_liar": True,
    }
    assert created == {"direction": "maximize", "sampler": "sampler", "pruner": "pruner"}
    assert (optimized["n_trials"], optimized["timeout"], optimized["n_jobs"]) == (16, 3600, 1)
    assert optimized["catch"] == (tuning.IncompleteTrial,)
    assert len(optimized["callbacks"]) == 1


def test_objective_runs_five_fold_jobs_through_run_fold_job(tmp_path, monkeypatch):
    specs = []

    def job(spec, data, *, code_root, work_directory):
        specs.append(spec)
        return _completed_job(spec, data, code_root=code_root, work_directory=work_directory)

    context = _context(tmp_path, monkeypatch, job)
    (context.run_directory / "lr").mkdir()
    log = tuning.TrialLog(context.run_directory / "lr" / artifacts.TRIAL_LOG_NAME)
    value = tuning.make_objective("lr", log, context, tuning.StudyProgress(window=60))(_fixed_trial({"C": 1.0}))
    assert value == 0.75
    assert [spec["fold"] for spec in specs] == list(artifacts.FOLDS)
    assert {(spec["job_kind"], spec["configuration"], spec["model"]) for spec in specs} == {("trial", "D", "lr")}
    assert all(spec["returns_margins"] and spec["fold_artifact_directory"] is None for spec in specs)


@pytest.mark.parametrize(
    "status, reasons, expected",
    [
        (runner.COMPLETED, [], tuning.COMPLETE),
        (runner.TIMEOUT, ["fold-job-timeout"], "incomplete (timeout)"),
        (runner.ERROR, ["fold-job-error"], "incomplete (error)"),
        (runner.CRASHED, ["no-record"], "incomplete (error)"),
        (runner.BLOCKED, ["n-max-without-confirmed-stop"], "incomplete (N_max)"),
        (runner.BLOCKED, ["inconsistent-stop-record"], "incomplete (stop record)"),
    ],
)
def test_outcome_mapping_of_each_fold_job_status_and_reason(status, reasons, expected):
    outcome = runner.FoldJobOutcome(status=status, entry={"reasons": reasons}, values=None)
    assert tuning.classify_fold_outcome(outcome) == expected


@pytest.mark.parametrize(
    "status, reasons",
    [
        (runner.BLOCKED, [runner.BLOCKED_CASE]),
        (runner.PROTOCOL_ERROR, ["malformed-output"]),
        (runner.BLOCKED, [runner.NON_FINITE_PREDICTION]),
        (runner.BLOCKED, [runner.REPEATED_KEY]),
        (runner.BLOCKED, [runner.STORAGE_VIOLATION]),
    ],
)
def test_outcome_outside_the_closed_list_ends_the_launch(status, reasons):
    outcome = runner.FoldJobOutcome(status=status, entry={"reasons": reasons}, values=None)
    with pytest.raises(tuning.LaunchBlocked) as blocked:
        tuning.classify_fold_outcome(outcome)
    assert blocked.value.reasons == reasons


def test_incomplete_trial_is_logged_before_it_is_raised(tmp_path, monkeypatch):
    def job(spec, data, *, code_root, work_directory):
        if spec["fold"] == 2:
            return _failed_job(spec, runner.TIMEOUT, ["fold-job-timeout"])
        return _completed_job(spec, data, code_root=code_root, work_directory=work_directory)

    context = _context(tmp_path, monkeypatch, job)
    (context.run_directory / "lr").mkdir()
    log = tuning.TrialLog(context.run_directory / "lr" / artifacts.TRIAL_LOG_NAME)
    with pytest.raises(tuning.IncompleteTrial):
        tuning.make_objective("lr", log, context, tuning.StudyProgress(window=60))(_fixed_trial({"C": 1.0}))
    written = json.loads(log.path.read_bytes())
    assert written["status"] == "incomplete (timeout)"
    assert written["per_fold_roc_auc"] is None and written["objective"] is None
    assert [item["fold"] for item in written["fold_jobs"]] == [0, 1, 2]


def test_other_exception_ends_the_launch_blocked(tmp_path, monkeypatch, capsys):
    def job(spec, data, *, code_root, work_directory):
        raise RuntimeError("anything")

    _patch_launch(monkeypatch, job)
    assert tuning.main(_launch_argv(tmp_path, "study", "step34-study-01")) == 2
    manifest = _manifest(tmp_path, "step34-study-01")
    assert manifest[artifacts.MANIFEST_STATE] == artifacts.MANIFEST_FINAL
    assert manifest["halted"] is True and manifest["launch_status"] == "BLOCKED"
    assert manifest["stop_reasons"] == ["exception-RuntimeError"]
    assert "BLOCKED" in capsys.readouterr().out


def test_stop_at_n_m_counts_every_state():
    tuning.silence_optuna()
    study = tuning.create_study()

    def objective(trial):
        raise tuning.IncompleteTrial("every trial is incomplete")

    study.optimize(objective, n_trials=50, catch=(tuning.IncompleteTrial,), callbacks=[tuning.stop_at_n_m(3)])
    assert len(study.trials) == 3


def _slow_job(spec, data, *, code_root, work_directory):
    time.sleep(0.02)
    return _completed_job(spec, data, code_root=code_root, work_directory=work_directory)


def test_no_new_trial_opens_after_the_window(tmp_path, monkeypatch):
    tuning.silence_optuna()
    result = tuning.run_study("lr", 5, 0.01, _context(tmp_path, monkeypatch, _slow_job))
    assert result["n_trials_started"] == 1
    assert result["trials_opened_after_window"] == 0
    assert result["study_status"] == "budget-limited"


def test_running_trial_finishes_after_the_window(tmp_path, monkeypatch):
    tuning.silence_optuna()
    context = _context(tmp_path, monkeypatch, _slow_job)
    result = tuning.run_study("lr", 5, 0.01, context)
    assert len(context.fold_jobs) == len(artifacts.FOLDS)
    assert result["n_trials_complete"] == 1
    assert result["window_overrun_seconds"] > 0.0


def test_fold_job_child_imports_neither_optuna_nor_the_tuning_module():
    script = (
        "import sys; sys.path.insert(0, sys.argv[1]); from src.models import runner; "
        "sys.exit(int('optuna' in sys.modules or 'src.models.tuning' in sys.modules))"
    )
    assert subprocess.run([sys.executable, "-I", "-B", "-c", script, str(runner.CODE_ROOT)], check=False).returncode == 0


def test_tuning_module_imports_no_pipeline_module_beyond_the_read_path():
    source = (runner.CODE_ROOT / "src" / "models" / "tuning.py").read_text(encoding="utf-8")
    imported = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            imported += [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            imported.append(node.module or "")
    assert not [name for name in imported if name.startswith("src.pipeline")]
    assert "load_development(" not in source


def test_flagged_trial_is_recorded_and_does_not_end_the_launch(tmp_path, monkeypatch):
    tuning.silence_optuna()
    context = _context(tmp_path, monkeypatch, metric=_FixedMetric(0.95))
    result = tuning.run_study("lr", 2, 3600, context)
    lines = (context.run_directory / "lr" / artifacts.TRIAL_LOG_NAME).read_text(encoding="utf-8").splitlines()
    assert [json.loads(line)["dec060_status"] for line in lines] == ["held", "held"]
    assert result["n_trials_started"] == 2
    assert result["t_status"] == tuning.HELD_T


def test_trial_roc_auc_reaches_no_output_stream_or_logger(tmp_path, monkeypatch, capfd):
    records = []

    class Collector(logging.Handler):
        def emit(self, record):
            records.append(record.getMessage())

    handler = Collector(level=logging.NOTSET)
    logging.getLogger().addHandler(handler)
    logging.getLogger("optuna").addHandler(handler)
    try:
        tuning.silence_optuna()
        context = _context(tmp_path, monkeypatch, metric=_FixedMetric(SENTINEL))
        tuning.run_study("lr", 2, 3600, context)
    finally:
        logging.getLogger().removeHandler(handler)
        logging.getLogger("optuna").removeHandler(handler)
    captured = capfd.readouterr()
    assert str(SENTINEL)[:7] not in captured.out + captured.err + "".join(records)
    assert str(SENTINEL)[:7] in (context.run_directory / "lr" / artifacts.TRIAL_LOG_NAME).read_text(encoding="utf-8")


def test_trial_roc_auc_appears_only_in_the_trial_log(tmp_path, monkeypatch, capsys):
    _patch_launch(monkeypatch)
    monkeypatch.setattr(scorer.TrialMetric, "per_fold_roc_auc", lambda self, *args: [SENTINEL] * len(artifacts.FOLDS))
    assert tuning.main(_launch_argv(tmp_path, "study", "step34-study-01")) == 0
    root = _run_directory(tmp_path, "step34-study-01")
    holding = {
        path.relative_to(root).as_posix() for path in root.rglob("*") if path.is_file() and str(SENTINEL)[:7].encode() in path.read_bytes()
    }
    assert holding == {f"{model}/{artifacts.TRIAL_LOG_NAME}" for model in artifacts.MODELS}
    assert str(SENTINEL)[:7] not in capsys.readouterr().out


def test_exception_during_a_study_prints_only_its_type(tmp_path, monkeypatch, capsys):
    def job(spec, data, *, code_root, work_directory):
        raise RuntimeError("a message that quotes a value")

    _patch_launch(monkeypatch, job)
    tuning.main(_launch_argv(tmp_path, "study", "step34-study-01"))
    manifest_bytes = (_run_directory(tmp_path, "step34-study-01") / artifacts.MANIFEST_NAME).read_bytes()
    assert b"quotes a value" not in manifest_bytes
    assert "quotes a value" not in capsys.readouterr().out


@pytest.mark.parametrize("option", REQUIRED_OPTIONS)
@pytest.mark.parametrize("command, run_id, extra", LAUNCHERS)
def test_each_missing_input_is_refused_before_any_fold_job(tmp_path, monkeypatch, command, run_id, extra, option):
    calls = []

    def job(spec, data, *, code_root, work_directory):
        calls.append(spec)
        return _completed_job(spec, data, code_root=code_root, work_directory=work_directory)

    _patch_launch(monkeypatch, job)
    argv = _launch_argv(tmp_path, command, run_id, extra)
    position = argv.index(option)
    del argv[position:position + 2]
    with pytest.raises(SystemExit) as stop:
        tuning.main(argv)
    assert stop.value.code == 2
    assert calls == []


def test_tuned_main_launch_requires_the_study_run_id(tmp_path, monkeypatch, capsys):
    _patch_launch(monkeypatch)
    with pytest.raises(SystemExit):
        tuning.main(_launch_argv(tmp_path, "tuned-main", "step34-tmain-01"))
    argv = _launch_argv(tmp_path, "tuned-main", "step34-tmain-01", ("--study-run-id", "not-a-study"))
    assert tuning.main(argv) == 2
    assert capsys.readouterr().out.splitlines()[-1].startswith("REFUSED")


def test_pinned_identifier_hash_reaches_only_the_manifest(tmp_path, monkeypatch, capsys):
    _patch_launch(monkeypatch)
    assert tuning.main(_launch_argv(tmp_path, "study", "step34-study-01")) == 0
    root = _run_directory(tmp_path, "step34-study-01")
    holding = {path.name for path in root.rglob("*") if path.is_file() and PINNED.encode() in path.read_bytes()}
    assert holding == {artifacts.MANIFEST_NAME}
    assert PINNED not in capsys.readouterr().out


@pytest.mark.parametrize("command, run_id, extra", LAUNCHERS)
def test_identifier_pin_or_form_difference_blocks_each_launcher(tmp_path, monkeypatch, capsys, command, run_id, extra):
    calls = []

    def job(spec, data, *, code_root, work_directory):
        calls.append(spec)
        return _completed_job(spec, data, code_root=code_root, work_directory=work_directory)

    _patch_launch(monkeypatch, job)
    monkeypatch.setattr(
        tuning, "tuned_main_models", lambda directory: {"lr": {"params": {}, "trial_number": 0, "oof_sha256": "a" * 64}}
    )
    refused = runner.DevelopmentLoad(status=runner.BLOCKED, reasons=["development-identifiers-hash-differs-from-its-pin"])
    monkeypatch.setattr(runner, "_load_for_launch", lambda *args, **kwargs: refused)
    assert tuning.main(_launch_argv(tmp_path, command, run_id, extra)) == 2
    assert calls == []
    assert not _run_directory(tmp_path, run_id).exists()
    assert capsys.readouterr().out.splitlines()[-1].startswith("BLOCKED")


@pytest.mark.parametrize(
    "command, run_id, extra",
    [("study", "step34-tmain-01", ()), ("tuned-main", "step34-study-01", ("--study-run-id", "step34-study-01"))],
)
def test_run_id_must_have_the_form_of_its_run(tmp_path, monkeypatch, capsys, command, run_id, extra):
    _patch_launch(monkeypatch)
    assert tuning.main(_launch_argv(tmp_path, command, run_id, extra)) == 2
    assert capsys.readouterr().out.splitlines()[-1].startswith("REFUSED")


@pytest.mark.parametrize("option", ["--accepted-cases", "--accepted-cases-sha256"])
@pytest.mark.parametrize("command, run_id, extra", LAUNCHERS)
def test_each_launcher_refuses_a_launch_without_the_accepted_case_list_before_any_load(
    tmp_path, monkeypatch, capsys, command, run_id, extra, option
):
    loads = []
    _patch_launch(monkeypatch)
    monkeypatch.setattr(runner, "_load_for_launch", lambda *args, **kwargs: loads.append(1) or _loaded())
    argv = _launch_argv(tmp_path, command, run_id, extra)
    position = argv.index(option)
    del argv[position:position + 2]
    assert tuning.main(argv) == 2
    assert loads == []
    assert not _run_directory(tmp_path, run_id).exists()
    assert capsys.readouterr().out.splitlines()[-1].startswith("REFUSED")
