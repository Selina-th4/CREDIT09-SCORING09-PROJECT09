"""Hằng số của dự án — nơi khai báo DUY NHẤT.

Nguyên tắc: không module nào được tự định nghĩa lại các hằng số ở đây, và không
notebook nào được gõ lại giá trị bằng tay. Mọi thay đổi giá trị phải đi qua file này.

Hằng số nghiệp vụ (PDO, điểm neo, số bậc rủi ro, tham số hạn mức...) sẽ được bổ sung
khi PHASE tương ứng chốt giá trị. Không khai báo trước giá trị chưa được quyết.
"""

from __future__ import annotations

# --------------------------------------------------------------------------
# Tái lập
# --------------------------------------------------------------------------

SEED = 42

# --------------------------------------------------------------------------
# Biến mục tiêu
# --------------------------------------------------------------------------

TARGET_COLUMN = "TARGET"
ID_COLUMN = "SK_ID_CURR"

# Lớp dương = 1 = khách hàng gặp khó khăn trả nợ. Xem mô tả chính thức trong
# HomeCredit_columns_description.csv.
POSITIVE_CLASS = 1

# --------------------------------------------------------------------------
# Phạm vi dữ liệu (Owner chốt 2026-09-25)
# --------------------------------------------------------------------------

# 7 bảng sinh feature. Tổng 58,4 triệu dòng.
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

# Cột nhạy cảm: tách khỏi feature set ở PHASE 2, chỉ dùng cho fairness audit ở PHASE 11.
FAIRNESS_ONLY_COLUMNS = ("CODE_GENDER",)

# --------------------------------------------------------------------------
# Chưa chốt — điền khi PHASE tương ứng quyết định
# --------------------------------------------------------------------------
#
#   PHASE 2   HOLDOUT_RATIO, N_FOLDS
#   PHASE 3   ngân sách tuning Optuna, ngưỡng cảnh báo rò rỉ
#   PHASE 4   metric mục tiêu chọn model, ngưỡng chấp nhận hiệu chuẩn
#   PHASE 6   PDO, ANCHOR_SCORE, ANCHOR_ODDS, SCORE_MIN, SCORE_MAX,
#             số bậc rủi ro, tham số công thức hạn mức
#   PHASE 7   trường được sửa trong What-if, dải hợp lệ cứng, dải cảnh báo
#
# Không khai báo sẵn giá trị phỏng đoán cho các hằng số trên.
