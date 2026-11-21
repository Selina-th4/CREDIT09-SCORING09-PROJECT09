from pathlib import Path

import numpy as np
import pytest

from src.explain import development_rows as guard
from src.explain.locked_model import ExplanationRefused
from src.pipeline import splits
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

COLUMNS = list(syn.SOURCES)


@pytest.fixture(autouse=True, scope="module")
def isolated():
    syn.assert_isolated()


@pytest.fixture
def development(tmp_path):
    rows = syn.frame(n=60)
    identifiers = rows[syn.ID].to_numpy()[::-1].copy()
    split, sink, _ = syn.development_files(identifiers, rows)
    syn.place_development(tmp_path, split, sink)
    return {"root": tmp_path, "ids": identifiers, "split_sha": syn.sha256_bytes(split),
            "feature": tmp_path / "features/development.parquet", "feature_sha": syn.sha256_bytes(sink)}


def _spy():
    calls = []

    def reader(path, columns):
        calls.append(path)
        raise AssertionError("the reader must not be called")

    return reader, calls


def test_request_outside_development_is_refused(development):
    with pytest.raises(ExplanationRefused, match="request-outside-development"):
        guard.checked_request(np.array([1, 2], dtype=np.int64), development["ids"])


def test_mixed_request_is_refused_and_never_filtered(development):
    reader, calls = _spy()
    mixed = np.array([development["ids"][0], 1], dtype=np.int64)
    with pytest.raises(ExplanationRefused, match="request-outside-development"):
        guard.development_request(development["root"], mixed, development["split_sha"], development["feature"],
                                  development["feature_sha"], COLUMNS, reader=reader)
    assert calls == []


def test_guard_runs_before_any_feature_row_is_loaded(development):
    reader, calls = _spy()
    for request in (np.array([], dtype=np.int64), np.array([development["ids"][0]] * 2, dtype=np.int64)):
        with pytest.raises(ExplanationRefused):
            guard.development_request(development["root"], request, development["split_sha"],
                                      development["feature"], development["feature_sha"], COLUMNS, reader=reader)
    assert calls == []


def test_split_record_hash_mismatch_refuses(development):
    reader, calls = _spy()
    with pytest.raises(ExplanationRefused, match="split-record-differs"):
        guard.development_request(development["root"], development["ids"][:3], "f" * 64, development["feature"],
                                  development["feature_sha"], COLUMNS, reader=reader)
    assert calls == []


def test_feature_file_hash_mismatch_refuses_before_the_read(development):
    reader, calls = _spy()
    with pytest.raises(ExplanationRefused, match="feature-file-differs"):
        guard.development_request(development["root"], development["ids"][:3], development["split_sha"],
                                  development["feature"], "f" * 64, COLUMNS, reader=reader)
    assert calls == []


def test_development_request_is_returned_in_split_record_order(development):
    request = np.sort(development["ids"][:5])
    identifiers, rows = guard.development_request(development["root"], request, development["split_sha"],
                                                  development["feature"], development["feature_sha"], COLUMNS)
    assert identifiers.tolist() == development["ids"][:5].tolist()
    assert rows[syn.ID].tolist() == identifiers.tolist()
    assert list(rows.columns) == [syn.ID, *COLUMNS]


def test_committed_records_give_the_split_and_feature_hashes(tmp_path):
    rows = syn.frame(n=20)
    split, sink, committed = syn.development_files(rows[syn.ID].to_numpy(), rows)
    root = syn.repository(tmp_path / "repo", "no lock row", syn.phase5_tokens(), committed)
    assert guard.committed_split_sha256(root) == syn.sha256_bytes(split)
    path, sha256 = guard.committed_feature_file(root)
    assert path == root / "features/development.parquet" and sha256 == syn.sha256_bytes(sink)


def test_explain_code_has_no_seal_marker():
    tests = sorted((syn.ROOT / "tests").glob("test_phase5_explain_*.py"))
    assert len(tests) == 8
    files = sorted((syn.ROOT / "src" / "explain").glob("*.py")) + tests + [syn.ROOT / "tests" / "explain_synthetic.py"]
    for path in files:
        relative = Path(path).relative_to(syn.ROOT).as_posix()
        assert splits.scan_source(relative, path.read_text(encoding="utf-8")) == [], relative
