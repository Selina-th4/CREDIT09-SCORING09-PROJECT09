# Khảo sát `previous_application` và `installments_payments` — STEP 1.4

**Ngày lập:** 2026-09-28
**PHASE 1 · STEP 1.4** — ENTITY + EVENT, quan hệ qua `SK_ID_PREV`
**Hợp đồng:** [chung](../plans/260925-roadmap-phase-0-10/hop-dong-chung-step-1-3-1-5.md) · [phụ lục 1.4](../plans/260925-roadmap-phase-0-10/phu-luc-step-1-4-previous.md) · [kế hoạch 1.4](../plans/260925-roadmap-phase-0-10/ke-hoach-thuc-thi-step-1-4.md)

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
| `data/raw/previous_application.csv` | `5046cd657ee04df2eaa6dc8308ae86be6b3b1763674a3f63574886a2f2896505` |
| `data/raw/installments_payments.csv` | `428c2e2496e4d6d697ee8270e98497e5213c41be16d882eed1bc95b133726797` |
| `data/raw/application_train.csv` | `52e96b895b1112e1c853f670e58372719c8441c5ed1c57ac2f7fad559d784f5f` |
| Script | `scripts/khao_sat_previous.py` |
| SHA-256 script | `104b0c70b63c524ad4e43c5f82e256c541a398b62967154f158ac19f9e3c5758` |
| Module chung | `scripts/khao_sat_chung.py` · `a0d19bd42aa66c5cff16f89b2cc4de14e2875ff66d3ac0b9810d898fd513f4ff` |
| Từ điển | `docs/tu-dien-du-lieu.md` |
| `NGAY_LAP` | `2026-09-28` |
| Python · pandas · numpy · matplotlib | `3.12.4` · `2.2.3` · `2.5.3` · `3.11.2` |
| Toàn vẹn 8 file thô | **DAT 8/8 SHA-256** |

Tài liệu là **build output**. Chạy lại trên cùng dữ liệu thô, cùng mã nguồn, cùng môi
trường và cùng `NGAY_LAP` cho ra file **giống từng byte**. Không con số nào gõ tay.

## 1. Hạt dữ liệu và quan hệ — đọc trước mọi con số

| Bảng | Kiểu hạt | Một dòng là gì | Khóa khai báo |
|---|---|---|---|
| `previous_application` | **ENTITY** | 1 dong = 1 ho so vay truoc do | `SK_ID_CURR`, `SK_ID_PREV` |
| `installments_payments` | **EVENT / TRANSACTION-RECORD** | 1 dong = 1 ban ghi du lieu thanh toan theo cau truc quan sat duoc | `SK_ID_CURR`, `SK_ID_PREV` |

```
installments_payments --SK_ID_PREV--> previous_application --SK_ID_CURR--> application_train
      (EVENT)                              (ENTITY)                        (KHÁCH HÀNG)
```

**Cả hai bảng đều mang sẵn cột `SK_ID_CURR` trong file thô.** Khác STEP 1.3, độ phủ khách
hàng ở đây là **trực tiếp cho cả hai bảng**, tính bằng **membership check** chứ không phải
phép nối.

### Hạt của `installments_payments` — đo trên bốn tập khóa ứng viên

| # | Tập khóa ứng viên | Tổ hợp phân biệt | Trùng lặp | Duy nhất |
|---:|---|---:|---:|:-:|
| 1 | `SK_ID_PREV` | 997.752 | 13.577.304 | **không** |
| 2 | `SK_ID_PREV`, `NUM_INSTALMENT_NUMBER` | 12.861.994 | 1.474.041 | **không** |
| 3 | `SK_ID_PREV`, `NUM_INSTALMENT_VERSION`, `NUM_INSTALMENT_NUMBER` | 12.951.918 | 1.294.388 | **không** |
| 4 | `SK_ID_PREV`, `SK_ID_CURR`, `NUM_INSTALMENT_VERSION`, `NUM_INSTALMENT_NUMBER`, `DAYS_INSTALMENT`, `DAYS_ENTRY_PAYMENT`, `AMT_INSTALMENT`, `AMT_PAYMENT` | 13.605.401 | 0 | có |

`[QUAN SÁT]` KHONG tap khoa nao duy nhat ngoai toan bo 8 cot. Y nghia nghiep vu cua nhieu dong cung (SK_ID_PREV, NUM_INSTALMENT_VERSION, NUM_INSTALMENT_NUMBER) giu trang thai CHUA XAC DINH - tu dien chinh thuc khong phat bieu dieu do.

Vì vậy bảng được xử lý ở **EVENT / TRANSACTION-RECORD GRAIN**. Tài liệu này **không** phát
biểu rằng một dòng là một kỳ trả góp duy nhất, **không** gọi bộ ba khóa ứng viên là khóa
nghiệp vụ, và **không** gọi các dòng trùng là sai sót. Ý nghĩa nghiệp vụ giữ trạng thái
`[CHƯA XÁC ĐỊNH]`, bàn giao PHASE 2.

Hệ quả khi đọc tài liệu: một thống kê của `installments_payments` là thống kê **ở hạt bản
ghi thanh toán**, không phải ở hạt khách hàng. Không đọc nó như đặc điểm của khách hàng.

## 2. Đối chiếu từ điển với schema thô

| Bảng | Cột trong file thô | Mô tả trong từ điển | Lệch |
|---|---:|---:|---:|
| `previous_application` | **37** | 38 | 1 |
| `installments_payments` | 8 | 8 | 0 |

Đúng **một** cột lệch: `NFLAG_MICRO_CASH` — có mô tả trong
từ điển nhưng **không tồn tại** trong schema thô. Điểm lệch này đã ghi nhận từ **STEP 1.1**, đã
ghi ở `docs/tu-dien-du-lieu.md` mục 6 và ở `src/loading.py` hằng
`DICTIONARY_PHANTOM_COLUMNS`. **Đây không phải phát hiện mới của STEP 1.4.**

Số cột đúng của `previous_application` là **37**, không phải 38. Từ điển không sai và
file thô không sai — chỉ có một mô tả không có cột tương ứng. Không xoá mô tả, không thêm
cột, không sửa file thô.

## 3. Schema và missingness

### Schema — `previous_application`

| Mục | Giá trị |
|---|---|
| Số dòng | **1.670.214** |
| Số cột | **37** |
| Số cột dtype `category` | 16 |
| Số cột dtype `float64` | 15 |
| Số cột dtype `int32` | 6 |
| Cột không có `NaN` | 21 / 37 |

| # | Cột | dtype | Phân biệt | `NaN` | Tỷ lệ `NaN` | Mô tả chính thức |
|---:|---|---|---:|---:|---:|---|
| 1 | `SK_ID_PREV` | `int32` | 1.670.214 | 0 | 0,00 % | ID of previous credit in Home credit related to loan in our sample. (One loan in our sample can have 0,1,2 or more previous loan applications in Home Credit, previous application could, but not necessarily have to lead to credit) |
| 2 | `SK_ID_CURR` | `int32` | 338.857 | 0 | 0,00 % | ID of loan in our sample |
| 3 | `NAME_CONTRACT_TYPE` | `category` | 4 | 0 | 0,00 % | Contract product type (Cash loan, consumer loan [POS] ,...) of the previous application |
| 4 | `AMT_ANNUITY` | `float64` | 357.959 | 372.235 | 22,29 % | Annuity of previous application |
| 5 | `AMT_APPLICATION` | `float64` | 93.885 | 0 | 0,00 % | For how much credit did client ask on the previous application |
| 6 | `AMT_CREDIT` | `float64` | 86.803 | 1 | 0,00 % | Final credit amount on the previous application. This differs from AMT_APPLICATION in a way that the AMT_APPLICATION is the amount for which the client initially applied for, but during our approval process he could have received different amount - AMT_CREDIT |
| 7 | `AMT_DOWN_PAYMENT` | `float64` | 29.278 | 895.844 | 53,64 % | Down payment on the previous application |
| 8 | `AMT_GOODS_PRICE` | `float64` | 93.885 | 385.515 | 23,08 % | Goods price of good that client asked for (if applicable) on the previous application |
| 9 | `WEEKDAY_APPR_PROCESS_START` | `category` | 7 | 0 | 0,00 % | On which day of the week did the client apply for previous application |
| 10 | `HOUR_APPR_PROCESS_START` | `int32` | 24 | 0 | 0,00 % | Approximately at what day hour did the client apply for the previous application |
| 11 | `FLAG_LAST_APPL_PER_CONTRACT` | `category` | 2 | 0 | 0,00 % | Flag if it was last application for the previous contract. Sometimes by mistake of client or our clerk there could be more applications for one single contract |
| 12 | `NFLAG_LAST_APPL_IN_DAY` | `int32` | 2 | 0 | 0,00 % | Flag if the application was the last application per day of the client. Sometimes clients apply for more applications a day. Rarely it could also be error in our system that one application is in the database twice |
| 13 | `RATE_DOWN_PAYMENT` | `float64` | 207.033 | 895.844 | 53,64 % | Down payment rate normalized on previous credit |
| 14 | `RATE_INTEREST_PRIMARY` | `float64` | 148 | 1.664.263 | 99,64 % | Interest rate normalized on previous credit |
| 15 | `RATE_INTEREST_PRIVILEGED` | `float64` | 25 | 1.664.263 | 99,64 % | Interest rate normalized on previous credit |
| 16 | `NAME_CASH_LOAN_PURPOSE` | `category` | 25 | 0 | 0,00 % | Purpose of the cash loan |
| 17 | `NAME_CONTRACT_STATUS` | `category` | 4 | 0 | 0,00 % | Contract status (approved, cancelled, ...) of previous application |
| 18 | `DAYS_DECISION` | `int32` | 2.922 | 0 | 0,00 % | Relative to current application when was the decision about previous application made |
| 19 | `NAME_PAYMENT_TYPE` | `category` | 4 | 0 | 0,00 % | Payment method that client chose to pay for the previous application |
| 20 | `CODE_REJECT_REASON` | `category` | 9 | 0 | 0,00 % | Why was the previous application rejected |
| 21 | `NAME_TYPE_SUITE` | `category` | 7 | 820.405 | 49,12 % | Who accompanied client when applying for the previous application |
| 22 | `NAME_CLIENT_TYPE` | `category` | 4 | 0 | 0,00 % | Was the client old or new client when applying for the previous application |
| 23 | `NAME_GOODS_CATEGORY` | `category` | 28 | 0 | 0,00 % | What kind of goods did the client apply for in the previous application |
| 24 | `NAME_PORTFOLIO` | `category` | 5 | 0 | 0,00 % | Was the previous application for CASH, POS, CAR, |
| 25 | `NAME_PRODUCT_TYPE` | `category` | 3 | 0 | 0,00 % | Was the previous application x-sell o walk-in |
| 26 | `CHANNEL_TYPE` | `category` | 8 | 0 | 0,00 % | Through which channel we acquired the client on the previous application |
| 27 | `SELLERPLACE_AREA` | `int32` | 2.097 | 0 | 0,00 % | Selling area of seller place of the previous application |
| 28 | `NAME_SELLER_INDUSTRY` | `category` | 11 | 0 | 0,00 % | The industry of the seller |
| 29 | `CNT_PAYMENT` | `float64` | 49 | 372.230 | 22,29 % | Term of previous credit at application of the previous application |
| 30 | `NAME_YIELD_GROUP` | `category` | 5 | 0 | 0,00 % | Grouped interest rate into small medium and high of the previous application |
| 31 | `PRODUCT_COMBINATION` | `category` | 17 | 346 | 0,02 % | Detailed product combination of the previous application |
| 32 | `DAYS_FIRST_DRAWING` | `float64` | 2.838 | 673.065 | 40,30 % | Relative to application date of current application when was the first disbursement of the previous application |
| 33 | `DAYS_FIRST_DUE` | `float64` | 2.892 | 673.065 | 40,30 % | Relative to application date of current application when was the first due supposed to be of the previous application |
| 34 | `DAYS_LAST_DUE_1ST_VERSION` | `float64` | 4.605 | 673.065 | 40,30 % | Relative to application date of current application when was the first due of the previous application |
| 35 | `DAYS_LAST_DUE` | `float64` | 2.873 | 673.065 | 40,30 % | Relative to application date of current application when was the last due date of the previous application |
| 36 | `DAYS_TERMINATION` | `float64` | 2.830 | 673.065 | 40,30 % | Relative to application date of current application when was the expected termination of the previous application |
| 37 | `NFLAG_INSURED_ON_APPROVAL` | `float64` | 2 | 673.065 | 40,30 % | Did the client requested insurance during the previous application |

### Schema — `installments_payments`

| Mục | Giá trị |
|---|---|
| Số dòng | **13.605.401** |
| Số cột | **8** |
| Số cột dtype `float64` | 5 |
| Số cột dtype `int16` | 1 |
| Số cột dtype `int32` | 2 |
| Cột không có `NaN` | 6 / 8 |

| # | Cột | dtype | Phân biệt | `NaN` | Tỷ lệ `NaN` | Mô tả chính thức |
|---:|---|---|---:|---:|---:|---|
| 1 | `SK_ID_PREV` | `int32` | 997.752 | 0 | 0,00 % | ID of previous credit in Home credit related to loan in our sample. (One loan in our sample can have 0,1,2 or more previous loans in Home Credit) |
| 2 | `SK_ID_CURR` | `int32` | 339.587 | 0 | 0,00 % | ID of loan in our sample |
| 3 | `NUM_INSTALMENT_VERSION` | `float64` | 65 | 0 | 0,00 % | Version of installment calendar (0 is for credit card) of previous credit. Change of installment version from month to month signifies that some parameter of payment calendar has changed |
| 4 | `NUM_INSTALMENT_NUMBER` | `int16` | 277 | 0 | 0,00 % | On which installment we observe payment |
| 5 | `DAYS_INSTALMENT` | `float64` | 2.922 | 0 | 0,00 % | When the installment of previous credit was supposed to be paid (relative to application date of current loan) |
| 6 | `DAYS_ENTRY_PAYMENT` | `float64` | 3.039 | 2.905 | 0,02 % | When was the installments of previous credit paid actually (relative to application date of current loan) |
| 7 | `AMT_INSTALMENT` | `float64` | 902.539 | 0 | 0,00 % | What was the prescribed installment amount of previous credit on this installment |
| 8 | `AMT_PAYMENT` | `float64` | 944.235 | 2.905 | 0,02 % | What the client actually paid on previous credit on this installment |

## 4. Phân phối cột số

### Phân phối cột dtype số — `previous_application`

| Cột | count | min | p1 | p25 | median | p75 | p99 | max | mean | std | skew | `=0` | `<0` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `SK_ID_PREV` | 1.670.214 | 1000001,00 | 1018566,13 | 1461857,25 | 1923110,50 | 2384279,75 | 2826906,87 | 2845382,00 | 1923089,14 | 532597,96 | -0,00 | 0 | 0 |
| `SK_ID_CURR` | 1.670.214 | 100001,00 | 103494,00 | 189329,00 | 278714,50 | 367514,00 | 452785,00 | 456255,00 | 278357,17 | 102814,82 | -0,00 | 0 | 0 |
| `AMT_ANNUITY` | 1.297.979 | 0,00 | 2137,18 | 6321,78 | 11250,00 | 20658,42 | 69685,79 | 418058,15 | 15955,12 | 14782,14 | 2,69 | 1.637 | 0 |
| `AMT_APPLICATION` | 1.670.214 | 0,00 | 0,00 | 18720,00 | 71046,00 | 180360,00 | 1350000,00 | 6905160,00 | 175233,86 | 292779,76 | 3,39 | 392.402 | 0 |
| `AMT_CREDIT` | 1.670.213 | 0,00 | 0,00 | 24160,50 | 80541,00 | 216418,50 | 1515377,70 | 6905160,00 | 196114,02 | 318574,62 | 3,25 | 336.768 | 0 |
| `AMT_DOWN_PAYMENT` | 774.370 | -0,90 | 0,00 | 0,00 | 1638,00 | 7740,00 | 65930,89 | 3060045,00 | 6697,40 | 20921,50 | 36,48 | 369.854 | 2 |
| `AMT_GOODS_PRICE` | 1.284.699 | 0,00 | 15300,00 | 50841,00 | 112320,00 | 234000,00 | 1395000,00 | 6905160,00 | 227847,28 | 315396,56 | 3,07 | 6.869 | 0 |
| `HOUR_APPR_PROCESS_START` | 1.670.214 | 0,00 | 5,00 | 10,00 | 12,00 | 15,00 | 20,00 | 23,00 | 12,48 | 3,33 | -0,03 | 109 | 0 |
| `NFLAG_LAST_APPL_IN_DAY` | 1.670.214 | 0,00 | 1,00 | 1,00 | 1,00 | 1,00 | 1,00 | 1,00 | 1,00 | 0,06 | -16,74 | 5.900 | 0 |
| `RATE_DOWN_PAYMENT` | 774.370 | -0,00 | 0,00 | 0,00 | 0,05 | 0,11 | 0,52 | 1,00 | 0,08 | 0,11 | 2,11 | 369.854 | 2 |
| `RATE_INTEREST_PRIMARY` | 5.951 | 0,03 | 0,06 | 0,16 | 0,19 | 0,19 | 0,70 | 1,00 | 0,19 | 0,09 | 5,20 | 0 | 0 |
| `RATE_INTEREST_PRIVILEGED` | 5.951 | 0,37 | 0,42 | 0,72 | 0,84 | 0,85 | 0,87 | 1,00 | 0,77 | 0,10 | -1,01 | 0 | 0 |
| `DAYS_DECISION` | 1.670.214 | -2922,00 | -2835,00 | -1300,00 | -581,00 | -280,00 | -14,00 | -1,00 | -880,68 | 779,10 | -1,05 | 0 | 1.670.214 |
| `SELLERPLACE_AREA` | 1.670.214 | -1,00 | -1,00 | -1,00 | 3,00 | 82,00 | 3570,00 | 4000000,00 | 313,95 | 7127,44 | 529,62 | 60.523 | 762.675 |
| `CNT_PAYMENT` | 1.297.984 | 0,00 | 0,00 | 6,00 | 12,00 | 24,00 | 60,00 | 84,00 | 16,05 | 14,57 | 1,53 | 144.985 | 0 |
| `DAYS_FIRST_DRAWING` | 997.149 | -2922,00 | -2441,00 | 365243,00 | 365243,00 | 365243,00 | 365243,00 | 365243,00 | 342209,86 | 88916,12 | -3,60 | 0 | 62.705 |
| `DAYS_FIRST_DUE` | 997.149 | -2892,00 | -2822,00 | -1628,00 | -831,00 | -411,00 | 365243,00 | 365243,00 | 13826,27 | 72444,87 | 4,64 | 0 | 956.504 |
| `DAYS_LAST_DUE_1ST_VERSION` | 997.149 | -2801,00 | -2599,00 | -1242,00 | -361,00 | 129,00 | 365243,00 | 365243,00 | 33767,77 | 106857,03 | 2,78 | 705 | 678.188 |
| `DAYS_LAST_DUE` | 997.149 | -2889,00 | -2618,00 | -1314,00 | -537,00 | -74,00 | 365243,00 | 365243,00 | 76582,40 | 149647,42 | 1,41 | 0 | 785.928 |
| `DAYS_TERMINATION` | 997.149 | -2874,00 | -2589,00 | -1270,00 | -499,00 | -44,00 | 365243,00 | 365243,00 | 81992,34 | 153303,52 | 1,31 | 0 | 771.236 |
| `NFLAG_INSURED_ON_APPROVAL` | 997.149 | 0,00 | 0,00 | 0,00 | 0,00 | 1,00 | 1,00 | 1,00 | 0,33 | 0,47 | 0,71 | 665.527 | 0 |

### Phân phối cột dtype số — `installments_payments`

| Cột | count | min | p1 | p25 | median | p75 | p99 | max | mean | std | skew | `=0` | `<0` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `SK_ID_PREV` | 13.605.401 | 1000001,00 | 1011180,00 | 1434191,00 | 1896520,00 | 2369094,00 | 2824545,00 | 2843499,00 | 1903364,97 | 536202,91 | 0,04 | 0 | 0 |
| `SK_ID_CURR` | 13.605.401 | 100001,00 | 103583,00 | 189639,00 | 278685,00 | 367530,00 | 452802,00 | 456255,00 | 278444,88 | 102718,31 | -0,00 | 0 | 0 |
| `NUM_INSTALMENT_VERSION` | 13.605.401 | 0,00 | 0,00 | 0,00 | 1,00 | 1,00 | 4,00 | 178,00 | 0,86 | 1,04 | 9,59 | 4.082.498 | 0 |
| `NUM_INSTALMENT_NUMBER` | 13.605.401 | 1,00 | 1,00 | 4,00 | 8,00 | 19,00 | 121,00 | 277,00 | 18,87 | 26,66 | 2,50 | 0 | 0 |
| `DAYS_INSTALMENT` | 13.605.401 | -2922,00 | -2832,00 | -1654,00 | -818,00 | -361,00 | -21,00 | -1,00 | -1042,27 | 800,95 | -0,63 | 0 | 13.605.401 |
| `DAYS_ENTRY_PAYMENT` | 13.602.496 | -4921,00 | -2837,00 | -1662,00 | -827,00 | -370,00 | -28,00 | -1,00 | -1051,11 | 800,59 | -0,63 | 0 | 13.602.496 |
| `AMT_INSTALMENT` | 13.605.401 | 0,00 | 13,28 | 4226,09 | 8884,08 | 16710,21 | 146068,70 | 3771487,85 | 17050,91 | 50570,25 | 16,24 | 290 | 0 |
| `AMT_PAYMENT` | 13.602.496 | 0,00 | 3,78 | 3398,26 | 8125,52 | 16108,42 | 178003,96 | 3771487,85 | 17238,22 | 54735,78 | 14,95 | 1.440 | 0 |

## 5. Phân phối cột hạng mục

Chỉ liệt kê tập giá trị và tần số, kèm đối chiếu mô tả chính thức. **Không** gán ý nghĩa
nghiệp vụ, **không** xếp theo mức rủi ro, **không** nhóm mã.

**`CHANNEL_TYPE`** — cardinality 8, hiển thị đầy đủ

| Hạng mục | Số | Tỷ lệ |
|---|---:|---:|
| Credit and cash offices | 719.968 | 43,11 % |
| Country-wide | 494.690 | 29,62 % |
| Stone | 212.083 | 12,70 % |
| Regional / Local | 108.528 | 6,50 % |
| Contact center | 71.297 | 4,27 % |
| AP+ (Cash loan) | 57.046 | 3,42 % |
| Channel of corporate sales | 6.150 | 0,37 % |
| Car dealer | 452 | 0,03 % |

**`CODE_REJECT_REASON`** — cardinality 9, hiển thị đầy đủ

| Hạng mục | Số | Tỷ lệ |
|---|---:|---:|
| XAP | 1.353.093 | 81,01 % |
| HC | 175.231 | 10,49 % |
| LIMIT | 55.680 | 3,33 % |
| SCO | 37.467 | 2,24 % |
| CLIENT | 26.436 | 1,58 % |
| SCOFR | 12.811 | 0,77 % |
| XNA | 5.244 | 0,31 % |
| VERIF | 3.535 | 0,21 % |
| SYSTEM | 717 | 0,04 % |

**`FLAG_LAST_APPL_PER_CONTRACT`** — cardinality 2, hiển thị đầy đủ

| Hạng mục | Số | Tỷ lệ |
|---|---:|---:|
| Y | 1.661.739 | 99,49 % |
| N | 8.475 | 0,51 % |

**`NAME_CASH_LOAN_PURPOSE`** — cardinality 25, hiển thị top 20

| Hạng mục | Số | Tỷ lệ |
|---|---:|---:|
| XAP | 922.661 | 55,24 % |
| XNA | 677.918 | 40,59 % |
| Repairs | 23.765 | 1,42 % |
| Other | 15.608 | 0,93 % |
| Urgent needs | 8.412 | 0,50 % |
| Buying a used car | 2.888 | 0,17 % |
| Building a house or an annex | 2.693 | 0,16 % |
| Everyday expenses | 2.416 | 0,14 % |
| Medicine | 2.174 | 0,13 % |
| Payments on other loans | 1.931 | 0,12 % |
| Education | 1.573 | 0,09 % |
| Journey | 1.239 | 0,07 % |
| Purchase of electronic equipment | 1.061 | 0,06 % |
| Buying a new car | 1.012 | 0,06 % |
| Wedding / gift / holiday | 962 | 0,06 % |
| Buying a home | 865 | 0,05 % |
| Car repairs | 797 | 0,05 % |
| Furniture | 749 | 0,04 % |
| Buying a holiday home / land | 533 | 0,03 % |
| Business development | 426 | 0,03 % |

**`NAME_CLIENT_TYPE`** — cardinality 4, hiển thị đầy đủ

| Hạng mục | Số | Tỷ lệ |
|---|---:|---:|
| Repeater | 1.231.261 | 73,72 % |
| New | 301.363 | 18,04 % |
| Refreshed | 135.649 | 8,12 % |
| XNA | 1.941 | 0,12 % |

**`NAME_CONTRACT_STATUS`** — cardinality 4, hiển thị đầy đủ

| Hạng mục | Số | Tỷ lệ |
|---|---:|---:|
| Approved | 1.036.781 | 62,07 % |
| Canceled | 316.319 | 18,94 % |
| Refused | 290.678 | 17,40 % |
| Unused offer | 26.436 | 1,58 % |

**`NAME_CONTRACT_TYPE`** — cardinality 4, hiển thị đầy đủ

| Hạng mục | Số | Tỷ lệ |
|---|---:|---:|
| Cash loans | 747.553 | 44,76 % |
| Consumer loans | 729.151 | 43,66 % |
| Revolving loans | 193.164 | 11,57 % |
| XNA | 346 | 0,02 % |

**`NAME_GOODS_CATEGORY`** — cardinality 28, hiển thị top 20

| Hạng mục | Số | Tỷ lệ |
|---|---:|---:|
| XNA | 950.809 | 56,93 % |
| Mobile | 224.708 | 13,45 % |
| Consumer Electronics | 121.576 | 7,28 % |
| Computers | 105.769 | 6,33 % |
| Audio/Video | 99.441 | 5,95 % |
| Furniture | 53.656 | 3,21 % |
| Photo / Cinema Equipment | 25.021 | 1,50 % |
| Construction Materials | 24.995 | 1,50 % |
| Clothing and Accessories | 23.554 | 1,41 % |
| Auto Accessories | 7.381 | 0,44 % |
| Jewelry | 6.290 | 0,38 % |
| Homewares | 5.023 | 0,30 % |
| Medical Supplies | 3.843 | 0,23 % |
| Vehicles | 3.370 | 0,20 % |
| Sport and Leisure | 2.981 | 0,18 % |
| Gardening | 2.668 | 0,16 % |
| Other | 2.554 | 0,15 % |
| Office Appliances | 2.333 | 0,14 % |
| Tourism | 1.659 | 0,10 % |
| Medicine | 1.550 | 0,09 % |

**`NAME_PAYMENT_TYPE`** — cardinality 4, hiển thị đầy đủ

| Hạng mục | Số | Tỷ lệ |
|---|---:|---:|
| Cash through the bank | 1.033.552 | 61,88 % |
| XNA | 627.384 | 37,56 % |
| Non-cash from your account | 8.193 | 0,49 % |
| Cashless from the account of the employer | 1.085 | 0,06 % |

**`NAME_PORTFOLIO`** — cardinality 5, hiển thị đầy đủ

| Hạng mục | Số | Tỷ lệ |
|---|---:|---:|
| POS | 691.011 | 41,37 % |
| Cash | 461.563 | 27,63 % |
| XNA | 372.230 | 22,29 % |
| Cards | 144.985 | 8,68 % |
| Cars | 425 | 0,03 % |

**`NAME_PRODUCT_TYPE`** — cardinality 3, hiển thị đầy đủ

| Hạng mục | Số | Tỷ lệ |
|---|---:|---:|
| XNA | 1.063.666 | 63,68 % |
| x-sell | 456.287 | 27,32 % |
| walk-in | 150.261 | 9,00 % |

**`NAME_SELLER_INDUSTRY`** — cardinality 11, hiển thị đầy đủ

| Hạng mục | Số | Tỷ lệ |
|---|---:|---:|
| XNA | 855.720 | 51,23 % |
| Consumer electronics | 398.265 | 23,85 % |
| Connectivity | 276.029 | 16,53 % |
| Furniture | 57.849 | 3,46 % |
| Construction | 29.781 | 1,78 % |
| Clothing | 23.949 | 1,43 % |
| Industry | 19.194 | 1,15 % |
| Auto technology | 4.990 | 0,30 % |
| Jewelry | 2.709 | 0,16 % |
| MLM partners | 1.215 | 0,07 % |
| Tourism | 513 | 0,03 % |

**`NAME_TYPE_SUITE`** — cardinality 7, hiển thị đầy đủ

| Hạng mục | Số | Tỷ lệ |
|---|---:|---:|
| Unaccompanied | 508.970 | 59,89 % |
| Family | 213.263 | 25,10 % |
| Spouse, partner | 67.069 | 7,89 % |
| Children | 31.566 | 3,71 % |
| Other_B | 17.624 | 2,07 % |
| Other_A | 9.077 | 1,07 % |
| Group of people | 2.240 | 0,26 % |

**`NAME_YIELD_GROUP`** — cardinality 5, hiển thị đầy đủ

| Hạng mục | Số | Tỷ lệ |
|---|---:|---:|
| XNA | 517.215 | 30,97 % |
| middle | 385.532 | 23,08 % |
| high | 353.331 | 21,15 % |
| low_normal | 322.095 | 19,28 % |
| low_action | 92.041 | 5,51 % |

**`PRODUCT_COMBINATION`** — cardinality 17, hiển thị đầy đủ

| Hạng mục | Số | Tỷ lệ |
|---|---:|---:|
| Cash | 285.990 | 17,13 % |
| POS household with interest | 263.622 | 15,79 % |
| POS mobile with interest | 220.670 | 13,21 % |
| Cash X-Sell: middle | 143.883 | 8,62 % |
| Cash X-Sell: low | 130.248 | 7,80 % |
| Card Street | 112.582 | 6,74 % |
| POS industry with interest | 98.833 | 5,92 % |
| POS household without interest | 82.908 | 4,96 % |
| Card X-Sell | 80.582 | 4,83 % |
| Cash Street: high | 59.639 | 3,57 % |
| Cash X-Sell: high | 59.301 | 3,55 % |
| Cash Street: middle | 34.658 | 2,08 % |
| Cash Street: low | 33.834 | 2,03 % |
| POS mobile without interest | 24.082 | 1,44 % |
| POS other with interest | 23.879 | 1,43 % |
| POS industry without interest | 12.602 | 0,75 % |
| POS others without interest | 2.555 | 0,15 % |

**`WEEKDAY_APPR_PROCESS_START`** — cardinality 7, hiển thị đầy đủ

| Hạng mục | Số | Tỷ lệ |
|---|---:|---:|
| TUESDAY | 255.118 | 15,27 % |
| WEDNESDAY | 255.010 | 15,27 % |
| MONDAY | 253.557 | 15,18 % |
| FRIDAY | 252.048 | 15,09 % |
| THURSDAY | 249.099 | 14,91 % |
| SATURDAY | 240.631 | 14,41 % |
| SUNDAY | 164.751 | 9,86 % |

`installments_payments` — **không có cột dtype hạng mục nào**. Cả 8 cột đều là cột số. Đây là đặc điểm cấu trúc của bảng, không phải thiếu sót của khảo sát.

## 6. Trùng lặp trên tập khóa khai báo

| Bảng | Khóa khai báo | Tổ hợp phân biệt | Trùng trên khóa | Trùng toàn bộ cột | Khóa duy nhất |
|---|---|---:|---:|---:|:-:|
| `previous_application` | `SK_ID_CURR`, `SK_ID_PREV` | 1.670.214 | 0 | 0 | ĐẠT |
| `installments_payments` | `SK_ID_CURR`, `SK_ID_PREV` | 997.752 | 13.577.304 | 0 | **KHÔNG ĐẠT** |

Khóa khai báo lấy từ `RAW_FILE_SPECS.key_columns`. Với `installments_payments`, khóa khai
báo **không** duy nhất — kết quả này nhất quán với bốn tập khóa ứng viên ở mục 1 và là
bằng chứng cấu trúc, không phải lỗi.

## 7. K — quan hệ khóa và độ phủ

### Join registry

Mọi phép nối khai đủ **sáu trường** theo mục 4.1 hợp đồng chung. STEP 1.4 có **đúng một**
phép nối vật lý, phục vụ nhiều mục đích, nên khai **một** mục — không tách giả tạo.

| Tên | `source_grain` | `target_grain` | `join_key` | `purpose` | `expected_cardinality` | `output_purpose` | Cột mang qua |
|---|---|---|---|---|---|---|---|
| **K6a / K7a / K9** | EVENT - installments_payments | ENTITY - previous_application | `SK_ID_PREV` | `key_relationship` | N:1 | `integrity_check` | `SK_ID_CURR`, `SK_ID_PREV` |

**Không cột đo lường nào đi qua phép nối này.** Mọi `cot_mang_qua` đều là cột khóa.
**K8a và K8b không nằm trong join registry** vì chúng là membership check, không phải nối.

### K2 — khóa `NaN`

| Khóa | Số `NaN` |
|---|---:|
| `installments_payments.SK_ID_CURR` | 0 |
| `installments_payments.SK_ID_PREV` | 0 |
| `previous_application.SK_ID_CURR` | 0 |
| `previous_application.SK_ID_PREV` | 0 |

### K3 — cardinality

| Mục | Giá trị |
|---|---:|
| `installments_payments.SK_ID_CURR_phan_biet` | 339.587 |
| `installments_payments.SK_ID_PREV_phan_biet` | 997.752 |
| `previous_application.SK_ID_CURR_phan_biet` | 338.857 |
| `previous_application.SK_ID_PREV_phan_biet` | 1.670.214 |

### K5 — bằng chứng quan hệ một-nhiều

Đây là **cardinality ở hạt hiện tại** — đếm dòng con trên mỗi khóa cha. **Không** phải
aggregation feature: không gộp giá trị của bất kỳ cột đo lường nào.

| Đại lượng | count | min | p25 | median | p75 | p99 | max | mean | tổng |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| K5a — lần trả / `SK_ID_PREV` | 997.752 | 1 | 6,0 | 10,0 | 14,0 | 105,0 | 293 | 13,64 | 13.605.401 |
| K5b — hồ sơ trước đó / khách | 338.857 | 1 | 2,0 | 4,0 | 7,0 | 20,0 | 77 | 4,93 | 1.670.214 |

### K6, K7 — toàn vẹn tham chiếu

| Mục | Số |
|---|---:|
| **K6a** — `SK_ID_PREV` ở `installments_payments` **không** có ở `previous_application` | 38.847 |
| **K6b** — `SK_ID_CURR` ở `previous_application` **không** có ở `application_train` | 47.800 |
| **K6b** — `SK_ID_CURR` ở `installments_payments` **không** có ở `application_train` | 47.944 |
| **K7a** — `SK_ID_PREV` ở `previous_application` **không** có lần trả nào | 711.309 |

**Kiểm chéo số học.** Số `SK_ID_PREV` phân biệt của `installments_payments` trừ K6a bằng
958.905; số `SK_ID_PREV` phân biệt của
`previous_application` trừ K7a bằng 958.905. Hai đường tính độc lập **khớp**.

### K8 — độ phủ khách hàng

| Mục | Số | Tỷ lệ |
|---|---:|---:|
| Mẫu số — `application_train` | **307.511** | 100 % |
| **K8a** — `previous_application` | **291.057** | 94,65 % |
| **K8b** — `installments_payments` | **291.643** | 94,84 % |

**Phương pháp.** MEMBERSHIP CHECK tren SK_ID_CURR, KHONG phai phep noi. Ca hai bang mang san SK_ID_CURR trong file tho. K8b KHONG di vong qua previous_application - di vong se bo sot SK_ID_PREV mo coi dem o K6a va bao sai do phu thuc te.

**`K8b > K8a` là hợp lệ trong STEP 1.4**, và **không** phải điều kiện BLOCK. K8b <= K8a KHONG ap dung cho STEP 1.4. O STEP 1.3 bang con phai di qua bang cha moi toi khach hang nen bat bien do dung. O STEP 1.4 ca hai bang deu co SK_ID_CURR rieng, nen K8b > K8a la du lieu HOP LE va KHONG phai dieu kien BLOCK.

### K9 — nhất quán tham chiếu

| Mục | Số |
|---|---:|
| Số cặp `SK_ID_PREV` đối chiếu được giữa hai bảng | 958.905 |
| Số cặp có `SK_ID_CURR` **lệch** nhau | 0 |
| Số `SK_ID_PREV` ánh xạ về nhiều hơn một `SK_ID_CURR` trong `installments_payments` | 0 |

## 8. G — anomaly inventory

Hai bảng **tách riêng**. Mỗi mục đủ năm trường và một dòng bàn giao. Không mục nào mang
phán quyết. **Không sửa, không clip, không impute, không loại bỏ.**

> **G1 là SÀNG LỌC, không phải kết luận.** HEURISTIC SCREENING RULE. Mot finding G1 la candidate sentinel / candidate anomaly, KHONG phai ket luan rang gia tri do la sentinel, la bat thuong, hay la loi du lieu. Y nghia ngu nghia chua duoc xac dinh va duoc ban giao xuong sau.

Kích hoạt khi thoả **một** trong bốn điều kiện: `mode < p1` · `mode > p99` · `mode == max` · `mode == min`.

**Loại trừ theo vai trò cột.** STRUCTURAL EXCLUSION theo vai tro cot. G1 chi sang loc cot DO LUONG; cot khoa va cot muc tieu khong phai bien do luong. Danh sach suy tu metadata nguon RAW_FILE_SPECS.key_columns cong TARGET_COLUMN neu bang co, KHONG hard-code danh sach rieng.

| Bảng | Cột không tham gia G1 |
|---|---|
| `previous_application` | `SK_ID_CURR`, `SK_ID_PREV` |
| `installments_payments` | `SK_ID_CURR`, `SK_ID_PREV` |

`NUM_INSTALMENT_NUMBER` và `NUM_INSTALMENT_VERSION` **vẫn tham gia** G1. Không thêm loại
trừ thủ công chỉ vì một cột trông giống số thứ tự — danh sách loại trừ suy từ metadata
nguồn, không hard-code.

**Hạn chế phương pháp đã biết — ghi nhận, không sửa trong STEP 1.4.**

1. Sentinel nam GIUA dai gia tri ma khong phai cuc tri thi bon dieu kien khong bat duoc. Cach tinh lai p1/p99 sau khi loai mode KHONG duoc hien thuc hoa. Cau hoi mo.
2. Hai nhanh cuc tri co failure mode tren bien NHI PHAN va bien BI CHAN: voi cot chi nhan {0, 1} ma 0 chiem da so thi mode == min la he qua hien nhien cua mien gia tri, khong phai tin hieu sentinel. Da ghi nhan tu STEP 1.2; Owner KHONG phe duyet va them dieu kien. Ban giao PHASE 2.

### `previous_application` — 151 mục

| # | Loại | Cột | Bằng chứng | Số bản ghi | Tỷ lệ | Bàn giao |
|---:|---|---|---|---:|---:|---|
| 1 | G1 candidate anomaly - candidate sentinel | `AMT_APPLICATION` | mode = 0.0; kich hoat boi: mode == min; p1 = 0.0, p99 = 1350000.0, min = 0.0, max = 6905160.0, median = 71046.0 | 392.402 | 23,49 % | `handoff for PHASE 2` |
| 2 | G1 candidate anomaly - candidate sentinel | `AMT_CREDIT` | mode = 0.0; kich hoat boi: mode == min; p1 = 0.0, p99 = 1515377.6999999648, min = 0.0, max = 6905160.0, median = 80541.0 | 336.768 | 20,16 % | `handoff for PHASE 2` |
| 3 | G1 candidate anomaly - candidate sentinel | `DAYS_FIRST_DRAWING` | mode = 365243.0; kich hoat boi: mode == max; p1 = -2441.0, p99 = 365243.0, min = -2922.0, max = 365243.0, median = 365243.0 | 934.444 | 93,71 % | `handoff for PHASE 2` |
| 4 | G1 candidate anomaly - candidate sentinel | `DAYS_FIRST_DUE` | mode = 365243.0; kich hoat boi: mode == max; p1 = -2822.0, p99 = 365243.0, min = -2892.0, max = 365243.0, median = -831.0 | 40.645 | 4,08 % | `handoff for PHASE 2` |
| 5 | G1 candidate anomaly - candidate sentinel | `DAYS_LAST_DUE` | mode = 365243.0; kich hoat boi: mode == max; p1 = -2618.0, p99 = 365243.0, min = -2889.0, max = 365243.0, median = -537.0 | 211.221 | 21,18 % | `handoff for PHASE 2` |
| 6 | G1 candidate anomaly - candidate sentinel | `DAYS_LAST_DUE_1ST_VERSION` | mode = 365243.0; kich hoat boi: mode == max; p1 = -2599.0, p99 = 365243.0, min = -2801.0, max = 365243.0, median = -361.0 | 93.864 | 9,41 % | `handoff for PHASE 2` |
| 7 | G1 candidate anomaly - candidate sentinel | `DAYS_TERMINATION` | mode = 365243.0; kich hoat boi: mode == max; p1 = -2589.0, p99 = 365243.0, min = -2874.0, max = 365243.0, median = -499.0 | 225.913 | 22,66 % | `handoff for PHASE 2` |
| 8 | G1 candidate anomaly - candidate sentinel | `NFLAG_INSURED_ON_APPROVAL` | mode = 0.0; kich hoat boi: mode == min; p1 = 0.0, p99 = 1.0, min = 0.0, max = 1.0, median = 0.0 | 665.527 | 66,74 % | `handoff for PHASE 2` |
| 9 | G1 candidate anomaly - candidate sentinel | `NFLAG_LAST_APPL_IN_DAY` | mode = 1; kich hoat boi: mode == max; p1 = 1.0, p99 = 1.0, min = 0, max = 1, median = 1.0 | 1.664.314 | 99,65 % | `handoff for PHASE 2` |
| 10 | G1 candidate anomaly - candidate sentinel | `SELLERPLACE_AREA` | mode = -1; kich hoat boi: mode == min; p1 = -1.0, p99 = 3570.0, min = -1, max = 4000000, median = 3.0 | 762.675 | 45,66 % | `handoff for PHASE 2` |
| 11 | G2 observed anomaly - co gia tri am | `AMT_DOWN_PAYMENT` | min = -0.9; mo ta chinh thuc: Down payment on the previous application | 2 | 0,00 % | `handoff for STEP 1.6 va PHASE 2` |
| 12 | G2 observed anomaly - co gia tri am | `DAYS_DECISION` | min = -2922; mo ta chinh thuc: Relative to current application when was the decision about previous application made | 1.670.214 | 100,00 % | `handoff for STEP 1.6 va PHASE 2` |
| 13 | G2 observed anomaly - co gia tri am | `DAYS_FIRST_DRAWING` | min = -2922.0; mo ta chinh thuc: Relative to application date of current application when was the first disbursement of the previous application | 62.705 | 6,29 % | `handoff for STEP 1.6 va PHASE 2` |
| 14 | G2 observed anomaly - co gia tri am | `DAYS_FIRST_DUE` | min = -2892.0; mo ta chinh thuc: Relative to application date of current application when was the first due supposed to be of the previous application | 956.504 | 95,92 % | `handoff for STEP 1.6 va PHASE 2` |
| 15 | G2 observed anomaly - co gia tri am | `DAYS_LAST_DUE` | min = -2889.0; mo ta chinh thuc: Relative to application date of current application when was the last due date of the previous application | 785.928 | 78,82 % | `handoff for STEP 1.6 va PHASE 2` |
| 16 | G2 observed anomaly - co gia tri am | `DAYS_LAST_DUE_1ST_VERSION` | min = -2801.0; mo ta chinh thuc: Relative to application date of current application when was the first due of the previous application | 678.188 | 68,01 % | `handoff for STEP 1.6 va PHASE 2` |
| 17 | G2 observed anomaly - co gia tri am | `DAYS_TERMINATION` | min = -2874.0; mo ta chinh thuc: Relative to application date of current application when was the expected termination of the previous application | 771.236 | 77,34 % | `handoff for STEP 1.6 va PHASE 2` |
| 18 | G2 observed anomaly - co gia tri am | `RATE_DOWN_PAYMENT` | min = -1.4978763414307848e-05; mo ta chinh thuc: Down payment rate normalized on previous credit | 2 | 0,00 % | `handoff for STEP 1.6 va PHASE 2` |
| 19 | G2 observed anomaly - co gia tri am | `SELLERPLACE_AREA` | min = -1; mo ta chinh thuc: Selling area of seller place of the previous application | 762.675 | 45,66 % | `handoff for STEP 1.6 va PHASE 2` |
| 20 | G3 observed anomaly - ty le gia tri 0 cao | `NFLAG_INSURED_ON_APPROVAL` | ty le 0 = 0.667430; mo ta: Did the client requested insurance during the previous application | 665.527 | 66,74 % | `handoff for PHASE 2` |
| 21 | G3 observed anomaly - ty le gia tri 0 cao | `AMT_DOWN_PAYMENT` | ty le 0 = 0.477619; mo ta: Down payment on the previous application | 369.854 | 47,76 % | `handoff for PHASE 2` |
| 22 | G3 observed anomaly - ty le gia tri 0 cao | `RATE_DOWN_PAYMENT` | ty le 0 = 0.477619; mo ta: Down payment rate normalized on previous credit | 369.854 | 47,76 % | `handoff for PHASE 2` |
| 23 | G3 observed anomaly - ty le gia tri 0 cao | `AMT_APPLICATION` | ty le 0 = 0.234941; mo ta: For how much credit did client ask on the previous application | 392.402 | 23,49 % | `handoff for PHASE 2` |
| 24 | G3 observed anomaly - ty le gia tri 0 cao | `AMT_CREDIT` | ty le 0 = 0.201632; mo ta: Final credit amount on the previous application. This differs from AMT_APPLICATION in a way that the AMT_APPLICATION is the amount for which the client initially applied for, but during our approval process he could have received different amount - AMT_CREDIT | 336.768 | 20,16 % | `handoff for PHASE 2` |
| 25 | G3 observed anomaly - ty le gia tri 0 cao | `CNT_PAYMENT` | ty le 0 = 0.111700; mo ta: Term of previous credit at application of the previous application | 144.985 | 11,17 % | `handoff for PHASE 2` |
| 26 | G3 observed anomaly - ty le gia tri 0 cao | `SELLERPLACE_AREA` | ty le 0 = 0.036237; mo ta: Selling area of seller place of the previous application | 60.523 | 3,62 % | `handoff for PHASE 2` |
| 27 | G3 observed anomaly - ty le gia tri 0 cao | `AMT_GOODS_PRICE` | ty le 0 = 0.005347; mo ta: Goods price of good that client asked for (if applicable) on the previous application | 6.869 | 0,53 % | `handoff for PHASE 2` |
| 28 | G3 observed anomaly - ty le gia tri 0 cao | `NFLAG_LAST_APPL_IN_DAY` | ty le 0 = 0.003532; mo ta: Flag if the application was the last application per day of the client. Sometimes clients apply for more applications a day. Rarely it could also be error in our system that one application is in the database twice | 5.900 | 0,35 % | `handoff for PHASE 2` |
| 29 | G3 observed anomaly - ty le gia tri 0 cao | `AMT_ANNUITY` | ty le 0 = 0.001261; mo ta: Annuity of previous application | 1.637 | 0,13 % | `handoff for PHASE 2` |
| 30 | G3 observed anomaly - ty le gia tri 0 cao | `DAYS_LAST_DUE_1ST_VERSION` | ty le 0 = 0.000707; mo ta: Relative to application date of current application when was the first due of the previous application | 705 | 0,07 % | `handoff for PHASE 2` |
| 31 | G3 observed anomaly - ty le gia tri 0 cao | `HOUR_APPR_PROCESS_START` | ty le 0 = 0.000065; mo ta: Approximately at what day hour did the client apply for the previous application | 109 | 0,01 % | `handoff for PHASE 2` |
| 32 | G4 candidate anomaly - hang muc lech voi mo ta | `CHANNEL_TYPE` | hang muc 'Credit and cash offices': khong xuat hien trong mo ta chinh thuc | 719.968 | 43,11 % | `handoff for PHASE 2` |
| 33 | G4 candidate anomaly - hang muc lech voi mo ta | `CHANNEL_TYPE` | hang muc 'Country-wide': khong xuat hien trong mo ta chinh thuc | 494.690 | 29,62 % | `handoff for PHASE 2` |
| 34 | G4 candidate anomaly - hang muc lech voi mo ta | `CHANNEL_TYPE` | hang muc 'Stone': khong xuat hien trong mo ta chinh thuc | 212.083 | 12,70 % | `handoff for PHASE 2` |
| 35 | G4 candidate anomaly - hang muc lech voi mo ta | `CHANNEL_TYPE` | hang muc 'Regional / Local': khong xuat hien trong mo ta chinh thuc | 108.528 | 6,50 % | `handoff for PHASE 2` |
| 36 | G4 candidate anomaly - hang muc lech voi mo ta | `CHANNEL_TYPE` | hang muc 'Contact center': khong xuat hien trong mo ta chinh thuc | 71.297 | 4,27 % | `handoff for PHASE 2` |
| 37 | G4 candidate anomaly - hang muc lech voi mo ta | `CHANNEL_TYPE` | hang muc 'AP+ (Cash loan)': khong xuat hien trong mo ta chinh thuc | 57.046 | 3,42 % | `handoff for PHASE 2` |
| 38 | G4 candidate anomaly - hang muc lech voi mo ta | `CHANNEL_TYPE` | hang muc 'Channel of corporate sales': khong xuat hien trong mo ta chinh thuc | 6.150 | 0,37 % | `handoff for PHASE 2` |
| 39 | G4 candidate anomaly - hang muc lech voi mo ta | `CHANNEL_TYPE` | hang muc 'Car dealer': khong xuat hien trong mo ta chinh thuc | 452 | 0,03 % | `handoff for PHASE 2` |
| 40 | G4 candidate anomaly - hang muc lech voi mo ta | `CODE_REJECT_REASON` | hang muc 'XAP': khop token can quet; khong xuat hien trong mo ta chinh thuc | 1.353.093 | 81,01 % | `handoff for PHASE 2` |
| 41 | G4 candidate anomaly - hang muc lech voi mo ta | `CODE_REJECT_REASON` | hang muc 'HC': khong xuat hien trong mo ta chinh thuc | 175.231 | 10,49 % | `handoff for PHASE 2` |
| 42 | G4 candidate anomaly - hang muc lech voi mo ta | `CODE_REJECT_REASON` | hang muc 'LIMIT': khong xuat hien trong mo ta chinh thuc | 55.680 | 3,33 % | `handoff for PHASE 2` |
| 43 | G4 candidate anomaly - hang muc lech voi mo ta | `CODE_REJECT_REASON` | hang muc 'SCO': khong xuat hien trong mo ta chinh thuc | 37.467 | 2,24 % | `handoff for PHASE 2` |
| 44 | G4 candidate anomaly - hang muc lech voi mo ta | `CODE_REJECT_REASON` | hang muc 'CLIENT': khong xuat hien trong mo ta chinh thuc | 26.436 | 1,58 % | `handoff for PHASE 2` |
| 45 | G4 candidate anomaly - hang muc lech voi mo ta | `CODE_REJECT_REASON` | hang muc 'SCOFR': khong xuat hien trong mo ta chinh thuc | 12.811 | 0,77 % | `handoff for PHASE 2` |
| 46 | G4 candidate anomaly - hang muc lech voi mo ta | `CODE_REJECT_REASON` | hang muc 'XNA': khop token can quet; khong xuat hien trong mo ta chinh thuc | 5.244 | 0,31 % | `handoff for PHASE 2` |
| 47 | G4 candidate anomaly - hang muc lech voi mo ta | `CODE_REJECT_REASON` | hang muc 'VERIF': khong xuat hien trong mo ta chinh thuc | 3.535 | 0,21 % | `handoff for PHASE 2` |
| 48 | G4 candidate anomaly - hang muc lech voi mo ta | `CODE_REJECT_REASON` | hang muc 'SYSTEM': khong xuat hien trong mo ta chinh thuc | 717 | 0,04 % | `handoff for PHASE 2` |
| 49 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_CASH_LOAN_PURPOSE` | hang muc 'XAP': khop token can quet; khong xuat hien trong mo ta chinh thuc | 922.661 | 55,24 % | `handoff for PHASE 2` |
| 50 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_CASH_LOAN_PURPOSE` | hang muc 'XNA': khop token can quet; khong xuat hien trong mo ta chinh thuc | 677.918 | 40,59 % | `handoff for PHASE 2` |
| 51 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_CASH_LOAN_PURPOSE` | hang muc 'Repairs': khong xuat hien trong mo ta chinh thuc | 23.765 | 1,42 % | `handoff for PHASE 2` |
| 52 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_CASH_LOAN_PURPOSE` | hang muc 'Other': khop token can quet; khong xuat hien trong mo ta chinh thuc | 15.608 | 0,93 % | `handoff for PHASE 2` |
| 53 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_CASH_LOAN_PURPOSE` | hang muc 'Urgent needs': khong xuat hien trong mo ta chinh thuc | 8.412 | 0,50 % | `handoff for PHASE 2` |
| 54 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_CASH_LOAN_PURPOSE` | hang muc 'Buying a used car': khong xuat hien trong mo ta chinh thuc | 2.888 | 0,17 % | `handoff for PHASE 2` |
| 55 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_CASH_LOAN_PURPOSE` | hang muc 'Building a house or an annex': khong xuat hien trong mo ta chinh thuc | 2.693 | 0,16 % | `handoff for PHASE 2` |
| 56 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_CASH_LOAN_PURPOSE` | hang muc 'Everyday expenses': khong xuat hien trong mo ta chinh thuc | 2.416 | 0,14 % | `handoff for PHASE 2` |
| 57 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_CASH_LOAN_PURPOSE` | hang muc 'Medicine': khong xuat hien trong mo ta chinh thuc | 2.174 | 0,13 % | `handoff for PHASE 2` |
| 58 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_CASH_LOAN_PURPOSE` | hang muc 'Payments on other loans': khong xuat hien trong mo ta chinh thuc | 1.931 | 0,12 % | `handoff for PHASE 2` |
| 59 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_CASH_LOAN_PURPOSE` | hang muc 'Education': khong xuat hien trong mo ta chinh thuc | 1.573 | 0,09 % | `handoff for PHASE 2` |
| 60 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_CASH_LOAN_PURPOSE` | hang muc 'Journey': khong xuat hien trong mo ta chinh thuc | 1.239 | 0,07 % | `handoff for PHASE 2` |
| 61 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_CASH_LOAN_PURPOSE` | hang muc 'Purchase of electronic equipment': khong xuat hien trong mo ta chinh thuc | 1.061 | 0,06 % | `handoff for PHASE 2` |
| 62 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_CASH_LOAN_PURPOSE` | hang muc 'Buying a new car': khong xuat hien trong mo ta chinh thuc | 1.012 | 0,06 % | `handoff for PHASE 2` |
| 63 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_CASH_LOAN_PURPOSE` | hang muc 'Wedding / gift / holiday': khong xuat hien trong mo ta chinh thuc | 962 | 0,06 % | `handoff for PHASE 2` |
| 64 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_CASH_LOAN_PURPOSE` | hang muc 'Buying a home': khong xuat hien trong mo ta chinh thuc | 865 | 0,05 % | `handoff for PHASE 2` |
| 65 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_CASH_LOAN_PURPOSE` | hang muc 'Car repairs': khong xuat hien trong mo ta chinh thuc | 797 | 0,05 % | `handoff for PHASE 2` |
| 66 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_CASH_LOAN_PURPOSE` | hang muc 'Furniture': khong xuat hien trong mo ta chinh thuc | 749 | 0,04 % | `handoff for PHASE 2` |
| 67 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_CASH_LOAN_PURPOSE` | hang muc 'Buying a holiday home / land': khong xuat hien trong mo ta chinh thuc | 533 | 0,03 % | `handoff for PHASE 2` |
| 68 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_CASH_LOAN_PURPOSE` | hang muc 'Business development': khong xuat hien trong mo ta chinh thuc | 426 | 0,03 % | `handoff for PHASE 2` |
| 69 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_CLIENT_TYPE` | hang muc 'Repeater': khong xuat hien trong mo ta chinh thuc | 1.231.261 | 73,72 % | `handoff for PHASE 2` |
| 70 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_CLIENT_TYPE` | hang muc 'Refreshed': khong xuat hien trong mo ta chinh thuc | 135.649 | 8,12 % | `handoff for PHASE 2` |
| 71 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_CLIENT_TYPE` | hang muc 'XNA': khop token can quet; khong xuat hien trong mo ta chinh thuc | 1.941 | 0,12 % | `handoff for PHASE 2` |
| 72 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_CONTRACT_STATUS` | hang muc 'Canceled': khong xuat hien trong mo ta chinh thuc | 316.319 | 18,94 % | `handoff for PHASE 2` |
| 73 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_CONTRACT_STATUS` | hang muc 'Refused': khong xuat hien trong mo ta chinh thuc | 290.678 | 17,40 % | `handoff for PHASE 2` |
| 74 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_CONTRACT_STATUS` | hang muc 'Unused offer': khong xuat hien trong mo ta chinh thuc | 26.436 | 1,58 % | `handoff for PHASE 2` |
| 75 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_CONTRACT_TYPE` | hang muc 'Cash loans': khong xuat hien trong mo ta chinh thuc | 747.553 | 44,76 % | `handoff for PHASE 2` |
| 76 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_CONTRACT_TYPE` | hang muc 'Consumer loans': khong xuat hien trong mo ta chinh thuc | 729.151 | 43,66 % | `handoff for PHASE 2` |
| 77 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_CONTRACT_TYPE` | hang muc 'Revolving loans': khong xuat hien trong mo ta chinh thuc | 193.164 | 11,57 % | `handoff for PHASE 2` |
| 78 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_CONTRACT_TYPE` | hang muc 'XNA': khop token can quet; khong xuat hien trong mo ta chinh thuc | 346 | 0,02 % | `handoff for PHASE 2` |
| 79 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_GOODS_CATEGORY` | hang muc 'XNA': khop token can quet; khong xuat hien trong mo ta chinh thuc | 950.809 | 56,93 % | `handoff for PHASE 2` |
| 80 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_GOODS_CATEGORY` | hang muc 'Mobile': khong xuat hien trong mo ta chinh thuc | 224.708 | 13,45 % | `handoff for PHASE 2` |
| 81 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_GOODS_CATEGORY` | hang muc 'Consumer Electronics': khong xuat hien trong mo ta chinh thuc | 121.576 | 7,28 % | `handoff for PHASE 2` |
| 82 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_GOODS_CATEGORY` | hang muc 'Computers': khong xuat hien trong mo ta chinh thuc | 105.769 | 6,33 % | `handoff for PHASE 2` |
| 83 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_GOODS_CATEGORY` | hang muc 'Audio/Video': khong xuat hien trong mo ta chinh thuc | 99.441 | 5,95 % | `handoff for PHASE 2` |
| 84 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_GOODS_CATEGORY` | hang muc 'Furniture': khong xuat hien trong mo ta chinh thuc | 53.656 | 3,21 % | `handoff for PHASE 2` |
| 85 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_GOODS_CATEGORY` | hang muc 'Photo / Cinema Equipment': khong xuat hien trong mo ta chinh thuc | 25.021 | 1,50 % | `handoff for PHASE 2` |
| 86 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_GOODS_CATEGORY` | hang muc 'Construction Materials': khong xuat hien trong mo ta chinh thuc | 24.995 | 1,50 % | `handoff for PHASE 2` |
| 87 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_GOODS_CATEGORY` | hang muc 'Clothing and Accessories': khong xuat hien trong mo ta chinh thuc | 23.554 | 1,41 % | `handoff for PHASE 2` |
| 88 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_GOODS_CATEGORY` | hang muc 'Auto Accessories': khong xuat hien trong mo ta chinh thuc | 7.381 | 0,44 % | `handoff for PHASE 2` |
| 89 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_GOODS_CATEGORY` | hang muc 'Jewelry': khong xuat hien trong mo ta chinh thuc | 6.290 | 0,38 % | `handoff for PHASE 2` |
| 90 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_GOODS_CATEGORY` | hang muc 'Homewares': khong xuat hien trong mo ta chinh thuc | 5.023 | 0,30 % | `handoff for PHASE 2` |
| 91 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_GOODS_CATEGORY` | hang muc 'Medical Supplies': khong xuat hien trong mo ta chinh thuc | 3.843 | 0,23 % | `handoff for PHASE 2` |
| 92 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_GOODS_CATEGORY` | hang muc 'Vehicles': khong xuat hien trong mo ta chinh thuc | 3.370 | 0,20 % | `handoff for PHASE 2` |
| 93 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_GOODS_CATEGORY` | hang muc 'Sport and Leisure': khong xuat hien trong mo ta chinh thuc | 2.981 | 0,18 % | `handoff for PHASE 2` |
| 94 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_GOODS_CATEGORY` | hang muc 'Gardening': khong xuat hien trong mo ta chinh thuc | 2.668 | 0,16 % | `handoff for PHASE 2` |
| 95 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_GOODS_CATEGORY` | hang muc 'Other': khop token can quet; khong xuat hien trong mo ta chinh thuc | 2.554 | 0,15 % | `handoff for PHASE 2` |
| 96 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_GOODS_CATEGORY` | hang muc 'Office Appliances': khong xuat hien trong mo ta chinh thuc | 2.333 | 0,14 % | `handoff for PHASE 2` |
| 97 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_GOODS_CATEGORY` | hang muc 'Tourism': khong xuat hien trong mo ta chinh thuc | 1.659 | 0,10 % | `handoff for PHASE 2` |
| 98 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_GOODS_CATEGORY` | hang muc 'Medicine': khong xuat hien trong mo ta chinh thuc | 1.550 | 0,09 % | `handoff for PHASE 2` |
| 99 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_PAYMENT_TYPE` | hang muc 'Cash through the bank': khong xuat hien trong mo ta chinh thuc | 1.033.552 | 61,88 % | `handoff for PHASE 2` |
| 100 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_PAYMENT_TYPE` | hang muc 'XNA': khop token can quet; khong xuat hien trong mo ta chinh thuc | 627.384 | 37,56 % | `handoff for PHASE 2` |
| 101 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_PAYMENT_TYPE` | hang muc 'Non-cash from your account': khong xuat hien trong mo ta chinh thuc | 8.193 | 0,49 % | `handoff for PHASE 2` |
| 102 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_PAYMENT_TYPE` | hang muc 'Cashless from the account of the employer': khong xuat hien trong mo ta chinh thuc | 1.085 | 0,06 % | `handoff for PHASE 2` |
| 103 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_PORTFOLIO` | hang muc 'XNA': khop token can quet; khong xuat hien trong mo ta chinh thuc | 372.230 | 22,29 % | `handoff for PHASE 2` |
| 104 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_PORTFOLIO` | hang muc 'Cards': khong xuat hien trong mo ta chinh thuc | 144.985 | 8,68 % | `handoff for PHASE 2` |
| 105 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_PORTFOLIO` | hang muc 'Cars': khong xuat hien trong mo ta chinh thuc | 425 | 0,03 % | `handoff for PHASE 2` |
| 106 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_PRODUCT_TYPE` | hang muc 'XNA': khop token can quet; khong xuat hien trong mo ta chinh thuc | 1.063.666 | 63,68 % | `handoff for PHASE 2` |
| 107 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_SELLER_INDUSTRY` | hang muc 'XNA': khop token can quet; khong xuat hien trong mo ta chinh thuc | 855.720 | 51,23 % | `handoff for PHASE 2` |
| 108 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_SELLER_INDUSTRY` | hang muc 'Consumer electronics': khong xuat hien trong mo ta chinh thuc | 398.265 | 23,85 % | `handoff for PHASE 2` |
| 109 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_SELLER_INDUSTRY` | hang muc 'Connectivity': khong xuat hien trong mo ta chinh thuc | 276.029 | 16,53 % | `handoff for PHASE 2` |
| 110 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_SELLER_INDUSTRY` | hang muc 'Furniture': khong xuat hien trong mo ta chinh thuc | 57.849 | 3,46 % | `handoff for PHASE 2` |
| 111 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_SELLER_INDUSTRY` | hang muc 'Construction': khong xuat hien trong mo ta chinh thuc | 29.781 | 1,78 % | `handoff for PHASE 2` |
| 112 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_SELLER_INDUSTRY` | hang muc 'Clothing': khong xuat hien trong mo ta chinh thuc | 23.949 | 1,43 % | `handoff for PHASE 2` |
| 113 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_SELLER_INDUSTRY` | hang muc 'Auto technology': khong xuat hien trong mo ta chinh thuc | 4.990 | 0,30 % | `handoff for PHASE 2` |
| 114 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_SELLER_INDUSTRY` | hang muc 'Jewelry': khong xuat hien trong mo ta chinh thuc | 2.709 | 0,16 % | `handoff for PHASE 2` |
| 115 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_SELLER_INDUSTRY` | hang muc 'MLM partners': khong xuat hien trong mo ta chinh thuc | 1.215 | 0,07 % | `handoff for PHASE 2` |
| 116 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_SELLER_INDUSTRY` | hang muc 'Tourism': khong xuat hien trong mo ta chinh thuc | 513 | 0,03 % | `handoff for PHASE 2` |
| 117 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_TYPE_SUITE` | hang muc 'Unaccompanied': khong xuat hien trong mo ta chinh thuc | 508.970 | 30,47 % | `handoff for PHASE 2` |
| 118 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_TYPE_SUITE` | hang muc 'Family': khong xuat hien trong mo ta chinh thuc | 213.263 | 12,77 % | `handoff for PHASE 2` |
| 119 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_TYPE_SUITE` | hang muc 'Spouse, partner': khong xuat hien trong mo ta chinh thuc | 67.069 | 4,02 % | `handoff for PHASE 2` |
| 120 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_TYPE_SUITE` | hang muc 'Children': khong xuat hien trong mo ta chinh thuc | 31.566 | 1,89 % | `handoff for PHASE 2` |
| 121 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_TYPE_SUITE` | hang muc 'Other_B': khong xuat hien trong mo ta chinh thuc | 17.624 | 1,06 % | `handoff for PHASE 2` |
| 122 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_TYPE_SUITE` | hang muc 'Other_A': khong xuat hien trong mo ta chinh thuc | 9.077 | 0,54 % | `handoff for PHASE 2` |
| 123 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_TYPE_SUITE` | hang muc 'Group of people': khong xuat hien trong mo ta chinh thuc | 2.240 | 0,13 % | `handoff for PHASE 2` |
| 124 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_YIELD_GROUP` | hang muc 'XNA': khop token can quet; khong xuat hien trong mo ta chinh thuc | 517.215 | 30,97 % | `handoff for PHASE 2` |
| 125 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_YIELD_GROUP` | hang muc 'middle': khong xuat hien trong mo ta chinh thuc | 385.532 | 23,08 % | `handoff for PHASE 2` |
| 126 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_YIELD_GROUP` | hang muc 'low_normal': khong xuat hien trong mo ta chinh thuc | 322.095 | 19,28 % | `handoff for PHASE 2` |
| 127 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_YIELD_GROUP` | hang muc 'low_action': khong xuat hien trong mo ta chinh thuc | 92.041 | 5,51 % | `handoff for PHASE 2` |
| 128 | G4 candidate anomaly - hang muc lech voi mo ta | `PRODUCT_COMBINATION` | hang muc 'Cash': khong xuat hien trong mo ta chinh thuc | 285.990 | 17,12 % | `handoff for PHASE 2` |
| 129 | G4 candidate anomaly - hang muc lech voi mo ta | `PRODUCT_COMBINATION` | hang muc 'POS household with interest': khong xuat hien trong mo ta chinh thuc | 263.622 | 15,78 % | `handoff for PHASE 2` |
| 130 | G4 candidate anomaly - hang muc lech voi mo ta | `PRODUCT_COMBINATION` | hang muc 'POS mobile with interest': khong xuat hien trong mo ta chinh thuc | 220.670 | 13,21 % | `handoff for PHASE 2` |
| 131 | G4 candidate anomaly - hang muc lech voi mo ta | `PRODUCT_COMBINATION` | hang muc 'Cash X-Sell: middle': khong xuat hien trong mo ta chinh thuc | 143.883 | 8,61 % | `handoff for PHASE 2` |
| 132 | G4 candidate anomaly - hang muc lech voi mo ta | `PRODUCT_COMBINATION` | hang muc 'Cash X-Sell: low': khong xuat hien trong mo ta chinh thuc | 130.248 | 7,80 % | `handoff for PHASE 2` |
| 133 | G4 candidate anomaly - hang muc lech voi mo ta | `PRODUCT_COMBINATION` | hang muc 'Card Street': khong xuat hien trong mo ta chinh thuc | 112.582 | 6,74 % | `handoff for PHASE 2` |
| 134 | G4 candidate anomaly - hang muc lech voi mo ta | `PRODUCT_COMBINATION` | hang muc 'POS industry with interest': khong xuat hien trong mo ta chinh thuc | 98.833 | 5,92 % | `handoff for PHASE 2` |
| 135 | G4 candidate anomaly - hang muc lech voi mo ta | `PRODUCT_COMBINATION` | hang muc 'POS household without interest': khong xuat hien trong mo ta chinh thuc | 82.908 | 4,96 % | `handoff for PHASE 2` |
| 136 | G4 candidate anomaly - hang muc lech voi mo ta | `PRODUCT_COMBINATION` | hang muc 'Card X-Sell': khong xuat hien trong mo ta chinh thuc | 80.582 | 4,82 % | `handoff for PHASE 2` |
| 137 | G4 candidate anomaly - hang muc lech voi mo ta | `PRODUCT_COMBINATION` | hang muc 'Cash Street: high': khong xuat hien trong mo ta chinh thuc | 59.639 | 3,57 % | `handoff for PHASE 2` |
| 138 | G4 candidate anomaly - hang muc lech voi mo ta | `PRODUCT_COMBINATION` | hang muc 'Cash X-Sell: high': khong xuat hien trong mo ta chinh thuc | 59.301 | 3,55 % | `handoff for PHASE 2` |
| 139 | G4 candidate anomaly - hang muc lech voi mo ta | `PRODUCT_COMBINATION` | hang muc 'Cash Street: middle': khong xuat hien trong mo ta chinh thuc | 34.658 | 2,08 % | `handoff for PHASE 2` |
| 140 | G4 candidate anomaly - hang muc lech voi mo ta | `PRODUCT_COMBINATION` | hang muc 'Cash Street: low': khong xuat hien trong mo ta chinh thuc | 33.834 | 2,03 % | `handoff for PHASE 2` |
| 141 | G4 candidate anomaly - hang muc lech voi mo ta | `PRODUCT_COMBINATION` | hang muc 'POS mobile without interest': khong xuat hien trong mo ta chinh thuc | 24.082 | 1,44 % | `handoff for PHASE 2` |
| 142 | G4 candidate anomaly - hang muc lech voi mo ta | `PRODUCT_COMBINATION` | hang muc 'POS other with interest': khong xuat hien trong mo ta chinh thuc | 23.879 | 1,43 % | `handoff for PHASE 2` |
| 143 | G4 candidate anomaly - hang muc lech voi mo ta | `PRODUCT_COMBINATION` | hang muc 'POS industry without interest': khong xuat hien trong mo ta chinh thuc | 12.602 | 0,75 % | `handoff for PHASE 2` |
| 144 | G4 candidate anomaly - hang muc lech voi mo ta | `PRODUCT_COMBINATION` | hang muc 'POS others without interest': khong xuat hien trong mo ta chinh thuc | 2.555 | 0,15 % | `handoff for PHASE 2` |
| 145 | G4 candidate anomaly - hang muc lech voi mo ta | `WEEKDAY_APPR_PROCESS_START` | hang muc 'TUESDAY': khong xuat hien trong mo ta chinh thuc | 255.118 | 15,27 % | `handoff for PHASE 2` |
| 146 | G4 candidate anomaly - hang muc lech voi mo ta | `WEEKDAY_APPR_PROCESS_START` | hang muc 'WEDNESDAY': khong xuat hien trong mo ta chinh thuc | 255.010 | 15,27 % | `handoff for PHASE 2` |
| 147 | G4 candidate anomaly - hang muc lech voi mo ta | `WEEKDAY_APPR_PROCESS_START` | hang muc 'MONDAY': khong xuat hien trong mo ta chinh thuc | 253.557 | 15,18 % | `handoff for PHASE 2` |
| 148 | G4 candidate anomaly - hang muc lech voi mo ta | `WEEKDAY_APPR_PROCESS_START` | hang muc 'FRIDAY': khong xuat hien trong mo ta chinh thuc | 252.048 | 15,09 % | `handoff for PHASE 2` |
| 149 | G4 candidate anomaly - hang muc lech voi mo ta | `WEEKDAY_APPR_PROCESS_START` | hang muc 'THURSDAY': khong xuat hien trong mo ta chinh thuc | 249.099 | 14,91 % | `handoff for PHASE 2` |
| 150 | G4 candidate anomaly - hang muc lech voi mo ta | `WEEKDAY_APPR_PROCESS_START` | hang muc 'SATURDAY': khong xuat hien trong mo ta chinh thuc | 240.631 | 14,41 % | `handoff for PHASE 2` |
| 151 | G4 candidate anomaly - hang muc lech voi mo ta | `WEEKDAY_APPR_PROCESS_START` | hang muc 'SUNDAY': khong xuat hien trong mo ta chinh thuc | 164.751 | 9,86 % | `handoff for PHASE 2` |

### `installments_payments` — 6 mục

| # | Loại | Cột | Bằng chứng | Số bản ghi | Tỷ lệ | Bàn giao |
|---:|---|---|---|---:|---:|---|
| 1 | G1 candidate anomaly - candidate sentinel | `NUM_INSTALMENT_NUMBER` | mode = 1; kich hoat boi: mode == min; p1 = 1.0, p99 = 121.0, min = 1, max = 277, median = 8.0 | 1.004.160 | 7,38 % | `handoff for PHASE 2` |
| 2 | G2 observed anomaly - co gia tri am | `DAYS_ENTRY_PAYMENT` | min = -4921.0; mo ta chinh thuc: When was the installments of previous credit paid actually (relative to application date of current loan) | 13.602.496 | 100,00 % | `handoff for STEP 1.6 va PHASE 2` |
| 3 | G2 observed anomaly - co gia tri am | `DAYS_INSTALMENT` | min = -2922.0; mo ta chinh thuc: When the installment of previous credit was supposed to be paid (relative to application date of current loan) | 13.605.401 | 100,00 % | `handoff for STEP 1.6 va PHASE 2` |
| 4 | G3 observed anomaly - ty le gia tri 0 cao | `NUM_INSTALMENT_VERSION` | ty le 0 = 0.300065; mo ta: Version of installment calendar (0 is for credit card) of previous credit. Change of installment version from month to month signifies that some parameter of payment calendar has changed | 4.082.498 | 30,01 % | `handoff for PHASE 2` |
| 5 | G3 observed anomaly - ty le gia tri 0 cao | `AMT_PAYMENT` | ty le 0 = 0.000106; mo ta: What the client actually paid on previous credit on this installment | 1.440 | 0,01 % | `handoff for PHASE 2` |
| 6 | G3 observed anomaly - ty le gia tri 0 cao | `AMT_INSTALMENT` | ty le 0 = 0.000021; mo ta: What was the prescribed installment amount of previous credit on this installment | 290 | 0,00 % | `handoff for PHASE 2` |

**G8.** KHONG AP DUNG trong lan chay nay: tu dien chinh thuc khong khai bao quan he cong/tru giua cac cot duoi dang may doc duoc. Kiem thu cong ban giao PHASE 2.

## 9. Figure

Đúng **13** figure theo FIXED FIGURE INVENTORY Owner duyệt
2026-09-28. Inclusion **không** phải phát biểu về độ quan trọng.

Figure 08 vẽ `AMT_INSTALMENT` và `AMT_PAYMENT` thành **hai phân phối riêng**; figure 09 vẽ
`DAYS_INSTALMENT` và `DAYS_ENTRY_PAYMENT` thành **hai phân phối riêng**. Không figure nào
vẽ hiệu của hai cột.

![01-prev-missingness.png](evidence/03-khao-sat-previous/figures/01-prev-missingness.png)

![02-prev-amt.png](evidence/03-khao-sat-previous/figures/02-prev-amt.png)

![03-prev-days.png](evidence/03-khao-sat-previous/figures/03-prev-days.png)

![04-prev-contract-status.png](evidence/03-khao-sat-previous/figures/04-prev-contract-status.png)

![05-prev-reject-reason.png](evidence/03-khao-sat-previous/figures/05-prev-reject-reason.png)

![06-prev-categorical-four.png](evidence/03-khao-sat-previous/figures/06-prev-categorical-four.png)

![07-inst-missingness.png](evidence/03-khao-sat-previous/figures/07-inst-missingness.png)

![08-inst-amt.png](evidence/03-khao-sat-previous/figures/08-inst-amt.png)

![09-inst-days.png](evidence/03-khao-sat-previous/figures/09-inst-days.png)

![10-inst-instalment-number.png](evidence/03-khao-sat-previous/figures/10-inst-instalment-number.png)

![11-payments-per-prev.png](evidence/03-khao-sat-previous/figures/11-payments-per-prev.png)

![12-coverage.png](evidence/03-khao-sat-previous/figures/12-coverage.png)

![13-prev-per-customer.png](evidence/03-khao-sat-previous/figures/13-prev-per-customer.png)

## 10. Ranh giới của STEP 1.4

### Phép trừ bị cấm

**Cấm** tính hiệu `AMT_PAYMENT` − `AMT_INSTALMENT` trong STEP 1.4.

**Cấm** tính hiệu `DAYS_ENTRY_PAYMENT` − `DAYS_INSTALMENT` trong STEP 1.4.

Hiệu của hai cặp cột trên là **feature phái sinh**, thuộc PHASE 2. Đặt tên cho hiệu đó —
chẳng hạn mức trả thiếu hay độ trễ thanh toán — là **diễn giải nghiệp vụ**, không phải mô
tả dữ liệu. STEP 1.4 chỉ mô tả **từng cột riêng**.

### Ngữ nghĩa thời gian — `UNRESOLVED`

Tám cột mang tiền tố `DAYS_`: sáu ở `previous_application` và hai ở
`installments_payments`. Tài liệu chỉ mô tả miền giá trị, phân vị, dấu và đầu mút.
**Không** định nghĩa cột thời gian, **không** chốt mốc quy chiếu, **không** kết luận rò rỉ,
**không** chốt cách xử lý. Thuộc **STEP 1.6** và **STEP 1.7**.

`NUM_INSTALMENT_VERSION` và `NUM_INSTALMENT_NUMBER` là **số thứ tự kỳ trả góp**, không phải mốc thời gian. Không đếm chúng vào nhóm cột thời gian.

### Thao tác không thực hiện

Không tổng hợp lên cấp khách hàng · không tổng hợp lên cấp `SK_ID_PREV` từ cột đo lường của `installments_payments` · không tạo biến phái sinh · không tỷ lệ nghiệp vụ · không target association · không bad rate · không kiểm định phân biệt · không chọn biến · không điền khuyết · không mã hoá ngoài chính sách `category` đã chốt · không chuẩn hoá · không xử lý giá trị cực đoan · không chia tập · không mô hình.

## 11. Hạn chế và bàn giao

| Nội dung | Đích |
|---|---|
| Ý nghĩa nghiệp vụ của nhiều dòng cùng bộ ba khóa ứng viên — `[CHƯA XÁC ĐỊNH]` | **PHASE 2** |
| Miền giá trị tám cột `DAYS_*` — để định nghĩa ngữ nghĩa thời gian | **STEP 1.6** |
| Anomaly inventory kèm bằng chứng | **STEP 1.7** và **PHASE 2** |
| Hạn chế phương pháp của G1 trên biến nhị phân và biến bị chặn | **PHASE 2** |
| Bảng missingness — **đầu vào** cho quyết định, không phải quyết định | **PHASE 2** |
| Cardinality K5a/K5b — đầu vào cho thiết kế tổng hợp | **PHASE 2** |
| Độ phủ K8a = 291.057, K8b = 291.643 — mẫu số bảng độ phủ | **STEP 1.8** |
| Quan hệ cộng/trừ giữa các cột — cần đọc thủ công | **PHASE 2** |

Mọi mục trên là **câu hỏi mở**, không phải việc đã làm.

---

## Findings

Chỉ quan sát. Không khuyến nghị xử lý.

1. `previous_application` có 1.670.214 dòng trên 1.670.214 `SK_ID_PREV` phân biệt; `SK_ID_PREV` duy nhất.
2. `installments_payments` có 13.605.401 dòng trên 997.752 `SK_ID_PREV` phân biệt; **không** tập khóa nào duy nhất ngoài toàn bộ 8 cột.
3. Trung vị **10,0** lần trả trên mỗi `SK_ID_PREV`, tối đa 293.
4. Trung vị **4,0** hồ sơ vay trước đó trên mỗi khách, tối đa 77.
5. Độ phủ: `previous_application` **94,65 %**, `installments_payments` **94,84 %** — cả hai đo trực tiếp.
6. Toàn vẹn tham chiếu: K6a = 38.847, K7a = 711.309, K9 lệch = 0.
7. Anomaly inventory: `previous_application` 151 mục, `installments_payments` 6 mục — tất cả ở trạng thái quan sát hoặc ứng viên, đều có đích bàn giao.

---

**STEP 1.4 — tài liệu mô tả. Không quyết định tiền xử lý, không tổng hợp feature, không
kết luận rò rỉ, không định nghĩa ngữ nghĩa thời gian, không tham số mô hình.**
