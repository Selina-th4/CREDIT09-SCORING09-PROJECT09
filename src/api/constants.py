"""Constants of the API: version, prefix, address, statuses, API-layer and start codes, demo profiles, the OpenAPI
request schema and examples, and the code list served by /codes, each code with its class, HTTP status, side,
message key and test kind."""

from __future__ import annotations

from src.explain import locked_model, whatif
from src.pipeline import demo_profiles, display_labels, scoring_runs, whatif_runs

API_VERSION = "v1"
PREFIX = "/api/v1"
HOST = "127.0.0.1"
PORT = 8000

READY, NOT_READY, EVALUATED, REFUSED, ERROR = "ready", "not-ready", "evaluated", "refused", "error"

REQUEST_MALFORMED = "request-malformed"
APPLICATION_NOT_FOUND = "application-not-found"
SERVICE_NOT_READY = "service-not-ready"
INTERNAL_ERROR = "internal-error"
PATH_NOT_FOUND = "path-not-found"
METHOD_NOT_ALLOWED = "method-not-allowed"
START_CHECK_FAILED = "start-check-failed"
# The same strings as the preflight of the What-if check run.
MERGED_GRADES_NOT_EXPECTED = "merged-grades-not-expected"
TAU_TOKEN_MISSING = "tau-token-missing"

# Identifier, display name and fixture base of each served profile.
PROFILES = (
    ("demo-a", "Hồ sơ minh hoạ A", demo_profiles.B1),
    ("demo-b", "Hồ sơ minh hoạ B", demo_profiles.B2),
    ("demo-c", "Hồ sơ minh hoạ C", demo_profiles.B3),
)
CREDIT_FIELD, GOODS_FIELD = "AMT_CREDIT", "AMT_GOODS_PRICE"
COMPARISON_FIELDS = (CREDIT_FIELD, GOODS_FIELD)

NEVER_EDITABLE = (
    ("the key and the label", whatif.FIELD_NOT_A_PREDICTOR),
    ("the fairness-only columns", whatif.FIELD_NOT_A_PREDICTOR),
    ("the predictors of the history blocks, with their has-history and missing flags", whatif.FIELD_NOT_EDITABLE),
    ("every derived or engineered predictor", whatif.FIELD_NOT_EDITABLE),
    ("external scores, age and other personal attributes, region ratings, document and contact flags, building "
     "statistics", whatif.FIELD_NOT_EDITABLE),
    ("the credit amount and the goods price, shown for comparison only", whatif.FIELD_NOT_EDITABLE),
)

# The request body of the What-if endpoint and the examples of the API contract, for the OpenAPI page only.
WHATIF_REQUEST_SCHEMA = {
    "type": "object", "required": ["edits"], "additionalProperties": False,
    "properties": {"edits": {"type": "array", "items": {
        "type": "object", "required": ["field", "value"], "additionalProperties": False,
        "properties": {"field": {"type": "string"}, "value": {}}}}},
}
WHATIF_REQUEST_EXAMPLE = {"edits": [{"field": "AMT_INCOME_TOTAL",
                                     "value": "<form: lower end of W-2 of AMT_INCOME_TOTAL>"}]}
_LABELS_EXAMPLE = {"label_en": "<docs/business-labels.md>", "label_mark": "official",
                   "label_vi": "<docs/business-labels-vi.md>", "label_vi_short": "<docs/business-labels-vi.md>"}
ASSESSMENT_EXAMPLE = {
    "api_version": API_VERSION, "simulated": True, "statement": whatif.STATEMENT, "status": EVALUATED,
    "refusals": [], "warnings": [],
    "result": {"score": "<value>", "shown_score": "<value>", "decimals": "<cell C-4>", "clipped": False,
               "approximate": False, "grade": "<G-code>",
               "grade_info": {"code": "<G-code>", "name_vi": "<docs/business-labels-vi.md>", "rank": "<rank>",
                              "count": "<cell C-6>"},
               "limit": "<value>", "limit_excluded": False,
               "reason_codes": [{"feature": "<source feature>", "direction": "lowers risk", "points": "<value>",
                                 **_LABELS_EXAMPLE}],
               "start_points": "<value>", "other_points": "<value>",
               "editable_points": [{"field": "AMT_INCOME_TOTAL", "points": "<value>", **_LABELS_EXAMPLE}]},
}

INPUT, BASE_ROW, DEVELOPMENT, EVALUATION, WARNING, API_LAYER, START = (
    "input", "base row", "base row, Development", "evaluation", "warning", "API layer", "start")
NO_SIDE, EITHER_SIDE, BASE_SIDE = "none", "base or scenario", "base"
API_TEST, ENGINE_TEST, NOT_REACHABLE = "api-test", "engine-test", "not-reachable"

_REFUSAL_TESTS = {
    whatif.VALUE_NOT_INTEGER: NOT_REACHABLE, whatif.LEVEL_NOT_ALLOWED: NOT_REACHABLE,
    whatif.BASE_ROW_MALFORMED: NOT_REACHABLE, whatif.PREDICTOR_COLUMN_MISSING: NOT_REACHABLE,
    whatif.BASE_ROW_NOT_DEVELOPMENT: NOT_REACHABLE, whatif.MODEL_NOT_LOCKED: NOT_REACHABLE,
}
_REFUSAL_CLASSES = {
    whatif.BASE_ROW_MALFORMED: BASE_ROW, whatif.PREDICTOR_COLUMN_MISSING: BASE_ROW,
    whatif.BASE_ROW_NOT_DEVELOPMENT: DEVELOPMENT, whatif.RESIDUAL_ABOVE_TAU: EVALUATION,
    whatif.PRODUCTION_VALUE_NOT_FINITE: EVALUATION, whatif.MODEL_NOT_LOCKED: EVALUATION,
}
_SIDES = {whatif.RESIDUAL_ABOVE_TAU: EITHER_SIDE, whatif.PRODUCTION_VALUE_NOT_FINITE: EITHER_SIDE,
          whatif.MODEL_NOT_LOCKED: BASE_SIDE}
_WARNINGS = (
    (whatif.OUTSIDE_WARNING_RANGE, NO_SIDE, API_TEST), (whatif.BEYOND_MODEL_CLIP, NO_SIDE, NOT_REACHABLE),
    ("cross-field-annuity-above-credit", NO_SIDE, API_TEST), (whatif.SCORE_CLIPPED, EITHER_SIDE, API_TEST),
    (whatif.LIMIT_EXCLUDED, NO_SIDE, API_TEST), (whatif.NO_CHANGE, NO_SIDE, API_TEST),
)
# Cells C-1 to C-14 of the scorecard and the What-if cells in the order the token checks name them.
_C_CELLS = tuple(f"C-{number}" for number in range(1, 15))
_W_CELLS = tuple(dict.fromkeys(whatif_runs.CONFIG_NAMES[key][1] for key in whatif_runs.CONFIG_NAMES))
_EVALUATION_REASONS = (
    "contribution-shape-differs", "schema-length-differs-from-the-contributions", "column-without-source",
    "platt-slope-not-positive", "k-malformed", "contributions-differ-from-the-names",
    "name-not-in-the-feature-name-record", "cells-malformed", *(f"cell-{cell}-unset" for cell in _C_CELLS),
    "pdo-not-positive", "anchor-score-not-finite",
    "anchor-odds-not-positive", "decimals-malformed", "score-range-malformed", "income-field-malformed",
    "limit-unit-not-positive", "missing-income-rule-malformed", "missing-income-amount-malformed",
    "missing-income-amount-without-fixed-rule", "grade-count-malformed", "quantiles-length-or-type-malformed",
    "quantiles-outside-the-open-interval", "quantiles-not-increasing", "minimum-grade-count-malformed",
    "caps-malformed", "multiples-malformed", "no-limit-grades-malformed", "cut-points-differ-from-the-grade-count",
    "rows-differ-in-length", "cut-points-malformed", "cut-points-equal-or-decreasing", "log-odds-not-finite",
    "contribution-not-finite", "chosen-feature-repeated", "score-not-finite", "grades-malformed",
    "per-grade-cells-differ-in-length", "income-malformed", "income-differs-from-the-grades",
    "predictor-lists-missing", "excluded-column-among-predictors", "forest-clipping-bound-missing",
)
# Evaluation reasons the service cannot reach: the start always builds the cell object, and a booster has a
# margin, so it needs no forest clipping bound.
_EVALUATION_TESTS = {"cells-malformed": NOT_REACHABLE, "forest-clipping-bound-missing": NOT_REACHABLE}
_API_LAYER = (
    (REQUEST_MALFORMED, 400), (APPLICATION_NOT_FOUND, 404), (SERVICE_NOT_READY, 503), (INTERNAL_ERROR, 500),
    (PATH_NOT_FOUND, 404), (METHOD_NOT_ALLOWED, 405),
)


def _dashed(names, suffix) -> list:
    # The token readers of PHASE 6 and PHASE 7 name a token by its key with dashes for underscores.
    return [f"{name.replace('_', '-')}-token-{suffix}" for name in names]


_START = (
    "uncommitted-change", "git-command-failed", "head-moved", "malformed-contract",
    "protocol-register-row-missing-or-malformed", "phase6-protocol-differs-from-the-register",
    *_dashed(scoring_runs.TOKENS, "malformed-or-repeated"),
    *_dashed((scoring_runs.SCORE_CELLS, scoring_runs.GRADE_CELLS, scoring_runs.LIMIT_CELLS), "missing"),
    *(f"cell-{cell}-differs" for cell in _C_CELLS),
    "cut-points-unset", "cut-points-token-missing", "cut-points-differ", "merged-grade-map-differs",
    MERGED_GRADES_NOT_EXPECTED,
    *(f"{name}-token-missing-or-malformed" for name in locked_model.REQUIRED),
    *(f"{name}-token-malformed-or-repeated" for name in (locked_model.TAU, locked_model.GLOBAL_ROWS)),
    "phase5-protocol-differs-from-the-register", TAU_TOKEN_MISSING,
    "phase7-protocol-differs-from-the-register", *_dashed(whatif_runs.TOKENS, "malformed-or-repeated"),
    *_dashed(whatif_runs.REQUIRED, "missing"), *(f"cell-{cell}-unset" for cell in _W_CELLS),
    *(f"cell-{cell}-differs" for cell in _W_CELLS), "range-ends-token-missing", "range-ends-token-differs",
    "engine-codes-differ-from-W-7",
    "lock-row-missing-or-not-approved", "locked-entry-differs", "phase4-protocol-differs-from-the-lock-row",
    "refit-manifest-missing", "refit-manifest-differs", "refit-manifest-malformed",
    "refit-manifest-does-not-list-the-model-alone", "refit-missing", "calibrator-missing", "refit-differs",
    "refit-malformed", "calibrator-differs", "platt-not-converged",
    "whatif-cells-malformed", "cell-W-1-malformed", "cell-W-1-field-not-a-predictor", "cell-W-3-malformed",
    "cell-W-2-malformed", "cell-W-4-malformed", "cell-W-4-outside-W-2", "cell-end-not-allowed-by-W-3",
    "cell-W-5-malformed", "cell-W-6-malformed", "feature-contract-malformed",
    "editable-field-not-an-identity-predictor", "predictor-derived-from-an-editable-field",
    display_labels.DIFFERS_FROM_TOKEN, display_labels.FEATURES_DIFFER, display_labels.GRADES_DIFFER,
    demo_profiles.ENTRY_MISSING, demo_profiles.ENTRY_OTHER_CLASS, demo_profiles.ROLES_MALFORMED,
    demo_profiles.CONDITION_NOT_MET, START_CHECK_FAILED,
)
# The start reasons a PHASE 8 test reaches, and the one the start cannot produce: it always builds the cell object.
_START_API_TESTS = {
    "uncommitted-change", MERGED_GRADES_NOT_EXPECTED, TAU_TOKEN_MISSING, display_labels.DIFFERS_FROM_TOKEN,
    display_labels.FEATURES_DIFFER, display_labels.GRADES_DIFFER, demo_profiles.ENTRY_MISSING,
    demo_profiles.ENTRY_OTHER_CLASS, demo_profiles.ROLES_MALFORMED, demo_profiles.CONDITION_NOT_MET,
    START_CHECK_FAILED,
}
_START_NOT_REACHABLE = {"whatif-cells-malformed"}


def _record(code, kind, status, side, test) -> dict:
    return {"code": code, "class": kind, "http_status": status, "side": side, "message_key": code, "test": test}


def _start_test(code) -> str:
    if code in _START_API_TESTS:
        return API_TEST
    return NOT_REACHABLE if code in _START_NOT_REACHABLE else ENGINE_TEST


def _code_list() -> tuple:
    codes = [_record(code, _REFUSAL_CLASSES.get(code, INPUT),
                     None if code == whatif.BASE_ROW_NOT_DEVELOPMENT else 422, _SIDES.get(code, NO_SIDE),
                     _REFUSAL_TESTS.get(code, API_TEST)) for code in whatif.REFUSAL_CODES]
    codes += [_record(code, WARNING, 200, side, test) for code, side, test in _WARNINGS]
    codes += [_record(code, EVALUATION, 422, EITHER_SIDE, _EVALUATION_TESTS.get(code, ENGINE_TEST))
              for code in _EVALUATION_REASONS]
    codes += [_record(code, API_LAYER, status, NO_SIDE, API_TEST) for code, status in _API_LAYER]
    codes += [_record(code, START, 503, NO_SIDE, _start_test(code)) for code in _START]
    return tuple(codes)


# The enumerated code list served by /codes, each code with its class, HTTP status, side use, message key and test.
CODES = _code_list()
