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

SCORE_PDO = None
SCORE_ANCHOR_SCORE = None
SCORE_ANCHOR_ODDS = None
SCORE_DECIMALS = None
SCORE_LOW = None
SCORE_HIGH = None
GRADE_COUNT = None
GRADE_QUANTILES = None
LIMIT_CAPS = None
LIMIT_MULTIPLES = None
LIMIT_INCOME_FIELD = None
LIMIT_NO_LIMIT_GRADES = None
LIMIT_UNIT = None
LIMIT_MISSING_INCOME = None
GRADE_MIN_COUNT = None
SCORE_CUT_POINTS = None
SCORE_MERGED_GRADE_MAP = None
LIMIT_MISSING_INCOME_AMOUNT = None
