import hashlib
import importlib.util
import json
import os
import pickle
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from src.api import constants
from src.explain import locked_model
from src.explain.locked_model import ExplanationRefused
from src.explain.whatif import WhatifRefused
from src.pipeline import scoring_runs
from src.pipeline import whatif_runs as runs
from src.scoring.score import ScoringRefused

ROOT = Path(__file__).resolve().parents[1]
SERVED = {item["code"] for item in constants.CODES}
UNSET = object()
# One synthetic change per scorecard cell; each keeps the cells valid, so only the comparison with the token refuses.
CELL_CHANGES = {
    "C-1": {"SCORE_PDO": 38.0},
    "C-2": {"SCORE_ANCHOR_SCORE": 513.0},
    "C-3": {"SCORE_ANCHOR_ODDS": 14.0},
    "C-4": {"SCORE_DECIMALS": 1},
    "C-5": {"SCORE_LOW": 100.0},
    "C-6": {"GRADE_COUNT": 4, "GRADE_QUANTILES": (0.2, 0.5, 0.8), "LIMIT_CAPS": (1300.0, 3500.0, 7000.0, 9000.0),
            "LIMIT_MULTIPLES": (0.75, 1.5, 2.25, 3.0)},
    "C-7": {"GRADE_QUANTILES": (0.3, 0.67)},
    "C-8": {"LIMIT_CAPS": (1300.0, 3500.0, 7001.0)},
    "C-9": {"LIMIT_MULTIPLES": (0.75, 1.5, 2.5)},
    "C-10": {"LIMIT_INCOME_FIELD": "N2"},
    "C-11": {"LIMIT_NO_LIMIT_GRADES": ()},
    "C-12": {"LIMIT_UNIT": 50.0},
    "C-13": {"LIMIT_MISSING_INCOME": "exclude"},
    "C-14": {"GRADE_MIN_COUNT": 3},
}
# The grade count changes the length of three other cells, so their reasons come with it.
CARRIED_CELLS = {"C-6"}


def _helper():
    # Loaded by file path: under --import-mode=importlib the package ``tests`` is not importable by name.
    if "api_synthetic" not in sys.modules:
        spec = importlib.util.spec_from_file_location("api_synthetic", Path(__file__).with_name("api_synthetic.py"))
        module = importlib.util.module_from_spec(spec)
        sys.modules["api_synthetic"] = module
        spec.loader.exec_module(module)
    return sys.modules["api_synthetic"]


api = _helper()
syn = api.syn
LOCK = syn.lock_token("a" * 64, "b" * 64, "c" * 64)


@pytest.fixture(autouse=True, scope="module")
def isolated():
    # Only inside an isolated copy, recognised by the git ceiling of its run, must data and artifacts be absent.
    ceilings = [Path(item) for item in os.environ.get("GIT_CEILING_DIRECTORIES", "").split(os.pathsep) if item]
    if any(folder in ROOT.parents for folder in ceilings):
        for name in ("data", "artifacts"):
            assert not (ROOT / name).exists(), f"{name} exists beside the tests"


def served(code) -> str:
    assert code in SERVED, code
    return code


def refusal_of(error, call) -> list:
    with pytest.raises(error) as refused:
        call()
    return refused.value.reasons


def sha256(data) -> str:
    return hashlib.sha256(data).hexdigest()


def repository(directory, *, p6=None, p7=None, phase5=None, lock=LOCK, files=None) -> Path:
    """Commit the synthetic contracts, protocols and feature contract, with the given rows in place of the usual."""
    content = {
        scoring_runs.CONTRACT: syn.contract(api.p6_rows() if p6 is None else p6),
        scoring_runs.PROTOCOL: api.P6_PROTOCOL_TEXT,
        runs.CONTRACT: syn.contract(api.p7_rows() if p7 is None else p7),
        runs.PROTOCOL: api.P7_PROTOCOL_TEXT,
        runs.FEATURE_CONTRACT: json.dumps({"entries": api.contract_entries()}).encode("utf-8"),
        **(files or {}),
    }
    phase5 = syn.phase5_tokens(tau=api.TAU, global_rows="ALL") if phase5 is None else phase5
    return syn.repository(Path(directory) / "repo", lock, phase5, content)


@pytest.fixture(scope="module")
def baseline(tmp_path_factory):
    return repository(tmp_path_factory.mktemp("start-reasons"))


def test_the_unchanged_repository_passes_every_token_and_cell_check(baseline):
    tokens = scoring_runs.phase6_tokens(baseline)
    source = api.config_source()
    assert scoring_runs.compare_with_tokens(scoring_runs.config_cells(source), tokens) is not None
    assert scoring_runs.committed_cut_points(source, tokens) == tuple(api.SCORE_CONFIG["SCORE_CUT_POINTS"])
    assert locked_model.phase5_tokens(baseline)["tau"] == api.TAU
    assert runs.phase7_tokens(baseline)["missing"] == []
    assert isinstance(runs.feature_contract_entries(baseline), list)
    assert locked_model.lock_token(baseline)[0] == locked_model.LOCKED_ENTRY


@pytest.mark.parametrize("cell", sorted(CELL_CHANGES))
def test_a_configuration_cell_that_differs_from_its_token_is_refused(baseline, cell):
    tokens = scoring_runs.phase6_tokens(baseline)
    cells = scoring_runs.config_cells(api.config_source(**CELL_CHANGES[cell]))
    reasons = refusal_of(ScoringRefused, lambda: scoring_runs.compare_with_tokens(cells, tokens))
    code = served(f"cell-{cell}-differs")
    assert code in reasons if cell in CARRIED_CELLS else reasons == [code]


def _malformed(opening_text) -> str:
    return f"synthetic row {opening_text} OWNER-APPROVED]"


def _faulty_rows(rows, opening_text, fault) -> list:
    if fault == "malformed":
        return [*rows, ("OD-FAULT-1", _malformed(opening_text))]
    return [*rows, *(("OD-FAULT-1", cell) for _, cell in rows if opening_text in cell)]


def _faults(tokens, rows) -> list:
    """Return (token name, fault) for a malformed copy of every token and a repeat of each token the rows hold."""
    cases = [(name, "malformed") for name in tokens]
    cases += [(name, "repeated") for name, (opening_text, _) in tokens.items()
              if any(opening_text in cell for _, cell in rows)]
    return cases


@pytest.mark.parametrize("name, fault", _faults(scoring_runs.TOKENS, api.p6_rows()))
def test_a_malformed_or_repeated_scorecard_token_is_refused(tmp_path, name, fault):
    root = repository(tmp_path, p6=_faulty_rows(api.p6_rows(), scoring_runs.TOKENS[name][0], fault))
    assert refusal_of(ScoringRefused, lambda: scoring_runs.phase6_tokens(root)) == [
        served(f"{name.replace('_', '-')}-token-malformed-or-repeated")]


@pytest.mark.parametrize("name, fault", _faults(runs.TOKENS, api.p7_rows()))
def test_a_malformed_or_repeated_whatif_token_is_refused(tmp_path, name, fault):
    root = repository(tmp_path, p7=_faulty_rows(api.p7_rows(), runs.TOKENS[name][0], fault))
    assert refusal_of(WhatifRefused, lambda: runs.phase7_tokens(root)) == [
        served(f"{name.replace('_', '-')}-token-malformed-or-repeated")]


def test_cut_points_without_their_token_are_refused(tmp_path):
    opening_text = scoring_runs.TOKENS[scoring_runs.CUT_POINTS][0]
    root = repository(tmp_path, p6=[row for row in api.p6_rows() if opening_text not in row[1]])
    tokens = scoring_runs.phase6_tokens(root)
    assert refusal_of(ScoringRefused, lambda: scoring_runs.committed_cut_points(api.config_source(), tokens)) == [
        served("cut-points-token-missing")]


@pytest.mark.parametrize("name, fault", [(name, fault) for name in (locked_model.TAU, locked_model.GLOBAL_ROWS)
                                         for fault in ("malformed", "repeated")])
def test_a_malformed_or_repeated_explanation_token_is_refused(tmp_path, name, fault):
    rows = syn.phase5_tokens(tau=api.TAU, global_rows="ALL")
    opening_text = locked_model.TOKENS[name][0]
    if fault == "malformed":
        rows = syn.phase5_tokens(tau=None if name == locked_model.TAU else api.TAU,
                                 global_rows=None if name == locked_model.GLOBAL_ROWS else "ALL",
                                 extra=[f"{opening_text} OWNER-APPROVED]"])
    else:
        rows = syn.phase5_tokens(tau=api.TAU, global_rows="ALL",
                                 extra=[cell for _, cell in rows if opening_text in cell])
    root = repository(tmp_path, phase5=rows)
    assert refusal_of(ExplanationRefused, lambda: locked_model.phase5_tokens(root)) == [
        served(f"{name}-token-malformed-or-repeated")]


@pytest.mark.parametrize("lock, code", [
    ("synthetic lock row without its token", "lock-row-missing-or-not-approved"),
    (LOCK.replace(f"ENTRY: {locked_model.LOCKED_ENTRY}", "ENTRY: lightgbm-T"), "locked-entry-differs"),
], ids=["lock-row-missing", "other-entry"])
def test_a_lock_row_without_its_token_or_naming_another_entry_is_refused(tmp_path, lock, code):
    assert lock != LOCK
    root = repository(tmp_path, lock=lock)
    assert refusal_of(ExplanationRefused, lambda: locked_model.lock_token(root)) == [served(code)]


@pytest.mark.parametrize("failure", ["exit-status", "os-error"])
def test_a_failed_git_command_is_refused(baseline, monkeypatch, failure):
    def failed(*arguments):
        if failure == "os-error":
            raise OSError("planted")
        return SimpleNamespace(returncode=2)

    monkeypatch.setattr(locked_model.scorer, "_git", failed)
    assert refusal_of(ExplanationRefused, lambda: locked_model.committed_files(baseline, (runs.CONTRACT,))) == [
        served("git-command-failed")]


def test_a_head_that_moves_during_the_read_is_refused(baseline, monkeypatch):
    original = locked_model.scorer._git_output
    reads = []

    def moving(root, *arguments):
        if arguments[:1] == ("rev-parse",):
            reads.append(arguments)
            if len(reads) > 1:
                return b"0" * 40 + b"\n"
        return original(root, *arguments)

    monkeypatch.setattr(locked_model.scorer, "_git_output", moving)
    assert refusal_of(ExplanationRefused, lambda: locked_model.committed_files(baseline, (runs.CONTRACT,))) == [
        served("head-moved")]


def test_a_steady_head_gives_the_committed_files(baseline):
    state = locked_model.committed_files(baseline, (runs.CONTRACT,))
    assert list(state["files"]) == [runs.CONTRACT] and len(state["commit"]) == 40


def test_a_contract_that_is_not_utf8_is_refused():
    assert refusal_of(ExplanationRefused, lambda: locked_model.decision_rows(b"\xff")) == [
        served("malformed-contract")]
    assert [row_id for row_id, _ in locked_model.decision_rows(syn.contract([("OD-1", "cell")]))] == ["OD-1"]


def _manifest(data) -> bytes:
    return json.dumps({"artifacts": {locked_model.MODEL_KEY: sha256(data)}}).encode("utf-8")


def entry_files(directory, *, manifest=UNSET, refit=True, calibrator=True) -> tuple:
    """Write a refit, its manifest and a calibrator, leaving out what is asked, under a lock row of their hashes."""
    directory = Path(directory)
    folder = directory / "refit"
    folder.mkdir()
    data = pickle.dumps({"preprocessing": None, "estimator": None})
    if refit:
        (folder / locked_model.MODEL_KEY).write_bytes(data)
    manifest_bytes = _manifest(data) if manifest is UNSET else manifest
    manifest_path = folder / "run-manifest.json"
    if manifest_bytes is not None:
        manifest_path.write_bytes(manifest_bytes)
    calibrator_bytes = json.dumps({"a": syn.PLATT_A, "b": syn.PLATT_B, "converged": True}).encode("utf-8")
    calibrator_path = directory / "calibrator.json"
    if calibrator:
        calibrator_path.write_bytes(calibrator_bytes)
    lock = syn.lock_token(sha256(data), sha256(manifest_bytes or b""), sha256(calibrator_bytes))
    return repository(directory, lock=lock), manifest_path, calibrator_path


ENTRY_FAULTS = {
    "refit-manifest-missing": {"manifest": None},
    "refit-manifest-malformed": {"manifest": b"not a json document"},
    "refit-manifest-does-not-list-the-model-alone": {
        "manifest": json.dumps({"artifacts": {locked_model.MODEL_KEY: "0" * 64, "other": "0" * 64}}).encode("utf-8")},
    "refit-missing": {"refit": False},
    "calibrator-missing": {"calibrator": False},
}


@pytest.mark.parametrize("code", sorted(ENTRY_FAULTS))
def test_a_missing_or_malformed_part_of_the_locked_entry_is_refused(tmp_path, code):
    root, manifest_path, calibrator_path = entry_files(tmp_path, **ENTRY_FAULTS[code])
    assert refusal_of(ExplanationRefused,
                      lambda: locked_model.load_locked_entry(root, manifest_path, calibrator_path)) == [served(code)]


def test_a_complete_locked_entry_is_loaded(tmp_path):
    root, manifest_path, calibrator_path = entry_files(tmp_path)
    assert locked_model.is_locked(locked_model.load_locked_entry(root, manifest_path, calibrator_path))


@pytest.mark.parametrize("content", [b"{}", b'{"entries": {}}', b"\xff"],
                         ids=["entries-missing", "entries-not-a-list", "not-utf8"])
def test_a_malformed_feature_contract_is_refused(tmp_path, content):
    root = repository(tmp_path, files={runs.FEATURE_CONTRACT: content})
    assert refusal_of(WhatifRefused, lambda: runs.feature_contract_entries(root)) == [
        served("feature-contract-malformed")]
