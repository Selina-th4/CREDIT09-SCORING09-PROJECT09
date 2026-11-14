"""The refit launcher's own steps on synthetic inputs: the tolerance read from the protocol, the median rounds, the
configuration check, the refit job on synthetic rows, the classification of a refit child, the re-run comparison, the
storage check and the report of a refit run. No Development row is read."""

import hashlib
import json
import math
import pickle

import numpy as np
import pandas as pd
import pytest

from src.models import artifacts, refit_runs, run_report, runner, tuning
from src.models import pipeline_common as common

PROTOCOL = ("## 17. Determinism\n\n### 17.3 Tolerance (UD-17)\n\nExact repeats.\n\nFinal tolerance [OWNER-DECIDED] "
            "(OD-P3-131; slot S8 filled): {value} for every model. Source: proof.\n\n### 17.4 Model artifacts\n")
PREDICTORS = {"numeric_predictors": ["A", "B", "C"], "string_predictors": [], "eligible_predictors": ["A", "B", "C"],
              "excluded_sources": []}


def _rows(size=120, constant=None):
    generator = np.random.default_rng(0)
    frame = pd.DataFrame({common.KEY_COLUMN: np.arange(1000, 1000 + size, dtype=np.int64)})
    for name in PREDICTORS["numeric_predictors"]:
        frame[name] = generator.normal(size=size)
    if constant is not None:
        frame[constant] = 1.0
    # Few positives, so that oversampling to the class ratio adds rows.
    frame[common.LABEL_COLUMN] = (frame["A"] + generator.normal(scale=0.5, size=size) > 1.4).astype(np.int64)
    return frame


def _spec(model, configuration="T", params=None, rounds=None):
    return refit_runs.refit_spec(model, configuration, params, rounds, PREDICTORS)


def test_tolerance_read_from_the_protocol_equals_the_runner_value():
    protocol = PROTOCOL.format(value="1e-15").encode("utf-8")
    assert refit_runs.check_tolerance(protocol) == runner.RERUN_TOLERANCE


def test_tolerance_that_differs_from_the_runner_value_blocks():
    with pytest.raises(tuning.LaunchBlocked) as blocked:
        refit_runs.check_tolerance(PROTOCOL.format(value="1e-12").encode("utf-8"))
    assert blocked.value.reasons == ["tolerance-differs-from-the-runner"]


def test_protocol_without_a_registered_tolerance_blocks():
    with pytest.raises(tuning.LaunchBlocked) as blocked:
        refit_runs.check_tolerance(b"## 17. Determinism\n\n### 17.3 Tolerance\n\nnone yet\n")
    assert blocked.value.reasons == ["tolerance-not-registered"]


def test_booster_rounds_are_the_median_of_the_five_fold_n_best_with_their_description():
    rounds, description = refit_runs.refit_rounds("lightgbm", [120, 140, 130, 150, 110])
    assert rounds == 130 and description["median"] == 130
    assert (description["minimum"], description["maximum"]) == (110, 150)
    assert description["mean"] == 130 and description["sd"] == pytest.approx(math.sqrt(250))


def test_missing_fold_n_best_blocks_a_booster_and_other_models_take_no_rounds():
    with pytest.raises(tuning.LaunchBlocked) as blocked:
        refit_runs.refit_rounds("xgboost", [120, 140, 130, 150])
    assert blocked.value.reasons == ["fold-n-best-missing"]
    assert refit_runs.refit_rounds("rf", []) == (None, None)


def test_run_identifier_names_its_model_and_configuration():
    match = refit_runs.RUN_ID.fullmatch("step38-refit-lr_woe-CW-01")
    assert match.groups() == ("lr_woe", "CW")
    assert refit_runs.RUN_ID.fullmatch("step38-refit-lr-X-01") is None


def test_configuration_file_that_differs_from_the_source_or_study_run_blocks():
    digest = "c" * 64
    manifest = {"inputs": {"configuration_sha256": digest}}
    refit_runs.check_configuration_sha256(digest, manifest, manifest)
    for source, study in ((manifest, {"inputs": {}}), ({"inputs": {"configuration_sha256": "d" * 64}}, manifest)):
        with pytest.raises(tuning.LaunchBlocked) as blocked:
            refit_runs.check_configuration_sha256(digest, source, study)
        assert blocked.value.reasons == ["configuration-differs-from-the-source-run"]


def test_refit_job_fits_every_row_and_predicts_every_row():
    rows = _rows()
    for model in ("lr", "rf", "lr_woe"):
        record, predictions, fitted = refit_runs.fit_refit_job(_spec(model), rows)
        assert record["status"] == runner.COMPLETED and record["estimator_fit_calls"] == 1
        assert predictions.shape == (len(rows),) and np.isfinite(predictions).all()
        assert record["fitted_model_sha256"] == hashlib.sha256(fitted).hexdigest()
        assert record["fit_rows_identifiers_sha256"] == record["identifiers_sha256"]


def test_lr_predictor_all_one_blocks_the_refit_since_no_case_is_accepted():
    record, predictions, fitted = refit_runs.fit_refit_job(_spec("lr"), _rows(constant="C"))
    assert record["status"] == runner.BLOCKED and record["reasons"] == [runner.BLOCKED_CASE]
    assert predictions is None and fitted is None
    assert record["blocking_cases"][0]["predictor"] == "C"


def test_booster_refit_takes_the_median_rounds_and_converts_the_leaf_share_with_the_rows_supplied():
    rows = _rows()
    record, _, fitted = refit_runs.fit_refit_job(_spec("lightgbm", "OS", {"min_child_samples_share": 0.05}, 7), rows)
    estimator = pickle.loads(fitted)["estimator"]
    assert estimator.get_params()["n_estimators"] == 7
    positives = int(rows[common.LABEL_COLUMN].sum())
    supplied = len(rows) + max(0, -(-(len(rows) - positives) // 4) - positives)
    assert estimator.get_params()["min_child_samples"] == math.ceil(0.05 * supplied)
    assert record["fit_rows_identifiers_sha256"] != record["identifiers_sha256"]
    _, _, fitted = refit_runs.fit_refit_job(_spec("xgboost", rounds=5), rows)
    assert pickle.loads(fitted)["estimator"].get_params()["n_estimators"] == 5


def test_class_weighted_refit_completes():
    record, predictions, _ = refit_runs.fit_refit_job(_spec("rf", "CW"), _rows())
    assert record["status"] == runner.COMPLETED and predictions is not None


def _frames(record, predictions=None, fitted=None):
    frames = [(runner.READY, b"", 0.0)]
    if predictions is not None:
        frames.append((runner.PREDICTIONS, predictions, 0.0))
        frames.append((refit_runs.MODEL_FRAME, fitted, 0.0))
    frames.append((runner.RECORD, artifacts.canonical_json(record), 0.0))
    return frames


def test_refit_child_is_classified_from_its_frames_and_record():
    payload, fitted = np.array([0.25, 0.75]).astype("<f8").tobytes(), b"model"
    record = {**refit_runs._new_record(None), "sent_predictions_sha256": hashlib.sha256(payload).hexdigest(),
              "fitted_model_sha256": hashlib.sha256(fitted).hexdigest()}
    status, *_ = refit_runs.classify_refit_job(timed_out=False, exit_code=0, frames=_frames(record, payload, fitted),
                                               malformed=False, expected_rows=2)
    assert status == runner.COMPLETED
    status, reasons, *_ = refit_runs.classify_refit_job(
        timed_out=False, exit_code=0, frames=_frames(record, payload, b"other"), malformed=False, expected_rows=2)
    assert (status, reasons) == (runner.PROTOCOL_ERROR, ["fitted-model-bytes-differ"])
    blocked = {**refit_runs._new_record(None), "status": runner.BLOCKED, "reasons": [runner.BLOCKED_CASE]}
    status, reasons, *_ = refit_runs.classify_refit_job(timed_out=False, exit_code=0, frames=_frames(blocked),
                                                        malformed=False, expected_rows=2)
    assert (status, reasons) == (runner.BLOCKED, [runner.BLOCKED_CASE])
    status, reasons, *_ = refit_runs.classify_refit_job(timed_out=True, exit_code=-9, frames=[], malformed=False,
                                                        expected_rows=2)
    assert (status, reasons) == (runner.TIMEOUT, ["refit-job-timeout"])


def _outcome(values):
    values = np.asarray(values, dtype=np.float64)
    return {"values": values, "prediction": runner.prediction_hash(np.arange(values.size), values)}


def test_rerun_within_the_tolerance_passes_and_beyond_it_blocks():
    assert refit_runs.compare_refits(_outcome([0.1, 0.2]), _outcome([0.1, 0.2]), 1e-15) == (
        refit_runs.WITHIN_TOLERANCE, [], 0.0)
    comparison, reasons, largest = refit_runs.compare_refits(_outcome([0.1, 0.2]), _outcome([0.1, 0.2 + 1e-9]), 1e-15)
    assert (comparison, reasons) == (artifacts.COMPARISON_BLOCKED, ["difference-beyond-the-tolerance"])
    assert largest > 1e-15


def test_rerun_with_a_missing_vector_blocks():
    assert refit_runs.compare_refits(_outcome([0.1]), {"values": None}, 1e-15) == (
        artifacts.COMPARISON_BLOCKED, ["vector-missing"], None)


def test_refit_run_storage_check_reports_an_extra_file_and_a_file_in_the_work_directory(tmp_path):
    (tmp_path / artifacts.WORK_DIRECTORY_NAME).mkdir()
    (tmp_path / artifacts.MANIFEST_NAME).write_bytes(b"{}\n")
    (tmp_path / artifacts.FITTED_MODEL_NAME).write_bytes(b"model")
    assert artifacts.refit_run_storage_violations(tmp_path) == []
    (tmp_path / artifacts.WORK_DIRECTORY_NAME / "left.tmp").write_bytes(b"")
    (tmp_path / "predictions.parquet").write_bytes(b"")
    assert artifacts.refit_run_storage_violations(tmp_path) == ["predictions.parquet", "work/left.tmp"]


def test_refit_report_holds_words_only(tmp_path):
    runs = tmp_path / "runs"
    (runs / "step38-refit-xgboost-T-01").mkdir(parents=True)
    evidence = {"largest_absolute_difference": 3.25e-16, "refit_jobs": [
        {"status": runner.COMPLETED, "reasons": [], "prediction": {"prediction_sha256": "e" * 64, "key_sha256": "f" * 64}},
        {"status": runner.COMPLETED, "reasons": [], "prediction": {"prediction_sha256": "e" * 64, "key_sha256": "f" * 64}},
    ]}
    manifest = {"run_kind": artifacts.REFIT_RUN, "run_id": "step38-refit-xgboost-T-01", "model": "xgboost",
                "configuration": "T", "source_run_id": "step34-tmain-01", "study_run_id": "step34-study-01",
                artifacts.MANIFEST_STATE: artifacts.MANIFEST_FINAL, "halted": False, "stop_reasons": [],
                "approval": {"approval_code": "OD-P3-20"}, "rerun_comparison": refit_runs.WITHIN_TOLERANCE,
                "rerun_evidence": evidence, "rounds_description": {"mean": 131.4, "sd": 15.811}, "storage_violations": [],
                "artifacts": {artifacts.FITTED_MODEL_NAME: "a" * 64}, artifacts.RUN_END_FIELD: artifacts.run_end_record()}
    payload = artifacts.canonical_json(manifest)
    (runs / "step38-refit-xgboost-T-01" / artifacts.MANIFEST_NAME).write_bytes(payload)
    output = tmp_path / "refit.md"
    assert run_report.main(["refit-run", "--runs-directory", str(runs), "--manifest-sha256",
                            hashlib.sha256(payload).hexdigest(), "--output", str(output)]) == 0
    text = output.read_text(encoding="utf-8")
    assert "- re-run outcome: WITHIN-TOLERANCE\n" in text and "- run-end record: present, no stop\n" in text
    assert "- fitted model listed in the manifest: yes\n" in text
    assert all(value not in text for value in ("3.25e-16", "131.4", "15.811", "e" * 64))
    assert json.loads(payload)["rounds_description"]["mean"] == 131.4
