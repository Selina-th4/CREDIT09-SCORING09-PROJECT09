import math
import os
from pathlib import Path

import numpy as np
import pytest

from src.scoring import score
from src.scoring.score import ScoringRefused

ROOT = Path(__file__).resolve().parents[1]
SEED = 42
FORMULA = {"pdo": 37.0, "anchor_score": 512.0, "anchor_odds": 13.0}
TAU = 1e-3


@pytest.fixture(autouse=True, scope="module")
def isolated():
    # Only inside an isolated copy, recognised by the git ceiling of its run, must data and artifacts be absent.
    ceilings = [Path(item) for item in os.environ.get("GIT_CEILING_DIRECTORIES", "").split(os.pathsep) if item]
    if any(folder in ROOT.parents for folder in ceilings):
        for name in ("data", "artifacts"):
            assert not (ROOT / name).exists(), f"{name} exists beside the tests"


def test_factor_and_offset_follow_the_scorecard_form():
    f = score.factor(pdo=FORMULA["pdo"])
    assert math.isclose(f, 37.0 / math.log(2.0))
    assert math.isclose(score.offset(**FORMULA), 512.0 - f * math.log(13.0))


def test_score_decreases_strictly_in_the_probability_of_default():
    p = np.linspace(0.001, 0.999, 257)
    assert (np.diff(score.score_from_pd(p, **FORMULA)) < 0).all()


def test_the_anchor_odds_give_the_anchor_score_and_doubled_odds_add_one_pdo():
    odds = FORMULA["anchor_odds"]
    at_anchor = score.score_from_pd(1.0 / (1.0 + odds), **FORMULA)
    doubled = score.score_from_pd(1.0 / (1.0 + 2.0 * odds), **FORMULA)
    assert math.isclose(float(at_anchor), FORMULA["anchor_score"], rel_tol=0, abs_tol=1e-9)
    assert math.isclose(float(doubled - at_anchor), FORMULA["pdo"], rel_tol=0, abs_tol=1e-9)


def test_the_score_from_pd_equals_the_score_from_its_log_odds():
    p = np.random.default_rng(SEED).uniform(0.01, 0.99, size=97)
    np.testing.assert_allclose(score.score_from_pd(p, **FORMULA),
                               score.score_from_log_odds(np.log(p) - np.log1p(-p), **FORMULA), rtol=0, atol=1e-9)


@pytest.mark.parametrize("p", [0.0, 1.0, -0.1, 1.5, float("nan")])
def test_a_probability_outside_the_open_interval_refuses_the_whole_call(p):
    with pytest.raises(ScoringRefused, match="probability-outside-the-open-interval"):
        score.score_from_pd([0.3, p], **FORMULA)


def test_bad_formula_values_and_non_finite_log_odds_refuse():
    with pytest.raises(ScoringRefused, match="log-odds-not-finite"):
        score.score_from_log_odds([0.1, float("inf")], **FORMULA)
    for pdo in (0.0, -3.0, True, float("nan"), "7"):
        with pytest.raises(ScoringRefused, match="pdo-not-positive"):
            score.factor(pdo=pdo)
    with pytest.raises(ScoringRefused, match="anchor-odds-not-positive"):
        score.offset(pdo=37.0, anchor_score=512.0, anchor_odds=0.0)
    with pytest.raises(ScoringRefused, match="anchor-score-not-finite"):
        score.offset(pdo=37.0, anchor_score=float("nan"), anchor_odds=13.0)


def test_points_sum_to_the_score_within_factor_times_tau():
    rng = np.random.default_rng(SEED)
    base = rng.normal(-2.0, 0.4, size=211)
    parts = rng.normal(0.0, 0.3, size=(211, 7))
    log_odds = base + parts.sum(axis=1) + rng.uniform(-TAU, TAU, size=211)
    p0, pg = score.points(base, parts, **FORMULA)
    gap = np.abs(p0 + pg.sum(axis=1) - score.score_from_log_odds(log_odds, **FORMULA))
    assert (gap <= score.factor(pdo=FORMULA["pdo"]) * TAU + 1e-9).all()


def test_a_contribution_that_raises_the_risk_has_negative_points():
    _, pg = score.points(0.0, [0.4, -0.4, 0.0], **FORMULA)
    assert pg[0] < 0 < pg[1] and pg[2] == 0


@pytest.mark.parametrize("decimals", [0, 1, 2])
def test_shown_lines_sum_to_the_shown_score(decimals):
    rng = np.random.default_rng(SEED)
    for _ in range(173):
        chosen = [(name, float(value)) for name, value in zip("ABCD", rng.normal(0.0, 31.0, size=4))]
        lines = score.shown_lines(float(rng.uniform(111.0, 901.0)), float(rng.normal(423.0, 17.0)), chosen,
                                  decimals=decimals)
        total = lines["base"] + sum(units for _, units in lines["features"]) + lines["other"]
        assert total == lines["score"]


def test_rounding_is_half_to_even_on_the_binary_value():
    assert score.to_units(2.5, decimals=0) == 2
    assert score.to_units(3.5, decimals=0) == 4
    assert score.to_units(0.125, decimals=2) == 12
    assert score.from_units(12, decimals=2) == 0.12 and score.from_units(7, decimals=0) == 7
    lines = score.shown_lines(2.5, 0.5, [("A", 1.5)], decimals=0)
    assert (lines["score"], lines["base"], lines["features"], lines["other"]) == (2, 0, [("A", 2)], 0)


def test_shown_lines_refuse_a_repeated_feature_and_bad_decimals():
    with pytest.raises(ScoringRefused, match="chosen-feature-repeated"):
        score.shown_lines(1.0, 0.0, [("A", 1.0), ("A", 0.0)], decimals=0)
    for decimals in (-1, 1.5, True):
        with pytest.raises(ScoringRefused, match="decimals-malformed"):
            score.shown_lines(1.0, 0.0, [], decimals=decimals)


def test_clip_at_both_ends_with_the_flag():
    clipped, flags = score.clip([97.0, 101.0, 444.0, 977.0, 991.0], score_low=101.0, score_high=977.0)
    assert clipped.tolist() == [101.0, 101.0, 444.0, 977.0, 977.0]
    assert flags.tolist() == [True, False, False, False, True]
    with pytest.raises(ScoringRefused, match="score-range-malformed"):
        score.clip([1.0], score_low=977.0, score_high=101.0)


def test_distribution_reports_quartiles_range_and_the_clipped_share():
    result = score.distribution([1.0, 2.0, 3.0, 4.0, 5.0], score_low=1.5, score_high=4.5)
    assert (result["q1"], result["median"], result["q3"], result["iqr"]) == (2.0, 3.0, 4.0, 2.0)
    assert (result["minimum"], result["maximum"]) == (1.0, 5.0)
    assert math.isclose(result["clipped_share"], 0.4)
    with pytest.raises(ScoringRefused, match="scores-empty-or-not-finite"):
        score.distribution([], score_low=1.5, score_high=4.5)
