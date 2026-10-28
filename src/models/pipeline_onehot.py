"""One-hot preprocessing for logistic regression and for the tree models.

The ``linear`` branch clips the bureau update-day predictors, imputes numeric predictors with
the fold-train median, standardises the continuous ones, leaves the 0/1 ones unscaled and adds
missing indicators. The ``tree`` branch passes numeric predictors through with NaN and adds the
sentinel indicator. Both branches encode each string predictor with its own one-hot encoder over
the normalised fold-train vocabulary, and both return a dense float64 matrix.
"""

from __future__ import annotations

import numpy as np
from scipy import sparse
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.compose import ColumnTransformer
from sklearn.impute import MissingIndicator, SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.utils.validation import check_is_fitted

from . import pipeline_common as common

LINEAR = "linear"
TREE = "tree"
BRANCHES = (LINEAR, TREE)

NUMERIC = "numeric"
MISSING_INDICATOR = "missing_indicator"
ONE_HOT = "one_hot"

ENCODER_PREFIX = "onehot_"


def build_category_encoder(vocabulary) -> OneHotEncoder:
    """Return the encoder of one string predictor; the unknown token is declared and dropped."""
    return OneHotEncoder(
        categories=[[*vocabulary, common.UNKNOWN_TOKEN]],
        drop=[common.UNKNOWN_TOKEN],
        handle_unknown="error",
        sparse_output=False,
        dtype=np.float64,
    )


def require_dense(matrix):
    """Return ``matrix``, or raise if it is sparse: missing values reach the forests only in a dense matrix."""
    if sparse.issparse(matrix):
        raise TypeError("a dense matrix is required, but a sparse matrix was given")
    return matrix


def _median_imputer() -> SimpleImputer:
    return SimpleImputer(strategy="median", keep_empty_features=True)


class OneHotPreprocessor(TransformerMixin, BaseEstimator):
    """One-hot preprocessing of one fold, fitted on its fold-train rows.

    ``branch`` is ``"linear"`` for logistic regression and ``"tree"`` for the forest and the
    boosters. After ``fit``, ``numeric_kinds_`` (linear only) holds the class of each numeric
    predictor, ``clipper_.bounds_`` (linear only) the clip bounds, ``normaliser_.vocabularies_``
    the category vocabularies, and ``schema_`` the source predictor, kind and category of every
    output column, in output order.
    """

    def __init__(
        self,
        numeric_predictors=(),
        string_predictors=(),
        eligible_predictors=(),
        branch=LINEAR,
        min_count=common.RARE_MIN_COUNT,
    ):
        self.numeric_predictors = numeric_predictors
        self.string_predictors = string_predictors
        self.eligible_predictors = eligible_predictors
        self.branch = branch
        self.min_count = min_count

    def fit(self, X, y=None):
        if self.branch not in BRANCHES:
            raise ValueError(f"branch must be one of {BRANCHES}, got {self.branch!r}")
        common.check_predictor_columns(self.numeric_predictors, self.string_predictors, self.eligible_predictors)
        frame = self._predictor_frame(X)
        if self.branch == LINEAR:
            clipped = [name for name in common.CLIPPED_PREDICTORS if name in self.numeric_predictors]
            self.clipper_ = common.QuantileClipper(columns=clipped).fit(frame)
            frame = self.clipper_.transform(frame)
            self.numeric_kinds_ = common.classify_numeric_predictors(frame, self.numeric_predictors)
        self.normaliser_ = common.CategoryNormaliser(
            columns=list(self.string_predictors), min_count=self.min_count
        ).fit(frame)
        self.column_transformer_ = self._column_transformer().fit(self._normalised(frame))
        self.feature_names_out_ = self.column_transformer_.get_feature_names_out()
        self.schema_ = self._schema()
        return self

    def transform(self, X):
        check_is_fitted(self, "column_transformer_")
        frame = self._predictor_frame(X)
        if self.branch == LINEAR:
            frame = self.clipper_.transform(frame)
        output = self.column_transformer_.transform(self._normalised(frame))
        return np.asarray(require_dense(output), dtype=np.float64)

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
        # The tree indicator is read from the raw values, before the sentinel becomes NaN.
        indicator = None
        if self.branch == TREE and common.SENTINEL_PREDICTOR in self.numeric_predictors:
            indicator = common.sentinel_indicator(frame)
        frame = common.replace_sentinel(frame)
        if indicator is not None:
            frame[common.SENTINEL_INDICATOR] = indicator
        return frame

    def _normalised(self, frame):
        if not self.string_predictors:
            return frame
        normalised = self.normaliser_.transform(frame)
        result = frame.copy()
        for column in self.string_predictors:
            result[column] = normalised[column].to_numpy()
        return result

    def _column_transformer(self) -> ColumnTransformer:
        numeric = list(self.numeric_predictors)
        transformers = []
        if self.branch == LINEAR:
            continuous = [name for name in numeric if self.numeric_kinds_[name] == common.CONTINUOUS]
            binary = [name for name in numeric if self.numeric_kinds_[name] != common.CONTINUOUS]
            if continuous:
                scaled = Pipeline([("impute", _median_imputer()), ("scale", StandardScaler())])
                transformers.append(("continuous", scaled, continuous))
            if binary:
                transformers.append(("binary", _median_imputer(), binary))
            if numeric:
                indicator = MissingIndicator(features="missing-only", error_on_new=False)
                transformers.append(("missing", indicator, numeric))
        else:
            if numeric:
                transformers.append(("numeric", "passthrough", numeric))
            if common.SENTINEL_PREDICTOR in numeric:
                transformers.append(("sentinel", "passthrough", [common.SENTINEL_INDICATOR]))
        for name in self.string_predictors:
            encoder = build_category_encoder(self.normaliser_.vocabularies_[name])
            transformers.append((f"{ENCODER_PREFIX}{name}", encoder, [name]))
        return ColumnTransformer(
            transformers,
            remainder="drop",
            sparse_threshold=0,
            verbose_feature_names_out=True,
        )

    def _schema(self) -> list:
        sources = []
        for name, fitted, columns in self.column_transformer_.transformers_:
            if name == "remainder":
                continue
            if name == "missing":
                sources += [(columns[index], MISSING_INDICATOR, None) for index in fitted.features_]
            elif name == "sentinel":
                sources.append((common.SENTINEL_PREDICTOR, MISSING_INDICATOR, None))
            elif name.startswith(ENCODER_PREFIX):
                categories = [str(value) for value in fitted.categories_[0] if value != common.UNKNOWN_TOKEN]
                sources += [(columns[0], ONE_HOT, category) for category in categories]
            else:
                sources += [(column, NUMERIC, None) for column in columns]
        names = [str(name) for name in self.feature_names_out_]
        if len(names) != len(sources):
            raise RuntimeError("the output columns do not match the fitted transformers")
        return [
            {"transformed_column": name, "source_predictor": source, "kind": kind, "category": category}
            for name, (source, kind, category) in zip(names, sources)
        ]
