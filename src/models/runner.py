"""Fold-job runner: one isolated child process per fold-job, its predictions passed back through a pipe.

The parent sends a child its job specification, its fold-train rows and its validation rows through
standard input. The child sends back, through standard output, a ready signal, the probability of class 1
of each validation row as little-endian float64 bytes in the order of those rows, and a structured record.
The parent hashes the predictions in memory and never writes them to a file. Each child runs an isolated
interpreter in an environment built from an allow-list, with its home, temporary and working directory in
the run's work directory, which must be empty after every fold-job. Results are classified from the exit
status, the frames and the record's status field, never from message text.

A fit run takes its Development membership and folds from one call of ``splits.load_development`` and its
feature rows from the pinned Development feature table, joined on the key; the rows are checked against their
pins, the identifier checks and their assumed form before any fold-job starts. The commands of ``main``
launch the two stages of the timing run, write its timing record and launch the U scoring run.
"""

from __future__ import annotations

import argparse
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
import tempfile
import threading
import time
import warnings
from dataclasses import dataclass
from importlib import metadata
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from sklearn.exceptions import ConvergenceWarning

from . import artifacts
from . import fold_procedure
from . import pipeline_common as common
from .pipeline_onehot import LINEAR, TREE, OneHotPreprocessor
from .pipeline_woe import ALL, WoePreprocessor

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

U_SCORING_JOB = artifacts.U_SCORING_JOB
# The context of each job kind, as the fold procedure names what an unconfirmed stop blocks.
JOB_CONTEXTS = {
    "u": "timing",
    "pilot": "timing",
    "u_rerun": "timing",
    "trial": "trial",
    "configuration": "configuration",
    U_SCORING_JOB: "scoring",
}
TIMING_JOB_KINDS = ("u", "pilot", "u_rerun")
RERUN_PAIR = ("u", "u_rerun")
U_JOB_KINDS = (*RERUN_PAIR, U_SCORING_JOB)
FOLD_ARTIFACT_CONFIGURATIONS = ("T", "X")
# The configuration jobs that may write per-fold records; only those of FOLD_ARTIFACT_CONFIGURATIONS also write A1/A2.
PER_FOLD_RECORD_CONFIGURATIONS = ("T", "X", "CW", "OS", "US", "A", "B", "C")
TIMING_RUN = "timing"
FOLD_ARTIFACT_RUN = "fold-artifacts"
U_SCORING_RUN = "u-scoring"
TIMING_RECORD = "timing_record"
APPROVED = "approved"

JOB_FIELDS = ("job_kind", "model", "configuration", "fold", "params", "baseline", "weighting", "n_max")
CONFIGURATION_FIELDS = ("numeric_predictors", "string_predictors", "eligible_predictors", "excluded_sources")
JOB_SUMMARY_FIELDS = ("job_kind", "context", "model", "configuration", "fold", "params", "baseline", "weighting", "n_max")
CONFIGURATION_HASH_FIELDS = ("model", "configuration", "params", "baseline", "weighting", "n_max", *CONFIGURATION_FIELDS)
RUN_METADATA_FIELDS = ("run_id", "code_commit", "protocol_version", "protocol_sha256", "inputs")
LIBRARIES = ("numpy", "pandas", "scikit-learn", "scipy", "xgboost", "lightgbm", "pyarrow")
# The outer-fold column of the rows that ``splits.load_development`` is assumed to return.
FOLD_COLUMN = "fold"
# The two Development inputs of a fit run, under the repository root that its launcher is given.
SPLIT_FILE_PATH = Path("artifacts/splits.json")
FEATURE_TABLE_PATH = Path("data/processed/feature_table.parquet")

COMPLETED = "completed"
BLOCKED = "blocked"
ERROR = "error"
TIMEOUT = "timeout"
CRASHED = "crashed"
PROTOCOL_ERROR = "protocol-error"
HASHED = "hashed"
LOADED = "loaded"
# The outcomes of the checks of loaded Development rows, and the reasons that name a pinned file.
CHECK_EQUAL = "equal"
CHECK_DIFFERENT = "different"
SPLIT_FILE_DIFFERS = "split-file-hash-differs-from-its-pin"
FEATURE_TABLE_DIFFERS = "feature-table-hash-differs-from-its-pin"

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
_TUNING_ACCEPTANCE_ROW = re.compile(r"OD33-[1-9][0-9]*|OD-P3-[1-9][0-9]*")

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
        "code_root_matches", "peak_memory_bytes", "sent_predictions_sha256", "sent_margins_sha256",
    }
)
CHILD_RECORD_FIELDS = JOB_RECORD_FIELDS | PROCESS_FIELDS

READY, PREDICTIONS, MARGINS, RECORD = b"R", b"P", b"M", b"J"
_LENGTH = struct.Struct("<Q")
# The child takes its environment names before any other import: libraries such as scikit-learn set KMP_*
# variables in the environment when they are imported.
CHILD_ENTRY = (
    "import os, sys; names = sorted(os.environ); sys.path.insert(0, sys.argv[1]); "
    "from src.models import runner; sys.exit(runner.child_main(sys.argv[1], names))"
)
# The approval check runs in a child of its own, so that the fitting process never imports the scoring module.
APPROVAL_CHECK_ENTRY = (
    "import sys; sys.path.insert(0, sys.argv[1]); "
    "from src.models import scorer; sys.exit(scorer.approval_check_main())"
)
APPROVAL_CHECK_TIMEOUT_SECONDS = 600
CODE_ROOT = Path(__file__).resolve().parents[2]

# Inputs of the launchers: the step of the runs, the forms of their identifiers and the fixed values they pass on.
RUN_STEP = "step-3-3"
TIMING_RUN_ID = re.compile(r"step33-timing-[0-9]{2}")
U_SCORING_RUN_ID = re.compile(r"step33-uscoring-[0-9]{2}")
TIMING_RECORD_ID = re.compile(r"step33-record-[0-9]{2}")
_COMMIT = re.compile(r"[0-9a-f]{40}")
_SHA256_TEXT = re.compile(r"[0-9a-f]{64}")
# The re-run tolerance of the U job against its re-run, the registered value for every model.
RERUN_TOLERANCE = 1e-15
PINNED_IDENTIFIERS_KEY = "membership.hashes.development_ids"
STAGE_TWO_FOLDS = (1, 2, 3, 4)
# What both stages of the timing run share: fields of the run manifest, then fields of its inputs.
SHARED_STAGE_FIELDS = ("code_commit", "protocol_sha256")
SHARED_STAGE_INPUTS = ("configuration_sha256", "split_file_pin_sha256", "feature_table_pin_sha256",
                       "pinned_identifiers_source_file_sha256")
STAGES_DIFFER = "the two stages differ in their code commit, protocol, configuration or pinned inputs"
# The pilot corner of each model; its boosters take the registered learning rate, U takes the library's.
PILOT_PARAMS = {
    LR_WOE: {"C": 1e2, "woe_bins": 20, "woe_top_k": ALL},
    LR: {"C": 1e2},
    RF: {"max_features": 0.5, "max_samples": 1.0, "min_samples_leaf_share": 5e-5},
    fold_procedure.XGBOOST: {"max_depth": 10, "min_child_weight": 1.0, "subsample": 1.0, "colsample_bytree": 1.0},
    fold_procedure.LIGHTGBM: {
        "num_leaves": 255, "min_child_samples_share": 5e-5, "subsample": 1.0, "colsample_bytree": 1.0,
    },
}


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
    """What one fold-job fit returns: its record, the predictions of its validation rows, if any, and their raw
    margins for a job that returns them, of a model that has them."""

    record: dict
    predictions: np.ndarray | None
    margins: np.ndarray | None = None


@dataclass
class FoldJobOutcome:
    """The classified result of one child: its status, its log entry, its predictions and margins, in memory only."""

    status: str
    entry: dict
    values: np.ndarray | None
    margins: np.ndarray | None = None


@dataclass(frozen=True)
class UScoringInputs:
    """What a U scoring run adds to a fit run: the label of each Development row in its pinned order, the timing
    record its hashes are compared with, whether a cross-version change applies, and the approval it runs under."""

    labels: np.ndarray
    timing_manifest: dict
    cross_version_change: bool
    approval: dict


@dataclass(frozen=True)
class DevelopmentLoad:
    """The Development rows of a fit run with the outer fold of each row, or the reasons they were refused.

    ``development`` holds the key, the label and the predictors of the run's configurations, in the order of
    the loaded rows, and ``folds`` the outer fold of each row; both are None when the load is blocked.
    ``checks`` holds the outcome of each check that ran, equal or different, in the order they ran: the
    split-file check, the identifier check, the feature-table check and the feature-identifier check.
    """

    status: str
    reasons: list
    development: pd.DataFrame | None = None
    folds: np.ndarray | None = None
    split_file_sha256: str | None = None
    feature_table_sha256: str | None = None
    checks: dict | None = None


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
        reasons.append(SPLIT_FILE_DIFFERS)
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
        reasons.append(SPLIT_FILE_DIFFERS)
    return reasons


def _acceptance_row(allow_plan_rows):
    return _TUNING_ACCEPTANCE_ROW if allow_plan_rows else _ACCEPTANCE_ROW


def check_accepted_cases(entries, *, allow_plan_rows=False) -> list:
    """Return the entries of an accepted-case list after checking their form; raise on a malformed list.

    Each entry names the LR model, an outer fold, a predictor, its case (all one or entirely missing in the
    fold-train) and the decision row that accepted it; no model, fold and predictor is named twice. The tuning
    launchers set ``allow_plan_rows`` to take a row of the plan's decision record as well.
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
        if not isinstance(entry["row"], str) or not _acceptance_row(allow_plan_rows).fullmatch(entry["row"]):
            raise ValueError("an accepted case names the decision row that accepted it")
        key = (entry["model"], fold, entry["predictor"])
        if key in seen:
            raise ValueError("an accepted case is named twice")
        seen.add(key)
    return [dict(entry) for entry in entries]


def load_accepted_cases(path, expected_sha256, *, allow_plan_rows=False) -> list:
    """Return the entries of the accepted-case list file at ``path``, refused unless its SHA-256 is ``expected_sha256``.

    The file holds one JSON list of entries in the form ``check_accepted_cases`` describes.
    """
    data = Path(path).read_bytes()
    if artifacts.sha256_bytes(data) != expected_sha256:
        raise ValueError("the accepted-case list differs from the SHA-256 given with it")
    return check_accepted_cases(json.loads(data.decode("utf-8")), allow_plan_rows=allow_plan_rows)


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


def membership_form_problems(membership) -> list:
    """Return how the Development membership differs from its assumed form; an empty list means it matches it.

    The assumed form is a pandas DataFrame with exactly two columns, the key and the outer fold column, both with
    an integer dtype and no missing value; no key repeats, and the folds take the values 0 to 4 only, each of them
    present. Nothing is converted.
    """
    if not isinstance(membership, pd.DataFrame):
        return ["membership-not-a-data-frame"]
    if len(membership.columns) != 2 or set(membership.columns) != {common.KEY_COLUMN, FOLD_COLUMN}:
        return ["membership-columns-differ"]
    reasons = []
    key = membership[common.KEY_COLUMN]
    if not _integer_without_missing(key):
        reasons.append("membership-key-not-integer")
    elif key.duplicated().any():
        reasons.append("repeated-loaded-identifier")
    folds = membership[FOLD_COLUMN]
    if not (_integer_without_missing(folds) and set(folds.unique().tolist()) == set(artifacts.FOLDS)):
        reasons.append("membership-fold-not-zero-to-four")
    return reasons


def _handle_sha256(handle) -> str:
    # Hashing the open handle lets the same bytes be compared with the pin and then parsed.
    digest = hashlib.sha256()
    for block in iter(lambda: handle.read(1 << 20), b""):
        digest.update(block)
    return digest.hexdigest()


def load_development_rows(repository_root, configurations, *, pinned_split_file_sha256=None,
                          pinned_identifiers_sha256=None, pinned_feature_table_sha256=None) -> DevelopmentLoad:
    """Load the Development rows of a fit run from the two Development inputs under ``repository_root`` and check
    them before any fit.

    The split file must equal its pin before and after the one call of ``splits.load_development``, whose only
    argument is the root as a ``Path``. The membership it returns must have the form that
    ``membership_form_problems`` describes and pass ``check_development_identifier_hash``. The feature table is
    opened once and its bytes compared with its pin before any row is parsed; then only the key, the label and the
    predictors of the configurations are read, and their identifiers must pass ``check_development_identifiers``
    against the membership. The feature rows are put in the membership order by their key, with the folds of the
    membership, and must have the form that ``development_form_problems`` describes. A failed check blocks the
    result with its reasons, and it then holds no rows. Return a ``DevelopmentLoad``.
    """
    pins = (pinned_split_file_sha256, pinned_identifiers_sha256, pinned_feature_table_sha256)
    if any(pin is None for pin in pins):
        raise ValueError("give the pinned hashes of the split file, of the identifiers and of the feature table")
    # Imported here so that a fold-job child, which receives its rows from the parent, never imports it.
    from src.pipeline import splits

    root = Path(repository_root)
    split_file = root / SPLIT_FILE_PATH
    checks, split_file_sha256, feature_table_sha256 = {}, None, None

    def blocked(reasons) -> DevelopmentLoad:
        return DevelopmentLoad(status=BLOCKED, reasons=list(reasons), split_file_sha256=split_file_sha256,
                               feature_table_sha256=feature_table_sha256, checks=dict(checks))

    split_file_sha256 = artifacts.file_sha256(split_file)
    if split_file_sha256 != pinned_split_file_sha256:
        checks["split_file_check"] = CHECK_DIFFERENT
        return blocked([SPLIT_FILE_DIFFERS])
    checks["split_file_check"] = CHECK_EQUAL
    membership = splits.load_development(root)
    reasons = membership_form_problems(membership)
    if reasons:
        return blocked(reasons)
    split_file_sha256 = artifacts.file_sha256(split_file)
    identifiers = membership[common.KEY_COLUMN].to_numpy()
    reasons = check_development_identifier_hash(
        identifiers, pinned_identifiers_sha256, split_file_sha256, pinned_split_file_sha256
    )
    checks["split_file_check"] = CHECK_DIFFERENT if SPLIT_FILE_DIFFERS in reasons else CHECK_EQUAL
    checks["identifier_check"] = CHECK_DIFFERENT if set(reasons) - {SPLIT_FILE_DIFFERS} else CHECK_EQUAL
    if reasons:
        return blocked(reasons)
    numeric, string = configuration_predictors(configurations)
    columns = [common.KEY_COLUMN, common.LABEL_COLUMN, *numeric, *string]
    with open(root / FEATURE_TABLE_PATH, "rb") as handle:
        feature_table_sha256 = _handle_sha256(handle)
        if feature_table_sha256 != pinned_feature_table_sha256:
            checks["feature_table_check"] = CHECK_DIFFERENT
            return blocked([FEATURE_TABLE_DIFFERS])
        checks["feature_table_check"] = CHECK_EQUAL
        handle.seek(0)
        parquet = pq.ParquetFile(handle)
        if not set(columns) <= set(parquet.schema_arrow.names):
            return blocked(["feature-table-column-missing"])
        rows = parquet.read(columns=columns).to_pandas()
    if not _integer_without_missing(rows[common.KEY_COLUMN]):
        return blocked(["feature-table-key-not-integer"])
    reasons = check_development_identifiers(
        identifiers, rows[common.KEY_COLUMN].to_numpy(), split_file_sha256, pinned_split_file_sha256
    )
    checks["feature_identifiers_check"] = CHECK_DIFFERENT if reasons else CHECK_EQUAL
    if reasons:
        return blocked(reasons)
    development = membership.merge(rows, on=common.KEY_COLUMN, how="left", validate="one_to_one")
    reasons = development_form_problems(development, numeric, string)
    if reasons:
        return blocked(reasons)
    return DevelopmentLoad(
        status=LOADED,
        reasons=[],
        development=development[columns].reset_index(drop=True),
        folds=development[FOLD_COLUMN].to_numpy(dtype=np.int64),
        split_file_sha256=split_file_sha256,
        feature_table_sha256=feature_table_sha256,
        checks=checks,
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


def fold_job_spec(job, configurations, run_directory, fold_artifacts=False, accepted_cases=(), *,
                  u_scoring=False, returns_margins=False, writes_fold_records=False, allow_plan_rows=False) -> dict:
    """Return the validated specification that a child receives for one fold-job.

    ``job`` names the job kind, the model, the configuration and the outer fold, and may give tuned
    parameters, the baseline learning rate of a booster, a weighting and a smaller N_max. A timing run
    holds only timing jobs and writes no fold artifacts; a run that writes fold artifacts holds no timing
    job, and only its T and X configuration jobs write them; a U scoring run holds only U scoring jobs and
    writes no fold artifacts. The child receives the entries of the accepted-case list that name its model
    and fold. With ``returns_margins`` the child also sends the raw margins of its validation rows, and with
    ``writes_fold_records`` it writes the per-fold records in its fold-job directory, which only a configuration job
    of ``PER_FOLD_RECORD_CONFIGURATIONS`` may do; each adds one key to the specification, absent otherwise. A job that
    writes per-fold records without the fold artifacts also carries ``writes_fold_artifacts`` set to False, so the
    specification of a T or X job is unchanged. ``allow_plan_rows`` only widens the check of the list and adds no key.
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
    if u_scoring:
        if job_kind != U_SCORING_JOB or fold_artifacts:
            raise ValueError("a U scoring run holds only U scoring jobs and writes no fold artifacts")
    elif job_kind == U_SCORING_JOB or (job_kind in TIMING_JOB_KINDS) == fold_artifacts:
        raise ValueError("a timing run holds only timing jobs and writes no fold artifacts; another run holds none")
    configuration = configurations[name]
    if set(configuration) != set(CONFIGURATION_FIELDS):
        raise ValueError(f"a configuration has exactly the fields {CONFIGURATION_FIELDS}")
    writes = fold_artifacts and job_kind == "configuration" and name in FOLD_ARTIFACT_CONFIGURATIONS
    records = fold_artifacts and job_kind == "configuration" and name in PER_FOLD_RECORD_CONFIGURATIONS
    if writes_fold_records and not records:
        raise ValueError(
            "per-fold records are written only for a configuration job of " + ", ".join(PER_FOLD_RECORD_CONFIGURATIONS)
        )
    directory = writes or (records and writes_fold_records)
    accepted = [
        {field: case[field] for field in ("predictor", "case", "row")}
        for case in check_accepted_cases(list(accepted_cases), allow_plan_rows=allow_plan_rows)
        if case["model"] == model and case["fold"] == fold
    ]
    specification = {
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
        "fold_artifact_directory": str(artifacts.fold_job_directory(run_directory, fold, model)) if directory else None,
        "accepted_cases": accepted,
    }
    if returns_margins:
        specification["returns_margins"] = True
    if writes_fold_records:
        specification["writes_fold_records"] = True
        if not writes:
            specification["writes_fold_artifacts"] = False
    return specification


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


def class_weight_record(labels) -> dict:
    """Return the weight record of a class-weighted fold-job: the weight of each class, from the outer fold-train
    counts, which every fit of the fold-job uses."""
    weights = fold_procedure.class_weights(labels)
    return {
        "mechanism": fold_procedure.CLASS_WEIGHTING,
        "fit": artifacts.EVERY_FIT,
        "partition": artifacts.OUTER_FOLD_TRAIN,
        "class_weights": {"negative": float(weights[labels == 0][0]), "positive": float(weights[labels == 1][0])},
    }


def sampling_record(mechanism, fit, partition, identifiers) -> dict:
    """Return the sampling record of one fit: the partition its rows were drawn from and the row-identity hash of the
    rows it received, repeats included."""
    return {
        "mechanism": mechanism,
        "fit": fit,
        "partition": partition,
        "rows_identifiers_sha256": artifacts.identifiers_sha256(identifiers),
    }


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


def _fit_booster(spec, train_matrix, labels, valid_matrix, identifiers, record, weighting_records=None):
    """Fit a booster by early stopping on the inner split and a refit; return its predictions and the refit model,
    or None twice when its stop is not confirmed.

    For a resampled fold-job the sampling record of each fit is appended to ``weighting_records`` when it is given.
    """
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
    resampled = weighting in fold_procedure.RESAMPLING and weighting_records is not None
    if resampled:
        weighting_records.append(
            sampling_record(weighting, artifacts.INNER_FIT, artifacts.INNER_FIT_PART, identifiers[inner_rows])
        )
    if fold["status"] != fold_procedure.CONFIRMED:
        record.update(status=BLOCKED, reasons=[STOP_REASONS[fold["status"]]], scope=fold["scope"], estimator_fit_calls=1)
        return None, None
    refit_rows = _training_positions(labels, weighting)
    if refit_rows.size != fold["refit_rows_supplied"]:
        raise RuntimeError("the refit rows differ from the rows the fold procedure supplied")
    record["fitted_steps"].append(artifacts.fitted_step("booster_refit", identifiers[refit_rows]))
    if resampled:
        weighting_records.append(
            sampling_record(weighting, artifacts.REFIT, artifacts.OUTER_FOLD_TRAIN, identifiers[refit_rows])
        )
    record["estimator_fit_calls"] = 2
    clock = time.perf_counter()
    predictions = fold["model"].predict_proba(valid_matrix)[:, 1]
    record["stages"]["predict"] = _seconds_since(clock)
    if not np.array_equal(predictions, fold["oof"]):
        raise RuntimeError("the refit predictions differ from those of the fold procedure")
    return predictions, fold["model"]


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
    weighting_records = []
    if spec["weighting"] == fold_procedure.CLASS_WEIGHTING:
        weighting_records.append(class_weight_record(labels))
    if model in BOOSTERS:
        predictions, fitted = _fit_booster(
            spec, train_matrix, labels, valid_matrix, identifiers, record, weighting_records
        )
    else:
        if estimator is None:
            params = spec["params"]
            estimator = fold_procedure.logistic_regression(params) if model == LR else fold_procedure.random_forest(params)
        predictions = _fit_single(spec, estimator, train_matrix, labels, valid_matrix, identifiers, record)
        fitted = estimator
    if predictions is None:
        return FoldJobResult(record=record, predictions=None)
    if spec["job_kind"] in U_JOB_KINDS:
        record["u_library_defaults"] = fold_procedure.u_library_defaults(model, fitted)
    record["prediction_dtype"] = str(predictions.dtype)
    margins = None
    if spec["job_kind"] == U_SCORING_JOB or spec.get("returns_margins"):
        margins = fold_procedure.raw_margin(model, fitted, valid_matrix)
    if spec.get("fold_artifact_directory") is not None:
        clock = time.perf_counter()
        if spec.get("writes_fold_artifacts", True):
            record["fold_artifacts"] = artifacts.write_fold_artifacts(
                spec["fold_artifact_directory"], preprocessor, labels, spec["eligible_predictors"],
                spec["excluded_sources"],
            )
        if spec.get("writes_fold_records"):
            record["fold_artifacts"].update(
                artifacts.write_fold_records(
                    spec["fold_artifact_directory"], record, preprocessor, fitted, spec["weighting"],
                    weighting_records=weighting_records if spec["weighting"] is not None else None,
                )
            )
        stages["output_write"] += _seconds_since(clock)
    return FoldJobResult(record=record, predictions=np.asarray(predictions, dtype=np.float64), margins=margins)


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


def _process_facts(code_root, sent_predictions_sha256, environment_names, sent_margins_sha256=None) -> dict:
    import src

    return {
        "sent_margins_sha256": sent_margins_sha256,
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
    device first. The predictions, and the margins of a job that returns them, are sent before the record, so that the
    record holds the time taken to send them and the SHA-256 of the bytes sent. An error record names the
    exception type only, never its message.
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
        sent_sha256, margins_sha256 = None, None
        if result.predictions is not None:
            payload = result.predictions.astype("<f8").tobytes()
            _write_frame(frames, PREDICTIONS, payload)
            sent_sha256 = artifacts.sha256_bytes(payload)
        if result.margins is not None:
            payload = result.margins.astype("<f8").tobytes()
            _write_frame(frames, MARGINS, payload)
            margins_sha256 = artifacts.sha256_bytes(payload)
        result.record["stages"]["output_write"] += _seconds_since(clock)
        record = {**result.record, **_process_facts(code_root, sent_sha256, environment_names, margins_sha256)}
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
    and exit code 0; a margin frame, when there is one, is checked in the same way.
    """
    if timed_out:
        return TIMEOUT, ["fold-job-timeout"], None, None
    tags = [tag for tag, _, _ in frames]
    payloads = {tag: payload for tag, payload, _ in frames}
    if malformed or len(tags) != len(set(tags)) or not set(tags) <= {READY, PREDICTIONS, MARGINS, RECORD}:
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
        margins = payloads.get(MARGINS)
        if margins is not None and (
            len(margins) != _LENGTH.size * expected_rows or artifacts.sha256_bytes(margins) != record["sent_margins_sha256"]
        ):
            return PROTOCOL_ERROR, ["margin-bytes-differ"], record, None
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


def _start_child(arguments, work_directory, threads=THREADS) -> subprocess.Popen:
    """Start one child with pipes on its standard input and output, its standard error discarded, in its own
    process group, in ``work_directory`` and in the environment of ``child_environment``."""
    return subprocess.Popen(
        arguments,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        cwd=work_directory,
        env=child_environment(work_directory, threads),
        start_new_session=True,
    )


def run_fold_job(spec, fold_data, *, code_root, work_directory, python=None, timeout=FOLD_JOB_TIMEOUT_SECONDS,
                 threads=THREADS) -> FoldJobOutcome:
    """Run one fold-job in its own child process and classify its result.

    The child imports the code under ``code_root`` in an isolated interpreter, in the environment of
    ``child_environment``, in its own process group, with its standard error discarded. Past ``timeout``
    seconds it is terminated. Completed predictions are hashed against the validation row positions. A U
    scoring job, or a job whose specification asks for them, of a model with a raw margin must send its margins, and
    no other job may.
    """
    # The child works in another directory, so every path it receives is absolute.
    work_directory = Path(work_directory).absolute()
    payloads = [artifacts.canonical_json(spec), _parquet_bytes(fold_data.train), _parquet_bytes(fold_data.valid)]
    started = time.perf_counter()
    process = _start_child(
        [python or sys.executable, "-I", "-B", "-c", CHILD_ENTRY, str(Path(code_root).absolute())], work_directory,
        threads,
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
    prediction, values, margins = None, None, None
    if status == COMPLETED:
        margin_payload = next((frame for tag, frame, _ in reader.frames if tag == MARGINS), None)
        expects_margins = (spec["job_kind"] == U_SCORING_JOB or bool(spec.get("returns_margins"))) and spec["model"] != RF
        if expects_margins != (margin_payload is not None):
            status, reasons = PROTOCOL_ERROR, ["margins-do-not-match-the-job"]
        else:
            values = np.frombuffer(payload, dtype="<f8").astype(np.float64)
            if margin_payload is not None:
                margins = np.frombuffer(margin_payload, dtype="<f8").astype(np.float64)
            prediction = prediction_hash(fold_data.valid_positions, values)
            if prediction["status"] != HASHED:
                status, reasons, values, margins = BLOCKED, [prediction["reason"]], None, None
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
    return FoldJobOutcome(status=status, entry=entry, values=values, margins=margins)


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
                  rerun_tolerance=0.0, accepted_cases=(), u_scoring=None, development_checks=None, python=None,
                  timeout=FOLD_JOB_TIMEOUT_SECONDS, threads=THREADS) -> dict:
    """Run fold-jobs one at a time, each in its own child, and write the fold-job log and the run manifest.

    The column guard runs on every configuration before the run directory is created. The storage check runs
    after every fold-job. The run halts at the first fold-job that does not complete, at the first path the
    storage check lists, which also blocks a completed fold-job, or at a fold-0 U job and re-run job of the
    same model whose predictions differ by more than ``rerun_tolerance`` or do not cover the same rows.
    Predictions stay in memory; only their hashes are logged. Return the manifest.

    With ``u_scoring`` (a ``UScoringInputs``) the run is a U scoring run: it holds only U scoring jobs; when it
    does not halt it writes the out-of-fold predictions of each model whose five folds completed, and its
    manifest records the approval, the cross-version flag and the hash comparison with the timing record. With
    ``development_checks`` the manifest records the outcome of each check of the loaded rows.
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
    scoring = u_scoring is not None
    specs = [
        fold_job_spec(job, configurations, run_directory, fold_artifacts, accepted_cases, u_scoring=scoring)
        for job in jobs
    ]
    for spec in specs:
        if spec["fold"] not in fold_data:
            raise ValueError(f"no rows given for fold {spec['fold']}")
    for data in fold_data.values():
        _check_fold_data(data)
    run_directory.mkdir(parents=True, exist_ok=False)
    work_directory = run_directory / artifacts.WORK_DIRECTORY_NAME
    work_directory.mkdir()
    log_path = run_directory / artifacts.FOLD_JOB_LOG_NAME
    entries, comparisons, held, scored = [], [], {}, {}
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
        violations = artifacts.storage_violations(run_directory, fold_artifacts, scoring)
        if violations and outcome.status == COMPLETED:
            outcome = FoldJobOutcome(
                status=BLOCKED, entry={**outcome.entry, "status": BLOCKED, "reasons": [STORAGE_VIOLATION]}, values=None
            )
        artifacts.append_log_record(log_path, outcome.entry)
        entries.append(outcome.entry)
        if outcome.status != COMPLETED or violations:
            halted = True
            break
        if scoring:
            scored.setdefault(spec["model"], {})[spec["fold"]] = (
                fold_data[spec["fold"]].valid_positions, outcome.values, outcome.margins,
            )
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
    if scoring and not halted:
        for model, folds in scored.items():
            if set(folds) == set(artifacts.FOLDS):
                _write_model_predictions(run_directory, model, folds, u_scoring.labels)
    manifest = {
        "schema_version": artifacts.SCHEMA_VERSION,
        **run_metadata,
        "run_kind": U_SCORING_RUN if scoring else FOLD_ARTIFACT_RUN if fold_artifacts else TIMING_RUN,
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
        "storage_violations": artifacts.storage_violations(run_directory, fold_artifacts, scoring),
        "artifacts": artifacts.directory_artifacts(run_directory),
    }
    if development_checks is not None:
        manifest["development_checks"] = dict(development_checks)
    if scoring:
        manifest.update(
            approval=u_scoring.approval,
            cross_version_change=bool(u_scoring.cross_version_change),
            u_hash_comparison=artifacts.compare_u_hashes(
                u_scoring.timing_manifest, {"fold_jobs": entries}, u_scoring.cross_version_change
            ),
        )
    artifacts.write_run_manifest(run_directory, manifest)
    return manifest


def _write_model_predictions(run_directory, model, folds, labels) -> None:
    """Write the out-of-fold predictions of one model of a U scoring run from its five folds held in memory."""
    order = sorted(folds)
    positions = np.concatenate([folds[fold][0] for fold in order])
    values = np.concatenate([folds[fold][1] for fold in order])
    fold_numbers = np.concatenate([np.full(folds[fold][0].size, fold, dtype=np.int64) for fold in order])
    margins = None if model == RF else np.concatenate([folds[fold][2] for fold in order])
    artifacts.write_oof_predictions(
        Path(run_directory) / artifacts.oof_predictions_path(model), fold_numbers, positions,
        np.asarray(labels)[positions], values, margins,
    )


class LaunchRefused(ValueError):
    """A launcher input is missing, malformed or does not match what it must match."""


def _u_job(job_kind, model, fold) -> dict:
    # U takes the library defaults of the tuned parameters and, for the boosters, of the learning rate.
    return {"job_kind": job_kind, "model": model, "configuration": "U", "fold": fold, "baseline": model in BOOSTERS}


def _pilot_job(model, fold) -> dict:
    return {"job_kind": "pilot", "model": model, "configuration": "pilot", "fold": fold,
            "params": dict(PILOT_PARAMS[model])}


def timing_jobs(stage) -> list:
    """Return the fold-jobs of one stage of the timing run, in launch order.

    Stage 1 holds, per model, the U job, the U re-run job and the pilot job on fold 0; stage 2 holds, per fold 1 to
    4 and per model, the U job and the pilot job.
    """
    if stage == 1:
        return [
            job for model in artifacts.MODELS
            for job in (_u_job("u", model, 0), _u_job("u_rerun", model, 0), _pilot_job(model, 0))
        ]
    if stage == 2:
        return [
            job for fold in STAGE_TWO_FOLDS for model in artifacts.MODELS
            for job in (_u_job("u", model, fold), _pilot_job(model, fold))
        ]
    raise ValueError(f"stage must be 1 or 2, got {stage!r}")


def u_scoring_jobs() -> list:
    """Return the 25 U scoring jobs: the U job of each model on each outer fold."""
    return [_u_job(U_SCORING_JOB, model, fold) for fold in artifacts.FOLDS for model in artifacts.MODELS]


def _require_sha256(value, name) -> str:
    if not isinstance(value, str) or not _SHA256_TEXT.fullmatch(value):
        raise LaunchRefused(f"{name} must be 64 lowercase hexadecimal characters")
    return value


def load_configuration(path, expected_sha256) -> dict:
    """Return configuration D, the predictor lists of the U and pilot jobs, from the JSON file at ``path``.

    The file is refused unless its SHA-256 is ``expected_sha256`` and it holds exactly the configuration fields,
    each a list of names.
    """
    data = Path(path).read_bytes()
    if artifacts.sha256_bytes(data) != expected_sha256:
        raise LaunchRefused("the configuration file differs from the SHA-256 given with it")
    configuration = json.loads(data.decode("utf-8"))
    if not isinstance(configuration, dict) or set(configuration) != set(CONFIGURATION_FIELDS) or not all(
        isinstance(configuration[field], list) and all(isinstance(name, str) for name in configuration[field])
        for field in CONFIGURATION_FIELDS
    ):
        raise LaunchRefused(f"a configuration file holds exactly the lists {CONFIGURATION_FIELDS}")
    return configuration


def _acceptances(pairs, *, allow_plan_rows=False) -> list:
    acceptances = []
    for commit, row in pairs or []:
        if not _COMMIT.fullmatch(commit) or not _acceptance_row(allow_plan_rows).fullmatch(row):
            raise LaunchRefused("an acceptance names a 40-character commit and the decision row it holds")
        acceptances.append({"commit": commit, "row": row})
    if len({acceptance["row"] for acceptance in acceptances}) != len(acceptances):
        raise LaunchRefused("an acceptance row is named twice")
    return acceptances


def _accepted_inputs(arguments, *, allow_plan_rows=False) -> tuple:
    """Return the accepted-case list and the acceptances of a launch; every listed case needs the commit of its row."""
    if (arguments.accepted_cases is None) != (arguments.accepted_cases_sha256 is None):
        raise LaunchRefused("the accepted-case list and its SHA-256 are given together")
    accepted = []
    if arguments.accepted_cases is not None:
        try:
            accepted = load_accepted_cases(
                arguments.accepted_cases, arguments.accepted_cases_sha256, allow_plan_rows=allow_plan_rows
            )
        except ValueError as error:
            raise LaunchRefused(str(error)) from None
    acceptances = _acceptances(arguments.acceptance, allow_plan_rows=allow_plan_rows)
    rows = {acceptance["row"] for acceptance in acceptances}
    if any(case["row"] not in rows for case in accepted):
        raise LaunchRefused("each accepted case needs the commit of the row that accepted it")
    return accepted, acceptances


def _check_fit_arguments(arguments, run_id_form) -> None:
    if not run_id_form.fullmatch(arguments.run_id):
        raise LaunchRefused("the run identifier does not have the form of its run")
    for name in ("pinned_split_file_sha256", "pinned_feature_table_sha256", "pinned_identifiers_sha256",
                 "pinned_identifiers_source_sha256", "configuration_sha256", "protocol_sha256"):
        _require_sha256(getattr(arguments, name), name)
    if arguments.accepted_cases_sha256 is not None:
        _require_sha256(arguments.accepted_cases_sha256, "accepted_cases_sha256")
    if not _COMMIT.fullmatch(arguments.code_commit):
        raise LaunchRefused("the code commit must be 40 lowercase hexadecimal characters")
    _check_development_paths(arguments)


def _check_development_paths(arguments) -> None:
    # Only the two Development inputs under the repository root may be given; no file is opened here.
    root = Path(arguments.repository_root)
    if not root.is_dir():
        raise LaunchRefused("the repository root is not a directory")
    for given, path, words in ((arguments.split_file, SPLIT_FILE_PATH, "split file"),
                               (arguments.feature_table, FEATURE_TABLE_PATH, "feature table")):
        if Path(given).resolve() != (root / path).resolve():
            raise LaunchRefused(f"the {words} is not the one under the repository root")


def _fit_inputs(arguments, acceptances) -> dict:
    """Return the inputs of a launch as the run manifest records them, each with its source."""
    return {
        "split_file": str(Path(arguments.split_file).absolute()),
        "split_file_pin_sha256": arguments.pinned_split_file_sha256,
        "feature_table": str(Path(arguments.feature_table).absolute()),
        "feature_table_pin_sha256": arguments.pinned_feature_table_sha256,
        "pinned_identifiers_sha256": arguments.pinned_identifiers_sha256,
        "pinned_identifiers_source_key": PINNED_IDENTIFIERS_KEY,
        "pinned_identifiers_source_file_sha256": arguments.pinned_identifiers_source_sha256,
        "configuration_file": str(Path(arguments.configuration_file).absolute()),
        "configuration_sha256": arguments.configuration_sha256,
        "accepted_cases_sha256": arguments.accepted_cases_sha256,
        "acceptances": acceptances,
    }


def _run_metadata(arguments, inputs) -> dict:
    return {
        "run_id": arguments.run_id,
        "code_commit": arguments.code_commit,
        "protocol_version": arguments.protocol_version,
        "protocol_sha256": arguments.protocol_sha256,
        "inputs": inputs,
    }


def _load_for_launch(arguments, configurations) -> DevelopmentLoad:
    return load_development_rows(
        arguments.repository_root, configurations, pinned_split_file_sha256=arguments.pinned_split_file_sha256,
        pinned_identifiers_sha256=arguments.pinned_identifiers_sha256,
        pinned_feature_table_sha256=arguments.pinned_feature_table_sha256,
    )


def _verified_manifest(path, expected_sha256) -> dict:
    data = Path(path).read_bytes()
    if artifacts.sha256_bytes(data) != _require_sha256(expected_sha256, "the stage-1 manifest SHA-256"):
        raise LaunchRefused("the stage-1 manifest differs from the one the gate decision names")
    return json.loads(data.decode("utf-8"))


def _shared_stage_values(manifest) -> tuple:
    inputs = manifest.get("inputs") if isinstance(manifest.get("inputs"), dict) else {}
    return (*(manifest.get(name) for name in SHARED_STAGE_FIELDS), *(inputs.get(name) for name in SHARED_STAGE_INPUTS))


def _report(word, reasons) -> int:
    print(f"{word}: " + ", ".join(dict.fromkeys(reasons)))
    return 2


def launch_timing_stage(arguments, stage) -> int:
    """Launch one stage of the timing run and print one status line with the SHA-256 of its manifest.

    The Development rows are loaded once and checked against their pins before any fold-job; stage 2 needs
    the stage-1 manifest that the gate decision names, completed with an empty storage check, and the code commit,
    protocol, configuration and pinned inputs of stage 1.
    """
    _check_fit_arguments(arguments, TIMING_RUN_ID)
    configuration = load_configuration(arguments.configuration_file, arguments.configuration_sha256)
    accepted, acceptances = _accepted_inputs(arguments)
    inputs = {"stage": stage, **_fit_inputs(arguments, acceptances)}
    if stage == 2:
        first = _verified_manifest(arguments.stage_1_manifest, arguments.stage_1_manifest_sha256)
        first_inputs = first.get("inputs") if isinstance(first.get("inputs"), dict) else {}
        if (first.get("run_kind") != TIMING_RUN or first_inputs.get("stage") != 1 or first.get("halted") is not False
                or first.get("storage_violations") != []):
            raise LaunchRefused("stage 2 needs a completed stage-1 manifest with an empty storage check")
        if _shared_stage_values(first) != _shared_stage_values(_run_metadata(arguments, inputs)):
            raise LaunchRefused(STAGES_DIFFER)
        inputs["stage_1_manifest_sha256"] = arguments.stage_1_manifest_sha256
    configurations = {"U": configuration, "pilot": configuration}
    load = _load_for_launch(arguments, configurations)
    if load.status != LOADED:
        return _report("BLOCKED", load.reasons)
    folds = (0,) if stage == 1 else STAGE_TWO_FOLDS
    fold_data = {fold: split_fold(load.development, load.folds, fold) for fold in folds}
    directory = artifacts.run_directory(arguments.artifacts_root, RUN_STEP, arguments.run_id)
    manifest = run_fold_jobs(
        timing_jobs(stage), configurations, fold_data, directory, run_metadata=_run_metadata(arguments, inputs),
        code_root=CODE_ROOT, rerun_tolerance=RERUN_TOLERANCE, accepted_cases=accepted, development_checks=load.checks,
    )
    digest = artifacts.file_sha256(directory / artifacts.MANIFEST_NAME)
    print(f"TIMING STAGE {stage}: {'halted' if manifest['halted'] else 'completed'}; manifest SHA-256 {digest}")
    return 2 if manifest["halted"] else 0


def _record_entry(entry, source_sha256, timed, hashed) -> dict:
    job = entry["job"]
    record = {"job": {"job_kind": job["job_kind"], "model": job["model"], "fold": job["fold"]}}
    if timed:
        record.update(
            status=entry["status"],
            total_seconds=entry["total_seconds"],
            child={"stages": {"preprocessing_fit": entry["child"]["stages"]["preprocessing_fit"]}},
        )
    if hashed:
        record["prediction"] = {
            field: entry["prediction"][field] for field in ("status", "prediction_sha256", "row_count", "key_sha256")
        }
    record["source_manifest_sha256"] = source_sha256
    return record


def build_timing_record(stage_1_manifest, stage_1_sha256, stage_2_manifest, stage_2_sha256, acceptances=()) -> dict:
    """Return the timing record that joins the two stages of the timing run in the form the scorer reads.

    It holds exactly one entry for each of the 25 U jobs, fold 0 from stage 1 and folds 1 to 4 from stage 2, with
    its prediction hash, and for each of the 20 pilot jobs of folds 1 to 4; each stage-2 entry carries its status
    and timing record, and every entry the SHA-256 of the manifest it comes from. Refused: the same manifest for
    both stages, a manifest of another kind or stage, a halted one, one whose storage check lists a path, a
    relaunched stage without the commit of each of its acceptance rows, a stage-2 manifest that names another stage-1
    manifest, stages that differ in their code commit, protocol, configuration or pinned inputs, a job given twice
    and a missing job.
    """
    if stage_1_sha256 == stage_2_sha256:
        raise ValueError("the two stages are given the same manifest")
    given = {acceptance["row"]: acceptance["commit"] for acceptance in acceptances}
    for manifest, stage in ((stage_1_manifest, 1), (stage_2_manifest, 2)):
        inputs = manifest.get("inputs") if isinstance(manifest.get("inputs"), dict) else {}
        if manifest.get("run_kind") != TIMING_RUN or inputs.get("stage") != stage:
            raise ValueError(f"the stage-{stage} manifest is not a timing run of stage {stage}")
        if manifest.get("halted") is not False:
            raise ValueError(f"the stage-{stage} manifest is halted")
        if manifest.get("storage_violations") != []:
            raise ValueError(f"the storage check of the stage-{stage} manifest lists a path")
        recorded = {item["row"]: item["commit"] for item in inputs.get("acceptances") or []}
        for case in manifest.get("accepted_cases") or []:
            if given.get(case["row"]) is None or given[case["row"]] != recorded.get(case["row"]):
                raise ValueError(f"the relaunched stage {stage} needs the commit of its acceptance row")
    if stage_2_manifest["inputs"].get("stage_1_manifest_sha256") != stage_1_sha256:
        raise ValueError("the stage-2 manifest names another stage-1 manifest")
    if _shared_stage_values(stage_1_manifest) != _shared_stage_values(stage_2_manifest):
        raise ValueError(STAGES_DIFFER)
    wanted = {(artifacts.U_JOB, model, 0): (stage_1_sha256, False) for model in artifacts.MODELS}
    for fold in STAGE_TWO_FOLDS:
        for model in artifacts.MODELS:
            wanted[(artifacts.U_JOB, model, fold)] = (stage_2_sha256, True)
            wanted[("pilot", model, fold)] = (stage_2_sha256, True)
    entries, seen = [], set()
    try:
        for manifest, digest in ((stage_1_manifest, stage_1_sha256), (stage_2_manifest, stage_2_sha256)):
            for entry in manifest["fold_jobs"]:
                job = entry["job"]
                key = (job["job_kind"], job["model"], job["fold"])
                if key not in wanted or wanted[key][0] != digest:
                    continue
                if key in seen:
                    raise ValueError("a job is given twice")
                seen.add(key)
                entries.append(_record_entry(entry, digest, timed=wanted[key][1], hashed=key[0] == artifacts.U_JOB))
    except (KeyError, TypeError) as error:
        raise ValueError("a fold-job entry lacks a field that the timing record needs") from error
    if seen != set(wanted):
        raise ValueError("the stages do not hold every job that the timing record needs")
    return {"run_kind": TIMING_RECORD, "fold_jobs": entries}


def write_timing_record(record_directory, record) -> str:
    """Write the timing record as the only file of its new directory, under the manifest name; return its SHA-256."""
    directory = Path(record_directory)
    directory.mkdir(parents=True, exist_ok=False)
    return artifacts.write_run_manifest(directory, record)


def launch_timing_record(arguments) -> int:
    """Write the timing record from the stage-1 manifest the gate decision names and the stage-2 manifest."""
    if not TIMING_RECORD_ID.fullmatch(arguments.record_id):
        raise LaunchRefused("the record identifier does not have the form of a timing record")
    first = _verified_manifest(arguments.stage_1_manifest, arguments.stage_1_manifest_sha256)
    second_bytes = Path(arguments.stage_2_manifest).read_bytes()
    try:
        record = build_timing_record(
            first, arguments.stage_1_manifest_sha256, json.loads(second_bytes.decode("utf-8")),
            artifacts.sha256_bytes(second_bytes), _acceptances(arguments.acceptance),
        )
    except LaunchRefused:
        raise
    except ValueError as error:
        raise LaunchRefused(str(error)) from None
    digest = write_timing_record(artifacts.run_directory(arguments.artifacts_root, RUN_STEP, arguments.record_id), record)
    print(f"TIMING RECORD: written; SHA-256 {digest}")
    return 0


def run_approval_check(repository_root, approval_code, timing_record_directory, scoring_runs_directory, *,
                       code_root=CODE_ROOT, python=None, timeout=APPROVAL_CHECK_TIMEOUT_SECONDS,
                       work_parent=None) -> dict:
    """Run the scorer's approval check for the launcher in a child process of its own and return its outcome.

    The child imports the scoring module in an isolated interpreter and the cleaned environment, in a temporary
    work directory made under ``work_parent`` (the system temporary folder when it is None) and removed after the
    call; a child that times out, fails or answers in another form blocks.
    """
    request = artifacts.canonical_json({
        "repository_root": str(Path(repository_root).absolute()),
        "approval_code": approval_code,
        "timing_record_directory": str(Path(timing_record_directory).absolute()),
        "scoring_runs_directory": str(Path(scoring_runs_directory).absolute()),
    })
    with tempfile.TemporaryDirectory(dir=work_parent) as work:
        process = _start_child(
            [python or sys.executable, "-I", "-B", "-c", APPROVAL_CHECK_ENTRY, str(Path(code_root).absolute())], work,
        )
        try:
            output, _ = process.communicate(request, timeout=timeout)
        except subprocess.TimeoutExpired:
            _signal_group(process.pid, signal.SIGKILL)
            process.communicate()
            return {"status": BLOCKED, "reasons": ["approval-check-timeout"]}
    try:
        outcome = json.loads(output.decode("utf-8"))
    except ValueError:
        outcome = None
    if process.returncode != 0 or not isinstance(outcome, dict) or outcome.get("status") not in (APPROVED, BLOCKED):
        return {"status": BLOCKED, "reasons": ["approval-check-failed"]}
    return outcome


def launch_u_scoring(arguments) -> int:
    """Launch the U scoring run after the approval check and print one status line with its hash comparison.

    Nothing is loaded or fitted unless the approval check, run in its own child, approves; the run then persists
    one out-of-fold file per model and records the hash comparison with the timing record.
    """
    _check_fit_arguments(arguments, U_SCORING_RUN_ID)
    configuration = load_configuration(arguments.configuration_file, arguments.configuration_sha256)
    accepted, acceptances = _accepted_inputs(arguments)
    record_path = Path(arguments.timing_record_directory) / artifacts.MANIFEST_NAME
    record_bytes = record_path.read_bytes()
    timing_manifest = json.loads(record_bytes.decode("utf-8"))
    if not isinstance(timing_manifest, dict) or timing_manifest.get("run_kind") != TIMING_RECORD:
        raise LaunchRefused("the timing-record directory holds no timing record")
    approval = run_approval_check(
        arguments.repository_root, arguments.approval_code, arguments.timing_record_directory,
        arguments.scoring_runs_directory,
    )
    if approval.get("status") != APPROVED:
        return _report("BLOCKED", approval.get("reasons") or ["approval-check-failed"])
    configurations = {"U": configuration}
    load = _load_for_launch(arguments, configurations)
    if load.status != LOADED:
        return _report("BLOCKED", load.reasons)
    cross_version_change = arguments.cross_version_change == "yes"
    inputs = {
        **_fit_inputs(arguments, acceptances),
        "approval_code": arguments.approval_code,
        "timing_record_sha256": artifacts.sha256_bytes(record_bytes),
        "cross_version_change": cross_version_change,
    }
    scoring = UScoringInputs(
        labels=load.development[common.LABEL_COLUMN].to_numpy(), timing_manifest=timing_manifest,
        cross_version_change=cross_version_change, approval=approval,
    )
    fold_data = {fold: split_fold(load.development, load.folds, fold) for fold in artifacts.FOLDS}
    directory = artifacts.run_directory(arguments.artifacts_root, RUN_STEP, arguments.run_id)
    manifest = run_fold_jobs(
        u_scoring_jobs(), configurations, fold_data, directory, run_metadata=_run_metadata(arguments, inputs),
        code_root=CODE_ROOT, accepted_cases=accepted, u_scoring=scoring, development_checks=load.checks,
    )
    comparison = manifest["u_hash_comparison"]["hash_comparison"]
    digest = artifacts.file_sha256(directory / artifacts.MANIFEST_NAME)
    state = "halted" if manifest["halted"] else "completed"
    print(f"U SCORING RUN: {state}; hash_comparison {comparison}; manifest SHA-256 {digest}")
    return 0 if comparison == artifacts.EQUAL and not manifest["halted"] else 2


INVALID_ARGUMENTS = "REFUSED: invalid arguments"


class _LauncherParser(argparse.ArgumentParser):
    """An argument parser that takes no abbreviated option and answers every argument error with one fixed line, which
    never repeats an argument or its value, and exit status 2."""

    def __init__(self, *args, **kwargs):
        kwargs.setdefault("allow_abbrev", False)
        super().__init__(*args, **kwargs)

    def error(self, message):
        print(INVALID_ARGUMENTS)
        raise SystemExit(2)


def _add_fit_arguments(command) -> None:
    command.add_argument("--repository-root", required=True, type=Path)
    command.add_argument("--split-file", required=True, type=Path)
    command.add_argument("--pinned-split-file-sha256", required=True)
    command.add_argument("--feature-table", required=True, type=Path)
    command.add_argument("--pinned-feature-table-sha256", required=True)
    command.add_argument("--pinned-identifiers-sha256", required=True)
    command.add_argument("--pinned-identifiers-source-sha256", required=True)
    command.add_argument("--configuration-file", required=True, type=Path)
    command.add_argument("--configuration-sha256", required=True)
    command.add_argument("--artifacts-root", required=True, type=Path)
    command.add_argument("--run-id", required=True)
    command.add_argument("--code-commit", required=True)
    command.add_argument("--protocol-version", required=True, type=int)
    command.add_argument("--protocol-sha256", required=True)
    command.add_argument("--accepted-cases", type=Path)
    command.add_argument("--accepted-cases-sha256")
    command.add_argument("--acceptance", nargs=2, action="append", metavar=("COMMIT", "ROW"))


def main(argv=None) -> int:
    """Run one launcher command and print one status line; return 0 when it ended as required and 2 otherwise.

    An argument error prints ``INVALID_ARGUMENTS`` and exits with status 2 before any command runs.
    """
    parser = _LauncherParser(
        prog="runner", description="Launch a stage of the timing run, write the timing record or launch the U scoring run."
    )
    commands = parser.add_subparsers(dest="command", required=True)
    first = commands.add_parser("timing-stage-1", help="the 15 fold-jobs on fold 0; the run then stops for the gate")
    second = commands.add_parser("timing-stage-2", help="the 40 fold-jobs on folds 1 to 4, after the gate")
    scoring = commands.add_parser("u-scoring", help="the 25 U scoring jobs, after the approval check")
    record = commands.add_parser("timing-record", help="the timing record that joins the two stages")
    for command in (first, second, scoring):
        _add_fit_arguments(command)
    for command in (second, record):
        command.add_argument("--stage-1-manifest", required=True, type=Path)
        command.add_argument("--stage-1-manifest-sha256", required=True)
    scoring.add_argument("--approval-code", required=True)
    scoring.add_argument("--timing-record-directory", required=True, type=Path)
    scoring.add_argument("--scoring-runs-directory", required=True, type=Path)
    scoring.add_argument("--cross-version-change", required=True, choices=("yes", "no"))
    record.add_argument("--stage-2-manifest", required=True, type=Path)
    record.add_argument("--artifacts-root", required=True, type=Path)
    record.add_argument("--record-id", required=True)
    record.add_argument("--acceptance", nargs=2, action="append", metavar=("COMMIT", "ROW"))
    arguments = parser.parse_args(argv)
    try:
        if arguments.command == "timing-stage-1":
            return launch_timing_stage(arguments, 1)
        if arguments.command == "timing-stage-2":
            return launch_timing_stage(arguments, 2)
        if arguments.command == "timing-record":
            return launch_timing_record(arguments)
        return launch_u_scoring(arguments)
    except LaunchRefused as refusal:
        print(f"REFUSED: {refusal}")
        return 2
    except Exception as error:  # noqa: BLE001
        # Only the type is shown: the message of an error raised while the rows are read could quote a data value.
        print(f"ERROR: {type(error).__name__}")
        return 2


if __name__ == "__main__":
    sys.exit(main())
