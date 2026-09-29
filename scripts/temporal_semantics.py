"""STEP 1.6 - temporal semantics of the Home Credit Default Risk data.

Contract: plans/260925-roadmap-phase-0-10/execution-contract-step-1-6.md
Plan:     plans/260925-roadmap-phase-0-10/execution-plan-step-1-6.md

Run:
    .venv/bin/python scripts/temporal_semantics.py build
    .venv/bin/python scripts/temporal_semantics.py validate
    .venv/bin/python scripts/temporal_semantics.py build --out-dir <tmp-dir>

Descriptive only. Columns are classified from their official descriptions, and
published semantics are compared with observed raw values. No data are
transformed, no feature is built, and no leakage conclusion is drawn.
"""

from __future__ import annotations

import argparse
import ast
import json
import re
import resource
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import khao_sat_chung as kc  # noqa: E402  frozen common module; its API names are Vietnamese
import matplotlib.pyplot as plt  # noqa: E402
from src import config  # noqa: E402
from src.loading import (  # noqa: E402
    DICTIONARY_PHANTOM_COLUMNS, RAW_FILE_SPECS, count_data_rows, read_header, sha256_of,
    verify_raw_data,
)
from src.paths import DATA_RAW, DOCS_DIR, PLANS_DIR, PROJECT_ROOT  # noqa: E402

kc.khoa_determinism()

# --------------------------------------------------------------------------
# Build inputs. Fixed by the contract; the clock is never read.
# --------------------------------------------------------------------------

BUILD_DATE = "2026-09-28"
DOC_NAME = "05-temporal-semantics"
FIGURE_NAME = "01-days-value-range.png"
LABEL_NON_PARAMETER = "DESCRIPTIVE ONLY — NON-PARAMETER"

DICTIONARY_DOC = DOCS_DIR / "tu-dien-du-lieu.md"
PLAN_DIR = PLANS_DIR / "260925-roadmap-phase-0-10"
CONTRACT_DOC = PLAN_DIR / "execution-contract-step-1-6.md"
PLAN_DOC = PLAN_DIR / "execution-plan-step-1-6.md"

FROZEN_COMMON_MODULE_SHA256 = "a0d19bd42aa66c5cff16f89b2cc4de14e2875ff66d3ac0b9810d898fd513f4ff"
FROZEN_COMMON_MODULE_COMMIT = "e851ba7"

INVESTIGATED_VALUE = 365243
UNDETERMINED = "[CHƯA XÁC ĐỊNH]"
CHUNK_ROWS = 2_000_000

APP = "application_train.csv"
BUREAU = "bureau.csv"
BB = "bureau_balance.csv"
PREV = "previous_application.csv"
INST = "installments_payments.csv"
POS = "POS_CASH_balance.csv"
CARD = "credit_card_balance.csv"
DATA_TABLES = (APP, BUREAU, BB, PREV, INST, POS, CARD)
MONTH_TABLES = (BB, POS, CARD)

LABEL_A, LABEL_B, LABEL_C = "A", "B", "C"
TEMPORAL_RELATED = "TEMPORAL-RELATED"
NOT_TEMPORAL = "NOT TEMPORAL"
LABELS = (LABEL_A, LABEL_B, LABEL_C, TEMPORAL_RELATED, NOT_TEMPORAL)
MAIN_LABELS = (LABEL_A, LABEL_B, LABEL_C)
LABEL_NAMES = {
    LABEL_A: "TEMPORAL POSITION / RELATIVE TIME",
    LABEL_B: "DURATION / TEMPORAL LENGTH",
    LABEL_C: "CALENDAR COMPONENT",
    TEMPORAL_RELATED: "TEMPORAL-RELATED / NOT PRIMARY TEMPORAL VARIABLE",
    NOT_TEMPORAL: "NOT TEMPORAL",
}

EVIDENCE_LEVELS = ("DIRECT", "SUPPORTED", "INFERRED", "UNRESOLVED")
CONSISTENT, PARTIAL, CONFLICT, NOT_TESTABLE = (
    "CONSISTENT", "PARTIALLY_CONSISTENT", "CONFLICT", "NOT_TESTABLE")
CONSISTENCY_STATUSES = (CONSISTENT, PARTIAL, CONFLICT, NOT_TESTABLE)
RESOLUTION_STATUSES = ("RESOLVED", "PARTIALLY_RESOLVED", "UNRESOLVED")
DISCREPANCY_STATUSES = (PARTIAL, CONFLICT)

PROVENANCE_FIELDS = (
    "table", "column", "classification", "evidence_level", "consistency_status",
    "dictionary_quote", "raw_evidence", "external_source", "semantic_conclusion",
    "unresolved_note",
)
REGISTRY_FIELDS = (
    "observed_fact", "dictionary_claim", "evidence", "consistency_status", "resolution_status")
KNOWN_DISCREPANCIES = ("D1", "D2", "D3", "D4", "D5", "D6")

TIME_TOKENS = (
    "time", "date", "day", "month", "year", "hour", "before", "prior", "relative", "since",
    "until", "period", "duration", "age", "ago", "week", "minute", "when", "calendar",
    "timestamp",
)
HISTORICAL_TOKENS = TIME_TOKENS + ("days", "months", "previous")
HISTORICAL_SCAN_DATE = "2026-09-28"
HISTORICAL_SCAN_REPORTED = 146
WEEKDAY_NAMES = ("MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY", "SATURDAY", "SUNDAY")

MOST_THRESHOLD = 0.50

DIRECT_BASIS = ("The official description states this semantics explicitly and unambiguously; "
                "the verbatim quote is the basis.")

# Committed evidence of STEP 1.2-1.5 that may be reused (contract §9.3). The commit
# is the last commit that touched the file; the SHA-256 pins the exact content.
REUSE_FILES = {
    "01": ("docs/evidence/01-khao-sat-application-train/evidence.json", "cd91980"),
    "02": ("docs/evidence/02-khao-sat-bureau/evidence.json", "0cb5627"),
    "03": ("docs/evidence/03-khao-sat-previous/evidence.json", "18e5436"),
    "04": ("docs/evidence/04-khao-sat-pos-card/evidence.json", "e851ba7"),
}
REUSE_PREFIX = {
    APP: ("01", ""),
    BUREAU: ("02", "bang.bureau."),
    BB: ("02", "bang.bureau_balance."),
    PREV: ("03", "bang.previous_application."),
    INST: ("03", "bang.installments_payments."),
    POS: ("04", "bang.POS_CASH_balance."),
    CARD: ("04", "bang.credit_card_balance."),
}
REUSE_POLICY = (
    "A number is REUSED COMMITTED EVIDENCE only when all four conditions hold: same "
    "definition, same population (every row of the raw file), same computation (non-missing "
    "values, NaN excluded) and traceable provenance (evidence file, commit, JSON key). "
    "The STEP 1.2-1.5 statistics reused here - count, missing, distinct, min, max, negative "
    "count, zero count, month-range continuity and month-sequence structure - were computed "
    "on the full raw tables with exactly these definitions. Everything else is a NEW STEP 1.6 "
    "MEASUREMENT."
)

# --------------------------------------------------------------------------
# Statements the report must contain verbatim. Shared by render and validate so
# that the validator checks the exact wording and can exclude it from scans.
# --------------------------------------------------------------------------

STATEMENT_LEAKAGE = (
    "**STEP 1.6 draws no leakage conclusion.** No sentence of this report says that a column "
    "causes leakage, is safe, or sees the future; that question belongs to STEP 1.7."
)
STATEMENT_NO_DIFFERENCE = (
    "**No difference between two columns was computed.** Value ranges of different columns "
    "are compared only as separately described ranges."
)
STATEMENT_NO_ABSOLUTE_DATE = (
    "**No value was converted to an absolute calendar date.** Every number is reported as it "
    "appears in the raw files."
)
STATEMENT_NO_WINNER = (
    "**No winner is picked between the raw data and the dictionary.** Raw data are "
    "authoritative for observed fact; the official dictionary is authoritative for published "
    "semantics."
)
STATEMENT_KEYWORD_AUXILIARY = (
    "**The keyword scan is an auxiliary diagnostic, not a classification rule.** Its two "
    "difference lists are signals to re-read, not orders to change a label."
)
STATEMENT_CROSSTAB_DIAGNOSTIC = (
    "**This cross-tab is a DIAGNOSTIC, NOT mathematical evidence of independence.** "
    "Independence of the two axes rests on the structural and implementation checks."
)
STATEMENT_VALUE_365243 = (
    "The value `365243` keeps the status `[CHƯA XÁC ĐỊNH]`. This report does not call it a "
    "sentinel, encoded missing, special missing value or error, and makes no preprocessing "
    "decision about it."
)
HEADING_SCAN_ONLY = "Caught by the scan, classified outside A/B/C"
HEADING_CLASSIFIED_ONLY = "Classified A/B/C, not caught by the scan"

# Checks the validator runs on the contract, the plan and the report (layer A).
DEFINITION_PATTERNS = (
    r"evidence_level\s*=\s*f\s*\(\s*consistency_status",
    r"consistency_status\s*=\s*f\s*\(\s*evidence_level",
    r"evidence_level\s+(?:is|are)\s+(?:derived|computed|determined|decided)\s+from\s+"
    r"(?:the\s+)?consistency_status",
    r"consistency_status\s+(?:is|are)\s+(?:derived|computed|determined|decided)\s+from\s+"
    r"(?:the\s+)?evidence_level",
)
AXIS_NAMES = ("evidence_level", "consistency_status", "resolution_status", "evidence_basis_code")
FORBIDDEN_AXIS_SOURCES = {
    "evidence_level": ("consistency_status", "evidence_basis_code"),
    "consistency_status": ("evidence_level",),
}
CHECKER_RULE_TABLES = ("FORBIDDEN_AXIS_SOURCES",)
DATE_CALLS = ("to_datetime", "Timedelta", "DateOffset", "Timestamp")
AGGREGATION_METHODS = ("groupby", "agg", "aggregate")
# Every aggregation call in this script, assessed on the six dimensions (contract §18.5).
ALLOWED_AGGREGATIONS = {
    ("bureau_balance_sequences", "groupby"): {
        "grain": "one SK_ID_BUREAU - the parent key of bureau_balance",
        "column_source": "bureau_balance.MONTHS_BALANCE, raw and unmodified",
        "intent": "sequence and gap structure per parent key (contract §10.1 check 8)",
        "purpose": "structural",
        "output_purpose": "integrity_check",
        "column_provenance": "data/raw/bureau_balance.csv; result kept as three counts, no "
                             "per-key output column is produced",
    },
}

# --------------------------------------------------------------------------
# V2 - classification. Every one of the 219 dictionary entries is listed once.
# Keys are (raw file, column); a label was assigned by reading the official
# description against the operational definition (contract §3), never from the
# column name, a prefix, a keyword or a data pattern.
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class Temporal:
    label: str
    reference_phrase: str | None
    unit_phrase: str | None
    reference_event: str | None
    tests: tuple[tuple[str, str], ...]
    conclusion: str
    level: str = "DIRECT"
    level_basis: str = DIRECT_BASIS


NO_SIGN = " The description does not state a sign convention."
NOT_TESTABLE_REASON = ("The description names the reference point but states no unit, no "
                       "direction and no range, so the raw values cannot be tested against it.")

TEMPORAL = {
    (APP, "DAYS_BIRTH"): Temporal(
        LABEL_B, "at the time of application", "in days", "application",
        (("non_negative", "Client's age in days"),),
        "Published as the client's age in days at the time of application." + NO_SIGN),
    (APP, "DAYS_EMPLOYED"): Temporal(
        LABEL_A, "before the application", "How many days", "application",
        (("one_sided", "How many days before the application"),),
        "Published as the number of days before the application at which the person started "
        "the current employment." + NO_SIGN),
    (APP, "DAYS_REGISTRATION"): Temporal(
        LABEL_A, "before the application", "How many days", "application",
        (("one_sided", "How many days before the application"),),
        "Published as the number of days before the application at which the client changed "
        "the registration." + NO_SIGN),
    (APP, "DAYS_ID_PUBLISH"): Temporal(
        LABEL_A, "before the application", "How many days", "application",
        (("one_sided", "How many days before the application"),),
        "Published as the number of days before the application at which the client changed "
        "the identity document used for the loan." + NO_SIGN),
    (APP, "OWN_CAR_AGE"): Temporal(
        LABEL_B, None, None, None, (("non_negative", "Age of client's car"),),
        "Published as the age of the client's car. The description states neither a unit nor "
        "a reference point."),
    (APP, "WEEKDAY_APPR_PROCESS_START"): Temporal(
        LABEL_C, None, "day of the week", None, (("weekday_names", "On which day of the week"),),
        "Published as the day of the week on which the client applied for the loan."),
    (APP, "HOUR_APPR_PROCESS_START"): Temporal(
        LABEL_C, None, "at what hour", None, (("hour_of_day", "at what hour"),),
        "Published as the approximate hour at which the client applied for the loan; the "
        "source marks it as rounded."),
    (APP, "DAYS_LAST_PHONE_CHANGE"): Temporal(
        LABEL_A, "before application", "How many days", "application",
        (("one_sided", "How many days before application"),),
        "Published as the number of days before the application at which the client changed "
        "phone." + NO_SIGN),
    (BUREAU, "DAYS_CREDIT"): Temporal(
        LABEL_A, "before current application", "How many days", "application",
        (("one_sided", "How many days before current application"),),
        "Published as the number of days before the current application at which the client "
        "applied for the Credit Bureau credit." + NO_SIGN),
    (BUREAU, "CREDIT_DAY_OVERDUE"): Temporal(
        LABEL_B, "at the time of application for related loan in our sample",
        "Number of days past due", "application",
        (("non_negative", "Number of days past due"),),
        "Published as the number of days past due on the Credit Bureau credit at the time of "
        "the application."),
    (BUREAU, "DAYS_CREDIT_ENDDATE"): Temporal(
        LABEL_B, "at the time of application in Home Credit", "(in days)", "application",
        (("non_negative", "Remaining duration of CB credit (in days)"),),
        "Published as the remaining duration of the Credit Bureau credit, in days, at the time "
        "of the application in Home Credit."),
    (BUREAU, "DAYS_ENDDATE_FACT"): Temporal(
        LABEL_A, "at the time of application in Home Credit", "Days since", "application",
        (("one_sided", "Days since CB credit ended"),),
        "Published as the days since the Credit Bureau credit ended, at the time of the "
        "application in Home Credit, for closed credits only." + NO_SIGN),
    (BUREAU, "DAYS_CREDIT_UPDATE"): Temporal(
        LABEL_A, "before loan application", "How many days", "application",
        (("one_sided", "How many days before loan application"),),
        "Published as the number of days before the loan application at which the last "
        "information about the Credit Bureau credit came." + NO_SIGN),
    (BB, "MONTHS_BALANCE"): Temporal(
        LABEL_A, "relative to application date", "Month of balance", "application",
        (("max_equals_minus_one", "-1 means the freshest balance date"),),
        "Published as the month of the balance relative to the application date, with -1 as "
        "the freshest balance date."),
    (PREV, "WEEKDAY_APPR_PROCESS_START"): Temporal(
        LABEL_C, None, "day of the week", None, (("weekday_names", "On which day of the week"),),
        "Published as the day of the week on which the client applied for the previous "
        "application."),
    (PREV, "HOUR_APPR_PROCESS_START"): Temporal(
        LABEL_C, None, "at what day hour", None, (("hour_of_day", "at what day hour"),),
        "Published as the approximate hour of the day at which the client applied for the "
        "previous application; the source marks it as rounded."),
    (PREV, "DAYS_DECISION"): Temporal(
        LABEL_A, "Relative to current application", None, "application", (),
        "Published as the time, relative to the current application, of the decision about "
        "the previous application. No unit is stated."),
    (PREV, "CNT_PAYMENT"): Temporal(
        LABEL_B, "at application of the previous application", None, "previous application",
        (("non_negative", "Term of previous credit"),),
        "Published as the term of the previous credit at the previous application. No unit "
        "is stated."),
    (PREV, "DAYS_FIRST_DRAWING"): Temporal(
        LABEL_A, "Relative to application date of current application", None, "application",
        (), "Published as the time, relative to the application date of the current "
        "application, of the first disbursement of the previous application. No unit is "
        "stated."),
    (PREV, "DAYS_FIRST_DUE"): Temporal(
        LABEL_A, "Relative to application date of current application", None, "application",
        (), "Published as the time, relative to the application date of the current "
        "application, at which the first due of the previous application was supposed to be. "
        "No unit is stated."),
    (PREV, "DAYS_LAST_DUE_1ST_VERSION"): Temporal(
        LABEL_A, "Relative to application date of current application", None, "application",
        (), "Published as the time, relative to the application date of the current "
        "application, of the first due of the previous application. No unit is stated. The "
        "wording is close to that of DAYS_FIRST_DUE; the description alone is the basis."),
    (PREV, "DAYS_LAST_DUE"): Temporal(
        LABEL_A, "Relative to application date of current application", None, "application",
        (), "Published as the time, relative to the application date of the current "
        "application, of the last due date of the previous application. No unit is stated."),
    (PREV, "DAYS_TERMINATION"): Temporal(
        LABEL_A, "Relative to application date of current application", None, "application",
        (), "Published as the time, relative to the application date of the current "
        "application, of the expected termination of the previous application. No unit is "
        "stated."),
    (INST, "DAYS_INSTALMENT"): Temporal(
        LABEL_A, "relative to application date of current loan", None, "application", (),
        "Published as the time, relative to the application date of the current loan, at "
        "which the instalment was supposed to be paid. No unit is stated."),
    (INST, "DAYS_ENTRY_PAYMENT"): Temporal(
        LABEL_A, "relative to application date of current loan", None, "application", (),
        "Published as the time, relative to the application date of the current loan, at "
        "which the instalment was actually paid. No unit is stated."),
    (POS, "MONTHS_BALANCE"): Temporal(
        LABEL_A, "relative to application date", "Month of balance", "application",
        (("max_not_above_zero", "0 means the information at application"),),
        "Published as the month of the balance relative to the application date; -1 is the "
        "freshest monthly snapshot and 0 the information at application."),
    (POS, "CNT_INSTALMENT"): Temporal(
        LABEL_B, None, None, None, (("non_negative", "Term of previous credit"),),
        "Published as the term of the previous credit, which can change over time. No unit is "
        "stated."),
    (POS, "SK_DPD"): Temporal(
        LABEL_B, None, "days past due", None, (("non_negative", "DPD (days past due)"),),
        "Published as the days past due during the month of the previous credit."),
    (POS, "SK_DPD_DEF"): Temporal(
        LABEL_B, None, None, None, (("non_negative", "DPD during the month with tolerance"),),
        "Published as the days past due during the month, with tolerance for low loan "
        "amounts."),
    (CARD, "MONTHS_BALANCE"): Temporal(
        LABEL_A, "relative to application date", "Month of balance", "application",
        (("max_equals_minus_one", "-1 means the freshest balance date"),),
        "Published as the month of the balance relative to the application date, with -1 as "
        "the freshest balance date."),
    (CARD, "SK_DPD"): Temporal(
        LABEL_B, None, "Days past due", None, (("non_negative", "DPD (Days past due)"),),
        "Published as the days past due during the month on the previous credit."),
    (CARD, "SK_DPD_DEF"): Temporal(
        LABEL_B, None, "Days past due", None,
        (("non_negative", "DPD (Days past due) during the month with tolerance"),),
        "Published as the days past due during the month, with tolerance for low loan "
        "amounts."),
}

TEMPORAL_RELATED_BASIS = {
    (APP, "AMT_REQ_CREDIT_BUREAU_HOUR"): ("one hour before application", "window"),
    (APP, "AMT_REQ_CREDIT_BUREAU_DAY"): ("one day before application", "window"),
    (APP, "AMT_REQ_CREDIT_BUREAU_WEEK"): ("one week before application", "window"),
    (APP, "AMT_REQ_CREDIT_BUREAU_MON"): ("one month before application", "window"),
    (APP, "AMT_REQ_CREDIT_BUREAU_QRT"): ("3 month before application", "window"),
    (APP, "AMT_REQ_CREDIT_BUREAU_YEAR"): (
        "one day year (excluding last 3 months before application)", "window"),
    (BB, "STATUS"): ("Status of Credit Bureau loan during the month", "status"),
    (PREV, "FLAG_LAST_APPL_PER_CONTRACT"): (
        "Flag if it was last application for the previous contract", "ordering"),
    (PREV, "NFLAG_LAST_APPL_IN_DAY"): (
        "Flag if the application was the last application per day of the client", "ordering"),
    (INST, "NUM_INSTALMENT_VERSION"): ("Version of installment calendar", "calendar_version"),
    (INST, "NUM_INSTALMENT_NUMBER"): ("On which installment we observe payment", "ordinal"),
    (POS, "CNT_INSTALMENT_FUTURE"): ("Installments left to pay on the previous credit",
                                     "instalment_count"),
    (CARD, "CNT_INSTALMENT_MATURE_CUM"): ("Number of paid installments on the previous credit",
                                          "instalment_count"),
}
TEMPORAL_RELATED_REASONS = {
    "window": ("The value counts Credit Bureau enquiries inside a window that the description "
               "defines relative to the application. The window is temporal; the value is a "
               "count, not a position in time, a span of time or a calendar component."),
    "status": ("The value is a monthly status code, some of whose codes are days-past-due "
               "buckets. It relates to time through the month and the buckets, but it is a "
               "category, not a time value."),
    "ordering": ("The value flags the last item of a sequence of applications. It relates to "
                 "ordering, not to a position in time, a span of time or a calendar component."),
    "calendar_version": ("The value indexes a version of the instalment calendar. It does not "
                         "directly represent a position in time, a span of time or a calendar "
                         "component."),
    "ordinal": ("The value is the ordinal position of an instalment in its sequence, not a "
                "position in time."),
    "instalment_count": ("The value counts instalments. The description states no time unit, "
                         "so the value does not directly represent a span of time."),
}
FOUR_REQUIRED = (
    (INST, "NUM_INSTALMENT_NUMBER"), (INST, "NUM_INSTALMENT_VERSION"),
    (POS, "CNT_INSTALMENT_FUTURE"), (CARD, "CNT_INSTALMENT_MATURE_CUM"),
)


def _cols(table: str, *names: str) -> tuple[tuple[str, str], ...]:
    return tuple((table, n) for n in names)


BUILDING = tuple(f"{b}_{s}" for s in ("AVG", "MODE", "MEDI") for b in (
    "APARTMENTS", "BASEMENTAREA", "YEARS_BEGINEXPLUATATION", "YEARS_BUILD", "COMMONAREA",
    "ELEVATORS", "ENTRANCES", "FLOORSMAX", "FLOORSMIN", "LANDAREA", "LIVINGAPARTMENTS",
    "LIVINGAREA", "NONLIVINGAPARTMENTS", "NONLIVINGAREA")) + (
    "FONDKAPREMONT_MODE", "HOUSETYPE_MODE", "TOTALAREA_MODE", "WALLSMATERIAL_MODE",
    "EMERGENCYSTATE_MODE")

NOT_TEMPORAL_GROUPS = {
    "identifier": (
        "The value is an identifier. It carries no time information.",
        _cols(APP, "SK_ID_CURR") + _cols(BUREAU, "SK_ID_CURR", "SK_ID_BUREAU")
        + _cols(BB, "SK_ID_BUREAU") + _cols(PREV, "SK_ID_PREV", "SK_ID_CURR")
        + _cols(INST, "SK_ID_PREV", "SK_ID_CURR") + _cols(POS, "SK_ID_PREV", "SK_ID_CURR")
        + _cols(CARD, "SK_ID_PREV", "SK_ID_CURR")),
    "outcome_or_default_count": (
        "The value is a class label or a count of observed defaults. Time words in the "
        "description define the default event (days past due); the value itself is not a "
        "position in time, a span of time or a calendar component.",
        _cols(APP, "TARGET", "OBS_30_CNT_SOCIAL_CIRCLE", "DEF_30_CNT_SOCIAL_CIRCLE",
              "OBS_60_CNT_SOCIAL_CIRCLE", "DEF_60_CNT_SOCIAL_CIRCLE")),
    "categorical": (
        "The value is a category describing the client, the loan or the process.",
        _cols(APP, "NAME_CONTRACT_TYPE", "CODE_GENDER", "NAME_TYPE_SUITE", "NAME_INCOME_TYPE",
              "NAME_EDUCATION_TYPE", "NAME_FAMILY_STATUS", "NAME_HOUSING_TYPE",
              "OCCUPATION_TYPE", "ORGANIZATION_TYPE")
        + _cols(BUREAU, "CREDIT_ACTIVE", "CREDIT_CURRENCY", "CREDIT_TYPE")
        + _cols(PREV, "NAME_CONTRACT_TYPE", "NAME_CASH_LOAN_PURPOSE", "NAME_CONTRACT_STATUS",
                "NAME_PAYMENT_TYPE", "CODE_REJECT_REASON", "NAME_TYPE_SUITE",
                "NAME_CLIENT_TYPE", "NAME_GOODS_CATEGORY", "NAME_PORTFOLIO",
                "NAME_PRODUCT_TYPE", "CHANNEL_TYPE", "SELLERPLACE_AREA",
                "NAME_SELLER_INDUSTRY", "NAME_YIELD_GROUP", "PRODUCT_COMBINATION")
        + _cols(POS, "NAME_CONTRACT_STATUS") + _cols(CARD, "NAME_CONTRACT_STATUS")),
    "flag": (
        "The value is a binary indicator.",
        _cols(APP, "FLAG_OWN_CAR", "FLAG_OWN_REALTY", "FLAG_MOBIL", "FLAG_EMP_PHONE",
              "FLAG_WORK_PHONE", "FLAG_CONT_MOBILE", "FLAG_PHONE", "FLAG_EMAIL",
              "REG_REGION_NOT_LIVE_REGION", "REG_REGION_NOT_WORK_REGION",
              "LIVE_REGION_NOT_WORK_REGION", "REG_CITY_NOT_LIVE_CITY", "REG_CITY_NOT_WORK_CITY",
              "LIVE_CITY_NOT_WORK_CITY", *(f"FLAG_DOCUMENT_{i}" for i in range(2, 22)))
        + _cols(PREV, "NFLAG_INSURED_ON_APPROVAL")),
    "amount": (
        "The value is a monetary amount. Where the description says 'during the month', the "
        "month is the period of the amount, not the value.",
        _cols(APP, "AMT_INCOME_TOTAL", "AMT_CREDIT", "AMT_ANNUITY", "AMT_GOODS_PRICE")
        + _cols(BUREAU, "AMT_CREDIT_MAX_OVERDUE", "AMT_CREDIT_SUM", "AMT_CREDIT_SUM_DEBT",
                "AMT_CREDIT_SUM_LIMIT", "AMT_CREDIT_SUM_OVERDUE", "AMT_ANNUITY")
        + _cols(PREV, "AMT_ANNUITY", "AMT_APPLICATION", "AMT_CREDIT", "AMT_DOWN_PAYMENT",
                "AMT_GOODS_PRICE")
        + _cols(INST, "AMT_INSTALMENT", "AMT_PAYMENT")
        + _cols(CARD, "AMT_BALANCE", "AMT_CREDIT_LIMIT_ACTUAL", "AMT_DRAWINGS_ATM_CURRENT",
                "AMT_DRAWINGS_CURRENT", "AMT_DRAWINGS_OTHER_CURRENT", "AMT_DRAWINGS_POS_CURRENT",
                "AMT_INST_MIN_REGULARITY", "AMT_PAYMENT_CURRENT", "AMT_PAYMENT_TOTAL_CURRENT",
                "AMT_RECEIVABLE_PRINCIPAL", "AMT_RECIVABLE", "AMT_TOTAL_RECEIVABLE")),
    "count_or_quantity": (
        "The value is a count of people, events or items. Where the description says 'during "
        "this month', the month is the period of the count, not the value.",
        _cols(APP, "CNT_CHILDREN", "CNT_FAM_MEMBERS") + _cols(BUREAU, "CNT_CREDIT_PROLONG")
        + _cols(CARD, "CNT_DRAWINGS_ATM_CURRENT", "CNT_DRAWINGS_CURRENT",
                "CNT_DRAWINGS_OTHER_CURRENT", "CNT_DRAWINGS_POS_CURRENT")),
    "score_rate_rating": (
        "The value is a normalized score, rate or rating.",
        _cols(APP, "REGION_POPULATION_RELATIVE", "REGION_RATING_CLIENT",
              "REGION_RATING_CLIENT_W_CITY", "EXT_SOURCE_1", "EXT_SOURCE_2", "EXT_SOURCE_3")
        + _cols(PREV, "RATE_DOWN_PAYMENT", "RATE_INTEREST_PRIMARY", "RATE_INTEREST_PRIVILEGED")),
    "normalized_building": (
        "These 47 columns share one description: normalized information about the building "
        "where the client lives. It lists 'age of building' among its items but does not map "
        "that item to individual columns, and the source marks the values as normalized. "
        "Linking a specific column to building age would require the column name or a name "
        "part such as `_AVG`, `_MODE`, `_MEDI` or `YEARS_BUILD`, which the operational "
        "definition does not accept as semantic evidence. The label means only that STEP 1.6 "
        "lacks sufficient permitted evidence to classify these columns as primary temporal "
        "variables; it makes no claim that they have no business relationship to time.",
        _cols(APP, *BUILDING)),
    "dictionary_only": (
        "Described in the dictionary but absent from the raw file (known phantom column since "
        "STEP 1.1). There are no observed values, and the description is a flag.",
        _cols(PREV, *DICTIONARY_PHANTOM_COLUMNS)),
}

# --------------------------------------------------------------------------
# Formatting - English number style, rendering only
# --------------------------------------------------------------------------


def fmt_int(n) -> str:
    return "—" if n is None else f"{int(n):,}"


def fmt_num(x) -> str:
    if x is None:
        return "—"
    return f"{int(x):,}" if float(x).is_integer() else f"{float(x):,.2f}"


def fmt_pct(x) -> str:
    if x is None:
        return "—"
    if 0 < float(x) < 0.0001:
        return "<0.01%"
    return f"{float(x) * 100:.2f}%"


def columns_label(n: int) -> str:
    return f"{fmt_int(n)} column" + ("" if n == 1 else "s")


def compare_word(a, b) -> str:
    return "below" if a < b else ("above" if a > b else "equal to")


def cell(v) -> str:
    return kc.esc(v)


def output_paths(out_dir: Path | None) -> dict[str, Path]:
    docs = DOCS_DIR if out_dir is None else out_dir / "docs"
    ev_dir = docs / "evidence" / DOC_NAME
    return {"report": docs / f"{DOC_NAME}.md", "evidence": ev_dir / "evidence.json",
            "figures": ev_dir / "figures"}


def rel(p: Path) -> str:
    return p.resolve().relative_to(PROJECT_ROOT).as_posix()


def peak_rss_mb() -> float:
    """Printed to stdout only; machine-dependent, so never written to evidence."""
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1048576


# --------------------------------------------------------------------------
# Dictionary (V1) and raw sources
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class Entry:
    table: str
    column: str
    description: str
    special: str
    schema_status: str
    source: str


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
            cells = re.sub(r"\\\|", "\x00", line).strip().strip("|").split("|")
            cells = [c.strip().replace("\x00", "|") for c in cells]
            table, column, description, source, status, notes = cells
            special = re.search(r"Special: ([^;]+)", notes)
            entries.append(Entry(table.strip("`"), column.strip("`"), description,
                                 special.group(1).strip() if special else "", status,
                                 source.replace("`", "")))
    return entries


def raw_sources() -> dict:
    out = {}
    for name in sorted(RAW_FILE_SPECS):
        spec = RAW_FILE_SPECS[name]
        header = read_header(DATA_RAW / name, spec.encoding)
        out[name] = {
            "rows": count_data_rows(DATA_RAW / name),
            "columns": len(header),
            "header": header,
            "key_columns_present": all(k in header for k in spec.key_columns),
            "sha256": sha256_of(DATA_RAW / name),
        }
    return out


# --------------------------------------------------------------------------
# Reuse of committed evidence
# --------------------------------------------------------------------------


def lookup(obj, key: str):
    for part in key.split("."):
        obj = obj[part]
    return obj


class Reuse:
    def __init__(self) -> None:
        self.docs = {k: json.loads((PROJECT_ROOT / p).read_text(encoding="utf-8"))
                     for k, (p, _) in REUSE_FILES.items()}
        self.sha = {k: sha256_of(PROJECT_ROOT / p) for k, (p, _) in REUSE_FILES.items()}

    def at(self, source: str, key: str, quantity: str) -> dict:
        path, commit = REUSE_FILES[source]
        value = lookup(self.docs[source], key)
        return {"quantity": quantity, "value": value, "label": "REUSED",
                "evidence_file": path, "commit": commit, "json_key": key}

    def column(self, table: str, key_suffix: str, quantity: str) -> dict:
        source, prefix = REUSE_PREFIX[table]
        return self.at(source, prefix + key_suffix, quantity)

    def sources(self) -> list[dict]:
        return [{"id": k, "evidence_file": p, "commit": c, "sha256": self.sha[k]}
                for k, (p, c) in sorted(REUSE_FILES.items())]


def new(quantity: str, value) -> dict:
    return {"quantity": quantity, "value": value, "label": "NEW"}


# --------------------------------------------------------------------------
# NEW measurements from the raw files
# --------------------------------------------------------------------------


def equals_investigated(s: pd.Series) -> pd.Series:
    if pd.api.types.is_numeric_dtype(s):
        return s.eq(INVESTIGATED_VALUE)
    return s.eq(INVESTIGATED_VALUE) | s.eq(str(INVESTIGATED_VALUE))


def scan_table(table: str, positive_cols: tuple[str, ...]) -> dict:
    """One chunked pass over a raw table: value 365243 per column and per row,
    positive-value counts, and MONTHS_BALANCE coverage by month value."""
    hits: dict[str, int] = {}
    positive = {c: 0 for c in positive_cols}
    combos: dict[tuple[str, ...], int] = {}
    months: dict[int, int] = {}
    rows = 0
    columns: list[str] = []
    with pd.read_csv(DATA_RAW / table, chunksize=CHUNK_ROWS, low_memory=False) as reader:
        for chunk in reader:
            rows += len(chunk)
            columns = list(chunk.columns)
            mask = pd.DataFrame({c: equals_investigated(chunk[c]) for c in columns})
            for c in columns:
                hits[c] = hits.get(c, 0) + int(mask[c].sum())
            hit_cols = [c for c in columns if bool(mask[c].any())]
            if hit_cols:
                sub = mask.loc[mask[hit_cols].any(axis=1), hit_cols]
                for key, n in sub.value_counts().items():
                    flags = key if isinstance(key, tuple) else (key,)
                    combo = tuple(c for c, f in zip(hit_cols, flags) if f)
                    combos[combo] = combos.get(combo, 0) + int(n)
            for c in positive_cols:
                positive[c] += int((chunk[c] > 0).sum())
            if "MONTHS_BALANCE" in chunk.columns:
                for v, n in chunk["MONTHS_BALANCE"].value_counts().items():
                    months[int(v)] = months.get(int(v), 0) + int(n)
    return {"rows": rows, "columns": columns, "hits": hits, "positive": positive,
            "combos": combos, "months": months}


def bureau_balance_sequences() -> dict:
    """Structural check 8 for bureau_balance, same definition as STEP 1.5 used for
    POS and CARD: months per key versus the width of the key's month range."""
    bb = pd.read_csv(DATA_RAW / BB, usecols=["SK_ID_BUREAU", "MONTHS_BALANCE"])
    g = bb.groupby("SK_ID_BUREAU", sort=True)["MONTHS_BALANCE"]
    size = g.size()
    distinct = g.nunique()
    width = g.max().astype("int64") - g.min().astype("int64") + 1
    return {
        "keys": int(len(size)),
        "keys_with_repeated_month": int((size != distinct).sum()),
        "keys_with_gap": int((distinct != width).sum()),
        "share_with_gap": float((distinct != width).mean()),
        "purpose": "structural",
        "output_purpose": "integrity_check",
    }


# --------------------------------------------------------------------------
# V2 - build the classification of the 219 entries
# --------------------------------------------------------------------------


def classification_map() -> dict[tuple[str, str], tuple[str, str, str]]:
    """(table, column) -> (label, basis, group or quote). HARD STOP on overlap."""
    out: dict[tuple[str, str], tuple[str, str, str]] = {}

    def put(key, value):
        if key in out:
            raise SystemExit(f"HARD STOP - {key} classified twice")
        out[key] = value

    for key, spec in TEMPORAL.items():
        put(key, (spec.label, spec.level_basis, ""))
    for key, (quote, reason) in TEMPORAL_RELATED_BASIS.items():
        put(key, (TEMPORAL_RELATED, TEMPORAL_RELATED_REASONS[reason], quote))
    for group, (basis, keys) in NOT_TEMPORAL_GROUPS.items():
        for key in keys:
            put(key, (NOT_TEMPORAL, basis, group))
    return out


# --------------------------------------------------------------------------
# V3 - consistency tests. Each test comes from a statement the description
# publishes; the status follows from observed data only (contract §6).
# --------------------------------------------------------------------------


def match_rate(mismatch: int, n: int) -> float:
    return (n - mismatch) / n


def graded(mismatch: int, n: int) -> str:
    """Row-level statement over the n applicable (non-missing) observations. "Most
    observations match" means a match rate strictly above MOST_THRESHOLD."""
    if mismatch == 0:
        return CONSISTENT
    return PARTIAL if match_rate(mismatch, n) > MOST_THRESHOLD else CONFLICT


def run_test(kind: str, statement: str, stats: dict) -> dict:
    v = {k: stats[k]["value"] for k in stats}
    n = v.get("count")
    if kind == "non_negative":
        mismatch = int(v["negative_count"])
        return {"kind": kind, "statement": statement, "expected": "no negative value",
                "scope": "row", "mismatch_rows": mismatch, "match_rate": match_rate(mismatch, n),
                "status": graded(mismatch, n)}
    if kind == "one_sided":
        pos, neg = int(v["positive_count"]), int(v["negative_count"])
        mismatch = min(pos, neg)
        side = "positive" if pos < neg else "negative"
        return {"kind": kind, "statement": statement,
                "expected": "all values on one side of zero (sign convention not published)",
                "scope": "row", "mismatch_rows": mismatch, "mismatch_side": side,
                "match_rate": match_rate(mismatch, n), "status": graded(mismatch, n)}
    if kind == "max_equals_minus_one":
        ok = v["max"] == -1
        return {"kind": kind, "statement": statement,
                "expected": "the freshest observed value is -1 (column maximum = -1)",
                "scope": "column", "mismatch_rows": int(v.get("rows_above_minus_one", 0)),
                "status": CONSISTENT if ok else CONFLICT}
    if kind == "max_not_above_zero":
        ok = v["max"] <= 0
        return {"kind": kind, "statement": statement,
                "expected": "no value above 0 (0 is the information at application)",
                "scope": "column", "mismatch_rows": 0 if ok else None,
                "status": CONSISTENT if ok else CONFLICT}
    if kind == "weekday_names":
        outside = sum(r["rows"] for r in v["categories"] if r["category"] not in WEEKDAY_NAMES)
        return {"kind": kind, "statement": statement,
                "expected": "every value is one of the seven day-of-week names",
                "scope": "row", "mismatch_rows": outside, "match_rate": match_rate(outside, n),
                "status": graded(outside, n)}
    if kind == "hour_of_day":
        ok = v["min"] >= 0 and v["max"] <= 23 and str(v["dtype"]).startswith("int")
        return {"kind": kind, "statement": statement,
                "expected": "integer values from 0 to 23",
                "scope": "column", "mismatch_rows": 0 if ok else None,
                "status": CONSISTENT if ok else CONFLICT}
    raise SystemExit(f"HARD STOP - unknown test kind {kind}")


def combine(results: list[dict]) -> str:
    if not results:
        return NOT_TESTABLE
    order = (CONSISTENT, PARTIAL, CONFLICT)
    return max((r["status"] for r in results), key=order.index)


def temporal_stats(reuse: Reuse, table: str, column: str, scans: dict) -> dict:
    if column == "WEEKDAY_APPR_PROCESS_START":
        source, prefix = REUSE_PREFIX[table]
        block = lookup(reuse.docs[source], prefix + f"E.{column}")
        key = "tan_so_day_du" if "tan_so_day_du" in block else "tan_so"
        if key == "tan_so" and not block.get("day_du"):
            raise SystemExit(f"HARD STOP - {table}.{column}: committed category list incomplete")
        cats = reuse.column(table, f"E.{column}.{key}", "categories")
        cats["value"] = [{"category": r["hang_muc"], "rows": r["so"]} for r in cats["value"]]
        return {
            "count": reuse.column(table, f"E.{column}.tong_tan_so_tat_ca", "non_missing_rows"),
            "missing": reuse.column(table, f"C.so_missing.{column}", "missing_rows"),
            "distinct": reuse.column(table, f"A.nunique_bo_nan.{column}", "distinct_values"),
            "categories": cats,
        }
    stats = {
        "count": reuse.column(table, f"D.{column}.count", "non_missing_rows"),
        "missing": reuse.column(table, f"C.so_missing.{column}", "missing_rows"),
        "distinct": reuse.column(table, f"A.nunique_bo_nan.{column}", "distinct_values"),
        "min": reuse.column(table, f"D.{column}.min", "min"),
        "max": reuse.column(table, f"D.{column}.max", "max"),
        "negative_count": reuse.column(table, f"D.{column}.so_am", "negative_rows"),
        "zero_count": reuse.column(table, f"D.{column}.so_bang_0", "zero_rows"),
        "positive_count": new("positive_rows", scans[table]["positive"][column]),
        "dtype": reuse.column(table, f"A.dtype.{column}", "dtype"),
    }
    total = (stats["negative_count"]["value"] + stats["zero_count"]["value"]
             + stats["positive_count"]["value"])
    if total != stats["count"]["value"]:
        raise SystemExit(f"HARD STOP - {table}.{column}: REUSED negative + zero + NEW positive "
                         f"= {total} != REUSED count {stats['count']['value']}")
    if column == "MONTHS_BALANCE":
        months = scans[table]["months"]
        stats["rows_above_minus_one"] = new(
            "rows_above_minus_one", int(sum(n for m, n in months.items() if m > -1)))
    return stats


# --------------------------------------------------------------------------
# Inventory rows
# --------------------------------------------------------------------------


def inventory_rows(entries: list[Entry], reuse: Reuse, scans: dict) -> list[dict]:
    labels = classification_map()
    keys = [(e.table, e.column) for e in entries]
    missing = [k for k in keys if k not in labels]
    extra = [k for k in labels if k not in set(keys)]
    if missing or extra:
        raise SystemExit(f"HARD STOP - classification coverage: missing {missing}, extra {extra}")
    rows = []
    for e in entries:
        key = (e.table, e.column)
        label, basis, tag = labels[key]
        spec = TEMPORAL.get(key)
        row = {
            "table": e.table, "column": e.column, "classification": label,
            "dictionary_quote": e.description, "dictionary_source": e.source,
            "special": e.special, "schema_status": e.schema_status,
            "external_source": "", "classification_basis": basis,
            "evidence_level": spec.level if spec else "",
            "raw_evidence": [], "semantic_conclusion": "", "unresolved_note": "",
            "consistency_status": "",
        }
        if label == TEMPORAL_RELATED:
            row["basis_quote"] = tag
        if label == NOT_TEMPORAL:
            row["not_temporal_group"] = tag
        if spec:
            stats = temporal_stats(reuse, e.table, e.column, scans)
            results = [run_test(kind, stmt, stats) for kind, stmt in spec.tests]
            status = combine(results)
            row.update({
                "reference_phrase": spec.reference_phrase or "",
                "unit_phrase": spec.unit_phrase or "",
                "reference_event": spec.reference_event or "",
                "reference_point_defined_as_instant": False,
                "semantic_conclusion": spec.conclusion,
                "raw_evidence": [stats[k] for k in sorted(stats)],
                "consistency_tests": results,
                "consistency_status": status,
                "unresolved_note": unresolved_note(status, results),
            })
        rows.append(row)
    return rows


def unresolved_note(status: str, results: list[dict]) -> str:
    if status == NOT_TESTABLE:
        return NOT_TESTABLE_REASON
    if status == CONSISTENT:
        return ""
    worst = [r for r in results if r["status"] == status][0]
    rows = worst.get("mismatch_rows")
    what = (f"{fmt_int(rows)} rows do not match" if rows is not None
            else "the column does not match")
    return (f"The statement \"{worst['statement']}\" is contradicted: {what} "
            f"(expected: {worst['expected']}). The discrepancy is recorded in the registry; "
            "the evidence level is not lowered and no side is chosen as correct.")


# --------------------------------------------------------------------------
# Keyword scan (auxiliary), cross-tab (diagnostic)
# --------------------------------------------------------------------------


def keyword_scan(rows: list[dict]) -> dict:
    matches = []
    for r in rows:
        tokens = [t for t in TIME_TOKENS if t in r["dictionary_quote"].lower()]
        if tokens:
            matches.append({"table": r["table"], "column": r["column"], "tokens": tokens})
    caught = {(m["table"], m["column"]) for m in matches}
    main = {(r["table"], r["column"]) for r in rows if r["classification"] in MAIN_LABELS}
    order = [(r["table"], r["column"]) for r in rows]
    label = {(r["table"], r["column"]): r["classification"] for r in rows}
    return {
        "role": "primary, contract-compliant auxiliary diagnostic",
        "rule": ("case-insensitive substring match of the 20 contract tokens in the official "
                 "description"),
        "tokens": list(TIME_TOKENS),
        "matched": len(matches),
        "total": len(rows),
        "historical_comparison": historical_scan(rows),
        "matches": matches,
        "scan_only": [{"table": t, "column": c, "classification": label[(t, c)]}
                      for t, c in order if (t, c) in caught and (t, c) not in main],
        "classified_only": [{"table": t, "column": c, "classification": label[(t, c)]}
                            for t, c in order if (t, c) in main and (t, c) not in caught],
    }


def historical_scan(rows: list[dict]) -> dict:
    """The read-only survey that preceded the contract, recomputed for provenance only."""
    reproduced = sum(1 for r in rows if any(re.search(rf"\b{t}\b", r["dictionary_quote"].lower())
                                            for t in HISTORICAL_TOKENS))
    return {
        "role": "historical provenance comparison only; it affects no label and no difference list",
        "date": HISTORICAL_SCAN_DATE,
        "tokens": list(HISTORICAL_TOKENS),
        "added_tokens": [t for t in HISTORICAL_TOKENS if t not in TIME_TOKENS],
        "rule": "case-insensitive whole-word match (word boundary) in the official description",
        "reported": HISTORICAL_SCAN_REPORTED,
        "reproduced": reproduced,
    }


def cross_tab(rows: list[dict]) -> dict:
    main = [r for r in rows if r["classification"] in MAIN_LABELS]
    table = {lv: {st: 0 for st in CONSISTENCY_STATUSES} for lv in EVIDENCE_LEVELS}
    for r in main:
        table[r["evidence_level"]][r["consistency_status"]] += 1
    levels = sorted({r["evidence_level"] for r in main}, key=EVIDENCE_LEVELS.index)
    statuses = sorted({r["consistency_status"] for r in main}, key=CONSISTENCY_STATUSES.index)
    uniform = len(levels) < 2 or len(statuses) < 2
    return {
        "rows": "evidence levels", "columns": "consistency statuses", "counts": table,
        "observed_levels": levels, "observed_statuses": statuses,
        "applicable": not uniform,
        "not_applicable_reason": (
            f"Only {len(levels)} evidence level and {len(statuses)} consistency statuses occur; "
            "with a single row or column the table cannot show how the two axes vary together."
            if uniform else ""),
    }


# --------------------------------------------------------------------------
# MONTHS_BALANCE case study - 9 checks x 3 tables
# --------------------------------------------------------------------------


def months_balance_study(reuse: Reuse, scans: dict, bb_seq: dict, rows: list[dict]) -> dict:
    inv = {(r["table"], r["column"]): r for r in rows}
    out = {}
    for table in MONTH_TABLES:
        months = scans[table]["months"]
        lo = reuse.column(table, "D.MONTHS_BALANCE.min", "min")
        hi = reuse.column(table, "D.MONTHS_BALANCE.max", "max")
        zero = reuse.column(table, "D.MONTHS_BALANCE.so_bang_0", "rows_at_0")
        if table == BB:
            distinct = reuse.column(table, "A.nunique_bo_nan.MONTHS_BALANCE", "distinct_values")
            contiguous = new("contiguous_range", sorted(months) == list(
                range(int(lo["value"]), int(hi["value"]) + 1)))
            seq = [new("keys", bb_seq["keys"]),
                   new("keys_with_repeated_month", bb_seq["keys_with_repeated_month"]),
                   new("keys_with_gap", bb_seq["keys_with_gap"])]
            seq_text = "SK_ID_BUREAU"
        else:
            stem = table.removesuffix(".csv")
            distinct = reuse.at("04", f"mien_thang.{stem}.so_gia_tri_phan_biet", "distinct_values")
            contiguous = reuse.at("04", f"mien_thang.{stem}.lien_tuc", "contiguous_range")
            seq = [reuse.at("04", f"chan_doan_lien_tuc.{stem}.so_SK_ID_PREV", "keys"),
                   reuse.at("04", f"chan_doan_lien_tuc.{stem}.so_co_thang_trung",
                            "keys_with_repeated_month"),
                   reuse.at("04", f"chan_doan_lien_tuc.{stem}.so_co_lo_hong", "keys_with_gap")]
            seq_text = "SK_ID_PREV"
        if zero["value"] != months.get(0, 0):
            raise SystemExit(f"HARD STOP - {table}: NEW coverage at 0 != REUSED zero count")
        row = inv[(table, "MONTHS_BALANCE")]
        out[table] = {
            "1_observed_value_range": {"numbers": [lo, hi]},
            "2_min_and_max": {"numbers": [lo, hi]},
            "3_distinct_values": {"numbers": [distinct]},
            "4_continuity": {"numbers": [contiguous]},
            "5_boundary_frequencies": {"numbers": [
                new("rows_at_min", months.get(int(lo["value"]), 0)),
                new("rows_at_max", months.get(int(hi["value"]), 0))]},
            "6_rows_at_0_and_minus_1": {"numbers": [zero, new("rows_at_minus_1",
                                                               months.get(-1, 0))]},
            "7_coverage_by_month": {"numbers": [new("month_values_with_rows", len(months))],
                                    "coverage": [[m, months[m]] for m in sorted(months)]},
            "8_sequence_structure": {"numbers": seq, "parent_key": seq_text,
                                     "purpose": "structural",
                                     "output_purpose": "integrity_check"},
            "9_description_comparison": {"quote": row["dictionary_quote"],
                                         "consistency_status": row["consistency_status"],
                                         "numbers": []},
        }
    return out


# --------------------------------------------------------------------------
# 365243 - six operations, every table and every column
# --------------------------------------------------------------------------


def value_365243(reuse: Reuse, scans: dict, entries: list[Entry], rows: list[dict]) -> dict:
    desc = {(e.table, e.column): e.description for e in entries}
    kind = {(r["table"], r["column"]): r.get("not_temporal_group") or r["classification"]
            for r in rows}
    freq, share, where, boundary, structure, compare = [], [], [], [], [], []
    for table in DATA_TABLES:
        s = scans[table]
        with_value = sum(s["combos"].values())
        share.append({"table": table, "rows_with_value": new("rows_with_value", with_value),
                      "table_rows": new("table_rows", s["rows"]),
                      "share": with_value / s["rows"]})
        for col in s["columns"]:
            n = s["hits"][col]
            if n == 0:
                continue
            freq.append({"table": table, "column": col, "classification": kind[(table, col)],
                         "count": new("rows_equal_365243", n)})
            where.append(f"{table}.{col}")
            source, prefix = REUSE_PREFIX[table]
            col_max = reuse.column(table, f"D.{col}.max", "column_max")
            col_min = reuse.column(table, f"D.{col}.min", "column_min")
            boundary.append({"table": table, "column": col, "column_max": col_max,
                             "column_min": col_min,
                             "is_max": col_max["value"] == INVESTIGATED_VALUE,
                             "is_min": col_min["value"] == INVESTIGATED_VALUE})
            compare.append({"table": table, "column": col, "quote": desc[(table, col)],
                            "mentions_value": str(INVESTIGATED_VALUE) in desc[(table, col)]})
        if s["combos"]:
            profile = sorted(({"columns": list(k), "rows": new("rows", v)}
                              for k, v in s["combos"].items()),
                             key=lambda p: (-p["rows"]["value"], p["columns"]))
            structure.append({"table": table, "profile": profile})
    return {
        "status": UNDETERMINED,
        "scan_scope": {t: scans[t]["columns"] for t in DATA_TABLES},
        "scanned_columns": sum(len(scans[t]["columns"]) for t in DATA_TABLES),
        "op1_frequency": freq,
        "op1_total": new("rows_equal_365243_all_tables", sum(f["count"]["value"] for f in freq)),
        "op2_share": share,
        "op3_locations": where,
        "op4_boundary": boundary,
        "op5_structure": structure,
        "op6_descriptions": compare,
        "descriptions_mentioning_value": sum(str(INVESTIGATED_VALUE) in e.description
                                             for e in entries),
    }


# --------------------------------------------------------------------------
# Discrepancy registry and the D6 procedure
# --------------------------------------------------------------------------


def num(row: dict, quantity: str):
    for x in row["raw_evidence"]:
        if x["quantity"] == quantity:
            return x["value"]
    raise KeyError(quantity)


def d6_procedure(rows: list[dict]) -> dict:
    scope = [r for r in rows if r["table"] == APP and r["classification"] in MAIN_LABELS
             and r["column"].startswith("DAYS_")]
    refs = [{"column": r["column"], "reference_phrase": r["reference_phrase"],
             "reference_event": r["reference_event"], "special": r["special"],
             "defined_as_instant": r["reference_point_defined_as_instant"]} for r in scope]
    events = sorted({x["reference_event"] for x in refs})
    same_event = len(events) == 1
    instant_defined = all(x["defined_as_instant"] for x in refs)
    sufficient = same_event and instant_defined
    if sufficient:
        d6_consistency, d6_resolution, step = CONSISTENT, "RESOLVED", 3
    else:
        d6_consistency, d6_resolution, step = NOT_TESTABLE, "UNRESOLVED", 2
    return {
        "scope": "application_train columns classified A/B/C whose name starts with DAYS_ "
                 "(the scope in which D6 is stated)",
        "step_1_references": refs,
        "named_events": events,
        "same_named_event": same_event,
        "instant_defined_by_source": instant_defined,
        "source_sufficient": sufficient,
        "applied_step": step,
        "consistency_status": d6_consistency,
        "resolution_status": d6_resolution,
    }


def registry(rows: list[dict], scans: dict, d6: dict) -> list[dict]:
    inv = {(r["table"], r["column"]): r for r in rows}

    def st(key):
        return inv[key]["consistency_status"]

    def quote(key, text=None):
        q = text or inv[key]["dictionary_quote"]
        return {"table": key[0], "column": key[1], "quote": q}

    bb, pos, card = inv[(BB, "MONTHS_BALANCE")], inv[(POS, "MONTHS_BALANCE")], inv[(CARD, "MONTHS_BALANCE")]
    upd, end = inv[(BUREAU, "DAYS_CREDIT_UPDATE")], inv[(BUREAU, "DAYS_CREDIT_ENDDATE")]
    ins, pay = inv[(INST, "DAYS_INSTALMENT")], inv[(INST, "DAYS_ENTRY_PAYMENT")]
    birth, emp = inv[(APP, "DAYS_BIRTH")], inv[(APP, "DAYS_EMPLOYED")]
    bureau_main = [r for r in rows if r["table"] == BUREAU and r["classification"] in MAIN_LABELS]

    def test_text(row: dict) -> str:
        t = row["consistency_tests"][0]
        side = f" on the {t['mismatch_side']} side of zero" if "mismatch_side" in t else ""
        return (f"Test of the published statement \"{t['statement']}\" (expected: "
                f"{t['expected']}): {fmt_int(t['mismatch_rows'])} rows{side} do not match "
                f"-> {t['status']}.")
    emp_hits = scans[APP]["hits"]["DAYS_EMPLOYED"]
    unresolved = "UNRESOLVED"
    entries = [
        {"code": "D1", "title": "MONTHS_BALANCE value 0 across the three tables",
         "columns": [[BB, "MONTHS_BALANCE"]],
         "related_columns": [[POS, "MONTHS_BALANCE"], [CARD, "MONTHS_BALANCE"]],
         "observed_fact": (
             f"bureau_balance: {fmt_num(num(bb, 'min'))} … {fmt_num(num(bb, 'max'))}, "
             f"{fmt_int(num(bb, 'distinct_values'))} distinct values, "
             f"{fmt_int(num(bb, 'zero_rows'))} rows at 0. POS_CASH_balance: "
             f"{fmt_num(num(pos, 'min'))} … {fmt_num(num(pos, 'max'))}, "
             f"{fmt_int(num(pos, 'zero_rows'))} rows at 0. credit_card_balance: "
             f"{fmt_num(num(card, 'min'))} … {fmt_num(num(card, 'max'))}, "
             f"{fmt_int(num(card, 'zero_rows'))} rows at 0."),
         "dictionary_claim": [quote((BB, "MONTHS_BALANCE"), "(-1 means the freshest balance date)"),
                              quote((POS, "MONTHS_BALANCE"),
                                    "0 means the information at application"),
                              quote((CARD, "MONTHS_BALANCE"),
                                    "(-1 means the freshest balance date)")],
         "evidence": (f"The description that explains value 0 belongs to POS_CASH_balance, which "
                      f"has {fmt_int(num(pos, 'zero_rows'))} rows at 0. bureau_balance has "
                      f"{fmt_int(num(bb, 'zero_rows'))} rows at 0 and publishes -1 as the "
                      "freshest balance date. " + test_text(bb) + " Each table is compared only "
                      "with its own description (§6, check 9)."),
         "consistency_status": st((BB, "MONTHS_BALANCE")),
         "resolution_status": unresolved,
         "resolution_note": ("Carrying the POS_CASH_balance meaning of 0 over to bureau_balance "
                             "would be a cross-table inference without a published basis.")},
        {"code": "D2", "title": "DAYS_CREDIT_UPDATE has positive values",
         "columns": [[BUREAU, "DAYS_CREDIT_UPDATE"]], "related_columns": [],
         "observed_fact": (
             f"{fmt_int(num(upd, 'positive_rows'))} positive rows (max "
             f"{fmt_num(num(upd, 'max'))}), {fmt_int(num(upd, 'negative_rows'))} negative and "
             f"{fmt_int(num(upd, 'zero_rows'))} zero, of {fmt_int(num(upd, 'non_missing_rows'))} "
             "non-missing rows."),
         "dictionary_claim": [quote((BUREAU, "DAYS_CREDIT_UPDATE"))],
         "evidence": test_text(upd),
         "consistency_status": st((BUREAU, "DAYS_CREDIT_UPDATE")),
         "resolution_status": unresolved,
         "resolution_note": "No in-project source explains the positive subset."},
        {"code": "D3", "title": "DAYS_CREDIT_ENDDATE is published as a remaining duration",
         "columns": [[BUREAU, "DAYS_CREDIT_ENDDATE"]], "related_columns": [],
         "observed_fact": (
             f"Range {fmt_num(num(end, 'min'))} … {fmt_num(num(end, 'max'))}; "
             f"{fmt_int(num(end, 'negative_rows'))} negative, {fmt_int(num(end, 'zero_rows'))} "
             f"zero and {fmt_int(num(end, 'positive_rows'))} positive, of "
             f"{fmt_int(num(end, 'non_missing_rows'))} non-missing rows."),
         "dictionary_claim": [quote((BUREAU, "DAYS_CREDIT_ENDDATE"))],
         "evidence": (
             "Classification check: the variable is classified into Group A or Group B according "
             f"to the operational definition; round V2 gave {end['classification']}, from the "
             "description alone, because it publishes a remaining duration, which is a span of "
             "time. The observed range played no part in the label. Consistency axis. "
             + test_text(end)),
         "consistency_status": st((BUREAU, "DAYS_CREDIT_ENDDATE")),
         "resolution_status": unresolved,
         "resolution_note": "No in-project source explains the negative values."},
        {"code": "D4", "title": "DAYS_ENTRY_PAYMENT reaches further back than DAYS_INSTALMENT",
         "columns": [], "related_columns": [[INST, "DAYS_INSTALMENT"], [INST, "DAYS_ENTRY_PAYMENT"]],
         "observed_fact": (
             f"DAYS_ENTRY_PAYMENT: {fmt_num(num(pay, 'min'))} … {fmt_num(num(pay, 'max'))}. "
             f"DAYS_INSTALMENT: {fmt_num(num(ins, 'min'))} … {fmt_num(num(ins, 'max'))}. The "
             f"minimum of DAYS_ENTRY_PAYMENT is {compare_word(num(pay, 'min'), num(ins, 'min'))} "
             "the minimum of DAYS_INSTALMENT; the maximum of DAYS_ENTRY_PAYMENT is "
             f"{compare_word(num(pay, 'max'), num(ins, 'max'))} that of DAYS_INSTALMENT. Two "
             "separately described ranges; no difference was computed."),
         "dictionary_claim": [quote((INST, "DAYS_INSTALMENT")), quote((INST, "DAYS_ENTRY_PAYMENT"))],
         "evidence": ("Both descriptions share the reference point 'relative to application date "
                      "of current loan' and publish no range, no unit and no relationship "
                      "between the two columns."),
         "consistency_status": NOT_TESTABLE,
         "resolution_status": unresolved,
         "resolution_note": "Why actual payments reach further back than scheduled ones is not "
                            "explained by any in-project source."},
        {"code": "D5", "title": "Extreme lower bounds in bureau",
         "columns": [], "related_columns": [[r["table"], r["column"]] for r in bureau_main],
         "observed_fact": "Observed minima: " + "; ".join(
             f"{r['column']} {fmt_num(num(r, 'min'))}" for r in bureau_main) + ".",
         "dictionary_claim": [quote((r["table"], r["column"])) for r in bureau_main],
         "evidence": "No bureau description publishes a lower bound or a range.",
         "consistency_status": NOT_TESTABLE,
         "resolution_status": unresolved,
         "resolution_note": "The descriptions give nothing to test the minima against."},
        {"code": "D6", "title": "One reference point for every application_train DAYS_* column",
         "columns": [], "related_columns": [[APP, x["column"]] for x in d6["step_1_references"]],
         "observed_fact": ("Raw values are offsets only; no column carries its reference point. "
                           "See §9 for the three-step procedure."),
         "dictionary_claim": [quote((APP, x["column"]), x["reference_phrase"])
                              for x in d6["step_1_references"]],
         "evidence": (
             f"Named reference events: {', '.join(d6['named_events'])}. Same named event in "
             f"every statement: {d6['same_named_event']}. The source defines that event as one "
             f"instant: {d6['instant_defined_by_source']}. Procedure step applied: "
             f"{d6['applied_step']}."),
         "consistency_status": d6["consistency_status"],
         "resolution_status": d6["resolution_status"],
         "resolution_note": "Result of the §9 procedure, not an assumption made in advance."},
        {"code": "D7", "title": "DAYS_BIRTH is published as an age but every value is negative",
         "columns": [[APP, "DAYS_BIRTH"]], "related_columns": [],
         "observed_fact": (
             f"All {fmt_int(num(birth, 'negative_rows'))} non-missing values are negative; range "
             f"{fmt_num(num(birth, 'min'))} … {fmt_num(num(birth, 'max'))}."),
         "dictionary_claim": [quote((APP, "DAYS_BIRTH"))],
         "evidence": test_text(birth) + " The sign convention is not published.",
         "consistency_status": st((APP, "DAYS_BIRTH")),
         "resolution_status": unresolved,
         "resolution_note": "No in-project source states how the age is signed."},
        {"code": "D8", "title": "DAYS_EMPLOYED has a positive subset",
         "columns": [[APP, "DAYS_EMPLOYED"]], "related_columns": [],
         "observed_fact": (
             f"{fmt_int(num(emp, 'positive_rows'))} positive rows, "
             f"{fmt_int(num(emp, 'negative_rows'))} negative and "
             f"{fmt_int(num(emp, 'zero_rows'))} zero, of {fmt_int(num(emp, 'non_missing_rows'))}. "
             f"Rows holding 365243: {fmt_int(emp_hits)}; every positive row holds it: "
             f"{num(emp, 'positive_rows') == emp_hits}."),
         "dictionary_claim": [quote((APP, "DAYS_EMPLOYED"))],
         "evidence": (test_text(emp) + " The value 365243 is investigated in §7 and keeps "
                      f"the status {UNDETERMINED}."),
         "consistency_status": st((APP, "DAYS_EMPLOYED")),
         "resolution_status": unresolved,
         "resolution_note": "No in-project source explains the positive subset."},
    ]
    covered = {tuple(c) for e in entries if e["consistency_status"] in DISCREPANCY_STATUSES
               for c in e["columns"]}
    flagged = {(r["table"], r["column"]) for r in rows
               if r["consistency_status"] in DISCREPANCY_STATUSES}
    if flagged != covered:
        raise SystemExit(f"HARD STOP - discrepancy registry mismatch: flagged {sorted(flagged)}, "
                         f"covered {sorted(covered)}")
    return entries


# --------------------------------------------------------------------------
# Figure - value ranges of the DAYS_* columns (display grouping by name only)
# --------------------------------------------------------------------------


def figure_rows(rows: list[dict]) -> list[dict]:
    return [{"table": r["table"].removesuffix(".csv"), "column": r["column"],
             "min": num(r, "min"), "max": num(r, "max")}
            for r in rows if r["classification"] in MAIN_LABELS
            and r["column"].startswith("DAYS_")]


def figure_note(frows: list[dict], rows: list[dict]) -> str:
    label = {(r["table"].removesuffix(".csv"), r["column"]): r["classification"] for r in rows}
    groups = sorted({label[(f["table"], f["column"])] for f in frows})
    raw_days = sum(1 for r in rows if r["column"].startswith("DAYS_")
                   and r["schema_status"] == "MATCHED")
    return ("The figure groups columns by the `DAYS_` name prefix for display only; every label "
            "in this report was assigned from the descriptions, and the prefix played no part in "
            f"it. The raw files hold {columns_label(raw_days)} whose names start with `DAYS_`; the "
            f"figure shows {columns_label(len(frows))}, in group(s) {', '.join(groups)}. An "
            "earlier planning text said \"more than 20\" such columns; that figure was not based "
            "on a measurement (contract §20.1).")


def draw_figure(frows: list[dict], path: Path) -> None:
    fig, ax = plt.subplots(figsize=(9.5, 6.5))
    for i, r in enumerate(frows):
        ax.plot([r["min"], r["max"]], [i, i], color=kc.MAU["c0"], linewidth=3)
        ax.plot([r["min"], r["max"]], [i, i], linestyle="none", marker="|",
                color=kc.MAU["c1"], markersize=10)
    ax.axvline(0, color=kc.MAU["nen"], linewidth=0.8)
    ax.set_xscale("symlog", linthresh=10)
    # Display padding only, so the end markers are not clipped by the axis frame.
    ax.set_xlim(min(r["min"] for r in frows) * 2, max(r["max"] for r in frows) * 3)
    ax.set_yticks(range(len(frows)))
    ax.set_yticklabels([f"{r['table']} · {r['column']}" for r in frows], fontsize=8)
    ax.invert_yaxis()
    ax.set_xlabel("Observed raw value, minimum to maximum (symmetric-log axis)")
    ax.set_title("Observed value range of the DAYS_* columns (raw values, no transformation)")
    kc.luu_figure(fig, path)


# --------------------------------------------------------------------------
# AST helpers - shared by build (evidence) and validate (gates)
# --------------------------------------------------------------------------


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
            refs.update(a for a in AXIS_NAMES if a in text.lower())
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


def axis_assignments(src: str) -> list[dict]:
    tree = ast.parse(src)
    # The checker's own rule table names the axes it forbids; exclude it from the scan.
    rule_tables = {id(n.value) for n in tree.body if isinstance(n, ast.Assign)
                   and any(isinstance(t, ast.Name) and t.id in CHECKER_RULE_TABLES
                           for t in n.targets)}
    out = []
    for n in ast.walk(tree):
        if id(n) in rule_tables:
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


def _string_subscripts(node: ast.AST) -> set[str]:
    return {s.slice.value for s in ast.walk(node)
            if isinstance(s, ast.Subscript) and isinstance(s.slice, ast.Constant)
            and isinstance(s.slice.value, str)}


def column_subtractions(src: str) -> list[int]:
    return sorted(n.lineno for n in ast.walk(ast.parse(src))
                  if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Sub)
                  and _string_subscripts(n.left) and _string_subscripts(n.right))


def _call_name(n: ast.Call) -> str:
    if isinstance(n.func, ast.Attribute):
        return n.func.attr
    if isinstance(n.func, ast.Name):
        return n.func.id
    return ""


def date_calls(src: str) -> list[int]:
    return sorted(n.lineno for n in ast.walk(ast.parse(src))
                  if isinstance(n, ast.Call) and _call_name(n) in DATE_CALLS)


def aggregation_calls(src: str) -> list[dict]:
    out = []
    for fn in ast.parse(src).body:
        if isinstance(fn, ast.FunctionDef):
            for n in ast.walk(fn):
                if isinstance(n, ast.Call) and _call_name(n) in AGGREGATION_METHODS:
                    out.append({"function": fn.name, "method": _call_name(n), "line": n.lineno})
    return out


def _mentions_missing_or_value(node: ast.AST) -> bool:
    for n in ast.walk(node):
        if isinstance(n, ast.Constant) and (n.value is None or n.value == INVESTIGATED_VALUE
                                            or (isinstance(n.value, float) and n.value != n.value)):
            return True
        if isinstance(n, ast.Attribute) and n.attr in ("nan", "NaN", "NA", "NaT"):
            return True
        if isinstance(n, ast.Name) and n.id in ("nan", "NaN", "NA", "INVESTIGATED_VALUE"):
            return True
    return False


def value_handling_calls(src: str) -> dict:
    fillna, replace = [], []
    for n in ast.walk(ast.parse(src)):
        if isinstance(n, ast.Call):
            name = _call_name(n)
            if name == "fillna":
                fillna.append(n.lineno)
            elif name == "replace" and any(_mentions_missing_or_value(a) for a in
                                           list(n.args) + [k.value for k in n.keywords]):
                replace.append(n.lineno)
    return {"fillna": sorted(fillna), "replace_missing_or_value": sorted(replace)}


def ast_report(src: str, common_src: str) -> dict:
    return {
        "script": kc.quet_ast(src),
        "common_module": kc.quet_ast(common_src),
        "axis_assignments": axis_assignments(src),
        "column_subtractions": column_subtractions(src),
        "date_calls": date_calls(src),
        "aggregation_calls": aggregation_calls(src),
        "aggregation_registry": [
            {"function": f, "method": m, **dims}
            for (f, m), dims in sorted(ALLOWED_AGGREGATIONS.items())],
        "value_handling": value_handling_calls(src),
    }


# --------------------------------------------------------------------------
# Report
# --------------------------------------------------------------------------


def render(ev: dict) -> str:
    out: list[str] = []
    w = out.append
    inv = ev["inventory"]
    main = [r for r in inv if r["classification"] in MAIN_LABELS]
    counts = ev["classification_summary"]

    w("# STEP 1.6 — Temporal Semantics")
    w("")
    w(f"> **{LABEL_NON_PARAMETER}.** This report classifies columns from their official "
      "descriptions and compares published semantics with observed raw values. It transforms "
      "no data and builds no feature.")
    w(">")
    w(f"> Build date `{BUILD_DATE}` · contract "
      "`plans/260925-roadmap-phase-0-10/execution-contract-step-1-6.md` · plan "
      "`plans/260925-roadmap-phase-0-10/execution-plan-step-1-6.md` · script "
      "`scripts/temporal_semantics.py` · evidence "
      f"`docs/evidence/{DOC_NAME}/evidence.json`")
    w("")
    w("## 1. Scope and boundaries")
    w("")
    w("STEP 1.6 answers four questions: what a temporal variable is in this dataset; which "
      "columns satisfy that definition and in which group; what each one measures, against which "
      "reference point and in which unit; and whether the observed raw data are consistent with "
      "the official description.")
    w("")
    for s in (STATEMENT_LEAKAGE, STATEMENT_NO_DIFFERENCE, STATEMENT_NO_ABSOLUTE_DATE,
              STATEMENT_NO_WINNER):
        w(s)
        w("")
    w("## 2. Method")
    w("")
    w("**Operational definition (contract §3).** A temporal variable is a variable whose value "
      "DIRECTLY represents a position in time relative to a reference point (group A), a span of "
      "time such as a duration, length or age (group B), or a calendar component (group C), and "
      "whose classification is backed by semantic evidence, preferably from the official "
      "dictionary. Column names, prefixes, keywords and data patterns were not used to "
      "classify.")
    w("")
    w("| Round | Work | Input | Output |")
    w("|---|---|---|---|")
    w("| V1 | Quote each of the 219 official descriptions verbatim | `docs/tu-dien-du-lieu.md` | `dictionary_quote` |")
    w("| V2 | Apply the operational definition; assign exactly one of five labels | the quote only, no data | `classification` |")
    w("| V3 | For A, B, C columns: one evidence level and one consistency status | quote + structural evidence | two axes |")
    w("")
    w("**How the contract's consistency statuses were applied.** A test is derived only from a "
      "statement the description publishes, quoted in §5. For a statement about each row (for "
      "example, an age is not negative) the applicable observations are the column's "
      "non-missing values. When all of them match, the status is CONSISTENT; otherwise contract "
      f"§6 decides by the match rate: strictly above {MOST_THRESHOLD:.2f} gives "
      f"PARTIALLY_CONSISTENT and the non-matching rows are counted; {MOST_THRESHOLD:.2f} or below "
      "gives CONFLICT. A statement about the column as a whole (for example, which value is the "
      "freshest) has no row-level match rate; a contradiction gives CONFLICT. A description that "
      "names a reference point but publishes no unit, direction or range gives NOT_TESTABLE.")
    w("")
    w("**Sign convention.** The dictionary publishes a sign convention only for `MONTHS_BALANCE` "
      "(\"-1 means the freshest …\"). For the day-offset columns it says \"before\" or \"since\" "
      "but not which sign encodes that. Those tests therefore check only that the values lie on "
      "one side of zero; they do not assume which side means \"before\".")
    w("")
    w("**Numbers.** Every number carries one label: `REUSED` (committed evidence of STEP "
      "1.2–1.5, traced by file, commit and JSON key) or `NEW` (measured in this run). "
      + REUSE_POLICY)
    w("")
    w("## 3. Inventory 219/219")
    w("")
    w("| Label | Meaning | Columns |")
    w("|---|---|---:|")
    for lab in LABELS:
        w(f"| {cell(lab)} | {cell(LABEL_NAMES[lab])} | {fmt_int(counts[lab])} |")
    w(f"| **Total** | | **{fmt_int(len(inv))}** |")
    w("")
    w("### 3.1. Groups A, B and C")
    w("")
    w("| Table | Column | Group | Reference point (quoted) | Unit (quoted) | Evidence | Consistency |")
    w("|---|---|:-:|---|---|---|---|")
    for r in main:
        w(f"| `{r['table']}` | `{r['column']}` | {r['classification']} | "
          f"{cell(r['reference_phrase'] or 'not stated')} | {cell(r['unit_phrase'] or 'not stated')} | "
          f"{r['evidence_level']} | {r['consistency_status']} |")
    w("")
    w("### 3.2. TEMPORAL-RELATED")
    w("")
    w("| Table | Column | Quoted basis | Why not A, B or C |")
    w("|---|---|---|---|")
    for r in inv:
        if r["classification"] == TEMPORAL_RELATED:
            w(f"| `{r['table']}` | `{r['column']}` | \"{cell(r['basis_quote'])}\" | "
              f"{cell(r['classification_basis'])} |")
    w("")
    w("### 3.3. The four variables examined individually")
    w("")
    w("| Column | Label | Official description | Basis for the label |")
    w("|---|---|---|---|")
    for key in FOUR_REQUIRED:
        r = next(x for x in inv if (x["table"], x["column"]) == key)
        w(f"| `{r['table']}` · `{r['column']}` | {r['classification']} | "
          f"{cell(r['dictionary_quote'])} | {cell(r['classification_basis'])} |")
    w("")
    w("### 3.4. NOT TEMPORAL")
    w("")
    w("| Group | Basis | Columns | Members |")
    w("|---|---|---:|---|")
    for group in NOT_TEMPORAL_GROUPS:
        members = [r for r in inv if r.get("not_temporal_group") == group]
        names = ", ".join(f"`{r['table'].removesuffix('.csv')}.{r['column']}`" for r in members)
        w(f"| {group} | {cell(NOT_TEMPORAL_GROUPS[group][0])} | {fmt_int(len(members))} | {names} |")
    w("")
    ks = ev["keyword_scan"]
    w("## 4. Keyword scan — auxiliary diagnostic")
    w("")
    w(STATEMENT_KEYWORD_AUXILIARY)
    w("")
    w(f"Rule: {ks['rule']}, run after round V2. Tokens: {', '.join(ks['tokens'])}.")
    w("")
    w(f"Primary result: **{fmt_int(ks['matched'])} / {fmt_int(ks['total'])}** descriptions match "
      "at least one token. The scan has no effect on any label.")
    w("")
    hc = ks["historical_comparison"]
    w(f"Historical comparison, for provenance only: the read-only survey of {hc['date']} used "
      f"{len(hc['tokens'])} tokens — the {len(ks['tokens'])} above plus "
      + ", ".join(f"`{t}`" for t in hc["added_tokens"]) + f" — with {hc['rule']}. Recomputed on "
      f"the same descriptions, it gives **{fmt_int(hc['reproduced'])} / {fmt_int(ks['total'])}**; "
      f"the figure reported at the time was {fmt_int(hc['reported'])} / {fmt_int(ks['total'])}."
      + ("" if hc["reproduced"] == hc["reported"]
         else " The recomputed figure differs from the reported one.")
      + " The two figures come from two differently defined auxiliary scans; neither is treated "
      "as universally correct, and only the primary scan feeds the difference lists below.")
    w("")
    w(f"#### {HEADING_SCAN_ONLY} — {columns_label(len(ks['scan_only']))}")
    w("")
    w("| Table | Column | Label |")
    w("|---|---|---|")
    for x in ks["scan_only"]:
        w(f"| `{x['table']}` | `{x['column']}` | {x['classification']} |")
    w("")
    w(f"#### {HEADING_CLASSIFIED_ONLY} — {columns_label(len(ks['classified_only']))}")
    w("")
    w("| Table | Column | Label |")
    w("|---|---|---|")
    for x in ks["classified_only"]:
        w(f"| `{x['table']}` | `{x['column']}` | {x['classification']} |")
    w("")
    w("## 5. The two axes for the A, B and C columns")
    w("")
    levels = {lv: sum(r["evidence_level"] == lv for r in main) for lv in EVIDENCE_LEVELS}
    w("**Evidence level.** Assessed from the quality of the published statement and its source "
      "only; the data were not consulted. Levels of the " + columns_label(len(main)) + ": "
      + ", ".join(f"{lv} {fmt_int(n)}" for lv, n in levels.items() if n)
      + ". No level was lowered because of a discrepancy.")
    w("")
    w("### 5.1. Observed facts")
    w("")
    w("| Table | Column | Non-missing (REUSED) | Missing (REUSED) | Distinct (REUSED) | Min (REUSED) | Max (REUSED) | Negative (REUSED) | Zero (REUSED) | Positive (NEW) |")
    w("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    for r in main:
        vals = {x["quantity"]: x["value"] for x in r["raw_evidence"]}
        if "categories" in vals:
            w(f"| `{r['table']}` | `{r['column']}` | {fmt_int(vals['non_missing_rows'])} | "
              f"{fmt_int(vals['missing_rows'])} | {fmt_int(vals['distinct_values'])} | — | — | — | — | — |")
            continue
        w(f"| `{r['table']}` | `{r['column']}` | {fmt_int(vals['non_missing_rows'])} | "
          f"{fmt_int(vals['missing_rows'])} | {fmt_int(vals['distinct_values'])} | "
          f"{fmt_num(vals['min'])} | {fmt_num(vals['max'])} | {fmt_int(vals['negative_rows'])} | "
          f"{fmt_int(vals['zero_rows'])} | {fmt_int(vals['positive_rows'])} |")
    w("")
    w("For the two `WEEKDAY_APPR_PROCESS_START` columns the REUSED category counts are: "
      + "; ".join(
          f"`{r['table']}` — " + ", ".join(
              f"{c['category']} {fmt_int(c['rows'])}" for c in next(
                  x for x in r["raw_evidence"] if x["quantity"] == "categories")["value"])
          for r in main if r["column"] == "WEEKDAY_APPR_PROCESS_START") + ".")
    w("")
    w("### 5.2. Consistency tests")
    w("")
    w("| Table | Column | Tested statement (quoted) | Expected | Scope | Rows not matching | Match rate | Status |")
    w("|---|---|---|---|---|---:|---:|---|")
    for r in main:
        for t in r["consistency_tests"]:
            rate = fmt_pct(t["match_rate"]) if "match_rate" in t else "—"
            w(f"| `{r['table']}` | `{r['column']}` | \"{cell(t['statement'])}\" | "
              f"{cell(t['expected'])} | {t['scope']} | {fmt_int(t['mismatch_rows'])} | {rate} | "
              f"{t['status']} |")
    w("")
    nt = [r for r in main if r["consistency_status"] == NOT_TESTABLE]
    w(f"NOT_TESTABLE — {fmt_int(len(nt))} columns: "
      + ", ".join(f"`{r['table'].removesuffix('.csv')}.{r['column']}`" for r in nt)
      + f". {NOT_TESTABLE_REASON}")
    w("")
    ct = ev["axes"]["cross_tab"]
    w("### 5.3. Evidence level × consistency status")
    w("")
    w(STATEMENT_CROSSTAB_DIAGNOSTIC)
    w("")
    w("| Evidence level | " + " | ".join(CONSISTENCY_STATUSES) + " |")
    w("|---|" + "---:|" * len(CONSISTENCY_STATUSES))
    for lv in EVIDENCE_LEVELS:
        w(f"| {lv} | " + " | ".join(fmt_int(ct["counts"][lv][st]) for st in CONSISTENCY_STATUSES)
          + " |")
    w("")
    if not ct["applicable"]:
        w(f"Diagnostic applicability: NOT_APPLICABLE. {ct['not_applicable_reason']}")
        w("")
    mb = ev["months_balance"]
    w("## 6. `MONTHS_BALANCE` — case study")
    w("")
    w("Nine checks for each of the three tables, kept separate; no table was merged with "
      "another. Presented as tables; no figure.")
    w("")
    w("| Check | " + " | ".join(f"`{t}`" for t in MONTH_TABLES) + " |")
    w("|---|---|---|---|")
    for check in sorted(mb[BB]):
        cells = []
        for t in MONTH_TABLES:
            c = mb[t][check]
            if check == "9_description_comparison":
                cells.append(f"\"{cell(c['quote'])}\" → {c['consistency_status']}")
                continue
            parts = [f"{x['quantity']} {fmt_value(x['value'])} ({x['label']})" for x in c["numbers"]]
            if check == "8_sequence_structure":
                parts.insert(0, f"per `{c['parent_key']}`, purpose structural")
            cells.append(cell("; ".join(parts)))
        w(f"| {CHECK_TITLES[check]} | " + " | ".join(cells) + " |")
    w("")
    w("Coverage by month value (check 7, NEW): rows at each month value.")
    w("")
    w("| Month value | " + " | ".join(f"`{t}`" for t in MONTH_TABLES) + " |")
    w("|---:|---:|---:|---:|")
    cov = {t: dict((m, n) for m, n in mb[t]["7_coverage_by_month"]["coverage"]) for t in MONTH_TABLES}
    for m in sorted(set().union(*[set(c) for c in cov.values()])):
        w(f"| {m} | " + " | ".join(fmt_int(cov[t].get(m, 0)) for t in MONTH_TABLES) + " |")
    w("")
    v = ev["value_365243"]
    w("## 7. The value `365243`")
    w("")
    w(STATEMENT_VALUE_365243)
    w("")
    ids = [f"{x['table']}.{x['column']}" for x in v["op1_frequency"]
           if x["classification"] == "identifier"]
    w(f"Scan scope: every column of every table — {fmt_int(v['scanned_columns'])} columns in "
      f"{len(v['scan_scope'])} tables. The label in brackets is the column's classification "
      "from §3." + (f" In {columns_label(len(ids))} classified as identifiers ("
                    + ", ".join(ids) + ") the value occurs as an identifier value; operations 2 "
                    "and 5 count every containing row, identifier rows included." if ids else ""))
    w("")
    w("| Operation | Result |")
    w("|---|---|")
    w("| 1. Frequency | " + cell("; ".join(
        f"{x['table']}.{x['column']} [{x['classification']}] {fmt_int(x['count']['value'])}"
        for x in v["op1_frequency"]))
      + f"; total {fmt_int(v['op1_total']['value'])} (NEW) |")
    w("| 2. Share of the rows of the table | " + cell("; ".join(
        f"{x['table']} {fmt_int(x['rows_with_value']['value'])} of "
        f"{fmt_int(x['table_rows']['value'])} = {fmt_pct(x['share'])}"
        for x in v["op2_share"] if x["rows_with_value"]["value"])) + " (NEW) |")
    w("| 3. Tables and columns containing it | " + cell(", ".join(v["op3_locations"])) + " |")
    w("| 4. Boundary or maximum of its column | " + cell("; ".join(
        f"{x['table']}.{x['column']}: max {fmt_num(x['column_max']['value'])} (REUSED), "
        f"is max {x['is_max']}, is min {x['is_min']}" for x in v["op4_boundary"])) + " |")
    w("| 5. Common structural characteristic | " + cell("; ".join(
        f"{s['table']}: " + ", ".join(
            f"[{' + '.join(p['columns'])}] {fmt_int(p['rows']['value'])}" for p in s["profile"])
        for s in v["op5_structure"])) + " (rows by the set of columns holding the value in the same row, NEW) |")
    w("| 6. Official descriptions of those columns | " + cell(
        f"{v['descriptions_mentioning_value']} of the 219 descriptions mention 365243; none of "
        "the containing columns publishes a range, a unit or a special code.") + " |")
    w("")
    w("## 8. Discrepancy registry")
    w("")
    w("Detecting a discrepancy does not resolve it. A discrepancy does not have to be resolved; "
      "`DIRECT` + `CONFLICT` + `UNRESOLVED` is a valid outcome. `resolution_status` answers a "
      "different question from `consistency_status`.")
    w("")
    for e in ev["discrepancy_registry"]:
        w(f"### {e['code']} — {cell(e['title'])}")
        w("")
        w("| Field | Content |")
        w("|---|---|")
        w(f"| observed_fact | {cell(e['observed_fact'])} |")
        w("| dictionary_claim | " + cell("; ".join(
            f"{q['table']}.{q['column']}: \"{q['quote']}\"" for q in e["dictionary_claim"])) + " |")
        w(f"| evidence | {cell(e['evidence'])} |")
        w(f"| consistency_status | {e['consistency_status']} |")
        w(f"| resolution_status | {e['resolution_status']} — {cell(e['resolution_note'])} |")
        w("")
    d6 = ev["d6_procedure"]
    w("## 9. D6 — reference-point procedure")
    w("")
    w("| Column | Reference phrase (quoted) | Named event | Source `Special` |")
    w("|---|---|---|---|")
    for x in d6["step_1_references"]:
        w(f"| `{x['column']}` | \"{cell(x['reference_phrase'])}\" | {cell(x['reference_event'])} | "
          f"{cell(x['special'] or 'none')} |")
    w("")
    w("| Step | Result |")
    w("|---|---|")
    w(f"| 1. Read each published reference statement | named events: {cell(', '.join(d6['named_events']))}; "
      f"same named event in every statement: {d6['same_named_event']} |")
    w(f"| 2. Does the source say whether the columns share one reference point? | the source "
      f"defines the named event as one instant: {d6['instant_defined_by_source']}; source "
      f"sufficient: {d6['source_sufficient']} |")
    w(f"| Applied | step {d6['applied_step']} → consistency_status {d6['consistency_status']}, "
      f"resolution_status {d6['resolution_status']} |")
    w("")
    lacking = [x["column"] for x in d6["step_1_references"] if not x["special"]]
    sentence = (("Every statement names the same reference event"
                 if d6["same_named_event"] else "The statements name different reference events")
                + ("; the source defines it as one instant." if d6["instant_defined_by_source"]
                   else "; no description says whether that event is one instant for all "
                        "columns."))
    if lacking:
        verb = "lacks" if len(lacking) == 1 else "lack"
        sentence += (f" {columns_label(len(lacking))} of {len(d6['step_1_references'])} "
                     f"{verb} the `Special` annotation: {', '.join(lacking)}.")
    sentence += (" Raw offsets cannot reveal their own reference point. The result above follows "
                 "from these facts, not from an assumption made in advance.")
    w(sentence)
    w("")
    w("## 10. External documentation")
    w("")
    w(ev["external_escalation"]["statement"])
    w("")
    w("## 11. Figure")
    w("")
    w(f"![Observed value range of the DAYS_* columns](evidence/{DOC_NAME}/figures/{FIGURE_NAME})")
    w("")
    w(ev["figure"]["display_note"])
    w("")
    pv = ev["provenance"]
    w("## 12. Provenance and determinism")
    w("")
    w("| Item | Value |")
    w("|---|---|")
    for f in pv["raw_files"]:
        w(f"| `{f['file']}` | `{f['sha256']}` |")
    w(f"| script `{pv['script_file']}` | `{pv['script_sha256']}` |")
    w(f"| common module `{pv['common_module_file']}` (frozen at `{pv['common_module_frozen_commit']}`) | `{pv['common_module_sha256']}` |")
    w(f"| dictionary `{pv['dictionary_file']}` | `{pv['dictionary_sha256']}` |")
    w(f"| Python · pandas · numpy · matplotlib | {pv['python']} · {pv['pandas']} · {pv['numpy']} · {pv['matplotlib']} |")
    w(f"| raw integrity | {pv['raw_integrity']} |")
    w("")
    w("| Reused evidence file | Commit | SHA-256 |")
    w("|---|---|---|")
    for s in ev["reuse_sources"]:
        w(f"| `{s['evidence_file']}` | `{s['commit']}` | `{s['sha256']}` |")
    w("")
    w(f"Determinism: {pv['deterministic_build']['protocol']}. The clock is never read; the build "
      f"date is the constant `{BUILD_DATE}`.")
    w("")
    return "\n".join(out)


CHECK_TITLES = {
    "1_observed_value_range": "1. Observed value range",
    "2_min_and_max": "2. min and max",
    "3_distinct_values": "3. Distinct values",
    "4_continuity": "4. Continuity of the range",
    "5_boundary_frequencies": "5. Boundary values and their frequencies",
    "6_rows_at_0_and_minus_1": "6. Rows at 0 and at -1",
    "7_coverage_by_month": "7. Coverage by month",
    "8_sequence_structure": "8. Sequence structure and gaps per parent key",
    "9_description_comparison": "9. Comparison with the table's own description",
}


def fmt_value(x) -> str:
    if isinstance(x, bool):
        return str(x)
    if isinstance(x, (int, float)):
        return fmt_num(x)
    return str(x)


# --------------------------------------------------------------------------
# Build
# --------------------------------------------------------------------------


def build(out_dir: Path | None) -> dict:
    problems = verify_raw_data()
    if problems:
        raise SystemExit("HARD STOP - raw integrity before build:\n" + "\n".join(problems))
    common_sha = sha256_of(Path(kc.__file__).resolve())
    if common_sha != FROZEN_COMMON_MODULE_SHA256:
        raise SystemExit("HARD STOP - scripts/khao_sat_chung.py differs from the frozen version")

    entries = load_dictionary()
    if len(entries) != 219:
        raise SystemExit(f"HARD STOP - dictionary has {len(entries)} descriptions, expected 219")
    sources = raw_sources()
    stop = []
    for name, spec in RAW_FILE_SPECS.items():
        s = sources[name]
        if (s["rows"], s["columns"], s["key_columns_present"]) != (spec.rows, spec.columns, True):
            stop.append(f"{name}: rows {s['rows']}, columns {s['columns']}, keys "
                        f"{s['key_columns_present']}")
    if stop:
        raise SystemExit("HARD STOP - schema or source mismatch:\n" + "\n".join(stop))

    for key, spec in TEMPORAL.items():
        desc = next(e.description for e in entries if (e.table, e.column) == key)
        phrases = [spec.reference_phrase, spec.unit_phrase] + [s for _, s in spec.tests]
        bad = [p for p in phrases if p and p not in desc]
        if bad:
            raise SystemExit(f"HARD STOP - {key}: phrases not verbatim in the description: {bad}")
    for key, (q, _) in TEMPORAL_RELATED_BASIS.items():
        desc = next(e.description for e in entries if (e.table, e.column) == key)
        if q not in desc:
            raise SystemExit(f"HARD STOP - {key}: basis quote not verbatim: {q}")

    reuse = Reuse()
    scans = {}
    for table in DATA_TABLES:
        positive_cols = tuple(c for (t, c) in TEMPORAL if t == table
                              and c != "WEEKDAY_APPR_PROCESS_START")
        scans[table] = scan_table(table, positive_cols)
        if scans[table]["rows"] != RAW_FILE_SPECS[table].rows:
            raise SystemExit(f"HARD STOP - {table}: scanned {scans[table]['rows']} rows")
        print(f"scanned {table}: {scans[table]['rows']:,} rows · peak RSS {peak_rss_mb():.0f} MB")
    bb_seq = bureau_balance_sequences()

    rows = inventory_rows(entries, reuse, scans)
    summary = {lab: sum(r["classification"] == lab for r in rows) for lab in LABELS}
    d6 = d6_procedure(rows)
    reg = registry(rows, scans, d6)

    src_self = Path(__file__).read_text(encoding="utf-8")
    src_common = Path(kc.__file__).read_text(encoding="utf-8")
    p = output_paths(out_dir)
    frows = figure_rows(rows)
    draw_figure(frows, p["figures"] / FIGURE_NAME)

    raw_files = [{"file": f"data/raw/{n}", "sha256": sources[n]["sha256"]} for n in sorted(sources)]
    ev = {
        "provenance": {
            "build_date": BUILD_DATE,
            "label": LABEL_NON_PARAMETER,
            "raw_integrity": f"PASS {len(RAW_FILE_SPECS)}/{len(RAW_FILE_SPECS)} SHA-256",
            "raw_files": raw_files,
            "script_file": "scripts/temporal_semantics.py",
            "script_sha256": sha256_of(Path(__file__).resolve()),
            "common_module_file": "scripts/khao_sat_chung.py",
            "common_module_sha256": common_sha,
            "common_module_frozen_commit": FROZEN_COMMON_MODULE_COMMIT,
            "dictionary_file": rel(DICTIONARY_DOC),
            "dictionary_sha256": sha256_of(DICTIONARY_DOC),
            "python": sys.version.split()[0], "pandas": pd.__version__,
            "numpy": np.__version__, "matplotlib": __import__("matplotlib").__version__,
            "input_manifest": [f["file"] for f in raw_files] + [
                rel(DICTIONARY_DOC), rel(CONTRACT_DOC), rel(PLAN_DOC)] + [
                path for path, _ in (REUSE_FILES[k] for k in sorted(REUSE_FILES))],
            "output_manifest": [f"docs/{DOC_NAME}.md", f"docs/evidence/{DOC_NAME}/evidence.json",
                                f"docs/evidence/{DOC_NAME}/figures/{FIGURE_NAME}"],
            "deterministic_build": {
                "protocol": ("3 builds with PYTHONHASHSEED 0 → 1 → 0, byte comparison of the "
                             "report, the evidence and the figure"),
                "json": "sort_keys=True, allow_nan=False",
                "png_metadata": "Software=None",
                "clock": "never read",
            },
        },
        "sources": {
            "raw_files": {n: {k: v for k, v in s.items() if k != "sha256"}
                          for n, s in sorted(sources.items())},
            "dictionary_descriptions": len(entries),
            "phantom_columns": [{"table": e.table, "column": e.column,
                                 "schema_status": e.schema_status}
                                for e in entries if e.column in DICTIONARY_PHANTOM_COLUMNS],
        },
        "enums": {"classification": list(LABELS), "evidence_level": list(EVIDENCE_LEVELS),
                  "consistency_status": list(CONSISTENCY_STATUSES),
                  "resolution_status": list(RESOLUTION_STATUSES)},
        "reuse_policy": REUSE_POLICY,
        "reuse_sources": reuse.sources(),
        "inventory": rows,
        "classification_summary": summary,
        "four_required": [{"table": t, "column": c} for t, c in FOUR_REQUIRED],
        "keyword_scan": keyword_scan(rows),
        "axes": {"cross_tab": cross_tab(rows),
                 "evidence_basis_code": "not used in this cook"},
        "months_balance": months_balance_study(reuse, scans, bb_seq, rows),
        "value_365243": value_365243(reuse, scans, entries, rows),
        "d6_procedure": d6,
        "discrepancy_registry": reg,
        "external_escalation": {
            "opened": False,
            "sources": [],
            "statement": (
                "No external document was opened. Escalation is per discrepancy and only when "
                "the in-project sources are not enough to investigate it; every discrepancy "
                "here could be recorded from the dictionary, the raw data and committed "
                "evidence, and an external source could at most support SUPPORTED or INFERRED. "
                "The unresolved discrepancies stay UNRESOLVED."),
        },
        "figure": {
            "file": FIGURE_NAME,
            "columns": frows,
            "source": "REUSED min and max of each column (see inventory raw_evidence)",
            "display_note": figure_note(frows, rows),
        },
        "ast": ast_report(src_self, src_common),
    }
    ev["figure_inventory"] = sorted(x.name for x in p["figures"].glob("*.png"))
    if ev["figure_inventory"] != [FIGURE_NAME]:
        raise SystemExit(f"HARD STOP - figure inventory {ev['figure_inventory']}")

    kc.ghi_evidence(p["evidence"], ev)
    p["report"].parent.mkdir(parents=True, exist_ok=True)
    p["report"].write_text(render(ev), encoding="utf-8")

    after = verify_raw_data()
    if after:
        raise SystemExit("HARD STOP - raw integrity after build:\n" + "\n".join(after))
    print(f"build done · {len(rows)} inventory rows · peak RSS {peak_rss_mb():.0f} MB")
    return ev


# --------------------------------------------------------------------------
# Validate - 57 gate definitions, 57 executions
# --------------------------------------------------------------------------

PASS, FAIL, NA = "PASS", "FAIL", "NOT_APPLICABLE"


def flatten(text: str) -> str:
    return " ".join(text.split())


def labelled_numbers(obj) -> list[dict]:
    found = []
    if isinstance(obj, dict):
        if "quantity" in obj and "value" in obj:
            found.append(obj)
        for v in obj.values():
            found.extend(labelled_numbers(v))
    elif isinstance(obj, list):
        for v in obj:
            found.extend(labelled_numbers(v))
    return found


def validate(out_dir: Path | None) -> int:
    p = output_paths(out_dir)
    ev = json.loads(p["evidence"].read_text(encoding="utf-8"))
    md = p["report"].read_text(encoding="utf-8")
    flat = flatten(md)
    src = Path(__file__).read_text(encoding="utf-8")
    inv = ev["inventory"]
    main = [r for r in inv if r["classification"] in MAIN_LABELS]
    reg = ev["discrepancy_registry"]
    results: list[tuple[str, str, str]] = []

    def gate(gid: str, state: str, detail: str = "") -> None:
        results.append((gid, state, detail))

    def check(gid: str, ok: bool, detail: str = "") -> None:
        gate(gid, PASS if ok else FAIL, detail)

    # ---------------- L1 ----------------
    problems = verify_raw_data()
    check("L1.1 raw integrity 8/8, after the build", not problems, "; ".join(problems))

    # ---------------- L2 ----------------
    entries = load_dictionary()
    headers = {n: read_header(DATA_RAW / n, s.encoding) for n, s in RAW_FILE_SPECS.items()}
    bad = [n for n, s in RAW_FILE_SPECS.items()
           if count_data_rows(DATA_RAW / n) != s.rows or len(headers[n]) != s.columns
           or not all(k in headers[n] for k in s.key_columns)]
    check("L2.1 8 raw files match RAW_FILE_SPECS", not bad, str(bad))
    check("L2.2 219 dictionary descriptions", len(entries) == 219, str(len(entries)))
    inv_keys = {(r["table"], r["column"]) for r in inv}
    uncovered = [(t, c) for t in DATA_TABLES for c in headers[t] if (t, c) not in inv_keys]
    check("L2.3 every raw-schema column is in the inventory", not uncovered, str(uncovered))
    phantom = [e for e in entries if e.column in DICTIONARY_PHANTOM_COLUMNS]
    check("L2.4 NFLAG_MICRO_CASH still the known phantom",
          len(phantom) == 1 and phantom[0].table == PREV
          and phantom[0].schema_status == "DICTIONARY_ONLY"
          and "NFLAG_MICRO_CASH" not in headers[PREV])
    with_months = sorted(t for t in DATA_TABLES if "MONTHS_BALANCE" in headers[t])
    check("L2.5 exactly three tables hold MONTHS_BALANCE",
          with_months == sorted(MONTH_TABLES), str(with_months))
    check("L2.6 AMT_RECIVABLE kept as spelled by the source",
          "AMT_RECIVABLE" in headers[CARD] and "AMT_RECEIVABLE" not in headers[CARD])

    # ---------------- L3 ----------------
    keys = [(r["table"], r["column"]) for r in inv]
    dict_keys = [(e.table, e.column) for e in entries]
    check("L3.1 inventory coverage 219/219",
          len(keys) == 219 and len(set(keys)) == 219 and set(keys) == set(dict_keys),
          f"{len(keys)} rows, {len(set(keys))} unique")
    check("L3.2 exactly one of the five labels", all(r["classification"] in LABELS for r in inv))
    check("L3.3 one evidence level per A/B/C column",
          all(r["evidence_level"] in EVIDENCE_LEVELS for r in main), f"{len(main)} columns")
    check("L3.4 one consistency status per A/B/C column",
          all(r["consistency_status"] in CONSISTENCY_STATUSES for r in main))
    check("L3.5 both axes empty outside A/B/C",
          all(r["evidence_level"] == "" and r["consistency_status"] == ""
              for r in inv if r["classification"] not in MAIN_LABELS))
    four = [next((r for r in inv if (r["table"], r["column"]) == k), None) for k in FOUR_REQUIRED]
    check("L3.6 the four variables examined individually",
          all(r is not None and r["classification"] in LABELS and r["classification_basis"]
              and (not r.get("basis_quote") or r["basis_quote"] in r["dictionary_quote"])
              for r in four))
    ds = [r for r in inv if r["evidence_level"] in ("DIRECT", "SUPPORTED")]
    check("L3.7 quote for DIRECT and SUPPORTED", all(r["dictionary_quote"] for r in ds),
          f"{len(ds)} rows in scope")
    desc = {(e.table, e.column): e.description for e in entries}
    not_verbatim = []
    for r in inv:
        d = desc[(r["table"], r["column"])]
        pieces = [r["dictionary_quote"], r.get("basis_quote", ""), r.get("reference_phrase", ""),
                  r.get("unit_phrase", "")] + [t["statement"] for t in r.get("consistency_tests", [])]
        if r["dictionary_quote"] != d or any(x and x not in d for x in pieces):
            not_verbatim.append(f"{r['table']}.{r['column']}")
    check("L3.8 every quote is a verbatim substring of the dictionary", not not_verbatim,
          str(not_verbatim))
    inf = [r for r in inv if r["evidence_level"] == "INFERRED"]
    check("L3.9 basis recorded for INFERRED", all(r["semantic_conclusion"] for r in inf),
          f"{len(inf)} rows in scope")
    unr = [r for r in inv if r["evidence_level"] == "UNRESOLVED"]
    check("L3.10 note for UNRESOLVED", all(r["unresolved_note"] for r in unr),
          f"{len(unr)} rows in scope")
    con = [r for r in inv if r["consistency_status"] == CONFLICT]
    check("L3.11 note for CONFLICT", all(r["unresolved_note"] for r in con),
          f"{len(con)} rows in scope")

    docs = {"contract": CONTRACT_DOC.read_text(encoding="utf-8"),
            "plan": PLAN_DOC.read_text(encoding="utf-8"), "report": md}
    norm = {k: flatten(v.replace("`", "").replace("*", "").lower()) for k, v in docs.items()}
    structural = [f"{k}: {pat}" for k, text in norm.items() for pat in DEFINITION_PATTERNS
                  if re.search(pat, text)]
    check("L3.12 structural independence (layer A)", not structural,
          str(structural) if structural else f"{len(DEFINITION_PATTERNS)} patterns, 3 documents")
    assigns = axis_assignments(src)
    cross = [a for a in assigns if set(a["refs"]) & set(FORBIDDEN_AXIS_SOURCES.get(a["axis"], ()))]
    check("L3.13 implementation independence (layer B, AST)", not cross,
          str(cross) if cross else f"{len(assigns)} axis assignments inspected")
    ct = ev["axes"]["cross_tab"]
    has_statement = STATEMENT_CROSSTAB_DIAGNOSTIC in md
    if not has_statement:
        gate("L3.14 cross-tab is a diagnostic (layer C)", FAIL, "diagnostic statement missing")
    elif not ct["applicable"]:
        gate("L3.14 cross-tab is a diagnostic (layer C)", NA, ct["not_applicable_reason"])
    else:
        gate("L3.14 cross-tab is a diagnostic (layer C)", PASS)
    by_key = {(r["table"], r["column"]): r for r in inv}
    real = [e for e in reg if e["consistency_status"] in DISCREPANCY_STATUSES]
    reflected = all(by_key[tuple(c)]["consistency_status"] in DISCREPANCY_STATUSES
                    for e in real for c in e["columns"])
    covered = {tuple(c) for e in real for c in e["columns"]}
    fake = [k for k, r in by_key.items()
            if r["consistency_status"] in DISCREPANCY_STATUSES and k not in covered]
    check("L3.15 discrepancies are reflected, no fake CONFLICT", reflected and not fake,
          f"fake={fake}" if fake else f"{len(real)} registry entries with a real discrepancy")
    if any("evidence_basis_code" in r for r in inv):
        per_code: dict[str, set[str]] = {}
        for r in inv:
            if r.get("evidence_basis_code"):
                per_code.setdefault(r["evidence_basis_code"], set()).add(r["evidence_level"])
        check("L3.16 evidence_basis_code is metadata only",
              "mapping" not in json.dumps(ev["axes"]).lower(), str(per_code))
    else:
        gate("L3.16 evidence_basis_code is metadata only", NA,
             "the evidence_basis_code field is not used in this cook")
    res = [a for a in assigns if a["axis"] == "resolution_status"
           and "consistency_status" in a["refs"]]
    enums_ok = (ev["enums"]["resolution_status"] == list(RESOLUTION_STATUSES)
                and ev["enums"]["consistency_status"] == list(CONSISTENCY_STATUSES))
    check("L3.17 resolution_status independent of consistency_status", not res and enums_ok,
          str(res))
    codes = [e["code"] for e in reg]
    check("L3.18 D1-D6 present", all(c in codes for c in KNOWN_DISCREPANCIES), str(codes))
    check("L3.19 five fields per discrepancy",
          all(e.get(f) not in (None, "", []) for e in reg for f in REGISTRY_FIELDS))
    check("L3.20 resolution_status in the locked set",
          all(e["resolution_status"] in RESOLUTION_STATUSES for e in reg))
    resolved = [e for e in reg if e["resolution_status"] == "RESOLVED"]
    check("L3.21 RESOLVED does not rest on external sources only",
          all("external" not in e["evidence"].lower() for e in resolved),
          f"{len(resolved)} entries in scope")
    nums = labelled_numbers(ev)
    reused = [x for x in nums if x.get("label") == "REUSED"]
    check("L3.22 REUSED numbers carry file, commit and JSON key",
          all(x.get("evidence_file") and x.get("commit") and x.get("json_key") for x in reused),
          f"{len(reused)} REUSED numbers")
    sha_ok = all(sha256_of(PROJECT_ROOT / s["evidence_file"]) == s["sha256"]
                 for s in ev["reuse_sources"])
    cache: dict[str, dict] = {}
    mismatch = []
    for x in reused:
        doc = cache.setdefault(x["evidence_file"], json.loads(
            (PROJECT_ROOT / x["evidence_file"]).read_text(encoding="utf-8")))
        original = lookup(doc, x["json_key"])
        value = x["value"]
        if x["quantity"] == "categories":
            value = [{"hang_muc": c["category"], "so": c["rows"]} for c in value]
            original = [{"hang_muc": c["hang_muc"], "so": c["so"]} for c in original]
        if value != original:
            mismatch.append(x["json_key"])
    check("L3.23 REUSED numbers match the committed files", sha_ok and not mismatch,
          f"sha_ok={sha_ok} mismatch={mismatch[:5]}")
    check("L3.24 each number carries exactly one label",
          all(x.get("label") in ("REUSED", "NEW") for x in nums), f"{len(nums)} numbers")
    ext = [r for r in inv if r["external_source"]]
    check("L3.25 external sources complete",
          all(all(k in r["external_source"] for k in ("source", "URL", "access_date", "purpose"))
              for r in ext), f"{len(ext)} rows in scope")
    check("L3.26 no DIRECT resting on an external source only",
          not [r for r in ext if r["evidence_level"] == "DIRECT"], f"{len(ext)} rows in scope")
    mb = ev["months_balance"]
    cells = sum(len(mb.get(t, {})) for t in MONTH_TABLES)
    check("L3.27 MONTHS_BALANCE 27 cells",
          cells == 27 and all(len(mb[t]) == 9 for t in MONTH_TABLES), str(cells))
    v365 = ev["value_365243"]
    scope_ok = (sorted(v365["scan_scope"]) == sorted(DATA_TABLES)
                and all(v365["scan_scope"][t] == headers[t] for t in DATA_TABLES))
    ops = ("op1_frequency", "op2_share", "op3_locations", "op4_boundary", "op5_structure",
           "op6_descriptions")
    check("L3.28 365243: six operations, every table and column",
          scope_ok and all(k in v365 for k in ops), f"{v365['scanned_columns']} columns")
    md_rest = flat.replace(flatten(STATEMENT_VALUE_365243), "").lower()
    named = [t for t in ("sentinel", "encoded missing", "special missing") if t in md_rest]
    check("L3.29 365243 still [CHƯA XÁC ĐỊNH]",
          v365["status"] == UNDETERMINED and UNDETERMINED in md and not named, str(named))

    # ---------------- L4 ----------------
    n_tables, bad_rows = kc.kiem_bang_markdown(md)
    check("L4.1 Markdown tables", bad_rows == 0, f"{n_tables} tables, {bad_rows} bad rows")
    check("L4.2 control characters", kc.ky_tu_dieu_khien(md) == 0)
    dangling = kc.anchor_treo(md)
    check("L4.3 anchors", not dangling, str(dangling))
    check("L4.4 NON-PARAMETER label at the top", "NON-PARAMETER" in md[:2000])
    ev_text = p["evidence"].read_text(encoding="utf-8")
    check("L4.5 no absolute paths", "/Users/" not in md and "/Users/" not in ev_text)
    hit = [t for t in kc.TU_BI_CAM if t in md.lower()]
    check("L4.6 no forbidden terms", not hit, str(hit))
    a = ev["ast"]
    check("L4.7 AST forbidden modules and host calls",
          not a["script"]["module_cam_da_import"] and not a["script"]["goi_doc_may_hoac_thu_muc"]
          and not a["common_module"]["module_cam_da_import"]
          and a["script"] == kc.quet_ast(src),
          str(a["script"]["module_cam_da_import"]))
    subs = column_subtractions(src)
    check("L4.8 AST no subtraction between two column accesses", not subs, str(subs))
    dates = date_calls(src)
    check("L4.9 AST no absolute-date calls", not dates, str(dates))
    aggs = aggregation_calls(src)
    unknown = [x for x in aggs if (x["function"], x["method"]) not in ALLOWED_AGGREGATIONS]
    dims = all(len(d) == 6 for d in ALLOWED_AGGREGATIONS.values())
    check("L4.10 AST aggregations on the allowed list, six dimensions", not unknown and dims,
          str(unknown) if unknown else f"{len(aggs)} aggregation calls")
    vh = value_handling_calls(src)
    check("L4.11 AST no fillna, no replace on NaN or 365243",
          not vh["fillna"] and not vh["replace_missing_or_value"], str(vh))
    check("L4.12 leakage statement, pointing to STEP 1.7",
          flatten(STATEMENT_LEAKAGE) in flat and "STEP 1.7" in STATEMENT_LEAKAGE)
    check("L4.13 two-column difference statement", flatten(STATEMENT_NO_DIFFERENCE) in flat)
    check("L4.14 absolute-date statement", flatten(STATEMENT_NO_ABSOLUTE_DATE) in flat)
    check("L4.15 no-winner statement", flatten(STATEMENT_NO_WINNER) in flat)
    ks = ev["keyword_scan"]
    check("L4.16 keyword scan auxiliary, two difference lists",
          flatten(STATEMENT_KEYWORD_AUXILIARY) in flat
          and f"{HEADING_SCAN_ONLY} — {columns_label(len(ks['scan_only']))}" in md
          and f"{HEADING_CLASSIFIED_ONLY} — {columns_label(len(ks['classified_only']))}" in md)
    key_numbers = [fmt_int(len(inv)), fmt_int(ks["matched"]),
                   fmt_int(v365["op1_total"]["value"])] + [
        f"| {cell(lab)} | {cell(LABEL_NAMES[lab])} | {fmt_int(ev['classification_summary'][lab])} |"
        for lab in LABELS]
    missing_numbers = [k for k in key_numbers if k not in md]
    check("L4.17 report matches evidence", not missing_numbers, str(missing_numbers))
    figs = sorted(x.name for x in p["figures"].glob("*.png"))
    check("L4.18 exactly 1 figure, manifest matches, referenced",
          figs == [FIGURE_NAME] == ev["figure_inventory"] and FIGURE_NAME in md, str(figs))
    pv = ev["provenance"]
    fields = ("build_date", "label", "raw_integrity", "raw_files", "script_sha256",
              "common_module_sha256", "dictionary_sha256", "python", "pandas", "numpy",
              "matplotlib", "input_manifest", "output_manifest", "deterministic_build")
    check("L4.19 artifact-level provenance",
          all(pv.get(f) for f in fields) and len(pv["raw_files"]) == len(RAW_FILE_SPECS)
          and pv["script_sha256"] == sha256_of(Path(__file__).resolve()))
    check("L4.20 common module unchanged",
          sha256_of(Path(kc.__file__).resolve()) == FROZEN_COMMON_MODULE_SHA256
          == pv["common_module_sha256"])
    # A trailing period is sentence punctuation unless a digit follows it.
    vn_style = re.findall(r"(?<![\w.])\d{1,3}(?:\.\d{3})+(?!\w|\.\d)", md)
    en_needed = [fmt_int(RAW_FILE_SPECS[BB].rows), fmt_int(v365["op1_total"]["value"])]
    check("L4.21 English number format",
          not vn_style and all(x in md for x in en_needed), f"vn_style={vn_style[:5]}")

    counts = {s: sum(1 for _, st, _ in results if st == s) for s in (PASS, FAIL, NA)}
    for gid, state, detail in results:
        print(f"  {state:<14} {gid}" + (f"   [{detail}]" if detail else ""))
    print(f"\nPASS {counts[PASS]} · FAIL {counts[FAIL]} · NOT_APPLICABLE {counts[NA]} "
          f"({len(results)} gate executions; 57 gates defined)")
    return 1 if counts[FAIL] or len(results) != 57 else 0


def main() -> int:
    ap = argparse.ArgumentParser(description="STEP 1.6 - temporal semantics")
    ap.add_argument("mode", choices=["build", "validate"])
    ap.add_argument("--out-dir", type=Path, default=None)
    ns = ap.parse_args()
    if ns.mode == "build":
        build(ns.out_dir)
        return 0
    return validate(ns.out_dir)


if __name__ == "__main__":
    raise SystemExit(main())
