import argparse
import ast
import contextlib
import hashlib
import io
import os
import platform
import re
import subprocess
import sys
import tempfile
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
EXPECTED_GOVERNANCE = (59, 11, 8)
EXPECTED_DEVELOPMENT_ROWS = 246_008
EXPECTED_COLUMNS = 508
EXPECTED_ASSESSMENTS = 80
EXPECTED_AUDIT_RECORDS = 19
# Expected regression tallies: implementation, governance drift, later-STEP scope, previously accepted.
EXPECTED_TALLY = (0, 6, 8, 5)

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
    PACKAGE_REL.as_posix(), PART_REL.as_posix(), REPORT_REL.as_posix(),
    "plans/260925-roadmap-phase-0-10/execution-contract-step-2-8.md",
    "plans/260925-roadmap-phase-0-10/execution-plan-step-2-8.md",
    "plans/260925-roadmap-phase-0-10/nhat-ky-thuc-thi.md",
    "plans/reports/code-review-261002-2236-step-2-4-review-2-report.md",
    "plans/reports/code-review-261003-1546-step-2-4-review-3-report.md",
    "docs/khao-sat-chi-so-credit-scoring.md", "docs/tieu-chi-danh-gia-du-an.md",
)
PACKAGE_FILES = {"evidence.json", "quality-leakage/evidence.json"}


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


def package_index(root: Path) -> dict:
    part = ev.read_json(root / PART_REL)
    return {
        "step": STEP,
        "title": "data quality, leakage audit, leakage threshold and frozen contract",
        "state": "PARTIAL",
        "parts": [{"part": "quality-leakage", "path": PART_REL.as_posix(), "sha256": sha256_of(root / PART_REL),
                   "verdict": part["verdict"], "eligibility": part["eligibility"]["status"]}],
        "pending": ["threshold", "feature_contract"],
        "frozen_contract": {"path": FROZEN_CONTRACT_REL.as_posix(), "created": False},
        "draft_contract": part["inputs"]["draft_contract"],
        "governance": part["governance"],
        "verdict": part["verdict"],
    }


def build(out_root: Path) -> int:
    part = build_part()
    ev.write_json(out_root / PART_REL, part)
    # The report is rendered from the stored evidence, so a JSON round trip cannot change it.
    ev.write_text(out_root / REPORT_REL, render(ev.read_json(out_root / PART_REL)))
    ev.write_json(out_root / PACKAGE_REL, package_index(out_root))
    print(f"verdict: {part['verdict']}")
    return 0 if part["verdict"] == VERDICT_PASS else 2


def render(e: dict) -> str:
    lines = []
    w = lines.append
    dq, lk, el = e["data_quality"], e["leakage"], e["eligibility"]
    obs = dq["observations"]
    w("# Data quality, leakage audit and eligibility evidence")
    w("")
    w(f"**Verdict: {e['verdict']}** · package state PARTIAL · eligibility {el['status']}")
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
    if (PROJECT_ROOT / PACKAGE_DIR).exists() and files_under(PROJECT_ROOT / PACKAGE_DIR) != PACKAGE_FILES:
        problems.append(f"evidence package holds {sorted(files_under(PROJECT_ROOT / PACKAGE_DIR))}")
    status = subprocess.run(["git", "status", "--porcelain=v1", "--untracked-files=all"], cwd=PROJECT_ROOT,
                            capture_output=True, text=True, check=True).stdout.splitlines()
    problems += [f"unexpected change: {line}" for line in status if line[3:] not in ALLOWED_STATUS]
    return problems


def package_problems(root: Path) -> list:
    package = ev.read_json(root / PACKAGE_REL)
    problems = []
    if package["state"] != "PARTIAL" or package["frozen_contract"]["created"] or (root / FROZEN_CONTRACT_REL).exists():
        problems.append("a PARTIAL package must have no frozen contract")
    for p in package["parts"]:
        if sha256_of(root / p["path"]) != p["sha256"]:
            problems.append(f"{p['part']}: SHA-256 differs from the package index")
    return problems


def validate(root: Path) -> int:
    e = ev.read_json(root / PART_REL)
    results = []

    def gate(code, title, ok, detail=""):
        results.append(bool(ok))
        print(f"  {'PASS' if ok else 'FAIL':<6}{code} {title}" + (f"   [{detail}]" if detail and not ok else ""))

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
    exposure = exposure_problems(e)
    gate("G8", "information exposure: observations hold no number; no forbidden count key", not exposure,
         str(exposure[:5]))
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
    gate("G13", "scans: no fit, transform or metric; no label in the eligibility code; no Holdout access",
         not scope and not access["violations"] and scope == e["scope_scan"], str((scope + access["violations"])[:5]))
    gate("G14", "report equals the rendering of the stored evidence",
         (root / REPORT_REL).read_text(encoding="utf-8") == render(ev.read_json(root / PART_REL)))
    scope_problems = write_scope_problems() + package_problems(root)
    gate("G15", "writes only in the allowed paths; package PARTIAL with no frozen contract",
         not scope_problems and ev.read_json(root / PACKAGE_REL) == package_index(root), str(scope_problems[:5]))
    counts = governance_counts()
    g = e["governance"]
    gate("G16", f"governance counts DEC {EXPECTED_GOVERNANCE[0]} · DEC-049+ {EXPECTED_GOVERNANCE[1]} · "
                f"[CHƯA CHỐT] {EXPECTED_GOVERNANCE[2]}",
         counts == EXPECTED_GOVERNANCE == (g["dec"], g["dec_049_plus"], g["chua_chot"]), str(counts))
    gate("—", f"verdict recorded as {VERDICT_PASS}", e["verdict"] == VERDICT_PASS, e["verdict"])
    fails = results.count(False)
    print(f"\nPASS {results.count(True)} · FAIL {fails} (G17 determinism, G18 pytest and G19 regression run "
          "separately)")
    return 1 if fails else 0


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
        for rel in (PART_REL, PACKAGE_REL, REPORT_REL):
            a, b, main = roots[0] / rel, roots[1] / rel, PROJECT_ROOT / rel
            same = a.exists() and b.exists() and main.exists() and ev.same_bytes(a, b) and ev.same_bytes(a, main)
            ok &= same
            print(f"  {'PASS' if same else 'FAIL':<6}E {rel.as_posix()}")
    print(f"\nG17 {'PASS' if ok else 'FAIL'} — two builds (PYTHONHASHSEED 0 and 1) and the canonical outputs agree "
          "on evidence, package index and report")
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
)
# Historical determinism gates that must pass, or fail only because the registry counts moved on.
DETERMINISM_GATES = {"STEP 2.7": ("scripts/assemble_features.py", "A15.1"),
                     "STEP 2.6": ("scripts/aggregate_pos_card.py", "G20"),
                     "STEP 2.5 INST": ("scripts/aggregate_installments.py", "G20"),
                     "STEP 2.5 PREV": ("scripts/aggregate_previous.py", "G20"),
                     "STEP 2.4": ("scripts/aggregate_bureau.py", "G20")}
TALLY_LINE = re.compile(r"^(" + "|".join(re.escape(c) for c in rg.CLASSES) + r"): (\d+)$", re.M)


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


def regression() -> int:
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        status = rg.run(BASELINE)
    text = buffer.getvalue()
    print(text, end="")
    actual = tally(text)
    print(f"\nactual tally {actual}; expected {EXPECTED_TALLY}: {'MATCH' if actual == EXPECTED_TALLY else 'MISMATCH'}")
    print("\nhistorical determinism:")
    problems = historical_determinism()
    for p in problems:
        print(f"  {p}")
    ok = not status and not problems and actual == EXPECTED_TALLY
    print(f"\nG19 {'PASS' if ok else 'FAIL'} — historical validators and determinism")
    return 0 if ok else 1


def main() -> int:
    ap = argparse.ArgumentParser(description="data quality, leakage audit and eligibility evidence")
    ap.add_argument("mode", choices=["build", "validate", "determinism", "regression"])
    ap.add_argument("--out-root", type=Path, default=PROJECT_ROOT)
    args = ap.parse_args()
    if args.mode == "build":
        return build(args.out_root)
    if args.mode == "validate":
        return validate(args.out_root)
    if args.mode == "determinism":
        return determinism()
    return regression()


if __name__ == "__main__":
    raise SystemExit(main())
