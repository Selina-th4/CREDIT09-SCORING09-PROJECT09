import math
from statistics import NormalDist

import numpy as np
import pytest

from src.models import evaluation_metrics as em
from src.models import inference

# Defaults score 0.9, 0.8, 0.4; non-defaults 0.6, 0.4, 0.1.
Y = np.array([1, 1, 1, 0, 0, 0])
P = np.array([0.9, 0.8, 0.4, 0.6, 0.4, 0.1])


def _pair_loop(y, p):
    # Independent O(m * n) placement values.
    positives, negatives = p[y == 1], p[y == 0]
    psi = (positives[:, None] > negatives[None, :]) + 0.5 * (positives[:, None] == negatives[None, :])
    v10, v01 = psi.mean(axis=1), psi.mean(axis=0)
    return psi.mean(), np.var(v10, ddof=1) / positives.size + np.var(v01, ddof=1) / negatives.size


def test_delong_on_the_hand_example():
    # V10 = (1, 1, 1/2), V01 = (2/3, 5/6, 1): variance (1/12) / 3 + (1/36) / 3 = 1/27.
    result = inference.delong(Y, P)
    assert result["auc"] == pytest.approx(5 / 6, abs=1e-15)
    assert result["variance"] == pytest.approx(1 / 27, abs=1e-15)


def test_delong_against_a_pair_loop_with_ties():
    rng = np.random.default_rng(4)
    y = (rng.random(600) < 0.3).astype(np.int64)
    p = np.round(np.clip(rng.normal(0.4 + 0.15 * y, 0.2), 0, 1), 2)
    auc, variance = _pair_loop(y, p)
    result = inference.delong(y, p)
    assert result["auc"] == pytest.approx(auc, abs=1e-12)
    assert result["auc"] == pytest.approx(em.auc(y, p), abs=1e-12)
    assert result["variance"] == pytest.approx(variance, abs=1e-15)


def test_delong_interval_and_its_gini_mapping():
    result = inference.delong_interval(Y, P)
    half = NormalDist().inv_cdf(0.975) * math.sqrt(1 / 27)
    assert result["auc_lower"] == pytest.approx(5 / 6 - half)
    assert result["auc_upper"] == pytest.approx(5 / 6 + half)
    assert result["gini_lower"] == pytest.approx(2 * (5 / 6 - half) - 1)
    assert result["gini_upper"] == pytest.approx(2 * (5 / 6 + half) - 1)


def test_delong_needs_two_rows_of_each_class():
    with pytest.raises(ValueError):
        inference.delong([1, 0, 0], [0.9, 0.1, 0.2])


def _mean_metric(y, p, order):
    return float(np.mean(p))


def test_bootstrap_is_reproducible_and_follows_its_seed():
    rng = np.random.default_rng(1)
    y = (rng.random(300) < 0.3).astype(np.int64)
    p = rng.random(300)
    first = inference.bootstrap_interval(_mean_metric, y, p, n_samples=200)
    second = inference.bootstrap_interval(_mean_metric, y, p, n_samples=200)
    other = inference.bootstrap_interval(_mean_metric, y, p, n_samples=200, seed=7)
    assert (first["lower"], first["upper"]) == (second["lower"], second["upper"])
    assert np.array_equal(first["values"], second["values"])
    assert not np.array_equal(first["values"], other["values"])
    assert first["seed"] == 42 and first["n_samples"] == 200


def test_bootstrap_draws_rows_from_the_seeded_generator():
    rng = np.random.default_rng(1)
    y = (rng.random(50) < 0.5).astype(np.int64)
    p = rng.random(50)
    result = inference.bootstrap_interval(_mean_metric, y, p, n_samples=3)
    generator = np.random.default_rng(42)
    for sample in range(3):
        rows = generator.integers(0, 50, size=50)
        assert result["values"][sample] == pytest.approx(np.mean(p[rows]))


def test_bootstrap_interval_of_a_mean_is_close_to_the_normal_one():
    rng = np.random.default_rng(9)
    y = (rng.random(5000) < 0.3).astype(np.int64)
    p = rng.random(5000)
    result = inference.bootstrap_interval(_mean_metric, y, p, n_samples=1000)
    half = 1.96 * p.std(ddof=1) / math.sqrt(p.size)
    assert result["upper"] - result["lower"] == pytest.approx(2 * half, rel=0.2)
    assert result["lower"] < p.mean() < result["upper"]


def test_binned_metrics_are_binned_again_inside_each_sample():
    rng = np.random.default_rng(3)
    y = (rng.random(200) < 0.4).astype(np.int64)
    p = rng.random(200)
    order = rng.permutation(200)
    seen = []

    def spy(y_, p_, order_):
        seen.append(order_.copy())
        return em.ece(y_, p_, order_)

    result = inference.bootstrap_interval(spy, y, p, order, n_samples=4)
    generator = np.random.default_rng(42)
    assert np.array_equal(seen[0], order)
    for sample in range(4):
        rows = generator.integers(0, 200, size=200)
        assert np.array_equal(seen[sample + 1], order[rows])
        assert result["values"][sample] == pytest.approx(em.ece(y[rows], p[rows], order[rows]))


def test_a_vector_metric_gets_one_interval_per_component():
    rng = np.random.default_rng(6)
    y = (rng.random(400) < 0.3).astype(np.int64)
    p = np.clip(rng.normal(0.3 + 0.2 * y, 0.15), 0, 1)
    result = inference.bootstrap_interval(lambda y_, p_, o_: em.lift_and_gain(y_, p_, o_)["lift"], y, p,
                                          n_samples=50)
    assert len(result["lower"]) == len(result["upper"]) == 10
    assert all(lo <= hi for lo, hi in zip(result["lower"], result["upper"]))


def test_samples_on_which_the_metric_is_not_available_are_counted_not_dropped_silently():
    rng = np.random.default_rng(2)
    y = (rng.random(40) < 0.5).astype(np.int64)
    p = rng.random(40)

    def first_row_metric(y_, p_, o_):
        # Not available whenever the sample's first row is a non-default.
        return em.NotAvailable("synthetic-reason") if y_[0] == 0 else float(np.mean(p_))

    result = inference.bootstrap_interval(first_row_metric, y, p, n_samples=60)
    generator = np.random.default_rng(42)
    expected_missing, kept = 0, []
    for _ in range(60):
        rows = generator.integers(0, 40, size=40)
        if y[rows][0] == 0:
            expected_missing += 1
        else:
            kept.append(np.mean(p[rows]))
    assert 0 < expected_missing < 60
    assert result["n_not_available"] == expected_missing
    assert result["not_available_reasons"] == {"synthetic-reason": expected_missing}
    assert result["values"] == pytest.approx(np.asarray(kept))
    assert result["lower"] == pytest.approx(float(np.quantile(kept, 0.025)))
    assert result["upper"] == pytest.approx(float(np.quantile(kept, 0.975)))


def test_a_not_available_estimate_is_reported_with_its_reason():
    y = np.array([1, 0, 1, 0, 1, 0])
    p = np.array([0.9, 0.1, 0.8, 0.2, 0.7, 0.3])
    result = inference.bootstrap_interval(
        lambda y_, p_, o_: em.partial_gini(y_, p_, em.AXIS_PREDICTED_PD, 0.0, 0.35), y, p, n_samples=30)
    assert result["estimate"] is None
    assert result["estimate_not_available"] == em.ONE_CLASS_IN_RANGE
    assert result["n_not_available"] == 30
    assert result["lower"] is None and result["upper"] is None


def test_bootstrap_refuses_bad_settings():
    with pytest.raises(ValueError):
        inference.bootstrap_interval(_mean_metric, Y, P, n_samples=0)
    with pytest.raises(ValueError):
        inference.bootstrap_interval(_mean_metric, Y, P, level=1.0)
    with pytest.raises(ValueError):
        inference.bootstrap_interval(_mean_metric, Y, P, order=[0, 1])
