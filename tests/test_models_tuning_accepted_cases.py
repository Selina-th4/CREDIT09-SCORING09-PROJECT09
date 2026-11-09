"""The accepted-case list of the tuning runs: the form of its rows and its effect on a fold-job of the linear branch."""

import json
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from src.models import artifacts, runner
from src.models import pipeline_common as common
from src.models import scorer, tuning

ROW = "OD-P3-7"
ROWS = 240
NUMERIC = ["num_a", "flag"]
STRING = ["str_a"]
PREDICTORS = {
    "numeric_predictors": NUMERIC,
    "string_predictors": STRING,
    "eligible_predictors": [*NUMERIC, *STRING],
    "excluded_sources": [],
}
CONFIGURATIONS = {"D": PREDICTORS, "T": PREDICTORS}


def _entry(row=ROW, fold=0):
    return {"model": "lr", "fold": fold, "predictor": "flag", "case": common.ALL_ONE, "row": row}


def _fold():
    generator = np.random.default_rng(11)
    development = pd.DataFrame(
        {
            common.KEY_COLUMN: np.arange(ROWS, dtype=np.int64),
            common.LABEL_COLUMN: (np.arange(ROWS) % 3 == 0).astype(np.int64),
            "num_a": generator.normal(size=ROWS),
            "flag": np.ones(ROWS),
            "str_a": ["x" if index % 2 else "y" for index in range(ROWS)],
        }
    )
    return runner.split_fold(development, np.arange(ROWS) % 5, 0)


def _spec(tmp_path, job_kind, configuration, accepted):
    job = {"job_kind": job_kind, "model": "lr", "configuration": configuration, "fold": 0}
    return runner.fold_job_spec(job, CONFIGURATIONS, tmp_path / "run", True, accepted, allow_plan_rows=True)


def test_accepted_case_row_accepts_the_plan_decision_row_form():
    assert runner.check_accepted_cases([_entry()], allow_plan_rows=True)[0]["row"] == ROW


def test_accepted_case_row_still_accepts_the_earlier_form():
    assert runner.check_accepted_cases([_entry("OD33-5")])[0]["row"] == "OD33-5"


@pytest.mark.parametrize("row", ["OD34-7", "OD-P3-07", "OD-P3-", "XD-P3-7", "OD-P3-7 "])
def test_accepted_case_row_refuses_another_form(row):
    with pytest.raises(ValueError, match="decision row"):
        runner.check_accepted_cases([_entry(row)])


def test_acceptance_of_a_launch_accepts_the_plan_decision_row_form():
    assert runner._acceptances([("a" * 40, ROW)], allow_plan_rows=True) == [{"commit": "a" * 40, "row": ROW}]


def test_list_whose_sha256_differs_is_refused(tmp_path):
    path = tmp_path / "accepted.json"
    path.write_text(json.dumps([_entry()]), encoding="utf-8")
    with pytest.raises(ValueError, match="differs from the SHA-256"):
        runner.load_accepted_cases(path, "0" * 64)
    assert runner.load_accepted_cases(path, artifacts.file_sha256(path), allow_plan_rows=True)[0]["row"] == ROW


def test_listed_case_is_recorded_as_accepted_with_its_row(tmp_path):
    data = _fold()
    result = runner.fit_fold_job(_spec(tmp_path, "trial", "D", [_entry()]), data.train, data.valid)
    assert result.record["status"] == runner.COMPLETED
    assert result.record["blocking_cases"] == [{"predictor": "flag", "case": common.ALL_ONE, "accepted_row": ROW}]
    assert result.predictions is not None


@pytest.mark.parametrize("job_kind, configuration", [("trial", "D"), ("configuration", "T")])
def test_unlisted_case_is_blocked_in_a_trial_and_in_a_t_fold_job(tmp_path, job_kind, configuration):
    data = _fold()
    result = runner.fit_fold_job(_spec(tmp_path, job_kind, configuration, []), data.train, data.valid)
    assert result.record["status"] == runner.BLOCKED
    assert result.record["reasons"] == [runner.BLOCKED_CASE]
    assert result.predictions is None


def test_listed_entry_reaches_every_fold_job_of_its_model_and_fold(tmp_path):
    accepted = [_entry(fold=3)]
    expected = [{"predictor": "flag", "case": common.ALL_ONE, "row": ROW}]

    def received(model, fold):
        job = {"job_kind": "trial", "model": model, "configuration": "D", "fold": fold}
        return runner.fold_job_spec(job, CONFIGURATIONS, tmp_path, True, accepted, allow_plan_rows=True)["accepted_cases"]

    assert received("lr", 3) == expected
    assert received("lr", 2) == []
    assert received("rf", 3) == []


LAUNCHER_CASES = [
    ("study", "step34-study-01", ()),
    ("tuned-main", "step34-tmain-01", ("--study-run-id", "step34-study-01")),
]
LAUNCH_ROWS = 40
LAUNCH_APPROVAL = {
    "status": runner.APPROVED, "approval_code": "OD-P3-9", "commit": "c" * 40, "plan_sha256": "e" * 64, "protocol_sha256": "d" * 64,
}


def _launch_load():
    frame = pd.DataFrame(
        {
            common.KEY_COLUMN: np.arange(LAUNCH_ROWS, dtype=np.int64),
            common.LABEL_COLUMN: (np.arange(LAUNCH_ROWS) % 2).astype(np.int64),
            "num_a": np.arange(LAUNCH_ROWS, dtype=np.float64),
            "flag": np.ones(LAUNCH_ROWS),
            "str_a": ["x"] * LAUNCH_ROWS,
        }
    )
    return runner.DevelopmentLoad(status=runner.LOADED, reasons=[], development=frame, folds=np.arange(LAUNCH_ROWS) % 5, checks={})


def _good_or_blocked(spec, data, *, code_root, work_directory):
    entry = {
        "job": {field: spec[field] for field in runner.JOB_SUMMARY_FIELDS},
        "startup_seconds": 1.0,
        "total_seconds": 2.0,
        "prediction": None,
    }
    if spec["model"] == "lr":
        case = {"predictor": "flag", "case": common.ALL_ONE, "accepted_row": None}
        record = {**entry, "status": runner.BLOCKED, "reasons": [runner.BLOCKED_CASE], "child": {"blocking_cases": [case]}}
        return runner.FoldJobOutcome(status=runner.BLOCKED, entry=record, values=None)
    values = (np.asarray(data.valid_positions) % 7 + 1) / 10.0
    margins = None if spec["model"] == "rf" else values - 0.5
    record = {**entry, "status": runner.COMPLETED, "reasons": [], "child": None}
    return runner.FoldJobOutcome(status=runner.COMPLETED, entry=record, values=values, margins=margins)


def _launch_argv(tmp_path, command, run_id, extra):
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
        "--approval-code", "OD-P3-9", "--accepted-cases", str(accepted), "--accepted-cases-sha256", artifacts.file_sha256(accepted), *extra,
    ]


def _patch_launch(monkeypatch):
    monkeypatch.setattr(tuning, "run_launcher_approval_check", lambda *args, **kwargs: dict(LAUNCH_APPROVAL))
    monkeypatch.setattr(runner, "_load_for_launch", lambda *args, **kwargs: _launch_load())
    monkeypatch.setattr(runner, "run_fold_job", _good_or_blocked)
    monkeypatch.setattr(scorer, "tuning_approval_check", lambda *args, **kwargs: {"status": scorer.APPROVED})
    monkeypatch.setattr(tuning, "config_hash", lambda *args, **kwargs: "h" * 64)
    monkeypatch.setattr(tuning, "TRIAL_BUDGET", dict.fromkeys(artifacts.MODELS, 2))
    monkeypatch.setattr(
        tuning, "tuned_main_models", lambda directory: {"lr": {"params": {"C": 1.0}, "trial_number": 0, "oof_sha256": "a" * 64}}
    )


def _final_manifest(tmp_path, run_id):
    return json.loads((artifacts.run_directory(tmp_path / "artifacts", tuning.STEP, run_id) / artifacts.MANIFEST_NAME).read_bytes())


def test_lr_predictor_all_one_or_all_missing_outside_the_list_ends_the_launch(tmp_path, monkeypatch):
    _patch_launch(monkeypatch)
    assert tuning.main(_launch_argv(tmp_path, "study", "step34-study-01", ())) == 2
    manifest = _final_manifest(tmp_path, "step34-study-01")
    assert manifest["stop_reasons"] == [runner.BLOCKED_CASE]
    assert [study["model"] for study in manifest["studies"]] == ["lr_woe"]
    log = artifacts.run_directory(tmp_path / "artifacts", tuning.STEP, "step34-study-01") / "lr" / artifacts.TRIAL_LOG_NAME
    assert log.read_bytes() == b""


@pytest.mark.parametrize("command, run_id, extra", LAUNCHER_CASES)
def test_unlisted_case_is_blocked_for_each_launcher(tmp_path, monkeypatch, command, run_id, extra):
    _patch_launch(monkeypatch)
    assert tuning.main(_launch_argv(tmp_path, command, run_id, extra)) == 2
    manifest = _final_manifest(tmp_path, run_id)
    assert manifest["halted"] is True
    assert manifest["stop_reasons"] == [runner.BLOCKED_CASE]
    assert artifacts.RUN_END_FIELD not in manifest


PLAN_ROW = "OD-P3-1"


def _list_file(tmp_path):
    path = tmp_path / "plan-row-list.json"
    path.write_text(json.dumps([_entry(PLAN_ROW)]), encoding="utf-8")
    return path


def test_case_check_takes_a_plan_row_only_on_the_tuning_path():
    with pytest.raises(ValueError, match="decision row"):
        runner.check_accepted_cases([_entry(PLAN_ROW)])
    assert runner.check_accepted_cases([_entry(PLAN_ROW)], allow_plan_rows=True)[0]["row"] == PLAN_ROW


def test_list_file_takes_a_plan_row_only_on_the_tuning_path(tmp_path):
    path = _list_file(tmp_path)
    digest = artifacts.file_sha256(path)
    with pytest.raises(ValueError, match="decision row"):
        runner.load_accepted_cases(path, digest)
    assert runner.load_accepted_cases(path, digest, allow_plan_rows=True)[0]["row"] == PLAN_ROW


def test_fold_job_spec_takes_a_plan_row_only_on_the_tuning_path(tmp_path):
    job = {"job_kind": "trial", "model": "lr", "configuration": "D", "fold": 0}
    with pytest.raises(ValueError, match="decision row"):
        runner.fold_job_spec(job, CONFIGURATIONS, tmp_path / "run", True, [_entry(PLAN_ROW)])
    spec = runner.fold_job_spec(job, CONFIGURATIONS, tmp_path / "run", True, [_entry(PLAN_ROW)], allow_plan_rows=True)
    assert spec["accepted_cases"][0]["row"] == PLAN_ROW
    assert "allow_plan_rows" not in spec


def test_acceptance_pair_takes_a_plan_row_only_on_the_tuning_path():
    pairs = [("a" * 40, PLAN_ROW)]
    with pytest.raises(runner.LaunchRefused, match="decision row"):
        runner._acceptances(pairs)
    assert runner._acceptances(pairs, allow_plan_rows=True) == [{"commit": "a" * 40, "row": PLAN_ROW}]


def test_launch_inputs_take_a_plan_row_only_on_the_tuning_path(tmp_path):
    path = _list_file(tmp_path)
    arguments = SimpleNamespace(accepted_cases=path, accepted_cases_sha256=artifacts.file_sha256(path), acceptance=[("a" * 40, PLAN_ROW)])
    with pytest.raises(runner.LaunchRefused, match="decision row"):
        runner._accepted_inputs(arguments)
    accepted, acceptances = runner._accepted_inputs(arguments, allow_plan_rows=True)
    assert accepted[0]["row"] == PLAN_ROW and acceptances == [{"commit": "a" * 40, "row": PLAN_ROW}]


@pytest.mark.parametrize("command, run_id, extra", LAUNCHER_CASES)
def test_each_tuning_launcher_asks_for_plan_rows_at_every_check(tmp_path, monkeypatch, command, run_id, extra):
    _patch_launch(monkeypatch)
    real_inputs, real_spec = runner._accepted_inputs, runner.fold_job_spec
    seen = []

    def inputs(arguments, **options):
        seen.append(options.get("allow_plan_rows"))
        return real_inputs(arguments, **options)

    def spec(*args, **options):
        seen.append(options.get("allow_plan_rows"))
        return real_spec(*args, **options)

    monkeypatch.setattr(runner, "_accepted_inputs", inputs)
    monkeypatch.setattr(runner, "fold_job_spec", spec)
    assert tuning.main(_launch_argv(tmp_path, command, run_id, extra)) == 2
    assert len(seen) >= 2 and all(value is True for value in seen)


@pytest.mark.parametrize("row", ["OD34-7", "OD-P3-07", "OD-P3-", "XD-P3-7", "OD-P3-7 "])
def test_accepted_case_row_refuses_another_form_on_the_tuning_path(row):
    with pytest.raises(ValueError, match="decision row"):
        runner.check_accepted_cases([_entry(row)], allow_plan_rows=True)


def _with_list(argv, path, digest):
    argv = list(argv)
    argv[argv.index("--accepted-cases") + 1] = str(path)
    argv[argv.index("--accepted-cases-sha256") + 1] = digest
    return argv


def _assert_refused_before_the_run(tmp_path, capsys, run_id):
    assert not artifacts.run_directory(tmp_path / "artifacts", tuning.STEP, run_id).exists()
    assert capsys.readouterr().out.splitlines()[-1].startswith("REFUSED")


@pytest.mark.parametrize("command, run_id, extra", LAUNCHER_CASES)
def test_each_tuning_launcher_refuses_a_list_whose_sha256_differs(tmp_path, monkeypatch, capsys, command, run_id, extra):
    _patch_launch(monkeypatch)
    argv = _with_list(_launch_argv(tmp_path, command, run_id, extra), _list_file(tmp_path), "0" * 64)
    assert tuning.main(argv) == 2
    _assert_refused_before_the_run(tmp_path, capsys, run_id)


@pytest.mark.parametrize("command, run_id, extra", LAUNCHER_CASES)
def test_each_tuning_launcher_refuses_a_listed_case_without_the_commit_of_its_row(tmp_path, monkeypatch, capsys, command, run_id, extra):
    _patch_launch(monkeypatch)
    path = _list_file(tmp_path)
    argv = _with_list(_launch_argv(tmp_path, command, run_id, extra), path, artifacts.file_sha256(path))
    assert tuning.main(argv) == 2
    _assert_refused_before_the_run(tmp_path, capsys, run_id)
