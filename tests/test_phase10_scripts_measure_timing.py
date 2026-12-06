import importlib.util
import json
import re
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "measure_timing.py"
_SPEC = importlib.util.spec_from_file_location("measure_timing", SCRIPT)
timing = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(timing)


class FakeProcess:
    def __init__(self, exit_code=None):
        self.exit_code = exit_code
        self.terminated = False

    def poll(self):
        return self.exit_code

    def terminate(self):
        self.terminated = True

    def wait(self, timeout=None):
        return 0

    def kill(self):
        self.terminated = True


class FakeClock:
    def __init__(self, step):
        self.now = 0.0
        self.step = step

    def __call__(self):
        self.now += self.step
        return self.now


def fake_popen(process, started):
    def popen(command, **options):
        started.append((command, options))
        return process
    return popen


def valid_arguments(tmp_path, *extra):
    return ["--mode", "synthetic", "--cold-starts", "2", "--warm-calls", "3", "--application-id", "A",
            "--proxy-timeout", "15", "--out", str(tmp_path / "timing.json"), *extra]


@pytest.mark.parametrize("host", ["0.0.0.0", "localhost", "192.168.1.2", "::1"])
def test_only_the_loopback_address_is_measured(host):
    with pytest.raises(timing.TimingRefused):
        timing.checked_host(host)
    with pytest.raises(timing.TimingRefused):
        timing.request("GET", timing.HEALTH_PATH, host=host)


def test_loopback_address_is_accepted():
    assert timing.checked_host("127.0.0.1") == "127.0.0.1"


def test_endpoints_cover_every_route_with_the_whatif_route_twice():
    calls = timing.endpoints("A")
    assert [name for name, _, _, _ in calls] == ["applications", "application", "assessment", "whatif-evaluated",
                                                 "whatif-refused", "rules", "codes"]
    assert all(path.startswith("/api/v1/") for _, _, path, _ in calls)
    posts = [(path, body) for _, method, path, body in calls if method == "POST"]
    assert [path for path, _ in posts] == ["/api/v1/applications/A/whatif"] * 2
    evaluated, refused = (json.loads(body) for _, body in posts)
    assert evaluated == {"edits": []}
    assert not all(isinstance(item, dict) for item in refused["edits"]) and refused["edits"]


def test_summary_gives_the_count_median_and_maximum():
    assert timing.summarise([3, 1, 2]) == {"count": 3, "median": 2.0, "maximum": 3.0}
    with pytest.raises(ValueError):
        timing.summarise([])


def test_calls_at_the_proxy_timeout_are_counted():
    assert timing.at_timeout([1.0, 14.99, 15.0, 16.0], 15) == 2
    assert timing.at_timeout([], 15) == 0


def test_service_commands_of_each_mode(tmp_path):
    assert timing.service_command("synthetic", "py") == ["py", "-B", "tests/run_synthetic_api.py"]
    manifest, calibrator = tmp_path / "m.json", tmp_path / "c.json"
    command = timing.service_command("locked", "py", manifest, calibrator)
    assert command[:4] == ["py", "-B", "-m", "src.api.serve"]
    assert command[command.index("--refit-manifest") + 1] == str(manifest)
    assert command[command.index("--calibrator") + 1] == str(calibrator)
    with pytest.raises(timing.TimingRefused):
        timing.service_command("locked", "py", manifest, None)
    with pytest.raises(timing.TimingRefused):
        timing.service_command("fixtures", "py")


def test_start_and_wait_times_to_the_first_ready_answer():
    answers = iter([False, False, True])
    started = []
    process, seconds = timing.start_and_wait(["service"], 180, popen=fake_popen(FakeProcess(), started),
                                             ready=lambda: next(answers), clock=FakeClock(1.0), sleep=lambda _: None)
    assert seconds == pytest.approx(3.0)
    assert started[0][0] == ["service"] and started[0][1]["cwd"] == timing.REPOSITORY
    assert not process.terminated


def test_start_and_wait_refuses_a_service_that_stopped():
    with pytest.raises(timing.TimingRefused, match="stopped before it was ready"):
        timing.start_and_wait(["service"], 180, popen=fake_popen(FakeProcess(exit_code=1), []), ready=lambda: False,
                              clock=FakeClock(1.0), sleep=lambda _: None)


def test_start_and_wait_stops_a_service_not_ready_in_time():
    process = FakeProcess()
    with pytest.raises(timing.TimingRefused, match="not ready in time"):
        timing.start_and_wait(["service"], 5, popen=fake_popen(process, []), ready=lambda: False,
                              clock=FakeClock(10.0), sleep=lambda _: None)
    assert process.terminated


def test_output_file_must_be_new_absolute_and_outside_the_repository(tmp_path):
    with pytest.raises(timing.TimingRefused, match="absolute"):
        timing.checked_output("timing.json")
    with pytest.raises(timing.TimingRefused, match="outside the repository"):
        timing.checked_output(ROOT / "timing-planted.json")
    existing = tmp_path / "existing.json"
    existing.write_text("{}", encoding="utf-8")
    with pytest.raises(timing.TimingRefused, match="already exists"):
        timing.checked_output(existing)
    with pytest.raises(timing.TimingRefused, match="does not exist"):
        timing.checked_output(tmp_path / "missing" / "timing.json")
    assert timing.checked_output(tmp_path / "timing.json") == tmp_path / "timing.json"
    assert not (ROOT / "timing-planted.json").exists()


@pytest.mark.parametrize("change", [
    ["--mode", "fixtures"],
    ["--cold-starts", "0"],
    ["--warm-calls", "0"],
])
def test_argument_refusals(tmp_path, change):
    arguments = valid_arguments(tmp_path)
    arguments[arguments.index(change[0]) + 1] = change[1]
    with pytest.raises(SystemExit):
        timing.parse_arguments(arguments)


def test_main_refuses_a_relative_output_before_starting_anything(capsys):
    arguments = ["--mode", "synthetic", "--cold-starts", "1", "--warm-calls", "1", "--application-id", "A",
                 "--proxy-timeout", "15", "--out", "timing.json"]
    assert timing.main(arguments) == 2
    assert capsys.readouterr().out == "REFUSED: the output file must be an absolute path\n"


def test_main_refuses_the_locked_mode_without_its_files(tmp_path, capsys):
    arguments = valid_arguments(tmp_path)
    arguments[arguments.index("--mode") + 1] = "locked"
    assert timing.main(arguments) == 2
    assert capsys.readouterr().out == "REFUSED: the locked mode needs --refit-manifest and --calibrator\n"
    assert not (tmp_path / "timing.json").exists()


def test_main_writes_the_record_once_and_prints_only_counts(tmp_path, capsys, monkeypatch):
    record = {"mode": "synthetic", "cold_start": {"count": 2, "median": 0.5, "maximum": 0.75},
              "endpoints": {"codes": {"count": 3, "median": 0.01, "maximum": 0.02, "statuses": ["200 ok"]},
                            "rules": {"count": 3, "median": 0.01, "maximum": 0.02, "statuses": ["200 ok"]}},
              "proxy_timeout_seconds": 15.0, "calls_at_the_proxy_timeout": 0, "versions": {}}
    monkeypatch.setattr(timing, "measure", lambda arguments: record)
    assert timing.main(valid_arguments(tmp_path)) == 0
    assert capsys.readouterr().out == "recorded; cold starts 2; calls 6; calls at the proxy timeout 0\n"
    assert json.loads((tmp_path / "timing.json").read_text(encoding="utf-8")) == record
    assert timing.main(valid_arguments(tmp_path)) == 2


def test_versions_hold_the_machine_and_the_node_version():
    found = timing.versions(node_runner=lambda *a, **k: SimpleNamespace(stdout="v20.0.0\n"))
    assert found["node"] == "v20.0.0"
    assert {"machine", "system", "python", "python_packages", "frontend_packages"} <= set(found)


def test_node_version_is_none_without_node():
    def missing(*arguments, **options):
        raise OSError("no node")
    assert timing.node_version(missing) is None


def test_script_prints_only_counts_or_a_refusal():
    printed = re.findall(r"print\((.+)", SCRIPT.read_text(encoding="utf-8"))
    assert len(printed) == 2
    assert all(re.match(r'f"REFUSED: |f"recorded; ', line.strip()) for line in printed)
