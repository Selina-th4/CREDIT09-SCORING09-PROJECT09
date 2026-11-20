import hashlib
import json
import pickle
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import pytest
from lightgbm import LGBMClassifier
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from xgboost import XGBClassifier

from src.models import artifacts, runner, scorer
from src.models import development_evaluation as de
from src.models import pipeline_common as common
from src.models import refit_shift_diagnostic as rsd
from src.paths import PROJECT_ROOT
from src.pipeline import splits

ROOT = Path(__file__).resolve().parents[1]
N_ROWS = 400
PREDICTORS = ["x1", "x2"]
EPS_RF = 0.02
RUN_ID = "step43-ud28-01"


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


@pytest.fixture(autouse=True)
def sealed_reader_refuses(monkeypatch):
    def refuse(*arguments, **keywords):
        raise AssertionError("the sealed split was opened")

    monkeypatch.setattr(splits, "open_sealed_feature_table", refuse)


def _git(root, *arguments):
    env = {**scorer.git_environment(), "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
           "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid"}
    subprocess.run(["git", "-C", str(root), *arguments], env=env, check=True, capture_output=True)


def _repository(tmp_path):
    root = tmp_path / "repo"
    protocol = root / de.PROTOCOL_PATH
    protocol.parent.mkdir(parents=True)
    protocol.write_text("# Protocol\n", encoding="utf-8")
    _git(root, "init", "-q")
    _git(root, "add", de.PROTOCOL_PATH)
    _git(root, "commit", "-q", "-m", "protocol")
    return root


def _development(seed=0):
    rng = np.random.default_rng(seed)
    frame = pd.DataFrame({common.KEY_COLUMN: np.arange(1000, 1000 + N_ROWS, dtype=np.int64),
                          "x1": rng.normal(size=N_ROWS), "x2": rng.normal(size=N_ROWS)})
    latent = frame["x1"] - 0.5 * frame["x2"] + rng.normal(scale=0.8, size=N_ROWS)
    frame[common.LABEL_COLUMN] = (latent > 0.6).astype(np.int64)
    folds = np.arange(N_ROWS, dtype=np.int64) % 5
    return frame, folds


def _estimator(model):
    if model in ("lr", "lr_woe"):
        return LogisticRegression()
    if model == "rf":
        return RandomForestClassifier(n_estimators=10, random_state=0, n_jobs=1)
    if model == "xgboost":
        return XGBClassifier(n_estimators=5, max_depth=2, random_state=0, n_jobs=1)
    return LGBMClassifier(n_estimators=5, num_leaves=4, random_state=0, n_jobs=1, verbosity=-1)


def _fitted(model, frame):
    preprocessing = ColumnTransformer([("x", "passthrough", PREDICTORS)]).fit(frame[PREDICTORS])
    # The project's preprocessors carry their predictor lists; the synthetic one is given the same attributes.
    preprocessing.numeric_predictors, preprocessing.string_predictors = list(PREDICTORS), []
    matrix = np.asarray(preprocessing.transform(frame[PREDICTORS]), dtype=np.float64)
    estimator = _estimator(model).fit(matrix, frame[common.LABEL_COLUMN].to_numpy())
    return {"preprocessing": preprocessing, "estimator": estimator}


def _json_file(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    data = artifacts.canonical_json(value)
    path.write_bytes(data)
    return _sha(data)


def _workspace(tmp_path, entry="xgboost-T", selection_status="selected"):
    """Build every input of one run on synthetic rows: a committed protocol, the refit, the out-of-fold file, the
    inputs file, the calibration and selection manifests, the pins file and a loader that returns the rows."""
    model = entry.rsplit("-", 1)[0]
    frame, folds = _development()
    inputs_dir = tmp_path / "inputs"
    inputs_dir.mkdir()
    fitted = _fitted(model, frame)
    refit_path = inputs_dir / "refit.pickle"
    refit_path.write_bytes(pickle.dumps(fitted, protocol=5))
    rng = np.random.default_rng(1)
    margin = 1.3 * frame["x1"].to_numpy() - 0.4 * frame["x2"].to_numpy() + rng.normal(scale=0.5, size=N_ROWS) - 1.0
    probability = 1.0 / (1.0 + np.exp(-margin))
    oof_path = inputs_dir / "oof.parquet"
    labels = frame[common.LABEL_COLUMN].to_numpy()
    eps_rf = EPS_RF if model == "rf" else None
    oof_sha = artifacts.write_oof_predictions(oof_path, folds, np.arange(N_ROWS), labels, probability,
                                              None if model == "rf" else margin)
    other = {"path": str(oof_path), "sha256": oof_sha}
    inputs = {"oof": {name: other for name in de.ENTRIES}, "rf_refits": {name: other for name in de.RF_ENTRIES}}
    inputs_path = inputs_dir / "inputs.json"
    inputs_sha = _json_file(inputs_path, inputs)
    calibration_path = tmp_path / "calibration" / artifacts.MANIFEST_NAME
    calibration_sha = _json_file(calibration_path, {
        "run_kind": de.CALIBRATION_RUN, "inputs_file_sha256": inputs_sha, "files": {},
        "entries": {name: {"reasons": [], "eps_rf": EPS_RF if name in de.RF_ENTRIES else None} for name in de.ENTRIES}})
    selection_dir = tmp_path / "selection"
    selection_file_sha = _json_file(selection_dir / de.SELECTION_NAME,
                                    {"status": selection_status, "entry": entry, "leader": entry, "replaced": False})
    selection_sha = _json_file(selection_dir / artifacts.MANIFEST_NAME, {
        "run_kind": de.SELECTION_RUN, "status": selection_status, "files": {de.SELECTION_NAME: selection_file_sha}})
    refit_item = {"path": str(refit_path), "sha256": artifacts.file_sha256(refit_path)}
    pins = {"split_file_sha256": "a" * 64, "identifiers_sha256": "b" * 64, "feature_table_sha256": "c" * 64,
            "refits": {name: refit_item for name in de.ENTRIES}}
    pins_path = inputs_dir / "pins.json"
    pins_sha = _json_file(pins_path, pins)
    calls = []

    def loader(root, configurations, **pinned):
        calls.append({"root": root, "configurations": configurations, **pinned})
        return runner.DevelopmentLoad(status=runner.LOADED, reasons=[], development=frame.copy(), folds=folds.copy(),
                                      checks={"split_file_check": runner.CHECK_EQUAL})

    keywords = {"selection_manifest": selection_dir / artifacts.MANIFEST_NAME,
                "selection_manifest_sha256": selection_sha, "calibration_manifest": calibration_path,
                "calibration_manifest_sha256": calibration_sha, "inputs_file": inputs_path, "pins_file": pins_path,
                "pins_file_sha256": pins_sha, "loader": loader}
    return {"root": _repository(tmp_path), "artifacts": tmp_path / "artifacts", "keywords": keywords, "calls": calls,
            "fitted": fitted, "frame": frame, "folds": folds, "margin": margin, "probability": probability,
            "eps_rf": eps_rf, "entry": entry, "paths": {"refit": refit_path, "oof": oof_path, "inputs": inputs_path,
                                                        "selection_file": selection_dir / de.SELECTION_NAME}}


def _run(space, run_id=RUN_ID, **changes):
    return rsd.run_diagnostic(space["root"], space["artifacts"], run_id, **{**space["keywords"], **changes})


def _run_directory(space, run_id=RUN_ID):
    return space["artifacts"] / "phase4" / "step-4-3" / run_id


def _sigmoid(z):
    return 1.0 / (1.0 + np.exp(-z))


@pytest.mark.parametrize("model", ["lr", "lr_woe", "xgboost", "lightgbm"])
def test_the_score_of_a_model_with_a_margin_is_its_log_odds(model):
    frame, _ = _development()
    fitted = _fitted(model, frame)
    scores = rsd.refit_scores(model, fitted, None, frame)
    matrix = np.asarray(fitted["preprocessing"].transform(frame[PREDICTORS]), dtype=np.float64)
    assert scores.shape == (N_ROWS,)
    assert np.allclose(_sigmoid(scores), fitted["estimator"].predict_proba(matrix)[:, 1], atol=1e-6)


def test_the_score_of_the_forest_is_the_clipped_logit_of_its_probability():
    frame, _ = _development()
    fitted = _fitted("rf", frame)
    scores = rsd.refit_scores("rf", fitted, EPS_RF, frame)
    q = np.clip(fitted["estimator"].predict_proba(frame[PREDICTORS].to_numpy())[:, 1], EPS_RF, 1.0 - EPS_RF)
    assert np.allclose(scores, np.log(q / (1.0 - q)))
    assert np.isfinite(scores).all()


@pytest.mark.parametrize("eps_rf", [None, 0.0, 0.5, True])
def test_the_forest_without_a_valid_clipping_bound_refuses(eps_rf):
    frame, _ = _development()
    with pytest.raises(rsd.RunRefused) as refused:
        rsd.refit_scores("rf", _fitted("rf", frame), eps_rf, frame)
    assert refused.value.reasons == ["forest-clipping-bound-missing"]


def test_a_predictor_list_with_an_excluded_column_refuses():
    frame, _ = _development()
    fitted = _fitted("lr", frame)
    fitted["preprocessing"].numeric_predictors = [*PREDICTORS, common.KEY_COLUMN]
    with pytest.raises(rsd.RunRefused) as refused:
        rsd.refit_scores("lr", fitted, None, frame)
    assert refused.value.reasons == ["excluded-column-among-predictors"]


def test_the_quantiles_are_the_fixed_levels_by_linear_interpolation():
    assert rsd.quantiles(np.arange(101)) == pytest.approx([1.0, 5.0, 10.0, 25.0, 50.0, 75.0, 90.0, 95.0, 99.0])
    values = np.random.default_rng(3).normal(size=57)
    assert rsd.quantiles(values) == pytest.approx(list(np.quantile(values, rsd.QUANTILE_LEVELS, method="linear")))


def test_values_are_rounded_to_four_decimals_and_differences_before_rounding():
    summary = rsd.shift_summary(np.full(10, 0.00014), np.full(10, 0.00006))
    assert summary["refit"] == [0.0001] * 9 and summary["pooled_oof"] == [0.0001] * 9
    assert summary["refit_minus_pooled_oof"] == [0.0001] * 9
    third = rsd.shift_summary(np.full(10, 1.0 / 3.0), np.zeros(10))
    assert third["refit"] == [0.3333] * 9


def test_a_run_writes_the_rounded_quantiles_and_its_manifest_only(tmp_path):
    space = _workspace(tmp_path)
    outcome = _run(space)
    directory = _run_directory(space)
    assert sorted(path.name for path in directory.iterdir()) == sorted([artifacts.MANIFEST_NAME, rsd.DIAGNOSTIC_NAME])
    assert outcome["manifest_sha256"] == artifacts.file_sha256(directory / artifacts.MANIFEST_NAME)
    manifest = json.loads((directory / artifacts.MANIFEST_NAME).read_bytes())
    assert manifest["files"] == {rsd.DIAGNOSTIC_NAME: artifacts.file_sha256(directory / rsd.DIAGNOSTIC_NAME)}
    assert manifest["run_kind"] == rsd.RUN_KIND and manifest["entry"] == "xgboost-T"
    assert manifest["inputs"]["refit_sha256"] == artifacts.file_sha256(space["paths"]["refit"])
    assert manifest["inputs"]["oof_sha256"] == artifacts.file_sha256(space["paths"]["oof"])
    assert manifest["inputs"]["inputs_file_sha256"] == artifacts.file_sha256(space["paths"]["inputs"])
    diagnostic = json.loads((directory / rsd.DIAGNOSTIC_NAME).read_bytes())
    scores = rsd.refit_scores("xgboost", space["fitted"], None, space["frame"])
    assert diagnostic == {**rsd.shift_summary(scores, space["margin"]), "entry": "xgboost-T", "score": "raw margin",
                          "quantile_levels": list(rsd.QUANTILE_LEVELS), "method": "linear", "decimals": 4,
                          "gate": None, "note": rsd.NOTE}


def test_the_loader_receives_the_pins_of_the_pins_file_and_the_refit_predictors(tmp_path):
    space = _workspace(tmp_path)
    _run(space)
    (call,) = space["calls"]
    assert (call["pinned_split_file_sha256"], call["pinned_identifiers_sha256"],
            call["pinned_feature_table_sha256"]) == ("a" * 64, "b" * 64, "c" * 64)
    assert call["configurations"][rsd.CONFIGURATION]["numeric_predictors"] == PREDICTORS


def test_the_forest_entry_uses_the_bound_of_the_calibration_run(tmp_path):
    space = _workspace(tmp_path, entry="rf-CW")
    _run(space)
    diagnostic = json.loads((_run_directory(space) / rsd.DIAGNOSTIC_NAME).read_bytes())
    scores = rsd.refit_scores("rf", space["fitted"], EPS_RF, space["frame"])
    q = np.clip(space["probability"], EPS_RF, 1.0 - EPS_RF)
    assert diagnostic["refit_minus_pooled_oof"] == rsd.shift_summary(scores, np.log(q / (1.0 - q)))[
        "refit_minus_pooled_oof"]
    assert diagnostic["score"] == "clipped forest logit"


def _files(root):
    return {path for path in Path(root).rglob("*") if path.is_file()}


def test_no_score_vector_is_written_to_disk(tmp_path, monkeypatch):
    space = _workspace(tmp_path)
    before = _files(tmp_path)

    def refuse(*arguments, **keywords):
        raise AssertionError("a vector writer was called")

    for target, name in ((pq, "write_table"), (pd.DataFrame, "to_parquet"), (pd.DataFrame, "to_csv"),
                         (np, "save"), (np, "savetxt"), (np, "savez")):
        monkeypatch.setattr(target, name, refuse)
    _run(space)
    directory = _run_directory(space)
    assert _files(tmp_path) - before == {directory / artifacts.MANIFEST_NAME, directory / rsd.DIAGNOSTIC_NAME}
    diagnostic = json.loads((directory / rsd.DIAGNOSTIC_NAME).read_bytes())
    lists = [value for value in diagnostic.values() if isinstance(value, list)]
    assert lists and all(len(value) == len(rsd.QUANTILE_LEVELS) for value in lists)
    assert (directory / rsd.DIAGNOSTIC_NAME).stat().st_size < 2000


def test_the_module_never_imports_the_sealed_split_reader_or_the_opening():
    code = ("import sys; sys.path.insert(0, sys.argv[1]); import src.models.refit_shift_diagnostic; "
            "print('src.pipeline.splits' in sys.modules, 'src.models.opening' in sys.modules)")
    result = subprocess.run([sys.executable, "-I", "-B", "-c", code, str(ROOT)], capture_output=True, text=True,
                            check=True)
    assert result.stdout.strip() == "False False"
    source = (ROOT / "src" / "models" / "refit_shift_diagnostic.py").read_text(encoding="utf-8")
    assert "open_sealed" not in source and "run_opening" not in source


def test_a_run_completes_while_the_sealed_reader_refuses(tmp_path):
    space = _workspace(tmp_path)
    assert _run(space)["status"] == de.COMPLETED


def _corrupt(space, name):
    path = space["paths"][name]
    path.write_bytes(path.read_bytes() + b"\n ")


@pytest.mark.parametrize("change, reasons", [
    (lambda space: {"selection_manifest_sha256": "0" * 64}, ["manifest-differs"]),
    (lambda space: _corrupt(space, "selection_file"), ["run-file-differs"]),
    (lambda space: {"calibration_manifest_sha256": "0" * 64}, ["manifest-differs"]),
    (lambda space: _corrupt(space, "inputs"), ["inputs-file-differs-from-the-calibration-run"]),
    (lambda space: {"pins_file_sha256": "0" * 64}, ["pins-file-differs"]),
    (lambda space: _corrupt(space, "refit"), ["refit-differs"]),
    (lambda space: _corrupt(space, "oof"), ["oof-differs"]),
])
def test_an_input_that_differs_refuses_and_writes_nothing(tmp_path, change, reasons):
    space = _workspace(tmp_path)
    changes = change(space) or {}
    with pytest.raises(rsd.RunRefused) as refused:
        _run(space, **changes)
    assert refused.value.reasons == reasons
    assert not space["artifacts"].exists() and space["calls"] == []


def test_a_selection_that_selected_no_entry_refuses(tmp_path):
    space = _workspace(tmp_path, selection_status=de.STOPPED)
    with pytest.raises(rsd.RunRefused) as refused:
        _run(space)
    assert refused.value.reasons == ["selection-not-selected"]


def test_a_blocked_load_refuses_with_its_reasons(tmp_path):
    space = _workspace(tmp_path)

    def blocked(root, configurations, **pinned):
        return runner.DevelopmentLoad(status=runner.BLOCKED, reasons=[runner.SPLIT_FILE_DIFFERS])

    with pytest.raises(rsd.RunRefused) as refused:
        _run(space, loader=blocked)
    assert refused.value.reasons == [runner.SPLIT_FILE_DIFFERS]
    assert not space["artifacts"].exists()


@pytest.mark.parametrize("edit, reason", [
    (lambda frame, folds: (frame.iloc[1:].reset_index(drop=True), folds[1:]), "row-count-differs"),
    (lambda frame, folds: (frame.assign(**{common.LABEL_COLUMN: 1 - frame[common.LABEL_COLUMN]}), folds),
     "rows-differ-from-the-oof"),
    (lambda frame, folds: (frame, (folds + 1) % 5), "rows-differ-from-the-oof"),
])
def test_loaded_rows_that_are_not_the_oof_rows_refuse(tmp_path, edit, reason):
    space = _workspace(tmp_path)
    frame, folds = edit(space["frame"], space["folds"])

    def loader(root, configurations, **pinned):
        return runner.DevelopmentLoad(status=runner.LOADED, reasons=[], development=frame, folds=folds, checks={})

    with pytest.raises(rsd.RunRefused) as refused:
        _run(space, loader=loader)
    assert refused.value.reasons == [reason]
    assert not space["artifacts"].exists()


@pytest.mark.parametrize("run_id", ["step43-selection-01", "step43-ud28-1", "step43-ud28-01/x"])
def test_a_malformed_run_identifier_refuses(tmp_path, run_id):
    space = _workspace(tmp_path)
    with pytest.raises(rsd.RunRefused) as refused:
        _run(space, run_id=run_id)
    assert refused.value.reasons == ["run-id-malformed"]


def test_an_existing_run_directory_is_never_reused(tmp_path):
    space = _workspace(tmp_path)
    _run(space)
    with pytest.raises(rsd.RunRefused) as refused:
        _run(space)
    assert refused.value.reasons == ["run-directory-exists"]


def test_an_uncommitted_protocol_refuses(tmp_path):
    space = _workspace(tmp_path)
    (space["root"] / de.PROTOCOL_PATH).write_text("# Changed\n", encoding="utf-8")
    with pytest.raises(rsd.RunRefused) as refused:
        _run(space)
    assert refused.value.reasons == ["protocol-uncommitted"]
    assert not space["artifacts"].exists()


def _arguments(space):
    keywords = space["keywords"]
    return ["--repository-root", str(space["root"]), "--artifacts-root", str(space["artifacts"]), "--run-id", RUN_ID,
            "--selection-manifest", str(keywords["selection_manifest"]),
            "--selection-manifest-sha256", keywords["selection_manifest_sha256"],
            "--calibration-manifest", str(keywords["calibration_manifest"]),
            "--calibration-manifest-sha256", keywords["calibration_manifest_sha256"],
            "--inputs-file", str(keywords["inputs_file"]), "--pins-file", str(keywords["pins_file"]),
            "--pins-file-sha256", keywords["pins_file_sha256"]]


def test_the_command_prints_one_status_line_and_no_value(tmp_path, monkeypatch, capsys):
    space = _workspace(tmp_path)
    monkeypatch.setattr(rsd.run_diagnostic, "__kwdefaults__", {"loader": space["keywords"]["loader"]})
    assert rsd.main(_arguments(space)) == 0
    lines = capsys.readouterr().out.splitlines()
    assert len(lines) == 1
    assert re.fullmatch(rf"{rsd.RUN_KIND}: completed; manifest SHA-256 [0-9a-f]{{64}}", lines[0])


def test_the_command_prints_a_refusal_with_its_reasons_only(tmp_path, capsys):
    space = _workspace(tmp_path)
    arguments = _arguments(space)
    arguments[arguments.index("--pins-file-sha256") + 1] = "0" * 64
    assert rsd.main(arguments) == 2
    output = capsys.readouterr().out
    assert output == "REFUSED: pins-file-differs\n"
