# Nhật ký quyết định

**Dự án:** CREDIT09-SCORING09-PROJECT09
**Khởi tạo:** STEP 0.6, PHASE 0
**Cập nhật lần cuối:** 2026-10-01

Đây là sổ ghi chính thức các quyết định đã được chốt. Mục đích là để các PHASE sau truy
ngược được **tại sao** dự án được thiết kế như vậy, chứ không phải chỉ biết nó được thiết
kế như thế nào.

## Từ vựng trạng thái

| Nhãn | Nghĩa |
|---|---|
| **[OWNER-CHỐT]** | Owner phát biểu trực tiếp hoặc phê chuẩn tường minh |
| **[OWNER-ỦY-QUYỀN]** | Owner ủy quyền cho người thực hiện quyết định |
| **[HỆ QUẢ]** | Suy ra từ một DEC khác, không đứng độc lập |
| **[ĐỀ XUẤT — CHƯA OWNER DUYỆT]** | Người thực hiện đề xuất, Owner chưa phê chuẩn |
| **[QUAN SÁT]** | Sự kiện đo được hoặc kiểm chứng bằng thực nghiệm |
| **[CHƯA CHỐT]** | Còn mở, sẽ quyết ở PHASE ghi kèm |

Không dùng nhãn `[QUYẾT ĐỊNH]` chung chung, vì nó gây hiểu nhầm rằng Owner đã trực tiếp chốt.

## Quy tắc ghi

- Chỉ ghi vào đây những nội dung **đã thực sự được chốt**. Nội dung còn mở nằm ở mục
  [Chưa chốt](#chưa-chốt).
- Mỗi quyết định giữ nguyên bối cảnh tại thời điểm quyết. Khi quyết định bị thay đổi về
  sau, **không xóa mục cũ** — thêm mục mới và ghi rõ nó thay thế mục nào.
- Trường nào không có bằng chứng trong artifact thì ghi "Không được ghi nhận trong artifact
  hiện có", không suy đoán.

## Nguồn của các quyết định

| Nguồn | Ghi chú |
|---|---|
| Phiên làm việc với Owner ngày 2026-09-25 | Nguồn của phần lớn quyết định trong PHASE 0 |
| Phản hồi giảng viên 2026-09-24 và 2026-09-25 | Định hướng, không phải quyết định — Owner là người chốt |
| `docs/00-pham-vi-du-an.md` | Văn bản phạm vi, commit `2143136` |
| `plans/260925-roadmap-phase-0-10/plan.md` | Lộ trình 12 PHASE, commit `5cb9f4a` |
| `requirements.in` / `requirements.txt` | Ràng buộc môi trường, commit `844a8a4` |
| `src/loading.py`, `data/raw/CHECKSUMS.txt` | Xuất xứ dữ liệu, commit `bd7c6ce` |

---

## Mục lục

| DEC | Tên | PHASE liên quan |
|---|---|---|
| [DEC-001](#dec-001--dựng-lại-dự-án-từ-đầu-trong-thư-mục-mới) | Dựng lại dự án từ đầu trong thư mục mới | 0 |
| [DEC-002](#dec-002--phân-cấp-phase--step--pha-và-cổng-duyệt-của-owner) | Phân cấp PHASE → STEP → PHA và cổng duyệt của Owner | Toàn bộ |
| [DEC-003](#dec-003--lộ-trình-12-phase) | Lộ trình 12 PHASE | Toàn bộ |
| [DEC-004](#dec-004--dùng-triệt-để-bộ-dữ-liệu--7-bảng-sinh-feature) | Dùng triệt để bộ dữ liệu — 7 bảng sinh feature | 1, 2 |
| [DEC-005](#dec-005--loại-application_testcsv) | Loại `application_test.csv` | 1, 2 |
| [DEC-006](#dec-006--loại-sample_submissioncsv-và-không-nộp-kaggle) | Loại `sample_submission.csv` và không nộp Kaggle | 4 |
| [DEC-007](#dec-007--dùng-từ-điển-dữ-liệu-chính-thức-làm-nguồn-mô-tả-cột) | Dùng từ điển dữ liệu chính thức làm nguồn mô tả cột | 1, 5 |
| [DEC-008](#dec-008--dữ-liệu-thô-là-bất-biến) | Dữ liệu thô là bất biến | Toàn bộ |
| [DEC-009](#dec-009--xuất-xứ-dữ-liệu-bằng-sha-256-đưa-vào-repo) | Xuất xứ dữ liệu bằng SHA-256, đưa vào repo | 0 |
| [DEC-010](#dec-010--ghim-python-312) | Ghim Python 3.12 | 0 |
| [DEC-011](#dec-011--ghim-chính-xác-toàn-bộ-dependency-tách-khai-báo-và-bản-khóa) | Ghim chính xác toàn bộ dependency, tách khai báo và bản khóa | 0 |
| [DEC-012](#dec-012--bắt-buộc-shap--0520) | Bắt buộc `shap >= 0.52.0` | 0, 5 |
| [DEC-013](#dec-013--hoãn-tầng-web-tới-phase-8) | Hoãn tầng web tới PHASE 8 | 0, 8 |
| [DEC-014](#dec-014--kiến-trúc-thư-mục) | Kiến trúc thư mục | Toàn bộ |
| [DEC-015](#dec-015--srcscoring-là-hàm-thuần-không-io) | `src/scoring/` là hàm thuần, không I/O | 6, 7, 8 |
| [DEC-016](#dec-016--hằng-số-nghiệp-vụ-khai-báo-ở-một-nơi-duy-nhất) | Hằng số nghiệp vụ khai báo ở một nơi duy nhất | Toàn bộ |
| [DEC-017](#dec-017--hợp-đồng-feature-là-nguồn-chân-lý-duy-nhất) | Hợp đồng feature là nguồn chân lý duy nhất | 2, 8 |
| [DEC-018](#dec-018--kiến-thức-dự-án-nằm-trong-repo-không-nằm-trong-thư-mục-công-cụ) | Kiến thức dự án nằm trong repo, không nằm trong thư mục công cụ | Toàn bộ |
| [DEC-019](#dec-019--kho-mã-riêng-tư-git-từ-commit-đầu-tiên) | Kho mã riêng tư, git từ commit đầu tiên | 0 |
| [DEC-020](#dec-020--danh-sách-5-model) | Danh sách 5 model | 3 |
| [DEC-021](#dec-021--không-dùng-catboost) | Không dùng CatBoost | 3 |
| [DEC-022](#dec-022--không-dùng-ensemble) | Không dùng ensemble | 3 |
| [DEC-023](#dec-023--không-chọn-trước-model-chính-thức) | Không chọn trước model chính thức | 3, 4 |
| [DEC-024](#dec-024--tách-đánh-giá-thành-phase-4-độc-lập) | Tách đánh giá thành PHASE 4 độc lập | 4 |
| [DEC-025](#dec-025--khung-đánh-giá-lessmann-ba-nhóm-chỉ-số) | Khung đánh giá Lessmann ba nhóm chỉ số | 4 |
| [DEC-026](#dec-026--bắt-buộc-kiểm-định-thống-kê-khi-so-sánh-model) | Bắt buộc kiểm định thống kê khi so sánh model | 4 |
| [DEC-027](#dec-027--ablation-4-bảng--7-bảng) | Ablation 4 bảng → 7 bảng | 3 |
| [DEC-028](#dec-028--niêm-phong-holdout-mở-đúng-một-lần) | Niêm phong Holdout, mở đúng một lần | 2, 3, 4 |
| [DEC-029](#dec-029--tiền-xử-lý-fit-bên-trong-từng-fold-train) | Tiền xử lý fit bên trong từng fold-train | 3 |
| [DEC-030](#dec-030--cổng-điều-tra-rò-rỉ-khi-auc-cao-bất-thường) | Cổng điều tra rò rỉ khi AUC cao bất thường | 3 |
| [DEC-031](#dec-031--bắt-buộc-hiệu-chuẩn-xác-suất) | Bắt buộc hiệu chuẩn xác suất | 4 |
| [DEC-032](#dec-032--giải-thích-model-sau-khi-đã-chọn-và-hiệu-chuẩn) | Giải thích model sau khi đã chọn và hiệu chuẩn | 5 |
| [DEC-033](#dec-033--đối-chiếu-shap-với-thẻ-điểm-woe) | Đối chiếu SHAP với thẻ điểm WOE | 5 |
| [DEC-034](#dec-034--phương-pháp-tính-điểm-theo-chuẩn-ngành) | Phương pháp tính điểm theo chuẩn ngành | 6 |
| [DEC-035](#dec-035--cổng-nghiệm-thu-bad-rate-đơn-điệu-theo-bậc) | Cổng nghiệm thu bad rate đơn điệu theo bậc | 6 |
| [DEC-036](#dec-036--what-if-dùng-chung-module-scoring) | What-if dùng chung module scoring | 7 |
| [DEC-037](#dec-037--test-oracle-độc-lập-với-api) | Test oracle độc lập với API | 8 |
| [DEC-038](#dec-038--frontend-không-chứa-logic-nghiệp-vụ) | Frontend không chứa logic nghiệp vụ | 9 |
| [DEC-039](#dec-039--code_gender-tách-riêng-cho-fairness-audit) | `CODE_GENDER` tách riêng cho fairness audit | 2, 11 |
| [DEC-040](#dec-040--tuyên-bố-giới-hạn-mô-phỏng) | Tuyên bố giới hạn mô phỏng | Toàn bộ |
| [DEC-041](#dec-041--tách-dữ-liệu-2080-và-5-fold-stratified-cv) | Tách dữ liệu 20/80 và 5-fold Stratified CV | 2, 3, 4 |
| [DEC-042](#dec-042--ngân-sách-tinh-chỉnh-siêu-tham-số) | Ngân sách tinh chỉnh siêu tham số | 3 |
| [DEC-043](#dec-043--không-tự-điền-giá-trị-chưa-chốt) | Không tự điền giá trị chưa chốt | Toàn bộ |
| [DEC-044](#dec-044--giao-thức-tinh-chỉnh-cho-ablation) | Giao thức tinh chỉnh cho ablation | 3 |
| [DEC-045](#dec-045--random-seed-chính-thức) | Random seed chính thức | Toàn bộ |
| [DEC-046](#dec-046--hàm-mục-tiêu-của-optuna) | Hàm mục tiêu của Optuna | 3 |
| [DEC-047](#dec-047--thang-hiển-thị-300850-khác-với-dải-điểm-thực-tế) | Thang hiển thị 300–850 khác với dải điểm thực tế | 6 |
| [DEC-048](#dec-048--cách-ghi-dải-điểm-thực-tế-trong-danh-sách-chưa-chốt) | Cách ghi dải điểm thực tế trong danh sách chưa chốt | 6 |

---

# Nhóm A — Khung dự án

## DEC-001 — Dựng lại dự án từ đầu trong thư mục mới

- **Ngày:** 2026-09-25
- **Trạng thái:** [OWNER-CHỐT]
- **PHASE/STEP liên quan:** PHASE 0 / STEP 0.1
- **Bối cảnh:** Owner đã có hai phiên bản đồ án gần hoàn chỉnh trên máy: `credit-scoring-project` (dùng 4 bảng, XGBoost tham số mặc định) và `Downloads/credit_scoring` (dùng 4 bảng, LightGBM đã tinh chỉnh). Cả hai đều khóa quyết định "chỉ dùng 4 bảng" ngay ở tầng dữ liệu.
- **Quyết định:** Dựng dự án mới tại `/Users/tranhien/CREDIT09-SCORING09-PROJECT09`, dùng hai dự án cũ làm tài liệu tham khảo chứ không kế thừa mã nguồn.
- **Các phương án đã cân nhắc:** (a) tiếp tục sửa dự án cũ; (b) kế thừa `Downloads/credit_scoring` làm lõi rồi bồi đắp; (c) dựng từ số không với hai dự án cũ làm tài liệu. Owner chọn (c).
- **Lý do chọn:** Owner nêu hai yêu cầu không thể đáp ứng bằng cách sửa dự án cũ — dùng **triệt để** bộ dữ liệu, và có một dự án hoàn chỉnh nhất có thể. Việc thêm 3 bảng mới đòi hỏi dựng lại pipeline feature từ gốc.
- **Ảnh hưởng tới project:** Toàn bộ mã nguồn viết mới. Hai dự án cũ vẫn nguyên vẹn trên đĩa làm tham chiếu.
- **Artifact:** commit `1a0518c`; `README.md`
- **Nguồn phê chuẩn:** phát biểu Owner 2026-09-25
- **Các phase bị ảnh hưởng:** Toàn bộ

## DEC-002 — Phân cấp PHASE → STEP → PHA và cổng duyệt của Owner

- **Ngày:** 2026-09-25
- **Trạng thái:** [OWNER-CHỐT] một phần — xem trường Quyết định
- **PHASE/STEP liên quan:** Toàn bộ
- **Bối cảnh:** Đồ án cần kiểm soát phạm vi chặt để không trôi việc.
- **Quyết định:** Phân cấp ba tầng **PHASE → STEP → PHA**. Mỗi STEP kết thúc bằng báo cáo và chờ Owner duyệt trước khi sang STEP kế tiếp. Chi tiết STEP của một PHASE chỉ lập ngay trước khi vào PHASE đó.
- **Các phương án đã cân nhắc:** Lập chi tiết toàn bộ 12 PHASE ngay từ đầu — Owner bác, yêu cầu chỉ mô tả mức PHASE trước.
- **Lý do chọn:** Owner nêu: "tôi chỉ cần đưa ra lộ trình theo phase, và chú thích phase đó cần làm gì, mục tiêu gì là được, đến kĩ thực hiện từng phase sau này tôi sẽ làm kĩ hơn sau".
- **Ảnh hưởng tới project:** Không tự nhảy PHASE, không gộp STEP.
- **Artifact:** `plans/260925-roadmap-phase-0-10/plan.md` mục "Quy ước"
- **Nguồn phê chuẩn:** phát biểu Owner 2026-09-25 (phần mức PHASE)
- **Các phase bị ảnh hưởng:** Toàn bộ

## DEC-003 — Lộ trình 12 PHASE

- **Ngày:** 2026-09-25
- **Trạng thái:** [OWNER-CHỐT]
- **PHASE/STEP liên quan:** Toàn bộ
- **Bối cảnh:** Owner đưa lộ trình của dự án cũ làm tham chiếu (Phase 0–10, có Phase 2.8 riêng), rồi yêu cầu đề xuất lộ trình tốt hơn.
- **Quyết định:** 12 PHASE, đánh số 0–11. Mỗi PHASE có mục tiêu, nội dung, đầu ra và **tiêu chí hoàn thành** riêng.
  Owner phê chuẩn **toàn bộ** roadmap ngày 2026-09-26, gồm cả trình tự: dữ liệu → feature engineering →
  huấn luyện → đánh giá và hiệu chuẩn độc lập → giải thích → tầng nghiệp vụ → What-if → API → frontend →
  tích hợp và kiểm thử → fairness, hạn chế và báo cáo. Không mở rộng hay thay đổi ngoài nội dung này.
- **Các phương án đã cân nhắc:** Giữ nguyên lộ trình tham chiếu 11 phase có Phase 2.8 tách riêng.
- **Lý do chọn:** Sáu thay đổi có lý do ghi trong plan: (1) bỏ Phase 2.8 riêng vì kiểm định dữ liệu là một phần của việc dựng feature table; (2) **tách đánh giá thành PHASE 4 riêng** vì đó là chỗ giảng viên chỉ ra vấn đề, để lẫn trong phase model thì bị coi nhẹ; (3) gộp Credit Score và Credit Limit vì cùng một tầng nghiệp vụ; (4) tách What-if riêng vì khối lượng lớn; (5) chuyển SHAP xuống sau đánh giá; (6) thêm fairness audit vào PHASE 11.
- **Ảnh hưởng tới project:** Định hình toàn bộ trình tự công việc.
- **Artifact:** `plans/260925-roadmap-phase-0-10/plan.md`, commit `5cb9f4a`
- **Nguồn phê chuẩn:** Owner Decision STEP 0.6 (2026-09-26) §1
- **Các phase bị ảnh hưởng:** Toàn bộ

---

# Nhóm B — Phạm vi dữ liệu

## DEC-004 — Dùng triệt để bộ dữ liệu — 7 bảng sinh feature

- **Ngày:** 2026-09-25
- **Trạng thái:** [OWNER-CHỐT]
- **PHASE/STEP liên quan:** PHASE 1, PHASE 2
- **Bối cảnh:** Hai dự án cũ chỉ dùng 4 bảng, bỏ `bureau_balance`, `POS_CASH_balance`, `credit_card_balance`.
- **Quyết định:** Dùng cả **7 bảng sinh feature**, tổng **58.441.149 dòng**.
- **Các phương án đã cân nhắc:** Giữ phạm vi 4 bảng như hai dự án cũ.
- **Lý do chọn:** Owner nêu trực tiếp: "TÔI MUỐN SỬ DỤNG TRIỆT ĐỂ BỘ DATASET". Ba bảng mới đóng góp 41.141.595 dòng, gấp 2,4 lần toàn bộ dữ liệu từng được xử lý trước đây, và là nguồn tín hiệu chưa được khai thác.
- **Ảnh hưởng tới project:** `bureau_balance` phải tổng hợp **hai tầng** (tháng → khoản vay → khách hàng), là phần khó nhất về kỹ thuật của PHASE 2.
- **Artifact:** `docs/00-pham-vi-du-an.md` §3.1; `src/loading.py` (`RAW_FILE_SPECS`)
- **Nguồn phê chuẩn:** phát biểu Owner 2026-09-25
- **Các phase bị ảnh hưởng:** 1, 2, 3

## DEC-005 — Loại `application_test.csv`

- **Ngày:** 2026-09-25
- **Trạng thái:** [OWNER-CHỐT]
- **PHASE/STEP liên quan:** PHASE 1, PHASE 2
- **Bối cảnh:** File này có 48.744 dòng × 121 cột, tức thiếu đúng một cột so với `application_train.csv`: cột `TARGET`.
- **Quyết định:** Không dùng file này dưới bất kỳ hình thức nào.
- **Các phương án đã cân nhắc:** Dùng để tính tổng hợp bảng phụ cho cả khách hàng train lẫn test trong một lượt, và để nộp Kaggle lấy điểm private leaderboard làm mốc đối chiếu khách quan.
- **Lý do chọn:** Owner bác phương án trên, nêu: "BẢNG application_test.csv THIẾU CỘT TARGET, BỎ ĐI, KHÔNG SỬ DỤNG ĐƯỢC, PHẢI CÓ KẾT HOẠCH KHÁC ĐỂ SO SÁNH KẾT QUẢ".
- **Ảnh hưởng tới project:** Tổng hợp 6 bảng phụ chỉ cần phủ 307.511 khách hàng. Việc so sánh kết quả chuyển sang các cơ chế nội bộ, xem DEC-026 và DEC-027.
- **Artifact:** `docs/00-pham-vi-du-an.md` §3.3; `src/config.py` (`EXCLUDED_RAW_FILES`)
- **Nguồn phê chuẩn:** phát biểu Owner 2026-09-25
- **Các phase bị ảnh hưởng:** 1, 2, 4

## DEC-006 — Loại `sample_submission.csv` và không nộp Kaggle

- **Ngày:** 2026-09-25
- **Trạng thái:** [OWNER-CHỐT]
- **PHASE/STEP liên quan:** PHASE 4
- **Bối cảnh:** File này chỉ là mẫu định dạng nộp, khớp đúng 48.744 dòng của `application_test.csv`.
- **Quyết định:** Không dùng, và không nộp Kaggle.
- **Các phương án đã cân nhắc:** Không được ghi nhận trong artifact hiện có — đây là hệ quả trực tiếp của DEC-005.
- **Lý do chọn:** File chỉ phục vụ file test đã bị loại.
- **Ảnh hưởng tới project:** Mất mốc đối chiếu khách quan từ bên thứ ba. Bù lại bằng so sánh nội bộ có kiểm định thống kê và đối chiếu dải kết quả công bố.
- **Artifact:** `docs/00-pham-vi-du-an.md` §3.3, §12 mục 2
- **Nguồn phê chuẩn:** Owner Decision STEP 0.6 (2026-09-26) §7
- **Các phase bị ảnh hưởng:** 4

## DEC-007 — Dùng từ điển dữ liệu chính thức làm nguồn mô tả cột

- **Ngày:** 2026-09-25
- **Trạng thái:** [OWNER-CHỐT]
- **PHASE/STEP liên quan:** PHASE 1, PHASE 5
- **Bối cảnh:** `HomeCredit_columns_description.csv` chứa 219 mô tả cột do chính Home Credit viết. Cả hai dự án cũ đều tự viết từ điển dữ liệu bằng tay thay vì dùng nguồn này.
- **Quyết định:** Dùng file này làm nguồn chính thức cho từ điển dữ liệu (PHASE 1) và cho nhãn nghiệp vụ trong biểu đồ SHAP (PHASE 5). File không sinh feature.
- **Các phương án đã cân nhắc:** Tự viết từ điển bằng tay như hai dự án cũ.
- **Lý do chọn:** Mô tả có nguồn gốc, trích dẫn được, không phải tự suy diễn.
- **Ảnh hưởng tới project:** PHASE 5 hiển thị mô tả nghiệp vụ thay vì tên cột kỹ thuật. Bắt buộc áp bảng sửa tên trong `src/loading.py` trước khi ghép, vì tài liệu gốc có ba sai sót (xem §4.2 của văn bản phạm vi).
- **Artifact:** `docs/00-pham-vi-du-an.md` §3.2, §4.2; `src/loading.py` (`DICTIONARY_NAME_FIXES`, `DICTIONARY_PHANTOM_COLUMNS`)
- **Nguồn phê chuẩn:** Owner Decision STEP 0.6 (2026-09-26) §7
- **Các phase bị ảnh hưởng:** 1, 5

## DEC-008 — Dữ liệu thô là bất biến

- **Ngày:** 2026-09-25
- **Trạng thái:** [OWNER-CHỐT]
- **PHASE/STEP liên quan:** Toàn bộ
- **Bối cảnh:** Nguyên tắc kế thừa từ kỷ luật của dự án cũ.
- **Quyết định:** `data/raw/` không bao giờ bị ghi đè hay sửa. Mọi dữ liệu đã xử lý phải sinh ra từ script chạy lại được.
- **Các phương án đã cân nhắc:** Không được ghi nhận trong artifact hiện có.
- **Lý do chọn:** Điều kiện cần để kết quả tái lập được.
- **Ảnh hưởng tới project:** `src/loading.py` chỉ đọc, không có hàm nào ghi vào `data/raw` ngoài `write_checksums()`.
- **Artifact:** `docs/00-pham-vi-du-an.md` §11 nguyên tắc 1; `src/loading.py` (docstring)
- **Nguồn phê chuẩn:** Owner Decision STEP 0.6 (2026-09-26) §6
- **Các phase bị ảnh hưởng:** Toàn bộ

## DEC-009 — Xuất xứ dữ liệu bằng SHA-256, đưa vào repo

- **Ngày:** 2026-09-25
- **Trạng thái:** [OWNER-CHỐT]
- **PHASE/STEP liên quan:** PHASE 0 / STEP 0.4
- **Bối cảnh:** `data/` bị gitignore vì 2,5 GB, nên repo không tự chứng minh được nó chạy trên bộ dữ liệu nào.
- **Quyết định:** Tính SHA-256 của cả 8 file, lưu ở `data/raw/CHECKSUMS.txt`, và **thêm ngoại lệ gitignore để commit file này**.
- **Các phương án đã cân nhắc:** Để `CHECKSUMS.txt` bị gitignore cùng `data/` như dự án `Downloads/credit_scoring` đã làm.
- **Lý do chọn:** Bản kê khai mã băm là **bằng chứng xuất xứ** — chứng minh kết quả đồ án được tính trên đúng bộ file nào. Kích thước không đáng kể.
- **Ảnh hưởng tới project:** Có `scripts/verify_raw_data.py` kiểm tra lại bất cứ lúc nào.
- **Artifact:** `data/raw/CHECKSUMS.txt`; `.gitignore`; `scripts/verify_raw_data.py`; commit `bd7c6ce`
- **Nguồn phê chuẩn:** Owner Decision STEP 0.6 (2026-09-26) §7
- **Các phase bị ảnh hưởng:** 0, 11

---

# Nhóm C — Môi trường

## DEC-010 — Ghim Python 3.12

- **Ngày:** 2026-09-25
- **Trạng thái:** [OWNER-CHỐT]
- **PHASE/STEP liên quan:** PHASE 0 / STEP 0.3
- **Bối cảnh:** Máy có sẵn Python 3.12.4 và 3.13.1 qua Homebrew.
- **Quyết định:** Ghim **Python 3.12.4**.
- **Các phương án đã cân nhắc:** Dùng Python 3.13.1 có sẵn làm mặc định.
- **Lý do chọn:** Owner chốt "ghim 3.12". Cơ sở: dự án `Downloads/credit_scoring` ghi rõ trong README rằng `shap` lịch sử rất dễ vỡ với `pandas`/`numpy` phiên bản mới, và đó là kinh nghiệm đã kiểm chứng của chính Owner.
- **Ảnh hưởng tới project:** Môi trường ảo tách biệt hoàn toàn với dự án cũ.
- **Artifact:** `requirements.in` (đầu file); `README.md` mục Cài đặt
- **Nguồn phê chuẩn:** phát biểu Owner 2026-09-25
- **Các phase bị ảnh hưởng:** Toàn bộ

## DEC-011 — Ghim chính xác toàn bộ dependency, tách khai báo và bản khóa

- **Ngày:** 2026-09-25
- **Trạng thái:** [OWNER-CHỐT]
- **PHASE/STEP liên quan:** PHASE 0 / STEP 0.3
- **Bối cảnh:** Cần môi trường cài lại trên máy khác cho kết quả giống hệt.
- **Quyết định:** Hai file. `requirements.in` khai báo **14 dependency trực tiếp** kèm lý do ghim. `requirements.txt` là bản khóa **132 gói** sinh từ `pip freeze`, không sửa tay.
- **Các phương án đã cân nhắc:** Chỉ một file `requirements.txt` như cả hai dự án cũ.
- **Lý do chọn:** Tách ý định khỏi bản khóa giúp sáu tháng sau đọc lại vẫn hiểu vì sao một gói bị ghim ở phiên bản đó.
- **Ảnh hưởng tới project:** Khi thêm dependency, sửa `requirements.in` rồi sinh lại `requirements.txt`.
- **Artifact:** `requirements.in`; `requirements.txt`; commit `844a8a4`
- **Nguồn phê chuẩn:** Owner Decision STEP 0.6 (2026-09-26) §7
- **Các phase bị ảnh hưởng:** Toàn bộ

## DEC-012 — Bắt buộc `shap >= 0.52.0`

- **Ngày:** 2026-09-25
- **Trạng thái:** [QUAN SÁT] xung đột tương thích · [OWNER-CHỐT] chọn shap >= 0.52.0
- **PHASE/STEP liên quan:** PHASE 0 / STEP 0.3
- **Bối cảnh:** Kế hoạch ban đầu là chép tổ hợp đã kiểm chứng của `Downloads/credit_scoring`: `shap 0.49.1` + `numpy 1.26.4` + `pandas 2.2.3`. Phép thử thực tế cho lỗi: `ValueError: could not convert string to float: '[8.4E-2]'` — `shap 0.49.1` không đọc được model của `xgboost 3.x` vì XGBoost 3.x ghi `base_score` dạng mảng.
- **Quyết định:** Owner chốt **giữ XGBoost trong model set** và dùng **`shap >= 0.52.0`** trong môi trường
  chính thức của dự án. Kéo theo `numpy 2.x`.
  **Phân biệt bắt buộc:** xung đột tương thích giữa `shap 0.49.1` và `xgboost 3.x` là **[QUAN SÁT]** đã kiểm
  chứng bằng thực nghiệm; việc **chọn** `shap >= 0.52.0` là **[OWNER-CHỐT]**.
  Owner nêu rõ: **không coi `shap 0.52.0` là lựa chọn duy nhất về mặt kỹ thuật** — hai phương án còn lại
  vẫn tồn tại về mặt kỹ thuật, chỉ là không được chọn.
  **Chính sách khác với bản ghim môi trường, và đây không phải mâu thuẫn** (Owner xác nhận 2026-09-26):
  `shap >= 0.52.0` là **ràng buộc tối thiểu ở mức chính sách**; `shap==0.52.0` trong `requirements.in`
  và `requirements.txt` là **bản ghim môi trường** nhằm bảo đảm tái lập. Không sửa file cấu hình để
  đồng bộ hai cách ghi này.
- **Các phương án đã cân nhắc:** (a) hạ `xgboost` xuống bản tương thích `shap 0.49.1`; (b) bỏ XGBoost khỏi danh sách model như `Downloads/credit_scoring` đã làm; (c) nâng `shap`.
- **Lý do chọn:** Dự án dùng **cả** LightGBM lẫn XGBoost (DEC-020) nên (b) bị loại. Dự án `credit-scoring-project` đã chạy SHAP trên XGBoost 3.4.1 thành công với `shap 0.52.0`, nên (c) là thay đổi nhỏ nhất và đã có tiền lệ.
- **Ảnh hưởng tới project:** Đây là tổ hợp đầu tiên chạy được SHAP trên cả hai cây tăng cường — không dự án tham chiếu nào có. Đã kiểm chứng sai lệch cộng tính: LightGBM 7,1e-15, XGBoost 2,9e-06.
- **Artifact:** `requirements.in` (khối ghi chú đầu file); `README.md`
- **Nguồn phê chuẩn:** Owner Decision STEP 0.6 (2026-09-26) §4
- **Các phase bị ảnh hưởng:** 3, 5

## DEC-013 — Hoãn tầng web tới PHASE 8

- **Ngày:** 2026-09-25
- **Trạng thái:** [OWNER-CHỐT]
- **PHASE/STEP liên quan:** PHASE 0 / STEP 0.3
- **Bối cảnh:** Có thể cài sẵn `fastapi`, `uvicorn`, `pydantic` ngay từ đầu để chỉ khóa môi trường một lần.
- **Quyết định:** Chưa cài ở STEP 0.3, bổ sung khi tới PHASE 8.
- **Các phương án đã cân nhắc:** Cài toàn bộ ngay từ đầu như `Downloads/credit_scoring` (145 gói, gồm cả Streamlit và Plotly).
- **Lý do chọn:** Tầng web không có ràng buộc phiên bản phức tạp với `shap`/`numpy` nên thêm sau không rủi ro; còn tầng ML thì phải khóa ngay từ đầu.
- **Ảnh hưởng tới project:** `requirements.in` sẽ được cập nhật ở PHASE 8.
- **Artifact:** `requirements.in` (khối cuối file)
- **Nguồn phê chuẩn:** Owner Decision STEP 0.6 (2026-09-26) §7
- **Các phase bị ảnh hưởng:** 0, 8

---

# Nhóm D — Kiến trúc

## DEC-014 — Kiến trúc thư mục

- **Ngày:** 2026-09-25
- **Trạng thái:** [OWNER-CHỐT]
- **PHASE/STEP liên quan:** PHASE 0 / STEP 0.2
- **Bối cảnh:** Owner duyệt nguyên văn cây thư mục được đề xuất.
- **Quyết định:** `src/` là lõi nghiệp vụ importable; `backend/` là vỏ HTTP chỉ gọi vào `src/`; `frontend/` là Next.js; `notebooks/` chỉ để khám phá, **không phải dependency** của pipeline; `data/` và `artifacts/` không commit.
- **Các phương án đã cân nhắc:** Kiến trúc của `Downloads/credit_scoring` (không có tầng API riêng). Ba điểm khác đã ghi: `tune.py` tách riêng khỏi `train.py`; đánh giá tách thành `evaluate.py` + `stats_tests.py` + `ablation.py`; thêm `backend/` riêng.
- **Lý do chọn:** `src/` không được biết gì về HTTP. Tuning và đánh giá là trọng tâm lần này nên cần module riêng để log và tái lập.
- **Ảnh hưởng tới project:** Thư mục chỉ được tạo khi PHASE cần, không tạo trước.
- **Artifact:** `docs/00-pham-vi-du-an.md` §9; `README.md` mục Cấu trúc; commit `5cb9f4a`
- **Nguồn phê chuẩn:** phát biểu Owner 2026-09-25
- **Các phase bị ảnh hưởng:** Toàn bộ

## DEC-015 — `src/scoring/` là hàm thuần, không I/O

- **Ngày:** 2026-09-25
- **Trạng thái:** [OWNER-CHỐT]
- **PHASE/STEP liên quan:** PHASE 6, 7, 8
- **Bối cảnh:** Logic PD → điểm → bậc → hạn mức là thứ sẽ bị tranh luận và sửa nhiều lần.
- **Quyết định:** Toàn bộ `src/scoring/` là hàm thuần, không đọc ghi file. Có test ép nguyên tắc này.
- **Các phương án đã cân nhắc:** Không được ghi nhận trong artifact hiện có — nguyên tắc này lấy trực tiếp từ `Downloads/credit_scoring`, vốn đã có test grep ép nguyên tắc.
- **Lý do chọn:** Để logic này rải trong notebook rồi chép sang API thì hai bên lệch nhau mà không ai biết.
- **Ảnh hưởng tới project:** What-if (PHASE 7) và API (PHASE 8) dùng chung đúng module này.
- **Artifact:** `docs/00-pham-vi-du-an.md` §11 nguyên tắc 4; `plans/.../plan.md` PHASE 6 tiêu chí hoàn thành
- **Nguồn phê chuẩn:** Owner Decision STEP 0.6 (2026-09-26) §6
- **Các phase bị ảnh hưởng:** 6, 7, 8

## DEC-016 — Hằng số nghiệp vụ khai báo ở một nơi duy nhất

- **Ngày:** 2026-09-25
- **Trạng thái:** [OWNER-CHỐT]
- **PHASE/STEP liên quan:** Toàn bộ
- **Bối cảnh:** Hằng số bị gõ lại ở nhiều chỗ là nguồn lỗi kinh điển.
- **Quyết định:** `src/config.py` là nơi khai báo duy nhất. Không module nào định nghĩa lại, không notebook nào gõ lại giá trị bằng tay. **Giá trị chưa được quyết thì để trống kèm ghi chú PHASE nào sẽ quyết, không điền giá trị phỏng đoán.**
- **Các phương án đã cân nhắc:** Không được ghi nhận trong artifact hiện có.
- **Lý do chọn:** Ghi trong docstring của `src/config.py`.
- **Ảnh hưởng tới project:** `src/config.py` hiện chỉ có seed, biến mục tiêu, lớp dương, phạm vi dữ liệu và cột fairness. Khối "Chưa chốt" liệt kê hằng số của PHASE 2, 3, 4, 6, 7.
- **Artifact:** `src/config.py`; `docs/00-pham-vi-du-an.md` §11 nguyên tắc 3
- **Nguồn phê chuẩn:** Owner Decision STEP 0.6 (2026-09-26) §6
- **Các phase bị ảnh hưởng:** Toàn bộ

## DEC-017 — Hợp đồng feature là nguồn chân lý duy nhất

- **Ngày:** 2026-09-25
- **Trạng thái:** [OWNER-CHỐT]
- **PHASE/STEP liên quan:** PHASE 2, PHASE 8
- **Bối cảnh:** Lỗi "notebook chạy được, app vỡ" do lệch thứ tự cột, dtype, mức hạng mục giữa lúc huấn luyện và lúc phục vụ.
- **Quyết định:** Một file hợp đồng feature ghi thứ tự cột, dtype, mức hạng mục, ngưỡng clip. Cả pipeline huấn luyện lẫn API đọc cùng file này.
- **Các phương án đã cân nhắc:** Không được ghi nhận trong artifact hiện có — lấy từ `Downloads/credit_scoring`, nơi cơ chế này đã bắt được một lỗi thật.
- **Lý do chọn:** Chặn lệch train/serve.
- **Ảnh hưởng tới project:** Sản phẩm của PHASE 2, ràng buộc PHASE 8.
- **Artifact:** `docs/00-pham-vi-du-an.md` §11 nguyên tắc 5; `plans/.../plan.md` PHASE 2
- **Nguồn phê chuẩn:** Owner Decision STEP 0.6 (2026-09-26) §6
- **Các phase bị ảnh hưởng:** 2, 3, 8

## DEC-018 — Kiến thức dự án nằm trong repo, không nằm trong thư mục công cụ

- **Ngày:** 2026-09-25
- **Trạng thái:** [OWNER-CHỐT] một phần — xem trường Quyết định
- **PHASE/STEP liên quan:** Toàn bộ
- **Bối cảnh:** Owner đưa bộ công cụ ClaudeKit vào thư mục dự án. Bản đầu tiên chép nhầm từ dự án cũ, mang theo một skill chứa 869 dòng nhật ký quyết định của dự án cũ — nội dung mô tả trạng thái hoàn toàn sai với dự án này. Owner đã thay bằng bộ trung lập.
- **Quyết định:** Gồm hai phần có provenance khác nhau:
  1. **Gitignore `.claude/`** — **[OWNER-CHỐT]**, Owner nêu lý do riêng và chấp nhận hành động ngày 2026-09-25.
  2. **Nguyên tắc "kiến thức dự án đặt ở `docs/`"** — **[ĐỀ XUẤT — CHƯA OWNER DUYỆT]**, đây là khái quát hóa
     của người thực hiện từ hành động ở phần 1, chưa có phát biểu phê chuẩn của Owner.
- **Các phương án đã cân nhắc:** Commit toàn bộ `.claude/` như dự án `credit-scoring-project` đã làm (1.614 file, 22 MB).
- **Lý do chọn:** Thư mục công cụ không cần để tái lập kết quả — kết quả tái lập từ `src/` + `requirements.txt` + dữ liệu thô. Nếu nhật ký quyết định nằm trong `.claude/` thì gitignore nó sẽ mất sạch lịch sử quyết định, đúng như rủi ro của dự án cũ.
- **Ảnh hưởng tới project:** File này (`docs/quyet-dinh-da-chot.md`) là hệ quả trực tiếp.
- **Artifact:** `.gitignore`; `docs/00-pham-vi-du-an.md` §11 nguyên tắc 10; commit `6bb6cb4`
- **Nguồn phê chuẩn:** phát biểu Owner 2026-09-25 (phần gitignore)
- **Các phase bị ảnh hưởng:** Toàn bộ

## DEC-019 — Kho mã riêng tư, git từ commit đầu tiên

- **Ngày:** 2026-09-25
- **Trạng thái:** [OWNER-CHỐT] một phần — xem trường Quyết định
- **PHASE/STEP liên quan:** PHASE 0 / STEP 0.1
- **Bối cảnh:** Dự án `credit-scoring-project` có git nhưng commit đầu tiên chỉ xuất hiện sau khi đã làm xong Phase 2. Dự án `Downloads/credit_scoring` không có git.
- **Quyết định:** Gồm hai phần có provenance khác nhau:
  1. **Kho GitHub để riêng tư** — **[OWNER-CHỐT]**, Owner chọn tường minh giữa hai phương án ngày 2026-09-25.
  2. **`git init` ngay từ commit đầu tiên** — **[ĐỀ XUẤT — CHƯA OWNER DUYỆT]**, là thực hành của người thực
     hiện ở STEP 0.1; Owner không được hỏi trước.
- **Các phương án đã cân nhắc:** Để kho công khai ngay.
- **Lý do chọn:** Owner chọn riêng tư. Chuyển riêng tư sang công khai lúc nào cũng được; chiều ngược lại thì những gì đã bị thu thập và lập chỉ mục không rút lại được.
- **Ảnh hưởng tới project:** Mọi bước có thể đảo ngược được.
- **Artifact:** `Selina-th4/CREDIT09-SCORING09-PROJECT09`; commit `1a0518c`
- **Nguồn phê chuẩn:** lựa chọn Owner 2026-09-25 (phần chế độ riêng tư)
- **Các phase bị ảnh hưởng:** Toàn bộ

---

# Nhóm E — Phạm vi mô hình

## DEC-020 — Danh sách 5 model

- **Ngày:** 2026-09-25
- **Trạng thái:** [OWNER-CHỐT]
- **PHASE/STEP liên quan:** PHASE 3
- **Bối cảnh:** Owner nêu: "TÔI KHÔNG BIẾT LỰA CHỌN NÀO LÀ TỐT NHẤT CHO DỰ ÁN NHẰM MỤC ĐÍCH XÂY DỰNG 1 DỰ ÁN THẬT HOÀN CHỈNH NHẤT CÓ THỂ" và ủy quyền quyết định.
- **Quyết định:** Năm model, cùng split, cùng seed, cùng protocol: (1) **LR + WOE scorecard**, (2) Logistic Regression, (3) Random Forest, (4) XGBoost, (5) LightGBM.
- **Các phương án đã cân nhắc:** Thêm CatBoost thành 6 model — xem DEC-021.
- **Lý do chọn:** Vai trò từng model được ghi rõ: LR+WOE là chuẩn bắt buộc của ngành tín dụng và minh bạch từ thiết kế; LR thường để đo WOE đóng góp bao nhiêu; Random Forest là baseline cây không boosting để đo boosting đáng giá bao nhiêu; XGBoost và LightGBM là hai ứng viên chính. Năm model đủ kể trọn câu chuyện từ tuyến tính minh bạch đến phi tuyến mạnh nhất.
- **Ảnh hưởng tới project:** Ràng buộc `shap >= 0.52.0` (DEC-012) là hệ quả của việc có cả XGBoost lẫn LightGBM.
- **Artifact:** `docs/00-pham-vi-du-an.md` §6; `plans/.../plan.md` PHASE 3
- **Nguồn phê chuẩn:** Owner Decision STEP 0.6 (2026-09-26) §3
- **Các phase bị ảnh hưởng:** 3, 4, 5

## DEC-021 — Không dùng CatBoost

- **Ngày:** 2026-09-25
- **Trạng thái:** [OWNER-CHỐT]
- **PHASE/STEP liên quan:** PHASE 3
- **Bối cảnh:** CatBoost mạnh với biến hạng mục, mà bộ dữ liệu có 16 cột hạng mục.
- **Quyết định:** Không dùng.
- **Các phương án đã cân nhắc:** Thêm CatBoost làm ứng viên thứ ba của nhóm cây tăng cường.
- **Lý do chọn:** Trích nguyên văn văn bản phạm vi: "Thêm một GBM thứ ba gần như chắc chắn cho chênh lệch nằm trong khoảng nhiễu, tốn thời gian mà không thêm kết luận nào." Thời gian đó dồn cho tinh chỉnh và ablation.
- **Ảnh hưởng tới project:** Giảm khối lượng PHASE 3 và PHASE 4.
- **Artifact:** `docs/00-pham-vi-du-an.md` §6, §12 mục 3
- **Nguồn phê chuẩn:** Owner Decision STEP 0.6 (2026-09-26) §3
- **Các phase bị ảnh hưởng:** 3, 4

## DEC-022 — Không dùng ensemble

- **Ngày:** 2026-09-25
- **Trạng thái:** [OWNER-CHỐT]
- **PHASE/STEP liên quan:** PHASE 3
- **Bối cảnh:** Các lời giải hạng cao trên Kaggle cho bộ dữ liệu này đều dùng ensemble.
- **Quyết định:** Không dùng ensemble. Ghi vào model card ở mục "đã cân nhắc và không làm".
- **Các phương án đã cân nhắc:** Ensemble nhiều model để tối đa hóa chỉ số.
- **Lý do chọn:** Trích nguyên văn: "Hệ thống phải giải thích được từng dự đoán qua SHAP và phải có thẻ điểm; một model đơn bảo vệ được trước hội đồng, ensemble thì không."
- **Ảnh hưởng tới project:** Trần chỉ số thấp hơn so với cách làm Kaggle, đổi lại giữ được tính giải thích được.
- **Artifact:** `docs/00-pham-vi-du-an.md` §6, §12 mục 4
- **Nguồn phê chuẩn:** Owner Decision STEP 0.6 (2026-09-26) §3
- **Các phase bị ảnh hưởng:** 3, 4, 5, 11

## DEC-023 — Không chọn trước model chính thức

- **Ngày:** 2026-09-25
- **Trạng thái:** [OWNER-CHỐT]
- **PHASE/STEP liên quan:** PHASE 3, PHASE 4
- **Bối cảnh:** Dự án `Downloads/credit_scoring` chọn LightGBM từ đầu; `credit-scoring-project` chọn XGBoost.
- **Quyết định:** Không chọn trước. PHASE 3 **chỉ** huấn luyện, tinh chỉnh và so sánh theo giao thức;
  **không tuyên bố model cuối ở PHASE 3**. Model cuối được chọn ở **PHASE 4** bằng khung đánh giá
  **đa tiêu chí** đã chốt — gồm khả năng phân biệt, đúng/sai nhãn phân loại và chất lượng xác suất,
  cùng các chỉ số bổ sung trong lộ trình. Owner **không chốt một chỉ số đơn lẻ** làm tiêu chí duy nhất.
  Ngưỡng số và chênh lệch tối thiểu có ý nghĩa thực tiễn **chưa chốt ở PHASE 0**.
- **Các phương án đã cân nhắc:** Chọn sẵn một ứng viên chính như hai dự án cũ.
- **Lý do chọn:** Chọn model sau khi đã nhìn kết quả là chọn hậu nghiệm.
- **Ảnh hưởng tới project:** Không được viết "chỉ số X cao nhất thì thắng" ở bất kỳ tài liệu nào.
  Ngưỡng số và chênh lệch tối thiểu nằm ở mục Chưa chốt, quyết ở PHASE 4 cùng kiểm định thống kê.
- **Artifact:** `docs/00-pham-vi-du-an.md` §6; `plans/.../plan.md` PHASE 3 "chưa kết luận"
- **Nguồn phê chuẩn:** Owner Decision STEP 0.6 (2026-09-26) §3
- **Các phase bị ảnh hưởng:** 3, 4

---

# Nhóm F — Đánh giá

## DEC-024 — Tách đánh giá thành PHASE 4 độc lập

- **Ngày:** 2026-09-25
- **Trạng thái:** [HỆ QUẢ] của DEC-003 [OWNER-CHỐT]
- **PHASE/STEP liên quan:** PHASE 4
- **Bối cảnh:** Giảng viên phản hồi ngày 2026-09-24 và 2026-09-25 yêu cầu bổ sung chỉ số, tinh chỉnh model, so sánh baseline, và khảo sát tài liệu ngành. Ở cả hai dự án cũ, việc đánh giá nằm lẫn trong phase mô hình.
- **Quyết định:** Đánh giá, hiệu chuẩn và đối chuẩn ngành thành một PHASE riêng, có tiêu chí hoàn thành riêng.
- **Các phương án đã cân nhắc:** Giữ đánh giá bên trong phase mô hình như lộ trình tham chiếu.
- **Lý do chọn:** Trích nguyên văn plan: "Đây đúng là chỗ giảng viên chỉ ra vấn đề. Để lẫn trong phase model thì nó bị coi nhẹ."
- **Ảnh hưởng tới project:** PHASE 4 chứa khảo sát tài liệu, bộ chỉ số, hiệu chuẩn, kiểm định thống kê và lần mở Holdout duy nhất.
- **Artifact:** `plans/.../plan.md` PHASE 4 và mục "Điểm khác so với lộ trình tham chiếu"; `docs/00-pham-vi-du-an.md` §5
- **Nguồn phê chuẩn:** hệ quả, không phải quyết định độc lập
- **Các phase bị ảnh hưởng:** 3, 4

## DEC-025 — Khung đánh giá Lessmann ba nhóm chỉ số

- **Ngày:** 2026-09-25
- **Trạng thái:** [OWNER-CHỐT]
- **PHASE/STEP liên quan:** PHASE 4
- **Bối cảnh:** Giảng viên yêu cầu khảo sát tài liệu xem ngành credit scoring dùng chỉ số nào. Khảo sát tìm được bài benchmark chuẩn của ngành: Lessmann, Baesens, Seow & Thomas (2015), *European Journal of Operational Research* — 41 thuật toán trên 8 bộ dữ liệu tín dụng, dùng 6 chỉ số chia 3 nhóm.
- **Quyết định:** Đánh giá theo ba nhóm: **đúng/sai của nhãn phân loại** (PCC, KS), **khả năng phân biệt** (AUC, H-measure, partial Gini), **chất lượng xác suất** (Brier). Bổ sung ngoài bộ 6: PR-AUC, ECE, Gini, Log Loss, lift/gain theo decile, precision/recall/F1, confusion matrix.
- **Các phương án đã cân nhắc:** Chỉ báo cáo ROC-AUC như hai dự án cũ; hoặc chỉ thêm accuracy/precision/recall/F1 theo yêu cầu trực tiếp của giảng viên.
- **Lý do chọn:** Điểm mạnh của khung Lessmann không phải danh sách chỉ số mà là **cách phân nhóm** — một scorecard phải được đánh giá trên ba khía cạnh khác nhau, không gộp thành một con số.
- **Ảnh hưởng tới project:** Bốn trong sáu chỉ số bắt buộc chưa từng được tính ở dự án cũ. H-measure và partial Gini là mới hoàn toàn.
- **Artifact:** `docs/00-pham-vi-du-an.md` §7 kèm 6 tài liệu trích dẫn; `plans/.../plan.md` PHASE 4
- **Nguồn phê chuẩn:** Owner Decision STEP 0.6 (2026-09-26) §7
- **Các phase bị ảnh hưởng:** 4

## DEC-026 — Bắt buộc kiểm định thống kê khi so sánh model

- **Ngày:** 2026-09-25
- **Trạng thái:** [OWNER-CHỐT]
- **PHASE/STEP liên quan:** PHASE 4
- **Bối cảnh:** Mất mốc đối chiếu khách quan từ Kaggle (DEC-006), nên việc so sánh nội bộ phải chặt hơn.
- **Quyết định:** Tính khoảng tin cậy cho AUC và so sánh cặp giữa các model trên cùng fold. **Chênh lệch nhỏ hơn độ lệch chuẩn CV không được gọi là cải thiện.**
- **Các phương án đã cân nhắc:** Chỉ so sánh giá trị trung bình như hai dự án cũ.
- **Lý do chọn:** Biến so sánh từ "bảng số đẹp" thành bằng chứng có ý nghĩa thống kê.
- **Ảnh hưởng tới project:** Cần module `src/models/stats_tests.py` riêng.
- **Artifact:** `docs/00-pham-vi-du-an.md` §7; `plans/.../plan.md` PHASE 4 tiêu chí hoàn thành
- **Nguồn phê chuẩn:** Owner Decision STEP 0.6 (2026-09-26) §7
- **Các phase bị ảnh hưởng:** 3, 4

## DEC-027 — Ablation 4 bảng → 7 bảng

- **Ngày:** 2026-09-25
- **Trạng thái:** [OWNER-CHỐT]
- **PHASE/STEP liên quan:** PHASE 3
- **Bối cảnh:** DEC-004 mở rộng từ 4 lên 7 bảng, nhưng chưa có cách nào đo xem việc đó đáng giá bao nhiêu.
- **Quyết định:** Chạy ablation bốn cấu hình trên cùng model, cùng split, cùng seed: (A) 4 bảng, (B) 4 + `bureau_balance`, (C) 4 + `POS_CASH` + `credit_card`, (D) 7 bảng.
- **Các phương án đã cân nhắc:** Chỉ chạy cấu hình đầy đủ 7 bảng.
- **Lý do chọn:** Trả lời định lượng câu hỏi "dùng triệt để dataset đáng giá bao nhiêu điểm AUC". Không dự án nào trước đây trả lời được. Đây là đóng góp riêng của đồ án.
- **Ảnh hưởng tới project:** Khối lượng tính toán PHASE 3 nhân lên bốn lần cho model được chọn để ablation.
- **Artifact:** `docs/00-pham-vi-du-an.md` §7; `plans/.../plan.md` PHASE 3
- **Nguồn phê chuẩn:** Owner Decision STEP 0.6 (2026-09-26) §7
- **Các phase bị ảnh hưởng:** 3, 4, 11

## DEC-028 — Niêm phong Holdout, mở đúng một lần

- **Ngày:** 2026-09-25
- **Trạng thái:** [OWNER-CHỐT]
- **PHASE/STEP liên quan:** PHASE 2, 3, 4
- **Bối cảnh:** Nguyên tắc kế thừa từ dự án cũ, nơi Holdout được ghi rõ là "chỉ đọc một lần".
- **Quyết định:** Tách Holdout ở PHASE 2 trước mọi thứ, niêm phong, **mở đúng một lần** ở PHASE 4 khi model cuối đã chốt. Mọi tinh chỉnh, chọn model, chọn ngưỡng chỉ dùng Development và CV.
- **Các phương án đã cân nhắc:** Không được ghi nhận trong artifact hiện có.
- **Lý do chọn:** Điều kiện để con số cuối cùng không bị tối ưu hóa quá mức.
- **Ảnh hưởng tới project:** Ràng buộc trình tự PHASE 2 → 3 → 4.
- **Artifact:** `docs/00-pham-vi-du-an.md` §11 nguyên tắc 2, §12 mục 5; `plans/.../plan.md` PHASE 2, PHASE 4
- **Nguồn phê chuẩn:** Owner Decision STEP 0.6 (2026-09-26) §6
- **Các phase bị ảnh hưởng:** 2, 3, 4

## DEC-029 — Tiền xử lý fit bên trong từng fold-train

- **Ngày:** 2026-09-25
- **Trạng thái:** [OWNER-CHỐT]
- **PHASE/STEP liên quan:** PHASE 3
- **Bối cảnh:** Fit imputer/scaler/encoder trên toàn Development rồi mới chia fold là rò rỉ.
- **Quyết định:** Pipeline tiền xử lý fit **bên trong từng fold-train**, không fit trên toàn Development.
- **Các phương án đã cân nhắc:** Không được ghi nhận trong artifact hiện có.
- **Lý do chọn:** Chặn rò rỉ giữa các fold.
- **Ảnh hưởng tới project:** Chi phí tính toán cao hơn, đổi lại kết quả CV không bị thổi phồng.
- **Artifact:** `docs/00-pham-vi-du-an.md` §11 nguyên tắc 6; `plans/.../plan.md` PHASE 3
- **Nguồn phê chuẩn:** Owner Decision STEP 0.6 (2026-09-26) §6
- **Các phase bị ảnh hưởng:** 3

## DEC-030 — Cổng điều tra rò rỉ khi AUC cao bất thường

- **Ngày:** 2026-09-25
- **Trạng thái:** [OWNER-CHỐT] nguyên tắc; ngưỡng cụ thể [CHƯA CHỐT]
- **PHASE/STEP liên quan:** PHASE 3
- **Bối cảnh:** Dự án `Downloads/credit_scoring` đặt quy tắc: trên phạm vi 4 bảng, AUC vượt 0,80 gần như chắc chắn là dấu hiệu nhãn lọt vào feature set.
- **Quyết định:** Giữ nguyên tắc **"AUC cao bất thường phải điều tra rò rỉ trước khi ghi nhận là thành công"**. Ngưỡng cụ thể cho phạm vi 7 bảng chưa chốt.
- **Các phương án đã cân nhắc:** Chép nguyên ngưỡng 0,80 của dự án cũ.
- **Lý do chọn:** Phạm vi dữ liệu đã đổi từ 4 lên 7 bảng nên ngưỡng cũ không còn áp dụng trực tiếp. Nguyên tắc thì giữ, con số thì phải xác định lại.
- **Ảnh hưởng tới project:** Ngưỡng cảnh báo cụ thể nằm ở mục Chưa chốt. Owner chốt ngày 2026-09-26:
  ngưỡng này được xác định ở **PHASE 2** sau khi có baseline thực nghiệm và bằng chứng chất lượng dữ liệu
  — **không phải PHASE 3** như ghi nhận ban đầu.
- **Artifact:** `docs/00-pham-vi-du-an.md` §11 nguyên tắc 11; `plans/.../plan.md` PHASE 3 "Cổng an toàn rò rỉ"
- **Nguồn phê chuẩn:** Owner Decision STEP 0.6 (2026-09-26) §6
- **Các phase bị ảnh hưởng:** 3

## DEC-031 — Bắt buộc hiệu chuẩn xác suất

- **Ngày:** 2026-09-25
- **Trạng thái:** [OWNER-CHỐT] yêu cầu; phương pháp và ngưỡng [CHƯA CHỐT]
- **PHASE/STEP liên quan:** PHASE 4
- **Bối cảnh:** Credit Score và hạn mức suy **trực tiếp** từ xác suất dự đoán, nên xác suất sai hiệu chuẩn là lỗi nghiêm trọng dù thứ hạng vẫn đúng.
- **Quyết định:** Hiệu chuẩn xác suất là bước bắt buộc của PHASE 4. Model cuối phải đạt ngưỡng hiệu chuẩn, **không chỉ đạt ngưỡng phân biệt**.
- **Các phương án đã cân nhắc:** Bỏ qua hiệu chuẩn như dự án `credit-scoring-project` đã làm.
- **Lý do chọn:** Không có hiệu chuẩn thì toàn bộ tầng nghiệp vụ PHASE 6 đứng trên nền không đáng tin.
- **Ảnh hưởng tới project:** **Phương pháp hiệu chuẩn và ngưỡng chấp nhận đều chưa chốt.** Owner chốt
  ngày 2026-09-26: cả hai được quyết ở **PHASE 4 dựa trên đánh giá thực nghiệm**. Không tự chọn Platt
  hay Isotonic trước thời điểm đó.
- **Artifact:** `docs/00-pham-vi-du-an.md` §2 năng lực 2, §7; `plans/.../plan.md` PHASE 4 tiêu chí hoàn thành
- **Nguồn phê chuẩn:** Owner Decision STEP 0.6 (2026-09-26) §7
- **Các phase bị ảnh hưởng:** 4, 6

---

# Nhóm G — Giải thích mô hình

## DEC-032 — Giải thích model sau khi đã chọn và hiệu chuẩn

- **Ngày:** 2026-09-25
- **Trạng thái:** [HỆ QUẢ] của DEC-003 [OWNER-CHỐT]
- **PHASE/STEP liên quan:** PHASE 5
- **Bối cảnh:** Ở lộ trình tham chiếu và ở cả hai dự án cũ, SHAP được làm trước khi có hiệu chuẩn.
- **Quyết định:** PHASE 5 (giải thích) đặt **sau** PHASE 4 (đánh giá và hiệu chuẩn).
- **Các phương án đã cân nhắc:** Giữ SHAP ở vị trí Phase 4 như lộ trình tham chiếu.
- **Lý do chọn:** Trích nguyên văn plan: "Chỉ giải thích model đã được chọn và hiệu chuẩn, không giải thích model còn chưa chốt." Giải thích một model chưa hiệu chuẩn nghĩa là mô tả một xác suất không đáng tin.
- **Ảnh hưởng tới project:** Sửa một lỗi thứ tự có ở cả hai dự án cũ.
- **Artifact:** `plans/.../plan.md` mục "Điểm khác so với lộ trình tham chiếu"
- **Nguồn phê chuẩn:** hệ quả, không phải quyết định độc lập
- **Các phase bị ảnh hưởng:** 4, 5

## DEC-033 — Đối chiếu SHAP với thẻ điểm WOE

- **Ngày:** 2026-09-25
- **Trạng thái:** [OWNER-CHỐT]
- **PHASE/STEP liên quan:** PHASE 5
- **Bối cảnh:** Dự án có cả model phi tuyến (giải thích hậu kiểm bằng SHAP) lẫn thẻ điểm tuyến tính (minh bạch từ thiết kế).
- **Quyết định:** PHASE 5 có một mục đối chiếu hai cách giải thích này.
- **Các phương án đã cân nhắc:** Chỉ làm SHAP.
- **Lý do chọn:** So sánh **giải thích hậu kiểm** với **minh bạch từ thiết kế** là câu hỏi do chính tài liệu ngành đặt ra, và là điểm mạnh riêng của đồ án.
- **Ảnh hưởng tới project:** Ràng buộc phải giữ LR+WOE trong danh sách model (DEC-020).
- **Artifact:** `plans/.../plan.md` PHASE 5
- **Nguồn phê chuẩn:** Owner Decision STEP 0.6 (2026-09-26) §7
- **Các phase bị ảnh hưởng:** 3, 5

---

# Nhóm H — Tầng nghiệp vụ

## DEC-034 — Phương pháp tính điểm theo chuẩn ngành

- **Ngày:** 2026-09-25
- **Trạng thái:** [OWNER-CHỐT] phương pháp; tham số [CHƯA CHỐT]
- **PHASE/STEP liên quan:** PHASE 6
- **Bối cảnh:** Dự án `credit-scoring-project` dùng công thức tự chế `Score = A − B·raw_margin`. Dự án `Downloads/credit_scoring` dùng log-odds với PDO và điểm neo.
- **Quyết định:** Dùng **log-odds scorecard với PDO và điểm neo** — phương pháp chuẩn của ngành.
- **Các phương án đã cân nhắc:** Giữ công thức tự chế `A − B·raw_margin` của dự án cũ.
- **Lý do chọn:** Trích nguyên văn plan: "phương pháp chuẩn ngành, trích dẫn được và bảo vệ trước hội đồng dễ hơn."
- **Ảnh hưởng tới project:** **Giá trị PDO, điểm neo, tỷ lệ odds neo và dải điểm chưa được chốt** — xem mục Chưa chốt. Xem thêm mục [Dải điểm 300–850](#dải-điểm-300850--đã-được-owner-chốt).
- **Artifact:** `plans/.../plan.md` PHASE 6
- **Nguồn phê chuẩn:** Owner Decision STEP 0.6 (2026-09-26) §7
- **Các phase bị ảnh hưởng:** 6

## DEC-035 — Cổng nghiệm thu bad rate đơn điệu theo bậc

- **Ngày:** 2026-09-25
- **Trạng thái:** [OWNER-CHỐT]
- **PHASE/STEP liên quan:** PHASE 6
- **Bối cảnh:** Một thang điểm rủi ro chỉ có nghĩa nếu tỷ lệ vỡ nợ thực tế giảm đều theo bậc điểm.
- **Quyết định:** Bad rate phải giảm **đơn điệu** theo bậc điểm. Không đơn điệu nghĩa là thiết kế bậc sai, **phải làm lại, không được bỏ qua**.
- **Các phương án đã cân nhắc:** Không được ghi nhận trong artifact hiện có — cơ chế kiểm tra này lấy từ `Downloads/credit_scoring`, nơi `score_bands.json` có trường `bad_rate_monotone`.
- **Lý do chọn:** Đây là kiểm tra nghiệp vụ, không phải kiểm tra thống kê.
- **Ảnh hưởng tới project:** Số bậc rủi ro chưa chốt. Owner chốt ngày 2026-09-26: số bậc được quyết ở
  **PHASE 6 sau khi có phân bố PD và điểm**, và sau khi kiểm tra đơn điệu bad rate.
- **Artifact:** `plans/.../plan.md` PHASE 6 tiêu chí hoàn thành
- **Nguồn phê chuẩn:** Owner Decision STEP 0.6 (2026-09-26) §6
- **Các phase bị ảnh hưởng:** 6

## DEC-036 — What-if dùng chung module scoring

- **Ngày:** 2026-09-25
- **Trạng thái:** [HỆ QUẢ] của DEC-015 [OWNER-CHỐT]
- **PHASE/STEP liên quan:** PHASE 7
- **Bối cảnh:** What-if tính lại điểm, bậc và hạn mức cho một kịch bản giả định.
- **Quyết định:** What-if và tính toán gốc dùng **chung một** module `src/scoring/`, không có logic sao chép.
- **Các phương án đã cân nhắc:** Không được ghi nhận trong artifact hiện có.
- **Lý do chọn:** Hệ quả trực tiếp của DEC-015.
- **Ảnh hưởng tới project:** **Trường được sửa, dải hợp lệ cứng, dải cảnh báo và quy tắc từ chối chưa được chốt** — xem mục Chưa chốt.
- **Artifact:** `plans/.../plan.md` PHASE 7 tiêu chí hoàn thành
- **Nguồn phê chuẩn:** hệ quả, không phải quyết định độc lập
- **Các phase bị ảnh hưởng:** 6, 7

---

# Nhóm I — Tầng phục vụ

## DEC-037 — Test oracle độc lập với API

- **Ngày:** 2026-09-25
- **Trạng thái:** [OWNER-CHỐT]
- **PHASE/STEP liên quan:** PHASE 8
- **Bối cảnh:** Nếu test API tự tính giá trị kỳ vọng bằng chính API thì không bắt được lỗi lệch giữa API và pipeline.
- **Quyết định:** Bộ test oracle tính giá trị kỳ vọng **offline, không qua API**. PHASE 8 phải chứng minh API và pipeline offline cho kết quả trùng khớp trên bộ hồ sơ kiểm chứng.
- **Các phương án đã cân nhắc:** Không được ghi nhận trong artifact hiện có — cơ chế này lấy từ dự án `credit-scoring-project`.
- **Lý do chọn:** Bắt được lỗi khi API và pipeline lệch nhau.
- **Ảnh hưởng tới project:** Ràng buộc thiết kế PHASE 8.
- **Artifact:** `plans/.../plan.md` PHASE 8
- **Nguồn phê chuẩn:** Owner Decision STEP 0.6 (2026-09-26) §6
- **Các phase bị ảnh hưởng:** 8, 10

## DEC-038 — Frontend không chứa logic nghiệp vụ

- **Ngày:** 2026-09-25
- **Trạng thái:** [OWNER-CHỐT]
- **PHASE/STEP liên quan:** PHASE 9
- **Bối cảnh:** Logic nghiệp vụ nằm hai nơi là chắc chắn lệch nhau.
- **Quyết định:** Frontend không tính điểm, không tính hạn mức, không suy ra bậc rủi ro. Mọi giá trị nghiệp vụ đến từ API. Không hiển thị stack trace, URL nội bộ hay chi tiết kỹ thuật cho người dùng.
- **Các phương án đã cân nhắc:** Không được ghi nhận trong artifact hiện có.
- **Lý do chọn:** Giữ một nguồn chân lý duy nhất cho logic nghiệp vụ.
- **Ảnh hưởng tới project:** Ràng buộc thiết kế PHASE 9.
- **Artifact:** `docs/00-pham-vi-du-an.md` §12 mục 6; `plans/.../plan.md` PHASE 9 tiêu chí hoàn thành
- **Nguồn phê chuẩn:** Owner Decision STEP 0.6 (2026-09-26) §6
- **Các phase bị ảnh hưởng:** 9

---

# Nhóm J — Công bằng và báo cáo

## DEC-039 — `CODE_GENDER` tách riêng cho fairness audit

- **Ngày:** 2026-09-25
- **Trạng thái:** [OWNER-CHỐT]
- **PHASE/STEP liên quan:** PHASE 2, PHASE 11
- **Bối cảnh:** Cả hai dự án cũ đều chuẩn bị dữ liệu giới tính cho việc kiểm tra công bằng nhưng chưa bao giờ thực hiện kiểm tra.
- **Quyết định:** Owner chốt **không đưa `CODE_GENDER` vào feature set dùng để huấn luyện mô hình**.
  Biến được giữ riêng để phục vụ fairness audit ở PHASE 11.
- **Các phương án đã cân nhắc:** Đưa vào feature set như một biến dự báo.
- **Lý do chọn:** Theo Owner: không sử dụng `CODE_GENDER` trực tiếp làm biến đầu vào cho mô hình chấm điểm,
  đồng thời vẫn giữ biến để đánh giá fairness hậu kiểm. Owner nêu rõ **không bổ sung tuyên bố pháp lý nào
  ngoài phạm vi quyết định này**.
- **Ảnh hưởng tới project:** PHASE 11 có dữ liệu để chạy audit thật, không chỉ chuẩn bị rồi bỏ.
- **Artifact:** `docs/00-pham-vi-du-an.md` §12 mục 9; `src/config.py` (`FAIRNESS_ONLY_COLUMNS`); `plans/.../plan.md` PHASE 2, PHASE 11
- **Nguồn phê chuẩn:** Owner Decision STEP 0.6 (2026-09-26) §5
- **Các phase bị ảnh hưởng:** 2, 3, 11

## DEC-040 — Tuyên bố giới hạn mô phỏng

- **Ngày:** 2026-09-25
- **Trạng thái:** [OWNER-CHỐT]
- **PHASE/STEP liên quan:** Toàn bộ
- **Bối cảnh:** Credit Score 300–850 dễ bị hiểu nhầm là FICO Score.
- **Quyết định:** Credit Score và hạn mức luôn được gọi là **mô phỏng**. Không gọi là FICO Score, không mô tả như điểm tín dụng hay chính sách tín dụng chính thức của bất kỳ tổ chức nào. Hệ thống không dùng để ra quyết định tín dụng thật. Tuyên bố này phải xuất hiện ở `README.md`, model card, giao diện người dùng và báo cáo tốt nghiệp.
- **Các phương án đã cân nhắc:** Không được ghi nhận trong artifact hiện có.
- **Lý do chọn:** Tránh hiểu nhầm về bản chất sản phẩm.
- **Ảnh hưởng tới project:** Ràng buộc câu chữ ở mọi tầng hiển thị.
- **Artifact:** `docs/00-pham-vi-du-an.md` §14; `README.md`
- **Nguồn phê chuẩn:** Owner Decision STEP 0.6 (2026-09-26) §6
- **Các phase bị ảnh hưởng:** Toàn bộ

---

# Nhóm K — Bổ sung sau review STEP 0.6

Ba quyết định dưới đây được Owner đưa ra ngày 2026-09-26, sau khi review 40 DEC đầu tiên.
Nhật ký này ghi thêm chứ không sửa các mục cũ.

## DEC-041 — Tách dữ liệu 20/80 và 5-fold Stratified CV

- **Ngày:** 2026-09-26
- **Trạng thái:** [OWNER-CHỐT]
- **PHASE/STEP liên quan:** PHASE 2, 3, 4
- **Bối cảnh:** DEC-028 đã chốt nguyên tắc niêm phong Holdout nhưng chưa có tỷ lệ tách và số fold.
- **Quyết định:** **20 % Holdout độc lập · 80 % Development · 5-fold Stratified Cross-Validation trên
  Development.** Holdout được niêm phong trong PHASE 2 và PHASE 3, **mở đúng một lần ở PHASE 4**.
  Holdout **không được dùng** cho tinh chỉnh siêu tham số hay chọn model trước PHASE 4.
- **Các phương án đã cân nhắc:** Không được ghi nhận trong artifact hiện có.
- **Lý do chọn:** Không được ghi nhận trong artifact hiện có — Owner không nêu lý do.
- **Ảnh hưởng tới project:** Gỡ mục 1 khỏi danh sách Chưa chốt. `src/config.py` hiện vẫn liệt kê
  `HOLDOUT_RATIO` và `N_FOLDS` trong khối chưa chốt — **cần cập nhật ở một lượt riêng**, lượt này
  không được sửa `src/`.
- **Artifact:** Chưa có artifact mã nguồn. Quyết định mới chỉ tồn tại trong nhật ký này.
- **Nguồn phê chuẩn:** Owner Additional Decisions sau review STEP 0.6 (2026-09-26) §1
- **Các phase bị ảnh hưởng:** 2, 3, 4

## DEC-042 — Ngân sách tinh chỉnh siêu tham số

- **Ngày:** 2026-09-26
- **Trạng thái:** [OWNER-CHỐT]
- **PHASE/STEP liên quan:** PHASE 3
- **Bối cảnh:** DEC-020 chốt 5 model nhưng chưa có ngân sách tinh chỉnh. Lộ trình mới nhắc Optuna như
  công cụ dự kiến, chưa phải quyết định.
- **Quyết định:** Dùng **Optuna**. Ngân sách tối đa **50 trial cho mỗi model**. Tinh chỉnh **chỉ trên
  Development**. **Không dùng Holdout** trong tinh chỉnh.
- **Các phương án đã cân nhắc:** Không được ghi nhận trong artifact hiện có.
- **Lý do chọn:** Không được ghi nhận trong artifact hiện có — Owner không nêu lý do.
- **Ảnh hưởng tới project:** Gỡ mục 3 khỏi danh sách Chưa chốt. Với 5 model, trần là 250 trial;
  khối lượng này còn nhân thêm nếu ablation (DEC-027) cũng cần tinh chỉnh — điểm đó chưa được quyết.
- **Artifact:** Chưa có artifact mã nguồn.
- **Nguồn phê chuẩn:** Owner Additional Decisions sau review STEP 0.6 (2026-09-26) §2
- **Các phase bị ảnh hưởng:** 3

## DEC-043 — Không tự điền giá trị chưa chốt

- **Ngày:** 2026-09-26
- **Trạng thái:** [OWNER-CHỐT]
- **PHASE/STEP liên quan:** Toàn bộ
- **Bối cảnh:** Rủi ro thường gặp: cần một con số để chạy thử nên tự điền tạm, rồi con số tạm đó ở lại
  vĩnh viễn mà không ai nhớ nó chưa từng được quyết.
- **Quyết định:** Các thông số mang nhãn **[CHƯA CHỐT] không được tự suy ra hoặc tự điền chỉ vì cần một
  giá trị để chạy thử.** Chúng chỉ được quyết tại PHASE được chỉ định, hoặc khi Owner có quyết định mới.
- **Các phương án đã cân nhắc:** Không được ghi nhận trong artifact hiện có.
- **Lý do chọn:** Owner nêu trực tiếp thành một mục quyết định riêng.
- **Ảnh hưởng tới project:** Ràng buộc mọi PHASE. Khi cần một giá trị để triển khai, phải dừng và hỏi
  Owner thay vì chọn tạm.
- **Artifact:** Nhật ký này.
- **Nguồn phê chuẩn:** Owner Additional Decisions sau review STEP 0.6 (2026-09-26) §12
- **Các phase bị ảnh hưởng:** Toàn bộ

## DEC-044 — Giao thức tinh chỉnh cho ablation

- **Ngày:** 2026-09-26
- **Trạng thái:** [OWNER-CHỐT]
- **PHASE/STEP liên quan:** PHASE 3
- **Bối cảnh:** DEC-042 chốt ngân sách 50 trial mỗi model; DEC-027 chốt bốn cấu hình ablation. Chưa rõ
  mỗi cấu hình ablation có được tinh chỉnh riêng hay không — chênh lệch khối lượng là 250 so với 1.000 trial.
- **Quyết định:** **Không** chạy Optuna riêng cho từng cấu hình ablation. Mỗi model được tinh chỉnh bằng
  Optuna **trên cấu hình đầy đủ 7 bảng** theo giao thức chính. Sau khi có bộ siêu tham số tối ưu của model
  đó, **giữ nguyên bộ siêu tham số này** khi chạy bốn cấu hình ablation đã định nghĩa ở
  [DEC-027](#dec-027--ablation-4-bảng--7-bảng). Không định nghĩa lại bốn cấu hình đó.
- **Các phương án đã cân nhắc:** Tinh chỉnh riêng cho từng cấu hình ablation.
- **Lý do chọn:** Theo Owner: giữ giao thức siêu tham số nhất quán để so sánh được tác động của các nhóm
  dữ liệu và feature.
- **Ảnh hưởng tới project:** Trần tinh chỉnh giữ nguyên 50 trial mỗi model. **Chênh lệch ablation không
  được diễn giải như kết luận nhân quả** — Owner nêu rõ ràng buộc này.
- **Artifact:** Chưa có artifact mã nguồn. DEC-027 vẫn là nguồn chân lý cho bốn cấu hình.
- **Nguồn phê chuẩn:** Owner Decisions sau STEP 0.6 (2026-09-26) — DEC-044
- **Các phase bị ảnh hưởng:** 3, 4

## DEC-045 — Random seed chính thức

- **Ngày:** 2026-09-26
- **Trạng thái:** [OWNER-CHỐT]
- **PHASE/STEP liên quan:** Toàn bộ
- **Bối cảnh:** `src/config.py` đã khai báo `SEED = 42` từ STEP 0.2, nhưng đó là lựa chọn của người thực
  hiện, chưa có quyết định của Owner.
- **Quyết định:** Random seed chính thức của dự án là **42**. Mọi thành phần ngẫu nhiên có hỗ trợ seed phải
  dùng seed 42, hoặc một giá trị dẫn xuất được quy định rõ từ seed 42. Áp dụng nhất quán cho tách dữ liệu,
  cross-validation và các model hoặc optimizer có yếu tố ngẫu nhiên. **Không tự tạo nhiều seed khác nhau
  giữa các model** nếu không có quyết định riêng của Owner.
- **Các phương án đã cân nhắc:** Không được ghi nhận trong artifact hiện có.
- **Lý do chọn:** Đây là quyết định về khả năng tái lập. Owner nêu rõ: **không được diễn giải seed 42 là
  seed "tối ưu"**.
- **Ảnh hưởng tới project:** Giá trị `SEED = 42` đang có trong `src/config.py` nay có cơ sở là quyết định
  của Owner thay vì lựa chọn của người thực hiện. Không cần sửa mã nguồn.
- **Artifact:** `src/config.py` dòng 16
- **Nguồn phê chuẩn:** Owner Decisions sau STEP 0.6 (2026-09-26) — DEC-045
- **Các phase bị ảnh hưởng:** Toàn bộ

## DEC-046 — Hàm mục tiêu của Optuna

- **Ngày:** 2026-09-26
- **Trạng thái:** [OWNER-CHỐT]
- **PHASE/STEP liên quan:** PHASE 3
- **Bối cảnh:** DEC-042 chốt công cụ và ngân sách tinh chỉnh nhưng chưa chốt tối ưu theo đại lượng nào.
- **Quyết định:** Hàm mục tiêu của Optuna là **ROC-AUC trung bình trên 5-fold Stratified CV của
  Development**, và Optuna **cực đại hóa** đại lượng này. **Holdout tuyệt đối không được dùng** trong hàm
  mục tiêu.
- **Các phương án đã cân nhắc:** Không được ghi nhận trong artifact hiện có.
- **Lý do chọn:** Không được ghi nhận trong artifact hiện có — Owner không nêu lý do.
- **Ảnh hưởng tới project:** **Ràng buộc quan trọng:** ROC-AUC ở đây **chỉ là hàm mục tiêu để tinh chỉnh
  siêu tham số**. Nó **không phải** tiêu chí duy nhất để chọn model cuối. **Không được viết rằng model có
  ROC-AUC cao nhất mặc định là model cuối.** Model cuối vẫn được chọn ở PHASE 4 theo khung đánh giá đa
  tiêu chí đã chốt — xem [DEC-023](#dec-023--không-chọn-trước-model-chính-thức) và
  [DEC-025](#dec-025--khung-đánh-giá-lessmann-ba-nhóm-chỉ-số).
- **Artifact:** Chưa có artifact mã nguồn.
- **Nguồn phê chuẩn:** Owner Decisions sau STEP 0.6 (2026-09-26) — DEC-046
- **Các phase bị ảnh hưởng:** 3, 4

## DEC-047 — Thang hiển thị 300–850 khác với dải điểm thực tế

- **Ngày:** 2026-09-26
- **Trạng thái:** [OWNER-CHỐT]
- **PHASE/STEP liên quan:** PHASE 6
- **Bối cảnh:** Owner đã chốt thang đích 300–850 nhưng hai khái niệm dễ bị lẫn: **thang hiển thị** mà sản
  phẩm trình bày, và **dải điểm thực tế** mà model sinh ra sau biến đổi. Tên hằng số `SCORE_MIN` /
  `SCORE_MAX` không phân biệt được hai thứ đó.
- **Quyết định:** Thang đích và thang hiển thị của Credit Score là **300–850**; 300 và 850 là **giới hạn
  của thang hiển thị**. Quyết định này **không được diễn giải** thành điểm nhỏ nhất và lớn nhất mà model
  thực sự sinh ra. **Dải điểm thực tế vẫn [CHƯA CHỐT]**, quyết ở PHASE 6 sau khi có bằng chứng thực nghiệm.
  Nếu triển khai cần hằng số riêng cho thang hiển thị, phải dùng tên rõ nghĩa:
  `SCORE_DISPLAY_MIN = 300` và `SCORE_DISPLAY_MAX = 850`.
  **Không dùng `SCORE_MIN` / `SCORE_MAX`** để ngầm ám chỉ rằng dải điểm thực tế đã được quyết.
- **Các phương án đã cân nhắc:** Không được ghi nhận trong artifact hiện có.
- **Lý do chọn:** Tránh một hiểu nhầm có hậu quả thật: nếu code khóa dải thực tế bằng 300–850 thì mọi điểm
  vượt biên sẽ bị cắt mà không ai nhận ra đó là một quyết định chưa từng được đưa ra.
- **Ảnh hưởng tới project:** Kiểm tra ngày 2026-09-26 cho thấy `SCORE_MIN` và `SCORE_MAX` **chưa từng là
  hằng số** — chúng chỉ xuất hiện một lần trong dòng chú thích liệt kê hằng số sẽ thêm ở PHASE 6, không
  được định nghĩa và không được dùng ở đâu. Vì vậy **không có gì để đổi tên**, và
  `SCORE_DISPLAY_MIN` / `SCORE_DISPLAY_MAX` **chưa được thêm vào** vì chưa có triển khai nào cần tới.
- **Artifact:** `src/config.py` khối "Chưa chốt" — xem mục [ĐÃ GIẢI QUYẾT](#đã-giải-quyết--cách-ghi-score_min--score_max-trong-srcconfigpy) ở cuối nhật ký, giải quyết bởi DEC-048.
- **Nguồn phê chuẩn:** Owner Decision DEC-047 (2026-09-26)
- **Các phase bị ảnh hưởng:** 6, 9

## DEC-048 — Cách ghi dải điểm thực tế trong danh sách chưa chốt

- **Ngày:** 2026-09-26
- **Trạng thái:** [OWNER-CHỐT]
- **PHASE/STEP liên quan:** PHASE 6
- **Bối cảnh:** Audit ở STEP 0.7 cho thấy `SCORE_MIN` và `SCORE_MAX` xuất hiện **đúng một lần** trong toàn
  dự án, tại một dòng chú thích ở `src/config.py`. Chúng **không phải hằng số runtime**: không có phép gán,
  không được import, không file nào dùng. Việc để hai tên này trong danh sách chưa chốt khiến câu chú thích
  có thể đọc thành "cả thang hiển thị cũng chưa quyết" — trái với DEC-047.
- **Quyết định:** Trong danh sách [CHƯA CHỐT] của PHASE 6, **không dùng tên dự kiến `SCORE_MIN` /
  `SCORE_MAX`** để biểu diễn nội dung chưa chốt. Thay bằng cụm ngữ nghĩa rõ ràng **"dải điểm thực tế đạt
  được"**. Không thêm `SCORE_DISPLAY_MIN`, không thêm `SCORE_DISPLAY_MAX`, không tạo `SCORE_MIN`, không tạo
  `SCORE_MAX`, không chốt giá trị số nào cho dải điểm thực tế.
- **Các phương án đã cân nhắc:** (a) thay bằng cụm ngữ nghĩa rõ ràng; (b) giữ nguyên chú thích; (c) thêm
  `SCORE_DISPLAY_MIN = 300` và `SCORE_DISPLAY_MAX = 850` vào config ngay. Owner chọn **(a)**.
- **Lý do chọn:** Sáu căn cứ Owner nêu: hai tên đã được audit toàn dự án · không phải hằng số runtime ·
  chỉ xuất hiện một lần trong chú thích · không có phép gán · không có import · không file nào dùng.
- **Ảnh hưởng tới project:** Chỉ đổi câu chữ trong một dòng chú thích của `src/config.py`.
  **Không thay đổi hành vi runtime.** Không thêm hằng số nào. Giải quyết mục
  [ĐÃ GIẢI QUYẾT](#đã-giải-quyết--cách-ghi-score_min--score_max-trong-srcconfigpy) ở cuối nhật ký.
- **Artifact:** `src/config.py` khối "Chưa chốt", dòng PHASE 6
- **Nguồn phê chuẩn:** Owner Decision DEC-048 (2026-09-26)
- **Các phase bị ảnh hưởng:** 6

---

# Nhóm L — PHASE 2: dữ liệu, niêm phong và hợp đồng feature

Owner mở lại sổ quyết định cho PHASE 2 ngày 2026-10-01 (OD-P2-8). Chỉ các quyết định thực chất về quản
trị, phương pháp, kiến trúc, tái lập hoặc ràng buộc xuyên STEP được ghi ở đây; chi tiết triển khai nằm
trong hợp đồng và plan thực thi của từng STEP.

## DEC-049 — N2 chạy trước khi tách Holdout

- **Ngày:** 2026-10-01
- **Trạng thái:** [OWNER-CHỐT]
- **PHASE/STEP liên quan:** PHASE 2 / STEP 2.1, 2.2
- **Bối cảnh:** N2 — phép so sánh cấu trúc các dòng của `application_train` — được STEP 1.7 ghi là
  PENDING / DEFERRED và chưa từng chạy. Nếu có dòng trùng, đơn vị tách Holdout có thể bị ảnh hưởng.
- **Quyết định:** N2 chạy ở STEP 2.1, **trước** khi tách Development/Holdout. Một nhóm N2 là các dòng có
  cùng giá trị ở mọi cột trừ `SK_ID_CURR` và `TARGET`; giá trị thiếu ở cùng một cột được coi là cùng
  trạng thái. N2 không dùng `TARGET` và không suy ra rằng các dòng trùng thuộc cùng một người. **Mọi nhóm có
  từ 2 dòng trở lên** đều phải ghi bằng chứng và trình Owner trước khi các STEP phụ thuộc tiếp tục; không
  tự loại trùng, không bỏ dòng, không sửa dữ liệu thô, không đặt ngưỡng nào khác.
- **Các phương án đã cân nhắc:** chạy N2 trước khi tách; hoãn N2 và ghi giới hạn. Owner chọn chạy trước.
- **Lý do chọn:** Một phát hiện về dòng trùng chỉ còn xử lý được nếu nó có trước khi Holdout bị niêm phong.
- **Ảnh hưởng tới project:** STEP 2.2 chỉ bắt đầu khi N2 đã chạy và mọi phát hiện đã được Owner xem xét.
- **Artifact:** `plans/260925-roadmap-phase-0-10/execution-plan-phase-2.md`;
  `plans/260925-roadmap-phase-0-10/execution-contract-step-2-1.md`
- **Nguồn phê chuẩn:** Owner Decision OD-P2-3 (2026-10-01)
- **Các phase bị ảnh hưởng:** 2

---

## DEC-050 — Tách Development/Holdout theo `SK_ID_CURR`

- **Ngày:** 2026-10-01
- **Trạng thái:** [OWNER-CHỐT]
- **PHASE/STEP liên quan:** PHASE 2 / STEP 2.2; PHASE 3, 4
- **Bối cảnh:** STEP 1.7 ghi việc nối cùng một người qua nhiều `SK_ID_CURR` là NOT_TESTABLE; PHASE 1
  Entry Contract cấm suy ra hai `SK_ID_CURR` là cùng một người (PEC-C-08).
- **Quyết định:** Tách 80/20 theo `SK_ID_CURR`, seed 42 (DEC-041, DEC-045). Hợp đồng và báo cáo phải ghi
  nguyên văn giới hạn: *"Different `SK_ID_CURR` values cannot be assumed to represent different real-world
  persons beyond what the available dataset evidence can establish; same-person leakage across `SK_ID_CURR`
  is not claimed to be solved."*
- **Các phương án đã cân nhắc:** Không được ghi nhận trong artifact hiện có — Owner chọn trực tiếp đơn vị
  `SK_ID_CURR`.
- **Lý do chọn:** Dữ liệu không có bằng chứng nào xác lập danh tính người vượt ra ngoài `SK_ID_CURR`.
- **Ảnh hưởng tới project:** Giới hạn này đi theo kết quả đánh giá ở PHASE 4 và báo cáo ở PHASE 11.
- **Artifact:** `plans/260925-roadmap-phase-0-10/execution-plan-phase-2.md`
- **Nguồn phê chuẩn:** Owner Decision OD-P2-4 (2026-10-01)
- **Các phase bị ảnh hưởng:** 2, 3, 4, 11

---

## DEC-051 — Cơ chế niêm phong Holdout

- **Ngày:** 2026-10-01
- **Trạng thái:** [OWNER-CHỐT]
- **PHASE/STEP liên quan:** PHASE 2 / STEP 2.2, 2.3–2.8; PHASE 3, 4
- **Bối cảnh:** DEC-028 chốt nguyên tắc niêm phong nhưng chưa có cơ chế cưỡng chế (CF-H-7.r2).
- **Quyết định:** Holdout được **tách vật lý** khỏi Development, có SHA-256, chỉ đọc được qua một loader có
  chặn và một thao tác mở tường minh, và mọi lần mở được ghi vào nhật ký mở niêm phong đã commit tại
  `docs/evidence/09-holdout-seal/unlock_log.json` (trạng thái ban đầu `unlock_count = 0`, không có sự
  kiện). Holdout **không được mở** trong PHASE 2 và PHASE 3, và mở đúng một lần ở PHASE 4.
  `data/processed/feature_table.parquet` chỉ chứa Development; bảng feature của Holdout là một file riêng
  được niêm phong. Mọi thống kê dùng để ra quyết định trong PHASE 2 tính trên Development; chỉ phép kiểm
  toàn vẹn dữ liệu thô được đọc toàn bộ dữ liệu.
- **Các phương án đã cân nhắc:** file Holdout tách vật lý; bảng chung kèm cờ phân vùng. Owner chọn tách vật lý.
- **Lý do chọn:** Một cờ logic không chứng minh được rằng Holdout chưa bị đọc; tách vật lý cộng nhật ký thì có.
- **Ảnh hưởng tới project:** Ràng buộc mọi STEP của PHASE 2 và toàn bộ PHASE 3; PHASE 4 là nơi duy nhất mở.
- **Artifact:** `plans/260925-roadmap-phase-0-10/execution-plan-phase-2.md`
- **Nguồn phê chuẩn:** Owner Decision OD-P2-5 (2026-10-01)
- **Các phase bị ảnh hưởng:** 2, 3, 4

---

## DEC-052 — Schema dòng nguồn gốc của hợp đồng feature

- **Ngày:** 2026-10-01
- **Trạng thái:** [OWNER-CHỐT]
- **PHASE/STEP liên quan:** PHASE 2 / STEP 2.3–2.8; PHASE 3, 7, 8
- **Bối cảnh:** DEC-017 chốt hợp đồng feature là nguồn chân lý; DEC-027 cần biết mỗi feature đến từ bảng
  nào; PHASE 7 cần dựng lại đường đi từ trường gốc tới feature.
- **Quyết định:** Mỗi feature trong hợp đồng có 14 trường: `name`, `order`, `dtype`, `categories`, `kind`,
  `source_tables`, `source_columns`, `transform_ref`, `grain_path`, `ablation_groups`, `leakage`,
  `missing_semantics`, `is_raw_input`, `derived_from`. **Không có `whatif_editable`**; danh sách trường được
  sửa trong What-if vẫn thuộc [CHƯA CHỐT] số 8, quyết ở PHASE 7.
- **Các phương án đã cân nhắc:** Không được ghi nhận trong artifact hiện có.
- **Lý do chọn:** Đủ để PHASE 7 dựng lại đường trường gốc → feature phái sinh → feature của model mà không
  chốt sớm trường nào được sửa.
- **Ảnh hưởng tới project:** Mọi STEP 2.3–2.7 ghi vào cùng schema; schema được duyệt ở STEP 2.3 trước khi
  2.4–2.6 bắt đầu.
- **Artifact:** `plans/260925-roadmap-phase-0-10/execution-plan-phase-2.md`
- **Nguồn phê chuẩn:** Owner Decision OD-P2-6 (2026-10-01)
- **Các phase bị ảnh hưởng:** 2, 3, 7, 8

---

## DEC-053 — Báo cáo PHASE 2 sinh từ evidence

- **Ngày:** 2026-10-01
- **Trạng thái:** [OWNER-CHỐT]
- **PHASE/STEP liên quan:** PHASE 2 / mọi STEP
- **Bối cảnh:** PHASE 1 đã dùng quy trình build → evidence → validate → report và chứng minh tái lập được.
- **Quyết định:** Mọi báo cáo của PHASE 2 được sinh từ evidence hoặc artifact; không gõ tay số đo. Mỗi con số
  truy được tới evidence và mang một trong ba nhãn xuất xứ REUSED / NEW / DERIVED.
- **Các phương án đã cân nhắc:** Không được ghi nhận trong artifact hiện có.
- **Lý do chọn:** Báo cáo tái lập được và kiểm được bằng validator.
- **Ảnh hưởng tới project:** Không đòi mọi script có cùng giao diện `build` / `validate`; mỗi STEP dùng điểm
  vào phù hợp.
- **Artifact:** `plans/260925-roadmap-phase-0-10/execution-plan-phase-2.md`
- **Nguồn phê chuẩn:** Owner Decision OD-P2-2 (2026-10-01)
- **Các phase bị ảnh hưởng:** 2

---

## DEC-054 — Ngưỡng cảnh báo rò rỉ chốt ở STEP 2.8

- **Ngày:** 2026-10-01
- **Trạng thái:** [OWNER-CHỐT]
- **PHASE/STEP liên quan:** PHASE 2 / STEP 2.8
- **Bối cảnh:** DEC-030 và `docs/00-pham-vi-du-an.md` §13 đặt việc chốt ngưỡng ở PHASE 2, còn một câu trong
  `plans/260925-roadmap-phase-0-10/plan.md` ghi "đầu PHASE 3" (CF-THRESHOLD).
- **Quyết định:** Mâu thuẫn được giải theo DEC-030: ngưỡng cảnh báo rò rỉ ([CHƯA CHỐT] số 1) được chốt ở
  **STEP 2.8**. Nếu cần một baseline thực nghiệm thì baseline chỉ dùng Development (OOF/CV), cấu hình cố
  định, không tinh chỉnh, không chọn model, không Holdout, không SHAP. Ngưỡng không trở thành tiêu chí chọn
  model ở PHASE 3.
- **Các phương án đã cân nhắc:** chốt ở PHASE 2 theo DEC-030; dời sang đầu PHASE 3. Owner chọn PHASE 2.
- **Lý do chọn:** DEC-030 là quyết định Owner đã ghi; câu trong `plan.md` là mâu thuẫn tài liệu.
- **Ảnh hưởng tới project:** Câu trong `plan.md` được đối chiếu lại bằng một thay đổi tài liệu riêng, có ghi
  vào nhật ký thực thi. Giá trị ngưỡng vẫn [CHƯA CHỐT] cho tới STEP 2.8.
- **Artifact:** `plans/260925-roadmap-phase-0-10/plan.md` PHASE 3; `plans/260925-roadmap-phase-0-10/nhat-ky-thuc-thi.md`
- **Nguồn phê chuẩn:** Owner Decision OD-P2-9 (2026-10-01)
- **Các phase bị ảnh hưởng:** 2, 3

---

## DEC-055 — Ranh giới truy cập Holdout trước PHASE 4

- **Ngày:** 2026-10-01
- **Trạng thái:** [OWNER-CHỐT]
- **PHASE/STEP liên quan:** PHASE 2 / STEP 2.2–2.8; PHASE 3
- **Bối cảnh:** DEC-051 ghi rằng chỉ phép kiểm toàn vẹn dữ liệu thô được đọc toàn bộ dữ liệu, trong khi phép
  tách phân tầng phải đọc `TARGET` của toàn bộ nguồn và STEP 2.3–2.7 phải xử lý các dòng Holdout để ghi
  artifact niêm phong.
- **Quyết định:** Trước PHASE 4, Holdout chỉ được truy cập theo ba loại:
  (a) **kiểm toàn vẹn** — kiểm hash, schema, số dòng, toàn vẹn ID và các kiểm tra toàn vẹn tương đương;
  (b) **tách phân tầng một lần** — STEP 2.2 đọc `SK_ID_CURR` và `TARGET` của toàn bộ nguồn để thực hiện
  phép tách phân tầng duy nhất; đây là phép dùng `TARGET` được phép cho mục đích tạo membership. Các lần
  chạy lại trong validate và determinism chỉ để tái lập và kiểm toàn vẹn, không thay membership đã lưu,
  không ghi đè membership niêm phong, chỉ dùng để so sánh và phải cho hash membership giống membership
  đã lưu;
  (c) **xây dựng theo tuyến** — STEP 2.3–2.7 được xử lý các dòng Holdout để dựng artifact tương ứng, nhưng
  không dùng Holdout để học tham số model, tinh chỉnh, chọn model, chọn phương pháp hiệu chuẩn, chọn
  ngưỡng, SHAP hay so sánh model, hoặc cho bất kỳ quyết định phân tích nào trước PHASE 4.
  Holdout không được dùng như Development. Số dòng mỗi lớp của Holdout được ghi làm bằng chứng toàn vẹn
  phép tách (DERIVED), không phải thống kê phân tích.
- **Các phương án đã cân nhắc:** Không được ghi nhận trong artifact hiện có.
- **Lý do chọn:** Phân định rõ các truy cập cần thiết để tách và dựng artifact với việc dùng Holdout.
- **Ảnh hưởng tới project:** Ràng buộc STEP 2.2–2.8 và PHASE 3; loader và quét tĩnh của STEP 2.2 cưỡng chế
  ranh giới.
- **Artifact:** `plans/260925-roadmap-phase-0-10/execution-contract-step-2-2.md` §H
- **Nguồn phê chuẩn:** Owner Decisions O-2, O-3 (2026-10-01)
- **Các phase bị ảnh hưởng:** 2, 3, 4

---

## DEC-056 — Quản trị mở niêm phong Holdout

- **Ngày:** 2026-10-01
- **Trạng thái:** [OWNER-CHỐT]
- **PHASE/STEP liên quan:** PHASE 2 / STEP 2.2; PHASE 3, 4
- **Bối cảnh:** DEC-028 và DEC-051 chốt "mở đúng một lần" nhưng chưa định nghĩa thế nào là một lần mở.
- **Quyết định:** Trong PHASE 2 và PHASE 3, `unlock_count` phải bằng 0. PHASE 4 có tối đa một sự kiện mở
  hợp lệ theo quản trị; lần mở thứ hai bị từ chối và dừng. STEP 2.2 chỉ hiện thực cơ chế cưỡng chế, không
  phụ thuộc vào model cuối và không định nghĩa trước toàn bộ schema quản trị của PHASE 4. Nhật ký mở thật
  được tạo và giữ nguyên ở trạng thái `{"unlock_count": 0, "events": []}`.
- **Các phương án đã cân nhắc:** Không được ghi nhận trong artifact hiện có.
- **Lý do chọn:** Một sự kiện mở duy nhất, có audit, là cách kiểm chứng được nguyên tắc DEC-028.
- **Ảnh hưởng tới project:** PHASE 4 tạo sự kiện mở; mọi STEP trước đó kiểm `unlock_count = 0`.
- **Artifact:** `docs/evidence/09-holdout-seal/unlock_log.json`;
  `plans/260925-roadmap-phase-0-10/execution-contract-step-2-2.md` §I
- **Nguồn phê chuẩn:** Owner Decision O-2 (2026-10-01)
- **Các phase bị ảnh hưởng:** 2, 3, 4

---

## DEC-057 — Thẩm quyền của membership đã lưu

- **Ngày:** 2026-10-01
- **Trạng thái:** [OWNER-CHỐT]
- **PHASE/STEP liên quan:** PHASE 2 / STEP 2.2; PHASE 3, 4
- **Bối cảnh:** Kết quả tách phụ thuộc vào thư viện; một lần build lại về sau có thể cho membership khác.
- **Quyết định:** Membership được tạo và lưu ở STEP 2.2 là chuẩn. Nếu build lại về sau cho membership khác
  thì dừng; không tự ghi đè, sinh lại, niêm phong lại hay thay membership chuẩn bằng kết quả mới.
- **Các phương án đã cân nhắc:** Không được ghi nhận trong artifact hiện có.
- **Lý do chọn:** Holdout chỉ độc lập khi membership của nó không bao giờ bị sinh lại.
- **Ảnh hưởng tới project:** Hash membership trong evidence 09 là bằng chứng chính của phép tách cho PHASE
  3 và PHASE 4.
- **Artifact:** `docs/evidence/09-holdout-seal/evidence.json`;
  `plans/260925-roadmap-phase-0-10/execution-contract-step-2-2.md` §F
- **Nguồn phê chuẩn:** Owner Decision O-2 (2026-10-01)
- **Các phase bị ảnh hưởng:** 2, 3, 4

---

## DEC-058 — Kế thừa provenance leakage cho feature phái sinh

- **Ngày:** 2026-10-02
- **Trạng thái:** [OWNER-CHỐT]
- **PHASE/STEP liên quan:** PHASE 2 / STEP 2.4–2.8; PHASE 3
- **Bối cảnh:** Hợp đồng feature của STEP 2.3 định nghĩa provenance leakage cho cột thô: trường `direct`
  chứa các assessment STEP 1.7 đặt trực tiếp lên cột. Feature phái sinh (tổng hợp từ STEP 2.4 trở đi) không
  có assessment trực tiếp nào, nên cần một quy tắc để không làm mất status STEP 1.7 của các cột nguồn.
- **Quyết định:** Feature phái sinh kế thừa toàn bộ các assessment leakage STEP 1.x áp dụng được của các cột
  nguồn thô cấu thành có nội dung (substantive constituent raw source columns) — các cột mà giá trị của
  chúng tham gia trực tiếp vào phép tính feature. Khoá chỉ dùng để route, nhóm, join hoặc định danh thực thể
  thuộc `grain_path`; assessment trên các khoá đó được ghi nguyên văn ở provenance cấu trúc mức khối, không
  bị bỏ. Giữ nguyên định danh assessment, chiều đánh giá, status và lineage cột nguồn.
  Không tạo một kết luận tổng hợp kiểu an toàn/không an toàn. Nếu một cột cấu thành có SIGNAL_NOT_EXCLUDED,
  feature phái sinh phải giữ provenance tương ứng (và có bản ghi audit theo mẫu đã duyệt). Quyết định
  eligibility cuối cùng vẫn thuộc STEP 2.8 (DEC-054). Biểu diễn bằng hợp đồng 14 trường hiện có, không thêm
  trường mới nếu không cần thiết.
- **Các phương án đã cân nhắc:** kế thừa nguyên văn trong 14 trường hiện có; thêm một trường riêng. Owner
  chọn kế thừa trong 14 trường.
- **Lý do chọn:** Giữ dấu vết rò rỉ xuyên suốt chuỗi dẫn xuất mà không đưa ra phán quyết sớm.
- **Ảnh hưởng tới project:** Áp dụng cho mọi khối feature phái sinh của STEP 2.4–2.7 và cho quyết định
  eligibility ở STEP 2.8.
- **Artifact:** `plans/260925-roadmap-phase-0-10/execution-contract-step-2-4.md`
- **Nguồn phê chuẩn:** Owner Decisions STEP 2.4 brainstorm, B3 (2026-10-02)
- **Các phase bị ảnh hưởng:** 2, 3

---

## DEC-059 — Ngôn ngữ đầu ra của hệ thống và nguồn nhãn nghiệp vụ

- **Ngày:** 2026-10-03
- **Trạng thái:** [OWNER-CHỐT]
- **PHASE/STEP liên quan:** PHASE 5, 8, 9, 10
- **Bối cảnh:** `plans/260925-roadmap-phase-0-10/plan.md` PHASE 5 ghi nhãn nghiệp vụ bằng tiếng Việt, lấy từ từ
  điển dữ liệu của PHASE 1. Owner yêu cầu toàn bộ đầu ra của hệ thống bằng tiếng Anh, để phù hợp chương trình
  đào tạo của người thực hiện.
- **Quyết định:**
  1. Mọi đầu ra của hệ thống hướng tới người dùng đều bằng tiếng Anh: nhãn nghiệp vụ của feature, phản hồi API,
     thông báo lỗi, giao diện frontend và phần giải thích SHAP.
  2. Nhãn nghiệp vụ được lấy từ mô tả chính thức của bộ dữ liệu, file `data/raw/HomeCredit_columns_description.csv`
     (đã bằng tiếng Anh). Không dùng bản dịch thủ công và không tạo một nguồn nhãn thứ hai song song với
     từ điển dữ liệu của STEP 1.1.
  3. Tài liệu nội bộ của dự án (nhật ký, hợp đồng, quyết định) không thuộc phạm vi quyết định này và giữ nguyên
     ngôn ngữ hiện tại.
- **Các phương án đã cân nhắc:** (a) lấy nhãn từ mô tả chính thức bằng tiếng Anh (được chọn); (b) dịch từ điển
  dữ liệu tiếng Việt của STEP 1.1 sang tiếng Anh.
- **Lý do chọn:** Mô tả chính thức đã bằng tiếng Anh, nên không có bước dịch có thể sai nghĩa và nhãn bám đúng
  nguồn gốc dữ liệu.
- **Ảnh hưởng tới project:** Sửa dòng nhãn tiếng Việt của PHASE 5 trong `plan.md` thành nhãn tiếng Anh. Phần
  còn lại của DEC-059 áp dụng cho PHASE 5, 8, 9 và 10 khi các phase này được thực hiện.
- **Artifact:** `plans/260925-roadmap-phase-0-10/plan.md` PHASE 5
- **Nguồn phê chuẩn:** Owner, 2026-10-03
- **Các phase bị ảnh hưởng:** 5, 8, 9, 10

---

## DEC-060 — Ngưỡng cảnh báo rò rỉ được chốt tại STEP 2.8

- **Ngày:** 2026-10-09
- **Trạng thái:** [OWNER-CHỐT]
- **PHASE/STEP liên quan:** PHASE 2 / STEP 2.8
- **Bối cảnh:** DEC-030 giữ nguyên tắc điều tra rò rỉ khi AUC cao bất thường và để ngưỡng cụ thể ở mục 1
  của danh sách Chưa chốt. DEC-054 đặt việc chốt ngưỡng tại STEP 2.8, sau một baseline chẩn đoán chỉ dùng
  Development. Baseline đó và quyết định CP4 của Owner được ghi trong evidence của STEP 2.8.
- **Quyết định:** Ngưỡng cảnh báo rò rỉ là quyết định CP4 của Owner, tham chiếu
  `CP4-2026-10-09/leakage-warning-trigger`. Quy tắc, giá trị, phép so sánh và toàn bộ ngữ nghĩa có thẩm quyền
  chỉ nằm ở `docs/evidence/15-quality-leakage-audit/threshold/evidence.json`, khóa `threshold`; DEC này không
  chép lại chúng. Ngưỡng là tín hiệu nội bộ yêu cầu điều tra trên giao thức 5-fold của Development, không phải
  bằng chứng rò rỉ: khi kích hoạt, rò rỉ chưa được xác nhận; khi không kích hoạt, rò rỉ chưa được loại trừ.
  Ngưỡng không phải tiêu chí chọn model, ngưỡng quyết định vận hành, mục tiêu tinh chỉnh hay cổng PASS/FAIL
  hiệu năng, không dùng dữ liệu Holdout, và không được thay đổi sau khi xem kết quả model.
- **Các phương án đã cân nhắc:** Các đề xuất trước đó về cách đọc AUC cao và về một cổng PASS tối thiểu trên
  Holdout; Owner thay thế chúng bằng quyết định CP4. Danh sách đề xuất bị thay thế và nguồn của chúng nằm ở
  khóa `threshold.supersedes` của evidence trên; tài liệu đề xuất được giữ nguyên.
- **Lý do chọn:** Owner chọn một quy tắc quản trị nội bộ của dự án, không phải ngưỡng của ngành hay của cơ quan
  quản lý. Bằng chứng của dự án không xác lập giá trị này là tối ưu thực nghiệm hay bắt buộc từ bên ngoài;
  baseline chẩn đoán chỉ là quan sát và không tạo giá trị thống kê cho ngưỡng.
- **Ảnh hưởng tới project:** Mục 1 được gỡ khỏi danh sách Chưa chốt ở đây và ở `docs/00-pham-vi-du-an.md` §13;
  các mục 2–8 giữ nguyên số thứ tự. Hợp đồng feature đóng băng của STEP 2.8 mang tham chiếu DEC này cùng một
  bản phản chiếu quy tắc được kiểm tra tự động với evidence trên. DEC-030 và DEC-054 giữ nguyên.
- **Artifact:** `docs/evidence/15-quality-leakage-audit/threshold/evidence.json` (khóa `threshold`);
  `docs/15-leakage-threshold.md`; `docs/evidence/15-quality-leakage-audit/feature_contract.json`;
  `plans/260925-roadmap-phase-0-10/execution-contract-step-2-8.md` §S
- **Nguồn phê chuẩn:** Owner, quyết định CP4 ngày 2026-10-09; Owner duyệt văn bản DEC này ngày 2026-10-09
- **Các phase bị ảnh hưởng:** 2, 3

---

## Chưa chốt

Các mục dưới đây **chưa phải quyết định**. Theo DEC-043, không được suy diễn giá trị, không được
khai báo trước trong `src/config.py`, và không được tự điền chỉ vì cần một giá trị để chạy thử.

| # | Nội dung | Quyết ở PHASE |
|---|---|---|
| 2 | Metric mục tiêu để chọn model cuối và ngưỡng số | 4 |
| 3 | **Phương pháp hiệu chuẩn** và ngưỡng chấp nhận chất lượng hiệu chuẩn | 4 |
| 4 | Chênh lệch tối thiểu để chấp nhận thay model | 4 |
| 5 | PDO, điểm neo, tỷ lệ odds neo, **dải điểm thực tế đạt được** | 6 |
| 6 | Số bậc rủi ro | 6 |
| 7 | Tham số công thức hạn mức | 6 |
| 8 | Trường được sửa trong What-if, dải hợp lệ cứng, dải cảnh báo, **quy tắc từ chối** | 7 |

Truy vết sang nhật ký: mục 1 → DEC-030 · mục 2 → DEC-023, DEC-025 · mục 3 → DEC-031 ·
mục 4 → DEC-026 · mục 5 → DEC-034 · mục 6 → DEC-035 · mục 8 → DEC-036. Mục 7 chưa có DEC riêng.

Cập nhật 2026-10-09: mục 1 đã được gỡ khỏi bảng trên và được chốt bởi **DEC-060**; các mục 2–8 giữ nguyên số
thứ tự để truy vết không đổi.

### Đã gỡ khỏi danh sách

| Nội dung cũ | Đã chốt bởi |
|---|---|
| Tỷ lệ Holdout, số fold | **DEC-041** — 20 % / 80 %, 5-fold Stratified CV |
| Ngân sách tinh chỉnh siêu tham số | **DEC-042** — Optuna, tối đa 50 trial mỗi model |
| Ngưỡng cảnh báo rò rỉ cho phạm vi 7 bảng (mục 1) | **DEC-060** — evidence `docs/evidence/15-quality-leakage-audit/threshold/evidence.json`, khóa `threshold` |

### Đã đổi PHASE

| Nội dung | PHASE cũ | PHASE mới |
|---|---|---|
| Ngưỡng cảnh báo rò rỉ | 3 | **2** |

Danh sách này khớp đúng Owner Additional Decisions ngày 2026-09-26. Tám mục còn lại đều được Owner
xác nhận tường minh là **chưa chốt**, kèm PHASE sẽ quyết.

Cập nhật 2026-10-09: sau DEC-060 còn bảy mục chưa chốt (mục 2–8). Hai câu trên ghi nhận danh sách ngày
2026-09-26 và được giữ nguyên.

---

## Dải điểm 300–850 — đã được Owner chốt

**[OWNER-CHỐT]** ngày 2026-09-26. Quyết định phân biệt rõ hai thứ trước đây bị lẫn:

| Nội dung | Trạng thái |
|---|---|
| Credit Score của đồ án là **thang điểm mô phỏng 300–850** | **[OWNER-CHỐT]** |
| 300–850 là **target/display scale** của sản phẩm | **[OWNER-CHỐT]** |
| PDO | **[CHƯA CHỐT]** — PHASE 6 |
| Điểm neo (anchor score) | **[CHƯA CHỐT]** — PHASE 6 |
| Tỷ lệ odds neo (anchor odds) | **[CHƯA CHỐT]** — PHASE 6 |
| Các tham số scorecard khác | **[CHƯA CHỐT]** — PHASE 6 |
| **Dải điểm thực tế đạt được sau biến đổi** | **[CHƯA CHỐT]** — PHASE 6 |

Điều này giải quyết mâu thuẫn giữa §2 và §13 của văn bản phạm vi: §2 nói đúng về **thang đích**,
còn mục chưa chốt ở §13 phải hiểu là **dải điểm thực tế đạt được**, không phải thang đích.

## Không được ghi thành quyết định

Hai loại nội dung, phân biệt rõ.

### Nhóm 1 — Đề xuất của người thực hiện, Owner chưa phê chuẩn

**[ĐỀ XUẤT — CHƯA OWNER DUYỆT].** Ba mục dưới đây nằm trong các DEC đã được Owner chốt một phần;
phần còn lại thì chưa.

| Nội dung | Thuộc DEC | Vì sao chưa chốt |
|---|---|---|
| Tầng thứ ba "PHA" và quy tắc mỗi STEP chờ Owner duyệt | DEC-002 | Owner chỉ phát biểu về việc mô tả ở mức PHASE |
| Nguyên tắc "kiến thức dự án đặt ở `docs/`" | DEC-018 | Owner chấp nhận hành động gitignore, không phát biểu về nguyên tắc khái quát |
| `git init` ngay từ commit đầu tiên | DEC-019 | Thực hành của người thực hiện ở STEP 0.1; Owner không được hỏi trước |

### Nhóm 2 — Chưa có thiết kế hoặc chưa tới phase

| Nội dung | Vì sao chưa ghi |
|---|---|
| Thuật toán tinh chỉnh siêu tham số | Plan nhắc Optuna như công cụ dự kiến ở PHASE 3, nhưng không có quyết định tường minh của Owner |
| Ngưỡng phân loại cho precision/recall/F1 | Không có quyết định nào về cách chọn ngưỡng |
| Chiến lược xử lý mất cân bằng lớp | PHASE 3 có mục *thí nghiệm* các chiến lược, chưa có quyết định dùng chiến lược nào |
| Định dạng artifact (Parquet hay khác) | Không có quyết định tường minh trong artifact hiện có |
| Cấu trúc hợp đồng API | PHASE 8 chưa bắt đầu |
| Thiết kế giao diện | PHASE 9 chưa bắt đầu |

*(Phương pháp hiệu chuẩn, số bậc rủi ro và tham số công thức hạn mức đã chuyển sang bảng
[Chưa chốt](#chưa-chốt) vì Owner xác nhận chúng thuộc diện chờ quyết ở PHASE 4 và PHASE 6.)*

### Một điểm cần Owner lưu ý, không tự sửa

Owner chốt **`shap >= 0.52.0`** — một cận dưới. `requirements.in` và `requirements.txt` hiện ghim
**`shap==0.52.0`** — một giá trị chính xác. Hai cách ghi không mâu thuẫn (0.52.0 thỏa mãn cận dưới),
nhưng khác nhau về ý nghĩa: bản ghim khóa đúng một phiên bản, còn quyết định của Owner cho phép
nâng lên cao hơn. Lượt này không được sửa file cấu hình nên tôi chỉ ghi nhận. Owner quyết có cần
đồng bộ hay không.

---

## [ĐÃ GIẢI QUYẾT] — cách ghi `SCORE_MIN` / `SCORE_MAX` trong `src/config.py`

> **Owner chọn phương án (a) ngày 2026-09-26** — xem [DEC-048](#dec-048--cách-ghi-dải-điểm-thực-tế-trong-danh-sách-chưa-chốt).
> Mục này giữ lại để phản ánh lịch sử, không xóa.

**Bằng chứng kiểm tra ngày 2026-09-26.** Hai tên này xuất hiện **đúng một lần trong toàn dự án**, tại
`src/config.py` dòng 89, bên trong một **dòng chú thích** liệt kê các hằng số sẽ được thêm ở PHASE 6:

```
#   PHASE 6   PDO, ANCHOR_SCORE, ANCHOR_ODDS, SCORE_MIN, SCORE_MAX,
#             số bậc rủi ro, tham số công thức hạn mức
```

Chúng **không được định nghĩa**, **không được import**, **không được dùng** ở bất kỳ đâu. `dir(config)`
không trả về tên nào chứa `SCORE`.

**Vấn đề còn lại:** dòng chú thích này xếp `SCORE_MIN` và `SCORE_MAX` vào nhóm chưa chốt, điều đó có thể
đọc thành "toàn bộ dải điểm kể cả thang hiển thị đều chưa quyết" — mâu thuẫn với DEC-047, vốn đã chốt
thang hiển thị 300–850.

Ba phương án đã trình Owner:

| # | Phương án | Hệ quả |
|---|---|---|
| a | Thay `SCORE_MIN, SCORE_MAX` trong chú thích bằng "dải điểm thực tế đạt được" | Hết mơ hồ, không thêm hằng số nào |
| b | Giữ nguyên chú thích | Mơ hồ còn đó |
| c | Thêm `SCORE_DISPLAY_MIN = 300` / `SCORE_DISPLAY_MAX = 850` vào config ngay | Có hằng số cho thang hiển thị, nhưng chưa có triển khai nào cần tới |

**Owner chọn (a).** Đã thực hiện ở DEC-048.
