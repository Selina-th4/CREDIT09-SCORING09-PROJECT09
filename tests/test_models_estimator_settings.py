"""Synthetic tests of the fixed estimator settings: the LightGBM bin sample, the forest's prediction threads and the
library values that U uses."""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

# Import src from the tree that holds this file, ahead of anything else on sys.path.
TREE_ROOT = Path(__file__).resolve().parents[1]
if sys.path[:1] != [str(TREE_ROOT)]:
    sys.path.insert(0, str(TREE_ROOT))

from src.models import fold_procedure, runner  # noqa: E402
from src.models import pipeline_common as common  # noqa: E402

KEY = common.KEY_COLUMN
LABEL = common.LABEL_COLUMN
NUMERIC = ["AMT_INCOME_TOTAL", "AMT_CREDIT", "FLAG_PHONE"]
STRING = ["NAME_CONTRACT_TYPE"]
ELIGIBLE = NUMERIC + STRING
DEVELOPMENT_ROWS = 800
FIRST_IDENTIFIER = 100000
# More rows than the bin construction sample of the override test, so that LightGBM draws that sample.
SAMPLED_ROWS = 2000
BIN_SAMPLE = SAMPLED_ROWS // 4
CHANGED_SEED = fold_procedure.SEED + 1
RUN_METADATA = {
    "run_id": "synthetic-run",
    "code_commit": "f" * 40,
    "protocol_version": 7,
    "protocol_sha256": "e" * 64,
    "inputs": {"development": "synthetic"},
}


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
    logits = -1.5 + 1.2 * income + rng.normal(0.0, 1.0, DEVELOPMENT_ROWS)
    frame[LABEL] = (rng.random(DEVELOPMENT_ROWS) < 1.0 / (1.0 + np.exp(-logits))).astype(np.int64)
    folds = rng.permutation(np.arange(DEVELOPMENT_ROWS) % 5)
    return frame, folds


def _fold():
    development, folds = _development()
    return runner.split_fold(development, folds, 0)


def _configurations():
    predictors = {"numeric_predictors": NUMERIC, "string_predictors": STRING, "eligible_predictors": ELIGIBLE,
                  "excluded_sources": []}
    return {"U": predictors, "pilot": predictors}


def _spec(model, job_kind="u", configuration="U"):
    job = {"job_kind": job_kind, "model": model, "configuration": configuration, "fold": 0}
    return runner.fold_job_spec(job, _configurations(), Path("unused-run-directory"))


def _matrix(rows, seed):
    """Return continuous synthetic rows with labels that follow the first two columns."""
    rng = np.random.default_rng(seed)
    matrix = rng.normal(size=(rows, 4))
    logits = matrix[:, 0] - 0.5 * matrix[:, 1]
    labels = (rng.random(rows) < 1.0 / (1.0 + np.exp(-logits))).astype(np.int64)
    return matrix, labels


def test_lightgbm_fixes_the_bin_sample_seed_and_writes_out_the_bin_sample_size():
    from lightgbm import LGBMClassifier

    params = fold_procedure.lightgbm_classifier().get_params()
    assert params["data_random_seed"] == fold_procedure.SEED == params["random_state"]
    assert params["subsample_for_bin"] == fold_procedure.BIN_CONSTRUCTION_SAMPLE
    assert params["subsample_for_bin"] == LGBMClassifier().get_params()["subsample_for_bin"]
    tuned = fold_procedure.lightgbm_classifier({"num_leaves": 63}, baseline=True).get_params()
    assert (tuned["data_random_seed"], tuned["subsample_for_bin"]) == (
        fold_procedure.SEED, fold_procedure.BIN_CONSTRUCTION_SAMPLE,
    )


def test_explicit_data_random_seed_overrides_the_seed_that_random_state_draws():
    from lightgbm import LGBMClassifier

    train, labels = _matrix(SAMPLED_ROWS, 11)
    valid, _ = _matrix(500, 12)

    def predictions(random_state, data_random_seed):
        params = {"num_leaves": 15, "subsample": 1.0, "colsample_bytree": 1.0}
        settings = fold_procedure.lightgbm_classifier(params, n_estimators=30).get_params()
        settings.update(random_state=random_state, subsample_for_bin=BIN_SAMPLE)
        if data_random_seed is None:
            del settings["data_random_seed"]
        else:
            settings["data_random_seed"] = data_random_seed
        model = LGBMClassifier(**settings)
        return model.fit(train, labels, categorical_feature=[]).predict_proba(valid)[:, 1]

    seed = fold_procedure.SEED
    # With the bin sample seed given, the estimator seed no longer moves the bins.
    np.testing.assert_array_equal(predictions(seed, seed), predictions(CHANGED_SEED, seed))
    # Without it, the estimator seed draws the bin sample, and the predictions follow it.
    assert not np.array_equal(predictions(seed, None), predictions(CHANGED_SEED, None))
    # The bin sample seed itself draws the sample.
    assert not np.array_equal(predictions(seed, seed), predictions(seed, 7))


def test_seed_check_changes_the_estimator_seed_alone_and_keeps_the_bin_sample_seed(monkeypatch):
    from lightgbm import LGBMClassifier

    original = fold_procedure.lightgbm_classifier

    def with_changed_seed(*args, **kwargs):
        return original(*args, **kwargs).set_params(random_state=CHANGED_SEED)

    fitted = []
    fit = LGBMClassifier.fit

    def spy(self, *args, **kwargs):
        fitted.append(self.get_params())
        return fit(self, *args, **kwargs)

    monkeypatch.setattr(fold_procedure, "lightgbm_classifier", with_changed_seed)
    monkeypatch.setattr(LGBMClassifier, "fit", spy)
    train, labels = _matrix(600, 21)
    valid, _ = _matrix(100, 22)
    fold_procedure.fit_booster_fold(
        fold_procedure.LIGHTGBM, train, labels, valid, context="configuration", baseline=True, n_max=40, patience=5,
    )
    assert fitted
    for params in fitted:
        assert params["random_state"] == CHANGED_SEED
        assert params["data_random_seed"] == fold_procedure.SEED
        assert params["subsample_for_bin"] == fold_procedure.BIN_CONSTRUCTION_SAMPLE


def test_forest_predicts_with_one_thread_and_keeps_eight_threads_for_its_fit():
    train, labels = _matrix(300, 31)
    valid, _ = _matrix(50, 32)
    forest = fold_procedure.random_forest().set_params(n_estimators=20)
    seen = []

    class Recorded(RandomForestClassifier):
        def predict_proba(self, X):
            seen.append(self.get_params()["n_jobs"])
            return super().predict_proba(X)

    recorded = Recorded(**forest.get_params())
    fitted, predictions = fold_procedure.fit_once(recorded, train, labels, valid)
    assert seen == [fold_procedure.FOREST_PREDICTION_JOBS] == [1]
    assert fitted.get_params()["n_jobs"] == fold_procedure.N_JOBS == 8
    pipeline = Pipeline([("scale", StandardScaler()), ("forest", Recorded(**forest.get_params()))]).fit(train, labels)
    fold_procedure.predict_positive(pipeline, valid)
    assert seen[-1] == 1 and pipeline.named_steps["forest"].get_params()["n_jobs"] == 8
    np.testing.assert_array_equal(predictions, fitted.set_params(n_jobs=1).predict_proba(valid)[:, 1])


def test_other_estimators_predict_with_their_own_settings():
    train, labels = _matrix(300, 41)
    valid, _ = _matrix(50, 42)
    model = fold_procedure.logistic_regression().fit(train, labels)
    np.testing.assert_array_equal(fold_procedure.predict_positive(model, valid), model.predict_proba(valid)[:, 1])


def test_forest_fold_job_predicts_with_one_thread(monkeypatch):
    seen = []
    predict = RandomForestClassifier.predict_proba
    fit = RandomForestClassifier.fit

    def predict_spy(self, X):
        seen.append(("predict", self.get_params()["n_jobs"]))
        return predict(self, X)

    def fit_spy(self, X, y, sample_weight=None):
        seen.append(("fit", self.get_params()["n_jobs"]))
        return fit(self, X, y, sample_weight=sample_weight)

    monkeypatch.setattr(RandomForestClassifier, "predict_proba", predict_spy)
    monkeypatch.setattr(RandomForestClassifier, "fit", fit_spy)
    fold = _fold()
    result = runner.fit_fold_job(_spec("rf"), fold.train, fold.valid)
    assert result.record["status"] == "completed"
    assert seen == [("fit", fold_procedure.N_JOBS), ("predict", fold_procedure.FOREST_PREDICTION_JOBS)]


def _fitted_u_estimator(model):
    """Return the estimator that U of ``model`` builds, fitted on synthetic rows, with fewer trees than U grows."""
    train, labels = _matrix(300, 51)
    if model == "lr":
        return fold_procedure.logistic_regression().fit(train, labels)
    if model == "rf":
        return fold_procedure.random_forest().set_params(n_estimators=20).fit(train, labels)
    if model == "xgboost":
        return fold_procedure.xgboost_classifier(baseline=True, n_estimators=20).fit(train, labels, verbose=False)
    return fold_procedure.lightgbm_classifier(baseline=True, n_estimators=20).fit(train, labels, categorical_feature=[])


@pytest.mark.parametrize("model", ["lr", "rf", "xgboost", "lightgbm"])
def test_u_library_defaults_are_read_from_the_fitted_estimator_and_never_missing(model):
    defaults = fold_procedure.u_library_defaults(model, _fitted_u_estimator(model))
    assert list(defaults) == list(fold_procedure.U_LIBRARY_PARAMETERS[model])
    assert all(value is not None for value in defaults.values())


def test_u_library_defaults_refuse_a_value_that_stays_unknown():
    class Unset:
        def get_params(self):
            return {"num_leaves": None, "min_child_samples": 20, "subsample": 1.0, "colsample_bytree": 1.0,
                    "learning_rate": 0.1}

    with pytest.raises(ValueError):
        fold_procedure.u_library_defaults("lightgbm", Unset())


def test_u_library_defaults_of_lr_and_the_forest_are_the_library_defaults():
    assert fold_procedure.u_library_defaults("lr", _fitted_u_estimator("lr")) == {
        "C": LogisticRegression().get_params()["C"]
    }
    defaults = RandomForestClassifier().get_params()
    # The library default None draws as many rows as the fit holds for each tree.
    assert defaults["max_samples"] is None
    assert fold_procedure.u_library_defaults("rf", _fitted_u_estimator("rf")) == {
        "max_features": defaults["max_features"],
        "min_samples_leaf": defaults["min_samples_leaf"],
        "max_samples": fold_procedure.FULL_BOOTSTRAP_SHARE,
    }
    assert fold_procedure.u_library_defaults("lr_woe", None) == {}


@pytest.mark.parametrize("model", ["xgboost", "lightgbm"])
def test_u_library_defaults_of_a_booster_keep_its_library_learning_rate(model):
    names = fold_procedure.U_LIBRARY_PARAMETERS[model]
    assert "learning_rate" in names
    defaults = fold_procedure.u_library_defaults(model, _fitted_u_estimator(model))
    if model == "lightgbm":
        from lightgbm import LGBMClassifier

        library = LGBMClassifier().get_params()
        assert defaults == {name: library[name] for name in names}
    else:
        # The wrapper leaves them unset; the values come from the configuration of the fitted booster.
        assert isinstance(defaults["max_depth"], int) and defaults["max_depth"] > 0
        assert all(isinstance(defaults[name], float) and defaults[name] > 0 for name in names if name != "max_depth")


def test_u_fold_job_reads_the_library_defaults_from_its_fitted_estimator(monkeypatch):
    seen = []
    read = fold_procedure.u_library_defaults

    def spy(model, estimator):
        seen.append((model, hasattr(estimator, "estimators_")))
        return read(model, estimator)

    monkeypatch.setattr(fold_procedure, "u_library_defaults", spy)
    fold = _fold()
    record = runner.fit_fold_job(_spec("rf"), fold.train, fold.valid).record
    assert seen == [("rf", True)]
    assert record["u_library_defaults"]["max_samples"] == fold_procedure.FULL_BOOTSTRAP_SHARE
    assert all(value is not None for value in record["u_library_defaults"].values())


def test_run_manifest_records_the_bin_sample_seed_and_the_u_library_defaults(tmp_path):
    development, folds = _development()
    data = {0: runner.split_fold(development, folds, 0)}
    jobs = [
        {"job_kind": "u", "model": "lr", "configuration": "U", "fold": 0},
        {"job_kind": "u_rerun", "model": "lr", "configuration": "U", "fold": 0},
        {"job_kind": "pilot", "model": "lr", "configuration": "pilot", "fold": 0, "params": {"C": 100.0}},
    ]
    manifest = runner.run_fold_jobs(
        jobs, _configurations(), data, tmp_path / "run", run_metadata=RUN_METADATA, code_root=TREE_ROOT,
    )
    assert [entry["status"] for entry in manifest["fold_jobs"]] == ["completed"] * 3
    seed = fold_procedure.SEED
    assert manifest["seeds"] == {"estimator": seed, "inner_split": seed, "resampling": seed, "data_random_seed": seed}
    assert manifest["u_library_defaults"] == {"lr": {"C": LogisticRegression().get_params()["C"]}}
    children = [entry["child"] for entry in manifest["fold_jobs"]]
    assert [child["u_library_defaults"] for child in children] == [{"C": 1.0}, {"C": 1.0}, None]
