# Phụ lục STEP 1.5 — `POS_CASH_balance` + `credit_card_balance`

**Trạng thái:** **`[OWNER-CHỐT]` — PHỤ LỤC CÓ HIỆU LỰC**, trừ danh sách figure
**Hợp đồng chung:** [`hop-dong-chung-step-1-3-1-5.md`](hop-dong-chung-step-1-3-1-5.md)
**`NGAY_LAP`:** **`[CHƯA CHỐT]`** — Owner xác định khi STEP thực thi. Không tự điền.
**Danh sách figure:** **`[CHƯA CHỐT]`** — Owner chưa duyệt nội dung, xem mục figure.
**Thứ tự thực hiện:** `1.3` → `1.4` → `1.5`, không song song. STEP 1.5 **chưa execution**.

---

## 1. Hai bảng, **cùng một kiểu hạt**

`[QUAN SÁT]` Nguồn: `src/loading.py` · `docs/tu-dien-du-lieu.md` §7.6, §7.7.

| Bảng | Dòng | Cột | Kích thước | Kiểu hạt |
|---|---:|---:|---:|---|
| `POS_CASH_balance.csv` | 10.001.358 | 8 | 374 MB | **PANEL THÁNG** |
| `credit_card_balance.csv` | 3.840.312 | 23 | 405 MB | **PANEL THÁNG** |

`[SUY LUẬN]` **STEP đồng nhất nhất trong ba STEP.** Hai bảng cùng kiểu hạt, cùng tập khóa, cùng có
`MONTHS_BALANCE`, `NAME_CONTRACT_STATUS`, `SK_DPD`, `SK_DPD_DEF`. Cho phép dùng **chung một khuôn
phân tích panel** — đây là lợi thế lớn nhất của STEP này.

### Hạt dòng — phải **đo**

| Bảng | Hạt dòng đề xuất | Hạt khóa đề xuất |
|---|---|---|
| `POS_CASH_balance` | 1 dòng = 1 tháng của 1 khoản vay POS/tiền mặt | `SK_ID_PREV` + `MONTHS_BALANCE` |
| `credit_card_balance` | 1 dòng = 1 tháng của 1 thẻ tín dụng | `SK_ID_PREV` + `MONTHS_BALANCE` |

Cả hai là **giả thuyết cần kiểm chứng**.

---

## 2. Đồ thị khóa ngoại

```
POS_CASH_balance                                        application_train
  SK_ID_PREV                    previous_application
  SK_ID_CURR   ──────────────►                  ──────►   SK_ID_CURR
                                  SK_ID_PREV
credit_card_balance               SK_ID_CURR
  SK_ID_PREV
  SK_ID_CURR   ──────────────►
```

`[QUAN SÁT]` Cả hai bảng mang sẵn **`SK_ID_CURR`** → độ phủ khách hàng **trực tiếp**, như STEP 1.4,
khác STEP 1.3.

`[HỆ QUẢ]` `previous_application` **không** thuộc phạm vi STEP 1.5 — nó là bảng của STEP 1.4. Nên
STEP 1.5 **không** kiểm mồ côi `SK_ID_PREV` so với `previous_application`; việc đó nằm ở **STEP 1.8**
khi tổng hợp quan hệ khóa toàn bộ. STEP 1.5 chỉ kiểm quan hệ **giữa hai bảng của chính nó** và với
`application_train`.

---

## 3. Cột của hai bảng

`[QUAN SÁT]`

### `POS_CASH_balance` — 8 cột

`SK_ID_PREV` · `SK_ID_CURR` · `MONTHS_BALANCE` · `CNT_INSTALMENT` · `CNT_INSTALMENT_FUTURE` ·
`NAME_CONTRACT_STATUS` · `SK_DPD` · `SK_DPD_DEF`

### `credit_card_balance` — 23 cột

Khóa và thời gian: `SK_ID_PREV`, `SK_ID_CURR`, `MONTHS_BALANCE`
Số dư và hạn mức: `AMT_BALANCE`, `AMT_CREDIT_LIMIT_ACTUAL`
Rút tiền — giá trị: `AMT_DRAWINGS_ATM_CURRENT`, `AMT_DRAWINGS_CURRENT`, `AMT_DRAWINGS_OTHER_CURRENT`, `AMT_DRAWINGS_POS_CURRENT`
Rút tiền — số lần: `CNT_DRAWINGS_ATM_CURRENT`, `CNT_DRAWINGS_CURRENT`, `CNT_DRAWINGS_OTHER_CURRENT`, `CNT_DRAWINGS_POS_CURRENT`
Thanh toán: `AMT_INST_MIN_REGULARITY`, `AMT_PAYMENT_CURRENT`, `AMT_PAYMENT_TOTAL_CURRENT`
Phải thu: `AMT_RECEIVABLE_PRINCIPAL`, `AMT_RECIVABLE`, `AMT_TOTAL_RECEIVABLE`
Khác: `CNT_INSTALMENT_MATURE_CUM`, `NAME_CONTRACT_STATUS`, `SK_DPD`, `SK_DPD_DEF`

`[QUAN SÁT]` `AMT_RECIVABLE` là **cách viết trong dữ liệu gốc** — thiếu chữ `E`. Không sửa, không
đổi tên. Ghi nhận như đặc điểm của nguồn.

### Bốn cột chung giữa hai bảng

`MONTHS_BALANCE` · `NAME_CONTRACT_STATUS` · `SK_DPD` · `SK_DPD_DEF`

`[HỆ QUẢ]` Bốn cột này cho phép **so sánh song song** giữa hai bảng. So sánh phân phối là mô tả, được
phép. **Không** được gộp hai bảng thành một, **không** được nối chúng lại với nhau.

---

## 4. Nhóm K cho STEP 1.5

| # | Đo gì | Phạm vi |
|---|---|---|
| K1a | Hạt dòng `POS_CASH_balance`: `SK_ID_PREV` + `MONTHS_BALANCE` duy nhất không | POS |
| K1b | Hạt dòng `credit_card_balance`: tương tự | CARD |
| K2 | `NaN` ở `SK_ID_PREV`, `SK_ID_CURR`, `MONTHS_BALANCE` | cả hai |
| K3 | Cardinality `SK_ID_PREV`, `SK_ID_CURR` phân biệt | cả hai |
| K4 | Mẫu trùng lặp trên tập khóa khai báo | cả hai |
| **K5a** | Phân bố **số tháng trên mỗi `SK_ID_PREV`** | POS |
| **K5b** | Phân bố **số tháng trên mỗi `SK_ID_PREV`** | CARD |
| **K6** | `SK_ID_CURR` có ở mỗi bảng nhưng **không** có ở `application_train` — mồ côi | quan hệ |
| **K8a** | Độ phủ trực tiếp POS / 307.511 | quan hệ |
| **K8b** | Độ phủ trực tiếp CARD / 307.511 | quan hệ |
| **K9a** | **Chồng lấn `SK_ID_PREV`** giữa hai bảng: chỉ POS · chỉ CARD · cả hai | quan hệ |
| **K9b** | **Chồng lấn `SK_ID_CURR`** giữa hai bảng: chỉ POS · chỉ CARD · cả hai | quan hệ |
| K9c | Nhất quán tham chiếu: cùng `SK_ID_PREV` thì `SK_ID_CURR` ở hai bảng có trùng không | quan hệ |

`[OWNER-CHỐT]` **Không giả định hai bảng có cùng độ phủ. Phải đo.** K9a và K9b trả lời trực tiếp câu
hỏi này.

`[HỆ QUẢ]` K9a–K9c là nhóm kiểm tra **đặc trưng của STEP 1.5** — hai bảng cùng kiểu hạt, cùng khóa,
nên câu hỏi *"chúng chồng lấn thế nào"* chỉ có ý nghĩa ở đây. STEP 1.3 không có câu hỏi này vì hai
bảng của nó ở hai tầng khác nhau.

---

## 5. Ngữ nghĩa hạng mục và mã trạng thái — chỉ mô tả

| Cột | Bảng | Việc được làm |
|---|---|---|
| `NAME_CONTRACT_STATUS` | cả hai | Liệt kê tập giá trị + tần số + đối chiếu mô tả, **riêng từng bảng** |
| `SK_DPD` | cả hai | Phân phối số, phân vị, tỷ lệ bằng 0 |
| `SK_DPD_DEF` | cả hai | như trên |

`[HỆ QUẢ]` `SK_DPD` và `SK_DPD_DEF` liên quan đến **số ngày quá hạn** theo mô tả chính thức. STEP 1.5
**chỉ mô tả phân phối**. Tuyệt đối **không**:

| Cấm | Vì sao |
|---|---|
| Tính `MAX(SK_DPD)` theo `SK_ID_PREV` hay theo khách hàng | **aggregation feature** — Owner cấm tường minh |
| Đặt ngưỡng phân loại quá hạn | tham số tiền xử lý |
| Gọi `SK_DPD > 0` là "quá hạn" như một nhãn | quyết định nghiệp vụ |
| Suy ra mức rủi ro từ `SK_DPD` | kết luận model |
| So `SK_DPD` với `TARGET` | nhóm H không áp dụng |

Tập giá trị `NAME_CONTRACT_STATUS` **có thể khác nhau** giữa hai bảng. Liệt kê riêng, không hợp nhất.

---

## 6. Ngữ nghĩa thời gian — `UNRESOLVED`

`MONTHS_BALANCE` là cột thời gian **duy nhất** của cả hai bảng. Chỉ mô tả miền giá trị, phân vị, giá
trị đầu mút. **Không** định nghĩa cột thời gian, **không** chốt mốc quy chiếu, **không** chốt chiều
đếm, **không** kết luận rò rỉ. Thuộc STEP 1.6.

`[HỆ QUẢ]` `CNT_INSTALMENT_FUTURE` và `CNT_INSTALMENT_MATURE_CUM` **có hàm ý thời gian** trong tên,
nhưng chúng là **số đếm kỳ**, không phải mốc thời gian — cùng loại với `NUM_INSTALMENT_*` mà
`nhat-ky-thuc-thi.md` Phần 4 đã cấm coi là cột thời gian. Mô tả như cột số, không đếm vào "cột thời
gian".

---

## 7. Danh sách figure đề xuất — **12 figure**

> ## `[CHƯA CHỐT]` — OWNER CHƯA DUYỆT DANH SÁCH NÀY
>
> Owner đã duyệt **bảy nguyên tắc figure** ở mục 12 hợp đồng chung, nhưng **chưa duyệt nội dung** danh
> sách dưới đây. Con số **12** là **đề xuất**, không phải đã duyệt.
>
> Trước khi cook STEP 1.5: trình đúng danh sách này ra Owner review. Duyệt rồi thì **không tự thêm,
> không tự bớt** trong lúc cook.

| # | Tên file | Mục đích | Mẫu số | Hạt | Nguồn | Vì sao trong phạm vi |
|---|---|---|---|---|---|---|
| 1 | `01-pos-missingness.png` | Tỷ lệ missing 8 cột | 10.001.358 | PANEL | POS | Nhóm C |
| 2 | `02-card-missingness.png` | Tỷ lệ missing 23 cột | 3.840.312 | PANEL | CARD | Nhóm C |
| 3 | `03-months-balance-both.png` | `MONTHS_BALANCE`, **hai phân phối cạnh nhau** | dòng mỗi bảng | PANEL | cả hai | Nhóm D; cột chung, so sánh mô tả |
| 4 | `04-pos-instalment-counts.png` | `CNT_INSTALMENT`, `CNT_INSTALMENT_FUTURE` | dòng không `NaN` mỗi cột | PANEL | POS | Nhóm D |
| 5 | `05-pos-dpd.png` | `SK_DPD`, `SK_DPD_DEF` | dòng không `NaN` mỗi cột | PANEL | POS | Nhóm D; **không** đặt ngưỡng |
| 6 | `06-card-balance-limit.png` | 4 cột cố định: `AMT_BALANCE`, `AMT_CREDIT_LIMIT_ACTUAL`, `AMT_TOTAL_RECEIVABLE`, `AMT_PAYMENT_TOTAL_CURRENT` | dòng không `NaN` mỗi cột | PANEL | CARD | Nhóm D |
| 7 | `07-card-drawings-amt.png` | 4 cột cố định: `AMT_DRAWINGS_CURRENT` và ba kênh `ATM`/`POS`/`OTHER` | dòng không `NaN` mỗi cột | PANEL | CARD | Nhóm D |
| 8 | `08-card-drawings-cnt.png` | 4 cột cố định: `CNT_DRAWINGS_CURRENT` và ba kênh | dòng không `NaN` mỗi cột | PANEL | CARD | Nhóm D |
| 9 | `09-card-dpd.png` | `SK_DPD`, `SK_DPD_DEF` | dòng không `NaN` mỗi cột | PANEL | CARD | Nhóm D; song song figure 5 |
| 10 | `10-contract-status-both.png` | `NAME_CONTRACT_STATUS`, **hai bảng tần số riêng** | dòng mỗi bảng | PANEL | cả hai | Nhóm E; **không** hợp nhất tập giá trị |
| 11 | `11-months-per-prev-both.png` | **K5a** và **K5b** — số tháng trên mỗi `SK_ID_PREV`, hai phân bố | số `SK_ID_PREV` phân biệt mỗi bảng | quan hệ PANEL→ENTITY | cả hai | Nhóm K; cardinality |
| 12 | `12-coverage-overlap.png` | **K8a**, **K8b**, **K9a**, **K9b** — độ phủ và chồng lấn | **307.511** cho độ phủ; số khóa phân biệt cho chồng lấn | KHÁCH HÀNG + ENTITY | cả hai | Nhóm K; trả lời câu hỏi đặc trưng của STEP 1.5 |

**Không** thêm, **không** bớt. Biến không tồn tại → **STOP và báo cáo**.

`[HỆ QUẢ]` Figure 3, 5–9, 10, 11 đi theo **cặp song song** giữa hai bảng. Đó là hệ quả của việc hai
bảng cùng kiểu hạt, và là cách trình bày rẻ nhất để thấy khác biệt — **không** phải phép so sánh
thống kê, **không** phải kết luận.

---

## 8. Layer 2 — đối chiếu nguồn cho STEP 1.5

| # | Đo được | Phải khớp | Lệch thì |
|---|---|---|---|
| 2.1 | số dòng POS | **10.001.358** | **BLOCK** |
| 2.2 | số cột POS | **8** | **BLOCK** |
| 2.3 | POS có `SK_ID_PREV`, `SK_ID_CURR` | `key_columns` | **BLOCK** |
| 2.4 | số dòng CARD | **3.840.312** | **BLOCK** |
| 2.5 | số cột CARD | **23** | **BLOCK** |
| 2.6 | CARD có `SK_ID_PREV`, `SK_ID_CURR` | `key_columns` | **BLOCK** |
| 2.7 | CARD có cột `AMT_RECIVABLE` viết **thiếu chữ E** | header thô | **BLOCK** |
| 2.8 | Độ phủ K8a, K8b ≤ **307.511** | mẫu số | **BLOCK** |
| 2.9 | Bốn cột chung có mặt ở **cả hai** bảng | header thô | **BLOCK** |

`[HỆ QUẢ]` Mục **2.7** cưỡng chế việc không ai âm thầm "sửa" tên cột viết sai của nguồn. Mục **2.9**
cưỡng chế tiền đề của các figure song song.

---

## 9. Chiến lược đọc dữ liệu

| Bảng | Cách | Lý do |
|---|---|---|
| `POS_CASH_balance` | nạp đủ, dtype tường minh, `category` cho `NAME_CONTRACT_STATUS`, `int32` cho khóa và `MONTHS_BALANCE` | 374 MB nhưng **chỉ 8 cột** |
| `credit_card_balance` | nạp đủ, dtype tường minh | 405 MB, 3,84 triệu dòng — ít dòng nhất trong sáu bảng phụ |

`[ĐỀ XUẤT]` Không bảng nào cần chunked scan. `credit_card_balance` có nhiều cột nhưng ít dòng nhất.
Đo bộ nhớ ở Pha 1; chuyển sang chunk **chỉ khi đo được là cần**.

Ước tính: **~2–3 phút** một build, **~8 phút** cho 3 build determinism.

---

## 10. Sáu rủi ro riêng của STEP 1.5

| # | Rủi ro | Xử lý |
|---|---|---|
| R1 | Giả định hai bảng cùng độ phủ | K8a, K8b, K9a, K9b **đo** tường minh; Owner cấm giả định |
| R2 | **Gộp hai bảng thành một** vì chúng giống nhau | Cấm tường minh ở §3. Hai bảng, hai phân tích, hai tập figure song song |
| R3 | **`MAX(SK_DPD)` như feature** | Cấm tường minh ở §5 — Owner nêu đúng ví dụ này |
| R4 | Đặt ngưỡng `SK_DPD > 0` = "quá hạn" | Cấm; đó là quyết định nghiệp vụ |
| R5 | "Sửa" tên cột `AMT_RECIVABLE` | Gate **2.7** cưỡng chế giữ nguyên |
| R6 | Đếm `CNT_INSTALMENT_FUTURE` và `CNT_INSTALMENT_MATURE_CUM` vào cột thời gian | §6 cấm; cùng loại `NUM_INSTALMENT_*` |

---

## 11. Đầu ra

| # | File | Commit |
|---|---|---|
| 1 | `scripts/khao_sat_pos_card.py` | Có |
| 2 | `docs/04-khao-sat-pos-card.md` | Có |
| 3 | `docs/evidence/04-khao-sat-pos-card/evidence.json` | Có |
| 4 | `docs/evidence/04-khao-sat-pos-card/figures/01…12-*.png` | Có |
| 5 | `README.md` · `plans/.../nhat-ky-thuc-thi.md` | Có |

Một script, một báo cáo, một evidence cho **hai bảng** — vì chúng cùng kiểu hạt và cùng thuộc một
STEP. Evidence phải tách rõ hai khối theo tên bảng, không trộn.

---

## 12. Definition of Done riêng

Ngoài **18 mục** của hợp đồng chung:

| # | |
|---|---|
| 1 | Hạt dòng của **cả hai** bảng được **đo**, không giả định |
| 2 | Gate **2.7** PASS — `AMT_RECIVABLE` giữ nguyên cách viết của nguồn |
| 3 | Gate **2.9** PASS — bốn cột chung có ở cả hai bảng |
| 4 | K9a, K9b, K9c có con số cụ thể, kể cả khi bằng 0 |
| 5 | Đúng **12** figure |
| 6 | Evidence tách rõ hai khối theo tên bảng, **không** trộn |
| 7 | `NAME_CONTRACT_STATUS` liệt kê **riêng** từng bảng, không hợp nhất tập giá trị |
| 8 | **0** thống kê `SK_DPD` gộp lên `SK_ID_PREV` hay lên khách hàng |
| 9 | **0** ngưỡng phân loại quá hạn |
