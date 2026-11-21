"""Development-only guard of the explanation runs.

A request is a set of customer identifiers. It is checked against the Development identifiers of the hash-checked
split record before any feature row is read; an identifier outside Development refuses the whole request, which is
never filtered. The Development feature file is hashed against its committed record before it is read.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq

from src import config
from src.pipeline import splits

from .locked_model import ExplanationRefused, committed_files, sha256_bytes

ID = config.ID_COLUMN
FEATURE_RECORD = "docs/evidence/14-feature-assembly/evidence.json"


def _committed_json(repository_root, relative) -> dict:
    data = committed_files(repository_root, (relative,))["files"][relative]
    try:
        return json.loads(data.decode("utf-8"))
    except ValueError:
        raise ExplanationRefused(["committed-record-malformed"]) from None


def committed_split_sha256(repository_root) -> str:
    """Return the SHA-256 of the split record as the committed split seal record gives it."""
    record = _committed_json(repository_root, splits.SEAL_EVIDENCE_REL.as_posix())
    try:
        return str(record["artifacts"]["splits"]["sha256"])
    except (KeyError, TypeError):
        raise ExplanationRefused(["split-record-hash-missing"]) from None


def committed_feature_file(repository_root) -> tuple:
    """Return the path and the SHA-256 of the Development feature file from its committed assembly record."""
    record = _committed_json(repository_root, FEATURE_RECORD)
    try:
        path, sha256 = str(record["development"]["path"]), str(record["development"]["sha256"])
    except (KeyError, TypeError):
        raise ExplanationRefused(["feature-file-record-missing"]) from None
    resolved = Path(path) if Path(path).is_absolute() else Path(repository_root) / path
    return resolved, sha256


def development_identifiers(root, expected_split_sha256) -> np.ndarray:
    """Return the Development identifiers in the order of the split record, after its hash is checked."""
    path = Path(root) / splits.SPLITS_REL
    if path.is_symlink() or not path.is_file():
        raise ExplanationRefused(["split-record-missing"])
    if sha256_bytes(path.read_bytes()) != expected_split_sha256:
        raise ExplanationRefused(["split-record-differs"])
    return splits.load_development(Path(root))[ID].to_numpy(dtype=np.int64)


def checked_request(requested, development) -> np.ndarray:
    """Return the requested identifiers in Development order; an empty, repeated or outside request refuses whole."""
    request = np.asarray(requested)
    if request.ndim != 1 or request.size == 0:
        raise ExplanationRefused(["request-empty"])
    if not np.issubdtype(request.dtype, np.integer):
        raise ExplanationRefused(["request-not-identifiers"])
    if np.unique(request).size != request.size:
        raise ExplanationRefused(["request-repeated"])
    development = np.asarray(development, dtype=np.int64)
    if not np.isin(request, development).all():
        raise ExplanationRefused(["request-outside-development"])
    return development[np.isin(development, request)]


def development_feature_rows(path, expected_sha256, identifiers, columns, reader=None):
    """Return the feature rows of ``identifiers`` in their given order, after the file hash is checked.

    ``reader`` is called once with the path and the columns, only after the hash is equal.
    """
    path = Path(path)
    if path.is_symlink() or not path.is_file():
        raise ExplanationRefused(["feature-file-missing"])
    if sha256_bytes(path.read_bytes()) != expected_sha256:
        raise ExplanationRefused(["feature-file-differs"])
    wanted = [ID, *columns]
    frame = (reader or (lambda p, c: pq.read_table(p, columns=c).to_pandas()))(path, wanted)
    frame = frame.loc[frame[ID].isin(identifiers)].set_index(ID)
    if len(frame) != len(identifiers) or frame.index.has_duplicates:
        raise ExplanationRefused(["feature-rows-do-not-match-the-request"])
    return frame.loc[list(identifiers)].reset_index()


def development_request(root, requested, split_sha256, feature_path, feature_sha256, columns, reader=None):
    """Run the guard in order: split record, request, feature file; return the identifiers and their rows."""
    development = development_identifiers(root, split_sha256)
    identifiers = checked_request(requested, development)
    rows = development_feature_rows(feature_path, feature_sha256, identifiers, columns, reader=reader)
    return identifiers, rows
