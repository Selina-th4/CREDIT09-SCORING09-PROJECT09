# Hợp đồng chung — STEP 1.3 → 1.5

**Trạng thái:** **`[OWNER-CHỐT]` — HỢP ĐỒNG CÓ HIỆU LỰC** cho PHASE 1 STEP 1.3–1.5
**Ngày Owner chốt:** 2026-09-27
**Ngày lập:** 2026-09-27
**Baseline:** `HEAD = cd91980` · DEC 48 · `DEC-049+` 0 · `[CHƯA CHỐT]` 8
**Phụ lục:** [1.3](phu-luc-step-1-3-bureau.md) · [1.4](phu-luc-step-1-4-previous.md) · [1.5](phu-luc-step-1-5-pos-card.md)

> **Hợp đồng này đã được Owner chốt và có hiệu lực.** Nó **không** tạo DEC, **không** giải quyết mục
> `[CHƯA CHỐT]` nào, **không** sửa source-of-truth.
>
> **Có hiệu lực KHÔNG có nghĩa là đã thực thi.** STEP 1.3, 1.4, 1.5 đều **chưa execution**.
>
> Hai thứ trong hợp đồng này **vẫn chưa được duyệt** và phải trình Owner riêng trước khi cook từng
> STEP: **danh sách figure cụ thể** (mục 12) và **`NGAY_LAP`** (mục 8).

---

## 1. Tài liệu này là gì

`plan.md` mô tả mức **PHASE**. `nhat-ky-thuc-thi.md` ghi **trạng thái**. STEP 1.2 có hợp đồng
riêng cho **một** STEP. Ba STEP 1.3–1.5 dùng **cùng một khuôn phân tích** nên phần chung được tách
ra đây, phần riêng nằm ở ba phụ lục.

**Ba STEP vẫn là ba STEP.** Không gộp thành một execution. Mỗi STEP có báo cáo riêng, evidence
riêng, figure riêng, validation riêng, mục nhật ký riêng, checkpoint commit riêng.

### Quy ước nhãn

`[OWNER-CHỐT]` Owner đã chốt · `[HỆ QUẢ]` suy trực tiếp từ một `[OWNER-CHỐT]` ·
`[QUAN SÁT]` đã đo · `[ĐỀ XUẤT — CHƯA OWNER DUYỆT]` chưa có hiệu lực · `[CHƯA CHỐT]` còn mở.

---

## 2. STEP 1.2 đã đóng — không mở lại

`[OWNER-CHỐT]` STEP 1.2 hoàn tất ở `014abdc` → `cd91980`.

| Tuyệt đối không | |
|---|---|
| Sửa G1, G4 | |
| Sửa `docs/01-khao-sat-application-train.md` | |
| Sửa `docs/evidence/01-khao-sat-application-train/**` | |
| Sửa `scripts/khao_sat_application_train.py` | **kể cả để refactor** |
| Amend, tạo correction mới cho 1.2 | |

`[HỆ QUẢ]` Vì không động vào STEP 1.2, **không cần** cổng byte-identical regression cho nó.
`scripts/khao_sat_chung.py` là hạ tầng **mới, chỉ cho 1.3–1.5**, không phải kết quả refactor 1.2.

---

## 3. Trục chuẩn hoá: ba kiểu hạt dữ liệu

`[OWNER-CHỐT]`

| Kiểu hạt | Một dòng là gì | Bảng |
|---|---|---|
| **ENTITY** | 1 khoản vay / 1 hồ sơ | `bureau` · `previous_application` |
| **PANEL THÁNG** | 1 tháng của 1 thực thể | `bureau_balance` · `POS_CASH_balance` · `credit_card_balance` |
| **EVENT** | 1 lần trả góp | `installments_payments` |

Thành phần từng STEP:

```
STEP 1.3   bureau = ENTITY               bureau_balance = PANEL
STEP 1.4   previous_application = ENTITY installments_payments = EVENT
STEP 1.5   POS_CASH_balance = PANEL      credit_card_balance = PANEL
```

`[HỆ QUẢ]` Module phân tích định nghĩa theo **kiểu hạt**, không theo STEP. Mỗi STEP lắp ghép các
module tương ứng với hai bảng của nó.

---

## 4. Ranh giới EDA và aggregation — nguyên tắc cốt lõi

`[OWNER-CHỐT]`

> **Thống kê EDA, cardinality và đếm dòng ở hạt hiện tại thì được phép.
> Tạo aggregation feature từ hạt thấp lên hạt cao thì bị cấm.**

### Được phép

| # | Ví dụ |
|---|---|
| 1 | `count` dòng trên mỗi `SK_ID_BUREAU` |
| 2 | Số tháng quan sát được của một thực thể |
| 3 | `count` bản ghi trên mỗi `SK_ID_PREV` |
| 4 | Tần số khóa trùng lặp |
| 5 | `min` / `max` / `median` / phân vị **mô tả trực tiếp một cột** ở hạt hiện tại |

### Bị cấm

| # | Ví dụ |
|---|---|
| 1 | `AVG(AMT_CREDIT_SUM)` ở cấp khách hàng |
| 2 | `SUM(AMT_PAYMENT)` |
| 3 | `MAX(SK_DPD)` dùng như feature |
| 4 | Bất kỳ feature phái sinh nào để chuyển sang PHASE 2 |
| 5 | Bảng feature đã xử lý |
| 6 | **`DAYS_ENTRY_PAYMENT − DAYS_INSTALMENT`** — feature độ trễ thanh toán |
| 7 | **`AMT_PAYMENT − AMT_INSTALMENT`** — feature chênh lệch số tiền |
| 8 | **`MAX(SK_DPD)`** dùng như feature |

`[HỆ QUẢ]` Phép thử một câu: **con số đó mô tả cấu trúc dữ liệu, hay mô tả một khách hàng?**
Cấu trúc thì được; khách hàng thì là feature.

### 4.1. Ranh giới phép join

`[OWNER-CHỐT]`

> **Một phép join trong PHASE 1 chỉ được phép khi mục đích là kiểm tra cấu trúc, quan hệ khóa hoặc
> coverage; không được mang measure từ grain này sang grain khác để tạo biến mới.**

Mọi phép join phải ghi đủ **sáu trường** trong báo cáo và evidence:

| Trường | Nội dung |
|---|---|
| `source_grain` | hạt của bảng nguồn |
| `target_grain` | hạt của bảng đích |
| `join_key` | khóa dùng để nối |
| `purpose` | mục đích — chỉ được là `structural` / `key_relationship` / `coverage` |
| `expected_cardinality` | bội số kỳ vọng, ví dụ `1:N` hoặc `N:1` |
| `output_purpose` | đầu ra dùng để làm gì — chỉ được là đếm hoặc kiểm tra tính toàn vẹn |

`[HỆ QUẢ]` Nếu một phép join chỉ để **structural coverage** thì **không được sinh feature** từ nó.
Không mang cột đo lường nào qua phép nối. Phép join nào không khai báo đủ sáu trường là **không được
phép thực hiện**.

---

## 5. Bảy nhóm phân tích

| Nhóm | Nội dung | ENTITY | PANEL | EVENT |
|---|---|:-:|:-:|:-:|
| **A** | Schema — dòng, cột, dtype, nunique, nullability | ✓ | ✓ | ✓ |
| **C** | Missingness — count, tỷ lệ, xếp hạng, nhóm cùng missing | ✓ | ✓ | ✓ |
| **D** | Phân phối cột dtype số | ✓ | ✓ | ✓ |
| **E** | Phân phối cột dtype `object` | ✓ | ✓ | ✓ |
| **F** | Trùng lặp trên tập khóa khai báo | ✓ | ✓ | ✓ |
| **G** | Anomaly inventory — sàng lọc G1–G8 | ✓ | ✓ | ✓ |
| **K** | **Quan hệ khóa và độ phủ** | ✓ | ✓ | ✓ |

### Nhóm B và H **không** áp dụng

`[OWNER-CHỐT]` Không bảng phụ nào chứa `TARGET`.

| Lý do bỏ nhóm H |
|---|
| Join `application_train` để lấy `TARGET` sẽ kéo phạm vi về **dựng feature table** — thuộc PHASE 2 |
| Bad rate ở **hạt dòng của panel** bị đánh trọng số theo mức hoạt động, không theo khách hàng — **đo sai thứ** |
| Độ phủ và quan hệ khách hàng đã có chỗ riêng: **STEP 1.8** |

**Không đưa target association vào STEP 1.3–1.5.**

### Nhóm K — Key Relationship & Coverage

| # | Hạng mục |
|---|---|
| K1 | Khai báo **hạt dòng** và **hạt khóa**, kèm bằng chứng đo được |
| K2 | Sự hiện diện của khóa · khả năng `NaN` của khóa |
| K3 | Tính duy nhất và cardinality của từng tập khóa ứng viên |
| K4 | Mẫu khóa trùng lặp |
| K5 | Bằng chứng quan hệ **một-nhiều**: phân bố số dòng con trên mỗi khóa cha |
| K6 | **Khóa mồ côi** — khóa con không có ở bảng cha |
| K7 | **Cha không con** — khóa cha không xuất hiện ở bảng con |
| K8 | **Độ phủ** so với 307.511 khách hàng của `application_train` |
| K9 | **Chồng lấn khóa giữa bảng**, khi có ý nghĩa |

`[OWNER-CHỐT]` Nếu cần độ phủ cấp khách hàng: **chỉ** thực hiện lookup đúng mục đích **structural
coverage**, và phải giữ hạt rõ ràng. Không mang cột đo lường nào qua phép nối đó.

---

## 6. Ranh giới PHASE 1 — cấm tường minh

`[OWNER-CHỐT]`

sửa dữ liệu thô · làm sạch · impute · encoding · scaling · WOE/IV · feature engineering · bảng
feature đã xử lý · huấn luyện · tinh chỉnh · hiệu chuẩn · chọn model · tách Holdout · SHAP ·
scorecard · hạn mức · What-if · API · frontend · **kết luận rò rỉ** · **chốt xử lý ngữ nghĩa thời
gian** · quyết định nghiệp vụ · tạo DEC · điền `[CHƯA CHỐT]`.

EDA chỉ tạo ra: **quan sát · bằng chứng · vấn đề ứng viên · bàn giao.**
Không tạo ra: **xử lý cuối cùng · tham số model · chọn feature · quyết định nghiệp vụ.**

`[HỆ QUẢ]` **Thống kê EDA không tự thành tham số.** Mọi thống kê ở STEP 1.3–1.5 tính trên **toàn
bộ** bảng vì Holdout chưa tồn tại. Nếu PHASE 2 lấy một con số từ đây làm tham số tiền xử lý, đó là
rò rỉ sang Holdout — DEC-028, DEC-029, `00-pham-vi-du-an.md` §11 nguyên tắc 6. Cảnh báo này phải in
ở **đầu** mỗi báo cáo, không đặt ở phụ lục.

---

## 7. Provenance

| # | Ràng buộc |
|---|---|
| 1 | `data/raw/` **bất biến**. Chỉ mở chế độ đọc |
| 2 | `verify_raw_data()` **trước và sau** mỗi lần chạy, cả 8 file. Lệch = **BLOCK** |
| 3 | Mọi con số trong báo cáo tính từ `data/raw/` trong **cùng lần chạy** sinh ra báo cáo đó |
| 4 | **Không chép số** từ hợp đồng này, từ hội thoại, từ báo cáo STEP khác, từ dự án tham chiếu |
| 5 | Báo cáo ghi: SHA-256 từng file thô đã dùng, SHA-256 script, phiên bản Python/pandas/numpy/matplotlib, `NGAY_LAP` |
| 6 | Mọi đường dẫn ghi ra là **tương đối với `PROJECT_ROOT`** |
| 7 | Nguồn ngữ nghĩa duy nhất: `docs/tu-dien-du-lieu.md`. Không suy diễn ngoài từ điển |

---

## 8. Determinism

`[OWNER-CHỐT]` **`NGAY_LAP` là EXPLICIT BUILD INPUT.**

| | |
|---|---|
| Mỗi STEP có `NGAY_LAP` **riêng** | hằng số trong script của STEP đó |
| **Không dùng** | `datetime.now()` · `date.today()` · đồng hồ runtime |
| Giá trị | Owner/hợp đồng xác định khi STEP thực sự thực thi, rồi **giữ cố định** cho mọi rebuild của STEP đó |
| STEP 1.3 | **`2026-09-27`** — `[OWNER-CHỐT]` ngày 2026-09-27 |
| STEP 1.4 · 1.5 | **`[CHƯA CHỐT]`** — **không tự điền** |

### Bất biến

> `dữ liệu thô` + `mã nguồn` + `môi trường` + `NGAY_LAP` → **cùng một nội dung**

### Khoá determinism bắt buộc

`matplotlib.use("Agg")` · font `DejaVu Sans` · `figure.dpi` cố định ·
`savefig(metadata={"Software": None})` · `compute.use_bottleneck=False` ·
`compute.use_numexpr=False` · `sorted()` mọi collection trước khi ra output · **không bao giờ
iterate `set`** vì `PYTHONHASHSEED` randomize hash của `str` · `value_counts` sort thứ cấp theo tên ·
`json.dump(sort_keys=True, ensure_ascii=False, indent=2, allow_nan=False)` với `NaN`→`null` và
converter numpy · dtype khai báo tường minh khi đọc.

### Mức bảo đảm

| Đầu ra | Mức |
|---|---|
| Báo cáo `.md` · `evidence.json` | **byte-identical tuyệt đối**, kể cả khác `PYTHONHASHSEED` |
| PNG | **byte-identical env-scoped** — cùng máy, cùng matplotlib/freetype |

---

## 9. Khung validation — bốn layer

| Layer | Chung cho ba STEP | Riêng từng bảng |
|---|---|---|
| **1** Provenance | `verify_raw_data()` 8/8 trước và sau · `git status -- data/` rỗng · grep script không mở ghi vào `data/raw` | — |
| **2** Đối chiếu nguồn | cơ chế **BLOCK** khi lệch | số dòng, số cột, tập khóa của bảng đó từ `RAW_FILE_SPECS` |
| **3** Nội tại | `missing + non-missing = n` · thứ tự phân vị · `nunique ≤ non-missing` · tổng tần số = n · schema đủ số cột | kiểm tra nhóm **K**: mồ côi + khớp ≤ tổng · độ phủ ≤ 307.511 |
| **4** Tài liệu | bảng Markdown không lệch ô · escape `\|` · 0 ký tự `Cc`/`Cf` · anchor không treo · anomaly đủ 5 trường + `handoff` · grep script không đọc đồng hồ (**AST**, không quét chuỗi) · output không có đường dẫn tuyệt đối · 0 từ bị cấm · 0 kết luận rò rỉ · 0 định nghĩa cột thời gian · 0 WOE/IV · số kiểu Việt · report ↔ evidence khớp · determinism 3 build | số figure đúng danh sách cố định của STEP đó |

### Hai bài học bắt buộc mang theo từ STEP 1.1 và 1.2

| # | |
|---|---|
| 1 | **Khi validator báo lỗi: điều tra validator trước, không sửa tài liệu cho khớp.** Ở STEP 1.1 validator sai 3 lần, tài liệu đúng cả 3 lần; ở STEP 1.2 thêm 2 lần nữa |
| 2 | **Không quét chuỗi thô để kiểm mã nguồn.** Quét chuỗi khớp cả docstring, comment và chính pattern của checker. Dùng **AST** |

### Từ bị cấm trong văn bản do người thực hiện viết

`data error` · `invalid` · `should be removed` · `should be fixed` · `outlier`.
Dùng: `observed anomaly` · `candidate anomaly` · `candidate sentinel` · `screening finding` ·
`observed evidence` · `unresolved / downstream`.

---

## 10. Quy ước evidence

| | |
|---|---|
| Định dạng | JSON, một file mỗi STEP |
| Vai trò | **nguồn chân lý duy nhất của mọi con số.** Báo cáo và figure đều render **từ** evidence, không tự tính lại |
| Khoá | `sort_keys=True` |
| `NaN` | → `null`, `allow_nan=False` |
| Số | **representation chuẩn máy**, không lưu số kiểu Việt dưới dạng chuỗi |
| Khối bắt buộc | `provenance` · `A` · `C` · `D` · `E` · `F` · `G` · `K` · `figures` |
| `provenance` chứa | `NGAY_LAP` · file thô + SHA-256 từng file · script + SHA-256 · từ điển · phiên bản Python/pandas/numpy/matplotlib · kết quả raw integrity · nhãn `DESCRIPTIVE ONLY - NON-PARAMETER` |

**Không** ghi vào evidence: thời điểm chạy · thời lượng · tên máy · PID · thư mục làm việc · đường
dẫn tuyệt đối.

---

## 11. Quy ước báo cáo

| | |
|---|---|
| Số trong Markdown | **kiểu Việt** — `307.511` · `8,0729 %` |
| Vị trí | `docs/0N-<ten>.md`, `N` theo **thứ tự tài liệu PHASE 1** |
| Cấu trúc | cảnh báo `NON-PARAMETER` ở **đầu** · xuất xứ · A · C · D · E · F · K · G · findings · handoff · phụ lục chi tiết từng cột |
| Bắt buộc khai báo | `std` dùng `ddof=1` · phân vị nội suy tuyến tính · định nghĩa skewness · mọi thống kê bỏ qua `NaN` kèm mẫu số |
| Escape | mọi giá trị dữ liệu chèn vào ô bảng phải escape `\|`; ký tự xuống dòng Unicode chuẩn hoá **chỉ ở tầng hiển thị** |
| Mục `handoff` | gom riêng ở cuối, để STEP 1.8 thu lại được mà không phải quét toàn tài liệu |

---

## 12. Quy ước figure

`[OWNER-CHỐT]` **nguyên tắc**. **`[CHƯA CHỐT]` nội dung danh sách.**

> **Owner đã duyệt bảy nguyên tắc dưới đây, NHƯNG CHƯA DUYỆT nội dung danh sách figure của bất kỳ
> STEP nào.** Tổng số figure đề xuất trong ba phụ lục **không** đồng nghĩa với đã được duyệt.
>
> Trước khi cook mỗi STEP: trình **danh sách figure cụ thể của STEP đó** ra Owner review, kèm đủ
> `purpose` · `denominator` · `grain` · `source` · `scope justification` cho từng figure. Duyệt rồi
> thì **không tự thêm, không tự bớt** trong lúc cook.

| # | Nguyên tắc |
|---|---|
| 1 | **Fixed enumeration** — danh sách cố định, hard-code trong script |
| 2 | **Deterministic** |
| 3 | **Không** chọn figure động theo "interestingness" |
| 4 | **Không** để dữ liệu tự quyết định figure schema |
| 5 | Mỗi figure phải khai báo: **mục đích · mẫu số · hạt · nguồn dữ liệu · lý do nằm trong phạm vi** |
| 6 | Inclusion **không** phải phát biểu về độ quan trọng |
| 7 | Nếu một figure không tạo được vì biến **thực sự không tồn tại** trong raw → **STOP và báo cáo**, không tự thay thế |

Danh sách đề xuất nằm ở ba phụ lục, chờ Owner duyệt riêng như đã làm với **B5** của STEP 1.2.

---

## 13. Nhật ký thực thi

Khi mỗi STEP đóng, cập nhật:

| File | Nội dung |
|---|---|
| `plans/.../nhat-ky-thuc-thi.md` | dòng trạng thái STEP → `COMPLETE`; thêm mục `STEP 1.X — COMPLETE` ghi đầu ra, số liệu chính, commit, ranh giới, kiểm chứng |
| `README.md` | thêm dòng bảng *Trạng thái* và bảng *Tài liệu* |

**Không** viết lịch sử giả. **Không** sửa hợp đồng bằng cách ẩn trong README hoặc nhật ký.
**Không** thay đổi DEC.

---

## 14. Hạ tầng tái sử dụng

`[OWNER-CHỐT]` Được tạo hạ tầng mới cho 1.3–1.5. **Không** refactor STEP 1.2. **Không** God script.

```
scripts/khao_sat_chung.py     MỚI — hạ tầng dùng chung cho 1.3-1.5
scripts/khao_sat_bureau.py    MỚI — STEP 1.3, analyzer riêng
scripts/khao_sat_previous.py  MỚI — STEP 1.4, analyzer riêng
scripts/khao_sat_pos_card.py  MỚI — STEP 1.5, analyzer riêng
```

`src/` là lõi sản phẩm; EDA **không** phải sản phẩm, nên module chung nằm ở `scripts/`. Giữ DEC-014.

### Ưu tiên nội dung module chung

| Ưu tiên | Nội dung |
|---|---|
| 1 | **shared raw scanning** — đọc có dtype tường minh, tuỳ chọn theo khối |
| 2 | **deterministic metadata** — provenance, khoá determinism, `NGAY_LAP` |
| 3 | **evidence serialization** — JSON writer, converter numpy, `NaN`→`null` |
| 4 | **markdown rendering** — định dạng số kiểu Việt, escape, khung bảng |
| 5 | **validation helpers** — bốn layer, tham số hoá theo bảng |
| 6 | **figure helpers** — lưu PNG deterministic, histogram, bar, coverage |

### Logic riêng bảng nằm ở analyzer riêng bảng

đặc tả bảng (tên, hạt, khóa, đồ thị khóa ngoại, mục từ điển) · Layer 2 của bảng đó · danh sách
figure cố định · nội dung diễn giải của báo cáo.

### Mẫu tái sử dụng từ STEP 1.2 — mô tả, không sửa code 1.2

`[ĐỀ XUẤT — CHƯA OWNER DUYỆT]` Bảy mẫu đã chứng minh hiệu quả ở STEP 1.2, **viết lại** trong module
chung, **không** import từ `khao_sat_application_train.py` và **không** sửa file đó:

| # | Mẫu |
|---|---|
| 1 | Evidence là nguồn chân lý duy nhất; báo cáo và figure render **từ** evidence |
| 2 | Layer 2 cưỡng chế **bên trong** build — lệch thì `raise SystemExit("BLOCK")`, không sinh file nào |
| 3 | `NGAY_LAP` là hằng số, không đọc đồng hồ |
| 4 | Escape `\|` và chuẩn hoá ký tự điều khiển **chỉ ở tầng hiển thị** |
| 5 | Determinism kiểm bằng 3 build, 2 `PYTHONHASHSEED`, so `shasum` |
| 6 | Grep mã nguồn bằng **AST**, không quét chuỗi |
| 7 | Anomaly 5 trường + `handoff`, thuật ngữ `candidate` |

---

## 15. Hiệu năng

`[QUAN SÁT]` STEP 1.2 xử lý 158 MB trong 18 giây.

| STEP | Dữ liệu | 1 build | 3 build |
|---|---:|---:|---:|
| 1.3 | 520 MB | ~60–90 s | ~5 phút |
| 1.4 | **1.076 MB** | ~2–4 phút | ~10 phút |
| 1.5 | 779 MB | ~2–3 phút | ~8 phút |

### Nguyên tắc

| # | `[OWNER-CHỐT]` |
|---|---|
| 1 | **Không lấy mẫu** thay cho chỉ số bắt buộc toàn dữ liệu |
| 2 | **Không** nạp toàn bộ vào RAM một cách vô trách nhiệm nếu có giải pháp chunked scan hợp lý |
| 3 | Nếu lấy mẫu **chỉ để vẽ hình**: ghi rõ mẫu, ghi rõ mẫu số, **không** dùng mẫu để kết luận chỉ số toàn dữ liệu |
| 4 | Không hy sinh khả năng tái lập để chạy nhanh |
| 5 | dtype khai báo tường minh — vừa giảm bộ nhớ, vừa làm dtype deterministic |

### Chiến lược bộ nhớ đề xuất

| Bảng | Cách đọc |
|---|---|
| `bureau` 162 MB · 17 cột | nạp đủ |
| `bureau_balance` 358 MB · **3 cột** | nạp đủ; dtype `int32` cho khóa và `MONTHS_BALANCE`, `category` cho `STATUS` |
| `previous_application` 386 MB · 37 cột | nạp đủ, dtype tường minh |
| `installments_payments` **690 MB** · 8 cột | **chunked scan** — tích luỹ count, sum, min/max, value_counts theo khối; phân vị cần toàn dữ liệu nên đọc riêng cột số bằng `usecols` |
| `POS_CASH_balance` 374 MB · 8 cột | nạp đủ, dtype tường minh |
| `credit_card_balance` 405 MB · 23 cột | nạp đủ, dtype tường minh |

`[ĐỀ XUẤT]` Chỉ `installments_payments` cần chunked scan. Năm bảng còn lại đo trước, chuyển sang
chunk **khi đo được là cần** — không tối ưu trước.

---

## 16. Đồ thị phụ thuộc

```
1.3 ─┐
     ├──> 1.6 ──> 1.7 ──> 1.8
1.4 ─┤
1.5 ─┘
```

`1.3`, `1.4`, `1.5` **độc lập về dữ liệu**. Cả ba xong trước `1.6`.

### Thứ tự thực hiện — Owner chốt

`[OWNER-CHỐT]`

> **`1.3` → `1.4` → `1.5`.** Không cook `1.4` hoặc `1.5` trước `1.3`. **Không cook song song.**

Lý do: STEP 1.3 có cấu trúc khó nhất — `bureau_balance` không có `SK_ID_CURR`, quan hệ hai tầng — nên
nó là bài kiểm tra tốt nhất cho kiến trúc grain / relationship / coverage trước khi áp cho hai STEP
còn lại.

`[HỆ QUẢ]` Độc lập về **dữ liệu** không có nghĩa là độc lập về **thứ tự thực thi**. Hợp đồng ràng
buộc thứ tự.

---

## 17. Definition of Done — khuôn chung cho mỗi STEP

Một STEP chỉ được gọi là xong khi **cả 18** mục đạt:

| # | |
|---|---|
| 1 | `verify_raw_data()` **8/8** trước và sau, digest giống hệt |
| 2 | `git status -- data/` rỗng |
| 3 | **Layer 2** đối chiếu `RAW_FILE_SPECS` của **cả hai bảng** của STEP |
| 4 | **Layer 3** toàn bộ, gồm kiểm tra nhóm K |
| 5 | **Layer 4** toàn bộ |
| 6 | Determinism: 3 build, 2 `PYTHONHASHSEED`, báo cáo + evidence byte-identical |
| 7 | Grep AST: script không đọc đồng hồ, tên máy, thư mục làm việc |
| 8 | Bảy nhóm **A, C, D, E, F, G, K** đầy đủ; **không** có B, **không** có H |
| 9 | Mọi con số tính từ raw trong chính lần chạy đó |
| 10 | Phân nhóm cột **chỉ theo dtype quan sát được** |
| 11 | **0** ngưỡng IQR / clipping / quy tắc loại bỏ |
| 12 | **0** WOE, **0** IV, **0** feature Gini, **0** mutual information |
| 13 | Mỗi anomaly đủ **5 trường** + `handoff`; **0** đề xuất xử lý |
| 14 | **0** từ bị cấm |
| 15 | **0** kết luận rò rỉ · **0** phát biểu ngữ nghĩa thời gian |
| 16 | **0** aggregation feature; **0** bảng feature đã xử lý |
| 17 | Test suite **11 passed**, không thêm test |
| 18 | `DEC = 48` · `DEC-049+ = 0` · `[CHƯA CHỐT] = 8` · source-of-truth 0 thay đổi |

Sau đó: **chờ Owner cho phép commit**, stage theo path tường minh, **không push**.
