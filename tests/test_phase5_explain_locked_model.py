import json
import pickle

import numpy as np
import pytest

from src.explain import locked_model, reason_codes, tree_shap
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


def _lrwoe_setup(tmp_path, phase5_rows=None, contract_of=None, manifest=None):
    fitted = syn.fitted_woe_model()
    data, default_manifest, _ = syn.lrwoe_files(fitted)
    manifest = default_manifest if manifest is None else manifest
    manifest_sha = syn.sha256_bytes(manifest)
    contract = (contract_of or syn.lrwoe_contract)(manifest_sha)
    setup = syn.locked_setup(tmp_path, phase5_rows=phase5_rows, files={locked_model.LRWOE_CONTRACT: contract})
    setup["lrwoe"] = syn.place_lrwoe(setup["root"], data, manifest)
    setup["lrwoe_sha"] = manifest_sha
    return setup


def test_lrwoe_manifest_hash_is_read_from_the_committed_row(tmp_path):
    setup = _lrwoe_setup(tmp_path)
    assert locked_model.lrwoe_manifest_sha256(setup["root"]) == setup["lrwoe_sha"]
    model = locked_model.load_comparison_model(setup["root"], setup["lrwoe"])
    assert isinstance(model, locked_model.ComparisonModel) and model.run == locked_model.LRWOE_RUN
    assert set(model.fitted) == {"preprocessing", "estimator"} and not locked_model.is_locked(model)


@pytest.mark.parametrize("copies", [0, 2])
def test_lrwoe_row_absent_or_repeated_refuses(tmp_path, copies):
    setup = _lrwoe_setup(tmp_path, contract_of=lambda sha: syn.lrwoe_contract(sha, copies=copies))
    with pytest.raises(ExplanationRefused, match="lrwoe-row-missing-or-repeated"):
        locked_model.load_comparison_model(setup["root"], setup["lrwoe"])


@pytest.mark.parametrize("case, reason", [("absent", "lrwoe-manifest-field-missing-or-repeated"),
                                          ("other path", "lrwoe-manifest-path-differs")])
def test_lrwoe_manifest_field_absent_or_other_path_refuses(tmp_path, case, reason):
    if case == "absent":
        contract_of = lambda sha: syn.lrwoe_contract(sha, field=False)  # noqa: E731
    else:
        contract_of = lambda sha: syn.lrwoe_contract(sha, path="artifacts/other/run-manifest.json")  # noqa: E731
    setup = _lrwoe_setup(tmp_path, contract_of=contract_of)
    with pytest.raises(ExplanationRefused, match=reason):
        locked_model.load_comparison_model(setup["root"], setup["lrwoe"])


def test_lrwoe_token_missing_refuses(tmp_path):
    setup = _lrwoe_setup(tmp_path, phase5_rows=syn.phase5_tokens(drop=(locked_model.LRWOE,)))
    with pytest.raises(ExplanationRefused, match="lrwoe-token-missing-or-malformed"):
        locked_model.load_comparison_model(setup["root"], setup["lrwoe"])


def test_lrwoe_token_naming_another_run_or_row_refuses(tmp_path):
    other = f"[P5 LRWOE: OWNER-APPROVED; RUN: step38-refit-lr-T-01; ROW: OD378-18; BLOCK-SHA256: {'b' * 64}]"
    rows = syn.phase5_tokens(drop=(locked_model.LRWOE,), extra=[other])
    setup = _lrwoe_setup(tmp_path, phase5_rows=rows)
    with pytest.raises(ExplanationRefused, match="lrwoe-token-missing-or-malformed"):
        locked_model.load_comparison_model(setup["root"], setup["lrwoe"])


def test_lrwoe_contract_uncommitted_change_refuses(tmp_path):
    setup = _lrwoe_setup(tmp_path)
    path = setup["root"] / locked_model.LRWOE_CONTRACT
    path.write_bytes(path.read_bytes() + b"\n")
    with pytest.raises(ExplanationRefused, match="uncommitted-change"):
        locked_model.load_comparison_model(setup["root"], setup["lrwoe"])


@pytest.mark.parametrize("item, reason", [("manifest", "lrwoe-manifest-differs"), ("model", "lrwoe-refit-differs")])
def test_lrwoe_hash_mismatch_refuses_before_unpickling(tmp_path, monkeypatch, item, reason):
    setup = _lrwoe_setup(tmp_path)
    path = setup["lrwoe"] if item == "manifest" else setup["lrwoe"].parent / locked_model.MODEL_KEY
    path.write_bytes(path.read_bytes() + b" ")
    calls = []
    monkeypatch.setattr(pickle, "loads", lambda data: calls.append(1))
    with pytest.raises(ExplanationRefused, match=reason):
        locked_model.load_comparison_model(setup["root"], setup["lrwoe"])
    assert calls == []


def test_lrwoe_manifest_listing_other_than_the_model_alone_refuses(tmp_path):
    data, _, _ = syn.lrwoe_files(syn.fitted_woe_model())
    manifest = json.dumps({"artifacts": {locked_model.MODEL_KEY: syn.sha256_bytes(data), "other": "x"}}).encode()
    setup = _lrwoe_setup(tmp_path, manifest=manifest)
    with pytest.raises(ExplanationRefused, match="lrwoe-manifest-does-not-list-the-model-alone"):
        locked_model.load_comparison_model(setup["root"], setup["lrwoe"])


def test_lrwoe_manifest_given_at_another_path_refuses(tmp_path):
    setup = _lrwoe_setup(tmp_path)
    elsewhere = tmp_path / "elsewhere" / "run-manifest.json"
    elsewhere.parent.mkdir()
    elsewhere.write_bytes(setup["lrwoe"].read_bytes())
    (elsewhere.parent / locked_model.MODEL_KEY).write_bytes(
        (setup["lrwoe"].parent / locked_model.MODEL_KEY).read_bytes())
    with pytest.raises(ExplanationRefused, match="lrwoe-manifest-path-differs"):
        locked_model.load_comparison_model(setup["root"], elsewhere)


def test_comparison_model_is_refused_by_reason_codes_and_explain_rows(tmp_path):
    setup = _lrwoe_setup(tmp_path)
    model = locked_model.load_comparison_model(setup["root"], setup["lrwoe"])
    names = list(syn.SOURCES)
    with pytest.raises(ExplanationRefused, match="model-not-loaded-through-the-locked-loader"):
        reason_codes.reason_codes(model, names, np.zeros(len(names)), names, 4)
    with pytest.raises(ExplanationRefused, match="model-not-loaded-through-the-locked-loader"):
        tree_shap.explain_rows(model, setup["rows"])
