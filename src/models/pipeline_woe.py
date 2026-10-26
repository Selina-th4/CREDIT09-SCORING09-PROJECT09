"""WOE preprocessing for logistic regression on weight-of-evidence values.

Each string predictor is normalised as in the one-hot branch and gets one bin per element of its
fold-train vocabulary. Each numeric predictor gets the quantile bins of its non-missing fold-train
values, plus a missing bin when the fold-train rows hold a missing value; a value outside the
fold-train range falls into the first or the last bin. The sentinel value of the sentinel
predictor becomes missing first, so its missing bin holds those rows and no indicator is added.
Counts, WOE values and information values come from the unweighted fold-train rows, and the
predictors with the highest information values are kept, one WOE column each.
"""

from __future__ import annotations

from numbers import Integral

import numpy as np
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.preprocessing import KBinsDiscretizer
from sklearn.utils.validation import check_is_fitted

from . import pipeline_common as common

ALPHA = 1.0
DEFAULT_BINS = 10
ALL = "all"

INTERVAL = "interval"
CATEGORY = "category"
MISSING = "missing"

WOE = "woe"
WOE_PREFIX = "woe__"

UNSEEN_CATEGORY = "unseen_category"
MISSING_WITHOUT_SUPPORT = "missing_without_fold_train_missing"
EMPTY_BIN = "empty_bin"
UNSUPPORTED_CASES = (UNSEEN_CATEGORY, MISSING_WITHOUT_SUPPORT, EMPTY_BIN)


class DegenerateFoldError(ValueError):
    """The fold-train labels hold no good row or no bad row."""


def smoothed_distributions(good_counts, bad_counts, alpha=ALPHA):
    """Return the good and the bad distribution over the bins of one predictor.

    Every bin receives the pseudo-counts ``alpha * (1 - bad_rate)`` and ``alpha * bad_rate``, where
    ``bad_rate`` is the bad share of all the counted rows; each distribution sums to 1.
    """
    good = np.asarray(good_counts, dtype=np.float64)
    bad = np.asarray(bad_counts, dtype=np.float64)
    n_good, n_bad = good.sum(), bad.sum()
    if n_good == 0 or n_bad == 0:
        raise DegenerateFoldError("the counted rows must hold both good and bad rows")
    bins = good.size
    bad_rate = n_bad / (n_good + n_bad)
    good_prior = alpha * (1.0 - bad_rate)
    bad_prior = alpha * bad_rate
    return (good + good_prior) / (n_good + bins * good_prior), (bad + bad_prior) / (n_bad + bins * bad_prior)


def woe_and_iv(good_counts, bad_counts, alpha=ALPHA):
    """Return the WOE of each bin, ln(p_good / p_bad), and the information value of the predictor."""
    p_good, p_bad = smoothed_distributions(good_counts, bad_counts, alpha)
    woe = np.log(p_good / p_bad)
    return woe, float(np.sum((p_good - p_bad) * woe))


def _check_top_k(top_k) -> None:
    if top_k == ALL:
        return
    if isinstance(top_k, bool) or not isinstance(top_k, Integral) or top_k < 1:
        raise ValueError(f"top_k must be a positive integer or {ALL!r}, got {top_k!r}")


def _labels(y, rows) -> np.ndarray:
    labels = np.asarray(y)
    if labels.shape != (rows,) or not np.isin(labels, (0, 1)).all():
        raise ValueError("the labels must hold one 0 or 1 per fold-train row")
    labels = labels.astype(np.int64)
    if labels.min() == labels.max():
        raise DegenerateFoldError("the fold-train rows must hold both good and bad rows")
    return labels


class WoePreprocessor(TransformerMixin, BaseEstimator):
    """WOE preprocessing of one fold, fitted on its fold-train rows and labels.

    ``top_k`` is a positive integer or ``"all"``. After ``fit``, ``normaliser_.vocabularies_`` holds
    the category vocabularies, ``discretizers_`` the fitted quantile binning of each numeric
    predictor with a non-missing fold-train value, ``bins_`` the bin table, counts and WOE values of
    every predictor, ``selection_`` the information value, rank and selection of every predictor,
    ``selected_`` the selected predictors in configured order, and ``schema_`` the source predictor
    and kind of every output column, in output order.
    """

    def __init__(
        self,
        numeric_predictors=(),
        string_predictors=(),
        eligible_predictors=(),
        n_bins=DEFAULT_BINS,
        top_k=ALL,
        min_count=common.RARE_MIN_COUNT,
    ):
        self.numeric_predictors = numeric_predictors
        self.string_predictors = string_predictors
        self.eligible_predictors = eligible_predictors
        self.n_bins = n_bins
        self.top_k = top_k
        self.min_count = min_count

    def fit(self, X, y):
        common.check_predictor_columns(self.numeric_predictors, self.string_predictors, self.eligible_predictors)
        _check_top_k(self.top_k)
        labels = _labels(y, len(X))
        frame = self._predictor_frame(X)
        self.normaliser_ = common.CategoryNormaliser(
            columns=list(self.string_predictors), min_count=self.min_count
        ).fit(frame)
        normalised = self.normaliser_.transform(frame)
        self.discretizers_ = {}
        self.bins_ = {}
        for name in self.numeric_predictors:
            self.bins_[name] = self._fit_numeric(name, frame[name], labels)
        for name in self.string_predictors:
            self.bins_[name] = self._fit_string(name, normalised[name], labels)
        self.selection_ = self._selection()
        self.selected_ = [entry["source_predictor"] for entry in self.selection_ if entry["selected"]]
        self.feature_names_out_ = np.array([f"{WOE_PREFIX}{name}" for name in self.selected_], dtype=object)
        self.schema_ = [
            {"transformed_column": f"{WOE_PREFIX}{name}", "source_predictor": name, "kind": WOE, "category": None}
            for name in self.selected_
        ]
        return self

    def transform(self, X):
        return self._mapped(X)[0]

    def count_unsupported(self, X) -> dict:
        """Return how many values of the selected predictors in ``X`` fall into each case without fold-train support."""
        return self._mapped(X)[1]

    def get_feature_names_out(self, input_features=None):
        check_is_fitted(self, "feature_names_out_")
        return self.feature_names_out_

    def _predictor_frame(self, X):
        columns = [*self.numeric_predictors, *self.string_predictors]
        absent = [name for name in columns if name not in X.columns]
        if absent:
            raise ValueError(f"predictor columns absent from the input: {absent}")
        frame = X.loc[:, columns].copy()
        common.check_numeric_values(frame, self.numeric_predictors)
        return common.replace_sentinel(frame)

    def _fit_numeric(self, name, series, labels):
        values = series.to_numpy(dtype=np.float64, na_value=np.nan)
        missing = np.isnan(values)
        codes = np.empty(values.size, dtype=np.int64)
        rows = []
        n_intervals = 0
        if not missing.all():
            present = values[~missing].reshape(-1, 1)
            discretizer = KBinsDiscretizer(n_bins=self.n_bins, encode="ordinal", strategy="quantile", subsample=None)
            discretizer.fit(present)
            self.discretizers_[name] = discretizer
            edges = discretizer.bin_edges_[0]
            n_intervals = int(discretizer.n_bins_[0])
            codes[~missing] = discretizer.transform(present)[:, 0].astype(np.int64)
            rows += [(INTERVAL, float(edges[index]), float(edges[index + 1]), None) for index in range(n_intervals)]
        if missing.any():
            codes[missing] = n_intervals
            rows.append((MISSING, None, None, None))
        return _fitted_bins(name, rows, codes, labels, bins_requested=self.n_bins, bins_actual=n_intervals)

    def _fit_string(self, name, tokens, labels):
        vocabulary = self.normaliser_.vocabularies_[name]
        position = {token: index for index, token in enumerate(vocabulary)}
        values = tokens.to_numpy(dtype=object)
        if not set(values) <= set(vocabulary):
            raise RuntimeError(f"a fold-train value of {name} lies outside its vocabulary")
        codes = np.array([position[value] for value in values], dtype=np.int64)
        rows = [
            (MISSING if token == common.MISSING_TOKEN else CATEGORY, None, None, token) for token in vocabulary
        ]
        return _fitted_bins(name, rows, codes, labels, bins_requested=None, bins_actual=len(vocabulary))

    def _selection(self):
        names = [*self.numeric_predictors, *self.string_predictors]
        # A stable sort keeps predictors with equal information values in their configured order.
        ranked = sorted(names, key=lambda name: -self.bins_[name]["iv"])
        rank = {name: position for position, name in enumerate(ranked, 1)}
        kept = len(names) if self.top_k == ALL else min(self.top_k, len(names))
        return [
            {
                "source_predictor": name,
                "iv": self.bins_[name]["iv"],
                "iv_rank": rank[name],
                "selected": rank[name] <= kept,
                "bins_requested": self.bins_[name]["bins_requested"],
                "bins_actual": self.bins_[name]["bins_actual"],
            }
            for name in names
        ]

    def _mapped(self, X):
        check_is_fitted(self, "selection_")
        frame = self._predictor_frame(X)
        normalised = self.normaliser_.transform(frame)
        counts = dict.fromkeys(UNSUPPORTED_CASES, 0)
        numeric = set(self.numeric_predictors)
        output = np.zeros((len(frame), len(self.selected_)), dtype=np.float64)
        for column, name in enumerate(self.selected_):
            if name in numeric:
                output[:, column] = self._numeric_woe(name, frame[name], counts)
            else:
                output[:, column] = self._string_woe(name, frame[name], normalised[name], counts)
        return output, counts

    def _numeric_woe(self, name, series, counts):
        fitted = self.bins_[name]
        values = series.to_numpy(dtype=np.float64, na_value=np.nan)
        missing = np.isnan(values)
        result = np.zeros(values.size, dtype=np.float64)
        if missing.any():
            if fitted["has_missing_bin"]:
                result[missing] = fitted["woe"][-1]
            else:
                counts[MISSING_WITHOUT_SUPPORT] += int(missing.sum())
        if not missing.all():
            discretizer = self.discretizers_.get(name)
            if discretizer is None:
                raise ValueError(f"numeric predictor {name} has a value but no fold-train value to bin it with")
            codes = discretizer.transform(values[~missing].reshape(-1, 1))[:, 0].astype(np.int64)
            counts[EMPTY_BIN] += int(((fitted["good"][codes] + fitted["bad"][codes]) == 0).sum())
            result[~missing] = fitted["woe"][codes]
        return result

    def _string_woe(self, name, raw, tokens, counts):
        fitted = self.bins_[name]
        position = {token: index for index, token in enumerate(self.normaliser_.vocabularies_[name])}
        values = tokens.to_numpy(dtype=object)
        unknown = values == common.UNKNOWN_TOKEN
        outside = sorted({value for value in values[~unknown] if value not in position})
        if outside:
            raise ValueError(f"string predictor {name} holds values outside every rule: {outside}")
        result = np.zeros(values.size, dtype=np.float64)
        result[~unknown] = fitted["woe"][np.array([position[value] for value in values[~unknown]], dtype=np.int64)]
        missing = raw.isna().to_numpy()
        counts[MISSING_WITHOUT_SUPPORT] += int((unknown & missing).sum())
        counts[UNSEEN_CATEGORY] += int((unknown & ~missing).sum())
        return result


def _fitted_bins(name, rows, codes, labels, bins_requested, bins_actual) -> dict:
    """Count the fold-train rows of each bin and attach the WOE values; ``rows`` describe the bins in order."""
    good = np.bincount(codes[labels == 0], minlength=len(rows))
    bad = np.bincount(codes[labels == 1], minlength=len(rows))
    woe, iv = woe_and_iv(good, bad)
    table = [
        {
            "source_predictor": name,
            "bin_id": index,
            "bin_kind": kind,
            "lower": lower,
            "upper": upper,
            "category": category,
            "good_count": int(good[index]),
            "bad_count": int(bad[index]),
            "woe": float(woe[index]),
        }
        for index, (kind, lower, upper, category) in enumerate(rows)
    ]
    return {
        "table": table,
        "good": good,
        "bad": bad,
        "woe": woe,
        "iv": iv,
        "has_missing_bin": any(kind == MISSING for kind, _, _, _ in rows),
        "bins_requested": bins_requested,
        "bins_actual": bins_actual,
    }
