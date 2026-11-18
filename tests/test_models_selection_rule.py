import pytest

from src.models import selection_rule as sr


def test_the_highest_mean_auc_leads_when_no_simpler_entry_is_within_sd():
    folds = {"lr_woe-T": [0.70, 0.71, 0.69, 0.70, 0.70], "xgboost-T": [0.75, 0.76, 0.74, 0.75, 0.75]}
    result = sr.select_entry(folds, {})
    assert result["status"] == sr.SELECTED
    assert result["entry"] == "xgboost-T" and result["leader"] == "xgboost-T" and not result["replaced"]


def test_the_leader_is_replaced_by_a_simpler_entry_within_sd():
    # Differences 0.01, 0.04, -0.02, 0.01, 0.01: mean 0.01, sample SD about 0.021.
    folds = {"lr-T": [0.74, 0.70, 0.78, 0.72, 0.76], "lightgbm-T": [0.75, 0.74, 0.76, 0.73, 0.77]}
    result = sr.select_entry(folds, {})
    assert result["leader"] == "lightgbm-T"
    assert result["entry"] == "lr-T" and result["replaced"]


def test_the_simplest_qualifying_entry_replaces_the_leader():
    values = [0.74, 0.70, 0.78, 0.72, 0.76]
    folds = {"lr_woe-T": list(values), "lr-T": list(values), "lightgbm-T": [0.75, 0.74, 0.76, 0.73, 0.77]}
    assert sr.select_entry(folds, {})["entry"] == "lr_woe-T"


def test_an_exact_tie_of_the_mean_goes_to_the_simpler_entry():
    folds = {"rf-T": [0.72] * 5, "xgboost-T": [0.72] * 5}
    result = sr.select_entry(folds, {})
    assert result["leader"] == "rf-T" and result["entry"] == "rf-T"


def test_an_entry_that_is_not_selectable_takes_no_part():
    folds = {"lr-T": [0.70] * 5, "lightgbm-T": [0.80] * 5}
    result = sr.select_entry(folds, {"lightgbm-T": [sr.ECE_ABOVE_CEILING], "lr-T": []})
    assert result["entry"] == "lr-T"
    assert result["excluded"] == {"lightgbm-T": [sr.ECE_ABOVE_CEILING]}


def test_no_selectable_entry_stops():
    result = sr.select_entry({"lr-T": [0.70] * 5}, {"lr-T": ["platt-slope-not-positive"]})
    assert result["status"] == sr.STOP and result["entry"] is None


def test_gate_reasons_with_inclusive_bands():
    pooled = {"ece": 0.03, "slope": 1.1, "intercept": 0.0}
    assert sr.gate_reasons(pooled, 0.03, (0.9, 1.1), (-0.1, 0.1)) == []
    pooled = {"ece": 0.031, "slope": 1.2, "intercept": -0.2}
    assert sr.gate_reasons(pooled, 0.03, (0.9, 1.1), (-0.1, 0.1)) == [
        sr.ECE_ABOVE_CEILING, sr.SLOPE_OUTSIDE_BAND, sr.INTERCEPT_OUTSIDE_BAND]


def test_unknown_entries_and_short_fold_lists_are_refused():
    with pytest.raises(ValueError):
        sr.select_entry({"svm-T": [0.7] * 5}, {})
    with pytest.raises(ValueError):
        sr.select_entry({"lr-T": [0.7] * 4}, {})
