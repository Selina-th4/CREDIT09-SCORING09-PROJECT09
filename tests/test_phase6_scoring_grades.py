import inspect
import math
import os
from pathlib import Path

import numpy as np
import pytest

from src.scoring import grades
from src.scoring.score import ScoringRefused

ROOT = Path(__file__).resolve().parents[1]
SEED = 42


@pytest.fixture(autouse=True, scope="module")
def isolated():
    # Only inside an isolated copy, recognised by the git ceiling of its run, must data and artifacts be absent.
    ceilings = [Path(item) for item in os.environ.get("GIT_CEILING_DIRECTORIES", "").split(os.pathsep) if item]
    if any(folder in ROOT.parents for folder in ceilings):
        for name in ("data", "artifacts"):
            assert not (ROOT / name).exists(), f"{name} exists beside the tests"


def _rows(bad_by_grade, size=11):
    labels, grade = [], []
    for index, bad in enumerate(bad_by_grade, start=1):
        grade += [index] * size
        labels += [1] * bad + [0] * (size - bad)
    return np.asarray(grade), np.asarray(labels)


def test_grade_names_start_at_the_worst_grade():
    assert grades.grade_names(3) == ("G1", "G2", "G3")
    for bad in (1, True, 2.0):
        with pytest.raises(ScoringRefused, match="grade-count-malformed"):
            grades.grade_names(bad)


def test_cut_points_are_label_blind_quantiles_by_linear_interpolation():
    assert list(inspect.signature(grades.cut_points).parameters) == ["scores", "quantiles"]
    scores = np.random.default_rng(SEED).normal(447.0, 61.0, size=1013)
    cuts = grades.cut_points(scores, quantiles=(0.17, 0.43, 0.81))
    np.testing.assert_allclose(cuts, np.quantile(scores, (0.17, 0.43, 0.81), method="linear"), rtol=0, atol=0)


def test_grades_are_left_closed_at_each_cut_point():
    assigned = grades.assign_grades([9.99, 10.0, 39.9, 40.0, 70.0, 71.0], cut_points=(10.0, 40.0, 70.0))
    assert assigned.tolist() == [1, 2, 2, 3, 4, 4]


def test_tied_scores_that_give_equal_cut_points_refuse():
    with pytest.raises(ScoringRefused, match="cut-points-equal"):
        grades.cut_points([1.0, 1.0, 1.0, 1.0, 2.0], quantiles=(0.2, 0.4))
    with pytest.raises(ScoringRefused, match="cut-points-equal"):
        grades.boundaries([3.0] * 17, quantiles=(0.3, 0.7))


def test_a_grade_without_rows_refuses_the_boundaries():
    with pytest.raises(ScoringRefused, match="grade-without-row"):
        grades.boundaries([1.0, 1.0, 1.0, 2.0, 3.0], quantiles=(0.5, 0.9))


@pytest.mark.parametrize("quantiles, reason", [((0.5, 0.5), "quantiles-not-increasing"),
                                               ((0.0, 0.5), "quantiles-outside-the-open-interval"),
                                               ((1.0,), "quantiles-outside-the-open-interval"),
                                               ((), "quantiles-outside-the-open-interval")])
def test_malformed_quantiles_refuse(quantiles, reason):
    with pytest.raises(ScoringRefused, match=reason):
        grades.cut_points([1.0, 2.0, 3.0], quantiles=quantiles)


def test_bad_rates_are_the_mean_label_of_each_grade():
    assert grades.bad_rates([1, 1, 2, 2, 3], [1, 0, 0, 0, 1], n_grades=3).tolist() == [0.5, 0.0, 1.0]
    with pytest.raises(ScoringRefused, match="labels-malformed"):
        grades.bad_rates([1, 2], [1, 2], n_grades=2)
    with pytest.raises(ScoringRefused, match="grade-without-row"):
        grades.bad_rates([1, 1], [1, 0], n_grades=2)


def test_a_monotone_set_needs_no_merge():
    grade, labels = _rows([7, 4, 2])
    result = grades.monotone_merge(grade, labels, cut_points=(10.0, 40.0), min_grades=2)
    assert result["merges"] == 0 and result["old_to_new"] == {1: 1, 2: 2, 3: 3}
    assert result["cut_points"] == (10.0, 40.0)
    assert grades.gate_line(result["merges"]) == "PASS without merge"


def test_the_first_non_decreasing_pair_from_g1_is_merged_and_renumbered():
    grade, labels = _rows([7, 4, 5, 1])
    result = grades.monotone_merge(grade, labels, cut_points=(10.0, 40.0, 70.0), min_grades=2)
    assert result["merges"] == 1
    assert result["old_to_new"] == {1: 1, 2: 2, 3: 2, 4: 3}
    assert result["cut_points"] == (10.0, 70.0)
    assert np.allclose(result["bad_rates"], (7 / 11, 9 / 22, 1 / 11))
    assert grades.gate_line(result["merges"]) == "PASS after 1 merges"


def test_merging_below_the_minimum_number_of_grades_refuses():
    grade, labels = _rows([1, 2, 3])
    with pytest.raises(ScoringRefused, match="fewer-grades-than-the-minimum"):
        grades.monotone_merge(grade, labels, cut_points=(10.0, 40.0), min_grades=2)
    with pytest.raises(ScoringRefused, match="fewer-grades-than-the-minimum"):
        grades.monotone_merge(grade, labels, cut_points=(10.0, 40.0), min_grades=3)
    with pytest.raises(ScoringRefused, match="minimum-grade-count-malformed"):
        grades.monotone_merge(grade, labels, cut_points=(10.0, 40.0), min_grades=4)


def test_lift_and_shares():
    assert grades.lift([0.5, 0.25], 0.25).tolist() == [2.0, 1.0]
    with pytest.raises(ScoringRefused, match="overall-bad-rate-not-positive"):
        grades.lift([0.5], 0.0)
    shares = grades.shares([1, 1, 2, 3], n_grades=3)
    assert math.isclose(shares[0], 0.5) and math.isclose(shares[1], 0.25) and math.isclose(shares[2], 0.25)
