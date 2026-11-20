import datetime
import hashlib
import json
import os
import pickle
import subprocess

import numpy as np
import pandas as pd
import pyarrow as pa
import pytest
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression

from src import config
from src.paths import PROJECT_ROOT
from src.models import opening, platt_calibration, scorer
from src.pipeline import evidence as ev
from src.pipeline import splits

ID, TARGET = config.ID_COLUMN, config.TARGET_COLUMN
TODAY = datetime.date(2026, 12, 1)
EVENT = {"phase": splits.UNLOCK_PHASE, "authorization": "synthetic test authorization"}


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def _stat(path):
    # Metadata only: the real sealed files are never opened by these tests.
    if not path.exists():
        return None
    s = path.stat()
    return s.st_size, s.st_mtime_ns, s.st_ino


@pytest.fixture(autouse=True)
def real_seal_untouched():
    paths = [PROJECT_ROOT / rel for rel in splits.artifact_paths()]
    before = [_stat(p) for p in paths]
    yield
    assert [_stat(p) for p in paths] == before


def _git(root, *arguments):
    env = {**scorer.git_environment(), "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
           "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid"}
    subprocess.run(["git", "-C", str(root), *arguments], env=env, check=True, capture_output=True)


def _inputs(tmp_path):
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
        "command": b"synthetic command file\n",
    }
    paths = {}
    for name, data in files.items():
        paths[name] = tmp_path / f"{name}.bin"
        paths[name].write_bytes(data)
    return paths, {name: _sha(data) for name, data in files.items()}


def _rows(shas, protocol_sha, version=1, feature_sha="0" * 64, skip=(), date=TODAY):
    cells = {
        "OD-P4-4": "[F-01 DECISION: OWNER-APPROVED]",
        "OD-P4-6": (f"[LOCK ROW: OWNER-APPROVED; ENTRY: lr-T; PROTOCOL-VERSION: {version}; PROTOCOL-SHA256: "
                    f"{protocol_sha}; REFIT-SHA256: {shas['refit']}; REFIT-MANIFEST-SHA256: {shas['manifest']}; "
                    f"CALIBRATOR-SHA256: {shas['calibrator']}]"),
        "OD-P4-9": f"[AG-OPEN GRANT: OWNER-APPROVED; COMMAND-FILE-SHA256: {shas['command']}; "
                   f"FEATURE-TABLE-SHA256: {feature_sha}]",
        "OD-P4-10": "[UD-27 RESOLUTION: OWNER-APPROVED]",
        "OD-P4-12": "[F-01 CASE: OWNER-APPROVED; CASE: 2]",
        "OD-P4-13": f"[SEAL CHECKS: OWNER-RECORDED; S-1: PASS; S-2: PASS; S-3: PASS; DATE: {date.isoformat()}]",
    }
    return "\n".join(f"| {code} | {cell} | now |" for code, cell in cells.items() if code not in skip)


PROTOCOL = "# Protocol\n\n## 17. Version register\n\n| Version | Commit | SHA-256 | Created by | Date |\n|---|---|---|---|---|\n" \
           "| 1 | c | s | r | d |\n"


def _repository(tmp_path, shas, **row_options):
    root = tmp_path / "repo"
    (root / os.path.dirname(opening.CONTRACT_PATH)).mkdir(parents=True)
    (root / opening.PROTOCOL_PATH).write_text(PROTOCOL, encoding="utf-8")
    protocol_sha = _sha(PROTOCOL.encode("utf-8"))
    contract = ("# Contract\n\n## H. Rows\n\n| ID | Proposed content | When |\n|---|---|---|\n"
                + _rows(shas, row_options.pop("protocol_sha", protocol_sha), **row_options) + "\n")
    (root / opening.CONTRACT_PATH).write_text(contract, encoding="utf-8")
    _git(root, "init", "-q")
    _git(root, "add", opening.CONTRACT_PATH, opening.PROTOCOL_PATH)
    _git(root, "commit", "-q", "-m", "synthetic")
    return root


def _checks(root, paths, tmp_path, **extra):
    return opening.opening_refusals(
        root, refit_path=paths["refit"], refit_manifest_path=paths["manifest"], calibrator_path=paths["calibrator"],
        command_file_path=paths["command"], predictions_path=tmp_path / "predictions.parquet", today=TODAY, **extra)


def test_every_check_passes_on_a_complete_record(tmp_path):
    paths, shas = _inputs(tmp_path)
    result = _checks(_repository(tmp_path, shas), paths, tmp_path)
    assert result["status"] == opening.APPROVED and result["reasons"] == []


@pytest.mark.parametrize("skip, reason", [
    (("OD-P4-6",), "OD-P4-6-missing-or-not-approved"),
    (("OD-P4-9",), "OD-P4-9-missing-or-not-approved"),
    (("OD-P4-10",), "OD-P4-10-missing-or-not-approved"),
    (("OD-P4-4",), "OD-P4-4-missing-or-not-approved"),
    (("OD-P4-12",), "f01-case-row-missing-or-not-approved"),
    (("OD-P4-13",), "seal-checks-missing"),
])
def test_a_missing_row_refuses_before_the_reader_is_called(tmp_path, skip, reason):
    paths, shas = _inputs(tmp_path)
    root = _repository(tmp_path, shas, skip=skip)
    assert reason in _checks(root, paths, tmp_path)["reasons"]
    _assert_reader_not_called(root, paths, tmp_path)


def _assert_reader_not_called(root, paths, tmp_path):
    calls = []
    with pytest.raises(opening.OpeningRefused):
        opening.run_opening(root, tmp_path, refit_path=paths["refit"], refit_manifest_path=paths["manifest"],
                            calibrator_path=paths["calibrator"], command_file_path=paths["command"],
                            predictions_path=tmp_path / "predictions.parquet", settings={}, today=TODAY,
                            reader=lambda *arguments: calls.append(arguments))
    assert calls == []


def test_a_row_without_its_approval_status_refuses(tmp_path):
    paths, shas = _inputs(tmp_path)
    root = _repository(tmp_path, shas)
    contract = (root / opening.CONTRACT_PATH).read_text(encoding="utf-8").replace(
        "[UD-27 RESOLUTION: OWNER-APPROVED]", "UD-27 resolved")
    (root / opening.CONTRACT_PATH).write_text(contract, encoding="utf-8")
    _git(root, "commit", "-q", "-am", "no token")
    assert "OD-P4-10-missing-or-not-approved" in _checks(root, paths, tmp_path)["reasons"]
    _assert_reader_not_called(root, paths, tmp_path)


def test_a_different_protocol_or_version_refuses(tmp_path):
    paths, shas = _inputs(tmp_path)
    root = _repository(tmp_path, shas, protocol_sha="f" * 64, version=2)
    reasons = _checks(root, paths, tmp_path)["reasons"]
    assert "protocol-differs-from-the-lock-row" in reasons
    assert "protocol-version-differs-from-the-lock-row" in reasons
    _assert_reader_not_called(root, paths, tmp_path)


@pytest.mark.parametrize("name, reason", [("refit", "refit-differs"), ("manifest", "refit-manifest-differs"),
                                          ("calibrator", "calibrator-differs"), ("command", "command-file-differs")])
def test_a_file_that_differs_from_its_recorded_hash_refuses(tmp_path, name, reason):
    paths, shas = _inputs(tmp_path)
    root = _repository(tmp_path, shas)
    paths[name].write_bytes(paths[name].read_bytes() + b"changed")
    assert reason in _checks(root, paths, tmp_path)["reasons"]
    _assert_reader_not_called(root, paths, tmp_path)


def test_an_existing_prediction_file_refuses(tmp_path):
    paths, shas = _inputs(tmp_path)
    root = _repository(tmp_path, shas)
    (tmp_path / "predictions.parquet").write_bytes(b"")
    assert "prediction-file-exists" in _checks(root, paths, tmp_path)["reasons"]
    _assert_reader_not_called(root, paths, tmp_path)


def test_seal_checks_of_another_day_refuse(tmp_path):
    paths, shas = _inputs(tmp_path)
    root = _repository(tmp_path, shas, date=TODAY - datetime.timedelta(days=1))
    assert "seal-checks-not-today" in _checks(root, paths, tmp_path)["reasons"]
    _assert_reader_not_called(root, paths, tmp_path)


def test_an_uncommitted_change_refuses(tmp_path):
    paths, shas = _inputs(tmp_path)
    root = _repository(tmp_path, shas)
    with open(root / opening.CONTRACT_PATH, "a", encoding="utf-8") as handle:
        handle.write("\n")
    assert _checks(root, paths, tmp_path)["reasons"] == ["uncommitted-change"]
    _assert_reader_not_called(root, paths, tmp_path)


class _Spy:
    def __init__(self, inner, calls):
        self.inner, self.calls, self.columns = inner, calls, []
        self.numeric_predictors = getattr(inner, "numeric_predictors", None)
        self.string_predictors = getattr(inner, "string_predictors", None)

    def fit(self, *arguments, **keywords):
        raise AssertionError("nothing may be fitted on the sealed rows")

    def fit_transform(self, *arguments, **keywords):
        raise AssertionError("nothing may be fitted on the sealed rows")

    def transform(self, rows):
        self.calls.append("transform")
        self.columns.append(list(rows.columns))
        return self.inner.transform(rows)

    def decision_function(self, matrix):
        self.calls.append("decision_function")
        return self.inner.decision_function(matrix)


def test_sealed_rows_pass_through_transform_and_scoring_only(tmp_path):
    paths, shas = _inputs(tmp_path)
    fitted = opening.load_locked_model(paths["refit"], shas["refit"])
    calls = []
    spied = {"preprocessing": _Spy(fitted["preprocessing"], calls), "estimator": _Spy(fitted["estimator"], calls)}
    rows = pd.DataFrame({"x": [-1.0, 0.0, 2.0]})
    calibrator = platt_calibration.PlattFit(1.0, 0.0, True)
    p = opening.calibrated_predictions("lr", spied, calibrator, None, rows)
    assert calls == ["transform", "decision_function"]
    expected = 1 / (1 + np.exp(-fitted["estimator"].decision_function(fitted["preprocessing"].transform(rows))))
    assert p == pytest.approx(expected)


def test_the_label_and_identifier_are_present_but_never_reach_transform(tmp_path):
    paths, shas = _inputs(tmp_path)
    fitted = opening.load_locked_model(paths["refit"], shas["refit"])
    calls = []
    spy = _Spy(fitted["preprocessing"], calls)
    rows = pd.DataFrame({ID: [1, 2, 3], "x": [-1.0, 0.0, 2.0], TARGET: [0, 1, 1]})
    opening.calibrated_predictions("lr", {"preprocessing": spy, "estimator": fitted["estimator"]},
                                   platt_calibration.PlattFit(1.0, 0.0, True), None, rows)
    assert TARGET in rows.columns and ID in rows.columns
    assert spy.columns == [["x"]]


def test_a_predictor_list_naming_the_label_refuses(tmp_path):
    paths, shas = _inputs(tmp_path)
    fitted = opening.load_locked_model(paths["refit"], shas["refit"])
    fitted["preprocessing"].numeric_predictors = ["x", TARGET]
    with pytest.raises(opening.OpeningRefused):
        opening.calibrated_predictions("lr", fitted, platt_calibration.PlattFit(1.0, 0.0, True), None,
                                       pd.DataFrame({"x": [0.0], TARGET: [1]}))


def test_the_forest_branch_scores_the_clipped_logit_of_its_probability():
    rng = np.random.default_rng(5)
    frame = pd.DataFrame({"x": rng.normal(size=300)})
    labels = (frame["x"] + rng.normal(size=300) > 0).astype(np.int64)
    preprocessing = ColumnTransformer([("x", "passthrough", ["x"])]).fit(frame)
    preprocessing.numeric_predictors, preprocessing.string_predictors = ["x"], []
    forest = RandomForestClassifier(n_estimators=5, max_depth=3, random_state=0).fit(preprocessing.transform(frame),
                                                                                       labels)
    rows = pd.DataFrame({"x": [-3.0, 0.0, 3.0]})
    eps = platt_calibration.rf_epsilon(5)
    calibrator = platt_calibration.PlattFit(1.5, -0.2, True)
    p = opening.calibrated_predictions("rf", {"preprocessing": preprocessing, "estimator": forest}, calibrator, eps,
                                       rows)
    q = np.clip(forest.predict_proba(preprocessing.transform(rows))[:, 1], eps, 1 - eps)
    assert p == pytest.approx(platt_calibration.apply_platt(calibrator, np.log(q / (1 - q))))
    with pytest.raises(opening.OpeningRefused):
        opening.calibrated_predictions("rf", {"preprocessing": preprocessing, "estimator": forest}, calibrator,
                                       None, rows)


def test_the_full_opening_on_a_synthetic_sealed_root(tmp_path):
    paths, shas = _inputs(tmp_path)
    sealed = tmp_path / "sealed"
    sealed.mkdir()
    _, feature_sha = _sealed_root(sealed)
    root = _repository(tmp_path, shas, feature_sha=feature_sha)
    predictions = tmp_path / "predictions.parquet"
    settings = {"cut_off": 0.5, "partial_gini": {"axis": "false_positive_rate", "lower": 0.0, "upper": 0.5},
                "h_measure": {"alpha": 2.0, "beta": 2.0}, "n_samples": 20}
    result = opening.run_opening(root, sealed, refit_path=paths["refit"], refit_manifest_path=paths["manifest"],
                                 calibrator_path=paths["calibrator"], command_file_path=paths["command"],
                                 predictions_path=predictions, settings=settings, today=TODAY)
    assert result["entry"] == "lr-T"
    assert result["predictions_sha256"] == _sha(predictions.read_bytes())
    assert {"auc_and_gini", "ks", "pcc", "ece", "lift", "calibration_intercept"} <= set(result["metrics"])
    assert ev.read_json(sealed / splits.seal_evidence_files()[1])["unlock_count"] == 1
    with pytest.raises(opening.OpeningRefused):
        opening.run_opening(root, sealed, refit_path=paths["refit"], refit_manifest_path=paths["manifest"],
                            calibrator_path=paths["calibrator"], command_file_path=paths["command"],
                            predictions_path=predictions, settings=settings, today=TODAY)


def _run_with_spy(root, paths, tmp_path):
    calls = []
    with pytest.raises(opening.OpeningRefused) as refused:
        opening.run_opening(root, tmp_path, refit_path=paths["refit"], refit_manifest_path=paths["manifest"],
                            calibrator_path=paths["calibrator"], command_file_path=paths["command"],
                            predictions_path=tmp_path / "predictions.parquet", settings={}, today=TODAY,
                            reader=lambda *arguments: calls.append(arguments))
    return refused.value.reasons, calls


def test_a_refit_without_predictor_lists_refuses_before_the_reader_is_called(tmp_path):
    paths, shas = _inputs(tmp_path)
    fitted = pickle.loads(paths["refit"].read_bytes())
    del fitted["preprocessing"].numeric_predictors
    paths["refit"].write_bytes(pickle.dumps(fitted, protocol=5))
    shas["refit"] = _sha(paths["refit"].read_bytes())
    root = _repository(tmp_path, shas)
    assert _checks(root, paths, tmp_path)["status"] == opening.APPROVED
    reasons, calls = _run_with_spy(root, paths, tmp_path)
    assert reasons == ["predictor-lists-missing"] and calls == []


def test_a_forest_without_its_clipping_bound_refuses_before_the_reader_is_called(tmp_path):
    paths, shas = _inputs(tmp_path)
    root = _repository(tmp_path, shas)
    contract = (root / opening.CONTRACT_PATH).read_text(encoding="utf-8").replace("ENTRY: lr-T", "ENTRY: rf-T")
    (root / opening.CONTRACT_PATH).write_text(contract, encoding="utf-8")
    _git(root, "commit", "-q", "-am", "forest entry")
    assert _checks(root, paths, tmp_path)["status"] == opening.APPROVED
    reasons, calls = _run_with_spy(root, paths, tmp_path)
    assert reasons == ["forest-clipping-bound-missing"] and calls == []


def test_the_prediction_file_is_written_once(tmp_path):
    path = tmp_path / "predictions.parquet"
    sha = opening.write_predictions(path, [1, 2], [0, 1], [0.2, 0.7])
    assert sha == _sha(path.read_bytes())
    with pytest.raises(FileExistsError):
        opening.write_predictions(path, [1, 2], [0, 1], [0.2, 0.7])


def _sealed_root(root):
    rng = np.random.default_rng(7)
    ids = rng.choice(np.arange(100_000, 200_000), size=500, replace=False)
    frame = pd.DataFrame({ID: ids, TARGET: (rng.random(500) < 0.2).astype(np.int64)})
    split = splits.make_split(frame)
    splits.write_artifacts(root, split, {"path": "source.parquet", "sha256": "0" * 64})
    evidence = {**splits.seal_record(root), "membership": {"hashes": splits.membership_hashes(split)}}
    ev.write_json(root / splits.seal_evidence_files()[0], evidence)

    def assemble(blocks, members):
        members = np.sort(np.asarray(members, dtype=np.int64))
        return pa.table({ID: pa.array(members, pa.int64()), "x": pa.array(members % 7 / 7.0, pa.float64()),
                         TARGET: pa.array(members % 2, pa.int64())})

    _, record = splits.assemble_sealed(root, root, {}, {}, assemble, [ID, "x", TARGET])
    return split, record["file_sha256"]


def test_the_reader_unlocks_once_and_returns_the_sealed_rows(tmp_path):
    split, sha = _sealed_root(tmp_path)
    table = splits.open_sealed_feature_table(tmp_path, EVENT, sha)
    assert sorted(table.column(ID).to_pylist()) == sorted(int(i) for i in split["holdout"])
    log = ev.read_json(tmp_path / splits.seal_evidence_files()[1])
    assert log == {"unlock_count": 1, "events": [EVENT]}
    with pytest.raises(splits.HoldoutAccessError):
        splits.open_sealed_feature_table(tmp_path, EVENT, sha)


def test_the_reader_refuses_a_bad_event_before_the_log_changes(tmp_path):
    _, sha = _sealed_root(tmp_path)
    with pytest.raises(splits.HoldoutAccessError):
        splits.open_sealed_feature_table(tmp_path, {"phase": "other"}, sha)
    assert ev.read_json(tmp_path / splits.seal_evidence_files()[1]) == splits.initial_unlock_log()


def test_the_reader_refuses_a_table_whose_hash_differs(tmp_path):
    _sealed_root(tmp_path)
    with pytest.raises(splits.HoldoutAccessError):
        splits.open_sealed_feature_table(tmp_path, EVENT, "f" * 64)


def _stub_table():
    rng = np.random.default_rng(11)
    ids = np.arange(1000, 1060, dtype=np.int64)
    return pa.table({ID: pa.array(ids, pa.int64()), "x": pa.array(rng.normal(size=ids.size), pa.float64()),
                     TARGET: pa.array((np.arange(ids.size) % 3 == 0).astype(np.int64), pa.int64())})


def _open_with_hook(tmp_path, on_predictions, monkeypatch, order):
    paths, shas = _inputs(tmp_path)
    root = _repository(tmp_path, shas)
    predictions = tmp_path / "predictions.parquet"

    def metrics(path, expected_sha256, settings):
        order.append(("metrics", expected_sha256))
        return {}

    monkeypatch.setattr(opening, "metrics_from_file", metrics)
    result = opening.run_opening(root, tmp_path, refit_path=paths["refit"], refit_manifest_path=paths["manifest"],
                                 calibrator_path=paths["calibrator"], command_file_path=paths["command"],
                                 predictions_path=predictions, settings={}, today=TODAY,
                                 reader=lambda *arguments: _stub_table(), on_predictions=on_predictions)
    return result, predictions


def test_the_prediction_hash_is_handed_over_before_any_metric(tmp_path, monkeypatch):
    order = []

    def record(sha256):
        order.append(("hook", sha256))

    result, predictions = _open_with_hook(tmp_path, record, monkeypatch, order)
    sha = _sha(predictions.read_bytes())
    assert order == [("hook", sha), ("metrics", sha)]
    assert result["predictions_sha256"] == sha


def test_an_error_in_the_hook_stops_the_run_before_any_metric(tmp_path, monkeypatch):
    order = []

    def failing(sha256):
        order.append(("hook", sha256))
        raise OSError("hash record not written")

    with pytest.raises(OSError):
        _open_with_hook(tmp_path, failing, monkeypatch, order)
    assert [step for step, _ in order] == ["hook"]
    assert (tmp_path / "predictions.parquet").exists()


def test_without_a_hook_the_run_is_unchanged(tmp_path, monkeypatch):
    order = []
    result, predictions = _open_with_hook(tmp_path, None, monkeypatch, order)
    assert order == [("metrics", _sha(predictions.read_bytes()))]
    assert result["predictions_sha256"] == _sha(predictions.read_bytes())
