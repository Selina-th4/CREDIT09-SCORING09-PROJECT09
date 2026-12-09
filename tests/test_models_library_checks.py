"""Synthetic checks of the library behaviour that the model code and the tuning design rely on.

Each check writes its result to a file in the pytest base folder, in fixed word forms with no numeric
character: the check line ends with ``pass`` or ``fail``, and each behaviour line with
``as registered: yes`` or ``as registered: no``. A check passes only when every behaviour holds.
"""

import math
import sys
import time
import warnings
from importlib import metadata
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from optuna import create_study
from optuna.distributions import CategoricalDistribution, FloatDistribution, IntDistribution
from optuna.pruners import NopPruner
from optuna.samplers import RandomSampler, TPESampler
from optuna.trial import TrialState
from sklearn.preprocessing import KBinsDiscretizer

# Import src from the tree that holds this file, ahead of anything else on sys.path.
TREE_ROOT = Path(__file__).resolve().parents[1]
if sys.path[:1] != [str(TREE_ROOT)]:
    sys.path.insert(0, str(TREE_ROOT))

from src.models import artifacts, fold_procedure  # noqa: E402
from src.models.pipeline_onehot import LINEAR, TREE, OneHotPreprocessor  # noqa: E402
from src.models.pipeline_woe import ALL  # noqa: E402

# Each check: its record file stem, its check line and its behaviour lines, all free of numeric characters.
CHECKS = {
    "library-versions": (
        "library versions as pinned",
        ("library versions, each installed version equals its pinned version",),
    ),
    "optuna-search-spaces": (
        "optuna, the registered search spaces under the registered sampler",
        (
            "optuna, every suggestion is recorded with its registered distribution",
            "optuna, every float suggestion lies within its bounds",
            "optuna, every integer suggestion is a whole number within its bounds",
            "optuna, every categorical suggestion is one of its choices",
        ),
    ),
    "optuna-scales": (
        "optuna, the log and integer suggestions of the start-up sampler",
        (
            "optuna, a log-uniform float suggestion is drawn on the log scale within its bounds",
            "optuna, a log-uniform integer suggestion is drawn on the log scale and rounded within its bounds",
            "optuna, a uniform integer suggestion is rounded within its bounds and reaches both of them",
        ),
    ),
    "optuna-caught-failure": (
        "optuna, a failed trial under catch",
        (
            "optuna, a caught exception marks its trial failed and the study goes on",
            "optuna, with failed trials no more trials start than the trial limit",
        ),
    ),
    "optuna-uncaught-exception": (
        "optuna, an exception outside catch",
        ("optuna, an exception outside catch marks its trial failed and stops the study",),
    ),
    "optuna-callback-stop": (
        "optuna, a stop requested by a callback",
        (
            "optuna, a callback receives every finished trial, failed ones included",
            "optuna, a stop requested by a callback starts no further trial",
        ),
    ),
    "optuna-time-limit": (
        "optuna, the time limit of a study",
        (
            "optuna, a trial running when the time limit passes ends normally",
            "optuna, no trial starts after the time limit has passed",
        ),
    ),
    "random-forest-leaf-share": (
        "random forest, a float leaf share with bootstrap and a float max_samples",
        (
            "random forest, the leaf minimums rounded up from the fit rows and from the drawn rows "
            "differ in this check",
            "random forest, every tree of the float leaf share has the nodes, split features, thresholds and children "
            "of the tree with the leaf minimum rounded up from the fit rows",
            "random forest, every leaf of the float leaf share holds as many distinct drawn rows as the matching leaf "
            "with the leaf minimum rounded up from the fit rows",
            "random forest, the trees of the float leaf share differ from those with the leaf minimum rounded up "
            "from the drawn rows",
            "random forest, a float max_samples draws that share of the fit rows for each tree",
            "random forest, every leaf holds at least the leaf minimum of the distinct rows drawn for its tree",
        ),
    ),
    "lightgbm-leaf-minimum": (
        "lightgbm, min_child_samples under bagging with subsample_freq",
        (
            "lightgbm, bagging draws a part of the fit rows for each tree",
            "lightgbm, every leaf holds at least the leaf minimum of the rows bagged for its tree",
            "lightgbm, with class weights every leaf still holds at least the leaf minimum of rows",
            "lightgbm, with every row weighted alike the leaf minimum still counts rows and the trees are unchanged",
        ),
    ),
    "quantile-binning": (
        "quantile binning with repeated quantile edges",
        (
            "quantile binning, repeated quantile edges are removed and fewer bins than requested are reported",
            "quantile binning, every fold-train value falls into one of the reported bins",
            "quantile binning, a constant column gives a single bin",
        ),
    ),
    "lightgbm-bin-sample-seed": (
        "lightgbm, the seed and the bin construction sample",
        (
            "lightgbm, the same seed twice gives identical predictions",
            "lightgbm, with both shares at one and every row in the bin construction sample, "
            "a changed seed leaves the predictions unchanged",
            "lightgbm, with both shares at one and more rows than the bin construction sample, "
            "a changed seed leaves the predictions unchanged",
        ),
    ),
    "importance-logistic-regression": (
        "logistic regression, coefficients by source predictor",
        (
            "logistic regression, the coefficients of class one follow the columns of the fitted matrix "
            "and sum by the column map to their source predictors",
        ),
    ),
    "importance-woe-logistic-regression": (
        "logistic regression on woe, coefficients by selected predictor",
        (
            "logistic regression on woe, one coefficient per selected predictor in column-map order, "
            "negative for an informative predictor",
        ),
    ),
    "importance-random-forest": (
        "random forest, impurity importance by source predictor",
        (
            "random forest, the impurity importances follow the columns of the fitted matrix "
            "and sum by the column map to their source predictors",
        ),
    ),
    "importance-xgboost": (
        "xgboost, total gain by source predictor",
        (
            "xgboost, total gain is given for every column used in a split of the fitted matrix "
            "and sums by the column map to its source predictors",
        ),
    ),
    "importance-lightgbm": (
        "lightgbm, gain by source predictor",
        (
            "lightgbm, gain follows the columns of the fitted matrix "
            "and sums by the column map to its source predictors",
        ),
    ),
}

PINNED_VERSIONS = {
    "scikit-learn": "1.9.0",
    "xgboost": "3.4.1",
    "lightgbm": "4.7.0",
    "optuna": "5.0.0",
    "pandas": "2.2.3",
    "numpy": "2.5.3",
}

# The search spaces in suggestion order: name, kind, low, high, log scale; categorical entries list their choices.
SEARCH_SPACES = {
    "lr": (("C", "float", 1e-4, 1e2, True),),
    "lr_woe": (
        ("C", "float", 1e-4, 1e2, True),
        ("woe_bins", "categorical", (5, 10, 20)),
        ("woe_top_k", "categorical", (50, 100, 200, ALL)),
    ),
    "rf": (
        ("max_features", "float", 0.02, 0.5, True),
        ("min_samples_leaf_share", "float", 5e-5, 5e-3, True),
        ("max_samples", "float", 0.2, 1.0, False),
    ),
    "xgboost": (
        ("max_depth", "int", 3, 10, False),
        ("min_child_weight", "float", 1.0, 200.0, True),
        ("subsample", "float", 0.5, 1.0, False),
        ("colsample_bytree", "float", 0.3, 1.0, False),
    ),
    "lightgbm": (
        ("num_leaves", "int", 15, 255, True),
        ("min_child_samples_share", "float", 5e-5, 5e-3, True),
        ("colsample_bytree", "float", 0.3, 1.0, False),
        ("subsample", "float", 0.5, 1.0, False),
    ),
}
SEARCH_TRIALS = 40
SCALE_TRIALS = 400
# Under log-uniform draws about half of the values lie below the geometric midpoint of the bounds.
LOG_SCALE_BAND = (0.4, 0.6)

TRIAL_SLEEP = 0.5
# Long enough for a second trial to start and short enough for that trial to cross it.
TIME_LIMIT = 0.75

NUMERIC = ["AMT_SIGNAL", "AMT_NOISE", "FLAG_NOISE"]
STRING = ["NAME_SIGNAL", "NAME_NOISE"]
ELIGIBLE = [*NUMERIC, *STRING]
IMPORTANCE_ROWS = 3000
LEAF_SHARE = 5e-3
# A power of two scales every gradient and hessian exactly, so a weight shared by all rows changes a tree only
# where a leaf minimum counted in weight, not in rows, would allow a smaller leaf.
UNIFORM_WEIGHT = 8.0


class IncompleteTrial(Exception):
    """Raised by an objective whose trial cannot complete."""


def _result_lines(check, behaviours):
    """Return the check line and one line per behaviour, in the fixed result forms."""
    lines = [f"{check}: {'pass' if all(behaviours.values()) else 'fail'}"]
    lines += [f"{label}: as registered: {'yes' if held else 'no'}" for label, held in behaviours.items()]
    return lines


def _record(tmp_path_factory, stem, observed):
    """Write the result lines of check ``stem`` to its file in the pytest base folder.

    ``observed`` holds one truth value per behaviour, in the order of the check's labels. Return
    whether every behaviour held.
    """
    check, labels = CHECKS[stem]
    if len(observed) != len(labels):
        raise ValueError(f"check {stem} needs one observation per behaviour")
    behaviours = {label: bool(held) for label, held in zip(labels, observed)}
    path = tmp_path_factory.getbasetemp() / f"library-check-{stem}.txt"
    path.write_text("\n".join(_result_lines(check, behaviours)) + "\n", encoding="utf-8")
    return all(behaviours.values())


def _registered_study(sampler=None):
    """Return an in-memory study with the registered direction, sampler and pruner."""
    if sampler is None:
        sampler = TPESampler(
            seed=42, n_startup_trials=10, n_ei_candidates=24, multivariate=True, group=False, constant_liar=True
        )
    return create_study(direction="maximize", sampler=sampler, pruner=NopPruner())


def _stop_at(limit, seen=None):
    """Return a callback that stops the study once ``limit`` trials have started, whatever their state."""

    def callback(study, trial):
        if seen is not None:
            seen.append(trial.state)
        if len(study.get_trials(deepcopy=False)) >= limit:
            study.stop()

    return callback


def _expected_distribution(entry):
    name, kind = entry[:2]
    if kind == "categorical":
        return CategoricalDistribution(entry[2])
    low, high, log = entry[2:]
    if kind == "int":
        return IntDistribution(low, high, log=log)
    return FloatDistribution(low, high, log=log)


def _position(entry, value):
    """Return where ``value`` lies between the bounds of ``entry``, on its own scale, from 0 to 1."""
    if entry[1] == "categorical":
        return entry[2].index(value) / max(len(entry[2]) - 1, 1)
    low, high, log = entry[2:]
    if log:
        return (math.log(value) - math.log(low)) / (math.log(high) - math.log(low))
    return (value - low) / (high - low)


def _suggest(trial, space):
    """Suggest every parameter of ``space`` in order and return the values."""
    values = {}
    for entry in space:
        name, kind = entry[:2]
        if kind == "categorical":
            values[name] = trial.suggest_categorical(name, entry[2])
        elif kind == "int":
            values[name] = trial.suggest_int(name, entry[2], entry[3], log=entry[4])
        else:
            values[name] = trial.suggest_float(name, entry[2], entry[3], log=entry[4])
    return values


def _same_choice(value, choices):
    return any(value == choice and type(value) is type(choice) for choice in choices)


def _continuous_rows(rows, intercept, seed=42):
    """Return a matrix of four standard normal predictors and labels drawn from a logistic model."""
    rng = np.random.default_rng(seed)
    matrix = rng.normal(size=(rows, 4))
    logits = intercept + matrix @ np.array([1.0, -0.7, 0.4, 0.0])
    labels = (rng.random(rows) < 1.0 / (1.0 + np.exp(-logits))).astype(int)
    return matrix, labels


def _importance_frame():
    """Return predictors with two informative ones, numeric and string, beside noise of the same kinds."""
    rng = np.random.default_rng(42)
    signal = rng.normal(size=IMPORTANCE_ROWS)
    noise = rng.normal(size=IMPORTANCE_ROWS)
    noise[rng.random(IMPORTANCE_ROWS) < 0.1] = np.nan
    flag = (rng.random(IMPORTANCE_ROWS) < 0.5).astype(np.float64)
    name_signal = rng.choice(["low", "mid", "high"], size=IMPORTANCE_ROWS).astype(object)
    name_noise = rng.choice(["p", "q", "r"], size=IMPORTANCE_ROWS).astype(object)
    # Twenty rows of a rare category and some missing values give the noise predictor its reserved tokens.
    name_noise[:20] = "s"
    name_noise[rng.random(IMPORTANCE_ROWS) < 0.05] = None
    logits = -1.0 + 1.5 * signal + 2.0 * (name_signal == "high") - 1.0 * (name_signal == "low")
    labels = (rng.random(IMPORTANCE_ROWS) < 1.0 / (1.0 + np.exp(-logits.astype(np.float64)))).astype(int)
    frame = pd.DataFrame(
        {
            "AMT_SIGNAL": signal,
            "AMT_NOISE": noise,
            "FLAG_NOISE": flag,
            "NAME_SIGNAL": name_signal,
            "NAME_NOISE": name_noise,
        }
    )
    return frame, labels


def _onehot_matrix(branch):
    """Fit the one-hot preprocessing of ``branch`` and return its matrix, the labels and the column map."""
    frame, labels = _importance_frame()
    preprocessor = OneHotPreprocessor(
        numeric_predictors=NUMERIC, string_predictors=STRING, eligible_predictors=ELIGIBLE, branch=branch
    ).fit(frame)
    column_map = artifacts.column_map_rows(preprocessor.schema_, ELIGIBLE)
    return preprocessor.transform(frame), labels, column_map


def _by_source(column_map, values):
    """Sum the absolute value of each column into the source predictor the column map gives it."""
    totals = dict.fromkeys(ELIGIBLE, 0.0)
    for row in column_map:
        totals[row["source_predictor"]] += abs(float(values[row["position"]]))
    return totals


def _signal_leads(totals):
    """Return whether each informative predictor outranks the noise predictor of its own kind."""
    return totals["AMT_SIGNAL"] > totals["AMT_NOISE"] and totals["NAME_SIGNAL"] > totals["NAME_NOISE"]


def _same_structure(first, second):
    """Return whether two fitted trees have the same nodes, split features, thresholds and children."""
    a, b = first.tree_, second.tree_
    return a.node_count == b.node_count and all(
        np.array_equal(getattr(a, name), getattr(b, name))
        for name in ("feature", "threshold", "children_left", "children_right")
    )


def _leaf_rows(tree):
    """Return the number of distinct drawn rows in each leaf of a fitted tree, in node order."""
    return tree.tree_.n_node_samples[tree.tree_.children_left == -1]


def _lightgbm_nodes(model):
    """Yield every node of every tree of a fitted LightGBM model."""
    for tree in model.booster_.dump_model()["tree_info"]:
        stack = [tree["tree_structure"]]
        while stack:
            node = stack.pop()
            yield node
            if "split_index" in node:
                stack += [node["left_child"], node["right_child"]]


def _lightgbm_leaf_counts(model):
    """Return the row count of every leaf, tree by tree."""
    trees = []
    for tree in model.booster_.dump_model()["tree_info"]:
        counts, stack = [], [tree["tree_structure"]]
        while stack:
            node = stack.pop()
            if "split_index" in node:
                stack += [node["left_child"], node["right_child"]]
            else:
                counts.append(int(node["leaf_count"]))
        trees.append(counts)
    return trees


def test_result_lines_use_the_fixed_forms():
    assert _result_lines("a check", {"first": True, "second": True}) == [
        "a check: pass",
        "first: as registered: yes",
        "second: as registered: yes",
    ]
    assert _result_lines("a check", {"first": True, "second": False}) == [
        "a check: fail",
        "first: as registered: yes",
        "second: as registered: no",
    ]
    for stem, (check, labels) in CHECKS.items():
        for text in (stem, check, *labels):
            assert text.isascii()
            assert ":" not in text
            assert not any(character.isnumeric() for character in text)


def test_library_versions_are_the_pinned_versions(tmp_path_factory):
    installed = {name: metadata.version(name) for name in PINNED_VERSIONS}
    assert _record(tmp_path_factory, "library-versions", [installed == PINNED_VERSIONS])


def test_optuna_suggestions_follow_the_registered_search_spaces(tmp_path_factory):
    assert {model: tuple(entry[0] for entry in space) for model, space in SEARCH_SPACES.items()} == fold_procedure.TUNED
    distributions_held, floats_held, integers_held, choices_held = True, True, True, True
    for space in SEARCH_SPACES.values():

        def objective(trial, space=space):
            values = _suggest(trial, space)
            # A smooth objective with its optimum near the upper bounds draws later trials towards them.
            return -sum((_position(entry, values[entry[0]]) - 0.95) ** 2 for entry in space)

        study = _registered_study()
        study.optimize(objective, n_trials=SEARCH_TRIALS)
        for trial in study.trials:
            if trial.state != TrialState.COMPLETE:
                distributions_held = False
                continue
            for entry in space:
                name, kind = entry[:2]
                value = trial.params[name]
                distributions_held &= trial.distributions[name] == _expected_distribution(entry)
                if kind == "categorical":
                    choices_held &= _same_choice(value, entry[2])
                elif kind == "int":
                    integers_held &= type(value) is int and entry[2] <= value <= entry[3]
                else:
                    floats_held &= type(value) is float and entry[2] <= value <= entry[3]
    assert _record(
        tmp_path_factory, "optuna-search-spaces", [distributions_held, floats_held, integers_held, choices_held]
    )


def test_optuna_log_and_integer_suggestions_sample_their_registered_scale(tmp_path_factory):
    study = _registered_study(RandomSampler(seed=42))
    study.optimize(
        lambda trial: (
            trial.suggest_float("C", 1e-4, 1e2, log=True)
            + trial.suggest_int("num_leaves", 15, 255, log=True)
            + trial.suggest_int("max_depth", 3, 10)
        ),
        n_trials=SCALE_TRIALS,
    )
    floats = np.array([trial.params["C"] for trial in study.trials])
    leaves = [trial.params["num_leaves"] for trial in study.trials]
    depths = [trial.params["max_depth"] for trial in study.trials]
    low, high = LOG_SCALE_BAND
    float_midpoint = math.sqrt(1e-4 * 1e2)
    leaf_midpoint = math.sqrt(15 * 255)
    float_held = (
        floats.min() >= 1e-4 and floats.max() <= 1e2 and low <= float(np.mean(floats < float_midpoint)) <= high
    )
    leaf_held = (
        all(type(value) is int and 15 <= value <= 255 for value in leaves)
        and low <= float(np.mean(np.array(leaves) < leaf_midpoint)) <= high
    )
    depth_held = all(type(value) is int for value in depths) and set(depths) == set(range(3, 11))
    assert _record(tmp_path_factory, "optuna-scales", [float_held, leaf_held, depth_held])


def test_optuna_caught_failure_marks_the_trial_failed_and_the_study_continues(tmp_path_factory):
    limit = 6

    def objective(trial):
        value = trial.suggest_float("C", 1e-4, 1e2, log=True)
        if trial.number in (1, 3):
            raise IncompleteTrial("a fold-job of the trial did not complete")
        return value

    study = _registered_study()
    study.optimize(objective, n_trials=limit, catch=(IncompleteTrial,), callbacks=[_stop_at(limit)])
    states = [trial.state for trial in study.trials]
    expected = [TrialState.COMPLETE, TrialState.FAIL, TrialState.COMPLETE, TrialState.FAIL] + [TrialState.COMPLETE] * 2
    assert _record(tmp_path_factory, "optuna-caught-failure", [states == expected, len(states) <= limit])


def test_optuna_exception_outside_catch_stops_the_study(tmp_path_factory):
    limit = 6

    def objective(trial):
        value = trial.suggest_float("C", 1e-4, 1e2, log=True)
        if trial.number == 2:
            raise RuntimeError("an error outside the caught exceptions")
        return value

    study = _registered_study()
    with pytest.raises(RuntimeError):
        study.optimize(objective, n_trials=limit, catch=(IncompleteTrial,), callbacks=[_stop_at(limit)])
    states = [trial.state for trial in study.trials]
    held = states == [TrialState.COMPLETE, TrialState.COMPLETE, TrialState.FAIL]
    assert _record(tmp_path_factory, "optuna-uncaught-exception", [held])


def test_optuna_callback_sees_failed_trials_and_its_stop_starts_no_new_trial(tmp_path_factory):
    limit = 3
    seen = []

    def objective(trial):
        trial.suggest_float("C", 1e-4, 1e2, log=True)
        raise IncompleteTrial("a fold-job of the trial did not complete")

    study = _registered_study()
    study.optimize(objective, n_trials=10, catch=(IncompleteTrial,), callbacks=[_stop_at(limit, seen)])
    states = [trial.state for trial in study.trials]
    assert _record(
        tmp_path_factory,
        "optuna-callback-stop",
        [seen == [TrialState.FAIL] * limit, states == [TrialState.FAIL] * limit],
    )


def test_optuna_time_limit_starts_no_new_trial_and_never_stops_a_running_one(tmp_path_factory):
    def objective(trial):
        value = trial.suggest_float("C", 1e-4, 1e2, log=True)
        time.sleep(TRIAL_SLEEP)
        return value

    study = _registered_study()
    started = time.monotonic()
    study.optimize(objective, n_trials=10, timeout=TIME_LIMIT)
    elapsed = time.monotonic() - started
    trials = study.trials
    # The second trial starts before the time limit and completes after it.
    crossed = (trials[-1].datetime_complete - trials[0].datetime_start).total_seconds()
    running_held = (
        len(trials) == 2
        and all(trial.state == TrialState.COMPLETE for trial in trials)
        and crossed > TIME_LIMIT
        and elapsed > TIME_LIMIT
    )
    no_new_held = len(trials) == 2
    assert _record(tmp_path_factory, "optuna-time-limit", [running_held, no_new_held])


def test_random_forest_float_leaf_share_with_bootstrap_and_float_max_samples(tmp_path_factory):
    train, labels = _continuous_rows(2000, -1.0)
    max_samples = 0.5
    draws = int(max_samples * labels.size)
    fit_rows_minimum = math.ceil(LEAF_SHARE * labels.size)
    draws_minimum = math.ceil(LEAF_SHARE * draws)

    def forest(min_samples_leaf):
        params = {"max_features": 0.5, "min_samples_leaf_share": LEAF_SHARE, "max_samples": max_samples}
        model = fold_procedure.random_forest(params).set_params(n_estimators=20, min_samples_leaf=min_samples_leaf)
        return model.fit(train, labels)

    share_forest = forest(LEAF_SHARE)
    fit_rows_forest = forest(fit_rows_minimum)
    draws_forest = forest(draws_minimum)
    # Trees are compared by structure: the threaded sum of the tree probabilities has no fixed order.
    pairs = list(zip(share_forest.estimators_, fit_rows_forest.estimators_))
    structure_held = all(_same_structure(first, second) for first, second in pairs)
    leaf_rows_held = all(np.array_equal(_leaf_rows(first), _leaf_rows(second)) for first, second in pairs)
    draws_differ = not all(
        _same_structure(first, second) for first, second in zip(share_forest.estimators_, draws_forest.estimators_)
    )
    draws_held = all(drawn.size == draws for drawn in share_forest.estimators_samples_)
    leaf_held = True
    for tree, drawn in zip(share_forest.estimators_, share_forest.estimators_samples_):
        counts = tree.tree_.n_node_samples
        leaves = tree.tree_.children_left == -1
        leaf_held &= counts[0] == np.unique(drawn).size and counts[leaves].min() >= fit_rows_minimum
    assert _record(
        tmp_path_factory,
        "random-forest-leaf-share",
        [fit_rows_minimum != draws_minimum, structure_held, leaf_rows_held, draws_differ, draws_held, leaf_held],
    )


@pytest.mark.xfail(
    strict=True,
    reason="LightGBM applies min_child_samples to a leaf-count estimate computed from the hessians, "
    "so a leaf can hold fewer rows than the minimum; the check passes only if the library counts rows",
)
def test_lightgbm_leaf_minimum_counts_the_bagged_rows_of_each_tree(tmp_path_factory):
    rows = 20000
    train, labels = _continuous_rows(rows, -3.0)
    params = {"num_leaves": 63, "min_child_samples_share": LEAF_SHARE, "subsample": 0.5, "colsample_bytree": 1.0}
    minimum = math.ceil(LEAF_SHARE * rows)

    def fit(sample_weight):
        model = fold_procedure.lightgbm_classifier(params, n_estimators=20, n_fit_rows=rows)
        assert model.get_params()["min_child_samples"] == minimum
        return model.fit(train, labels, sample_weight=sample_weight, categorical_feature=[])

    unweighted = _lightgbm_leaf_counts(fit(None))
    weighted = _lightgbm_leaf_counts(fit(fold_procedure.class_weights(labels)))
    alike = _lightgbm_leaf_counts(fit(np.full(rows, UNIFORM_WEIGHT)))
    bagging_held = all(0 < sum(counts) < rows for counts in unweighted + weighted)
    leaf_held = all(min(counts) >= minimum for counts in unweighted)
    weighted_held = all(min(counts) >= minimum for counts in weighted)
    alike_held = alike == unweighted and all(min(counts) >= minimum for counts in alike)
    assert _record(tmp_path_factory, "lightgbm-leaf-minimum", [bagging_held, leaf_held, weighted_held, alike_held])


def test_quantile_binning_with_repeated_quantile_edges_reports_fewer_bins(tmp_path_factory):
    requested = 10
    values = np.concatenate([np.zeros(600), np.linspace(1.0, 400.0, 400)]).reshape(-1, 1)
    constant = np.full((100, 1), 3.0)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        tied = KBinsDiscretizer(n_bins=requested, encode="ordinal", strategy="quantile", subsample=None).fit(values)
        single = KBinsDiscretizer(n_bins=requested, encode="ordinal", strategy="quantile", subsample=None).fit(constant)
    edges = tied.bin_edges_[0]
    reported = int(tied.n_bins_[0])
    codes = tied.transform(values)[:, 0]
    removed_held = reported < requested and edges.size == reported + 1 and bool(np.all(np.diff(edges) > 0))
    codes_held = bool(np.all(codes == np.round(codes))) and codes.min() >= 0 and codes.max() <= reported - 1
    single_held = int(single.n_bins_[0]) == 1 and bool(np.all(single.transform(constant) == 0))
    assert _record(tmp_path_factory, "quantile-binning", [removed_held, codes_held, single_held])


def test_lightgbm_seed_and_the_bin_construction_sample(tmp_path_factory):
    rows = 2000
    train, labels = _continuous_rows(rows, -1.0)
    valid = np.random.default_rng(7).normal(size=(500, 4))

    def predictions(seed, sample_count):
        params = {"num_leaves": 15, "subsample": 1.0, "colsample_bytree": 1.0}
        model = fold_procedure.lightgbm_classifier(params, n_estimators=30)
        model.set_params(random_state=seed, bin_construct_sample_cnt=sample_count)
        return model.fit(train, labels, categorical_feature=[]).predict_proba(valid)[:, 1]

    all_rows, sampled_rows = 5 * rows, rows // 4
    repeat_held = np.array_equal(predictions(42, sampled_rows), predictions(42, sampled_rows))
    all_rows_held = np.array_equal(predictions(42, all_rows), predictions(43, all_rows))
    sampled_held = np.array_equal(predictions(42, sampled_rows), predictions(43, sampled_rows))
    assert _record(tmp_path_factory, "lightgbm-bin-sample-seed", [repeat_held, all_rows_held, sampled_held])


def test_logistic_regression_coefficients_map_to_the_source_predictors(tmp_path_factory):
    matrix, labels, column_map = _onehot_matrix(LINEAR)
    model = fold_procedure.logistic_regression({"C": 1.0}).fit(matrix, labels)
    coefficients = model.coef_
    held = (
        list(model.classes_) == [0, 1]
        and coefficients.shape == (1, len(column_map))
        and _signal_leads(_by_source(column_map, coefficients[0]))
    )
    assert _record(tmp_path_factory, "importance-logistic-regression", [held])


def test_woe_logistic_regression_coefficients_map_to_the_selected_predictors(tmp_path_factory):
    frame, labels = _importance_frame()
    pipeline = fold_procedure.woe_logistic_regression(
        NUMERIC, STRING, ELIGIBLE, {"C": 1.0, "woe_bins": 10, "woe_top_k": ALL}
    )
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        pipeline.fit(frame, labels)
    column_map = artifacts.column_map_rows(pipeline.named_steps["woe"].schema_, ELIGIBLE)
    coefficients = pipeline.named_steps["lr"].coef_
    by_source = {row["source_predictor"]: coefficients[0][row["position"]] for row in column_map}
    held = (
        coefficients.shape == (1, len(column_map))
        and sorted(by_source) == sorted(ELIGIBLE)
        and by_source["AMT_SIGNAL"] < 0
        and by_source["NAME_SIGNAL"] < 0
    )
    assert _record(tmp_path_factory, "importance-woe-logistic-regression", [held])


def test_random_forest_impurity_importance_maps_to_the_source_predictors(tmp_path_factory):
    matrix, labels, column_map = _onehot_matrix(TREE)
    params = {"max_features": 0.5, "min_samples_leaf_share": LEAF_SHARE, "max_samples": 1.0}
    model = fold_procedure.random_forest(params).set_params(n_estimators=50).fit(matrix, labels)
    importances = model.feature_importances_
    held = (
        importances.shape == (len(column_map),)
        and bool(np.all(importances >= 0))
        and math.isclose(float(importances.sum()), 1.0, rel_tol=1e-9)
        and _signal_leads(_by_source(column_map, importances))
    )
    assert _record(tmp_path_factory, "importance-random-forest", [held])


def test_xgboost_total_gain_maps_to_the_source_predictors(tmp_path_factory):
    matrix, labels, column_map = _onehot_matrix(TREE)
    params = {"max_depth": 4, "min_child_weight": 1.0, "subsample": 1.0, "colsample_bytree": 1.0}
    model = fold_procedure.xgboost_classifier(params, n_estimators=50)
    model.fit(matrix, labels, verbose=False)
    booster = model.get_booster()
    names = list(booster.feature_names or [f"f{index}" for index in range(matrix.shape[1])])
    total = booster.get_score(importance_type="total_gain")
    average = booster.get_score(importance_type="gain")
    splits = booster.get_score(importance_type="weight")
    values = np.zeros(len(names))
    for name, score in total.items():
        values[names.index(name)] = score
    held = (
        booster.num_features() == len(column_map) == len(names)
        and set(total) <= set(names)
        and set(total) == set(average) == set(splits)
        and all(math.isclose(total[name], average[name] * splits[name], rel_tol=1e-5) for name in total)
        and _signal_leads(_by_source(column_map, values))
    )
    assert _record(tmp_path_factory, "importance-xgboost", [held])


def test_lightgbm_gain_maps_to_the_source_predictors(tmp_path_factory):
    matrix, labels, column_map = _onehot_matrix(TREE)
    params = {"num_leaves": 15, "min_child_samples_share": LEAF_SHARE, "subsample": 1.0, "colsample_bytree": 1.0}
    model = fold_procedure.lightgbm_classifier(params, n_estimators=50, n_fit_rows=labels.size)
    model.fit(matrix, labels, categorical_feature=[])
    gain = model.booster_.feature_importance(importance_type="gain")
    split_count = model.booster_.feature_importance(importance_type="split")
    tree_gain = np.zeros(len(column_map))
    tree_splits = np.zeros(len(column_map), dtype=np.int64)
    for node in _lightgbm_nodes(model):
        if "split_index" in node:
            tree_gain[node["split_feature"]] += node["split_gain"]
            tree_splits[node["split_feature"]] += 1
    held = (
        gain.shape == (len(column_map),)
        and np.array_equal(split_count, tree_splits)
        and bool(np.allclose(gain, tree_gain, rtol=1e-6, atol=1e-9))
        and _signal_leads(_by_source(column_map, gain))
    )
    assert _record(tmp_path_factory, "importance-lightgbm", [held])
