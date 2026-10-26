"""Fold-level procedure: class weights, resampling of training rows and weighted fits.

Class weights and resampled rows are computed from the labels of the training partition passed in,
and nothing else. Each resampling draws from its own random generator seeded with ``SEED``.
"""

from __future__ import annotations

import numpy as np
from sklearn.pipeline import Pipeline

SEED = 42
# Negative mass to positive mass after weighting or resampling.
CLASS_RATIO = 4

OVERSAMPLING = "oversampling"
UNDERSAMPLING = "undersampling"
RESAMPLING = (OVERSAMPLING, UNDERSAMPLING)


def _class_counts(y):
    labels = np.asarray(y)
    if labels.ndim != 1 or not np.isin(labels, (0, 1)).all():
        raise ValueError("the labels must be a one-dimensional array of 0 and 1")
    labels = labels.astype(np.int64)
    n_positive = int(labels.sum())
    n_negative = labels.size - n_positive
    if n_positive == 0 or n_negative == 0:
        raise ValueError("the training partition must hold both classes")
    return labels, n_negative, n_positive


def class_weights(y) -> np.ndarray:
    """Return the sample weights: 1 for a negative row and n_neg / (4 * n_pos) for a positive row."""
    labels, n_negative, n_positive = _class_counts(y)
    weights = np.ones(labels.size, dtype=np.float64)
    weights[labels == 1] = n_negative / (CLASS_RATIO * n_positive)
    return weights


def oversampled_rows(y, seed=SEED) -> np.ndarray:
    """Return the row positions of the oversampled partition: every row in order, then the drawn positives.

    ``ceil(n_neg / 4) - n_pos`` positives are drawn with replacement.
    """
    labels, n_negative, n_positive = _class_counts(y)
    added = -(-n_negative // CLASS_RATIO) - n_positive
    if added < 0:
        raise ValueError("the partition holds more positives than oversampling to the class ratio allows")
    drawn = np.random.default_rng(seed).choice(np.flatnonzero(labels == 1), size=added, replace=True)
    return np.concatenate([np.arange(labels.size), drawn])


def undersampled_rows(y, seed=SEED) -> np.ndarray:
    """Return the row positions of the undersampled partition, in their original order.

    Every positive is kept and ``min(n_neg, 4 * n_pos)`` negatives are drawn without replacement.
    """
    labels, n_negative, n_positive = _class_counts(y)
    drawn = np.random.default_rng(seed).choice(
        np.flatnonzero(labels == 0), size=min(n_negative, CLASS_RATIO * n_positive), replace=False
    )
    return np.sort(np.concatenate([np.flatnonzero(labels == 1), drawn]))


def resampled_rows(y, mechanism, seed=SEED) -> np.ndarray:
    """Return the row positions of the partition resampled by ``mechanism``."""
    if mechanism == OVERSAMPLING:
        return oversampled_rows(y, seed)
    if mechanism == UNDERSAMPLING:
        return undersampled_rows(y, seed)
    raise ValueError(f"mechanism must be one of {RESAMPLING}, got {mechanism!r}")


def fit_weighted(model, X, y, sample_weight=None):
    """Fit ``model`` on ``X`` and ``y``; ``sample_weight`` reaches only the last step of a pipeline."""
    if sample_weight is None:
        return model.fit(X, y)
    if isinstance(model, Pipeline):
        return model.fit(X, y, **{f"{model.steps[-1][0]}__sample_weight": sample_weight})
    return model.fit(X, y, sample_weight=sample_weight)
