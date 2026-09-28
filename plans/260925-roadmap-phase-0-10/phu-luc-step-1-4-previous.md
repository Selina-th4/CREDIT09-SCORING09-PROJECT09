# Phụ lục STEP 1.4 — `previous_application` + `installments_payments`

**Trạng thái:** **`[OWNER-CHỐT]` — PHỤ LỤC CÓ HIỆU LỰC**
**Hợp đồng chung:** [`hop-dong-chung-step-1-3-1-5.md`](hop-dong-chung-step-1-3-1-5.md)
**`NGAY_LAP`:** **`2026-09-28`** — `[OWNER-CHỐT]`. Hằng số tường minh, không đọc đồng hồ.
**Danh sách figure:** **`[OWNER-CHỐT]` — 13 figure**, xem mục 8.
**Thứ tự thực hiện:** `1.3` → `1.4` → `1.5`, không song song. STEP 1.4 **chưa execution**.

> **Bản sửa 2026-09-28 — Owner chốt OD-1 → OD-8 sau khảo sát read-only.**
> Mục bị sửa: **đầu tài liệu · 1 · 5 · 8 · 10 · 11 · 12 · 13**.
> Mục **2, 3, 4, 6, 7, 9 giữ nguyên**, không đụng tới.

---

## 1. Hai bảng, hai kiểu hạt

`[QUAN SÁT]` Nguồn: `src/loading.py` · `docs/tu-dien-du-lieu.md` §7.4, §7.5.

| Bảng | Dòng | Cột | Kích thước | Kiểu hạt |
|---|---:|---:|---:|---|
| `previous_application.csv` | 1.670.214 | 37 | 386 MB | **ENTITY** |
| `installments_payments.csv` | 13.605.401 | 8 | **690 MB** | **EVENT** |

**Tổng 1.076 MB — STEP nặng nhất trong ba STEP.**

### Hạt dòng — phải **đo**

| Bảng | Hạt dòng | Hạt khóa |
|---|---|---|
| `previous_application` | 1 dòng = 1 hồ sơ vay trước đó | `SK_ID_PREV` duy nhất |
| `installments_payments` | **EVENT / TRANSACTION-RECORD GRAIN** — 1 dòng = 1 bản ghi dữ liệu thanh toán theo cấu trúc quan sát được | **không tập khóa nào duy nhất, ngoài toàn bộ 8 cột** |

`[OWNER-CHỐT]` **Không giả định `installments_payments` duy nhất theo `SK_ID_PREV`.** Phải đo hạt và
cardinality thực tế.

`[OWNER-CHỐT]` **Cấm phát biểu "1 dòng = 1 kỳ trả góp duy nhất".** Khảo sát read-only ngày
2026-09-28 đo trên cả bốn tập khóa ứng viên:

| Tập khóa ứng viên | Duy nhất |
|---|:-:|
| `SK_ID_PREV` | **không** |
| `SK_ID_PREV` + `NUM_INSTALMENT_NUMBER` | **không** |
| `SK_ID_PREV` + `NUM_INSTALMENT_VERSION` + `NUM_INSTALMENT_NUMBER` | **không** |
| Toàn bộ 8 cột | **có**, trong dữ liệu quan sát được |

`[CHƯA XÁC ĐỊNH]` Ý nghĩa nghiệp vụ của việc nhiều dòng cùng
`(SK_ID_PREV, NUM_INSTALMENT_VERSION, NUM_INSTALMENT_NUMBER)`. Từ điển chính thức **không** phát biểu
điều đó. **Không** gọi bộ ba này là "khóa nghiệp vụ", **không** gọi các dòng trùng là lỗi dữ liệu,
**không** suy diễn "nhiều lần trả cho cùng một kỳ". Bàn giao semantics cho PHASE 2.

`[OWNER-CHỐT]` **K1b vẫn phải khảo sát đủ bốn tập khóa ứng viên khi thực thi**, kể cả khi kết quả
đã biết trước từ khảo sát read-only.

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
| **K8a** | Độ phủ `previous_application` / 307.511 — **membership check** trên `SK_ID_CURR` | quan hệ |
| **K8b** | Độ phủ `installments_payments` / 307.511 — **membership check** trên `SK_ID_CURR` | quan hệ |
| **K9** | **Nhất quán tham chiếu**: với cùng `SK_ID_PREV`, `SK_ID_CURR` ở hai bảng có trùng nhau không | quan hệ |

`[HỆ QUẢ]` K9 là kiểm tra riêng của STEP 1.4, không có ở 1.3 — vì 1.3 không có cột `SK_ID_CURR` trùng
lặp giữa hai bảng để đối chiếu.

### 5.1. K8a và K8b là membership check, **không phải** phép nối

`[OWNER-CHỐT]` Cả hai bảng đều mang sẵn `SK_ID_CURR` trong file thô. Độ phủ vì vậy được tính bằng
**kiểm tra thuộc tập** giữa `SK_ID_CURR` của bảng đó và `SK_ID_CURR` của `application_train`.

| | |
|---|---|
| Cách tính | `Index(bang.SK_ID_CURR.unique()).intersection(Index(app.SK_ID_CURR.unique()))` |
| **Cấm** | dùng `merge` của pandas để tính độ phủ khi membership check là đủ |
| **Cấm** | ghi K8a hoặc K8b vào join registry — chúng không phải phép nối |
| **Cấm** | tính K8b bằng cách đi vòng qua `previous_application` |

`[HỆ QUẢ]` Tính K8b qua `previous_application` sẽ bỏ sót các `SK_ID_PREV` mồ côi đếm ở K6a và **báo
sai độ phủ thực tế**.

### 5.2. Join registry — chỉ ghi phép nối có thật

`[OWNER-CHỐT]` Theo mục 4.1 hợp đồng chung, mỗi phép nối khai đủ sáu trường. STEP 1.4 có **đúng một**
phép nối vật lý, phục vụ nhiều mục đích. Khai **một** mục, không tách giả tạo thành nhiều mục.

| Trường | Giá trị |
|---|---|
| `ten` | `K6a / K7a / K9` |
| `source_grain` | EVENT — `installments_payments` |
| `target_grain` | ENTITY — `previous_application` |
| `join_key` | `SK_ID_PREV` |
| `purpose` | `key_relationship` |
| `expected_cardinality` | N:1 |
| `output_purpose` | `integrity_check` |
| `cot_mang_qua` | chỉ cột khóa: `SK_ID_PREV`, `SK_ID_CURR` |

`[OWNER-CHỐT]` Không mang bất kỳ cột đo lường nào qua phép nối này.

### 5.3. Bất biến **không** được mang từ STEP 1.3 sang

`[OWNER-CHỐT]` **`K8b ≤ K8a` KHÔNG áp dụng cho STEP 1.4, và không được đưa vào bất kỳ tầng kiểm định
nào.** Ở STEP 1.3, bảng con phải đi qua bảng cha mới tới khách hàng nên bất biến đó đúng. Ở STEP 1.4,
cả hai bảng đều có `SK_ID_CURR` riêng, nên `K8b > K8a` là dữ liệu **hợp lệ**. Khảo sát read-only
2026-09-28 đo `K8a = 291.057`, `K8b = 291.643`. **Không tạo hard stop cho `K8b > K8a`.**

Bất biến thay thế, bắt buộc kiểm ở Layer 3:

| # | Bất biến |
|---|---|
| 1 | `K8a ≤ 307.511` |
| 2 | `K8b ≤ 307.511` |
| 3 | tổng K5a = **13.605.401** |
| 4 | tổng K5b = **1.670.214** |
| 5 | `K6a ≤` số `SK_ID_PREV` phân biệt của `installments_payments` |
| 6 | `K7a ≤` số `SK_ID_PREV` phân biệt của `previous_application` |
| 7 | kiểm chéo: số `SK_ID_PREV` của `installments_payments` trừ K6a **bằng** số `SK_ID_PREV` của `previous_application` trừ K7a |
| 8 | `previous_application.SK_ID_PREV` duy nhất — 0 trùng |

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

### 6.1. G1 — loại trừ cấu trúc và sentinel ứng viên

`[OWNER-CHỐT]` Giữ nguyên khung **G1–G8** và **bốn** điều kiện G1 đã dùng ở STEP 1.2 và 1.3. Không
thêm điều kiện mới cho STEP 1.4.

`[OWNER-CHỐT]` Loại trừ cấu trúc của G1 tiếp tục **suy từ metadata nguồn**:
`RAW_FILE_SPECS.key_columns` hợp với `TARGET_COLUMN` nếu bảng có. **Cấm hard-code thêm ngoại lệ.**
Cụ thể, **không** loại trừ thủ công `NUM_INSTALMENT_NUMBER` và `NUM_INSTALMENT_VERSION` chỉ vì chúng
trông như số thứ tự — ở STEP 1.3, `MONTHS_BALANCE` cũng là chỉ số panel và cũng không được loại trừ.

`[OWNER-CHỐT]` **Cấm hard-code sentinel**, kể cả `365243`, `-1`, hay bất kỳ giá trị nào lấy từ dự án
khác. Mọi ứng viên phải **tự nổi lên** từ bốn điều kiện chung.

`[QUAN SÁT]` Khảo sát read-only 2026-09-28 cho thấy quy tắc chung đã đủ để bắt các ứng viên sau. Bảng
này ghi để **đối chiếu sau khi thực thi**, **không** phải danh sách để cài sẵn vào script:

| Cột | Giá trị | Tần số | % số dòng | Điều kiện kích hoạt |
|---|---|---:|---:|---|
| `DAYS_FIRST_DRAWING` | 365243 | 934.444 | 55,95 % | `mode == max` |
| `DAYS_TERMINATION` | 365243 | 225.913 | 13,53 % | `mode == max` |
| `DAYS_LAST_DUE` | 365243 | 211.221 | 12,65 % | `mode == max` |
| `DAYS_LAST_DUE_1ST_VERSION` | 365243 | 93.864 | 5,62 % | `mode == max` |
| `DAYS_FIRST_DUE` | 365243 | 40.645 | 2,43 % | `mode == max` |
| `SELLERPLACE_AREA` | −1 | 762.500 | 45,66 % | `mode == min` |

`[CHƯA XÁC ĐỊNH]` Ngữ nghĩa của các giá trị trên. **Không** gọi chúng là lỗi dữ liệu. **Không** biến
đổi trong STEP 1.4. Trạng thái bàn giao: `handoff for PHASE 2`, `no_transformation_in_step = true`.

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

## 8. Danh sách figure — **13 figure**

> ## `[OWNER-CHỐT]` — OWNER ĐÃ DUYỆT DANH SÁCH NÀY (2026-09-28)
>
> Owner đã duyệt **bảy nguyên tắc figure** ở mục 12 hợp đồng chung, và duyệt **nội dung** danh sách
> dưới đây ngày 2026-09-28. Con số **13** là **đã chốt**.
>
> Trong lúc cook: **không tự thêm, không tự bớt**. Nếu một figure trong danh sách không khả thi →
> **HARD STOP + OWNER REVIEW**, không tự thay thế.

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
| 12 | `12-coverage.png` | **Chỉ K8a và K8b** so với 307.511 | **307.511** | KHÁCH HÀNG | cả hai bảng | Nhóm K; đầu vào cho STEP 1.8 |
| 13 | `13-prev-per-customer.png` | **Chỉ K5b** — phân bố số hồ sơ trước đó trên mỗi khách hàng | số `SK_ID_CURR` phân biệt ở `previous_application` | quan hệ ENTITY→KHÁCH HÀNG | `previous_application` | Nhóm K |

`[OWNER-CHỐT]` Figure 12 và 13 **tách riêng**: 12 chỉ chứa độ phủ dạng **vô hướng**, 13 chỉ chứa
**phân bố** K5b. Không trộn hai loại đại lượng trong cùng một figure.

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

## 10. Chiến lược đọc dữ liệu

`[OWNER-CHỐT]` **Nạp đủ cả hai bảng. Không chunked scan.**

| Bảng | Cách | Đo được ngày 2026-09-28 |
|---|---|---|
| `previous_application` | nạp đủ, dtype tường minh | 1.703,0 MB với dtype mặc định; còn **~293 MB** sau khi chuyển 16 cột `object` sang `category` |
| `installments_payments` | **nạp đủ** | **830,4 MB** thường trú, đọc hết **4,2 giây**, 13.605.401 × 8 **toàn cột số**, 0 cột `object` |

`[OWNER-CHỐT]` **Bỏ chunked scan.** Lý do: bộ nhớ thực đo không tạo ra vấn đề cần chunk; chunking làm
tăng số lượt đọc, tăng độ phức tạp và tăng gánh nặng chứng minh tính tái lập, trong khi phân vị,
median, std và skewness vẫn buộc phải có toàn bộ dữ liệu.

`[QUAN SÁT]` **Chỉ được phát biểu rằng nạp đủ đã được xác nhận khả thi trong môi trường thực thi hiện
tại.** Không được viết rằng nạp đủ luôn khả thi trên mọi máy. Nếu môi trường đổi và nạp đủ thất bại →
**HARD STOP + báo Owner**, không tự chuyển chiến lược.

`[OWNER-CHỐT]` **Không lấy mẫu** cho bất kỳ chỉ số bắt buộc nào. Không hy sinh khả năng tái lập để
chạy nhanh.

### 10.1. dtype — chỉ thu hẹp cột khóa và cột số thứ tự nguyên

`[OWNER-CHỐT]` Mục tiêu là **tính đúng và tái lập được**, không phải tối ưu bộ nhớ bằng mọi giá.

| Được thu hẹp | Giữ nguyên `float64` |
|---|---|
| cột khóa: `SK_ID_PREV`, `SK_ID_CURR` | mọi cột tiền `AMT_*` |
| cột số thứ tự nguyên, **khi miền giá trị chứng minh an toàn** | mọi cột `DAYS_*` |
| | mọi cột đo lường liên tục khác |

`[OWNER-CHỐT]` **Cấm tự động `float64 → float32`** cho cột đo lường. Đổi độ chính xác biểu diễn sẽ
đổi giá trị thống kê in ra.

`[QUAN SÁT]` Cả 6 cột `int64` của `previous_application` đều vừa `int32` — đã đo, kể cả
`SELLERPLACE_AREA` với max 4.000.000.

### 10.2. `category` cho **cả 16** cột `object` của `previous_application`

`[OWNER-CHỐT]` Khảo sát đo được **16** cột `object`, không phải 15 — `FLAG_LAST_APPL_PER_CONTRACT`
cũng là `object`. Cả 16 đều xử lý theo cùng một quy tắc:

| # | Quy tắc |
|---|---|
| 1 | Đọc raw dưới dạng `object` trước |
| 2 | Chuyển `category` **sau khi nạp**, không ép `category` ngay ở `read_csv` |
| 3 | Danh mục lấy **từ chính dữ liệu**, **sắp xếp tường minh** |
| 4 | **Không** hard-code danh mục |
| 5 | **Không** tạo bản `object` song song |
| 6 | Logic phía sau phải nhận **cả** `object` lẫn `category` |
| 7 | Báo cáo và evidence phải phản ánh **dtype thực tế sau khi thực thi** |

`[HỆ QUẢ]` Quy tắc 3 và 6 là bài học rút từ STEP 1.3: để pandas tự quyết thứ tự danh mục sẽ phá tính
tái lập, và phép so sánh `dtype == object` một mình sẽ **bỏ sót** cột `category`.

---

## 11. Bảy rủi ro riêng của STEP 1.4

| # | Rủi ro | Xử lý |
|---|---|---|
| R1 | Giả định `installments_payments` duy nhất theo `SK_ID_PREV` | K1b **đo** cả bốn tập khóa ứng viên |
| R2 | Coi `NFLAG_MICRO_CASH` là phát hiện mới | Gate **2.4**; báo cáo phải trích dẫn STEP 1.1 |
| R3 | **Tính hiệu `DAYS_ENTRY_PAYMENT − DAYS_INSTALMENT`** rồi gọi là "trả trễ" | Cấm tường minh ở §7. Figure 9 vẽ **hai phân phối riêng**, không vẽ hiệu |
| R4 | Tương tự với `AMT_PAYMENT − AMT_INSTALMENT` | Figure 8 vẽ **hai phân phối riêng** |
| R5 | Tràn bộ nhớ khi nạp đủ hai bảng | dtype tường minh §10.1; `category` §10.2. Nếu nạp đủ thất bại trong môi trường thực thi → **HARD STOP + báo Owner**, không tự chuyển sang chunk |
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
| 4 | `docs/evidence/03-khao-sat-previous/figures/01…13-*.png` | Có |
| 5 | `README.md` · `plans/.../nhat-ky-thuc-thi.md` | Có |

`scripts/khao_sat_chung.py` đã có từ STEP 1.3; STEP 1.4 chỉ **dùng lại**. Không cần helper chunked
scan vì mục 10 đã chốt nạp đủ.

---

## 13. Definition of Done riêng

Ngoài **18 mục** của hợp đồng chung:

| # | |
|---|---|
| 1 | Hạt dòng thật của `installments_payments` được **đo trên cả bốn** tập khóa ứng viên |
| 2 | Gate **2.2** PASS với **37** cột; gate **2.4** PASS với cột ma |
| 3 | Báo cáo trích dẫn STEP 1.1 cho `NFLAG_MICRO_CASH`, không gọi là phát hiện mới |
| 4 | K6a, K6b, K7a, **K9** có con số cụ thể, kể cả khi bằng 0 |
| 5 | Đúng **13** figure |
| 6 | **0** cột phái sinh: không hiệu `DAYS_*`, không hiệu `AMT_*`, không tỷ lệ |
| 7 | **0** thống kê của cột đo lường gộp lên cấp khách hàng |
| 8 | Hạt khóa của `installments_payments` được phát biểu đúng mục 1: **không** tuyên bố "1 kỳ trả góp duy nhất", semantics giữ `[CHƯA XÁC ĐỊNH]` |
| 9 | **Không** có bất biến `K8b ≤ K8a` ở bất kỳ tầng kiểm định nào; tám bất biến thay thế ở mục 5.3 đều được kiểm |
| 10 | K8a và K8b tính bằng **membership check**, không bằng `merge`; join registry **không** chứa K8a/K8b |
| 11 | dtype đúng mục 10.1 và 10.2: 0 cột đo lường bị `float64 → float32`; cả 16 cột `object` của `previous_application` thành `category` với danh mục sắp xếp tường minh |
| 12 | `NGAY_LAP = 2026-09-28` là hằng số tường minh trong script, không đọc đồng hồ |
