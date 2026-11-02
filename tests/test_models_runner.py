"""Synthetic tests of the fold-job runner, the run artifacts and the scoring command."""

import ast
import hashlib
import json
import os
import struct
import subprocess
import sys
import types
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import pytest
from sklearn.metrics import brier_score_loss, log_loss, roc_auc_score

# Import src from the tree that holds this file, ahead of anything else on sys.path.
TREE_ROOT = Path(__file__).resolve().parents[1]
if sys.path[:1] != [str(TREE_ROOT)]:
    sys.path.insert(0, str(TREE_ROOT))

import src.pipeline  # noqa: E402
from src.models import artifacts, fold_procedure, runner, scorer  # noqa: E402
from src.models import pipeline_common as common  # noqa: E402
from src.models.pipeline_onehot import OneHotPreprocessor  # noqa: E402
from src.models.pipeline_woe import WoePreprocessor  # noqa: E402

MODELS_DIRECTORY = TREE_ROOT / "src" / "models"
RUNNER_SOURCE = MODELS_DIRECTORY / "runner.py"
SCORER_SOURCE = MODELS_DIRECTORY / "scorer.py"
ARTIFACTS_SOURCE = MODELS_DIRECTORY / "artifacts.py"

KEY = common.KEY_COLUMN
LABEL = common.LABEL_COLUMN
NUMERIC = ["AMT_INCOME_TOTAL", "AMT_CREDIT", "FLAG_PHONE", "DAYS_EMPLOYED", "EXT_SOURCE_2"]
STRING = ["NAME_CONTRACT_TYPE"]
ELIGIBLE = NUMERIC + STRING
X_NUMERIC = [name for name in NUMERIC if name != "EXT_SOURCE_2"]
EXTERNAL_SOURCES = ["EXT_SOURCE_1", "EXT_SOURCE_2", "EXT_SOURCE_3"]
DEVELOPMENT_ROWS = 1000
FIRST_IDENTIFIER = 100000
# Below the patience, so that no stop condition can hold before the last round.
SHORT_N_MAX = 50
BOOSTER_N_MAX = 1000
PILOT_XGBOOST = {"max_depth": 10, "min_child_weight": 1.0, "subsample": 1.0, "colsample_bytree": 1.0}
# Names that the operating system or the interpreter may add to a child's environment by themselves.
SYSTEM_ADDED_NAMES = {"LC_CTYPE", "__CF_USER_TEXT_ENCODING"}
PLANTED = {
    "GIT_DIR": "/nonexistent-git-directory",
    "PYTHONPATH": "/nonexistent-python-path",
    "PYTHONSTARTUP": "/nonexistent-startup.py",
    "PYTHONHOME": "/nonexistent-python-home",
    "PYTEST_PLUGINS": "nonexistent_plugin",
    "PYTEST_DEBUG": "1",
    "PYTEST_ADDOPTS": "--nonexistent-option",
    "RUNNER_TEST_MARKER": "planted",
}
RUN_METADATA = {
    "run_id": "synthetic-run",
    "code_commit": "f" * 40,
    "protocol_version": 6,
    "protocol_sha256": "e" * 64,
    "inputs": {"development": "synthetic"},
}


def _development():
    """Return synthetic Development rows in a fixed order and the outer fold of each row."""
    rng = np.random.default_rng(42)
    income = rng.normal(0.0, 1.0, DEVELOPMENT_ROWS)
    external = rng.random(DEVELOPMENT_ROWS)
    frame = pd.DataFrame(
        {
            KEY: np.arange(FIRST_IDENTIFIER, FIRST_IDENTIFIER + DEVELOPMENT_ROWS, dtype=np.int64),
            "AMT_INCOME_TOTAL": income,
            "AMT_CREDIT": rng.normal(0.0, 1.0, DEVELOPMENT_ROWS),
            "FLAG_PHONE": (rng.random(DEVELOPMENT_ROWS) < 0.3).astype(np.float64),
            "DAYS_EMPLOYED": -rng.integers(1, 5000, DEVELOPMENT_ROWS).astype(np.float64),
            "EXT_SOURCE_2": external,
            "NAME_CONTRACT_TYPE": rng.choice(
                np.array(["Cash loans", "Revolving loans"], dtype=object), DEVELOPMENT_ROWS, p=[0.7, 0.3]
            ),
        }
    )
    frame.loc[::5, "DAYS_EMPLOYED"] = float(common.SENTINEL_VALUE)
    frame.loc[::7, "AMT_CREDIT"] = np.nan
    # About one row in ten is positive, so that oversampling to one positive per four negatives adds rows.
    logits = -2.5 + 1.2 * income - 1.0 * external + rng.normal(0.0, 1.0, DEVELOPMENT_ROWS)
    frame[LABEL] = (rng.random(DEVELOPMENT_ROWS) < 1.0 / (1.0 + np.exp(-logits))).astype(np.int64)
    folds = rng.permutation(np.arange(DEVELOPMENT_ROWS) % 5)
    return frame, folds


def _fold_data(folds_used=(0,)):
    development, assignment = _development()
    return {fold: runner.split_fold(development, assignment, fold) for fold in folds_used}


def _configurations():
    full = {"numeric_predictors": NUMERIC, "string_predictors": STRING, "eligible_predictors": ELIGIBLE,
            "excluded_sources": []}
    without_external = {"numeric_predictors": X_NUMERIC, "string_predictors": STRING,
                        "eligible_predictors": X_NUMERIC + STRING, "excluded_sources": EXTERNAL_SOURCES}
    return {"U": full, "pilot": full, "T": full, "CW": full, "X": without_external}


def _job(job_kind, model, configuration="U", fold=0, **fields):
    return {"job_kind": job_kind, "model": model, "configuration": configuration, "fold": fold, **fields}


def _spec(model, configuration="U", job_kind="u", *, fold_artifacts=False, run_directory=None, **fields):
    job = _job(job_kind, model, configuration, **fields)
    directory = run_directory if run_directory is not None else Path("unused-run-directory")
    return runner.fold_job_spec(job, _configurations(), directory, fold_artifacts)


def _run(tmp_path, jobs, *, fold_artifacts=False, data=None, configurations=None, **options):
    data = data if data is not None else _fold_data()
    run_directory = tmp_path / "run"
    manifest = runner.run_fold_jobs(
        jobs, configurations or _configurations(), data, run_directory, run_metadata=RUN_METADATA,
        code_root=TREE_ROOT, fold_artifacts=fold_artifacts, **options,
    )
    return manifest, run_directory, data


def _numeric_lists(value, minimum):
    """Return the lists of at least ``minimum`` numbers found anywhere inside a JSON value."""
    found = []
    if isinstance(value, dict):
        for item in value.values():
            found += _numeric_lists(item, minimum)
    elif isinstance(value, list):
        if len(value) >= minimum and all(isinstance(item, (int, float)) for item in value):
            found.append(value)
        for item in value:
            found += _numeric_lists(item, minimum)
    return found


def test_child_environment_is_built_from_the_allow_list_only(monkeypatch, tmp_path):
    for name, value in PLANTED.items():
        monkeypatch.setenv(name, value)
    environment = runner.child_environment(tmp_path, threads=8)
    expected = {"PATH", "HOME", "TMPDIR", "PYTHONDONTWRITEBYTECODE", "PYTEST_DISABLE_PLUGIN_AUTOLOAD",
                *runner.THREAD_VARIABLES}
    assert set(environment) == expected
    assert environment["HOME"] == environment["TMPDIR"] == str(tmp_path)
    assert environment["PATH"] == "/usr/bin:/bin"
    assert environment["PYTHONDONTWRITEBYTECODE"] == "1" and environment["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] == "1"
    assert all(environment[name] == "8" for name in runner.THREAD_VARIABLES)


def test_each_fold_job_runs_in_its_own_isolated_child(monkeypatch, tmp_path):
    for name, value in PLANTED.items():
        monkeypatch.setenv(name, value)
    manifest, run_directory, _ = _run(tmp_path, [_job("u", "lr"), _job("u_rerun", "lr")])
    entries = manifest["fold_jobs"]
    assert [entry["status"] for entry in entries] == ["completed", "completed"]
    children = [entry["child"] for entry in entries]
    process_ids = {child["process_id"] for child in children}
    assert len(process_ids) == 2 and os.getpid() not in process_ids
    allowed = set(runner.child_environment(run_directory / artifacts.WORK_DIRECTORY_NAME)) | SYSTEM_ADDED_NAMES
    for entry, child in zip(entries, children):
        assert child["isolated_interpreter"] is True and child["writes_bytecode"] is False
        assert child["code_root_matches"] is True
        assert set(child["environment_names"]) <= allowed
        assert not set(child["environment_names"]) & set(PLANTED)
        assert child["thread_settings"] == {name: str(runner.THREADS) for name in runner.THREAD_VARIABLES}
        assert entry["exit_code"] == 0 and entry["timed_out"] is False
        assert entry["startup_seconds"] > 0 and entry["total_seconds"] >= entry["startup_seconds"]
        assert child["peak_memory_bytes"] > 0 and entry["peak_memory_bytes_seen_by_parent"] > 0


def test_timeout_terminates_the_child_and_halts_the_run(tmp_path):
    manifest, _, _ = _run(tmp_path, [_job("u", "lr"), _job("u_rerun", "lr")], timeout=0.01)
    assert len(manifest["fold_jobs"]) == 1 and manifest["halted"] is True
    entry = manifest["fold_jobs"][0]
    assert (entry["status"], entry["reasons"], entry["timed_out"]) == ("timeout", ["fold-job-timeout"], True)
    assert entry["exit_code"] < 0 and entry["child"] is None and entry["prediction"] is None
    assert manifest["storage_violations"] == []


def test_child_error_is_classified_from_its_record(tmp_path):
    fold = _fold_data()[0]
    broken = runner.FoldData(
        train=fold.train.drop(columns=["AMT_CREDIT"]), valid=fold.valid, valid_positions=fold.valid_positions
    )
    manifest, _, _ = _run(tmp_path, [_job("u", "lr"), _job("u_rerun", "lr")], data={0: broken})
    assert len(manifest["fold_jobs"]) == 1 and manifest["halted"] is True
    entry = manifest["fold_jobs"][0]
    assert (entry["status"], entry["reasons"], entry["exit_code"]) == ("error", ["fold-job-error"], 1)
    assert entry["child"]["error_type"] == "ValueError" and entry["prediction"] is None
    assert manifest["storage_violations"] == []


THREE_PREDICTIONS = np.full(3, 0.5).astype("<f8").tobytes()
TWO_PREDICTIONS = np.full(2, 0.5).astype("<f8").tobytes()


def _record_bytes(**changes):
    record = {**dict.fromkeys(runner.CHILD_RECORD_FIELDS), "status": "completed", "reasons": [], **changes}
    return artifacts.canonical_json(record)


def _frames(*items):
    return [(tag, payload, 0.0) for tag, payload in items]


COMPLETE_RECORD = _record_bytes(sent_predictions_sha256=hashlib.sha256(THREE_PREDICTIONS).hexdigest())


@pytest.mark.parametrize(
    "arguments, expected",
    [
        ({"timed_out": True, "exit_code": -15, "frames": []}, ("timeout", ["fold-job-timeout"])),
        ({"exit_code": -9, "frames": []}, ("crashed", ["no-record"])),
        ({"exit_code": 0, "frames": []}, ("protocol-error", ["no-record"])),
        ({"exit_code": 1, "frames": [], "malformed": True}, ("crashed", ["malformed-output"])),
        ({"exit_code": 0, "frames": _frames((b"R", b""), (b"R", b""))}, ("protocol-error", ["malformed-output"])),
        ({"exit_code": 0, "frames": _frames((b"X", b""))}, ("protocol-error", ["malformed-output"])),
        ({"exit_code": 0, "frames": _frames((b"J", b"not a record"))}, ("protocol-error", ["unreadable-record"])),
        (
            {"exit_code": 0, "frames": _frames((b"R", b""), (b"P", THREE_PREDICTIONS), (b"J", _record_bytes(score=0.5)))},
            ("protocol-error", ["unexpected-record-fields"]),
        ),
        (
            {"exit_code": 0, "frames": _frames((b"R", b""), (b"P", TWO_PREDICTIONS), (b"J", COMPLETE_RECORD))},
            ("protocol-error", ["prediction-length-differs"]),
        ),
        (
            {"exit_code": 0, "frames": _frames((b"R", b""), (b"P", THREE_PREDICTIONS), (b"J", _record_bytes()))},
            ("protocol-error", ["prediction-bytes-differ"]),
        ),
        (
            {"exit_code": 0, "frames": _frames((b"P", THREE_PREDICTIONS), (b"J", COMPLETE_RECORD))},
            ("protocol-error", ["exit-status-and-record-disagree"]),
        ),
        (
            {"exit_code": 0, "frames": _frames((b"R", b""), (b"P", THREE_PREDICTIONS),
                                               (b"J", _record_bytes(status="blocked", reasons=["n-max"])))},
            ("protocol-error", ["exit-status-and-record-disagree"]),
        ),
        (
            {"exit_code": 0, "frames": _frames((b"J", _record_bytes(status="error")))},
            ("protocol-error", ["exit-status-and-record-disagree"]),
        ),
        ({"exit_code": 1, "frames": _frames((b"J", _record_bytes(status="error")))}, ("error", ["fold-job-error"])),
        (
            {"exit_code": 0, "frames": _frames((b"R", b""),
                                               (b"J", _record_bytes(status="blocked", reasons=["n-max-without-confirmed-stop"])))},
            ("blocked", ["n-max-without-confirmed-stop"]),
        ),
        (
            {"exit_code": 0, "frames": _frames((b"R", b""), (b"P", THREE_PREDICTIONS), (b"J", COMPLETE_RECORD))},
            ("completed", []),
        ),
    ],
)
def test_classification_reads_the_exit_status_the_frames_and_the_record_only(arguments, expected):
    inputs = {"timed_out": False, "malformed": False, "expected_rows": 3, **arguments}
    status, reasons, _, _ = runner.classify_fold_job(**inputs)
    assert (status, reasons) == expected


@pytest.mark.parametrize("model", ["xgboost", "lightgbm"])
def test_booster_without_a_confirmed_stop_blocks_its_job_and_halts_the_run(tmp_path, model):
    jobs = [_job("u", model, baseline=True, n_max=SHORT_N_MAX), _job("u_rerun", model, baseline=True, n_max=SHORT_N_MAX)]
    manifest, _, _ = _run(tmp_path, jobs)
    assert len(manifest["fold_jobs"]) == 1 and manifest["halted"] is True
    entry = manifest["fold_jobs"][0]
    child = entry["child"]
    assert (entry["status"], entry["reasons"]) == ("blocked", ["n-max-without-confirmed-stop"])
    assert child["n_max_reached_without_stop"] is True and child["n_run"] == SHORT_N_MAX
    assert child["scope"] == fold_procedure.UNCONFIRMED_SCOPE["timing"] and child["estimator_fit_calls"] == 1
    assert entry["prediction"] is None and manifest["storage_violations"] == []


def test_predictions_pass_through_the_pipe_and_are_hashed_in_the_parent(tmp_path):
    fold = _fold_data()[0]
    work = tmp_path / "work"
    work.mkdir()
    outcome = runner.run_fold_job(_spec("lr"), fold, code_root=TREE_ROOT, work_directory=work)
    assert outcome.status == "completed"
    assert outcome.values.dtype == np.float64 and outcome.values.shape == (len(fold.valid),)
    assert ((outcome.values > 0.0) & (outcome.values < 1.0)).all()
    sent = outcome.entry["child"]["sent_predictions_sha256"]
    assert sent == hashlib.sha256(outcome.values.astype("<f8").tobytes()).hexdigest()
    assert outcome.entry["prediction"] == runner.prediction_hash(fold.valid_positions, outcome.values)
    assert outcome.entry["child"]["prediction_dtype"] == "float64"
    assert not any(work.iterdir())


def test_timing_run_writes_no_prediction_file_and_no_model_object(tmp_path):
    jobs = [
        _job("u", "lr"),
        _job("u_rerun", "lr"),
        _job("u", "rf"),
        _job("pilot", "xgboost", configuration="pilot", params=PILOT_XGBOOST, n_max=BOOSTER_N_MAX),
    ]
    manifest, run_directory, data = _run(tmp_path, jobs)
    assert [entry["status"] for entry in manifest["fold_jobs"]] == ["completed"] * 4
    assert manifest["halted"] is False and manifest["run_kind"] == "timing"
    assert manifest["u_rerun_comparisons"] == [
        {"model": "lr", "comparison": "EQUAL", "largest_absolute_difference": None}
    ]
    paths = sorted(path.relative_to(run_directory).as_posix() for path in run_directory.rglob("*"))
    assert paths == sorted([artifacts.FOLD_JOB_LOG_NAME, artifacts.MANIFEST_NAME, artifacts.WORK_DIRECTORY_NAME])
    assert manifest["storage_violations"] == [] and set(manifest["artifacts"]) == {artifacts.FOLD_JOB_LOG_NAME}
    lines = (run_directory / artifacts.FOLD_JOB_LOG_NAME).read_bytes().splitlines()
    assert [json.loads(line) for line in lines] == manifest["fold_jobs"]
    assert json.loads((run_directory / artifacts.MANIFEST_NAME).read_bytes()) == manifest
    assert not _numeric_lists(manifest, len(data[0].valid))
    assert [record["configuration"] for record in manifest["column_guard"]] == list(_configurations())
    assert all(record["column_guard"] == "pass" and record["key_column_is_predictor"] is False
               for record in manifest["column_guard"])
    booster = manifest["fold_jobs"][3]["child"]
    assert booster["estimator_fit_calls"] == 2 and booster["prediction_dtype"] == "float32"


def test_rerun_comparison_measures_a_difference_in_memory_only():
    keys = np.array([2, 0, 1])
    values = np.array([0.5, 0.25, 0.75])
    first = (keys, values, runner.prediction_hash(keys, values))
    reordered = (keys[::-1], values[::-1], runner.prediction_hash(keys[::-1], values[::-1]))
    assert runner.compare_predictions(first, reordered) == {"comparison": "EQUAL", "largest_absolute_difference": None}
    changed = values.copy()
    changed[1] += 0.125
    assert runner.compare_predictions(first, (keys, changed, runner.prediction_hash(keys, changed))) == {
        "comparison": "DIFFERENT", "largest_absolute_difference": 0.125,
    }
    shorter = (keys[:2], values[:2], runner.prediction_hash(keys[:2], values[:2]))
    assert runner.compare_predictions(first, shorter)["comparison"] == "ROW-IDENTITY-MISMATCH"


def test_prediction_hash_follows_the_registered_serialisation():
    keys = np.array([2, 0, 1], dtype=np.int64)
    values = np.array([0.5, -0.0, 0.25], dtype=np.float64)
    key_bytes = struct.pack("<3q", 0, 1, 2)
    value_bytes = struct.pack("<3d", 0.0, 0.25, 0.5)
    expected = {
        "status": "hashed",
        "prediction_sha256": hashlib.sha256(key_bytes + value_bytes).hexdigest(),
        "row_count": 3,
        "key_sha256": hashlib.sha256(key_bytes).hexdigest(),
    }
    assert runner.prediction_hash(keys, values) == expected
    assert runner.prediction_hash(keys, values.astype(np.float32)) == expected
    with pytest.raises(ValueError):
        runner.prediction_hash(keys.astype(np.float64), values)


@pytest.mark.parametrize(
    "keys, values, reason",
    [
        ([0, 1, 2], [0.1, np.nan, 0.2], "non-finite-prediction"),
        ([0, 1, 2], [0.1, np.inf, 0.2], "non-finite-prediction"),
        ([0, 1, 1], [0.1, 0.2, 0.3], "repeated-key"),
    ],
)
def test_prediction_hash_blocks_non_finite_values_and_repeated_keys(keys, values, reason):
    assert runner.prediction_hash(np.array(keys), np.array(values)) == {"status": "blocked", "reason": reason}


def test_development_identifier_check_needs_equal_sets_and_the_pinned_split_hash():
    identifiers = np.array([5, 3, 9])
    pin = "a" * 64
    check = runner.check_development_identifiers
    assert check(identifiers, identifiers[::-1], pin, pin) == []
    assert check(np.array([5, 3, 3]), np.array([5, 3]), pin, pin) == ["repeated-loaded-identifier"]
    assert check(identifiers, np.array([5, 3, 3, 9]), pin, pin) == ["repeated-feature-table-identifier"]
    assert check(identifiers, np.array([5, 3]), pin, pin) == ["loaded-identifier-missing-from-the-feature-table"]
    assert check(np.array([5, 3]), identifiers, pin, pin) == ["feature-table-identifier-outside-the-split"]
    assert check(identifiers, identifiers, "b" * 64, pin) == ["split-file-hash-differs-from-its-pin"]


SPLIT_FILE_BYTES = b"synthetic split file\n"
LOADED_COLUMNS = [KEY, LABEL, *NUMERIC, *STRING]
# The only data paths that the new code may name: the two Development inputs of the runner.
DEVELOPMENT_INPUT_PATHS = ["artifacts/splits.json", "data/processed/feature_table.parquet"]


def _membership(development, folds):
    """Return the key and the outer fold of each row, the two columns that the split loader is assumed to return."""
    return pd.DataFrame({KEY: development[KEY].to_numpy(), runner.FOLD_COLUMN: np.asarray(folds, dtype=np.int64)})


def _load(monkeypatch, tmp_path, membership, feature_rows, **pins):
    """Load through an in-memory stand-in of the split module, whose ``load_development`` records its arguments and
    returns ``membership``, with ``feature_rows`` written as the feature table under ``tmp_path``; the real split
    module is never imported. ``pins`` replace the pins of the written files and of the identifiers.
    """
    split_file = tmp_path / runner.SPLIT_FILE_PATH
    split_file.parent.mkdir(parents=True, exist_ok=True)
    split_file.write_bytes(SPLIT_FILE_BYTES)
    table = tmp_path / runner.FEATURE_TABLE_PATH
    table.parent.mkdir(parents=True, exist_ok=True)
    feature_rows.to_parquet(table, index=False)
    calls = []

    def load_development(*args, **kwargs):
        calls.append((args, kwargs))
        return membership

    stand_in = types.ModuleType("src.pipeline.splits")
    stand_in.load_development = load_development
    monkeypatch.setitem(sys.modules, "src.pipeline.splits", stand_in)
    monkeypatch.setattr(src.pipeline, "splits", stand_in, raising=False)
    references = {
        "pinned_split_file_sha256": hashlib.sha256(SPLIT_FILE_BYTES).hexdigest(),
        "pinned_identifiers_sha256": runner.development_identifiers_sha256(_development()[0][KEY].to_numpy()),
        "pinned_feature_table_sha256": artifacts.file_sha256(table),
        **pins,
    }
    return runner.load_development_rows(tmp_path, _configurations(), **references), calls


def test_development_rows_come_from_one_load_development_call_and_the_feature_table(monkeypatch, tmp_path):
    development, folds = _development()
    result, calls = _load(monkeypatch, tmp_path, _membership(development, folds), development.iloc[::-1])
    assert calls == [((tmp_path,), {})] and isinstance(calls[0][0][0], Path)
    assert (result.status, result.reasons) == ("loaded", [])
    assert result.split_file_sha256 == hashlib.sha256(SPLIT_FILE_BYTES).hexdigest()
    assert result.feature_table_sha256 == artifacts.file_sha256(tmp_path / runner.FEATURE_TABLE_PATH)
    # The string dtype that a Parquet round trip gives depends on the pandas version; the loader checks the dtypes.
    pd.testing.assert_frame_equal(result.development, development[LOADED_COLUMNS], check_dtype=False)
    np.testing.assert_array_equal(result.folds, folds)
    fold = runner.split_fold(result.development, result.folds, 0)
    assert LABEL not in fold.valid.columns
    source_calls = _module_calls(_source_tree(RUNNER_SOURCE), "splits")
    assert [(call.func.attr, len(call.args), call.keywords) for call in source_calls] == [("load_development", 1, [])]


def test_development_rows_load_through_the_real_split_module_from_synthetic_files(tmp_path):
    development, folds = _development()
    split_file = tmp_path / "artifacts" / "splits.json"
    split_file.parent.mkdir(parents=True)
    split_file.write_text(
        json.dumps({"development": {"ids": development[KEY].tolist(), "folds": folds.tolist()}}), encoding="utf-8"
    )
    table = tmp_path / runner.FEATURE_TABLE_PATH
    table.parent.mkdir(parents=True)
    development.iloc[::-1].to_parquet(table, index=False)
    result = runner.load_development_rows(
        tmp_path, _configurations(), pinned_split_file_sha256=artifacts.file_sha256(split_file),
        pinned_identifiers_sha256=runner.development_identifiers_sha256(development[KEY].to_numpy()),
        pinned_feature_table_sha256=artifacts.file_sha256(table),
    )
    real = sys.modules["src.pipeline.splits"]
    assert Path(real.__file__).resolve() == (TREE_ROOT / "src" / "pipeline" / "splits.py").resolve()
    assert (result.status, result.reasons) == ("loaded", [])
    pd.testing.assert_frame_equal(result.development, development[LOADED_COLUMNS], check_dtype=False)
    np.testing.assert_array_equal(result.folds, folds)


@pytest.mark.parametrize(
    "change, reasons",
    [
        (lambda frame: frame.to_dict("list"), ["development-not-a-data-frame"]),
        (lambda frame: frame.drop(columns=[runner.FOLD_COLUMN]), ["development-column-missing"]),
        (lambda frame: frame.drop(columns=["NAME_CONTRACT_TYPE"]), ["development-column-missing"]),
        (lambda frame: pd.concat([frame, frame[[LABEL]]], axis=1), ["development-column-repeated"]),
        (lambda frame: frame.assign(**{KEY: frame[KEY].astype(np.float64)}), ["development-key-not-integer"]),
        (lambda frame: frame.assign(**{LABEL: frame[LABEL] * 2}), ["development-label-not-zero-or-one"]),
        (lambda frame: frame.assign(**{runner.FOLD_COLUMN: frame[runner.FOLD_COLUMN] + 1}),
         ["development-fold-not-zero-to-four"]),
        (lambda frame: frame.assign(**{runner.FOLD_COLUMN: np.zeros(len(frame), dtype=np.int64)}),
         ["development-fold-not-zero-to-four"]),
        (lambda frame: frame.assign(AMT_CREDIT=frame["AMT_CREDIT"].astype(str)), ["development-predictor-dtype-differs"]),
        (lambda frame: frame.assign(NAME_CONTRACT_TYPE=np.arange(len(frame))), ["development-predictor-dtype-differs"]),
    ],
)
def test_development_rows_of_another_form_are_refused_before_any_fit(change, reasons):
    development, folds = _development()
    joined = development.assign(**{runner.FOLD_COLUMN: folds})
    assert runner.development_form_problems(change(joined), NUMERIC, STRING) == reasons


@pytest.mark.parametrize(
    "change, reasons",
    [
        (lambda frame: frame.to_dict("list"), ["membership-not-a-data-frame"]),
        (lambda frame: frame.drop(columns=[runner.FOLD_COLUMN]), ["membership-columns-differ"]),
        (lambda frame: frame.assign(**{LABEL: 0}), ["membership-columns-differ"]),
        (lambda frame: frame.assign(**{KEY: frame[KEY].astype(np.float64)}), ["membership-key-not-integer"]),
        (lambda frame: pd.concat([frame, frame.iloc[[0]]], ignore_index=True), ["repeated-loaded-identifier"]),
        (lambda frame: frame.assign(**{runner.FOLD_COLUMN: frame[runner.FOLD_COLUMN] + 1}),
         ["membership-fold-not-zero-to-four"]),
        (lambda frame: frame.assign(**{runner.FOLD_COLUMN: np.zeros(len(frame), dtype=np.int64)}),
         ["membership-fold-not-zero-to-four"]),
    ],
)
def test_membership_of_another_form_is_refused_before_its_identifiers_are_hashed(monkeypatch, tmp_path, change,
                                                                                 reasons):
    development, folds = _development()
    result, calls = _load(monkeypatch, tmp_path, change(_membership(development, folds)), development)
    assert len(calls) == 1
    assert (result.status, result.reasons) == ("blocked", reasons)
    assert result.development is None and result.folds is None and "identifier_check" not in result.checks


@pytest.mark.parametrize(
    "change, reasons",
    [
        (lambda frame: frame.drop(columns=["NAME_CONTRACT_TYPE"]), ["feature-table-column-missing"]),
        (lambda frame: frame.assign(**{KEY: frame[KEY].astype(np.float64)}), ["feature-table-key-not-integer"]),
        (lambda frame: frame.assign(**{LABEL: frame[LABEL] * 2}), ["development-label-not-zero-or-one"]),
        (lambda frame: frame.assign(AMT_CREDIT=frame["AMT_CREDIT"].astype(str)), ["development-predictor-dtype-differs"]),
        (lambda frame: frame.assign(NAME_CONTRACT_TYPE=np.arange(len(frame))), ["development-predictor-dtype-differs"]),
    ],
)
def test_feature_rows_of_another_form_are_refused_before_any_fit(monkeypatch, tmp_path, change, reasons):
    development, folds = _development()
    result, _ = _load(monkeypatch, tmp_path, _membership(development, folds), change(development))
    assert (result.status, result.reasons) == ("blocked", reasons)
    assert result.development is None and result.folds is None


@pytest.mark.parametrize(
    "drop_first, pins, reasons",
    [
        (True, {}, ["loaded-identifier-missing-from-the-feature-table"]),
        (False, {"pinned_split_file_sha256": "0" * 64}, ["split-file-hash-differs-from-its-pin"]),
    ],
)
def test_development_rows_that_fail_the_identifier_check_are_refused(monkeypatch, tmp_path, drop_first, pins, reasons):
    development, folds = _development()
    rows = development.iloc[1:] if drop_first else development
    result, _ = _load(monkeypatch, tmp_path, _membership(development, folds), rows, **pins)
    assert (result.status, result.reasons) == ("blocked", reasons)
    assert result.development is None and result.folds is None


def test_split_fold_keeps_the_label_out_of_the_validation_rows():
    development, folds = _development()
    fold = runner.split_fold(development, folds, 2)
    assert LABEL not in fold.valid.columns and LABEL in fold.train.columns
    np.testing.assert_array_equal(fold.valid_positions, np.flatnonzero(folds == 2))
    np.testing.assert_array_equal(fold.valid[KEY].to_numpy(), development[KEY].to_numpy()[folds == 2])
    np.testing.assert_array_equal(fold.train[KEY].to_numpy(), development[KEY].to_numpy()[folds != 2])
    with pytest.raises(ValueError):
        runner.split_fold(development, folds[:-1], 2)
    with pytest.raises(ValueError):
        runner.split_fold(development, folds, 5)


def test_column_guard_runs_on_every_configuration_before_any_child(tmp_path):
    configurations = _configurations()
    configurations["CW"] = {**configurations["CW"], "numeric_predictors": [*NUMERIC, KEY]}
    with pytest.raises(common.ColumnGuardError):
        runner.run_fold_jobs(
            [_job("u", "lr")], configurations, _fold_data(), tmp_path / "run", run_metadata=RUN_METADATA,
            code_root=TREE_ROOT,
        )
    assert not (tmp_path / "run").exists()


def test_column_guard_record_shows_that_the_key_column_is_no_predictor():
    record = artifacts.column_guard_record("T", NUMERIC, STRING, ELIGIBLE)
    assert record == {
        "configuration": "T",
        "column_guard": "pass",
        "key_column": KEY,
        "key_column_is_predictor": False,
        "predictor_set_sha256": artifacts.sha256_bytes(artifacts.canonical_json(sorted(ELIGIBLE))),
    }
    with pytest.raises(common.ColumnGuardError):
        artifacts.column_guard_record("T", [*NUMERIC, KEY], STRING, ELIGIBLE)


@pytest.mark.parametrize("model, weighting", [("lr", "class_weighting"), ("lr_woe", "class_weighting"), ("rf", None)])
def test_fitted_step_record_names_the_fold_train_rows_of_every_step(model, weighting):
    fold = _fold_data()[0]
    record = runner.fit_fold_job(_spec(model, weighting=weighting), fold.train, fold.valid).record
    train_hash = artifacts.identifiers_sha256(fold.train[KEY].to_numpy())
    assert record["fold_train_identifiers_sha256"] == train_hash
    assert train_hash != artifacts.identifiers_sha256(fold.valid[KEY].to_numpy())
    assert record["fold_train_rows"] == len(fold.train) and record["estimator_fit_calls"] == 1
    names = [step["step"] for step in record["fitted_steps"]]
    assert len(names) == len(set(names)) and names[-1] == "estimator"
    expected = {
        "lr": {"onehot.clip", "onehot.normaliser", "onehot.continuous", "onehot.binary", "onehot.missing",
               "onehot.onehot_NAME_CONTRACT_TYPE"},
        "lr_woe": {"woe.normaliser", "woe.mapping", *(f"woe.binning.{name}" for name in NUMERIC)},
        "rf": {"onehot.normaliser", "onehot.onehot_NAME_CONTRACT_TYPE"},
    }[model]
    assert expected <= set(names)
    for step in record["fitted_steps"]:
        assert (step["rows"], step["identifiers_sha256"]) == (len(fold.train), train_hash)


@pytest.mark.parametrize("model", ["xgboost", "lightgbm"])
def test_booster_fitted_steps_record_the_inner_fit_and_the_refit_rows(model):
    fold = _fold_data()[0]
    record = runner.fit_fold_job(_spec(model, weighting="oversampling", n_max=BOOSTER_N_MAX), fold.train, fold.valid).record
    assert record["status"] == "completed" and record["estimator_fit_calls"] == 2
    assert record["n_run"] - record["n_best"] == fold_procedure.PATIENCE
    identifiers = fold.train[KEY].to_numpy()
    labels = fold.train[LABEL].to_numpy()
    fit_rows, _ = fold_procedure.inner_split(labels)
    inner = fit_rows[fold_procedure.oversampled_rows(labels[fit_rows])]
    refit = fold_procedure.oversampled_rows(labels)
    steps = {step["step"]: step for step in record["fitted_steps"]}
    assert steps["booster_inner_fit"] == artifacts.fitted_step("booster_inner_fit", identifiers[inner])
    assert steps["booster_refit"] == artifacts.fitted_step("booster_refit", identifiers[refit])
    assert steps["booster_inner_fit"]["identifiers_sha256"] != record["fold_train_identifiers_sha256"]


def test_column_map_holds_the_sentinel_indicator_and_never_the_key_column(tmp_path):
    fold = _fold_data()[0]
    spec = _spec("rf", "T", "configuration", fold_artifacts=True, run_directory=tmp_path)
    record = runner.fit_fold_job(spec, fold.train, fold.valid).record
    path = artifacts.fold_job_directory(tmp_path, 0, "rf") / artifacts.COLUMN_MAP_NAME
    assert record["fold_artifacts"] == {artifacts.COLUMN_MAP_NAME: artifacts.file_sha256(path)}
    table = pq.read_table(path)
    assert table.schema == artifacts.COLUMN_MAP_SCHEMA
    rows = table.to_pylist()
    assert [row["position"] for row in rows] == list(range(len(rows)))
    assert all(row["source_predictor"] in ELIGIBLE and row["source_predictor"] != KEY for row in rows)
    sentinel = [row for row in rows if row["transformed_column"].endswith(common.SENTINEL_INDICATOR)]
    assert [(row["source_predictor"], row["kind"], row["category"]) for row in sentinel] == [
        (common.SENTINEL_PREDICTOR, "missing_indicator", None)
    ]
    reference = OneHotPreprocessor(
        numeric_predictors=NUMERIC, string_predictors=STRING, eligible_predictors=ELIGIBLE, branch="tree"
    ).fit(fold.train)
    fields = ("transformed_column", "source_predictor", "kind", "category")
    assert [{name: row[name] for name in fields} for row in rows] == reference.schema_
    assert len(rows) == reference.transform(fold.valid).shape[1]


@pytest.mark.parametrize(
    "schema, eligible, excluded",
    [
        ([{"transformed_column": "numeric__SK_ID_CURR", "source_predictor": KEY, "kind": "numeric", "category": None}],
         [*ELIGIBLE, KEY], []),
        ([{"transformed_column": "numeric__OTHER", "source_predictor": "OTHER", "kind": "numeric", "category": None}],
         ELIGIBLE, []),
        ([{"transformed_column": "numeric__EXT_SOURCE_2", "source_predictor": "EXT_SOURCE_2", "kind": "numeric",
           "category": None}], ELIGIBLE, EXTERNAL_SOURCES),
        ([{"transformed_column": "ordinal__FLAG_PHONE", "source_predictor": "FLAG_PHONE", "kind": "ordinal",
           "category": None}], ELIGIBLE, []),
        ([{"transformed_column": "onehot__NAME_CONTRACT_TYPE", "source_predictor": "NAME_CONTRACT_TYPE",
           "kind": "one_hot", "category": None}], ELIGIBLE, []),
        ([{"transformed_column": "numeric__FLAG_PHONE", "source_predictor": "FLAG_PHONE", "kind": "numeric",
           "category": None}] * 2, ELIGIBLE, []),
    ],
)
def test_column_map_refuses_the_key_column_and_sources_outside_the_configuration(schema, eligible, excluded):
    with pytest.raises(artifacts.ArtifactConstraintError):
        artifacts.column_map_rows(schema, eligible, excluded)


def test_x_run_column_map_has_no_external_source_predictor(tmp_path):
    fold = _fold_data()[0]
    spec = _spec("lr", "X", "configuration", fold_artifacts=True, run_directory=tmp_path)
    runner.fit_fold_job(spec, fold.train, fold.valid)
    path = artifacts.fold_job_directory(tmp_path, 0, "lr") / artifacts.COLUMN_MAP_NAME
    rows = pq.read_table(path).to_pylist()
    assert rows and not {row["source_predictor"] for row in rows} & set(EXTERNAL_SOURCES)


def test_woe_tables_have_their_format_and_meet_their_constraints(tmp_path):
    fold = _fold_data()[0]
    spec = _spec("lr_woe", "T", "configuration", fold_artifacts=True, run_directory=tmp_path, params={"woe_top_k": 3})
    record = runner.fit_fold_job(spec, fold.train, fold.valid).record
    directory = artifacts.fold_job_directory(tmp_path, 0, "lr_woe")
    assert set(record["fold_artifacts"]) == set(artifacts.FOLD_ARTIFACT_NAMES)
    table = pq.read_table(directory / artifacts.WOE_TABLE_NAME)
    selection = pq.read_table(directory / artifacts.WOE_SELECTION_NAME)
    assert table.schema == artifacts.WOE_TABLE_SCHEMA and selection.schema == artifacts.WOE_SELECTION_SCHEMA
    rows, entries = table.to_pylist(), selection.to_pylist()
    labels = fold.train[LABEL].to_numpy()
    n_good, n_bad = int((labels == 0).sum()), int((labels == 1).sum())
    bad_rate = n_bad / (n_good + n_bad)
    assert sorted(entry["source_predictor"] for entry in entries) == sorted(ELIGIBLE)
    for entry in entries:
        bins = [row for row in rows if row["source_predictor"] == entry["source_predictor"]]
        good = np.array([row["good_count"] for row in bins], dtype=np.float64)
        bad = np.array([row["bad_count"] for row in bins], dtype=np.float64)
        assert (good.sum(), bad.sum()) == (n_good, n_bad)
        size = len(bins)
        p_good = (good + (1.0 - bad_rate)) / (n_good + size * (1.0 - bad_rate))
        p_bad = (bad + bad_rate) / (n_bad + size * bad_rate)
        woe = np.log(p_good / p_bad)
        np.testing.assert_allclose([row["woe"] for row in bins], woe, rtol=0, atol=1e-12)
        assert abs(entry["iv"] - float(np.sum((p_good - p_bad) * woe))) <= 1e-12
        if entry["bins_requested"] is not None:
            assert entry["bins_actual"] <= entry["bins_requested"]
    selected = sorted(entry["source_predictor"] for entry in entries if entry["selected"])
    assert len(selected) == 3
    column_map = pq.read_table(directory / artifacts.COLUMN_MAP_NAME).to_pylist()
    assert sorted(row["source_predictor"] for row in column_map if row["kind"] == "woe") == selected
    text = artifacts.canonical_json(record).decode("utf-8")
    assert "good_count" not in text and "bad_count" not in text


def test_woe_table_check_refuses_tables_that_break_a_constraint():
    fold = _fold_data()[0]
    labels = fold.train[LABEL].to_numpy()
    woe = WoePreprocessor(numeric_predictors=NUMERIC, string_predictors=STRING, eligible_predictors=ELIGIBLE,
                          top_k=3).fit(fold.train, labels)
    table, selection = artifacts.woe_tables(woe)
    column_map = artifacts.column_map_rows(woe.schema_, ELIGIBLE)
    artifacts.check_woe_tables(table, selection, labels, 3, column_map, ELIGIBLE)
    wrong_count = [dict(row) for row in table]
    wrong_count[0]["good_count"] += 1
    wrong_woe = [dict(row) for row in table]
    wrong_woe[0]["woe"] += 1e-9
    wrong_selection = [dict(entry, selected=True) for entry in selection]
    for broken in ((wrong_count, selection, column_map), (wrong_woe, selection, column_map),
                   (table, wrong_selection, column_map), (table, selection, column_map[:-1])):
        with pytest.raises(artifacts.ArtifactConstraintError):
            artifacts.check_woe_tables(broken[0], broken[1], labels, 3, broken[2], ELIGIBLE)


def _woe_fold_tables(top_k):
    fold = _fold_data()[0]
    labels = fold.train[LABEL].to_numpy()
    woe = WoePreprocessor(numeric_predictors=NUMERIC, string_predictors=STRING, eligible_predictors=ELIGIBLE,
                          top_k=top_k).fit(fold.train, labels)
    table, selection = artifacts.woe_tables(woe)
    return woe, labels, table, selection, artifacts.column_map_rows(woe.schema_, ELIGIBLE)


@pytest.mark.parametrize("top_k", [3, len(ELIGIBLE), "all"])
def test_woe_selection_holds_k_predictors_when_k_is_at_most_the_eligible_count(top_k):
    _, labels, table, selection, column_map = _woe_fold_tables(top_k)
    artifacts.check_woe_tables(table, selection, labels, top_k, column_map, ELIGIBLE)
    assert sum(entry["selected"] for entry in selection) == (len(ELIGIBLE) if top_k == "all" else top_k)


def test_woe_selection_constraint_fails_when_k_exceeds_the_eligible_count(tmp_path):
    top_k = len(ELIGIBLE) + 1
    woe, labels, table, selection, column_map = _woe_fold_tables(top_k)
    with pytest.raises(artifacts.ArtifactConstraintError):
        artifacts.check_woe_tables(table, selection, labels, top_k, column_map, ELIGIBLE)
    directory = tmp_path / "fold-0" / "lr_woe"
    with pytest.raises(artifacts.ArtifactConstraintError):
        artifacts.write_fold_artifacts(directory, woe, labels, ELIGIBLE)
    assert not directory.exists()
    # The count comes from the eligible list: one more eligible predictor than the WOE step received fails K = all.
    _, labels, table, selection, column_map = _woe_fold_tables("all")
    with pytest.raises(artifacts.ArtifactConstraintError):
        artifacts.check_woe_tables(table, selection, labels, "all", column_map, [*ELIGIBLE, "AMT_ANNUITY"])


def test_fold_artifacts_are_written_only_by_t_and_x_configuration_jobs(tmp_path):
    configurations = _configurations()
    spec = runner.fold_job_spec(_job("configuration", "rf", "T"), configurations, tmp_path, True)
    assert spec["fold_artifact_directory"] == str(artifacts.fold_job_directory(tmp_path, 0, "rf"))
    assert runner.fold_job_spec(_job("configuration", "rf", "X"), configurations, tmp_path, True)[
        "fold_artifact_directory"] is not None
    assert runner.fold_job_spec(_job("configuration", "rf", "CW"), configurations, tmp_path, True)[
        "fold_artifact_directory"] is None
    assert runner.fold_job_spec(_job("trial", "rf", "T"), configurations, tmp_path, True)[
        "fold_artifact_directory"] is None
    for job, fold_artifacts in ((_job("u", "rf"), True), (_job("configuration", "rf", "T"), False)):
        with pytest.raises(ValueError):
            runner.fold_job_spec(job, configurations, tmp_path, fold_artifacts)


@pytest.mark.parametrize(
    "changes",
    [
        {"model": "catboost"},
        {"fold": 5},
        {"fold": True},
        {"job_kind": "u_scoring"},
        {"configuration": "Z"},
        {"weighting": "smote"},
        {"model": "lr", "weighting": "oversampling"},
        {"model": "rf", "baseline": True},
        {"n_max": fold_procedure.N_MAX + 1},
        {"n_max": 0},
        {"extra": 1},
    ],
)
def test_fold_job_spec_refuses_what_the_registered_jobs_do_not_allow(tmp_path, changes):
    with pytest.raises(ValueError):
        runner.fold_job_spec({**_job("u", "xgboost"), **changes}, _configurations(), tmp_path, False)


def _inner_scores(model, fold):
    """Return the inner-validation AUC values of the inner fit that the fold-job makes, read in memory."""
    if model == "xgboost":
        from xgboost import XGBClassifier as estimator_class
    else:
        from lightgbm import LGBMClassifier as estimator_class
    preprocessor = OneHotPreprocessor(
        numeric_predictors=NUMERIC, string_predictors=STRING, eligible_predictors=ELIGIBLE, branch="tree"
    ).fit(fold.train)
    fitted = []
    original = estimator_class.fit

    def spy(self, *args, **kwargs):
        fitted.append(self)
        return original(self, *args, **kwargs)

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(estimator_class, "fit", spy)
        fold_procedure.fit_booster_fold(
            model, preprocessor.transform(fold.train), fold.train[LABEL].to_numpy(),
            preprocessor.transform(fold.valid), context="configuration", n_max=BOOSTER_N_MAX,
        )
    inner = fitted[0]
    curve = inner.evals_result()["validation_0"]["auc"] if model == "xgboost" else inner.evals_result_["inner_valid"]["auc"]
    return [float(value) for value in curve]


@pytest.mark.parametrize("model", ["xgboost", "lightgbm"])
def test_no_early_stopping_score_reaches_outputs_logs_or_artifacts(tmp_path, model):
    data = _fold_data()
    # Short representations such as 0.5 could appear for other reasons, so only longer ones are searched.
    scores = [value for value in _inner_scores(model, data[0]) if len(repr(value)) >= 8]
    assert scores
    manifest, run_directory, _ = _run(
        tmp_path, [_job("configuration", model, "T", n_max=BOOSTER_N_MAX)], fold_artifacts=True, data=data
    )
    entry = manifest["fold_jobs"][0]
    assert entry["status"] == "completed" and set(entry["child"]) == runner.CHILD_RECORD_FIELDS
    assert set(entry["child"]["fold_artifacts"]) == {artifacts.COLUMN_MAP_NAME}
    assert manifest["storage_violations"] == [] and manifest["run_kind"] == "fold-artifacts"
    for path in (item for item in run_directory.rglob("*") if item.is_file()):
        content = path.read_bytes()
        for value in scores:
            assert repr(value).encode("ascii") not in content, path.name
            assert struct.pack("<d", value) not in content, path.name


def _source_tree(path):
    return ast.parse(path.read_text(encoding="utf-8"))


def _imported_modules(tree, package="src.models"):
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names |= {alias.name for alias in node.names}
        elif isinstance(node, ast.ImportFrom):
            base = node.module or ""
            if node.level:
                base = f"{package}.{base}" if base else package
            names.add(base)
            names |= {f"{base}.{alias.name}" for alias in node.names}
    return names


def _words(tree):
    words = [node.attr for node in ast.walk(tree) if isinstance(node, ast.Attribute)]
    words += [node.id for node in ast.walk(tree) if isinstance(node, ast.Name)]
    words += [node.value for node in ast.walk(tree) if isinstance(node, ast.Constant) and isinstance(node.value, str)]
    words += [alias.name for node in ast.walk(tree) if isinstance(node, (ast.Import, ast.ImportFrom))
              for alias in node.names]
    return words


def _module_calls(tree, module):
    return [
        node for node in ast.walk(tree)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
        and isinstance(node.func.value, ast.Name) and node.func.value.id == module
    ]


@pytest.mark.parametrize("path", [RUNNER_SOURCE, SCORER_SOURCE, ARTIFACTS_SOURCE])
def test_new_code_calls_no_data_loader_and_no_seal_function(path):
    tree = _source_tree(path)
    imported = _imported_modules(tree)
    assert not any(name == "src.loading" or name.startswith("src.loading.") for name in imported)
    assert all(name == "src.pipeline.splits.load_development" for name in imported if name.startswith("src.pipeline.splits."))
    assert not [word for word in _words(tree) if "seal" in word.lower() or "holdout" in word.lower()]
    strings = [node.value for node in ast.walk(tree) if isinstance(node, ast.Constant) and isinstance(node.value, str)]
    named = sorted(value for value in strings if "data/" in value or "artifacts/" in value)
    assert named == (DEVELOPMENT_INPUT_PATHS if path == RUNNER_SOURCE else [])
    splits_attributes = {
        node.attr for node in ast.walk(tree)
        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id == "splits"
    }
    assert splits_attributes <= {"load_development"}
    shell_calls = {"system", "popen", "execv", "execve", "execvp", "execvpe", "spawnv", "spawnve", "posix_spawn"}
    assert not [call for call in _module_calls(tree, "os") if call.func.attr in shell_calls]


def test_fitting_and_scoring_are_separate_commands():
    runner_imports = _imported_modules(_source_tree(RUNNER_SOURCE))
    scorer_imports = _imported_modules(_source_tree(SCORER_SOURCE))
    assert not [name for name in runner_imports if name.startswith(("sklearn.metrics", "src.models.scorer"))]
    fitting = (
        "src.models.runner", "src.models.fold_procedure", "src.models.pipeline_onehot", "src.models.pipeline_woe",
        "xgboost", "lightgbm", "sklearn.ensemble", "sklearn.linear_model",
    )
    assert not [name for name in scorer_imports if name.startswith(fitting)]


def test_every_child_and_git_command_runs_in_a_cleaned_environment():
    runner_calls = _module_calls(_source_tree(RUNNER_SOURCE), "subprocess")
    scorer_calls = _module_calls(_source_tree(SCORER_SOURCE), "subprocess")
    assert [call.func.attr for call in runner_calls] == ["Popen"]
    assert [call.func.attr for call in scorer_calls] == ["run"]
    for call in runner_calls + scorer_calls:
        assert "env" in {keyword.arg for keyword in call.keywords}
    command = scorer_calls[0].args[0]
    assert isinstance(command, ast.List) and [element.value for element in command.elts[:2]] == ["git", "-C"]
    assert set(scorer.git_environment()) == {"PATH", "GIT_CONFIG_NOSYSTEM", "GIT_CONFIG_GLOBAL", "GIT_OPTIONAL_LOCKS",
                                             "LC_ALL"}


def test_scorer_reads_the_statuses_and_job_kinds_that_the_runner_writes():
    assert (scorer.COMPLETED_STATUS, scorer.HASHED_STATUS) == (runner.COMPLETED, runner.HASHED)
    assert {scorer.U_JOB, scorer.PILOT_JOB} <= set(runner.JOB_CONTEXTS)
    assert set(scorer.OVERRIDABLE_REASONS) < set(scorer.HASH_REASONS)


def test_canonical_json_sorts_keys_without_spaces_and_ends_with_a_newline():
    assert artifacts.canonical_json({"b": 1, "a": [0.1, "é"]}) == '{"a":[0.1,"é"],"b":1}\n'.encode("utf-8")
    with pytest.raises(ValueError):
        artifacts.canonical_json({"a": float("nan")})


def test_identifiers_hash_ignores_the_order_and_keeps_repeats():
    assert artifacts.identifiers_sha256(np.array([3, 1, 2])) == hashlib.sha256(struct.pack("<3q", 1, 2, 3)).hexdigest()
    assert artifacts.identifiers_sha256([1, 1, 2]) != artifacts.identifiers_sha256([1, 2])
    with pytest.raises(ValueError):
        artifacts.identifiers_sha256(np.array([1.0, 2.0]))


def test_run_directories_follow_the_registered_layout(tmp_path):
    assert artifacts.run_directory(tmp_path, "step-3-3", "run-a") == tmp_path / "phase3" / "step-3-3" / "run-a"
    assert artifacts.fold_job_directory(tmp_path, 4, "lightgbm") == tmp_path / "fold-4" / "lightgbm"
    for arguments in ((tmp_path, "step-3-9", "run-a"), (tmp_path, "step-3-3", "../run"), (tmp_path, "step-3-3", "")):
        with pytest.raises(ValueError):
            artifacts.run_directory(*arguments)
    with pytest.raises(ValueError):
        artifacts.fold_job_directory(tmp_path, 5, "lr")


def test_storage_check_names_every_path_a_run_may_not_hold(tmp_path):
    (tmp_path / artifacts.WORK_DIRECTORY_NAME).mkdir()
    (tmp_path / artifacts.FOLD_JOB_LOG_NAME).write_text("", encoding="utf-8")
    assert artifacts.storage_violations(tmp_path) == []
    (tmp_path / artifacts.WORK_DIRECTORY_NAME / "left-behind.tmp").write_text("x", encoding="utf-8")
    (tmp_path / "predictions.parquet").write_text("x", encoding="utf-8")
    (tmp_path / "fold-0").mkdir()
    assert artifacts.storage_violations(tmp_path) == ["fold-0", "predictions.parquet", "work/left-behind.tmp"]
    assert artifacts.storage_violations(tmp_path, fold_artifacts=True) == ["predictions.parquet", "work/left-behind.tmp"]


GIT_IDENTITY = {
    "GIT_AUTHOR_NAME": "Synthetic Author",
    "GIT_AUTHOR_EMAIL": "author@example.invalid",
    "GIT_COMMITTER_NAME": "Synthetic Author",
    "GIT_COMMITTER_EMAIL": "author@example.invalid",
    "GIT_AUTHOR_DATE": "2026-01-01T00:00:00+00:00",
    "GIT_COMMITTER_DATE": "2026-01-01T00:00:00+00:00",
}
PROTOCOL_TEXT = b"synthetic protocol text\n"
PROTOCOL_SHA256 = hashlib.sha256(PROTOCOL_TEXT).hexdigest()
S1_ROW = ("OD-P3-901", "budget values decided [SLOT FILLED: S1]")
APPROVAL_CODE = "OD-P3-902"


def _approval_token(run="NEXT", protocol_sha256=PROTOCOL_SHA256):
    return f"[U-SCORING APPROVAL: OWNER-APPROVED; RUN: {run}; PROTOCOL-SHA256: {protocol_sha256}]"


def _register(created_by="OD-P3-901 (amendment); OD-P3-903 (approval)", protocol_sha256=PROTOCOL_SHA256):
    return [(6, "a" * 40, "c" * 64, "OD-P3-129 (amendment)"), (7, "b" * 40, protocol_sha256, created_by)]


def _plan_text(decisions, register):
    lines = ["# Synthetic plan", "", "## 16. Decision record", "", "### 16.1 Rows", "",
             "| ID | Decision | Source | UD |", "|---|---|---|---|"]
    lines += [f"| {code} | {decision} | synthetic | none |" for code, decision in decisions]
    lines += ["", "## 17. Protocol version register", "",
              "| Version | Commit | SHA-256 of the protocol in that commit | Created by | Date |", "|---|---|---|---|---|"]
    lines += [f"| {version} | `{commit}` | `{sha}` | {created} | synthetic |" for version, commit, sha, created in register]
    lines += ["", "## 18. After the register", ""]
    return "\n".join(lines) + "\n"


def _git(repository, *arguments):
    return subprocess.run(
        ["git", "-C", str(repository), *arguments], env={**scorer.git_environment(), **GIT_IDENTITY},
        check=True, capture_output=True,
    )


def _repository(tmp_path, decisions, register=None):
    """Create a temporary repository holding a synthetic plan and protocol at their paths, and commit them."""
    root = tmp_path / "repository"
    contents = {
        scorer.PLAN_PATH: _plan_text(decisions, register or _register()).encode("utf-8"),
        scorer.PROTOCOL_PATH: PROTOCOL_TEXT,
    }
    for relative, content in contents.items():
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
    _git(root, "init", "-q")
    _git(root, "add", "--", scorer.PLAN_PATH, scorer.PROTOCOL_PATH)
    _git(root, "commit", "-q", "-m", "synthetic plan and protocol")
    return root


def _hash_record(model, fold, salt=""):
    return {
        "status": "hashed",
        "prediction_sha256": hashlib.sha256(f"{model}-{fold}{salt}".encode("utf-8")).hexdigest(),
        "row_count": 10,
        "key_sha256": hashlib.sha256(f"keys-{fold}".encode("utf-8")).hexdigest(),
    }


def _timing_manifest(skip=None):
    entries = []
    for model in artifacts.MODELS:
        for fold in artifacts.FOLDS:
            for kind in ("u", "pilot"):
                entries.append({
                    "job": {"job_kind": kind, "model": model, "fold": fold},
                    "status": "completed",
                    "total_seconds": 1.5,
                    "child": {"stages": {"preprocessing_fit": 0.25}},
                    "prediction": _hash_record(model, fold),
                })
    kept = [entry for entry in entries if (entry["job"]["job_kind"], entry["job"]["model"], entry["job"]["fold"]) != skip]
    return {"run_id": "timing-run", "run_kind": "timing", "fold_jobs": kept}


def _check(root, code=APPROVAL_CODE, *, caller="scorer", timing=None, scoring=(), run=None):
    return scorer.approval_check(
        root, code, caller=caller, timing_manifest=_timing_manifest() if timing is None else timing,
        scoring_manifests=scoring, run_manifest=run,
    )


def test_approval_check_passes_with_s_one_filled_and_a_committed_next_approval(tmp_path):
    root = _repository(tmp_path, [S1_ROW, (APPROVAL_CODE, _approval_token())])
    outcome = _check(root)
    head = _git(root, "rev-parse", "HEAD").stdout.decode("ascii").strip()
    plan = (root / scorer.PLAN_PATH).read_bytes()
    assert outcome == {
        "status": "approved",
        "approval_code": APPROVAL_CODE,
        "run": "NEXT",
        "commit": head,
        "plan_sha256": hashlib.sha256(plan).hexdigest(),
        "protocol_sha256": PROTOCOL_SHA256,
    }
    assert _check(root, caller="launcher")["status"] == "approved"


@pytest.mark.parametrize(
    "decisions, register, reasons",
    [
        ([(APPROVAL_CODE, _approval_token())], None, ["s1-open"]),
        ([S1_ROW, (APPROVAL_CODE, _approval_token())], _register(created_by="OD-P3-904 (amendment)"), ["s1-open"]),
        ([S1_ROW], None, ["approval-missing"]),
        ([S1_ROW, (APPROVAL_CODE, "approved in words only")], None, ["approval-missing"]),
        ([S1_ROW, (APPROVAL_CODE, _approval_token()), (APPROVAL_CODE, _approval_token())], None, ["approval-ambiguous"]),
        ([S1_ROW, (APPROVAL_CODE, _approval_token() + " " + _approval_token())], None, ["approval-ambiguous"]),
        ([S1_ROW, (APPROVAL_CODE, _approval_token().replace("RUN: NEXT", "RUN NEXT"))], None, ["approval-ambiguous"]),
        ([S1_ROW, (APPROVAL_CODE, _approval_token()), ("OD-P3-906", _approval_token())], None, ["approval-ambiguous"]),
        ([S1_ROW, (APPROVAL_CODE, _approval_token()), ("OD-P3-905", f"[U-SCORING APPROVAL REVOKED: {APPROVAL_CODE}]")],
         None, ["approval-revoked"]),
        ([S1_ROW, (APPROVAL_CODE, _approval_token(protocol_sha256="d" * 64))], None, ["approval-stale"]),
        ([S1_ROW, (APPROVAL_CODE, _approval_token())], _register(protocol_sha256="d" * 64), ["approval-stale"]),
    ],
)
def test_approval_check_blocks_a_missing_ambiguous_revoked_or_stale_approval_and_an_open_s_one(
    tmp_path, decisions, register, reasons
):
    root = _repository(tmp_path, decisions, register)
    assert _check(root) == {"status": "blocked", "reasons": reasons}


@pytest.mark.parametrize("changed", [scorer.PLAN_PATH, scorer.PROTOCOL_PATH])
def test_approval_check_blocks_an_uncommitted_plan_or_protocol(tmp_path, changed):
    root = _repository(tmp_path, [S1_ROW, (APPROVAL_CODE, _approval_token())])
    path = root / changed
    committed = path.read_bytes()
    path.write_bytes(committed + b"changed\n")
    assert _check(root) == {"status": "blocked", "reasons": ["uncommitted-change"]}
    path.write_bytes(committed)
    assert _check(root)["status"] == "approved"
    assert _check(tmp_path / "no-repository") == {"status": "blocked", "reasons": ["git-command-failed"]}


def test_scorer_checks_and_reads_only_the_committed_plan_and_protocol():
    assert (scorer.PLAN_PATH, scorer.PROTOCOL_PATH) == (
        "plans/260925-roadmap-phase-0-10/execution-plan-phase-3.md",
        "plans/260925-roadmap-phase-0-10/protocol-phase-3.md",
    )
    git_calls = [
        node for node in ast.walk(_source_tree(SCORER_SOURCE))
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in {"_git", "_git_output"}
        and len(node.args) >= 2 and isinstance(node.args[1], ast.Constant)
    ]
    shown = []
    for call in (item for item in git_calls if item.args[1].value == "show"):
        target = call.args[2]
        assert isinstance(target, ast.JoinedStr) and len(target.values) == 2
        prefix, name = target.values
        shown.append((prefix.value, name.value.id))
    assert sorted(shown) == [("HEAD:", "PLAN_PATH"), ("HEAD:", "PROTOCOL_PATH")]
    diffs = [item for item in git_calls if item.args[1].value == "diff"]
    assert len(diffs) == 1
    assert [argument.value for argument in diffs[0].args[1:5]] == ["diff", "--quiet", "HEAD", "--"]


@pytest.mark.parametrize("skip", [("pilot", "lr", 3), ("u", "lightgbm", 0), ("u", "rf", 4)])
def test_approval_check_blocks_incomplete_timing_evidence(tmp_path, skip):
    root = _repository(tmp_path, [S1_ROW, (APPROVAL_CODE, _approval_token())])
    assert _check(root, timing=_timing_manifest(skip)) == {"status": "blocked", "reasons": ["timing-evidence-missing"]}


def test_approval_check_blocks_a_next_approval_that_an_earlier_run_consumed(tmp_path):
    other = ("OD-P3-906", _approval_token())
    root = _repository(tmp_path, [S1_ROW, (APPROVAL_CODE, _approval_token()), other])
    earlier = {"run_id": "earlier-run", "run_kind": "u-scoring", "approval": {"approval_code": APPROVAL_CODE}}
    consumed_other = {"run_id": "older-run", "run_kind": "u-scoring", "approval": {"approval_code": "OD-P3-906"}}
    current = {"run_id": "current-run", "run_kind": "u-scoring"}
    assert _check(root, scoring=[consumed_other])["status"] == "approved"
    assert _check(root, scoring=[consumed_other, earlier], run=current) == {
        "status": "blocked", "reasons": ["approval-consumed"],
    }
    own = {**earlier, "run_id": "current-run"}
    assert _check(root, scoring=[consumed_other, own], run=own)["status"] == "approved"


def _blocked_comparison_manifest(run_id, outcome=("hash-differs",)):
    outcomes = {scorer.job_key(model, fold): {"outcome": list(outcome)} for model in artifacts.MODELS
                for fold in artifacts.FOLDS}
    return {"run_id": run_id, "run_kind": "u-scoring",
            "u_hash_comparison": {"hash_comparison": "BLOCKED", "outcomes": outcomes}}


def test_run_approval_never_authorises_a_launch_and_cannot_yet_pass(tmp_path):
    root = _repository(tmp_path, [S1_ROW, (APPROVAL_CODE, _approval_token(run="u-scoring-run"))])
    run = _blocked_comparison_manifest("u-scoring-run")
    assert _check(root, run=run) == {"status": "blocked", "reasons": ["approval-order-not-established"]}
    assert _check(root, caller="launcher", run=run) == {
        "status": "blocked", "reasons": ["run-approval-for-launcher", "approval-order-not-established"],
    }
    assert _check(root, run=_blocked_comparison_manifest("other-run"))["reasons"] == [
        "approved-run-is-not-this-run", "approval-order-not-established",
    ]
    assert _check(root, run=_blocked_comparison_manifest("u-scoring-run", ("row-identity-mismatch",)))["reasons"] == [
        "reason-not-overridable", "approval-order-not-established",
    ]


def test_u_hash_comparison_gives_every_job_its_outcome():
    timing = _timing_manifest()
    scoring_entries = [
        {"job": {**entry["job"], "job_kind": "u_scoring"}, "prediction": dict(entry["prediction"])}
        for entry in timing["fold_jobs"] if entry["job"]["job_kind"] == "u"
    ]
    scoring = {"fold_jobs": scoring_entries}
    assert scorer.compare_u_hashes(timing, scoring, False)["hash_comparison"] == "EQUAL"
    flagged = scorer.compare_u_hashes(timing, scoring, True)
    assert flagged["hash_comparison"] == "BLOCKED"
    assert all(item["outcome"] == ["cross-version-change"] for item in flagged["outcomes"].values())
    changed = {"fold_jobs": []}
    for entry in scoring_entries:
        job = entry["job"]
        if (job["model"], job["fold"]) == ("rf", 2):
            continue
        prediction = dict(entry["prediction"])
        if (job["model"], job["fold"]) == ("lr", 1):
            prediction["prediction_sha256"] = _hash_record("lr", 1, salt="changed")["prediction_sha256"]
        if (job["model"], job["fold"]) == ("xgboost", 3):
            prediction["row_count"] = 11
        changed["fold_jobs"].append({"job": job, "prediction": prediction})
    result = scorer.compare_u_hashes(timing, changed, False)
    assert result["hash_comparison"] == "BLOCKED" and len(result["outcomes"]) == len(artifacts.MODELS) * len(artifacts.FOLDS)
    assert result["outcomes"][scorer.job_key("lr", 1)]["outcome"] == ["hash-differs"]
    assert result["outcomes"][scorer.job_key("rf", 2)]["outcome"] == ["missing-scoring-hash"]
    assert result["outcomes"][scorer.job_key("rf", 2)]["scoring_sha256"] is None
    assert result["outcomes"][scorer.job_key("xgboost", 3)]["outcome"] == ["row-identity-mismatch"]
    assert result["outcomes"][scorer.job_key("lightgbm", 4)]["outcome"] == ["EQUAL"]


def _oof():
    rng = np.random.default_rng(42)
    rows = 500
    folds = np.arange(rows) % 5
    labels = (rng.random(rows) < 0.3).astype(np.int64)
    probabilities = np.clip(0.3 * labels + 0.7 * rng.random(rows), 0.01, 0.99)
    return folds, labels, probabilities


def test_registered_metrics_are_computed_on_each_fold_and_averaged():
    folds, labels, probabilities = _oof()
    metrics = scorer.registered_metrics(folds, labels, probabilities)
    assert [item["fold"] for item in metrics["per_fold"]] == list(artifacts.FOLDS)
    for item in metrics["per_fold"]:
        rows = folds == item["fold"]
        assert item["roc_auc"] == roc_auc_score(labels[rows], probabilities[rows])
        assert item["brier_score"] == brier_score_loss(labels[rows], probabilities[rows])
        assert item["log_loss"] == log_loss(labels[rows], probabilities[rows], labels=[0, 1])
    assert metrics["mean_roc_auc"] == float(np.mean([item["roc_auc"] for item in metrics["per_fold"]]))
    with pytest.raises(ValueError):
        scorer.registered_metrics(folds[folds != 4], labels[folds != 4], probabilities[folds != 4])
    with pytest.raises(ValueError):
        scorer.registered_metrics(folds, labels, np.where(folds == 0, np.nan, probabilities))


def test_investigation_status_uses_the_registered_trigger():
    assert scorer.investigation_status(0.90) == "held"
    assert scorer.investigation_status(float(np.nextafter(0.90, 0.0))) == "not-flagged"


def _scoring_inputs(tmp_path, comparison="EQUAL"):
    """Write a timing run and a U scoring run with synthetic persisted predictions; return their directories."""
    timing_directory = tmp_path / "timing-run"
    timing_directory.mkdir()
    (timing_directory / artifacts.MANIFEST_NAME).write_bytes(artifacts.canonical_json(_timing_manifest()))
    runs = tmp_path / "scoring-runs"
    directory = runs / "u-scoring-run"
    directory.mkdir(parents=True)
    folds, labels, probabilities = _oof()
    path = directory / artifacts.OOF_PREDICTIONS_NAME
    pd.DataFrame(
        {"fold": folds, "row_position": np.arange(folds.size), "label": labels, "probability": probabilities}
    ).to_parquet(path, index=False)
    manifest = {
        "run_id": "u-scoring-run",
        "run_kind": "u-scoring",
        "u_hash_comparison": {"hash_comparison": comparison, "outcomes": {}},
        "artifacts": {artifacts.OOF_PREDICTIONS_NAME: artifacts.file_sha256(path)},
    }
    (directory / artifacts.MANIFEST_NAME).write_bytes(artifacts.canonical_json(manifest))
    return timing_directory, runs, directory


def _score(root, timing_directory, runs, directory):
    return scorer.main([
        "--repository-root", str(root), "--approval-code", APPROVAL_CODE, "--run-directory", str(directory),
        "--timing-run-directory", str(timing_directory), "--scoring-runs-directory", str(runs),
    ])


def test_scoring_command_scores_an_approved_run_with_the_registered_metrics(tmp_path, capsys):
    root = _repository(tmp_path, [S1_ROW, (APPROVAL_CODE, _approval_token())])
    timing_directory, runs, directory = _scoring_inputs(tmp_path)
    assert _score(root, timing_directory, runs, directory) == 0
    assert capsys.readouterr().out == "SCORED\n"
    scores = json.loads((directory / scorer.SCORES_NAME).read_bytes())
    folds, labels, probabilities = _oof()
    assert scores["per_fold"] == scorer.registered_metrics(folds, labels, probabilities)["per_fold"]
    assert scores["approval"]["approval_code"] == APPROVAL_CODE and scores["approval"]["status"] == "approved"
    assert scores["dec060_status"] == scorer.investigation_status(scores["mean_roc_auc"])


@pytest.mark.parametrize("problem", ["s1-open", "comparison-not-equal", "predictions-missing-or-changed"])
def test_scoring_command_refuses_with_exit_status_two_and_writes_no_scores(tmp_path, capsys, problem):
    decisions = [(APPROVAL_CODE, _approval_token())] if problem == "s1-open" else [S1_ROW, (APPROVAL_CODE, _approval_token())]
    root = _repository(tmp_path, decisions)
    timing_directory, runs, directory = _scoring_inputs(
        tmp_path, comparison="BLOCKED" if problem == "comparison-not-equal" else "EQUAL"
    )
    if problem == "predictions-missing-or-changed":
        pd.DataFrame({"fold": [0], "row_position": [0], "label": [1], "probability": [0.5]}).to_parquet(
            directory / artifacts.OOF_PREDICTIONS_NAME, index=False
        )
    assert _score(root, timing_directory, runs, directory) == 2
    assert capsys.readouterr().out == f"BLOCKED: {problem}\n"
    assert not (directory / scorer.SCORES_NAME).exists()
