# Phụ lục STEP 1.3 — `bureau` + `bureau_balance`

**Trạng thái:** **`[OWNER-CHỐT]` — PHỤ LỤC CÓ HIỆU LỰC**, danh sách figure **đã duyệt**
**Hợp đồng chung:** [`hop-dong-chung-step-1-3-1-5.md`](hop-dong-chung-step-1-3-1-5.md)
**`NGAY_LAP`:** **`2026-09-27`** — `[OWNER-CHỐT]` ngày 2026-09-27. Explicit build input.
**Danh sách figure:** **`[OWNER-CHỐT]`** — Owner duyệt đúng 11 figure, xem mục 7.
**Thứ tự thực hiện:** `1.3` → `1.4` → `1.5`, không song song. STEP 1.3 **chưa execution**.

---

## 1. Hai bảng, hai kiểu hạt

`[QUAN SÁT]` Nguồn: `src/loading.py` `RAW_FILE_SPECS` · `docs/tu-dien-du-lieu.md` §7.2, §7.3.

| Bảng | Dòng | Cột | Kích thước | Kiểu hạt |
|---|---:|---:|---:|---|
| `bureau.csv` | 1.716.428 | 17 | 162 MB | **ENTITY** |
| `bureau_balance.csv` | 27.299.925 | **3** | 358 MB | **PANEL THÁNG** |

### Hạt dòng và hạt khóa — phải **đo**, không giả định

| Bảng | Hạt dòng đề xuất | Hạt khóa đề xuất |
|---|---|---|
| `bureau` | 1 dòng = 1 khoản vay ở tổ chức tín dụng khác | `SK_ID_BUREAU` duy nhất |
| `bureau_balance` | 1 dòng = 1 tháng của 1 khoản vay | `SK_ID_BUREAU` + `MONTHS_BALANCE` duy nhất |

Cả hai là **giả thuyết cần kiểm chứng** ở K1–K4, không phải sự thật cho trước.

---

## 2. `bureau_balance` KHÔNG có `SK_ID_CURR`

`[QUAN SÁT]` Ba cột duy nhất: `SK_ID_BUREAU`, `MONTHS_BALANCE`, `STATUS`.

**Đây là bảng duy nhất trong sáu bảng phụ không mang `SK_ID_CURR`.** Không được giả định ngược lại.

### Đồ thị khóa ngoại

```
bureau_balance                  bureau                    application_train
  SK_ID_BUREAU      ──────►      SK_ID_BUREAU
                                 SK_ID_CURR    ──────►     SK_ID_CURR
   (PANEL THÁNG)                  (ENTITY)                  (KHÁCH HÀNG)
```

`[HỆ QUẢ]` Độ phủ khách hàng của `bureau_balance` là **gián tiếp** — phải đi qua `bureau`. Đây chính
là quan hệ **hai tầng** mà `plan.md` PHASE 2 nêu: *tháng → khoản vay → khách hàng*. Ở PHASE 1 chỉ
**mô tả** quan hệ, **không** tổng hợp theo nó.

---

## 3. Cột của hai bảng

`[QUAN SÁT]`

### `bureau` — 17 cột

Khóa: `SK_ID_CURR`, `SK_ID_BUREAU`
Hạng mục: `CREDIT_ACTIVE`, `CREDIT_CURRENCY`, `CREDIT_TYPE`
Thời gian: `DAYS_CREDIT`, `DAYS_CREDIT_ENDDATE`, `DAYS_ENDDATE_FACT`, `DAYS_CREDIT_UPDATE`
Tiền tệ: `AMT_CREDIT_MAX_OVERDUE`, `AMT_CREDIT_SUM`, `AMT_CREDIT_SUM_DEBT`, `AMT_CREDIT_SUM_LIMIT`, `AMT_CREDIT_SUM_OVERDUE`, `AMT_ANNUITY`
Khác: `CREDIT_DAY_OVERDUE`, `CNT_CREDIT_PROLONG`

### `bureau_balance` — 3 cột

`SK_ID_BUREAU` · `MONTHS_BALANCE` · `STATUS`

---

## 4. Nhóm K cho STEP 1.3

| # | Đo gì | Bảng |
|---|---|---|
| K1a | Hạt dòng của `bureau`: `SK_ID_BUREAU` có duy nhất không | `bureau` |
| K1b | Hạt dòng của `bureau_balance`: `SK_ID_BUREAU` + `MONTHS_BALANCE` có duy nhất không | `bureau_balance` |
| K2 | `NaN` ở `SK_ID_BUREAU`, `SK_ID_CURR`, `MONTHS_BALANCE` | cả hai |
| K3 | Cardinality: số `SK_ID_BUREAU` phân biệt, số `SK_ID_CURR` phân biệt | cả hai |
| K4 | Mẫu trùng lặp trên tập khóa khai báo | cả hai |
| **K5a** | Phân bố **số tháng trên mỗi `SK_ID_BUREAU`** | `bureau_balance` |
| **K5b** | Phân bố **số khoản vay trên mỗi `SK_ID_CURR`** | `bureau` |
| **K6a** | `SK_ID_BUREAU` có ở `bureau_balance` nhưng **không** có ở `bureau` — **mồ côi** | quan hệ |
| **K6b** | `SK_ID_CURR` có ở `bureau` nhưng **không** có ở `application_train` — **mồ côi** | quan hệ |
| **K7a** | `SK_ID_BUREAU` có ở `bureau` nhưng **không** có tháng nào ở `bureau_balance` — **cha không con** | quan hệ |
| **K8a** | Độ phủ **trực tiếp**: số `SK_ID_CURR` của `bureau` / 307.511 | quan hệ |
| **K8b** | Độ phủ **gián tiếp**: số `SK_ID_CURR` mà `bureau_balance` phủ, **qua** `bureau` / 307.511 | quan hệ |

### Phép nối duy nhất được phép

`[HỆ QUẢ]` **K8b là phép nối duy nhất của STEP 1.3.** Nó chỉ để **đếm khách hàng phân biệt**, và
**không** mang theo bất kỳ cột đo lường nào. Mọi phép nối khác bị cấm.

`[OWNER-CHỐT]` **CẤM join trực tiếp `bureau_balance` → `application_train`.** Hai bảng không có khóa
chung: `bureau_balance` không chứa `SK_ID_CURR`. Đường hợp lệ duy nhất đi **qua** `bureau`:

```
bureau_balance  --SK_ID_BUREAU-->  bureau  --SK_ID_CURR-->  application_train
```

### Join registry — khai báo sáu trường theo mục 4.1 hợp đồng chung

| Trường | K8b |
|---|---|
| `source_grain` | PANEL THÁNG — `bureau_balance` |
| `target_grain` | KHÁCH HÀNG — `application_train` |
| `join_key` | `SK_ID_BUREAU` → `bureau` → `SK_ID_CURR`, **hai chặng** |
| `purpose` | `coverage` |
| `expected_cardinality` | `N:1` ở chặng một, `N:1` ở chặng hai |
| `output_purpose` | **đếm** số `SK_ID_CURR` phân biệt được phủ |

Ngoài K8b, STEP 1.3 còn hai phép đối chiếu khóa **không phải join mang dữ liệu** mà là phép so tập
hợp, dùng cho K6a, K6b, K7a:

| Trường | K6a · K7a | K6b |
|---|---|---|
| `source_grain` | PANEL / ENTITY | ENTITY |
| `target_grain` | ENTITY | KHÁCH HÀNG |
| `join_key` | `SK_ID_BUREAU` | `SK_ID_CURR` |
| `purpose` | `key_relationship` | `key_relationship` |
| `expected_cardinality` | `N:1` | `N:1` |
| `output_purpose` | **kiểm toàn vẹn** — đếm mồ côi, đếm cha không con | **kiểm toàn vẹn** |

### K5a và K5b là đếm dòng, không phải aggregation feature

`[OWNER-CHỐT]` *"Số tháng trên mỗi khoản vay"* và *"số khoản vay trên mỗi khách"* là **cardinality
ở hạt hiện tại** — được phép. Trái lại `AVG(AMT_CREDIT_SUM)` theo khách hàng là **aggregation
feature** — bị cấm.

---

## 5. Ngữ nghĩa hạng mục — chỉ mô tả

`[OWNER-CHỐT]` Không tự tạo ngữ nghĩa ngoài từ điển.

| Cột | Bảng | Việc được làm |
|---|---|---|
| `STATUS` | `bureau_balance` | Liệt kê **tập giá trị quan sát được** + tần số + đối chiếu mô tả chính thức |
| `CREDIT_ACTIVE` | `bureau` | như trên |
| `CREDIT_CURRENCY` | `bureau` | như trên |
| `CREDIT_TYPE` | `bureau` | như trên, top 20 nếu cardinality lớn |

**Không** gán ý nghĩa nghiệp vụ cho từng mã. **Không** xếp mã theo mức độ rủi ro. **Không** nhóm mã.
Giá trị quan sát được mà không có trong mô tả chính thức → ghi nhận ở **G4** như `candidate anomaly`,
không kết luận là sai.

---

## 6. Ngữ nghĩa thời gian — `UNRESOLVED`

`[OWNER-CHỐT]` `MONTHS_BALANCE` · `DAYS_CREDIT` · `DAYS_CREDIT_ENDDATE` · `DAYS_ENDDATE_FACT` ·
`DAYS_CREDIT_UPDATE`:

| Được làm | **Không** được làm |
|---|---|
| Mô tả miền giá trị, phân vị, dấu, đầu mút | Định nghĩa "cột thời gian" |
| Ghi nhận giá trị bất thường ở G1/G2 | Chốt mốc quy chiếu |
| | Chốt chiều đếm |
| | Kết luận rò rỉ |
| | Chốt cách xử lý |

Ngữ nghĩa thời gian thuộc **STEP 1.6**; bằng chứng rò rỉ thuộc **STEP 1.7**. Giữ nguyên trạng thái
`UNRESOLVED` mà `nhat-ky-thuc-thi.md` Phần 4 đã ghi.

---

## 7. Danh sách figure đề xuất — **11 figure**

> ## `[OWNER-CHỐT]` — OWNER ĐÃ DUYỆT ĐÚNG 11 FIGURE NÀY
>
> Owner duyệt ngày 2026-09-27. **Không được tự thêm, bớt, đổi tên hoặc thay mục đích** trong lúc cook
> nếu không có Owner approval mới.
>
> Một biến trong danh sách thực sự không tồn tại trong raw → **STOP và báo cáo**, không tự thay thế.

| # | Tên file | Mục đích | Mẫu số | Hạt | Nguồn | Vì sao trong phạm vi |
|---|---|---|---|---|---|---|
| 1 | `01-bureau-missingness.png` | Tỷ lệ missing 17 cột | 1.716.428 dòng | ENTITY | `bureau` | Nhóm C bắt buộc |
| 2 | `02-bureau-amt.png` | Phân phối 4 cột tiền cố định: `AMT_CREDIT_SUM`, `AMT_CREDIT_SUM_DEBT`, `AMT_CREDIT_SUM_LIMIT`, `AMT_CREDIT_SUM_OVERDUE` | dòng không `NaN` mỗi cột | ENTITY | `bureau` | Nhóm D; bốn cột tiền lõi của bảng |
| 3 | `03-bureau-days.png` | Phân phối 4 cột `DAYS_*` cố định | dòng không `NaN` mỗi cột | ENTITY | `bureau` | Nhóm D; đầu vào mô tả cho STEP 1.6 |
| 4 | `04-bureau-credit-active.png` | Tần số `CREDIT_ACTIVE` | 1.716.428 | ENTITY | `bureau` | Nhóm E |
| 5 | `05-bureau-credit-type.png` | Tần số `CREDIT_TYPE`, top 20 | 1.716.428 | ENTITY | `bureau` | Nhóm E; cardinality lớn |
| 6 | `06-bureau-currency.png` | Tần số `CREDIT_CURRENCY` | 1.716.428 | ENTITY | `bureau` | Nhóm E; kiểm cột gần hằng |
| 7 | `07-balance-status.png` | Tần số **toàn bộ** giá trị `STATUS` | 27.299.925 | PANEL | `bureau_balance` | Nhóm E; cột hạng mục duy nhất của bảng |
| 8 | `08-balance-months.png` | Phân phối `MONTHS_BALANCE` | 27.299.925 | PANEL | `bureau_balance` | Nhóm D; mô tả miền, **không** kết luận temporal |
| 9 | `09-months-per-loan.png` | **K5a** — phân bố số tháng trên mỗi `SK_ID_BUREAU` | số `SK_ID_BUREAU` phân biệt ở `bureau_balance` | quan hệ PANEL→ENTITY | `bureau_balance` | Nhóm K; cardinality, **không** phải feature |
| 10 | `10-loans-per-customer.png` | **K5b** — phân bố số khoản vay trên mỗi `SK_ID_CURR` | số `SK_ID_CURR` phân biệt ở `bureau` | quan hệ ENTITY→KHÁCH | `bureau` | Nhóm K |
| 11 | `11-coverage.png` | **K8a** và **K8b** so với 307.511 | **307.511** khách của `application_train` | KHÁCH HÀNG | `bureau` + `bureau_balance` qua `bureau` | Nhóm K; đầu vào bắt buộc cho STEP 1.8 |

**Không** thêm, **không** bớt. Một biến trong danh sách không tồn tại trong raw → **STOP và báo cáo**.

---

## 8. Layer 2 — đối chiếu nguồn cho STEP 1.3

| # | Đo được | Phải khớp | Lệch thì |
|---|---|---|---|
| 2.1 | số dòng `bureau` | `RAW_FILE_SPECS` = **1.716.428** | **BLOCK** |
| 2.2 | số cột `bureau` | = **17** | **BLOCK** |
| 2.3 | `bureau` có `SK_ID_CURR`, `SK_ID_BUREAU` | `key_columns` | **BLOCK** |
| 2.4 | số dòng `bureau_balance` | = **27.299.925** | **BLOCK** |
| 2.5 | số cột `bureau_balance` | = **3** | **BLOCK** |
| 2.6 | `bureau_balance` có `SK_ID_BUREAU` | `key_columns` | **BLOCK** |
| 2.7 | `bureau_balance` **không** có `SK_ID_CURR` | khẳng định cấu trúc | **BLOCK** |
| 2.8 | Độ phủ K8a, K8b ≤ **307.511** | mẫu số `application_train` | **BLOCK** |

`[HỆ QUẢ]` Mục 2.7 là gate đặc biệt của STEP 1.3: nó cưỡng chế đúng điều dễ giả định sai nhất.

---

## 9. Chiến lược đọc dữ liệu

| Bảng | Cách | Lý do |
|---|---|---|
| `bureau` | nạp đủ, dtype tường minh | 162 MB, 17 cột — nhẹ |
| `bureau_balance` | nạp đủ; `int32` cho `SK_ID_BUREAU` và `MONTHS_BALANCE`, `category` cho `STATUS` | 27,3 triệu dòng nhưng **chỉ 3 cột**; dtype hẹp giữ bộ nhớ ở mức chấp nhận được |

`[ĐỀ XUẤT]` Đo bộ nhớ thực tế ở Pha 1. Chuyển sang chunked scan **chỉ khi đo được là cần** — YAGNI.
Không lấy mẫu cho bất kỳ chỉ số nào của nhóm A, C, D, E, F, G, K.

---

## 10. Bảy rủi ro riêng của STEP 1.3

| # | Rủi ro | Xử lý |
|---|---|---|
| R1 | Giả định `bureau_balance` có `SK_ID_CURR` | Gate **2.7** cưỡng chế |
| R2 | Đọc thống kê hạt tháng như thống kê của khách hàng | K1 buộc khai báo hạt trước mọi con số; mỗi bảng ghi rõ hạt |
| R3 | Lén đưa aggregation feature vào qua K5 | Ranh giới §4 hợp đồng chung: cardinality ở hạt hiện tại được, aggregation lên hạt cao bị cấm |
| R4 | Phép nối lan rộng từ K8b | **Chỉ một** phép nối được phép, chỉ để đếm khách phân biệt |
| R5 | Kết luận ngữ nghĩa thời gian từ `MONTHS_BALANCE` | Cấm tường minh; `UNRESOLVED` thuộc STEP 1.6 |
| R6 | Suy diễn ý nghĩa mã `STATUS` | Chỉ liệt kê tập giá trị + đối chiếu từ điển |
| R7 | G1 sinh nhiễu như STEP 1.2 | Hạn chế đã ghi nhận ở STEP 1.2; **không** vá quy tắc; bàn giao PHASE 2 |

---

## 11. Đầu ra

| # | File | Commit |
|---|---|---|
| 1 | `scripts/khao_sat_chung.py` | Có |
| 2 | `scripts/khao_sat_bureau.py` | Có |
| 3 | `docs/02-khao-sat-bureau.md` | Có |
| 4 | `docs/evidence/02-khao-sat-bureau/evidence.json` | Có |
| 5 | `docs/evidence/02-khao-sat-bureau/figures/01…11-*.png` | Có |
| 6 | `README.md` · `plans/.../nhat-ky-thuc-thi.md` | Có |

---

## 12. Definition of Done riêng

Ngoài **18 mục** của hợp đồng chung, STEP 1.3 phải đạt thêm:

| # | |
|---|---|
| 1 | Hạt dòng của **cả hai** bảng được **đo** và khai báo, không giả định |
| 2 | Gate **2.7** PASS — khẳng định `bureau_balance` không có `SK_ID_CURR` |
| 3 | K6a, K6b, K7a có con số cụ thể, kể cả khi bằng 0 |
| 4 | K8a và K8b đều báo cáo, phân biệt rõ **trực tiếp** và **gián tiếp** |
| 5 | Đúng **11** figure, khớp danh sách cố định |
| 6 | **0** phép nối ngoài K8b |
| 7 | **0** thống kê của cột đo lường gộp lên cấp khách hàng |
