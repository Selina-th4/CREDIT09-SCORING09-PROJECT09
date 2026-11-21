import numpy as np
import pytest

from src.explain import feasibility, tree_shap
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


@pytest.fixture(autouse=True, scope="module")
def isolated():
    syn.assert_isolated()


def test_pinned_xgboost_contributions_work_on_a_model_of_the_locked_shape():
    estimator, matrix = feasibility.synthetic_like(tree_count=60, max_depth=5, n_columns=12, n_rows=500)
    phi0, phi, margin = tree_shap.margin_contributions(estimator, matrix, tree_shap.tree_range(estimator))
    assert phi.shape == matrix.shape
    np.testing.assert_allclose(phi0 + phi.sum(axis=1), margin, atol=1e-4)
    np.testing.assert_allclose(margin, estimator.predict(matrix, output_margin=True), atol=1e-5)


def test_shap_tree_explainer_agrees_with_xgboost_contributions():
    import shap

    estimator, matrix = feasibility.synthetic_like(tree_count=40, max_depth=4, n_columns=8, n_rows=300)
    phi0, phi, _ = tree_shap.margin_contributions(estimator, matrix, tree_shap.tree_range(estimator))
    explainer = shap.TreeExplainer(estimator, feature_perturbation="tree_path_dependent", model_output="raw")
    values = np.asarray(explainer.shap_values(matrix), dtype=np.float64)
    np.testing.assert_allclose(values, phi, atol=1e-4)
    np.testing.assert_allclose(float(np.ravel(explainer.expected_value)[0]), phi0, atol=1e-4)


def test_projection_prints_fits_or_does_not_fit_only():
    assert feasibility.projected(0.001, 1000, 1) == feasibility.FITS
    assert feasibility.projected(0.1, 1000, 1) == feasibility.DOES_NOT_FIT
    for bad in ((0, 10, 1), (0.1, -1, 1), (0.1, 10, True)):
        with pytest.raises(ValueError):
            feasibility.projected(*bad)


def test_seconds_per_row_is_positive_and_finite():
    estimator, matrix = feasibility.synthetic_like(tree_count=10, max_depth=3, n_columns=4, n_rows=200)
    value = feasibility.seconds_per_row(estimator, matrix)
    assert np.isfinite(value) and value > 0
