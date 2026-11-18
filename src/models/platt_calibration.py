"""Platt calibration of out-of-fold scores: the score, the fit, cross-fitting over the outer folds and the final fit.

The calibrated probability is sigmoid(a * s + b). The score s is the raw margin of a model that has one, and for the
forest, which has none, the logit of its probability clipped to [eps, 1 - eps]. The fit is an unpenalised, unweighted
logistic regression of the 0/1 label on s. A fit with a <= 0, or one that does not converge, makes the entry not
selectable; the reason codes say why. Only the columns of the out-of-fold schema are accepted, so no identifier or
other column can reach a fit.
"""

from __future__ import annotations

import warnings
from dataclasses import dataclass

import numpy as np
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression

from . import artifacts

PLATT_FIT = {"penalty": None, "solver": "lbfgs", "tol": 1e-8, "max_iter": 1000}
OOF_COLUMNS = tuple(artifacts.OOF_SCHEMA.names)
READ_COLUMNS = ("fold", "label", "output_kind", "margin", "probability")
SLOPE_NOT_POSITIVE = "platt-slope-not-positive"
NOT_CONVERGED = "platt-not-converged"
REASONS = (SLOPE_NOT_POSITIVE, NOT_CONVERGED)


@dataclass(frozen=True)
class PlattFit:
    """The fitted slope ``a`` and intercept ``b`` of one Platt fit, and whether the solver converged."""

    a: float
    b: float
    converged: bool

    @property
    def reasons(self) -> list:
        found = []
        if not self.a > 0.0:
            found.append(SLOPE_NOT_POSITIVE)
        if not self.converged:
            found.append(NOT_CONVERGED)
        return found


def rf_epsilon(n_trees) -> float:
    """Return 1 / (2T), the clipping bound of the forest probability for a forest of ``n_trees`` trees."""
    if isinstance(n_trees, bool) or not isinstance(n_trees, int) or n_trees < 1:
        raise ValueError("the number of trees must be a positive integer")
    return 1.0 / (2.0 * n_trees)


def checked_frame(frame):
    """Return the read columns of an out-of-fold frame, refused when it holds a column outside the schema or lacks one."""
    extra = sorted(set(frame.columns) - set(OOF_COLUMNS))
    if extra:
        raise ValueError(f"columns outside the out-of-fold schema: {extra}")
    missing = [name for name in READ_COLUMNS if name not in frame.columns]
    if missing:
        raise ValueError(f"out-of-fold columns missing: {missing}")
    return frame.loc[:, list(READ_COLUMNS)]


def platt_scores(frame, eps_rf=None) -> np.ndarray:
    """Return the score s of each row of one entry's out-of-fold frame.

    Every row must have the same output kind: the margin for ``margin_and_probability``, and for ``probability_only``
    the logit of the probability clipped to [``eps_rf``, 1 - ``eps_rf``]. A score that is not finite is refused.
    """
    data = checked_frame(frame)
    kinds = set(data["output_kind"].tolist())
    if len(kinds) != 1:
        raise ValueError("one output kind per entry is required")
    kind = kinds.pop()
    if kind == artifacts.MARGIN_AND_PROBABILITY:
        scores = data["margin"].to_numpy(dtype=np.float64)
    elif kind == artifacts.PROBABILITY_ONLY:
        if eps_rf is None or not 0.0 < eps_rf < 0.5:
            raise ValueError("a clipping bound strictly between 0 and 0.5 is required for probability scores")
        q = np.clip(data["probability"].to_numpy(dtype=np.float64), eps_rf, 1.0 - eps_rf)
        scores = np.log(q) - np.log1p(-q)
    else:
        raise ValueError(f"unknown output kind {kind!r}")
    if not np.isfinite(scores).all():
        raise ValueError("every score must be finite")
    return scores


def _labels(y) -> np.ndarray:
    labels = np.asarray(y)
    if labels.ndim != 1 or not np.isin(labels, (0, 1)).all():
        raise ValueError("labels must be a one-dimensional array of 0 and 1")
    labels = labels.astype(np.int64)
    if labels.sum() == 0 or labels.sum() == labels.size:
        raise ValueError("both classes are required")
    return labels


def fit_platt(s, y, settings=PLATT_FIT) -> PlattFit:
    """Fit sigmoid(a * s + b) to the labels ``y`` by unpenalised, unweighted logistic regression."""
    scores = np.asarray(s, dtype=np.float64)
    labels = _labels(y)
    if scores.shape != labels.shape or not np.isfinite(scores).all():
        raise ValueError("one finite score per label is required")
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", ConvergenceWarning)
        model = LogisticRegression(fit_intercept=True, **settings).fit(scores.reshape(-1, 1), labels)
    converged = not any(issubclass(item.category, ConvergenceWarning) for item in caught)
    limit = settings.get("max_iter")
    if limit is not None and int(np.max(model.n_iter_)) >= limit:
        converged = False
    return PlattFit(a=float(model.coef_[0, 0]), b=float(model.intercept_[0]), converged=converged)


def apply_platt(fit, s) -> np.ndarray:
    """Return sigmoid(a * s + b) for the scores ``s``."""
    z = fit.a * np.asarray(s, dtype=np.float64) + fit.b
    return 0.5 * (1.0 + np.tanh(0.5 * z))


def entry_reasons(fits) -> list:
    """Return the reason codes that make an entry not selectable, from all of its fits, each code once."""
    found = {reason for fit in fits for reason in fit.reasons}
    return [reason for reason in REASONS if reason in found]


def cross_fit(frame, eps_rf=None, settings=PLATT_FIT, fitter=fit_platt) -> dict:
    """Calibrate each outer fold with a fit on the rows of the four other folds.

    Returns the calibrated probability of every row, in the frame's row order, the fit of each fold and the reason
    codes of those fits.
    """
    data = checked_frame(frame)
    scores = platt_scores(frame, eps_rf)
    folds = data["fold"].to_numpy()
    labels = data["label"].to_numpy()
    if set(folds.tolist()) != set(artifacts.FOLDS):
        raise ValueError("each of the five outer folds must hold rows, and no other fold may")
    calibrated = np.empty(scores.size, dtype=np.float64)
    fits = {}
    for fold in artifacts.FOLDS:
        held = folds == fold
        fit = fitter(scores[~held], labels[~held], settings)
        fits[fold] = fit
        calibrated[held] = apply_platt(fit, scores[held])
    return {"calibrated": calibrated, "fits": fits, "reasons": entry_reasons(fits.values())}


def final_fit(frame, eps_rf=None, settings=PLATT_FIT, fitter=fit_platt) -> PlattFit:
    """Fit the final calibrator of an entry on all of its pooled out-of-fold rows."""
    data = checked_frame(frame)
    scores = platt_scores(frame, eps_rf)
    return fitter(scores, data["label"].to_numpy(), settings)
