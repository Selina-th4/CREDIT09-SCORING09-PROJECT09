# Kế hoạch thực thi STEP 1.4 — `previous_application` + `installments_payments`

**Trạng thái:** `[ĐỀ XUẤT — CHƯA OWNER DUYỆT]`
**Phụ lục STEP:** [`phu-luc-step-1-4-previous.md`](phu-luc-step-1-4-previous.md) — `[OWNER-CHỐT]`
**Hợp đồng chung:** [`hop-dong-chung-step-1-3-1-5.md`](hop-dong-chung-step-1-3-1-5.md) — `[OWNER-CHỐT]`
**`NGAY_LAP`:** `2026-09-28` — lấy từ phụ lục, không tự điền
**Baseline:** `HEAD = 0cb5627` · DEC 48 · `DEC-049+` 0 · `[CHƯA CHỐT]` 8
**Thứ tự:** `1.3` **đã đóng** → `1.4` → `1.5`. Không song song, không auto-chain sang 1.5.

---

## 0. Nguồn quyết định — không phát sinh quyết định mới

`[OWNER-CHỐT]` Tám quyết định OD-1 → OD-8 đã nằm trong phụ lục STEP 1.4. Kế hoạch này **không**
tạo quyết định mới, **không** tạo DEC, **không** điền `[CHƯA CHỐT]`.

| OD | Nội dung | Chỗ đã ghi trong phụ lục |
|---|---|---|
| OD-1 | Nạp đủ, bỏ chunked scan | §10 |
| OD-2 | EVENT / TRANSACTION-RECORD grain, không khóa tự nhiên duy nhất | §1 |
| OD-3a | Loại bất biến `K8b ≤ K8a` | §5.3 |
| OD-3b | K8b là membership check trực tiếp | §5.1 |
| OD-4 | `NGAY_LAP = 2026-09-28` | đầu tài liệu |
| OD-5 | 13 figure | §8 |
| OD-6 | Chỉ thu hẹp khóa và cột số thứ tự nguyên | §10.1 |
| OD-7 | 16 cột `object` → `category` sau khi nạp | §10.2 |
| OD-8 | G1 loại trừ suy từ metadata, không hard-code | §6.1 |

### 0.1. Hợp đồng chung còn hai dòng lỗi thời — **không sửa ở bước này**

`[QUAN SÁT]` `hop-dong-chung-step-1-3-1-5.md:218` vẫn ghi `NGAY_LAP` của STEP 1.4 là `[CHƯA CHỐT]`,
và dòng `:298` vẫn ghi nội dung danh sách figure là `[CHƯA CHỐT]`. Hai dòng này đã lỗi thời sau khi
Owner chốt OD-4 và OD-5.

`[OWNER-CHỐT]` **Không sửa hợp đồng chung trong bước này.** Với mọi giá trị đặc thù của STEP 1.4,
**phụ lục STEP 1.4 là source of truth**. Script và báo cáo đọc giá trị từ phụ lục, không từ hai dòng
lỗi thời đó.

### 0.2. `scripts/khao_sat_chung.py` — **ĐÓNG BĂNG cho STEP 1.4**

`[HỆ QUẢ]` Phụ lục §12 ghi STEP 1.4 chỉ **dùng lại** module chung. Kế hoạch này nâng câu đó thành
ràng buộc cứng, vì một lý do kỹ thuật cụ thể:

`docs/evidence/02-khao-sat-bureau/evidence.json` đã commit ở `0cb5627` có ghi
`module_chung_sha256 = a0d19bd42aa66c5cff16f89b2cc4de14e2875ff66d3ac0b9810d898fd513f4ff`.
Sửa `khao_sat_chung.py` sẽ làm **sản phẩm STEP 1.3 không còn tái lập được từ cây mã hiện tại** —
chạy lại `build` của 1.3 sẽ ra evidence và báo cáo khác.

| | |
|---|---|
| Sửa `khao_sat_chung.py` | **CẤM** — 0 dòng thay đổi |
| Helper riêng của STEP 1.4 | đặt trong `scripts/khao_sat_previous.py` |
| Nếu phát hiện bắt buộc phải sửa module chung | **HARD STOP + báo Owner**, không tự sửa |

`[QUAN SÁT]` Đã rà: STEP 1.4 **không cần** sửa module chung. Chi tiết ở §2.6.

---

## 1. Input

| File | Dòng | Cột | Vai trò |
|---|---:|---:|---|
| `data/raw/previous_application.csv` | 1.670.214 | **37** | bảng chính — ENTITY |
| `data/raw/installments_payments.csv` | 13.605.401 | 8 | bảng chính — EVENT |
| `data/raw/application_train.csv` | 307.511 | — | **chỉ đọc cột `SK_ID_CURR`** làm mẫu số độ phủ |
| `docs/tu-dien-du-lieu.md` | — | — | mô tả chính thức, 38 cho prev · 8 cho inst |

`[QUAN SÁT]` Không đọc cột nào khác của `application_train`. Không đọc `TARGET`.

### Kỳ vọng hình dạng — lệch là BLOCK

`previous_application` 1.670.214 × 37 · `installments_payments` 13.605.401 × 8 ·
`application_train` 307.511 `SK_ID_CURR` phân biệt · `NFLAG_MICRO_CASH` **không** có trong header.

---

## 2. Chiến lược tính toán trên toàn bộ dữ liệu

### 2.1. Bộ nhớ — đã đo, nạp đủ

`[QUAN SÁT]` Khảo sát read-only 2026-09-28:

| Bảng | dtype mặc định | Sau khi áp dtype của §2.2 | Thời gian đọc |
|---|---:|---:|---:|
| `previous_application` | 1.703,0 MB | **~293 MB** | ~10 s |
| `installments_payments` | 830,4 MB | **~597 MB** | **4,2 s** |

`[OWNER-CHỐT]` Nạp đủ cả hai bảng. **Không chunked scan.** Không lấy mẫu cho bất kỳ chỉ số bắt buộc
nào.

`[QUAN SÁT]` Phát biểu đúng phạm vi: nạp đủ **đã được xác nhận khả thi trong môi trường thực thi hiện
tại**. Không phát biểu rằng nạp đủ luôn khả thi trên mọi máy. Nếu nạp đủ thất bại → **HARD STOP +
báo Owner**, không tự chuyển sang chunk.

`[HỆ QUẢ]` Đỉnh RSS sẽ cao hơn tổng bộ nhớ thường trú, vì 16 cột `object` của `previous_application`
tồn tại đầy đủ trong lúc `read_csv` trước khi chuyển `category`. Đây là hệ quả bắt buộc của quy tắc
"đọc object trước, chuyển category sau" ở phụ lục §10.2 — bài học đã rút ở STEP 1.3. **Đo và báo
đỉnh RSS, không dùng nó làm lý do đổi chiến lược.**

### 2.2. dtype khai báo tường minh

```
previous_application
  SK_ID_PREV=int32 · SK_ID_CURR=int32
  HOUR_APPR_PROCESS_START=int32 · NFLAG_LAST_APPL_IN_DAY=int32
  DAYS_DECISION=int32 · SELLERPLACE_AREA=int32
  16 cột object: đọc object → chuyển category (xem 2.3)
  15 cột float64: GIỮ NGUYÊN float64

installments_payments
  SK_ID_PREV=int32 · SK_ID_CURR=int32 · NUM_INSTALMENT_NUMBER=int16
  NUM_INSTALMENT_VERSION=float64  (GIỮ NGUYÊN)
  DAYS_INSTALMENT · DAYS_ENTRY_PAYMENT · AMT_INSTALMENT · AMT_PAYMENT = float64 (GIỮ NGUYÊN)
```

`[QUAN SÁT]` Miền giá trị đã đo, chứng minh an toàn cho từng phép thu hẹp:

| Cột | Miền đo được | Thu hẹp | Vì sao an toàn |
|---|---|---|---|
| `SK_ID_PREV` | 1.000.001 … 2.845.382 | `int32` | < 2³¹ |
| `SK_ID_CURR` | 100.001 … 456.255 | `int32` | < 2³¹ |
| `HOUR_APPR_PROCESS_START` | 0 … 23 | `int32` | — |
| `NFLAG_LAST_APPL_IN_DAY` | 0 … 1 | `int32` | — |
| `DAYS_DECISION` | −2.922 … −1 | `int32` | — |
| `SELLERPLACE_AREA` | −1 … 4.000.000 | `int32` | < 2³¹ |
| `NUM_INSTALMENT_NUMBER` | 1 … 277, `int64` trong nguồn | `int16` | < 2¹⁵, nguồn đã là số nguyên |

`[HỆ QUẢ]` **`NUM_INSTALMENT_VERSION` giữ `float64`.** Nguồn đọc ra `float64`; chưa chứng minh mọi
giá trị đều là số nguyên. OD-6 cho phép thu hẹp cột số thứ tự **khi miền giá trị chứng minh an
toàn** — điều kiện đó chưa thoả, nên không thu hẹp. Ghi lý do vào báo cáo.

`[OWNER-CHỐT]` **Cấm `float64 → float32`** cho mọi cột tiền, cột `DAYS_*` và mọi cột đo lường liên
tục khác. Mục tiêu là tính đúng và tái lập được, không phải tối ưu bộ nhớ.

### 2.3. `category` cho **cả 16** cột `object` của `previous_application`

16 cột: `NAME_CONTRACT_TYPE` · `WEEKDAY_APPR_PROCESS_START` · `FLAG_LAST_APPL_PER_CONTRACT` ·
`NAME_CASH_LOAN_PURPOSE` · `NAME_CONTRACT_STATUS` · `NAME_PAYMENT_TYPE` · `CODE_REJECT_REASON` ·
`NAME_TYPE_SUITE` · `NAME_CLIENT_TYPE` · `NAME_GOODS_CATEGORY` · `NAME_PORTFOLIO` ·
`NAME_PRODUCT_TYPE` · `CHANNEL_TYPE` · `NAME_SELLER_INDUSTRY` · `NAME_YIELD_GROUP` ·
`PRODUCT_COMBINATION`.

```python
for c in sorted(COT_HANG_MUC_PREV):
    df[c] = pd.Categorical(
        df[c], categories=sorted(df[c].dropna().unique().tolist()), ordered=False
    )
```

| # | Ràng buộc |
|---|---|
| 1 | Đọc `object` trước, **không** ép `category` ngay ở `read_csv` |
| 2 | Danh mục lấy **từ chính dữ liệu**, **sắp xếp tường minh** |
| 3 | **Không** hard-code danh mục |
| 4 | **Không** giữ bản `object` song song |
| 5 | Nhận diện cột hạng mục phải bắt cả `object` **và** `category` |
| 6 | Báo cáo và evidence phản ánh dtype **thực tế sau khi thực thi** |

`[HỆ QUẢ]` Ràng buộc 5 dùng đúng biểu thức đã sửa ở STEP 1.3:
`pd.api.types.is_object_dtype(s) or isinstance(s.dtype, pd.CategoricalDtype)`. Phép so sánh
`dtype == object` một mình sẽ **bỏ sót** cột `category`.

`[QUAN SÁT]` `NAME_TYPE_SUITE` có 820.405 `NaN` và `PRODUCT_COMBINATION` có 346 `NaN`.
`pd.Categorical` giữ `NaN` nguyên vẹn, không biến thành một hạng mục.

### 2.4. Phép toán khóa — `pandas.Index`, không dùng `set` của Python

| Đại lượng | Cách tính |
|---|---|
| K6a mồ côi | `Index(inst.SK_ID_PREV.unique()).difference(Index(prev.SK_ID_PREV.unique()))` |
| K7a cha không con | `.difference()` theo chiều ngược lại |
| K6b mồ côi khách | `Index(bang.SK_ID_CURR.unique()).difference(app_ids)` cho từng bảng |
| K5a lần trả / `SK_ID_PREV` | `inst.groupby("SK_ID_PREV", sort=True).size()` → mô tả **phân bố** |
| K5b hồ sơ / `SK_ID_CURR` | `prev.groupby("SK_ID_CURR", sort=True).size()` → tương tự |

`[HỆ QUẢ]` K5a và K5b sinh một **chuỗi đếm** rồi mô tả **phân bố của chuỗi đếm đó**. Đây là
`cardinality ở hạt hiện tại`, được phép theo §4 hợp đồng chung. **Không** phải aggregation feature vì
không gộp giá trị của bất kỳ cột đo lường nào.

### 2.5. K8a và K8b — membership check, **không** phải join

```python
app_ids = pd.Index(pd.read_csv(F_APP, usecols=["SK_ID_CURR"])["SK_ID_CURR"].unique())
k8a = len(pd.Index(prev["SK_ID_CURR"].unique()).intersection(app_ids))
k8b = len(pd.Index(inst["SK_ID_CURR"].unique()).intersection(app_ids))
```

| | |
|---|---|
| **Cấm** | dùng `merge` để tính độ phủ |
| **Cấm** | ghi K8a / K8b vào join registry |
| **Cấm** | tính K8b bằng cách đi vòng qua `previous_application` |
| **Cấm** | bất biến `K8b ≤ K8a` ở bất kỳ tầng kiểm định nào |

`[QUAN SÁT]` Đo trước: `K8a = 291.057` (94,6493 %) · `K8b = 291.643` (94,8399 %). **`K8b > K8a` là
hợp lệ** trong topology STEP 1.4, vì cả hai bảng đều mang sẵn `SK_ID_CURR` và 38.847 `SK_ID_PREV`
mồ côi kéo theo khách hàng chỉ xuất hiện ở `installments_payments`.

### 2.6. Phép nối duy nhất — K6a / K7a / K9

`[HỆ QUẢ]` STEP 1.4 có **đúng một** phép nối vật lý, khai **một** mục registry:

```python
map_inst = inst[["SK_ID_PREV", "SK_ID_CURR"]].drop_duplicates()   # đúng hai cột khóa
ghep = map_inst.merge(prev_keys, on="SK_ID_PREV", how="inner", suffixes=("_inst", "_prev"))
k9_lech = int((ghep["SK_ID_CURR_inst"] != ghep["SK_ID_CURR_prev"]).sum())
```

| Trường | Giá trị ghi vào evidence |
|---|---|
| `ten` | `K6a / K7a / K9` |
| `source_grain` | `EVENT - installments_payments` |
| `target_grain` | `ENTITY - previous_application` |
| `join_key` | `SK_ID_PREV` |
| `purpose` | `key_relationship` |
| `expected_cardinality` | `N:1` |
| `output_purpose` | **`integrity_check`** — literal máy đọc được, không dịch |
| `cot_mang_qua` | `["SK_ID_CURR", "SK_ID_PREV"]` |

`[OWNER-CHỐT]` `output_purpose` trong evidence dùng **đúng chuỗi `integrity_check`**. Mọi diễn giải
tiếng Việt chỉ nằm trong phần văn bản của báo cáo, **không** thay literal.

`[HỆ QUẢ]` Đây là điểm khác STEP 1.3: evidence 1.3 ghi `output_purpose` bằng tiếng Việt. STEP 1.4
chuyển sang literal máy đọc được theo yêu cầu Owner. **Không sửa ngược evidence của STEP 1.3.**

### 2.7. Helper — vì sao không cần sửa module chung

| Nhu cầu STEP 1.4 | Giải quyết bằng |
|---|---|
| K1b trên 4 tập khóa ứng viên | gọi `kc.nhom_f(df, khoa)` **bốn lần**, mỗi lần một tập khóa |
| Nhóm E rỗng cho `installments_payments` | `kc.nhom_e(df, [], TOP_N)` trả `{}`; ghi rõ "rỗng vì cấu trúc", không phải bỏ sót |
| Cột ma `NFLAG_MICRO_CASH` | `kc.nhom_g` chỉ tra `mo_ta.get(col)` cho cột **có trong** dataframe → mô tả thừa không gây lỗi, không sinh finding giả |
| Figure hai phân phối riêng | hai subplot, mỗi subplot một `kc.ve_hist` |
| Figure độ phủ dạng vô hướng | vẽ trong `khao_sat_previous.py`, như 1.3 đã làm với `11-coverage.png` |
| Quét AST phép trừ bị cấm | **pass AST bổ sung viết trong `khao_sat_previous.py`** |

`[QUAN SÁT]` Đã rà toàn bộ: **0 thay đổi** cần thiết trong `scripts/khao_sat_chung.py`.

### 2.8. Ước tính thời gian

| | |
|---|---|
| Một build | ~40–70 giây |
| 3 build determinism | ~3–4 phút |

---

## 3. Lược đồ evidence

```
evidence.json
├── provenance
│   ├── NGAY_LAP = "2026-09-28"
│   ├── file_tho[3]  (previous_application, installments_payments, application_train) + sha256
│   ├── script_file / script_sha256
│   ├── module_chung_file / module_chung_sha256
│   ├── dictionary_file
│   ├── python / pandas / numpy / matplotlib
│   ├── raw_integrity = "DAT 8/8 SHA-256"
│   └── nhan = "DESCRIPTIVE ONLY - NON-PARAMETER"
├── bang
│   ├── previous_application  → A · C · D · E · F · G
│   └── installments_payments → A · C · D · E(rỗng) · F(4 tập khóa) · G
├── K
│   ├── K1_hat · K2_khoa_nan · K3_cardinality · K4_trung_lap
│   ├── K5a_lan_tra_moi_prev · K5b_ho_so_moi_khach
│   ├── K6a · K6b · K7a
│   ├── K8_do_phu  (K8a, K8b, tỷ lệ, mẫu số, ghi_chu "membership check")
│   ├── K9_nhat_quan_tham_chieu
│   └── join_registry[1]  (output_purpose = "integrity_check")
├── figure_inventory (13)
└── ast  (+ ast.module_chung, + ast.phep_tru_bi_cam)
```

`[HỆ QUẢ]` Hai bảng **tách bạch** trong `bang`, không trộn. `K` và `join_registry` ở cấp ngoài vì
chúng là quan hệ giữa các bảng, không thuộc riêng bảng nào.

---

## 4. Cấu trúc báo cáo `docs/03-khao-sat-previous.md`

| Mục | Nội dung |
|---|---|
| Đầu tài liệu | nhãn `DESCRIPTIVE ONLY — NON-PARAMETER` · `NGAY_LAP` · provenance |
| 1 | **Khai báo hạt trước mọi con số** — ENTITY và EVENT / TRANSACTION-RECORD; bảng 4 tập khóa ứng viên; câu cấm "1 kỳ trả góp duy nhất"; `[CHƯA XÁC ĐỊNH]` cho semantics |
| 2 | Đối chiếu từ điển: **37 cột thô ↔ 38 mô tả**, nêu đúng một cột lệch `NFLAG_MICRO_CASH`, **trích dẫn STEP 1.1**, không gọi là phát hiện mới |
| 3 | Nhóm A · C — schema, dtype thực tế sau khi chuyển `category`, missingness |
| 4 | Nhóm D — phân phối cột số, hai bảng tách riêng |
| 5 | Nhóm E — hạng mục `previous_application`; ghi rõ `installments_payments` **không có cột hạng mục nào** |
| 6 | Nhóm F — trùng lặp trên tập khóa khai báo và 4 tập khóa ứng viên |
| 7 | Nhóm K — K1…K9, membership check, join registry, kiểm chéo số học |
| 8 | Nhóm G — anomaly, hai bảng tách riêng, 5 trường + `handoff` |
| 9 | 13 figure |
| 10 | Ranh giới: câu cấm hai phép trừ · `NUM_INSTALMENT_*` không phải cột thời gian · không kết luận thời gian · không target association |
| 11 | Hạn chế và bàn giao PHASE 2 |

`[HỆ QUẢ]` Mục 10 phải chứa **nguyên văn** hai câu cấm để gate L4 tìm được. Gate so khớp phải
**chuẩn hoá khoảng trắng** (`" ".join(md.split())`) — bài học L4.10 của STEP 1.3, nơi câu cấm xuống
dòng giữa chừng làm checker báo sai trong khi tài liệu đúng.

---

## 5. Determinism

| Yếu tố | Xử lý |
|---|---|
| `NGAY_LAP` | hằng số `"2026-09-28"` trong script |
| Đồng hồ / host / PID / đường dẫn tuyệt đối | **không** xuất hiện trong báo cáo hay evidence |
| `PYTHONHASHSEED` | `sorted()` cho mọi vòng lặp trên tên cột và hạng mục |
| Tập khóa | `pd.Index`, không `set` của Python |
| Thứ tự `category` | danh mục **sắp xếp tường minh** |
| `value_counts` hoà nhau | khoá thứ tự phụ theo tên hạng mục |
| JSON | không `NaN`, không numpy scalar |
| PNG | `metadata={"Software": None}` |

**Giao thức:** 3 build, `PYTHONHASHSEED` `0 → 1 → 0`, so byte báo cáo + evidence + **cả 13 figure**.

`[HỆ QUẢ]` Vì script thay đổi sẽ đổi `script_sha256` nằm trong provenance, mọi lần sửa script **bắt
buộc rebuild toàn bộ** trước khi validate lại.

---

## 6. Validation — bốn tầng, **56 gate**

### L1 — toàn vẹn nguồn · 1 gate
`verify_raw_data()` 8/8 SHA-256, chạy **trước** và **sau** build.

### L2 — đối chiếu nguồn · 8 gate (phụ lục §9)
2.1 dòng prev = 1.670.214 · 2.2 cột prev = **37** · 2.3 prev có `SK_ID_PREV`+`SK_ID_CURR` ·
2.4 `NFLAG_MICRO_CASH` **không** có trong header · 2.5 dòng inst = 13.605.401 · 2.6 cột inst = 8 ·
2.7 inst có `SK_ID_PREV`+`SK_ID_CURR` · 2.8 K8a và K8b ≤ 307.511.

### L3 — bất biến toán học và quan hệ · 22 gate

| # | Gate |
|---|---|
| 3.1–3.4 | `missing + non-missing = n` · `nunique ≤ non-missing` · `tổng tần số + NaN = n` · thứ tự phân vị — **cho `previous_application`** |
| 3.1–3.4 | bốn gate trên lặp lại **cho `installments_payments`** |
| 3.5 | `K8a ≤ 307.511` |
| 3.6 | `K8b ≤ 307.511` |
| 3.7 | tổng K5a = **13.605.401** |
| 3.8 | tổng K5b = **1.670.214** |
| 3.9 | `K6a ≤` số `SK_ID_PREV` phân biệt của `installments_payments` |
| 3.10 | `K7a ≤` số `SK_ID_PREV` phân biệt của `previous_application` |
| 3.11 | kiểm chéo: số `SK_ID_PREV` phân biệt của `installments_payments` trừ K6a **bằng** số `SK_ID_PREV` phân biệt của `previous_application` trừ K7a |
| 3.12 | `previous_application.SK_ID_PREV` duy nhất — 0 trùng |
| 3.13 | K1b đo **đủ bốn** tập khóa ứng viên |
| 3.14 | K9 có con số cụ thể, kể cả khi bằng 0 |
| 3.15 | join registry khai đủ **sáu** trường |
| 3.16 | `purpose ∈ {structural, key_relationship, coverage}` |
| 3.17 | phép nối **chỉ mang cột khóa** |
| 3.18 | join registry **không** chứa K8a hoặc K8b |
| 3.19 | `output_purpose` literal **đúng bằng** `"integrity_check"` |
| 3.20 | G1 loại trừ suy đúng `RAW_FILE_SPECS.key_columns` ∪ `{TARGET nếu có}` |
| 3.21 | **0** phát hiện G1 rơi vào cột khóa |
| 3.22 | **không tồn tại** bất biến `K8b ≤ K8a` trong mã nguồn lẫn evidence; `K8b > K8a` được ghi nhận là **hợp lệ** |

### L4 — tài liệu, evidence, phạm vi, AST, provenance · 25 gate

| # | Gate |
|---|---|
| 4.1–4.3 | bảng Markdown không lệch ô · không ký tự điều khiển · không anchor treo |
| 4.4 | mỗi mục anomaly đủ 5 trường + `handoff` |
| 4.5 | AST: không import module cấm |
| 4.6 | sản phẩm không chứa đường dẫn tuyệt đối |
| 4.7 | không dùng từ bị cấm (`data error`, `invalid`, `outlier`, …) |
| 4.8 | nhãn `NON-PARAMETER` ở đầu tài liệu |
| 4.9 | mục 1 khai báo hạt **trước** mọi con số |
| 4.10 | báo cáo chứa câu cấm hiệu `AMT_PAYMENT − AMT_INSTALMENT` — **so khớp sau khi chuẩn hoá khoảng trắng** |
| 4.11 | báo cáo chứa câu cấm hiệu `DAYS_ENTRY_PAYMENT − DAYS_INSTALMENT` — như trên |
| 4.12 | báo cáo trích dẫn **STEP 1.1** cho `NFLAG_MICRO_CASH` |
| 4.13 | báo cáo nêu `NUM_INSTALMENT_VERSION` và `NUM_INSTALMENT_NUMBER` **không** phải cột thời gian |
| 4.14 | đúng **13** figure |
| 4.15 | figure trên đĩa khớp `figure_inventory` |
| 4.16 | mọi figure được báo cáo tham chiếu |
| 4.17 | không định nghĩa cột thời gian, không chốt mốc quy chiếu, không kết luận rò rỉ |
| 4.18 | không WOE · IV · Gini · MI · bad rate · tương quan `TARGET` |
| 4.19 | số viết kiểu Việt |
| 4.20 | evidence dùng số máy |
| 4.21 | báo cáo khớp evidence |
| 4.22 | evidence tách hai bảng, không trộn |
| 4.23 | **AST bổ sung**: 0 biểu thức trừ giữa cặp cột bị cấm |
| 4.24 | AST: mọi lời gọi `.merge(` đều thuộc phép nối đã khai trong registry |
| 4.25 | dtype trong evidence phản ánh thực tế: `previous_application` có **16** cột `category` |

### Gate cấm thao tác — AST là lưới an toàn, **không** phải bằng chứng đủ

`[OWNER-CHỐT]` Mọi phát hiện AST phải được thẩm định bằng **sáu chiều**: `grain` · `join registry` ·
`intent` · `purpose` · `output_purpose` · `column provenance`.

| Không phải vi phạm | Là vi phạm |
|---|---|
| `str.join` của Python | phép nối pandas mang cột đo lường qua hạt |
| `groupby(khóa).size()` — cardinality | `groupby(khóa)[cột_đo_lường].agg()` |
| `sum()`/`count()` đếm missing ở hạt hiện tại | `SUM`/`AVG`/`MAX`/`MIN` cột đo lường gộp lên hạt cao hơn |
| phép trừ trong mã vẽ figure, chỉ số | `AMT_PAYMENT − AMT_INSTALMENT` · `DAYS_ENTRY_PAYMENT − DAYS_INSTALMENT` |

`[HỆ QUẢ]` Gate 4.23 quét cây AST tìm `ast.BinOp` với `op = ast.Sub` mà **cả hai toán hạng** là truy
cập cột thuộc tập bị cấm. Kết quả là **danh sách ứng viên**, phải đọc ngữ cảnh rồi mới kết luận.

---

## 7. Trình tự Pha

| Pha | Nội dung | Gate ra |
|---|---|---|
| **0** | `verify_raw_data()` tiền kiểm · `git status` · xác nhận `HEAD = 0cb5627`, DEC 48, `DEC-049+` 0 · xác nhận `khao_sat_chung.py` SHA khớp bản đã commit | 8/8 SHA-256 · baseline khớp |
| **1** | Khung `scripts/khao_sat_previous.py`: hằng số, `NGAY_LAP`, dtype, danh sách 13 figure hard-code · nạp hai bảng · **đo bộ nhớ thường trú và đỉnh RSS** | nạp đủ thành công; nếu không → HARD STOP |
| **2** | Áp dtype §2.2 · chuyển 16 cột `category` §2.3 · **Layer 2 tám gate** · đối chiếu 37 cột ↔ 38 mô tả | lệch bất kỳ gate nào = BLOCK |
| **3** | Nhóm **A · C · D · E · F** cho cả hai bảng; F của `installments_payments` chạy **4 tập khóa** | Layer 3 mục 3.1–3.4 × 2 bảng, 3.12, 3.13 |
| **4** | Nhóm **K** — K1…K9, membership check K8a/K8b, phép nối duy nhất, join registry | 3.5–3.11, 3.14–3.19, 3.22 |
| **5** | Nhóm **G** — anomaly, hai bảng tách riêng, loại trừ suy từ metadata | 3.20, 3.21, 4.4 |
| **6** | **13 figure** theo danh sách hard-code | 4.14, 4.15 |
| **7** | Render báo cáo · **Layer 4 · 25 gate** · determinism 3 build seed `0 → 1 → 0` · `verify_raw_data()` hậu kiểm | toàn bộ 56 gate PASS · 15 sản phẩm byte-identical |
| **8** | `README.md` + `nhat-ky-thuc-thi.md` · trình Owner exact file · checkpoint commit | **Owner cho phép** · stage tường minh · **không push** |

### Điều kiện BLOCK

`verify_raw_data()` không đạt · bất kỳ gate Layer 2 lệch · nạp đủ thất bại · một biến trong 13 figure
không tồn tại · determinism fail · phát hiện phải sửa `khao_sat_chung.py` · validator báo lỗi mà chưa
xác định được là lỗi validator hay lỗi tài liệu · xuất hiện nhu cầu tạo DEC mới hoặc điền
`[CHƯA CHỐT]`.

`[HỆ QUẢ]` **`K8b > K8a` KHÔNG phải điều kiện BLOCK.** Đây là điểm khác STEP 1.3 và phải được ghi rõ
trong mã nguồn để không ai bê nhầm bất biến cũ sang.

---

## 8. Ma trận file

### Tạo khi cook

| File | Ghi chú |
|---|---|
| `scripts/khao_sat_previous.py` | script STEP 1.4, chế độ `build` / `validate`, `--out-dir` |
| `docs/03-khao-sat-previous.md` | báo cáo |
| `docs/evidence/03-khao-sat-previous/evidence.json` | evidence |
| `docs/evidence/03-khao-sat-previous/figures/01…13-*.png` | 13 figure |

### Sửa ở Pha 8, chỉ khi Owner cho phép

`README.md` · `plans/260925-roadmap-phase-0-10/nhat-ky-thuc-thi.md`

### Tuyệt đối không chạm

`scripts/khao_sat_chung.py` — **đóng băng, xem §0.2** · `scripts/khao_sat_application_train.py` ·
`src/**` · `tests/**` · `data/**` · `docs/quyet-dinh-da-chot.md` · `docs/00-pham-vi-du-an.md` ·
`docs/tu-dien-du-lieu.md` · `docs/01-khao-sat-application-train.md` · `docs/02-khao-sat-bureau.md` ·
`docs/evidence/01-*` · `docs/evidence/02-*` · `plan.md` · `hop-dong-chung-step-1-3-1-5.md` ·
`phu-luc-step-1-3-bureau.md` · `phu-luc-step-1-4-previous.md` · `phu-luc-step-1-5-pos-card.md` ·
`ke-hoach-thuc-thi-step-1-3.md` · `hop-dong-thuc-thi-step-1-2.md` · `requirements.in` ·
`requirements.txt` · `.gitignore` · `docs/khao-sat-chi-so-credit-scoring.md` ·
`docs/tieu-chi-danh-gia-du-an.md`

### Checkpoint commit

Một commit, sau khi Owner duyệt báo cáo. Stage bằng đường dẫn tường minh, **không** `git add -A`.
Thông điệp đề xuất: `feat: complete phase 1 step 1.4 eda previous application and installments`.
**Không push.**

---

## 9. Definition of Done

Ngoài **18 mục** của hợp đồng chung và **12 mục** của phụ lục STEP 1.4:

| # | |
|---|---|
| 1 | `scripts/khao_sat_chung.py` **0 dòng thay đổi**; SHA khớp bản trong `0cb5627` |
| 2 | 56/56 gate PASS trên **build mới**, không dùng lại kết quả build cũ |
| 3 | 15 sản phẩm byte-identical qua 3 build, `PYTHONHASHSEED` 0 và 1 |
| 4 | `NGAY_LAP = 2026-09-28` là hằng số tường minh, 0 lời gọi đồng hồ |
| 5 | Hạt `installments_payments` phát biểu đúng OD-2; 0 câu "1 kỳ trả góp duy nhất" |
| 6 | 0 xuất hiện của bất biến `K8b ≤ K8a`; `K8b > K8a` được khẳng định là hợp lệ |
| 7 | `output_purpose` trong evidence đúng literal `"integrity_check"` |
| 8 | join registry **1 mục**, không chứa K8a/K8b |
| 9 | dtype: 16 cột `category`, 0 cột đo lường bị `float64 → float32` |
| 10 | 0 cột phái sinh; 0 phép trừ giữa hai cặp cột bị cấm; thẩm định AST bằng sáu chiều |
| 11 | 0 thống kê cột đo lường gộp lên hạt cao hơn; 0 target association |
| 12 | Báo cáo trích dẫn STEP 1.1 cho `NFLAG_MICRO_CASH` |
| 13 | DEC = 48 · `DEC-049+` = 0 · `[CHƯA CHỐT]` = 8 · source-of-truth 0 thay đổi |
| 14 | Kiểm toán phạm vi: 0 file ngoài bốn sản phẩm STEP 1.4 bị sửa |

---

## 10. Trạng thái

`[ĐỀ XUẤT — CHƯA OWNER DUYỆT]` — chờ Owner duyệt trước khi `ck cook`.
**Chưa cook. Chưa tạo script. Chưa commit. Chưa push. Không auto-chain sang STEP 1.5.**
