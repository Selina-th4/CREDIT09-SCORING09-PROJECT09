"""Timing of the API over HTTP on the loopback address: cold starts and warm calls per endpoint.

For each cold start the service of the mode is started by this script, timed from process start to a ready
``/health`` answer, then stopped; the warm calls run against one more start. Timings, the machine and the versions are
written to one new JSON file outside the repository and never printed; only counts are printed.
"""

from __future__ import annotations

import argparse
import http.client
import json
import platform
import statistics
import subprocess
import sys
import time
from importlib import metadata
from pathlib import Path

REPOSITORY = Path(__file__).resolve().parents[1]
HOST = "127.0.0.1"
PORT = 8000
PREFIX = "/api/v1"
HEALTH_PATH = f"{PREFIX}/health"
READY_STATUS = "ready"
DEFAULT_PYTHON = "/Users/tranhien/venvs/credit09-py312/bin/python"
PYTHON_PACKAGES = ("fastapi", "uvicorn", "starlette", "pydantic", "numpy", "pandas", "pyarrow", "scikit-learn",
                   "xgboost", "lightgbm")
# The evaluated scenario changes nothing; the refused one holds an edit element that is not an object.
EVALUATED_BODY = b'{"edits": []}'
REFUSED_BODY = b'{"edits": [1]}'


class TimingRefused(Exception):
    """The timing run cannot start; only a reason is carried."""


def checked_host(host) -> str:
    """Return ``host`` when it is the loopback address; refuse any other host."""
    if host != HOST:
        raise TimingRefused("only the loopback address 127.0.0.1 is measured")
    return host


def endpoints(application_id) -> list:
    """Return (name, method, path, body) of each endpoint call timed, the What-if endpoint twice."""
    application = f"{PREFIX}/applications/{application_id}"
    return [
        ("applications", "GET", f"{PREFIX}/applications", None),
        ("application", "GET", application, None),
        ("assessment", "GET", f"{application}/assessment", None),
        ("whatif-evaluated", "POST", f"{application}/whatif", EVALUATED_BODY),
        ("whatif-refused", "POST", f"{application}/whatif", REFUSED_BODY),
        ("rules", "GET", f"{PREFIX}/whatif/rules", None),
        ("codes", "GET", f"{PREFIX}/codes", None),
    ]


def summarise(seconds) -> dict:
    """Return the count, median and maximum of a list of durations in seconds."""
    values = [float(value) for value in seconds]
    if not values:
        raise ValueError("no duration to summarise")
    return {"count": len(values), "median": statistics.median(values), "maximum": max(values)}


def at_timeout(seconds, limit) -> int:
    """Return how many durations reached ``limit`` seconds."""
    return sum(1 for value in seconds if float(value) >= float(limit))


def request(method, path, body=None, *, host=HOST, port=PORT, timeout=60.0) -> tuple:
    """Make one HTTP call and return its duration in seconds, its HTTP status and its envelope status."""
    connection = http.client.HTTPConnection(checked_host(host), port, timeout=timeout)
    headers = {"Content-Type": "application/json"} if body is not None else {}
    started = time.perf_counter()
    try:
        connection.request(method, path, body=body, headers=headers)
        response = connection.getresponse()
        data = response.read()
    finally:
        connection.close()
    elapsed = time.perf_counter() - started
    try:
        envelope_status = json.loads(data.decode("utf-8")).get("status")
    except (ValueError, AttributeError):
        envelope_status = None
    return elapsed, response.status, envelope_status


def port_answers(host=HOST, port=PORT) -> bool:
    """Return whether something accepts a connection on the port."""
    connection = http.client.HTTPConnection(checked_host(host), port, timeout=1.0)
    try:
        connection.connect()
    except OSError:
        return False
    finally:
        connection.close()
    return True


def service_command(mode, python, refit_manifest=None, calibrator=None) -> list:
    """Return the command that starts the service of ``mode`` from the repository root."""
    if mode == "synthetic":
        return [python, "-B", "tests/run_synthetic_api.py"]
    if mode == "locked":
        if not refit_manifest or not calibrator:
            raise TimingRefused("the locked mode needs --refit-manifest and --calibrator")
        return [python, "-B", "-m", "src.api.serve", "--repository-root", str(REPOSITORY),
                "--refit-manifest", str(refit_manifest), "--calibrator", str(calibrator)]
    raise TimingRefused("the mode must be synthetic or locked")


def start_and_wait(command, ready_seconds, *, popen=subprocess.Popen, ready=None, clock=time.perf_counter,
                   sleep=time.sleep) -> tuple:
    """Start the service and return the process and the seconds from its start to a ready ``/health`` answer."""
    ready = ready or _health_ready
    started = clock()
    process = popen(command, cwd=REPOSITORY, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    while True:
        if ready():
            return process, clock() - started
        if process.poll() is not None:
            raise TimingRefused("the service stopped before it was ready")
        if clock() - started > ready_seconds:
            stop(process)
            raise TimingRefused("the service was not ready in time")
        sleep(0.05)


def _health_ready() -> bool:
    try:
        _, status, envelope_status = request("GET", HEALTH_PATH, timeout=2.0)
    except OSError:
        return False
    return status == 200 and envelope_status == READY_STATUS


def stop(process) -> None:
    """Stop the service and wait for it."""
    process.terminate()
    try:
        process.wait(timeout=30)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait()


def node_version(runner=subprocess.run) -> str | None:
    """Return the version of the Node.js runtime on the PATH, or None."""
    try:
        result = runner(["node", "--version"], capture_output=True, text=True, timeout=30, check=False)
    except OSError:
        return None
    return result.stdout.strip() or None


def versions(node_runner=subprocess.run) -> dict:
    """Return the machine, the Python, Node.js and package versions recorded with the timings."""
    packages = {}
    for name in PYTHON_PACKAGES:
        try:
            packages[name] = metadata.version(name)
        except metadata.PackageNotFoundError:
            packages[name] = None
    try:
        manifest = json.loads((REPOSITORY / "frontend" / "package.json").read_text(encoding="utf-8"))
        frontend = {**manifest.get("dependencies", {}), **manifest.get("devDependencies", {})}
    except (OSError, ValueError):
        frontend = None
    return {"machine": platform.machine(), "system": platform.platform(), "processor": platform.processor(),
            "python": platform.python_version(), "node": node_version(node_runner), "python_packages": packages,
            "frontend_packages": frontend}


def checked_output(path) -> Path:
    """Return the output file when it is a new absolute path outside the repository; refuse it otherwise."""
    output = Path(path)
    if not output.is_absolute():
        raise TimingRefused("the output file must be an absolute path")
    resolved = output.parent.resolve() / output.name
    if resolved == REPOSITORY or REPOSITORY in resolved.parents:
        raise TimingRefused("the output file must lie outside the repository")
    if output.exists():
        raise TimingRefused("the output file already exists")
    if not output.parent.is_dir():
        raise TimingRefused("the folder of the output file does not exist")
    return output


def positive(text) -> int:
    value = int(text)
    if value < 1:
        raise argparse.ArgumentTypeError("a count must be at least 1")
    return value


def parse_arguments(argv=None):
    parser = argparse.ArgumentParser(prog="measure_timing", description="Time the API over HTTP on 127.0.0.1.")
    parser.add_argument("--mode", required=True, choices=("synthetic", "locked"))
    parser.add_argument("--cold-starts", required=True, type=positive)
    parser.add_argument("--warm-calls", required=True, type=positive)
    parser.add_argument("--application-id", required=True)
    parser.add_argument("--proxy-timeout", required=True, type=float)
    parser.add_argument("--out", required=True)
    parser.add_argument("--python", default=DEFAULT_PYTHON)
    parser.add_argument("--refit-manifest")
    parser.add_argument("--calibrator")
    parser.add_argument("--ready-seconds", type=float, default=180.0)
    return parser.parse_args(argv)


def measure(arguments) -> dict:
    """Run the cold starts and the warm calls and return the record."""
    command = service_command(arguments.mode, arguments.python, arguments.refit_manifest, arguments.calibrator)
    if port_answers():
        raise TimingRefused("port 8000 already answers")
    cold = []
    for _ in range(arguments.cold_starts):
        process, seconds = start_and_wait(command, arguments.ready_seconds)
        stop(process)
        cold.append(seconds)
    calls = endpoints(arguments.application_id)
    timed = {name: [] for name, _, _, _ in calls}
    statuses = {name: set() for name, _, _, _ in calls}
    process, _ = start_and_wait(command, arguments.ready_seconds)
    try:
        for _ in range(arguments.warm_calls):
            for name, method, path, body in calls:
                seconds, status, envelope_status = request(method, path, body, timeout=arguments.proxy_timeout + 30.0)
                timed[name].append(seconds)
                statuses[name].add(f"{status} {envelope_status}")
    finally:
        stop(process)
    every_call = [value for values in timed.values() for value in values]
    return {
        "mode": arguments.mode,
        "cold_start": summarise(cold),
        "endpoints": {name: {**summarise(values), "statuses": sorted(statuses[name])}
                      for name, values in timed.items()},
        "proxy_timeout_seconds": arguments.proxy_timeout,
        "calls_at_the_proxy_timeout": at_timeout(every_call, arguments.proxy_timeout),
        "versions": versions(),
    }


def main(argv=None) -> int:
    """Measure, write the record once and print only counts; return 0, or 2 when refused."""
    arguments = parse_arguments(argv)
    try:
        output = checked_output(arguments.out)
        record = measure(arguments)
    except TimingRefused as refused:
        print(f"REFUSED: {refused}")
        return 2
    with open(output, "x", encoding="utf-8") as handle:
        json.dump(record, handle, indent=2, sort_keys=True)
        handle.write("\n")
    calls = sum(item["count"] for item in record["endpoints"].values())
    print(f"recorded; cold starts {record['cold_start']['count']}; calls {calls}; "
          f"calls at the proxy timeout {record['calls_at_the_proxy_timeout']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
