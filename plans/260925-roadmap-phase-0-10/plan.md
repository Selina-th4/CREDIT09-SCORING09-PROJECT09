# Lộ trình dự án — PHASE 0 đến PHASE 11

**Dự án:** CREDIT09-SCORING09-PROJECT09
**Ngày lập:** 2026-09-25
**Trạng thái:** PHASE 1 đang thực hiện · Cập nhật 2026-09-27: bổ sung DEC-049 → DEC-058

## Quy ước

Phân cấp: **PHASE → STEP → PHA**. Tài liệu này chỉ mô tả **mức PHASE**: mục tiêu, nội dung,
đầu ra và tiêu chí hoàn thành. Chi tiết STEP của từng PHASE sẽ lập riêng ngay trước khi bắt
đầu PHASE đó, và phải được Owner duyệt.

Mỗi PHASE kết thúc bằng báo cáo và chờ Owner duyệt. Không tự nhảy PHASE.

## Nguồn tham chiếu

| Nguồn | Dùng để làm gì |
|---|---|
| `/Users/tranhien/credit-scoring-project` | Kỷ luật tài liệu, hợp đồng API, thiết kế What-if |
| `/Users/tranhien/Downloads/credit_scoring` | Kiến trúc `src/`, scorecard PDO, hiệu chuẩn, hợp đồng feature |
| Phản hồi giảng viên (2026-09-24, 2026-09-25) | Bổ sung chỉ số, tune model, so sánh baseline, khảo sát tài liệu ngành |
| Lessmann et al. (2015), EJOR | Khung 6 chỉ số / 3 nhóm cho đánh giá scorecard |

## Phạm vi dữ liệu

8/10 file của bộ Home Credit Default Risk. 7 bảng sinh feature, tổng **58,4 triệu dòng**.
Không dùng `application_test.csv` (thiếu `TARGET`) và `sample_submission.csv`.

---

## Tổng quan 12 PHASE

| PHASE | Tên | Mục tiêu một câu |
|---|---|---|
| 0 | Khởi tạo và khóa phạm vi | Dựng nền kỹ thuật và chốt dự án làm gì |
| 1 | Khảo sát dữ liệu và nghiệp vụ | Hiểu 7 bảng trước khi động vào chúng |
| 2 | Feature engineering và kiểm định dữ liệu | Biến 58,4 triệu dòng thành một bảng feature sạch, đã niêm phong Holdout |
| 3 | Huấn luyện và tinh chỉnh mô hình | Tạo ra các ứng viên model tốt nhất có thể |
| 4 | Đánh giá, hiệu chuẩn và đối chuẩn ngành | Chứng minh model tốt, bằng chỉ số ngành và bằng thống kê |
| 5 | Giải thích mô hình | Nói được vì sao model quyết định như vậy |
| 6 | Tầng nghiệp vụ | Biến xác suất thành điểm, bậc rủi ro và hạn mức |
| 7 | What-if Analysis | Cho phép thử tình huống giả định |
| 8 | Backend FastAPI | Đưa toàn bộ logic ra sau một API ổn định |
| 9 | Frontend Next.js | Giao diện cho người đánh giá rủi ro |
| 10 | Tích hợp và kiểm thử hệ thống | Chứng minh hệ thống chạy đúng đầu-cuối |
| 11 | Fairness, hạn chế và báo cáo | Hoàn thiện đồ án tốt nghiệp |

---

## PHASE 0 — Khởi tạo và khóa phạm vi

**Mục tiêu:** dựng nền kỹ thuật tái lập được, và chốt dự án làm gì trước khi viết dòng code
xử lý dữ liệu nào.

**Nội dung chính**

- Khởi tạo repo, git, `.gitignore`
- Cấu trúc thư mục dự án
- Môi trường Python 3.12, ghim exact version toàn bộ dependency
- Nạp dữ liệu thô, tính checksum, kiểm tra toàn vẹn 8 file
- Khóa phạm vi: bài toán, mục tiêu, dữ liệu dùng và không dùng, sản phẩm cuối, disclaimer mô phỏng
- Khởi tạo nhật ký quyết định

**Đầu ra:** repo chạy được · `requirements.txt` ghim chính xác · `data/raw/CHECKSUMS.txt` ·
tài liệu phạm vi · nhật ký quyết định

**Tiêu chí hoàn thành:** môi trường cài lại từ đầu trên máy khác cho kết quả giống hệt;
checksum 8 file khớp; phạm vi đã ghi thành văn bản.

---

## PHASE 1 — Khảo sát dữ liệu và nghiệp vụ

**Mục tiêu:** hiểu cấu trúc, ý nghĩa nghiệp vụ và chất lượng của cả 7 bảng — đặc biệt 3 bảng
chưa từng được khảo sát — trước khi thiết kế feature.

**Nội dung chính**

- Sinh từ điển dữ liệu từ `HomeCredit_columns_description.csv` (219 mô tả chính thức)
- EDA `application_train`: biến mục tiêu, mức mất cân bằng, phân bố, missing, anomaly
- EDA 6 bảng phụ, trong đó `bureau_balance`, `POS_CASH_balance`, `credit_card_balance` là mới
- Phân tích quan hệ khóa giữa các bảng và độ phủ khách hàng của từng bảng

**Đầu ra:** `docs/tu-dien-du-lieu.md` · báo cáo EDA từng bảng · bảng độ phủ khách hàng

**Tiêu chí hoàn thành:** mỗi bảng có báo cáo nêu rõ khóa, hạt dữ liệu, số dòng, missing, và
ý nghĩa nghiệp vụ của các cột quan trọng. Bảng độ phủ là đầu vào bắt buộc cho PHASE 2.

---

## PHASE 2 — Feature engineering và kiểm định dữ liệu

**Mục tiêu:** biến 58,4 triệu dòng trên 7 bảng thành một bảng feature cấp khách hàng, sạch,
có hợp đồng, đã kiểm định rò rỉ, và đã niêm phong Holdout.

**Nội dung chính**

- Làm sạch `application_train`; tách `CODE_GENDER` khỏi feature set, giữ riêng cho fairness audit
- Tổng hợp `bureau_balance` theo **hai tầng**: tháng → khoản vay → khách hàng
- Tổng hợp `previous_application`, `installments_payments`, `POS_CASH_balance`, `credit_card_balance`
- Ghép feature table, bổ sung feature nghiệp vụ
- Lập **hợp đồng feature**: thứ tự cột, dtype, mức hạng mục, ngưỡng clip, **nguồn gốc (gốc / phái sinh)** và **được phép sửa trong What-if** (DEC-053)
- Chuyển dữ liệu thô sang Parquet để tổng hợp các bảng lớn theo từng bước
- Feature "có / không có lịch sử" cho từng bảng phụ
- Kiểm kê chất lượng dữ liệu, chốt chiến lược missing, xử lý anomaly
- **Cổng đếm feature coverage** cho từng nhánh tiền xử lý
- **Audit rò rỉ dữ liệu**
- Tách Holdout 20%, gán 5 fold trên Development, **niêm phong Holdout bằng code**: hash ID, hàm nạp từ chối khi chưa mở niêm phong, log mỗi lần mở (DEC-054)
- Xác nhận ngưỡng cảnh báo rò rỉ trên baseline, giá trị khởi đầu 0,82 (DEC-051)

**Đầu ra:** `data/processed/feature_table.parquet` · `artifacts/feature_contract.json` ·
`splits.json` · báo cáo kiểm định dữ liệu

**Tiêu chí hoàn thành**

- Mỗi feature có ghi nhận: nguồn, công thức, ý nghĩa nghiệp vụ, đánh giá rò rỉ
- Số predictor vào từng nhánh tiền xử lý **khớp** tổng số feature; mọi chênh lệch giải thích được từng cột
- Holdout được niêm phong, chỉ mở đúng một lần ở PHASE 4

> **Cổng feature coverage là bắt buộc.** Dự án cũ từng để 77 predictor rơi khỏi nhánh tuyến
> tính do cấu hình `remainder="drop"` mà không ai phát hiện cho tới khi audit. Lần này biến
> thành phép đếm đối chiếu bắt buộc.

---

## PHASE 3 — Huấn luyện và tinh chỉnh mô hình

**Mục tiêu:** tạo ra các ứng viên model tốt nhất có thể trên Development, **chưa kết luận**
model nào thắng.

**Nội dung chính**

- Pipeline tiền xử lý hai nhánh: tuyến tính và cây, fit **bên trong từng fold-train**
- Huấn luyện 5 model trên cùng split, cùng seed, cùng protocol
- Tinh chỉnh siêu tham số bằng Optuna trên Development CV
- Thí nghiệm mất cân bằng lớp: baseline, `scale_pos_weight`, oversampling, undersampling
- **Ablation 4 bảng → 7 bảng** để đo đóng góp của dữ liệu mới
- **Ablation bỏ `EXT_SOURCE_1/2/3`** (DEC-057)
- Mọi bước học từ dữ liệu — kể cả chia khoảng WOE, IV, chọn feature — fit trong fold-train
- Sau thí nghiệm mất cân bằng lớp: hiệu chuẩn lại trước khi so sánh

**Danh sách model (đã chốt)**

| # | Model | Vai trò |
|---|---|---|
| 1 | LR + WOE scorecard | Chuẩn ngành, minh bạch từ thiết kế |
| 2 | Logistic Regression | Baseline tuyến tính thuần |
| 3 | Random Forest | Baseline cây không boosting |
| 4 | XGBoost | Ứng viên chính |
| 5 | LightGBM | Ứng viên chính |

Không dùng CatBoost. Không dùng ensemble — lý do ghi trong model card.

**Đầu ra:** model đã huấn luyện · `best_params.json` · bảng kết quả ablation ·
bảng kết quả thí nghiệm mất cân bằng

**Tiêu chí hoàn thành:** mọi model chạy trên cùng dữ liệu, cùng split, cùng seed;
không có model nào chạm vào Holdout; tham số tuning được ghi lại đầy đủ.

> **Cổng an toàn rò rỉ:** AUC cao bất thường phải điều tra rò rỉ **trước khi** ghi nhận là
> thành công. Ngưỡng cụ thể cho phạm vi 7 bảng sẽ chốt ở đầu PHASE 3.

---

## PHASE 4 — Đánh giá, hiệu chuẩn và đối chuẩn ngành

**Mục tiêu:** chứng minh model tốt bằng **chỉ số mà ngành tín dụng thật sự dùng**, và bằng
kiểm định thống kê — không phải bằng một con số AUC đơn lẻ. Đây là PHASE trả lời trực tiếp
góp ý của giảng viên.

**Nội dung chính**

- Khảo sát tài liệu: ngành credit scoring dùng chỉ số nào, ngưỡng nào được coi là chấp nhận được
- Tính bộ chỉ số theo khung Lessmann et al. (2015), chia **3 nhóm**:

| Nhóm | Chỉ số |
|---|---|
| Đúng/sai của nhãn phân loại | PCC (accuracy), KS |
| Khả năng phân biệt | AUC, H-measure, partial Gini |
| Chất lượng xác suất | Brier |

- Bổ sung: PR-AUC, ECE, Gini, Log Loss, lift/gain theo decile
- **Hiệu chuẩn xác suất** — bắt buộc, vì điểm và hạn mức suy trực tiếp từ PD
- **Kiểm định thống kê**: khoảng tin cậy cho AUC, so sánh cặp giữa các model trên cùng fold
- Chọn model cuối theo **quy tắc công bố trước** (DEC-050), **Random Forest là mốc so sánh chính**
- Hiệu chuẩn: **Platt trước, Isotonic dự phòng**, fit trên dự đoán out-of-fold (DEC-052)
- Accuracy/precision/recall/F1 tại ngưỡng cắt chi phí FN:FP = 5:1, độ nhạy 3:1 và 10:1 (DEC-056)
- Model card theo cấu trúc kiểm định ECB: Jeffreys theo bậc, AUC kèm CI, AUC CV↔Holdout, Herfindahl
- **Mở Holdout đúng một lần**, đánh giá model cuối
- Viết model card

**Đầu ra:** `docs/khao-sat-chi-so-credit-scoring.md` có trích dẫn · bảng so sánh 5 model ×
đầy đủ chỉ số · `calibrator` · kết quả Holdout · `docs/model-card.md`

**Tiêu chí hoàn thành**

- Chênh lệch giữa các model được kiểm định thống kê; **chênh lệch nhỏ hơn độ lệch chuẩn CV
  không được gọi là cải thiện**
- Model cuối đạt **8 cổng chất lượng G1–G8** (DEC-049)
- Holdout chỉ được đọc đúng một lần, có ghi nhận

**Tài liệu trích dẫn:** Lessmann et al. (2015) EJOR · Hand (2009) *Machine Learning*
77(1):103–123 · Verbraken et al. (2014) EJOR 238(2) · Thomas, Edelman & Crook ·
Siddiqi · Řezáč & Řezáč · bảng xếp hạng Kaggle Home Credit (dải tham chiếu, có chú thích
khác biệt quần thể).

---

## PHASE 5 — Giải thích mô hình

**Mục tiêu:** nói được vì sao model đưa ra quyết định đó, ở cả cấp toàn cục lẫn từng khách hàng.

**Nội dung chính**

- Thiết lập SHAP, kiểm tra khả thi và tính cộng tính
- Giải thích toàn cục: xếp hạng độ quan trọng, biểu đồ tổng hợp
- Giải thích cục bộ cho từng khách hàng
- Gắn nhãn nghiệp vụ tiếng Việt cho feature, lấy từ từ điển dữ liệu của PHASE 1
- Đối chiếu SHAP với thẻ điểm WOE: **giải thích hậu kiểm** so với **minh bạch từ thiết kế**
- Quy đổi đóng góp SHAP ra điểm; tổng các lý do **bằng đúng điểm hiển thị** (DEC-052)
- **Reason codes**: 3–4 lý do chính kèm số điểm cho mỗi hồ sơ (DEC-057)
- *(Điểm cộng)* độ ổn định xếp hạng SHAP giữa các fold (DEC-057)

**Đầu ra:** artifact SHAP toàn cục và cục bộ · từ điển nhãn nghiệp vụ · báo cáo đối chiếu

**Tiêu chí hoàn thành:** kiểm tra cộng tính đạt ngưỡng; mọi feature hiển thị cho người dùng
đều có nhãn nghiệp vụ, không hiển thị tên cột kỹ thuật trần.

> Đối chiếu SHAP với WOE là điểm mạnh riêng của đồ án: một bên là mô hình phi tuyến giải
> thích hậu kiểm, một bên là thẻ điểm tuyến tính minh bạch từ đầu. So sánh hai cách được
> chính tài liệu ngành đặt ra.

---

## PHASE 6 — Tầng nghiệp vụ: điểm, bậc rủi ro, hạn mức

**Mục tiêu:** biến xác suất vỡ nợ thành ba đại lượng nghiệp vụ mà người đánh giá rủi ro dùng
được: điểm tín dụng, bậc rủi ro, hạn mức mô phỏng.

**Nội dung chính**

- Thiết kế công thức điểm theo chuẩn ngành: **log-odds scorecard với PDO và điểm neo**
- Tính điểm, kiểm tra phân bố, IQR, dải sử dụng thực tế
- Phân bậc rủi ro, **kiểm tra đơn điệu bad rate theo bậc**, tính lift
- Thiết kế và tính hạn mức mô phỏng
- Khóa toàn bộ hằng số vào artifact

**Đầu ra:** `src/scoring/` (hàm thuần) · `artifacts/score_bands.json` · báo cáo kiểm tra phân bố

**Tiêu chí hoàn thành**

- **Bad rate giảm đơn điệu theo bậc điểm.** Không đơn điệu nghĩa là thiết kế bậc sai, phải
  làm lại — không được bỏ qua
- Toàn bộ logic PD → điểm → bậc → hạn mức là **hàm thuần, không I/O**, có test ép nguyên tắc này
- Hằng số khai báo ở **một nơi duy nhất**

> Khác dự án cũ: dự án trước dùng công thức tự chế `A − B·raw_margin`. Lần này dùng phương
> pháp chuẩn ngành, trích dẫn được và bảo vệ trước hội đồng dễ hơn.

---

## PHASE 7 — What-if Analysis

**Mục tiêu:** cho phép người dùng thử tình huống giả định và thấy điểm, bậc, hạn mức thay đổi
ra sao — trong ranh giới an toàn đã định nghĩa.

**Nội dung chính**

- Thiết kế: trường nào được sửa, dải hợp lệ cứng, dải cảnh báo, quy tắc từ chối
- Triển khai engine What-if trên cùng `src/scoring/` của PHASE 6
- Chỉ sửa **trường đầu vào gốc**; feature phái sinh luôn tính lại bằng hàm của pipeline (DEC-053)
- Tính chênh lệch giữa kịch bản gốc và kịch bản giả định
- SHAP cho kịch bản giả định
- Bộ kiểm chứng và hợp đồng logic nghiệp vụ

**Đầu ra:** `src/explain/whatif.py` · hợp đồng logic nghiệp vụ · bộ test

**Tiêu chí hoàn thành:** mọi giá trị nhập vào ngoài dải hợp lệ đều bị từ chối với mã lý do rõ
ràng; What-if và tính toán gốc dùng **chung một** module scoring, không có logic sao chép.

---

## PHASE 8 — Backend API bằng FastAPI

**Mục tiêu:** đưa toàn bộ logic nghiệp vụ ra sau một API ổn định, có hợp đồng công khai.

**Nội dung chính**

- Thiết kế và khóa hợp đồng API: schema request/response, mã trạng thái, mã lỗi
- Bộ **test oracle**: giá trị kỳ vọng tính offline, độc lập với API
- Nạp model và artifact, kho hồ sơ khách hàng, dịch vụ dự đoán
- Endpoint đánh giá: điểm, bậc, hạn mức, SHAP, What-if, cảnh báo
- Kiểm tra tương đương giữa pipeline offline và API

**Đầu ra:** `src/api/` hoặc `backend/` · tài liệu hợp đồng API · bộ test

**Tiêu chí hoàn thành:** API và pipeline offline cho **kết quả trùng khớp** trên bộ hồ sơ
kiểm chứng; mọi mã lỗi đều có test.

---

## PHASE 9 — Frontend bằng Next.js

**Mục tiêu:** giao diện để người đánh giá rủi ro tra cứu hồ sơ, đọc kết quả, xem giải thích và
chạy What-if.

**Nội dung chính**

- Hợp đồng UI/UX: bố cục, thông điệp, trạng thái, responsive, accessibility
- Khởi tạo Next.js, ghim dependency, design system
- Tầng API proxy phía server
- Màn hình tra cứu và hiển thị kết quả
- Giao diện SHAP và What-if
- Trạng thái tải, lỗi, rỗng
- 3–5 hồ sơ demo chọn sẵn từ Holdout và video demo dự phòng

> **Đường cắt (DEC-058):** nếu đến 15/11/2026 chưa chốt model cuối, PHASE 9 chuyển sang Streamlit.

**Đầu ra:** `frontend/` · tài liệu hợp đồng UI/UX

**Tiêu chí hoàn thành**

- Frontend **không chứa logic nghiệp vụ**: không tính điểm, không tính hạn mức, không suy
  ra bậc rủi ro. Mọi giá trị nghiệp vụ đến từ API
- Không hiển thị stack trace, URL nội bộ hay chi tiết kỹ thuật cho người dùng

---

## PHASE 10 — Tích hợp và kiểm thử hệ thống

**Mục tiêu:** chứng minh hệ thống chạy đúng đầu-cuối, không chỉ từng phần chạy đúng.

**Nội dung chính**

- Kiểm thử đầu-cuối toàn luồng từ giao diện đến model
- Kiểm thử hiệu năng: thời gian phản hồi, thời gian khởi động nguội
- Kiểm tra nhất quán giữa pipeline offline và hệ thống đang chạy
- Đóng gói, script chạy một lệnh, triển khai local

**Đầu ra:** bộ test đầu-cuối · `scripts/run_pipeline.sh` · báo cáo tích hợp

**Tiêu chí hoàn thành:** toàn bộ test pass; chạy lại pipeline từ dữ liệu thô cho ra kết quả
tái lập được.

---

## PHASE 11 — Fairness, hạn chế và báo cáo tốt nghiệp

**Mục tiêu:** đánh giá hệ thống một cách trung thực, gồm cả mặt yếu, và hoàn thiện báo cáo.

**Nội dung chính**

- **Fairness audit** dùng `CODE_GENDER` đã tách từ PHASE 2
- Đánh giá hệ thống trên toàn bộ tiêu chí đã đặt từ PHASE 0
- Phân tích hạn chế đã biết
- Hoàn thiện model card
- Hoàn thiện báo cáo tốt nghiệp

**Đầu ra:** báo cáo fairness · `docs/model-card.md` hoàn chỉnh · báo cáo tốt nghiệp

**Tiêu chí hoàn thành:** model card liệt kê hạn chế đã biết một cách cụ thể, không viết chung
chung; mọi tuyên bố về hiệu năng đều truy ngược được về một artifact hoặc báo cáo.

---

## Nguyên tắc xuyên suốt

| # | Nguyên tắc |
|---|---|
| 1 | Dữ liệu thô là bất biến. Mọi dữ liệu đã xử lý phải sinh ra từ script chạy lại được |
| 2 | Holdout niêm phong từ PHASE 2, mở đúng một lần ở PHASE 4 |
| 3 | Hằng số nghiệp vụ khai báo ở một nơi duy nhất |
| 4 | `src/scoring/` là hàm thuần, không I/O |
| 5 | Hợp đồng feature là nguồn chân lý duy nhất cho cả huấn luyện lẫn phục vụ |
| 6 | Tài liệu phân biệt rõ: quan sát, metadata, suy luận, quyết định |
| 7 | Credit Score và hạn mức luôn được gọi là **mô phỏng**, không bao giờ là FICO hay điểm tín dụng chính thức |
| 8 | Không tự thêm công nghệ ngoài phạm vi đã duyệt |
| 9 | Mọi số liệu trong báo cáo sinh từ artifact, không gõ tay (DEC-055) |
| 10 | Cuối mỗi PHASE tự đánh giá theo `docs/tieu-chi-danh-gia-du-an.md` §6 |

## Điểm khác so với lộ trình tham chiếu

| Thay đổi | Lý do |
|---|---|
| Bỏ Phase 2.8 riêng, gộp vào PHASE 2 | Kiểm định dữ liệu là một phần của việc dựng feature table, không phải một giai đoạn độc lập |
| **Tách đánh giá thành PHASE 4 riêng** | Đây đúng là chỗ giảng viên chỉ ra vấn đề. Để lẫn trong phase model thì nó bị coi nhẹ |
| Gộp Credit Score và Credit Limit thành PHASE 6 | Cùng một tầng nghiệp vụ, cùng đọc một bộ hằng số, cùng nằm trong `src/scoring/` |
| Tách What-if thành PHASE 7 riêng | Khối lượng lớn: thiết kế dải hợp lệ, validation, SHAP kịch bản, hợp đồng logic |
| Chuyển SHAP xuống sau đánh giá | Chỉ giải thích model đã được chọn và hiệu chuẩn, không giải thích model còn chưa chốt |
| Thêm fairness audit vào PHASE 11 | Hai dự án cũ đều chuẩn bị dữ liệu cho việc này nhưng chưa làm |
