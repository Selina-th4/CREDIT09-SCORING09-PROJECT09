import ast
import importlib.util
import json
import os
import re
import shutil
import subprocess
import types
from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from src.models import evaluation_metrics as em

ROOT = Path(__file__).resolve().parents[1]
RUN_NAME = "model-card-measures-01"
N_FOLDS = 5


def _load(name, relative):
    # Loaded by file path: the scripts folder is not a package.
    spec = importlib.util.spec_from_file_location(name, ROOT / relative)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


card = _load("measure_model_card", "scripts/measure_model_card.py")


@pytest.fixture(autouse=True, scope="module")
def isolated():
    # Only inside an isolated copy, recognised by the git ceiling of its run, must data and artifacts be absent.
    ceilings = [Path(item) for item in os.environ.get("GIT_CEILING_DIRECTORIES", "").split(os.pathsep) if item]
    if any(folder in ROOT.parents for folder in ceilings):
        for name in ("data", "artifacts"):
            assert not (ROOT / name).exists(), f"{name} exists beside the tests"


# Ten rows, four defaults: the cut-off is the fifth highest score, so the four rows above it are predicted default.
HAND_P = np.array([0.95, 0.90, 0.85, 0.80, 0.70, 0.60, 0.50, 0.40, 0.30, 0.20])
HAND_Y = np.array([1, 1, 1, 0, 1, 0, 0, 0, 0, 0])


def test_the_measures_of_a_set_worked_by_hand():
    found = card.measures(HAND_Y, HAND_P)
    expected = {"default_rate": 0.4, "cut_off": 0.70, "predicted_default_share": 0.4, "true_positive_share": 0.3,
                "false_positive_share": 0.1, "false_negative_share": 0.1, "true_negative_share": 0.5,
                "accuracy": 0.8, "precision": 0.75, "recall": 0.75, "f1": 0.75}
    assert found == pytest.approx(expected, abs=1e-12)


def test_the_cut_off_is_the_committed_one_and_a_row_at_it_is_predicted_non_default():
    found = card.measures(HAND_Y, HAND_P)
    assert found["cut_off"] == em.cut_off(HAND_P, HAND_Y.mean(), em.CUT_OFF_AT_SHARE) == HAND_P[4]
    # The row at the cut-off is a default: counted as predicted default it would raise the true positive share.
    assert found["true_positive_share"] == pytest.approx(0.3) and found["false_negative_share"] == pytest.approx(0.1)


def test_rows_tied_at_the_cut_off_make_precision_and_recall_differ():
    p = np.array([0.95, 0.90, 0.70, 0.70, 0.70, 0.60, 0.50, 0.40, 0.30, 0.20])
    found = card.measures(HAND_Y, p)
    assert found["predicted_default_share"] == pytest.approx(0.2)
    assert found["precision"] == pytest.approx(1.0) and found["recall"] == pytest.approx(0.5)
    assert found["f1"] == pytest.approx(2 * 1.0 * 0.5 / 1.5)


def test_without_ties_precision_recall_and_f1_are_equal():
    rng = np.random.default_rng(3)
    p = rng.permutation(np.linspace(0.01, 0.99, 997))
    y = (rng.random(997) < p).astype(int)
    found = card.measures(y, p)
    assert found["precision"] == pytest.approx(found["recall"]) and found["f1"] == pytest.approx(found["recall"])
    assert 0.0 < found["precision"] < 1.0


def test_a_cut_off_at_the_highest_score_refuses_and_no_hit_gives_zero_rates():
    with pytest.raises(card.RunRefused, match="^no-row-predicted-default$"):
        card.measures([1, 0, 0, 0], [0.6, 0.6, 0.6, 0.2])
    missed = card.measures([0, 1, 0, 0], [0.9, 0.5, 0.4, 0.3])
    assert (missed["precision"], missed["recall"], missed["f1"]) == (0.0, 0.0, 0.0)


def test_an_accuracy_that_differs_from_the_matrix_refuses(monkeypatch):
    monkeypatch.setattr(card.em, "pcc", lambda y, p, cut, strict: 0.5)
    with pytest.raises(card.RunRefused, match="^accuracy-differs-from-the-matrix$"):
        card.measures(HAND_Y, HAND_P)


def test_the_curve_has_ten_bins_from_the_lowest_probabilities_and_ties_follow_the_row_position():
    # Eleven rows: the first bin holds the extra one. All of the tied scores 0.5 sit across bins by row position.
    p = np.array([0.5, 0.5, 0.1, 0.1, 0.2, 0.3, 0.4, 0.6, 0.7, 0.8, 0.9])
    y = np.array([1, 0, 1, 0, 0, 0, 0, 1, 1, 1, 0])
    position = np.array([9, 4, 0, 1, 2, 3, 5, 6, 7, 8, 10])
    curve = card.calibration_curve(y, p, position)
    assert [row["bin"] for row in curve] == list(range(1, 11))
    assert [row["mean_predicted_probability"] for row in curve] == pytest.approx(
        [0.1, 0.2, 0.3, 0.4, 0.5, 0.5, 0.6, 0.7, 0.8, 0.9])
    assert [row["observed_default_rate"] for row in curve] == pytest.approx([0.5, 0, 0, 0, 0, 1, 1, 1, 1, 0])
    swapped = card.calibration_curve(y, p, np.array([4, 9, *position[2:]]))
    assert [row["observed_default_rate"] for row in swapped][4:6] == [1, 0]


def _columns(**changes):
    n = 20
    return {"row_position": np.arange(n), "fold": np.arange(n) % N_FOLDS, "label": np.arange(n) % 2,
            "probability": np.linspace(0.05, 0.95, n), **changes}


def _with(values, index, value):
    values = np.array(values, dtype=np.float64)
    values[index] = value
    return values


@pytest.mark.parametrize("name, changes", [
    ("row-positions", {"row_position": _with(np.arange(20), 5, 21)}),
    ("row-positions", {"row_position": _with(np.arange(20), 5, 6)}),
    ("row-positions", {key: np.array([]) for key in ("row_position", "fold", "label", "probability")}),
    ("labels", {"label": _with(np.arange(20) % 2, 3, 2)}),
    ("labels", {"label": _with(np.arange(20) % 2, 3, np.nan)}),
    ("labels", {"label": np.zeros(20)}),
    ("probabilities", {"probability": _with(np.linspace(0.05, 0.95, 20), 3, 0.0)}),
    ("probabilities", {"probability": _with(np.linspace(0.05, 0.95, 20), 3, 1.0)}),
    ("probabilities", {"probability": _with(np.linspace(0.05, 0.95, 20), 3, np.nan)}),
    ("folds", {"fold": np.arange(20) % 4}),
])
def test_each_column_check_fails_under_its_own_name_and_stops_the_rest(name, changes):
    checks = card.check_columns(_columns(**changes), N_FOLDS)
    assert checks[-1] == (name, False) and all(passed for _, passed in checks[:-1])


def test_sound_columns_pass_every_check():
    assert card.check_columns(_columns(), N_FOLDS) == [
        ("row-positions", True), ("labels", True), ("probabilities", True), ("folds", True)]


def _git(root, *arguments):
    identity = ["-c", "user.name=synthetic", "-c", "user.email=synthetic@example.invalid", "-c", "commit.gpgsign=false"]
    subprocess.run(["git", "-C", str(root), *identity, *arguments], check=True, capture_output=True)


def _code_paths(root):
    return {name: root / relative for name, relative in card.CODE_FILES.items()}


def repository(tmp_path, monkeypatch, untracked=None, **changes):
    """Return a synthetic committed repository with copies of the code files, and a prediction file, its manifest and
    a result folder beside it; ``changes`` replaces prediction columns and ``untracked`` names a file not committed."""
    root = tmp_path / "repo"
    for relative in (*card.CODE_FILES.values(), card.audit.PROTOCOL_PATH):
        target = root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        if relative.startswith("scripts/") or relative == card.CODE_FILES["metric_module"]:
            shutil.copyfile(ROOT / relative, target)
        else:
            target.write_text(f"synthetic {relative}\n", encoding="utf-8")
    _git(root, "init", "-q")
    _git(root, "add", "-A")
    if untracked is not None:
        _git(root, "rm", "-q", "--cached", "--", untracked)
    _git(root, "commit", "-q", "-m", "synthetic")
    monkeypatch.setattr(card, "ROOT", root)
    monkeypatch.setattr(card, "loaded_code", lambda config_source: _code_paths(root))
    n = 1003
    rng = np.random.default_rng(11)
    p = 1.0 / (1.0 + np.exp(-rng.normal(-1.2, 0.9, n)))
    position = rng.permutation(n)
    columns = {"row_position": position, "fold": position % N_FOLDS, "label": (rng.random(n) < p).astype(np.int64),
               "probability": p, **changes}
    folder = tmp_path / "calibration"
    prediction = folder / card.audit.PREDICTION_KEY
    prediction.parent.mkdir(parents=True)
    pq.write_table(pa.table(columns), prediction)
    manifest = json.dumps({"files": {card.audit.PREDICTION_KEY: card.audit.sha256_bytes(prediction.read_bytes())}})
    (folder / "manifest.json").write_text(manifest, encoding="utf-8")
    results = tmp_path / "results"
    results.mkdir()
    head = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], check=True, capture_output=True).stdout
    return {"root": root, "commit": head.decode("ascii").strip(), "manifest": folder / "manifest.json",
            "manifest_sha": card.audit.sha256_bytes(manifest.encode("utf-8")), "results": results,
            "prediction": prediction, "columns": columns}


CONFIG = types.SimpleNamespace(N_FOLDS=N_FOLDS)


def _run(env, **changes):
    arguments = {"root": env["root"], "commit": env["commit"], "manifest_path": env["manifest"],
                 "manifest_sha256": env["manifest_sha"], "result_folder": env["results"], "run_name": RUN_NAME,
                 "config_source": CONFIG, "printer": lambda line: None, **changes}
    return card.run(**arguments)


def _arguments(env):
    return ["--commit", env["commit"], "--manifest-path", str(env["manifest"]), "--manifest-sha256",
            env["manifest_sha"], "--result-folder", str(env["results"]), "--run-name", RUN_NAME]


def test_a_run_writes_rounded_measures_the_curve_and_its_record_once(tmp_path, monkeypatch):
    env = repository(tmp_path, monkeypatch)
    path = _run(env)
    assert path == env["results"] / f"{RUN_NAME}.json"
    saved = json.loads(path.read_text(encoding="utf-8"))
    assert sorted(saved) == ["calibration_curve", "configuration", "data_part", "measures", "run_record"]
    assert saved["data_part"] == "Development, cross-fitted, not the test split"
    y, p = env["columns"]["label"], env["columns"]["probability"]
    assert saved["measures"] == {key: round(value, 4) for key, value in card.measures(y, p).items()}
    curve = card.calibration_curve(y, p, env["columns"]["row_position"])
    assert saved["calibration_curve"] == [
        {"bin": row["bin"], "mean_predicted_probability": round(row["mean_predicted_probability"], 4),
         "observed_default_rate": round(row["observed_default_rate"], 4)} for row in curve]
    record = saved["run_record"]
    assert record["code_commit"] == env["commit"] and record["run_name"] == RUN_NAME
    assert record["default_rate_source"] == "mean of the label in the checked prediction file"
    assert record["code_sha256"] == {name: card.audit.sha256_bytes((env["root"] / relative).read_bytes())
                                     for name, relative in card.CODE_FILES.items()}
    assert record["input_sha256"] == {"manifest": env["manifest_sha"],
                                      "prediction": card.audit.sha256_bytes(env["prediction"].read_bytes())}
    before = path.read_bytes()
    with pytest.raises(card.RunRefused, match="^result-file-exists$"):
        _run(env)
    assert path.read_bytes() == before


def _numbers(value):
    if isinstance(value, dict):
        return [number for item in value.values() for number in _numbers(item)]
    if isinstance(value, list):
        return [number for item in value for number in _numbers(item)]
    return [value] if isinstance(value, (int, float)) else []


def test_the_result_holds_no_count(tmp_path, monkeypatch):
    saved = json.loads(_run(repository(tmp_path, monkeypatch)).read_text(encoding="utf-8"))
    assert [row.pop("bin") for row in saved["calibration_curve"]] == list(range(1, 11))
    numbers = _numbers(saved)
    assert len(numbers) == 11 + 2 * 10
    assert all(isinstance(number, float) and 0.0 <= number <= 1.0 for number in numbers)


ALLOWED_LINE = re.compile(r"(manifest-chain|row-positions|labels|probabilities|folds): (pass|fail)|result file: .+|"
                          r"REFUSED: [a-z-]+")


def test_main_prints_check_names_and_the_path_only(tmp_path, monkeypatch, capsys):
    env = repository(tmp_path, monkeypatch)
    assert card.main(_arguments(env), config_source=CONFIG) == 0
    lines = capsys.readouterr().out.splitlines()
    assert all(ALLOWED_LINE.fullmatch(line) for line in lines), lines
    assert lines[-1] == f"result file: {env['results'] / f'{RUN_NAME}.json'}" and len(lines) == 6


def test_main_stops_at_a_failed_check_without_a_result(tmp_path, monkeypatch, capsys):
    env = repository(tmp_path, monkeypatch, fold=np.zeros(1003, dtype=np.int64))
    assert card.main(_arguments(env), config_source=CONFIG) == 2
    assert capsys.readouterr().out.splitlines() == [
        "manifest-chain: pass", "row-positions: pass", "labels: pass", "probabilities: pass", "folds: fail",
        "REFUSED: integrity-check-failed"]
    assert not any(env["results"].iterdir())


def test_main_shows_only_the_type_of_an_unexpected_error(tmp_path, monkeypatch, capsys):
    env = repository(tmp_path, monkeypatch)
    env["manifest"].unlink()
    assert card.main(_arguments(env), config_source=CONFIG) == 2
    assert capsys.readouterr().out == "ERROR: FileNotFoundError\n"


def test_the_manifest_chain_refuses_a_differing_manifest_or_prediction_file(tmp_path, monkeypatch):
    env = repository(tmp_path, monkeypatch)
    with pytest.raises(card.RunRefused, match="^i0-manifest-differs$"):
        _run(env, manifest_sha256="0" * 64)
    env["prediction"].write_bytes(env["prediction"].read_bytes() + b"\0")
    with pytest.raises(card.RunRefused, match="^i0-prediction-differs$"):
        _run(env)
    assert not any(env["results"].iterdir())


def test_another_commit_a_dirty_tree_or_a_malformed_run_name_refuses(tmp_path, monkeypatch):
    env = repository(tmp_path, monkeypatch)
    with pytest.raises(card.RunRefused, match="^head-differs-from-the-commit$"):
        _run(env, commit="0" * 40)
    with pytest.raises(card.RunRefused, match="^run-name-malformed$"):
        _run(env, run_name="model-card-measures-1")
    (env["root"] / card.CODE_FILES["config"]).write_text("changed\n", encoding="utf-8")
    with pytest.raises(card.RunRefused, match="^tracked-tree-dirty$"):
        _run(env)
    assert not any(env["results"].iterdir())


def test_code_that_is_not_committed_or_is_loaded_from_elsewhere_refuses(tmp_path, monkeypatch):
    env = repository(tmp_path, monkeypatch, untracked=card.CODE_FILES["run_script"])
    with pytest.raises(card.RunRefused, match="^code-file-not-committed$"):
        _run(env)
    monkeypatch.setattr(card, "loaded_code", lambda config_source: _code_paths(ROOT))
    with pytest.raises(card.RunRefused, match="^repository-root-differs-from-the-loaded-code$"):
        _run(env)
    assert not any(env["results"].iterdir())


def test_the_loaded_code_is_the_script_the_metric_module_the_input_module_and_the_configuration():
    config = types.SimpleNamespace(__file__=str(ROOT / card.CODE_FILES["config"]))
    assert card.loaded_code(config) == {name: (ROOT / relative).resolve() for name, relative in card.CODE_FILES.items()}


def test_a_result_folder_inside_the_repository_or_missing_refuses(tmp_path, monkeypatch):
    env = repository(tmp_path, monkeypatch)
    inside = env["root"] / "results"
    inside.mkdir()
    with pytest.raises(card.RunRefused, match="^result-folder-inside-the-repository$"):
        _run(env, result_folder=inside)
    with pytest.raises(card.RunRefused, match="^result-folder-missing$"):
        _run(env, result_folder=tmp_path / "absent")
    assert not any(inside.iterdir())


def test_the_script_imports_from_the_project_the_metric_module_and_the_configuration_only():
    tree = ast.parse((ROOT / card.CODE_FILES["run_script"]).read_text(encoding="utf-8"))
    imported = {(node.module, alias.name) for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)
                and (node.module or "").split(".")[0] == "src" for alias in node.names}
    assert imported == {("src.models", "evaluation_metrics"), ("src", "config")}
