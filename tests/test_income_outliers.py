import ast
import importlib.util
import json
import re
import shutil
import subprocess
from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
import pytest

ROOT = Path(__file__).resolve().parents[1]


def _load(name, relative):
    # Loaded by file path: the scripts folder is not a package.
    spec = importlib.util.spec_from_file_location(name, ROOT / relative)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


outliers = _load("measure_income_outliers", "scripts/measure_income_outliers.py")
intake = outliers.intake


def test_the_shares_of_a_set_worked_by_hand():
    # Quartiles 3 and 7, range 4: the fences are 13 and 19, so 20 and 14 pass the first and 20 alone the second.
    income = [1, 2, 3, 4, 5, 6, 7, 14, 20]
    assert np.quantile(income, outliers.QUARTILES).tolist() == [3, 7]
    found = outliers.shares(income)
    assert found["above"] == pytest.approx({1.5: 2 / 9, 3.0: 1 / 9}) and found["missing"] == 0.0


def test_a_value_at_the_fence_is_not_above_it():
    assert outliers.shares([1, 2, 3, 4, 5, 6, 7, 13, 19])["above"] == pytest.approx({1.5: 1 / 9, 3.0: 0.0})


def test_the_quartiles_are_interpolated_between_the_sorted_values():
    # Quartiles 1.75 and 3.25 of 1, 2, 3, 4: the first fence is 5.5 whatever the order of the rows.
    assert outliers.shares([4, 2, 1, 3])["above"] == {1.5: 0.0, 3.0: 0.0}
    # Other methods would give 2 and 6 here; with 2.25 and 5.75 the first fence is 11.
    values = [1, 2, 3, 5, 6, 11.5]
    first, third = np.quantile(values, outliers.QUARTILES, method="linear")
    assert (first, third) == (2.25, 5.75) and outliers.shares(values)["above"][1.5] == pytest.approx(1 / 6)


def test_missing_incomes_leave_the_fence_shares_and_enter_the_missing_share_only():
    income = [1, 2, 3, 4, 5, 6, 7, 14, 20]
    found = outliers.shares([*income, np.nan, np.nan, np.nan])
    assert found["above"] == outliers.shares(income)["above"] and found["missing"] == pytest.approx(3 / 12)


@pytest.mark.parametrize("income, reason", [([np.nan, np.nan], "no-row-with-an-income"), ([], "no-row-with-an-income"),
                                            ([1.0, 2.0, np.inf], "infinite-income")])
def test_incomes_without_quartiles_refuse(income, reason):
    with pytest.raises(outliers.RunRefused, match=f"^{reason}$"):
        outliers.shares(income)


def _evidence(feature_sha, splits_sha, status="COMPLETE"):
    rows = [{"path": path, "pinned_sha256": sha, "recomputed_sha256": sha, "result": "EQUAL"}
            for path, sha in ((intake.FEATURE_TABLE, feature_sha), (intake.SPLITS, splits_sha))]
    return {"run": {"status": status}, "pins": rows}


def test_the_recorded_hashes_are_those_of_the_table_and_of_the_split_file():
    assert outliers.recorded_hashes(_evidence("a" * 64, "b" * 64)) == {
        intake.FEATURE_TABLE: "a" * 64, intake.SPLITS: "b" * 64}


def _changed(change):
    evidence = _evidence("a" * 64, "b" * 64)
    change(evidence)
    return evidence


@pytest.mark.parametrize("change, reason", [
    (lambda e: e["run"].update(status="STOPPED"), "input-record-incomplete"),
    (lambda e: e.pop("pins"), "input-record-malformed"),
    (lambda e: e["pins"][0].pop("result"), "input-record-malformed"),
    (lambda e: e["pins"].pop(0), "input-record-without-the-hash"),
    (lambda e: e["pins"].append(dict(e["pins"][0])), "input-record-without-the-hash"),
    (lambda e: e["pins"][0].update(result="DIFFERENT"), "input-record-without-the-hash"),
    (lambda e: e["pins"][0].update(recomputed_sha256="c" * 64), "input-record-without-the-hash"),
    (lambda e: e["pins"][1].update(pinned_sha256="b", recomputed_sha256="b"), "input-record-without-the-hash"),
])
def test_an_input_record_that_does_not_prove_both_hashes_refuses(change, reason):
    with pytest.raises(outliers.RunRefused, match=f"^{reason}$"):
        outliers.recorded_hashes(_changed(change))


def _git(root, *arguments):
    identity = ["-c", "user.name=synthetic", "-c", "user.email=synthetic@example.invalid", "-c", "commit.gpgsign=false"]
    return subprocess.run(["git", "-C", str(root), *identity, *arguments], check=True, capture_output=True).stdout


N = 400


def repository(tmp_path, monkeypatch, table_ids=None, untracked=None):
    """Return a synthetic committed repository with copies of the scripts, an intake evidence file and, not committed,
    a feature table and a split file; ``table_ids`` replaces the keys of the table."""
    root = tmp_path / "repo"
    for relative in outliers.CODE_FILES.values():
        target = root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / relative, target)
    protocol = root / outliers.audit.PROTOCOL_PATH
    protocol.parent.mkdir(parents=True)
    protocol.write_text("synthetic\n", encoding="utf-8")
    members = np.arange(1000, 1000 + N)
    income = np.round(np.random.default_rng(5).lognormal(10.0, 1.0, N), 2)
    income[:20] = np.nan
    table = root / intake.FEATURE_TABLE
    splits = root / intake.SPLITS
    for path in (table, splits, root / intake.EVIDENCE):
        path.parent.mkdir(parents=True, exist_ok=True)
    pq.write_table(pa.table({outliers.ID_COLUMN: members if table_ids is None else table_ids,
                             outliers.INCOME_COLUMN: pa.array(income, from_pandas=True)}), table)
    splits.write_text("synthetic\n", encoding="utf-8")
    evidence = _evidence(*(outliers.audit.sha256_bytes(path.read_bytes()) for path in (table, splits)))
    (root / intake.EVIDENCE).write_text(json.dumps(evidence), encoding="utf-8")
    _git(root, "init", "-q")
    _git(root, "add", "--", "scripts", "plans", intake.EVIDENCE)
    if untracked is not None:
        _git(root, "rm", "-q", "--cached", "--", untracked)
    _git(root, "commit", "-q", "-m", "synthetic")
    monkeypatch.setattr(outliers, "ROOT", root)
    monkeypatch.setattr(outliers, "loaded_code",
                        lambda: {name: root / relative for name, relative in outliers.CODE_FILES.items()})
    return {"root": root, "commit": _git(root, "rev-parse", "HEAD").decode("ascii").strip(), "income": income,
            "loader": lambda given: (members, np.arange(N) % 5), "table": table, "splits": splits}


def _main(env, capsys, commit=None, loader=None):
    status = outliers.main(["--commit", commit or env["commit"]], loader=loader or env["loader"])
    return status, capsys.readouterr().out.splitlines()


FENCE = "share of rows with an income above the upper fence at"
CHECKS = ["commit: pass", "input-record: pass", "development-rows: pass"]


def test_a_run_prints_the_checks_and_three_rounded_shares_and_writes_nothing(tmp_path, monkeypatch, capsys):
    env = repository(tmp_path, monkeypatch)
    before = sorted(path for path in env["root"].rglob("*") if ".git" not in path.parts)
    status, lines = _main(env, capsys)
    found = outliers.shares(env["income"])
    assert 0.0 < found["above"][3.0] < found["above"][1.5] and found["missing"] == 0.05
    assert status == 0 and lines == CHECKS + [
        f"{FENCE} 1.5 IQR: {found['above'][1.5]:.4f}", f"{FENCE} 3 IQR: {found['above'][3.0]:.4f}",
        "share of all Development rows with a missing income: 0.0500"]
    assert sorted(path for path in env["root"].rglob("*") if ".git" not in path.parts) == before


def test_the_screen_holds_no_number_but_the_factors_and_the_shares(tmp_path, monkeypatch, capsys):
    _, lines = _main(repository(tmp_path, monkeypatch), capsys)
    numbers = re.findall(r"[0-9][0-9.]*", "\n".join(lines))
    assert numbers[0] == "1.5" and numbers[2] == "3" and len(numbers) == 5
    assert all(re.fullmatch(r"0\.[0-9]{4}", numbers[index]) for index in (1, 3, 4))


def test_another_commit_or_a_dirty_tree_refuses(tmp_path, monkeypatch, capsys):
    env = repository(tmp_path, monkeypatch)
    assert _main(env, capsys, commit="0" * 40) == (2, ["REFUSED: head-differs-from-the-commit"])
    assert _main(env, capsys, commit="HEAD") == (2, ["REFUSED: commit-malformed"])
    (env["root"] / outliers.audit.PROTOCOL_PATH).write_text("changed\n", encoding="utf-8")
    assert _main(env, capsys) == (2, ["REFUSED: tracked-tree-dirty"])


@pytest.mark.parametrize("relative", [outliers.CODE_FILES["run_script"], intake.EVIDENCE])
def test_a_script_or_an_evidence_file_that_is_not_committed_refuses(tmp_path, monkeypatch, capsys, relative):
    env = repository(tmp_path, monkeypatch, untracked=relative)
    assert _main(env, capsys) == (2, ["REFUSED: code-file-not-committed"])


def test_code_loaded_from_another_folder_refuses(tmp_path, monkeypatch, capsys):
    env = repository(tmp_path, monkeypatch)
    monkeypatch.setattr(outliers, "loaded_code",
                        lambda: {name: ROOT / relative for name, relative in outliers.CODE_FILES.items()})
    assert _main(env, capsys) == (2, ["REFUSED: repository-root-differs-from-the-loaded-code"])


@pytest.mark.parametrize("name, reason", [("table", "feature-table-refused"),
                                          ("splits", "development-members-refused")])
def test_an_input_whose_bytes_differ_from_the_record_refuses(tmp_path, monkeypatch, capsys, name, reason):
    env = repository(tmp_path, monkeypatch)
    env[name].write_bytes(env[name].read_bytes() + b"\0")
    assert _main(env, capsys) == (2, [*CHECKS[:2], f"REFUSED: {reason}"])


@pytest.mark.parametrize("ids", [np.arange(1001, 1001 + N), np.r_[np.arange(1000, 999 + N), 1000]])
def test_a_table_with_a_row_outside_the_development_part_or_a_repeated_row_refuses(tmp_path, monkeypatch, capsys, ids):
    env = repository(tmp_path, monkeypatch, table_ids=ids)
    assert _main(env, capsys) == (2, [*CHECKS[:2], "REFUSED: rows-are-not-the-development-part"])


def test_an_unexpected_error_shows_its_type_only(tmp_path, monkeypatch, capsys):
    env = repository(tmp_path, monkeypatch)
    (env["root"] / intake.EVIDENCE).unlink()
    assert _main(env, capsys) == (2, ["ERROR: FileNotFoundError"])


def test_the_command_takes_the_commit_and_no_path(capsys):
    with pytest.raises(SystemExit):
        outliers.main(["--commit", "0" * 40, "--input", "x"])
    assert "unrecognized arguments" in capsys.readouterr().err


def test_the_loaded_code_is_the_three_scripts():
    assert outliers.loaded_code() == {name: (ROOT / relative).resolve()
                                      for name, relative in outliers.CODE_FILES.items()}


def test_the_script_opens_no_file_for_writing_and_names_no_data_path():
    tree = ast.parse((ROOT / outliers.CODE_FILES["run_script"]).read_text(encoding="utf-8"))
    called = {node.func.attr if isinstance(node.func, ast.Attribute) else getattr(node.func, "id", "")
              for node in ast.walk(tree) if isinstance(node, ast.Call)}
    assert not called & {"open", "write", "write_bytes", "write_text", "write_table", "to_csv", "to_parquet"}
    texts = [node.value for node in ast.walk(tree) if isinstance(node, ast.Constant) and isinstance(node.value, str)]
    assert not [text for text in texts if text.startswith(("data/", "artifacts/"))]
