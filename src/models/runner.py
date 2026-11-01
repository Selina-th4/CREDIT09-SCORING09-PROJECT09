"""Fold-job runner: one isolated child process per fold-job, its predictions passed back through a pipe.

The parent sends a child its job specification, its fold-train rows and its validation rows through
standard input. The child sends back, through standard output, a ready signal, the probability of class 1
of each validation row as little-endian float64 bytes in the order of those rows, and a structured record.
The parent hashes the predictions in memory and never writes them to a file. Each child runs an isolated
interpreter in an environment built from an allow-list, with its home, temporary and working directory in
the run's work directory, which must be empty after every fold-job. Results are classified from the exit
status, the frames and the record's status field, never from message text.

A fit run takes its Development rows from one call of ``splits.load_development``; the rows are checked
against their assumed form and the identifier check before any fold-job starts.
"""

from __future__ import annotations

import contextlib
import hashlib
import io
import json
import os
import platform
import re
import resource
import signal
import struct
import subprocess
import sys
import threading
import time
import warnings
from dataclasses import dataclass
from importlib import metadata
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.exceptions import ConvergenceWarning

from . import artifacts
from . import fold_procedure
from . import pipeline_common as common
from .pipeline_onehot import LINEAR, TREE, OneHotPreprocessor
from .pipeline_woe import WoePreprocessor

FOLD_JOB_TIMEOUT_SECONDS = 2 * 60 * 60
TERMINATION_GRACE_SECONDS = 10.0
POLL_SECONDS = 0.05
THREADS = fold_procedure.N_JOBS
THREAD_VARIABLES = (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "NUMEXPR_NUM_THREADS",
)
CHILD_PATH = "/usr/bin:/bin"
# The largest tolerance a re-run comparison can be given.
MAX_RERUN_TOLERANCE = 1e-9

LR_WOE, LR, RF = "lr_woe", "lr", "rf"
BOOSTERS = (fold_procedure.XGBOOST, fold_procedure.LIGHTGBM)

# The context of each job kind, as the fold procedure names what an unconfirmed stop blocks.
JOB_CONTEXTS = {
    "u": "timing",
    "pilot": "timing",
    "u_rerun": "timing",
    "trial": "trial",
    "configuration": "configuration",
}
TIMING_JOB_KINDS = ("u", "pilot", "u_rerun")
RERUN_PAIR = ("u", "u_rerun")
FOLD_ARTIFACT_CONFIGURATIONS = ("T", "X")
TIMING_RUN = "timing"
FOLD_ARTIFACT_RUN = "fold-artifacts"

JOB_FIELDS = ("job_kind", "model", "configuration", "fold", "params", "baseline", "weighting", "n_max")
CONFIGURATION_FIELDS = ("numeric_predictors", "string_predictors", "eligible_predictors", "excluded_sources")
JOB_SUMMARY_FIELDS = ("job_kind", "context", "model", "configuration", "fold", "params", "baseline", "weighting", "n_max")
CONFIGURATION_HASH_FIELDS = ("model", "configuration", "params", "baseline", "weighting", "n_max", *CONFIGURATION_FIELDS)
RUN_METADATA_FIELDS = ("run_id", "code_commit", "protocol_version", "protocol_sha256", "inputs")
LIBRARIES = ("numpy", "pandas", "scikit-learn", "scipy", "xgboost", "lightgbm", "pyarrow")
# The outer-fold column of the rows that ``splits.load_development`` is assumed to return.
FOLD_COLUMN = "fold"

COMPLETED = "completed"
BLOCKED = "blocked"
ERROR = "error"
TIMEOUT = "timeout"
CRASHED = "crashed"
PROTOCOL_ERROR = "protocol-error"
HASHED = "hashed"
LOADED = "loaded"

EQUAL = "EQUAL"
DIFFERENT = "DIFFERENT"
ROW_IDENTITY_MISMATCH = "ROW-IDENTITY-MISMATCH"

NON_FINITE_PREDICTION = "non-finite-prediction"
REPEATED_KEY = "repeated-key"
STOP_REASONS = {
    fold_procedure.NOT_CONFIRMED: "n-max-without-confirmed-stop",
    fold_procedure.INCONSISTENT: "inconsistent-stop-record",
}
STORAGE_VIOLATION = "storage-violation"

# A numeric predictor of the LR branch that is all 1 or entirely missing in the fold-train blocks its fold-job before
# the estimator is fitted, unless the accepted-case list of the run names that model, fold, predictor and case.
BLOCKING_CASES = (common.ALL_ONE, common.ALL_MISSING)
BLOCKED_CASE = "lr-predictor-all-one-or-all-missing"
ACCEPTED_CASE_FIELDS = ("model", "fold", "predictor", "case", "row")
_ACCEPTANCE_ROW = re.compile(r"OD33-[1-9][0-9]*")

STAGES = ("preprocessing_fit", "preprocessing_transform", "booster_fit", "main_fit", "predict", "output_write")
JOB_RECORD_FIELDS = frozenset(
    {
        "status", "reasons", "error_type", "scope", "job_kind", "model", "configuration", "fold",
        "estimator_fit_calls", "n_run", "n_best", "n_max_reached_without_stop", "stop_records",
        "convergence_warnings", "binary_classification", "clipped_predictor_classes", "blocking_cases",
        "unsupported_value_counts", "stages", "fold_train_rows", "fold_train_identifiers_sha256", "fitted_steps",
        "prediction_dtype", "fold_artifacts", "u_library_defaults",
    }
)
PROCESS_FIELDS = frozenset(
    {
        "process_id", "environment_names", "thread_settings", "isolated_interpreter", "writes_bytecode",
        "code_root_matches", "peak_memory_bytes", "sent_predictions_sha256",
    }
)
CHILD_RECORD_FIELDS = JOB_RECORD_FIELDS | PROCESS_FIELDS

READY, PREDICTIONS, RECORD = b"R", b"P", b"J"
_LENGTH = struct.Struct("<Q")
# The child takes its environment names before any other import: libraries such as scikit-learn set KMP_*
# variables in the environment when they are imported.
CHILD_ENTRY = (
    "import os, sys; names = sorted(os.environ); sys.path.insert(0, sys.argv[1]); "
    "from src.models import runner; sys.exit(runner.child_main(sys.argv[1], names))"
)


@dataclass(frozen=True)
class FoldData:
    """The rows of one outer fold: fold-train rows with key and label, validation rows without the label.

    ``valid_positions`` holds the row position of each validation row in the Development order.
    """

    train: pd.DataFrame
    valid: pd.DataFrame
    valid_positions: np.ndarray


@dataclass
class FoldJobResult:
    """What one fold-job fit returns: its record and the predictions of its validation rows, if any."""

    record: dict
    predictions: np.ndarray | None


@dataclass
class FoldJobOutcome:
    """The classified result of one child: its status, its log entry and its predictions, held in memory only."""

    status: str
    entry: dict
    values: np.ndarray | None


@dataclass(frozen=True)
class DevelopmentLoad:
    """The Development rows of a fit run with the outer fold of each row, or the reasons they were refused.

    ``development`` holds the key, the label and the predictors of the run's configurations, in the order of
    the loaded rows, and ``folds`` the outer fold of each row; both are None when the load is blocked.
    """

    status: str
    reasons: list
    development: pd.DataFrame | None = None
    folds: np.ndarray | None = None
    split_file_sha256: str | None = None


def split_fold(development, folds, fold) -> FoldData:
    """Split the Development rows, in their pinned order, into the fold-train and the validation rows of ``fold``.

    ``folds`` gives the outer fold of each row; the label column is left out of the validation rows.
    """
    assignment = np.asarray(folds)
    if assignment.shape != (len(development),) or not np.isin(assignment, artifacts.FOLDS).all():
        raise ValueError("every Development row needs one outer fold between 0 and 4")
    if fold not in artifacts.FOLDS:
        raise ValueError(f"fold must be one of {artifacts.FOLDS}, got {fold!r}")
    frame = development.reset_index(drop=True)
    in_valid = assignment == fold
    return FoldData(
        train=frame.loc[~in_valid].reset_index(drop=True),
        valid=frame.loc[in_valid].drop(columns=[common.LABEL_COLUMN]).reset_index(drop=True),
        valid_positions=np.flatnonzero(in_valid).astype(np.int64),
    )


def check_development_identifiers(
    loaded_identifiers, feature_table_identifiers, split_file_sha256, pinned_split_file_sha256
) -> list:
    """Return the reasons the Development identifiers fail their check; an empty list means they pass.

    The identifiers loaded with the split must equal the Development identifiers of the feature table, each
    present once, and the SHA-256 of the split file must equal its pin.
    """
    loaded = np.asarray(loaded_identifiers, dtype=np.int64)
    table = np.asarray(feature_table_identifiers, dtype=np.int64)
    reasons = []
    if np.unique(loaded).size != loaded.size:
        reasons.append("repeated-loaded-identifier")
    if np.unique(table).size != table.size:
        reasons.append("repeated-feature-table-identifier")
    if np.setdiff1d(loaded, table).size:
        reasons.append("loaded-identifier-missing-from-the-feature-table")
    if np.setdiff1d(table, loaded).size:
        reasons.append("feature-table-identifier-outside-the-split")
    if split_file_sha256 != pinned_split_file_sha256:
        reasons.append("split-file-hash-differs-from-its-pin")
    return reasons


def development_identifiers_bytes(identifiers) -> bytes:
    """Return the bytes that the pinned hash of the Development identifiers covers.

    They are the UTF-8 text of the identifiers sorted ascending as integers, each written in base 10 and followed by
    one line feed, the last one included. A repeated identifier raises before any byte is formed.
    """
    values = [int(value) for value in identifiers]
    if len(set(values)) != len(values):
        raise ValueError("a Development identifier repeats")
    return "".join(f"{value}\n" for value in sorted(values)).encode("utf-8")


def development_identifiers_sha256(identifiers) -> str:
    """Return the SHA-256 of ``development_identifiers_bytes`` as 64 lowercase hexadecimal characters."""
    return hashlib.sha256(development_identifiers_bytes(identifiers)).hexdigest()


def check_development_identifier_hash(
    loaded_identifiers, pinned_identifiers_sha256, split_file_sha256, pinned_split_file_sha256
) -> list:
    """Return the reasons the loaded Development identifiers fail their pinned hash; an empty list means they pass.

    A repeated identifier is refused before anything is hashed; otherwise the SHA-256 of the identifiers must equal
    the pinned hash, and the SHA-256 of the split file must equal its pin.
    """
    values = [int(value) for value in loaded_identifiers]
    reasons = []
    if len(set(values)) != len(values):
        reasons.append("repeated-loaded-identifier")
    elif development_identifiers_sha256(values) != pinned_identifiers_sha256:
        reasons.append("development-identifiers-hash-differs-from-its-pin")
    if split_file_sha256 != pinned_split_file_sha256:
        reasons.append("split-file-hash-differs-from-its-pin")
    return reasons


def check_accepted_cases(entries) -> list:
    """Return the entries of an accepted-case list after checking their form; raise on a malformed list.

    Each entry names the LR model, an outer fold, a predictor, its case (all one or entirely missing in the
    fold-train) and the decision row that accepted it; no model, fold and predictor is named twice.
    """
    if not isinstance(entries, list):
        raise ValueError("an accepted-case list is a list of entries")
    seen = set()
    for entry in entries:
        if not isinstance(entry, dict) or set(entry) != set(ACCEPTED_CASE_FIELDS):
            raise ValueError(f"an accepted case has exactly the fields {ACCEPTED_CASE_FIELDS}")
        fold = entry["fold"]
        if entry["model"] != LR or isinstance(fold, bool) or fold not in artifacts.FOLDS:
            raise ValueError("an accepted case names the LR model and one outer fold")
        if not isinstance(entry["predictor"], str) or entry["case"] not in BLOCKING_CASES:
            raise ValueError("an accepted case names a predictor and a blocking case")
        if not isinstance(entry["row"], str) or not _ACCEPTANCE_ROW.fullmatch(entry["row"]):
            raise ValueError("an accepted case names the decision row that accepted it")
        key = (entry["model"], fold, entry["predictor"])
        if key in seen:
            raise ValueError("an accepted case is named twice")
        seen.add(key)
    return [dict(entry) for entry in entries]


def load_accepted_cases(path, expected_sha256) -> list:
    """Return the entries of the accepted-case list file at ``path``, refused unless its SHA-256 is ``expected_sha256``.

    The file holds one JSON list of entries in the form ``check_accepted_cases`` describes.
    """
    data = Path(path).read_bytes()
    if artifacts.sha256_bytes(data) != expected_sha256:
        raise ValueError("the accepted-case list differs from the SHA-256 given with it")
    return check_accepted_cases(json.loads(data.decode("utf-8")))


def configuration_predictors(configurations) -> tuple:
    """Return the numeric and the string predictors of all configurations, each listed once in first-use order."""
    numeric, string = {}, {}
    for configuration in configurations.values():
        numeric.update(dict.fromkeys(configuration["numeric_predictors"]))
        string.update(dict.fromkeys(configuration["string_predictors"]))
    return list(numeric), list(string)


def _integer_without_missing(series) -> bool:
    return pd.api.types.is_integer_dtype(series) and not series.isna().any()


def development_form_problems(development, numeric_predictors, string_predictors) -> list:
    """Return how loaded Development rows differ from their assumed form; an empty list means they match it.

    The assumed form is a pandas DataFrame, one row per Development identifier, holding each of these columns
    once: the key with an integer dtype and no missing value; the label with an integer dtype and the values
    0 and 1 only; the outer fold column with an integer dtype, the values 0 to 4 only and each of them
    present; every numeric predictor with a numeric dtype; every string predictor with an object or string
    dtype. Other columns are allowed and not used. Nothing is converted.
    """
    if not isinstance(development, pd.DataFrame):
        return ["development-not-a-data-frame"]
    required = [common.KEY_COLUMN, common.LABEL_COLUMN, FOLD_COLUMN, *numeric_predictors, *string_predictors]
    columns = list(development.columns)
    reasons = []
    if any(columns.count(name) > 1 for name in required):
        reasons.append("development-column-repeated")
    if set(required) - set(columns):
        reasons.append("development-column-missing")
    if reasons:
        return reasons
    if not _integer_without_missing(development[common.KEY_COLUMN]):
        reasons.append("development-key-not-integer")
    label = development[common.LABEL_COLUMN]
    if not (_integer_without_missing(label) and label.isin((0, 1)).all()):
        reasons.append("development-label-not-zero-or-one")
    folds = development[FOLD_COLUMN]
    if not (_integer_without_missing(folds) and set(folds.unique().tolist()) == set(artifacts.FOLDS)):
        reasons.append("development-fold-not-zero-to-four")
    numeric_ok = all(pd.api.types.is_numeric_dtype(development[name]) for name in numeric_predictors)
    string_ok = all(
        pd.api.types.is_object_dtype(development[name]) or isinstance(development[name].dtype, pd.StringDtype)
        for name in string_predictors
    )
    if not (numeric_ok and string_ok):
        reasons.append("development-predictor-dtype-differs")
    return reasons


def load_development_rows(split_file, configurations, feature_table_identifiers=None,
                          pinned_split_file_sha256=None, *, pinned_identifiers_sha256=None) -> DevelopmentLoad:
    """Load the Development rows of a fit run through ``splits.load_development`` and check them before any fit.

    ``split_file`` is the path of the split file that the caller of the fit command gives; it is the only
    argument of the call, passed as a ``Path``, and the file is hashed after the call. The rows must have
    the form that ``development_form_problems`` describes. Their identifiers must pass
    ``check_development_identifier_hash`` against ``pinned_identifiers_sha256`` when it is given, or
    ``check_development_identifiers`` against ``feature_table_identifiers`` otherwise; exactly one of the two
    is given, with the pinned hash of the split file. A failed check blocks the result with its reasons, and it
    then holds no rows. Return a ``DevelopmentLoad``.
    """
    if (feature_table_identifiers is None) == (pinned_identifiers_sha256 is None) or pinned_split_file_sha256 is None:
        raise ValueError("give the pinned split-file hash and one identifier reference: the pinned hash or the set")
    # Imported here so that a fold-job child, which receives its rows from the parent, never imports it.
    from src.pipeline import splits

    split_file = Path(split_file)
    development = splits.load_development(split_file)
    numeric, string = configuration_predictors(configurations)
    reasons = development_form_problems(development, numeric, string)
    if reasons:
        return DevelopmentLoad(status=BLOCKED, reasons=reasons)
    split_file_sha256 = artifacts.file_sha256(split_file)
    identifiers = development[common.KEY_COLUMN].to_numpy()
    if pinned_identifiers_sha256 is not None:
        reasons = check_development_identifier_hash(
            identifiers, pinned_identifiers_sha256, split_file_sha256, pinned_split_file_sha256
        )
    else:
        reasons = check_development_identifiers(
            identifiers, feature_table_identifiers, split_file_sha256, pinned_split_file_sha256
        )
    if reasons:
        return DevelopmentLoad(status=BLOCKED, reasons=reasons, split_file_sha256=split_file_sha256)
    columns = [common.KEY_COLUMN, common.LABEL_COLUMN, *numeric, *string]
    return DevelopmentLoad(
        status=LOADED,
        reasons=[],
        development=development[columns].reset_index(drop=True),
        folds=development[FOLD_COLUMN].to_numpy(dtype=np.int64),
        split_file_sha256=split_file_sha256,
    )


def prediction_hash(keys, values) -> dict:
    """Return the hash of one prediction vector with its row count and key hash, or why it cannot be hashed.

    ``keys`` are the row positions in the Development order. A NaN or infinite value, or a repeated key,
    blocks the hash. The values are cast to float64 and -0.0 becomes 0.0; the rows are sorted by key, and
    the keys, then the values in the same order, are serialised as 8-byte little-endian numbers.
    """
    keys = np.asarray(keys)
    values = np.asarray(values)
    if keys.ndim != 1 or keys.shape != values.shape or not np.issubdtype(keys.dtype, np.integer):
        raise ValueError("one integer key per prediction is required")
    values = values.astype(np.float64)
    if not np.isfinite(values).all():
        return {"status": BLOCKED, "reason": NON_FINITE_PREDICTION}
    keys = keys.astype(np.int64)
    if np.unique(keys).size != keys.size:
        return {"status": BLOCKED, "reason": REPEATED_KEY}
    order = np.argsort(keys, kind="stable")
    key_bytes = keys[order].astype("<i8").tobytes()
    value_bytes = np.where(values == 0.0, 0.0, values)[order].astype("<f8").tobytes()
    return {
        "status": HASHED,
        "prediction_sha256": artifacts.sha256_bytes(key_bytes + value_bytes),
        "row_count": int(keys.size),
        "key_sha256": artifacts.sha256_bytes(key_bytes),
    }


def compare_predictions(first, second) -> dict:
    """Compare two hashed prediction vectors held in memory; each is (keys, values, hash record).

    Vectors with different row counts or key hashes are never compared. With equal keys, equal hashes are
    EQUAL; otherwise the largest absolute difference is measured in memory.
    """
    (keys_a, values_a, hash_a), (keys_b, values_b, hash_b) = first, second
    if (hash_a["row_count"], hash_a["key_sha256"]) != (hash_b["row_count"], hash_b["key_sha256"]):
        return {"comparison": ROW_IDENTITY_MISMATCH, "largest_absolute_difference": None}
    if hash_a["prediction_sha256"] == hash_b["prediction_sha256"]:
        return {"comparison": EQUAL, "largest_absolute_difference": None}
    first_values = np.asarray(values_a, dtype=np.float64)[np.argsort(keys_a, kind="stable")]
    second_values = np.asarray(values_b, dtype=np.float64)[np.argsort(keys_b, kind="stable")]
    return {
        "comparison": DIFFERENT,
        "largest_absolute_difference": float(np.max(np.abs(first_values - second_values))),
    }


def child_environment(work_directory, threads=THREADS) -> dict:
    """Return the whole environment of a child, built from an allow-list with nothing taken from the parent.

    The home and temporary directories point at the run's work directory, so that a file a library writes
    there is seen by the storage check; plugin autoload and bytecode writing are off, and every thread
    variable is fixed.
    """
    directory = str(work_directory)
    environment = {
        "PATH": CHILD_PATH,
        "HOME": directory,
        "TMPDIR": directory,
        "PYTHONDONTWRITEBYTECODE": "1",
        "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1",
    }
    environment.update({name: str(threads) for name in THREAD_VARIABLES})
    return environment


def peak_memory_bytes(max_resident) -> int:
    """Return a ``ru_maxrss`` value in bytes; macOS reports bytes and Linux kibibytes."""
    return int(max_resident) if sys.platform == "darwin" else int(max_resident) * 1024


def library_versions() -> dict:
    """Return the installed versions of the interpreter and of the libraries the fold-jobs use."""
    versions = {name: metadata.version(name) for name in LIBRARIES}
    versions["python"] = platform.python_version()
    return versions


def fold_job_spec(job, configurations, run_directory, fold_artifacts=False, accepted_cases=()) -> dict:
    """Return the validated specification that a child receives for one fold-job.

    ``job`` names the job kind, the model, the configuration and the outer fold, and may give tuned
    parameters, the baseline learning rate of a booster, a weighting and a smaller N_max. A timing run
    holds only timing jobs and writes no fold artifacts; a run that writes fold artifacts holds no timing
    job, and only its T and X configuration jobs write them. The child receives the entries of the
    accepted-case list that name its model and fold.
    """
    unknown = sorted(set(job) - set(JOB_FIELDS))
    if unknown:
        raise ValueError(f"unknown fold-job fields: {unknown}")
    job_kind, model, name, fold = job["job_kind"], job["model"], job["configuration"], job["fold"]
    weighting = job.get("weighting")
    baseline = job.get("baseline", False)
    n_max = job.get("n_max", fold_procedure.N_MAX)
    if job_kind not in JOB_CONTEXTS:
        raise ValueError(f"job kind must be one of {tuple(JOB_CONTEXTS)}, got {job_kind!r}")
    if model not in artifacts.MODELS:
        raise ValueError(f"model must be one of {artifacts.MODELS}, got {model!r}")
    if isinstance(fold, bool) or fold not in artifacts.FOLDS:
        raise ValueError(f"fold must be one of {artifacts.FOLDS}, got {fold!r}")
    if name not in configurations:
        raise ValueError(f"unknown configuration: {name!r}")
    if weighting not in (None, fold_procedure.CLASS_WEIGHTING, *fold_procedure.RESAMPLING):
        raise ValueError(f"unknown weighting: {weighting!r}")
    if weighting in fold_procedure.RESAMPLING and model not in BOOSTERS:
        raise ValueError("resampling applies to the boosters only")
    if not isinstance(baseline, bool) or (baseline and model not in BOOSTERS):
        raise ValueError("the baseline learning rate applies to the boosters only")
    if isinstance(n_max, bool) or not isinstance(n_max, int) or not 1 <= n_max <= fold_procedure.N_MAX:
        raise ValueError("N_max must be an integer from 1 to the registered N_max")
    if (job_kind in TIMING_JOB_KINDS) == fold_artifacts:
        raise ValueError("a timing run holds only timing jobs and writes no fold artifacts; another run holds none")
    configuration = configurations[name]
    if set(configuration) != set(CONFIGURATION_FIELDS):
        raise ValueError(f"a configuration has exactly the fields {CONFIGURATION_FIELDS}")
    writes = fold_artifacts and job_kind == "configuration" and name in FOLD_ARTIFACT_CONFIGURATIONS
    accepted = [
        {field: case[field] for field in ("predictor", "case", "row")}
        for case in check_accepted_cases(list(accepted_cases))
        if case["model"] == model and case["fold"] == fold
    ]
    return {
        "job_kind": job_kind,
        "context": JOB_CONTEXTS[job_kind],
        "model": model,
        "configuration": name,
        "fold": fold,
        "params": dict(job.get("params") or {}),
        "baseline": baseline,
        "weighting": weighting,
        "n_max": n_max,
        **{field: list(configuration[field]) for field in CONFIGURATION_FIELDS},
        "fold_artifact_directory": str(artifacts.fold_job_directory(run_directory, fold, model)) if writes else None,
        "accepted_cases": accepted,
    }


def preprocessing_steps(preprocessor) -> list:
    """Return the names of the steps that one ``fit`` of the preprocessing fits on the fold-train rows."""
    if isinstance(preprocessor, WoePreprocessor):
        binning = [f"woe.binning.{name}" for name in preprocessor.discretizers_]
        return ["woe.normaliser", *binning, "woe.mapping"]
    steps = ["onehot.clip"] if preprocessor.branch == LINEAR else []
    steps.append("onehot.normaliser")
    steps += [
        f"onehot.{name}"
        for name, fitted, _ in preprocessor.column_transformer_.transformers_
        if name != "remainder" and not isinstance(fitted, str)
    ]
    return steps


def _seconds_since(clock) -> float:
    return time.perf_counter() - clock


def _new_record(spec) -> dict:
    spec = spec if isinstance(spec, dict) else {}
    return {
        "status": COMPLETED,
        "reasons": [],
        "error_type": None,
        "scope": None,
        "job_kind": spec.get("job_kind"),
        "model": spec.get("model"),
        "configuration": spec.get("configuration"),
        "fold": spec.get("fold"),
        "estimator_fit_calls": 0,
        "n_run": None,
        "n_best": None,
        "n_max_reached_without_stop": False,
        "stop_records": [],
        "convergence_warnings": 0,
        "binary_classification": None,
        "clipped_predictor_classes": None,
        "blocking_cases": None,
        "unsupported_value_counts": None,
        "stages": {**dict.fromkeys(STAGES), "output_write": 0.0},
        "fold_train_rows": None,
        "fold_train_identifiers_sha256": None,
        "fitted_steps": [],
        "prediction_dtype": None,
        "fold_artifacts": {},
        "u_library_defaults": None,
    }


def _fold_train_labels(train) -> np.ndarray:
    labels = train[common.LABEL_COLUMN].to_numpy()
    if not np.isin(labels, (0, 1)).all():
        raise ValueError("the fold-train labels must be 0 or 1")
    return labels.astype(np.int64)


def _training_positions(labels, weighting) -> np.ndarray:
    return fold_procedure.training_rows(labels, weighting)[0]


def _fit_single(spec, estimator, train_matrix, labels, valid_matrix, identifiers, record):
    """Fit logistic regression, the WOE logistic regression step or the forest once on the whole fold-train."""
    weights = fold_procedure.class_weights(labels) if spec["weighting"] == fold_procedure.CLASS_WEIGHTING else None
    clock = time.perf_counter()
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", ConvergenceWarning)
        fold_procedure.fit_weighted(estimator, train_matrix, labels, weights)
    record["stages"]["main_fit"] = _seconds_since(clock)
    record["convergence_warnings"] = sum(1 for item in caught if issubclass(item.category, ConvergenceWarning))
    record["estimator_fit_calls"] = 1
    record["fitted_steps"].append(artifacts.fitted_step("estimator", identifiers))
    clock = time.perf_counter()
    predictions = fold_procedure.predict_positive(estimator, valid_matrix)
    record["stages"]["predict"] = _seconds_since(clock)
    return predictions


def _fit_booster(spec, train_matrix, labels, valid_matrix, identifiers, record):
    """Fit a booster by early stopping on the inner split and a refit; return None when its stop is not confirmed."""
    weighting = spec["weighting"]
    clock = time.perf_counter()
    fold = fold_procedure.fit_booster_fold(
        spec["model"], train_matrix, labels, valid_matrix, context=spec["context"], params=spec["params"],
        baseline=spec["baseline"], weighting=weighting, n_max=spec["n_max"],
    )
    record["stages"]["booster_fit"] = _seconds_since(clock)
    record.update(
        n_run=int(fold["n_run"]),
        n_best=None if fold["n_best"] is None else int(fold["n_best"]),
        stop_records=[dict(item) for item in fold["stop_records"]],
        n_max_reached_without_stop=fold["status"] == fold_procedure.NOT_CONFIRMED,
    )
    fit_rows = fold["inner_fit_rows"]
    inner_rows = fit_rows[_training_positions(labels[fit_rows], weighting)]
    if inner_rows.size != fold["inner_rows_supplied"]:
        raise RuntimeError("the inner-fit rows differ from the rows the fold procedure supplied")
    record["fitted_steps"].append(artifacts.fitted_step("booster_inner_fit", identifiers[inner_rows]))
    if fold["status"] != fold_procedure.CONFIRMED:
        record.update(status=BLOCKED, reasons=[STOP_REASONS[fold["status"]]], scope=fold["scope"], estimator_fit_calls=1)
        return None
    refit_rows = _training_positions(labels, weighting)
    if refit_rows.size != fold["refit_rows_supplied"]:
        raise RuntimeError("the refit rows differ from the rows the fold procedure supplied")
    record["fitted_steps"].append(artifacts.fitted_step("booster_refit", identifiers[refit_rows]))
    record["estimator_fit_calls"] = 2
    clock = time.perf_counter()
    predictions = fold["model"].predict_proba(valid_matrix)[:, 1]
    record["stages"]["predict"] = _seconds_since(clock)
    if not np.array_equal(predictions, fold["oof"]):
        raise RuntimeError("the refit predictions differ from those of the fold procedure")
    return predictions


def fit_fold_job(spec, train, valid) -> FoldJobResult:
    """Fit one fold-job on its fold-train rows and predict its validation rows.

    The preprocessing and the estimator are fitted on ``train`` only, and ``valid`` must not carry the
    label. The record names every fitted step with the identifiers of the rows it was fitted on, and holds
    no early-stopping score; the fitted objects are not returned.
    """
    if common.LABEL_COLUMN in valid.columns:
        raise ValueError("the validation rows must not carry the label")
    model = spec["model"]
    labels = _fold_train_labels(train)
    identifiers = train[common.KEY_COLUMN].to_numpy(dtype=np.int64)
    record = _new_record(spec)
    record["fold_train_rows"] = int(len(train))
    record["fold_train_identifiers_sha256"] = artifacts.identifiers_sha256(identifiers)
    if spec["job_kind"] in RERUN_PAIR:
        record["u_library_defaults"] = fold_procedure.u_library_defaults(model)
    stages = record["stages"]
    clock = time.perf_counter()
    if model == LR_WOE:
        pipeline = fold_procedure.woe_logistic_regression(
            spec["numeric_predictors"], spec["string_predictors"], spec["eligible_predictors"], spec["params"]
        )
        preprocessor, estimator = pipeline.named_steps["woe"], pipeline.named_steps["lr"]
        preprocessor.fit(train, labels)
    else:
        preprocessor = OneHotPreprocessor(
            numeric_predictors=list(spec["numeric_predictors"]),
            string_predictors=list(spec["string_predictors"]),
            eligible_predictors=list(spec["eligible_predictors"]),
            branch=LINEAR if model == LR else TREE,
        )
        preprocessor.fit(train)
        estimator = None
    stages["preprocessing_fit"] = _seconds_since(clock)
    record["fitted_steps"] += [artifacts.fitted_step(name, identifiers) for name in preprocessing_steps(preprocessor)]
    if model == LR:
        kinds = dict(preprocessor.numeric_kinds_)
        record["binary_classification"] = kinds
        record["clipped_predictor_classes"] = {name: kinds[name] for name in common.CLIPPED_PREDICTORS if name in kinds}
        accepted = {(case["predictor"], case["case"]): case["row"] for case in spec["accepted_cases"]}
        record["blocking_cases"] = [
            {"predictor": name, "case": kind, "accepted_row": accepted.get((name, kind))}
            for name, kind in kinds.items()
            if kind in BLOCKING_CASES
        ]
        if any(case["accepted_row"] is None for case in record["blocking_cases"]):
            record.update(status=BLOCKED, reasons=[BLOCKED_CASE])
            return FoldJobResult(record=record, predictions=None)
    clock = time.perf_counter()
    train_matrix = preprocessor.transform(train)
    valid_matrix = preprocessor.transform(valid)
    stages["preprocessing_transform"] = _seconds_since(clock)
    if model == LR_WOE:
        record["unsupported_value_counts"] = preprocessor.count_unsupported(valid)
    if model in BOOSTERS:
        predictions = _fit_booster(spec, train_matrix, labels, valid_matrix, identifiers, record)
    else:
        if estimator is None:
            params = spec["params"]
            estimator = fold_procedure.logistic_regression(params) if model == LR else fold_procedure.random_forest(params)
        predictions = _fit_single(spec, estimator, train_matrix, labels, valid_matrix, identifiers, record)
    if predictions is None:
        return FoldJobResult(record=record, predictions=None)
    record["prediction_dtype"] = str(predictions.dtype)
    if spec.get("fold_artifact_directory") is not None:
        clock = time.perf_counter()
        record["fold_artifacts"] = artifacts.write_fold_artifacts(
            spec["fold_artifact_directory"], preprocessor, labels, spec["eligible_predictors"], spec["excluded_sources"]
        )
        stages["output_write"] += _seconds_since(clock)
    return FoldJobResult(record=record, predictions=np.asarray(predictions, dtype=np.float64))


def _write_frame(stream, tag, payload=b"") -> None:
    stream.write(tag)
    stream.write(_LENGTH.pack(len(payload)))
    stream.write(payload)
    stream.flush()


def _read_exact(stream, size) -> bytes:
    chunks, remaining = [], size
    while remaining:
        chunk = stream.read(remaining)
        if not chunk:
            raise EOFError("the stream ended inside a frame")
        chunks.append(chunk)
        remaining -= len(chunk)
    return b"".join(chunks)


def _read_payload(stream) -> bytes:
    (size,) = _LENGTH.unpack(_read_exact(stream, _LENGTH.size))
    return _read_exact(stream, size)


def _process_facts(code_root, sent_predictions_sha256, environment_names) -> dict:
    import src

    return {
        "process_id": os.getpid(),
        "environment_names": list(environment_names),
        "thread_settings": {name: os.environ.get(name) for name in THREAD_VARIABLES},
        "isolated_interpreter": bool(sys.flags.isolated),
        "writes_bytecode": not sys.dont_write_bytecode,
        "code_root_matches": Path(src.__file__).resolve().is_relative_to(Path(code_root).resolve()),
        "peak_memory_bytes": peak_memory_bytes(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss),
        "sent_predictions_sha256": sent_predictions_sha256,
    }


def child_main(code_root, environment_names) -> int:
    """Run one fold-job in this child process; return 0 after a completed or blocked job and 1 after an error.

    ``environment_names`` are the names of the environment the child received, taken before any import.
    Standard output carries frames only: the file descriptor that libraries write to is pointed at the null
    device first. The predictions are sent before the record, so that the record holds the time taken to
    send them and the SHA-256 of the bytes sent. An error record names the exception type only, never its
    message.
    """
    frames = os.fdopen(os.dup(1), "wb")
    null = os.open(os.devnull, os.O_WRONLY)
    os.dup2(null, 1)
    os.close(null)
    spec = None
    try:
        source = sys.stdin.buffer
        spec = json.loads(_read_payload(source).decode("utf-8"))
        train = pd.read_parquet(io.BytesIO(_read_payload(source)))
        valid = pd.read_parquet(io.BytesIO(_read_payload(source)))
        _write_frame(frames, READY)
        result = fit_fold_job(spec, train, valid)
        clock = time.perf_counter()
        sent_sha256 = None
        if result.predictions is not None:
            payload = result.predictions.astype("<f8").tobytes()
            _write_frame(frames, PREDICTIONS, payload)
            sent_sha256 = artifacts.sha256_bytes(payload)
        result.record["stages"]["output_write"] += _seconds_since(clock)
        record = {**result.record, **_process_facts(code_root, sent_sha256, environment_names)}
        _write_frame(frames, RECORD, artifacts.canonical_json(record))
        return 0
    except Exception as error:
        record = _new_record(spec)
        record.update(status=ERROR, error_type=type(error).__name__)
        # A child that cannot send its record exits with status 1 and no record, which classifies as crashed.
        with contextlib.suppress(OSError):
            _write_frame(
                frames, RECORD, artifacts.canonical_json({**record, **_process_facts(code_root, None, environment_names)})
            )
        return 1


def classify_fold_job(*, timed_out, exit_code, frames, malformed, expected_rows):
    """Return (status, reasons, record, prediction bytes) of a finished child.

    The status comes from the timeout, the exit code, the frame structure and the record's own status
    field; no message text is read. A completed job needs a ready signal, one prediction frame of
    ``expected_rows`` float64 values whose SHA-256 the record names, a record of exactly the expected fields
    and exit code 0.
    """
    if timed_out:
        return TIMEOUT, ["fold-job-timeout"], None, None
    tags = [tag for tag, _, _ in frames]
    payloads = {tag: payload for tag, payload, _ in frames}
    if malformed or len(tags) != len(set(tags)) or not set(tags) <= {READY, PREDICTIONS, RECORD}:
        return (PROTOCOL_ERROR if exit_code == 0 else CRASHED), ["malformed-output"], None, None
    if RECORD not in payloads:
        return (PROTOCOL_ERROR if exit_code == 0 else CRASHED), ["no-record"], None, None
    try:
        record = json.loads(payloads[RECORD].decode("utf-8"))
    except ValueError:
        return PROTOCOL_ERROR, ["unreadable-record"], None, None
    if not isinstance(record, dict) or set(record) != CHILD_RECORD_FIELDS:
        return PROTOCOL_ERROR, ["unexpected-record-fields"], None, None
    predictions = payloads.get(PREDICTIONS)
    status = record["status"]
    if status == ERROR and exit_code == 1 and predictions is None:
        return ERROR, ["fold-job-error"], record, None
    if status == BLOCKED and exit_code == 0 and predictions is None and record["reasons"]:
        return BLOCKED, list(record["reasons"]), record, None
    if status == COMPLETED and exit_code == 0 and predictions is not None and READY in payloads:
        if len(predictions) != _LENGTH.size * expected_rows:
            return PROTOCOL_ERROR, ["prediction-length-differs"], record, None
        if artifacts.sha256_bytes(predictions) != record["sent_predictions_sha256"]:
            return PROTOCOL_ERROR, ["prediction-bytes-differ"], record, None
        return COMPLETED, [], record, predictions
    return PROTOCOL_ERROR, ["exit-status-and-record-disagree"], record, None


class _FrameReader(threading.Thread):
    """Read tagged frames from a child's standard output until it closes, timing the arrival of each."""

    def __init__(self, stream):
        super().__init__(daemon=True)
        self._stream = stream
        self.frames = []
        self.malformed = False

    def run(self):
        try:
            while True:
                tag = self._stream.read(1)
                if not tag:
                    return
                payload = _read_payload(self._stream)
                self.frames.append((tag, payload, time.perf_counter()))
        except (EOFError, OSError, struct.error):
            self.malformed = True
        finally:
            with contextlib.suppress(OSError):
                self._stream.close()


def _send_payloads(stream, payloads) -> None:
    """Write each payload with its length to a child's standard input, then close it."""
    try:
        for payload in payloads:
            stream.write(_LENGTH.pack(len(payload)))
            stream.write(payload)
    except OSError:
        pass
    finally:
        with contextlib.suppress(OSError):
            stream.close()


def _signal_group(process_group, signal_number) -> None:
    with contextlib.suppress(ProcessLookupError, PermissionError):
        os.killpg(process_group, signal_number)


def _wait(process, deadline):
    """Wait for a child; past ``deadline`` terminate its process group, then kill it after a grace period.

    Return (timed out, exit code, resource usage of the child).
    """
    timed_out = False
    kill_at = None
    while True:
        pid, status, usage = os.wait4(process.pid, os.WNOHANG)
        if pid == process.pid:
            break
        now = time.perf_counter()
        if not timed_out and now >= deadline:
            timed_out = True
            _signal_group(process.pid, signal.SIGTERM)
            kill_at = now + TERMINATION_GRACE_SECONDS
        elif kill_at is not None and now >= kill_at:
            _signal_group(process.pid, signal.SIGKILL)
            kill_at = None
        time.sleep(POLL_SECONDS)
    process.returncode = os.waitstatus_to_exitcode(status)
    return timed_out, process.returncode, usage


def _parquet_bytes(frame) -> bytes:
    buffer = io.BytesIO()
    frame.to_parquet(buffer, index=False)
    return buffer.getvalue()


def run_fold_job(spec, fold_data, *, code_root, work_directory, python=None, timeout=FOLD_JOB_TIMEOUT_SECONDS,
                 threads=THREADS) -> FoldJobOutcome:
    """Run one fold-job in its own child process and classify its result.

    The child imports the code under ``code_root`` in an isolated interpreter, in the environment of
    ``child_environment``, in its own process group, with its standard error discarded. Past ``timeout``
    seconds it is terminated. Completed predictions are hashed against the validation row positions.
    """
    # The child works in another directory, so every path it receives is absolute.
    work_directory = Path(work_directory).absolute()
    payloads = [artifacts.canonical_json(spec), _parquet_bytes(fold_data.train), _parquet_bytes(fold_data.valid)]
    started = time.perf_counter()
    process = subprocess.Popen(
        [python or sys.executable, "-I", "-B", "-c", CHILD_ENTRY, str(Path(code_root).absolute())],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        cwd=work_directory,
        env=child_environment(work_directory, threads),
        start_new_session=True,
    )
    writer = threading.Thread(target=_send_payloads, args=(process.stdin, payloads), daemon=True)
    reader = _FrameReader(process.stdout)
    writer.start()
    reader.start()
    timed_out, exit_code, usage = _wait(process, started + timeout)
    total = _seconds_since(started)
    writer.join()
    reader.join()
    status, reasons, record, payload = classify_fold_job(
        timed_out=timed_out, exit_code=exit_code, frames=reader.frames, malformed=reader.malformed,
        expected_rows=len(fold_data.valid),
    )
    prediction, values = None, None
    if status == COMPLETED:
        values = np.frombuffer(payload, dtype="<f8").astype(np.float64)
        prediction = prediction_hash(fold_data.valid_positions, values)
        if prediction["status"] != HASHED:
            status, reasons, values = BLOCKED, [prediction["reason"]], None
    ready = [arrival for tag, _, arrival in reader.frames if tag == READY]
    entry = {
        "job": {field: spec[field] for field in JOB_SUMMARY_FIELDS},
        "configuration_sha256": artifacts.sha256_bytes(
            artifacts.canonical_json({field: spec[field] for field in CONFIGURATION_HASH_FIELDS})
        ),
        "status": status,
        "reasons": reasons,
        "exit_code": exit_code,
        "timed_out": timed_out,
        "startup_seconds": ready[0] - started if ready else None,
        "total_seconds": total,
        "peak_memory_bytes_seen_by_parent": peak_memory_bytes(usage.ru_maxrss),
        "child": record,
        "prediction": prediction,
    }
    return FoldJobOutcome(status=status, entry=entry, values=values)


def _check_fold_data(data) -> None:
    for column in (common.KEY_COLUMN, common.LABEL_COLUMN):
        if column not in data.train.columns:
            raise ValueError(f"the fold-train rows need the column {column}")
    if common.LABEL_COLUMN in data.valid.columns:
        raise ValueError("the validation rows must not carry the label")
    positions = np.asarray(data.valid_positions)
    if positions.shape != (len(data.valid),) or not np.issubdtype(positions.dtype, np.integer):
        raise ValueError("one integer row position per validation row is required")


def run_fold_jobs(jobs, configurations, fold_data, run_directory, *, run_metadata, code_root, fold_artifacts=False,
                  rerun_tolerance=0.0, accepted_cases=(), python=None, timeout=FOLD_JOB_TIMEOUT_SECONDS,
                  threads=THREADS) -> dict:
    """Run fold-jobs one at a time, each in its own child, and write the fold-job log and the run manifest.

    The column guard runs on every configuration before the run directory is created. The storage check runs
    after every fold-job. The run halts at the first fold-job that does not complete, at the first path the
    storage check lists, which also blocks a completed fold-job, or at a fold-0 U job and re-run job of the
    same model whose predictions differ by more than ``rerun_tolerance`` or do not cover the same rows.
    Predictions stay in memory; only their hashes are logged. Return the manifest.
    """
    if set(run_metadata) != set(RUN_METADATA_FIELDS):
        raise ValueError(f"the run metadata has exactly the fields {RUN_METADATA_FIELDS}")
    if not 0.0 <= rerun_tolerance <= MAX_RERUN_TOLERANCE:
        raise ValueError("the re-run tolerance lies between 0 and 1e-9")
    accepted_cases = check_accepted_cases(list(accepted_cases))
    guard = [
        artifacts.column_guard_record(
            name, configuration["numeric_predictors"], configuration["string_predictors"],
            configuration["eligible_predictors"],
        )
        for name, configuration in configurations.items()
    ]
    run_directory = Path(run_directory).absolute()
    specs = [fold_job_spec(job, configurations, run_directory, fold_artifacts, accepted_cases) for job in jobs]
    for spec in specs:
        if spec["fold"] not in fold_data:
            raise ValueError(f"no rows given for fold {spec['fold']}")
    for data in fold_data.values():
        _check_fold_data(data)
    run_directory.mkdir(parents=True, exist_ok=False)
    work_directory = run_directory / artifacts.WORK_DIRECTORY_NAME
    work_directory.mkdir()
    log_path = run_directory / artifacts.FOLD_JOB_LOG_NAME
    entries, comparisons, held = [], [], {}
    halted = False
    for spec in specs:
        outcome = run_fold_job(
            spec, fold_data[spec["fold"]], code_root=code_root, work_directory=work_directory, python=python,
            timeout=timeout, threads=threads,
        )
        if outcome.status == COMPLETED and any(work_directory.iterdir()):
            outcome = FoldJobOutcome(
                status=BLOCKED, entry={**outcome.entry, "status": BLOCKED, "reasons": ["work-directory-not-empty"]},
                values=None,
            )
        violations = artifacts.storage_violations(run_directory, fold_artifacts)
        if violations and outcome.status == COMPLETED:
            outcome = FoldJobOutcome(
                status=BLOCKED, entry={**outcome.entry, "status": BLOCKED, "reasons": [STORAGE_VIOLATION]}, values=None
            )
        artifacts.append_log_record(log_path, outcome.entry)
        entries.append(outcome.entry)
        if outcome.status != COMPLETED or violations:
            halted = True
            break
        if spec["fold"] == 0 and spec["job_kind"] in RERUN_PAIR:
            positions = fold_data[0].valid_positions
            held[(spec["job_kind"], spec["model"])] = (positions, outcome.values, outcome.entry["prediction"])
            pair = [held.get((kind, spec["model"])) for kind in RERUN_PAIR]
            if all(item is not None for item in pair):
                comparison = {"model": spec["model"], **compare_predictions(*pair)}
                comparisons.append(comparison)
                for kind in RERUN_PAIR:
                    del held[(kind, spec["model"])]
                differs = comparison["comparison"] == DIFFERENT and (
                    comparison["largest_absolute_difference"] > rerun_tolerance
                )
                if differs or comparison["comparison"] == ROW_IDENTITY_MISMATCH:
                    halted = True
                    break
    manifest = {
        "schema_version": artifacts.SCHEMA_VERSION,
        **run_metadata,
        "run_kind": FOLD_ARTIFACT_RUN if fold_artifacts else TIMING_RUN,
        "seeds": {
            "estimator": fold_procedure.SEED,
            "inner_split": fold_procedure.SEED,
            "resampling": fold_procedure.SEED,
            "data_random_seed": fold_procedure.SEED,
        },
        "library_versions": library_versions(),
        "u_library_defaults": {
            entry["job"]["model"]: entry["child"]["u_library_defaults"]
            for entry in entries
            if isinstance(entry["child"], dict) and entry["child"]["u_library_defaults"] is not None
        },
        "accepted_cases": accepted_cases,
        "column_guard": guard,
        "fold_jobs": entries,
        "u_rerun_comparisons": comparisons,
        "rerun_tolerance": rerun_tolerance,
        "halted": halted,
        "storage_violations": artifacts.storage_violations(run_directory, fold_artifacts),
        "artifacts": artifacts.directory_artifacts(run_directory),
    }
    artifacts.write_run_manifest(run_directory, manifest)
    return manifest
