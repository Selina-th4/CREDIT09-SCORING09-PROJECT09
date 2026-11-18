import math

import numpy as np
import pytest
from sklearn.metrics import average_precision_score, roc_auc_score

from src.models import evaluation_metrics as em

# Hand example: defaults score 0.9, 0.8, 0.4; non-defaults 0.6, 0.4, 0.1 (one tie across classes at 0.4).
Y = np.array([1, 1, 1, 0, 0, 0])
P = np.array([0.9, 0.8, 0.4, 0.6, 0.4, 0.1])


def _random(n=2000, seed=11, rounding=None):
    rng = np.random.default_rng(seed)
    y = (rng.random(n) < 0.2).astype(np.int64)
    p = np.clip(rng.normal(0.3 + 0.2 * y, 0.15), 0.0, 1.0)
    if rounding is not None:
        p = np.round(p, rounding)
    return y, p


def test_auc_counts_a_tie_as_one_half_on_the_hand_example():
    # Pairs won: 3 + 3 + (0 + 0.5 + 1) = 7.5 of 9.
    assert em.auc(Y, P) == pytest.approx(7.5 / 9, abs=1e-15)
    assert em.gini(Y, P) == pytest.approx(2 * 7.5 / 9 - 1, abs=1e-15)


def test_auc_equals_scikit_learn_with_ties():
    y, p = _random(rounding=2)
    assert em.auc(y, p) == pytest.approx(roc_auc_score(y, p), abs=1e-12)


def test_average_ranks_share_the_mean_rank_of_a_tie():
    assert em.average_ranks([3.0, 1.0, 3.0, 2.0]).tolist() == [3.5, 1.0, 3.5, 2.0]


def test_ks_on_the_hand_example_and_against_a_threshold_loop():
    assert em.ks(Y, P) == pytest.approx(2 / 3, abs=1e-15)
    y, p = _random(rounding=2)
    positives, negatives = p[y == 1], p[y == 0]
    oracle = max(abs((positives <= t).mean() - (negatives <= t).mean()) for t in np.unique(p))
    assert em.ks(y, p) == pytest.approx(oracle, abs=1e-12)


def test_ks_and_pcc_at_a_cut_off():
    # Predicted default at p >= 0.5: rows 1, 2 and 4.
    assert em.ks_at(Y, P, 0.5) == pytest.approx(2 / 3 - 1 / 3, abs=1e-15)
    assert em.pcc(Y, P, 0.5) == pytest.approx(4 / 6, abs=1e-15)


def test_strict_cut_off_moves_a_row_scored_at_the_cut_off():
    # At c = 0.4 the default and the non-default scored 0.4 are predicted default only without strict.
    assert em.pcc(Y, P, 0.4, strict=False) == pytest.approx(4 / 6, abs=1e-15)
    assert em.pcc(Y, P, 0.4, strict=True) == pytest.approx(4 / 6, abs=1e-15)
    assert em.ks_at(Y, P, 0.4, strict=False) == pytest.approx(1 - 2 / 3, abs=1e-15)
    assert em.ks_at(Y, P, 0.4, strict=True) == pytest.approx(2 / 3 - 1 / 3, abs=1e-15)
    # One row at exactly c: predicted default without strict, not with it.
    assert em.pcc([1, 0], [0.5, 0.2], 0.5, strict=False) == 1.0
    assert em.pcc([1, 0], [0.5, 0.2], 0.5, strict=True) == 0.5
    assert em.ks_at(Y, P, 0.5, strict=False) == em.ks_at(Y, P, 0.5, strict=True)


def test_strict_is_the_default():
    assert em.pcc([1, 0], [0.5, 0.2], 0.5) == em.pcc([1, 0], [0.5, 0.2], 0.5, strict=True)
    assert em.ks_at(Y, P, 0.4) == em.ks_at(Y, P, 0.4, strict=True)


def test_cut_off_readings():
    p = np.array([0.05, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9])
    assert em.cut_off(p, 0.3, em.CUT_OFF_AT_RATE) == 0.3
    # k = 3: the fourth highest score, so that exactly the three rows above it are predicted default (p > c).
    assert em.cut_off(p, 0.3, em.CUT_OFF_AT_SHARE) == 0.6
    assert (p > em.cut_off(p, 0.3, em.CUT_OFF_AT_SHARE)).mean() == pytest.approx(0.3)
    with pytest.raises(ValueError):
        em.cut_off(p, 0.3, "other")
    with pytest.raises(ValueError):
        em.cut_off(p, 1.0, em.CUT_OFF_AT_RATE)


def test_share_cut_off_with_tied_scores_never_exceeds_the_share():
    p = np.array([0.9, 0.5, 0.5, 0.5, 0.1])
    # k = 2: the third highest score is 0.5; the tied rows at 0.5 are predicted non-default.
    c = em.cut_off(p, 0.4, em.CUT_OFF_AT_SHARE)
    assert c == 0.5
    assert (p > c).sum() == 1
    rng = np.random.default_rng(12)
    for n in (2, 7, 50, 333):
        scores = np.round(rng.random(n), 1)
        for rate in (0.01, 0.2, 0.5, 0.99):
            k = min(max(round(rate * n), 1), n - 1)
            assert (scores > em.cut_off(scores, rate, em.CUT_OFF_AT_SHARE)).mean() <= k / n
    with pytest.raises(ValueError):
        em.cut_off([0.5], 0.5, em.CUT_OFF_AT_SHARE)


def test_brier_and_log_loss():
    assert em.brier(Y, P) == pytest.approx(0.94 / 6, abs=1e-15)
    expected = -np.mean(Y * np.log(P) + (1 - Y) * np.log(1 - P))
    assert em.log_loss(Y, P) == pytest.approx(expected, abs=1e-15)
    # p = 0 for a default is clipped at 1e-15.
    assert em.log_loss([1, 0], [0.0, 0.0]) == pytest.approx(-math.log(1e-15) / 2, rel=1e-9)


@pytest.mark.parametrize("extra", range(10))
def test_bins_give_the_extra_rows_to_the_lowest_bins(extra):
    n = 50 + extra
    p = np.random.default_rng(extra).random(n)
    bins = em.equal_frequency_bins(p)
    assert np.bincount(bins, minlength=10).tolist() == [6] * extra + [5] * (10 - extra)
    for b in range(9):
        assert p[bins == b].max() <= p[bins == b + 1].min()


def test_bins_break_ties_by_the_order_source():
    p = np.zeros(20)
    order = np.arange(20)[::-1]
    bins = em.equal_frequency_bins(p, order)
    assert bins[19] == 0 and bins[18] == 0 and bins[0] == 9 and bins[1] == 9


def test_deciles_number_the_highest_scores_first():
    p = np.arange(10) / 10
    assert em.deciles(p).tolist() == [10, 9, 8, 7, 6, 5, 4, 3, 2, 1]


ECE_P = np.repeat(np.arange(10) / 10 + 0.05, 2)
ECE_Y = np.array([0, 0, 0, 0, 0, 1, 0, 0, 1, 0, 0, 1, 1, 1, 1, 0, 1, 1, 1, 1])


def test_ece_on_a_hand_example():
    # Bin gaps 0.05, 0.15, 0.25, 0.35, 0.05, 0.05, 0.35, 0.25, 0.15, 0.05, each bin a tenth of the rows.
    assert em.ece(ECE_Y, ECE_P) == pytest.approx(0.17, abs=1e-12)


def test_lift_and_gain_on_a_hand_example():
    result = em.lift_and_gain(ECE_Y, ECE_P)
    assert result["lift"][:4] == pytest.approx([2.0, 2.0, 1.0, 2.0])
    assert result["cumulative_gain"][:4] == pytest.approx([0.2, 0.4, 0.5, 0.7])
    assert result["cumulative_gain"][-1] == pytest.approx(1.0)


def test_pr_auc_on_the_hand_example_and_against_scikit_learn():
    # 1/3 * 1 + 1/3 * 1 + 0 * 2/3 + 1/3 * 3/5 + 0 * 1/2.
    assert em.pr_auc(Y, P) == pytest.approx(13 / 15, abs=1e-15)
    y, p = _random(rounding=2)
    assert em.pr_auc(y, p) == pytest.approx(average_precision_score(y, p), abs=1e-12)


def test_partial_gini_over_the_full_range_is_the_gini():
    gini = em.gini(Y, P)
    axis = em.AXIS_FALSE_POSITIVE_RATE
    assert em.partial_gini(Y, P, axis, 0.0, 1.0, em.NORMALISE_NONE) == pytest.approx(gini, abs=1e-12)
    assert em.partial_gini(Y, P, axis, 0.0, 1.0, em.NORMALISE_RANGE) == pytest.approx(gini, abs=1e-12)
    assert em.partial_gini(Y, P, em.AXIS_PREDICTED_PD, 0.0, 1.0) == pytest.approx(gini, abs=1e-12)


def test_partial_gini_on_a_false_positive_range_by_hand():
    # Area over [0, 0.5]: 2/9 + 1/8 = 25/72; diagonal 9/72; largest excess 27/72.
    axis = em.AXIS_FALSE_POSITIVE_RATE
    assert em.partial_gini(Y, P, axis, 0.0, 0.5, em.NORMALISE_NONE) == pytest.approx(4 / 9, abs=1e-12)
    assert em.partial_gini(Y, P, axis, 0.0, 0.5, em.NORMALISE_RANGE) == pytest.approx(16 / 27, abs=1e-12)


def test_partial_gini_on_a_predicted_pd_range_uses_the_rows_in_it():
    rows = P <= 0.6
    assert em.partial_gini(Y, P, em.AXIS_PREDICTED_PD, 0.0, 0.6) == pytest.approx(em.gini(Y[rows], P[rows]))


def test_partial_gini_on_a_predicted_pd_range_with_one_class_is_not_available():
    # Rows with p <= 0.15 hold only the non-default scored 0.1.
    result = em.partial_gini(Y, P, em.AXIS_PREDICTED_PD, 0.0, 0.15)
    assert result == em.NotAvailable(em.ONE_CLASS_IN_RANGE)
    # No row in the range at all.
    assert em.partial_gini(Y, P, em.AXIS_PREDICTED_PD, 0.95, 1.0) == em.NotAvailable(em.ONE_CLASS_IN_RANGE)


def _h_oracle(y, p, alpha, beta, grid_size):
    # Every ROC point, no hull.
    fpr, tpr = em.roc_points(y, p)
    pi1 = y.mean()
    pi0 = 1 - pi1
    c = (np.arange(grid_size) + 0.5) / grid_size
    weight = c ** (alpha - 1) * (1 - c) ** (beta - 1)
    loss = np.array([np.min(ci * pi0 * fpr + (1 - ci) * pi1 * (1 - tpr)) for ci in c])
    worst = np.minimum(c * pi0, (1 - c) * pi1)
    return 1 - np.sum(weight * loss) / np.sum(weight * worst)


def test_h_measure_against_an_all_points_oracle():
    y, p = _random(n=400, rounding=2)
    assert em.h_measure(y, p, 2.0, 2.0, grid_size=2001) == pytest.approx(_h_oracle(y, p, 2.0, 2.0, 2001), abs=1e-12)
    assert em.h_measure(y, p, 3.0, 1.5, grid_size=2001) == pytest.approx(_h_oracle(y, p, 3.0, 1.5, 2001), abs=1e-12)


def test_h_measure_of_a_perfect_and_of_an_uninformative_score():
    y = np.array([0, 0, 0, 1, 1])
    assert em.h_measure(y, [0.1, 0.2, 0.3, 0.8, 0.9], 2.0, 2.0) == pytest.approx(1.0, abs=1e-12)
    assert em.h_measure(y, [0.5] * 5, 2.0, 2.0) == pytest.approx(0.0, abs=1e-12)


def _calibration_sample(slope, intercept, n=20000, seed=5):
    rng = np.random.default_rng(seed)
    z = rng.normal(0.0, 1.5, n)
    p = 1 / (1 + np.exp(-z))
    y = (rng.random(n) < 1 / (1 + np.exp(-(slope * z + intercept)))).astype(np.int64)
    return y, p


def test_calibration_slope_recovers_known_slopes():
    y, p = _calibration_sample(1.0, 0.0)
    fit = em.calibration_slope(y, p)
    assert fit["converged"] and fit["slope"] == pytest.approx(1.0, abs=0.1)
    y, p = _calibration_sample(0.5, 0.0)
    assert em.calibration_slope(y, p)["slope"] == pytest.approx(0.5, abs=0.1)


def test_calibration_intercept_recovers_a_known_offset_and_solves_its_equation():
    y, p = _calibration_sample(1.0, 0.7)
    fit = em.calibration_intercept(y, p)
    assert fit["converged"] and fit["intercept"] == pytest.approx(0.7, abs=0.1)
    x = np.log(p) - np.log1p(-p)
    residual = np.sum(y - 1 / (1 + np.exp(-(fit["intercept"] + x))))
    assert abs(residual) < 1e-6 * y.size


@pytest.mark.parametrize("metric", [em.auc, em.ks, em.pr_auc, em.brier])
def test_metrics_refuse_bad_inputs(metric):
    with pytest.raises(ValueError):
        metric([1, 1, 1], [0.1, 0.2, 0.3]) if metric is not em.brier else metric([1, 0], [0.1, 1.5])
    with pytest.raises(ValueError):
        metric([1, 0], [0.1, np.nan])
    with pytest.raises(ValueError):
        metric([1, 0, 1], [0.1, 0.2])
