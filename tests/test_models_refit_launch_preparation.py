"""The checks of a refit launch in the order the launcher makes them, on a synthetic repository, synthetic run manifests
and comparison results, a synthetic pin file and an approval check given to the launcher. Each input that is missing,
differs from its pin or has another form ends the launch before the approval check is called. No Development row is
read."""

import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from src.models import artifacts, pin_files, refit_runs, runner, tuning

MODEL, CONFIGURATION = "xgboost", "T"
RUN = "step38-refit-xgboost-T-01"
SOURCE_RUN = "step34-tmain-01"
STUDY_RUN = "step34-study-01"
RESULTS = Path("records/comparison-results.json")
TB1 = {"xgboost": "OS", "lightgbm": "HELD"}
N_BEST = [120, 140, 130, 150, 110]
PARAMS = {"max_depth": 3}
PROTOCOL = ("## 17. Determinism\n\n### 17.3 Tolerance\n\nFinal tolerance [decided] (slot filled): {value} for every "
            "model.\n\n### 17.4 Model artifacts\n")

# The faults in the order in which the launcher meets them, each with the reason that ends the launch.
FAULTS = (
    ("pin_file_digest", "pin-file-differs"),
    ("source_unpinned", "file-not-pinned"),
    ("study_not_named", "source-manifest-names-no-study-run"),
    ("study_manifest_of_another_kind", "pinned-kind-differs"),
    ("results_of_another_step", "imbalance-results-unreadable"),
    ("configuration_recorded_elsewhere", "configuration-differs-from-the-source-run"),
    ("run_directory_exists", "run-directory-exists"),
    ("approval_blocked", "approval-blocked-by-the-check"),
    ("protocol_digest_given_differs", "protocol-differs-from-the-token"),
    ("tolerance_differs", "tolerance-differs-from-the-runner"),
    ("no_fold_n_best", "fold-n-best-missing"),
)
APPROVAL_POSITION = [name for name, _ in FAULTS].index("approval_blocked")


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


def _inputs(recorded):
    return {} if recorded is None else {"inputs": {"configuration_sha256": recorded}}


def _world(tmp_path, faults=(), *, results=None, recorded=None, study_run=STUDY_RUN, pinned_as=None):
    """Write a repository with the run manifests of a source run and of its study run, the imbalance results, a
    configuration file, a protocol and a pin file of the three pinned inputs; return the launch arguments, the approval
    check and the paths.

    ``faults`` are names of FAULTS. ``pinned_as`` maps an input ("source", "study", "results") to the kind its pin line
    gets, or to None to leave it out of the pin file.
    """
    faults = set(faults)
    root = tmp_path / "repository"
    artifacts_root = root / "artifacts"
    configuration = {field: ["A", "B"] for field in runner.CONFIGURATION_FIELDS}
    configuration_file = tmp_path / "configuration.json"
    configuration_file.write_bytes(_bytes(configuration))
    configuration_sha256 = artifacts.sha256_bytes(_bytes(configuration))
    elsewhere = "d" * 64 if "configuration_recorded_elsewhere" in faults else configuration_sha256
    recorded = {"source": elsewhere, "study": elsewhere, **(recorded or {})}
    source_manifest = {"run_kind": artifacts.TUNED_MAIN_RUN, "run_id": SOURCE_RUN, **_inputs(recorded["source"])}
    if study_run is not None and "study_not_named" not in faults:
        source_manifest["study_run_id"] = study_run
    study_manifest = {"run_kind": artifacts.STUDY_RUN, "run_id": STUDY_RUN, **_inputs(recorded["study"])}
    if results is None:
        results = {"step": "3.6" if "results_of_another_step" in faults else "3.5", "tb1": TB1}
    paths = {
        "source": artifacts.run_directory(artifacts_root, refit_runs.SOURCE_STEPS[CONFIGURATION], SOURCE_RUN)
        / artifacts.MANIFEST_NAME,
        "study": artifacts.run_directory(artifacts_root, tuning.STEP, STUDY_RUN) / artifacts.MANIFEST_NAME,
        "results": root / RESULTS,
    }
    contents = {"source": source_manifest, "study": study_manifest, "results": results}
    kinds = {"source": pin_files.RUN_MANIFEST, "study": pin_files.RUN_MANIFEST, "results": pin_files.COMPARISON_RESULTS}
    runs = {"source": SOURCE_RUN, "study": STUDY_RUN, "results": "comparison-01"}
    kinds_given = {"source_unpinned": ("source", None), "study_manifest_of_another_kind": ("study", pin_files.SCORES)}
    pinned_as = {**{name: kind for fault, (name, kind) in kinds_given.items() if fault in faults}, **(pinned_as or {})}
    lines = []
    for name, path in paths.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(_bytes(contents[name]))
        if pinned_as.get(name, kinds[name]) is not None:
            lines.append((path.relative_to(root).as_posix(), pinned_as.get(name, kinds[name]), runs[name],
                          artifacts.file_sha256(path)))
    pin_file = tmp_path / "pin-file-1.txt"
    pin_file.write_bytes("".join(f"{sha}\t{kind}\t{run}\t{path}\n" for path, kind, run, sha in sorted(lines)).encode())
    protocol = tmp_path / "protocol.md"
    protocol.write_bytes(PROTOCOL.format(value="1e-12" if "tolerance_differs" in faults else "1e-15").encode("utf-8"))
    protocol_sha256 = artifacts.file_sha256(protocol)
    outcome = {"status": runner.APPROVED, "protocol_sha256": protocol_sha256, "params": PARAMS,
               "fold_n_best": [] if "no_fold_n_best" in faults else N_BEST}
    if "approval_blocked" in faults:
        outcome = {"status": runner.BLOCKED, "reasons": ["approval-blocked-by-the-check"]}
    directory = artifacts.run_directory(artifacts_root, refit_runs.STEP, RUN).absolute()
    if "run_directory_exists" in faults:
        directory.mkdir(parents=True)
    arguments = SimpleNamespace(
        run_id=RUN, model=MODEL, configuration=CONFIGURATION, accepted_cases=None, accepted_cases_sha256=None,
        acceptance=None, repository_root=root, split_file=root / runner.SPLIT_FILE_PATH,
        feature_table=root / runner.FEATURE_TABLE_PATH, pinned_split_file_sha256="1" * 64,
        pinned_feature_table_sha256="2" * 64, pinned_identifiers_sha256="3" * 64,
        pinned_identifiers_source_sha256="4" * 64, configuration_file=configuration_file,
        configuration_sha256=configuration_sha256, artifacts_root=artifacts_root, code_commit="5" * 40,
        protocol=protocol, protocol_sha256="f" * 64 if "protocol_digest_given_differs" in faults else protocol_sha256,
        approval_code="approval-row", pin_file_1=pin_file,
        pin_file_1_sha256="0" * 64 if "pin_file_digest" in faults else artifacts.file_sha256(pin_file),
        source_run_id=SOURCE_RUN, imbalance_results=RESULTS,
    )
    return SimpleNamespace(arguments=arguments, approval=_Approval(outcome), directory=directory, paths=paths,
                           source_manifest=source_manifest, study_manifest=study_manifest, configuration=configuration)


def _blocked_reasons(world):
    with pytest.raises(tuning.LaunchBlocked) as blocked:
        refit_runs.prepare_refit_launch(world.arguments, world.approval)
    return blocked.value.reasons


def test_launch_whose_inputs_all_check_returns_what_the_launch_needs(tmp_path):
    world = _world(tmp_path)
    prepared = refit_runs.prepare_refit_launch(world.arguments, world.approval)
    assert prepared["directory"] == world.directory and prepared["study_run_id"] == STUDY_RUN
    assert prepared["tolerance"] == runner.RERUN_TOLERANCE and prepared["predictors"] == world.configuration
    assert prepared["rounds"] == 130 and prepared["rounds_description"]["median"] == 130
    assert prepared["spec"]["params"] == PARAMS and prepared["spec"]["rounds"] == 130
    (request,) = world.approval.requests
    assert (request["model"], request["configuration"], request["run_id"], request["source_run_id"]) == (
        MODEL, CONFIGURATION, RUN, SOURCE_RUN)
    assert request["source_manifest"] == world.source_manifest and request["study_manifest"] == world.study_manifest
    assert request["source_directory"] == str(world.paths["source"].parent)
    assert request["study_directory"] == str(world.paths["study"].parent)
    assert request["tb1"] == TB1 and request["pin_file_1_sha256"] == world.arguments.pin_file_1_sha256
    assert request["runs_directory"] == str(world.directory.parent)


@pytest.mark.parametrize("position", range(len(FAULTS)))
def test_checks_run_in_order_and_the_approval_check_waits_for_all_inputs(tmp_path, position):
    world = _world(tmp_path, [name for name, _ in FAULTS[position:]])
    assert _blocked_reasons(world) == [FAULTS[position][1]]
    assert len(world.approval.requests) == (1 if position >= APPROVAL_POSITION else 0)


@pytest.mark.parametrize("name", ["source", "study", "results"])
@pytest.mark.parametrize("change, reason", [("changed", "pinned-file-differs"), ("removed", "pinned-file-missing")])
def test_input_that_differs_from_its_pin_or_is_missing_ends_the_launch(tmp_path, name, change, reason):
    world = _world(tmp_path)
    if change == "removed":
        world.paths[name].unlink()
    else:
        world.paths[name].write_bytes(b"{}\n")
    assert _blocked_reasons(world) == [reason]
    assert world.approval.requests == []


@pytest.mark.parametrize("name", ["source", "study", "results"])
@pytest.mark.parametrize("pinned_as, reason", [(None, "file-not-pinned"), (pin_files.SCORES, "pinned-kind-differs")])
def test_input_without_its_pin_line_or_pinned_as_another_kind_ends_the_launch(tmp_path, name, pinned_as, reason):
    world = _world(tmp_path, pinned_as={name: pinned_as})
    assert _blocked_reasons(world) == [reason]
    assert world.approval.requests == []


@pytest.mark.parametrize("study_run", [None, 7, SOURCE_RUN, "step34-study-1"])
def test_source_manifest_that_names_no_study_run_ends_the_launch(tmp_path, study_run):
    world = _world(tmp_path, study_run=study_run)
    assert _blocked_reasons(world) == ["source-manifest-names-no-study-run"]
    assert world.approval.requests == []


@pytest.mark.parametrize("results", [
    {"step": "3.6", "tb1": TB1}, {"step": 3.5, "tb1": TB1}, {"tb1": TB1}, {"step": "3.5"},
    {"step": "3.5", "tb1": ["OS"]}, ["3.5"],
])
def test_imbalance_results_of_another_step_or_form_end_the_launch(tmp_path, results):
    world = _world(tmp_path, results=results)
    assert _blocked_reasons(world) == ["imbalance-results-unreadable"]
    assert world.approval.requests == []


@pytest.mark.parametrize("recorded", [{"source": "d" * 64}, {"study": "d" * 64}, {"source": None}, {"study": None}])
def test_configuration_file_that_either_run_does_not_record_ends_the_launch(tmp_path, recorded):
    world = _world(tmp_path, recorded=recorded)
    assert _blocked_reasons(world) == ["configuration-differs-from-the-source-run"]
    assert world.approval.requests == []


def test_configuration_file_that_differs_from_the_digest_given_with_it_is_refused(tmp_path):
    world = _world(tmp_path)
    world.arguments.configuration_file.write_bytes(b"{}\n")
    with pytest.raises(runner.LaunchRefused, match="configuration file differs"):
        refit_runs.prepare_refit_launch(world.arguments, world.approval)
    assert world.approval.requests == []


@pytest.mark.parametrize("outcome, reasons", [
    ({"status": runner.BLOCKED, "reasons": ["first-reason", "second-reason"]}, ["first-reason", "second-reason"]),
    ({"status": runner.BLOCKED}, ["approval-check-failed"]),
    ({"status": "another-status"}, ["approval-check-failed"]),
])
def test_approval_check_that_does_not_approve_ends_the_launch_with_its_reasons(tmp_path, outcome, reasons):
    world = _world(tmp_path)
    world.approval.outcome = outcome
    assert _blocked_reasons(world) == reasons


@pytest.mark.parametrize("change", ["token", "argument", "file"])
def test_protocol_that_the_token_does_not_name_ends_the_launch(tmp_path, change):
    world = _world(tmp_path)
    if change == "token":
        world.approval.outcome = {**world.approval.outcome, "protocol_sha256": "e" * 64}
    elif change == "argument":
        world.arguments.protocol_sha256 = "f" * 64
    else:
        world.arguments.protocol.write_bytes(b"another protocol\n")
    assert _blocked_reasons(world) == ["protocol-differs-from-the-token"]


@pytest.mark.parametrize("change", [{"run_id": "step38-refit-lr-T-01"}, {"accepted_cases": Path("cases.json")}])
def test_run_naming_another_model_and_an_accepted_case_list_are_refused_before_any_input_is_read(tmp_path, change):
    world = _world(tmp_path)
    vars(world.arguments).update(change)
    with pytest.raises(runner.LaunchRefused):
        refit_runs.prepare_refit_launch(world.arguments, world.approval)
    assert world.approval.requests == []
