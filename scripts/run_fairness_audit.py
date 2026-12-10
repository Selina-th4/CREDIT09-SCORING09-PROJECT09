"""Single run of the fairness audit on the Development out-of-fold predictions of the final configuration.

The run is bound to the commit given as an argument: it refuses when HEAD differs, when the tracked tree is dirty, when
the repository root is not the folder the code is loaded from, when a loaded code file differs from its blob at the
commit, or when a result file of its run name exists. Before the prediction file is parsed, the run manifest is hashed
against the expected SHA-256 passed in, and the file against the digest the manifest lists. The result file holds
group-level aggregates and the run record only; the printed lines hold check ids with pass or fail, the coverage
counts, the class counts and the result path, never a value of the data.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pyarrow as pa  # noqa: E402
import pyarrow.parquet as pq  # noqa: E402

from src.models import fairness  # noqa: E402

PROTOCOL_PATH = "plans/260925-roadmap-phase-0-10/protocol-phase-11-fairness.md"
PROTOCOL_VERSION = 1
CODE_FILES = {"audit_module": "src/models/fairness.py", "run_script": "scripts/run_fairness_audit.py",
              "check_script": "scripts/check_fairness_result.py"}
CONFIG_FILE = "src/config.py"
FEATURE_TABLE = "data/processed/feature_table.parquet"
GENDER_FILE = "data/processed/fairness_code_gender.parquet"
CONFIGURATION = "xgboost-T"
PREDICTION_KEY = "xgboost-T/calibrated-oof.parquet"
PREDICTION_COLUMNS = ["row_position", "fold", "label", "probability"]
GENDER_COLUMNS = ["SK_ID_CURR", "CODE_GENDER"]
RUN_NAME = re.compile(r"step111-fairness-([0-9]{2})")
SHA256 = re.compile(r"[0-9a-f]{64}")
COMMIT = re.compile(r"[0-9a-f]{40}")
GIT_TIMEOUT_SECONDS = 60
NOT_RECORDED = "not recorded"
TRAINING_INPUT_CHECKS = ("equal", NOT_RECORDED)
INPUT_FILES = ("prediction", "feature_table", "gender_file", "manifest")
RECORD_ITEMS = ("protocol_version", "protocol_sha256", "code_commit", "code_sha256", "config_sha256",
                "configuration", "boundary_source", "settings", "run_name", "run_number", "input_sha256",
                "training_input_check")


class RunRefused(Exception):
    """A run is refused before it writes anything; only reason codes are carried."""

    def __init__(self, reasons):
        super().__init__(", ".join(reasons))
        self.reasons = list(reasons)


def sha256_bytes(data) -> str:
    return hashlib.sha256(data).hexdigest()


def result_path(result_folder, run_name) -> Path:
    """Return the result file of ``run_name``; a malformed run name refuses."""
    if not isinstance(run_name, str) or RUN_NAME.fullmatch(run_name) is None:
        raise RunRefused(["run-name-malformed"])
    return Path(result_folder) / f"fairness-result-{run_name}.json"


def check_run_number(run_name, run_number) -> None:
    """Refuse a run number that is not a positive integer or differs from the two-digit suffix of the run name."""
    if isinstance(run_number, bool) or not isinstance(run_number, int) or run_number < 1:
        raise RunRefused(["run-number-malformed"])
    if int(RUN_NAME.fullmatch(run_name).group(1)) != run_number:
        raise RunRefused(["run-number-differs-from-the-run-name"])


def check_result_folder(root, result_folder) -> None:
    """Refuse a result folder that is missing or lies inside the repository."""
    folder = Path(result_folder).resolve()
    if not folder.is_dir():
        raise RunRefused(["result-folder-missing"])
    repository = Path(root).resolve()
    if folder == repository or repository in folder.parents:
        raise RunRefused(["result-folder-inside-the-repository"])


def loaded_code(config_source) -> dict:
    """Return the path of each code file this process runs: the audit module, this script, the check script and the
    configuration module."""
    return {"audit_module": Path(fairness.__file__).resolve(), "run_script": Path(__file__).resolve(),
            "check_script": (ROOT / CODE_FILES["check_script"]).resolve(),
            "config": Path(config_source.__file__).resolve()}


def code_bytes(root, paths) -> dict:
    """Return the bytes of each loaded code file keyed by its path relative to ``root``; a file loaded from outside
    ``root`` or from another relative path refuses."""
    repository = Path(root).resolve()
    expected = {**CODE_FILES, "config": CONFIG_FILE}
    if sorted(paths) != sorted(expected):
        raise RunRefused(["repository-root-differs-from-the-loaded-code"])
    if any(Path(paths[name]).resolve() != repository / relative for name, relative in expected.items()):
        raise RunRefused(["repository-root-differs-from-the-loaded-code"])
    return {relative: Path(paths[name]).read_bytes() for name, relative in expected.items()}


def _git_call(root, *arguments):
    try:
        return subprocess.run(["git", "-C", str(root), *arguments], capture_output=True,
                              timeout=GIT_TIMEOUT_SECONDS, check=False)
    except (OSError, subprocess.TimeoutExpired):
        raise RunRefused(["git-command-failed"]) from None


def _git(root, *arguments):
    done = _git_call(root, *arguments)
    if done.returncode != 0:
        raise RunRefused(["git-command-failed"])
    return done.stdout


def committed_state(root, commit, code) -> dict:
    """Return the commit and the SHA-256 of the protocol there. Another HEAD, a dirty tracked tree, or a code file in
    ``code`` (relative path to the bytes loaded) that is absent from the commit or differs from its blob refuses."""
    if not isinstance(commit, str) or COMMIT.fullmatch(commit) is None:
        raise RunRefused(["commit-malformed"])
    if _git(root, "rev-parse", "HEAD").decode("ascii").strip() != commit:
        raise RunRefused(["head-differs-from-the-commit"])
    if _git(root, "status", "--porcelain", "--untracked-files=no").strip():
        raise RunRefused(["tracked-tree-dirty"])
    for relative, data in code.items():
        blob = _git_call(root, "show", f"{commit}:{relative}")
        if blob.returncode != 0:
            raise RunRefused(["code-file-not-committed"])
        if sha256_bytes(blob.stdout) != sha256_bytes(data):
            raise RunRefused(["code-file-differs-from-the-commit"])
    return {"code_commit": commit, "protocol_sha256": sha256_bytes(_git(root, "show", f"{commit}:{PROTOCOL_PATH}"))}


def verified_prediction(manifest_path, expected_sha256) -> tuple:
    """Return the prediction bytes after the manifest chain: the manifest against ``expected_sha256``, then the
    file beside it against the digest the manifest lists."""
    if not isinstance(expected_sha256, str) or SHA256.fullmatch(expected_sha256) is None:
        raise RunRefused(["expected-manifest-sha256-malformed"])
    data = Path(manifest_path).read_bytes()
    if sha256_bytes(data) != expected_sha256:
        raise RunRefused(["i0-manifest-differs"])
    files = json.loads(data.decode("utf-8")).get("files")
    listed = files.get(PREDICTION_KEY) if isinstance(files, dict) else None
    if not isinstance(listed, str) or SHA256.fullmatch(listed) is None:
        raise RunRefused(["i0-manifest-does-not-list-the-file"])
    content = (Path(manifest_path).parent / PREDICTION_KEY).read_bytes()
    if sha256_bytes(content) != listed:
        raise RunRefused(["i0-prediction-differs"])
    return content, listed


def _columns(data, columns) -> dict:
    table = pq.read_table(pa.BufferReader(data), columns=list(columns))
    return {name: table.column(name).to_numpy() for name in columns}


def read_inputs(root, prediction, income_field) -> tuple:
    """Return the audit inputs and the SHA-256 of each input file."""
    feature_bytes = (Path(root) / FEATURE_TABLE).read_bytes()
    gender_bytes = (Path(root) / GENDER_FILE).read_bytes()
    p = _columns(prediction, PREDICTION_COLUMNS)
    f = _columns(feature_bytes, ["SK_ID_CURR", "TARGET", income_field])
    g = _columns(gender_bytes, GENDER_COLUMNS)
    inputs = fairness.Inputs(row_position=p["row_position"], fold=p["fold"], label=p["label"],
                             probability=p["probability"], ids=f["SK_ID_CURR"], target=f["TARGET"],
                             income=f[income_field], gender_ids=g["SK_ID_CURR"], gender_codes=g["CODE_GENDER"])
    hashes = {"prediction": sha256_bytes(prediction), "feature_table": sha256_bytes(feature_bytes),
              "gender_file": sha256_bytes(gender_bytes)}
    return inputs, hashes


def training_input_check(feature_sha256, recorded_sha256) -> str:
    """Return ``equal`` or ``not recorded``; a recorded hash that differs refuses."""
    if recorded_sha256 is None:
        return NOT_RECORDED
    if feature_sha256 != recorded_sha256:
        raise RunRefused(["i7-feature-table-differs-from-the-training-input"])
    return "equal"


def _settings_record(settings) -> dict:
    return {"min_rows": settings.min_rows, "min_positives": settings.min_positives,
            "floor_rows": settings.floor_rows, "floor_positives": settings.floor_positives,
            "bound": list(settings.bound), "replicates": settings.replicates, "level": settings.level,
            "ece_bins": settings.ece_bins, "seed": settings.seed, "n_folds": settings.n_folds}


def _is_sha(value) -> bool:
    return isinstance(value, str) and SHA256.fullmatch(value) is not None


def _hash_map(value, names) -> bool:
    return isinstance(value, dict) and sorted(value) == sorted(names) and all(_is_sha(v) for v in value.values())


def record_problems(record, target) -> list:
    """Return the run record items that are missing or whose value is malformed; an empty list means i8 passes."""
    if sorted(record) != sorted(RECORD_ITEMS):
        return ["items"]
    settings = record["settings"]
    expected_settings = {"min_rows": fairness.MIN_ROWS, "min_positives": fairness.MIN_POSITIVES,
                         "floor_rows": fairness.MIN_ROWS, "floor_positives": fairness.MIN_POSITIVES,
                         "bound": list(fairness.RATIO_BOUND), "replicates": fairness.REPLICATES,
                         "level": fairness.LEVEL, "ece_bins": fairness.ECE_BINS}
    run_name = record["run_name"]
    named = isinstance(run_name, str) and RUN_NAME.fullmatch(run_name) is not None
    checks = {
        "protocol_version": record["protocol_version"] == PROTOCOL_VERSION,
        "protocol_sha256": _is_sha(record["protocol_sha256"]),
        "code_commit": isinstance(record["code_commit"], str) and COMMIT.fullmatch(record["code_commit"]) is not None,
        "code_sha256": _hash_map(record["code_sha256"], CODE_FILES),
        "config_sha256": _is_sha(record["config_sha256"]),
        "configuration": record["configuration"] == CONFIGURATION,
        "boundary_source": record["boundary_source"] == f"{CONFIG_FILE} at {record['code_commit']}",
        "settings": (isinstance(settings, dict) and all(settings.get(k) == v for k, v in expected_settings.items())
                     and all(isinstance(settings.get(k), int) and not isinstance(settings.get(k), bool)
                             and settings.get(k) > 0 for k in ("seed", "n_folds"))),
        "run_name": named and Path(target).name == f"fairness-result-{run_name}.json",
        "run_number": (named and not isinstance(record["run_number"], bool) and isinstance(record["run_number"], int)
                       and int(RUN_NAME.fullmatch(run_name).group(1)) == record["run_number"]),
        "input_sha256": _hash_map(record["input_sha256"], INPUT_FILES),
        "training_input_check": record["training_input_check"] in TRAINING_INPUT_CHECKS,
    }
    return [name for name in RECORD_ITEMS if not checks[name]]


def run(root, commit, manifest_path, manifest_sha256, result_folder, run_name, run_number,
        training_input_sha256=None, config_source=None, printer=print) -> dict:
    """Run the audit once and write its result file; return the result with its run record."""
    if config_source is None:
        from src import config as config_source
    target = result_path(result_folder, run_name)
    check_run_number(run_name, run_number)
    check_result_folder(root, result_folder)
    if target.exists():
        raise RunRefused(["result-file-exists"])
    code = code_bytes(root, loaded_code(config_source))
    state = committed_state(root, commit, code)
    settings = fairness.settings_from(config_source)
    scoring_values = fairness.scoring_from(config_source)
    prediction, _ = verified_prediction(manifest_path, manifest_sha256)
    printer("i0: pass")
    inputs, hashes = read_inputs(root, prediction, config_source.LIMIT_INCOME_FIELD)
    checks = fairness.check_inputs(inputs, settings.n_folds)
    for check, passed in checks:
        printer(f"{check}: {'pass' if passed else 'fail'}")
    if not all(passed for _, passed in checks) or len(checks) != len(fairness.CHECK_IDS):
        raise RunRefused(["integrity-check-failed"])
    training = training_input_check(hashes["feature_table"], training_input_sha256)
    printer(f"i7: pass ({training})")
    result = fairness.audit(inputs, scoring_values=scoring_values, settings=settings)
    record = {
        "protocol_version": PROTOCOL_VERSION, **state,
        "code_sha256": {name: sha256_bytes(code[path]) for name, path in CODE_FILES.items()},
        "config_sha256": sha256_bytes(code[CONFIG_FILE]),
        "configuration": CONFIGURATION, "boundary_source": f"{CONFIG_FILE} at {commit}",
        "settings": _settings_record(settings), "run_name": run_name, "run_number": run_number,
        "input_sha256": {**hashes, "manifest": manifest_sha256}, "training_input_check": training,
    }
    if record_problems(record, target):
        raise RunRefused(["i8-run-record-incomplete"])
    printer("i8: pass")
    result["run_record"] = record
    data = (json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")
    with open(target, "xb") as handle:
        handle.write(data)
    return {"result": result, "path": target}


def _check_module():
    import importlib.util

    spec = importlib.util.spec_from_file_location("check_fairness_result", ROOT / CODE_FILES["check_script"])
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main(argv=None, config_source=None) -> int:
    """Run the audit and print the check lines, the coverage counts, the class counts and the result path."""
    parser = argparse.ArgumentParser(prog="run_fairness_audit",
                                     description="Fairness audit on the Development out-of-fold predictions.")
    parser.add_argument("--repository-root", required=True, type=Path)
    parser.add_argument("--commit", required=True)
    parser.add_argument("--manifest-path", required=True, type=Path)
    parser.add_argument("--manifest-sha256", required=True)
    parser.add_argument("--result-folder", required=True, type=Path)
    parser.add_argument("--run-name", required=True)
    parser.add_argument("--run-number", required=True, type=int)
    parser.add_argument("--training-input-sha256")
    arguments = parser.parse_args(argv)
    try:
        if config_source is None:
            from src import config as config_source
        outcome = run(arguments.repository_root, arguments.commit, arguments.manifest_path,
                      arguments.manifest_sha256, arguments.result_folder, arguments.run_name, arguments.run_number,
                      arguments.training_input_sha256, config_source=config_source)
        check = _check_module()
        gate = check.coverage(outcome["result"], config_source.SCORE_CUT_POINTS)
        print(f"expected cells: {gate['expected']}")
        print(f"classified cells: {gate['classified']}")
        print(f"coverage gate: {'pass' if gate['passed'] else 'fail'}")
        for name, count in check.class_counts(outcome["result"]).items():
            print(f"class {name}: {count}")
        print(f"result file: {outcome['path']}")
    except (RunRefused, fairness.AuditRefused) as refusal:
        print(f"REFUSED: {refusal}")
        return 2
    except Exception as error:  # noqa: BLE001
        # Only the type is shown: the message of an error raised while a file is parsed could quote a value.
        print(f"ERROR: {type(error).__name__}")
        return 2
    return 0 if gate["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
