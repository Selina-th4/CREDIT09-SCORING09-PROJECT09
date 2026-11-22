import dataclasses
import math
import os
from pathlib import Path

import numpy as np
import pytest

from src.scoring import assessment, grades, limit, score
from src.scoring.assessment import Cells
from src.scoring.score import ScoringRefused

ROOT = Path(__file__).resolve().parents[1]
SEED = 42
CELLS = Cells(pdo=37.0, anchor_score=512.0, anchor_odds=13.0, decimals=0, score_low=101.0, score_high=977.0,
              n_grades=3, quantiles=(0.31, 0.67), caps=(1300.0, 3500.0, 7000.0), multiples=(0.75, 1.5, 2.25),
              income_field="SYNTHETIC_INCOME", no_limit_grades=("G1",), limit_unit=25.0,
              missing_income_rule=limit.ZERO, missing_income_amount=None, min_grades=2)
FORMULA = {"pdo": 37.0, "anchor_score": 512.0, "anchor_odds": 13.0}
CUTS = (360.0, 480.0)


@pytest.fixture(autouse=True, scope="module")
def isolated():
    # Only inside an isolated copy, recognised by the git ceiling of its run, must data and artifacts be absent.
    ceilings = [Path(item) for item in os.environ.get("GIT_CEILING_DIRECTORIES", "").split(os.pathsep) if item]
    if any(folder in ROOT.parents for folder in ceilings):
        for name in ("data", "artifacts"):
            assert not (ROOT / name).exists(), f"{name} exists beside the tests"


def test_a_complete_cell_set_is_valid():
    assessment.validate_cells(CELLS)


def test_every_unset_cell_is_named():
    with pytest.raises(ScoringRefused) as refused:
        assessment.validate_cells(Cells())
    assert refused.value.reasons == [f"cell-C-{index}-unset" for index in range(1, 15)]


@pytest.mark.parametrize("change, reason", [
    ({"pdo": 0.0}, "pdo-not-positive"),
    ({"anchor_score": float("nan")}, "anchor-score-not-finite"),
    ({"anchor_odds": -1.0}, "anchor-odds-not-positive"),
    ({"decimals": -1}, "decimals-malformed"),
    ({"decimals": 1.0}, "decimals-malformed"),
    ({"score_low": 977.0}, "score-range-malformed"),
    ({"n_grades": 1}, "grade-count-malformed"),
    ({"quantiles": (0.31,)}, "quantiles-length-or-type-malformed"),
    ({"quantiles": (0.31, 1.2)}, "quantiles-outside-the-open-interval"),
    ({"quantiles": (0.67, 0.31)}, "quantiles-not-increasing"),
    ({"min_grades": 4}, "minimum-grade-count-malformed"),
    ({"caps": (1300.0, 3500.0)}, "caps-malformed"),
    ({"multiples": (-0.75, 1.5, 2.25)}, "multiples-malformed"),
    ({"income_field": ""}, "income-field-malformed"),
    ({"no_limit_grades": ("G4",)}, "no-limit-grades-malformed"),
    ({"limit_unit": 0.0}, "limit-unit-not-positive"),
    ({"missing_income_rule": "other"}, "missing-income-rule-malformed"),
    ({"missing_income_rule": limit.FIXED}, "missing-income-amount-malformed"),
    ({"missing_income_amount": 5.0}, "missing-income-amount-without-fixed-rule"),
])
def test_each_invalid_cell_refuses_with_its_reason(change, reason):
    with pytest.raises(ScoringRefused) as refused:
        assessment.validate_cells(dataclasses.replace(CELLS, **change))
    assert reason in refused.value.reasons


def _inputs():
    log_odds = np.asarray([-3.2, -1.0, 0.4, 12.0])
    chosen = [[("A", -0.7), ("B", 0.3)], [("B", -0.4), ("C", 0.2)], [("A", 0.1), ("C", 0.05)], [("A", 4.0)]]
    base = log_odds - np.asarray([sum(part for _, part in row) for row in chosen]) - 0.0004
    income = np.asarray([1000.0, float("nan"), 100.0, 1000.0])
    return log_odds, base, chosen, income


def test_the_composite_scores_grades_and_limits_each_row():
    log_odds, base, chosen, income = _inputs()
    rows = assessment.assess(log_odds, base, chosen, income, cells=CELLS, cut_points=CUTS)["rows"]
    unclipped = score.score_from_log_odds(log_odds, **FORMULA)
    expected_grades = grades.assign_grades(unclipped, cut_points=CUTS)
    expected_limits = limit.limits(expected_grades, income, caps=CELLS.caps, multiples=CELLS.multiples,
                                   no_limit_grades=CELLS.no_limit_grades, unit=CELLS.limit_unit,
                                   missing_income_rule=CELLS.missing_income_rule)["limits"]
    for index, row in enumerate(rows):
        assert math.isclose(row["score"], float(unclipped[index]))
        assert row["grade"] == f"G{expected_grades[index]}"
        assert row["limit"] == expected_limits[index]
        assert row["clipped"] == bool(unclipped[index] < CELLS.score_low or unclipped[index] > CELLS.score_high)
    for row in rows:
        shown = row["shown"]
        if row["clipped"]:
            assert shown["approximate"] and shown["other"] is None
            assert shown["score"] in (score.to_units(CELLS.score_low, decimals=0),
                                      score.to_units(CELLS.score_high, decimals=0))
        else:
            assert not shown["approximate"]
            assert shown["base"] + sum(units for _, units in shown["features"]) + shown["other"] == shown["score"]
    assert any(row["clipped"] for row in rows) and not all(row["clipped"] for row in rows)


def test_a_clipped_row_keeps_the_grade_of_its_unclipped_score():
    log_odds, base, chosen, income = _inputs()
    row = assessment.assess(log_odds, base, chosen, income, cells=CELLS, cut_points=CUTS)["rows"][3]
    assert row["clipped"] and row["grade"] == "G1" and row["limit"] == 0.0


def test_merged_grades_take_their_limit_parameters_from_the_worst_old_grade():
    log_odds, base, chosen, income = _inputs()
    rows = assessment.assess(log_odds, base, chosen, income, cells=CELLS, cut_points=(480.0,),
                             old_to_new={1: 1, 2: 1, 3: 2})["rows"]
    assert {row["grade"] for row in rows} <= {"G1", "G2"}
    assert all(row["limit"] == 0.0 for row in rows if row["grade"] == "G1")


def test_the_composite_refuses_rows_of_different_lengths_and_a_wrong_cut_count():
    log_odds, base, chosen, income = _inputs()
    with pytest.raises(ScoringRefused, match="rows-differ-in-length"):
        assessment.assess(log_odds, base, chosen[:2], income, cells=CELLS, cut_points=CUTS)
    with pytest.raises(ScoringRefused, match="cut-points-differ-from-the-grade-count"):
        assessment.assess(log_odds, base, chosen, income, cells=CELLS, cut_points=(480.0,))


def test_the_export_record_holds_the_cells_and_the_cut_points_only():
    record = assessment.score_bands(CELLS, cut_points=CUTS)
    assert record["simulated"] is True
    assert record["grades"] == {"names": ["G1", "G2", "G3"], "cut_points": [360.0, 480.0], "merged_map": None}
    assert math.isclose(record["score"]["factor"], score.factor(pdo=37.0))
    assert record["limit"]["caps"] == [1300.0, 3500.0, 7000.0]
    merged = assessment.score_bands(CELLS, cut_points=(480.0,), merged_map={1: 1, 2: 1, 3: 2})
    assert merged["grades"]["names"] == ["G1", "G2"] and merged["grades"]["merged_map"] == {"1": 1, "2": 1, "3": 2}
    with pytest.raises(ScoringRefused, match="cut-points-differ-from-the-grade-count"):
        assessment.score_bands(CELLS, cut_points=(480.0,))
