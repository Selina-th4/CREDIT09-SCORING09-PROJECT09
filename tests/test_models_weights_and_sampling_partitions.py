"""Weights and resampling of a fold-job come from the partition their rule names, on synthetic folds.

T is the outer fold-train of a fold-job, P_fit and P_val its inner-fit part and inner validation, V its outer
validation. Each rule has a checker; every checker passes on the fold procedure and fails on a variant of the
procedure, defined here, that breaks that rule.
"""

import json

import numpy as np
import pytest
from sklearn.linear_model import LogisticRegression

from src.models import artifacts, fold_procedure, runner

N_TRAIN = 400
N_VALID = 100
N_MAX = 200
PATIENCE = 10
RUNNER_N_MAX = 600
RESAMPLING = fold_procedure.RESAMPLING


def _fold(seed=7):
    """Return X_T, y_T, X_V, y_V; column 0 of X is the row identifier, the other columns are noise."""
    rng = np.random.default_rng(seed)
    total = N_TRAIN + N_VALID
    identifiers = np.arange(total)
    features = np.column_stack([identifiers.astype(np.float64), rng.normal(size=(total, 3))])
    labels = np.zeros(total, dtype=np.int64)
    labels[rng.choice(total, size=total // 10, replace=False)] = 1
    return features[:N_TRAIN], labels[:N_TRAIN], features[N_TRAIN:], labels[N_TRAIN:]


def _ids(matrix):
    return np.asarray(matrix)[:, 0].astype(np.int64)


def _call(rows, labels, weights=None, eval_rows=None, eval_weights=None):
    return {"rows": rows, "labels": labels, "weights": weights, "eval_rows": eval_rows, "eval_weights": eval_weights}


def _require_lightgbm():
    pytest.importorskip("lightgbm")


def _capturing_lightgbm(monkeypatch):
    """Record the rows, labels, weights and evaluation set of every LightGBM fit the fold procedure makes."""
    calls = []
    original = fold_procedure.lightgbm_classifier

    def factory(*args, **kwargs):
        estimator = original(*args, **kwargs)
        fit = estimator.fit

        def recorded(X, y, sample_weight=None, **rest):
            evaluation = rest.get("eval_set")
            calls.append(_call(
                _ids(X), np.asarray(y).copy(), None if sample_weight is None else np.asarray(sample_weight).copy(),
                None if not evaluation else _ids(evaluation[0][0]), rest.get("eval_sample_weight"),
            ))
            return fit(X, y, sample_weight=sample_weight, **rest)

        estimator.fit = recorded
        return estimator

    monkeypatch.setattr(fold_procedure, "lightgbm_classifier", factory)
    return calls


def _real_procedure(monkeypatch):
    calls = _capturing_lightgbm(monkeypatch)

    def procedure(X_T, y_T, X_V, y_V, weighting):
        # y_V is never given to the fold procedure; a variant that reads it breaks the rule of test 1.
        calls.clear()
        fold = fold_procedure.fit_booster_fold(
            fold_procedure.LIGHTGBM, X_T, y_T, X_V, context="configuration", weighting=weighting, n_max=N_MAX,
            patience=PATIENCE,
        )
        assert fold["status"] == fold_procedure.CONFIRMED
        ids = _ids(X_T)
        return {"calls": [dict(call) for call in calls], "predictions": fold["oof"],
                "inner_split": (ids[fold["inner_fit_rows"]], ids[fold["inner_valid_rows"]])}

    return procedure


def _split_ids(X_T, y_T):
    fit_rows, valid_rows = fold_procedure.inner_split(y_T)
    ids = _ids(X_T)
    return ids, ids[fit_rows], ids[valid_rows], fit_rows


def _variant(X_T, y_T, X_V, weighting, *, inner_rows=None, inner_weights=None, refit_rows=None, refit_weights=None,
             eval_rows=None, eval_weights=None):
    """Return the fits and the reported inner split of a variant of the fold procedure; a field left out follows the
    registered rule, and the split reported is always the registered one."""
    ids, p_fit, p_val, fit_rows = _split_ids(X_T, y_T)
    if inner_rows is None:
        if weighting in RESAMPLING:
            inner_rows = p_fit[fold_procedure.resampled_rows(y_T[fit_rows], weighting)]
        else:
            inner_rows = p_fit
    if inner_weights is None and weighting == fold_procedure.CLASS_WEIGHTING:
        inner_weights = fold_procedure.class_weights(y_T)[fit_rows]
    if refit_rows is None:
        refit_rows = ids[fold_procedure.resampled_rows(y_T, weighting)] if weighting in RESAMPLING else ids
    if refit_weights is None and weighting == fold_procedure.CLASS_WEIGHTING:
        refit_weights = fold_procedure.class_weights(y_T)
    labels = dict(zip(ids.tolist(), y_T.tolist()))
    return {
        "calls": [
            _call(inner_rows, np.array([labels[i] for i in inner_rows]), inner_weights,
                  p_val if eval_rows is None else eval_rows, eval_weights),
            _call(refit_rows, np.array([labels[i] for i in refit_rows]), refit_weights),
        ],
        "predictions": np.zeros(len(X_V)),
        "inner_split": (p_fit, p_val),
    }


def check_v_labels_change_nothing(procedure, weighting):
    X_T, y_T, X_V, y_V = _fold()
    first = procedure(X_T, y_T, X_V, y_V, weighting)
    second = procedure(X_T, y_T, X_V, 1 - y_V, weighting)
    for a, b in zip(first["calls"], second["calls"]):
        assert np.array_equal(a["rows"], b["rows"])
        assert (a["weights"] is None) == (b["weights"] is None)
        if a["weights"] is not None:
            assert np.array_equal(a["weights"], b["weights"])
    assert np.array_equal(first["predictions"], second["predictions"])


def check_inner_split_is_a_partition_of_t(procedure, weighting):
    X_T, y_T, X_V, y_V = _fold()
    result = procedure(X_T, y_T, X_V, y_V, weighting)
    inner = result["calls"][0]
    ids, p_fit, p_val, _ = _split_ids(X_T, y_T)
    # P_fit and P_val are the two parts that the procedure reports; an undersampled inner fit receives part of P_fit,
    # and any other inner fit receives every row of P_fit.
    reported_fit, reported_val = (set(np.asarray(part).tolist()) for part in result["inner_split"])
    assert not reported_fit & reported_val
    assert reported_fit | reported_val == set(ids.tolist())
    assert reported_fit == set(p_fit.tolist()) and reported_val == set(p_val.tolist())
    if weighting == fold_procedure.UNDERSAMPLING:
        assert set(inner["rows"].tolist()) <= reported_fit
    else:
        assert set(inner["rows"].tolist()) == reported_fit
    assert set(inner["eval_rows"].tolist()) == reported_val


def check_cw_weights_follow_the_counts_of_t(procedure, fold=None):
    X_T, y_T, X_V, y_V = _fold() if fold is None else fold
    expected = fold_procedure.class_weights(y_T)
    for call in procedure(X_T, y_T, X_V, y_V, fold_procedure.CLASS_WEIGHTING)["calls"]:
        assert np.array_equal(call["weights"], expected[call["rows"]])


def check_inner_fit_resampling_uses_p_fit_only(procedure, weighting):
    X_T, y_T, X_V, y_V = _fold()
    inner = procedure(X_T, y_T, X_V, y_V, weighting)["calls"][0]
    _, p_fit, p_val, fit_rows = _split_ids(X_T, y_T)
    expected = p_fit[fold_procedure.resampled_rows(y_T[fit_rows], weighting)]
    assert np.array_equal(np.sort(inner["rows"]), np.sort(expected))
    assert set(inner["rows"].tolist()) <= set(p_fit.tolist())
    assert not set(inner["rows"].tolist()) & (set(p_val.tolist()) | set(_ids(X_V).tolist()))


def check_refit_resampling_uses_the_whole_t(procedure, weighting):
    X_T, y_T, X_V, y_V = _fold()
    refit = procedure(X_T, y_T, X_V, y_V, weighting)["calls"][1]
    ids = _ids(X_T)
    expected = ids[fold_procedure.resampled_rows(y_T, weighting)]
    assert np.array_equal(np.sort(refit["rows"]), np.sort(expected))
    assert not set(refit["rows"].tolist()) & set(_ids(X_V).tolist())


def check_early_stopping_on_exactly_p_val(procedure, weighting):
    X_T, y_T, X_V, y_V = _fold()
    inner = procedure(X_T, y_T, X_V, y_V, weighting)["calls"][0]
    _, _, p_val, _ = _split_ids(X_T, y_T)
    assert np.array_equal(np.sort(inner["eval_rows"]), np.sort(p_val))
    assert inner["eval_weights"] is None


def check_records_name_the_partition_and_the_rows_received(records, calls, weighting):
    assert [record["partition"] for record in records] == [artifacts.INNER_FIT_PART, artifacts.OUTER_FOLD_TRAIN]
    assert [record["fit"] for record in records] == [artifacts.INNER_FIT, artifacts.REFIT]
    for record, call in zip(records, calls):
        assert record["mechanism"] == weighting
        assert record["rows_identifiers_sha256"] == artifacts.identifiers_sha256(call["rows"])


@pytest.mark.parametrize("weighting", [fold_procedure.CLASS_WEIGHTING, *RESAMPLING])
def test_v_labels_change_no_weight_resampled_row_or_fitted_parameter(monkeypatch, weighting):
    _require_lightgbm()
    check_v_labels_change_nothing(_real_procedure(monkeypatch), weighting)

    def weights_from_t_and_v(X_T, y_T, X_V, y_V, weighting):
        everything = fold_procedure.class_weights(np.concatenate([y_T, y_V]))[:N_TRAIN]
        _, _, _, fit_rows = _split_ids(X_T, y_T)
        return _variant(X_T, y_T, X_V, fold_procedure.CLASS_WEIGHTING, inner_weights=everything[fit_rows],
                        refit_weights=everything)

    with pytest.raises(AssertionError):
        check_v_labels_change_nothing(weights_from_t_and_v, weighting)


@pytest.mark.parametrize("weighting", [fold_procedure.CLASS_WEIGHTING, *RESAMPLING])
def test_inner_split_is_a_partition_of_t(monkeypatch, weighting):
    _require_lightgbm()
    check_inner_split_is_a_partition_of_t(_real_procedure(monkeypatch), weighting)

    def inner_validation_from_v(X_T, y_T, X_V, y_V, weighting):
        return _variant(X_T, y_T, X_V, weighting, eval_rows=_ids(X_V))

    with pytest.raises(AssertionError):
        check_inner_split_is_a_partition_of_t(inner_validation_from_v, weighting)


def test_cw_weights_of_every_booster_fit_follow_the_counts_of_t(monkeypatch):
    _require_lightgbm()
    procedure = _real_procedure(monkeypatch)
    check_cw_weights_follow_the_counts_of_t(procedure)

    def inner_weights_from_p_fit(X_T, y_T, X_V, y_V, weighting):
        _, _, _, fit_rows = _split_ids(X_T, y_T)
        return _variant(X_T, y_T, X_V, weighting, inner_weights=fold_procedure.class_weights(y_T[fit_rows]))

    # On the whole synthetic T the counts of P_fit give the weights of T; with one row fewer they give other weights.
    X_T, y_T, X_V, y_V = _fold()
    shorter = (X_T[:N_TRAIN - 1], y_T[:N_TRAIN - 1], X_V, y_V)
    fit_rows, _ = fold_procedure.inner_split(shorter[1])
    from_p_fit, from_t = fold_procedure.class_weights(shorter[1][fit_rows]), fold_procedure.class_weights(shorter[1])
    assert not np.array_equal(from_p_fit, from_t[fit_rows])
    # The real fold procedure is checked on the fold on which the two weightings differ, the fold of the variant.
    check_cw_weights_follow_the_counts_of_t(procedure, shorter)
    with pytest.raises(AssertionError):
        check_cw_weights_follow_the_counts_of_t(inner_weights_from_p_fit, shorter)


def _single_fit_weights(monkeypatch, estimator, weights_of=None):
    """Fit ``estimator`` once through the runner's single-fit path and return the weights its fit received."""
    received = []
    original = fold_procedure.fit_weighted

    def recorded(model, X, y, sample_weight=None):
        received.append(None if sample_weight is None else np.asarray(sample_weight).copy())
        return original(model, X, y, sample_weight)

    monkeypatch.setattr(fold_procedure, "fit_weighted", recorded)
    if weights_of is not None:
        monkeypatch.setattr(fold_procedure, "class_weights", weights_of)
    X_T, y_T, X_V, _ = _fold()
    spec = {"model": runner.LR, "weighting": fold_procedure.CLASS_WEIGHTING}
    runner._fit_single(spec, estimator, X_T, y_T, X_V, _ids(X_T), runner._new_record(spec))
    return received, y_T


def check_single_fit_weights_follow_the_counts_of_t(received, y_T):
    # The expectation is computed here from the counts of T, independent of the procedure's own weight function.
    n_negative, n_positive = int((y_T == 0).sum()), int((y_T == 1).sum())
    expected = np.where(y_T == 1, n_negative / (fold_procedure.CLASS_RATIO * n_positive), 1.0)
    assert len(received) == 1 and np.array_equal(received[0], expected)


@pytest.mark.parametrize("make", [lambda: LogisticRegression(max_iter=200), fold_procedure.random_forest])
def test_cw_weights_of_the_single_fit_follow_the_counts_of_t(monkeypatch, make):
    check_single_fit_weights_follow_the_counts_of_t(*_single_fit_weights(monkeypatch, make()))


def test_single_fit_weights_from_part_of_t_fail_the_check(monkeypatch):
    original = fold_procedure.class_weights

    def from_the_first_half(y):
        half = len(y) // 2
        weights = original(y)
        weights[half:] = original(y[:half])[0]
        return weights

    with pytest.raises(AssertionError):
        check_single_fit_weights_follow_the_counts_of_t(
            *_single_fit_weights(monkeypatch, LogisticRegression(max_iter=200), from_the_first_half)
        )


@pytest.mark.parametrize("weighting", RESAMPLING)
def test_inner_fit_resampling_uses_p_fit_only(monkeypatch, weighting):
    _require_lightgbm()
    check_inner_fit_resampling_uses_p_fit_only(_real_procedure(monkeypatch), weighting)

    def inner_resampling_of_t(X_T, y_T, X_V, y_V, weighting):
        return _variant(X_T, y_T, X_V, weighting, inner_rows=_ids(X_T)[fold_procedure.resampled_rows(y_T, weighting)])

    with pytest.raises(AssertionError):
        check_inner_fit_resampling_uses_p_fit_only(inner_resampling_of_t, weighting)


@pytest.mark.parametrize("weighting", RESAMPLING)
def test_refit_resampling_uses_the_whole_t(monkeypatch, weighting):
    _require_lightgbm()
    check_refit_resampling_uses_the_whole_t(_real_procedure(monkeypatch), weighting)

    def refit_resampling_of_p_fit(X_T, y_T, X_V, y_V, weighting):
        _, p_fit, _, fit_rows = _split_ids(X_T, y_T)
        return _variant(X_T, y_T, X_V, weighting,
                        refit_rows=p_fit[fold_procedure.resampled_rows(y_T[fit_rows], weighting)])

    with pytest.raises(AssertionError):
        check_refit_resampling_uses_the_whole_t(refit_resampling_of_p_fit, weighting)


@pytest.mark.parametrize("weighting", [fold_procedure.CLASS_WEIGHTING, *RESAMPLING])
def test_early_stopping_on_exactly_p_val_unweighted(monkeypatch, weighting):
    _require_lightgbm()
    check_early_stopping_on_exactly_p_val(_real_procedure(monkeypatch), weighting)

    def p_val_row_duplicated(X_T, y_T, X_V, y_V, weighting):
        _, _, p_val, _ = _split_ids(X_T, y_T)
        return _variant(X_T, y_T, X_V, weighting, eval_rows=np.concatenate([p_val, p_val[:1]]))

    def p_val_weighted(X_T, y_T, X_V, y_V, weighting):
        _, _, p_val, _ = _split_ids(X_T, y_T)
        return _variant(X_T, y_T, X_V, weighting, eval_weights=[np.ones(p_val.size)])

    for variant in (p_val_row_duplicated, p_val_weighted):
        with pytest.raises(AssertionError):
            check_early_stopping_on_exactly_p_val(variant, weighting)


@pytest.mark.parametrize("weighting", RESAMPLING)
def test_records_name_the_partition_and_the_rows_received(monkeypatch, weighting):
    _require_lightgbm()
    calls = _capturing_lightgbm(monkeypatch)
    X_T, y_T, X_V, _ = _fold()
    spec = {
        "model": fold_procedure.LIGHTGBM, "context": "configuration", "params": {}, "baseline": False,
        "weighting": weighting, "n_max": RUNNER_N_MAX,
    }
    records = []
    predictions, _ = runner._fit_booster(spec, X_T, y_T, X_V, _ids(X_T), runner._new_record(spec), records)
    assert predictions is not None
    check_records_name_the_partition_and_the_rows_received(records, calls, weighting)

    wrong = [dict(records[0], partition=artifacts.OUTER_FOLD_TRAIN), records[1]]
    with pytest.raises(AssertionError):
        check_records_name_the_partition_and_the_rows_received(wrong, calls, weighting)


def test_cw_weight_record_names_the_outer_fold_train_and_holds_no_row_hash():
    _, y_T, _, _ = _fold()
    record = runner.class_weight_record(y_T)
    weights = fold_procedure.class_weights(y_T)
    assert record["partition"] == artifacts.OUTER_FOLD_TRAIN
    assert record["fit"] == artifacts.EVERY_FIT
    assert "rows_identifiers_sha256" not in record
    assert record["class_weights"] == {"negative": float(weights[y_T == 0][0]), "positive": float(weights[y_T == 1][0])}


def test_fold_record_of_an_unweighted_job_is_unchanged(tmp_path):
    record = {field: [] if field in ("stop_records", "fitted_steps") else None for field in artifacts.FOLD_RECORD_FIELDS}
    artifacts.write_fold_records(tmp_path / "plain", record, {"preprocessing": 1}, {"model": 1})
    content = json.loads((tmp_path / "plain" / artifacts.FOLD_RECORD_NAME).read_bytes())
    assert set(content) == {*artifacts.FOLD_RECORD_FIELDS, "weighting", "coefficients"}


def test_fold_record_holds_the_weighting_records_given(tmp_path):
    record = {field: [] if field in ("stop_records", "fitted_steps") else None for field in artifacts.FOLD_RECORD_FIELDS}
    _, y_T, _, _ = _fold()
    given = [runner.class_weight_record(y_T)]
    artifacts.write_fold_records(
        tmp_path / "weighted", record, {"preprocessing": 1}, {"model": 1}, fold_procedure.CLASS_WEIGHTING,
        weighting_records=given,
    )
    content = json.loads((tmp_path / "weighted" / artifacts.FOLD_RECORD_NAME).read_bytes())
    assert content[artifacts.WEIGHTING_RECORDS_FIELD] == given
