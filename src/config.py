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
