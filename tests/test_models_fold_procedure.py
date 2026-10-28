"""Synthetic tests of the fold procedure: weights, resampling, estimators and the booster early-stopping fit."""

import math
import random
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedShuffleSplit
from sklearn.pipeline import Pipeline

# Import src from the tree that holds this file, ahead of anything else on sys.path.
TREE_ROOT = Path(__file__).resolve().parents[1]
if sys.path[:1] != [str(TREE_ROOT)]:
    sys.path.insert(0, str(TREE_ROOT))

from src.models import fold_procedure  # noqa: E402
from src.models.fold_procedure import (  # noqa: E402
    CLASS_WEIGHTING,
    CONFIRMED,
    INCONSISTENT,
    LIGHTGBM,
    NOT_CONFIRMED,
    OVERSAMPLING,
    PATIENCE,
    UNCONFIRMED_SCOPE,
    UNDERSAMPLING,
    XGBOOST,
)
from src.models.pipeline_woe import WoePreprocessor  # noqa: E402

PREDICTORS = ["AMT_FIRST", "AMT_SECOND", "AMT_THIRD", "AMT_FOURTH"]
TRAIN_ROWS = 400
VALID_ROWS = 100
# The largest value the registered tolerance of repeated runs can take.
DUPLICATE_TOLERANCE = 1e-9
NUMBER_WORDS = (
    "zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten",
    "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen", "twenty",
)


def _labels(n_negative, n_positive):
    values = np.concatenate([np.zeros(n_negative, dtype=int), np.ones(n_positive, dtype=int)])
    return np.random.default_rng(42).permutation(values)


def _fold():
    rng = np.random.default_rng(42)
    train = rng.normal(size=(TRAIN_ROWS, len(PREDICTORS)))
    logits = -1.8 + train @ np.array([1.0, -0.7, 0.4, 0.0])
    labels = (rng.random(TRAIN_ROWS) < 1.0 / (1.0 + np.exp(-logits))).astype(int)
    return train, labels, rng.normal(size=(VALID_ROWS, len(PREDICTORS)))


def _frame(matrix):
    return pd.DataFrame(matrix, columns=PREDICTORS)


def _registered_logistic():
    return LogisticRegression(
        l1_ratio=0.0, solver="lbfgs", max_iter=2000, tol=1e-4, fit_intercept=True, class_weight=None
    )


def _forest(**settings):
    fixed = {
        "n_estimators": 50,
        "bootstrap": True,
        "criterion": "gini",
        "max_depth": None,
        "min_samples_split": 2,
        "min_weight_fraction_leaf": 0.0,
        "max_leaf_nodes": None,
        "ccp_alpha": 0.0,
        "class_weight": None,
        "oob_score": False,
        "warm_start": False,
        "random_state": 42,
        "n_jobs": 1,
    }
    return RandomForestClassifier(**{**fixed, **settings})


def _woe_pipeline():
    woe = WoePreprocessor(numeric_predictors=PREDICTORS, eligible_predictors=PREDICTORS, n_bins=5)
    return Pipeline([("woe", woe), ("lr", _registered_logistic())])


def _xgboost_settings():
    return {
        "n_estimators": 50,
        "learning_rate": 0.05,
        "objective": "binary:logistic",
        "booster": "gbtree",
        "tree_method": "hist",
        "device": "cpu",
        "max_bin": 256,
        "reg_lambda": 1.0,
        "reg_alpha": 0.0,
        "gamma": 0.0,
        "missing": np.nan,
        "enable_categorical": False,
        "subsample": 1.0,
        "colsample_bytree": 1.0,
        "random_state": 42,
        "n_jobs": 1,
    }


def _lightgbm_settings():
    return {
        "n_estimators": 50,
        "learning_rate": 0.05,
        "objective": "binary",
        "boosting_type": "gbdt",
        "max_depth": -1,
        "reg_lambda": 0.0,
        "reg_alpha": 0.0,
        "min_child_weight": 1e-3,
        "min_split_gain": 0.0,
        "max_bin": 255,
        "use_missing": True,
        "zero_as_missing": False,
        "subsample_freq": 1,
        "subsample": 1.0,
        "colsample_bytree": 1.0,
        "deterministic": True,
        "force_col_wise": True,
        "random_state": 42,
        "n_jobs": 1,
        "verbosity": -1,
    }


def _difference_words(largest):
    """Return ``identical``, or the decimal exponent of the smallest power of ten covering ``largest`` in words."""
    if largest == 0.0:
        return "identical"
    exponent = math.ceil(math.log10(largest))
    # The parsed literal is the correctly rounded power of ten, so the boundary cases do not depend on pow.
    while float(f"1e{exponent - 1}") >= largest:
        exponent -= 1
    while float(f"1e{exponent}") < largest:
        exponent += 1
    if exponent < -20:
        words = "below minus twenty"
    elif exponent > 5:
        words = "above plus five"
    elif exponent == 0:
        words = "zero"
    else:
        words = ("minus " if exponent < 0 else "plus ") + NUMBER_WORDS[abs(exponent)]
    return f"largest difference exponent: {words}"


def _record(tmp_path_factory, name, label, largest):
    """Write one line in the fixed result form to a file in the pytest base folder and return its path."""
    path = tmp_path_factory.getbasetemp() / f"weights-against-duplicated-rows-{name}.txt"
    path.write_text(f"{label}: {_difference_words(largest)}\n", encoding="utf-8")
    return path


def _largest_duplicate_difference(make_model):
    """Fit with integer weights and on the rows repeated by those weights; return the largest prediction difference."""
    train, labels, valid = _fold()
    weights = np.random.default_rng(42).integers(1, 4, size=labels.size).astype(np.float64)
    repeats = weights.astype(int)
    weighted = fold_procedure.fit_weighted(make_model(), train, labels, weights)
    duplicated = make_model().fit(np.repeat(train, repeats, axis=0), np.repeat(labels, repeats))
    return float(np.max(np.abs(weighted.predict_proba(valid)[:, 1] - duplicated.predict_proba(valid)[:, 1])))


def _prediction_change(make_model, frame_input=False):
    """Return the largest change of the predictions when the class weights replace unit weights."""
    train, labels, valid = _fold()
    if frame_input:
        train, valid = _frame(train), _frame(valid)
    predictions = [
        fold_procedure.fit_weighted(make_model(), train, labels, weights).predict_proba(valid)[:, 1]
        for weights in (None, fold_procedure.class_weights(labels))
    ]
    return float(np.max(np.abs(predictions[0] - predictions[1])))


def test_class_weights_give_positives_a_quarter_of_the_negative_mass():
    labels = _labels(90, 10)
    weights = fold_procedure.class_weights(labels)
    assert (weights[labels == 0] == 1.0).all()
    assert (weights[labels == 1] == 90 / (4 * 10)).all()
    assert abs(weights[labels == 0].sum() - 4 * weights[labels == 1].sum()) <= 1e-12


def test_class_weights_come_from_the_training_labels_only():
    labels = _labels(300, 100)
    train = np.arange(320)
    changed = labels.copy()
    changed[320:] = 1 - changed[320:]
    weights = fold_procedure.class_weights(labels[train])
    np.testing.assert_array_equal(weights, fold_procedure.class_weights(changed[train]))
    n_positive = int(labels[train].sum())
    assert (weights[labels[train] == 1] == (train.size - n_positive) / (4 * n_positive)).all()


@pytest.mark.parametrize(
    "function", [fold_procedure.class_weights, fold_procedure.oversampled_rows, fold_procedure.undersampled_rows]
)
@pytest.mark.parametrize(
    "labels", [np.zeros(10, dtype=int), np.ones(10, dtype=int), np.array([0, 1, 2]), np.zeros((4, 2), dtype=int)]
)
def test_partition_without_both_classes_or_with_other_labels_raises(function, labels):
    with pytest.raises(ValueError):
        function(labels)


def test_oversampling_keeps_every_row_and_adds_positives_up_to_one_to_four():
    labels = _labels(90, 10)
    rows = fold_procedure.oversampled_rows(labels)
    positives = np.flatnonzero(labels == 1)
    # ceil(90 / 4) = 23 positives after oversampling, so 13 are added.
    assert rows.size == 100 + 13
    np.testing.assert_array_equal(rows[:100], np.arange(100))
    assert np.isin(rows[100:], positives).all()
    assert int(labels[rows].sum()) == 23
    np.testing.assert_array_equal(rows[100:], np.random.default_rng(42).choice(positives, size=13, replace=True))
    np.testing.assert_array_equal(fold_procedure.oversampled_rows(labels), rows)


def test_oversampling_adds_nothing_at_the_class_ratio_and_refuses_beyond_it():
    np.testing.assert_array_equal(fold_procedure.oversampled_rows(_labels(8, 2)), np.arange(10))
    with pytest.raises(ValueError):
        fold_procedure.oversampled_rows(_labels(8, 5))


def test_undersampling_keeps_every_positive_and_draws_four_negatives_per_positive():
    labels = _labels(90, 10)
    rows = fold_procedure.undersampled_rows(labels)
    positives, negatives = np.flatnonzero(labels == 1), np.flatnonzero(labels == 0)
    assert rows.size == 50
    assert (np.diff(rows) > 0).all()
    assert np.isin(positives, rows).all()
    assert int((labels[rows] == 0).sum()) == 40
    drawn = np.random.default_rng(42).choice(negatives, size=40, replace=False)
    np.testing.assert_array_equal(rows, np.sort(np.concatenate([positives, drawn])))
    np.testing.assert_array_equal(fold_procedure.undersampled_rows(labels), rows)


def test_undersampling_keeps_every_negative_when_fewer_than_four_per_positive():
    np.testing.assert_array_equal(fold_procedure.undersampled_rows(_labels(30, 10)), np.arange(40))


@pytest.mark.parametrize("mechanism", [OVERSAMPLING, UNDERSAMPLING])
def test_resampling_after_the_inner_split_draws_only_inner_fit_rows(mechanism):
    labels = _labels(340, 60)
    before = labels.copy()
    split = StratifiedShuffleSplit(n_splits=1, test_size=0.1, random_state=42)
    inner_fit, inner_valid = next(split.split(np.zeros((labels.size, 1)), labels))
    rows = inner_fit[fold_procedure.resampled_rows(labels[inner_fit], mechanism)]
    assert np.isin(rows, inner_fit).all()
    assert not np.isin(rows, inner_valid).any()
    refit = fold_procedure.resampled_rows(labels, mechanism)
    assert np.isin(refit, np.arange(labels.size)).all()
    assert np.isin(np.flatnonzero(labels == 1), refit).all()
    np.testing.assert_array_equal(labels, before)


def test_resampled_rows_follow_each_mechanism_and_refuse_another():
    labels = _labels(90, 10)
    np.testing.assert_array_equal(
        fold_procedure.resampled_rows(labels, OVERSAMPLING), fold_procedure.oversampled_rows(labels)
    )
    np.testing.assert_array_equal(
        fold_procedure.resampled_rows(labels, UNDERSAMPLING), fold_procedure.undersampled_rows(labels)
    )
    with pytest.raises(ValueError):
        fold_procedure.resampled_rows(labels, "smote")


def test_weighted_fit_sends_the_weights_to_the_last_pipeline_step_only(monkeypatch):
    received = {"woe": [], "lr": []}
    woe_fit, lr_fit = WoePreprocessor.fit, LogisticRegression.fit

    def woe_spy(self, X, y=None, **kwargs):
        received["woe"].append(sorted(kwargs))
        return woe_fit(self, X, y, **kwargs)

    def lr_spy(self, X, y, sample_weight=None, **kwargs):
        received["lr"].append(sample_weight)
        return lr_fit(self, X, y, sample_weight=sample_weight, **kwargs)

    monkeypatch.setattr(WoePreprocessor, "fit", woe_spy)
    monkeypatch.setattr(LogisticRegression, "fit", lr_spy)
    train, labels, _ = _fold()
    weights = fold_procedure.class_weights(labels)
    fold_procedure.fit_weighted(_woe_pipeline(), _frame(train), labels, weights)
    assert received["woe"] == [[]]
    assert len(received["lr"]) == 1
    np.testing.assert_array_equal(received["lr"][0], weights)


@pytest.mark.parametrize(
    "make_model, frame_input", [(_registered_logistic, False), (_woe_pipeline, True), (_forest, False)]
)
def test_weights_reach_the_fitted_step(make_model, frame_input):
    assert _prediction_change(make_model, frame_input) > 1e-6


def test_xgboost_weights_reach_the_fitted_step():
    from xgboost import XGBClassifier

    assert _prediction_change(lambda: XGBClassifier(**_xgboost_settings())) > 1e-6


def test_lightgbm_weights_reach_the_fitted_step():
    from lightgbm import LGBMClassifier

    assert _prediction_change(lambda: LGBMClassifier(**_lightgbm_settings())) > 1e-6


def test_logistic_regression_integer_weights_match_duplicated_rows(tmp_path_factory):
    largest = _largest_duplicate_difference(_registered_logistic)
    _record(tmp_path_factory, "logistic-regression", "logistic regression, integer weights against duplicated rows",
            largest)
    assert largest <= DUPLICATE_TOLERANCE


def test_xgboost_integer_weights_against_duplicated_rows_is_recorded(tmp_path_factory):
    from xgboost import XGBClassifier

    largest = _largest_duplicate_difference(lambda: XGBClassifier(**_xgboost_settings()))
    path = _record(tmp_path_factory, "xgboost", "xgboost, integer weights against duplicated rows", largest)
    assert path.read_text(encoding="utf-8").startswith("xgboost, integer weights against duplicated rows: ")


def test_lightgbm_integer_weights_against_duplicated_rows_is_recorded(tmp_path_factory):
    from lightgbm import LGBMClassifier

    largest = _largest_duplicate_difference(lambda: LGBMClassifier(**_lightgbm_settings()))
    path = _record(tmp_path_factory, "lightgbm", "lightgbm, integer weights against duplicated rows", largest)
    assert path.read_text(encoding="utf-8").startswith("lightgbm, integer weights against duplicated rows: ")


@pytest.mark.parametrize(
    "largest, words",
    [
        (0.0, "identical"),
        (1e-7, "largest difference exponent: minus seven"),
        (2e-7, "largest difference exponent: minus six"),
        (0.5, "largest difference exponent: zero"),
        (1.0, "largest difference exponent: zero"),
        (3.0, "largest difference exponent: plus one"),
        (1e-25, "largest difference exponent: below minus twenty"),
        (1e7, "largest difference exponent: above plus five"),
    ],
)
def test_difference_words_use_the_fixed_result_form(largest, words):
    assert _difference_words(largest) == words


def test_woe_tables_are_identical_with_and_without_weights():
    train, labels, _ = _fold()
    frame = _frame(train)
    unweighted = fold_procedure.fit_weighted(_woe_pipeline(), frame, labels)
    weighted = fold_procedure.fit_weighted(_woe_pipeline(), frame, labels, fold_procedure.class_weights(labels))
    first, second = unweighted.named_steps["woe"], weighted.named_steps["woe"]
    assert {name: entry["table"] for name, entry in first.bins_.items()} == {
        name: entry["table"] for name, entry in second.bins_.items()
    }
    assert first.selection_ == second.selection_
    assert not np.allclose(unweighted.named_steps["lr"].coef_, weighted.named_steps["lr"].coef_)


def test_random_forest_draws_weighted_bootstrap_samples_of_the_registered_size():
    train, labels, _ = _fold()
    weights = fold_procedure.class_weights(labels)
    forest = fold_procedure.fit_weighted(_forest(n_estimators=10, max_samples=0.5), train, labels, weights)
    size = int(0.5 * weights.sum())
    probabilities = weights / np.sum(weights)
    for tree, drawn in zip(forest.estimators_, forest.estimators_samples_):
        assert drawn.size == size
        expected = np.random.RandomState(tree.random_state).choice(labels.size, size, replace=True, p=probabilities)
        np.testing.assert_array_equal(drawn, expected)
    unweighted = _forest(n_estimators=10, max_samples=0.5).fit(train, labels)
    assert all(drawn.size == int(0.5 * labels.size) for drawn in unweighted.estimators_samples_)
    zero_weights = weights.copy()
    zero_weights[:50] = 0.0
    sparse = fold_procedure.fit_weighted(_forest(n_estimators=10, max_samples=0.5), train, labels, zero_weights)
    assert not any(np.isin(np.arange(50), drawn).any() for drawn in sparse.estimators_samples_)


F1_TRAIN_ROWS = 600
F1_VALID_ROWS = 200
F1_N_MAX = 1000
# Below the patience, so that no stop condition can hold before the last round.
SHORT_N_MAX = 50
# Every validation value lies at or above this offset; no fold-train value does.
VALIDATION_OFFSET = 1000.0
WEIGHTINGS = [None, CLASS_WEIGHTING, OVERSAMPLING, UNDERSAMPLING]
FOLD_KEYS = {
    "status", "scope", "n_run", "n_best", "stop_records", "evaluated_metrics", "inner_fit_rows", "inner_valid_rows",
    "inner_rows_supplied", "refit_rows_supplied", "model", "oof",
}


def _booster_fold():
    """Return fold-train rows whose labels one threshold separates, and validation rows far from all of them."""
    rng = np.random.default_rng(42)
    train = rng.normal(size=(F1_TRAIN_ROWS, len(PREDICTORS)))
    labels = (train[:, 0] > 1.0).astype(int)
    return train, labels, rng.normal(size=(F1_VALID_ROWS, len(PREDICTORS))) + VALIDATION_OFFSET


def _fit_booster(library, **settings):
    train, labels, valid = _booster_fold()
    settings.setdefault("n_max", F1_N_MAX)
    return fold_procedure.fit_booster_fold(library, train, labels, valid, context="configuration", **settings)


def _spy_fits(monkeypatch, owner):
    calls = []
    fit = owner.fit

    def wrapper(self, X, y, *args, **kwargs):
        calls.append({"model": self, "X": np.array(X, copy=True), "y": np.array(y, copy=True), "kwargs": kwargs})
        return fit(self, X, y, *args, **kwargs)

    monkeypatch.setattr(owner, "fit", wrapper)
    return calls


def _recomputed_stop(scores, patience=PATIENCE):
    """Return the stop iteration of a maximised curve under strict improvement and ``patience``, or None."""
    best, best_at = scores[0], 0
    for iteration, score in enumerate(scores[1:], 1):
        if score > best:
            best, best_at = score, iteration
        elif iteration - best_at >= patience:
            return iteration
    return None


def _confirmation(**changes):
    inputs = {
        "library": XGBOOST,
        "records": [{"iteration": 130, "best_iteration": 30, "metric": "auc", "data": "validation_0"}],
        "n_run": 131,
        "n_best": 31,
        "evaluated_metrics": ["auc"],
        "stop_callbacks": [(True, PATIENCE)],
        "early_stopping_parameters": [],
        "n_max": 1000,
    }
    inputs.update(changes)
    return fold_procedure.confirm_stop(inputs.pop("library"), inputs.pop("records"), **inputs)


def _assert_split_isolation(fold, calls):
    train, _, _ = _booster_fold()
    fit_rows, valid_rows = fold["inner_fit_rows"], fold["inner_valid_rows"]
    assert len(calls) == 2
    assert not np.isin(fit_rows, valid_rows).any()
    np.testing.assert_array_equal(np.sort(np.concatenate([fit_rows, valid_rows])), np.arange(F1_TRAIN_ROWS))
    np.testing.assert_array_equal(calls[0]["X"], train[fit_rows])
    (evaluation_rows, _), = calls[0]["kwargs"]["eval_set"]
    np.testing.assert_array_equal(evaluation_rows, train[valid_rows])
    assert "eval_set" not in calls[1]["kwargs"]
    assert not any((call["X"] >= VALIDATION_OFFSET / 2).any() for call in calls)


def _assert_refit_data(fold, calls, weighting):
    train, labels, _ = _booster_fold()
    fit_rows = fold["inner_fit_rows"]
    assert fold["status"] == CONFIRMED and len(calls) == 2
    if weighting in (OVERSAMPLING, UNDERSAMPLING):
        inner_rows = fit_rows[fold_procedure.resampled_rows(labels[fit_rows], weighting)]
        refit_rows = fold_procedure.resampled_rows(labels, weighting)
    else:
        inner_rows, refit_rows = fit_rows, np.arange(F1_TRAIN_ROWS)
    np.testing.assert_array_equal(calls[0]["X"], train[inner_rows])
    np.testing.assert_array_equal(calls[1]["X"], train[refit_rows])
    np.testing.assert_array_equal(calls[1]["y"], labels[refit_rows])
    assert (fold["inner_rows_supplied"], fold["refit_rows_supplied"]) == (inner_rows.size, refit_rows.size)
    if weighting == CLASS_WEIGHTING:
        weights = fold_procedure.class_weights(labels)
        np.testing.assert_array_equal(calls[0]["kwargs"]["sample_weight"], weights[fit_rows])
        np.testing.assert_array_equal(calls[1]["kwargs"]["sample_weight"], weights)
    else:
        assert calls[0]["kwargs"]["sample_weight"] is None and calls[1]["kwargs"]["sample_weight"] is None


def _assert_no_stopping_score(fold):
    assert set(fold) == FOLD_KEYS
    for record in fold["stop_records"]:
        assert set(record) == {"iteration", "best_iteration", "metric", "data"}
        assert all(isinstance(value, (int, str)) and not isinstance(value, bool) for value in record.values())
    assert all(isinstance(name, str) for name in fold["evaluated_metrics"])
    for key in ("status", "scope", "n_run", "n_best", "inner_rows_supplied", "refit_rows_supplied"):
        assert fold[key] is None or isinstance(fold[key], (int, str))


def test_logistic_regression_has_the_registered_settings():
    params = fold_procedure.logistic_regression().get_params()
    assert (params["l1_ratio"], params["solver"], params["max_iter"], params["tol"]) == (0.0, "lbfgs", 2000, 1e-4)
    assert params["fit_intercept"] is True and params["class_weight"] is None
    assert params["C"] == LogisticRegression().get_params()["C"]
    assert fold_procedure.logistic_regression({"C": 0.25}).get_params()["C"] == 0.25
    with pytest.raises(ValueError):
        fold_procedure.logistic_regression({"penalty": "l1"})


def test_registered_logistic_regression_fits_the_l_two_penalty():
    train, labels, _ = _fold()
    registered = fold_procedure.logistic_regression({"C": 0.1}).fit(train, labels)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", FutureWarning)
        explicit = LogisticRegression(penalty="l2", C=0.1, solver="lbfgs", max_iter=2000, tol=1e-4).fit(train, labels)
    np.testing.assert_allclose(registered.coef_, explicit.coef_, rtol=0, atol=1e-12)
    np.testing.assert_allclose(registered.intercept_, explicit.intercept_, rtol=0, atol=1e-12)


def test_woe_logistic_regression_has_the_baseline_and_the_tuned_settings():
    baseline = fold_procedure.woe_logistic_regression(PREDICTORS, [], PREDICTORS)
    assert [name for name, _ in baseline.steps] == ["woe", "lr"]
    woe, lr = baseline.named_steps["woe"], baseline.named_steps["lr"]
    assert (woe.n_bins, woe.top_k, lr.C, lr.l1_ratio) == (10, "all", 1.0, 0.0)
    tuned = fold_procedure.woe_logistic_regression(
        PREDICTORS, [], PREDICTORS, {"C": 0.5, "woe_bins": 20, "woe_top_k": 50}
    )
    assert (tuned.named_steps["woe"].n_bins, tuned.named_steps["woe"].top_k, tuned.named_steps["lr"].C) == (20, 50, 0.5)
    with pytest.raises(ValueError):
        fold_procedure.woe_logistic_regression(PREDICTORS, [], PREDICTORS, {"alpha": 2.0})


def test_random_forest_has_the_registered_settings():
    params = fold_procedure.random_forest().get_params()
    fixed = {
        "bootstrap": True, "n_estimators": 500, "criterion": "gini", "max_depth": None, "min_samples_split": 2,
        "min_weight_fraction_leaf": 0.0, "max_leaf_nodes": None, "ccp_alpha": 0.0, "class_weight": None,
        "oob_score": False, "warm_start": False, "random_state": 42, "n_jobs": 8,
    }
    assert {name: params[name] for name in fixed} == fixed
    defaults = RandomForestClassifier().get_params()
    assert all(params[name] == defaults[name] for name in ("max_features", "min_samples_leaf", "max_samples"))
    tuned = fold_procedure.random_forest(
        {"max_features": 0.1, "min_samples_leaf_share": 1e-3, "max_samples": 0.5}
    ).get_params()
    assert (tuned["max_features"], tuned["min_samples_leaf"], tuned["max_samples"]) == (0.1, 1e-3, 0.5)


def test_inner_split_is_one_stratified_tenth_of_the_fold_train():
    labels = _labels(340, 60)
    fit_rows, valid_rows = fold_procedure.inner_split(labels)
    assert (fit_rows.size, valid_rows.size, int(labels[valid_rows].sum())) == (360, 40, 6)
    assert not np.isin(fit_rows, valid_rows).any()
    np.testing.assert_array_equal(np.sort(np.concatenate([fit_rows, valid_rows])), np.arange(400))
    assert (np.diff(fit_rows) > 0).all() and (np.diff(valid_rows) > 0).all()
    split = StratifiedShuffleSplit(n_splits=1, test_size=0.1, random_state=42)
    expected_fit, expected_valid = next(split.split(np.zeros((400, 1)), labels))
    np.testing.assert_array_equal(fit_rows, np.sort(expected_fit))
    np.testing.assert_array_equal(valid_rows, np.sort(expected_valid))


def test_fit_once_fits_the_whole_fold_train_and_predicts_the_validation_rows(monkeypatch):
    received = []
    lr_fit = LogisticRegression.fit

    def spy(self, X, y, sample_weight=None, **kwargs):
        received.append((len(X), sample_weight))
        return lr_fit(self, X, y, sample_weight=sample_weight, **kwargs)

    monkeypatch.setattr(LogisticRegression, "fit", spy)
    train, labels, valid = _fold()
    model, predictions = fold_procedure.fit_once(
        fold_procedure.logistic_regression(), train, labels, valid, class_weighting=True
    )
    assert len(received) == 1 and received[0][0] == TRAIN_ROWS
    np.testing.assert_array_equal(received[0][1], fold_procedure.class_weights(labels))
    np.testing.assert_array_equal(predictions, model.predict_proba(valid)[:, 1])


def test_logistic_regression_and_woe_binning_take_no_random_draws():
    train, labels, valid = _fold()
    results = []
    for seed in (1, 2):
        np.random.seed(seed)
        random.seed(seed)
        lr = fold_procedure.logistic_regression().fit(train, labels)
        woe = fold_procedure.woe_logistic_regression(PREDICTORS, [], PREDICTORS).fit(_frame(train), labels)
        edges = [discretizer.bin_edges_[0].tolist() for discretizer in woe.named_steps["woe"].discretizers_.values()]
        results.append((lr.predict_proba(valid)[:, 1], woe.predict_proba(_frame(valid))[:, 1], edges))
    np.testing.assert_array_equal(results[0][0], results[1][0])
    np.testing.assert_array_equal(results[0][1], results[1][1])
    assert results[0][2] == results[1][2]


def test_random_forest_fits_are_repeatable():
    train, labels, valid = _fold()
    first, second = (
        fold_procedure.random_forest({"max_samples": 0.5}).fit(train, labels).predict_proba(valid)[:, 1]
        for _ in range(2)
    )
    np.testing.assert_array_equal(first, second)


@pytest.mark.parametrize(
    "changes, expected",
    [
        ({}, CONFIRMED),
        ({"n_run": 132}, INCONSISTENT),
        ({"n_best": 32}, INCONSISTENT),
        ({"records": [{"iteration": 140, "best_iteration": 30, "metric": "auc", "data": "validation_0"}],
          "n_run": 141}, INCONSISTENT),
        ({"records": [{"iteration": 130, "best_iteration": 30, "metric": "auc", "data": "validation_0"}] * 2},
         INCONSISTENT),
        ({"stop_callbacks": [(True, PATIENCE), (True, PATIENCE)]}, INCONSISTENT),
        ({"stop_callbacks": [(False, PATIENCE)]}, INCONSISTENT),
        ({"stop_callbacks": [(True, PATIENCE // 2)]}, INCONSISTENT),
        ({"early_stopping_parameters": ["early_stopping_rounds"]}, INCONSISTENT),
        ({"records": [], "n_run": 500}, INCONSISTENT),
        ({"records": [], "n_run": 1000}, NOT_CONFIRMED),
        ({"records": [{"iteration": 130, "best_iteration": 30, "metric": "logloss", "data": "validation_0"}]},
         INCONSISTENT),
        ({"records": [{"iteration": 130, "best_iteration": 30, "metric": "auc", "data": "validation_1"}]},
         INCONSISTENT),
        ({"evaluated_metrics": ["binary_logloss", "auc"]}, INCONSISTENT),
        ({"records": [{"iteration": 1000, "best_iteration": 900, "metric": "auc", "data": "validation_0"}],
          "n_run": 1001, "n_best": 901}, INCONSISTENT),
        ({"records": [{"iteration": 999, "best_iteration": 899, "metric": "auc", "data": "validation_0"}],
          "n_run": 1000, "n_best": 900}, CONFIRMED),
        ({"library": LIGHTGBM,
          "records": [{"iteration": 999, "best_iteration": 899, "metric": "auc", "data": "inner_valid"}],
          "n_run": 1000, "n_best": 900}, NOT_CONFIRMED),
        ({"library": LIGHTGBM,
          "records": [{"iteration": 130, "best_iteration": 30, "metric": "auc", "data": "inner_valid"}]}, CONFIRMED),
    ],
)
def test_stop_confirmation_accepts_only_a_consistent_stop_record(changes, expected):
    assert _confirmation(**changes) == expected


def test_refit_with_other_rounds_than_the_confirmed_count_is_rejected():
    assert fold_procedure.check_refit_rounds(RandomForestClassifier(n_estimators=7), 7)
    assert not fold_procedure.check_refit_rounds(RandomForestClassifier(n_estimators=8), 7)


def test_unconfirmed_scope_names_every_kind_of_run_and_other_inputs_are_refused():
    assert set(UNCONFIRMED_SCOPE) == {"timing", "trial", "configuration", "scoring", "final_refit"}
    train, labels, valid = _booster_fold()
    with pytest.raises(ValueError):
        fold_procedure.fit_booster_fold(XGBOOST, train, labels, valid, context="other")
    with pytest.raises(ValueError):
        fold_procedure.fit_booster_fold("catboost", train, labels, valid, context="configuration")


def test_xgboost_has_the_registered_settings():
    from xgboost import XGBClassifier

    params = fold_procedure.xgboost_classifier().get_params()
    fixed = {
        "learning_rate": 0.05, "n_estimators": 5000, "eval_metric": "auc", "objective": "binary:logistic",
        "booster": "gbtree", "tree_method": "hist", "device": "cpu", "max_bin": 256, "reg_lambda": 1.0,
        "reg_alpha": 0.0, "gamma": 0.0, "enable_categorical": False, "random_state": 42, "n_jobs": 8,
    }
    assert {name: params[name] for name in fixed} == fixed
    assert np.isnan(params["missing"]) and params["early_stopping_rounds"] is None
    defaults = XGBClassifier().get_params()
    assert fold_procedure.xgboost_classifier(baseline=True).get_params()["learning_rate"] == defaults["learning_rate"]
    tuned_names = ("max_depth", "min_child_weight", "subsample", "colsample_bytree")
    assert all(params[name] == defaults[name] for name in tuned_names)
    tuned = fold_procedure.xgboost_classifier(
        {"max_depth": 4, "min_child_weight": 2.0, "subsample": 0.8, "colsample_bytree": 0.5}
    ).get_params()
    assert (tuned["max_depth"], tuned["min_child_weight"], tuned["subsample"], tuned["colsample_bytree"]) == (
        4, 2.0, 0.8, 0.5,
    )


def test_xgboost_early_stop_is_confirmed_and_the_refit_uses_its_rounds(monkeypatch):
    from xgboost import XGBClassifier

    calls = _spy_fits(monkeypatch, XGBClassifier)
    fold = _fit_booster(XGBOOST)
    _, _, valid = _booster_fold()
    assert len(calls) == 2
    inner, refit = calls[0]["model"], calls[1]["model"]
    assert fold["status"] == CONFIRMED and fold["scope"] is None and len(fold["stop_records"]) == 1
    assert fold["n_best"] == inner.best_iteration + 1 == fold["stop_records"][0]["best_iteration"] + 1
    assert fold["n_run"] - fold["n_best"] == PATIENCE
    assert fold["model"] is refit and refit.get_params()["n_estimators"] == fold["n_best"]
    assert refit.get_booster().num_boosted_rounds() == fold["n_best"]
    np.testing.assert_array_equal(fold["oof"], refit.predict_proba(valid)[:, 1])


def test_xgboost_inner_split_keeps_the_validation_fold_out_of_every_fit(monkeypatch):
    from xgboost import XGBClassifier

    calls = _spy_fits(monkeypatch, XGBClassifier)
    _assert_split_isolation(_fit_booster(XGBOOST), calls)


@pytest.mark.parametrize("weighting", WEIGHTINGS)
def test_xgboost_refit_uses_the_whole_fold_train_by_the_weighting_rule(monkeypatch, weighting):
    from xgboost import XGBClassifier

    calls = _spy_fits(monkeypatch, XGBClassifier)
    _assert_refit_data(_fit_booster(XGBOOST, weighting=weighting), calls, weighting)


def test_xgboost_without_a_stop_reaches_n_max_and_is_not_refit(monkeypatch):
    from xgboost import XGBClassifier

    calls = _spy_fits(monkeypatch, XGBClassifier)
    fold = _fit_booster(XGBOOST, n_max=SHORT_N_MAX)
    assert fold["status"] == NOT_CONFIRMED and fold["stop_records"] == [] and fold["n_run"] == SHORT_N_MAX
    assert fold["model"] is None and fold["oof"] is None and len(calls) == 1
    assert fold["scope"] == UNCONFIRMED_SCOPE["configuration"]


def test_xgboost_stop_on_the_last_round_is_confirmed():
    last = _fit_booster(XGBOOST)["stop_records"][0]["iteration"] + 1
    fold = _fit_booster(XGBOOST, n_max=last)
    assert fold["stop_records"][0]["iteration"] == last - 1
    assert fold["status"] == CONFIRMED and fold["n_run"] == last


def test_xgboost_stopping_score_never_leaves_the_fold_procedure():
    fold = _fit_booster(XGBOOST)
    _assert_no_stopping_score(fold)
    assert fold["model"].get_booster().attr("best_score") is None
    assert not getattr(fold["model"], "evals_result_", None)


def test_xgboost_stop_follows_the_auc_curve_alone(monkeypatch):
    from xgboost import XGBClassifier

    calls = _spy_fits(monkeypatch, XGBClassifier)
    fold = _fit_booster(XGBOOST)
    record = fold["stop_records"][0]
    assert fold["evaluated_metrics"] == ["auc"]
    assert (record["metric"], record["data"]) == ("auc", "validation_0")
    assert record["iteration"] == _recomputed_stop(calls[0]["model"].evals_result()["validation_0"]["auc"])


def test_xgboost_fold_procedure_is_repeatable():
    first, second = _fit_booster(XGBOOST), _fit_booster(XGBOOST)
    assert (first["n_best"], first["stop_records"]) == (second["n_best"], second["stop_records"])
    np.testing.assert_array_equal(first["oof"], second["oof"])


def test_lightgbm_has_the_registered_settings():
    from lightgbm import LGBMClassifier

    params = fold_procedure.lightgbm_classifier().get_params()
    fixed = {
        "subsample_freq": 1, "learning_rate": 0.05, "n_estimators": 5000, "metric": "auc", "objective": "binary",
        "boosting_type": "gbdt", "max_depth": -1, "reg_lambda": 0.0, "reg_alpha": 0.0, "min_child_weight": 1e-3,
        "min_split_gain": 0.0, "max_bin": 255, "use_missing": True, "zero_as_missing": False, "random_state": 42,
        "n_jobs": 8, "deterministic": True, "force_col_wise": True, "verbosity": -1,
    }
    assert {name: params[name] for name in fixed} == fixed
    assert all(params.get(name) is None for name in fold_procedure.EARLY_STOPPING_PARAMETERS)
    defaults = LGBMClassifier().get_params()
    assert fold_procedure.lightgbm_classifier(baseline=True).get_params()["learning_rate"] == defaults["learning_rate"]
    tuned_names = ("num_leaves", "min_child_samples", "colsample_bytree", "subsample")
    assert all(params[name] == defaults[name] for name in tuned_names)
    tuned = fold_procedure.lightgbm_classifier(
        {"num_leaves": 63, "min_child_samples_share": 0.01, "colsample_bytree": 0.5, "subsample": 0.8}, n_fit_rows=540
    ).get_params()
    assert (tuned["num_leaves"], tuned["min_child_samples"], tuned["colsample_bytree"], tuned["subsample"]) == (
        63, 6, 0.5, 0.8,
    )
    with pytest.raises(ValueError):
        fold_procedure.lightgbm_classifier({"min_child_samples_share": 0.01})


def test_lightgbm_leaf_share_is_converted_for_each_fit(monkeypatch):
    from lightgbm import LGBMClassifier

    calls = _spy_fits(monkeypatch, LGBMClassifier)
    fold = _fit_booster(LIGHTGBM, params={"min_child_samples_share": 0.01}, weighting=OVERSAMPLING)
    assert fold["status"] == CONFIRMED and len(calls) == 2
    assert calls[0]["model"].get_params()["min_child_samples"] == math.ceil(0.01 * fold["inner_rows_supplied"])
    assert calls[1]["model"].get_params()["min_child_samples"] == math.ceil(0.01 * fold["refit_rows_supplied"])


def test_lightgbm_early_stop_is_confirmed_and_the_refit_uses_its_rounds(monkeypatch):
    from lightgbm import LGBMClassifier

    calls = _spy_fits(monkeypatch, LGBMClassifier)
    fold = _fit_booster(LIGHTGBM)
    _, _, valid = _booster_fold()
    assert len(calls) == 2
    inner, refit = calls[0]["model"], calls[1]["model"]
    assert fold["status"] == CONFIRMED and fold["scope"] is None and len(fold["stop_records"]) == 1
    assert fold["n_best"] == inner.best_iteration_ == fold["stop_records"][0]["best_iteration"] + 1
    assert fold["n_run"] - fold["n_best"] == PATIENCE
    assert fold["model"] is refit and refit.get_params()["n_estimators"] == fold["n_best"]
    assert refit.booster_.current_iteration() == fold["n_best"]
    np.testing.assert_array_equal(fold["oof"], refit.predict_proba(valid)[:, 1])


def test_lightgbm_inner_split_keeps_the_validation_fold_out_of_every_fit(monkeypatch):
    from lightgbm import LGBMClassifier

    calls = _spy_fits(monkeypatch, LGBMClassifier)
    _assert_split_isolation(_fit_booster(LIGHTGBM), calls)


@pytest.mark.parametrize("weighting", WEIGHTINGS)
def test_lightgbm_refit_uses_the_whole_fold_train_by_the_weighting_rule(monkeypatch, weighting):
    from lightgbm import LGBMClassifier

    calls = _spy_fits(monkeypatch, LGBMClassifier)
    _assert_refit_data(_fit_booster(LIGHTGBM, weighting=weighting), calls, weighting)


def test_lightgbm_without_a_stop_reaches_n_max_and_is_not_refit(monkeypatch):
    from lightgbm import LGBMClassifier

    calls = _spy_fits(monkeypatch, LGBMClassifier)
    fold = _fit_booster(LIGHTGBM, n_max=SHORT_N_MAX)
    assert fold["status"] == NOT_CONFIRMED and fold["n_run"] == SHORT_N_MAX
    # LightGBM's raise on its last iteration is recorded and never confirms a stop.
    assert [record["iteration"] for record in fold["stop_records"]] == [SHORT_N_MAX - 1]
    assert fold["model"] is None and fold["oof"] is None and len(calls) == 1
    assert fold["scope"] == UNCONFIRMED_SCOPE["configuration"]


def test_lightgbm_stop_on_the_last_round_is_not_confirmed():
    last = _fit_booster(LIGHTGBM)["stop_records"][0]["iteration"] + 1
    fold = _fit_booster(LIGHTGBM, n_max=last)
    assert fold["stop_records"][0]["iteration"] == last - 1
    assert fold["status"] == NOT_CONFIRMED and fold["model"] is None


def test_lightgbm_stopping_score_never_leaves_the_fold_procedure():
    fold = _fit_booster(LIGHTGBM)
    _assert_no_stopping_score(fold)
    assert not fold["model"].evals_result_ and not fold["model"].best_score_


def test_lightgbm_stop_follows_the_auc_curve_alone(monkeypatch):
    from lightgbm import LGBMClassifier

    calls = _spy_fits(monkeypatch, LGBMClassifier)
    fold = _fit_booster(LIGHTGBM)
    record = fold["stop_records"][0]
    assert fold["evaluated_metrics"] == ["auc"]
    assert (record["metric"], record["data"]) == ("auc", "inner_valid")
    assert record["iteration"] == _recomputed_stop(calls[0]["model"].evals_result_["inner_valid"]["auc"])


def test_lightgbm_with_auc_only_as_an_evaluation_metric_is_rejected():
    from lightgbm import LGBMClassifier

    train, labels, _ = _booster_fold()
    settings = fold_procedure.lightgbm_classifier(n_estimators=SHORT_N_MAX).get_params()
    settings.pop("metric")
    model = LGBMClassifier(**settings).fit(
        train[:500], labels[:500], eval_set=[(train[500:], labels[500:])], eval_names=["inner_valid"],
        eval_metric="auc", categorical_feature=[],
    )
    evaluated = list(model.evals_result_["inner_valid"])
    assert "binary_logloss" in evaluated
    records = [{"iteration": 130, "best_iteration": 30, "metric": "auc", "data": "inner_valid"}]
    assert _confirmation(library=LIGHTGBM, records=records, evaluated_metrics=evaluated) == INCONSISTENT


def test_lightgbm_fold_procedure_is_repeatable():
    first, second = _fit_booster(LIGHTGBM), _fit_booster(LIGHTGBM)
    assert (first["n_best"], first["stop_records"]) == (second["n_best"], second["stop_records"])
    np.testing.assert_array_equal(first["oof"], second["oof"])
