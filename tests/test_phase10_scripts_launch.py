import os
import re
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "launch.sh"

# Each pattern names an action the launcher must never contain.
NEVER_RUN = [
    ("a package install", re.compile(r"\bnpm\s+(install|ci|i|add|update|exec)\b|\bnpx\b|\bpip3?\b")),
    ("a fetch", re.compile(r"\bcurl\b|\bwget\b")),
    ("the pipeline", re.compile(r"run_pipeline|src\.models|src\.pipeline")),
    ("the split opened once", re.compile(r"sealed")),
    ("a git command", re.compile(r"\bgit\b")),
    ("a removal", re.compile(r"\brm\s")),
    ("a host other than the loopback address", re.compile(r"0\.0\.0\.0|localhost")),
]

PLANTED = [
    "npm install",
    "npm ci",
    "npx next dev",
    "pip install fastapi",
    "curl http://127.0.0.1:8000/api/v1/health",
    "bash scripts/run_pipeline.sh",
    '"$PYTHON" -m src.models.sealed_evaluation',
    "git pull",
    "rm -rf frontend/.next",
    "next start --hostname 0.0.0.0",
]

ENVIRONMENT_REASONS = (
    "REFUSED: port 8000 already answers on 127.0.0.1",
    "REFUSED: port 3000 already answers on 127.0.0.1",
    "REFUSED: the frontend packages are not installed; install them as the README says",
    "REFUSED: npm is not on the PATH",
)


def never_run_findings(text):
    return [name for name, pattern in NEVER_RUN if pattern.search(text)]


def launch(*arguments, api_base=None):
    environment = {key: value for key, value in os.environ.items() if key != "CREDIT09_API_BASE"}
    if api_base is not None:
        environment["CREDIT09_API_BASE"] = api_base
    result = subprocess.run(["/bin/bash", str(SCRIPT), *map(str, arguments), "--check-only"], capture_output=True,
                            text=True, timeout=60, check=False, env=environment)
    return result.returncode, result.stdout.splitlines()


@pytest.fixture
def locked_files(tmp_path):
    manifest = tmp_path / "refit-manifest.json"
    calibrator = tmp_path / "calibrator.json"
    manifest.write_text("{}", encoding="utf-8")
    calibrator.write_text("{}", encoding="utf-8")
    return manifest, calibrator


def test_script_holds_no_never_run_action():
    assert never_run_findings(SCRIPT.read_text(encoding="utf-8")) == []


@pytest.mark.parametrize("line", PLANTED)
def test_planted_never_run_line_is_found(line):
    assert never_run_findings(SCRIPT.read_text(encoding="utf-8") + "\n" + line + "\n")


def test_npm_runs_only_the_build_and_the_start():
    assert set(re.findall(r"\bnpm\s+run\s+(\S+)", SCRIPT.read_text(encoding="utf-8"))) == {"build", "start"}


def test_every_address_is_the_loopback_address():
    assert set(re.findall(r"\b\d+\.\d+\.\d+\.\d+\b", SCRIPT.read_text(encoding="utf-8"))) == {"127.0.0.1"}


def test_planted_other_address_is_found():
    text = SCRIPT.read_text(encoding="utf-8") + '\nLOOPBACK="192.168.1.2"\n'
    assert set(re.findall(r"\b\d+\.\d+\.\d+\.\d+\b", text)) != {"127.0.0.1"}


def test_fixtures_mode_clears_the_api_base_and_sets_the_fixture_switch():
    text = SCRIPT.read_text(encoding="utf-8")
    assert "unset CREDIT09_API_BASE" in text
    assert 'export CREDIT09_FIXTURE_MODE="$FIXTURE_MODE"' in text
    assert re.search(r'FIXTURE_MODE="on"', text) and re.search(r'FIXTURE_MODE="off"', text)


def test_unknown_mode_is_refused_before_anything_is_printed():
    code, lines = launch("demo")
    assert code == 2
    assert lines == ["REFUSED: the mode must be fixtures, synthetic or locked"]


def test_unknown_argument_is_refused():
    code, lines = launch("fixtures", "--port")
    assert code == 2 and lines[-1].startswith("REFUSED: unknown argument")


@pytest.mark.parametrize("mode", ["fixtures", "synthetic"])
def test_locked_flags_are_refused_in_other_modes(mode, locked_files):
    manifest, _ = locked_files
    code, lines = launch(mode, "--refit-manifest", manifest, api_base="http://127.0.0.1:8000/api/v1")
    assert code == 2
    assert lines == [f"mode: {mode}", "REFUSED: --refit-manifest and --calibrator belong to the locked mode"]


def test_locked_mode_needs_both_files():
    code, lines = launch("locked")
    assert code == 2
    assert lines == ["mode: locked", "the locked mode is for the Owner only",
                     "REFUSED: the locked mode needs --refit-manifest and --calibrator"]


def test_locked_mode_refuses_a_relative_path(locked_files):
    _, calibrator = locked_files
    code, lines = launch("locked", "--refit-manifest", "refit-manifest.json", "--calibrator", calibrator)
    assert code == 2 and lines[-1] == "REFUSED: --refit-manifest and --calibrator take absolute paths"


def test_locked_mode_refuses_a_missing_file(tmp_path, locked_files):
    manifest, _ = locked_files
    code, lines = launch("locked", "--refit-manifest", manifest, "--calibrator", tmp_path / "missing.json")
    assert code == 2 and lines[-1] == "REFUSED: a file given to the locked mode does not exist"


@pytest.mark.parametrize("mode", ["synthetic", "locked"])
def test_service_modes_need_the_api_base(mode, locked_files):
    manifest, calibrator = locked_files
    extra = ["--refit-manifest", manifest, "--calibrator", calibrator] if mode == "locked" else []
    code, lines = launch(mode, *extra)
    assert code == 2 and lines[-1] == "REFUSED: set CREDIT09_API_BASE to the service on 127.0.0.1:8000"


@pytest.mark.parametrize("api_base", [
    "http://localhost:8000/api/v1",
    "http://127.0.0.1:80001/api/v1",
    "https://127.0.0.1:8000/api/v1",
    "http://0.0.0.0:8000/api/v1",
])
def test_api_base_off_the_loopback_service_is_refused(api_base):
    code, lines = launch("synthetic", api_base=api_base)
    assert code == 2 and lines[-1] == "REFUSED: CREDIT09_API_BASE must name http://127.0.0.1:8000"


def test_service_mode_needs_an_executable_python(tmp_path):
    code, lines = launch("synthetic", "--python", tmp_path / "missing-python", api_base="http://127.0.0.1:8000/api/v1")
    assert code == 2 and lines[-1] == "REFUSED: the Python interpreter is not executable"


def test_fixtures_check_only_stops_before_starting_anything():
    code, lines = launch("fixtures", api_base="http://127.0.0.1:8000/api/v1")
    assert lines[0] == "mode: fixtures"
    assert (code, lines[1:]) == (0, ["check-only: ok"]) or (code == 2 and lines[1:] and lines[-1] in ENVIRONMENT_REASONS)
