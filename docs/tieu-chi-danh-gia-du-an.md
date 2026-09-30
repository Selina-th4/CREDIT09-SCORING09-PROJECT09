# Tiêu chí đánh giá dự án

**Ngày lập:** 2026-09-27
**Trạng thái:** **[ĐỀ XUẤT — INTERNAL PROJECT QUALITY FRAMEWORK]**

> - Đây là **rubric tự đánh giá chất lượng nội bộ** của đồ án, do **người thực hiện soạn**.
> - **Không** phải rubric chính thức của trường.
> - **Không** phải tiêu chí chính thức của giảng viên hướng dẫn.
> - **Không** phải nhật ký quyết định. Không mục nào trong đây là DEC, và không DEC nào được tạo
>   cho tài liệu này. Nhật ký quyết định chính thức vẫn là **48 DEC**.
> - Các ngưỡng số xuất hiện trong đây là **đề xuất**, không phải cổng đã chốt; chúng thuộc các nhóm
>   `[CHƯA CHỐT]` ở `docs/00-pham-vi-du-an.md` §13 và chỉ được quyết ở PHASE tương ứng.
**Dùng để:** tự đánh giá dự án ở cuối mỗi PHASE, và chuẩn bị bảo vệ trước hội đồng.
**Căn cứ:** `docs/khao-sat-chi-so-credit-scoring.md`

Đề tài: *Xây dựng hệ thống chấm điểm tín dụng khách hàng cá nhân bằng Machine Learning kết hợp
Explainable AI (XAI), hỗ trợ đánh giá rủi ro tín dụng.*

---

## 1. Thang chấm

100 điểm, 11 tiêu chí. Mỗi tiêu chí chấm theo 4 mức:

| Mức | Tỷ lệ điểm của tiêu chí |
|---|---|
| Xuất sắc | 90–100 % |
| Tốt | 75–89 % |
| Đạt | 50–74 % |
| Chưa đạt | < 50 % |

Mục tiêu của dự án là **Xuất sắc ở mọi tiêu chí**. Cột "PHASE" cho biết tiêu chí được chứng minh ở đâu.

| # | Tiêu chí | Điểm | PHASE |
|---|---|---|---|
| 1 | Bài toán và tổng quan tài liệu | 8 | 0, 4, 11 |
| 2 | Dữ liệu và EDA | 8 | 1 |
| 3 | Feature engineering và kiểm soát rò rỉ | 12 | 2 |
| 4 | Mô hình và tinh chỉnh | 10 | 3 |
| 5 | Đánh giá và hiệu chuẩn | 14 | 4 |
| 6 | Giải thích được (XAI) | 14 | 5, 7 |
| 7 | Tầng nghiệp vụ và What-if | 8 | 6, 7 |
| 8 | Hệ thống API và giao diện | 8 | 8, 9, 10 |
| 9 | Tái lập và chất lượng kỹ thuật | 6 | Toàn bộ |
| 10 | Công bằng, giới hạn và đạo đức | 4 | 11 |
| 11 | Báo cáo và bảo vệ | 8 | 11 |

---

## 2. Mô tả mức Xuất sắc và mức Đạt

### 1. Bài toán và tổng quan tài liệu — 8 điểm

- **Xuất sắc:** phát biểu bài toán bằng ngôn ngữ nghiệp vụ tín dụng (PD, application scorecard,
  cut-off); tổng quan có trích dẫn chuẩn ngành (Lessmann 2015, BCBS/ECB, Siddiqi); nêu khoảng trống
  đồ án lấp; phạm vi và disclaimer mô phỏng rõ ràng.
- **Đạt:** có mục tiêu và phạm vi; tài liệu tham khảo chủ yếu là blog hoặc Kaggle.

### 2. Dữ liệu và EDA — 8 điểm

- **Xuất sắc:** hiểu khóa, hạt dữ liệu và quan hệ của cả 7 bảng; từ điển dữ liệu có nghĩa nghiệp vụ;
  phân tích mất cân bằng, missing, anomaly (`DAYS_EMPLOYED = 365243`, `CODE_GENDER = XNA`, outlier thu
  nhập); bảng độ phủ khách hàng từng bảng; kiểm tra toàn vẹn bằng checksum.
- **Đạt:** EDA đầy đủ cho bảng chính, bảng phụ chỉ mô tả sơ lược.

### 3. Feature engineering và kiểm soát rò rỉ — 12 điểm

- **Xuất sắc:** tổng hợp nhiều tầng có lý do nghiệp vụ; mỗi feature có nguồn, công thức, ý nghĩa;
  audit rò rỉ và cổng đếm feature coverage; **mọi bước học từ dữ liệu fit trong fold-train**, gồm cả
  chia khoảng WOE, IV, imputer, chọn feature; hợp đồng feature phân biệt trường gốc và feature phái sinh
 ; Holdout niêm phong bằng code.
- **Đạt:** feature hợp lý nhưng không kiểm chứng rò rỉ có hệ thống.

### 4. Mô hình và tinh chỉnh — 10 điểm

- **Xuất sắc:** có baseline chuẩn ngành (LR, WOE scorecard), **Random Forest làm mốc so sánh chính**,
  và boosting; cùng split, seed, protocol; Optuna trên CV; thí nghiệm mất cân bằng lớp kèm hiệu chuẩn
  lại; ablation 4 → 7 bảng **và ablation bỏ `EXT_SOURCE_1/2/3`**.
- **Đạt:** nhiều model, tuning thủ công, so sánh không cùng điều kiện.

### 5. Đánh giá và hiệu chuẩn — 14 điểm

- **Xuất sắc:** đạt **8 cổng chất lượng**; model chọn theo **quy tắc công bố trước**
 ; kiểm định thống kê khi so sánh; Holdout mở đúng một lần; accuracy/precision/recall/F1 báo
  cáo tại ngưỡng cắt nghiệp vụ và giải thích vì sao là chỉ số phụ; model card theo cấu trúc
  kiểm định ECB.
- **Đạt:** chỉ báo cáo AUC, accuracy, F1 ở ngưỡng 0,5; không hiệu chuẩn.

### 6. Giải thích được (XAI) — 14 điểm

| Tính chất | Xuất sắc khi |
|---|---|
| Trung thực | SHAP additivity check đạt |
| Nhất quán với điểm | Tổng đóng góp SHAP quy đổi ra điểm **cộng đúng bằng điểm hiển thị** |
| Toàn cục và cục bộ | Có xếp hạng toàn cục và giải thích từng hồ sơ |
| Dễ hiểu | 100 % feature hiển thị có nhãn nghiệp vụ tiếng Việt |
| Hành động được | Reason codes (3–4 lý do chính kèm số điểm); What-if chỉ sửa trường gốc hợp lệ |
| Đối chiếu phương pháp | So sánh SHAP với WOE scorecard, có phân tích mức đồng thuận |
| Ổn định *(điểm cộng)* | Xếp hạng SHAP nhất quán giữa các fold |

- **Đạt:** có biểu đồ SHAP summary và waterfall, không kiểm chứng, không nhãn nghiệp vụ.

### 7. Tầng nghiệp vụ và What-if — 8 điểm

- **Xuất sắc:** công thức log-odds, PDO, điểm neo có trích dẫn; bad rate giảm đơn điệu theo bậc; quy
  tắc hạn mức rõ ràng; toàn bộ là hàm thuần dùng chung cho luồng chính và What-if; What-if tính lại
  feature phái sinh từ trường gốc và từ chối giá trị ngoài dải kèm mã lý do.
- **Đạt:** có điểm và bậc, công thức tự chế, không kiểm tra đơn điệu.

### 8. Hệ thống API và giao diện — 8 điểm

- **Xuất sắc:** API có hợp đồng và mã lỗi; kết quả API trùng khớp pipeline offline; giao diện không
  chứa logic nghiệp vụ, đủ trạng thái tải/lỗi/rỗng; người đánh giá rủi ro tra cứu, đọc lý do và thử
  kịch bản được; có hồ sơ demo chọn sẵn và video demo dự phòng.
- **Đạt:** demo chạy được, logic lặp ở frontend, không kiểm tra nhất quán.

### 9. Tái lập và chất lượng kỹ thuật — 6 điểm

- **Xuất sắc:** dependency ghim, seed cố định; chạy lại từ dữ liệu thô bằng một lệnh cho kết quả giống
  hệt; test cho config, scoring, API; mọi số liệu trong báo cáo sinh từ artifact; git history
  sạch, có nhật ký quyết định.
- **Đạt:** chạy được trên máy tác giả, còn phụ thuộc notebook.

### 10. Công bằng, giới hạn và đạo đức — 4 điểm

- **Xuất sắc:** audit theo giới tính (separation: chênh TPR/FPR; quy tắc 80 % cho tỷ lệ duyệt); nêu
  thẳng giới hạn (không có out-of-time, sampling bias do chỉ có hồ sơ được duyệt, không có LGD/EAD);
  liên hệ EU AI Act Annex III 5(b).
- **Đạt:** có disclaimer, không phân tích công bằng.

### 11. Báo cáo và bảo vệ — 8 điểm

- **Xuất sắc:** mạch lập luận bài toán → phương pháp → bằng chứng → giới hạn; số liệu nhất quán giữa
  báo cáo, slide và demo; trả lời được "khác gì notebook Kaggle?" và "vì sao tin được con số này?";
  demo trực tiếp ổn định.
- **Đạt:** mô tả việc đã làm, chưa lập luận vì sao làm vậy.

---

## 3. Điều kiện điểm liệt

Vi phạm một điều thì tổng điểm không vượt quá 5/10, dù các phần khác tốt đến đâu:

1. Rò rỉ nhãn không được phát hiện, hoặc AUC bất thường vẫn được ghi nhận là thành công.
2. Holdout được dùng để chọn model, tuning, hiệu chuẩn, hoặc bị mở hơn một lần.
3. Kết quả không tái lập được, hoặc số liệu báo cáo không khớp với code.
4. Trình bày điểm mô phỏng như điểm tín dụng thật, hoặc thiếu disclaimer.

## 4. Điểm cộng (tối đa +5, tổng không vượt 100)

- Ablation định lượng giá trị từng nhóm dữ liệu, gồm cả `EXT_SOURCE`.
- Kiểm định theo cấu trúc ECB: Jeffreys theo bậc, AUC suy giảm, Herfindahl.
- Độ ổn định của giải thích SHAP giữa các fold.

---

## 5. Câu hỏi bảo vệ cần chuẩn bị

Bổ sung dần theo từng PHASE. Mỗi câu phải có bằng chứng trỏ tới artifact.

| Câu hỏi | Bằng chứng dự kiến | PHASE |
|---|---|---|
| Khác gì notebook Kaggle? | Hiệu chuẩn, kiểm định thống kê, cổng chất lượng, XAI cộng thành điểm, hệ thống | 4–9 |
| Vì sao tin được con số này? | Holdout niêm phong, audit rò rỉ, tái lập một lệnh | 2, 4, 10 |
| Model có chỉ dựa vào điểm của nơi khác (`EXT_SOURCE`)? | Ablation bỏ `EXT_SOURCE` | 3 |
| Vì sao không dùng deep learning? | Gunnarsson et al. (2021) | 3 |
| Vì sao không dùng ensemble? | DEC-022; đánh đổi hiệu năng và khả năng giải thích | 3 |
| Model có phân biệt theo giới tính? | Fairness audit | 11 |
| Điểm này có cho vay thật được không? | Disclaimer mô phỏng, DEC-040 | Toàn bộ |
| Dữ liệu thay đổi theo thời gian thì sao? | Giới hạn không có out-of-time; PSI chỉ chứng minh split | 4, 11 |
| Tổng các lý do có bằng điểm không? | `[ĐỀ XUẤT]` kiểm tra cộng tính quy đổi ra điểm | 5, 6 |

## 6. Cách dùng ở cuối mỗi PHASE

Trả lời ba câu, ghi vào nhật ký thực thi:

1. PHASE này chứng minh tiêu chí nào, đang ở mức nào?
2. Nếu hội đồng hỏi "vì sao tin được kết quả PHASE này", bằng chứng là artifact nào?
3. Có chạm điều kiện điểm liệt nào không?
