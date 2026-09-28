# Khảo sát `bureau` và `bureau_balance` — STEP 1.3

**Ngày lập:** 2026-09-27
**PHASE 1 · STEP 1.3** — ENTITY + PANEL THÁNG, quan hệ hai tầng
**Hợp đồng:** [chung](../plans/260925-roadmap-phase-0-10/hop-dong-chung-step-1-3-1-5.md) · [phụ lục 1.3](../plans/260925-roadmap-phase-0-10/phu-luc-step-1-3-bureau.md)

> ## Tài liệu này là QUAN SÁT MÔ TẢ — `NON-PARAMETER`
>
> **Không một con số nào trong đây là tham số tiền xử lý.** Mọi thống kê tính trên **toàn
> bộ** hai bảng, tức đã bao gồm phần dữ liệu sẽ trở thành **Holdout**. Nếu PHASE 2 lấy một
> con số từ đây làm tham số, **đó là rò rỉ sang Holdout** — DEC-028, DEC-029.
>
> Tài liệu **không** kết luận rò rỉ (STEP 1.7), **không** định nghĩa ngữ nghĩa thời gian
> (STEP 1.6), **không** tổng hợp feature, **không** đề xuất xử lý (PHASE 2).

---

## 0. Xuất xứ

| Mục | Giá trị |
|---|---|
| `data/raw/bureau.csv` | `9d799143423f280720cf51c1bfbbab2a0422da8ff2763335bb30bf43155494f7` |
| `data/raw/bureau_balance.csv` | `33e09f06174c26f0be6b8b7398886c69e7bf0abbb29b4122f7841ffe545729a9` |
| `data/raw/application_train.csv` | `52e96b895b1112e1c853f670e58372719c8441c5ed1c57ac2f7fad559d784f5f` |
| Script | `scripts/khao_sat_bureau.py` |
| SHA-256 script | `fcd2096995925cbae33f5714db3d640454b0034ab9a6fcd7f2b33e91fe289074` |
| Module chung | `scripts/khao_sat_chung.py` · `a0d19bd42aa66c5cff16f89b2cc4de14e2875ff66d3ac0b9810d898fd513f4ff` |
| Từ điển | `docs/tu-dien-du-lieu.md` |
| `NGAY_LAP` | `2026-09-27` |
| Python · pandas · numpy · matplotlib | `3.12.4` · `2.2.3` · `2.5.3` · `3.11.2` |
| Toàn vẹn 8 file thô | **DAT 8/8 SHA-256** |

Tài liệu là **build output**. Chạy lại trên cùng dữ liệu thô, cùng mã nguồn, cùng môi
trường và cùng `NGAY_LAP` cho ra file **giống từng byte**. Không con số nào gõ tay.

## 1. Hạt dữ liệu và quan hệ — đọc trước mọi con số

| Bảng | Kiểu hạt | Một dòng là gì | Khóa khai báo |
|---|---|---|---|
| `bureau` | **ENTITY** | 1 dong = 1 khoan vay o to chuc tin dung khac | `SK_ID_BUREAU` |
| `bureau_balance` | **PANEL THÁNG** | 1 dong = 1 thang cua 1 khoan vay | `SK_ID_BUREAU`, `MONTHS_BALANCE` |

```
bureau_balance  --SK_ID_BUREAU-->  bureau  --SK_ID_CURR-->  application_train
  (PANEL THÁNG)                    (ENTITY)                  (KHÁCH HÀNG)
```

**`bureau_balance` KHÔNG có cột `SK_ID_CURR`.** Nó là bảng duy nhất trong sáu bảng phụ như
vậy. Độ phủ khách hàng của nó là **gián tiếp**, bắt buộc đi qua `bureau`. **Cấm** join trực
tiếp `bureau_balance` → `application_train`: hai bảng không có khóa chung.

Hệ quả khi đọc tài liệu: một thống kê của `bureau_balance` là thống kê **ở hạt tháng**,
không phải ở hạt khách hàng. Không đọc nó như đặc điểm của khách hàng.

## 2. `bureau` — ENTITY

### Schema — `bureau`

| Mục | Giá trị |
|---|---|
| Số dòng | **1.716.428** |
| Số cột | **17** |
| Số cột dtype `float64` | 8 |
| Số cột dtype `int32` | 4 |
| Số cột dtype `int64` | 2 |
| Số cột dtype `object` | 3 |
| Cột không có `NaN` | 10 / 17 |

| # | Cột | dtype | Phân biệt | `NaN` | Tỷ lệ `NaN` | Mô tả chính thức |
|---:|---|---|---:|---:|---:|---|
| 1 | `SK_ID_CURR` | `int32` | 305.811 | 0 | 0,00 % | ID of loan in our sample - one loan in our sample can have 0,1,2 or more related previous credits in credit bureau |
| 2 | `SK_ID_BUREAU` | `int32` | 1.716.428 | 0 | 0,00 % | Recoded ID of previous Credit Bureau credit related to our loan (unique coding for each loan application) |
| 3 | `CREDIT_ACTIVE` | `object` | 4 | 0 | 0,00 % | Status of the Credit Bureau (CB) reported credits |
| 4 | `CREDIT_CURRENCY` | `object` | 4 | 0 | 0,00 % | Recoded currency of the Credit Bureau credit |
| 5 | `DAYS_CREDIT` | `int32` | 2.923 | 0 | 0,00 % | How many days before current application did client apply for Credit Bureau credit |
| 6 | `CREDIT_DAY_OVERDUE` | `int32` | 942 | 0 | 0,00 % | Number of days past due on CB credit at the time of application for related loan in our sample |
| 7 | `DAYS_CREDIT_ENDDATE` | `float64` | 14.096 | 105.553 | 6,15 % | Remaining duration of CB credit (in days) at the time of application in Home Credit |
| 8 | `DAYS_ENDDATE_FACT` | `float64` | 2.917 | 633.653 | 36,92 % | Days since CB credit ended at the time of application in Home Credit (only for closed credit) |
| 9 | `AMT_CREDIT_MAX_OVERDUE` | `float64` | 68.251 | 1.124.488 | 65,51 % | Maximal amount overdue on the Credit Bureau credit so far (at application date of loan in our sample) |
| 10 | `CNT_CREDIT_PROLONG` | `int64` | 10 | 0 | 0,00 % | How many times was the Credit Bureau credit prolonged |
| 11 | `AMT_CREDIT_SUM` | `float64` | 236.708 | 13 | 0,00 % | Current credit amount for the Credit Bureau credit |
| 12 | `AMT_CREDIT_SUM_DEBT` | `float64` | 226.537 | 257.669 | 15,01 % | Current debt on Credit Bureau credit |
| 13 | `AMT_CREDIT_SUM_LIMIT` | `float64` | 51.726 | 591.780 | 34,48 % | Current credit limit of credit card reported in Credit Bureau |
| 14 | `AMT_CREDIT_SUM_OVERDUE` | `float64` | 1.616 | 0 | 0,00 % | Current amount overdue on Credit Bureau credit |
| 15 | `CREDIT_TYPE` | `object` | 15 | 0 | 0,00 % | Type of Credit Bureau credit (Car, cash,...) |
| 16 | `DAYS_CREDIT_UPDATE` | `int64` | 2.982 | 0 | 0,00 % | How many days before loan application did last information about the Credit Bureau credit come |
| 17 | `AMT_ANNUITY` | `float64` | 40.321 | 1.226.791 | 71,47 % | Annuity of the Credit Bureau credit |

### Khóa và trùng lặp — `bureau`

| Mục | Giá trị |
|---|---|
| Khóa khai báo | `SK_ID_BUREAU` |
| Tổ hợp khóa phân biệt | **1.716.428** |
| Trùng lặp trên khóa | 0 |
| Trùng lặp toàn bộ cột | 0 |
| **Khóa duy nhất** | **ĐẠT** |

### Phân phối cột dtype số — `bureau`

| Cột | count | min | p1 | p25 | median | p75 | p99 | max | mean | std | skew | `=0` | `<0` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `SK_ID_CURR` | 1.716.428 | 100001,00 | 103618,00 | 188866,75 | 278055,00 | 367426,00 | 452744,00 | 456255,00 | 278214,93 | 102938,56 | 0,00 | 0 | 0 |
| `SK_ID_BUREAU` | 1.716.428 | 5000000,00 | 5018307,27 | 5463953,75 | 5926303,50 | 6385681,25 | 6825133,73 | 6843457,00 | 5924434,49 | 532265,73 | -0,01 | 0 | 0 |
| `DAYS_CREDIT` | 1.716.428 | -2922,00 | -2867,00 | -1666,00 | -987,00 | -474,00 | -38,00 | 0,00 | -1142,11 | 795,16 | -0,58 | 25 | 1.716.403 |
| `CREDIT_DAY_OVERDUE` | 1.716.428 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 2792,00 | 0,82 | 36,54 | 55,93 | 1.712.211 | 0 |
| `DAYS_CREDIT_ENDDATE` | 1.610.875 | -42060,00 | -2571,00 | -1138,00 | -330,00 | 474,00 | 31029,00 | 31199,00 | 510,52 | 4994,22 | 5,13 | 883 | 1.007.389 |
| `DAYS_ENDDATE_FACT` | 1.082.775 | -42023,00 | -2639,00 | -1489,00 | -897,00 | -425,00 | -24,00 | 0,00 | -1017,44 | 714,01 | -0,77 | 64 | 1.082.711 |
| `AMT_CREDIT_MAX_OVERDUE` | 591.940 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 41988,75 | 115987185,00 | 3825,42 | 206031,61 | 470,91 | 470.650 | 0 |
| `CNT_CREDIT_PROLONG` | 1.716.428 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 9,00 | 0,01 | 0,10 | 20,32 | 1.707.314 | 0 |
| `AMT_CREDIT_SUM` | 1.716.415 | 0,00 | 0,00 | 51300,00 | 125518,50 | 315000,00 | 3700916,10 | 585000000,00 | 354994,59 | 1149811,34 | 124,59 | 66.582 | 0 |
| `AMT_CREDIT_SUM_DEBT` | 1.458.759 | -4705600,32 | 0,00 | 0,00 | 0,00 | 40153,50 | 2259728,46 | 170100000,00 | 137085,12 | 677401,13 | 36,41 | 1.016.434 | 8.418 |
| `AMT_CREDIT_SUM_LIMIT` | 1.124.648 | -586406,11 | 0,00 | 0,00 | 0,00 | 0,00 | 199620,56 | 4705600,32 | 6229,51 | 45032,03 | 18,03 | 1.050.142 | 351 |
| `AMT_CREDIT_SUM_OVERDUE` | 1.716.428 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 3756681,00 | 37,91 | 5937,65 | 403,24 | 1.712.270 | 0 |
| `DAYS_CREDIT_UPDATE` | 1.716.428 | -41947,00 | -2531,00 | -908,00 | -395,00 | -33,00 | -3,00 | 372,00 | -593,75 | 720,75 | -11,33 | 605 | 1.715.806 |
| `AMT_ANNUITY` | 489.637 | 0,00 | 0,00 | 0,00 | 0,00 | 13500,00 | 118451,88 | 118453423,50 | 15712,76 | 325826,95 | 212,54 | 256.915 | 0 |

### Phân phối cột dtype `object` — `bureau`

**`CREDIT_ACTIVE`** — cardinality 4, hiển thị đầy đủ

| Hạng mục | Số | Tỷ lệ |
|---|---:|---:|
| Closed | 1.079.273 | 62,88 % |
| Active | 630.607 | 36,74 % |
| Sold | 6.527 | 0,38 % |
| Bad debt | 21 | 0,00 % |

**`CREDIT_CURRENCY`** — cardinality 4, hiển thị đầy đủ

| Hạng mục | Số | Tỷ lệ |
|---|---:|---:|
| currency 1 | 1.715.020 | 99,92 % |
| currency 2 | 1.224 | 0,07 % |
| currency 3 | 174 | 0,01 % |
| currency 4 | 10 | 0,00 % |

**`CREDIT_TYPE`** — cardinality 15, hiển thị đầy đủ

| Hạng mục | Số | Tỷ lệ |
|---|---:|---:|
| Consumer credit | 1.251.615 | 72,92 % |
| Credit card | 402.195 | 23,43 % |
| Car loan | 27.690 | 1,61 % |
| Mortgage | 18.391 | 1,07 % |
| Microloan | 12.413 | 0,72 % |
| Loan for business development | 1.975 | 0,12 % |
| Another type of loan | 1.017 | 0,06 % |
| Unknown type of loan | 555 | 0,03 % |
| Loan for working capital replenishment | 469 | 0,03 % |
| Cash loan (non-earmarked) | 56 | 0,00 % |
| Real estate loan | 27 | 0,00 % |
| Loan for the purchase of equipment | 19 | 0,00 % |
| Loan for purchase of shares (margin lending) | 4 | 0,00 % |
| Interbank credit | 1 | 0,00 % |
| Mobile operator loan | 1 | 0,00 % |

## 3. `bureau_balance` — PANEL THÁNG

### Schema — `bureau_balance`

| Mục | Giá trị |
|---|---|
| Số dòng | **27.299.925** |
| Số cột | **3** |
| Số cột dtype `category` | 1 |
| Số cột dtype `int32` | 1 |
| Số cột dtype `int8` | 1 |
| Cột không có `NaN` | 3 / 3 |

| # | Cột | dtype | Phân biệt | `NaN` | Tỷ lệ `NaN` | Mô tả chính thức |
|---:|---|---|---:|---:|---:|---|
| 1 | `SK_ID_BUREAU` | `int32` | 817.395 | 0 | 0,00 % | Recoded ID of Credit Bureau credit (unique coding for each application) - use this to join to CREDIT_BUREAU table |
| 2 | `MONTHS_BALANCE` | `int8` | 97 | 0 | 0,00 % | Month of balance relative to application date (-1 means the freshest balance date) |
| 3 | `STATUS` | `category` | 8 | 0 | 0,00 % | Status of Credit Bureau loan during the month (active, closed, DPD0-30, [C means closed, X means status unknown, 0 means no DPD, 1 means maximal did during month between 1-30, 2 means DPD 31-60, 5 means DPD 120+ or sold or written off ] ) |

### Khóa và trùng lặp — `bureau_balance`

| Mục | Giá trị |
|---|---|
| Khóa khai báo | `SK_ID_BUREAU`, `MONTHS_BALANCE` |
| Tổ hợp khóa phân biệt | **27.299.925** |
| Trùng lặp trên khóa | 0 |
| Trùng lặp toàn bộ cột | 0 |
| **Khóa duy nhất** | **ĐẠT** |

### Phân phối cột dtype số — `bureau_balance`

| Cột | count | min | p1 | p25 | median | p75 | p99 | max | mean | std | skew | `=0` | `<0` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `SK_ID_BUREAU` | 27.299.925 | 5001709,00 | 5011999,00 | 5730933,00 | 6070821,00 | 6431951,00 | 6828171,00 | 6842888,00 | 6036297,33 | 492348,86 | -0,37 | 0 | 0 |
| `MONTHS_BALANCE` | 27.299.925 | -96,00 | -91,00 | -46,00 | -25,00 | -11,00 | 0,00 | 0,00 | -30,74 | 23,86 | -0,76 | 610.965 | 26.688.960 |

### Phân phối cột dtype `object` — `bureau_balance`

**`STATUS`** — cardinality 8, hiển thị đầy đủ

| Hạng mục | Số | Tỷ lệ |
|---|---:|---:|
| C | 13.646.993 | 49,99 % |
| 0 | 7.499.507 | 27,47 % |
| X | 5.810.482 | 21,28 % |
| 1 | 242.347 | 0,89 % |
| 5 | 62.406 | 0,23 % |
| 2 | 23.419 | 0,09 % |
| 3 | 8.924 | 0,03 % |
| 4 | 5.847 | 0,02 % |

## 4. K — quan hệ khóa và độ phủ

### Join registry

Mọi phép nối khai đủ **sáu trường** theo mục 4.1 hợp đồng chung. Ngoài các mục dưới đây,
**không** có phép nối nào khác trong STEP 1.3.

| Tên | `source_grain` | `target_grain` | `join_key` | `purpose` | `expected_cardinality` | `output_purpose` | Cột mang qua |
|---|---|---|---|---|---|---|---|
| **K8b** | PANEL THANG - bureau_balance | KHACH HANG - application_train | `SK_ID_BUREAU -> bureau -> SK_ID_CURR (hai chang)` | `coverage` | N:1 chang mot, N:1 chang hai | dem so SK_ID_CURR phan biet duoc phu | `SK_ID_BUREAU`, `SK_ID_CURR` |
| **K6a / K7a** | PANEL THANG - bureau_balance | ENTITY - bureau | `SK_ID_BUREAU` | `key_relationship` | N:1 | kiem toan ven - dem mo coi va cha khong con | `SK_ID_BUREAU` |
| **K6b** | ENTITY - bureau | KHACH HANG - application_train | `SK_ID_CURR` | `key_relationship` | N:1 | kiem toan ven - dem mo coi | `SK_ID_CURR` |

**Không cột đo lường nào đi qua bất kỳ phép nối nào.** Mọi `cot_mang_qua` đều là cột khóa.

### K2 — khóa `NaN`

| Khóa | Số `NaN` |
|---|---:|
| `bureau.SK_ID_BUREAU` | 0 |
| `bureau.SK_ID_CURR` | 0 |
| `bureau_balance.MONTHS_BALANCE` | 0 |
| `bureau_balance.SK_ID_BUREAU` | 0 |

### K3 — cardinality

| Mục | Giá trị |
|---|---:|
| `bureau.SK_ID_BUREAU_phan_biet` | 1.716.428 |
| `bureau.SK_ID_CURR_phan_biet` | 305.811 |
| `bureau_balance.SK_ID_BUREAU_phan_biet` | 817.395 |

### K5 — bằng chứng quan hệ một-nhiều

Đây là **cardinality ở hạt hiện tại** — đếm dòng con trên mỗi khóa cha. **Không** phải
aggregation feature: không gộp giá trị của bất kỳ cột đo lường nào.

| Đại lượng | count | min | p25 | median | p75 | p99 | max | mean |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| K5a — tháng / khoản vay | 817.395 | 1 | 13,0 | 26,0 | 48,0 | 97,0 | 97 | 33,40 |
| K5b — khoản vay / khách | 305.811 | 1 | 2,0 | 4,0 | 8,0 | 21,0 | 116 | 5,61 |

### K6, K7 — toàn vẹn tham chiếu

| Mục | Số |
|---|---:|
| **K6a** — `SK_ID_BUREAU` ở `bureau_balance` **không** có ở `bureau` | 43.041 |
| **K6b** — `SK_ID_CURR` ở `bureau` **không** có ở `application_train` | 42.320 |
| **K7a** — `SK_ID_BUREAU` ở `bureau` **không** có tháng nào | 942.074 |

### K8 — độ phủ khách hàng

| Mục | Số | Tỷ lệ |
|---|---:|---:|
| Mẫu số — `application_train` | **307.511** | 100 % |
| **K8a** — `bureau`, trực tiếp | **305.811** | 99,45 % |
| **K8b** — `bureau_balance`, **gián tiếp qua `bureau`** | **134.542** | 43,75 % |

**Bất biến `K8b ≤ K8a`: ĐẠT.** Khách hàng được `bureau_balance` phủ bắt buộc là **tập con** của khách được `bureau` phủ, vì đường đi qua `bureau`.

**K9.** KHONG AP DUNG cho STEP 1.3. Hai bang o hai tang khac nhau va chi chia se mot khoa duy nhat SK_ID_BUREAU; quan he do da duoc do day du o K6a va K7a. Cau hoi chong lan giua hai bang cung kieu hat chi co y nghia o STEP 1.5.

## 5. G — anomaly inventory

Hai bảng **tách riêng**. Mỗi mục đủ năm trường và một dòng bàn giao. Không mục nào mang
phán quyết. **Không sửa, không clip, không impute, không loại bỏ.**

> **G1 là SÀNG LỌC, không phải kết luận.** HEURISTIC SCREENING RULE. Mot finding G1 la candidate sentinel / candidate anomaly, KHONG phai ket luan rang gia tri do la sentinel, la bat thuong, hay la loi du lieu. Y nghia ngu nghia chua duoc xac dinh va duoc ban giao xuong sau.

Kích hoạt khi thoả **một** trong bốn điều kiện: `mode < p1` · `mode > p99` · `mode == max` · `mode == min`.

**Loại trừ theo vai trò cột.** STRUCTURAL EXCLUSION theo vai tro cot. G1 chi sang loc cot DO LUONG; cot khoa va cot muc tieu khong phai bien do luong. Danh sach suy tu metadata nguon RAW_FILE_SPECS.key_columns cong TARGET_COLUMN neu bang co, KHONG hard-code danh sach rieng.

| Bảng | Cột không tham gia G1 |
|---|---|
| `bureau` | `SK_ID_BUREAU`, `SK_ID_CURR` |
| `bureau_balance` | `SK_ID_BUREAU` |

**Hạn chế phương pháp đã biết — ghi nhận, không sửa trong STEP 1.3.**

1. Sentinel nam GIUA dai gia tri ma khong phai cuc tri thi bon dieu kien khong bat duoc. Cach tinh lai p1/p99 sau khi loai mode KHONG duoc hien thuc hoa. Cau hoi mo.
2. Hai nhanh cuc tri co failure mode tren bien NHI PHAN va bien BI CHAN: voi cot chi nhan {0, 1} ma 0 chiem da so thi mode == min la he qua hien nhien cua mien gia tri, khong phai tin hieu sentinel. Da ghi nhan tu STEP 1.2; Owner KHONG phe duyet va them dieu kien. Ban giao PHASE 2.

### `bureau` — 47 mục

| # | Loại | Cột | Bằng chứng | Số bản ghi | Tỷ lệ | Bàn giao |
|---:|---|---|---|---:|---:|---|
| 1 | G1 candidate anomaly - candidate sentinel | `AMT_ANNUITY` | mode = 0.0; kich hoat boi: mode == min; p1 = 0.0, p99 = 118451.88000000006, min = 0.0, max = 118453423.5, median = 0.0 | 256.915 | 52,47 % | `handoff for PHASE 2` |
| 2 | G1 candidate anomaly - candidate sentinel | `AMT_CREDIT_MAX_OVERDUE` | mode = 0.0; kich hoat boi: mode == min; p1 = 0.0, p99 = 41988.745349999976, min = 0.0, max = 115987185.0, median = 0.0 | 470.650 | 79,51 % | `handoff for PHASE 2` |
| 3 | G1 candidate anomaly - candidate sentinel | `AMT_CREDIT_SUM` | mode = 0.0; kich hoat boi: mode == min; p1 = 0.0, p99 = 3700916.0999999824, min = 0.0, max = 585000000.0, median = 125518.5 | 66.582 | 3,88 % | `handoff for PHASE 2` |
| 4 | G1 candidate anomaly - candidate sentinel | `AMT_CREDIT_SUM_OVERDUE` | mode = 0.0; kich hoat boi: mode == min; p1 = 0.0, p99 = 0.0, min = 0.0, max = 3756681.0, median = 0.0 | 1.712.270 | 99,76 % | `handoff for PHASE 2` |
| 5 | G1 candidate anomaly - candidate sentinel | `CNT_CREDIT_PROLONG` | mode = 0; kich hoat boi: mode == min; p1 = 0.0, p99 = 0.0, min = 0, max = 9, median = 0.0 | 1.707.314 | 99,47 % | `handoff for PHASE 2` |
| 6 | G1 candidate anomaly - candidate sentinel | `CREDIT_DAY_OVERDUE` | mode = 0; kich hoat boi: mode == min; p1 = 0.0, p99 = 0.0, min = 0, max = 2792, median = 0.0 | 1.712.211 | 99,75 % | `handoff for PHASE 2` |
| 7 | G2 observed anomaly - co gia tri am | `AMT_CREDIT_SUM_DEBT` | min = -4705600.32; mo ta chinh thuc: Current debt on Credit Bureau credit | 8.418 | 0,58 % | `handoff for STEP 1.6 va PHASE 2` |
| 8 | G2 observed anomaly - co gia tri am | `AMT_CREDIT_SUM_LIMIT` | min = -586406.115; mo ta chinh thuc: Current credit limit of credit card reported in Credit Bureau | 351 | 0,03 % | `handoff for STEP 1.6 va PHASE 2` |
| 9 | G2 observed anomaly - co gia tri am | `DAYS_CREDIT` | min = -2922; mo ta chinh thuc: How many days before current application did client apply for Credit Bureau credit | 1.716.403 | 100,00 % | `handoff for STEP 1.6 va PHASE 2` |
| 10 | G2 observed anomaly - co gia tri am | `DAYS_CREDIT_ENDDATE` | min = -42060.0; mo ta chinh thuc: Remaining duration of CB credit (in days) at the time of application in Home Credit | 1.007.389 | 62,54 % | `handoff for STEP 1.6 va PHASE 2` |
| 11 | G2 observed anomaly - co gia tri am | `DAYS_CREDIT_UPDATE` | min = -41947; mo ta chinh thuc: How many days before loan application did last information about the Credit Bureau credit come | 1.715.806 | 99,96 % | `handoff for STEP 1.6 va PHASE 2` |
| 12 | G2 observed anomaly - co gia tri am | `DAYS_ENDDATE_FACT` | min = -42023.0; mo ta chinh thuc: Days since CB credit ended at the time of application in Home Credit (only for closed credit) | 1.082.711 | 99,99 % | `handoff for STEP 1.6 va PHASE 2` |
| 13 | G3 observed anomaly - ty le gia tri 0 cao | `AMT_CREDIT_SUM_OVERDUE` | ty le 0 = 0.997578; mo ta: Current amount overdue on Credit Bureau credit | 1.712.270 | 99,76 % | `handoff for PHASE 2` |
| 14 | G3 observed anomaly - ty le gia tri 0 cao | `CREDIT_DAY_OVERDUE` | ty le 0 = 0.997543; mo ta: Number of days past due on CB credit at the time of application for related loan in our sample | 1.712.211 | 99,75 % | `handoff for PHASE 2` |
| 15 | G3 observed anomaly - ty le gia tri 0 cao | `CNT_CREDIT_PROLONG` | ty le 0 = 0.994690; mo ta: How many times was the Credit Bureau credit prolonged | 1.707.314 | 99,47 % | `handoff for PHASE 2` |
| 16 | G3 observed anomaly - ty le gia tri 0 cao | `AMT_CREDIT_SUM_LIMIT` | ty le 0 = 0.933752; mo ta: Current credit limit of credit card reported in Credit Bureau | 1.050.142 | 93,38 % | `handoff for PHASE 2` |
| 17 | G3 observed anomaly - ty le gia tri 0 cao | `AMT_CREDIT_MAX_OVERDUE` | ty le 0 = 0.795097; mo ta: Maximal amount overdue on the Credit Bureau credit so far (at application date of loan in our sample) | 470.650 | 79,51 % | `handoff for PHASE 2` |
| 18 | G3 observed anomaly - ty le gia tri 0 cao | `AMT_CREDIT_SUM_DEBT` | ty le 0 = 0.696780; mo ta: Current debt on Credit Bureau credit | 1.016.434 | 69,68 % | `handoff for PHASE 2` |
| 19 | G3 observed anomaly - ty le gia tri 0 cao | `AMT_ANNUITY` | ty le 0 = 0.524705; mo ta: Annuity of the Credit Bureau credit | 256.915 | 52,47 % | `handoff for PHASE 2` |
| 20 | G3 observed anomaly - ty le gia tri 0 cao | `AMT_CREDIT_SUM` | ty le 0 = 0.038791; mo ta: Current credit amount for the Credit Bureau credit | 66.582 | 3,88 % | `handoff for PHASE 2` |
| 21 | G3 observed anomaly - ty le gia tri 0 cao | `DAYS_CREDIT_ENDDATE` | ty le 0 = 0.000548; mo ta: Remaining duration of CB credit (in days) at the time of application in Home Credit | 883 | 0,05 % | `handoff for PHASE 2` |
| 22 | G3 observed anomaly - ty le gia tri 0 cao | `DAYS_CREDIT_UPDATE` | ty le 0 = 0.000352; mo ta: How many days before loan application did last information about the Credit Bureau credit come | 605 | 0,04 % | `handoff for PHASE 2` |
| 23 | G3 observed anomaly - ty le gia tri 0 cao | `DAYS_ENDDATE_FACT` | ty le 0 = 0.000059; mo ta: Days since CB credit ended at the time of application in Home Credit (only for closed credit) | 64 | 0,01 % | `handoff for PHASE 2` |
| 24 | G3 observed anomaly - ty le gia tri 0 cao | `DAYS_CREDIT` | ty le 0 = 0.000015; mo ta: How many days before current application did client apply for Credit Bureau credit | 25 | 0,00 % | `handoff for PHASE 2` |
| 25 | G4 candidate anomaly - hang muc lech voi mo ta | `CREDIT_ACTIVE` | hang muc 'Closed': khong xuat hien trong mo ta chinh thuc | 1.079.273 | 62,88 % | `handoff for PHASE 2` |
| 26 | G4 candidate anomaly - hang muc lech voi mo ta | `CREDIT_ACTIVE` | hang muc 'Active': khong xuat hien trong mo ta chinh thuc | 630.607 | 36,74 % | `handoff for PHASE 2` |
| 27 | G4 candidate anomaly - hang muc lech voi mo ta | `CREDIT_ACTIVE` | hang muc 'Sold': khong xuat hien trong mo ta chinh thuc | 6.527 | 0,38 % | `handoff for PHASE 2` |
| 28 | G4 candidate anomaly - hang muc lech voi mo ta | `CREDIT_ACTIVE` | hang muc 'Bad debt': khong xuat hien trong mo ta chinh thuc | 21 | 0,00 % | `handoff for PHASE 2` |
| 29 | G4 candidate anomaly - hang muc lech voi mo ta | `CREDIT_CURRENCY` | hang muc 'currency 1': khong xuat hien trong mo ta chinh thuc | 1.715.020 | 99,92 % | `handoff for PHASE 2` |
| 30 | G4 candidate anomaly - hang muc lech voi mo ta | `CREDIT_CURRENCY` | hang muc 'currency 2': khong xuat hien trong mo ta chinh thuc | 1.224 | 0,07 % | `handoff for PHASE 2` |
| 31 | G4 candidate anomaly - hang muc lech voi mo ta | `CREDIT_CURRENCY` | hang muc 'currency 3': khong xuat hien trong mo ta chinh thuc | 174 | 0,01 % | `handoff for PHASE 2` |
| 32 | G4 candidate anomaly - hang muc lech voi mo ta | `CREDIT_CURRENCY` | hang muc 'currency 4': khong xuat hien trong mo ta chinh thuc | 10 | 0,00 % | `handoff for PHASE 2` |
| 33 | G4 candidate anomaly - hang muc lech voi mo ta | `CREDIT_TYPE` | hang muc 'Consumer credit': khong xuat hien trong mo ta chinh thuc | 1.251.615 | 72,92 % | `handoff for PHASE 2` |
| 34 | G4 candidate anomaly - hang muc lech voi mo ta | `CREDIT_TYPE` | hang muc 'Credit card': khong xuat hien trong mo ta chinh thuc | 402.195 | 23,43 % | `handoff for PHASE 2` |
| 35 | G4 candidate anomaly - hang muc lech voi mo ta | `CREDIT_TYPE` | hang muc 'Car loan': khong xuat hien trong mo ta chinh thuc | 27.690 | 1,61 % | `handoff for PHASE 2` |
| 36 | G4 candidate anomaly - hang muc lech voi mo ta | `CREDIT_TYPE` | hang muc 'Mortgage': khong xuat hien trong mo ta chinh thuc | 18.391 | 1,07 % | `handoff for PHASE 2` |
| 37 | G4 candidate anomaly - hang muc lech voi mo ta | `CREDIT_TYPE` | hang muc 'Microloan': khong xuat hien trong mo ta chinh thuc | 12.413 | 0,72 % | `handoff for PHASE 2` |
| 38 | G4 candidate anomaly - hang muc lech voi mo ta | `CREDIT_TYPE` | hang muc 'Loan for business development': khong xuat hien trong mo ta chinh thuc | 1.975 | 0,12 % | `handoff for PHASE 2` |
| 39 | G4 candidate anomaly - hang muc lech voi mo ta | `CREDIT_TYPE` | hang muc 'Another type of loan': khong xuat hien trong mo ta chinh thuc | 1.017 | 0,06 % | `handoff for PHASE 2` |
| 40 | G4 candidate anomaly - hang muc lech voi mo ta | `CREDIT_TYPE` | hang muc 'Unknown type of loan': khong xuat hien trong mo ta chinh thuc | 555 | 0,03 % | `handoff for PHASE 2` |
| 41 | G4 candidate anomaly - hang muc lech voi mo ta | `CREDIT_TYPE` | hang muc 'Loan for working capital replenishment': khong xuat hien trong mo ta chinh thuc | 469 | 0,03 % | `handoff for PHASE 2` |
| 42 | G4 candidate anomaly - hang muc lech voi mo ta | `CREDIT_TYPE` | hang muc 'Cash loan (non-earmarked)': khong xuat hien trong mo ta chinh thuc | 56 | 0,00 % | `handoff for PHASE 2` |
| 43 | G4 candidate anomaly - hang muc lech voi mo ta | `CREDIT_TYPE` | hang muc 'Real estate loan': khong xuat hien trong mo ta chinh thuc | 27 | 0,00 % | `handoff for PHASE 2` |
| 44 | G4 candidate anomaly - hang muc lech voi mo ta | `CREDIT_TYPE` | hang muc 'Loan for the purchase of equipment': khong xuat hien trong mo ta chinh thuc | 19 | 0,00 % | `handoff for PHASE 2` |
| 45 | G4 candidate anomaly - hang muc lech voi mo ta | `CREDIT_TYPE` | hang muc 'Loan for purchase of shares (margin lending)': khong xuat hien trong mo ta chinh thuc | 4 | 0,00 % | `handoff for PHASE 2` |
| 46 | G4 candidate anomaly - hang muc lech voi mo ta | `CREDIT_TYPE` | hang muc 'Interbank credit': khong xuat hien trong mo ta chinh thuc | 1 | 0,00 % | `handoff for PHASE 2` |
| 47 | G4 candidate anomaly - hang muc lech voi mo ta | `CREDIT_TYPE` | hang muc 'Mobile operator loan': khong xuat hien trong mo ta chinh thuc | 1 | 0,00 % | `handoff for PHASE 2` |

### `bureau_balance` — 3 mục

| # | Loại | Cột | Bằng chứng | Số bản ghi | Tỷ lệ | Bàn giao |
|---:|---|---|---|---:|---:|---|
| 1 | G2 observed anomaly - co gia tri am | `MONTHS_BALANCE` | min = -96; mo ta chinh thuc: Month of balance relative to application date (-1 means the freshest balance date) | 26.688.960 | 97,76 % | `handoff for STEP 1.6 va PHASE 2` |
| 2 | G3 observed anomaly - ty le gia tri 0 cao | `MONTHS_BALANCE` | ty le 0 = 0.022380; mo ta: Month of balance relative to application date (-1 means the freshest balance date) | 610.965 | 2,24 % | `handoff for PHASE 2` |
| 3 | G4 candidate anomaly - hang muc lech voi mo ta | `STATUS` | hang muc '4': khong xuat hien trong mo ta chinh thuc | 5.847 | 0,02 % | `handoff for PHASE 2` |

**G8.** KHONG AP DUNG trong lan chay nay: tu dien chinh thuc khong khai bao quan he cong/tru giua cac cot duoi dang may doc duoc. Kiem thu cong ban giao PHASE 2.

## 6. Figure

Đúng **11** figure theo FIXED FIGURE INVENTORY Owner duyệt 2026-09-27.
Inclusion **không** phải phát biểu về độ quan trọng.

**Gate figure 07.** Cardinality `STATUS` đo trên toàn bộ dữ liệu: **8**; ngưỡng đọc được: 50. Kết quả: **DOC DUOC** → render **toàn bộ** giá trị `STATUS`, không rút gọn.

![01-bureau-missingness.png](evidence/02-khao-sat-bureau/figures/01-bureau-missingness.png)

![02-bureau-amt.png](evidence/02-khao-sat-bureau/figures/02-bureau-amt.png)

![03-bureau-days.png](evidence/02-khao-sat-bureau/figures/03-bureau-days.png)

![04-bureau-credit-active.png](evidence/02-khao-sat-bureau/figures/04-bureau-credit-active.png)

![05-bureau-credit-type.png](evidence/02-khao-sat-bureau/figures/05-bureau-credit-type.png)

![06-bureau-currency.png](evidence/02-khao-sat-bureau/figures/06-bureau-currency.png)

![07-balance-status.png](evidence/02-khao-sat-bureau/figures/07-balance-status.png)

![08-balance-months.png](evidence/02-khao-sat-bureau/figures/08-balance-months.png)

![09-months-per-loan.png](evidence/02-khao-sat-bureau/figures/09-months-per-loan.png)

![10-loans-per-customer.png](evidence/02-khao-sat-bureau/figures/10-loans-per-customer.png)

![11-coverage.png](evidence/02-khao-sat-bureau/figures/11-coverage.png)

---

## Findings

Chỉ quan sát. Không khuyến nghị xử lý.

1. `bureau` có 1.716.428 dòng trên 1.716.428 `SK_ID_BUREAU` phân biệt; khóa **duy nhất**.
2. `bureau_balance` có 27.299.925 dòng trên 817.395 `SK_ID_BUREAU` phân biệt; khóa `SK_ID_BUREAU` + `MONTHS_BALANCE` **duy nhất**.
3. Trung vị **26,0** tháng trên mỗi khoản vay, tối đa 97.
4. Trung vị **4,0** khoản vay trên mỗi khách, tối đa 116.
5. Độ phủ: `bureau` phủ **99,45 %** khách hàng; `bureau_balance` phủ **43,75 %** qua `bureau`.
6. Toàn vẹn tham chiếu: K6a = 43.041, K6b = 42.320, K7a = 942.074.
7. Anomaly inventory: `bureau` 47 mục, `bureau_balance` 3 mục — tất cả ở trạng thái quan sát hoặc ứng viên, đều có đích bàn giao.

## Bàn giao

| Nội dung | Đích |
|---|---|
| Miền giá trị `MONTHS_BALANCE`, `DAYS_CREDIT`, `DAYS_CREDIT_ENDDATE`, `DAYS_ENDDATE_FACT`, `DAYS_CREDIT_UPDATE` — để định nghĩa ngữ nghĩa thời gian | **STEP 1.6** |
| Các cột có giá trị âm — cột nào hợp lệ theo ngữ nghĩa cần STEP 1.6 phán định | **STEP 1.6** |
| Anomaly inventory kèm bằng chứng | **STEP 1.7** và **PHASE 2** |
| Hạn chế phương pháp của G1 trên biến nhị phân và biến bị chặn | **PHASE 2** |
| Bảng missingness — **đầu vào** cho quyết định, không phải quyết định | **PHASE 2** |
| Quan hệ hai tầng và cardinality K5a/K5b — đầu vào cho thiết kế tổng hợp | **PHASE 2** |
| Độ phủ K8a = 305.811, K8b = 134.542 — mẫu số bảng độ phủ | **STEP 1.8** |
| Quan hệ cộng/trừ giữa các cột — cần đọc thủ công | **PHASE 2** |

Mọi mục trên là **câu hỏi mở**, không phải việc đã làm.

---

**STEP 1.3 — tài liệu mô tả. Không quyết định tiền xử lý, không tổng hợp feature, không
kết luận rò rỉ, không định nghĩa ngữ nghĩa thời gian, không tham số mô hình.**
