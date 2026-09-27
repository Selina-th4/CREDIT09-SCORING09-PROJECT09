# Khảo sát `application_train` — STEP 1.2

**Ngày lập:** 2026-09-27
**PHASE 1 · STEP 1.2** — Target, Missingness, Distribution & Anomaly Inventory
**Hợp đồng thực thi:** [`hop-dong-thuc-thi-step-1-2.md`](../plans/260925-roadmap-phase-0-10/hop-dong-thuc-thi-step-1-2.md)

> ## Tài liệu này là QUAN SÁT MÔ TẢ — `NON-PARAMETER`
>
> **Không một con số nào trong đây là tham số tiền xử lý.** Mọi thống kê được tính trên
> **toàn bộ** `application_train`, tức đã bao gồm phần dữ liệu sẽ trở thành **Holdout**.
> Nếu PHASE 2 lấy một trung vị, một ngưỡng, một ranh giới bin hay một danh sách cột từ tài
> liệu này làm tham số, **đó là rò rỉ sang Holdout** — vi phạm DEC-028, DEC-029 và nguyên
> tắc 6 của `docs/00-pham-vi-du-an.md` §11.
>
> Tài liệu **không** kết luận rò rỉ (STEP 1.7), **không** định nghĩa cột thời gian
> (STEP 1.6), **không** đề xuất loại cột, impute, encode hay bất kỳ xử lý nào (PHASE 2).

---

## 0. Xuất xứ

| Mục | Giá trị |
|---|---|
| File nguồn | `data/raw/application_train.csv` |
| SHA-256 dữ liệu thô | `52e96b895b1112e1c853f670e58372719c8441c5ed1c57ac2f7fad559d784f5f` |
| Script sinh ra tài liệu | `scripts/khao_sat_application_train.py` |
| SHA-256 script | `7f109bf5fd08d1d121611542f291b7bd77441a575aa292e25381639747509130` |
| Từ điển ngữ nghĩa | `docs/tu-dien-du-lieu.md` |
| `NGAY_LAP` | `2026-09-27` |
| Python | `3.12.4` |
| pandas · numpy · matplotlib | `2.2.3` · `2.5.3` · `3.11.2` |
| Toàn vẹn 8 file thô | **DAT 8/8 SHA-256** |

Tài liệu này là **build output**. Chạy lại script trên cùng dữ liệu thô, cùng mã nguồn và
cùng môi trường cho ra file **giống từng byte**. Không con số nào được gõ tay.

---

## A. Schema

| Mục | Giá trị |
|---|---|
| Số dòng | **307.511** |
| Số cột | **122** |
| Số cột dtype `float64` | 65 |
| Số cột dtype `int64` | 41 |
| Số cột dtype `object` | 16 |

`[OWNER-CHỐT] Q6` Phân nhóm **chỉ theo dtype quan sát được**. Không có semantic taxonomy
numeric/categorical. **Hệ quả:** 20 cờ `FLAG_DOCUMENT_*` có dtype `int64` nên nằm ở nhóm D và
nhận đủ min/max/mean/quantile, dù mean của một cờ nhị phân chỉ là tỷ lệ bật. Đó là hệ quả của
luật phân nhóm, **không** phải phát biểu rằng chúng là biến liên tục.

## B. Biến mục tiêu

| Mục | Giá trị |
|---|---|
| Miền giá trị | 0, 1 |
| Lớp 0 — không vỡ nợ | **282.686** — 91,93 % |
| Lớp 1 — khó khăn trả nợ | **24.825** — 8,0729 % |
| Tỷ lệ mất cân bằng | **1 : 11,39** |
| `NaN` trong `TARGET` | 0 |
| Giá trị ngoài `{0, 1}` | 0 |
| Accuracy của bộ dự đoán hằng "tất cả lớp 0" | **91,93 %** |

Dòng cuối là lý do **accuracy không dùng được làm chỉ số chính** cho bài toán này. Nó là
quan sát về dữ liệu, **không** phải kết quả của một model.

![Phân bố TARGET](evidence/01-khao-sat-application-train/figures/01-target-distribution.png)

## C. Missingness

| Mục | Giá trị |
|---|---|
| Số cột không có `NaN` | **55** / 122 |
| Số dòng không missing cột nào | **8.602** |
| Nhóm cột có cùng đúng một số missing | **16** nhóm |

### C.1. Top 20 cột missing cao nhất

| # | Cột | Số missing | Tỷ lệ | Mô tả chính thức |
|---:|---|---:|---:|---|
| 1 | `COMMONAREA_AVG` | 214.865 | 69,87 % | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor |
| 2 | `COMMONAREA_MEDI` | 214.865 | 69,87 % | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor |
| 3 | `COMMONAREA_MODE` | 214.865 | 69,87 % | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor |
| 4 | `NONLIVINGAPARTMENTS_AVG` | 213.514 | 69,43 % | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor |
| 5 | `NONLIVINGAPARTMENTS_MEDI` | 213.514 | 69,43 % | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor |
| 6 | `NONLIVINGAPARTMENTS_MODE` | 213.514 | 69,43 % | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor |
| 7 | `FONDKAPREMONT_MODE` | 210.295 | 68,39 % | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor |
| 8 | `LIVINGAPARTMENTS_AVG` | 210.199 | 68,35 % | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor |
| 9 | `LIVINGAPARTMENTS_MEDI` | 210.199 | 68,35 % | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor |
| 10 | `LIVINGAPARTMENTS_MODE` | 210.199 | 68,35 % | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor |
| 11 | `FLOORSMIN_AVG` | 208.642 | 67,85 % | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor |
| 12 | `FLOORSMIN_MEDI` | 208.642 | 67,85 % | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor |
| 13 | `FLOORSMIN_MODE` | 208.642 | 67,85 % | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor |
| 14 | `YEARS_BUILD_AVG` | 204.488 | 66,50 % | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor |
| 15 | `YEARS_BUILD_MEDI` | 204.488 | 66,50 % | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor |
| 16 | `YEARS_BUILD_MODE` | 204.488 | 66,50 % | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor |
| 17 | `OWN_CAR_AGE` | 202.929 | 65,99 % | Age of client's car |
| 18 | `LANDAREA_AVG` | 182.590 | 59,38 % | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor |
| 19 | `LANDAREA_MEDI` | 182.590 | 59,38 % | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor |
| 20 | `LANDAREA_MODE` | 182.590 | 59,38 % | Normalized information about building where the client lives, What is average (_AVG suffix), modus (_MODE suffix), median (_MEDI suffix) apartment size, common area, living area, age of building, number of elevators, number of entrances, state of the building, number of floor |

**Đây là xếp hạng, không phải danh sách ứng viên loại bỏ.** Một cột missing 69 % không có
nghĩa là cột nên bị loại. Chiến lược missing thuộc PHASE 2.

### C.2. Nhóm cột missing cùng nhau

Các cột dưới đây có **đúng cùng một số bản ghi missing**. Đây là quan sát về **đồng xuất
hiện**, **không** phải kết luận về cơ chế missing (MCAR / MAR / MNAR).

| Số missing | Số cột | Cột |
|---:|---:|---|
| 214.865 | 3 | COMMONAREA_AVG, COMMONAREA_MEDI, COMMONAREA_MODE |
| 213.514 | 3 | NONLIVINGAPARTMENTS_AVG, NONLIVINGAPARTMENTS_MEDI, NONLIVINGAPARTMENTS_MODE |
| 210.199 | 3 | LIVINGAPARTMENTS_AVG, LIVINGAPARTMENTS_MEDI, LIVINGAPARTMENTS_MODE |
| 208.642 | 3 | FLOORSMIN_AVG, FLOORSMIN_MEDI, FLOORSMIN_MODE |
| 204.488 | 3 | YEARS_BUILD_AVG, YEARS_BUILD_MEDI, YEARS_BUILD_MODE |
| 182.590 | 3 | LANDAREA_AVG, LANDAREA_MEDI, LANDAREA_MODE |
| 179.943 | 3 | BASEMENTAREA_AVG, BASEMENTAREA_MEDI, BASEMENTAREA_MODE |
| 169.682 | 3 | NONLIVINGAREA_AVG, NONLIVINGAREA_MEDI, NONLIVINGAREA_MODE |
| 163.891 | 3 | ELEVATORS_AVG, ELEVATORS_MEDI, ELEVATORS_MODE |
| 156.061 | 3 | APARTMENTS_AVG, APARTMENTS_MEDI, APARTMENTS_MODE |
| 154.828 | 3 | ENTRANCES_AVG, ENTRANCES_MEDI, ENTRANCES_MODE |
| 154.350 | 3 | LIVINGAREA_AVG, LIVINGAREA_MEDI, LIVINGAREA_MODE |
| 153.020 | 3 | FLOORSMAX_AVG, FLOORSMAX_MEDI, FLOORSMAX_MODE |
| 150.007 | 3 | YEARS_BEGINEXPLUATATION_AVG, YEARS_BEGINEXPLUATATION_MEDI, YEARS_BEGINEXPLUATATION_MODE |
| 41.519 | 6 | AMT_REQ_CREDIT_BUREAU_DAY, AMT_REQ_CREDIT_BUREAU_HOUR, AMT_REQ_CREDIT_BUREAU_MON, AMT_REQ_CREDIT_BUREAU_QRT, AMT_REQ_CREDIT_BUREAU_WEEK, AMT_REQ_CREDIT_BUREAU_YEAR |
| 1.021 | 4 | DEF_30_CNT_SOCIAL_CIRCLE, DEF_60_CNT_SOCIAL_CIRCLE, OBS_30_CNT_SOCIAL_CIRCLE, OBS_60_CNT_SOCIAL_CIRCLE |

![Missing toàn bộ cột](evidence/01-khao-sat-application-train/figures/02-missingness-all.png)

![Top 20 missing](evidence/01-khao-sat-application-train/figures/03-missingness-top20.png)

![Missing mỗi dòng](evidence/01-khao-sat-application-train/figures/04-missing-per-row.png)

## D. Phân phối — cột dtype số

**106** cột. Thống kê bỏ qua `NaN`; `std` dùng `ddof=1`; phân vị nội suy tuyến tính.
Bảng đầy đủ ở [phụ lục §P2](#p2-thống-kê-cột-dtype-số). Dưới đây là các cột của figure cố định.

| Cột | count | min | p25 | median | p75 | max | std |
|---|---:|---:|---:|---:|---:|---:|---:|
| `AMT_INCOME_TOTAL` | 307.511 | 25650,00 | 112500,00 | 147150,00 | 202500,00 | 117000000,00 | 237123,15 |
| `AMT_CREDIT` | 307.511 | 45000,00 | 270000,00 | 513531,00 | 808650,00 | 4050000,00 | 402490,78 |
| `AMT_ANNUITY` | 307.499 | 1615,50 | 16524,00 | 24903,00 | 34596,00 | 258025,50 | 14493,74 |
| `DAYS_BIRTH` | 307.511 | -25229,00 | -19682,00 | -15750,00 | -12413,00 | -7489,00 | 4363,99 |
| `DAYS_EMPLOYED` | 307.511 | -17912,00 | -2760,00 | -1213,00 | -289,00 | 365243,00 | 141275,77 |
| `EXT_SOURCE_1` | 134.133 | 0,01 | 0,33 | 0,51 | 0,68 | 0,96 | 0,21 |
| `EXT_SOURCE_2` | 306.851 | 0,00 | 0,39 | 0,57 | 0,66 | 0,85 | 0,19 |
| `EXT_SOURCE_3` | 246.546 | 0,00 | 0,37 | 0,54 | 0,67 | 0,90 | 0,19 |
| `APARTMENTS_AVG` | 151.450 | 0,00 | 0,06 | 0,09 | 0,15 | 1,00 | 0,11 |
| `APARTMENTS_MODE` | 151.450 | 0,00 | 0,05 | 0,08 | 0,14 | 1,00 | 0,11 |
| `APARTMENTS_MEDI` | 151.450 | 0,00 | 0,06 | 0,09 | 0,15 | 1,00 | 0,11 |

`[OWNER-CHỐT] Q7` Chỉ **descriptive extreme-value evidence**: min/max, phân vị, và `k` giá trị
phân biệt ở hai đầu (`k = 5`). **Không** ngưỡng IQR, **không** gắn cờ theo phân vị
1/99, **không** ngưỡng clipping, **không** quy tắc loại bỏ.

![Ba biến tiền](evidence/01-khao-sat-application-train/figures/05-money-variables.png)

![Hai biến DAYS](evidence/01-khao-sat-application-train/figures/06-days-variables.png)

![Ba điểm ngoài](evidence/01-khao-sat-application-train/figures/07-ext-source.png)

![Khối nhà ở — một đại diện, ba cách đo](evidence/01-khao-sat-application-train/figures/08-apartments-avg-mode-medi.png)

![20 cờ tài liệu](evidence/01-khao-sat-application-train/figures/09-flag-document.png)

## E. Phân phối — cột dtype `object`

**16** cột. Bảng tần số đầy đủ khi cardinality `≤ 20`; ngoài ra hiển
thị top 20. `N = 20` là **tham số hiển thị**, **không** phải
rare-category threshold, **không** phải tham số tiền xử lý.

| Cột | Cardinality | `NaN` | Tỷ lệ `NaN` | Hạng mục tần số 1 | Đầy đủ? |
|---|---:|---:|---:|---:|---|
| `CODE_GENDER` | 3 | 0 | 0,00 % | 0 | có |
| `EMERGENCYSTATE_MODE` | 2 | 145.755 | 47,40 % | 0 | có |
| `FLAG_OWN_CAR` | 2 | 0 | 0,00 % | 0 | có |
| `FLAG_OWN_REALTY` | 2 | 0 | 0,00 % | 0 | có |
| `FONDKAPREMONT_MODE` | 4 | 210.295 | 68,39 % | 0 | có |
| `HOUSETYPE_MODE` | 3 | 154.297 | 50,18 % | 0 | có |
| `NAME_CONTRACT_TYPE` | 2 | 0 | 0,00 % | 0 | có |
| `NAME_EDUCATION_TYPE` | 5 | 0 | 0,00 % | 0 | có |
| `NAME_FAMILY_STATUS` | 6 | 0 | 0,00 % | 0 | có |
| `NAME_HOUSING_TYPE` | 6 | 0 | 0,00 % | 0 | có |
| `NAME_INCOME_TYPE` | 8 | 0 | 0,00 % | 0 | có |
| `NAME_TYPE_SUITE` | 7 | 1.292 | 0,42 % | 0 | có |
| `OCCUPATION_TYPE` | 18 | 96.391 | 31,35 % | 0 | có |
| `ORGANIZATION_TYPE` | 58 | 0 | 0,00 % | 0 | top 20 |
| `WALLSMATERIAL_MODE` | 7 | 156.341 | 50,84 % | 0 | có |
| `WEEKDAY_APPR_PROCESS_START` | 7 | 0 | 0,00 % | 0 | có |

Bảng tần số từng cột ở [phụ lục §P3](#p3-tần-số-cột-dtype-object).

![Năm biến hạng mục](evidence/01-khao-sat-application-train/figures/10-categorical-five.png)

> `CODE_GENDER` xuất hiện trong figure trên và trong mục H: **fairness-only · không phải model
> feature · phục vụ PHASE 11** (DEC-039). Sự có mặt của nó **không** phải bằng chứng rằng biến
> này sẽ được dùng trong model.

## F. Khóa và trùng lặp

| Mục | Giá trị |
|---|---|
| Dòng trùng lặp hoàn toàn trên 122 cột | **0** |
| Dòng trùng lặp khi bỏ `SK_ID_CURR` | **0** |
| `SK_ID_CURR` phân biệt | **307.511** |
| `SK_ID_CURR` trùng lặp | 0 |
| `SK_ID_CURR` bằng `NaN` | 0 |
| dtype · miền giá trị | `int64` · 100.002 … 456.255 |
| **Khóa duy nhất** | **ĐẠT** |

Hai hồ sơ giống nhau toàn bộ trừ ID là một **quan sát**, không phải lỗi. Không xóa gì.

## G. Anomaly inventory

**187 mục.** Mỗi mục có đúng năm trường và một dòng bàn giao. Không mục nào
mang phán quyết. **Không sửa, không clip, không impute, không loại bỏ.**

### G.1 — quy tắc sàng lọc candidate sentinel

> **Đây là SÀNG LỌC, không phải kết luận.** HEURISTIC SCREENING RULE. Mot finding G1 la candidate sentinel / candidate anomaly, KHONG phai ket luan rang gia tri do la sentinel, la bat thuong, hay la loi du lieu. Y nghia ngu nghia chua duoc xac dinh va duoc ban giao xuong sau.

Kích hoạt khi giá trị phổ biến nhất của cột thoả **một** trong bốn điều kiện: `mode < p1` · `mode > p99` · `mode == max` · `mode == min`.

Hai điều kiện cực trị là bắt buộc, không phải tuỳ chọn. Khi một giá trị lặp chiếm hơn 1 % số
bản ghi, **chính nó chiếm luôn phân vị 99**, nên `p99` bằng `mode` và phép so `mode > p99`
thất bại đúng ở biên. Giá trị lặp càng phổ biến — tức càng đáng chú ý — thì càng khó bị bắt
nếu chỉ dựa vào phân vị. Bốn điều kiện đều dùng `p1`, `p99`, `min`, `max` đã có sẵn ở nhóm D,
**không đặt thêm ngưỡng nào**.

**Loại trừ theo vai trò cột.** STRUCTURAL EXCLUSION - loai theo vai tro cua cot trong bai toan, KHONG phai loc theo du lieu. Dung hang so da co trong config, khong dat tham so moi.

| Cột không tham gia G1 | Lý do |
|---|---|
| `SK_ID_CURR` | Cot dinh danh, khong phai bien phan phoi de sang loc sentinel. Moi gia tri xuat hien dung mot lan nen mode chi la ID nho nhat. |
| `TARGET` | Bien muc tieu. La nhan, khong phai ung vien predictor, khong thuoc tap feature duoc sang loc. |

**Hạn chế phương pháp đã biết — ghi nhận, không sửa trong STEP 1.2.**

1. Sentinel nam GIUA dai gia tri ma khong phai cuc tri thi bon dieu kien tren khong bat duoc. Mot cach xu ly kha di - tinh lai p1/p99 sau khi loai gia tri mode, de moc tham chieu khong bi chinh sentinel keo lech - KHONG duoc hien thuc hoa o STEP 1.2 vi no lam tang manh so finding tren cac cot nhieu gia tri 0 hop le. Ghi lai nhu cau hoi mo, khong phai viec da lam.
2. Hai nhanh cuc tri co failure mode tren bien NHI PHAN va bien BI CHAN. Voi cot chi nhan {0, 1} ma 0 chiem da so thi mode == min la he qua hien nhien cua mien gia tri, khong phai tin hieu sentinel; dieu tuong tu xay ra voi cac cot dem chan duoi o 0. Hau qua quan sat duoc: phan lon finding G1 roi vao nhom nay, con tin hieu that thi lan giua. Day la HAN CHE PHUONG PHAP da duoc ghi nhan, KHONG duoc sua bang cach them dieu kien vao quy tac trong STEP 1.2. Vi du mot huong da can nhac va BI TU CHOI o day: chi ap hai nhanh cuc tri cho cot co hon hai gia tri phan biet - no khong giai quyet duoc ngu nghia cua bien dem bi chan, va se la mot lan va quy tac theo du lieu nua trong cung mot checkpoint. De xuat rieng cho Owner quyet dinh sau.

#### 68 finding G1

| # | Cột | Giá trị | Tần số | Tỷ lệ | median | p1 | p99 | min | max | Kích hoạt bởi | Phân loại | Ngữ nghĩa |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|---|
| 1 | `AMT_REQ_CREDIT_BUREAU_DAY` | 0,00 | 264.503 | 99,44 % | 0,00 | 0,00 | 0,00 | 0,00 | 9,00 | mode == min | candidate sentinel / candidate anomaly | unresolved - downstream |
| 2 | `AMT_REQ_CREDIT_BUREAU_HOUR` | 0,00 | 264.366 | 99,39 % | 0,00 | 0,00 | 0,00 | 0,00 | 4,00 | mode == min | candidate sentinel / candidate anomaly | unresolved - downstream |
| 3 | `AMT_REQ_CREDIT_BUREAU_MON` | 0,00 | 222.233 | 83,55 % | 0,00 | 0,00 | 4,00 | 0,00 | 27,00 | mode == min | candidate sentinel / candidate anomaly | unresolved - downstream |
| 4 | `AMT_REQ_CREDIT_BUREAU_QRT` | 0,00 | 215.417 | 80,99 % | 0,00 | 0,00 | 2,00 | 0,00 | 261,00 | mode == min | candidate sentinel / candidate anomaly | unresolved - downstream |
| 5 | `AMT_REQ_CREDIT_BUREAU_WEEK` | 0,00 | 257.456 | 96,79 % | 0,00 | 0,00 | 1,00 | 0,00 | 8,00 | mode == min | candidate sentinel / candidate anomaly | unresolved - downstream |
| 6 | `AMT_REQ_CREDIT_BUREAU_YEAR` | 0,00 | 71.801 | 26,99 % | 1,00 | 0,00 | 8,00 | 0,00 | 25,00 | mode == min | candidate sentinel / candidate anomaly | unresolved - downstream |
| 7 | `BASEMENTAREA_AVG` | 0,00 | 14.745 | 11,56 % | 0,08 | 0,00 | 0,39 | 0,00 | 1,00 | mode == min | candidate sentinel / candidate anomaly | unresolved - downstream |
| 8 | `BASEMENTAREA_MEDI` | 0,00 | 14.991 | 11,75 % | 0,08 | 0,00 | 0,38 | 0,00 | 1,00 | mode == min | candidate sentinel / candidate anomaly | unresolved - downstream |
| 9 | `BASEMENTAREA_MODE` | 0,00 | 16.598 | 13,01 % | 0,07 | 0,00 | 0,40 | 0,00 | 1,00 | mode == min | candidate sentinel / candidate anomaly | unresolved - downstream |
| 10 | `CNT_CHILDREN` | 0,00 | 215.371 | 70,04 % | 0,00 | 0,00 | 3,00 | 0,00 | 19,00 | mode == min | candidate sentinel / candidate anomaly | unresolved - downstream |
| 11 | `COMMONAREA_AVG` | 0,00 | 8.442 | 9,11 % | 0,02 | 0,00 | 0,38 | 0,00 | 1,00 | mode == min | candidate sentinel / candidate anomaly | unresolved - downstream |
| 12 | `COMMONAREA_MEDI` | 0,00 | 8.691 | 9,38 % | 0,02 | 0,00 | 0,38 | 0,00 | 1,00 | mode == min | candidate sentinel / candidate anomaly | unresolved - downstream |
| 13 | `COMMONAREA_MODE` | 0,00 | 9.690 | 10,46 % | 0,02 | 0,00 | 0,37 | 0,00 | 1,00 | mode == min | candidate sentinel / candidate anomaly | unresolved - downstream |
| 14 | `DAYS_EMPLOYED` | 365243,00 | 55.374 | 18,01 % | -1213,00 | -10894,90 | 365243,00 | -17912,00 | 365243,00 | mode == max | candidate sentinel / candidate anomaly | unresolved - downstream |
| 15 | `DAYS_LAST_PHONE_CHANGE` | 0,00 | 37.672 | 12,25 % | -757,00 | -3149,00 | 0,00 | -4292,00 | 0,00 | mode == max | candidate sentinel / candidate anomaly | unresolved - downstream |
| 16 | `DAYS_REGISTRATION` | -1,00 | 113 | 0,04 % | -4504,00 | -13879,00 | -50,00 | -24672,00 | 0,00 | mode > p99 | candidate sentinel / candidate anomaly | unresolved - downstream |
| 17 | `DEF_30_CNT_SOCIAL_CIRCLE` | 0,00 | 271.324 | 88,53 % | 0,00 | 0,00 | 2,00 | 0,00 | 34,00 | mode == min | candidate sentinel / candidate anomaly | unresolved - downstream |
| 18 | `DEF_60_CNT_SOCIAL_CIRCLE` | 0,00 | 280.721 | 91,59 % | 0,00 | 0,00 | 2,00 | 0,00 | 24,00 | mode == min | candidate sentinel / candidate anomaly | unresolved - downstream |
| 19 | `ELEVATORS_AVG` | 0,00 | 85.718 | 59,68 % | 0,00 | 0,00 | 0,60 | 0,00 | 1,00 | mode == min | candidate sentinel / candidate anomaly | unresolved - downstream |
| 20 | `ELEVATORS_MEDI` | 0,00 | 87.026 | 60,59 % | 0,00 | 0,00 | 0,60 | 0,00 | 1,00 | mode == min | candidate sentinel / candidate anomaly | unresolved - downstream |
| 21 | `ELEVATORS_MODE` | 0,00 | 89.498 | 62,32 % | 0,00 | 0,00 | 0,60 | 0,00 | 1,00 | mode == min | candidate sentinel / candidate anomaly | unresolved - downstream |
| 22 | `FLAG_CONT_MOBILE` | 1,00 | 306.937 | 99,81 % | 1,00 | 1,00 | 1,00 | 0,00 | 1,00 | mode == max | candidate sentinel / candidate anomaly | unresolved - downstream |
| 23 | `FLAG_DOCUMENT_10` | 0,00 | 307.504 | 100,00 % | 0,00 | 0,00 | 0,00 | 0,00 | 1,00 | mode == min | candidate sentinel / candidate anomaly | unresolved - downstream |
| 24 | `FLAG_DOCUMENT_11` | 0,00 | 306.308 | 99,61 % | 0,00 | 0,00 | 0,00 | 0,00 | 1,00 | mode == min | candidate sentinel / candidate anomaly | unresolved - downstream |
| 25 | `FLAG_DOCUMENT_12` | 0,00 | 307.509 | 100,00 % | 0,00 | 0,00 | 0,00 | 0,00 | 1,00 | mode == min | candidate sentinel / candidate anomaly | unresolved - downstream |
| 26 | `FLAG_DOCUMENT_13` | 0,00 | 306.427 | 99,65 % | 0,00 | 0,00 | 0,00 | 0,00 | 1,00 | mode == min | candidate sentinel / candidate anomaly | unresolved - downstream |
| 27 | `FLAG_DOCUMENT_14` | 0,00 | 306.608 | 99,71 % | 0,00 | 0,00 | 0,00 | 0,00 | 1,00 | mode == min | candidate sentinel / candidate anomaly | unresolved - downstream |
| 28 | `FLAG_DOCUMENT_15` | 0,00 | 307.139 | 99,88 % | 0,00 | 0,00 | 0,00 | 0,00 | 1,00 | mode == min | candidate sentinel / candidate anomaly | unresolved - downstream |
| 29 | `FLAG_DOCUMENT_16` | 0,00 | 304.458 | 99,01 % | 0,00 | 0,00 | 0,00 | 0,00 | 1,00 | mode == min | candidate sentinel / candidate anomaly | unresolved - downstream |
| 30 | `FLAG_DOCUMENT_17` | 0,00 | 307.429 | 99,97 % | 0,00 | 0,00 | 0,00 | 0,00 | 1,00 | mode == min | candidate sentinel / candidate anomaly | unresolved - downstream |
| 31 | `FLAG_DOCUMENT_18` | 0,00 | 305.011 | 99,19 % | 0,00 | 0,00 | 0,00 | 0,00 | 1,00 | mode == min | candidate sentinel / candidate anomaly | unresolved - downstream |
| 32 | `FLAG_DOCUMENT_19` | 0,00 | 307.328 | 99,94 % | 0,00 | 0,00 | 0,00 | 0,00 | 1,00 | mode == min | candidate sentinel / candidate anomaly | unresolved - downstream |
| 33 | `FLAG_DOCUMENT_2` | 0,00 | 307.498 | 100,00 % | 0,00 | 0,00 | 0,00 | 0,00 | 1,00 | mode == min | candidate sentinel / candidate anomaly | unresolved - downstream |
| 34 | `FLAG_DOCUMENT_20` | 0,00 | 307.355 | 99,95 % | 0,00 | 0,00 | 0,00 | 0,00 | 1,00 | mode == min | candidate sentinel / candidate anomaly | unresolved - downstream |
| 35 | `FLAG_DOCUMENT_21` | 0,00 | 307.408 | 99,97 % | 0,00 | 0,00 | 0,00 | 0,00 | 1,00 | mode == min | candidate sentinel / candidate anomaly | unresolved - downstream |
| 36 | `FLAG_DOCUMENT_3` | 1,00 | 218.340 | 71,00 % | 1,00 | 0,00 | 1,00 | 0,00 | 1,00 | mode == max | candidate sentinel / candidate anomaly | unresolved - downstream |
| 37 | `FLAG_DOCUMENT_4` | 0,00 | 307.486 | 99,99 % | 0,00 | 0,00 | 0,00 | 0,00 | 1,00 | mode == min | candidate sentinel / candidate anomaly | unresolved - downstream |
| 38 | `FLAG_DOCUMENT_5` | 0,00 | 302.863 | 98,49 % | 0,00 | 0,00 | 1,00 | 0,00 | 1,00 | mode == min | candidate sentinel / candidate anomaly | unresolved - downstream |
| 39 | `FLAG_DOCUMENT_6` | 0,00 | 280.433 | 91,19 % | 0,00 | 0,00 | 1,00 | 0,00 | 1,00 | mode == min | candidate sentinel / candidate anomaly | unresolved - downstream |
| 40 | `FLAG_DOCUMENT_7` | 0,00 | 307.452 | 99,98 % | 0,00 | 0,00 | 0,00 | 0,00 | 1,00 | mode == min | candidate sentinel / candidate anomaly | unresolved - downstream |
| 41 | `FLAG_DOCUMENT_8` | 0,00 | 282.487 | 91,86 % | 0,00 | 0,00 | 1,00 | 0,00 | 1,00 | mode == min | candidate sentinel / candidate anomaly | unresolved - downstream |
| 42 | `FLAG_DOCUMENT_9` | 0,00 | 306.313 | 99,61 % | 0,00 | 0,00 | 0,00 | 0,00 | 1,00 | mode == min | candidate sentinel / candidate anomaly | unresolved - downstream |
| 43 | `FLAG_EMAIL` | 0,00 | 290.069 | 94,33 % | 0,00 | 0,00 | 1,00 | 0,00 | 1,00 | mode == min | candidate sentinel / candidate anomaly | unresolved - downstream |
| 44 | `FLAG_EMP_PHONE` | 1,00 | 252.125 | 81,99 % | 1,00 | 0,00 | 1,00 | 0,00 | 1,00 | mode == max | candidate sentinel / candidate anomaly | unresolved - downstream |
| 45 | `FLAG_MOBIL` | 1,00 | 307.510 | 100,00 % | 1,00 | 1,00 | 1,00 | 0,00 | 1,00 | mode == max | candidate sentinel / candidate anomaly | unresolved - downstream |
| 46 | `FLAG_PHONE` | 0,00 | 221.080 | 71,89 % | 0,00 | 0,00 | 1,00 | 0,00 | 1,00 | mode == min | candidate sentinel / candidate anomaly | unresolved - downstream |
| 47 | `FLAG_WORK_PHONE` | 0,00 | 246.203 | 80,06 % | 0,00 | 0,00 | 1,00 | 0,00 | 1,00 | mode == min | candidate sentinel / candidate anomaly | unresolved - downstream |
| 48 | `LANDAREA_AVG` | 0,00 | 15.600 | 12,49 % | 0,05 | 0,00 | 0,37 | 0,00 | 1,00 | mode == min | candidate sentinel / candidate anomaly | unresolved - downstream |
| 49 | `LANDAREA_MEDI` | 0,00 | 15.919 | 12,74 % | 0,05 | 0,00 | 0,38 | 0,00 | 1,00 | mode == min | candidate sentinel / candidate anomaly | unresolved - downstream |
| 50 | `LANDAREA_MODE` | 0,00 | 17.453 | 13,97 % | 0,05 | 0,00 | 0,38 | 0,00 | 1,00 | mode == min | candidate sentinel / candidate anomaly | unresolved - downstream |
| 51 | `LIVE_CITY_NOT_WORK_CITY` | 0,00 | 252.296 | 82,04 % | 0,00 | 0,00 | 1,00 | 0,00 | 1,00 | mode == min | candidate sentinel / candidate anomaly | unresolved - downstream |
| 52 | `LIVE_REGION_NOT_WORK_REGION` | 0,00 | 295.008 | 95,93 % | 0,00 | 0,00 | 1,00 | 0,00 | 1,00 | mode == min | candidate sentinel / candidate anomaly | unresolved - downstream |
| 53 | `LIVINGAREA_AVG` | 0,00 | 284 | 0,19 % | 0,07 | 0,00 | 0,55 | 0,00 | 1,00 | mode < p1, mode == min | candidate sentinel / candidate anomaly | unresolved - downstream |
| 54 | `LIVINGAREA_MEDI` | 0,00 | 299 | 0,20 % | 0,07 | 0,00 | 0,56 | 0,00 | 1,00 | mode < p1, mode == min | candidate sentinel / candidate anomaly | unresolved - downstream |
| 55 | `LIVINGAREA_MODE` | 0,00 | 444 | 0,29 % | 0,07 | 0,00 | 0,56 | 0,00 | 1,00 | mode < p1, mode == min | candidate sentinel / candidate anomaly | unresolved - downstream |
| 56 | `NONLIVINGAPARTMENTS_AVG` | 0,00 | 54.549 | 58,03 % | 0,00 | 0,00 | 0,11 | 0,00 | 1,00 | mode == min | candidate sentinel / candidate anomaly | unresolved - downstream |
| 57 | `NONLIVINGAPARTMENTS_MEDI` | 0,00 | 56.097 | 59,68 % | 0,00 | 0,00 | 0,10 | 0,00 | 1,00 | mode == min | candidate sentinel / candidate anomaly | unresolved - downstream |
| 58 | `NONLIVINGAPARTMENTS_MODE` | 0,00 | 59.255 | 63,04 % | 0,00 | 0,00 | 0,10 | 0,00 | 1,00 | mode == min | candidate sentinel / candidate anomaly | unresolved - downstream |
| 59 | `NONLIVINGAREA_AVG` | 0,00 | 58.735 | 42,61 % | 0,00 | 0,00 | 0,32 | 0,00 | 1,00 | mode == min | candidate sentinel / candidate anomaly | unresolved - downstream |
| 60 | `NONLIVINGAREA_MEDI` | 0,00 | 60.954 | 44,22 % | 0,00 | 0,00 | 0,32 | 0,00 | 1,00 | mode == min | candidate sentinel / candidate anomaly | unresolved - downstream |
| 61 | `NONLIVINGAREA_MODE` | 0,00 | 67.126 | 48,70 % | 0,00 | 0,00 | 0,32 | 0,00 | 1,00 | mode == min | candidate sentinel / candidate anomaly | unresolved - downstream |
| 62 | `OBS_30_CNT_SOCIAL_CIRCLE` | 0,00 | 163.910 | 53,48 % | 0,00 | 0,00 | 10,00 | 0,00 | 348,00 | mode == min | candidate sentinel / candidate anomaly | unresolved - downstream |
| 63 | `OBS_60_CNT_SOCIAL_CIRCLE` | 0,00 | 164.666 | 53,73 % | 0,00 | 0,00 | 10,00 | 0,00 | 344,00 | mode == min | candidate sentinel / candidate anomaly | unresolved - downstream |
| 64 | `REG_CITY_NOT_LIVE_CITY` | 0,00 | 283.472 | 92,18 % | 0,00 | 0,00 | 1,00 | 0,00 | 1,00 | mode == min | candidate sentinel / candidate anomaly | unresolved - downstream |
| 65 | `REG_CITY_NOT_WORK_CITY` | 0,00 | 236.644 | 76,95 % | 0,00 | 0,00 | 1,00 | 0,00 | 1,00 | mode == min | candidate sentinel / candidate anomaly | unresolved - downstream |
| 66 | `REG_REGION_NOT_LIVE_REGION` | 0,00 | 302.854 | 98,49 % | 0,00 | 0,00 | 1,00 | 0,00 | 1,00 | mode == min | candidate sentinel / candidate anomaly | unresolved - downstream |
| 67 | `REG_REGION_NOT_WORK_REGION` | 0,00 | 291.899 | 94,92 % | 0,00 | 0,00 | 1,00 | 0,00 | 1,00 | mode == min | candidate sentinel / candidate anomaly | unresolved - downstream |
| 68 | `TOTALAREA_MODE` | 0,00 | 582 | 0,37 % | 0,07 | 0,00 | 0,53 | 0,00 | 1,00 | mode < p1, mode == min | candidate sentinel / candidate anomaly | unresolved - downstream |

Cột **Ngữ nghĩa** ghi `unresolved - downstream` cho mọi finding: STEP 1.2 **không** xác định
giá trị nào là sentinel thật, **không** biến giá trị nào thành `NaN`, và **không** thay đổi dữ
liệu thô. Mọi biến đổi thuộc PHASE 2.

### Toàn bộ inventory

| # | Loại | Cột | Bằng chứng | Số bản ghi | Tỷ lệ | Bàn giao |
|---:|---|---|---|---:|---:|---|
| 1 | G1 candidate anomaly - candidate sentinel | `AMT_REQ_CREDIT_BUREAU_DAY` | mode = 0.0; kich hoat boi: mode == min; p1 = 0.0, p99 = 0.0, min = 0.0, max = 9.0, median = 0.0 | 264.503 | 99,44 % | `handoff for PHASE 2` |
| 2 | G1 candidate anomaly - candidate sentinel | `AMT_REQ_CREDIT_BUREAU_HOUR` | mode = 0.0; kich hoat boi: mode == min; p1 = 0.0, p99 = 0.0, min = 0.0, max = 4.0, median = 0.0 | 264.366 | 99,39 % | `handoff for PHASE 2` |
| 3 | G1 candidate anomaly - candidate sentinel | `AMT_REQ_CREDIT_BUREAU_MON` | mode = 0.0; kich hoat boi: mode == min; p1 = 0.0, p99 = 4.0, min = 0.0, max = 27.0, median = 0.0 | 222.233 | 83,55 % | `handoff for PHASE 2` |
| 4 | G1 candidate anomaly - candidate sentinel | `AMT_REQ_CREDIT_BUREAU_QRT` | mode = 0.0; kich hoat boi: mode == min; p1 = 0.0, p99 = 2.0, min = 0.0, max = 261.0, median = 0.0 | 215.417 | 80,99 % | `handoff for PHASE 2` |
| 5 | G1 candidate anomaly - candidate sentinel | `AMT_REQ_CREDIT_BUREAU_WEEK` | mode = 0.0; kich hoat boi: mode == min; p1 = 0.0, p99 = 1.0, min = 0.0, max = 8.0, median = 0.0 | 257.456 | 96,79 % | `handoff for PHASE 2` |
| 6 | G1 candidate anomaly - candidate sentinel | `AMT_REQ_CREDIT_BUREAU_YEAR` | mode = 0.0; kich hoat boi: mode == min; p1 = 0.0, p99 = 8.0, min = 0.0, max = 25.0, median = 1.0 | 71.801 | 26,99 % | `handoff for PHASE 2` |
| 7 | G1 candidate anomaly - candidate sentinel | `BASEMENTAREA_AVG` | mode = 0.0; kich hoat boi: mode == min; p1 = 0.0, p99 = 0.38596600000000036, min = 0.0, max = 1.0, median = 0.0763 | 14.745 | 11,56 % | `handoff for PHASE 2` |
| 8 | G1 candidate anomaly - candidate sentinel | `BASEMENTAREA_MEDI` | mode = 0.0; kich hoat boi: mode == min; p1 = 0.0, p99 = 0.3845, min = 0.0, max = 1.0, median = 0.0758 | 14.991 | 11,75 % | `handoff for PHASE 2` |
| 9 | G1 candidate anomaly - candidate sentinel | `BASEMENTAREA_MODE` | mode = 0.0; kich hoat boi: mode == min; p1 = 0.0, p99 = 0.3962, min = 0.0, max = 1.0, median = 0.0746 | 16.598 | 13,01 % | `handoff for PHASE 2` |
| 10 | G1 candidate anomaly - candidate sentinel | `CNT_CHILDREN` | mode = 0; kich hoat boi: mode == min; p1 = 0.0, p99 = 3.0, min = 0, max = 19, median = 0.0 | 215.371 | 70,04 % | `handoff for PHASE 2` |
| 11 | G1 candidate anomaly - candidate sentinel | `COMMONAREA_AVG` | mode = 0.0; kich hoat boi: mode == min; p1 = 0.0, p99 = 0.3765550000000003, min = 0.0, max = 1.0, median = 0.0211 | 8.442 | 9,11 % | `handoff for PHASE 2` |
| 12 | G1 candidate anomaly - candidate sentinel | `COMMONAREA_MEDI` | mode = 0.0; kich hoat boi: mode == min; p1 = 0.0, p99 = 0.3785550000000003, min = 0.0, max = 1.0, median = 0.0208 | 8.691 | 9,38 % | `handoff for PHASE 2` |
| 13 | G1 candidate anomaly - candidate sentinel | `COMMONAREA_MODE` | mode = 0.0; kich hoat boi: mode == min; p1 = 0.0, p99 = 0.3655550000000003, min = 0.0, max = 1.0, median = 0.019 | 9.690 | 10,46 % | `handoff for PHASE 2` |
| 14 | G1 candidate anomaly - candidate sentinel | `DAYS_EMPLOYED` | mode = 365243; kich hoat boi: mode == max; p1 = -10894.9, p99 = 365243.0, min = -17912, max = 365243, median = -1213.0 | 55.374 | 18,01 % | `handoff for PHASE 2` |
| 15 | G1 candidate anomaly - candidate sentinel | `DAYS_LAST_PHONE_CHANGE` | mode = 0.0; kich hoat boi: mode == max; p1 = -3149.0, p99 = 0.0, min = -4292.0, max = 0.0, median = -757.0 | 37.672 | 12,25 % | `handoff for PHASE 2` |
| 16 | G1 candidate anomaly - candidate sentinel | `DAYS_REGISTRATION` | mode = -1.0; kich hoat boi: mode > p99; p1 = -13879.0, p99 = -50.0, min = -24672.0, max = 0.0, median = -4504.0 | 113 | 0,04 % | `handoff for PHASE 2` |
| 17 | G1 candidate anomaly - candidate sentinel | `DEF_30_CNT_SOCIAL_CIRCLE` | mode = 0.0; kich hoat boi: mode == min; p1 = 0.0, p99 = 2.0, min = 0.0, max = 34.0, median = 0.0 | 271.324 | 88,53 % | `handoff for PHASE 2` |
| 18 | G1 candidate anomaly - candidate sentinel | `DEF_60_CNT_SOCIAL_CIRCLE` | mode = 0.0; kich hoat boi: mode == min; p1 = 0.0, p99 = 2.0, min = 0.0, max = 24.0, median = 0.0 | 280.721 | 91,59 % | `handoff for PHASE 2` |
| 19 | G1 candidate anomaly - candidate sentinel | `ELEVATORS_AVG` | mode = 0.0; kich hoat boi: mode == min; p1 = 0.0, p99 = 0.6, min = 0.0, max = 1.0, median = 0.0 | 85.718 | 59,68 % | `handoff for PHASE 2` |
| 20 | G1 candidate anomaly - candidate sentinel | `ELEVATORS_MEDI` | mode = 0.0; kich hoat boi: mode == min; p1 = 0.0, p99 = 0.6, min = 0.0, max = 1.0, median = 0.0 | 87.026 | 60,59 % | `handoff for PHASE 2` |
| 21 | G1 candidate anomaly - candidate sentinel | `ELEVATORS_MODE` | mode = 0.0; kich hoat boi: mode == min; p1 = 0.0, p99 = 0.6042, min = 0.0, max = 1.0, median = 0.0 | 89.498 | 62,32 % | `handoff for PHASE 2` |
| 22 | G1 candidate anomaly - candidate sentinel | `FLAG_CONT_MOBILE` | mode = 1; kich hoat boi: mode == max; p1 = 1.0, p99 = 1.0, min = 0, max = 1, median = 1.0 | 306.937 | 99,81 % | `handoff for PHASE 2` |
| 23 | G1 candidate anomaly - candidate sentinel | `FLAG_DOCUMENT_10` | mode = 0; kich hoat boi: mode == min; p1 = 0.0, p99 = 0.0, min = 0, max = 1, median = 0.0 | 307.504 | 100,00 % | `handoff for PHASE 2` |
| 24 | G1 candidate anomaly - candidate sentinel | `FLAG_DOCUMENT_11` | mode = 0; kich hoat boi: mode == min; p1 = 0.0, p99 = 0.0, min = 0, max = 1, median = 0.0 | 306.308 | 99,61 % | `handoff for PHASE 2` |
| 25 | G1 candidate anomaly - candidate sentinel | `FLAG_DOCUMENT_12` | mode = 0; kich hoat boi: mode == min; p1 = 0.0, p99 = 0.0, min = 0, max = 1, median = 0.0 | 307.509 | 100,00 % | `handoff for PHASE 2` |
| 26 | G1 candidate anomaly - candidate sentinel | `FLAG_DOCUMENT_13` | mode = 0; kich hoat boi: mode == min; p1 = 0.0, p99 = 0.0, min = 0, max = 1, median = 0.0 | 306.427 | 99,65 % | `handoff for PHASE 2` |
| 27 | G1 candidate anomaly - candidate sentinel | `FLAG_DOCUMENT_14` | mode = 0; kich hoat boi: mode == min; p1 = 0.0, p99 = 0.0, min = 0, max = 1, median = 0.0 | 306.608 | 99,71 % | `handoff for PHASE 2` |
| 28 | G1 candidate anomaly - candidate sentinel | `FLAG_DOCUMENT_15` | mode = 0; kich hoat boi: mode == min; p1 = 0.0, p99 = 0.0, min = 0, max = 1, median = 0.0 | 307.139 | 99,88 % | `handoff for PHASE 2` |
| 29 | G1 candidate anomaly - candidate sentinel | `FLAG_DOCUMENT_16` | mode = 0; kich hoat boi: mode == min; p1 = 0.0, p99 = 0.0, min = 0, max = 1, median = 0.0 | 304.458 | 99,01 % | `handoff for PHASE 2` |
| 30 | G1 candidate anomaly - candidate sentinel | `FLAG_DOCUMENT_17` | mode = 0; kich hoat boi: mode == min; p1 = 0.0, p99 = 0.0, min = 0, max = 1, median = 0.0 | 307.429 | 99,97 % | `handoff for PHASE 2` |
| 31 | G1 candidate anomaly - candidate sentinel | `FLAG_DOCUMENT_18` | mode = 0; kich hoat boi: mode == min; p1 = 0.0, p99 = 0.0, min = 0, max = 1, median = 0.0 | 305.011 | 99,19 % | `handoff for PHASE 2` |
| 32 | G1 candidate anomaly - candidate sentinel | `FLAG_DOCUMENT_19` | mode = 0; kich hoat boi: mode == min; p1 = 0.0, p99 = 0.0, min = 0, max = 1, median = 0.0 | 307.328 | 99,94 % | `handoff for PHASE 2` |
| 33 | G1 candidate anomaly - candidate sentinel | `FLAG_DOCUMENT_2` | mode = 0; kich hoat boi: mode == min; p1 = 0.0, p99 = 0.0, min = 0, max = 1, median = 0.0 | 307.498 | 100,00 % | `handoff for PHASE 2` |
| 34 | G1 candidate anomaly - candidate sentinel | `FLAG_DOCUMENT_20` | mode = 0; kich hoat boi: mode == min; p1 = 0.0, p99 = 0.0, min = 0, max = 1, median = 0.0 | 307.355 | 99,95 % | `handoff for PHASE 2` |
| 35 | G1 candidate anomaly - candidate sentinel | `FLAG_DOCUMENT_21` | mode = 0; kich hoat boi: mode == min; p1 = 0.0, p99 = 0.0, min = 0, max = 1, median = 0.0 | 307.408 | 99,97 % | `handoff for PHASE 2` |
| 36 | G1 candidate anomaly - candidate sentinel | `FLAG_DOCUMENT_3` | mode = 1; kich hoat boi: mode == max; p1 = 0.0, p99 = 1.0, min = 0, max = 1, median = 1.0 | 218.340 | 71,00 % | `handoff for PHASE 2` |
| 37 | G1 candidate anomaly - candidate sentinel | `FLAG_DOCUMENT_4` | mode = 0; kich hoat boi: mode == min; p1 = 0.0, p99 = 0.0, min = 0, max = 1, median = 0.0 | 307.486 | 99,99 % | `handoff for PHASE 2` |
| 38 | G1 candidate anomaly - candidate sentinel | `FLAG_DOCUMENT_5` | mode = 0; kich hoat boi: mode == min; p1 = 0.0, p99 = 1.0, min = 0, max = 1, median = 0.0 | 302.863 | 98,49 % | `handoff for PHASE 2` |
| 39 | G1 candidate anomaly - candidate sentinel | `FLAG_DOCUMENT_6` | mode = 0; kich hoat boi: mode == min; p1 = 0.0, p99 = 1.0, min = 0, max = 1, median = 0.0 | 280.433 | 91,19 % | `handoff for PHASE 2` |
| 40 | G1 candidate anomaly - candidate sentinel | `FLAG_DOCUMENT_7` | mode = 0; kich hoat boi: mode == min; p1 = 0.0, p99 = 0.0, min = 0, max = 1, median = 0.0 | 307.452 | 99,98 % | `handoff for PHASE 2` |
| 41 | G1 candidate anomaly - candidate sentinel | `FLAG_DOCUMENT_8` | mode = 0; kich hoat boi: mode == min; p1 = 0.0, p99 = 1.0, min = 0, max = 1, median = 0.0 | 282.487 | 91,86 % | `handoff for PHASE 2` |
| 42 | G1 candidate anomaly - candidate sentinel | `FLAG_DOCUMENT_9` | mode = 0; kich hoat boi: mode == min; p1 = 0.0, p99 = 0.0, min = 0, max = 1, median = 0.0 | 306.313 | 99,61 % | `handoff for PHASE 2` |
| 43 | G1 candidate anomaly - candidate sentinel | `FLAG_EMAIL` | mode = 0; kich hoat boi: mode == min; p1 = 0.0, p99 = 1.0, min = 0, max = 1, median = 0.0 | 290.069 | 94,33 % | `handoff for PHASE 2` |
| 44 | G1 candidate anomaly - candidate sentinel | `FLAG_EMP_PHONE` | mode = 1; kich hoat boi: mode == max; p1 = 0.0, p99 = 1.0, min = 0, max = 1, median = 1.0 | 252.125 | 81,99 % | `handoff for PHASE 2` |
| 45 | G1 candidate anomaly - candidate sentinel | `FLAG_MOBIL` | mode = 1; kich hoat boi: mode == max; p1 = 1.0, p99 = 1.0, min = 0, max = 1, median = 1.0 | 307.510 | 100,00 % | `handoff for PHASE 2` |
| 46 | G1 candidate anomaly - candidate sentinel | `FLAG_PHONE` | mode = 0; kich hoat boi: mode == min; p1 = 0.0, p99 = 1.0, min = 0, max = 1, median = 0.0 | 221.080 | 71,89 % | `handoff for PHASE 2` |
| 47 | G1 candidate anomaly - candidate sentinel | `FLAG_WORK_PHONE` | mode = 0; kich hoat boi: mode == min; p1 = 0.0, p99 = 1.0, min = 0, max = 1, median = 0.0 | 246.203 | 80,06 % | `handoff for PHASE 2` |
| 48 | G1 candidate anomaly - candidate sentinel | `LANDAREA_AVG` | mode = 0.0; kich hoat boi: mode == min; p1 = 0.0, p99 = 0.3746, min = 0.0, max = 1.0, median = 0.0481 | 15.600 | 12,49 % | `handoff for PHASE 2` |
| 49 | G1 candidate anomaly - candidate sentinel | `LANDAREA_MEDI` | mode = 0.0; kich hoat boi: mode == min; p1 = 0.0, p99 = 0.3812800000000003, min = 0.0, max = 1.0, median = 0.0487 | 15.919 | 12,74 % | `handoff for PHASE 2` |
| 50 | G1 candidate anomaly - candidate sentinel | `LANDAREA_MODE` | mode = 0.0; kich hoat boi: mode == min; p1 = 0.0, p99 = 0.37888000000000177, min = 0.0, max = 1.0, median = 0.0458 | 17.453 | 13,97 % | `handoff for PHASE 2` |
| 51 | G1 candidate anomaly - candidate sentinel | `LIVE_CITY_NOT_WORK_CITY` | mode = 0; kich hoat boi: mode == min; p1 = 0.0, p99 = 1.0, min = 0, max = 1, median = 0.0 | 252.296 | 82,04 % | `handoff for PHASE 2` |
| 52 | G1 candidate anomaly - candidate sentinel | `LIVE_REGION_NOT_WORK_REGION` | mode = 0; kich hoat boi: mode == min; p1 = 0.0, p99 = 1.0, min = 0, max = 1, median = 0.0 | 295.008 | 95,93 % | `handoff for PHASE 2` |
| 53 | G1 candidate anomaly - candidate sentinel | `LIVINGAREA_AVG` | mode = 0.0; kich hoat boi: mode < p1, mode == min; p1 = 0.0022, p99 = 0.5509, min = 0.0, max = 1.0, median = 0.0745 | 284 | 0,19 % | `handoff for PHASE 2` |
| 54 | G1 candidate anomaly - candidate sentinel | `LIVINGAREA_MEDI` | mode = 0.0; kich hoat boi: mode < p1, mode == min; p1 = 0.0022, p99 = 0.558099999999997, min = 0.0, max = 1.0, median = 0.0749 | 299 | 0,20 % | `handoff for PHASE 2` |
| 55 | G1 candidate anomaly - candidate sentinel | `LIVINGAREA_MODE` | mode = 0.0; kich hoat boi: mode < p1, mode == min; p1 = 0.0019, p99 = 0.5616399999999994, min = 0.0, max = 1.0, median = 0.0731 | 444 | 0,29 % | `handoff for PHASE 2` |
| 56 | G1 candidate anomaly - candidate sentinel | `NONLIVINGAPARTMENTS_AVG` | mode = 0.0; kich hoat boi: mode == min; p1 = 0.0, p99 = 0.1081, min = 0.0, max = 1.0, median = 0.0 | 54.549 | 58,03 % | `handoff for PHASE 2` |
| 57 | G1 candidate anomaly - candidate sentinel | `NONLIVINGAPARTMENTS_MEDI` | mode = 0.0; kich hoat boi: mode == min; p1 = 0.0, p99 = 0.1048, min = 0.0, max = 1.0, median = 0.0 | 56.097 | 59,68 % | `handoff for PHASE 2` |
| 58 | G1 candidate anomaly - candidate sentinel | `NONLIVINGAPARTMENTS_MODE` | mode = 0.0; kich hoat boi: mode == min; p1 = 0.0, p99 = 0.0973, min = 0.0, max = 1.0, median = 0.0 | 59.255 | 63,04 % | `handoff for PHASE 2` |
| 59 | G1 candidate anomaly - candidate sentinel | `NONLIVINGAREA_AVG` | mode = 0.0; kich hoat boi: mode == min; p1 = 0.0, p99 = 0.3165, min = 0.0, max = 1.0, median = 0.0036 | 58.735 | 42,61 % | `handoff for PHASE 2` |
| 60 | G1 candidate anomaly - candidate sentinel | `NONLIVINGAREA_MEDI` | mode = 0.0; kich hoat boi: mode == min; p1 = 0.0, p99 = 0.3212720000000001, min = 0.0, max = 1.0, median = 0.0031 | 60.954 | 44,22 % | `handoff for PHASE 2` |
| 61 | G1 candidate anomaly - candidate sentinel | `NONLIVINGAREA_MODE` | mode = 0.0; kich hoat boi: mode == min; p1 = 0.0, p99 = 0.3221, min = 0.0, max = 1.0, median = 0.0011 | 67.126 | 48,70 % | `handoff for PHASE 2` |
| 62 | G1 candidate anomaly - candidate sentinel | `OBS_30_CNT_SOCIAL_CIRCLE` | mode = 0.0; kich hoat boi: mode == min; p1 = 0.0, p99 = 10.0, min = 0.0, max = 348.0, median = 0.0 | 163.910 | 53,48 % | `handoff for PHASE 2` |
| 63 | G1 candidate anomaly - candidate sentinel | `OBS_60_CNT_SOCIAL_CIRCLE` | mode = 0.0; kich hoat boi: mode == min; p1 = 0.0, p99 = 10.0, min = 0.0, max = 344.0, median = 0.0 | 164.666 | 53,73 % | `handoff for PHASE 2` |
| 64 | G1 candidate anomaly - candidate sentinel | `REG_CITY_NOT_LIVE_CITY` | mode = 0; kich hoat boi: mode == min; p1 = 0.0, p99 = 1.0, min = 0, max = 1, median = 0.0 | 283.472 | 92,18 % | `handoff for PHASE 2` |
| 65 | G1 candidate anomaly - candidate sentinel | `REG_CITY_NOT_WORK_CITY` | mode = 0; kich hoat boi: mode == min; p1 = 0.0, p99 = 1.0, min = 0, max = 1, median = 0.0 | 236.644 | 76,95 % | `handoff for PHASE 2` |
| 66 | G1 candidate anomaly - candidate sentinel | `REG_REGION_NOT_LIVE_REGION` | mode = 0; kich hoat boi: mode == min; p1 = 0.0, p99 = 1.0, min = 0, max = 1, median = 0.0 | 302.854 | 98,49 % | `handoff for PHASE 2` |
| 67 | G1 candidate anomaly - candidate sentinel | `REG_REGION_NOT_WORK_REGION` | mode = 0; kich hoat boi: mode == min; p1 = 0.0, p99 = 1.0, min = 0, max = 1, median = 0.0 | 291.899 | 94,92 % | `handoff for PHASE 2` |
| 68 | G1 candidate anomaly - candidate sentinel | `TOTALAREA_MODE` | mode = 0.0; kich hoat boi: mode < p1, mode == min; p1 = 0.0016, p99 = 0.5258, min = 0.0, max = 1.0, median = 0.0688 | 582 | 0,37 % | `handoff for PHASE 2` |
| 69 | G2 observed anomaly - co gia tri am | `DAYS_BIRTH` | min = -25229; mo ta chinh thuc: Client's age in days at the time of application | 307.511 | 100,00 % | `handoff for STEP 1.6 va PHASE 2` |
| 70 | G2 observed anomaly - co gia tri am | `DAYS_EMPLOYED` | min = -17912; mo ta chinh thuc: How many days before the application the person started current employment | 252.135 | 81,99 % | `handoff for STEP 1.6 va PHASE 2` |
| 71 | G2 observed anomaly - co gia tri am | `DAYS_ID_PUBLISH` | min = -7197; mo ta chinh thuc: How many days before the application did client change the identity document with which he applied for the loan | 307.495 | 99,99 % | `handoff for STEP 1.6 va PHASE 2` |
| 72 | G2 observed anomaly - co gia tri am | `DAYS_LAST_PHONE_CHANGE` | min = -4292.0; mo ta chinh thuc: How many days before application did client change phone | 269.838 | 87,75 % | `handoff for STEP 1.6 va PHASE 2` |
| 73 | G2 observed anomaly - co gia tri am | `DAYS_REGISTRATION` | min = -24672.0; mo ta chinh thuc: How many days before the application did client change his registration | 307.431 | 99,97 % | `handoff for STEP 1.6 va PHASE 2` |
| 74 | G3 observed anomaly - ty le gia tri 0 cao | `FLAG_DOCUMENT_12` | ty le 0 = 0.999993; mo ta: Did client provide document 12 | 307.509 | 100,00 % | `handoff for PHASE 2` |
| 75 | G3 observed anomaly - ty le gia tri 0 cao | `FLAG_DOCUMENT_10` | ty le 0 = 0.999977; mo ta: Did client provide document 10 | 307.504 | 100,00 % | `handoff for PHASE 2` |
| 76 | G3 observed anomaly - ty le gia tri 0 cao | `FLAG_DOCUMENT_2` | ty le 0 = 0.999958; mo ta: Did client provide document 2 | 307.498 | 100,00 % | `handoff for PHASE 2` |
| 77 | G3 observed anomaly - ty le gia tri 0 cao | `FLAG_DOCUMENT_4` | ty le 0 = 0.999919; mo ta: Did client provide document 4 | 307.486 | 99,99 % | `handoff for PHASE 2` |
| 78 | G3 observed anomaly - ty le gia tri 0 cao | `FLAG_DOCUMENT_7` | ty le 0 = 0.999808; mo ta: Did client provide document 7 | 307.452 | 99,98 % | `handoff for PHASE 2` |
| 79 | G3 observed anomaly - ty le gia tri 0 cao | `FLAG_DOCUMENT_17` | ty le 0 = 0.999733; mo ta: Did client provide document 17 | 307.429 | 99,97 % | `handoff for PHASE 2` |
| 80 | G3 observed anomaly - ty le gia tri 0 cao | `FLAG_DOCUMENT_21` | ty le 0 = 0.999665; mo ta: Did client provide document 21 | 307.408 | 99,97 % | `handoff for PHASE 2` |
| 81 | G3 observed anomaly - ty le gia tri 0 cao | `FLAG_DOCUMENT_20` | ty le 0 = 0.999493; mo ta: Did client provide document 20 | 307.355 | 99,95 % | `handoff for PHASE 2` |
| 82 | G3 observed anomaly - ty le gia tri 0 cao | `FLAG_DOCUMENT_19` | ty le 0 = 0.999405; mo ta: Did client provide document 19 | 307.328 | 99,94 % | `handoff for PHASE 2` |
| 83 | G3 observed anomaly - ty le gia tri 0 cao | `FLAG_DOCUMENT_15` | ty le 0 = 0.998790; mo ta: Did client provide document 15 | 307.139 | 99,88 % | `handoff for PHASE 2` |
| 84 | G3 observed anomaly - ty le gia tri 0 cao | `FLAG_DOCUMENT_14` | ty le 0 = 0.997064; mo ta: Did client provide document 14 | 306.608 | 99,71 % | `handoff for PHASE 2` |
| 85 | G3 observed anomaly - ty le gia tri 0 cao | `FLAG_DOCUMENT_13` | ty le 0 = 0.996475; mo ta: Did client provide document 13 | 306.427 | 99,65 % | `handoff for PHASE 2` |
| 86 | G3 observed anomaly - ty le gia tri 0 cao | `FLAG_DOCUMENT_9` | ty le 0 = 0.996104; mo ta: Did client provide document 9 | 306.313 | 99,61 % | `handoff for PHASE 2` |
| 87 | G3 observed anomaly - ty le gia tri 0 cao | `FLAG_DOCUMENT_11` | ty le 0 = 0.996088; mo ta: Did client provide document 11 | 306.308 | 99,61 % | `handoff for PHASE 2` |
| 88 | G3 observed anomaly - ty le gia tri 0 cao | `AMT_REQ_CREDIT_BUREAU_DAY` | ty le 0 = 0.994402; mo ta: Number of enquiries to Credit Bureau about the client one day before application (excluding one hour before application) | 264.503 | 99,44 % | `handoff for PHASE 2` |
| 89 | G3 observed anomaly - ty le gia tri 0 cao | `AMT_REQ_CREDIT_BUREAU_HOUR` | ty le 0 = 0.993887; mo ta: Number of enquiries to Credit Bureau about the client one hour before application | 264.366 | 99,39 % | `handoff for PHASE 2` |
| 90 | G3 observed anomaly - ty le gia tri 0 cao | `FLAG_DOCUMENT_18` | ty le 0 = 0.991870; mo ta: Did client provide document 18 | 305.011 | 99,19 % | `handoff for PHASE 2` |
| 91 | G3 observed anomaly - ty le gia tri 0 cao | `FLAG_DOCUMENT_16` | ty le 0 = 0.990072; mo ta: Did client provide document 16 | 304.458 | 99,01 % | `handoff for PHASE 2` |
| 92 | G3 observed anomaly - ty le gia tri 0 cao | `FLAG_DOCUMENT_5` | ty le 0 = 0.984885; mo ta: Did client provide document 5 | 302.863 | 98,49 % | `handoff for PHASE 2` |
| 93 | G3 observed anomaly - ty le gia tri 0 cao | `REG_REGION_NOT_LIVE_REGION` | ty le 0 = 0.984856; mo ta: Flag if client's permanent address does not match contact address (1=different, 0=same, at region level) | 302.854 | 98,49 % | `handoff for PHASE 2` |
| 94 | G4 candidate anomaly - hang muc lech voi mo ta | `CODE_GENDER` | hang muc 'M': khong xuat hien trong mo ta chinh thuc | 105.059 | 34,16 % | `handoff for PHASE 2` |
| 95 | G4 candidate anomaly - hang muc lech voi mo ta | `CODE_GENDER` | hang muc 'XNA': khop token can quet; khong xuat hien trong mo ta chinh thuc | 4 | 0,00 % | `handoff for PHASE 2` |
| 96 | G4 candidate anomaly - hang muc lech voi mo ta | `EMERGENCYSTATE_MODE` | hang muc 'Yes': khong xuat hien trong mo ta chinh thuc | 2.328 | 0,76 % | `handoff for PHASE 2` |
| 97 | G4 candidate anomaly - hang muc lech voi mo ta | `FLAG_OWN_CAR` | hang muc 'Y': khong xuat hien trong mo ta chinh thuc | 104.587 | 34,01 % | `handoff for PHASE 2` |
| 98 | G4 candidate anomaly - hang muc lech voi mo ta | `FLAG_OWN_REALTY` | hang muc 'Y': khong xuat hien trong mo ta chinh thuc | 213.312 | 69,37 % | `handoff for PHASE 2` |
| 99 | G4 candidate anomaly - hang muc lech voi mo ta | `FONDKAPREMONT_MODE` | hang muc 'reg oper account': khong xuat hien trong mo ta chinh thuc | 73.830 | 24,01 % | `handoff for PHASE 2` |
| 100 | G4 candidate anomaly - hang muc lech voi mo ta | `FONDKAPREMONT_MODE` | hang muc 'reg oper spec account': khong xuat hien trong mo ta chinh thuc | 12.080 | 3,93 % | `handoff for PHASE 2` |
| 101 | G4 candidate anomaly - hang muc lech voi mo ta | `FONDKAPREMONT_MODE` | hang muc 'not specified': khong xuat hien trong mo ta chinh thuc | 5.687 | 1,85 % | `handoff for PHASE 2` |
| 102 | G4 candidate anomaly - hang muc lech voi mo ta | `FONDKAPREMONT_MODE` | hang muc 'org spec account': khong xuat hien trong mo ta chinh thuc | 5.619 | 1,83 % | `handoff for PHASE 2` |
| 103 | G4 candidate anomaly - hang muc lech voi mo ta | `HOUSETYPE_MODE` | hang muc 'block of flats': khong xuat hien trong mo ta chinh thuc | 150.503 | 48,94 % | `handoff for PHASE 2` |
| 104 | G4 candidate anomaly - hang muc lech voi mo ta | `HOUSETYPE_MODE` | hang muc 'specific housing': khong xuat hien trong mo ta chinh thuc | 1.499 | 0,49 % | `handoff for PHASE 2` |
| 105 | G4 candidate anomaly - hang muc lech voi mo ta | `HOUSETYPE_MODE` | hang muc 'terraced house': khong xuat hien trong mo ta chinh thuc | 1.212 | 0,39 % | `handoff for PHASE 2` |
| 106 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_CONTRACT_TYPE` | hang muc 'Cash loans': khong xuat hien trong mo ta chinh thuc | 278.232 | 90,48 % | `handoff for PHASE 2` |
| 107 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_CONTRACT_TYPE` | hang muc 'Revolving loans': khong xuat hien trong mo ta chinh thuc | 29.279 | 9,52 % | `handoff for PHASE 2` |
| 108 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_EDUCATION_TYPE` | hang muc 'Secondary / secondary special': khong xuat hien trong mo ta chinh thuc | 218.391 | 71,02 % | `handoff for PHASE 2` |
| 109 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_EDUCATION_TYPE` | hang muc 'Higher education': khong xuat hien trong mo ta chinh thuc | 74.863 | 24,34 % | `handoff for PHASE 2` |
| 110 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_EDUCATION_TYPE` | hang muc 'Incomplete higher': khong xuat hien trong mo ta chinh thuc | 10.277 | 3,34 % | `handoff for PHASE 2` |
| 111 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_EDUCATION_TYPE` | hang muc 'Lower secondary': khong xuat hien trong mo ta chinh thuc | 3.816 | 1,24 % | `handoff for PHASE 2` |
| 112 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_EDUCATION_TYPE` | hang muc 'Academic degree': khong xuat hien trong mo ta chinh thuc | 164 | 0,05 % | `handoff for PHASE 2` |
| 113 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_FAMILY_STATUS` | hang muc 'Married': khong xuat hien trong mo ta chinh thuc | 196.432 | 63,88 % | `handoff for PHASE 2` |
| 114 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_FAMILY_STATUS` | hang muc 'Single / not married': khong xuat hien trong mo ta chinh thuc | 45.444 | 14,78 % | `handoff for PHASE 2` |
| 115 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_FAMILY_STATUS` | hang muc 'Civil marriage': khong xuat hien trong mo ta chinh thuc | 29.775 | 9,68 % | `handoff for PHASE 2` |
| 116 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_FAMILY_STATUS` | hang muc 'Separated': khong xuat hien trong mo ta chinh thuc | 19.770 | 6,43 % | `handoff for PHASE 2` |
| 117 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_FAMILY_STATUS` | hang muc 'Widow': khong xuat hien trong mo ta chinh thuc | 16.088 | 5,23 % | `handoff for PHASE 2` |
| 118 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_FAMILY_STATUS` | hang muc 'Unknown': khop token can quet; khong xuat hien trong mo ta chinh thuc | 2 | 0,00 % | `handoff for PHASE 2` |
| 119 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_HOUSING_TYPE` | hang muc 'House / apartment': khong xuat hien trong mo ta chinh thuc | 272.868 | 88,73 % | `handoff for PHASE 2` |
| 120 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_HOUSING_TYPE` | hang muc 'Municipal apartment': khong xuat hien trong mo ta chinh thuc | 11.183 | 3,64 % | `handoff for PHASE 2` |
| 121 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_HOUSING_TYPE` | hang muc 'Rented apartment': khong xuat hien trong mo ta chinh thuc | 4.881 | 1,59 % | `handoff for PHASE 2` |
| 122 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_HOUSING_TYPE` | hang muc 'Office apartment': khong xuat hien trong mo ta chinh thuc | 2.617 | 0,85 % | `handoff for PHASE 2` |
| 123 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_HOUSING_TYPE` | hang muc 'Co-op apartment': khong xuat hien trong mo ta chinh thuc | 1.122 | 0,36 % | `handoff for PHASE 2` |
| 124 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_INCOME_TYPE` | hang muc 'Commercial associate': khong xuat hien trong mo ta chinh thuc | 71.617 | 23,29 % | `handoff for PHASE 2` |
| 125 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_INCOME_TYPE` | hang muc 'Pensioner': khong xuat hien trong mo ta chinh thuc | 55.362 | 18,00 % | `handoff for PHASE 2` |
| 126 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_INCOME_TYPE` | hang muc 'State servant': khong xuat hien trong mo ta chinh thuc | 21.703 | 7,06 % | `handoff for PHASE 2` |
| 127 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_INCOME_TYPE` | hang muc 'Unemployed': khong xuat hien trong mo ta chinh thuc | 22 | 0,01 % | `handoff for PHASE 2` |
| 128 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_INCOME_TYPE` | hang muc 'Student': khong xuat hien trong mo ta chinh thuc | 18 | 0,01 % | `handoff for PHASE 2` |
| 129 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_TYPE_SUITE` | hang muc 'Unaccompanied': khong xuat hien trong mo ta chinh thuc | 248.526 | 80,82 % | `handoff for PHASE 2` |
| 130 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_TYPE_SUITE` | hang muc 'Family': khong xuat hien trong mo ta chinh thuc | 40.149 | 13,06 % | `handoff for PHASE 2` |
| 131 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_TYPE_SUITE` | hang muc 'Spouse, partner': khong xuat hien trong mo ta chinh thuc | 11.370 | 3,70 % | `handoff for PHASE 2` |
| 132 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_TYPE_SUITE` | hang muc 'Children': khong xuat hien trong mo ta chinh thuc | 3.267 | 1,06 % | `handoff for PHASE 2` |
| 133 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_TYPE_SUITE` | hang muc 'Other_B': khong xuat hien trong mo ta chinh thuc | 1.770 | 0,58 % | `handoff for PHASE 2` |
| 134 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_TYPE_SUITE` | hang muc 'Other_A': khong xuat hien trong mo ta chinh thuc | 866 | 0,28 % | `handoff for PHASE 2` |
| 135 | G4 candidate anomaly - hang muc lech voi mo ta | `NAME_TYPE_SUITE` | hang muc 'Group of people': khong xuat hien trong mo ta chinh thuc | 271 | 0,09 % | `handoff for PHASE 2` |
| 136 | G4 candidate anomaly - hang muc lech voi mo ta | `OCCUPATION_TYPE` | hang muc 'Laborers': khong xuat hien trong mo ta chinh thuc | 55.186 | 17,95 % | `handoff for PHASE 2` |
| 137 | G4 candidate anomaly - hang muc lech voi mo ta | `OCCUPATION_TYPE` | hang muc 'Sales staff': khong xuat hien trong mo ta chinh thuc | 32.102 | 10,44 % | `handoff for PHASE 2` |
| 138 | G4 candidate anomaly - hang muc lech voi mo ta | `OCCUPATION_TYPE` | hang muc 'Core staff': khong xuat hien trong mo ta chinh thuc | 27.570 | 8,97 % | `handoff for PHASE 2` |
| 139 | G4 candidate anomaly - hang muc lech voi mo ta | `OCCUPATION_TYPE` | hang muc 'Managers': khong xuat hien trong mo ta chinh thuc | 21.371 | 6,95 % | `handoff for PHASE 2` |
| 140 | G4 candidate anomaly - hang muc lech voi mo ta | `OCCUPATION_TYPE` | hang muc 'Drivers': khong xuat hien trong mo ta chinh thuc | 18.603 | 6,05 % | `handoff for PHASE 2` |
| 141 | G4 candidate anomaly - hang muc lech voi mo ta | `OCCUPATION_TYPE` | hang muc 'High skill tech staff': khong xuat hien trong mo ta chinh thuc | 11.380 | 3,70 % | `handoff for PHASE 2` |
| 142 | G4 candidate anomaly - hang muc lech voi mo ta | `OCCUPATION_TYPE` | hang muc 'Accountants': khong xuat hien trong mo ta chinh thuc | 9.813 | 3,19 % | `handoff for PHASE 2` |
| 143 | G4 candidate anomaly - hang muc lech voi mo ta | `OCCUPATION_TYPE` | hang muc 'Medicine staff': khong xuat hien trong mo ta chinh thuc | 8.537 | 2,78 % | `handoff for PHASE 2` |
| 144 | G4 candidate anomaly - hang muc lech voi mo ta | `OCCUPATION_TYPE` | hang muc 'Security staff': khong xuat hien trong mo ta chinh thuc | 6.721 | 2,19 % | `handoff for PHASE 2` |
| 145 | G4 candidate anomaly - hang muc lech voi mo ta | `OCCUPATION_TYPE` | hang muc 'Cooking staff': khong xuat hien trong mo ta chinh thuc | 5.946 | 1,93 % | `handoff for PHASE 2` |
| 146 | G4 candidate anomaly - hang muc lech voi mo ta | `OCCUPATION_TYPE` | hang muc 'Cleaning staff': khong xuat hien trong mo ta chinh thuc | 4.653 | 1,51 % | `handoff for PHASE 2` |
| 147 | G4 candidate anomaly - hang muc lech voi mo ta | `OCCUPATION_TYPE` | hang muc 'Private service staff': khong xuat hien trong mo ta chinh thuc | 2.652 | 0,86 % | `handoff for PHASE 2` |
| 148 | G4 candidate anomaly - hang muc lech voi mo ta | `OCCUPATION_TYPE` | hang muc 'Low-skill Laborers': khong xuat hien trong mo ta chinh thuc | 2.093 | 0,68 % | `handoff for PHASE 2` |
| 149 | G4 candidate anomaly - hang muc lech voi mo ta | `OCCUPATION_TYPE` | hang muc 'Waiters/barmen staff': khong xuat hien trong mo ta chinh thuc | 1.348 | 0,44 % | `handoff for PHASE 2` |
| 150 | G4 candidate anomaly - hang muc lech voi mo ta | `OCCUPATION_TYPE` | hang muc 'Secretaries': khong xuat hien trong mo ta chinh thuc | 1.305 | 0,42 % | `handoff for PHASE 2` |
| 151 | G4 candidate anomaly - hang muc lech voi mo ta | `OCCUPATION_TYPE` | hang muc 'Realty agents': khong xuat hien trong mo ta chinh thuc | 751 | 0,24 % | `handoff for PHASE 2` |
| 152 | G4 candidate anomaly - hang muc lech voi mo ta | `OCCUPATION_TYPE` | hang muc 'HR staff': khong xuat hien trong mo ta chinh thuc | 563 | 0,18 % | `handoff for PHASE 2` |
| 153 | G4 candidate anomaly - hang muc lech voi mo ta | `OCCUPATION_TYPE` | hang muc 'IT staff': khong xuat hien trong mo ta chinh thuc | 526 | 0,17 % | `handoff for PHASE 2` |
| 154 | G4 candidate anomaly - hang muc lech voi mo ta | `ORGANIZATION_TYPE` | hang muc 'Business Entity Type 3': khong xuat hien trong mo ta chinh thuc | 67.992 | 22,11 % | `handoff for PHASE 2` |
| 155 | G4 candidate anomaly - hang muc lech voi mo ta | `ORGANIZATION_TYPE` | hang muc 'XNA': khop token can quet; khong xuat hien trong mo ta chinh thuc | 55.374 | 18,01 % | `handoff for PHASE 2` |
| 156 | G4 candidate anomaly - hang muc lech voi mo ta | `ORGANIZATION_TYPE` | hang muc 'Self-employed': khong xuat hien trong mo ta chinh thuc | 38.412 | 12,49 % | `handoff for PHASE 2` |
| 157 | G4 candidate anomaly - hang muc lech voi mo ta | `ORGANIZATION_TYPE` | hang muc 'Other': khop token can quet; khong xuat hien trong mo ta chinh thuc | 16.683 | 5,43 % | `handoff for PHASE 2` |
| 158 | G4 candidate anomaly - hang muc lech voi mo ta | `ORGANIZATION_TYPE` | hang muc 'Medicine': khong xuat hien trong mo ta chinh thuc | 11.193 | 3,64 % | `handoff for PHASE 2` |
| 159 | G4 candidate anomaly - hang muc lech voi mo ta | `ORGANIZATION_TYPE` | hang muc 'Business Entity Type 2': khong xuat hien trong mo ta chinh thuc | 10.553 | 3,43 % | `handoff for PHASE 2` |
| 160 | G4 candidate anomaly - hang muc lech voi mo ta | `ORGANIZATION_TYPE` | hang muc 'Government': khong xuat hien trong mo ta chinh thuc | 10.404 | 3,38 % | `handoff for PHASE 2` |
| 161 | G4 candidate anomaly - hang muc lech voi mo ta | `ORGANIZATION_TYPE` | hang muc 'School': khong xuat hien trong mo ta chinh thuc | 8.893 | 2,89 % | `handoff for PHASE 2` |
| 162 | G4 candidate anomaly - hang muc lech voi mo ta | `ORGANIZATION_TYPE` | hang muc 'Trade: type 7': khong xuat hien trong mo ta chinh thuc | 7.831 | 2,55 % | `handoff for PHASE 2` |
| 163 | G4 candidate anomaly - hang muc lech voi mo ta | `ORGANIZATION_TYPE` | hang muc 'Kindergarten': khong xuat hien trong mo ta chinh thuc | 6.880 | 2,24 % | `handoff for PHASE 2` |
| 164 | G4 candidate anomaly - hang muc lech voi mo ta | `ORGANIZATION_TYPE` | hang muc 'Construction': khong xuat hien trong mo ta chinh thuc | 6.721 | 2,19 % | `handoff for PHASE 2` |
| 165 | G4 candidate anomaly - hang muc lech voi mo ta | `ORGANIZATION_TYPE` | hang muc 'Business Entity Type 1': khong xuat hien trong mo ta chinh thuc | 5.984 | 1,95 % | `handoff for PHASE 2` |
| 166 | G4 candidate anomaly - hang muc lech voi mo ta | `ORGANIZATION_TYPE` | hang muc 'Transport: type 4': khong xuat hien trong mo ta chinh thuc | 5.398 | 1,76 % | `handoff for PHASE 2` |
| 167 | G4 candidate anomaly - hang muc lech voi mo ta | `ORGANIZATION_TYPE` | hang muc 'Trade: type 3': khong xuat hien trong mo ta chinh thuc | 3.492 | 1,14 % | `handoff for PHASE 2` |
| 168 | G4 candidate anomaly - hang muc lech voi mo ta | `ORGANIZATION_TYPE` | hang muc 'Industry: type 9': khong xuat hien trong mo ta chinh thuc | 3.368 | 1,10 % | `handoff for PHASE 2` |
| 169 | G4 candidate anomaly - hang muc lech voi mo ta | `ORGANIZATION_TYPE` | hang muc 'Industry: type 3': khong xuat hien trong mo ta chinh thuc | 3.278 | 1,07 % | `handoff for PHASE 2` |
| 170 | G4 candidate anomaly - hang muc lech voi mo ta | `ORGANIZATION_TYPE` | hang muc 'Security': khong xuat hien trong mo ta chinh thuc | 3.247 | 1,06 % | `handoff for PHASE 2` |
| 171 | G4 candidate anomaly - hang muc lech voi mo ta | `ORGANIZATION_TYPE` | hang muc 'Housing': khong xuat hien trong mo ta chinh thuc | 2.958 | 0,96 % | `handoff for PHASE 2` |
| 172 | G4 candidate anomaly - hang muc lech voi mo ta | `ORGANIZATION_TYPE` | hang muc 'Industry: type 11': khong xuat hien trong mo ta chinh thuc | 2.704 | 0,88 % | `handoff for PHASE 2` |
| 173 | G4 candidate anomaly - hang muc lech voi mo ta | `ORGANIZATION_TYPE` | hang muc 'Military': khong xuat hien trong mo ta chinh thuc | 2.634 | 0,86 % | `handoff for PHASE 2` |
| 174 | G4 candidate anomaly - hang muc lech voi mo ta | `WALLSMATERIAL_MODE` | hang muc 'Panel': khong xuat hien trong mo ta chinh thuc | 66.040 | 21,48 % | `handoff for PHASE 2` |
| 175 | G4 candidate anomaly - hang muc lech voi mo ta | `WALLSMATERIAL_MODE` | hang muc 'Stone, brick': khong xuat hien trong mo ta chinh thuc | 64.815 | 21,08 % | `handoff for PHASE 2` |
| 176 | G4 candidate anomaly - hang muc lech voi mo ta | `WALLSMATERIAL_MODE` | hang muc 'Block': khong xuat hien trong mo ta chinh thuc | 9.253 | 3,01 % | `handoff for PHASE 2` |
| 177 | G4 candidate anomaly - hang muc lech voi mo ta | `WALLSMATERIAL_MODE` | hang muc 'Wooden': khong xuat hien trong mo ta chinh thuc | 5.362 | 1,74 % | `handoff for PHASE 2` |
| 178 | G4 candidate anomaly - hang muc lech voi mo ta | `WALLSMATERIAL_MODE` | hang muc 'Mixed': khong xuat hien trong mo ta chinh thuc | 2.296 | 0,75 % | `handoff for PHASE 2` |
| 179 | G4 candidate anomaly - hang muc lech voi mo ta | `WALLSMATERIAL_MODE` | hang muc 'Monolithic': khong xuat hien trong mo ta chinh thuc | 1.779 | 0,58 % | `handoff for PHASE 2` |
| 180 | G4 candidate anomaly - hang muc lech voi mo ta | `WALLSMATERIAL_MODE` | hang muc 'Others': khong xuat hien trong mo ta chinh thuc | 1.625 | 0,53 % | `handoff for PHASE 2` |
| 181 | G4 candidate anomaly - hang muc lech voi mo ta | `WEEKDAY_APPR_PROCESS_START` | hang muc 'TUESDAY': khong xuat hien trong mo ta chinh thuc | 53.901 | 17,53 % | `handoff for PHASE 2` |
| 182 | G4 candidate anomaly - hang muc lech voi mo ta | `WEEKDAY_APPR_PROCESS_START` | hang muc 'WEDNESDAY': khong xuat hien trong mo ta chinh thuc | 51.934 | 16,89 % | `handoff for PHASE 2` |
| 183 | G4 candidate anomaly - hang muc lech voi mo ta | `WEEKDAY_APPR_PROCESS_START` | hang muc 'MONDAY': khong xuat hien trong mo ta chinh thuc | 50.714 | 16,49 % | `handoff for PHASE 2` |
| 184 | G4 candidate anomaly - hang muc lech voi mo ta | `WEEKDAY_APPR_PROCESS_START` | hang muc 'THURSDAY': khong xuat hien trong mo ta chinh thuc | 50.591 | 16,45 % | `handoff for PHASE 2` |
| 185 | G4 candidate anomaly - hang muc lech voi mo ta | `WEEKDAY_APPR_PROCESS_START` | hang muc 'FRIDAY': khong xuat hien trong mo ta chinh thuc | 50.338 | 16,37 % | `handoff for PHASE 2` |
| 186 | G4 candidate anomaly - hang muc lech voi mo ta | `WEEKDAY_APPR_PROCESS_START` | hang muc 'SATURDAY': khong xuat hien trong mo ta chinh thuc | 33.852 | 11,01 % | `handoff for PHASE 2` |
| 187 | G4 candidate anomaly - hang muc lech voi mo ta | `WEEKDAY_APPR_PROCESS_START` | hang muc 'SUNDAY': khong xuat hien trong mo ta chinh thuc | 16.181 | 5,26 % | `handoff for PHASE 2` |

**G4 — khả năng dương tính giả.** Nhánh *"hạng mục không xuất hiện trong mô tả chính thức"*
sinh ra nhiều finding, vì mô tả chính thức của Home Credit thường nêu ý nghĩa cột mà **không**
liệt kê tập giá trị. Một hạng mục vắng mặt trong mô tả **không đủ** để kết luận hạng mục đó
sai. Đây là bằng chứng sàng lọc để PHASE 2 đọc, không phải danh sách lỗi.

**G8.** KHONG AP DUNG trong lan chay nay: tu dien chinh thuc khong khai bao quan he cong/tru giua cac cot duoi dang may doc duoc, nen khong co quan he nao de kiem. Kiem thu cong duoc ban giao cho PHASE 2.

## H. Liên hệ mô tả với biến mục tiêu

> ### `DESCRIPTIVE ONLY — NON-PARAMETER`
>
> | # | Cấm lệnh |
> |---|---|
> | 1 | **ASSOCIATION != LEAKAGE.** Bad rate cao ở một hạng mục **không** là bằng chứng rò rỉ. Bằng chứng rò rỉ thuộc **STEP 1.7** |
> | 2 | Không dùng bảng nào ở đây để **loại feature**, **xếp hạng feature để chọn**, hay **đề xuất giữ / bỏ** |
> | 3 | **Không WOE. Không IV. Không feature Gini. Không mutual information cho selection** |
> | 4 | Ranh giới bin là **phân vị của dữ liệu**, và **không** được tái sử dụng làm ranh giới binning ở PHASE 2 |
> | 5 | Mọi bảng ở mục này mang nhãn **`DESCRIPTIVE ONLY — NON-PARAMETER`** |
> | 6 | Mọi bảng tính trên **toàn bộ `application_train`**, tức đã bao gồm phần sẽ thành Holdout |
>
> Không diễn giải association thành quan hệ nhân quả.

**Bad rate nền của toàn bảng: 8,0729 %.**

### H.1. Bad rate theo hạng mục — năm cột của figure cố định

`DESCRIPTIVE ONLY — NON-PARAMETER` · tính trên toàn bộ `application_train`

**`NAME_CONTRACT_TYPE`**

| Hạng mục | Mẫu số | Lớp 1 | Bad rate |
|---|---:|---:|---:|
| Cash loans | 278.232 | 23.221 | 8,35 % |
| Revolving loans | 29.279 | 1.604 | 5,48 % |

**`CODE_GENDER`** — **fairness-only, không phải model feature**

| Hạng mục | Mẫu số | Lớp 1 | Bad rate |
|---|---:|---:|---:|
| F | 202.448 | 14.170 | 7,00 % |
| M | 105.059 | 10.655 | 10,14 % |
| XNA | 4 | 0 | 0,00 % |

**`NAME_EDUCATION_TYPE`**

| Hạng mục | Mẫu số | Lớp 1 | Bad rate |
|---|---:|---:|---:|
| Secondary / secondary special | 218.391 | 19.524 | 8,94 % |
| Higher education | 74.863 | 4.009 | 5,36 % |
| Incomplete higher | 10.277 | 872 | 8,48 % |
| Lower secondary | 3.816 | 417 | 10,93 % |
| Academic degree | 164 | 3 | 1,83 % |

**`NAME_FAMILY_STATUS`**

| Hạng mục | Mẫu số | Lớp 1 | Bad rate |
|---|---:|---:|---:|
| Married | 196.432 | 14.850 | 7,56 % |
| Single / not married | 45.444 | 4.457 | 9,81 % |
| Civil marriage | 29.775 | 2.961 | 9,94 % |
| Separated | 19.770 | 1.620 | 8,19 % |
| Widow | 16.088 | 937 | 5,82 % |
| Unknown | 2 | 0 | 0,00 % |

**`NAME_INCOME_TYPE`**

| Hạng mục | Mẫu số | Lớp 1 | Bad rate |
|---|---:|---:|---:|
| Working | 158.774 | 15.224 | 9,59 % |
| Commercial associate | 71.617 | 5.360 | 7,48 % |
| Pensioner | 55.362 | 2.982 | 5,39 % |
| State servant | 21.703 | 1.249 | 5,75 % |
| Unemployed | 22 | 8 | 36,36 % |
| Student | 18 | 0 | 0,00 % |
| Businessman | 10 | 0 | 0,00 % |
| Maternity leave | 5 | 2 | 40,00 % |

Bảng cho toàn bộ cột dtype `object` ở [phụ lục §P4](#p4-bad-rate-theo-hạng-mục--toàn-bộ-cột-object).

![Bad rate theo hạng mục](evidence/01-khao-sat-application-train/figures/11-bad-rate-categorical.png)

### H.2. Bad rate theo bin phân vi — 10 bin

`DESCRIPTIVE ONLY — NON-PARAMETER` · tính trên toàn bộ `application_train`

Ranh giới bin là **phân vị của chính cột**, chia thành 10 phần. Con số
`10` là **tham số hiển thị của bảng này**, không phải thiết kế binning của dự án.

**`AMT_INCOME_TOTAL`**

| Bin | Cận dưới | Cận trên | Mẫu số | Lớp 1 | Bad rate |
|---:|---:|---:|---:|---:|---:|
| 1 | 25650,00 | 81000,00 | 33.391 | 2.735 | 8,19 % |
| 2 | 81000,00 | 99000,00 | 30.280 | 2.490 | 8,22 % |
| 3 | 99000,00 | 112500,00 | 36.907 | 3.218 | 8,72 % |
| 4 | 112500,00 | 135000,00 | 48.849 | 4.147 | 8,49 % |
| 5 | 135000,00 | 147150,00 | 4.333 | 390 | 9,00 % |
| 6 | 147150,00 | 162000,00 | 31.120 | 2.689 | 8,64 % |
| 7 | 162000,00 | 180000,00 | 30.704 | 2.586 | 8,42 % |
| 8 | 180000,00 | 225000,00 | 44.809 | 3.498 | 7,81 % |
| 9 | 225000,00 | 270000,00 | 19.957 | 1.405 | 7,04 % |
| 10 | 270000,00 | 117000000,00 | 27.161 | 1.667 | 6,14 % |

**`AMT_CREDIT`**

| Bin | Cận dưới | Cận trên | Mẫu số | Lớp 1 | Bad rate |
|---:|---:|---:|---:|---:|---:|
| 1 | 45000,00 | 180000,00 | 33.204 | 2.232 | 6,72 % |
| 2 | 180000,00 | 254700,00 | 31.721 | 2.467 | 7,78 % |
| 3 | 254700,00 | 306306,00 | 27.391 | 2.248 | 8,21 % |
| 4 | 306306,00 | 432000,00 | 30.707 | 3.081 | 10,03 % |
| 5 | 432000,00 | 513531,00 | 30.826 | 2.956 | 9,59 % |
| 6 | 513531,00 | 604152,00 | 30.726 | 3.233 | 10,52 % |
| 7 | 604152,00 | 755190,00 | 34.066 | 2.908 | 8,54 % |
| 8 | 755190,00 | 900000,00 | 29.958 | 2.121 | 7,08 % |
| 9 | 900000,00 | 1133748,00 | 28.319 | 1.949 | 6,88 % |
| 10 | 1133748,00 | 4050000,00 | 30.593 | 1.630 | 5,33 % |

**`AMT_ANNUITY`**

| Bin | Cận dưới | Cận trên | Mẫu số | Lớp 1 | Bad rate |
|---:|---:|---:|---:|---:|---:|
| 1 | 1615,50 | 11074,50 | 30.880 | 2.194 | 7,10 % |
| 2 | 11074,50 | 14701,50 | 30.627 | 2.080 | 6,79 % |
| 3 | 14701,50 | 18189,00 | 30.763 | 2.608 | 8,48 % |
| 4 | 18189,00 | 21865,50 | 30.731 | 2.670 | 8,69 % |
| 5 | 21865,50 | 24903,00 | 30.772 | 2.608 | 8,48 % |
| 6 | 24903,00 | 28062,00 | 30.790 | 2.804 | 9,11 % |
| 7 | 28062,00 | 32004,00 | 30.690 | 3.094 | 10,08 % |
| 8 | 32004,00 | 37516,50 | 30.762 | 2.645 | 8,60 % |
| 9 | 37516,50 | 45954,00 | 30.808 | 2.348 | 7,62 % |
| 10 | 45954,00 | 258025,50 | 30.676 | 1.774 | 5,78 % |

**`DAYS_BIRTH`**

| Bin | Cận dưới | Cận trên | Mẫu số | Lớp 1 | Bad rate |
|---:|---:|---:|---:|---:|---:|
| 1 | -25229,00 | -22181,00 | 30.757 | 1.508 | 4,90 % |
| 2 | -22181,00 | -20474,00 | 30.756 | 1.668 | 5,42 % |
| 3 | -20474,00 | -18885,00 | 30.757 | 1.950 | 6,34 % |
| 4 | -18885,00 | -17220,00 | 30.741 | 2.194 | 7,14 % |
| 5 | -17220,00 | -15750,00 | 30.761 | 2.397 | 7,79 % |
| 6 | -15750,00 | -14416,00 | 30.756 | 2.434 | 7,91 % |
| 7 | -14416,00 | -13140,00 | 30.740 | 2.721 | 8,85 % |
| 8 | -13140,00 | -11694,00 | 30.755 | 3.015 | 9,80 % |
| 9 | -11694,00 | -10284,00 | 30.764 | 3.380 | 10,99 % |
| 10 | -10284,00 | -7489,00 | 30.724 | 3.558 | 11,58 % |

**`DAYS_EMPLOYED`**

| Bin | Cận dưới | Cận trên | Mẫu số | Lớp 1 | Bad rate |
|---:|---:|---:|---:|---:|---:|
| 1 | -17912,00 | -4881,00 | 30.754 | 1.464 | 4,76 % |
| 2 | -4881,00 | -3231,00 | 30.762 | 1.843 | 5,99 % |
| 3 | -3231,00 | -2362,00 | 30.766 | 2.211 | 7,19 % |
| 4 | -2362,00 | -1695,00 | 30.740 | 2.546 | 8,28 % |
| 5 | -1695,00 | -1213,00 | 30.800 | 2.972 | 9,65 % |
| 6 | -1213,00 | -822,00 | 30.690 | 3.219 | 10,49 % |
| 7 | -822,00 | -458,00 | 30.771 | 3.475 | 11,29 % |
| 8 | -458,00 | -144,00 | 30.803 | 3.475 | 11,28 % |
| 9 | -144,00 | 365243,00 | 61.425 | 3.620 | 5,89 % |

**`EXT_SOURCE_1`**

| Bin | Cận dưới | Cận trên | Mẫu số | Lớp 1 | Bad rate |
|---:|---:|---:|---:|---:|---:|
| 1 | 0,01 | 0,21 | 13.414 | 2.356 | 17,56 % |
| 2 | 0,21 | 0,30 | 13.413 | 1.555 | 11,59 % |
| 3 | 0,30 | 0,37 | 13.414 | 1.220 | 9,09 % |
| 4 | 0,37 | 0,44 | 13.412 | 1.124 | 8,38 % |
| 5 | 0,44 | 0,51 | 13.415 | 898 | 6,69 % |
| 6 | 0,51 | 0,57 | 13.412 | 808 | 6,02 % |
| 7 | 0,57 | 0,64 | 13.413 | 689 | 5,14 % |
| 8 | 0,64 | 0,71 | 13.413 | 588 | 4,38 % |
| 9 | 0,71 | 0,79 | 13.413 | 471 | 3,51 % |
| 10 | 0,79 | 0,96 | 13.414 | 345 | 2,57 % |

**`EXT_SOURCE_2`**

| Bin | Cận dưới | Cận trên | Mẫu số | Lớp 1 | Bad rate |
|---:|---:|---:|---:|---:|---:|
| 1 | -0,00 | 0,22 | 30.686 | 5.631 | 18,35 % |
| 2 | 0,22 | 0,34 | 30.685 | 3.706 | 12,08 % |
| 3 | 0,34 | 0,44 | 30.687 | 3.056 | 9,96 % |
| 4 | 0,44 | 0,51 | 30.684 | 2.566 | 8,36 % |
| 5 | 0,51 | 0,57 | 30.684 | 2.278 | 7,42 % |
| 6 | 0,57 | 0,61 | 30.687 | 2.042 | 6,65 % |
| 7 | 0,61 | 0,65 | 30.683 | 1.794 | 5,85 % |
| 8 | 0,65 | 0,68 | 30.694 | 1.499 | 4,88 % |
| 9 | 0,68 | 0,72 | 30.676 | 1.289 | 4,20 % |
| 10 | 0,72 | 0,85 | 30.685 | 912 | 2,97 % |

**`EXT_SOURCE_3`**

| Bin | Cận dưới | Cận trên | Mẫu số | Lớp 1 | Bad rate |
|---:|---:|---:|---:|---:|---:|
| 1 | -0,00 | 0,23 | 24.701 | 4.941 | 20,00 % |
| 2 | 0,23 | 0,33 | 24.744 | 3.156 | 12,75 % |
| 3 | 0,33 | 0,41 | 25.057 | 2.383 | 9,51 % |
| 4 | 0,41 | 0,48 | 24.689 | 1.970 | 7,98 % |
| 5 | 0,48 | 0,54 | 24.186 | 1.494 | 6,18 % |
| 6 | 0,54 | 0,59 | 25.392 | 1.357 | 5,34 % |
| 7 | 0,59 | 0,64 | 24.725 | 1.173 | 4,74 % |
| 8 | 0,64 | 0,69 | 24.745 | 1.043 | 4,21 % |
| 9 | 0,69 | 0,75 | 23.675 | 836 | 3,53 % |
| 10 | 0,75 | 0,90 | 24.632 | 795 | 3,23 % |

![Bad rate theo bin](evidence/01-khao-sat-application-train/figures/12-bad-rate-numeric-bins.png)

---

## Findings

Chỉ quan sát. Không khuyến nghị xử lý.

1. Dữ liệu **mất cân bằng nặng**: 8,0729 % lớp dương. Một bộ dự đoán hằng đạt accuracy 91,93 % mà không mang thông tin nào.
2. **67** trong 122 cột có `NaN`. Cột cao nhất là `COMMONAREA_AVG` với 69,87 %.
3. **16** nhóm cột có cùng đúng một số bản ghi missing — dấu hiệu chúng vắng mặt cùng nhau. Cơ chế chưa được xác định và không được suy đoán ở đây.
4. Khóa `SK_ID_CURR`: **duy nhất**, 307.511 giá trị phân biệt trên 307.511 dòng.
5. Anomaly inventory ghi nhận **187 mục**, tất cả ở trạng thái quan sát hoặc ứng viên, đều đã có đích bàn giao.

## Bàn giao

| Nội dung | Đích |
|---|---|
| Miền giá trị thực tế của các cột, để định nghĩa ngữ nghĩa thời gian | **STEP 1.6** |
| Các cột có giá trị âm — cột nào hợp lệ theo ngữ nghĩa cần STEP 1.6 phán định | **STEP 1.6** |
| Anomaly inventory kèm bằng chứng | **STEP 1.7** và **PHASE 2** |
| Bảng missingness đầy đủ — **đầu vào** cho quyết định, không phải quyết định | **PHASE 2** |
| Thống kê phân phối | **PHASE 2** |
| `SK_ID_CURR` phân biệt = 307.511 — mẫu số của bảng độ phủ | **STEP 1.8** |
| Quan hệ cộng/trừ giữa các cột — cần đọc thủ công, từ điển không khai báo máy đọc được | **PHASE 2** |

Mọi mục trên là **câu hỏi mở**, không phải việc đã làm.

---

## Phụ lục

### P1. Schema đầy đủ

| # | Cột | dtype | Phân biệt | `NaN` | Tỷ lệ `NaN` |
|---:|---|---|---:|---:|---:|
| 1 | `SK_ID_CURR` | `int64` | 307.511 | 0 | 0,00 % |
| 2 | `TARGET` | `int64` | 2 | 0 | 0,00 % |
| 3 | `NAME_CONTRACT_TYPE` | `object` | 2 | 0 | 0,00 % |
| 4 | `CODE_GENDER` | `object` | 3 | 0 | 0,00 % |
| 5 | `FLAG_OWN_CAR` | `object` | 2 | 0 | 0,00 % |
| 6 | `FLAG_OWN_REALTY` | `object` | 2 | 0 | 0,00 % |
| 7 | `CNT_CHILDREN` | `int64` | 15 | 0 | 0,00 % |
| 8 | `AMT_INCOME_TOTAL` | `float64` | 2.548 | 0 | 0,00 % |
| 9 | `AMT_CREDIT` | `float64` | 5.603 | 0 | 0,00 % |
| 10 | `AMT_ANNUITY` | `float64` | 13.672 | 12 | 0,00 % |
| 11 | `AMT_GOODS_PRICE` | `float64` | 1.002 | 278 | 0,09 % |
| 12 | `NAME_TYPE_SUITE` | `object` | 7 | 1.292 | 0,42 % |
| 13 | `NAME_INCOME_TYPE` | `object` | 8 | 0 | 0,00 % |
| 14 | `NAME_EDUCATION_TYPE` | `object` | 5 | 0 | 0,00 % |
| 15 | `NAME_FAMILY_STATUS` | `object` | 6 | 0 | 0,00 % |
| 16 | `NAME_HOUSING_TYPE` | `object` | 6 | 0 | 0,00 % |
| 17 | `REGION_POPULATION_RELATIVE` | `float64` | 81 | 0 | 0,00 % |
| 18 | `DAYS_BIRTH` | `int64` | 17.460 | 0 | 0,00 % |
| 19 | `DAYS_EMPLOYED` | `int64` | 12.574 | 0 | 0,00 % |
| 20 | `DAYS_REGISTRATION` | `float64` | 15.688 | 0 | 0,00 % |
| 21 | `DAYS_ID_PUBLISH` | `int64` | 6.168 | 0 | 0,00 % |
| 22 | `OWN_CAR_AGE` | `float64` | 62 | 202.929 | 65,99 % |
| 23 | `FLAG_MOBIL` | `int64` | 2 | 0 | 0,00 % |
| 24 | `FLAG_EMP_PHONE` | `int64` | 2 | 0 | 0,00 % |
| 25 | `FLAG_WORK_PHONE` | `int64` | 2 | 0 | 0,00 % |
| 26 | `FLAG_CONT_MOBILE` | `int64` | 2 | 0 | 0,00 % |
| 27 | `FLAG_PHONE` | `int64` | 2 | 0 | 0,00 % |
| 28 | `FLAG_EMAIL` | `int64` | 2 | 0 | 0,00 % |
| 29 | `OCCUPATION_TYPE` | `object` | 18 | 96.391 | 31,35 % |
| 30 | `CNT_FAM_MEMBERS` | `float64` | 17 | 2 | 0,00 % |
| 31 | `REGION_RATING_CLIENT` | `int64` | 3 | 0 | 0,00 % |
| 32 | `REGION_RATING_CLIENT_W_CITY` | `int64` | 3 | 0 | 0,00 % |
| 33 | `WEEKDAY_APPR_PROCESS_START` | `object` | 7 | 0 | 0,00 % |
| 34 | `HOUR_APPR_PROCESS_START` | `int64` | 24 | 0 | 0,00 % |
| 35 | `REG_REGION_NOT_LIVE_REGION` | `int64` | 2 | 0 | 0,00 % |
| 36 | `REG_REGION_NOT_WORK_REGION` | `int64` | 2 | 0 | 0,00 % |
| 37 | `LIVE_REGION_NOT_WORK_REGION` | `int64` | 2 | 0 | 0,00 % |
| 38 | `REG_CITY_NOT_LIVE_CITY` | `int64` | 2 | 0 | 0,00 % |
| 39 | `REG_CITY_NOT_WORK_CITY` | `int64` | 2 | 0 | 0,00 % |
| 40 | `LIVE_CITY_NOT_WORK_CITY` | `int64` | 2 | 0 | 0,00 % |
| 41 | `ORGANIZATION_TYPE` | `object` | 58 | 0 | 0,00 % |
| 42 | `EXT_SOURCE_1` | `float64` | 114.584 | 173.378 | 56,38 % |
| 43 | `EXT_SOURCE_2` | `float64` | 119.831 | 660 | 0,21 % |
| 44 | `EXT_SOURCE_3` | `float64` | 814 | 60.965 | 19,83 % |
| 45 | `APARTMENTS_AVG` | `float64` | 2.339 | 156.061 | 50,75 % |
| 46 | `BASEMENTAREA_AVG` | `float64` | 3.780 | 179.943 | 58,52 % |
| 47 | `YEARS_BEGINEXPLUATATION_AVG` | `float64` | 285 | 150.007 | 48,78 % |
| 48 | `YEARS_BUILD_AVG` | `float64` | 149 | 204.488 | 66,50 % |
| 49 | `COMMONAREA_AVG` | `float64` | 3.181 | 214.865 | 69,87 % |
| 50 | `ELEVATORS_AVG` | `float64` | 257 | 163.891 | 53,30 % |
| 51 | `ENTRANCES_AVG` | `float64` | 285 | 154.828 | 50,35 % |
| 52 | `FLOORSMAX_AVG` | `float64` | 403 | 153.020 | 49,76 % |
| 53 | `FLOORSMIN_AVG` | `float64` | 305 | 208.642 | 67,85 % |
| 54 | `LANDAREA_AVG` | `float64` | 3.527 | 182.590 | 59,38 % |
| 55 | `LIVINGAPARTMENTS_AVG` | `float64` | 1.868 | 210.199 | 68,35 % |
| 56 | `LIVINGAREA_AVG` | `float64` | 5.199 | 154.350 | 50,19 % |
| 57 | `NONLIVINGAPARTMENTS_AVG` | `float64` | 386 | 213.514 | 69,43 % |
| 58 | `NONLIVINGAREA_AVG` | `float64` | 3.290 | 169.682 | 55,18 % |
| 59 | `APARTMENTS_MODE` | `float64` | 760 | 156.061 | 50,75 % |
| 60 | `BASEMENTAREA_MODE` | `float64` | 3.841 | 179.943 | 58,52 % |
| 61 | `YEARS_BEGINEXPLUATATION_MODE` | `float64` | 221 | 150.007 | 48,78 % |
| 62 | `YEARS_BUILD_MODE` | `float64` | 154 | 204.488 | 66,50 % |
| 63 | `COMMONAREA_MODE` | `float64` | 3.128 | 214.865 | 69,87 % |
| 64 | `ELEVATORS_MODE` | `float64` | 26 | 163.891 | 53,30 % |
| 65 | `ENTRANCES_MODE` | `float64` | 30 | 154.828 | 50,35 % |
| 66 | `FLOORSMAX_MODE` | `float64` | 25 | 153.020 | 49,76 % |
| 67 | `FLOORSMIN_MODE` | `float64` | 25 | 208.642 | 67,85 % |
| 68 | `LANDAREA_MODE` | `float64` | 3.563 | 182.590 | 59,38 % |
| 69 | `LIVINGAPARTMENTS_MODE` | `float64` | 736 | 210.199 | 68,35 % |
| 70 | `LIVINGAREA_MODE` | `float64` | 5.301 | 154.350 | 50,19 % |
| 71 | `NONLIVINGAPARTMENTS_MODE` | `float64` | 167 | 213.514 | 69,43 % |
| 72 | `NONLIVINGAREA_MODE` | `float64` | 3.327 | 169.682 | 55,18 % |
| 73 | `APARTMENTS_MEDI` | `float64` | 1.148 | 156.061 | 50,75 % |
| 74 | `BASEMENTAREA_MEDI` | `float64` | 3.772 | 179.943 | 58,52 % |
| 75 | `YEARS_BEGINEXPLUATATION_MEDI` | `float64` | 245 | 150.007 | 48,78 % |
| 76 | `YEARS_BUILD_MEDI` | `float64` | 151 | 204.488 | 66,50 % |
| 77 | `COMMONAREA_MEDI` | `float64` | 3.202 | 214.865 | 69,87 % |
| 78 | `ELEVATORS_MEDI` | `float64` | 46 | 163.891 | 53,30 % |
| 79 | `ENTRANCES_MEDI` | `float64` | 46 | 154.828 | 50,35 % |
| 80 | `FLOORSMAX_MEDI` | `float64` | 49 | 153.020 | 49,76 % |
| 81 | `FLOORSMIN_MEDI` | `float64` | 47 | 208.642 | 67,85 % |
| 82 | `LANDAREA_MEDI` | `float64` | 3.560 | 182.590 | 59,38 % |
| 83 | `LIVINGAPARTMENTS_MEDI` | `float64` | 1.097 | 210.199 | 68,35 % |
| 84 | `LIVINGAREA_MEDI` | `float64` | 5.281 | 154.350 | 50,19 % |
| 85 | `NONLIVINGAPARTMENTS_MEDI` | `float64` | 214 | 213.514 | 69,43 % |
| 86 | `NONLIVINGAREA_MEDI` | `float64` | 3.323 | 169.682 | 55,18 % |
| 87 | `FONDKAPREMONT_MODE` | `object` | 4 | 210.295 | 68,39 % |
| 88 | `HOUSETYPE_MODE` | `object` | 3 | 154.297 | 50,18 % |
| 89 | `TOTALAREA_MODE` | `float64` | 5.116 | 148.431 | 48,27 % |
| 90 | `WALLSMATERIAL_MODE` | `object` | 7 | 156.341 | 50,84 % |
| 91 | `EMERGENCYSTATE_MODE` | `object` | 2 | 145.755 | 47,40 % |
| 92 | `OBS_30_CNT_SOCIAL_CIRCLE` | `float64` | 33 | 1.021 | 0,33 % |
| 93 | `DEF_30_CNT_SOCIAL_CIRCLE` | `float64` | 10 | 1.021 | 0,33 % |
| 94 | `OBS_60_CNT_SOCIAL_CIRCLE` | `float64` | 33 | 1.021 | 0,33 % |
| 95 | `DEF_60_CNT_SOCIAL_CIRCLE` | `float64` | 9 | 1.021 | 0,33 % |
| 96 | `DAYS_LAST_PHONE_CHANGE` | `float64` | 3.773 | 1 | 0,00 % |
| 97 | `FLAG_DOCUMENT_2` | `int64` | 2 | 0 | 0,00 % |
| 98 | `FLAG_DOCUMENT_3` | `int64` | 2 | 0 | 0,00 % |
| 99 | `FLAG_DOCUMENT_4` | `int64` | 2 | 0 | 0,00 % |
| 100 | `FLAG_DOCUMENT_5` | `int64` | 2 | 0 | 0,00 % |
| 101 | `FLAG_DOCUMENT_6` | `int64` | 2 | 0 | 0,00 % |
| 102 | `FLAG_DOCUMENT_7` | `int64` | 2 | 0 | 0,00 % |
| 103 | `FLAG_DOCUMENT_8` | `int64` | 2 | 0 | 0,00 % |
| 104 | `FLAG_DOCUMENT_9` | `int64` | 2 | 0 | 0,00 % |
| 105 | `FLAG_DOCUMENT_10` | `int64` | 2 | 0 | 0,00 % |
| 106 | `FLAG_DOCUMENT_11` | `int64` | 2 | 0 | 0,00 % |
| 107 | `FLAG_DOCUMENT_12` | `int64` | 2 | 0 | 0,00 % |
| 108 | `FLAG_DOCUMENT_13` | `int64` | 2 | 0 | 0,00 % |
| 109 | `FLAG_DOCUMENT_14` | `int64` | 2 | 0 | 0,00 % |
| 110 | `FLAG_DOCUMENT_15` | `int64` | 2 | 0 | 0,00 % |
| 111 | `FLAG_DOCUMENT_16` | `int64` | 2 | 0 | 0,00 % |
| 112 | `FLAG_DOCUMENT_17` | `int64` | 2 | 0 | 0,00 % |
| 113 | `FLAG_DOCUMENT_18` | `int64` | 2 | 0 | 0,00 % |
| 114 | `FLAG_DOCUMENT_19` | `int64` | 2 | 0 | 0,00 % |
| 115 | `FLAG_DOCUMENT_20` | `int64` | 2 | 0 | 0,00 % |
| 116 | `FLAG_DOCUMENT_21` | `int64` | 2 | 0 | 0,00 % |
| 117 | `AMT_REQ_CREDIT_BUREAU_HOUR` | `float64` | 5 | 41.519 | 13,50 % |
| 118 | `AMT_REQ_CREDIT_BUREAU_DAY` | `float64` | 9 | 41.519 | 13,50 % |
| 119 | `AMT_REQ_CREDIT_BUREAU_WEEK` | `float64` | 9 | 41.519 | 13,50 % |
| 120 | `AMT_REQ_CREDIT_BUREAU_MON` | `float64` | 24 | 41.519 | 13,50 % |
| 121 | `AMT_REQ_CREDIT_BUREAU_QRT` | `float64` | 11 | 41.519 | 13,50 % |
| 122 | `AMT_REQ_CREDIT_BUREAU_YEAR` | `float64` | 25 | 41.519 | 13,50 % |

### P2. Thống kê cột dtype số

| Cột | count | min | p1 | p25 | median | p75 | p99 | max | mean | std | skew | `=0` | `<0` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `SK_ID_CURR` | 307.511 | 100002,00 | 103590,20 | 189145,50 | 278202,00 | 367142,50 | 452712,90 | 456255,00 | 278180,52 | 102790,18 | -0,00 | 0 | 0 |
| `TARGET` | 307.511 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 1,00 | 1,00 | 0,08 | 0,27 | 3,08 | 282.686 | 0 |
| `CNT_CHILDREN` | 307.511 | 0,00 | 0,00 | 0,00 | 0,00 | 1,00 | 3,00 | 19,00 | 0,42 | 0,72 | 1,97 | 215.371 | 0 |
| `AMT_INCOME_TOTAL` | 307.511 | 25650,00 | 45000,00 | 112500,00 | 147150,00 | 202500,00 | 472500,00 | 117000000,00 | 168797,92 | 237123,15 | 391,56 | 0 | 0 |
| `AMT_CREDIT` | 307.511 | 45000,00 | 76410,00 | 270000,00 | 513531,00 | 808650,00 | 1854000,00 | 4050000,00 | 599026,00 | 402490,78 | 1,23 | 0 | 0 |
| `AMT_ANNUITY` | 307.499 | 1615,50 | 6182,91 | 16524,00 | 24903,00 | 34596,00 | 70006,50 | 258025,50 | 27108,57 | 14493,74 | 1,58 | 0 | 0 |
| `AMT_GOODS_PRICE` | 307.233 | 40500,00 | 67500,00 | 238500,00 | 450000,00 | 679500,00 | 1800000,00 | 4050000,00 | 538396,21 | 369446,46 | 1,35 | 0 | 0 |
| `REGION_POPULATION_RELATIVE` | 307.511 | 0,00 | 0,00 | 0,01 | 0,02 | 0,03 | 0,07 | 0,07 | 0,02 | 0,01 | 1,49 | 0 | 0 |
| `DAYS_BIRTH` | 307.511 | -25229,00 | -24419,00 | -19682,00 | -15750,00 | -12413,00 | -8263,00 | -7489,00 | -16037,00 | 4363,99 | -0,12 | 0 | 307.511 |
| `DAYS_EMPLOYED` | 307.511 | -17912,00 | -10894,90 | -2760,00 | -1213,00 | -289,00 | 365243,00 | 365243,00 | 63815,05 | 141275,77 | 1,66 | 2 | 252.135 |
| `DAYS_REGISTRATION` | 307.511 | -24672,00 | -13879,00 | -7479,50 | -4504,00 | -2010,00 | -50,00 | 0,00 | -4986,12 | 3522,89 | -0,59 | 80 | 307.431 |
| `DAYS_ID_PUBLISH` | 307.511 | -7197,00 | -5447,00 | -4299,00 | -3254,00 | -1720,00 | -61,00 | 0,00 | -2994,20 | 1509,45 | 0,35 | 16 | 307.495 |
| `OWN_CAR_AGE` | 104.582 | 0,00 | 0,00 | 5,00 | 9,00 | 15,00 | 64,00 | 91,00 | 12,06 | 11,94 | 2,75 | 2.134 | 0 |
| `FLAG_MOBIL` | 307.511 | 0,00 | 1,00 | 1,00 | 1,00 | 1,00 | 1,00 | 1,00 | 1,00 | 0,00 | -554,54 | 1 | 0 |
| `FLAG_EMP_PHONE` | 307.511 | 0,00 | 0,00 | 1,00 | 1,00 | 1,00 | 1,00 | 1,00 | 0,82 | 0,38 | -1,66 | 55.386 | 0 |
| `FLAG_WORK_PHONE` | 307.511 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 1,00 | 1,00 | 0,20 | 0,40 | 1,50 | 246.203 | 0 |
| `FLAG_CONT_MOBILE` | 307.511 | 0,00 | 1,00 | 1,00 | 1,00 | 1,00 | 1,00 | 1,00 | 1,00 | 0,04 | -23,08 | 574 | 0 |
| `FLAG_PHONE` | 307.511 | 0,00 | 0,00 | 0,00 | 0,00 | 1,00 | 1,00 | 1,00 | 0,28 | 0,45 | 0,97 | 221.080 | 0 |
| `FLAG_EMAIL` | 307.511 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 1,00 | 1,00 | 0,06 | 0,23 | 3,83 | 290.069 | 0 |
| `CNT_FAM_MEMBERS` | 307.509 | 1,00 | 1,00 | 2,00 | 2,00 | 3,00 | 5,00 | 20,00 | 2,15 | 0,91 | 0,99 | 0 | 0 |
| `REGION_RATING_CLIENT` | 307.511 | 1,00 | 1,00 | 2,00 | 2,00 | 2,00 | 3,00 | 3,00 | 2,05 | 0,51 | 0,09 | 0 | 0 |
| `REGION_RATING_CLIENT_W_CITY` | 307.511 | 1,00 | 1,00 | 2,00 | 2,00 | 2,00 | 3,00 | 3,00 | 2,03 | 0,50 | 0,06 | 0 | 0 |
| `HOUR_APPR_PROCESS_START` | 307.511 | 0,00 | 4,00 | 10,00 | 12,00 | 14,00 | 19,00 | 23,00 | 12,06 | 3,27 | -0,03 | 40 | 0 |
| `REG_REGION_NOT_LIVE_REGION` | 307.511 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 1,00 | 1,00 | 0,02 | 0,12 | 7,94 | 302.854 | 0 |
| `REG_REGION_NOT_WORK_REGION` | 307.511 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 1,00 | 1,00 | 0,05 | 0,22 | 4,09 | 291.899 | 0 |
| `LIVE_REGION_NOT_WORK_REGION` | 307.511 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 1,00 | 1,00 | 0,04 | 0,20 | 4,65 | 295.008 | 0 |
| `REG_CITY_NOT_LIVE_CITY` | 307.511 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 1,00 | 1,00 | 0,08 | 0,27 | 3,14 | 283.472 | 0 |
| `REG_CITY_NOT_WORK_CITY` | 307.511 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 1,00 | 1,00 | 0,23 | 0,42 | 1,28 | 236.644 | 0 |
| `LIVE_CITY_NOT_WORK_CITY` | 307.511 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 1,00 | 1,00 | 0,18 | 0,38 | 1,67 | 252.296 | 0 |
| `EXT_SOURCE_1` | 134.133 | 0,01 | 0,08 | 0,33 | 0,51 | 0,68 | 0,89 | 0,96 | 0,50 | 0,21 | -0,07 | 0 | 0 |
| `EXT_SOURCE_2` | 306.851 | 0,00 | 0,03 | 0,39 | 0,57 | 0,66 | 0,78 | 0,85 | 0,51 | 0,19 | -0,79 | 0 | 0 |
| `EXT_SOURCE_3` | 246.546 | 0,00 | 0,06 | 0,37 | 0,54 | 0,67 | 0,83 | 0,90 | 0,51 | 0,19 | -0,41 | 0 | 0 |
| `APARTMENTS_AVG` | 151.450 | 0,00 | 0,00 | 0,06 | 0,09 | 0,15 | 0,54 | 1,00 | 0,12 | 0,11 | 2,64 | 751 | 0 |
| `BASEMENTAREA_AVG` | 127.568 | 0,00 | 0,00 | 0,04 | 0,08 | 0,11 | 0,39 | 1,00 | 0,09 | 0,08 | 3,57 | 14.745 | 0 |
| `YEARS_BEGINEXPLUATATION_AVG` | 157.504 | 0,00 | 0,95 | 0,98 | 0,98 | 0,99 | 1,00 | 1,00 | 0,98 | 0,06 | -15,52 | 514 | 0 |
| `YEARS_BUILD_AVG` | 103.023 | 0,00 | 0,35 | 0,69 | 0,76 | 0,82 | 0,99 | 1,00 | 0,75 | 0,11 | -0,96 | 102 | 0 |
| `COMMONAREA_AVG` | 92.646 | 0,00 | 0,00 | 0,01 | 0,02 | 0,05 | 0,38 | 1,00 | 0,04 | 0,08 | 5,46 | 8.442 | 0 |
| `ELEVATORS_AVG` | 143.620 | 0,00 | 0,00 | 0,00 | 0,00 | 0,12 | 0,60 | 1,00 | 0,08 | 0,13 | 2,44 | 85.718 | 0 |
| `ENTRANCES_AVG` | 152.683 | 0,00 | 0,03 | 0,07 | 0,14 | 0,21 | 0,52 | 1,00 | 0,15 | 0,10 | 2,40 | 323 | 0 |
| `FLOORSMAX_AVG` | 154.491 | 0,00 | 0,00 | 0,17 | 0,17 | 0,33 | 0,67 | 1,00 | 0,23 | 0,14 | 1,23 | 2.938 | 0 |
| `FLOORSMIN_AVG` | 98.869 | 0,00 | 0,00 | 0,08 | 0,21 | 0,38 | 0,71 | 1,00 | 0,23 | 0,16 | 0,95 | 2.320 | 0 |
| `LANDAREA_AVG` | 124.921 | 0,00 | 0,00 | 0,02 | 0,05 | 0,09 | 0,37 | 1,00 | 0,07 | 0,08 | 4,46 | 15.600 | 0 |
| `LIVINGAPARTMENTS_AVG` | 97.312 | 0,00 | 0,00 | 0,05 | 0,08 | 0,12 | 0,45 | 1,00 | 0,10 | 0,09 | 3,04 | 418 | 0 |
| `LIVINGAREA_AVG` | 153.161 | 0,00 | 0,00 | 0,05 | 0,07 | 0,13 | 0,55 | 1,00 | 0,11 | 0,11 | 2,85 | 284 | 0 |
| `NONLIVINGAPARTMENTS_AVG` | 93.997 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 0,11 | 1,00 | 0,01 | 0,05 | 15,54 | 54.549 | 0 |
| `NONLIVINGAREA_AVG` | 137.829 | 0,00 | 0,00 | 0,00 | 0,00 | 0,03 | 0,32 | 1,00 | 0,03 | 0,07 | 6,56 | 58.735 | 0 |
| `APARTMENTS_MODE` | 151.450 | 0,00 | 0,00 | 0,05 | 0,08 | 0,14 | 0,54 | 1,00 | 0,11 | 0,11 | 2,70 | 976 | 0 |
| `BASEMENTAREA_MODE` | 127.568 | 0,00 | 0,00 | 0,04 | 0,07 | 0,11 | 0,40 | 1,00 | 0,09 | 0,08 | 3,48 | 16.598 | 0 |
| `YEARS_BEGINEXPLUATATION_MODE` | 157.504 | 0,00 | 0,95 | 0,98 | 0,98 | 0,99 | 1,00 | 1,00 | 0,98 | 0,06 | -14,76 | 142 | 0 |
| `YEARS_BUILD_MODE` | 103.023 | 0,00 | 0,37 | 0,70 | 0,76 | 0,82 | 0,99 | 1,00 | 0,76 | 0,11 | -1,00 | 103 | 0 |
| `COMMONAREA_MODE` | 92.646 | 0,00 | 0,00 | 0,01 | 0,02 | 0,05 | 0,37 | 1,00 | 0,04 | 0,07 | 5,62 | 9.690 | 0 |
| `ELEVATORS_MODE` | 143.620 | 0,00 | 0,00 | 0,00 | 0,00 | 0,12 | 0,60 | 1,00 | 0,07 | 0,13 | 2,55 | 89.498 | 0 |
| `ENTRANCES_MODE` | 152.683 | 0,00 | 0,03 | 0,07 | 0,14 | 0,21 | 0,52 | 1,00 | 0,15 | 0,10 | 2,39 | 387 | 0 |
| `FLOORSMAX_MODE` | 154.491 | 0,00 | 0,00 | 0,17 | 0,17 | 0,33 | 0,67 | 1,00 | 0,22 | 0,14 | 1,24 | 3.415 | 0 |
| `FLOORSMIN_MODE` | 98.869 | 0,00 | 0,00 | 0,08 | 0,21 | 0,38 | 0,71 | 1,00 | 0,23 | 0,16 | 0,96 | 2.517 | 0 |
| `LANDAREA_MODE` | 124.921 | 0,00 | 0,00 | 0,02 | 0,05 | 0,08 | 0,38 | 1,00 | 0,06 | 0,08 | 4,38 | 17.453 | 0 |
| `LIVINGAPARTMENTS_MODE` | 97.312 | 0,00 | 0,00 | 0,05 | 0,08 | 0,13 | 0,49 | 1,00 | 0,11 | 0,10 | 2,90 | 519 | 0 |
| `LIVINGAREA_MODE` | 153.161 | 0,00 | 0,00 | 0,04 | 0,07 | 0,13 | 0,56 | 1,00 | 0,11 | 0,11 | 2,90 | 444 | 0 |
| `NONLIVINGAPARTMENTS_MODE` | 93.997 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 0,10 | 1,00 | 0,01 | 0,05 | 16,25 | 59.255 | 0 |
| `NONLIVINGAREA_MODE` | 137.829 | 0,00 | 0,00 | 0,00 | 0,00 | 0,02 | 0,32 | 1,00 | 0,03 | 0,07 | 6,52 | 67.126 | 0 |
| `APARTMENTS_MEDI` | 151.450 | 0,00 | 0,00 | 0,06 | 0,09 | 0,15 | 0,55 | 1,00 | 0,12 | 0,11 | 2,64 | 771 | 0 |
| `BASEMENTAREA_MEDI` | 127.568 | 0,00 | 0,00 | 0,04 | 0,08 | 0,11 | 0,38 | 1,00 | 0,09 | 0,08 | 3,55 | 14.991 | 0 |
| `YEARS_BEGINEXPLUATATION_MEDI` | 157.504 | 0,00 | 0,95 | 0,98 | 0,98 | 0,99 | 1,00 | 1,00 | 0,98 | 0,06 | -15,57 | 548 | 0 |
| `YEARS_BUILD_MEDI` | 103.023 | 0,00 | 0,36 | 0,69 | 0,76 | 0,83 | 0,99 | 1,00 | 0,76 | 0,11 | -0,96 | 101 | 0 |
| `COMMONAREA_MEDI` | 92.646 | 0,00 | 0,00 | 0,01 | 0,02 | 0,05 | 0,38 | 1,00 | 0,04 | 0,08 | 5,42 | 8.691 | 0 |
| `ELEVATORS_MEDI` | 143.620 | 0,00 | 0,00 | 0,00 | 0,00 | 0,12 | 0,60 | 1,00 | 0,08 | 0,13 | 2,46 | 87.026 | 0 |
| `ENTRANCES_MEDI` | 152.683 | 0,00 | 0,03 | 0,07 | 0,14 | 0,21 | 0,52 | 1,00 | 0,15 | 0,10 | 2,39 | 329 | 0 |
| `FLOORSMAX_MEDI` | 154.491 | 0,00 | 0,00 | 0,17 | 0,17 | 0,33 | 0,67 | 1,00 | 0,23 | 0,15 | 1,24 | 2.995 | 0 |
| `FLOORSMIN_MEDI` | 98.869 | 0,00 | 0,00 | 0,08 | 0,21 | 0,38 | 0,71 | 1,00 | 0,23 | 0,16 | 0,96 | 2.351 | 0 |
| `LANDAREA_MEDI` | 124.921 | 0,00 | 0,00 | 0,02 | 0,05 | 0,09 | 0,38 | 1,00 | 0,07 | 0,08 | 4,37 | 15.919 | 0 |
| `LIVINGAPARTMENTS_MEDI` | 97.312 | 0,00 | 0,00 | 0,05 | 0,08 | 0,12 | 0,46 | 1,00 | 0,10 | 0,09 | 2,99 | 433 | 0 |
| `LIVINGAREA_MEDI` | 153.161 | 0,00 | 0,00 | 0,05 | 0,07 | 0,13 | 0,56 | 1,00 | 0,11 | 0,11 | 2,85 | 299 | 0 |
| `NONLIVINGAPARTMENTS_MEDI` | 93.997 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 0,10 | 1,00 | 0,01 | 0,05 | 15,67 | 56.097 | 0 |
| `NONLIVINGAREA_MEDI` | 137.829 | 0,00 | 0,00 | 0,00 | 0,00 | 0,03 | 0,32 | 1,00 | 0,03 | 0,07 | 6,51 | 60.954 | 0 |
| `TOTALAREA_MODE` | 159.080 | 0,00 | 0,00 | 0,04 | 0,07 | 0,13 | 0,53 | 1,00 | 0,10 | 0,11 | 2,80 | 582 | 0 |
| `OBS_30_CNT_SOCIAL_CIRCLE` | 306.490 | 0,00 | 0,00 | 0,00 | 0,00 | 2,00 | 10,00 | 348,00 | 1,42 | 2,40 | 12,14 | 163.910 | 0 |
| `DEF_30_CNT_SOCIAL_CIRCLE` | 306.490 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 2,00 | 34,00 | 0,14 | 0,45 | 5,18 | 271.324 | 0 |
| `OBS_60_CNT_SOCIAL_CIRCLE` | 306.490 | 0,00 | 0,00 | 0,00 | 0,00 | 2,00 | 10,00 | 344,00 | 1,41 | 2,38 | 12,07 | 164.666 | 0 |
| `DEF_60_CNT_SOCIAL_CIRCLE` | 306.490 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 2,00 | 24,00 | 0,10 | 0,36 | 5,28 | 280.721 | 0 |
| `DAYS_LAST_PHONE_CHANGE` | 307.510 | -4292,00 | -3149,00 | -1570,00 | -757,00 | -274,00 | 0,00 | 0,00 | -962,86 | 826,81 | -0,71 | 37.672 | 269.838 |
| `FLAG_DOCUMENT_2` | 307.511 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 1,00 | 0,00 | 0,01 | 153,79 | 307.498 | 0 |
| `FLAG_DOCUMENT_3` | 307.511 | 0,00 | 0,00 | 0,00 | 1,00 | 1,00 | 1,00 | 1,00 | 0,71 | 0,45 | -0,93 | 89.171 | 0 |
| `FLAG_DOCUMENT_4` | 307.511 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 1,00 | 0,00 | 0,01 | 110,89 | 307.486 | 0 |
| `FLAG_DOCUMENT_5` | 307.511 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 1,00 | 1,00 | 0,02 | 0,12 | 7,95 | 302.863 | 0 |
| `FLAG_DOCUMENT_6` | 307.511 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 1,00 | 1,00 | 0,09 | 0,28 | 2,91 | 280.433 | 0 |
| `FLAG_DOCUMENT_7` | 307.511 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 1,00 | 0,00 | 0,01 | 72,17 | 307.452 | 0 |
| `FLAG_DOCUMENT_8` | 307.511 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 1,00 | 1,00 | 0,08 | 0,27 | 3,06 | 282.487 | 0 |
| `FLAG_DOCUMENT_9` | 307.511 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 1,00 | 0,00 | 0,06 | 15,93 | 306.313 | 0 |
| `FLAG_DOCUMENT_10` | 307.511 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 1,00 | 0,00 | 0,00 | 209,59 | 307.504 | 0 |
| `FLAG_DOCUMENT_11` | 307.511 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 1,00 | 0,00 | 0,06 | 15,89 | 306.308 | 0 |
| `FLAG_DOCUMENT_12` | 307.511 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 1,00 | 0,00 | 0,00 | 392,11 | 307.509 | 0 |
| `FLAG_DOCUMENT_13` | 307.511 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 1,00 | 0,00 | 0,06 | 16,75 | 306.427 | 0 |
| `FLAG_DOCUMENT_14` | 307.511 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 1,00 | 0,00 | 0,05 | 18,37 | 306.608 | 0 |
| `FLAG_DOCUMENT_15` | 307.511 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 1,00 | 0,00 | 0,03 | 28,70 | 307.139 | 0 |
| `FLAG_DOCUMENT_16` | 307.511 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 1,00 | 0,01 | 0,10 | 9,89 | 304.458 | 0 |
| `FLAG_DOCUMENT_17` | 307.511 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 1,00 | 0,00 | 0,02 | 61,21 | 307.429 | 0 |
| `FLAG_DOCUMENT_18` | 307.511 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 1,00 | 0,01 | 0,09 | 10,96 | 305.011 | 0 |
| `FLAG_DOCUMENT_19` | 307.511 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 1,00 | 0,00 | 0,02 | 40,96 | 307.328 | 0 |
| `FLAG_DOCUMENT_20` | 307.511 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 1,00 | 0,00 | 0,02 | 44,36 | 307.355 | 0 |
| `FLAG_DOCUMENT_21` | 307.511 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 1,00 | 0,00 | 0,02 | 54,61 | 307.408 | 0 |
| `AMT_REQ_CREDIT_BUREAU_HOUR` | 265.992 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 4,00 | 0,01 | 0,08 | 14,53 | 264.366 | 0 |
| `AMT_REQ_CREDIT_BUREAU_DAY` | 265.992 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 9,00 | 0,01 | 0,11 | 27,04 | 264.503 | 0 |
| `AMT_REQ_CREDIT_BUREAU_WEEK` | 265.992 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 1,00 | 8,00 | 0,03 | 0,20 | 9,29 | 257.456 | 0 |
| `AMT_REQ_CREDIT_BUREAU_MON` | 265.992 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 4,00 | 27,00 | 0,27 | 0,92 | 7,80 | 222.233 | 0 |
| `AMT_REQ_CREDIT_BUREAU_QRT` | 265.992 | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 | 2,00 | 261,00 | 0,27 | 0,79 | 134,37 | 215.417 | 0 |
| `AMT_REQ_CREDIT_BUREAU_YEAR` | 265.992 | 0,00 | 0,00 | 0,00 | 1,00 | 3,00 | 8,00 | 25,00 | 1,90 | 1,87 | 1,24 | 71.801 | 0 |

### P2b. Giá trị đầu mút — `k = 5` giá trị phân biệt mỗi đầu

Dữ kiện thô, **không** phải phán quyết. Không có quy tắc gắn cờ nào được áp.

| Cột | k nhỏ nhất | k lớn nhất | mode | tần số mode | tỷ lệ mode |
|---|---|---|---:|---:|---:|
| `SK_ID_CURR` | 100002,00, 100003,00, 100004,00, 100006,00, 100007,00 | 456251,00, 456252,00, 456253,00, 456254,00, 456255,00 | 100002,00 | 1 | 0,00 % |
| `TARGET` | 0,00, 1,00 | 0,00, 1,00 | 0,00 | 282.686 | 91,93 % |
| `CNT_CHILDREN` | 0,00, 1,00, 2,00, 3,00, 4,00 | 10,00, 11,00, 12,00, 14,00, 19,00 | 0,00 | 215.371 | 70,04 % |
| `AMT_INCOME_TOTAL` | 25650,00, 26100,00, 26460,00, 26550,00, 27000,00 | 6750000,00, 9000000,00, 13500000,00, 18000090,00, 117000000,00 | 135000,00 | 35.750 | 11,63 % |
| `AMT_CREDIT` | 45000,00, 47970,00, 48519,00, 49455,00, 49500,00 | 3860019,00, 3956274,00, 4027680,00, 4031032,50, 4050000,00 | 450000,00 | 9.709 | 3,16 % |
| `AMT_ANNUITY` | 1615,50, 1980,00, 1993,50, 2052,00, 2164,50 | 216589,50, 220297,50, 225000,00, 230161,50, 258025,50 | 9000,00 | 6.385 | 2,08 % |
| `AMT_GOODS_PRICE` | 40500,00, 45000,00, 49500,00, 50751,00, 54000,00 | 3555000,00, 3600000,00, 3712500,00, 3825000,00, 4050000,00 | 450000,00 | 26.022 | 8,47 % |
| `REGION_POPULATION_RELATIVE` | 0,00, 0,00, 0,00, 0,00, 0,00 | 0,03, 0,03, 0,04, 0,05, 0,07 | 0,04 | 16.408 | 5,34 % |
| `DAYS_BIRTH` | -25229,00, -25201,00, -25200,00, -25197,00, -25196,00 | -7679,00, -7678,00, -7676,00, -7673,00, -7489,00 | -13749,00 | 43 | 0,01 % |
| `DAYS_EMPLOYED` | -17912,00, -17583,00, -17546,00, -17531,00, -17522,00 | -3,00, -2,00, -1,00, 0,00, 365243,00 | 365243,00 | 55.374 | 18,01 % |
| `DAYS_REGISTRATION` | -24672,00, -23738,00, -23416,00, -22928,00, -22858,00 | -4,00, -3,00, -2,00, -1,00, 0,00 | -1,00 | 113 | 0,04 % |
| `DAYS_ID_PUBLISH` | -7197,00, -6551,00, -6383,00, -6337,00, -6274,00 | -4,00, -3,00, -2,00, -1,00, 0,00 | -4053,00 | 169 | 0,05 % |
| `OWN_CAR_AGE` | 0,00, 1,00, 2,00, 3,00, 4,00 | 63,00, 64,00, 65,00, 69,00, 91,00 | 7,00 | 7.424 | 7,10 % |
| `FLAG_MOBIL` | 0,00, 1,00 | 0,00, 1,00 | 1,00 | 307.510 | 100,00 % |
| `FLAG_EMP_PHONE` | 0,00, 1,00 | 0,00, 1,00 | 1,00 | 252.125 | 81,99 % |
| `FLAG_WORK_PHONE` | 0,00, 1,00 | 0,00, 1,00 | 0,00 | 246.203 | 80,06 % |
| `FLAG_CONT_MOBILE` | 0,00, 1,00 | 0,00, 1,00 | 1,00 | 306.937 | 99,81 % |
| `FLAG_PHONE` | 0,00, 1,00 | 0,00, 1,00 | 0,00 | 221.080 | 71,89 % |
| `FLAG_EMAIL` | 0,00, 1,00 | 0,00, 1,00 | 0,00 | 290.069 | 94,33 % |
| `CNT_FAM_MEMBERS` | 1,00, 2,00, 3,00, 4,00, 5,00 | 13,00, 14,00, 15,00, 16,00, 20,00 | 2,00 | 158.357 | 51,50 % |
| `REGION_RATING_CLIENT` | 1,00, 2,00, 3,00 | 1,00, 2,00, 3,00 | 2,00 | 226.984 | 73,81 % |
| `REGION_RATING_CLIENT_W_CITY` | 1,00, 2,00, 3,00 | 1,00, 2,00, 3,00 | 2,00 | 229.484 | 74,63 % |
| `HOUR_APPR_PROCESS_START` | 0,00, 1,00, 2,00, 3,00, 4,00 | 19,00, 20,00, 21,00, 22,00, 23,00 | 10,00 | 37.722 | 12,27 % |
| `REG_REGION_NOT_LIVE_REGION` | 0,00, 1,00 | 0,00, 1,00 | 0,00 | 302.854 | 98,49 % |
| `REG_REGION_NOT_WORK_REGION` | 0,00, 1,00 | 0,00, 1,00 | 0,00 | 291.899 | 94,92 % |
| `LIVE_REGION_NOT_WORK_REGION` | 0,00, 1,00 | 0,00, 1,00 | 0,00 | 295.008 | 95,93 % |
| `REG_CITY_NOT_LIVE_CITY` | 0,00, 1,00 | 0,00, 1,00 | 0,00 | 283.472 | 92,18 % |
| `REG_CITY_NOT_WORK_CITY` | 0,00, 1,00 | 0,00, 1,00 | 0,00 | 236.644 | 76,95 % |
| `LIVE_CITY_NOT_WORK_CITY` | 0,00, 1,00 | 0,00, 1,00 | 0,00 | 252.296 | 82,04 % |
| `EXT_SOURCE_1` | 0,01, 0,01, 0,02, 0,02, 0,02 | 0,95, 0,95, 0,95, 0,95, 0,96 | 0,62 | 5 | 0,00 % |
| `EXT_SOURCE_2` | 0,00, 0,00, 0,00, 0,00, 0,00 | 0,82, 0,82, 0,82, 0,82, 0,85 | 0,29 | 721 | 0,23 % |
| `EXT_SOURCE_3` | 0,00, 0,01, 0,01, 0,01, 0,01 | 0,88, 0,89, 0,89, 0,89, 0,90 | 0,75 | 1.460 | 0,59 % |
| `APARTMENTS_AVG` | 0,00, 0,00, 0,00, 0,00, 0,00 | 0,98, 0,99, 0,99, 0,99, 1,00 | 0,08 | 6.663 | 4,40 % |
| `BASEMENTAREA_AVG` | 0,00, 0,00, 0,00, 0,00, 0,00 | 0,97, 0,97, 0,97, 0,99, 1,00 | 0,00 | 14.745 | 11,56 % |
| `YEARS_BEGINEXPLUATATION_AVG` | 0,00, 0,02, 0,04, 0,10, 0,10 | 1,00, 1,00, 1,00, 1,00, 1,00 | 0,99 | 4.311 | 2,74 % |
| `YEARS_BUILD_AVG` | 0,00, 0,00, 0,01, 0,01, 0,02 | 0,97, 0,98, 0,99, 0,99, 1,00 | 0,82 | 2.999 | 2,91 % |
| `COMMONAREA_AVG` | 0,00, 0,00, 0,00, 0,00, 0,00 | 0,96, 0,98, 0,99, 0,99, 1,00 | 0,00 | 8.442 | 9,11 % |
| `ELEVATORS_AVG` | 0,00, 0,00, 0,00, 0,00, 0,01 | 0,90, 0,92, 0,93, 0,96, 1,00 | 0,00 | 85.718 | 59,68 % |
| `ENTRANCES_AVG` | 0,00, 0,01, 0,01, 0,01, 0,02 | 0,86, 0,90, 0,93, 0,97, 1,00 | 0,14 | 34.007 | 22,27 % |
| `FLOORSMAX_AVG` | 0,00, 0,01, 0,01, 0,01, 0,01 | 0,94, 0,95, 0,96, 0,98, 1,00 | 0,17 | 61.875 | 40,05 % |
| `FLOORSMIN_AVG` | 0,00, 0,01, 0,01, 0,01, 0,02 | 0,93, 0,94, 0,96, 0,98, 1,00 | 0,21 | 32.875 | 33,25 % |
| `LANDAREA_AVG` | 0,00, 0,00, 0,00, 0,00, 0,00 | 0,95, 0,97, 0,98, 0,98, 1,00 | 0,00 | 15.600 | 12,49 % |
| `LIVINGAPARTMENTS_AVG` | 0,00, 0,00, 0,00, 0,00, 0,00 | 0,95, 0,96, 0,99, 1,00, 1,00 | 0,05 | 4.272 | 4,39 % |
| `LIVINGAREA_AVG` | 0,00, 0,00, 0,00, 0,00, 0,00 | 0,99, 0,99, 1,00, 1,00, 1,00 | 0,00 | 284 | 0,19 % |
| `NONLIVINGAPARTMENTS_AVG` | 0,00, 0,00, 0,00, 0,00, 0,00 | 0,97, 0,99, 0,99, 1,00, 1,00 | 0,00 | 54.549 | 58,03 % |
| `NONLIVINGAREA_AVG` | 0,00, 0,00, 0,00, 0,00, 0,00 | 0,96, 0,98, 0,98, 1,00, 1,00 | 0,00 | 58.735 | 42,61 % |
| `APARTMENTS_MODE` | 0,00, 0,00, 0,00, 0,00, 0,00 | 0,99, 0,99, 0,99, 1,00, 1,00 | 0,08 | 7.522 | 4,97 % |
| `BASEMENTAREA_MODE` | 0,00, 0,00, 0,00, 0,00, 0,00 | 0,96, 0,98, 0,98, 0,99, 1,00 | 0,00 | 16.598 | 13,01 % |
| `YEARS_BEGINEXPLUATATION_MODE` | 0,00, 0,00, 0,02, 0,05, 0,10 | 1,00, 1,00, 1,00, 1,00, 1,00 | 0,99 | 4.291 | 2,72 % |
| `YEARS_BUILD_MODE` | 0,00, 0,00, 0,01, 0,02, 0,03 | 0,97, 0,98, 0,99, 0,99, 1,00 | 0,83 | 2.960 | 2,87 % |
| `COMMONAREA_MODE` | 0,00, 0,00, 0,00, 0,00, 0,00 | 0,96, 0,97, 0,99, 1,00, 1,00 | 0,00 | 9.690 | 10,46 % |
| `ELEVATORS_MODE` | 0,00, 0,04, 0,08, 0,12, 0,16 | 0,85, 0,89, 0,93, 0,97, 1,00 | 0,00 | 89.498 | 62,32 % |
| `ENTRANCES_MODE` | 0,00, 0,03, 0,07, 0,10, 0,14 | 0,86, 0,90, 0,93, 0,97, 1,00 | 0,14 | 36.041 | 23,61 % |
| `FLOORSMAX_MODE` | 0,00, 0,04, 0,08, 0,12, 0,17 | 0,83, 0,88, 0,92, 0,96, 1,00 | 0,17 | 65.550 | 42,43 % |
| `FLOORSMIN_MODE` | 0,00, 0,04, 0,08, 0,12, 0,17 | 0,83, 0,88, 0,92, 0,96, 1,00 | 0,21 | 34.403 | 34,80 % |
| `LANDAREA_MODE` | 0,00, 0,00, 0,00, 0,00, 0,00 | 0,96, 0,97, 0,97, 0,99, 1,00 | 0,00 | 17.453 | 13,97 % |
| `LIVINGAPARTMENTS_MODE` | 0,00, 0,00, 0,00, 0,00, 0,00 | 0,98, 0,98, 0,98, 0,98, 1,00 | 0,06 | 4.931 | 5,07 % |
| `LIVINGAREA_MODE` | 0,00, 0,00, 0,00, 0,00, 0,00 | 0,99, 0,99, 0,99, 0,99, 1,00 | 0,00 | 444 | 0,29 % |
| `NONLIVINGAPARTMENTS_MODE` | 0,00, 0,00, 0,01, 0,01, 0,02 | 0,95, 0,96, 0,98, 1,00, 1,00 | 0,00 | 59.255 | 63,04 % |
| `NONLIVINGAREA_MODE` | 0,00, 0,00, 0,00, 0,00, 0,00 | 0,98, 0,98, 0,99, 0,99, 1,00 | 0,00 | 67.126 | 48,70 % |
| `APARTMENTS_MEDI` | 0,00, 0,00, 0,00, 0,00, 0,00 | 0,99, 0,99, 1,00, 1,00, 1,00 | 0,08 | 7.109 | 4,69 % |
| `BASEMENTAREA_MEDI` | 0,00, 0,00, 0,00, 0,00, 0,00 | 0,97, 0,97, 0,97, 0,99, 1,00 | 0,00 | 14.991 | 11,75 % |
| `YEARS_BEGINEXPLUATATION_MEDI` | 0,00, 0,02, 0,04, 0,10, 0,10 | 1,00, 1,00, 1,00, 1,00, 1,00 | 0,99 | 4.314 | 2,74 % |
| `YEARS_BUILD_MEDI` | 0,00, 0,00, 0,01, 0,01, 0,02 | 0,97, 0,98, 0,99, 0,99, 1,00 | 0,83 | 2.994 | 2,91 % |
| `COMMONAREA_MEDI` | 0,00, 0,00, 0,00, 0,00, 0,00 | 0,96, 0,97, 0,99, 1,00, 1,00 | 0,00 | 8.691 | 9,38 % |
| `ELEVATORS_MEDI` | 0,00, 0,02, 0,04, 0,06, 0,08 | 0,88, 0,90, 0,92, 0,96, 1,00 | 0,00 | 87.026 | 60,59 % |
| `ENTRANCES_MEDI` | 0,00, 0,02, 0,03, 0,05, 0,07 | 0,86, 0,90, 0,93, 0,97, 1,00 | 0,14 | 35.535 | 23,27 % |
| `FLOORSMAX_MEDI` | 0,00, 0,02, 0,04, 0,06, 0,08 | 0,92, 0,94, 0,96, 0,98, 1,00 | 0,17 | 63.607 | 41,17 % |
| `FLOORSMIN_MEDI` | 0,00, 0,02, 0,04, 0,06, 0,08 | 0,88, 0,92, 0,96, 0,98, 1,00 | 0,21 | 33.737 | 34,12 % |
| `LANDAREA_MEDI` | 0,00, 0,00, 0,00, 0,00, 0,00 | 0,96, 0,97, 0,99, 0,99, 1,00 | 0,00 | 15.919 | 12,74 % |
| `LIVINGAPARTMENTS_MEDI` | 0,00, 0,00, 0,00, 0,00, 0,00 | 0,93, 0,95, 0,97, 0,98, 1,00 | 0,05 | 4.500 | 4,62 % |
| `LIVINGAREA_MEDI` | 0,00, 0,00, 0,00, 0,00, 0,00 | 0,99, 0,99, 1,00, 1,00, 1,00 | 0,00 | 299 | 0,20 % |
| `NONLIVINGAPARTMENTS_MEDI` | 0,00, 0,00, 0,00, 0,01, 0,01 | 0,96, 0,98, 0,99, 1,00, 1,00 | 0,00 | 56.097 | 59,68 % |
| `NONLIVINGAREA_MEDI` | 0,00, 0,00, 0,00, 0,00, 0,00 | 0,98, 0,98, 0,98, 1,00, 1,00 | 0,00 | 60.954 | 44,22 % |
| `TOTALAREA_MODE` | 0,00, 0,00, 0,00, 0,00, 0,00 | 0,98, 0,99, 0,99, 1,00, 1,00 | 0,00 | 582 | 0,37 % |
| `OBS_30_CNT_SOCIAL_CIRCLE` | 0,00, 1,00, 2,00, 3,00, 4,00 | 28,00, 29,00, 30,00, 47,00, 348,00 | 0,00 | 163.910 | 53,48 % |
| `DEF_30_CNT_SOCIAL_CIRCLE` | 0,00, 1,00, 2,00, 3,00, 4,00 | 5,00, 6,00, 7,00, 8,00, 34,00 | 0,00 | 271.324 | 88,53 % |
| `OBS_60_CNT_SOCIAL_CIRCLE` | 0,00, 1,00, 2,00, 3,00, 4,00 | 28,00, 29,00, 30,00, 47,00, 344,00 | 0,00 | 164.666 | 53,73 % |
| `DEF_60_CNT_SOCIAL_CIRCLE` | 0,00, 1,00, 2,00, 3,00, 4,00 | 4,00, 5,00, 6,00, 7,00, 24,00 | 0,00 | 280.721 | 91,59 % |
| `DAYS_LAST_PHONE_CHANGE` | -4292,00, -4185,00, -4173,00, -4153,00, -4131,00 | -4,00, -3,00, -2,00, -1,00, 0,00 | 0,00 | 37.672 | 12,25 % |
| `FLAG_DOCUMENT_2` | 0,00, 1,00 | 0,00, 1,00 | 0,00 | 307.498 | 100,00 % |
| `FLAG_DOCUMENT_3` | 0,00, 1,00 | 0,00, 1,00 | 1,00 | 218.340 | 71,00 % |
| `FLAG_DOCUMENT_4` | 0,00, 1,00 | 0,00, 1,00 | 0,00 | 307.486 | 99,99 % |
| `FLAG_DOCUMENT_5` | 0,00, 1,00 | 0,00, 1,00 | 0,00 | 302.863 | 98,49 % |
| `FLAG_DOCUMENT_6` | 0,00, 1,00 | 0,00, 1,00 | 0,00 | 280.433 | 91,19 % |
| `FLAG_DOCUMENT_7` | 0,00, 1,00 | 0,00, 1,00 | 0,00 | 307.452 | 99,98 % |
| `FLAG_DOCUMENT_8` | 0,00, 1,00 | 0,00, 1,00 | 0,00 | 282.487 | 91,86 % |
| `FLAG_DOCUMENT_9` | 0,00, 1,00 | 0,00, 1,00 | 0,00 | 306.313 | 99,61 % |
| `FLAG_DOCUMENT_10` | 0,00, 1,00 | 0,00, 1,00 | 0,00 | 307.504 | 100,00 % |
| `FLAG_DOCUMENT_11` | 0,00, 1,00 | 0,00, 1,00 | 0,00 | 306.308 | 99,61 % |
| `FLAG_DOCUMENT_12` | 0,00, 1,00 | 0,00, 1,00 | 0,00 | 307.509 | 100,00 % |
| `FLAG_DOCUMENT_13` | 0,00, 1,00 | 0,00, 1,00 | 0,00 | 306.427 | 99,65 % |
| `FLAG_DOCUMENT_14` | 0,00, 1,00 | 0,00, 1,00 | 0,00 | 306.608 | 99,71 % |
| `FLAG_DOCUMENT_15` | 0,00, 1,00 | 0,00, 1,00 | 0,00 | 307.139 | 99,88 % |
| `FLAG_DOCUMENT_16` | 0,00, 1,00 | 0,00, 1,00 | 0,00 | 304.458 | 99,01 % |
| `FLAG_DOCUMENT_17` | 0,00, 1,00 | 0,00, 1,00 | 0,00 | 307.429 | 99,97 % |
| `FLAG_DOCUMENT_18` | 0,00, 1,00 | 0,00, 1,00 | 0,00 | 305.011 | 99,19 % |
| `FLAG_DOCUMENT_19` | 0,00, 1,00 | 0,00, 1,00 | 0,00 | 307.328 | 99,94 % |
| `FLAG_DOCUMENT_20` | 0,00, 1,00 | 0,00, 1,00 | 0,00 | 307.355 | 99,95 % |
| `FLAG_DOCUMENT_21` | 0,00, 1,00 | 0,00, 1,00 | 0,00 | 307.408 | 99,97 % |
| `AMT_REQ_CREDIT_BUREAU_HOUR` | 0,00, 1,00, 2,00, 3,00, 4,00 | 0,00, 1,00, 2,00, 3,00, 4,00 | 0,00 | 264.366 | 99,39 % |
| `AMT_REQ_CREDIT_BUREAU_DAY` | 0,00, 1,00, 2,00, 3,00, 4,00 | 4,00, 5,00, 6,00, 8,00, 9,00 | 0,00 | 264.503 | 99,44 % |
| `AMT_REQ_CREDIT_BUREAU_WEEK` | 0,00, 1,00, 2,00, 3,00, 4,00 | 4,00, 5,00, 6,00, 7,00, 8,00 | 0,00 | 257.456 | 96,79 % |
| `AMT_REQ_CREDIT_BUREAU_MON` | 0,00, 1,00, 2,00, 3,00, 4,00 | 19,00, 22,00, 23,00, 24,00, 27,00 | 0,00 | 222.233 | 83,55 % |
| `AMT_REQ_CREDIT_BUREAU_QRT` | 0,00, 1,00, 2,00, 3,00, 4,00 | 6,00, 7,00, 8,00, 19,00, 261,00 | 0,00 | 215.417 | 80,99 % |
| `AMT_REQ_CREDIT_BUREAU_YEAR` | 0,00, 1,00, 2,00, 3,00, 4,00 | 20,00, 21,00, 22,00, 23,00, 25,00 | 0,00 | 71.801 | 26,99 % |

### P3. Tần số cột dtype `object`

**`CODE_GENDER`** — cardinality 3

| Hạng mục | Số | Tỷ lệ |
|---|---:|---:|
| F | 202.448 | 65,83 % |
| M | 105.059 | 34,16 % |
| XNA | 4 | 0,00 % |

**`EMERGENCYSTATE_MODE`** — cardinality 2

| Hạng mục | Số | Tỷ lệ |
|---|---:|---:|
| No | 159.428 | 98,56 % |
| Yes | 2.328 | 1,44 % |

**`FLAG_OWN_CAR`** — cardinality 2

| Hạng mục | Số | Tỷ lệ |
|---|---:|---:|
| N | 202.924 | 65,99 % |
| Y | 104.587 | 34,01 % |

**`FLAG_OWN_REALTY`** — cardinality 2

| Hạng mục | Số | Tỷ lệ |
|---|---:|---:|
| Y | 213.312 | 69,37 % |
| N | 94.199 | 30,63 % |

**`FONDKAPREMONT_MODE`** — cardinality 4

| Hạng mục | Số | Tỷ lệ |
|---|---:|---:|
| reg oper account | 73.830 | 75,94 % |
| reg oper spec account | 12.080 | 12,43 % |
| not specified | 5.687 | 5,85 % |
| org spec account | 5.619 | 5,78 % |

**`HOUSETYPE_MODE`** — cardinality 3

| Hạng mục | Số | Tỷ lệ |
|---|---:|---:|
| block of flats | 150.503 | 98,23 % |
| specific housing | 1.499 | 0,98 % |
| terraced house | 1.212 | 0,79 % |

**`NAME_CONTRACT_TYPE`** — cardinality 2

| Hạng mục | Số | Tỷ lệ |
|---|---:|---:|
| Cash loans | 278.232 | 90,48 % |
| Revolving loans | 29.279 | 9,52 % |

**`NAME_EDUCATION_TYPE`** — cardinality 5

| Hạng mục | Số | Tỷ lệ |
|---|---:|---:|
| Secondary / secondary special | 218.391 | 71,02 % |
| Higher education | 74.863 | 24,34 % |
| Incomplete higher | 10.277 | 3,34 % |
| Lower secondary | 3.816 | 1,24 % |
| Academic degree | 164 | 0,05 % |

**`NAME_FAMILY_STATUS`** — cardinality 6

| Hạng mục | Số | Tỷ lệ |
|---|---:|---:|
| Married | 196.432 | 63,88 % |
| Single / not married | 45.444 | 14,78 % |
| Civil marriage | 29.775 | 9,68 % |
| Separated | 19.770 | 6,43 % |
| Widow | 16.088 | 5,23 % |
| Unknown | 2 | 0,00 % |

**`NAME_HOUSING_TYPE`** — cardinality 6

| Hạng mục | Số | Tỷ lệ |
|---|---:|---:|
| House / apartment | 272.868 | 88,73 % |
| With parents | 14.840 | 4,83 % |
| Municipal apartment | 11.183 | 3,64 % |
| Rented apartment | 4.881 | 1,59 % |
| Office apartment | 2.617 | 0,85 % |
| Co-op apartment | 1.122 | 0,36 % |

**`NAME_INCOME_TYPE`** — cardinality 8

| Hạng mục | Số | Tỷ lệ |
|---|---:|---:|
| Working | 158.774 | 51,63 % |
| Commercial associate | 71.617 | 23,29 % |
| Pensioner | 55.362 | 18,00 % |
| State servant | 21.703 | 7,06 % |
| Unemployed | 22 | 0,01 % |
| Student | 18 | 0,01 % |
| Businessman | 10 | 0,00 % |
| Maternity leave | 5 | 0,00 % |

**`NAME_TYPE_SUITE`** — cardinality 7

| Hạng mục | Số | Tỷ lệ |
|---|---:|---:|
| Unaccompanied | 248.526 | 81,16 % |
| Family | 40.149 | 13,11 % |
| Spouse, partner | 11.370 | 3,71 % |
| Children | 3.267 | 1,07 % |
| Other_B | 1.770 | 0,58 % |
| Other_A | 866 | 0,28 % |
| Group of people | 271 | 0,09 % |

**`OCCUPATION_TYPE`** — cardinality 18

| Hạng mục | Số | Tỷ lệ |
|---|---:|---:|
| Laborers | 55.186 | 26,14 % |
| Sales staff | 32.102 | 15,21 % |
| Core staff | 27.570 | 13,06 % |
| Managers | 21.371 | 10,12 % |
| Drivers | 18.603 | 8,81 % |
| High skill tech staff | 11.380 | 5,39 % |
| Accountants | 9.813 | 4,65 % |
| Medicine staff | 8.537 | 4,04 % |
| Security staff | 6.721 | 3,18 % |
| Cooking staff | 5.946 | 2,82 % |
| Cleaning staff | 4.653 | 2,20 % |
| Private service staff | 2.652 | 1,26 % |
| Low-skill Laborers | 2.093 | 0,99 % |
| Waiters/barmen staff | 1.348 | 0,64 % |
| Secretaries | 1.305 | 0,62 % |
| Realty agents | 751 | 0,36 % |
| HR staff | 563 | 0,27 % |
| IT staff | 526 | 0,25 % |

**`ORGANIZATION_TYPE`** — cardinality 58, hiển thị top 20

| Hạng mục | Số | Tỷ lệ |
|---|---:|---:|
| Business Entity Type 3 | 67.992 | 22,11 % |
| XNA | 55.374 | 18,01 % |
| Self-employed | 38.412 | 12,49 % |
| Other | 16.683 | 5,43 % |
| Medicine | 11.193 | 3,64 % |
| Business Entity Type 2 | 10.553 | 3,43 % |
| Government | 10.404 | 3,38 % |
| School | 8.893 | 2,89 % |
| Trade: type 7 | 7.831 | 2,55 % |
| Kindergarten | 6.880 | 2,24 % |
| Construction | 6.721 | 2,19 % |
| Business Entity Type 1 | 5.984 | 1,95 % |
| Transport: type 4 | 5.398 | 1,76 % |
| Trade: type 3 | 3.492 | 1,14 % |
| Industry: type 9 | 3.368 | 1,10 % |
| Industry: type 3 | 3.278 | 1,07 % |
| Security | 3.247 | 1,06 % |
| Housing | 2.958 | 0,96 % |
| Industry: type 11 | 2.704 | 0,88 % |
| Military | 2.634 | 0,86 % |

**`WALLSMATERIAL_MODE`** — cardinality 7

| Hạng mục | Số | Tỷ lệ |
|---|---:|---:|
| Panel | 66.040 | 43,69 % |
| Stone, brick | 64.815 | 42,88 % |
| Block | 9.253 | 6,12 % |
| Wooden | 5.362 | 3,55 % |
| Mixed | 2.296 | 1,52 % |
| Monolithic | 1.779 | 1,18 % |
| Others | 1.625 | 1,07 % |

**`WEEKDAY_APPR_PROCESS_START`** — cardinality 7

| Hạng mục | Số | Tỷ lệ |
|---|---:|---:|
| TUESDAY | 53.901 | 17,53 % |
| WEDNESDAY | 51.934 | 16,89 % |
| MONDAY | 50.714 | 16,49 % |
| THURSDAY | 50.591 | 16,45 % |
| FRIDAY | 50.338 | 16,37 % |
| SATURDAY | 33.852 | 11,01 % |
| SUNDAY | 16.181 | 5,26 % |

### P4. Bad rate theo hạng mục — toàn bộ cột `object`

`DESCRIPTIVE ONLY — NON-PARAMETER` · tính trên toàn bộ `application_train`

**`CODE_GENDER`**

| Hạng mục | Mẫu số | Lớp 1 | Bad rate |
|---|---:|---:|---:|
| F | 202.448 | 14.170 | 7,00 % |
| M | 105.059 | 10.655 | 10,14 % |
| XNA | 4 | 0 | 0,00 % |

**`EMERGENCYSTATE_MODE`**

| Hạng mục | Mẫu số | Lớp 1 | Bad rate |
|---|---:|---:|---:|
| No | 159.428 | 11.104 | 6,96 % |
| Yes | 2.328 | 223 | 9,58 % |

**`FLAG_OWN_CAR`**

| Hạng mục | Mẫu số | Lớp 1 | Bad rate |
|---|---:|---:|---:|
| N | 202.924 | 17.249 | 8,50 % |
| Y | 104.587 | 7.576 | 7,24 % |

**`FLAG_OWN_REALTY`**

| Hạng mục | Mẫu số | Lớp 1 | Bad rate |
|---|---:|---:|---:|
| Y | 213.312 | 16.983 | 7,96 % |
| N | 94.199 | 7.842 | 8,32 % |

**`FONDKAPREMONT_MODE`**

| Hạng mục | Mẫu số | Lớp 1 | Bad rate |
|---|---:|---:|---:|
| reg oper account | 73.830 | 5.152 | 6,98 % |
| reg oper spec account | 12.080 | 792 | 6,56 % |
| not specified | 5.687 | 429 | 7,54 % |
| org spec account | 5.619 | 327 | 5,82 % |

**`HOUSETYPE_MODE`**

| Hạng mục | Mẫu số | Lớp 1 | Bad rate |
|---|---:|---:|---:|
| block of flats | 150.503 | 10.450 | 6,94 % |
| specific housing | 1.499 | 152 | 10,14 % |
| terraced house | 1.212 | 103 | 8,50 % |

**`NAME_CONTRACT_TYPE`**

| Hạng mục | Mẫu số | Lớp 1 | Bad rate |
|---|---:|---:|---:|
| Cash loans | 278.232 | 23.221 | 8,35 % |
| Revolving loans | 29.279 | 1.604 | 5,48 % |

**`NAME_EDUCATION_TYPE`**

| Hạng mục | Mẫu số | Lớp 1 | Bad rate |
|---|---:|---:|---:|
| Secondary / secondary special | 218.391 | 19.524 | 8,94 % |
| Higher education | 74.863 | 4.009 | 5,36 % |
| Incomplete higher | 10.277 | 872 | 8,48 % |
| Lower secondary | 3.816 | 417 | 10,93 % |
| Academic degree | 164 | 3 | 1,83 % |

**`NAME_FAMILY_STATUS`**

| Hạng mục | Mẫu số | Lớp 1 | Bad rate |
|---|---:|---:|---:|
| Married | 196.432 | 14.850 | 7,56 % |
| Single / not married | 45.444 | 4.457 | 9,81 % |
| Civil marriage | 29.775 | 2.961 | 9,94 % |
| Separated | 19.770 | 1.620 | 8,19 % |
| Widow | 16.088 | 937 | 5,82 % |
| Unknown | 2 | 0 | 0,00 % |

**`NAME_HOUSING_TYPE`**

| Hạng mục | Mẫu số | Lớp 1 | Bad rate |
|---|---:|---:|---:|
| House / apartment | 272.868 | 21.272 | 7,80 % |
| With parents | 14.840 | 1.736 | 11,70 % |
| Municipal apartment | 11.183 | 955 | 8,54 % |
| Rented apartment | 4.881 | 601 | 12,31 % |
| Office apartment | 2.617 | 172 | 6,57 % |
| Co-op apartment | 1.122 | 89 | 7,93 % |

**`NAME_INCOME_TYPE`**

| Hạng mục | Mẫu số | Lớp 1 | Bad rate |
|---|---:|---:|---:|
| Working | 158.774 | 15.224 | 9,59 % |
| Commercial associate | 71.617 | 5.360 | 7,48 % |
| Pensioner | 55.362 | 2.982 | 5,39 % |
| State servant | 21.703 | 1.249 | 5,75 % |
| Unemployed | 22 | 8 | 36,36 % |
| Student | 18 | 0 | 0,00 % |
| Businessman | 10 | 0 | 0,00 % |
| Maternity leave | 5 | 2 | 40,00 % |

**`NAME_TYPE_SUITE`**

| Hạng mục | Mẫu số | Lớp 1 | Bad rate |
|---|---:|---:|---:|
| Unaccompanied | 248.526 | 20.337 | 8,18 % |
| Family | 40.149 | 3.009 | 7,49 % |
| Spouse, partner | 11.370 | 895 | 7,87 % |
| Children | 3.267 | 241 | 7,38 % |
| Other_B | 1.770 | 174 | 9,83 % |
| Other_A | 866 | 76 | 8,78 % |
| Group of people | 271 | 23 | 8,49 % |

**`OCCUPATION_TYPE`**

| Hạng mục | Mẫu số | Lớp 1 | Bad rate |
|---|---:|---:|---:|
| Laborers | 55.186 | 5.838 | 10,58 % |
| Sales staff | 32.102 | 3.092 | 9,63 % |
| Core staff | 27.570 | 1.738 | 6,30 % |
| Managers | 21.371 | 1.328 | 6,21 % |
| Drivers | 18.603 | 2.107 | 11,33 % |
| High skill tech staff | 11.380 | 701 | 6,16 % |
| Accountants | 9.813 | 474 | 4,83 % |
| Medicine staff | 8.537 | 572 | 6,70 % |
| Security staff | 6.721 | 722 | 10,74 % |
| Cooking staff | 5.946 | 621 | 10,44 % |
| Cleaning staff | 4.653 | 447 | 9,61 % |
| Private service staff | 2.652 | 175 | 6,60 % |
| Low-skill Laborers | 2.093 | 359 | 17,15 % |
| Waiters/barmen staff | 1.348 | 152 | 11,28 % |
| Secretaries | 1.305 | 92 | 7,05 % |
| Realty agents | 751 | 59 | 7,86 % |
| HR staff | 563 | 36 | 6,39 % |
| IT staff | 526 | 34 | 6,46 % |

**`ORGANIZATION_TYPE`**

| Hạng mục | Mẫu số | Lớp 1 | Bad rate |
|---|---:|---:|---:|
| Business Entity Type 3 | 67.992 | 6.323 | 9,30 % |
| XNA | 55.374 | 2.990 | 5,40 % |
| Self-employed | 38.412 | 3.908 | 10,17 % |
| Other | 16.683 | 1.275 | 7,64 % |
| Medicine | 11.193 | 737 | 6,58 % |
| Business Entity Type 2 | 10.553 | 900 | 8,53 % |
| Government | 10.404 | 726 | 6,98 % |
| School | 8.893 | 526 | 5,91 % |
| Trade: type 7 | 7.831 | 740 | 9,45 % |
| Kindergarten | 6.880 | 484 | 7,03 % |
| Construction | 6.721 | 785 | 11,68 % |
| Business Entity Type 1 | 5.984 | 487 | 8,14 % |
| Transport: type 4 | 5.398 | 501 | 9,28 % |
| Trade: type 3 | 3.492 | 361 | 10,34 % |
| Industry: type 9 | 3.368 | 225 | 6,68 % |
| Industry: type 3 | 3.278 | 348 | 10,62 % |
| Security | 3.247 | 324 | 9,98 % |
| Housing | 2.958 | 235 | 7,94 % |
| Industry: type 11 | 2.704 | 234 | 8,65 % |
| Military | 2.634 | 135 | 5,13 % |

**`WALLSMATERIAL_MODE`**

| Hạng mục | Mẫu số | Lớp 1 | Bad rate |
|---|---:|---:|---:|
| Panel | 66.040 | 4.192 | 6,35 % |
| Stone, brick | 64.815 | 4.800 | 7,41 % |
| Block | 9.253 | 650 | 7,02 % |
| Wooden | 5.362 | 520 | 9,70 % |
| Mixed | 2.296 | 173 | 7,53 % |
| Monolithic | 1.779 | 84 | 4,72 % |
| Others | 1.625 | 135 | 8,31 % |

**`WEEKDAY_APPR_PROCESS_START`**

| Hạng mục | Mẫu số | Lớp 1 | Bad rate |
|---|---:|---:|---:|
| TUESDAY | 53.901 | 4.501 | 8,35 % |
| WEDNESDAY | 51.934 | 4.238 | 8,16 % |
| MONDAY | 50.714 | 3.934 | 7,76 % |
| THURSDAY | 50.591 | 4.098 | 8,10 % |
| FRIDAY | 50.338 | 4.101 | 8,15 % |
| SATURDAY | 33.852 | 2.670 | 7,89 % |
| SUNDAY | 16.181 | 1.283 | 7,93 % |

---

**STEP 1.2 — tài liệu mô tả. Không quyết định tiền xử lý, không kết luận rò rỉ, không chọn
feature, không tham số mô hình.**
