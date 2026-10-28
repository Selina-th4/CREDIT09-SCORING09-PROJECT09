"""Synthetic tests of the preprocessing steps shared by the one-hot and WOE branches."""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

# Import src from the tree that holds this file, ahead of anything else on sys.path.
TREE_ROOT = Path(__file__).resolve().parents[1]
if sys.path[:1] != [str(TREE_ROOT)]:
    sys.path.insert(0, str(TREE_ROOT))

from src.models import pipeline_common as common  # noqa: E402
from src.models.pipeline_common import (  # noqa: E402
    MISSING_TOKEN,
    RARE_TOKEN,
    RESERVED_TOKENS,
    UNKNOWN_TOKEN,
    CategoryNormaliser,
    ColumnGuardError,
    QuantileClipper,
    ReservedTokenError,
)

ELIGIBLE = ["AMT_CREDIT", "DAYS_EMPLOYED", "NAME_CONTRACT_TYPE"]


def _normaliser(frame):
    return CategoryNormaliser(columns=list(frame.columns)).fit(frame)


@pytest.mark.parametrize(
    ("values", "expected"),
    [
        (["A"] * 60 + ["B"] * 50, ["A", "B"]),
        (["A"] * 60 + ["B"] * 49, ["A", RARE_TOKEN]),
        (["A"] * 60 + ["B"] * 50 + [None] * 3, ["A", "B", MISSING_TOKEN]),
        (["A"] * 60 + ["B"] * 49 + [None] * 3, ["A", MISSING_TOKEN, RARE_TOKEN]),
    ],
)
def test_vocabulary_for_each_combination_of_rare_and_missing_values(values, expected):
    normaliser = _normaliser(pd.DataFrame({"NAME_TYPE_SUITE": values}))
    assert normaliser.vocabularies_["NAME_TYPE_SUITE"] == sorted(expected)


def test_category_counted_below_the_minimum_becomes_rare():
    assert common.RARE_MIN_COUNT == 50
    normaliser = _normaliser(pd.DataFrame({"NAME_TYPE_SUITE": ["Kept"] * 50 + ["Rare"] * 49}))
    assert normaliser.rare_categories_["NAME_TYPE_SUITE"] == ["Rare"]
    output = normaliser.transform(pd.DataFrame({"NAME_TYPE_SUITE": ["Kept", "Rare"]}))
    assert output["NAME_TYPE_SUITE"].tolist() == ["Kept", RARE_TOKEN]


def test_missing_value_maps_by_its_presence_in_fold_train():
    train = pd.DataFrame({"WITH_MISSING": ["A"] * 60 + [None] * 5, "WITHOUT_MISSING": ["A"] * 65})
    valid = pd.DataFrame({"WITH_MISSING": [None, "A"], "WITHOUT_MISSING": [None, "A"]})
    output = _normaliser(train).transform(valid)
    assert output["WITH_MISSING"].tolist() == [MISSING_TOKEN, "A"]
    assert output["WITHOUT_MISSING"].tolist() == [UNKNOWN_TOKEN, "A"]


def test_rare_and_unseen_values_ignore_counts_outside_fold_train():
    train = pd.DataFrame({"OCCUPATION_TYPE": ["Laborers"] * 60 + ["Cooks"] * 10})
    valid = pd.DataFrame({"OCCUPATION_TYPE": ["Cooks"] * 100 + ["Pilots"] * 100 + ["Laborers"]})
    output = _normaliser(train).transform(valid)["OCCUPATION_TYPE"].tolist()
    assert output == [RARE_TOKEN] * 100 + [UNKNOWN_TOKEN] * 100 + ["Laborers"]


def test_normalised_values_stay_in_the_vocabulary_or_unknown():
    rng = np.random.default_rng(42)
    train = pd.DataFrame(
        {"ORGANIZATION_TYPE": rng.choice(["A", "B", "C", "D"], size=400, p=[0.5, 0.3, 0.15, 0.05]).astype(object)}
    )
    train.loc[::17, "ORGANIZATION_TYPE"] = None
    valid = pd.DataFrame({"ORGANIZATION_TYPE": rng.choice(["A", "B", "C", "D", "E", "F"], size=300).astype(object)})
    valid.loc[::11, "ORGANIZATION_TYPE"] = None
    normaliser = _normaliser(train)
    allowed = {*normaliser.vocabularies_["ORGANIZATION_TYPE"], UNKNOWN_TOKEN}
    for frame in (train, valid):
        assert set(normaliser.transform(frame)["ORGANIZATION_TYPE"]) <= allowed


@pytest.mark.parametrize("token", RESERVED_TOKENS)
def test_reserved_token_in_fold_train_raises(token):
    with pytest.raises(ReservedTokenError):
        _normaliser(pd.DataFrame({"NAME_HOUSING_TYPE": ["A"] * 60 + [token]}))


@pytest.mark.parametrize("token", RESERVED_TOKENS)
def test_reserved_token_outside_fold_train_raises(token):
    normaliser = _normaliser(pd.DataFrame({"NAME_HOUSING_TYPE": ["A"] * 60}))
    with pytest.raises(ReservedTokenError):
        normaliser.transform(pd.DataFrame({"NAME_HOUSING_TYPE": ["A", token]}))


def test_category_value_that_is_not_a_string_raises():
    with pytest.raises(ValueError):
        _normaliser(pd.DataFrame({"NAME_HOUSING_TYPE": ["A"] * 60 + [7]}))


def test_normaliser_leaves_its_input_unchanged():
    train = pd.DataFrame({"NAME_HOUSING_TYPE": ["A"] * 60 + ["B"] * 3 + [None]})
    before = train.copy()
    _normaliser(train).transform(train)
    pd.testing.assert_frame_equal(train, before)


def test_sentinel_is_replaced_by_exact_match_only():
    frame = pd.DataFrame(
        {
            "DAYS_EMPLOYED": [365243.0, -120.0, 365242.0, 365244.0, 365243.5, np.nan, 365243.0],
            "DAYS_BIRTH": [365243.0] * 7,
        }
    )
    before = frame.copy()
    result = common.replace_sentinel(frame)
    np.testing.assert_array_equal(
        result["DAYS_EMPLOYED"].to_numpy(), [np.nan, -120.0, 365242.0, 365244.0, 365243.5, np.nan, np.nan]
    )
    np.testing.assert_array_equal(result["DAYS_BIRTH"].to_numpy(), before["DAYS_BIRTH"].to_numpy())
    pd.testing.assert_frame_equal(frame, before)
    integers = common.replace_sentinel(pd.DataFrame({"DAYS_EMPLOYED": [365243, -5]}))
    np.testing.assert_array_equal(integers["DAYS_EMPLOYED"].to_numpy(dtype=np.float64), [np.nan, -5.0])


def test_sentinel_indicator_flags_the_rows_that_held_the_value():
    frame = pd.DataFrame({"DAYS_EMPLOYED": [365243.0, -120.0, np.nan, 365243.5, 365243.0]})
    np.testing.assert_array_equal(common.sentinel_indicator(frame), [1.0, 0.0, 0.0, 0.0, 1.0])


def test_clip_bounds_are_linear_quantiles_of_non_missing_fold_train_values():
    assert common.CLIP_QUANTILES == (0.01, 0.99)
    assert common.CLIP_QUANTILE_METHOD == "linear"
    train = pd.DataFrame({"BUR_DAYS_CREDIT_UPDATE_MAX": np.concatenate([-np.arange(100.0), [np.nan] * 5])})
    low, high = QuantileClipper(columns=["BUR_DAYS_CREDIT_UPDATE_MAX"]).fit(train).bounds_["BUR_DAYS_CREDIT_UPDATE_MAX"]
    assert low == pytest.approx(-98.01, abs=1e-9)
    assert high == pytest.approx(-0.99, abs=1e-9)


def test_clip_applies_fold_train_bounds_and_keeps_missing_values():
    train = pd.DataFrame({"BUR_DAYS_CREDIT_UPDATE_MIN": -np.arange(100.0), "AMT_CREDIT": np.arange(100.0)})
    valid = pd.DataFrame(
        {"BUR_DAYS_CREDIT_UPDATE_MIN": [-5000.0, 10.0, -50.0, np.nan], "AMT_CREDIT": [-5000.0, 1.0e4, 1.0, np.nan]}
    )
    result = QuantileClipper(columns=["BUR_DAYS_CREDIT_UPDATE_MIN"]).fit(train).transform(valid)
    np.testing.assert_allclose(
        result["BUR_DAYS_CREDIT_UPDATE_MIN"].to_numpy(), [-98.01, -0.99, -50.0, np.nan], rtol=0, atol=1e-9
    )
    pd.testing.assert_series_equal(result["AMT_CREDIT"], valid["AMT_CREDIT"])


def test_predictor_without_fold_train_values_gets_no_clip():
    clipper = QuantileClipper(columns=["BUR_DAYS_CREDIT_UPDATE_MEAN"]).fit(
        pd.DataFrame({"BUR_DAYS_CREDIT_UPDATE_MEAN": [np.nan] * 10})
    )
    assert clipper.bounds_ == {}
    valid = pd.DataFrame({"BUR_DAYS_CREDIT_UPDATE_MEAN": [-1.0e6, 1.0e6, np.nan]})
    pd.testing.assert_frame_equal(clipper.transform(valid), valid)


def test_numeric_predictors_are_classified_from_their_non_missing_values():
    frame = pd.DataFrame(
        {
            "AMT_CREDIT": [0.0, 1.0, 2.5, np.nan],
            "FLAG_MIXED": [0.0, 1.0, np.nan, 1.0],
            "FLAG_ZERO": [0.0, np.nan, 0.0, 0.0],
            "FLAG_ONE": [1.0, 1.0, np.nan, 1.0],
            "AMT_EMPTY": [np.nan] * 4,
            "CNT_SMALL": [0.0, 1.0, 2.0, 1.0],
            "FLAG_BOOL": [True, False, True, True],
        }
    )
    assert common.classify_numeric_predictors(frame, list(frame.columns)) == {
        "AMT_CREDIT": common.CONTINUOUS,
        "FLAG_MIXED": common.BINARY,
        "FLAG_ZERO": common.ALL_ZERO,
        "FLAG_ONE": common.ALL_ONE,
        "AMT_EMPTY": common.ALL_MISSING,
        "CNT_SMALL": common.CONTINUOUS,
        "FLAG_BOOL": common.BINARY,
    }


@pytest.mark.parametrize("value", [np.inf, -np.inf])
def test_infinite_numeric_value_raises(value):
    with pytest.raises(ValueError):
        common.check_numeric_values(pd.DataFrame({"AMT_CREDIT": [1.0, value]}), ["AMT_CREDIT"])


def test_numeric_predictor_with_a_text_dtype_raises():
    with pytest.raises(ValueError):
        common.check_numeric_values(pd.DataFrame({"AMT_CREDIT": ["1.0", "2.0"]}), ["AMT_CREDIT"])


@pytest.mark.parametrize("column", ["SK_ID_CURR", "TARGET", "CODE_GENDER"])
def test_column_guard_rejects_key_label_and_gender_columns(column):
    assert column in common.EXCLUDED_COLUMNS
    with pytest.raises(ColumnGuardError):
        common.check_predictor_columns(["AMT_CREDIT", column], ["NAME_CONTRACT_TYPE"], ELIGIBLE + [column])
    with pytest.raises(ColumnGuardError):
        common.check_predictor_columns(["AMT_CREDIT"], [column], ELIGIBLE + [column])


def test_column_guard_rejects_a_predictor_outside_the_eligible_set():
    with pytest.raises(ColumnGuardError):
        common.check_predictor_columns(["AMT_CREDIT", "AMT_ANNUITY"], [], ELIGIBLE)


def test_column_guard_rejects_a_predictor_listed_twice():
    with pytest.raises(ColumnGuardError):
        common.check_predictor_columns(["AMT_CREDIT"], ["AMT_CREDIT"], ELIGIBLE)


def test_column_guard_accepts_eligible_predictors():
    common.check_predictor_columns(["AMT_CREDIT", "DAYS_EMPLOYED"], ["NAME_CONTRACT_TYPE"], ELIGIBLE)
