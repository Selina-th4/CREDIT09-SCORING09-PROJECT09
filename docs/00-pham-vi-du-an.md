# Phạm vi dự án

**Dự án:** CREDIT09-SCORING09-PROJECT09
**Ngày khóa phạm vi:** 2026-09-25 (STEP 0.5)
**Trạng thái:** PHASE 0 đang thực hiện

Tài liệu này là văn bản gốc về *dự án làm gì và không làm gì*. Mọi thay đổi phạm vi về
sau phải cập nhật vào đây và ghi lý do trong [nhật ký quyết định](quyet-dinh-da-chot.md).

## Quy ước nhãn

| Nhãn | Nghĩa |
|---|---|
| **[QUYẾT ĐỊNH]** | Đã được Owner chốt, không tự đổi |
| **[QUAN SÁT]** | Số liệu đo trực tiếp từ dữ liệu, có thể kiểm chứng lại |
| **[METADATA]** | Trích từ tài liệu gốc của Home Credit |
| **[SUY LUẬN]** | Diễn giải, có thể sai |
| **[CHƯA CHỐT]** | Còn mở, sẽ quyết ở PHASE ghi kèm |

---

## 1. Bài toán và mục tiêu

**Đề tài:** Xây dựng hệ thống chấm điểm tín dụng khách hàng cá nhân bằng Machine Learning,
kết hợp mô hình giải thích và dashboard hỗ trợ đánh giá rủi ro. Đồ án tốt nghiệp Data
Science / AI.

**Bài toán kỹ thuật:** phân loại nhị phân trên dữ liệu mất cân bằng — dự đoán xác suất
một hồ sơ vay gặp khó khăn trả nợ, từ đó suy ra điểm tín dụng, bậc rủi ro và hạn mức
mô phỏng.

**Mục tiêu [QUYẾT ĐỊNH]:** một hệ thống hoàn chỉnh, có thể tái lập, giải thích được, và
mọi tuyên bố về chất lượng mô hình đều truy ngược được về một artifact hoặc báo cáo cụ thể.

---

## 2. Sản phẩm cuối

Hệ thống gồm 7 năng lực nghiệp vụ:

| # | Năng lực | PHASE |
|---|---|---|
| 1 | Dự đoán xác suất vỡ nợ (PD) bằng Machine Learning | 3 |
| 2 | Hiệu chuẩn xác suất để PD đáng tin | 4 |
| 3 | Giải thích mô hình bằng SHAP và thẻ điểm WOE | 5 |
| 4 | Credit Score mô phỏng, thang đích 300–850 | 6 |
| 5 | Phân bậc rủi ro | 6 |
| 6 | Hạn mức tín dụng mô phỏng | 6 |
| 7 | What-if Analysis | 7 |

Tầng phục vụ: **backend FastAPI** (PHASE 8) và **frontend Next.js** (PHASE 9).

**Về dải điểm 300–850 [QUYẾT ĐỊNH]** (Owner 2026-09-26): 300–850 là **thang đích / thang hiển thị**
của sản phẩm; 300 và 850 là **giới hạn của thang hiển thị**. Điều này **không được diễn giải** thành
điểm nhỏ nhất và lớn nhất mà model thực sự sinh ra. Các tham số sinh ra điểm — PDO, điểm neo, tỷ lệ
odds neo — và **dải điểm thực tế đạt được sau biến đổi** đều chưa chốt, sẽ quyết ở PHASE 6 sau khi có
bằng chứng thực nghiệm. Xem §13 mục 5.

Nếu triển khai cần hằng số riêng cho thang hiển thị, phải dùng tên rõ nghĩa `SCORE_DISPLAY_MIN` và
`SCORE_DISPLAY_MAX`. **Không dùng `SCORE_MIN` / `SCORE_MAX`** để ngầm ám chỉ dải điểm thực tế đã được
quyết.

---

## 3. Phạm vi dữ liệu

Bộ dữ liệu **Home Credit Default Risk** (Kaggle). Thư mục gốc chứa **10 file**.
Dự án dùng **8 file**, loại **2 file**.

### 3.1. Bảng sinh feature — 7 bảng [QUYẾT ĐỊNH]

Số liệu đo thực tế ở STEP 0.4, kiểm chứng bằng pandas. **[QUAN SÁT]**

| Bảng | Dòng | Cột | Khóa | Hạt dữ liệu |
|---|---:|---:|---|---|
| `application_train.csv` | 307.511 | 122 | `SK_ID_CURR` | 1 dòng = 1 hồ sơ vay |
| `bureau.csv` | 1.716.428 | 17 | `SK_ID_CURR`, `SK_ID_BUREAU` | 1 dòng = 1 khoản vay ở tổ chức khác |
| `bureau_balance.csv` | 27.299.925 | 3 | `SK_ID_BUREAU` | 1 dòng = 1 tháng của 1 khoản vay |
| `previous_application.csv` | 1.670.214 | 37 | `SK_ID_CURR`, `SK_ID_PREV` | 1 dòng = 1 hồ sơ vay trước đó |
| `installments_payments.csv` | 13.605.401 | 8 | `SK_ID_CURR`, `SK_ID_PREV` | 1 dòng = 1 lần trả góp |
| `POS_CASH_balance.csv` | 10.001.358 | 8 | `SK_ID_CURR`, `SK_ID_PREV` | 1 dòng = 1 tháng của 1 khoản vay POS/tiền mặt |
| `credit_card_balance.csv` | 3.840.312 | 23 | `SK_ID_CURR`, `SK_ID_PREV` | 1 dòng = 1 tháng của 1 thẻ tín dụng |
| | **58.441.149** | | | |

Ba bảng `bureau_balance`, `POS_CASH_balance`, `credit_card_balance` **chưa từng được dùng**
ở bất kỳ phiên bản trước nào của đồ án. Chúng đóng góp 41.141.595 dòng, gấp 2,4 lần toàn
bộ dữ liệu từng được xử lý trước đây.

### 3.2. Từ điển dữ liệu [QUYẾT ĐỊNH]

`HomeCredit_columns_description.csv` — 219 mô tả cột, do Home Credit viết. **[METADATA]**
Không sinh feature, dùng làm nguồn chính thức cho từ điển dữ liệu và cho nhãn nghiệp vụ
trong biểu đồ SHAP.

### 3.3. Hai file bị loại [QUYẾT ĐỊNH]

| File | Lý do loại |
|---|---|
| `application_test.csv` | **Thiếu cột `TARGET`** — 48.744 dòng × 121 cột, không có nhãn nên không dùng để huấn luyện hay đo bất kỳ chỉ số nào |
| `sample_submission.csv` | Chỉ là mẫu định dạng nộp cho file test đã loại |

Owner chốt ngày 2026-09-25: không dùng, và không nộp Kaggle.

### 3.4. Xuất xứ dữ liệu

Băm SHA-256 của cả 8 file được lưu tại `data/raw/CHECKSUMS.txt` và **được commit vào repo**.
Đây là bằng chứng chứng minh kết quả đồ án được tính trên đúng bộ file nào.

Kiểm tra lại bất cứ lúc nào:

```bash
.venv/bin/python scripts/verify_raw_data.py
```

---

## 4. Đặc điểm dữ liệu đã đo **[QUAN SÁT]**

### 4.1. Biến mục tiêu

| Mục | Giá trị |
|---|---|
| Cột | `TARGET` |
| Giá trị | Chỉ `{0, 1}`, không có `NaN` |
| Lớp 0 (không vỡ nợ) | 282.686 |
| Lớp 1 (vỡ nợ / khó khăn trả nợ) | 24.825 |
| **Tỷ lệ lớp dương** | **8,0729 %** |
| `SK_ID_CURR` | 307.511 giá trị, không trùng lặp |

**Lớp dương = 1 = khách hàng gặp khó khăn trả nợ.** **[METADATA]** Theo mô tả chính thức:
khách hàng có khoản trả trễ quá X ngày ở ít nhất một trong Y kỳ trả góp đầu tiên.

Hệ quả bắt buộc: **accuracy không dùng được làm chỉ số chính.** Một bộ dự đoán "tất cả
không vỡ nợ" đã đạt accuracy 91,93 %. **[SUY LUẬN]**

### 4.2. Ba sai sót trong từ điển chính thức **[QUAN SÁT]**

Đối chiếu 219 mô tả với tên cột thật phát hiện tài liệu gốc của Home Credit sai ở 3 chỗ:

| # | Sai sót | Phạm vi |
|---|---|---|
| 1 | `"SK_ID_PREV "` thừa một dấu cách ở cuối | 4 bảng |
| 2 | `"SK_BUREAU_ID"` viết đảo, tên thật là `SK_ID_BUREAU` | 2 bảng |
| 3 | `"NFLAG_MICRO_CASH"` có mô tả nhưng cột không tồn tại trong file | `previous_application.csv` |

Đây là lỗi của tài liệu, **không phải lỗi dữ liệu**. PHASE 1 phải áp bảng sửa tên
(`src/loading.py`) trước khi ghép mô tả vào tên cột, nếu không 8 cột khóa sẽ mất mô tả và
một cột không tồn tại sẽ xuất hiện trong từ điển.

### 4.3. Đặc điểm kỹ thuật khác **[QUAN SÁT]**

- `HomeCredit_columns_description.csv` **không phải UTF-8**, phải đọc bằng `latin-1`.
- Không file nào có ký tự xuống dòng lồng trong ô — đã đối chiếu pandas với phép đếm ký
  tự xuống dòng, khớp tuyệt đối trên cả 8 file.

---

## 5. Định hướng từ giảng viên

Phản hồi ngày 2026-09-24 và 2026-09-25, định hình trọng tâm của dự án:

| # | Nội dung | Xử lý |
|---|---|---|
| 1 | ROC-AUC còn cải thiện được, nên tinh chỉnh siêu tham số | PHASE 3 |
| 2 | Xem xét thêm accuracy, precision, recall, F1 — đánh giá tổng hợp nhiều chỉ số | PHASE 4 |
| 3 | So sánh với các baseline trên cùng dataset | PHASE 3, PHASE 4 |
| 4 | Khảo sát tài liệu xem ngành credit scoring dùng chỉ số nào, mức nào được chấp nhận | PHASE 4 |

Điểm 4 là lý do PHASE 4 được tách thành một phase độc lập thay vì lẫn trong phase mô hình.

---

## 6. Phạm vi mô hình [QUYẾT ĐỊNH]

Năm model, cùng split, cùng seed, cùng protocol đánh giá:

| # | Model | Vai trò |
|---|---|---|
| 1 | **LR + WOE scorecard** | Chuẩn bắt buộc của ngành tín dụng, minh bạch từ thiết kế |
| 2 | Logistic Regression | Baseline tuyến tính thuần, để đo WOE đóng góp bao nhiêu |
| 3 | Random Forest | Baseline cây không boosting, để đo boosting đáng giá bao nhiêu |
| 4 | XGBoost | Ứng viên chính |
| 5 | LightGBM | Ứng viên chính |

**Không dùng CatBoost.** Thêm một GBM thứ ba gần như chắc chắn cho chênh lệch nằm trong
khoảng nhiễu, tốn thời gian mà không thêm kết luận nào.

**Không dùng ensemble.** Hệ thống phải giải thích được từng dự đoán qua SHAP và phải có
thẻ điểm; một model đơn bảo vệ được trước hội đồng, ensemble thì không. Sẽ ghi vào model
card ở mục "đã cân nhắc và không làm".

**Model chính thức không chọn trước.** Chọn ở PHASE 4 bằng tiêu chí công bố sẵn, kèm cổng
chất lượng hiệu chuẩn.

---

## 7. Phạm vi đánh giá [QUYẾT ĐỊNH]

Theo khung của Lessmann, Baesens, Seow & Thomas (2015), *European Journal of Operational
Research* — benchmark 41 thuật toán trên 8 bộ dữ liệu tín dụng. Scorecard phải được đánh
giá trên **ba nhóm**, không gộp thành một con số:

| Nhóm | Chỉ số bắt buộc | Bổ sung |
|---|---|---|
| Đúng/sai của nhãn phân loại | PCC (accuracy), KS | Precision, Recall, F1, confusion matrix |
| Khả năng phân biệt | AUC, H-measure, partial Gini | Gini, PR-AUC, lift/gain theo decile |
| Chất lượng xác suất | Brier | ECE, đường hiệu chuẩn |

Bổ sung: **kiểm định thống kê** — khoảng tin cậy cho AUC, so sánh cặp giữa các model trên
cùng fold. Chênh lệch nhỏ hơn độ lệch chuẩn CV **không được gọi là cải thiện**.

**Ablation 4 bảng → 7 bảng** để đo định lượng đóng góp của dữ liệu mới. Đây là đóng góp
riêng của đồ án.

Tài liệu trích dẫn: Lessmann et al. (2015) EJOR · Hand (2009) *Machine Learning*
77(1):103–123 · Verbraken, Bravo, Weber & Baesens (2014) EJOR 238(2) · Thomas, Edelman &
Crook · Siddiqi · Řezáč & Řezáč.

### 7.1. Giao thức tách dữ liệu và tinh chỉnh [QUYẾT ĐỊNH] (Owner 2026-09-26)

| Mục | Giá trị |
|---|---|
| Holdout độc lập | **20 %** |
| Development | **80 %** |
| Cross-validation trên Development | **5-fold Stratified** |
| Trạng thái Holdout ở PHASE 2 và PHASE 3 | **Niêm phong** |
| Lần mở Holdout | **Đúng một lần, ở PHASE 4** |
| Công cụ tinh chỉnh siêu tham số | **Optuna** |
| Ngân sách tinh chỉnh | **Tối đa 50 trial mỗi model** |
| Dữ liệu dùng để tinh chỉnh | **Chỉ Development** |
| Hàm mục tiêu của Optuna | **ROC-AUC trung bình trên 5-fold CV của Development**, cực đại hóa |
| Random seed chính thức | **42** |

Holdout **không được dùng** cho tinh chỉnh siêu tham số hay chọn model trước PHASE 4, và **tuyệt đối
không** xuất hiện trong hàm mục tiêu của Optuna.

**Về seed** (Owner 2026-09-26): mọi thành phần ngẫu nhiên có hỗ trợ seed dùng **seed 42** hoặc một giá
trị dẫn xuất được quy định rõ từ 42 — áp dụng cho tách dữ liệu, cross-validation và các model hoặc
optimizer có yếu tố ngẫu nhiên. Không dùng nhiều seed khác nhau giữa các model. Đây là quyết định về
khả năng tái lập; **seed 42 không phải seed "tối ưu"**.

**Về ROC-AUC trong tinh chỉnh** (Owner 2026-09-26): ROC-AUC ở đây **chỉ là hàm mục tiêu tinh chỉnh siêu
tham số**, **không phải** tiêu chí duy nhất để chọn model cuối. Không được viết rằng model có ROC-AUC cao
nhất mặc định là model cuối.

### 7.2. Giao thức tinh chỉnh cho ablation [QUYẾT ĐỊNH] (Owner 2026-09-26)

**Không** chạy Optuna riêng cho từng cấu hình ablation. Mỗi model được tinh chỉnh **trên cấu hình đầy đủ
7 bảng** theo giao thức chính; sau đó **giữ nguyên bộ siêu tham số đó** khi chạy bốn cấu hình ablation.

Mục đích là giữ giao thức siêu tham số nhất quán để so sánh được tác động của các nhóm dữ liệu và feature.
**Chênh lệch giữa các cấu hình ablation không được diễn giải như kết luận nhân quả.**

### 7.3. Giao thức chọn model cuối [QUYẾT ĐỊNH] (Owner 2026-09-26)

PHASE 3 **chỉ** huấn luyện, tinh chỉnh và so sánh theo giao thức; **không tuyên bố model cuối**.
Model cuối được chọn ở **PHASE 4** bằng khung đa tiêu chí ở bảng trên, cùng kiểm định thống kê.

Owner **không chốt một chỉ số đơn lẻ** làm tiêu chí duy nhất. Không được viết
"chỉ số X cao nhất thì thắng" ở bất kỳ tài liệu nào. Ngưỡng số và chênh lệch tối thiểu có ý nghĩa
thực tiễn **chưa chốt** — xem §13.

---

## 8. Lộ trình

12 PHASE. Chi tiết mục tiêu và tiêu chí hoàn thành từng phase:
[plans/260925-roadmap-phase-0-10/plan.md](../plans/260925-roadmap-phase-0-10/plan.md)

| PHASE | Tên |
|---|---|
| 0 | Khởi tạo và khóa phạm vi |
| 1 | Khảo sát dữ liệu và nghiệp vụ |
| 2 | Feature engineering và kiểm định dữ liệu |
| 3 | Huấn luyện và tinh chỉnh mô hình |
| 4 | Đánh giá, hiệu chuẩn và đối chuẩn ngành |
| 5 | Giải thích mô hình |
| 6 | Tầng nghiệp vụ: điểm, bậc rủi ro, hạn mức |
| 7 | What-if Analysis |
| 8 | Backend FastAPI |
| 9 | Frontend Next.js |
| 10 | Tích hợp và kiểm thử hệ thống |
| 11 | Fairness, hạn chế và báo cáo |

Phân cấp: **PHASE → STEP → PHA**. Chi tiết STEP lập riêng ngay trước khi vào từng phase.

---

## 9. Kiến trúc [QUYẾT ĐỊNH]

```
src/          lõi nghiệp vụ, importable, testable
  config.py   SEED + mọi hằng số — khai báo DUY NHẤT
  paths.py    đường dẫn, không hard-code
  loading.py  nạp dữ liệu thô + kiểm tra toàn vẹn
  features/   PHASE 2 — làm sạch và tổng hợp 6 bảng phụ
  contracts/  PHASE 2 — hợp đồng feature, chống lệch train/serve
  models/     PHASE 3-4 — split, preprocess, woe, train, tune,
              imbalance, ablation, evaluate, stats_tests, calibrate, fairness
  scoring/    PHASE 6 — HÀM THUẦN, KHÔNG I/O
  explain/    PHASE 5, 7 — shap_service, whatif
  pipeline/   điều phối
backend/      PHASE 8 — vỏ HTTP, chỉ gọi vào src/
frontend/     PHASE 9 — Next.js
data/         raw, interim, processed — KHÔNG commit
artifacts/    KHÔNG commit, build lại được
notebooks/    khám phá, KHÔNG phải dependency
tests/        gương của src/
docs/ plans/ scripts/
```

---

## 10. Môi trường kỹ thuật [QUYẾT ĐỊNH]

| Mục | Giá trị |
|---|---|
| Python | **3.12.4** |
| Dependency trực tiếp | 14, khai báo ở `requirements.in` |
| Dependency khóa | 132 gói, `requirements.txt` sinh từ `pip freeze` |

Ràng buộc quan trọng đã kiểm chứng ở STEP 0.3: **`shap 0.49.1` không đọc được model của
`xgboost 3.x`**. Dự án dùng cả LightGBM lẫn XGBoost nên bắt buộc `shap >= 0.52.0`, kéo theo
`numpy 2.x`. Đã chạy phép thử: SHAP cộng tính đạt trên cả hai (7,1e-15 và 2,9e-06).

Kho mã: GitHub riêng tư `Selina-th4/CREDIT09-SCORING09-PROJECT09`, git từ commit đầu tiên.

---

## 11. Nguyên tắc xuyên suốt [QUYẾT ĐỊNH]

| # | Nguyên tắc |
|---|---|
| 1 | Dữ liệu thô là **bất biến**. Mọi dữ liệu đã xử lý phải sinh ra từ script chạy lại được |
| 2 | Holdout niêm phong từ PHASE 2, **mở đúng một lần** ở PHASE 4 |
| 3 | Hằng số nghiệp vụ khai báo ở **một nơi duy nhất** (`src/config.py`) |
| 4 | `src/scoring/` là **hàm thuần, không I/O** |
| 5 | Hợp đồng feature là nguồn chân lý duy nhất cho cả huấn luyện lẫn phục vụ |
| 6 | Tiền xử lý fit **bên trong từng fold-train**, không fit trên toàn Development |
| 7 | Mỗi feature phải ghi rõ: nguồn, công thức, ý nghĩa nghiệp vụ, đánh giá rò rỉ |
| 8 | Không tự thay `NaN` bằng `0` nếu chưa có lý do nghiệp vụ |
| 9 | Tài liệu phân biệt rõ: quan sát, metadata, suy luận, quyết định |
| 10 | Kiến thức dự án nằm ở `docs/`, **không** nhét vào thư mục công cụ |
| 11 | AUC cao bất thường phải **điều tra rò rỉ trước khi** ghi nhận là thành công |
| 12 | Không tự thêm công nghệ ngoài phạm vi đã duyệt |

---

## 12. Ranh giới — những gì KHÔNG làm

| # | Không làm | Lý do |
|---|---|---|
| 1 | Không dùng `application_test.csv` | Thiếu nhãn |
| 2 | Không nộp Kaggle | Owner chốt bỏ file test |
| 3 | Không dùng CatBoost | Chênh lệch nằm trong khoảng nhiễu |
| 4 | Không dùng ensemble | Mâu thuẫn với yêu cầu giải thích được |
| 5 | Không dùng Holdout để tuning, chọn model hay chọn ngưỡng | Nguyên tắc 2 |
| 6 | Frontend không chứa logic nghiệp vụ | Mọi giá trị nghiệp vụ đến từ API |
| 7 | Không thêm MLflow, cloud, database, microservice | Ngoài quy mô đồ án |
| 8 | Không gọi Credit Score là FICO hay điểm tín dụng chính thức | Mục 14 |
| 9 | Không đưa `CODE_GENDER` vào feature set | Chỉ dùng cho fairness audit ở PHASE 11 |

---

## 13. Danh sách [CHƯA CHỐT]

| # | Nội dung | Quyết ở PHASE |
|---|---|---|
| 2 | Metric mục tiêu để chọn model cuối và ngưỡng số | 4 |
| 3 | **Phương pháp hiệu chuẩn** và ngưỡng chấp nhận chất lượng hiệu chuẩn | 4 |
| 4 | Chênh lệch tối thiểu để chấp nhận thay model | 4 |
| 5 | PDO, điểm neo, tỷ lệ odds neo, **dải điểm thực tế đạt được** | 6 |
| 6 | Số bậc rủi ro | 6 |
| 7 | Tham số công thức hạn mức | 6 |
| 8 | Trường được sửa trong What-if, dải hợp lệ cứng, dải cảnh báo, **quy tắc từ chối** | 7 |

Không khai báo trước giá trị phỏng đoán cho các mục trên trong `src/config.py`, và **không tự điền
chỉ vì cần một giá trị để chạy thử**.

Hai mục đã được gỡ khỏi danh sách ngày 2026-09-26: *tỷ lệ Holdout và số fold* (chốt ở §7.1) và
*ngân sách tinh chỉnh siêu tham số* (chốt ở §7.1). Một mục đổi PHASE: *ngưỡng cảnh báo rò rỉ*
chuyển từ PHASE 3 sang **PHASE 2**.

Danh sách này khớp đúng Owner Additional Decisions ngày 2026-09-26.

Cập nhật 2026-10-09: mục 1 (ngưỡng cảnh báo rò rỉ cho phạm vi 7 bảng) đã được gỡ khỏi bảng và được chốt bởi
DEC-060 trong `docs/quyet-dinh-da-chot.md`; các mục 2–8 giữ nguyên số thứ tự. Câu trên ghi nhận danh sách ngày
2026-09-26 và được giữ nguyên.

---

## 14. Tuyên bố giới hạn

> **Đây là hệ thống mô phỏng phục vụ nghiên cứu học tập.**
>
> Credit Score 300–850 là **thang điểm mô phỏng của đồ án**. Không phải FICO Score. Không
> phải điểm tín dụng chính thức của bất kỳ ngân hàng hay tổ chức nào.
>
> Hạn mức tín dụng là **hạn mức mô phỏng**, không phải chính sách tín dụng thực tế, không
> được trình bày như một quy trình phê duyệt tín dụng thật.
>
> Hệ thống không được dùng để ra quyết định tín dụng thật.

Tuyên bố này phải xuất hiện ở: `README.md`, model card, giao diện người dùng, và báo cáo
tốt nghiệp.
