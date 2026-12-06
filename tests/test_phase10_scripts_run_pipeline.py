import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "run_pipeline.sh"

# Each pattern names an entry point or an action the re-run script must never contain.
NEVER_RUN = [
    ("the split opened once and its loader", re.compile(r"sealed")),
    ("the search study", re.compile(r"tuning\s+study\b|(^|\s)study(\s|$)", re.M)),
    ("the block builders", re.compile(r"clean_application|aggregate_|assemble_features")),
    ("the audit script", re.compile(r"audit_features")),
    ("the handoff script", re.compile(r"phase2_handoff")),
    ("the intake run command", re.compile(r"phase3_intake\.py\s+run\b")),
    ("a regression or determinism build", re.compile(r"regression|determinism")),
    ("a final validation", re.compile(r"--final\b")),
    ("a committed-value command", re.compile(r"record-threshold|freeze-contract|refresh-governance|finalize-package")),
    ("a service", re.compile(r"src[./]api[./]serve|uvicorn|run_synthetic_api")),
    ("an install or fetch", re.compile(r"\bnpm\b|\bnpx\b|\bnode\b|\bpip3?\b|\bcurl\b|\bwget\b")),
    ("a git write", re.compile(r"git\s+(add|commit|push|checkout|reset|stash|tag)\b")),
    ("a removal or link", re.compile(r"\brm\s|\bln\s+-s")),
    ("the unlock log", re.compile(r"unlock", re.I)),
    ("a fill of a configuration or contract", re.compile(r"\bfill", re.I)),
]

PLANTED = [
    '"$PYTHON" -B -m src.models.sealed_evaluation',
    '"$PYTHON" -B -m src.models.tuning study',
    '"$PYTHON" -B scripts/clean_application.py build',
    '"$PYTHON" -B scripts/aggregate_bureau.py build',
    '"$PYTHON" -B scripts/assemble_features.py build',
    '"$PYTHON" -B scripts/audit_features.py build',
    '"$PYTHON" -B scripts/phase2_handoff.py build',
    '"$PYTHON" -B scripts/phase3_intake.py run --owner-folder x',
    '"$PYTHON" -B scripts/audit_features.py regression',
    '"$PYTHON" -B scripts/prepare_inputs.py determinism',
    '"$PYTHON" -B scripts/phase2_handoff.py validate --final',
    '"$PYTHON" -B scripts/audit_features.py record-threshold',
    '"$PYTHON" -B -m src.api.serve',
    "uvicorn src.api.app:app",
    "npm ci",
    "pip install x",
    "curl http://127.0.0.1:8000",
    "git add scripts",
    "rm -rf x",
    "ln -s a b",
    "cat unlock-log.json",
    '"$PYTHON" -B scripts/fill_config.py',
]

LINE = re.compile(r"(REFUSED: .+|plan: stage [ab]; seeds \d+; steps \d+; rows( \d\d)+|check-only: ok)")


def never_run_findings(text):
    return [name for name, pattern in NEVER_RUN if pattern.search(text)]


def run_script(*arguments):
    result = subprocess.run(["/bin/bash", str(SCRIPT), *map(str, arguments)], capture_output=True, text=True,
                            timeout=60, check=False)
    return result.returncode, result.stdout


def check(out_root, arguments_file, stage="a"):
    return run_script("--out-root", out_root, "--stage", stage, "--arguments", arguments_file,
                      "--python", sys.executable, "--check-only")


def arguments_file(tmp_path, text):
    path = tmp_path / "arguments.txt"
    path.write_text(text, encoding="utf-8")
    return path


VALID = """# planted arguments of a check-only run
seed {source} phase3/step-3-4/study-run
run 01 prepare-inputs
run 02 split
run 11 intake-validate --owner-folder /tmp/owner
run 11 timing-stage-1 --repository-root @REPO --run-id x
run 11 timing-stage-2 --repository-root @REPO --stage-1-manifest @R/artifacts/a/run-manifest.json
run 11 timing-stage-2 --stage-1-manifest-sha256 @SHA256:artifacts/a/run-manifest.json
run 11 score-u --run-directory @R/artifacts/phase3/step-3-3/x
run 13 ud58 --pin-file /tmp/pins.json
run 15 calibration-run --run-id new-id
run 17 render-labels --names-record /tmp/names.json --names-record-sha256 x
run 19 boundaries --repository-root @REPO --run-id x
run 23 api-check --repository-root @REPO
"""


@pytest.fixture
def source(tmp_path):
    folder = tmp_path / "source-run"
    folder.mkdir()
    (folder / "run-manifest.json").write_text("{}", encoding="utf-8")
    return folder


def test_script_holds_no_never_run_entry():
    assert never_run_findings(SCRIPT.read_text(encoding="utf-8")) == []


@pytest.mark.parametrize("line", PLANTED)
def test_planted_never_run_line_is_found(line):
    assert never_run_findings(SCRIPT.read_text(encoding="utf-8") + "\n" + line + "\n")


def test_script_prints_no_path_or_value():
    for line in SCRIPT.read_text(encoding="utf-8").splitlines():
        if re.search(r"\becho\b", line) and ">" not in line:
            assert not re.search(r"\$\{?(R|OUT_ROOT|ARGUMENTS|EXPANDED|REPO|PHYSICAL|PYTHON|argv)\b", line), line


def test_planted_print_of_the_root_is_found():
    planted = 'echo "root: $R"'
    assert re.search(r"\becho\b", planted) and ">" not in planted
    assert re.search(r"\$\{?(R|OUT_ROOT|ARGUMENTS|EXPANDED|REPO|PHYSICAL|PYTHON|argv)\b", planted)


def test_rows_run_in_the_order_of_the_rerun_table():
    rows = re.findall(r"^\s+(\d\d):[a-z0-9-]+", SCRIPT.read_text(encoding="utf-8"), re.M)
    assert rows == sorted(rows)
    assert set(rows) == {"01", "02", "11", "13", "14", "15", "17", "18", "19", "20", "21", "23"}


def test_valid_arguments_pass_the_check_without_creating_the_root(tmp_path, source):
    out_root = tmp_path / "rerun"
    code, output = check(out_root, arguments_file(tmp_path, VALID.format(source=source)))
    if "the tracked tree is not clean" in output:
        pytest.skip("the tracked tree is not clean")
    assert code == 0, output
    assert output.splitlines() == ["plan: stage a; seeds 1; steps 11; rows 01 02 11 13 15 17 19", "check-only: ok"]
    assert not out_root.exists()


def test_run_line_without_arguments_is_accepted(tmp_path):
    out_root = tmp_path / "rerun"
    code, output = check(out_root, arguments_file(tmp_path, "run 01 prepare-inputs\n"))
    if "the tracked tree is not clean" in output:
        pytest.skip("the tracked tree is not clean")
    assert code == 0, output
    assert output.splitlines() == ["plan: stage a; seeds 0; steps 1; rows 01", "check-only: ok"]
    assert not out_root.exists()


def test_every_printed_line_has_a_fixed_form(tmp_path, source):
    _, output = check(tmp_path / "rerun", arguments_file(tmp_path, VALID.format(source=source)))
    assert all(LINE.fullmatch(line) for line in output.splitlines()), output


@pytest.mark.parametrize("arguments, reason", [
    ([], "the output root has no default"),
    (["--out-root", "relative/root", "--stage", "a", "--arguments", "/tmp/a"], "must be an absolute path"),
    (["--out-root", "/tmp/x/../y", "--stage", "a", "--arguments", "/tmp/a"], "a . or .. part"),
    (["--out-root", "/tmp/x", "--stage", "c", "--arguments", "/tmp/a"], "--stage must be a or b"),
    (["--out-root", "/tmp/x", "--stage", "a"], "give --arguments"),
    (["--unknown"], "unknown argument"),
])
def test_command_line_refusals(arguments, reason):
    code, output = run_script(*arguments, "--check-only")
    assert code == 2
    assert output.startswith("REFUSED: ") and reason in output


@pytest.mark.parametrize("relative, reason", [
    ("data/rerun", "a folder the pipeline reads"),
    ("artifacts/rerun", "a folder the pipeline reads"),
    ("docs/evidence/rerun", "a folder the pipeline reads"),
    ("rerun-inside", "inside the repository"),
])
def test_root_in_the_repository_is_refused(tmp_path, source, relative, reason):
    code, output = check(ROOT / relative, arguments_file(tmp_path, VALID.format(source=source)))
    assert code == 2 and reason in output
    assert not (ROOT / relative).exists()


def test_root_in_a_synced_folder_is_refused(tmp_path, source):
    code, output = check(Path.home() / "Documents" / "rerun-planted",
                         arguments_file(tmp_path, VALID.format(source=source)))
    assert code == 2 and "synced folder" in output


def test_existing_root_is_refused(tmp_path, source):
    (tmp_path / "rerun").mkdir()
    code, output = check(tmp_path / "rerun", arguments_file(tmp_path, VALID.format(source=source)))
    assert code == 2 and "already exists" in output


def test_stage_b_needs_the_end_marker(tmp_path, source):
    (tmp_path / "rerun").mkdir()
    code, output = check(tmp_path / "rerun", arguments_file(tmp_path, VALID.format(source=source)), stage="b")
    assert code == 2 and "end marker of stage a" in output


def test_stage_b_refuses_a_second_run(tmp_path, source):
    root = tmp_path / "rerun"
    root.mkdir()
    (root / "stage-a-end").write_text("", encoding="utf-8")
    (root / "stage-b").mkdir()
    code, output = check(root, arguments_file(tmp_path, VALID.format(source=source)), stage="b")
    assert code == 2 and "already run" in output


def test_stage_b_plans_only_the_api_row(tmp_path, source):
    root = tmp_path / "rerun"
    root.mkdir()
    (root / "stage-a-end").write_text("", encoding="utf-8")
    code, output = check(root, arguments_file(tmp_path, VALID.format(source=source)), stage="b")
    if "the tracked tree is not clean" in output:
        pytest.skip("the tracked tree is not clean")
    assert code == 0 and output.splitlines()[0] == "plan: stage b; seeds 0; steps 1; rows 23"


def test_missing_or_relative_arguments_file_is_refused(tmp_path):
    assert "does not exist" in check(tmp_path / "rerun", tmp_path / "missing.txt")[1]
    assert "must be an absolute path" in check(tmp_path / "rerun", "arguments.txt")[1]
    assert "inside the repository" in check(tmp_path / "rerun", ROOT / "arguments.txt")[1]


@pytest.mark.parametrize("line, reason", [
    ("seed {source} /phase3/x", "must be a path relative"),
    ("seed {source} phase3/../x", "a . or .. part"),
    ("seed relative/source phase3/x", "must be an absolute path"),
    ("seed {source} phase3/x y", "a seed line is"),
    ("seed {source} phase3/x\nseed {source} phase3/x", "given twice"),
    ("seed {source} phase3\nseed {source} phase3/x", "inside another"),
    ("seed {source}/missing phase3/x", "not a folder"),
    ("seed {source} phase3/x$y", "a character other than"),
    ("run 08 audit", "not one this script runs"),
    ("run 09 audit", "not one this script runs"),
    ("run 10 handoff", "not one this script runs"),
    ("run 12 study", "not one this script runs"),
    ("run 16 opening", "not one this script runs"),
    ("run 11 study", "not allowed for this row"),
    ("run 11 intake-run", "not allowed for this row"),
    ("run 19 d2-check", "not allowed for this row"),
    ("run 13 comparisons\nrun 11 tuned-main", "follow the re-run order"),
    ("run 18 global --artifacts-root /tmp/x", "set by this script"),
    ("run 01 prepare-inputs --out-root /tmp/x", "set by this script"),
    ("run 18 global --repository-root /tmp/x", "takes @REPO only"),
    ("run 13 ud58 --repository-root @REPO", "set by this script"),
    ("run 11 score-u --run-directory /tmp/x", "under @R/artifacts"),
    ("run 11 score-u --run-directory @R/rows/01", "under @R/artifacts"),
    ("run 11 score-u --run-directory", "has no value"),
    ("run 18 global --run-id=x", "two arguments"),
    ("run 18 global ../x", "a . or .. part"),
    ("run 11 timing-record --stage-1-manifest-sha256 @SHA256:/tmp/x", "relative to the output root"),
    ("run", "a run line is"),
    ("execute 01 prepare-inputs", "starts with seed, run or #"),
])
def test_arguments_file_refusals(tmp_path, source, line, reason):
    code, output = check(tmp_path / "rerun", arguments_file(tmp_path, line.format(source=source) + "\n"))
    assert code == 2, output
    assert output.startswith("REFUSED: line ") and reason in output


def test_arguments_file_without_a_step_is_refused(tmp_path):
    code, output = check(tmp_path / "rerun", arguments_file(tmp_path, "# nothing\n"))
    assert code == 2 and "names no step" in output
