"""Timing projection of the explanation of all Development rows, on a synthetic booster of the locked shape.

The projection multiplies the time per row of the contributions on a synthetic booster with the tree count and depth
of the refit by the Development size, and is reported only as ``fits`` or ``does not fit`` the limit in minutes.
"""

from __future__ import annotations

import time

import numpy as np

from . import tree_shap

FITS, DOES_NOT_FIT = "fits", "does not fit"
SEED = 42


def projected(seconds_per_row, development_size, limit_minutes) -> str:
    """Return ``fits`` when the projected time is within ``limit_minutes``, else ``does not fit``."""
    values = (seconds_per_row, development_size, limit_minutes)
    if any(isinstance(value, bool) or not isinstance(value, (int, float)) or value <= 0 for value in values):
        raise ValueError("the time per row, the size and the limit must be positive numbers")
    return FITS if seconds_per_row * development_size <= limit_minutes * 60.0 else DOES_NOT_FIT


def synthetic_like(tree_count, max_depth, n_columns, n_rows=2000, seed=SEED):
    """Return a booster with ``tree_count`` trees of depth ``max_depth`` fitted on random rows, and those rows."""
    from xgboost import XGBClassifier

    rng = np.random.default_rng(seed)
    matrix = rng.normal(size=(n_rows, n_columns))
    labels = (matrix[:, 0] + rng.normal(size=n_rows) > 0.8).astype(np.int64)
    estimator = XGBClassifier(n_estimators=tree_count, max_depth=max_depth, learning_rate=0.05, tree_method="hist",
                              random_state=seed, n_jobs=1)
    estimator.fit(matrix, labels)
    return estimator, matrix


def seconds_per_row(estimator, matrix) -> float:
    """Return the wall time per row of the contributions over the full tree range of ``estimator``."""
    start = time.perf_counter()
    tree_shap.margin_contributions(estimator, matrix, tree_shap.tree_range(estimator))
    return (time.perf_counter() - start) / matrix.shape[0]
