"""The storage checks of a configuration run and of a comparison directory, and the fold-job specification of the
jobs that write per-fold records, on synthetic inputs."""

import hashlib
import json
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from src.models import artifacts, configuration_runs, fold_procedure, runner, tuning
from src.models.pipeline_woe import WoePreprocessor

PREDICTORS = {"numeric_predictors": ["AMT_X"], "string_predictors": [], "eligible_predictors": ["AMT_X"],
              "excluded_sources": []}
CONFIGURATIONS = {name: dict(PREDICTORS) for name in ("T", "X", "CW", "D", "U")}


def _configuration_run(tmp_path, fold_artifacts=False):
    directory = tmp_path / "step35-cw-01"
    (directory / artifacts.WORK_DIRECTORY_NAME).mkdir(parents=True)
    (directory / artifacts.MANIFEST_NAME).write_bytes(b"{}\n")
    for model in ("lr", "rf"):
        (directory / model).mkdir()
        (directory / artifacts.oof_predictions_path(model)).write_bytes(b"oof")
        for fold in artifacts.FOLDS:
            fold_directory = directory / f"fold-{fold}" / model
            fold_directory.mkdir(parents=True)
            for name in artifacts.FOLD_RECORD_NAMES:
                (fold_directory / name).write_bytes(b"record")
            if fold_artifacts:
                (fold_directory / artifacts.COLUMN_MAP_NAME).write_bytes(b"map")
    return directory


def test_configuration_storage_check_is_empty_for_the_allowed_files(tmp_path):
    assert artifacts.configuration_run_storage_violations(_configuration_run(tmp_path)) == []


def test_configuration_storage_check_reports_an_extra_file(tmp_path):
    directory = _configuration_run(tmp_path)
    (directory / "lr" / "extra.parquet").write_bytes(b"extra")
    assert artifacts.configuration_run_storage_violations(directory) == ["lr/extra.parquet"]


def test_configuration_storage_check_after_scoring_allows_scores_and_marker(tmp_path):
    directory = _configuration_run(tmp_path)
    (directory / "lr" / artifacts.SCORES_NAME).write_bytes(b"{}\n")
    (directory / artifacts.SCORER_BLOCKED_NAME).write_bytes(b"")
    assert sorted(artifacts.configuration_run_storage_violations(directory)) == sorted(
        [artifacts.SCORER_BLOCKED_NAME, f"lr/{artifacts.SCORES_NAME}"]
    )
    assert artifacts.configuration_run_storage_violations(directory, after_scoring=True) == []


def test_a1_in_a_cw_run_is_an_extra_file(tmp_path):
    directory = _configuration_run(tmp_path, fold_artifacts=True)
    violations = artifacts.configuration_run_storage_violations(directory)
    assert violations and all(path.endswith(artifacts.COLUMN_MAP_NAME) for path in violations)
    assert artifacts.configuration_run_storage_violations(directory, fold_artifacts=True) == []


def test_configuration_storage_check_reports_a_file_of_a_model_outside_the_run(tmp_path):
    directory = _configuration_run(tmp_path)
    assert artifacts.configuration_run_storage_violations(directory, models=("lr", "rf")) == []
    violations = artifacts.configuration_run_storage_violations(directory, models=runner.BOOSTERS)
    assert "lr" in violations and artifacts.oof_predictions_path("lr") in violations
    assert configuration_runs.storage_violations_of("OS")(directory) == violations


def test_comparison_storage_check_reports_an_extra_file(tmp_path):
    directory = tmp_path / "comparisons-01"
    directory.mkdir()
    (directory / artifacts.COMPARISON_RESULTS_NAME).write_bytes(b"{}\n")
    (directory / artifacts.COMPARISON_BLOCKED_NAME).write_bytes(b"")
    assert artifacts.comparison_storage_violations(directory) == []
    (directory / "scores.json").write_bytes(b"{}\n")
    (directory / "nested").mkdir()
    assert artifacts.comparison_storage_violations(directory) == ["nested", "scores.json"]


def _job(job_kind, configuration, model="lr", fold=0):
    return {"job_kind": job_kind, "model": model, "configuration": configuration, "fold": fold}


@pytest.mark.parametrize("configuration", ["T", "X"])
def test_t_and_x_fold_job_specification_unchanged(tmp_path, configuration):
    spec = runner.fold_job_spec(
        _job("configuration", configuration), CONFIGURATIONS, tmp_path, True, returns_margins=True,
        writes_fold_records=True, allow_plan_rows=True,
    )
    assert spec == {
        "job_kind": "configuration",
        "context": "configuration",
        "model": "lr",
        "configuration": configuration,
        "fold": 0,
        "params": {},
        "baseline": False,
        "weighting": None,
        "n_max": fold_procedure.N_MAX,
        **{field: list(PREDICTORS[field]) for field in runner.CONFIGURATION_FIELDS},
        "fold_artifact_directory": str(artifacts.fold_job_directory(tmp_path, 0, "lr")),
        "accepted_cases": [],
        "returns_margins": True,
        "writes_fold_records": True,
    }
    without_records = runner.fold_job_spec(_job("configuration", configuration), CONFIGURATIONS, tmp_path, True)
    assert without_records["fold_artifact_directory"] == spec["fold_artifact_directory"]
    assert "writes_fold_records" not in without_records and "writes_fold_artifacts" not in without_records


@pytest.mark.parametrize("job, fold_artifacts", [
    (_job("trial", "D"), True),
    (_job("configuration", "D"), True),
    (_job("u", "U"), False),
])
def test_trial_and_u_jobs_still_refused_per_fold_records(tmp_path, job, fold_artifacts):
    with pytest.raises(ValueError, match="per-fold records are written only for a configuration job"):
        runner.fold_job_spec(job, CONFIGURATIONS, tmp_path, fold_artifacts, writes_fold_records=True)


STUDY_RUN = "step34-study-01"
RUN_ID = "step35-os-01"
ROW = "OD-P3-159"
ROWS = 50
PARAMS = {"xgboost": {"max_depth": 3}, "lightgbm": {"num_leaves": 15}}


def _study_run(artifacts_root, held=(), differing=(), configuration_sha256=None):
    """Write a synthetic study run; its manifest records, as the SHA-256 of its configuration file, that of the file
    that ``_arguments`` writes unless another is given."""
    if configuration_sha256 is None:
        configuration_sha256 = artifacts.sha256_bytes(artifacts.canonical_json(PREDICTORS))
    directory = artifacts.run_directory(artifacts_root, tuning.STEP, STUDY_RUN)
    listed = {}
    for model in artifacts.MODELS:
        (directory / model).mkdir(parents=True)
        oof_sha256 = hashlib.sha256(model.encode("utf-8")).hexdigest()
        record = {"model": model, "trial_number": 0, "params": PARAMS.get(model, {}), "oof_sha256": oof_sha256,
                  "t_status": tuning.HELD_T if model in held else tuning.FINAL}
        payload = artifacts.canonical_json(record)
        (directory / model / artifacts.T_RECORD_NAME).write_bytes(payload)
        listed[f"{model}/{artifacts.T_RECORD_NAME}"] = "0" * 64 if model in differing else artifacts.sha256_bytes(payload)
        listed[artifacts.trial_oof_path(model, 0)] = oof_sha256
    manifest = {"run_kind": artifacts.STUDY_RUN, "run_id": STUDY_RUN, artifacts.MANIFEST_STATE: artifacts.MANIFEST_FINAL,
                "halted": False, "launch_status": tuning.COMPLETED_LAUNCH, "artifacts": listed,
                "inputs": {"configuration_sha256": configuration_sha256}}
    (directory / artifacts.MANIFEST_NAME).write_bytes(artifacts.canonical_json(manifest))
    return directory


def _arguments(tmp_path, *, configuration="OS", run_id=RUN_ID, acceptance=True, lists=PREDICTORS, **changes):
    root = tmp_path / "repository"
    root.mkdir(exist_ok=True)
    predictors = tmp_path / "configuration-os.json"
    predictors.write_bytes(artifacts.canonical_json(lists))
    cases = tmp_path / "accepted-cases.json"
    cases.write_bytes(artifacts.canonical_json(
        [{"model": "lr", "fold": 4, "predictor": "AMT_X", "case": "all_one", "row": ROW}]
    ))
    arguments = {
        "repository_root": root, "split_file": root / runner.SPLIT_FILE_PATH,
        "feature_table": root / runner.FEATURE_TABLE_PATH, "pinned_split_file_sha256": "a" * 64,
        "pinned_feature_table_sha256": "b" * 64, "pinned_identifiers_sha256": "c" * 64,
        "pinned_identifiers_source_sha256": "d" * 64, "configuration_file": predictors,
        "configuration_sha256": artifacts.file_sha256(predictors), "artifacts_root": tmp_path / "artifacts",
        "run_id": run_id, "code_commit": "e" * 40, "protocol_version": 10, "protocol_sha256": "f" * 64,
        "accepted_cases": cases, "accepted_cases_sha256": artifacts.file_sha256(cases),
        "acceptance": [("1" * 40, ROW)] if acceptance else None, "approval_code": "OD-P3-160",
        "configuration": configuration, "study_run_id": STUDY_RUN,
    }
    arguments.update(changes)
    return SimpleNamespace(**arguments)


def _approved(calls):
    def check(*arguments):
        calls.append(arguments)
        return {"status": runner.APPROVED, "approval_code": "OD-P3-160"}

    return check


def test_plan_row_form_accepted_by_the_configuration_launcher(tmp_path):
    arguments = _arguments(tmp_path)
    _study_run(arguments.artifacts_root)
    calls = []
    prepared = configuration_runs.prepare_configuration_launch(arguments, approval_check=_approved(calls))
    assert prepared.models == list(runner.BOOSTERS)
    assert [case["row"] for case in prepared.accepted] == [ROW]
    assert len(calls) == 1 and calls[0][-1] == list(runner.BOOSTERS)


def test_launch_without_the_acceptance_commit_refused(tmp_path):
    arguments = _arguments(tmp_path, acceptance=False)
    _study_run(arguments.artifacts_root)
    with pytest.raises(runner.LaunchRefused, match="commit of the row"):
        configuration_runs.prepare_configuration_launch(arguments, approval_check=_approved([]))


def test_configuration_launch_refused_when_the_predictor_list_sha256_differs_from_the_command(tmp_path):
    arguments = _arguments(tmp_path, configuration_sha256="9" * 64)
    _study_run(arguments.artifacts_root)
    with pytest.raises(runner.LaunchRefused, match="configuration file differs"):
        configuration_runs.prepare_configuration_launch(arguments, approval_check=_approved([]))


def test_configuration_launch_refused_when_the_accepted_case_list_sha256_differs_from_the_command(tmp_path):
    arguments = _arguments(tmp_path, accepted_cases_sha256="9" * 64)
    _study_run(arguments.artifacts_root)
    with pytest.raises(runner.LaunchRefused, match="accepted-case list differs"):
        configuration_runs.prepare_configuration_launch(arguments, approval_check=_approved([]))


def test_configuration_launch_blocked_when_its_run_directory_exists(tmp_path):
    arguments = _arguments(tmp_path)
    _study_run(arguments.artifacts_root)
    artifacts.run_directory(arguments.artifacts_root, "step-3-5", RUN_ID).mkdir(parents=True)
    calls = []
    with pytest.raises(tuning.LaunchBlocked) as blocked:
        configuration_runs.prepare_configuration_launch(arguments, approval_check=_approved(calls))
    assert blocked.value.reasons == ["run-directory-exists"] and not calls


def test_configuration_launch_blocked_when_a_matrix_model_has_no_final_t(tmp_path):
    arguments = _arguments(tmp_path)
    _study_run(arguments.artifacts_root, held=("lightgbm",))
    calls = []
    with pytest.raises(tuning.LaunchBlocked) as blocked:
        configuration_runs.prepare_configuration_launch(arguments, approval_check=_approved(calls))
    assert blocked.value.reasons == ["matrix-model-without-final-t"] and not calls


def test_configuration_launch_blocked_when_a_t_record_differs_from_its_manifest(tmp_path):
    arguments = _arguments(tmp_path)
    _study_run(arguments.artifacts_root, differing=("xgboost",))
    with pytest.raises(tuning.LaunchBlocked) as blocked:
        configuration_runs.prepare_configuration_launch(arguments, approval_check=_approved([]))
    assert blocked.value.reasons == ["t-record-differs-from-the-study-manifest"]


def test_weighted_launch_refused_when_its_file_is_not_the_configuration_of_the_study_run(tmp_path):
    arguments = _arguments(tmp_path)
    _study_run(arguments.artifacts_root, configuration_sha256="9" * 64)
    calls = []
    with pytest.raises(runner.LaunchRefused, match="not the configuration of its study run"):
        configuration_runs.prepare_configuration_launch(arguments, approval_check=_approved(calls))
    assert not calls


def test_ablation_launch_refused_when_its_file_is_the_configuration_of_the_study_run(tmp_path):
    arguments = _arguments(tmp_path, configuration="A", run_id="step36-a-01")
    _study_run(arguments.artifacts_root)
    calls = []
    with pytest.raises(runner.LaunchRefused, match="is the configuration of its study run"):
        configuration_runs.prepare_configuration_launch(arguments, approval_check=_approved(calls))
    assert not calls


def test_x_launch_refused_when_its_file_names_an_ext_source_predictor(tmp_path):
    lists = {**PREDICTORS, "numeric_predictors": ["AMT_X", "EXT_SOURCE_1"],
             "eligible_predictors": ["AMT_X", "EXT_SOURCE_1"]}
    arguments = _arguments(tmp_path, configuration="X", run_id="step36-x-01", lists=lists)
    _study_run(arguments.artifacts_root)
    with pytest.raises(runner.LaunchRefused, match="names an EXT_SOURCE predictor"):
        configuration_runs.prepare_configuration_launch(arguments, approval_check=_approved([]))


def test_x_launch_on_lists_other_than_the_study_configuration_passes_the_file_check(tmp_path):
    lists = {**PREDICTORS, "numeric_predictors": ["AMT_Y"], "eligible_predictors": ["AMT_Y"]}
    arguments = _arguments(tmp_path, configuration="X", run_id="step36-x-01", lists=lists)
    _study_run(arguments.artifacts_root)
    calls = []
    prepared = configuration_runs.prepare_configuration_launch(arguments, approval_check=_approved(calls))
    assert prepared.models == list(artifacts.MODELS) and len(calls) == 1


def test_resampling_refused_outside_the_boosters(tmp_path):
    assert configuration_runs.MATRIX["OS"] == configuration_runs.MATRIX["US"] == runner.BOOSTERS
    configurations = {"OS": dict(PREDICTORS)}
    with pytest.raises(ValueError, match="boosters only"):
        runner.fold_job_spec(configuration_runs.fold_job("OS", "lr", 0, {}), configurations, tmp_path, True)


@pytest.mark.parametrize("configuration", ["X", "A", "B", "C"])
def test_no_weighting_for_x_a_b_and_c(configuration):
    assert "weighting" not in configuration_runs.fold_job(configuration, "lr", 0, {})
    assert configuration_runs.MATRIX[configuration] == artifacts.MODELS


def test_configuration_jobs_write_per_fold_records_without_a1_a2_except_x(tmp_path):
    configurations = {name: dict(PREDICTORS) for name in ("CW", "X")}
    cw = runner.fold_job_spec(configuration_runs.fold_job("CW", "lr", 0, {}), configurations, tmp_path, True,
                              writes_fold_records=True)
    x = runner.fold_job_spec(configuration_runs.fold_job("X", "lr", 0, {}), configurations, tmp_path, True,
                             writes_fold_records=True)
    assert cw["weighting"] == fold_procedure.CLASS_WEIGHTING and cw["writes_fold_artifacts"] is False
    assert "writes_fold_artifacts" not in x and x["fold_artifact_directory"] is not None


def _fold_data():
    folds = np.arange(ROWS) % 5
    return {fold: runner.FoldData(train=pd.DataFrame(), valid=pd.DataFrame(),
                                  valid_positions=np.flatnonzero(folds == fold).astype(np.int64))
            for fold in artifacts.FOLDS}


def _context(tmp_path, configuration="OS"):
    directory = tmp_path / "run"
    (directory / artifacts.WORK_DIRECTORY_NAME).mkdir(parents=True)
    started = {artifacts.MANIFEST_STATE: artifacts.MANIFEST_STARTED, "run_kind": artifacts.CONFIGURATION_RUN,
               "run_id": RUN_ID, "configuration": configuration, "study_run_id": STUDY_RUN,
               "approval": {"approval_code": "OD-P3-160"}}
    artifacts.write_run_manifest(directory, started)
    context = tuning.RunContext(run_directory=directory, configurations={configuration: dict(PREDICTORS)},
                                fold_data=_fold_data(), labels=np.arange(ROWS) % 2, accepted_cases=[])
    return context, started


def _fake_fold_jobs(monkeypatch, rerun=None, failing=None):
    """Replace the child fold-job by a synthetic one; ``rerun`` changes the second LightGBM fold-0 vector."""
    specs, seen = [], set()

    def run(spec, fold_data, **_):
        specs.append(spec)
        key = (spec["model"], spec["fold"])
        positions = fold_data.valid_positions
        values = np.linspace(1, 2, positions.size) / 3
        if key in seen and rerun is not None:
            values = rerun(values)
        seen.add(key)
        if failing == key or values is None:
            entry = {"status": runner.BLOCKED, "reasons": ["synthetic-stop"], "prediction": None}
            return runner.FoldJobOutcome(status=runner.BLOCKED, entry=entry, values=None)
        entry = {"status": runner.COMPLETED, "reasons": [], "prediction": runner.prediction_hash(positions, values)}
        return runner.FoldJobOutcome(status=runner.COMPLETED, entry=entry, values=values)

    monkeypatch.setattr(runner, "run_fold_job", run)
    return specs


def _final(context):
    return json.loads((context.run_directory / artifacts.MANIFEST_NAME).read_bytes())


def test_configuration_run_takes_the_t_parameters_of_the_study_run(tmp_path, monkeypatch):
    specs = _fake_fold_jobs(monkeypatch)
    context, started = _context(tmp_path)
    configuration_runs.finish_run("OS", list(runner.BOOSTERS), {m: {"params": PARAMS[m]} for m in PARAMS}, context, started)
    assert all(spec["params"] == PARAMS[spec["model"]] for spec in specs)
    assert all(spec["weighting"] == fold_procedure.OVERSAMPLING for spec in specs)


def test_os_and_us_rerun_within_tolerance_recorded(tmp_path, monkeypatch):
    _fake_fold_jobs(monkeypatch)
    context, started = _context(tmp_path)
    records = {m: {"params": PARAMS[m]} for m in PARAMS}
    assert configuration_runs.finish_run("OS", list(runner.BOOSTERS), records, context, started) == 0
    final = _final(context)
    assert final["rerun_comparison"] == configuration_runs.WITHIN_TOLERANCE
    assert final[artifacts.RUN_END_FIELD] == artifacts.run_end_record()
    assert set(final["artifacts"]) >= {artifacts.oof_predictions_path(m) for m in runner.BOOSTERS}


def test_rerun_beyond_tolerance_blocks_the_run_and_no_later_fold_job_starts(tmp_path, monkeypatch):
    specs = _fake_fold_jobs(monkeypatch, rerun=lambda values: values[::-1].copy())
    context, started = _context(tmp_path)
    records = {m: {"params": PARAMS[m]} for m in PARAMS}
    assert configuration_runs.finish_run("OS", list(runner.BOOSTERS), records, context, started) == 2
    final = _final(context)
    assert final["rerun_comparison"] == artifacts.COMPARISON_BLOCKED
    assert artifacts.RUN_END_FIELD not in final
    assert not [spec for spec in specs if spec["model"] == configuration_runs.RERUN_MODEL and spec["fold"] > 0]


def test_rerun_with_a_missing_vector_blocks(tmp_path, monkeypatch):
    _fake_fold_jobs(monkeypatch, rerun=lambda values: None)
    context, started = _context(tmp_path, "US")
    records = {m: {"params": PARAMS[m]} for m in PARAMS}
    assert configuration_runs.finish_run("US", list(runner.BOOSTERS), records, context, started) == 2
    assert _final(context)["rerun_reasons"] == ["vector-missing"]


def _held(values):
    positions = np.arange(values.size, dtype=np.int64)
    entry = {"status": runner.COMPLETED, "reasons": [], "prediction": runner.prediction_hash(positions, values)}
    return runner.FoldJobOutcome(status=runner.COMPLETED, entry=entry, values=values)


def test_rerun_comparison_holds_to_the_registered_tolerance():
    reference = np.array([1 / 4, 1 / 2, 3 / 4, 1 / 8])
    positions = np.arange(reference.size, dtype=np.int64)
    nearest, farther = reference.copy(), reference.copy()
    nearest[1] = np.nextafter(reference[1], 1.0)
    farther[1] = reference[1] + 1e-12
    within = configuration_runs.compare_rerun(positions, _held(reference), _held(nearest))
    beyond = configuration_runs.compare_rerun(positions, _held(reference), _held(farther))
    assert within == (configuration_runs.WITHIN_TOLERANCE, [])
    assert beyond == (artifacts.COMPARISON_BLOCKED, ["difference-beyond-the-tolerance"])


def test_rerun_writes_no_per_fold_record(tmp_path, monkeypatch):
    specs = _fake_fold_jobs(monkeypatch)
    context, started = _context(tmp_path)
    configuration_runs.finish_run("OS", list(runner.BOOSTERS), {m: {"params": PARAMS[m]} for m in PARAMS}, context,
                                  started)
    reruns = [spec for spec in specs if spec["model"] == configuration_runs.RERUN_MODEL
              and spec["fold"] == configuration_runs.RERUN_FOLD and not spec.get("writes_fold_records")]
    assert len(reruns) == 1 and reruns[0]["fold_artifact_directory"] is None


def test_blocked_launch_exits_two_so_the_chain_ends(tmp_path, monkeypatch, capsys):
    _fake_fold_jobs(monkeypatch, failing=("xgboost", 2))
    context, started = _context(tmp_path)
    records = {m: {"params": PARAMS[m]} for m in PARAMS}
    assert configuration_runs.finish_run("OS", list(runner.BOOSTERS), records, context, started) == 2
    assert "BLOCKED" in capsys.readouterr().out


def test_run_end_record_is_the_last_write_and_absent_after_a_stop(tmp_path, monkeypatch):
    _fake_fold_jobs(monkeypatch, failing=("lightgbm", 3))
    context, started = _context(tmp_path)
    records = {m: {"params": PARAMS[m]} for m in PARAMS}
    configuration_runs.finish_run("OS", list(runner.BOOSTERS), records, context, started)
    final = _final(context)
    assert final["halted"] is True and artifacts.RUN_END_FIELD not in final
    assert artifacts.oof_predictions_path("lightgbm") not in final["artifacts"]


def test_configuration_manifest_records_token_configuration_and_study_run(tmp_path, monkeypatch):
    monkeypatch.setattr(runner, "library_versions", lambda: {"python": "synthetic"})
    arguments = _arguments(tmp_path)
    _study_run(arguments.artifacts_root)
    prepared = configuration_runs.prepare_configuration_launch(arguments, approval_check=_approved([]))
    development = pd.DataFrame({"SK_ID_CURR": np.arange(ROWS), "TARGET": np.arange(ROWS) % 2,
                                "AMT_X": np.arange(ROWS, dtype=np.float64)})
    load = runner.DevelopmentLoad(status=runner.LOADED, reasons=[], development=development,
                                  folds=np.arange(ROWS) % 5, checks={})
    context, started = configuration_runs.start_configuration_run(arguments, prepared, load)
    manifest = json.loads((context.run_directory / artifacts.MANIFEST_NAME).read_bytes())
    assert manifest["approval"]["approval_code"] == "OD-P3-160"
    assert (manifest["configuration"], manifest["study_run_id"]) == ("OS", STUDY_RUN)
    assert manifest["models"] == list(runner.BOOSTERS)
    assert manifest[artifacts.MANIFEST_STATE] == artifacts.MANIFEST_STARTED


def test_woe_k_above_the_eligible_count_selects_every_eligible_predictor():
    rng = np.random.default_rng(3)
    frame = pd.DataFrame({"AMT_X": rng.normal(size=200), "AMT_Y": rng.normal(size=200)})
    labels = (np.arange(200) % 4 == 0).astype(np.int64)
    woe = WoePreprocessor(numeric_predictors=["AMT_X", "AMT_Y"], eligible_predictors=["AMT_X", "AMT_Y"], top_k=50)
    woe.fit(frame, labels)
    assert woe.selected_ == ["AMT_X", "AMT_Y"]
