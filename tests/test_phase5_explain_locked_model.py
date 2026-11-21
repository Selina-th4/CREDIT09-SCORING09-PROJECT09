import pickle

import pytest

from src.explain import locked_model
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


@pytest.fixture(autouse=True, scope="module")
def isolated():
    syn.assert_isolated()


def _repository(tmp_path, rows):
    return syn.repository(tmp_path / "repo", "no lock row", rows)


@pytest.mark.parametrize("name", locked_model.REQUIRED)
def test_phase5_tokens_refuse_when_a_row_is_absent(tmp_path, name):
    root = _repository(tmp_path, syn.phase5_tokens(drop=(name,)))
    with pytest.raises(ExplanationRefused) as refused:
        locked_model.phase5_tokens(root)
    assert refused.value.reasons == [f"{name}-token-missing-or-malformed"]


def test_phase5_token_repeated_or_malformed_refuses(tmp_path):
    repeated = syn.phase5_tokens(extra=[syn.phase5_tokens()[0][1]])
    with pytest.raises(ExplanationRefused, match="AG-P5-0-token-missing-or-malformed"):
        locked_model.phase5_tokens(_repository(tmp_path / "a", repeated))
    malformed = syn.phase5_tokens(tau="not-a-number")
    with pytest.raises(ExplanationRefused, match="tau-token-malformed-or-repeated"):
        locked_model.phase5_tokens(_repository(tmp_path / "b", malformed))


def test_phase5_tokens_give_the_values_and_none_for_rows_not_yet_committed(tmp_path):
    tokens = locked_model.phase5_tokens(_repository(tmp_path, syn.phase5_tokens()))
    assert (tokens["k"], tokens["l_minutes"], tokens["n"], tokens["m"], tokens["s_min"]) == (4, 60, 50000, 20, 10)
    assert tokens["tau"] is None and tokens["global_rows"] is None
    with_tau = locked_model.phase5_tokens(_repository(tmp_path / "t", syn.phase5_tokens(tau="0.01", global_rows="ALL")))
    assert with_tau["tau"] == 0.01 and with_tau["global_rows"] == "ALL"


def test_phase5_tokens_refuse_a_protocol_other_than_the_register(tmp_path):
    root = _repository(tmp_path, syn.phase5_tokens(protocol_sha256="c" * 64))
    with pytest.raises(ExplanationRefused, match="phase5-protocol-differs-from-the-register"):
        locked_model.phase5_tokens(root)


def test_phase5_tokens_refuse_an_uncommitted_contract(tmp_path):
    root = _repository(tmp_path, syn.phase5_tokens())
    path = root / locked_model.PHASE5_CONTRACT
    path.write_bytes(path.read_bytes() + b"\n")
    with pytest.raises(ExplanationRefused, match="uncommitted-change"):
        locked_model.phase5_tokens(root)


@pytest.mark.parametrize("item", ["protocol", "manifest", "refit", "calibrator"])
def test_loader_refuses_each_hash_mismatch(tmp_path, item):
    setup = syn.locked_setup(tmp_path)
    reasons = {"protocol": "phase4-protocol-differs-from-the-lock-row", "manifest": "refit-manifest-differs",
               "refit": "refit-differs", "calibrator": "calibrator-differs"}
    if item == "protocol":
        cell = syn.lock_token("d" * 64, "d" * 64, "d" * 64, protocol_sha256="e" * 64)
        setup["root"] = syn.repository(tmp_path / "other", cell, syn.phase5_tokens())
    elif item == "manifest":
        setup["manifest"].write_bytes(setup["manifest"].read_bytes() + b" ")
    elif item == "refit":
        path = setup["manifest"].parent / locked_model.MODEL_KEY
        path.write_bytes(path.read_bytes() + b"x")
    else:
        syn.write_calibrator(setup["calibrator"], a=2.0)
    with pytest.raises(ExplanationRefused) as refused:
        locked_model.load_locked_entry(setup["root"], setup["manifest"], setup["calibrator"])
    assert reasons[item] in refused.value.reasons


def test_loader_never_unpickles_before_the_hash_is_equal(tmp_path, monkeypatch):
    setup = syn.locked_setup(tmp_path)
    path = setup["manifest"].parent / locked_model.MODEL_KEY
    path.write_bytes(path.read_bytes() + b"x")
    calls = []
    monkeypatch.setattr(pickle, "loads", lambda data: calls.append(1))
    with pytest.raises(ExplanationRefused, match="refit-differs"):
        locked_model.load_locked_entry(setup["root"], setup["manifest"], setup["calibrator"])
    assert calls == []


def test_loader_returns_a_locked_entry_when_every_hash_is_equal(tmp_path):
    entry, _ = syn.locked_entry(tmp_path)
    assert locked_model.is_locked(entry)
    assert entry.entry == "xgboost-T" and entry.model == "xgboost"
    assert (entry.calibrator.a, entry.calibrator.b) == (syn.PLATT_A, syn.PLATT_B)
    forged = locked_model.LockedEntry(entry=entry.entry, fitted=entry.fitted, calibrator=entry.calibrator,
                                      eps_rf=None, origin=object())
    assert not locked_model.is_locked(forged)
