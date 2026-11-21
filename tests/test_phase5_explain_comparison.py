import importlib.util
import sys
from pathlib import Path as _Path

import numpy as np
import pandas as pd
import pytest
from scipy.stats import spearmanr
from sklearn.linear_model import LogisticRegression

from src.explain import comparison
from src.explain.locked_model import ExplanationRefused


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


class _WoeColumns:
    """A fitted-WOE stand-in: its columns are already WOE values, one per source predictor."""

    def __init__(self, names):
        self.schema_ = [{"transformed_column": comparison.WOE_PREFIX + name, "source_predictor": name, "kind": "woe",
                         "category": None} for name in names]

    def transform(self, rows):
        return rows.to_numpy(dtype=np.float64)


def _woe_model(names, n=200, seed=7):
    rng = np.random.default_rng(seed)
    rows = pd.DataFrame(rng.normal(size=(n, len(names))), columns=names)
    labels = (rows.to_numpy() @ np.linspace(1.0, -1.0, len(names)) + rng.normal(size=n) > 0).astype(int)
    estimator = LogisticRegression().fit(rows.to_numpy(), labels)
    return {"preprocessing": _WoeColumns(names), "estimator": estimator}, rows


def _constant(values, rows=4):
    return np.tile(np.asarray(values, dtype=np.float64), (rows, 1))


def test_woe_contribution_is_the_centred_linear_shap_value():
    fitted, rows = _woe_model(["P", "Q", "R"])
    names, contributions = comparison.woe_contributions(fitted, rows)
    assert names == ["P", "Q", "R"]
    matrix = rows.to_numpy()
    expected = fitted["estimator"].coef_[0] * (matrix - matrix.mean(axis=0))
    np.testing.assert_allclose(contributions, expected)
    margin = fitted["estimator"].decision_function(matrix)
    np.testing.assert_allclose(contributions.sum(axis=1), margin - margin.mean(), atol=1e-10)


def test_woe_contributions_refuse_columns_that_differ_from_the_coefficients():
    fitted, rows = _woe_model(["P", "Q", "R"])
    fitted["preprocessing"].schema_ = fitted["preprocessing"].schema_[:-1]
    with pytest.raises(ExplanationRefused, match="woe-coefficients-differ-from-the-columns"):
        comparison.woe_contributions(fitted, rows)


def test_spearman_uses_average_ranks_within_the_shared_set():
    locked_names, woe_names = ["X", "A", "B", "C"], ["A", "B", "C", "Y"]
    locked = _constant([100.0, 1.0, 2.0, 2.0])
    woe = _constant([3.0, 1.0, 2.0, 50.0])
    result = comparison.comparison_measures(locked_names, locked, woe_names, woe, k=2, s_min=3)
    expected = spearmanr([1.0, 2.0, 2.0], [3.0, 1.0, 2.0]).statistic
    assert result["spearman"] == pytest.approx(expected)
    assert result["spearman_reason"] is None


def test_spearman_not_reported_below_s_min_with_reason():
    locked = _constant([1.0, 2.0, 3.0])
    result = comparison.comparison_measures(["A", "B", "C"], locked, ["A", "B", "C"], locked, k=2, s_min=4)
    assert result["spearman"] is None and result["spearman_reason"] == "shared-set-below-s-min"


def test_overlap_share_is_over_the_locked_model_sources():
    result = comparison.comparison_measures(["A", "B", "C", "D"], _constant([1, 2, 3, 4]), ["B", "D", "E"],
                                            _constant([1, 2, 3]), k=2, s_min=1)
    assert result["shared_features"] == 2 and result["locked_features"] == 4
    assert result["overlap_share"] == pytest.approx(0.5)


def test_top_k_is_taken_within_the_shared_set():
    locked = _constant([10.0, 3.0, 2.0, 1.0])
    woe = _constant([1.0, 3.0, 2.0, 100.0])
    result = comparison.comparison_measures(["A", "B", "C", "D"], locked, ["B", "C", "D", "E"], woe, k=2, s_min=1)
    assert result["top_k_overlap"] == pytest.approx(0.5)


def test_sign_agreement_leaves_out_zero_contributions_and_reports_the_left_out_row_share():
    locked = np.array([[1.0, -1.0, 0.0], [0.0, 0.0, 0.0], [1.0, 1.0, 1.0]])
    woe = np.array([[1.0, 1.0, 1.0], [1.0, 1.0, 1.0], [1.0, 1.0, 0.0]])
    result = comparison.comparison_measures(["A", "B", "C"], locked, ["A", "B", "C"], woe, k=1, s_min=1)
    assert result["sign_agreement"] == pytest.approx(0.75)
    assert result["rows_without_sign_comparison_share"] == pytest.approx(1 / 3)


def test_comparison_returns_aggregates_only():
    rng = np.random.default_rng(3)
    result = comparison.comparison_measures(["A", "B", "C"], rng.normal(size=(50, 3)), ["A", "B", "C"],
                                            rng.normal(size=(50, 3)), k=2, s_min=2)
    for value in result.values():
        assert value is None or isinstance(value, (int, float, str))


def test_mapping_is_exact_source_name_equality():
    locked = _constant([1.0, 2.0, 3.0])
    woe = _constant([1.0, 2.0, 3.0, 4.0])
    result = comparison.comparison_measures(["A", "B", "C"], locked, ["woe__A", "b", "B_", "C"], woe, k=1, s_min=1)
    assert result["shared_features"] == 2
    assert comparison.source_name("woe__A") == "A" and comparison.source_name("A") == "A"


def test_comparison_refuses_different_row_counts():
    with pytest.raises(ExplanationRefused, match="row-counts-differ"):
        comparison.comparison_measures(["A"], _constant([1.0], rows=3), ["A"], _constant([1.0], rows=4), k=1,
                                       s_min=1)
