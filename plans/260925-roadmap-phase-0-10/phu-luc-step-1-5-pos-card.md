# Phụ lục STEP 1.5 — `POS_CASH_balance` + `credit_card_balance`

**Trạng thái:** **`[OWNER-CHỐT]` — PHỤ LỤC CÓ HIỆU LỰC**
**Hợp đồng chung:** [`hop-dong-chung-step-1-3-1-5.md`](hop-dong-chung-step-1-3-1-5.md)
**`NGAY_LAP`:** **`2026-09-28`** — `[OWNER-CHỐT]`. Hằng số tường minh, không đọc đồng hồ.
**Danh sách figure:** **`[OWNER-CHỐT]` — 13 figure**, xem mục 7.
**Thứ tự thực hiện:** `1.3` → `1.4` → `1.5`, không song song. STEP 1.5 **chưa execution**.

> **Bản sửa 2026-09-28 — Owner chốt OD-A → OD-M sau khảo sát read-only.**
> Mục bị sửa: **đầu tài liệu · 1 · 3 · 4 · 5 · 6 · 7 · 8 · 9 · 10 · 11 · 12**.
> Mục **2 giữ nguyên**, không đụng tới.
> Mọi số liệu gắn nhãn `[QUAN SÁT]` trong bản sửa này đến từ **khảo sát read-only ngày
> 2026-09-28**, là **bằng chứng triển khai**, **không** phải kết quả thực thi STEP 1.5.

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

| Bảng | Hạt dòng | Khóa duy nhất quan sát được |
|---|---|---|
| `POS_CASH_balance` | 1 dòng = 1 bản ghi `MONTHS_BALANCE` thuộc một `SK_ID_PREV` | `SK_ID_PREV` + `MONTHS_BALANCE` |
| `credit_card_balance` | 1 dòng = 1 bản ghi `MONTHS_BALANCE` thuộc một `SK_ID_PREV` | `SK_ID_PREV` + `MONTHS_BALANCE` |

`[OWNER-CHỐT]` **Báo cáo phải phân biệt ba khái niệm, không được trộn:**

| # | Khái niệm | Ở STEP 1.5 là gì |
|---|---|---|
| 1 | **Khóa khai báo** — `RAW_FILE_SPECS.key_columns` | `(SK_ID_CURR, SK_ID_PREV)` — **quan sát được là KHÔNG duy nhất** ở cả hai bảng |
| 2 | **Khóa ứng viên** | các tập khóa đem ra đo, xem bảng dưới |
| 3 | **Khóa duy nhất quan sát được ở hạt thô hiện tại** | `(SK_ID_PREV, MONTHS_BALANCE)` — duy nhất ở **cả hai** bảng |

`[OWNER-CHỐT]` **Cấm gọi khóa khai báo là duy nhất.** **Cấm** gọi `(SK_ID_PREV, MONTHS_BALANCE)` là
*natural key* hay *business key* — dữ liệu chỉ chứng minh **tính duy nhất**, không chứng minh ý nghĩa
nghiệp vụ.

`[QUAN SÁT]` Khảo sát read-only 2026-09-28 đo trên năm tập khóa ứng viên:

| Tập khóa ứng viên | POS — duy nhất | CARD — duy nhất |
|---|:-:|:-:|
| `SK_ID_PREV` | không | không |
| `SK_ID_CURR` + `SK_ID_PREV` — **khóa khai báo** | **không** | **không** |
| **`SK_ID_PREV` + `MONTHS_BALANCE`** | **có** | **có** |
| `SK_ID_PREV` + `SK_ID_CURR` + `MONTHS_BALANCE` | có | có |
| Toàn bộ cột | có | có |

`[OWNER-CHỐT]` **1 dòng KHÔNG phải 1 customer-month.** Đo được: `(SK_ID_CURR, MONTHS_BALANCE)`
**không duy nhất** ở cả hai bảng. Một khách hàng có thể có nhiều `SK_ID_PREV` trong cùng một tháng —
tối đa **9** ở POS và **4** ở CARD; tỷ lệ cặp (khách, tháng) có nhiều hơn một `SK_ID_PREV` là
**14,086 %** ở POS và **0,185 %** ở CARD.

`[HỆ QUẢ]` Hạt phù hợp để phát biểu: **bản ghi `MONTHS_BALANCE` thuộc một `SK_ID_PREV`**. Một thống
kê của hai bảng này là thống kê **ở hạt tháng-của-một-hợp-đồng**, không phải ở hạt khách hàng.

`[OWNER-CHỐT]` Không kết luận ngữ nghĩa thời gian từ tính duy nhất này. Xem mục 6.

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

### Cột chung giữa hai bảng — **6 cột tổng cộng**

`[OWNER-CHỐT]` Hai bảng có **6 cột chung tổng cộng**, phân rã tường minh:

| Nhóm | Số | Cột |
|---|---:|---|
| **Cột chung ngoài khóa** | **4** | `MONTHS_BALANCE` · `NAME_CONTRACT_STATUS` · `SK_DPD` · `SK_DPD_DEF` |
| **Cột khóa** | **2** | `SK_ID_PREV` · `SK_ID_CURR` |
| **Tổng** | **6** | |

`[OWNER-CHỐT]` **Cấm viết "4 cột chung" mà không nói rõ là "4 cột chung ngoài khóa".** Mọi chỗ nhắc
tới con số cột chung phải kèm phân rã, hoặc dùng con số tổng **6**.

`[HỆ QUẢ]` Bốn cột chung **ngoài khóa** cho phép **so sánh song song** giữa hai bảng. So sánh phân
phối là mô tả, được phép. **Không** được gộp hai bảng thành một, **không** được nối chúng lại với
nhau.

`[QUAN SÁT]` Cột chỉ có ở POS: `CNT_INSTALMENT`, `CNT_INSTALMENT_FUTURE` — **2 cột**.
Cột chỉ có ở CARD: **17 cột** liệt kê ở mục 3 trên.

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

### 4.1. Join registry **RỖNG** — đó là kết quả hợp lệ

`[OWNER-CHỐT]` STEP 1.5 **không cần một phép nối pandas nào**. Join registry của STEP này **rỗng**.

| Đại lượng | Cách tính | **Không phải** |
|---|---|---|
| K8a, K8b | **membership check** trên `SK_ID_CURR` bằng `Index.intersection` | phép nối |
| K9a, K9b | **index / intersection / cardinality check** bằng `Index.difference` và `Index.intersection` | phép nối |
| K6 | `Index.difference` | phép nối |

`[OWNER-CHỐT]` Cả hai bảng mang sẵn `SK_ID_CURR` trong file thô nên độ phủ tính trực tiếp.
**Cấm tạo một phép nối giả chỉ để join registry không rỗng.** Registry rỗng phải được **khai báo
tường minh** trong báo cáo và evidence, kèm một câu nói rõ đây là kết quả hợp lệ chứ không phải
thiếu sót.

### 4.2. Chẩn đoán liên tục chuỗi tháng — **chẩn đoán cấu trúc, KHÔNG phải feature**

`[OWNER-CHỐT]` Được phép đo độ liên tục của chuỗi tháng quan sát được trên mỗi `SK_ID_PREV`:

```
max(MONTHS_BALANCE) - min(MONTHS_BALANCE) + 1   so với   số tháng phân biệt
```

| | |
|---|---|
| `purpose` | `structural` |
| `output_purpose` | **chẩn đoán cấu trúc / kiểm toàn vẹn** — `integrity_check` |
| **Không phải** | feature · feature cấp khách hàng · cột đầu ra · đầu vào mô hình |
| **Cấm** | dùng để kết luận ngữ nghĩa thời gian · dùng để kết luận rò rỉ · diễn giải nghiệp vụ |
| **Cấm** | biến phép đo này thành aggregation feature dưới bất kỳ hình thức nào |

`[QUAN SÁT]` Khảo sát read-only 2026-09-28: số `SK_ID_PREV` có lỗ hổng trong chuỗi tháng là
**1.950 / 936.325 = 0,208 %** ở POS và **14 / 104.307 = 0,013 %** ở CARD. Số `SK_ID_PREV` có tháng
trùng là **0** ở cả hai.

`[HỆ QUẢ]` Con số trên là **bằng chứng triển khai**, không phải kết quả thực thi STEP 1.5. Khi cook,
phải đo lại và ghi con số của lần chạy thật.

### 4.3. **Không** bất biến nào giả định hai bảng tương đương

`[OWNER-CHỐT]` **Cấm** đưa vào bất kỳ tầng kiểm định nào một bất biến giả định POS và CARD có độ phủ,
cardinality hay cấu trúc tương đương. Đặc biệt **cấm** bất biến dạng `K8b ≤ K8a` — đó là bất biến
của STEP 1.3, sinh ra từ topology hai tầng, và **không** có nghĩa ở STEP 1.5.

`[QUAN SÁT]` Khảo sát read-only đo `K8a = 94,1248 %` và `K8b = 28,2608 %` — chênh lệch lớn. Hai con
số **độc lập**, mỗi con số chỉ bị chặn trên bởi mẫu số 307.511.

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

`[QUAN SÁT]` Khảo sát read-only 2026-09-28 xác nhận tập giá trị **khác nhau thật**: POS có **9** giá
trị, CARD có **7**. Bốn giá trị chỉ có ở POS, hai giá trị chỉ có ở CARD.

### 5.1. G1 — sàng lọc anomaly và sentinel ứng viên

`[OWNER-CHỐT]` Giữ nguyên khung **G1–G8** và bốn điều kiện G1 đã dùng ở STEP 1.2, 1.3, 1.4. Loại trừ
cấu trúc của G1 tiếp tục **suy từ metadata nguồn** `RAW_FILE_SPECS.key_columns` hợp với
`TARGET_COLUMN` nếu bảng có. **Cấm hard-code thêm ngoại lệ. Cấm hard-code giá trị sentinel.**

`[QUAN SÁT]` Ứng viên quan sát được trong khảo sát read-only. Bảng này ghi để **đối chiếu sau khi
thực thi**, **không** phải danh sách cài sẵn vào script:

| Bảng | Cột | Giá trị | Tần số | % non-`NaN` |
|---|---|---|---:|---:|
| POS | `SK_DPD` | 0 | 9.706.131 | 97,048 |
| POS | `SK_DPD_DEF` | 0 | 9.887.389 | 98,860 |
| POS | `CNT_INSTALMENT_FUTURE` | 0 | 1.185.960 | 11,889 |
| CARD | `SK_DPD` | 0 | 3.686.957 | 96,007 |
| CARD | `SK_DPD_DEF` | 0 | 3.750.972 | 97,674 |
| CARD | `CNT_DRAWINGS_CURRENT` | 0 | 3.229.952 | 84,106 |
| CARD | `AMT_CREDIT_LIMIT_ACTUAL` | 0 | 753.823 | 19,629 |
| CARD | `CNT_INSTALMENT_MATURE_CUM` | 0 | 551.467 | 15,600 |

`[CHƯA XÁC ĐỊNH]` Ngữ nghĩa của các giá trị trên. **Không** gọi là lỗi dữ liệu. **Không** biến đổi.

### 5.2. Giá trị âm ở cột tiền của `credit_card_balance` — tách riêng khỏi G1

`[OWNER-CHỐT]` Giá trị âm ở các cột tiền của CARD phải ghi **thành mục riêng, tách khỏi G1**, và giữ
trạng thái `[CHƯA XÁC ĐỊNH]`.

| **Cấm gọi là** | lỗi · dữ liệu không hợp lệ · sentinel |
|---|---|
| **Cấm** | biến đổi · clip · thay dấu · loại bỏ |

`[QUAN SÁT]` Cận dưới quan sát được: `AMT_BALANCE` −420.250,18 · `AMT_RECIVABLE` −420.250,18 ·
`AMT_TOTAL_RECEIVABLE` −420.250,18 · `AMT_RECEIVABLE_PRINCIPAL` −423.305,82 ·
`AMT_DRAWINGS_ATM_CURRENT` −6.827,31 · `AMT_DRAWINGS_CURRENT` −6.211,62.

`[CHƯA XÁC ĐỊNH]` Ý nghĩa của dấu âm. Từ điển chính thức không mô tả dấu.

### 5.3. Ngữ nghĩa `NaN` — `[CHƯA XÁC ĐỊNH]`, tuyệt đối không thay bằng `0`

`[OWNER-CHỐT]` **Không chốt ngữ nghĩa `NaN` ở STEP 1.5.** Giữ `[CHƯA XÁC ĐỊNH]` cho:

| Bảng | Khối |
|---|---|
| POS | `CNT_INSTALMENT` · `CNT_INSTALMENT_FUTURE` |
| CARD | khối **giá trị và số lần rút tiền** |
| CARD | khối **kỳ hạn trả góp** |
| CARD | khối **thanh toán kỳ hiện tại** |

`[OWNER-CHỐT]` **Cấm thay `NaN` bằng `0`.** Nhất quán với `docs/00-pham-vi-du-an.md` mục 11 nguyên
tắc 8: *"Không tự thay `NaN` bằng `0` nếu chưa có lý do nghiệp vụ"*.

`[OWNER-CHỐT]` Báo cáo phải **phân biệt ba loại vắng mặt**, không trộn:

| # | Loại | Mô tả |
|---|---|---|
| 1 | **Giá trị thiếu trong một bản ghi** | ô `NaN` của một cột trong một dòng đã tồn tại |
| 2 | **Vắng bản ghi (khóa, tháng)** | không có dòng nào cho cặp đó |
| 3 | **Thưa cấu trúc** | chuỗi tháng chỉ tồn tại trong vòng đời của hợp đồng |

`[QUAN SÁT]` Ba bằng chứng thu được trong khảo sát read-only, ghi lại để báo cáo đối chiếu:

| Mã | Bằng chứng |
|---|---|
| **E1** | Trong toàn bộ **749.816** dòng có `AMT_DRAWINGS_ATM_CURRENT` là `NaN`, cột tổng `AMT_DRAWINGS_CURRENT` **bằng đúng 0** — 0 dòng `NaN`, 0 dòng khác 0 |
| **E2** | Tỷ lệ `NaN` **tăng** về phía tháng gần: `AMT_DRAWINGS_ATM_CURRENT` 16,81 % ở tháng −96 so với 30,26 % ở tháng −4 |
| **E3** | Khối `NaN` phân bố trên **nhiều** giá trị `NAME_CONTRACT_STATUS`, chủ yếu `Active` |

`[OWNER-CHỐT]` **Cách diễn đạt bắt buộc.** Khi liên hệ bằng chứng với giả thuyết, dùng
**"tương thích với"**. **Cấm** dùng **"chứng minh"**, **"cho thấy rằng"**, hay bất kỳ cách nói nào
biến bằng chứng tương thích thành kết luận.

`[HỆ QUẢ]` E1 tương thích với giả thuyết *"thiếu ở phân rã kênh nghĩa là không có giao dịch"*, nhưng
cũng tương thích với giả thuyết *"những dòng này đến từ nguồn không báo cáo phân rã kênh"*. E2 không
tương thích với giả thuyết đơn giản *"dữ liệu cũ chưa được thu thập"*. Từ điển chính thức **không**
phát biểu ngữ nghĩa `NaN` cho bất kỳ cột nào. Bàn giao **PHASE 2**.

`[OWNER-CHỐT]` Bằng chứng E2 được phép ghi trong báo cáo và evidence dưới dạng **bảng số liệu**.
**Không** tạo figure riêng cho nó.

---

## 6. Ngữ nghĩa thời gian — `UNRESOLVED`

`MONTHS_BALANCE` là cột thời gian **duy nhất** của cả hai bảng. Chỉ mô tả miền giá trị, phân vị, giá
trị đầu mút. **Không** định nghĩa cột thời gian, **không** chốt mốc quy chiếu, **không** chốt chiều
đếm, **không** kết luận rò rỉ. Thuộc STEP 1.6.

`[OWNER-CHỐT]` Cấm tường minh mọi phát biểu dạng *"X tháng trước khi nộp hồ sơ"*, mọi phát biểu về
**mốc quy chiếu**, về **chiều đếm**, và mọi kết luận **rò rỉ thời gian**.

`[QUAN SÁT]` Miền giá trị quan sát được trong khảo sát read-only: **−96 … −1** ở **cả hai** bảng,
**96** giá trị phân biệt, **liên tục, không thiếu tháng nào**. Đây là mô tả miền giá trị thô, không
phải phát biểu về thời gian.

`[HỆ QUẢ]` `CNT_INSTALMENT_FUTURE` và `CNT_INSTALMENT_MATURE_CUM` **có hàm ý thời gian** trong tên,
nhưng chúng là **số đếm kỳ**, không phải mốc thời gian — cùng loại với `NUM_INSTALMENT_*` mà
`nhat-ky-thuc-thi.md` Phần 4 đã cấm coi là cột thời gian. Mô tả như cột số, không đếm vào "cột thời
gian".

---

## 7. Danh sách figure — **13 figure**

> ## `[OWNER-CHỐT]` — OWNER ĐÃ DUYỆT DANH SÁCH NÀY (2026-09-28)
>
> Owner đã duyệt **bảy nguyên tắc figure** ở mục 12 hợp đồng chung, và duyệt **nội dung** danh sách
> dưới đây ngày 2026-09-28. Con số **13** là **đã chốt**.
>
> Trong lúc cook: **không tự thêm, không tự bớt**. **Không có figure 14.** Nếu một figure trong danh
> sách không khả thi → **HARD STOP + OWNER REVIEW**, không tự thay thế.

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
| 12 | `12-coverage.png` | **Chỉ K8a và K8b** — độ phủ khách hàng | **307.511** | KHÁCH HÀNG | cả hai | Nhóm K |
| 13 | `13-key-overlap.png` | **Chỉ K9a và K9b** — chồng lấn `SK_ID_PREV` và `SK_ID_CURR` | số khóa phân biệt mỗi bảng | ENTITY + KHÁCH HÀNG | cả hai | Nhóm K; trả lời câu hỏi đặc trưng của STEP 1.5 |

`[OWNER-CHỐT]` Figure 12 và 13 **tách riêng**: 12 chỉ chứa độ phủ dạng **vô hướng** trên mẫu số
307.511; 13 chỉ chứa **chồng lấn khóa**. Không trộn hai loại đại lượng trong cùng một figure.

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
| 2.9 | **6 cột chung** có mặt ở **cả hai** bảng — hoặc kiểm phân rã tường minh **4 cột ngoài khóa + 2 cột khóa** | header thô | **BLOCK** |

`[HỆ QUẢ]` Mục **2.7** cưỡng chế việc không ai âm thầm "sửa" tên cột viết sai của nguồn. Mục **2.9**
cưỡng chế tiền đề của các figure song song, và cưỡng chế cách phát biểu số cột chung theo mục 3 —
**6 tổng cộng**, phân rã **4 ngoài khóa + 2 khóa**.

---

## 9. Chiến lược đọc dữ liệu

`[OWNER-CHỐT]` **Nạp đủ cả hai bảng. Không chunked scan.**

| Bảng | Cách | Đo được 2026-09-28 (dtype mặc định) |
|---|---|---|
| `POS_CASH_balance` | **nạp đủ**, dtype tường minh | **1.060,9 MB** thường trú · đọc **2,4 s** |
| `credit_card_balance` | **nạp đủ**, dtype tường minh | **846,4 MB** thường trú · đọc **2,9 s** |

`[QUAN SÁT]` Đỉnh RSS của phiên khảo sát read-only ≈ **4,2 GB**.

`[OWNER-CHỐT]` **Đỉnh RSS không phải tiêu chí nghiệm thu.** Nó phụ thuộc máy, dao động giữa các lần
chạy cùng một mã nguồn, **không** tất định, và **không** được ghi vào evidence.

`[OWNER-CHỐT]` Các con số trên là **bằng chứng triển khai**, không phải kết quả thực thi STEP 1.5.
Ước tính cũ trong hợp đồng chung (779 MB · ~2–3 phút · ~8 phút) **giữ nguyên, không sửa**. Nếu nạp
đủ thất bại trong môi trường thực thi → **HARD STOP + báo Owner**, không tự chuyển sang chunk.

### 9.1. dtype — thu hẹp thận trọng, **không cast mù**

`[OWNER-CHỐT]` Thu hẹp đúng danh sách sau, dựa trên miền giá trị đã đo:

| Cột | Bảng | dtype |
|---|---|---|
| `SK_ID_PREV`, `SK_ID_CURR` | cả hai | `int32` |
| `MONTHS_BALANCE` | cả hai | `int8` |
| `SK_DPD`, `SK_DPD_DEF` | cả hai | `int16` |
| `CNT_DRAWINGS_CURRENT` | CARD | `int16` |
| `AMT_CREDIT_LIMIT_ACTUAL` | CARD | `int32` |
| `NAME_CONTRACT_STATUS` | cả hai | đọc `object` → `category` |
| **Mọi cột đo lường có `NaN`** | cả hai | **giữ `float64`** |

`[OWNER-CHỐT]` **Danh mục `category` phải tất định và sắp xếp tường minh.** Đọc `object` trước,
chuyển `category` sau khi nạp, danh mục lấy từ chính dữ liệu rồi `sorted()`, **không** hard-code,
**không** giữ bản `object` song song. Logic phía sau phải nhận **cả** `object` lẫn `category`.

`[OWNER-CHỐT]` **Cấm cast mù.** Sau khi áp dtype, execution **bắt buộc** kiểm:

| # | Kiểm |
|---|---|
| 1 | **nullability** — cột nào có `NaN` thì không được ép sang kiểu nguyên |
| 2 | **bảo toàn giá trị** — giá trị sau khi thu hẹp trùng khớp giá trị trước |
| 3 | **tương thích miền giá trị** — min và max nằm trong miền của kiểu đích |
| 4 | **số dòng** không đổi |
| 5 | **toàn vẹn khóa** không đổi |

`[HỆ QUẢ]` Như STEP 1.4 đã chứng minh: chuyển `category` giảm **bộ nhớ thường trú**, **không** giảm
đỉnh RSS — cột `object` vẫn hình thành đầy đủ trong `read_csv`.

### 9.2. `scripts/khao_sat_chung.py` — **ĐÓNG BĂNG**

`[OWNER-CHỐT]` STEP 1.5 **không sửa, không refactor, không thêm helper, không đổi SHA** của
`scripts/khao_sat_chung.py`.

`[HỆ QUẢ]` Evidence đã commit của **STEP 1.3** và **STEP 1.4** có ghi `module_chung_sha256`. Sửa
module chung sẽ làm sản phẩm của hai STEP đã đóng **không còn tái lập được** từ cây mã hiện tại.
Nếu phát hiện bắt buộc phải sửa → **HARD STOP + báo Owner**, không tự sửa.

`[OWNER-CHỐT]` Dùng `pd.Index` cho mọi phép toán khóa, **không** dùng `set` của Python.

---

## 10. Chín rủi ro riêng của STEP 1.5

| # | Rủi ro | Xử lý |
|---|---|---|
| R1 | Giả định hai bảng cùng độ phủ | K8a, K8b, K9a, K9b **đo** tường minh; Owner cấm giả định |
| R2 | **Gộp hai bảng thành một** vì chúng giống nhau | Cấm tường minh ở §3. Hai bảng, hai phân tích, hai tập figure song song |
| R3 | **`MAX(SK_DPD)` như feature** | Cấm tường minh ở §5 — Owner nêu đúng ví dụ này |
| R4 | Đặt ngưỡng `SK_DPD > 0` = "quá hạn" | Cấm; đó là quyết định nghiệp vụ |
| R5 | "Sửa" tên cột `AMT_RECIVABLE` | Gate **2.7** cưỡng chế giữ nguyên |
| R6 | Đếm `CNT_INSTALMENT_FUTURE` và `CNT_INSTALMENT_MATURE_CUM` vào cột thời gian | §6 cấm; cùng loại `NUM_INSTALMENT_*` |
| R7 | **Thay `NaN` bằng `0`** vì cột tổng bằng 0 ở các dòng missing | §5.3 cấm tường minh; bằng chứng E1 chỉ **tương thích với** giả thuyết, không chứng minh |
| R8 | **Bê bất biến `K8b ≤ K8a` từ STEP 1.3 sang** | §4.3 cấm tường minh; đo được K8a 94,12 % và K8b 28,26 % |
| R9 | Tạo phép nối giả để join registry không rỗng | §4.1 cấm; registry rỗng là kết quả hợp lệ |

---

## 11. Đầu ra

| # | File | Commit |
|---|---|---|
| 1 | `scripts/khao_sat_pos_card.py` | Có |
| 2 | `docs/04-khao-sat-pos-card.md` | Có |
| 3 | `docs/evidence/04-khao-sat-pos-card/evidence.json` | Có |
| 4 | `docs/evidence/04-khao-sat-pos-card/figures/01…13-*.png` | Có |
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
| 5 | Đúng **13** figure; **không** có figure 14 |
| 6 | Evidence tách rõ hai khối theo tên bảng, **không** trộn |
| 7 | `NAME_CONTRACT_STATUS` liệt kê **riêng** từng bảng, không hợp nhất tập giá trị |
| 8 | **0** thống kê `SK_DPD` gộp lên `SK_ID_PREV` hay lên khách hàng |
| 9 | **0** ngưỡng phân loại quá hạn |
| 10 | Khóa khai báo **không** bị gọi là duy nhất; ba khái niệm khóa ở mục 1 được phân biệt rõ; **0** chỗ gọi `(SK_ID_PREV, MONTHS_BALANCE)` là *natural key* hay *business key* |
| 11 | Báo cáo ghi rõ **1 dòng ≠ 1 customer-month** |
| 12 | Số cột chung viết đúng: **6 tổng cộng**, hoặc **4 ngoài khóa + 2 khóa** — **0** chỗ ghi "4 cột chung" trống trơn |
| 13 | **Join registry rỗng** và được khai báo tường minh là kết quả hợp lệ; **0** phép nối pandas |
| 14 | **0** bất biến giả định POS và CARD tương đương; **0** xuất hiện của `K8b ≤ K8a` |
| 15 | Chẩn đoán liên tục chuỗi tháng khai `output_purpose` là **chẩn đoán cấu trúc**, **0** cột feature sinh ra từ nó |
| 16 | **0** phép thay `NaN` bằng `0`; ngữ nghĩa `NaN` giữ `[CHƯA XÁC ĐỊNH]`; diễn đạt dùng **"tương thích với"**, **0** lần dùng "chứng minh" |
| 17 | Giá trị âm ở cột tiền CARD ghi **mục riêng tách khỏi G1**, giữ `[CHƯA XÁC ĐỊNH]`, **0** phép biến đổi |
| 18 | dtype đúng mục 9.1; **5 kiểm chống cast mù** đều PASS; `NAME_CONTRACT_STATUS` là `category` với danh mục sắp xếp tường minh |
| 19 | `scripts/khao_sat_chung.py` **0 dòng thay đổi**, SHA khớp bản trong commit `18e5436` |
| 20 | `NGAY_LAP = 2026-09-28` là hằng số tường minh, **0** lời gọi đồng hồ |
| 21 | **0** kết luận ngữ nghĩa thời gian; miền `MONTHS_BALANCE` chỉ mô tả thô |
| 22 | Determinism: **3 build** `PYTHONHASHSEED` `0 → 1 → 0`, báo cáo + evidence + **13 figure** giống từng byte |
| 23 | Mọi phép so chuỗi trong Layer 4 **chuẩn hoá khoảng trắng** và **không tự khớp câu cấm của chính nó** |
