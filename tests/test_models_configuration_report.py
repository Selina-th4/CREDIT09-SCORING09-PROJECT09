"""The report forms of a configuration run and of a step summary, on synthetic run records: words, never values."""

import json

import pytest

from src.models import artifacts, comparisons, run_report, scorer

RUN_ID = "step35-os-01"
MODELS = ("xgboost", "lightgbm")
WEIGHT = 37 / 16
ROW_HASH = "ab" * 32
METRIC = 734567 / 1000000


def _records(model, fold):
    if model == "lightgbm" and fold == 0:
        return None
    return [
        {"mechanism": "oversampling", "fit": artifacts.INNER_FIT, "partition": artifacts.INNER_FIT_PART,
         "rows_identifiers_sha256": ROW_HASH},
        {"mechanism": "oversampling", "fit": artifacts.REFIT, "partition": artifacts.OUTER_FOLD_TRAIN,
         "rows_identifiers_sha256": ROW_HASH},
    ]


def _run(tmp_path, configuration="OS", scored=True, cw=False):
    runs = tmp_path / "runs"
    directory = runs / RUN_ID
    listed = {}
    for model in MODELS:
        (directory / model).mkdir(parents=True)
        oof = directory / artifacts.oof_predictions_path(model)
        oof.write_bytes(b"oof")
        listed[artifacts.oof_predictions_path(model)] = artifacts.file_sha256(oof)
        for fold in artifacts.FOLDS:
            relative = f"fold-{fold}/{model}/{artifacts.FOLD_RECORD_NAME}"
            content = {"fitted_steps": [{"identifiers_sha256": "cd" * 32}]}
            records = _records(model, fold)
            if cw:
                records = [{"mechanism": "class_weighting", "fit": artifacts.EVERY_FIT,
                            "partition": artifacts.OUTER_FOLD_TRAIN,
                            "class_weights": {"negative": 1.0, "positive": WEIGHT}}]
            if records is not None:
                content[artifacts.WEIGHTING_RECORDS_FIELD] = records
            path = directory / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(artifacts.canonical_json(content))
            listed[relative] = artifacts.file_sha256(path)
        if scored:
            scores = {"model": model, "per_fold": [{"fold": f, "roc_auc": METRIC} for f in artifacts.FOLDS],
                      "mean_roc_auc": METRIC, "dec060_status": scorer.NOT_TRIGGERED}
            (directory / model / artifacts.SCORES_NAME).write_bytes(artifacts.canonical_json(scores))
    manifest = {
        "run_kind": artifacts.CONFIGURATION_RUN, "run_id": RUN_ID, "configuration": configuration,
        "study_run_id": "step34-study-01", "models": list(MODELS), "halted": False,
        artifacts.MANIFEST_STATE: artifacts.MANIFEST_FINAL, "approval": {"approval_code": "OD-P3-160"},
        "rerun_comparison": scorer.WITHIN_TOLERANCE, artifacts.RUN_END_FIELD: artifacts.run_end_record(),
        "storage_violations": [], "fold_jobs": [], "artifacts": listed,
    }
    (directory / artifacts.MANIFEST_NAME).write_bytes(artifacts.canonical_json(manifest))
    return runs, directory, manifest


def _text(lines):
    return "\n".join(lines)


def test_report_gives_the_partition_of_each_record_and_no_weight_hash_or_count(tmp_path):
    _, directory, manifest = _run(tmp_path)
    text = _text(run_report.configuration_run_report(manifest, "0" * 64, directory))
    assert "model xgboost, fold 0: per-fold record present; inner fit: inner-fit part; refit: outer fold-train" in text
    assert "model lightgbm, fold 0: per-fold record present; no weights or sampling record" in text
    assert ROW_HASH not in text and str(WEIGHT) not in text


def test_report_gives_presence_of_each_file_and_scores_file(tmp_path):
    _, directory, manifest = _run(tmp_path, scored=False)
    (directory / "lightgbm" / artifacts.OOF_PREDICTIONS_NAME).unlink()
    text = _text(run_report.configuration_run_report(manifest, "0" * 64, directory))
    assert "- model xgboost: out-of-fold file present; not scored" in text
    assert "- model lightgbm: out-of-fold file absent; not scored" in text
    assert "- re-run outcome: WITHIN-TOLERANCE" in text


def test_report_gives_the_presence_of_each_per_fold_file_the_manifest_lists(tmp_path):
    _, directory, manifest = _run(tmp_path)
    relative = f"fold-1/xgboost/{artifacts.FITTED_MODEL_NAME}"
    (directory / relative).write_bytes(b"model")
    listed = {**manifest["artifacts"], relative: artifacts.file_sha256(directory / relative)}
    text = _text(run_report.configuration_run_report({**manifest, "artifacts": listed}, "0" * 64, directory))
    assert (f"- model xgboost, fold 1: {artifacts.FOLD_RECORD_NAME} present; "
            f"{artifacts.FITTED_PREPROCESSING_NAME} absent; {artifacts.FITTED_MODEL_NAME} present") in text
    assert artifacts.COLUMN_MAP_NAME not in text


def test_report_of_an_x_run_gives_the_presence_of_the_column_map_and_the_woe_tables(tmp_path):
    _, directory, manifest = _run(tmp_path, configuration="X")
    text = _text(run_report.configuration_run_report(manifest, "0" * 64, directory))
    assert (f"- model lightgbm, fold 2: {artifacts.FOLD_RECORD_NAME} present; {artifacts.FITTED_PREPROCESSING_NAME} "
            f"absent; {artifacts.FITTED_MODEL_NAME} absent; {artifacts.COLUMN_MAP_NAME} absent; "
            f"{artifacts.WOE_TABLE_NAME} absent; {artifacts.WOE_SELECTION_NAME} absent") in text


def test_report_names_the_marker_of_a_blocked_scoring_command(tmp_path):
    _, directory, manifest = _run(tmp_path, scored=False)
    text = _text(run_report.configuration_run_report(manifest, "0" * 64, directory))
    assert "- marker of a blocked scoring command: absent" in text
    (directory / artifacts.SCORER_BLOCKED_NAME).write_bytes(b"")
    text = _text(run_report.configuration_run_report(manifest, "0" * 64, directory))
    assert "- marker of a blocked scoring command: present" in text
    assert "- model xgboost: out-of-fold file present; not scored" in text
    assert "- storage check: empty" in text


def test_report_after_scoring_lists_a_file_of_a_model_outside_the_run(tmp_path):
    _, directory, manifest = _run(tmp_path)
    text = _text(run_report.configuration_run_report(manifest, "0" * 64, directory))
    assert "- storage check: empty" in text
    (directory / "lr").mkdir()
    (directory / artifacts.oof_predictions_path("lr")).write_bytes(b"oof")
    text = _text(run_report.configuration_run_report(manifest, "0" * 64, directory))
    assert "- storage check: paths listed" in text


def test_report_holds_no_metric_time_or_memory_value(tmp_path):
    runs, directory, manifest = _run(tmp_path, configuration="CW", cw=True)
    digest = artifacts.file_sha256(directory / artifacts.MANIFEST_NAME)
    output = tmp_path / "report.md"
    code = run_report.main(["configuration-run", "--runs-directory", str(runs), "--manifest-sha256", digest,
                            "--output", str(output)])
    assert code == 0
    text = output.read_text(encoding="utf-8")
    assert str(METRIC) not in text and str(WEIGHT) not in text and "seconds" not in text
    assert "every fit: outer fold-train" in text and "re-run outcome: not applicable" in text
    forbidden = run_report.configuration_forbidden_values(manifest, directory)
    assert str(WEIGHT) in forbidden and str(METRIC) in forbidden


def test_report_refused_when_a_forbidden_value_reaches_it(tmp_path):
    with pytest.raises(ValueError, match="published forms exclude"):
        run_report.write_report(tmp_path / "r.md", [f"weight {WEIGHT}"], {str(WEIGHT)})


def _results(step, readings):
    rows = comparisons.COMPARISONS[step][:len(readings)]
    items = []
    for (identifier, purpose, model, new, reference), word in zip(rows, readings):
        item = {"id": identifier, "purpose": purpose, "model": model, "new": new, "reference": reference}
        if word in (comparisons.HELD, comparisons.BLOCKED):
            items.append({**item, "status": word})
        else:
            items.append({**item, "status": comparisons.REPORTED, "reading": word, "deltas": [METRIC] * 5,
                          "mean_delta": METRIC, "sd_b": METRIC, "sd_a": METRIC})
    return {"step": step, "comparisons": items}


def test_step36_readings_come_from_the_association_set(tmp_path):
    lines = run_report.step_summary_report("3.6", [], [], _results("3.6", list(run_report.ASSOCIATION_WORDS)))
    assert "Readings state an association" in _text(lines)
    with pytest.raises(ValueError, match="association word"):
        run_report.step_summary_report("3.6", [], [], _results("3.6", [comparisons.IMPROVEMENT]))


def test_blocked_run_and_unreached_runs_listed_with_status(tmp_path):
    runs, directory, manifest = _run(tmp_path)
    halted = {**manifest, "halted": True}
    (directory / artifacts.MANIFEST_NAME).write_bytes(artifacts.canonical_json(halted))
    loaded = run_report.load_runs(runs)
    results = {**_results("3.5", [comparisons.HELD]), "tb1": {"xgboost": comparisons.HELD, "lr": comparisons.KEEP_T}}
    text = _text(run_report.step_summary_report("3.5", [RUN_ID, "step35-cw-01"], loaded, results))
    assert f"- run {RUN_ID}: configuration OS; status BLOCKED" in text
    assert f"- run step35-cw-01: {run_report.NOT_REACHED}" in text
    assert "- model xgboost: TB1 HELD; R-B outcome HELD" in text
    assert "- model lr: TB1 keep T; R-B outcome baseline T kept" in text


def test_step_summary_holds_no_comparison_value(tmp_path):
    runs, _, _ = _run(tmp_path)
    results_path = tmp_path / "comparisons.json"
    results_path.write_bytes(artifacts.canonical_json(_results("3.5", [comparisons.NO_DIFFERENCE])))
    output = tmp_path / "summary.md"
    code = run_report.main(["step-summary", "--runs-directory", str(runs), "--output", str(output), "--step", "3.5",
                            "--expected-run-id", RUN_ID, "--comparison-results", str(results_path)])
    assert code == 0
    text = output.read_text(encoding="utf-8")
    assert str(METRIC) not in text and "no difference shown" in text
    assert json.loads(results_path.read_bytes())["comparisons"][0]["mean_delta"] == METRIC
