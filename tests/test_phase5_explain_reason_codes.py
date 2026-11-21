import numpy as np
import pytest
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

from src.explain import locked_model, reason_codes
from src.explain.locked_model import ExplanationRefused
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

NAMES = ["A", "B", "C", "D", "E"]


@pytest.fixture(autouse=True, scope="module")
def isolated():
    syn.assert_isolated()


@pytest.fixture
def entry(tmp_path):
    return syn.locked_entry(tmp_path)[0]


def test_top_k_by_absolute_contribution_with_sign_words(entry):
    codes = reason_codes.reason_codes(entry, NAMES, [0.1, -0.9, 0.0, 0.5, -0.2], NAMES, 3)
    assert [code["feature"] for code in codes] == ["B", "D", "E"]
    assert [code["direction"] for code in codes] == [reason_codes.LOWERS, reason_codes.RAISES, reason_codes.LOWERS]
    assert reason_codes.direction(0.0) == reason_codes.NO_EFFECT


def test_ties_follow_the_feature_name_record_order(entry):
    order = ["E", "D", "C", "B", "A"]
    codes = reason_codes.reason_codes(entry, NAMES, [0.3, -0.3, 0.3, 0.1, -0.3], order, 3)
    assert [code["feature"] for code in codes] == ["E", "C", "B"]


def test_k_is_read_from_the_token(tmp_path):
    entry, setup = syn.locked_entry(tmp_path)
    k = locked_model.phase5_tokens(setup["root"])["k"]
    codes = reason_codes.reason_codes(entry, NAMES, np.arange(5, dtype=np.float64), NAMES, k)
    assert k == 4 and len(codes) == 4


@pytest.mark.parametrize("model", ["pipeline", "booster", "forged"])
def test_reason_codes_refuse_a_model_not_loaded_through_the_locked_loader(entry, model):
    others = {
        "pipeline": Pipeline([("lr", LogisticRegression())]),
        "booster": entry.fitted["estimator"],
        "forged": locked_model.LockedEntry(entry=entry.entry, fitted=entry.fitted, calibrator=entry.calibrator,
                                           eps_rf=None, origin=object()),
    }
    with pytest.raises(ExplanationRefused, match="model-not-loaded-through-the-locked-loader"):
        reason_codes.reason_codes(others[model], NAMES, [0.1] * 5, NAMES, 2)


def test_reason_codes_refuse_names_outside_the_record_and_a_bad_k(entry):
    with pytest.raises(ExplanationRefused, match="name-not-in-the-feature-name-record"):
        reason_codes.reason_codes(entry, NAMES, [0.1] * 5, NAMES[:4], 2)
    with pytest.raises(ExplanationRefused, match="k-malformed"):
        reason_codes.reason_codes(entry, NAMES, [0.1] * 5, NAMES, 0)
