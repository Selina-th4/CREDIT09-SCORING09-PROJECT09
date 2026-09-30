"""STEP 1.8 - PHASE 1 handoff.

Consolidates the committed STEP 1.1-1.7 evidence into one handoff package for PHASE 2: a coverage
matrix, a relationship/key audit, a provenance register, a carry-forward register, the leakage
handoff, the PHASE 2 Entry Contract and a readiness verdict. Two structural gaps are measured anew
from key columns only: customer coverage of bureau and bureau_balance (the STEP 1.3 K8 definition
did not intersect application_train) and the relationship of POS/CARD SK_ID_PREV to
previous_application.

Modes:
  build     measure, assemble the evidence and render the report under --out-dir
  validate  run the 53 gates of the execution plan against --out-dir

The raw reads are exactly the registry of the execution contract, section 6. The label column of
application_train is never read, and no split or Holdout artifact is created, read or consulted.
"""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
import math
import os
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src import config  # noqa: E402
from src.loading import (  # noqa: E402
    DICTIONARY_NAME_FIXES,
    DICTIONARY_PHANTOM_COLUMNS,
    RAW_FILE_SPECS,
    verify_raw_data,
)
from src.paths import ARTIFACTS_DIR, DATA_INTERIM, DATA_PROCESSED, DATA_RAW, PROJECT_ROOT  # noqa: E402

# --------------------------------------------------------------------------
# Identity and pins
# --------------------------------------------------------------------------

STEP = "STEP 1.8"
BUILD_DATE = "2026-09-30"
BASE_COMMIT = "6682940649df1ceaccb884ccaa09d5c517560e57"
PLAN_DIR = "plans/260925-roadmap-phase-0-10"
CONTRACT_REL = f"{PLAN_DIR}/execution-contract-step-1-8.md"
PLAN_REL = f"{PLAN_DIR}/execution-plan-step-1-8.md"
CONTRACT_SHA256 = "c9386b71ee2ce5cca024cde947090dae0f64613b7bb86808aeaaaedc303f4380"
PLAN_SHA256 = "b0174a32b14fbe12add7e8f982f38b28f8a11faf6e8984ae1f9859614677545b"
REPORT_REL = "docs/07-phase-1-handoff.md"
EVIDENCE_REL = "docs/evidence/07-phase-1-handoff/evidence.json"
JOURNAL_REL = f"{PLAN_DIR}/nhat-ky-thuc-thi.md"
DICTIONARY_REL = "docs/tu-dien-du-lieu.md"
ROADMAP_REL = f"{PLAN_DIR}/plan.md"
SCOPE_REL = "docs/00-pham-vi-du-an.md"
DECISIONS_REL = "docs/quyet-dinh-da-chot.md"
CONTRACT16_REL = f"{PLAN_DIR}/execution-contract-step-1-6.md"

EVIDENCE = {
    "01": ("docs/evidence/01-khao-sat-application-train/evidence.json", "cd91980",
           "6d62d55c56bedf37d5a7a5cc61f467abce9bbe8dd791953f76d1db119e6526d5"),
    "02": ("docs/evidence/02-khao-sat-bureau/evidence.json", "0cb5627",
           "b8d8ecb17b44b364880c3270ec5297f65d47e0d72ebc0c2a9d70321e8dfa7db8"),
    "03": ("docs/evidence/03-khao-sat-previous/evidence.json", "18e5436",
           "b9348465daa2b73761406681f5f09b80f8a7c6d147a65c13afcca6f0ef847cb2"),
    "04": ("docs/evidence/04-khao-sat-pos-card/evidence.json", "e851ba7",
           "1146b795792ca5f59ccd15dad12ca754332d78446703cb1f23d2f4e48a2576ce"),
    "05": ("docs/evidence/05-temporal-semantics/evidence.json", "224c3c6",
           "6f5e4b271ef441ea3d1b6965fffcee1668bb8b2feca577757ed18d036f2d9983"),
    "06": ("docs/evidence/06-leakage-evidence/evidence.json", "1b5a8c5",
           "ecde38cc8b1578d894dc8b83a8c8e0e9fa5b2e9ba3ec50ca7ba58df18988be0d"),
}

PINNED_TEXTS = {
    DICTIONARY_REL: ("fe60fc6", "3b78e35f89c381180d48fcf02f157b1f9767f7aef229894c8f7250bbce3e03f8"),
    "docs/01-khao-sat-application-train.md": (
        "cd91980", "372118f1816d72cfb853e7a685c52b94f1431419cda7a374f08f175a2ad30cbe"),
    "docs/02-khao-sat-bureau.md": (
        "0cb5627", "47d5cf2d31ec877ec8cb35e6df9e58c326a5cae476823f53f9162f6d0348b573"),
    "docs/03-khao-sat-previous.md": (
        "18e5436", "f2a7eedf6ae1d4778f1c3e978f59d0e4a3800eb48b97ad6a24cb8485d1c62a09"),
    "docs/04-khao-sat-pos-card.md": (
        "e851ba7", "3c4473c9ad2546e7feb821c9e661fdce652f00933106e32aa5f5dab09d08e588"),
    "docs/05-temporal-semantics.md": (
        "224c3c6", "184f6b831ac2b910bbb0ddeb9fef88071d9878f34f505048a33c926d36a96c38"),
    "docs/06-leakage-evidence.md": (
        "1b5a8c5", "43a2348326c752efbaf25fa36e69e98c3bff64b45da9dbf49753aad389d5de23"),
    ROADMAP_REL: ("6682940", "6ae69a779e31286d3039ab38c1a6182d25b780a56214d42996abe612e701d42f"),
    SCOPE_REL: ("6682940", "9aff0f50a735a2aef85202a75b8fb51b7c02f939958844fa7a7143d2753cd0e8"),
    DECISIONS_REL: ("6682940", "553a648c0c9719b5c3ae3cba91ead01487e0afc41fc19f96caf7c7bc2861ed61"),
    JOURNAL_REL: ("6682940", "286edb348fe0e43b8e2a841e5bfa60a7b6059616fc95e7d4ccfd4b3909d625f4"),
    CONTRACT16_REL: ("6682940", "98d99290b76b12dfe4c4fb5ea8c6c8b4e642d86600ef9f4427fee0072fdd1e62"),
}

FROZEN_MODULE = ("scripts/khao_sat_chung.py", "e851ba7",
                 "a0d19bd42aa66c5cff16f89b2cc4de14e2875ff66d3ac0b9810d898fd513f4ff")

# Immutable: every file tracked at the base commit under these roots, except the append-only files.
IMMUTABLE_ROOTS = ("data", "docs", "plans", "scripts", "src", "tests")
APPEND_ONLY = ("README.md", JOURNAL_REL)

# --------------------------------------------------------------------------
# Raw-read registry - the only raw reads (contract section 6)
# --------------------------------------------------------------------------

READ_REGISTRY = {
    "HomeCredit_columns_description.csv": {
        "usecols": ["Unnamed: 0", "Table", "Row", "Description", "Special"], "encoding": "latin-1"},
    "application_train.csv": {"usecols": ["SK_ID_CURR"], "encoding": "utf-8"},
    "bureau.csv": {"usecols": ["SK_ID_CURR", "SK_ID_BUREAU"], "encoding": "utf-8"},
    "bureau_balance.csv": {"usecols": ["SK_ID_BUREAU"], "encoding": "utf-8"},
    "previous_application.csv": {"usecols": ["SK_ID_PREV", "SK_ID_CURR"], "encoding": "utf-8"},
    "POS_CASH_balance.csv": {"usecols": ["SK_ID_PREV", "SK_ID_CURR"], "encoding": "utf-8"},
    "credit_card_balance.csv": {"usecols": ["SK_ID_PREV", "SK_ID_CURR"], "encoding": "utf-8"},
}

DICT_FILE = config.COLUMNS_DESCRIPTION_TABLE
APP_FILE = config.APPLICATION_TABLE
TABLES = tuple(name for name in RAW_FILE_SPECS if name != DICT_FILE)
SHORTS = ("APP", "BUR", "BB", "PREV", "INST", "POS", "CARD")
TABLE_OF = dict(zip(SHORTS, TABLES))
SHORT_OF = dict(zip(TABLES, SHORTS))
EVIDENCE_OF = dict(zip(SHORTS, ("01", "02", "02", "03", "03", "04", "04")))
REPORT_OF = dict(zip(SHORTS, ("docs/01-khao-sat-application-train.md", "docs/02-khao-sat-bureau.md",
                              "docs/02-khao-sat-bureau.md", "docs/03-khao-sat-previous.md",
                              "docs/03-khao-sat-previous.md", "docs/04-khao-sat-pos-card.md",
                              "docs/04-khao-sat-pos-card.md")))

# --------------------------------------------------------------------------
# Rule constants - read by the checkers; the checkers exclude these assignments from their own scans
# --------------------------------------------------------------------------

LABEL_COLUMN = config.TARGET_COLUMN
TARGET_TOKEN = "TARGET"
LABEL_DESCRIPTION_PREFIX = "Target variable"
EXCLUDED_FILE_TOKENS = ("application_test", "sample_submission")
UNREAD_RAW_FILE = "installments_payments.csv"
FORBIDDEN_MODULES = ("sklearn", "scipy", "statsmodels", "xgboost", "lightgbm", "shap", "optuna",
                     "optbinning")
FORBIDDEN_CALLS = ("train_test_split", "KFold", "StratifiedKFold", "GroupKFold", "roc_auc_score",
                   "mutual_info_classif", "mutual_info_regression")
FORBIDDEN_METHODS = ("groupby", "merge", "pivot", "pivot_table", "agg", "aggregate", "concat")
FORBIDDEN_BUILTINS = ("set", "frozenset")
N2_METHODS = ("duplicated", "drop_duplicates")
CLOCK_ATTRS = ("now", "utcnow", "today")
GUARDED_DIR_NAMES = ("DATA_INTERIM", "DATA_PROCESSED", "ARTIFACTS_DIR")
WRITE_ATTRS = ("write_text", "write_bytes", "mkdir", "dump")
VERDICT_WORDS = (r"\bsafe\b", r"\bunsafe\b", r"\bleak-free\b", r"\bleakage-free\b", r"\bkeep\b",
                 r"\bdrop\b", r"\bdropped\b", r"\bapproved feature", r"\brejected feature",
                 r"\bcorrupt", r"\binvalid data\b")
METRIC_WORDS = (r"\bAUC\b", r"\bGini\b", r"\bWOE\b", r"\bIV\b", r"\bmutual information\b",
                r"\bbad rate\b", r"\binformation value\b")
THRESHOLD_VALUE = r"threshold[^.\n|]{0,40}?(?:\d+\.\d+|[<>=])"
RESOLUTION_WORDS = r"\b(?:overrides?|overridden|supersedes?|superseded|takes precedence|prevails?)\b"
RULE_CONSTANTS = ("LABEL_COLUMN", "TARGET_TOKEN", "LABEL_DESCRIPTION_PREFIX", "EXCLUDED_FILE_TOKENS",
                  "UNREAD_RAW_FILE", "FORBIDDEN_MODULES", "FORBIDDEN_CALLS", "FORBIDDEN_METHODS",
                  "FORBIDDEN_BUILTINS", "N2_METHODS", "CLOCK_ATTRS", "GUARDED_DIR_NAMES",
                  "WRITE_ATTRS", "VERDICT_WORDS", "METRIC_WORDS", "THRESHOLD_VALUE",
                  "RESOLUTION_WORDS", "RULE_CONSTANTS")

# --------------------------------------------------------------------------
# Vocabularies
# --------------------------------------------------------------------------

CLASSES = ("REUSED", "NEW", "DERIVED CALCULATION")
REUSABLE = ("DESCRIPTIVE_CONTEXT_ONLY", "NOT_REUSABLE")
STATUSES = ("SIGNAL_OBSERVED", "SIGNAL_NOT_EXCLUDED", "NO_SIGNAL_OBSERVED", "NOT_ASSESSABLE")
DIMENSIONS_17 = ("OUTCOME", "AVAILABILITY")
CELL_STATUSES = ("COVERED", "COVERED_WITH_ERRATUM", "NOT_ASSESSED", "OUT_OF_SCOPE", "NOT_APPLICABLE")
MATRIX_DIMENSIONS = (
    ("raw_integrity", "raw integrity"),
    ("dictionary", "dictionary/semantic coverage"),
    ("grain", "grain"),
    ("key_structure", "key structure"),
    ("cardinality", "cardinality"),
    ("customer_coverage", "customer coverage"),
    ("relationship", "relationship/structural context"),
    ("temporal", "temporal semantics"),
    ("anomaly", "anomaly observations"),
    ("leakage", "leakage evidence"),
    ("phase2_implications", "PHASE 2 handoff implications"),
)
TEMPORAL_CLASSES = ("A", "B", "C", "TEMPORAL-RELATED", "NOT TEMPORAL")
CATEGORIES = ("SEMANTIC", "TEMPORAL", "LEAKAGE", "STRUCTURAL", "DATA_QUALITY", "GOVERNANCE", "DEFERRED")
VERDICTS = ("BLOCKED", "READY WITH CARRY-FORWARD", "READY")
NEL = chr(133)
NEL_RUN = re.compile(r"\s*" + NEL + r"\s*")
TAB = chr(9)
NUL = bytes([0])
FAIL, PASS, NA = "FAIL", "PASS", "NOT_APPLICABLE"

# --------------------------------------------------------------------------
# Boundary statements - shared by render and validate
# --------------------------------------------------------------------------

BOUNDARY = {
    "execution_boundary": (
        "STEP 1.8 creates, reads, writes, or consults no split/Holdout artifact. No split is created, "
        "no Holdout is opened, no split or Holdout artifact is consulted, and no target-conditioned "
        "operation occurs."),
    "non_goals": (
        "No label-column read, no target statistic, no bad rate, AUC, Gini, IV, WOE or MI; no feature "
        "engineering, feature selection, preprocessing, imputation or encoding; no model training, "
        "tuning, calibration or SHAP; no N2; no leakage threshold and no resolution of the threshold "
        "discrepancy; no leakage verdict and no KEEP, DROP, SAFE or UNSAFE decision; no "
        "business-importance ranking."),
    "conflict_principle": (
        "Historical and governance conflicts are preserved and surfaced. No conflict is resolved "
        "implicitly. Any governance resolution requires an explicit Owner decision."),
    "threshold_discrepancy": (
        "Neither DEC-030 nor plan.md overrides the other; STEP 1.8 does not state which source "
        "governs, sets no threshold, and leaves [CHƯA CHỐT] item 1 unchanged."),
    "descriptive_only": (
        "Every STEP 1.8 number is descriptive context only; no number here is a preprocessing "
        "parameter."),
    "erratum": "The historical STEP 1.3 K8 definition was incorrect.",
    "structural_m56": (
        "M-5/M-6 measure structural key consistency only. A non-zero mismatch count is a structural "
        "finding. It does not by itself establish semantic error, data corruption, leakage, or "
        "feature rejection."),
    "structural_m34": (
        "A non-zero M-3/M-4 is a structural unmatched-key finding only. It does not establish data "
        "corruption, semantic error, leakage, invalid data, feature rejection, DROP, SAFE or UNSAFE."),
    "signal_observed_zero": "SIGNAL_OBSERVED = 0 does not mean leakage-free.",
    "no_status": (
        "Raw columns outside the STEP 1.7 register have NO LEAKAGE STATUS FROM STEP 1.7; they are "
        "never called NO_SIGNAL_OBSERVED."),
    "four_statuses": (
        "The four STEP 1.7 statuses are carried per dimension assessment and are never collapsed "
        "into SAFE, UNSAFE, LEAK-FREE, DROP or KEEP."),
    "oq6_rule": (
        "Any feature derived from a raw column with SIGNAL_NOT_EXCLUDED requires a feature-level "
        "leakage audit record before entering the PHASE 2 feature contract. This is additional audit "
        "- not DROP, not UNSAFE, not automatic exclusion."),
    "readiness_semantics": (
        "READY WITH CARRY-FORWARD means that the PHASE 1 handoff and evidence package is complete "
        "enough to enter PHASE 2 within the execution boundary, while unresolved or carry-forward "
        "items remain that are not prerequisites of PHASE 2 start. It does not mean that every issue "
        "is resolved, that the data is proven leak-free, that all temporal semantics are resolved, "
        "that any feature is approved, or that the model methodology is complete. It is a PHASE 1 "
        "handoff/readiness state only."),
    "category_default": (
        "The category of a carry-forward item is a source-level default, not a semantic "
        "classification."),
    "coverage_cell": (
        "COVERED means that committed or NEW STEP 1.8 evidence exists and is traced; it does not mean "
        "complete or resolved."),
    "dictionary_rule": (
        "Rule (a) is a narrow STEP 1.8 reconciliation rule: U+0085 (NEL) together with any immediately "
        "adjacent whitespace characters is replaced by exactly one ASCII space. It is not a "
        "whitespace-collapsing rule, it modifies no raw data and it does not modify the historical "
        "STEP 1.1 dictionary. The raw record bureau_balance.csv #144 (STATUS) contains U+0085 with "
        "adjacent whitespace; the historical STEP 1.1 artifact renders that record with the spacing "
        "already collapsed to one space; the STEP 1.1 wording did not fully describe this specific "
        "rendering behaviour; STEP 1.8 therefore adopts the narrow reconstruction rule, and this does "
        "not retroactively rewrite STEP 1.1."),
    "importance": (
        "\"Important business columns\" is UNDEFINED / OWNER DECISION REQUIRED and is never equated "
        "with the raw-column coverage universe."),
}

# --------------------------------------------------------------------------
# Carry-forward harvest (contract section 14)
# --------------------------------------------------------------------------

HARVEST_TABLES = (
    # id, path, heading, header, destination column, title column, tables, origin, category
    ("H-1", "docs/01-khao-sat-application-train.md", "## Bàn giao", "| Nội dung | Đích |", 2, 1,
     ("APP",), "STEP 1.2", "DATA_QUALITY"),
    ("H-2", "docs/02-khao-sat-bureau.md", "## Bàn giao", "| Nội dung | Đích |", 2, 1,
     ("BUR", "BB"), "STEP 1.3", "DATA_QUALITY"),
    ("H-3", "docs/03-khao-sat-previous.md", "## 11. Hạn chế và bàn giao", "| Nội dung | Đích |", 2, 1,
     ("PREV", "INST"), "STEP 1.4", "DATA_QUALITY"),
    ("H-4", "docs/04-khao-sat-pos-card.md", "## 12. Hạn chế và bàn giao", "| Nội dung | Đích |", 2, 1,
     ("POS", "CARD"), "STEP 1.5", "DATA_QUALITY"),
    ("H-5", DICTIONARY_REL, "## 9. Limitations / unresolved", "| Nội dung | Thuộc |", 2, 1,
     ("ALL",), "STEP 1.1", "SEMANTIC"),
    ("H-6", CONTRACT16_REL, "## 2. Out of scope", "| Not done | Belongs to |", 2, 1,
     ("ALL",), "STEP 1.6", "TEMPORAL"),
    ("H-7", JOURNAL_REL, "### STEP 0.8 — Pre-Phase-1 Readiness Audit",
     "| # | Khoảng trống | Trạng thái hiện tại |", 3, 2, ("ALL",), "STEP 0.8", "GOVERNANCE"),
)

HARVEST_JSON = (
    ("H-8", "05", "discrepancy_registry[]", "STEP 1.6", "TEMPORAL"),
    ("H-9", "05", "value_365243; 06 value_365243_status", "STEP 1.6", "SEMANTIC"),
    ("H-10", "06", "unresolved.contract[]", "STEP 1.7", "TEMPORAL"),
    ("H-11", "06", "unresolved.build_recorded[]", "STEP 1.7", "LEAKAGE"),
    ("H-12", "06", "candidate_summaries[].phase2_question", "STEP 1.7", "LEAKAGE"),
    ("H-13", "06", "deferred", "STEP 1.7", "DEFERRED"),
    ("H-14", "06", "assessments[] (SIGNAL_NOT_EXCLUDED, NOT_ASSESSABLE)", "STEP 1.7", "LEAKAGE"),
)

DCL1_ANCHORS = (
    (ROADMAP_REL, "Ngưỡng cụ thể cho phạm vi 7 bảng sẽ chốt ở đầu PHASE 3"),
    (DECISIONS_REL, "ngưỡng này được xác định ở **PHASE 2**"),
    (SCOPE_REL, "| 1 | Ngưỡng cảnh báo rò rỉ cho phạm vi 7 bảng | **2** |"),
)
DCL2_ANCHOR = (ROADMAP_REL, "ý nghĩa nghiệp vụ của các cột quan trọng")
DCL3_KEYS = (("02", ("K", "K6b_mo_coi_bureau_khong_co_o_application_train")),
             ("03", ("K", "K6b_mo_coi_khach")), ("04", ("K", "K6_mo_coi_khach")))
DCL4_KEYS = (("02", ("K", "K5b_khoan_vay_moi_khach")), ("03", ("K", "K5b_ho_so_moi_khach")))
DCL5_CONSTITUENT = "CS-14.C1"

GROUPS = (
    ("CF-THRESHOLD", "GOVERNANCE", "Leakage-threshold discrepancy between governance sources",
     (("DCL", "DCL-1"), ("H-5", "Ngưỡng cảnh báo rò rỉ"), ("H-6", "Leakage warning threshold"),
      ("H-10", "U11"))),
    ("CF-365243", "SEMANTIC", "The value 365243 keeps the status [CHƯA XÁC ĐỊNH]",
     (("H-9", "365243"), ("H-10", "U3"), ("H-6", "Decision on handling `365243`"))),
    ("CF-D1", "TEMPORAL", "D1 - MONTHS_BALANCE value 0 across the three tables",
     (("H-8", "D1"), ("H-10", "U6"))),
    ("CF-D6", "TEMPORAL", "D6 - one reference point for every application_train DAYS_ column",
     (("H-8", "D6"), ("H-10", "U7"))),
    ("CF-N2", "DEFERRED", "N2 - structural row comparison, PENDING / DEFERRED",
     (("H-13", "N2"), ("H-10", "U10"))),
    ("CF-SAME-PERSON", "STRUCTURAL", "Same person under several SK_ID_CURR - question for the split",
     (("DCL", "DCL-5"), ("H-10", "U8"))),
)
STATUS_GROUPS = (
    ("CF-SNE", "SIGNAL_NOT_EXCLUDED", "SIGNAL_NOT_EXCLUDED dimension assessments of STEP 1.7"),
    ("CF-NA", "NOT_ASSESSABLE", "NOT_ASSESSABLE dimension assessments of STEP 1.7"),
)
QUESTIONS_GROUP = ("CF-QUESTIONS", "Questions handed to PHASE 2 by STEP 1.7")
OWNER_DECISION_ITEMS = ("CF-THRESHOLD", "CF-365243", "CF-N2", "CF-SAME-PERSON", "CF-DCL-2")

ITEM_TEXT = {
    "table": ("handed to PHASE 2 by the source table; not settled within PHASE 1",
              "an input to PHASE 2, not a decision; PHASE 2 records its own decision and evidence",
              "PHASE 2 evidence, or an Owner decision recorded as such"),
    "H-8": ("resolution_status UNRESOLVED in evidence 05",
            "no semantic transfer and no inference beyond the published statements (STEP 1.6 rules)",
            "an authoritative source"),
    "H-10": ("listed as unresolved by the STEP 1.7 contract",
             "carried as unresolved; PHASE 2 does not infer an answer",
             "an authoritative source, or an Owner decision recorded as such"),
    "H-11": ("recorded during the STEP 1.7 build as the reason for its statuses",
             "the related statuses stay as recorded; the reason is not treated as a verdict",
             "new permitted evidence assessed in PHASE 2"),
    "DCL-2": ("the roadmap criterion names important columns but no source defines them",
              "no importance ranking is derived; the raw-column coverage universe is not a substitute",
              "an Owner decision"),
    "DCL-3": ("SK_ID_CURR values of auxiliary tables that are absent from application_train",
              "their origin is not investigated; the excluded test file is not opened (DEC-005)",
              "none required for PHASE 2 start"),
    "DCL-4": ("per-customer K5 counts cover every SK_ID_CURR present in the auxiliary table",
              "not read as distributions over application_train customers",
              "a PHASE 2 measurement on application_train customers, if needed"),
    "group": ("unresolved in the cited sources",
              "carried as unresolved; no decision is taken in STEP 1.8",
              "an authoritative source, or an explicit Owner decision"),
    "status": ("statuses of STEP 1.7 dimension assessments",
               "carried exactly; features derived from these columns follow the PHASE 2 Entry "
               "Contract",
               "a feature-level leakage audit in PHASE 2"),
    "questions": ("questions STEP 1.7 handed to PHASE 2",
                  "each question stays open until PHASE 2 answers it or records why it cannot",
                  "PHASE 2 evidence"),
    "generated": ("a structural finding of STEP 1.8",
                  "structural finding only; escalated to the Owner; not a blocker by default",
                  "an Owner decision"),
}

# --------------------------------------------------------------------------
# PHASE 2 Entry Contract (contract section 16)
# --------------------------------------------------------------------------


def src(path: str, **anchor: object) -> dict:
    return {"path": path, **anchor}


PEC = {
    "A": (
        ("The customer coverage table of this report: M-1 and M-2 for bureau and bureau_balance, and "
         "the validated STEP 1.4/1.5 coverage values for the other tables.",
         (src(EVIDENCE_REL, json_key=["records", "M-1"]), src(EVIDENCE_REL, json_key=["records", "M-2"])),
         "read the records by ID from the STEP 1.8 evidence"),
        ("Key, grain and cardinality facts of the seven tables, as descriptive context.",
         (src(EVIDENCE["02"][0], json_key=["K", "K1_hat"]), src(EVIDENCE["03"][0], json_key=["K", "K1_hat"]),
          src(EVIDENCE["04"][0], json_key=["K", "K1_hat"]), src(EVIDENCE["01"][0], json_key=["F"])),
         "cite the pinned evidence key; re-measure before relying on it in code"),
        ("The official column descriptions of the data dictionary, reconciled with the raw dictionary "
         "in this STEP.",
         (src(DICTIONARY_REL, heading="## 7. Data dictionary chính thức"),
          src(EVIDENCE_REL, json_key=["records", "DR-8"])),
         "use the dictionary with DR-8 as its reconciliation record"),
        ("The STEP 1.6 temporal classification and its two axes.",
         (src(EVIDENCE["05"][0], json_key=["inventory"]),),
         "cite the classification of each column from evidence 05"),
        ("The STEP 1.7 register as evidence, with its four statuses per dimension assessment.",
         (src(EVIDENCE["06"][0], json_key=["assessments"]),),
         "cite the assessment ID and its status"),
        ("The anomaly inventories and missingness tables of STEP 1.2 to 1.5 as inputs, not as "
         "decisions.",
         (src(EVIDENCE["01"][0], json_key=["G", "so_muc"]),
          src(EVIDENCE["02"][0], json_key=["bang", "bureau", "G", "so_muc"])),
         "record each PHASE 2 decision with its own evidence"),
        ("The structural relationship results M-3 to M-6.",
         (src(EVIDENCE_REL, json_key=["records", "M-3"]), src(EVIDENCE_REL, json_key=["records", "M-6"])),
         "read the records by ID from the STEP 1.8 evidence"),
    ),
    "B": (
        ("The four STEP 1.7 statuses are carried per dimension assessment and never collapsed.",
         (src(EVIDENCE["06"][0], json_key=["enums", "status"]),),
         "every feature audit cites the STEP 1.7 status of its raw columns"),
        ("The STEP 1.7 boundary statements B1 and B2.",
         (src(EVIDENCE["06"][0], json_key=["boundary_statements", "B1"]),
          src(EVIDENCE["06"][0], json_key=["boundary_statements", "B2"])),
         "no PHASE 2 text contradicts them"),
        ("D1 to D8 stay UNRESOLVED unless new authoritative evidence is recorded.",
         (src(EVIDENCE["05"][0], json_key=["discrepancy_registry"]),),
         "a change of status cites its new evidence"),
        ("The value 365243 keeps the status [CHƯA XÁC ĐỊNH] until an Owner decision.",
         (src(EVIDENCE["06"][0], json_key=["value_365243_status"]),),
         "no handling is applied without that decision"),
        ("The eight [CHƯA CHỐT] groups stay open until decided at their PHASE (DEC-043).",
         (src(SCOPE_REL, heading="## 13. Danh sách [CHƯA CHỐT]"),),
         "count the groups before and after each PHASE 2 STEP"),
        ("The conflict principle of the STEP 1.8 contract.",
         (src(CONTRACT_REL, text=BOUNDARY["conflict_principle"].split(". ")[0]),),
         "a governance conflict is escalated, never resolved implicitly"),
        ("DEC-028: the Holdout is separated first in PHASE 2 and sealed before any target-conditioned "
         "operation; it is opened exactly once in PHASE 4.",
         (src(DECISIONS_REL, heading="## DEC-028 — Niêm phong Holdout, mở đúng một lần"),),
         "the split is committed before the first target-conditioned operation"),
        ("DEC-029: preprocessing is fitted inside each fold-train.",
         (src(DECISIONS_REL, heading="## DEC-029 — Tiền xử lý fit bên trong từng fold-train"),),
         "no statistic of STEP 1.1 to 1.8 is used as a fitted parameter"),
        ("DEC-039: CODE_GENDER stays outside the model feature set.",
         (src(DECISIONS_REL, heading="## DEC-039 — `CODE_GENDER` tách riêng cho fairness audit"),),
         "the feature contract excludes it"),
        ("DEC-041 and DEC-045: 20/80 split, 5-fold stratified CV on Development, seed 42.",
         (src(DECISIONS_REL, heading="## DEC-041 — Tách dữ liệu 20/80 và 5-fold Stratified CV"),
          src(DECISIONS_REL, heading="## DEC-045 — Random seed chính thức")),
         "the split artifact records these parameters"),
        ("bureau_balance reaches customers only through bureau.",
         (src("docs/02-khao-sat-bureau.md", text="**`bureau_balance` KHÔNG có cột `SK_ID_CURR`.**"),),
         "aggregation goes month to loan to customer"),
        ("The OQ-6 audit rule for SIGNAL_NOT_EXCLUDED columns.",
         (src(CONTRACT_REL, heading="## 15. Leakage handoff rules"),),
         "each affected feature has an audit record before the feature contract"),
        ("P3: an arithmetic reconstruction is never labelled REUSED.",
         (src(CONTRACT_REL, heading="## 8. Provenance rules"),),
         "every PHASE 2 number keeps one of the three provenance classes"),
        ("Historical STEP 1.1 to 1.8 artifacts are immutable; corrections use erratum, NEW "
         "measurement and provenance trace.",
         (src(CONTRACT_REL, heading="## 9. Historical immutability"),),
         "no committed PHASE 1 artifact is edited"),
    ),
    "C": (
        ("Do not read NO_SIGNAL_OBSERVED as evidence of safety or as an approved feature.",
         (src(EVIDENCE["06"][0], json_key=["boundary_statements", "B2"]),), "audit text review"),
        ("Do not treat a column without a STEP 1.7 status as NO_SIGNAL_OBSERVED.",
         (src(EVIDENCE_REL, json_key=["leakage_handoff", "no_status"]),), "audit text review"),
        ("Do not infer the sign convention of a DAYS_ column from MONTHS_BALANCE.",
         (src(EVIDENCE["06"][0], json_key=["sign_convention"]),), "audit text review"),
        ("Do not transfer meaning between tables because two columns share a name.",
         (src(EVIDENCE["06"][0], json_key=["boundary_statements", "B3"]),), "audit text review"),
        ("Do not read scheduled or expected wording as a realized event.",
         (src(EVIDENCE["06"][0], json_key=["wording_classes", "SCHEDULED"]),), "audit text review"),
        ("Do not read the word Current as a statement made as of the application.",
         (src(EVIDENCE["06"][0], json_key=["wording_classes", "AS_OF_UNANCHORED"]),), "audit text review"),
        ("Do not infer outcome timing from the description of the label column.",
         (src(EVIDENCE["06"][0], json_key=["boundary_statements", "B6"]),), "audit text review"),
        ("Do not infer that two SK_ID_CURR values belong to the same person.",
         (src(EVIDENCE["06"][0], json_key=["constituents"]),), "audit text review"),
        ("Do not assign a meaning to NaN, to the value 0 or to 365243 without an authoritative source "
         "or an Owner decision.",
         (src("docs/04-khao-sat-pos-card.md", heading="## 8. Ngữ nghĩa `NaN` — `[CHƯA XÁC ĐỊNH]`"),),
         "audit text review"),
        ("Do not infer the origin of SK_ID_CURR values absent from application_train.",
         (src(EVIDENCE["02"][0], json_key=["K", "K6b_mo_coi_bureau_khong_co_o_application_train"]),),
         "audit text review"),
        ("Do not read per-customer K5 counts as distributions over application_train customers.",
         (src(EVIDENCE["02"][0], json_key=["K", "K5b_khoan_vay_moi_khach"]),), "audit text review"),
        ("Do not read a structural finding of M-3 to M-6 as data corruption or a semantic error.",
         (src(CONTRACT_REL, heading="## 11. Semantics of structural findings"),), "audit text review"),
        ("Do not rank columns by importance; important business columns are not defined.",
         (src(ROADMAP_REL, text=DCL2_ANCHOR[1]),), "audit text review"),
    ),
    "D": (
        ("Raw integrity against the committed checksums, before and after each run.",
         (src("data/raw/CHECKSUMS.txt"),), "run verify_raw_data()"),
        ("The key uniqueness each piece of PHASE 2 code relies on.",
         (src(EVIDENCE["03"][0], json_key=["bang", "previous_application", "F"]),
          src(EVIDENCE["04"][0], json_key=["bang", "POS_CASH_balance", "F"])),
         "re-measure the key on the data the code reads"),
        ("The dictionary name fixes applied when descriptions are joined to columns.",
         (src("src/loading.py", text="DICTIONARY_NAME_FIXES = {"),), "apply src/loading.py, then check"),
        ("Coverage after every join, through the feature-coverage gate.",
         (src(ROADMAP_REL, text="Cổng đếm feature coverage"),), "count predictors per branch"),
        ("Every PHASE 1 number that PHASE 2 code consumes, by SHA-256 pin or re-measurement.",
         (src(JOURNAL_REL, heading="### Thống kê EDA không tự thành tham số"),),
         "pin or re-measure; never copy a number by hand"),
        ("Split integrity after the split is created.",
         (src(DECISIONS_REL, heading="## DEC-041 — Tách dữ liệu 20/80 và 5-fold Stratified CV"),),
         "check the proportions, the folds and the seed"),
    ),
    "E": (
        ("The leakage threshold and the preserved discrepancy about the PHASE in which it is set.",
         (src(SCOPE_REL, text=DCL1_ANCHORS[2][1]),), "carry-forward item CF-THRESHOLD"),
        ("Handling of the value 365243.",
         (src(EVIDENCE["06"][0], json_key=["value_365243_status"]),), "carry-forward item CF-365243"),
        ("N2, as a structural check before the split.",
         (src(EVIDENCE["06"][0], json_key=["deferred"]),), "carry-forward item CF-N2"),
        ("The same-person question for the split.",
         (src(EVIDENCE["06"][0], json_key=["constituents"]),), "carry-forward item CF-SAME-PERSON"),
        ("The format of the feature-level leakage audit record for SIGNAL_NOT_EXCLUDED columns.",
         (src(CONTRACT_REL, heading="## 15. Leakage handoff rules"),), "an Owner-approved template"),
        ("Important business columns, if the concept is needed.",
         (src(ROADMAP_REL, text=DCL2_ANCHOR[1]),), "carry-forward item CF-DCL-2"),
        ("Strategies for NaN and for negative values of credit_card_balance money columns.",
         (src("docs/04-khao-sat-pos-card.md", heading="## 12. Hạn chế và bàn giao"),),
         "an Owner decision per strategy"),
        ("Any structural finding of M-3 to M-6.",
         (src(CONTRACT_REL, heading="## 11. Semantics of structural findings"),), "Owner review packet"),
        ("Any new DEC.",
         (src(DECISIONS_REL, heading="## DEC-048 — Cách ghi dải điểm thực tế trong danh sách chưa chốt"),),
         "decision log count"),
    ),
}

# --------------------------------------------------------------------------
# Errors
# --------------------------------------------------------------------------


class StopCondition(RuntimeError):
    """A stop condition of the contract: execution stops and reports to the Owner."""


class GuardError(RuntimeError):
    """The runtime read guard refused a read."""


class AnchorError(RuntimeError):
    """A harvest or declared anchor is missing or not deterministically parseable."""


# --------------------------------------------------------------------------
# Sources
# --------------------------------------------------------------------------


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def git_bytes(*args: str) -> bytes:
    return subprocess.run(("git", *args), cwd=PROJECT_ROOT, capture_output=True, check=True).stdout


def blob_sha1(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode() + NUL + data).hexdigest()


class Context:
    """All reads go through here; the mutation harness supplies in-memory overrides."""

    def __init__(self, overrides=None, worktree=None, frames=None, read_log=None, integrity=None):
        self.overrides = dict(overrides or {})
        self.worktree = dict(worktree or {})
        self.frames = frames if frames is not None else {}
        self.read_log = read_log if read_log is not None else []
        self.integrity_cache = integrity if integrity is not None else {}
        self.json_cache = {}

    def bytes(self, rel: str) -> bytes:
        if rel in self.overrides:
            return self.overrides[rel].encode("utf-8")
        if rel == JOURNAL_REL:
            return git_bytes("show", f"{BASE_COMMIT}:{rel}")
        return (PROJECT_ROOT / rel).read_bytes()

    def text(self, rel: str) -> str:
        return self.bytes(rel).decode("utf-8")

    def json(self, rel: str):
        if rel not in self.json_cache:
            self.json_cache[rel] = json.loads(self.text(rel))
        return self.json_cache[rel]

    def evidence(self, eid: str):
        return self.json(EVIDENCE[eid][0])

    def worktree_bytes(self, rel: str) -> bytes:
        if rel in self.worktree:
            return self.worktree[rel]
        return (PROJECT_ROOT / rel).read_bytes()

    def raw(self, name: str) -> pd.DataFrame:
        if name not in self.frames:
            self.frames[name] = read_raw(name, self.read_log)
        return self.frames[name]

    def integrity(self, moment: str) -> list:
        if moment not in self.integrity_cache:
            self.integrity_cache[moment] = verify_raw_data()
        return self.integrity_cache[moment]


def resolve_key(doc, path):
    node = doc
    for part in path:
        if isinstance(node, dict) and part in node:
            node = node[part]
        else:
            raise KeyError(".".join(str(p) for p in path))
    return node


def key_text(path) -> str:
    return ".".join(f'"{p}"' if "." in str(p) else str(p) for p in path)


# --------------------------------------------------------------------------
# Raw reads - the only read_csv call site
# --------------------------------------------------------------------------


def guard_spec(name: str, spec: dict) -> None:
    """Pre-read guard: refuses a spec without a literal column list or holding the label column."""
    cols = spec.get("usecols")
    if not isinstance(cols, list) or not cols or not all(isinstance(c, str) for c in cols):
        raise GuardError(f"{name}: usecols must be a non-empty list of column names")
    if LABEL_COLUMN in cols:
        raise GuardError(f"{name}: the label column is never read")


def read_raw(name: str, log: list) -> pd.DataFrame:
    spec = READ_REGISTRY[name]
    guard_spec(name, spec)
    frame = pd.read_csv(DATA_RAW / name, usecols=spec["usecols"], encoding=spec["encoding"],
                        low_memory=False)
    returned = sorted(str(c) for c in frame.columns)
    if returned != sorted(spec["usecols"]) or LABEL_COLUMN in frame.columns:
        raise GuardError(f"{name}: returned columns {returned} differ from the registry")
    log.append({"file": name, "columns": returned})
    return frame


def boundary_listing() -> list:
    """Names of the files under the split/processed/artifact directories; contents are never read."""
    out = []
    for base in (DATA_INTERIM, DATA_PROCESSED, ARTIFACTS_DIR):
        for dirpath, dirnames, filenames in os.walk(base):
            dirnames.sort()
            for fname in sorted(filenames):
                out.append(str((Path(dirpath) / fname).relative_to(PROJECT_ROOT)))
    return sorted(out)


# --------------------------------------------------------------------------
# Markdown helpers
# --------------------------------------------------------------------------


def md_cells(line: str) -> list:
    parts = re.split(r"(?<!\\)\|", line)
    return [p.strip() for p in parts[1:-1]]


def md_table_after(text: str, heading: str, header: str) -> list:
    lines = text.split("\n")
    hits = [i for i, line in enumerate(lines) if line.rstrip() == heading]
    if len(hits) != 1:
        raise AnchorError(f"heading {heading!r} found {len(hits)} times")
    i = hits[0] + 1
    while i < len(lines) and not lines[i].startswith("|"):
        if lines[i].startswith("#"):
            raise AnchorError(f"no table under {heading!r}")
        i += 1
    if i >= len(lines) or lines[i] != header:
        raise AnchorError(f"header {header!r} not found under {heading!r}")
    if i + 1 >= len(lines) or not lines[i + 1].startswith("|---"):
        raise AnchorError(f"no separator row under {heading!r}")
    width = len(md_cells(header))
    rows = []
    j = i + 2
    while j < len(lines) and lines[j].startswith("|"):
        cells = md_cells(lines[j])
        if len(cells) != width:
            raise AnchorError(f"row {j + 1} under {heading!r} has {len(cells)} cells")
        rows.append(cells)
        j += 1
    return rows


def cell(value) -> str:
    text = str(value).replace("\n", " ")
    return re.sub(r"(?<!\\)\|", r"\\|", text)


# --------------------------------------------------------------------------
# Dictionary reconciliation (contract section 12)
# --------------------------------------------------------------------------

DICT_MD_HEADER = "| Table | Column | Official Description | Dictionary Source | Raw Schema Status | Notes |"
LABEL_TO_TABLE = {"application_{train|test}.csv": "application_train.csv"}


def rule_a(text: str) -> str:
    """Rule (a), OD-DR8: U+0085 with any immediately adjacent whitespace becomes one ASCII space."""
    return NEL_RUN.sub(" ", text)


def parse_dictionary_md(text: str) -> dict:
    lines = text.split("\n")
    starts = [i for i, line in enumerate(lines) if line.startswith("## 7. ")]
    ends = [i for i, line in enumerate(lines) if line.startswith("## 8. ")]
    if len(starts) != 1 or len(ends) != 1:
        raise AnchorError("dictionary sections 7 and 8 not found exactly once")
    rows = {}
    in_table = False
    for line in lines[starts[0]:ends[0]]:
        if line == DICT_MD_HEADER:
            in_table = True
            continue
        if in_table and line.startswith("|---"):
            continue
        if in_table and line.startswith("|"):
            cells = md_cells(line)
            if len(cells) != 6:
                raise AnchorError(f"dictionary row with {len(cells)} cells")
            match = re.fullmatch(r"`(.+)` #(\d+)", cells[3])
            if not match:
                raise AnchorError(f"dictionary source cell {cells[3]!r}")
            label = match.group(1).replace("\\|", "|")
            key = (label, int(match.group(2)))
            if key in rows:
                raise AnchorError(f"duplicate dictionary source {key}")
            rows[key] = {"table": cells[0].strip("`"), "column": cells[1].strip("`"),
                         "description": cells[2].replace("\\|", "|").strip(),
                         "status": cells[4], "notes": cells[5]}
        elif in_table:
            in_table = False
    return rows


def reconcile_dictionary(ctx: Context) -> dict:
    frame = ctx.raw(DICT_FILE)
    md = parse_dictionary_md(ctx.text(DICTIONARY_REL))
    raw = {}
    for rec in frame.to_dict("records"):
        key = (str(rec["Table"]), int(rec["Unnamed: 0"]))
        special = rec["Special"]
        raw[key] = {"row": str(rec["Row"]), "description": str(rec["Description"]),
                    "special": None if (isinstance(special, float) and math.isnan(special)) else str(special)}
    keys = sorted({**raw, **md}.keys())
    counts = {"table": 0, "fix": 0, "desc": 0, "rule_a": 0, "special": 0, "dict_only": 0, "matched": 0}
    per_table = {s: 0 for s in SHORTS}
    mismatches, rule_a_records = [], []
    for key in keys:
        r, m = raw.get(key), md.get(key)
        label = f"{key[0]} #{key[1]}"
        if r is None or m is None:
            mismatches.append({"record": label, "failed": ["present on one side only"]})
            continue
        failed = []
        table = LABEL_TO_TABLE.get(key[0], key[0])
        if table in SHORT_OF:
            per_table[SHORT_OF[table]] += 1
        if m["table"] == table:
            counts["table"] += 1
        else:
            failed.append("DR-2 table")
        fixed = DICTIONARY_NAME_FIXES.get(r["row"], r["row"])
        if m["column"] != fixed:
            failed.append("DR-3 column")
        elif r["row"] in DICTIONARY_NAME_FIXES:
            counts["fix"] += 1
        if m["status"] == "DICTIONARY_ONLY" and m["column"] in DICTIONARY_PHANTOM_COLUMNS:
            counts["dict_only"] += 1
        if m["status"] == "MATCHED":
            counts["matched"] += 1
        needs_a = NEL in r["description"]
        if rule_a(r["description"]).strip() == m["description"]:
            counts["desc"] += 1
            if needs_a:
                counts["rule_a"] += 1
                rule_a_records.append(label)
        else:
            failed.append("DR-5 description")
        if r["special"] is not None and "; " in r["special"]:
            raise StopCondition(f"{label}: Special contains the segment separator")
        segments = [] if m["notes"] == "—" else m["notes"].split("; ")
        specials = [s for s in segments if s.startswith("Special: ")]
        expected = [] if r["special"] is None else ["Special: " + rule_a(r["special"]).strip()]
        if specials == expected:
            counts["special"] += 1
        else:
            failed.append("DR-7 special")
        if failed:
            mismatches.append({"record": label, "failed": failed})
    return {"raw_count": len(raw), "md_count": len(md), "per_table": per_table, "counts": counts,
            "mismatches": mismatches, "rule_a_records": rule_a_records,
            "labels": sorted({k[0]: True for k in raw}.keys()), "raw": raw}


# --------------------------------------------------------------------------
# Key measurements (contract section 10) - key columns only
# --------------------------------------------------------------------------


def curr_by_prev(frame: pd.DataFrame):
    pairs = pd.MultiIndex.from_arrays(
        [frame["SK_ID_PREV"].to_numpy(), frame["SK_ID_CURR"].to_numpy()]).unique()
    return pairs, pd.Series(pairs.get_level_values(1), index=pairs.get_level_values(0))


def key_measurements(ctx: Context) -> dict:
    app = ctx.raw(APP_FILE)
    bur = ctx.raw(TABLE_OF["BUR"])
    bb = ctx.raw(TABLE_OF["BB"])
    prev = ctx.raw(TABLE_OF["PREV"])
    pos = ctx.raw(TABLE_OF["POS"])
    card = ctx.raw(TABLE_OF["CARD"])

    u = pd.Index(app["SK_ID_CURR"].unique())
    b = pd.Index(bur["SK_ID_CURR"].unique())
    bb_ids = pd.Index(bb["SK_ID_BUREAU"].unique())
    r = pd.Index(bur.loc[bur["SK_ID_BUREAU"].isin(bb_ids), "SK_ID_CURR"].unique())
    out = {
        "U.rows": int(len(app)), "U.distinct": int(len(u)),
        "M-1": int(len(b.intersection(u))), "M-1.B": int(len(b)), "M-1.B_minus_U": int(len(b.difference(u))),
        "M-2": int(len(r.intersection(u))), "M-2.R": int(len(r)), "M-2.R_minus_U": int(len(r.difference(u))),
    }

    pv = pd.Index(prev["SK_ID_PREV"].unique())
    out["P-1.rows"], out["P-1.distinct"] = int(len(prev)), int(len(pv))
    prev_map = pd.Series(prev["SK_ID_CURR"].to_numpy(), index=prev["SK_ID_PREV"].to_numpy())
    for mid, pid, cmp_id, frame, short in (("M-3", "P-2", "M-5", pos, "POS"),
                                           ("M-4", "P-3", "M-6", card, "CARD")):
        ids = pd.Index(frame["SK_ID_PREV"].unique())
        out[mid] = int(len(ids.difference(pv)))
        matched = ids.intersection(pv).sort_values()
        out[f"{mid}.matched"] = int(len(matched))
        pairs, mapping = curr_by_prev(frame)
        out[f"{pid}.pairs"], out[f"{pid}.distinct"] = int(len(pairs)), int(len(ids))
        preconditions = out["P-1.rows"] == out["P-1.distinct"] and len(pairs) == len(ids)
        if preconditions and len(matched):
            left = mapping.reindex(matched).to_numpy()
            right = prev_map.reindex(matched).to_numpy()
            out[cmp_id] = int(np.count_nonzero(left != right))
        else:
            out[cmp_id] = None
        out[f"{cmp_id}.compared"] = int(len(matched))
    return out


# --------------------------------------------------------------------------
# Records and formulas
# --------------------------------------------------------------------------


def expr_ref(rid: str) -> dict:
    return {"op": "ref", "ref": rid}


def expr_op(op: str, *args: dict) -> dict:
    return {"op": op, "args": list(args)}


def expr_text(expr: dict) -> str:
    op = expr["op"]
    if op == "ref":
        return expr["ref"]
    if op == "add":
        return " + ".join(expr_text(a) for a in expr["args"])
    if op == "sub":
        return " - ".join(expr_text(a) for a in expr["args"])
    if op == "div":
        return " / ".join(expr_text(a) for a in expr["args"])
    where = ", ".join(f"{k} = {json.dumps(v)}" for k, v in sorted(expr.get("where", {}).items()))
    suffix = f" where {where}" if where else ""
    if op == "count":
        return f"count({expr['ref']}{suffix})"
    if op == "count_distinct":
        return f"count_distinct({expr['ref']} by {', '.join(expr['fields'])}{suffix})"
    raise ValueError(op)


def expr_refs(expr: dict) -> list:
    if expr["op"] == "ref" or "ref" in expr:
        return [expr["ref"]]
    out = []
    for a in expr.get("args", []):
        out.extend(expr_refs(a))
    return out


def expr_literal_free(expr) -> bool:
    if not isinstance(expr, dict) or "lit" in expr:
        return False
    for key, value in expr.items():
        if key == "args":
            if not all(expr_literal_free(a) for a in value):
                return False
        elif key == "where":
            if not all(isinstance(v, (str, bool)) for v in value.values()):
                return False
        elif key not in ("op", "ref", "fields"):
            return False
    return True


def evaluate(expr: dict, values: dict, lists: dict):
    op = expr["op"]
    if op == "ref":
        return values[expr["ref"]]
    if op == "add":
        total = 0
        for a in expr["args"]:
            total += evaluate(a, values, lists)
        return total
    if op == "sub":
        return evaluate(expr["args"][0], values, lists) - evaluate(expr["args"][1], values, lists)
    if op == "div":
        return evaluate(expr["args"][0], values, lists) / evaluate(expr["args"][1], values, lists)
    rows = [row for row in lists[expr["ref"]]
            if all(row.get(k) == v for k, v in expr.get("where", {}).items())]
    if op == "count":
        return len(rows)
    if op == "count_distinct":
        return len({tuple(row.get(f) for f in expr["fields"]): True for row in rows})
    raise ValueError(op)


def operand_specs() -> dict:
    """REUSED operands: id -> (evidence id, key path, definition, kind)."""
    specs = {
        "A_N": ("01", ("F", "id_phan_biet"), "distinct SK_ID_CURR of application_train", "scalar"),
        "B_K3": ("02", ("K", "K3_cardinality", "bureau.SK_ID_CURR_phan_biet"),
                 "distinct SK_ID_CURR of bureau", "scalar"),
        "B_K6b": ("02", ("K", "K6b_mo_coi_bureau_khong_co_o_application_train"),
                  "distinct SK_ID_CURR of bureau absent from application_train", "scalar"),
        "B_K8a_HIST": ("02", ("K", "K8_do_phu", "K8a_truc_tiep_bureau"),
                       "historical K8a; code-level definition: distinct SK_ID_CURR of bureau, no "
                       "intersection with application_train (scripts/khao_sat_bureau.py:138)", "scalar"),
        "B_K8b_HIST": ("02", ("K", "K8_do_phu", "K8b_gian_tiep_bureau_balance_qua_bureau"),
                       "historical K8b; code-level definition: distinct SK_ID_CURR of bureau rows whose "
                       "SK_ID_BUREAU occurs in bureau_balance (scripts/khao_sat_bureau.py:134-137)",
                       "scalar"),
        "B_K6a": ("02", ("K", "K6a_mo_coi_bureau_balance_khong_co_o_bureau"),
                  "distinct SK_ID_BUREAU of bureau_balance absent from bureau", "scalar"),
        "B_K7a": ("02", ("K", "K7a_bureau_khong_co_thang_nao"),
                  "distinct SK_ID_BUREAU of bureau without any month", "scalar"),
        "B_SKB": ("02", ("K", "K3_cardinality", "bureau.SK_ID_BUREAU_phan_biet"),
                  "distinct SK_ID_BUREAU of bureau", "scalar"),
        "BB_SKB": ("02", ("K", "K3_cardinality", "bureau_balance.SK_ID_BUREAU_phan_biet"),
                   "distinct SK_ID_BUREAU of bureau_balance", "scalar"),
        "P_K3": ("03", ("K", "K3_cardinality", "previous_application.SK_ID_CURR_phan_biet"),
                 "distinct SK_ID_CURR of previous_application", "scalar"),
        "P_K6b": ("03", ("K", "K6b_mo_coi_khach", "previous_application_khong_co_o_application_train"),
                  "distinct SK_ID_CURR of previous_application absent from application_train", "scalar"),
        "P_K8": ("03", ("K", "K8_do_phu", "K8a_previous_application"),
                 "application_train customers present in previous_application "
                 "(scripts/khao_sat_previous.py:234)", "scalar"),
        "P_K8_RATIO": ("03", ("K", "K8_do_phu", "K8a_ty_le"), "P_K8 over the application_train customers",
                       "ratio"),
        "P_K7a": ("03", ("K", "K7a_previous_khong_co_lan_tra_nao"),
                  "distinct SK_ID_PREV of previous_application without any payment record", "scalar"),
        "I_K3": ("03", ("K", "K3_cardinality", "installments_payments.SK_ID_CURR_phan_biet"),
                 "distinct SK_ID_CURR of installments_payments", "scalar"),
        "I_K6b": ("03", ("K", "K6b_mo_coi_khach", "installments_payments_khong_co_o_application_train"),
                  "distinct SK_ID_CURR of installments_payments absent from application_train", "scalar"),
        "I_K8": ("03", ("K", "K8_do_phu", "K8b_installments_payments"),
                 "application_train customers present in installments_payments "
                 "(scripts/khao_sat_previous.py:235)", "scalar"),
        "I_K8_RATIO": ("03", ("K", "K8_do_phu", "K8b_ty_le"), "I_K8 over the application_train customers",
                       "ratio"),
        "I_K6a": ("03", ("K", "K6a_mo_coi_installments_khong_co_o_previous"),
                  "distinct SK_ID_PREV of installments_payments absent from previous_application",
                  "scalar"),
        "I_PREV_K3": ("03", ("K", "K3_cardinality", "installments_payments.SK_ID_PREV_phan_biet"),
                      "distinct SK_ID_PREV of installments_payments", "scalar"),
        "I_K9_MISMATCH": ("03", ("K", "K9_nhat_quan_tham_chieu", "so_cap_SK_ID_CURR_lech_nhau"),
                          "matched SK_ID_PREV pairs with differing SK_ID_CURR, installments vs "
                          "previous_application", "scalar"),
        "PV_K3": ("03", ("K", "K3_cardinality", "previous_application.SK_ID_PREV_phan_biet"),
                  "distinct SK_ID_PREV of previous_application", "scalar"),
        "PC_K3": ("04", ("K", "K3_cardinality", "POS_CASH_balance.SK_ID_CURR_phan_biet"),
                  "distinct SK_ID_CURR of POS_CASH_balance", "scalar"),
        "PC_K6": ("04", ("K", "K6_mo_coi_khach", "POS_CASH_balance_khong_co_o_application_train"),
                  "distinct SK_ID_CURR of POS_CASH_balance absent from application_train", "scalar"),
        "PC_K8": ("04", ("K", "K8_do_phu", "K8a_POS_CASH_balance"),
                  "application_train customers present in POS_CASH_balance "
                  "(scripts/khao_sat_pos_card.py:467)", "scalar"),
        "PC_K8_RATIO": ("04", ("K", "K8_do_phu", "K8a_ty_le"), "PC_K8 over the application_train customers",
                        "ratio"),
        "PC_PREV_K3": ("04", ("K", "K3_cardinality", "POS_CASH_balance.SK_ID_PREV_phan_biet"),
                       "distinct SK_ID_PREV of POS_CASH_balance", "scalar"),
        "PC_PAIRS": ("04", ("bang", "POS_CASH_balance", "F", "so_to_hop_khoa_phan_biet"),
                     "distinct (SK_ID_CURR, SK_ID_PREV) pairs of POS_CASH_balance", "scalar"),
        "CC_K3": ("04", ("K", "K3_cardinality", "credit_card_balance.SK_ID_CURR_phan_biet"),
                  "distinct SK_ID_CURR of credit_card_balance", "scalar"),
        "CC_K6": ("04", ("K", "K6_mo_coi_khach", "credit_card_balance_khong_co_o_application_train"),
                  "distinct SK_ID_CURR of credit_card_balance absent from application_train", "scalar"),
        "CC_K8": ("04", ("K", "K8_do_phu", "K8b_credit_card_balance"),
                  "application_train customers present in credit_card_balance "
                  "(scripts/khao_sat_pos_card.py:468)", "scalar"),
        "CC_K8_RATIO": ("04", ("K", "K8_do_phu", "K8b_ty_le"), "CC_K8 over the application_train customers",
                        "ratio"),
        "CC_PREV_K3": ("04", ("K", "K3_cardinality", "credit_card_balance.SK_ID_PREV_phan_biet"),
                       "distinct SK_ID_PREV of credit_card_balance", "scalar"),
        "CC_PAIRS": ("04", ("bang", "credit_card_balance", "F", "so_to_hop_khoa_phan_biet"),
                     "distinct (SK_ID_CURR, SK_ID_PREV) pairs of credit_card_balance", "scalar"),
        "PC_CC_CURR_BOTH": ("04", ("K", "K9b_chong_lan_SK_ID_CURR", "ca_hai"),
                            "SK_ID_CURR present in both POS_CASH_balance and credit_card_balance", "scalar"),
        "PC_CC_PREV_BOTH": ("04", ("K", "K9a_chong_lan_SK_ID_PREV", "ca_hai"),
                            "SK_ID_PREV present in both POS_CASH_balance and credit_card_balance", "scalar"),
        "G_CARD_NEG": ("04", ("gia_tri_am_card", "so_muc"),
                       "inventory items for negative values in credit_card_balance money columns",
                       "scalar"),
        "E05_INVENTORY": ("05", ("inventory",), "the STEP 1.6 classification of the dictionary entries",
                          "list"),
        "E06_CONSTITUENTS": ("06", ("constituents",), "the STEP 1.7 assessment units", "list"),
        "E06_ASSESSMENTS": ("06", ("assessments",), "the STEP 1.7 dimension assessments", "list"),
        "E06_SUMMARIES": ("06", ("candidate_summaries",), "the STEP 1.7 candidate summaries", "list"),
    }
    for short in SHORTS:
        table = TABLE_OF[short]
        eid = EVIDENCE_OF[short]
        base = () if short == "APP" else ("bang", table.removesuffix(".csv"))
        specs[f"ROWS_{short}"] = (eid, base + ("A", "so_dong"), f"rows of {table}", "scalar")
        specs[f"SC_{short}"] = (eid, base + ("A", "so_cot"), f"raw columns of {table}", "scalar")
        specs[f"SCHEMA_{short}"] = (eid, base + ("A", "cot_theo_thu_tu"), f"raw column names of {table}",
                                    "list")
        specs[f"G_{short}"] = (eid, base + ("G", "so_muc"), f"anomaly inventory items of {table}", "scalar")
    for dim in DIMENSIONS_17:
        for status in STATUSES:
            specs[f"S_{dim}_{status}"] = ("06", ("status_counts", dim, status),
                                          f"{dim} dimension assessments with status {status}", "scalar")
    return specs


def list_digest(value) -> str:
    return sha256_bytes(json.dumps(value, sort_keys=True, ensure_ascii=False).encode("utf-8"))


def make_record(rid, value, cls, source, definition, population, reusable="DESCRIPTIVE_CONTEXT_ONLY",
                note="", unit="count", kind="scalar", formula=None, check=None) -> dict:
    rec = {"id": rid, "value": value, "class": cls, "source": source, "definition": definition,
           "population": population, "reusable_in_phase2": reusable, "note": note, "unit": unit,
           "kind": kind}
    if formula is not None:
        rec["formula"] = {"expr": formula, "text": expr_text(formula)}
        rec["operands"] = expr_refs(formula)
    if check is not None:
        rec["check"] = check
    return rec


def operand_records(ctx: Context) -> dict:
    out = {}
    for rid, (eid, path, definition, kind) in operand_specs().items():
        value = resolve_key(ctx.evidence(eid), path)
        file, commit, _ = EVIDENCE[eid]
        source = {"file": file, "commit": commit, "key": key_text(path)}
        if kind == "list":
            out[rid] = make_record(rid, list_digest(value), "REUSED", source, definition,
                                   "the committed list", kind="list", unit="sha256")
        else:
            reusable = "NOT_REUSABLE" if rid.endswith("_HIST") else "DESCRIPTIVE_CONTEXT_ONLY"
            note = "historical value; definition incorrect (erratum)" if rid.endswith("_HIST") else ""
            out[rid] = make_record(rid, value, "REUSED", source, definition, "as committed",
                                   reusable=reusable, note=note, unit="ratio" if kind == "ratio" else "count")
    return out


def list_operands(ctx: Context) -> dict:
    return {rid: resolve_key(ctx.evidence(eid), path)
            for rid, (eid, path, _, kind) in operand_specs().items() if kind == "list"}


NEW_DEFINITIONS = {
    "M-1": ("len(B ∩ U): application_train customers present in bureau", (1, 2)),
    "M-1.B": ("len(B): distinct SK_ID_CURR of bureau", (2,)),
    "M-1.B_minus_U": ("len(B \\ U): distinct SK_ID_CURR of bureau absent from application_train", (1, 2)),
    "M-2": ("len(R ∩ U): application_train customers reached from bureau_balance through bureau",
            (1, 2, 3)),
    "M-2.R": ("len(R): distinct SK_ID_CURR of bureau rows whose SK_ID_BUREAU occurs in bureau_balance",
              (2, 3)),
    "M-2.R_minus_U": ("len(R \\ U): customers of the route absent from application_train", (1, 2, 3)),
    "M-3": ("len(PP \\ PV): POS SK_ID_PREV absent from previous_application", (4, 5)),
    "M-3.matched": ("len(PP ∩ PV): POS SK_ID_PREV present in previous_application", (4, 5)),
    "M-4": ("len(CP \\ PV): CARD SK_ID_PREV absent from previous_application", (4, 6)),
    "M-4.matched": ("len(CP ∩ PV): CARD SK_ID_PREV present in previous_application", (4, 6)),
    "M-5": ("matched POS SK_ID_PREV whose POS SK_ID_CURR differs from previous_application", (4, 5)),
    "M-5.compared": ("matched POS SK_ID_PREV compared", (4, 5)),
    "M-6": ("matched CARD SK_ID_PREV whose CARD SK_ID_CURR differs from previous_application", (4, 6)),
    "M-6.compared": ("matched CARD SK_ID_PREV compared", (4, 6)),
    "P-1.rows": ("rows of previous_application in this run", (4,)),
    "P-1.distinct": ("distinct SK_ID_PREV of previous_application in this run", (4,)),
    "P-2.pairs": ("distinct (SK_ID_PREV, SK_ID_CURR) pairs of POS_CASH_balance in this run", (5,)),
    "P-2.distinct": ("distinct SK_ID_PREV of POS_CASH_balance in this run", (5,)),
    "P-3.pairs": ("distinct (SK_ID_PREV, SK_ID_CURR) pairs of credit_card_balance in this run", (6,)),
    "P-3.distinct": ("distinct SK_ID_PREV of credit_card_balance in this run", (6,)),
}
RAW_ORDER = (DICT_FILE, APP_FILE, TABLE_OF["BUR"], TABLE_OF["BB"], TABLE_OF["PREV"], TABLE_OF["POS"],
             TABLE_OF["CARD"])


def new_records(km: dict, dr: dict, integrity: dict) -> dict:
    out = {}
    for rid, (definition, reads) in NEW_DEFINITIONS.items():
        files = [RAW_ORDER[i] for i in reads]
        source = {"raw_files": files, "usecols": {f: READ_REGISTRY[f]["usecols"] for f in files},
                  "operation": "pandas.Index set algebra on key columns"}
        value = km[rid]
        note = "NOT_APPLICABLE: no matched SK_ID_PREV" if value is None else ""
        out[rid] = make_record(rid, value, "NEW", source, definition, "all rows of the raw files read",
                               note=note)
    dsource = {"raw_files": [DICT_FILE, DICTIONARY_REL],
               "usecols": {DICT_FILE: READ_REGISTRY[DICT_FILE]["usecols"]},
               "operation": "record-by-record reconciliation, contract section 12"}
    c = dr["counts"]
    dr_values = {
        "DR-1": (dr["raw_count"], "records of the raw dictionary"),
        "DR-1.md": (dr["md_count"], "records of the Markdown dictionary"),
        "DR-2": (c["table"], "records whose Markdown table equals the mapped raw label"),
        "DR-3": (c["fix"], "records whose raw Row needed a name fix and matches the Markdown column"),
        "DR-4": (c["dict_only"], "records DICTIONARY_ONLY and in DICTIONARY_PHANTOM_COLUMNS"),
        "DR-4.matched": (c["matched"], "records with Raw Schema Status MATCHED"),
        "DR-5": (c["desc"], "records whose description matches under the closed normalisation set"),
        "DR-6": (c["rule_a"], "records whose match needed rule (a)"),
        "DR-7": (c["special"], "records whose Special matches the Notes segment"),
        "DR-8": (len(dr["mismatches"]), "mismatching records"),
    }
    for short in SHORTS:
        dr_values[f"DR-1.{short}"] = (dr["per_table"][short], f"raw dictionary records of {TABLE_OF[short]}")
    for rid, (value, definition) in dr_values.items():
        out[rid] = make_record(rid, value, "NEW", dsource, definition, "all dictionary records")
    for rid, moment in (("RI-1", "before"), ("RI-2", "after")):
        out[rid] = make_record(rid, integrity[moment], "NEW",
                               {"raw_files": ["data/raw/CHECKSUMS.txt"], "operation": "verify_raw_data()"},
                               f"raw files passing the integrity check {moment} the reads",
                               "the eight raw files")
    return out


def derived_records() -> dict:
    out = {}

    def add(rid, formula, definition, check=None, unit="count"):
        out[rid] = make_record(rid, None, "DERIVED CALCULATION", {"formula_over": "operand IDs"},
                               definition, "as the operands", formula=formula, check=check, unit=unit)

    r, op = expr_ref, expr_op
    add("X-1", op("sub", r("B_K3"), r("B_K6b")), "bureau customers minus those absent from "
        "application_train", {"equals": "M-1"})
    add("X-2", op("sub", r("P_K3"), r("P_K6b")), "cross-check of P_K8", {"equals": "P_K8"})
    add("X-3", op("sub", r("I_K3"), r("I_K6b")), "cross-check of I_K8", {"equals": "I_K8"})
    add("X-4", op("sub", r("PC_K3"), r("PC_K6")), "cross-check of PC_K8", {"equals": "PC_K8"})
    add("X-5", op("sub", r("CC_K3"), r("CC_K6")), "cross-check of CC_K8", {"equals": "CC_K8"})
    add("X-6", op("sub", r("M-2.R"), r("B_K8b_HIST")), "NEW route size minus the historical K8b value",
        {"equals_zero": True})
    add("X-7", op("add", r("M-3.matched"), r("M-3")), "matched plus absent POS SK_ID_PREV",
        {"equals": "PC_PREV_K3"})
    add("X-8", op("add", r("M-4.matched"), r("M-4")), "matched plus absent CARD SK_ID_PREV",
        {"equals": "CC_PREV_K3"})
    add("DV-1", op("div", r("M-1"), r("A_N")), "bureau customer coverage ratio", unit="ratio")
    add("DV-2", op("div", r("M-2"), r("A_N")), "bureau_balance customer coverage ratio", unit="ratio")
    add("DV-3", op("add", *(r(f"SC_{s}") for s in SHORTS)), "N_RAW: raw columns of the seven tables")
    add("DV-4", {"op": "count_distinct", "ref": "E06_CONSTITUENTS", "fields": ["table", "column"],
                 "where": {"column_set": False}}, "N_STATUS: physical columns with a STEP 1.7 status")
    add("DV-5", op("sub", r("DV-3"), r("DV-4")), "N_NO_STATUS: raw columns without a STEP 1.7 status")
    add("DV-6", {"op": "count", "ref": "E06_CONSTITUENTS"}, "STEP 1.7 assessment units")
    add("DV-7", {"op": "count", "ref": "E06_ASSESSMENTS"}, "STEP 1.7 dimension assessments")
    add("DV-8", {"op": "count", "ref": "E06_SUMMARIES"}, "STEP 1.7 candidate summaries")
    for rid, status in (("DV-9", "SIGNAL_OBSERVED"), ("DV-10", "SIGNAL_NOT_EXCLUDED"),
                        ("DV-11", "NO_SIGNAL_OBSERVED"), ("DV-12", "NOT_ASSESSABLE")):
        add(rid, op("add", *(r(f"S_{d}_{status}") for d in DIMENSIONS_17)),
            f"{status} dimension assessments, both dimensions")
    for short in SHORTS:
        table = TABLE_OF[short]
        for cls in TEMPORAL_CLASSES:
            add(f"DV-T.{short}.{cls.replace(' ', '_')}",
                {"op": "count", "ref": "E05_INVENTORY", "where": {"table": table, "classification": cls}},
                f"STEP 1.6 entries of {table} classified {cls}")
        add(f"DV-L.{short}", {"op": "count", "ref": "E06_CONSTITUENTS", "where": {"table": table}},
            f"STEP 1.7 assessment units of {table}")
    return out


def evaluate_derived(records: dict, lists: dict) -> None:
    values = {rid: rec["value"] for rid, rec in records.items() if rec["kind"] != "list"}
    for rid in sorted((k for k, v in records.items() if v["class"] == "DERIVED CALCULATION"),
                      key=lambda k: (k.startswith("DV-5"), k)):
        value = evaluate(records[rid]["formula"]["expr"], values, lists)
        records[rid]["value"] = value
        values[rid] = value


# --------------------------------------------------------------------------
# Harvest (contract section 14)
# --------------------------------------------------------------------------


def classify_destination(dest: str) -> str:
    if dest.strip() == "—":
        return "NO_DESTINATION"
    if "PHASE 2" in dest:
        return "CARRY_FORWARD"
    if "STEP 1.8" in dest:
        return "CONSUMED_BY_STEP_1_8"
    if re.search(r"STEP 1\.[0-7]\b", dest):
        return "CONSUMED_BY_EARLIER_STEP"
    raise AnchorError(f"destination cell {dest!r} matches no token rule")


def table_of_location(loc: str) -> str:
    for table in TABLES:
        if loc.startswith(table + "."):
            return SHORT_OF[table]
    raise AnchorError(f"location {loc!r} names no table")


def harvest(ctx: Context) -> list:
    records = []
    for hid, path, heading, header, dcol, tcol, tables, origin, category in HARVEST_TABLES:
        rows = md_table_after(ctx.text(path), heading, header)
        for k, cells in enumerate(rows, start=1):
            records.append({
                "id": f"{hid}.r{k}", "source_id": hid, "source": path, "anchor": f"{heading} · {header}",
                "first_cell": cells[0], "text": cells[tcol - 1], "destination": cells[dcol - 1],
                "classification": classify_destination(cells[dcol - 1]), "tables": list(tables),
                "origin": origin, "category": category, "kind": "table"})
    e05, e06 = ctx.evidence("05"), ctx.evidence("06")
    cons = {c["constituent_id"]: c for c in e06["constituents"]}
    cand = {c["candidate_id"]: c for c in e06["candidates"]}

    def cons_tables(ids):
        return sorted({SHORT_OF[cons[i]["table"]]: True for i in ids}.keys(), key=SHORTS.index)

    def add(rid, hid, text, tables, extra=None):
        src_meta = {h[0]: h for h in HARVEST_JSON}[hid]
        rec = {"id": rid, "source_id": hid, "source": EVIDENCE[src_meta[1]][0], "anchor": src_meta[2],
               "first_cell": rid.split(".", 1)[1], "text": text, "destination": "PHASE 2",
               "classification": "CARRY_FORWARD", "tables": tables, "origin": src_meta[3],
               "category": src_meta[4], "kind": "json"}
        rec.update(extra or {})
        records.append(rec)

    for d in e05["discrepancy_registry"]:
        tables = sorted({SHORT_OF[t]: True for t, _ in d["columns"]}.keys(), key=SHORTS.index)
        add(f"H-8.{d['code']}", "H-8", f"{d['code']} - {d['title']} ({d['resolution_status']})",
            tables or ["ALL"])
    locations = e05["value_365243"]["op3_locations"]
    add("H-9.365243", "H-9", f"365243 keeps the status {e06['value_365243_status']}",
        sorted({table_of_location(x): True for x in locations}.keys(), key=SHORTS.index))
    for uid, text in e06["unresolved"]["contract"]:
        add(f"H-10.{uid}", "H-10", f"{uid} - {text}", ["ALL"])
    for rec in e06["unresolved"]["build_recorded"]:
        add(f"H-11.{rec['reason']}", "H-11", f"{rec['reason']} - {rec['note']}",
            cons_tables(rec["constituents"]), {"constituents": sorted(rec["constituents"])})
    for s in e06["candidate_summaries"]:
        add(f"H-12.{s['summary_id']}", "H-12", s["phase2_question"],
            cons_tables(cand[s["candidate_id"]]["constituents"]))
    deferred = e06["deferred"]
    add(f"H-13.{deferred['item']}", "H-13", deferred["statement"], ["ALL"])
    for a in e06["assessments"]:
        status = a["leakage_assessment_status"]
        if status in ("SIGNAL_NOT_EXCLUDED", "NOT_ASSESSABLE"):
            add(f"H-14.{a['assessment_id']}", "H-14", f"{a['assessment_id']}: {status}",
                cons_tables([a["constituent_id"]]), {"status": status})
    return records


def declared_items(ctx: Context) -> list:
    out = []
    anchors = []
    for path, text in DCL1_ANCHORS:
        found = ctx.text(path).count(text)
        if found != 1:
            raise AnchorError(f"DCL-1 anchor in {path} found {found} times")
        anchors.append({"path": path, "text": text})
    out.append({"id": "DCL-1", "text": "leakage-threshold discrepancy between governance sources",
                "anchors": anchors, "tables": ["ALL"], "category": "GOVERNANCE"})
    path, text = DCL2_ANCHOR
    if ctx.text(path).count(text) != 1:
        raise AnchorError("DCL-2 anchor")
    out.append({"id": "DCL-2", "text": "important business columns are not defined",
                "anchors": [{"path": path, "text": text}], "tables": ["ALL"], "category": "GOVERNANCE"})
    for did, keys, text, category in (
            ("DCL-3", DCL3_KEYS, "orphan SK_ID_CURR in auxiliary tables; origin not investigated",
             "STRUCTURAL"),
            ("DCL-4", DCL4_KEYS, "per-customer K5 counts include IDs outside application_train",
             "STRUCTURAL")):
        anchors = []
        for eid, path_keys in keys:
            try:
                resolve_key(ctx.evidence(eid), path_keys)
            except KeyError as exc:
                raise AnchorError(f"{did} key {exc}") from exc
            anchors.append({"path": EVIDENCE[eid][0], "key": key_text(path_keys)})
        out.append({"id": did, "text": text, "anchors": anchors, "tables": ["ALL"], "category": category})
    ids = [c["constituent_id"] for c in ctx.evidence("06")["constituents"]]
    if DCL5_CONSTITUENT not in ids:
        raise AnchorError("DCL-5 constituent")
    out.append({"id": "DCL-5", "text": "same-person question for the PHASE 2 split",
                "anchors": [{"path": EVIDENCE["06"][0], "key": f"constituents[{DCL5_CONSTITUENT}]"}],
                "tables": ["APP"], "category": "STRUCTURAL"})
    return out


def item(cf_id, title, category, origin, tables, sources, texts, owner=False) -> dict:
    what, boundary, evidence_needed = texts
    return {"cf_id": cf_id, "title": title, "category": category, "origin_step": origin,
            "tables": tables, "source_records": sources, "what_is_unresolved": title,
            "why_unresolved": what, "phase2_boundary": boundary,
            "resolution_evidence_required": evidence_needed, "owner_decision_required": owner,
            "blocks_phase2_start": False, "concrete_reason": "", "owner_decision_id": "",
            "resolution_status": "UNRESOLVED"}


def union_tables(parts) -> list:
    merged = {}
    for tables in parts:
        for t in tables:
            merged[t] = True
    if "ALL" in merged:
        return ["ALL"]
    return sorted(merged.keys(), key=SHORTS.index)


def carry_forward(harvested: list, declared: list, km: dict) -> dict:
    by_id = {r["id"]: r for r in harvested}
    decl = {d["id"]: d for d in declared}
    used = {}
    items = []

    def member(source_id, key):
        if source_id == "DCL":
            return key
        if source_id in {h[0]: True for h in HARVEST_TABLES}:
            hits = [r["id"] for r in harvested if r["source_id"] == source_id and r["first_cell"] == key]
        else:
            hits = [f"{source_id}.{key}"] if f"{source_id}.{key}" in by_id else []
        if len(hits) != 1:
            raise AnchorError(f"group member {source_id} {key!r} found {len(hits)} times")
        if source_id != "DCL" and by_id[hits[0]]["classification"] != "CARRY_FORWARD":
            raise AnchorError(f"group member {hits[0]} is not CARRY_FORWARD")
        return hits[0]

    for cf_id, category, title, members in GROUPS:
        ids = [member(s, k) for s, k in members]
        for i in ids:
            used[i] = cf_id
        tables = union_tables((decl[i]["tables"] if i in decl else by_id[i]["tables"]) for i in ids)
        first = ids[0]
        origin = "STEP 1.8" if first in decl else by_id[first]["origin"]
        items.append(item(cf_id, title, category, origin, tables, sorted(ids), ITEM_TEXT["group"],
                          owner=cf_id in OWNER_DECISION_ITEMS))
    for cf_id, status, title in STATUS_GROUPS:
        ids = sorted(r["id"] for r in harvested if r["source_id"] == "H-14" and r.get("status") == status)
        for i in ids:
            used[i] = cf_id
        items.append(item(cf_id, title, "LEAKAGE", "STEP 1.7",
                          union_tables(by_id[i]["tables"] for i in ids), ids, ITEM_TEXT["status"]))
    cf_id, title = QUESTIONS_GROUP
    ids = sorted(r["id"] for r in harvested if r["source_id"] == "H-12")
    for i in ids:
        used[i] = cf_id
    items.append(item(cf_id, title, "LEAKAGE", "STEP 1.7", union_tables(by_id[i]["tables"] for i in ids),
                      ids, ITEM_TEXT["questions"]))
    consumed = []
    for rec in harvested:
        if rec["id"] in used:
            continue
        if rec["classification"] != "CARRY_FORWARD":
            consumed.append({"record_id": rec["id"], "classification": rec["classification"],
                             "text": rec["text"], "destination": rec["destination"]})
            continue
        texts = ITEM_TEXT["table"] if rec["kind"] == "table" else ITEM_TEXT[rec["source_id"]] \
            if rec["source_id"] in ITEM_TEXT else ITEM_TEXT["group"]
        cf = f"CF-{rec['id']}"
        used[rec["id"]] = cf
        items.append(item(cf, rec["text"], rec["category"], rec["origin"], rec["tables"], [rec["id"]], texts,
                          owner=cf in OWNER_DECISION_ITEMS))
    for d in declared:
        if d["id"] in used:
            continue
        cf = f"CF-{d['id']}"
        used[d["id"]] = cf
        items.append(item(cf, d["text"], d["category"], "STEP 1.8", d["tables"], [d["id"]],
                          ITEM_TEXT.get(d["id"], ITEM_TEXT["group"]), owner=cf in OWNER_DECISION_ITEMS))
    for mid, tables in (("M-3", ["POS", "PREV"]), ("M-4", ["CARD", "PREV"]),
                        ("M-5", ["POS", "PREV"]), ("M-6", ["CARD", "PREV"])):
        if km.get(mid):
            items.append(item(f"CF-{mid}", f"structural finding: {mid} is not zero", "STRUCTURAL", "STEP 1.8",
                              tables, [mid], ITEM_TEXT["generated"], owner=True))
    items.sort(key=lambda x: x["cf_id"])
    consumed.sort(key=lambda x: x["record_id"])
    return {"items": items, "consumed": consumed}


def exact_cover(register: dict, harvested: list, declared: list, km: dict) -> list:
    """Problems with the exact cover of harvested and declared records."""
    problems = []
    seen = {}
    for it in register["items"]:
        for rid in it["source_records"]:
            seen[rid] = seen.get(rid, 0) + 1
    for c in register["consumed"]:
        seen[c["record_id"]] = seen.get(c["record_id"], 0) + 1
    expected = [r["id"] for r in harvested] + [d["id"] for d in declared]
    expected += [m for m in ("M-3", "M-4", "M-5", "M-6") if km.get(m)]
    for rid in expected:
        if seen.get(rid, 0) != 1:
            problems.append(f"{rid} appears {seen.get(rid, 0)} times")
    known = {rid: True for rid in expected}
    for rid in seen:
        if rid not in known:
            problems.append(f"{rid} is outside the harvest and declared set")
    return problems


# --------------------------------------------------------------------------
# Leakage handoff and no-status set
# --------------------------------------------------------------------------


def leakage_handoff(ctx: Context, dr: dict) -> dict:
    e06 = ctx.evidence("06")
    cons = {c["constituent_id"]: c for c in e06["constituents"]}
    lists = {s: [] for s in STATUSES}
    for a in e06["assessments"]:
        c = cons[a["constituent_id"]]
        lists[a["leakage_assessment_status"]].append({
            "assessment_id": a["assessment_id"], "constituent_id": a["constituent_id"],
            "table": c["table"], "column": c["column"] if not c.get("column_set") else "(column set)",
            "dimension": a["dimension"]})
    for s in STATUSES:
        lists[s].sort(key=lambda x: x["assessment_id"])
    summaries = [{"summary_id": s["summary_id"], "uniform_status": s.get("uniform_status"),
                  "constituents_by_status": {k: sorted(v) for k, v in sorted(s["constituents_by_status"].items())},
                  "phase2_question": s["phase2_question"]}
                 for s in sorted(e06["candidate_summaries"], key=lambda x: x["summary_id"])]
    raw_set = []
    for short in SHORTS:
        eid = EVIDENCE_OF[short]
        base = () if short == "APP" else ("bang", TABLE_OF[short].removesuffix(".csv"))
        for col in resolve_key(ctx.evidence(eid), base + ("A", "cot_theo_thu_tu")):
            raw_set.append([TABLE_OF[short], col])
    status_map = {}
    for c in e06["constituents"]:
        if not c.get("column_set"):
            status_map[(c["table"], c["column"])] = True
    status_set = sorted([list(k) for k in status_map], key=lambda x: (TABLES.index(x[0]), x[1]))
    cs15 = {(APP_FILE, c): True for c in e06["cs15_column_set"]["columns"]}
    labels = [(LABEL_TO_TABLE.get(label, label), DICTIONARY_NAME_FIXES.get(r["row"], r["row"]))
              for (label, _), r in sorted(dr["raw"].items())
              if r["description"].startswith(LABEL_DESCRIPTION_PREFIX)]
    if len(labels) != 1:
        raise StopCondition(f"label column identified {len(labels)} times from the dictionary")
    no_status = []
    for table, col in sorted(raw_set, key=lambda x: (TABLES.index(x[0]), x[1])):
        if (table, col) in status_map:
            continue
        note = ""
        if (table, col) == labels[0]:
            note = "label column (identified by its dictionary description)"
        elif (table, col) in cs15:
            note = "member of the CS-15 structural set only"
        no_status.append([table, col, note])
    return {"lists": lists, "summaries": summaries, "status_set": status_set,
            "raw_set": sorted(raw_set, key=lambda x: (TABLES.index(x[0]), x[1])),
            "no_status": no_status, "label": "NO LEAKAGE STATUS FROM STEP 1.7",
            "boundary_statements": {"B1": e06["boundary_statements"]["B1"],
                                    "B2": e06["boundary_statements"]["B2"]}}


# --------------------------------------------------------------------------
# Coverage matrix and relationship audit
# --------------------------------------------------------------------------


def coverage_matrix(ctx: Context, register: dict) -> dict:
    grain = {
        "APP": (SCOPE_REL, "section 3.1: one row is one loan application; SK_ID_CURR unique (01 F)"),
    }
    for short, eid, base in (("BUR", "02", "bureau"), ("BB", "02", "bureau_balance"),
                             ("PREV", "03", "previous_application"), ("INST", "03", "installments_payments"),
                             ("POS", "04", "POS_CASH_balance"), ("CARD", "04", "credit_card_balance")):
        hat = resolve_key(ctx.evidence(eid), ("K", "K1_hat", base))
        grain[short] = (EVIDENCE[eid][0], f"K.K1_hat.{base}: {hat['hat_dong']}")
    customer = {
        "APP": ("NOT_APPLICABLE", ["A_N"], "defines the customer universe U"),
        "BUR": ("COVERED_WITH_ERRATUM", ["M-1", "DV-1", "X-1"], "NEW measurement; historical K8a in the erratum"),
        "BB": ("COVERED_WITH_ERRATUM", ["M-2", "DV-2", "X-6"], "NEW measurement; historical K8b in the erratum"),
        "PREV": ("COVERED", ["P_K8", "P_K8_RATIO", "X-2"], "REUSED; definition validated by X-2"),
        "INST": ("COVERED", ["I_K8", "I_K8_RATIO", "X-3"], "REUSED; definition validated by X-3"),
        "POS": ("COVERED", ["PC_K8", "PC_K8_RATIO", "X-4"], "REUSED; definition validated by X-4"),
        "CARD": ("COVERED", ["CC_K8", "CC_K8_RATIO", "X-5"], "REUSED; definition validated by X-5"),
    }
    relationship = {
        "APP": ("NOT_APPLICABLE", [], "root of every customer relationship; edges are recorded on the "
                "child tables"),
        "BUR": ("COVERED", ["B_K6b", "M-1"], "bureau to application_train"),
        "BB": ("COVERED", ["B_K6a", "B_K7a", "M-2"], "bureau_balance to bureau, then to application_train"),
        "PREV": ("COVERED", ["P_K6b", "P_K7a", "PV_K3"], "previous_application to application_train"),
        "INST": ("COVERED", ["I_K6b", "I_K6a", "I_K9_MISMATCH"], "installments_payments to "
                 "previous_application and application_train"),
        "POS": ("COVERED", ["PC_K6", "PC_CC_PREV_BOTH", "M-3", "M-3.matched", "M-5"],
                "POS_CASH_balance to application_train and to previous_application"),
        "CARD": ("COVERED", ["CC_K6", "PC_CC_CURR_BOTH", "M-4", "M-4.matched", "M-6"],
                 "credit_card_balance to application_train and to previous_application"),
    }
    cardinality = {"APP": ["ROWS_APP", "A_N"], "BUR": ["ROWS_BUR", "B_SKB", "B_K3"],
                   "BB": ["ROWS_BB", "BB_SKB"], "PREV": ["ROWS_PREV", "PV_K3", "P_K3"],
                   "INST": ["ROWS_INST", "I_PREV_K3", "I_K3"], "POS": ["ROWS_POS", "PC_PREV_K3", "PC_K3"],
                   "CARD": ["ROWS_CARD", "CC_PREV_K3", "CC_K3"]}
    matrix = {}
    for short in SHORTS:
        table = TABLE_OF[short]
        eid = EVIDENCE_OF[short]
        base = ("F",) if short == "APP" else ("bang", table.removesuffix(".csv"), "F")
        f = resolve_key(ctx.evidence(eid), base)
        unique = f.get("khoa_duy_nhat")
        declared = f.get("khoa_khai_bao", ["SK_ID_CURR"])
        items = [it["cf_id"] for it in register["items"] if short in it["tables"] or "ALL" in it["tables"]]
        cells = {
            "raw_integrity": ("COVERED", ["RI-1", "RI-2"], [{"path": "data/raw/CHECKSUMS.txt"}],
                              "SHA-256 against the committed checksums"),
            "dictionary": ("COVERED", [f"DR-1.{short}", "DR-8"], [{"path": DICTIONARY_REL}],
                           "reconciled record by record"),
            "grain": ("COVERED", [], [{"path": grain[short][0]}], grain[short][1]),
            "key_structure": ("COVERED", [], [{"path": EVIDENCE[eid][0], "key": key_text(base)}],
                              f"declared key {', '.join(declared)}; unique on the declared key: {unique}"),
            "cardinality": ("COVERED", cardinality[short], [{"path": EVIDENCE[eid][0]}], "rows and distinct keys"),
            "customer_coverage": (customer[short][0], customer[short][1], [{"path": EVIDENCE[eid][0]}],
                                  customer[short][2]),
            "relationship": (relationship[short][0], relationship[short][1], [{"path": EVIDENCE[eid][0]}],
                             relationship[short][2]),
            "temporal": ("COVERED", [f"DV-T.{short}.{c.replace(' ', '_')}" for c in TEMPORAL_CLASSES],
                         [{"path": EVIDENCE["05"][0], "key": "inventory"}], "STEP 1.6 classification"),
            "anomaly": ("COVERED", [f"G_{short}"] + (["G_CARD_NEG"] if short == "CARD" else []),
                        [{"path": EVIDENCE[eid][0]}], "inventory items as inputs, not decisions"),
            "leakage": ("COVERED", [f"DV-L.{short}"], [{"path": EVIDENCE["06"][0], "key": "constituents"}],
                        "STEP 1.7 assessment units of this table; columns outside the register carry no "
                        "STEP 1.7 status"),
            "phase2_implications": ("COVERED" if items else "NOT_ASSESSED", [],
                                    [{"path": EVIDENCE_REL, "key": "carry_forward.items"}],
                                    "carry-forward items: " + ", ".join(items) if items
                                    else "no carry-forward item names this table"),
        }
        matrix[short] = {dim: {"status": c[0], "record_ids": c[1], "sources": c[2], "note": c[3]}
                         for dim, c in cells.items()}
    return matrix


def relationship_audit() -> dict:
    edges = [
        ("bureau_balance -> bureau", ["B_K6a", "B_K7a"], "REUSED"),
        ("bureau -> application_train", ["B_K6b", "M-1"], "REUSED; NEW"),
        ("bureau_balance -> bureau -> application_train", ["M-2", "X-6"], "NEW"),
        ("previous_application -> application_train", ["P_K6b", "P_K8"], "REUSED"),
        ("installments_payments -> previous_application", ["I_K6a", "I_K9_MISMATCH"], "REUSED"),
        ("installments_payments -> application_train", ["I_K6b", "I_K8"], "REUSED"),
        ("POS_CASH_balance -> application_train", ["PC_K6", "PC_K8"], "REUSED"),
        ("credit_card_balance -> application_train", ["CC_K6", "CC_K8"], "REUSED"),
        ("POS_CASH_balance <-> credit_card_balance", ["PC_CC_PREV_BOTH", "PC_CC_CURR_BOTH"], "REUSED"),
        ("POS_CASH_balance -> previous_application", ["P-2.pairs", "M-3", "M-3.matched", "M-5"], "NEW"),
        ("credit_card_balance -> previous_application", ["P-3.pairs", "M-4", "M-4.matched", "M-6"], "NEW"),
    ]
    operations = [
        {"name": "M-1", "source_grain": "ENTITY - bureau", "target_grain": "CUSTOMER - application_train",
         "join_key": "SK_ID_CURR", "purpose": "coverage", "expected_cardinality": "N:1",
         "output_purpose": "count distinct SK_ID_CURR present in both", "carried_columns": ["SK_ID_CURR"]},
        {"name": "M-2", "source_grain": "MONTH PANEL - bureau_balance",
         "target_grain": "CUSTOMER - application_train",
         "join_key": "SK_ID_BUREAU -> bureau -> SK_ID_CURR", "purpose": "coverage",
         "expected_cardinality": "N:1, then N:1", "output_purpose": "count distinct SK_ID_CURR reached",
         "carried_columns": ["SK_ID_BUREAU", "SK_ID_CURR"]},
        {"name": "M-3, M-5", "source_grain": "MONTH PANEL - POS_CASH_balance",
         "target_grain": "ENTITY - previous_application", "join_key": "SK_ID_PREV",
         "purpose": "key_relationship", "expected_cardinality": "N:1",
         "output_purpose": "count absent SK_ID_PREV and SK_ID_CURR mismatches",
         "carried_columns": ["SK_ID_PREV", "SK_ID_CURR"]},
        {"name": "M-4, M-6", "source_grain": "MONTH PANEL - credit_card_balance",
         "target_grain": "ENTITY - previous_application", "join_key": "SK_ID_PREV",
         "purpose": "key_relationship", "expected_cardinality": "N:1",
         "output_purpose": "count absent SK_ID_PREV and SK_ID_CURR mismatches",
         "carried_columns": ["SK_ID_PREV", "SK_ID_CURR"]},
    ]
    return {"edges": [{"edge": e, "record_ids": ids, "class": c} for e, ids, c in edges],
            "operations": operations}


def erratum() -> dict:
    return {
        "statement": BOUNDARY["erratum"],
        "historical_records": ["B_K8a_HIST", "B_K8b_HIST"],
        "cause": {"path": "scripts/khao_sat_bureau.py", "lines": "137-138", "commit": "0cb5627",
                  "description": "K8a counts the distinct SK_ID_CURR of bureau and K8b the distinct "
                                 "SK_ID_CURR reached from bureau_balance; neither intersects "
                                 "application_train"},
        "replacements": ["M-1", "M-2"],
        "cross_checks": ["X-1", "X-6"],
        "historical_files": ["docs/02-khao-sat-bureau.md", "docs/evidence/02-khao-sat-bureau/evidence.json",
                             "docs/evidence/02-khao-sat-bureau/figures/11-coverage.png",
                             "scripts/khao_sat_bureau.py"],
        "historical_files_changed": False,
    }


# --------------------------------------------------------------------------
# Governance checks
# --------------------------------------------------------------------------


def governance_counts(ctx: Context) -> dict:
    decisions = re.findall(r"^## DEC-(\d{3}) ", ctx.text(DECISIONS_REL), re.M)
    scope = ctx.text(SCOPE_REL)
    section = scope.split("## 13. ", 1)[1].split("\n## ", 1)[0] if "## 13. " in scope else ""
    rows = [line for line in section.split("\n") if re.match(r"^\| \d+ \|", line)]
    return {"dec": len(decisions), "dec_049_plus": sum(1 for d in decisions if int(d) >= 49),
            "chua_chot": len(rows)}


def pin_problems(ctx: Context) -> list:
    problems = []
    for eid, (path, _, sha) in EVIDENCE.items():
        if sha256_bytes(ctx.bytes(path)) != sha:
            problems.append(f"evidence {eid} {path}")
    for path, (_, sha) in PINNED_TEXTS.items():
        if sha256_bytes(ctx.bytes(path)) != sha:
            problems.append(path)
    for path, sha in ((CONTRACT_REL, CONTRACT_SHA256), (PLAN_REL, PLAN_SHA256)):
        if sha256_bytes(ctx.bytes(path)) != sha:
            problems.append(path)
    return problems


def immutability_problems(ctx: Context) -> list:
    listing = git_bytes("ls-tree", "-r", BASE_COMMIT, "--", *IMMUTABLE_ROOTS).decode("utf-8")
    problems = []
    for line in listing.splitlines():
        meta, path = line.split(TAB, 1)
        _, kind, sha = meta.split()
        if kind != "blob" or path in APPEND_ONLY:
            continue
        try:
            data = ctx.worktree_bytes(path)
        except FileNotFoundError:
            problems.append(f"{path} missing")
            continue
        if blob_sha1(data) != sha:
            problems.append(path)
    return problems


def integrity_count(problems: list) -> int:
    names = [n for n in RAW_FILE_SPECS if not any(p.startswith(n + ":") for p in problems)]
    return len(names)


# --------------------------------------------------------------------------
# Readiness (contract section 17)
# --------------------------------------------------------------------------


def x_ok(records: dict, rid: str) -> bool:
    rec = records.get(rid)
    if rec is None or rec.get("value") is None:
        return False
    check = rec.get("check", {})
    if check.get("equals_zero"):
        return rec["value"] == 0
    target = records.get(check.get("equals"), {}).get("value")
    return target is not None and rec["value"] == target


def readiness(ev: dict, checks: dict) -> dict:
    rec = ev["records"]
    total = len(RAW_FILE_SPECS)

    def val(rid):
        return rec.get(rid, {}).get("value")

    conditions = {
        "RG-1": (val("RI-1") != total or val("RI-2") != total, "raw integrity is not 8/8"),
        "RG-2": (bool(checks["pins"]) or bool(checks["immutability"]),
                 "a pin fails, or a historical artifact was mutated"),
        "RG-3": (val("M-1") is None or val("M-2") is None or not x_ok(rec, "X-1") or not x_ok(rec, "X-6")
                 or not (val("M-2") is not None and val("M-1") is not None and val("M-2") <= val("M-1")),
                 "B1 open"),
        "RG-4": (any(val(m) is None for m in ("M-3", "M-4")) or not x_ok(rec, "X-7") or not x_ok(rec, "X-8")
                 or not checks["preconditions"], "B2 open"),
        "RG-5": (val("DR-8") != 0, "DR-8 > 0"),
        "RG-6": (bool(checks["provenance"]), "provenance incomplete"),
        "RG-7": (bool(checks["cover"]) or bool(checks["item_fields"]), "carry-forward exact cover fails"),
        "RG-8": (bool(checks["pec"]), "the Entry Contract is incomplete"),
        "RG-9": (bool(checks["governance"]), "a governance violation"),
        "RG-10": (any(it["blocks_phase2_start"] and it["concrete_reason"] and it["owner_decision_id"]
                      for it in ev["carry_forward"]["items"]), "an Owner-backed blocker"),
    }
    blocked = any(v[0] for v in conditions.values())
    items = ev["carry_forward"]["items"]
    if blocked:
        verdict = "BLOCKED"
    elif items and any(it["owner_decision_required"] or it["phase2_boundary"] for it in items):
        verdict = "READY WITH CARRY-FORWARD"
    else:
        verdict = "READY"
    return {"conditions": {k: {"holds": v[0], "meaning": v[1]} for k, v in conditions.items()},
            "verdict": verdict, "semantics": BOUNDARY["readiness_semantics"]}


# --------------------------------------------------------------------------
# Structural checks shared by build and validate
# --------------------------------------------------------------------------


def provenance_problems(records: dict, lists: dict) -> list:
    problems = []
    fields = ("id", "value", "class", "source", "definition", "population", "reusable_in_phase2")
    for rid, rec in sorted(records.items()):
        if any(f not in rec for f in fields) or rec.get("id") != rid:
            problems.append(f"{rid}: missing field")
            continue
        if rec["class"] not in CLASSES or rec["reusable_in_phase2"] not in REUSABLE:
            problems.append(f"{rid}: class or reusable flag")
        if rec.get("kind") == "list":
            continue
        value = rec["value"]
        if value is not None and (isinstance(value, bool) or not isinstance(value, (int, float))
                                  or (isinstance(value, float) and not math.isfinite(value))):
            problems.append(f"{rid}: value is not a finite number")
        if rec["class"] == "DERIVED CALCULATION":
            formula = rec.get("formula", {}).get("expr")
            if not formula or not rec.get("operands"):
                problems.append(f"{rid}: formula or operands missing")
                continue
            if not expr_literal_free(formula):
                problems.append(f"{rid}: numeric literal in formula")
                continue
            try:
                refs = expr_refs(formula)
            except (KeyError, TypeError):
                problems.append(f"{rid}: formula is malformed")
                continue
            if sorted(refs) != sorted(rec["operands"]) or any(r not in records for r in refs):
                problems.append(f"{rid}: operands do not resolve")
                continue
            values = {k: v["value"] for k, v in records.items() if v.get("kind") != "list"}
            try:
                if evaluate(formula, values, lists) != value:
                    problems.append(f"{rid}: re-evaluation differs")
            except (KeyError, TypeError, ZeroDivisionError):
                problems.append(f"{rid}: re-evaluation fails")
    return problems


def item_field_problems(register: dict) -> list:
    fields = ("cf_id", "title", "category", "origin_step", "tables", "source_records", "what_is_unresolved",
              "why_unresolved", "phase2_boundary", "resolution_evidence_required", "owner_decision_required",
              "blocks_phase2_start", "concrete_reason", "owner_decision_id", "resolution_status")
    problems = []
    for it in register["items"]:
        missing = [f for f in fields if f not in it]
        if missing:
            problems.append(f"{it.get('cf_id')}: missing {missing}")
            continue
        if it["category"] not in CATEGORIES or not it["source_records"]:
            problems.append(f"{it['cf_id']}: category or sources")
        if it["blocks_phase2_start"] and not (it["concrete_reason"] and it["owner_decision_id"]):
            problems.append(f"{it['cf_id']}: blocker without a concrete reason and an Owner decision ID")
        if it["cf_id"].startswith("CF-M-") and it["blocks_phase2_start"] and not it["owner_decision_id"]:
            problems.append(f"{it['cf_id']}: structural finding made a blocker without an Owner decision")
    return problems


def resolve_source(ctx: Context, ref: dict, evidence_doc=None) -> bool:
    path = ref["path"]
    try:
        if path == EVIDENCE_REL:
            doc = evidence_doc
            if doc is None:
                return False
        elif "json_key" in ref:
            doc = ctx.json(path)
        elif "text" in ref or "heading" in ref:
            text = ctx.text(path)
        else:
            return path == JOURNAL_REL or (PROJECT_ROOT / path).exists()
        if "json_key" in ref:
            resolve_key(doc, ref["json_key"])
            return True
        if "text" in ref:
            return ref["text"] in text
        if "heading" in ref:
            return ref["heading"] in text.split("\n")
        return True
    except (KeyError, FileNotFoundError, subprocess.CalledProcessError):
        return False


def pec_problems(ctx: Context, pec: dict, evidence_doc=None) -> list:
    problems = []
    expected = pec_expected()
    for section in ("A", "B", "C", "D", "E"):
        got = pec.get(section)
        if not got:
            problems.append(f"section {section} missing")
            continue
        if got != expected[section]:
            problems.append(f"section {section} differs from the contract items")
        if evidence_doc is not None:
            for it in got:
                for ref in it.get("sources", []):
                    if not resolve_source(ctx, ref, evidence_doc):
                        problems.append(f"{it.get('id')}: source {ref} does not resolve")
    return problems


def pec_expected() -> dict:
    out = {}
    for section, entries in PEC.items():
        out[section] = [{"id": f"PEC-{section}-{k:02d}", "statement": text, "sources": [dict(s) for s in refs],
                         "how_phase2_checks": how}
                        for k, (text, refs, how) in enumerate(entries, start=1)]
    return out


# --------------------------------------------------------------------------
# Assembly
# --------------------------------------------------------------------------


def provenance_block(script_path: Path, ctx: Context, listing: dict) -> dict:
    return {
        "build_date": BUILD_DATE,
        "base_commit": BASE_COMMIT,
        "script": {"path": "scripts/phase1_handoff.py", "sha256": sha256_bytes(script_path.read_bytes())},
        "contract": {"path": CONTRACT_REL, "sha256": CONTRACT_SHA256},
        "plan": {"path": PLAN_REL, "sha256": PLAN_SHA256},
        "evidence_pins": {eid: {"path": p, "commit": c, "sha256": s} for eid, (p, c, s) in EVIDENCE.items()},
        "text_pins": {p: {"commit": c, "sha256": s} for p, (c, s) in PINNED_TEXTS.items()},
        "frozen_module": {"path": FROZEN_MODULE[0], "commit": FROZEN_MODULE[1], "sha256": FROZEN_MODULE[2],
                          "imported": False},
        "versions": {"python": sys.version.split()[0], "pandas": pd.__version__, "numpy": np.__version__},
        "determinism": "3 builds with PYTHONHASHSEED 0 -> 1 -> 0 and the repository build; byte comparison "
                       "of the report and the evidence; JSON sort_keys=True, allow_nan=False; the clock "
                       "is never read",
        "read_log": sorted(ctx.read_log, key=lambda x: x["file"]),
        "boundary_listing": listing,
        "immutable_roots": list(IMMUTABLE_ROOTS),
        "append_only": list(APPEND_ONLY),
    }


def assemble(ctx: Context, script_path: Path) -> tuple:
    """Build the evidence dictionary. Returns (evidence, stop problems)."""
    stops = []
    listing_before = boundary_listing()
    before = ctx.integrity("before")
    pins = pin_problems(ctx)
    immutable = immutability_problems(ctx)
    frozen = sha256_bytes(ctx.worktree_bytes(FROZEN_MODULE[0])) != FROZEN_MODULE[2]
    if before or pins or immutable or frozen:
        stops.append(f"L1: integrity {before} pins {pins} immutability {immutable[:5]} frozen {frozen}")

    dr = reconcile_dictionary(ctx)
    km = key_measurements(ctx)
    records = operand_records(ctx)
    lists = list_operands(ctx)
    integrity = {"before": integrity_count(before)}
    after = ctx.integrity("after")
    integrity["after"] = integrity_count(after)
    records.update(new_records(km, dr, integrity))
    records.update(derived_records())
    evaluate_derived(records, lists)

    harvested = harvest(ctx)
    declared = declared_items(ctx)
    register = carry_forward(harvested, declared, km)
    cover = exact_cover(register, harvested, declared, km)
    handoff = leakage_handoff(ctx, dr)
    pec = pec_expected()
    gov = governance_counts(ctx)
    listing_after = boundary_listing()

    preconditions = (km["P-1.rows"] == km["P-1.distinct"] and km["P-2.pairs"] == km["P-2.distinct"]
                     and km["P-3.pairs"] == km["P-3.distinct"]
                     and records["PV_K3"]["value"] == records["ROWS_PREV"]["value"]
                     and records["PC_PAIRS"]["value"] == records["PC_PREV_K3"]["value"]
                     and records["CC_PAIRS"]["value"] == records["CC_PREV_K3"]["value"])
    for rid in ("X-1", "X-2", "X-3", "X-4", "X-5", "X-6", "X-7", "X-8"):
        if not x_ok(records, rid):
            stops.append(f"{rid} does not hold")
    if not preconditions:
        stops.append("a precondition P-1 ... P-3 fails")
    if records["DR-8"]["value"] != 0:
        stops.append(f"DR-8 = {records['DR-8']['value']}: {dr['mismatches'][:5]}")
    if cover:
        stops.append(f"exact cover: {cover[:5]}")
    if listing_before != listing_after:
        stops.append("the boundary listing changed")

    ev = {
        "step": STEP,
        "title": "PHASE 1 handoff",
        "records": records,
        "erratum": erratum(),
        "dictionary_reconciliation": {"labels": dr["labels"], "rule_a_records": dr["rule_a_records"],
                                      "mismatches": dr["mismatches"],
                                      "normalisation_set": ["(a) U+0085 (NEL) with any immediately adjacent whitespace becomes exactly one "
                                                            "ASCII space",
                                                            "(b) Markdown \\| is unescaped",
                                                            "(c) cell-boundary whitespace is trimmed"]},
        "relationship_audit": relationship_audit(),
        "carry_forward": {**register, "harvest_records": harvested, "declared": declared},
        "leakage_handoff": handoff,
        "phase2_entry_contract": pec,
        "boundary_statements": dict(BOUNDARY),
        "read_registry": READ_REGISTRY,
        "provenance": provenance_block(script_path, ctx, {"before": listing_before, "after": listing_after}),
    }
    ev["coverage_matrix"] = coverage_matrix(ctx, register)
    checks = {
        "pins": pins + (["frozen module"] if frozen else []),
        "immutability": immutable,
        "preconditions": preconditions,
        "provenance": provenance_problems(records, lists),
        "cover": cover,
        "item_fields": item_field_problems(register),
        "pec": pec_problems(ctx, pec),
        "governance": [k for k, v in (("dec", gov["dec"] != 48), ("dec_049_plus", gov["dec_049_plus"] != 0),
                                      ("chua_chot", gov["chua_chot"] != 8),
                                      ("label read", any(LABEL_COLUMN in r["columns"] for r in ctx.read_log)),
                                      ("boundary listing", listing_before != listing_after)) if v],
    }
    ev["readiness"] = readiness(ev, checks)
    return ev, stops


# --------------------------------------------------------------------------
# Rendering
# --------------------------------------------------------------------------


def fmt(records: dict, rid: str) -> str:
    rec = records[rid]
    value = rec["value"]
    if value is None:
        return "NOT_APPLICABLE"
    if rec.get("unit") == "ratio":
        return f"{value * 100:.4f}%"
    return f"{value:,}"


def num(records: dict, rid: str) -> str:
    return f"{fmt(records, rid)} ({rid})"


def src_text(ref: dict) -> str:
    parts = [f"`{ref['path']}`"]
    if "json_key" in ref:
        parts.append("`" + key_text(ref["json_key"]) + "`")
    if "key" in ref:
        parts.append(f"`{ref['key']}`")
    if "heading" in ref:
        parts.append("heading `" + ref["heading"].lstrip("# ") + "`")
    if "text" in ref:
        parts.append("text `" + ref["text"] + "`")
    return " · ".join(parts)


def render(ev: dict) -> str:
    rec = ev["records"]
    b = ev["boundary_statements"]
    out = []
    w = out.append

    w("# STEP 1.8 — PHASE 1 Handoff")
    w("")
    w("> **DESCRIPTIVE ONLY — NON-PARAMETER.** Handoff package of PHASE 1 for PHASE 2. Contract "
      f"`{CONTRACT_REL}` · plan `{PLAN_REL}` · build date `{ev['provenance']['build_date']}` · "
      "hierarchy PHASE → STEP → PHA.")
    w("")
    w("## 1. Scope and boundaries")
    w("")
    for key in ("execution_boundary", "non_goals", "conflict_principle", "descriptive_only"):
        w(f"- {b[key]}")
    w("")
    w("Execution contract: [execution-contract-step-1-8.md](../plans/260925-roadmap-phase-0-10/"
      "execution-contract-step-1-8.md) · execution plan: [execution-plan-step-1-8.md](../plans/"
      "260925-roadmap-phase-0-10/execution-plan-step-1-8.md).")
    w("")

    er = ev["erratum"]
    w("## 2. Erratum — STEP 1.3 customer coverage")
    w("")
    w(f"**{er['statement']}**")
    w("")
    w(f"Cause: `{er['cause']['path']}:{er['cause']['lines']}` at commit `{er['cause']['commit']}` — "
      f"{er['cause']['description']}.")
    w("")
    w("| Quantity | Historical record (definition incorrect) | NEW replacement | Derived cross-check |")
    w("|---|---|---|---|")
    w(f"| bureau customer coverage | {num(rec, 'B_K8a_HIST')} | {num(rec, 'M-1')}, ratio {num(rec, 'DV-1')} "
      f"| X-1 = `{rec['X-1']['formula']['text']}` = {fmt(rec, 'X-1')}, equal to M-1 |")
    w(f"| bureau_balance customer coverage | {num(rec, 'B_K8b_HIST')} | {num(rec, 'M-2')}, ratio "
      f"{num(rec, 'DV-2')} | X-6 = `{rec['X-6']['formula']['text']}` = {fmt(rec, 'X-6')} |")
    w("")
    w("The historical K8b value equals the size of the structural route before the intersection "
      f"(M-2.R = {fmt(rec, 'M-2.R')}); the NEW M-2 intersects it with the application customers "
      f"(M-2.R_minus_U = {fmt(rec, 'M-2.R_minus_U')} route customers are absent from application_train).")
    w("")
    w("No historical STEP 1.3 file was changed: " + ", ".join(f"`{p}`" for p in er["historical_files"]) + ".")
    w("")

    d = ev["dictionary_reconciliation"]
    w("## 3. Dictionary reconciliation")
    w("")
    w(f"`{DICT_FILE}` (raw, latin-1) against `{DICTIONARY_REL}` §7, record by record.")
    w("")
    w("| Check | Result | Record |")
    w("|---|---:|---|")
    for rid, label in (("DR-1", "raw records"), ("DR-1.md", "Markdown records"),
                       ("DR-2", "table matches the mapped label"), ("DR-3", "name fixes applied and matched"),
                       ("DR-4", "DICTIONARY_ONLY phantom records"), ("DR-4.matched", "MATCHED records"),
                       ("DR-5", "descriptions equal"), ("DR-6", "equality needed rule (a)"),
                       ("DR-7", "Special equal"), ("DR-8", "mismatches")):
        w(f"| {label} | {fmt(rec, rid)} | {rid} |")
    w("")
    w("Per table: " + " · ".join(f"{TABLE_OF[s]} {num(rec, f'DR-1.{s}')}" for s in SHORTS) + ".")
    w("")
    w("Closed normalisation set: " + "; ".join(d["normalisation_set"]) + ".")
    w("")
    w(b["dictionary_rule"])
    w("")
    w("Records whose equality needed rule (a): " + (", ".join(f"`{x}`" for x in d["rule_a_records"]) or "none")
      + ". Mismatches: " + ("none" if not d["mismatches"] else json.dumps(d["mismatches"])) + ".")
    w("")

    w("## 4. Coverage matrix")
    w("")
    w(b["coverage_cell"])
    w("")
    w(b["importance"])
    w("")
    w(f"Coverage universe: {num(rec, 'DV-3')} raw columns of the seven tables.")
    w("")
    for short in SHORTS:
        w(f"### 4.{SHORTS.index(short) + 1}. `{TABLE_OF[short]}`")
        w("")
        w("| Dimension | Status | Values | Sources | Note |")
        w("|---|---|---|---|---|")
        for dim, label in MATRIX_DIMENSIONS:
            c = ev["coverage_matrix"][short][dim]
            values = ", ".join(num(rec, r) for r in c["record_ids"]) or "—"
            sources = "; ".join(src_text(s) for s in c["sources"])
            w(f"| {label} | {c['status']} | {cell(values)} | {cell(sources)} | {cell(c['note'])} |")
        w("")

    ra = ev["relationship_audit"]
    w("## 5. Relationship/key audit")
    w("")
    w("| Edge | Values | Class |")
    w("|---|---|---|")
    for e in ra["edges"]:
        w(f"| {e['edge']} | {cell(', '.join(num(rec, r) for r in e['record_ids']))} | {e['class']} |")
    w("")
    w("Preconditions: " + "; ".join([
        f"P-1 {num(rec, 'P-1.rows')} rows and {num(rec, 'P-1.distinct')} SK_ID_PREV of previous_application",
        f"P-2 {num(rec, 'P-2.pairs')} pairs and {num(rec, 'P-2.distinct')} SK_ID_PREV of POS_CASH_balance",
        f"P-3 {num(rec, 'P-3.pairs')} pairs and {num(rec, 'P-3.distinct')} SK_ID_PREV of credit_card_balance"])
      + ".")
    w("")
    w(f"Structural results: M-3 {fmt(rec, 'M-3')} and M-4 {fmt(rec, 'M-4')} SK_ID_PREV absent from "
      f"previous_application; M-5 {fmt(rec, 'M-5')} of {fmt(rec, 'M-5.compared')} and M-6 {fmt(rec, 'M-6')} "
      f"of {fmt(rec, 'M-6.compared')} matched SK_ID_PREV with a different SK_ID_CURR.")
    w("")
    w(b["structural_m34"])
    w("")
    w(b["structural_m56"])
    w("")
    w("NEW operations — keys only, no merge:")
    w("")
    w("| Operation | Source grain | Target grain | Join key | Purpose | Expected cardinality | Output purpose "
      "| Carried columns |")
    w("|---|---|---|---|---|---|---|---|")
    for o in ra["operations"]:
        w(f"| {o['name']} | {o['source_grain']} | {o['target_grain']} | {o['join_key']} | {o['purpose']} | "
          f"{o['expected_cardinality']} | {o['output_purpose']} | {', '.join(o['carried_columns'])} |")
    w("")

    w("## 6. Provenance register")
    w("")
    w("Three classes only: REUSED, NEW, DERIVED CALCULATION. A derived formula references operand IDs; "
      "the number shown is its evaluated result.")
    w("")
    for cls in CLASSES:
        w(f"### {cls}")
        w("")
        if cls == "DERIVED CALCULATION":
            w("| ID | Value | Formula | Check | Definition |")
            w("|---|---:|---|---|---|")
        else:
            w("| ID | Value | Source | Definition | PHASE 2 |")
            w("|---|---:|---|---|---|")
        for rid in sorted(k for k, v in rec.items() if v["class"] == cls):
            r = rec[rid]
            if r["kind"] == "list":
                value = "list · sha256 `" + r["value"][:16] + "`"
            else:
                value = fmt(rec, rid)
            if cls == "DERIVED CALCULATION":
                check = r.get("check", {})
                check_text = "= 0" if check.get("equals_zero") else (f"= {check['equals']}" if check else "—")
                w(f"| {rid} | {value} | `{cell(r['formula']['text'])}` | {check_text} | {cell(r['definition'])} |")
            else:
                s = r["source"]
                if cls == "REUSED":
                    source = f"`{s['file']}` · `{s['commit']}` · `{cell(s['key'])}`"
                else:
                    source = cell(", ".join(f"`{f}`" for f in s["raw_files"]))
                w(f"| {rid} | {value} | {source} | {cell(r['definition'])} | {r['reusable_in_phase2']} |")
        w("")

    lh = ev["leakage_handoff"]
    w("## 7. Leakage handoff")
    w("")
    w(b["four_statuses"])
    w("")
    w(b["signal_observed_zero"])
    w("")
    w(f"STEP 1.7 carried {num(rec, 'DV-6')} assessment units, {num(rec, 'DV-7')} dimension assessments and "
      f"{num(rec, 'DV-8')} candidate summaries.")
    w("")
    w("| Status | OUTCOME | AVAILABILITY | Dimension assessments |")
    w("|---|---:|---:|---:|")
    for status, rid in (("SIGNAL_OBSERVED", "DV-9"), ("SIGNAL_NOT_EXCLUDED", "DV-10"),
                        ("NO_SIGNAL_OBSERVED", "DV-11"), ("NOT_ASSESSABLE", "DV-12")):
        w(f"| {status} | {fmt(rec, f'S_OUTCOME_{status}')} | {fmt(rec, f'S_AVAILABILITY_{status}')} | "
          f"{num(rec, rid)} |")
    w("")
    for status in ("SIGNAL_NOT_EXCLUDED", "NO_SIGNAL_OBSERVED"):
        w(f"**{status} dimension assessments:**")
        w("")
        w("| Assessment | Table | Column | Dimension |")
        w("|---|---|---|---|")
        for a in lh["lists"][status]:
            w(f"| {a['assessment_id']} | `{a['table']}` | `{a['column']}` | {a['dimension']} |")
        w("")
    w("**NOT_ASSESSABLE dimension assessments:** "
      + ", ".join(a["assessment_id"] for a in lh["lists"]["NOT_ASSESSABLE"]) + ".")
    w("")
    w("**SIGNAL_OBSERVED dimension assessments:** "
      + (", ".join(a["assessment_id"] for a in lh["lists"]["SIGNAL_OBSERVED"]) or "none") + ".")
    w("")
    w(b["oq6_rule"])
    w("")
    w("STEP 1.7 boundary statements, verbatim:")
    w("")
    w(f"- B1. {lh['boundary_statements']['B1']}")
    w(f"- B2. {lh['boundary_statements']['B2']}")
    w("")
    w("### Candidate summaries and PHASE 2 questions")
    w("")
    w("| Summary | Uniform status | Constituents by status | PHASE 2 question |")
    w("|---|---|---|---|")
    for s in lh["summaries"]:
        by = "; ".join(f"{k}: {', '.join(v)}" for k, v in s["constituents_by_status"].items() if v)
        w(f"| {s['summary_id']} | {s['uniform_status'] or '— (mixed)'} | {cell(by)} | {cell(s['phase2_question'])} |")
    w("")
    w("### Raw columns without a STEP 1.7 status")
    w("")
    w(b["no_status"])
    w("")
    w(f"{num(rec, 'DV-5')} = {num(rec, 'DV-3')} − {num(rec, 'DV-4')}; the no-status set is the raw-column "
      "set minus the status set, and the two are disjoint.")
    w("")
    w("| Table | Columns — NO LEAKAGE STATUS FROM STEP 1.7 |")
    w("|---|---|")
    for short in SHORTS:
        table = TABLE_OF[short]
        cols = [f"`{c}`" + (f" ({n})" if n else "") for t, c, n in lh["no_status"] if t == table]
        w(f"| `{table}` | {cell(', '.join(cols)) or '—'} |")
    w("")

    cf = ev["carry_forward"]
    w("## 8. Carry-forward register")
    w("")
    w(b["category_default"])
    w("")
    w("| Item | Category | Title | Tables | Source records | Why unresolved | PHASE 2 boundary | Owner decision | "
      "Blocks PHASE 2 start |")
    w("|---|---|---|---|---|---|---|---|---|")
    for it in cf["items"]:
        sources = ", ".join(it["source_records"])
        if len(it["source_records"]) > 6:
            sources = ", ".join(it["source_records"][:3]) + " … " + it["source_records"][-1]
        w(f"| {it['cf_id']} | {it['category']} | {cell(it['title'])} | {', '.join(it['tables'])} | "
          f"{cell(sources)} | {cell(it['why_unresolved'])} | {cell(it['phase2_boundary'])} | "
          f"{'required' if it['owner_decision_required'] else '—'} | "
          f"{'yes' if it['blocks_phase2_start'] else 'no'} |")
    w("")
    w("Records consumed without carry-forward:")
    w("")
    w("| Record | Classification | Text | Destination |")
    w("|---|---|---|---|")
    for c in cf["consumed"]:
        w(f"| {c['record_id']} | {c['classification']} | {cell(c['text'])} | {cell(c['destination'])} |")
    w("")
    w("Harvest sources: " + "; ".join(f"{h[0]} `{h[1]}` {h[2]}" for h in HARVEST_TABLES) + "; "
      + "; ".join(f"{h[0]} evidence {h[1]} `{h[2]}`" for h in HARVEST_JSON) + ".")
    w("")
    w("Declared items: " + "; ".join(
        f"{dcl['id']} — {dcl['text']} ("
        + ", ".join(f"`{a['path']}`" + (f" `{a['key']}`" if "key" in a else f" `{cell(a['text'])}`")
                    for a in dcl["anchors"]) + ")" for dcl in cf["declared"]) + ".")
    w("")
    w(b["threshold_discrepancy"])
    w("")

    w("## 9. PHASE 2 Entry Contract")
    w("")
    titles = {"A": "PHASE 2 MAY USE", "B": "PHASE 2 MUST PRESERVE", "C": "PHASE 2 MUST NOT INFER",
              "D": "PHASE 2 MUST REVALIDATE", "E": "PHASE 2 REQUIRES OWNER DECISION"}
    for section in ("A", "B", "C", "D", "E"):
        w(f"### {section}. {titles[section]}")
        w("")
        w("| ID | Statement | Sources | How PHASE 2 checks |")
        w("|---|---|---|---|")
        for it in ev["phase2_entry_contract"][section]:
            w(f"| {it['id']} | {cell(it['statement'])} | {cell('; '.join(src_text(s) for s in it['sources']))} | "
              f"{cell(it['how_phase2_checks'])} |")
        w("")

    rd = ev["readiness"]
    w("## 10. Readiness verdict")
    w("")
    w(f"**Verdict: {rd['verdict']}**")
    w("")
    w(rd["semantics"])
    w("")
    w("| Condition | Meaning when it holds | Holds |")
    w("|---|---|---|")
    for k, v in sorted(rd["conditions"].items()):
        w(f"| {k} | {v['meaning']} | {'yes' if v['holds'] else 'no'} |")
    w("")

    p = ev["provenance"]
    w("## 11. Provenance and determinism")
    w("")
    w("| Item | Value |")
    w("|---|---|")
    w(f"| Build date | `{p['build_date']}` |")
    w(f"| Base commit | `{p['base_commit']}` |")
    w(f"| Script SHA-256 | `{p['script']['sha256']}` |")
    w(f"| Contract SHA-256 | `{p['contract']['sha256']}` |")
    w(f"| Plan SHA-256 | `{p['plan']['sha256']}` |")
    w(f"| Frozen module | `{p['frozen_module']['path']}` `{p['frozen_module']['sha256']}` — not imported |")
    for eid, v in sorted(p["evidence_pins"].items()):
        w(f"| `{v['path']}` | `{v['commit']}` · `{v['sha256']}` |")
    for path, v in sorted(p["text_pins"].items()):
        w(f"| `{path}` | `{v['commit']}` · `{v['sha256']}` |")
    w(f"| Raw integrity | before {num(rec, 'RI-1')}, after {num(rec, 'RI-2')} |")
    w("| Raw reads | " + cell("; ".join(f"`{r['file']}` {r['columns']}" for r in p["read_log"])) + " |")
    w("| Boundary listing | " + cell(", ".join(f"`{x}`" for x in p["boundary_listing"]["before"])) + " — unchanged |")
    w(f"| Python · pandas · numpy | {p['versions']['python']} · {p['versions']['pandas']} · "
      f"{p['versions']['numpy']} |")
    w(f"| Determinism | {p['determinism']} |")
    w("")
    return "\n".join(out)


# --------------------------------------------------------------------------
# Output
# --------------------------------------------------------------------------


def serialize(ev: dict) -> str:
    return json.dumps(ev, sort_keys=True, ensure_ascii=False, indent=2, allow_nan=False) + "\n"


def write_outputs(out_dir: Path, ev: dict, report: str) -> None:
    report_path = out_dir / REPORT_REL
    evidence_path = out_dir / EVIDENCE_REL
    report_path.parent.mkdir(parents=True, exist_ok=True)
    evidence_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(report, encoding="utf-8")
    evidence_path.write_text(serialize(ev), encoding="utf-8")


# --------------------------------------------------------------------------
# Static gates (AST and runtime guard)
# --------------------------------------------------------------------------


def rule_constant_ids(tree: ast.Module) -> dict:
    ids = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id in RULE_CONSTANTS
                                                for t in node.targets):
            for sub in ast.walk(node):
                ids[id(sub)] = True
    return ids


def function_of(tree: ast.Module) -> dict:
    owner = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            for sub in ast.walk(node):
                owner.setdefault(id(sub), node.name)
    return owner


def registry_literal(tree: ast.Module):
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "READ_REGISTRY"
                                                for t in node.targets):
            return ast.literal_eval(node.value)
    return None


def contract_registry(text: str) -> dict:
    rows = md_table_after(text, "## 6. Raw-read registry", "| # | Raw file | usecols | Encoding |")
    return {r[1].strip("`"): {"usecols": json.loads(r[2].strip("`")), "encoding": r[3]} for r in rows}


def static_gates(script_path: Path, module=None) -> dict:
    module = module or sys.modules[__name__]
    tree = ast.parse(script_path.read_text(encoding="utf-8"))
    rules = rule_constant_ids(tree)
    owner = function_of(tree)
    nodes = [n for n in ast.walk(tree) if id(n) not in rules]
    res = {}

    def calls_named(names):
        hits = []
        for n in nodes:
            if isinstance(n, ast.Call):
                f = n.func
                name = f.attr if isinstance(f, ast.Attribute) else f.id if isinstance(f, ast.Name) else ""
                if name in names:
                    hits.append(f"{name} line {n.lineno}")
        return hits

    target = [f"line {n.lineno}" for n in nodes
              if (isinstance(n, ast.Constant) and n.value == TARGET_TOKEN)
              or (isinstance(n, ast.Attribute) and n.attr == "TARGET_COLUMN")]
    res["L4.10"] = (FAIL if target else PASS, str(target))

    reg = registry_literal(tree)
    app_ok = isinstance(reg, dict) and isinstance(reg.get(APP_FILE), dict) \
        and reg[APP_FILE].get("usecols") == ["SK_ID_CURR"]
    excluded = [f"line {n.lineno}" for n in nodes if isinstance(n, ast.Constant) and isinstance(n.value, str)
                and any(tok in n.value for tok in EXCLUDED_FILE_TOKENS)]
    res["L4.11"] = (PASS if app_ok and not excluded else FAIL, f"application_train literal ok={app_ok} "
                    f"excluded-file references={excluded}")

    read_calls = [n for n in nodes if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
                  and n.func.attr == "read_csv"]
    site_ok = len(read_calls) == 1 and owner.get(id(read_calls[0])) == "read_raw"
    usecols_ok = site_ok and any(
        kw.arg == "usecols" and isinstance(kw.value, ast.Subscript) and isinstance(kw.value.value, ast.Name)
        and kw.value.value.id == "spec" for kw in read_calls[0].keywords)
    raw_names = [f"line {n.lineno}" for n in nodes if isinstance(n, ast.Name) and n.id == "DATA_RAW"
                 and owner.get(id(n)) != "read_raw"]
    unread = [f"line {n.lineno}" for n in nodes if isinstance(n, ast.Constant) and n.value == UNREAD_RAW_FILE]
    try:
        contract_reg = contract_registry((PROJECT_ROOT / CONTRACT_REL).read_text(encoding="utf-8"))
    except (AnchorError, FileNotFoundError, json.JSONDecodeError) as exc:
        contract_reg = {"error": str(exc)}
    reg_ok = reg == contract_reg
    res["L4.12"] = (PASS if site_ok and usecols_ok and not raw_names and not unread and reg_ok else FAIL,
                    f"read_csv sites={len(read_calls)} in read_raw={site_ok} usecols from spec={usecols_ok} "
                    f"DATA_RAW elsewhere={raw_names} unread-file literal={unread} registry==contract={reg_ok}")
    res["L2.1s"] = (PASS if reg_ok else FAIL, f"registry==contract={reg_ok}")

    imports = []
    for n in nodes:
        if isinstance(n, ast.Import):
            imports += [a.name for a in n.names if a.name.split(".")[0] in FORBIDDEN_MODULES]
        if isinstance(n, ast.ImportFrom) and (n.module or "").split(".")[0] in FORBIDDEN_MODULES:
            imports.append(n.module)
    bad_calls = calls_named(FORBIDDEN_CALLS)
    res["L4.13"] = (FAIL if imports or bad_calls else PASS, f"imports={imports} calls={bad_calls}")

    methods = calls_named(FORBIDDEN_METHODS + FORBIDDEN_BUILTINS)
    joins = [f"join line {n.lineno}" for n in nodes if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
             and n.func.attr == "join" and not (isinstance(n.func.value, ast.Constant)
                                               and isinstance(n.func.value.value, str))]
    set_nodes = [f"set literal line {n.lineno}" for n in nodes if isinstance(n, (ast.Set, ast.SetComp))]
    res["L4.14"] = (FAIL if methods or joins or set_nodes else PASS, f"{methods + joins + set_nodes}")

    guarded = [f"{n.id} line {n.lineno}" for n in nodes if isinstance(n, ast.Name) and n.id in GUARDED_DIR_NAMES
               and owner.get(id(n)) != "boundary_listing"]
    writes = []
    for n in nodes:
        if isinstance(n, ast.Call):
            f = n.func
            name = f.attr if isinstance(f, ast.Attribute) else f.id if isinstance(f, ast.Name) else ""
            if name in WRITE_ATTRS and owner.get(id(n)) != "write_outputs":
                writes.append(f"{name} line {n.lineno}")
    opens = [f"open line {n.lineno}" for n in nodes if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)
             and n.func.id == "open"]
    res["L4.15"] = (FAIL if guarded or writes or opens else PASS,
                    f"guarded dirs outside boundary_listing={guarded} writes outside write_outputs={writes} "
                    f"open={opens}")

    clock = calls_named(CLOCK_ATTRS)
    time_calls = [f"time line {n.lineno}" for n in nodes if isinstance(n, ast.Call)
                  and isinstance(n.func, ast.Attribute) and isinstance(n.func.value, ast.Name)
                  and n.func.value.id == "time"]
    build_date = [f"line {n.lineno} in {owner.get(id(n))}" for n in nodes if isinstance(n, ast.Name)
                  and n.id == "BUILD_DATE" and isinstance(n.ctx, ast.Load)
                  and owner.get(id(n)) != "provenance_block"]
    res["L4.16"] = (FAIL if clock or time_calls or build_date else PASS,
                    f"clock={clock + time_calls} BUILD_DATE outside provenance={build_date}")

    n2 = calls_named(N2_METHODS)
    res["L4.17"] = (FAIL if n2 else PASS, str(n2))

    guard_ok, detail = True, []
    for name, spec in module.READ_REGISTRY.items():
        try:
            module.guard_spec(name, spec)
        except module.GuardError as exc:
            guard_ok = False
            detail.append(str(exc))
    try:
        module.guard_spec("self-test", {"usecols": ["SK_ID_CURR", module.LABEL_COLUMN], "encoding": "utf-8"})
        guard_ok = False
        detail.append("the guard accepted the label column")
    except module.GuardError:
        pass
    res["L4.18"] = (PASS if guard_ok else FAIL, str(detail) if detail else "every registry entry passes; the "
                    "guard refuses the label column before any I/O")
    return res


GUARD_GATES = ("L4.10", "L4.11", "L4.12", "L4.18")

GATES = (
    ("L1.1", "raw integrity 8/8 before and after"),
    ("L1.2", "evidence 01-06 match their pins"),
    ("L1.3", "other pinned inputs, the contract and the plan match their pins"),
    ("L1.4", "immutable paths byte-identical to the base commit"),
    ("L1.5", "frozen common module unchanged"),
    ("L1.6", "no split/processed artifact created within the boundary"),
    ("L2.1", "raw-read registry equals the contract; read log equals the registry"),
    ("L2.2", "application_train read returns exactly SK_ID_CURR"),
    ("L2.3", "dictionary schema"),
    ("L2.4", "every read returns its declared integer keys without NaN"),
    ("L3.1", "M-1 recomputed; X-1 equals M-1"),
    ("L3.2", "M-1 components match their operands"),
    ("L3.3", "M-2 recomputed; X-6 = 0; M-2 <= M-1"),
    ("L3.4", "X-2 ... X-5 equal their K8 operands"),
    ("L3.5", "M-3, M-4 recomputed; X-7, X-8"),
    ("L3.6", "preconditions P-1 ... P-3"),
    ("L3.7", "M-5, M-6 recomputed and bounded; findings carried"),
    ("L3.8", "every record complete"),
    ("L3.9", "DERIVED formulas over operand IDs re-evaluate"),
    ("L3.10", "REUSED operands resolve; historical K8 only in erratum and X-6"),
    ("L3.11", "NEW records never labelled REUSED"),
    ("L3.12", "erratum complete"),
    ("L3.13", "dictionary reconciliation; DR-8 = 0"),
    ("L3.14", "coverage matrix complete; B1/B2 cells assessed"),
    ("L3.15", "carry-forward exact cover"),
    ("L3.16", "register items complete; blockers backed by an Owner decision"),
    ("L3.17", "leakage handoff equals evidence 06"),
    ("L3.18", "no-status set derived and disjoint"),
    ("L3.19", "PHASE 2 Entry Contract complete"),
    ("L3.20", "readiness verdict recomputed"),
    ("L3.21", "governance counts 48 / 0 / 8"),
    ("L3.22", "threshold discrepancy preserved, unresolved"),
    ("L3.23", "harvest and declared anchors found"),
    ("L4.1", "Markdown tables well-formed"),
    ("L4.2", "no control or format characters"),
    ("L4.3", "relative links resolve"),
    ("L4.4", "no absolute path and no URL"),
    ("L4.5", "English number format"),
    ("L4.6", "no verdict wording"),
    ("L4.7", "no threshold value and no target metric"),
    ("L4.8", "report equals the rendering of the evidence"),
    ("L4.9", "zero figures"),
    ("L4.10", "AST: no label-column literal"),
    ("L4.11", "AST: application_train usecols literal; excluded files absent"),
    ("L4.12", "AST: single read_csv site with registry usecols"),
    ("L4.13", "AST: no forbidden import or call"),
    ("L4.14", "AST: no aggregation, join, concat or set"),
    ("L4.15", "AST: no split/processed path access; writes only in write_outputs"),
    ("L4.16", "AST: no clock; BUILD_DATE only in provenance"),
    ("L4.17", "AST: N2 absent"),
    ("L4.18", "runtime read guard"),
    ("L4.19", "artifact provenance"),
    ("L4.20", "boundary statements present"),
)


# --------------------------------------------------------------------------
# Validation
# --------------------------------------------------------------------------


def exempt_strings(ctx: Context, ev_re: dict) -> list:
    """Texts exempt from wording checks: boundary constants, contract items and verbatim quotes."""
    texts = list(BOUNDARY.values())
    for entries in pec_expected().values():
        texts += [it["statement"] for it in entries]
    cf = ev_re["carry_forward"]
    texts += [r["text"] for r in cf["harvest_records"]] + [r["destination"] for r in cf["harvest_records"]]
    texts += [it["title"] for it in cf["items"]]
    for d in cf["declared"]:
        texts += [a.get("text", "") for a in d["anchors"]]
    texts += list(ev_re["leakage_handoff"]["boundary_statements"].values())
    texts += [s["phase2_question"] for s in ev_re["leakage_handoff"]["summaries"]]
    texts += [s["how_phase2_checks"] for entries in pec_expected().values() for s in entries]
    return sorted({t: True for t in texts if t}.keys(), key=len, reverse=True)


def strip_exempt(text: str, exempt: list) -> str:
    for t in exempt:
        text = text.replace(cell(t), " ").replace(t, " ")
    return text


def md_table_problems(text: str) -> list:
    problems = []
    lines = text.split("\n")
    i = 0
    while i < len(lines):
        if lines[i].startswith("|") and i + 1 < len(lines) and re.match(r"^\|(?:\s*:?-+:?\s*\|)+$", lines[i + 1]):
            width = len(md_cells(lines[i]))
            j = i + 2
            while j < len(lines) and lines[j].startswith("|"):
                if len(md_cells(lines[j])) != width:
                    problems.append(j + 1)
                j += 1
            i = j
        else:
            i += 1
    return problems


def validate(out_dir: Path, ctx: Context | None = None, script_path: Path | None = None,
             module=None) -> list:
    script_path = script_path or Path(__file__).resolve()
    res = {}
    static = static_gates(script_path, module)
    for g in ("L4.10", "L4.11", "L4.12", "L4.13", "L4.14", "L4.15", "L4.16", "L4.17", "L4.18"):
        res[g] = static[g]
    if any(static[g][0] == FAIL for g in GUARD_GATES):
        for g, _ in GATES:
            res.setdefault(g, (FAIL, "blocked: a static guard failed; no raw file was read"))
        return [(g, title, *res[g]) for g, title in GATES]

    ctx = ctx or Context()
    listing_start = boundary_listing()
    try:
        ev = json.loads((out_dir / EVIDENCE_REL).read_text(encoding="utf-8"))
        report = (out_dir / REPORT_REL).read_text(encoding="utf-8")
    except (FileNotFoundError, json.JSONDecodeError) as exc:
        for g, _ in GATES:
            res.setdefault(g, (FAIL, f"outputs unreadable: {exc}"))
        return [(g, title, *res[g]) for g, title in GATES]

    anchor_error = ""
    try:
        ev_re, stops = assemble(ctx, script_path)
    except (AnchorError, StopCondition, KeyError) as exc:
        anchor_error = f"{type(exc).__name__}: {exc}"
        ev_re, stops = None, [anchor_error]

    before, after = ctx.integrity("before"), ctx.integrity("after")
    res["L1.1"] = (PASS if not before and not after else FAIL, f"before={before} after={after}")
    pins = pin_problems(ctx)
    ev_pins = [e for e in pins if e.startswith("evidence")]
    res["L1.2"] = (PASS if not ev_pins else FAIL, str(ev_pins))
    res["L1.3"] = (PASS if not [p for p in pins if not p.startswith("evidence")] else FAIL,
                   str([p for p in pins if not p.startswith("evidence")]))
    immutable = immutability_problems(ctx)
    res["L1.4"] = (PASS if not immutable else FAIL, str(immutable[:10]))
    frozen_ok = sha256_bytes(ctx.worktree_bytes(FROZEN_MODULE[0])) == FROZEN_MODULE[2]
    res["L1.5"] = (PASS if frozen_ok else FAIL, "")
    listing_end = boundary_listing()
    prov_listing = ev.get("provenance", {}).get("boundary_listing", {})
    res["L1.6"] = (PASS if listing_start == listing_end and prov_listing.get("before") == prov_listing.get("after")
                   else FAIL, f"listing={listing_end}")

    log_files = sorted(r["file"] for r in ctx.read_log)
    res["L2.1"] = (PASS if static["L2.1s"][0] == PASS and log_files == sorted(READ_REGISTRY) else FAIL,
                   f"{static['L2.1s'][1]} read log={log_files}")
    records = ev.get("records", {})
    a_n = resolve_key(ctx.evidence("01"), ("F", "id_phan_biet"))
    app = ctx.frames.get(APP_FILE)
    app_ok = app is not None and list(app.columns) == ["SK_ID_CURR"] and len(app) == a_n \
        and app["SK_ID_CURR"].nunique() == a_n
    res["L2.2"] = (PASS if app_ok else FAIL, f"columns={None if app is None else list(app.columns)}")
    dframe = ctx.frames.get(DICT_FILE)
    dict_ok = dframe is not None and len(dframe) == RAW_FILE_SPECS[DICT_FILE].rows \
        and sorted(dframe.columns) == sorted(READ_REGISTRY[DICT_FILE]["usecols"])
    res["L2.3"] = (PASS if dict_ok else FAIL, "")
    key_problems = []
    for name, frame in sorted(ctx.frames.items()):
        if name == DICT_FILE:
            continue
        if sorted(frame.columns) != sorted(READ_REGISTRY[name]["usecols"]):
            key_problems.append(f"{name} columns")
        for col in frame.columns:
            if not pd.api.types.is_integer_dtype(frame[col]) or int(frame[col].isna().sum()):
                key_problems.append(f"{name}.{col}")
    res["L2.4"] = (PASS if not key_problems and len(ctx.frames) == len(READ_REGISTRY) else FAIL,
                   str(key_problems))

    if ev_re is None:
        for g, _ in GATES:
            res.setdefault(g, (FAIL, f"recomputation stopped: {anchor_error}"))
        res["L3.23"] = (FAIL, anchor_error)
        return [(g, title, *res[g]) for g, title in GATES]
    rr = ev_re["records"]

    def same(rid):
        return rid in records and records[rid].get("value") == rr[rid]["value"]

    def v(rid):
        return records.get(rid, {}).get("value")

    res["L3.1"] = (PASS if same("M-1") and x_ok(records, "X-1") and same("X-1") else FAIL,
                   f"M-1={v('M-1')} recomputed={rr['M-1']['value']} X-1={v('X-1')}")
    res["L3.2"] = (PASS if v("M-1.B") == v("B_K3") and v("M-1.B_minus_U") == v("B_K6b")
                   and v("M-1") is not None and v("M-1") + v("M-1.B_minus_U") == v("M-1.B") else FAIL, "")
    res["L3.3"] = (PASS if same("M-2") and x_ok(records, "X-6") and v("M-2") is not None
                   and v("M-2") + v("M-2.R_minus_U") == v("M-2.R") and v("M-2") <= v("M-1") else FAIL,
                   f"M-2={v('M-2')} recomputed={rr['M-2']['value']} X-6={v('X-6')}")
    res["L3.4"] = (PASS if all(x_ok(records, x) and same(x) for x in ("X-2", "X-3", "X-4", "X-5")) else FAIL, "")
    res["L3.5"] = (PASS if all(same(m) for m in ("M-3", "M-3.matched", "M-4", "M-4.matched"))
                   and x_ok(records, "X-7") and x_ok(records, "X-8") else FAIL, "")
    km_pre = all(same(p) for p in ("P-1.rows", "P-1.distinct", "P-2.pairs", "P-2.distinct", "P-3.pairs",
                                   "P-3.distinct"))
    pre_ok = km_pre and v("P-1.rows") == v("P-1.distinct") and v("P-2.pairs") == v("P-2.distinct") \
        and v("P-3.pairs") == v("P-3.distinct") and rr["PV_K3"]["value"] == rr["ROWS_PREV"]["value"] \
        and rr["PC_PAIRS"]["value"] == rr["PC_PREV_K3"]["value"] \
        and rr["CC_PAIRS"]["value"] == rr["CC_PREV_K3"]["value"]
    res["L3.6"] = (PASS if pre_ok else FAIL, f"P-2 pairs={rr['P-2.pairs']['value']} "
                   f"distinct={rr['P-2.distinct']['value']}")
    m56 = True
    for m in ("M-5", "M-6"):
        value, compared = v(m), v(f"{m}.compared")
        if not (same(m) and same(f"{m}.compared")):
            m56 = False
        elif value is None and compared != 0:
            m56 = False
        elif value is not None and not (0 <= value <= compared):
            m56 = False
    items = ev.get("carry_forward", {}).get("items", [])
    for m in ("M-3", "M-4", "M-5", "M-6"):
        if v(m):
            gen = [it for it in items if it["cf_id"] == f"CF-{m}"]
            if len(gen) != 1 or gen[0]["blocks_phase2_start"]:
                m56 = False
    res["L3.7"] = (PASS if m56 else FAIL, f"M-5={v('M-5')} M-6={v('M-6')}")

    lists = list_operands(ctx)
    prov = provenance_problems(records, lists)
    res["L3.8"] = (PASS if not [p for p in prov if "missing field" in p or "class" in p or "finite" in p]
                   and sorted(records) == sorted(rr) else FAIL, str(prov[:5]))
    res["L3.9"] = (PASS if not [p for p in prov if "formula" in p or "operands" in p or "re-evaluation" in p
                                or "literal" in p] else FAIL, str(prov[:5]))
    reused_bad = [rid for rid, r in rr.items() if r["class"] == "REUSED"
                  and (rid not in records or records[rid].get("value") != r["value"]
                       or records[rid].get("source") != r["source"])]
    hist_refs = []
    for short, dims in ev.get("coverage_matrix", {}).items():
        for dim, c in dims.items():
            hist_refs += [f"{short}.{dim}" for r in c.get("record_ids", []) if r.endswith("_HIST")]
    for rid, r in records.items():
        if r.get("class") == "DERIVED CALCULATION" and rid != "X-6":
            hist_refs += [rid for o in r.get("operands", []) if o.endswith("_HIST")]
    for e in ev.get("relationship_audit", {}).get("edges", []):
        hist_refs += [e["edge"] for r in e["record_ids"] if r.endswith("_HIST")]
    res["L3.10"] = (PASS if not reused_bad and not hist_refs else FAIL,
                    f"operands differing={reused_bad} historical K8 outside erratum={hist_refs}")
    cls_bad = [rid for rid, r in records.items()
               if (re.match(r"^(M|DR|P|RI)-", rid) and r.get("class") != "NEW")
               or (re.match(r"^(X|DV)-", rid) and r.get("class") != "DERIVED CALCULATION")
               or (rid in rr and rr[rid]["class"] == "REUSED" and r.get("class") != "REUSED")]
    res["L3.11"] = (PASS if not cls_bad else FAIL, str(cls_bad))
    er = ev.get("erratum", {})
    res["L3.12"] = (PASS if er == ev_re["erratum"] and er.get("statement") == BOUNDARY["erratum"] else FAIL, "")
    dr_ids = [r for r in rr if r.startswith("DR-")]
    res["L3.13"] = (PASS if all(same(r) for r in dr_ids) and rr["DR-8"]["value"] == 0
                    and ev.get("dictionary_reconciliation") == ev_re["dictionary_reconciliation"] else FAIL,
                    f"DR-8 recomputed={rr['DR-8']['value']}")
    matrix = ev.get("coverage_matrix", {})
    mproblems = []
    for short in SHORTS:
        for dim, _ in MATRIX_DIMENSIONS:
            c = matrix.get(short, {}).get(dim)
            if not c or c.get("status") not in CELL_STATUSES or not c.get("sources"):
                mproblems.append(f"{short}.{dim}")
            elif c["status"] in ("NOT_ASSESSED", "OUT_OF_SCOPE") and not c.get("note"):
                mproblems.append(f"{short}.{dim} reason")
    b12 = (("BUR", "customer_coverage", ("M-1",)), ("BB", "customer_coverage", ("M-2",)),
           ("POS", "relationship", ("M-3", "M-5")), ("CARD", "relationship", ("M-4", "M-6")))
    for short, dim, needed in b12:
        c = matrix.get(short, {}).get(dim, {})
        if c.get("status") not in ("COVERED", "COVERED_WITH_ERRATUM") or not all(
                n in c.get("record_ids", []) for n in needed):
            mproblems.append(f"{short}.{dim} not assessed")
    if matrix != ev_re["coverage_matrix"]:
        mproblems.append("differs from the recomputed matrix")
    res["L3.14"] = (PASS if not mproblems else FAIL, str(mproblems[:6]))
    reg_stored = ev.get("carry_forward", {})
    cover = exact_cover({"items": reg_stored.get("items", []), "consumed": reg_stored.get("consumed", [])},
                        ev_re["carry_forward"]["harvest_records"], ev_re["carry_forward"]["declared"],
                        {m: v(m) for m in ("M-3", "M-4", "M-5", "M-6")})
    same_harvest = reg_stored.get("harvest_records") == ev_re["carry_forward"]["harvest_records"]
    same_items = [it["source_records"] for it in reg_stored.get("items", [])] == \
        [it["source_records"] for it in ev_re["carry_forward"]["items"]]
    res["L3.15"] = (PASS if not cover and same_harvest and same_items else FAIL,
                    f"cover={cover[:5]} harvest equal={same_harvest} items equal={same_items}")
    ifp = item_field_problems({"items": reg_stored.get("items", [])})
    res["L3.16"] = (PASS if not ifp and reg_stored.get("items") == ev_re["carry_forward"]["items"] else FAIL,
                    str(ifp[:5]))
    lh = ev.get("leakage_handoff", {})
    lh_re = ev_re["leakage_handoff"]
    counts_ok = all(len(lh_re["lists"][s]) == rr[rid]["value"] for s, rid in
                    (("SIGNAL_OBSERVED", "DV-9"), ("SIGNAL_NOT_EXCLUDED", "DV-10"),
                     ("NO_SIGNAL_OBSERVED", "DV-11"), ("NOT_ASSESSABLE", "DV-12")))
    same_counts = all(same(r) for r in ("DV-6", "DV-7", "DV-8", "DV-9", "DV-10", "DV-11", "DV-12"))
    res["L3.17"] = (PASS if lh.get("lists") == lh_re["lists"] and lh.get("summaries") == lh_re["summaries"]
                    and counts_ok and same_counts else FAIL, "")
    status_keys = {tuple(x): True for x in lh_re["status_set"]}
    raw_keys = {tuple(x): True for x in lh_re["raw_set"]}
    stored_no = lh.get("no_status", [])
    disjoint = not any((x[0], x[1]) in status_keys for x in stored_no)
    subset = all(k in raw_keys for k in status_keys)
    no_status_ok = (stored_no == lh_re["no_status"] and disjoint and subset
                    and len(stored_no) == v("DV-5") and same("DV-3") and same("DV-4") and same("DV-5")
                    and v("DV-3") == len(raw_keys) and v("DV-3") == v("DR-4.matched")
                    and lh.get("status_set") == lh_re["status_set"]
                    and all(len(x) == 3 and not any(s in x[2] for s in STATUSES) for x in stored_no))
    res["L3.18"] = (PASS if no_status_ok else FAIL, f"disjoint={disjoint} subset={subset} "
                    f"size={len(stored_no)} DV-5={v('DV-5')}")
    pp = pec_problems(ctx, ev.get("phase2_entry_contract", {}), ev)
    res["L3.19"] = (PASS if not pp else FAIL, str(pp[:5]))
    items_ok = bool(ev.get("readiness")) and ev["readiness"] == ev_re["readiness"]
    ready_impossible = not (ev.get("readiness", {}).get("verdict") == "READY" and any(
        it["owner_decision_required"] for it in items))
    res["L3.20"] = (PASS if items_ok and ready_impossible else FAIL,
                    f"stored={ev.get('readiness', {}).get('verdict')} "
                    f"recomputed={ev_re['readiness']['verdict']}")
    gov = governance_counts(ctx)
    res["L3.21"] = (PASS if (gov["dec"], gov["dec_049_plus"], gov["chua_chot"]) == (48, 0, 8) else FAIL, str(gov))
    exempt = exempt_strings(ctx, ev_re)
    plain = strip_exempt(report, exempt)
    threshold = [it for it in items if it["cf_id"] == "CF-THRESHOLD"]
    dcl1 = [d for d in reg_stored.get("declared", []) if d["id"] == "DCL-1"]
    resolution = re.findall(RESOLUTION_WORDS, plain, re.I)
    tvalue = re.findall(THRESHOLD_VALUE, plain, re.I)
    res["L3.22"] = (PASS if len(threshold) == 1 and threshold[0]["resolution_status"] == "UNRESOLVED"
                    and threshold[0]["owner_decision_required"] and len(dcl1) == 1
                    and len(dcl1[0]["anchors"]) == 3 and not resolution and not tvalue else FAIL,
                    f"resolution wording={resolution} threshold value={tvalue}")
    res["L3.23"] = (PASS, "every H-* and DCL-* anchor found exactly")

    tables = md_table_problems(report)
    res["L4.1"] = (PASS if not tables else FAIL, str(tables[:5]))
    ctrl = [hex(ord(ch)) for ch in report + serialize(ev) if (unicodedata.category(ch) in ("Cc", "Cf")
                                                          and ch not in "\n")]
    res["L4.2"] = (PASS if not ctrl else FAIL, str(ctrl[:5]))
    broken = []
    for target in re.findall(r"\]\(([^)]+)\)", report):
        if not target.startswith("#") and not (PROJECT_ROOT / "docs" / target.split("#")[0]).resolve().exists():
            broken.append(target)
    res["L4.3"] = (PASS if not broken else FAIL, str(broken))
    abs_url = re.findall(r"https?://|www\.|/Users/|/home/|/private/|[A-Za-z]:\\\\", report + serialize(ev))
    res["L4.4"] = (PASS if not abs_url else FAIL, str(abs_url[:5]))
    vn = re.findall(r"(?<![\d.,])\d{1,3}(?:\.\d{3})+(?!\d|[.,]\d|%)|\d,\d{1,2}(?!\d)|\d,\d{4,}", plain)
    res["L4.5"] = (PASS if not vn else FAIL, str(vn[:5]))
    verdict = [m for pat in VERDICT_WORDS for m in re.findall(pat, plain, re.I)]
    res["L4.6"] = (PASS if not verdict else FAIL, str(verdict[:5]))
    metric = [m for pat in METRIC_WORDS for m in re.findall(pat, plain)] + tvalue
    res["L4.7"] = (PASS if not metric else FAIL, str(metric[:5]))
    try:
        rendered = render(ev)
    except (KeyError, TypeError, ValueError, AttributeError) as exc:
        rendered = None
        render_error = f"{type(exc).__name__}: {exc}"
    else:
        render_error = ""
    res["L4.8"] = (PASS if report == rendered else FAIL, render_error)
    fig_dir = out_dir / Path(EVIDENCE_REL).parent
    images = sorted(p.name for p in fig_dir.rglob("*") if p.suffix.lower() in (".png", ".jpg", ".jpeg", ".svg",
                                                                                ".gif", ".pdf"))
    res["L4.9"] = (PASS if not images and "![" not in report else FAIL, str(images))
    p = ev.get("provenance", {})
    prov_ok = (p.get("script", {}).get("sha256") == sha256_bytes(script_path.read_bytes())
               and p.get("contract", {}).get("sha256") == CONTRACT_SHA256
               and p.get("plan", {}).get("sha256") == PLAN_SHA256 and p.get("build_date") == ev_re["provenance"]["build_date"]
               and p.get("base_commit") == BASE_COMMIT)
    res["L4.19"] = (PASS if prov_ok else FAIL, "")
    missing = [k for k, text in BOUNDARY.items() if text not in report]
    res["L4.20"] = (PASS if not missing else FAIL, str(missing))
    return [(g, title, *res[g]) for g, title in GATES]


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------


def build(out_dir: Path) -> int:
    static = static_gates(Path(__file__).resolve())
    guard_fail = [g for g in GUARD_GATES if static[g][0] == FAIL]
    if guard_fail:
        print(f"STOP - static guard failed before any raw read: {guard_fail}")
        return 2
    ctx = Context()
    try:
        ev, stops = assemble(ctx, Path(__file__).resolve())
    except (AnchorError, StopCondition, GuardError, KeyError) as exc:
        print(f"STOP - {type(exc).__name__}: {exc}")
        return 2
    if stops:
        print("STOP - " + " | ".join(stops))
        return 2
    report = render(ev)
    write_outputs(out_dir, ev, report)
    rec = ev["records"]
    print(f"M-1 {rec['M-1']['value']:,}  M-2 {rec['M-2']['value']:,}  M-3 {rec['M-3']['value']:,}  "
          f"M-4 {rec['M-4']['value']:,}  M-5 {rec['M-5']['value']}  M-6 {rec['M-6']['value']}  "
          f"DR-8 {rec['DR-8']['value']}")
    print(f"verdict {ev['readiness']['verdict']} · items {len(ev['carry_forward']['items'])}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("mode", choices=["build", "validate"])
    ap.add_argument("--out-dir", type=Path, default=PROJECT_ROOT)
    args = ap.parse_args()
    if args.mode == "build":
        return build(args.out_dir)
    results = validate(args.out_dir)
    for gate, title, state, detail in results:
        print(f"  {state:<15}{gate} {title}" + (f"   [{detail}]" if detail and state != PASS else ""))
    fails = sum(1 for r in results if r[2] == FAIL)
    nas = sum(1 for r in results if r[2] == NA)
    print(f"\nPASS {len(results) - fails - nas} · FAIL {fails} · NOT_APPLICABLE {nas} "
          f"({len(results)} gate executions; {len(GATES)} gates defined)")
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
