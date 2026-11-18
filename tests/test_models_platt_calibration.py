import numpy as np
import pandas as pd
import pytest
from sklearn.ensemble import RandomForestClassifier

from src.models import artifacts
from src.models import platt_calibration as pc


def _sigmoid(z):
    return 1 / (1 + np.exp(-z))


def _frame(a, b, n=20000, seed=3, kind=artifacts.MARGIN_AND_PROBABILITY):
    rng = np.random.default_rng(seed)
    s = rng.normal(0.0, 1.5, n)
    y = (rng.random(n) < _sigmoid(a * s + b)).astype(np.int64)
    return pd.DataFrame({
        "fold": np.arange(n) % 5,
        "row_position": np.arange(n),
        "label": y,
        "output_kind": kind,
        "margin": s if kind == artifacts.MARGIN_AND_PROBABILITY else np.nan,
        "probability": _sigmoid(s),
    })


def _newton(s, y, steps=50):
    # Independent unpenalised logistic fit of y on (1, s).
    X = np.column_stack([np.ones_like(s), s])
    w = np.zeros(2)
    for _ in range(steps):
        q = _sigmoid(X @ w)
        w = w + np.linalg.solve(X.T @ (X * (q * (1 - q))[:, None]), X.T @ (y - q))
    return w[1], w[0]


def test_fit_recovers_a_known_slope_and_intercept():
    frame = _frame(1.3, -0.4)
    fit = pc.final_fit(frame)
    assert fit.converged and fit.reasons == []
    assert fit.a == pytest.approx(1.3, abs=0.1) and fit.b == pytest.approx(-0.4, abs=0.1)


def test_fit_agrees_with_an_independent_newton_fit():
    frame = _frame(0.8, 0.3, n=300, seed=8)
    fit = pc.fit_platt(frame["margin"].to_numpy(), frame["label"].to_numpy())
    a, b = _newton(frame["margin"].to_numpy(), frame["label"].to_numpy().astype(float))
    assert fit.a == pytest.approx(a, abs=1e-4) and fit.b == pytest.approx(b, abs=1e-4)


def test_apply_gives_the_logistic_of_the_affine_score():
    fit = pc.PlattFit(a=2.0, b=-1.0, converged=True)
    assert pc.apply_platt(fit, np.array([0.0, 0.5, 1.0])) == pytest.approx(_sigmoid(np.array([-1.0, 0.0, 1.0])))


def test_a_negative_slope_is_not_selectable():
    fit = pc.final_fit(_frame(-2.0, 0.0, n=3000))
    assert fit.a < 0 and pc.SLOPE_NOT_POSITIVE in fit.reasons


def test_a_fit_that_stops_before_converging_is_not_selectable():
    frame = _frame(1.0, 0.0, n=3000)
    settings = {**pc.PLATT_FIT, "max_iter": 1}
    fit = pc.final_fit(frame, settings=settings)
    assert not fit.converged and pc.NOT_CONVERGED in fit.reasons


def test_forest_scores_are_the_clipped_logit_of_the_probability():
    frame = _frame(1.0, 0.0, n=10, kind=artifacts.PROBABILITY_ONLY)
    frame.loc[0, "probability"] = 0.0
    frame.loc[1, "probability"] = 1.0
    eps = pc.rf_epsilon(500)
    assert eps == pytest.approx(0.001)
    s = pc.platt_scores(frame, eps)
    assert s[0] == pytest.approx(np.log(eps / (1 - eps)))
    assert s[1] == pytest.approx(np.log((1 - eps) / eps))
    q = frame["probability"].to_numpy()[2:]
    assert s[2:] == pytest.approx(np.log(q / (1 - q)))
    with pytest.raises(ValueError):
        pc.platt_scores(frame)


def test_scores_refuse_mixed_kinds_and_missing_values():
    frame = _frame(1.0, 0.0, n=10)
    mixed = frame.copy()
    mixed.loc[0, "output_kind"] = artifacts.PROBABILITY_ONLY
    with pytest.raises(ValueError):
        pc.platt_scores(mixed, 0.001)
    missing = frame.copy()
    missing.loc[3, "margin"] = np.nan
    with pytest.raises(ValueError):
        pc.platt_scores(missing)


def test_only_out_of_fold_columns_reach_the_calibrator():
    frame = _frame(1.0, 0.0, n=50)
    with pytest.raises(ValueError):
        pc.platt_scores(frame.assign(SK_ID_CURR=np.arange(50)))
    with pytest.raises(ValueError):
        pc.cross_fit(frame.assign(extra=1.0))
    with pytest.raises(ValueError):
        pc.final_fit(frame.drop(columns=["output_kind"]))
    assert list(pc.checked_frame(frame).columns) == list(pc.READ_COLUMNS)


def test_cross_fitting_fits_each_fold_on_the_other_four_only():
    frame = _frame(1.0, 0.0, n=5000)
    # The score encodes its fold, so the spy can see which folds each fit received.
    frame["margin"] = frame["fold"] * 100.0 + frame["margin"]
    received = []

    def spy(s, y, settings):
        received.append(np.unique(np.floor((s + 50.0) / 100.0)).astype(int).tolist())
        return pc.fit_platt(s, y, settings)

    result = pc.cross_fit(frame, fitter=spy)
    assert received == [[f for f in range(5) if f != k] for k in range(5)]
    assert set(result["fits"]) == set(artifacts.FOLDS)
    for k, fit in result["fits"].items():
        rows = (frame["fold"] == k).to_numpy()
        assert result["calibrated"][rows] == pytest.approx(pc.apply_platt(fit, frame["margin"].to_numpy()[rows]))


def test_the_final_fit_receives_every_row_once():
    frame = _frame(1.0, 0.0, n=2000)
    sizes = []

    def spy(s, y, settings):
        sizes.append(s.size)
        return pc.fit_platt(s, y, settings)

    pc.final_fit(frame, fitter=spy)
    assert sizes == [2000]


def test_cross_fitting_needs_every_outer_fold():
    frame = _frame(1.0, 0.0, n=500)
    with pytest.raises(ValueError):
        pc.cross_fit(frame[frame["fold"] != 4])


def test_entry_reasons_collect_every_fit_once():
    good = pc.PlattFit(1.0, 0.0, True)
    bad = pc.PlattFit(-1.0, 0.0, False)
    assert pc.entry_reasons([good, good]) == []
    assert pc.entry_reasons([good, bad, bad]) == [pc.SLOPE_NOT_POSITIVE, pc.NOT_CONVERGED]


@pytest.mark.parametrize("class_weight", [None, {0: 1.0, 1: 3.0}])
def test_forest_probability_is_the_mean_of_its_trees(class_weight):
    rng = np.random.default_rng(2)
    X = rng.normal(size=(400, 4))
    y = (X[:, 0] + rng.normal(size=400) > 0).astype(np.int64)
    forest = RandomForestClassifier(n_estimators=7, max_depth=3, random_state=0, class_weight=class_weight).fit(X, y)
    trees = np.mean([tree.predict_proba(X)[:, 1] for tree in forest.estimators_], axis=0)
    assert forest.predict_proba(X)[:, 1] == pytest.approx(trees, abs=1e-12)


def test_rf_epsilon_refuses_a_bad_tree_count():
    for value in (0, -1, 2.5, True):
        with pytest.raises(ValueError):
            pc.rf_epsilon(value)
