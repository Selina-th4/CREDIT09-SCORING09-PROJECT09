# CRECIT09-SCORING09-PROJECT09

Hệ thống chấm điểm tín dụng khách hàng cá nhân bằng Machine Learning, kết hợp mô hình giải
thích và dashboard hỗ trợ đánh giá rủi ro. Đồ án tốt nghiệp Data Science / AI.

> **Hệ thống mô phỏng phục vụ nghiên cứu học tập.** Credit Score 300–850 và hạn mức tín dụng
> trong dự án này là **thang đo mô phỏng**, không phải FICO Score, không phải điểm tín dụng
> hay chính sách tín dụng chính thức của bất kỳ ngân hàng hoặc tổ chức nào.

## Trạng thái

**PHASE 0 — Khởi tạo và khóa phạm vi.** Đang thực hiện STEP 0.1.

## Dữ liệu

Bộ dữ liệu Home Credit Default Risk (Kaggle). Dự án dùng **8/10 file**:

| File | Dòng | Vai trò |
|---|---:|---|
| `application_train.csv` | 307.511 | Bảng gốc, có nhãn `TARGET` |
| `bureau.csv` | 1.716.428 | Sinh feature |
| `bureau_balance.csv` | 27.299.925 | Sinh feature (tổng hợp 2 tầng) |
| `previous_application.csv` | 1.670.214 | Sinh feature |
| `installments_payments.csv` | 13.605.401 | Sinh feature |
| `POS_CASH_balance.csv` | 10.001.358 | Sinh feature |
| `credit_card_balance.csv` | 3.840.312 | Sinh feature |
| `HomeCredit_columns_description.csv` | 219 | Từ điển dữ liệu chính thức |

Không dùng: `application_test.csv` (thiếu cột `TARGET`) và `sample_submission.csv`
(chỉ phục vụ file test đã loại).

Tổng cộng **58,4 triệu dòng** trên 7 bảng sinh feature.

## Lộ trình

| PHASE | Nội dung |
|---|---|
| 0 | Khởi tạo, khóa phạm vi, môi trường |
| 1 | EDA 7 bảng, từ điển dữ liệu |
| 2 | Làm sạch `application`, thiết kế feature |
| 3 | Tổng hợp 6 bảng phụ |
| 4 | Feature table, hợp đồng feature, split |
| 5 | Phát triển model, tuning, xử lý mất cân bằng |
| 6 | Hiệu chuẩn, đánh giá theo chuẩn ngành |
| 7 | Scorecard, phân bậc rủi ro, hạn mức mô phỏng |
| 8 | SHAP, WOE, What-if |
| 9 | Sản phẩm (API / giao diện) |
| 10 | Kiểm thử, tài liệu, báo cáo |

## Môi trường

Python 3.12 (ghim có chủ đích: thư viện `shap` dễ vỡ với `pandas`/`numpy` phiên bản mới).
