# Kế hoạch thực thi STEP 1.5 — `POS_CASH_balance` + `credit_card_balance`

**Trạng thái:** `[ĐỀ XUẤT — CHƯA OWNER DUYỆT]`
**Phụ lục STEP:** [`phu-luc-step-1-5-pos-card.md`](phu-luc-step-1-5-pos-card.md) — `[OWNER-CHỐT]`
**Hợp đồng chung:** [`hop-dong-chung-step-1-3-1-5.md`](hop-dong-chung-step-1-3-1-5.md) — `[OWNER-CHỐT]`
**`NGAY_LAP`:** `2026-09-28` — lấy từ phụ lục, không tự điền, không đọc đồng hồ
**Baseline:** `HEAD = 5923f3b` · DEC 48 · `DEC-049+` 0 · `[CHƯA CHỐT]` 8
**Thứ tự:** `1.3` **đã đóng** → `1.4` **đã đóng** → `1.5`. Không song song, không auto-chain sang 1.6.

---

## 1. Executive summary

STEP 1.5 khảo sát mô tả hai bảng **cùng kiểu hạt PANEL THÁNG**: `POS_CASH_balance` và
`credit_card_balance`. Đây là STEP đồng nhất nhất trong ba STEP 1.3–1.5 — hai bảng chia sẻ 6 cột,
cùng khóa khai báo, cùng có `MONTHS_BALANCE` — nên dùng **một khuôn phân tích song song**.

Ba điểm khiến STEP này khác hẳn 1.3 và 1.4, và định hình toàn bộ kế hoạch:

| # | Điểm khác | Hệ quả kỹ thuật |
|---|---|---|
| 1 | Cả hai bảng **có khóa duy nhất quan sát được** `(SK_ID_PREV, MONTHS_BALANCE)` | Khác 1.4, nơi không tồn tại khóa duy nhất nào. Nhóm F có kết quả dương ở cả hai bảng |
| 2 | Cả hai bảng **mang sẵn `SK_ID_CURR`** và không cần đi qua bảng trung gian | **Join registry rỗng.** Toàn bộ nhóm K làm bằng `Index.intersection` và `Index.difference` |
| 3 | Độ phủ hai bảng **rất chênh lệch** — 94,12 % so với 28,26 % | **Cấm** mọi bất biến giả định hai bảng tương đương, đặc biệt `K8b ≤ K8a` của STEP 1.3 |

Một script, một báo cáo, một evidence cho hai bảng; evidence tách hai khối theo tên bảng. Đúng **13**
figure. **62 gate được định nghĩa**, **66 lần chạy** qua bốn tầng. Determinism 3 build.

---

## 2. Đối chiếu source-of-truth

Đã đọc và đối chiếu 10 file bắt buộc:

| # | File | Điều rút ra cho STEP 1.5 |
|---|---|---|
| 1 | `plan.md` | PHASE 1 là khảo sát; chi tiết STEP lập riêng và phải Owner duyệt |
| 2 | `nhat-ky-thuc-thi.md` | STEP 1.3 đóng ở `0cb5627`, 1.4 đóng ở `18e5436`; `NUM_INSTALMENT_*` và các cột đếm kỳ **không** phải cột thời gian |
| 3 | `hop-dong-chung-step-1-3-1-5.md` | 7 nhóm A·C·D·E·F·G·K; ranh giới EDA/aggregation; 6 trường bắt buộc của join; 7 nguyên tắc figure; 4 tầng validation; 18 mục DoD |
| 4 | `phu-luc-step-1-5-pos-card.md` | Nguồn chân lý cho mọi giá trị đặc thù STEP 1.5 sau khi patch OD-A → OD-M |
| 5 | `phu-luc-step-1-4-previous.md` | Tiền lệ: membership check không phải join; literal `integrity_check`; module chung đóng băng |
| 6 | `phu-luc-step-1-3-bureau.md` | Tiền lệ: gate cardinality trước khi render figure; G1 loại trừ suy từ metadata |
| 7 | `docs/quyet-dinh-da-chot.md` | **DEC-004** đưa hai bảng này vào phạm vi; 48 DEC, không tạo mới |
| 8 | `docs/tu-dien-du-lieu.md` | §7.6 có **8** mô tả cho POS, §7.7 có **23** cho CARD — **không có cột ma** ở hai bảng này |
| 9 | `src/loading.py` | `RAW_FILE_SPECS` chốt 10.001.358 × 8 và 3.840.312 × 23; `key_columns = ("SK_ID_CURR", "SK_ID_PREV")` cho cả hai |
| 10 | `src/config.py` | `ID_COLUMN`, `TARGET_COLUMN`, `APPLICATION_TABLE` — nguồn duy nhất của hằng số |

`[QUAN SÁT]` **Không phát hiện mâu thuẫn** giữa phụ lục STEP 1.5 và chín nguồn còn lại.

### 2.1. Ba điểm lỗi thời trong hợp đồng chung — **không sửa**

`[QUAN SÁT]` Hợp đồng chung còn ghi `NGAY_LAP` của STEP 1.4 và 1.5 là `[CHƯA CHỐT]`, nội dung danh
sách figure là `[CHƯA CHỐT]`, và ước tính hiệu năng STEP 1.5 là 779 MB / ~2–3 phút / ~8 phút.

`[OWNER-CHỐT]` **Không sửa hợp đồng chung.** Với mọi giá trị đặc thù của STEP 1.5, **phụ lục STEP 1.5
là source of truth**. Script và báo cáo đọc giá trị từ phụ lục.

### 2.2. `scripts/khao_sat_chung.py` — **ĐÓNG BĂNG**

`[OWNER-CHỐT]` 0 dòng thay đổi, 0 helper thêm vào, SHA không đổi. Lý do kỹ thuật: evidence đã commit
của STEP 1.3 (`0cb5627`) và STEP 1.4 (`18e5436`) đều ghi `module_chung_sha256`. Sửa module chung sẽ
làm sản phẩm của hai STEP đã đóng **không còn tái lập được** từ cây mã hiện tại.

`[HỆ QUẢ]` Mọi logic riêng của STEP 1.5 đặt trong `scripts/khao_sat_pos_card.py`. Nếu phát hiện bắt
buộc phải sửa module chung → **HARD STOP + báo Owner**.

`[ĐỀ XUẤT]` Đã rà: STEP 1.5 **không cần** sửa module chung. Nhu cầu riêng và cách đáp ứng:

| Nhu cầu | Giải quyết bằng |
|---|---|
| 5 tập khóa ứng viên mỗi bảng | gọi `kc.nhom_f(df, khoa)` **năm lần** mỗi bảng |
| Chẩn đoán liên tục chuỗi tháng | hàm riêng trong `khao_sat_pos_card.py` |
| Chồng lấn khóa K9a / K9b | `pd.Index.intersection` và `.difference` trực tiếp |
| Bảng `NaN` theo `MONTHS_BALANCE` (bằng chứng E2) | hàm riêng trong script STEP |
| 5 kiểm chống cast mù | hàm riêng trong script STEP |
| Figure song song hai bảng | hai subplot, mỗi subplot một `kc.ve_hist` hoặc `kc.ve_tan_so` |

---

## 3. Phạm vi và ngoài phạm vi

### Trong phạm vi

Khảo sát **mô tả** hai bảng thô: schema · missingness · phân phối cột số · phân phối cột hạng mục ·
trùng lặp trên các tập khóa · sàng lọc anomaly · quan hệ khóa và độ phủ · chẩn đoán liên tục chuỗi
tháng · so sánh song song hai bảng ở mức mô tả.

### Ngoài phạm vi — cấm tường minh

feature engineering · tổng hợp cấp khách hàng · tổng hợp cấp `SK_ID_PREV` · `SUM`/`AVG`/`MAX`/`MIN`
của cột đo lường lên hạt cao hơn · tỷ lệ trả trễ · độ trễ thanh toán · tỷ lệ hoàn thành · WOE · IV ·
Gini · MI · target association · bad rate · chọn biến · điền khuyết · mã hoá phục vụ mô hình · chuẩn
hoá · xử lý giá trị cực đoan · kết luận rò rỉ · kết luận ngữ nghĩa thời gian · huấn luyện · tinh
chỉnh · hiệu chuẩn · SHAP · thẻ điểm · bậc rủi ro · hạn mức · frontend · backend · chia tập ·
Holdout · sửa dữ liệu thô · sửa hợp đồng chung · sửa DEC · tạo DEC mới.

### Ranh giới tinh tế — nơi dễ vượt nhất

| Được phép | Bị cấm |
|---|---|
| `groupby(khóa).size()` đếm số dòng con | `groupby(khóa)[cột_đo_lường].agg()` |
| Mô tả phân bố của **chuỗi đếm** K5a, K5b | Gán chuỗi đếm đó thành cột đầu ra |
| Chẩn đoán liên tục chuỗi tháng, `purpose = structural` | Dùng cùng phép tính để sinh feature |
| Mô tả phân phối `SK_DPD` từng bảng | `MAX(SK_DPD)` theo `SK_ID_PREV` hay theo khách hàng |
| Liệt kê tần số `NAME_CONTRACT_STATUS` riêng từng bảng | Hợp nhất tập giá trị hai bảng |
| So sánh phân phối hai bảng bằng figure song song | Gộp hai bảng thành một, hoặc nối chúng |

---

## 4. Input

| File | Dòng | Cột | Vai trò |
|---|---:|---:|---|
| `data/raw/POS_CASH_balance.csv` | 10.001.358 | 8 | bảng chính — PANEL THÁNG |
| `data/raw/credit_card_balance.csv` | 3.840.312 | 23 | bảng chính — PANEL THÁNG |
| `data/raw/application_train.csv` | 307.511 | — | **chỉ đọc cột `SK_ID_CURR`** làm mẫu số độ phủ |
| `docs/tu-dien-du-lieu.md` | — | — | mô tả chính thức: 8 cho POS, 23 cho CARD |

`[OWNER-CHỐT]` Không đọc cột nào khác của `application_train`. **Không đọc `TARGET`.**

---

## 5. Output

| # | File | Ghi chú |
|---|---|---|
| 1 | `scripts/khao_sat_pos_card.py` | chế độ `build` / `validate`, tham số `--out-dir` |
| 2 | `docs/04-khao-sat-pos-card.md` | báo cáo |
| 3 | `docs/evidence/04-khao-sat-pos-card/evidence.json` | evidence, tách hai khối theo tên bảng |
| 4 | `docs/evidence/04-khao-sat-pos-card/figures/01…13-*.png` | đúng 13 figure |

`README.md` và `nhat-ky-thuc-thi.md` chỉ sửa ở Pha cuối và **chỉ khi Owner cho phép**.

---

## 6. Trình tự thực thi

| Pha | Nội dung | Gate ra |
|---|---|---|
| **0** | `verify_raw_data()` tiền kiểm · `git status` · xác nhận `HEAD = 5923f3b`, DEC 48, `DEC-049+` 0 · xác nhận SHA `khao_sat_chung.py` khớp bản trong `18e5436` | 8/8 SHA-256 · baseline khớp |
| **1** | Khung `scripts/khao_sat_pos_card.py`: hằng số, `NGAY_LAP`, danh sách 13 figure hard-code · nạp đủ hai bảng dtype mặc định · **đo bộ nhớ thường trú và đỉnh RSS** | nạp đủ thành công; thất bại → HARD STOP |
| **2** | Áp dtype §11 · **5 kiểm chống cast mù DT1–DT5** · **Layer 2 chín gate** · đối chiếu số mô tả từ điển | bất kỳ gate nào lệch = BLOCK |
| **3** | Nhóm **A · C · D · E · F**; F chạy **5 tập khóa** mỗi bảng; bảng `NaN` theo `MONTHS_BALANCE` (E2) | L3.1–L3.4 × 2 bảng, L3.11–L3.13 |
| **4** | Nhóm **K** — K1…K9c, membership check, chẩn đoán liên tục chuỗi tháng, **join registry rỗng** | L3.5–L3.10, L3.14–L3.17, L3.20, L3.21 |
| **5** | Nhóm **G** — anomaly hai bảng tách riêng; **mục riêng cho giá trị âm**, tách khỏi G1 | L3.18, L3.19, L4.4 |
| **6** | **13 figure** theo danh sách hard-code | L4.18–L4.20 |
| **7** | Render báo cáo · **Layer 4 · 30 gate** · determinism 3 build seed `0 → 1 → 0` · `verify_raw_data()` hậu kiểm | 66/66 lần chạy PASS · 16 sản phẩm byte-identical |
| **8** | `README.md` + `nhat-ky-thuc-thi.md` · trình Owner exact file · checkpoint commit | **Owner cho phép** · stage tường minh · **không push** |

---

## 7. Gate về hạt, khóa và chuỗi tháng

### 7.1. Ba khái niệm khóa — phải phân biệt, không trộn

| # | Khái niệm | Giá trị ở STEP 1.5 |
|---|---|---|
| 1 | **Khóa khai báo / định danh cấu trúc** — `RAW_FILE_SPECS.key_columns` | `(SK_ID_CURR, SK_ID_PREV)` — **quan sát được là KHÔNG duy nhất** ở cả hai bảng |
| 2 | **Tập khóa ứng viên** | năm tập, đo hết, không suy từ kết quả đã biết |
| 3 | **Khóa duy nhất quan sát được ở hạt thô hiện tại** | `(SK_ID_PREV, MONTHS_BALANCE)` |

`[OWNER-CHỐT]` **Cấm** gọi khóa khai báo là duy nhất. **Cấm** gọi `(SK_ID_PREV, MONTHS_BALANCE)` là
*natural key* hay *business key*. **Cấm** suy diễn ngữ nghĩa nghiệp vụ vượt bằng chứng.

### 7.2. Năm tập khóa ứng viên — đo cho **mỗi** bảng

`SK_ID_PREV` · `SK_ID_CURR` + `SK_ID_PREV` · `SK_ID_PREV` + `MONTHS_BALANCE` ·
`SK_ID_PREV` + `SK_ID_CURR` + `MONTHS_BALANCE` · toàn bộ cột.

Mỗi tập báo: số tổ hợp phân biệt · số dòng dôi ra (`keep="first"`) · số dòng thuộc nhóm trùng
(`keep=False`) · kết luận duy nhất hay không.

`[HỆ QUẢ]` Hai định nghĩa trùng lặp cho con số khác nhau. Báo cáo phải ghi rõ đang dùng định nghĩa
nào; `kc.nhom_f` dùng `keep=False`.

### 7.3. `1 dòng ≠ 1 customer-month` — phải đo và phải ghi

Đo `(SK_ID_CURR, MONTHS_BALANCE)` có duy nhất không, và số `SK_ID_PREV` trên mỗi cặp (khách, tháng).
Báo cáo phải chứa câu khẳng định **1 dòng không phải 1 customer-month**.

### 7.4. Chẩn đoán liên tục chuỗi tháng — **chẩn đoán cấu trúc**

```
so_thang_phan_biet = groupby(SK_ID_PREV)[MONTHS_BALANCE].nunique()
be_rong_chuoi      = groupby(SK_ID_PREV)[MONTHS_BALANCE].max()
                   - groupby(SK_ID_PREV)[MONTHS_BALANCE].min() + 1
so_co_lo_hong      = (so_thang_phan_biet != be_rong_chuoi).sum()
```

| Trường | Giá trị ghi vào evidence |
|---|---|
| `purpose` | `structural` |
| `output_purpose` | `integrity_check` |
| `ban_chat` | chẩn đoán cấu trúc, **không** phải feature |

`[OWNER-CHỐT]` **Cấm** biến phép đo này thành feature, cột đầu ra, đầu vào mô hình, feature cấp khách
hàng. **Cấm** dùng để kết luận ngữ nghĩa thời gian, kết luận rò rỉ, hay diễn giải nghiệp vụ.
**Cấm tự giải thích nguyên nhân** của các chuỗi có lỗ hổng.

### 7.5. `MONTHS_BALANCE` — chỉ miền thô

Ghi nunique, min, max, median, tần số theo tháng. **Cấm** mọi phát biểu về mốc quy chiếu, chiều đếm,
*"X tháng trước khi nộp hồ sơ"*, ngữ nghĩa ngày nộp hồ sơ, hay rò rỉ thời gian. Thuộc **STEP 1.6**.

`[OWNER-CHỐT]` `CNT_INSTALMENT_FUTURE` và `CNT_INSTALMENT_MATURE_CUM` là **số đếm kỳ**, **không** phải
cột thời gian. Không đếm chúng vào nhóm cột thời gian.

---

## 8. Gate về missingness

### 8.1. Phạm vi đo

| Bảng | Cột phải báo riêng |
|---|---|
| POS | `CNT_INSTALMENT` · `CNT_INSTALMENT_FUTURE` |
| CARD | khối **giá trị và số lần rút tiền** · khối **kỳ hạn trả góp** · `AMT_PAYMENT_CURRENT` |

Với mỗi cột: số `NaN`, tỷ lệ trên số dòng bảng đó. Với mỗi khối: số dòng `NaN` chung, và **ma trận
giao nhau từng cặp cột** để chứng minh tính đồng khối.

### 8.2. Ba loại vắng mặt — phải phân biệt trong báo cáo

| # | Loại | Cách đo |
|---|---|---|
| 1 | Giá trị thiếu trong một bản ghi | nhóm C |
| 2 | Vắng bản ghi (khóa, tháng) | suy từ K5 và chẩn đoán §7.4 |
| 3 | Thưa cấu trúc | chuỗi tháng chỉ tồn tại trong vòng đời hợp đồng |

### 8.3. Bằng chứng E1, E2, E3 — ranh giới ngôn ngữ

| Mã | Đo gì |
|---|---|
| **E1** | Trong các dòng có `AMT_DRAWINGS_ATM_CURRENT` là `NaN`, phân phối của `AMT_DRAWINGS_CURRENT`: bao nhiêu `NaN`, bao nhiêu bằng 0, bao nhiêu khác 0. Kèm đối chứng trên phần bù |
| **E2** | Tỷ lệ `NaN` theo `MONTHS_BALANCE` cho các cột missing nhiều nhất — **bảng số liệu**, không figure |
| **E3** | Phân bố `NAME_CONTRACT_STATUS` của các dòng thuộc khối missing |

`[OWNER-CHỐT]` **Ngôn ngữ bắt buộc: "tương thích với".** **Cấm** dùng "chứng minh", "cho thấy rằng",
hay bất kỳ cách nói nào biến bằng chứng tương thích thành kết luận.

`[OWNER-CHỐT]` Ngữ nghĩa `NaN` giữ **`[CHƯA XÁC ĐỊNH]`**. **Cấm** diễn giải `NaN` thành `0`, thành
*không có giao dịch*, *không có dữ liệu*, hay *không áp dụng*. **Cấm** chọn chiến lược xử lý ở STEP
1.5.

---

## 9. Gate về độ phủ và chồng lấn khóa

### 9.1. Membership check — **không** phải phép nối

```
app_ids = Index(read_csv(application_train, usecols=["SK_ID_CURR"]).SK_ID_CURR.unique())
K8a = len(Index(pos.SK_ID_CURR.unique()).intersection(app_ids))
K8b = len(Index(card.SK_ID_CURR.unique()).intersection(app_ids))
K6  = len(Index(bang.SK_ID_CURR.unique()).difference(app_ids))   # cho từng bảng
```

### 9.2. Chồng lấn khóa

```
K9a: Index(pos.SK_ID_PREV.unique())  vs  Index(card.SK_ID_PREV.unique())
K9b: Index(pos.SK_ID_CURR.unique())  vs  Index(card.SK_ID_CURR.unique())
```
Mỗi cái báo ba con số: chỉ POS · chỉ CARD · cả hai. **Phải báo kể cả khi bằng 0.**

`K9c`: với cùng `SK_ID_PREV`, `SK_ID_CURR` ở hai bảng có trùng không. `[QUAN SÁT]` Nếu K9a cho giao
bằng 0 thì K9c **không có cặp nào để đối chiếu**; khi đó phải ghi rõ **"không áp dụng vì giao rỗng"**
kèm con số, **không** để trống, **không** bỏ mục.

### 9.3. Join registry **RỖNG**

`[OWNER-CHỐT]` STEP 1.5 không cần phép nối pandas nào cho các câu hỏi đã chốt. Join registry rỗng và
**phải được khai báo tường minh** trong báo cáo và evidence kèm một câu nói rõ đây là kết quả hợp lệ,
không phải thiếu sót. **Cấm tạo phép nối giả** chỉ để registry không rỗng.

`[HỆ QUẢ]` Phát biểu này giới hạn ở STEP 1.5 với bộ câu hỏi hiện tại; nó **không** phải lệnh cấm
vĩnh viễn mọi phép nối ở mọi STEP.

### 9.4. Cấm bất biến tương đương

`[OWNER-CHỐT]` **Cấm** mọi bất biến giả định POS và CARD tương đương về độ phủ, cardinality hay cấu
trúc. Đặc biệt **cấm `K8b ≤ K8a`** — bất biến của STEP 1.3, sinh ra từ topology hai tầng, không có
nghĩa ở đây. Hai con số độc lập, mỗi con số chỉ bị chặn trên bởi mẫu số 307.511.

---

## 10. Gate về anomaly và giá trị âm

### 10.1. G1 — suy từ metadata

`[OWNER-CHỐT]` Giữ nguyên khung G1–G8 và bốn điều kiện G1 đã dùng ở STEP 1.2, 1.3, 1.4. Loại trừ cấu
trúc suy từ `RAW_FILE_SPECS.key_columns` hợp với `TARGET_COLUMN` nếu bảng có.

**Cấm** hard-code ngoại lệ. **Cấm** hard-code giá trị sentinel. **Cấm** biến mode, min hay max thành
anomaly nghiệp vụ. Mọi phát hiện là **ứng viên**, `semantic_interpretation = unresolved`,
`no_transformation_in_step = true`, `handoff for PHASE 2`.

### 10.2. Giá trị âm ở cột tiền CARD — mục riêng, tách khỏi G1

`[OWNER-CHỐT]` Ghi thành **mục riêng**, giữ `[CHƯA XÁC ĐỊNH]`. **Cấm** gọi là lỗi, dữ liệu không hợp
lệ, hay sentinel. **Cấm** biến đổi, clip, winsorize, thay thế. **Cấm** kết luận anomaly nghiệp vụ khi
chưa có bằng chứng.

### 10.3. `NAME_CONTRACT_STATUS`

Liệt kê tập giá trị và tần số **riêng từng bảng**. **Cấm hợp nhất tập giá trị.** Giá trị không có
trong mô tả chính thức → **G4** như `candidate anomaly`. **Cấm** gán ý nghĩa nghiệp vụ, xếp mức rủi
ro, hay nhóm mã.

### 10.4. `SK_DPD` và `SK_DPD_DEF`

Chỉ mô tả phân phối và tỷ lệ bằng 0, **riêng từng bảng**. **Cấm** `MAX(SK_DPD)` theo `SK_ID_PREV` hay
theo khách hàng. **Cấm** đặt ngưỡng phân loại quá hạn. **Cấm** gọi `SK_DPD > 0` là "quá hạn" như một
nhãn. **Cấm** suy mức rủi ro. **Cấm** so với `TARGET`.

---

## 11. Gate về dtype — **không cast mù**

### 11.1. Bảng dtype

```
POS_CASH_balance
  SK_ID_PREV=int32 · SK_ID_CURR=int32 · MONTHS_BALANCE=int8
  SK_DPD=int16 · SK_DPD_DEF=int16
  NAME_CONTRACT_STATUS: đọc object -> chuyển category (danh mục sắp xếp tường minh)
  CNT_INSTALMENT, CNT_INSTALMENT_FUTURE: GIỮ float64 (có NaN)

credit_card_balance
  SK_ID_PREV=int32 · SK_ID_CURR=int32 · MONTHS_BALANCE=int8
  SK_DPD=int16 · SK_DPD_DEF=int16
  CNT_DRAWINGS_CURRENT=int16 · AMT_CREDIT_LIMIT_ACTUAL=int32
  NAME_CONTRACT_STATUS: đọc object -> chuyển category (danh mục sắp xếp tường minh)
  Toàn bộ AMT_* và CNT_* còn lại: GIỮ float64
```

`[OWNER-CHỐT]` **Cấm ép dtype chỉ vì muốn giảm RAM.** Cột có `NaN` **không được** ép sang kiểu
nguyên. Mọi cột đo lường liên tục giữ `float64`.

### 11.2. Năm kiểm chống cast mù — DT1…DT5, HARD STOP

| ID | Kiểm | PASS khi | HARD STOP khi |
|---|---|---|---|
| **DT1** | nullability | mọi cột được ép sang kiểu nguyên có **0** `NaN` trước khi ép | có cột `NaN` bị ép sang kiểu nguyên |
| **DT2** | bảo toàn giá trị | so sánh từng phần tử trước và sau khi ép cho kết quả **bằng nhau tuyệt đối** | có một giá trị lệch |
| **DT3** | tương thích miền | min và max trước khi ép nằm trong miền của kiểu đích | tràn miền |
| **DT4** | số dòng | số dòng trước bằng sau | lệch |
| **DT5** | toàn vẹn khóa | số tổ hợp `(SK_ID_PREV, MONTHS_BALANCE)` phân biệt trước bằng sau; tập danh mục `category` bằng tập giá trị `object` ban đầu | lệch |

`[HỆ QUẢ]` DT2 chạy trên **toàn bộ** dữ liệu, không lấy mẫu. Kết quả cả năm kiểm ghi vào evidence để
Layer 3 đối chiếu lại.

### 11.3. `category` — bảy ràng buộc

Đọc `object` trước · chuyển `category` **sau khi nạp** · danh mục lấy **từ chính dữ liệu** rồi
`sorted()` · **không** hard-code danh mục · **không** giữ bản `object` song song · nhận diện cột hạng
mục phải bắt **cả** `object` lẫn `category` · báo cáo và evidence phản ánh **dtype thực tế sau khi
thực thi**.

`[HỆ QUẢ]` Ràng buộc thứ sáu dùng đúng biểu thức đã sửa ở STEP 1.3:
`pd.api.types.is_object_dtype(s) or isinstance(s.dtype, pd.CategoricalDtype)`.

---

## 12. Đặc tả 13 figure

`[OWNER-CHỐT]` Danh sách cố định, hard-code trong script. **Không thêm, không bớt. Không có figure
14.** Biến không tồn tại → **HARD STOP + OWNER REVIEW**, không tự thay thế.

| # | Tên file | Nội dung | Mẫu số | Hạt | Nguồn |
|---|---|---|---|---|---|
| 1 | `01-pos-missingness.png` | tỷ lệ missing 8 cột | 10.001.358 | PANEL | POS |
| 2 | `02-card-missingness.png` | tỷ lệ missing 23 cột | 3.840.312 | PANEL | CARD |
| 3 | `03-months-balance-both.png` | `MONTHS_BALANCE`, hai phân phối cạnh nhau | dòng mỗi bảng | PANEL | cả hai |
| 4 | `04-pos-instalment-counts.png` | `CNT_INSTALMENT`, `CNT_INSTALMENT_FUTURE` | dòng không `NaN` mỗi cột | PANEL | POS |
| 5 | `05-pos-dpd.png` | `SK_DPD`, `SK_DPD_DEF` | dòng không `NaN` mỗi cột | PANEL | POS |
| 6 | `06-card-balance-limit.png` | `AMT_BALANCE`, `AMT_CREDIT_LIMIT_ACTUAL`, `AMT_TOTAL_RECEIVABLE`, `AMT_PAYMENT_TOTAL_CURRENT` | dòng không `NaN` mỗi cột | PANEL | CARD |
| 7 | `07-card-drawings-amt.png` | `AMT_DRAWINGS_CURRENT` và ba kênh ATM, POS, OTHER | dòng không `NaN` mỗi cột | PANEL | CARD |
| 8 | `08-card-drawings-cnt.png` | `CNT_DRAWINGS_CURRENT` và ba kênh | dòng không `NaN` mỗi cột | PANEL | CARD |
| 9 | `09-card-dpd.png` | `SK_DPD`, `SK_DPD_DEF` | dòng không `NaN` mỗi cột | PANEL | CARD |
| 10 | `10-contract-status-both.png` | tần số, **hai bảng riêng**, không hợp nhất | dòng mỗi bảng | PANEL | cả hai |
| 11 | `11-months-per-prev-both.png` | K5a và K5b, hai phân bố | số `SK_ID_PREV` phân biệt mỗi bảng | PANEL→ENTITY | cả hai |
| 12 | `12-coverage.png` | **chỉ K8a và K8b** | **307.511** | KHÁCH HÀNG | cả hai |
| 13 | `13-key-overlap.png` | **chỉ K9a và K9b** | số khóa phân biệt mỗi bảng | ENTITY + KHÁCH HÀNG | cả hai |

`[ĐỀ XUẤT]` Ràng buộc trình bày: figure 5 và 9 có đuôi rất dài với hơn 96 % giá trị bằng 0 — dùng
`gioi_han_p99=True` hoặc trục log, và **khai báo trong chú thích**. Figure 1 có 2/8 cột `NaN` ở mức
0,26 % nên thanh gần như vô hình — ghi kèm **số tuyệt đối**. Figure 13 có thể có một cột bằng 0; đó
là **phát hiện**, giữ nguyên, không ẩn.

`[OWNER-CHỐT]` Bằng chứng E2 ghi dưới dạng **bảng số liệu** trong báo cáo và evidence. **Không** tạo
figure cho nó.

---

## 13. Ma trận validation — 62 gate định nghĩa, 66 lần chạy

`[QUAN SÁT]` Bốn gate `L3.1`–`L3.4` chạy một lần cho mỗi bảng, nên số lần chạy lớn hơn số định nghĩa.
Báo cáo sau cook phải ghi **cả hai con số**, không được nhập nhằng.

| Tầng | Định nghĩa | Lần chạy |
|---|---:|---:|
| L1 | 1 | 1 |
| L2 | 9 | 9 |
| L3 | 22 | 26 |
| L4 | 30 | 30 |
| **Tổng** | **62** | **66** |

### L1 — toàn vẹn nguồn

| ID | Mục tiêu | PASS khi | HARD STOP |
|---|---|---|---|
| L1.1 | `verify_raw_data()` 8/8 SHA-256, chạy **trước** và **sau** build | 8/8 khớp | bất kỳ file nào lệch |

### L2 — đối chiếu nguồn, chín gate của phụ lục §8

| ID | Mục tiêu | PASS khi |
|---|---|---|
| L2.1 | số dòng POS | = 10.001.358 |
| L2.2 | số cột POS | = 8 |
| L2.3 | POS có `SK_ID_PREV`, `SK_ID_CURR` | cả hai có mặt |
| L2.4 | số dòng CARD | = 3.840.312 |
| L2.5 | số cột CARD | = 23 |
| L2.6 | CARD có `SK_ID_PREV`, `SK_ID_CURR` | cả hai có mặt |
| L2.7 | CARD có `AMT_RECIVABLE` viết **thiếu chữ E** | tên cột khớp nguyên văn nguồn |
| L2.8 | độ phủ | K8a ≤ 307.511 **và** K8b ≤ 307.511 |
| L2.9 | cột chung | **6** cột chung tổng cộng, hoặc phân rã **4 ngoài khóa + 2 khóa** |

Mọi gate L2 lệch = **BLOCK**, dừng build.

### L3 — bất biến toán học và quan hệ

| ID | Mục tiêu | PASS khi |
|---|---|---|
| L3.1 ×2 | missing + non-missing = n | đúng cho mọi cột, mỗi bảng |
| L3.2 ×2 | nunique ≤ non-missing | đúng cho mọi cột |
| L3.3 ×2 | tổng tần số + `NaN` = n | đúng cho mọi cột hạng mục |
| L3.4 ×2 | thứ tự phân vị không giảm | min ≤ p1 ≤ p25 ≤ median ≤ p75 ≤ p99 ≤ max |
| L3.5 | K8a chặn trên | ≤ 307.511 |
| L3.6 | K8b chặn trên | ≤ 307.511 |
| L3.7 | tổng K5a | = 10.001.358 |
| L3.8 | tổng K5b | = 3.840.312 |
| L3.9 | K6 POS chặn trên | ≤ số `SK_ID_CURR` phân biệt của POS |
| L3.10 | K6 CARD chặn trên | ≤ số `SK_ID_CURR` phân biệt của CARD |
| L3.11 | khóa panel POS | `(SK_ID_PREV, MONTHS_BALANCE)` duy nhất |
| L3.12 | khóa panel CARD | `(SK_ID_PREV, MONTHS_BALANCE)` duy nhất |
| L3.13 | khảo sát khóa ứng viên | **5 tập** cho **mỗi** bảng, đúng thứ tự khai báo |
| L3.14 | K9a, K9b, K9c | có con số cụ thể, **kể cả khi bằng 0** |
| L3.15 | phân rã chồng lấn | chỉ POS + chỉ CARD + cả hai = số khóa phân biệt của hợp hai tập |
| L3.16 | join registry | **rỗng** và có khai báo tường minh trong evidence |
| L3.17 | cấm bất biến tương đương | **0** xuất hiện của `K8b ≤ K8a` ở mọi tầng kiểm định; evidence ghi rõ bất biến này đã bị loại |
| L3.18 | G1 loại trừ | đúng `RAW_FILE_SPECS.key_columns` hợp `{TARGET nếu có}` |
| L3.19 | G1 và cột khóa | **0** phát hiện G1 rơi vào cột khóa |
| L3.20 | chẩn đoán chuỗi tháng | evidence ghi `purpose = structural`, `output_purpose = integrity_check` |
| L3.21 | miền `MONTHS_BALANCE` | 96 giá trị phân biệt, −96 … −1, **liên tục**, ở **cả hai** bảng |
| L3.22 | năm kiểm chống cast mù | evidence chứa kết quả **DT1…DT5** và cả năm PASS |

### L4 — tài liệu, evidence, phạm vi, AST, provenance

| ID | Mục tiêu | PASS khi |
|---|---|---|
| L4.1 | bảng Markdown | 0 dòng lệch ô |
| L4.2 | ký tự điều khiển | 0 |
| L4.3 | anchor | 0 anchor treo |
| L4.4 | anomaly | mỗi mục đủ 5 trường + `handoff` |
| L4.5 | AST module cấm | 0 import, 0 lời gọi đọc đồng hồ/máy/thư mục |
| L4.6 | đường dẫn tuyệt đối | 0 trong báo cáo và evidence |
| L4.7 | từ bị cấm | 0 trong `kc.TU_BI_CAM` |
| L4.8 | nhãn | `NON-PARAMETER` ở đầu tài liệu |
| L4.9 | thứ tự | mục khai báo hạt đứng **trước** mọi con số |
| L4.10 | câu cấm gộp `SK_DPD` | có trong báo cáo |
| L4.11 | câu cấm ngưỡng quá hạn | có trong báo cáo |
| L4.12 | câu cấm gộp hai bảng | có trong báo cáo |
| L4.13 | câu về cột đếm kỳ | ghi rõ `CNT_INSTALMENT_FUTURE` và `CNT_INSTALMENT_MATURE_CUM` **không** phải cột thời gian |
| L4.14 | câu về hạt | ghi rõ **1 dòng ≠ 1 customer-month** |
| L4.15 | số cột chung | viết **6 tổng cộng** hoặc **4 ngoài khóa + 2 khóa**; **0** chỗ ghi "4 cột chung" trống trơn |
| L4.16 | tên cột nguồn | `AMT_RECIVABLE` xuất hiện đúng cách viết nguồn |
| L4.17 | hạng mục | `NAME_CONTRACT_STATUS` liệt kê **riêng** hai bảng, **0** chỗ hợp nhất |
| L4.18 | số figure | đúng **13**, khớp danh sách hard-code |
| L4.19 | figure trên đĩa | khớp `figure_inventory` trong evidence |
| L4.20 | tham chiếu figure | mọi figure được báo cáo tham chiếu |
| L4.21 | ngữ nghĩa thời gian | **0** kết luận; có trỏ tới **STEP 1.6** |
| L4.22 | chỉ số bị cấm | **0** WOE, IV, Gini, MI, bad rate, target association |
| L4.23 | định dạng số | số kiểu Việt trong báo cáo |
| L4.24 | báo cáo khớp evidence | các con số then chốt xuất hiện đúng trong cả hai |
| L4.25 | tách bảng | evidence có đúng hai khối theo tên bảng, **không** trộn |
| L4.26 | join | AST **0** lời gọi `.merge(`, nhất quán với join registry rỗng |
| L4.27 | aggregation | AST liệt kê mọi `groupby`, `agg`, `sum`, `mean`, `max`, `min` — **thẩm định sáu chiều** trước khi kết luận |
| L4.28 | `NaN` → `0` | **0** phép gán `fillna(0)` hay tương đương trong mã nguồn |
| L4.29 | ngôn ngữ bằng chứng | quanh E1, E2, E3 dùng **"tương thích với"**; **0** lần dùng "chứng minh" |
| L4.30 | dtype | evidence phản ánh dtype thực tế sau khi thực thi, `NAME_CONTRACT_STATUS` là `category` ở cả hai bảng |

### Ba nguyên tắc bắt buộc cho mọi gate Layer 4

1. **Chuẩn hoá khoảng trắng trước khi so chuỗi** — `" ".join(md.split())`. Văn bản Markdown ngắt dòng
   tự do; tìm chuỗi thô sẽ báo động sai.
2. **Checker không được tự khớp câu cấm của chính nó.** Câu tuyên bố ranh giới chứa đúng những từ bị
   quét. Tách câu đó thành hằng số dùng chung cho render và validate, và loại nó khỏi vùng quét.
3. **Đếm lời gọi hàm bằng AST, không bằng đếm chuỗi.** Biểu thức đếm của chính gate sẽ tự khớp nếu
   dùng `src.count(...)`.

`[HỆ QUẢ]` Ba nguyên tắc trên rút từ **tám lần** checker báo động sai trong dự án này, gần nhất là
L4.18 và L4.24 của STEP 1.4. Mỗi lần, tài liệu và dữ liệu đều đúng; checker sai.

### AST là lưới an toàn, không phải bằng chứng

`[OWNER-CHỐT]` Mọi phát hiện AST phải thẩm định bằng **sáu chiều**: `grain` · `join registry` ·
`intent` · `purpose` · `output_purpose` · `column provenance`.

| Không phải vi phạm | Là vi phạm |
|---|---|
| `str.join` của Python | phép nối pandas mang cột đo lường qua hạt |
| `groupby(khóa).size()` — cardinality | `groupby(khóa)[cột_đo_lường].agg()` |
| `sum()` đếm `NaN` ở hạt hiện tại | `SUM`/`AVG`/`MAX`/`MIN` cột đo lường lên hạt cao hơn |
| `max`/`min` của `MONTHS_BALANCE` trong chẩn đoán §7.4 | cùng phép tính nhưng ghi ra cột đầu ra |

---

## 14. Giao thức determinism

| Yếu tố | Xử lý |
|---|---|
| `NGAY_LAP` | hằng số `"2026-09-28"` trong script, **không** đọc đồng hồ |
| Đồng hồ, host, PID, đường dẫn tuyệt đối | **không** xuất hiện trong báo cáo hay evidence |
| `PYTHONHASHSEED` | `sorted()` cho mọi vòng lặp trên tên cột và hạng mục |
| Tập khóa | `pd.Index`, **không** `set` của Python |
| Thứ tự `category` | danh mục **sắp xếp tường minh**, lấy từ dữ liệu rồi `sorted()` |
| `value_counts` hoà nhau | khoá thứ tự phụ theo tên hạng mục |
| JSON | `sort_keys=True`, `allow_nan=False`, không numpy scalar |
| PNG | `metadata={"Software": None}` |
| Đỉnh RSS | **chỉ in ra stdout**, **không** ghi vào evidence |

**Giao thức:** 3 build, `PYTHONHASHSEED` `0 → 1 → 0`, thư mục riêng, so **byte** với build trong
repo. So sánh **16 sản phẩm**: báo cáo, evidence, và **13 figure**.

`[HỆ QUẢ]` Script thay đổi sẽ đổi `script_sha256` nằm trong provenance, nên mọi lần sửa script
**bắt buộc rebuild toàn bộ** trước khi validate lại.

`[OWNER-CHỐT]` **Đỉnh RSS không phải tiêu chí nghiệm thu.** Nó phụ thuộc máy và dao động giữa các lần
chạy cùng một mã nguồn.

---

## 15. Giao thức provenance

Khối `provenance` trong evidence và mục 0 của báo cáo phải ghi:

| Trường | Nội dung |
|---|---|
| `NGAY_LAP` | `2026-09-28` |
| `file_tho` | đường dẫn **tương đối** và SHA-256 của `POS_CASH_balance.csv`, `credit_card_balance.csv`, `application_train.csv` |
| `script_file`, `script_sha256` | `scripts/khao_sat_pos_card.py` |
| `module_chung_file`, `module_chung_sha256` | `scripts/khao_sat_chung.py` — phải khớp bản trong `18e5436` |
| `dictionary_file` | `docs/tu-dien-du-lieu.md` |
| Phiên bản | Python · pandas · numpy · matplotlib |
| `raw_integrity` | `DAT 8/8 SHA-256` |
| `nhan` | `DESCRIPTIVE ONLY - NON-PARAMETER` |

**Manifest đầu vào và đầu ra:** evidence ghi `figure_inventory` gồm đúng 13 tên file, và Layer 4 đối
chiếu với danh sách file thật trên đĩa.

---

## 16. Điều kiện HARD STOP

| # | Điều kiện |
|---|---|
| 1 | `verify_raw_data()` không đạt, trước hoặc sau build |
| 2 | Bất kỳ gate Layer 2 nào lệch |
| 3 | Nạp đủ thất bại — **không** tự chuyển sang chunked scan |
| 4 | Bất kỳ kiểm DT1…DT5 nào không PASS |
| 5 | Một biến trong 13 figure không tồn tại |
| 6 | Cardinality của một cột hạng mục vượt ngưỡng đọc được khi render — **không** tự chuyển top-N |
| 7 | Determinism fail — có sản phẩm không byte-identical |
| 8 | Phát hiện phải sửa `scripts/khao_sat_chung.py` |
| 9 | Phát hiện phải sửa hợp đồng chung, phụ lục, `plan.md`, DEC, hay bất kỳ source-of-truth nào |
| 10 | Phát hiện nhu cầu tạo DEC mới hoặc điền một `[CHƯA CHỐT]` |
| 11 | AST phát hiện thao tác bị cấm mà thẩm định sáu chiều **xác nhận** là vi phạm |
| 12 | Phát hiện kết luận ngữ nghĩa thời gian vượt phạm vi STEP 1.5 |
| 13 | Phát hiện feature engineering hoặc aggregation ngoài ranh giới |
| 14 | Phát hiện logic target association được đưa vào thực thi |
| 15 | Validator báo lỗi mà **chưa xác định được** là lỗi validator hay lỗi tài liệu |

`[HỆ QUẢ]` Điều kiện 15 là bài học đắt nhất của dự án: tám lần checker sai, không lần nào tài liệu
sai. **Điều tra trước, sửa sau.** Không sửa tài liệu để chiều checker.

`[QUAN SÁT]` **`K8b > K8a` KHÔNG phải điều kiện HARD STOP**, và cũng không phải điều kiện BLOCK. Phải
ghi rõ trong mã nguồn để không ai bê nhầm bất biến của STEP 1.3 sang.

---

## 17. File dự kiến thay đổi khi cook

### Tạo mới

`scripts/khao_sat_pos_card.py` · `docs/04-khao-sat-pos-card.md` ·
`docs/evidence/04-khao-sat-pos-card/evidence.json` ·
`docs/evidence/04-khao-sat-pos-card/figures/01…13-*.png`

### Sửa ở Pha 8, chỉ khi Owner cho phép

`README.md` · `plans/260925-roadmap-phase-0-10/nhat-ky-thuc-thi.md`

### Tuyệt đối không chạm

`scripts/khao_sat_chung.py` — **đóng băng** · `scripts/khao_sat_application_train.py` ·
`scripts/khao_sat_bureau.py` · `scripts/khao_sat_previous.py` · `src/**` · `tests/**` · `data/**` ·
`docs/quyet-dinh-da-chot.md` · `docs/00-pham-vi-du-an.md` · `docs/tu-dien-du-lieu.md` ·
`docs/01-*` · `docs/02-*` · `docs/03-*` · `docs/evidence/01-*` · `docs/evidence/02-*` ·
`docs/evidence/03-*` · `plan.md` · `hop-dong-chung-step-1-3-1-5.md` · `hop-dong-thuc-thi-step-1-2.md` ·
`phu-luc-step-1-3-bureau.md` · `phu-luc-step-1-4-previous.md` · `phu-luc-step-1-5-pos-card.md` ·
`ke-hoach-thuc-thi-step-1-3.md` · `ke-hoach-thuc-thi-step-1-4.md` · `requirements.in` ·
`requirements.txt` · `.gitignore` · `docs/khao-sat-chi-so-credit-scoring.md` ·
`docs/tieu-chi-danh-gia-du-an.md`

### Checkpoint commit

Một commit sau khi Owner duyệt báo cáo. Stage bằng đường dẫn tường minh, **không** `git add -A`.
Thông điệp đề xuất: `feat: complete phase 1 step 1.5 eda pos cash and credit card balance`.
**Không push.**

---

## 18. Rủi ro và mục chưa giải quyết

### Chín rủi ro của phụ lục §10, cộng bốn rủi ro riêng của khâu thực thi

| # | Rủi ro | Xử lý trong plan |
|---|---|---|
| R1–R9 | theo phụ lục §10 | gate tương ứng ở mục 13 |
| **R10** | Checker tự khớp câu cấm của chính nó | ba nguyên tắc bắt buộc ở mục 13 |
| **R11** | Đếm lời gọi hàm bằng chuỗi thay vì AST | nguyên tắc 3 ở mục 13; L4.26, L4.27 |
| **R12** | Nhập nhằng giữa số gate **định nghĩa** và số **lần chạy** | mục 13 ghi cả hai; báo cáo sau cook bắt buộc ghi cả hai |
| **R13** | Hai định nghĩa trùng lặp khác nhau bị trộn | §7.2 bắt buộc ghi rõ đang dùng `keep="first"` hay `keep=False` |

### Mục giữ `[CHƯA XÁC ĐỊNH]` — không giải quyết ở STEP 1.5

| # | Mục |
|---|---|
| 1 | Ngữ nghĩa `NaN` ở hai cột của POS và ba khối của CARD |
| 2 | Ngữ nghĩa giá trị âm ở các cột tiền của CARD |
| 3 | Ngữ nghĩa mode bằng 0 ở các cột được G1 sàng lọc |
| 4 | Ngữ nghĩa thời gian của `MONTHS_BALANCE` — **STEP 1.6** |
| 5 | Nguyên nhân các chuỗi tháng có lỗ hổng |
| 6 | Nguyên nhân của mức chồng lấn `SK_ID_PREV` giữa hai bảng |

### Mục cần Owner quyết định sau, không chặn cook

| # | Mục |
|---|---|
| 1 | Thời điểm đồng bộ ba điểm lỗi thời trong hợp đồng chung — xem §2.1 |
| 2 | Có cập nhật `README.md` và `nhat-ky-thuc-thi.md` trong cùng commit STEP 1.5 hay tách commit bookkeeping riêng như STEP 1.3 và 1.4 |

---

## 19. Checkpoint duyệt của Owner

Trước khi `ck cook`, Owner cần xác nhận:

| # | Mục cần xác nhận |
|---|---|
| 1 | Trình tự 9 Pha ở mục 6 |
| 2 | Ba khái niệm khóa và năm tập khóa ứng viên ở mục 7 |
| 3 | Ranh giới của chẩn đoán liên tục chuỗi tháng ở §7.4 |
| 4 | Ba loại vắng mặt và ranh giới ngôn ngữ E1 E2 E3 ở mục 8 |
| 5 | Join registry rỗng và cách khai báo ở §9.3 |
| 6 | Bảng dtype và năm kiểm chống cast mù ở mục 11 |
| 7 | Đặc tả 13 figure ở mục 12, gồm ba ràng buộc trình bày |
| 8 | Ma trận **62 gate định nghĩa / 66 lần chạy** ở mục 13 |
| 9 | 15 điều kiện HARD STOP ở mục 16 |
| 10 | Danh sách file dự kiến thay đổi ở mục 17 |

---

## 20. Trạng thái

`[ĐỀ XUẤT — CHƯA OWNER DUYỆT]` — chờ Owner duyệt trước khi `ck cook`.
**Chưa cook. Chưa tạo script. Chưa tạo report. Chưa tạo evidence. Chưa tạo figure. Chưa commit.
Chưa push. Không auto-chain sang STEP 1.6.**
