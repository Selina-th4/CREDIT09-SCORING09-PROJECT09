"""Synthetic world of the API tests: a committed repository with synthetic contracts, cells, label documents and a
feature contract, a synthetic locked refit and its calibrator; nothing here reads a project file."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
import types
from pathlib import Path

import numpy as np

from src.contracts import feature_contract
from src.explain import whatif
from src.models import pipeline_common
from src.models.pipeline_onehot import TREE, OneHotPreprocessor
from src.pipeline import display_labels, scoring_runs
from src.pipeline import whatif_runs as runs
from src.scoring import grades


def _explain_synthetic():
    # Loaded by file path: under --import-mode=importlib the package ``tests`` is not importable by name.
    if "explain_synthetic" not in sys.modules:
        spec = importlib.util.spec_from_file_location("explain_synthetic",
                                                      Path(__file__).with_name("explain_synthetic.py"))
        module = importlib.util.module_from_spec(spec)
        sys.modules["explain_synthetic"] = module
        spec.loader.exec_module(module)
    return sys.modules["explain_synthetic"]


syn = _explain_synthetic()
SEED = syn.SEED
INCOME, ANNUITY, CREDIT, GOODS = "N1", "N2", "N3", "N4"
HISTORY_FLAG, HISTORY_COUNT, HISTORY_VALUE = "HIST_PRESENT", "HIST_ROW_COUNT", "HIST_AMOUNT_MEAN"
APPLICATION_NUMERIC = (INCOME, ANNUITY, CREDIT, GOODS, pipeline_common.SENTINEL_PREDICTOR)
HISTORY = (HISTORY_FLAG, HISTORY_COUNT, HISTORY_VALUE)
NUMERIC = (*APPLICATION_NUMERIC, *HISTORY)
STRING = ("S1",)
SOURCES = (*NUMERIC, *STRING)
HISTORY_TABLE = "history_syn.csv"
NON_PREDICTORS = (syn.ID, "label")
TAU = 1e-3
P6_PROTOCOL_TEXT = b"# synthetic scorecard protocol\n"
P7_PROTOCOL_TEXT = b"# synthetic what-if protocol\n"

CROSS = {"n2-above-n3": {"edited_field": ANNUITY, "base_field": CREDIT}}
WHATIF_CONFIG = {
    "WHATIF_EDITABLE_FIELDS": (INCOME, ANNUITY),
    "WHATIF_STRUCTURAL_RULES": {INCOME: {"integer": False, "sign": "positive"},
                                ANNUITY: {"integer": False, "sign": "positive"}},
    "WHATIF_ALLOWED_LEVELS": {},
    "WHATIF_WARNING_RANGE_RULE": {"lower_level": 0.1, "upper_level": 0.9, "significant_digits": 2,
                                  "quantile_method": "linear"},
    "WHATIF_HARD_RANGE_RULE": {"lower_factor": 3, "upper_factor": 3, "significant_digits": 2},
    "WHATIF_CROSS_FIELD_RULES": CROSS,
    "WHATIF_REFUSAL_CODES": whatif.REFUSAL_CODES,
    "WHATIF_WARNING_CODES": whatif.warning_codes(CROSS),
    "WHATIF_WARNING_RANGES": {INCOME: (0.5, 3.0), ANNUITY: (0.5, 3.0)},
    "WHATIF_HARD_RANGES": {INCOME: (0.01, 10.0), ANNUITY: (0.01, 10.0)},
}
SCORE_CONFIG = {
    "SCORE_PDO": 37.0, "SCORE_ANCHOR_SCORE": 512.0, "SCORE_ANCHOR_ODDS": 13.0, "SCORE_DECIMALS": 0,
    "SCORE_LOW": 101.0, "SCORE_HIGH": 977.0, "GRADE_COUNT": 3, "GRADE_QUANTILES": (0.31, 0.67),
    "LIMIT_CAPS": (1300.0, 3500.0, 7000.0), "LIMIT_MULTIPLES": (0.75, 1.5, 2.25), "LIMIT_INCOME_FIELD": INCOME,
    "LIMIT_NO_LIMIT_GRADES": ("G1",), "LIMIT_UNIT": 25.0, "LIMIT_MISSING_INCOME": "zero",
    "LIMIT_MISSING_INCOME_AMOUNT": None, "GRADE_MIN_COUNT": 2, "SCORE_CUT_POINTS": (360.0, 480.0),
    "SCORE_MERGED_GRADE_MAP": None,
}
P6_TOKENS = (
    "[P6 SCORE CELLS: OWNER-APPROVED; PDO: 37; ANCHOR-SCORE: 512; ANCHOR-ODDS: 13; DECIMALS: 0; RANGE: 101, 977]",
    "[P6 GRADE CELLS: OWNER-APPROVED; N-GRADES: 3; QUANTILES: 0.31, 0.67; MIN-GRADES: 2]",
    "[P6 LIMIT CELLS: OWNER-APPROVED; CAPS: 1300, 3500, 7000; MULTIPLES: 0.75, 1.5, 2.25; INCOME-FIELD: N1; "
    "NO-LIMIT: G1; UNIT: 25; MISSING-INCOME: zero; MISSING-INCOME-AMOUNT: NONE]",
    "[P6 CUT POINTS: OWNER-APPROVED; RUN: step63-boundaries-01; CUTS: 360.0, 480.0]",
)
P7_TOKENS = (
    "[P7 FIELD CELLS: OWNER-APPROVED; EDITABLE: N1, N2; INTEGER: False, False; SIGN: positive, positive; "
    "LEVELS: NONE]",
    "[P7 RANGE RULE CELLS: OWNER-APPROVED; WARNING-LEVELS: 0.1, 0.9; WARNING-DIGITS: 2; QUANTILE-METHOD: linear; "
    "HARD-FACTORS: 3, 3; HARD-DIGITS: 2]",
    "[P7 CROSS-FIELD CELLS: OWNER-APPROVED; RULES: n2-above-n3; N2-ABOVE-N3: N2, N3]",
    f"[P7 CODE CELLS: OWNER-APPROVED; REFUSALS: {', '.join(whatif.REFUSAL_CODES)}; "
    f"WARNINGS: {', '.join(whatif.warning_codes(CROSS))}]",
    "[P7 RANGE ENDS: OWNER-APPROVED; RUN: step73-whatif-ranges-01; N1: 0.5, 3, 0.01, 10; N2: 0.5, 3, 0.01, 10]",
)


def sha256_bytes(data) -> str:
    return hashlib.sha256(data).hexdigest()


def config_source(**changes):
    """Return a configuration namespace holding the synthetic scorecard and What-if cells."""
    return types.SimpleNamespace(**{**SCORE_CONFIG, **WHATIF_CONFIG, **changes})


def whatif_cells(source=None) -> dict:
    """Return the What-if cells of ``source`` keyed as ``compare_whatif_cells`` returns them."""
    source = config_source() if source is None else source
    names = {**runs.CONFIG_NAMES, **runs.END_NAMES}
    return {key: getattr(source, name) for key, (name, _) in names.items()}


def frame(n=600, seed=SEED):
    """Return synthetic rows: the explanation rows, two more application numbers and one history block."""
    rows = syn.frame(n, seed)
    rng = np.random.default_rng(seed + 1)
    rows[INCOME] = rows[INCOME].abs() + 0.1
    rows[ANNUITY] = rows[ANNUITY].abs() + 0.1
    rows[CREDIT] = rng.uniform(0.5, 12.0, size=n)
    rows[GOODS] = rows[CREDIT] * rng.uniform(0.8, 1.0, size=n)
    counts = rng.integers(0, 4, size=n).astype(np.int64)
    rows[HISTORY_COUNT] = counts
    rows[HISTORY_FLAG] = (counts > 0).astype(np.int64)
    rows[HISTORY_VALUE] = np.where(counts > 0, rng.normal(size=n), np.nan)
    return rows


def fitted_model(rows=None):
    """Return the fitted preprocessing and booster in the layout of a refit pickle, and the rows used."""
    from xgboost import XGBClassifier

    rows = frame() if rows is None else rows
    preprocessing = OneHotPreprocessor(numeric_predictors=list(NUMERIC), string_predictors=list(STRING),
                                       eligible_predictors=list(SOURCES), branch=TREE).fit(rows)
    matrix = preprocessing.transform(rows)
    estimator = XGBClassifier(n_estimators=30, max_depth=3, learning_rate=0.3, tree_method="hist",
                              random_state=SEED, n_jobs=1).fit(matrix, rows["label"].to_numpy())
    return {"preprocessing": preprocessing, "estimator": estimator}, rows


def source_features(preprocessing) -> list:
    """Return the grouped source features of the fitted preprocessing, in schema order."""
    return list(dict.fromkeys(item["source_predictor"] for item in preprocessing.schema_))


def contract_entries() -> list:
    """Return feature-contract entries: identity predictors of the application block and one history block."""
    def identity(name):
        return {"name": name, "kind": "predictor", "transform_ref": "identity", "is_raw_input": True,
                "derived_from": [], "source_tables": [runs.APPLICATION_TABLE], "source_columns": [name],
                "missing_semantics": "UNRESOLVED"}

    def history(name, transform, semantics, columns):
        return {"name": name, "kind": "predictor", "transform_ref": transform, "is_raw_input": False,
                "derived_from": [f"{HISTORY_TABLE} rows"], "source_tables": [HISTORY_TABLE],
                "source_columns": columns, "missing_semantics": semantics}

    return [*(identity(name) for name in (*APPLICATION_NUMERIC, *STRING)),
            history(HISTORY_FLAG, "aggregate.presence", feature_contract.NOT_APPLICABLE, []),
            history(HISTORY_COUNT, "aggregate.count", feature_contract.NOT_APPLICABLE, []),
            history(HISTORY_VALUE, "aggregate.mean", feature_contract.NO_SOURCE_ROWS, [f"{HISTORY_TABLE}:AMOUNT"])]


def english_rows(names) -> list:
    """Return (feature, label) rows, one per source feature; the label holds its position, never the feature name."""
    return [(name, f"Synthetic label no. {index}") for index, name in enumerate(names, start=1)]


def english_document(names) -> bytes:
    """Return an English label document in the rendered form, one synthetic label per source feature."""
    lines = ["# Business labels", "", "| Source feature | Family | Mark | Label | Dictionary source |",
             "|---|---|---|---|---|"]
    lines += [f"| `{name}` | F1 | official | {label} | synthetic |" for name, label in english_rows(names)]
    return ("\n".join(lines) + "\n").encode("utf-8")


def label_rows(names) -> list:
    """Return (feature, full label, short label) rows, one per source feature; a label holds the position of its
    feature, never the feature name."""
    return [(name, f"Nhãn đầy đủ tổng hợp số {index}", f"Nhãn ngắn số {index}")
            for index, name in enumerate(names, start=1)]


def grade_rows(n_grades) -> list:
    """Return (code, name, rank) rows, one per grade code, rank 1 the best grade."""
    codes = grades.grade_names(n_grades)
    return [(code, f"Bậc tổng hợp {code}", len(codes) - index) for index, code in enumerate(codes)]


def vietnamese_document(rows, grade_table) -> bytes:
    """Return a Vietnamese label document with the given label rows and grade rows."""
    lines = ["# Vietnamese business labels", "", "Synthetic document.", "", "## 1. Labels", "",
             display_labels.LABEL_HEADER, "|---|---|---|---|---|---|"]
    lines += [f"| `{name}` | F1 | official | {full} | {short} | translation |" for name, full, short in rows]
    lines += ["", "## 2. Grades", "", display_labels.GRADE_HEADER, "|---|---|---|"]
    lines += [f"| {code} | {name} | {rank} |" for code, name, rank in grade_table]
    return ("\n".join(lines) + "\n").encode("utf-8")


def labels_token(digest) -> str:
    return f"[P8 LABELS-VI: OWNER-APPROVED; DOCUMENT: docs/business-labels-vi.md; SHA256: {digest}]"


def p6_rows() -> list:
    register = ("OD-P6-2", f"synthetic approval, SHA-256 {sha256_bytes(P6_PROTOCOL_TEXT)} "
                           "[AG-P6-0: OWNER-APPROVED; PROTOCOL: VERSION 1]")
    return [register, *[(f"OD-P6-{index}", token) for index, token in enumerate(P6_TOKENS, start=5)]]


def p7_rows() -> list:
    register = ("OD-P7-4", f"synthetic approval, SHA-256 {sha256_bytes(P7_PROTOCOL_TEXT)} "
                           "[AMENDMENT: OWNER-APPROVED; PROTOCOL: VERSION 2]")
    return [register, *[(f"OD-P7-{index}", token) for index, token in enumerate(P7_TOKENS, start=5)]]


def world(tmp_path, *, vietnamese=None, p8_rows=None, files=None, platt=None) -> dict:
    """Write and commit the synthetic repository and write the refit and its calibrator beside it.

    ``vietnamese`` maps (source features, grade count) to the Vietnamese document; ``p8_rows`` maps the document's
    SHA-256 to the decision rows of the PHASE 8 contract; ``files`` replaces or adds committed files.
    """
    tmp_path = Path(tmp_path)
    fitted, rows = fitted_model()
    manifest, refit_sha, manifest_sha = syn.write_refit(tmp_path / "refit", fitted)
    calibrator = tmp_path / "calibrator.json"
    calibrator_sha = syn.write_calibrator(calibrator, *(platt or (syn.PLATT_A, syn.PLATT_B)))
    names = source_features(fitted["preprocessing"])
    n_grades = SCORE_CONFIG["GRADE_COUNT"]
    if vietnamese is None:
        document = vietnamese_document(label_rows(names), grade_rows(n_grades))
    else:
        document = vietnamese(names, n_grades)
    digest = sha256_bytes(document)
    labels_rows = [("OD-P8-7", f"synthetic labels row {labels_token(digest)}")] if p8_rows is None else p8_rows(digest)
    content = {
        scoring_runs.CONTRACT: syn.contract(p6_rows()), scoring_runs.PROTOCOL: P6_PROTOCOL_TEXT,
        runs.CONTRACT: syn.contract(p7_rows()), runs.PROTOCOL: P7_PROTOCOL_TEXT,
        runs.FEATURE_CONTRACT: json.dumps({"entries": contract_entries()}).encode("utf-8"),
        display_labels.CONTRACT: syn.contract(labels_rows),
        display_labels.ENGLISH: english_document(names),
        display_labels.VIETNAMESE: document,
        **(files or {}),
    }
    root = syn.repository(tmp_path / "repo", syn.lock_token(refit_sha, manifest_sha, calibrator_sha),
                          syn.phase5_tokens(tau=TAU, global_rows="ALL"), content)
    return {"root": root, "manifest": manifest, "calibrator": calibrator, "config": config_source(),
            "fitted": fitted, "rows": rows, "entries": contract_entries(), "names": names, "n_grades": n_grades,
            "vietnamese": document}
