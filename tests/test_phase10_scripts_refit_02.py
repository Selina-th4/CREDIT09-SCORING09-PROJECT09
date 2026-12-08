"""The refit launcher copy that reads its seed runs under the output root, and the pipeline script copy that calls it.

A synthetic repository holds the imbalance results; a synthetic output root outside it holds the run manifests of a
source run and of its study run under its artifacts root, pinned by their path from the output root. The approval
check is given to the launcher, so no Development row is read and nothing is fitted. The last tests pin each copy to
its original except the lines that make it a copy.
"""

import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from src.models import artifacts, pin_files, refit_runs, refit_runs_02, runner, tuning

ROOT = Path(__file__).resolve().parents[1]
MODEL, CONFIGURATION = "lightgbm", "CW"
RUN = "step38-refit-lightgbm-CW-01"
SOURCE_RUN = "step35-cw-01"
STUDY_RUN = "step34-study-01"
RESULTS = Path("records/comparison-results.json")
TB1 = {"xgboost": "OS", "lightgbm": "HELD"}
N_BEST = [120, 140, 130, 150, 110]
PARAMS = {"num_leaves": 15}
PROTOCOL = ("## 17. Determinism\n\n### 17.3 Tolerance\n\nFinal tolerance [decided] (slot filled): 1e-15 for every "
            "model.\n\n### 17.4 Model artifacts\n")


class _Approval:
    """An approval check that records the requests it receives and answers with one fixed outcome."""

    def __init__(self, outcome):
        self.outcome = outcome
        self.requests = []

    def __call__(self, request):
        self.requests.append(request)
        return self.outcome


def _bytes(value):
    return json.dumps(value, sort_keys=True).encode("utf-8")


def _world(tmp_path):
    """Write the repository, the output root with the two seed manifests, the configuration, the protocol and pin
    file 1; return the launch arguments, the approval check and the paths."""
    root = tmp_path / "repository"
    output = tmp_path / "output"
    artifacts_root = output / "artifacts"
    configuration = {field: ["A", "B"] for field in runner.CONFIGURATION_FIELDS}
    configuration_file = tmp_path / "configuration.json"
    configuration_file.write_bytes(_bytes(configuration))
    configuration_sha256 = artifacts.sha256_bytes(_bytes(configuration))
    inputs = {"inputs": {"configuration_sha256": configuration_sha256}}
    source_manifest = {"run_kind": artifacts.CONFIGURATION_RUN, "run_id": SOURCE_RUN, "study_run_id": STUDY_RUN,
                       **inputs}
    study_manifest = {"run_kind": artifacts.STUDY_RUN, "run_id": STUDY_RUN, **inputs}
    paths = {
        "source": artifacts.run_directory(artifacts_root, refit_runs.SOURCE_STEPS[CONFIGURATION], SOURCE_RUN)
        / artifacts.MANIFEST_NAME,
        "study": artifacts.run_directory(artifacts_root, tuning.STEP, STUDY_RUN) / artifacts.MANIFEST_NAME,
        "results": root / RESULTS,
    }
    pinned = {
        "source": (output, pin_files.RUN_MANIFEST, SOURCE_RUN, source_manifest),
        "study": (output, pin_files.RUN_MANIFEST, STUDY_RUN, study_manifest),
        "results": (root, pin_files.COMPARISON_RESULTS, "comparison-01", {"step": "3.5", "tb1": TB1}),
    }
    lines = []
    for name, (base, kind, run, content) in pinned.items():
        path = paths[name]
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(_bytes(content))
        lines.append((path.relative_to(base).as_posix(), kind, run, artifacts.file_sha256(path)))
    pin_file = tmp_path / "pin-file-1.txt"
    pin_file.write_bytes("".join(f"{sha}\t{kind}\t{run}\t{path}\n" for path, kind, run, sha in sorted(lines)).encode())
    protocol = tmp_path / "protocol.md"
    protocol.write_bytes(PROTOCOL.encode("utf-8"))
    protocol_sha256 = artifacts.file_sha256(protocol)
    approval = _Approval({"status": runner.APPROVED, "protocol_sha256": protocol_sha256, "params": PARAMS,
                          "fold_n_best": N_BEST})
    arguments = SimpleNamespace(
        run_id=RUN, model=MODEL, configuration=CONFIGURATION, accepted_cases=None, accepted_cases_sha256=None,
        acceptance=None, repository_root=root, split_file=root / runner.SPLIT_FILE_PATH,
        feature_table=root / runner.FEATURE_TABLE_PATH, pinned_split_file_sha256="1" * 64,
        pinned_feature_table_sha256="2" * 64, pinned_identifiers_sha256="3" * 64,
        pinned_identifiers_source_sha256="4" * 64, configuration_file=configuration_file,
        configuration_sha256=configuration_sha256, artifacts_root=artifacts_root, code_commit="5" * 40,
        protocol=protocol, protocol_sha256=protocol_sha256, approval_code="approval-row", pin_file_1=pin_file,
        pin_file_1_sha256=artifacts.file_sha256(pin_file), source_run_id=SOURCE_RUN, imbalance_results=RESULTS,
    )
    directory = artifacts.run_directory(artifacts_root, refit_runs.STEP, RUN).absolute()
    return SimpleNamespace(arguments=arguments, approval=approval, paths=paths, directory=directory,
                           source_manifest=source_manifest, study_manifest=study_manifest)


def test_seeds_under_an_output_root_outside_the_repository_are_read_against_their_pins(tmp_path):
    world = _world(tmp_path)
    prepared = refit_runs_02.prepare_refit_launch(world.arguments, world.approval)
    assert prepared["directory"] == world.directory and prepared["study_run_id"] == STUDY_RUN
    assert prepared["rounds"] == 130 and prepared["spec"]["params"] == PARAMS
    (request,) = world.approval.requests
    assert request["repository_root"] == str(world.arguments.repository_root)
    assert request["source_manifest"] == world.source_manifest and request["study_manifest"] == world.study_manifest
    assert request["source_directory"] == str(world.paths["source"].parent)
    assert request["study_directory"] == str(world.paths["study"].parent)
    assert request["runs_directory"] == str(world.directory.parent) and request["tb1"] == TB1


def test_original_launcher_cannot_read_seeds_outside_the_repository(tmp_path):
    world = _world(tmp_path)
    with pytest.raises(ValueError):
        refit_runs.prepare_refit_launch(world.arguments, world.approval)
    assert world.approval.requests == []


@pytest.mark.parametrize("name", ["source", "study", "results"])
@pytest.mark.parametrize("change, reason", [("changed", "pinned-file-differs"), ("removed", "pinned-file-missing")])
def test_seed_or_results_that_differ_from_their_pin_end_the_launch(tmp_path, name, change, reason):
    world = _world(tmp_path)
    if change == "removed":
        world.paths[name].unlink()
    else:
        world.paths[name].write_bytes(b"{}\n")
    with pytest.raises(tuning.LaunchBlocked) as blocked:
        refit_runs_02.prepare_refit_launch(world.arguments, world.approval)
    assert blocked.value.reasons == [reason]
    assert world.approval.requests == []


def _replaced_once(text, old, new):
    assert text.count(old) == 1
    return text.replace(old, new)


def test_launcher_copy_equals_its_original_except_the_seed_root_lines():
    original = (ROOT / "src/models/refit_runs.py").read_text(encoding="utf-8")
    expected = _replaced_once(
        original,
        "    source_manifest = _pinned_json(pins, root, source_directory",
        "    # Seed runs are pinned by their path from the output root, the parent of the artifacts root.\n"
        "    seed_root = Path(arguments.artifacts_root).absolute().parent\n"
        "    source_manifest = _pinned_json(pins, seed_root, source_directory",
    )
    expected = _replaced_once(expected, "    study_manifest = _pinned_json(pins, root, study_directory",
                              "    study_manifest = _pinned_json(pins, seed_root, study_directory")
    assert (ROOT / "src/models/refit_runs_02.py").read_text(encoding="utf-8") == expected
    assert refit_runs_02.CHILD_ENTRY == refit_runs.CHILD_ENTRY
    assert refit_runs_02.APPROVAL_CHECK_ENTRY == refit_runs.APPROVAL_CHECK_ENTRY


def test_pipeline_script_copy_equals_its_original_except_the_refit_module_line():
    original = (ROOT / "scripts/run_pipeline.sh").read_bytes()
    copy = (ROOT / "scripts/run_pipeline_02.sh").read_bytes()
    old = b"        14:refit) SPEC=(-m src.models.refit_runs); ROOT_KIND=artifacts ;;"
    new = b"        14:refit) SPEC=(-m src.models.refit_runs_02); ROOT_KIND=artifacts ;;"
    assert original.split(b"\n")[72] == old and copy.split(b"\n")[72] == new
    assert copy == original.replace(old, new) and original.count(old) == 1
    assert (ROOT / "scripts/run_pipeline_02.sh").stat().st_mode == (ROOT / "scripts/run_pipeline.sh").stat().st_mode
