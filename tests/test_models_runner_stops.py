"""Synthetic tests of the runner's stops: constant LR predictors and the accepted-case list, the storage check after
each fold-job, the clipped-predictor record, the pinned hash of the Development identifiers, the read of the pinned
feature table and the record of their checks, the inputs that the two stages share and the launcher's answer to an
argument error."""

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
RUNNER_SOURCE = MODELS_DIRECTORY / "runner.py"
NEW_CODE_SOURCES = [
    MODELS_DIRECTORY / name for name in ("fold_procedure.py", "runner.py", "scorer.py", "artifacts.py", "run_report.py")
]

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
# The only data paths that the new code may name: the two Development inputs of the runner.
DEVELOPMENT_INPUT_PATHS = ["artifacts/splits.json", "data/processed/feature_table.parquet"]
FEATURE_TABLE_PIN = "7" * 64
LOADED_CHECKS = {"split_file_check": "equal", "identifier_check": "equal", "feature_table_check": "equal",
                 "feature_identifiers_check": "equal"}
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
    spec = _spec("lr", accepted_cases=[{**_accepted(common.ALL_ONE), **changes}])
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


def _inputs():
    """Return synthetic Development rows, the membership that the split loader is assumed to return for them (the key
    and the outer fold of each row), their folds and the pinned hash of their identifiers."""
    development, folds = _development()
    membership = pd.DataFrame({KEY: development[KEY].to_numpy(), runner.FOLD_COLUMN: folds.astype(np.int64)})
    return development, membership, folds, runner.development_identifiers_sha256(development[KEY].to_numpy())


def _stand_in(monkeypatch, returned, during=None):
    """Put in-memory stand-ins of the pipeline package and its split module in place, so that neither real module is
    imported; return the calls of the stand-in loader, which runs ``during`` with its arguments when it is given."""
    calls = []

    def load_development(*args, **kwargs):
        calls.append((args, kwargs))
        if during is not None:
            during(*args)
        return returned

    splits = types.ModuleType("src.pipeline.splits")
    splits.load_development = load_development
    package = types.ModuleType("src.pipeline")
    package.__path__ = []
    package.splits = splits
    monkeypatch.setitem(sys.modules, "src.pipeline", package)
    monkeypatch.setitem(sys.modules, "src.pipeline.splits", splits)
    return calls


def _write_inputs(root, feature_rows):
    """Write a synthetic split file and ``feature_rows`` as the feature table under ``root``; return their pins."""
    split_file = root / runner.SPLIT_FILE_PATH
    split_file.parent.mkdir(parents=True, exist_ok=True)
    split_file.write_bytes(SPLIT_FILE_BYTES)
    table = root / runner.FEATURE_TABLE_PATH
    table.parent.mkdir(parents=True, exist_ok=True)
    feature_rows.to_parquet(table, index=False)
    return {"pinned_split_file_sha256": hashlib.sha256(SPLIT_FILE_BYTES).hexdigest(),
            "pinned_feature_table_sha256": artifacts.file_sha256(table)}


def _load(monkeypatch, tmp_path, returned, feature_rows=None, **references):
    """Load through the stand-in of the split module from synthetic inputs under ``tmp_path``; return the result and
    the loader calls. ``references`` add the identifier pin and replace the pins of the written files."""
    pins = _write_inputs(tmp_path, _development()[0] if feature_rows is None else feature_rows)
    calls = _stand_in(monkeypatch, returned)
    result = runner.load_development_rows(tmp_path, _configurations(), **{**pins, **references})
    return result, calls


def test_rows_joined_from_the_membership_and_the_feature_table_pass_their_checks(monkeypatch, tmp_path):
    development, membership, folds, pin = _inputs()
    shuffled = development.sample(frac=1.0, random_state=7)
    result, calls = _load(monkeypatch, tmp_path, membership, shuffled, pinned_identifiers_sha256=pin)
    assert calls == [((tmp_path,), {})] and isinstance(calls[0][0][0], Path)
    assert (result.status, result.reasons) == ("loaded", [])
    # The string dtype that a Parquet round trip gives depends on the pandas version; the loader checks the dtypes.
    pd.testing.assert_frame_equal(result.development, development[[KEY, LABEL, *NUMERIC, *STRING]], check_dtype=False)
    np.testing.assert_array_equal(result.folds, folds)
    assert result.checks == LOADED_CHECKS


def test_rows_whose_identifiers_differ_from_the_pinned_hash_are_refused(monkeypatch, tmp_path):
    development, membership, _, _ = _inputs()
    pin = runner.development_identifiers_sha256(development[KEY].to_numpy()[1:])
    result, calls = _load(monkeypatch, tmp_path, membership, pinned_identifiers_sha256=pin)
    assert len(calls) == 1
    assert (result.status, result.reasons) == ("blocked", ["development-identifiers-hash-differs-from-its-pin"])
    assert result.development is None and result.folds is None


def test_rows_with_a_repeated_identifier_are_refused_before_hashing(monkeypatch, tmp_path):
    _, membership, _, pin = _inputs()
    repeated = pd.concat([membership, membership.iloc[[0]]], ignore_index=True)
    result, _ = _load(monkeypatch, tmp_path, repeated, pinned_identifiers_sha256=pin)
    assert (result.status, result.reasons) == ("blocked", ["repeated-loaded-identifier"])


@pytest.mark.parametrize(
    "missing", ["pinned_split_file_sha256", "pinned_identifiers_sha256", "pinned_feature_table_sha256"]
)
def test_loader_is_never_called_without_the_three_pins(monkeypatch, tmp_path, missing):
    _, membership, _, _ = _inputs()
    calls = _stand_in(monkeypatch, membership)
    pins = {"pinned_split_file_sha256": PIN, "pinned_identifiers_sha256": PIN, "pinned_feature_table_sha256": PIN}
    with pytest.raises(ValueError):
        runner.load_development_rows(tmp_path, _configurations(), **{**pins, missing: None})
    assert calls == []


def test_split_file_that_differs_from_its_pin_is_refused_before_the_loader_is_called(monkeypatch, tmp_path):
    _, membership, _, pin = _inputs()
    result, calls = _load(monkeypatch, tmp_path, membership, pinned_identifiers_sha256=pin, pinned_split_file_sha256=PIN)
    assert calls == []
    assert (result.status, result.reasons) == ("blocked", ["split-file-hash-differs-from-its-pin"])
    assert result.checks == {"split_file_check": "different"}


def test_split_file_that_changes_during_the_call_is_refused(monkeypatch, tmp_path):
    development, membership, _, pin = _inputs()
    pins = _write_inputs(tmp_path, development)
    _stand_in(monkeypatch, membership, during=lambda root: (root / runner.SPLIT_FILE_PATH).write_bytes(b"changed\n"))
    result = runner.load_development_rows(tmp_path, _configurations(), pinned_identifiers_sha256=pin, **pins)
    assert (result.status, result.reasons) == ("blocked", ["split-file-hash-differs-from-its-pin"])
    assert result.checks == {"split_file_check": "different", "identifier_check": "equal"}


def test_feature_table_that_differs_from_its_pin_is_never_parsed(monkeypatch, tmp_path):
    development, membership, _, pin = _inputs()
    pins = _write_inputs(tmp_path, development)
    _stand_in(monkeypatch, membership)

    def refuse(*args, **kwargs):
        raise AssertionError("the feature table was parsed")

    monkeypatch.setattr(runner.pq, "ParquetFile", refuse)
    references = {**pins, "pinned_identifiers_sha256": pin, "pinned_feature_table_sha256": PIN}
    result = runner.load_development_rows(tmp_path, _configurations(), **references)
    assert (result.status, result.reasons) == ("blocked", ["feature-table-hash-differs-from-its-pin"])
    assert result.checks == {"split_file_check": "equal", "identifier_check": "equal",
                             "feature_table_check": "different"}
    assert result.development is None and result.folds is None


@pytest.mark.parametrize(
    "change, reason",
    [
        (lambda rows: pd.concat([rows, rows.iloc[[0]].assign(**{KEY: FIRST_IDENTIFIER - 1})], ignore_index=True),
         "feature-table-identifier-outside-the-split"),
        (lambda rows: rows.iloc[1:], "loaded-identifier-missing-from-the-feature-table"),
        (lambda rows: pd.concat([rows, rows.iloc[[0]]], ignore_index=True), "repeated-feature-table-identifier"),
    ],
)
def test_feature_rows_whose_identifiers_differ_from_the_membership_are_refused(monkeypatch, tmp_path, change, reason):
    development, membership, _, pin = _inputs()
    result, _ = _load(monkeypatch, tmp_path, membership, change(development), pinned_identifiers_sha256=pin)
    assert (result.status, result.reasons) == ("blocked", [reason])
    assert result.checks["feature_identifiers_check"] == "different"
    assert result.development is None and result.folds is None


def test_feature_table_without_a_needed_column_is_refused(monkeypatch, tmp_path):
    development, membership, _, pin = _inputs()
    rows = development.drop(columns=["NAME_CONTRACT_TYPE"])
    result, _ = _load(monkeypatch, tmp_path, membership, rows, pinned_identifiers_sha256=pin)
    assert (result.status, result.reasons) == ("blocked", ["feature-table-column-missing"])
    assert result.checks == {"split_file_check": "equal", "identifier_check": "equal", "feature_table_check": "equal"}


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


@pytest.mark.parametrize("path", NEW_CODE_SOURCES)
def test_new_code_imports_only_the_split_loader_and_names_no_seal_function(path):
    tree = ast.parse(path.read_text(encoding="utf-8"))
    imported = _imported_modules(tree)
    pipeline_modules = {name for name in imported if name == "src.pipeline" or name.startswith("src.pipeline.")}
    assert pipeline_modules <= {"src.pipeline", "src.pipeline.splits"}
    assert not any(name == "src.loading" or name.startswith("src.loading.") for name in imported)
    assert not [word for word in _words(tree) if "seal" in word.lower() or "holdout" in word.lower()]
    strings = [node.value for node in ast.walk(tree) if isinstance(node, ast.Constant) and isinstance(node.value, str)]
    named = sorted(value for value in strings if "data/" in value or "artifacts/" in value)
    assert named == (DEVELOPMENT_INPUT_PATHS if path == RUNNER_SOURCE else [])


def test_launchers_give_the_loader_the_pinned_hash_and_never_the_identifier_set():
    tree = ast.parse(RUNNER_SOURCE.read_text(encoding="utf-8"))
    calls = [
        node for node in ast.walk(tree)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "load_development_rows"
    ]
    assert calls
    for call in calls:
        keywords = {keyword.arg for keyword in call.keywords}
        assert len(call.args) == 2 and "feature_table_identifiers" not in keywords
        assert keywords == {"pinned_split_file_sha256", "pinned_identifiers_sha256", "pinned_feature_table_sha256"}


PINNED_IDENTIFIERS = hashlib.sha256(b"synthetic pinned identifiers").hexdigest()
COMMIT = "c" * 40


def _stage_arguments(tmp_path, command="timing-stage-1", extra=(), **changes):
    configuration = _configurations()["U"]
    data = json.dumps(configuration).encode("utf-8")
    configuration_path = tmp_path / "configuration-d.json"
    configuration_path.write_bytes(data)
    values = {
        "--repository-root": str(tmp_path),
        "--split-file": str(tmp_path / runner.SPLIT_FILE_PATH),
        "--pinned-split-file-sha256": "1" * 64,
        "--feature-table": str(tmp_path / runner.FEATURE_TABLE_PATH),
        "--pinned-feature-table-sha256": FEATURE_TABLE_PIN,
        "--pinned-identifiers-sha256": PINNED_IDENTIFIERS,
        "--pinned-identifiers-source-sha256": "2" * 64,
        "--configuration-file": str(configuration_path),
        "--configuration-sha256": hashlib.sha256(data).hexdigest(),
        "--artifacts-root": str(tmp_path / "artifacts"),
        "--run-id": "step33-timing-01",
        "--code-commit": "f" * 40,
        "--protocol-version": "7",
        "--protocol-sha256": "e" * 64,
        **changes,
    }
    return [command, *[item for pair in values.items() for item in pair], *extra]


def _loaded():
    development, folds = _development()
    columns = [KEY, LABEL, *NUMERIC, *STRING]
    return runner.DevelopmentLoad(status="loaded", reasons=[], development=development[columns], folds=folds,
                                  split_file_sha256="1" * 64, feature_table_sha256=FEATURE_TABLE_PIN,
                                  checks=LOADED_CHECKS)


def _completed_run_fold_job(spec, fold_data, *, code_root, work_directory, **options):
    """Complete each job in memory; a U job and its re-run give the same predictions."""
    values = 0.2 + 0.6 * (fold_data.valid_positions % 7) / 7.0
    entry = {"job": {field: spec[field] for field in runner.JOB_SUMMARY_FIELDS}, "status": "completed",
             "reasons": [], "child": None, "prediction": runner.prediction_hash(fold_data.valid_positions, values)}
    return runner.FoldJobOutcome(status="completed", entry=entry, values=values)


def _refuse_loading(*args, **kwargs):
    raise AssertionError("rows were loaded")


def _accepted_list(tmp_path):
    entries = [_accepted(common.ALL_ONE)]
    data = json.dumps(entries).encode("utf-8")
    path = tmp_path / "accepted-cases.json"
    path.write_bytes(data)
    return entries, path, hashlib.sha256(data).hexdigest()


@pytest.mark.parametrize(
    "changes, extra",
    [
        ({"--run-id": "step33-uscoring-01"}, ()),
        ({"--pinned-identifiers-sha256": "ABC"}, ()),
        ({"--pinned-identifiers-source-sha256": "2" * 63}, ()),
        ({"--configuration-sha256": "0" * 64}, ()),
        ({"--code-commit": "abc"}, ()),
        ({}, ("--acceptance", "abc", ROW)),
        ({}, ("--acceptance", COMMIT, "OD-P3-1")),
        ({"--pinned-feature-table-sha256": "7" * 63}, ()),
        ({"--repository-root": "missing-repository-root"}, ()),
        ({"--split-file": "elsewhere/splits.json"}, ()),
        ({"--feature-table": "elsewhere/feature_table.parquet"}, ()),
    ],
)
def test_timing_launcher_refuses_a_malformed_input_before_any_load(monkeypatch, tmp_path, capsys, changes, extra):
    monkeypatch.setattr(runner, "load_development_rows", _refuse_loading)
    assert runner.main(_stage_arguments(tmp_path, extra=extra, **changes)) == 2
    assert capsys.readouterr().out.startswith("REFUSED: ")
    assert not (tmp_path / "artifacts").exists()


def test_timing_launcher_refuses_an_accepted_case_list_without_its_hash_or_its_acceptance(monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(runner, "load_development_rows", _refuse_loading)
    _, path, digest = _accepted_list(tmp_path)
    for extra in (("--accepted-cases", str(path)), ("--accepted-cases", str(path), "--accepted-cases-sha256", digest),
                  ("--accepted-cases", str(path), "--accepted-cases-sha256", "0" * 64, "--acceptance", COMMIT, ROW)):
        assert runner.main(_stage_arguments(tmp_path, extra=extra)) == 2
        assert capsys.readouterr().out.startswith("REFUSED: ")


def test_timing_launcher_refuses_to_start_without_a_required_input(tmp_path):
    arguments = _stage_arguments(tmp_path)
    position = arguments.index("--pinned-identifiers-sha256")
    with pytest.raises(SystemExit):
        runner.main(arguments[:position] + arguments[position + 2:])


def test_timing_launcher_passes_only_the_pinned_identifier_hash(monkeypatch, tmp_path, capsys):
    calls = []

    def load(*args, **kwargs):
        calls.append((args, kwargs))
        return runner.DevelopmentLoad(status="blocked", reasons=["repeated-loaded-identifier"])

    monkeypatch.setattr(runner, "load_development_rows", load)
    assert runner.main(_stage_arguments(tmp_path)) == 2
    assert capsys.readouterr().out == "BLOCKED: repeated-loaded-identifier\n"
    (root, configurations), keywords = calls[0]
    assert root == tmp_path and keywords == {"pinned_split_file_sha256": "1" * 64,
                                             "pinned_identifiers_sha256": PINNED_IDENTIFIERS,
                                             "pinned_feature_table_sha256": FEATURE_TABLE_PIN}
    assert set(configurations) == {"U", "pilot"} and not (tmp_path / "artifacts").exists()


def test_stage_one_launches_the_fifteen_fold_jobs_with_the_registered_tolerance(monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(runner, "load_development_rows", lambda *args, **kwargs: _loaded())
    monkeypatch.setattr(runner, "run_fold_job", _completed_run_fold_job)
    assert runner.main(_stage_arguments(tmp_path)) == 0
    output = capsys.readouterr().out
    directory = tmp_path / "artifacts" / "phase3" / "step-3-3" / "step33-timing-01"
    manifest = json.loads((directory / artifacts.MANIFEST_NAME).read_bytes())
    assert output == f"TIMING STAGE 1: completed; manifest SHA-256 {artifacts.file_sha256(directory / artifacts.MANIFEST_NAME)}\n"
    jobs = [(entry["job"]["job_kind"], entry["job"]["model"], entry["job"]["fold"]) for entry in manifest["fold_jobs"]]
    assert jobs == [(job["job_kind"], job["model"], job["fold"]) for job in runner.timing_jobs(1)] and len(jobs) == 15
    assert manifest["rerun_tolerance"] == runner.RERUN_TOLERANCE == 1e-15
    assert [item["comparison"] for item in manifest["u_rerun_comparisons"]] == ["EQUAL"] * 5
    inputs = manifest["inputs"]
    assert inputs["stage"] == 1 and inputs["pinned_identifiers_sha256"] == PINNED_IDENTIFIERS
    assert inputs["pinned_identifiers_source_key"] == "membership.hashes.development_ids"
    assert inputs["pinned_identifiers_source_file_sha256"] == "2" * 64 and inputs["split_file_pin_sha256"] == "1" * 64
    assert inputs["feature_table_pin_sha256"] == FEATURE_TABLE_PIN
    assert inputs["feature_table"] == str((tmp_path / runner.FEATURE_TABLE_PATH).absolute())
    pilot = next(entry for entry in manifest["fold_jobs"] if entry["job"]["job_kind"] == "pilot" and entry["job"]["model"] == "lr")
    assert pilot["job"]["params"] == {"C": 100.0}
    u_booster = next(entry for entry in manifest["fold_jobs"] if entry["job"]["job_kind"] == "u" and entry["job"]["model"] == "xgboost")
    assert u_booster["job"]["baseline"] is True and u_booster["job"]["params"] == {}
    assert PINNED_IDENTIFIERS not in output


def test_stage_two_needs_the_completed_stage_one_manifest_that_the_gate_names(monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(runner, "load_development_rows", lambda *args, **kwargs: _loaded())
    monkeypatch.setattr(runner, "run_fold_job", _completed_run_fold_job)
    assert runner.main(_stage_arguments(tmp_path)) == 0
    capsys.readouterr()
    first = tmp_path / "artifacts" / "phase3" / "step-3-3" / "step33-timing-01" / artifacts.MANIFEST_NAME
    digest = artifacts.file_sha256(first)
    halted = tmp_path / "halted-manifest.json"
    halted_data = artifacts.canonical_json({**json.loads(first.read_bytes()), "halted": True})
    halted.write_bytes(halted_data)
    for manifest, sha in ((first, "0" * 64), (halted, hashlib.sha256(halted_data).hexdigest())):
        extra = ("--stage-1-manifest", str(manifest), "--stage-1-manifest-sha256", sha)
        assert runner.main(_stage_arguments(tmp_path, "timing-stage-2", extra, **{"--run-id": "step33-timing-02"})) == 2
        assert capsys.readouterr().out.startswith("REFUSED: ")
    extra = ("--stage-1-manifest", str(first), "--stage-1-manifest-sha256", digest)
    assert runner.main(_stage_arguments(tmp_path, "timing-stage-2", extra, **{"--run-id": "step33-timing-02"})) == 0
    second = json.loads((first.parent.parent / "step33-timing-02" / artifacts.MANIFEST_NAME).read_bytes())
    assert len(second["fold_jobs"]) == 40 and {entry["job"]["fold"] for entry in second["fold_jobs"]} == {1, 2, 3, 4}
    assert second["inputs"]["stage"] == 2 and second["inputs"]["stage_1_manifest_sha256"] == digest


def test_relaunch_records_the_accepted_cases_and_the_commits_of_their_rows(monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(runner, "load_development_rows", lambda *args, **kwargs: _loaded())
    monkeypatch.setattr(runner, "run_fold_job", _completed_run_fold_job)
    entries, path, digest = _accepted_list(tmp_path)
    extra = ("--accepted-cases", str(path), "--accepted-cases-sha256", digest, "--acceptance", COMMIT, ROW)
    assert runner.main(_stage_arguments(tmp_path, extra=extra)) == 0
    capsys.readouterr()
    manifest = json.loads(
        (tmp_path / "artifacts" / "phase3" / "step-3-3" / "step33-timing-01" / artifacts.MANIFEST_NAME).read_bytes()
    )
    assert manifest["accepted_cases"] == entries
    assert manifest["inputs"]["acceptances"] == [{"commit": COMMIT, "row": ROW}]
    assert manifest["inputs"]["accepted_cases_sha256"] == digest


def test_load_gives_each_check_that_ran_as_equal_or_different(monkeypatch, tmp_path):
    development, membership, _, pin = _inputs()
    result, _ = _load(monkeypatch, tmp_path, membership, pinned_identifiers_sha256=pin)
    assert result.checks == LOADED_CHECKS
    result, _ = _load(monkeypatch, tmp_path, membership.drop(columns=[KEY]), pinned_identifiers_sha256=pin)
    assert result.status == "blocked" and result.checks == {"split_file_check": "equal"}
    result, _ = _load(monkeypatch, tmp_path, membership, pinned_identifiers_sha256=PIN)
    assert result.checks == {"split_file_check": "equal", "identifier_check": "different"}
    result, _ = _load(monkeypatch, tmp_path, membership, development.iloc[1:], pinned_identifiers_sha256=pin)
    assert result.checks == {**LOADED_CHECKS, "feature_identifiers_check": "different"}


def _stage_one_manifest(tmp_path):
    return tmp_path / "artifacts" / "phase3" / "step-3-3" / "step33-timing-01" / artifacts.MANIFEST_NAME


def test_launched_run_records_the_checks_of_the_loaded_rows(monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(runner, "load_development_rows", lambda *args, **kwargs: _loaded())
    monkeypatch.setattr(runner, "run_fold_job", _completed_run_fold_job)
    assert runner.main(_stage_arguments(tmp_path)) == 0
    capsys.readouterr()
    manifest = json.loads(_stage_one_manifest(tmp_path).read_bytes())
    assert manifest["development_checks"] == LOADED_CHECKS


@pytest.mark.parametrize(
    "changes",
    [
        {"--code-commit": "d" * 40},
        {"--protocol-sha256": "d" * 64},
        {"--pinned-split-file-sha256": "3" * 64},
        {"--pinned-feature-table-sha256": "6" * 64},
        {"--pinned-identifiers-source-sha256": "4" * 64},
    ],
)
def test_stage_two_refuses_inputs_that_differ_from_those_of_stage_one(monkeypatch, tmp_path, capsys, changes):
    monkeypatch.setattr(runner, "load_development_rows", lambda *args, **kwargs: _loaded())
    monkeypatch.setattr(runner, "run_fold_job", _completed_run_fold_job)
    assert runner.main(_stage_arguments(tmp_path)) == 0
    capsys.readouterr()
    first = _stage_one_manifest(tmp_path)
    extra = ("--stage-1-manifest", str(first), "--stage-1-manifest-sha256", artifacts.file_sha256(first))
    arguments = _stage_arguments(tmp_path, "timing-stage-2", extra, **{"--run-id": "step33-timing-02", **changes})
    assert runner.main(arguments) == 2
    assert capsys.readouterr().out == f"REFUSED: {runner.STAGES_DIFFER}\n"
    assert not (first.parent.parent / "step33-timing-02").exists()


def test_stage_two_refuses_a_stage_one_manifest_of_another_configuration(monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(runner, "load_development_rows", lambda *args, **kwargs: _loaded())
    monkeypatch.setattr(runner, "run_fold_job", _completed_run_fold_job)
    assert runner.main(_stage_arguments(tmp_path)) == 0
    capsys.readouterr()
    manifest = json.loads(_stage_one_manifest(tmp_path).read_bytes())
    manifest["inputs"]["configuration_sha256"] = "5" * 64
    other = tmp_path / "other-stage-one.json"
    data = artifacts.canonical_json(manifest)
    other.write_bytes(data)
    extra = ("--stage-1-manifest", str(other), "--stage-1-manifest-sha256", hashlib.sha256(data).hexdigest())
    arguments = _stage_arguments(tmp_path, "timing-stage-2", extra, **{"--run-id": "step33-timing-02"})
    assert runner.main(arguments) == 2
    assert capsys.readouterr().out == f"REFUSED: {runner.STAGES_DIFFER}\n"


def _abbreviated(arguments):
    position = arguments.index("--pinned-identifiers-sha256")
    return [*arguments[:position], "--pinned-identifiers-sha", *arguments[position + 1:]]


def _abbreviated_with_its_value(arguments):
    position = arguments.index("--pinned-identifiers-sha256")
    return [*arguments[:position], f"--pinned-identifiers-sha={arguments[position + 1]}", *arguments[position + 2:]]


def _unknown_option(arguments):
    return [*arguments, "--pinned-identifier", PINNED_IDENTIFIERS]


@pytest.mark.parametrize("change", [_abbreviated, _abbreviated_with_its_value, _unknown_option])
def test_launcher_argument_error_prints_one_fixed_line_and_never_an_argument_value(monkeypatch, tmp_path, capsys,
                                                                                   change):
    monkeypatch.setattr(runner, "load_development_rows", _refuse_loading)
    with pytest.raises(SystemExit) as stop:
        runner.main(change(_stage_arguments(tmp_path)))
    assert stop.value.code == 2
    captured = capsys.readouterr()
    assert captured.out == f"{runner.INVALID_ARGUMENTS}\n" == "REFUSED: invalid arguments\n"
    assert captured.err == "" and PINNED_IDENTIFIERS not in captured.out
    assert not (tmp_path / "artifacts").exists()
