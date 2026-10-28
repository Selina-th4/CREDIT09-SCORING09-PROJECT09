"""Records and artifact files of a run: hashes, the column map, the WOE tables, the run manifest and storage checks.

Every file is written once, whole, and never replaced. The WOE tables hold fold-train class counts, so they
stay in the run directory and only their SHA-256 values enter the run manifest.
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq

from . import pipeline_common as common
from .pipeline_onehot import MISSING_INDICATOR, NUMERIC, ONE_HOT
from .pipeline_woe import ALL, WOE, WoePreprocessor, woe_and_iv

SCHEMA_VERSION = "1"
MODELS = ("lr_woe", "lr", "rf", "xgboost", "lightgbm")
FOLDS = (0, 1, 2, 3, 4)
RUN_STEPS = ("step-3-3", "step-3-4", "step-3-5", "step-3-6", "step-3-7", "step-3-8")

MANIFEST_NAME = "run-manifest.json"
FOLD_JOB_LOG_NAME = "fold-jobs.jsonl"
WORK_DIRECTORY_NAME = "work"
COLUMN_MAP_NAME = "column-map.parquet"
WOE_TABLE_NAME = "woe-table.parquet"
WOE_SELECTION_NAME = "woe-selection.parquet"
FOLD_ARTIFACT_NAMES = (COLUMN_MAP_NAME, WOE_TABLE_NAME, WOE_SELECTION_NAME)
OOF_PREDICTIONS_NAME = "oof-predictions.parquet"
OOF_COLUMNS = ("fold", "row_position", "label", "probability")

COLUMN_KINDS = (NUMERIC, MISSING_INDICATOR, ONE_HOT, WOE)
WOE_TOLERANCE = 1e-12
_SAFE_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")

COLUMN_MAP_SCHEMA = pa.schema(
    [
        ("position", pa.int64()),
        ("transformed_column", pa.string()),
        ("source_predictor", pa.string()),
        ("kind", pa.string()),
        ("category", pa.string()),
    ]
)
WOE_TABLE_SCHEMA = pa.schema(
    [
        ("source_predictor", pa.string()),
        ("bin_id", pa.int64()),
        ("bin_kind", pa.string()),
        ("lower", pa.float64()),
        ("upper", pa.float64()),
        ("category", pa.string()),
        ("good_count", pa.int64()),
        ("bad_count", pa.int64()),
        ("woe", pa.float64()),
    ]
)
WOE_SELECTION_SCHEMA = pa.schema(
    [
        ("source_predictor", pa.string()),
        ("iv", pa.float64()),
        ("iv_rank", pa.int64()),
        ("selected", pa.bool_()),
        ("bins_requested", pa.int64()),
        ("bins_actual", pa.int64()),
    ]
)


class ArtifactConstraintError(ValueError):
    """An artifact breaks one of the constraints its format sets."""


def sha256_bytes(data: bytes) -> str:
    """Return the SHA-256 of ``data`` as 64 lowercase hexadecimal characters."""
    return hashlib.sha256(data).hexdigest()


def file_sha256(path) -> str:
    """Return the SHA-256 of the bytes of the file at ``path``."""
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def canonical_json(value) -> bytes:
    """Return ``value`` as canonical JSON: UTF-8, sorted keys, no spaces, shortest float form and a final newline."""
    text = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
    return (text + "\n").encode("utf-8")


def identifiers_sha256(identifiers) -> str:
    """Return the SHA-256 of the identifiers as 8-byte little-endian integers sorted ascending, repeats kept."""
    values = np.asarray(identifiers)
    if values.ndim != 1 or not np.issubdtype(values.dtype, np.integer):
        raise ValueError("the identifiers must be a one-dimensional integer array")
    return sha256_bytes(np.sort(values.astype(np.int64)).astype("<i8").tobytes())


def fitted_step(step, identifiers) -> dict:
    """Return the record of one fitted step: its name, its row count and the SHA-256 of the identifiers of its rows."""
    values = np.asarray(identifiers)
    return {"step": step, "rows": int(values.size), "identifiers_sha256": identifiers_sha256(values)}


def column_guard_record(configuration, numeric_predictors, string_predictors, eligible_predictors) -> dict:
    """Run the column guard on the predictors of one configuration and return its record.

    The guard raises before any record when a key, label or gender column is listed as a predictor, when a
    predictor repeats or when one lies outside the eligible set.
    """
    common.check_predictor_columns(numeric_predictors, string_predictors, eligible_predictors)
    predictors = sorted({*numeric_predictors, *string_predictors})
    return {
        "configuration": configuration,
        "column_guard": "pass",
        "key_column": common.KEY_COLUMN,
        "key_column_is_predictor": common.KEY_COLUMN in predictors,
        "predictor_set_sha256": sha256_bytes(canonical_json(predictors)),
    }


def run_directory(artifacts_root, step, run_id) -> Path:
    """Return the directory of run ``run_id`` of ``step`` under the untracked artifacts root."""
    if step not in RUN_STEPS:
        raise ValueError(f"step must be one of {RUN_STEPS}, got {step!r}")
    if not isinstance(run_id, str) or not _SAFE_NAME.fullmatch(run_id):
        raise ValueError("a run identifier is one path component of letters, digits, '.', '_' and '-'")
    return Path(artifacts_root) / "phase3" / step / run_id


def fold_job_directory(run_directory_path, fold, model) -> Path:
    """Return the directory of the per-fold artifacts of one model on one outer fold."""
    if fold not in FOLDS or model not in MODELS:
        raise ValueError(f"no fold-job directory for fold {fold!r} and model {model!r}")
    return Path(run_directory_path) / f"fold-{fold}" / model


def column_map_rows(schema, eligible_predictors, excluded_sources=()) -> list:
    """Return the column map of one fold-job from the schema of its fitted preprocessing.

    Each row maps one column of the transformed matrix, in matrix order, to the predictor it derives from.
    The key column, a predictor outside the eligible set of the configuration and an excluded predictor are
    refused as a source.
    """
    eligible = set(eligible_predictors)
    excluded = set(excluded_sources)
    names = [entry["transformed_column"] for entry in schema]
    if len(set(names)) != len(names):
        raise ArtifactConstraintError("a transformed column name repeats")
    rows = []
    for position, entry in enumerate(schema):
        source, kind, category = entry["source_predictor"], entry["kind"], entry["category"]
        if source == common.KEY_COLUMN:
            raise ArtifactConstraintError("the key column is the source of a transformed column")
        if source not in eligible:
            raise ArtifactConstraintError(f"source predictor outside the eligible set: {source}")
        if source in excluded:
            raise ArtifactConstraintError(f"source predictor excluded from this configuration: {source}")
        if kind not in COLUMN_KINDS:
            raise ArtifactConstraintError(f"unknown column kind: {kind}")
        if (kind == ONE_HOT) != (category is not None):
            raise ArtifactConstraintError(f"only a one-hot column has a category: {entry['transformed_column']}")
        rows.append(
            {
                "position": position,
                "transformed_column": str(entry["transformed_column"]),
                "source_predictor": source,
                "kind": kind,
                "category": category,
            }
        )
    return rows


def woe_tables(preprocessor) -> tuple:
    """Return the bin rows and the selection rows of a fitted WOE preprocessing, predictors in configured order."""
    names = [*preprocessor.numeric_predictors, *preprocessor.string_predictors]
    table = [dict(row) for name in names for row in preprocessor.bins_[name]["table"]]
    selection = [dict(entry) for entry in preprocessor.selection_]
    return table, selection


def check_woe_tables(table, selection, labels, top_k, column_map, eligible_predictors) -> None:
    """Raise unless the WOE tables of one fold meet their constraints.

    Per predictor the bin counts sum to the fold-train class counts and reproduce the WOE values and the
    information value; the selection holds K predictors, or as many as the configuration's eligible
    predictors when K is ``"all"``, and a K above that number fails; no continuous predictor has more bins
    than requested; and the WOE columns of the column map are exactly the selected predictors, one column each.
    """
    labels = np.asarray(labels)
    n_good, n_bad = int((labels == 0).sum()), int((labels == 1).sum())
    names = [entry["source_predictor"] for entry in selection]
    by_predictor = {}
    for row in table:
        by_predictor.setdefault(row["source_predictor"], []).append(row)
    if len(set(names)) != len(names) or set(by_predictor) != set(names):
        raise ArtifactConstraintError("the bin table and the selection name different predictors")
    for entry in selection:
        rows = by_predictor[entry["source_predictor"]]
        if [row["bin_id"] for row in rows] != list(range(len(rows))):
            raise ArtifactConstraintError(f"bin identifiers of {entry['source_predictor']} are not 0 to m - 1")
        good = np.array([row["good_count"] for row in rows], dtype=np.float64)
        bad = np.array([row["bad_count"] for row in rows], dtype=np.float64)
        if good.sum() != n_good or bad.sum() != n_bad:
            raise ArtifactConstraintError(f"bin counts of {entry['source_predictor']} differ from the fold-train counts")
        woe, iv = woe_and_iv(good, bad)
        written = np.array([row["woe"] for row in rows], dtype=np.float64)
        if np.max(np.abs(woe - written)) > WOE_TOLERANCE or abs(iv - entry["iv"]) > WOE_TOLERANCE:
            raise ArtifactConstraintError(f"WOE or IV of {entry['source_predictor']} differ from its counts")
        if entry["bins_requested"] is not None and entry["bins_actual"] > entry["bins_requested"]:
            raise ArtifactConstraintError(f"{entry['source_predictor']} has more bins than requested")
    selected = [entry["source_predictor"] for entry in selection if entry["selected"]]
    # The expected count comes from the configuration's eligible list, never from the selection table itself.
    eligible = len(set(eligible_predictors))
    if top_k != ALL and top_k > eligible:
        raise ArtifactConstraintError("K exceeds the number of eligible predictors of the configuration")
    expected = eligible if top_k == ALL else top_k
    if len(selected) != expected:
        raise ArtifactConstraintError("the number of selected predictors differs from K")
    woe_sources = [row["source_predictor"] for row in column_map if row["kind"] == WOE]
    if len(set(woe_sources)) != len(woe_sources) or set(woe_sources) != set(selected):
        raise ArtifactConstraintError("the WOE columns of the column map differ from the selected predictors")


def _write_parquet(path, rows, schema) -> str:
    path = Path(path)
    if path.exists():
        raise FileExistsError(f"an artifact is never replaced: {path.name}")
    pq.write_table(pa.Table.from_pylist(rows, schema=schema), path)
    return file_sha256(path)


def write_fold_artifacts(directory, preprocessor, labels, eligible_predictors, excluded_sources=()) -> dict:
    """Write the column map of one fold-job and, for the WOE branch, its two WOE tables; return their SHA-256 values.

    ``labels`` are the fold-train labels the preprocessing was fitted with. Every constraint is checked
    before anything is written, so a failed constraint leaves no file. The directory is created here and
    must not exist.
    """
    directory = Path(directory)
    column_map = column_map_rows(preprocessor.schema_, eligible_predictors, excluded_sources)
    tables = None
    if isinstance(preprocessor, WoePreprocessor):
        tables = woe_tables(preprocessor)
        check_woe_tables(*tables, labels, preprocessor.top_k, column_map, eligible_predictors)
    directory.mkdir(parents=True, exist_ok=False)
    written = {COLUMN_MAP_NAME: _write_parquet(directory / COLUMN_MAP_NAME, column_map, COLUMN_MAP_SCHEMA)}
    if tables is not None:
        table, selection = tables
        written[WOE_TABLE_NAME] = _write_parquet(directory / WOE_TABLE_NAME, table, WOE_TABLE_SCHEMA)
        written[WOE_SELECTION_NAME] = _write_parquet(directory / WOE_SELECTION_NAME, selection, WOE_SELECTION_SCHEMA)
    return written


def append_log_record(path, record) -> None:
    """Append one record to a JSON Lines log, as one line of canonical JSON."""
    with open(path, "ab") as handle:
        handle.write(canonical_json(record))


def directory_artifacts(run_directory_path) -> dict:
    """Return the SHA-256 of every file under the run directory except its manifest, by path relative to it."""
    root = Path(run_directory_path)
    return {
        path.relative_to(root).as_posix(): file_sha256(path)
        for path in sorted(root.rglob("*"))
        if path.is_file() and not path.is_symlink() and path.relative_to(root).as_posix() != MANIFEST_NAME
    }


def write_run_manifest(run_directory_path, manifest) -> str:
    """Write the run manifest as canonical JSON and return its SHA-256; an existing manifest is never replaced."""
    path = Path(run_directory_path) / MANIFEST_NAME
    if path.exists():
        raise FileExistsError("a run manifest is never replaced")
    payload = canonical_json(manifest)
    path.write_bytes(payload)
    return sha256_bytes(payload)


def storage_violations(run_directory_path, fold_artifacts=False) -> list:
    """Return the paths under a run directory that the run may not hold, relative to it.

    Every run holds its fold-job log, its manifest and an empty work directory. A run that writes fold
    artifacts also holds the column map and the WOE tables of its fold-job directories. Any other path, a
    prediction file, a temporary file or a model object included, is a violation, and so is a symlink.
    """
    root = Path(run_directory_path)
    allowed_files = {FOLD_JOB_LOG_NAME, MANIFEST_NAME}
    allowed_directories = {WORK_DIRECTORY_NAME}
    if fold_artifacts:
        for fold in FOLDS:
            allowed_directories.add(f"fold-{fold}")
            for model in MODELS:
                allowed_directories.add(f"fold-{fold}/{model}")
                allowed_files.update(f"fold-{fold}/{model}/{name}" for name in FOLD_ARTIFACT_NAMES)
    violations = []
    for path in sorted(root.rglob("*")):
        relative = path.relative_to(root).as_posix()
        if path.is_symlink():
            violations.append(relative)
        elif path.is_dir():
            if relative not in allowed_directories:
                violations.append(relative)
        elif not path.is_file() or relative not in allowed_files:
            violations.append(relative)
    return violations
