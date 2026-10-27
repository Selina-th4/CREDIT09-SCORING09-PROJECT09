"""Synthetic study of the repeatability of fold-jobs under the registered model settings.

Each study fits fold-jobs of one model on synthetic rows and writes its results to a file in the pytest
base folder, in fixed word forms with no numeric character. A check line ends with ``pass`` or ``fail``.
A comparison of two prediction vectors gives ``identical`` or the decimal exponent, in words, of the
smallest power of ten covering their largest difference, and whether that difference lies above the
largest tolerance a repeated run can be given. The peak resident memory of a fold-job child is given as
the band letter of its ratio to the memory estimate of the dense matrices. A study passes only when
every check gives its expected outcome; a check line ``fail`` with no comparison line means that a
fold-job gave no predictions.
"""

import functools
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from threadpoolctl import threadpool_limits

# Import src from the tree that holds this file, ahead of anything else on sys.path.
TREE_ROOT = Path(__file__).resolve().parents[1]
if sys.path[:1] != [str(TREE_ROOT)]:
    sys.path.insert(0, str(TREE_ROOT))

from src.models import artifacts, fold_procedure, runner  # noqa: E402
from src.models import pipeline_common as common  # noqa: E402
from src.models.pipeline_onehot import LINEAR, TREE, OneHotPreprocessor  # noqa: E402

KEY = common.KEY_COLUMN
LABEL = common.LABEL_COLUMN
NUMERIC = ["AMT_SIGNAL", "AMT_NOISE", "FLAG_SIGNAL", common.SENTINEL_PREDICTOR]
STRING = ["NAME_SIGNAL", "NAME_NOISE"]
ELIGIBLE = NUMERIC + STRING
FOLD = 0
DEVELOPMENT_ROWS = 5000
FIRST_IDENTIFIER = 100000
# Fold-train rows of two categories of NAME_SIGNAL: the first is kept under the registered rare-category minimum and
# becomes rare under the changed minimum; the second is rare under both.
KEPT_THEN_RARE_ROWS = 72
RARE_ROWS = 30
CHANGED_MIN_COUNT = 100
CHANGED_BINS = 5
CHANGED_SEED = fold_procedure.SEED + 1
# The estimator constructors whose random_state the seed check changes; the inner split and resampling keep theirs.
SEEDED_CONSTRUCTORS = ("logistic_regression", "random_forest", "xgboost_classifier", "lightgbm_classifier")
SHARES_BELOW_ONE = {"subsample": 0.8, "colsample_bytree": 0.8}
# A leaf minimum above one row keeps class fractions in the leaves, so the forest averages non-integer values.
FOREST_SHARES = {"max_features": 0.3, "min_samples_leaf_share": 2e-3, "max_samples": 0.5}
# LightGBM builds its histogram bins from a sample of this many rows unless told otherwise.
BIN_CONSTRUCTION_SAMPLE = 200000
LARGE_DEVELOPMENT_ROWS = 300000
LIMIT = runner.MAX_RERUN_TOLERANCE
BYTES_PER_VALUE = np.dtype(np.float64).itemsize
# Upper bound of the ratio of peak memory to the estimate for each band letter; a larger ratio is band G.
MEMORY_BANDS = ((0.25, "A"), (0.5, "B"), (0.75, "C"), (1.0, "D"), (1.5, "E"), (2.0, "F"))
NUMBER_WORDS = (
    "zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten",
    "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen", "twenty",
)

IDENTICAL = "identical"
DIFFERS = "differs"
DIAGNOSTIC = "diagnostic"
# Each check: its label in the result lines and the outcome it expects; the seed check takes its outcome from the
# setting.
CHECKS = {
    "same_process": ("check one, twice in one process", IDENTICAL),
    "two_processes": ("check two, two processes with eight threads", IDENTICAL),
    "threads": ("check three, one thread against eight threads", DIAGNOSTIC),
    "prediction_order": ("check four a, the validation rows in another order at prediction", IDENTICAL),
    "training_order": ("check four b, the fold-train rows in another order", DIAGNOSTIC),
    "seed": ("check five, only the estimator seed changed", None),
    "preprocessing": ("check six, the preprocessing changed", DIFFERS),
}
FITTED_ROWS_CHECK = "check five, the same rows reach every fitted step"
PROCESSES = ("first process", "second process")
# Each setting: its label, the model, the tuned parameters, the library-default booster learning rate, and the
# outcome of the seed check, a difference only where the estimator draws rows or columns at random.
SETTINGS = {
    "logistic-regression": [("logistic regression, library defaults", runner.LR, {}, False, IDENTICAL)],
    "woe-logistic-regression": [("logistic regression on woe", runner.LR_WOE, {}, False, IDENTICAL)],
    "random-forest": [
        ("random forest, library defaults", runner.RF, {}, False, DIFFERS),
        ("random forest, float leaf share and float row share", runner.RF, FOREST_SHARES, False, DIFFERS),
    ],
    "xgboost": [
        ("xgboost, library defaults, both shares at one", fold_procedure.XGBOOST, {}, True, IDENTICAL),
        ("xgboost, both shares below one", fold_procedure.XGBOOST, SHARES_BELOW_ONE, False, DIFFERS),
    ],
    "lightgbm": [
        ("lightgbm, library defaults, both shares at one", fold_procedure.LIGHTGBM, {}, True, IDENTICAL),
        ("lightgbm, both shares below one", fold_procedure.LIGHTGBM, SHARES_BELOW_ONE, False, DIFFERS),
    ],
    "lightgbm-bin-construction-sample": [
        (
            "lightgbm, library defaults, both shares at one, more fold-train rows than the bin construction sample",
            fold_procedure.LIGHTGBM, {}, True, IDENTICAL,
        ),
    ],
}


def _difference_words(largest):
    """Return ``identical``, or the decimal exponent of the smallest power of ten covering ``largest`` in words."""
    if largest == 0.0:
        return "identical"
    exponent = math.ceil(math.log10(largest))
    # The parsed literal is the correctly rounded power of ten, so the boundary cases do not depend on pow.
    while float(f"1e{exponent - 1}") >= largest:
        exponent -= 1
    while float(f"1e{exponent}") < largest:
        exponent += 1
    if exponent < -20:
        words = "below minus twenty"
    elif exponent > 5:
        words = "above plus five"
    elif exponent == 0:
        words = "zero"
    else:
        words = ("minus " if exponent < 0 else "plus ") + NUMBER_WORDS[abs(exponent)]
    return f"largest difference exponent: {words}"


def _memory_band(peak, estimate):
    """Return the band letter of the ratio of a peak memory to its estimate."""
    ratio = peak / estimate
    return next((letter for upper, letter in MEMORY_BANDS if ratio < upper), "G")


def _comparison(lines, prefix, expected, first, second):
    """Append the result lines of one comparison of two prediction vectors; return whether it gave ``expected``."""
    if first is None or second is None or np.shape(first) != np.shape(second):
        lines.append(f"{prefix}: fail")
        return False
    largest = float(np.max(np.abs(np.asarray(first, dtype=np.float64) - np.asarray(second, dtype=np.float64))))
    if not math.isfinite(largest):
        lines.append(f"{prefix}: fail")
        return False
    held = {IDENTICAL: largest == 0.0, DIFFERS: largest > 0.0, DIAGNOSTIC: True}[expected]
    lines += [
        f"{prefix}: {'pass' if held else 'fail'}",
        f"{prefix}: {_difference_words(largest)}",
        f"{prefix}: above the limit: {'yes' if largest > LIMIT else 'no'}",
    ]
    return held


def _development(rows):
    """Return synthetic Development rows in a fixed order and the outer fold of each row.

    Exactly ``KEPT_THEN_RARE_ROWS`` fold-train rows of the studied fold hold the category ``c`` of NAME_SIGNAL, which
    raises the chance of a positive label, and ``RARE_ROWS`` hold the category ``d``.
    """
    rng = np.random.default_rng(42)
    folds = rng.permutation(np.arange(rows) % len(artifacts.FOLDS))
    signal = rng.normal(size=rows)
    noise = rng.normal(size=rows)
    noise[rng.random(rows) < 0.1] = np.nan
    flag = (rng.random(rows) < 0.3).astype(np.float64)
    days = -rng.integers(1, 5000, rows).astype(np.float64)
    days[rng.random(rows) < 0.15] = float(common.SENTINEL_VALUE)
    name = rng.choice(np.array(["a", "b"], dtype=object), size=rows, p=[0.6, 0.4])
    name[rng.random(rows) < 0.05] = None
    present = np.array([value is not None for value in name])
    in_fold_train = folds != FOLD
    for part, kept, rare in (
        (in_fold_train, KEPT_THEN_RARE_ROWS, RARE_ROWS),
        (~in_fold_train, KEPT_THEN_RARE_ROWS // 4, RARE_ROWS // 4),
    ):
        chosen = rng.choice(np.flatnonzero(part & present), kept + rare, replace=False)
        name[chosen[:kept]] = "c"
        name[chosen[kept:]] = "d"
    logits = -1.5 + signal + 0.8 * flag + 1.5 * (name == "c") + 0.6 * (name == "a") + rng.normal(size=rows)
    frame = pd.DataFrame(
        {
            KEY: np.arange(FIRST_IDENTIFIER, FIRST_IDENTIFIER + rows, dtype=np.int64),
            "AMT_SIGNAL": signal,
            "AMT_NOISE": noise,
            "FLAG_SIGNAL": flag,
            common.SENTINEL_PREDICTOR: days,
            "NAME_SIGNAL": name,
            "NAME_NOISE": rng.choice(np.array(["p", "q"], dtype=object), size=rows),
        }
    )
    frame[LABEL] = (rng.random(rows) < 1.0 / (1.0 + np.exp(-logits.astype(np.float64)))).astype(np.int64)
    return frame, folds


def _fold(rows=DEVELOPMENT_ROWS):
    development, folds = _development(rows)
    return runner.split_fold(development, folds, FOLD)


def _configurations():
    predictors = {
        "numeric_predictors": NUMERIC, "string_predictors": STRING, "eligible_predictors": ELIGIBLE,
        "excluded_sources": [],
    }
    return {"U": predictors, "T": predictors}


def _spec(model, params, baseline):
    """Return the fold-job specification: a U job for library defaults, a tuning-trial job for tuned values."""
    tuned = bool(params)
    job = {
        "job_kind": "trial" if tuned else "u", "model": model, "configuration": "T" if tuned else "U", "fold": FOLD,
        "params": dict(params), "baseline": baseline,
    }
    return runner.fold_job_spec(job, _configurations(), Path("unused-run-directory"), tuned)


def _fit(spec, train, valid, threads=runner.THREADS):
    """Fit one fold-job in this process, with BLAS and OpenMP limited to ``threads`` as in a fold-job child."""
    with threadpool_limits(limits=threads):
        return runner.fit_fold_job(spec, train, valid)


def _in_two_orders(spec, fold):
    """Return the predictions of one fit for the validation rows passed once in their order and once in another order
    in the same call, both in the original row order."""
    rows = len(fold.valid)
    order = np.random.default_rng(42).permutation(rows)
    doubled = pd.concat([fold.valid, fold.valid.iloc[order]], ignore_index=True)
    predictions = _fit(spec, fold.train, doubled).predictions
    if predictions is None:
        return None, None
    reordered = np.empty(rows)
    reordered[order] = predictions[rows:]
    return predictions[:rows], reordered


def _memory_estimate(spec, fold):
    """Return the memory estimate of a fold-job: its fold-train and validation rows times the columns of its
    transformed matrix times the bytes of a float64 value."""
    if spec["model"] == runner.LR_WOE:
        preprocessor = fold_procedure.woe_logistic_regression(
            spec["numeric_predictors"], spec["string_predictors"], spec["eligible_predictors"], spec["params"]
        ).named_steps["woe"]
        preprocessor.fit(fold.train, fold.train[LABEL].to_numpy())
    else:
        preprocessor = OneHotPreprocessor(
            numeric_predictors=list(spec["numeric_predictors"]),
            string_predictors=list(spec["string_predictors"]),
            eligible_predictors=list(spec["eligible_predictors"]),
            branch=LINEAR if spec["model"] == runner.LR else TREE,
        ).fit(fold.train)
    columns = preprocessor.transform(fold.train).shape[1]
    return (len(fold.train) + len(fold.valid)) * columns * BYTES_PER_VALUE


def _with_seed(constructor, seed):
    """Return ``constructor`` with the estimator it builds set to ``random_state=seed``."""

    @functools.wraps(constructor)
    def build(*args, **kwargs):
        return constructor(*args, **kwargs).set_params(random_state=seed)

    return build


def _setting_study(lines, setting, fold, monkeypatch, work_directory, checks):
    """Run the listed checks of one setting, append their result lines and return whether each gave its outcome."""
    label, model, params, baseline, seed_outcome = setting
    spec = _spec(model, params, baseline)
    held = []

    def compare(check, first, second, outcome=None):
        name, expected = CHECKS[check]
        held.append(_comparison(lines, f"{label}, {name}", outcome or expected, first, second))

    base = _fit(spec, fold.train, fold.valid)
    if "same_process" in checks:
        compare("same_process", base.predictions, _fit(spec, fold.train, fold.valid).predictions)
    if "two_processes" in checks:
        # Both children get the same work directory, and so the same environment.
        work_directory.mkdir()
        outcomes = [
            runner.run_fold_job(spec, fold, code_root=TREE_ROOT, work_directory=work_directory) for _ in PROCESSES
        ]
        compare("two_processes", outcomes[0].values, outcomes[1].values)
        estimate = _memory_estimate(spec, fold)
        for process, outcome in zip(PROCESSES, outcomes):
            prefix = f"{label}, {CHECKS['two_processes'][0]}, {process}"
            if outcome.entry["child"] is not None:
                band = _memory_band(outcome.entry["child"]["peak_memory_bytes"], estimate)
                lines.append(f"{prefix}, as the child reports it: peak memory band: {band}")
            band = _memory_band(outcome.entry["peak_memory_bytes_seen_by_parent"], estimate)
            lines.append(f"{prefix}, as the parent sees it: peak memory band: {band}")
    if "threads" in checks:
        with monkeypatch.context() as patch:
            patch.setattr(fold_procedure, "N_JOBS", 1)
            single = _fit(spec, fold.train, fold.valid, threads=1)
        compare("threads", base.predictions, single.predictions)
    if "prediction_order" in checks:
        compare("prediction_order", *_in_two_orders(spec, fold))
    if "training_order" in checks:
        order = np.random.default_rng(42).permutation(len(fold.train))
        permuted = fold.train.iloc[order].reset_index(drop=True)
        compare("training_order", base.predictions, _fit(spec, permuted, fold.valid).predictions)
    if "seed" in checks:
        with monkeypatch.context() as patch:
            for name in SEEDED_CONSTRUCTORS:
                patch.setattr(fold_procedure, name, _with_seed(getattr(fold_procedure, name), CHANGED_SEED))
            seeded = _fit(spec, fold.train, fold.valid)
        compare("seed", base.predictions, seeded.predictions, seed_outcome)
        # Equal fitted-step records show that the inner split and the resampling kept their seed.
        same_rows = seeded.record["fitted_steps"] == base.record["fitted_steps"]
        lines.append(f"{label}, {FITTED_ROWS_CHECK}: {'pass' if same_rows else 'fail'}")
        held.append(same_rows)
    if "preprocessing" in checks:
        if model == runner.LR_WOE:
            changed = _fit(_spec(model, {**params, "woe_bins": CHANGED_BINS}, baseline), fold.train, fold.valid)
        else:
            with monkeypatch.context() as patch:
                patch.setattr(
                    runner, "OneHotPreprocessor", functools.partial(OneHotPreprocessor, min_count=CHANGED_MIN_COUNT)
                )
                changed = _fit(spec, fold.train, fold.valid)
        compare("preprocessing", base.predictions, changed.predictions)
    return held


def _study(tmp_path_factory, tmp_path, monkeypatch, stem, fold=None, checks=tuple(CHECKS)):
    """Run the checks of every setting of ``stem``, write their result lines and require every expected outcome."""
    fold = _fold() if fold is None else fold
    lines, held = [], []
    try:
        for position, setting in enumerate(SETTINGS[stem]):
            held += _setting_study(lines, setting, fold, monkeypatch, tmp_path / f"work-{position}", checks)
    finally:
        path = tmp_path_factory.getbasetemp() / f"determinism-study-{stem}.txt"
        path.write_text("".join(f"{line}\n" for line in lines), encoding="utf-8")
    assert held and all(held)


def test_result_labels_hold_no_numeric_character():
    texts = [*SETTINGS, *PROCESSES, FITTED_ROWS_CHECK, *(name for name, _ in CHECKS.values())]
    texts += [setting[0] for settings in SETTINGS.values() for setting in settings]
    for text in texts:
        assert text.isascii() and ":" not in text
        assert not any(character.isnumeric() for character in text)


@pytest.mark.parametrize(
    "largest, words",
    [
        (0.0, "identical"),
        (1e-16, "largest difference exponent: minus sixteen"),
        (2e-16, "largest difference exponent: minus fifteen"),
        (1e-9, "largest difference exponent: minus nine"),
        (1.5e-9, "largest difference exponent: minus eight"),
        (1.0, "largest difference exponent: zero"),
        (3.0, "largest difference exponent: plus one"),
        (1e-25, "largest difference exponent: below minus twenty"),
        (1e7, "largest difference exponent: above plus five"),
    ],
)
def test_difference_words_use_the_fixed_result_form(largest, words):
    assert _difference_words(largest) == words


@pytest.mark.parametrize(
    "ratio, letter",
    [(0.1, "A"), (0.25, "B"), (0.5, "C"), (0.75, "D"), (1.0, "E"), (1.5, "F"), (2.0, "G"), (40.0, "G")],
)
def test_memory_band_follows_the_ratio_to_the_estimate(ratio, letter):
    assert _memory_band(ratio * 1000.0, 1000.0) == letter


def test_comparison_lines_use_the_fixed_forms():
    lines = []
    values = np.array([0.25, 0.5])
    shifted = values + 2e-9
    outcomes = [
        _comparison(lines, "a setting, a check", IDENTICAL, values, values.copy()),
        _comparison(lines, "a setting, a check", IDENTICAL, values, shifted),
        _comparison(lines, "a setting, a check", DIFFERS, values, shifted),
        _comparison(lines, "a setting, a check", DIAGNOSTIC, values, None),
    ]
    assert outcomes == [True, False, True, False]
    assert lines == [
        "a setting, a check: pass",
        "a setting, a check: identical",
        "a setting, a check: above the limit: no",
        "a setting, a check: fail",
        "a setting, a check: largest difference exponent: minus eight",
        "a setting, a check: above the limit: yes",
        "a setting, a check: pass",
        "a setting, a check: largest difference exponent: minus eight",
        "a setting, a check: above the limit: yes",
        "a setting, a check: fail",
    ]


def test_fold_train_holds_a_category_that_only_the_changed_minimum_makes_rare():
    counts = _fold().train["NAME_SIGNAL"].value_counts()
    assert counts[["a", "b"]].min() >= CHANGED_MIN_COUNT
    assert common.RARE_MIN_COUNT <= counts["c"] < CHANGED_MIN_COUNT and counts["d"] < common.RARE_MIN_COUNT


def test_logistic_regression_determinism_study(tmp_path_factory, tmp_path, monkeypatch):
    _study(tmp_path_factory, tmp_path, monkeypatch, "logistic-regression")


def test_woe_logistic_regression_determinism_study(tmp_path_factory, tmp_path, monkeypatch):
    _study(tmp_path_factory, tmp_path, monkeypatch, "woe-logistic-regression")


def test_random_forest_determinism_study(tmp_path_factory, tmp_path, monkeypatch):
    _study(tmp_path_factory, tmp_path, monkeypatch, "random-forest")


def test_xgboost_determinism_study(tmp_path_factory, tmp_path, monkeypatch):
    _study(tmp_path_factory, tmp_path, monkeypatch, "xgboost")


def test_lightgbm_determinism_study(tmp_path_factory, tmp_path, monkeypatch):
    _study(tmp_path_factory, tmp_path, monkeypatch, "lightgbm")


def test_lightgbm_seed_with_more_fold_train_rows_than_the_bin_construction_sample(
    tmp_path_factory, tmp_path, monkeypatch
):
    fold = _fold(LARGE_DEVELOPMENT_ROWS)
    inner_rows, _ = fold_procedure.inner_split(fold.train[LABEL].to_numpy())
    assert inner_rows.size > BIN_CONSTRUCTION_SAMPLE
    _study(
        tmp_path_factory, tmp_path, monkeypatch, "lightgbm-bin-construction-sample", fold, ("same_process", "seed")
    )
