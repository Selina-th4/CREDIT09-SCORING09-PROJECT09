import datetime
import hashlib
import json
import os
import pickle
import re
import subprocess

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import pytest
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression

from src import config
from src.paths import PROJECT_ROOT
from src.models import artifacts, opening, scorer
from src.models import development_evaluation as de
from src.models import sealed_evaluation as se
from src.pipeline import splits

ID, TARGET = config.ID_COLUMN, config.TARGET_COLUMN
TODAY = datetime.date(2026, 12, 1)
ENTRY = "lr-T"
TEST_SETTINGS = {**se.FIXED_SETTINGS, "n_samples": 20}
PROTOCOL = "# Protocol\n\n## 17. Version register\n\n| Version | Commit | SHA-256 | Created by | Date |\n|---|---|---|---|---|\n" \
           "| 1 | c | s | r | d |\n"


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def _stat(path):
    # Metadata only: the real sealed files are never opened by these tests.
    if not path.exists():
        return None
    s = path.stat()
    return s.st_size, s.st_mtime_ns, s.st_ino


@pytest.fixture(autouse=True)
def real_seal_untouched(monkeypatch):
    paths = [PROJECT_ROOT / rel for rel in splits.artifact_paths()]
    before = [_stat(p) for p in paths]
    monkeypatch.setattr(se, "FIXED_SETTINGS", TEST_SETTINGS)
    yield
    assert [_stat(p) for p in paths] == before


def _git(root, *arguments):
    env = {**scorer.git_environment(), "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
           "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid"}
    subprocess.run(["git", "-C", str(root), *arguments], env=env, check=True, capture_output=True)


def _model_files(tmp_path):
    rng = np.random.default_rng(0)
    frame = pd.DataFrame({"x": rng.normal(size=200)})
    labels = (frame["x"] + rng.normal(size=200) > 0).astype(np.int64)
    preprocessing = ColumnTransformer([("x", "passthrough", ["x"])]).fit(frame)
    # The project's preprocessors carry their predictor lists; the synthetic one is given the same attributes.
    preprocessing.numeric_predictors, preprocessing.string_predictors = ["x"], []
    estimator = LogisticRegression().fit(preprocessing.transform(frame), labels)
    files = {
        "refit": pickle.dumps({"preprocessing": preprocessing, "estimator": estimator}, protocol=5),
        "manifest": b'{"run": "synthetic"}',
        "calibrator": json.dumps({"a": 1.0, "b": 0.0, "converged": True, "eps_rf": None}).encode(),
    }
    paths = {}
    for name, data in files.items():
        paths[name] = tmp_path / f"{name}.bin"
        paths[name].write_bytes(data)
    return paths, {name: _sha(data) for name, data in files.items()}


def _evaluation_run(tmp_path, cut_off=0.5, rate=0.3):
    directory = tmp_path / "evaluation"
    directory.mkdir()
    per_fold = {str(fold): {"lift": [2.0 - 0.1 * d - 0.01 * fold for d in range(10)],
                            "cumulative_gain": [0.1 * (d + 1) for d in range(10)]} for fold in artifacts.FOLDS}
    summary = {name: {"mean": 0.5, "sd": 0.1} for name in de.SCALAR_METRICS}
    result = {"rate": rate, "entries": {ENTRY: {"cut_off": cut_off, "fold_summary": summary, "per_fold": per_fold}}}
    data = artifacts.canonical_json(result)
    (directory / de.EVALUATION_NAME).write_bytes(data)
    manifest = {"run_kind": de.EVALUATION_RUN, "status": de.COMPLETED, "files": {de.EVALUATION_NAME: _sha(data)}}
    return directory / artifacts.MANIFEST_NAME, artifacts.write_run_manifest(directory, manifest)


def _command(tmp_path, paths, evaluation, **changes):
    command = {
        "run_id": "step44-opening-01",
        "artifacts_root": str(tmp_path / "artifacts"),
        "sealed_root": str(tmp_path / "sealed"),
        "refit_path": str(paths["refit"]),
        "refit_manifest_path": str(paths["manifest"]),
        "calibrator_path": str(paths["calibrator"]),
        "evaluation_manifest_path": str(evaluation[0]),
        "evaluation_manifest_sha256": evaluation[1],
        "settings": TEST_SETTINGS,
        "tie_order": se.TIE_ORDER,
    }
    command.update(changes)
    path = tmp_path / "command.json"
    path.write_bytes(json.dumps(command, indent=2).encode("utf-8"))
    return path


def _repository(tmp_path, shas, command_sha, date=TODAY):
    root = tmp_path / "repo"
    (root / os.path.dirname(opening.CONTRACT_PATH)).mkdir(parents=True)
    (root / opening.PROTOCOL_PATH).write_text(PROTOCOL, encoding="utf-8")
    cells = {
        "OD-P4-4": "[F-01 DECISION: OWNER-APPROVED]",
        "OD-P4-6": (f"[LOCK ROW: OWNER-APPROVED; ENTRY: {ENTRY}; PROTOCOL-VERSION: 1; PROTOCOL-SHA256: "
                    f"{_sha(PROTOCOL.encode('utf-8'))}; REFIT-SHA256: {shas['refit']}; REFIT-MANIFEST-SHA256: "
                    f"{shas['manifest']}; CALIBRATOR-SHA256: {shas['calibrator']}]"),
        "OD-P4-9": f"[AG-OPEN GRANT: OWNER-APPROVED; COMMAND-FILE-SHA256: {command_sha}; FEATURE-TABLE-SHA256: {'0' * 64}]",
        "OD-P4-10": "[UD-27 RESOLUTION: OWNER-APPROVED]",
        "OD-P4-13": "[F-01 CASE: OWNER-APPROVED; CASE: 2]",
        "OD-P4-15": f"[SEAL CHECKS: OWNER-RECORDED; S-1: PASS; S-2: PASS; S-3: PASS; DATE: {date.isoformat()}]",
    }
    rows = "\n".join(f"| {code} | {cell} | now |" for code, cell in cells.items())
    contract = "# Contract\n\n## H. Rows\n\n| ID | Proposed content | When |\n|---|---|---|\n" + rows + "\n"
    (root / opening.CONTRACT_PATH).write_text(contract, encoding="utf-8")
    _git(root, "init", "-q")
    _git(root, "add", opening.CONTRACT_PATH, opening.PROTOCOL_PATH)
    _git(root, "commit", "-q", "-m", "synthetic")
    return root


def _setup(tmp_path, date=TODAY, **changes):
    paths, shas = _model_files(tmp_path)
    evaluation = _evaluation_run(tmp_path)
    command = _command(tmp_path, paths, evaluation, **changes)
    root = _repository(tmp_path, shas, _sha(command.read_bytes()), date=date)
    return root, command


def _stub_table():
    rng = np.random.default_rng(3)
    ids = np.arange(5000, 5080, dtype=np.int64)
    return pa.table({ID: pa.array(ids[::-1].copy(), pa.int64()), "x": pa.array(rng.normal(size=ids.size), pa.float64()),
                     TARGET: pa.array((np.arange(ids.size) % 3 == 0).astype(np.int64), pa.int64())})


class _Reader:
    def __init__(self):
        self.calls = []

    def __call__(self, root, event, expected_sha256):
        self.calls.append((event["phase"], expected_sha256))
        return _stub_table()


def _directory(command):
    return se.run_directory(json.loads(command.read_bytes()))


def test_check_approves_a_complete_record_and_writes_nothing(tmp_path):
    root, command = _setup(tmp_path)
    prepared = se.check(root, command, today=TODAY)
    assert prepared["status"] == opening.APPROVED and prepared["entry"] == ENTRY
    assert prepared["command_file_sha256"] == _sha(command.read_bytes())
    assert not (tmp_path / "artifacts").exists()


def test_a_command_file_that_differs_from_the_grant_refuses_before_it_is_parsed(tmp_path):
    root, command = _setup(tmp_path)
    command.write_bytes(b"not json at all")
    with pytest.raises(se.RunRefused) as refused:
        se.check(root, command, today=TODAY)
    assert refused.value.reasons == ["command-file-differs"]


@pytest.mark.parametrize("changes, reason", [
    ({"settings": {**TEST_SETTINGS, "seed": 7}}, "settings-differ-from-the-development-runs"),
    ({"tie_order": "file order"}, "tie-order-differs"),
    ({"run_id": "step44-other-01"}, "run-id-malformed"),
    ({"refit_path": ""}, "command-file-item-malformed"),
    ({"evaluation_manifest_sha256": "f" * 63}, "command-file-item-malformed"),
])
def test_a_malformed_command_file_refuses(tmp_path, changes, reason):
    root, command = _setup(tmp_path, **changes)
    with pytest.raises(se.RunRefused) as refused:
        se.check(root, command, today=TODAY)
    assert refused.value.reasons == [reason]


def test_an_extra_command_field_refuses(tmp_path):
    root, command = _setup(tmp_path, extra="x")
    with pytest.raises(se.RunRefused) as refused:
        se.check(root, command, today=TODAY)
    assert refused.value.reasons == ["command-file-fields-differ"]


def test_an_evaluation_manifest_that_differs_refuses(tmp_path):
    root, command = _setup(tmp_path, evaluation_manifest_sha256="f" * 64)
    with pytest.raises(se.RunRefused) as refused:
        se.check(root, command, today=TODAY)
    assert refused.value.reasons == ["manifest-differs"]


def test_an_opening_refusal_is_reported_before_the_reader_is_called(tmp_path):
    root, command = _setup(tmp_path)
    reader = _Reader()
    with pytest.raises(opening.OpeningRefused) as refused:
        se.open_once(root, command, today=TODAY - datetime.timedelta(days=1), reader=reader, out=lambda line: None)
    assert "seal-checks-not-today" in refused.value.reasons
    assert reader.calls == []
    assert not _directory(command).exists()


def test_the_opening_records_the_prediction_hash_before_any_metric(tmp_path, monkeypatch):
    root, command = _setup(tmp_path)
    reader, events = _Reader(), []
    real_metrics = opening.metrics_from_file

    def metrics(path, expected_sha256, settings):
        events.append(("metrics", expected_sha256, settings["cut_off"]))
        return real_metrics(path, expected_sha256, settings)

    monkeypatch.setattr(opening, "metrics_from_file", metrics)
    outcome = se.open_once(root, command, today=TODAY, reader=reader, out=lambda line: events.append(("out", line)))
    directory = _directory(command)
    sha = _sha((directory / se.PREDICTIONS_NAME).read_bytes())
    assert events[0] == ("out", f"predictions SHA-256 {sha}")
    assert events[1] == ("metrics", sha, 0.5)
    assert (directory / se.PREDICTIONS_HASH_NAME).read_text(encoding="ascii") == f"{sha}\n"
    assert len(reader.calls) == 1
    manifest = json.loads((directory / artifacts.MANIFEST_NAME).read_bytes())
    assert outcome["manifest_sha256"] == _sha((directory / artifacts.MANIFEST_NAME).read_bytes())
    assert manifest["predictions_sha256"] == sha and manifest["recomputed"] is False
    assert manifest["files"][se.METRICS_NAME] == _sha((directory / se.METRICS_NAME).read_bytes())
    assert manifest["command_file_sha256"] == _sha(command.read_bytes())


def test_the_metrics_file_holds_every_metric_with_its_band_and_the_extras(tmp_path):
    root, command = _setup(tmp_path)
    se.open_once(root, command, today=TODAY, reader=_Reader(), out=lambda line: None)
    record = json.loads((_directory(command) / se.METRICS_NAME).read_bytes())
    expected = {"auc", "gini", "ks", "ks_at_cut_off", "pcc", "partial_gini", "h_measure", "brier", "log_loss", "ece",
                "pr_auc", "lift", "cumulative_gain", "calibration_slope", "calibration_intercept"}
    assert set(record["metrics"]) == expected
    assert record["metrics"]["auc"]["interval"] == "delong"
    assert record["metrics"]["auc"]["cv_band"]["cv_mean"] == 0.5
    assert len(record["metrics"]["lift"]["cv_band"]) == 10
    assert record["entry"] == ENTRY and record["cut_off"] == 0.5 and record["development_rate"] == 0.3
    assert 0.0 <= record["achieved_share"] <= 1.0
    assert isinstance(record["calibration_slope_converged"], bool)


def test_the_prediction_file_follows_the_identifier_order(tmp_path):
    root, command = _setup(tmp_path)
    se.open_once(root, command, today=TODAY, reader=_Reader(), out=lambda line: None)
    table = pq.read_table(_directory(command) / se.PREDICTIONS_NAME)
    ids = table.column(ID).to_numpy()
    assert np.array_equal(ids, np.sort(ids))


def test_a_second_opening_refuses_and_never_calls_the_reader(tmp_path):
    root, command = _setup(tmp_path)
    se.open_once(root, command, today=TODAY, reader=_Reader(), out=lambda line: None)
    reader = _Reader()
    with pytest.raises(se.RunRefused) as refused:
        se.open_once(root, command, today=TODAY, reader=reader, out=lambda line: None)
    assert refused.value.reasons == ["run-directory-exists"]
    assert reader.calls == []


def test_metrics_are_recomputed_from_the_prediction_file_without_the_reader(tmp_path, monkeypatch):
    root, command = _setup(tmp_path)
    real_metrics = opening.metrics_from_file

    def failing(path, expected_sha256, settings):
        raise MemoryError

    monkeypatch.setattr(opening, "metrics_from_file", failing)
    with pytest.raises(MemoryError):
        se.open_once(root, command, today=TODAY, reader=_Reader(), out=lambda line: None)
    directory = _directory(command)
    assert (directory / se.PREDICTIONS_HASH_NAME).is_file() and not (directory / se.METRICS_NAME).exists()
    monkeypatch.setattr(opening, "metrics_from_file", real_metrics)
    monkeypatch.setattr(opening, "run_opening", lambda *arguments, **keywords: pytest.fail("no second opening"))
    outcome = se.metrics_from_predictions(root, command)
    manifest = json.loads((directory / artifacts.MANIFEST_NAME).read_bytes())
    assert manifest["recomputed"] is True and outcome["status"] == de.COMPLETED
    assert manifest["predictions_sha256"] == _sha((directory / se.PREDICTIONS_NAME).read_bytes())


def test_recomputation_refuses_when_the_metrics_exist(tmp_path):
    root, command = _setup(tmp_path)
    se.open_once(root, command, today=TODAY, reader=_Reader(), out=lambda line: None)
    with pytest.raises(se.RunRefused) as refused:
        se.metrics_from_predictions(root, command)
    assert refused.value.reasons == ["metrics-already-written"]


def test_recomputation_refuses_a_prediction_file_that_differs_from_its_hash(tmp_path, monkeypatch):
    root, command = _setup(tmp_path)
    real_metrics = opening.metrics_from_file

    def failing(path, expected_sha256, settings):
        raise MemoryError

    monkeypatch.setattr(opening, "metrics_from_file", failing)
    with pytest.raises(MemoryError):
        se.open_once(root, command, today=TODAY, reader=_Reader(), out=lambda line: None)
    monkeypatch.setattr(opening, "metrics_from_file", real_metrics)
    predictions = _directory(command) / se.PREDICTIONS_NAME
    predictions.write_bytes(predictions.read_bytes() + b"changed")
    with pytest.raises(opening.OpeningRefused) as refused:
        se.metrics_from_predictions(root, command)
    assert refused.value.reasons == ["prediction-file-differs"]


@pytest.mark.parametrize("estimate, expected", [(0.45, False), (0.65, True), (0.35, True), (None, None)])
def test_the_band_flag(estimate, expected):
    assert se.band(estimate, 0.5, 0.1)["outside_band"] is expected


def test_main_prints_only_hash_and_status_lines(tmp_path, monkeypatch, capsys):
    root, command = _setup(tmp_path, date=datetime.date.today())
    reader = _Reader()
    monkeypatch.setattr(splits, "open_sealed_feature_table", reader)
    assert se.main(["open", "--repository-root", str(root), "--command-file", str(command)]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert len(reader.calls) == 1 and len(lines) == 3
    assert re.fullmatch(r"predictions SHA-256 [0-9a-f]{64}", lines[0])
    assert re.fullmatch(r"metrics SHA-256 [0-9a-f]{64}", lines[1])
    assert re.fullmatch(r"open: completed; manifest SHA-256 [0-9a-f]{64}", lines[2])


def test_main_reports_a_refusal_by_reason_code_only(tmp_path, capsys):
    root, command = _setup(tmp_path)
    command.write_bytes(b"{}")
    assert se.main(["check", "--repository-root", str(root), "--command-file", str(command)]) == 2
    assert capsys.readouterr().out.splitlines() == ["REFUSED: command-file-differs"]
