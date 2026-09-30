"""STEP 1.7 - leakage evidence for the Home Credit Default Risk data.

Contract: plans/260925-roadmap-phase-0-10/execution-contract-step-1-7.md
Plan:     plans/260925-roadmap-phase-0-10/execution-plan-step-1-7.md

Run:
    .venv/bin/python scripts/leakage_evidence.py build
    .venv/bin/python scripts/leakage_evidence.py validate
    .venv/bin/python scripts/leakage_evidence.py build --out-dir <tmp-dir>

Evidence only. Each assessment unit is assessed in two leakage dimensions, OUTCOME and
AVAILABILITY, from verbatim dictionary wording, committed evidence and six direct counts on
previous_application.csv. No feature is built, no model is trained, no threshold is set and no
column is recommended for any use. application_train.csv is never opened as data.
"""

from __future__ import annotations

import argparse
import ast
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import khao_sat_chung as kc  # noqa: E402  frozen common module; its API names are Vietnamese
from src import config  # noqa: E402
from src.loading import (  # noqa: E402
    RAW_FILE_SPECS, count_data_rows, read_header, sha256_of, verify_raw_data,
)
from src.paths import DATA_RAW, DOCS_DIR, PLANS_DIR, PROJECT_ROOT  # noqa: E402

kc.khoa_determinism()

# --------------------------------------------------------------------------
# Build inputs, fixed by the contract and the plan. The clock is never read.
# --------------------------------------------------------------------------

BUILD_DATE = "2026-09-29"
DOC_NAME = "06-leakage-evidence"
LABEL_NON_PARAMETER = "DESCRIPTIVE ONLY — NON-PARAMETER"

DICTIONARY_DOC = DOCS_DIR / "tu-dien-du-lieu.md"
PLAN_DIR = PLANS_DIR / "260925-roadmap-phase-0-10"
CONTRACT_DOC = PLAN_DIR / "execution-contract-step-1-7.md"
PLAN_DOC = PLAN_DIR / "execution-plan-step-1-7.md"

CONTRACT_SHA256 = "ce061cf95147b5208dded62517f65e9dcb09b9cfd5bf2103c748a725d62cff5c"
PLAN_SHA256 = "b1b97b7acaf9d9de3f198ef49eb796e485b5a5f39170253c14ad4322c41447e8"
DICTIONARY_SHA256 = "3b78e35f89c381180d48fcf02f157b1f9767f7aef229894c8f7250bbce3e03f8"
FROZEN_COMMON_MODULE_SHA256 = "a0d19bd42aa66c5cff16f89b2cc4de14e2875ff66d3ac0b9810d898fd513f4ff"
FROZEN_COMMON_MODULE_COMMIT = "e851ba7"

# Committed evidence reused under contract §14: file, commit, pinned SHA-256.
REUSE_FILES = {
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
}

INVESTIGATED_VALUE = 365243
UNDETERMINED = "[CHƯA XÁC ĐỊNH]"

APP = "application_train.csv"
BUREAU = "bureau.csv"
BB = "bureau_balance.csv"
PREV = "previous_application.csv"
INST = "installments_payments.csv"
POS = "POS_CASH_balance.csv"
CARD = "credit_card_balance.csv"

OUTCOME, AVAILABILITY = "OUTCOME", "AVAILABILITY"
DIMENSIONS = (OUTCOME, AVAILABILITY)

NSO, SO, SNE, NA_STATUS = ("NO_SIGNAL_OBSERVED", "SIGNAL_OBSERVED", "SIGNAL_NOT_EXCLUDED",
                           "NOT_ASSESSABLE")
STATUSES = (NSO, SO, SNE, NA_STATUS)

ESTABLISHED, TRIGGER, ABSENT, NONE_RESULT = "ESTABLISHED", "TRIGGER", "ABSENT", "NONE"
RESULTS = (ESTABLISHED, TRIGGER, ABSENT, NONE_RESULT)

EVIDENCE_LEVELS = ("DIRECT", "SUPPORTED", "INFERRED", "UNRESOLVED")
CONSISTENT, PARTIAL, CONFLICT, NOT_TESTABLE = (
    "CONSISTENT", "PARTIALLY_CONSISTENT", "CONFLICT", "NOT_TESTABLE")
CONSISTENCY_STATUSES = (CONSISTENT, PARTIAL, CONFLICT, NOT_TESTABLE)
CONTRADICTED = (PARTIAL, CONFLICT)

WORDING, OBSERVATION, STRUCTURAL = "WORDING", "OBSERVATION", "STRUCTURAL"
CARRIED, ASSESSED = "CARRIED_STEP_1_6", "ASSESSED_STEP_1_7"

BEFORE_OR_AT = "BEFORE_OR_AT"
SCHED_AS_OF = "SCHEDULED_AS_OF_APPLICATION"
SCHEDULED = "SCHEDULED"
REALIZED = "REALIZED"
EVENT_UNRESOLVED = "EVENT_CLASS_UNRESOLVED"
AS_OF_UNANCHORED = "AS_OF_UNANCHORED"
NO_TIMING = "NONE"
PER_TABLE = "PER_TABLE_CONVENTION"
WORDING_CLASSES = (BEFORE_OR_AT, SCHED_AS_OF, SCHEDULED, REALIZED, EVENT_UNRESOLVED,
                   AS_OF_UNANCHORED, NO_TIMING, PER_TABLE)

# Q4, A1: the only constituent whose own description states what 0 denotes.
ZERO_EXPLICIT = {(POS, "MONTHS_BALANCE")}

LABEL_REUSED, LABEL_NEW, LABEL_DERIVED = "REUSED", "NEW", "derived calculation"
NUMBER_LABELS = (LABEL_REUSED, LABEL_NEW, LABEL_DERIVED)

# --------------------------------------------------------------------------
# Boundary statements B1-B8 (plan §13.3). Shared by render and validate, so the
# validator checks the exact wording and excludes it from forbidden-term scans.
# --------------------------------------------------------------------------

BOUNDARY = {
    "B1": ("STEP 1.7 records evidence and status only. It does not recommend keeping, dropping "
           "or selecting any column, and it does not state that any column is safe, leak-free, "
           "approved or rejected."),
    "B2": ("A leakage-assessment status describes only the evidence observed within STEP 1.7 "
           "scope; NO_SIGNAL_OBSERVED does not mean leak-free, safe to use, an approved "
           "feature, or that no leakage is possible later."),
    "B3": ("The MONTHS_BALANCE sign convention is not used to infer the sign convention of any "
           "DAYS_ column, which remains UNRESOLVED; each table's MONTHS_BALANCE uses only its "
           "own description."),
    "B4": "N2 is PENDING / DEFERRED and was not executed.",
    "B5": ("STEP 1.7 defines no leakage threshold; the feature-level leakage audit, the "
           "threshold and its application belong to PHASE 2."),
    "B6": ("TARGET was not read, no new TARGET-based measurement was made, and the TARGET "
           "description is not used to infer when any other column is available."),
    "B7": "The value 365243 keeps the status [CHƯA XÁC ĐỊNH].",
    "B8": ("The phase in which the leakage threshold is fixed is worded differently in plan.md "
           "PHASE 3 and in DEC-030; this report records the difference and does not resolve "
           "it."),
}
STATEMENT_CROSSTAB_DIAGNOSTIC = (
    "**This cross-tab is a DIAGNOSTIC, NOT mathematical evidence of independence.** "
    "Independence of the two axes rests on the document and source-code checks."
)
AGGREGATION_RULE = (
    "status_profile counts the constituents in each of the four statuses; uniform_status is "
    "present only when every constituent has the same status; no precedence rule is used and "
    "no constituent status is replaced, erased or collapsed."
)

# --------------------------------------------------------------------------
# Status rules (plan §8.3). Every status is reachable in both dimensions by at
# least one rule; a rule with no qualifying evidence today is not a prohibition.
# --------------------------------------------------------------------------

STATUS_RULES = {
    "OE1": {"dimensions": [OUTCOME], "result": ESTABLISHED,
            "condition": "a published statement, at least INFERRED with a basis other than the "
                         "TARGET description, that the constituent derives from the current "
                         "loan's outcome"},
    "AE1": {"dimensions": [AVAILABILITY], "result": ESTABLISHED,
            "condition": "a published statement, at least INFERRED, that the information is "
                         "realized after the reference point; closed for DAYS_ columns while the "
                         "sign convention is UNRESOLVED"},
    "OT1": {"dimensions": [OUTCOME], "result": TRIGGER,
            "condition": "published wording ties the constituent to default, DPD, overdue or "
                         "payment-difficulty events and does not place them before the "
                         "reference point"},
    "XT1": {"dimensions": [OUTCOME, AVAILABILITY], "result": TRIGGER,
            "condition": "records at 0 in a constituent whose own description states that 0 is "
                         "the reference point, with no key linking or separating them"},
    "AT1": {"dimensions": [AVAILABILITY], "result": TRIGGER,
            "condition": "a before-or-at, as-of-application or per-table statement is "
                         "contradicted by the raw data and the contradicting values cannot be "
                         "positioned"},
    "AT2": {"dimensions": [AVAILABILITY], "result": TRIGGER,
            "condition": "explicitly realized wording with values on both sides of zero, the "
                         "positive side counted without 365243"},
    "OA1": {"dimensions": [OUTCOME], "result": ABSENT,
            "condition": "permitted evidence other than the TARGET description establishes that "
                         "the information is fixed before the outcome can occur, with no "
                         "outcome-event wording"},
    "AN1": {"dimensions": [AVAILABILITY], "result": ABSENT,
            "condition": "before-or-at statement, consistency CONSISTENT or NOT_TESTABLE"},
    "AN2": {"dimensions": [AVAILABILITY], "result": ABSENT,
            "condition": "scheduled statement stated as of the application, not contradicted"},
    "AN3": {"dimensions": [AVAILABILITY], "result": ABSENT,
            "condition": "the table's own description states where the application point is, "
                         "and no observed period lies at or after it"},
    "XN1": {"dimensions": [OUTCOME, AVAILABILITY], "result": ABSENT,
            "condition": "the zero-offset check of a Q4-qualified constituent found 0 records"},
}
STATUS_BY_RESULT = {ESTABLISHED: SO, TRIGGER: SNE, ABSENT: NSO}

# --------------------------------------------------------------------------
# Notes attached to checks, one per reason. Plain descriptions of what the
# evidence does not establish.
# --------------------------------------------------------------------------

NOTES = {
    "OUTCOME_TIMING": (
        "No permitted source establishes when this information is fixed relative to the outcome "
        "of the current loan; the outcome window is unpublished (U2) and the TARGET description "
        "is not used to infer timing (Q1)."),
    "OUTCOME_EVENTS": (
        "The published wording ties the column to default or payment-difficulty events and does "
        "not place them before the application; the outcome window of the current loan is "
        "unpublished (U2)."),
    "NO_TIMING": "The description carries no timing wording; availability at the application is "
                 "not established.",
    "AS_OF_UNANCHORED": ("The word 'Current' names no reference instant; this is insufficient "
                         "timing evidence, not a signal (Q2)."),
    "SCHEDULED_NO_AS_OF": (
        "Scheduled or expected wording without an as-of-application statement; availability is "
        "not inferred from it (A4), and a future position is not a signal (OD-F)."),
    "EVENT_UNRESOLVED": (
        "The description gives event timing relative to the current application but does not "
        "establish whether the event is scheduled or realized (Q5, C2)."),
    "REALIZED_ONE_SIDE": (
        "The event is published as realized, but every non-missing value lies on one side of "
        "zero and the DAYS_ sign convention is UNRESOLVED (U1), so its position relative to the "
        "application cannot be established."),
    "PER_TABLE_NO_POINT": (
        "The table's own description names only the freshest period, -1, not where the "
        "application point lies (A2, Q3)."),
    "CONTRADICTED_DAYS": (
        "The published timing statement is contradicted by the raw data; the contradicting "
        "values cannot be positioned because the DAYS_ sign convention is UNRESOLVED (U1)."),
    "CONTRADICTED_MONTHS": (
        "Values at 0 lie beyond the period the description calls the freshest (D1); 0 is not "
        "read as the application month (C3)."),
    "ZERO_NOT_DEFINED": (
        "The column's own description does not state what the value 0 denotes, so records at 0 "
        "are not read as the reference day (Q4, A1)."),
    "SAME_PERSON": ("Same-person linkage across SK_ID_CURR is NOT_TESTABLE; no identity "
                    "inference is made (OD-L)."),
    "IDENTICAL_ROWS": (
        "Different outcomes cannot be compared without TARGET, and the structural row "
        "comparison is deferred (see the deferred item); the column set is one structural/key "
        "unit (R1)."),
    "KEY_ROLE": ("An identifier or key role is not by itself a signal (A5); no permitted check "
                 "assesses whether the coding carries outcome or timing information."),
}

BOUNDARY_BY_STATUS = {
    SNE: ("A signal is plausible from the recorded evidence, and the evidence STEP 1.7 may use "
          "can neither establish it nor rule it out. This is not a final leakage verdict."),
    NA_STATUS: ("STEP 1.7 could not assess this dimension with the evidence it may use; this "
                "does not mean that no leakage exists."),
    SO: ("The recorded evidence contains a signal in this dimension. This is not a final "
         "leakage verdict and not a feature-level audit result."),
}

# --------------------------------------------------------------------------
# Unit registry (plan §6.1, §8.2). Each unit is one constituent column, or the
# single predefined column-set structural/key unit CS-15 (R1).
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class Unit:
    uid: str
    table: str
    column: str
    grain: str
    key: str
    question: str
    procedure: str
    wclass: str
    phrase: str = ""
    outcome_phrase: str = ""
    structure: str = ""
    numbers: tuple = ()
    new_ids: tuple = ()
    column_set: bool = False


@dataclass
class Candidate:
    cid: str
    name: str
    classes: tuple
    question: str
    units: list = field(default_factory=list)


def _app(col: str) -> tuple:
    return (("01", f"D.{col}.count", "non_missing_rows", "observation"),
            ("01", "A.so_dong", "table_rows", "population"))


def _d(src: str, prefix: str, col: str, *parts: tuple) -> tuple:
    return tuple((src, f"{prefix}D.{col}.{k}", q, "observation") for k, q in parts)


def _pos16(table: str, col: str) -> tuple:
    return (("05", f"inventory[table={table},column={col}].raw_evidence[quantity=positive_rows]"
                   ".value", "positive_rows", "observation"),)


def _v365(table: str, col: str) -> tuple:
    return (("05", f"value_365243.op1_frequency[table={table},column={col}].count.value",
             "rows_equal_365243", "observation"),)


BUREAU_P = "bang.bureau."
BB_P = "bang.bureau_balance."
PREV_P = "bang.previous_application."
INST_P = "bang.installments_payments."
COUNT_NEG_ZERO = (("count", "non_missing_rows"), ("so_am", "negative_rows"),
                  ("so_bang_0", "rows_at_0"))

NEW_MEASUREMENTS = (
    ("N-01", "DAYS_LAST_DUE_1ST_VERSION"),
    ("N-02", "DAYS_DECISION"),
    ("N-03", "DAYS_FIRST_DRAWING"),
    ("N-04", "DAYS_FIRST_DUE"),
    ("N-05", "DAYS_LAST_DUE"),
    ("N-06", "DAYS_TERMINATION"),
)


def registry() -> list[Candidate]:
    q_avail = "is the information available at the reference point, and does it follow the outcome?"
    cands = [
        Candidate("CS-01", "EXT_SOURCE_1/2/3", ("CE-6",),
                  "is the availability time or construction of the external scores documented?"),
        Candidate("CS-02", "OBS/DEF_30/60_CNT_SOCIAL_CIRCLE", ("CE-1", "CE-6"),
                  "does the social-circle default wording carry outcome information, and when "
                  "is it observed?"),
        Candidate("CS-03", "AMT_REQ_CREDIT_BUREAU_*", ("CE-2",),
                  "are the bureau enquiry counts published as information before the "
                  "application?"),
        Candidate("CS-04", "bureau.DAYS_CREDIT_UPDATE positive values", ("CE-3",),
                  "do the values on the other side of zero place bureau updates after the "
                  "application?"),
        Candidate("CS-05", "bureau.DAYS_CREDIT_ENDDATE positive values", ("CE-4",),
                  "is the remaining duration stated as of the application consistent with the "
                  "raw data?"),
        Candidate("CS-06", "bureau \"Current …\" columns and CREDIT_ACTIVE", ("CE-2", "CE-6"),
                  "does 'Current' establish when the bureau amounts and status are observed?"),
        Candidate("CS-07", "bureau_balance MONTHS_BALANCE = 0", ("CE-7",),
                  "what do the bureau_balance values at 0 denote relative to the freshest "
                  "published period?"),
        Candidate("CS-08", "bureau record possibly being the current loan", ("CE-5",),
                  "do bureau records at 0 denote a credit applied on the day of the current "
                  "application?"),
        Candidate("CS-09", "previous_application possibly containing the current application",
                  ("CE-3", "CE-5"),
                  "do previous-application records sit at 0, possibly the current "
                  "application?"),
        Candidate("CS-10", "DAYS_LAST_DUE_1ST_VERSION positive values", ("CE-3", "CE-4"),
                  "is the first-due event established as realized or scheduled, and where does "
                  "it lie?"),
        Candidate("CS-11", "other previous_application date columns", ("CE-3",),
                  "is the timing of each previous-application event available at the reference "
                  "point?"),
        Candidate("CS-12", "installments_payments date columns", ("CE-3",),
                  "is the timing of instalments and payments available at the reference "
                  "point?"),
        Candidate("CS-13", "POS_CASH_balance and credit_card_balance MONTHS_BALANCE", ("CE-3",),
                  "does each table's own convention place its periods before the application?"),
        Candidate("CS-14", "same person under several SK_ID_CURR", ("CE-5",),
                  "can one person appear under several SK_ID_CURR?"),
        Candidate("CS-15", "identical applications with different outcomes", ("CE-5",),
                  "can identical applications carry different outcomes across rows?"),
        Candidate("CS-16", "identifiers (SK_ID_*)", ("CE-5",),
                  "what does each key-defining identifier record, and is it unique?"),
        Candidate("CS-17", "previous_application status columns", ("CE-2",),
                  "when is the status of a previous application observed?"),
    ]
    by = {c.cid: c for c in cands}

    def add(cid: str, table: str, column: str, grain: str, key: str, wclass: str, **kw) -> None:
        c = by[cid]
        uid = f"{cid}.C{len(c.units) + 1}"
        c.units.append(Unit(uid=uid, table=table, column=column, grain=grain, key=key,
                            question=kw.pop("question", c.question),
                            procedure=kw.pop("procedure", "wording and committed observations"),
                            wclass=wclass, **kw))

    for col in ("EXT_SOURCE_1", "EXT_SOURCE_2", "EXT_SOURCE_3"):
        add("CS-01", APP, col, "application", "SK_ID_CURR", NO_TIMING, numbers=_app(col))
    for col, ph in (("OBS_30_CNT_SOCIAL_CIRCLE", "observable 30 DPD (days past due) default"),
                    ("DEF_30_CNT_SOCIAL_CIRCLE", "defaulted on 30 DPD (days past due)"),
                    ("OBS_60_CNT_SOCIAL_CIRCLE", "observable 60 DPD (days past due) default"),
                    ("DEF_60_CNT_SOCIAL_CIRCLE", "defaulted on 60 (days past due) DPD")):
        add("CS-02", APP, col, "application", "SK_ID_CURR", NO_TIMING, outcome_phrase=ph,
            numbers=_app(col))
    for s in ("HOUR", "DAY", "WEEK", "MON", "QRT", "YEAR"):
        col = f"AMT_REQ_CREDIT_BUREAU_{s}"
        add("CS-03", APP, col, "application", "SK_ID_CURR", BEFORE_OR_AT,
            phrase="before application", numbers=_app(col))
    add("CS-04", BUREAU, "DAYS_CREDIT_UPDATE", "bureau credit", "SK_ID_BUREAU", BEFORE_OR_AT,
        phrase="How many days before loan application",
        numbers=_d("02", BUREAU_P, "DAYS_CREDIT_UPDATE", *COUNT_NEG_ZERO)
        + _pos16(BUREAU, "DAYS_CREDIT_UPDATE"))
    add("CS-05", BUREAU, "DAYS_CREDIT_ENDDATE", "bureau credit", "SK_ID_BUREAU", SCHED_AS_OF,
        phrase="Remaining duration of CB credit (in days) at the time of application",
        numbers=_d("02", BUREAU_P, "DAYS_CREDIT_ENDDATE", *COUNT_NEG_ZERO)
        + _pos16(BUREAU, "DAYS_CREDIT_ENDDATE"))
    for col in ("AMT_CREDIT_SUM", "AMT_CREDIT_SUM_DEBT", "AMT_CREDIT_SUM_LIMIT",
                "AMT_CREDIT_SUM_OVERDUE"):
        add("CS-06", BUREAU, col, "bureau credit", "SK_ID_BUREAU", AS_OF_UNANCHORED,
            phrase="Current",
            outcome_phrase="Current amount overdue" if col == "AMT_CREDIT_SUM_OVERDUE" else "",
            numbers=_d("02", BUREAU_P, col, ("count", "non_missing_rows")))
    add("CS-06", BUREAU, "CREDIT_ACTIVE", "bureau credit", "SK_ID_BUREAU", NO_TIMING,
        numbers=(("02", f"{BUREAU_P}E.CREDIT_ACTIVE.tan_so", "category_frequencies",
                  "observation"),))
    add("CS-07", BB, "MONTHS_BALANCE", "credit-month", "SK_ID_BUREAU", PER_TABLE,
        phrase="-1 means the freshest balance date",
        numbers=_d("02", BB_P, "MONTHS_BALANCE", ("count", "non_missing_rows"),
                   ("max", "maximum"), ("so_bang_0", "rows_at_0")))
    add("CS-08", BUREAU, "DAYS_CREDIT", "bureau credit", "SK_ID_BUREAU", BEFORE_OR_AT,
        phrase="How many days before current application", structure="ZERO_OFFSET",
        procedure="committed rows at 0 and non-missing count; zero read only under Q4, A1",
        numbers=_d("02", BUREAU_P, "DAYS_CREDIT", ("count", "non_missing_rows"),
                   ("so_bang_0", "rows_at_0")))
    add("CS-09", PREV, "DAYS_DECISION", "previous application", "SK_ID_PREV", EVENT_UNRESOLVED,
        phrase="when was the decision about previous application made", structure="ZERO_OFFSET",
        procedure="committed rows at 0 and maximum; zero read only under Q4, A1",
        numbers=_d("03", PREV_P, "DAYS_DECISION", ("count", "non_missing_rows"),
                   ("max", "maximum"), ("so_bang_0", "rows_at_0")))
    add("CS-10", PREV, "DAYS_LAST_DUE_1ST_VERSION", "previous application", "SK_ID_PREV",
        EVENT_UNRESOLVED, phrase="when was the first due",
        numbers=_d("03", PREV_P, "DAYS_LAST_DUE_1ST_VERSION", *COUNT_NEG_ZERO)
        + _pos16(PREV, "DAYS_LAST_DUE_1ST_VERSION") + _v365(PREV, "DAYS_LAST_DUE_1ST_VERSION"),
        new_ids=("N-01",))
    for col, wc, ph, nid, has365 in (
            ("DAYS_DECISION", EVENT_UNRESOLVED,
             "when was the decision about previous application made", "N-02", False),
            ("DAYS_FIRST_DRAWING", EVENT_UNRESOLVED, "when was the first disbursement", "N-03",
             True),
            ("DAYS_FIRST_DUE", SCHEDULED, "supposed to be", "N-04", True),
            ("DAYS_LAST_DUE", EVENT_UNRESOLVED, "when was the last due date", "N-05", True),
            ("DAYS_TERMINATION", SCHEDULED, "expected termination", "N-06", True)):
        nums = _d("03", PREV_P, col, *COUNT_NEG_ZERO) + _pos16(PREV, col)
        add("CS-11", PREV, col, "previous application", "SK_ID_PREV", wc, phrase=ph,
            numbers=nums + (_v365(PREV, col) if has365 else ()), new_ids=(nid,),
            procedure=("wording class, committed sides of zero and the direct count "
                       f"{nid}"))
    for col, wc, ph in (("DAYS_INSTALMENT", SCHEDULED, "supposed to be paid"),
                        ("DAYS_ENTRY_PAYMENT", REALIZED, "paid actually")):
        add("CS-12", INST, col, "installment", "SK_ID_PREV", wc, phrase=ph,
            numbers=_d("03", INST_P, col, ("count", "non_missing_rows"), ("max", "maximum"),
                       ("so_bang_0", "rows_at_0"), ("so_am", "negative_rows")))
    add("CS-13", POS, "MONTHS_BALANCE", "credit-month", "SK_ID_PREV", PER_TABLE,
        phrase="-1 means the information to the freshest monthly snapshot, 0 means the "
               "information at application",
        numbers=_d("04", "bang.POS_CASH_balance.", "MONTHS_BALANCE", ("max", "maximum"),
                   ("so_bang_0", "rows_at_0")))
    add("CS-13", CARD, "MONTHS_BALANCE", "credit-month", "SK_ID_PREV", PER_TABLE,
        phrase="-1 means the freshest balance date",
        numbers=_d("04", "bang.credit_card_balance.", "MONTHS_BALANCE", ("max", "maximum"),
                   ("so_bang_0", "rows_at_0")))
    add("CS-14", APP, "SK_ID_CURR", "customer", "SK_ID_CURR", NO_TIMING, structure="SAME_PERSON",
        question="can one person appear under several SK_ID_CURR?",
        procedure="none permitted: NOT_TESTABLE (OD-L); recorded without a number")
    add("CS-15", APP, "", "application", "SK_ID_CURR", NO_TIMING, structure="IDENTICAL_ROWS",
        column_set=True, procedure="none permitted: needs TARGET; the structural row comparison "
                                   "is deferred; one committed number cited as context only",
        numbers=(("01", "F.trung_lap_bo_id", "duplicate_rows_excluding_only_SK_ID_CURR",
                  "context"),))
    add("CS-16", APP, "SK_ID_CURR", "application", "SK_ID_CURR", NO_TIMING, structure="KEY",
        phrase="ID of loan in our sample",
        question="what does the key-defining identifier record, and is it unique?",
        procedure="committed uniqueness result of the key",
        numbers=(("01", "F.khoa_duy_nhat", "key_unique", "observation"),))
    add("CS-16", BUREAU, "SK_ID_BUREAU", "bureau credit", "SK_ID_BUREAU", NO_TIMING,
        structure="KEY", phrase="Recoded ID of previous Credit Bureau credit",
        procedure="committed distinct-key count",
        numbers=(("02", "K.K3_cardinality.'bureau.SK_ID_BUREAU_phan_biet'", "distinct_keys",
                  "observation"),))
    add("CS-16", PREV, "SK_ID_PREV", "previous application", "SK_ID_PREV", NO_TIMING,
        structure="KEY", phrase="ID of previous credit in Home credit",
        procedure="committed distinct-key count",
        numbers=(("03", "K.K3_cardinality.'previous_application.SK_ID_PREV_phan_biet'",
                  "distinct_keys", "observation"),))
    for col in ("NAME_CONTRACT_STATUS", "CODE_REJECT_REASON"):
        add("CS-17", PREV, col, "previous application", "SK_ID_PREV", NO_TIMING,
            numbers=(("03", f"{PREV_P}E.{col}.tan_so", "category_frequencies", "observation"),))
    _ = q_avail
    return cands


BASIS_PHRASES = {
    ("CS-01", "EXT_SOURCE_1"): "Normalized score from external data source",
    ("CS-02", "*"): "How many observation of client's social surroundings",
    ("CS-03", "*"): "Number of enquiries to Credit Bureau about the client",
    ("CS-17", "NAME_CONTRACT_STATUS"): "Contract status (approved, cancelled, ...) of previous "
                                       "application",
    ("CS-17", "CODE_REJECT_REASON"): "Why was the previous application rejected",
}

# --------------------------------------------------------------------------
# Formatting (English)
# --------------------------------------------------------------------------


def fmt_int(n) -> str:
    return "—" if n is None else f"{int(n):,}"


def fmt_value(v) -> str:
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, np.integer)):
        return fmt_int(v)
    if isinstance(v, float):
        return fmt_int(v) if v.is_integer() else f"{v:,.4f}"
    if isinstance(v, list):
        return " · ".join(f"{x['hang_muc']} {fmt_int(x['so'])}" for x in v)
    return str(v)


def cell(v) -> str:
    return kc.esc(v)


def output_paths(out_dir: Path | None) -> dict[str, Path]:
    docs = DOCS_DIR if out_dir is None else out_dir / "docs"
    ev_dir = docs / "evidence" / DOC_NAME
    return {"report": docs / f"{DOC_NAME}.md", "evidence": ev_dir / "evidence.json",
            "evidence_dir": ev_dir}


def rel(p: Path) -> str:
    return p.resolve().relative_to(PROJECT_ROOT).as_posix()


def flatten(text: str) -> str:
    return " ".join(text.split())


# --------------------------------------------------------------------------
# Dictionary
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class Entry:
    table: str
    column: str
    description: str


def load_dictionary() -> list[Entry]:
    entries: list[Entry] = []
    section = None
    for line in DICTIONARY_DOC.read_text(encoding="utf-8").split("\n"):
        m = re.match(r"^### 7\.\d+\. `([^`]+)`", line)
        if m:
            section = m.group(1)
            continue
        if line.startswith("## 8."):
            break
        if section and line.startswith(f"| `{section}` |"):
            protected = re.sub(r"\\\|", "\x00", line)
            cells = [re.sub("\x00", "|", c.strip()) for c in protected.strip().strip("|").split("|")]
            entries.append(Entry(cells[0].strip("`"), cells[1].strip("`"), cells[2]))
    return entries


def descriptions(entries: list[Entry]) -> dict[tuple[str, str], str]:
    return {(e.table, e.column): e.description for e in entries}


def column_set_cs15(entries: list[Entry]) -> tuple[list[str], str]:
    """All application_train dictionary columns except the key and the column the dictionary
    describes as the target variable; selected from dictionary wording, not from a name."""
    app = [e for e in entries if e.table == APP]
    outcome_col = next(e.column for e in app if e.description.startswith("Target variable"))
    keep_out = {config.ID_COLUMN, outcome_col}
    return sorted(e.column for e in app if e.column not in keep_out), outcome_col


# --------------------------------------------------------------------------
# Committed evidence
# --------------------------------------------------------------------------

SEGMENT = re.compile(r"(?:'([^']*)'|([^.\[\]']+))(?:\[([^\]]*)\])?\.?")


def resolve(doc, key: str):
    """Resolve a dotted key. 'quoted' segments may contain dots; a [k=v,…] selector picks the
    list element whose fields all match."""
    obj, pos = doc, 0
    while pos < len(key):
        m = SEGMENT.match(key, pos)
        if not m or m.end() == pos:
            raise KeyError(key)
        name = m.group(1) if m.group(1) is not None else m.group(2)
        obj = obj[name]
        if m.group(3) is not None:
            conds = dict(part.split("=", 1) for part in m.group(3).split(","))
            obj = next(x for x in obj if all(str(x.get(k)) == v for k, v in conds.items()))
        pos = m.end()
    return obj


class Reuse:
    def __init__(self) -> None:
        self.docs = {k: json.loads((PROJECT_ROOT / p).read_text(encoding="utf-8"))
                     for k, (p, _, _) in REUSE_FILES.items()}

    def number(self, src: str, key: str, quantity: str, role: str) -> dict:
        path, commit, _ = REUSE_FILES[src]
        return {"quantity": quantity, "value": resolve(self.docs[src], key), "label": LABEL_REUSED,
                "evidence_file": path, "commit": commit, "json_key": key, "role": role}

    def inventory_row(self, table: str, column: str) -> dict | None:
        for r in self.docs["05"]["inventory"]:
            if r["table"] == table and r["column"] == column and r["classification"] in "ABC":
                return r
        return None

    def sources(self) -> list[dict]:
        return [{"id": k, "evidence_file": p, "commit": c, "sha256": s}
                for k, (p, c, s) in sorted(REUSE_FILES.items())]


# --------------------------------------------------------------------------
# NEW measurements - the only raw-data read (plan §6.2)
# --------------------------------------------------------------------------


def measure_new() -> dict[str, dict]:
    spec = RAW_FILE_SPECS[PREV]
    cols = [c for _, c in NEW_MEASUREMENTS]
    frame = pd.read_csv(DATA_RAW / PREV, usecols=cols, encoding=spec.encoding, dtype="float64")
    if len(frame) != spec.rows:
        raise SystemExit(f"HARD STOP - {PREV}: read {len(frame)} rows, expected {spec.rows}")
    out = {}
    for nid, col in NEW_MEASUREMENTS:
        values = frame[col]
        count = int(((values > 0) & (values != INVESTIGATED_VALUE)).sum())
        out[nid] = {"quantity": "positive_values_not_equal_365243", "value": count,
                    "label": LABEL_NEW, "id": nid, "table": PREV, "column": col,
                    "population": "non-missing values of the column (denominator REUSED from "
                                  "evidence 03)",
                    "calculation": "number of non-missing values v with v > 0 and v != 365243; "
                                   "365243 is counted as a value, not replaced or interpreted",
                    "role": "observation"}
    return out


# --------------------------------------------------------------------------
# Checks and rules (plan §8.3, §8.4)
# --------------------------------------------------------------------------


def evaluate(check: dict, dimension: str) -> tuple[str, str]:
    """Return (rule_code, result) for one check. Used by build and, unchanged, by validate."""
    ri = check.get("rule_inputs", {})
    if ri.get("establishing_statement"):
        return ("OE1" if dimension == OUTCOME else "AE1"), ESTABLISHED
    if check.get("kind") == STRUCTURAL:
        if ri.get("structure") == "ZERO_OFFSET" and ri.get("zero_denotes_reference"):
            rows0 = ri.get("rows_at_0")
            if rows0 and not ri.get("link_key"):
                return "XT1", TRIGGER
            if rows0 == 0:
                return "XN1", ABSENT
        return "—", NONE_RESULT
    if dimension == OUTCOME:
        if ri.get("outcome_event_wording") and not ri.get("events_before_reference"):
            return "OT1", TRIGGER
        if ri.get("outcome_timing_source") and not ri.get("outcome_event_wording"):
            return "OA1", ABSENT
        return "—", NONE_RESULT
    wclass = check.get("wording_class")
    contradicted = check.get("consistency_status") in CONTRADICTED
    if wclass == BEFORE_OR_AT:
        return ("AT1", TRIGGER) if contradicted else ("AN1", ABSENT)
    if wclass == SCHED_AS_OF:
        return ("AT1", TRIGGER) if contradicted else ("AN2", ABSENT)
    if wclass == PER_TABLE:
        if contradicted:
            return "AT1", TRIGGER
        top = ri.get("committed_max")
        rows0 = ri.get("committed_rows_at_0")
        if ri.get("application_point_stated") and top == -1 and rows0 == 0:
            return "AN3", ABSENT
        return "—", NONE_RESULT
    if wclass == REALIZED:
        if ri.get("negative_side_present") and ri.get("positive_side_present_without_365243"):
            return "AT2", TRIGGER
        return "—", NONE_RESULT
    return "—", NONE_RESULT


def status_of(results: list[str]) -> str:
    if ESTABLISHED in results:
        return SO
    if TRIGGER in results:
        return SNE
    if results and all(r == ABSENT for r in results):
        return NSO
    return NA_STATUS


def summarize(statuses: dict[str, str]) -> dict:
    profile = {s: sum(1 for v in statuses.values() if v == s) for s in STATUSES}
    by_status = {s: sorted(u for u, v in statuses.items() if v == s) for s in STATUSES}
    out = {"status_profile": profile, "constituents_by_status": by_status,
           "aggregation_rule": AGGREGATION_RULE}
    distinct = sorted(set(statuses.values()))
    if len(distinct) == 1:
        out["uniform_status"] = distinct[0]
    return out


def value_of(numbers: list[dict], quantity: str):
    return next((x["value"] for x in numbers if x["quantity"] == quantity), None)


def make_check(cid: str, unit: Unit, dimension: str, n: int, **kw) -> dict:
    return {"check_id": f"{unit.uid}.{dimension[0]}{n}", "column": unit.column, **kw}


def unit_checks(unit: Unit, reuse: Reuse, new: dict, desc: dict, dcodes: list[str]) -> dict:
    nums = [reuse.number(*spec) for spec in unit.numbers] + [new[i] for i in unit.new_ids]
    row16 = reuse.inventory_row(unit.table, unit.column) if unit.column else None
    checks: dict[str, list[dict]] = {OUTCOME: [], AVAILABILITY: []}
    cid = unit.uid.split(".")[0]

    if unit.structure in ("SAME_PERSON", "IDENTICAL_ROWS", "KEY"):
        note_key = {"SAME_PERSON": "SAME_PERSON", "IDENTICAL_ROWS": "IDENTICAL_ROWS",
                    "KEY": "KEY_ROLE"}[unit.structure]
        claims = {"SAME_PERSON": "One person may appear under several SK_ID_CURR.",
                  "IDENTICAL_ROWS": "Identical applications may carry different outcomes "
                                    "across rows.",
                  "KEY": "The column is the key-defining identifier of its table."}
        for dim in DIMENSIONS:
            checks[dim].append(make_check(
                cid, unit, dim, 1, kind=STRUCTURAL, claim=claims[unit.structure],
                reference_phrase=unit.phrase, wording_class=unit.wclass,
                evidence_level="DIRECT" if unit.structure == "KEY" else "UNRESOLVED",
                evidence_basis=(f'Official description: "{unit.phrase}"'
                                if unit.structure == "KEY" else ""),
                axis_origin=ASSESSED, consistency_status=NOT_TESTABLE,
                consistency_test="no published statement that target-free raw data can test",
                numbers=nums, rule_inputs={"structure": unit.structure,
                                           "key_role_is_signal": False},
                unresolved_note=NOTES[note_key]))
        return checks

    # OUTCOME - outcome wording, or the zero-offset structural check.
    if unit.structure == "ZERO_OFFSET":
        zero_ok = (unit.table, unit.column) in ZERO_EXPLICIT
        for dim in DIMENSIONS:
            checks[dim].append(make_check(
                cid, unit, dim, 1, kind=STRUCTURAL,
                claim="Records at 0 denote the day of the current application.",
                reference_phrase=unit.phrase, wording_class=unit.wclass,
                evidence_level="UNRESOLVED", evidence_basis="", axis_origin=ASSESSED,
                consistency_status=NOT_TESTABLE,
                consistency_test="the description states no meaning for 0 that raw data can test",
                numbers=nums,
                rule_inputs={"structure": "ZERO_OFFSET", "zero_denotes_reference": zero_ok,
                             "rows_at_0": value_of(nums, "rows_at_0"), "link_key": False},
                unresolved_note=NOTES["ZERO_NOT_DEFINED"]))
    else:
        if unit.outcome_phrase:
            checks[OUTCOME].append(make_check(
                cid, unit, OUTCOME, 1, kind=WORDING,
                claim="The published wording ties the column to default, DPD, overdue or "
                      "payment-difficulty events.",
                reference_phrase=unit.outcome_phrase, wording_class=unit.wclass,
                evidence_level="DIRECT", evidence_basis=f'Official description: '
                                                        f'"{unit.outcome_phrase}"',
                axis_origin=ASSESSED, consistency_status=NOT_TESTABLE,
                consistency_test="the events are not testable against target-free raw data",
                numbers=[], rule_inputs={"outcome_event_wording": True,
                                         "events_before_reference": False,
                                         "outcome_timing_source": None,
                                         "establishing_statement": None},
                unresolved_note=NOTES["OUTCOME_EVENTS"]))
        else:
            checks[OUTCOME].append(make_check(
                cid, unit, OUTCOME, 1, kind=WORDING,
                claim="A permitted source establishes whether the information derives from, or "
                      "follows, the outcome of the current loan.",
                reference_phrase="", wording_class=unit.wclass, evidence_level="UNRESOLVED",
                evidence_basis="", axis_origin=ASSESSED, consistency_status=NOT_TESTABLE,
                consistency_test="no published statement that target-free raw data can test",
                numbers=[], rule_inputs={"outcome_event_wording": False,
                                         "events_before_reference": False,
                                         "outcome_timing_source": None,
                                         "establishing_statement": None},
                unresolved_note=NOTES["OUTCOME_TIMING"]))

    # AVAILABILITY - the temporal statement check, carried from STEP 1.6 when identical.
    n = len(checks[AVAILABILITY]) + 1
    if row16 is not None:
        base = dict(claim=f'Published statement: "{row16["dictionary_quote"]}"',
                    reference_phrase=row16["dictionary_quote"],
                    evidence_level=row16["evidence_level"],
                    evidence_basis=(f'Carried from the STEP 1.6 inventory row '
                                    f'{unit.table} / {unit.column}; verbatim quote '
                                    f'"{row16["dictionary_quote"]}"'),
                    axis_origin=CARRIED, consistency_status=row16["consistency_status"],
                    carried_from={"evidence_file": REUSE_FILES["05"][0],
                                  "commit": REUSE_FILES["05"][1],
                                  "table": unit.table, "column": unit.column},
                    consistency_test="STEP 1.6 test, carried unchanged")
    elif unit.wclass == BEFORE_OR_AT:
        base = dict(claim="Published as information dated before the application.",
                    reference_phrase=unit.phrase, evidence_level="DIRECT",
                    evidence_basis=f'Official description: "{unit.phrase}"', axis_origin=ASSESSED,
                    consistency_status=NOT_TESTABLE,
                    consistency_test="the counts carry no timing that raw data can test")
    elif unit.wclass == AS_OF_UNANCHORED:
        base = dict(claim="Published as 'Current'; the reference instant is not stated.",
                    reference_phrase=unit.phrase, evidence_level="UNRESOLVED",
                    evidence_basis=f'Official description: "{unit.phrase}"', axis_origin=ASSESSED,
                    consistency_status=NOT_TESTABLE,
                    consistency_test="no reference instant that raw data can test")
    else:
        base = dict(claim="The published description states when the information is "
                          "available relative to the application.",
                    reference_phrase="", evidence_level="UNRESOLVED", evidence_basis="",
                    axis_origin=ASSESSED, consistency_status=NOT_TESTABLE,
                    consistency_test="no timing statement that raw data can test")

    ri = {"establishing_statement": None}
    if unit.wclass == PER_TABLE:
        ri.update({"application_point_stated": (unit.table, unit.column) in ZERO_EXPLICIT,
                   "committed_max": value_of(nums, "maximum"),
                   "committed_rows_at_0": value_of(nums, "rows_at_0")})
    if unit.wclass == REALIZED:
        negatives = value_of(nums, "negative_rows") or 0
        top = value_of(nums, "maximum")
        ri.update({"negative_side_present": negatives > 0,
                   "positive_side_present_without_365243": top is not None and top > 0,
                   "positive_side_source": "committed maximum; the column holds no positive "
                                           "value, so no 365243 value either"})
    # A zero-offset unit already carries its numbers on the structural check; they are not
    # repeated on the carried temporal check.
    check = make_check(cid, unit, AVAILABILITY, n, kind=WORDING, wording_class=unit.wclass,
                       numbers=[] if unit.structure == "ZERO_OFFSET" else nums, rule_inputs=ri,
                       **base)
    rule, result = evaluate(check, AVAILABILITY)
    if result == TRIGGER and unit.wclass == PER_TABLE:
        note = NOTES["CONTRADICTED_MONTHS"]
    elif result == TRIGGER:
        note = NOTES["CONTRADICTED_DAYS"]
    elif result == ABSENT:
        note = ""
    else:
        note = NOTES[{AS_OF_UNANCHORED: "AS_OF_UNANCHORED", SCHEDULED: "SCHEDULED_NO_AS_OF",
                      EVENT_UNRESOLVED: "EVENT_UNRESOLVED", REALIZED: "REALIZED_ONE_SIDE",
                      PER_TABLE: "PER_TABLE_NO_POINT"}.get(unit.wclass, "NO_TIMING")]
    if dcodes and result == TRIGGER:
        note = f"{note} Related STEP 1.6 discrepancies: {', '.join(dcodes)}."
    if row16 is not None and row16.get("unresolved_note") and not note:
        note = row16["unresolved_note"]
    check["unresolved_note"] = note
    checks[AVAILABILITY].append(check)
    return checks


def discrepancy_links(reuse: Reuse) -> dict[tuple[str, str], list[str]]:
    links: dict[tuple[str, str], list[str]] = {}
    for d in reuse.docs["05"]["discrepancy_registry"]:
        for t, c in list(d.get("columns", [])) + list(d.get("related_columns", [])):
            links.setdefault((t, c), []).append(d["code"])
    return {k: sorted(set(v)) for k, v in links.items()}


def phase2_question(cid: str, dim: str, summary: dict) -> str:
    uniform = summary.get("uniform_status")
    what = f"{cid} ({dim})"
    if uniform == SNE:
        return (f"Which feature-level audit evidence in PHASE 2 would settle the signal that "
                f"STEP 1.7 could not exclude for {what}?")
    if uniform == NSO:
        return (f"What does the PHASE 2 feature-level audit show for features built from {what}, "
                f"given that STEP 1.7 observed no signal within its own scope only?")
    if uniform == SO:
        return f"How does the PHASE 2 feature-level audit treat the signal observed for {what}?"
    if uniform == NA_STATUS:
        return (f"What evidence, if any, can PHASE 2 obtain to assess {what}, which STEP 1.7 "
                f"could not assess with its permitted evidence?")
    return (f"How should the PHASE 2 feature-level audit examine the constituents of {what}, "
            f"whose STEP 1.7 statuses differ?")


def assess(cands: list[Candidate], reuse: Reuse, new: dict, desc: dict) -> tuple[list, list, list]:
    links = discrepancy_links(reuse)
    units_out, assessments, summaries = [], [], []
    for c in cands:
        by_dim: dict[str, dict[str, str]] = {d: {} for d in DIMENSIONS}
        for u in c.units:
            dcodes = links.get((u.table, u.column), []) if u.column else []
            checks = unit_checks(u, reuse, new, desc, dcodes)
            units_out.append({
                "constituent_id": u.uid, "candidate_id": c.cid, "table": u.table,
                "column": u.column, "column_set": u.column_set, "grain": u.grain, "key": u.key,
                "evidence_question": u.question, "procedure": u.procedure,
                "wording_class": u.wclass, "wording_phrase": u.phrase,
                "related_discrepancies": dcodes})
            for dim in DIMENSIONS:
                results = []
                for ch in checks[dim]:
                    rule, result = evaluate(ch, dim)
                    ch["rule_code"], ch["result"] = rule, result
                    results.append(result)
                status = status_of(results)
                by_dim[dim][u.uid] = status
                # Name the step that decided the status; rules met by other checks are listed
                # separately so they are not read as the reason for the status.
                decisive = {SO: ESTABLISHED, SNE: TRIGGER, NSO: ABSENT}.get(status)
                deciding = sorted({ch["rule_code"] for ch in checks[dim]
                                   if ch["result"] == decisive}) if decisive else []
                also = sorted({ch["rule_code"] for ch in checks[dim]} - {"—"} - set(deciding))
                step = {SO: "step 1", SNE: "step 2", NSO: "step 3", NA_STATUS: "step 4"}[status]
                status_rule = (f"{step} — {', '.join(deciding) if deciding else 'no rule decides'}"
                               + (f"; also met: {', '.join(also)}" if also else ""))
                notes = [ch["unresolved_note"] for ch in checks[dim] if ch["unresolved_note"]]
                boundary = (BOUNDARY["B2"] if status == NSO else BOUNDARY_BY_STATUS[status])
                assessments.append({
                    "assessment_id": f"{u.uid}.{dim}", "constituent_id": u.uid,
                    "candidate_id": c.cid, "dimension": dim, "checks": checks[dim],
                    "leakage_assessment_status": status,
                    "status_rule": status_rule,
                    "interpretation_boundary": boundary,
                    "confounders": (f"STEP 1.6 discrepancies {', '.join(dcodes)}" if dcodes
                                    else "none recorded"),
                    "external_source": "",
                    "unresolved_note": "" if status == NSO else " ".join(dict.fromkeys(notes))})
        for dim in DIMENSIONS:
            s = summarize(by_dim[dim])
            conflicts = [{"constituent_id": a["constituent_id"], "check_id": ch["check_id"],
                          "consistency": ch["consistency_status"],
                          "discrepancies": next(x["related_discrepancies"] for x in units_out
                                                if x["constituent_id"] == a["constituent_id"])}
                         for a in assessments if a["candidate_id"] == c.cid
                         and a["dimension"] == dim for ch in a["checks"]
                         if ch["consistency_status"] in CONTRADICTED]
            s.update({"summary_id": f"{c.cid}.{dim}", "candidate_id": c.cid, "dimension": dim,
                      "conflicting_evidence": conflicts,
                      "phase2_question": phase2_question(c.cid, dim, s)})
            summaries.append(s)
    return units_out, assessments, summaries


# --------------------------------------------------------------------------
# Unresolved items and D1-D8
# --------------------------------------------------------------------------

CONTRACT_UNRESOLVED = (
    ("U1", "DAYS_ sign convention not published; not inferred from MONTHS_BALANCE (P2)"),
    ("U2", "outcome window: X and Y of the outcome description not published"),
    ("U3", "365243 keeps the status [CHƯA XÁC ĐỊNH]"),
    ("U4", "observation time of the 'Current' bureau columns"),
    ("U5", "availability time and construction of EXT_SOURCE_1/2/3"),
    ("U6", "meaning of MONTHS_BALANCE = 0 in bureau_balance"),
    ("U7", "whether all application_train DAYS_ columns share one reference instant (D6)"),
    ("U8", "same person under several SK_ID_CURR"),
    ("U9", "STEP 1.6 discrepancies D1–D8, all UNRESOLVED"),
    ("U10", "the deferred structural row comparison (see the deferred item)"),
    ("U11", "phase wording of the PHASE 2 audit gate (see boundary statement B8)"),
)


def build_recorded_unresolved(assessments: list[dict]) -> list[dict]:
    reasons: dict[str, set] = {}
    for a in assessments:
        for ch in a["checks"]:
            note = ch.get("unresolved_note", "")
            for key, text in NOTES.items():
                if note.startswith(text):
                    reasons.setdefault(key, set()).add(a["constituent_id"])
    return [{"reason": k, "note": NOTES[k], "constituents": sorted(v)}
            for k, v in sorted(reasons.items())]


def crossref(reuse: Reuse, units: list[dict]) -> list[dict]:
    out = []
    for d in reuse.docs["05"]["discrepancy_registry"]:
        out.append({"code": d["code"], "title": d["title"],
                    "consistency_status": d["consistency_status"],
                    "resolution_status": d["resolution_status"],
                    "constituents": sorted(u["constituent_id"] for u in units
                                           if d["code"] in u["related_discrepancies"])})
    return out


def cross_tab(assessments: list[dict]) -> dict:
    tab = {e: {c: 0 for c in CONSISTENCY_STATUSES} for e in EVIDENCE_LEVELS}
    for a in assessments:
        for ch in a["checks"]:
            level, cons = ch.get("evidence_level"), ch.get("consistency_status")
            if level in tab and cons in tab[level]:
                tab[level][cons] += 1
    return tab


# --------------------------------------------------------------------------
# AST checks (plan §9.4)
# --------------------------------------------------------------------------

FORBIDDEN_MODULES = ("sklearn", "scipy", "statsmodels", "xgboost", "lightgbm", "shap",
                     "matplotlib")
READER_CALLS = ("read_csv", "read_header", "count_data_rows", "read_text", "read_bytes", "open",
                "read_table", "read_parquet")
DATE_CALLS = ("to_datetime", "Timedelta", "DateOffset", "Timestamp", "datetime")
AGGREGATION_CALLS = ("groupby", "agg", "aggregate", "pivot", "pivot_table", "merge", "join",
                     "duplicated", "drop_duplicates")
VALUE_CALLS = ("fillna", "replace", "clip", "interpolate", "where", "mask")
ORDERING = (ast.Lt, ast.LtE, ast.Gt, ast.GtE)
AXIS_NAMES = ("evidence_level", "consistency_status")
FORBIDDEN_AXIS_SOURCES = {
    "evidence_level": ("consistency_status", "leakage_assessment_status"),
    "consistency_status": ("evidence_level", "leakage_assessment_status"),
}
# The column name the L4.9 checker forbids. Rule constants are excluded from their own scans
# (checker principle 2), so the checker never matches its own prohibition.
TARGET_LITERAL = "TARGET"
CHECKER_RULE_TABLES = ("FORBIDDEN_AXIS_SOURCES", "TARGET_LITERAL")
DEFINITION_PATTERNS = (
    r"evidence_level\s*=\s*f\s*\(\s*(?:consistency_status|leakage_assessment_status)",
    r"consistency_status\s*=\s*f\s*\(\s*(?:evidence_level|leakage_assessment_status)",
    r"evidence_level\s+(?:is|are)\s+(?:derived|computed|determined|decided)\s+from\s+"
    r"(?:the\s+)?(?:consistency_status|leakage[- ]assessment status|status)",
    r"consistency_status\s+(?:is|are)\s+(?:derived|computed|determined|decided)\s+from\s+"
    r"(?:the\s+)?(?:evidence_level|leakage[- ]assessment status|status)",
)


def _call_name(n: ast.Call) -> str:
    if isinstance(n.func, ast.Attribute):
        return n.func.attr
    if isinstance(n.func, ast.Name):
        return n.func.id
    return ""


def _string_subscripts(node: ast.AST) -> set[str]:
    return {s.slice.value for s in ast.walk(node)
            if isinstance(s, ast.Subscript) and isinstance(s.slice, ast.Constant)
            and isinstance(s.slice.value, str)}


def forbidden_imports(tree: ast.AST) -> list[str]:
    found = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            found.update(a.name.split(".")[0] for a in n.names)
        elif isinstance(n, ast.ImportFrom) and n.module:
            found.add(n.module.split(".")[0])
    bad = found & (set(FORBIDDEN_MODULES) | set(kc.MODULE_CAM))
    calls = [n.lineno for n in ast.walk(tree) if isinstance(n, ast.Call)
             and _call_name(n) in ("train_test_split", "getcwd", "getpid", "now", "today")]
    names = [n.lineno for n in ast.walk(tree) if isinstance(n, ast.Name)
             and n.id == "train_test_split"]
    return sorted(bad) + [f"line {x}" for x in sorted(set(calls + names))]


def rule_constant_nodes(tree: ast.AST) -> set[int]:
    """ids of every node inside a module-level checker rule constant."""
    out: set[int] = set()
    for n in getattr(tree, "body", []):
        if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id in CHECKER_RULE_TABLES
                                             for t in n.targets):
            out.update(id(m) for m in ast.walk(n.value))
    return out


def target_reads(tree: ast.AST) -> list[int]:
    rules = rule_constant_nodes(tree)
    lines = [n.lineno for n in ast.walk(tree)
             if isinstance(n, ast.Constant) and n.value == TARGET_LITERAL and id(n) not in rules]
    lines += [n.lineno for n in ast.walk(tree) if isinstance(n, (ast.Name, ast.Attribute))
              and getattr(n, "id", getattr(n, "attr", "")) == "TARGET_COLUMN"]
    for n in ast.walk(tree):
        if isinstance(n, ast.Call) and _call_name(n) in READER_CALLS:
            for m in ast.walk(n):
                if ((isinstance(m, ast.Name) and m.id == "APP")
                        or (isinstance(m, ast.Constant) and isinstance(m.value, str)
                            and "application_train" in m.value)):
                    lines.append(n.lineno)
    return sorted(set(lines))


def two_column_ops(tree: ast.AST) -> list[int]:
    out = []
    for n in ast.walk(tree):
        if (isinstance(n, ast.BinOp) and isinstance(n.op, ast.Sub)
                and _string_subscripts(n.left) and _string_subscripts(n.right)):
            out.append(n.lineno)
        if isinstance(n, ast.Compare):
            sides = [n.left] + list(n.comparators)
            for i, op in enumerate(n.ops):
                if (isinstance(op, ORDERING) and _string_subscripts(sides[i])
                        and _string_subscripts(sides[i + 1])):
                    out.append(n.lineno)
    return sorted(set(out))


def named_calls(tree: ast.AST, names: tuple) -> list[int]:
    out = []
    for n in ast.walk(tree):
        if isinstance(n, ast.Call) and _call_name(n) in names:
            # str.join on a literal separator is string formatting, not a table join.
            if (_call_name(n) == "join" and isinstance(n.func, ast.Attribute)
                    and isinstance(n.func.value, ast.Constant)
                    and isinstance(n.func.value.value, str)):
                continue
            out.append(n.lineno)
        elif isinstance(n, (ast.Name, ast.Attribute)) and names is DATE_CALLS:
            if getattr(n, "id", getattr(n, "attr", "")) in DATE_CALLS:
                out.append(n.lineno)
    return sorted(set(out))


def build_date_uses(tree: ast.AST) -> list[dict]:
    out = []
    for fn in ast.walk(tree):
        if isinstance(fn, ast.FunctionDef):
            for n in ast.walk(fn):
                if isinstance(n, ast.Name) and n.id == "BUILD_DATE":
                    out.append({"function": fn.name, "line": n.lineno})
    return out


def _axis_refs(node: ast.AST) -> set[str]:
    refs: set[str] = set()
    for n in ast.walk(node):
        text = None
        if isinstance(n, ast.Constant) and isinstance(n.value, str):
            text = n.value
        elif isinstance(n, ast.Name):
            text = n.id
        elif isinstance(n, ast.Attribute):
            text = n.attr
        if text:
            refs.update(a for a in AXIS_NAMES + ("leakage_assessment_status",)
                        if a in text.lower())
    return refs


def _target_axis(node: ast.AST) -> str | None:
    if isinstance(node, ast.Name) and node.id in AXIS_NAMES:
        return node.id
    if isinstance(node, ast.Attribute) and node.attr in AXIS_NAMES:
        return node.attr
    if (isinstance(node, ast.Subscript) and isinstance(node.slice, ast.Constant)
            and node.slice.value in AXIS_NAMES):
        return node.slice.value
    return None


def axis_assignments(tree: ast.AST) -> list[dict]:
    skip = rule_constant_nodes(tree)
    out = []
    for n in ast.walk(tree):
        if id(n) in skip:
            continue
        if isinstance(n, (ast.Assign, ast.AnnAssign, ast.AugAssign)) and n.value is not None:
            targets = n.targets if isinstance(n, ast.Assign) else [n.target]
            for t in targets:
                axis = _target_axis(t)
                if axis:
                    out.append({"axis": axis, "refs": sorted(_axis_refs(n.value)),
                                "line": n.lineno})
        elif isinstance(n, ast.Dict):
            for k, v in zip(n.keys, n.values):
                if isinstance(k, ast.Constant) and k.value in AXIS_NAMES:
                    out.append({"axis": k.value, "refs": sorted(_axis_refs(v)), "line": v.lineno})
        elif isinstance(n, ast.keyword) and n.arg in AXIS_NAMES:
            out.append({"axis": n.arg, "refs": sorted(_axis_refs(n.value)),
                        "line": n.value.lineno})
    return out


def cross_axis(assignments: list[dict]) -> list[dict]:
    return [a for a in assignments
            if set(a["refs"]) & set(FORBIDDEN_AXIS_SOURCES.get(a["axis"], ()))]


def ast_report(src: str) -> dict:
    tree = ast.parse(src)
    return {
        "common_scan": kc.quet_ast(src),
        "forbidden_imports_and_calls": forbidden_imports(tree),
        "target_reads": target_reads(tree),
        "two_column_operations": two_column_ops(tree),
        "date_calls": named_calls(tree, DATE_CALLS),
        "aggregation_join_dedup_calls": named_calls(tree, AGGREGATION_CALLS),
        "value_handling_calls": named_calls(tree, VALUE_CALLS),
        "build_date_uses": build_date_uses(tree),
        "cross_axis_assignments": cross_axis(axis_assignments(tree)),
    }


# --------------------------------------------------------------------------
# Provenance (plan §7.3). BUILD_DATE is referenced here and nowhere else.
# --------------------------------------------------------------------------


def provenance_block() -> dict:
    raw_files = [{"file": f"data/raw/{n}", "sha256": sha256_of(DATA_RAW / n)}
                 for n in sorted(RAW_FILE_SPECS)]
    return {
        "build_date": BUILD_DATE,
        "label": LABEL_NON_PARAMETER,
        "raw_integrity": f"PASS {len(RAW_FILE_SPECS)}/{len(RAW_FILE_SPECS)} SHA-256, before "
                         f"and after the build",
        "raw_files": raw_files,
        "script_file": "scripts/leakage_evidence.py",
        "script_sha256": sha256_of(Path(__file__).resolve()),
        "common_module_file": "scripts/khao_sat_chung.py",
        "common_module_sha256": sha256_of(Path(kc.__file__).resolve()),
        "common_module_frozen_commit": FROZEN_COMMON_MODULE_COMMIT,
        "dictionary_file": rel(DICTIONARY_DOC),
        "dictionary_sha256": sha256_of(DICTIONARY_DOC),
        "contract_file": rel(CONTRACT_DOC),
        "contract_sha256": sha256_of(CONTRACT_DOC),
        "plan_file": rel(PLAN_DOC),
        "plan_sha256": sha256_of(PLAN_DOC),
        "evidence_files": [{"file": p, "commit": c, "sha256": sha256_of(PROJECT_ROOT / p)}
                           for p, c, _ in (REUSE_FILES[k] for k in sorted(REUSE_FILES))],
        "python": sys.version.split()[0], "pandas": pd.__version__, "numpy": np.__version__,
        "input_manifest": [f["file"] for f in raw_files] + [
            rel(DICTIONARY_DOC), rel(CONTRACT_DOC), rel(PLAN_DOC)] + [
            REUSE_FILES[k][0] for k in sorted(REUSE_FILES)],
        "output_manifest": [f"docs/{DOC_NAME}.md", f"docs/evidence/{DOC_NAME}/evidence.json"],
        "deterministic_build": {
            "protocol": "3 builds with PYTHONHASHSEED 0 → 1 → 0, byte comparison of the report "
                        "and the evidence",
            "json": "sort_keys=True, allow_nan=False", "clock": "never read"},
    }


# --------------------------------------------------------------------------
# Report
# --------------------------------------------------------------------------


def status_short(s: str | None) -> str:
    return "—" if s is None else s


def render(ev: dict) -> str:
    pv = ev["provenance"]
    units = ev["constituents"]
    assessments = ev["assessments"]
    summaries = ev["candidate_summaries"]
    by_unit = {u["constituent_id"]: u for u in units}
    L: list[str] = []
    w = L.append

    w("# STEP 1.7 — Leakage Evidence")
    w("")
    w(f"> **{LABEL_NON_PARAMETER}.** Evidence and status only. Contract "
      f"`{pv['contract_file']}` · plan `{pv['plan_file']}` · build date `{pv['build_date']}`.")
    w("")
    w("## 1. Scope and boundaries")
    w("")
    for code in sorted(BOUNDARY):
        w(f"- **{code}.** {BOUNDARY[code]}")
    w("")
    n_units = len(units)
    n_cols = sum(1 for u in units if not u["column_set"])
    w(f"The register holds {len(ev['candidates'])} candidates, {n_units} assessment units — "
      f"{n_cols} constituent columns and {n_units - n_cols} predefined column-set "
      f"structural/key unit — {len(assessments)} dimension assessments and {len(summaries)} "
      f"derived candidate summaries.")
    w("")
    w("## 2. Method")
    w("")
    w("Two leakage dimensions are assessed separately: **OUTCOME** — does the information derive "
      "from, or follow, the outcome of the current loan — and **AVAILABILITY** — is the "
      "information available at the reference point, the current application. Temporal evidence "
      "and structural/key evidence are evidence layers, not dimensions. Each check carries two "
      "independent axes, the evidence level of the published statement and the consistency of "
      "the raw data with it; each assessment carries one status.")
    w("")
    w("### 2.1. Wording classes")
    w("")
    w("| Class | Units |")
    w("|---|---|")
    for wc in WORDING_CLASSES:
        ids = [u["constituent_id"] for u in units if u["wording_class"] == wc]
        w(f"| `{wc}` | {', '.join(ids) if ids else '—'} |")
    w("")
    w("### 2.2. Check results and status rules")
    w("")
    w("| Rule | Dimensions | Result | Condition |")
    w("|---|---|---|---|")
    for code, r in sorted(ev["status_rules"].items()):
        w(f"| {code} | {', '.join(r['dimensions'])} | {r['result']} | {cell(r['condition'])} |")
    w("")
    w("Per assessment: any `ESTABLISHED` check gives `SIGNAL_OBSERVED`; else any `TRIGGER` gives "
      "`SIGNAL_NOT_EXCLUDED`; else, when every check is `ABSENT`, `NO_SIGNAL_OBSERVED`; "
      "otherwise `NOT_ASSESSABLE`. The order applies within one unit only.")
    w("")
    w(f"Candidate summaries: {AGGREGATION_RULE}")
    w("")
    w("Numbers are labelled `REUSED` (committed, unchanged, traced by file, commit and key), "
      "`NEW` (measured directly from raw data) or `derived calculation`; no derived calculation "
      "was needed.")
    w("")
    w("## 3. Assessment-unit registry")
    w("")
    w("| Unit | Table | Column | Class | Evidence question |")
    w("|---|---|---|---|---|")
    for u in units:
        col = (f"column set ({fmt_int(len(ev['cs15_column_set']['columns']))} columns)"
               if u["column_set"] else f"`{u['column']}`")
        w(f"| {u['constituent_id']} | `{u['table']}` | {col} | `{u['wording_class']}` | "
          f"{cell(u['evidence_question'])} |")
    w("")
    w("## 4. Candidate summaries")
    w("")
    w("| Candidate | Dimension | NO_SIGNAL_OBSERVED | SIGNAL_OBSERVED | SIGNAL_NOT_EXCLUDED | "
      "NOT_ASSESSABLE | Uniform status |")
    w("|---|---|---:|---:|---:|---:|---|")
    for s in summaries:
        p = s["status_profile"]
        w(f"| {s['candidate_id']} | {s['dimension']} | {p[NSO]} | {p[SO]} | {p[SNE]} | "
          f"{p[NA_STATUS]} | {status_short(s.get('uniform_status'))} |")
    w("")
    w("## 5. Evidence per candidate")
    for c in ev["candidates"]:
        w("")
        w(f"### {c['candidate_id']} — {cell(c['name'])}")
        w("")
        w(f"Evidence classes: {', '.join(c['evidence_classes'])}.")
        w("")
        w("| Unit | Column | OUTCOME | AVAILABILITY |")
        w("|---|---|---|---|")
        for uid in c["constituents"]:
            u = by_unit[uid]
            st = {a["dimension"]: a for a in assessments if a["constituent_id"] == uid}
            col = "column set" if u["column_set"] else f"`{u['column']}`"
            w(f"| {uid} | {col} | {st[OUTCOME]['leakage_assessment_status']} "
              f"({st[OUTCOME]['status_rule']}) | {st[AVAILABILITY]['leakage_assessment_status']} "
              f"({st[AVAILABILITY]['status_rule']}) |")
        w("")
        w("| Check | Kind | Claim | Evidence | Consistency | Result |")
        w("|---|---|---|---|---|---|")
        for a in assessments:
            if a["candidate_id"] != c["candidate_id"]:
                continue
            for ch in a["checks"]:
                w(f"| {ch['check_id']} | {ch['kind']} | {cell(ch['claim'])} | "
                  f"{ch['evidence_level']} | {ch['consistency_status']} | "
                  f"{ch['result']} ({ch['rule_code']}) |")
        nums = []
        for a in assessments:
            if a["candidate_id"] != c["candidate_id"] or a["dimension"] != AVAILABILITY:
                continue
            for ch in a["checks"]:
                for x in ch["numbers"]:
                    nums.append((a["constituent_id"], x))
        if nums:
            w("")
            w("| Unit | Quantity | Value | Label | Source |")
            w("|---|---|---:|---|---|")
            for uid, x in nums:
                if x["label"] == LABEL_REUSED:
                    srcs = f"`{x['evidence_file'].split('/')[-2]}` · `{x['json_key']}`"
                else:
                    srcs = f"{x['id']} · raw `{x['table']}` · `{x['column']}`"
                role = " (context only)" if x.get("role") == "context" else ""
                w(f"| {uid} | {x['quantity']}{role} | {fmt_value(x['value'])} | {x['label']} | "
                  f"{srcs} |")
        notes = []
        for a in assessments:
            if a["candidate_id"] == c["candidate_id"] and a["unresolved_note"]:
                notes.append(f"- **{a['assessment_id']}** — {cell(a['unresolved_note'])}")
        if notes:
            w("")
            w("Unresolved notes:")
            w("")
            L.extend(notes)
    w("")
    w("## 6. Status counts per dimension")
    w("")
    w("| Dimension | NO_SIGNAL_OBSERVED | SIGNAL_OBSERVED | SIGNAL_NOT_EXCLUDED | "
      "NOT_ASSESSABLE | Units |")
    w("|---|---:|---:|---:|---:|---:|")
    for dim in DIMENSIONS:
        cnt = ev["status_counts"][dim]
        w(f"| {dim} | {cnt[NSO]} | {cnt[SO]} | {cnt[SNE]} | {cnt[NA_STATUS]} | "
          f"{sum(cnt.values())} |")
    w("")
    w("Counts are descriptive only.")
    w("")
    w("## 7. Unresolved items")
    w("")
    w("| # | Item |")
    w("|---|---|")
    for code, text in ev["unresolved"]["contract"]:
        w(f"| {code} | {cell(text)} |")
    w("")
    w("Recorded during the build:")
    w("")
    w("| Reason | Units | Note |")
    w("|---|---|---|")
    for r in ev["unresolved"]["build_recorded"]:
        w(f"| {r['reason']} | {', '.join(r['constituents'])} | {cell(r['note'])} |")
    w("")
    w("## 8. D1–D8 cross-reference")
    w("")
    w("| Code | Title | Consistency | Resolution | Units |")
    w("|---|---|---|---|---|")
    for d in ev["discrepancy_crossref"]:
        w(f"| {d['code']} | {cell(d['title'])} | {d['consistency_status']} | "
          f"{d['resolution_status']} | {', '.join(d['constituents']) or '—'} |")
    w("")
    w("Cited from STEP 1.6, unchanged.")
    w("")
    w("## 9. Deferred item")
    w("")
    w(BOUNDARY["B4"])
    w("")
    w("## 10. Questions handed to PHASE 2")
    w("")
    for s in summaries:
        w(f"- **{s['summary_id']}** — {cell(s['phase2_question'])}")
    w("")
    w("## 11. Diagnostic cross-tab")
    w("")
    w(STATEMENT_CROSSTAB_DIAGNOSTIC)
    w("")
    w("| Evidence level | " + " | ".join(CONSISTENCY_STATUSES) + " |")
    w("|---|" + "---:|" * len(CONSISTENCY_STATUSES))
    for level in EVIDENCE_LEVELS:
        row = ev["diag_crosstab"][level]
        w(f"| {level} | " + " | ".join(str(row[c]) for c in CONSISTENCY_STATUSES) + " |")
    w("")
    w("## 12. Provenance and determinism")
    w("")
    w("| Item | Value |")
    w("|---|---|")
    w(f"| Build date | `{pv['build_date']}` |")
    w(f"| Raw integrity | {pv['raw_integrity']} |")
    w(f"| Script SHA-256 | `{pv['script_sha256']}` |")
    w(f"| Common module SHA-256 | `{pv['common_module_sha256']}` (frozen, "
      f"`{pv['common_module_frozen_commit']}`) |")
    w(f"| Dictionary SHA-256 | `{pv['dictionary_sha256']}` |")
    w(f"| Contract SHA-256 | `{pv['contract_sha256']}` |")
    w(f"| Plan SHA-256 | `{pv['plan_sha256']}` |")
    for f in pv["evidence_files"]:
        w(f"| `{f['file']}` | `{f['commit']}` · `{f['sha256']}` |")
    w(f"| Python · pandas · numpy | {pv['python']} · {pv['pandas']} · {pv['numpy']} |")
    w(f"| Determinism | {pv['deterministic_build']['protocol']} |")
    w("")
    return "\n".join(L)


# --------------------------------------------------------------------------
# Build
# --------------------------------------------------------------------------


def hard_stop_inputs() -> None:
    problems = verify_raw_data()
    if problems:
        raise SystemExit("HARD STOP - raw integrity before build:\n" + "\n".join(problems))
    pins = [(Path(kc.__file__).resolve(), FROZEN_COMMON_MODULE_SHA256),
            (DICTIONARY_DOC, DICTIONARY_SHA256), (CONTRACT_DOC, CONTRACT_SHA256),
            (PLAN_DOC, PLAN_SHA256)] + [
        (PROJECT_ROOT / p, s) for p, _, s in REUSE_FILES.values()]
    bad = [str(p) for p, s in pins if sha256_of(p) != s]
    if bad:
        raise SystemExit("HARD STOP - pinned input differs:\n" + "\n".join(bad))


def build(out_dir: Path | None) -> dict:
    hard_stop_inputs()
    entries = load_dictionary()
    if len(entries) != 219:
        raise SystemExit(f"HARD STOP - dictionary has {len(entries)} descriptions")
    desc = descriptions(entries)
    cands = registry()
    for c in cands:
        for u in c.units:
            if u.column and (u.table, u.column) not in desc:
                raise SystemExit(f"HARD STOP - {u.uid}: no dictionary entry")
            for ph in (u.phrase, u.outcome_phrase):
                if ph and u.column and ph not in desc[(u.table, u.column)]:
                    raise SystemExit(f"HARD STOP - {u.uid}: phrase not verbatim: {ph}")
    header = read_header(DATA_RAW / PREV, RAW_FILE_SPECS[PREV].encoding)
    missing = [c for _, c in NEW_MEASUREMENTS if c not in header]
    if missing:
        raise SystemExit(f"HARD STOP - {PREV} lacks {missing}")

    reuse = Reuse()
    new = measure_new()
    units, assessments, summaries = assess(cands, reuse, new, desc)
    cs15, outcome_col = column_set_cs15(entries)
    counts = {dim: {s: sum(1 for a in assessments if a["dimension"] == dim
                           and a["leakage_assessment_status"] == s) for s in STATUSES}
              for dim in DIMENSIONS}
    src_self = Path(__file__).read_text(encoding="utf-8")
    ev = {
        "provenance": provenance_block(),
        "enums": {"dimension": list(DIMENSIONS), "status": list(STATUSES),
                  "result": list(RESULTS), "evidence_level": list(EVIDENCE_LEVELS),
                  "consistency_status": list(CONSISTENCY_STATUSES),
                  "wording_class": list(WORDING_CLASSES), "number_label": list(NUMBER_LABELS)},
        "status_rules": STATUS_RULES,
        "boundary_statements": BOUNDARY,
        "candidates": [{"candidate_id": c.cid, "name": c.name, "evidence_classes": list(c.classes),
                        "constituents": [u.uid for u in c.units]} for c in cands],
        "constituents": units,
        "cs15_column_set": {"columns": cs15, "excluded": sorted([config.ID_COLUMN, outcome_col]),
                            "basis": "application_train dictionary entries except the key 'ID "
                                     "of loan in our sample' and the entry described as the "
                                     "target variable"},
        "wording_classes": {wc: sorted(u["constituent_id"] for u in units
                                       if u["wording_class"] == wc) for wc in WORDING_CLASSES},
        "zero_explicit": sorted(f"{t} {c}" for t, c in ZERO_EXPLICIT),
        "sign_convention": {"DAYS_": "UNRESOLVED", "basis": "no DAYS_ description states a sign "
                            "convention; MONTHS_BALANCE statements are not transferred (P2)"},
        "value_365243_status": UNDETERMINED,
        "measurements_new": [new[k] for k in sorted(new)],
        "reused_sources": reuse.sources(),
        "assessments": assessments,
        "candidate_summaries": summaries,
        "status_counts": counts,
        "unresolved": {"contract": [list(x) for x in CONTRACT_UNRESOLVED],
                       "build_recorded": build_recorded_unresolved(assessments)},
        "discrepancy_crossref": crossref(reuse, units),
        "deferred": {"item": "N2", "status": "PENDING / DEFERRED", "executed": False,
                     "statement": BOUNDARY["B4"]},
        "external_escalation": {"opened": False, "sources": []},
        "diag_crosstab": cross_tab(assessments),
        "ast": ast_report(src_self),
    }
    p = output_paths(out_dir)
    kc.ghi_evidence(p["evidence"], ev)
    p["report"].parent.mkdir(parents=True, exist_ok=True)
    p["report"].write_text(render(ev), encoding="utf-8")
    after = verify_raw_data()
    if after:
        raise SystemExit("HARD STOP - raw integrity after build:\n" + "\n".join(after))
    print(f"build done · {len(units)} units · {len(assessments)} assessments · "
          f"{len(summaries)} summaries")
    return ev


# --------------------------------------------------------------------------
# Validate - 46 gate definitions, 46 executions (plan §9)
# --------------------------------------------------------------------------

PASS, FAIL, NA_GATE = "PASS", "FAIL", "NOT_APPLICABLE"
VERDICT_TERMS = (r"\bKEEP\b", r"\bDROP\b", r"\bSAFE\b", r"\bUNSAFE\b", r"APPROVED FEATURE",
                 r"REJECTED FEATURE", r"leak-free", r"safe to use", r"\beligible\b",
                 r"\bsentinel\b")
METRIC_TERMS = (r"\bthreshold\b", r"\bAUC\b", r"\bGini\b", r"\bWOE\b", r"\bIV\b", r"\bMI\b",
                r"\bPSI\b", r"bad[- ]rate")
NOT_365243_WORDS = (r"\bsentinel\b", r"error code", r"missing code", r"encoded missing")
TARGET_TEXT = ("Target variable", "first Y installments", "late payment more than X days")
DAYS_FORBIDDEN_BASIS = ("freshest", "means the information at application", "MONTHS_BALANCE")


def without_boundaries(text: str) -> str:
    out = flatten(text)
    for s in BOUNDARY.values():
        out = re.sub(re.escape(flatten(s)), " ", out)
    return re.sub(re.escape(flatten(STATEMENT_CROSSTAB_DIAGNOSTIC)), " ", out)


def all_numbers(ev: dict) -> list[dict]:
    found = []

    def walk(o):
        if isinstance(o, dict):
            if "quantity" in o and "value" in o and "label" in o:
                found.append(o)
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(ev.get("assessments", []))
    walk(ev.get("measurements_new", []))
    return found


def plan_section(text: str, start: str, end: str) -> str:
    m = re.search(re.escape(start) + r".*?(?=" + re.escape(end) + ")", text, re.S)
    return m.group(0) if m else ""


def validate(out_dir: Path | None) -> int:
    p = output_paths(out_dir)
    results: list[tuple[str, str, str]] = []

    def gate(gid: str, fn) -> None:
        try:
            out = fn()
            state, detail = (out if isinstance(out, tuple) else (PASS if out else FAIL, ""))
        except Exception as exc:  # a gate that cannot evaluate is a FAIL, never a PASS
            state, detail = FAIL, f"{type(exc).__name__}: {exc}"
        results.append((gid, state, detail))

    ev = json.loads(p["evidence"].read_text(encoding="utf-8"))
    ev_text = p["evidence"].read_text(encoding="utf-8")
    md = p["report"].read_text(encoding="utf-8")
    src = Path(__file__).read_text(encoding="utf-8")
    tree = ast.parse(src)
    plan_text = PLAN_DOC.read_text(encoding="utf-8")
    contract_text = CONTRACT_DOC.read_text(encoding="utf-8")
    entries = load_dictionary()
    desc = descriptions(entries)
    reuse = Reuse()
    units = ev.get("constituents", [])
    assessments = ev.get("assessments", [])
    summaries = ev.get("candidate_summaries", [])
    checks = [(a, ch) for a in assessments for ch in a.get("checks", [])]

    # ---------------- L1 ----------------
    gate("L1.1 raw integrity 8/8 after the build", lambda: (
        (PASS, "") if not verify_raw_data() else (FAIL, "; ".join(verify_raw_data()))))

    def l12():
        bad = [p_ for p_, _, s in REUSE_FILES.values() if sha256_of(PROJECT_ROOT / p_) != s]
        return (PASS if not bad else FAIL, str(bad))
    gate("L1.2 evidence files 01-05 match their pinned SHA-256", l12)

    def l13():
        pinned = re.search(r"Contract pinned \| SHA-256 `([0-9a-f]{64})`", plan_text).group(1)
        actual = sha256_of(CONTRACT_DOC)
        ok = (sha256_of(DICTIONARY_DOC) == DICTIONARY_SHA256 and actual == pinned
              == CONTRACT_SHA256)
        return (PASS if ok else FAIL, f"contract {actual[:12]} pinned {pinned[:12]}")
    gate("L1.3 dictionary and contract match their pins", l13)
    gate("L1.4 frozen common module unchanged",
         lambda: sha256_of(Path(kc.__file__).resolve()) == FROZEN_COMMON_MODULE_SHA256)

    # ---------------- L2 ----------------
    def l21():
        spec = RAW_FILE_SPECS[PREV]
        header = read_header(DATA_RAW / PREV, spec.encoding)
        miss = [c for _, c in NEW_MEASUREMENTS if c not in header]
        rows = count_data_rows(DATA_RAW / PREV)
        return (PASS if not miss and rows == spec.rows else FAIL, f"missing={miss} rows={rows}")
    gate("L2.1 schema of the only raw read", l21)

    def l22():
        bad = [u["constituent_id"] for u in units
               if not u["column_set"] and (u["table"], u["column"]) not in desc]
        cs = ev["cs15_column_set"]["columns"]
        app_cols = {e.column for e in entries if e.table == APP}
        committed = set(resolve(reuse.docs["01"], "A.cot_theo_thu_tu"))
        excluded = committed - set(cs)
        ok = (not bad and set(cs) <= app_cols and len(cs) == 120 and len(excluded) == 2
              and config.ID_COLUMN in excluded)
        return (PASS if ok else FAIL, f"bad={bad} column_set={len(cs)} excluded={len(excluded)}")
    gate("L2.2 registry columns exist in the dictionary", l22)

    def l23():
        bad = []
        for u in units:
            if u["column_set"] or not u["wording_phrase"]:
                continue
            if flatten(u["wording_phrase"]) not in flatten(desc[(u["table"], u["column"])]):
                bad.append(u["constituent_id"])
        for a, ch in checks:
            u = next(x for x in units if x["constituent_id"] == a["constituent_id"])
            if u["column_set"]:
                continue
            d_ = flatten(desc[(u["table"], u["column"])])
            for q in [ch.get("reference_phrase", "")] + re.findall(r'"([^"]+)"',
                                                                   ch.get("evidence_basis", "")):
                if q and flatten(q) not in d_ and not q.startswith(u["table"]):
                    bad.append(ch["check_id"])
        for (cid, col), ph in BASIS_PHRASES.items():
            cols = [u for u in units if u["candidate_id"] == cid and col in ("*", u["column"])]
            if any(flatten(ph) not in flatten(desc[(u["table"], u["column"])]) for u in cols):
                bad.append(f"{cid} basis")
        return (PASS if not bad else FAIL, str(sorted(set(bad))[:6]))
    gate("L2.3 quotes are verbatim", l23)

    # ---------------- L3 ----------------
    def l31():
        spec = registry()
        want_units = {u.uid: u for c in spec for u in c.units}
        ev_units = {u["constituent_id"]: u for u in units}
        problems = []
        if [c["candidate_id"] for c in ev["candidates"]] != [f"CS-{i:02d}" for i in range(1, 18)]:
            problems.append("candidates")
        if sorted(ev_units) != sorted(want_units) or len(units) != 40:
            problems.append("units")
        if sum(1 for u in units if u["column_set"]) != 1:
            problems.append("column-set count")
        pairs = [(a["constituent_id"], a["dimension"]) for a in assessments]
        if len(pairs) != 80 or len(set(pairs)) != 80:
            problems.append("assessments")
        if len(summaries) != 34:
            problems.append("summaries")
        sec61 = plan_section(plan_text, "### 6.1.", "### 6.2.")
        for c in spec:
            row = next((ln for ln in sec61.split("\n") if ln.startswith(f"| {c.cid} |")), "")
            count = re.search(r"\| (\d+) \|", row)
            if not count or int(count.group(1)) != len(c.units):
                problems.append(f"{c.cid} count")
            for u in c.units:
                if u.column and u.column not in row and f"_{u.column.split('_')[-1]}" not in row:
                    problems.append(f"{u.uid} not in plan §6.1")
        sec82 = plan_section(plan_text, "### 8.2.", "### 8.3.")
        for u in units:
            wrow = next((ln for ln in sec82.split("\n") if ln.startswith(f"| `{u['wording_class']}` |")),
                        "")
            stem = u["table"].split(".")[0]
            if not (f"`{u['column']}`" in wrow or u["candidate_id"] in wrow
                    or (u["wording_class"] == PER_TABLE and f"`{stem}`" in wrow)):
                problems.append(f"{u['constituent_id']} class {u['wording_class']}")
            spec_u = want_units.get(u["constituent_id"])
            if spec_u and spec_u.wclass != u["wording_class"]:
                problems.append(f"{u['constituent_id']} class differs from registry")
        groups: dict = {}
        for u in units:
            if not u["column_set"]:
                groups.setdefault((u["table"], u["column"]), []).append(u)
        for key, members in groups.items():
            if len(members) > 1:
                qs = [m["evidence_question"] for m in members]
                procs = [m["procedure"] for m in members]
                ids = [ch["check_id"] for a, ch in checks
                       if a["constituent_id"] in {m["constituent_id"] for m in members}]
                if len(set(qs)) != len(qs) or not all(procs) or len(set(ids)) != len(ids):
                    problems.append(f"R2 {key}")
        return (PASS if not problems else FAIL, str(problems[:6]) if problems else
                f"40 units, 80 assessments, 34 summaries, "
                f"{sum(1 for v in groups.values() if len(v) > 1)} shared columns")
    gate("L3.1 coverage, assessment units, classes, shared columns", l31)

    def l32():
        bad = [a["assessment_id"] for a in assessments
               if a.get("leakage_assessment_status") not in STATUSES]
        bad += [s["summary_id"] for s in summaries
                if "uniform_status" in s and s["uniform_status"] not in STATUSES]
        reach = {dim: {STATUS_BY_RESULT[r["result"]] for r in ev["status_rules"].values()
                       if dim in r["dimensions"]} | {NA_STATUS} for dim in DIMENSIONS}
        unreachable = {dim: sorted(set(STATUSES) - reach[dim]) for dim in DIMENSIONS}
        ok = not bad and not any(unreachable.values())
        return (PASS if ok else FAIL, f"bad={bad[:4]} unreachable={unreachable}")
    gate("L3.2 status vocabulary and framework", l32)

    def l33():
        bad = [a["assessment_id"] for a in assessments if not a.get("checks")]
        bad += [ch.get("check_id") for _, ch in checks
                if ch.get("evidence_level") not in EVIDENCE_LEVELS
                or ch.get("consistency_status") not in CONSISTENCY_STATUSES]
        return (PASS if not bad else FAIL, str(bad[:4]))
    gate("L3.3 both axes on every check", l33)

    def l34():
        bad = []
        per: dict = {}
        for a in assessments:
            res = []
            for ch in a["checks"]:
                rule, result = evaluate(ch, a["dimension"])
                if (rule, result) != (ch.get("rule_code"), ch.get("result")):
                    bad.append(ch["check_id"])
                res.append(result)
            if status_of(res) != a.get("leakage_assessment_status"):
                bad.append(a["assessment_id"])
            per.setdefault((a["candidate_id"], a["dimension"]), {})[a["constituent_id"]] = \
                a.get("leakage_assessment_status")
        for s in summaries:
            want = summarize(per.get((s["candidate_id"], s["dimension"]), {}))
            got = {k: s.get(k) for k in ("status_profile", "constituents_by_status",
                                         "aggregation_rule", "uniform_status")}
            if {k: want.get(k) for k in got} != got:
                bad.append(s["summary_id"])
            if any(k in s for k in ("numbers", "checks", "evidence_basis")):
                bad.append(s["summary_id"] + " holds evidence")
        return (PASS if not bad else FAIL, str(bad[:5]))
    gate("L3.4 statuses follow the rules; summaries are derived", l34)

    def l35():
        so = [a for a in assessments if a.get("leakage_assessment_status") == SO]
        if not so:
            return NA_GATE, "no SIGNAL_OBSERVED assessment in this build"
        bad = [a["assessment_id"] for a in so if not any(
            ch.get("result") == ESTABLISHED and ch.get("evidence_level") in EVIDENCE_LEVELS[:3]
            and ch.get("evidence_basis") for ch in a["checks"])]
        return (PASS if not bad else FAIL, str(bad))
    gate("L3.5 SIGNAL_OBSERVED is evidenced", l35)

    def l36():
        bad = [ch["check_id"] for _, ch in checks
               if (ch.get("evidence_level") == "UNRESOLVED"
                   or ch.get("consistency_status") == CONFLICT) and not ch.get("unresolved_note")]
        bad += [ch["check_id"] for _, ch in checks
                if ch.get("evidence_level") == "INFERRED" and not ch.get("evidence_basis")]
        bad += [a["assessment_id"] for a in assessments
                if a.get("leakage_assessment_status") in (SNE, NA_STATUS)
                and not a.get("unresolved_note")]
        return (PASS if not bad else FAIL, str(bad[:5]))
    gate("L3.6 notes present", l36)

    def l37():
        bad = [a["assessment_id"] for a in assessments if not a.get("interpretation_boundary")]
        bad += [a["assessment_id"] for a in assessments
                if a.get("leakage_assessment_status") == NSO
                and BOUNDARY["B2"] not in a.get("interpretation_boundary", "")]
        bad += [s["summary_id"] for s in summaries if s.get("uniform_status") == NSO
                and not any(a["candidate_id"] == s["candidate_id"]
                            and a["dimension"] == s["dimension"]
                            and BOUNDARY["B2"] in a["interpretation_boundary"]
                            for a in assessments)]
        return (PASS if not bad else FAIL, str(bad[:5]))
    gate("L3.7 status scope (P1)", l37)

    def l38():
        bad = [s["summary_id"] for s in summaries
               if not s.get("phase2_question", "").endswith("?")
               or any(re.search(t, s["phase2_question"], re.I) for t in VERDICT_TERMS)]
        return (PASS if not bad else FAIL, str(bad[:4]))
    gate("L3.8 handoff questions", l38)

    def l39():
        bad = [ch["check_id"] for _, ch in checks
               if ch.get("wording_class") in (SCHEDULED, SCHED_AS_OF)
               and ch.get("rule_code") in ("AT2", "AE1")]
        bad += [ch["check_id"] for _, ch in checks
                if ch.get("rule_code") == "AN2" and ch.get("wording_class") != SCHED_AS_OF]
        return (PASS if not bad else FAIL, str(bad))
    gate("L3.9 OD-F and A4", l39)

    def l310():
        bad = []
        if ev.get("sign_convention", {}).get("DAYS_") != "UNRESOLVED":
            bad.append("sign convention")
        zero_units = {f"{t} {c}" for t, c in ZERO_EXPLICIT}
        if set(ev.get("zero_explicit", [])) != zero_units:
            bad.append("zero list")
        for a, ch in checks:
            basis = ch.get("evidence_basis", "") + " " + ch.get("reference_phrase", "")
            col = ch.get("column", "")
            if col.startswith("DAYS_") and any(f in basis for f in DAYS_FORBIDDEN_BASIS):
                bad.append(ch["check_id"])
            if any(t in basis for t in TARGET_TEXT):
                bad.append(ch["check_id"])
            ri = ch.get("rule_inputs", {})
            key = f"{a['constituent_id']}"
            u = next(x for x in units if x["constituent_id"] == key)
            if ri.get("zero_denotes_reference") and f"{u['table']} {u['column']}" not in zero_units:
                bad.append(ch["check_id"])
            if ri.get("application_point_stated") and f"{u['table']} {u['column']}" not in zero_units:
                bad.append(ch["check_id"])
            if "MONTHS_BALANCE" in col and "MONTHS_BALANCE" in basis and u["table"] not in basis \
                    and ch.get("axis_origin") == CARRIED:
                bad.append(ch["check_id"])
        return (PASS if not bad else FAIL, str(sorted(set(bad))[:5]))
    gate("L3.10 no semantic transfer or inference", l310)

    def l311():
        rest = without_boundaries(md)
        named = [t for t in NOT_365243_WORDS if re.search(t, rest, re.I)]
        bad = [ch["check_id"] for _, ch in checks if ch.get("result") in (TRIGGER, ABSENT)
               and any(k for k in ch.get("rule_inputs", {}) if "365243" in k
                       and "without" not in k)]
        ok = ev.get("value_365243_status") == UNDETERMINED and not named and not bad
        return (PASS if ok else FAIL, f"named={named} bad={bad}")
    gate("L3.11 365243 unchanged", l311)

    def l312():
        committed = {d["code"]: (d["consistency_status"], d["resolution_status"])
                     for d in reuse.docs["05"]["discrepancy_registry"]}
        got = {d["code"]: (d["consistency_status"], d["resolution_status"])
               for d in ev.get("discrepancy_crossref", [])}
        return (PASS if got == committed and len(got) == 8 else FAIL, str(sorted(got)))
    gate("L3.12 D1-D8 unchanged", l312)

    def l313():
        bad = []
        n = 0
        for _, ch in checks:
            if ch.get("axis_origin") != CARRIED:
                continue
            n += 1
            cf = ch.get("carried_from", {})
            row = reuse.inventory_row(cf.get("table"), cf.get("column"))
            if (row is None or row["evidence_level"] != ch.get("evidence_level")
                    or row["consistency_status"] != ch.get("consistency_status")):
                bad.append(ch["check_id"])
        return (PASS if not bad and n else FAIL, f"{n} carried checks; bad={bad[:4]}")
    gate("L3.13 carried axes unchanged", l313)

    def l314():
        bad = []
        nums = [x for x in all_numbers(ev) if x.get("label") == LABEL_REUSED]
        for x in nums:
            src_ = next((k for k, v in REUSE_FILES.items() if v[0] == x.get("evidence_file")), None)
            if (src_ is None or REUSE_FILES[src_][1] != x.get("commit")
                    or resolve(reuse.docs[src_], x["json_key"]) != x.get("value")):
                bad.append(x.get("json_key"))
        return (PASS if not bad and nums else FAIL, f"{len(nums)} REUSED; bad={bad[:4]}")
    gate("L3.14 REUSED numbers trace and match", l314)

    def l315():
        bad = []
        nums = all_numbers(ev)
        pos = {}
        for x in nums:
            if x.get("quantity") == "positive_rows" and x.get("label") == LABEL_REUSED:
                col = re.search(r"column=([A-Z0-9_]+)", x["json_key"]).group(1)
                pos[col] = x["value"]
        for x in nums:
            label = x.get("label")
            if label not in NUMBER_LABELS:
                bad.append(("label", x.get("quantity")))
            elif label == LABEL_NEW:
                cap = pos.get(x.get("column"))
                value = x.get("value")
                if (not all(x.get(k) for k in ("table", "column", "population", "calculation"))
                        or cap is None or not 0 <= value <= cap):
                    bad.append(("NEW", x.get("id")))
            elif label == LABEL_DERIVED and not (x.get("formula") and x.get("operands")):
                bad.append(("derived", x.get("quantity")))
            elif label == LABEL_REUSED and ("formula" in x or "operands" in x):
                bad.append(("REUSED with formula", x.get("json_key")))
        n_new = sum(1 for x in ev.get("measurements_new", []) if x.get("label") == LABEL_NEW)
        return (PASS if not bad and n_new == 6 else FAIL, f"{len(nums)} numbers; bad={bad[:4]}")
    gate("L3.15 number labels (P3, E2)", l315)

    def l316():
        ext = [a for a in assessments if a.get("external_source")]
        if not ext and not ev.get("external_escalation", {}).get("sources"):
            return NA_GATE, "no external source used"
        bad = [a["assessment_id"] for a in ext
               if not all(k in a["external_source"] for k in ("source", "URL", "access_date",
                                                              "purpose"))]
        return (PASS if not bad else FAIL, str(bad))
    gate("L3.16 external sources", l316)

    def l317():
        plan_scan = re.sub(r"## 10\. Mutation tests.*?(?=## 11\.)", " ", plan_text, flags=re.S)
        hits = []
        for name, text in (("contract", contract_text), ("plan", plan_scan), ("report", md)):
            for pat in DEFINITION_PATTERNS:
                if re.search(pat, flatten(text), re.I):
                    hits.append(name)
        return (PASS if not hits else FAIL, f"hits={hits}; plan §10 mutation examples excluded")
    gate("L3.17 independence layer A - documents", l317)

    def l318():
        found = cross_axis(axis_assignments(tree))
        return (PASS if not found else FAIL, str(found[:3]))
    gate("L3.18 independence layer B - code", l318)

    def l319():
        tab = ev.get("diag_crosstab", {})
        levels = [lv for lv, row in tab.items() if sum(row.values())]
        cons = {c for row in tab.values() for c, v in row.items() if v}
        if len(levels) < 2 or len(cons) < 2:
            return NA_GATE, "too few distinct values for the cross-tab to be meaningful"
        return (PASS if flatten(STATEMENT_CROSSTAB_DIAGNOSTIC) in flatten(md) else FAIL,
                f"{len(levels)} levels × {len(cons)} statuses")
    gate("L3.19 diagnostic cross-tab (layer C)", l319)

    # ---------------- L4 ----------------
    def l41():
        n_tables, bad_rows = kc.kiem_bang_markdown(md)
        return (PASS if bad_rows == 0 else FAIL, f"{n_tables} tables, {bad_rows} bad rows")
    gate("L4.1 Markdown tables", l41)
    gate("L4.2 control characters",
         lambda: kc.ky_tu_dieu_khien(md) == 0 and kc.ky_tu_dieu_khien(ev_text) == 0)
    gate("L4.3 anchors", lambda: (PASS if not kc.anchor_treo(md) else FAIL,
                                  str(kc.anchor_treo(md))))
    gate("L4.4 NON-PARAMETER label at the top", lambda: "NON-PARAMETER" in md[:2000])
    gate("L4.5 no absolute paths", lambda: "/Users/" not in md and "/Users/" not in ev_text)

    def scan(terms, flags=0):
        hits = []
        for text in (without_boundaries(md), without_boundaries(ev_text)):
            hits += [t for t in terms if re.search(t, text, flags)]
        return sorted(set(hits))
    gate("L4.6 no verdict wording (PGD-6)", lambda: (
        PASS if not scan(VERDICT_TERMS, re.I) else FAIL, str(scan(VERDICT_TERMS, re.I))))
    gate("L4.7 no threshold, no target metric", lambda: (
        PASS if not scan(METRIC_TERMS) else FAIL, str(scan(METRIC_TERMS))))
    gate("L4.8 AST forbidden modules and calls", lambda: (
        PASS if not forbidden_imports(tree) else FAIL, str(forbidden_imports(tree))))
    gate("L4.9 AST no TARGET, application_train never read", lambda: (
        PASS if not target_reads(tree) else FAIL, str(target_reads(tree))))
    gate("L4.10 AST no difference or ordering between two columns", lambda: (
        PASS if not two_column_ops(tree) else FAIL, str(two_column_ops(tree))))
    gate("L4.11 AST no calendar dates", lambda: (
        PASS if not named_calls(tree, DATE_CALLS) else FAIL, str(named_calls(tree, DATE_CALLS))))
    gate("L4.12 AST no aggregation, join or deduplication", lambda: (
        PASS if not named_calls(tree, AGGREGATION_CALLS) else FAIL,
        str(named_calls(tree, AGGREGATION_CALLS)) + " (str.join on a literal separator excluded)"))
    gate("L4.13 AST no value handling", lambda: (
        PASS if not named_calls(tree, VALUE_CALLS) else FAIL, str(named_calls(tree, VALUE_CALLS))))

    def l414():
        uses = build_date_uses(tree)
        bad = [u for u in uses if u["function"] != "provenance_block"]
        date_ok = re.search(r"\*\*`BUILD_DATE`:\*\* `([0-9-]+)`", plan_text).group(1) == \
            ev["provenance"]["build_date"]
        return (PASS if not bad and date_ok else FAIL, f"outside provenance: {bad}")
    gate("L4.14 AST BUILD_DATE only in provenance", l414)

    def l415():
        md_rest, ev_obj = without_boundaries(md), dict(ev)
        ev_obj.pop("deferred", None)
        ev_obj.pop("boundary_statements", None)
        ev_rest = json.dumps(ev_obj, sort_keys=True, ensure_ascii=False)
        n2 = bool(re.search(r"\bN2\b", md_rest) or re.search(r"\bN2\b", ev_rest))
        dup = [x for x in all_numbers(ev) if "duplicate" in str(x.get("quantity", "")).lower()]
        dup_ok = all(x.get("label") == LABEL_REUSED and x.get("json_key") == "F.trung_lap_bo_id"
                     and x.get("role") == "context" for x in dup)
        per_unit = {}
        for a, ch in checks:
            for x in ch.get("numbers", []):
                if "duplicate" in str(x.get("quantity", "")).lower():
                    per_unit.setdefault(a["constituent_id"], 0)
        ok = not n2 and dup_ok and set(per_unit) <= {"CS-15.C1"} and \
            ev.get("deferred", {}).get("executed") is False
        return (PASS if ok else FAIL, f"N2 outside B4={n2} duplicate numbers ok={dup_ok}")
    gate("L4.15 N2 absent (P4)", l415)

    def l416():
        missing = []
        for x in all_numbers(ev):
            v = x.get("value")
            if isinstance(v, (int, float, bool, list)) and fmt_value(v) not in md:
                missing.append((x.get("quantity"), fmt_value(v)))
        for dim in DIMENSIONS:
            cnt = ev["status_counts"][dim]
            row = f"| {dim} | {cnt[NSO]} | {cnt[SO]} | {cnt[SNE]} | {cnt[NA_STATUS]} |"
            if row not in md:
                missing.append(dim)
        return (PASS if not missing else FAIL, str(missing[:4]))
    gate("L4.16 report matches evidence", l416)

    def l417():
        images = sorted(x.name for x in p["evidence_dir"].rglob("*")
                        if x.suffix.lower() in (".png", ".jpg", ".jpeg", ".svg", ".pdf"))
        refs = re.findall(r"!\[|\.png|\.svg", md)
        return (PASS if not images and not refs else FAIL, f"images={images} refs={len(refs)}")
    gate("L4.17 zero figures (OD-J)", l417)

    def l418():
        pv = ev["provenance"]
        fields = ("build_date", "label", "raw_integrity", "raw_files", "script_sha256",
                  "common_module_sha256", "dictionary_sha256", "contract_sha256", "plan_sha256",
                  "evidence_files", "python", "pandas", "numpy", "input_manifest",
                  "output_manifest", "deterministic_build")
        ok = (all(pv.get(f) for f in fields) and len(pv["raw_files"]) == len(RAW_FILE_SPECS)
              and len(pv["evidence_files"]) == 5
              and pv["script_sha256"] == sha256_of(Path(__file__).resolve()))
        return (PASS if ok else FAIL, "")
    gate("L4.18 artifact-level provenance", l418)

    def l419():
        vn = re.findall(r"(?<![\w.])\d{1,3}(?:\.\d{3})+(?!\w|\.\d)", md)
        return (PASS if not vn and fmt_int(1716428) in md else FAIL, f"vn_style={vn[:4]}")
    gate("L4.19 English number format", l419)
    gate("L4.20 boundary statements B1-B8 present", lambda: (
        PASS if all(flatten(s) in flatten(md) for s in BOUNDARY.values()) else FAIL,
        str([k for k, s in BOUNDARY.items() if flatten(s) not in flatten(md)])))

    counts = {s: sum(1 for _, st, _ in results if st == s) for s in (PASS, FAIL, NA_GATE)}
    for gid, state, detail in results:
        print(f"  {state:<14} {gid}" + (f"   [{detail}]" if detail else ""))
    print(f"\nPASS {counts[PASS]} · FAIL {counts[FAIL]} · NOT_APPLICABLE {counts[NA_GATE]} "
          f"({len(results)} gate executions; 46 gates defined)")
    return 1 if counts[FAIL] or len(results) != 46 else 0


def main() -> int:
    ap = argparse.ArgumentParser(description="STEP 1.7 - leakage evidence")
    ap.add_argument("mode", choices=["build", "validate"])
    ap.add_argument("--out-dir", type=Path, default=None)
    ns = ap.parse_args()
    if ns.mode == "build":
        build(ns.out_dir)
        return 0
    return validate(ns.out_dir)


if __name__ == "__main__":
    raise SystemExit(main())
