import json

import numpy as np
import pytest

from src.explain import tree_shap
from src.explain.locked_model import ExplanationRefused
from src.models import opening
from src.models.pipeline_onehot import ONE_HOT
from src.models.platt_calibration import PlattFit
import importlib.util
import sys
from pathlib import Path as _Path


def _helper():
    # Loaded by file path: under --import-mode=importlib the package ``tests`` is not importable by name.
    if "explain_synthetic" not in sys.modules:
        spec = importlib.util.spec_from_file_location("explain_synthetic",
                                                      _Path(__file__).with_name("explain_synthetic.py"))
        module = importlib.util.module_from_spec(spec)
        sys.modules["explain_synthetic"] = module
        spec.loader.exec_module(module)
    return sys.modules["explain_synthetic"]


syn = _helper()

FLOOR_NAME = "explain-additivity-floor.json"
# Tolerance of the contract token; each negative control is perturbed by a multiple of it and must exceed it.
TAU = 1e-3
DELTA = 10 * TAU


@pytest.fixture(autouse=True, scope="module")
def isolated():
    syn.assert_isolated()


@pytest.fixture
def locked(tmp_path):
    entry, setup = syn.locked_entry(tmp_path)
    rows = setup["rows"].drop(columns=["label"])
    estimator = entry.fitted["estimator"]
    matrix = tree_shap.transformed(entry, rows)
    rng = tree_shap.tree_range(estimator)
    phi0, phi, margin = tree_shap.margin_contributions(estimator, matrix, rng)
    schema = entry.fitted["preprocessing"].schema_
    correct = tree_shap.explain_rows(entry, rows)
    return {"entry": entry, "rows": rows, "matrix": matrix, "range": rng, "phi0": phi0, "phi": phi,
            "margin": margin, "schema": schema, "correct": correct, "floor": float(correct["residuals"].max())}


def _r(locked, phi0, phi, schema=None, calibrator=None):
    _, grouped = tree_shap.grouped(phi, locked["schema"] if schema is None else schema)
    base, parts = tree_shap.calibrated_parts(calibrator or locked["entry"].calibrator, phi0, grouped)
    return tree_shap.residuals(locked["correct"]["value"], base, parts)


def test_contributions_sum_to_the_margin_of_the_same_tree_range(locked):
    np.testing.assert_allclose(locked["phi0"] + locked["phi"].sum(axis=1), locked["margin"], atol=1e-4)


@pytest.mark.parametrize("early_stopping", [False, True])
def test_tree_range_is_read_from_the_refit(tmp_path, early_stopping):
    fitted, rows = syn.fitted_model(early_stopping=early_stopping)
    estimator = fitted["estimator"]
    matrix = fitted["preprocessing"].transform(rows)
    start, end = tree_shap.tree_range(estimator)
    expected = int(estimator.best_iteration) + 1 if early_stopping else estimator.get_booster().num_boosted_rounds()
    assert (start, end) == (0, expected)
    phi0, phi, _ = tree_shap.margin_contributions(estimator, matrix, (start, end))
    wrapper = estimator.predict(matrix, output_margin=True)
    np.testing.assert_allclose(phi0 + phi.sum(axis=1), wrapper, atol=1e-4)


def test_grouping_sums_one_hot_levels_and_the_sentinel_indicator_per_source(locked):
    names, grouped = tree_shap.grouped(locked["phi"], locked["schema"])
    assert names == list(syn.SOURCES)
    assert len(locked["schema"]) > len(names)
    for index, name in enumerate(names):
        columns = [j for j, item in enumerate(locked["schema"]) if item["source_predictor"] == name]
        np.testing.assert_allclose(grouped[:, index], locked["phi"][:, columns].sum(axis=1))
    np.testing.assert_allclose(grouped.sum(axis=1), locked["phi"].sum(axis=1))


def test_grouping_refuses_a_schema_of_another_length(locked):
    with pytest.raises(ExplanationRefused, match="schema-length-differs-from-the-contributions"):
        tree_shap.grouped(locked["phi"], locked["schema"][:-1])
    broken = [dict(item) for item in locked["schema"]]
    broken[0]["source_predictor"] = ""
    with pytest.raises(ExplanationRefused, match="column-without-source"):
        tree_shap.grouped(locked["phi"], broken)


def test_platt_composition_sums_to_the_calibrated_log_odds_and_keeps_signs(locked):
    calibrator = locked["entry"].calibrator
    _, grouped = tree_shap.grouped(locked["phi"], locked["schema"])
    base, parts = tree_shap.calibrated_parts(calibrator, locked["phi0"], grouped)
    np.testing.assert_allclose(base + parts.sum(axis=1), calibrator.a * locked["margin"] + calibrator.b, atol=1e-4)
    assert (np.sign(parts) == np.sign(grouped)).all()


def test_production_value_is_the_logit_of_the_unmodified_scoring_function(locked, monkeypatch):
    entry, rows = locked["entry"], locked["rows"]
    calls, transforms = [], []
    original = opening.calibrated_predictions
    monkeypatch.setattr(opening, "calibrated_predictions",
                        lambda *args: calls.append(args[-1]) or original(*args))
    preprocessing = entry.fitted["preprocessing"]
    original_transform = type(preprocessing).transform
    monkeypatch.setattr(type(preprocessing), "transform",
                        lambda self, frame: transforms.append(1) or original_transform(self, frame))
    result = tree_shap.explain_rows(entry, rows)
    assert len(calls) == 1 and calls[0] is rows
    assert len(transforms) == 2
    p = original(entry.model, entry.fitted, entry.calibrator, entry.eps_rf, rows)
    np.testing.assert_allclose(result["value"], np.log(p) - np.log1p(-p))


def test_correct_path_residual_floor_is_reported(locked, tmp_path_factory):
    floor = locked["floor"]
    assert np.isfinite(floor) and floor < TAU
    record = {"max_residual_of_the_correct_path": floor, "rows": int(locked["matrix"].shape[0])}
    (tmp_path_factory.getbasetemp() / FLOOR_NAME).write_text(json.dumps(record), encoding="utf-8")


def test_negative_control_platt_slope_perturbed(locked):
    calibrator = locked["entry"].calibrator
    shifted = PlattFit(a=calibrator.a + DELTA, b=calibrator.b, converged=True)
    r = _r(locked, locked["phi0"], locked["phi"], calibrator=shifted)
    np.testing.assert_allclose(r, DELTA * np.abs(locked["margin"]), atol=locked["floor"] + 1e-5)
    assert r.max() > TAU


def test_negative_control_platt_intercept_perturbed(locked):
    calibrator = locked["entry"].calibrator
    shifted = PlattFit(a=calibrator.a, b=calibrator.b + DELTA, converged=True)
    r = _r(locked, locked["phi0"], locked["phi"], calibrator=shifted)
    np.testing.assert_allclose(r, DELTA, atol=locked["floor"] + 1e-5)
    assert r.max() > TAU


def test_negative_control_tree_range_differs(locked):
    start, end = locked["range"]
    phi0, phi, _ = tree_shap.margin_contributions(locked["entry"].fitted["estimator"], locked["matrix"],
                                                  (start, end - 1))
    assert _r(locked, phi0, phi).max() > TAU


def test_negative_control_two_columns_swapped(locked):
    matrix = locked["matrix"].copy()
    matrix[:, [0, 1]] = matrix[:, [1, 0]]
    phi0, phi, _ = tree_shap.margin_contributions(locked["entry"].fitted["estimator"], matrix, locked["range"])
    assert _r(locked, phi0, phi).max() > TAU


def test_negative_control_grouped_column_dropped(locked):
    one_hot = [j for j, item in enumerate(locked["schema"]) if item["kind"] == ONE_HOT]
    dropped = max(one_hot, key=lambda j: float(np.abs(locked["phi"][:, j]).sum()))
    keep = [j for j in range(len(locked["schema"])) if j != dropped]
    r = _r(locked, locked["phi0"], locked["phi"][:, keep], schema=[locked["schema"][j] for j in keep])
    assert r.max() > TAU


def test_negative_control_probability_output_space(locked):
    correct = locked["correct"]
    probability = 1.0 / (1.0 + np.exp(-(correct["base"] + correct["parts"].sum(axis=1))))
    r = np.abs(correct["value"] - probability)
    assert r.max() > TAU


def test_local_output_above_tau_is_refused(locked):
    tau = locked["floor"] / 2 if locked["floor"] > 0 else -1.0
    with pytest.raises(ExplanationRefused, match="residual-above-tau"):
        tree_shap.explain_rows(locked["entry"], locked["rows"], tau=tau)
    assert tree_shap.explain_rows(locked["entry"], locked["rows"], tau=TAU)["residuals"].max() <= TAU


def test_gate_line_form():
    assert tree_shap.gate_line(0.0001, 0.001) == "max R ≤ τ: yes (τ = 0.001)"
    assert tree_shap.gate_line(0.01, 0.001) == "max R ≤ τ: no (τ = 0.001)"


def test_explanation_refuses_an_entry_not_built_by_the_loader(locked):
    with pytest.raises(ExplanationRefused, match="model-not-loaded-through-the-locked-loader"):
        tree_shap.explain_rows(locked["entry"].fitted, locked["rows"])
