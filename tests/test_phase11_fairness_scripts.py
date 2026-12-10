import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import types
from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from src.models import fairness
from src.scoring import score as scoring

ROOT = Path(__file__).resolve().parents[1]
FORMULA = {"pdo": 37.0, "anchor_score": 512.0, "anchor_odds": 13.0}
CUTS = tuple(sorted(float(v) for v in scoring.score_from_pd(np.array([0.5, 0.3, 0.2]), **FORMULA)))
CONFIG = {
    "SEED": 42, "N_FOLDS": 5, "SCORE_PDO": 37.0, "SCORE_ANCHOR_SCORE": 512.0, "SCORE_ANCHOR_ODDS": 13.0,
    "SCORE_CUT_POINTS": CUTS, "GRADE_COUNT": 4, "SCORE_MERGED_GRADE_MAP": None,
    "LIMIT_CAPS": (0.0, 1300.0, 3500.0, 7000.0), "LIMIT_MULTIPLES": (0.0, 0.75, 1.5, 2.25),
    "LIMIT_NO_LIMIT_GRADES": ("G1",), "LIMIT_UNIT": 25.0, "LIMIT_MISSING_INCOME": "zero",
    "LIMIT_MISSING_INCOME_AMOUNT": None, "LIMIT_INCOME_FIELD": "INCOME_SYN",
}
RUN_NAME = "step111-fairness-01"


def _load(name, relative):
    # Loaded by file path: the scripts folder is not a package.
    spec = importlib.util.spec_from_file_location(name, ROOT / relative)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


runner = _load("run_fairness_audit", "scripts/run_fairness_audit.py")
checker = _load("check_fairness_result", "scripts/check_fairness_result.py")


@pytest.fixture(autouse=True, scope="module")
def isolated():
    # Only inside an isolated copy, recognised by the git ceiling of its run, must data and artifacts be absent.
    ceilings = [Path(item) for item in os.environ.get("GIT_CEILING_DIRECTORIES", "").split(os.pathsep) if item]
    if any(folder in ROOT.parents for folder in ceilings):
        for name in ("data", "artifacts"):
            assert not (ROOT / name).exists(), f"{name} exists beside the tests"


@pytest.fixture(autouse=True)
def few_replicates(monkeypatch):
    monkeypatch.setattr(fairness, "REPLICATES", 40)


def config(**changes):
    return types.SimpleNamespace(**{**CONFIG, **changes})


def _git(root, *arguments):
    identity = ["-c", "user.name=synthetic", "-c", "user.email=synthetic@example.invalid", "-c", "commit.gpgsign=false"]
    subprocess.run(["git", "-C", str(root), *identity, *arguments], check=True, capture_output=True)


def _parquet(path, columns):
    path.parent.mkdir(parents=True, exist_ok=True)
    sink = pa.BufferOutputStream()
    pq.write_table(pa.table(columns), sink)
    data = sink.getvalue().to_pybytes()
    path.write_bytes(data)
    return data


def _sha(data):
    return runner.sha256_bytes(data)


def _code_paths(root):
    return {name: root / relative for name, relative in {**runner.CODE_FILES, "config": runner.CONFIG_FILE}.items()}


def repository(tmp_path, monkeypatch, n=1200, flip_label=False, untracked=None):
    """Return a synthetic committed repository with copies of the three code files, and its data, manifest and result
    folder; the run is pointed at those copies as the code it loaded. ``untracked`` names a file left out of the
    commit."""
    root = tmp_path / "repo"
    for relative in (*runner.CODE_FILES.values(), runner.PROTOCOL_PATH, runner.CONFIG_FILE):
        target = root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        if relative in runner.CODE_FILES.values():
            shutil.copyfile(ROOT / relative, target)
        else:
            target.write_text(f"synthetic {relative}\n", encoding="utf-8")
    _git(root, "init", "-q")
    _git(root, "add", "-A")
    if untracked is not None:
        _git(root, "rm", "-q", "--cached", "--", untracked)
    _git(root, "commit", "-q", "-m", "synthetic")
    monkeypatch.setattr(runner, "loaded_code", lambda config_source: _code_paths(root))
    rng = np.random.default_rng(7)
    p = 1.0 / (1.0 + np.exp(-rng.normal(-1.2, 0.9, n)))
    y = (rng.random(n) < p).astype(np.int64)
    ids = 200001 + 3 * np.arange(n)
    codes = np.where(np.arange(n) % 2 == 0, "F", "M")
    positions = rng.permutation(n)
    target = y.copy()
    if flip_label:
        target[0] = 1 - target[0]
    feature = _parquet(root / runner.FEATURE_TABLE, {"SK_ID_CURR": ids, "TARGET": target,
                                                     "INCOME_SYN": rng.uniform(500.0, 9000.0, n),
                                                     "OTHER": rng.normal(size=n)})
    order = rng.permutation(n)
    _parquet(root / runner.GENDER_FILE, {"SK_ID_CURR": ids[order], "CODE_GENDER": codes[order]})
    run_folder = tmp_path / "artifacts" / "calibration"
    prediction = _parquet(run_folder / runner.PREDICTION_KEY,
                          {"row_position": positions, "fold": positions % 5, "label": y[positions],
                           "probability": p[positions]})
    manifest = json.dumps({"run_kind": "calibration-run", "files": {runner.PREDICTION_KEY: _sha(prediction)}},
                          sort_keys=True).encode("utf-8")
    (run_folder / "manifest.json").write_bytes(manifest)
    results = tmp_path / "results"
    results.mkdir()
    head = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], check=True,
                          capture_output=True).stdout.decode("ascii").strip()
    return {"root": root, "commit": head, "manifest": run_folder / "manifest.json", "manifest_sha": _sha(manifest),
            "results": results, "prediction": run_folder / runner.PREDICTION_KEY, "feature_sha": _sha(feature)}


def _run(env, **changes):
    arguments = {"root": env["root"], "commit": env["commit"], "manifest_path": env["manifest"],
                 "manifest_sha256": env["manifest_sha"], "result_folder": env["results"], "run_name": RUN_NAME,
                 "run_number": 1, "config_source": config(), "printer": lambda line: None, **changes}
    return runner.run(**arguments)


def _main_arguments(env):
    return ["--repository-root", str(env["root"]), "--commit", env["commit"], "--manifest-path", str(env["manifest"]),
            "--manifest-sha256", env["manifest_sha"], "--result-folder", str(env["results"]), "--run-name", RUN_NAME,
            "--run-number", "1"]


def test_a_run_writes_its_result_once_with_a_complete_run_record(tmp_path, monkeypatch):
    env = repository(tmp_path, monkeypatch)
    outcome = _run(env)
    path = env["results"] / f"fairness-result-{RUN_NAME}.json"
    assert outcome["path"] == path and path.exists()
    saved = json.loads(path.read_text(encoding="utf-8"))
    record = saved["run_record"]
    assert sorted(record) == sorted(runner.RECORD_ITEMS)
    assert record["code_commit"] == env["commit"] and record["run_name"] == RUN_NAME and record["run_number"] == 1
    for name, relative in runner.CODE_FILES.items():
        assert record["code_sha256"][name] == _sha((env["root"] / relative).read_bytes())
    assert record["config_sha256"] == _sha((env["root"] / runner.CONFIG_FILE).read_bytes())
    assert record["protocol_sha256"] == _sha((env["root"] / runner.PROTOCOL_PATH).read_bytes())
    assert record["training_input_check"] == runner.NOT_RECORDED
    assert record["settings"]["floor_rows"] == record["settings"]["min_rows"]
    assert runner.record_problems(record, path) == []
    assert checker.coverage(saved, CUTS)["passed"]
    with pytest.raises(runner.RunRefused, match="result-file-exists"):
        _run(env)


@pytest.mark.parametrize("item, value", [
    ("protocol_sha256", ""), ("code_commit", None), ("code_sha256", {}), ("config_sha256", "x" * 64),
    ("configuration", "other"), ("boundary_source", ""), ("settings", {}), ("run_name", "step111-fairness-02"),
    ("run_number", 2), ("input_sha256", {"prediction": "0" * 64}), ("training_input_check", None),
])
def test_check_i8_names_each_missing_or_malformed_record_item(tmp_path, monkeypatch, item, value):
    env = repository(tmp_path, monkeypatch)
    outcome = _run(env)
    record = dict(outcome["result"]["run_record"])
    record[item] = value
    assert item in runner.record_problems(record, outcome["path"])
    del record[item]
    assert runner.record_problems(record, outcome["path"]) == ["items"]


def test_the_training_input_hash_is_compared_when_recorded(tmp_path, monkeypatch):
    env = repository(tmp_path, monkeypatch)
    assert _run(env, training_input_sha256=env["feature_sha"])["result"]["run_record"]["training_input_check"] == "equal"
    with pytest.raises(runner.RunRefused, match="i7-feature-table-differs"):
        _run(env, run_name="step111-fairness-02", run_number=2, training_input_sha256="0" * 64)


def test_another_commit_a_dirty_tree_or_a_malformed_run_name_refuses(tmp_path, monkeypatch):
    env = repository(tmp_path, monkeypatch)
    with pytest.raises(runner.RunRefused, match="head-differs-from-the-commit"):
        _run(env, commit="0" * 40)
    with pytest.raises(runner.RunRefused, match="run-name-malformed"):
        _run(env, run_name="fairness-01")
    with pytest.raises(runner.RunRefused, match="run-number-malformed"):
        _run(env, run_number=0)
    with pytest.raises(runner.RunRefused, match="run-number-differs-from-the-run-name"):
        _run(env, run_number=2)
    (env["root"] / runner.CONFIG_FILE).write_text("changed\n", encoding="utf-8")
    with pytest.raises(runner.RunRefused, match="tracked-tree-dirty"):
        _run(env)
    assert not any(env["results"].iterdir())


def test_a_code_file_left_out_of_the_commit_refuses(tmp_path, monkeypatch):
    env = repository(tmp_path, monkeypatch, untracked=runner.CODE_FILES["audit_module"])
    with pytest.raises(runner.RunRefused, match="code-file-not-committed"):
        _run(env)
    assert not any(env["results"].iterdir())


def test_a_root_other_than_the_folder_of_the_loaded_code_refuses(tmp_path, monkeypatch):
    env = repository(tmp_path, monkeypatch)
    monkeypatch.setattr(runner, "loaded_code", lambda config_source: _code_paths(ROOT))
    with pytest.raises(runner.RunRefused, match="repository-root-differs-from-the-loaded-code"):
        _run(env)
    assert not any(env["results"].iterdir())


def test_the_loaded_code_is_the_audit_module_the_two_scripts_and_the_configuration_module():
    paths = runner.loaded_code(types.SimpleNamespace(__file__=str(ROOT / runner.CONFIG_FILE)))
    assert paths == {name: (ROOT / relative).resolve() for name, relative in
                     {**runner.CODE_FILES, "config": runner.CONFIG_FILE}.items()}


def test_a_result_folder_inside_the_repository_or_missing_refuses(tmp_path, monkeypatch):
    env = repository(tmp_path, monkeypatch)
    inside = env["root"] / "results"
    inside.mkdir()
    with pytest.raises(runner.RunRefused, match="result-folder-inside-the-repository"):
        _run(env, result_folder=inside)
    with pytest.raises(runner.RunRefused, match="result-folder-missing"):
        _run(env, result_folder=tmp_path / "absent")
    assert not any(inside.iterdir())


def test_the_manifest_chain_refuses_a_differing_manifest_or_prediction_file(tmp_path, monkeypatch):
    env = repository(tmp_path, monkeypatch)
    with pytest.raises(runner.RunRefused, match="i0-manifest-differs"):
        _run(env, manifest_sha256="f" * 64)
    env["prediction"].write_bytes(env["prediction"].read_bytes() + b"\0")
    with pytest.raises(runner.RunRefused, match="i0-prediction-differs"):
        _run(env)
    assert not any(env["results"].iterdir())


def test_a_failed_integrity_check_is_printed_and_refuses(tmp_path, monkeypatch, capsys):
    env = repository(tmp_path, monkeypatch, flip_label=True)
    code = runner.main(_main_arguments(env), config_source=config())
    out = capsys.readouterr().out.strip().splitlines()
    assert code == 2
    assert out == ["i0: pass", "i1: pass", "i2: pass", "i3: pass", "i4: fail", "REFUSED: integrity-check-failed"]
    assert not any(env["results"].iterdir())


ALLOWED_LINE = re.compile(r"(i[0-8]: (pass|fail)( \(.*\))?|expected cells: \d+|classified cells: \d+|"
                          r"coverage gate: (pass|fail)|class [a-z :]+: \d+|result file: .+|REFUSED: [a-z0-9, -]+)")


def test_main_prints_check_ids_counts_and_the_path_only(tmp_path, monkeypatch, capsys):
    env = repository(tmp_path, monkeypatch)
    code = runner.main(_main_arguments(env), config_source=config())
    out = capsys.readouterr().out.strip().splitlines()
    assert code == 0
    assert all(ALLOWED_LINE.fullmatch(line) for line in out), out
    assert "expected cells: 10" in out and "classified cells: 10" in out and "coverage gate: pass" in out


def test_the_expected_cells_come_from_the_cut_points_alone():
    keys = checker.expected_cells(CUTS)
    assert len(keys) == 3 + 3 + 4
    assert len(checker.expected_cells(CUTS[:1])) == 3 + 1 + 2


def _result(cells, groups=None):
    return {"cells": cells, "groups": groups or {}}


def _cells():
    return [{"measure": m, "index": i, "class": fairness.INCLUDES_ZERO if m != fairness.BAND_RATIO else fairness.NO_FINDING,
             "label": fairness.cell_label(m, i), "below_display_floor": False, "direction": "F higher than M",
             "beyond_bound_not_distinguishable": False} for m, i in checker.expected_cells(CUTS)]


def test_the_coverage_gate_fails_on_an_omitted_a_repeated_or_an_unclassed_cell():
    cells = _cells()
    assert checker.coverage(_result(cells), CUTS) == {"expected": 10, "classified": 10, "passed": True}
    assert not checker.coverage(_result(cells[1:]), CUTS)["passed"]
    assert not checker.coverage(_result(cells + cells[:1]), CUTS)["passed"]
    unclassed = [dict(cells[0], **{"class": "fair"}), *cells[1:]]
    assert not checker.coverage(_result(unclassed), CUTS)["passed"]


@pytest.mark.parametrize("position, cell_class", [
    (0, fairness.FINDING), (0, fairness.NO_FINDING), (3, fairness.EXCLUDES_ZERO), (3, fairness.INCLUDES_ZERO),
])
def test_the_coverage_gate_fails_on_a_class_its_measure_cannot_take(position, cell_class):
    cells = _cells()
    cells[position] = dict(cells[position], **{"class": cell_class})
    assert not checker.coverage(_result(cells), CUTS)["passed"]


def _planted():
    cells = _cells()
    cells[0]["class"] = fairness.EXCLUDES_ZERO
    cells[3]["class"] = fairness.FINDING
    cells[4].update({"class": fairness.INCONCLUSIVE, "beyond_bound_not_distinguishable": True})
    cells[5].update({"class": fairness.FINDING, "below_display_floor": True})
    groups = {"F": {"below_display_floor": False}, "M": {"below_display_floor": False},
              "XNA": {"below_display_floor": True}}
    return _result(cells, groups)


SENTENCES = [
    "The AUC gap is classed interval only: excludes zero; F higher than M.",
    "The band assignment ratio at boundary 1 is classed finding; F higher than M.",
    "The band assignment ratio at boundary 2 is classed inconclusive, beyond the bound, not distinguishable; "
    "F higher than M.",
    "Group XNA is below the display floor.",
]


def test_the_prominence_gate_needs_every_required_sentence_in_the_first_paragraph():
    result = _planted()
    assert checker.required_sentences(result) == SENTENCES
    report = f"# Fairness report\n\n{' '.join(SENTENCES)}\n\nLater text.\n"
    assert checker.prominence(result, report) == {"missing": [], "floor_measures": [], "passed": True}
    late = f"# Fairness report\n\n{' '.join(SENTENCES[1:])}\n\n{SENTENCES[0]}\n"
    assert checker.prominence(result, late) == {"missing": [SENTENCES[0]], "floor_measures": [], "passed": False}


@pytest.mark.parametrize("missing", range(4))
def test_the_prominence_gate_fails_on_each_omission(missing):
    kept = [sentence for index, sentence in enumerate(SENTENCES) if index != missing]
    assert not checker.prominence(_planted(), "\n\n".join(["# Title", " ".join(kept)]))["passed"]


@pytest.mark.parametrize("wrong", [
    "The AUC gap includes zero.",
    "The AUC gap is classed interval only: includes zero; F higher than M.",
    "The AUC gap is classed interval only: excludes zero; F lower than M.",
    "See:The AUC gap is classed interval only: excludes zero; F higher than M.",
])
def test_the_prominence_gate_fails_on_wrong_words_for_a_cell(wrong):
    paragraph = " ".join([wrong, *SENTENCES[1:]])
    check = checker.prominence(_planted(), f"# Title\n\n{paragraph}\n")
    assert check["missing"] == [SENTENCES[0]] and not check["passed"]


def test_the_prominence_gate_fails_when_a_group_under_the_floor_is_named_with_a_measure():
    paragraph = " ".join([*SENTENCES, "Group XNA has an AUC near one half."])
    check = checker.prominence(_planted(), f"# Title\n\n{paragraph}\n")
    assert check == {"missing": [], "floor_measures": ["XNA"], "passed": False}
    plain = " ".join([*SENTENCES, "Group XNA is reported by its size only."])
    assert checker.prominence(_planted(), f"# Title\n\n{plain}\n")["passed"]


def test_a_whole_sentence_is_required_for_a_low_boundary_number():
    cell = {"measure": fairness.BAND_RATIO, "index": 1, "class": fairness.FINDING, "direction": "F lower than M",
            "label": fairness.cell_label(fairness.BAND_RATIO, 1), "below_display_floor": False,
            "beyond_bound_not_distinguishable": False}
    sentence = checker.cell_sentence(cell)
    assert checker.holds(f"Before. {sentence} After.", sentence)
    assert not checker.holds(sentence.replace("boundary 1 ", "boundary 10 "), sentence)
    assert not checker.holds(f"x{sentence}", sentence)


def test_check_main_prints_counts_and_gates(tmp_path, capsys):
    path = tmp_path / "result.json"
    path.write_text(json.dumps(_planted()), encoding="utf-8")
    report = tmp_path / "report.md"
    report.write_text("# Title\n\nNothing here.\n", encoding="utf-8")
    code = checker.main(["--result-path", str(path), "--report-path", str(report)], config_source=config())
    out = capsys.readouterr().out.strip().splitlines()
    assert code == 1
    assert out[:3] == ["expected cells: 10", "classified cells: 10", "coverage gate: pass"]
    assert "prominence gate: fail" in out
    assert f"missing from the first paragraph: {SENTENCES[-1]}" in out
    assert checker.main(["--result-path", str(tmp_path / "none.json")], config_source=config()) == 2
