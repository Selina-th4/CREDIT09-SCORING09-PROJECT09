"""Synthetic tests of the runner's stops: constant LR predictors and the accepted-case list, the storage check after
each fold-job, the clipped-predictor record and the pinned hash of the Development identifiers."""

import ast
import hashlib
import json
import sys
import types
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from sklearn.linear_model import LogisticRegression

# Import src from the tree that holds this file, ahead of anything else on sys.path.
TREE_ROOT = Path(__file__).resolve().parents[1]
if sys.path[:1] != [str(TREE_ROOT)]:
    sys.path.insert(0, str(TREE_ROOT))

from src.models import artifacts, runner  # noqa: E402
from src.models import pipeline_common as common  # noqa: E402

MODELS_DIRECTORY = TREE_ROOT / "src" / "models"
FIT_PATH_SOURCES = [MODELS_DIRECTORY / "fold_procedure.py", MODELS_DIRECTORY / "runner.py"]

KEY = common.KEY_COLUMN
LABEL = common.LABEL_COLUMN
CONSTANT = "FLAG_CONSTANT"
NUMERIC = ["AMT_INCOME_TOTAL", "FLAG_PHONE", CONSTANT, *common.CLIPPED_PREDICTORS]
STRING = ["NAME_CONTRACT_TYPE"]
ELIGIBLE = NUMERIC + STRING
DEVELOPMENT_ROWS = 600
FIRST_IDENTIFIER = 100000
ROW = "OD33-7"
PIN = "a" * 64
SPLIT_FILE_BYTES = b"synthetic split file\n"
RUN_METADATA = {
    "run_id": "synthetic-run",
    "code_commit": "f" * 40,
    "protocol_version": 7,
    "protocol_sha256": "e" * 64,
    "inputs": {"development": "synthetic"},
}


def _development(constant=None):
    """Return synthetic Development rows and their outer folds.

    ``constant`` makes the constant predictor all 1 or entirely missing in every row; otherwise it is binary. The
    mean update-day predictor is all 0, a constant that never blocks.
    """
    rng = np.random.default_rng(42)
    income = rng.normal(0.0, 1.0, DEVELOPMENT_ROWS)
    frame = pd.DataFrame(
        {
            KEY: np.arange(FIRST_IDENTIFIER, FIRST_IDENTIFIER + DEVELOPMENT_ROWS, dtype=np.int64),
            "AMT_INCOME_TOTAL": income,
            "FLAG_PHONE": (rng.random(DEVELOPMENT_ROWS) < 0.3).astype(np.float64),
            CONSTANT: (rng.random(DEVELOPMENT_ROWS) < 0.5).astype(np.float64),
            "BUR_DAYS_CREDIT_UPDATE_MAX": rng.normal(-100.0, 50.0, DEVELOPMENT_ROWS),
            "BUR_DAYS_CREDIT_UPDATE_MEAN": np.zeros(DEVELOPMENT_ROWS),
            "BUR_DAYS_CREDIT_UPDATE_MIN": rng.normal(-300.0, 80.0, DEVELOPMENT_ROWS),
            "NAME_CONTRACT_TYPE": rng.choice(
                np.array(["Cash loans", "Revolving loans"], dtype=object), DEVELOPMENT_ROWS, p=[0.7, 0.3]
            ),
        }
    )
    if constant == common.ALL_ONE:
        frame[CONSTANT] = 1.0
    elif constant == common.ALL_MISSING:
        frame[CONSTANT] = np.nan
    logits = -1.5 + 1.2 * income + rng.normal(0.0, 1.0, DEVELOPMENT_ROWS)
    frame[LABEL] = (rng.random(DEVELOPMENT_ROWS) < 1.0 / (1.0 + np.exp(-logits))).astype(np.int64)
    folds = rng.permutation(np.arange(DEVELOPMENT_ROWS) % 5)
    return frame, folds


def _fold_data(constant=None):
    development, folds = _development(constant)
    return {0: runner.split_fold(development, folds, 0)}


def _configurations():
    predictors = {"numeric_predictors": NUMERIC, "string_predictors": STRING, "eligible_predictors": ELIGIBLE,
                  "excluded_sources": []}
    return {"U": predictors, "pilot": predictors}


def _job(job_kind, model, configuration="U", fold=0, **fields):
    return {"job_kind": job_kind, "model": model, "configuration": configuration, "fold": fold, **fields}


def _spec(model, job_kind="u", accepted_cases=()):
    return runner.fold_job_spec(
        _job(job_kind, model), _configurations(), Path("unused-run-directory"), accepted_cases=accepted_cases
    )


def _accepted(case, **changes):
    return {"model": "lr", "fold": 0, "predictor": CONSTANT, "case": case, "row": ROW, **changes}


def _run(tmp_path, jobs, data, **options):
    return runner.run_fold_jobs(
        jobs, _configurations(), data, tmp_path / "run", run_metadata=RUN_METADATA, code_root=TREE_ROOT, **options
    )


@pytest.mark.parametrize("case", [common.ALL_ONE, common.ALL_MISSING])
def test_lr_fold_job_with_an_all_one_or_missing_predictor_is_blocked_before_the_estimator_fit(monkeypatch, case):
    def refuse(*args, **kwargs):
        raise AssertionError("the estimator was fitted")

    monkeypatch.setattr(LogisticRegression, "fit", refuse)
    fold = _fold_data(case)[0]
    result = runner.fit_fold_job(_spec("lr"), fold.train, fold.valid)
    record = result.record
    assert result.predictions is None
    assert (record["status"], record["reasons"]) == ("blocked", [runner.BLOCKED_CASE])
    assert record["blocking_cases"] == [{"predictor": CONSTANT, "case": case, "accepted_row": None}]
    assert record["estimator_fit_calls"] == 0 and record["stages"]["main_fit"] is None
    assert record["binary_classification"][CONSTANT] == case


@pytest.mark.parametrize("case", [common.ALL_ONE, common.ALL_MISSING])
def test_listed_case_lets_the_lr_fold_job_run_and_is_recorded_with_its_row(case):
    fold = _fold_data(case)[0]
    result = runner.fit_fold_job(_spec("lr", accepted_cases=[_accepted(case)]), fold.train, fold.valid)
    record = result.record
    assert record["status"] == "completed" and result.predictions is not None
    assert record["blocking_cases"] == [{"predictor": CONSTANT, "case": case, "accepted_row": ROW}]
    assert record["estimator_fit_calls"] == 1


@pytest.mark.parametrize(
    "changes",
    [{"predictor": "FLAG_PHONE"}, {"fold": 1}, {"case": common.ALL_MISSING}],
)
def test_case_outside_the_accepted_list_stays_blocked(changes):
    fold = _fold_data(common.ALL_ONE)[0]
    spec = _spec("lr", accepted_cases=[_accepted(common.ALL_ONE, **changes)])
    result = runner.fit_fold_job(spec, fold.train, fold.valid)
    assert (result.record["status"], result.record["reasons"]) == ("blocked", [runner.BLOCKED_CASE])
    assert result.record["blocking_cases"] == [{"predictor": CONSTANT, "case": common.ALL_ONE, "accepted_row": None}]


def test_only_the_lr_branch_blocks_on_a_constant_predictor():
    fold = _fold_data(common.ALL_ONE)[0]
    record = runner.fit_fold_job(_spec("rf"), fold.train, fold.valid).record
    assert record["status"] == "completed" and record["blocking_cases"] is None


def test_blocked_lr_fold_job_halts_the_run(tmp_path):
    manifest = _run(tmp_path, [_job("u", "lr"), _job("u_rerun", "lr")], _fold_data(common.ALL_ONE))
    assert len(manifest["fold_jobs"]) == 1 and manifest["halted"] is True
    entry = manifest["fold_jobs"][0]
    assert (entry["status"], entry["reasons"], entry["exit_code"]) == ("blocked", [runner.BLOCKED_CASE], 0)
    assert entry["prediction"] is None
    assert entry["child"]["blocking_cases"] == [{"predictor": CONSTANT, "case": common.ALL_ONE, "accepted_row": None}]
    assert manifest["accepted_cases"] == [] and manifest["storage_violations"] == []


def test_run_with_the_accepted_case_list_records_each_listed_case(tmp_path):
    accepted = [_accepted(common.ALL_ONE)]
    manifest = _run(
        tmp_path, [_job("u", "lr"), _job("u_rerun", "lr")], _fold_data(common.ALL_ONE), accepted_cases=accepted
    )
    assert [entry["status"] for entry in manifest["fold_jobs"]] == ["completed", "completed"]
    assert manifest["halted"] is False and manifest["accepted_cases"] == accepted
    for entry in manifest["fold_jobs"]:
        assert entry["child"]["blocking_cases"] == [
            {"predictor": CONSTANT, "case": common.ALL_ONE, "accepted_row": ROW}
        ]
    assert manifest["u_rerun_comparisons"][0]["comparison"] == "EQUAL"


def test_accepted_case_list_file_is_refused_unless_its_sha256_matches(tmp_path):
    entries = [_accepted(common.ALL_ONE), _accepted(common.ALL_MISSING, fold=3, predictor="FLAG_PHONE", row="OD33-12")]
    data = json.dumps(entries).encode("utf-8")
    path = tmp_path / "accepted-cases.json"
    path.write_bytes(data)
    assert runner.load_accepted_cases(path, hashlib.sha256(data).hexdigest()) == entries
    with pytest.raises(ValueError):
        runner.load_accepted_cases(path, hashlib.sha256(data + b"\n").hexdigest())


@pytest.mark.parametrize(
    "entries",
    [
        {"model": "lr"},
        [_accepted(common.ALL_ONE, model="rf")],
        [_accepted(common.ALL_ONE, fold=5)],
        [_accepted(common.ALL_ONE, fold=True)],
        [_accepted(common.ALL_ZERO)],
        [_accepted(common.ALL_ONE, row="OD-P3-1")],
        [_accepted(common.ALL_ONE, row="OD33-07")],
        [{**_accepted(common.ALL_ONE), "note": "extra"}],
        [_accepted(common.ALL_ONE), _accepted(common.ALL_MISSING)],
    ],
)
def test_malformed_accepted_case_list_is_refused_before_any_fold_job(tmp_path, entries):
    with pytest.raises(ValueError):
        runner.check_accepted_cases(entries)
    with pytest.raises(ValueError):
        _run(tmp_path, [_job("u", "lr")], _fold_data(), accepted_cases=entries)
    assert not (tmp_path / "run").exists()


def test_lr_fold_job_records_the_class_of_each_clipped_predictor():
    fold = _fold_data()[0]
    record = runner.fit_fold_job(_spec("lr"), fold.train, fold.valid).record
    assert record["status"] == "completed"
    assert record["clipped_predictor_classes"] == {
        "BUR_DAYS_CREDIT_UPDATE_MAX": common.CONTINUOUS,
        "BUR_DAYS_CREDIT_UPDATE_MEAN": common.ALL_ZERO,
        "BUR_DAYS_CREDIT_UPDATE_MIN": common.CONTINUOUS,
    }
    assert record["blocking_cases"] == []
    rf_record = runner.fit_fold_job(_spec("rf"), fold.train, fold.valid).record
    assert rf_record["clipped_predictor_classes"] is None


def _fake_run_fold_job(stray=None):
    """Return a stand-in for ``runner.run_fold_job`` that completes each job and, if asked, leaves a stray path."""

    def run_fold_job(spec, fold_data, *, code_root, work_directory, **options):
        if stray is not None:
            path = Path(work_directory).parent / stray
            if stray.endswith("/"):
                path.mkdir(exist_ok=True)
            else:
                path.write_bytes(b"stray")
        entry = {"job": {field: spec[field] for field in runner.JOB_SUMMARY_FIELDS}, "status": "completed",
                 "reasons": [], "child": None, "prediction": None}
        return runner.FoldJobOutcome(status="completed", entry=entry, values=None)

    return run_fold_job


@pytest.mark.parametrize("stray, listed", [("predictions.parquet", "predictions.parquet"), ("fold-0/", "fold-0")])
def test_storage_violation_after_a_fold_job_blocks_it_and_halts_the_run(monkeypatch, tmp_path, stray, listed):
    monkeypatch.setattr(runner, "run_fold_job", _fake_run_fold_job(stray))
    jobs = [_job("pilot", "lr", "pilot"), _job("pilot", "rf", "pilot")]
    manifest = _run(tmp_path, jobs, _fold_data())
    assert len(manifest["fold_jobs"]) == 1 and manifest["halted"] is True
    entry = manifest["fold_jobs"][0]
    assert (entry["status"], entry["reasons"]) == ("blocked", [runner.STORAGE_VIOLATION])
    assert manifest["storage_violations"] == [listed]
    lines = (tmp_path / "run" / artifacts.FOLD_JOB_LOG_NAME).read_bytes().splitlines()
    assert [json.loads(line)["status"] for line in lines] == ["blocked"]


def test_storage_check_after_each_fold_job_lets_a_clean_run_finish(monkeypatch, tmp_path):
    monkeypatch.setattr(runner, "run_fold_job", _fake_run_fold_job())
    jobs = [_job("pilot", "lr", "pilot"), _job("pilot", "rf", "pilot")]
    manifest = _run(tmp_path, jobs, _fold_data())
    assert [entry["status"] for entry in manifest["fold_jobs"]] == ["completed", "completed"]
    assert manifest["halted"] is False and manifest["storage_violations"] == []


def test_identifier_hash_ignores_the_order_of_the_identifiers():
    pin = runner.development_identifiers_sha256([5, 3, 9])
    assert runner.development_identifiers_sha256([9, 5, 3]) == pin
    assert runner.check_development_identifier_hash(np.array([9, 3, 5]), pin, PIN, PIN) == []


def test_identifier_hash_differs_when_one_identifier_changes():
    pin = runner.development_identifiers_sha256([5, 3, 9])
    assert runner.development_identifiers_sha256([5, 3, 10]) != pin
    assert runner.check_development_identifier_hash([5, 3, 10], pin, PIN, PIN) == [
        "development-identifiers-hash-differs-from-its-pin"
    ]
    assert runner.check_development_identifier_hash([5, 3, 9], pin, "b" * 64, PIN) == [
        "split-file-hash-differs-from-its-pin"
    ]


def test_repeated_identifier_is_refused_before_any_hashing(monkeypatch):
    def refuse(*args, **kwargs):
        raise AssertionError("the identifiers were hashed")

    monkeypatch.setattr(runner, "hashlib", types.SimpleNamespace(sha256=refuse))
    assert runner.check_development_identifier_hash([5, 3, 3], "0" * 64, PIN, PIN) == ["repeated-loaded-identifier"]
    with pytest.raises(ValueError):
        runner.development_identifiers_bytes([5, 3, 3])
    with pytest.raises(ValueError):
        runner.development_identifiers_sha256(np.array([5, 3, 3]))


def test_identifier_bytes_and_hash_of_a_known_answer():
    assert runner.development_identifiers_bytes([3, 1, 2]) == b"1\n2\n3\n"
    assert runner.development_identifiers_sha256([3, 1, 2]) == hashlib.sha256(b"1\n2\n3\n").hexdigest()


def test_identifiers_are_sorted_as_numbers_not_as_decimal_strings():
    assert runner.development_identifiers_bytes([10, 9, 100]) == b"9\n10\n100\n"
    assert runner.development_identifiers_sha256([10, 9, 100]) == hashlib.sha256(b"9\n10\n100\n").hexdigest()


def test_numpy_and_python_integers_give_the_same_identifier_hash():
    values = [100002, 100000, 100001]
    digest = runner.development_identifiers_sha256(values)
    assert runner.development_identifiers_sha256(np.array(values, dtype=np.int64)) == digest
    assert runner.development_identifiers_sha256([np.int64(value) for value in values]) == digest


def _loaded_development():
    """Return synthetic Development rows in the form the loader is assumed to return, and their folds."""
    development, folds = _development()
    return development.assign(**{runner.FOLD_COLUMN: folds}), folds


def _stand_in(monkeypatch, returned):
    """Put in-memory stand-ins of the pipeline package and its split module in place, so that neither real module is
    imported; return the calls of the stand-in loader."""
    calls = []

    def load_development(*args, **kwargs):
        calls.append((args, kwargs))
        return returned

    splits = types.ModuleType("src.pipeline.splits")
    splits.load_development = load_development
    package = types.ModuleType("src.pipeline")
    package.__path__ = []
    package.splits = splits
    monkeypatch.setitem(sys.modules, "src.pipeline", package)
    monkeypatch.setitem(sys.modules, "src.pipeline.splits", splits)
    return calls


def _load(monkeypatch, tmp_path, returned, **references):
    """Load through the stand-in of the split module; return the result, the loader calls and the split file."""
    split_file = tmp_path / "split-file.json"
    split_file.write_bytes(SPLIT_FILE_BYTES)
    calls = _stand_in(monkeypatch, returned)
    result = runner.load_development_rows(str(split_file), _configurations(), **references)
    return result, calls, split_file


def _split_pin():
    return {"pinned_split_file_sha256": hashlib.sha256(SPLIT_FILE_BYTES).hexdigest()}


def test_rows_of_the_assumed_form_pass_the_pinned_identifier_hash(monkeypatch, tmp_path):
    loaded, folds = _loaded_development()
    pin = runner.development_identifiers_sha256(loaded[KEY].to_numpy())
    result, calls, split_file = _load(monkeypatch, tmp_path, loaded, pinned_identifiers_sha256=pin, **_split_pin())
    assert calls == [((split_file,), {})] and isinstance(calls[0][0][0], Path)
    assert (result.status, result.reasons) == ("loaded", [])
    pd.testing.assert_frame_equal(result.development, loaded[[KEY, LABEL, *NUMERIC, *STRING]])
    np.testing.assert_array_equal(result.folds, folds)


def test_rows_whose_identifiers_differ_from_the_pinned_hash_are_refused(monkeypatch, tmp_path):
    loaded, _ = _loaded_development()
    pin = runner.development_identifiers_sha256(loaded[KEY].to_numpy()[1:])
    result, calls, _ = _load(monkeypatch, tmp_path, loaded, pinned_identifiers_sha256=pin, **_split_pin())
    assert len(calls) == 1
    assert (result.status, result.reasons) == ("blocked", ["development-identifiers-hash-differs-from-its-pin"])
    assert result.development is None and result.folds is None


def test_rows_with_a_repeated_identifier_are_refused_before_hashing(monkeypatch, tmp_path):
    loaded, _ = _loaded_development()
    repeated = pd.concat([loaded, loaded.iloc[[0]]], ignore_index=True)
    pin = runner.development_identifiers_sha256(loaded[KEY].to_numpy())
    result, _, _ = _load(monkeypatch, tmp_path, repeated, pinned_identifiers_sha256=pin, **_split_pin())
    assert (result.status, result.reasons) == ("blocked", ["repeated-loaded-identifier"])


@pytest.mark.parametrize(
    "references",
    [
        {"pinned_split_file_sha256": PIN},
        {"pinned_split_file_sha256": PIN, "pinned_identifiers_sha256": PIN, "feature_table_identifiers": [1, 2]},
        {"pinned_identifiers_sha256": PIN},
    ],
)
def test_loader_is_never_called_without_one_identifier_reference_and_the_split_pin(monkeypatch, tmp_path, references):
    loaded, _ = _loaded_development()
    split_file = tmp_path / "split-file.json"
    split_file.write_bytes(SPLIT_FILE_BYTES)
    calls = _stand_in(monkeypatch, loaded)
    with pytest.raises(ValueError):
        runner.load_development_rows(str(split_file), _configurations(), **references)
    assert calls == []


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
    return words


@pytest.mark.parametrize("path", FIT_PATH_SOURCES)
def test_fit_path_code_imports_only_the_split_loader_and_names_no_seal_function(path):
    tree = ast.parse(path.read_text(encoding="utf-8"))
    imported = _imported_modules(tree)
    pipeline_modules = {name for name in imported if name == "src.pipeline" or name.startswith("src.pipeline.")}
    assert pipeline_modules <= {"src.pipeline", "src.pipeline.splits"}
    assert not any(name == "src.loading" or name.startswith("src.loading.") for name in imported)
    assert not [word for word in _words(tree) if "seal" in word.lower() or "holdout" in word.lower()]
    strings = [node.value for node in ast.walk(tree) if isinstance(node, ast.Constant) and isinstance(node.value, str)]
    assert not [value for value in strings if "data/" in value or "artifacts/" in value]
