# Kế hoạch thực thi STEP 1.3

**Trạng thái:** **`[OWNER-CHỐT]` — PLAN LOCKED** · **EXECUTION NOT STARTED**
**Ngày Owner chốt:** 2026-09-27
**Ngày lập:** 2026-09-27
**Baseline:** `HEAD = 49cfa61` · DEC 48 · `DEC-049+` 0 · `[CHƯA CHỐT]` 8
**Hợp đồng:** [chung](hop-dong-chung-step-1-3-1-5.md) · [phụ lục 1.3](phu-luc-step-1-3-bureau.md) — cả hai **đã khoá** ở `49cfa61`

> Tài liệu này **không nhắc lại** hợp đồng. Nó chỉ bổ sung phần hợp đồng chưa mô tả: chiến lược tính
> toán, lược đồ evidence, cấu trúc báo cáo, trình tự Pha, và **hai điểm cần Owner quyết**.

---

## 0. Hai quyết định của Owner — đã chốt

### D1 — G1 chỉ sàng lọc cột đo lường · `[OWNER-CHỐT]`

> **G1 chỉ screening measurement columns. Structural identifier và key column không phải measurement
> variable, và không được đưa vào sentinel/anomaly inventory của G1.**

#### Quy tắc, suy từ metadata nguồn — không hard-code danh sách mới

```python
loai_tru = set(RAW_FILE_SPECS[ten_file].key_columns)
if config.TARGET_COLUMN in df.columns:
    loai_tru.add(config.TARGET_COLUMN)
```

`[QUAN SÁT]` Danh sách sinh ra từ `src/loading.py`, không phải từ một hằng số mới:

| Bảng | `key_columns` trong `RAW_FILE_SPECS` | G1 loại trừ |
|---|---|---|
| `bureau.csv` | `SK_ID_CURR`, `SK_ID_BUREAU` | **`SK_ID_CURR`, `SK_ID_BUREAU`** |
| `bureau_balance.csv` | `SK_ID_BUREAU` | **`SK_ID_BUREAU`** |
| `application_train.csv` | `SK_ID_CURR`, `TARGET` | *(tham chiếu, xem dưới)* |

`[HỆ QUẢ]` **Quy tắc metadata tái lập đúng hành vi của STEP 1.2 mà không chạm vào nó.** Ở STEP 1.2,
danh sách loại trừ là `(config.ID_COLUMN, config.TARGET_COLUMN)` = `{SK_ID_CURR, TARGET}`. Metadata
của `application_train.csv` cho `key_columns = ("SK_ID_CURR", "TARGET")` — **cùng một tập**. Đây là
tổng quát hoá nhất quán, không phải quy tắc mới mâu thuẫn với quyết định cũ.

`scripts/khao_sat_application_train.py` **không được sửa**. STEP 1.2 đã đóng.

#### Không mở rộng loại trừ

`[OWNER-CHỐT]` **Không** loại trừ: mọi cột hạng mục · mọi cột nhị phân · mọi cột bị chặn · bất kỳ cột
nào chỉ vì G1 có thể sinh dương tính giả.

`[HỆ QUẢ]` Failure mode của `mode == min/max` trên biến nhị phân và biến bị chặn — đã ghi nhận ở
STEP 1.2 — **vẫn còn** và **vẫn không được vá** ở STEP 1.3. Nó là hạn chế phương pháp đã bàn giao cho
PHASE 2, không phải việc của STEP này.

**Không tạo DEC. Không sửa `docs/quyet-dinh-da-chot.md`. Đây là quy tắc triển khai G1 của STEP 1.3.**

### D2 — Figure 07 giữ nguyên, thêm gate trước khi render · `[OWNER-CHỐT]`

Figure `07-balance-status` vẽ **TOÀN BỘ** giá trị `STATUS`, đúng như inventory đã duyệt.

**Tuyệt đối không** tự đổi sang top-N · top-k · nhóm `Other` · bất kỳ hình thức rút gọn nào, trong cả
plan lẫn cook.

#### Gate trước khi render — bắt buộc

| Bước | |
|---|---|
| 1 | Đo **cardinality của `STATUS` trên toàn bộ dữ liệu** |
| 2 | Kiểm figure có đọc được hay không |
| 3a | Cardinality bình thường, figure đọc được → **render TOÀN BỘ `STATUS`** |
| 3b | Cardinality bất thường khiến figure không đọc được → **STOP execution tại gate này**, báo Owner, **không tự đổi figure** |

`[HỆ QUẢ]` Gate đặt **trước** bước render, không phải sau. Nếu chạm nhánh 3b thì execution dừng ở Pha
6 và chờ Owner, chứ không render một hình không đọc được rồi báo sau.

**Không sửa figure inventory trong hợp đồng.**

## 1. Input

| Input | Đường dẫn | Dùng để | Ghi |
|---|---|---|---|
| Dữ liệu thô | `data/raw/bureau.csv` | toàn bộ số liệu bảng ENTITY | **không bao giờ** |
| Dữ liệu thô | `data/raw/bureau_balance.csv` | toàn bộ số liệu bảng PANEL | **không bao giờ** |
| Khóa tham chiếu | `data/raw/application_train.csv` — **chỉ cột `SK_ID_CURR`** | mẫu số độ phủ K8 | **không bao giờ** |
| Từ điển | `docs/tu-dien-du-lieu.md` §7.2, §7.3 | ngữ nghĩa cột | không |
| Đặc tả | `src/loading.py` `RAW_FILE_SPECS` | cổng Layer 2 | không |
| Hằng số | `src/config.py`, `src/paths.py` | `TARGET_COLUMN`, `ID_COLUMN`, `DATA_RAW` | không |
| Xuất xứ | `data/raw/CHECKSUMS.txt` | SHA-256 trước và sau | không |

`[HỆ QUẢ]` `application_train.csv` chỉ được đọc **một cột duy nhất** `SK_ID_CURR`, bằng `usecols`, và
**chỉ để làm mẫu số 307.511**. Không đọc `TARGET`. Không đọc cột nào khác.

### Kỳ vọng hình dạng

| Bảng | Dòng | Cột |
|---|---:|---:|
| `bureau` | 1.716.428 | 17 |
| `bureau_balance` | 27.299.925 | 3 |

---

## 2. Chiến lược tính toán trên toàn bộ dữ liệu

### 2.1. Bộ nhớ — đo được, không cần chunk

`[QUAN SÁT]` Ước tính với dtype hẹp:

| Cột | dtype | Bộ nhớ |
|---|---|---:|
| `SK_ID_BUREAU` | `int32` | 104 MB |
| `MONTHS_BALANCE` | `int8` | 26 MB |
| `STATUS` | `category` | 26 MB |
| **`bureau_balance` tổng** | | **≈ 156 MB** |
| `bureau` 17 cột | hỗn hợp | ≈ 220 MB |

`[ĐỀ XUẤT]` **Nạp đủ cả hai bảng.** 27,3 triệu dòng nghe lớn nhưng `bureau_balance` **chỉ có 3 cột**;
với dtype hẹp nó nhẹ hơn `application_train` của STEP 1.2. Dùng dtype mặc định `int64` + `object` sẽ
tốn gấp khoảng 10 lần — đó mới là thứ phải tránh, không phải số dòng.

**Không chunked scan cho STEP 1.3.** Đo bộ nhớ đỉnh ở Pha 1; chỉ chuyển sang chunk **nếu đo được là
cần** — YAGNI, đúng mục 15 hợp đồng chung.

### 2.2. dtype khai báo tường minh

```
bureau_balance:  SK_ID_BUREAU=int32 · MONTHS_BALANCE=int8 · STATUS=object→category
bureau:          SK_ID_CURR=int32 · SK_ID_BUREAU=int32 · các cột còn lại khai theo từ điển
```

`[HỆ QUẢ]` dtype tường minh phục vụ **hai** mục đích: giảm bộ nhớ, và làm dtype **deterministic** —
không phụ thuộc suy luận của pandas trên dữ liệu.

`STATUS` đọc dưới dạng `object` rồi chuyển `category` với **danh mục sắp xếp tường minh**, không để
pandas tự quyết thứ tự — nếu không, mã hoá category có thể đổi giữa các lần chạy.

### 2.3. Phép toán khóa — dùng `pandas.Index`, không dùng `set` của Python

`[HỆ QUẢ]` Tập `SK_ID_BUREAU` phân biệt có cỡ triệu. Một `set` Python chứa hàng triệu `int` tốn hàng
trăm MB và **iterate không deterministic** dưới `PYTHONHASHSEED` khác nhau. Dùng `pd.Index` với
`.difference()`, `.intersection()`, `.isin()` — vừa nhẹ, vừa có thứ tự xác định.

| Đại lượng | Cách tính |
|---|---|
| K6a mồ côi | `Index(bb.SK_ID_BUREAU.unique()).difference(Index(b.SK_ID_BUREAU.unique()))` |
| K7a cha không con | `.difference()` theo chiều ngược lại |
| K5a tháng / khoản vay | `bb.groupby("SK_ID_BUREAU").size()` → mô tả **phân bố** của chuỗi đếm này |
| K5b khoản vay / khách | `b.groupby("SK_ID_CURR").size()` → tương tự |
| K8a độ phủ trực tiếp | `b.SK_ID_CURR.nunique()` / 307.511 |
| K8b độ phủ gián tiếp | xem 2.4 |

`[HỆ QUẢ]` K5a và K5b sinh ra một **chuỗi đếm**, rồi ta mô tả **phân bố của chuỗi đếm đó**. Đây là
`cardinality ở grain hiện tại` — được phép theo mục 4 hợp đồng. Nó **không** phải aggregation feature
vì không gộp giá trị của một cột đo lường nào.

### 2.4. K8b — phép nối hai chặng, chỉ mang khóa

```
1. distinct_bureau = Index(bureau_balance.SK_ID_BUREAU.unique())
2. mapping         = bureau[["SK_ID_BUREAU", "SK_ID_CURR"]]        ← CHỈ hai cột khóa
3. khop            = mapping[mapping.SK_ID_BUREAU.isin(distinct_bureau)]
4. ket qua         = khop.SK_ID_CURR.nunique()                     ← MỘT con số
```

`[HỆ QUẢ]` Bước 2 lấy **đúng hai cột khóa**. Không cột đo lường nào đi qua phép nối. Đầu ra là **một
số đếm**. Đúng sáu trường join registry đã khai trong phụ lục 1.3.

**Cấm tuyệt đối:** join trực tiếp `bureau_balance` → `application_train`. Hai bảng không có khóa
chung.

### 2.5. Ước tính thời gian

| Việc | Ước tính |
|---|---:|
| Đọc `bureau` | ~10 s |
| Đọc `bureau_balance` | ~40–60 s |
| `duplicated()` trên 27,3 triệu × 2 cột | ~20–30 s |
| Nhóm A/C/D/E/F/G/K | ~20–30 s |
| 11 figure | ~15 s |
| **Một build** | **~2–2,5 phút** |
| **Ba build determinism** | **~7 phút** |

---

## 3. Lược đồ evidence

`docs/evidence/02-khao-sat-bureau/evidence.json` — một file, hai khối bảng tách rõ.

```
provenance      NGAY_LAP, 3 file thô + SHA-256 từng file, script + SHA-256,
                từ điển, phiên bản Python/pandas/numpy/matplotlib,
                raw_integrity, nhãn DESCRIPTIVE ONLY - NON-PARAMETER
bang.bureau         A · C · D · E · F · G
bang.bureau_balance A · C · D · E · F · G
K                   K1…K9, chung cho cả hai bảng vì K là quan hệ
join_registry       sáu trường cho từng phép nối/đối chiếu khóa
figures             11 tên file
```

`[HỆ QUẢ]` Tách `bang.bureau` và `bang.bureau_balance` là bắt buộc — **không trộn**. Hai bảng khác
hạt; trộn số liệu của chúng là lỗi hạt nghiêm trọng nhất mà R1 của phụ lục cảnh báo.

`K` đặt ở cấp ngoài vì nó mô tả **quan hệ giữa** các bảng, không thuộc riêng bảng nào.

---

## 4. Cấu trúc báo cáo

`docs/02-khao-sat-bureau.md`

| Mục | Nội dung |
|---|---|
| Đầu tài liệu | Cảnh báo **`NON-PARAMETER`** — bắt buộc ở đầu, không đặt phụ lục |
| 0 | Xuất xứ |
| 1 | **Hạt dữ liệu và quan hệ** — khai báo hạt trước mọi con số |
| 2 | `bureau` — A · C · D · E · F |
| 3 | `bureau_balance` — A · C · D · E · F |
| 4 | **K — quan hệ khóa và độ phủ**, kèm **join registry** sáu trường |
| 5 | **G — anomaly inventory**, hai bảng tách riêng |
| 6 | Findings |
| 7 | **Bàn giao** — gom riêng cho STEP 1.6, 1.7, 1.8 và PHASE 2 |
| Phụ lục | Schema đầy đủ, thống kê từng cột, bảng tần số |

`[HỆ QUẢ]` Mục 1 đứng **trước** mọi số liệu. Đó là biện pháp chống R1: người đọc biết hạt trước khi
nhìn con số, nên không đọc nhầm thống kê hạt tháng thành thống kê khách hàng.

---

## 5. Determinism

| | |
|---|---|
| `NGAY_LAP` | **`2026-09-27`** — `[OWNER-CHỐT]`, hằng số trong script |
| Cấm | `datetime.now()` · `date.today()` · runtime timestamp · suy ngày từ filesystem hoặc Git |
| Sampling | **không dùng cho bất kỳ chỉ số nào**, kể cả figure. Toàn bộ 11 figure vẽ từ dữ liệu đầy đủ |
| Kiểm | 3 build · `PYTHONHASHSEED` 0 và 1 · báo cáo + evidence **byte-identical** · 12 PNG byte-identical env-scoped |

`[HỆ QUẢ]` STEP 1.3 **không cần** sampling cho figure nào: 11 figure đều là missingness, tần số, phân
bố hoặc đếm — tính được trên toàn bộ dữ liệu. Nên mục "sampling cho visualization" của hợp đồng
**không kích hoạt** ở STEP này.

Rủi ro determinism riêng: thứ tự danh mục `category` của `STATUS`. Xử lý ở 2.2.

---

## 6. Validation

Bốn layer theo hợp đồng chung, cộng phần riêng của STEP 1.3:

| Layer | Riêng STEP 1.3 |
|---|---|
| **2** | 9 gate của phụ lục mục 8, trong đó **2.7** cưỡng chế `bureau_balance` **không** có `SK_ID_CURR` |
| **3** | K6a + khớp ≤ tổng distinct · K8a ≤ 307.511 · K8b ≤ 307.511 · K8b ≤ K8a |
| **4** | đúng **11** figure · join registry đủ **sáu trường** mỗi phép nối · **0** phép nối ngoài đăng ký |

`[HỆ QUẢ]` **K8b ≤ K8a** là bất biến đáng giá: khách hàng được `bureau_balance` phủ là **tập con**
của khách hàng được `bureau` phủ, vì đường đi bắt buộc qua `bureau`. Vi phạm nghĩa là logic nối sai.

### Gate cấm thao tác — AST là lưới an toàn, **không** phải bằng chứng đủ

`[OWNER-CHỐT]` Không được coi việc tìm `.sum()` · `.mean()` · `.agg()` · `.merge()` bằng AST là bằng
chứng đủ để kết luận có hay không có aggregation leakage.

`[HỆ QUẢ]` Lý do: **đếm dòng, missingness, boolean mask và cardinality đều hợp pháp dùng phép toán
aggregation ở hạt hiện tại.** `df[col].isna().sum()` là `.sum()` nhưng là missingness — được phép.
`groupby("SK_ID_BUREAU").size()` là aggregation nhưng là cardinality — được phép. Một checker chỉ đếm
tên hàm sẽ báo động sai hàng loạt, đúng như năm lần validator sai ở STEP 1.1 và 1.2.

Điều bị cấm là **mang measurement từ hạt thấp lên hạt cao để tạo feature**, không phải bản thân phép
toán.

#### Tầng 1 — AST, lưới an toàn

| # | |
|---|---|
| 1 | Liệt kê **mọi** lời gọi `.merge(` · `.join(` và đối chiếu với **join registry** |
| 2 | Liệt kê **mọi** `groupby(...).agg/sum/mean/max/min` kèm khóa nhóm và cột bị gộp |
| 3 | Script không đọc đồng hồ, tên máy, thư mục làm việc |
| 4 | **0** ghi vào `data/processed`, `data/interim`, `artifacts`, `data/raw` |

Tầng 1 **sinh ra danh sách để thẩm định**, không tự kết luận.

#### Tầng 2 — thẩm định ngữ nghĩa, bắt buộc

Mỗi mục tầng 1 phải được xét đủ **sáu chiều**:

| Chiều | Câu hỏi |
|---|---|
| `grain` | phép toán này ở hạt nào, kết quả ở hạt nào |
| `join registry` | nếu là join, nó có trong registry với đủ sáu trường không |
| `intent` | nó phục vụ nhóm phân tích nào |
| `purpose` | `structural` / `key_relationship` / `coverage`, hay là gì khác |
| `output_purpose` | đầu ra dùng để **đếm** hay **kiểm toàn vẹn**, hay để tạo biến |
| `column provenance` | cột bị gộp là **khóa** hay là **cột đo lường** |

Phép toán **hợp lệ** khi kết quả ở lại hạt hiện tại, hoặc khi cột bị gộp là khóa và đầu ra là số đếm.
Phép toán **vi phạm** khi một **cột đo lường** bị gộp lên hạt cao hơn và kết quả trở thành một biến
gắn với thực thể.

#### Tầng 3 — kiểm tra tài liệu

| # | |
|---|---|
| 1 | Báo cáo **0** từ bị cấm |
| 2 | **0** kết luận rò rỉ · **0** định nghĩa cột thời gian |
| 3 | Join registry xuất hiện đủ trong **cả** báo cáo lẫn evidence |

---

## 7. Trình tự Pha

| Pha | Nội dung | Gate |
|---|---|---|
| **0** | `verify_raw_data()` tiền kiểm · `git status` · xác nhận baseline | 8/8 SHA-256 |
| **1** | `scripts/khao_sat_chung.py` — harness; **đo bộ nhớ đỉnh** khi nạp `bureau_balance` | determinism trên file rỗng · bộ nhớ trong ngưỡng |
| **2** | `khao_sat_bureau.py`: nạp hai bảng, **Layer 2 chín gate** | lệch = BLOCK |
| **3** | Nhóm **A · C · D · E · F** cho cả hai bảng | Layer 3 |
| **4** | Nhóm **K** — K1…K9, join registry | K8b ≤ K8a |
| **5** | Nhóm **G** — anomaly, hai bảng tách riêng | 5 trường + `handoff` |
| **6** | 11 figure | đúng 11, khớp danh sách |
| **7** | Render báo cáo · Layer 4 · determinism 3 build · `verify_raw_data()` hậu kiểm | toàn bộ PASS |
| **8** | `README.md` + `nhat-ky-thuc-thi.md` · checkpoint commit | **Owner cho phép** · stage tường minh · **không push** |

### Điều kiện BLOCK

`verify_raw_data()` không đạt · bất kỳ gate Layer 2 nào lệch · một biến trong 11 figure không tồn tại
· `K8b > K8a` · determinism fail · bộ nhớ vượt ngưỡng khiến phải đổi chiến lược · validator báo lỗi
mà chưa xác định được là lỗi validator hay lỗi tài liệu.

---

## 8. Ma trận file

### Tạo khi cook

| File | |
|---|---|
| `scripts/khao_sat_chung.py` | harness dùng chung cho 1.3–1.5 |
| `scripts/khao_sat_bureau.py` | analyzer STEP 1.3 |
| `docs/02-khao-sat-bureau.md` | báo cáo |
| `docs/evidence/02-khao-sat-bureau/evidence.json` | evidence |
| `docs/evidence/02-khao-sat-bureau/figures/01…11-*.png` | 11 figure |

### Sửa ở Pha 8

`README.md` · `plans/260925-roadmap-phase-0-10/nhat-ky-thuc-thi.md`

### Tuyệt đối không chạm

`data/raw/**` · `src/**` · `tests/**` · `requirements.*` · `.gitignore` ·
`docs/quyet-dinh-da-chot.md` · `docs/00-pham-vi-du-an.md` · `docs/tu-dien-du-lieu.md` ·
`plans/.../plan.md` · `plans/.../hop-dong-thuc-thi-step-1-2.md` ·
**`scripts/khao_sat_application_train.py`** · **`docs/01-khao-sat-application-train.md`** ·
**`docs/evidence/01-khao-sat-application-train/**`** · bốn file hợp đồng đã khoá ở `49cfa61` ·
`docs/khao-sat-chi-so-credit-scoring.md` · `docs/tieu-chi-danh-gia-du-an.md`

### Checkpoint commit

Một commit duy nhất sau khi toàn bộ validation PASS, stage theo path tường minh, **không push**.
Message dự kiến: `feat: complete phase 1 step 1.3 eda bureau`.

---

## 9. Definition of Done

**18 mục** của hợp đồng chung, cộng **7 mục** riêng ở phụ lục 1.3 mục 12, cộng:

| # | |
|---|---|
| 1 | Join registry đủ **sáu trường** cho mọi phép nối, có trong cả báo cáo lẫn evidence |
| 2 | Bất biến **K8b ≤ K8a** PASS |
| 3 | Evidence tách rõ `bang.bureau` và `bang.bureau_balance`, **không trộn** |
| 4 | **0** sampling ở mọi chỉ số và mọi figure |

---

## 10. Trạng thái

**STEP 1.3 — CONTRACT LOCKED · FIGURES APPROVED · `NGAY_LAP` LOCKED · PLAN LOCKED · EXECUTION NOT
STARTED.**

Chưa có script, chưa đọc dataset, chưa có evidence, chưa có figure. Hai điểm D1 và D2 **đã được Owner
chốt** và ghi ở mục 0. Cook cần Owner cho phép riêng.
