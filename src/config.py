from __future__ import annotations

# Tái lập

SEED = 42

# Biến mục tiêu

TARGET_COLUMN = "TARGET"
ID_COLUMN = "SK_ID_CURR"

# Lớp dương = 1 = khách hàng gặp khó khăn trả nợ. Xem mô tả chính thức trong
# HomeCredit_columns_description.csv.
POSITIVE_CLASS = 1

# Phạm vi dữ liệu

APPLICATION_TABLE = "application_train.csv"

AUXILIARY_TABLES = (
    "bureau.csv",
    "bureau_balance.csv",
    "previous_application.csv",
    "installments_payments.csv",
    "POS_CASH_balance.csv",
    "credit_card_balance.csv",
)

# Từ điển dữ liệu chính thức của Home Credit, 219 mô tả cột.
COLUMNS_DESCRIPTION_TABLE = "HomeCredit_columns_description.csv"

# Toàn bộ file bắt buộc phải có trong data/raw.
REQUIRED_RAW_FILES = (
    APPLICATION_TABLE,
    *AUXILIARY_TABLES,
    COLUMNS_DESCRIPTION_TABLE,
)

# KHÔNG dùng. application_test.csv thiếu cột TARGET nên không dùng để huấn luyện
# hay đánh giá được; sample_submission.csv chỉ phục vụ file test đã loại.
EXCLUDED_RAW_FILES = (
    "application_test.csv",
    "sample_submission.csv",
)

# Cột nhạy cảm: tách khỏi feature set, chỉ dùng cho fairness audit.
FAIRNESS_ONLY_COLUMNS = ("CODE_GENDER",)

# Tách dữ liệu và cross-validation

# Holdout độc lập 20%, Development 80%.
HOLDOUT_RATIO = 0.20

# Stratified Cross-Validation trên Development.
N_FOLDS = 5

# Simulated scorecard, risk grades and credit limit. None means unset; every reader refuses an unset value.

SCORE_PDO = 20
SCORE_ANCHOR_SCORE = 600
SCORE_ANCHOR_ODDS = 50
SCORE_DECIMALS = 0
SCORE_LOW = 300
SCORE_HIGH = 850
GRADE_COUNT = 7
GRADE_QUANTILES = (0.142857, 0.285714, 0.428571, 0.571429, 0.714286, 0.857143)
LIMIT_CAPS = (0, 50000, 100000, 200000, 300000, 450000, 600000)
LIMIT_MULTIPLES = (0, 0.5, 1, 1.5, 2, 3, 4)
LIMIT_INCOME_FIELD = "AMT_INCOME_TOTAL"
LIMIT_NO_LIMIT_GRADES = ("G1",)
LIMIT_UNIT = 1000
LIMIT_MISSING_INCOME = "zero"
GRADE_MIN_COUNT = 4
SCORE_CUT_POINTS = (536.6902752115793, 554.3131182291032, 567.4082716527465, 578.90242502607, 590.4781248479853, 604.6537747712711)
SCORE_MERGED_GRADE_MAP = None
LIMIT_MISSING_INCOME_AMOUNT = None

# What-if cells: literals only, each compared with its token before use.
WHATIF_EDITABLE_FIELDS = ("AMT_INCOME_TOTAL", "AMT_ANNUITY")
# "integer" False allows decimals; sign "positive" requires a value greater than 0.
WHATIF_STRUCTURAL_RULES = {
    "AMT_INCOME_TOTAL": {"integer": False, "sign": "positive"},
    "AMT_ANNUITY": {"integer": False, "sign": "positive"},
}
# No editable field is categorical.
WHATIF_ALLOWED_LEVELS = {}
# Warning range per field: quantiles of the non-missing values at the two levels
# (numpy method name), lower end rounded down and upper end rounded up to the digits.
WHATIF_WARNING_RANGE_RULE = {
    "lower_level": 0.05,
    "upper_level": 0.95,
    "significant_digits": 3,
    "quantile_method": "linear",
}
# Hard range per field: warning lower end divided by lower_factor and upper end
# multiplied by upper_factor, each rounded outward to the digits.
WHATIF_HARD_RANGE_RULE = {
    "lower_factor": 2,
    "upper_factor": 2,
    "significant_digits": 3,
}
# Cross-field warnings: the edited field above the base-row field warns, never refuses.
WHATIF_CROSS_FIELD_RULES = {
    "annuity-above-credit": {"edited_field": "AMT_ANNUITY", "base_field": "AMT_CREDIT"},
}
# Refusal codes; the reasons returned by assess pass through unchanged and are not listed.
WHATIF_REFUSAL_CODES = (
    "scenario-malformed",
    "field-unknown",
    "field-duplicated",
    "field-not-a-predictor",
    "field-not-editable",
    "value-type-malformed",
    "value-not-finite",
    "value-not-integer",
    "value-sign-not-allowed",
    "value-missing-not-allowed",
    "value-below-hard-range",
    "value-above-hard-range",
    "level-not-allowed",
    "base-row-malformed",
    "predictor-column-missing",
    "base-row-not-development",
    "residual-above-tau",
    "production-value-not-finite",
    "model-not-loaded-through-the-locked-loader",
)
WHATIF_WARNING_CODES = (
    "value-outside-warning-range",
    "value-beyond-model-clip",
    "cross-field-annuity-above-credit",
    "score-clipped",
    "limit-excluded",
    "no-change",
)

WHATIF_WARNING_RANGES = {
    "AMT_INCOME_TOTAL": (67500.0, 338000.0),
    "AMT_ANNUITY": (9000.0, 53400.0),
}
WHATIF_HARD_RANGES = {
    "AMT_INCOME_TOTAL": (33700.0, 676000.0),
    "AMT_ANNUITY": (4500.0, 107000.0),
}
WHATIF_CHECK_ROW_CHOICE = {
    "run_id": 'step73-whatif-check-01',
    "percentiles": (10.0, 50.0, 90.0),
    "method": 'linear',
    "tie": 'first-in-split-record-order',
    "rows": 'identity-edit-passes-the-field-checks',
}
