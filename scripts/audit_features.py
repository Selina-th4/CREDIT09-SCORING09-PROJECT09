import argparse
import ast
import contextlib
import copy
import hashlib
import importlib.metadata
import io
import os
import platform
import re
import resource
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import pyarrow as pa  # noqa: E402
import pyarrow.compute as pc  # noqa: E402
import pyarrow.parquet as pq  # noqa: E402

from src import config  # noqa: E402
from src.contracts import feature_contract as fc  # noqa: E402
from src.loading import RAW_FILE_SPECS, sha256_of, verify_raw_data  # noqa: E402
from src.paths import DATA_RAW, PROJECT_ROOT  # noqa: E402
from src.pipeline import evidence as ev  # noqa: E402
from src.pipeline import leakage_baseline as lb  # noqa: E402
from src.pipeline import regression as rg  # noqa: E402
from src.pipeline import splits  # noqa: E402
from src.pipeline.regression import (  # noqa: E402
    APPLICATION_EVIDENCE_REL, HANDOFF_EVIDENCE_REL, VERDICT_PASS, VERDICT_STOP, governance_counts)
from src.pipeline.staging import PARQUET_OPTIONS  # noqa: E402

STEP = "STEP 2.8"
ID = config.ID_COLUMN
LABEL = config.TARGET_COLUMN
LEAKAGE_EVIDENCE_REL = Path("docs/evidence/06-leakage-evidence/evidence.json")
STAGING_EVIDENCE_REL = Path("docs/evidence/08-input-staging/evidence.json")
BUREAU_EVIDENCE_REL = Path("docs/evidence/11-bureau-aggregation/evidence.json")
PACKAGE_12 = Path("docs/evidence/12-previous-installments-aggregation")
POS_CARD_EVIDENCE_REL = Path("docs/evidence/13-pos-card-aggregation/evidence.json")
FEATURE_EVIDENCE_REL = Path("docs/evidence/14-feature-assembly/evidence.json")
FEATURE_TABLE_REL = Path("data/processed/feature_table.parquet")
DRAFT_CONTRACT_REL = splits.artifact_paths()[0].parent / "feature_contract.json"
PACKAGE_DIR = Path("docs/evidence/15-quality-leakage-audit")
PACKAGE_REL = PACKAGE_DIR / "evidence.json"
PART_REL = PACKAGE_DIR / "quality-leakage/evidence.json"
FROZEN_CONTRACT_REL = PACKAGE_DIR / "feature_contract.json"
REPORT_REL = Path("docs/15-quality-leakage-audit.md")
THRESHOLD_REL = PACKAGE_DIR / "threshold/evidence.json"
THRESHOLD_REPORT_REL = Path("docs/15-leakage-threshold.md")
EVIDENCE_VERDICTS = (STAGING_EVIDENCE_REL, splits.SEAL_EVIDENCE_REL, APPLICATION_EVIDENCE_REL, BUREAU_EVIDENCE_REL,
                     PACKAGE_12 / "previous/evidence.json", PACKAGE_12 / "installments/evidence.json",
                     POS_CARD_EVIDENCE_REL, FEATURE_EVIDENCE_REL)
SOURCE_TABLES = ("application_train.csv", "bureau.csv", "bureau_balance.csv", "previous_application.csv",
                 "installments_payments.csv", "POS_CASH_balance.csv", "credit_card_balance.csv")

PINS = {
    "docs/evidence/02-khao-sat-bureau/evidence.json":
        "b8d8ecb17b44b364880c3270ec5297f65d47e0d72ebc0c2a9d70321e8dfa7db8",
    "docs/evidence/03-khao-sat-previous/evidence.json":
        "b9348465daa2b73761406681f5f09b80f8a7c6d147a65c13afcca6f0ef847cb2",
    "docs/evidence/04-khao-sat-pos-card/evidence.json":
        "1146b795792ca5f59ccd15dad12ca754332d78446703cb1f23d2f4e48a2576ce",
    "docs/evidence/05-temporal-semantics/evidence.json":
        "6f5e4b271ef441ea3d1b6965fffcee1668bb8b2feca577757ed18d036f2d9983",
    LEAKAGE_EVIDENCE_REL.as_posix(): "ecde38cc8b1578d894dc8b83a8c8e0e9fa5b2e9ba3ec50ca7ba58df18988be0d",
    HANDOFF_EVIDENCE_REL.as_posix(): rg.HANDOFF_EVIDENCE_SHA256,
    STAGING_EVIDENCE_REL.as_posix(): "d8ce45e401931142080d2cbdfc9eb1e816a2ebce5e946c1a2a96a9fdf8d8668a",
    splits.SEAL_EVIDENCE_REL.as_posix(): "a08e2708d85a6d4fd1f81d7ab402eb8ee647c6eefa49441f1f79acd4d3973508",
    APPLICATION_EVIDENCE_REL.as_posix(): "fc949385e0d41797e7c7b8c7a8888cdbde3a1b305f005d5185d63e9232be2b83",
    BUREAU_EVIDENCE_REL.as_posix(): "c4b62e2cee4a0bce398a075dfb32f04ff083db877d1350f8f0b6cfcab2888bdb",
    rg.MANIFEST_REL.as_posix(): rg.MANIFEST_SHA256,
    (PACKAGE_12 / "previous/evidence.json").as_posix():
        "156c4ec32650f6b833990587cd20a4866c47ce9932f472c38dbe45a0db1e8061",
    (PACKAGE_12 / "installments/evidence.json").as_posix():
        "a98da3d4a33a51d27744ce2ceb82d825dbd220104c9eec917f2e72e0a6a700e4",
    (PACKAGE_12 / "evidence.json").as_posix(): "627d7200dd9a29f8830cbe1d112fd317649c1f16593354c9d82e6b73a9d75cc9",
    POS_CARD_EVIDENCE_REL.as_posix(): "e14bdc1e05abc7e816fc3904f2f893493cd594bacc0ea28075c142c1df4b610f",
    FEATURE_EVIDENCE_REL.as_posix(): "e683b818b5e126a0b82a14d39d154870848b2571a75e994373bfa2417dc0701f",
}
EXPECTED_GOVERNANCE = (60, 12, 7)
EXPECTED_DEVELOPMENT_ROWS = 246_008
EXPECTED_COLUMNS = 508
EXPECTED_ASSESSMENTS = 80
EXPECTED_AUDIT_RECORDS = 19
# Expected regression tally per registry snapshot: implementation, governance drift, later-STEP scope, previously
# accepted, historical checkpoint boundary. The second entry is derived from the classification rules, not observed.
EXPECTED_TALLIES = {(59, 11, 8): (0, 6, 8, 5, 0), (60, 12, 7): (0, 11, 8, 1, 36)}
EXPECTED_SOURCE_FEATURES = 503
USABLE_STATES = ("ELIGIBLE", "ELIGIBLE_WITH_AUDIT")
BASELINE_SOURCES = ("src/pipeline/leakage_baseline.py",)
# Imports, keywords and names the baseline module may not hold: tuning, early stopping, other models, folds,
# calibration, importance and SHAP.
BASELINE_FORBIDDEN = {"optuna", "shap", "xgboost", "catboost", "early_stopping", "early_stopping_rounds", "eval_set",
                      "callbacks", "feature_importances_", "feature_importance", "StratifiedKFold", "KFold",
                      "train_test_split", "GridSearchCV", "RandomizedSearchCV", "CalibratedClassifierCV",
                      "cross_val_score", "cross_val_predict"}
OOF_SPECIFICATION = ("Rows in the order of data/processed/feature_table.parquet (SK_ID_CURR ascending), Development "
                     "members only; value predict_proba(X)[:, 1] of the model fitted while the row's fold was held "
                     "out, not rounded; IEEE-754 float64 little-endian (<f8), contiguous, no header, no separator; "
                     "SHA-256 hex. ids_sha256 and folds_sha256 hash int64 little-endian (<i8) in the same order.")
METRIC_FORMULAS = {
    "fold": "AUC_k = roc_auc_score(y[fold == k], oof[fold == k]) for k = 0..4",
    "mean": "mean = (1 / 5) * sum(AUC_k)",
    "std": "std = sqrt(sum((AUC_k - mean)^2) / (5 - 1)), ddof=1",
    "pooled": "pooled = roc_auc_score(y, oof) over every Development row",
}
BASELINE_BOUNDARIES = {
    "comparison": lb.COMPARISON,
    "scope": "Development only; no tuning, model comparison, model selection, ablation, SHAP, feature ranking or "
             "calibration; not a final model.",
    "holdout": "no Holdout row, identifier or statistic is read; unlock_count stays 0.",
    "threshold": "no threshold is chosen here; the rule and value are decided at CP4.",
}
# The Owner's leakage-warning trigger. It asks for an investigation and decides nothing else.
THRESHOLD_DECISION = {
    "reference": "CP4-2026-10-09/leakage-warning-trigger",
    "decided": "2026-10-09",
    "rule": "mean_5fold_development_roc_auc >= 0.90",
    "statistic": "mean ROC-AUC over the five existing Stratified CV folds on Development",
    "operator": ">=",
    "value": 0.90,
    "kind": "project-specific investigation trigger",
    "dec": "DEC-060",
    "semantics": [
        "An activated trigger means an investigation is required, not that leakage is confirmed.",
        "A value below 0.90 does not establish that leakage is absent.",
        "The trigger applies only to the mean ROC-AUC of the existing Development five-fold protocol.",
        "No Holdout data, prediction, metric or sealed content sets, validates, adjusts or justifies the trigger.",
        "It is not a model-selection criterion, an operational decision cutoff, a tuning objective or a PASS/FAIL "
        "model-performance gate.",
        "It is not changed after model results are inspected.",
        "0.90 is an Owner-selected internal governance rule; the project evidence does not establish it as "
        "empirically optimal or externally mandated, and it is neither a regulatory threshold nor an industry "
        "benchmark.",
        "The baseline values are observations, not PHASE 3 floors or selection requirements, and give the 0.90 "
        "trigger no statistical validity.",
    ],
    "supersedes": [
        {"proposal": "CV AUC above 0.82 read as leakage",
         "source": "docs/khao-sat-chi-so-credit-scoring.md §5.3 and §8 item 2 (proposal document, left unchanged)"},
        {"proposal": "Holdout AUC of at least 0.75 as a minimum PASS gate",
         "source": "docs/khao-sat-chi-so-credit-scoring.md §5.3 (proposal document, left unchanged)"},
    ],
}

DECISIONS_REL = Path("docs/quyet-dinh-da-chot.md")
# Code whose identity R1 records. Only the EXPECTED_GOVERNANCE line of the first file may change after R1.
CODE_FILES = ("scripts/audit_features.py", "src/pipeline/regression.py", "src/pipeline/leakage_baseline.py")
GOVERNANCE_LINE = re.compile(r"^EXPECTED_GOVERNANCE = \(\d+, \d+, \d+\)$", re.M)
# Corrected wording of the draft's category policy and same-person destination, applied in the frozen contract only.
F04_CATEGORIES = ("Null for every column. No category vocabulary is fitted on all of Development before the folds or "
                  "taken from the Holdout; vocabularies may be fitted inside fold-train in PHASE 3, within the "
                  "preprocessing pipeline.")
SAME_PERSON_DESTINATION = "later governance and reporting (PHASE 4, 11)"
FROZEN_STATUS = ("frozen by STEP 2.8; in force from PHASE 3 only while the evidence 15 package index records the state "
                 "FINAL")
PACKAGE_STATES = ("PARTIAL", "FINAL")

STATES = ("ELIGIBLE", "ELIGIBLE_WITH_AUDIT", "INELIGIBLE", "OWNER_DEFERRED")
# Group id -> (eligibility state, reference); an empty mapping leaves every group undecided.
ELIGIBILITY_DECISIONS = {
    "E01": ("ELIGIBLE_WITH_AUDIT", "CP2-2026-10-05/E01"),
    "E02": ("ELIGIBLE_WITH_AUDIT", "CP2-2026-10-05/E02"),
    "E03": ("ELIGIBLE_WITH_AUDIT", "CP2-2026-10-05/E03"),
    "E04": ("ELIGIBLE_WITH_AUDIT", "CP2-2026-10-05/E04"),
    "E05": ("INELIGIBLE", "CP2-2026-10-05/E05"),
    "E06": ("ELIGIBLE_WITH_AUDIT", "CP2-2026-10-05/E06"),
    "E07": ("ELIGIBLE_WITH_AUDIT", "CP2-2026-10-05/E07"),
    "E08": ("ELIGIBLE", "CP2-2026-10-05/E08"),
    "R01": ("ELIGIBLE", "CP2-2026-10-05/R01"),
    "R02": ("ELIGIBLE", "CP2-2026-10-05/R02"),
    "R03": ("ELIGIBLE", "CP2-2026-10-05/R03"),
    "R04a": ("ELIGIBLE_WITH_AUDIT", "CP2-2026-10-05/R04a"),
    "R04b": ("ELIGIBLE", "CP2-2026-10-05/R04b"),
    "R05": ("ELIGIBLE", "CP2-2026-10-05/R05"),
    "R06": ("ELIGIBLE", "CP2-2026-10-05/R06"),
    "R07": ("ELIGIBLE", "CP2-2026-10-05/R07"),
    "R08": ("ELIGIBLE", "CP2-2026-10-05/R08"),
    "R09": ("ELIGIBLE", "CP2-2026-10-05/R09"),
    "R10": ("ELIGIBLE", "CP2-2026-10-05/R10"),
}
# Predictors per state implied by the decisions; an independent check that they are recorded as decided.
EXPECTED_ELIGIBILITY = {"ELIGIBLE": 460, "ELIGIBLE_WITH_AUDIT": 43, "INELIGIBLE": 3, "OWNER_DEFERRED": 0}
# Groups reviewed individually, matched in order by feature names, a source column or a block. Every other predictor
# falls into a residual group keyed by its block and its STEP 1.7 status signature.
NAMED_GROUPS = (
    ("E01", "application social-circle columns",
     {"names": ("OBS_30_CNT_SOCIAL_CIRCLE", "DEF_30_CNT_SOCIAL_CIRCLE", "OBS_60_CNT_SOCIAL_CIRCLE",
                "DEF_60_CNT_SOCIAL_CIRCLE")}),
    ("E02", "application EXT_SOURCE columns", {"names": ("EXT_SOURCE_1", "EXT_SOURCE_2", "EXT_SOURCE_3")}),
    ("E03", "bureau AMT_CREDIT_SUM_OVERDUE aggregates", {"source": "bureau.csv:AMT_CREDIT_SUM_OVERDUE"}),
    ("E04", "bureau DAYS_CREDIT_ENDDATE aggregates", {"source": "bureau.csv:DAYS_CREDIT_ENDDATE"}),
    ("E05", "bureau DAYS_CREDIT_UPDATE aggregates", {"source": "bureau.csv:DAYS_CREDIT_UPDATE"}),
    ("E06", "bureau_balance MONTHS_BALANCE aggregates", {"source": "bureau_balance.csv:MONTHS_BALANCE"}),
    ("E07", "other bureau_balance features, aggregated over rows identified by MONTHS_BALANCE",
     {"block": "bureau_balance"}),
    ("E08", "previous_application DAYS_DECISION aggregates (CS-09)",
     {"source": "previous_application.csv:DAYS_DECISION"}),
)
# Residual groups refined into two parts by source column: predictors with one of the sources form part "a", the
# others part "b". Value: parent group id, refinement reference, title of part "a", sources.
RESIDUAL_SPLITS = {
    ("bureau", "no STEP 1.7 status"): ("R04", "CP2-2026-10-05", "overdue and prolongation aggregates",
                                       ("bureau.csv:AMT_CREDIT_MAX_OVERDUE", "bureau.csv:CREDIT_DAY_OVERDUE",
                                        "bureau.csv:CNT_CREDIT_PROLONG")),
}
TRACKED_CF = {
    "CF-NA": ("OPEN — context for the eligibility decisions", "STEP 2.8 CP2"),
    "CF-SNE": ("OPEN — context for the eligibility decisions", "STEP 2.8 CP2"),
    "CF-QUESTIONS": ("OPEN — not answerable from Development data; recorded per question", "STEP 2.8 CP2"),
    "CF-H-11.OUTCOME_TIMING": ("UNRESOLVED — recorded, not inferred", "carried beyond STEP 2.8"),
    "CF-H-11.OUTCOME_EVENTS": ("UNRESOLVED — recorded, not inferred", "carried beyond STEP 2.8"),
    "CF-H-11.NO_TIMING": ("UNRESOLVED — recorded, not inferred", "carried beyond STEP 2.8"),
    "CF-H-11.KEY_ROLE": ("UNRESOLVED — recorded, not inferred", "carried beyond STEP 2.8"),
    "CF-H-10.U1": ("UNRESOLVED — recorded, not inferred", "carried beyond STEP 2.8"),
    "CF-H-10.U2": ("UNRESOLVED — recorded, not inferred", "carried beyond STEP 2.8"),
    "CF-H-10.U9": ("UNRESOLVED — recorded, not inferred", "carried beyond STEP 2.8"),
    "CF-THRESHOLD": ("OPEN — traceability only; no CP2 decision", "value decided at CP4/CP5, Pha B"),
}
MISSING_BANDS = ((0.0, "none"), (0.01, "up to 1%"), (0.10, "1–10%"), (0.50, "10–50%"), (1.0, "50–100%"))
FORBIDDEN_KEYS = ("missing_count", "nan_counts", "row_count", "rows_missing", "class_counts", "target_rate",
                  "target_counts", "holdout_rows", "frequencies", "value_counts")

NOTES = {
    "partial": ("This package is PARTIAL. It holds the STEP 2.8 Pha A part only; the threshold part and the frozen "
                "feature contract do not exist yet. The STEP 2.7 contract `artifacts/feature_contract.json` stays the "
                "historical draft and is not modified."),
    "development_only": ("Every statistic is computed on the Development feature table. No Holdout file is read, no "
                         "Holdout statistic is computed and nothing is unlocked."),
    "exposure": ("Observations are published as flags, bands, category names and column lists only. No absolute "
                 "Development count of a column is published, because combined with published whole-table counts it "
                 "would yield a Holdout count by subtraction."),
    "no_change": ("No value is filled, clipped, encoded, transformed or dropped, and no column or row is removed. "
                  "The value 365243 is observed only; its handling belongs to PHASE 3."),
    "leakage": ("The STEP 1.7 statuses are copied verbatim and never merged. No new leakage verdict is drawn; a "
                "SIGNAL_NOT_EXCLUDED status does not make a feature ineligible by itself."),
    "eligibility": ("Feature groups and their evidence are presented for the Owner's decision. The decision uses the "
                    "governance policy and the leakage evidence only, never predictive performance; no metric is "
                    "computed. Eligibility is recorded in this evidence and later in the frozen contract header, "
                    "never as a contract field."),
    "same_person": ("Different `SK_ID_CURR` values cannot be assumed to represent different real-world persons beyond "
                    "what the available dataset evidence can establish; same-person leakage across `SK_ID_CURR` is "
                    "not claimed to be solved. Rows identical on every feature are not read as the same person."),
    "scan_limit": ("The no-fit, label and access scans are defense in depth: they detect named calls, imports and "
                   "literals, not behaviour built at runtime by other means."),
}

NO_FIT_CALLS = {"fit", "fit_transform", "transform", "fillna", "interpolate", "replace", "clip", "get_dummies",
                "drop_duplicates", "dropna", "astype", "cast", "sample"}
METRIC_NAMES = {"roc_auc_score", "roc_curve", "auc", "gini", "mutual_info_classif", "information_value", "woe"}
# The gated reader and unlock names are covered by the access scan.
BOUNDARY_NAMES = {"assemble_sealed", "route_rows", "route_block"}
ELIGIBILITY_FUNCTIONS = ("group_register", "eligibility_problems", "block_context", "group_record")
CODE_SOURCES = ("scripts/audit_features.py",)

ALLOWED_STATUS = (
    "scripts/audit_features.py", "src/pipeline/regression.py", "tests/test_audit_features.py",
    "src/pipeline/leakage_baseline.py", THRESHOLD_REL.as_posix(), THRESHOLD_REPORT_REL.as_posix(),
    FROZEN_CONTRACT_REL.as_posix(),
    PACKAGE_REL.as_posix(), PART_REL.as_posix(), REPORT_REL.as_posix(),
    "plans/260925-roadmap-phase-0-10/execution-contract-step-2-8.md",
    "plans/260925-roadmap-phase-0-10/execution-plan-step-2-8.md",
    "plans/260925-roadmap-phase-0-10/nhat-ky-thuc-thi.md",
    "plans/reports/code-review-261002-2236-step-2-4-review-2-report.md",
    "plans/reports/code-review-261003-1546-step-2-4-review-3-report.md",
    "docs/khao-sat-chi-so-credit-scoring.md", "docs/tieu-chi-danh-gia-du-an.md",
)
PACKAGE_FILES = {"evidence.json", "quality-leakage/evidence.json"}
THRESHOLD_FILE = "threshold/evidence.json"
FROZEN_FILE = "feature_contract.json"


def stop(title: str, problems: list) -> None:
    raise SystemExit(f"STOP - {title}:\n" + "\n".join(f"  {p}" for p in problems))


def pass_fail(ok) -> str:
    return "PASS" if ok else "FAIL"


def pin_problems() -> list:
    return [p for p, sha in PINS.items() if sha256_of(PROJECT_ROOT / p) != sha]


def preread_problems() -> list:
    # The membership is checked through the split artifact and the unlock log only; nothing sealed is opened.
    problems = [f"{rel} is not PASS" for rel in EVIDENCE_VERDICTS
                if ev.read_json(PROJECT_ROOT / rel)["verdict"] != "PASS"]
    seal = ev.read_json(PROJECT_ROOT / splits.SEAL_EVIDENCE_REL)
    if sha256_of(PROJECT_ROOT / splits.artifact_paths()[0]) != seal["artifacts"]["splits"]["sha256"]:
        problems.append("split artifact differs from the seal evidence")
    log_rel = Path(splits.seal_evidence_files()[1])
    log = seal[splits.LOG_KEY]
    state = ev.read_json(PROJECT_ROOT / log_rel)
    if sha256_of(PROJECT_ROOT / log_rel) != log["sha256"] or not state == log["state"] == splits.initial_unlock_log():
        problems.append("unlock log differs from its initial sealed state")
    if governance_counts() != EXPECTED_GOVERNANCE:
        problems.append(f"governance counts {governance_counts()}")
    return problems


def _contract_order(entries: list) -> list:
    return [{k: e[k] for k in fc.FIELDS} if set(e) == set(fc.FIELDS) else e for e in entries]


def draft_document() -> dict:
    # The draft is read from the STEP 2.7 artifact; its equality with evidence 14 is gate G2.
    return ev.read_json(PROJECT_ROOT / DRAFT_CONTRACT_REL)


def input_problems(e14: dict) -> list:
    problems = []
    if sha256_of(PROJECT_ROOT / FEATURE_TABLE_REL) != e14["development"]["sha256"]:
        problems.append("feature table differs from evidence 14")
    if sha256_of(PROJECT_ROOT / DRAFT_CONTRACT_REL) != e14["contract"]["sha256"]:
        problems.append("draft contract differs from evidence 14")
    elif ev.read_json(PROJECT_ROOT / DRAFT_CONTRACT_REL) != e14["contract"]["document"]:
        problems.append("draft contract content differs from evidence 14")
    return problems


def _missing(column):
    return pc.is_null(column, nan_is_null=True)


def _numeric(column) -> bool:
    return pa.types.is_integer(column.type) or pa.types.is_floating(column.type)


def key_problems(table: pa.Table, members) -> list:
    keys = table.column(ID)
    problems = []
    if keys.null_count:
        problems.append("missing key")
    if pc.count_distinct(keys).as_py() != table.num_rows:
        problems.append("duplicate key")
    if not np.array_equal(np.sort(keys.to_numpy()), np.sort(np.asarray(members, dtype=np.int64))):
        problems.append("keys differ from the Development membership")
    return problems


def target_problems(table: pa.Table, entries: list) -> list:
    labels = [e["name"] for e in entries if e["kind"] == "label"]
    problems = [] if labels == [LABEL] else [f"label entries {labels}"]
    column = table.column(LABEL)
    if column.null_count:
        problems.append("missing label")
    values = set(pc.unique(column).to_pylist())
    if not values <= {0, 1}:
        problems.append("label outside {0, 1}")
    return problems


def schema_problems(table: pa.Table, entries: list) -> list:
    dtypes = {pa.int64(): "int64", pa.float64(): "double", pa.string(): "string"}
    problems = [] if table.column_names == [e["name"] for e in entries] else ["column order differs from the contract"]
    for field, e in zip(table.schema, entries):
        if dtypes.get(field.type, str(field.type)) != e["dtype"]:
            problems.append(f"{field.name}: dtype differs from the contract")
    return problems


def structural_problems(table: pa.Table, entries: list) -> list:
    problems = []
    for e in entries:
        column = table.column(e["name"])
        if e["missing_semantics"] == fc.NOT_APPLICABLE and pc.sum(_missing(column)).as_py():
            problems.append(f"{e['name']}: missing value under NOT_APPLICABLE")
        if e["transform_ref"] in fc.COUNT_TRANSFORMS and (pc.min(column).as_py() or 0) < 0:
            problems.append(f"{e['name']}: negative count")
        if e["transform_ref"] == "aggregate.presence" and not set(pc.unique(column).to_pylist()) <= {0, 1}:
            problems.append(f"{e['name']}: presence flag outside {{0, 1}}")
    return problems


def band(part: int, whole: int) -> str:
    if whole == 0:
        return "not applicable"
    if part == 0:
        return "none"
    if part == whole:
        return "all"
    share = part / whole
    return next(label for limit, label in MISSING_BANDS[1:] if share <= limit)


def relation(subset, condition) -> str:
    # How many rows of the subset meet the condition, as a band word only.
    n = int(np.sum(subset))
    if n == 0:
        return "not applicable"
    k = int(np.sum(subset & condition))
    return "all" if k == n else "none" if k == 0 else "some"


def _digest(column, with_values: bool) -> str:
    column = column.combine_chunks() if isinstance(column, pa.ChunkedArray) else column
    missing = _missing(column).to_numpy(zero_copy_only=False)
    digest = hashlib.sha256(str(column.type).encode() + np.packbits(missing).tobytes())
    if with_values:
        present = pc.filter(column, pc.invert(_missing(column)))
        if _numeric(column):
            digest.update(present.to_numpy().tobytes())
        else:
            digest.update("\x00".join(present.to_pylist()).encode("utf-8"))
    return digest.hexdigest()


def observations(table: pa.Table, entries: list) -> dict:
    # Flags, bands, category names and column lists only; no absolute count of any kind.
    predictors = [e["name"] for e in entries if e["kind"] == "predictor"]
    rows = table.num_rows
    columns, by_values, by_mask = {}, {}, {}
    for name in predictors:
        column = table.column(name)
        n_missing = int(pc.sum(_missing(column)).as_py() or 0)
        present = pc.filter(column, pc.invert(_missing(column)))
        record = {"missing_band": band(n_missing, rows), "all_missing": n_missing == rows,
                  "constant": pc.count_distinct(present).as_py() <= 1}
        if _numeric(column) and len(present):
            record["negative_values"] = pc.min(present).as_py() < 0
            record["value_365243"] = bool(pc.any(pc.equal(present, 365243)).as_py())
            if "DAYS_" in name:
                record["positive_days_values"] = pc.max(present).as_py() > 0
        columns[name] = record
        by_values.setdefault(_digest(column, True), []).append(name)
        if 0 < n_missing < rows:
            by_mask.setdefault(_digest(column, False), []).append(name)
    identical = sorted(sorted(group) for group in by_values.values() if len(group) > 1)
    for group in identical:
        for name in group:
            columns[name]["identical_to"] = [n for n in group if n != name]
    frame = table.select(predictors).to_pandas()
    identical_rows = bool(frame.duplicated().any())
    del frame
    return {
        "columns": columns,
        "identical_column_groups": identical,
        "missing_pattern_groups": sorted(sorted(group) for group in by_mask.values() if len(group) > 1),
        "rows_identical_on_every_feature": identical_rows,
        "step_2_3_p6": p6_observations(table),
    }


def p6_observations(table: pa.Table) -> dict:
    days = table.column("DAYS_EMPLOYED").to_numpy(zero_copy_only=False)
    sentinel = days == 365243
    organisation = np.asarray(table.column("ORGANIZATION_TYPE").to_pylist(), dtype=object)
    income = np.asarray(table.column("NAME_INCOME_TYPE").to_pylist(), dtype=object)
    xna = organisation == "XNA"
    car_flag = np.asarray(table.column("FLAG_OWN_CAR").to_pylist(), dtype=object)
    car_age_missing = _missing(table.column("OWN_CAR_AGE")).to_numpy(zero_copy_only=False)
    sentinel_income = sorted({str(x) for x in income[sentinel]})
    decision_max = table.column("PREV_DAYS_DECISION_MAX")
    return {
        "days_employed_365243_rows_with_organization_xna": relation(sentinel, xna),
        "organization_xna_rows_with_days_employed_365243": relation(xna, sentinel),
        "income_types_of_days_employed_365243_rows": sentinel_income,
        "those_income_types_also_occur_without_365243": bool(np.any(np.isin(income[~sentinel], sentinel_income))),
        "flag_own_car_n_rows_with_own_car_age_missing": relation(car_flag == "N", car_age_missing),
        "flag_own_car_y_rows_with_own_car_age_present": relation(car_flag == "Y", ~car_age_missing),
        "co_occurring_missing_blocks": "recorded as missing_pattern_groups",
        "cross_column_relations": "recorded as identical_column_groups and the relations above; no further inference",
        "domain_anomalies": "recorded per column as negative_values and positive_days_values; no meaning assigned",
        "previous_days_decision_maximum_equal_to_0_present": bool(pc.any(pc.equal(decision_max, 0)).as_py()),
    }


def exposure_problems(part: dict) -> list:
    problems = []

    def walk(node, path):
        if isinstance(node, bool) or node is None or isinstance(node, str):
            return
        if isinstance(node, (int, float)):
            problems.append(f"number at {path}")
        elif isinstance(node, dict):
            for k, v in node.items():
                walk(v, f"{path}.{k}")
        elif isinstance(node, list):
            for i, v in enumerate(node):
                walk(v, f"{path}[{i}]")

    walk(part.get("data_quality", {}).get("observations", {}), "observations")
    text = ev.canonical_json(part)
    problems += [f"evidence holds {key}" for key in FORBIDDEN_KEYS if f'"{key}"' in text]
    return problems


def expected_assessments() -> dict:
    e6 = ev.read_json(PROJECT_ROOT / LEAKAGE_EVIDENCE_REL)
    constituents = {c["constituent_id"]: c for c in e6["constituents"] if c["table"] in SOURCE_TABLES}
    return {a["assessment_id"]: {"assessment_id": a["assessment_id"], "constituent_id": a["constituent_id"],
                                 "table": constituents[a["constituent_id"]]["table"],
                                 "column": constituents[a["constituent_id"]]["column"],
                                 "dimension": a["dimension"], "status": a["leakage_assessment_status"]}
            for a in e6["assessments"] if a["constituent_id"] in constituents}


def _assessments(obj, found: list) -> list:
    if isinstance(obj, dict):
        if "assessment_id" in obj:
            found.append(obj)
        for v in obj.values():
            _assessments(v, found)
    elif isinstance(obj, list):
        for v in obj:
            _assessments(v, found)
    return found


def status_problems(doc: dict, expected: dict) -> list:
    recorded = _assessments([doc["entries"], doc["header"]], [])
    problems = []
    if {a["assessment_id"] for a in recorded} != set(expected) or len(expected) != EXPECTED_ASSESSMENTS:
        problems.append("recorded assessments differ from the STEP 1.7 set")
    for a in recorded:
        reference = expected.get(a["assessment_id"])
        if a.get("status") not in fc.LEAKAGE_STATUSES:
            problems.append(f"{a['assessment_id']}: status {a.get('status')!r} is not a STEP 1.7 status")
        elif reference and (a["status"], a["dimension"]) != (reference["status"], reference["dimension"]):
            problems.append(f"{a['assessment_id']}: status or dimension differs from STEP 1.7")
    return problems


def audit_features(doc: dict) -> list:
    return [f for h in doc["header"]["evidence"] for f in h["audit_record_features"]]


def _direct(entry: dict):
    return entry["leakage"]["direct"] if isinstance(entry["leakage"], dict) else entry["leakage"]


def audit_problems(doc: dict) -> list:
    audited = set(audit_features(doc))
    problems = [] if len(audit_features(doc)) == EXPECTED_AUDIT_RECORDS else ["audit record count changed"]
    for e in doc["entries"]:
        direct = _direct(e)
        if isinstance(direct, list) and any(a["status"] == "SIGNAL_NOT_EXCLUDED" for a in direct):
            if e["name"] not in audited:
                problems.append(f"{e['name']}: SIGNAL_NOT_EXCLUDED source without an audit record")
    return problems


def carry_forward_records(e07: dict) -> list:
    items = {i["cf_id"]: i for i in e07["carry_forward"]["items"]}
    records = []
    for cf_id, (status, destination) in TRACKED_CF.items():
        item = items[cf_id]
        records.append({"item": cf_id, "title": item["title"], "source_records": list(item["source_records"]),
                        "status": status, "destination": destination})
    records.append({"item": "CS-09", "title": "a previous application may be the current one",
                    "source_records": ["CS-09.C1.OUTCOME", "CS-09.C1.AVAILABILITY"],
                    "status": "NOT_ASSESSABLE in STEP 1.7; Development observation recorded in step_2_3_p6",
                    "destination": "STEP 2.8 CP2 (group E08)"})
    return records


def carry_forward_problems(records: list) -> list:
    present = {r["item"] for r in records if r.get("status") and r.get("destination")}
    return [f"{item}: no status" for item in (*TRACKED_CF, "CS-09") if item not in present]


def _signature(entry: dict) -> str:
    direct = _direct(entry)
    if not isinstance(direct, list):
        return "no STEP 1.7 status"
    return "; ".join(sorted(f"{a['dimension']} {a['status']}" for a in direct))


def _matches(entry: dict, block: str, rule: dict) -> bool:
    if "names" in rule:
        return entry["name"] in rule["names"]
    if "source" in rule:
        return rule["source"] in entry["source_columns"]
    return block == rule["block"]


def feature_blocks(doc: dict) -> dict:
    return {name: b["block"] for b in doc["header"]["blocks"] for name in b["columns"][1:]}


def group_register(doc: dict) -> list:
    blocks = feature_blocks(doc)
    entries = {e["name"]: e for e in doc["entries"]}
    order = [b["block"] for b in doc["header"]["blocks"]]
    named = {gid: (title, []) for gid, title, _ in NAMED_GROUPS}
    residual = {}
    for e in doc["entries"]:
        if e["kind"] != "predictor":
            continue
        block = blocks[e["name"]]
        target = next((gid for gid, _, rule in NAMED_GROUPS if _matches(e, block, rule)), None)
        if target:
            named[target][1].append(e["name"])
        else:
            residual.setdefault((order.index(block), block, _signature(e)), []).append(e["name"])
    groups = [(gid, title, names) for gid, (title, names) in named.items()]
    for i, ((_, block, signature), names) in enumerate(sorted(residual.items()), start=1):
        gid, title = f"R{i:02d}", f"{block}: {signature}"
        if (block, signature) not in RESIDUAL_SPLITS:
            groups.append((gid, title, names))
            continue
        parent, _, part, sources = RESIDUAL_SPLITS[(block, signature)]
        if gid != parent:
            stop("eligibility register", [f"the refined group is {gid}, not {parent}"])
        first = [n for n in names if set(sources) & set(entries[n]["source_columns"])]
        groups.append((f"{gid}a", f"{title}; {part}", first))
        groups.append((f"{gid}b", f"{title}; other", [n for n in names if n not in first]))
    return groups


def _statuses(record: dict) -> list:
    return [f"{a['assessment_id']} {a['status']}" for a in record["assessments"]]


def block_context(doc: dict) -> list:
    # Column-set and structural assessments, verbatim from the block evidence, with the block or columns they cover.
    context = []
    for h in doc["header"]["evidence"]:
        provenance = h["leakage_provenance"]
        for record in provenance.get("block_level", []):
            context.append(({"block": h["blocks"][0], "columns": set(record["columns"])},
                            {"scope": "application column set", "assessments": _statuses(record)}))
        for block, records in provenance.get("structural", {}).items():
            for record in records:
                context.append(({"block": block, "columns": None},
                                {"scope": f"{record['key']} ({record['role']})", "assessments": _statuses(record)}))
    return context


def _covers(cover: dict, blocks: list, sources: set) -> bool:
    return cover["block"] in blocks and (cover["columns"] is None or bool(cover["columns"] & sources))


def refinement(gid: str):
    for parent, reference, _, sources in RESIDUAL_SPLITS.values():
        if gid in (f"{parent}a", f"{parent}b"):
            rule = (f"a source column in {', '.join(sources)}" if gid.endswith("a")
                    else f"every other predictor of {parent}")
            return {"refined_from": parent, "reference": reference, "rule": rule}
    return None


def audit_basis(audited: list, assessments: list, context: list) -> str:
    # States what the audit of a group rests on; never reads an absent assessment as a safe one.
    if audited:
        return f"{len(audited)} STEP 1.7 audit records"
    if assessments:
        return "direct STEP 1.7 assessments; no audit record"
    structural = sorted({a for c in context for a in c["assessments"] if a.endswith("SIGNAL_NOT_EXCLUDED")})
    if structural:
        return "no direct STEP 1.7 assessment or audit record; structural provenance only: " + "; ".join(structural)
    return "no direct STEP 1.7 assessment or audit record"


def group_record(gid: str, title: str, names: list, doc: dict, observed: dict, questions: list) -> dict:
    entries = {e["name"]: e for e in doc["entries"]}
    blocks = sorted({feature_blocks(doc)[n] for n in names})
    assessments = sorted({f"{a['assessment_id']} {a['status']}" for n in names
                          if isinstance(_direct(entries[n]), list) for a in _direct(entries[n])})
    prefixes = {a.split(".")[0] for a in assessments}
    audited = sorted(set(names) & set(audit_features(doc)))
    flags = sorted({k for n in names for k, v in observed["columns"][n].items() if v is True}
                   | ({"identical_to"} if any("identical_to" in observed["columns"][n] for n in names) else set()))
    decision = ELIGIBILITY_DECISIONS.get(gid)
    sources = {c for n in names for c in entries[n]["source_columns"]}
    context = [c for cover, c in block_context(doc) if _covers(cover, blocks, sources)]
    return {
        "group": gid,
        "title": title,
        "refinement": refinement(gid),
        "blocks": blocks,
        "features": names,
        "source_columns": sorted(sources),
        "step17_assessments": assessments,
        "block_references": sorted({r for n in names if isinstance(entries[n]["leakage"], dict)
                                    for r in entries[n]["leakage"]["block_references"]}),
        "block_level_context": context,
        "audit_record_features": audited,
        "audit_basis": audit_basis(audited, assessments, context),
        "data_quality_flags": flags,
        "open_questions": sorted(q for q in questions if q.split(".")[1] in prefixes),
        "owner_decision": {"state": decision[0], "reference": decision[1]} if decision else None,
    }


def eligibility_problems(groups: list, predictors: list, decisions: dict) -> list:
    problems = []
    seen = [n for g in groups for n in g["features"]]
    if sorted(seen) != sorted(predictors) or len(seen) != len(set(seen)):
        problems.append("predictors are not each in exactly one group")
    ids = {g["group"] for g in groups}
    if set(decisions) - ids:
        problems.append("decisions name unknown groups")
    for gid, (state, reference) in decisions.items():
        if state not in STATES or not reference:
            problems.append(f"{gid}: invalid state or missing reference")
    if decisions and set(decisions) != ids:
        problems.append("some groups have no decision")
    return problems


def eligibility_status(decisions: dict) -> str:
    return "RECORDED" if decisions else "AWAITING_CP2"


def eligibility_tally(groups: list, decisions: dict) -> dict:
    tally = dict.fromkeys(STATES, 0)
    for g in groups:
        if g["group"] in decisions:
            tally[decisions[g["group"]][0]] += len(g["features"])
    return tally


def scan_problems(rel: str, source: str) -> list:
    tree = ast.parse(source)
    problems = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            f = node.func
            name = f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", "")
            if name in NO_FIT_CALLS | METRIC_NAMES:
                problems.append(f"{rel}:{node.lineno} call {name}")
        elif isinstance(node, (ast.Name, ast.Attribute)):
            name = node.id if isinstance(node, ast.Name) else node.attr
            if name in BOUNDARY_NAMES | METRIC_NAMES:
                problems.append(f"{rel}:{node.lineno} reference {name}")
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            modules = [a.name for a in node.names] if isinstance(node, ast.Import) else [node.module or ""]
            if any(m.split(".")[0] == "sklearn" for m in modules):
                problems.append(f"{rel}:{node.lineno} import sklearn")
    functions = {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}
    for name in ELIGIBILITY_FUNCTIONS:
        for node in ast.walk(functions.get(name, ast.Module(body=[], type_ignores=[]))):
            if isinstance(node, ast.Name) and node.id in ("LABEL", "TARGET_COLUMN"):
                problems.append(f"{rel}: {name} names the label")
    return problems


def scope_scan() -> list:
    return [p for rel in CODE_SOURCES for p in scan_problems(rel, (PROJECT_ROOT / rel).read_text(encoding="utf-8"))]


def provenance_block() -> dict:
    return {
        "python": platform.python_version(), "pandas": pd.__version__, "pyarrow": pa.__version__,
        "numpy": np.__version__, "parquet_writer_options": PARQUET_OPTIONS,
        "raw_files": [{"file": f"data/raw/{n}", "sha256": sha256_of(DATA_RAW / n)} for n in sorted(RAW_FILE_SPECS)],
        "pins": [{"file": p, "sha256": s} for p, s in PINS.items()],
    }


def build_part() -> dict:
    before = verify_raw_data()
    if before:
        stop("raw integrity before the build", before)
    problems = pin_problems() + preread_problems()
    if problems:
        stop("preconditions", problems)
    e14 = ev.read_json(PROJECT_ROOT / FEATURE_EVIDENCE_REL)
    inputs = input_problems(e14)
    if inputs:
        stop("inputs", inputs)
    doc = draft_document()
    entries = _contract_order(doc["entries"])
    table = pq.read_table(PROJECT_ROOT / FEATURE_TABLE_REL)
    members = splits.load_development(PROJECT_ROOT)[ID].to_numpy()
    observed = observations(table, entries)
    gates = {
        "key": key_problems(table, members),
        "target": target_problems(table, entries),
        "schema": schema_problems(table, entries),
        "structural": structural_problems(table, entries),
    }
    del table
    expected = expected_assessments()
    e07 = ev.read_json(PROJECT_ROOT / HANDOFF_EVIDENCE_REL)
    carry = carry_forward_records(e07)
    questions = next(r["source_records"] for r in carry if r["item"] == "CF-QUESTIONS")
    groups = [group_record(gid, title, names, doc, observed, questions) for gid, title, names in group_register(doc)]
    predictors = [e["name"] for e in entries if e["kind"] == "predictor"]
    leakage = {
        "statuses": list(fc.LEAKAGE_STATUSES),
        "assessments": [expected[k] for k in sorted(expected)],
        "status_problems": status_problems(doc, expected),
        "audit_record_features": audit_features(doc),
        "audit_problems": audit_problems(doc),
        "signal_not_excluded_features": sorted(e["name"] for e in entries if isinstance(_direct(e), list)
                                               and any(a["status"] == "SIGNAL_NOT_EXCLUDED" for a in _direct(e))),
    }
    eligibility = {"states": list(STATES), "status": eligibility_status(ELIGIBILITY_DECISIONS), "groups": groups,
                   "tally": eligibility_tally(groups, ELIGIBILITY_DECISIONS),
                   "problems": eligibility_problems(groups, predictors, ELIGIBILITY_DECISIONS)}
    scope = scope_scan()
    access = splits.access_scan(PROJECT_ROOT)
    after = verify_raw_data()
    dec, dec_new, open_items = governance_counts()
    part = {
        "step": STEP,
        "part": "quality-leakage",
        "title": "data quality, leakage audit and eligibility evidence",
        "provenance": provenance_block(),
        "raw_integrity": {"before": before, "after": after},
        "inputs": {"feature_table": {"path": FEATURE_TABLE_REL.as_posix(), "sha256": e14["development"]["sha256"],
                                     "provenance": ev.REUSED, "source": FEATURE_EVIDENCE_REL.as_posix()},
                   "draft_contract": {"path": DRAFT_CONTRACT_REL.as_posix(), "sha256": e14["contract"]["sha256"],
                                      "provenance": ev.REUSED, "source": FEATURE_EVIDENCE_REL.as_posix()},
                   "development_rows": {"value": EXPECTED_DEVELOPMENT_ROWS, "provenance": ev.REUSED,
                                        "source": FEATURE_EVIDENCE_REL.as_posix()}},
        "data_quality": {"gates": {k: pass_fail(not v) for k, v in gates.items()},
                         "problems": gates, "observations": observed},
        "leakage": leakage,
        "carry_forward": carry,
        "eligibility": eligibility,
        "scope_scan": scope,
        "access_scan": access,
        "governance": {"dec": dec, "dec_049_plus": dec_new, "chua_chot": open_items, "provenance": ev.NEW},
        "notes": dict(NOTES),
    }
    ok = (not any(gates.values()) and not leakage["status_problems"] and not leakage["audit_problems"]
          and not carry_forward_problems(carry) and not eligibility["problems"]
          and eligibility["tally"] == EXPECTED_ELIGIBILITY and not scope
          and not access["violations"] and not after and not exposure_problems(part)
          and (dec, dec_new, open_items) == EXPECTED_GOVERNANCE)
    part["verdict"] = VERDICT_PASS if ok else VERDICT_STOP
    return part


def package_state(root: Path) -> str:
    return ev.read_json(root / PACKAGE_REL)["state"] if (root / PACKAGE_REL).exists() else "PARTIAL"


def package_index(root: Path) -> dict:
    # The state is kept from the stored index: only finalize_package writes FINAL.
    part = ev.read_json(root / PART_REL)
    has_threshold = (root / THRESHOLD_REL).exists()
    has_contract = (root / FROZEN_CONTRACT_REL).exists()
    frozen = {"path": FROZEN_CONTRACT_REL.as_posix(), "created": has_contract}
    if has_contract:
        frozen["sha256"] = sha256_of(root / FROZEN_CONTRACT_REL)
    return {
        "step": STEP,
        "title": "data quality, leakage audit, leakage threshold and frozen contract",
        "state": package_state(root),
        "parts": [{"part": "quality-leakage", "path": PART_REL.as_posix(), "sha256": sha256_of(root / PART_REL),
                   "verdict": part["verdict"], "eligibility": part["eligibility"]["status"]}]
        + ([{"part": "threshold", "path": THRESHOLD_REL.as_posix(), "sha256": sha256_of(root / THRESHOLD_REL),
             "verdict": ev.read_json(root / THRESHOLD_REL)["verdict"]}] if has_threshold else []),
        "pending": [name for name, done in (("threshold", has_threshold), ("feature_contract", has_contract))
                    if not done],
        "frozen_contract": frozen,
        "draft_contract": part["inputs"]["draft_contract"],
        "governance": part["governance"],
        "verdict": part["verdict"],
    }


def build(out_root: Path) -> int:
    part = build_part()
    ev.write_json(out_root / PART_REL, part)
    # The report is rendered from the stored evidence, so a JSON round trip cannot change it.
    ev.write_text(out_root / REPORT_REL, render(ev.read_json(out_root / PART_REL), package_state(out_root)))
    threshold = build_threshold_part(out_root)
    ev.write_json(out_root / THRESHOLD_REL, threshold)
    ev.write_text(out_root / THRESHOLD_REPORT_REL,
                  render_threshold(ev.read_json(out_root / THRESHOLD_REL), package_state(out_root)))
    ev.write_json(out_root / FROZEN_CONTRACT_REL, frozen_contract(ev.read_json(out_root / THRESHOLD_REL)["threshold"]))
    ev.write_json(out_root / PACKAGE_REL, package_index(out_root))
    verdict = VERDICT_PASS if part["verdict"] == threshold["verdict"] == VERDICT_PASS else VERDICT_STOP
    print(f"verdict: {verdict}")
    return 0 if verdict == VERDICT_PASS else 2


def render(e: dict, state: str = "PARTIAL") -> str:
    lines = []
    w = lines.append
    dq, lk, el = e["data_quality"], e["leakage"], e["eligibility"]
    obs = dq["observations"]
    w("# Data quality, leakage audit and eligibility evidence")
    w("")
    w(f"**Verdict: {e['verdict']}** · package state {state} · eligibility {el['status']}")
    w("")
    w(e["notes"]["partial"])
    w("")
    w(e["notes"]["development_only"])
    w("")
    w("## 1. Inputs")
    w("")
    for k in ("feature_table", "draft_contract"):
        x = e["inputs"][k]
        w(f"- `{x['path']}`: SHA-256 `{x['sha256']}` ({x['provenance']}, `{x['source']}`).")
    w(f"- Development rows: {e['inputs']['development_rows']['value']:,} (the Development membership).")
    w("")
    w("## 2. Data-quality gates")
    w("")
    w("| Gate | Result |")
    w("|---|---|")
    for k in sorted(dq["gates"]):
        w(f"| {k} | {dq['gates'][k]} |")
    w("")
    w("## 3. Data-quality observations")
    w("")
    w(e["notes"]["exposure"])
    w("")
    w(e["notes"]["no_change"])
    w("")
    cols = obs["columns"]
    for label, key in (("Constant columns", "constant"), ("All-missing columns", "all_missing"),
                       ("Columns with negative values", "negative_values"),
                       ("`DAYS_` columns with positive values", "positive_days_values"),
                       ("Columns holding 365243", "value_365243")):
        names = sorted(n for n, c in cols.items() if c.get(key) is True)
        w(f"- {label}: {', '.join(f'`{n}`' for n in names) or 'none'}.")
    w(f"- Groups of identical columns: {len(obs['identical_column_groups'])}; groups of columns sharing one missing "
      f"pattern: {len(obs['missing_pattern_groups'])}.")
    w(f"- Rows identical on every feature: {'present' if obs['rows_identical_on_every_feature'] else 'none'}.")
    w("")
    w("| Missing band | Columns |")
    w("|---|---:|")
    bands = {}
    for c in cols.values():
        bands[c["missing_band"]] = bands.get(c["missing_band"], 0) + 1
    for _, label in MISSING_BANDS:
        if label in bands:
            w(f"| {label} | {bands[label]} |")
    if "all" in bands:
        w(f"| all | {bands['all']} |")
    w("")
    w("**STEP 2.3 P6 observations.**")
    w("")
    for k, v in sorted(obs["step_2_3_p6"].items()):
        w(f"- `{k}`: {', '.join(v) if isinstance(v, list) else v}")
    w("")
    w(e["notes"]["same_person"])
    w("")
    w("## 4. Leakage audit")
    w("")
    w(e["notes"]["leakage"])
    w("")
    table = {}
    for a in lk["assessments"]:
        table[(a["dimension"], a["status"])] = table.get((a["dimension"], a["status"]), 0) + 1
    w("| Dimension | Status | Assessments |")
    w("|---|---|---:|")
    for (dimension, status), n in sorted(table.items()):
        w(f"| {dimension} | {status} | {n} |")
    w("")
    w(f"Status problems: {len(lk['status_problems'])}. Audit records: {len(lk['audit_record_features'])}; audit "
      f"problems: {len(lk['audit_problems'])}. Features with a SIGNAL_NOT_EXCLUDED source: "
      + ", ".join(f"`{n}`" for n in lk["signal_not_excluded_features"]) + ".")
    w("")
    w("## 5. Carry-forward status")
    w("")
    w("| Item | Status | Destination | Source records |")
    w("|---|---|---|---:|")
    for r in e["carry_forward"]:
        w(f"| {r['item']} | {r['status']} | {r['destination']} | {len(r['source_records'])} |")
    w("")
    w("## 6. Eligibility groups")
    w("")
    w(e["notes"]["eligibility"])
    w("")
    w("| Group | Title | Features | STEP 1.7 statuses | Audit | Open questions | Decision |")
    w("|---|---|---:|---|---:|---:|---|")
    for g in el["groups"]:
        d = g["owner_decision"]
        decision = f"{d['state']} ({d['reference']})" if d else "OWNER DECISION REQUIRED"
        w(f"| {g['group']} | {g['title']} | {len(g['features'])} | {'; '.join(g['step17_assessments']) or '—'} | "
          f"{len(g['audit_record_features'])} | {len(g['open_questions'])} | {decision} |")
    w("")
    for g in el["groups"]:
        if g["refinement"]:
            r = g["refinement"]
            w(f"- {g['group']} is a refinement of {r['refined_from']} at {r['reference']}: {r['rule']}.")
    w("")
    w("Audit basis of the ELIGIBLE_WITH_AUDIT groups:")
    w("")
    for g in el["groups"]:
        if (g["owner_decision"] or {}).get("state") == "ELIGIBLE_WITH_AUDIT":
            w(f"- {g['group']}: {g['audit_basis']}.")
    w("")
    w("Predictors per state: " + " · ".join(f"{k} {el['tally'][k]}" for k in el["states"])
      + f". Eligibility problems: {len(el['problems'])}.")
    w("")
    w("## 7. Scans and governance")
    w("")
    g = e["governance"]
    w(f"Scope-scan findings: {len(e['scope_scan'])}. Access-scan violations: {len(e['access_scan']['violations'])}. "
      f"Governance counts: DEC {g['dec']} · DEC-049+ {g['dec_049_plus']} · `[CHƯA CHỐT]` {g['chua_chot']}.")
    w("")
    w(f"- {e['notes']['scan_limit']}")
    w("")
    w("## 8. Reproduction")
    w("")
    w("```")
    w(".venv/bin/python scripts/audit_features.py build")
    w(".venv/bin/python scripts/audit_features.py validate")
    w(".venv/bin/python scripts/audit_features.py determinism")
    w(".venv/bin/python scripts/audit_features.py regression")
    w("```")
    w("")
    pv = e["provenance"]
    w(f"Python {pv['python']} · pandas {pv['pandas']} · pyarrow {pv['pyarrow']} · numpy {pv['numpy']}.")
    w("")
    return "\n".join(lines)


def eligible_sources(doc: dict, part: dict) -> list:
    # Source features the Owner marked usable at CP2, in draft-contract order.
    usable = {n for g in part["eligibility"]["groups"] if g["owner_decision"]["state"] in USABLE_STATES
              for n in g["features"]}
    return [e["name"] for e in doc["entries"] if e["kind"] == "predictor" and e["name"] in usable]


def ineligible_sources(part: dict) -> list:
    return sorted(n for g in part["eligibility"]["groups"] if g["owner_decision"]["state"] == "INELIGIBLE"
                  for n in g["features"])


def development_folds(ids) -> tuple:
    # The fold of every feature-table row, taken from the stored split; the rows must be the Development members.
    dev = splits.load_development(PROJECT_ROOT)
    by_id = pd.Series(dev["fold"].to_numpy(), index=dev[ID].to_numpy())
    problems = []
    if len(ids) != len(by_id) or set(ids.tolist()) != set(by_id.index.tolist()):
        problems.append("rows differ from the Development membership")
    if not bool(np.all(np.diff(ids) > 0)):
        problems.append(f"{ID} is not strictly ascending")
    folds = by_id.reindex(ids).to_numpy() if not problems else np.empty(0, dtype=np.int64)
    return np.asarray(folds, dtype=np.int64), problems


def baseline_inputs(doc: dict, part: dict) -> tuple:
    features = eligible_sources(doc, part)
    dtypes = {e["name"]: e["dtype"] for e in doc["entries"]}
    strings = [n for n in features if dtypes[n] == "string"]
    numeric = [n for n in features if dtypes[n] != "string"]
    table = pq.read_table(PROJECT_ROOT / FEATURE_TABLE_REL, columns=[ID, LABEL, *features])
    ids = table.column(ID).to_numpy()
    labels = table.column(LABEL).to_numpy()
    folds, problems = development_folds(ids)
    if problems:
        stop("Development boundary", problems)
    return table.select(features).to_pandas(), labels, folds, ids, numeric, strings


def fold_train_categories(frame: pd.DataFrame, folds, strings: list) -> list:
    # Categories each fold-train actually holds, recomputed independently of the encoder.
    out = []
    for k in range(lb.B4["folds"]):
        rows = frame.loc[folds != k, strings]
        out.append({s: sorted({str(v) for v in rows[s] if not pd.isna(v)})
                    + ([lb.MISSING_CATEGORY] if bool(rows[s].isna().any()) else []) for s in strings})
    return out


def source_level_problems(e: dict, doc: dict, part: dict) -> list:
    features = eligible_sources(doc, part)
    strings = set(e["features"]["string"])
    problems = []
    if e["features"]["sources"] != features or len(features) != EXPECTED_SOURCE_FEATURES:
        problems.append("source features differ from the eligible set")
    tally_now = eligibility_tally(part["eligibility"]["groups"], ELIGIBILITY_DECISIONS)
    if [tally_now[s] for s in USABLE_STATES] != [e["features"]["eligible"], e["features"]["with_audit"]]:
        problems.append("source feature counts differ from the CP2 tally")
    if set(e["features"]["excluded_ineligible"]) & set(features) or e["features"]["excluded_ineligible"] != \
            ineligible_sources(part):
        problems.append("an INELIGIBLE feature is used or the excluded list differs")
    for f in e["features"]["folds"]:
        if f["encoded"] != lb.encoded_columns(e["features"]["string"], [f["categories"][s] for s in
                                                                        e["features"]["string"]]):
            problems.append(f"fold {f['fold']}: encoded columns are not the deterministic mapping of the categories")
        if any(source not in strings for _, source in f["encoded"]):
            problems.append(f"fold {f['fold']}: an encoded column has no eligible string source")
    return problems


def eligibility_input_problems(e: dict, root: Path) -> list:
    # The threshold part names the quality part that holds the eligibility; it must be the current one.
    recorded = e.get("inputs", {}).get("eligibility", {})
    if recorded.get("path") != PART_REL.as_posix() or recorded.get("sha256") != sha256_of(root / PART_REL):
        return ["the eligibility input differs from the current quality part"]
    return []


def threshold_exposure_problems(e: dict) -> list:
    problems = []

    def walk(node, path):
        if isinstance(node, dict):
            for k, v in node.items():
                if k in FORBIDDEN_KEYS:
                    problems.append(f"evidence holds {k}")
                walk(v, f"{path}.{k}")
        elif isinstance(node, list):
            if sum(1 for v in node if isinstance(v, (int, float)) and not isinstance(v, bool)) > lb.B4["folds"]:
                problems.append(f"numeric list at {path}")
            for i, v in enumerate(node):
                walk(v, f"{path}[{i}]")

    walk(e, "threshold")
    if any(isinstance(v, list) for v in e["oof"].values() if not isinstance(v, str)):
        problems.append("the OOF block holds values")
    return problems


def baseline_scan_problems(rel: str, source: str) -> list:
    problems = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            modules = [a.name for a in node.names] if isinstance(node, ast.Import) else [node.module or ""]
            names = [] if isinstance(node, ast.Import) else [a.name for a in node.names]
            for m in modules + names:
                if m.split(".")[0] in BASELINE_FORBIDDEN or m in BASELINE_FORBIDDEN or m.startswith(
                        "sklearn.model_selection"):
                    problems.append(f"{rel}:{node.lineno} import {m}")
        elif isinstance(node, ast.keyword) and node.arg in BASELINE_FORBIDDEN:
            problems.append(f"{rel} keyword {node.arg}")
        elif isinstance(node, (ast.Name, ast.Attribute)):
            name = node.id if isinstance(node, ast.Name) else node.attr
            if name in BASELINE_FORBIDDEN:
                problems.append(f"{rel}:{node.lineno} reference {name}")
    return problems


def baseline_scan() -> list:
    return [p for rel in BASELINE_SOURCES
            for p in baseline_scan_problems(rel, (PROJECT_ROOT / rel).read_text(encoding="utf-8"))]


def environment_block() -> dict:
    return {"python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__,
            "scikit-learn": importlib.metadata.version("scikit-learn"),
            "lightgbm": importlib.metadata.version("lightgbm"), "os": platform.platform(),
            "architecture": platform.machine()}


def threshold_record(mean: float) -> dict:
    return {**copy.deepcopy(THRESHOLD_DECISION), "baseline_observation": {
        "mean_5fold_development_roc_auc": mean,
        "activated": mean >= THRESHOLD_DECISION["value"],
        "note": "an observation of the diagnostic baseline; a trigger not activated does not establish that leakage "
                "is absent",
    }}


def threshold_problems(t: dict) -> list:
    record = t.get("threshold")
    if not isinstance(record, dict):
        return ["no threshold decision recorded"]
    problems = []
    if record != threshold_record(t["metrics"]["mean"]):
        problems.append("the recorded threshold differs from the CP4 decision")
    if record.get("rule") != f"mean_5fold_development_roc_auc {record.get('operator')} {record.get('value'):.2f}":
        problems.append("the rule text differs from its operator and value")
    if not record.get("reference") or len(record.get("semantics", [])) != len(THRESHOLD_DECISION["semantics"]):
        problems.append("the reference or the trigger semantics are missing")
    if not re.fullmatch(r"DEC-\d{3}", str(record.get("dec"))):
        problems.append("the reserved DEC number is missing")
    return problems


def same_person_destination(e14: dict) -> str:
    return next(c["destination"] for c in e14["carry_forward"] if c["item"] == "CF-SAME-PERSON")


def frozen_contract(threshold: dict) -> dict:
    # The STEP 2.7 entries unchanged, with a header carrying eligibility, the F-04 corrections and a mirror of the
    # threshold rule; the threshold evidence stays the single source of the rule. No governance count is held here.
    draft = draft_document()
    e14 = ev.read_json(PROJECT_ROOT / FEATURE_EVIDENCE_REL)
    part = ev.read_json(PROJECT_ROOT / PART_REL)
    header = copy.deepcopy(draft["header"])
    header["policies"]["categories"] = F04_CATEGORIES
    groups = [{"group": g["group"], "title": g["title"], "state": g["owner_decision"]["state"],
               "reference": g["owner_decision"]["reference"], "refinement": g["refinement"],
               "audit_basis": g["audit_basis"], "features": g["features"]} for g in part["eligibility"]["groups"]]
    header["draft"] = {"path": DRAFT_CONTRACT_REL.as_posix(), "sha256": e14["contract"]["sha256"],
                       "step": draft["step"], "status": draft["status"]}
    header["eligibility"] = {"states": list(STATES), "tally": part["eligibility"]["tally"], "groups": groups}
    header["corrections"] = [
        {"finding": "F-04", "item": "policies.categories", "draft": draft["header"]["policies"]["categories"],
         "frozen": F04_CATEGORIES},
        {"finding": "F-04", "item": "CF-SAME-PERSON destination", "evidence_14": same_person_destination(e14),
         "frozen": SAME_PERSON_DESTINATION},
    ]
    header["threshold"] = {"rule": threshold["rule"], "reference": threshold["reference"], "dec": threshold["dec"],
                           "authority": f"{THRESHOLD_REL.as_posix()}, key threshold"}
    return {"step": STEP, "status": FROZEN_STATUS, "fields": list(draft["fields"]), "header": header,
            "entries": copy.deepcopy(draft["entries"])}


def frozen_contract_problems(root: Path, t: dict) -> list:
    path = root / FROZEN_CONTRACT_REL
    if not path.exists():
        return ["the frozen contract does not exist"]
    doc, draft = ev.read_json(path), draft_document()
    problems = []
    if doc.get("fields") != draft["fields"] or doc.get("entries") != draft["entries"]:
        problems.append("the fourteen-field entries differ from the draft")
    header = doc.get("header", {})
    if header.get("draft", {}).get("sha256") != sha256_of(PROJECT_ROOT / DRAFT_CONTRACT_REL):
        problems.append("the header provenance differs from the draft SHA-256")
    if header.get("eligibility", {}).get("tally") != EXPECTED_ELIGIBILITY or any(
            ELIGIBILITY_DECISIONS.get(g["group"]) != (g["state"], g["reference"])
            for g in header.get("eligibility", {}).get("groups", [])):
        problems.append("the header eligibility differs from the CP2 decisions")
    if header.get("policies", {}).get("categories") != F04_CATEGORIES or SAME_PERSON_DESTINATION not in [
            c.get("frozen") for c in header.get("corrections", [])]:
        problems.append("the F-04 corrections are missing")
    mirror, record = header.get("threshold", {}), t.get("threshold", {})
    if [mirror.get(k) for k in ("rule", "reference", "dec")] != [record.get(k) for k in ("rule", "reference", "dec")]:
        problems.append("the threshold mirror differs from the threshold evidence")
    if "governance" in doc or doc != frozen_contract(record):
        problems.append("the frozen contract differs from its rendering")
    if ev.read_json(root / PACKAGE_REL)["frozen_contract"].get("sha256") != sha256_of(path):
        problems.append("the frozen contract SHA-256 is not pinned in the package index")
    return problems


def masked_sha256(text: str):
    # The one line the reconciliation may change is replaced by a fixed marker before hashing.
    if len(GOVERNANCE_LINE.findall(text)) != 1:
        return None
    return ev.sha256_bytes(GOVERNANCE_LINE.sub("EXPECTED_GOVERNANCE = <masked>", text).encode("utf-8"))


def code_fingerprints() -> dict:
    out = {rel: {"sha256": sha256_of(PROJECT_ROOT / rel)} for rel in CODE_FILES}
    out[CODE_FILES[0]]["masked_sha256"] = masked_sha256((PROJECT_ROOT / CODE_FILES[0]).read_text(encoding="utf-8"))
    return out


def dec_problems(text: str, reconciled: bool) -> list:
    dec = THRESHOLD_DECISION["dec"]
    numbers = [int(n) for n in re.findall(r"^## DEC-(\d{3}) ", text, re.M)]
    if not reconciled:
        return [] if int(dec[4:]) not in numbers and int(dec[4:]) == max(numbers, default=0) + 1 else [
            f"{dec} is not the next free DEC number"]
    entries = [block for block in re.split(r"^## ", text, flags=re.M) if block.startswith(f"{dec} ")]
    if len(entries) != 1:
        return [f"{dec} found {len(entries)} times"]
    value = f"{THRESHOLD_DECISION['value']:.2f}"
    problems = [f"{dec} does not cite {x}" for x in (THRESHOLD_DECISION["reference"], THRESHOLD_REL.as_posix())
                if x not in entries[0]]
    problems += [f"{dec} copies the threshold: {x}" for x in (THRESHOLD_DECISION["rule"], value,
                                                               ",".join(value.split(".")),
                                                               THRESHOLD_DECISION["operator"],
                                                               "≥") if x in entries[0]]
    return problems


def reconciliation_problems(t: dict) -> tuple:
    """G26: (status, problems), with status PASS, FAIL or PENDING.

    While the counts equal those R1 ran under, the code must match R1 byte for byte and the reserved DEC number must
    be the next free one. After the reconciliation the governance line may differ, so the audit script is compared on
    its masked hash, the line itself on the live counts, and the reserved DEC must exist; until R4 is recorded the gate
    is pending.
    """
    r1 = t.get("r1") or {}
    code = r1.get("code")
    if not code:
        return "FAIL", ["R1 with code fingerprints is not recorded"]
    snapshot = tuple(r1["governance"])
    now = code_fingerprints()
    text = (PROJECT_ROOT / DECISIONS_REL).read_text(encoding="utf-8")
    problems = [] if tuple(r1["tally"]) == EXPECTED_TALLIES.get(snapshot) else [f"R1 tally {tuple(r1['tally'])}"]
    if EXPECTED_GOVERNANCE == snapshot:
        problems += [f"{rel} differs from its R1 fingerprint" for rel in CODE_FILES
                     if now[rel]["sha256"] != code[rel]["sha256"]]
        problems += dec_problems(text, reconciled=False)
        return ("FAIL" if problems else "PASS"), problems
    if not t.get("r4"):
        return "PENDING", ["R4 is not recorded"]
    problems += [f"{rel} differs from its R1 fingerprint" for rel in CODE_FILES[1:]
                 if now[rel]["sha256"] != code[rel]["sha256"]]
    masked = now[CODE_FILES[0]]["masked_sha256"]
    if masked is None or masked != code[CODE_FILES[0]]["masked_sha256"]:
        problems.append(f"{CODE_FILES[0]} differs from R1 beyond the governance line")
    if governance_counts() != EXPECTED_GOVERNANCE or tuple(t["r4"]["governance"]) != EXPECTED_GOVERNANCE:
        problems.append("the governance line differs from the live counts or from R4")
    if tuple(t["r4"]["tally"]) != EXPECTED_TALLIES.get(EXPECTED_GOVERNANCE):
        problems.append(f"R4 tally {tuple(t['r4']['tally'])}")
    problems += dec_problems(text, reconciled=True)
    return ("FAIL" if problems else "PASS"), problems


def build_threshold_part(out_root: Path) -> dict:
    started = time.perf_counter()
    problems = pin_problems() + preread_problems()
    e14 = ev.read_json(PROJECT_ROOT / FEATURE_EVIDENCE_REL)
    problems += input_problems(e14)
    part = ev.read_json(PROJECT_ROOT / PART_REL)
    if part["verdict"] != VERDICT_PASS or part["eligibility"]["status"] != "RECORDED":
        problems.append("the quality-leakage part is not PASS with recorded eligibility")
    if problems:
        stop("preconditions of the baseline", problems)
    doc = draft_document()
    frame, labels, folds, ids, numeric, strings = baseline_inputs(doc, part)
    result = lb.run_baseline(frame, labels, folds, numeric, strings, lb.B4)
    del frame
    expected = lb.expected_resolved()
    seal = ev.read_json(PROJECT_ROOT / splits.SEAL_EVIDENCE_REL)
    previous = ev.read_json(PROJECT_ROOT / THRESHOLD_REL) if (PROJECT_ROOT / THRESHOLD_REL).exists() else {}
    tally_now = eligibility_tally(part["eligibility"]["groups"], ELIGIBILITY_DECISIONS)
    access = splits.access_scan(PROJECT_ROOT)
    dec, dec_new, open_items = governance_counts()
    metrics = result["metrics"]
    e = {
        "step": STEP,
        "part": "threshold",
        "title": "fixed diagnostic baseline for the leakage-warning threshold",
        "b4": {**lb.B4, "statement": lb.STATEMENT},
        "resolved_configuration": {"expected": expected,
                                   "folds_equal": [f["resolved"] == expected for f in result["folds"]]},
        "preprocessing": {
            "numeric": f"{len(numeric)} source features passed through: no imputation, scaling or clipping; "
                       "365243 untreated",
            "string": f"{len(strings)} source features: one-hot encoder fitted inside each fold-train",
            "missing": "normalized to NaN; its own category when present in fold-train",
            "unknown": "handle_unknown=ignore: every one-hot column of the feature is 0",
            "native_categorical": "not used",
        },
        "inputs": {
            "feature_table": {"path": FEATURE_TABLE_REL.as_posix(), "sha256": e14["development"]["sha256"],
                              "provenance": ev.REUSED, "source": FEATURE_EVIDENCE_REL.as_posix()},
            "draft_contract": {"path": DRAFT_CONTRACT_REL.as_posix(), "sha256": e14["contract"]["sha256"],
                               "provenance": ev.REUSED, "source": FEATURE_EVIDENCE_REL.as_posix()},
            "eligibility": {"path": PART_REL.as_posix(), "sha256": sha256_of(PROJECT_ROOT / PART_REL)},
            "splits": {"path": seal["artifacts"]["splits"]["path"], "sha256": seal["artifacts"]["splits"]["sha256"],
                       "provenance": ev.REUSED, "source": splits.SEAL_EVIDENCE_REL.as_posix()},
        },
        "features": {
            "sources": eligible_sources(doc, part),
            "sources_sha256": ev.sha256_bytes("\n".join(eligible_sources(doc, part)).encode("utf-8")),
            "eligible": tally_now["ELIGIBLE"], "with_audit": tally_now["ELIGIBLE_WITH_AUDIT"],
            "numeric": numeric, "string": strings, "excluded_ineligible": ineligible_sources(part),
            "folds": [{"fold": f["fold"], "categories": f["categories"], "encoded": f["encoded"],
                       "encoded_sha256": ev.sha256_bytes(ev.canonical_json(f["encoded"]).encode("utf-8"))}
                      for f in result["folds"]],
        },
        "oof": {
            "sha256": lb.sha256_le(result["oof"], "<f8"),
            "ids_sha256": lb.sha256_le(ids, "<i8"),
            "folds_sha256": lb.sha256_le(folds, "<i8"),
            "splits_sha256": seal["artifacts"]["splits"]["sha256"],
            "fold_order": "0, 1, 2, 3, 4",
            "specification": OOF_SPECIFICATION,
        },
        "metrics": {
            "fold_auc": metrics["fold_auc"], "mean": metrics["mean"], "std": metrics["std"],
            "pooled": metrics["pooled"], "formulas": METRIC_FORMULAS,
        },
        "boundaries": dict(BASELINE_BOUNDARIES),
        "threshold": threshold_record(metrics["mean"]),
        "environment": environment_block(),
        "access_scan": access["violations"],
        "baseline_scan": baseline_scan(),
        "governance": {"dec": dec, "dec_049_plus": dec_new, "chua_chot": open_items, "provenance": ev.NEW},
        "step18_checkpoint": previous.get("step18_checkpoint"),
        "r1": previous.get("r1"),
    }
    if out_root == PROJECT_ROOT:
        e["resources"] = {"wall_seconds": round(time.perf_counter() - started, 1),
                          "peak_rss_gb": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2 ** 30, 2),
                          "note": "measured by the main-tree build; copied by the determinism builds"}
    else:
        e["resources"] = previous.get("resources")
    ok = (all(e["resolved_configuration"]["folds_equal"]) and not access["violations"] and not e["baseline_scan"]
          and len(e["features"]["sources"]) == EXPECTED_SOURCE_FEATURES
          and (dec, dec_new, open_items) == EXPECTED_GOVERNANCE)
    e["verdict"] = VERDICT_PASS if ok else VERDICT_STOP
    return e


def render_threshold(e: dict, state: str = "PARTIAL") -> str:
    lines = []
    w = lines.append
    m, b4 = e["metrics"], e["b4"]
    w("# Fixed diagnostic baseline for the leakage-warning threshold")
    w("")
    w(f"**Verdict: {e['verdict']}** · package state {state} · leakage-warning trigger "
      f"`{e['threshold']['rule']}` (`{e['threshold']['reference']}`)")
    w("")
    w(b4["statement"])
    w("")
    w(f"{e['boundaries']['comparison']} {e['boundaries']['scope']}")
    w("")
    w("## 1. B4 configuration")
    w("")
    w(f"Reference `{b4['reference']}` · seed {b4['seed']} · {b4['folds']} existing folds · early stopping "
      f"{b4['early_stopping']} · class-imbalance handling {b4['class_imbalance']}.")
    w("")
    w("| Parameter | Value | Resolved in the booster |")
    w("|---|---|---|")
    resolved = e["resolved_configuration"]["expected"]
    for k in sorted(b4["model"]):
        name = lb.RESOLVED_NAMES.get(k)
        w(f"| `{k}` | `{b4['model'][k]}` | {f'`{name}: {resolved[name]}`' if name else 'checked on the model'} |")
    w("")
    w(f"Resolved parameters equal B4 in every fold: {all(e['resolved_configuration']['folds_equal'])}.")
    w("")
    w("## 2. Preprocessing")
    w("")
    for k in sorted(e["preprocessing"]):
        w(f"- {k}: {e['preprocessing'][k]}.")
    w("")
    w("## 3. Source features")
    w("")
    f = e["features"]
    w(f"{len(f['sources'])} source features (ELIGIBLE {f['eligible']} · ELIGIBLE_WITH_AUDIT {f['with_audit']}); "
      f"numeric {len(f['numeric'])}, string {len(f['string'])}. Excluded INELIGIBLE: "
      + ", ".join(f"`{n}`" for n in f["excluded_ineligible"]) + ".")
    w("")
    w("| Fold | One-hot columns | Mapping SHA-256 |")
    w("|---:|---:|---|")
    for fold in f["folds"]:
        w(f"| {fold['fold']} | {len(fold['encoded'])} | `{fold['encoded_sha256'][:16]}…` |")
    w("")
    w("## 4. ROC-AUC (Development, out of fold)")
    w("")
    w("| Fold | AUC |")
    w("|---:|---:|")
    for k, value in enumerate(m["fold_auc"]):
        w(f"| {k} | {value:.6f} |")
    w("")
    w(f"Mean {m['mean']:.6f} · standard deviation (ddof=1) {m['std']:.6f} · pooled OOF {m['pooled']:.6f}.")
    w("")
    for k in sorted(m["formulas"]):
        w(f"- {k}: `{m['formulas'][k]}`")
    w("")
    w("## 5. OOF identity")
    w("")
    o = e["oof"]
    w(f"- OOF SHA-256 `{o['sha256']}`; ids `{o['ids_sha256']}`; folds `{o['folds_sha256']}`; splits "
      f"`{o['splits_sha256']}`; fold order {o['fold_order']}.")
    w(f"- {o['specification']}")
    w("")
    w("## 6. Boundaries")
    w("")
    for k in sorted(e["boundaries"]):
        w(f"- {k}: {e['boundaries'][k]}")
    w("")
    t = e["threshold"]
    w("## 7. Leakage-warning trigger (CP4)")
    w("")
    w(f"Rule `{t['rule']}`: {t['statistic']}, {t['kind']}. Owner reference `{t['reference']}`, decided {t['decided']}; "
      f"DEC number `{t.get('dec')}`.")
    w("")
    for line in t["semantics"]:
        w(f"- {line}")
    w("")
    b = t["baseline_observation"]
    w(f"Diagnostic baseline: mean {b['mean_5fold_development_roc_auc']:.6f}, trigger activated {b['activated']} "
      f"({b['note']}).")
    w("")
    w("Superseded proposals, kept unchanged in their source:")
    w("")
    for item in t["supersedes"]:
        w(f"- {item['proposal']} — {item['source']}.")
    w("")
    r = e["resources"] or {}
    w(f"Resources: wall {r.get('wall_seconds')} s · peak RSS {r.get('peak_rss_gb')} GB ({r.get('note')}).")
    w("")
    env = e["environment"]
    w("Environment: " + " · ".join(f"{k} {env[k]}" for k in sorted(env)) + ".")
    w("")
    c = e["step18_checkpoint"]
    w(f"STEP 1.8 checkpoint recorded: {c is not None}"
      + (f" (implementation regressions {c['implementation_regressions']}; governance {tuple(c['governance'])}; "
         f"{len(c['state']['files'])} dependency files)." if c else "."))
    w("")
    for key in ("r1", "r4"):
        if e.get(key):
            w(f"{key.upper()} recorded: tally {tuple(e[key]['tally'])} at governance {tuple(e[key]['governance'])}.")
            w("")
    return "\n".join(lines)


def files_under(folder: Path) -> set:
    return {p.relative_to(folder).as_posix() for p in folder.rglob("*") if p.is_file() and p.name != ".gitkeep"}


def write_scope_problems() -> list:
    problems = []
    processed = files_under(PROJECT_ROOT / "data/processed")
    blocks = ("application", "bureau", "bureau_balance", "previous", "installments", "pos", "card")
    if processed != {*(f"blocks/{b}.parquet" for b in blocks), "fairness_code_gender.parquet", FEATURE_TABLE_REL.name}:
        problems.append(f"data/processed holds {sorted(processed)}")
    if files_under(PROJECT_ROOT / DRAFT_CONTRACT_REL.parent) != {splits.artifact_paths()[0].name,
                                                                 DRAFT_CONTRACT_REL.name}:
        problems.append("artifacts holds unexpected files")
    if (PROJECT_ROOT / PACKAGE_DIR).exists() and not (
            PACKAGE_FILES <= files_under(PROJECT_ROOT / PACKAGE_DIR) <= PACKAGE_FILES | {THRESHOLD_FILE, FROZEN_FILE}):
        problems.append(f"evidence package holds {sorted(files_under(PROJECT_ROOT / PACKAGE_DIR))}")
    status = subprocess.run(["git", "status", "--porcelain=v1", "--untracked-files=all"], cwd=PROJECT_ROOT,
                            capture_output=True, text=True, check=True).stdout.splitlines()
    problems += [f"unexpected change: {line}" for line in status if line[3:] not in ALLOWED_STATUS]
    return problems


def package_problems(root: Path) -> list:
    package = ev.read_json(root / PACKAGE_REL)
    problems = []
    contract = root / FROZEN_CONTRACT_REL
    recorded = package["frozen_contract"]["created"]
    if not recorded and (package["state"] != "PARTIAL" or contract.exists()):
        problems.append("a PARTIAL package must have no frozen contract")
    if recorded and (not contract.exists() or sha256_of(contract) != package["frozen_contract"].get("sha256")):
        problems.append("frozen contract: SHA-256 differs from the package index")
    if package["state"] not in PACKAGE_STATES:
        problems.append(f"unknown package state {package['state']}")
    if package["state"] == "FINAL" and recorded:
        t = ev.read_json(root / THRESHOLD_REL)
        if not t.get("r4") or EXPECTED_GOVERNANCE == tuple((t.get("r1") or {}).get("governance", ())):
            problems.append("a FINAL package needs R4 and reconciled governance counts")
    for p in package["parts"]:
        if sha256_of(root / p["path"]) != p["sha256"]:
            problems.append(f"{p['part']}: SHA-256 differs from the package index")
    return problems


def validate(root: Path) -> int:
    e = ev.read_json(root / PART_REL)
    t = ev.read_json(root / THRESHOLD_REL) if (root / THRESHOLD_REL).exists() else None
    results = []

    def gate(code, title, ok, detail="", pending=False):
        results.append(None if pending else bool(ok))
        status = "PENDING" if pending else "PASS" if ok else "FAIL"
        print(f"  {status:<6}{code} {title}" + (f"   [{detail}]" if detail and status != "PASS" else ""))

    now = verify_raw_data()
    pre = preread_problems()
    raw_now = {f"data/raw/{n}": sha256_of(DATA_RAW / n) for n in RAW_FILE_SPECS}
    recorded_raw = {r["file"]: r["sha256"] for r in e["provenance"]["raw_files"]}
    gate("G1", "preconditions: raw integrity, evidence 02-14 and the PHASE 1 manifest pinned, evidence 08-14 PASS, "
               "membership and unlock log as sealed, governance as expected",
         not now and not e["raw_integrity"]["before"] and not e["raw_integrity"]["after"] and raw_now == recorded_raw
         and not pin_problems() and not pre, str(pin_problems() + pre))
    e14 = ev.read_json(PROJECT_ROOT / FEATURE_EVIDENCE_REL)
    gate("G2", "feature table and draft contract equal evidence 14", not input_problems(e14),
         str(input_problems(e14)))
    rebuilt = build_part()
    dq = rebuilt["data_quality"]["problems"]
    gate("G3", "one row per Development member; key unique, non-null and equal to the membership", not dq["key"],
         str(dq["key"]))
    gate("G4", "TARGET is the only label, takes only 0 and 1 and is never missing", not dq["target"], str(dq["target"]))
    gate("G5", "dtypes and column order equal the draft contract", not dq["schema"], str(dq["schema"][:5]))
    gate("G6", "structural invariants: NOT_APPLICABLE never missing, counts never negative, presence flags in {0, 1}",
         not dq["structural"], str(dq["structural"][:5]))
    predictors = [x["name"] for x in e14["contract"]["document"]["entries"] if x["kind"] == "predictor"]
    gate("G7", "data-quality observations complete for every predictor",
         sorted(rebuilt["data_quality"]["observations"]["columns"]) == sorted(predictors)
         and rebuilt["data_quality"]["observations"] == e["data_quality"]["observations"])
    exposure = exposure_problems(e) + (threshold_exposure_problems(t) if t else [])
    gate("G8", "information exposure: observations hold no number; no forbidden count key; no row-level value",
         not exposure, str(exposure[:5]))
    lk = rebuilt["leakage"]
    gate("G9", f"STEP 1.7 statuses verbatim, {EXPECTED_ASSESSMENTS}/{EXPECTED_ASSESSMENTS}, never merged",
         not lk["status_problems"] and len(lk["assessments"]) == EXPECTED_ASSESSMENTS
         and lk["assessments"] == e["leakage"]["assessments"], str(lk["status_problems"][:5]))
    gate("G10", "every feature with a SIGNAL_NOT_EXCLUDED source has an audit record; "
                f"{EXPECTED_AUDIT_RECORDS} records",
         not lk["audit_problems"], str(lk["audit_problems"][:5]))
    cf = carry_forward_problems(e["carry_forward"])
    gate("G11", "every tracked carry-forward has a status and a destination",
         not cf and rebuilt["carry_forward"] == e["carry_forward"], str(cf))
    el = rebuilt["eligibility"]
    gate("G12", "every predictor in one group; every group decided with a valid state and reference; tally "
                + " · ".join(f"{k} {v}" for k, v in EXPECTED_ELIGIBILITY.items()),
         not el["problems"] and el["tally"] == EXPECTED_ELIGIBILITY and el == e["eligibility"],
         str(el["problems"] or el["tally"]))
    access = splits.access_scan(PROJECT_ROOT)
    scope = scope_scan()
    fitting = baseline_scan()
    gate("G13", "scans: no fit, transform or metric outside the baseline module; no tuning, early stopping, other "
                "model, importance or SHAP in it; no label in the eligibility code; no Holdout access",
         not scope and not fitting and not access["violations"] and scope == e["scope_scan"]
         and (t is None or (t["baseline_scan"] == [] and t["access_scan"] == [])),
         str((scope + fitting + access["violations"])[:5]))
    state = package_state(root)
    gate("G14", "reports equal the rendering of the stored evidence",
         (root / REPORT_REL).read_text(encoding="utf-8") == render(ev.read_json(root / PART_REL), state)
         and (t is None or (root / THRESHOLD_REPORT_REL).read_text(encoding="utf-8")
              == render_threshold(ev.read_json(root / THRESHOLD_REL), state)))
    scope_problems = write_scope_problems() + package_problems(root)
    gate("G15", "writes only in the allowed paths; package state consistent with its frozen contract",
         not scope_problems and ev.read_json(root / PACKAGE_REL) == package_index(root), str(scope_problems[:5]))
    counts = governance_counts()
    g = e["governance"]
    gate("G16", f"governance counts DEC {EXPECTED_GOVERNANCE[0]} · DEC-049+ {EXPECTED_GOVERNANCE[1]} · "
                f"[CHƯA CHỐT] {EXPECTED_GOVERNANCE[2]}",
         counts == EXPECTED_GOVERNANCE == (g["dec"], g["dec_049_plus"], g["chua_chot"]), str(counts))
    if t is not None:
        validate_threshold(t, gate, root)
    gate("—", f"verdict recorded as {VERDICT_PASS}", e["verdict"] == VERDICT_PASS and (t is None or t["verdict"]
                                                                                      == VERDICT_PASS), e["verdict"])
    fails, pending = results.count(False), results.count(None)
    print(f"\nPASS {results.count(True)} · FAIL {fails}" + (f" · PENDING {pending}" if pending else "")
          + " (G17 determinism, G18 pytest and G19 regression run separately)")
    return 1 if fails else 2 if pending else 0


def validate_threshold(t: dict, gate, root: Path = PROJECT_ROOT) -> None:
    doc = draft_document()
    part = ev.read_json(PROJECT_ROOT / PART_REL)
    gate("G20", "B4 gate: configuration, statement and resolved booster parameters equal B4 in every fold",
         t["b4"] == {**lb.B4, "statement": lb.STATEMENT} and t["resolved_configuration"]["expected"]
         == lb.expected_resolved() and t["resolved_configuration"]["folds_equal"] == [True] * lb.B4["folds"])
    ids = pq.read_table(PROJECT_ROOT / FEATURE_TABLE_REL, columns=[ID]).column(ID).to_numpy()
    folds, problems = development_folds(ids)
    seal = ev.read_json(PROJECT_ROOT / splits.SEAL_EVIDENCE_REL)
    gate("G21", "Development only: rows equal the Development membership in order; folds equal splits.json; "
                "unlock log initial",
         not problems and not preread_problems() and lb.sha256_le(ids, "<i8") == t["oof"]["ids_sha256"]
         and lb.sha256_le(folds, "<i8") == t["oof"]["folds_sha256"]
         and t["inputs"]["splits"]["sha256"] == seal["artifacts"]["splits"]["sha256"], str(problems))
    strings = t["features"]["string"]
    frame = pq.read_table(PROJECT_ROOT / FEATURE_TABLE_REL, columns=strings).to_pandas()
    recomputed = fold_train_categories(frame, folds, strings)
    gate("G22", "preprocessing fitted inside fold-train only: the encoder categories of each fold equal the "
                "fold-train values",
         len(t["features"]["folds"]) == lb.B4["folds"]
         and all(f["categories"] == r for f, r in zip(t["features"]["folds"], recomputed)))
    found = source_level_problems(t, doc, part) + eligibility_input_problems(t, root)
    gate("G23", f"source-level eligibility: {EXPECTED_SOURCE_FEATURES} eligible source features; every one-hot "
                "column maps to one eligible string feature; no INELIGIBLE source; the eligibility input is the "
                "current quality part", not found, str(found[:5]))
    found = threshold_problems(t)
    gate("G24", f"threshold decision recorded with its Owner reference: {THRESHOLD_DECISION['rule']} "
                f"({THRESHOLD_DECISION['reference']}), an investigation trigger only; DEC number "
                f"{THRESHOLD_DECISION['dec']}", not found, str(found))
    found = frozen_contract_problems(root, t)
    gate("G25", "frozen contract: fourteen-field entries equal the draft; header provenance, eligibility, F-04 "
                "corrections and threshold mirror; SHA-256 pinned in the package index", not found, str(found[:5]))
    status, found = reconciliation_problems(t)
    gate("G26", f"reconciliation records: R1 code fingerprints, {THRESHOLD_DECISION['dec']} and, after the "
                "reconciliation, R4", status == "PASS", str(found[:5]), pending=status == "PENDING")


def determinism() -> int:
    ok = True
    with tempfile.TemporaryDirectory() as tmp:
        roots = []
        for seed in ("0", "1"):
            root = Path(tmp) / f"build-{seed}"
            env = {**os.environ, "PYTHONHASHSEED": seed, "PYTHONDONTWRITEBYTECODE": "1"}
            done = subprocess.run([sys.executable, __file__, "build", "--out-root", str(root)], env=env, check=False)
            ok &= done.returncode == 0
            roots.append(root)
        for rel in (PART_REL, PACKAGE_REL, REPORT_REL, THRESHOLD_REL, THRESHOLD_REPORT_REL, FROZEN_CONTRACT_REL):
            a, b, main = roots[0] / rel, roots[1] / rel, PROJECT_ROOT / rel
            same = a.exists() and b.exists() and main.exists() and ev.same_bytes(a, b) and ev.same_bytes(a, main)
            ok &= same
            print(f"  {'PASS' if same else 'FAIL':<6}E {rel.as_posix()}")
    print(f"\nG17 {'PASS' if ok else 'FAIL'} — two builds (PYTHONHASHSEED 0 and 1) and the canonical outputs agree "
          "on evidence, package index, reports and frozen contract, including the OOF SHA-256 and the fold AUC")
    return 0 if ok else 1


LATER_PROCESSED = sorted([*(f"blocks/{b}.parquet" for b in ("application", "bureau", "bureau_balance", "card",
                                                             "installments", "pos", "previous")),
                          "fairness_code_gender.parquet", FEATURE_TABLE_REL.name])
LATER_TOP_LEVEL = ["blocks", "fairness_code_gender.parquet", FEATURE_TABLE_REL.name]
LATER_ARTIFACTS = sorted([splits.artifact_paths()[0].name, DRAFT_CONTRACT_REL.name])
BASELINE = rg.Baseline(
    expected=EXPECTED_GOVERNANCE,
    validators={"STEP 2.7": "scripts/assemble_features.py", "STEP 2.6": "scripts/aggregate_pos_card.py",
                "STEP 2.5 INST": "scripts/aggregate_installments.py",
                "STEP 2.5 PREV": "scripts/aggregate_previous.py", "STEP 2.4": "scripts/aggregate_bureau.py",
                "STEP 2.3": "scripts/clean_application.py", "STEP 2.2": "scripts/split_holdout.py",
                "STEP 2.1": "scripts/prepare_inputs.py", "STEP 1.8": "scripts/phase1_handoff.py"},
    drift_steps=("STEP 2.2", "STEP 2.3"),
    later_listings={
        "STEP 2.7": {},
        "STEP 2.6": {"data/processed": LATER_PROCESSED, "artifacts": LATER_ARTIFACTS},
        "STEP 2.5 INST": {"data/processed": LATER_PROCESSED, "artifacts": LATER_ARTIFACTS},
        "STEP 2.5 PREV": {"data/processed": LATER_PROCESSED, "artifacts": LATER_ARTIFACTS},
        "STEP 2.4": {"data/processed": LATER_PROCESSED, "artifacts": LATER_ARTIFACTS},
        "STEP 2.3": {"data/processed": LATER_PROCESSED, "artifacts": LATER_ARTIFACTS},
        "STEP 2.2": {"data/processed": LATER_TOP_LEVEL, "artifacts": LATER_ARTIFACTS},
        "STEP 2.1": {"data/processed": LATER_TOP_LEVEL, "artifacts": LATER_ARTIFACTS},
    },
    allowed_changes=ALLOWED_STATUS,
    write_scope=write_scope_problems,
    checkpoint=lambda: load_checkpoint(),
)
# Historical determinism gates that must pass, or fail only because the registry counts moved on.
DETERMINISM_GATES = {"STEP 2.7": ("scripts/assemble_features.py", "A15.1"),
                     "STEP 2.6": ("scripts/aggregate_pos_card.py", "G20"),
                     "STEP 2.5 INST": ("scripts/aggregate_installments.py", "G20"),
                     "STEP 2.5 PREV": ("scripts/aggregate_previous.py", "G20"),
                     "STEP 2.4": ("scripts/aggregate_bureau.py", "G20")}
TALLY_LINE = re.compile(r"^(" + "|".join(re.escape(c) for c in rg.CLASSES) + r"): (\d+)$", re.M)


def load_checkpoint():
    path = PROJECT_ROOT / THRESHOLD_REL
    return ev.read_json(path).get("step18_checkpoint") if path.exists() else None


def tally(text: str) -> tuple:
    found = dict(TALLY_LINE.findall(text))
    return tuple(int(found[c]) if c in found else -1 for c in rg.CLASSES)


def historical_determinism() -> list:
    problems = []
    current = governance_counts()
    for step, (script, gate) in DETERMINISM_GATES.items():
        env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
        done = subprocess.run([sys.executable, str(PROJECT_ROOT / script), "determinism"], cwd=PROJECT_ROOT, env=env,
                              capture_output=True, text=True, check=False)
        if rg.governance_only_stop(step, done.returncode, done.stderr, current):
            print(f"  GOVERNANCE_SNAPSHOT  {step} {gate} determinism: builds stopped only on the registry counts")
            continue
        layers, verdicts, found = rg.determinism_run(done.returncode, done.stdout, done.stderr, gate)
        if done.returncode != 0 or not layers or any(status != "PASS" for status, _, _ in layers):
            found.append(f"{gate} did not pass on every layer")
        if verdicts != [VERDICT_PASS, VERDICT_PASS]:
            found.append(f"builds reported {verdicts}")
        problems += [f"{step} {gate} determinism: {p}" for p in found]
        print(f"  {'PASS' if not found else 'FAIL':<6}{step} {gate} determinism ({len(layers)} layers)")
    return problems


def _git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=PROJECT_ROOT, capture_output=True, text=True, check=True).stdout.strip()


def record_checkpoint(tables: dict, captured: dict, actual: tuple) -> list:
    # Records R1 as the STEP 1.8 checkpoint, then checks that it reads back with no governance delta.
    manifest = ev.read_json(PROJECT_ROOT / rg.MANIFEST_REL)
    gates = captured[rg.CHECKPOINT_STEP]
    current = governance_counts()
    implementation = sum(1 for f in tables[rg.CLASSES[0]] if f["item"].startswith(rg.CHECKPOINT_STEP))
    commit = _git("rev-parse", "HEAD")
    record = rg.checkpoint_record(gates, implementation, current, rg.dependency_state(manifest), manifest, commit)
    listing = rg.base_listing(manifest)
    files = {f["path"]: f for f in manifest["files"]}
    accepted = [path for path in listing if files.get(path, {}).get("classification") != "unchanged"]
    problems, delta, changed = rg.checkpoint_cause(record, rg.dependency_state(manifest), gates, current,
                                                   EXPECTED_GOVERNANCE, list(listing), accepted)
    if problems or delta or changed:
        return problems + [f"unexpected delta {sorted(delta)} on {sorted(changed)}"]
    e = ev.read_json(PROJECT_ROOT / THRESHOLD_REL)
    e["step18_checkpoint"] = record
    e["r1"] = {"tally": list(actual), "historical_determinism": "PASS: " + ", ".join(DETERMINISM_GATES),
               "governance": list(current), "provenance_commit": commit,
               "worktree_clean": _git("status", "--porcelain=v1") == "", "code": code_fingerprints()}
    write_threshold(e)
    print(f"\nR1 checkpoint recorded: STEP 1.8 implementation regressions {implementation}; "
          f"{len(record['state']['files'])} dependency files; T4 self-check: no delta")
    return []


def write_threshold(e: dict) -> None:
    ev.write_json(PROJECT_ROOT / THRESHOLD_REL, e)
    ev.write_text(PROJECT_ROOT / THRESHOLD_REPORT_REL,
                  render_threshold(ev.read_json(PROJECT_ROOT / THRESHOLD_REL), package_state(PROJECT_ROOT)))
    ev.write_json(PROJECT_ROOT / PACKAGE_REL, package_index(PROJECT_ROOT))


def record_r4(actual: tuple, current: tuple) -> list:
    e = ev.read_json(PROJECT_ROOT / THRESHOLD_REL)
    if EXPECTED_GOVERNANCE == tuple((e.get("r1") or {}).get("governance", ())):
        return ["the governance counts are not reconciled"]
    e["r4"] = {"tally": list(actual), "expected": list(EXPECTED_TALLIES[EXPECTED_GOVERNANCE]),
               "governance": list(current), "historical_determinism": "no problem",
               "provenance_commit": _git("rev-parse", "HEAD"),
               "worktree_clean": _git("status", "--porcelain=v1") == ""}
    write_threshold(e)
    print(f"\nR4 recorded: tally {actual} at governance {current}")
    return []


def record_threshold() -> int:
    # Records the CP4 decision in the existing threshold evidence; the baseline is not fitted again.
    path = PROJECT_ROOT / THRESHOLD_REL
    e = ev.read_json(path)
    e["threshold"] = threshold_record(e["metrics"]["mean"])
    write_threshold(e)
    print(f"threshold recorded: {e['threshold']['rule']} ({e['threshold']['reference']}); baseline trigger "
          f"activated {e['threshold']['baseline_observation']['activated']}")
    return 0


def freeze_contract() -> int:
    # Writes the frozen contract from the stored threshold evidence; nothing is fitted.
    t = ev.read_json(PROJECT_ROOT / THRESHOLD_REL)
    found = threshold_problems(t)
    if found:
        print(f"STOP - frozen contract not written: {found}")
        return 1
    ev.write_json(PROJECT_ROOT / FROZEN_CONTRACT_REL, frozen_contract(t["threshold"]))
    ev.write_json(PROJECT_ROOT / PACKAGE_REL, package_index(PROJECT_ROOT))
    print(f"frozen contract written: {FROZEN_CONTRACT_REL.as_posix()} {sha256_of(PROJECT_ROOT / FROZEN_CONTRACT_REL)}")
    return 0


def refresh_governance() -> int:
    # After the registry changes, rewrites the governance counts of both parts and their reports, then points the
    # threshold part at the rewritten quality part; nothing is rebuilt or fitted and the recorded resources are kept.
    counts = governance_counts()
    if counts != EXPECTED_GOVERNANCE:
        print(f"STOP - governance counts {counts} differ from {EXPECTED_GOVERNANCE}")
        return 1
    state = package_state(PROJECT_ROOT)
    for rel, report, render_part in ((PART_REL, REPORT_REL, render), (THRESHOLD_REL, THRESHOLD_REPORT_REL,
                                                                       render_threshold)):
        e = ev.read_json(PROJECT_ROOT / rel)
        e["governance"] = {"dec": counts[0], "dec_049_plus": counts[1], "chua_chot": counts[2], "provenance": ev.NEW}
        if rel == THRESHOLD_REL:
            e["inputs"]["eligibility"]["sha256"] = sha256_of(PROJECT_ROOT / PART_REL)
        ev.write_json(PROJECT_ROOT / rel, e)
        ev.write_text(PROJECT_ROOT / report, render_part(ev.read_json(PROJECT_ROOT / rel), state))
    ev.write_json(PROJECT_ROOT / PACKAGE_REL, package_index(PROJECT_ROOT))
    print(f"governance refreshed to {counts}")
    return 0


def finalize_package() -> int:
    # FINAL is written only after a validation with no failed or pending gate, once R4 is recorded.
    t = ev.read_json(PROJECT_ROOT / THRESHOLD_REL)
    if not t.get("r4") or EXPECTED_GOVERNANCE == tuple((t.get("r1") or {}).get("governance", ())):
        print("STOP - package not finalized: R4 is not recorded under reconciled counts")
        return 1
    if validate(PROJECT_ROOT) != 0:
        print("STOP - package not finalized: the validation did not pass")
        return 1
    index = ev.read_json(PROJECT_ROOT / PACKAGE_REL)
    index["state"] = "FINAL"
    ev.write_json(PROJECT_ROOT / PACKAGE_REL, index)
    ev.write_text(PROJECT_ROOT / REPORT_REL, render(ev.read_json(PROJECT_ROOT / PART_REL), "FINAL"))
    ev.write_text(PROJECT_ROOT / THRESHOLD_REPORT_REL, render_threshold(ev.read_json(PROJECT_ROOT / THRESHOLD_REL),
                                                                        "FINAL"))
    print("package state FINAL")
    return 0


def regression(record: bool = False, r4: bool = False) -> int:
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        tables, captured = rg.run_tables(BASELINE)
        rg.print_tables(tables)
    status = 1 if tables[rg.CLASSES[0]] else 0
    text = buffer.getvalue()
    print(text, end="")
    actual = tally(text)
    expected = EXPECTED_TALLIES.get(EXPECTED_GOVERNANCE)
    print(f"\nactual tally {actual}; expected {expected}: {'MATCH' if actual == expected else 'MISMATCH'}")
    print("\nhistorical determinism:")
    problems = historical_determinism()
    for p in problems:
        print(f"  {p}")
    ok = not status and not problems and actual == expected
    print(f"\nG19 {'PASS' if ok else 'FAIL'} — historical validators and determinism")
    if record:
        found = record_checkpoint(tables, captured, actual) if ok else ["G19 failed"]
        for p in found:
            print(f"  R1 checkpoint not recorded: {p}")
        ok = ok and not found
    if r4:
        found = record_r4(actual, governance_counts()) if ok else ["G19 failed"]
        for p in found:
            print(f"  R4 not recorded: {p}")
        ok = ok and not found
    return 0 if ok else 1


def main() -> int:
    ap = argparse.ArgumentParser(description="data quality, leakage audit and eligibility evidence")
    ap.add_argument("mode", choices=["build", "validate", "determinism", "regression", "record-threshold",
                                     "freeze-contract", "refresh-governance", "finalize-package"])
    ap.add_argument("--out-root", type=Path, default=PROJECT_ROOT)
    ap.add_argument("--record-checkpoint", action="store_true")
    ap.add_argument("--record-r4", action="store_true")
    args = ap.parse_args()
    if args.mode == "build":
        return build(args.out_root)
    if args.mode == "validate":
        return validate(args.out_root)
    if args.mode == "determinism":
        return determinism()
    if args.mode == "record-threshold":
        return record_threshold()
    if args.mode == "freeze-contract":
        return freeze_contract()
    if args.mode == "refresh-governance":
        return refresh_governance()
    if args.mode == "finalize-package":
        return finalize_package()
    return regression(args.record_checkpoint, args.record_r4)


if __name__ == "__main__":
    raise SystemExit(main())
