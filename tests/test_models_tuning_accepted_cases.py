"""The accepted-case list of the tuning runs: the form of its rows and its effect on a fold-job of the linear branch."""

import json

import numpy as np
import pandas as pd
import pytest

from src.models import artifacts, runner
from src.models import pipeline_common as common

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
    return runner.fold_job_spec(job, CONFIGURATIONS, tmp_path / "run", True, accepted)


def test_accepted_case_row_accepts_the_plan_decision_row_form():
    assert runner.check_accepted_cases([_entry()])[0]["row"] == ROW


def test_accepted_case_row_still_accepts_the_earlier_form():
    assert runner.check_accepted_cases([_entry("OD33-5")])[0]["row"] == "OD33-5"


@pytest.mark.parametrize("row", ["OD34-7", "OD-P3-07", "OD-P3-", "XD-P3-7", "OD-P3-7 "])
def test_accepted_case_row_refuses_another_form(row):
    with pytest.raises(ValueError, match="decision row"):
        runner.check_accepted_cases([_entry(row)])


def test_acceptance_of_a_launch_accepts_the_plan_decision_row_form():
    assert runner._acceptances([("a" * 40, ROW)]) == [{"commit": "a" * 40, "row": ROW}]


def test_list_whose_sha256_differs_is_refused(tmp_path):
    path = tmp_path / "accepted.json"
    path.write_text(json.dumps([_entry()]), encoding="utf-8")
    with pytest.raises(ValueError, match="differs from the SHA-256"):
        runner.load_accepted_cases(path, "0" * 64)
    assert runner.load_accepted_cases(path, artifacts.file_sha256(path))[0]["row"] == ROW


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
        return runner.fold_job_spec(job, CONFIGURATIONS, tmp_path, True, accepted)["accepted_cases"]

    assert received("lr", 3) == expected
    assert received("lr", 2) == []
    assert received("rf", 3) == []
