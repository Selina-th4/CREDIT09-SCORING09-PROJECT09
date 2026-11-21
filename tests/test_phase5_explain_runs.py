import json
import re

import numpy as np
import pytest

from src.explain import business_labels, locked_model, runs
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


def _labels_document(names) -> bytes:
    entries = [(name, business_labels.Label(text=f"Synthetic label {index}", mark=business_labels.DERIVED,
                                            family="F2", sources=())) for index, name in enumerate(names)]
    return business_labels.render(entries).encode("utf-8")


def _setup(tmp_path, tau="0.01", global_rows="ALL", labelled=tuple(syn.SOURCES), phase5_rows=None):
    rows = syn.frame()
    identifiers = rows[syn.ID].to_numpy()
    split, sink, committed = syn.development_files(identifiers, rows)
    if labelled is not None:
        committed[runs.LABELS_DOCUMENT] = _labels_document(labelled)
    data, manifest, manifest_sha = syn.lrwoe_files(syn.fitted_woe_model(rows))
    committed[locked_model.LRWOE_CONTRACT] = syn.lrwoe_contract(manifest_sha)
    rows_of_tokens = syn.phase5_tokens(tau=tau, global_rows=global_rows) if phase5_rows is None else phase5_rows
    setup = syn.locked_setup(tmp_path, phase5_rows=rows_of_tokens, files=committed)
    syn.place_development(setup["root"], split, sink)
    setup["lrwoe"] = syn.place_lrwoe(setup["root"], data, manifest)
    setup["artifacts"] = tmp_path / "out"
    setup["ids"] = identifiers
    return setup


def _run(setup, kind, run_id, identifiers=None, reader=None, lrwoe=True):
    return runs.run(kind, setup["root"], setup["artifacts"], run_id, setup["manifest"], setup["calibrator"],
                    identifiers=identifiers, reader=reader, lrwoe_manifest_path=setup["lrwoe"] if lrwoe else None)


@pytest.mark.parametrize("missing", ["tau", "global_rows"])
def test_each_command_refuses_without_its_token(tmp_path, missing):
    options = {"tau": None} if missing == "tau" else {"global_rows": None}
    setup = _setup(tmp_path, **options)
    reason = "tau-token-missing" if missing == "tau" else "global-rows-token-missing"
    for kind in runs.KINDS:
        if missing == "global_rows" and kind == runs.LOCAL:
            continue
        with pytest.raises(ExplanationRefused, match=reason):
            _run(setup, kind, f"step52-{kind}-01")
    assert not setup["artifacts"].exists()


def test_runs_refuse_a_source_feature_without_a_label(tmp_path):
    setup = _setup(tmp_path, labelled=list(syn.SOURCES)[:-1])
    for kind in runs.KINDS:
        with pytest.raises(ExplanationRefused, match="source-feature-without-label"):
            _run(setup, kind, f"step52-{kind}-01")
    assert not setup["artifacts"].exists()


def test_runs_refuse_without_a_committed_labels_document(tmp_path):
    setup = _setup(tmp_path, labelled=None)
    with pytest.raises(ExplanationRefused, match="labels-document-not-committed"):
        _run(setup, runs.GLOBAL, "step52-global-01")
    assert not setup["artifacts"].exists()


def test_sample_is_drawn_once_without_replacement_over_split_order_with_seed_42():
    development = np.arange(1000, 1100, dtype=np.int64)[::-1]
    tokens = {"global_rows": runs.SAMPLE, "n": 10}
    first = runs.explained_identifiers(development, tokens)
    positions = np.sort(np.random.default_rng(42).choice(100, size=10, replace=False))
    assert first.tolist() == development[positions].tolist()
    assert np.unique(first).size == 10
    assert runs.explained_identifiers(development, tokens).tolist() == first.tolist()
    assert runs.explained_identifiers(development, {"global_rows": runs.ALL, "n": 10}).tolist() == development.tolist()
    with pytest.raises(ExplanationRefused, match="sample-size-not-below-the-development-size"):
        runs.explained_identifiers(development, {"global_rows": runs.SAMPLE, "n": 100})


def test_example_rows_follow_the_percentile_rule_with_linear_interpolation_and_ties():
    # Eleven values: the 10th, 50th and 90th percentiles fall exactly on the 2nd, 6th and 10th smallest.
    p = np.array([0.9, 0.05, 0.4, 0.15, 0.7, 0.3, 0.95, 0.5, 0.2, 0.6, 0.8])
    targets = np.percentile(p, [10, 50, 90], method="linear")
    assert np.allclose(targets, [0.15, 0.5, 0.9])
    assert runs.example_positions(p) == [3, 7, 0]
    assert runs.example_positions(np.array([0.3, 0.3, 0.3])) == [0, 0, 0]


def test_run_manifest_written_once_and_never_replaced(tmp_path):
    setup = _setup(tmp_path)
    outcome = _run(setup, runs.GLOBAL, "step52-global-01")
    assert outcome["status"] == "completed" and re.fullmatch(r"[0-9a-f]{64}", outcome["manifest_sha256"])
    directory = setup["artifacts"] / "phase5" / "step-5-2" / "step52-global-01"
    record = json.loads((directory / runs.RESULTS_NAME).read_text(encoding="utf-8"))
    assert sorted(record["mean_absolute_contribution"]) == sorted(syn.SOURCES)
    with pytest.raises(ExplanationRefused, match="run-directory-exists"):
        _run(setup, runs.GLOBAL, "step52-global-01")
    with pytest.raises(ExplanationRefused, match="run-id-malformed"):
        _run(setup, runs.GLOBAL, "step52-additivity-02")


def test_additivity_and_local_runs_complete_on_synthetic_rows(tmp_path):
    setup = _setup(tmp_path)
    assert _run(setup, runs.ADDITIVITY, "step52-additivity-01")["status"] == "completed"
    gate = json.loads((setup["artifacts"] / "phase5" / "step-5-2" / "step52-additivity-01" / runs.RESULTS_NAME)
                      .read_text(encoding="utf-8"))
    assert gate["passed"] is True and gate["gate"].startswith("max R ≤ τ: yes")
    assert _run(setup, runs.LOCAL, "step52-local-01")["status"] == "completed"
    local = json.loads((setup["artifacts"] / "phase5" / "step-5-2" / "step52-local-01" / runs.RESULTS_NAME)
                       .read_text(encoding="utf-8"))
    assert len(local["examples"]) == 3 and all(len(item["reason_codes"]) == 4 for item in local["examples"])
    with pytest.raises(ExplanationRefused, match="request-outside-development"):
        _run(setup, runs.LOCAL, "step52-local-02", identifiers=np.array([1], dtype=np.int64))


def test_commands_print_no_value(tmp_path, capsys):
    setup = _setup(tmp_path)
    code = runs.main(["global", "--repository-root", str(setup["root"]), "--refit-manifest", str(setup["manifest"]),
                      "--calibrator", str(setup["calibrator"]), "--artifacts-root", str(setup["artifacts"]),
                      "--run-id", "step52-global-01"])
    lines = capsys.readouterr().out.splitlines()
    assert code == 0 and len(lines) == 1
    assert re.fullmatch(r"global: completed; manifest SHA-256 [0-9a-f]{64}", lines[0])
    code = runs.main(["global", "--repository-root", str(setup["root"]), "--refit-manifest", str(setup["manifest"]),
                      "--calibrator", str(setup["calibrator"]), "--artifacts-root", str(setup["artifacts"]),
                      "--run-id", "step52-global-01"])
    assert code == 2 and capsys.readouterr().out.splitlines() == ["REFUSED: run-directory-exists"]


def _comparison_record(setup, run_id="step52-comparison-01"):
    path = setup["artifacts"] / "phase5" / "step-5-2" / run_id / runs.RESULTS_NAME
    return json.loads(path.read_text(encoding="utf-8"))


def test_comparison_completes_with_aggregates_only(tmp_path):
    setup = _setup(tmp_path)
    assert _run(setup, runs.COMPARISON, "step52-comparison-01")["status"] == "completed"
    record = _comparison_record(setup)
    assert record["shared_features"] == len(syn.SOURCES) and record["overlap_share"] == 1.0
    assert record["spearman"] is None and record["spearman_reason"] == "shared-set-below-s-min"
    assert 0.0 <= record["top_k_overlap"] <= 1.0 and 0.0 <= record["sign_agreement"] <= 1.0
    assert (record["k"], record["s_min"]) == (4, 10)
    assert not any(isinstance(value, list) for value in record.values())


def test_comparison_refuses_without_the_lrwoe_manifest_or_its_token(tmp_path):
    setup = _setup(tmp_path / "a")
    with pytest.raises(ExplanationRefused, match="lrwoe-manifest-missing"):
        _run(setup, runs.COMPARISON, "step52-comparison-01", lrwoe=False)
    rows = syn.phase5_tokens(tau="0.01", global_rows="ALL", drop=(locked_model.LRWOE,))
    setup = _setup(tmp_path / "b", phase5_rows=rows)
    with pytest.raises(ExplanationRefused, match="lrwoe-token-missing-or-malformed"):
        _run(setup, runs.COMPARISON, "step52-comparison-01")
    assert not setup["artifacts"].exists()


def test_comparison_refuses_a_split_record_that_differs(tmp_path):
    setup = _setup(tmp_path)
    path = setup["root"] / syn.splits.SPLITS_REL
    path.write_bytes(path.read_bytes() + b" ")
    with pytest.raises(ExplanationRefused, match="split-record-differs"):
        _run(setup, runs.COMPARISON, "step52-comparison-01")
    assert not setup["artifacts"].exists()


def test_comparison_refuses_a_feature_file_that_differs_before_any_row_is_read(tmp_path):
    setup = _setup(tmp_path)
    path = setup["root"] / "features" / "development.parquet"
    path.write_bytes(path.read_bytes() + b" ")
    calls = []
    with pytest.raises(ExplanationRefused, match="feature-file-differs"):
        _run(setup, runs.COMPARISON, "step52-comparison-01", reader=lambda p, c: calls.append(1))
    assert calls == [] and not setup["artifacts"].exists()


def test_comparison_request_outside_development_is_refused(tmp_path, monkeypatch):
    setup = _setup(tmp_path)
    monkeypatch.setattr(runs, "explained_identifiers", lambda development, tokens: np.append(development, 1))
    with pytest.raises(ExplanationRefused, match="request-outside-development"):
        _run(setup, runs.COMPARISON, "step52-comparison-01")
    assert not setup["artifacts"].exists()


def test_comparison_uses_the_same_rows_for_both_models(tmp_path, monkeypatch):
    setup = _setup(tmp_path)
    seen = {}
    explain, woe = runs.tree_shap.explain_rows, runs.comparison.woe_contributions

    def explain_spy(entry, rows, tau=None):
        seen["locked"] = rows[syn.ID].tolist()
        return explain(entry, rows, tau=tau)

    def woe_spy(fitted, rows):
        seen["woe"] = rows[syn.ID].tolist()
        return woe(fitted, rows)

    monkeypatch.setattr(runs.tree_shap, "explain_rows", explain_spy)
    monkeypatch.setattr(runs.comparison, "woe_contributions", woe_spy)
    _run(setup, runs.COMPARISON, "step52-comparison-01")
    assert seen["locked"] == seen["woe"] == setup["ids"].tolist()


def test_comparison_run_id_malformed_or_folder_existing_refuses(tmp_path):
    setup = _setup(tmp_path)
    with pytest.raises(ExplanationRefused, match="run-id-malformed"):
        _run(setup, runs.COMPARISON, "step52-global-01")
    _run(setup, runs.COMPARISON, "step52-comparison-01")
    with pytest.raises(ExplanationRefused, match="run-directory-exists"):
        _run(setup, runs.COMPARISON, "step52-comparison-01")


def test_comparison_cli_prints_the_status_line_only(tmp_path, capsys):
    setup = _setup(tmp_path)
    code = runs.main(["comparison", "--repository-root", str(setup["root"]), "--refit-manifest",
                      str(setup["manifest"]), "--calibrator", str(setup["calibrator"]), "--artifacts-root",
                      str(setup["artifacts"]), "--run-id", "step52-comparison-01", "--lrwoe-manifest",
                      str(setup["lrwoe"])])
    lines = capsys.readouterr().out.splitlines()
    assert code == 0 and len(lines) == 1
    assert re.fullmatch(r"comparison: completed; manifest SHA-256 [0-9a-f]{64}", lines[0])
