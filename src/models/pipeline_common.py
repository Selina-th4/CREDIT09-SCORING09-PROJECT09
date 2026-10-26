"""Preprocessing steps shared by the one-hot and WOE branches.

Every quantity learned from data is fitted on the fold-train rows given to ``fit``.
The sentinel replacement and the sentinel indicator are fixed rules fitted on nothing.
"""

from __future__ import annotations

from collections import Counter

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.utils.validation import check_is_fitted

MISSING_TOKEN = "__MISSING__"
RARE_TOKEN = "__RARE__"
UNKNOWN_TOKEN = "__UNKNOWN__"
RESERVED_TOKENS = (MISSING_TOKEN, RARE_TOKEN, UNKNOWN_TOKEN)
RARE_MIN_COUNT = 50

KEY_COLUMN = "SK_ID_CURR"
LABEL_COLUMN = "TARGET"
GENDER_COLUMN = "CODE_GENDER"
EXCLUDED_COLUMNS = (KEY_COLUMN, LABEL_COLUMN, GENDER_COLUMN)

SENTINEL_PREDICTOR = "DAYS_EMPLOYED"
SENTINEL_VALUE = 365243
SENTINEL_INDICATOR = "DAYS_EMPLOYED_EQ_365243"

CLIPPED_PREDICTORS = (
    "BUR_DAYS_CREDIT_UPDATE_MAX",
    "BUR_DAYS_CREDIT_UPDATE_MEAN",
    "BUR_DAYS_CREDIT_UPDATE_MIN",
)
CLIP_QUANTILES = (0.01, 0.99)
CLIP_QUANTILE_METHOD = "linear"

CONTINUOUS = "continuous"
BINARY = "binary"
ALL_ZERO = "all_zero"
ALL_ONE = "all_one"
ALL_MISSING = "all_missing"


class ReservedTokenError(ValueError):
    """A raw category value equals one of the reserved tokens."""


class ColumnGuardError(ValueError):
    """A predictor list names a column that cannot be a predictor."""


def check_predictor_columns(numeric_predictors, string_predictors, eligible_predictors) -> None:
    """Reject key, label and gender columns, repeated predictors and predictors outside the eligible set."""
    predictors = [*numeric_predictors, *string_predictors]
    excluded = sorted(set(predictors) & set(EXCLUDED_COLUMNS))
    if excluded:
        raise ColumnGuardError(f"key, label or gender column listed as a predictor: {excluded}")
    repeated = sorted(name for name, count in Counter(predictors).items() if count > 1)
    if repeated:
        raise ColumnGuardError(f"predictor listed more than once: {repeated}")
    ineligible = sorted(set(predictors) - set(eligible_predictors))
    if ineligible:
        raise ColumnGuardError(f"predictor outside the eligible set: {ineligible}")


def check_numeric_values(frame: pd.DataFrame, columns) -> None:
    """Reject a numeric predictor with a non-numeric dtype or an infinite value; NaN marks a missing value."""
    for column in columns:
        series = frame[column]
        if not pd.api.types.is_numeric_dtype(series):
            raise ValueError(f"numeric predictor {column} has a non-numeric dtype")
        if np.isinf(series.to_numpy(dtype=np.float64, na_value=np.nan)).any():
            raise ValueError(f"numeric predictor {column} holds an infinite value")


def _sentinel_rows(frame: pd.DataFrame) -> np.ndarray:
    return (frame[SENTINEL_PREDICTOR] == SENTINEL_VALUE).to_numpy(dtype=bool, na_value=False)


def replace_sentinel(frame: pd.DataFrame) -> pd.DataFrame:
    """Return a copy of ``frame`` in which the sentinel value of the sentinel predictor is NaN.

    Only an exact match is replaced, and nothing is learned from the rows given.
    """
    result = frame.copy()
    if SENTINEL_PREDICTOR in result.columns:
        result[SENTINEL_PREDICTOR] = result[SENTINEL_PREDICTOR].mask(_sentinel_rows(result))
    return result


def sentinel_indicator(frame: pd.DataFrame) -> np.ndarray:
    """Return 1.0 for the rows whose raw sentinel predictor equals the sentinel value, 0.0 otherwise."""
    return _sentinel_rows(frame).astype(np.float64)


def classify_numeric_predictors(frame: pd.DataFrame, columns) -> dict:
    """Classify each numeric predictor from its non-missing values in ``frame``.

    A predictor whose values are all 0 or 1 is binary, and so is one with no non-missing
    value; ``all_zero``, ``all_one`` and ``all_missing`` mark the constant binary cases.
    """
    kinds = {}
    for column in columns:
        values = frame[column].to_numpy(dtype=np.float64, na_value=np.nan)
        present = values[~np.isnan(values)]
        if present.size == 0:
            kinds[column] = ALL_MISSING
        elif not np.isin(present, (0.0, 1.0)).all():
            kinds[column] = CONTINUOUS
        elif (present == 0.0).all():
            kinds[column] = ALL_ZERO
        elif (present == 1.0).all():
            kinds[column] = ALL_ONE
        else:
            kinds[column] = BINARY
    return kinds


class QuantileClipper(TransformerMixin, BaseEstimator):
    """Clip columns to quantile bounds of their non-missing fold-train values.

    A column with no non-missing value in the fold-train rows gets no bounds and is left as it is.
    Missing values stay missing; columns not listed are returned unchanged.
    """

    def __init__(self, columns=(), quantiles=CLIP_QUANTILES, method=CLIP_QUANTILE_METHOD):
        self.columns = columns
        self.quantiles = quantiles
        self.method = method

    def fit(self, X, y=None):
        self.bounds_ = {}
        for column in self.columns:
            values = X[column].to_numpy(dtype=np.float64, na_value=np.nan)
            present = values[~np.isnan(values)]
            if present.size:
                low, high = np.quantile(present, self.quantiles, method=self.method)
                self.bounds_[column] = (float(low), float(high))
        return self

    def transform(self, X):
        check_is_fitted(self, "bounds_")
        result = X.copy()
        for column, (low, high) in self.bounds_.items():
            result[column] = result[column].clip(lower=low, upper=high)
        return result


def _category_values(frame: pd.DataFrame, column: str) -> pd.Series:
    values = frame[column]
    present = values[values.notna()]
    if present.isin(RESERVED_TOKENS).any():
        raise ReservedTokenError(f"a raw value of {column} equals a reserved token")
    if not all(isinstance(value, str) for value in present):
        raise ValueError(f"string predictor {column} holds a value that is not a string")
    return values


class CategoryNormaliser(TransformerMixin, BaseEstimator):
    """Map raw string categories onto the vocabulary learned from the fold-train rows.

    A category counted fewer than ``min_count`` times in the fold-train rows becomes the rare
    token. A missing value becomes the missing token when the fold-train rows hold a missing
    value and the unknown token otherwise; a value never seen in the fold-train rows becomes the
    unknown token. Counts of the rows being transformed are never used. ``transform`` returns
    the listed columns only.
    """

    def __init__(self, columns=(), min_count=RARE_MIN_COUNT):
        self.columns = columns
        self.min_count = min_count

    def fit(self, X, y=None):
        self.vocabularies_ = {}
        self.rare_categories_ = {}
        for column in self.columns:
            values = _category_values(X, column)
            counts = values.value_counts(dropna=True)
            # A categorical dtype also lists unused categories, which were never seen.
            counts = counts[counts > 0]
            is_rare = (counts < self.min_count).to_numpy()
            rare = sorted(counts.index[is_rare])
            vocabulary = set(counts.index[~is_rare])
            if rare:
                vocabulary.add(RARE_TOKEN)
            if values.isna().any():
                vocabulary.add(MISSING_TOKEN)
            self.rare_categories_[column] = rare
            self.vocabularies_[column] = sorted(vocabulary)
        return self

    def transform(self, X):
        check_is_fitted(self, "vocabularies_")
        result = pd.DataFrame(index=X.index)
        for column in self.columns:
            values = _category_values(X, column)
            vocabulary = self.vocabularies_[column]
            raw = values.to_numpy(dtype=object)
            kept = values.isin([token for token in vocabulary if token not in RESERVED_TOKENS]).to_numpy()
            rare = values.isin(self.rare_categories_[column]).to_numpy()
            missing = values.isna().to_numpy()
            mapped = np.full(len(raw), UNKNOWN_TOKEN, dtype=object)
            mapped[kept] = raw[kept]
            mapped[rare] = RARE_TOKEN
            mapped[missing] = MISSING_TOKEN if MISSING_TOKEN in vocabulary else UNKNOWN_TOKEN
            if not set(mapped) <= {*vocabulary, UNKNOWN_TOKEN}:
                raise RuntimeError(f"a normalised value of {column} lies outside its vocabulary")
            result[column] = mapped
        return result
