"""Synthetic tests of the approval check of the U scoring run: the hash comparison and its coincidence cases, the
manifest marker of a run approval, the EQUAL condition of a next-run approval, and the U scoring launcher."""

import hashlib
import json
import subprocess
import sys
import tempfile
import types
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

# Import src from the tree that holds this file, ahead of anything else on sys.path.
TREE_ROOT = Path(__file__).resolve().parents[1]
if sys.path[:1] != [str(TREE_ROOT)]:
    sys.path.insert(0, str(TREE_ROOT))

from src.models import artifacts, runner, scorer  # noqa: E402
from src.models import pipeline_common as common  # noqa: E402

KEY = common.KEY_COLUMN
LABEL = common.LABEL_COLUMN
NUMERIC = ["AMT_INCOME_TOTAL", "AMT_CREDIT", "FLAG_PHONE"]
STRING = ["NAME_CONTRACT_TYPE"]
ELIGIBLE = NUMERIC + STRING
DEVELOPMENT_ROWS = 600
GIT_IDENTITY = {
    "GIT_AUTHOR_NAME": "Synthetic Author",
    "GIT_AUTHOR_EMAIL": "author@example.invalid",
    "GIT_COMMITTER_NAME": "Synthetic Author",
    "GIT_COMMITTER_EMAIL": "author@example.invalid",
    "GIT_AUTHOR_DATE": "2026-01-01T00:00:00+00:00",
    "GIT_COMMITTER_DATE": "2026-01-01T00:00:00+00:00",
}
PROTOCOL_TEXT = b"synthetic protocol text\n"
PROTOCOL_SHA256 = hashlib.sha256(PROTOCOL_TEXT).hexdigest()
S1_ROW = ("OD-P3-901", "budget values decided [SLOT FILLED: S1]")
APPROVAL_CODE = "OD-P3-902"
RUN_ID = "u-scoring-run"
MANIFEST_SHA256 = hashlib.sha256(b"synthetic run manifest").hexdigest()
PINNED = hashlib.sha256(b"synthetic pinned identifiers").hexdigest()
FEATURE_TABLE_PIN = "3" * 64
LOADED_CHECKS = {"split_file_check": "equal", "identifier_check": "equal", "feature_table_check": "equal",
                 "feature_identifiers_check": "equal"}


def _approval_token(run="NEXT"):
    return f"[U-SCORING APPROVAL: OWNER-APPROVED; RUN: {run}; PROTOCOL-SHA256: {PROTOCOL_SHA256}]"


def _marker(digest=MANIFEST_SHA256):
    return f"[MANIFEST-SHA256: {digest}]"


def _plan_text(rows):
    lines = ["# Synthetic plan", "", "## 16. Decision record", "", "| ID | Decision | Source | UD |", "|---|---|---|---|"]
    for row in rows:
        code, decision, source = (*row, "synthetic")[:3]
        lines.append(f"| {code} | {decision} | {source} | none |")
    lines += ["", "## 17. Protocol version register", "",
              "| Version | Commit | SHA-256 of the protocol in that commit | Created by | Date |", "|---|---|---|---|---|",
              f"| 7 | `{'b' * 40}` | `{PROTOCOL_SHA256}` | OD-P3-901 (amendment); OD-P3-903 (approval) | synthetic |",
              "", "## 18. After the register", ""]
    return "\n".join(lines) + "\n"


def _git(repository, *arguments):
    return subprocess.run(
        ["git", "-C", str(repository), *arguments], env={**scorer.git_environment(), **GIT_IDENTITY},
        check=True, capture_output=True,
    )


def _repository(tmp_path, rows):
    """Create a temporary repository holding a synthetic plan and protocol at their paths, and commit them."""
    root = tmp_path / "repository"
    for relative, content in {scorer.PLAN_PATH: _plan_text(rows).encode("utf-8"), scorer.PROTOCOL_PATH: PROTOCOL_TEXT}.items():
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
    _git(root, "init", "-q")
    _git(root, "add", "--", scorer.PLAN_PATH, scorer.PROTOCOL_PATH)
    _git(root, "commit", "-q", "-m", "synthetic plan and protocol")
    return root


def _hash_record(model, fold, salt=""):
    return {
        "status": "hashed",
        "prediction_sha256": hashlib.sha256(f"{model}-{fold}{salt}".encode("utf-8")).hexdigest(),
        "row_count": 10,
        "key_sha256": hashlib.sha256(f"keys-{fold}".encode("utf-8")).hexdigest(),
    }


def _timing_manifest():
    entries = [
        {"job": {"job_kind": kind, "model": model, "fold": fold}, "status": "completed", "total_seconds": 1.5,
         "child": {"stages": {"preprocessing_fit": 0.25}}, "prediction": _hash_record(model, fold)}
        for model in artifacts.MODELS for fold in artifacts.FOLDS for kind in ("u", "pilot")
    ]
    return {"run_kind": "timing_record", "fold_jobs": entries}


def _scoring_manifest(skip=None, salt=None):
    entries = []
    for model in artifacts.MODELS:
        for fold in artifacts.FOLDS:
            if (model, fold) == skip:
                continue
            record = _hash_record(model, fold, salt if (model, fold) == ("lr", 1) and salt else "")
            entries.append({"job": {"job_kind": "u_scoring", "model": model, "fold": fold}, "prediction": record})
    return {"fold_jobs": entries}


def _blocked_comparison_manifest(outcome=("hash-differs",), skip=None):
    outcomes = {scorer.job_key(model, fold): {"outcome": list(outcome)} for model in artifacts.MODELS
                for fold in artifacts.FOLDS if (model, fold) != skip}
    return {"run_id": RUN_ID, "run_kind": "u-scoring",
            "u_hash_comparison": {"hash_comparison": "BLOCKED", "outcomes": outcomes}}


def _check(root, run=None, manifest_sha256=MANIFEST_SHA256, caller="scorer"):
    return scorer.approval_check(
        root, APPROVAL_CODE, caller=caller, timing_manifest=_timing_manifest(), scoring_manifests=(),
        run_manifest=run, run_manifest_sha256=manifest_sha256,
    )


def test_hash_comparison_keeps_its_names_and_values_in_the_scorer():
    assert scorer.compare_u_hashes is artifacts.compare_u_hashes and scorer.job_key is artifacts.job_key
    assert (scorer.EQUAL, scorer.COMPARISON_BLOCKED, scorer.U_JOB, scorer.U_SCORING_JOB, scorer.HASHED_STATUS) == (
        "EQUAL", "BLOCKED", "u", "u_scoring", "hashed",
    )
    assert scorer.HASH_REASONS == artifacts.HASH_REASONS and scorer.OVERRIDABLE_REASONS == artifacts.OVERRIDABLE_REASONS
    assert artifacts.compare_u_hashes(_timing_manifest(), _scoring_manifest(), False)["hash_comparison"] == "EQUAL"


def test_equal_pair_under_a_cross_version_change_records_both_hashes_and_blocks():
    result = artifacts.compare_u_hashes(_timing_manifest(), _scoring_manifest(), True)
    assert result["hash_comparison"] == "BLOCKED"
    for model in artifacts.MODELS:
        for fold in artifacts.FOLDS:
            item = result["outcomes"][artifacts.job_key(model, fold)]
            assert item["outcome"] == ["cross-version-change"]
            assert item["timing_sha256"] == item["scoring_sha256"] == _hash_record(model, fold)["prediction_sha256"]


def test_non_overridable_reason_is_recorded_beside_a_cross_version_change():
    result = artifacts.compare_u_hashes(_timing_manifest(), _scoring_manifest(skip=("rf", 2), salt="changed"), True)
    assert result["outcomes"][artifacts.job_key("rf", 2)]["outcome"] == ["missing-scoring-hash", "cross-version-change"]
    assert result["outcomes"][artifacts.job_key("lr", 1)]["outcome"] == ["hash-differs", "cross-version-change"]
    assert result["outcomes"][artifacts.job_key("lr", 0)]["outcome"] == ["cross-version-change"]


@pytest.mark.parametrize(
    "decision, state",
    [
        (_approval_token(RUN_ID), "missing"),
        (_approval_token(RUN_ID) + " " + _marker(), "equal"),
        (_approval_token(RUN_ID) + " " + _marker() + " " + _marker(), "repeated"),
        (_approval_token(RUN_ID) + " [MANIFEST-SHA256: abc]", "malformed"),
        (_approval_token(RUN_ID) + " [MANIFEST-SHA256: " + MANIFEST_SHA256.upper() + "]", "malformed"),
        (_approval_token(RUN_ID) + " " + _marker("0" * 64), "mismatched"),
    ],
)
def test_manifest_marker_states(decision, state):
    assert scorer.manifest_marker(decision, MANIFEST_SHA256) == state


def test_manifest_marker_without_a_manifest_hash_is_mismatched():
    assert scorer.manifest_marker(_approval_token(RUN_ID) + " " + _marker(), None) == "mismatched"


@pytest.mark.parametrize(
    "row, reasons",
    [
        ((APPROVAL_CODE, _approval_token(RUN_ID)), ["approval-order-not-established"]),
        ((APPROVAL_CODE, _approval_token(RUN_ID) + " [MANIFEST-SHA256: abc]"),
         ["manifest-marker-malformed", "approval-order-not-established"]),
        ((APPROVAL_CODE, _approval_token(RUN_ID) + " " + _marker() + " " + _marker()),
         ["manifest-marker-repeated", "approval-order-not-established"]),
        ((APPROVAL_CODE, _approval_token(RUN_ID) + " " + _marker("0" * 64)),
         ["manifest-marker-mismatched", "approval-order-not-established"]),
        ((APPROVAL_CODE, _approval_token(RUN_ID), _marker()), ["approval-order-not-established"]),
        ((APPROVAL_CODE, _approval_token(RUN_ID) + " " + _marker()), ["run-approval-closed"]),
    ],
)
def test_run_approval_fails_closed_on_its_marker_and_stays_closed_with_an_equal_one(tmp_path, row, reasons):
    root = _repository(tmp_path, [S1_ROW, row])
    assert _check(root, run=_blocked_comparison_manifest()) == {"status": "blocked", "reasons": reasons}


def test_run_approval_refuses_a_non_overridable_reason_beside_a_cross_version_change(tmp_path):
    root = _repository(tmp_path, [S1_ROW, (APPROVAL_CODE, _approval_token(RUN_ID) + " " + _marker())])
    run = _blocked_comparison_manifest(outcome=("row-identity-mismatch", "cross-version-change"))
    assert _check(root, run=run)["reasons"] == ["reason-not-overridable", "run-approval-closed"]


def test_run_approval_refuses_a_run_without_an_outcome_for_every_job(tmp_path):
    root = _repository(tmp_path, [S1_ROW, (APPROVAL_CODE, _approval_token(RUN_ID) + " " + _marker())])
    run = _blocked_comparison_manifest(skip=("lightgbm", 4))
    assert _check(root, run=run)["reasons"] == ["job-outcome-missing", "run-approval-closed"]


def test_run_approval_never_authorises_the_launcher_even_with_an_equal_marker(tmp_path):
    root = _repository(tmp_path, [S1_ROW, (APPROVAL_CODE, _approval_token(RUN_ID) + " " + _marker())])
    assert _check(root, run=_blocked_comparison_manifest(), caller="launcher")["reasons"] == [
        "run-approval-for-launcher", "run-approval-closed",
    ]


def _oof_columns():
    rng = np.random.default_rng(42)
    rows = 500
    folds = np.arange(rows) % 5
    labels = (rng.random(rows) < 0.3).astype(np.int64)
    probabilities = np.clip(0.3 * labels + 0.7 * rng.random(rows), 0.01, 0.99)
    return folds, np.arange(rows), labels, probabilities


def _scoring_inputs(tmp_path, comparison):
    """Write a timing record and a U scoring run with the predictions of model lr; return their directories."""
    timing_directory = tmp_path / "timing-record"
    timing_directory.mkdir()
    (timing_directory / artifacts.MANIFEST_NAME).write_bytes(artifacts.canonical_json(_timing_manifest()))
    runs = tmp_path / "scoring-runs"
    directory = runs / RUN_ID
    directory.mkdir(parents=True)
    relative = artifacts.oof_predictions_path("lr")
    artifacts.write_oof_predictions(directory / relative, *_oof_columns())
    manifest = {"run_id": RUN_ID, "run_kind": "u-scoring", "artifacts": {relative: artifacts.file_sha256(directory / relative)}}
    if comparison is not None:
        manifest["u_hash_comparison"] = comparison
    (directory / artifacts.MANIFEST_NAME).write_bytes(artifacts.canonical_json(manifest))
    return timing_directory, runs, directory


def _score(root, timing_directory, runs, directory, *extra):
    return scorer.main([
        "--repository-root", str(root), "--approval-code", APPROVAL_CODE, "--run-directory", str(directory),
        "--timing-run-directory", str(timing_directory), "--scoring-runs-directory", str(runs), *extra,
    ])


def test_next_approval_scores_a_model_whose_run_records_equal(tmp_path, capsys):
    root = _repository(tmp_path, [S1_ROW, (APPROVAL_CODE, _approval_token())])
    timing_directory, runs, directory = _scoring_inputs(tmp_path, {"hash_comparison": "EQUAL", "outcomes": {}})
    assert _score(root, timing_directory, runs, directory, "--model", "lr") == 0
    assert capsys.readouterr().out == "SCORED\n"
    scores = json.loads((directory / "lr" / scorer.SCORES_NAME).read_bytes())
    folds, _, labels, probabilities = _oof_columns()
    assert scores["per_fold"] == scorer.registered_metrics(folds, labels, probabilities)["per_fold"]
    assert scores["model"] == "lr" and scores["approval"]["run"] == "NEXT"


@pytest.mark.parametrize(
    "comparison",
    [None, "EQUAL", {"outcomes": {}}, {"hash_comparison": "equal"}, {"hash_comparison": "BLOCKED", "outcomes": {}}],
)
def test_next_approval_needs_equal_in_the_manifest_of_the_run_under_check(tmp_path, capsys, comparison):
    root = _repository(tmp_path, [S1_ROW, (APPROVAL_CODE, _approval_token())])
    timing_directory, runs, directory = _scoring_inputs(tmp_path, comparison)
    assert _score(root, timing_directory, runs, directory, "--model", "lr") == 2
    assert capsys.readouterr().out == "BLOCKED: comparison-not-equal\n"
    assert not (directory / "lr" / scorer.SCORES_NAME).exists()


def test_model_option_reads_only_that_models_file(tmp_path, capsys):
    root = _repository(tmp_path, [S1_ROW, (APPROVAL_CODE, _approval_token())])
    timing_directory, runs, directory = _scoring_inputs(tmp_path, {"hash_comparison": "EQUAL", "outcomes": {}})
    assert _score(root, timing_directory, runs, directory, "--model", "rf") == 2
    assert capsys.readouterr().out == "BLOCKED: predictions-missing-or-changed\n"


def _record_directory(tmp_path, manifest):
    directory = tmp_path / "artifacts" / "phase3" / "step-3-3" / "step33-record-01"
    directory.mkdir(parents=True)
    (directory / artifacts.MANIFEST_NAME).write_bytes(artifacts.canonical_json(manifest))
    return directory


def test_approval_check_of_the_launcher_runs_in_a_child_process(monkeypatch, tmp_path):
    record = _record_directory(tmp_path, _timing_manifest())
    scoring_runs = record.parent
    root = _repository(tmp_path, [S1_ROW, (APPROVAL_CODE, _approval_token())])
    parent = tmp_path / "approval-work"
    parent.mkdir()
    created = []

    class Recorded(tempfile.TemporaryDirectory):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            created.append(Path(self.name))

    monkeypatch.setattr(runner, "tempfile", types.SimpleNamespace(TemporaryDirectory=Recorded))

    def check(code, timing_record_directory):
        return runner.run_approval_check(
            root, code, timing_record_directory, scoring_runs, code_root=TREE_ROOT, work_parent=parent
        )

    outcome = check(APPROVAL_CODE, record)
    head = _git(root, "rev-parse", "HEAD").stdout.decode("ascii").strip()
    assert outcome == {
        "status": "approved", "approval_code": APPROVAL_CODE, "run": "NEXT", "commit": head,
        "plan_sha256": hashlib.sha256((root / scorer.PLAN_PATH).read_bytes()).hexdigest(),
        "protocol_sha256": PROTOCOL_SHA256,
    }
    assert check("OD-P3-999", record) == {"status": "blocked", "reasons": ["approval-missing"]}
    assert check(APPROVAL_CODE, tmp_path / "absent") == {"status": "blocked", "reasons": ["unreadable-input"]}
    # Each call works in a directory of its own under the given parent, removed when the call returns.
    assert len(created) == len(set(created)) == 3
    assert all(path.parent == parent for path in created)
    assert not any(path.exists() for path in created) and not any(parent.iterdir())


def _development():
    rng = np.random.default_rng(42)
    income = rng.normal(0.0, 1.0, DEVELOPMENT_ROWS)
    frame = pd.DataFrame(
        {
            KEY: np.arange(100000, 100000 + DEVELOPMENT_ROWS, dtype=np.int64),
            "AMT_INCOME_TOTAL": income,
            "AMT_CREDIT": rng.normal(0.0, 1.0, DEVELOPMENT_ROWS),
            "FLAG_PHONE": (rng.random(DEVELOPMENT_ROWS) < 0.3).astype(np.float64),
            "NAME_CONTRACT_TYPE": rng.choice(np.array(["Cash loans", "Revolving loans"], dtype=object), DEVELOPMENT_ROWS),
        }
    )
    frame[LABEL] = (rng.random(DEVELOPMENT_ROWS) < 1.0 / (1.0 + np.exp(1.0 - income))).astype(np.int64)
    folds = rng.permutation(np.arange(DEVELOPMENT_ROWS) % 5)
    return frame, folds


def _fake_values(positions):
    return 0.2 + 0.6 * (np.asarray(positions) % 7) / 7.0


def _fake_run_fold_job(spec, fold_data, *, code_root, work_directory, **options):
    values = _fake_values(fold_data.valid_positions)
    margins = None if spec["model"] == "rf" else np.log(values / (1.0 - values))
    entry = {"job": {field: spec[field] for field in runner.JOB_SUMMARY_FIELDS}, "status": "completed",
             "reasons": [], "child": None, "prediction": runner.prediction_hash(fold_data.valid_positions, values)}
    return runner.FoldJobOutcome(status="completed", entry=entry, values=values, margins=margins)


def _matching_timing_record(development, folds):
    entries = []
    for model in artifacts.MODELS:
        for fold in artifacts.FOLDS:
            positions = runner.split_fold(development, folds, fold).valid_positions
            entries.append({"job": {"job_kind": "u", "model": model, "fold": fold},
                            "prediction": runner.prediction_hash(positions, _fake_values(positions))})
    return {"run_kind": "timing_record", "fold_jobs": entries}


def _launch_arguments(tmp_path, record, **changes):
    configuration = {"numeric_predictors": NUMERIC, "string_predictors": STRING, "eligible_predictors": ELIGIBLE,
                     "excluded_sources": []}
    data = json.dumps(configuration).encode("utf-8")
    configuration_path = tmp_path / "configuration-d.json"
    configuration_path.write_bytes(data)
    root = tmp_path / "repository"
    root.mkdir(exist_ok=True)
    values = {
        "--repository-root": str(root),
        "--split-file": str(root / runner.SPLIT_FILE_PATH),
        "--pinned-split-file-sha256": "1" * 64,
        "--feature-table": str(root / runner.FEATURE_TABLE_PATH),
        "--pinned-feature-table-sha256": FEATURE_TABLE_PIN,
        "--pinned-identifiers-sha256": PINNED,
        "--pinned-identifiers-source-sha256": "2" * 64,
        "--configuration-file": str(configuration_path),
        "--configuration-sha256": hashlib.sha256(data).hexdigest(),
        "--artifacts-root": str(tmp_path / "artifacts"),
        "--run-id": "step33-uscoring-01",
        "--code-commit": "f" * 40,
        "--protocol-version": "8",
        "--protocol-sha256": "e" * 64,
        "--approval-code": APPROVAL_CODE,
        "--timing-record-directory": str(record),
        "--scoring-runs-directory": str(record.parent),
        "--cross-version-change": "no",
        **changes,
    }
    return ["u-scoring", *[item for pair in values.items() for item in pair]]


def _approved(*args, **kwargs):
    return {"status": "approved", "approval_code": APPROVAL_CODE, "run": "NEXT", "commit": "a" * 40,
            "plan_sha256": "b" * 64, "protocol_sha256": "e" * 64}


def test_u_scoring_launcher_loads_and_fits_nothing_without_approval(monkeypatch, tmp_path, capsys):
    record = _record_directory(tmp_path, _timing_manifest())

    def refuse(*args, **kwargs):
        raise AssertionError("rows were loaded before the approval")

    monkeypatch.setattr(runner, "run_approval_check", lambda *args, **kwargs: {"status": "blocked",
                                                                              "reasons": ["approval-missing"]})
    monkeypatch.setattr(runner, "load_development_rows", refuse)
    assert runner.main(_launch_arguments(tmp_path, record)) == 2
    assert capsys.readouterr().out == "BLOCKED: approval-missing\n"
    assert not (record.parent / "step33-uscoring-01").exists()


def test_u_scoring_launcher_passes_only_the_pinned_identifier_hash(monkeypatch, tmp_path, capsys):
    record = _record_directory(tmp_path, _timing_manifest())
    calls = []

    def load(*args, **kwargs):
        calls.append((args, kwargs))
        return runner.DevelopmentLoad(status="blocked", reasons=["development-identifiers-hash-differs-from-its-pin"])

    monkeypatch.setattr(runner, "run_approval_check", _approved)
    monkeypatch.setattr(runner, "load_development_rows", load)
    assert runner.main(_launch_arguments(tmp_path, record)) == 2
    assert capsys.readouterr().out == "BLOCKED: development-identifiers-hash-differs-from-its-pin\n"
    assert len(calls) == 1
    (root, configurations), keywords = calls[0]
    assert root == tmp_path / "repository"
    assert keywords == {"pinned_split_file_sha256": "1" * 64, "pinned_identifiers_sha256": PINNED,
                        "pinned_feature_table_sha256": FEATURE_TABLE_PIN}
    assert "feature_table_identifiers" not in keywords and set(configurations) == {"U"}


def test_u_scoring_launcher_runs_the_25_jobs_after_approval_and_records_the_comparison(monkeypatch, tmp_path, capsys):
    development, folds = _development()
    record = _record_directory(tmp_path, _matching_timing_record(development, folds))
    load = runner.DevelopmentLoad(status="loaded", reasons=[], development=development[[KEY, LABEL, *NUMERIC, *STRING]],
                                  folds=folds, split_file_sha256="1" * 64)
    monkeypatch.setattr(runner, "run_approval_check", _approved)
    monkeypatch.setattr(runner, "load_development_rows", lambda *args, **kwargs: load)
    monkeypatch.setattr(runner, "run_fold_job", _fake_run_fold_job)
    assert runner.main(_launch_arguments(tmp_path, record)) == 0
    output = capsys.readouterr().out
    assert output.startswith("U SCORING RUN: completed; hash_comparison EQUAL; manifest SHA-256 ")
    directory = record.parent / "step33-uscoring-01"
    manifest = json.loads((directory / artifacts.MANIFEST_NAME).read_bytes())
    assert output.strip().endswith(artifacts.file_sha256(directory / artifacts.MANIFEST_NAME))
    assert [entry["job"]["job_kind"] for entry in manifest["fold_jobs"]] == ["u_scoring"] * 25
    assert manifest["approval"] == _approved() and manifest["inputs"]["approval_code"] == APPROVAL_CODE
    assert manifest["inputs"]["timing_record_sha256"] == artifacts.file_sha256(record / artifacts.MANIFEST_NAME)
    assert manifest["inputs"]["pinned_identifiers_source_key"] == "membership.hashes.development_ids"
    assert all((directory / artifacts.oof_predictions_path(model)).is_file() for model in artifacts.MODELS)
    assert PINNED not in output


def test_u_scoring_launcher_refuses_a_directory_without_a_timing_record(monkeypatch, tmp_path, capsys):
    record = _record_directory(tmp_path, {"run_kind": "timing", "fold_jobs": []})
    monkeypatch.setattr(runner, "run_approval_check", _approved)
    assert runner.main(_launch_arguments(tmp_path, record)) == 2
    assert capsys.readouterr().out.startswith("REFUSED: ")


def test_u_scoring_run_records_the_checks_of_the_loaded_rows(monkeypatch, tmp_path, capsys):
    development, folds = _development()
    record = _record_directory(tmp_path, _matching_timing_record(development, folds))
    load = runner.DevelopmentLoad(status="loaded", reasons=[], development=development[[KEY, LABEL, *NUMERIC, *STRING]],
                                  folds=folds, split_file_sha256="1" * 64, checks=LOADED_CHECKS)
    monkeypatch.setattr(runner, "run_approval_check", _approved)
    monkeypatch.setattr(runner, "load_development_rows", lambda *args, **kwargs: load)
    monkeypatch.setattr(runner, "run_fold_job", _fake_run_fold_job)
    assert runner.main(_launch_arguments(tmp_path, record)) == 0
    capsys.readouterr()
    manifest = json.loads((record.parent / "step33-uscoring-01" / artifacts.MANIFEST_NAME).read_bytes())
    assert manifest["development_checks"] == LOADED_CHECKS


def test_u_scoring_launcher_refuses_a_feature_table_outside_the_root_before_the_approval(monkeypatch, tmp_path, capsys):
    record = _record_directory(tmp_path, _timing_manifest())

    def refuse(*args, **kwargs):
        raise AssertionError("the approval check or the load ran")

    monkeypatch.setattr(runner, "run_approval_check", refuse)
    monkeypatch.setattr(runner, "load_development_rows", refuse)
    arguments = _launch_arguments(tmp_path, record, **{"--feature-table": str(tmp_path / "feature_table.parquet")})
    assert runner.main(arguments) == 2
    assert capsys.readouterr().out == "REFUSED: the feature table is not the one under the repository root\n"
