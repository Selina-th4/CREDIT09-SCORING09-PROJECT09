import hashlib
import json
import pickle
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import pytest
from sklearn.ensemble import RandomForestClassifier

from src.models import artifacts, comparisons, opening, platt_calibration, scorer, selection_rule
from src.models import development_evaluation as de
from src.models import evaluation_metrics as em
from src.paths import PROJECT_ROOT
from src.pipeline import splits

ROOT = Path(__file__).resolve().parents[1]
N_ROWS = 1000
N_TREES = 25


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def _stat(path):
    # Metadata only: the real sealed files are never opened by these tests.
    if not path.exists():
        return None
    s = path.stat()
    return s.st_size, s.st_mtime_ns, s.st_ino


@pytest.fixture(autouse=True)
def real_seal_untouched():
    paths = [PROJECT_ROOT / rel for rel in splits.artifact_paths()]
    before = [_stat(p) for p in paths]
    yield
    assert [_stat(p) for p in paths] == before


@pytest.fixture(autouse=True)
def sealed_reader_refuses(monkeypatch):
    def refuse(*arguments, **keywords):
        raise AssertionError("the sealed split was opened")

    monkeypatch.setattr(splits, "open_sealed_feature_table", refuse)


def _git(root, *arguments):
    env = {**scorer.git_environment(), "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
           "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid"}
    subprocess.run(["git", "-C", str(root), *arguments], env=env, check=True, capture_output=True)


def _repository(tmp_path):
    root = tmp_path / "repo"
    protocol = root / de.PROTOCOL_PATH
    protocol.parent.mkdir(parents=True)
    protocol.write_text("# Protocol\n", encoding="utf-8")
    _git(root, "init", "-q")
    _git(root, "add", de.PROTOCOL_PATH)
    _git(root, "commit", "-q", "-m", "protocol")
    return root


def _sigmoid(z):
    return 1.0 / (1.0 + np.exp(-z))


def _rows(seed=0):
    rng = np.random.default_rng(seed)
    latent = rng.normal(size=N_ROWS)
    labels = (rng.random(N_ROWS) < _sigmoid(1.2 * latent - 1.5)).astype(np.int64)
    folds = np.arange(N_ROWS) % 5
    return rng, latent, labels, folds


def _write_oof(path, folds, labels, probabilities, margins=None):
    return artifacts.write_oof_predictions(path, folds, np.arange(N_ROWS), labels, probabilities, margins)


def _workspace(tmp_path, flip=None):
    rng, latent, labels, folds = _rows()
    directory = tmp_path / "inputs"
    directory.mkdir()
    inputs = {"oof": {}, "rf_refits": {}}
    for number, entry in enumerate(de.ENTRIES):
        path = directory / f"{entry}.parquet"
        if entry in de.RF_ENTRIES:
            probability = np.clip(_sigmoid(latent - 1.0) + rng.normal(scale=0.05, size=N_ROWS), 0.0, 1.0)
            probability[:3] = (0.0, 1.0, 0.0)
            digest = _write_oof(path, folds, labels, probability)
            refit = directory / f"{entry}-refit.pickle"
            refit.write_bytes(pickle.dumps({"preprocessing": {"kind": "synthetic"},
                                            "estimator": RandomForestClassifier(n_estimators=N_TREES)}, protocol=5))
            inputs["rf_refits"][entry] = {"path": str(refit), "sha256": artifacts.file_sha256(refit)}
        else:
            sign = -1.0 if entry == flip else 1.0
            margin = sign * (1.0 + 0.1 * number) * latent + rng.normal(scale=0.3, size=N_ROWS) - 1.0
            digest = _write_oof(path, folds, labels, _sigmoid(margin), margin)
        inputs["oof"][entry] = {"path": str(path), "sha256": digest}
    inputs_path = directory / "inputs.json"
    inputs_path.write_text(json.dumps(inputs), encoding="utf-8")
    return {"root": _repository(tmp_path), "inputs": inputs_path, "artifacts": tmp_path / "artifacts",
            "values": inputs, "labels": labels, "folds": folds}


def _calibrated(space):
    return de.run_calibration(space["root"], space["inputs"], space["artifacts"], "step43-calibration-01")


def _calibration_manifest(space):
    return space["artifacts"] / "phase4" / "step-4-3" / "step43-calibration-01" / artifacts.MANIFEST_NAME


def _evaluated(space):
    calibration = _calibrated(space)
    return calibration, de.run_evaluation(space["root"], _calibration_manifest(space), calibration["manifest_sha256"],
                                          space["artifacts"], "step43-evaluation-01")


def _frame(tmp_path, space, entry):
    item = space["values"]["oof"][entry]
    return de.read_entry_oof(item["path"], item["sha256"])


def test_an_oof_file_with_other_bytes_is_refused_before_it_is_parsed(tmp_path, monkeypatch):
    space = _workspace(tmp_path)
    item = space["values"]["oof"]["lr-T"]

    def no_parse(*arguments, **keywords):
        raise AssertionError("parsed")

    monkeypatch.setattr(de.pq, "read_table", no_parse)
    with pytest.raises(de.RunRefused) as refused:
        de.read_entry_oof(item["path"], "0" * 64)
    assert refused.value.reasons == ["oof-differs"]


def test_a_column_outside_the_oof_schema_is_refused(tmp_path):
    path = tmp_path / "extra.parquet"
    pq.write_table(pa.table({"fold": [0], "row_position": [0], "label": [1], "output_kind": ["probability_only"],
                             "margin": [None], "probability": [0.5], "SK_ID_CURR": [7]}), path)
    with pytest.raises(de.RunRefused) as refused:
        de.read_entry_oof(path, artifacts.file_sha256(path))
    assert refused.value.reasons == ["oof-columns-differ"]


def test_the_entries_must_share_their_rows_folds_and_labels(tmp_path):
    space = _workspace(tmp_path)
    frames = {entry: _frame(tmp_path, space, entry) for entry in ("lr-T", "rf-T")}
    de.check_shared_rows(frames)
    changed = frames["rf-T"].copy()
    changed.loc[0, "label"] = 1 - changed.loc[0, "label"]
    with pytest.raises(de.RunRefused) as refused:
        de.check_shared_rows({"lr-T": frames["lr-T"], "rf-T": changed})
    assert refused.value.reasons == ["oof-folds-or-labels-differ"]
    with pytest.raises(de.RunRefused) as refused:
        de.check_shared_rows({"lr-T": frames["lr-T"].iloc[1:]})
    assert refused.value.reasons == ["oof-rows-not-covered-once"]


def test_each_fold_is_calibrated_on_the_four_other_folds_only(tmp_path):
    space = _workspace(tmp_path)
    frame = _frame(tmp_path, space, "lr-T")
    result = de.calibrate_entry(frame)
    scores, labels, folds = frame["margin"].to_numpy(), frame["label"].to_numpy(), frame["fold"].to_numpy()
    for fold in artifacts.FOLDS:
        held = folds == fold
        fit = platt_calibration.fit_platt(scores[~held], labels[~held])
        assert np.allclose(result["calibrated"][held], platt_calibration.apply_platt(fit, scores[held]))


def test_the_final_calibrator_is_fitted_on_every_pooled_row(tmp_path):
    space = _workspace(tmp_path)
    frame = _frame(tmp_path, space, "xgboost-T")
    final = de.calibrate_entry(frame)["final"]
    expected = platt_calibration.fit_platt(frame["margin"].to_numpy(), frame["label"].to_numpy())
    assert (final.a, final.b) == pytest.approx((expected.a, expected.b))


def test_the_calibrator_record_is_read_back_by_the_opening(tmp_path):
    fit = platt_calibration.PlattFit(a=1.25, b=-0.5, converged=True)
    data = json.dumps(de.calibrator_record("rf-T", fit, 0.02)).encode("utf-8")
    path = tmp_path / "calibrator.json"
    path.write_bytes(data)
    loaded, eps_rf = opening.load_calibrator(path, _sha(data))
    assert (loaded.a, loaded.b, loaded.converged, eps_rf) == (1.25, -0.5, True, 0.02)


def test_the_forest_bound_comes_from_the_tree_count_of_the_refit(tmp_path):
    space = _workspace(tmp_path)
    item = space["values"]["rf_refits"]["rf-CW"]
    assert de.rf_epsilon_from_refit(item["path"], item["sha256"]) == 1.0 / (2.0 * N_TREES)
    outcome = _calibrated(space)
    assert outcome["manifest"]["entries"]["rf-T"]["eps_rf"] == 1.0 / (2.0 * N_TREES)
    assert outcome["manifest"]["entries"]["lr-T"]["eps_rf"] is None
    with pytest.raises(SystemExit):
        de.main(["calibration-run", "--repository-root", "r", "--artifacts-root", "a", "--run-id", "step43-calibration-01",
                 "--inputs-file", "i", "--eps-rf", "0.1"])


def test_a_negative_platt_slope_makes_the_entry_not_selectable(tmp_path):
    space = _workspace(tmp_path, flip="lr-T")
    reasons = de.calibrate_entry(_frame(tmp_path, space, "lr-T"))["reasons"]
    assert platt_calibration.SLOPE_NOT_POSITIVE in reasons


def test_the_cut_off_is_set_once_on_the_pooled_probabilities_and_used_in_every_fold(tmp_path):
    rng, _, labels, folds = _rows()
    p = rng.random(N_ROWS)
    order = np.arange(N_ROWS)
    rate = float(labels.mean())
    result = de.evaluate_entry(labels, p, folds, order, rate)
    cut_off = em.cut_off(p, rate, em.CUT_OFF_AT_SHARE)
    assert result["cut_off"] == cut_off
    for fold in artifacts.FOLDS:
        rows = folds == fold
        assert result["per_fold"][fold]["pcc"] == em.pcc(labels[rows], p[rows], cut_off, True)
        assert result["per_fold"][fold]["ks_at_cut_off"] == em.ks_at(labels[rows], p[rows], cut_off, True)


def test_fold_and_pooled_metrics_equal_the_metric_functions(tmp_path):
    rng, _, labels, folds = _rows()
    p = rng.random(N_ROWS)
    order = rng.permutation(N_ROWS)
    result = de.evaluate_entry(labels, p, folds, order, float(labels.mean()))
    assert result["pooled"]["auc"] == em.auc(labels, p)
    assert result["pooled"]["ece"] == em.ece(labels, p, order)
    assert result["pooled"]["h_measure"] == em.h_measure(labels, p, 2.0, 2.0)
    rows = folds == 3
    assert result["per_fold"][3]["brier"] == em.brier(labels[rows], p[rows])
    values = [result["per_fold"][fold]["auc"] for fold in artifacts.FOLDS]
    assert result["fold_summary"]["auc"]["mean"] == pytest.approx(np.mean(values))
    assert result["fold_summary"]["auc"]["sd"] == pytest.approx(np.std(values, ddof=1))


def _pooled(ece=0.01, slope=1.0, intercept=0.0, converged=True):
    return {"ece": ece, "calibration_slope": slope, "calibration_intercept": intercept,
            "calibration_slope_converged": converged, "calibration_intercept_converged": True}


def test_the_ece_ceiling_is_the_factor_times_the_rate_and_is_inclusive():
    rate = 0.25
    assert de.gate_result(_pooled(ece=de.ECE_RATE_FACTOR * rate), rate)["reasons"] == []
    assert de.gate_result(_pooled(ece=de.ECE_RATE_FACTOR * rate + 1e-9), rate)["reasons"] == [
        selection_rule.ECE_ABOVE_CEILING]


@pytest.mark.parametrize("slope, intercept, reasons", [
    (0.9, -0.1, []), (1.1, 0.1, []),
    (0.8999, 0.0, [selection_rule.SLOPE_OUTSIDE_BAND]), (1.0, 0.1001, [selection_rule.INTERCEPT_OUTSIDE_BAND]),
])
def test_the_slope_and_intercept_bands_are_inclusive(slope, intercept, reasons):
    assert de.gate_result(_pooled(slope=slope, intercept=intercept), 0.2)["reasons"] == reasons


def test_a_gate_fit_that_does_not_converge_stops_the_evaluation(tmp_path, monkeypatch, capsys):
    space = _workspace(tmp_path)
    calibration = _calibrated(space)
    real = em.calibration_slope
    monkeypatch.setattr(de.em, "calibration_slope", lambda y, p: {**real(y, p), "converged": False})
    code = de.main(["evaluation-run", "--repository-root", str(space["root"]), "--artifacts-root", str(space["artifacts"]),
                    "--run-id", "step43-evaluation-01", "--calibration-manifest", str(_calibration_manifest(space)),
                    "--calibration-manifest-sha256", calibration["manifest_sha256"]])
    assert code == 2
    manifest_path = space["artifacts"] / "phase4" / "step-4-3" / "step43-evaluation-01" / artifacts.MANIFEST_NAME
    manifest = json.loads(manifest_path.read_bytes())
    assert manifest["status"] == de.STOPPED and manifest["stopped_entries"] == list(de.ENTRIES)
    with pytest.raises(de.RunRefused) as refused:
        de.run_selection(space["root"], manifest_path, artifacts.file_sha256(manifest_path), space["artifacts"],
                         "step43-selection-01")
    assert refused.value.reasons == ["evaluation-stopped"]
    assert not (space["artifacts"] / "phase4" / "step-4-3" / "step43-selection-01").exists()


def _selection(space, evaluation):
    path = space["artifacts"] / "phase4" / "step-4-3" / "step43-evaluation-01" / artifacts.MANIFEST_NAME
    return de.run_selection(space["root"], path, evaluation["manifest_sha256"], space["artifacts"], "step43-selection-01")


def test_selection_stops_when_no_entry_is_selectable(tmp_path, monkeypatch):
    space = _workspace(tmp_path)
    monkeypatch.setattr(de, "SLOPE_BAND", (5.0, 6.0))
    _, evaluation = _evaluated(space)
    assert evaluation["status"] == de.COMPLETED
    assert _selection(space, evaluation)["status"] == selection_rule.STOP


def test_selection_follows_the_fixed_rule_when_entries_pass(tmp_path, monkeypatch):
    space = _workspace(tmp_path)
    monkeypatch.setattr(de, "ECE_RATE_FACTOR", 10.0)
    monkeypatch.setattr(de, "SLOPE_BAND", (-10.0, 10.0))
    monkeypatch.setattr(de, "INTERCEPT_BAND", (-10.0, 10.0))
    _, evaluation = _evaluated(space)
    result = evaluation["result"]
    not_selectable = {entry: [*result["entries"][entry]["platt_reasons"], *result["entries"][entry]["gate"]["reasons"]]
                      for entry in de.ENTRIES}
    expected = selection_rule.select_entry(result["fold_auc"], not_selectable)
    assert _selection(space, evaluation)["selection"]["entry"] == expected["entry"]


def test_printed_lines_hold_four_decimals_and_no_input_value(tmp_path, capsys):
    space = _workspace(tmp_path)
    assert de.main(["calibration-run", "--repository-root", str(space["root"]), "--artifacts-root",
                    str(space["artifacts"]), "--run-id", "step43-calibration-01", "--inputs-file",
                    str(space["inputs"])]) == 0
    sha = artifacts.file_sha256(_calibration_manifest(space))
    de.main(["evaluation-run", "--repository-root", str(space["root"]), "--artifacts-root", str(space["artifacts"]),
             "--run-id", "step43-evaluation-01", "--calibration-manifest", str(_calibration_manifest(space)),
             "--calibration-manifest-sha256", sha])
    output = capsys.readouterr().out
    for item in [*space["values"]["oof"].values(), *space["values"]["rf_refits"].values()]:
        assert item["sha256"] not in output and item["path"] not in output
    assert str(tmp_path) not in output
    decimals = re.findall(r"(?<![0-9a-f])-?[0-9]+\.([0-9]+)(?![0-9a-f])", output)
    assert decimals and all(len(part) == de.REPORT_DECIMALS for part in decimals)
    assert re.search(rf"(?<![0-9a-f.]){N_ROWS}(?![0-9a-f.])", output) is None


def test_the_run_directory_is_new_under_phase4_and_never_reused(tmp_path):
    directory = de.phase4_run_directory(tmp_path, "step43-calibration-01", "calibration")
    assert directory == tmp_path / "phase4" / "step-4-3" / "step43-calibration-01"
    for run_id, kind, reason in (("step43-calibration-01", "calibration", "run-directory-exists"),
                                 ("step43-evaluation-01", "calibration", "run-id-malformed"),
                                 ("step34-tmain-01", "calibration", "run-id-malformed")):
        with pytest.raises(de.RunRefused) as refused:
            de.phase4_run_directory(tmp_path, run_id, kind)
        assert refused.value.reasons == [reason]


def test_the_manifest_hash_is_the_hash_of_its_bytes_and_lists_every_file(tmp_path):
    space = _workspace(tmp_path)
    outcome = _calibrated(space)
    path = _calibration_manifest(space)
    assert outcome["manifest_sha256"] == artifacts.file_sha256(path)
    for name, digest in outcome["manifest"]["files"].items():
        assert artifacts.file_sha256(path.parent / name) == digest
    assert outcome["manifest"]["inputs_file_sha256"] == artifacts.file_sha256(space["inputs"])
    with pytest.raises(de.RunRefused):
        _calibrated(space)


def test_an_inputs_file_of_another_form_is_refused_without_its_values(tmp_path):
    path = tmp_path / "inputs.json"
    path.write_text(json.dumps({"oof": {}, "secret": "value"}), encoding="utf-8")
    with pytest.raises(de.RunRefused) as refused:
        de.load_inputs(path)
    assert refused.value.reasons == ["inputs-file-fields-differ"] and "value" not in str(refused.value)


def test_the_module_never_imports_the_sealed_split_reader():
    code = ("import sys; sys.path.insert(0, sys.argv[1]); import src.models.development_evaluation; "
            "print('src.pipeline.splits' in sys.modules)")
    result = subprocess.run([sys.executable, "-I", "-B", "-c", code, str(ROOT)], capture_output=True, text=True,
                            check=True)
    assert result.stdout.strip() == "False"


def test_paired_reports_cover_every_pair_with_the_registered_statistics():
    rng = np.random.default_rng(1)
    fold_auc = {entry: list(0.7 + 0.01 * rng.random(5)) for entry in de.ENTRIES}
    reports = de.paired_reports(fold_auc)
    assert len(reports) == 21
    assert {(item["reference"], item["new"]) for item in reports} == {
        (de.ENTRIES[i], de.ENTRIES[j]) for i in range(7) for j in range(i + 1, 7)}
    first = reports[0]
    expected = comparisons.paired_statistics(fold_auc[first["new"]], fold_auc[first["reference"]])
    assert {key: first[key] for key in expected} == expected


def test_an_uncommitted_protocol_refuses_the_run(tmp_path):
    space = _workspace(tmp_path)
    (space["root"] / de.PROTOCOL_PATH).write_text("# Changed\n", encoding="utf-8")
    with pytest.raises(de.RunRefused) as refused:
        _calibrated(space)
    assert refused.value.reasons == ["protocol-uncommitted"]
    assert not space["artifacts"].exists()


def test_the_calibrated_file_keeps_the_rows_folds_and_labels(tmp_path):
    space = _workspace(tmp_path)
    _calibrated(space)
    path = _calibration_manifest(space).parent / "rf-T" / de.CALIBRATED_OOF_NAME
    frame = pd.read_parquet(path).sort_values("row_position")
    assert frame["row_position"].tolist() == list(range(N_ROWS))
    assert frame["label"].tolist() == space["labels"].tolist()
    assert frame["fold"].tolist() == space["folds"].tolist()
    assert ((frame["probability"] > 0) & (frame["probability"] < 1)).all()
