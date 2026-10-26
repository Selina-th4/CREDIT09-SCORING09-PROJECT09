"""Synthetic tests of the class weights, the resampling of training rows and the weighted fits."""

import math
import sys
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
from src.models.fold_procedure import OVERSAMPLING, UNDERSAMPLING  # noqa: E402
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
