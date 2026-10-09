"""Fixed diagnostic baseline: one LightGBM configuration scored out of fold on Development rows."""
from __future__ import annotations

import hashlib
import re

import numpy as np
import pandas as pd
from lightgbm import LGBMClassifier
from sklearn.metrics import roc_auc_score
from sklearn.preprocessing import OneHotEncoder

REFERENCE = "CP3-2026-10-05/B4"
STATEMENT = ("LightGBM is selected solely as the fixed diagnostic baseline for STEP 2.8 threshold-warning evidence. "
             "This does not constitute model preference, performance ranking, or PHASE 3 model selection.")
COMPARISON = "baseline AUC is not a PHASE 3 comparison point."
MODEL = {
    "objective": "binary", "boosting_type": "gbdt", "n_estimators": 100, "learning_rate": 0.1, "num_leaves": 31,
    "max_depth": -1, "min_child_samples": 20, "min_child_weight": 0.001, "min_split_gain": 0.0, "subsample": 1.0,
    "subsample_freq": 0, "subsample_for_bin": 200000, "colsample_bytree": 1.0, "reg_alpha": 0.0, "reg_lambda": 0.0,
    "class_weight": None, "is_unbalance": False, "deterministic": True, "force_row_wise": True, "num_threads": 1,
    "random_state": 42, "verbose": -1,
}
ENCODER = {"categories": "auto", "drop": None, "handle_unknown": "ignore", "min_frequency": None,
           "max_categories": None, "sparse_output": False, "dtype": "float64"}
B4 = {"reference": REFERENCE, "model": MODEL, "encoder": ENCODER, "early_stopping": "none",
      "class_imbalance": "none", "seed": 42, "folds": 5}
# Name of each B4 parameter in the booster's resolved parameter block; class_weight has none and is checked apart.
RESOLVED_NAMES = {
    "objective": "objective", "boosting_type": "boosting", "n_estimators": "num_iterations",
    "learning_rate": "learning_rate", "num_leaves": "num_leaves", "max_depth": "max_depth",
    "min_child_samples": "min_data_in_leaf", "min_child_weight": "min_sum_hessian_in_leaf",
    "min_split_gain": "min_gain_to_split", "subsample": "bagging_fraction", "subsample_freq": "bagging_freq",
    "subsample_for_bin": "bin_construct_sample_cnt", "colsample_bytree": "feature_fraction",
    "reg_alpha": "lambda_l1", "reg_lambda": "lambda_l2", "is_unbalance": "is_unbalance",
    "deterministic": "deterministic", "force_row_wise": "force_row_wise", "num_threads": "num_threads",
    "random_state": "seed", "verbose": "verbosity",
}
NO_EARLY_STOPPING = ("early_stopping_round", "0")
MISSING_CATEGORY = "<missing>"


class BaselineRefused(RuntimeError):
    pass


def _resolved_text(value) -> str:
    if isinstance(value, bool):
        return str(int(value))
    if isinstance(value, float):
        return f"{value:g}"
    return str(value)


def expected_resolved() -> dict:
    return {RESOLVED_NAMES[k]: _resolved_text(v) for k, v in MODEL.items() if k in RESOLVED_NAMES} | dict(
        [NO_EARLY_STOPPING])


def resolved_parameters(model_string: str) -> dict:
    block = model_string[model_string.index("parameters:"):model_string.index("end of parameters")]
    return dict(re.findall(r"^\[([^:\]]+): ?(.*)\]$", block, re.M))


def resolved_problems(params: dict, num_trees: int, model) -> list:
    problems = [f"{k}={params.get(k)!r}, B4 {v!r}" for k, v in expected_resolved().items() if params.get(k) != v]
    if num_trees != MODEL["n_estimators"]:
        problems.append(f"{num_trees} trees, B4 {MODEL['n_estimators']}")
    if model.class_weight is not None:
        problems.append("a class weight is set")
    return problems


def _model() -> LGBMClassifier:
    kwargs = {k: v for k, v in MODEL.items() if k != "num_threads"}
    return LGBMClassifier(n_jobs=MODEL["num_threads"], **kwargs)


def _encoder() -> OneHotEncoder:
    return OneHotEncoder(**{**ENCODER, "dtype": np.float64})


def string_matrix(frame: pd.DataFrame, columns: list) -> np.ndarray:
    # Missing values of any kind become np.nan, which the encoder keeps as its own category.
    values = frame[columns].astype(object).to_numpy()
    values[pd.isna(values)] = np.nan
    return values


def category_names(categories) -> list:
    return [MISSING_CATEGORY if isinstance(c, float) and np.isnan(c) else str(c) for c in categories]


def encoded_columns(strings: list, categories: list) -> list:
    return [[f"{source}={name}", source] for source, cats in zip(strings, categories) for name in category_names(cats)]


def run_baseline(frame: pd.DataFrame, labels: np.ndarray, folds: np.ndarray, numeric: list, strings: list,
                 b4: dict | None) -> dict:
    """Fits the B4 configuration on each fold-train and scores the held-out fold; returns metrics and OOF values.

    The frame holds Development rows only, in the order of the feature table. Every learned step — the one-hot
    categories and the LightGBM bins and trees — is fitted on the fold-train rows of that fold alone.
    """
    if b4 is None:
        raise BaselineRefused("B4 is not recorded")
    if b4 != B4:
        raise BaselineRefused("the configuration differs from the recorded B4")
    numeric_values = frame[numeric].to_numpy(dtype=np.float64)
    string_values = string_matrix(frame, strings)
    oof = np.full(len(frame), np.nan, dtype=np.float64)
    per_fold = []
    for k in range(B4["folds"]):
        train, held = folds != k, folds == k
        encoder = _encoder().fit(string_values[train])
        model = _model().fit(np.hstack([numeric_values[train], encoder.transform(string_values[train])]),
                             labels[train])
        params = resolved_parameters(model.booster_.model_to_string())
        problems = resolved_problems(params, model.booster_.num_trees(), model)
        if problems:
            raise BaselineRefused(f"fold {k}: resolved parameters differ from B4: {problems}")
        held_x = np.hstack([numeric_values[held], encoder.transform(string_values[held])])
        oof[held] = model.predict_proba(held_x)[:, 1]
        per_fold.append({
            "fold": k,
            "auc": float(roc_auc_score(labels[held], oof[held])),
            "categories": {s: category_names(c) for s, c in zip(strings, encoder.categories_)},
            "encoded": encoded_columns(strings, encoder.categories_),
            "resolved": {name: params.get(name) for name in expected_resolved()},
        })
    aucs = np.array([f["auc"] for f in per_fold])
    return {
        "oof": oof,
        "folds": per_fold,
        "metrics": {"fold_auc": aucs.tolist(), "mean": float(aucs.mean()), "std": float(aucs.std(ddof=1)),
                    "pooled": float(roc_auc_score(labels, oof))},
    }


def sha256_le(values, dtype: str) -> str:
    # Contiguous little-endian bytes, no header and no separator.
    return hashlib.sha256(np.ascontiguousarray(values, dtype=dtype).tobytes()).hexdigest()
