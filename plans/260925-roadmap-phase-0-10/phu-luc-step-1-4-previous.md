# Phụ lục STEP 1.4 — `previous_application` + `installments_payments`

**Trạng thái:** **`[OWNER-CHỐT]` — PHỤ LỤC CÓ HIỆU LỰC**, trừ danh sách figure
**Hợp đồng chung:** [`hop-dong-chung-step-1-3-1-5.md`](hop-dong-chung-step-1-3-1-5.md)
**`NGAY_LAP`:** **`[CHƯA CHỐT]`** — Owner xác định khi STEP thực thi. Không tự điền.
**Danh sách figure:** **`[CHƯA CHỐT]`** — Owner chưa duyệt nội dung, xem mục figure.
**Thứ tự thực hiện:** `1.3` → `1.4` → `1.5`, không song song. STEP 1.4 **chưa execution**.

---

## 1. Hai bảng, hai kiểu hạt

`[QUAN SÁT]` Nguồn: `src/loading.py` · `docs/tu-dien-du-lieu.md` §7.4, §7.5.

| Bảng | Dòng | Cột | Kích thước | Kiểu hạt |
|---|---:|---:|---:|---|
| `previous_application.csv` | 1.670.214 | 37 | 386 MB | **ENTITY** |
| `installments_payments.csv` | 13.605.401 | 8 | **690 MB** | **EVENT** |

**Tổng 1.076 MB — STEP nặng nhất trong ba STEP.**

### Hạt dòng — phải **đo**

| Bảng | Hạt dòng đề xuất | Hạt khóa đề xuất |
|---|---|---|
| `previous_application` | 1 dòng = 1 hồ sơ vay trước đó | `SK_ID_PREV` duy nhất |
| `installments_payments` | 1 dòng = **1 lần trả góp** | `SK_ID_PREV` + `NUM_INSTALMENT_VERSION` + `NUM_INSTALMENT_NUMBER` — **giả thuyết** |

`[OWNER-CHỐT]` **Không giả định `installments_payments` duy nhất theo `SK_ID_PREV`.** Phải đo hạt và
cardinality thực tế. Nhiều lần trả cho cùng một kỳ là điều **có thể xảy ra**, không phải lỗi.

---

## 2. Đồ thị khóa ngoại

```
installments_payments            previous_application        application_train
  SK_ID_PREV        ──────►        SK_ID_PREV
  SK_ID_CURR                       SK_ID_CURR    ──────►      SK_ID_CURR
     (EVENT)                        (ENTITY)                   (KHÁCH HÀNG)
```

`[QUAN SÁT]` Khác STEP 1.3: **cả hai bảng đều mang sẵn `SK_ID_CURR`**, nên độ phủ khách hàng là
**trực tiếp** cho cả hai. Đây là điểm đơn giản hơn STEP 1.3.

Nhưng có thêm một câu hỏi riêng: `SK_ID_CURR` trong `installments_payments` có **nhất quán** với
`SK_ID_CURR` mà `previous_application` gán cho cùng `SK_ID_PREV` hay không. Đó là kiểm tra tính toàn
vẹn tham chiếu, thuộc nhóm K, và **phải đo**.

---

## 3. Cột của hai bảng

`[QUAN SÁT]`

### `previous_application` — 37 cột trong file thô

Khóa: `SK_ID_PREV`, `SK_ID_CURR`
Tiền tệ: `AMT_ANNUITY`, `AMT_APPLICATION`, `AMT_CREDIT`, `AMT_DOWN_PAYMENT`, `AMT_GOODS_PRICE`
Tỷ lệ: `RATE_DOWN_PAYMENT`, `RATE_INTEREST_PRIMARY`, `RATE_INTEREST_PRIVILEGED`
Thời gian: `DAYS_DECISION`, `DAYS_FIRST_DRAWING`, `DAYS_FIRST_DUE`, `DAYS_LAST_DUE_1ST_VERSION`, `DAYS_LAST_DUE`, `DAYS_TERMINATION`
Hạng mục: `NAME_CONTRACT_TYPE`, `WEEKDAY_APPR_PROCESS_START`, `NAME_CASH_LOAN_PURPOSE`, `NAME_CONTRACT_STATUS`, `NAME_PAYMENT_TYPE`, `CODE_REJECT_REASON`, `NAME_TYPE_SUITE`, `NAME_CLIENT_TYPE`, `NAME_GOODS_CATEGORY`, `NAME_PORTFOLIO`, `NAME_PRODUCT_TYPE`, `CHANNEL_TYPE`, `NAME_SELLER_INDUSTRY`, `NAME_YIELD_GROUP`, `PRODUCT_COMBINATION`
Cờ và số: `FLAG_LAST_APPL_PER_CONTRACT`, `NFLAG_LAST_APPL_IN_DAY`, `HOUR_APPR_PROCESS_START`, `SELLERPLACE_AREA`, `CNT_PAYMENT`, `NFLAG_INSURED_ON_APPROVAL`

### `installments_payments` — 8 cột

`SK_ID_PREV` · `SK_ID_CURR` · `NUM_INSTALMENT_VERSION` · `NUM_INSTALMENT_NUMBER` ·
`DAYS_INSTALMENT` · `DAYS_ENTRY_PAYMENT` · `AMT_INSTALMENT` · `AMT_PAYMENT`

---

## 4. Cột ma `NFLAG_MICRO_CASH` — đã ghi nhận, không phải phát hiện mới

`[QUAN SÁT]` Từ điển có **38** mô tả cho `previous_application`; file thô có **37** cột.
`NFLAG_MICRO_CASH` **có mô tả nhưng không tồn tại trong dữ liệu**.

| | |
|---|---|
| Đã ghi nhận tại | **STEP 1.1** · `docs/tu-dien-du-lieu.md` mục 6 · `src/loading.py` `DICTIONARY_PHANTOM_COLUMNS` |
| Cách xử lý ở STEP 1.4 | **Trích dẫn chéo và bàn giao.** Ghi rõ đây là điểm lệch **đã biết từ STEP 1.1** |
| Tuyệt đối không | Trình bày như **phát hiện mới** của STEP 1.4 |

`[HỆ QUẢ]` Báo cáo 1.4 phải đối chiếu 37 cột thô với 38 mô tả và nêu đúng một cột lệch, kèm tham
chiếu về STEP 1.1. Layer 2 phải cưỡng chế con số **37**, không phải 38.

---

## 5. Nhóm K cho STEP 1.4

| # | Đo gì | Phạm vi |
|---|---|---|
| K1a | Hạt dòng `previous_application`: `SK_ID_PREV` duy nhất không | `previous_application` |
| K1b | **Hạt dòng thật của `installments_payments`** — kiểm cả `SK_ID_PREV` đơn, và tập ghép với `NUM_INSTALMENT_VERSION` + `NUM_INSTALMENT_NUMBER` | `installments_payments` |
| K2 | `NaN` ở `SK_ID_PREV`, `SK_ID_CURR` | cả hai |
| K3 | Cardinality `SK_ID_PREV`, `SK_ID_CURR` phân biệt | cả hai |
| K4 | Mẫu trùng lặp trên từng tập khóa ứng viên | cả hai |
| **K5a** | Phân bố **số lần trả trên mỗi `SK_ID_PREV`** | `installments_payments` |
| **K5b** | Phân bố **số hồ sơ trước đó trên mỗi `SK_ID_CURR`** | `previous_application` |
| **K6a** | `SK_ID_PREV` có ở `installments_payments` nhưng **không** có ở `previous_application` — mồ côi | quan hệ |
| **K6b** | `SK_ID_CURR` có ở mỗi bảng nhưng **không** có ở `application_train` — mồ côi | quan hệ |
| **K7a** | `SK_ID_PREV` có ở `previous_application` nhưng **không** có lần trả nào — cha không con | quan hệ |
| **K8a** | Độ phủ trực tiếp `previous_application` / 307.511 | quan hệ |
| **K8b** | Độ phủ trực tiếp `installments_payments` / 307.511 | quan hệ |
| **K9** | **Nhất quán tham chiếu**: với cùng `SK_ID_PREV`, `SK_ID_CURR` ở hai bảng có trùng nhau không | quan hệ |

`[HỆ QUẢ]` K9 là kiểm tra riêng của STEP 1.4, không có ở 1.3 — vì 1.3 không có cột `SK_ID_CURR` trùng
lặp giữa hai bảng để đối chiếu.

---

## 6. Ngữ nghĩa hạng mục — chỉ mô tả

| Cột | Việc được làm |
|---|---|
| `NAME_CONTRACT_STATUS` | Liệt kê tập giá trị + tần số + đối chiếu mô tả |
| `CODE_REJECT_REASON` | như trên |
| `NAME_CONTRACT_TYPE`, `NAME_CLIENT_TYPE`, `NAME_PORTFOLIO`, `NAME_PRODUCT_TYPE` | như trên |
| `NAME_CASH_LOAN_PURPOSE`, `NAME_GOODS_CATEGORY`, `PRODUCT_COMBINATION` | như trên, top 20 nếu cardinality lớn |

**Không** gán ý nghĩa nghiệp vụ. **Không** xếp theo mức rủi ro. **Không** nhóm mã. Giá trị không có
trong mô tả → **G4** như `candidate anomaly`.

---

## 7. Ngữ nghĩa thời gian — `UNRESOLVED`

`DAYS_DECISION` · `DAYS_FIRST_DRAWING` · `DAYS_FIRST_DUE` · `DAYS_LAST_DUE_1ST_VERSION` ·
`DAYS_LAST_DUE` · `DAYS_TERMINATION` · `DAYS_INSTALMENT` · `DAYS_ENTRY_PAYMENT`.

Chỉ mô tả miền giá trị, phân vị, dấu, đầu mút. **Không** định nghĩa cột thời gian, **không** chốt mốc
quy chiếu, **không** kết luận rò rỉ, **không** chốt cách xử lý. Thuộc STEP 1.6 và 1.7.

`[HỆ QUẢ]` Đặc biệt lưu ý cặp `DAYS_INSTALMENT` và `DAYS_ENTRY_PAYMENT`: hiệu của chúng có thể được
đọc là *trả sớm hay trả trễ*. **Đó là diễn giải nghiệp vụ, không phải mô tả.** STEP 1.4 chỉ mô tả
**từng cột riêng**, **không** tính hiệu, **không** đặt tên cho hiệu đó. Hiệu hai cột là một **feature
phái sinh** — thuộc PHASE 2.

`NUM_INSTALMENT_VERSION` và `NUM_INSTALMENT_NUMBER` là **số thứ tự kỳ trả góp, không phải mốc thời
gian** — `nhat-ky-thuc-thi.md` Phần 4 đã ghi rõ. Không đếm chúng vào "cột thời gian".

---

## 8. Danh sách figure đề xuất — **12 figure**

> ## `[CHƯA CHỐT]` — OWNER CHƯA DUYỆT DANH SÁCH NÀY
>
> Owner đã duyệt **bảy nguyên tắc figure** ở mục 12 hợp đồng chung, nhưng **chưa duyệt nội dung** danh
> sách dưới đây. Con số **12** là **đề xuất**, không phải đã duyệt.
>
> Trước khi cook STEP 1.4: trình đúng danh sách này ra Owner review. Duyệt rồi thì **không tự thêm,
> không tự bớt** trong lúc cook.

| # | Tên file | Mục đích | Mẫu số | Hạt | Nguồn | Vì sao trong phạm vi |
|---|---|---|---|---|---|---|
| 1 | `01-prev-missingness.png` | Tỷ lệ missing 37 cột | 1.670.214 | ENTITY | `previous_application` | Nhóm C |
| 2 | `02-prev-amt.png` | 5 cột tiền cố định: `AMT_APPLICATION`, `AMT_CREDIT`, `AMT_ANNUITY`, `AMT_DOWN_PAYMENT`, `AMT_GOODS_PRICE` | dòng không `NaN` mỗi cột | ENTITY | `previous_application` | Nhóm D |
| 3 | `03-prev-days.png` | 5 cột `DAYS_*` cố định: `DAYS_DECISION`, `DAYS_FIRST_DRAWING`, `DAYS_FIRST_DUE`, `DAYS_LAST_DUE`, `DAYS_TERMINATION` | dòng không `NaN` mỗi cột | ENTITY | `previous_application` | Nhóm D; đầu vào mô tả cho STEP 1.6 |
| 4 | `04-prev-contract-status.png` | Tần số `NAME_CONTRACT_STATUS` | 1.670.214 | ENTITY | `previous_application` | Nhóm E |
| 5 | `05-prev-reject-reason.png` | Tần số `CODE_REJECT_REASON` | 1.670.214 | ENTITY | `previous_application` | Nhóm E |
| 6 | `06-prev-categorical-four.png` | 4 cột hạng mục cố định: `NAME_CONTRACT_TYPE`, `NAME_CLIENT_TYPE`, `NAME_PORTFOLIO`, `NAME_PRODUCT_TYPE` | 1.670.214 | ENTITY | `previous_application` | Nhóm E |
| 7 | `07-inst-missingness.png` | Tỷ lệ missing 8 cột | 13.605.401 | EVENT | `installments_payments` | Nhóm C |
| 8 | `08-inst-amt.png` | `AMT_INSTALMENT` và `AMT_PAYMENT`, **hai phân phối riêng** | dòng không `NaN` mỗi cột | EVENT | `installments_payments` | Nhóm D; **không** tính hiệu |
| 9 | `09-inst-days.png` | `DAYS_INSTALMENT` và `DAYS_ENTRY_PAYMENT`, **hai phân phối riêng** | dòng không `NaN` mỗi cột | EVENT | `installments_payments` | Nhóm D; **không** tính hiệu |
| 10 | `10-inst-instalment-number.png` | `NUM_INSTALMENT_NUMBER` và `NUM_INSTALMENT_VERSION` | 13.605.401 | EVENT | `installments_payments` | Nhóm D; bằng chứng hạt |
| 11 | `11-payments-per-prev.png` | **K5a** — số lần trả trên mỗi `SK_ID_PREV` | số `SK_ID_PREV` phân biệt ở `installments_payments` | quan hệ EVENT→ENTITY | `installments_payments` | Nhóm K; bằng chứng hạt thật |
| 12 | `12-coverage.png` | **K8a**, **K8b**, **K5b** so với 307.511 | **307.511** | KHÁCH HÀNG | cả hai bảng | Nhóm K; đầu vào cho STEP 1.8 |

**Không** thêm, **không** bớt. Biến không tồn tại → **STOP và báo cáo**.

---

## 9. Layer 2 — đối chiếu nguồn cho STEP 1.4

| # | Đo được | Phải khớp | Lệch thì |
|---|---|---|---|
| 2.1 | số dòng `previous_application` | **1.670.214** | **BLOCK** |
| 2.2 | số cột `previous_application` | **37** — **không** phải 38 | **BLOCK** |
| 2.3 | `previous_application` có `SK_ID_PREV`, `SK_ID_CURR` | `key_columns` | **BLOCK** |
| 2.4 | `NFLAG_MICRO_CASH` **không** có trong header | `DICTIONARY_PHANTOM_COLUMNS` | **BLOCK** |
| 2.5 | số dòng `installments_payments` | **13.605.401** | **BLOCK** |
| 2.6 | số cột `installments_payments` | **8** | **BLOCK** |
| 2.7 | `installments_payments` có `SK_ID_PREV`, `SK_ID_CURR` | `key_columns` | **BLOCK** |
| 2.8 | Độ phủ K8a, K8b ≤ **307.511** | mẫu số | **BLOCK** |

`[HỆ QUẢ]` Mục **2.4** là gate riêng của STEP 1.4: nó cưỡng chế điểm lệch từ điển ↔ raw đã biết từ
STEP 1.1, và ngăn việc coi 38 là số cột đúng.

---

## 10. Chiến lược đọc dữ liệu — STEP nặng nhất

| Bảng | Cách | Lý do |
|---|---|---|
| `previous_application` | nạp đủ, dtype tường minh, `category` cho 15 cột hạng mục | 386 MB, 37 cột |
| `installments_payments` | **chunked scan** | **690 MB**, 13,6 triệu dòng |

### Chunked scan cho `installments_payments`

| Đại lượng | Cách tính theo khối |
|---|---|
| `count`, `missing`, `sum`, `min`, `max` | tích luỹ trực tiếp theo khối |
| `mean` | từ `sum` và `count` tích luỹ |
| `value_counts` cho cột rời rạc | cộng dồn `Counter` theo khối |
| **Phân vị, median, std, skewness** | cần toàn bộ dữ liệu → đọc **riêng từng cột số** bằng `usecols`, mỗi lần một cột |
| `nunique` khóa, mồ côi, K5a | tích luỹ tập khóa; nếu bộ nhớ căng thì dùng `usecols` cho riêng hai cột khóa |

`[OWNER-CHỐT]` **Không lấy mẫu** cho bất kỳ chỉ số nào ở trên. Đọc nhiều lượt thì chậm hơn nhưng
đúng — **không hy sinh khả năng tái lập để chạy nhanh**.

`[ĐỀ XUẤT]` Ước tính: `installments_payments` cần ~4–6 lượt đọc. Mỗi lượt ~40–60 s → **~4 phút**
cho bảng này. Cộng `previous_application` → **~5–6 phút** một build, **~18 phút** cho 3 build
determinism.

---

## 11. Bảy rủi ro riêng của STEP 1.4

| # | Rủi ro | Xử lý |
|---|---|---|
| R1 | Giả định `installments_payments` duy nhất theo `SK_ID_PREV` | K1b **đo** cả bốn tập khóa ứng viên |
| R2 | Coi `NFLAG_MICRO_CASH` là phát hiện mới | Gate **2.4**; báo cáo phải trích dẫn STEP 1.1 |
| R3 | **Tính hiệu `DAYS_ENTRY_PAYMENT − DAYS_INSTALMENT`** rồi gọi là "trả trễ" | Cấm tường minh ở §7. Figure 9 vẽ **hai phân phối riêng**, không vẽ hiệu |
| R4 | Tương tự với `AMT_PAYMENT − AMT_INSTALMENT` | Figure 8 vẽ **hai phân phối riêng** |
| R5 | Tràn bộ nhớ ở 690 MB | Chunked scan §10; dtype tường minh |
| R6 | Đếm `NUM_INSTALMENT_*` vào "cột thời gian" | `nhat-ky-thuc-thi.md` Phần 4 đã cấm; nêu lại trong báo cáo |
| R7 | `SK_ID_CURR` lệch giữa hai bảng bị bỏ qua | K9 kiểm tường minh |

`[HỆ QUẢ]` **R3 và R4 là rủi ro đặc trưng của STEP 1.4.** Hai cặp cột này gần như mời gọi việc tính
hiệu — và hiệu đó chính là feature kinh điển của bài toán Home Credit. Ranh giới: STEP 1.4 mô tả
**từng cột**, PHASE 2 mới được tạo hiệu.

---

## 12. Đầu ra

| # | File | Commit |
|---|---|---|
| 1 | `scripts/khao_sat_previous.py` | Có |
| 2 | `docs/03-khao-sat-previous.md` | Có |
| 3 | `docs/evidence/03-khao-sat-previous/evidence.json` | Có |
| 4 | `docs/evidence/03-khao-sat-previous/figures/01…12-*.png` | Có |
| 5 | `README.md` · `plans/.../nhat-ky-thuc-thi.md` | Có |

`scripts/khao_sat_chung.py` đã có từ STEP 1.3; STEP 1.4 chỉ **dùng lại**, có thể bổ sung helper cho
chunked scan nếu STEP 1.3 chưa cần.

---

## 13. Definition of Done riêng

Ngoài **18 mục** của hợp đồng chung:

| # | |
|---|---|
| 1 | Hạt dòng thật của `installments_payments` được **đo trên cả bốn** tập khóa ứng viên |
| 2 | Gate **2.2** PASS với **37** cột; gate **2.4** PASS với cột ma |
| 3 | Báo cáo trích dẫn STEP 1.1 cho `NFLAG_MICRO_CASH`, không gọi là phát hiện mới |
| 4 | K6a, K6b, K7a, **K9** có con số cụ thể, kể cả khi bằng 0 |
| 5 | Đúng **12** figure |
| 6 | **0** cột phái sinh: không hiệu `DAYS_*`, không hiệu `AMT_*`, không tỷ lệ |
| 7 | **0** thống kê của cột đo lường gộp lên cấp khách hàng |
| 8 | Chunked scan cho `installments_payments` cho **cùng kết quả** với đọc đủ trên một tập con kiểm chứng được |
