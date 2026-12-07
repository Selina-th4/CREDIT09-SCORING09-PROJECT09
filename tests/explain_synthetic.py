"""Synthetic models, rows and repositories for the explanation tests; nothing here reads a project file."""

from __future__ import annotations

import hashlib
import json
import os
import pickle
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd

from src import config
from src.explain import development_rows, locked_model
from src.models import pipeline_common
from src.models.pipeline_onehot import TREE, OneHotPreprocessor
from src.models.pipeline_woe import WoePreprocessor
from src.pipeline import splits

ROOT = Path(__file__).resolve().parents[1]
ID = config.ID_COLUMN
NUMERIC = ("N1", "N2", pipeline_common.SENTINEL_PREDICTOR)
STRING = ("S1",)
SOURCES = (*NUMERIC, *STRING)
PLATT_A, PLATT_B = 1.3, -0.4
SEED = 42
PHASE4_PROTOCOL_TEXT = b"# synthetic protocol of the lock\n"
PHASE5_PROTOCOL_TEXT = b"# synthetic protocol of the explanation\n"


def assert_isolated() -> None:
    """Fail unless the tree under test holds no project data and no artifact folder.

    The check applies only inside an isolated copy, recognised by a git ceiling folder above the tree.
    """
    ceilings = [Path(item) for item in os.environ.get("GIT_CEILING_DIRECTORIES", "").split(os.pathsep) if item]
    if any(folder in ROOT.parents for folder in ceilings):
        for name in ("data", "artifacts"):
            assert not (ROOT / name).exists(), f"{name} exists beside the tests"


def sha256_bytes(data) -> str:
    return hashlib.sha256(data).hexdigest()


def frame(n=600, seed=SEED) -> pd.DataFrame:
    """Return rows with two informative numbers, the sentinel column and one informative string column."""
    rng = np.random.default_rng(seed)
    n1, n2 = rng.normal(size=n), rng.normal(size=n)
    days = rng.integers(-5000, -100, size=n).astype(np.float64)
    days[rng.random(n) < 0.15] = pipeline_common.SENTINEL_VALUE
    s1 = rng.choice(np.array(["alpha", "beta", "gamma"], dtype=object), size=n)
    score = 1.2 * n1 - 0.8 * n2 + np.where(s1 == "beta", 1.0, 0.0) + np.where(days > 0, 0.7, 0.0)
    labels = (score + rng.normal(scale=0.7, size=n) > 0.5).astype(np.int64)
    return pd.DataFrame({ID: np.arange(100, 100 + n, dtype=np.int64), "N1": n1, "N2": n2,
                         pipeline_common.SENTINEL_PREDICTOR: days, "S1": s1, "label": labels})


def fitted_model(rows=None, early_stopping=False, n_estimators=30):
    """Return the fitted preprocessing and booster in the layout of a refit pickle, and the rows used."""
    from xgboost import XGBClassifier

    rows = frame() if rows is None else rows
    preprocessing = OneHotPreprocessor(numeric_predictors=list(NUMERIC), string_predictors=list(STRING),
                                       eligible_predictors=list(SOURCES), branch=TREE).fit(rows)
    matrix = preprocessing.transform(rows)
    labels = rows["label"].to_numpy()
    settings = {"max_depth": 3, "learning_rate": 0.3, "tree_method": "hist", "random_state": SEED, "n_jobs": 1}
    if early_stopping:
        estimator = XGBClassifier(n_estimators=200, early_stopping_rounds=5, eval_metric="logloss", **settings)
        estimator.fit(matrix[:400], labels[:400], eval_set=[(matrix[400:], labels[400:])], verbose=False)
    else:
        estimator = XGBClassifier(n_estimators=n_estimators, **settings).fit(matrix, labels)
    return {"preprocessing": preprocessing, "estimator": estimator}, rows


def write_refit(directory, fitted) -> tuple:
    """Write the refit pickle and its run manifest; return the manifest path and the two SHA-256 values."""
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    data = pickle.dumps(fitted)
    (directory / locked_model.MODEL_KEY).write_bytes(data)
    manifest = json.dumps({"artifacts": {locked_model.MODEL_KEY: sha256_bytes(data)}}).encode("utf-8")
    (directory / "run-manifest.json").write_bytes(manifest)
    return directory / "run-manifest.json", sha256_bytes(data), sha256_bytes(manifest)


def write_calibrator(path, a=PLATT_A, b=PLATT_B) -> str:
    data = json.dumps({"a": a, "b": b, "converged": True}).encode("utf-8")
    Path(path).write_bytes(data)
    return sha256_bytes(data)


def lock_token(refit_sha256, manifest_sha256, calibrator_sha256, protocol_sha256=None) -> str:
    protocol_sha256 = protocol_sha256 or sha256_bytes(PHASE4_PROTOCOL_TEXT)
    return (f"[LOCK ROW: OWNER-APPROVED; ENTRY: xgboost-T; PROTOCOL-VERSION: 2; PROTOCOL-SHA256: {protocol_sha256}; "
            f"REFIT-SHA256: {refit_sha256}; REFIT-MANIFEST-SHA256: {manifest_sha256}; "
            f"CALIBRATOR-SHA256: {calibrator_sha256}]")


def phase5_tokens(tau=None, global_rows=None, protocol_sha256=None, drop=(), extra=()) -> list:
    """Return (row ID, cell) pairs holding the PHASE 5 tokens; ``drop`` leaves tokens out by name."""
    protocol_sha256 = protocol_sha256 or sha256_bytes(PHASE5_PROTOCOL_TEXT)
    tokens = {
        locked_model.AG_P5_0: "[AG-P5-0: OWNER-APPROVED; K: 4; L-MINUTES: 60; N: 50000; M: 20; S-MIN: 10; TAU: DEFERRED]",
        locked_model.REGISTER: (f"[P5 PROTOCOL REGISTER: OWNER-APPROVED; VERSION: 1; COMMIT: {'a' * 40}; "
                                f"PROTOCOL-SHA256: {protocol_sha256}]"),
        locked_model.CHOICES: (
            "[P5 STEP51 CHOICES: OWNER-APPROVED; EXPLAINER: XGBOOST-PRED-CONTRIBS; SHAP-CROSS-CHECK: SYNTHETIC-TEST; "
            "TREE-RANGE: READ-FROM-REFIT; SCORING-FUNCTION: src.models.opening.calibrated_predictions; "
            "V: LOGIT-P-PROD; GROUPING: SCHEMA-SOURCE-PREDICTOR; OFFICIAL-TEXT: DICTIONARY-SECTION-7; "
            "SEAL-SCAN: src.pipeline.splits.access_scan; MAPPING: SOURCE-NAME-EQUAL]"),
        locked_model.LRWOE: (f"[P5 LRWOE: OWNER-APPROVED; RUN: step38-refit-lr_woe-T-01; ROW: OD378-17; "
                             f"BLOCK-SHA256: {'b' * 64}]"),
        locked_model.FAMILIES: "[P5 LABEL FAMILIES: OWNER-APPROVED; FAMILIES: F1, F2, F3, F4, F5, F6]",
    }
    if tau is not None:
        tokens[locked_model.TAU] = f"[P5 TAU: OWNER-APPROVED; TAU: {tau}]"
    if global_rows is not None:
        tokens[locked_model.GLOBAL_ROWS] = f"[P5 GLOBAL ROWS: OWNER-APPROVED; CHOICE: {global_rows}]"
    cells = [cell for name, cell in tokens.items() if name not in drop] + list(extra)
    return [(f"OD-P5-{index}", f"synthetic row {cell}") for index, cell in enumerate(cells, start=1)]


def contract(rows) -> bytes:
    lines = ["# Synthetic contract", "", "## H. Rows", "", "| ID | Proposed content | When |", "|---|---|---|"]
    lines += [f"| {row_id} | {cell} | synthetic |" for row_id, cell in rows]
    return ("\n".join(lines) + "\n").encode("utf-8")


def git(root, *arguments) -> None:
    environment = {"PATH": "/usr/bin:/bin", "HOME": str(root), "GIT_CONFIG_NOSYSTEM": "1",
                   "GIT_CONFIG_GLOBAL": os.devnull, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
                   "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid",
                   "GIT_CEILING_DIRECTORIES": str(Path(root).parent)}
    subprocess.run(["git", "-C", str(root), *arguments], env=environment, check=True, capture_output=True)


def repository(root, lock_cell, phase5_rows, files=None) -> Path:
    """Write and commit the two contracts, the two protocols and ``files`` in a new repository at ``root``."""
    root = Path(root)
    content = {
        locked_model.PHASE4_CONTRACT: contract([("OD-P4-6", lock_cell)]),
        locked_model.PHASE4_PROTOCOL: PHASE4_PROTOCOL_TEXT,
        locked_model.PHASE5_CONTRACT: contract(phase5_rows),
        locked_model.PHASE5_PROTOCOL: PHASE5_PROTOCOL_TEXT,
        **(files or {}),
    }
    for relative, data in content.items():
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    git(root, "init", "-q")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "synthetic")
    return root


def locked_setup(tmp_path, early_stopping=False, phase5_rows=None, files=None) -> dict:
    """Return a repository, a refit and a calibrator whose hashes match the lock token, and the fitted parts."""
    fitted, rows = fitted_model(early_stopping=early_stopping)
    manifest, refit_sha, manifest_sha = write_refit(tmp_path / "refit", fitted)
    calibrator = tmp_path / "calibrator.json"
    calibrator_sha = write_calibrator(calibrator)
    root = repository(tmp_path / "repo", lock_token(refit_sha, manifest_sha, calibrator_sha),
                      phase5_tokens() if phase5_rows is None else phase5_rows, files)
    return {"root": root, "manifest": manifest, "calibrator": calibrator, "fitted": fitted, "rows": rows}


def locked_entry(tmp_path, **options) -> tuple:
    setup = locked_setup(tmp_path, **options)
    entry = locked_model.load_locked_entry(setup["root"], setup["manifest"], setup["calibrator"])
    return entry, setup


def development_files(identifiers, rows, feature_relative="features/development.parquet") -> tuple:
    """Return the split record, the committed records and the feature file of a synthetic Development set."""
    split = json.dumps({"development": {"ids": [int(i) for i in identifiers],
                                        "folds": [int(i) % 5 for i in range(len(identifiers))]}}).encode("utf-8")
    sink = rows.drop(columns=["label"]).to_parquet(index=False)
    committed = {
        splits.SEAL_EVIDENCE_REL.as_posix(): json.dumps({"artifacts": {"splits": {"sha256": sha256_bytes(split)}}})
        .encode("utf-8"),
        development_rows.FEATURE_RECORD: json.dumps({"development": {"path": feature_relative,
                                                                     "sha256": sha256_bytes(sink)}}).encode("utf-8"),
    }
    return split, sink, committed


def fitted_woe_model(rows=None) -> dict:
    """Return a WOE preprocessing and a logistic regression fitted on synthetic rows, in the layout of a refit pickle."""
    from sklearn.linear_model import LogisticRegression

    rows = frame() if rows is None else rows
    labels = rows["label"].to_numpy()
    preprocessing = WoePreprocessor(numeric_predictors=list(NUMERIC), string_predictors=list(STRING),
                                    eligible_predictors=list(SOURCES)).fit(rows, labels)
    estimator = LogisticRegression(max_iter=1000).fit(preprocessing.transform(rows), labels)
    return {"preprocessing": preprocessing, "estimator": estimator}


def lrwoe_files(fitted) -> tuple:
    """Return the pickle bytes, the run-manifest bytes and the manifest SHA-256 of a synthetic WOE refit."""
    data = pickle.dumps(fitted)
    manifest = json.dumps({"artifacts": {locked_model.MODEL_KEY: sha256_bytes(data)}}).encode("utf-8")
    return data, manifest, sha256_bytes(manifest)


def lrwoe_contract(manifest_sha256, path=None, copies=1, field=True) -> bytes:
    """Return a synthetic contract of the refit runs whose run row names the WOE run manifest and its SHA-256."""
    path = locked_model.LRWOE_MANIFEST if path is None else path
    cell = f"**Run manifest:** `{path}`, SHA-256 `{manifest_sha256}`" if field else "no manifest field"
    lines = ["# Synthetic contract of the refit runs", "", "| ID | Content |", "|---|---|"]
    lines += [f"| {locked_model.LRWOE_ROW} | {cell} |"] * copies
    return ("\n".join(lines) + "\n").encode("utf-8")


def place_lrwoe(root, data, manifest) -> Path:
    """Write the WOE refit and its run manifest beside the repository, uncommitted; return the manifest path."""
    path = Path(root) / locked_model.LRWOE_MANIFEST
    path.parent.mkdir(parents=True, exist_ok=True)
    (path.parent / locked_model.MODEL_KEY).write_bytes(data)
    path.write_bytes(manifest)
    return path


def place_development(root, split, sink, feature_relative="features/development.parquet") -> None:
    """Write the split record and the feature file beside the repository; they are not committed."""
    (root / splits.SPLITS_REL).parent.mkdir(parents=True, exist_ok=True)
    (root / splits.SPLITS_REL).write_bytes(split)
    (root / feature_relative).parent.mkdir(parents=True, exist_ok=True)
    (root / feature_relative).write_bytes(sink)
