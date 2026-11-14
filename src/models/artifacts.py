"""Records and artifact files of a run: hashes, the column map, the WOE tables, the run manifest and storage checks.

Every file is written once, whole, and never replaced, but for the run manifest of a tuning run, which is written
before its first fold-job and replaced once when the run ends. The WOE tables hold fold-train class counts, so they
stay in the run directory and only their SHA-256 values enter the run manifest. The out-of-fold predictions of a
U scoring run and the per-fold records of a later run stay there too.
"""

from __future__ import annotations

import hashlib
import json
import os
import pickle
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
# A model with a raw margin writes it beside the probability; the forest has none and writes a null margin.
MARGIN_AND_PROBABILITY = "margin_and_probability"
PROBABILITY_ONLY = "probability_only"
OOF_SCHEMA = pa.schema(
    [
        ("fold", pa.int64()),
        ("row_position", pa.int64()),
        ("label", pa.int64()),
        ("output_kind", pa.string()),
        ("margin", pa.float64()),
        ("probability", pa.float64()),
    ]
)
FOLD_RECORD_NAME = "fold-record.json"
FITTED_PREPROCESSING_NAME = "fitted-preprocessing.pickle"
FITTED_MODEL_NAME = "fitted-model.pickle"
FOLD_RECORD_FIELDS = ("estimator_fit_calls", "n_run", "n_best", "stop_records", "fitted_steps")
FOLD_RECORD_NAMES = (FOLD_RECORD_NAME, FITTED_PREPROCESSING_NAME, FITTED_MODEL_NAME)

# Run kinds and outputs of the tuning runs.
STUDY_RUN = "tuning-study"
TUNED_MAIN_RUN = "tuned-main"
TRIAL_LOG_NAME = "trial-log.jsonl"
T_RECORD_NAME = "t-record.json"
BEST_PARAMS_NAME = "best_params.json"
SCORES_NAME = "scores.json"
SCORER_BLOCKED_NAME = "scorer-blocked"
RUN_END_FIELD = "run_end"
# The run kind of a configuration run, and the files of a comparison directory: its results and the marker of a
# comparison command that ended blocked.
CONFIGURATION_RUN = "configuration-run"
COMPARISON_RESULTS_NAME = "comparisons.json"
COMPARISON_BLOCKED_NAME = "comparison-blocked"
# The files of a directory of the feature-importance rank stability analysis: its output and the marker of a command
# that ended blocked.
UD58_OUTPUT_NAME = "ud58.json"
UD58_BLOCKED_NAME = "ud58-blocked"
# The run kind of a refit run on full Development; it holds its manifest, the fitted model of its reference refit and
# an empty work directory.
REFIT_RUN = "refit-run"
# The weights and sampling records of a fold-job: which fit each covers and the partition its counts or rows come from.
WEIGHTING_RECORDS_FIELD = "weighting_records"
EVERY_FIT = "every_fit"
INNER_FIT = "inner_fit"
REFIT = "refit"
OUTER_FOLD_TRAIN = "outer_fold_train"
INNER_FIT_PART = "inner_fit_part"
# The states of a run manifest that is written at the start of its run and replaced once at its end.
MANIFEST_STATE = "manifest_state"
MANIFEST_STARTED = "started"
MANIFEST_FINAL = "final"
_TRIAL_FOLDER = re.compile(rf"(?:{'|'.join(MODELS)})/trial-(?:0|[1-9][0-9]*)")
_TRIAL_OOF = re.compile(_TRIAL_FOLDER.pattern + "/" + re.escape(OOF_PREDICTIONS_NAME))

# Job kinds, statuses, outcomes and reason codes of the hash comparison of a U scoring run with the timing record.
U_JOB = "u"
U_SCORING_JOB = "u_scoring"
HASHED_STATUS = "hashed"
EQUAL = "EQUAL"
COMPARISON_BLOCKED = "BLOCKED"
HASH_REASONS = (
    "missing-timing-hash",
    "missing-scoring-hash",
    "row-identity-mismatch",
    "hash-differs",
    "cross-version-change",
)
OVERRIDABLE_REASONS = ("hash-differs", "cross-version-change")
_HEX_SHA256 = re.compile(r"[0-9a-f]{64}")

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
    predictors when K is ``"all"`` or above that number; no continuous predictor has more bins than
    requested; and the WOE columns of the column map are exactly the selected predictors, one column each.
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
    expected = eligible if top_k == ALL or top_k > eligible else top_k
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


def finalise_run_manifest(run_directory_path, manifest) -> str:
    """Replace a run manifest in state ``started`` by ``manifest`` in state ``final``; return its SHA-256.

    Every field recorded at the start must keep its value, and a manifest already final is refused, so that a manifest
    is replaced at most once. The new bytes are written in the work directory of the run and moved over the manifest
    in one step, so that a reader finds the old manifest or the new one and never a part of either.
    """
    directory = Path(run_directory_path)
    path = directory / MANIFEST_NAME
    started = json.loads(path.read_bytes())
    if not isinstance(started, dict) or started.get(MANIFEST_STATE) != MANIFEST_STARTED:
        raise FileExistsError("only a manifest in state started is replaced, and only once")
    if manifest.get(MANIFEST_STATE) != MANIFEST_FINAL:
        raise ValueError("the replacing manifest must be in state final")
    if any(field not in manifest or manifest[field] != started[field] for field in started if field != MANIFEST_STATE):
        raise ValueError("a final manifest changes a field recorded at the start")
    payload = canonical_json(manifest)
    temporary = directory / WORK_DIRECTORY_NAME / f"{MANIFEST_NAME}.new"
    with open(temporary, "xb") as handle:
        handle.write(payload)
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(temporary, path)
    return sha256_bytes(payload)


def run_end_record() -> dict:
    """Return the record that the launcher of a tuned main run writes last, when no stop occurred and all work is done."""
    return {"stopped": False, "fold_jobs_done": True, "comparisons_done": True}


def run_end_is_clean(manifest) -> bool:
    """Return whether ``manifest`` holds the run-end record of a tuned main run that ended with no stop."""
    return isinstance(manifest, dict) and manifest.get(RUN_END_FIELD) == run_end_record()


def _paths_outside(run_directory_path, file_allowed, directory_allowed) -> list:
    """Return the paths under a run directory, relative to it, that the two predicates do not allow; a symlink never is."""
    root = Path(run_directory_path)
    violations = []
    for path in sorted(root.rglob("*")):
        relative = path.relative_to(root).as_posix()
        if path.is_symlink():
            violations.append(relative)
        elif path.is_dir():
            if not directory_allowed(relative):
                violations.append(relative)
        elif not path.is_file() or not file_allowed(relative):
            violations.append(relative)
    return violations


def study_storage_violations(run_directory_path) -> list:
    """Return the paths under the run directory of a study launch that the launch may not hold, relative to it.

    A study launch holds its manifest, ``best_params.json``, an empty work directory and, per model, its trial log, its
    T record and the out-of-fold file of each complete trial.
    """
    files = {MANIFEST_NAME, BEST_PARAMS_NAME}
    files.update(f"{model}/{name}" for model in MODELS for name in (TRIAL_LOG_NAME, T_RECORD_NAME))
    directories = {WORK_DIRECTORY_NAME, *MODELS}
    return _paths_outside(
        run_directory_path,
        lambda path: path in files or _TRIAL_OOF.fullmatch(path) is not None,
        lambda path: path in directories or _TRIAL_FOLDER.fullmatch(path) is not None,
    )


def tuned_run_storage_violations(run_directory_path, after_scoring=False) -> list:
    """Return the paths under the run directory of a tuned main run that the run may not hold, relative to it.

    The run holds its manifest, an empty work directory, the out-of-fold file of each model and, per fold and model, the
    column map, the WOE tables and the per-fold records. With ``after_scoring`` it also holds the scores file of each
    model and the marker of a scoring command that ended blocked.
    """
    files = {MANIFEST_NAME}
    directories = {WORK_DIRECTORY_NAME, *MODELS}
    names = (*FOLD_ARTIFACT_NAMES, *FOLD_RECORD_NAMES)
    for model in MODELS:
        files.add(oof_predictions_path(model))
        for fold in FOLDS:
            directories.update((f"fold-{fold}", f"fold-{fold}/{model}"))
            files.update(f"fold-{fold}/{model}/{name}" for name in names)
    if after_scoring:
        files.add(SCORER_BLOCKED_NAME)
        files.update(f"{model}/{SCORES_NAME}" for model in MODELS)
    return _paths_outside(run_directory_path, files.__contains__, directories.__contains__)


def configuration_run_storage_violations(run_directory_path, fold_artifacts=False, after_scoring=False,
                                         models=MODELS) -> list:
    """Return the paths under the run directory of a configuration run that the run may not hold, relative to it.

    The run holds its manifest, an empty work directory, the out-of-fold file of each of its ``models`` and, per fold
    and model, the per-fold records; with ``fold_artifacts`` also the column map and the WOE tables. With
    ``after_scoring`` it also holds the scores file of each of its models and the marker of a scoring command that
    ended blocked. A path of a model outside ``models`` is a violation.
    """
    files = {MANIFEST_NAME}
    directories = {WORK_DIRECTORY_NAME, *models}
    names = (*FOLD_RECORD_NAMES, *(FOLD_ARTIFACT_NAMES if fold_artifacts else ()))
    for model in models:
        files.add(oof_predictions_path(model))
        for fold in FOLDS:
            directories.update((f"fold-{fold}", f"fold-{fold}/{model}"))
            files.update(f"fold-{fold}/{model}/{name}" for name in names)
    if after_scoring:
        files.add(SCORER_BLOCKED_NAME)
        files.update(f"{model}/{SCORES_NAME}" for model in models)
    return _paths_outside(run_directory_path, files.__contains__, directories.__contains__)


def comparison_storage_violations(directory_path) -> list:
    """Return the paths under a comparison directory other than its results file and the marker of a blocked command."""
    files = {COMPARISON_RESULTS_NAME, COMPARISON_BLOCKED_NAME}
    return _paths_outside(directory_path, files.__contains__, lambda path: False)


def ud58_storage_violations(directory_path) -> list:
    """Return the paths under a rank stability directory other than its output file and the marker of a blocked
    command."""
    files = {UD58_OUTPUT_NAME, UD58_BLOCKED_NAME}
    return _paths_outside(directory_path, files.__contains__, lambda path: False)


def refit_run_storage_violations(run_directory_path) -> list:
    """Return the paths under the run directory of a refit run other than its manifest, its fitted model and an empty
    work directory."""
    files = {MANIFEST_NAME, FITTED_MODEL_NAME}
    return _paths_outside(run_directory_path, files.__contains__, {WORK_DIRECTORY_NAME}.__contains__)


def storage_violations(run_directory_path, fold_artifacts=False, u_scoring=False) -> list:
    """Return the paths under a run directory that the run may not hold, relative to it.

    Every run holds its fold-job log, its manifest and an empty work directory. A run that writes fold
    artifacts also holds the column map and the WOE tables of its fold-job directories, and a U scoring run, in
    that run only, the out-of-fold predictions file of each model. Any other path, a prediction file, a
    temporary file or a model object included, is a violation, and so is a symlink.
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
    if u_scoring:
        allowed_directories.update(MODELS)
        allowed_files.update(oof_predictions_path(model) for model in MODELS)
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


def oof_predictions_path(model=None) -> str:
    """Return the path, relative to its run directory, of the out-of-fold predictions of ``model``.

    A U scoring run writes one file per model, since one file holds one row per Development row; without a model
    the path is the single file at the root of the run directory.
    """
    if model is None:
        return OOF_PREDICTIONS_NAME
    if model not in MODELS:
        raise ValueError(f"model must be one of {MODELS}, got {model!r}")
    return f"{model}/{OOF_PREDICTIONS_NAME}"


def trial_oof_path(model, number) -> str:
    """Return the path, relative to its run directory, of the out-of-fold predictions of one complete trial of ``model``."""
    if model not in MODELS:
        raise ValueError(f"model must be one of {MODELS}, got {model!r}")
    if isinstance(number, bool) or not isinstance(number, int) or number < 0:
        raise ValueError(f"a trial number is an integer from 0, got {number!r}")
    return f"{model}/trial-{number}/{OOF_PREDICTIONS_NAME}"


def write_oof_predictions(path, folds, row_positions, labels, probabilities, margins=None) -> str:
    """Write the out-of-fold predictions of one model and return the SHA-256 of the file.

    The file holds one row per Development row of the run, sorted by row position, with its outer fold, its label,
    the output kind, the raw margin and the probability of class 1. Without ``margins`` every row has the output
    kind ``probability_only`` and a null margin. Every check runs before the file is written, and the file is never
    replaced.
    """
    path = Path(path)
    positions = np.asarray(row_positions)
    folds = np.asarray(folds)
    labels = np.asarray(labels)
    probabilities = np.asarray(probabilities, dtype=np.float64)
    if positions.ndim != 1 or not folds.shape == labels.shape == probabilities.shape == positions.shape:
        raise ValueError("one fold, row position, label and probability per row is required")
    if not np.issubdtype(positions.dtype, np.integer) or not np.array_equal(np.sort(positions), np.arange(positions.size)):
        raise ValueError("the row positions must cover the Development rows of the run, each once")
    if not np.isin(folds, FOLDS).all() or not np.isin(labels, (0, 1)).all():
        raise ValueError("folds must lie between 0 and 4 and labels must be 0 or 1")
    if not (np.isfinite(probabilities).all() and ((probabilities >= 0.0) & (probabilities <= 1.0)).all()):
        raise ValueError("probabilities must be finite and lie between 0 and 1")
    if margins is not None:
        margins = np.asarray(margins, dtype=np.float64)
        if margins.shape != positions.shape or not np.isfinite(margins).all():
            raise ValueError("one finite margin per row is required")
    if path.exists():
        raise FileExistsError("out-of-fold predictions are never replaced")
    order = np.argsort(positions, kind="stable")
    columns = {
        "fold": folds[order].astype(np.int64),
        "row_position": positions[order].astype(np.int64),
        "label": labels[order].astype(np.int64),
        "output_kind": [PROBABILITY_ONLY if margins is None else MARGIN_AND_PROBABILITY] * positions.size,
        "margin": [None] * positions.size if margins is None else margins[order],
        "probability": probabilities[order],
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    pq.write_table(pa.Table.from_pydict(columns, schema=OOF_SCHEMA), path)
    return file_sha256(path)


def write_fold_records(directory, record, preprocessor, estimator, weighting=None, weighting_records=None) -> dict:
    """Write the per-fold records of one fold-job and return their SHA-256 values by file name.

    The record file holds the estimator fit calls, the rounds and stop records, the rows of each fitted step, the
    weighting and, for a linear estimator, its coefficients and intercept; ``weighting_records``, given only for a
    weighted or resampled fold-job, adds the weights and sampling records with the partition each names. The fitted
    preprocessing and the final estimator are pickled; for a booster the final estimator is the refit, and the
    inner-fit model is never passed here. Nothing is replaced.
    """
    directory = Path(directory)
    content = {field: record[field] for field in FOLD_RECORD_FIELDS}
    content["weighting"] = weighting
    if weighting_records is not None:
        content[WEIGHTING_RECORDS_FIELD] = [dict(item) for item in weighting_records]
    content["coefficients"] = None
    if hasattr(estimator, "coef_") and hasattr(estimator, "intercept_"):
        content["coefficients"] = {
            "coef": np.asarray(estimator.coef_, dtype=np.float64).ravel().tolist(),
            "intercept": np.asarray(estimator.intercept_, dtype=np.float64).ravel().tolist(),
        }
    payloads = {
        FOLD_RECORD_NAME: canonical_json(content),
        FITTED_PREPROCESSING_NAME: pickle.dumps(preprocessor, protocol=5),
        FITTED_MODEL_NAME: pickle.dumps(estimator, protocol=5),
    }
    directory.mkdir(parents=True, exist_ok=True)
    if any((directory / name).exists() for name in payloads):
        raise FileExistsError("a per-fold record is never replaced")
    written = {}
    for name, payload in payloads.items():
        with open(directory / name, "xb") as handle:
            handle.write(payload)
        written[name] = sha256_bytes(payload)
    return written


def job_key(model, fold) -> str:
    """Return the name of the U job of ``model`` on ``fold`` in a hash comparison."""
    return f"{model}/fold-{fold}"


def is_prediction_hash(prediction) -> bool:
    """Return whether ``prediction`` is a hash record: status hashed, both hashes and the row count."""
    return (
        isinstance(prediction, dict)
        and prediction.get("status") == HASHED_STATUS
        and isinstance(prediction.get("prediction_sha256"), str)
        and _HEX_SHA256.fullmatch(prediction["prediction_sha256"]) is not None
        and isinstance(prediction.get("key_sha256"), str)
        and _HEX_SHA256.fullmatch(prediction["key_sha256"]) is not None
        and isinstance(prediction.get("row_count"), int)
    )


def entries_by_job(manifest) -> dict:
    """Return the fold-job entries of a manifest grouped by (job kind, model, fold)."""
    found = {}
    for entry in manifest["fold_jobs"]:
        job = entry["job"]
        found.setdefault((job["job_kind"], job["model"], job["fold"]), []).append(entry)
    return found


def prediction_hashes(manifest, job_kind) -> dict:
    """Return the hash record of each (model, fold) whose job of ``job_kind`` is recorded once with a hash."""
    try:
        found = entries_by_job(manifest)
    except (KeyError, TypeError, AttributeError):
        return {}
    hashes = {}
    for (kind, model, fold), entries in found.items():
        if kind == job_kind and len(entries) == 1 and is_prediction_hash(entries[0].get("prediction")):
            hashes[(model, fold)] = entries[0]["prediction"]
    return hashes


def compare_u_hashes(timing_manifest, scoring_manifest, cross_version_change) -> dict:
    """Compare the 25 U job hashes of a U scoring run with those of the timing run, for exact equality only.

    Every job gets an outcome: ``EQUAL`` or every reason that applies to it; a cross-version change is
    recorded beside any other reason. The comparison is ``EQUAL`` only when all 25 pairs exist, are equal
    and no cross-version change applies; otherwise it is ``BLOCKED``.
    """
    timing = prediction_hashes(timing_manifest, U_JOB)
    scoring = prediction_hashes(scoring_manifest, U_SCORING_JOB)
    outcomes = {}
    for model in MODELS:
        for fold in FOLDS:
            first, second = timing.get((model, fold)), scoring.get((model, fold))
            reasons = []
            if first is None:
                reasons.append("missing-timing-hash")
            if second is None:
                reasons.append("missing-scoring-hash")
            if first is not None and second is not None:
                if (first["row_count"], first["key_sha256"]) != (second["row_count"], second["key_sha256"]):
                    reasons.append("row-identity-mismatch")
                elif first["prediction_sha256"] != second["prediction_sha256"]:
                    reasons.append("hash-differs")
            if cross_version_change:
                reasons.append("cross-version-change")
            outcomes[job_key(model, fold)] = {
                "outcome": reasons or [EQUAL],
                "timing_sha256": None if first is None else first["prediction_sha256"],
                "scoring_sha256": None if second is None else second["prediction_sha256"],
            }
    equal = all(item["outcome"] == [EQUAL] for item in outcomes.values())
    return {"hash_comparison": EQUAL if equal else COMPARISON_BLOCKED, "outcomes": outcomes}
