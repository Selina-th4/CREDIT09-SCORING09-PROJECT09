"""Fold-level procedure: estimators, class weights, resampling and the booster fit with early stopping.

Class weights and resampled rows are computed from the labels of the training partition passed in,
and nothing else. Each resampling draws from its own random generator seeded with ``SEED``. A
booster stops early on one stratified inner split of the fold-train, its stop is confirmed from a
record of the library's own early-stopping logic, and it is refit on the whole fold-train with the
rounds found; the inner-fit model and its scores never leave ``fit_booster_fold``.
"""

from __future__ import annotations

import json
import math

import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedShuffleSplit
from sklearn.pipeline import Pipeline

from .pipeline_woe import ALL, DEFAULT_BINS, WoePreprocessor

SEED = 42
# Negative mass to positive mass after weighting or resampling.
CLASS_RATIO = 4

CLASS_WEIGHTING = "class_weighting"
OVERSAMPLING = "oversampling"
UNDERSAMPLING = "undersampling"
RESAMPLING = (OVERSAMPLING, UNDERSAMPLING)

N_MAX = 5000
PATIENCE = 100
INNER_VALIDATION_SHARE = 0.1
N_JOBS = 8
# A forest sums the probabilities of its trees in the order its threads finish, so it predicts with one thread.
FOREST_PREDICTION_JOBS = 1
# The scikit-learn wrapper's default, written out; LightGBM reads it as its bin construction sample size.
BIN_CONSTRUCTION_SAMPLE = 200000
STOPPING_METRIC = "auc"
XGBOOST = "xgboost"
LIGHTGBM = "lightgbm"
EVALUATION_NAMES = {XGBOOST: "validation_0", LIGHTGBM: "inner_valid"}
EARLY_STOPPING_PARAMETERS = ("early_stopping_rounds", "early_stopping_round", "early_stopping", "n_iter_no_change")

CONFIRMED = "confirmed"
NOT_CONFIRMED = "N_max reached without a confirmed stop"
INCONSISTENT = "inconsistent stop record"
# What a fold-job without a confirmed stop blocks, by the kind of run it belongs to.
UNCONFIRMED_SCOPE = {
    "timing": "the fold-job is BLOCKED and the timing run halts",
    "trial": "the fold-job is BLOCKED and the trial is incomplete, never T",
    "configuration": "the configuration has no complete OOF and is BLOCKED",
    "scoring": "the scoring job is BLOCKED and the run is not scored",
    "final_refit": "a BLOCKED fold blocks the final refit",
}

# The tuned parameters of each model, under their study names.
TUNED = {
    "lr": ("C",),
    "lr_woe": ("C", "woe_bins", "woe_top_k"),
    "rf": ("max_features", "min_samples_leaf_share", "max_samples"),
    XGBOOST: ("max_depth", "min_child_weight", "subsample", "colsample_bytree"),
    LIGHTGBM: ("num_leaves", "min_child_samples_share", "colsample_bytree", "subsample"),
}
# The parameters whose library default U uses, under the estimator names; LR + WOE takes none from the library.
U_LIBRARY_PARAMETERS = {
    "lr": ("C",),
    "rf": ("max_features", "min_samples_leaf", "max_samples"),
    XGBOOST: ("max_depth", "min_child_weight", "subsample", "colsample_bytree", "learning_rate"),
    LIGHTGBM: ("num_leaves", "min_child_samples", "subsample", "colsample_bytree", "learning_rate"),
}
# The forest's library default max_samples=None draws as many rows as the fit holds for each tree: this share of them.
FULL_BOOTSTRAP_SHARE = 1.0
# The other name under which the configuration of an XGBoost booster may hold a parameter.
XGBOOST_CONFIGURATION_ALIASES = {"learning_rate": "eta"}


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


def training_rows(y, weighting=None):
    """Return the row positions and the sample weights of a fit on the partition with labels ``y``."""
    labels = np.asarray(y)
    if weighting is None:
        return np.arange(labels.size), None
    if weighting == CLASS_WEIGHTING:
        return np.arange(labels.size), class_weights(labels)
    return resampled_rows(labels, weighting), None


def predict_positive(model, X) -> np.ndarray:
    """Return the probability of class 1 that ``model`` gives each row of ``X``.

    A random forest, alone or as the last step of a pipeline, predicts with one thread; its thread count is
    restored afterwards, so a later fit keeps its own.
    """
    estimator = model.steps[-1][1] if isinstance(model, Pipeline) else model
    if not isinstance(estimator, RandomForestClassifier):
        return model.predict_proba(X)[:, 1]
    threads = estimator.get_params()["n_jobs"]
    estimator.set_params(n_jobs=FOREST_PREDICTION_JOBS)
    try:
        return model.predict_proba(X)[:, 1]
    finally:
        estimator.set_params(n_jobs=threads)


def raw_margin(model, estimator, X):
    """Return the raw margin, the log-odds before the logistic link, that the fitted ``estimator`` of ``model`` gives
    each row of ``X``, or None for the forest, which has none."""
    if model == "rf":
        return None
    if model == XGBOOST:
        return np.asarray(estimator.predict(X, output_margin=True), dtype=np.float64)
    if model == LIGHTGBM:
        return np.asarray(estimator.predict(X, raw_score=True), dtype=np.float64)
    return np.asarray(estimator.decision_function(X), dtype=np.float64)


def fit_once(model, X_train, y_train, X_valid, class_weighting=False):
    """Fit ``model`` once on the whole fold-train and return it with its predictions for the validation rows."""
    weights = class_weights(y_train) if class_weighting else None
    fitted = fit_weighted(model, X_train, y_train, weights)
    return fitted, predict_positive(fitted, X_valid)


def _tuned(model, params):
    """Return the tuned parameters given for ``model``; a parameter left out keeps its default."""
    tuned = dict(params or {})
    unknown = sorted(set(tuned) - set(TUNED[model]))
    if unknown:
        raise ValueError(f"parameters not tuned for {model}: {unknown}")
    return tuned


def logistic_regression(params=None) -> LogisticRegression:
    """Return the registered L2 logistic regression; ``C`` keeps the library default unless tuned."""
    return LogisticRegression(
        l1_ratio=0.0, solver="lbfgs", max_iter=2000, tol=1e-4, fit_intercept=True, class_weight=None,
        **_tuned("lr", params),
    )


def woe_logistic_regression(numeric_predictors, string_predictors, eligible_predictors, params=None) -> Pipeline:
    """Return the WOE preprocessing followed by the registered logistic regression.

    Without tuned values the pipeline uses C = 1.0, ten bins and every predictor.
    """
    tuned = _tuned("lr_woe", params)
    woe = WoePreprocessor(
        numeric_predictors=list(numeric_predictors),
        string_predictors=list(string_predictors),
        eligible_predictors=list(eligible_predictors),
        n_bins=tuned.get("woe_bins", DEFAULT_BINS),
        top_k=tuned.get("woe_top_k", ALL),
    )
    return Pipeline([("woe", woe), ("lr", logistic_regression({"C": tuned.get("C", 1.0)}))])


def random_forest(params=None) -> RandomForestClassifier:
    """Return the registered random forest; a tuned parameter left out keeps the library default."""
    tuned = _tuned("rf", params)
    settings = {
        "bootstrap": True,
        "n_estimators": 500,
        "criterion": "gini",
        "max_depth": None,
        "min_samples_split": 2,
        "min_weight_fraction_leaf": 0.0,
        "max_leaf_nodes": None,
        "ccp_alpha": 0.0,
        "class_weight": None,
        "oob_score": False,
        "warm_start": False,
        "random_state": SEED,
        "n_jobs": N_JOBS,
    }
    if "max_features" in tuned:
        settings["max_features"] = tuned["max_features"]
    if "min_samples_leaf_share" in tuned:
        settings["min_samples_leaf"] = tuned["min_samples_leaf_share"]
    if "max_samples" in tuned:
        settings["max_samples"] = tuned["max_samples"]
    return RandomForestClassifier(**settings)


def xgboost_classifier(params=None, baseline=False, n_estimators=N_MAX, callbacks=None):
    """Return the registered XGBoost classifier; ``baseline`` keeps the library default learning rate."""
    # The boosters are imported where they are used, so that a process loads only the one it fits.
    from xgboost import XGBClassifier

    settings = {
        "n_estimators": n_estimators,
        "eval_metric": STOPPING_METRIC,
        "objective": "binary:logistic",
        "booster": "gbtree",
        "tree_method": "hist",
        "device": "cpu",
        "max_bin": 256,
        "reg_lambda": 1.0,
        "reg_alpha": 0.0,
        "gamma": 0.0,
        "missing": np.nan,
        "enable_categorical": False,
        "random_state": SEED,
        "n_jobs": N_JOBS,
        **_tuned(XGBOOST, params),
    }
    if not baseline:
        settings["learning_rate"] = 0.05
    if callbacks is not None:
        settings["callbacks"] = callbacks
    return XGBClassifier(**settings)


def lightgbm_classifier(params=None, baseline=False, n_estimators=N_MAX, n_fit_rows=None):
    """Return the registered LightGBM classifier for a fit on ``n_fit_rows`` rows.

    The tuned leaf-size share becomes ``ceil(share * n_fit_rows)``; ``baseline`` keeps the library
    default learning rate.
    """
    from lightgbm import LGBMClassifier

    tuned = _tuned(LIGHTGBM, params)
    share = tuned.pop("min_child_samples_share", None)
    settings = {
        "n_estimators": n_estimators,
        "subsample_freq": 1,
        "metric": STOPPING_METRIC,
        "objective": "binary",
        "boosting_type": "gbdt",
        "max_depth": -1,
        "reg_lambda": 0.0,
        "reg_alpha": 0.0,
        "min_child_weight": 1e-3,
        "min_split_gain": 0.0,
        "max_bin": 255,
        "use_missing": True,
        "zero_as_missing": False,
        "random_state": SEED,
        # Seeds the row sample that the histogram bins are built from, apart from random_state.
        "data_random_seed": SEED,
        "subsample_for_bin": BIN_CONSTRUCTION_SAMPLE,
        "n_jobs": N_JOBS,
        "deterministic": True,
        "force_col_wise": True,
        "verbosity": -1,
        **tuned,
    }
    if share is not None:
        if n_fit_rows is None:
            raise ValueError("the leaf-size share needs the number of rows of the fit")
        settings["min_child_samples"] = math.ceil(share * n_fit_rows)
    if not baseline:
        settings["learning_rate"] = 0.05
    return LGBMClassifier(**settings)


def _booster_configuration_values(estimator, names) -> dict:
    """Return ``names`` from the saved configuration of a fitted XGBoost booster, which holds each value as text.

    Every part of the configuration that holds all of them must give the same values.
    """
    found, pending = [], [json.loads(estimator.get_booster().save_config())]
    while pending:
        item = pending.pop()
        if isinstance(item, list):
            pending.extend(item)
        elif isinstance(item, dict):
            texts = {name: item.get(name, item.get(XGBOOST_CONFIGURATION_ALIASES.get(name, name))) for name in names}
            if all(isinstance(text, str) for text in texts.values()):
                found.append(texts)
            pending.extend(item.values())
    if not found or any(texts != found[0] for texts in found):
        raise ValueError("the configuration of the fitted booster does not give one value of each parameter")
    return {name: int(text) if name == "max_depth" else float(text) for name, text in found[0].items()}


def u_library_defaults(model, estimator) -> dict:
    """Return the values that U of ``model`` takes from the library, read from its fitted ``estimator``.

    XGBoost's come from the configuration of the fitted booster, since its wrapper leaves them unset; the others
    from the parameters of the fitted estimator, the forest's ``max_samples`` of None as ``FULL_BOOTSTRAP_SHARE``.
    LR + WOE takes no value from the library. A value that stays unknown raises, so none is recorded as missing.
    """
    if model not in U_LIBRARY_PARAMETERS:
        return {}
    names = U_LIBRARY_PARAMETERS[model]
    if model == XGBOOST:
        values = _booster_configuration_values(estimator, names)
    else:
        params = estimator.get_params()
        values = {name: params[name] for name in names}
    if model == "rf" and values["max_samples"] is None:
        values["max_samples"] = FULL_BOOTSTRAP_SHARE
    if any(value is None for value in values.values()):
        raise ValueError(f"a value that U of {model} takes from the library is unknown")
    return values


def inner_split(y):
    """Return the sorted inner-fit and inner-validation positions of one stratified split of the fold-train."""
    labels = np.asarray(y)
    split = StratifiedShuffleSplit(n_splits=1, test_size=INNER_VALIDATION_SHARE, random_state=SEED)
    fit_rows, valid_rows = next(split.split(np.zeros((labels.size, 1)), labels))
    return np.sort(fit_rows), np.sort(valid_rows)


def _xgboost_stop_recorder(patience):
    from xgboost.callback import EarlyStopping

    class StopRecorder(EarlyStopping):
        """XGBoost's early-stopping callback, recording each stop signal it returns; never a score."""

        def __init__(self):
            super().__init__(
                rounds=patience, metric_name=STOPPING_METRIC, data_name=EVALUATION_NAMES[XGBOOST],
                maximize=True, save_best=False, min_delta=0.0,
            )
            self.records = []

        def after_iteration(self, model, epoch, evals_log):
            stop = super().after_iteration(model, epoch, evals_log)
            if stop:
                self.records.append({
                    "iteration": epoch + self.starting_round,
                    "best_iteration": int(model.attr("best_iteration")),
                    "metric": self.metric_name,
                    "data": self.data,
                })
            return stop

    return StopRecorder()


class _LightGBMStopRecorder:
    """LightGBM's early-stopping callback, wrapped to record each stop it raises; never a score."""

    def __init__(self, patience):
        import lightgbm

        self._callback = lightgbm.early_stopping(
            stopping_rounds=patience, first_metric_only=True, verbose=False, min_delta=0.0
        )
        self._stop = lightgbm.callback.EarlyStopException
        self.order = self._callback.order
        self.before_iteration = self._callback.before_iteration
        self.stopping_rounds = self._callback.stopping_rounds
        self.records = []

    @property
    def enabled(self):
        return self._callback.enabled

    def __call__(self, env):
        try:
            self._callback(env)
        except self._stop as stop:
            self.records.append({
                "iteration": env.iteration,
                "best_iteration": stop.best_iteration,
                "metric": self._callback.first_metric,
                "data": env.evaluation_result_list[0].dataset_name,
            })
            raise


def _stop_callback_states(library, callbacks):
    """Return (enabled, patience) for each early-stopping callback among ``callbacks``."""
    if library == XGBOOST:
        from xgboost.callback import EarlyStopping

        return [(cb.rounds > 0, cb.rounds) for cb in callbacks if isinstance(cb, EarlyStopping)]
    return [(bool(cb.enabled), cb.stopping_rounds) for cb in callbacks if hasattr(cb, "stopping_rounds")]


def _early_stopping_parameters(estimator):
    params = estimator.get_params()
    return sorted(name for name in EARLY_STOPPING_PARAMETERS if params.get(name) is not None)


def confirm_stop(
    library, records, *, n_run, n_best, evaluated_metrics, stop_callbacks, early_stopping_parameters, n_max,
    patience=PATIENCE,
):
    """Return the status of an inner fit from the stop records of the library's early-stopping logic.

    ``n_best`` is the round count the library attribute gives, ``stop_callbacks`` the (enabled,
    patience) pair of each early-stopping callback of the fit. Round counts alone never confirm a
    stop.
    """
    if stop_callbacks != [(True, patience)] or early_stopping_parameters:
        return INCONSISTENT
    if not records:
        return NOT_CONFIRMED if n_run == n_max else INCONSISTENT
    if len(records) != 1:
        return INCONSISTENT
    record = records[0]
    # LightGBM raises the same exception on its last iteration whether or not its stop condition held.
    if library == LIGHTGBM and record["iteration"] == n_max - 1:
        return NOT_CONFIRMED
    consistent = (
        n_run == record["iteration"] + 1 <= n_max
        and n_best == record["best_iteration"] + 1
        and n_run - n_best == patience
        and record["metric"] == STOPPING_METRIC
        and record["data"] == EVALUATION_NAMES[library]
        and list(evaluated_metrics) == [STOPPING_METRIC]
    )
    return CONFIRMED if consistent else INCONSISTENT


def check_refit_rounds(estimator, n_best):
    """Return whether the refit is set to exactly the confirmed number of rounds."""
    return estimator.get_params()["n_estimators"] == n_best


def _xgboost_best_rounds(model):
    try:
        return model.best_iteration + 1
    except AttributeError:
        return None


def fit_booster_fold(
    library, X_train, y_train, X_valid, *, context, params=None, baseline=False, weighting=None, n_max=N_MAX,
    patience=PATIENCE,
):
    """Fit one booster fold-job by early stopping on the inner split and a refit, and return its record.

    ``X_train`` and ``X_valid`` are the preprocessed fold-train and validation matrices; ``weighting``
    is None, ``"class_weighting"`` or a resampling mechanism. Class weights come from the fold-train
    counts for both fits; a resampling is applied to the inner-fit rows, then to the whole fold-train
    for the refit. Without a confirmed stop there is no refit and the record names what the fold-job
    blocks in ``context``. The record holds no early-stopping score and not the inner-fit model.
    """
    if library not in EVALUATION_NAMES:
        raise ValueError(f"library must be one of {tuple(EVALUATION_NAMES)}, got {library!r}")
    if context not in UNCONFIRMED_SCOPE:
        raise ValueError(f"context must be one of {tuple(UNCONFIRMED_SCOPE)}, got {context!r}")
    X_train = np.asarray(X_train, dtype=np.float64)
    X_valid = np.asarray(X_valid, dtype=np.float64)
    labels = np.asarray(y_train)
    fit_rows, valid_rows = inner_split(labels)
    if weighting == CLASS_WEIGHTING:
        inner_rows, inner_weights = fit_rows, class_weights(labels)[fit_rows]
    else:
        positions, inner_weights = training_rows(labels[fit_rows], weighting)
        inner_rows = fit_rows[positions]
    evaluation = [(X_train[valid_rows], labels[valid_rows])]
    if library == XGBOOST:
        recorder = _xgboost_stop_recorder(patience)
        inner = xgboost_classifier(params, baseline, n_max, callbacks=[recorder])
        inner.fit(X_train[inner_rows], labels[inner_rows], sample_weight=inner_weights, eval_set=evaluation,
                  verbose=False)
        callbacks = inner.get_params()["callbacks"]
        n_run = inner.get_booster().num_boosted_rounds()
        n_best = _xgboost_best_rounds(inner)
        evaluated = list(inner.evals_result().get(EVALUATION_NAMES[XGBOOST], {}))
    else:
        recorder = _LightGBMStopRecorder(patience)
        callbacks = [recorder]
        inner = lightgbm_classifier(params, baseline, n_max, n_fit_rows=inner_rows.size)
        inner.fit(X_train[inner_rows], labels[inner_rows], sample_weight=inner_weights, eval_set=evaluation,
                  eval_names=[EVALUATION_NAMES[LIGHTGBM]], callbacks=callbacks, categorical_feature=[])
        # The scikit-learn wrapper keeps the model only up to the best iteration, so the rounds run are counted from
        # LightGBM's own record of the inner-validation evaluations, by length only.
        n_run = len(inner.evals_result_[EVALUATION_NAMES[LIGHTGBM]][STOPPING_METRIC])
        n_best = int(inner.best_iteration_)
        evaluated = list(inner.evals_result_.get(EVALUATION_NAMES[LIGHTGBM], {}))
    status = confirm_stop(
        library, recorder.records, n_run=n_run, n_best=n_best, evaluated_metrics=evaluated,
        stop_callbacks=_stop_callback_states(library, callbacks),
        early_stopping_parameters=_early_stopping_parameters(inner), n_max=n_max, patience=patience,
    )
    del inner
    fold = {
        "status": status,
        "scope": None,
        "n_run": n_run,
        "n_best": n_best,
        "stop_records": [dict(record) for record in recorder.records],
        "evaluated_metrics": evaluated,
        "inner_fit_rows": fit_rows,
        "inner_valid_rows": valid_rows,
        "inner_rows_supplied": int(inner_rows.size),
        "refit_rows_supplied": None,
        "model": None,
        "oof": None,
    }
    if status == CONFIRMED:
        refit_rows, refit_weights = training_rows(labels, weighting)
        if library == XGBOOST:
            refit = xgboost_classifier(params, baseline, n_estimators=n_best)
        else:
            refit = lightgbm_classifier(params, baseline, n_estimators=n_best, n_fit_rows=refit_rows.size)
        if check_refit_rounds(refit, n_best):
            if library == XGBOOST:
                refit.fit(X_train[refit_rows], labels[refit_rows], sample_weight=refit_weights, verbose=False)
            else:
                refit.fit(X_train[refit_rows], labels[refit_rows], sample_weight=refit_weights, categorical_feature=[])
            fold.update(refit_rows_supplied=int(refit_rows.size), model=refit, oof=refit.predict_proba(X_valid)[:, 1])
        else:
            status = INCONSISTENT
    if status != CONFIRMED:
        fold.update(status=status, scope=UNCONFIRMED_SCOPE[context])
    return fold
