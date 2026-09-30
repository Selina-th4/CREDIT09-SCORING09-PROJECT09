# Khảo sát chỉ số đánh giá mô hình credit scoring và định hướng cho dự án

**Ngày lập:** 2026-09-27
**Trạng thái:** **[KHẢO SÁT / ĐỀ XUẤT — CHƯA OWNER CHỐT]**

> **Tài liệu này KHÔNG phải quyết định.** Nó là khảo sát tài liệu ngành cộng với **đề xuất của
> người thực hiện**. Owner **chưa** phê chuẩn bất kỳ ngưỡng nào trong đây.
>
> Mọi con số ở mục 5 và mục 6 là **proposed / illustrative / literature-informed — awaiting Owner
> decision**. Chúng **không** chốt: phương pháp hiệu chuẩn · metric và ngưỡng chọn model · ngưỡng
> cảnh báo rò rỉ · ngưỡng cắt nghiệp vụ · chênh lệch tối thiểu để thay model.
>
> Bốn mục đó vẫn nằm trong **8 nhóm `[CHƯA CHỐT]`** ở `docs/00-pham-vi-du-an.md` §13, và chỉ được
> quyết ở PHASE tương ứng bằng **bằng chứng thực nghiệm của chính dự án** — DEC-030, DEC-031,
> DEC-043. Không có DEC nào được tạo cho tài liệu này.
>
> Nhật ký quyết định chính thức vẫn là **đúng 48 DEC**, không có mục nào ngoài 48 mục đó.
**Phục vụ:** PHASE 4 (đầu ra theo `plans/260925-roadmap-phase-0-10/plan.md`), đồng thời định
hướng PHASE 2–6 và PHASE 11.

---

## 1. Câu hỏi khảo sát

Giảng viên yêu cầu: *accuracy, precision, recall, F1, AUC — khảo sát tài liệu xem để model
chấp nhận được trong thực tế thì các chỉ số phải như thế nào, và ngành dùng những chỉ số nào
khác nữa.*

Tách thành ba câu hỏi:

1. Ngành tín dụng dùng những chỉ số nào để đánh giá một mô hình chấm điểm?
2. Có ngưỡng "chấp nhận được" hay không, và ngưỡng đó đến từ đâu?
3. Áp dụng vào dữ liệu Home Credit của đồ án thì mục tiêu hợp lý là bao nhiêu?

## 2. Kết luận ngắn

- **Accuracy, precision, recall, F1 là chỉ số phụ** trong credit scoring. Chúng phụ thuộc
  ngưỡng cắt, và ngưỡng cắt do chiến lược kinh doanh quyết định chứ không phải 0,5.
- Ngành đánh giá mô hình trên **bốn khía cạnh độc lập**: khả năng phân biệt, chất lượng xác suất
  (hiệu chuẩn), tính ổn định, và tác động nghiệp vụ. Từ 2024, EU bổ sung khía cạnh thứ năm là
  công bằng và giải thích được.
- **Cơ quan giám sát không đặt ngưỡng AUC tuyệt đối.** ECB kiểm tra xem AUC hiện tại có **giảm
  có ý nghĩa thống kê** so với lúc phát triển hay không, và kiểm tra PD từng bậc bằng Jeffreys
  test. Các ngưỡng tuyệt đối như "Gini ≥ 0,4" chỉ là quy ước thực hành.
- Với Home Credit, đội vô địch Kaggle đạt AUC **0,8057** bằng ensemble và hơn 2.000 feature.
  Mục tiêu thực tế cho đồ án (model đơn, giải thích được) là **AUC khoảng 0,77–0,79**.
- Lessmann et al. (2015) khuyến nghị: **thắng Logistic Regression không còn là bằng chứng
  tiến bộ; phải thắng Random Forest.** Đồ án đã có RF trong danh sách model và cần dùng RF
  làm mốc so sánh chính.

---

## 3. Vì sao bộ chỉ số phân loại thông thường không đủ

| Vấn đề | Giải thích | Hệ quả với Home Credit |
|---|---|---|
| Mất cân bằng lớp | Accuracy bị lớp đa số chi phối | Tỷ lệ vỡ nợ 8,07% (24.825 / 307.511). Model đoán "không ai vỡ nợ" đạt accuracy 91,9% |
| Phụ thuộc ngưỡng cắt | Precision, recall, F1 và PCC chỉ tính được khi đã chọn ngưỡng | Ngưỡng do tỷ lệ duyệt và khẩu vị rủi ro quyết định. Lessmann (2015) phải tự quy ước ngưỡng vì thiếu dữ liệu chi phí |
| Chi phí lỗi bất đối xứng | Duyệt nhầm người vỡ nợ mất gần hết dư nợ; từ chối nhầm người tốt chỉ mất phần lãi | F1 coi hai loại lỗi như nhau |
| Bỏ qua độ lớn xác suất | Hai model cùng precision có thể cho PD khác nhau nhiều | PD sai thì điểm, bậc và hạn mức ở PHASE 6 đều sai |

→ Vẫn báo cáo accuracy, precision, recall, F1 và confusion matrix **tại ngưỡng cắt nghiệp vụ**,
nhưng **không dùng chúng để chọn model**.

---

## 4. Bộ chỉ số ngành sử dụng

### 4.1 Khả năng phân biệt (xếp hạng rủi ro)

| Chỉ số | Định nghĩa ngắn | Nguồn |
|---|---|---|
| AUC-ROC | P(model xếp người vỡ nợ rủi ro hơn người trả tốt) | Chuẩn chung; ECB (2019) dùng làm chỉ số phân biệt chính |
| Gini / Accuracy Ratio | Gini = 2·AUC − 1. Ngân hàng và Basel thường báo cáo Gini/AR | BCBS WP14 (2005); Siddiqi (2017) |
| KS | Khoảng cách lớn nhất giữa hai hàm phân phối tích lũy điểm của nhóm tốt và nhóm xấu | Chỉ số truyền thống của scorecard; Lessmann (2015) |
| H-measure | Thay AUC, dùng cùng một phân phối chi phí cho mọi model | Hand (2009) |
| Partial Gini (PG) | Gini chỉ tính trên vùng PD ≤ 0,4, nơi có quyết định từ chối | Pundir & Seshadri (2012); Lessmann (2015) chọn b = 0,4 |
| Lift / gain theo decile, CAP | Tỷ lệ người vỡ nợ bắt được trong x% hồ sơ rủi ro nhất | Thực hành ngân hàng; Řezáč & Řezáč (2011) |

Phát hiện đáng chú ý của Lessmann (2015): xếp hạng model theo AUC và theo H-measure **gần như
trùng nhau**. Dùng AUC để so sánh vẫn an toàn; H-measure là lớp bảo vệ lý thuyết.

### 4.2 Chất lượng xác suất (hiệu chuẩn)

| Chỉ số / kiểm định | Ý nghĩa | Nguồn |
|---|---|---|
| Brier score | Sai số bình phương giữa PD và nhãn | Lessmann (2015) |
| Log loss | Phạt nặng dự báo sai mà tự tin | Chuẩn chung |
| Reliability plot, ECE, calibration slope/intercept | PD trung bình so với tỷ lệ vỡ nợ thực tế theo nhóm | Chuẩn ML |
| **Jeffreys test theo bậc rủi ro** | PD của từng bậc có đánh giá thấp tỷ lệ vỡ nợ thực tế không | **ECB (2019), chỉ số hiệu chuẩn chính** |
| Binomial test, Hosmer–Lemeshow, Spiegelhalter | Các kiểm định hiệu chuẩn cổ điển; H-L cần giả định độc lập và kém chính xác với bậc ít quan sát | BCBS WP14 (2005) |

Hai phát hiện quan trọng:

- Lessmann (2015): Brier **ít tương quan** với AUC, PCC và H-measure, nghĩa là nó đo một khía
  cạnh khác. Logistic Regression xếp hạng trung bình theo AUC nhưng **tốt hơn phần lớn đối thủ
  theo Brier**. Nhóm tác giả khuyến nghị luôn báo cáo Brier.
- Fonseca & Lopes (2017), benchmark trên 18 bộ dữ liệu tín dụng: Isotonic Regression cải thiện
  hiệu chuẩn tốt hơn Platt Scaling, và **Random Forest cần hiệu chuẩn nhiều hơn Gradient
  Boosting**.

### 4.3 Tính ổn định

| Chỉ số | Ngưỡng thực hành | Nguồn |
|---|---|---|
| PSI (phân phối điểm) | < 0,10 ổn định · 0,10–0,25 cần theo dõi · > 0,25 dịch chuyển lớn | Siddiqi (2006, 2017) |
| CSI (từng feature) | Như PSI | Thực hành ngân hàng |
| AUC hiện tại so với AUC lúc phát triển | Kiểm định một phía; H₀: AUC chưa giảm | ECB (2019) §2.5.4.1 |
| Ma trận chuyển bậc, Herfindahl Index | Mức tập trung khách hàng vào một bậc | ECB (2019) §2.5.5 |
| Đơn điệu bad rate theo bậc | Không được có đảo chiều | Siddiqi; thực hành ngân hàng |

### 4.4 Tác động nghiệp vụ

- **Đường cong chiến lược:** tỷ lệ duyệt so với bad rate trong nhóm được duyệt. Đây là thứ
  ban quản lý rủi ro dùng để chọn ngưỡng cắt.
- **EMP (Expected Maximum Profit):** chỉ số theo lợi nhuận, cho ra cả model tốt nhất lẫn ngưỡng
  cắt tối ưu (Verbraken et al., 2014; có gói R `EMP`).
- **Tổn thất kỳ vọng** EL = PD × LGD × EAD. Đồ án không có LGD và EAD thật, nên chỉ minh họa.

### 4.5 Công bằng và quy định

- **EU AI Act** (Regulation 2024/1689), Annex III điểm 5(b): hệ thống AI đánh giá tín nhiệm hoặc
  chấm điểm tín dụng **cá nhân** là **AI rủi ro cao**. Hệ thống phải ghi log, minh bạch và có
  người giám sát. Nghĩa vụ áp dụng từ 02/08/2026.
- **Kozodoi, Jacob & Lessmann (2022):** so sánh ba tiêu chí công bằng (independence, separation,
  sufficiency). Ngoài vài trường hợp đặc biệt, không thể thỏa đồng thời hai trong ba tiêu chí.
  Nhóm tác giả khuyến nghị **separation** (TPR và FPR bằng nhau giữa các nhóm), vì tiêu chí này
  tính đến chi phí lỗi bất đối xứng của cả khách hàng lẫn ngân hàng.
- **Disparate impact / quy tắc 80%:** tỷ lệ duyệt của nhóm yếu thế phải đạt ít nhất 80% tỷ lệ
  duyệt của nhóm được ưu tiên. Nguồn gốc: luật chống phân biệt của Mỹ.

---

## 5. Ngưỡng chấp nhận

### 5.1 Ngưỡng thực hành trong ngành (tham khảo)

| Chỉ số | Yếu | Chấp nhận được | Mạnh | Nguồn |
|---|---|---|---|---|
| AUC | < 0,70 | 0,70–0,80 | 0,80–0,90 | Hosmer, Lemeshow & Sturdivant (2013), thang tổng quát, không riêng tín dụng |
| Gini (application scorecard) | < 0,30 | 0,30–0,50 | ≥ 0,50 | Thực hành ngành (think360.ai; Siddiqi) |
| KS (application scorecard) | < 0,20 | 0,20–0,40 | > 0,40 | Thực hành ngành (think360.ai) |
| PSI | — | < 0,10 | — | Siddiqi (2006) |

**Lưu ý phương pháp:** không cơ quan giám sát nào đặt ngưỡng AUC tuyệt đối. ECB (2019) chỉ kiểm
định **độ suy giảm** so với lúc phát triển. Các nguồn thực hành cũng nhấn mạnh: *độ lệch so với
mẫu phát triển quan trọng hơn con số tuyệt đối*.

### 5.2 Mốc tham chiếu riêng cho Home Credit

| Mốc | AUC | Nguồn |
|---|---|---|
| Hạng 1 private leaderboard | 0,8057 | Kaggle, cuộc thi Home Credit Default Risk |
| Hạng 5 (deepsense.ai), hơn 2.000 feature, có feature từ mạng neural | khoảng 0,80 | deepsense.ai |
| Model chỉ dùng một bảng phụ | 0,54–0,63 | deepsense.ai: `previous_application` 0,63 · `bureau` 0,61 · `credit_card_balance` 0,58 · `installments` 0,58 · `bureau_balance` 0,55 · `POS_CASH` 0,54 |

Dòng cuối là căn cứ cho **ablation 4 bảng → 7 bảng** (DEC ở PHASE 3): mỗi bảng phụ đứng riêng
chỉ yếu, nhưng giá trị nằm ở phần đóng góp **cộng thêm**.

### 5.3 Ngưỡng đề xuất cho đồ án (chờ Owner chốt)

Tất cả đo trên **Holdout**, trừ khi ghi khác. "Tối thiểu" là cổng đạt/không đạt; "mục tiêu" là
mức kỳ vọng.

| Khía cạnh | Chỉ số | Tối thiểu | Mục tiêu | Lý do |
|---|---|---|---|---|
| Phân biệt | AUC (Gini) | ≥ 0,75 (0,50) | 0,77–0,79 (0,54–0,58) | Trên mức "mạnh" của thực hành; dưới mốc Kaggle vì không dùng ensemble |
| Phân biệt | KS | ≥ 0,35 | ≥ 0,40 | Mức mạnh cho application scorecard |
| Rò rỉ (DEC-030) | AUC trên CV | Cảnh báo nếu > **0,82** | — | Cao hơn đội vô địch dùng hơn 2.000 feature và ensemble → gần như chắc có rò rỉ. Chốt chính thức ở PHASE 2 |
| Hiệu chuẩn | Brier Skill Score so với dự báo hằng số (Brier gốc = 0,0807 × 0,9193 ≈ 0,0742) | > 0 | Tốt hơn LR | Chứng minh PD có giá trị hơn dự báo tỷ lệ trung bình |
| Hiệu chuẩn | ECE (10–20 bin) | ≤ 0,02 | ≤ 0,01 | Tỷ lệ gốc 8% nên sai 1 điểm % đã là sai tương đối 12% |
| Hiệu chuẩn | Calibration slope | 0,8–1,2 | 0,9–1,1 | Slope < 1 là model quá tự tin |
| Hiệu chuẩn | Jeffreys test từng bậc rủi ro | Không bậc nào bị bác ở mức 5% | — | Theo ECB (2019). Mức 5% là quy ước đề xuất; ECB không công bố mức cố định |
| Xếp hạng | Bad rate theo bậc | Giảm đơn điệu, không đảo chiều | — | Đã có trong PHASE 6 |
| Xếp hạng | Lift decile rủi ro nhất | ≥ 3× | ≥ 3,5× | Decile đầu bắt được ít nhất 30% người vỡ nợ |
| Ổn định | PSI Development ↔ Holdout | < 0,10 | — | Xem giới hạn ở mục 6.4 |
| Ổn định | AUC Holdout so với AUC CV | Không thấp hơn quá 2 SD của CV | — | Tinh thần kiểm định của ECB §2.5.4.1 |
| So sánh model | ΔAUC giữa hai model | DeLong p < 0,05 **và** Δ > SD của CV | — | Đề xuất mở rộng DEC-026 (chênh lệch nhỏ hơn SD của CV không gọi là cải thiện) |
| Công bằng | Chênh TPR, FPR giữa hai giới tính (separation) | Báo cáo | \|Δ\| ≤ 0,05 | Kozodoi et al. (2022) |
| Công bằng | Tỷ lệ duyệt giữa các nhóm | ≥ 0,80 | — | Quy tắc 80% |

---

## 6. Định hướng cho dự án

### 6.1 Giữ nguyên, vì tài liệu củng cố

- **DEC-025** (khung Lessmann ba nhóm) đúng hướng. Bản EJOR 2015 dùng 6 chỉ số PCC, KS, AUC,
  H-measure, PG, Brier. Cần ghi rõ **PG tính trên vùng PD ≤ 0,4**.
- **Hiệu chuẩn bắt buộc:** cả ECB lẫn Lessmann đều coi đây là khía cạnh riêng, không suy ra
  được từ AUC.
- **Không ensemble:** Lessmann cho thấy ensemble dị thể (HCES-Bag) mạnh nhất, nhưng đổi lại mất
  khả năng giải thích. Đó là đánh đổi mà EU AI Act yêu cầu phải cân nhắc. Lý do này nên ghi
  vào model card.
- **XGBoost và LightGBM là ứng viên chính:** Gunnarsson et al. (2021) kết luận XGBoost nên được
  ưu tiên khi mục tiêu là hiệu năng phân loại, còn deep learning không phù hợp với credit scoring.

### 6.2 Điều chỉnh cách trình bày

1. **Random Forest là mốc so sánh chính, không phải LR.** Theo Lessmann (2015): *"outperforming
   logistic regression can no longer be accepted as signal for a methodological advancement;
   but outperforming random forest can."*
   - Câu kết luận trong đồ án nên là "XGBoost/LightGBM thắng RF có ý nghĩa thống kê".
   - LR và WOE vẫn giữ làm chuẩn ngành và chuẩn minh bạch.
2. **Kiểm định thống kê phù hợp với bài toán một bộ dữ liệu.** Lessmann dùng Friedman và
   Nemenyi vì có 8 bộ dữ liệu; đồ án chỉ có 1 nên không áp dụng được. Thay bằng:
   - **DeLong** cho ΔAUC trên Holdout.
   - **Bootstrap CI** cho mọi chỉ số.
   - **Corrected resampled t-test** (Nadeau & Bengio, 2003) cho so sánh cặp trên 5 fold.
3. **Model card theo cấu trúc báo cáo kiểm định của ECB:**
   - Hiệu chuẩn: Jeffreys test theo bậc.
   - Phân biệt: AUC kèm khoảng tin cậy.
   - Ổn định: PSI, chênh AUC CV↔Holdout, Herfindahl của phân bố bậc.
   - Quy trình xếp bậc.

   Cách trình bày này cho thấy đồ án được **kiểm định theo cách của ngân hàng**, và trả lời trực
   tiếp câu hỏi của giảng viên.

### 6.3 Bổ sung vào phạm vi

| Bổ sung | PHASE | Chi phí | Giá trị |
|---|---|---|---|
| Bậc rủi ro dùng chung cho Jeffreys test và Herfindahl | 4 (dùng lại ở 6) | Thấp | Cần cho kiểm định kiểu ECB |
| Đường cong chiến lược (tỷ lệ duyệt ↔ bad rate) và ngưỡng cắt theo ma trận chi phí giả định kèm phân tích độ nhạy | 4, 6 | Thấp | Cho accuracy/precision/recall/F1 một ngưỡng cắt có ý nghĩa |
| Hiệu chuẩn sau thí nghiệm mất cân bằng | 3–4 | Thấp | `scale_pos_weight` và oversampling làm lệch PD; bắt buộc hiệu chuẩn lại |
| Chỉ số separation theo giới tính | 11 | Thấp | Theo Kozodoi et al. (2022) |
| EMP | 4 | Trung bình, chủ yếu có sẵn trong R | **Tùy chọn**, chỉ làm nếu còn thời gian |

### 6.4 Giới hạn cần ghi thẳng trong đồ án

- **Không kiểm định được theo thời gian.** Home Credit không có ngày nộp hồ sơ (các cột `DAYS_*`
  chỉ là tương đối), nên không tách được mẫu out-of-time. Split ngẫu nhiên làm PSI giữa
  Development và Holdout gần như chắc chắn nhỏ. Chỉ số này chỉ chứng minh split đúng, **không
  chứng minh model ổn định theo thời gian**.
- **Sai lệch do mẫu chỉ gồm hồ sơ được duyệt:** chỉ quan sát nhãn của khách đã được cho vay
  (Kozodoi et al., 2025). Đồ án không xử lý reject inference, nhưng phải nêu ra.
- Không có LGD và EAD thật, nên hạn mức và tổn thất chỉ là mô phỏng. Điều này khớp với
  disclaimer trong README.

---

## 7. Tài liệu tham khảo

Đã đối chiếu với bản gốc (✔) hoặc với trang chính thức hay trích dẫn thứ cấp (○).

1. ✔ Lessmann, S., Baesens, B., Seow, H.-V., & Thomas, L. C. (2015). Benchmarking state-of-the-art
   classification algorithms for credit scoring: An update of research. *EJOR*, 247(1), 124–136.
2. ✔ European Central Bank (2019). *Instructions for reporting the validation results of internal
   models — IRB Pillar I models for credit risk.* February 2019.
3. ○ Basel Committee on Banking Supervision (2005). *Studies on the Validation of Internal Rating
   Systems.* Working Paper No. 14 (revised).
4. ○ Hand, D. J. (2009). Measuring classifier performance: a coherent alternative to the area under
   the ROC curve. *Machine Learning*, 77(1), 103–123.
5. ○ Verbraken, T., Bravo, C., Weber, R., & Baesens, B. (2014). Development and application of
   consumer credit scoring models using profit-based classification measures. *EJOR*, 238(2),
   505–513.
6. ○ Gunnarsson, B. R., vanden Broucke, S., Baesens, B., Óskarsdóttir, M., & Lemahieu, W. (2021).
   Deep learning for credit scoring: Do or don't? *EJOR*, 295(1), 292–305.
7. ○ Kozodoi, N., Jacob, J., & Lessmann, S. (2022). Fairness in credit scoring: Assessment,
   implementation and profit implications. *EJOR*, 297(3), 1083–1094.
8. ○ Kozodoi, N. et al. (2025). Fighting sampling bias: A framework for training and evaluating
   credit scoring models. *EJOR*, 324(2), 616–628.
9. ✔ Fonseca, P. G., & Lopes, H. D. (2017). Calibration of machine learning classifiers for
   probability of default modelling. arXiv:1710.08901.
10. ○ Pundir, S., & Seshadri, R. (2012). A novel concept of partial Lorenz curve and partial Gini
    index. *IJEBMR*.
11. ○ Řezáč, M., & Řezáč, F. (2011). How to measure the quality of credit scoring models. *Czech
    Journal of Economics and Finance*, 61(5), 486–507.
12. ○ Siddiqi, N. (2017). *Intelligent Credit Scoring* (2nd ed.). Wiley.
13. ○ Hosmer, D. W., Lemeshow, S., & Sturdivant, R. X. (2013). *Applied Logistic Regression*
    (3rd ed.). Wiley.
14. ○ Nadeau, C., & Bengio, Y. (2003). Inference for the generalization error. *Machine Learning*,
    52(3), 239–281.
15. ○ DeLong, E. R., DeLong, D. M., & Clarke-Pearson, D. L. (1988). Comparing the areas under two or
    more correlated ROC curves. *Biometrics*, 44(3), 837–845.
16. ○ Regulation (EU) 2024/1689 (AI Act), Annex III, point 5(b).
17. ○ Kaggle — Home Credit Default Risk, private leaderboard; deepsense.ai, *"Wait, so loans need to
    be repaid?"* (bài viết về lời giải hạng 5).

**Nguồn trực tuyến đã dùng:**
[Lessmann 2015 (bản manuscript)](https://cer.business-school.ed.ac.uk/wp-content/uploads/sites/55/2017/02/Benchmarking-State-of-the-Art-Classification-Algorithms-for-Credit-Scoring-Lessmann-Seow-Baesens-and-Thomas.pdf) ·
[ECB 2019](https://www.bankingsupervision.europa.eu/activities/internal_models/shared/pdf/instructions_validation_reporting_credit_risk.en.pdf) ·
[BCBS WP14](https://www.bis.org/publ/bcbs_wp14.pdf) ·
[Fonseca & Lopes 2017](https://arxiv.org/abs/1710.08901) ·
[Verbraken 2014](https://www.sciencedirect.com/science/article/abs/pii/S0377221714003105) ·
[Gunnarsson 2021](https://www.sciencedirect.com/science/article/abs/pii/S037722172100196X) ·
[Kozodoi 2022](https://www.researchgate.net/publication/352514845_Fairness_in_Credit_Scoring_Assessment_Implementation_and_Profit_Implications) ·
[Kozodoi 2025](https://ideas.repec.org/a/eee/ejores/v324y2025i2p616-628.html) ·
[EU AI Act Annex III](https://artificialintelligenceact.eu/annex/3/) ·
[Ngưỡng KS/Gini/PSI thực hành](https://think360.ai/in/blogs/credit-risk-model-validation-metrics/) ·
[deepsense.ai — Home Credit](https://deepsense.ai/blog/wait-so-loans-need-to-be-repaid-the-home-credit-risk-prediction-competition-on-kaggle/) ·
[Kaggle Home Credit](https://www.kaggle.com/c/home-credit-default-risk/leaderboard)

---

## 8. Câu hỏi chờ Owner quyết

**Chưa mục nào được Owner quyết.** Không mục nào dưới đây được ghi thành DEC.

| # | Câu hỏi | Trạng thái | Quyết ở PHASE |
|---|---|---|---|
| 1 | Bộ ngưỡng mục 5.3 — giữ, tinh gọn, hay bỏ | `[CHƯA CHỐT]` | 4 |
| 2 | Ngưỡng cảnh báo rò rỉ — mục 5.3 đề xuất 0,82 | `[CHƯA CHỐT]` nhóm 1 | **2** |
| 3 | Random Forest làm mốc so sánh chính | `[CHƯA CHỐT]` | 3, 4 |
| 4 | EMP — làm hay bỏ | `[CHƯA CHỐT]` | 4 |
| 5 | Ma trận chi phí FN:FP để chọn ngưỡng cắt | `[CHƯA CHỐT]` | 4 |
| 6 | Phương pháp hiệu chuẩn | `[CHƯA CHỐT]` nhóm 3 | 4 |
| 7 | Chênh lệch tối thiểu để thay model | `[CHƯA CHỐT]` nhóm 4 | 4 |

### Ba điểm về giao thức Holdout, để tránh hiểu sai khi đọc mục 5.3

Diễn giải theo DEC-028 và DEC-041, **không phải quyết định mới**:

- **Development / CV** là nơi đánh giá và lựa chọn ở PHASE 3–4. Mọi cổng đạt/không-đạt, nếu sau này
  Owner chốt, chỉ có nghĩa khi đo ở đây — vì trượt cổng ở đây thì còn hành động được.
- **Holdout mở đúng một lần ở PHASE 4**, làm **final confirmation**.
- Holdout **không** dùng để tinh chỉnh, và **không** được biến thành cổng đo lặp lại. Một cổng
  đạt/không-đạt đặt trên Holdout là cổng không hành động được: trượt thì không còn nước đi hợp lệ.

### Hai điểm cần đối chiếu bản gốc trước khi vào quyển đồ án

- **`0,8057`** (Kaggle hạng 1): nguồn tra được tự mâu thuẫn — một nguồn ghi `0,80570`, một nguồn
  khác ghi *around 0.810*. Và con số này **không cùng thang đo** với AUC nội bộ: Kaggle đo trên
  private leaderboard của `application_test`, đồ án đo trên Holdout tách từ `application_train`.
  **Không được dùng khoảng cách giữa hai số này làm bằng chứng rò rỉ.**
- **Ngưỡng KS và Gini "thực hành ngành"**: xuất xứ hiện là một blog công ty tư vấn, không phải
  Siddiqi hay bản gốc. Cần đối chiếu trước khi trích.
