"""Synthetic tests of the report tool and of the timing record: published forms only, selection by run kind and
SHA-256, and the source rule of the record that joins the two stages of the timing run."""

import hashlib
import json
import re
import sys
from pathlib import Path

import pytest

# Import src from the tree that holds this file, ahead of anything else on sys.path.
TREE_ROOT = Path(__file__).resolve().parents[1]
if sys.path[:1] != [str(TREE_ROOT)]:
    sys.path.insert(0, str(TREE_ROOT))

from src.models import artifacts, comparisons, pin_files, run_report, runner, scorer  # noqa: E402
from src.models import pipeline_common as common  # noqa: E402

PHYSICAL = 16 * 2**30
# Distinctive absolute values: none of them may reach a report or the timing record.
U_SECONDS = 30.4987
PILOT_SECONDS = 61.2537
STARTUP_SECONDS = 2.718281
PREPROCESSING_SECONDS = 12.3456
PEAK_BYTES = 9876543210
ROW_COUNT = 98765
ROUNDS = 321
PINNED = hashlib.sha256(b"synthetic pinned identifiers").hexdigest()
AUC = 0.8123456
ABSOLUTE_TEXTS = [str(U_SECONDS), str(PILOT_SECONDS), str(STARTUP_SECONDS), str(PREPROCESSING_SECONDS),
                  str(PEAK_BYTES), str(ROW_COUNT), str(AUC)]
COMMIT = "c" * 40


def _digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _entry(job_kind, model, fold):
    booster = model in runner.BOOSTERS
    child = {
        "stages": {"preprocessing_fit": PREPROCESSING_SECONDS, "preprocessing_transform": 0.5,
                   "booster_fit" if booster else "main_fit": 20.25, "predict": 0.75, "output_write": 0.0},
        "peak_memory_bytes": PEAK_BYTES,
        "n_run": ROUNDS if booster else None,
        "n_best": ROUNDS - 100 if booster else None,
        "n_max_reached_without_stop": False,
        "estimator_fit_calls": 2 if booster else 1,
        "clipped_predictor_classes": None,
        "blocking_cases": None,
    }
    if model == "lr":
        child["clipped_predictor_classes"] = {name: common.CONTINUOUS for name in common.CLIPPED_PREDICTORS}
        child["clipped_predictor_classes"]["BUR_DAYS_CREDIT_UPDATE_MEAN"] = common.ALL_ZERO
        child["blocking_cases"] = [{"predictor": "FLAG_CONSTANT", "case": common.ALL_ONE, "accepted_row": "OD33-7"}]
    hashed_kind = "u" if job_kind == "u_rerun" else job_kind
    return {
        "job": {"job_kind": job_kind, "model": model, "configuration": "U", "fold": fold},
        "status": "completed",
        "reasons": [],
        "timed_out": False,
        "startup_seconds": STARTUP_SECONDS,
        "total_seconds": PILOT_SECONDS if job_kind == "pilot" else U_SECONDS,
        "peak_memory_bytes_seen_by_parent": PEAK_BYTES,
        "child": child,
        "prediction": {"status": "hashed", "prediction_sha256": _digest(f"{hashed_kind}-{model}-{fold}"),
                       "row_count": ROW_COUNT, "key_sha256": _digest(f"keys-{fold}")},
    }


def _stage(stage, **changes):
    jobs = runner.timing_jobs(stage)
    inputs = {"stage": stage, "pinned_identifiers_sha256": PINNED, "acceptances": []}
    if stage == 2:
        # A stage-2 manifest names the stage-1 manifest it follows.
        inputs["stage_1_manifest_sha256"] = _sha(_stage(1))
    manifest = {
        "schema_version": "1",
        "run_id": f"step33-timing-0{stage}",
        "run_kind": "timing",
        "inputs": inputs,
        "accepted_cases": [],
        "fold_jobs": [_entry(job["job_kind"], job["model"], job["fold"]) for job in jobs],
        "u_rerun_comparisons": [
            {"model": model, "comparison": "EQUAL", "largest_absolute_difference": None} for model in artifacts.MODELS
        ] if stage == 1 else [],
        "rerun_tolerance": 1e-15,
        "halted": False,
        "storage_violations": [],
    }
    manifest.update(changes)
    return manifest


def _write_run(runs, name, manifest):
    directory = runs / name
    directory.mkdir(parents=True)
    data = artifacts.canonical_json(manifest)
    (directory / artifacts.MANIFEST_NAME).write_bytes(data)
    return directory, hashlib.sha256(data).hexdigest()


def _text_without_hashes(path):
    return re.sub(r"[0-9a-f]{64}", "", path.read_text(encoding="utf-8"))


def _assert_published_forms_only(path, manifests):
    text = path.read_text(encoding="utf-8")
    scrubbed = _text_without_hashes(path)
    for value in ABSOLUTE_TEXTS:
        assert value not in scrubbed, value
    for value in run_report.forbidden_values(manifests):
        assert value not in text
    assert PINNED not in text and "auc" not in text.lower().replace("no auc", "")


@pytest.mark.parametrize(
    "seconds, fold_job, band",
    [
        (59.9, True, "below 1 minute"),
        (60.0, True, "1 to below 2 minutes"),
        (3839.9, False, "32 to below 64 minutes"),
        (7199.9, True, "64 minutes to below two hours"),
        (7200.0, True, "timeout reached"),
        (7200.0, False, "2 to below 4 hours"),
        (64 * 3600 - 1, False, "32 to below 64 hours"),
        (64 * 3600, False, "64 hours or more"),
        (None, False, "not measured"),
    ],
)
def test_time_bands_follow_the_published_edges(seconds, fold_job, band):
    assert run_report.time_band(seconds, fold_job) == band


def test_memory_bands_ratios_and_trial_counts_follow_their_forms():
    assert run_report.memory_band(PHYSICAL * 0.2, PHYSICAL) == "below a quarter of physical memory"
    assert run_report.memory_band(PHYSICAL * 0.25, PHYSICAL) == "a quarter to below a half of physical memory"
    assert run_report.memory_band(PHYSICAL * 0.74, PHYSICAL) == "a half to below three quarters of physical memory"
    assert run_report.memory_band(PHYSICAL * 0.75, PHYSICAL) == "three quarters of physical memory or more"
    assert [run_report.ratio_words(a, b) for a, b in ((3.4, 1), (1, 4), (37, 2), (1, 0))] == ["3", "0.2", "20", "not defined"]
    assert run_report.proposed_trials(PILOT_SECONDS, STARTUP_SECONDS, STARTUP_SECONDS) == 11
    assert run_report.proposed_trials(U_SECONDS, STARTUP_SECONDS, STARTUP_SECONDS) == 20
    assert run_report.proposed_trials(1000.0, STARTUP_SECONDS, STARTUP_SECONDS) == 0


def test_gate_report_gives_bands_and_words_and_no_absolute_value(tmp_path, capsys):
    runs = tmp_path / "runs"
    manifest = _stage(1)
    # The directory name says U scoring run; the tool goes by the run kind and the SHA-256 alone.
    _, digest = _write_run(runs, "step33-uscoring-09", manifest)
    output = tmp_path / "records" / "gate-report.md"
    output.parent.mkdir()
    assert run_report.main(["gate", "--runs-directory", str(runs), "--manifest-sha256", digest, "--output", str(output),
                            "--physical-memory-bytes", str(PHYSICAL)]) == 0
    assert capsys.readouterr().out == "REPORT WRITTEN: gate-report.md\n"
    text = output.read_text(encoding="utf-8")
    assert f"source manifest SHA-256 (stage 1): {digest}" in text
    assert "u job, model lr, fold 0: status completed; stop reasons none; total below 1 minute" in text
    assert "pilot job, model xgboost, fold 0: status completed; stop reasons none; total 1 to below 2 minutes" in text
    assert "a half to below three quarters of physical memory as the child reports it" in text
    assert f"rounds run {ROUNDS}; best rounds {ROUNDS - 100}" in text
    assert "- lightgbm: EQUAL" in text
    assert "BUR_DAYS_CREDIT_UPDATE_MEAN is classified all zero, not continuous" in text
    assert "model lr, fold 0, predictor FLAG_CONSTANT, case two, all one: accepted by OD33-7" in text
    # Five models, four folds, one U job and one pilot job each: about half an hour.
    assert "## Stage-2 projection\n\n- 16 to below 32 minutes\n" in text
    _assert_published_forms_only(output, [manifest])


def test_report_after_stage_two_and_budget_proposal(tmp_path):
    runs = tmp_path / "runs"
    first, second = _stage(1), _stage(2)
    _, first_digest = _write_run(runs, "step33-timing-01", first)
    _, second_digest = _write_run(runs, "step33-timing-02", second)
    records = tmp_path / "records"
    records.mkdir()
    common_arguments = ["--runs-directory", str(runs), "--stage-1-manifest-sha256", first_digest,
                        "--stage-2-manifest-sha256", second_digest, "--physical-memory-bytes", str(PHYSICAL)]
    assert run_report.main(["stage-2", *common_arguments, "--output", str(records / "stage-2.md")]) == 0
    text = (records / "stage-2.md").read_text(encoding="utf-8")
    assert "- stage 1: 8 to below 16 minutes" in text and "- stage 2: 16 to below 32 minutes" in text
    assert "- stage 2 against stage 1: 3" in text
    assert "- u job, model lr: 1" in text and "- pilot job, model rf: 1" in text
    _assert_published_forms_only(records / "stage-2.md", [first, second])
    assert run_report.main(["budget", *common_arguments, "--output", str(records / "budget.md")]) == 0
    text = (records / "budget.md").read_text(encoding="utf-8")
    assert "- window W_m: 60 minutes for each model (preliminary limit); trial cap 20" in text
    assert "- proposed trial count n_m: 11 (below the cap of 20, reported)" in text
    assert "- trial count with the U-job median, below 1 minute: 20" in text
    assert "- assumption o_t,m: the median start-up time of the U jobs of the model, below 1 minute" in text
    _assert_published_forms_only(records / "budget.md", [first, second])


def _u_scoring_manifest():
    entries = []
    for fold in artifacts.FOLDS:
        for model in artifacts.MODELS:
            entry = _entry("u_scoring", model, fold)
            entries.append(entry)
    comparison = artifacts.compare_u_hashes(
        {"fold_jobs": [{**entry, "job": {**entry["job"], "job_kind": "u"}} for entry in entries]},
        {"fold_jobs": entries}, False,
    )
    return {"run_id": "step33-uscoring-01", "run_kind": "u-scoring", "inputs": {"pinned_identifiers_sha256": PINNED},
            "approval": {"approval_code": "OD-P3-902"}, "fold_jobs": entries, "halted": False,
            "storage_violations": [], "u_hash_comparison": comparison}


def test_u_scoring_report_gives_outcomes_and_scoring_status_and_no_metric(tmp_path):
    runs = tmp_path / "runs"
    manifest = _u_scoring_manifest()
    directory, digest = _write_run(runs, "step33-uscoring-01", manifest)
    (directory / "lr").mkdir()
    (directory / "lr" / scorer.SCORES_NAME).write_text(
        json.dumps({"mean_roc_auc": AUC, "per_fold": [{"roc_auc": AUC}], "dec060_status": "not-flagged"}), encoding="utf-8"
    )
    output = tmp_path / "u-scoring.md"
    assert run_report.main(["u-scoring", "--runs-directory", str(runs), "--manifest-sha256", digest,
                            "--output", str(output)]) == 0
    text = output.read_text(encoding="utf-8")
    assert "## Hash comparison with the timing run: EQUAL" in text
    assert "- lr/fold-3: EQUAL" in text
    assert "- model lr: scored; dec060_status not-flagged" in text and "- model rf: not scored" in text
    assert "- approval code: OD-P3-902" in text
    _assert_published_forms_only(output, [manifest])


def test_report_selects_runs_by_kind_and_hash_and_is_never_replaced(tmp_path, capsys):
    runs = tmp_path / "runs"
    _, digest = _write_run(runs, "step33-uscoring-01", _stage(1))
    output = tmp_path / "report.md"
    assert run_report.main(["u-scoring", "--runs-directory", str(runs), "--manifest-sha256", digest,
                            "--output", str(output)]) == 2
    assert capsys.readouterr().out == "REFUSED: ValueError\n" and not output.exists()
    arguments = ["gate", "--runs-directory", str(runs), "--manifest-sha256", digest, "--output", str(output),
                 "--physical-memory-bytes", str(PHYSICAL)]
    assert run_report.main(arguments) == 0
    capsys.readouterr()
    assert run_report.main(arguments) == 2
    assert capsys.readouterr().out == "REFUSED: FileExistsError\n"
    inside = runs / "gate-report.md"
    assert run_report.main([*arguments[:-4], "--output", str(inside), "--physical-memory-bytes", str(PHYSICAL)]) == 2
    assert not inside.exists()


def test_report_refuses_a_text_that_holds_a_forbidden_value(tmp_path):
    with pytest.raises(ValueError):
        run_report.write_report(tmp_path / "report.md", ["a line", f"pinned {PINNED}"], {PINNED})
    assert not (tmp_path / "report.md").exists()


def _sha(manifest):
    return hashlib.sha256(artifacts.canonical_json(manifest)).hexdigest()


RECORD_FIELDS = {"job", "source_manifest_sha256", "status", "total_seconds", "child", "prediction"}


def test_complete_timing_record_is_accepted_by_the_scorer_and_holds_only_what_it_reads():
    first, second = _stage(1), _stage(2)
    record = runner.build_timing_record(first, _sha(first), second, _sha(second))
    assert record["run_kind"] == "timing_record" and set(record) == {"run_kind", "fold_jobs"}
    assert scorer.timing_evidence_complete(record)
    entries = record["fold_jobs"]
    assert len(entries) == 45
    kinds = sorted((entry["job"]["job_kind"], entry["job"]["fold"]) for entry in entries)
    assert kinds.count(("u", 0)) == 5 and not [kind for kind in kinds if kind in {("pilot", 0), ("u_rerun", 0)}]
    for entry in entries:
        assert set(entry) <= RECORD_FIELDS and set(entry["job"]) == {"job_kind", "model", "fold"}
        stage_one = entry["job"]["fold"] == 0
        assert entry["source_manifest_sha256"] == (_sha(first) if stage_one else _sha(second))
        assert ("prediction" in entry) == (entry["job"]["job_kind"] == "u")
        assert ("total_seconds" in entry) == (not stage_one)
        if "child" in entry:
            assert entry["child"] == {"stages": {"preprocessing_fit": PREPROCESSING_SECONDS}}
        if "prediction" in entry:
            assert set(entry["prediction"]) == {"status", "prediction_sha256", "row_count", "key_sha256"}


@pytest.mark.parametrize(
    "stage, change",
    [
        (2, {"halted": True}),
        (2, {"storage_violations": ["predictions.parquet"]}),
        (1, {"storage_violations": ["work/left-behind.tmp"]}),
        (2, {"run_kind": "u-scoring"}),
        (1, {"inputs": {"stage": 2, "acceptances": []}}),
        (2, {"accepted_cases": [{"model": "lr", "fold": 1, "predictor": "FLAG_CONSTANT", "case": "all_one",
                                 "row": "OD33-7"}]}),
    ],
)
def test_timing_record_refuses_a_manifest_that_breaks_its_source_rule(stage, change):
    manifests = {1: _stage(1), 2: _stage(2)}
    manifests[stage] = _stage(stage, **change)
    with pytest.raises(ValueError):
        runner.build_timing_record(manifests[1], _sha(manifests[1]), manifests[2], _sha(manifests[2]))


def test_timing_record_refuses_a_job_given_twice_and_a_missing_job():
    first, second = _stage(1), _stage(2)
    doubled = {**second, "fold_jobs": [*second["fold_jobs"], second["fold_jobs"][0]]}
    with pytest.raises(ValueError):
        runner.build_timing_record(first, _sha(first), doubled, _sha(doubled))
    missing = {**second, "fold_jobs": second["fold_jobs"][1:]}
    with pytest.raises(ValueError):
        runner.build_timing_record(first, _sha(first), missing, _sha(missing))
    with pytest.raises(ValueError):
        runner.build_timing_record(first, _sha(first), first, _sha(first))


def test_relaunched_stage_enters_the_record_only_with_the_commit_of_its_acceptance_row():
    case = {"model": "lr", "fold": 2, "predictor": "FLAG_CONSTANT", "case": "all_one", "row": "OD33-7"}
    first = _stage(1)
    second = _stage(2, accepted_cases=[case], inputs={"stage": 2, "pinned_identifiers_sha256": PINNED,
                                                      "acceptances": [{"commit": COMMIT, "row": "OD33-7"}],
                                                      "stage_1_manifest_sha256": _sha(first)})
    with pytest.raises(ValueError):
        runner.build_timing_record(first, _sha(first), second, _sha(second))
    with pytest.raises(ValueError):
        runner.build_timing_record(first, _sha(first), second, _sha(second), [{"commit": "d" * 40, "row": "OD33-7"}])
    record = runner.build_timing_record(first, _sha(first), second, _sha(second), [{"commit": COMMIT, "row": "OD33-7"}])
    assert scorer.timing_evidence_complete(record)


def _record_arguments(tmp_path, first_path, first_digest, second_path, *extra):
    return ["timing-record", "--stage-1-manifest", str(first_path), "--stage-1-manifest-sha256", first_digest,
            "--stage-2-manifest", str(second_path), "--artifacts-root", str(tmp_path / "artifacts"),
            "--record-id", "step33-record-01", *extra]


def test_timing_record_command_writes_only_the_record_file_without_the_pinned_value(tmp_path, capsys):
    runs = tmp_path / "artifacts" / "phase3" / "step-3-3"
    first_directory, first_digest = _write_run(runs, "step33-timing-01", _stage(1))
    second_directory, _ = _write_run(runs, "step33-timing-02", _stage(2))
    arguments = _record_arguments(tmp_path, first_directory / artifacts.MANIFEST_NAME, first_digest,
                                  second_directory / artifacts.MANIFEST_NAME)
    assert runner.main(arguments) == 0
    output = capsys.readouterr().out
    directory = runs / "step33-record-01"
    assert [path.name for path in directory.iterdir()] == [artifacts.MANIFEST_NAME]
    data = (directory / artifacts.MANIFEST_NAME).read_bytes()
    assert output == f"TIMING RECORD: written; SHA-256 {hashlib.sha256(data).hexdigest()}\n"
    assert PINNED.encode("ascii") not in data and b"inputs" not in data
    assert scorer.timing_evidence_complete(json.loads(data))
    assert runner.main(arguments) == 2
    assert capsys.readouterr().out.startswith("ERROR: ")


def test_timing_record_command_refuses_a_stage_one_manifest_other_than_the_one_the_gate_names(tmp_path, capsys):
    runs = tmp_path / "artifacts" / "phase3" / "step-3-3"
    first_directory, _ = _write_run(runs, "step33-timing-01", _stage(1))
    second_directory, _ = _write_run(runs, "step33-timing-02", _stage(2))
    arguments = _record_arguments(tmp_path, first_directory / artifacts.MANIFEST_NAME, "0" * 64,
                                  second_directory / artifacts.MANIFEST_NAME)
    assert runner.main(arguments) == 2
    assert capsys.readouterr().out == "REFUSED: the stage-1 manifest differs from the one the gate decision names\n"
    assert not (runs / "step33-record-01").exists()


def test_timing_record_refuses_a_stage_two_manifest_that_names_another_stage_one_manifest():
    first, second = _stage(1), _stage(2)
    second["inputs"]["stage_1_manifest_sha256"] = "0" * 64
    with pytest.raises(ValueError):
        runner.build_timing_record(first, _sha(first), second, _sha(second))


@pytest.mark.parametrize(
    "field",
    ["code_commit", "protocol_sha256", "configuration_sha256", "split_file_pin_sha256", "feature_table_pin_sha256",
     "pinned_identifiers_source_file_sha256"],
)
def test_timing_record_refuses_stages_that_differ_in_a_shared_input(field):
    def stage(number, value, first=None):
        manifest = _stage(number)
        target = manifest if field in runner.SHARED_STAGE_FIELDS else manifest["inputs"]
        target[field] = value
        if first is not None:
            manifest["inputs"]["stage_1_manifest_sha256"] = _sha(first)
        return manifest

    first = stage(1, "a" * 64)
    other = stage(2, "b" * 64, first)
    with pytest.raises(ValueError):
        runner.build_timing_record(first, _sha(first), other, _sha(other))
    same = stage(2, "a" * 64, first)
    assert runner.build_timing_record(first, _sha(first), same, _sha(same))["run_kind"] == "timing_record"


def test_gate_stage_two_and_u_scoring_reports_print_the_identifier_and_split_file_checks(tmp_path):
    checks = {"identifier_check": "equal", "split_file_check": "equal"}
    runs = tmp_path / "runs"
    _, first_digest = _write_run(runs, "step33-timing-01", _stage(1, development_checks=checks))
    _, second_digest = _write_run(runs, "step33-timing-02", _stage(2, development_checks=checks))
    _, scoring_digest = _write_run(runs, "step33-uscoring-01", {**_u_scoring_manifest(), "development_checks": checks})
    selections = {
        "gate": ["--manifest-sha256", first_digest],
        "stage-2": ["--stage-1-manifest-sha256", first_digest, "--stage-2-manifest-sha256", second_digest],
        "u-scoring": ["--manifest-sha256", scoring_digest],
    }
    for report, selection in selections.items():
        output = tmp_path / f"{report}.md"
        assert run_report.main([report, "--runs-directory", str(runs), *selection, "--output", str(output),
                                "--physical-memory-bytes", str(PHYSICAL)]) == 0
        assert "- identifier check: equal\n- split-file check: equal\n" in output.read_text(encoding="utf-8")


def test_gate_report_prints_the_four_check_lines_of_the_loaded_rows(tmp_path):
    checks = {"split_file_check": "equal", "identifier_check": "equal", "feature_table_check": "equal",
              "feature_identifiers_check": "equal"}
    runs = tmp_path / "runs"
    _, digest = _write_run(runs, "step33-timing-01", _stage(1, development_checks=checks))
    output = tmp_path / "gate.md"
    assert run_report.main(["gate", "--runs-directory", str(runs), "--manifest-sha256", digest, "--output", str(output),
                            "--physical-memory-bytes", str(PHYSICAL)]) == 0
    lines = ("- identifier check: equal\n- split-file check: equal\n- feature-table check: equal\n"
             "- feature-identifier check: equal\n")
    assert lines in output.read_text(encoding="utf-8")


def test_clipped_predictor_outside_the_configuration_is_named_as_such():
    manifest = _stage(1)
    lr_entries = [entry for entry in manifest["fold_jobs"] if entry["job"]["model"] == "lr"]
    for entry in lr_entries:
        entry["child"]["clipped_predictor_classes"] = {}
    lines = run_report.clipped_predictor_lines(manifest)
    assert len(lines) == len(lr_entries) * len(common.CLIPPED_PREDICTORS)
    assert "- u job, model lr, fold 0: BUR_DAYS_CREDIT_UPDATE_MAX not in the configuration" in lines
    for entry in lr_entries:
        entry["child"]["clipped_predictor_classes"] = {name: common.CONTINUOUS for name in common.CLIPPED_PREDICTORS}
    assert run_report.clipped_predictor_lines(manifest) == ["- none"]


def test_budget_proposal_estimates_the_fold_jobs_outside_the_studies(tmp_path):
    runs = tmp_path / "runs"
    first, second = _stage(1), _stage(2)
    _, first_digest = _write_run(runs, "step33-timing-01", first)
    _, second_digest = _write_run(runs, "step33-timing-02", second)
    output = tmp_path / "budget.md"
    assert run_report.main(["budget", "--runs-directory", str(runs), "--stage-1-manifest-sha256", first_digest,
                            "--stage-2-manifest-sha256", second_digest, "--output", str(output)]) == 0
    text = output.read_text(encoding="utf-8")
    assert text.count("- fold-jobs outside the studies: 35, five for each of U, T, CW, X, A, B, C\n") == 3
    assert text.count("- fold-jobs outside the studies: 45, five for each of U, T, CW, X, A, B, C, OS, US\n") == 2
    # 35 fold-jobs, or 5 × 8.55 for a booster, of the pilot-job maximum and of the U-job median.
    estimate = ("- their estimate with the pilot-job maximum: 32 to below 64 minutes; with the U-job median: 16 to "
                "below 32 minutes\n")
    assert text.count(estimate) == len(artifacts.MODELS)
    assert run_report.outside_study_seconds("lr", 1.0) == 35.0
    assert run_report.outside_study_seconds("xgboost", 1.0) == pytest.approx(5 * (7 + 1.15 + 0.40))
    _assert_published_forms_only(output, [first, second])


def _analysis_sides():
    """Return a distinct synthetic fold ROC-AUC for every model of every configuration of the analysis step."""
    sides = {}
    for position, configuration in enumerate(comparisons.CONFIGURATION_STEPS):
        for index, model in enumerate(comparisons.configuration_models(configuration)):
            values = [AUC + 0.0013 * (index + position) + 0.0007 * fold for fold in artifacts.FOLDS]
            sides[(configuration, model)] = (values, scorer.NOT_TRIGGERED)
    return sides


def _analysis_setup(tmp_path, sides=None):
    """Write synthetic comparison results of the analysis step under a repository root and a pin file 2 naming them."""
    repository = tmp_path / "repository"
    results = comparisons.run_analysis(sides or _analysis_sides())
    results["protocol"] = {"version": "11", "sha256": _digest("synthetic protocol")}
    relative = f"artifacts/phase3/step-3-7/comparisons-01/{artifacts.COMPARISON_RESULTS_NAME}"
    path = repository / relative
    path.parent.mkdir(parents=True)
    path.write_bytes(artifacts.canonical_json(results))
    pin_file = tmp_path / "pins" / "pin-file-2.txt"
    pin_file.parent.mkdir()
    line = f"{artifacts.file_sha256(path)}\t{pin_files.COMPARISON_RESULTS}\tcomparisons-01\t{relative}\n"
    pin_file.write_bytes(line.encode("utf-8"))
    runs = tmp_path / "runs"
    runs.mkdir()
    return repository, relative, pin_file, runs, results


def _analysis_arguments(repository, relative, pin_file, runs, output, pin_sha256=None):
    return [run_report.ANALYSIS_REPORT, "--runs-directory", str(runs), "--output", str(output),
            "--repository-root", str(repository), "--pin-file-2", str(pin_file),
            "--pin-file-2-sha256", pin_sha256 or artifacts.file_sha256(pin_file), "--comparison-results", relative]


def test_analysis_report_holds_words_ranks_and_counts_only(tmp_path, capsys):
    sides = _analysis_sides()
    sides[("CW", "rf")] = (sides[("CW", "rf")][0], scorer.TRIGGERED)
    sides[(comparisons.UNTUNED, "lr")] = (sides[(comparisons.UNTUNED, "lr")][0], comparisons.STATUS_NOT_RECORDED)
    repository, relative, pin_file, runs, results = _analysis_setup(tmp_path, sides)
    output = tmp_path / "analysis.md"
    assert run_report.main(_analysis_arguments(repository, relative, pin_file, runs, output)) == 0
    assert capsys.readouterr().out == "REPORT WRITTEN: analysis.md\n"
    text = output.read_text(encoding="utf-8")
    lines = text.splitlines()
    assert "- CMP-02 (TUNE), model lr, T against U: BLOCKED" in lines
    assert f"- not ranked: model rf, status {scorer.TRIGGERED}" in lines
    assert "- not ranked: model lr, status BLOCKED, reason status-not-recorded" in lines
    assert any(line.startswith("- beside the order: CMP-35, model lr: ") for line in lines)
    body = "\n".join(line for line in lines[1:] if not line.startswith("- protocol version "))
    for words in (scorer.TRIGGERED, scorer.NOT_TRIGGERED):
        body = body.replace(words, "")
    numbers = re.findall(r"\d+(?:\.\d+)?", re.sub(r"CMP-\d{2}", "", body))
    assert numbers and all("." not in number and int(number) <= len(artifacts.MODELS) for number in numbers)
    assert not [value for value in run_report.comparison_values(results) if value in text]


def test_analysis_report_lists_the_ranked_models_in_rank_order(tmp_path):
    repository, relative, pin_file, runs, results = _analysis_setup(tmp_path)
    output = tmp_path / "analysis.md"
    assert run_report.main(_analysis_arguments(repository, relative, pin_file, runs, output)) == 0
    lines = output.read_text(encoding="utf-8").splitlines()
    start = lines.index(f"### Configuration {comparisons.REFERENCE}")
    ranked = [line for line in lines[start:start + 8] if line.startswith("- rank ")]
    expected = [item["model"] for item in next(entry for entry in results["rankings"]
                                               if entry["configuration"] == comparisons.REFERENCE)["ranked"]]
    assert [line.split("model ")[1].split(";")[0] for line in ranked] == expected
    assert f"- models ranked: {len(artifacts.MODELS)} of {len(artifacts.MODELS)}" in lines


def test_analysis_report_refuses_a_pin_file_with_another_digest(tmp_path, capsys):
    repository, relative, pin_file, runs, _ = _analysis_setup(tmp_path)
    output = tmp_path / "analysis.md"
    assert run_report.main(_analysis_arguments(repository, relative, pin_file, runs, output, "0" * 64)) == 2
    assert capsys.readouterr().out == "REFUSED: PinFileRefused\n"
    assert not output.exists()


def test_analysis_report_refuses_results_that_differ_from_their_pin(tmp_path, capsys):
    repository, relative, pin_file, runs, _ = _analysis_setup(tmp_path)
    (repository / relative).write_bytes(artifacts.canonical_json({"step": comparisons.ANALYSIS_STEP}))
    output = tmp_path / "analysis.md"
    assert run_report.main(_analysis_arguments(repository, relative, pin_file, runs, output)) == 2
    assert capsys.readouterr().out == "REFUSED: PinFileRefused\n"
    assert not output.exists()


def test_step_summary_refuses_the_analysis_step(tmp_path, capsys):
    runs = tmp_path / "runs"
    runs.mkdir()
    output = tmp_path / "summary.md"
    arguments = ["step-summary", "--runs-directory", str(runs), "--output", str(output),
                 "--step", comparisons.ANALYSIS_STEP, "--expected-run-id", "step36-x-01"]
    assert run_report.main(arguments) == 2
    assert capsys.readouterr().out == "REFUSED: ValueError\n"


def test_analysis_report_refuses_results_of_another_step():
    with pytest.raises(ValueError):
        run_report.analysis_report({"step": "3.5", "comparisons": []})


SPEARMAN = 0.8123987


def _rank_stability_setup(tmp_path):
    """Write a synthetic rank stability output under a repository root and a pin file 2 naming it."""
    repository = tmp_path / "repository"
    pairs = [{"folds": [a, b], "status": "reported", "spearman": SPEARMAN - 0.001 * (a + b)}
             for a in artifacts.FOLDS for b in artifacts.FOLDS if a < b]
    pairs[0] = {"folds": [0, 1], "status": "UNDEFINED", "reason": "fold-ranks-all-equal"}
    analyses = [{"run": "T", "run_id": "step34-tmain-01", "model": model, "dec060_status": scorer.NOT_TRIGGERED,
                 "status": "reported", "pairs": pairs} for model in artifacts.MODELS]
    analyses[1] = {**analyses[1], "status": "NOT AVAILABLE", "reason": "required-file-missing"}
    del analyses[1]["pairs"]
    analyses.append({"run": "X", "run_id": "step36-x-01", "model": "rf", "dec060_status": scorer.TRIGGERED,
                     "status": "not analysed"})
    output = {"analyses": analyses, "protocol": {"version": "11", "sha256": _digest("synthetic protocol")}}
    relative = f"artifacts/phase3/step-3-7/ud58-01/{artifacts.UD58_OUTPUT_NAME}"
    path = repository / relative
    path.parent.mkdir(parents=True)
    path.write_bytes(artifacts.canonical_json(output))
    pin_file = tmp_path / "pins" / "pin-file-2.txt"
    pin_file.parent.mkdir()
    pin_file.write_bytes(f"{artifacts.file_sha256(path)}\t{pin_files.UD58_OUTPUT}\tud58-01\t{relative}\n".encode())
    runs = tmp_path / "runs"
    runs.mkdir()
    return repository, relative, pin_file, runs


def _rank_stability_arguments(repository, relative, pin_file, runs, output, pin_sha256=None):
    return [run_report.RANK_STABILITY_REPORT, "--runs-directory", str(runs), "--output", str(output),
            "--repository-root", str(repository), "--pin-file-2", str(pin_file),
            "--pin-file-2-sha256", pin_sha256 or artifacts.file_sha256(pin_file), "--rank-stability-output", relative]


def test_rank_stability_report_holds_statuses_and_counts_only(tmp_path, capsys):
    repository, relative, pin_file, runs = _rank_stability_setup(tmp_path)
    output = tmp_path / "rank-stability.md"
    assert run_report.main(_rank_stability_arguments(repository, relative, pin_file, runs, output)) == 0
    assert capsys.readouterr().out == "REPORT WRITTEN: rank-stability.md\n"
    text = output.read_text(encoding="utf-8")
    lines = text.splitlines()
    assert "- run T, model lr_woe: reported; pairs of folds with a defined coefficient 9 of 10" in lines
    assert "- run T, model lr: NOT AVAILABLE, reason required-file-missing" in lines
    assert f"- run X, model rf: not analysed, result status {scorer.TRIGGERED}" in lines
    body = "\n".join(line for line in lines if not line.startswith("- protocol version "))
    for words in (scorer.TRIGGERED, scorer.NOT_TRIGGERED):
        body = body.replace(words, "")
    numbers = re.findall(r"\d+(?:\.\d+)?", body)
    assert numbers and all("." not in number and int(number) <= 10 for number in numbers)
    assert str(SPEARMAN)[:5] not in text


def test_rank_stability_report_refuses_a_pin_file_with_another_digest(tmp_path, capsys):
    repository, relative, pin_file, runs = _rank_stability_setup(tmp_path)
    output = tmp_path / "rank-stability.md"
    assert run_report.main(_rank_stability_arguments(repository, relative, pin_file, runs, output, "0" * 64)) == 2
    assert capsys.readouterr().out == "REFUSED: PinFileRefused\n"
    assert not output.exists()


def test_rank_stability_report_refuses_an_output_pinned_as_comparison_results(tmp_path, capsys):
    repository, relative, pin_file, runs = _rank_stability_setup(tmp_path)
    pin_file.write_bytes(pin_file.read_bytes().replace(pin_files.UD58_OUTPUT.encode(),
                                                       pin_files.COMPARISON_RESULTS.encode()))
    output = tmp_path / "rank-stability.md"
    assert run_report.main(_rank_stability_arguments(repository, relative, pin_file, runs, output)) == 2
    assert capsys.readouterr().out == "REFUSED: PinFileRefused\n"
