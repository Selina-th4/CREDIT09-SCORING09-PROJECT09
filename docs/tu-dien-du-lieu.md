# Từ điển dữ liệu

**Dự án:** CREDIT09-SCORING09-PROJECT09  
**STEP:** PHASE 1 / STEP 1.1 — Data Dictionary  
**Sinh ngày:** 2026-09-27

## 1. Mục đích và phạm vi

Tài liệu này chuẩn hoá mô tả cột của 7 bảng sinh feature, lấy **nguyên văn** từ từ điển
chính thức của Home Credit. Nó là tài liệu tra cứu cho các STEP sau của PHASE 1 và cho PHASE 2.

Tài liệu **không** chứa: diễn giải nghiệp vụ tự viết, phân tích thống kê, quyết định tiền xử lý,
hay bất kỳ kết luận nào về ngữ nghĩa thời gian hoặc rò rỉ. Xem mục 9.

## 2. Source of truth

| Mục | Giá trị |
|---|---|
| Nguồn mô tả cột | `HomeCredit_columns_description.csv` |
| Vị trí | `data/raw/` |
| Mã hoá | `latin-1` — đọc bằng `utf-8` sẽ lỗi giải mã |
| Cột trong nguồn | `Unnamed: 0`, `Table`, `Row`, `Description`, `Special` |
| Bảng sinh feature | 7, khai báo ở `src/config.py` |
| Quy tắc sửa tên | `src/loading.py` → `DICTIONARY_NAME_FIXES` |
| Cột ma | `src/loading.py` → `DICTIONARY_PHANTOM_COLUMNS` |

Quyết định liên quan: **DEC-007** (từ điển chính thức là nguồn mô tả cột), **DEC-008** (dữ liệu
thô bất biến), **DEC-004** (7 bảng sinh feature), **DEC-005** (loại `application_test.csv`).

**Không dùng nguồn thay thế.** Không lấy mô tả từ Kaggle discussion, blog, notebook cũ hay suy
diễn của người thực hiện. Nếu cần nguồn khác để hiểu một điểm lệch, nguồn đó chỉ là **bằng chứng
bổ trợ**, không thay thế nguồn chính thức.

## 3. Danh sách bảng

| # | Bảng thô | Nhãn trong từ điển | Dòng | Cột |
|---|---|---|---:|---:|
| 1 | `application_train.csv` | `application_{train\|test}.csv` | 307,511 | 122 |
| 2 | `bureau.csv` | `bureau.csv` | 1,716,428 | 17 |
| 3 | `bureau_balance.csv` | `bureau_balance.csv` | 27,299,925 | 3 |
| 4 | `previous_application.csv` | `previous_application.csv` | 1,670,214 | 37 |
| 5 | `installments_payments.csv` | `installments_payments.csv` | 13,605,401 | 8 |
| 6 | `POS_CASH_balance.csv` | `POS_CASH_balance.csv` | 10,001,358 | 8 |
| 7 | `credit_card_balance.csv` | `credit_card_balance.csv` | 3,840,312 | 23 |
| | **Tổng** | | **58,441,149** | **218** |

Không thuộc phạm vi: `application_test.csv`, `sample_submission.csv` (DEC-005).

## 4. Thống kê dictionary

**Tổng số bản ghi mô tả: 219** — đếm trực tiếp từ nguồn.

### 4.1. Phân bố theo bảng

| Nhãn trong từ điển | Bản ghi mô tả | Cột trong schema thô |
|---|---:|---:|
| `application_{train\|test}.csv` | 122 | 122 |
| `bureau.csv` | 17 | 17 |
| `bureau_balance.csv` | 3 | 3 |
| `previous_application.csv` | 38 | 37 |
| `installments_payments.csv` | 8 | 8 |
| `POS_CASH_balance.csv` | 8 | 8 |
| `credit_card_balance.csv` | 23 | 23 |
| **Tổng** | **219** | **218** |

### 4.2. Độ phủ hai chiều

Tính **sau khi** áp quy tắc sửa tên ở mục 5.

| Bảng thô | Cột thô | Mô tả | Khớp | Chỉ có trong từ điển | Chỉ có trong schema thô |
|---|---:|---:|---:|---:|---:|
| `application_train.csv` | 122 | 122 | 122 | 0 | 0 |
| `bureau.csv` | 17 | 17 | 17 | 0 | 0 |
| `bureau_balance.csv` | 3 | 3 | 3 | 0 | 0 |
| `previous_application.csv` | 37 | 38 | 37 | 1 | 0 |
| `installments_payments.csv` | 8 | 8 | 8 | 0 | 0 |
| `POS_CASH_balance.csv` | 8 | 8 | 8 | 0 | 0 |
| `credit_card_balance.csv` | 23 | 23 | 23 | 0 | 0 |
| **Tổng** | **218** | **219** | **218** | **1** | **0** |

- **Từ điển → schema thô:** 218/219 bản ghi mô tả khớp một cột thô. 1 bản ghi không khớp — xem mục 6.
- **Schema thô → từ điển:** 218/218 cột thô có mô tả chính thức. 0 cột không có mô tả.

Không có trùng lặp cặp (bảng, cột) trong từ điển sau khi áp quy tắc sửa tên.

## 5. Quy tắc ánh xạ tên cột

Tên trong từ điển chính thức có chỗ không khớp tên cột thật trong file CSV. `src/loading.py`
khai báo quy tắc chuẩn hoá; tài liệu này áp dụng đúng các quy tắc đó, **không thêm quy tắc mới**.

| # | Tên trong từ điển | Tên chuẩn (schema thô) | Lý do / nguồn | Bảng bị ảnh hưởng | Số bản ghi |
|---|---|---|---|---|---:|
| 1 | `'SK_ID_PREV '` | `SK_ID_PREV` | Tên trong từ điển thừa một dấu cách ở cuối; khai báo ở `src/loading.py` | `POS_CASH_balance.csv`, `credit_card_balance.csv`, `previous_application.csv`, `installments_payments.csv` | 4 |
| 2 | `'SK_BUREAU_ID'` | `SK_ID_BUREAU` | Tên trong từ điển viết đảo thứ tự thành phần; khai báo ở `src/loading.py` | `bureau.csv`, `bureau_balance.csv` | 2 |
| | | | | **Tổng** | **6** |

**2 quy tắc, 6 bản ghi mô tả bị ảnh hưởng.** Con số này được đếm trực tiếp từ nguồn.

> Đây là điểm lệch giữa **tài liệu** và **schema thô**, không phải lỗi dữ liệu. Không sửa file thô,
> không sửa từ điển gốc — chỉ chuẩn hoá khi đọc.

## 6. Phantom / unmatched columns

| Cột | Bảng theo từ điển | Có trong schema thô? | Trạng thái | Bằng chứng |
|---|---|---|---|---|
| `NFLAG_MICRO_CASH` | `previous_application.csv` | **Không** | `DICTIONARY_ONLY / PHANTOM` | Mô tả: *Flag Micro finance loan*; đọc header `previous_application.csv` không thấy cột này |

Đây là lý do `previous_application.csv` có **38** bản ghi mô tả nhưng schema thô chỉ có
**37** cột.

**Không xoá mô tả, không xoá cột, không sửa file thô, không kết luận rằng từ điển 'sai'.**
Chỉ ghi nhận điểm lệch.

## 7. Data dictionary chính thức

Mô tả lấy **nguyên văn** từ nguồn chính thức. Cột `Special` cũng là nội dung của nguồn.

| Cột trong bảng | Nghĩa |
|---|---|
| **Table** | Bảng thô trong phạm vi dự án |
| **Column** | Tên cột **chuẩn hoá** theo mục 5 |
| **Official Description** | Trích nguyên văn trường `Description` |
| **Dictionary Source** | Nhãn bảng và số thứ tự dòng trong file nguồn |
| **Raw Schema Status** | `MATCHED` nếu cột có trong header thô; `DICTIONARY_ONLY` nếu không |
| **Notes** | Trường `Special` của nguồn, và ghi chú chuẩn hoá tên nếu có |

**Không có cột diễn giải nghiệp vụ tự viết trong bảng này.**

### 7.1. `application_train.csv`

122 bản ghi mô tả · 122 cột trong schema thô

| Table | Column | Official Description | Dictionary Source | Raw Schema Status | Notes |
|---|---|---|---|---|---|
| `application_train.csv` | `SK_ID_CURR` | ID of loan in our sample | `application_{train\|test}.csv` #1 | MATCHED | — |
| `application_train.csv` | `TARGET` | Target variable (1 - client with payment difficulties: he/she had late payment more than X days on at least one of the first Y installments of the loan in our sample, 0 - all other cases) | `application_{train\|test}.csv` #2 | MATCHED | — |
| `application_train.csv` | `NAME_CONTRACT_TYPE` | Identification if loan is cash or revolving | `application_{train\|test}.csv` #5 | MATCHED | — |
| `application_train.csv` | `CODE_GENDER` | Gender of the client | `application_{train\|test}.csv` #6 | MATCHED | — |
| `application_train.csv` | `FLAG_OWN_CAR` | Flag if the client owns a car | `application_{train\|test}.csv` #7 | MATCHED | — |
| `application_train.csv` | `FLAG_OWN_REALTY` | Flag if client owns a house or flat | `application_{train\|test}.csv` #8 | MATCHED | — |
| `application_train.csv` | `CNT_CHILDREN` | Number of children the client has | `application_{train\|test}.csv` #9 | MATCHED | — |
| `application_train.csv` | `AMT_INCOME_TOTAL` | Income of the client | `application_{train\|test}.csv` #10 | MATCHED | — |
| `application_train.csv` | `AMT_CREDIT` | Credit amount of the loan | `application_{train\|test}.csv` #11 | MATCHED | — |
| `application_train.csv` | `AMT_ANNUITY` | Loan annuity | `application_{train\|test}.csv` #12 | MATCHED | — |
| `application_train.csv` | `AMT_GOODS_PRICE` | For consumer loans it is the price of the goods for which the loan is given | `application_{train\|test}.csv` #13 | MATCHED | — |
| `application_train.csv` | `NAME_TYPE_SUITE` | Who was accompanying client when he was applying for the loan | `application_{train\|test}.csv` #14 | MATCHED | — |
| `application_train.csv` | `NAME_INCOME_TYPE` | Clients income type (businessman, working, maternity leave, ) | `application_{train\|test}.csv` #15 | MATCHED | Mô tả nguồn chứa **U+0085** — bản hiển thị đã chuẩn hoá, xem mục 8.1 |
| `application_train.csv` | `NAME_EDUCATION_TYPE` | Level of highest education the client achieved | `application_{train\|test}.csv` #16 | MATCHED | — |
| `application_train.csv` | `NAME_FAMILY_STATUS` | Family status of the client | `application_{train\|test}.csv` #17 | MATCHED | — |
| `application_train.csv` | `NAME_HOUSING_TYPE` | What is the housing situation of the client (renting, living with parents, ...) | `application_{train\|test}.csv` #18 | MATCHED | — |
| `application_train.csv` | `REGION_POPULATION_RELATIVE` | Normalized population of region where client lives (higher number means the client lives in more populated region) | `application_{train\|test}.csv` #19 | MATCHED | Special: normalized |
| `application_train.csv` | `DAYS_BIRTH` | Client's age in days at the time of application | `application_{train\|test}.csv` #20 | MATCHED | Special: time only relative to the application |
| `application_train.csv` | `DAYS_EMPLOYED` | How many days before the application the person started current employment | `application_{train\|test}.csv` #21 | MATCHED | Special: time only relative to the application |
| `application_train.csv` | `DAYS_REGISTRATION` | How many days before the application did client change his registration | `application_{train\|test}.csv` #22 | MATCHED | Special: time only relative to the application |
| `application_train.csv` | `DAYS_ID_PUBLISH` | How many days before the application did client change the identity document with which he applied for the loan | `application_{train\|test}.csv` #23 | MATCHED | Special: time only relative to the application |
| `application_train.csv` | `OWN_CAR_AGE` | Age of client's car | `application_{train\|test}.csv` #24 | MATCHED | — |
| `application_train.csv` | `FLAG_MOBIL` | Did client provide mobile phone (1=YES, 0=NO) | `application_{train\|test}.csv` #25 | MATCHED | — |
| `application_train.csv` | `FLAG_EMP_PHONE` | Did client provide work phone (1=YES, 0=NO) | `application_{train\|test}.csv` #26 | MATCHED | — |
| `application_train.csv` | `FLAG_WORK_PHONE` | Did client provide home phone (1=YES, 0=NO) | `application_{train\|test}.csv` #27 | MATCHED | — |
| `application_train.csv` | `FLAG_CONT_MOBILE` | Was mobile phone reachable (1=YES, 0=NO) | `application_{train\|test}.csv` #28 | MATCHED | — |
| `application_train.csv` | `FLAG_PHONE` | Did client provide home phone (1=YES, 0=NO) | `application_{train\|test}.csv` #29 | MATCHED | — |
| `application_train.csv` | `FLAG_EMAIL` | Did client provide email (1=YES, 0=NO) | `application_{train\|test}.csv` #30 | MATCHED | — |
| `application_train.csv` | `OCCUPATION_TYPE` | What kind of occupation does the client have | `application_{train\|test}.csv` #31 | MATCHED | — |
| `application_train.csv` | `CNT_FAM_MEMBERS` | How many family members does client have | `application_{train\|test}.csv` #32 | MATCHED | — |
| `application_train.csv` | `REGION_RATING_CLIENT` | Our rating of the region where client lives (1,2,3) | `application_{train\|test}.csv` #33 | MATCHED | — |
| `application_train.csv` | `REGION_RATING_CLIENT_W_CITY` | Our rating of the region where client lives with taking city into account (1,2,3) | `application_{train\|test}.csv` #34 | MATCHED | — |
| `application_train.csv` | `WEEKDAY_APPR_PROCESS_START` | On which day of the week did the client apply for the loan | `application_{train\|test}.csv` #35 | MATCHED | — |
| `application_train.csv` | `HOUR_APPR_PROCESS_START` | Approximately at what hour did the client apply for the loan | `application_{train\|test}.csv` #36 | MATCHED | Special: rounded |
| `application_train.csv` | `REG_REGION_NOT_LIVE_REGION` | Flag if client's permanent address does not match contact address (1=different, 0=same, at region level) | `application_{train\|test}.csv` #37 | MATCHED | — |
| `application_train.csv` | `REG_REGION_NOT_WORK_REGION` | Flag if client's permanent address does not match work address (1=different, 0=same, at region level) | `application_{train\|test}.csv` #38 | MATCHED | — |
| `application_train.csv` | `LIVE_REGION_NOT_WORK_REGION` | Flag if client's contact address does not match work address (1=different, 0=same, at region level) | `application_{train\|test}.csv` #39 | MATCHED | — |
| `application_train.csv` | `REG_CITY_NOT_LIVE_CITY` | Flag if client's permanent address does not match contact address (1=different, 0=same, at city level) | `application_{train\|test}.csv` #40 | MATCHED | — |
| `application_train.csv` | `REG_CITY_NOT_WORK_CITY` | Flag if client's permanent address does not match work address (1=different, 0=same, at city level) | `application_{train\|test}.csv` #41 | MATCHED | — |
| `application_train.csv` | `LIVE_CITY_NOT_WORK_CITY` | Flag if client's contact address does not match work address (1=different, 0=same, at city level) | `application_{train\|test}.csv` #42 | MATCHED | — |
| `application_train.csv` | `ORGANIZATION_TYPE` | Type of organization where client works | `application_{train\|test}.csv` #43 | MATCHED | — |
| `application_train.csv` | `EXT_SOURCE_1` | Normalized score from external data source | `application_{train\|test}.csv` #44 | MATCHED | Special: normalized |
| `application_train.csv` | `EXT_SOURCE_2` | Normalized score from external data source | `application_{train\|test}.csv` #45 | MATCHED | Special: normalized |
| `application_train.csv` | `EXT_SOURCE_3` | Normalized score from external data source | `application_{train\|test}.csv` #46 | MATCHED | Special: normalized |
| `application_train.csv` | `APARTMENTS_AVG` | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor | `application_{train\|test}.csv` #47 | MATCHED | Special: normalized |
| `application_train.csv` | `BASEMENTAREA_AVG` | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor | `application_{train\|test}.csv` #48 | MATCHED | Special: normalized |
| `application_train.csv` | `YEARS_BEGINEXPLUATATION_AVG` | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor | `application_{train\|test}.csv` #49 | MATCHED | Special: normalized |
| `application_train.csv` | `YEARS_BUILD_AVG` | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor | `application_{train\|test}.csv` #50 | MATCHED | Special: normalized |
| `application_train.csv` | `COMMONAREA_AVG` | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor | `application_{train\|test}.csv` #51 | MATCHED | Special: normalized |
| `application_train.csv` | `ELEVATORS_AVG` | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor | `application_{train\|test}.csv` #52 | MATCHED | Special: normalized |
| `application_train.csv` | `ENTRANCES_AVG` | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor | `application_{train\|test}.csv` #53 | MATCHED | Special: normalized |
| `application_train.csv` | `FLOORSMAX_AVG` | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor | `application_{train\|test}.csv` #54 | MATCHED | Special: normalized |
| `application_train.csv` | `FLOORSMIN_AVG` | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor | `application_{train\|test}.csv` #55 | MATCHED | Special: normalized |
| `application_train.csv` | `LANDAREA_AVG` | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor | `application_{train\|test}.csv` #56 | MATCHED | Special: normalized |
| `application_train.csv` | `LIVINGAPARTMENTS_AVG` | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor | `application_{train\|test}.csv` #57 | MATCHED | Special: normalized |
| `application_train.csv` | `LIVINGAREA_AVG` | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor | `application_{train\|test}.csv` #58 | MATCHED | Special: normalized |
| `application_train.csv` | `NONLIVINGAPARTMENTS_AVG` | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor | `application_{train\|test}.csv` #59 | MATCHED | Special: normalized |
| `application_train.csv` | `NONLIVINGAREA_AVG` | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor | `application_{train\|test}.csv` #60 | MATCHED | Special: normalized |
| `application_train.csv` | `APARTMENTS_MODE` | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor | `application_{train\|test}.csv` #61 | MATCHED | Special: normalized |
| `application_train.csv` | `BASEMENTAREA_MODE` | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor | `application_{train\|test}.csv` #62 | MATCHED | Special: normalized |
| `application_train.csv` | `YEARS_BEGINEXPLUATATION_MODE` | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor | `application_{train\|test}.csv` #63 | MATCHED | Special: normalized |
| `application_train.csv` | `YEARS_BUILD_MODE` | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor | `application_{train\|test}.csv` #64 | MATCHED | Special: normalized |
| `application_train.csv` | `COMMONAREA_MODE` | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor | `application_{train\|test}.csv` #65 | MATCHED | Special: normalized |
| `application_train.csv` | `ELEVATORS_MODE` | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor | `application_{train\|test}.csv` #66 | MATCHED | Special: normalized |
| `application_train.csv` | `ENTRANCES_MODE` | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor | `application_{train\|test}.csv` #67 | MATCHED | Special: normalized |
| `application_train.csv` | `FLOORSMAX_MODE` | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor | `application_{train\|test}.csv` #68 | MATCHED | Special: normalized |
| `application_train.csv` | `FLOORSMIN_MODE` | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor | `application_{train\|test}.csv` #69 | MATCHED | Special: normalized |
| `application_train.csv` | `LANDAREA_MODE` | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor | `application_{train\|test}.csv` #70 | MATCHED | Special: normalized |
| `application_train.csv` | `LIVINGAPARTMENTS_MODE` | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor | `application_{train\|test}.csv` #71 | MATCHED | Special: normalized |
| `application_train.csv` | `LIVINGAREA_MODE` | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor | `application_{train\|test}.csv` #72 | MATCHED | Special: normalized |
| `application_train.csv` | `NONLIVINGAPARTMENTS_MODE` | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor | `application_{train\|test}.csv` #73 | MATCHED | Special: normalized |
| `application_train.csv` | `NONLIVINGAREA_MODE` | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor | `application_{train\|test}.csv` #74 | MATCHED | Special: normalized |
| `application_train.csv` | `APARTMENTS_MEDI` | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor | `application_{train\|test}.csv` #75 | MATCHED | Special: normalized |
| `application_train.csv` | `BASEMENTAREA_MEDI` | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor | `application_{train\|test}.csv` #76 | MATCHED | Special: normalized |
| `application_train.csv` | `YEARS_BEGINEXPLUATATION_MEDI` | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor | `application_{train\|test}.csv` #77 | MATCHED | Special: normalized |
| `application_train.csv` | `YEARS_BUILD_MEDI` | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor | `application_{train\|test}.csv` #78 | MATCHED | Special: normalized |
| `application_train.csv` | `COMMONAREA_MEDI` | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor | `application_{train\|test}.csv` #79 | MATCHED | Special: normalized |
| `application_train.csv` | `ELEVATORS_MEDI` | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor | `application_{train\|test}.csv` #80 | MATCHED | Special: normalized |
| `application_train.csv` | `ENTRANCES_MEDI` | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor | `application_{train\|test}.csv` #81 | MATCHED | Special: normalized |
| `application_train.csv` | `FLOORSMAX_MEDI` | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor | `application_{train\|test}.csv` #82 | MATCHED | Special: normalized |
| `application_train.csv` | `FLOORSMIN_MEDI` | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor | `application_{train\|test}.csv` #83 | MATCHED | Special: normalized |
| `application_train.csv` | `LANDAREA_MEDI` | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor | `application_{train\|test}.csv` #84 | MATCHED | Special: normalized |
| `application_train.csv` | `LIVINGAPARTMENTS_MEDI` | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor | `application_{train\|test}.csv` #85 | MATCHED | Special: normalized |
| `application_train.csv` | `LIVINGAREA_MEDI` | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor | `application_{train\|test}.csv` #86 | MATCHED | Special: normalized |
| `application_train.csv` | `NONLIVINGAPARTMENTS_MEDI` | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor | `application_{train\|test}.csv` #87 | MATCHED | Special: normalized |
| `application_train.csv` | `NONLIVINGAREA_MEDI` | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor | `application_{train\|test}.csv` #88 | MATCHED | Special: normalized |
| `application_train.csv` | `FONDKAPREMONT_MODE` | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor | `application_{train\|test}.csv` #89 | MATCHED | Special: normalized |
| `application_train.csv` | `HOUSETYPE_MODE` | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor | `application_{train\|test}.csv` #90 | MATCHED | Special: normalized |
| `application_train.csv` | `TOTALAREA_MODE` | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor | `application_{train\|test}.csv` #91 | MATCHED | Special: normalized |
| `application_train.csv` | `WALLSMATERIAL_MODE` | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor | `application_{train\|test}.csv` #92 | MATCHED | Special: normalized |
| `application_train.csv` | `EMERGENCYSTATE_MODE` | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor | `application_{train\|test}.csv` #93 | MATCHED | Special: normalized |
| `application_train.csv` | `OBS_30_CNT_SOCIAL_CIRCLE` | How many observation of client's social surroundings with observable 30 DPD (days past due) default | `application_{train\|test}.csv` #94 | MATCHED | — |
| `application_train.csv` | `DEF_30_CNT_SOCIAL_CIRCLE` | How many observation of client's social surroundings defaulted on 30 DPD (days past due) | `application_{train\|test}.csv` #95 | MATCHED | — |
| `application_train.csv` | `OBS_60_CNT_SOCIAL_CIRCLE` | How many observation of client's social surroundings with observable 60 DPD (days past due) default | `application_{train\|test}.csv` #96 | MATCHED | — |
| `application_train.csv` | `DEF_60_CNT_SOCIAL_CIRCLE` | How many observation of client's social surroundings defaulted on 60 (days past due) DPD | `application_{train\|test}.csv` #97 | MATCHED | — |
| `application_train.csv` | `DAYS_LAST_PHONE_CHANGE` | How many days before application did client change phone | `application_{train\|test}.csv` #98 | MATCHED | — |
| `application_train.csv` | `FLAG_DOCUMENT_2` | Did client provide document 2 | `application_{train\|test}.csv` #99 | MATCHED | — |
| `application_train.csv` | `FLAG_DOCUMENT_3` | Did client provide document 3 | `application_{train\|test}.csv` #100 | MATCHED | — |
| `application_train.csv` | `FLAG_DOCUMENT_4` | Did client provide document 4 | `application_{train\|test}.csv` #101 | MATCHED | — |
| `application_train.csv` | `FLAG_DOCUMENT_5` | Did client provide document 5 | `application_{train\|test}.csv` #102 | MATCHED | — |
| `application_train.csv` | `FLAG_DOCUMENT_6` | Did client provide document 6 | `application_{train\|test}.csv` #103 | MATCHED | — |
| `application_train.csv` | `FLAG_DOCUMENT_7` | Did client provide document 7 | `application_{train\|test}.csv` #104 | MATCHED | — |
| `application_train.csv` | `FLAG_DOCUMENT_8` | Did client provide document 8 | `application_{train\|test}.csv` #105 | MATCHED | — |
| `application_train.csv` | `FLAG_DOCUMENT_9` | Did client provide document 9 | `application_{train\|test}.csv` #106 | MATCHED | — |
| `application_train.csv` | `FLAG_DOCUMENT_10` | Did client provide document 10 | `application_{train\|test}.csv` #107 | MATCHED | — |
| `application_train.csv` | `FLAG_DOCUMENT_11` | Did client provide document 11 | `application_{train\|test}.csv` #108 | MATCHED | — |
| `application_train.csv` | `FLAG_DOCUMENT_12` | Did client provide document 12 | `application_{train\|test}.csv` #109 | MATCHED | — |
| `application_train.csv` | `FLAG_DOCUMENT_13` | Did client provide document 13 | `application_{train\|test}.csv` #110 | MATCHED | — |
| `application_train.csv` | `FLAG_DOCUMENT_14` | Did client provide document 14 | `application_{train\|test}.csv` #111 | MATCHED | — |
| `application_train.csv` | `FLAG_DOCUMENT_15` | Did client provide document 15 | `application_{train\|test}.csv` #112 | MATCHED | — |
| `application_train.csv` | `FLAG_DOCUMENT_16` | Did client provide document 16 | `application_{train\|test}.csv` #113 | MATCHED | — |
| `application_train.csv` | `FLAG_DOCUMENT_17` | Did client provide document 17 | `application_{train\|test}.csv` #114 | MATCHED | — |
| `application_train.csv` | `FLAG_DOCUMENT_18` | Did client provide document 18 | `application_{train\|test}.csv` #115 | MATCHED | — |
| `application_train.csv` | `FLAG_DOCUMENT_19` | Did client provide document 19 | `application_{train\|test}.csv` #116 | MATCHED | — |
| `application_train.csv` | `FLAG_DOCUMENT_20` | Did client provide document 20 | `application_{train\|test}.csv` #117 | MATCHED | — |
| `application_train.csv` | `FLAG_DOCUMENT_21` | Did client provide document 21 | `application_{train\|test}.csv` #118 | MATCHED | — |
| `application_train.csv` | `AMT_REQ_CREDIT_BUREAU_HOUR` | Number of enquiries to Credit Bureau about the client one hour before application | `application_{train\|test}.csv` #119 | MATCHED | — |
| `application_train.csv` | `AMT_REQ_CREDIT_BUREAU_DAY` | Number of enquiries to Credit Bureau about the client one day before application (excluding one hour before application) | `application_{train\|test}.csv` #120 | MATCHED | — |
| `application_train.csv` | `AMT_REQ_CREDIT_BUREAU_WEEK` | Number of enquiries to Credit Bureau about the client one week before application (excluding one day before application) | `application_{train\|test}.csv` #121 | MATCHED | — |
| `application_train.csv` | `AMT_REQ_CREDIT_BUREAU_MON` | Number of enquiries to Credit Bureau about the client one month before application (excluding one week before application) | `application_{train\|test}.csv` #122 | MATCHED | — |
| `application_train.csv` | `AMT_REQ_CREDIT_BUREAU_QRT` | Number of enquiries to Credit Bureau about the client 3 month before application (excluding one month before application) | `application_{train\|test}.csv` #123 | MATCHED | — |
| `application_train.csv` | `AMT_REQ_CREDIT_BUREAU_YEAR` | Number of enquiries to Credit Bureau about the client one day year (excluding last 3 months before application) | `application_{train\|test}.csv` #124 | MATCHED | — |

### 7.2. `bureau.csv`

17 bản ghi mô tả · 17 cột trong schema thô

| Table | Column | Official Description | Dictionary Source | Raw Schema Status | Notes |
|---|---|---|---|---|---|
| `bureau.csv` | `SK_ID_CURR` | ID of loan in our sample - one loan in our sample can have 0,1,2 or more related previous credits in credit bureau | `bureau.csv` #125 | MATCHED | Special: hashed |
| `bureau.csv` | `SK_ID_BUREAU` | Recoded ID of previous Credit Bureau credit related to our loan (unique coding for each loan application) | `bureau.csv` #126 | MATCHED | Special: hashed; Tên nguồn `'SK_BUREAU_ID'` chuẩn hoá theo mục 5 |
| `bureau.csv` | `CREDIT_ACTIVE` | Status of the Credit Bureau (CB) reported credits | `bureau.csv` #127 | MATCHED | — |
| `bureau.csv` | `CREDIT_CURRENCY` | Recoded currency of the Credit Bureau credit | `bureau.csv` #128 | MATCHED | Special: recoded |
| `bureau.csv` | `DAYS_CREDIT` | How many days before current application did client apply for Credit Bureau credit | `bureau.csv` #129 | MATCHED | Special: time only relative to the application |
| `bureau.csv` | `CREDIT_DAY_OVERDUE` | Number of days past due on CB credit at the time of application for related loan in our sample | `bureau.csv` #130 | MATCHED | — |
| `bureau.csv` | `DAYS_CREDIT_ENDDATE` | Remaining duration of CB credit (in days) at the time of application in Home Credit | `bureau.csv` #131 | MATCHED | Special: time only relative to the application |
| `bureau.csv` | `DAYS_ENDDATE_FACT` | Days since CB credit ended at the time of application in Home Credit (only for closed credit) | `bureau.csv` #132 | MATCHED | Special: time only relative to the application |
| `bureau.csv` | `AMT_CREDIT_MAX_OVERDUE` | Maximal amount overdue on the Credit Bureau credit so far (at application date of loan in our sample) | `bureau.csv` #133 | MATCHED | — |
| `bureau.csv` | `CNT_CREDIT_PROLONG` | How many times was the Credit Bureau credit prolonged | `bureau.csv` #134 | MATCHED | — |
| `bureau.csv` | `AMT_CREDIT_SUM` | Current credit amount for the Credit Bureau credit | `bureau.csv` #135 | MATCHED | — |
| `bureau.csv` | `AMT_CREDIT_SUM_DEBT` | Current debt on Credit Bureau credit | `bureau.csv` #136 | MATCHED | — |
| `bureau.csv` | `AMT_CREDIT_SUM_LIMIT` | Current credit limit of credit card reported in Credit Bureau | `bureau.csv` #137 | MATCHED | — |
| `bureau.csv` | `AMT_CREDIT_SUM_OVERDUE` | Current amount overdue on Credit Bureau credit | `bureau.csv` #138 | MATCHED | — |
| `bureau.csv` | `CREDIT_TYPE` | Type of Credit Bureau credit (Car, cash,...) | `bureau.csv` #139 | MATCHED | — |
| `bureau.csv` | `DAYS_CREDIT_UPDATE` | How many days before loan application did last information about the Credit Bureau credit come | `bureau.csv` #140 | MATCHED | Special: time only relative to the application |
| `bureau.csv` | `AMT_ANNUITY` | Annuity of the Credit Bureau credit | `bureau.csv` #141 | MATCHED | — |

### 7.3. `bureau_balance.csv`

3 bản ghi mô tả · 3 cột trong schema thô

| Table | Column | Official Description | Dictionary Source | Raw Schema Status | Notes |
|---|---|---|---|---|---|
| `bureau_balance.csv` | `SK_ID_BUREAU` | Recoded ID of Credit Bureau credit (unique coding for each application) - use this to join to CREDIT_BUREAU table | `bureau_balance.csv` #142 | MATCHED | Special: hashed; Tên nguồn `'SK_BUREAU_ID'` chuẩn hoá theo mục 5 |
| `bureau_balance.csv` | `MONTHS_BALANCE` | Month of balance relative to application date (-1 means the freshest balance date) | `bureau_balance.csv` #143 | MATCHED | Special: time only relative to the application |
| `bureau_balance.csv` | `STATUS` | Status of Credit Bureau loan during the month (active, closed, DPD0-30, [C means closed, X means status unknown, 0 means no DPD, 1 means maximal did during month between 1-30, 2 means DPD 31-60, 5 means DPD 120+ or sold or written off ] ) | `bureau_balance.csv` #144 | MATCHED | Mô tả nguồn chứa **U+0085** — bản hiển thị đã chuẩn hoá, xem mục 8.1 |

### 7.4. `previous_application.csv`

38 bản ghi mô tả · 37 cột trong schema thô

| Table | Column | Official Description | Dictionary Source | Raw Schema Status | Notes |
|---|---|---|---|---|---|
| `previous_application.csv` | `SK_ID_PREV` | ID of previous credit in Home credit related to loan in our sample. (One loan in our sample can have 0,1,2 or more previous loan applications in Home Credit, previous application could, but not necessarily have to lead to credit) | `previous_application.csv` #176 | MATCHED | Special: hashed; Tên nguồn `'SK_ID_PREV '` chuẩn hoá theo mục 5 |
| `previous_application.csv` | `SK_ID_CURR` | ID of loan in our sample | `previous_application.csv` #177 | MATCHED | Special: hashed |
| `previous_application.csv` | `NAME_CONTRACT_TYPE` | Contract product type (Cash loan, consumer loan [POS] ,...) of the previous application | `previous_application.csv` #178 | MATCHED | — |
| `previous_application.csv` | `AMT_ANNUITY` | Annuity of previous application | `previous_application.csv` #179 | MATCHED | — |
| `previous_application.csv` | `AMT_APPLICATION` | For how much credit did client ask on the previous application | `previous_application.csv` #180 | MATCHED | — |
| `previous_application.csv` | `AMT_CREDIT` | Final credit amount on the previous application. This differs from AMT_APPLICATION in a way that the AMT_APPLICATION is the amount for which the client initially applied for, but during our approval process he could have received different amount - AMT_CREDIT | `previous_application.csv` #181 | MATCHED | — |
| `previous_application.csv` | `AMT_DOWN_PAYMENT` | Down payment on the previous application | `previous_application.csv` #182 | MATCHED | — |
| `previous_application.csv` | `AMT_GOODS_PRICE` | Goods price of good that client asked for (if applicable) on the previous application | `previous_application.csv` #183 | MATCHED | — |
| `previous_application.csv` | `WEEKDAY_APPR_PROCESS_START` | On which day of the week did the client apply for previous application | `previous_application.csv` #184 | MATCHED | — |
| `previous_application.csv` | `HOUR_APPR_PROCESS_START` | Approximately at what day hour did the client apply for the previous application | `previous_application.csv` #185 | MATCHED | Special: rounded |
| `previous_application.csv` | `FLAG_LAST_APPL_PER_CONTRACT` | Flag if it was last application for the previous contract. Sometimes by mistake of client or our clerk there could be more applications for one single contract | `previous_application.csv` #186 | MATCHED | — |
| `previous_application.csv` | `NFLAG_LAST_APPL_IN_DAY` | Flag if the application was the last application per day of the client. Sometimes clients apply for more applications a day. Rarely it could also be error in our system that one application is in the database twice | `previous_application.csv` #187 | MATCHED | — |
| `previous_application.csv` | `NFLAG_MICRO_CASH` | Flag Micro finance loan | `previous_application.csv` #188 | DICTIONARY_ONLY | Xem mục 6 |
| `previous_application.csv` | `RATE_DOWN_PAYMENT` | Down payment rate normalized on previous credit | `previous_application.csv` #189 | MATCHED | Special: normalized |
| `previous_application.csv` | `RATE_INTEREST_PRIMARY` | Interest rate normalized on previous credit | `previous_application.csv` #190 | MATCHED | Special: normalized |
| `previous_application.csv` | `RATE_INTEREST_PRIVILEGED` | Interest rate normalized on previous credit | `previous_application.csv` #191 | MATCHED | Special: normalized |
| `previous_application.csv` | `NAME_CASH_LOAN_PURPOSE` | Purpose of the cash loan | `previous_application.csv` #192 | MATCHED | — |
| `previous_application.csv` | `NAME_CONTRACT_STATUS` | Contract status (approved, cancelled, ...) of previous application | `previous_application.csv` #193 | MATCHED | — |
| `previous_application.csv` | `DAYS_DECISION` | Relative to current application when was the decision about previous application made | `previous_application.csv` #194 | MATCHED | Special: time only relative to the application |
| `previous_application.csv` | `NAME_PAYMENT_TYPE` | Payment method that client chose to pay for the previous application | `previous_application.csv` #195 | MATCHED | — |
| `previous_application.csv` | `CODE_REJECT_REASON` | Why was the previous application rejected | `previous_application.csv` #196 | MATCHED | — |
| `previous_application.csv` | `NAME_TYPE_SUITE` | Who accompanied client when applying for the previous application | `previous_application.csv` #197 | MATCHED | — |
| `previous_application.csv` | `NAME_CLIENT_TYPE` | Was the client old or new client when applying for the previous application | `previous_application.csv` #198 | MATCHED | — |
| `previous_application.csv` | `NAME_GOODS_CATEGORY` | What kind of goods did the client apply for in the previous application | `previous_application.csv` #199 | MATCHED | — |
| `previous_application.csv` | `NAME_PORTFOLIO` | Was the previous application for CASH, POS, CAR, | `previous_application.csv` #200 | MATCHED | Mô tả nguồn chứa **U+0085** — bản hiển thị đã chuẩn hoá, xem mục 8.1 |
| `previous_application.csv` | `NAME_PRODUCT_TYPE` | Was the previous application x-sell o walk-in | `previous_application.csv` #201 | MATCHED | — |
| `previous_application.csv` | `CHANNEL_TYPE` | Through which channel we acquired the client on the previous application | `previous_application.csv` #202 | MATCHED | — |
| `previous_application.csv` | `SELLERPLACE_AREA` | Selling area of seller place of the previous application | `previous_application.csv` #203 | MATCHED | — |
| `previous_application.csv` | `NAME_SELLER_INDUSTRY` | The industry of the seller | `previous_application.csv` #204 | MATCHED | — |
| `previous_application.csv` | `CNT_PAYMENT` | Term of previous credit at application of the previous application | `previous_application.csv` #205 | MATCHED | — |
| `previous_application.csv` | `NAME_YIELD_GROUP` | Grouped interest rate into small medium and high of the previous application | `previous_application.csv` #206 | MATCHED | Special: grouped |
| `previous_application.csv` | `PRODUCT_COMBINATION` | Detailed product combination of the previous application | `previous_application.csv` #207 | MATCHED | — |
| `previous_application.csv` | `DAYS_FIRST_DRAWING` | Relative to application date of current application when was the first disbursement of the previous application | `previous_application.csv` #208 | MATCHED | Special: time only relative to the application |
| `previous_application.csv` | `DAYS_FIRST_DUE` | Relative to application date of current application when was the first due supposed to be of the previous application | `previous_application.csv` #209 | MATCHED | Special: time only relative to the application |
| `previous_application.csv` | `DAYS_LAST_DUE_1ST_VERSION` | Relative to application date of current application when was the first due of the previous application | `previous_application.csv` #210 | MATCHED | Special: time only relative to the application |
| `previous_application.csv` | `DAYS_LAST_DUE` | Relative to application date of current application when was the last due date of the previous application | `previous_application.csv` #211 | MATCHED | Special: time only relative to the application |
| `previous_application.csv` | `DAYS_TERMINATION` | Relative to application date of current application when was the expected termination of the previous application | `previous_application.csv` #212 | MATCHED | Special: time only relative to the application |
| `previous_application.csv` | `NFLAG_INSURED_ON_APPROVAL` | Did the client requested insurance during the previous application | `previous_application.csv` #213 | MATCHED | — |

### 7.5. `installments_payments.csv`

8 bản ghi mô tả · 8 cột trong schema thô

| Table | Column | Official Description | Dictionary Source | Raw Schema Status | Notes |
|---|---|---|---|---|---|
| `installments_payments.csv` | `SK_ID_PREV` | ID of previous credit in Home credit related to loan in our sample. (One loan in our sample can have 0,1,2 or more previous loans in Home Credit) | `installments_payments.csv` #214 | MATCHED | Special: hashed; Tên nguồn `'SK_ID_PREV '` chuẩn hoá theo mục 5 |
| `installments_payments.csv` | `SK_ID_CURR` | ID of loan in our sample | `installments_payments.csv` #215 | MATCHED | Special: hashed |
| `installments_payments.csv` | `NUM_INSTALMENT_VERSION` | Version of installment calendar (0 is for credit card) of previous credit. Change of installment version from month to month signifies that some parameter of payment calendar has changed | `installments_payments.csv` #216 | MATCHED | — |
| `installments_payments.csv` | `NUM_INSTALMENT_NUMBER` | On which installment we observe payment | `installments_payments.csv` #217 | MATCHED | — |
| `installments_payments.csv` | `DAYS_INSTALMENT` | When the installment of previous credit was supposed to be paid (relative to application date of current loan) | `installments_payments.csv` #218 | MATCHED | Special: time only relative to the application |
| `installments_payments.csv` | `DAYS_ENTRY_PAYMENT` | When was the installments of previous credit paid actually (relative to application date of current loan) | `installments_payments.csv` #219 | MATCHED | Special: time only relative to the application |
| `installments_payments.csv` | `AMT_INSTALMENT` | What was the prescribed installment amount of previous credit on this installment | `installments_payments.csv` #220 | MATCHED | — |
| `installments_payments.csv` | `AMT_PAYMENT` | What the client actually paid on previous credit on this installment | `installments_payments.csv` #221 | MATCHED | — |

### 7.6. `POS_CASH_balance.csv`

8 bản ghi mô tả · 8 cột trong schema thô

| Table | Column | Official Description | Dictionary Source | Raw Schema Status | Notes |
|---|---|---|---|---|---|
| `POS_CASH_balance.csv` | `SK_ID_PREV` | ID of previous credit in Home Credit related to loan in our sample. (One loan in our sample can have 0,1,2 or more previous loans in Home Credit) | `POS_CASH_balance.csv` #145 | MATCHED | Tên nguồn `'SK_ID_PREV '` chuẩn hoá theo mục 5 |
| `POS_CASH_balance.csv` | `SK_ID_CURR` | ID of loan in our sample | `POS_CASH_balance.csv` #146 | MATCHED | — |
| `POS_CASH_balance.csv` | `MONTHS_BALANCE` | Month of balance relative to application date (-1 means the information to the freshest monthly snapshot, 0 means the information at application - often it will be the same as -1 as many banks are not updating the information to Credit Bureau regularly ) | `POS_CASH_balance.csv` #147 | MATCHED | Special: time only relative to the application |
| `POS_CASH_balance.csv` | `CNT_INSTALMENT` | Term of previous credit (can change over time) | `POS_CASH_balance.csv` #148 | MATCHED | — |
| `POS_CASH_balance.csv` | `CNT_INSTALMENT_FUTURE` | Installments left to pay on the previous credit | `POS_CASH_balance.csv` #149 | MATCHED | — |
| `POS_CASH_balance.csv` | `NAME_CONTRACT_STATUS` | Contract status during the month | `POS_CASH_balance.csv` #150 | MATCHED | — |
| `POS_CASH_balance.csv` | `SK_DPD` | DPD (days past due) during the month of previous credit | `POS_CASH_balance.csv` #151 | MATCHED | — |
| `POS_CASH_balance.csv` | `SK_DPD_DEF` | DPD during the month with tolerance (debts with low loan amounts are ignored) of the previous credit | `POS_CASH_balance.csv` #152 | MATCHED | — |

### 7.7. `credit_card_balance.csv`

23 bản ghi mô tả · 23 cột trong schema thô

| Table | Column | Official Description | Dictionary Source | Raw Schema Status | Notes |
|---|---|---|---|---|---|
| `credit_card_balance.csv` | `SK_ID_PREV` | ID of previous credit in Home credit related to loan in our sample. (One loan in our sample can have 0,1,2 or more previous loans in Home Credit) | `credit_card_balance.csv` #153 | MATCHED | Special: hashed; Tên nguồn `'SK_ID_PREV '` chuẩn hoá theo mục 5 |
| `credit_card_balance.csv` | `SK_ID_CURR` | ID of loan in our sample | `credit_card_balance.csv` #154 | MATCHED | Special: hashed |
| `credit_card_balance.csv` | `MONTHS_BALANCE` | Month of balance relative to application date (-1 means the freshest balance date) | `credit_card_balance.csv` #155 | MATCHED | Special: time only relative to the application |
| `credit_card_balance.csv` | `AMT_BALANCE` | Balance during the month of previous credit | `credit_card_balance.csv` #156 | MATCHED | — |
| `credit_card_balance.csv` | `AMT_CREDIT_LIMIT_ACTUAL` | Credit card limit during the month of the previous credit | `credit_card_balance.csv` #157 | MATCHED | — |
| `credit_card_balance.csv` | `AMT_DRAWINGS_ATM_CURRENT` | Amount drawing at ATM during the month of the previous credit | `credit_card_balance.csv` #158 | MATCHED | — |
| `credit_card_balance.csv` | `AMT_DRAWINGS_CURRENT` | Amount drawing during the month of the previous credit | `credit_card_balance.csv` #159 | MATCHED | — |
| `credit_card_balance.csv` | `AMT_DRAWINGS_OTHER_CURRENT` | Amount of other drawings during the month of the previous credit | `credit_card_balance.csv` #160 | MATCHED | — |
| `credit_card_balance.csv` | `AMT_DRAWINGS_POS_CURRENT` | Amount drawing or buying goods during the month of the previous credit | `credit_card_balance.csv` #161 | MATCHED | — |
| `credit_card_balance.csv` | `AMT_INST_MIN_REGULARITY` | Minimal installment for this month of the previous credit | `credit_card_balance.csv` #162 | MATCHED | — |
| `credit_card_balance.csv` | `AMT_PAYMENT_CURRENT` | How much did the client pay during the month on the previous credit | `credit_card_balance.csv` #163 | MATCHED | — |
| `credit_card_balance.csv` | `AMT_PAYMENT_TOTAL_CURRENT` | How much did the client pay during the month in total on the previous credit | `credit_card_balance.csv` #164 | MATCHED | — |
| `credit_card_balance.csv` | `AMT_RECEIVABLE_PRINCIPAL` | Amount receivable for principal on the previous credit | `credit_card_balance.csv` #165 | MATCHED | — |
| `credit_card_balance.csv` | `AMT_RECIVABLE` | Amount receivable on the previous credit | `credit_card_balance.csv` #166 | MATCHED | — |
| `credit_card_balance.csv` | `AMT_TOTAL_RECEIVABLE` | Total amount receivable on the previous credit | `credit_card_balance.csv` #167 | MATCHED | — |
| `credit_card_balance.csv` | `CNT_DRAWINGS_ATM_CURRENT` | Number of drawings at ATM during this month on the previous credit | `credit_card_balance.csv` #168 | MATCHED | — |
| `credit_card_balance.csv` | `CNT_DRAWINGS_CURRENT` | Number of drawings during this month on the previous credit | `credit_card_balance.csv` #169 | MATCHED | — |
| `credit_card_balance.csv` | `CNT_DRAWINGS_OTHER_CURRENT` | Number of other drawings during this month on the previous credit | `credit_card_balance.csv` #170 | MATCHED | — |
| `credit_card_balance.csv` | `CNT_DRAWINGS_POS_CURRENT` | Number of drawings for goods during this month on the previous credit | `credit_card_balance.csv` #171 | MATCHED | — |
| `credit_card_balance.csv` | `CNT_INSTALMENT_MATURE_CUM` | Number of paid installments on the previous credit | `credit_card_balance.csv` #172 | MATCHED | — |
| `credit_card_balance.csv` | `NAME_CONTRACT_STATUS` | Contract status (active signed,...) on the previous credit | `credit_card_balance.csv` #173 | MATCHED | — |
| `credit_card_balance.csv` | `SK_DPD` | DPD (Days past due) during the month on the previous credit | `credit_card_balance.csv` #174 | MATCHED | — |
| `credit_card_balance.csv` | `SK_DPD_DEF` | DPD (Days past due) during the month with tolerance (debts with low loan amounts are ignored) of the previous credit | `credit_card_balance.csv` #175 | MATCHED | — |

## 8. Known discrepancies

| Phân loại | Số lượng | Nội dung |
|---|---:|---|
| `NAME_NORMALIZATION` | 6 | 2 quy tắc chuẩn hoá tên, 6 bản ghi bị ảnh hưởng — mục 5 |
| `DICTIONARY_ONLY / PHANTOM` | 1 | `NFLAG_MICRO_CASH` có mô tả nhưng không có trong schema thô — mục 6 |
| `RAW_ONLY / UNDOCUMENTED` | 0 | Không có cột thô nào thiếu mô tả chính thức |
| `UNRESOLVED` | 0 | Không có điểm lệch nào chưa phân loại được |

Các điểm trên được gọi là **điểm lệch giữa tài liệu và schema thô**, không gọi là "lỗi" — bằng
chứng hiện có chỉ đủ để kết luận rằng hai nguồn không khớp nhau, chưa đủ để kết luận nguồn nào sai.

### 8.1. Ký tự điều khiển U+0085 trong trường mô tả

**Phân loại: `[QUAN SÁT]` · `RESOLVED IN RENDERING PIPELINE`**

#### Nguyên nhân gốc — đã xác định

| Bước | Bằng chứng |
|---|---|
| File nguồn chứa byte `0x85` | 4 lần, đếm trực tiếp trên byte thô |
| Mã hoá khai báo | `latin-1` — khai báo ở `src/loading.py`, **không thay đổi** |
| `latin-1` giải mã byte `0x85` | thành **U+0085** |
| U+0085 là gì | **NEL — NEXT LINE**, ký tự điều khiển, Unicode category `Cc` |
| Hệ quả | U+0085 là ký tự xuống dòng theo chuẩn Unicode: `("A" + U+0085 + "B").splitlines()` cho **2 dòng** |
| Ảnh hưởng | Chèn thẳng vào ô bảng Markdown sẽ cắt dòng giữa chừng và **làm vỡ cấu trúc bảng** |

**3 bản ghi mô tả** chứa ký tự này (byte xuất hiện 4 lần vì một bản ghi chứa hai lần).
Không bản ghi nào ở cột `Table`, `Row` hay `Special` chứa ký tự này.

#### Biểu diễn nguồn so với biểu diễn hiển thị

Bảng ở mục 7 hiển thị bản **đã chuẩn hoá để render**. Bảng dưới đây giữ **biểu diễn nguồn**,
trong đó vị trí của ký tự điều khiển được viết tường minh là `U+0085`:

**`application_{train\|test}.csv` → `NAME_INCOME_TYPE`**

| Biểu diễn | Nội dung |
|---|---|
| Nguồn chính thức | Clients income type (businessman, working, maternity leave, ⟨U+0085⟩ ) |
| Hiển thị ở mục 7 | Clients income type (businessman, working, maternity leave, ) |

**`bureau_balance.csv` → `STATUS`**

| Biểu diễn | Nội dung |
|---|---|
| Nguồn chính thức | Status of Credit Bureau loan during the month (active, closed, DPD0-30, ⟨U+0085⟩ [C means closed, X means status unknown, 0 means no DPD, 1 means maximal did during month between 1-30, 2 means DPD 31-60, ⟨U+0085⟩ 5 means DPD 120+ or sold or written off ] ) |
| Hiển thị ở mục 7 | Status of Credit Bureau loan during the month (active, closed, DPD0-30, [C means closed, X means status unknown, 0 means no DPD, 1 means maximal did during month between 1-30, 2 means DPD 31-60, 5 means DPD 120+ or sold or written off ] ) |

**`previous_application.csv` → `NAME_PORTFOLIO`**

| Biểu diễn | Nội dung |
|---|---|
| Nguồn chính thức | Was the previous application for CASH, POS, CAR, ⟨U+0085⟩ |
| Hiển thị ở mục 7 | Was the previous application for CASH, POS, CAR, |

#### Chuẩn hoá khi hiển thị

| Mục | Nội dung |
|---|---|
| Việc đã làm | Bộ sinh thay mọi ký tự xuống dòng Unicode, gồm U+0085, bằng **một dấu cách** trước khi ghi vào ô bảng Markdown |
| Phạm vi | **Chỉ ở tầng hiển thị.** Đây là chuẩn hoá để bảo toàn cấu trúc Markdown |
| Nội dung chữ | **Không bị mất, không bị cắt.** Mọi ký tự khác giữ nguyên |
| File thô | **Không thay đổi.** Kiểm chứng bằng SHA-256 trước và sau khi sinh tài liệu |
| Khai báo mã hoá | **Không thay đổi.** `src/loading.py` vẫn khai báo `latin-1` |

> **Dấu cách trong bảng mục 7 KHÔNG phải nguyên văn nguồn.** Nguyên văn nguồn tại vị trí đó là
> ký tự điều khiển U+0085. Bảng *Biểu diễn nguồn so với biểu diễn hiển thị* ở trên giữ bản gốc.

#### Bằng chứng bổ trợ — không thay thế nguồn chính thức

**[QUAN SÁT]** Cùng byte `0x85` được bảng mã `cp1252` giải mã thành dấu ba chấm `…`. Ngữ cảnh của
cả ba bản ghi đều là chỗ liệt kê bị bỏ lửng, phù hợp với cách đọc đó.

Đây **chỉ là bằng chứng bổ trợ**, không thay thế nguồn chính thức và **không phải cơ sở để đổi
khai báo mã hoá**. Việc có nên xem lại mã hoá khai báo hay không là câu hỏi riêng, **vượt phạm vi
STEP 1.1**, và không được quyết ở đây.

## 9. Limitations / unresolved

Những gì STEP 1.1 **không** quyết định:

| Nội dung | Thuộc |
|---|---|
| **Ngữ nghĩa thời gian** — cột nào là cột thời gian, mốc quy chiếu, chiều đếm | **STEP 1.6** |
| Bằng chứng và kết luận về rò rỉ | **STEP 1.7** |
| Thống kê mô tả, missing, anomaly, phân bố | STEP 1.2–1.5 |
| Làm sạch, impute, encoding, tổng hợp, feature engineering | PHASE 2 |
| Ngưỡng cảnh báo rò rỉ | PHASE 2 — `[CHƯA CHỐT]` |

### Ranh giới ngữ nghĩa thời gian

Tài liệu này giữ **nguyên văn** mô tả chính thức của mọi cột, kể cả các cột có tiền tố `DAYS_`,
`MONTHS_BALANCE` hay `NUM_INSTALMENT_`. Nhưng:

- **Không** kết luận cột nào là "cột thời gian".
- **Không** đưa ra tổng số cột thời gian.
- **Không** dùng mẫu tên cột làm định nghĩa ngữ nghĩa thời gian.

Không nguồn nào trong repository định nghĩa "cột thời gian". Việc định nghĩa và kiểm kê thuộc
**STEP 1.6**, phải dựa trên mô tả chính thức và ngữ nghĩa nghiệp vụ. Trạng thái hiện tại:
**UNRESOLVED**.

### Không thực hiện trong STEP 1.1

Không làm sạch, không đổi tên cột thô, không loại cột, không impute, không encoding, không tổng
hợp, không feature engineering, không tạo dữ liệu đã xử lý, không tách Development/Holdout,
không mở Holdout, không huấn luyện, không tính hiệu năng, không SHAP, không loại bỏ rò rỉ.

Điểm lệch ở mục 5 và mục 6 **chỉ được ghi nhận**, không biến thành hành động làm sạch dữ liệu.
