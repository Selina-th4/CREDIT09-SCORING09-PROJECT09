"""Intake checks and evidence for the handed-off feature table, input contract and folds.

The run mode checks the pinned inputs, the input contract, the folds and the identifiers, gathers the evidence of
the open slots, writes the evidence file and its report, and writes two records outside the repository, in a folder
given on the command line. The validate mode re-renders the report from the evidence file and compares the bytes.
"""

from __future__ import annotations

import argparse
import dataclasses
import hashlib
import json
import os
import sys
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[1]
RECORDS_DIR = Path.home() / "CREDIT09-local-drafts"

FEATURE_TABLE = "data/processed/feature_table.parquet"
SPLITS = "artifacts/splits.json"
FROZEN_CONTRACT = "docs/evidence/15-quality-leakage-audit/feature_contract.json"
EVIDENCE = "docs/evidence/17-phase-3-intake/evidence.json"
REPORT = "docs/17-phase-3-intake.md"
EXTRACT = RECORDS_DIR / "step31-execution" / "inputs" / "evidence16-pins-and-closure.json"
EXTRACT_SHA256 = "5b28573e0f63924d404e964e47131ba564e6d81dd972584418ce872b36845664"
PINNED = (FROZEN_CONTRACT, FEATURE_TABLE, SPLITS)
NEW_FILES = ("scripts/phase3_intake.py", "tests/test_phase3_intake.py")
SCAN_FUNCTION = "src.pipeline.splits.access_scan"

CATEGORY_RECORD = "step31-a10-owner-record.json"
CONSTANT_RECORD = "step31-a14-owner-record.json"
OWNER_PLACEHOLDER = "<OWNER_FOLDER>"

STEP = "STEP 3.1"
TITLE = "Handoff intake and evidence"
PASS, FAIL, BLOCKED, PENDING = "PASS", "FAIL", "BLOCKED", "PENDING"
CHUNK = 1 << 20
VALUE_365243 = 365243
RESERVED_TOKENS = ("__MISSING__", "__RARE__", "__UNKNOWN__")
THRESHOLDS = (10, 50, 100, 500)
CLASSES = ("0", "1–4", "5–19", "≥ 20")
CONSTANT_CASES = ("all_0", "all_1", "no_non_missing")
NUMERIC_DTYPES = ("int64", "double")
UNRESOLVED_STATE = "SEMANTICALLY UNRESOLVED"
LINEAGE_FIELDS = ("source_tables", "source_columns", "derived_from", "transform_ref", "missing_semantics",
                  "is_raw_input")
ENTRY_TYPES = {"name": str, "kind": str, "dtype": str, "source_tables": list, "source_columns": list,
               "derived_from": list, "transform_ref": str, "missing_semantics": str, "is_raw_input": bool,
               "ablation_groups": list}

# Expected values; each is derived from the frozen contract, and a difference is reported instead of assumed.
EXPECTED = {
    "predictors": 506,
    "tally": {"ELIGIBLE": 460, "ELIGIBLE_WITH_AUDIT": 43, "INELIGIBLE": 3, "OWNER_DEFERRED": 0},
    "usable": 503,
    "strings": 15,
    "ablation_usable": {"A": 390, "B": 407, "C": 486, "D": 503},
    "ext_source": ("EXT_SOURCE_1", "EXT_SOURCE_2", "EXT_SOURCE_3"),
}

# Official column descriptions quoted in the 365243 evidence, keyed by the source column as the lineage names it;
# each value holds the quoted text and where it was read.
_DESCRIPTION_ROWS = (
    # lineage key, index, Table, Row, Description, Special, as in HomeCredit_columns_description.csv
    ("DAYS_BIRTH", 20, "application_{train|test}.csv", "DAYS_BIRTH",
     "Client's age in days at the time of application", "time only relative to the application"),
    ("DAYS_EMPLOYED", 21, "application_{train|test}.csv", "DAYS_EMPLOYED",
     "How many days before the application the person started current employment",
     "time only relative to the application"),
    ("DAYS_REGISTRATION", 22, "application_{train|test}.csv", "DAYS_REGISTRATION",
     "How many days before the application did client change his registration",
     "time only relative to the application"),
    ("DAYS_ID_PUBLISH", 23, "application_{train|test}.csv", "DAYS_ID_PUBLISH",
     "How many days before the application did client change the identity document with which he applied for the "
     "loan", "time only relative to the application"),
    ("DAYS_LAST_PHONE_CHANGE", 98, "application_{train|test}.csv", "DAYS_LAST_PHONE_CHANGE",
     "How many days before application did client change phone", ""),
    ("bureau.csv:DAYS_CREDIT", 129, "bureau.csv", "DAYS_CREDIT",
     "How many days before current application did client apply for Credit Bureau credit",
     "time only relative to the application"),
    ("bureau.csv:DAYS_CREDIT_ENDDATE", 131, "bureau.csv", "DAYS_CREDIT_ENDDATE",
     "Remaining duration of CB credit (in days) at the time of application in Home Credit",
     "time only relative to the application"),
    ("bureau.csv:DAYS_ENDDATE_FACT", 132, "bureau.csv", "DAYS_ENDDATE_FACT",
     "Days since CB credit ended at the time of application in Home Credit (only for closed credit)",
     "time only relative to the application"),
    ("bureau.csv:DAYS_CREDIT_UPDATE", 140, "bureau.csv", "DAYS_CREDIT_UPDATE",
     "How many days before loan application did last information about the Credit Bureau credit come",
     "time only relative to the application"),
    ("previous_application.csv:DAYS_DECISION", 194, "previous_application.csv", "DAYS_DECISION",
     "Relative to current application when was the decision about previous application made",
     "time only relative to the application"),
    ("installments_payments.csv:DAYS_INSTALMENT", 218, "installments_payments.csv", "DAYS_INSTALMENT",
     "When the installment of previous credit was supposed to be paid (relative to application date of current loan)",
     "time only relative to the application"),
    ("installments_payments.csv:DAYS_ENTRY_PAYMENT", 219, "installments_payments.csv", "DAYS_ENTRY_PAYMENT",
     "When was the installments of previous credit paid actually (relative to application date of current loan)",
     "time only relative to the application"),
)
OFFICIAL_DESCRIPTIONS: dict = {
    key: {"text": text, "source": f"HomeCredit_columns_description.csv, index {index}, Table {table}, Row {row}, "
                                  f"Special: {special or 'none'}; copied verbatim by the Owner on 2026-10-23"}
    for key, index, table, row, text, special in _DESCRIPTION_ROWS
}
# The official description of TARGET, quoted in the source of the positive-class fact.
TARGET_DESCRIPTION = {
    "text": "Target variable (1 - client with payment difficulties: he/she had late payment more than X days on at "
            "least one of the first Y installments of the loan in our sample, 0 - all other cases)",
    "source": "HomeCredit_columns_description.csv, index 2, Table application_{train|test}.csv, Row TARGET, "
              "Special: none; copied verbatim by the Owner on 2026-10-23",
}

AFFECTED_COLUMNS = (
    ("DAYS_EMPLOYED", "CF-H-8.D8"),
    ("bureau.csv:DAYS_CREDIT_UPDATE", "CF-H-8.D2"),
)
AFFECTED_PENDING = ("CF-H-8.D5: the bureau columns with extreme lower bounds are not named in the sources read for "
                    "this intake")

OBLIGATIONS = (
    {
        "id": "CF-H-6.r4 (one component)",
        "kind": "work obligation",
        "receiving_step": "STEP 3.2 contract: slot S4 filled before any fit",
        "completion_criterion": "for each used affected feature, a handling decision recorded before its use; "
        "otherwise a recorded check, with its scope, showing that no affected feature is used",
        "status": "open; the inventory of the predictors built from the affected columns is recorded here (A.11)",
    },
    {
        "id": "CF-NA component 2",
        "kind": "work obligation",
        "receiving_step": "STEP 3.1 for the feature sets of the frozen contract; STEP 3.2 for every model feature set",
        "completion_criterion": "for every PHASE 3 feature set, a recorded check that SK_ID_CURR is not a predictor, "
        "or an Owner eligibility decision recorded before such use",
        "status": "checked here on the frozen contract (A.2); open for the STEP 3.2 feature sets",
    },
    {
        "id": "CF-QUESTIONS subitems H-12.CS-03.AVAILABILITY, H-12.CS-06.OUTCOME, H-12.CS-13.AVAILABILITY",
        "kind": "work obligation",
        "receiving_step": "STEP 3.7, before any risk conclusion, unless the Owner assigns an earlier STEP",
        "completion_criterion": "for each subitem, a recorded note of its sources, statuses, scope, limits, the "
        "consequence for using the result and the Owner decision still needed; the Owner decides the interpretation "
        "before such use",
        "status": "open",
    },
    {
        "id": "F-01 (STEP 2.6)",
        "kind": "work obligation on a deferred item",
        "receiving_step": "STEP 3.1 for the four-level record (A.12); then the Owner decides a remedy or a move to a "
        "maintenance checkpoint",
        "completion_criterion": "the three cases kept apart: not yet assessed; assessed with no effect on the data or "
        "on model decisions; assessed with an effect",
        "status": "the four-level record is framed here; the evidence-13 values are read by the Owner at the AG-2 "
        "review",
    },
    {
        "id": "CF-H-5.r4 component 2",
        "kind": "deferred item (DLP) with work",
        "receiving_step": "STEP 3.2: model code and runner, fitting inside the fold-train",
        "completion_criterion": "the PHASE 3 pipeline records that every imputer and encoder is fitted inside the "
        "fold-train",
        "status": "open",
    },
    {
        "id": "CF-365243 (one component)",
        "kind": "deferred item (DLP) with work",
        "receiving_step": "STEP 3.2 contract: slot S2 filled before any pipeline uses it",
        "completion_criterion": "a recorded PHASE 3 handling decision",
        "status": "open; the evidence and the option table are recorded here (A.9)",
    },
    {
        "id": "STEP 2.5 note",
        "kind": "deferred item (DLP) with work",
        "receiving_step": "STEP 3.1: the publication rule (A.13)",
        "completion_criterion": "a recorded publication rule",
        "status": "the rule is stated here (A.13) and recorded with the closure of STEP 3.1",
    },
    {
        "id": "L4 (STEP 2.5)",
        "kind": "deferred item (DLP) with work",
        "receiving_step": "STEP 3.2 (proposed; the PHASE 3 plan names no STEP)",
        "completion_criterion": "a recorded impact evaluation",
        "status": "open",
    },
)

TRIAGE_RULE = (
    "T3 when the component is the subject of a row of the PHASE 3 open-obligations register, a meaning that a row "
    "names as related, or an input that a row's work uses; otherwise T1 when the open meaning bears on whether or how "
    "a PHASE 3 predictor is built, kept or used; otherwise T2 when it bears only on how results are described or "
    "explained; otherwise T4, no PHASE 3 effect"
)

_SAME_INPUT = "an input to PHASE 2 whose reading bears on "
TRIAGE = (
    ("CF-M-3", "semantic cause", "T2", "the structural handling is resolved; the open cause bears on explanation only"),
    ("CF-M-4", "semantic cause", "T2", "the structural handling is resolved; the open cause bears on explanation only"),
    ("CF-H-10.U1", "whole item", "T2", "the DAYS_ sign convention bears on how effects are explained"),
    ("CF-H-10.U2", "whole item", "T2", "the outcome window bears on how the label is described"),
    ("CF-H-10.U9", "whole item", "T3", "its members D2, D5 and D8 are meanings related to the CF-H-6.r4 row"),
    ("CF-H-11.KEY_ROLE", "whole item", "T3", "the CF-NA component 2 row keeps the key out of every feature set"),
    ("CF-H-11.NO_TIMING", "whole item", "T1", "the availability timing of a predictor column"),
    ("CF-H-11.OUTCOME_EVENTS", "whole item", "T1", "outcome-linked wording of a predictor column"),
    ("CF-H-11.OUTCOME_TIMING", "whole item", "T1", "when a predictor column is fixed relative to the outcome"),
    ("CF-D6", "whole item", "T2", "the reference point of the DAYS_ columns bears on interpretation"),
    ("CF-H-10.U5", "whole item", "T1", "availability and construction of the EXT_SOURCE predictors"),
    ("CF-H-8.D7", "whole item", "T2", "the sign of DAYS_BIRTH bears on how age effects are explained"),
    ("CF-H-8.D8", "whole item", "T3", "a meaning related to the CF-H-6.r4 row; DAYS_EMPLOYED holds 365243"),
    ("CF-H-8.D4", "whole item", "T1", "value semantics of the installments predictor columns"),
    ("CF-H-11.PER_TABLE_NO_POINT", "whole item", "T1", "timing of the monthly-table predictor columns"),
    ("CF-H-4.r3", "whole item", "T1", "zero modes in columns that feed POS and card predictors"),
    ("CF-H-4.r5", "whole item", "T1", "month gaps under predictors built over monthly rows"),
    ("CF-H-4.r6", "whole item", "T2", "the cause of the POS and card loan-key overlap bears on interpretation"),
    ("CF-DCL-3", "whole item", "T4", "orphan rows lie outside the Development membership and feed no predictor"),
    ("CF-D1", "whole item", "T1", "the value 0 of MONTHS_BALANCE under monthly predictors"),
    ("CF-H-10.U4", "whole item", "T1", "observation time of the bureau predictor columns"),
    ("CF-H-8.D2", "whole item", "T3", "a meaning related to the CF-H-6.r4 row"),
    ("CF-H-8.D3", "whole item", "T1", "value semantics of the DAYS_CREDIT_ENDDATE predictors"),
    ("CF-H-8.D5", "whole item", "T3", "a meaning related to the CF-H-6.r4 row"),
    ("CF-H-1.r3", "whole item", "T3", _SAME_INPUT + "the CF-H-6.r4 and CF-365243 rows"),
    ("CF-H-2.r3", "whole item", "T3", _SAME_INPUT + "the CF-H-6.r4 row"),
    ("CF-H-3.r3", "whole item", "T3", _SAME_INPUT + "the CF-H-6.r4 row"),
    ("CF-H-4.r7", "whole item", "T3", _SAME_INPUT + "the CF-H-6.r4 row"),
    ("CF-H-1.r4", "whole item", "T3", _SAME_INPUT + "the CF-H-5.r4 row (imputers fitted in the fold-train)"),
    ("CF-H-2.r5", "whole item", "T3", _SAME_INPUT + "the CF-H-5.r4 row (imputers fitted in the fold-train)"),
    ("CF-H-3.r5", "whole item", "T3", _SAME_INPUT + "the CF-H-5.r4 row (imputers fitted in the fold-train)"),
    ("CF-H-4.r8", "whole item", "T3", _SAME_INPUT + "the CF-H-5.r4 row (imputers fitted in the fold-train)"),
    ("CF-H-1.r5", "whole item", "T4", "a PHASE 2 input already used; no PHASE 3 decision rests on it"),
    ("CF-H-2.r6", "whole item", "T4", "an aggregation-design input of PHASE 2; the predictors are fixed"),
    ("CF-H-3.r6", "whole item", "T4", "an aggregation-design input of PHASE 2; the predictors are fixed"),
    ("CF-H-2.r4", "whole item", "T4", "a limit of a PHASE 2 screening method that PHASE 3 does not rerun"),
    ("CF-H-3.r4", "whole item", "T4", "a limit of a PHASE 2 screening method that PHASE 3 does not rerun"),
    ("CF-H-2.r8", "whole item", "T1", "relations between predictor columns bear on collinear predictors"),
    ("CF-H-3.r8", "whole item", "T1", "relations between predictor columns bear on collinear predictors"),
    ("CF-H-1.r7", "whole item", "T1", "relations between predictor columns bear on collinear predictors"),
    ("CF-H-11.AS_OF_UNANCHORED", "whole item", "T1", "timing of the bureau predictor columns"),
    ("CF-H-11.CONTRADICTED_DAYS", "whole item", "T1", "timing of the bureau predictor columns"),
    ("CF-H-11.CONTRADICTED_MONTHS", "whole item", "T1", "timing of the monthly predictor columns"),
    ("CF-H-11.EVENT_UNRESOLVED", "whole item", "T1", "event timing of the previous-application predictor columns"),
    ("CF-H-11.REALIZED_ONE_SIDE", "whole item", "T1", "event timing of the installments predictor columns"),
    ("CF-H-11.SCHEDULED_NO_AS_OF", "whole item", "T1", "event timing of the installments predictor columns"),
    ("CF-H-11.ZERO_NOT_DEFINED", "whole item", "T1", "value semantics of a previous-application predictor column"),
    ("CF-H-11.SAME_PERSON", "whole item", "T2", "identity across keys bears on reporting, not on fitting"),
    ("CF-H-6.r4", "whole item", "T3", "the subject of a row of the register"),
    ("CF-H-3.r1", "whole item", "T2", "the meaning of repeated candidate-key rows bears on interpretation"),
    ("CF-QUESTIONS", "whole item", "T3", "the subject of a row of the register"),
    ("CF-H-4.r1", "meaning of NaN", "T3", _SAME_INPUT + "the CF-H-5.r4 row (imputers fitted in the fold-train)"),
    ("CF-H-4.r2", "meaning of negative values", "T1", "value semantics of the card money predictor columns"),
    ("CF-H-11.IDENTICAL_ROWS", "outcome comparison", "T4", "no PHASE 3 decision rests on the outcome comparison"),
    ("CF-H-5.r4", "aggregation and feature engineering in STEP 2.3 to 2.7", "T3", "the subject of a row of the "
     "register"),
    ("CF-NA", "open leakage question", "T3", "the CF-NA component 2 row governs the use of these predictors"),
    ("CF-NA", "eligibility handling at STEP 2.8 CP2", "T3", "the CF-NA component 2 row governs the use of these "
     "predictors"),
    ("CF-SNE", "open leakage question", "T1", "a leakage question on predictors kept by the eligibility decisions"),
)

VALUE_365243_OPTIONS = (
    {"option": "keep", "schema": "unchanged", "features": "unchanged", "missingness": "unchanged",
     "interpretability": "the value keeps an unasserted meaning inside a numeric scale",
     "baseline_comparability": "same as the STEP 2.8 baseline", "additivity": "unchanged"},
    {"option": "to missing", "schema": "unchanged", "features": "unchanged",
     "missingness": "adds missing values in the affected features",
     "interpretability": "removes the value from the numeric scale; the reason for missingness is lost",
     "baseline_comparability": "differs from the STEP 2.8 baseline", "additivity": "unchanged"},
    {"option": "missing plus indicator", "schema": "one indicator per affected feature",
     "features": "one more per affected feature",
     "missingness": "adds missing values; the indicator keeps the information",
     "interpretability": "the indicator carries the value separately",
     "baseline_comparability": "differs from the STEP 2.8 baseline", "additivity": "one more term per feature"},
    {"option": "keep plus indicator", "schema": "one indicator per affected feature",
     "features": "one more per affected feature", "missingness": "unchanged",
     "interpretability": "the indicator flags the value; the scale keeps it",
     "baseline_comparability": "differs from the STEP 2.8 baseline", "additivity": "one more term per feature"},
    {"option": "fold-fitted clip", "schema": "unchanged", "features": "unchanged", "missingness": "unchanged",
     "interpretability": "the value is bounded by a parameter fitted in each fold-train",
     "baseline_comparability": "differs from the STEP 2.8 baseline", "additivity": "unchanged"},
    {"option": "branch-specific", "schema": "differs between model branches",
     "features": "differs between model branches", "missingness": "differs between model branches",
     "interpretability": "each branch documents its own handling",
     "baseline_comparability": "depends on the branch", "additivity": "depends on the branch"},
)

CATEGORY_STATUS = "A.10: recorded in the Owner-only record"
CONSTANT_STATUS = "A.14: recorded in the Owner-only record"
CATEGORY_STATEMENT = (
    "The category-frequency evidence was recorded in the Owner-only record. It is not published, because no "
    "assessment has been recorded that its publication would expose neither the data size nor Holdout membership "
    "(OD-P3-110 items (1) and (3)); the output is delivered only as OD-P3-110 item (2) provides."
)
PUBLICATION_RULE = (
    "Published: only rates, shares and hashes, as fields of the evidence-17 allow-list, besides statuses and text. "
    "Never published: an absolute Development count, a category-band count, a share class, or anything of the two "
    "Owner-only records. Rates and shares are rounded to four decimals; a value that rounds to zero is shown as "
    "\"< 0.0001\"."
)
F01_LEVELS = (
    ("Evidence 13", "the recorded POS and card values of orphans.rows_null_key and key_checks.loan_customer_unique, "
     "with their provenance, are read by the Owner at the AG-2 review; this run does not read evidence 13"),
    ("Hash pins", "the evidence 13 inputs in the evidence 16 hash chain show the integrity of the record, not the "
     "correctness of the counts; confirmed by the Owner at the AG-2 review"),
    ("Not re-verified", "no new independent check and no recount; no staged block is read"),
    ("Conditional acceptance (Owner)", "the initial assessment holds only within the recorded evidence; no claim "
     "that there is certainly no effect; re-review before PHASE 4 if the obligation stays unresolved or new evidence "
     "appears"),
)

EVALUATED_AT = {
    "I1": "the Pha 2 run, before any other read of the inputs",
    "I2": "the Pha 2 run",
    "I3": "(a) the Pha 2 run; (b) after the run and the Owner's S-1, by the Owner's J-2 comparison, before AG-2",
    "I4": "the Pha 2 run, when evidence 17 is written",
    "I5": "the Pha 2 run, when evidence 17 is written",
    "I6": "the Pha 2 run, when evidence 17 is written",
    "I7": "the AG-2 review, by the Owner, before the grant",
    "I8": "the end of the Pha 2 run, after evidence 17 and docs/17 are written",
    "I9": "Pha 0; immediately before the Pha 2 run; after the Pha 2 run; closure",
    "I10": "Pha 2, at the validate-mode re-render after docs/17 is written",
    "I11": "Pha 2, after the last node ID of the test scope has run and before the Development run",
    "I12-a": "the Pha 2 run, when the A.10 generator writes the Owner-only record",
    "I12-b": "the end of the Pha 2 run, when the card's output is due",
    "I12": "I12-a and I12-b, by the parts rule",
}

FIELD_NAMES = frozenset({
    "additivity", "affected", "baseline_comparability", "binary_predictors", "category_frequency", "cf_365243",
    "cf_h_6_r4_inventory", "cf_id", "check", "checked_fields", "checks", "class", "column", "complete",
    "completion_criterion", "component", "components", "constant_columns", "derived_from", "derived_from_drop_list",
    "development_ids_sha256", "drop_list", "environment", "evaluated_at", "evidence_13_reading", "ext_source_lineage",
    "f01", "fact", "facts", "features", "files", "finished_utc", "flags", "fold_assignment_sha256", "fold_label",
    "folds", "function", "gate", "gates", "id", "identified", "input_contract", "interpretability", "inventory",
    "is_raw_input", "item", "kind", "level", "levels", "lineage", "missing_semantics", "missingness", "mode", "note",
    "numpy", "obligations", "official_descriptions", "open_record", "option", "options", "owner_comparison", "pandas",
    "part", "parts", "path", "pending", "pins", "pinned_sha256", "point", "policy", "positive_rate", "positive_rates",
    "predictor", "predictors", "presence_aggregates", "publication_rule", "pyarrow", "python", "reason",
    "receiving_step", "recomputed_sha256", "reserved_token_present", "result", "rule", "run", "schema", "sha256",
    "share", "share_by_fold", "share_missing", "share_of_rows", "source", "source_columns", "source_tables",
    "started_utc", "statement", "states_unchanged", "static_scan", "status", "step", "stop", "text", "title",
    "token_flags", "transform_ref", "triage",
})
RATE_FIELDS = frozenset({"positive_rate", "share", "share_missing", "share_of_rows"})


class Stop(Exception):
    """A stop of the run: where it occurred, its kind and the gate it sets; it never carries a value."""

    def __init__(self, point: str, kind: str, gate: str = "", status: str = BLOCKED, error: bool = False):
        super().__init__(point)
        self.point, self.kind, self.gate, self.status, self.error = point, kind, gate, status, error


class Refused(Exception):
    def __init__(self, kind: str):
        super().__init__(kind)
        self.kind = kind


class ArgumentFailure(Exception):
    pass


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise ArgumentFailure("invalid arguments")


@dataclass(frozen=True)
class Layout:
    root: Path = ROOT
    records_dir: Path = RECORDS_DIR
    extract: Path = EXTRACT
    extract_sha256: str = EXTRACT_SHA256
    owner_folder: Path | None = None


@dataclass
class Opener:
    """Opens only allow-listed paths, all through one function, and keeps the open record."""

    layout: Layout
    record: list = field(default_factory=list)

    def _open(self, path: Path, mode: str, allowed):
        resolved = Path(path).resolve()
        if resolved not in {Path(item).resolve() for item in allowed}:
            raise Stop("open", "a path outside the allow-list", gate="I9", status=FAIL)
        return open(resolved, mode)

    def _label(self, path: Path) -> str:
        resolved = Path(path).resolve()
        for base, prefix in ((self.layout.root.resolve(), ""), (Path.home().resolve(), "~/")):
            if base in resolved.parents:
                return prefix + resolved.relative_to(base).as_posix()
        return resolved.name

    def read(self, path: Path) -> bytes:
        root = self.layout.root
        allowed = (self.layout.extract, root / FROZEN_CONTRACT, root / EVIDENCE, root / REPORT)
        with self._open(path, "rb", allowed) as handle:
            data = handle.read()
        self.record.append({"path": self._label(path), "mode": "read", "sha256": sha256_hex(data)})
        return data

    def hash_only(self, rel: str) -> str:
        with self._open(self.layout.root / rel, "rb", [self.layout.root / item for item in PINNED]) as handle:
            digest = stream_sha256(handle)
        self.record.append({"path": rel, "mode": "hash only", "sha256": digest})
        return digest

    def load_membership(self, loader, pinned: str) -> tuple:
        try:
            ids, folds = loader(self.layout.root)
            ids = np.asarray(ids, dtype=np.int64)
            folds = np.asarray(folds, dtype=np.int64)
        except Exception as exc:
            raise Stop("load_development", type(exc).__name__, status="ERROR", error=True) from None
        with self._open(self.layout.root / SPLITS, "rb", [self.layout.root / SPLITS]) as handle:
            digest = stream_sha256(handle)
        if digest != pinned:
            raise Stop("load_development", "the file changed after the pin check", gate="I1", status=FAIL)
        self.record.append({"path": SPLITS, "mode": "parsed by load_development only; hashed after the call",
                            "sha256": digest})
        return ids, folds

    def read_feature_table(self, columns: list, pinned: str):
        path = self.layout.root / FEATURE_TABLE
        with self._open(path, "rb", [path]) as handle:
            digest = stream_sha256(handle)
            if digest != pinned:
                raise Stop("feature table", "the file changed after the pin check", gate="I1", status=FAIL)
            handle.seek(0)
            parquet = pq.ParquetFile(handle)
            if not set(columns) <= set(parquet.schema_arrow.names):
                raise Stop("feature table", "a column of the frozen contract is absent from the feature table",
                           gate="I2", status=FAIL)
            table = parquet.read(columns=columns)
        self.record.append({"path": FEATURE_TABLE, "mode": "read: the columns of the frozen contract",
                            "sha256": digest})
        return table

    def write_owner_record(self, name: str, data: bytes) -> None:
        problem = owner_folder_problem(self.layout.owner_folder, self.layout)
        if problem:
            raise Refused(problem)
        target = Path(self.layout.owner_folder) / name
        try:
            handle = self._open(target, "xb", [target])
        except FileExistsError:
            raise Refused("target: the record already exists") from None
        with handle:
            handle.write(data)
        self.record.append({"path": f"{OWNER_PLACEHOLDER}/{name}", "mode": "write; no hash"})

    def write_output(self, rel: str, data: bytes) -> None:
        if rel not in (EVIDENCE, REPORT):
            raise Stop("write", "a path outside the allow-list", gate="I9", status=FAIL)
        target = self.layout.root / rel
        temporary = target.with_name(f".{target.name}.tmp")
        target.parent.mkdir(parents=True, exist_ok=True)
        handle = self._open(temporary, "xb", [temporary])
        try:
            with handle:
                handle.write(data)
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(temporary, target)
        except BaseException:
            temporary.unlink(missing_ok=True)
            raise


def owner_folder_problem(folder, layout: Layout) -> str:
    if folder is None:
        return "folder: not given"
    resolved = Path(folder).resolve()
    if not resolved.is_dir():
        return "folder: not an existing folder"
    for base, name in ((layout.root, "the repository"), (layout.records_dir, "the implementer's records folder")):
        anchor = Path(base).resolve()
        if resolved == anchor or anchor in resolved.parents:
            return f"folder: inside {name}"
    return ""


def leaks_folder(folder, data: bytes) -> bool:
    # Only absolute forms are compared: a short relative name could occur in ordinary text.
    if folder is None:
        return False
    forms = {str(Path(folder).resolve())} | ({str(folder)} if Path(folder).is_absolute() else set())
    return any(form.encode("utf-8") in data for form in forms if len(form) > 1)


def stream_sha256(handle) -> str:
    digest = hashlib.sha256()
    for chunk in iter(lambda: handle.read(CHUNK), b""):
        digest.update(chunk)
    return digest.hexdigest()


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def rounded(value):
    value = float(value)
    if value == 0:
        return 0.0
    result = round(value, 4)
    return "< 0.0001" if result == 0 else result


def class_of(count: int) -> str:
    if count == 0:
        return CLASSES[0]
    if count <= 4:
        return CLASSES[1]
    if count <= 19:
        return CLASSES[2]
    return CLASSES[3]


def ids_text(ids) -> bytes:
    return "".join(f"{int(i)}\n" for i in ids).encode("utf-8")


def folds_text(ids, folds) -> bytes:
    return "".join(f"{int(i)},{int(f)}\n" for i, f in zip(ids, folds)).encode("utf-8")


def membership_hashes(ids: np.ndarray, folds: np.ndarray) -> dict:
    order = np.argsort(ids, kind="stable")
    return {
        "development_ids_sha256": sha256_hex(ids_text(ids[order])),
        "fold_assignment_sha256": sha256_hex(folds_text(ids[order], folds[order])),
    }


def column(table, name: str) -> pd.Series:
    return table.column(name).to_pandas()


def extract_parts(extract) -> tuple:
    try:
        pins = [(pin["path"], pin["sha256"]) for pin in extract["inputs"]["pins"]]
    except (KeyError, TypeError):
        raise Stop("evidence 16 extract", "inputs.pins: not the expected keys", gate="I1") from None
    try:
        components = [(item["cf_id"], part["name"], part["state"])
                      for item in extract["closure_matrix"]["items"] for part in item["components"]]
    except (KeyError, TypeError):
        raise Stop("evidence 16 extract", "closure_matrix.items: not the expected keys", gate="I5") from None
    if not all(isinstance(value, str) for row in pins for value in row):
        raise Stop("evidence 16 extract", "inputs.pins: a value is not a string", gate="I1")
    if not all(isinstance(value, str) for row in components for value in row):
        raise Stop("evidence 16 extract", "closure_matrix.items: a value is not a string", gate="I5")
    return pins, components


def pin_result(pins: list, rel: str, recomputed: str) -> str:
    listed = [sha for path, sha in pins if path == rel]
    if len(listed) != 1:
        return "MISSING" if not listed else "REPEATED"
    return "EQUAL" if listed[0] == recomputed else "DIFFERENT"


def contract_view(contract) -> dict:
    try:
        header = contract["header"]
        view = {"entries": contract["entries"], "fields": contract["fields"], "ablation": header["ablation"],
                "eligibility": header["eligibility"], "policies": header["policies"]}
    except (KeyError, TypeError):
        raise Stop("frozen contract", "entries, fields, header: not the expected keys", gate="I2") from None
    problem = contract_schema_problem(view)
    if problem:
        raise Stop("frozen contract", problem, gate="I2")
    return view


def contract_schema_problem(view: dict) -> str:
    if not isinstance(view["fields"], list) or not set(ENTRY_TYPES) | {"categories"} <= set(view["fields"]):
        return "fields: a field used by this intake is not listed"
    if not isinstance(view["entries"], list):
        return "entries: not a list"
    for entry in view["entries"]:
        if not isinstance(entry, dict):
            return "entries: an entry is not an object"
        for name, kind in ENTRY_TYPES.items():
            if not isinstance(entry.get(name), kind):
                return f"entries.{name}: missing or of another type"
        lists = ("source_tables", "source_columns", "derived_from", "ablation_groups")
        if not all(isinstance(value, str) for key in lists for value in entry[key]):
            return "entries: a lineage or ablation element is not a string"
        if entry.get("categories") is not None and not isinstance(entry["categories"], list):
            return "entries.categories: of another type"
    eligibility = view["eligibility"]
    if not (isinstance(eligibility, dict) and isinstance(eligibility.get("groups"), list)
            and isinstance(eligibility.get("states"), list) and isinstance(eligibility.get("tally"), dict)):
        return "header.eligibility: not the expected keys"
    for group in eligibility["groups"]:
        if not (isinstance(group, dict) and isinstance(group.get("state"), str)
                and isinstance(group.get("features"), list)):
            return "header.eligibility.groups: not the expected keys"
    ablation = view["ablation"]
    if not (isinstance(ablation, dict) and all(isinstance(value, dict) and isinstance(value.get("predictors"), int)
                                               for value in ablation.values())):
        return "header.ablation: not the expected keys"
    if not (isinstance(view["policies"], dict) and isinstance(view["policies"].get("value_365243"), str)):
        return "header.policies: not the expected keys"
    return ""


def predictors_of(view: dict) -> list:
    return [entry for entry in view["entries"] if entry["kind"] == "predictor"]


def ineligible_names(view: dict) -> set:
    return {name for group in view["eligibility"]["groups"] if group["state"] == "INELIGIBLE"
            for name in group["features"]}


def lineage_columns(entry: dict) -> set:
    # A derived_from element names a column as "table.csv:COLUMN ..." or as a bare column name; "table.csv rows"
    # names no column.
    columns = set(entry["source_columns"])
    for element in entry["derived_from"]:
        head = element.split(" ", 1)[0]
        if ":" in head or not head.endswith(".csv"):
            columns.add(head)
    return columns


def mentions(entry: dict, name: str) -> bool:
    columns = lineage_columns(entry)
    if ":" in name:
        return name in columns
    return name in {item.split(":", 1)[-1] for item in columns}


def input_contract_facts(view: dict) -> list:
    entries = view["entries"]
    predictors = predictors_of(view)
    names = {entry["name"] for entry in predictors}
    groups = view["eligibility"]["groups"]
    membership = Counter(name for group in groups for name in group["features"])
    ineligible = ineligible_names(view)
    usable = [entry for entry in predictors if entry["name"] not in ineligible]
    tally = view["eligibility"]["tally"]
    counted = {state: sum(len(group["features"]) for group in groups if group["state"] == state)
               for state in view["eligibility"]["states"]}
    header = {key: value["predictors"] for key, value in view["ablation"].items()}
    members = {key: sum(1 for entry in predictors if key in entry["ablation_groups"]) for key in header}
    usable_sets = {key: sum(1 for entry in usable if key in entry["ablation_groups"]) for key in header}
    strings = [entry for entry in predictors if entry["dtype"] == "string"]
    labels = [entry["name"] for entry in entries if entry["kind"] == "label"]
    keys = [entry["name"] for entry in entries if entry["kind"] == "key"]
    verified = (
        ("TARGET is the label", labels == ["TARGET"], "entries[].kind"),
        ("SK_ID_CURR is the key and never a predictor", keys == ["SK_ID_CURR"] and "SK_ID_CURR" not in names,
         "entries[].kind"),
        ("CODE_GENDER is not a predictor", "CODE_GENDER" not in names, "entries[].name"),
        ("every predictor is in exactly one eligibility group",
         set(membership) == names and set(membership.values()) <= {1}, "header.eligibility.groups"),
        ("the eligibility tally agrees with the groups", counted == tally, "header.eligibility"),
        ("the ablation counts of the header agree with the entries", header == members,
         "header.ablation; entries[].ablation_groups"),
    )
    expected = (
        ("the predictor count equals the expected value", len(predictors) == EXPECTED["predictors"],
         "entries[].kind"),
        ("the eligibility tally equals the expected values", tally == EXPECTED["tally"], "header.eligibility.tally"),
        ("the usable predictor count equals the expected value", len(usable) == EXPECTED["usable"],
         "entries[].kind; header.eligibility.groups"),
        ("the string predictor count equals the expected value", len(strings) == EXPECTED["strings"],
         "entries[].dtype"),
        ("the usable ablation sets equal the expected values", usable_sets == EXPECTED["ablation_usable"],
         "entries[].ablation_groups; header.eligibility.groups"),
    )
    facts = [{"fact": text, "result": "VERIFIED" if holds else "CONTRADICTED", "source": f"frozen contract: {source}"}
             for text, holds, source in verified]
    facts += [{"fact": text, "result": "MATCH" if holds else "DIFFERENT", "source": f"frozen contract: {source}"}
              for text, holds, source in expected]
    return facts


def positive_class_fact(target: pd.Series) -> dict:
    values = set(pd.unique(target.dropna()).tolist())
    holds = not target.isna().any() and values == {0, 1}
    return {"fact": "the positive class is 1", "result": "VERIFIED" if holds else "CONTRADICTED",
            "source": "not a field of the frozen contract: TARGET takes only the values 0 and 1 on Development, with "
                      "no missing value; protocol v4 uses the predicted probability of class 1; the project "
                      "configuration sets POSITIVE_CLASS = 1 (src/config.py); class 1 is \"client with payment "
                      "difficulties\" and class 0 is \"all other cases\", in the words of the official description: "
                      f"\"{TARGET_DESCRIPTION['text']}\" ({TARGET_DESCRIPTION['source']}); no other meaning is "
                      "asserted"}


def facts_status(facts: list) -> str:
    results = {fact["result"] for fact in facts}
    if "CONTRADICTED" in results:
        return FAIL
    if results & {"DIFFERENT", "UNVERIFIABLE"}:
        return BLOCKED
    return PASS


def binary_record(view: dict) -> dict:
    predictors = predictors_of(view)
    listed = sorted(entry["name"] for entry in predictors
                    if entry["dtype"] in NUMERIC_DTYPES and entry.get("categories") in ([0, 1], [1, 0]))
    presence = sorted(entry["name"] for entry in predictors if entry["transform_ref"] == "aggregate.presence")
    record = {"checked_fields": ["categories", "dtype"], "predictors": listed, "presence_aggregates": presence}
    if listed:
        record.update(identified=True, statement="the frozen contract lists the values 0 and 1 in categories for "
                      "these numeric predictors")
        return record
    nulls = all(entry.get("categories") is None for entry in predictors)
    scope = "categories is null for every predictor" if nulls else "no numeric predictor lists exactly 0 and 1"
    record.update(identified=False, statement=f"no field of the frozen contract states that a numeric predictor "
                  f"takes only the values 0 and 1 ({scope}); the fallback rule of protocol §6.2 applies in STEP 3.2. "
                  "The transform aggregate.presence marks the presence aggregates listed here; the contract does not "
                  "state their values")
    return record


def ext_source_lineage(view: dict) -> tuple:
    predictors = predictors_of(view)
    ineligible = ineligible_names(view)
    raw = EXPECTED["ext_source"]
    named = [entry for entry in predictors if any(mentions(entry, name) for name in raw)]
    drop = sorted(entry["name"] for entry in named if entry["is_raw_input"])
    derived = sorted(entry["name"] for entry in named
                     if not entry["is_raw_input"] and entry["name"] not in ineligible)
    unknown = [entry["name"] for entry in predictors
               if not entry["is_raw_input"] and not entry["source_columns"] and not entry["derived_from"]]
    if unknown:
        status, result = BLOCKED, "UNVERIFIABLE"
    elif derived:
        status, result = FAIL, "CONTRADICTED"
    elif drop != sorted(raw):
        status, result = BLOCKED, "DIFFERENT"
    else:
        status, result = PASS, "VERIFIED"
    return status, {"drop_list": drop, "derived_from_drop_list": derived, "result": result,
                    "source": "frozen contract: entries[].source_columns, entries[].derived_from, "
                              "entries[].is_raw_input; header.eligibility.groups"}


def identifier_checks(table_ids: pd.Series, member_ids: np.ndarray, folds: np.ndarray) -> list:
    present = table_ids.dropna().to_numpy(dtype=np.int64)
    unique_table, unique_members = np.unique(present), np.unique(member_ids)
    checks = (
        ("no missing SK_ID_CURR in the feature table", not table_ids.isna().any()),
        ("no duplicate SK_ID_CURR in the feature table", unique_table.size == present.size),
        ("no duplicate SK_ID_CURR in the Development membership", unique_members.size == member_ids.size),
        ("every Development ID has one fold", folds.size == member_ids.size),
        ("no Development ID missing from the feature table", bool(np.isin(member_ids, present).all())),
        ("no feature-table ID outside the Development membership", bool(np.isin(present, member_ids).all())),
        ("equal set sizes, compared internally and never published", unique_table.size == unique_members.size),
        ("five folds", np.unique(folds).size == 5),
    )
    return [{"check": text, "result": PASS if holds else FAIL} for text, holds in checks]


def positive_rates(target: np.ndarray, folds: np.ndarray) -> list:
    return [{"fold_label": str(int(k)), "positive_rate": rounded(np.mean(target[folds == k] == 1))}
            for k in np.unique(folds)]


def check_obligations(obligations) -> tuple:
    keys = ("id", "kind", "receiving_step", "completion_criterion", "status")
    rows = [{key: row.get(key, "") for key in keys} for row in obligations]
    complete = len(rows) == 8 and all(isinstance(row[key], str) and row[key].strip() for row in rows for key in keys)
    return (PASS if complete else BLOCKED), rows


def triage(components: list, table) -> tuple:
    states: dict = {}
    for cf_id, name, state in components:
        states.setdefault((cf_id, name), set()).add(state)
    unresolved = {key for key, found in states.items() if UNRESOLVED_STATE in found}
    keys = [(cf_id, name) for cf_id, name, _, _ in table]
    changed = [key for key in keys if states.get(key) != {UNRESOLVED_STATE}]
    complete = unresolved == set(keys) and len(set(keys)) == len(keys)
    status = FAIL if changed else PASS if complete else BLOCKED
    rows = [{"cf_id": cf_id, "component": name, "class": label, "reason": reason}
            for cf_id, name, label, reason in table]
    return status, {"rule": TRIAGE_RULE, "components": rows, "complete": complete, "states_unchanged": not changed}


def description_of(name: str) -> dict:
    supplied = OFFICIAL_DESCRIPTIONS.get(name)
    if supplied:
        return {"column": name, "text": supplied["text"], "source": supplied["source"]}
    return {"column": name, "text": "", "source": "not supplied"}


def scan_365243(table, numeric: list, folds: np.ndarray, by_name: dict) -> list:
    labels = np.unique(folds)
    affected = []
    for name in numeric:
        values = np.asarray(column(table, name), dtype="float64")
        hits = values == VALUE_365243
        if not hits.any():
            continue
        entry = by_name[name]
        affected.append({
            "predictor": name,
            "share_of_rows": rounded(hits.mean()),
            "share_by_fold": [{"fold_label": str(int(k)), "share": rounded(hits[folds == k].mean())} for k in labels],
            "share_missing": rounded(np.isnan(values).mean()),
            "lineage": {key: entry[key] for key in LINEAGE_FIELDS},
            "official_descriptions": [description_of(item) for item in sorted(lineage_columns(entry))],
        })
    return affected


def check_365243(affected: list) -> tuple:
    for item in affected:
        if not item["official_descriptions"] or any(not quote["text"] for quote in item["official_descriptions"]):
            return BLOCKED, "an official column description is not supplied for a source column of an affected " \
                            "predictor"
    return PASS, ""


def inventory(view: dict) -> dict:
    predictors = predictors_of(view)
    rows = [{"column": name, "item": item,
             "predictors": sorted(entry["name"] for entry in predictors if mentions(entry, name))}
            for name, item in AFFECTED_COLUMNS]
    return {"inventory": rows, "pending": AFFECTED_PENDING,
            "note": "no handling is chosen; the handling is decided before the STEP 3.2 contract (slot S4)"}


def token_flags(table, strings: list) -> dict:
    flags = [{"predictor": name, "reserved_token_present": bool(column(table, name).isin(RESERVED_TOKENS).any())}
             for name in strings]
    return {"flags": flags, "note": "a yes keeps the STEP 3.2 contract BLOCKED until the Owner decides; no handling "
                                    "changes automatically"}


def category_frequency(table, strings: list, folds: np.ndarray) -> list:
    labels = np.unique(folds)
    entries = []
    for name in strings:
        values = column(table, name)
        below = []
        for k in labels:
            counts = values[folds != k].value_counts(dropna=True)
            counts = counts[counts > 0]
            below.append({t: int((counts < t).sum()) for t in THRESHOLDS})
        for t in THRESHOLDS:
            classes = {class_of(item[t]) for item in below}
            entries.append({"predictor": name, "t": t, "M": class_of(max(item[t] for item in below)),
                            "S": "same" if len(classes) == 1 else "differs"})
    return entries


def category_schema_problem(entries: list, strings: list) -> str:
    seen = set()
    for entry in entries:
        if not isinstance(entry, dict) or set(entry) != {"predictor", "t", "M", "S"}:
            return "fields: an entry holds a field outside predictor, t, M and S"
        if entry["predictor"] not in strings:
            return "predictor: not a string predictor of the frozen contract"
        if isinstance(entry["t"], bool) or entry["t"] not in THRESHOLDS:
            return "t: not a candidate threshold"
        if entry["M"] not in CLASSES:
            return "M: not a class"
        if entry["S"] not in ("same", "differs"):
            return "S: neither same nor differs"
        if (entry["predictor"], entry["t"]) in seen:
            return "predictor, t: a repeated entry"
        seen.add((entry["predictor"], entry["t"]))
    if len(seen) != len(strings) * len(THRESHOLDS):
        return "entries: not one entry per string predictor and threshold"
    return ""


def constant_column_cases(table, numeric: list, folds: np.ndarray) -> list:
    labels = [str(int(k)) for k in np.unique(folds)]
    found = {(label, case): [] for label in labels for case in CONSTANT_CASES}
    for name in numeric:
        values = np.asarray(column(table, name), dtype="float64")
        for label in labels:
            train = values[folds != int(label)]
            present = train[~np.isnan(train)]
            if present.size == 0:
                case = "no_non_missing"
            elif (present == 0).all():
                case = "all_0"
            elif (present == 1).all():
                case = "all_1"
            else:
                continue
            found[(label, case)].append(name)
    return [{"fold_train": label, "case": case, "count": len(names), "predictors": sorted(names)}
            for (label, case), names in found.items()]


def constant_schema_problem(records: list, numeric: list, labels: list) -> str:
    expected = {(label, case) for label in labels for case in CONSTANT_CASES}
    seen = set()
    for record in records:
        if not isinstance(record, dict) or set(record) != {"fold_train", "case", "count", "predictors"}:
            return "fields: a record holds a field outside fold_train, case, count and predictors"
        if record["case"] not in CONSTANT_CASES:
            return "case: not a constant-column case"
        if not isinstance(record["predictors"], list) or not set(record["predictors"]) <= set(numeric):
            return "predictors: not numeric predictors of the frozen contract"
        if isinstance(record["count"], bool) or record["count"] != len(record["predictors"]):
            return "count: does not equal the number of predictors"
        seen.add((record["fold_train"], record["case"]))
    if seen != expected or len(records) != len(expected):
        return "records: not one record per fold-train and case"
    return ""


def is_rate(value) -> bool:
    if value == "< 0.0001":
        return True
    return isinstance(value, float) and 0.0 <= value <= 1.0 and round(value, 4) == value


def allow_list_problems(value, where: str = "") -> list:
    problems = []
    if isinstance(value, dict):
        for key, inner in value.items():
            here = f"{where}.{key}" if where else str(key)
            if key not in FIELD_NAMES:
                problems.append(f"{here}: a field outside the allow-list")
            elif key in RATE_FIELDS:
                if not is_rate(inner):
                    problems.append(f"{here}: not a rate or share rounded to four decimals")
            else:
                problems += allow_list_problems(inner, here)
    elif isinstance(value, list):
        for inner in value:
            problems += allow_list_problems(inner, where)
    elif isinstance(value, (int, float)) and not isinstance(value, bool):
        problems.append(f"{where}: a number outside a rate or share field")
    elif not (value is None or isinstance(value, (str, bool))):
        problems.append(f"{where}: a value of another kind")
    return problems


def combine(statuses) -> str:
    statuses = list(statuses)
    for status in (FAIL, BLOCKED, PENDING):
        if status in statuses:
            return status
    return PASS


def exit_code(statuses) -> int:
    statuses = list(statuses)
    if FAIL in statuses:
        return 1
    if BLOCKED in statuses:
        return 2
    return 0


def gate_row(name: str, status: str, note: str = "", parts: list | None = None) -> dict:
    row = {"gate": name, "status": status, "evaluated_at": EVALUATED_AT[name]}
    if note:
        row["note"] = note
    if parts is not None:
        row["parts"] = parts
    return row


def environment() -> dict:
    return {"python": sys.version.split()[0], "numpy": np.__version__, "pandas": pd.__version__,
            "pyarrow": pyarrow.__version__}


def cell(value) -> str:
    if value is None:
        return ""
    if isinstance(value, bool):
        return "yes" if value else "no"
    if isinstance(value, list):
        return ", ".join(cell(item) for item in value) if value else "none"
    if isinstance(value, dict):
        return "; ".join(f"{key}: {cell(item)}" for key, item in sorted(value.items()))
    return str(value).replace("|", "\\|").replace("\n", " ")


def render(evidence: dict) -> bytes:
    lines: list = []

    def text(*parts: str) -> None:
        lines.extend(parts)
        lines.append("")

    def table(columns: tuple, rows: list) -> None:
        lines.append("| " + " | ".join(title for title, _ in columns) + " |")
        lines.append("|" + "---|" * len(columns))
        for row in rows:
            lines.append("| " + " | ".join(cell(row.get(key)) for _, key in columns) + " |")
        lines.append("")

    run_record = evidence.get("run", {})
    text(f"# {evidence.get('title', '')}")
    text(f"{evidence.get('step', '')}. Mode: {run_record.get('mode', '')}. Status: {run_record.get('status', '')}. "
         f"Started {run_record.get('started_utc', '')}; finished {run_record.get('finished_utc', '')}.")
    if "stop" in evidence:
        stop = evidence["stop"]
        text("## Stop", f"Point: {stop.get('point', '')}. Kind: {stop.get('kind', '')}. "
             f"Gate: {stop.get('gate', '')}. Status: {stop.get('status', '')}.")
    if "gates" in evidence:
        text("## Gates")
        rows = [{**row, "parts": "; ".join(f"{part['part']}: {part['status']}" for part in row.get("parts", []))}
                for row in evidence["gates"]]
        table((("Gate", "gate"), ("Status", "status"), ("Parts", "parts"), ("Evaluated at", "evaluated_at"),
               ("Note", "note")), rows)
    if "environment" in evidence:
        text("## Environment", cell(evidence["environment"]))
    if "static_scan" in evidence:
        scan = evidence["static_scan"]
        text("## Static scan",
             f"{scan.get('function', '')} on {cell(scan.get('files', []))}: {scan.get('result', '')}.")
    if "pins" in evidence:
        text("## Pins")
        table((("Path", "path"), ("Pinned SHA-256", "pinned_sha256"), ("Recomputed SHA-256", "recomputed_sha256"),
               ("Result", "result")), evidence["pins"])
    if "input_contract" in evidence:
        contract = evidence["input_contract"]
        text("## Input contract")
        table((("Fact", "fact"), ("Result", "result"), ("Source", "source")), contract.get("facts", []))
        binary = contract.get("binary_predictors", {})
        text("### Binary predictors", f"Identified: {cell(binary.get('identified'))}. Fields checked: "
             f"{cell(binary.get('checked_fields'))}. Listed: {cell(binary.get('predictors'))}. Presence aggregates: "
             f"{cell(binary.get('presence_aggregates'))}.", binary.get("statement", ""))
        lineage = contract.get("ext_source_lineage", {})
        text("### EXT_SOURCE lineage", f"Drop list: {cell(lineage.get('drop_list'))}. Usable predictors derived from "
             f"the drop list: {cell(lineage.get('derived_from_drop_list'))}. Result: {lineage.get('result', '')}. "
             f"Source: {lineage.get('source', '')}.")
    if "folds" in evidence:
        folds = evidence["folds"]
        text("## Folds and identifiers")
        table((("Check", "check"), ("Result", "result")), folds.get("checks", []))
        table((("Fold", "fold_label"), ("Positive rate", "positive_rate")), folds.get("positive_rates", []))
        text(f"development_ids SHA-256: {folds.get('development_ids_sha256', '')}",
             f"fold_assignment SHA-256: {folds.get('fold_assignment_sha256', '')}",
             f"Comparison with evidence 09: {folds.get('owner_comparison', '')}")
    if "obligations" in evidence:
        text("## Obligations")
        table((("ID", "id"), ("Kind", "kind"), ("Receiving STEP", "receiving_step"),
               ("Completion criterion", "completion_criterion"), ("Status", "status")), evidence["obligations"])
    if "triage" in evidence:
        record = evidence["triage"]
        text("## Triage", f"Rule: {record.get('rule', '')}.", f"Complete: {cell(record.get('complete'))}. States "
             f"unchanged: {cell(record.get('states_unchanged'))}.")
        table((("CF ID", "cf_id"), ("Component", "component"), ("Class", "class"), ("Reason", "reason")),
              record.get("components", []))
    if "cf_365243" in evidence:
        record = evidence["cf_365243"]
        text("## CF-365243", f"Policy of the frozen contract: {record.get('policy', '')}", record.get("note", ""))
        affected = record.get("affected", [])
        table((("Predictor", "predictor"), ("Share of rows", "share_of_rows"), ("Share missing", "share_missing"),
               ("Lineage", "lineage")), affected)
        shares = [{"predictor": item["predictor"], **share} for item in affected for share in item["share_by_fold"]]
        table((("Predictor", "predictor"), ("Fold", "fold_label"), ("Share", "share")), shares)
        quotes = [{"predictor": item["predictor"], **quote}
                  for item in affected for quote in item["official_descriptions"]]
        table((("Predictor", "predictor"), ("Source column", "column"), ("Official description", "text"),
               ("Source", "source")), quotes)
        table((("Option", "option"), ("Schema", "schema"), ("Features", "features"), ("Missingness", "missingness"),
               ("Interpretability", "interpretability"),
               ("Comparability with the STEP 2.8 baseline", "baseline_comparability"), ("Additivity", "additivity")),
              record.get("options", []))
    if "cf_h_6_r4_inventory" in evidence:
        record = evidence["cf_h_6_r4_inventory"]
        text("## CF-H-6.r4 inventory")
        table((("Column", "column"), ("Item", "item"), ("Predictors", "predictors")), record.get("inventory", []))
        text(f"Pending: {record.get('pending', '')}", record.get("note", ""))
    if "category_frequency" in evidence:
        record = evidence["category_frequency"]
        text("## Category-frequency evidence", record.get("status", ""), record.get("statement", ""))
    if "constant_columns" in evidence:
        text("## Constant-column occurrences", evidence["constant_columns"].get("status", ""))
    if "token_flags" in evidence:
        record = evidence["token_flags"]
        text("## Reserved-token flags")
        table((("Predictor", "predictor"), ("Reserved token present", "reserved_token_present")),
              record.get("flags", []))
        text(record.get("note", ""))
    if "f01" in evidence:
        record = evidence["f01"]
        text("## F-01")
        table((("Level", "level"), ("Statement", "statement")), record.get("levels", []))
        text(record.get("evidence_13_reading", ""))
    if "publication_rule" in evidence:
        text("## Publication rule", evidence["publication_rule"])
    if "open_record" in evidence:
        text("## Open record")
        table((("Path", "path"), ("Mode", "mode"), ("SHA-256", "sha256")), evidence["open_record"])
    return ("\n".join(lines).rstrip("\n") + "\n").encode("utf-8")


def serialise(value) -> bytes:
    return (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")


def now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def splits_module(root: Path):
    if str(root) not in sys.path:
        sys.path.insert(0, str(root))
    from src.pipeline import splits

    return splits


def default_loader(root: Path) -> tuple:
    splits = splits_module(root)
    frame = splits.load_development(root)
    return frame[splits.ID], frame["fold"]


def default_scanner(root: Path) -> list:
    report = splits_module(root).access_scan(root)
    return [item for item in report["violations"] if any(name in str(item) for name in NEW_FILES)]


def stopped(opener: Opener, started: str, stop: Stop) -> int:
    record = {"step": STEP, "title": TITLE,
              "run": {"mode": "run", "status": "STOPPED", "started_utc": started, "finished_utc": now()},
              "stop": {"point": stop.point, "kind": stop.kind, "gate": stop.gate, "status": stop.status}}
    data = serialise(record)
    if leaks_folder(opener.layout.owner_folder, data):
        record["stop"]["kind"] = "withheld"
        data = serialise(record)
    opener.write_output(EVIDENCE, data)
    print(f"stopped at {record['stop']['point']}: {record['stop']['kind']}")
    if stop.error:
        return 3
    return 1 if stop.status == FAIL else 2


def run(layout: Layout, loader=default_loader, scanner=default_scanner) -> int:
    opener = Opener(layout)
    started = now()
    point = "static scan"
    try:
        if scanner(layout.root):
            raise Stop(point, "a new file has a static-scan violation", gate="I9", status=FAIL)

        point = "evidence 16 extract"
        raw = opener.read(layout.extract)
        if sha256_hex(raw) != layout.extract_sha256:
            raise Stop(point, "the SHA-256 differs from its record", gate="I1")
        pins, components = extract_parts(json.loads(raw))
        del raw

        point = "I1"
        recomputed, pin_rows = {}, []
        for rel in PINNED:
            digest = opener.hash_only(rel)
            result = pin_result(pins, rel, digest)
            if result != "EQUAL":
                raise Stop(point, f"{rel}: {result.lower()}", gate="I1",
                           status=FAIL if result == "DIFFERENT" else BLOCKED)
            recomputed[rel] = digest
            pin_rows.append({"path": rel, "pinned_sha256": digest, "recomputed_sha256": digest, "result": result})

        point = "frozen contract"
        raw = opener.read(layout.root / FROZEN_CONTRACT)
        if sha256_hex(raw) != recomputed[FROZEN_CONTRACT]:
            raise Stop(point, "the file changed after the pin check", gate="I1", status=FAIL)
        view = contract_view(json.loads(raw))
        del raw
        predictors = predictors_of(view)
        by_name = {entry["name"]: entry for entry in predictors}
        strings = [entry["name"] for entry in predictors if entry["dtype"] == "string"]
        numeric = [entry["name"] for entry in predictors if entry["dtype"] in NUMERIC_DTYPES]

        point = "I2"
        facts = input_contract_facts(view)
        lineage_status, lineage = ext_source_lineage(view)
        status = combine([facts_status(facts), lineage_status])
        if status != PASS:
            raise Stop(point, "an input-contract fact or the EXT_SOURCE lineage does not hold", gate="I2",
                       status=status)

        point = "I4"
        status, obligations = check_obligations(OBLIGATIONS)
        if status != PASS:
            raise Stop(point, "an obligation row is incomplete", gate="I4", status=status)

        point = "I5"
        status, triage_record = triage(components, TRIAGE)
        if status != PASS:
            kind = "a triaged component differs from the closure matrix" if status == FAIL else "the triage is " \
                "incomplete"
            raise Stop(point, kind, gate="I5", status=status)
        del components

        point = "load_development"
        member_ids, member_folds = opener.load_membership(loader, recomputed[SPLITS])

        point = "feature table"
        table = opener.read_feature_table(["SK_ID_CURR", "TARGET"] + strings + numeric, recomputed[FEATURE_TABLE])

        point = "I2"
        target = column(table, "TARGET")
        facts.append(positive_class_fact(target))
        if facts_status(facts) != PASS:
            raise Stop(point, "TARGET does not take exactly the values 0 and 1", gate="I2", status=FAIL)

        point = "I3"
        ids = column(table, "SK_ID_CURR")
        checks = identifier_checks(ids, member_ids, member_folds)
        failed = [check["check"] for check in checks if check["result"] != PASS]
        if failed:
            raise Stop(point, "failed: " + "; ".join(failed), gate="I3", status=FAIL)
        table_ids = ids.to_numpy(dtype=np.int64)
        row_folds = member_folds[pd.Index(member_ids).get_indexer(table_ids)]
        folds_record = {"checks": checks, "positive_rates": positive_rates(target.to_numpy(), row_folds),
                        **membership_hashes(member_ids, member_folds),
                        "owner_comparison": "PENDING: the Owner compares development_ids_sha256, "
                        "fold_assignment_sha256 and the recomputed SHA-256 of artifacts/splits.json in the pins with "
                        "evidence 09 (J-2)"}
        del ids, table_ids, target, member_ids, member_folds

        point = "I6"
        affected = scan_365243(table, numeric, row_folds, by_name)
        status, kind = check_365243(affected)
        if status != PASS:
            raise Stop(point, kind, gate="I6", status=status)
        flags = token_flags(table, strings)

        point = "A.10"
        entries = category_frequency(table, strings, row_folds)
        problem = category_schema_problem(entries, strings)
        if problem:
            raise Stop(point, problem, gate="I12-a")
        try:
            opener.write_owner_record(CATEGORY_RECORD, serialise({"entries": entries}))
        except Refused as refused:
            raise Stop(point, refused.kind, gate="I12-a") from None
        del entries
        print(CATEGORY_STATUS)

        point = "A.14: STOPPED"
        records = constant_column_cases(table, numeric, row_folds)
        problem = constant_schema_problem(records, numeric, [str(int(k)) for k in np.unique(row_folds)])
        if problem:
            raise Stop(point, problem)
        try:
            opener.write_owner_record(CONSTANT_RECORD, serialise({"records": records}))
        except Refused as refused:
            raise Stop(point, refused.kind) from None
        del records, table
        print(CONSTANT_STATUS)

        point = "evidence"
        output_mode = "write through a temporary file and an atomic replace, then read back and compared with the " \
                      "checked bytes"
        gates = [
            gate_row("I1", PASS),
            gate_row("I2", PASS),
            gate_row("I3", PENDING, parts=[{"part": "a", "status": PASS}, {"part": "b", "status": PENDING}]),
            gate_row("I4", PASS, note="each row was compared with docs/16 §J item I before the run"),
            gate_row("I5", PASS),
            gate_row("I6", PASS),
            gate_row("I7", PENDING),
            gate_row("I8", PENDING),
            gate_row("I9", PENDING, note="its parts are the seal checks recorded outside this run; the static scan "
                                         "and the open record of this run are part of this evidence"),
            gate_row("I10", PENDING),
            gate_row("I11", PENDING, note="recorded from the test record, outside this run"),
            gate_row("I12-a", PASS, note="confirmed at AG-2 by the Owner's attestation, made without opening the "
                                         "record"),
            gate_row("I12-b", PENDING),
            gate_row("I12", PENDING),
        ]
        evidence = {
            "step": STEP,
            "title": TITLE,
            "run": {"mode": "run", "status": "COMPLETE", "started_utc": started, "finished_utc": now()},
            "environment": environment(),
            "gates": gates,
            "static_scan": {"function": SCAN_FUNCTION, "files": list(NEW_FILES), "result": "no violation"},
            "pins": pin_rows,
            "input_contract": {"facts": facts, "binary_predictors": binary_record(view),
                               "ext_source_lineage": lineage},
            "folds": folds_record,
            "obligations": obligations,
            "triage": triage_record,
            "cf_365243": {"policy": view["policies"]["value_365243"], "affected": affected,
                          "note": "no handling is chosen; no meaning is asserted",
                          "options": [dict(option) for option in VALUE_365243_OPTIONS]},
            "cf_h_6_r4_inventory": inventory(view),
            "token_flags": flags,
            "category_frequency": {"status": CATEGORY_STATUS, "statement": CATEGORY_STATEMENT},
            "constant_columns": {"status": CONSTANT_STATUS},
            "f01": {"levels": [{"level": level, "statement": statement} for level, statement in F01_LEVELS],
                    "evidence_13_reading": "PENDING: read by the Owner at the AG-2 review; this script does not "
                                           "parse evidence 13"},
            "publication_rule": PUBLICATION_RULE,
            "open_record": opener.record + [{"path": EVIDENCE, "mode": output_mode},
                                            {"path": REPORT, "mode": output_mode}],
        }
        by_gate = {row["gate"]: row for row in gates}

        point = "I8"
        if allow_list_problems(evidence):
            raise Stop(point, "a field outside the allow-list or an unrounded value", gate="I8", status=FAIL)
        by_gate["I8"]["status"] = PASS

        point = "I12-b"
        delivered = CATEGORY_STATEMENT.encode("utf-8") in render(json.loads(serialise(evidence)))
        if not (delivered and by_gate["I12-a"]["status"] == PASS and by_gate["I8"]["status"] == PASS):
            raise Stop(point, "the category-frequency output is not delivered", gate="I12-b")
        by_gate["I12-b"].update(status=PASS, note="delivered without publication under OD-P3-110 item (2); the "
                                "published branch is not available in STEP 3.1")
        by_gate["I12"]["status"] = combine([by_gate["I12-a"]["status"], by_gate["I12-b"]["status"]])

        point = "I8"
        data = serialise(evidence)
        if allow_list_problems(json.loads(data)):
            raise Stop(point, "a field outside the allow-list or an unrounded value", gate="I8", status=FAIL)
        report = render(json.loads(data))
        if leaks_folder(layout.owner_folder, data + report):
            raise Stop("C-2", "the folder argument appears in an output", gate="I9", status=FAIL)
        opener.write_output(EVIDENCE, data)
        opener.write_output(REPORT, report)
        if opener.read(layout.root / EVIDENCE) != data or opener.read(layout.root / REPORT) != report:
            raise Stop(point, "the written files differ from the checked bytes", gate="I8", status=FAIL)
    except Stop as stop:
        return stopped(opener, started, stop)
    except Exception as exc:
        return stopped(opener, started, Stop(point, type(exc).__name__, status="ERROR", error=True))
    print("the development_ids, fold_assignment and splits.json SHA-256 values were written to evidence 17")
    for row in gates:
        print(f"{row['gate']} {row['status']}")
    due = [row["status"] for row in gates if row["status"] != PENDING] + [PASS]
    return exit_code(due)


def validate(layout: Layout) -> int:
    opener = Opener(layout)
    evidence = json.loads(opener.read(layout.root / EVIDENCE))
    same = render(evidence) == opener.read(layout.root / REPORT)
    print(f"I10 {PASS if same else FAIL}")
    return 0 if same else 1


def parse(argv):
    parser = Parser(prog="phase3_intake", add_help=False, allow_abbrev=False)
    modes = parser.add_subparsers(dest="mode", required=True, parser_class=Parser)
    run_mode = modes.add_parser("run", add_help=False, allow_abbrev=False)
    run_mode.add_argument("--owner-folder", required=True)
    modes.add_parser("validate", add_help=False, allow_abbrev=False)
    return parser.parse_args(argv)


def main(argv=None, base: Layout | None = None, loader=default_loader, scanner=default_scanner) -> int:
    try:
        args = parse(argv)
        layout = base or Layout()
        if args.mode == "validate":
            return validate(layout)
        layout = dataclasses.replace(layout, owner_folder=Path(args.owner_folder))
        problem = owner_folder_problem(layout.owner_folder, layout)
        if problem:
            print(f"invalid arguments: {problem}", file=sys.stderr)
            return 3
        return run(layout, loader, scanner)
    except ArgumentFailure:
        print("invalid arguments", file=sys.stderr)
        return 3
    except KeyboardInterrupt:
        print("stopped: KeyboardInterrupt", file=sys.stderr)
        return 3
    except BaseException as exc:
        print(f"error: {type(exc).__name__}", file=sys.stderr)
        return 3


if __name__ == "__main__":
    code = main()
    sys.exit(code if code in (0, 1, 2, 3) else 3)
