import math
import os
from fractions import Fraction
from pathlib import Path

import numpy as np
import pytest

from src.scoring import limit
from src.scoring.score import ScoringRefused

ROOT = Path(__file__).resolve().parents[1]
CAPS = (1300.0, 3500.0, 7000.0)
MULTIPLES = (0.75, 1.5, 2.25)
UNIT = 25.0


@pytest.fixture(autouse=True, scope="module")
def isolated():
    # Only inside an isolated copy, recognised by the git ceiling of its run, must data and artifacts be absent.
    ceilings = [Path(item) for item in os.environ.get("GIT_CEILING_DIRECTORIES", "").split(os.pathsep) if item]
    if any(folder in ROOT.parents for folder in ceilings):
        for name in ("data", "artifacts"):
            assert not (ROOT / name).exists(), f"{name} exists beside the tests"


def _limits(grade, income, **options):
    settings = {"caps": CAPS, "multiples": MULTIPLES, "no_limit_grades": (), "unit": UNIT,
                "missing_income_rule": limit.ZERO, **options}
    return limit.limits(np.asarray(grade), np.asarray(income, dtype=np.float64), **settings)


def test_the_limit_is_the_smaller_of_cap_and_multiple_floored_to_the_unit():
    result = _limits([2, 2, 2, 1, 3], [100.0, 99.99, 1e9, 1e9, 1000.0])
    assert result["limits"].tolist() == [150.0, 125.0, 3500.0, 1300.0, 2250.0]
    assert not result["excluded"].any()


def test_the_floor_at_and_just_below_a_unit_multiple():
    assert _limits([2], [100.0])["limits"].tolist() == [150.0]
    assert _limits([2], [math.nextafter(100.0, 0.0)])["limits"].tolist() == [125.0]


def test_the_floor_is_exact_where_a_floating_division_is_not():
    # 1.0 / 0.1 is 10.0 in floating point, while the binary 0.1 is slightly above one tenth: the exact floor is 9 units.
    result = limit.limits(np.asarray([1, 2]), np.asarray([1.0, 1.0]), caps=(7.0, 7.0), multiples=(1.0, 1.0),
                          no_limit_grades=(), unit=0.1, missing_income_rule=limit.ZERO)
    assert result["limits"][0] == float(9 * Fraction(0.1))
    assert math.floor(1.0 / 0.1) == 10


def test_a_no_limit_grade_has_zero_even_without_income():
    result = _limits([1, 1, 2], [1e9, float("nan"), 100.0], no_limit_grades=("G1",),
                     missing_income_rule=limit.EXCLUDE)
    assert result["limits"].tolist() == [0.0, 0.0, 150.0]
    assert not result["excluded"].any()


@pytest.mark.parametrize("income", [float("nan"), 0.0, -5.0])
def test_each_form_of_the_missing_income_rule(income):
    assert _limits([3], [income])["limits"].tolist() == [0.0]
    assert _limits([3], [income], missing_income_rule=limit.FIXED,
                   missing_income_amount=777.0)["limits"].tolist() == [777.0]
    excluded = _limits([3], [income], missing_income_rule=limit.EXCLUDE)
    assert math.isnan(excluded["limits"][0]) and excluded["excluded"].tolist() == [True]
    assert excluded["reason"] == "income-missing-or-not-positive"


@pytest.mark.parametrize("options, reason", [
    ({"missing_income_rule": "other"}, "missing-income-rule-malformed"),
    ({"missing_income_rule": limit.FIXED}, "missing-income-amount-malformed"),
    ({"missing_income_amount": 3.0}, "missing-income-amount-without-fixed-rule"),
    ({"multiples": (0.75, 1.5)}, "per-grade-cells-differ-in-length"),
    ({"caps": (1300.0, -1.0, 7000.0)}, "caps-malformed"),
    ({"unit": 0.0}, "limit-unit-not-positive"),
    ({"no_limit_grades": ("G9",)}, "no-limit-grades-malformed"),
])
def test_malformed_limit_parameters_refuse(options, reason):
    with pytest.raises(ScoringRefused, match=reason):
        _limits([1], [100.0], **options)


def test_a_merged_grade_takes_the_parameters_of_its_worst_old_grade():
    caps, multiples = (1.0, 2.0, 3.0, 4.0), (0.1, 0.2, 0.3, 0.4)
    merged = limit.merged_parameters({1: 1, 2: 2, 3: 2, 4: 3}, caps=caps, multiples=multiples,
                                     no_limit_grades=("G3",))
    assert merged == {"caps": (1.0, 2.0, 4.0), "multiples": (0.1, 0.2, 0.4), "no_limit_grades": ()}
    merged = limit.merged_parameters({1: 1, 2: 2, 3: 2, 4: 3}, caps=caps, multiples=multiples,
                                     no_limit_grades=("G2",))
    assert merged["no_limit_grades"] == ("G2",)
    for bad in ({1: 1, 2: 3, 3: 3, 4: 4}, {1: 2, 2: 2, 3: 3, 4: 4}, {1: 1, 2: 2}):
        with pytest.raises(ScoringRefused, match="grade-map-malformed"):
            limit.merged_parameters(bad, caps=caps, multiples=multiples, no_limit_grades=())


def test_limit_summary_by_grade():
    summary = limit.limit_summary([0.0, 100.0, 310.0, float("nan"), 0.0], [1, 1, 1, 2, 2], n_grades=2)
    assert math.isclose(summary[0]["share_non_zero"], 2 / 3)
    assert summary[0]["median"] == 205.0 and summary[0]["iqr"] == 105.0
    assert summary[1] == {"share_non_zero": 0.0, "median": None, "iqr": None}
