# Hợp đồng thực thi — STEP 1.2

**PHASE 1 · STEP 1.2 — EDA `application_train`: Target, Missingness, Distribution & Anomaly Inventory**

**Ngày persist:** 2026-09-27
**Trạng thái:** **CONTRACT READY — EXECUTION NOT STARTED**
**Baseline khi persist:** `a2394ed`

---

## 0. Tài liệu này là gì

Hợp đồng thực thi cho **một STEP**, lập trước khi thực thi và đã được Owner duyệt. Nó tồn tại vì
`plan.md` chỉ mô tả **mức PHASE**, còn `nhat-ky-thuc-thi.md` ghi **trạng thái** — không chỗ nào giữ
ranh giới thực thi chi tiết của một STEP.

**Tài liệu này KHÔNG phải quyết định của dự án.** Các mục Owner chốt trong đây là
**EXECUTION CLARIFICATIONS cho STEP 1.2**, không phải governance DEC.

| Nó không làm gì |
|---|
| Không tạo DEC. Nhật ký quyết định giữ **đúng 48 mục** |
| Không giải quyết mục nào trong **8 nhóm `[CHƯA CHỐT]`** |
| Không sửa `plan.md`, `docs/quyet-dinh-da-chot.md`, `docs/00-pham-vi-du-an.md` |
| Không chứa tham số tiền xử lý, ngưỡng chọn feature, ngưỡng rò rỉ, metric/ngưỡng chọn model, phương pháp hiệu chuẩn, hằng số scorecard, ngưỡng cắt nghiệp vụ |

### Quy ước nhãn

| Nhãn | Nghĩa |
|---|---|
| `[OWNER-CHỐT]` | Owner đã chốt, trích từ nguồn trong repo hoặc từ chỉ thị của Owner |
| `[HỆ QUẢ]` | Suy trực tiếp và bắt buộc từ một `[OWNER-CHỐT]` |
| `[QUAN SÁT]` | Đã đo, kiểm chứng lại được |
| `[CHƯA CHỐT]` | Còn mở, quyết ở PHASE ghi kèm |

---

## 1. Phạm vi STEP 1.2

`[OWNER-CHỐT]` Nguồn: `plan.md` mục PHASE 1 — *"EDA `application_train`: biến mục tiêu, mức mất cân
bằng, phân bố, missing, anomaly"*. Provenance: **ROADMAP** (`nhat-ky-thuc-thi.md` Phần 2).

Ba mục tiêu:

1. Lập **inventory mô tả đầy đủ** của `application_train.csv` trên bốn trục: schema, biến mục tiêu,
   missingness, phân phối.
2. Lập **inventory anomaly ứng viên** dưới dạng bằng chứng quan sát, kèm cột / bản ghi / tỷ lệ bị
   ảnh hưởng, **không kèm phán quyết** đó là lỗi dữ liệu.
3. Tạo **evidence tái lập được** làm đầu vào cho STEP 1.6, 1.7, 1.8 và cho PHASE 2 khi PHASE 2 ra
   quyết định.

STEP 1.2 **không** nhằm cải thiện dữ liệu, không nhằm chuẩn bị dữ liệu, không nhằm chọn feature.

| Mục | Giá trị |
|---|---|
| Bảng duy nhất | `data/raw/application_train.csv` |
| Sáu bảng phụ | **Ngoài phạm vi** — STEP 1.3, 1.4, 1.5 |
| `application_test.csv`, `sample_submission.csv` | **Không đọc** — DEC-005, DEC-006 |

---

## 2. Bảy nhóm bắt buộc A–G

### A. Dataset / schema inventory

| # | Hạng mục |
|---|---|
| A1 | Số dòng, số cột |
| A2 | Danh sách 122 tên cột theo thứ tự xuất hiện trong file, giữ nguyên tên thô |
| A3 | dtype **quan sát được** của từng cột |
| A4 | Số cột theo từng dtype |
| A5 | Số giá trị phân biệt (`nunique`), có và không tính `NaN` |
| A6 | Có `NaN` hay không, từng cột |
| A7 | Kích thước file, SHA-256 |
| A8 | Phiên bản Python và pandas |

`[OWNER-CHỐT] Q6` **Chỉ phân nhóm theo dtype quan sát được.** Không tạo semantic taxonomy
numeric/categorical, vì taxonomy đó có thể bị PHASE 2 đọc thành quyết định encoding.

`[HỆ QUẢ]` Nhóm D áp cho cột dtype `int64` / `float64`; nhóm E áp cho cột dtype `object`. Hệ quả
thật, phải ghi rõ trong báo cáo: 20 cờ `FLAG_DOCUMENT_*` có dtype `int64` nên **vào nhóm D và nhận
đủ min/max/mean/quantile**, dù mean của một cờ nhị phân chỉ là tỷ lệ bật. Đây là hệ quả của **luật
phân nhóm theo dtype**, không phải phát biểu rằng cờ đó là biến liên tục.

### B. Target inventory

| # | Hạng mục |
|---|---|
| B1 | Miền giá trị thật của `TARGET` |
| B2 | Số bản ghi lớp 0, lớp 1 |
| B3 | Tỷ lệ phần trăm từng lớp |
| B4 | Tỷ lệ mất cân bằng dạng `1 : k` |
| B5 | Số `NaN` trong `TARGET` |
| B6 | Có giá trị nào ngoài `{0, 1}` |
| B7 | Accuracy của bộ dự đoán hằng "tất cả lớp 0" — **chỉ để chứng minh accuracy không dùng được**, không phải kết quả model |

### C. Missingness

| # | Hạng mục |
|---|---|
| C1 | Số `NaN` từng cột |
| C2 | Tỷ lệ `NaN` từng cột |
| C3 | Xếp hạng giảm dần theo tỷ lệ `NaN` |
| C4 | Số cột không có `NaN` |
| C5 | Nhóm cột có cùng đúng một tỷ lệ missing — dấu hiệu **quan sát** rằng chúng missing cùng nhau |
| C6 | Phân bố số cột missing trên mỗi dòng |
| C7 | Số dòng không missing cột nào |

`[HỆ QUẢ]` C5 là quan sát về **đồng xuất hiện**, không phải kết luận về cơ chế missing
(MCAR / MAR / MNAR). Không suy ra cơ chế. Không đề xuất chiến lược impute.

`[HỆ QUẢ]` C3 là **xếp hạng**, không phải danh sách ứng viên loại bỏ. Báo cáo phải ghi rõ: cột
missing 69 % không có nghĩa là cột nên bị loại.

### D. Phân phối cột dtype số

Thống kê tính **bỏ qua `NaN`**; báo cáo ghi rõ mẫu số cho từng cột.

| # | Hạng mục |
|---|---|
| D1 | `count` — số giá trị không missing |
| D2 | `min`, `max` |
| D3 | `mean` |
| D4 | `median` |
| D5 | `std`, `ddof=1`, nêu rõ |
| D6 | Phân vị `1, 5, 25, 50, 75, 95, 99` |
| D7 | Số giá trị `= 0` và tỷ lệ |
| D8 | Số giá trị `< 0` và tỷ lệ |
| D9 | Skewness, nêu rõ định nghĩa |
| D10 | `k` giá trị phân biệt nhỏ nhất và `k` giá trị phân biệt lớn nhất |
| D11 | Giá trị xuất hiện nhiều nhất và tần số của nó |

`[OWNER-CHỐT] Q7` **Chỉ descriptive extreme-value evidence:** min/max, phân vị, `k` giá trị phân
biệt ở hai đầu. **KHÔNG** ngưỡng IQR, **KHÔNG** gắn cờ theo phân vị 1/99, **KHÔNG** ngưỡng clipping,
**KHÔNG** quy tắc outlier. **Không dùng từ "outlier"** theo anomiy policy mục 4.

`[HỆ QUẢ]` D10 thay cho việc gắn cờ extreme value: nó là **dữ kiện thô**, không phải phán quyết, và
không sinh ra ngưỡng nào để PHASE 2 tái dùng.

`[HỆ QUẢ]` D11 là đầu vào chính để phát hiện **sentinel value** ở nhóm G, không cần giả định trước
giá trị sentinel nào.

### E. Phân phối cột dtype `object`

| # | Hạng mục |
|---|---|
| E1 | Cardinality, không tính `NaN` |
| E2 | Bảng tần số đầy đủ khi cardinality `≤ N`; top `N` khi lớn hơn |
| E3 | Tỷ lệ phần trăm từng hạng mục |
| E4 | Số và tỷ lệ `NaN` |
| E5 | Số hạng mục có tần số 1 — **số lượng**, không liệt kê |
| E6 | Đối chiếu tập hạng mục quan sát được với mô tả trong `docs/tu-dien-du-lieu.md` §7.1; ghi hạng mục nào **không** xuất hiện trong mô tả |

`[OWNER-CHỐT] Q13` **`N = 20`.** Đây là **display parameter**. Nó **KHÔNG** phải rare-category
threshold, **KHÔNG** phải preprocessing parameter.

`[HỆ QUẢ]` E5 ghi **số lượng**, không gán nhãn "rare category" — khái niệm đó cần một ngưỡng, và
ngưỡng thuộc PHASE 2.

`[HỆ QUẢ]` E6 chỉ được ghi là **điểm lệch giữa dữ liệu và tài liệu**, cùng loại với mục 8 của từ
điển. Không kết luận hạng mục đó sai, không gộp, không đổi tên.

### F. Duplicate / key integrity

| # | Hạng mục |
|---|---|
| F1 | Số dòng trùng lặp hoàn toàn trên cả 122 cột |
| F2 | Số dòng trùng lặp khi bỏ `SK_ID_CURR` |
| F3 | Số `SK_ID_CURR` phân biệt |
| F4 | Số `SK_ID_CURR` trùng lặp |
| F5 | Số `SK_ID_CURR` bằng `NaN` |
| F6 | Kết luận tính duy nhất của khóa: đạt / không đạt |
| F7 | Kiểu dữ liệu và miền giá trị của `SK_ID_CURR` |

`[HỆ QUẢ]` F2 đáng đo riêng: hai hồ sơ giống nhau toàn bộ trừ ID là một **quan sát**, không phải
lỗi. Không được xóa.

`[HỆ QUẢ]` F3 bắt buộc, không tuỳ chọn: `plan.md` ghi *"Bảng độ phủ là đầu vào bắt buộc cho
PHASE 2"*, và mọi tỷ lệ độ phủ ở STEP 1.8 lấy `application_train` làm mẫu số.

### G. Anomaly inventory

Mỗi mục có đúng **năm trường**, không có trường thứ sáu mang phán quyết:

| Trường | Nội dung |
|---|---|
| 1. Loại | `observed anomaly` (đo trực tiếp) hoặc `candidate anomaly` (khớp một quy tắc phát hiện) |
| 2. Cột bị ảnh hưởng | Tên cột thô |
| 3. Bằng chứng | Con số cụ thể, tính từ raw |
| 4. Phạm vi | Số bản ghi và tỷ lệ |
| 5. Bàn giao | `handoff for <PHASE/STEP>` |

**Tám quy tắc phát hiện.** Đây là **quy tắc rà soát**, không phải danh sách kết quả:

| # | Quy tắc | Dựa trên |
|---|---|---|
| G1 | Một giá trị đơn lẻ chiếm tỷ lệ bất thường cao trong một cột dtype số, và giá trị đó nằm xa phân vị 99 — dấu hiệu **sentinel / placeholder** | D6, D10, D11 |
| G2 | Giá trị `< 0` trong cột mà mô tả chính thức hàm ý đại lượng không âm | D8 + từ điển |
| G3 | Giá trị `= 0` chiếm tỷ lệ cao trong cột mà 0 khó có nghĩa nghiệp vụ | D7 + từ điển |
| G4 | Hạng mục quan sát được nhưng không có trong mô tả chính thức — quét cả các token dạng `XNA`, `XAP`, `Unknown`, `Other`, chuỗi rỗng, chuỗi chỉ gồm dấu cách | E6 |
| G5 | Ký tự điều khiển hoặc ký tự xuống dòng Unicode trong giá trị hạng mục | Bài học U+0085 ở STEP 1.1 |
| G6 | Cột có đúng **một** giá trị phân biệt trên toàn bộ 307.511 dòng | A5 |
| G7 | Cột có tỷ lệ missing đúng bằng 100 % | C2 |
| G8 | Cặp cột có quan hệ cộng/trừ hiển nhiên mà quan hệ đó bị vi phạm ở một số dòng — **chỉ khi** từ điển nêu rõ quan hệ | Từ điển |

`[HỆ QUẢ]` **Không có giá trị sentinel cụ thể nào được viết vào hợp đồng này.** Các dự án tham chiếu
có ghi nhận một số giá trị bất thường, nhưng đó là **dữ liệu ngoài repository này**, chưa được đo lại
trên đúng file có SHA-256 đã niêm phong. Đưa con số đó vào rồi "xác nhận" sau là chép số, vi phạm mục
6. Quy tắc G1 sẽ tự tìm ra chúng nếu chúng tồn tại.

`[HỆ QUẢ]` G6, G7 ghi nhận cột hằng / cột rỗng như **quan sát**. **Không** đề xuất loại. Việc loại
cột hằng là quyết định của PHASE 2.

---

## 3. Nhóm H — Descriptive target association

**Trạng thái gốc trong hợp đồng:** có điều kiện, chờ Owner.
`[OWNER-CHỐT] Q8` **CÓ thực hiện**, với sáu cấm lệnh bắt buộc ở dưới.

| # | Hạng mục |
|---|---|
| H1 | Bad rate theo từng hạng mục, cho các cột dtype `object`, kèm mẫu số |
| H2 | Bad rate theo bin phân vị, cho các cột dtype số — bin bằng **phân vị của chính cột**, không bằng ngưỡng tự chọn |
| H3 | Mẫu số / cỡ mẫu cho mỗi ô, để không đọc sai ô có 12 bản ghi |
| H4 | So sánh với bad rate nền của toàn bảng |

### Sáu cấm lệnh — phải in ngay trong mục H của báo cáo, không đặt ở phụ lục

`[OWNER-CHỐT]`

| # | Cấm lệnh |
|---|---|
| 1 | **ASSOCIATION != LEAKAGE.** Bad rate cao ở một hạng mục **không** là bằng chứng rò rỉ. Bằng chứng rò rỉ thuộc **STEP 1.7** |
| 2 | Không dùng bảng nào ở mục H để **loại feature**, **xếp hạng feature để chọn**, hay **đề xuất giữ / bỏ** |
| 3 | **Không WOE. Không IV. Không feature Gini. Không mutual information dùng cho selection** |
| 4 | Ranh giới bin ở H2 là **phân vị của dữ liệu**, và **không** được tái sử dụng làm ranh giới binning ở PHASE 2 |
| 5 | Mọi bảng H mang nhãn hiển thị **`DESCRIPTIVE ONLY — NON-PARAMETER`** |
| 6 | Mọi bảng H tính trên **toàn bộ `application_train`**, tức đã bao gồm phần sẽ thành Holdout. Ghi rõ ngay dưới mỗi bảng |

`[HỆ QUẢ]` Cấm lệnh 6 là lý do mục H có rủi ro cao nhất trong toàn bộ STEP 1.2. Nó là chỗ duy nhất
mà một con số của PHASE 1 có hình dạng gần giống một tham số mô hình.

`[OWNER-CHỐT] Q9` **KHÔNG tính WOE, KHÔNG tính IV** ở STEP 1.2. Đây là đại lượng dùng để **fit** thẻ
điểm, không phải thống kê mô tả; thuộc PHASE 3, fit trong fold-train.

---

## 4. In-scope

| Nhóm | Nội dung | Trạng thái |
|---|---|---|
| A | Dataset / schema inventory | Bắt buộc |
| B | Target inventory | Bắt buộc |
| C | Missingness | Bắt buộc |
| D | Phân phối cột dtype số | Bắt buộc |
| E | Phân phối cột dtype `object` | Bắt buộc |
| F | Duplicate / key integrity | Bắt buộc |
| G | Anomaly inventory | Bắt buộc |
| **H** | **Descriptive target association** | **Trong phạm vi theo Q8**, kèm 6 cấm lệnh |

### `CODE_GENDER`

`[OWNER-CHỐT]`

- **được EDA / descriptive** như mọi cột khác;
- phải ghi rõ **fairness-only**;
- **không phải model feature** — DEC-039, `src/config.py` `FAIRNESS_ONLY_COLUMNS`;
- **không được** biến figure `CODE_GENDER` thành bằng chứng rằng biến này sẽ được dùng trong model.

Việc nó bị tách khỏi feature set là quyết định của **PHASE 2**; việc nó dùng cho fairness audit là
**PHASE 11**. STEP 1.2 chỉ mô tả.

### Anomaly policy — năm quy tắc

`[OWNER-CHỐT]`

| # | Quy tắc |
|---|---|
| 1 | Anomaly được **ghi nhận**, không được sửa. `data/raw/` bất biến — DEC-008 |
| 2 | **Không dùng các từ:** `data error` · `invalid` · `should be removed` · `should be fixed` · **`outlier`**. Dùng `observed anomaly` / `candidate anomaly` |
| 3 | Mỗi mục phải có **bằng chứng số** tính từ raw. Không có bằng chứng thì không vào inventory |
| 4 | Mỗi mục phải có dòng **`handoff for <PHASE/STEP>`**. Không mục nào được đóng ở STEP 1.2 |
| 5 | **Không đề xuất cách xử lý**, kể cả ở dạng "có thể cân nhắc" |

---

## 5. Out-of-scope

`[OWNER-CHỐT]` Nguồn: `plan.md` PHASE 2–4, DEC-008, DEC-028, DEC-029, DEC-041, DEC-043,
`nhat-ky-thuc-thi.md` Phần 3, `docs/00-pham-vi-du-an.md` §11–§12.

| # | Không được làm ở STEP 1.2 | Thuộc |
|---|---|---|
| 1 | Sửa, ghi đè, ghi thêm vào `data/raw/` | DEC-008 — **tuyệt đối** |
| 2 | Làm sạch, impute, thay `NaN` | PHASE 2 |
| 3 | Encoding, one-hot, WOE, scaling | PHASE 2–3 |
| 4 | Winsorize, cap, floor, clip, loại outlier | PHASE 2 |
| 5 | Feature engineering, tổng hợp, feature phái sinh | PHASE 2 |
| 6 | Tạo processed feature table, ghi `data/processed/` | PHASE 2 |
| 7 | Tách Development / Holdout, gán fold, niêm phong | PHASE 2 — DEC-041 |
| 8 | **Mở Holdout** | PHASE 4 — DEC-028, đúng một lần |
| 9 | Huấn luyện, tinh chỉnh, Optuna | PHASE 3 |
| 10 | Hiệu chuẩn, chọn model | PHASE 4 |
| 11 | SHAP | PHASE 5 |
| 12 | Sinh tham số tiền xử lý dưới bất kỳ dạng nào | PHASE 2 |
| 13 | **Kết luận rò rỉ** | STEP 1.7 |
| 14 | **Chốt định nghĩa "cột thời gian"** | STEP 1.6 — hiện `UNRESOLVED` |
| 15 | Loại cột khỏi model, đề xuất loại cột | PHASE 2 |
| 16 | Sửa `src/`, `tests/`, `requirements.*`, `plan.md`, `docs/quyet-dinh-da-chot.md`, `docs/00-pham-vi-du-an.md`, `docs/tu-dien-du-lieu.md` | — |
| 17 | Tạo `DEC-049+` | — |
| 18 | Tự điền bất kỳ mục nào trong 8 nhóm `[CHƯA CHỐT]` | DEC-043 |

### Ranh giới phải nói rõ vì dễ vi phạm ngầm

`[HỆ QUẢ]` **Thống kê EDA không tự thành tham số.** `docs/00-pham-vi-du-an.md` §11 nguyên tắc 6 và
DEC-029: tiền xử lý fit **bên trong từng fold-train**. STEP 1.2 tính thống kê trên **toàn bộ**
`application_train` vì Holdout chưa tồn tại. Do đó mọi con số của STEP 1.2 **đã nhìn thấy phần dữ
liệu sẽ trở thành Holdout**. Nếu PHASE 2 lấy một trung vị, một ngưỡng clip hay một danh sách feature
từ báo cáo STEP 1.2, đó là rò rỉ sang Holdout. **Báo cáo phải ghi lệnh cấm này ngay ở đầu tài liệu,
không để ở phụ lục.**

`[HỆ QUẢ]` **Ngữ nghĩa thời gian: `UNRESOLVED`.** Không nguồn nào trong repository định nghĩa "cột
thời gian". STEP 1.2 **không** phát biểu định nghĩa, **không** đưa ra tổng số cột thời gian, và
**không** dùng mẫu tên cột làm định nghĩa. Thuộc STEP 1.6.

### Phase boundary

`[HỆ QUẢ]` **STEP 1.2 sinh ra:** *descriptive evidence / observation*.
**STEP 1.2 không sinh ra:** *preprocessing decision · feature engineering decision · modeling
decision · leakage conclusion · final business rule · feature selection · Holdout · Development
split · fold assignment · WOE/IV · preprocessing parameters*.

Mọi phát hiện cần xử lý được viết thành dòng `handoff for PHASE 2` / `handoff for STEP 1.6` /
`handoff for STEP 1.7`, gom vào một mục riêng ở cuối báo cáo để STEP 1.8 thu lại được.

---

## 6. Source files

| Input | Đường dẫn | Cách dùng | Ghi / sửa |
|---|---|---|---|
| Dữ liệu thô | `data/raw/application_train.csv` | Đọc, tính **toàn bộ** số liệu | **Không bao giờ** |
| Từ điển đã sinh | `docs/tu-dien-du-lieu.md` §7.1 | Gắn mô tả nghiệp vụ cho cột | Không |
| Từ điển gốc | `data/raw/HomeCredit_columns_description.csv` | Nguồn đối chiếu khi §7.1 không đủ; `latin-1` | Không |
| Đặc tả kỳ vọng | `src/loading.py` | **Cổng đối chiếu** — mục 8 | Không |
| Hằng số | `src/config.py`, `src/paths.py` | `TARGET_COLUMN`, `ID_COLUMN`, `POSITIVE_CLASS`, `FAIRNESS_ONLY_COLUMNS`, `DATA_RAW` | Không |
| Xuất xứ | `data/raw/CHECKSUMS.txt` | Kiểm SHA-256 trước và sau | Không |

`[HỆ QUẢ]` Không input nào là artifact của PHASE 2+, vì chúng chưa tồn tại. Không input nào là
Holdout, vì Holdout chưa tồn tại.

### Provenance rules

`[OWNER-CHỐT]`

| # | Ràng buộc |
|---|---|
| 1 | `data/raw/` **bất biến**. Không mở chế độ ghi, không `to_csv` vào `data/raw/`, không chạm `CHECKSUMS.txt` |
| 2 | **SHA-256 kiểm trước và sau** mỗi lần chạy, cả 8 file, qua `verify_raw_data()`. Lệch = **BLOCK** |
| 3 | **Mọi con số trong báo cáo phải tính từ `data/raw/application_train.csv`** trong cùng lần chạy sinh ra báo cáo đó |
| 4 | **Không chép số** từ hợp đồng này, từ hội thoại, từ `docs/00-pham-vi-du-an.md`, từ dự án tham chiếu. Bốn nguồn đó chỉ dùng để **đối chiếu**, không dùng để điền |
| 5 | Báo cáo ghi: SHA-256 của `application_train.csv`, SHA-256 của chính script, phiên bản Python, pandas, numpy, matplotlib, `NGAY_LAP` |
| 6 | Không thay đổi source-of-truth |
| 7 | Không tạo `DEC-049+`. Không giải quyết mục nào trong 8 nhóm `[CHƯA CHỐT]` |
| 8 | Không làm thay đổi policy của PHASE 2, kể cả dạng khuyến nghị |

---

## 7. Expected raw shape

`[QUAN SÁT]` Đo ở STEP 0.4, ghi trong `src/loading.py` `RAW_FILE_SPECS`.

| Mục | Giá trị kỳ vọng |
|---|---|
| Dòng | **307.511** |
| Cột | **122** |
| Khóa | `SK_ID_CURR` |
| Biến mục tiêu | `TARGET` |
| Encoding | UTF-8 |
| Kích thước xấp xỉ | ~166 MB — nạp toàn bộ vào bộ nhớ khả thi, không cần đọc theo khối |

---

## 8. Target expected counts · 9. Target expected positive rate

`[QUAN SÁT]` Nguồn: `src/loading.py` `TARGET_CLASS_COUNTS`, `TARGET_POSITIVE_RATE`;
`docs/00-pham-vi-du-an.md` §4.1.

| Mục | Giá trị kỳ vọng |
|---|---|
| Lớp 0 — không vỡ nợ | **282.686** |
| Lớp 1 — khó khăn trả nợ | **24.825** |
| Tổng | **307.511** |
| **Tỷ lệ lớp dương** | **0,080729** — 8,0729 % |
| `SK_ID_CURR` phân biệt | **307.511**, không trùng lặp |
| `TARGET` | chỉ `{0, 1}`, không `NaN` |

`[HỆ QUẢ]` **Cổng đối chiếu bắt buộc.** Các số đo được phải khớp giá trị trên. **Lệch một đơn vị =
BLOCK.** Không được sửa tài liệu để khớp số mới, không được sửa `src/loading.py`. Phải dừng, báo cáo,
chờ Owner. Lệch ở đây nghĩa là hoặc file raw đã đổi, hoặc số liệu STEP 0.4 sai — cả hai là việc của
Owner, không phải việc của người thực hiện.

---

## 10. Validation rules — bốn lớp

`[OWNER-CHỐT] Q10` **Không thêm unit test vào `tests/`.** Bộ suite giữ **11 test**. Nhưng **vẫn phải
có validation layer riêng cho STEP 1.2**, sống trong chính script sinh báo cáo.

`[HỆ QUẢ]` Không viết script validator thứ hai. Bài học STEP 1.1: validator là bản cài đặt thứ hai
của cùng kiến thức nên nó tự drift — ở STEP 1.1 validator sai **3 lần**, tài liệu đúng cả 3 lần.
Tính độc lập lấy từ một nguồn **đã tồn tại trước**: hằng số trong `src/loading.py` và
`docs/00-pham-vi-du-an.md` §4.1. Cộng một gate khách quan hoàn toàn: **chạy lại và so byte**.

**Khi validator báo lỗi: điều tra validator trước, không sửa tài liệu cho khớp.**

### LAYER 1 — Provenance / raw integrity

| # | Kiểm tra | Đạt |
|---|---|---|
| 1.1 | `verify_raw_data()` **trước** build | 8/8 SHA-256, 0 sự cố |
| 1.2 | `verify_raw_data()` **sau** build | 8/8, digest giống hệt 1.1 |
| 1.3 | `git status --porcelain -- data/` | rỗng |
| 1.4 | Grep script tìm mở chế độ ghi vào `data/raw` | 0 hit |

### LAYER 2 — Source-of-truth reconciliation · lệch = BLOCK

| # | Đo được | Phải khớp |
|---|---|---|
| 2.1 | Số dòng | `RAW_FILE_SPECS[...].rows` = **307.511** |
| 2.2 | Số cột | `.columns` = **122** |
| 2.3 | Có `SK_ID_CURR` | `.key_columns` |
| 2.4 | Có `TARGET` | `.key_columns` |
| 2.5 | Lớp 0 / lớp 1 | `TARGET_CLASS_COUNTS` |
| 2.6 | Tỷ lệ lớp dương | `TARGET_POSITIVE_RATE` |
| 2.7 | `SK_ID_CURR` phân biệt | §4.1 — 307.511, không trùng |

### LAYER 3 — Internal consistency

| # | Kiểm tra |
|---|---|
| 3.1 | Mọi cột: `missing + non-missing = 307.511` |
| 3.2 | `lớp 0 + lớp 1 = 307.511` |
| 3.3 | Mọi bảng tần số: tổng, gồm `NaN`, `= 307.511` |
| 3.4 | Mọi cột dtype số: `min ≤ p1 ≤ p5 ≤ p25 ≤ p50 ≤ p75 ≤ p95 ≤ p99 ≤ max` |
| 3.5 | Mọi cột: `nunique ≤ non-missing` |
| 3.6 | Bảng schema có đúng **122** dòng |
| 3.7 | `p50` khớp `median` tính độc lập |
| 3.8 | `\|dtype số\| + \|dtype object\| + \|dtype khác\| = 122` |
| 3.9 | Mục H: tổng mẫu số mỗi bảng `=` non-missing của cột đó |
| 3.10 | Mục H: bad rate nền tính lại `=` tỷ lệ lớp dương đo được |

### LAYER 4 — Document integrity

| # | Kiểm tra |
|---|---|
| 4.1 | Mọi bảng Markdown đủ ô ở **mọi** dòng — đếm sau khi loại ký tự `\|` đã escape |
| 4.2 | Mọi giá trị dữ liệu chèn vào ô bảng đã escape ký tự `\|` |
| 4.3 | **0** ký tự U+0085 / U+2028 / U+2029 / lớp `Cc` trong báo cáo và evidence |
| 4.4 | Mọi anchor nội bộ trỏ tới heading tồn tại |
| 4.5 | Mọi mục anomaly đủ **5 trường** + dòng `handoff for …` |
| 4.6 | **Determinism:** build 2 lần, **2 process riêng**, `PYTHONHASHSEED=0` và `=1` → báo cáo và evidence **giống từng byte** |
| 4.7 | **Grep script:** 0 hit `datetime.now` · `date.today` · `time.time` · `uuid` · `random` · `getcwd` · `Path.cwd` · `gethostname` · `getpass` · `os.environ` · `getpid` |
| 4.8 | **Grep output:** 0 đường dẫn tuyệt đối, 0 hit tên thư mục gốc của máy |
| 4.9 | Từ bị cấm ở mục 4 quy tắc 2 → **0 hit** trong văn bản do người thực hiện viết |
| 4.10 | Mục H: **mọi** bảng có nhãn `DESCRIPTIVE ONLY — NON-PARAMETER` |
| 4.11 | Mục H: có câu "tính trên toàn bộ `application_train`" |
| 4.12 | **0** kết luận rò rỉ · **0** đề xuất loại cột · **0** đề xuất impute · **0** ngưỡng |
| 4.13 | **0** WOE, **0** IV, **0** feature Gini, **0** mutual information |
| 4.14 | **0** phát biểu định nghĩa "cột thời gian", **0** con số đếm cột thời gian |
| 4.15 | **Báo cáo ↔ evidence:** parse ngược số kiểu Việt trong báo cáo về số máy, so với `evidence.json` — khớp 100 % |
| 4.16 | Số kiểu Việt đúng quy ước: `307.511` · `8,0729 %` |
| 4.17 | `evidence.json` **không** lưu số dạng chuỗi kiểu Việt |
| 4.18 | Đúng **12** figure, mỗi figure được báo cáo tham chiếu |
| 4.19 | Caption `CODE_GENDER` có ghi fairness-only / không phải model feature |
| 4.20 | Báo cáo có nhãn `NON-PARAMETER` ở **đầu tài liệu**, không ở phụ lục |

---

## 11. Expected outputs

`[OWNER-CHỐT] Q1, Q2, Q5, Q14`

| # | Đầu ra | Loại | Commit |
|---|---|---|---|
| 1 | `docs/01-khao-sat-application-train.md` | **rendered report**, đồng thời là build output tái lập được | Có |
| 2 | `scripts/khao_sat_application_train.py` | **reproducible source** | Có |
| 3 | `docs/evidence/01-khao-sat-application-train/evidence.json` | machine-readable evidence | Có |
| 4 | `docs/evidence/01-khao-sat-application-train/figures/*.png` | 12 figure | Có |
| 5 | `README.md` — bảng *Trạng thái* và bảng *Tài liệu* | governance | Có |
| 6 | `plans/260925-roadmap-phase-0-10/nhat-ky-thuc-thi.md` | governance | Có |

### Cấu trúc báo cáo

`[OWNER-CHỐT] Q14` **Một báo cáo duy nhất**, gồm: thân báo cáo · findings · anomaly inventory ·
handoff · phụ lục chi tiết 122 cột.

### Quy ước số

`[OWNER-CHỐT] Q12` Báo cáo Markdown dùng **quy ước số kiểu Việt**: `307.511` · `8,0729 %`.
`evidence.json` dùng **representation chuẩn máy**, không lưu số kiểu Việt dưới dạng chuỗi nếu không
cần thiết.

### Evidence / handoff cho STEP 1.8

| Nội dung bàn giao | Đi tới |
|---|---|
| Miền giá trị thực tế của các cột, để định nghĩa ngữ nghĩa thời gian | **STEP 1.6** |
| Inventory anomaly kèm bằng chứng | **STEP 1.7** và PHASE 2 |
| Bảng missingness đầy đủ | PHASE 2 — làm **đầu vào** cho quyết định, không phải là quyết định |
| Thống kê phân phối | PHASE 2 |
| Số `SK_ID_CURR` phân biệt | **STEP 1.8** — mẫu số của bảng độ phủ khách hàng |

---

## 12. Kiến trúc script

`[OWNER-CHỐT] Q2, Q3`

```
scripts/khao_sat_application_train.py          reproducible source, commit
│
├── NGAY_LAP = "2026-09-27"                    build input, KHÔNG phải đồng hồ
├── FIGURE_COLUMNS = (...)                     enumeration Owner duyệt, KHÔNG suy từ dữ liệu
├── TOP_N_HIEN_THI = 20                        display parameter
│
├── sys.path.insert → from src import config, paths, loading
│                     theo khuôn scripts/verify_raw_data.py; CHỈ ĐỌC src/
│
├── mode build                → report + evidence + figures
├── mode validate             → Layer 1-4 trên output đã có trên đĩa
└── mode verify-determinism   → build vào temp, diff với bản đã commit
```

`[HỆ QUẢ]` Script **import** `src/`, không sửa `src/`. Đúng như `scripts/verify_raw_data.py`.

### Luồng dữ liệu

```
data/raw/application_train.csv   BẤT BIẾN, SHA-256 kiểm trước & sau
        │
        ▼
  tính toàn bộ A–H trong bộ nhớ
        │
        ├──► evidence.json    số máy đọc, sort_keys — NGUỒN CHÂN LÝ DUY NHẤT của mọi con số
        │            │
        │            ├──► report.md   render TỪ evidence, định dạng số kiểu Việt
        │            └──► 12 figure   vẽ TỪ evidence
        │
        └──► Layer 1-4 validation
```

`[HỆ QUẢ]` Báo cáo và figure đều render **từ** `evidence.json`, không tự tính lại. Nên báo cáo và
evidence **không thể lệch nhau**; Layer 4.15 vẫn kiểm bằng cách parse ngược.

### Khoá determinism

```python
matplotlib.use("Agg")
matplotlib.rcParams["font.family"] = "DejaVu Sans"   # bundled, đủ dấu tiếng Việt
matplotlib.rcParams["figure.dpi"] = 100
pd.set_option("compute.use_bottleneck", False)
pd.set_option("compute.use_numexpr", False)
```

Cùng với: `sorted()` mọi collection trước khi ra output · **không bao giờ iterate `set`** vì
`PYTHONHASHSEED` randomize hash của `str` · `value_counts` sort thứ cấp theo tên hạng mục ·
`json.dump(..., sort_keys=True, ensure_ascii=False, indent=2, allow_nan=False)` với `NaN` → `null` và
converter cho numpy scalar · `savefig(..., metadata={"Software": None})` · mọi đường dẫn ghi ra là
**tương đối với `PROJECT_ROOT`**.

### Hai mức bảo đảm — không hứa quá

| Đầu ra | Mức | Điều kiện |
|---|---|---|
| Báo cáo `.md` | **Byte-identical tuyệt đối** | cùng raw + script + phiên bản thư viện; kể cả khác `PYTHONHASHSEED` |
| `evidence.json` | **Byte-identical tuyệt đối** | như trên |
| 12 PNG | **Byte-identical env-scoped** | cùng máy + cùng matplotlib/freetype. Khác freetype → byte có thể khác dù hình giống |

`[QUAN SÁT]` PDF và SVG của matplotlib ghi `CreationDate` nên **không bao giờ** byte-identical. PNG
không có timestamp, chỉ có tag `Software`, tắt được. Đó là lý do chọn PNG.

---

## 13. OWNER EXECUTION CLARIFICATIONS

Bốn mục dưới đây Owner chốt ngày **2026-09-27**. Chúng là **EXECUTION CLARIFICATIONS cho STEP 1.2**,
**không phải governance DEC**, và **không** được chuyển thành `DEC-049+`.

### N1 — Ý nghĩa prefix `01-`

`[OWNER-CHỐT]`

> **`01-` là prefix thể hiện thứ tự tài liệu trong PHASE 1. Nó không phải version, không phải STEP ID
> và không phải thứ tự ưu tiên.**

Vì vậy `docs/01-khao-sat-application-train.md` là **tài liệu thứ tự 01** trong nhóm tài liệu PHASE 1.

**KHÔNG đổi tên `docs/tu-dien-du-lieu.md`.**

`[HỆ QUẢ]` Tài liệu PHASE 1 tiếp theo dùng prefix `02-`, và cứ thế. Prefix không mã hoá số STEP: STEP
1.3 không bắt buộc thành `13-`.

### N3 — Evidence layout

`[OWNER-CHỐT]`

```
docs/
├── 01-khao-sat-application-train.md
└── evidence/
    └── 01-khao-sat-application-train/
        ├── evidence.json
        └── figures/
            ├── 01-target-distribution.png
            ├── 02-missingness-all.png
            ├── ...
            └── 12-bad-rate-numeric-bins.png
```

| Quy tắc |
|---|
| Report ở `docs/` |
| Machine-readable evidence ở `docs/evidence/01-khao-sat-application-train/` |
| Figure ở thư mục `figures/` bên trong đó |
| **Không** dùng `data/` cho evidence hoặc report |
| **Không** dùng `artifacts/` cho deliverable PHASE 1 này |

`[QUAN SÁT]` `.gitignore` chặn `data/**` và `artifacts/**`, nên hai thư mục đó không commit được;
layout trên đặt evidence vào `docs/`, nơi commit được, khớp DEC-018.

### B5 — Fixed figure inventory

`[OWNER-CHỐT]` Owner duyệt **đúng 12 figure** sau. Đây là **FIXED FIGURE INVENTORY**.

| # | Tên file | Nội dung | Cột |
|---|---|---|---|
| 1 | `01-target-distribution.png` | Phân bố `TARGET` | `TARGET` |
| 2 | `02-missingness-all.png` | Tỷ lệ missing, **toàn bộ 122 cột**, sắp xếp | tất cả |
| 3 | `03-missingness-top20.png` | **Top 20** cột missing cao nhất | dẫn xuất |
| 4 | `04-missing-per-row.png` | Phân bố số cột missing trên mỗi dòng | dẫn xuất |
| 5 | `05-money-variables.png` | Ba biến tiền, **3 cột cố định** | `AMT_INCOME_TOTAL`, `AMT_CREDIT`, `AMT_ANNUITY` |
| 6 | `06-days-variables.png` | Hai biến `DAYS_`, **2 cột cố định** | `DAYS_BIRTH`, `DAYS_EMPLOYED` |
| 7 | `07-ext-source.png` | Ba điểm ngoài | `EXT_SOURCE_1`, `EXT_SOURCE_2`, `EXT_SOURCE_3` |
| 8 | `08-apartments-avg-mode-medi.png` | Một đại diện khối nhà ở, ba cách đo | `APARTMENTS_AVG`, `APARTMENTS_MODE`, `APARTMENTS_MEDI` |
| 9 | `09-flag-document.png` | Tỷ lệ bật của **20 cột cố định**, một hình | `FLAG_DOCUMENT_2` … `FLAG_DOCUMENT_21` |
| 10 | `10-categorical-five.png` | **Năm biến hạng mục cố định** | `NAME_CONTRACT_TYPE`, `CODE_GENDER`, `NAME_EDUCATION_TYPE`, `NAME_FAMILY_STATUS`, `NAME_INCOME_TYPE` |
| 11 | `11-bad-rate-categorical.png` | Bad rate theo hạng mục + đường nền | như #10 |
| 12 | `12-bad-rate-numeric-bins.png` | Bad rate theo bin phân vị | như #05, #06, #07 |

`[QUAN SÁT]` 47 trong 122 cột là khối nhà ở — 14 tên gốc × `_AVG`/`_MODE`/`_MEDI` cộng 5 cột `*_MODE`
hạng mục. 20 cột là cờ tài liệu nhị phân. Figure 08 và 09 phủ **55 % số cột bằng 2 hình**, với căn cứ
**cấu trúc**, không phải xếp hạng thống kê. Số cột trong các khối phải được **xác minh lại từ header
thô khi execution**.

#### Cấm lệnh của B5

`[OWNER-CHỐT]` **Không:**

- chọn figure theo **ranking của dữ liệu**;
- thay figure vì figure khác "interesting hơn";
- thêm figure ngoài danh sách;
- bỏ figure trong danh sách.

**Ngoại lệ duy nhất:** nếu một figure không thể tạo vì một biến **thực sự không tồn tại** trong raw
dataset → **STOP và báo cáo, không tự thay thế.**

`[HỆ QUẢ]` Lý do cấm chọn theo ranking: mọi quy tắc kiểu *"chọn N cột đáng chú ý nhất"* là một **bảng
xếp hạng feature ngầm**. Danh sách cố định, Owner duyệt trước, không suy từ dữ liệu, loại bỏ rủi ro
đó. Báo cáo phải ghi: **inclusion là lựa chọn hiển thị, không phải phát biểu về độ quan trọng.**

#### `CODE_GENDER` trong figure 10 và 11

`[OWNER-CHỐT]` Caption phải ghi rõ: **fairness-only · không phải model feature · phục vụ PHASE 11**.
**Không** được biến figure này thành bằng chứng rằng biến sẽ được dùng trong model.

#### Bad-rate figure 11 và 12

`[OWNER-CHỐT]` **Descriptive association only.** Không feature selection. Không WOE. Không IV. Không
leakage conclusion.

### DETERMINISM — `NGAY_LAP`

`[OWNER-CHỐT]`

```python
NGAY_LAP = "2026-09-27"
```

Đây là **build input** đại diện cho *"Ngày lập tài liệu"*.

**Không dùng** `datetime.now()` · `date.today()` · runtime timestamp để tạo nội dung deterministic
của report/evidence.

Nếu cần ghi execution time hoặc machine metadata: **chỉ ghi trong execution log** nếu phù hợp,
**không** đưa runtime timestamp vào deterministic report/evidence.

> **Bất biến:** `raw data` + `source code` + `config` + `NGAY_LAP` → **cùng nội dung deterministic**.

`[HỆ QUẢ]` Mâu thuẫn ban đầu của hợp đồng — vừa đòi byte-identical vừa đòi ghi ngày chạy — được giải
bằng cách tách provenance làm hai loại:

| Loại | Là hàm của | Vào report? |
|---|---|---|
| **Input provenance** | raw bytes · script bytes · environment · `NGAY_LAP` | **Có** |
| **Execution provenance** | đồng hồ · máy · PID · thư mục làm việc · thời lượng | **Không bao giờ** |

Phiên bản thư viện là thuộc tính của **environment**, nên đọc `pandas.__version__` tại runtime là
hợp lệ và vẫn deterministic. Đồng hồ thì không.

`[HỆ QUẢ]` Sửa `NGAY_LAP` thì báo cáo đổi và gate determinism fail cho tới khi build lại. Đó là đúng:
script là source, báo cáo là build output.

---

## 14. Thứ tự thực thi — tám Pha

Phân cấp **PHASE → STEP → PHA**. Mỗi Pha kết thúc bằng báo cáo và **chờ Owner duyệt** — DEC-002.

| Pha | Nội dung | Gate |
|---|---|---|
| **0** | `verify_raw_data()` tiền kiểm · `git status` · xác nhận baseline | 8/8 SHA-256 · working tree đúng như Owner chấp nhận |
| **1** | Khung script: `NGAY_LAP`, khoá determinism, provenance, harness ghi file, **chưa có thống kê** | `verify-determinism` PASS trên file rỗng |
| **2** | **A** schema · **B** target · **F** khoá — cộng **Layer 2** | **7/7 đối chiếu.** Lệch = BLOCK |
| **3** | **C** missingness · **D** dtype số · **E** dtype `object` | Layer 3 PASS |
| **4** | **G** anomaly inventory, 8 quy tắc G1–G8 | Mỗi mục đủ 5 trường + `handoff` |
| **5** | **H** target association | 6 cấm lệnh có mặt · nhãn `DESCRIPTIVE ONLY — NON-PARAMETER` |
| **6** | 12 figure theo FIXED FIGURE INVENTORY | Đúng 12, không thêm không bớt |
| **7** | Render báo cáo · **Layer 4** · `verify-determinism` 2 process · `verify_raw_data()` hậu kiểm | Layer 1–4 PASS · 8/8 SHA-256 |
| **8** | `README.md` + `nhat-ky-thuc-thi.md` · checkpoint commit | **Owner cho phép commit** · stage theo path tường minh · **KHÔNG push** |

### Điều kiện BLOCK

Gặp bất kỳ điều nào sau đây thì **dừng, báo cáo Owner, không tự giải quyết**:

| # | Điều kiện |
|---|---|
| 1 | `verify_raw_data()` không đạt 8/8, trước hoặc sau |
| 2 | Bất kỳ mục nào của Layer 2 lệch |
| 3 | Một biến trong FIXED FIGURE INVENTORY không tồn tại trong raw |
| 4 | `verify-determinism` fail |
| 5 | Phát hiện file thay đổi ngoài thao tác của phiên hiện tại |
| 6 | Validator báo lỗi mà chưa xác định được là lỗi validator hay lỗi tài liệu |

---

## 15. Tiêu chí nghiệm thu

STEP 1.2 chỉ được gọi là xong khi **cả 20** mục đạt:

| # | Tiêu chí |
|---|---|
| 1 | `verify_raw_data()` **8/8** trước và sau, digest giống hệt |
| 2 | `git status -- data/` rỗng |
| 3 | **Layer 2: 7/7** |
| 4 | **Layer 3: 10/10** |
| 5 | **Layer 4: 20/20** |
| 6 | `verify-determinism` PASS: 2 process, 2 `PYTHONHASHSEED`, báo cáo + evidence byte-identical |
| 7 | Grep determinism 4.7 **0 hit** |
| 8 | Nhóm **A–G** đầy đủ; **H** đầy đủ theo Q8 |
| 9 | Mọi con số tính từ `data/raw/application_train.csv` trong chính lần chạy đó |
| 10 | Phân nhóm **chỉ theo dtype quan sát được** — 0 semantic taxonomy |
| 11 | Extreme value: **0** ngưỡng IQR / 1-99 / clipping / outlier rule |
| 12 | **0** WOE, **0** IV |
| 13 | Mọi bảng H có `DESCRIPTIVE ONLY — NON-PARAMETER` + câu "toàn bộ application_train" |
| 14 | Mỗi anomaly đủ **5 trường** + `handoff`; **0** đề xuất xử lý |
| 15 | **0** từ bị cấm |
| 16 | **0** kết luận rò rỉ · **0** phát biểu temporal semantics |
| 17 | DEC = **48**, `DEC-049+` = **0**, `[CHƯA CHỐT]` = **8 nhóm** |
| 18 | Test suite **11 passed**, không thêm test |
| 19 | `src/`, `requirements.*`, `plan.md`, `quyet-dinh-da-chot.md`, `00-pham-vi-du-an.md`, `tu-dien-du-lieu.md`, `.gitignore` **0 thay đổi** |
| 20 | Đúng **12** figure, khớp FIXED FIGURE INVENTORY |

---

## 16. EXECUTION NOT STARTED

`[OWNER-CHỐT]` Tại thời điểm persist tài liệu này:

> ## **STEP 1.2 — EXECUTION NOT STARTED**

| Mục | Trạng thái |
|---|---|
| Hợp đồng | **CONTRACT READY** — Owner đã duyệt Q1–Q14 và N1 / N3 / B5 / `NGAY_LAP` |
| `scripts/khao_sat_application_train.py` | **chưa tồn tại** |
| `docs/01-khao-sat-application-train.md` | **chưa tồn tại** |
| `docs/evidence/` | **chưa tồn tại** |
| Figure | **chưa có figure nào** |
| `evidence.json` | **chưa tồn tại** |
| EDA đã chạy | **chưa** |
| Feature / model artifact | **không có** |

**Execution chỉ bắt đầu khi Owner cho phép tường minh.**
