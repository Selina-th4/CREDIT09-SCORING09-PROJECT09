# Khảo sát `POS_CASH_balance` và `credit_card_balance` — STEP 1.5

**Ngày lập:** 2026-09-28
**PHASE 1 · STEP 1.5** — hai bảng cùng kiểu hạt PANEL THÁNG
**Hợp đồng:** [chung](../plans/260925-roadmap-phase-0-10/hop-dong-chung-step-1-3-1-5.md) · [phụ lục 1.5](../plans/260925-roadmap-phase-0-10/phu-luc-step-1-5-pos-card.md) · [kế hoạch 1.5](../plans/260925-roadmap-phase-0-10/ke-hoach-thuc-thi-step-1-5.md)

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
| `data/raw/POS_CASH_balance.csv` | `0e13bc573ffa8fc29b3f00d975e557143193a405d675b0e4694b06fbdffcb0cd` |
| `data/raw/credit_card_balance.csv` | `a9cdc48900d55131c90f3128b991859aeb94ca1326fb5f4d1624b9fd03782247` |
| `data/raw/application_train.csv` | `52e96b895b1112e1c853f670e58372719c8441c5ed1c57ac2f7fad559d784f5f` |
| Script | `scripts/khao_sat_pos_card.py` |
| SHA-256 script | `2b95695447d68f46891df6357c02ec4e2b0c950281d5971a9356fa11d9cc6d0b` |
| Module chung | `scripts/khao_sat_chung.py` · `a0d19bd42aa66c5cff16f89b2cc4de14e2875ff66d3ac0b9810d898fd513f4ff` |
| Từ điển | `docs/tu-dien-du-lieu.md` |
| `NGAY_LAP` | `2026-09-28` |
| Python · pandas · numpy · matplotlib | `3.12.4` · `2.2.3` · `2.5.3` · `3.11.2` |
| Toàn vẹn 8 file thô | **DAT 8/8 SHA-256** |

Tài liệu là **build output**. Chạy lại trên cùng dữ liệu thô, cùng mã nguồn, cùng môi
trường và cùng `NGAY_LAP` cho ra file **giống từng byte**. Không con số nào gõ tay.

## 1. Hạt dữ liệu và khóa — đọc trước mọi con số

| Bảng | Kiểu hạt | Một dòng là gì |
|---|---|---|
| `POS_CASH_balance` | **PANEL THANG** | 1 dong = 1 ban ghi MONTHS_BALANCE thuoc mot SK_ID_PREV |
| `credit_card_balance` | **PANEL THANG** | 1 dong = 1 ban ghi MONTHS_BALANCE thuoc mot SK_ID_PREV |

### Ba khái niệm khóa — không được trộn

| # | Khái niệm | Giá trị ở STEP 1.5 |
|---:|---|---|
| 1 | **Khóa khai báo / định danh cấu trúc** | `SK_ID_CURR` + `SK_ID_PREV` — **quan sát được là KHÔNG duy nhất** ở cả hai bảng |
| 2 | **Tập khóa ứng viên** | năm tập, đo hết ở mục 6 |
| 3 | **Khóa duy nhất quan sát được ở hạt thô hiện tại** | `SK_ID_PREV` + `MONTHS_BALANCE` |

`[QUAN SÁT]` Khoa khai bao KHONG duy nhat. Khoa duy nhat quan sat duoc la (SK_ID_PREV, MONTHS_BALANCE). KHONG goi day la natural key hay business key - du lieu chi chung minh tinh duy nhat, khong chung minh y nghia nghiep vu.

**1 dòng KHÔNG phải 1 customer-month.** Đo được:

| Bảng | Tổ hợp (khách, tháng) phân biệt | Số dòng | Duy nhất | Tối đa `SK_ID_PREV` trên một cặp | Số cặp có nhiều hơn một |
|---|---:|---:|:-:|---:|---:|
| `POS_CASH_balance` | 8.592.907 | 10.001.358 | **không** | 9 | 1.210.424 (14,09 %) |
| `credit_card_balance` | 3.833.171 | 3.840.312 | **không** | 4 | 7.102 (0,19 %) |

Hệ quả khi đọc tài liệu: một thống kê của hai bảng này là thống kê **ở hạt tháng của một
hợp đồng**, không phải ở hạt khách hàng. Không đọc nó như đặc điểm của khách hàng.

## 2. Cột chung và cột riêng

Hai bảng có **6 cột chung tổng cộng**: **4 cột chung ngoài khóa** và **2 cột khóa**.

| Nhóm | Số | Cột |
|---|---:|---|
| **Cột chung ngoài khóa** | **4** | `MONTHS_BALANCE` · `NAME_CONTRACT_STATUS` · `SK_DPD` · `SK_DPD_DEF` |
| **Cột khóa** | **2** | `SK_ID_PREV` · `SK_ID_CURR` |
| **Tổng** | **6** | |

Cột chỉ có ở `POS_CASH_balance` — **2**: `CNT_INSTALMENT`, `CNT_INSTALMENT_FUTURE`.

Cột chỉ có ở `credit_card_balance` — **17**: `AMT_BALANCE`, `AMT_CREDIT_LIMIT_ACTUAL`, `AMT_DRAWINGS_ATM_CURRENT`, `AMT_DRAWINGS_CURRENT`, `AMT_DRAWINGS_OTHER_CURRENT`, `AMT_DRAWINGS_POS_CURRENT`, `AMT_INST_MIN_REGULARITY`, `AMT_PAYMENT_CURRENT`, `AMT_PAYMENT_TOTAL_CURRENT`, `AMT_RECEIVABLE_PRINCIPAL`, `AMT_RECIVABLE`, `AMT_TOTAL_RECEIVABLE`, `CNT_DRAWINGS_ATM_CURRENT`, `CNT_DRAWINGS_CURRENT`, `CNT_DRAWINGS_OTHER_CURRENT`, `CNT_DRAWINGS_POS_CURRENT`, `CNT_INSTALMENT_MATURE_CUM`.

`[QUAN SÁT]` `AMT_RECIVABLE` là **cách viết trong dữ liệu gốc**, thiếu
chữ `E`. Giữ nguyên, không sửa, không đổi tên. Ghi nhận như đặc điểm của nguồn.

**Cấm** gộp `POS_CASH_balance` và `credit_card_balance` thành một bảng, và **cấm** nối hai bảng lại với nhau. Bốn cột chung ngoài khóa cho phép **so sánh song song** ở mức mô
tả; so sánh đó không phải kiểm định thống kê và không phải kết luận.

## 3. Schema và missingness

### Schema — `POS_CASH_balance`

| Mục | Giá trị |
|---|---|
| Số dòng | **10.001.358** |
| Số cột | **8** |
| Số cột dtype `category` | 1 |
| Số cột dtype `float64` | 2 |
| Số cột dtype `int16` | 2 |
| Số cột dtype `int32` | 2 |
| Số cột dtype `int8` | 1 |
| Cột không có `NaN` | 6 / 8 |

| # | Cột | dtype | Phân biệt | `NaN` | Tỷ lệ `NaN` | Mô tả chính thức |
|---:|---|---|---:|---:|---:|---|
| 1 | `SK_ID_PREV` | `int32` | 936.325 | 0 | 0,00 % | ID of previous credit in Home Credit related to loan in our sample. (One loan in our sample can have 0,1,2 or more previous loans in Home Credit) |
| 2 | `SK_ID_CURR` | `int32` | 337.252 | 0 | 0,00 % | ID of loan in our sample |
| 3 | `MONTHS_BALANCE` | `int8` | 96 | 0 | 0,00 % | Month of balance relative to application date (-1 means the information to the freshest monthly snapshot, 0 means the information at application - often it will be the same as -1 as many banks are not updating the information to Credit Bureau regularly ) |
| 4 | `CNT_INSTALMENT` | `float64` | 73 | 26.071 | 0,26 % | Term of previous credit (can change over time) |
| 5 | `CNT_INSTALMENT_FUTURE` | `float64` | 79 | 26.087 | 0,26 % | Installments left to pay on the previous credit |
| 6 | `NAME_CONTRACT_STATUS` | `category` | 9 | 0 | 0,00 % | Contract status during the month |
| 7 | `SK_DPD` | `int16` | 3.400 | 0 | 0,00 % | DPD (days past due) during the month of previous credit |
| 8 | `SK_DPD_DEF` | `int16` | 2.307 | 0 | 0,00 % | DPD during the month with tolerance (debts with low loan amounts are ignored) of the previous credit |

### Schema — `credit_card_balance`

| Mục | Giá trị |
|---|---|
| Số dòng | **3.840.312** |
| Số cột | **23** |
| Số cột dtype `category` | 1 |
| Số cột dtype `float64` | 15 |
| Số cột dtype `int16` | 3 |
| Số cột dtype `int32` | 3 |
| Số cột dtype `int8` | 1 |
| Cột không có `NaN` | 14 / 23 |

| # | Cột | dtype | Phân biệt | `NaN` | Tỷ lệ `NaN` | Mô tả chính thức |
|---:|---|---|---:|---:|---:|---|
| 1 | `SK_ID_PREV` | `int32` | 104.307 | 0 | 0,00 % | ID of previous credit in Home credit related to loan in our sample. (One loan in our sample can have 0,1,2 or more previous loans in Home Credit) |
| 2 | `SK_ID_CURR` | `int32` | 103.558 | 0 | 0,00 % | ID of loan in our sample |
| 3 | `MONTHS_BALANCE` | `int8` | 96 | 0 | 0,00 % | Month of balance relative to application date (-1 means the freshest balance date) |
| 4 | `AMT_BALANCE` | `float64` | 1.347.904 | 0 | 0,00 % | Balance during the month of previous credit |
| 5 | `AMT_CREDIT_LIMIT_ACTUAL` | `int32` | 181 | 0 | 0,00 % | Credit card limit during the month of the previous credit |
| 6 | `AMT_DRAWINGS_ATM_CURRENT` | `float64` | 2.267 | 749.816 | 19,52 % | Amount drawing at ATM during the month of the previous credit |
| 7 | `AMT_DRAWINGS_CURRENT` | `float64` | 187.005 | 0 | 0,00 % | Amount drawing during the month of the previous credit |
| 8 | `AMT_DRAWINGS_OTHER_CURRENT` | `float64` | 1.832 | 749.816 | 19,52 % | Amount of other drawings during the month of the previous credit |
| 9 | `AMT_DRAWINGS_POS_CURRENT` | `float64` | 168.748 | 749.816 | 19,52 % | Amount drawing or buying goods during the month of the previous credit |
| 10 | `AMT_INST_MIN_REGULARITY` | `float64` | 312.266 | 305.236 | 7,95 % | Minimal installment for this month of the previous credit |
| 11 | `AMT_PAYMENT_CURRENT` | `float64` | 163.209 | 767.988 | 20,00 % | How much did the client pay during the month on the previous credit |
| 12 | `AMT_PAYMENT_TOTAL_CURRENT` | `float64` | 182.957 | 0 | 0,00 % | How much did the client pay during the month in total on the previous credit |
| 13 | `AMT_RECEIVABLE_PRINCIPAL` | `float64` | 1.195.839 | 0 | 0,00 % | Amount receivable for principal on the previous credit |
| 14 | `AMT_RECIVABLE` | `float64` | 1.338.878 | 0 | 0,00 % | Amount receivable on the previous credit |
| 15 | `AMT_TOTAL_RECEIVABLE` | `float64` | 1.339.008 | 0 | 0,00 % | Total amount receivable on the previous credit |
| 16 | `CNT_DRAWINGS_ATM_CURRENT` | `float64` | 44 | 749.816 | 19,52 % | Number of drawings at ATM during this month on the previous credit |
| 17 | `CNT_DRAWINGS_CURRENT` | `int16` | 129 | 0 | 0,00 % | Number of drawings during this month on the previous credit |
| 18 | `CNT_DRAWINGS_OTHER_CURRENT` | `float64` | 11 | 749.816 | 19,52 % | Number of other drawings during this month on the previous credit |
| 19 | `CNT_DRAWINGS_POS_CURRENT` | `float64` | 133 | 749.816 | 19,52 % | Number of drawings for goods during this month on the previous credit |
| 20 | `CNT_INSTALMENT_MATURE_CUM` | `float64` | 121 | 305.236 | 7,95 % | Number of paid installments on the previous credit |
| 21 | `NAME_CONTRACT_STATUS` | `category` | 7 | 0 | 0,00 % | Contract status (active signed,...) on the previous credit |
| 22 | `SK_DPD` | `int16` | 917 | 0 | 0,00 % | DPD (Days past due) during the month on the previous credit |
| 23 | `SK_DPD_DEF` | `int16` | 378 | 0 | 0,00 % | DPD (Days past due) during the month with tolerance (debts with low loan amounts are ignored) of the previous credit |

## 4. Phân phối cột số

### Phân phối cột dtype số — `POS_CASH_balance`

| Cột | count | min | p1 | p25 | median | p75 | p99 | max | mean | std | skew | `=0` | `<0` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `SK_ID_PREV` | 10.001.358 | 1000001,00 | 1011901,00 | 1434405,00 | 1896565,00 | 2368963,00 | 2824223,00 | 2843499,00 | 1903216,60 | 535846,53 | 0,04 | 0 | 0 |
| `SK_ID_CURR` | 10.001.358 | 100001,00 | 103540,00 | 189550,00 | 278654,00 | 367429,00 | 452772,00 | 456255,00 | 278403,86 | 102763,75 | -0,00 | 0 | 0 |
| `MONTHS_BALANCE` | 10.001.358 | -96,00 | -94,00 | -54,00 | -28,00 | -13,00 | -2,00 | -1,00 | -35,01 | 26,07 | -0,67 | 0 | 10.001.358 |
| `CNT_INSTALMENT` | 9.975.287 | 1,00 | 4,00 | 10,00 | 12,00 | 24,00 | 60,00 | 92,00 | 17,09 | 12,00 | 1,60 | 0 | 0 |
| `CNT_INSTALMENT_FUTURE` | 9.975.271 | 0,00 | 0,00 | 3,00 | 7,00 | 14,00 | 53,00 | 85,00 | 10,48 | 11,11 | 1,85 | 1.185.960 | 0 |
| `SK_DPD` | 10.001.358 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 235,00 | 4231,00 | 11,61 | 132,71 | 14,90 | 9.706.131 | 0 |
| `SK_DPD_DEF` | 10.001.358 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 1,00 | 3595,00 | 0,65 | 32,76 | 66,34 | 9.887.389 | 0 |

### Phân phối cột dtype số — `credit_card_balance`

| Cột | count | min | p1 | p25 | median | p75 | p99 | max | mean | std | skew | `=0` | `<0` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `SK_ID_PREV` | 3.840.312 | 1000018,00 | 1010017,00 | 1434385,00 | 1897122,00 | 2369327,75 | 2825323,00 | 2843496,00 | 1904503,59 | 536469,47 | 0,04 | 0 | 0 |
| `SK_ID_CURR` | 3.840.312 | 100006,00 | 103570,00 | 189517,00 | 278396,00 | 367580,00 | 452749,00 | 456250,00 | 278324,21 | 102704,48 | -0,00 | 0 | 0 |
| `MONTHS_BALANCE` | 3.840.312 | -96,00 | -93,00 | -55,00 | -28,00 | -11,00 | -1,00 | -1,00 | -34,52 | 26,67 | -0,60 | 0 | 3.840.312 |
| `AMT_BALANCE` | 3.840.312 | -420250,18 | 0,00 | 0,00 | 0,00 | 89046,69 | 466295,12 | 1505902,19 | 58300,16 | 106307,03 | 2,92 | 2.156.420 | 2.345 |
| `AMT_CREDIT_LIMIT_ACTUAL` | 3.840.312 | 0,00 | 0,00 | 45000,00 | 112500,00 | 180000,00 | 765000,00 | 1350000,00 | 153807,96 | 165145,70 | 2,06 | 753.823 | 0 |
| `AMT_DRAWINGS_ATM_CURRENT` | 3.090.496 | -6827,31 | 0,00 | 0,00 | 0,00 | 0,00 | 135000,00 | 2115000,00 | 5961,32 | 28225,69 | 9,66 | 2.665.718 | 1 |
| `AMT_DRAWINGS_CURRENT` | 3.840.312 | -6211,62 | 0,00 | 0,00 | 0,00 | 0,00 | 157500,00 | 2287098,31 | 7433,39 | 33846,08 | 10,07 | 3.223.443 | 3 |
| `AMT_DRAWINGS_OTHER_CURRENT` | 3.090.496 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 1529847,00 | 288,17 | 8201,99 | 50,57 | 3.078.163 | 0 |
| `AMT_DRAWINGS_POS_CURRENT` | 3.090.496 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 77080,61 | 2239274,16 | 2968,80 | 20796,89 | 19,42 | 2.825.595 | 0 |
| `AMT_INST_MIN_REGULARITY` | 3.535.076 | 0,00 | 0,00 | 0,00 | 0,00 | 6633,91 | 23312,80 | 202882,01 | 3540,20 | 5600,15 | 2,49 | 1.928.864 | 0 |
| `AMT_PAYMENT_CURRENT` | 3.072.324 | 0,00 | 0,00 | 152,37 | 2702,70 | 9000,00 | 150617,43 | 4289207,45 | 10280,54 | 36078,08 | 12,99 | 390.507 | 0 |
| `AMT_PAYMENT_TOTAL_CURRENT` | 3.840.312 | 0,00 | 0,00 | 0,00 | 0,00 | 6750,00 | 128614,93 | 4278315,69 | 7588,86 | 32005,99 | 14,48 | 2.172.223 | 0 |
| `AMT_RECEIVABLE_PRINCIPAL` | 3.840.312 | -423305,82 | 0,00 | 0,00 | 0,00 | 85359,24 | 448121,83 | 1472316,79 | 55965,88 | 102533,62 | 2,94 | 2.296.167 | 2.428 |
| `AMT_RECIVABLE` | 3.840.312 | -420250,18 | -487,26 | 0,00 | 0,00 | 88899,49 | 464023,86 | 1493338,19 | 58088,81 | 105965,37 | 2,91 | 2.113.816 | 109.338 |
| `AMT_TOTAL_RECEIVABLE` | 3.840.312 | -420250,18 | -486,63 | 0,00 | 0,00 | 88914,51 | 464025,51 | 1493338,19 | 58098,29 | 105971,80 | 2,91 | 2.113.643 | 109.330 |
| `CNT_DRAWINGS_ATM_CURRENT` | 3.090.496 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 5,00 | 51,00 | 0,31 | 1,10 | 6,91 | 2.665.718 | 0 |
| `CNT_DRAWINGS_CURRENT` | 3.840.312 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 14,00 | 165,00 | 0,70 | 3,19 | 10,64 | 3.229.952 | 0 |
| `CNT_DRAWINGS_OTHER_CURRENT` | 3.090.496 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 12,00 | 0,00 | 0,08 | 26,32 | 3.077.688 | 0 |
| `CNT_DRAWINGS_POS_CURRENT` | 3.090.496 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 14,00 | 165,00 | 0,56 | 3,24 | 11,35 | 2.825.594 | 0 |
| `CNT_INSTALMENT_MATURE_CUM` | 3.535.076 | 0,00 | 0,00 | 4,00 | 15,00 | 32,00 | 80,00 | 120,00 | 20,83 | 20,05 | 1,08 | 551.467 | 0 |
| `SK_DPD` | 3.840.312 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 274,00 | 3260,00 | 9,28 | 97,52 | 12,95 | 3.686.957 | 0 |
| `SK_DPD_DEF` | 3.840.312 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 1,00 | 3260,00 | 0,33 | 21,48 | 89,83 | 3.750.972 | 0 |

## 5. Phân phối cột hạng mục

Liệt kê **riêng từng bảng**. **Cấm hợp nhất tập giá trị.** Không gán ý nghĩa nghiệp vụ,
không xếp theo mức rủi ro, không nhóm mã.

**`POS_CASH_balance` · `NAME_CONTRACT_STATUS`** — cardinality 9

| Hạng mục | Số | Tỷ lệ |
|---|---:|---:|
| Active | 9.151.119 | 91,50 % |
| Completed | 744.883 | 7,45 % |
| Signed | 87.260 | 0,87 % |
| Demand | 7.065 | 0,07 % |
| Returned to the store | 5.461 | 0,05 % |
| Approved | 4.917 | 0,05 % |
| Amortized debt | 636 | 0,01 % |
| Canceled | 15 | 0,00 % |
| XNA | 2 | 0,00 % |

**`credit_card_balance` · `NAME_CONTRACT_STATUS`** — cardinality 7

| Hạng mục | Số | Tỷ lệ |
|---|---:|---:|
| Active | 3.698.436 | 96,31 % |
| Completed | 128.918 | 3,36 % |
| Signed | 11.058 | 0,29 % |
| Demand | 1.365 | 0,04 % |
| Sent proposal | 513 | 0,01 % |
| Refused | 17 | 0,00 % |
| Approved | 5 | 0,00 % |

## 6. Trùng lặp trên các tập khóa

`[QUAN SÁT]` trung_lap_tren_khoa dem theo keep=False tuc SO DONG THUOC NHOM TRUNG. so_dong_doi_ra_keep_first dem theo keep='first' tuc SO DONG DOI RA. Hai dinh nghia cho hai con so khac nhau, khong duoc tron.

### `POS_CASH_balance` — năm tập khóa ứng viên

| # | Tập khóa | Tổ hợp phân biệt | Dòng dôi ra | Dòng thuộc nhóm trùng | Duy nhất |
|---:|---|---:|---:|---:|:-:|
| 1 | `SK_ID_PREV` | 936.325 | 9.065.033 | 9.992.302 | **không** |
| 2 | `SK_ID_CURR`, `SK_ID_PREV` | 936.325 | 9.065.033 | 9.992.302 | **không** |
| 3 | `SK_ID_PREV`, `MONTHS_BALANCE` | 10.001.358 | 0 | 0 | có |
| 4 | `SK_ID_PREV`, `SK_ID_CURR`, `MONTHS_BALANCE` | 10.001.358 | 0 | 0 | có |
| 5 | toàn bộ 8 cột | 10.001.358 | 0 | 0 | có |

### `credit_card_balance` — năm tập khóa ứng viên

| # | Tập khóa | Tổ hợp phân biệt | Dòng dôi ra | Dòng thuộc nhóm trùng | Duy nhất |
|---:|---|---:|---:|---:|:-:|
| 1 | `SK_ID_PREV` | 104.307 | 3.736.005 | 3.839.590 | **không** |
| 2 | `SK_ID_CURR`, `SK_ID_PREV` | 104.307 | 3.736.005 | 3.839.590 | **không** |
| 3 | `SK_ID_PREV`, `MONTHS_BALANCE` | 3.840.312 | 0 | 0 | có |
| 4 | `SK_ID_PREV`, `SK_ID_CURR`, `MONTHS_BALANCE` | 3.840.312 | 0 | 0 | có |
| 5 | toàn bộ 23 cột | 3.840.312 | 0 | 0 | có |

## 7. K — quan hệ khóa và độ phủ

### Join registry

Join registry của STEP 1.5 **rỗng**, và đó là **kết quả hợp lệ**, không phải thiếu sót.

`[QUAN SÁT]` RONG. STEP 1.5 khong can mot phep noi pandas nao cho bo cau hoi da chot. K8a va K8b la membership check; K9a va K9b la phep kiem tren Index. Registry rong la KET QUA HOP LE, khong phai thieu sot. CAM tao phep noi gia chi de registry khong rong. Phat bieu nay gioi han o STEP 1.5 voi bo cau hoi hien tai, khong phai lenh cam vinh vien moi phep noi o moi STEP.

### K2 — khóa `NaN`

| Khóa | Số `NaN` |
|---|---:|
| `POS_CASH_balance.MONTHS_BALANCE` | 0 |
| `POS_CASH_balance.SK_ID_CURR` | 0 |
| `POS_CASH_balance.SK_ID_PREV` | 0 |
| `credit_card_balance.MONTHS_BALANCE` | 0 |
| `credit_card_balance.SK_ID_CURR` | 0 |
| `credit_card_balance.SK_ID_PREV` | 0 |

### K3 — cardinality

| Mục | Giá trị |
|---|---:|
| `POS_CASH_balance.SK_ID_CURR_phan_biet` | 337.252 |
| `POS_CASH_balance.SK_ID_PREV_phan_biet` | 936.325 |
| `credit_card_balance.SK_ID_CURR_phan_biet` | 103.558 |
| `credit_card_balance.SK_ID_PREV_phan_biet` | 104.307 |

### K5 — số tháng trên mỗi `SK_ID_PREV`

Đây là **cardinality ở hạt hiện tại** — đếm dòng con trên mỗi khóa cha. **Không** phải
aggregation feature: không gộp giá trị của bất kỳ cột đo lường nào.

| Đại lượng | count | min | p25 | median | p75 | p99 | max | mean | tổng |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| K5a — POS_CASH_balance | 936.325 | 1 | 7,0 | 10,0 | 13,0 | 33,0 | 96 | 10,68 | 10.001.358 |
| K5b — credit_card_balance | 104.307 | 1 | 10,0 | 21,0 | 74,0 | 96,0 | 96 | 36,82 | 3.840.312 |

### Miền giá trị `MONTHS_BALANCE` — chỉ mô tả thô

| Bảng | Giá trị phân biệt | min | max | Liên tục |
|---|---:|---:|---:|:-:|
| `POS_CASH_balance` | 96 | -96 | -1 | có |
| `credit_card_balance` | 96 | -96 | -1 | có |

### Chẩn đoán liên tục chuỗi tháng — **chẩn đoán cấu trúc, không phải feature**

| Bảng | Số `SK_ID_PREV` | Có tháng trùng | Có lỗ hổng | Tỷ lệ có lỗ hổng |
|---|---:|---:|---:|---:|
| `POS_CASH_balance` | 936.325 | 0 | 1.950 | 0,208 % |
| `credit_card_balance` | 104.307 | 0 | 14 | 0,013 % |

`[QUAN SÁT]` CHAN DOAN CAU TRUC. KHONG phai feature, khong phai feature cap khach hang, khong sinh cot dau ra, khong dung cho model, khong dien giai nghiep vu, khong ket luan ngu nghia thoi gian, khong ket luan ro ri. Nguyen nhan cua cac chuoi co lo hong KHONG duoc tu giai thich - ban giao PHASE 2.

### K6 — mồ côi so với `application_train`

| Mục | Số |
|---|---:|
| `POS_CASH_balance_khong_co_o_application_train` | 47.808 |
| `credit_card_balance_khong_co_o_application_train` | 16.653 |

### K8 — độ phủ khách hàng

| Mục | Số | Tỷ lệ |
|---|---:|---:|
| Mẫu số — `application_train` | **307.511** | 100 % |
| **K8a** — `POS_CASH_balance` | **289.444** | 94,12 % |
| **K8b** — `credit_card_balance` | **86.905** | 28,26 % |

**Phương pháp.** MEMBERSHIP CHECK tren SK_ID_CURR bang Index.intersection, KHONG phai phep noi. Ca hai bang mang san SK_ID_CURR trong file tho.

**Bất biến đã bỏ.** K8b <= K8a KHONG ap dung cho STEP 1.5 va khong duoc dua vao bat ky tang kiem dinh nao. Hai bang doc lap, moi con so chi bi chan tren boi mau so. CAM moi bat bien gia dinh POS va CARD tuong duong ve do phu, cardinality hay cau truc.

### K9 — chồng lấn khóa giữa hai bảng

| Đại lượng | Chỉ POS | Chỉ CARD | Cả hai |
|---|---:|---:|---:|
| K9a — `SK_ID_PREV` | 936.325 | 104.307 | 0 |
| K9b — `SK_ID_CURR` | 236.794 | 3.100 | 100.458 |

**K9c — nhất quán tham chiếu.** Số cặp `SK_ID_PREV` đối chiếu được: **0**. Số cặp lệch: **—**. Trạng thái: KHONG AP DUNG vi giao SK_ID_PREV giua hai bang bang 0 - khong co cap nao de doi chieu.

## 8. Ngữ nghĩa `NaN` — `[CHƯA XÁC ĐỊNH]`

Tài liệu **không chốt** ngữ nghĩa `NaN`. **Cấm** thay `NaN` bằng `0`. **Cấm** diễn giải
`NaN` thành *không có giao dịch*, *không có dữ liệu*, hay *không áp dụng*. **Cấm** chọn
chiến lược xử lý ở STEP 1.5. Nhất quán với `docs/00-pham-vi-du-an.md` mục 11 nguyên tắc 8.

### Ba loại vắng mặt — phân biệt, không trộn

| # | Loại | Đo ở đâu |
|---|---|---|
| 1 | Giá trị thiếu trong một bản ghi | mục 3, bảng missingness |
| 2 | Vắng bản ghi (khóa, tháng) | suy từ K5 ở mục 7 |
| 3 | Thưa cấu trúc | chẩn đoán liên tục chuỗi tháng ở mục 7 |

### Khối missing — `POS_CASH_balance`

| Cột | Số `NaN` |
|---|---:|
| `CNT_INSTALMENT` | 26.071 |
| `CNT_INSTALMENT_FUTURE` | 26.087 |

Giao nhau từng cặp — bằng chứng tính đồng khối:

| Cặp cột | Số dòng cùng `NaN` |
|---|---:|
| CNT_INSTALMENT & CNT_INSTALMENT_FUTURE | 25.974 |

### Khối missing — `credit_card_balance`

| Cột | Số `NaN` |
|---|---:|
| `AMT_DRAWINGS_ATM_CURRENT` | 749.816 |
| `AMT_DRAWINGS_OTHER_CURRENT` | 749.816 |
| `AMT_DRAWINGS_POS_CURRENT` | 749.816 |
| `AMT_INST_MIN_REGULARITY` | 305.236 |
| `AMT_PAYMENT_CURRENT` | 767.988 |
| `CNT_DRAWINGS_ATM_CURRENT` | 749.816 |
| `CNT_DRAWINGS_OTHER_CURRENT` | 749.816 |
| `CNT_DRAWINGS_POS_CURRENT` | 749.816 |
| `CNT_INSTALMENT_MATURE_CUM` | 305.236 |

Giao nhau từng cặp — bằng chứng tính đồng khối:

| Cặp cột | Số dòng cùng `NaN` |
|---|---:|
| AMT_DRAWINGS_ATM_CURRENT & AMT_DRAWINGS_OTHER_CURRENT | 749.816 |
| AMT_DRAWINGS_ATM_CURRENT & AMT_DRAWINGS_POS_CURRENT | 749.816 |
| AMT_DRAWINGS_ATM_CURRENT & AMT_INST_MIN_REGULARITY | 262.650 |
| AMT_DRAWINGS_ATM_CURRENT & AMT_PAYMENT_CURRENT | 722.223 |
| AMT_DRAWINGS_ATM_CURRENT & CNT_DRAWINGS_ATM_CURRENT | 749.816 |
| AMT_DRAWINGS_ATM_CURRENT & CNT_DRAWINGS_OTHER_CURRENT | 749.816 |
| AMT_DRAWINGS_ATM_CURRENT & CNT_DRAWINGS_POS_CURRENT | 749.816 |
| AMT_DRAWINGS_ATM_CURRENT & CNT_INSTALMENT_MATURE_CUM | 262.650 |
| AMT_DRAWINGS_OTHER_CURRENT & AMT_DRAWINGS_POS_CURRENT | 749.816 |
| AMT_DRAWINGS_OTHER_CURRENT & AMT_INST_MIN_REGULARITY | 262.650 |
| AMT_DRAWINGS_OTHER_CURRENT & AMT_PAYMENT_CURRENT | 722.223 |
| AMT_DRAWINGS_OTHER_CURRENT & CNT_DRAWINGS_ATM_CURRENT | 749.816 |
| AMT_DRAWINGS_OTHER_CURRENT & CNT_DRAWINGS_OTHER_CURRENT | 749.816 |
| AMT_DRAWINGS_OTHER_CURRENT & CNT_DRAWINGS_POS_CURRENT | 749.816 |
| AMT_DRAWINGS_OTHER_CURRENT & CNT_INSTALMENT_MATURE_CUM | 262.650 |
| AMT_DRAWINGS_POS_CURRENT & AMT_INST_MIN_REGULARITY | 262.650 |
| AMT_DRAWINGS_POS_CURRENT & AMT_PAYMENT_CURRENT | 722.223 |
| AMT_DRAWINGS_POS_CURRENT & CNT_DRAWINGS_ATM_CURRENT | 749.816 |
| AMT_DRAWINGS_POS_CURRENT & CNT_DRAWINGS_OTHER_CURRENT | 749.816 |
| AMT_DRAWINGS_POS_CURRENT & CNT_DRAWINGS_POS_CURRENT | 749.816 |
| AMT_DRAWINGS_POS_CURRENT & CNT_INSTALMENT_MATURE_CUM | 262.650 |
| AMT_INST_MIN_REGULARITY & AMT_PAYMENT_CURRENT | 255.222 |
| AMT_INST_MIN_REGULARITY & CNT_DRAWINGS_ATM_CURRENT | 262.650 |
| AMT_INST_MIN_REGULARITY & CNT_DRAWINGS_OTHER_CURRENT | 262.650 |
| AMT_INST_MIN_REGULARITY & CNT_DRAWINGS_POS_CURRENT | 262.650 |
| AMT_INST_MIN_REGULARITY & CNT_INSTALMENT_MATURE_CUM | 305.236 |
| AMT_PAYMENT_CURRENT & CNT_DRAWINGS_ATM_CURRENT | 722.223 |
| AMT_PAYMENT_CURRENT & CNT_DRAWINGS_OTHER_CURRENT | 722.223 |
| AMT_PAYMENT_CURRENT & CNT_DRAWINGS_POS_CURRENT | 722.223 |
| AMT_PAYMENT_CURRENT & CNT_INSTALMENT_MATURE_CUM | 255.222 |
| CNT_DRAWINGS_ATM_CURRENT & CNT_DRAWINGS_OTHER_CURRENT | 749.816 |
| CNT_DRAWINGS_ATM_CURRENT & CNT_DRAWINGS_POS_CURRENT | 749.816 |
| CNT_DRAWINGS_ATM_CURRENT & CNT_INSTALMENT_MATURE_CUM | 262.650 |
| CNT_DRAWINGS_OTHER_CURRENT & CNT_DRAWINGS_POS_CURRENT | 749.816 |
| CNT_DRAWINGS_OTHER_CURRENT & CNT_INSTALMENT_MATURE_CUM | 262.650 |
| CNT_DRAWINGS_POS_CURRENT & CNT_INSTALMENT_MATURE_CUM | 262.650 |

### Bằng chứng E1, E2, E3

Mọi liên hệ giữa bằng chứng và giả thuyết dưới đây dùng cách nói **tương thích với**. Tài liệu này **không** phát biểu rằng bằng chứng nào chứng minh giả thuyết nào.

**E1.** Trong **749.816** dòng có `AMT_DRAWINGS_ATM_CURRENT` là
`NaN`, cột tổng `AMT_DRAWINGS_CURRENT` có: `NaN` 0, bằng 0 749.816, khác 0 0. Đối chứng trên phần bù: bằng 0 2.473.627, khác 0 616.869.

**E2.** Tỷ lệ `NaN` theo `MONTHS_BALANCE`, bảng số liệu:

| Cột | tháng -96 | tháng -72 | tháng -48 | tháng -24 | tháng -12 | tháng -6 | tháng -3 | tháng -1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `AMT_DRAWINGS_ATM_CURRENT` | 16,81 % | 10,71 % | 10,75 % | 21,69 % | 27,74 % | 29,40 % | 29,73 % | 20,85 % |
| `AMT_PAYMENT_CURRENT` | 9,38 % | 9,32 % | 10,26 % | 23,63 % | 29,92 % | 30,99 % | 29,86 % | 21,03 % |
| `CNT_INSTALMENT_MATURE_CUM` | 24,74 % | 12,22 % | 11,52 % | 10,42 % | 0,00 % | 0,00 % | 0,00 % | 0,00 % |

**E3.** Phân bố `NAME_CONTRACT_STATUS` của **749.816** dòng thuộc khối:

| Hạng mục | Số |
|---|---:|
| Active | 721.708 |
| Completed | 22.805 |
| Signed | 4.842 |
| Sent proposal | 439 |
| Refused | 17 |
| Approved | 5 |

`[CHƯA XÁC ĐỊNH]` Ngữ nghĩa `NaN` ở mọi khối của cả hai bảng. Từ điển chính thức không
phát biểu ngữ nghĩa `NaN` cho bất kỳ cột nào. Bàn giao **PHASE 2**.

## 9. G — anomaly inventory

Hai bảng **tách riêng**. Mỗi mục đủ năm trường và một dòng bàn giao. Không mục nào mang
phán quyết. **Không sửa, không clip, không impute, không loại bỏ.**

> **G1 là SÀNG LỌC, không phải kết luận.** HEURISTIC SCREENING RULE. Mot finding G1 la candidate sentinel / candidate anomaly, KHONG phai ket luan rang gia tri do la sentinel, la bat thuong, hay la loi du lieu. Y nghia ngu nghia chua duoc xac dinh va duoc ban giao xuong sau.

Kích hoạt khi thoả **một** trong bốn điều kiện: `mode < p1` · `mode > p99` · `mode == max` · `mode == min`.

**Loại trừ theo vai trò cột.** STRUCTURAL EXCLUSION theo vai tro cot. G1 chi sang loc cot DO LUONG; cot khoa va cot muc tieu khong phai bien do luong. Danh sach suy tu metadata nguon RAW_FILE_SPECS.key_columns cong TARGET_COLUMN neu bang co, KHONG hard-code danh sach rieng.

| Bảng | Cột không tham gia G1 |
|---|---|
| `POS_CASH_balance` | `SK_ID_CURR`, `SK_ID_PREV` |
| `credit_card_balance` | `SK_ID_CURR`, `SK_ID_PREV` |

**Hạn chế phương pháp đã biết — ghi nhận, không sửa trong STEP 1.5.**

1. Sentinel nam GIUA dai gia tri ma khong phai cuc tri thi bon dieu kien khong bat duoc. Cach tinh lai p1/p99 sau khi loai mode KHONG duoc hien thuc hoa. Cau hoi mo.
2. Hai nhanh cuc tri co failure mode tren bien NHI PHAN va bien BI CHAN: voi cot chi nhan {0, 1} ma 0 chiem da so thi mode == min la he qua hien nhien cua mien gia tri, khong phai tin hieu sentinel. Da ghi nhan tu STEP 1.2; Owner KHONG phe duyet va them dieu kien. Ban giao PHASE 2.

### `POS_CASH_balance` — 16 mục

| # | Loại | Cột | Bằng chứng | Số bản ghi | Tỷ lệ | Bàn giao |
|---:|---|---|---|---:|---:|---|
| 1 | G1 candidate anomaly - candidate sentinel | `CNT_INSTALMENT_FUTURE` | mode = 0.0; kich hoat boi: mode == min; p1 = 0.0, p99 = 53.0, min = 0.0, max = 85.0, median = 7.0 | 1.185.960 | 11,89 % | `handoff for PHASE 2` |
| 2 | G1 candidate anomaly - candidate sentinel | `SK_DPD` | mode = 0; kich hoat boi: mode == min; p1 = 0.0, p99 = 235.0, min = 0, max = 4231, median = 0.0 | 9.706.131 | 97,05 % | `handoff for PHASE 2` |
| 3 | G1 candidate anomaly - candidate sentinel | `SK_DPD_DEF` | mode = 0; kich hoat boi: mode == min; p1 = 0.0, p99 = 1.0, min = 0, max = 3595, median = 0.0 | 9.887.389 | 98,86 % | `handoff for PHASE 2` |
| 4 | G2 observed anomaly - co gia tri am | `MONTHS_BALANCE` | min = -96; mo ta chinh thuc: Month of balance relative to application date (-1 means the information to the freshest monthly snapshot, 0 means the information at application - often it will be the same as -1 as many banks are not updating the information to Credit Bureau regularly ) | 10.001.358 | 100,00 % | `handoff for STEP 1.6 va PHASE 2` |
| 5 | G3 observed anomaly - ty le gia tri 0 cao | `SK_DPD_DEF` | ty le 0 = 0.988605; mo ta: DPD during the month with tolerance (debts with low loan amounts are ignored) of the previous credit | 9.887.389 | 98,86 % | `handoff for PHASE 2` |
| 6 | G3 observed anomaly - ty le gia tri 0 cao | `SK_DPD` | ty le 0 = 0.970481; mo ta: DPD (days past due) during the month of previous credit | 9.706.131 | 97,05 % | `handoff for PHASE 2` |
| 7 | G3 observed anomaly - ty le gia tri 0 cao | `CNT_INSTALMENT_FUTURE` | ty le 0 = 0.118890; mo ta: Installments left to pay on the previous credit | 1.185.960 | 11,89 % | `handoff for PHASE 2` |
| 8 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_CONTRACT_STATUS` | hang muc 'Active': khong xuat hien trong mo ta chinh thuc | 9.151.119 | 91,50 % | `handoff for PHASE 2` |
| 9 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_CONTRACT_STATUS` | hang muc 'Completed': khong xuat hien trong mo ta chinh thuc | 744.883 | 7,45 % | `handoff for PHASE 2` |
| 10 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_CONTRACT_STATUS` | hang muc 'Signed': khong xuat hien trong mo ta chinh thuc | 87.260 | 0,87 % | `handoff for PHASE 2` |
| 11 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_CONTRACT_STATUS` | hang muc 'Demand': khong xuat hien trong mo ta chinh thuc | 7.065 | 0,07 % | `handoff for PHASE 2` |
| 12 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_CONTRACT_STATUS` | hang muc 'Returned to the store': khong xuat hien trong mo ta chinh thuc | 5.461 | 0,05 % | `handoff for PHASE 2` |
| 13 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_CONTRACT_STATUS` | hang muc 'Approved': khong xuat hien trong mo ta chinh thuc | 4.917 | 0,05 % | `handoff for PHASE 2` |
| 14 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_CONTRACT_STATUS` | hang muc 'Amortized debt': khong xuat hien trong mo ta chinh thuc | 636 | 0,01 % | `handoff for PHASE 2` |
| 15 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_CONTRACT_STATUS` | hang muc 'Canceled': khong xuat hien trong mo ta chinh thuc | 15 | 0,00 % | `handoff for PHASE 2` |
| 16 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_CONTRACT_STATUS` | hang muc 'XNA': khop token can quet; khong xuat hien trong mo ta chinh thuc | 2 | 0,00 % | `handoff for PHASE 2` |

### `credit_card_balance` — 44 mục

| # | Loại | Cột | Bằng chứng | Số bản ghi | Tỷ lệ | Bàn giao |
|---:|---|---|---|---:|---:|---|
| 1 | G1 candidate anomaly - candidate sentinel | `AMT_CREDIT_LIMIT_ACTUAL` | mode = 0; kich hoat boi: mode == min; p1 = 0.0, p99 = 765000.0, min = 0, max = 1350000, median = 112500.0 | 753.823 | 19,63 % | `handoff for PHASE 2` |
| 2 | G1 candidate anomaly - candidate sentinel | `AMT_DRAWINGS_OTHER_CURRENT` | mode = 0.0; kich hoat boi: mode == min; p1 = 0.0, p99 = 0.0, min = 0.0, max = 1529847.0, median = 0.0 | 3.078.163 | 99,60 % | `handoff for PHASE 2` |
| 3 | G1 candidate anomaly - candidate sentinel | `AMT_DRAWINGS_POS_CURRENT` | mode = 0.0; kich hoat boi: mode == min; p1 = 0.0, p99 = 77080.6079999996, min = 0.0, max = 2239274.16, median = 0.0 | 2.825.595 | 91,43 % | `handoff for PHASE 2` |
| 4 | G1 candidate anomaly - candidate sentinel | `AMT_INST_MIN_REGULARITY` | mode = 0.0; kich hoat boi: mode == min; p1 = 0.0, p99 = 23312.80125, min = 0.0, max = 202882.005, median = 0.0 | 1.928.864 | 54,56 % | `handoff for PHASE 2` |
| 5 | G1 candidate anomaly - candidate sentinel | `AMT_PAYMENT_CURRENT` | mode = 0.0; kich hoat boi: mode == min; p1 = 0.0, p99 = 150617.43, min = 0.0, max = 4289207.445, median = 2702.7 | 390.507 | 12,71 % | `handoff for PHASE 2` |
| 6 | G1 candidate anomaly - candidate sentinel | `AMT_PAYMENT_TOTAL_CURRENT` | mode = 0.0; kich hoat boi: mode == min; p1 = 0.0, p99 = 128614.9293000005, min = 0.0, max = 4278315.69, median = 0.0 | 2.172.223 | 56,56 % | `handoff for PHASE 2` |
| 7 | G1 candidate anomaly - candidate sentinel | `CNT_DRAWINGS_ATM_CURRENT` | mode = 0.0; kich hoat boi: mode == min; p1 = 0.0, p99 = 5.0, min = 0.0, max = 51.0, median = 0.0 | 2.665.718 | 86,26 % | `handoff for PHASE 2` |
| 8 | G1 candidate anomaly - candidate sentinel | `CNT_DRAWINGS_CURRENT` | mode = 0; kich hoat boi: mode == min; p1 = 0.0, p99 = 14.0, min = 0, max = 165, median = 0.0 | 3.229.952 | 84,11 % | `handoff for PHASE 2` |
| 9 | G1 candidate anomaly - candidate sentinel | `CNT_DRAWINGS_OTHER_CURRENT` | mode = 0.0; kich hoat boi: mode == min; p1 = 0.0, p99 = 0.0, min = 0.0, max = 12.0, median = 0.0 | 3.077.688 | 99,59 % | `handoff for PHASE 2` |
| 10 | G1 candidate anomaly - candidate sentinel | `CNT_DRAWINGS_POS_CURRENT` | mode = 0.0; kich hoat boi: mode == min; p1 = 0.0, p99 = 14.0, min = 0.0, max = 165.0, median = 0.0 | 2.825.594 | 91,43 % | `handoff for PHASE 2` |
| 11 | G1 candidate anomaly - candidate sentinel | `CNT_INSTALMENT_MATURE_CUM` | mode = 0.0; kich hoat boi: mode == min; p1 = 0.0, p99 = 80.0, min = 0.0, max = 120.0, median = 15.0 | 551.467 | 15,60 % | `handoff for PHASE 2` |
| 12 | G1 candidate anomaly - candidate sentinel | `SK_DPD` | mode = 0; kich hoat boi: mode == min; p1 = 0.0, p99 = 274.0, min = 0, max = 3260, median = 0.0 | 3.686.957 | 96,01 % | `handoff for PHASE 2` |
| 13 | G1 candidate anomaly - candidate sentinel | `SK_DPD_DEF` | mode = 0; kich hoat boi: mode == min; p1 = 0.0, p99 = 1.0, min = 0, max = 3260, median = 0.0 | 3.750.972 | 97,67 % | `handoff for PHASE 2` |
| 14 | G2 observed anomaly - co gia tri am | `AMT_BALANCE` | min = -420250.185; mo ta chinh thuc: Balance during the month of previous credit | 2.345 | 0,06 % | `handoff for STEP 1.6 va PHASE 2` |
| 15 | G2 observed anomaly - co gia tri am | `AMT_DRAWINGS_ATM_CURRENT` | min = -6827.31; mo ta chinh thuc: Amount drawing at ATM during the month of the previous credit | 1 | 0,00 % | `handoff for STEP 1.6 va PHASE 2` |
| 16 | G2 observed anomaly - co gia tri am | `AMT_DRAWINGS_CURRENT` | min = -6211.62; mo ta chinh thuc: Amount drawing during the month of the previous credit | 3 | 0,00 % | `handoff for STEP 1.6 va PHASE 2` |
| 17 | G2 observed anomaly - co gia tri am | `AMT_RECEIVABLE_PRINCIPAL` | min = -423305.82; mo ta chinh thuc: Amount receivable for principal on the previous credit | 2.428 | 0,06 % | `handoff for STEP 1.6 va PHASE 2` |
| 18 | G2 observed anomaly - co gia tri am | `AMT_RECIVABLE` | min = -420250.185; mo ta chinh thuc: Amount receivable on the previous credit | 109.338 | 2,85 % | `handoff for STEP 1.6 va PHASE 2` |
| 19 | G2 observed anomaly - co gia tri am | `AMT_TOTAL_RECEIVABLE` | min = -420250.185; mo ta chinh thuc: Total amount receivable on the previous credit | 109.330 | 2,85 % | `handoff for STEP 1.6 va PHASE 2` |
| 20 | G2 observed anomaly - co gia tri am | `MONTHS_BALANCE` | min = -96; mo ta chinh thuc: Month of balance relative to application date (-1 means the freshest balance date) | 3.840.312 | 100,00 % | `handoff for STEP 1.6 va PHASE 2` |
| 21 | G3 observed anomaly - ty le gia tri 0 cao | `AMT_DRAWINGS_OTHER_CURRENT` | ty le 0 = 0.996009; mo ta: Amount of other drawings during the month of the previous credit | 3.078.163 | 99,60 % | `handoff for PHASE 2` |
| 22 | G3 observed anomaly - ty le gia tri 0 cao | `CNT_DRAWINGS_OTHER_CURRENT` | ty le 0 = 0.995856; mo ta: Number of other drawings during this month on the previous credit | 3.077.688 | 99,59 % | `handoff for PHASE 2` |
| 23 | G3 observed anomaly - ty le gia tri 0 cao | `SK_DPD_DEF` | ty le 0 = 0.976736; mo ta: DPD (Days past due) during the month with tolerance (debts with low loan amounts are ignored) of the previous credit | 3.750.972 | 97,67 % | `handoff for PHASE 2` |
| 24 | G3 observed anomaly - ty le gia tri 0 cao | `SK_DPD` | ty le 0 = 0.960067; mo ta: DPD (Days past due) during the month on the previous credit | 3.686.957 | 96,01 % | `handoff for PHASE 2` |
| 25 | G3 observed anomaly - ty le gia tri 0 cao | `AMT_DRAWINGS_POS_CURRENT` | ty le 0 = 0.914285; mo ta: Amount drawing or buying goods during the month of the previous credit | 2.825.595 | 91,43 % | `handoff for PHASE 2` |
| 26 | G3 observed anomaly - ty le gia tri 0 cao | `CNT_DRAWINGS_POS_CURRENT` | ty le 0 = 0.914285; mo ta: Number of drawings for goods during this month on the previous credit | 2.825.594 | 91,43 % | `handoff for PHASE 2` |
| 27 | G3 observed anomaly - ty le gia tri 0 cao | `AMT_DRAWINGS_ATM_CURRENT` | ty le 0 = 0.862553; mo ta: Amount drawing at ATM during the month of the previous credit | 2.665.718 | 86,26 % | `handoff for PHASE 2` |
| 28 | G3 observed anomaly - ty le gia tri 0 cao | `CNT_DRAWINGS_ATM_CURRENT` | ty le 0 = 0.862553; mo ta: Number of drawings at ATM during this month on the previous credit | 2.665.718 | 86,26 % | `handoff for PHASE 2` |
| 29 | G3 observed anomaly - ty le gia tri 0 cao | `CNT_DRAWINGS_CURRENT` | ty le 0 = 0.841065; mo ta: Number of drawings during this month on the previous credit | 3.229.952 | 84,11 % | `handoff for PHASE 2` |
| 30 | G3 observed anomaly - ty le gia tri 0 cao | `AMT_DRAWINGS_CURRENT` | ty le 0 = 0.839370; mo ta: Amount drawing during the month of the previous credit | 3.223.443 | 83,94 % | `handoff for PHASE 2` |
| 31 | G3 observed anomaly - ty le gia tri 0 cao | `AMT_RECEIVABLE_PRINCIPAL` | ty le 0 = 0.597912; mo ta: Amount receivable for principal on the previous credit | 2.296.167 | 59,79 % | `handoff for PHASE 2` |
| 32 | G3 observed anomaly - ty le gia tri 0 cao | `AMT_PAYMENT_TOTAL_CURRENT` | ty le 0 = 0.565637; mo ta: How much did the client pay during the month in total on the previous credit | 2.172.223 | 56,56 % | `handoff for PHASE 2` |
| 33 | G3 observed anomaly - ty le gia tri 0 cao | `AMT_BALANCE` | ty le 0 = 0.561522; mo ta: Balance during the month of previous credit | 2.156.420 | 56,15 % | `handoff for PHASE 2` |
| 34 | G3 observed anomaly - ty le gia tri 0 cao | `AMT_RECIVABLE` | ty le 0 = 0.550428; mo ta: Amount receivable on the previous credit | 2.113.816 | 55,04 % | `handoff for PHASE 2` |
| 35 | G3 observed anomaly - ty le gia tri 0 cao | `AMT_TOTAL_RECEIVABLE` | ty le 0 = 0.550383; mo ta: Total amount receivable on the previous credit | 2.113.643 | 55,04 % | `handoff for PHASE 2` |
| 36 | G3 observed anomaly - ty le gia tri 0 cao | `AMT_INST_MIN_REGULARITY` | ty le 0 = 0.545636; mo ta: Minimal installment for this month of the previous credit | 1.928.864 | 54,56 % | `handoff for PHASE 2` |
| 37 | G3 observed anomaly - ty le gia tri 0 cao | `AMT_CREDIT_LIMIT_ACTUAL` | ty le 0 = 0.196292; mo ta: Credit card limit during the month of the previous credit | 753.823 | 19,63 % | `handoff for PHASE 2` |
| 38 | G3 observed anomaly - ty le gia tri 0 cao | `CNT_INSTALMENT_MATURE_CUM` | ty le 0 = 0.155999; mo ta: Number of paid installments on the previous credit | 551.467 | 15,60 % | `handoff for PHASE 2` |
| 39 | G3 observed anomaly - ty le gia tri 0 cao | `AMT_PAYMENT_CURRENT` | ty le 0 = 0.127105; mo ta: How much did the client pay during the month on the previous credit | 390.507 | 12,71 % | `handoff for PHASE 2` |
| 40 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_CONTRACT_STATUS` | hang muc 'Completed': khong xuat hien trong mo ta chinh thuc | 128.918 | 3,36 % | `handoff for PHASE 2` |
| 41 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_CONTRACT_STATUS` | hang muc 'Demand': khong xuat hien trong mo ta chinh thuc | 1.365 | 0,04 % | `handoff for PHASE 2` |
| 42 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_CONTRACT_STATUS` | hang muc 'Sent proposal': khong xuat hien trong mo ta chinh thuc | 513 | 0,01 % | `handoff for PHASE 2` |
| 43 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_CONTRACT_STATUS` | hang muc 'Refused': khong xuat hien trong mo ta chinh thuc | 17 | 0,00 % | `handoff for PHASE 2` |
| 44 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_CONTRACT_STATUS` | hang muc 'Approved': khong xuat hien trong mo ta chinh thuc | 5 | 0,00 % | `handoff for PHASE 2` |

**G8.** KHONG AP DUNG trong lan chay nay: tu dien chinh thuc khong khai bao quan he cong/tru giua cac cot duoi dang may doc duoc. Kiem thu cong ban giao PHASE 2.

### Giá trị âm ở cột tiền `credit_card_balance` — **tách riêng khỏi G1**

`[QUAN SÁT]` TACH RIENG KHOI G1. Gia tri am o cot tien giu trang thai CHUA XAC DINH. KHONG goi la loi, khong goi la du lieu khong hop le, khong goi la sentinel. KHONG bien doi, khong clip, khong winsorize, khong thay the. Tu dien chinh thuc khong mo ta dau.

| Cột | Số dòng âm | Tỷ lệ | min | Trạng thái ngữ nghĩa | Bàn giao |
|---|---:|---:|---:|---|---|
| `AMT_BALANCE` | 2.345 | 0,06 % | -420250,18 | `[CHUA XAC DINH]` | `handoff for PHASE 2` |
| `AMT_DRAWINGS_ATM_CURRENT` | 1 | 0,00 % | -6827,31 | `[CHUA XAC DINH]` | `handoff for PHASE 2` |
| `AMT_DRAWINGS_CURRENT` | 3 | 0,00 % | -6211,62 | `[CHUA XAC DINH]` | `handoff for PHASE 2` |
| `AMT_RECEIVABLE_PRINCIPAL` | 2.428 | 0,06 % | -423305,82 | `[CHUA XAC DINH]` | `handoff for PHASE 2` |
| `AMT_RECIVABLE` | 109.338 | 2,85 % | -420250,18 | `[CHUA XAC DINH]` | `handoff for PHASE 2` |
| `AMT_TOTAL_RECEIVABLE` | 109.330 | 2,85 % | -420250,18 | `[CHUA XAC DINH]` | `handoff for PHASE 2` |

## 10. Figure

Đúng **13** figure theo FIXED FIGURE INVENTORY Owner duyệt
2026-09-28. Inclusion **không** phải phát biểu về độ quan trọng. **Không có figure 14.**

Figure 3, 5 và 9, 10, 11 đi theo **cặp song song** giữa hai bảng. Đó là hệ quả của việc hai
bảng cùng kiểu hạt, và là cách trình bày rẻ nhất để thấy khác biệt — **không** phải phép so
sánh thống kê, **không** phải kết luận.

![01-pos-missingness.png](evidence/04-khao-sat-pos-card/figures/01-pos-missingness.png)

![02-card-missingness.png](evidence/04-khao-sat-pos-card/figures/02-card-missingness.png)

![03-months-balance-both.png](evidence/04-khao-sat-pos-card/figures/03-months-balance-both.png)

![04-pos-instalment-counts.png](evidence/04-khao-sat-pos-card/figures/04-pos-instalment-counts.png)

![05-pos-dpd.png](evidence/04-khao-sat-pos-card/figures/05-pos-dpd.png)

![06-card-balance-limit.png](evidence/04-khao-sat-pos-card/figures/06-card-balance-limit.png)

![07-card-drawings-amt.png](evidence/04-khao-sat-pos-card/figures/07-card-drawings-amt.png)

![08-card-drawings-cnt.png](evidence/04-khao-sat-pos-card/figures/08-card-drawings-cnt.png)

![09-card-dpd.png](evidence/04-khao-sat-pos-card/figures/09-card-dpd.png)

![10-contract-status-both.png](evidence/04-khao-sat-pos-card/figures/10-contract-status-both.png)

![11-months-per-prev-both.png](evidence/04-khao-sat-pos-card/figures/11-months-per-prev-both.png)

![12-coverage.png](evidence/04-khao-sat-pos-card/figures/12-coverage.png)

![13-key-overlap.png](evidence/04-khao-sat-pos-card/figures/13-key-overlap.png)

## 11. Ranh giới của STEP 1.5

### Cấm gộp và cấm đặt ngưỡng

**Cấm** tính `MAX(SK_DPD)` theo `SK_ID_PREV` hoặc theo khách hàng trong STEP 1.5.

**Cấm** đặt ngưỡng phân loại quá hạn, và **cấm** gọi `SK_DPD > 0` là một nhãn.

**Cấm** gộp `POS_CASH_balance` và `credit_card_balance` thành một bảng, và **cấm** nối hai bảng lại với nhau.

### Ngữ nghĩa thời gian — `UNRESOLVED`

`MONTHS_BALANCE` là cột thời gian **duy nhất** của cả hai bảng. Tài liệu chỉ mô tả miền giá
trị thô. **Không** định nghĩa cột thời gian, **không** chốt mốc quy chiếu, **không** chốt
chiều đếm, **không** kết luận rò rỉ. Thuộc **STEP 1.6** và **STEP 1.7**.

`CNT_INSTALMENT_FUTURE` và `CNT_INSTALMENT_MATURE_CUM` là **số đếm kỳ**, không phải mốc thời gian. Không đếm chúng vào nhóm cột thời gian.

### Thao tác không thực hiện

Không tổng hợp lên cấp khách hàng · không tổng hợp lên cấp `SK_ID_PREV` từ cột đo lường · không tạo biến phái sinh · không tỷ lệ nghiệp vụ · không target association · không bad rate · không WOE · không IV · không Gini · không MI · không chọn biến · không điền khuyết · không mã hoá phục vụ mô hình · không chuẩn hoá · không xử lý giá trị cực đoan · không chia tập · không mô hình.

## 12. Hạn chế và bàn giao

| Nội dung | Đích |
|---|---|
| Ngữ nghĩa `NaN` ở mọi khối của cả hai bảng — `[CHƯA XÁC ĐỊNH]` | **PHASE 2** |
| Ngữ nghĩa giá trị âm ở cột tiền `credit_card_balance` — `[CHƯA XÁC ĐỊNH]` | **PHASE 2** |
| Ngữ nghĩa mode bằng 0 ở các cột được G1 sàng lọc | **PHASE 2** |
| Miền giá trị `MONTHS_BALANCE` — để định nghĩa ngữ nghĩa thời gian | **STEP 1.6** |
| Nguyên nhân các chuỗi tháng có lỗ hổng | **PHASE 2** |
| Nguyên nhân mức chồng lấn `SK_ID_PREV` giữa hai bảng | **PHASE 2** |
| Anomaly inventory kèm bằng chứng | **STEP 1.7** và **PHASE 2** |
| Bảng missingness — **đầu vào** cho quyết định, không phải quyết định | **PHASE 2** |
| Độ phủ K8a = 289.444, K8b = 86.905 — mẫu số bảng độ phủ | **STEP 1.8** |

Mọi mục trên là **câu hỏi mở**, không phải việc đã làm.

---

## Findings

Chỉ quan sát. Không khuyến nghị xử lý.

1. `POS_CASH_balance` có 10.001.358 dòng trên 936.325 `SK_ID_PREV` phân biệt; `credit_card_balance` có 3.840.312 dòng trên 104.307.
2. `SK_ID_PREV` + `MONTHS_BALANCE` **duy nhất ở cả hai bảng**; khóa khai báo `SK_ID_CURR` + `SK_ID_PREV` **không** duy nhất ở bảng nào.
3. Trung vị **10,0** tháng trên mỗi `SK_ID_PREV` ở POS, **21,0** ở CARD.
4. Độ phủ: POS **94,12 %**, CARD **28,26 %** — cả hai đo trực tiếp bằng membership check.
5. Chồng lấn `SK_ID_PREV`: cả hai = 0; chồng lấn `SK_ID_CURR`: cả hai = 100.458.
6. Chuỗi tháng: 1.950 `SK_ID_PREV` ở POS và 14 ở CARD có lỗ hổng; nguyên nhân **không** được giải thích ở STEP này.
7. Anomaly inventory: POS 16 mục, CARD 44 mục; giá trị âm ở 6 cột tiền của CARD, ghi mục riêng tách khỏi G1 — tất cả ở trạng thái quan sát hoặc ứng viên.

---

**STEP 1.5 — tài liệu mô tả. Không quyết định tiền xử lý, không tổng hợp feature, không
kết luận rò rỉ, không định nghĩa ngữ nghĩa thời gian, không tham số mô hình.**
