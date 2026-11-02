"""Synthetic tests of the artifact writers: the out-of-fold predictions of a U scoring run with their margins, the
per-fold records, and the A2 bin counts of a string predictor."""

import hashlib
import json
import pickle
import struct
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import pytest

# Import src from the tree that holds this file, ahead of anything else on sys.path.
TREE_ROOT = Path(__file__).resolve().parents[1]
if sys.path[:1] != [str(TREE_ROOT)]:
    sys.path.insert(0, str(TREE_ROOT))

from src.models import artifacts, fold_procedure, runner, scorer  # noqa: E402
from src.models import pipeline_common as common  # noqa: E402
from src.models.pipeline_onehot import OneHotPreprocessor  # noqa: E402
from src.models.pipeline_woe import WoePreprocessor  # noqa: E402

KEY = common.KEY_COLUMN
LABEL = common.LABEL_COLUMN
NUMERIC = ["AMT_INCOME_TOTAL", "AMT_CREDIT", "FLAG_PHONE"]
STRING = ["NAME_CONTRACT_TYPE"]
ELIGIBLE = NUMERIC + STRING
DEVELOPMENT_ROWS = 1000
FIRST_IDENTIFIER = 100000
BOOSTER_N_MAX = 1000
RUN_METADATA = {
    "run_id": "step33-uscoring-01",
    "code_commit": "f" * 40,
    "protocol_version": 8,
    "protocol_sha256": "e" * 64,
    "inputs": {"development": "synthetic"},
}
APPROVAL = {"status": "approved", "approval_code": "OD-P3-902", "run": "NEXT", "commit": "a" * 40,
            "plan_sha256": "b" * 64, "protocol_sha256": "e" * 64}


def _development():
    """Return synthetic Development rows in a fixed order and the outer fold of each row."""
    rng = np.random.default_rng(42)
    income = rng.normal(0.0, 1.0, DEVELOPMENT_ROWS)
    frame = pd.DataFrame(
        {
            KEY: np.arange(FIRST_IDENTIFIER, FIRST_IDENTIFIER + DEVELOPMENT_ROWS, dtype=np.int64),
            "AMT_INCOME_TOTAL": income,
            "AMT_CREDIT": rng.normal(0.0, 1.0, DEVELOPMENT_ROWS),
            "FLAG_PHONE": (rng.random(DEVELOPMENT_ROWS) < 0.3).astype(np.float64),
            "NAME_CONTRACT_TYPE": rng.choice(
                np.array(["Cash loans", "Revolving loans"], dtype=object), DEVELOPMENT_ROWS, p=[0.7, 0.3]
            ),
        }
    )
    logits = -1.0 + 1.2 * income + rng.normal(0.0, 1.0, DEVELOPMENT_ROWS)
    frame[LABEL] = (rng.random(DEVELOPMENT_ROWS) < 1.0 / (1.0 + np.exp(-logits))).astype(np.int64)
    folds = rng.permutation(np.arange(DEVELOPMENT_ROWS) % 5)
    return frame, folds


def _configurations():
    return {"U": {"numeric_predictors": NUMERIC, "string_predictors": STRING, "eligible_predictors": ELIGIBLE,
                  "excluded_sources": []}}


def _spec(model, job_kind="u_scoring"):
    job = {"job_kind": job_kind, "model": model, "configuration": "U", "fold": 0,
           "baseline": model in runner.BOOSTERS}
    return runner.fold_job_spec(job, _configurations(), Path("unused-run-directory"), u_scoring=job_kind == "u_scoring")


def _oof_inputs():
    positions = np.array([3, 0, 4, 2, 1])
    folds = np.array([1, 0, 2, 4, 3])
    labels = np.array([1, 0, 0, 1, 0])
    probabilities = np.array([0.8, 0.1, 0.3, 0.6, 0.2])
    return folds, positions, labels, probabilities


def test_predictions_file_holds_one_row_per_development_row_with_its_margin(tmp_path):
    folds, positions, labels, probabilities = _oof_inputs()
    margins = np.log(probabilities / (1.0 - probabilities))
    path = tmp_path / "lr" / artifacts.OOF_PREDICTIONS_NAME
    digest = artifacts.write_oof_predictions(path, folds, positions, labels, probabilities, margins)
    assert digest == artifacts.file_sha256(path)
    table = pq.read_table(path)
    assert table.schema == artifacts.OOF_SCHEMA
    rows = table.to_pylist()
    order = np.argsort(positions)
    assert [row["row_position"] for row in rows] == list(range(5))
    assert [row["fold"] for row in rows] == folds[order].tolist()
    assert [row["label"] for row in rows] == labels[order].tolist()
    assert [row["probability"] for row in rows] == probabilities[order].tolist()
    assert [row["margin"] for row in rows] == margins[order].tolist()
    assert {row["output_kind"] for row in rows} == {artifacts.MARGIN_AND_PROBABILITY}


def test_forest_predictions_carry_no_invented_margin(tmp_path):
    path = tmp_path / "rf" / artifacts.OOF_PREDICTIONS_NAME
    artifacts.write_oof_predictions(path, *_oof_inputs())
    rows = pq.read_table(path).to_pylist()
    assert {row["output_kind"] for row in rows} == {artifacts.PROBABILITY_ONLY}
    assert all(row["margin"] is None for row in rows)


@pytest.mark.parametrize(
    "change",
    [
        {"positions": np.array([3, 0, 5, 2, 1])},
        {"positions": np.array([3, 0, 3, 2, 1])},
        {"positions": np.array([3.0, 0.0, 4.0, 2.0, 1.0])},
        {"folds": np.array([1, 0, 2, 5, 3])},
        {"labels": np.array([1, 0, 2, 1, 0])},
        {"probabilities": np.array([0.8, np.nan, 0.3, 0.6, 0.2])},
        {"probabilities": np.array([0.8, 1.5, 0.3, 0.6, 0.2])},
        {"margins": np.array([0.1, 0.2])},
        {"margins": np.array([0.1, np.inf, 0.3, 0.4, 0.5])},
    ],
)
def test_predictions_file_is_refused_before_writing_when_a_row_breaks_the_format(tmp_path, change):
    folds, positions, labels, probabilities = _oof_inputs()
    values = {"folds": folds, "positions": positions, "labels": labels, "probabilities": probabilities,
              "margins": None, **change}
    path = tmp_path / artifacts.OOF_PREDICTIONS_NAME
    with pytest.raises(ValueError):
        artifacts.write_oof_predictions(path, values["folds"], values["positions"], values["labels"],
                                        values["probabilities"], values["margins"])
    assert not path.exists()


def test_predictions_file_is_never_replaced(tmp_path):
    path = tmp_path / artifacts.OOF_PREDICTIONS_NAME
    artifacts.write_oof_predictions(path, *_oof_inputs())
    with pytest.raises(FileExistsError):
        artifacts.write_oof_predictions(path, *_oof_inputs())


def test_predictions_paths_are_one_per_model():
    assert artifacts.oof_predictions_path() == artifacts.OOF_PREDICTIONS_NAME
    assert artifacts.oof_predictions_path("lightgbm") == f"lightgbm/{artifacts.OOF_PREDICTIONS_NAME}"
    with pytest.raises(ValueError):
        artifacts.oof_predictions_path("catboost")


def test_storage_check_accepts_the_predictions_files_in_a_u_scoring_run_only(tmp_path):
    (tmp_path / artifacts.WORK_DIRECTORY_NAME).mkdir()
    (tmp_path / artifacts.FOLD_JOB_LOG_NAME).write_text("", encoding="utf-8")
    artifacts.write_oof_predictions(tmp_path / artifacts.oof_predictions_path("lr"), *_oof_inputs())
    assert artifacts.storage_violations(tmp_path) == ["lr", "lr/oof-predictions.parquet"]
    assert artifacts.storage_violations(tmp_path, fold_artifacts=True) == ["lr", "lr/oof-predictions.parquet"]
    assert artifacts.storage_violations(tmp_path, u_scoring=True) == []
    (tmp_path / "lr" / "other.parquet").write_text("x", encoding="utf-8")
    (tmp_path / artifacts.OOF_PREDICTIONS_NAME).write_text("x", encoding="utf-8")
    assert artifacts.storage_violations(tmp_path, u_scoring=True) == ["lr/other.parquet", "oof-predictions.parquet"]


def _matrix(rows, seed):
    rng = np.random.default_rng(seed)
    matrix = rng.normal(size=(rows, 4))
    logits = matrix[:, 0] - 0.5 * matrix[:, 1]
    labels = (rng.random(rows) < 1.0 / (1.0 + np.exp(-logits))).astype(np.int64)
    return matrix, labels


def test_raw_margin_of_logistic_regression_and_none_for_the_forest():
    train, labels = _matrix(300, 1)
    valid, _ = _matrix(50, 2)
    model = fold_procedure.logistic_regression().fit(train, labels)
    margin = fold_procedure.raw_margin("lr", model, valid)
    np.testing.assert_allclose(1.0 / (1.0 + np.exp(-margin)), model.predict_proba(valid)[:, 1], rtol=0, atol=1e-12)
    forest = fold_procedure.random_forest().set_params(n_estimators=10).fit(train, labels)
    assert fold_procedure.raw_margin("rf", forest, valid) is None


@pytest.mark.parametrize("model", ["xgboost", "lightgbm"])
def test_raw_margin_of_a_booster_is_the_log_odds_of_its_probability(model):
    train, labels = _matrix(400, 3)
    valid, _ = _matrix(50, 4)
    if model == "xgboost":
        estimator = fold_procedure.xgboost_classifier(baseline=True, n_estimators=20)
        estimator.fit(train, labels, verbose=False)
    else:
        estimator = fold_procedure.lightgbm_classifier(baseline=True, n_estimators=20)
        estimator.fit(train, labels, categorical_feature=[])
    margin = fold_procedure.raw_margin(model, estimator, valid)
    assert margin.dtype == np.float64 and margin.shape == (50,)
    np.testing.assert_allclose(1.0 / (1.0 + np.exp(-margin)), estimator.predict_proba(valid)[:, 1], rtol=0, atol=1e-6)


def test_u_scoring_job_returns_margins_and_other_jobs_return_none():
    development, folds = _development()
    fold = runner.split_fold(development, folds, 0)
    scoring = runner.fit_fold_job(_spec("lr"), fold.train, fold.valid)
    assert scoring.margins is not None and scoring.margins.shape == scoring.predictions.shape
    np.testing.assert_allclose(1.0 / (1.0 + np.exp(-scoring.margins)), scoring.predictions, rtol=0, atol=1e-12)
    assert scoring.record["u_library_defaults"] == {"C": 1.0}
    assert runner.fit_fold_job(_spec("rf"), fold.train, fold.valid).margins is None
    timing = runner.fit_fold_job(_spec("lr", job_kind="u"), fold.train, fold.valid)
    assert timing.margins is None


THREE = np.full(3, 0.5).astype("<f8").tobytes()


def _record(**changes):
    record = {**dict.fromkeys(runner.CHILD_RECORD_FIELDS), "status": "completed", "reasons": [],
              "sent_predictions_sha256": hashlib.sha256(THREE).hexdigest(), **changes}
    return artifacts.canonical_json(record)


@pytest.mark.parametrize(
    "margins, record, expected",
    [
        (THREE, _record(sent_margins_sha256=hashlib.sha256(THREE).hexdigest()), ("completed", [])),
        (THREE, _record(), ("protocol-error", ["margin-bytes-differ"])),
        (np.full(2, 0.5).astype("<f8").tobytes(), _record(sent_margins_sha256=hashlib.sha256(THREE).hexdigest()),
         ("protocol-error", ["margin-bytes-differ"])),
    ],
)
def test_margin_frame_is_checked_like_the_prediction_frame(margins, record, expected):
    frames = [(b"R", b"", 0.0), (b"P", THREE, 0.0), (b"M", margins, 0.0), (b"J", record, 0.0)]
    status, reasons, _, _ = runner.classify_fold_job(
        timed_out=False, exit_code=0, frames=frames, malformed=False, expected_rows=3
    )
    assert (status, reasons) == expected


def test_u_scoring_jobs_are_refused_outside_a_u_scoring_run(tmp_path):
    job = {"job_kind": "u_scoring", "model": "lr", "configuration": "U", "fold": 0}
    with pytest.raises(ValueError):
        runner.fold_job_spec(job, _configurations(), tmp_path)
    with pytest.raises(ValueError):
        runner.fold_job_spec({**job, "job_kind": "u"}, _configurations(), tmp_path, u_scoring=True)
    assert runner.fold_job_spec(job, _configurations(), tmp_path, u_scoring=True)["context"] == "scoring"


def _fake_values(positions):
    return 0.2 + 0.6 * (np.asarray(positions) % 7) / 7.0


def _fake_run_fold_job(spec, fold_data, *, code_root, work_directory, **options):
    """Complete each job in memory with fixed predictions, and margins for every model but the forest."""
    values = _fake_values(fold_data.valid_positions)
    margins = None if spec["model"] == "rf" else np.log(values / (1.0 - values))
    entry = {"job": {field: spec[field] for field in runner.JOB_SUMMARY_FIELDS}, "status": "completed",
             "reasons": [], "child": None, "prediction": runner.prediction_hash(fold_data.valid_positions, values)}
    return runner.FoldJobOutcome(status="completed", entry=entry, values=values, margins=margins)


def _timing_record(data):
    """Return a timing record whose U job hashes are those that the in-memory jobs produce."""
    entries = []
    for model in artifacts.MODELS:
        for fold in artifacts.FOLDS:
            positions = data[fold].valid_positions
            entries.append({"job": {"job_kind": "u", "model": model, "fold": fold},
                            "prediction": runner.prediction_hash(positions, _fake_values(positions))})
    return {"run_kind": "timing_record", "fold_jobs": entries}


def _u_scoring_run(monkeypatch, tmp_path, jobs=None):
    monkeypatch.setattr(runner, "run_fold_job", _fake_run_fold_job)
    development, folds = _development()
    data = {fold: runner.split_fold(development, folds, fold) for fold in artifacts.FOLDS}
    inputs = runner.UScoringInputs(labels=development[LABEL].to_numpy(), timing_manifest=_timing_record(data),
                                   cross_version_change=False, approval=APPROVAL)
    run_directory = tmp_path / "step33-uscoring-01"
    manifest = runner.run_fold_jobs(
        runner.u_scoring_jobs() if jobs is None else jobs, _configurations(), data, run_directory,
        run_metadata=RUN_METADATA, code_root=TREE_ROOT, u_scoring=inputs,
    )
    return manifest, run_directory, development, folds


def test_u_scoring_run_writes_one_predictions_file_per_model_and_its_comparison(monkeypatch, tmp_path):
    manifest, run_directory, development, folds = _u_scoring_run(monkeypatch, tmp_path)
    assert manifest["run_kind"] == "u-scoring" and manifest["halted"] is False
    assert manifest["storage_violations"] == [] and manifest["approval"] == APPROVAL
    assert manifest["cross_version_change"] is False
    assert manifest["u_hash_comparison"]["hash_comparison"] == "EQUAL"
    for model in artifacts.MODELS:
        relative = artifacts.oof_predictions_path(model)
        assert manifest["artifacts"][relative] == artifacts.file_sha256(run_directory / relative)
        frame = pd.read_parquet(run_directory / relative)
        np.testing.assert_array_equal(frame["row_position"].to_numpy(), np.arange(DEVELOPMENT_ROWS))
        np.testing.assert_array_equal(frame["fold"].to_numpy(), folds)
        np.testing.assert_array_equal(frame["label"].to_numpy(), development[LABEL].to_numpy())
        np.testing.assert_array_equal(frame["probability"].to_numpy(), _fake_values(np.arange(DEVELOPMENT_ROWS)))
        assert set(frame["output_kind"]) == {"probability_only" if model == "rf" else "margin_and_probability"}


def test_halted_u_scoring_run_writes_no_predictions_file(monkeypatch, tmp_path):
    def failing(spec, fold_data, **options):
        outcome = _fake_run_fold_job(spec, fold_data, **options)
        if spec["model"] == "xgboost" and spec["fold"] == 2:
            entry = {**outcome.entry, "status": "error", "reasons": ["fold-job-error"], "prediction": None}
            return runner.FoldJobOutcome(status="error", entry=entry, values=None)
        return outcome

    monkeypatch.setattr(runner, "run_fold_job", failing)
    development, folds = _development()
    data = {fold: runner.split_fold(development, folds, fold) for fold in artifacts.FOLDS}
    inputs = runner.UScoringInputs(labels=development[LABEL].to_numpy(), timing_manifest=_timing_record(data),
                                   cross_version_change=False, approval=APPROVAL)
    run_directory = tmp_path / "step33-uscoring-01"
    manifest = runner.run_fold_jobs(runner.u_scoring_jobs(), _configurations(), data, run_directory,
                                    run_metadata=RUN_METADATA, code_root=TREE_ROOT, u_scoring=inputs)
    assert manifest["halted"] is True and manifest["u_hash_comparison"]["hash_comparison"] == "BLOCKED"
    assert not any(run_directory.glob("*/" + artifacts.OOF_PREDICTIONS_NAME))


def test_scorer_scores_one_model_file_and_writes_its_scores_beside_it(monkeypatch, tmp_path):
    _, run_directory, development, folds = _u_scoring_run(monkeypatch, tmp_path)
    scores = scorer.score_run(run_directory, APPROVAL, "lightgbm")
    expected = scorer.registered_metrics(folds, development[LABEL].to_numpy(), _fake_values(np.arange(DEVELOPMENT_ROWS)))
    assert scores["per_fold"] == expected["per_fold"] and scores["model"] == "lightgbm"
    written = json.loads((run_directory / "lightgbm" / scorer.SCORES_NAME).read_bytes())
    assert written["dec060_status"] == scorer.investigation_status(expected["mean_roc_auc"])
    assert not (run_directory / scorer.SCORES_NAME).exists()
    with pytest.raises(FileExistsError):
        scorer.score_run(run_directory, APPROVAL, "lightgbm")


def test_u_scoring_run_with_real_children_sends_margins_through_the_pipe(tmp_path):
    development, folds = _development()
    data = {fold: runner.split_fold(development, folds, fold) for fold in artifacts.FOLDS}
    inputs = runner.UScoringInputs(labels=development[LABEL].to_numpy(), timing_manifest=_timing_record(data),
                                   cross_version_change=False, approval=APPROVAL)
    jobs = [{"job_kind": "u_scoring", "model": "lr", "configuration": "U", "fold": fold} for fold in artifacts.FOLDS]
    run_directory = tmp_path / "step33-uscoring-01"
    manifest = runner.run_fold_jobs(jobs, _configurations(), data, run_directory, run_metadata=RUN_METADATA,
                                    code_root=TREE_ROOT, u_scoring=inputs)
    assert [entry["status"] for entry in manifest["fold_jobs"]] == ["completed"] * 5
    assert all(entry["child"]["sent_margins_sha256"] is not None for entry in manifest["fold_jobs"])
    frame = pd.read_parquet(run_directory / artifacts.oof_predictions_path("lr"))
    np.testing.assert_allclose(1.0 / (1.0 + np.exp(-frame["margin"].to_numpy())), frame["probability"].to_numpy(),
                               rtol=0, atol=1e-12)
    assert manifest["storage_violations"] == [] and manifest["u_hash_comparison"]["hash_comparison"] == "BLOCKED"


def _fold():
    development, folds = _development()
    return runner.split_fold(development, folds, 0)


def test_fold_records_hold_the_fit_calls_rows_and_coefficients_of_a_linear_fold_job(tmp_path):
    fold = _fold()
    record = runner.fit_fold_job(_spec("lr", job_kind="u"), fold.train, fold.valid).record
    preprocessor = OneHotPreprocessor(numeric_predictors=NUMERIC, string_predictors=STRING,
                                      eligible_predictors=ELIGIBLE, branch="linear").fit(fold.train)
    labels = fold.train[LABEL].to_numpy()
    estimator = fold_procedure.logistic_regression().fit(preprocessor.transform(fold.train), labels)
    directory = tmp_path / "fold-0" / "lr"
    written = artifacts.write_fold_records(directory, record, preprocessor, estimator)
    assert set(written) == {artifacts.FOLD_RECORD_NAME, artifacts.FITTED_PREPROCESSING_NAME, artifacts.FITTED_MODEL_NAME}
    for name, digest in written.items():
        assert digest == artifacts.file_sha256(directory / name)
    content = json.loads((directory / artifacts.FOLD_RECORD_NAME).read_bytes())
    assert content["estimator_fit_calls"] == 1 and content["fitted_steps"] == record["fitted_steps"]
    assert content["weighting"] is None and (content["n_run"], content["n_best"], content["stop_records"]) == (None, None, [])
    assert content["coefficients"]["coef"] == estimator.coef_.ravel().tolist()
    assert content["coefficients"]["intercept"] == estimator.intercept_.ravel().tolist()
    loaded = pickle.loads((directory / artifacts.FITTED_MODEL_NAME).read_bytes())
    valid = preprocessor.transform(fold.valid)
    np.testing.assert_array_equal(loaded.predict_proba(valid), estimator.predict_proba(valid))
    with pytest.raises(FileExistsError):
        artifacts.write_fold_records(directory, record, preprocessor, estimator)


def test_fold_records_of_a_booster_hold_the_refit_and_no_early_stopping_score(monkeypatch, tmp_path):
    from lightgbm import LGBMClassifier

    fold = _fold()
    preprocessor = OneHotPreprocessor(numeric_predictors=NUMERIC, string_predictors=STRING,
                                      eligible_predictors=ELIGIBLE, branch="tree").fit(fold.train)
    fitted = []
    original = LGBMClassifier.fit

    def spy(self, *args, **kwargs):
        fitted.append(self)
        return original(self, *args, **kwargs)

    monkeypatch.setattr(LGBMClassifier, "fit", spy)
    result = fold_procedure.fit_booster_fold(
        fold_procedure.LIGHTGBM, preprocessor.transform(fold.train), fold.train[LABEL].to_numpy(),
        preprocessor.transform(fold.valid), context="configuration", n_max=BOOSTER_N_MAX,
    )
    assert result["status"] == fold_procedure.CONFIRMED
    scores = [float(value) for value in fitted[0].evals_result_["inner_valid"]["auc"] if len(repr(float(value))) >= 8]
    assert scores
    record = {"estimator_fit_calls": 2, "n_run": result["n_run"], "n_best": result["n_best"],
              "stop_records": result["stop_records"], "fitted_steps": []}
    directory = tmp_path / "fold-0" / "lightgbm"
    artifacts.write_fold_records(directory, record, preprocessor, result["model"], weighting="class_weighting")
    loaded = pickle.loads((directory / artifacts.FITTED_MODEL_NAME).read_bytes())
    assert loaded.get_params()["n_estimators"] == result["n_best"]
    np.testing.assert_array_equal(loaded.predict_proba(preprocessor.transform(fold.valid))[:, 1], result["oof"])
    content = json.loads((directory / artifacts.FOLD_RECORD_NAME).read_bytes())
    assert content["coefficients"] is None and content["weighting"] == "class_weighting"
    for path in directory.iterdir():
        data = path.read_bytes()
        for value in scores:
            assert repr(value).encode("ascii") not in data, path.name
            assert struct.pack("<d", value) not in data, path.name


def test_a2_string_predictor_has_no_requested_bins_and_counts_its_vocabulary_with_the_missing_token(tmp_path):
    rng = np.random.default_rng(5)
    rows = 400
    frame = pd.DataFrame(
        {
            "AMT_INCOME_TOTAL": rng.normal(size=rows),
            "NAME_CONTRACT_TYPE": rng.choice(np.array(["Cash loans", "Revolving loans"], dtype=object), rows),
        }
    )
    frame.loc[::8, "NAME_CONTRACT_TYPE"] = None
    labels = (rng.random(rows) < 0.3).astype(np.int64)
    woe = WoePreprocessor(numeric_predictors=["AMT_INCOME_TOTAL"], string_predictors=["NAME_CONTRACT_TYPE"],
                          eligible_predictors=["AMT_INCOME_TOTAL", "NAME_CONTRACT_TYPE"], n_bins=10).fit(frame, labels)
    vocabulary = woe.normaliser_.vocabularies_["NAME_CONTRACT_TYPE"]
    assert common.MISSING_TOKEN in vocabulary and len(vocabulary) == 3
    directory = tmp_path / "fold-0" / "lr_woe"
    artifacts.write_fold_artifacts(directory, woe, labels, ["AMT_INCOME_TOTAL", "NAME_CONTRACT_TYPE"])
    selection = {row["source_predictor"]: row for row in pq.read_table(directory / artifacts.WOE_SELECTION_NAME).to_pylist()}
    assert selection["NAME_CONTRACT_TYPE"]["bins_requested"] is None
    assert selection["NAME_CONTRACT_TYPE"]["bins_actual"] == len(vocabulary)
    numeric = selection["AMT_INCOME_TOTAL"]
    assert numeric["bins_requested"] == 10
    assert numeric["bins_actual"] == int(woe.discretizers_["AMT_INCOME_TOTAL"].n_bins_[0])
